"""Voice take -> files: python3 engine/grab.py <generation_id> <episode>. Finds the finished take in this machine's session logs, saves vo_raw.mp3 and words.txt, and compares every word with script.json."""
import json,os,sys,subprocess,glob
gid,ep=sys.argv[1:3];R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));E=f'{R}/episodes/{ep}/'
def walk(o):
    if isinstance(o,str):
        if o.startswith('{') and '"words"' in o:
            try:yield json.loads(o)
            except Exception:pass
    elif isinstance(o,list):
        for x in o:yield from walk(x)
    elif isinstance(o,dict):
        for x in o.values():yield from walk(x)
for f in sorted(glob.glob('/root/.claude/projects/**/*.jsonl',recursive=True),key=os.path.getmtime,reverse=True):
    for l in open(f,errors='ignore'):
        if gid not in l or '\\"words\\"' not in l:continue
        for d in walk(json.loads(l)):
            for m in d.get('media',[]):
                if m['generation_id']!=gid or not m.get('words'):continue
                w=[];tag=0
                for x in m['words']:
                    s=x['text'];tag|=s.startswith('[')
                    if not tag:w.append((s,x['start']))
                    if s.endswith(']'):tag=0
                w[0]=(w[0][0],max(.05,w[0][1]));open(E+'words.txt','w').write(' '.join(f'{a} {b}' for a,b in w));os.makedirs(f'{R}/out/{ep}',exist_ok=True)
                subprocess.run(['curl','-sf','-o',f'{R}/out/{ep}/vo_raw.mp3',m['url']],check=True);t=' '.join(json.load(open(E+'script.json'))['lines']).split()
                z=lambda s:s.replace(':','।').rstrip('।,!?.');bad=[(p,q) for p,q in zip([a for a,_ in w],t) if z(p)!=z(q)]
                print(ep,len(w),'words, script',len(t),'SAME' if len(w)==len(t) and not bad else f'DIFFERENT {bad[:6]}',m['duration_secs'],'s');print(' '.join(f'{b:.2f}:{a}' for a,b in w));sys.exit()
sys.exit('take not found: read the finished status of the generation first')
