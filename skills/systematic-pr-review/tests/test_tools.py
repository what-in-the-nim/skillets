import sys, unittest, tempfile, subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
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
    def test_render(self): self.assertIn('CHANGES_REQUIRED',render(json.loads((Path(__file__).resolve().parents[1]/'example.json').read_text())))

    def test_publish_requires_both_shas_and_verifies_the_comment_body(self):
        review = json.loads((Path(__file__).resolve().parents[1] / 'example.json').read_text())
        review.update(base_sha='a' * 40, head_sha='b' * 40)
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
        args = SimpleNamespace(confirm=True, review='unused', url='https://git.example',
                               owner='team', repo='project', provider='gitea')
        with patch('review_tools.load', return_value=review), patch.dict('os.environ', PR_REVIEW_TOKEN='test'), \
                patch('urllib.request.build_opener', return_value=opener):
            for ref in ('base', 'head'):
                with self.subTest(stale=ref):
                    current[ref]['sha'] = 'c' * 40
                    with self.assertRaisesRegex(ValueError, f'Stale or abbreviated {ref} SHA'):
                        publish(args)
                    current[ref]['sha'] = review[f'{ref}_sha']
                    self.assertEqual(writes, [])

            returned_body = render(review)
            self.assertEqual(publish(args)['comment_id'], 8)
            self.assertEqual(writes, [returned_body])
            returned_body = 'truncated'
            with self.assertRaisesRegex(ValueError, 'different body'):
                publish(args)
if __name__=='__main__': unittest.main()
