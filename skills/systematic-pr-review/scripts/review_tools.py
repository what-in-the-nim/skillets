#!/usr/bin/env python3
"""Dependency-free review utilities. No network writes except explicit publish."""
import argparse, json, subprocess, os, urllib.request, urllib.parse
from pathlib import Path

def load(p): return json.loads(Path(p).read_text())
def git(repo,*args): return subprocess.check_output(['git','-C',repo,*args],stderr=subprocess.PIPE).decode('utf-8','surrogateescape')
def sha(repo,ref): return git(repo,'rev-parse','--verify','--end-of-options',ref+'^{commit}').strip()
def collect(repo, base, head, fix_from=None):
    b, h = sha(repo, base), sha(repo, head)
    m = git(repo, 'merge-base', b, h).strip()
    previous = sha(repo, fix_from) if fix_from else None
    start = previous or m
    raw=git(repo,'diff','--name-status','-z','-M',start,h).split('\0'); files=[]; i=0
    while i<len(raw) and raw[i]:
        status=raw[i]; i+=1; paths=[raw[i]]; i+=1
        if status.startswith(('R','C')): paths.append(raw[i]); i+=1
        files.append({'status':status,'paths':paths})
    scope = {'base_sha': b, 'head_sha': h, 'merge_base': m, 'files': files,
             'stat': git(repo, 'diff', '--stat', start, h),
             'patch': git(repo, 'diff', '--no-ext-diff', '--no-textconv', start, h)}
    if previous:
        scope['fix_from'] = previous
    return scope


def anchor(repo, ref, path, snippet):
    commit = sha(repo, ref)
    content = git(repo, 'cat-file', 'blob', f'{commit}:{path}').encode('utf-8', 'surrogateescape')
    if not snippet.strip() or b'\0' in snippet or b'\0' in content:
        raise ValueError('Snippet and source must contain text')
    lines = content.splitlines()
    target = snippet.splitlines()
    start = None
    for offset in range(len(lines) - len(target) + 1):
        if lines[offset:offset + len(target)] == target:
            if start is not None:
                raise ValueError('Snippet is ambiguous in the pinned file')
            start = offset + 1
    if start is None:
        raise ValueError('Snippet is absent from the pinned file')
    return {'commit': commit, 'start': start, 'end': start + len(target) - 1}


PROFILES={'LOW':(1,1,0,'medium'),'MEDIUM':(2,2,1,'medium'),'HIGH':(3,3,1,'high'),'CRITICAL':(3,4,2,'high')}
def reviewer_count(risk, concerns):
    n = PROFILES[risk][0]
    if concerns is None:
        return n
    if not concerns or any(not c.strip() for c in concerns):
        raise ValueError("Name each independent concern")
    floor = {"LOW": 1, "MEDIUM": 1, "HIGH": 2, "CRITICAL": 3}[risk]
    return max(floor, min(n, len({c.strip().casefold() for c in concerns})))

def plan(risk,provider,concerns=None):
    _,r,c,e=PROFILES[risk]; budget,standard,premium={'openai':('Luna','Sol','Astra'),'claude':('Haiku','Sonnet','Opus')}[provider]
    n = reviewer_count(risk, concerns)
    return dict(risk=risk,reviewers=n,round_cap=r,clean_required=c,human_required=risk=='CRITICAL',roles={'coordinator':[budget,'low'],'discovery':[standard,e],'audit':[standard,'medium'],'verification':[standard,e],'escalation':[premium,'high']},note='Requested settings only; verify host support. Risk must be semantically assessed.')
def merge(previous,batches):
    result={f['id']:dict(f) for f in previous}; fingerprints={f['fingerprint']:f['id'] for f in previous if f.get('fingerprint')}; conflicts=[]
    if len(result)!=len(previous) or len(fingerprints)!=sum(bool(f.get('fingerprint')) for f in previous): raise ValueError('Duplicate prior IDs or fingerprints')
    for batch in batches:
        for f in batch:
            fp=f.get('fingerprint'); fid=f.get('id'); match=fingerprints.get(fp) if fp else None
            if match or fid in result:
                key=match or fid
                if result[key]!=f: conflicts.append({'existing_id':key,'candidate':f})
                continue
            if not fp: conflicts.append({'reason':'Missing validated fingerprint','candidate':f}); continue
            i=1
            while f'F-{i:03}' in result: i+=1
            key=f'F-{i:03}'; result[key]={**f,'id':key}; fingerprints[fp]=key
    return {'findings':list(result.values()),'requires_adjudication':conflicts}
def compare(old,new):
    if old['pr']!=new['pr'] or old['base_sha']!=new['base_sha']: raise ValueError('Different PR or base; re-scope review')
    a={f['id']:f for f in old['findings']}; b={f['id']:f for f in new['findings']}
    if len(a)!=len(old['findings']) or len(b)!=len(new['findings']): raise ValueError('Duplicate finding IDs')
    return {'previous_head':old['head_sha'],'head':new['head_sha'],'tracking':[{'id':k,'previous':a.get(k,{}).get('status','NEW'),'current':b.get(k,{}).get('status','MISSING'),'evidence':b.get(k,{}).get('verification','Unavailable')} for k in sorted(a.keys()|b.keys())],'missing_ids':sorted(a.keys()-b.keys()),'note':'Status comparison only; agent must validate origin, resolution and affected obligations.'}
def usage(rows):
    keys=('input_tokens','output_tokens','cached_input_tokens','cost_usd'); totals={}
    for k in keys:
        vals=[r.get(k) for r in rows]; known=[v for v in vals if v is not None]
        if any(type(v) not in (int,float) or v<0 for v in known): raise ValueError('Invalid usage value')
        totals[k]={'known_total':sum(known),'missing_records':len(vals)-len(known)}
    return {'runs':len(rows),'totals':totals,'note':'Reported telemetry only; cached input may be a subset of input. Do not add them.'}
def review_api(args):
    if args.remote:
        if args.provider != 'gitea' or any((args.url, args.owner, args.repo)):
            raise ValueError('Use --remote for Gitea or supply --url, --owner, and --repo')
        from gitea_review import repository_path, tea_api

        def request(endpoint, method='GET', data=None):
            result = json.loads(tea_api(args.remote, endpoint, method, data))
            if isinstance(result, dict) and result.get('message'):
                raise ValueError(result['message'])
            return result

        return repository_path(args.remote), request

    if not all((args.url, args.owner, args.repo)) or urllib.parse.urlsplit(args.url).scheme != 'https':
        raise ValueError('Token publishing requires an HTTPS --url, --owner, and --repo')
    token = os.environ['PR_REVIEW_TOKEN']
    api = args.url.rstrip('/') + ('/api/v1' if args.provider == 'gitea' else '')

    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *args, **kwargs):
            return None

    opener = urllib.request.build_opener(NoRedirect())
    auth = ('token ' if args.provider == 'gitea' else 'Bearer ') + token

    def request(endpoint, method='GET', data=None):
        req = urllib.request.Request(
            api + endpoint, data=None if data is None else json.dumps(data).encode(),
            headers={'Authorization': auth, 'Content-Type': 'application/json',
                     'Accept': 'application/json', 'User-Agent': 'systematic-pr-review'}, method=method,
        )
        with opener.open(req, timeout=30) as response:
            return json.load(response)

    return f'{args.owner}/{args.repo}', request


def pages(request, endpoint, gitea):
    size = 'limit' if gitea else 'per_page'
    for page in range(1, 101):
        rows = request(f'{endpoint}?{size}=50&page={page}')
        if not isinstance(rows, list):
            raise ValueError(f'Expected a list from {endpoint}')
        yield from rows
        if len(rows) < 50:
            return
    raise ValueError(f'Pagination cap reached for {endpoint}')


def submit_verdict(request, endpoint, actor_id, head, event, url, gitea, check_refs):
    github_states = {'APPROVED': 'APPROVED', 'REQUEST_CHANGES': 'CHANGES_REQUESTED', 'COMMENT': 'COMMENTED'}
    state = event if gitea else github_states[event]
    action = 'APPROVE' if not gitea and event == 'APPROVED' else event
    body = url
    owned = [item for item in pages(request, endpoint, gitea) if (item.get('user') or {}).get('id') == actor_id]
    latest = max((item for item in owned if item['state'] != 'PENDING'), key=lambda item: item['id'], default=None)
    pending = [item for item in owned if item['state'] == 'PENDING']
    if latest and (latest.get('commit_id'), latest.get('body'), latest['state']) == (head, body, state):
        review = latest
    elif pending:
        if len(pending) != 1 or (pending[0].get('commit_id'), pending[0].get('body')) != (head, body):
            raise ValueError('The posting account already has a separate pending review on this PR')
        review = pending[0]
    else:
        check_refs()
        review = request(endpoint, 'POST', {'body': body, 'event': action, 'commit_id': head})
    review_path = f"{endpoint}/{review['id']}"
    if review['state'] == 'PENDING':
        if next(pages(request, review_path + '/comments', gitea), None) is not None:
            raise ValueError('The pending review contains inline comments; a permalink-only review is required')
        check_refs()
        request(review_path if gitea else review_path + '/events', 'POST', {'body': body, 'event': action})
    result = request(review_path)
    if (result['state'], result['commit_id'], result.get('body')) != (state, head, body):
        raise ValueError(f"Formal review {review['id']} failed the state, commit, or body readback")
    return {'review_id': result['id'], 'review_state': state, 'review_url': result.get('html_url')}


def publish(args):
    if not args.confirm:
        raise ValueError('Explicit --confirm required after user authorization')
    from render_report import build_report, review_marker

    review, scope, accepted, assignments = map(load, (args.review, args.scope, args.accepted_findings, args.assignments))
    passes = [load(path) for path in args.candidate_pass]
    report = build_report(review, scope, accepted, final_head=review['head_sha'],
                          candidate_passes=passes, assignments=assignments, public=True,
                          approval_policy=getattr(args, 'approval_policy', None))
    pr = str(review['pr'])
    if not pr.isascii() or not pr.isdecimal() or int(pr) < 1:
        raise ValueError('Positive numeric PR required')

    repo_name, request = review_api(args)
    repo = '/repos/' + '/'.join(urllib.parse.quote(part, safe='') for part in repo_name.split('/'))
    pull = f'{repo}/pulls/{pr}'
    comments = f'{repo}/issues/{pr}/comments'
    gitea = args.provider == 'gitea'

    def check_refs():
        current = request(pull)
        if (str(current['number']) != pr or current['base']['repo']['full_name'].casefold() != repo_name.casefold()
                or current['state'].lower() != 'open'):
            raise ValueError('Publication requires the selected, open pull request')
        for ref in ('base', 'head'):
            if current[ref]['sha'] != review[f'{ref}_sha']:
                raise ValueError(f'Stale or abbreviated {ref} SHA; refusing to publish')
        return current

    actor = request('/user')['id']
    marker = review_marker(pr)
    legacy_marker = f'<!-- systematic-pr-review: {pr} fix-only -->'
    if gitea:
        discussion = request(comments)
        if not isinstance(discussion, list):
            raise ValueError(f'Expected a list from {comments}')
    else:
        discussion = pages(request, comments, gitea)
    reports = [item for item in discussion
               if (item.get('body') or '').rstrip().endswith((marker, legacy_marker))]
    existing = min(reports, key=lambda item: item['id'], default=None)
    if existing and (existing.get('user') or {}).get('id') != actor:
        raise ValueError('The first report belongs to another account; publish with its original login')
    current = check_refs()
    if existing:
        comment_path = f"{repo}/issues/comments/{existing['id']}"
        if existing['body'] != report.markdown:
            request(comment_path, 'PATCH', {'body': report.markdown})
    else:
        created = request(comments, 'POST', {'body': report.markdown})
        comment_path = f"{repo}/issues/comments/{created['id']}"
    posted = request(comment_path)
    if (posted.get('user') or {}).get('id') != actor or posted.get('body') != report.markdown:
        raise ValueError('Comment readback returned a different author or body')
    url = posted.get('html_url') or f"{current['html_url']}#issuecomment-{posted['id']}"
    result = {'comment_id': posted['id'], 'url': url, 'reviewed_head': current['head']['sha'],
              'reviewed_base': current['base']['sha']}
    event = 'COMMENT' if actor == current['user']['id'] else report.event
    if event and not args.comment_only:
        try:
            result.update(submit_verdict(request, pull + '/reviews', actor, review['head_sha'], event, url, gitea, check_refs))
        except (KeyError, OSError, ValueError) as exc:
            raise ValueError(f'Comment verified at {url}; formal review failed: {exc}') from exc
    result['summary'] = report.summary
    return result


def main():
    p=argparse.ArgumentParser(); s=p.add_subparsers(dest='cmd',required=True)
    q=s.add_parser('collect'); q.add_argument('base'); q.add_argument('head'); q.add_argument('--repo',default='.')
    q.add_argument('--fix-from', help='Previous reviewed head for a fix-only diff')
    resolve = s.add_parser('anchor')
    resolve.add_argument('commit')
    resolve.add_argument('path')
    resolve.add_argument('snippet_file', type=Path)
    resolve.add_argument('--repo', default='.')
    q=s.add_parser('plan'); q.add_argument('risk',choices=PROFILES); q.add_argument('provider',choices=['openai','claude'])
    q.add_argument('--concern', action='append')
    q=s.add_parser('merge'); q.add_argument('previous'); q.add_argument('batches',nargs='+')
    q=s.add_parser('compare'); q.add_argument('old'); q.add_argument('new')
    q=s.add_parser('usage'); q.add_argument('records')
    q = s.add_parser('publish')
    q.add_argument('review')
    q.add_argument('--provider', required=True, choices=['gitea', 'github'])
    q.add_argument('--remote', help='Gitea remote using the existing tea login')
    q.add_argument('--url'); q.add_argument('--owner'); q.add_argument('--repo')
    q.add_argument('--confirm', action='store_true')
    q.add_argument('--comment-only', action='store_true')
    q.add_argument('--approval-policy', metavar='SOURCE', help='Source of a policy requiring fresh-context review for approval')
    q.add_argument('--scope', required=True, help='Pinned Git inventory from collect')
    q.add_argument('--accepted-findings', required=True, help='Adjudicated findings and candidate decisions')
    q.add_argument('--candidate-pass', action='append', required=True, help='One reviewer pass JSON file (repeat for all passes)')
    q.add_argument('--assignments', required=True, help='Pinned plan listing the required pass receipts')
    a=p.parse_args()
    try:
        if a.cmd=='collect': out=collect(a.repo,a.base,a.head,a.fix_from)
        elif a.cmd == 'anchor': out = anchor(a.repo, a.commit, a.path, a.snippet_file.read_bytes())
        elif a.cmd=='plan': out=plan(a.risk,a.provider,a.concern)
        elif a.cmd=='merge': out=merge(load(a.previous),[load(x) for x in a.batches])
        elif a.cmd=='compare': out=compare(load(a.old),load(a.new))
        elif a.cmd=='usage': out=usage(load(a.records))
        else: out=publish(a)
        print(json.dumps(out,indent=2,ensure_ascii=True))
    except (ValueError,KeyError,OSError,subprocess.CalledProcessError,TypeError) as e: p.exit(2,f'Error: {e}\n')
if __name__=='__main__': main()
