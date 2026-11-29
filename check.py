#!/usr/bin/env python3
import os,re,json,sys
ROOT=os.path.dirname(os.path.abspath(__file__));D=os.path.join(ROOT,'dist');cfg=json.load(open(os.path.join(ROOT,'site.config.json')));B=cfg['base']
c=json.load(open(os.path.join(ROOT,'content.json')));ids={s['id'] for s in c['sources']};err=[];titles=set();n=0
for g in c['guides']:
  for i in g['sourceIds']:
    if i not in ids: err.append('unknown source '+i)
for dp,_,fs in os.walk(D):
  for f in fs:
    if not f.endswith('.html'): continue
    n+=1;p=os.path.join(dp,f);h=open(p).read();t=re.search(r'<title>(.*?)</title>',h)
    if not t or t.group(1) in titles: err.append('title '+p)
    titles.add(t.group(1) if t else '')
    if len(re.findall(r'<h1\b',h))!=1: err.append('h1 '+p)
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>',h,re.S):
      json.loads(m.group(1))
    for m in re.finditer(r'(?:href|src)="(/[^"#?]*)',h):
      u=m.group(1)
      if not u.startswith(B): err.append(f'{p} non-base link {u}');continue
      rel=u[len(B):];q=os.path.join(D,rel,'index.html') if (rel=='' or rel.endswith('/')) else os.path.join(D,rel)
      if not os.path.exists(q): err.append(f'{p} broken {u}')
    if re.search(r'undefined|TODO|lorem',h,re.I): err.append('placeholder '+p)
if err: print('\n'.join(err));sys.exit(1)
print(json.dumps({'ok':True,'html':n}))
