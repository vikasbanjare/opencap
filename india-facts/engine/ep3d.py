"""episode.json for a 3D film: python3 engine/ep3d.py <episode> <film module name>. Reads plan.json in the episode folder:
{state,title,tempo,sources,claims,root,mood:[[from,to,'calm|build|tense|joy']],cues:[[t,name,vol,(len)]],quiet:[[a,b]],hook_end,turn}. Shot times come from T in studio3d/<film>_film.py, all in raw narration seconds."""
import sys,json,re,random
ep,film=sys.argv[1:3];E=f'episodes/{ep}/';p=json.load(open(E+'plan.json'));ns={};src=open(f'studio3d/{film}_film.py').read();exec(re.search(r'^T=\[.*?\]\s*$',src,re.M|re.S)[0],ns);T=ns['T'];D=T[-1][1];Z=float(re.search(r'^TEMPO=([\d.]+)',src,re.M)[1]);assert abs(Z-p['tempo'])<1e-6,(Z,p['tempo'])
r=random.Random(p.get('seed',5));mel=[];t=.8;NOTE={'calm':(('S','m'),('g','P'),('P','g')),'build':(('g','P'),('m','P'),('P','S')),'tense':(('r','S'),('m','r'),('g','r')),'joy':(('P','s'),('g','P'),('m','P'))}
mood=lambda t:next((m for a,b,m in p['mood'] if a<=t<b),'calm');quiet=p.get('quiet',[])
while t<D-3:
    if not any(a-1<t<b for a,b in quiet):a,b=r.choice(NOTE[mood(t)]);mel.append([round(t,2),a,round(r.uniform(1.6,2.3),2),b])
    t+=r.uniform(3.6,5.2)
LV={'calm':.7,'build':1.15,'tense':.5,'joy':1.3};pad=[[a,LV[m]] for a,b,m in p['mood']]+[[D-1.4,1.4],[D-.2,.2]];ten=[]
for a,b,m in p['mood']:ten+=[[a,.05],[a+.8,.45],[b-.4,.4],[b,.03]] if m=='tense' else [[a,.03]]
drums=[[a+.2,b-.3,.55,p.get('bpm',100),.42] for a,b,m in p['mood'] if m in('build','joy')]
ten=sorted({round(a,2):v for a,v in ten}.items());ten=[list(x) for x in ten]
m=dict(state=p['state'],title=p['title'],tempo=Z,look='3d',format='explain',sources=p['sources'],claims=p['claims'],duration=D,turn=p['turn'],hook_end=p['hook_end'],shots=[x for _,x in T],blackouts=[[0,.05],[D-.5,D]],score=dict(root=p.get('root',138.59),pad=pad,tension=ten,wind=[[0,.05],[D,.05]],quiet=quiet,drums=drums,melody=mel,cues=sorted(p['cues'],key=lambda c:c[0])))
json.dump(m,open(E+'episode.json','w'),ensure_ascii=False);d=[(b[1]-a[1])/Z for a,b in zip(T,T[1:])];print(ep,len(T)-1,'shots, longest',round(max(d),2),'s; film',round(D/Z,2),'s; frames',round(D/Z*24))
