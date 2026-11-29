#!/usr/bin/env python3
"""Render review JSON to Markdown; no dependencies or network access."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

SEVERITIES = ('CRITICAL', 'HIGH', 'MEDIUM', 'LOW')
FULL_SHA = re.compile(r'(?:[0-9a-f]{40}|[0-9a-f]{64})')

def cell(value):
    return str(value).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('|', r'\|').replace('\n', ' ').replace('\r', ' ')

def table(headers, rows):
    return '\n'.join(['| ' + ' | '.join(headers) + ' |', '| ' + ' | '.join(['---'] * len(headers)) + ' |'] + ['| ' + ' | '.join(map(cell, row)) + ' |' for row in rows])

def require(condition, message):
    if not condition:
        raise ValueError(message)


def has_text(value):
    return isinstance(value, str) and bool(value.strip())


def review_marker(pr, scope):
    suffix = ' fix-only' if scope and scope.get('fix_from') else ''
    return f'<!-- systematic-pr-review: {pr}{suffix} -->'


def reconcile_candidates(review, adjudication, passes):
    require(any(batch['head_sha'] == review['head_sha'] for batch in passes),
            'A reviewer pass for the final head is required')
    candidates = set()
    for batch in passes:
        require(FULL_SHA.fullmatch(batch['head_sha']), 'Reviewer pass requires a full head SHA')
        require(isinstance(batch['candidates'], list), 'Reviewer pass requires a candidate array')
        for candidate in batch['candidates']:
            candidate_id = candidate['id']
            require(has_text(candidate_id) and candidate_id not in candidates, 'Invalid or duplicate candidate ID')
            require(has_text(candidate['evidence']), f'Candidate evidence required: {candidate_id}')
            candidates.add(candidate_id)

    findings = {finding['id'] for finding in review['findings']}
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


def render(d, scope=None, accepted_findings=None, *, final_head=None, candidate_passes=()):
    for k in ('pr', 'base_sha', 'head_sha', 'phase', 'risk', 'summary', 'rounds', 'round_cap', 'clean_rounds', 'clean_required', 'budget_exhausted', 'findings', 'obligations', 'checks', 'models', 'limitations', 'independence'):
        require(k in d, f'Missing field: {k}')
    require(re.fullmatch(r'[A-Za-z0-9_.:/#-]+', str(d['pr'])), 'Invalid PR identifier')
    for k in ('base_sha','head_sha'):
        require(re.fullmatch(r'[0-9a-fA-F]{7,64}', d[k]), f'Invalid {k}')
    require(d['phase'] in ('discovery','verification'), 'Invalid phase')
    require(d['risk'] in ('LOW','MEDIUM','HIGH','CRITICAL'), 'Invalid risk')
    for k in ('rounds','round_cap','clean_rounds','clean_required'):
        require(type(d[k]) is int and d[k]>=0, f'Invalid {k}')
    require(d['clean_rounds'] <= d['rounds'] <= d['round_cap'], 'Invalid round counts')
    require(type(d['budget_exhausted']) is bool, 'Invalid budget flag')
    for key in ('findings','obligations','checks','models','limitations'):
        require(isinstance(d[key],list), f'{key} must be a list')
    fs, obs = d['findings'], d['obligations']
    for items in (fs,obs):
        require(len({x['id'] for x in items}) == len(items), 'Duplicate IDs')
    fix_from = scope.get('fix_from') if scope is not None else None
    if fix_from is not None:
        require(d['phase'] == 'verification' and d.get('previous_head') == fix_from,
                'Fix-only inventory must match the previous reviewed head')
    reconciliation = None
    if final_head is not None:
        require(FULL_SHA.fullmatch(final_head) and final_head == d['head_sha'] and FULL_SHA.fullmatch(d['base_sha']),
                'Final head must be the reviewed full SHA, with a full base SHA')
        require(scope is not None, 'Final reports require a pinned Git inventory')
        require(isinstance(accepted_findings, dict) and accepted_findings.get('head_sha') == final_head,
                'Final reports require adjudication for the final head')
        if d['phase'] == 'verification':
            require(FULL_SHA.fullmatch(d['previous_head']), 'Verification requires a full previous head SHA')
        reconciliation = reconcile_candidates(d, accepted_findings, candidate_passes)
    if accepted_findings is not None:
        if isinstance(accepted_findings, dict):
            require(not accepted_findings.get('requires_adjudication'), 'Finding adjudication is incomplete')
            accepted_findings = accepted_findings['findings']
        require(isinstance(accepted_findings, list), 'Expected an accepted findings array')
        accepted_by_id = {finding['id']: finding for finding in accepted_findings}
        require(len(accepted_by_id) == len(accepted_findings), 'Duplicate accepted finding IDs')
        reported_ids = {finding['id'] for finding in fs}
        require(accepted_by_id.keys() == reported_ids,
                f'Finding inventory mismatch: missing={sorted(accepted_by_id.keys() - reported_ids)}, '
                f'unexpected={sorted(reported_ids - accepted_by_id.keys())}')
        for finding in fs:
            accepted = accepted_by_id[finding['id']]
            for field in ('severity', 'status', 'blocking'):
                require(finding[field] == accepted[field], f'{finding["id"]} changed {field} after adjudication')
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
    for c in d['checks']:
        require(c['result'] in ('PASS','FAIL','NOT RUN') and type(c['required']) is bool, 'Invalid check')
    opened = [f for f in fs if f['status']!='RESOLVED']
    applicable = [o for o in obs if o['status']!='NA']
    examined = sum(o['status'] in ('PASS','FAIL') for o in applicable)
    coverage, files_complete = file_coverage(d, scope)
    lifecycle, lifecycle_complete = lifecycle_coverage(d)
    incomplete = (final_head is None or not files_complete or not lifecycle_complete or d['budget_exhausted']
                  or not obs or examined != len(applicable)
                  or d['clean_rounds'] < d['clean_required'] or any(c['required'] and c['result']=='NOT RUN' for c in d['checks']))
    blocked = any(f['blocking'] for f in opened) or any(o['status']=='FAIL' for o in obs) or any(c['required'] and c['result']=='FAIL' for c in d['checks'])
    verdict = 'CHANGES_REQUIRED' if blocked else 'INCOMPLETE' if incomplete else 'NO_BLOCKING_FINDINGS'
    human = d['risk']=='CRITICAL'
    title = 'AI Fix Verification' if fix_from else 'AI PR Review'
    scope_label = 'Fix delta and listed checks' if fix_from else 'Full PR or branch' if scope is not None else 'Unverified'
    metadata = [
        ('PR', d['pr']), ('Base / head', f"{d['base_sha']} / {d['head_sha']}"), ('Scope', scope_label),
        ('Report', 'Finalized' if final_head else 'Draft'), ('Phase', d['phase']), ('Risk', d['risk']),
        ('Rounds', f"{d['rounds']}/{d['round_cap']}"), ('Clean rounds', f"{d['clean_rounds']}/{d['clean_required']}"),
        ('Human review', 'Required' if human else 'Not required by skill'), ('Review incomplete', 'Yes' if incomplete else 'No'),
    ]
    totals = []
    for label, group in [('Open', opened), ('Resolved', [f for f in fs if f['status'] == 'RESOLVED'])]:
        totals.append((label, *(sum(f['severity'] == severity for f in group) for severity in SEVERITIES)))
    lines = [f'# {title} — {verdict}', table(['Metadata', 'Value'], metadata),
             '## Executive summary', cell(d['summary']), table(['Findings', *SEVERITIES], totals), '## Actionable findings']
    if reconciliation:
        lines.append(reconciliation)
    if not fs: lines.append('No actionable findings identified within the reviewed scope.')
    for f in sorted(fs,key=lambda f: SEVERITIES.index(f['severity'])):
        lines.append(f"### [{f['severity']}] {cell(f['id'])} — {cell(f['title'])}")
        lines.append('\n'.join(f'- **{label}:** {cell(f[k])}' for label,k in [('Location','location'),('Status','status'),('Origin','origin'),('Blocking','blocking'),('Blocking rationale','blocking_rationale'),('Confidence','confidence'),('Root cause','root_cause'),('Failure scenario','failure'),('Evidence','evidence'),('Expected behavior','expected'),('Recommended fix','fix'),('Verification','verification')]))
    lines += ['## Review coverage', *coverage, *lifecycle, f'{examined}/{len(applicable)} applicable obligations examined. This is not proof of correctness.','<details>\n<summary>Evidence ledger</summary>',table(['ID','Obligation','Evidence','Status'],[(o['id'],o['obligation'],o['evidence'],o['status']) for o in obs]),'</details>','## Verification checks',table(['Check','Required','Result','Evidence'],[(c['name'],c['required'],c['result'],c['evidence']) for c in d['checks']]) if d['checks'] else 'No checks recorded.','## Review execution and cost','<details>\n<summary>Models, effort and usage</summary>',table(['Role / round','Actual model','Actual effort','New findings'],[(m['role'],m.get('model','unknown'),m.get('effort','unknown'),m.get('new_findings','unknown')) for m in d['models']]),f"- Independence: {cell(d['independence'])}\n- Usage: {cell(d.get('usage','unavailable'))}\n- Budget exhausted: {d['budget_exhausted']}",'</details>']
    if d['phase']=='verification':
        require('previous_head' in d and 'tracking' in d and 'invalidated_obligations' in d,'Verification requires previous_head, tracking, invalidated_obligations')
        lines += ['## Remediation tracking',f"Previous head: {cell(d['previous_head'])}",table(['ID','Previous','Current','Evidence'],[(t['id'],t['previous'],t['current'],t['evidence']) for t in d['tracking']]),'New finding origins: '+', '.join(f'{origin}: '+(', '.join(cell(f['id']) for f in fs if f['origin']==origin) or 'none') for origin in ('MISSED','INTRODUCED','PRE_EXISTING')),'Invalidated obligations: '+cell(d['invalidated_obligations'])]
    limitations = list(d['limitations'])
    if final_head is None:
        limitations.append('Draft. Verify the final head and adjudicate reviewer passes to finalize.')
    if accepted_findings is None:
        limitations.append('Accepted finding inventory unavailable.')
    lines += ['## Limitations', '\n'.join('- '+cell(x) for x in limitations) or 'None reported.', '## Fix verdict' if fix_from else '## Merge recommendation',f'**{verdict}**', 'Resolve blocking findings and failed checks.' if blocked else 'Complete outstanding coverage and checks.' if incomplete else 'No blocking findings identified in the reviewed scope.', 'Human review required.' if human else '', 'Review remains incomplete.' if incomplete else '', review_marker(d['pr'], scope)]
    return '\n\n'.join(x for x in lines if x)+'\n'

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input', type=Path)
    p.add_argument('--scope', type=Path, help='Pinned Git inventory from collect')
    p.add_argument('--accepted-findings', type=Path, help='Adjudicated findings and candidate decisions')
    p.add_argument('--candidate-pass', type=Path, action='append', default=[], help='One reviewer pass JSON file (repeat for all passes)')
    p.add_argument('--final-head', help='Full SHA from the final checked-out commit or PR head')
    p.add_argument('-o', '--output', type=Path)
    a=p.parse_args()
    try:
        scope = json.loads(a.scope.read_text()) if a.scope else None
        accepted = json.loads(a.accepted_findings.read_text()) if a.accepted_findings else None
        passes = [json.loads(path.read_text()) for path in a.candidate_pass]
        report = render(json.loads(a.input.read_text()), scope, accepted,
                        final_head=a.final_head, candidate_passes=passes)
        if a.output: a.output.write_text(report)
        else: print(report,end='')
    except (ValueError,KeyError,TypeError,AttributeError,OSError) as e: p.exit(2,f'Invalid review input: {e}\n')
if __name__=='__main__': main()
