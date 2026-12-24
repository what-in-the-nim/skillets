#!/usr/bin/env python3
"""Render review JSON to Markdown; no dependencies or network access."""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
import json
from pathlib import Path
import re

SEVERITIES = ('CRITICAL', 'HIGH', 'MEDIUM', 'LOW')
FULL_SHA = re.compile(r'(?:[0-9a-f]{40}|[0-9a-f]{64})')
FINDING_FIELDS = (
    ('Location', 'location'), ('Status', 'status'), ('Origin', 'origin'), ('Blocking', 'blocking'),
    ('Blocking rationale', 'blocking_rationale'), ('Confidence', 'confidence'), ('Root cause', 'root_cause'),
    ('Failure scenario', 'failure'), ('Evidence', 'evidence'), ('Expected behavior', 'expected'),
    ('Recommended fix', 'fix'), ('Verification', 'verification'),
)


@dataclass(frozen=True)
class Report:
    markdown: str
    summary: str
    event: str | None
    verdict: str

def cell(value):
    return str(value).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('|', r'\|').replace('\n', ' ').replace('\r', ' ')

def table(headers, rows):
    return '\n'.join(['| ' + ' | '.join(headers) + ' |', '| ' + ' | '.join(['---'] * len(headers)) + ' |'] + ['| ' + ' | '.join(map(cell, row)) + ' |' for row in rows])

def require(condition, message):
    if not condition:
        raise ValueError(message)


def has_text(value):
    return isinstance(value, str) and bool(value.strip())


def review_marker(pr):
    return f'<!-- systematic-pr-review: {pr} -->'


def details(label, *body):
    return '\n\n'.join((f'<details>\n<summary>{cell(label)}</summary>', *body, '</details>'))


def finding_heading(finding):
    return f"### [{finding['severity']}] {cell(finding['id'])} — {cell(finding['title'])}"


def finding_fields(finding, exclude=()):
    return '\n'.join(f'- **{label}:** {cell(finding[key])}' for label, key in FINDING_FIELDS if key not in exclude)


def public_findings(findings, tracking):
    groups = {'blockers': [], 'notes': [], 'resolved': []}
    tracking_by_id = {}
    for row in tracking:
        tracking_by_id.setdefault(row['id'], []).append(row)

    for finding in findings:
        heading = finding_heading(finding)
        history = ''.join(
            f"\n- **Re-review ({cell(row['previous'])} → {cell(row['current'])}):** {cell(row['evidence'])}"
            for row in tracking_by_id.get(finding['id'], ())
        )
        if finding['status'] == 'RESOLVED':
            groups['resolved'].extend((heading, finding_fields(finding) + history))
        elif finding['blocking']:
            fields = finding_fields(finding, exclude=('location', 'blocking_rationale', 'fix'))
            groups['blockers'].extend((
                heading,
                cell(finding['location']),
                cell(finding['blocking_rationale']) + f" **Fix:** {cell(finding['fix'])}",
                details('Evidence and verification', fields + history),
            ))
        else:
            groups['notes'].extend((heading, finding_fields(finding) + history))
    return groups


def pass_receipts(review, assignments, passes):
    require(isinstance(assignments, dict) and all(assignments.get(key) == review[key]
            for key in ('base_sha', 'head_sha')), 'Pass assignments must match the reviewed base and head')
    planned = assignments['passes']
    require(isinstance(planned, list) and planned, 'Assign at least one review pass')
    by_id = {entry['id']: entry for entry in planned}
    require(len(by_id) == len(planned), 'Duplicate assigned pass IDs')
    receipts = {entry['id']: entry for entry in passes}
    require(len(receipts) == len(passes), 'Duplicate pass receipts')
    require(by_id.keys() == receipts.keys(),
            f'Pass receipts mismatch: missing={sorted(by_id.keys() - receipts.keys())}, '
            f'unexpected={sorted(receipts.keys() - by_id.keys())}')
    require(any(receipt['head_sha'] == review['head_sha'] for receipt in passes),
            'A reviewer pass for the final head is required')

    rounds = {}
    for pass_id, entry in by_id.items():
        receipt = receipts[pass_id]
        require(has_text(pass_id) and type(entry['round']) is int and entry['round'] > 0,
                'Assign each pass an ID and positive round number')
        require(entry['kind'] in ('DISCOVERY', 'AUDIT'), f'Invalid pass kind: {pass_id}')
        require(receipt['head_sha'] == entry.get('head_sha', review['head_sha']),
                f'Pass receipt head differs from assignment: {pass_id}')
        require(receipt['status'] in ('COMPLETE', 'INCOMPLETE') and has_text(receipt['evidence']),
                f'Pass receipt needs a status and evidence: {pass_id}')
        rounds.setdefault(entry['round'], []).append((entry['kind'], receipt))
    require(sorted(rounds) == list(range(1, len(rounds) + 1)), 'Review rounds must be consecutive')
    return rounds


def review_rounds(rounds, adjudication, head):
    accepted = {decision['candidate_id'] for decision in adjudication['decisions'] if decision['status'] == 'ACCEPTED'}
    discovery = 0
    clean = 0
    incomplete = []
    for _, entries in sorted(rounds.items()):
        discovery += any(kind == 'DISCOVERY' for kind, _ in entries)
        unfinished = [receipt['id'] for _, receipt in entries if receipt['status'] != 'COMPLETE']
        incomplete.extend(unfinished)
        new_findings = any(candidate['id'] in accepted for _, receipt in entries for candidate in receipt['candidates'])
        if new_findings or unfinished:
            clean = 0
        elif any(kind == 'AUDIT' and receipt['head_sha'] == head for kind, receipt in entries):
            clean += 1
    return discovery, clean, incomplete


def reconcile_candidates(review, adjudication, passes, findings):
    candidates = set()
    for batch in passes:
        require(FULL_SHA.fullmatch(batch['head_sha']), 'Reviewer pass requires a full head SHA')
        require(isinstance(batch['candidates'], list), 'Reviewer pass requires a candidate array')
        for candidate in batch['candidates']:
            candidate_id = candidate['id']
            require(has_text(candidate_id) and candidate_id not in candidates, 'Invalid or duplicate candidate ID')
            require(has_text(candidate['evidence']), f'Candidate evidence required: {candidate_id}')
            candidates.add(candidate_id)

    findings = {finding['id'] for finding in findings}
    carried = {row['id'] for row in review.get('tracking', [])
               if review['phase'] == 'verification' and row['previous'] in ('OPEN', 'RESOLVED', 'REOPENED')}
    decisions = {}
    accepted = set()
    require(isinstance(adjudication['decisions'], list), 'Adjudication requires a decision array')
    for decision in adjudication['decisions']:
        candidate_id, status = decision['candidate_id'], decision['status']
        require(candidate_id in candidates and candidate_id not in decisions,
                f'Unknown or repeated candidate decision: {candidate_id}')
        require(status in ('ACCEPTED', 'DUPLICATE', 'REJECTED'), f'Invalid candidate decision: {candidate_id}')
        require(has_text(decision.get('reason')), f'Candidate decision needs a reason: {candidate_id}')
        if status != 'REJECTED':
            finding_id = decision.get('finding_id')
            require(finding_id in findings, f'Candidate decision must cite a reported finding: {candidate_id}')
            if status == 'ACCEPTED':
                require(finding_id not in accepted, f'Multiple accepted candidates for {finding_id}')
                accepted.add(finding_id)
        decisions[candidate_id] = status

    require(candidates == decisions.keys(), f'Undecided candidates: {sorted(candidates - decisions.keys())}')
    require(findings <= accepted | carried, f'Findings without accepted candidates: {sorted(findings - accepted - carried)}')
    counts = Counter(decisions.values())
    return (f'{len(candidates)} candidates reconciled. {counts["ACCEPTED"]} accepted, '
            f'{counts["DUPLICATE"]} duplicates, {counts["REJECTED"]} rejected.')


def file_coverage(review, scope):
    if scope is None:
        return ['Pinned file inventory unavailable.'], False
    require(all(scope[key] == review[key] for key in ('base_sha', 'head_sha')),
            'Pinned inventory does not match the reviewed base and head')
    files = {entry['paths'][-1]: ' → '.join(entry['paths']) for entry in scope['files']}
    coverage = {}
    for entry in review.get('file_coverage', []):
        path, status, evidence = entry['path'], entry['status'], entry['evidence']
        require(path in files, f'Coverage path is outside the pinned inventory: {path}')
        require(path not in coverage, f'Duplicate file coverage: {path}')
        require(status in ('REVIEWED', 'EXCLUDED', 'UNREVIEWED'), f'Invalid coverage status: {path}')
        require(has_text(evidence), f'File coverage evidence required: {path}')
        coverage[path] = (status, evidence)
    rows = [(label, *coverage.get(path, ('UNREVIEWED', 'No coverage entry')))
            for path, label in files.items()]
    reviewed = sum(status == 'REVIEWED' for _, status, _ in rows)
    excluded = sum(status == 'EXCLUDED' for _, status, _ in rows)
    unreviewed = len(rows) - reviewed - excluded
    summary = f'{reviewed}/{len(rows)} changed files reviewed. {excluded} excluded, {unreviewed} unreviewed.'
    details = ['<details>\n<summary>Changed-file coverage</summary>',
               table(['Path', 'Status', 'Evidence or reason'], rows), '</details>']
    return [summary, *details], unreviewed == 0


def lifecycle_coverage(review):
    obligations = {entry['id']: entry['status'] for entry in review['obligations']}
    rows = []
    for invariant in review.get('lifecycle', []):
        states = invariant['states']
        require(isinstance(states, dict) and states and all(has_text(value) for value in states.values()),
                'Lifecycle invariants need a state-to-obligation map')
        require(len(states) == len(set(states.values())), 'Assign a distinct obligation per lifecycle state')
        rows.extend((invariant['invariant'], state, obligation, obligations.get(obligation, 'UNVERIFIED'))
                    for state, obligation in states.items())
    if not rows:
        return [], True
    return ['### Lifecycle coverage', table(['Invariant', 'State', 'Obligation', 'Status'], rows)], all(
        status != 'UNVERIFIED' for _, _, _, status in rows)


def build_report(d, scope=None, accepted_findings=None, *, final_head=None, candidate_passes=(), assignments=None,
                 public=False, approval_policy: str | None = None):
    for k in ('pr', 'base_sha', 'head_sha', 'phase', 'risk', 'summary', 'round_cap', 'clean_required', 'budget_exhausted', 'obligations', 'checks', 'models', 'limitations', 'independence'):
        require(k in d, f'Missing field: {k}')
    require(re.fullmatch(r'[A-Za-z0-9_.:/#-]+', str(d['pr'])), 'Invalid PR identifier')
    for k in ('base_sha','head_sha'):
        require(re.fullmatch(r'[0-9a-fA-F]{7,64}', d[k]), f'Invalid {k}')
    require(d['phase'] in ('discovery','verification'), 'Invalid phase')
    require(d['risk'] in ('LOW','MEDIUM','HIGH','CRITICAL'), 'Invalid risk')
    for k in ('round_cap', 'clean_required'):
        require(type(d[k]) is int and d[k]>=0, f'Invalid {k}')
    require(type(d['budget_exhausted']) is bool, 'Invalid budget flag')
    for key in ('obligations','checks','models','limitations'):
        require(isinstance(d[key],list), f'{key} must be a list')
    obs = d['obligations']
    fix_from = scope.get('fix_from') if scope is not None else None
    if fix_from is not None:
        require(d['phase'] == 'verification' and d.get('previous_head') == fix_from,
                'Fix-only inventory must match the previous reviewed head')
    reconciliation = None
    discovery_rounds, clean_rounds, incomplete_passes = 0, 0, []
    if final_head is not None:
        require(FULL_SHA.fullmatch(final_head) and final_head == d['head_sha'] and FULL_SHA.fullmatch(d['base_sha']),
                'Final head must be the reviewed full SHA, with a full base SHA')
        require(scope is not None, 'Final reports require a pinned Git inventory')
        require(isinstance(accepted_findings, dict) and accepted_findings.get('head_sha') == final_head,
                'Final reports require adjudication for the final head')
        require(all(accepted_findings.get(key) == d[key] for key in ('pr', 'base_sha')),
                'Adjudication must match the reviewed PR and base')
        if d['phase'] == 'verification':
            require(FULL_SHA.fullmatch(d['previous_head']), 'Verification requires a full previous head SHA')
            if 'previous_base' in d:
                require(FULL_SHA.fullmatch(d['previous_base']), 'Verification requires a full previous base SHA')
        rounds = pass_receipts(d, assignments, candidate_passes)
    if isinstance(accepted_findings, dict):
        require(not accepted_findings.get('requires_adjudication'), 'Finding adjudication is incomplete')
        fs = accepted_findings['findings']
    else:
        fs = accepted_findings if accepted_findings is not None else d.get('findings', [])
    require(isinstance(fs, list), 'Expected a findings array')
    for items in (fs, obs):
        require(len({x['id'] for x in items}) == len(items), 'Duplicate IDs')
    if final_head is not None:
        reconciliation = reconcile_candidates(d, accepted_findings, candidate_passes, fs)
        discovery_rounds, clean_rounds, incomplete_passes = review_rounds(rounds, accepted_findings, final_head)
        require(discovery_rounds <= d['round_cap'], 'Discovery rounds exceed the round cap')
    for f in fs:
        require(f['severity'] in SEVERITIES and f['status'] in ('OPEN','RESOLVED','REOPENED'), 'Invalid finding severity/status')
        require(f['origin'] in ('ORIGINAL_PR','MISSED','INTRODUCED','PRE_EXISTING'), 'Invalid origin')
        require(type(f['blocking']) is bool, 'Invalid blocking flag')
        require(f['severity'] not in ('HIGH','CRITICAL') or f['blocking'] or f['origin']=='PRE_EXISTING', 'High/critical PR defect must block')
        for k in ('id','title','location','confidence','root_cause','failure','evidence','expected','fix','verification','blocking_rationale'):
            require(isinstance(f[k],str) and bool(f[k].strip()), f'Missing finding evidence: {k}')
    for o in obs:
        require(o['status'] in ('PASS','FAIL','NA','UNVERIFIED'), 'Invalid obligation status')
        require(bool(o['evidence'].strip()), 'Obligation evidence required')
    approval_policy = d.get('approval_policy') if approval_policy is None else approval_policy
    require(approval_policy is None or has_text(approval_policy), 'Approval policy requires a nonempty source')
    fresh_context_required = approval_policy is not None
    fresh_context_attested = d.get('fresh_context') is True
    check_results = list(d['checks'])
    if fresh_context_required:
        attestation = 'Attested at finalization' if fresh_context_attested else 'Finalization attestation missing'
        check_results.append({'name': 'Fresh-context review', 'required': True,
                              'result': 'PASS' if fresh_context_attested else 'NOT RUN',
                              'evidence': f'{attestation}. Required by {approval_policy}.'})
    for c in check_results:
        require(c['result'] in ('PASS','FAIL','NOT RUN') and type(c['required']) is bool, 'Invalid check')
    opened = [f for f in fs if f['status']!='RESOLVED']
    applicable = [o for o in obs if o['status']!='NA']
    examined = sum(o['status'] in ('PASS','FAIL') for o in applicable)
    coverage, files_complete = file_coverage(d, scope)
    lifecycle, lifecycle_complete = lifecycle_coverage(d)
    incomplete = (final_head is None or bool(incomplete_passes) or not files_complete or not lifecycle_complete or d['budget_exhausted']
                  or not obs or examined != len(applicable)
                  or clean_rounds < d['clean_required'] or any(c['required'] and c['result']=='NOT RUN' for c in check_results))
    blocked = any(f['blocking'] for f in opened) or any(o['status']=='FAIL' for o in obs) or any(c['required'] and c['result']=='FAIL' for c in check_results)
    verdict = 'CHANGES_REQUIRED' if blocked else 'INCOMPLETE' if incomplete else 'NO_BLOCKING_FINDINGS'
    human = d['risk']=='CRITICAL'
    title = 'AI Fix Verification' if fix_from else 'AI PR Review'
    scope_label = 'Fix delta and listed checks' if fix_from else 'Full PR or branch' if scope is not None else 'Unverified'
    metadata = [
        ('PR', d['pr']), ('Base / head', f"{d['base_sha']} / {d['head_sha']}"), ('Scope', scope_label),
        ('Report', 'Finalized' if final_head else 'Draft'), ('Phase', d['phase']), ('Risk', d['risk']),
        ('Discovery rounds', f"{discovery_rounds}/{d['round_cap']}"), ('Clean rounds', f"{clean_rounds}/{d['clean_required']}"),
        ('Human review', 'Required' if human else 'Not required by skill'), ('Review incomplete', 'Yes' if incomplete else 'No'),
    ]
    verification = d['phase'] == 'verification'
    tracking = []
    prior_base = d.get('previous_base')
    if verification:
        require(all(key in d for key in ('previous_head', 'tracking', 'invalidated_obligations')),
                'Verification requires previous_head, tracking, invalidated_obligations')
        tracking = d['tracking']
    resolved = [f for f in fs if f['status'] == 'RESOLVED']
    blockers = [f for f in opened if f['blocking']]
    ordered = sorted(fs, key=lambda f: SEVERITIES.index(f['severity']))
    ledger = table(['ID', 'Obligation', 'Evidence', 'Status'],
                   [(o['id'], o['obligation'], o['evidence'], o['status']) for o in obs])
    obligation_count = f'{examined}/{len(applicable)} applicable obligations examined. This is not proof of correctness.'
    checks = table(['Check', 'Required', 'Result', 'Evidence'],
                   [(c['name'], c['required'], c['result'], c['evidence']) for c in check_results]) if check_results else 'No checks recorded.'
    limitations = list(d['limitations'])
    if incomplete_passes:
        limitations.append('Incomplete passes: ' + ', '.join(incomplete_passes))
    if final_head is None:
        limitations.append('Draft. Verify the final head and adjudicate reviewer passes to finalize.')
    if accepted_findings is None:
        limitations.append('Accepted finding inventory unavailable.')
    limits = '\n'.join('- ' + cell(x) for x in limitations) or 'None reported.'
    warnings = ' '.join(message for applies, message in (
        (human, 'Human review required.'), (incomplete, 'Review remains incomplete.'),
        (fresh_context_required and not fresh_context_attested, 'Fresh-context review attestation required for approval.'),
    ) if applies)
    if public:
        headline = {'CHANGES_REQUIRED': 'Changes requested', 'INCOMPLETE': 'Review incomplete',
                    'NO_BLOCKING_FINDINGS': 'No blocking findings'}[verdict]
        if fix_from:
            headline = 'Fix verdict — ' + headline
        counts = [f'`{d["head_sha"][:8]}`', f'{len(blockers)} blocking findings',
                  f'{len(opened) - len(blockers)} nonblocking']
        check_counts = Counter(c['result'] for c in check_results)
        check_summary = ', '.join(f'{check_counts[result]} {label}' for result, label in
                                  [('PASS', 'passed'), ('FAIL', 'failed'), ('NOT RUN', 'not run')] if check_counts[result])
        lines = [f'## {headline}', ' · '.join(counts), cell(d['summary']), warnings,
                 f'**Verification:** {check_summary or "No checks recorded"}']
        failed_obligations = sum(o['status'] == 'FAIL' for o in obs)
        if blocked and not blockers and failed_obligations:
            lines.append(f'**Failed obligations:** {failed_obligations}')
        if verification:
            previous_ids = {row['id'] for row in tracking if row['previous'] in ('OPEN', 'REOPENED', 'RESOLVED')}
            still_open = sum(f['id'] in previous_ids for f in opened)
            new = len(opened) - still_open
            newly_resolved = sum(row['previous'] in ('OPEN', 'REOPENED') and row['current'] == 'RESOLVED' for row in tracking)
            lines.append(f'**Re-review:** {new} new · {still_open} carried or reopened · {newly_resolved} resolved this round')
        groups = public_findings(ordered, tracking)
        lines += groups['blockers']
        if groups['notes']:
            lines.append(details(f'Nonblocking findings · {len(opened) - len(blockers)}', *groups['notes']))
        if resolved:
            lines.append(details(f'Resolved findings · {len(resolved)}', *groups['resolved']))
        lines.append(details('Verification checks', checks))
        lines.append(details('Coverage and evidence ledger', *coverage, *lifecycle, obligation_count, ledger))
        context = [table(['Metadata', 'Value'], metadata)]
        if reconciliation:
            context.append(reconciliation)
        if verification:
            if prior_base:
                context.append(f"**Previous base:** `{cell(prior_base)}`")
            context += [f"**Previous head:** `{cell(d['previous_head'])}`",
                        '**Invalidated obligations:** ' + cell(d['invalidated_obligations'])]
            ids = {f['id'] for f in fs}
            other_history = [(t['id'], t['previous'], t['current'], t['evidence']) for t in tracking if t['id'] not in ids]
            if other_history:
                context.append(table(['ID', 'Previous', 'Current', 'Evidence'], other_history))
        lines.append(details('Review scope and limitations', *context, '### Limitations', limits))
    else:
        totals = [(label, *(sum(f['severity'] == severity for f in group) for severity in SEVERITIES))
                  for label, group in [('Open', opened), ('Resolved', resolved)]]
        lines = [f'# {title} — {verdict}', table(['Metadata', 'Value'], metadata),
                 '## Executive summary', cell(d['summary']), table(['Findings', *SEVERITIES], totals), '## Actionable findings']
        if reconciliation:
            lines.append(reconciliation)
        if not fs:
            lines.append('No actionable findings identified within the reviewed scope.')
        for finding in ordered:
            lines += [finding_heading(finding), finding_fields(finding)]
        lines += ['## Review coverage', *coverage, *lifecycle, obligation_count, details('Evidence ledger', ledger),
                  '## Verification checks', checks]
        lines += ['## Review execution and cost','<details>\n<summary>Models, effort and usage</summary>',table(['Role / round','Actual model','Actual effort','New findings'],[(m['role'],m.get('model','unknown'),m.get('effort','unknown'),m.get('new_findings','unknown')) for m in d['models']]),f"- Independence: {cell(d['independence'])}\n- Usage: {cell(d.get('usage','unavailable'))}\n- Budget exhausted: {d['budget_exhausted']}",'</details>']
        if verification:
            lines.append('## Remediation tracking')
            if prior_base:
                lines.append(f'Previous base: {cell(prior_base)}')
            lines += [f"Previous head: {cell(d['previous_head'])}",table(['ID','Previous','Current','Evidence'],[(t['id'],t['previous'],t['current'],t['evidence']) for t in tracking]),'New finding origins: '+', '.join(f'{origin}: '+(', '.join(cell(f['id']) for f in fs if f['origin']==origin) or 'none') for origin in ('MISSED','INTRODUCED','PRE_EXISTING')),'Invalidated obligations: '+cell(d['invalidated_obligations'])]
        lines += ['## Limitations', limits, '## Fix verdict' if fix_from else '## Merge recommendation', f'**{verdict}**',
                  'Resolve blocking findings and failed checks.' if blocked else 'Complete outstanding coverage and checks.' if incomplete else 'No blocking findings identified in the reviewed scope.',
                  'Human review required.' if human else '', 'Review remains incomplete.' if incomplete else '']
    lines.append(review_marker(d['pr']))
    summary = [f'**{title} — {verdict}** at `{d["head_sha"][:8]}`.']
    if blockers:
        summary.extend(['', *(f'- **{cell(f["id"])} {cell(f["title"])}** — {cell(f["location"])}' for f in blockers)])
    if incomplete:
        summary.extend(['', 'Review coverage is incomplete.'])

    event = 'COMMENT' if final_head else None
    if final_head and verdict == 'CHANGES_REQUIRED':
        event = 'REQUEST_CHANGES'
    elif verdict == 'NO_BLOCKING_FINDINGS' and not (fix_from or human):
        event = 'APPROVED'
    return Report('\n\n'.join(x for x in lines if x) + '\n', '\n'.join(summary) + '\n', event, verdict)


def render(*args, **kwargs):
    return build_report(*args, **kwargs).markdown

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input', type=Path)
    p.add_argument('--scope', type=Path, help='Pinned Git inventory from collect')
    p.add_argument('--accepted-findings', type=Path, help='Adjudicated findings and candidate decisions')
    p.add_argument('--candidate-pass', type=Path, action='append', default=[], help='One reviewer pass JSON file (repeat for all passes)')
    p.add_argument('--assignments', type=Path, help='Pinned plan listing the required pass receipts')
    p.add_argument('--final-head', help='Full SHA from the final checked-out commit or PR head')
    p.add_argument('--public', action='store_true', help='Render a compact PR comment with collapsible details')
    p.add_argument('--summary-output', type=Path, help='Write a summary using the original finding links')
    p.add_argument('-o', '--output', type=Path)
    a=p.parse_args()
    try:
        scope = json.loads(a.scope.read_text()) if a.scope else None
        accepted = json.loads(a.accepted_findings.read_text()) if a.accepted_findings else None
        passes = [json.loads(path.read_text()) for path in a.candidate_pass]
        assignments = json.loads(a.assignments.read_text()) if a.assignments else None
        report = build_report(json.loads(a.input.read_text()), scope, accepted, final_head=a.final_head,
                              candidate_passes=passes, assignments=assignments, public=a.public)
        if a.output: a.output.write_text(report.markdown)
        else: print(report.markdown, end='')
        if a.summary_output: a.summary_output.write_text(report.summary)
    except (ValueError,KeyError,TypeError,AttributeError,OSError) as e: p.exit(2,f'Invalid review input: {e}\n')
if __name__=='__main__': main()
