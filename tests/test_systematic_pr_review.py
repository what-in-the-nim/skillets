import sys, unittest, tempfile, subprocess
from pathlib import Path
SKILL_DIR = Path(__file__).resolve().parents[1] / 'skills' / 'systematic-pr-review'
sys.path.insert(0, str(SKILL_DIR / 'scripts'))
from review_tools import collect,plan,merge,compare,usage,publish
from render_report import render
from types import SimpleNamespace
from unittest.mock import Mock, patch
from io import BytesIO
import json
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
    def test_render(self):
        review = json.loads((SKILL_DIR / 'example.json').read_text())
        scope = json.loads((SKILL_DIR / 'example-scope.json').read_text())
        report = render(review, scope, review['findings'])
        self.assertEqual(report, (SKILL_DIR / 'example-report.md').read_text())

    def test_omitted_changed_path_prevents_clean_verdict(self):
        review = json.loads((SKILL_DIR / 'example.json').read_text())
        scope = json.loads((SKILL_DIR / 'example-scope.json').read_text())
        review['findings'] = []
        review['obligations'][0]['status'] = 'PASS'
        review['checks'][0]['result'] = 'PASS'
        self.assertTrue(render(review, scope, []).startswith('# AI PR Review — NO_BLOCKING_FINDINGS'))

        migration = 'migrations/001_cleanup.sql'
        scope['files'].append({'status': 'A', 'paths': [migration]})
        incomplete = render(review, scope, [])
        self.assertTrue(incomplete.startswith('# AI PR Review — INCOMPLETE'))
        self.assertIn(f'| {migration} | UNREVIEWED | No coverage entry |', incomplete)
        self.assertTrue(render(review, scope).startswith('# AI PR Review — INCOMPLETE'))
        scope['head_sha'] = 'c' * 40
        with self.assertRaisesRegex(ValueError, 'does not match the reviewed base and head'):
            render(review, scope, [])

    def test_all_accepted_findings_must_reach_the_report(self):
        review = json.loads((SKILL_DIR / 'example.json').read_text())
        scope = json.loads((SKILL_DIR / 'example-scope.json').read_text())
        accepted = [{**review['findings'][0], 'id': f'F-{n:03}', 'title': f'Finding {n}'} for n in range(1, 6)]
        review['findings'] = accepted[:3]
        with self.assertRaisesRegex(ValueError, 'missing=.*F-004.*F-005'):
            render(review, scope, accepted)

        review['findings'] = [*accepted[:4], {**accepted[-1], 'severity': 'LOW', 'blocking': False}]
        with self.assertRaisesRegex(ValueError, 'F-005 changed severity'):
            render(review, scope, accepted)

        review['findings'] = accepted
        report = render(review, scope, accepted)
        for finding in accepted:
            self.assertIn(f"{finding['id']} — {finding['title']}", report)

    def test_publish_requires_both_shas_and_verifies_the_comment_body(self):
        review = json.loads((SKILL_DIR / 'example.json').read_text())
        scope = json.loads((SKILL_DIR / 'example-scope.json').read_text())
        accepted = review['findings']
        current = {'base': {'sha': review['base_sha']}, 'head': {'sha': review['head_sha']}}
        opener = Mock()
        writes = []

        def respond(request, timeout):
            method = request.get_method()
            if method == 'POST':
                writes.append(json.loads(request.data)['body'])
                return BytesIO(json.dumps({'id': 8, 'body': returned_body}).encode())
            responses = {'user': {'id': 7}, 'comments': [], review['pr']: current}
            return BytesIO(json.dumps(responses[request.full_url.split('?')[0].rsplit('/', 1)[1]]).encode())

        opener.open.side_effect = respond
        args = SimpleNamespace(confirm=True, review='review', scope='scope', accepted_findings='accepted', url='https://git.example',
                               owner='team', repo='project', provider='gitea')
        inputs = {'review': review, 'scope': scope, 'accepted': accepted}
        with patch('review_tools.load', side_effect=inputs.__getitem__), patch.dict('os.environ', PR_REVIEW_TOKEN='test'), \
                patch('urllib.request.build_opener', return_value=opener):
            for ref in ('base', 'head'):
                with self.subTest(stale=ref):
                    current[ref]['sha'] = 'c' * 40
                    with self.assertRaisesRegex(ValueError, f'Stale or abbreviated {ref} SHA'):
                        publish(args)
                    current[ref]['sha'] = review[f'{ref}_sha']
                    self.assertEqual(writes, [])

            returned_body = render(review, scope, accepted)
            self.assertEqual(publish(args)['comment_id'], 8)
            self.assertEqual(writes, [returned_body])
            returned_body = 'truncated'
            with self.assertRaisesRegex(ValueError, 'different body'):
                publish(args)
if __name__=='__main__': unittest.main()
