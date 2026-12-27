"""film.js + meta.json -> episode.json, so shot times never drift: python3 engine/meta.py <episode>
meta.json: {"tempo","turn","hook_end","root":Hz,"quiet":[a,b],"tension":[[a,b,strength]],"drums":[...],"claims":[[text,status]],"cues":[[t,name,gain,(dur)]],"look":"rang"}  all times are raw narration seconds"""
import json,re,sys,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));ep=sys.argv[1];E=f'{R}/episodes/{ep}/';c=json.load(open(E+'meta.json'));js=open(E+'film.js').read();sc=json.load(open(E+'script.json'))
sh=[float(x) for x in re.findall(r'^\[([\d.]+),(?:\(t|[A-Z])',js,re.M)];d=float(re.search(r'T\.film\(\{(?:shade:.*?)?dur:([\d.]+)',js)[1]);a,b=c['quiet']
pad=sorted([[0,1.1],[5,.7],[d*.33,1.1],[a-.3,.6],[a,.05],[b,1.4],[b+5,.7],[d*.72,1.2],[d*.82,.8],[d-5,1.6],[d-.8,.3]]);ten=[[0,.35],[4.5,.1]]
for x,y,v in c.get('tension',[]):ten+=[[x,.1],[x+.4,v],[y-.1,v],[y,0]]
mel=[];t=.8;i=0;N=c.get('notes','gPSmgPPgmS')
while t<d-1.5:
    if not(a-1.2<t<b) and i%7!=5:mel.append([round(t,2),N[(i*3)%len(N)],[2,1.7,1.4][i%3],N[(i*3+4)%len(N)]])
    t+=1.3 if i%4!=3 else 3;i+=1
json.dump({"state":sc['state'].split('|')[0],"title":sc['title'],"tempo":c.get('tempo',1.05),"look":c.get('look','rang'),"sources":sc['sources'],"claims":[{"t":x,"status":y} for x,y in c['claims']],"duration":d,"turn":c['turn'],"hook_end":c['hook_end'],"shots":sh+[d],"blackouts":[[0,.35],[d-.9,d]],"score":{"root":c['root'],"pad":pad,"tension":sorted(ten+[[d-.6,0]]),"wind":[[0,.06],[d-.6,.06]],"quiet":[[a,b]],"melody":mel,"drums":c.get('drums',[]),"cues":c['cues']}},open(E+'episode.json','w'),ensure_ascii=False)
print(ep,len(sh),'shots, longest',round(max(y-x for x,y in zip(sh,sh[1:]+[d])),2),'s, film',round(d/c.get('tempo',1.05),1),'s')
