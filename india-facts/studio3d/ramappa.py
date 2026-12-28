"""Ramappa temple, Palampet: every model for the film. 1 unit = 1 m, ground z=0, the temple's front looks to -y, x to the right.
Sizes from episodes/telangana-03-ramappa/research.md: platform 42 x 38 x 2, roof line 10, finial 19.7, sand bed 3 deep with a stone border.
The cut-away is made in the materials (cutmat): everything in front of the plane y = CUT is clear, and the cut stone shows a flat colour."""
import sys,os,math,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,people as H,dholavira as D,temple as T
from lib import V
from mathutils import Matrix
from dholavira import K,Sh,N,keyval,fastmesh,gridf,fb,sweep,smooth,TAU,key,act,lean,reach,local,kneel,squat,both,hold,Rx,Ry,Rz,S01,run
# =====================================================================  colours
RED=('#74301f','#a9523a','#d68a66');PLA=('#7a4336','#a86c58','#cf9c84');BRICK=('#bd6f45','#dc9a68','#f3c799');GOLD=('#a8701a','#cf942e','#f0c462');CLAY=('#36231c','#5a3b2e','#805844')
def red():return D.masonry('redst',RED,1.25,.46,.035,.7,.82,.25)
def redp():return B.ground('redp',RED,.7,.5,.03,streak=.35)
def plat():return D.masonry('platst',PLA,1.35,.50,.04,.7,.85,.2)
def dol():
    """dolerite: near black, polished, with a cool shine"""
    if 'dol' in B._M:return B._M['dol']
    s=Sh('dol');p=s.pos();n=s.noise(p,9.,5,.6);s.set(Base_Color=s.ramp(n,(.35,'#0a0b0d'),(.65,'#1d2023')),Roughness=.24,Specular_IOR_Level=.5);s.bump(n,.12,.01);return s.done()
def brickm(name='lbrick',cols=BRICK):return D.masonry(name,cols,.30,.105,.014,.7,.9,.15)
def sandm(name='sand'):
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();n=s.noise(p,.9,7,.6);g=s.noise(p,26,4,.65);k=s.noise(p,130,2,.5);w=s.val('wet',0.);c=s.ramp(n*.42+g*.33+k*.25,(.34,GOLD[0]),(.50,GOLD[1]),(.66,GOLD[2]));c=s.mix(w,c,s.mix(1.,c,'#8f6a48','MULTIPLY'));s.set(Base_Color=c,Roughness=.92-w*.4,Specular_IOR_Level=.25);s.bump(g*.6+k*.5,.5,.02);return s.done()
def claym(name='clay',cols=CLAY,rough=.55):
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();x,y,z=s.xyz(p);n=s.noise(p,.55,8,.62);g=s.noise(p,6.,6,.62);b=s.noise(s.vec(x*.10,y*.10,z*1.1),1.4,6,.6);s.set(Base_Color=s.ramp(n*.35+g*.30+b*.35,(.36,cols[0]),(.50,cols[1]),(.64,cols[2])),Roughness=rough,Specular_IOR_Level=.4);s.bump(g*.7+n,.7,.05);return s.done()
def wood(n='wd',c='#7a4c28'):return B.plain(n,c,.7,bump=.5,scale=14)
def flat(name,c,e=1.):
    """an even colour that ignores the light: used only for cut faces and simple signs"""
    if name in B._M:return B._M[name]
    s=Sh(name);s.set(Base_Color=(0,0,0,1),Specular_IOR_Level=0.,Roughness=1.,Emission_Color=c,Emission_Strength=e);return s.done()
# =====================================================================  the cut-away
def cutmat(m,cap,y0,keys=None,e=.80):
    """clears everything of material m in front of y0; the inside of the stone shows the even colour cap"""
    nt=m.node_tree;o=[x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'][0];s=o.inputs[0].links[0].from_socket;g=B._n(nt,'ShaderNodeNewGeometry');q=B._n(nt,'ShaderNodeSeparateXYZ');nt.links.new(g.outputs['Position'],q.inputs[0]);v=nt.nodes.new('ShaderNodeValue');v.name='cut';v.outputs[0].default_value=y0;L=nt.links.new
    k=N(nt,q.outputs[1]).gt(N(nt,v.outputs[0]));em=B._n(nt,'ShaderNodeEmission');em.inputs[0].default_value=B.rgb(cap);em.inputs[1].default_value=e;a=B._n(nt,'ShaderNodeMixShader');L(g.outputs['Backfacing'],a.inputs[0]);L(s,a.inputs[1]);L(em.outputs[0],a.inputs[2]);tr=B._n(nt,'ShaderNodeBsdfTransparent');b=B._n(nt,'ShaderNodeMixShader');L(k.k,b.inputs[0]);L(tr.outputs[0],b.inputs[1]);L(a.outputs[0],b.inputs[2]);L(b.outputs[0],o.inputs[0]);m['air']=1
    if keys:keyval(m,'cut',keys)
CAPS=dict(redst='#cf8a72',redp='#cf8a72',platst='#dba994',dol='#39434c',lbrick='#f0b27c')
def cutall(y0,keys=None):
    for k,c in CAPS.items():
        if k in B._M:cutmat(B._M[k],c,y0,keys)
# =====================================================================  the temple
def poly4(q):
    """quarter outline (x>0,y>0), from the +x axis round to the +y axis -> whole outline, counter-clockwise"""
    a=[(x,y) for x,y in q];b=[(-x,y) for x,y in reversed(q)];c=[(-x,-y) for x,y in q];d=[(x,-y) for x,y in reversed(q)];return a+b+c+d
STAR=poly4([(19,5.2),(16.4,5.2),(16.4,9),(13.4,9),(13.4,12.6),(10.2,12.6),(10.2,16.2),(6.4,16.2),(6.4,18.8),(3.6,18.8),(3.6,21)])
HC=(0,-5.2);SC=(0,9.2)
HALL=[(x,y+HC[1]) for x,y in poly4([(10.2,2.7),(7.4,2.7),(7.4,5.2),(5.2,5.2),(5.2,7.4),(2.7,7.4),(2.7,10.2)])]
# square plan with one shallow projection in the middle of each side (ICOMOS: 'square plan and perfectly pyramidal with five storeys')
SAN=[(x,y+SC[1]) for x,y in poly4([(5.85,1.6),(5.45,1.6),(5.45,5.45),(1.6,5.45),(1.6,5.85)])]
ZP,ZF,ZB,ZR=2.0,3.05,7.65,10.0            # platform top, hall floor, beam, roof line
def turned(h,w=.62):
    """dolerite pillar: square blocks, and between them discs as if turned on a lathe"""
    c=T.cb;l=lambda *p:T.lathe([(r*w,z*h) for r,z in p],20);return T.cat([c(0,0,0,w*1.5,w*1.5,h*.07),c(0,0,h*.065,w*1.12,w*1.12,h*.27,.03),l((.52,.33),(.46,.35),(.58,.365),(.58,.385),(.42,.40),(.42,.43),(.56,.445),(.56,.465),(.44,.48)),c(0,0,h*.475,w*1.05,w*1.05,h*.15,.03),l((.50,.62),(.40,.64),(.60,.665),(.60,.685),(.40,.70),(.38,.74),(.66,.775),(.74,.80),(.66,.825),(.44,.84)),c(0,0,h*.835,w*1.5,w*1.5,h*.05),c(0,0,h*.88,w*2.5,w*.95,h*.12,.05),c(0,0,h*.88,w*.95,w*2.5,h*.12,.05)])
def ptsalong(poly,sp,inset):
    o=[]
    for a,d,L,rz in T.edges(poly):
        k=max(1,round(L/sp));o+=[(a+d*L*j/k-np.array((d[1],-d[0]))*inset) for j in range(k)]
    return o
TIERS=5;HT=(ZR,17.1)
def tierz(k):return HT[0]+(HT[1]-HT[0])*(1-(1-k/TIERS)**1.12)
SCK=lambda k:1-.66*k/TIERS                # each storey is the same square outline, smaller
TBASE=[(x*.99,(y-SC[1])*.99) for x,y in SAN]
def _ring(poly,seg=.8):
    """points and outward directions round an outline"""
    P=[np.array(p,float) for p in poly];m=len(P);nr=[];pt=[];of=[]
    for i in range(m):d=P[(i+1)%m]-P[i];d/=np.linalg.norm(d);nr.append(np.array((d[1],-d[0])))
    for i in range(m):
        a,b=nr[i-1],nr[i];pt.append(P[i]);of.append((a+b)/(1+a@b));L=np.linalg.norm(P[(i+1)%m]-P[i]);k=max(1,int(L/seg))
        for j in range(1,k):pt.append(P[i]+(P[(i+1)%m]-P[i])*j/k);of.append(b)
    return np.array(pt),np.array(of)
def tier(k,mat=None,name=None):
    """storey k (0..4) of the hollow brick tower; 5 is the dome with its finial"""
    m=mat or brickm();cx,cy=SC
    if k==5:
        z=HT[1];P=[T.lathe([(1.35,z-.02),(1.35,z+.18),(1.20,z+.22),(1.20,z+.42),(1.62,z+.50),(1.78,z+.72),(1.70,z+1.02),(1.36,z+1.36),(.80,z+1.60),(.42,z+1.68)],4,math.pi/4,cx,cy),T.T(T.finial(.92,16),cx,cy,z+1.66)];return T.tomesh(name or 'tier5',P,m,.4)
    z0,z1=tierz(k),tierz(k+1);H_=z1-z0;s0,s1=SCK(k),SCK(k+1);pt,of=_ring(TBASE);c=np.array((cx,cy));R_=[]
    for o,u in((.10,0),(.10,.10),(.02,.13),(.02,.20),(-.06,.23),(-.06,.55),(.06,.60),(.30,.63),(.33,.70),(.18,.80),(-.02,.85),(-.02,.93),(-.10,1.)):R_.append(np.column_stack([pt*s0+of*o*(.55+.45*s0)+c,np.full(len(pt),z0+u*H_)]))
    R_.append(np.column_stack([pt*(s1-.06)+c,np.full(len(pt),z1+.02)]));P=[T.grid(R_,True,k==4)]
    for i,(p,d,L,rz) in enumerate(T.edges([(x*s0,y*s0) for x,y in TBASE])):      # small shrine shapes on every facet, larger in the middle
        n=np.array((d[1],-d[0]));w=L*.86
        if L<.5:continue
        g=p+d*L/2-n*.06+c;P.append(T.T(T.cat([T.cb(0,-.02,0,w*.80,.22,H_*.42,.02),T.cb(0,-.05,H_*.40,w,.32,H_*.09,.02),T.T(T.kudu(min(.34,w*.26),10),0,-.24,H_*.44)]),g[0],g[1],z0+.16*H_,rz))
    return T.tomesh(name or 'tier%d'%k,P,m,.4)
def towervoid():
    """the empty inside of the tower, turned inside out"""
    pt,_=_ring(TBASE,3.);c=np.array(SC);v,l,n=T.grid([np.column_stack([pt*s+c,np.full(len(pt),z)]) for s,z in((.80,ZR-1.),(.80,ZR),(.18,HT[1]-.9))]);f=np.split(l,np.cumsum(n)[:-1]);return B.mesh('tvoid',[tuple(p) for p in v],[tuple(int(i) for i in reversed(q)) for q in f],brickm())
def voidmesh(name,prof,poly,mat):
    """an empty room inside solid stone: the same skin turned inside out"""
    v,l,n=T.mould(poly,prof,3.);f=np.split(l,np.cumsum(n)[:-1]);return B.mesh(name,[tuple(p) for p in v],[tuple(int(i) for i in reversed(q)) for q in f],mat)
def steps(x,y,w,z0,z1,out,rz,mat,name='steps',n=7):
    P=[]
    for i in range(n):t=(i+.5)/n;P.append(T.cb(0,-out*(1-i/n)/2,z0,w,out*(1-i/n),(z1-z0)*(i+1)/n,.02))
    P+=[T.cb(s*(w/2+.18),-out*.45,z0,.36,out*.9,(z1-z0)*.75,.05) for s in(-1,1)];return T.T(T.cat(P),x,y,0,rz)
def platform(mat=None):
    P=[T.mould(STAR,[(0,-.05),(.16,0),(.16,.30),(.02,.36),(.02,.75),(.12,.80),(.12,.95),(0,1.0),(0,1.55),(.14,1.62),(.18,1.72),(.18,1.98),(.05,2.0)],1.6)];P+=[steps(0,-20.9,4.2,0,ZP,3.2,0,mat),steps(18.9,-5.2+5.2,4.2,0,ZP,3.2,math.pi/2,mat),steps(-18.9,0,4.2,0,ZP,3.2,-math.pi/2,mat)];return T.tomesh('platform',P,mat or plat(),.6)
def temple(parts=None,tiers=6,figs=True,void=True):
    """dict of objects. parts: any of platform base walls pillars roof brackets tower; tiers = how many storeys of the tower"""
    parts=parts or ('platform','base','walls','pillars','roof','brackets','tower');o={};r,dk=red(),dol();cx,cy=HC
    if 'platform' in parts:o['platform']=platform()
    if 'base' in parts:
        P=[T.mould(HALL,T.base_prof(ZP,ZF-ZP,.42),1.2),steps(0,cy-10.2-.3,3.2,ZP,ZF,1.5,0,r,n=4),steps(10.5,cy,3.2,ZP,ZF,1.5,math.pi/2,r,n=4),steps(-10.5,cy,3.2,ZP,ZF,1.5,-math.pi/2,r,n=4)]
        for i,(a,d,L,rz) in enumerate(T.edges(HALL)):         # seat wall between the pillars, open at the three porches
            c=a+d*L/2-np.array((d[1],-d[0]))*.42
            if L>5:continue
            if c[1]>2.0:continue
            P+=[T.T(T.cat([T.cb(0,0,0,L+.1,.34,.86,.03),T.cb(0,-.16,.80,L+.3,.62,.16,.03)]+[T.T(T.ell((0,0,0),(.15,.07,.15),8,5),(j+.5-int(L/.5)/2)*.5,-.18,.44) for j in range(int(L/.5))]),c[0],c[1],ZF,rz)]
        o['base']=T.tomesh('base',P,r,.6)
    if 'walls' in parts:
        z0,z1=ZP,ZR;pr=T.base_prof(z0,1.5,.5)[:-2]+[(.02,z0+1.5),(.02,z0+2.3),(.14,z0+2.36),(.14,z0+2.6),(.02,z0+2.66),(.02,z0+4.4),(.16,z0+4.48),(.22,z0+4.66),(.10,z0+4.80),(.02,z0+4.86),(.02,z0+6.1),(.30,z0+6.25),(.62,z0+6.30),(.66,z0+6.45),(.30,z0+6.75),(.08,z0+6.85),(.08,z0+7.5),(.20,z0+7.56),(.20,z0+7.8),(-.05,z1),(-.42,z1)]
        P=[T.mould(SAN,pr,1.0,False)]+T.row(SAN,1.1,T.pil(2.0,.26),z0+2.62,.10,.1,minlen=.7)+T.row(SAN,1.1,T.pil(1.3,.22),z0+4.82,.08,.1,minlen=.7);o['walls']=T.tomesh('walls',P,r,.6)
        if void:o['room']=voidmesh('room',[(0,ZF),(0,8.6)],T.rect(-2.4,2.4,cy+14.4-2.4,cy+14.4+2.4),redp())
    if 'pillars' in parts:
        C=turned(ZB-ZF,.46);P=[]
        for p in ptsalong(HALL,2.75,.62):
            if p[1]<2.2:P.append(T.T(C,p[0],p[1],ZF))
        C4=turned(ZB-ZF,.62);P+=[T.T(C4,cx+a*2.75,cy+b*2.75,ZF) for a in(-1,1) for b in(-1,1)];o['pillars']=T.tomesh('pillars',P,dk,.2)
    if 'roof' in parts:
        P=[T.mould(HALL,[(-.95,ZB),(.02,ZB),(.02,ZB+.34),(.12,ZB+.38),(.12,ZB+.62),(1.62,ZB+.05),(1.72,ZB+.10),(1.70,ZB+.20),(.25,ZB+.98),(.10,ZB+1.02),(.10,ZB+1.5),(.22,ZB+1.56),(.22,ZB+1.72),(.05,ZB+1.78),(.05,ZR-.12),(.20,ZR-.10),(.20,ZR+.05),(-.25,ZR+.10),(-.25,ZR-.25)],.9)]
        
        P+=T.row(HALL,1.0,T.kudu(.20,10),ZB+1.05,.08,.2,minlen=1.);o['roof']=T.tomesh('roof',P,r,.6)
    if 'brackets' in parts and figs:
        f=T.cat([T.figure('lady',1500,.0105),T.lathe([(.090,.56),(.105,.50),(.112,.36),(.120,.16),(.112,.13),(.02,.13)],18)]);P=[]
        for x,y,rz in((-2.08,cy-9.90,0),(2.08,cy-9.90,0),(9.90,cy-2.08,math.pi/2),(9.90,cy+2.08,math.pi/2),(-9.90,cy-2.08,-math.pi/2),(-9.90,cy+2.08,-math.pi/2),(-4.58,cy-7.10,0),(4.58,cy-7.10,0),(-6.78,cy-4.90,0),(6.78,cy-4.90,0)):
            q=T.T(T.rx(T.T(f,0,0,0,0,1.5),.36),0,0,0);P+=[T.T(q,x,y,ZB-1.42,rz),T.T(T.cb(0,.10,0,.34,.44,.10,.02),x,y,ZB-1.50,rz)]
        o['brackets']=T.tomesh('brackets',P,dk,.1)
    if 'tower' in parts:
        for k in range(tiers):o['t%d'%k]=tier(k)
        if void and tiers:o['tvoid']=towervoid()
    return o
# =====================================================================  land
LAKE=(-70,150,75.)                       # y at which the lake begins, level
def S(x,a,b):t=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return t*t*(3-2*t)
FLAT=[];PIT=[None]
def hz(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);r=np.hypot(x,y);z=S(r,60,190)*(1.7*fb(x*.012,y*.012,o=4,s=5)+.6)+.05*fb(x*.3,y*.3,o=3,s=9)*S(r,20,40)
    z=z-5.2*S(y+14*np.sin(x*.016)+9*np.sin(x*.041+1),118,150)*(1-S(y,760,900));z=z+S(y,820,2300)*(150*np.maximum(0,fb(x*.0011,y*.0011,o=6,s=3)+.42)+18)+S(np.abs(x),700,2300)*(120*np.maximum(0,fb(x*.0012,y*.0012,o=6,s=8)+.35))
    return z
def h(x,y):return float(hz(x,y))
def P3(x,y,dz=0.):return (x,y,h(x,y)+dz)
def landmat(era='new'):
    """lawn and wet fields today; red construction earth round the site then"""
    n_='land_'+era
    if n_ in B._M:return B._M[n_]
    s=Sh(n_);p=s.pos();x,y,z=s.xyz(p);n=s.noise(p,.045,8,.62);f=s.noise(p,1.1,7,.65);g=s.noise(p,12,4,.62);nz=s.xyz(s.g.outputs['Normal'])[2]
    gr=s.ramp(n*.42+f*.36+g*.22,(.34,'#12300e'),(.48,'#285216'),(.62,'#547a24'));ea=s.ramp(n*.35+f*.40+g*.25,(.34,'#5c2a1a'),(.50,'#8c4429'),(.65,'#b96a42'))
    if era=='old':m=((x*x+y*y).sqrt()+(f-.5)*26+(n-.5)*30).ss(62.,44.)
    else:m=((x.abs()+(f-.5)*1.1).ss(2.0,1.4)*(y+22.).ss(1.,-1.))*(y+90.).ss(-1.,1.)
    m=s.val('earth',0.).max(m);c=s.mix(m,gr,ea);c=s.mix(1-nz.ss(.80,.95),c,'#4c5a2c');shore=(z+(f-.5)*.5).ss(-1.6,-3.0);c=s.mix(shore,c,'#7a5a3a');s.set(Base_Color=c,Roughness=.88-m*.12,Specular_IOR_Level=.3);s.bump(f*.6+g*.5,.7,.06);return s.done()
def water(name='lakew',deep='#0a4058',mid='#156f94',sky='#4aa3c4',scale=.35):
    return D.tankwater(name,scale,0.,deep,mid,sky)
def leafs():
    for i,c in enumerate((('#16380f','#34661f','#6f9a35'),('#1b4214','#417526','#86a83c'),('#14350f','#2f5e20','#648e30'),('#24491a','#4d7d2c','#93ad42'))):B.ground('leaf%d'%i,c,1.6,1.0,.25)
    for i,c in enumerate(('#2a5f16','#3f761e','#5f8a2a')):B.plain('blade%d'%i,c,.7)
def palm(seed=1,H_=11.):
    """toddy palm: straight dark trunk, round crown of fans"""
    r=random.Random(seed);k=K();tr=B.plain('ptrunk','#4a3c30',.95,bump=.9,scale=6);lf=[B.plain('pleaf%d'%i,c,.7) for i,c in enumerate(('#2f5f1f','#4c7f2a','#6b9336'))];q=smooth([(0,0,-.3),(.12,.05,H_*.4),(.05,.1,H_*.75),(0,0,H_)],5)
    for i,(a,b) in enumerate(zip(q,q[1:])):k.add(B.tube(tuple(a),tuple(b),.24-.07*i/len(q),.235-.07*i/len(q),9),tr)
    for i in range(34):
        a=r.uniform(0,TAU);e=r.uniform(-.7,1.35);d=V((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)));s_=d.cross(V((0,0,1))).normalized();u=s_.cross(d);b=V((0,0,H_));p=b+d*.95;L=r.uniform(.9,1.25);k.add(B.tube(tuple(b),tuple(p),.03,.02,5),tr);v=[tuple(p)];n=9
        for j in range(n):t=math.radians(-88+176*j/(n-1));v.append(tuple(p+(d*math.cos(t)+s_*math.sin(t))*L*(1 if j%2 else .80)+u*(.10 if j%2 else -.06)))
        k.add((v,[(0,j+1,j+2) for j in range(n-1)]),lf[i%3])
    return B._hide(k.build('palm%d'%seed))
def land(era='new',cx=0,cy=0,near=26,fine=.4,hole=None,deco=1.,seed=1,trees=1.,ycut=None):
    """nested grids; hole(X,Y)->True leaves a gap (the pit). ycut: nothing nearer than this y (for the cut-away)"""
    leafs();m=landmat(era);lv=[(cx-near,cx+near,cy-near,cy+near,fine),(-220,220,-160,240,2.),(-3000,3000,-500,3800,25.)]
    for i,(a,b,c,d,st) in enumerate(lv):
        if ycut is not None:c=max(c,ycut)
        nx,ny=int(round((b-a)/st))+1,int(round((d-c)/st))+1;X,Y=np.meshgrid(np.linspace(a,b,nx),np.linspace(c,d,ny));Z=hz(X,Y);f=gridf(nx,ny)
        if i:
            q=lv[i-1];g=st*1.05;ins=(X>q[0]+g)&(X<q[1]-g)&(Y>(q[2] if ycut is None else -1e9)+g)&(Y<q[3]-g);Z=np.where(ins,Z-(.45 if st<3 else 9.),Z)
        if hole is not None:
            xm,ym=X.ravel()[f].mean(1),Y.ravel()[f].mean(1);f=f[~hole(xm,ym)]
        fastmesh('land%d'%i,np.stack([X,Y,Z],-1).reshape(-1,3),f,m)
    fastmesh('lake',np.array([(-900,110,-3.1),(900,110,-3.1),(900,900,-3.1),(-900,900,-3.1)]),np.array([[0,1,2,3]]),water())
    r=random.Random(seed);ok=lambda x,y:(hole is None or not bool(hole(np.array(x),np.array(y)))) and not(abs(x)<21.5 and abs(y)<25) and (ycut is None or y>ycut+.3)
    if deco:
        pt=[]
        for k in range(int(2600*deco)):
            q=near*1.15*math.sqrt(r.random());a=r.uniform(0,TAU);x,y=cx+math.cos(a)*q,cy+math.sin(a)*q
            if ok(x,y) and (era=='new' and not(abs(x)<2.4 and y<-20) or era=='old' and math.hypot(x,y)>58+r.uniform(-8,8)):pt.append((x,y,h(x,y)-.02))
        B.scatter(B.tufts(5),pt,'grass',.35,.75,seed)
        pt=[]
        for k in range(int(240*deco)):
            q=near*1.2*math.sqrt(r.random());a=r.uniform(0,TAU);x,y=cx+math.cos(a)*q,cy+math.sin(a)*q
            if ok(x,y):pt.append((x,y,h(x,y)))
        B.scatter(B.stones(5,8,redp(),.5),pt,'pebbles',.04,.20,seed)
    if trees:
        tr=B.trees(4,5);pt=[];pm=[palm(1,11),palm(2,13)];pp=[]
        for k in range(int(1500*trees)):
            a,q=r.uniform(-1.5,1.5),46+260*r.random()**.8;x,y=math.sin(a)*q,math.cos(a)*q-8
            if y>108+6*math.sin(x*.03) or (abs(x)<34 and y<42) or (abs(x)<26+y*.10 and r.random()<.8):continue
            (pp if r.random()<.14 else pt).append((x,y,h(x,y)-.1))
        for k in range(int(900*trees)):x,y=r.uniform(-900,900),r.uniform(850,1250);pt.append((x,y,h(x,y)-.3))
        pt=[p for p in pt if ycut is None or p[1]>ycut+4];B.scatter(tr,pt,'trees',.9,1.9,seed+2);B.scatter(pm,[p for p in pp if ycut is None or p[1]>ycut+4],'palms',.85,1.2,seed+3)
# =====================================================================  light
def day(elev=48,az=212,strength=5.4,fill=.50,top='#1f62bd',mid='#7db4e6',low='#dcecf0',cloud=.8,rot=0.,air=3600.):
    """washed air after rain: deep blue, white heaped clouds"""
    D.AIR.update(D=air,col='#a9cbdc',e=.80);q=D._world(fill);z=q.z;c=q.ramp(z,(0.,low),(.07,'#bcd9ea'),(.24,mid),(.75,top));d=z.max(.03)+.16;u,v=q.x/d,q.y/d;n=q.noise(q.vec(u*.75+rot,v*.62,1.7),1.35,10,.58,.25);m=n.ss(.49,.60)*cloud*z.ss(.02,.12);sh=n.ss(.56,.74);c=q.mix(m,c,q.mix(sh,'#fbfdff','#c6d3e0'));D._wset(q,c,(.62,.70,.80,1));return D.sun(elev,az,strength,(1,.94,.84))
def dusk(elev=16,az=236,strength=4.4,fill=.55,air=3000.,rot=.4):
    D.AIR.update(D=air,col='#e2a98a',e=.62);q=D._world(fill);z=q.z;c=q.ramp(z,(0.,'#ffb56e'),(.10,'#f29a78'),(.30,'#9d86ae'),(.75,'#33509a'));d=z.max(.03)+.16;u,v=q.x/d,q.y/d;n=q.noise(q.vec(u*.55+rot,v*.45,2.7),1.4,10,.6,.3);c=q.mix(n.ss(.50,.68)*.75*z.ss(.02,.12),c,q.mix(z.ss(.05,.45),'#ff9a62','#e8c0b4'));D._wset(q,c,(.66,.62,.72,1));return D.sun(elev,az,strength,(1,.72,.46))
# =====================================================================  the sand bed, cut open
BX,BY=20.2,22.2;BD=3.0;WT=1.0
def cutground(y0,W=140,depth=60,sand=True,wall=True,lay=None,level=1.):
    """the face of the ground at y=y0: clay, and in it the stone-lined box of sand. returns dict"""
    o={};c=claym();xi=BX;fc=[];q=lambda a,b,z0,z1:fc.append((a,b,z0,z1))
    for a,b,z0,z1 in((-W,-xi,-BD,0),(xi,W,-BD,0),(-W,W,-depth,-BD)):q(a,b,z0,z1)
    v=[];f=[]
    for a,b,z0,z1 in fc:
        n=len(v);v+=[(a,y0,z0),(b,y0,z0),(b,y0,z1),(a,y0,z1)];f.append((n,n+1,n+2,n+3))
    o['clay']=B.mesh('clayface',v,f,c)
    B.mesh('pitwalls',[(-xi,y0,-BD),(xi,y0,-BD),(xi,BY,-BD),(-xi,BY,-BD),(-xi,y0,0),(xi,y0,0),(xi,BY,0),(-xi,BY,0)],[(0,1,2,3),(0,3,7,4),(3,2,6,7),(2,1,5,6)],c)
    if wall:
        P=[];r=random.Random(3);nz=6
        for s in(-1,1):
            for j in range(nz):
                hh=BD/nz;yy=y0-.06
                while yy<BY:L=r.uniform(.9,1.5);P.append(T.cb(s*(xi-WT/2),yy+L/2,-BD+j*hh,WT+r.uniform(-.05,.05),L-.03,hh-.02,.03));yy+=L
        for j in range(nz):
            xx=-xi+WT
            while xx<xi-WT:L=r.uniform(.9,1.5);P.append(T.cb(xx+L/2,BY-WT/2,-BD+j*BD/nz,L-.03,WT,BD/nz-.02,.03));xx+=L
        o['wall']=T.tomesh('boxwall',P,B.ground('wallst',('#6a4a40','#96705f','#bb9682'),1.2,.5,.03),.3)
    if sand:o['sand']=sandblock(-xi+WT,xi-WT,y0,BY-WT,-BD,-.14)
    st=B.stones(5,6,claym('clays',('#3a2a22','#64493a','#8c6a55'),.8),.5);r=random.Random(9)
    for i in range(170):
        x,z=r.uniform(-40,40),-r.uniform(.6,42)
        if abs(x)<xi+.6 and z>-BD-.6:continue
        g=B.link(bpy.data.objects.new('cst',st[i%5].data));g.location=(x,y0+.06,z);s=r.uniform(.25,1.7)**1.2;g.scale=(s,s*.5,s*.7);g.rotation_euler=(0,r.uniform(0,6),0)
    return o
def sandblock(x0,x1,y0,y1,z0,z1,mat=None,step=.4,rough=.03,name='sandb'):
    """body of sand: a slightly uneven top, a front face and sides"""
    nx=max(2,int((x1-x0)/step));ny=max(2,int((y1-y0)/step));X,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny));fq=min(4.,.52/step);Z=z1+rough*fb(X*fq,Y*fq,o=4,s=4);v=np.stack([X,Y,Z],-1).reshape(-1,3).tolist();f=[tuple(q) for q in gridf(nx,ny).tolist()];rim=[i for i in range(nx)]+[(j+1)*nx-1 for j in range(1,ny)]+[ny*nx-1-i for i in range(1,nx)]+[(ny-1-j)*nx for j in range(1,ny-1)];b=len(v);v+=[(v[i][0],v[i][1],z0) for i in rim];k=len(rim);f+=[(rim[i],b+i,b+(i+1)%k,rim[(i+1)%k]) for i in range(k)];f=[tuple(reversed(q)) if i>=len(f)-k else q for i,q in enumerate(f)];o=B.mesh(name,v,f,mat or sandm(),step<.1)
    if step<.1:o.data.set_sharp_from_angle(angle=math.radians(40))
    return o
# =====================================================================  bricks, tank, balance
BW,BL_,BH=.15,.25,.08                    # the artist's estimate in research.md
def lightbrick(name='lb',s=1.,mat=None):
    """the light brick: warm, matt, full of tiny holes; long side along x"""
    m=mat
    if not m:
        m=B._M.get('spongy')
        if not m:
            q=Sh('spongy');tc=q.node('ShaderNodeTexCoord');p=tc.outputs['Object'];n=q.noise(p,14,6,.6);v=q.node('ShaderNodeTexVoronoi',feature='F1');q.nt.links.new(p,v.inputs['Vector']);v.inputs['Scale'].default_value=95.;v2=q.node('ShaderNodeTexVoronoi',feature='F1');q.nt.links.new(p,v2.inputs['Vector']);v2.inputs['Scale'].default_value=210.;d=N(q.nt,v.outputs['Distance']).ss(.34,.22);d2=N(q.nt,v2.outputs['Distance']).ss(.36,.26);w=q.val('wet',0.);c=q.ramp(n,(.32,'#c9753f'),(.5,'#e39a62'),(.68,'#f4bd88'));c=q.mix(d.max(d2*.7)*.85,c,'#5e2a14');c=q.mix(w*.6,c,q.mix(1.,c,'#c8a088','MULTIPLY'));q.set(Base_Color=c,Roughness=.92-w*.5,Specular_IOR_Level=.3);q.bump((d.max(d2*.7))*-1.+n*.4,.8,.004);m=q.done()
    return _brick(name,m,s)
def redbrick(name='rb',s=1.):
    """an ordinary brick of today: dark red, dense, sharp"""
    m=B._M.get('dense')
    if not m:q=Sh('dense');tc=q.node('ShaderNodeTexCoord');n=q.noise(tc.outputs['Object'],20,6,.6);q.set(Base_Color=q.ramp(n,(.34,'#5e150c'),(.5,'#8a2415'),(.66,'#a83a22')),Roughness=.75,Specular_IOR_Level=.35);q.bump(n,.35,.003);m=q.done()
    return _brick(name,m,s,.05)
def _brick(name,m,s=1.,rnd=.10):
    v,f=B.box(0,0,-BH/2*s,BL_*s,BW*s,BH*s);o=B.mesh(name,v,f,m);b=o.modifiers.new('b','BEVEL');b.width=BH*rnd*s;b.segments=3;return o
def glassm(name='glass',col='#d6f2f4',a=.06):
    if name in B._M:return B._M[name]
    s=Sh(name);l=s.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.35;f=N(s.nt,l.outputs['Facing']);s.set(Base_Color=col,Roughness=.05,Specular_IOR_Level=.6,Alpha=(f**2.)*.55+a);s.m.surface_render_method='BLENDED';return s.done()
def tank(W=1.0,DP=.46,HH=.58,lvl=.44):
    """clear tank on the ground at z=0, front to -y. returns (root, surface z)"""
    e=B.link(bpy.data.objects.new('tank',None));k=K();fr=B.plain('tframe','#e4eef0',.25,.2);t=.012
    for x in(-W/2,W/2):
        for y in(-DP/2,DP/2):k.add(B.box(x,y,0,t*1.6,t*1.6,HH),fr)
    for z in(0,HH):
        for y in(-DP/2,DP/2):k.add(B.box(0,y,z,W+t,t*1.6,t*1.6),fr)
        for x in(-W/2,W/2):k.add(B.box(x,0,z,t*1.6,DP,t*1.6),fr)
    k.add(B.box(0,0,0,W,DP,.02),B.plain('tbase','#cfe6e6',.4));k=k.build('tframe');k.parent=e
    g=B.mesh('tglass',*B.box(0,0,.01,W,DP,HH-.01),glassm());g.parent=e;g.visible_shadow=False
    s=B._M.get('twater')
    if not s:q=Sh('twater');q.set(Base_Color='#1f9cb4',Roughness=.05,Specular_IOR_Level=.3,Alpha=.27,Emission_Color='#2aa6bc',Emission_Strength=.06);q.m.surface_render_method='BLENDED';s=q.done()
    w=B.mesh('twbody',*B.box(0,0,.021,W-.014,DP-.014,lvl-.024),s);w.parent=e;w.visible_shadow=False
    nx,ny=60,28;X,Y=np.meshgrid(np.linspace(-W/2+.007,W/2-.007,nx),np.linspace(-DP/2+.007,DP/2-.007,ny));q=Sh('tsurf');p=q.pos();x,y,z=q.xyz(p);t_=q.val('t',0.);a=q.noise(q.vec(x*5+t_*.6,y*5,t_*.9),2.2,4,.5,.4);l=q.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.4;ff=N(q.nt,l.outputs['Facing']);q.set(Base_Color=q.mix(a.ss(.35,.7),'#3fb4c8','#d8f6f8'),Roughness=.04,Specular_IOR_Level=.8,Alpha=.42+ff*.3);q.bump(a,.7,.02);q.m.surface_render_method='BLENDED';o=fastmesh('tsurf',np.stack([X,Y,0*X+lvl],-1).reshape(-1,3),gridf(nx,ny),q.done());o.parent=e;o.visible_shadow=False
    return e,lvl
def bubbles(src,n,f0,f1,top,every=1,seed=2,s=.006,rise=.55,k=3):
    """silver bubbles leaving src(f) and rising to z=top"""
    r=random.Random(seed);m=B.plain('bubm','#f2feff',.03,emit=.35);q=B._hide(B.mesh('bubp',*B.ball(0,0,0,1,n=10,m=7),m,True))
    for f in range(f0,f1,every):
        for j in range(k):
            o=B.link(bpy.data.objects.new('bub',q.data));o.visible_shadow=False;p=V(src(f))+V((r.uniform(-.09,.09),r.uniform(-.05,.05),r.uniform(0,.04)));S_=s*r.uniform(.4,1.2);key(o,max(1,f)-1 if f>1 else 1,sc=.0001);key(o,f,loc=p,sc=S_);L=max(2,int((top-p.z)/rise*24))
            if L<2 or p.z>=top:key(o,f+1,sc=.0001);continue
            for g in range(0,L+1,3):o.location=p+V((.006*math.sin(g*.9+j),0,rise*g/24));o.keyframe_insert('location',frame=f+g)
            key(o,f+L-1,sc=S_*1.2);key(o,f+L+1,sc=.0001)
def balance(W=1.15,H_=1.15):
    """wooden beam balance. returns (root, beam, [left pan, right pan]); set it with tilt(b,deg,frame)"""
    root=B.link(bpy.data.objects.new('bal',None));k=K();w=wood('bw','#5a3218');br=B.plain('brs','#c08a34',.3,.85);k.add(B.box(0,0,0,.62,.34,.07),w).add(B.box(0,0,.07,.42,.24,.05),w).add(B.tube((0,0,.1),(0,0,H_),.034,.024,14),w).add(B.ball(0,0,H_+.02,.04,n=14,m=9),br);k=k.build('balst');k.parent=root
    b=K().add(B.box(0,-.045,-.02,W,.035,.045),w).add(B.tube((0,-.075,0),(0,.02,0),.03,n=16),br).build('beam');b.parent=root;b.location=(0,0,H_-.03);pans=[]
    for s in(-1,1):
        q=K().add(B.lathe(0,0,[(.02,-.56),(.19,-.555),(.215,-.525),(.205,-.525),(.185,-.543),(.01,-.547)],36),br)
        for a in(.5,2.6,4.7):q.add(B.tube((0,0,0),(math.cos(a)*.205,math.sin(a)*.205,-.525),.004,n=5),B.plain('chain','#8a6a34',.4,.7))
        q=q.build('pan',False);q.parent=root;q['s']=s;pans.append(q)
    b['W']=W;b['H']=H_-.03;return root,b,pans
def tilt(b,pans,deg,f):
    a=math.radians(deg);b.rotation_euler=(0,a,0);b.keyframe_insert('rotation_euler',frame=f)
    for q in pans:s=q['s'];q.location=(s*math.cos(a)*(b['W']/2-.03),-.045,b['H']-s*math.sin(a)*(b['W']/2-.03));q.keyframe_insert('location',frame=f)
# =====================================================================  sand that moves
def grains(name,src,n,rate,v0=(0,0,0),spread=.04,size=.006,fall=.6,f0=1,f1=None,seed=3,mat=None,g=9.81,pre=0,slow=1.):
    """a stream of sand grains from src(f), falling `fall` metres"""
    rg=np.random.default_rng(seed);m=mat or B.plain('grain','#f0c25a',.8,emit=.08);q=B._hide(B.mesh('grp',*B.ball(0,0,0,1,n=6,m=4),m,True));f1=f1 or n;L=max(2,int(math.sqrt(2*fall/abs(g))*24*slow))
    for f in np.arange(f0-pre,f1,1./rate):
        a=int(f);o=B.link(bpy.data.objects.new(name,q.data));o.visible_shadow=False;p=V(src(max(1,a)))+V(rg.normal(0,spread,3)*np.array((1,.6,.3)));w=V(v0)+V(rg.normal(0,.12,3));S_=size*rg.uniform(.6,1.4);a0=max(1,a)
        if a>1:key(o,a-1,sc=.0001)
        key(o,a,sc=S_)
        for j in range(0,L+1,2):t=j/24/slow;o.location=p+w*t+V((0,0,-.5*g*t*t));o.keyframe_insert('location',frame=a+j)
        key(o,a+L,sc=S_);key(o,a+L+1,sc=.0001)
def pile(name,pts,n,mat=None,rough=.12,seg=40):
    """a heap that grows: pts=[(frame,radius,height)]"""
    v,f=B.lathe(0,0,[(1.,-.05),(.99,0),(.84,.05),(.62,.26),(.38,.60),(.16,.90),(.01,1.)],seg);v=[(x*(1+rough*math.sin(5*math.atan2(y,x)+z*4)),y*(1+rough*math.sin(4*math.atan2(y,x)+1)),z) for x,y,z in v];o=B.mesh(name,v,f,mat or sandm(),True)
    for g,r,hh in pts:key(o,g,sc=(max(r,.001),max(r,.001),max(hh,.001)))
    return o
# =====================================================================  people
SK=('#8a5638','#7a4a30','#9a6442','#6f432c')
D.LOOKS.update(
 ma=('worker',dict(turban='#e8a51c',sash='#1f7a52',dhoti='#f1ead8',border='#e8a51c',skin=SK[0],moustache='big',beard=None,shawl=None,stubble=.1,hem=.32)),
 mb=('worker',dict(turban='#f4efe2',sash='#d2571f',dhoti='#eab63c',border=None,skin=SK[1],moustache='thin',beard=None,shawl=None,stubble=.2,hem=.34)),
 mc=('worker',dict(turban='#1f7a62',sash='#e8a51c',dhoti='#f1ead8',border='#1f7a62',skin=SK[3],moustache='big',beard='full',shawl=None,stubble=.2,hem=.30)),
 md=('worker',dict(turban='#d2571f',sash='#f4efe2',dhoti='#d9c9a0',border=None,skin=SK[2],moustache=None,beard=None,shawl=None,stubble=.15,hem=.33)),
 mas=('master',dict(sash='#1f7a52',border='#1f7a52',shawl='#e8a51c',shawl2='#f4efe2',turban='#f4efe2',turban2='#e8a51c',skin='#8f5c3e')),
 wa=('villager_woman',dict(skirt='#1f7a52',pallu='#e8a51c',blouse='#8a2a4a',border='#f1c24a',skin=SK[2],bangle='#e8a51c')),
 wb=('villager_woman',dict(skirt='#d98a1c',pallu='#f1ead8',blouse='#1f6a5a',border='#1f6a5a',skin=SK[0],bangle='#1f7a52')),
 sc=('visitor_woman',dict(shirt='#0f8a86',shirt2='#f4f1e6',stripe=False,jeans='#2a3550',shoes='#e8e4da',bag='#ff00ff',skin='#a8714e',height=.99)),
 en=('visitor_man',dict(shirt='#f0b429',shirt2='#f7f3e8',stripe=False,jeans='#33414f',shoes='#4a2f1e',bag='#ff00ff',skin='#8f5a3b',beard=None,moustache='thin',stubble=.1)),
 en2=('visitor_man',dict(shirt='#2a6fb4',shirt2='#f7f3e8',stripe=True,jeans='#4a453e',shoes='#33557a',bag='#ff00ff',skin='#9c6643',beard='full',moustache='thin',stubble=.3,hair='#4a4642')),
 kid=('villager_woman',dict(skirt='#e8a51c',pallu='#e8a51c',blouse='#1f7a52',border='#d2571f',skin=SK[2],bangle='#d2571f',height=.64,hs=1.42,build=.92)))
D.SEED.update(ma=1,mb=2,mc=3,md=4,mas=1,wa=1,wb=2,sc=3,en=2,en2=5,kid=4)
def nobag(P):
    """takes the rucksack off a visitor made with bag='#ff00ff'"""
    import bmesh
    me=P.body.data;a=me.attributes['Col'];c=np.empty(len(a.data)*4,np.float32);a.data.foreach_get('color',c);c=c.reshape(-1,4);bad=(c[:,0]>2.5*c[:,1]+.04)&(c[:,2]>2.5*c[:,1]+.04)&(abs(c[:,0]-c[:,2])<.12*c[:,0]+.02);bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.nonzero(bad)[0]],context='VERTS');bm.to_mesh(me);bm.free();return P
def folk(kind,loc,rz=0,**k):
    p=D.folk(kind,loc,rz,**k)
    if kind in('sc','en','en2'):nobag(p)
    return p
def hh(kind):return D.LOOKS[kind][1].get('height',H._look(D.LOOKS[kind][0],D.SEED[kind],{**D.LOOKS[kind][1]})['height'])
# =====================================================================  small things
def slab(x,y,z,w,d,hh_,seed=1,mat=None,rz=0.,j=.012):return D.rbox(x,y,z,w,d,hh_,seed,j,mat or platm(),'slab',rz)
def platm():return D.ashm('slabst',PLA)
def basket(fill=True):
    """round cane basket, .24 m radius, heaped with sand; origin at the bottom"""
    k=K();c=[B.plain('cane%d'%i,q,.85) for i,q in enumerate(('#b98a45','#8f6428'))]
    for j in range(9):t=j/8;k.add(([(x,y,z+.02+.17*t) for x,y,z in D.torus(.145+.095*t**.7,.013,26,5)[0]],D.torus(1,.013,26,5)[1]),c[j%2])
    k.add(B.lathe(0,0,[(.14,.01),(.145,.02),(.225,.17),(.21,.17)],26),c[1]);o=k.build('basket',True)
    s=None
    if fill:v,f=B.lathe(0,0,[(.215,.15),(.17,.205),(.09,.25),(.01,.265)],26);s=B.mesh('bsand',v,f,sandm(),True);s.parent=o
    return o,s
def stream(name,a,b,w0,w1,n,on,mat=None,speed=2.6,seed=1):
    """a soft falling ribbon of sand from a to b, with grains; on=[f0,f1]"""
    a,b=V(a),V(b);p=[V((a.x+(b.x-a.x)*t**.6,a.y+(b.y-a.y)*t**.6,a.z+(b.z-a.z)*t**1.3)) for t in np.linspace(0,1,18)];s=Sh('st'+name);u,v=s.attr('u'),s.attr('v');t=s.val('t',0.);g=s.noise(s.vec((u-t)*9.,v*.6,seed*1.),5.,5,.7);x,y,z=s.xyz(s.pos());g2=s.noise(s.vec(x*60,y*60,(u-t)*14.),1.,3,.6);c=s.ramp(g2,(.35,GOLD[0]),(.5,GOLD[1]),(.65,GOLD[2]));fr=s.val('front',-1.);tl=s.val('tail',-9.);s.set(Base_Color=c,Roughness=.95,Alpha=(u+(g-.5)*.25).lt(fr)*(u-(g-.5)*.25).gt(tl)*(g*.7+g2*.5).gt(.42+0.));m=s.done()
    o=sweep(name,p,[w0+(w1-w0)*q for q in np.linspace(0,1,18)],m,14);o.visible_shadow=False;L=o['len'];run(m,n,speed);f0,f1=on;keyval(m,'front',[(1,-1),(max(2,f0),-.2),(max(3,f0+5),L+1),(n+30,L+1)]);keyval(m,'tail',[(1,-9),(max(2,f1),-.3),(f1+6,L+.6),(max(f1+7,n+30),L+.6)]);return o
def loadm(name='load',col='#ff7a1a',e=3.):
    """a line of light that runs along a tube: keyval 'front' in metres; dashes move with 't'"""
    if name in B._M:return B._M[name]
    s=Sh(name);u=s.attr('u');t=s.val('t',0.);fr=s.val('front',-1.);d=((u-t)*.9).fr();c=s.mix(d.ss(.35,.9),'#c22a08',col);s.set(Base_Color=(.02,.004,0,1),Emission_Color=c,Emission_Strength=(d.ss(.2,.9)*.75+.25)*e,Alpha=u.lt(fr),Roughness=1.);return s.done()
def arrow(p,r,mat,name='arr'):
    """tube with a head at its end, u in metres"""
    o=sweep(name,p,[r]*(len(p)-1)+[r],mat,8);o.visible_shadow=False;a,b=V(p[-2]),V(p[-1]);d=(b-a).normalized();q=B.mesh(name+'h',*B.tube(tuple(b),tuple(b+d*r*7),r*3.2,.001,10),mat,True);q.visible_shadow=False;at_=q.data.attributes.new('u','FLOAT','POINT');at_.data.foreach_set('value',[o['len']]*len(q.data.vertices));return o
def loadlines(y0,m,r=.10,spread=True,zb=-2.35):
    """from the roof down the front pillars, then fanning out through platform and sand"""
    cols=[-7.0,-2.75,2.75,7.0];ends=np.linspace(-17.6,17.6,12)
    for i,x in enumerate(cols):
        for e in(ends[i*3:i*3+3] if spread else [x-.5,x,x+.5]):
            p=smooth([(x,y0-.35,9.6),(x,y0-.35,7.),(x,y0-.35,4.6),(x+(e-x)*.06,y0-.35,3.0),(x+(e-x)*.45,y0-.35,1.4),(x+(e-x)*.85,y0-.35,-.2),(e,y0-.35,-1.5),(e,y0-.35,zb)] if spread else [(x,y0-.35,9.6),(x,y0-.35,5.),(x+(e-x)*.5,y0-.35,1.),(e,y0-.35,zb)],6);arrow([tuple(q) for q in p],r,m)
def bowl(R_=.16,H_=.10,mat=None,fill=None,name='bowl'):
    k=K();k.add(B.lathe(0,0,[(R_*.45,0),(R_*.8,H_*.25),(R_,H_*.8),(R_*1.04,H_),(R_*.96,H_),(R_*.86,H_*.7),(.01,H_*.55)],30),mat or D.terra())
    if fill:k.add(B.lathe(0,0,[(R_*.93,H_*.82),(R_*.6,H_*1.15),(R_*.2,H_*1.5),(.004,H_*1.6)],26),fill)
    return k.build(name,True)
def dustm(name='sawd',c=('#a06c34','#c9945a','#e8c08a')):return B.ground(name,c,30.,.8,.006,fine=5,mixf=.4)
def lump(name,r,mat,seed=1,sz=(1,1,1),amp=.22,n=40):
    v,f=B.ball(0,0,0,r*sz[0],r*sz[1],r*sz[2],n=n,m=n*2//3);v=np.array(v);q=v/r;k=1+amp*fb(q[:,0]*1.3+seed*3,q[:,1]*1.3,q[:,2]*1.3,4,seed);v=v*k[:,None];return B.mesh(name,v.tolist(),f,mat,True)
def wetclay():
    if 'wclay' in B._M:return B._M['wclay']
    s=Sh('wclay');tc=s.node('ShaderNodeTexCoord');p=tc.outputs['Object'];n=s.noise(p,7,6,.6);g=s.noise(p,30,4,.6);s.set(Base_Color=s.ramp(n*.6+g*.4,(.35,'#3a1f14'),(.5,'#5e3522'),(.66,'#865236')),Roughness=.32,Specular_IOR_Level=.55);s.bump(n+g*.5,.6,.02);return s.done()
def pits(W,HH_,nx,ny,dens,rmin,rmax,seed=3,aspect=1.):
    """a field of holes on a plate W x HH_: depth 0..1, inside 0..1, number of the hole"""
    rg=np.random.default_rng(seed);X,Y=np.meshgrid(np.linspace(-W/2,W/2,nx),np.linspace(-HH_/2,HH_/2,ny));Dp=np.zeros_like(X);Id=np.zeros_like(X);m=int(dens*W*HH_);dx,dy=W/(nx-1),HH_/(ny-1)
    for k in range(m):
        cx,cy=rg.uniform(-W/2,W/2),rg.uniform(-HH_/2,HH_/2);r=rmin*(rmax/rmin)**(rg.random()**2.2);a=rg.uniform(0,math.pi);e=rg.uniform(1.,1.9)*aspect;R_=r*e*1.1;i0,i1=max(0,int((cx-R_+W/2)/dx)),min(nx,int((cx+R_+W/2)/dx)+2);j0,j1=max(0,int((cy-R_+HH_/2)/dy)),min(ny,int((cy+R_+HH_/2)/dy)+2)
        if i1<=i0 or j1<=j0:continue
        x,y=X[j0:j1,i0:i1]-cx,Y[j0:j1,i0:i1]-cy;u=(x*math.cos(a)+y*math.sin(a))/e;v=-x*math.sin(a)+y*math.cos(a);d=np.hypot(u,v)/r*(1+.07*np.sin(3*np.arctan2(v,u)+k)+.05*np.sin(5*np.arctan2(v,u)+2*k));q=np.clip((1-d)*2.2,0,1)*min(1.,r/rmax*1.6);S_=Dp[j0:j1,i0:i1]
        if ((q>0)&(S_>0)).any():continue
        w=q>S_;S_[w]=q[w];Id[j0:j1,i0:i1][w]=rg.random()
    return X,Y,Dp,Id
def cutbrick(W=2.0,HH_=.64,DP=1.2,seed=3,depth=.05,res=520,dens=2600):
    """the cut face of one light brick, 8 times its size, in the x-z plane, face to -y at y=0, middle at 0. keyval(m,'burn',0..1): wood dust, glow, holes"""
    nx,ny=res,int(res*HH_/W);X,Z,Dp,Id=pits(W,HH_,nx,ny,dens,.007,.030,seed);s=Sh('cutf');tc=s.node('ShaderNodeTexCoord');p=tc.outputs['Object'];n=s.noise(p,5,7,.62);g=s.noise(p,46,4,.6);d=s.attr('pit');i=s.attr('pid');b=s.val('burn',1.);body=s.ramp(n*.6+g*.4,(.33,'#c06a38'),(.5,'#dd9159'),(.67,'#f3b883'));ins=d.ss(.02,.16);k=((b*1.5-.12)-i*1.)      # each speck has its own moment
    dust=s.mix(g.ss(.35,.65),'#d9b06a','#fbe3a6');hole=s.mix(d.ss(.1,.9),'#a04c22','#3f160a');gl=k.ss(.0,.08)*(1.-k.ss(.20,.34))*ins;c=s.mix(k.ss(.16,.30),dust,hole);c=s.mix(ins,body,c);s.set(Base_Color=c,Roughness=.92,Specular_IOR_Level=.2,Emission_Color=s.mix(g,'#ff5a0a','#ffc23a'),Emission_Strength=gl*7.);s.bump(n*.4+g*.6,.5,.01);m=s.done()
    Yp=Dp*depth+.004*fb(X*9,Z*9,o=3,s=2);v=np.stack([X,Yp,Z],-1).reshape(-1,3);o=fastmesh('cutface',v,gridf(nx,ny),m,True,dict(pit=Dp.ravel(),pid=Id.ravel()))
    k_=B.box(0,DP/2+.004,-HH_/2,W,DP,HH_);bd=B.mesh('cutbody',k_[0],[q for q in k_[1] if q!=(0,1,5,4)],lightbrick('x').data.materials[0]);bpy.data.objects.remove(bpy.data.objects['x']);bd.parent=o;return o,m
def flame(x,y,z,s=1.,n=60,seed=1,mat=None):
    """a tongue of fire that licks; no flicker of light, only shape"""
    m=B._M.get('fire')
    if not m:
        q=Sh('fire');l=q.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.4;f=N(q.nt,l.outputs['Facing']);tc=q.node('ShaderNodeTexCoord');_,_,zz=q.xyz(tc.outputs['Object']);q.set(Base_Color=(0,0,0,1),Emission_Color=q.ramp(zz,(0.,'#ffb01e'),(.35,'#ff6a08'),(1.,'#b81c02')),Emission_Strength=1.25,Alpha=(1.-f.ss(.05,.75))*.75*(1.-zz.ss(.35,1.0))*zz.ss(.0,.10),Roughness=1.);q.m.surface_render_method='BLENDED';m=q.done()
    v,f=B.lathe(0,0,[(.02,0),(.10,.06),(.15,.20),(.135,.38),(.09,.58),(.05,.78),(.02,.94),(.003,1.05)],16);o=B.mesh('flame',v,f,m,True);o.visible_shadow=False;r=random.Random(seed);o.location=(x,y,z);a,b=r.uniform(0,6),r.uniform(.28,.42)
    for g in range(1,n+1,2):k=1+.22*math.sin(g*b+a)+.10*math.sin(g*b*2.3+a*2);o.scale=(s*(1.1-.2*(k-1)),s,s*k);o.rotation_euler=(.10*math.sin(g*b*.7+a),.14*math.sin(g*b*.9+a),a);o.keyframe_insert('scale',frame=g);o.keyframe_insert('rotation_euler',frame=g)
    return o
def loafslice(W=.15,HH_=.155,TH=.022,seed=5):
    """a slice of bread standing up, open face to -y, middle at 0"""
    nx,ny=230,236;X,Z,Dp,Id=pits(W,HH_,nx,ny,16000,.0014,.0058,seed);t=Z/HH_+.5;hw=W/2*(.86+.14*np.clip((t-.55)/.12,0,1))*np.where(t>.72,np.sqrt(np.clip(1-((t-.72)/.29)**2,0,1))**.6,1.);d=hw-np.abs(X);keep=(d>-.0006);cr=np.clip(1-d/.006,0,1)+np.clip(1-(Z+HH_/2)/.006,0,1);s=Sh('bread');p=s.attr('pit');c=s.attr('crust');tc=s.node('ShaderNodeTexCoord');g=s.noise(tc.outputs['Object'],70,4,.6);q=s.mix(p.ss(.05,.7),s.mix(g,'#f3dfb2','#fff4d6'),'#c79a5c');s.set(Base_Color=s.mix(c.ss(.2,.8),q,'#8a4a1c'),Roughness=.9,Specular_IOR_Level=.2);s.bump(g,.3,.002);m=s.done();f=gridf(nx,ny);kk=keep.ravel();f=f[kk[f].all(1)];o=fastmesh('slice',np.stack([X,Dp*.0045,Z],-1).reshape(-1,3),f,m,True,dict(pit=Dp.ravel(),crust=np.clip(cr,0,1).ravel()))
    pr=[(float(hw[j,0]),float(Z[j,0])) for j in range(ny)][::6];ol=[(x,z) for x,z in pr]+[(-x,z) for x,z in reversed(pr)];k=len(ol);v=[(x,.0005,z) for x,z in ol]+[(x,TH,z) for x,z in ol];b=B.mesh('crust',v,[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]+[tuple(range(k,2*k))],B.plain('crustm','#a4622a',.8,bump=.4,scale=60));b.parent=o;return o
def softm(name,cols,wet=0.):
    """soil or sand behind glass, with bands of shaking: 'amp' how strong, 'dec' how fast the bands die on the way up, 't' moves them up"""
    s=Sh(name);tc=s.node('ShaderNodeTexCoord');p=tc.outputs['Object'];x,y,z=s.xyz(p);n=s.noise(p,9,6,.6);g=s.noise(p,120,3,.6);t=s.val('t',0.);amp=s.val('amp',0.);dec=s.val('dec',0.);w=((z*24.-t*7.+(x*26.).sin()*.35+n*.8).sin()).ss(.55,.95);a=(1.-(z*dec)).max(0.).min(1.)*amp;c=s.ramp(n*.5+g*.5,(.34,cols[0]),(.5,cols[1]),(.66,cols[2]));c=s.mix(w*a,c,'#fff3c4');s.set(Base_Color=c,Roughness=.9-wet*.45,Specular_IOR_Level=.3,Emission_Color='#ffd98a',Emission_Strength=w*a*.9);s.bump(g,.5,.004);return s.done()
def modeltower(k_=1.):
    """a small test block: wooden floors on four legs, so that shaking shows"""
    out=[];w=B.plain('mblock','#c8573a',.6);w2=B.plain('mblock2','#f3e6cc',.6)
    for i in range(4):o=B.mesh('mf%d'%i,*B.box(0,0,0,.20-.022*i,.16-.018*i,.055),w if i%2==0 else w2);b=o.modifiers.new('b','BEVEL');b.width=.004;out.append(o)
    return out
def plinth(x,y,w,d,hh_,mat=None):
    """a carved stone stand: base mouldings, plain middle, top slab"""
    e=.05;return T.tomesh('stand',[T.mould(T.rect(x-w/2+e,x+w/2-e,y-d/2+e,y+d/2-e),[(.07,-.05),(.07,hh_*.12),(.03,hh_*.16),(.05,hh_*.24),(-.02,hh_*.30),(-.02,hh_*.72),(.02,hh_*.76),(.05,hh_*.82),(.05,hh_-.01),(.04,hh_)],.3)],mat or redp(),.12)
def sandhill(x,y,R_,H_,dips,keys_,st=.05,name='hill'):
    """a smooth heap of loose sand. dips=[(x,y,r,depth,rim)] pressed into it, keyed by keys_=[(frame,0..1)]"""
    g=np.arange(-R_,R_+st,st);X,Y=np.meshgrid(g,g);d=np.hypot(X,Y*1.05)*(1+.05*np.sin(3*np.arctan2(Y,X)+1));Z=H_*(1-S(d,R_*.35,R_*.95))+.018*fb(X*3,Y*3,o=5,s=3)*(1-S(d,R_*.6,R_*.95))-.03*S(d,R_*.9,R_);v=np.stack([X+x,Y+y,Z],-1).reshape(-1,3);o=fastmesh(name,v,gridf(len(g),len(g)),sandm(),True);Z2=Z.copy()
    for a,b,r_,dp,rm in dips:q=np.hypot(X+x-a,Y+y-b)/r_;Z2+=-dp*(1-S(q,.55,1.05))+rm*np.exp(-((q-1.22)/.20)**2)
    o.shape_key_add(name='a');k=o.shape_key_add(name='b');k.data.foreach_set('co',np.stack([X+x,Y+y,Z2],-1).astype(np.float32).ravel())
    for f,u in keys_:k.value=u;k.keyframe_insert('value',frame=int(f))
    return o
