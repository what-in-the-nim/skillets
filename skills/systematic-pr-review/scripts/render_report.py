#!/usr/bin/env python3
"""Render review JSON to Markdown; no dependencies or network access."""
import argparse
import json
from pathlib import Path
import re

SEVERITIES = ('CRITICAL', 'HIGH', 'MEDIUM', 'LOW')

def cell(value):
    return str(value).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('|', r'\|').replace('\n', ' ').replace('\r', ' ')

def table(headers, rows):
    return '\n'.join(['| ' + ' | '.join(headers) + ' |', '| ' + ' | '.join(['---'] * len(headers)) + ' |'] + ['| ' + ' | '.join(map(cell, row)) + ' |' for row in rows])

def require(condition, message):
    if not condition:
        raise ValueError(message)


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
        require(isinstance(evidence, str) and evidence.strip(), f'File coverage evidence required: {path}')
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


def render(d, scope=None, accepted_findings=None):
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
    incomplete = (not files_complete or accepted_findings is None or d['budget_exhausted']
                  or not obs or examined != len(applicable)
                  or d['clean_rounds'] < d['clean_required'] or any(c['required'] and c['result']=='NOT RUN' for c in d['checks']))
    blocked = any(f['blocking'] for f in opened) or any(o['status']=='FAIL' for o in obs) or any(c['required'] and c['result']=='FAIL' for c in d['checks'])
    verdict = 'CHANGES_REQUIRED' if blocked else 'INCOMPLETE' if incomplete else 'NO_BLOCKING_FINDINGS'
    human = d['risk']=='CRITICAL'
    lines = [f'# AI PR Review — {verdict}', table(['Metadata','Value'], [('PR',d['pr']),('Base / head',d['base_sha']+' / '+d['head_sha']),('Phase',d['phase']),('Risk',d['risk']),('Rounds',f"{d['rounds']}/{d['round_cap']}"),('Clean rounds',f"{d['clean_rounds']}/{d['clean_required']}"),('Human review','Required' if human else 'Not required by skill'),('Review incomplete','Yes' if incomplete else 'No')]), '## Executive summary',cell(d['summary']),table(['Findings',*SEVERITIES],[(label,*[sum(f['severity']==s for f in items) for s in SEVERITIES]) for label,items in [('Open',opened),('Resolved',[f for f in fs if f['status']=='RESOLVED'])]]),'## Actionable findings']
    if not fs: lines.append('No actionable findings identified within the reviewed scope.')
    for f in sorted(fs,key=lambda f: SEVERITIES.index(f['severity'])):
        lines.append(f"### [{f['severity']}] {cell(f['id'])} — {cell(f['title'])}")
        lines.append('\n'.join(f'- **{label}:** {cell(f[k])}' for label,k in [('Location','location'),('Status','status'),('Origin','origin'),('Blocking','blocking'),('Blocking rationale','blocking_rationale'),('Confidence','confidence'),('Root cause','root_cause'),('Failure scenario','failure'),('Evidence','evidence'),('Expected behavior','expected'),('Recommended fix','fix'),('Verification','verification')]))
    lines += ['## Review coverage', *coverage, f'{examined}/{len(applicable)} applicable obligations examined. This is not proof of correctness.','<details>\n<summary>Evidence ledger</summary>',table(['ID','Obligation','Evidence','Status'],[(o['id'],o['obligation'],o['evidence'],o['status']) for o in obs]),'</details>','## Verification checks',table(['Check','Required','Result','Evidence'],[(c['name'],c['required'],c['result'],c['evidence']) for c in d['checks']]) if d['checks'] else 'No checks recorded.','## Review execution and cost','<details>\n<summary>Models, effort and usage</summary>',table(['Role / round','Actual model','Actual effort','New findings'],[(m['role'],m.get('model','unknown'),m.get('effort','unknown'),m.get('new_findings','unknown')) for m in d['models']]),f"- Independence: {cell(d['independence'])}\n- Usage: {cell(d.get('usage','unavailable'))}\n- Budget exhausted: {d['budget_exhausted']}",'</details>']
    if d['phase']=='verification':
        require('previous_head' in d and 'tracking' in d and 'invalidated_obligations' in d,'Verification requires previous_head, tracking, invalidated_obligations')
        lines += ['## Remediation tracking',f"Previous head: {cell(d['previous_head'])}",table(['ID','Previous','Current','Evidence'],[(t['id'],t['previous'],t['current'],t['evidence']) for t in d['tracking']]),'New finding origins: '+', '.join(f'{origin}: '+(', '.join(cell(f['id']) for f in fs if f['origin']==origin) or 'none') for origin in ('MISSED','INTRODUCED','PRE_EXISTING')),'Invalidated obligations: '+cell(d['invalidated_obligations'])]
    limitations = list(d['limitations'])
    if accepted_findings is None:
        limitations.append('Accepted finding inventory unavailable.')
    lines += ['## Limitations', '\n'.join('- '+cell(x) for x in limitations) or 'None reported.', '## Merge recommendation',f'**{verdict}**', 'Resolve blocking findings and failed checks.' if blocked else 'Complete outstanding coverage and checks.' if incomplete else 'No blocking findings identified; not a guarantee of correctness.', 'Human review required.' if human else '', 'Review remains incomplete.' if incomplete else '', f"<!-- systematic-pr-review: {d['pr']} -->"]
    return '\n\n'.join(x for x in lines if x)+'\n'

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input', type=Path)
    p.add_argument('--scope', type=Path, help='Pinned Git inventory from collect')
    p.add_argument('--accepted-findings', type=Path, help='Validated finding inventory from adjudication')
    p.add_argument('-o', '--output', type=Path)
    a=p.parse_args()
    try:
        scope = json.loads(a.scope.read_text()) if a.scope else None
        accepted = json.loads(a.accepted_findings.read_text()) if a.accepted_findings else None
        report=render(json.loads(a.input.read_text()), scope, accepted)
        if a.output: a.output.write_text(report)
        else: print(report,end='')
    except (ValueError,KeyError,TypeError,AttributeError,OSError) as e: p.exit(2,f'Invalid review input: {e}\n')
if __name__=='__main__': main()
