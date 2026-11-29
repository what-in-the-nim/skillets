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
def plan(risk,provider):
    n,r,c,e=PROFILES[risk]; budget,standard,premium={'openai':('Luna','Sol','Astra'),'claude':('Haiku','Sonnet','Opus')}[provider]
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
def publish(a):
    if not a.confirm: raise ValueError('Explicit --confirm required after user authorization')
    from render_report import render, review_marker
    d = load(a.review)
    scope = load(a.scope)
    accepted = load(a.accepted_findings)
    passes = [load(path) for path in a.candidate_pass]
    body = render(d, scope, accepted, final_head=d['head_sha'], candidate_passes=passes)
    token=os.environ['PR_REVIEW_TOKEN']; root=a.url.rstrip('/')
    if urllib.parse.urlsplit(root).scheme!='https': raise ValueError('HTTPS required')
    if not str(d['pr']).isdigit(): raise ValueError('Numeric PR required')
    repo='/repos/'+ '/'.join(urllib.parse.quote(x,safe='') for x in (a.owner,a.repo)); pr=str(d['pr']); api=root+('/api/v1' if a.provider=='gitea' else '')
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args,**kwargs): return None
    opener=urllib.request.build_opener(NoRedirect())
    def req(path,method='GET',data=None):
        r=urllib.request.Request(api+path,data=None if data is None else json.dumps(data).encode(),headers={'Authorization':('token ' if a.provider=='gitea' else 'Bearer ')+token,'Content-Type':'application/json','Accept':'application/json','User-Agent':'systematic-pr-review'},method=method)
        with opener.open(r,timeout=30) as f: return json.load(f)
    me = req('/user')['id']
    marker = review_marker(pr, scope)
    matches = []
    for page in range(1,101):
        comments=req(repo+f'/issues/{pr}/comments?page={page}&'+('limit=50' if a.provider=='gitea' else 'per_page=50'))
        if not comments: break
        matches.extend(c for c in comments if c.get('user',{}).get('id')==me and marker in c.get('body',''))
    else: raise ValueError('Comment pagination cap reached')
    if len(matches)>1: raise ValueError('Multiple owned reports; manual selection required')
    current = req(repo+'/pulls/'+pr)
    for ref in ('base', 'head'):
        if current[ref]['sha'] != d[f'{ref}_sha']:
            raise ValueError(f'Stale or abbreviated {ref} SHA; refusing to publish')
    path=repo+'/issues/comments/'+str(matches[0]['id']) if matches else repo+f'/issues/{pr}/comments'
    result=req(path,'PATCH' if matches else 'POST',{'body':body})
    if result.get('body') != body:
        raise ValueError('Comment write returned a different body; inspect the posted comment')
    return {'comment_id':result['id'],'url':result.get('html_url'),
            'reviewed_head':current['head']['sha'],'reviewed_base':current['base']['sha']}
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
    q=s.add_parser('merge'); q.add_argument('previous'); q.add_argument('batches',nargs='+')
    q=s.add_parser('compare'); q.add_argument('old'); q.add_argument('new')
    q=s.add_parser('usage'); q.add_argument('records')
    q=s.add_parser('publish'); q.add_argument('review'); q.add_argument('--provider',required=True,choices=['gitea','github']); q.add_argument('--url',required=True); q.add_argument('--owner',required=True); q.add_argument('--repo',required=True); q.add_argument('--confirm',action='store_true')
    q.add_argument('--scope', required=True, help='Pinned Git inventory from collect')
    q.add_argument('--accepted-findings', required=True, help='Adjudicated findings and candidate decisions')
    q.add_argument('--candidate-pass', action='append', required=True, help='One reviewer pass JSON file (repeat for all passes)')
    a=p.parse_args()
    try:
        if a.cmd=='collect': out=collect(a.repo,a.base,a.head,a.fix_from)
        elif a.cmd == 'anchor': out = anchor(a.repo, a.commit, a.path, a.snippet_file.read_bytes())
        elif a.cmd=='plan': out=plan(a.risk,a.provider)
        elif a.cmd=='merge': out=merge(load(a.previous),[load(x) for x in a.batches])
        elif a.cmd=='compare': out=compare(load(a.old),load(a.new))
        elif a.cmd=='usage': out=usage(load(a.records))
        else: out=publish(a)
        print(json.dumps(out,indent=2,ensure_ascii=True))
    except (ValueError,KeyError,OSError,subprocess.CalledProcessError,TypeError) as e: p.exit(2,f'Error: {e}\n')
if __name__=='__main__': main()
