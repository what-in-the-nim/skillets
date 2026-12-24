from contextlib import redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
from subprocess import CompletedProcess
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

SKILL = Path(__file__).resolve().parents[1] / 'skills' / 'systematic-pr-review'
sys.path.insert(0, str(SKILL / 'scripts'))

from review_tools import main, publish, submit_verdict


class PublicationTests(unittest.TestCase):
    def setUp(self):
        review = json.loads((SKILL / 'example.json').read_text())
        scope = json.loads((SKILL / 'example-scope.json').read_text())
        audit = json.loads((SKILL / 'example-audit.json').read_text())
        self.inputs = dict(review=review, scope=scope, accepted=review, assignments=review, discovery=review, audit=audit)
        self.args = SimpleNamespace(
            confirm=True, review='review', scope='scope', accepted_findings='accepted',
            assignments='assignments', candidate_pass=['discovery', 'audit'],
            provider='gitea', remote='origin', url=None, owner=None, repo=None, comment_only=False,
        )
        self.actor = {'id': 7}
        self.pr = {'number': 142, 'state': 'open', 'base': {'sha': review['base_sha'], 'repo': {'full_name': 'team/project'}},
                   'head': {'sha': review['head_sha']}, 'user': {'id': 2}, 'html_url': 'https://git.example/team/project/pulls/142'}
        self.comments = {}
        self.reviews = {}
        self.review_comments = []
        self.writes = []
        self.truncate_comment = False
        patches = (
            patch('review_tools.load', side_effect=self.inputs.__getitem__),
            patch('gitea_review.repository_path', return_value='team/project'),
            patch('gitea_review.subprocess.run', side_effect=self.tea),
            patch.dict(os.environ, {}, clear=True),
        )
        for mock in patches:
            mock.start()
            self.addCleanup(mock.stop)

    def tea(self, command, *, input, capture_output, check):
        self.assertEqual(command[:4], ['tea', 'api', '--remote', 'origin'])
        method = command[5] if input else 'GET'
        if input:
            self.assertEqual(command[6:8], ['--data', '@-'])
        endpoint = command[-1].split('?')[0]
        body = json.loads(input) if input else {}
        if method != 'GET':
            self.writes.append((method, endpoint, body))
        if endpoint == 'user':
            result = self.actor
        elif endpoint.endswith('/pulls/142'):
            result = self.pr
        elif endpoint.endswith('/issues/142/comments'):
            result = list(self.comments.values()) if method == 'GET' else self.save_comment(body)
        elif '/issues/comments/' in endpoint:
            comment_id = int(endpoint.rsplit('/', 1)[1])
            if method == 'PATCH':
                self.comments[comment_id]['body'] = body['body']
            result = dict(self.comments[comment_id])
            if self.truncate_comment:
                result['body'] = 'truncated'
        elif endpoint.endswith('/pulls/142/reviews'):
            if method == 'GET':
                result = list(self.reviews.values())
            else:
                review_id = 9 + len(self.reviews)
                result = {**body, 'id': review_id, 'user': self.actor, 'state': 'PENDING',
                          'html_url': f"{self.pr['html_url']}#pullreview-{review_id}"}
                self.reviews[review_id] = result
        elif '/pulls/142/reviews/' in endpoint and endpoint.endswith('/comments'):
            result = self.review_comments
        elif '/pulls/142/reviews/' in endpoint:
            result = self.reviews[int(endpoint.rsplit('/', 1)[1])]
            if method == 'POST':
                result.update(body, state=body['event'])
        else:
            self.fail(f'Unexpected API endpoint: {endpoint}')
        return CompletedProcess(command, 0, json.dumps(result).encode(), b'')

    def save_comment(self, data):
        comment_id = len(self.comments) + 1
        comment = {'id': comment_id, 'user': self.actor, 'body': data['body'],
                   'html_url': f"{self.pr['html_url']}#issuecomment-{comment_id}"}
        self.comments[comment_id] = comment
        return comment

    def clean_review(self):
        review = self.inputs['review']
        review['obligations'][0]['status'] = 'PASS'
        review['checks'][0]['result'] = 'PASS'
        self.inputs['accepted'] = {**review, 'findings': [], 'decisions': []}
        self.inputs['discovery'] = {**review, 'candidates': []}

    def test_requests_changes_with_pending_submit_readback_and_retry(self):
        result = publish(self.args)
        self.assertEqual(result['review_state'], 'REQUEST_CHANGES')
        self.assertEqual(result['reviewed_head'], self.pr['head']['sha'])
        self.assertIn(self.inputs['accepted']['findings'][0]['location'], result['summary'])
        self.assertEqual([method for method, _, _ in self.writes], ['POST', 'POST', 'POST'])
        self.assertEqual(self.reviews[9]['body'], result['url'])
        self.assertTrue(self.comments[1]['body'].startswith('## Changes requested'))
        self.assertIn('<summary>Evidence and verification</summary>', self.comments[1]['body'])
        self.assertNotIn('## Review execution and cost', self.comments[1]['body'])
        self.assertNotIn('Models, effort and usage', self.comments[1]['body'])
        self.writes.clear()
        self.assertEqual(publish(self.args)['review_id'], 9)
        self.assertEqual(self.writes, [])

    def test_approves_a_complete_full_review(self):
        self.clean_review()
        result = publish(self.args)
        self.assertEqual(result['review_state'], 'APPROVED')
        self.assertEqual(self.reviews[9]['state'], 'APPROVED')
        self.assertEqual(self.reviews[9]['body'], result['url'])

    def test_required_fresh_context_leaves_clean_review_incomplete_without_attestation(self):
        self.clean_review()
        review = self.inputs['review']
        review.update(approval_policy='Repository review rules', independence='Fresh-context review completed')

        result = publish(self.args)

        self.assertEqual(result['review_state'], 'COMMENT')
        self.assertEqual(self.reviews[result['review_id']]['body'], result['url'])
        body = self.comments[result['comment_id']]['body']
        self.assertTrue(body.startswith('## Review incomplete'))
        self.assertIn('| Fresh-context review | True | NOT RUN |', body)
        self.assertIn('Repository review rules', body)

    def test_required_fresh_context_rejects_truthy_text_as_attestation(self):
        self.clean_review()
        self.inputs['review'].update(approval_policy='Repository review rules', fresh_context='true')

        result = publish(self.args)

        self.assertEqual(result['review_state'], 'COMMENT')

    def test_publisher_cli_uses_current_policy_and_approves_attested_review(self):
        self.clean_review()
        self.inputs['review'].update(approval_policy='Recorded review rules', fresh_context=True)
        argv = ['review_tools.py', 'publish', 'review', '--confirm', '--provider', 'gitea', '--remote', 'origin',
                '--scope', 'scope', '--accepted-findings', 'accepted', '--assignments', 'assignments',
                '--candidate-pass', 'discovery', '--candidate-pass', 'audit', '--approval-policy', 'Current review rules']

        with patch.object(sys, 'argv', argv), redirect_stdout(StringIO()) as stdout:
            main()

        result = json.loads(stdout.getvalue())
        self.assertEqual(result['review_state'], 'APPROVED')
        body = self.comments[result['comment_id']]['body']
        self.assertIn('| Fresh-context review | True | PASS |', body)
        self.assertIn('Current review rules', body)
        self.assertNotIn('Recorded review rules', body)

    def test_required_fresh_context_preserves_changes_requested_for_blockers(self):
        self.args.approval_policy = 'Repository review rules'
        review = self.inputs['review']
        review['obligations'][0]['status'] = 'PASS'
        review['checks'][0]['result'] = 'PASS'

        result = publish(self.args)

        self.assertEqual(result['review_state'], 'REQUEST_CHANGES')
        body = self.comments[result['comment_id']]['body']
        self.assertTrue(body.startswith('## Changes requested'))
        self.assertIn('| Fresh-context review | True | NOT RUN |', body)

    def test_fix_only_rereview_edits_the_same_comment_at_the_new_head(self):
        self.clean_review()
        full = publish(self.args)
        self.assertEqual(full['review_state'], 'APPROVED')
        original = self.pr['head']['sha']
        new_head = 'c' * 40
        for artifact in self.inputs.values():
            artifact['head_sha'] = new_head
        self.pr['head']['sha'] = new_head
        self.inputs['scope']['fix_from'] = original
        self.inputs['review'].update(phase='verification', previous_head=original, tracking=[], invalidated_obligations='None')
        result = publish(self.args)
        self.assertEqual(result['comment_id'], full['comment_id'])
        self.assertEqual(result['url'], full['url'])
        self.assertEqual(result['reviewed_head'], new_head)
        body = self.comments[result['comment_id']]['body']
        self.assertIn('## Fix verdict', body)
        self.assertTrue(body.rstrip().endswith('<!-- systematic-pr-review: 142 -->'))
        self.assertEqual(result['review_state'], 'COMMENT')
        self.assertEqual(self.reviews[result['review_id']]['body'], full['url'])
        self.assertEqual([method for method, path, _ in self.writes if '/issues/' in path], ['POST', 'PATCH'])
        self.writes.clear()
        self.assertEqual(publish(self.args)['review_id'], result['review_id'])
        self.assertEqual(self.writes, [])

    def test_lone_legacy_comment_is_adopted(self):
        legacy = self.save_comment({'body': 'Earlier fix report\n<!-- systematic-pr-review: 142 fix-only -->'})
        self.args.comment_only = True
        result = publish(self.args)
        self.assertEqual(result['comment_id'], legacy['id'])
        self.assertNotIn('review_id', result)
        self.assertTrue(legacy['body'].rstrip().endswith('<!-- systematic-pr-review: 142 -->'))
        self.assertEqual([method for method, _, _ in self.writes], ['PATCH'])

    def test_first_marked_comment_is_reused_even_if_it_uses_the_legacy_marker(self):
        for _ in range(50):
            self.save_comment({'body': 'Discussion'})
        primary = self.save_comment({'body': 'Earlier fix report\n<!-- systematic-pr-review: 142 fix-only -->'})
        self.save_comment({'body': 'Later full report\n<!-- systematic-pr-review: 142 -->'})
        self.args.comment_only = True
        self.assertEqual(publish(self.args)['comment_id'], primary['id'])
        self.assertEqual([method for method, _, _ in self.writes], ['PATCH'])

    def test_account_change_does_not_duplicate_a_report(self):
        self.save_comment({'body': 'Earlier report\n<!-- systematic-pr-review: 142 -->'})
        self.actor = {'id': 17}
        with self.assertRaisesRegex(ValueError, 'The first report belongs to another account'):
            publish(self.args)
        self.assertEqual(self.writes, [])

    def test_self_review_critical_and_incomplete_submit_permalink_only_comments(self):
        self.pr['user'] = self.actor
        result = publish(self.args)
        self.assertEqual(result['review_state'], 'COMMENT')
        self.assertEqual(self.reviews[result['review_id']]['body'], result['url'])
        self.pr['user'] = {'id': 2}
        self.clean_review()
        self.inputs['audit']['status'] = 'INCOMPLETE'
        self.assertEqual(publish(self.args)['review_state'], 'COMMENT')
        self.inputs['audit']['status'] = 'COMPLETE'
        self.inputs['review']['risk'] = 'CRITICAL'
        self.assertEqual(publish(self.args)['review_state'], 'COMMENT')
        self.assertEqual(len(self.reviews), 1)

    def test_github_uses_provider_specific_verdict_events(self):
        for event, action, expected in [('APPROVED', 'APPROVE', 'APPROVED'),
                                        ('REQUEST_CHANGES', 'REQUEST_CHANGES', 'CHANGES_REQUESTED'),
                                        ('COMMENT', 'COMMENT', 'COMMENTED')]:
            with self.subTest(event=event):
                endpoint = '/repos/team/project/pulls/142/reviews'
                head = self.pr['head']['sha']
                url = self.pr['html_url']
                calls = []

                def request(path, method='GET', data=None):
                    calls.append((path, method, data))
                    if path.startswith((endpoint + '?', endpoint + '/9/comments?')):
                        return []
                    if method == 'POST':
                        return {'id': 9, 'state': 'PENDING'}
                    return {'id': 9, 'state': expected, 'commit_id': head, 'body': calls[1][2]['body']}

                result = submit_verdict(request, endpoint, self.actor['id'], head, event, url, False, Mock())
                self.assertEqual(calls[1][2]['event'], action)
                self.assertEqual(calls[1][2]['body'], url)
                self.assertEqual([path for path, method, _ in calls if method == 'POST'],
                                 [endpoint, endpoint + '/9/events'])
                self.assertEqual(result['review_state'], expected)

    def test_existing_drafts_are_preserved(self):
        pending = {'id': 9, 'user': self.actor, 'state': 'PENDING', 'commit_id': self.pr['head']['sha'],
                   'body': 'A separate draft'}
        self.reviews[9] = pending
        with self.assertRaisesRegex(ValueError, 'already has a separate pending review'):
            publish(self.args)
        self.assertEqual(len(self.writes), 1)

        pending['body'] = self.comments[1]['html_url']
        self.review_comments.append({'id': 12})
        with self.assertRaisesRegex(ValueError, 'contains inline comments'):
            publish(self.args)
        self.assertEqual(len(self.writes), 1)
        self.assertEqual(pending['state'], 'PENDING')

    def test_stale_refs_and_failed_readback_prevent_formal_review(self):
        for ref in ('base', 'head'):
            with self.subTest(stale=ref):
                original = self.pr[ref]['sha']
                self.pr[ref]['sha'] = 'c' * 40
                with self.assertRaisesRegex(ValueError, f'Stale or abbreviated {ref} SHA'):
                    publish(self.args)
                self.pr[ref]['sha'] = original
        self.assertEqual(self.writes, [])
        self.truncate_comment = True
        with self.assertRaisesRegex(ValueError, 'Comment readback returned a different'):
            publish(self.args)
        self.assertEqual(self.reviews, {})

    def test_head_moving_after_the_comment_stops_formal_review(self):
        save = self.save_comment

        def post_then_move(data):
            result = save(data)
            self.pr['head']['sha'] = 'c' * 40
            return result

        with patch.object(self, 'save_comment', side_effect=post_then_move):
            with self.assertRaisesRegex(ValueError, 'Comment verified at .*; formal review failed: Stale'):
                publish(self.args)
        self.assertEqual(len(self.comments), 1)
        self.assertEqual(self.reviews, {})


if __name__ == '__main__':
    unittest.main()
