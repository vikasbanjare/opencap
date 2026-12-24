"""Score and effects for Kuldhara, synthesised in code. Voice is ElevenLabs (out/<ep>/vo.mp3)."""
import numpy as np,subprocess,os,sys
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;D=51.75;N=int(SR*D);rng=np.random.default_rng(4);O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../out/rajasthan-01-kuldhara/')
def bp(x,lo,hi,o=2):return sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2):return sosfilt(butter(o,f,fs=SR,output='sos'),x)
mus=np.zeros((2,N));fx=np.zeros((2,N))
def add(b,t,s,g=1,pan=0):
    i=int(t*SR);n=min(len(s),N-i)
    if n>0:b[0,i:i+n]+=s[:n]*g*min(1,1-pan);b[1,i:i+n]+=s[:n]*g*min(1,1+pan)
T=lambda d:np.arange(int(d*SR))/SR
def pluck(f,d=5,br=.5):  # tanpura / santoor-like string, additive with inharmonic shimmer
    t=T(d);s=sum(np.sin(2*np.pi*f*k*(1+.00012*k*k)*t+k)*np.exp(-t*(.55+.22*k))*k**-(1.6-br)*(1+.5*np.sin(2*np.pi*(.5+.13*k)*t)) for k in range(1,16));return s*np.minimum(1,t/.004)*.16
def flute(f,d,to=None):
    t=T(d);fr=np.full(len(t),f*1.)
    if to:fr=f*(to/f)**np.clip((t-d*.45)/(d*.18),0,1)
    ph=2*np.pi*np.cumsum(fr*(1+.006*np.sin(2*np.pi*5.1*t)*np.clip(t-.35,0,1)))/SR;env=np.minimum(1,t/.18)*np.minimum(1,(d-t)/.35);return(np.sin(ph)+.28*np.sin(2*ph)+.09*np.sin(3*ph)+bp(rng.normal(0,1,len(t)),900,3200)*.05)*env*.2
def boom(d=2.6,f=46):t=T(d);return np.sin(2*np.pi*(f*t+26*(1-np.exp(-t*9))/9*1.4))*np.exp(-t*2.1)*.9+lp(rng.normal(0,1,len(t)),130)*np.exp(-t*4)*1.6
def tabla(f=190,d=.5):t=T(d);return np.sin(2*np.pi*(f*t-2.2*np.exp(-t*28)))*np.exp(-t*9)*.6+bp(rng.normal(0,1,len(t)),1500,5000)*np.exp(-t*90)*.4
def noise(d,lo,hi,env):t=T(d);return bp(rng.normal(0,1,len(t)),lo,hi)*env(t/d)
sa=138.59  # C#3
for i,t in enumerate(np.arange(0,50.4,.86)):  # tanpura cycle
    if 24.75<t<25.5 or 48.0<t<48.7: continue
    f=[sa*.75,sa,sa,sa/2][i%4];g=.75 if t<25.3 or t>34.8 else .5;add(mus,t,pluck(f),g*.7,[-.35,.3,-.15,.1][i%4])
t=T(D);pad=sum(np.sin(2*np.pi*sa/2*r*t+.7*np.sin(2*np.pi*.07*t+r))*a for r,a in((1,1),(1.5,.5),(2,.35),(1.003,.7)))*.055
lvl=np.interp(t,[0,1,4,9.4,10.5,14,14.4,17,21.3,24.6,25.2,25.4,28,34,41,42.5,46,48.4,49,50.7,51],[.6,1,.8,.8,1.7,1.9,.8,.6,1.2,1.7,.05,.5,.5,.6,1.2,.7,.8,.5,.4,.3,0]);mus+=pad*lvl
dis=sum(np.sin(2*np.pi*sa/2*r*t) for r in(1.0595,1.414))*.06;mus+=dis*np.interp(t,[0,9.6,11,13.9,14.3,21.2,22,24.6,24.9],[0,0,1,1.3,0,0,.9,1.1,0])
S={k:sa*2*2**(v/12) for k,v in dict(S=0,r=1,g=3,G=4,m=5,P=7,d=8,n=10,s=12).items()}  # bhairavi colours
for a,n,d,to,g in((.5,'P',1.5,'d',.5),(2.1,'m',1.7,'g',.5),(6.7,'S',1.1,'g',.55),(7.8,'m',1.5,'P',.55),(14.3,'P',1.4,'d',.8),(15.6,'P',1.4,'m',.8),(17.3,'g',2.4,'r',.7),(20,'S',1.3,None,.5),(35,'g',1.6,'m',.5),(43,'P',1.4,'s',.7),(44.3,'n',1.5,'d',.7),(45.8,'P',2.2,'m',.6),(48.8,'g',1.8,'S',.45)):add(mus,a,flute(S[n],d,S.get(to)),g*.55,.12)
for q in np.arange(28.7,34,.43):add(mus,q,tabla(150 if int(q*10)%3 else 210),.3,.15)
for q in np.arange(38.6,41,.6):add(mus,q,tabla(95,.8),.4)
# effects locked to picture
wind=bp(rng.normal(0,1,N),180,900)*(.5+.5*np.sin(2*np.pi*.11*t+1)*np.sin(2*np.pi*.047*t));fx+=wind*np.interp(t,[0,3,4,6,14,15,21,21.4,25,25.3,34.8,42,45,50,51.7],[.05,.12,.03,.03,.05,.13,.2,.08,.1,.0,.04,.06,.1,.12,.12])*1.1
for k in range(22):add(fx,.5+k*.125,noise(.16,500,2400,lambda u:np.sin(np.pi*u)**2*(1-u)),.34,rng.uniform(-.6,.6))
def whoosh(d=.8,lo=250,hi=3000):return noise(d,lo,hi,lambda u:np.sin(np.pi*u**1.6)**2)
for a,g in((3.6,.55),(6.1,.5),(9.1,.4),(17.0,.25),(34.5,.4),(36.2,.7),(45.2,.3)):add(fx,a,whoosh(),g)
def bell(f=880,d=2.4):q=T(d);return sum(np.sin(2*np.pi*f*r*q)*np.exp(-q*(2+r))*a for r,a in((1,1),(2.01,.5),(2.76,.35),(5.4,.15)))*.2
for a,f in((4.4,880),(5.95,1174),(28.65,740),(32.1,660),(38.65,740)):add(fx,a,bell(f),.5)
add(fx,9.75,boom(3.2,40),.75);add(fx,10.35,boom(1.6,55),.4);add(fx,13.7,boom(2.4,38),.8);add(fx,12.7,whoosh(1.2,120,1200),.7)
add(fx,17.05,noise(1.3,240,520,lambda u:(np.sin(u*95*(1+u))>.3)*np.sin(np.pi*u))*1,.22,-.4)
add(fx,21.36,boom(3.4,42),.9);add(fx,21.36,bell(311,3.5),.8)
rip=noise(1.15,700,9000,lambda u:(rng.random(len(u))>.86)*np.sin(np.pi*u**.6)*3+np.sin(np.pi*u)*.3);add(fx,25.3,rip,.42);add(fx,25.3,boom(1.4,60),.5)
for k in range(40):add(fx,28.75+k*.035,tabla(420+rng.uniform(-80,80),.09),.09,rng.uniform(-.7,.7))
add(fx,32.1,noise(1.9,900,6000,lambda u:np.sin(np.pi*u)*.8),.22);add(fx,33.6,boom(1.8,50),.6)
for k in range(6):
    q=T(.35);f0=rng.uniform(500,900);add(fx,36.9+k*.24+rng.uniform(0,.08),np.sin(2*np.pi*(f0*q+f0*1.6*q*q))*np.exp(-q*16),.18*(1-k*.1),rng.uniform(-.4,.4))
q=T(2.3);rum=lp(rng.normal(0,1,len(q)),85,3)*np.sin(np.pi*np.clip(q/2.3,0,1))**.7*6;add(fx,40.75,rum,.75)
for k in range(16):add(fx,41.1+k*.075,noise(.3,120,1400,lambda u:np.exp(-u*9)),rng.uniform(.2,.6),rng.uniform(-.6,.6))
add(fx,42.9,noise(2,1500,3800,lambda u:(np.sin(u*2*np.pi*7)>.55)*np.sin(np.pi*u)*.4),.12,.4)
for k in range(11):add(fx,45.8+k*.22,noise(.16,500,2400,lambda u:np.sin(np.pi*u)**2),.26,rng.uniform(-.5,.5))
add(fx,48.6,noise(2.1,60,400,lambda u:.5+.3*np.sin(u*40)*np.sin(u*17)),.12);add(fx,50.68,noise(.4,350,2600,lambda u:np.sin(np.pi*u**.5)**2),.8)
# hall
ir=rng.normal(0,1,(2,int(SR*2.6)));e=np.exp(-T(2.6)*2.3);ir=np.array([lp(c*e,4200) for c in ir]);ir/=np.sqrt((ir**2).sum(1,keepdims=True))
wet=np.array([fftconvolve(mus[c]*.8+fx[c]*.45,ir[c])[:N] for c in(0,1)]);bed=mus+fx+wet*.45
vo=np.zeros(N);has=os.path.exists(O+'vo.mp3')
if has:
    r=subprocess.run(['ffmpeg','-v','error','-i',O+'vo.mp3','-af','highpass=f=75,equalizer=f=220:t=q:w=1:g=-1.5,equalizer=f=3800:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=3:attack=8:release=120','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout;v=np.frombuffer(r,np.float32).astype(float);n=min(N,len(v));vo[:n]=v[:n]
    vo*=.13/np.sqrt((vo[np.abs(vo)>.01]**2).mean())
    ev=np.sqrt(np.maximum(0,lp(vo**2,4,1)));duck=1-.62*np.clip(ev/.06,0,1)
else:duck=1
bed*=.05/np.sqrt((bed**2).mean());mix=bed*duck+vo*1.0+np.array([fftconvolve(vo,ir[c])[:N]*.05 for c in(0,1)]);mix[:,-int(.15*SR):]*=np.linspace(1,0,int(.15*SR));mix/=max(1,np.abs(mix).max()/.95)
if has:
    import json;on=np.abs(vo)>.02;gap=20*np.log10(np.sqrt((vo[on]**2).mean())/np.sqrt(((bed*duck).mean(0)[on]**2).mean()));json.dump({'voice_over_bed_db':round(float(gap),1)},open(O+'audio.json','w'));print('voice over music',round(gap,1),'dB')
wavfile.write(O+'mix.wav',SR,(mix.T*32767).astype(np.int16));print('voice' if has else 'NO VOICE YET')
