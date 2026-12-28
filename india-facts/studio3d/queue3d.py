"""Put a film finished on this Mac into the upload queue: .venv/bin/python render/queue3d.py <episode> <2027-01-06T19:30:00+05:30>. Uploads nothing."""
import sys,os,json,shutil,re
from datetime import datetime,timezone
ep,when=sys.argv[1:3];U='/Users/vikasbanjare/Downloads/zinda-naksha-uploader/';B=U+'render/build/india-facts/';log=open(U+'render/out/finish-'+ep+'.log').read() if os.path.exists(U+'render/out/finish-'+ep+'.log') else open(U+'render/out/finish-kailasa.log').read()
assert 'RESULT: ALL AUTO GATES PASS' in log,'checks have not all passed'
t=datetime.fromisoformat(when);assert t>datetime.now(timezone.utc)
P=json.load(open(B+'publish.json'));v=next(x for x in P if x['episode']==ep);assert not os.path.exists(U+f'done/{ep}.json'),'already uploaded'
s=json.load(open(U+'slots.json'));used={}
for f in os.listdir(U+'done'):
    m=U+'meta/'+f
    if f.endswith('.json') and os.path.exists(m):
        a=json.load(open(m)).get('publishAt')
        if a:used[datetime.fromisoformat(a)]=f
assert t not in used,('slot taken by',used.get(t));assert all(datetime.fromisoformat(x)!=t for k,x in s.items() if k!=ep),'slot reserved'
shutil.copy(B+f'out/{ep}/{ep}.mp4',U+f'videos/{ep}.mp4');shutil.copy(B+f'covers/{ep}.jpg',U+f'covers/{ep}.jpg');s[ep]=when;json.dump(s,open(U+'slots.json','w'),indent=1)
V=[x for x in json.load(open(U+'videos.json')) if x['episode']!=ep]+[{**v,'url':'-'}];json.dump(V,open(U+'videos.json','w'),ensure_ascii=False,indent=1)
Q=[x for x in json.load(open(U+'publish.json')) if x['episode']!=ep]+[v];json.dump(Q,open(U+'publish.json','w'),ensure_ascii=False,indent=1)
r=open(U+'reels.py').read();key=f"{v['order']}: (\"{t.day} {t:%B %Y}\", {t.hour}, {t.minute})"
r=re.sub(rf"(?<!\d){v['order']}: \(\"[^)]*\),? ?",'',r);r=r.replace('WHEN = {','WHEN = {'+key+', ',1);open(U+'reels.py','w').write(r)
print(ep,'order',v['order'],when,os.path.getsize(U+f'videos/{ep}.mp4'),'last slots:',sorted(str(k) for k in used)[-3:])
