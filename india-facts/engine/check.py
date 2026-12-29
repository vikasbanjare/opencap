"""Hard gate for a finished episode: python3 engine/check.py <episode>. Exit code 1 if any rule fails."""
import sys,json,glob,subprocess,re,os
import numpy as np
from PIL import Image
ep=sys.argv[1];R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));E=f'{R}/episodes/{ep}/';O=f'{R}/out/{ep}/'
m=json.load(open(E+'episode.json'));ch=json.load(open(E+'chunks.json'));bad=0
def g(rule,ok,info=''):
    global bad;bad+=not ok;print(('PASS ' if ok else 'FAIL ')+rule+(f'  [{info}]' if info else ''))
Z=m.get('tempo',1);ch=[[[w,a/Z,b/Z] for w,a,b in c] for c in ch]
for k in('duration','turn','hook_end'):m[k]=round(m[k]/Z,2)
m['shots']=[x/Z for x in m['shots']];m['blackouts']=[[a/Z,b/Z] for a,b in m['blackouts']]
words=[w for c in ch for w in c];D=m['duration']
X=m.get('format')=='explain'
g('1.1 length '+('65-118 s' if X else '25-60 s'),65<=D<=118 if X else 25<=D<=60,f'{D}s')
first=[w for w in words if w[2]<=m['hook_end']+.01];g('1.2 hook <=12 words by 4.5 s (13 if done by 4.2 s)',(len(first)<=12 or len(first)==13 and m['hook_end']<=4.2) and first[-1][0][-1]=='।' and m['hook_end']<=4.5,f"{len(first)} words, {m['hook_end']}s")
X or g('1.3 turn at 35-60%',.35<=m['turn']/D<=.6,f"{m['turn']/D:.0%}")
g('1.4 sources and claim labels',len(m['sources'])>=2 and all(c['status'] in('documented','estimate','theory','legend') for c in m['claims']),f"{len(m['sources'])} sources, {len(m['claims'])} claims")
sh=np.diff(m['shots']);g('4.4 no shot over 4.5 s',sh.max()<=4.5 and abs(m['shots'][-1]-D)<.02,f'longest {sh.max():.2f}s of {len(sh)}')
g('5.3 captions <=4 words',max(map(len,ch))<=4)
F=sorted(glob.glob(O+'frames/*.jpg'));g('7.1 frame count',abs(len(F)-D*24)<=1.5,str(len(F)))
bl=lambda t:any(a<=t<=b for a,b in m['blackouts'])
from multiprocessing import get_context  # fork: on a Mac the default start method would run this whole file again in every helper
Pool=get_context('fork').Pool
def load(f):
    im=Image.open(f);im.draft('RGB',(270,480));return np.asarray(im.convert('RGB').resize((135,240),Image.BOX))
neon=[];lum=[];mot=[];S=[];prev=None
with Pool(4) as pool: A=pool.map(load,F,chunksize=40)
for a in A:
    a=a.astype(float)/255;mx=a.max(2);sat=np.where(mx>0,(mx-a.min(2))/np.maximum(mx,1e-6),0)
    neon.append(((sat>.85)&(mx>.85)).mean());lum.append(mx.mean());lin=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);L=lin@[.2126,.7152,.0722]
    S.append(L.reshape(6,40,5,27).mean((1,3)));mot.append(1 if prev is None else np.abs(a-prev).max(2).mean());prev=a
near=np.mean([(a.max(2)<51).mean() for a in A]);col=[]
for a in A[::24]:
    q=a.reshape(-1,3).astype(float)/255;mx=q.max(1);c=mx-q.min(1);k=(mx>.2)&(c>.22*mx);col.append(k.mean())
if X:g('3.4 not dark, colourful (explain films)',near<.2 and np.mean(col)>.4,f'near-black {near:.0%}, colour {np.mean(col):.0%}')
g('3.1 no neon (<2%)',max(neon)<.02,f'max {max(neon):.2%}')
br=[l for i,l in enumerate(lum) if not bl(i/24)];g('3.2 brightness 4-75%',min(br)>.04 and max(br)<.75,f'{min(br):.0%}-{max(br):.0%}')
run=mr=0
for x in mot:
    run=run+1 if x<.0012 else 0;mr=max(mr,run)
g('4.5 no dead frames >0.5 s',mr<=12,f'longest still {mr/24:.2f}s')
S=np.array(S);worst=0  # flashes: opposing swings >=10% luminance per tile
for y in range(6):
    for x in range(5):
        s=S[:,y,x];ext=s[0];d=0;ev=[]
        for i,v in enumerate(s):
            if d>=0 and v>ext or d<=0 and v<ext: 
                if d: ext=v
            if abs(v-ext)>=.1: d=1 if v>ext else -1;ext=v;ev.append(i)
        for i in ev: worst=max(worst,sum(i<=e<i+24 for e in ev)/2)
g('4.7 <=3 flashes per second',worst<=3,f'worst {worst}')
bx=json.load(open(O+'boxes.json'));out={(b['s']) for q in bx.values() for b in q if b['x0']<110 or b['x1']>970 or b['y0']<200 or b['y1']>1540}
g('5.1 text in safe area',not out,', '.join(out))
os.path.exists(O+'src') or subprocess.run(['node',R+'/engine/render.js',ep,'bg']+[str(round((c[0][1]+c[-1][2])/2,2)) for c in ch],check=True)
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)@np.array([.2126,.7152,.0722]);cr=[]
for f,b in json.load(open(O+'bg.json')):
    if not b: continue
    b=b[0]
    if b.get('stroke'):  # outlined captions: the outline is the background of the letters (WCAG 1.4.3)
        h=lambda s:lin(np.array([int(s[i:i+2],16) for i in(1,3,5)])/255);cr.append(((h(b['on'])+.05)/(h(b['stroke'])+.05),f));continue
    a=np.asarray(Image.open(O+'bg/'+f).convert('RGB').crop([int(b[k]) for k in('x0','y0','x1','y1')])).astype(float)/255
    cr.append(((lin(np.array([0xec,0xc6,0x7c])/255)+.05)/(np.percentile(lin(a),95)+.05),f))
g('5.2 caption contrast >=4.5',min(cr)[0]>=4.5,f'lowest {min(cr)[0]:.1f}:1 at {min(cr)[1][:-4]}s')
v=O+ep+'.mp4'
if os.path.exists(v):
    if subprocess.run(['which','ffprobe'],capture_output=True).returncode:
        z=subprocess.run(['ffmpeg','-hide_banner','-i',v],capture_output=True,text=True).stderr;k=re.search(r'Video: (\w+).*?, (\d+)x(\d+).*?, ([\d.]+) fps',z);q={'video':dict(codec_name=k[1],width=int(k[2]),height=int(k[3]),r_frame_rate=k[4]+'/1'),'audio':dict(codec_name=re.search(r'Audio: (\w+)',z)[1])}
    else:p=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',v]))['streams'];q={s['codec_type']:s for s in p}
    g('7.1 1080x1920 24fps H.264 AAC',(q['video']['width'],q['video']['height'],q['video']['r_frame_rate'],q['video']['codec_name'],q.get('audio',{}).get('codec_name'))==(1080,1920,'24/1','h264','aac'))
    e=subprocess.run(['ffmpeg','-hide_banner','-i',v,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary')[-1]
    I=float(re.search(r'I:\s+(-?[\d.]+)',e)[1]);T=float(re.search(r'Peak:\s+(-?[\d.]+)',e)[1]);g('6.1 -14 LUFS +-1, peak <= -1',abs(I+14)<=1 and T<=-1,f'{I} LUFS, {T} dBTP')
    G=json.load(open(O+'audio.json'))['voice_over_bed_db'];g('6.2 voice >=12 dB above music and effects',G>=12,f'{G} dB')
else: g('7.1 / 6.1 finished video',False,'no mp4 yet')
print('\nRESULT:','ALL AUTO GATES PASS' if not bad else f'{bad} FAILED');sys.exit(bad>0)
