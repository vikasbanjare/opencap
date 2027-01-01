"""Chenab Rail Bridge: every model for the film. 1 unit = 1 m, z up, river level z=0, the bridge runs along x, the river along y.
Colour world: steel blue-grey, pine green, ochre rock, one warm orange (helmets and the steel stitches).
From research.md: 467 m between the feet, 550 m along the curve, 1,315 m in all, deck 359 m above the river, 3 spans on the left bank, 13 on the right, nine lattice piers on the arch (ten spans),
two ribs 30 m apart at the feet and 9.5 m at the top. Worked out here: the rise. A parabola 467 m wide and 550 m long is 134.6 m high.
Chosen here (no source): colours, one railway line, member sizes, the approach drawn straight, shape of the far hills, all faces and clothes."""
import sys,os,math,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import people as H;_bun=H.bun
import bpy,numpy as np,lib as B,icestupa as I,dholavira as D,nainsingh as M,howrah as HW
if not hasattr(H,'bun0'):H.bun0=_bun      # icestupa and dholavira both dress people; loaded together they lose this one
from lib import V
from mathutils import Matrix,Quaternion
from howrah import Soup
from nainsingh import K,Sh,N,PL,keyval,fastmesh,gridf,fb,sweep,smooth,TAU,key,act,lean,local,kneel,squat,Rx,Ry,Rz,S01,S,man,walk,give,put,chest,fist,grip,palm,expr,inst,empty,area,rgb,mix,ss
from people import A3,Op,cap as Cp,ell,Part,CLOTH,HAIR,shell,cloth,torso,limbs,shoes,tubes,ring as Pring
ORG='#f07a14'
# =====================================================================  clothes: long trousers, full-sleeved shirt, safety vest, helmet
def dress_site(s,L,lod):
    out=[];hide=[];b=s.b;sd=L['seed']*1.7;to=torso(s);lb=limbs(s);AR=lb[0:4]+lb[8:12];T=lambda p,x:(p[0]*x,p[1],p[2]);f=(s.wr-s.el).normalized()
    def add(o,lo,hi,colf,Wf,cut=True,h=.0060):
        v,q=cloth(o,lo,hi,h,lod);c=colf(v) if callable(colf) else rgb(colf);out.append(Part(v,q,CLOTH,c,Wf(v,q)))
        if cut:hide.append(o)
    wrist=lambda X,Y,Z:np.where(np.abs(X)>.25,(np.abs(X)-s.wr.x)*f.x+(Y-s.wr.y)*f.y+(Z-s.wr.z)*f.z-.006,-.1);nk=lambda X,Y,Z:-(np.sqrt(X**2+(Y-.008)**2+((Z-1.475)*.9)**2)-.064);ex=[]
    for x in(1,-1):ex+=[Cp(T(s.sh,x),T(s.el,x),.058*b,.052*b,k=.03),Cp(T(s.el,x),T(s.wr,x),.052*b,.043*b,k=.03)]
    o=[ell((0,.008,.94),(.150*b,.118*b,.10),k=.05),ell((0,.010,.865),(.075,.085,.065),k=.05)]+[ell((.062*x,.064,.90),(.084*b,.082*b,.090),k=.03) for x in(1,-1)]
    for x in(1,-1):o+=[Cp(T(s.hip,x),T(s.kn,x),.096*b,.070*b,k=.03),Cp(T(s.kn,x),T(s.an-V((0,0,.02)),x),.068*b,.058,k=.03)]
    lo,hi=A3(-.26,-.2,.055),A3(.26,.2,1.02);o+=[Op('d',lambda X,Y,Z:-.0036*np.sin(Z*95+X*34+3*np.sin(Y*20))*(np.exp(-((Z-.47)/.10)**2)+np.exp(-((Z-.12)/.07)**2)*1.4),lo,hi),Op('i',lambda X,Y,Z:np.maximum(.062-Z,Z-1.0),lo,hi,.004)];add(o,lo,hi,L['pants'],lambda v,q:s.weights(v,q,it=10,soft=.02,only=('hips','thigh','shin')))
    W=lambda v,q:s.weights(v,q,it=8,only=('hips','spine','chest','clav','neck','uparm','fore'));sc,s2=rgb(L['shirt']),rgb(L['shirt2']);zb=.85;bl=[ell((0,.008,.90),(.166*b,.138*b,.21),k=.06)]+([ell((0,.0,1.16),(.150,.128,.20),k=.08)] if L.get('loose') else [])
    add(shell(to+AR+ex+bl,.013,[lambda X,Y,Z:zb-Z,wrist,nk],lambda X,Y,Z:-.0016*np.sin((np.abs(X)*.6-Z*.8)*62+sd+Y*20)*(np.abs(X)>.22)-.003*np.sin(Z*50+X*30)*np.exp(-((Z-1.0)/.1)**2),.006),A3(-.64,-.26,zb-.03),A3(.64,.27,1.51),lambda v:mix(np.tile(sc,(len(v),1)),s2,((nk(v[:,0],v[:,1],v[:,2])>-.016)|(wrist(v[:,0],v[:,1],v[:,2])>-.030))*1.),W)
    if L.get('vest'):
        vc,rf=rgb(L['vest']),rgb('#f3efdc');z0=.90;arm=lambda X,Y,Z:np.abs(X)-(.150+.034*np.clip((Z-1.30)/.12,0,1)+.022*(Z<1.24));vee=lambda X,Y,Z:np.where(Y<.0,(Z-1.20)*.40-np.abs(X),-.1)
        def cf(v):
            x,y,z=np.abs(v[:,0]),v[:,1],v[:,2];c=np.tile(vc,(len(v),1));e=(np.abs(z-1.03)<.026)|(np.abs(z-1.145)<.026)|((np.abs(x-.098)<.024)&(z>1.145));c=mix(c,rf,e*1.);c=mix(c,vc*.35,((x<.006)&(y<0)&(z<1.21))*1.);return c
        add(shell(to+[ell((0,.008,.93),(.172*b,.144*b,.20),k=.06)]+bl[1:],.028,[lambda X,Y,Z:z0-Z,arm,vee,nk],lambda X,Y,Z:-.002*np.sin(Z*44+X*22+sd)*(Z<1.1),.006),A3(-.25,-.27,z0-.03),A3(.25,.28,1.52),cf,lambda v,q:s.weights(v,q,it=8,soft=.02,only=('hips','spine','chest','clav')),False,.0056)
    out.append(shoes(s,L['boot'],lod,'#2a1c14'));hide.append([Op('u',lambda X,Y,Z:Z-.105,None,None,.001)])
    if L.get('braid'):
        t=np.linspace(0,1,24);C=np.stack([.010*np.sin(t*5),.120+.050*np.sin(np.minimum(t*1.8,1)*1.6)-.006*t,1.56-.42*t],1);v,q=tubes(C[None],(.0185-.007*t)[None],12,up=(0,1,0),sec=lambda p,a:1+.20*math.sin(a*70+p));out.append(Part(v,q,HAIR,rgb(L['hair']),s.one(len(v),{'chest':.85,'head':.15})))
    return out,hide
if not hasattr(H,'dress_ch'):
    _d1=H.dress;H.dress=lambda kind,s,L,body,ops,lod:dress_site(s,L,lod) if L.get('outfit')=='site' else _d1(kind,s,L,body,ops,lod);H.dress_ch=1
PINE_,STL,SAND,CREAM='#2f5a44','#4a6a86','#c2a878','#f1ead6'
_w=dict(outfit='site',dv=3,vest=PINE_,pants='#4a4c50',boot='#3a2a20',beard=None,bag=PINE_,helmet=ORG,shoes='#3a2a20',jeans='#444444',stripe=False)
_e=dict(_w,vest=STL,pants='#8b7a5c')
NEW=dict(
 prof=('visitor_woman',dict(_w,loose=1,shirt='#efe6d2',shirt2='#d9ceb4',vest='#3f6f94',pants='#3c4756',skin='#a87250',hair='#17110f',braid=1,height=.975,build=1.0,face=14,lip='#9a4a40')),
 w1=('visitor_man',dict(_w,shirt='#8fa3b0',shirt2='#7b909e',skin='#8f5a3b',moustache='big',stubble=.2,face=21,build=1.06)),
 w2=('visitor_man',dict(_w,shirt='#b9a27a',shirt2='#a08a62',skin='#a06c49',moustache=None,stubble=.25,face=22,height=1.03)),
 w3=('visitor_man',dict(_w,shirt='#6d7f5a',shirt2='#5c6d4b',skin='#7f4c31',moustache='thin',stubble=.1,face=23,height=.97)),
 w4=('visitor_man',dict(_w,shirt='#d8d2c0',shirt2='#bfb8a4',skin='#b07c56',moustache='big',beard='full',stubble=.2,face=24,build=1.03)),
 w5=('visitor_man',dict(_w,shirt='#7a5a44',shirt2='#64493a',skin='#96633f',moustache=None,stubble=.05,face=25,height=.98,build=.95)),
 ww=('visitor_woman',dict(_w,loose=1,shirt='#a8876a',shirt2='#8f7058',skin='#8f5c3e',hair='#1a1310',face=26,height=.95)),
 e1=('visitor_man',dict(_e,shirt='#f0eee6',shirt2='#d8d5ca',skin='#a26d4a',moustache='thin',stubble=.05,face=31,height=1.02)),
 e2=('visitor_man',dict(_e,shirt='#a9c0d0',shirt2='#90a9bb',skin='#8a573a',moustache=None,stubble=.1,face=32,build=.95)),
 e3=('visitor_man',dict(_e,shirt='#d9c9a2',shirt2='#c2b088',skin='#b5805a',moustache='big',stubble=.1,hair='#8f8a84',beardc='#8f8a84',browc='#6d6862',face=33,build=1.08)),
 ew=('visitor_woman',dict(_e,loose=1,shirt='#cfd9d6',shirt2='#b3c1bd',skin='#b47f58',hair='#1c1412',face=34,height=.96)),
 # travellers and home clothes: no helmet, no vest
 girl=('visitor_woman',dict(outfit='site',dv=3,vest=None,helmet=None,shirt='#e9b44c',shirt2='#f6e6bc',pants='#4a6a86',boot='#3a2a20',fem=.51,loose=1,skin='#b07c56',hair='#1c1310',face=41,height=.74,hs=1.30,bag=PINE_,shoes='#3a2a20',jeans='#444444')),
 nani=('villager_woman',dict(helmet=None,skin='#9c6846',hair='#d8d4cc',browc='#b8b2a8',skirt='#5a7a66',pallu='#7f9f8a',blouse='#cbb48a',border='#f1ead6',bangle='#c2a878',face=42,height=.93)),
 desk=('visitor_woman',dict(_w,loose=1,vest=None,helmet=None,shirt='#4f7d78',shirt2='#d9ceb4',pants='#3c4756',skin='#a87250',hair='#17110f',braid=1,height=.975,build=1.0,face=14,lip='#9a4a40')),
)
SEEDS=dict(prof=14,desk=14,w1=21,w2=22,w3=23,w4=24,w5=25,ww=26,e1=31,e2=32,e3=33,ew=34,girl=41,nani=42)
M.LOOKS.update(NEW);M.SEED.update(SEEDS)
_mp=M.person
def hardhat(col=ORG):
    """a safety helmet: dome with a ridge, a small brim, a peak in front (-y); origin on the crown band"""
    n=40;a=np.arange(n)*TAU/n;pr=[(.112,.004),(.128,.004),(.127,.030),(.120,.066),(.104,.097),(.076,.120),(.040,.132),(.004,.135)];R=[]
    for r,z in pr:R.append(np.stack([np.cos(a)*r*(1+.0*a),np.sin(a)*r*1.16,np.full(n,z)],1)+np.array([[0,0,0]])*0)
    v=np.concatenate(R);m=len(pr);rd=np.exp(-(v[:,0]/.017)**2)*(v[:,2]>.03)*.008;v[:,2]+=rd;i=np.arange(m-1)[:,None]*n;j=np.arange(n)[None,:];q=np.stack(np.broadcast_arrays(i+j,i+(j+1)%n,i+n+(j+1)%n,i+n+j),-1).reshape(-1,4);c=rgb(col);out=[Part(v,q,H.WOOD,c)]
    fr=np.clip(-np.sin(a),0,1)**2;r2=.012+.052*fr;v=np.concatenate([np.stack([np.cos(a)*(.124+k*r2),np.sin(a)*(.124*1.16+k*r2),z-.018*fr*k],1) for k,z in((0,.010),(1,.004),(1,-.002),(0,.002))]);i=np.arange(4)[:,None]*n;q=np.stack(np.broadcast_arrays(i+j,i+(j+1)%n,(i+n+(j+1)%n)%(4*n),(i+n+j)%(4*n)),-1).reshape(-1,4);out.append(Part(v,q,H.WOOD,c));return out
def helmet(P,col=ORG):
    o=H._tool(P,'helmet','head',Matrix.Translation(V((0,.012,P.top-.098))-P.s.J['head'])@Matrix.Rotation(math.radians(4),4,'X')@Matrix.Scale(P.look['hs']/1.13*1.02,4),hardhat(col));P.tools.pop('helmet');P.hat=o;return P
def person(kind,seed=None,lod=0,col=None,cache=True,**k):
    if kind not in NEW:return _mp(kind,seed,lod,col,cache,**k)
    P=_mp(kind,seed,lod,col,cache,**k);h=k.get('helmet',NEW[kind][1].get('helmet'))
    if h:helmet(P,h)
    return P
M.person=person
CREW=('w1','w2','w3','w4','w5','e1','e2','ew','ww')
def hat_obj(col=ORG,s=1.):
    """a loose helmet"""
    p=hardhat(col);v=np.concatenate([q.v for q in p]);k=len(p[0].v);f=np.concatenate([p[0].f,p[1].f+k]);o=fastmesh('hatl',v,f,PL('hatm',col,.38),True);o.scale=(s,)*3;return o
# =====================================================================  sizes of the bridge
HALF,DECK,RISE,DEP=233.5,359.,134.6,9.          # half span, rail level, rise of the arch, depth of a rib
DB=4.6;ZCR=DECK-DB-1.2-DEP/2;ZFT=ZCR-RISE         # deck depth, axis height at the crown and at the feet
FX=241.;ABL=-FX-3*44.;ABR=ABL+1315.;SPR=(ABR-FX)/13        # foot piers, ends of the deck, spans on the right bank
NP=60                                            # panels of the arch, six for every ten-span bay
ax_=lambda x:ZFT+RISE*(1-(np.asarray(x,float)/HALF)**2)
wd_=lambda z:9.5+20.5*(ZCR-z)/RISE                # distance between the ribs
def ribnode(i,top):
    x=-HALF+2*HALF*i/NP;z=float(ax_(x));sl=-2*RISE*x/HALF**2;q=math.hypot(1,sl);d=(DEP/2+1.6*abs(x/HALF)**3)*(1 if top else -1);return np.array([x-sl/q*d,0,z+d/q])
def rn(i,top,sd):p=ribnode(i,top);p[1]=sd*wd_(min(ZCR+4,p[2]))/2;return p
# =====================================================================  materials
def steel():
    """blue-grey bridge paint; value 'load' = how far (m along x from the crown) the warm sign of the weight has run, 'lw' its strength"""
    if 'chsteel' in B._M:return B._M['chsteel']
    s=Sh('chsteel');p=s.pos();n=s.noise(p,.5,6,.6);c=s.ramp(n,(.3,'#5d6e7d'),(.5,'#7c8e9c'),(.7,'#a6b4bd'));s.set(Base_Color=c,Roughness=.45,Metallic=.25,Specular_IOR_Level=.5);return s.done()
def dsteel():return PL('dsteel','#3b4a58',.45,.3)
def loadm():
    if 'loadm' in B._M:return B._M['loadm']
    s=Sh('loadm');u=s.attr('u');f=s.val('front',0.);s.set(Base_Color=(.03,.01,0,1),Emission_Color='#ff7a08',Emission_Strength=1.7,Alpha=u.lt(f),Roughness=1.);m=s.done();m['air']=1;return m
def conc():return B.ground('chconc',('#9a988e','#b7b4a8','#d0ccbf'),.35,.35,.04,streak=.4)
def shot():return B.ground('shotc',('#8f8876','#aca38d','#c6bda6'),.8,.8,.06)
OCH3=('#6e4a26','#ab7d40','#d9b475')
def rockm(name='chrock',cols=OCH3):
    """broken ochre rock. attributes: ck 0..1 = crack, tn = tone of the block"""
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();n=s.noise(p,1.1,8,.62);f=s.noise(p,9,6,.65);x,y,z=s.xyz(p);st=s.noise(s.vec(x*.5,y*.5,z*3.2),1.2,5,.6);ck=s.attr('ck');tn=s.attr('tn');c=s.ramp(n*.40+f*.22+st*.18+tn*.20,(.34,cols[0]),(.50,cols[1]),(.66,cols[2]));c=s.mix(ck,c,'#1d120a');s.set(Base_Color=c,Roughness=.93,Specular_IOR_Level=.2);s.bump(n*.5+f*.6+st*.3,.75,.035);return s.done()
def dirtm():return B.ground('chdirt',('#7a5228','#a87a42','#cda470'),1.1,.7,.04)
def landm():
    """pine-green slopes, ochre cut rock where the attribute 'cut' is 1 or the ground is steep"""
    if 'chland' in B._M:return B._M['chland']
    s=Sh('chland');p=s.pos();x,y,z=s.xyz(p);n=s.noise(p,.012,8,.62);f=s.noise(p,.16,8,.66);g=s.noise(p,1.7,5,.62);nz=s.xyz(s.g.outputs['Normal'])[2];gr=s.ramp(n*.5+f*.35+g*.15,(.36,'#23402c'),(.5,'#46693f'),(.64,'#8a9354'));st=s.noise(s.vec(x*.05,y*.05,z*.35),1.,7,.62);rk=s.ramp(st*.6+f*.4,(.34,'#73502c'),(.5,'#ab8148'),(.66,'#dabb84'));cut=s.attr('cut');k=((nz+(f-.5)*.5).ss(.62,.46)+cut.ss(.35,.65)).min(1.);c=s.mix(k,gr,rk);c=s.mix((s.attr('zz')+(f-.5)*10).ss(7.,2.),c,'#b9b09a');s.set(Base_Color=c,Roughness=.95,Specular_IOR_Level=.15);s.bump(f*.6+g*.4+st*.3,.8,.5);return s.done()
def riverm(n):
    """milky green river"""
    m=HW.water(n,'chenab',('#46705a','#6c957a','#a3c0a2'),1.2);m['noair']=0;return m
# =====================================================================  the gorge (world metres of the bridge)
SINK=[None]         # (x,y,z): a viewpoint; the ground around it is kept below a shallow cone, so nothing grows into the camera
def zg(x,y,bench=1.,kz=None):
    """height of the ground; bench: 1 = the cut steps by the feet, 0 = the natural slope. kz: steps only above this height"""
    x=np.asarray(x,float);y=np.asarray(y,float);ay=np.abs(y);c=70*np.sin(y*.0031)*S(ay,90,420);u=x-c;d=np.abs(u)-34;L=u<0;up=np.maximum(d,0)
    zl=np.where(up<520,up*1.075,559+(up-520)*.45);zr=np.where(up<207,up*1.075,222.5+(up-207)*.196);hi=S(ay,170,620);zr=zr+hi*np.where(up<207,0,1)*np.minimum(330,(up-207)*.75);z=np.where(L,zl,zr);z=np.where(d<0,-4+0*z,z-2)
    q=S(ay,32,150);z=z+S(up,10,150)*(q*(46*fb(x*.0065,y*.0065,o=5,s=11)+16*fb(x*.02,y*.02,o=4,s=5))+(1.5+4*q)*fb(x*.05,y*.05,o=4,s=7))
    ay2=ay+13*fb(x*.03,y*.03,o=4,s=21);w=S(ay2,74,60)*np.where(L,S(up,96,112)*S(up,352,330),S(up,96,112)*S(up,300,270))*bench
    if kz is not None:w=w*S(z,kz-3,kz+3)
    st=13.;k=np.floor(z/st);fr=z/st-k;zs=(k+S(fr,.52,.98))*st;z=z*(1-w)+zs*w
    pad=S(ay,33,27)*S(np.abs(np.abs(u)+34*0-246),26,19)*(bench if kz is None else 0)
    z=z*(1-pad)+np.minimum(z,np.where(np.abs(x)<258,198.,218.))*pad
    if SINK[0]:a,b,c0=SINK[0];z=np.minimum(z,c0-6+np.maximum(0,np.hypot(x-a,y-b)-16)*.42)
    return z,w
def land(root,bench=1.,trees=1.,fine=True,seed=2):
    m=landm();out=[];lv=[(-420,560,-620,760,5.),(-2600,3000,-1500,5200,46.)]
    if fine:lv=[(-372,-96,-92,92,1.6),(96,372,-92,92,1.6)]+lv
    ins=lambda X,Y,q,g:(X>q[0]+g)&(X<q[1]-g)&(Y>q[2]+g)&(Y<q[3]-g)
    for i,q in enumerate(lv):
        a,b,c,d,st=q;nx,ny=int((b-a)/st)+1,int((d-c)/st)+1;X,Y=np.meshgrid(np.linspace(a,b,nx),np.linspace(c,d,ny));Z,w=zg(X,Y,bench)
        if st>20:Z=Z+S(np.hypot(X,Y),700,2600)*(420*I.eroded(X/900+3,Y/900+1,8,4,.6)*S(np.abs(X-60),60,420))
        if st>2:
            for r in lv[:i]:
                if r[4]<st:Z=np.where(ins(X,Y,r,st*1.05),Z-(18. if st<9 else 60.),Z)
        o=fastmesh('gorge%d'%i,np.stack([X,Y,Z],-1).reshape(-1,3),gridf(nx,ny),m,True,dict(cut=w.ravel(),zz=Z.ravel()));o.parent=root;out.append(o)
    r=[(-34*3,34*3,-1500,-90),(-102,102,-90,90),(-150,150,90,5200)]
    if trees:pinefar(root,int(15000*trees),seed)
    return out
def rivers(root,n):
    ys=np.linspace(-1500,5200,140);v=[];
    for y in ys:v+=[(-190,y,0),(190,y,0)]
    f=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(ys)-1)];o=B.mesh('river',v,f,riverm(n));o.parent=root;return o
def leafm():
    if 'pinem' in B._M:return B._M['pinem']
    s=Sh('pinem');t=s.attr('tn');u=s.attr('hh');c=s.ramp(t,(0.,'#1c3b2a'),(.5,'#2f5a3c'),(1.,'#5c7c48'));c=s.mix(u*.45,c,'#8aa060');s.set(Base_Color=c,Roughness=.95,Specular_IOR_Level=.1);return s.done()
def conifer(m=4,k=7,seed=1):
    """light pine, 1 m high"""
    r=random.Random(seed);v=[];f=[];h_=[]
    for j in range(m):
        z0=.10+.80*j/m;z1=min(1.,z0+.36);R=.20*(1-j/m)**.8+.035;b=len(v)
        for i in range(k):a=i*TAU/k+j*.5;q=R*(1 if i%2 else .72);v.append((math.cos(a)*q,math.sin(a)*q,z0-(.03 if i%2 else 0)));h_.append(.25)
        v.append((0,0,z1));h_.append(1.);f+=[(b+i,b+(i+1)%k,b+k) for i in range(k)]
    return np.array(v,np.float32),np.array(f),np.array(h_,np.float32)
def pinefar(root,n,seed=2,mask=None,box=(-560,760,-560,1500),size=(11,21)):
    rg=np.random.default_rng(seed);x=rg.uniform(box[0],box[1],n*2);y=box[2]+(box[3]-box[2])*rg.uniform(0,1,n*2)**1.25;z,w=zg(x,y);e=4.;zx=(zg(x+e,y)[0]-z)/e;zy=(zg(x,y+e)[0]-z)/e;sl=np.hypot(zx,zy);dn=fb(x*.012,y*.012,o=4,s=3);ok=(w<.05)&(z>7)&(sl<1.75)&(dn>-.42)&~((np.abs(y)<30)&(x>-420)&(x<980))&(np.abs(z)<900);ok&=~((np.abs(x)<300)&(np.abs(y)<78)&(z>85))
    if SINK[0]:ok&=(np.hypot(x-SINK[0][0],y-SINK[0][1])>130)
    if mask is not None:ok&=mask(x,y)
    x,y,z=x[ok][:n],y[ok][:n],z[ok][:n];v,f,hh=conifer();s=rg.uniform(*size,len(x));a=rg.uniform(0,TAU,len(x));c,q=np.cos(a),np.sin(a);wx=rg.uniform(.85,1.25,len(x));P=np.empty((len(x),len(v),3),np.float32);P[...,0]=x[:,None]+(v[:,0]*c[:,None]-v[:,1]*q[:,None])*(s*wx)[:,None];P[...,1]=y[:,None]+(v[:,0]*q[:,None]+v[:,1]*c[:,None])*(s*wx)[:,None];P[...,2]=z[:,None]-.6+v[:,2]*s[:,None]
    o=fastmesh('pines',P.reshape(-1,3),(f[None]+(np.arange(len(x))*len(v))[:,None,None]).reshape(-1,3),leafm(),False,dict(tn=np.repeat(rg.uniform(0,1,len(x)),len(v)),hh=np.tile(hh,len(x))));o.parent=root;return o
# =====================================================================  the bridge
def panel(S_,i,heavy=1.):
    """panel i of both ribs, with the bracing between them; m0 = steel"""
    A,C,w=[],[],[];U=(0,1,0);t=1.75*heavy
    for sd in(-1,1):
        a,b,c,d=rn(i,1,sd),rn(i+1,1,sd),rn(i,0,sd),rn(i+1,0,sd);S_.beams([a,c],[b,d],t,t,0,up=U);S_.beams([a],[c],.95,.95,0,up=U);S_.beams([a if i<NP//2 else b],[d if i<NP//2 else c],.95,.95,0,up=U)
    for top in(1,0):
        a,b,c,d=rn(i,top,-1),rn(i,top,1),rn(i+1,top,-1),rn(i+1,top,1);S_.beams([a],[b],.9,.9,0);S_.beams([a,b],[d,c],.55,.55,0)
    if i%2==0:S_.beams([rn(i,1,-1),rn(i,1,1)],[rn(i,0,1),rn(i,0,-1)],.55,.55,0)
def tower(S_,x,z0,z1,w0,w1,l0,l1,ph=9.,t=1.25):
    """lattice pier: four legs, crossed on every side"""
    k=max(1,int(round((z1-z0)/ph)));g=np.linspace(0,1,k+1);L=lambda q:(z0+(z1-z0)*q,(w0+(w1-w0)*q)/2,(l0+(l1-l0)*q)/2);co=((-1,-1),(1,-1),(1,1),(-1,1))
    for a,b in co:S_.beams([(x+a*l0/2,b*w0/2,z0)],[(x+a*l1/2,b*w1/2,z1)],t,t,0,up=(0,1,0))
    for i in range(k):
        (za,wa,la),(zb,wb,lb)=L(g[i]),L(g[i+1])
        for j in range(4):
            p,q=co[j],co[(j+1)%4];P=lambda c,z,w,l:(x+c[0]*l,c[1]*w,z);S_.beams([P(p,za,wa,la),P(q,za,wa,la)],[P(q,zb,wb,lb),P(p,zb,wb,lb)],.5,.5,0);S_.beams([P(p,zb,wb,lb)],[P(q,zb,wb,lb)],.6,.6,0)
def archpiers():
    out=[]
    for k in range(1,10):
        S_=Soup();x=-HALF+2*HALF*k/10;p=rn(6*k,1,1);z0=p[2]+.4;z1=DECK-DB;x=p[0] if k==5 else x
        if z1-z0<7:
            for sd in(-1,1):S_.beams([(x,sd*3.9,z0-.6)],[(x,sd*3.9,z1)],1.6,1.6,0)
            S_.beams([(x,-4.6,z1-.5)],[(x,4.6,z1-.5)],1.3,1.,0)
        else:tower(S_,x,z0,z1-1.,2*p[1],8.6,5.6,3.6,8.5);S_.beams([(x,-5.6,z1-.6)],[(x,5.6,z1-.6)],3.4,1.3,0)
        out.append((x,S_))
    return out
def deckspan(S_,a,b,rail=True,near=0):
    """two deep plate girders, cross frames, floor, one railway line, walkways and railings. m0 steel, m1 dark, m2 floor, m3 rail"""
    z=DECK
    for y in(-4.1,4.1):S_.beams([(a,y,z-.95-DB/2)],[(b,y,z-.95-DB/2)],.5,DB-1.0,0);S_.beams([(a,y,z-DB+.1),(a,y,z-1.0)],[(b,y,z-DB+.1),(b,y,z-1.0)],1.3,.3,0)
    xs=np.arange(a+1.5,b,4.);S_.beams([(x,-4.1,z-DB+.4) for x in xs]+[(x,4.1,z-DB+.4) for x in xs],[(x,4.1,z-1.1) for x in xs]+[(x,-4.1,z-1.1) for x in xs],.28,.28,0)
    S_.beams([(x,s*4.1,z-2.6) for x in xs for s in(-1,1)],[(x,s*6.6,z-1.0) for x in xs for s in(-1,1)],.3,.35,0,up=(1,0,0));S_.box((a+b)/2,0,z-.85,b-a,13.5,.38,m=2)
    for s in(-1,1):
        S_.beams([(a,s*6.6,z+q) for q in(.0,.35,.65)],[(b,s*6.6,z+q) for q in(.0,.35,.65)],.09,.09,0);px=np.arange(a+1,b,2.);S_.beams([(x,s*6.6,z-.5) for x in px],[(x,s*6.6,z+.65) for x in px],.10,.10,0,up=(1,0,0))
        S_.beams([(a,s*.84,z-.09)],[(b,s*.84,z-.09)],.075,.18,3)
    sx=np.arange(a+.3,b,.65 if near else 2.4);S_.beams([(x,-1.35,z-.32) for x in sx],[(x,1.35,z-.32) for x in sx],.26 if near else 1.,.24,1)
def smats():return [steel(),dsteel(),B.ground('chfloor',('#86898a','#9da09f','#b5b7b3'),.8,.3,.01),PL('chrail','#b9b0a6',.3,.7)]
def footblock(sd,name='foot'):
    """the arch foundation: 50 m wide, about 40 m high, leaning face square to the arch"""
    p=[(-262,150),(-222,150),(-222,204.5),(-243.5,223.2),(-262,223.2)];v=[(x*-sd,y,z) for y in(-25,25) for x,z in p];k=len(p);f=[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)];o=B.mesh(name,v,f,conc());b=o.modifiers.new('b','BEVEL');b.width=.5;b.segments=2;o.data.update()
    import bmesh
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();return o
def feetplates(S_,sd):
    """steel shoes where the ribs meet the concrete"""
    for s in(-1,1):
        for top in(0,1):p=rn(0 if sd<0 else NP,top,s);S_.ball(*p,1.7,n=10,m=7,mat=0)
def approach():
    """plain concrete box piers and the two end walls"""
    S_=Soup();xs=[-FX-44*k for k in(1,2)]+[FX+SPR*k for k in range(1,13)]
    for x in xs:
        z0=float(min(zg(x+a,b)[0] for a in(-3,3) for b in(-5,5)))-2;h_=DECK-DB-z0;t=max(.62,1-h_*.0032);S_.box(x,0,z0,5.2/t,10.6/t,h_-1.6,taper=t);S_.box(x,0,DECK-DB-1.6,5.6,11.4,1.6)
        S_.box(x,0,z0-3,10,17,4.2)
    for x in(ABL-5,ABR+5):S_.box(x,0,DECK-34,12,15,33.6)
    return S_
class Bridge:
    """state 'done', or a half-built arch: built=(left,right) panels standing on each side"""
    def __init__(b,root,state='done',built=(30,30),deck=True,cables=False,single=False,feet=True,near=False):
        b.root=root;M_=smats();b.p={};own=lambda o:(setattr(o,'parent',root),o)[1]
        if state=='done' and not single:
            S_=Soup();[panel(S_,i) for i in range(NP)];[feetplates(S_,s) for s in(-1,1)];b.arch=own(S_.obj('arch',M_))
        elif state!='none':
            for i in range(NP):
                if i<built[0] or i>=NP-built[1]:S_=Soup();panel(S_,i);b.p[i]=own(S_.obj('pan%d'%i,M_))
            S_=Soup();[feetplates(S_,s) for s in(-1,1)];own(S_.obj('shoes',M_))
        S_=Soup();b.ap=[]
        if state=='done' and not single:
            for x,q in archpiers():own(q.obj('apier',M_))
        for s in(-1,1):tower(S_,s*(FX+3),223.,DECK-DB-1.,20,9.,11,4.2,10.,1.5);S_.beams([(s*(FX+3),-5.8,DECK-DB-.6)],[(s*(FX+3),5.8,DECK-DB-.6)],4,1.3,0)
        if feet:own(S_.obj('fpier',M_))
        if feet:[own(footblock(s)) for s in(-1,1)]
        S_=Soup();a=[ABL+44*k for k in range(3)]+[-FX];z=[FX+SPR*k for k in range(14)]
        if deck:
            for p,q in list(zip(a,a[1:]))+list(zip(z,z[1:])):deckspan(S_,p,q)
            if state=='done':
                e=[-FX]+[-HALF+2*HALF*k/10 for k in range(1,10)]+[FX]
                for p,q in zip(e,e[1:]):deckspan(S_,p,q)
            own(S_.obj('deck',M_))
        own(approach().obj('approach',conc()));b.cab=[]
        if cables:b.stays(built)
    def stays(b,built,k=(6,12,18,24,29),grow=None):
        """pylons over the foot piers; cables from the arm over the pylon head to the bank"""
        S_=Soup();zt=DECK+46
        for s in(-1,1):tower(S_,s*(FX+3),DECK-.4,zt,9,6,5,3.4,9.,1.2);S_.box(s*(FX+3),0,zt,5,8,2.4)
        o=S_.obj('pylon',[PL('pyl','#54687a',.5,.3)]);o.parent=b.root
        for s in(-1,1):
            for j,i in enumerate(q for q in k if q<=built[0 if s<0 else 1]):
                S_=Soup();q=i if s<0 else NP-i;g=.35+j*.0
                for y in(-1,1):
                    p=rn(q,1,y);t=np.array([s*(FX+3),y*2.6,zt+1.2-j*1.1]);S_.tube(tuple(p),tuple(t),g,n=6);S_.tube(tuple(t),(s*(FX+118+j*4),y*4.6,DECK-.4+.0*j),g,n=6)
                o=S_.obj('stay%d'%i,[PL('staym','#2f3c48',.45,.4)]);o.parent=b.root;b.cab.append((s,i,o))
def ropeway(root,k=2):
    """cable crane over the gorge: a line of about 915 m between two pylons"""
    S_=Soup();zt=495
    for s in(-1,1):
        x=s*457.5;z0=float(zg(x,0)[0])-3;tower(S_,x,z0,zt,16,5,16,5,14.,1.8)
    L=lambda t:(-457.5+915*t,0,zt-52*4*t*(1-t));t=np.linspace(0,1,41)
    for y in(-1.4,1.4):
        for a,b in zip(t,t[1:]):p,q=L(a),L(b);S_.tube((p[0],y,p[2]),(q[0],y,q[2]),.22,n=6,m=1)
    o=S_.obj('ropeway',[PL('pyl','#54687a',.5,.3),PL('staym','#2f3c48',.45,.4)]);o.parent=root;return lambda x:L((x+457.5)/915)
def traincar(S_,x,L=21.,nose=0,y0=0.):
    """one coach, m: 0 cream 1 blue-grey 2 glass 3 dark 4 roof"""
    W=3.0;z=.0;S_.box(x,y0,z+.55,L,2.6,.5,m=3);S_.box(x,y0,z+1.0,L,W,.95,m=0);S_.box(x,y0,z+1.95,L,W-.03,.16,m=1);S_.box(x,y0,z+2.1,L-.1,W-.12,.85,m=2);S_.box(x,y0,z+2.95,L,W,.45,m=0);S_.box(x,y0,z+3.4,L,W-.25,.28,m=4,taper=.86)
    for s in(-1,1):
        for i in range(9):S_.box(x-L/2+.2+i*(L-.4)/8,y0+s*(W/2-.035),z+2.1,.55,.07,.85,m=0)
    for q in(-L*.36,L*.36):
        for e in(-1.2,1.2):
            for s in(-1,1):S_.part(B.tube((x+q+e,y0+s*.78,.46),(x+q+e,y0+s*.92,.46),.46,n=14),3)
def tmats():return [PL('tcream','#f1ece0',.4),PL('tblue','#3f6482',.4),PL('tglass','#22343f',.12),PL('tdark','#262b30',.5),PL('troof','#b9c0c2',.5)]
def train(root,cars=9,face=1):
    """engine and coaches; the nose is at local x=0, the train lies behind it"""
    e=empty('train');S_=Soup();x=0;L=18.;S_.box(-L/2,0,.55,L,2.7,.5,m=3);S_.box(-L/2-.6,0,1.0,L-1.2,2.95,2.5,m=1);S_.box(-L/2-.6,0,1.8,L-1.18,2.98,.35,m=0);S_.box(-.75,0,1.0,1.3,2.8,1.25,m=1,taper=.93);S_.box(-1.0,0,2.25,.5,2.6,.85,m=2);S_.box(-L/2-.6,0,3.5,L-1.6,2.5,.25,m=4,taper=.9)
    for s in(-1,1):S_.ball(-.12,s*.85,1.7,.14,n=10,m=7,mat=5)
    for q in(-3,-5,-13,-15):
        for s in(-1,1):S_.part(B.tube((q,s*.78,.5),(q,s*.92,.5),.5,n=14),3)
    x=-L-.6
    for c in range(cars):traincar(S_,x-10.5);x-=21.7
    o=S_.obj('trainm',tmats()+[PL('tlamp','#fff2c4',.3,emit=3.)]);o.parent=e;e.parent=root;e.location=(0,0,DECK-.0);e.scale=(face,1,1);e['len']=-x;return e
def gorge(n,at=(0,0,0),rz=0.,state='done',trees=1.,fine=True,bench=1.,river=True,**k):
    """the whole valley moved so that the world point `at` is the local origin, turned by rz degrees (rz=90: the bridge runs towards the camera's back). returns root, Bridge"""
    R=empty('gorge');R.matrix_world=Matrix.Rotation(math.radians(rz),4,'Z')@Matrix.Translation(-V(at));bpy.context.view_layer.update();land(R,bench,trees,fine)
    if river:rivers(R,n)
    if state=='none':return R,None
    return R,Bridge(R,state,**k)
def lw(R,p):return R.matrix_world@V(p)
def day(elev=38,az=215,strength=5.2,fill=.80,rot=0.,air_=9000.,cloud=.5):
    """clear mountain morning: slate-blue sky, pale straw horizon"""
    D.AIR.update(D=air_,col='#b4c6cc',e=.80);q=D._world(fill);z=q.z;c=q.ramp(z,(0.,'#dfe2d6'),(.10,'#bccdd0'),(.30,'#7fa3b8'),(.75,'#41698a'));d=z.max(.03)+.14;u,v=q.x/d,q.y/d;w=q.noise(q.vec(u*.7+rot,v*.5,5.1),1.4,10,.6,.3);c=q.mix(w.ss(.55,.72)*cloud*z.ss(.02,.14),c,'#f7f4ea');D._wset(q,c,(.72,.74,.76,1));return D.sun(elev,az,strength,(1,.93,.80))
# =====================================================================  near rock: a cliff with real cracks
def _vor(U,W,cs,seed):
    """broken blocks: distance to the two nearest of jittered points, a random number and the offset inside the block"""
    u,w=U/cs[0],W/cs[1];i,j=np.floor(u),np.floor(w);b1=np.full(u.shape,9e9);b2=b1.copy();r=np.zeros_like(u);du=np.zeros_like(u);dw=np.zeros_like(u)
    for a in(-1,0,1):
        for b in(-1,0,1):
            z=np.zeros_like(i);px=i+a+.12+.76*I._hash(i+a,j+b,z,seed);pz=j+b+.12+.76*I._hash(i+a,j+b,z,seed+7);d=np.hypot(u-px,w-pz);h_=I._hash(i+a,j+b,z,seed+13);n=d<b1;b2=np.where(n,b1,np.minimum(b2,d));r=np.where(n,h_,r);du=np.where(n,u-px,du);dw=np.where(n,w-pz,dw);b1=np.where(n,d,b1)
    return b1,b2,r,du,dw
def polyd(X,Z,pts):
    """distance to a polyline"""
    d=np.full(X.shape,9e9)
    for (a,b),(c,e) in zip(pts,pts[1:]):t=np.clip(((X-a)*(c-a)+(Z-b)*(e-b))/((c-a)**2+(e-b)**2),0,1);d=np.minimum(d,np.hypot(X-a-t*(c-a),Z-b-t*(e-b)))
    return d
_SF={}
def surf(name='cliff'):
    """y of the rock face at (x,z), cracks left out"""
    x0,z0,st,Y=_SF[name];n=Y.shape;return lambda x,z:float(Y[max(0,min(n[0]-1,int(round((z-z0)/st)))),max(0,min(n[1]-1,int(round((x-x0)/st))))])
def cliff(x0,x1,z0,z1,y=0.,step=.022,seed=1,cs=(.52,.40),cracks=(),edge=None,amp=1.,slope=.10,close=.25,name='cliff',round_=1.):
    """rock wall that faces -y. cracks=[(points (x,z), width)]. edge: left end, where the wall turns back. shape key 'close' narrows the cracks"""
    nx,nz=int((x1-x0)/step)+1,int((z1-z0)/step)+1;X,Z=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(z0,z1,nz));wx=X+.13*fb(X*1.7,Z*1.7,o=5,s=seed);wz=Z+.13*fb(X*1.7+9,Z*1.7,o=5,s=seed+1);cs=(cs[0]*1.25,cs[1]*.8);u,w=wx*.94+wz*.34,wz*.94-wx*.34
    b1,b2,r,du,dw=_vor(u,w,cs,seed);k1,k2,q,eu,ew=_vor(u*1.04+3,w*.98,(cs[0]*.42,cs[1]*.36),seed+5);soft=S(fb(X*1.9,Z*1.9,o=3,s=seed+6),-.35,.25);g=(1-S(b2-b1,.0,.075))*(.35+.65*soft);g2=(1-S(k2-k1,.0,.09))*(1-soft)*.8;r2=(r*7.3)%1.
    D_=-(r-.5)*.20*amp+(du*(r2-.5)+dw*((r*3.1)%1-.5))*.20*amp-(q-.5)*.055*amp+(eu*((q*5.1)%1-.5)+ew*((q*9.7)%1-.5))*.06*amp+(g*.040+g2*.022)*amp+.09*fb(X*.9,Z*.9,o=5,s=seed+3)*amp+.018*fb(X*6,Z*6,o=5,s=seed+4);ck=np.maximum(g*.42,g2*.30);r=r*.6+q*.4
    def big(k):
        E=np.zeros_like(X);c=np.zeros_like(X)
        for pts,w in cracks:d=polyd(X+.05*fb(X*3,Z*3,o=4,s=seed+9),Z+.05*fb(X*3+4,Z*3,o=4,s=seed+8),pts);q=1-S(d,w*k*.62,w*k*1.1);E=np.maximum(E,q*.42);c=np.maximum(c,q)
        return E,c
    E,c=big(1.);Y=y+D_*(1-c*.7)+E+slope*(Z-z0)
    if edge is not None:e=edge+.16*fb(Z*1.3,Z*0+2.,o=4,s=seed+5);t=np.maximum(0,e-X);Y=Y+t**1.35*5.*round_
    _SF[name]=(x0,z0,step,Y-E+c*D_*.7);v=np.stack([X,Y,Z],-1).reshape(-1,3);o=fastmesh(name,v,gridf(nx,nz),rockm(),True,dict(ck=np.clip(np.maximum(ck,c),0,1).ravel(),tn=r.ravel()))
    if cracks:E2,c2=big(close);o.shape_key_add(name='Basis');k=o.shape_key_add(name='close');q=v.copy();q[:,1]=(Y-E+E2).ravel();k.data.foreach_set('co',q.astype(np.float32).ravel());k.value=0
    o['y0']=y;return o
def skey(o,name,ks):
    k=o.data.shape_keys.key_blocks[name]
    for f,v in ks:k.value=v;k.keyframe_insert('value',frame=int(f))
def ledge(x0=-3.4,x1=4.,y0=-5.,y1=2.6,step=.05,seed=3,drop=None,rubble=1.,name='ledge'):
    """rough ochre ground; drop(x,y) -> metres over the edge (positive = falls away)"""
    nx,ny=int((x1-x0)/step)+1,int((y1-y0)/step)+1;X,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny));Z=.035*fb(X*.8,Y*.8,o=5,s=seed)+.012*fb(X*5,Y*5,o=4,s=seed+1)
    if drop:e=np.maximum(0,drop(X,Y)+.18*fb(X*1.1,Y*1.1,o=4,s=seed+2));Z=Z-e**1.25*3.
    Z=Z-.02;o=fastmesh(name,np.stack([X,Y,Z],-1).reshape(-1,3),gridf(nx,ny),dirtm(),True);r=random.Random(seed);st=B.stones(5,seed+4,B.ground('chpeb',('#7a5a36','#a88252','#d6b888'),3.,.6,.02),.5);pt=[]
    for i in range(int(230*rubble)):
        x,y=r.uniform(x0,x1),r.uniform(y0,y1)
        if not drop or drop(x,y)<-.15:pt.append((x,y,.0))
    B.scatter(st,pt,'rub%d'%seed,.03,.16,seed);return o
def grass(pts,seed=4):B.scatter(D.drytufts(4,seed),pts,'gr%d'%seed,.6,1.3,seed)
# =====================================================================  the stitch
def strandm(name='strand',c=('#6f7b85','#b9c4cb','#eef3f5')):
    """steel rope of twisted wires; value 'sl' slides it along, 'front' = visible up to here"""
    if name in B._M:return B._M[name]
    s=Sh(name);u=s.attr('u');a=s.attr('a');sl=s.val('sl',0.);f=s.val('front',999.);w=((u-sl)*9.+a*3.).fr();t=(w-.5).abs()*2.;c_=s.ramp(t,(.0,c[2]),(.55,c[1]),(.95,c[0]));mk=(((u-sl)*1.6).fr()).lt(.10);c_=s.mix(mk,c_,ORG);s.set(Base_Color=c_,Roughness=.32,Metallic=.55,Alpha=u.lt(f));s.bump((1.-t*t),.9,.006);return s.done()
def strand(name,pts,r,mat=None,n=16):
    p=[tuple(q) for q in pts];o=sweep(name,p,[r]*len(p),mat or strandm(),n);a=o.data.attributes.new('a','FLOAT','POINT');a.data.foreach_set('value',np.tile(np.arange(n)/n,len(p)).astype(np.float32));return o
def plate(x,y,z,s=.13,rot=(0,0,0),parent=None,col=ORG):
    """anchor plate with a nut, faces -y"""
    k=K();k.add(B.box(0,0,-s/2,s,.025,s),PL('plo'+col,col,.45));k.add(B.tube((0,-.012,0),(0,-.05,0),s*.30,n=6),PL('nut','#c4ccd2',.3,.7));k.add(B.tube((0,-.05,0),(0,-.075,0),s*.17,n=14),PL('nut','#c4ccd2',.3,.7));o=k.build('plate');o.location=(x,y,z);o.rotation_euler=rot
    b=o.modifiers.new('b','BEVEL');b.width=.004
    if parent:o.parent=parent
    return o
class Stitch:
    """a cable sewn over a crack. st=[((xl,zl),(xr,zr)),...] holes in order; feed = points before the first hole. yf(x,z) = rock surface. front moves by run(), each stitch tightens behind it"""
    def __init__(s,st,feed,yf,r=.024,loose=.20,tight=.035,plates=True,tail=.5):
        def path(lo):
            P=[V(p) for p in feed[:-1]]+[V(feed[-1])];mk=[]
            for j,(a,b) in enumerate(st):
                A=V((a[0],yf(*a)-.012,a[1]));C=V((b[0],yf(*b)-.012,b[1]));ou=loose if lo is None else (loose if lo!=j else tight);L=(C-A).length
                P+=[A+V((0,.10,0)),A+V((0,-.03,0)),A.lerp(C,.25)+V((0,-ou*.8,0)),A.lerp(C,.5)+V((0,-ou,-.06*ou/.2)),A.lerp(C,.75)+V((0,-ou*.8,0)),C+V((0,-.03,0)),C+V((0,.10,0))]
                if j<len(st)-1:n_=V((st[j+1][0][0],0,st[j+1][0][1]));P+=[C+V((0,.62,0)),V((n_.x,C.y+.62,n_.z))]
            return smooth(P,7)
        p0=path(None);s.o=strand('stitch',p0,r);s.p=np.array([tuple(q) for q in p0]);s.u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.p,axis=0),axis=1))];o=s.o;o.shape_key_add(name='Basis');s.keys=[]
        for j in range(len(st)):q=strand('tmp',path(j),r);c=np.empty(len(q.data.vertices)*3,np.float32);q.data.vertices.foreach_get('co',c);bpy.data.objects.remove(q);k=o.shape_key_add(name='t%d'%j);k.data.foreach_set('co',c);k.value=0;s.keys.append(k)
        nf=len(feed);pp=7;s.end=[s.u[min(len(s.u)-1,(nf+j*9+7)*pp)] for j in range(len(st))];s.beg=[s.u[min(len(s.u)-1,(nf+j*9)*pp)] for j in range(len(st))];s.L=s.u[-1]
        if plates:
            for a,b in st:
                for q in(a,b):plate(q[0],yf(*q)-.015,q[1],.10)
        k=K();k.add(B.lathe(0,0,[(r*1.05,-.03),(r*1.5,0),(r*1.45,.12),(r*.9,.22),(.002,.32)],18),PL('needle','#e8edf0',.18,.85));s.n=k.build('needle',True);s.n.rotation_mode='QUATERNION'
    def run(s,ks,n,slide=True):
        """ks=[(frame, metres of the front)]"""
        f_=np.array([k[0] for k in ks],float);v_=np.array([k[1] for k in ks],float);m=s.o.data.materials[0]
        for f in range(1,n+2):
            q=float(np.interp(f,f_,v_));keyval(m,'front',[(f,q)],False);keyval(m,'sl',[(f,q)],False);i=min(len(s.u)-2,int(np.searchsorted(s.u,q)));a=V([float(np.interp(q,s.u,s.p[:,c])) for c in range(3)]);b=V([float(np.interp(q+.05,s.u,s.p[:,c])) for c in range(3)]);d=(b-a)
            if d.length<1e-4:d=V(s.p[-1]-s.p[-3])
            s.n.location=a;s.n.rotation_quaternion=d.to_track_quat('Z','Y');s.n.keyframe_insert('location',frame=f);s.n.keyframe_insert('rotation_quaternion',frame=f)
            for j,k in enumerate(s.keys):k.value=S01((q-s.end[j]-.02)/.5);k.keyframe_insert('value',frame=f)
        for t in('front','sl'):keyval(m,t,[],True)
# =====================================================================  the cut-away: rock in loose blocks
def _clip(P,a,b,c):
    """keep the part of polygon P with a*x+b*z<=c"""
    o=[]
    for p,q in zip(P,P[1:]+P[:1]):
        d,e=a*p[0]+b*p[1]-c,a*q[0]+b*q[1]-c
        if d<=0:o.append(p)
        if d*e<0:t=d/(d-e);o.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
    return o
class Blocks:
    """a cut face made of separate blocks (faces -y at y). top = list of (x,z) points from left to right; blocks can move apart (gap) or close up"""
    def __init__(s,x0,x1,z0,top,cs=(.62,.5),seed=1,y=0.,dep=.55,shear=.35,gap=.05,holes=(),back=True):
        r=random.Random(seed);s.o=[];tz=lambda x:float(np.interp(x,[p[0] for p in top],[p[1] for p in top]));s.top=tz;zm=max(p[1] for p in top);pts=[]
        for j in range(-7,int((zm-z0)/cs[1])+7):
            for i in range(-2,int((x1-x0)/cs[0])+3):z=z0+(j+.5+r.uniform(-.47,.47)+.34*math.sin(i*1.3+seed))*cs[1]*.92+.30*(i-3)*cs[0]*.5;pts.append((x0+(i+.5+r.uniform(-.47,.47)+(j%2)*.5)*cs[0]-.0*z,z))
        for i,c in enumerate(pts):
            q_=3*max(cs);P=[(c[0]-q_,c[1]-q_),(c[0]+q_,c[1]-q_),(c[0]+q_,c[1]+q_),(c[0]-q_,c[1]+q_)]
            for j,q in enumerate(pts):
                if i!=j and math.hypot(q[0]-c[0],q[1]-c[1])<3.2*max(cs):a,b=q[0]-c[0],q[1]-c[1];P=_clip(P,a,b,a*(c[0]+q[0])/2+b*(c[1]+q[1])/2)
                if len(P)<3:break
            if len(P)<3:continue
            P=_clip(P,1,0,x1);P=_clip(P,-1,0,-x0) if P else P;P=_clip(P,0,-1,-z0) if P else P
            for (a,b),(c2,d) in zip(top,top[1:]):
                if len(P)>=3 and len(top)==2 or (len(P)>=3 and a<=c[0]<=c2):nx,nz=-(d-b),(c2-a);P=_clip(P,nx,nz,nx*a+nz*b)
            if len(P)<3:continue
            A=abs(sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(P,P[1:]+P[:1])))/2
            if A<.012:continue
            m=(sum(p[0] for p in P)/len(P),sum(p[1] for p in P)/len(P));k=len(P);j=r.uniform(-.035,.035);v=[(p[0]-m[0],0,p[1]-m[1]) for p in P]+[(p[0]-m[0],dep,p[1]-m[1]) for p in P];f=[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(a,k+a,k+(a+1)%k,(a+1)%k) for a in range(k)];o=B.mesh('blk',v,f,rockm());at=o.data.attributes.new('tn','FLOAT','POINT');at.data.foreach_set('value',np.full(2*k,r.random(),np.float32));b=o.modifiers.new('b','BEVEL');b.width=.022;b.segments=2;o.location=(m[0],y+j,m[1]);s.o.append((o,V((m[0],y+j,m[1])),r.uniform(-1,1)))
        if back:B.mesh('bk',[(x0-.5,y+dep*.9,z0-.5),(x1+.5,y+dep*.9,z0-.5)]+[(p[0]+(.5 if p is top[-1] else -.5 if p is top[0] else 0),y+dep*.9,p[1]-.06) for p in reversed(top)],[tuple(range(2+len(top)))],PL('voidm','#1a120b',1.))
        s.y=y;s.dep=dep
    def spread(s,g,c0=(0,0),turn=.05,ks=None):
        """ks=[(frame, gap)]: every block shrinks from its neighbours and drifts away from c0"""
        for f,k in ks:
            for o,c,r in s.o:o.location=c+V(((c.x-c0[0])*k*.55,0,(c.z-c0[1])*k*.55));o.scale=(1-k*1.0,1,1-k*1.0);o.rotation_euler=(0,r*k*turn*20*.05,0);[o.keyframe_insert(q,frame=int(f)) for q in('location','scale','rotation_euler')]
def groundstrip(x0,x1,top,y0,y1,mat=None,k=60,g=8,seed=3):
    """the land surface behind a cut face"""
    X,Y=np.meshgrid(np.linspace(x0,x1,k*3),np.linspace(y0,y1,k));Z=np.interp(X,[p[0] for p in top],[p[1] for p in top])+S(Y,y0,y0+.4)*(.03*fb(X,Y,o=4,s=seed)+.012*fb(X*5,Y*5,o=3,s=seed));return fastmesh('strip',np.stack([X,Y,Z],-1).reshape(-1,3),gridf(k*3,k),mat or dirtm(),True)
def slurrym():
    """grey cement that runs down: value 'front' = how far (metres below its start) it has come"""
    if 'slur' in B._M:return B._M['slur']
    s=Sh('slur');p=s.pos();u=s.attr('u');n=s.noise(p,2.2,4,.6);f=s.val('front',0.);c=s.ramp(s.noise(p,7,5,.6),(.3,'#a3a8a8'),(.7,'#dfe3e0'));s.set(Base_Color=c,Roughness=.35,Alpha=(u+(n-.5)*.9).lt(f),Emission_Color='#c9cfcc',Emission_Strength=.12);return s.done()
# =====================================================================  machines
YEL='#d9b24a'
class Digger:
    """tracked excavator, faces +x. pose(frame, slew, boom, stick, bucket) in degrees; boom up from level, stick and bucket as absolute angles"""
    def __init__(d,loc=(0,0,0),rz=0,parent=None,s=1.):
        d.R=empty('digger');d.R.location=loc;d.R.rotation_euler=(0,0,math.radians(rz));d.R.scale=(s,)*3
        if parent:d.R.parent=parent
        M_=[PL('exy',YEL,.45),PL('exd','#2e3338',.6),PL('exg','#31505e',.12),PL('exs','#8d979e',.35,.6)];S_=Soup()
        for y in(-1.15,1.15):
            S_.box(0,y,.12,3.0,.58,.66,m=1)
            for x in(-1.5,1.5):S_.part(B.tube((x,y-.29,.45),(x,y+.29,.45),.40,n=18),1)
            for i in range(12):S_.box(-1.65+i*.3,y,.83,.16,.60,.05,m=1);S_.box(-1.65+i*.3,y,.03,.16,.60,.05,m=1)
        S_.box(0,0,.45,1.6,2.0,.4,m=1);S_.obj('extr',M_,parent=d.R);d.S=empty('slew');d.S.parent=d.R;d.S.location=(0,0,.92);S_=Soup();S_.part(B.lathe(0,0,[(.7,-.1),(.7,.1)],20),1);S_.box(-.35,0,.1,3.3,2.4,.25,m=1);S_.box(-1.15,-.35,.35,1.9,1.7,1.15,m=0,taper=.95);S_.box(-1.9,0,.35,.55,2.4,1.05,m=0,taper=.95);S_.box(.45,.72,.35,1.5,.95,.55,m=0);S_.box(.45,.72,.9,1.42,.90,.95,m=2);S_.box(.45,.72,1.85,1.56,1.0,.10,m=0)
        for x in(-.27,1.17):
            for y in(.27,1.17):S_.box(x,y,.9,.09,.09,.96,m=0)
        S_.tube((-1.4,-.7,1.4),(-1.4,-.7,1.95),.07,m=1);S_.obj('exho',M_,parent=d.S)
        def link(par,loc):e=empty('lk');e.parent=par;e.location=loc;return e
        d.B=link(d.S,(.75,-.25,.75));S_=Soup();S_.beams([(0,0,0),(2.5,0,.75)],[(2.55,0,.75),(4.8,0,0)],.42,.55,0,up=(0,1,0));S_.part(B.tube((2.5,-.24,.7),(2.5,.24,.7),.26,n=14),1);S_.tube((.9,0,-.25),(2.3,0,.45),.09,m=3);S_.tube((2.2,0,1.05),(4.5,0,.55),.08,m=3);S_.obj('exbo',M_,parent=d.B)
        d.T=link(d.B,(4.8,0,0));S_=Soup();S_.beams([(-.5,0,.05)],[(2.5,0,0)],.36,.42,0,up=(0,1,0));S_.part(B.tube((0,-.25,0),(0,.25,0),.18,n=12),1);S_.tube((.1,0,.32),(2.2,0,.24),.07,m=3);S_.obj('exst',M_,parent=d.T);d.K=link(d.T,(2.5,0,0));S_=Soup();a=np.linspace(-.5,2.2,9);W=.55
        q=[(.10+.62*math.sin(t),.62*(1-math.cos(t))*-1+.1) for t in a];v=[(p[0]*1.25,y,p[1]*1.05) for y in(-W,W) for p in q];f=[(i,i+1,10+i,9+i) for i in range(8)]+[tuple(range(9)),tuple(range(17,8,-1))];S_.part((v,f),0)
        for y in(-.42,-.14,.14,.42):e=q[-1];S_.beams([(e[0]*1.25,y,e[1]*1.05)],[(e[0]*1.25-.22,y,e[1]*1.05-.10)],.10,.09,3)
        S_.obj('exbu',M_,parent=d.K)
    def pose(d,f,slew=0,boom=35,stick=-75,bucket=-60):
        for o,r in((d.S,(0,0,math.radians(slew))),(d.B,(0,-math.radians(boom),0)),(d.T,(0,-math.radians(stick-boom),0)),(d.K,(0,-math.radians(bucket-stick),0))):o.rotation_euler=r;o.keyframe_insert('rotation_euler',frame=int(f))
    def run(d,ks):
        """ks=[(frame,slew,boom,stick,bucket)] eased"""
        for a,b in zip(ks,ks[1:]):
            for f in range(int(a[0]),int(b[0])+1,1):u=S01((f-a[0])/max(1,b[0]-a[0]));d.pose(f,*[a[j]+(b[j]-a[j])*u for j in(1,2,3,4)])
def rockdrill(L=1.1):
    """hand-held rock drill along +y (into the rock): two handles, a hose, a turning steel. origin at the grip; returns root, steel"""
    R=empty('drill');k=K();y=PL('exy',YEL,.45);d=PL('exd','#2e3338',.6);m=PL('exs','#8d979e',.35,.6);k.add(B.tube((0,-.05,0),(0,.34,0),.062,n=18),y);k.add(B.tube((0,.34,0),(0,.44,0),.045,n=16),m);k.add(B.tube((0,-.10,0),(0,-.05,0),.052,n=16),d);k.add(B.tube((-.17,.0,0),(.17,.0,0),.017,n=10),d)
    for x in(-.14,.14):k.add(B.tube((x-.055,.0,0),(x+.055,.0,0),.025,n=10),d)
    k.add(B.box(0,.14,.05,.07,.16,.05),d);o=k.build('drb',True);o.data.set_sharp_from_angle(angle=.6);o.parent=R;k=K();k.add(B.tube((0,.42,0),(0,.42+L,0),.019,n=6),m);k.add(B.tube((0,.40+L,0),(0,.46+L,0),.034,.028,n=8),m);s=k.build('drs');s.parent=R;return R,s
def stressjack(s=1.):
    """hollow jack that pulls a cable tight; axis along -y, sits on the plate at the origin"""
    R=empty('sj');k=K();k.add(B.tube((0,0,0),(0,-.10,0),.085*s,n=20),PL('exs','#8d979e',.35,.6));k.add(B.tube((0,-.10,0),(0,-.40,0),.105*s,n=26),PL('jkb','#3f6482',.35));k.add(B.tube((0,-.40,0),(0,-.44,0),.112*s,n=26),PL('exd','#2e3338',.6));k.add(B.tube((0,-.22,.10*s),(0,-.22,.16*s),.018,n=8),PL('brs','#c9a048',.3,.8));o=k.build('sjb',True);o.data.set_sharp_from_angle(angle=.6);o.parent=R;k=K();k.add(B.tube((0,-.30,0),(0,-.56,0),.070*s,n=20),PL('chr','#e2e8ea',.12,.95));k.add(B.tube((0,-.56,0),(0,-.62,0),.088*s,n=20),PL('exs','#8d979e',.35,.6));p=k.build('sjp',True);p.data.set_sharp_from_angle(angle=.6);p.parent=R;return R,p
def cagebars(w,d,h_,s=.45,r=.035,m=None):
    """reinforcing steel: a box of bars, base centre at the origin"""
    S_=Soup()
    for x in np.arange(-w/2,w/2+.01,s):
        for y in(-d/2,d/2):S_.tube((x,y,0),(x,y,h_+.25),r,n=6)
    for y in np.arange(-d/2+s,d/2-.01,s):
        for x in(-w/2,w/2):S_.tube((x,y,0),(x,y,h_+.25),r,n=6)
    for z in np.arange(.2,h_,s*.8):
        for y in(-d/2,d/2):S_.tube((-w/2-.1,y,z),(w/2+.1,y,z),r*.9,n=6)
        for x in(-w/2,w/2):S_.tube((x,-d/2-.1,z),(x,d/2+.1,z),r*.9,n=6)
    return S_.obj('cage',m or B.ground('rebar',('#6d4a38','#94664a','#b98a66'),2.,.3,.01))
def segment(L=9.,near=True):
    """one steel box of the arch, along x, centred: plates, stiffeners, bolts at the ends, two lifting eyes"""
    S_=Soup();a=1.9;S_.box(0,0,-a/2,L,a,a,m=0)
    for x in np.linspace(-L/2+.25,L/2-.25,7):
        for s in(-1,1):S_.box(x,s*(a/2+.05),-a/2,.10,.10,a,m=0)
        S_.box(x,0,a/2,.10,a+.2,.09,m=0)
    for e in(-1,1):
        S_.box(e*(L/2-.03),0,-a/2-.14,.10,a+.28,a+.28,m=0)
        for z in np.linspace(-.8,.8,6):
            for s in(-1,1):S_.part(B.tube((e*(L/2-.5),s*(a/2),z),(e*(L/2-.5),s*(a/2+.05),z),.05,n=8),1);S_.part(B.tube((e*(L/2-.8),s*(a/2),z),(e*(L/2-.8),s*(a/2+.05),z),.05,n=8),1)
        S_.part(HW.ring((e*L*.3,0,a/2+.28),.22,.06),2)
    return S_.obj('segment',[steel(),dsteel(),PL('eye','#5d7488',.45)])
def slings(L,h_=4.,z=.95):
    S_=Soup()
    for e in(-1,1):S_.tube((e*L*.3,0,z+.25),(0,0,z+h_),.045,n=6)
    S_.part(HW.ring((0,0,z+h_+.2),.26,.07));S_.box(0,0,z+h_+.45,.5,.4,.7);return S_.obj('sling',PL('staym','#2f3c48',.45,.4))
# =====================================================================  things for the explanations
def eiffel(a=.55):
    """330 m, base 125 m, half transparent"""
    m=PL('ghostt','#8a6a4a',.7);m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=a;HW.blended(m) if a<.9 else None;S_=Soup();W=lambda z:62.5*math.exp(-z/92.)+2.2 if z<276 else 5.5*(1-(z-276)/60)+.3;zs=[0,18,36,57,75,95,115,135,155,175,195,215,235,255,276]
    lw_=lambda z:max(2.2,12.5*math.exp(-z/75.))
    for a_,b in zip(zs,zs[1:]):
        for sx in(-1,1):
            for sy in(-1,1):
                q=lambda z,i,j:(sx*(W(z)-i*lw_(z)*2*(z<195)-i*W(z)*(z>=195)),sy*(W(z)-j*lw_(z)*2*(z<195)-j*W(z)*(z>=195)),z)
                for i,j in((0,0),(1,0),(0,1),(1,1)):S_.beams([q(a_,i,j)],[q(b,i,j)],2.6,2.6,0)
                for (i,j),(k,l) in(((0,0),(1,0)),((0,0),(0,1)),((1,0),(1,1)),((0,1),(1,1))):S_.beams([q(a_,i,j),q(a_,k,l)],[q(b,k,l),q(b,i,j)],1.2,1.2,0)
    for z,h_ in((57,6),(115,5),(276,5)):w=W(z)*2+5;S_.box(0,0,z-h_/2,w,w,h_)
    for s in range(4):
        t=np.linspace(0,math.pi,17);R=37.;p=[(math.cos(x)*R,-W(20)+3,8+math.sin(x)*36) for x in t];M_=Matrix.Rotation(s*math.pi/2,3,'Z')
        for x,y in zip(p,p[1:]):S_.beams([tuple(M_@V(x))],[tuple(M_@V(y))],1.6,2.4,0)
    S_.tube((0,0,276),(0,0,312),3.4,1.6,n=8);S_.tube((0,0,300),(0,0,330),1.0,.35,n=8);return S_.obj('tower',[m])
def flats13():
    """thirteen storeys, 40 m high"""
    S_=Soup();hh=40/13
    for i in range(13):
        z=i*hh;S_.box(0,0,z,13,10,hh-.22,m=0);S_.box(0,0,z+hh-.22,13.4,10.4,.22,m=1)
        for x in(-4.8,-1.6,1.6,4.8):S_.box(x,-5.02,z+.8,1.6,.08,1.45,m=2);S_.box(x,-5.05,z+.72,1.8,.12,.09,m=1)
        for x in(-4.8,1.6):S_.box(x+1.6,-5.55,z+.02,4.6,1.1,.12,m=1);S_.box(x+1.6,-6.08,z+.1,4.6,.06,.78,m=3)
        for y in(-2.8,0,2.8):S_.box(6.52,y,z+.8,.08,1.5,1.45,m=2);S_.box(-6.52,y,z+.8,.08,1.5,1.45,m=2)
    S_.box(0,0,39.9,13.4,10.4,.5,m=1);S_.box(2,1,40.4,4,3,2.2,m=0);return S_.obj('flats13',[PL('fl0','#dcd3bd',.8),PL('fl1','#f1ede0',.8),PL('fl2','#38505c',.2),PL('fl3','#5d7f6c',.7)])
def gorgemodel(s=1/560.):
    """the valley as a model for the table: returns the land and the paper bridge"""
    nx,ny=150,110;X,Y=np.meshgrid(np.linspace(-430,430,nx),np.linspace(-300,300,ny));Z,w=zg(X,Y,.0);Z=np.clip(Z,0,392)+np.clip(Z-392,0,400)*.12;v=np.stack([X*s,Y*s,Z*s],-1).reshape(-1,3);o=fastmesh('gmod',v,gridf(nx,ny),B.ground('modm',('#9aa87c','#c3b98c','#e2d6b2'),9.,.2,.003),True);k=K();c=PL('modc','#efe7d2',.9);wx,wy=430*s,300*s
    for a,b,q in((np.arange(nx),0,-1),(np.arange(nx),ny-1,1)):
        i=(b*nx+a);p=v[i];V_=[tuple(x) for x in p]+[(x[0],x[1],-.05) for x in p];m=len(p);k.add((V_,[(j,j+1,m+j+1,m+j)[::q] for j in range(m-1)]),c)
    for a,q in((0,1),(nx-1,-1)):
        i=np.arange(ny)*nx+a;p=v[i];V_=[tuple(x) for x in p]+[(x[0],x[1],-.05) for x in p];m=len(p);k.add((V_,[(j,j+1,m+j+1,m+j)[::q] for j in range(m-1)]),c)
    k.add(B.box(0,0,-.09,2*wx+.08,2*wy+.08,.05),M.wood());b=k.build('gmbase');b.parent=o;rv=B.mesh('gmr',*B.box(0,0,0,70*s,2*wy,.004),PL('modr','#7ba08a',.3));rv.parent=o;S_=Soup();t=np.linspace(-HALF,HALF,25)
    for y in(-9,9):S_.beams([(x*s,y*s,float(ax_(x))*s) for x in t[:-1]],[(x*s,y*s,float(ax_(x))*s) for x in t[1:]],.012,.016,0,up=(0,1,0))
    for x in np.linspace(-HALF,HALF,11):S_.beams([(x*s,0,float(ax_(x))*s)],[(x*s,0,DECK*s)],.022,.007,0)
    S_.box(30*s,0,(DECK-5)*s,860*s,.034,.010);return o,S_.obj('gmbr',PL('paper','#f7f4ea',.8))
def notebook(kind='rock',s=1.):
    """open field book, lies flat, 30 x 21 cm; pencil drawing of rock"""
    k=K();c=PL('nbc','#35523f',.7);p=PL('nbp','#f3ecd8',.9);i_=PL('nbi','#3a3230',.9);o_=PL('nbo',ORG,.8);k.add(B.box(0,0,0,.32,.225,.008),c)
    for x in(-1,1):k.add(B.box(x*.077,0,.008,.148,.21,.006),p)
    L=lambda a,b,m=i_,w=.0022:k.add(B.box(0,0,0,1,1,1),m) if 0 else k.add(_ln(a,b,w),m)
    r=random.Random(4)
    if kind=='layers':
        for j in range(6):z=-.08+j*.032;L((-.14,z),(-.015,z+.008));L((.015,z),(.14,z+.008))
    else:
        for x0 in(-.145,.012):
            for j in range(8):a=(x0+r.uniform(.0,.09),r.uniform(-.09,.05));b=(a[0]+r.uniform(-.03,.045),a[1]+r.uniform(.02,.05));L(a,b)
        L((-.13,-.07),(-.03,.08),o_,.004);L((.03,-.05),(.13,.05),o_,.004)
    o=k.build('note');o.scale=(s,)*3;return o
def _ln(a,b,w,z=.0146):
    d=V((b[0]-a[0],b[1]-a[1],0));q=V((-d.y,d.x,0)).normalized()*w/2;A,C=V((*a,z)),V((*b,z));return [tuple(A-q),tuple(C-q),tuple(C+q),tuple(A+q)],[(0,1,2,3)]
def sketchboard(kind='layers',w=.62,h_=.80,n=None):
    """drawing board that faces -y, centre at the origin. 'layers': neat even beds of rock. 'plan': a stepped slope; returns board, the orange line (key its x scale)"""
    k=K();k.add(B.box(0,.012,-h_/2-.02,w+.04,.02,h_+.04),M.wood('bd','#8a6540'));k.add(B.box(0,0,-h_/2,w,.004,h_),PL('nbp','#f3ecd8',.9));i_=PL('nbi','#3a3230',.9);cs=[PL('lay%d'%i,c,.9) for i,c in enumerate(('#c9a66b','#dcc28e','#b98f55','#e4d2a6'))];ln=lambda a,b,wd,m,y=-.004:k.add(([(p[0],y,p[1]) for p in _ln(a,b,wd,0)[0]],[(0,1,2,3)]),m);o2=None
    if kind=='layers':
        for j in range(7):
            z0=-h_/2+.06+j*(h_-.12)/7;z1=z0+(h_-.12)/7;f=lambda x,z:(x,-.003,z+.05*x);k.add(([f(-w/2+.05,z0),f(w/2-.05,z0),f(w/2-.05,z1),f(-w/2+.05,z1)],[(0,1,2,3)]),cs[j%4]);ln((-w/2+.05,z0-.05*(w/2-.05)),(w/2-.05,z0+.05*(w/2-.05)),.006,i_)
    else:
        P=[(-w/2+.05,h_/2-.12)];x,z=P[0]
        for j in range(5):P+=[(x+.10,z),(x+.10,z-.11)];x+=.10;z-=.11
        ln((-w/2+.05,h_/2-.05),(w/2-.05,-h_/2+.10),.004,i_);q=K();om=PL('nbo',ORG,.8);o2=[]
        for a,b in zip(P,P[1:]):d=V((b[0]-a[0],0,b[1]-a[1]));u=B.mesh('pl',*B.box(d.length/2,0,-.006,d.length+.012,.004,.012),om);u.location=(a[0],-.008,a[1]);u.rotation_euler=(0,-math.atan2(d.z,d.x),0);o2.append(u)
    o=k.build('board')
    if o2:
        for u in o2:u.parent=o
    return (o,o2) if o2 else o
def tablet(s=1.):
    """a screen with a calm green line that moves (value 't')"""
    k=K();k.add(B.box(0,.006,-.10,.27,.012,.20),PL('exd','#2e3338',.6));o=k.build('tab')
    q=Sh('screen');c=q.node('ShaderNodeTexCoord');x,y,z=q.xyz(c.outputs['Object']);t=q.val('t',0.);w=((x*60.+t).sin()*.010+(x*23.+t*.6).sin()*.006);ln=(z-w).abs().ss(.0042,.0022);g=((x*28.).fr()).lt(.05).max(((z*28.).fr()).lt(.05));cl=q.mix(g*.35,'#10252b','#2c5560');cl=q.mix(ln,cl,'#7fe0a0');q.set(Base_Color=(0,0,0,1),Emission_Color=cl,Emission_Strength=1.3,Roughness=.4);m=q.done();m['air']=1;p=B.mesh('scr',[(-.125,-.001,-.09),(.125,-.001,-.09),(.125,-.001,.09),(-.125,-.001,.09)],[(0,1,2,3)],m);p.parent=o;o.scale=(s,)*3;return o,m
def sensor():
    """small grey box with a green light and a cable; back on y=0, faces -y"""
    k=K();k.add(B.box(0,-.05,-.09,.15,.10,.18),PL('senb','#e6e8e4',.5));k.add(B.box(0,-.01,-.12,.20,.02,.24),PL('sens','#4a5a68',.5));k.add(B.tube((0,-.05,-.09),(0,-.05,-.30),.010,n=8),PL('exd','#2e3338',.6));k.add(B.ball(.045,-.102,.055,.012,n=10,m=8),PL('grl','#46e08a',.3,emit=2.5));o=k.build('sensor');b=o.modifiers.new('b','BEVEL');b.width=.006;return o
def windmeter(n,turns=9):
    """three-cup wind gauge on a pole 2.1 m high, with a vane"""
    R=empty('wm');k=K();m=PL('wmm','#d9dedf',.35,.4);k.add(B.tube((0,0,0),(0,0,2.0),.022,n=10),m);k.add(B.tube((-.32,0,1.80),(.32,0,1.80),.013,n=8),m);k.add(B.box(.38,0,1.70,.16,.01,.20),PL('eye',ORG,.45));o=k.build('wmp');o.parent=R;k=K()
    for i in range(3):a=i*TAU/3;c,s=math.cos(a),math.sin(a);k.add(B.tube((0,0,0),(c*.20,s*.20,0),.009,n=6),m);k.add(B.ball(c*.23,s*.23,0,.065,n=12,m=8),PL('cup','#f1ede0',.5))
    q=k.build('cups',True);q.parent=R;q.location=(0,0,2.03);key(q,1,rot=(0,0,0));key(q,n+1,rot=(0,0,TAU*turns*n/60));D.linear(q);return R
def bigpine(h_=6.,seed=1):
    """near pine with many needles' clumps; origin at the foot"""
    r=random.Random(seed);k=K();k.add(B.tube((0,0,-.3),(0,0,h_*.96),h_*.022,h_*.004,9),PL('bark','#5a4030',.95));g=[PL('pn%d'%i,c,.9) for i,c in enumerate(('#24482f','#32603d','#4d7844'))];m=int(h_*2.6)
    for i in range(m):
        z=h_*(.20+.78*i/m);R=(1-i/m)**.8*h_*.23+.10;nb=int(8+8*(1-i/m))
        for j in range(nb):
            a=r.uniform(0,TAU);L=R*r.uniform(.75,1.1);d=V((math.cos(a),math.sin(a),-.12));sd=V((-math.sin(a),math.cos(a),0));b=V((0,0,z))
            for q in(.45,.75,1.):c=b+d*L*q+V((0,0,-.10*L*q*q));w=L*.17*(1.25-q*.5);k.add(([tuple(c-d*w*1.2),tuple(c+sd*w),tuple(c+d*w*1.5+V((0,0,-w*.2))),tuple(c-sd*w),tuple(c+V((0,0,w*.7)))],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)]),g[(i+j)%3])
    return k.build('bpine')
def clothtear(w=.9,h_=.6):
    """thick canvas with a tear; shape key 'shut' pulls the lips together"""
    nx,ny=120,80;X,Y=np.meshgrid(np.linspace(-w/2,w/2,nx),np.linspace(-h_/2,h_/2,ny));c=.02*np.sin(X*9)+.0;L=.36
    def f(k):
        g=.050*k*np.clip(1-(X/L)**2,0,1);d=Y-c;s=np.where(d>=0,1,-1);return X,-(.012*np.sin(X*7+Y*5)+.018*k*np.exp(-np.abs(d)/.05)*np.clip(1-(X/L)**2,0,1)),Y+s*g*np.exp(-np.abs(d)/.10)
    a=np.stack(f(1.),-1).reshape(-1,3);b=np.stack(f(.06),-1).reshape(-1,3);F=gridf(nx,ny);j=np.abs((Y-c).reshape(-1));mid=[i for i,q in enumerate(F) if ((Y-c).ravel()[q].min()<0<(Y-c).ravel()[q].max()) and abs(X.ravel()[q].mean())<L];F=np.delete(F,mid,0);s=Sh('canvas');q=s.pos();o=fastmesh('canvas',a,F,B.ground('canv',('#4d6d5c','#648572','#7d9c88'),30.,.5,.002),True);o.shape_key_add(name='Basis');k=o.shape_key_add(name='shut');k.data.foreach_set('co',b.astype(np.float32).ravel());k.value=0;return o
