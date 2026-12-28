"""Shorter version of a finished 3D film, cut only at shot boundaries.
python3 engine/cutdown.py <episode> <film module> <tail seconds to drop, raw> <first dropped shot>-<last dropped shot> ...
Writes episodes/<episode>-short/ (words, voice, episode.json, film.js) and keep.json for finish3d."""
import sys,json,re,subprocess,os
ep,film,tail=sys.argv[1],sys.argv[2],float(sys.argv[3]);A=f'episodes/{ep}/';B=f'episodes/{ep}-short/';os.makedirs(B,exist_ok=True)
src=open(f'studio3d/{film}_film.py').read();ns={};exec(re.search(r'^T=\[.*?\]\s*$',src,re.M|re.S)[0],ns);T=ns['T'];Z=float(re.search(r'^TEMPO=([\d.]+)',src,re.M)[1]);n=[a for a,_ in T];fr=[round(t/Z*24) for _,t in T]
drop=set()
for r in sys.argv[4:]:
    a,b=r.split('-');drop|=set(n[n.index(a):n.index(b)+1])
R=lambda f:f/24*Z  # raw seconds of a frame
keep=[s for s in n[:-1] if s not in drop];cuts=[];i=0
while i<len(n)-1:
    if n[i] in drop:
        j=i
        while n[j] in drop:j+=1
        cuts.append([R(fr[i]),R(fr[j])]);i=j
    else:i+=1
tf=round(tail/Z*24);end=R(fr[-1]-tf);cuts=[[round(a,4),round(b,4)] for a,b in cuts]
gone=lambda t:any(a-.03<=t<b-.03 for a,b in cuts);mp=lambda t:t-sum(min(t,b)-a for a,b in cuts if t>a);D=round(mp(end),4)
q=open(A+'words.txt').read().split();W=[(q[k],float(q[k+1])) for k in range(0,len(q),2)];w=[(a,round(mp(t),3)) for a,t in W if not gone(t)];open(B+'words.txt','w').write(' '.join(f'{a} {t}' for a,t in w))
for a,b in cuts:print('CUT',' '.join(x for x,t in W if a-.03<=t<b-.03))
seg=[];p=0
for a,b in cuts+[[end,end]]:seg.append((p,a));p=b
f=';'.join(f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b-a-.02:.4f}:d=0.02[s{k}]" for k,(a,b) in enumerate(seg))+';'+''.join(f'[s{k}]' for k in range(len(seg)))+f'concat=n={len(seg)}:v=0:a=1[o]'
subprocess.run(['ffmpeg','-v','error','-y','-i',A+'vo_raw.mp3','-af' if 0 else '-filter_complex',f,'-map','[o]','-b:a','192k',B+'vo_raw.mp3'],check=True)
m=json.load(open(A+'episode.json'));m['duration']=D;m['shots']=[round(mp(R(x)),4) for a,x in zip(n,fr) if a in keep]+[D];m['turn']=round(mp(m['turn']),2);m['blackouts']=[[0,.05],[round(D-.5,2),D]];s=m['score']
for k in('cues','melody','pad','tension','wind'):s[k]=[[round(mp(x[0]),3)]+list(x[1:]) for x in s.get(k,[]) if not gone(x[0]) and x[0]<=end]
for k in('drums','quiet'):s[k]=[[round(mp(x[0]),3),round(mp(x[1]),3)]+list(x[2:]) for x in s.get(k,[]) if mp(x[1])-mp(x[0])>.8]
s['pad']+=[[D-1.4,1.4],[D-.2,.2]];json.dump(m,open(B+'episode.json','w'),ensure_ascii=False)
t=open(A+'film.js').read();t=t.replace(f"ep:'{ep}'",f"ep:'{ep}-short'",1);t=re.sub(r'dur:[\d.]+',f'dur:{D},cuts:{json.dumps(cuts)}',t,1);open(B+'film.js','w').write(t)
json.dump(dict(keep=keep,frames=fr[-1]-tf-sum(fr[n.index(x)+1]-fr[n.index(x)] for x in drop),tail=tf),open(B+'keep.json','w'))
print(ep,'->',round(D/Z,2),'s;',len(w),'words;',len(keep),'shots; longest',round(max((b-a)/Z for a,b in zip(m['shots'],m['shots'][1:])),2))
