"""Long takes: python3 engine/grab3d.py <voice generation_id> <transcript generation_id> <episode>. Reads the word times from this machine's session log, saves vo_raw.mp3 and words.txt, compares with script.json."""
import json,os,sys,subprocess,glob
vg,tg,ep=sys.argv[1:4];R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));E=f'{R}/episodes/{ep}/'
def walk(o):
    if isinstance(o,str):
        if o.startswith('{') and '"words"' in o:
            try:yield json.loads(o)
            except Exception:pass
    elif isinstance(o,list):
        for x in o:yield from walk(x)
    elif isinstance(o,dict):
        for x in o.values():yield from walk(x)
url=words=None
for f in sorted(glob.glob('/root/.claude/projects/**/*.jsonl',recursive=True),key=os.path.getmtime,reverse=True):
    for l in open(f,errors='ignore'):
        if '\\"generation_id\\"' not in l or(vg not in l and tg not in l):continue
        try:J=json.loads(l)
        except Exception:continue
        def strs(o):
            if isinstance(o,str) and o.startswith('{'):
                try:yield json.loads(o)
                except Exception:pass
            elif isinstance(o,list):
                for x in o:yield from strs(x)
            elif isinstance(o,dict):
                for x in o.values():yield from strs(x)
        for d in strs(J):
            for m in d.get('media') or []:
                if m.get('generation_id')==vg:url=m['url']
            for t in d.get('transcripts') or []:
                if t.get('generation_id')==tg:words=t['words']
    if url and words:break
assert url and words,('voice link' if words else 'words','not found')
w=[(x['text'],x['start']) for x in words];w[0]=(w[0][0],.05);open(E+'words.txt','w').write(' '.join(f'{a} {b}' for a,b in w));os.makedirs(f'{R}/out/{ep}',exist_ok=True)
subprocess.run(['curl','-sf','-o',f'{R}/out/{ep}/vo_raw.mp3',url],check=True);t=' '.join(json.load(open(E+'script.json'))['lines']).split()
print(ep,len(w),'words; script',len(t),'; same' if [a for a,_ in w]==t else '; DIFFERENT '+str([(a,b) for (a,_),b in zip(w,t) if a!=b][:6]))
