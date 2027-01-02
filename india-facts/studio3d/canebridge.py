"""The cane bridge of Komsing on the Siang, Arunachal Pradesh (measured 1912): every model of the film. 1 unit = 1 m, z up, water level z=0.
The bridge runs along x, the river along y and flows towards -y (towards a camera that looks upstream, to +y).
From research.md: 218 m along the footway, footway 15.2 m above the water in the middle and 39.6 m at the ends, 30 lengthwise ropes of split cane, 59 hoops of four twisted canes 0.9 to 7 m apart,
two hand cables of six strands 1.4 to 2 m above the footway, footway 25 to 30 cm wide, log frames 6.4 m high with 3 m buttress posts, ropes tied to trees and rocks.
Artist's guesses: every face (nobody's likeness), the exact cut of the clothes, the shape of the valley, the grey of old cane, hand cables drawn 1.4 m up.
Colour world: jade river and blue-green wet forest against fresh gold cane; madder red only on people."""
import sys,os,math,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,dholavira as D,nainsingh as M,laungi as G,people as H
from lib import V
from mathutils import Matrix,Quaternion
from people import A3,Op,cap as Cp,ell,Part,CLOTH,shell,cloth as _cl,torso,limbs,skirt,skirtW,sash as _sash,rgb,mix,ss,necklace
from dholavira import K,Sh,N,keyval,fastmesh,gridf,fb,sweep,smooth,ribbon,TAU,key,act,lean,reach,local,kneel,squat,Rx,Ry,Rz,S01
from nainsingh import man,walk,give,put,chest,fist,grip,palm,expr,person,inst,empty
from laungi import tq
PL=B.plain
S=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
GOLD3=('#8f5a12','#dca02c','#ffdc78');GREY3=('#4b473c','#7b7565','#a8a18c')
L=109.;Z0=15.2;ZE=39.6
zf=lambda x:Z0+(ZE-Z0)*(np.asarray(x,float)/L)**2
dzf=lambda x:2*(ZE-Z0)*np.asarray(x,float)/L**2
def FW(x,dz=.03):return (x,0.,float(zf(x))+dz)
# =====================================================================  people
def _lines(c,v,c2,sx=.064,sz=.072,w=.0050):
    a=np.abs((v[:,0]+.5*sx)%sx-sx/2)<w*(np.abs(v[:,1])<.5);b=np.abs(v[:,2]%sz-sz/2)<w;d=np.abs(v[:,2]%(sz*3)-sz)<w*1.9;return mix(c,c2,np.maximum((a|b)*.70,d*.9))
def topi(s,L_):
    n=40;pr=[(.098,1.645),(.120,1.652),(.168,1.640),(.174,1.646),(.170,1.653),(.128,1.672),(.113,1.690),(.112,1.716),(.104,1.752),(.084,1.784),(.050,1.803),(.014,1.810),(.012,1.822),(.001,1.824)];a=np.arange(n)*TAU/n;v=np.array([[math.cos(q)*r,.016+math.sin(q)*r*1.14,z-.05*math.sin(q)*r] for r,z in pr for q in a]);m=len(pr);i=np.arange(m-1)[:,None]*n;j=np.arange(n)[None,:];f=np.stack(np.broadcast_arrays(i+j,i+(j+1)%n,i+n+(j+1)%n,i+n+j),-1).reshape(-1,4);c=np.repeat(np.array([rgb('#c8b583')]*5+[rgb('#8c744a')]*2+[rgb('#d6c492')]*7),n,0);return Part(v,f,CLOTH,c,s.one(len(v),'head'))
def canehat(s,L_,lod):
    sk=H.headops(s,L_)[1:2]+H.headops(s,L_)[3:4];line=lambda Y:1.668-.024*ss(Y,-.06,.03)-.030*ss(Y,.03,.10);an=lambda X,Y:np.arctan2(X,-(Y-.02));o=shell(sk,.027,[lambda X,Y,Z:line(Y)-Z],lambda X,Y,Z:-.0016*np.sin(an(X,Y)*22)*np.sin(Z*420)-.004*(np.abs(Z-line(Y)-.006)<.006),.005)
    def cf(v):
        x=an(v[:,0],v[:,1]);c=mix(np.tile(rgb('#c98e34'),(len(v),1)),rgb('#7c4c18'),(np.sin(x*22)*np.sin(v[:,2]*420)>.25)*.62);c=mix(c,rgb('#5a3212'),(v[:,2]<line(v[:,1])+.011)*1.);return c
    v,q=_cl(o,A3(-.15,-.16,1.56),A3(.15,.18,1.84),.0042,lod);return Part(v,q,CLOTH,cf(v).astype(np.float32),s.one(len(v),'head'))
def dress_adi(kind,s,L_,body_,ops,lod):
    """outfit 'adi': cut 'tunic' (red cloth with blue lines, short sleeves, short wrap), 'coat' (long blue coat) or 'gale' (women: lined red skirt, plain blouse, blue beads). Bare feet, sash, close brimless cane hat."""
    out=[];hide=[];b=s.b;sd=L_['seed']*1.7;to=torso(s);lb=limbs(s);T=lambda p,x:(p[0]*x,p[1],p[2]);f=(s.wr-s.el).normalized();d=(s.el-s.sh).normalized();cut=L_['cut'];rc,tr=rgb(L_['robe']),rgb(L_['trim'])
    def add(o,lo,hi,colf,Wf,h=.0060,c_=True):
        v,q=_cl(o,lo,hi,h,lod);c=colf(v) if callable(colf) else np.tile(rgb(colf),(len(v),1));out.append(Part(v,q,CLOTH,c.astype(np.float32),Wf(v,q)))
        if c_:hide.append(o)
    nk=lambda X,Y,Z:-(np.sqrt(X**2+(Y-.006)**2+((Z-1.465)*.85)**2)-.066)
    if cut!='gale':
        hem=L_.get('leg',.40);o=[ell((0,.008,.94),(.150*b,.118*b,.10),k=.05),ell((0,.010,.865),(.075,.085,.065),k=.05)]
        for x in(1,-1):o+=[Cp(T(s.hip,x),T(s.kn,x),.092*b,.074*b,k=.03),Cp(T(s.kn,x),T(s.an,x),.074*b,.064*b,k=.03)]
        lo,hi=A3(-.26,-.2,hem-.02),A3(.26,.2,1.02);o+=[Op('d',lambda X,Y,Z:-.0034*np.sin(Z*95+X*34+3*np.sin(Y*20))*np.exp(-((Z-.47)/.10)**2),lo,hi),Op('i',lambda X,Y,Z:np.maximum(hem-Z,Z-1.0),A3(-.3,-.25,-.05),hi,.004)]
        for x in(1,-1):c=s.kn.lerp(s.an,(s.kn.z-hem)/(s.kn.z-s.an.z));o.append(Cp(T(c+V((0,0,.06)),x),T(c-V((0,0,.06)),x),.054*b,k=.006,m='s'))
        add(o,lo,hi,L_['pants'],lambda v,q:s.weights(v,q,it=10,soft=.02,only=('hips','thigh','shin')))
    lng=cut=='coat';al=to+lb[0:4]+lb[8:12];sl=.13 if cut=='tunic' else .20;ex=[]
    if lng:
        for x in(1,-1):ex+=[Cp(T(s.sh,x),T(s.el,x),.058*b,.051*b,k=.03),Cp(T(s.el,x),T(s.wr,x),.050*b,.043*b,k=.03)]
        sleeve=lambda X,Y,Z:np.where(np.abs(X)>.25,(np.abs(X)-s.wr.x)*f.x+(Y-s.wr.y)*f.y+(Z-s.wr.z)*f.z+.012,-.1)
    else:
        sleeve=lambda X,Y,Z:np.where(np.abs(X)>s.sw+.012,(np.abs(X)-s.sh.x)*d.x+(Y-s.sh.y)*d.y+(Z-s.sh.z)*d.z-sl,-.1)
    zb=.93;fold=lambda X,Y,Z:-.0034*np.sin(Z*48+X*30+2*np.sin(X*14+sd)+Y*24)*np.exp(-((Z-1.05)/.14)**2)-.0026*np.sin((np.abs(X)*.6-Z*.8)*95+sd)*(np.abs(X)>.22)
    pat=lambda v:_lines(np.tile(rc,(len(v),1)),v,tr) if L_.get('lines') else np.tile(rc,(len(v),1))*(1+.10*np.sin(v[:,2:3]*260)*np.sin(v[:,0:1]*240))
    def cf(v):
        c=pat(v);w=sleeve(v[:,0],v[:,1],v[:,2]);e=(np.abs(v[:,0]-.006)<.010)&(v[:,1]<-.04);c=mix(c,rgb(L_.get('edge',L_['trim'])),(((w>-.026)&(np.abs(v[:,0])>.17))|(e&(cut!='gale'))|(nk(v[:,0],v[:,1],v[:,2])>-.014))*1.);return c
    if cut=='gale':
        bc=rgb(L_['blouse']);cf=lambda v:mix(np.tile(bc,(len(v),1)),rgb(L_['trim']),(((sleeve(v[:,0],v[:,1],v[:,2])>-.018)&(np.abs(v[:,0])>.17))|(nk(v[:,0],v[:,1],v[:,2])>-.012))*1.)
    add(shell(al+ex,.0135 if cut!='gale' else .010,[lambda X,Y,Z:zb-Z,sleeve,nk],fold,.005),A3(-.62,-.24,zb-.03),A3(.62,.24,1.50),cf,lambda v,q:s.weights(v,q,it=8,only=('hips','spine','chest','clav','neck','uparm','fore')))
    hem=dict(tunic=.62,coat=.47,gale=.15)[cut];o,lo,hi=skirt(s,hem,dict(tunic=.175,coat=.190,gale=.190)[cut],.55,sd,.25)
    def cs(v):
        c=pat(v);q=v[:,2]<hem+.022;c=mix(c,rgb(L_.get('edge',L_['trim'])),(q|((np.abs(v[:,0]-.006)<.011)&(v[:,1]<0)&lng))*1.)
        if cut=='gale':c=mix(c,rgb('#e9dcc0'),(np.abs(v[:,2]-hem-.085)<.010)*1.)
        return c
    add(o,lo,hi,cs,lambda v,q:skirtW(s,v),.0066);o,lo,hi=_sash(s,1.005,.034,.040,sd);add(o,lo,hi,L_['belt'],lambda v,q:s.weights(v,q,it=8,soft=.03,only=('hips','spine')),.005)
    if cut=='gale':
        for a,bb,r,nn,c in((1.318,1.440,.0052,46,'#2f6fae'),(1.262,1.436,.0048,56,'#e6dcc2')):out+=necklace(s,ops,a,bb,.084,r,nn,body_,col=rgb(c),mat=H.EYE,lift=.012)
    if L_.get('hat'):out.append(canehat(s,L_,lod))
    return out,hide
if not hasattr(H,'dress_cb'):
    _d0=H.dress;_b0=H.bun
    def _dr(kind,s,L_,body_,ops,lod):
        if L_.get('outfit')=='adi':return dress_adi(kind,s,L_,body_,ops,lod)
        r=_d0(kind,s,L_,body_,ops,lod)
        if L_.get('topi'):r[0].append(topi(s,L_))
        return r
    H.dress=_dr;H.bun=lambda s,L_,flowers=True:_b0(s,L_,flowers and L_.get('outfit')!='adi');H.dress_cb=1
RED,BLU,NVY,CRM,MAD='#8a2820','#22417a','#1b2c52','#e9dcc0','#8c2420'
SK=('#b98058','#a9704a','#c48d64','#9c6642')
_a=dict(outfit='adi',cbv=2,turban=None,moustache=None,beard=None,stubble=.03,shawl=None,border=None,build=1.02)
_t=lambda k,**o:('worker',dict(_a,**{**dict(cut='tunic',robe=RED,trim=BLU,edge=NVY,lines=1,pants='#26324f',belt='#d9b25a',skin=SK[k],hat=1),**o}))
_c=lambda k,**o:('worker',dict(_a,**{**dict(cut='coat',robe='#2b5598',trim='#b8322a',edge='#b8322a',pants='#3a3530',belt='#a5241f',skin=SK[k],hat=1),**o}))
_g=lambda k,bl,**o:('villager_woman',dict(outfit='adi',cbv=2,cut='gale',robe=RED,trim=BLU,edge=NVY,lines=1,blouse=bl,belt='#1f3a6e',skin=SK[k],**{**dict(height=.93),**o}))
M.LOOKS.update(tado=_t(0,face=6,height=.99),boni=_c(2,face=3,height=.98),c3=_t(1,face=8,height=1.0,build=1.06),c4=_c(3,face=10,height=.97,robe='#234a84'),c5=_t(2,face=1,height=.96,hat=None),c6=_c(1,face=12,height=1.01,hat=None,robe='#3462a6'),
 elder=_c(0,face=9,height=.95,hair='#d9d3c6',browc='#c9c2b4',stubble=.10,open=.88,robe='#28508f'),
 w1=_g(2,'#24457c',face=2),w2=_g(0,'#e6d8b8',face=5,height=.92),w3=_g(1,'#2f5f74',face=7,height=.94),
 off=('visitor_man',dict(M.LOOKS['sahib'][1],robe='#b49a66',trim='#8f774a',shirt='#d8c79c',pants='#b49a66',boot='#4a2c1a',beard=None,moustache='thin',stubble=.04,face=7,skin='#c9987a',hair='#5a3a22',browc='#6a482c',beardc='#6a482c',topi=1,height=1.03,open=1.06)))
M.SEED.update(tado=1,boni=2,c3=3,c4=4,c5=5,c6=6,elder=3,w1=1,w2=2,w3=3,off=5)
MEN=('tado','boni','c3','c4','c5','c6');ALL=('tado','w1','boni','c3','w2','c4','c5','w3','c6')
# =====================================================================  cane
def canem(name,rough=.38,lash=True,st=3.,rate=2.1):
    """split cane. attributes u (metres along), w (0..1 round), rv (order of appearing), pt (patch for renewal), tn (tone), ls (1 on a lashing). values: show, age (1 = all old), new (0..1 patches renewed)"""
    if name in B._M:return B._M[name]
    s=Sh(name);u,w,rv,pt,tn,ls=[s.attr(q) for q in('u','w','rv','pt','tn','ls')];sh=s.val('show',2.);ag=s.val('age',0.);nw=s.val('new',-.2);p=s.pos();tw=((w+u*rate)*st).fr();gr=((tw-.5).abs()).ss(.34,.5);fib=s.noise(s.vec(u*3.,(w*3.).fr()*9.+tn*20,tn*50),2.2,5,.65) if not LITE[0] else ((u*7.).sin()*.1+.5);nd=((u*2.6+tn*7).fr()).lt(.045);v=s.noise(p,1.9,4,.6) if not LITE[0] else tn*0.+.5
    c=s.ramp(fib*.55+tn*.30+v*.15,(.28,GOLD3[0]),(.48,GOLD3[1]),(.72,GOLD3[2]));c=s.mix(nd*.5,c,'#8a5a1e');g=s.ramp(fib*.6+v*.40,(.30,GREY3[0]),(.50,GREY3[1]),(.68,GREY3[2]));k=ag*(pt-nw).ss(.0,.05);c=s.mix(k,c,g)
    if lash:c=s.mix(ls*.72,c,s.mix(k,'#9a5218','#3c352a'))
    c=s.mix(gr*.55,c,'#3a200a');s.set(Base_Color=c,Roughness=k*.45+rough,Specular_IOR_Level=.42,Alpha=rv.lt(sh),Emission_Color=c,Emission_Strength=.05);s.bump(fib*.35-gr*.9-nd*.3,.55,.006);return s.done()
RA=[math.pi*math.copysign(.80*abs(t)+.20*abs(t)**3,t) for t in((i+.5)/30*2-1 for i in range(30))]
AW,BH=.74,1.05                                                    # half width and half height of the tube
sec=lambda a,g=0.:((AW+g)*np.sin(a),BH-(BH+g)*np.cos(a))
def _hoops():
    r=random.Random(12);w=[r.uniform(.9,7.) for _ in range(58)];k=212./sum(w);x=[-106.]
    for q in w:x.append(x[-1]+max(.9,min(7.,q*k)))
    m=(x[0]+x[-1])/2;return [q-m for q in x]
HX=_hoops()
def dehoop(x):return min(HX,key=lambda q:abs(q-x))
class Bridge:
    """one parametric bridge. parts: ropes (number), hoops, strips, hand, foot, struts. win=(x0,x1): fine detail there. fat: thicker lines for a far camera. keys: shape keys to make, of
    loose (10 keys l0..l9: the ropes of that tenth hang free), squeeze (sides lean in round sqx), swing (whole bridge sideways), wind (each rope for itself, wa/wb)
    grow: 'x' rv runs from -L to L, '-x' back, 'mid' from both ends, 'out' from x0 outwards"""
    def __init__(b,win=None,ropes=30,hoops=True,strips=True,hand=True,foot=True,struts=True,hy=.56,fat=1.,keys=(),grow='x',gx=0.,skip=(),seed=3,name='br',sqx=0.,sqw=9.,big=1.,ringd=.010,step=1.6):
        b.big=big;b.ringd=ringd
        b.fat=fat;b.win=win;b.R=np.random.default_rng(seed);b.grow=grow;b.gx=gx;b.o={};b.skip=skip;b.par=dict(sqx=sqx,sqw=sqw);b.name=name;b.seed=seed
        b.ro=b.R.permutation(30);b.dy=b.R.uniform(-1.9,1.9,30);b.dn=b.R.uniform(-1.5,.5,30)-sec(np.array(RA))[1]*.55;b.ph=b.R.uniform(0,TAU,30);b.step=step
        b.keys=keys;b.hy=hy
        if ropes:b._ropes(ropes)
        if hand:b._hand()
        if hoops:b._hoopsm()
        if strips:b._strips()
        if foot:b._foot()
        if struts:b._struts()
    def rvf(b,x):
        x=np.asarray(x,float)
        return {'x':(x+L)/(2*L),'-x':(L-x)/(2*L),'mid':1-np.abs(x)/L,'out':np.abs(x-b.gx)/(L+abs(b.gx))}[b.grow]
    def world(b,X,Y,N_):
        t=np.arctan(dzf(X));return np.stack([X-N_*np.sin(t),Y,zf(X)+N_*np.cos(t)],-1)
    def put(b,nm,X,Y,N_,F,mat,rope=None,**at):
        """section coordinates -> mesh with shape keys"""
        X,Y,N_=[np.asarray(q,float).ravel() for q in(X,Y,N_)];Y=Y*b.big;N_=N_*b.big;P0=b.world(X,Y,N_);at={k:np.broadcast_to(np.asarray(v,np.float32).ravel() if np.ndim(v) else np.float32(v),X.shape) for k,v in at.items()}
        for k in('u','w','rv','pt','tn','ls'):at.setdefault(k,np.zeros(X.shape,np.float32))
        o=fastmesh(b.name+nm,P0,F,mat,True,at);ks={};sp=1-(X/L)**2
        if 'loose' in b.keys and rope is not None:
            r=np.broadcast_to(rope,X.shape);dY=b.dy[r]*sp**.6;dN=b.dn[r]*sp**.7
            for k in range(10):
                c=-L+2*L*(k+.5)/10;h=2*L/10;wk=np.clip(1-np.abs(X-c)/h,0,1)
                if k in(0,9):wk=np.where((X<c) if k==0 else (X>c),1.,wk)
                wk=wk*wk*(3-2*wk);ks['l%d'%k]=b.world(X,Y+dY*wk,N_+dN*wk)
        if 'wind' in b.keys and rope is not None:
            r=np.broadcast_to(rope,X.shape);q=b.ph[r]+X*.03;ks['wa']=b.world(X,Y+sp*np.cos(q)*.55,N_+sp*.22*np.sin(q*1.7));ks['wb']=b.world(X,Y+sp*np.sin(q)*.55,N_+sp*.22*np.cos(q*1.7))
        if 'thin' in b.keys:ks['thin']=b.world(X,Y/b.big,N_/b.big)          # true size; 0 = the larger far version
        if 'swing' in b.keys:ks['swing']=b.world(X,Y+sp,N_+0)
        if 'sag' in b.keys:          # the near side (-y) loses its hoop: it bulges out and hangs
            e=np.exp(-((X-b.par['sqx'])/b.par['sqw'])**2);h_=np.clip(N_/(2*BH),0,1);q=e*np.sin(h_*math.pi)*S(-Y,0,.45);t_=e*h_**2;ks['sag']=b.world(X,Y-.30*q+.10*t_,N_-.46*q-.34*t_)
        if 'squeeze' in b.keys:
            e=np.exp(-((X-b.par['sqx'])/b.par['sqw'])**2);bay=b.R.uniform(-1,1,len(HX));ix=np.argmin(np.abs(X[:,None]-np.array(HX)[None]),1) if len(X)<2e5 else np.searchsorted(np.array(HX)[:-1]+np.diff(HX)/2,X);h_=np.clip(N_/(2*BH),0,1.1);j=np.sin(ix*2.4)*.5+.5
            sgn=np.sin(ix*1.7+.6);ks['squeeze']=b.world(X+e*h_**1.4*(.20+.55*j)*np.sign(sgn),Y*(1-e*(.60+.20*j)*np.sin(np.clip(h_,0,1)*math.pi)**.6)+e*h_*.26*sgn,N_-e*h_**2*(.16+.34*j))
        if ks:
            o.shape_key_add(name='Basis')
            for n_,q in ks.items():k=o.shape_key_add(name=n_);k.data.foreach_set('co',q.astype(np.float32).ravel());k.value=0
        b.o[nm]=o;return o
    def xs(b,x0,x1,st):n=max(2,int((x1-x0)/st)+1);return np.linspace(x0,x1,n)
    def spans(b):
        """[(x0,x1,step,sides,fine)] coarse outside the window, fine inside"""
        if not b.win:return [(-L,L,b.step,5,0)]
        a,c=max(-L,b.win[0]),min(L,b.win[1]);o=[(a,c,.045,10,1)]
        if a>-L:o.append((-L,a,b.step,5,0))
        if c<L:o.append((c,L,b.step,5,0))
        return o
    def _bay(b,X,A=None):
        i=np.searchsorted(np.array(HX),np.asarray(X));a=0 if A is None else np.floor((np.asarray(A)+math.pi)/TAU*3.999);return ((np.sin(i*12.9898+a*78.233+b.seed)*43758.5453)%1.)*.98+.01
    def _along(b,nm,ys,ns,r0,mat,lobes=0,rope=True,rv=None,knots=True,tw=1.6):
        """ropes that run the whole length: section positions ys, ns"""
        for j,(x0,x1,st,sd,fine) in enumerate(b.spans()):
            xs=b.xs(x0,x1,st);m=len(xs);VX=[];VY=[];VN=[];F=[];A={k:[] for k in('u','w','rv','pt','tn','ls')};RI=[];q0=0;sd_=sd if not lobes else (sd if not fine else 24);a=np.arange(sd_)*TAU/sd_
            for i,(y,n_) in enumerate(zip(ys,ns)):
                r=np.full(m,r0*b.fat);ls=np.zeros(m);rr=random.Random(i*7+b.seed)
                if knots and fine:
                    x=-L+rr.uniform(0,9)
                    while x<L:
                        e=np.abs(xs-x);r=r*(1+.65*np.exp(-(e/.085)**4)*(1+.16*np.sin(xs*210)));ls=np.maximum(ls,(e<.095)*1.);x+=rr.uniform(6,15)
                pr=np.ones((m,sd_))
                if lobes:pr=.76+.26*np.abs(np.cos(lobes/2*(a[None]-xs[:,None]*tw*TAU/lobes*2)))
                wob=.010*np.sin(xs*1.3+i)+.006*np.sin(xs*3.7+i*2);VX.append(np.repeat(xs,sd_));VY.append((y+wob[:,None]+np.cos(a)[None]*r[:,None]*pr).ravel());VN.append((n_+wob[:,None]*.6+np.sin(a)[None]*r[:,None]*pr).ravel());F.append(gridf(sd_,m,True)+q0);q0+=m*sd_;k=np.repeat
                A['u'].append(k(xs,sd_)+L);A['w'].append(np.tile(np.arange(sd_)/sd_,m));A['rv'].append(np.full(m*sd_,rv[i]));A['pt'].append(k(b._bay(xs,math.atan2(y,BH-n_)),sd_));A['tn'].append(np.full(m*sd_,rr.random()));A['ls'].append(k(ls,sd_));RI.append(np.full(m*sd_,i if rope else 0))
            c=np.concatenate;b.put(nm+str(j),c(VX),c(VY),c(VN),c(F),mat,rope=c(RI) if rope else None,**{q:c(v) for q,v in A.items()})
    def _ropes(b,n):
        y,z=sec(np.array(RA));o=np.array([b.ro[i]/30+.001 for i in range(30)]);ix=[i for i in range(30) if b.ro[i]<n];b.dy0=b.dy;b._along('rope',y[ix],z[ix],.0165,canem('c_rope'),rv=o[ix])
    def _hand(b):b._along('hand',[-b.hy,b.hy],[1.40,1.40],.048,canem('c_hand',.42),lobes=6,rope=False,rv=[.001,.001],knots=False)
    def _ring(b,x,a,r,rad,sd,fine,lash=True,lob=4):
        """one hoop: angles a, tube radius r, sits outside the ropes"""
        ph=np.arange(sd)*TAU/sd;m=len(a);rr=np.full(m,r);ls=np.zeros(m)
        if lash:
            for q in RA:e=np.abs(a-q)*.9;rr=rr*(1+.13*np.exp(-(e/.034)**4)*(1+.25*np.sin(a*330)));ls=np.maximum(ls,(e<.030)*1.)
        arc=a*.9;pr=.64+.40*np.abs(np.cos(lob/2*(ph[None]-arc[:,None]*9.)))**.8 if fine else np.ones((m,sd));R_=rr[:,None]*pr;g=rad+np.cos(ph)[None]*R_;A_=a[:,None]
        return (x+np.sin(ph)[None]*R_).ravel(),((AW+g)*np.sin(A_)).ravel(),(BH-(BH+g)*np.cos(A_)).ravel(),dict(u=np.repeat(arc,sd),w=np.tile(np.arange(sd)/sd,m)+.125,ls=np.repeat(ls,sd),ang=np.repeat(np.abs(a)/math.pi,sd))
    def _hoopsm(b):
        VX=[];VY=[];VN=[];F=[];A={k:[] for k in('u','w','rv','pt','tn','ls')};q0=0
        for i,x in enumerate(HX):
            if any(abs(x-q)<.02 for q in b.skip):continue
            fine=bool(b.win and b.win[0]-.5<x<b.win[1]+.5);m,sd=(320,20) if fine else (40,5);a=np.linspace(-math.pi,math.pi,m);r=.040*(b.fat**.7 if not fine else 1);X,Y,N_,at=b._ring(x,a,r,.030+r*.5,sd,fine);VX.append(X);VY.append(Y);VN.append(N_);F.append(gridf(sd,m,True)+q0);q0+=m*sd
            for k in('u','w','ls'):A[k].append(at[k])
            A['rv'].append(b.rvf(x)+.004+at['ang']*b.ringd);A['pt'].append(np.full(m*sd,float(b._bay(np.array([x-.01]),np.array([0.]))[0])));A['tn'].append(np.full(m*sd,(i*.37)%1))
        c=np.concatenate;b.put('hoop',c(VX),c(VY),c(VN),c(F),canem('c_hoop',.40,True,4.,-1.432),**{q:c(v) for q,v in A.items()})
    def hoop(b,x,am=math.pi,mat=None,name='hp'):
        """a single hoop as its own object, origin at its foot point, so it can be keyed; 'show' of its own material closes it, the two ends meet at angle am: 0 open .. 1.1 closed"""
        m,sd=(320,20);a=np.linspace(-math.pi,math.pi,m);X,Y,N_,at=b._ring(0.,a,.040,.050,sd,True);o=fastmesh(name,np.stack([X,Y,N_],-1),gridf(sd,m,True),mat or canem('c_'+name,.40,True,4.,-1.432),True,dict(u=at['u'],w=at['w'],ls=at['ls'],rv=np.repeat(1-np.abs((a-am+math.pi)%TAU-math.pi)/math.pi,sd),pt=np.full(m*sd,.5),tn=np.full(m*sd,(x*.37)%1)));o.location=(x,0,float(zf(x)));o.rotation_euler=(0,-math.atan(dzf(x)),0);return o
    def _strips(b):
        """thin flat strips woven over and under the ropes, from the footway up to the hand cables"""
        an=[q for q in RA if abs(q)<2.05];mid=[(a+c)/2 for a,c in zip(an,an[1:])];n=len(an)
        for j,(x0,x1,st,sd,fine) in enumerate(b.spans()):
            sp=.19 if fine else (.62 if b.fat<1.5 else 1.3);xs=np.arange(math.ceil(x0/sp)*sp,x1,sp);k=len(xs)
            if not k:continue
            if fine:A_=np.array(sorted(an+mid));of=np.array([(.021*(1 if (i//2)%2 else -1) if i%2==0 else 0.) for i in range(len(A_))])
            else:A_=np.array(an[::2]+[an[-1]]);of=np.zeros(len(A_))+.02
            m=len(A_);par=np.where(np.arange(k)%2==0,1.,-1.)[:,None];g=of[None]*par;wd=(.011 if fine else .012*b.fat**.8);th=.0035 if fine else .005*b.fat**.8;c4=np.array([(-1,-1),(1,-1),(1,1),(-1,1)],float);sl=np.array([((i*.618)%1-.5)*.16 for i in range(k)])
            X=xs[:,None,None]+c4[None,None,:,0]*wd+(A_[None,:,None]*sl[:,None,None]);gg=g[...,None]+c4[None,None,:,1]*th;a=A_[None,:,None];X=np.broadcast_to(X,(k,m,4));Y=np.broadcast_to((AW+gg)*np.sin(a),(k,m,4));N_=np.broadcast_to(BH-(BH+gg)*np.cos(a),(k,m,4));f=gridf(4,m,True);F=(f[None]+(np.arange(k)*m*4)[:,None,None]).reshape(-1,4);o=lambda q:np.broadcast_to(q,(k,m,4)).ravel()
            b.put('strip%d'%j,X,Y,N_,F,canem('c_strip',.42),u=o(a*.9+xs[:,None,None]),w=o(np.array([.0,.1,.1,.0])[None,None]),rv=o(b.rvf(xs)[:,None,None]+.012),pt=b._bay(X.ravel(),o(a)),tn=o(((xs*7.31)%1)[:,None,None]),ls=0.)
    def _foot(b,w=.29):
        """the woven path: seven flat canes lengthwise, thin slats across, over and under"""
        for j,(x0,x1,st,sd,fine) in enumerate(b.spans()):
            sp=.055 if fine else 1.4;xs=b.xs(x0,x1,sp);m=len(xs);VX=[];VY=[];VN=[];F=[];U=[];T_=[];PT=[];RV=[];q0=0;nl=7 if fine else 1;c4=np.array([(-1,-1),(1,-1),(1,1),(-1,1)],float)
            for i in range(nl):
                y=(i-(nl-1)/2)*(w/nl if fine else 0);hw=(w/nl*.43 if fine else w/2*b.fat**.6);z=.028+(.006*np.where((np.arange(m)+i)%2==0,1,-1) if fine else 0*xs);X=np.repeat(xs,4);VX.append(X);VY.append(np.tile(y+c4[:,0]*hw,m));VN.append((z[:,None]+c4[None,:,1]*.004).ravel());F.append(gridf(4,m,True)+q0);q0+=4*m;U.append(X+i);T_.append(np.full(4*m,(i*.37+.2)%1));PT.append(b._bay(X,np.zeros(len(X))));RV.append(b.rvf(X)+.016)
            if fine:
                for k,x in enumerate(xs[::1]):
                    yy=np.linspace(-w*.62,w*.62,nl*2+1);n_=len(yy);z=.028-.006*np.array([(1 if ((i//2)+k)%2==0 else -1) if i%2 else 0 for i in range(n_)]);X=(x+c4[None,:,0]*.014)*np.ones((n_,1));VX.append(X.ravel());VY.append(np.repeat(yy,4));VN.append((z[:,None]+c4[None,:,1]*.0035).ravel());F.append(gridf(4,n_,True)+q0);q0+=4*n_;U.append(np.repeat(yy,4)+x);T_.append(np.full(4*n_,(k*.618)%1));PT.append(b._bay(X.ravel(),np.zeros(X.size)));RV.append(b.rvf(X.ravel())+.016)
            c=np.concatenate;b.put('foot%d'%j,c(VX),c(VY),c(VN),c(F),canem('c_foot',.46),u=c(U),w=.05,rv=c(RV),pt=c(PT),tn=c(T_))
    def _struts(b):
        k=[dehoop(-L+2*L*(i+.5)/10)+.45 for i in range(10)];VX=[];VY=[];VN=[];F=[];q0=0;a=np.arange(8)*TAU/8;ys=np.linspace(-.52,.52,14)
        for x in k:r=.026*(1+.16*(np.arange(14)%4==0));VX.append((x+np.cos(a)[None]*r[:,None]).ravel());VY.append(np.repeat(ys,8));VN.append((1.93+np.sin(a)[None]*r[:,None]).ravel());F.append(gridf(8,14,True)+q0);q0+=112
        c=np.concatenate;X=c(VX);b.put('strut',X,c(VY),c(VN),c(F),canem('c_strut',.35,False),u=c(VY)*1.2+X,w=.05,rv=b.rvf(X)+.02,pt=b._bay(X,0*X),tn=.35)
    # ---- control
    def k(b,val,ks,mats=('rope','hand','hoop','strip','foot','strut')):
        for m in mats:
            if 'c_'+m in B._M:keyval(B._M['c_'+m],val,ks)
    def sk(b,name,ks):
        for o in b.o.values():
            if o.data.shape_keys and name in o.data.shape_keys.key_blocks:
                q=o.data.shape_keys.key_blocks[name]
                for f,v in ks:q.value=v;q.keyframe_insert('value',frame=int(f))
    def swing(b,n,a=.20,T=3.4,ph=0.):b.sk('swing',[(f,a*math.sin(TAU*(f/24/T)+ph)) for f in range(1,n+2,3)])
    def wind(b,n,a=1.,T=2.6):
        for f in range(1,n+2,3):t=TAU*f/24/T;b.sk('wa',[(f,a*math.cos(t))]);b.sk('wb',[(f,a*math.sin(t))])
def post(a,c,r,seed=0,n=10,knots=True):
    """a peeled log between two points, a little crooked"""
    a,c=V(a),V(c);r_=random.Random(seed);m=7;p=[a.lerp(c,i/(m-1))+V((r_.uniform(-1,1),r_.uniform(-1,1),0))*r*.35*(0<i<m-1) for i in range(m)];out=[]
    vs=[];fs=[];d=(c-a).normalized();u=d.orthogonal().normalized();w=d.cross(u)
    for i,q in enumerate(p):
        rr=r*(1.08-.16*i/(m-1))*(1+r_.uniform(-.05,.05))
        for j in range(n):t=TAU*j/n;vs.append(tuple(q+(u*math.cos(t)+w*math.sin(t))*rr*(1+.05*math.sin(t*3+seed))))
    for i in range(m-1):
        for j in range(n):k=(j+1)%n;fs.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    fs+=[tuple(reversed(range(n))),tuple(range((m-1)*n,m*n))];return vs,fs
def logm():return B.ground('cblog',('#4a3422','#7d5c3c','#a88660'),3.2,.7,.02,fine=6)
def barkm():
    if 'cbbark' in B._M:return B._M['cbbark']
    s=Sh('cbbark');p=s.pos();x,y,z=s.xyz(p);a=s.noise(s.vec(x*5,y*5,z*.9),1.6,7,.65);m=s.noise(p,1.3,5,.6);c=s.ramp(a,(.34,'#2e261e'),(.5,'#5c4c3a'),(.66,'#8d7a60'));c=s.mix((m+(a-.5)*.3).ss(.50,.60)*.8,c,s.ramp(a,(.35,'#2f5a2a'),(.65,'#7fa044')));s.set(Base_Color=c,Roughness=.9,Specular_IOR_Level=.3);s.bump(a,.9,.04);return s.done()
ANC=[(119.,-5.2,'t'),(121.5,1.6,'t'),(117.5,6.2,'r'),(116.2,-2.0,'r')]          # trees and rocks behind each frame
def ends(sides=(-1,1),ropes=30,fan=True,frame=True,fat=1.):
    """log frames and the ropes that run on to trees and rocks"""
    for sg in sides:
        if frame:
            k=K();lg=logm();z0=39.1
            for i,y in enumerate((-2.15,-1.62,-1.12,1.12,1.60,2.10,-1.36,1.38)):k.add(post((sg*(L+.15*(i%3)),y,z0-1.6),(sg*(L+.15*(i%3)),y*.97,z0+4.3+.25*math.sin(i*2.1)),.085+.022*(i%3),i),lg)
            for y in(-2.2,-1.5,1.5,2.2):k.add(post((sg*(L+2.5),y*1.15,z0-.5),(sg*(L+.1),y,z0+2.5),.075,int(y*7)+9),lg)
            for z,x in((.42,-.22),(2.75,-.20),(2.72,.42),(4.0,-.20)):k.add(post((sg*(L+x),-2.6,z0+z),(sg*(L+x),2.6,z0+z+.05),.085,int(z*9)),lg)
            cm=canem('c_lash')
            for y in(-2.15,-1.62,-1.12,1.12,1.60,2.10):
                for z in(.45,2.78,4.03):
                    for q in(-1,0,1):v,f=D.torus(.155,.020,16,5);M_=Matrix.Translation((sg*(L+.02),y,z0+z+q*.034))@Matrix.Rotation(.55*(1 if q else -1),4,'X')@Matrix.Rotation(math.radians(90),4,'Y');k.add(([tuple(M_@V(p)) for p in v],f),PL('lashm','#c48a34',.6,bump=.6,scale=60))
            k.build('frame')
        if fan:
            y,nn=sec(np.array(RA));P=[]
            for i in range(ropes):
                ax,ay,kd=ANC[i%4];h_=1.0+.11*(i//4)+(.2 if kd=='t' else -.25);a=(sg*(L-.02),y[i],ZE+nn[i]);c=(sg*(ax-.5),ay+.10*((i//4)%3-1),39.2+h_);m=[a,(sg*(L+2.2),a[1]*.8+c[1]*.2,a[2]*.75+c[2]*.25-.05),c];P.append(smooth(m,5))
            for i,p in enumerate(P):sweep('fan',p,.0165*fat,canem('c_fan'),6)
            for s2 in(-1,1):sweep('fan',smooth([(sg*(L-.02),s2*.645,ZE+1.4),(sg*(L+3),s2*1.5,ZE+1.35),(sg*118.6,s2*4.6-.3,ZE+1.9)],6),.048*fat,canem('c_fan'),8)
def turns(c,r,n=7,dz=.055,tr=.0165,mat=None,name='turn',grow=None,tilt=0.,sides=8,ry=None):
    """rope turns round a trunk or a rock at c: returns object with attribute u; keyval 'show' on material c_<name> lets it run round (rv = part of the length)"""
    m=int(n*40);t=np.linspace(0,1,m);a=t*n*TAU;q=1+.03*np.sin(a*3);P=np.stack([c[0]+np.cos(a)*r*q,c[1]+np.sin(a)*(ry or r)*q,c[2]+(t-.5)*n*dz+tilt*np.cos(a)],1);o=sweep(name,P,tr,mat or canem('c_'+name),sides);l=o['len'];at=o.data.attributes.new('rv','FLOAT','POINT');at.data.foreach_set('value',np.repeat(t,sides).astype(np.float32));return o
# =====================================================================  the valley
def cx(y):y=np.asarray(y,float);return 78*np.sin(y*.0034)*S(np.abs(y),110,560)
SINK=[None];PADS=[];RAMP=[None]
def zg(x,y):
    """height of the ground in metres above the winter river"""
    x=np.asarray(x,float);y=np.asarray(y,float);u=x-cx(y);ay=np.abs(y);q=S(ay,18,90);d=np.abs(u)+7*fb(x*.018,y*.018,o=4,s=3)*q
    z=np.interp(d,[0,38,46,50,64,72,84,95,104,108,112,150,260,430,900],[-5,-3.2,-.9,.25,2.1,6.5,14,21,31.5,39.0,39.2,62,170,330,640]);far=S(d,120,420)
    z=z+S(d,60,120)*(S(ay,16,60)*.6+far)*(30*fb(x*.0075,y*.0075,o=5,s=11)+9*fb(x*.03,y*.03,o=4,s=5))*.8+.9*fb(x*.12,y*.12,o=4,s=7)*S(d,66,80)*S(np.maximum(ay,np.abs(u)-90),12,26)+.10*fb(x*.5,y*.5,o=4,s=9)*S(d,49,54)
    p=S(ay,24,13)*S(np.abs(u),105,108.4)*(1-S(np.abs(u),126,142));z=z*(1-p)+(39.15+.06*fb(x*.4,y*.4,o=3,s=4))*p
    for a,b_,r,h_ in PADS:k=1-S(np.hypot(x-a,y-b_),r,r*1.7);z=z*(1-k)+(h_+.05*fb(x*.5,y*.5,o=3,s=8))*k
    if RAMP[0]:xa,xb,za,sl,yc,hw=RAMP[0];k=(1-S(np.abs(y-yc),hw,hw*4.5))*S(x,xb-9,xb)*(1-S(x,xa,xa+9));z=z*(1-k)+(za+sl*(xa-x)+.07*fb(x*.5,y*.5,o=3,s=8))*k          # a path that climbs towards -x
    if SINK[0]:a,b_,c0=SINK[0];z=np.minimum(z,c0-5+np.maximum(0,np.hypot(x-a,y-b_)-14)*.45)
    return z
def h(x,y):return float(zg(x,y))
def landm():
    if 'cbland' in B._M:return B._M['cbland']
    s=Sh('cbland');p=s.pos();x,y,z=s.xyz(p);n=s.noise(p,.014,8,.62);f=s.noise(p,.22,8,.66);g=s.noise(p,2.6,6,.64);e=s.noise(p,16,4,.65);nz=s.xyz(s.g.outputs['Normal'])[2]
    gr=s.ramp(n*.30+f*.35+g*.35,(.36,'#0c3b33'),(.50,'#1f6348'),(.66,'#5f9a4c'));v=s.node('ShaderNodeTexVoronoi',feature='F1');s.nt.links.new(p,v.inputs['Vector']);v.inputs['Scale'].default_value=.11;cr=N(s.nt,v.outputs['Distance']);gr=s.mix(cr.ss(.45,.85)*.65,gr,'#062420')
    fl=s.ramp(g*.5+e*.5,(.36,'#22301e'),(.50,'#3c5a2c'),(.64,'#63943f'));cd=s.node('ShaderNodeCameraData');dist=N(s.nt,cd.outputs['View Distance']);gr=s.mix(dist.ss(70.,30.),gr,fl)
    st=s.noise(s.vec(x*.12,y*.12,z*.9),1.,7,.62);rk=s.ramp(st*.5+g*.5,(.34,'#2b3438'),(.5,'#5b6a6c'),(.66,'#93a09a'));c=s.mix((nz+(f-.5)*.35).ss(.60,.48),gr,rk)
    vs=s.node('ShaderNodeTexVoronoi',feature='F1');s.nt.links.new(p,vs.inputs['Vector']);vs.inputs['Scale'].default_value=5.5;sd=N(s.nt,vs.outputs['Distance']);sc=s.node('ShaderNodeSeparateColor');s.nt.links.new(vs.outputs['Color'],sc.inputs[0]);tn=N(s.nt,sc.outputs[0]);sh=s.ramp(tn*.7+e*.3,(.2,'#7f8a8c'),(.5,'#b4bab2'),(.85,'#e4e2d4'));sh=s.mix(sd.ss(.45,.75)*.7,sh,'#4c5252');bk=(z+(f-.5)*2.).ss(3.4,2.2);c=s.mix(bk,c,sh);c=s.mix((z+(g-.5)*.3).ss(.45,.12)*.6,c,'#26383a');s.set(Base_Color=c,Roughness=.82,Specular_IOR_Level=.3);s.bump(f*.3+g*.5+e*.3-sd*.35*1.,.9,.10);return s.done()
ROCKS=[];CALM=[0.];RAPID=[0.]         # RAPID: extra white water, 0 to 1
def riverm(speed=7.):
    """jade water: foam streaks and folds run down the river (attribute s = metres along, v = across -1..1, fo = broken water), ripples near the lens"""
    if 'cbriver' in B._M:return B._M['cbriver']
    s=Sh('cbriver');y=s.attr('s');v=s.attr('v');fo=s.attr('fo');t=s.val('t',0.);p=s.pos();x,_,z=s.xyz(p);a=y+t
    big=s.noise(s.vec(v*3.2,a*.020,t*.010),1.7,6,.60,.8);st=s.noise(s.vec(x*.34,a*.085,t*.05),1.6,8,.66,1.2);fi=s.noise(s.vec(x*1.5,a*.55,t*.16),1.5,6,.66,.8);mi=s.noise(s.vec(x*6.,a*3.2,t*.5),1.4,4,.6)
    dp=v.abs();c=s.ramp(big*.60+st*.40,(.34,'#04453f'),(.50,'#0b7564'),(.66,'#35a98a'));c=s.mix(dp.ss(.70,1.)*.55,c,'#62b79b');q_=1-.6*CALM[0];w=(st*(.56+.44*(1-q_))+fi*.38*q_+mi*.06*q_+fo*.26).ss(.60,.74);w2=(big*.4+st*.3+fi*.3+fo*.16).ss(.57,.70)*.35;k=(w+w2).min(1.)*(1-.70*CALM[0]);c=s.mix(k,c,'#eefaf3');s.set(Base_Color=c,Roughness=k*.4+.24,Specular_IOR_Level=.5,Emission_Color=c,Emission_Strength=.06);s.bump(st*1.1+fi*.55*q_+mi*.10*q_+k*.35,.85,.32);return s.done()
def river(n,speed=7.,y0=-760,y1=1900,near=None,amp=1.):
    """near=(y0,y1): finer, heaving mesh there"""
    m=riverm();lv=[(y0,y1,6.,24)]
    if near:lv=[(near[0],near[1],.55,150)]+lv
    for i,(a,b_,st,nv) in enumerate(lv):
        ys=np.arange(a,b_+st,st);V_,Y=np.meshgrid(np.linspace(-1,1,nv+1),ys);X=V_*56+cx(Y);rp=.16+.40*S(fb(Y*.021+X*.004,X*.012,o=3,s=5),-.25,.75)+.25*np.exp(-((np.abs(V_)-.90)/.07)**2);fo=rp*.9+RAPID[0]*(.35+.9*S(fb(X*.06,Y*.03,o=4,s=12),-.2,.5))
        for rx,ry,rr in ROCKS:
            q=np.hypot(X-rx,(Y-ry));fo=np.maximum(fo,.80*np.exp(-((q-rr*1.05)/(rr*.45))**2));w=(ry-Y);fo=np.maximum(fo,.95*np.exp(-((X-rx)/(rr*(.7+.05*np.clip(w,0,99))))**2)*(w>0)*np.exp(-np.clip(w,0,99)/(rr*5)))
        k=.34*amp;Z=k*(.55*np.sin(Y*.55+2*np.sin(X*.13))*np.sin(X*.31+1)+.6*fb(X*.16,Y*.10,o=4,s=2)+.5*fo*fb(X*.5,Y*.4,o=3,s=6))*(.4+.9*rp)*(1-S(np.abs(V_),.86,1.))
        if i and near:Z=np.where((Y>near[0]+st)&(Y<near[1]-st),-2.5,Z)
        o=fastmesh('river%d'%i,np.stack([X,Y,Z],-1).reshape(-1,3),gridf(nv+1,len(ys)),m,True,dict(s=Y.ravel(),v=V_.ravel(),fo=fo.ravel()))
        if near and not i:
            o.shape_key_add(name='Basis')
            for nm,ph in(('a',0.),('b',math.pi/2)):
                q=k*(.62*np.sin(Y*.72+X*.10+ph)*np.sin(X*.22+.5)+.34*np.sin(Y*1.45-X*.30+ph*2)+.16*np.sin(Y*2.6+X*.7+ph*3))*(.5+.8*rp)*(1-S(np.abs(V_),.86,1.));kk=o.shape_key_add(name=nm);kk.data.foreach_set('co',np.stack([X,Y,Z+q],-1).astype(np.float32).ravel())
            for f in range(1,n+2,2):t=f/24*3.1;o.data.shape_keys.key_blocks['a'].value=.5+.5*math.cos(t);o.data.shape_keys.key_blocks['b'].value=.5+.5*math.sin(t);[o.data.shape_keys.key_blocks[q].keyframe_insert('value',frame=f) for q in 'ab']
    keyval(m,'t',[(1,0),(n+1,speed*n/24)])
def grid(a,b_,c,d,st):nx,ny=int(round((b_-a)/st))+1,int(round((d-c)/st))+1;return np.meshgrid(np.linspace(a,b_,nx),np.linspace(c,d,ny)),nx,ny
def land(near=None,fine=.25,wide=1.):
    m=landm();lv=[(-176,176,-150,290,2.2),(-900,900,-800,2000,11.),(-3800*wide,3800*wide,-3600,5600,70.)]
    if near:lv=[(*near,fine)]+lv
    for i,(a,b_,c,d,st) in enumerate(lv):
        (X,Y),nx,ny=grid(a,b_,c,d,st);Z=zg(X,Y)
        if st>20:Z=Z+S(np.abs(X-cx(Y)),600,2600)*700*(.3+.7*np.maximum(0,fb(X*.0012,Y*.0012,o=5,s=2)+.5))
        if i:q=lv[i-1];g=st*1.05;I=(X>q[0]+g)&(X<q[1]-g)&(Y>q[2]+g)&(Y<q[3]-g);Z=np.where(I,Z-(1.5 if st<4 else 14. if st<20 else 70.),Z)
        fastmesh('land%d'%i,np.stack([X,Y,Z],-1).reshape(-1,3),gridf(nx,ny),m)
# =====================================================================  the forest
def leafm(name='cbleaf',cols=('#0b3f33','#1f7350','#86b84e'),rough=.42):
    if name in B._M:return B._M[name]
    s=Sh(name);t=s.attr('tn');hh=s.attr('hh');c=s.ramp(t*.75+hh*.25,(.05,cols[0]),(.5,cols[1]),(1.,cols[2]));s.set(Base_Color=c,Roughness=rough,Specular_IOR_Level=.35,Emission_Color=c,Emission_Strength=.05);return s.done()
def leafcards(P,N_,size,wd=.42,rg=None,fold=.25):
    """many leaves: points P, directions N_ (the way the tip looks)"""
    rg=rg or np.random.default_rng(1);n=len(P);N_=N_/(np.linalg.norm(N_,axis=1)[:,None]+1e-9);s=size*rg.uniform(.7,1.3,n)[:,None];side=np.cross(N_,rg.normal(0,.5,(n,3))+np.array([0,0,1.]));side/=np.linalg.norm(side,axis=1)[:,None]+1e-9;up=np.cross(side,N_);a=P;t=P+N_*s-np.array([0,0,1.])*s*.18;m=P+N_*s*.45+up*s*fold*.3;l=m+side*s*wd*.5-up*s*fold*.25;r=m-side*s*wd*.5-up*s*fold*.25
    v=np.stack([a,l,t,r,m],1).reshape(-1,3);f=(np.array([(0,4,1),(1,4,2),(2,4,3),(3,4,0)])[None]+(np.arange(n)*5)[:,None,None]).reshape(-1,3);return v,f
def tree(k=0,H_=12.,leaves=2600,seed=3,size=.46,r0=.16,mat=None,hide=True):
    """a wet-forest tree: crooked trunk, limbs, layered crown"""
    rg=np.random.default_rng(seed+k*17);r=random.Random(seed+k);tp=[];TR=[(0,0,-.6)]
    for i in range(1,6):TR.append((TR[-1][0]+r.uniform(-.35,.35)*H_/12,TR[-1][1]+r.uniform(-.35,.35)*H_/12,H_*.78*i/5))
    o=[sweep('tr',smooth(TR,5),[r0*(1.25-.95*i/25)*(1+.7*math.exp(-i/1.6)) for i in range(26)],barkm(),9)];C=[]
    for i in range(9):
        a=i*2.4+r.uniform(-.3,.3);z=H_*(.42+.055*i);b_=V(TR[min(5,int(z/(H_*.78)*5))]);R_=H_*(.34-.018*i)*r.uniform(.8,1.15);e=V((b_.x+math.cos(a)*R_,b_.y+math.sin(a)*R_,z+H_*.10));s_=V((b_.x,b_.y,z-.3));o.append(sweep('lb',smooth([s_,s_.lerp(e,.5)+V((0,0,-.02*H_)),e],4),[r0*.42*(1-.085*j) for j in range(9)],barkm(),5));C+=[(e,H_*.125),(s_.lerp(e,.62)+V((0,0,.3)),H_*.10)]
    C.append((V(TR[-1])+V((0,0,H_*.08)),H_*.15));P=[];Dn=[];hh=[]
    for c,R_ in C:
        m=leaves//len(C);q=rg.normal(0,1,(m,3));q/=np.linalg.norm(q,axis=1)[:,None];q[:,2]=np.abs(q[:,2])*.75-.12;rad=R_*rg.uniform(.55,1.15,m)[:,None];P.append(np.array(c)+q*rad*np.array([1.25,1.25,.72]));Dn.append(q*np.array([1,1,.35])+rg.normal(0,.35,(m,3)));hh.append(np.clip(q[:,2]*.9+.25,0,1))
    P=np.concatenate(P);v,f=leafcards(P,np.concatenate(Dn),size*H_/12,rg=rg);tn=rg.uniform(0,1,len(P))*.7+.3*np.concatenate(hh);l=fastmesh('lf',v,f,mat or leafm(['cbleaf','cbleaf2','cbleaf3'][k%3],[('#0b3f33','#1f7350','#86b84e'),('#0a3a3c','#1b6a5a','#5fa868'),('#123f26','#3a7c38','#a8c050')][k%3]),True,dict(tn=np.repeat(tn,5),hh=np.repeat(np.concatenate(hh),5)));return joined('tree%d_%d'%(k,seed),o+[l],hide)
def joined(name,obs,hide=True):
    """many objects -> one"""
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    bpy.context.view_layer.objects.active=obs[-1];bpy.ops.object.join();o=bpy.context.view_layer.objects.active;o.name=name;return B._hide(o) if hide else o
def frond(c,d,Ln,droop,n,lw,rg,leaflet=True,w0=.10):
    """one arching feather leaf: returns leaf points and directions, and the midrib"""
    d=np.array(d,float);d/=np.linalg.norm(d);t=np.linspace(.04,1,n);h_=np.array([d[0],d[1],0]);P=np.array(c)+d*(t*Ln)[:,None]+np.array([0,0,-1.])*(droop*Ln*t**2.2)[:,None];T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];sd=np.cross(T,[0,0,1.]);sd/=np.linalg.norm(sd,axis=1)[:,None]+1e-6;ln=lw*np.sin(np.clip(t*.92+.10,0,1)*math.pi)**.7;PP=np.concatenate([P,P]);DD=np.concatenate([sd*.9+T*.55-np.array([0,0,.25]),-sd*.9+T*.55-np.array([0,0,.25])]);return P,PP,DD,np.concatenate([ln,ln])
def feather(name,fr,mat,wd=.16,hide=True,rib=.012,seed=2):
    """plant made of fronds fr=[(centre,direction,length,droop,pairs,leaflet length)]"""
    rg=np.random.default_rng(seed);o=[];A=[];Bq=[];Cq=[];T_=[]
    for c,d,Ln,dr,n,lw in fr:P,a,b_,l=frond(c,d,Ln,dr,n,lw,rg);o.append(sweep('rb',P[::max(1,n//9)],rib*Ln*np.linspace(1,.3,len(P[::max(1,n//9)])),mat,4));A.append(a);Bq.append(b_);Cq.append(l);T_.append(np.full(len(a),rg.uniform(.15,.95)))
    for q in o:
        for nm,val in(('tn',.55),('hh',.4)):a=q.data.attributes.new(nm,'FLOAT','POINT');a.data.foreach_set('value',np.full(len(q.data.vertices),val,np.float32))
    P,Dn,l,t=[np.concatenate(q) for q in(A,Bq,Cq,T_)];s=l[:,None];v,f=leafcards(P,Dn,1.,wd,rg);v=v.reshape(-1,5,3);v=(v-P[:,None])*s[:,None]+P[:,None];o.append(fastmesh('lf',v.reshape(-1,3),f,mat,True,dict(tn=np.repeat(np.clip(t+rg.uniform(-.1,.1,len(t)),0,1),5),hh=np.full(len(P)*5,.5))));return joined(name,o,hide)
def fern(k=0,s=1.,seed=4):
    r=random.Random(seed+k);return feather('fern%d'%k,[((0,0,.03),(math.cos(a),math.sin(a),r.uniform(.8,1.7)),s*r.uniform(.7,1.05),r.uniform(.45,.75),24,.17*s) for a in(i*TAU/11+r.uniform(-.2,.2) for i in range(11))],leafm('cbfern',('#14532e','#3f8f3a','#a5cf58'),.5),.34,seed=seed+k)
def treefern(k=0,seed=6):
    r=random.Random(seed+k);H_=r.uniform(2.2,3.6);o=feather('tf%d'%k,[((0,0,H_),(math.cos(a),math.sin(a),r.uniform(.5,1.1)),r.uniform(1.7,2.2),r.uniform(.5,.75),40,.36) for a in(i*TAU/15+r.uniform(-.15,.15) for i in range(15))],leafm('cbfern',('#14532e','#3f8f3a','#a5cf58'),.5),.26,False,seed=seed+k);t=sweep('tft',[(0,0,-.3),(.05,.03,H_*.5),(0,0,H_)],[.13,.10,.09],barkm(),8);return joined('treefern%d'%k,[t,o])
def banana(k=0,seed=5):
    """wild banana: broad arching leaves"""
    rg=np.random.default_rng(seed+k);o=[sweep('bst',[(0,0,-.2),(.02,0,.9),(0,.03,1.9)],[.15,.12,.07],PL('bstem','#7f9a4a',.6,bump=.4,scale=12),9)];m=leafm('cbban',('#1c6a3c','#55a83e','#c4dc62'),.36)
    for i in range(9):
        a=i*2.4+rg.uniform(-.2,.2);Ln=rg.uniform(1.7,2.5);e=rg.uniform(.7,1.6);d=np.array([math.cos(a),math.sin(a),e]);d/=np.linalg.norm(d);t=np.linspace(0,1,16);P=np.array([0,0,1.75])+d*(t*Ln)[:,None]-np.array([0,0,1.])*(.62*Ln*t**2.1)[:,None];T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];sd=np.cross(T,[0,0,1.]);sd/=np.linalg.norm(sd,axis=1)[:,None];up=np.cross(sd,T);w=.30*np.sin(np.clip(t*.94+.03,0,1)*math.pi)**.55*(t>.12);c=np.linspace(-1,1,7);v=P[:,None]+sd[:,None]*(c[None,:,None]*w[:,None,None])+up[:,None]*((np.abs(c)[None]*.34*w[:,None]-.02*np.sin(t*40)[:,None]*np.abs(c)[None]))[...,None];o.append(fastmesh('bl',v.reshape(-1,3),gridf(7,16),m,True,dict(tn=np.tile(.35+.3*(1-np.abs(c)),16)+rg.uniform(-.1,.25),hh=np.full(112,.5))))
    return joined('banana%d'%k,o)
def shrub(k=0,s=1.,seed=7):
    rg=np.random.default_rng(seed+k);m=420;q=rg.normal(0,1,(m,3));q/=np.linalg.norm(q,axis=1)[:,None];q[:,2]=np.abs(q[:,2]);P=q*rg.uniform(.35,.8,m)[:,None]*np.array([1,1,.85])*s;v,f=leafcards(P,q+np.array([0,0,.3]),.19*s,.46,rg);return B._hide(fastmesh('shrub%d'%k,v,f,leafm(['cbleaf','cbleaf3'][k%2],[('#0b3f33','#1f7350','#86b84e'),('#123f26','#3a7c38','#a8c050')][k%2]),True,dict(tn=np.repeat(rg.uniform(.1,1,m),5),hh=np.repeat(q[:,2],5))))
def bamboo(k=0,seed=8):
    """live bamboo clump, 9 to 12 m"""
    rg=np.random.default_rng(seed+k);o=[];P=[];Dn=[];cm=PL('culm','#8fae48',.4,bump=.2,scale=8)
    for i in range(13):
        a=rg.uniform(0,TAU);q=rg.uniform(.1,.75);H_=rg.uniform(8,12);ln=rg.uniform(1.,3.6);p=np.array([(math.cos(a)*(q+ln*t**2.4),math.sin(a)*(q+ln*t**2.4),H_*(t-.14*t**4)) for t in np.linspace(0,1,24)]);o.append(sweep('cu',p,[.050*(1-.8*j/23)*(1+.22*(j%2)) for j in range(24)],cm,6));j=rg.integers(8,24,120);P.append(p[j]+rg.normal(0,.35,(120,3)));Dn.append(rg.normal(0,1,(120,3))*np.array([1,1,.3])-np.array([0,0,.5]))
    P=np.concatenate(P);v,f=leafcards(P,np.concatenate(Dn),.42,.17,rg);o.append(fastmesh('bl',v,f,leafm('cbbam',('#2f6a34','#74a844','#c9da70')),True,dict(tn=np.repeat(rg.uniform(0,1,len(P)),5),hh=np.full(len(P)*5,.5))));return joined('bamboo%d'%k,o)
def anchortree(x,y,z,seed=1,H_=19.,r0=.52,name='anc'):
    """a great living tree with root flares; the trunk is clean to 5 m so that ropes show"""
    rg=np.random.default_rng(seed);nz,na=46,40;t=np.linspace(0,1,nz);a=np.arange(na)*TAU/na;zz=-1.+t*H_*.72;r=r0*(1.12-.55*t);fl=np.exp(-np.maximum(zz+.1,0)/.75);R_=r[:,None]*(1+fl[:,None]*(.55+.75*np.maximum(0,np.cos(a*5+seed))**2)[None]+.05*np.sin(a*7+zz[:,None]*1.3)[:]);X=R_*np.cos(a)[None]+(.35*np.sin(zz*.22+seed)*S(zz,3,9))[:,None];Y=R_*np.sin(a)[None];o=fastmesh(name,np.stack([X,Y,np.broadcast_to(zz[:,None],X.shape)],-1).reshape(-1,3),gridf(na,nz,True),barkm());c=tree(7+seed,H_*.95,3600,seed+40,.52,r0*.5,hide=False);c.location=(x,y,z+.5);o.location=(x,y,z);return o
def farproto(seed=1,lumps=4,n=7,m=5):
    """a light crown, 1 m high: four lumpy balls"""
    rg=np.random.default_rng(seed);v=[];f=[];hh=[]
    for i in range(lumps):
        a=i*2.2+rg.uniform(0,1);q=(.0 if i==0 else .24);c=np.array([math.cos(a)*q,math.sin(a)*q,(.68 if i==0 else rg.uniform(.42,.60))]);r=.34 if i==0 else rg.uniform(.22,.28);p,g=B.ball(0,0,0,1,n=n,m=m);p=np.array(p);d=1+.28*fb(p[:,0]*2.2+i*5,p[:,1]*2.2+seed,p[:,2]*2.2,o=3);p=c+p*r*d[:,None]*np.array([1.,1.,.86]);f+=[tuple(j+len(v) for j in t) for t in g];v+=p.tolist();hh+=np.clip((p[:,2]-.25)/.75,0,1).tolist()
    return np.array(v,np.float32),np.array(f),np.array(hh,np.float32)
def farm():
    if 'cbfar' in B._M:return B._M['cbfar']
    s=Sh('cbfar');t=s.attr('tn');u=s.attr('hh');p=s.pos();g=s.noise(p,.9,5,.68);e=s.noise(p,3.6,3,.7);c=s.ramp(t*.62+(g-.5)*.9+.19,(.05,'#0a3b38'),(.45,'#17624e'),(.80,'#3f8f4c'),(1.,'#93b24e'));c=s.mix((1.-u).ss(.35,1.)*.75,c,'#04211f');s.set(Base_Color=c,Roughness=.8,Specular_IOR_Level=.2);s.bump(g*.6+e*.6,1.,.5);return s.done()
def farforest(n=9000,box=(-430,430,-420,1500),seed=4,clear=(),size=(8,17),excl=None,dmin=66.,up=1.3):
    """one mesh of thousands of crowns on the slopes"""
    rg=np.random.default_rng(seed);k=n*3;x=rg.uniform(box[0],box[1],k);y=box[2]+(box[3]-box[2])*rg.uniform(0,1,k)**up;d=np.abs(x-cx(y));z=zg(x,y);ok=(d>dmin)&~((np.abs(y)<19)&(d<132))&~((np.abs(y)<9)&(d<150))
    for a,b_,r in clear:ok&=np.hypot(x-a,y-b_)>r
    if excl:ok&=~((x>excl[0])&(x<excl[1])&(y>excl[2])&(y<excl[3]))
    if SINK[0]:ok&=np.hypot(x-SINK[0][0],y-SINK[0][1])>46
    x,y,z=x[ok][:n],y[ok][:n],z[ok][:n];m=len(x);pr=[farproto(i+1) for i in range(5)];s=rg.uniform(*size,m)*np.interp(np.abs(x-cx(y)),[66,110],[.62,1.]);ix=rg.integers(0,5,m);tn=rg.uniform(0,1,m)
    for i,(v,f,hh) in enumerate(pr):
        q=ix==i;a=rg.uniform(0,TAU,q.sum());c,w=np.cos(a),np.sin(a);sx=s[q]*rg.uniform(.85,1.25,q.sum());P=np.stack([x[q][:,None]+(v[:,0]*c[:,None]-v[:,1]*w[:,None])*sx[:,None],y[q][:,None]+(v[:,0]*w[:,None]+v[:,1]*c[:,None])*sx[:,None],z[q][:,None]-.10*s[q][:,None]+v[:,2]*s[q][:,None]],-1);fastmesh('far%d'%i,P.reshape(-1,3),(f[None]+(np.arange(q.sum())*len(v))[:,None,None]).reshape(-1,f.shape[1]),farm(),True,dict(tn=np.repeat(tn[q],len(v)),hh=np.tile(hh,q.sum())))
def scatter(pr,pts,name='g',a=.8,b_=1.25,seed=1):return B.scatter(pr,pts,name,a,b_,seed)
def green(box,ntree=10,nshrub=60,nfern=50,nban=6,nbam=3,ntf=4,clear=(),seed=1,line=(),dmin=67.,tr=(9,14)):
    """detailed plants in box=(x0,x1,y0,y1). clear=[(x,y,r)], line=[(a,b,r)]: nothing near the line from a to b (camera paths)"""
    r=random.Random(seed)
    def free(x,y,g):
        if abs(x-float(cx(y)))<dmin:return False
        if any(math.hypot(x-a,y-b_)<c+g for a,b_,c in clear):return False
        for a,c,w in line:
            d=(V(c[:2])-V(a[:2]));t=max(0,min(1,(V((x,y))-V(a[:2])).dot(d)/d.length_squared)) if d.length else 0;q=V(a[:2])+d*t
            if math.hypot(x-q.x,y-q.y)<w+g:return False
        return True
    def pts(k,g):
        o=[];t=0
        while len(o)<k and t<k*30:
            t+=1;x,y=r.uniform(box[0],box[1]),r.uniform(box[2],box[3])
            if free(x,y,g):o.append((x,y,h(x,y)-.06))
        return o
    if ntree:scatter([tree(i,r.uniform(*tr),2300) for i in range(4)],pts(ntree,2.),'tree',.8,1.3,seed)
    if nbam:scatter([bamboo(i) for i in range(2)],pts(nbam,2.),'bam',.8,1.15,seed+1)
    if ntf:scatter([treefern(i) for i in range(2)],pts(ntf,1.4),'tfern',.8,1.2,seed+2)
    if nban:scatter([banana(i) for i in range(3)],pts(nban,1.2),'ban',.75,1.2,seed+3)
    if nshrub:scatter([shrub(i) for i in range(4)],pts(nshrub,.7),'shr',.7,1.7,seed+4)
    if nfern:scatter([fern(i) for i in range(4)],pts(nfern,.5),'fern',.6,1.25,seed+5)
def bouldm():
    if 'cbrock' in B._M:return B._M['cbrock']
    s=Sh('cbrock');p=s.pos();x,y,z=s.xyz(p);n=s.noise(p,.9,7,.62);g=s.noise(p,7,5,.65);nz=s.xyz(s.g.outputs['Normal'])[2];c=s.ramp(n*.6+g*.4,(.34,'#434f55'),(.5,'#7d8c8e'),(.66,'#c0c8bf'));c=s.mix((z+(n-.5)*.5).ss(.55,.18)*.65,c,'#1d2b30');c=s.mix(nz.ss(.55,.9)*n.ss(.50,.60)*z.ss(1.,2.5)*.8,c,'#4f7d3a');s.set(Base_Color=c,Roughness=.62,Specular_IOR_Level=.4);s.bump(n*.5+g*.6,.7,.08);return s.done()
def boulders(n=60,box=(-62,62,-60,160),seed=5,clear=(),size=(.3,1.5),inriver=True):
    pr=B.stones(6,seed,bouldm(),1.);r=random.Random(seed);P=[];t=0
    while len(P)<n and t<n*40:
        t+=1;y=r.uniform(box[2],box[3]);sg=r.choice((-1,1));x=float(cx(y))+sg*r.uniform(45.5,66);s=size[0]+(size[1]-size[0])*r.random()**2.6
        if box[0]<x<box[1] and all(math.hypot(x-a,y-b_)>c+s for a,b_,c in clear):P.append((x,y,h(x,y)+s*.18,s))
    for a,b_,q in ROCKS if inriver else ():P.append((a,b_,-.12*q,q*1.05))
    c=B.col('bould')
    for x,y,z,s in P:o=bpy.data.objects.new('b',r.choice(pr).data);o.location=(x,y,z);o.scale=(s,s*r.uniform(.8,1.1),s*r.uniform(.8,1.1));o.rotation_euler=(r.uniform(-.2,.2),r.uniform(-.2,.2),r.uniform(0,6.3));c.objects.link(o)
def pebbles(box,n=500,seed=3,clear=(),s=(.05,.22)):
    r=random.Random(seed);pr=B.stones(5,seed+1,bouldm(),.5);scatter(pr,[(x,y,h(x,y)) for x,y in((r.uniform(box[0],box[1]),r.uniform(box[2],box[3])) for _ in range(n)) if h(x,y)>.05 and all(math.hypot(x-a,y-b_)>c for a,b_,c in clear)],'peb',s[0],s[1],seed)
def setrocks(L_):ROCKS.clear();ROCKS.extend(L_)
DENS=[1.]          # share of far trees: stills use fewer
LITE=[0]           # 1 = stills without the finest noise (the software renderer here is slow)
RIVROCK=[(-36,34,2.6),(31,52,3.2),(38,-14,2.4),(-41,-30,2.9),(12,96,3.4),(-22,120,3.0),(26,140,4.),(-8,-70,3.2),(34,-60,3.),(-33,78,2.2)]
# =====================================================================  sky, light, mist
def _sky(fill,cl,amb,air,cloud,sc,dens,cc,rot):
    D.AIR.update(**air);q=D._world(fill);z=q.z;c=q.ramp(z,*cl);d=z.max(.03)+.16;u,v=q.x/d,q.y/d;dr=q.val('drift',rot);n=q.noise(q.vec(u*.8+dr,v*.5+dr*.3,2.7),sc,9,.6,.3);m=n.ss(*dens)*cloud*z.ss(.03,.16);c=q.mix(m,c,q.mix(n.ss(.60,.80),cc[0],cc[1]));D._wset(q,c,amb)
def clear(elev=50,az=212,strength=5.0,fill=.72,rot=.3,D_=1500,cloud=.85):
    """washed morning: really blue sky, white cloud, blue-green air in the gorge"""
    _sky(fill,((0.,'#c4e6ea'),(.10,'#8fcde6'),(.34,'#3c97da'),(.80,'#1560b0')),(.62,.76,.80,1),dict(D=D_,col='#8fc6cf',e=.86),cloud,1.25,(.52,.66),('#ffffff','#cfe2ea'),rot);return D.sun(elev,az,strength,(1,.94,.80))
def evening(elev=17,az=236,strength=4.6,fill=.70,rot=.1,D_=2600):
    _sky(fill,((0.,'#ffcf86'),(.10,'#ffb774'),(.26,'#d99a92'),(.48,'#6b87b4'),(.85,'#2a5490')),(.62,.66,.78,1),dict(D=D_,col='#dba482',e=.78),.55,1.3,(.52,.68),('#ffe0b0','#d98a6a'),rot);return D.sun(elev,az,strength,(1,.74,.44))
def drift(n,v=.004):
    w=bpy.context.scene.world;q=w.node_tree.nodes['drift'].outputs[0].default_value;keyval(w,'drift',[(1,q),(n+1,q+v*n/24)])
def mist(n,L_,a=.5,col='#dff0f0',seed=1,flat=False):
    """soft banks of mist. L_=[(x,y,z,width,height[,rz])]"""
    for i,q in enumerate(L_):
        x,y,z,w,hh=q[:5];rz=q[5] if len(q)>5 else 0;s=Sh('raymist%d_%d'%(seed,i));u,v=s.attr('u'),s.attr('v');t=s.val('t',0.);k=s.noise(s.vec(u*2.6+t+i*3.1,v*1.6,t*.5+i),1.5,7,.62,.4);al=(1-(u*2-1).abs()).ss(0.,.55)*(1-(v*2-1).abs()).ss(0.,.8)*k.ss(.36,.72)*a;cd=s.node('ShaderNodeCameraData');al=al*N(s.nt,cd.outputs['View Distance']).ss(6.,40.);s.set(Base_Color=col,Emission_Color=col,Emission_Strength=.38,Alpha=al,Roughness=1.,Specular_IOR_Level=0.);s.m.surface_render_method='BLENDED';m=s.done();keyval(m,'t',[(1,0),(n+1,.05*n/24)]);g=np.linspace(0,1,24);U,Vv=np.meshgrid(g,np.linspace(0,1,10));o=fastmesh('mist',np.stack([(U-.5)*w,0*U+8*np.sin(U*5+i),(Vv-.5)*hh],-1).reshape(-1,3),gridf(24,10),m,True,dict(u=U.ravel(),v=Vv.ravel()));o.location=(x,y,z);o.rotation_euler.z=math.radians(rz);o.visible_shadow=False
MISTS=[(-90,260,70,260,70),(80,420,95,320,90),(-60,640,130,420,120),(60,900,170,620,170)]
def birds(n,c=(0,120,60),k=5,seed=2,v=(4.,1.,.2),s=.55):
    """a few white birds far over the river"""
    r=random.Random(seed);m=PL('birdm','#f4f4ee',.7)
    for i in range(k):
        R_=empty('bird');p=V(c)+V((r.uniform(-14,14),r.uniform(-20,20),r.uniform(-6,6)));w=[]
        for sg in(1,-1):o=B.mesh('wing',[(0,-.16,0),(0,.20,0),(sg*1.0,.10,.0),(sg*.55,-.20,0)],[(0,3,2,1)],m);o.parent=R_;w.append(o)
        b_=B.mesh('bbd',*B.ball(0,0,0,.09,.34,.09,8,6),m,True);b_.parent=R_;R_.scale=(s,)*3;R_.rotation_euler.z=math.atan2(-v[0],v[1]);ph=r.uniform(0,6)
        for f in range(1,n+2,2):
            key(R_,f,loc=p+V(v)*(f/24))
            for sg,o in zip((1,-1),w):key(o,f,rot=(0,-sg*(.15+.55*math.sin(f*.55+ph)),0))
# =====================================================================  the whole place
def gorge(n,near=None,fine=.25,trees=8000,rnear=None,speed=7.,light=clear,lk={},rocks=RIVROCK,sink=None,pads=(),ramp=None,rapid=0.,calm=0.,bould=70,bbox=(-66,66,-60,170),bclear=(),excl=None,clear_=(),mists=MISTS,ma=.5,box=(-430,430,-420,1500),amp=1.,wide=1.,up=1.3,sz=(8,17)):
    """builds valley, river, far forest and light. near: box of fine ground"""
    SINK[0]=sink;PADS[:]=list(pads);RAMP[0]=ramp;RAPID[0]=rapid;CALM[0]=calm;setrocks(rocks);sn=light(**lk);land(near,fine,wide);river(n,speed,near=rnear,amp=amp)
    if trees:farforest(int(trees*DENS[0]),box,clear=clear_,excl=excl,up=up,size=sz)
    if bould:boulders(bould,bbox,clear=bclear)
    if mists:mist(n,mists,ma)
    drift(n);return sn
# =====================================================================  raft, rope, tools
def coil(R_=.34,turns_=9,tr=.020,name='coil',seed=1,hh=.30):
    r=random.Random(seed);P=[];m=turns_*26
    for i in range(m):
        t=i/m;a=t*turns_*TAU;ly=int(t*3);q=R_*(1+.10*math.sin(a*.37+seed))+.055*((t*turns_*.5)%1-.5);P.append((math.cos(a)*q,math.sin(a)*q*.92,.02+hh*t+.012*math.sin(a*3)))
    o=sweep(name,P,tr,canem('c_coil'),8);return o
def raftm():return PL('raftb','#b9b25a',.45,bump=.3,scale=9)
def raft(name='raft',load=True):
    """ten big light bamboos, 6 m by 1.5 m, lashed; a small raised platform. long side along x"""
    k=K();m=raftm();c=PL('lashm','#c48a34',.6,bump=.6,scale=60)
    for i in range(10):
        y=(i-4.5)*.152;of=.25*math.sin(i*2.3)
        for j in range(12):x0=-3.05+of+.508*j;k.add(B.tube((x0,y,.02),(x0+.50,y,.02),.072,.070,9),m);k.add(B.tube((x0+.495,y,.02),(x0+.515,y,.02),.078,.078,9),PL('raftn','#8f8a42',.5))
    for x in(-2.3,-.8,.8,2.3):
        k.add(B.tube((x,-.82,.115),(x,.82,.115),.035,n=8),m)
        for i in range(10):k.add(B.tube((x-.05,(i-4.5)*.152,.03),(x+.05,(i-4.5)*.152,.13),.016,n=5),c)
    if load:
        for y in np.linspace(-.42,.42,8):k.add(B.tube((-.75,y,.205),(.75,y,.205),.034,n=7),m)
        for x in(-.6,.6):k.add(B.tube((x,-.5,.155),(x,.5,.155),.030,n=7),m)
    return k.build(name,True)
def bob(o,i,loc,rz,a=.06,ph=0.):
    """the raft rides the waves at frame i"""
    t=i/24;key(o,i,loc=(loc[0],loc[1],loc[2]+a*math.sin(t*5+ph)+a*.6*math.sin(t*8.3+ph*2)),rot=(a*.9*math.sin(t*6+ph+1),a*.5*math.sin(t*4.4+ph),rz))
def dao(P=None):
    """the broad straight working blade of the hills: handle along z, blade up"""
    k=K();k.add(B.lathe(0,0,[(.013,-.10),(.017,-.09),(.0155,0),(.018,.10),(.013,.11)],12),PL('daoh','#7a4a26',.6,bump=.5,scale=30));st=PL('daob','#aeb8ba',.28,.85,bump=.15,scale=20)
    v=[(-.014,-.004,.10),(.016,-.004,.10),(.030,-.0035,.50),(-.026,-.0035,.52),(-.014,.004,.10),(.016,.004,.10),(.030,.0035,.50),(-.026,.0035,.52)];k.add((v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]),st);o=k.build('dao')
    if P:give(P,o);o.scale=(P.h,)*3
    return o
def cane(pts,r=.017,name='cane',mat=None,sides=10,green_=False):
    """a whole cane with its rings"""
    p=[V(q) for q in pts];P=[];R=[];l=0.
    for a,c in zip(p,p[1:]):
        m=max(1,int((c-a).length/.05))
        for j in range(m):q=a.lerp(c,j/m);l+=(c-a).length/m;e=(l%.32);P.append(q);R.append(r*(1+.28*math.exp(-((e-.16)/.022)**2)))
    P.append(p[-1]);R.append(r);return sweep(name,P,R,mat or canem('c_'+name),sides)
def moverope(name,fn,n,r=.0165,k=24,mat=None,sides=7,f0=1,step=1):
    """a rope whose centre line changes: fn(i) -> k points. Shape keys would drift, so the mesh is keyed by hooks: one object per frame pair is too heavy; here each ring is a bone-free empty -> bezier curve"""
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=3;c.resolution_u=2;s=c.splines.new('POLY');s.points.add(k-1);o=B.link(bpy.data.objects.new(name,c));c.materials.append(mat or ropem())
    for f in range(f0,n+2,step):
        P=fn(f)
        for q,p in zip(s.points,P):q.co=(p[0],p[1],p[2],1);q.keyframe_insert('co',frame=f)
    return o
def ropem():
    """gold rope for curves (no attributes there)"""
    if 'c_rope2' in B._M:return B._M['c_rope2']
    s=Sh('c_rope2');p=s.pos();x,y,z=s.xyz(p);a=s.noise(p,30,4,.6);w=((x*9.+y*9.+z*14.).fr()-.5).abs();c=s.ramp(a,(.32,'#a86c1a'),(.5,'#dca02c'),(.68,'#ffdc78'));c=s.mix(w.ss(.36,.5)*.5,c,'#4a2a0c');s.set(Base_Color=c,Roughness=.42,Specular_IOR_Level=.4,Emission_Color=c,Emission_Strength=.06);s.bump(a-w*.8,.5,.006);return s.done()
def rod(a,b_,n,r=.011,mat=None):
    o=D.rod(a,b_,n,r,mat or ropem());o.data.set_sharp_from_angle(angle=.8);return o
def notebook(P):
    k=K();k.add(B.box(0,0,0,.115,.17,.012),PL('nbc','#5a2a1e',.7));k.add(B.box(0,0,.012,.105,.16,.006),PL('nbp','#f0e6cc',.8));o=k.build('nb');give(P,o);o.scale=(P.h,)*3;q=B.mesh('pencil',*B.tube((0,0,-.05),(0,0,.10),.0062,n=7),PL('penm','#a8321f',.5));give(P,q);q.scale=(P.h,)*3;return o,q
def ghostline(name,c='#8ff0ff',e=1.5,a=.9):
    if name in B._M:return B._M[name]
    s=Sh(name);rv=s.attr('rv');sh=s.val('show',2.);s.set(Base_Color=c,Emission_Color=c,Emission_Strength=e,Alpha=rv.lt(sh)*a,Roughness=1.);return s.done()
def coaches(n2=2,r=.035,name='ghostco'):
    """outline of two railway coaches, 23 m each, 3.2 m wide, 3.9 m high, end to end along x from 0"""
    m=ghostline(name,'#dff8ff',1.3);obs=[]
    def ln(P):obs.append(sweep('gl',P,r,m,5))
    for i in range(n2):
        x0=i*23.;a,b_=x0+.25,x0+22.75;w=1.6
        for y in(-w,w):
            ln([(a,y,1.0),(b_,y,1.0)]);ln([(a,y,3.35),(b_,y,3.35)]);ln([(a,y,1.0),(a,y,3.35)]);ln([(b_,y,1.0),(b_,y,3.35)]);ln([(a,y,1.9),(b_,y,1.9)]);ln([(a,y,2.75),(b_,y,2.75)])
            for j in range(10):x=a+2.0+2.05*j;ln([(x,y,1.9),(x,y,2.75)])
        for x in(a,b_):ln([(x,-w,1.0),(x,w,1.0)]);ln([(x,-w,3.35),(x,-w*.6,3.78),(x,0,3.9),(x,w*.6,3.78),(x,w,3.35)])
        ln([(a,0,3.9),(b_,0,3.9)])
        for c in(a+3,b_-3):
            for y in(-.85,.85):
                for q in(-.95,.95):ln([(c+q+math.cos(t)*.45,y,.48+math.sin(t)*.45) for t in np.linspace(0,TAU,16)])
    o=joined('coaches',obs,False);v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',v);x=v[::3];a=o.data.attributes.new('rv','FLOAT','POINT');a.data.foreach_set('value',(x/(23.*n2)).astype(np.float32));o.visible_shadow=False;return o
def pitch(x0,x1,w=68.,z=.0,name='pitchm',r=.35):
    """white outline of a football pitch, x0..x1 long, w wide"""
    m=ghostline(name,'#ffffff',1.5);o=[];xm=(x0+x1)/2
    def ln(P):o.append(sweep('pl',[(a,b_,z) for a,b_ in P],r,m,5))
    w2=w/2;ln([(x0,-w2),(x1,-w2)]);ln([(x1,-w2),(x1,w2)]);ln([(x1,w2),(x0,w2)]);ln([(x0,w2),(x0,-w2)]);ln([(xm,-w2),(xm,w2)]);ln([(xm+9.15*math.cos(t),9.15*math.sin(t)) for t in np.linspace(0,TAU,40)])
    for x,s in((x0,1),(x1,-1)):ln([(x,-20.2),(x+16.5*s,-20.2)]);ln([(x+16.5*s,-20.2),(x+16.5*s,20.2)]);ln([(x+16.5*s,20.2),(x,20.2)]);ln([(x,-9.2),(x+5.5*s,-9.2)]);ln([(x+5.5*s,-9.2),(x+5.5*s,9.2)]);ln([(x+5.5*s,9.2),(x,9.2)])
    q=joined('pitch',o,False);q.visible_shadow=False;a=q.data.attributes.new('rv','FLOAT','POINT');v=np.empty(len(q.data.vertices)*3,np.float32);q.data.vertices.foreach_get('co',v);a.data.foreach_set('value',((v[::3]-x0)/(x1-x0)).astype(np.float32));return q
def steelbridge(y=150.,zd=30.,n=100,people=True):
    """a plain modern steel footbridge across the same river: towers, cables, hangers, deck with mesh rails"""
    x0,x1=-92.,92.;k=K();st=PL('stb','#b9472c',.5,.15);dk=PL('stdk','#dfe3de',.6,.3);co=B.ground('stco',('#8d958f','#b3b9b0','#d0d4ca'),.6,.3,.03);c0=float(cx(y))
    for sg,x in((-1,x0),(1,x1)):
        for w in(-1.,1.):k.add(B.box(x,w*1.15,zd-9,.34,.34,20.),st)
        for z in(2.8,6.,9.6):k.add(B.box(x,0,zd+z,.26,2.5,.26),st)
        k.add(B.box(x+sg*2,0,zd-14,7.,5.,13.8),co)
    cz=lambda x:zd+1.5+8.9*(x/x1)**2
    for w in(-1.1,1.1):
        p=[(x,w,cz(x)) for x in np.linspace(x0,x1,60)]
        for a,c in zip(p,p[1:]):k.add(B.tube(a,c,.13,n=6),st)
        for sg,x in((-1,x0),(1,x1)):k.add(B.tube((x,w,cz(x)),(x+sg*26,w,zd+.4),.13,n=6),st)
        for x in np.arange(x0+2.3,x1,2.3):k.add(B.tube((x,w,zd),(x,w,cz(x)),.045,n=4),st)
        for z in(.55,1.1):k.add(B.tube((x0,w,zd+z),(x1,w,zd+z),.050,n=5),st)
    k.add(B.box(0,0,zd-.14,x1-x0,1.9,.14),dk);k.add(B.box(0,-1.,zd-.34,x1-x0,.12,.30),st);k.add(B.box(0,1.,zd-.34,x1-x0,.12,.30),st);o=k.build('steelb');o.location=(c0,y,0);return o,c0
