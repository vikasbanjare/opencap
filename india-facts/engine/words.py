"""words.txt (word start word start ...) + vo_raw.mp3 -> chunks.json (raw times) and tempo-adjusted vo.mp3"""
import sys,json,subprocess
ep=sys.argv[1];E=f'episodes/{ep}/';m=json.load(open(E+'episode.json'));q=open(E+'words.txt').read().split();w=[[q[i],float(q[i+1])] for i in range(0,len(q),2)]
W=[[a,s,round(min(w[i+1][1]-.02 if i+1<len(w) else 9e9,s+(.42 if a[-1]=='।' else .6)),3)] for i,(a,s) in enumerate(w)];assert all(x[2]>x[1] for x in W);ph=[[]]
for x in W:
    ph[-1].append(x)
    if x[0][-1] in '।?,:.':ph.append([])
o=[]
for p in filter(None,ph):
    n=-(-len(p)//4);z=0
    for i in range(n):k=(len(p)-z+n-i-1)//(n-i);o.append(p[z:z+k]);z+=k
json.dump(o,open(E+'chunks.json','w'),ensure_ascii=False)
subprocess.run(['ffmpeg','-v','error','-y','-i',f'out/{ep}/vo_raw.mp3','-af',f"atempo={m.get('tempo',1)}",'-b:a','192k',f'out/{ep}/vo.mp3'],check=True);print(ep,len(W),'words',len(o),'captions')
