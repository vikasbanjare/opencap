"""Coded soundtrack for any episode: reads "score" in episode.json. No samples, no AI audio."""
import numpy as np,subprocess,os,sys,json
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
ep=sys.argv[1];R_=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));O=f'{R_}/out/{ep}/';m=json.load(open(f'{R_}/episodes/{ep}/episode.json'));C=m['score'];SR=48000;Z=m.get('tempo',1);D=m['duration']/Z;
for k in('string_env','pad','tension','wind','quiet','drums'):
    if k in C:C[k]=[[x[0]/Z,x[1]/Z]+x[2:] if k in('quiet','drums') else [x[0]/Z,x[1]] for x in C[k]]
for k in('melody','cues'):C[k]=[[x[0]/Z]+list(x[1:]) for x in C.get(k,[])]
N=int(SR*D)
rng=np.random.default_rng(C.get('seed',4))
bp=lambda x,lo,hi,o=2:sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
lp=lambda x,f,o=2:sosfilt(butter(o,f,fs=SR,output='sos'),x)
T=lambda d:np.arange(int(d*SR))/SR
mus=np.zeros((2,N));fx=np.zeros((2,N));t=np.arange(N)/SR
def add(b,a,s,g=1,pan=0):
    i=int(a*SR);n=min(len(s),N-i)
    if n>0 and i>=0:b[0,i:i+n]+=s[:n]*g*min(1,1-pan);b[1,i:i+n]+=s[:n]*g*min(1,1+pan)
noise=lambda d,lo,hi,env:bp(rng.normal(0,1,int(d*SR)),lo,hi)*env(T(d)[:int(d*SR)]/d)
def pluck(f,d=5,b=1.1):q=T(d);return sum(np.sin(2*np.pi*f*k*(1+.00012*k*k)*q+k)*np.exp(-q*(.55+.22*k))*k**-b*(1+.5*np.sin(2*np.pi*(.5+.13*k)*q)) for k in range(1,16))*np.minimum(1,q/.004)*.16
def flute(f,d,to=None):
    q=T(d);fr=np.full(len(q),f*1.)
    if to:fr=f*(to/f)**np.clip((q-d*.45)/(d*.18),0,1)
    ph=2*np.pi*np.cumsum(fr*(1+.006*np.sin(2*np.pi*5.1*q)*np.clip(q-.35,0,1)))/SR;return(np.sin(ph)+.28*np.sin(2*ph)+.09*np.sin(3*ph)+bp(rng.normal(0,1,len(q)),900,3200)*.05)*np.minimum(1,q/.18)*np.minimum(1,(d-q)/.35)*.2
def boom(d=2.6,f=46):q=T(d);return np.sin(2*np.pi*(f*q+4*(1-np.exp(-q*9))))*np.exp(-q*2.1)*.9+lp(rng.normal(0,1,len(q)),130)*np.exp(-q*4)*1.6
def tabla(f=190,d=.5):q=T(d);return np.sin(2*np.pi*(f*q-2.2*np.exp(-q*28)))*np.exp(-q*9)*.6+bp(rng.normal(0,1,len(q)),1500,5000)*np.exp(-q*90)*.4
def bell(f=880,d=2.4):q=T(d);return sum(np.sin(2*np.pi*f*r*q)*np.exp(-q*(2+r))*a for r,a in((1,1),(2.01,.5),(2.76,.35),(5.4,.15)))*.2
def drops(d,n,g=1):
    b=np.zeros(int(d*SR))
    for _ in range(n):
        q=T(.3);f0=rng.uniform(500,1100);s=np.sin(2*np.pi*(f0*q+f0*1.5*q*q))*np.exp(-q*17)*rng.uniform(.3,1);i=rng.integers(0,max(1,len(b)-len(q)));b[i:i+len(q)]+=s[:len(b)-i]
    return b*g*.3
def scatter(d,n,make):
    b=np.zeros(int(d*SR))
    for _ in range(n):
        x=make();i=rng.integers(0,max(1,len(b)-len(x)));b[i:i+len(x)]+=x[:len(b)-i]
    return b
crowd=lambda d:scatter(d,int(d*28),lambda:tabla(420+rng.uniform(-80,80),.09)*.3)
def chirp():q=T(.2);f=rng.uniform(2100,3500);return np.sin(2*np.pi*f*q+4*np.sin(2*np.pi*11*q))*np.sin(np.pi*q/.2)**2*.12
birds=lambda d:scatter(d,int(d*4),chirp)
hum=lambda u:np.sin(np.pi*u);sq=lambda u:np.sin(np.pi*u)**2
FX={'whoosh':lambda d:noise(d or .8,250,3000,lambda u:np.sin(np.pi*u**1.6)**2),'boom':lambda d:boom(d or 2.6),'deep':lambda d:boom(d or 3.4,38),'bell':lambda d:bell(880,d or 2.4),'lowbell':lambda d:bell(330,d or 3.4),
 'rip':lambda d:noise(1.15,700,9000,lambda u:(rng.random(len(u))>.86)*np.sin(np.pi*u**.6)*3+np.sin(np.pi*u)*.3)*.45+np.pad(boom(1.1,60),(0,max(0,int(1.15*SR)-int(1.1*SR))))[:int(1.15*SR)]*.4,
 'rumble':lambda d:lp(rng.normal(0,1,int(d*SR)),85,3)*np.sin(np.pi*np.arange(int(d*SR))/int(d*SR))**.7*6,'whistle':lambda d:(lambda q:np.sin(2*np.pi*(1500*q-(520/(d or 1))*q*q))*np.minimum(1,q*4)*np.exp(-q*.4)*.16+bp(rng.normal(0,1,len(q)),900,2500)*np.minimum(1,q*3)*.09)(T(d or 1)),
 'thud':lambda d:boom(.9,62)*.8+np.pad(noise(.3,120,1500,lambda u:np.exp(-u*8)),(0,int(.9*SR)-int(.3*SR)))*.7,'puff':lambda d:noise(d or .2,500,2400,sq),'drops':lambda d:drops(d,int(d*7)),'rain':lambda d:noise(d,1200,9000,lambda u:np.minimum(1,np.minimum(u*6,(1-u)*6)))*.5,
 'river':lambda d:noise(d,180,1500,lambda u:np.minimum(1,np.minimum(u*5,(1-u)*5))*(.8+.2*np.sin(u*40)))*.7,'creak':lambda d:noise(d or 1.2,240,560,lambda u:(np.sin(u*95*(1+u))>.3)*hum(u)),'shimmer':lambda d:sum(np.pad(bell(f,d or 2),(int(i*.07*SR),0))[:int((d or 2)*SR)] for i,f in enumerate((1046,1318,1568,2093)))*.35,
 'tick':lambda d:tabla(420,.12),'crowd':lambda d:crowd(d or 1.5),'heli':lambda d:lp(rng.normal(0,1,int(d*SR)),420)*hum(np.arange(int(d*SR))/int(d*SR))*3+noise(d,400,1800,sq)*.5,'thunder':lambda d:lp(rng.normal(0,1,int((d or 3)*SR)),170)*np.exp(-T(d or 3)*1.3)*(1+np.sin(T(d or 3)*19)*.5)*4,'birds':lambda d:birds(d or 2)}
sa=C.get('root',138.59);iv=dict(S=0,r=1,R=2,g=3,G=4,m=5,M=6,P=7,d=8,D=9,n=10,N=11,s=12);nt=lambda k:sa*4*2**(iv[k]/12)/1
quiet=C.get('quiet',[])
for i,a in enumerate(np.arange(0,D-1.2,C.get('pulse',.86))):
    if any(x<a<y for x,y in quiet):continue
    add(mus,a,pluck([sa*C.get('fifth',.75),sa,sa,sa/2][i%4]),.7*float(np.interp(a,*zip(*C.get('string_env',[[0,1],[D,1]])))),[-.35,.3,-.15,.1][i%4])
pad=sum(np.sin(2*np.pi*sa/2*r*t+.7*np.sin(2*np.pi*.07*t+r))*a for r,a in((1,1),(1.5,.5),(2,.35),(1.003,.7)))*.055;mus+=pad*np.interp(t,*zip(*C['pad']))
if 'tension' in C:mus+=sum(np.sin(2*np.pi*sa/2*r*t) for r in(1.0595,1.414))*.06*np.interp(t,*zip(*C['tension']))
for a,n,d,*to in C.get('melody',[]):add(mus,a,flute(nt(n)/ (1 if sa*4<700 else 2)*1,d,(nt(to[0])/(1 if sa*4<700 else 2)) if to else None),.33,.12)
for a,b,step,f,g in C.get('drums',[]):
    for i,q in enumerate(np.arange(a,b,step)):add(mus,q,tabla(f*(1.4 if i%4==2 else 1)),g*(1.25 if i%4==0 else .8),.1*(-1)**i)
if C.get('wind'):fx+=bp(rng.normal(0,1,N),180,900)*(.5+.5*np.sin(2*np.pi*.11*t+1)*np.sin(2*np.pi*.047*t))*np.interp(t,*zip(*C['wind']))*1.1
for c in C['cues']:
    a,k,g=c[:3];add(fx,a,FX[k](c[3] if len(c)>3 else None),g,c[4] if len(c)>4 else 0)
ir=rng.normal(0,1,(2,int(SR*2.6)));e=np.exp(-T(2.6)*2.3);ir=np.array([lp(c*e,4200) for c in ir]);ir/=np.sqrt((ir**2).sum(1,keepdims=True))
bed=mus+fx+np.array([fftconvolve(mus[c]*.8+fx[c]*.45,ir[c])[:N] for c in(0,1)])*.45
r=subprocess.run(['ffmpeg','-v','error','-i',O+'vo.mp3','-af','highpass=f=75,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3800:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=3:attack=8:release=120','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
v=np.frombuffer(r,np.float32).astype(float);vo=np.zeros(N);n=min(N,len(v));vo[:n]=v[:n];vo*=.13/np.sqrt((vo[np.abs(vo)>.01]**2).mean());ev=np.sqrt(np.maximum(0,lp(vo**2,4,1)));duck=1-.62*np.clip(ev/.06,0,1)
bed*=.055/np.sqrt((bed**2).mean());mix=bed*duck+vo+np.array([fftconvolve(vo,ir[c])[:N]*.05 for c in(0,1)]);k=int(.15*SR);mix[:,-k:]*=np.linspace(1,0,k);mix/=max(1,np.abs(mix).max()/.95)
on=np.abs(vo)>.02;gap=20*np.log10(np.sqrt((vo[on]**2).mean())/np.sqrt(((bed*duck).mean(0)[on]**2).mean()));json.dump({'voice_over_bed_db':round(float(gap),1)},open(O+'audio.json','w'));print('voice over music',round(gap,1),'dB');wavfile.write(O+'mix.wav',SR,(mix.T*32767).astype(np.int16))
