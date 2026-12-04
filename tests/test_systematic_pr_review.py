import sys, unittest, tempfile, subprocess
from pathlib import Path
SKILL_DIR = Path(__file__).resolve().parents[1] / 'skills' / 'systematic-pr-review'
sys.path.insert(0, str(SKILL_DIR / 'scripts'))
from review_tools import collect,plan,merge,compare,usage
from render_report import build_report, render
import json


def finalized(review, scope, adjudication, *passes, assignments=None, public=False):
    if assignments is None:
        assignments = {**scope, 'passes': [{'id': receipt['id'], 'head_sha': receipt['head_sha'],
                                            'round': n, 'kind': 'DISCOVERY'}
                                           for n, receipt in enumerate(passes, start=1)]}
    return build_report(review, scope, adjudication, final_head=review['head_sha'],
                        candidate_passes=passes, assignments=assignments, public=public)


def empty_receipt(review):
    return {**review, 'findings': [], 'decisions': [], 'candidates': [], 'clean_required': 0}


class Tests(unittest.TestCase):
    def test_plan(self): self.assertEqual(plan('HIGH','openai')['roles']['discovery'],['Sol','high'])
    def test_merge(self):
        r=merge([],[[{'fingerprint':'a','title':'x'},{'fingerprint':'a','title':'y'}]])
        self.assertEqual(len(r['findings']),1); self.assertEqual(len(r['requires_adjudication']),1)
    def test_compare(self):
        a={'pr':'1','base_sha':'a','head_sha':'b','findings':[{'id':'F-001','status':'OPEN'}]}; b={**a,'head_sha':'c','findings':[]}
        self.assertEqual(compare(a,b)['missing_ids'],['F-001'])
    def test_usage(self): self.assertEqual(usage([{'input_tokens':10},{}])['totals']['input_tokens'],{'known_total':10,'missing_records':1})
    def test_collect(self):
        with tempfile.TemporaryDirectory() as d:
            def g(*a): subprocess.run(['git','-C',d,*a],check=True,capture_output=True)
            g('init'); g('config','user.email','test@example.com'); g('config','user.name','Test'); g('commit','--allow-empty','-m','base'); Path(d,'a file').write_text('x'); g('add','.'); g('commit','-m','head')
            self.assertEqual(collect(d,'HEAD~1','HEAD')['files'],[{'status':'A','paths':['a file']}])
            Path(d, 'fix.py').write_text('fix\n')
            g('add', 'fix.py')
            g('commit', '-m', 'fix')
            full = collect(d, 'HEAD~2', 'HEAD')
            fix = collect(d, 'HEAD~2', 'HEAD', 'HEAD^')
            self.assertEqual(fix['base_sha'], full['base_sha'])
            self.assertEqual(fix['files'], [{'status': 'A', 'paths': ['fix.py']}])
            self.assertEqual(len(full['files']), 2)

    def test_render(self):
        review = json.loads((SKILL_DIR / 'example.json').read_text())
        scope = json.loads((SKILL_DIR / 'example-scope.json').read_text())
        audit = json.loads((SKILL_DIR / 'example-audit.json').read_text())
        report = finalized(review, scope, review, review, audit, assignments=review)
        self.assertEqual(report.markdown, (SKILL_DIR / 'example-report.md').read_text())
        self.assertIn(review['findings'][0]['location'], report.summary)

    def test_omitted_changed_path_prevents_clean_verdict(self):
        review = json.loads((SKILL_DIR / 'example.json').read_text())
        scope = json.loads((SKILL_DIR / 'example-scope.json').read_text())
        review['findings'] = []
        review['obligations'][0]['status'] = 'PASS'
        review['checks'][0]['result'] = 'PASS'
        review['clean_required'] = 0
        empty = empty_receipt(review)
        self.assertTrue(finalized(review, scope, empty, empty).markdown.startswith('# AI PR Review — NO_BLOCKING_FINDINGS'))

        migration = 'migrations/001_cleanup.sql'
        scope['files'].append({'status': 'A', 'paths': [migration]})
        incomplete = finalized(review, scope, empty, empty).markdown
        self.assertTrue(incomplete.startswith('# AI PR Review — INCOMPLETE'))
        self.assertIn(f'| {migration} | UNREVIEWED | No coverage entry |', incomplete)
        self.assertTrue(render(review, scope).startswith('# AI PR Review — INCOMPLETE'))
        scope['head_sha'] = 'c' * 40
        with self.assertRaisesRegex(ValueError, 'does not match the reviewed base and head'):
            render(review, scope, [])

    def test_finalize_rejects_stale_head_and_undecided_candidates(self):
        review = json.loads((SKILL_DIR / 'example.json').read_text())
        scope = json.loads((SKILL_DIR / 'example-scope.json').read_text())
        with self.assertRaisesRegex(ValueError, 'Final head must be the reviewed full SHA'):
            render(review, scope, review, final_head='c' * 40, candidate_passes=[review])

        earlier_pass = {'id': 'earlier', 'head_sha': 'c' * 40, 'status': 'COMPLETE', 'evidence': 'Completed lifecycle review', 'candidates': [
            {'id': 'P0-C1', 'evidence': 'Traced the same duplicate cleanup'},
            {'id': 'P0-C2', 'evidence': 'Suspected a duplicate terminal event'},
        ]}
        with self.assertRaisesRegex(ValueError, 'A reviewer pass for the final head is required'):
            finalized(review, scope, review, earlier_pass)
        with self.assertRaisesRegex(ValueError, 'Undecided candidates:.*P0-C1.*P0-C2'):
            finalized(review, scope, review, review, earlier_pass)

        decisions = [*review['decisions'],
                     {'candidate_id': 'P0-C1', 'status': 'DUPLICATE', 'finding_id': 'F-001', 'reason': 'Same root cause'},
                     {'candidate_id': 'P0-C2', 'status': 'REJECTED', 'reason': ''}]
        with self.assertRaisesRegex(ValueError, 'Candidate decision needs a reason: P0-C2'):
            finalized(review, scope, {**review, 'decisions': decisions}, review, earlier_pass)
        decisions[-1]['reason'] = 'The terminal latch prevents the second event'
        report = finalized(review, scope, {**review, 'decisions': decisions}, review, earlier_pass).markdown
        self.assertIn('3 candidates reconciled. 1 accepted, 1 duplicates, 1 rejected.', report)

    def test_clean_round_requires_its_assigned_audit_receipt(self):
        review = json.loads((SKILL_DIR / 'example.json').read_text())
        scope = json.loads((SKILL_DIR / 'example-scope.json').read_text())
        audit = json.loads((SKILL_DIR / 'example-audit.json').read_text())
        review['clean_rounds'] = 1
        review['checks'][0]['result'] = 'PASS'
        with self.assertRaisesRegex(ValueError, r"Pass receipts mismatch: missing=\['audit'\]"):
            finalized(review, scope, review, review, assignments=review)
        unfinished = {**audit, 'status': 'INCOMPLETE', 'evidence': 'Timing probe unavailable'}
        report = finalized(review, scope, review, review, unfinished, assignments=review).markdown
        self.assertIn('| Clean rounds | 0/1 |', report)
        self.assertIn('Incomplete passes: audit', report)
        self.assertIn('| Review incomplete | Yes |', report)

        report = finalized(review, scope, review, review, audit, assignments=review).markdown
        self.assertIn('| Clean rounds | 1/1 |', report)
        self.assertIn('| Review incomplete | No |', report)

    def test_fix_verdict_requires_adjacent_lifecycle_evidence(self):
        review = json.loads((SKILL_DIR / 'example.json').read_text())
        scope = json.loads((SKILL_DIR / 'example-scope.json').read_text())
        scope['fix_from'] = 'c' * 40
        review.update(phase='verification', previous_head=scope['fix_from'], tracking=[],
                      invalidated_obligations='Caller cleanup changed', findings=[], checks=[], clean_required=0,
                      lifecycle=[{'invariant': 'Retain caller ownership',
                                  'states': {'pending': 'O-001', 'acknowledged': 'O-002'}}])
        review['obligations'][0]['status'] = 'PASS'
        empty = empty_receipt(review)
        incomplete = finalized(review, scope, empty, empty).markdown
        self.assertTrue(incomplete.startswith('# AI Fix Verification — INCOMPLETE'))
        self.assertIn('| Retain caller ownership | acknowledged | O-002 | UNVERIFIED |', incomplete)

        review['obligations'].append({'id': 'O-002', 'obligation': 'Retain acknowledged caller until confirmed',
                                      'status': 'PASS', 'evidence': 'Failed hangup leaves caller registered'})
        complete = finalized(review, scope, empty, empty).markdown
        self.assertTrue(complete.startswith('# AI Fix Verification — NO_BLOCKING_FINDINGS'))
        self.assertIn('## Fix verdict', complete)
        self.assertNotIn('## Merge recommendation', complete)
        self.assertTrue(complete.rstrip().endswith('<!-- systematic-pr-review: 142 -->'))
        with self.assertRaisesRegex(ValueError, 'must match the previous reviewed head'):
            finalized(review, {**scope, 'fix_from': 'd' * 40}, empty, empty)

    def test_report_uses_all_adjudicated_findings_and_their_original_evidence(self):
        review = json.loads((SKILL_DIR / 'example.json').read_text())
        scope = json.loads((SKILL_DIR / 'example-scope.json').read_text())
        accepted = [{**review['findings'][0], 'id': f'F-{n:03}', 'title': f'Finding {n}'} for n in range(1, 6)]
        review['findings'] = [{**finding, 'verification': 'Incorrect rewritten claim'} for finding in accepted[:3]]
        candidates = [{'id': f'C-{n}', 'evidence': finding['evidence']} for n, finding in enumerate(accepted, start=1)]
        decisions = [{'candidate_id': candidate['id'], 'status': 'ACCEPTED', 'finding_id': finding['id'],
                      'reason': 'Verified against a reachable path'} for candidate, finding in zip(candidates, accepted)]
        adjudication = {**review, 'findings': accepted, 'decisions': decisions}
        report = finalized(review, scope, adjudication, {**review, 'candidates': candidates})
        for finding in accepted:
            self.assertIn(f"{finding['id']} — {finding['title']}", report.markdown)
            self.assertIn(f"{finding['id']} {finding['title']}", report.summary)
        self.assertNotIn('Incorrect rewritten claim', report.markdown)

        public = finalized(review, scope, adjudication, {**review, 'candidates': candidates}, public=True)
        self.assertEqual(public.event, report.event)
        self.assertTrue(public.markdown.startswith('## Changes requested'))
        self.assertIn('5 blocking findings', public.markdown)
        for finding in accepted:
            heading = f"{finding['id']} — {finding['title']}"
            self.assertEqual(public.markdown.count(heading), 1)
            brief, evidence = public.markdown.split(heading)[1].split('<details>', 1)
            self.assertIn(finding['location'], brief)
            self.assertIn(finding['blocking_rationale'], brief)
            self.assertIn(finding['fix'], brief)
            self.assertNotIn(finding['evidence'], brief)
            self.assertIn(finding['evidence'], evidence.split('</details>', 1)[0])
        self.assertNotIn('Incorrect rewritten claim', public.markdown)

    def test_public_rereview_folds_history_and_nonblocking_findings(self):
        review = json.loads((SKILL_DIR / 'example.json').read_text())
        scope = json.loads((SKILL_DIR / 'example-scope.json').read_text())
        finding = review['findings'][0]
        resolved = {**finding, 'status': 'RESOLVED', 'title': 'Fixed cleanup'}
        carried = {**finding, 'id': 'F-002', 'severity': 'LOW', 'blocking': False, 'title': 'Improve warning'}
        blocker = {**finding, 'id': 'F-003', 'title': 'Reopened blocker', 'status': 'REOPENED'}
        new = {**carried, 'id': 'F-004', 'title': 'Include timeout reason', 'origin': 'INTRODUCED'}
        review.update(phase='verification', previous_head='c' * 40, clean_required=0,
                      invalidated_obligations='Caller cleanup changed', tracking=[
                          {'id': 'F-001', 'previous': 'OPEN', 'current': 'RESOLVED', 'evidence': 'Confirmed the cleanup fix'},
                          {'id': 'F-002', 'previous': 'OPEN', 'current': 'OPEN', 'evidence': 'Warning still unclear'},
                          {'id': 'F-003', 'previous': 'RESOLVED', 'current': 'REOPENED', 'evidence': 'Cleanup regressed'},
                      ])
        receipt = {**empty_receipt(review), 'candidates': [{'id': 'C-004', 'evidence': new['evidence']}]}
        adjudication = {**receipt, 'findings': [resolved, carried, blocker, new],
                        'decisions': [{'candidate_id': 'C-004', 'status': 'ACCEPTED', 'finding_id': 'F-004',
                                       'reason': 'Verified the missing reason'}]}
        body = finalized(review, scope, adjudication, receipt, public=True).markdown

        self.assertIn('1 new · 2 carried or reopened · 1 resolved this round', body)
        self.assertIn('F-003 — Reopened blocker', body.split('<details>', 1)[0])
        self.assertIn('Cleanup regressed', body.split('</details>', 1)[0])
        notes = body.split('<summary>Nonblocking findings · 2</summary>', 1)[1].split('</details>', 1)[0]
        self.assertIn('F-002 — Improve warning', notes)
        self.assertIn('Warning still unclear', notes)
        self.assertIn('F-004 — Include timeout reason', notes)
        history = body.split('<summary>Resolved findings · 1</summary>', 1)[1].split('</details>', 1)[0]
        self.assertIn('F-001 — Fixed cleanup', history)
        self.assertIn('Confirmed the cleanup fix', history)
        for finding in (resolved, carried, blocker, new):
            self.assertEqual(body.count(f"{finding['id']} — {finding['title']}"), 1)
        self.assertIn('<summary>Verification checks</summary>', body)
        self.assertIn('<summary>Coverage and evidence ledger</summary>', body)
        self.assertIn('<summary>Review scope and limitations</summary>', body)
        self.assertIn('Caller cleanup changed', body)
        self.assertNotIn('Review execution and cost', body)
if __name__=='__main__': unittest.main()
