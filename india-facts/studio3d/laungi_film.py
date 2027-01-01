"""Laungi Bhuiyan hides his kudal in the forest and digs a water channel to his village. python3 laungi_film.py -- draft|still|film <shot> [<shot> ...]   (or Blender -b --factory-startup -P laungi_film.py -- ...)
Shot times are raw narration seconds (first word of each picture, episodes/bihar-02-laungi/words.txt); the film runs at TEMPO. draft s05@12,30 = only those frames."""
import sys,os,math,random,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,laungi as M
from lib import V
from mathutils import Matrix,Quaternion
from laungi import H,D,I,Im,K,Sh,PL,keyval,sweep,ribbon,fb,key,act,lean,reach,local,kneel,squat,Rx,Ry,Rz,S01,TAU,man,walk,give,put,chest,fist,grip,palm,expr,person,inst,P3,h,world,empty,tq,kudal,shoulder
TEMPO=1.17;FPS=24;DIR='kf-laungi'
T=[('s01n',0),('s02',3.10),('s03',5.02),('s04',6.42),('s05',8.82),('s06',11.70),('s07',13.54),('s08n',15.46),('s09',19.14),('s10',20.50),('s11',23.14),('s12n',25.62),('s13',29.30),('s14',31.70),('s15',34.18),('s16',37.22),('s17n',39.94),('s18',43.26),('s19',45.22),('s20',46.94),('s21',49.78),('s22',51.76),('s23',53.22),('s24',55.22),('s25n',58.34),('s26',60.90),('s27',63.22),('s28n',64.40),('s30',67.78),('s31n',69.74),('s32',72.10),('s33',73.62),('s34',75.62),('s35',77.66),('s36',81.30),('s37',83.86),('s38',86.38),('s39',87.98),('s40',90.10),('s41',91.90),('end',95.3)]
F={a:(round(t/TEMPO*FPS),round(T[i+1][1]/TEMPO*FPS)) for i,(a,t) in enumerate(T[:-1])}
N=lambda s:F[s][1]-F[s][0]
RAW=dict(T)
def at(s,raw):return max(1,min(N(s),int((raw-RAW[s])/TEMPO*FPS)+1))          # frame inside shot s of a raw narration time
def go(lens,n,*k,e=B.ease,fstop=None):
    c=B.cam(lens,fstop);c.data.clip_end=20000;c.data.clip_start=.03;B.move(c,list(k),1,n,e);return c
lin=lambda k:k
def bump(i,a,b,c,d):return S01((i-a)/max(1,b-a))*(1-S01((i-c)/max(1,d-c)))
def lie(P,sp,p,i,c,d,x=(0,-1,-.1),R=-.30,L=.12,hands='RL',curl=.88):
    """the kudal held in both hands with the grip point at c and the shaft along d (person space)"""
    d=V(d).normalized();put(P,sp,i,c,tq(d,x))
    for S_,s in(('R',R),('L',L)):
        if S_ in hands:xx=1 if S_=='L' else -1;fist(p,S_,V(c)+d*s,curl,tuple(d if S_=='R' else -d),(0,-.6,-1),(xx*.9,.35,.2))
def heap(x,y,k=5,s=.8,seed=3):
    """a pile of thorn cuttings"""
    r=random.Random(seed);pr=M.ferns(3,seed+40)
    for i in range(k):o=inst(pr[i%3],(x+r.uniform(-.22,.22),y+r.uniform(-.14,.14),h(x,y)-.02),r.uniform(0,360),s*r.uniform(.8,1.1))
def armup(p,S_,t,fing=(0,-.2,1),face=(0,-1,0),curl=.12):
    """an open hand held at t with the palm to the front"""
    x=1 if S_=='L' else -1;Q=p.handq(S_,V((-x,0,.1)),V(fing));p.arm(S_,p.gripwr(S_,V(t),Q),Q,V((x*.6,.4,-.9)));p.curl(S_,curl,thumb=.1,spread=4)
FOREST=dict(bush=95,tree=40,big=16,lv=120)
# ================= the hook: a hidden kudal =================
def hidespot(n,lk={},**k):
    world(M.dry,dict(az=228,elev=42,**lk),dict(seed=1),near=(-6,6,-3,12),fine=.08,clear=((0,.1,1.5),(.0,-1.9,1.25),(.75,-.35,.55)),**{**FOREST,**k});heap(.86,-.30,5,.62,3)
def s01(n):
    hidespot(n);P=person('lb1');X0,Y0,A=-.10,.12,12;P.root.location=(X0,Y0,0);P.root.rotation_euler.z=math.radians(A);bpy.context.view_layer.update();sp=kudal(P);f1=int(n*.36);br=M.branch(4,1.05);b2=M.branch(9,.9);inst(b2,(.50,-.62,.05),14);b2.hide_render=True
    b0,b1=V((-.24,-.60,.11)),V((-.16,-.50,.33))
    def T_(i):return S01((i-f1)/7),S01((i-f1-7)/(n*.26))
    G=lambda i:b0.lerp(b1,T_(i)[1])+V((0,-.02,.10))*math.sin(math.pi*T_(i)[1])
    def fn(p,i,m,t):
        k=S01((i+5)/(f1+2));u,d=T_(i);kneel(p,50+4*u-10*d,.33);c=V((-.10+.56*k,-.50,.165-.040*k));dr=V((.97,.05,-.05));lie(P,sp,p,i,c,dr,(0,-1,.05),-.34+.02*k,-.06,'RL' if u<=0 else '')
        if u>0:g=G(i);a=c+dr*-.32;fist(p,'R',a.lerp(g,u),.85,(1,0,-.1),(0,-.7,-1),(-1,.3,.1));fist(p,'L',(c+dr*-.06).lerp(g+V((.19,-.01,.0)),u),.85,(-1,0,.1),(0,-.7,-1),(1,.3,.1))
        lk=S01((i-n*.74)/7);p.look(V((.30,-.9,.30)).lerp(V((-1.3,-1.6,1.0)),lk),.62);p.face(0,-10*lk,-6,0,5*lk)
    act(P,1,n,fn,.2);expr(P,[(1,.5),(n,.9)],'worry');R_=Matrix.Rotation(math.radians(A),3,'Z')
    for i in range(1,n+1):u,d=T_(i-1);w=V((X0,Y0,0))+R_@((G(i-1)+V((-.05,0,0)))*P.h);key(br,i,loc=w,rot=(.15*d,.13*d,math.radians(-14+20*d)))
    go(36,n,(0,(-.34,-2.02,.70),(.12,-.15,.48)),(1,(-.16,-1.82,.74),(.16,-.15,.52)))
def s02(n):
    hidespot(n);br=M.branch(4,1.05);br.location=(.35,-.30,.10);P=person('lb1')
    def fn(p,i):
        k=1-S01((i-n*.34)/11);p.set('neck',Rz(26*k),Rx(2));p.set('head',Rz(28*k),Rx(1));p.set('chest',Rz(12*k))
        for S_,x in H.SD:p.hang(S_,13,6+10*math.sin(i*.25)*x,26,.10)
        p.face(0,16*k-4*(1-k),0,0,5)
    inst(br,(.62,1.55,.05),20);br.hide_render=True;heap(.95,1.7,5,.62,4);walk(P,n,[(.02,1.30,0),(-.12,-.35,0)],fn);expr(P,[(1,.8),(n,.35)],'worry');go(36,n,(0,(-.42,-.62,1.40),(.08,1.3,1.18)),(1,(-.40,-2.22,1.44),(-.08,-.3,1.22)),e=lin)
# ================= at home =================
def yard(n,light=M.dry,lk=None,seed=2,dc='#3c6f68',door=0.,cl=(),x=0.,y=.9,plinth=False,**k):
    s,m=world(light,lk or dict(az=222,elev=44),dict(seed=3),near=(-6,6,-4,7),fine=.12,clear=((0,0,3.4),(0,3.2,4.4),*cl),**{**dict(bush=26,tree=18,big=12,lv=20,grs=40,peb=260,mid=160,x0=3.6),**k});w=M.house(5.4,3.6,seed,door=door,verandah=False,hide=False,dc=dc,plinth=plinth);w.location=(x,y,0);return s
def s03(n):
    yard(n,lk=dict(az=218,elev=40),door=1.25,y=.62);P=person('son');P.root.location=(.26,-.06,0);P.root.rotation_euler.z=math.radians(-30);bpy.context.view_layer.update();L=local(.26,-.06,0,-30,P.h);sp=kudal();f=int(n*.30);a=V((-.26,.32,.45));d0=V((.03,.20,1)).normalized()
    top=lambda i:V((0,0,0)).lerp(V((.02,-.16,.26)),S01((i-f)/(n*.6)))
    R0=tq(-d0,(0,-1,.1))
    for i in range(1,n+1):
        k=S01((i-f)/(n*.6));sp.rotation_mode='QUATERNION';d=d0.lerp(V((.20,.05,1)),k*.8).normalized();sp.location=a+top(i)+V((0,0,.18));sp.rotation_quaternion=tq(-d,(0,-1,.1));sp.keyframe_insert('location',frame=i);sp.keyframe_insert('rotation_quaternion',frame=i)
    def fn(p,i,m,t):
        k=S01((i-f+1)/(n*.6));u=S01((i+3)/(f+2));d=d0.lerp(V((.20,.05,1)),k*.8).normalized();g=a+top(i+1)+V((0,0,.18))+d*.30;w=g+V((.12,-.10,.10))*(1-u);R=Matrix.Rotation(math.radians(30),3,'Z');fist(p,'R',L(w),.35+.5*u,tuple(R@d),tuple(R@V((-.4,.9,0))),(-1,.2,-.5));p.hang('L');p.look(L(g).lerp(L((-1.8,-1.6,1.5)),S01((i-n*.5)/8)),.75);p.face(0,-6*S01((i-n*.5)/8),-3,0,3)
    act(P,1,n,fn,.3);expr(P,[(1,.6),(n,.9)],'worry');go(37,n,(0,(-.34,-2.0,1.16),(.02,.2,1.04)),(1,(-.22,-1.85,1.26),(.06,.2,1.16)))
def room(n,door=-.52):
    M.dry(az=20,elev=52,fill=.80,strength=5.5);import nainsingh as X;X.room(3.3,3.0,2.45,winx=door,wz=0,ww=1.02,wh=1.95,mat=M.mudw());B.mesh('fl',*B.box(0,0,-.02,3.3,3.0,.03),B.ground('floorm',('#7a4630','#a5674a','#c08a64'),1.2,.4,.02));M.setland(seed=3);B.mesh('yard',*B.box(0,9,-.25,40,15,.2),M.earthm());w=M.house(5.2,3.6,5,hide=False);w.location=(-2.,9.,0);B.scatter(M.ferns(),[(-3.2,5.4,0),(1.2,6.5,0),(2.4,5.2,0)],'b',1.,1.7);X.area((.6,-1.7,2.2),(0,.4,.9),(1.6,1.4),62);X.area((-.8,-2.0,1.0),(0,.2,.5),(1.2,.8),22)
def s04(n):
    room(n);c=M.cot(1.95,.84,.46);c.location=(.18,-.38,0);P=person('son');P.root.location=(.42,.52,0);bpy.context.view_layer.update();sp=kudal(P);f=int(n*.55);L=local(.42,.52,0,0,P.h)
    k_=K();k_.add(B.box(.72,-.38,.45,.42,.62,.10),PL('quilt','#8c3a4a',.95,bump=.6,scale=20));k_.add(B.box(.72,-.38,.55,.40,.60,.06),PL('quilt2','#d9b45a',.95,bump=.6,scale=20));q=k_.build('quilt');b=q.modifiers.new('b','BEVEL');b.width=.03;b.segments=3
    def fn(p,i,m,t):
        k=S01((i-1)/f);kneel(p,38-14*S01((i-f-2)/9),.30);g=V((-.13,-.40-.24*k,.30-.12*k));d=V((-.05,-1,-.05));lie(P,sp,p,i,g,d,(-1,0,.1),-.30,.0,'RL' if i<f+2 else 'R')
        if i>=f+2:fist(p,'L',g.lerp(V((.26,-.50,.58)),S01((i-f-2)/8)),.4,(-1,0,.1),(0,-1,-.3))
        u=S01((i-f-4)/8);p.look(V((-.1,-1.3,.2)).lerp(V((-1.3,-.5,1.0)),u),.7);p.face(0,-8*u,-8*(1-u),0,4)
    act(P,1,n,fn,.2);expr(P,[(1,.6),(n,.9)],'worry')
    Q=person('lb1');Q.root.location=(-.50,1.30,0);Q.root.rotation_euler.z=math.radians(12);j=int(n*.18)
    def fq(p,i,m,t):k=S01((i-j)/10);p.look(V((.55,-1.2,.45)),.35+.55*k);grip(p,'R',V((-.30,-.12,1.32)),.4,(0,0,1),(-.4,-.9,0));p.hang('L');p.face(0,6*k,-6*k,2*S01((i-f)/6),8*k)
    act(Q,1,n,fq,.4);expr(Q,[(1,.2),(j,.3),(f,1.1),(n,1.2)],'worry');go(33,n,(0,(-.06,-2.45,.66),(.02,.2,.86)),(1,(-.06,-2.20,.70),(.02,.2,.90)))
# ================= the village laughs, lightly =================
def wellside(n,**k):
    world(M.dry,dict(az=212,elev=48,**k.pop('lk',{})),dict(seed=5),near=(-7,7,-4,10),fine=.12,clear=((0,0,2.6),(0,3.0,3.8),(-6,12,5),(5,14,5),(0,18,4)),bush=26,tree=14,big=12,lv=20,grs=60,peb=300,x0=3.2,**k);M.village([(-5.6,11,14),(4.8,13.5,-12),(-.4,19,4)],1)
def s05(n):
    wellside(n);M.well(.45,3.1);bp=M.brasspot();bp.location=(1.25,2.35,.72 if 0 else 0.0);P=person('lb1');ho=shoulder(P)
    walk(P,n,[(-1.30,.85,0),(.52,-.22,0)],lambda p,i:(ho(p,i),p.hang('L',9,3+8*math.sin(i*.24),20),p.set('neck',Rz(-18),Rx(5)),p.set('head',Rz(-16),Rx(4)),p.face(.05,-4,-5,0,-1)));expr(P,[(1,.35),(n,.5)],'stern')
    def lau(tg,ph,sh=1.):
        def fn(p,i,L):p.look(L(tg(i)),.85);p.add('head',Rz(9*sh*math.sin(i*.42+ph)));p.add('chest',Rx(2.5*abs(math.sin(i*.45+ph))));p.face(0,0,0,5+4*math.sin(i*.8+ph),6)
        return fn
    tg=lambda i:(-1.3+1.82*i/n,.8-1.0*i/n,1.45)
    for kd,x,y,rz,ph in(('n1',-1.05,2.75,14,0),('n3',-.36,2.35,2,2.),('n2',.95,2.15,-18,1.),('n4',1.62,2.7,-28,3.)):
        q=man(kd,x,y,0,rz,n,lau(tg,ph));expr(q,[(1,.8),(n,1.15)])
    go(36,n,(0,(-.55,-2.25,1.42),(-.55,.8,1.12)),(1,(.30,-2.65,1.44),(.24,.4,1.10)))
def crackfield(n,lk={},clr=((0,0,3.4),),**k):
    s,m=world(M.dry,dict(az=222,elev=42,**lk),dict(seed=7,rough=.5),near=(-4,4,-3,9),fine=.10,clear=clr,**{**dict(bush=22,tree=22,big=12,lv=0,grs=30,peb=120,x0=2.6),**k});fz=np.linspace(-4,4,100),np.linspace(-3,8,140);X,Y=np.meshgrid(*fz);import nainsingh as X_;M.fastmesh('crk',np.stack([X,Y,M._L['f'](X,Y)+.012],-1).reshape(-1,3),M.gridf(100,140),D.crackm('crackr',('#6e3a24','#a9623f','#cf9468'),2.6))
def s06(n):
    crackfield(n);M.village([(-6.5,24,14),(6.,27,-12),(-.4,34,4)],1);P=person('lb1');ho=shoulder(P);f=int(n*.42)
    def fn(p,i,m,t):k=S01((i-1)/f);p.set('hips',Rz(-26*(1-k)));ho(p,i);p.hang('L');p.set('neck',Rz(-12*(1-k)),Rx(3-3*k));p.set('head',Rz(-10*(1-k)),Rx(3-4*k));p.face(-.1*k,0,-4+5*k,0,3)
    act(P,1,n,fn,.4);expr(P,[(1,.6),(n,.7)],'stern');go(42,n,(0,(-.22,-2.5,1.46),(-.02,0,1.34)),(1,(-.08,-1.62,1.50),(-.02,0,1.44)))
# ================= the water that goes past =================
def s07(n):
    M.rainy(n,az=205);M.setland(seed=2);M.land((-6,6,-3,12),.10,M.earthm('earth',.8,.25));M.cover(clear=((0,0,1.7),(.9,.9,.8),(-1.,.8,.8)),seed=4,bush=60,tree=26,big=12,lv=40,peb=300);D.rain(0,.6,0,3.2,n=n,count=2300,hh=7.,speed=9.,eye=(((0,-2.),),1.55),alpha=.5);P=person('lb1');M.goats([(-.72,.55,28,'white',1.05,'look'),(.80,.75,-30,'brown',1.1,'chew'),(.35,1.7,20,'black',1.,'look')],n)
    k_=K();P_=[(0,0,0),(0,0,1.0)];k_.add(B.tube((0,0,-.95),(0,0,1.02),.013,.011,8),PL('stk','#7a5332',.85,bump=.5,scale=20))
    for i in range(18):a=i*TAU/18;b=a+TAU/18;c=(a+b)/2;R=.56;k_.add(([(0,0,1.06),(math.cos(a)*R,math.sin(a)*R,.93),(math.cos(c)*R*1.12,math.sin(c)*R*1.12,.88),(math.cos(b)*R,math.sin(b)*R,.93)],[(0,1,2,3)]),PL('palmu%d'%(i%2),('#7f8a3c','#97a04c')[i%2],.7))
    um=give(P,k_.build('umbr'))
    def fn(p,i,m,t):k=S01((i-3)/14);g=chest(p,-.17,-.27,-.02);fist(p,'R',g,.9,(.03,.10,1));put(P,um,i,g,(-.02,.10,i*.004));p.hang('L');p.set('neck',Rz(8+14*k),Rx(5));p.set('head',Rz(8+16*k),Rx(5));p.face(0,10*k,-8,0,5)
    act(P,1,n,fn,.5);expr(P,[(1,.4),(n,.8)],'worry');go(38,n,(0,(-.12,-2.15,1.42),(.0,0,1.33)),(1,(-.02,-1.90,1.46),(.0,0,1.36)))
def valley(n,mode='river'):
    """hill at the back, village in front on the left, river on the right. All sizes are pressed together: the real way is about three kilometres"""
    f0=lambda x,y:62*np.exp(-(((x+8)/62)**2+((y-250)/62)**2))*(1+.22*fb(x*.022,y*.022,o=5,s=3))+34*np.exp(-(((x-120)/70)**2+((y-300)/60)**2))+26*np.exp(-(((x+130)/60)**2+((y-290)/70)**2))+1.4*fb(x*.02,y*.02,o=4,s=6)+.055*np.maximum(0,y)*M.S(y,0,60)-0.0
    riv=lambda y:46+13*np.sin(y*.022)+.10*y
    rl=lambda y:-3.2+.050*np.maximum(0,y)*M.S(y,0,60)
    gl=M.smooth([(-6,236,0),(2,205,0),(-3,178,0),(8,150,0),(26,126,0),(38,104,0),(47,84,0),(riv(66),66,0)],12);G=np.array([(q.x,q.y) for q in gl])
    ch=M.smooth([(2,196,0),(-12,170,0),(-4,146,0),(-20,122,0),(-9,98,0),(-24,76,0),(-12,54,0),(-17,37,0)],14);C=np.array([(q.x,q.y) for q in ch]);cz=np.interp(np.linspace(0,1,len(C)),[0,1],[0,1])
    path=G if mode=='river' else C
    def dist(x,y,P):
        s=x.shape;x,y=x.ravel(),y.ravel();d=np.full(x.shape,1e9);ix=np.zeros(x.shape,int)
        for i in range(0,len(P)):q=np.hypot(x-P[i,0],y-P[i,1]);m=q<d;d[m]=q[m];ix[m]=i
        return d.reshape(s),ix.reshape(s)
    zc=f0(C[:,0],C[:,1]);zc=np.minimum.accumulate(zc);zg=np.minimum.accumulate(f0(G[:,0],G[:,1]))
    pd=(-17,30,9.,7.)
    def f(x,y):
        x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float));z=f0(x,y);d=np.abs(x-riv(y));z=z*(M.S(d,6,17))+(rl(y)-1.5)*(1-M.S(d,6,17));dg,ig=dist(x,y,G);z=z-2.4*np.exp(-(dg/3.4)**2)*(mode=='river')*M.S(d,3,12)
        if mode!='river':dc,ic=dist(x,y,C);kk=1-M.S(dc,1.7,2.7);z=z*(1-kk)+(zc[ic]-2.2)*kk+.8*np.exp(-((dc-4.)/1.0)**2)
        q=np.hypot((x-pd[0])/pd[2],(y-pd[1])/pd[3]);return z-1.7*(1-M.S(q,.75,1.05))+.5*np.exp(-((q-1.15)/.1)**2)
    M._L.update(f=f,chan=None,w=0,pond=None);return f,riv,rl,G,zg,C,zc,pd
def valleyland(n,mode,wetk,green=0.,hot=0):
    E_=M.HOT if hot else M.EARTH
    f,riv,rl,G,zg,C,zc,pd=valley(n,mode);s=Sh('vland');p=s.pos();x,y,z=s.xyz(p);a=s.noise(p,.03,8,.62);b=s.noise(p,.35,6,.65);g=s.noise(p,2.2,4,.6);c=s.ramp(a*.35+b*.40+g*.25,(.38,E_[0]),(.50,E_[1]),(.62,E_[2]));fr=(a*.55+b*.25+z*.012).ss(.50,.62);c=s.mix(fr*.85,c,s.ramp(b*.6+g*.4,(.36,'#3f4d22'),(.52,'#66702f'),(.66,'#97914a')));nz=s.xyz(s.g.outputs['Normal'])[2];c=s.mix((1.-nz.ss(.60,.86))*.7,c,'#8a4a2c');c=s.mix(wetk*.40,c,'#4a2a1a');s.set(Base_Color=c,Roughness=.92-.3*wetk,Specular_IOR_Level=.2);s.bump(b*.6+g*.5,.8,.5);m=s.done()
    L2,L3=((-420,420,-420,640,6.),(-3600,3600,-4200,2600,60.)) if hot else ((-420,420,-60,640,6.),(-3000,3000,-300,2600,50.))
    for i,(a_,b_,c_,d_,st) in enumerate(((-75,95,2,262,.75),L2,L3)):
        nx,ny=int((b_-a_)/st)+1,int((d_-c_)/st)+1;X,Y=np.meshgrid(np.linspace(a_,b_,nx),np.linspace(c_,d_,ny));Z=f(X,Y)
        if i:q=((-75,95,2,262),L2[:4])[i-1];g_=st*1.05;Z=np.where((X>q[0]+g_)&(X<q[1]-g_)&(Y>q[2]+g_)&(Y<q[3]-g_),Z-(5. if i==1 else 40.),Z)
        M.fastmesh('vl%d'%i,np.stack([X,Y,Z],-1).reshape(-1,3),M.gridf(nx,ny),m)
    r=random.Random(4);M.leafcols(0);pt=[]
    while len(pt)<560:
        x,y=r.uniform(-120,130),r.uniform(20,270)
        if abs(x-float(riv(y)))<13 or np.hypot(G[:,0]-x,G[:,1]-y).min()<6 and mode=='river' or np.hypot(C[:,0]-x,C[:,1]-y).min()<7 and mode!='river' or (y<96 and -46<x<20 and r.random()<.93) or r.random()>.25+.75*M.S(y,60,170):continue
        pt.append((x,y,h(x,y)-.2))
    if hot:
        pt=[q for q in pt if np.hypot(G[:,0]-q[0],G[:,1]-q[1]).min()>10 and not(8<q[0]<62 and 50<q[1]<150)];M.village([(13,71,24),(23,60,-30),(9,84,-8),(-4,76,40)],2,1.6)
        pt+=[(x,y,h(x,y)-.2) for x,y in((r.uniform(-240,240),-r.uniform(-14,1)**2*1.6+10) for _ in range(170)) if abs(x-float(riv(y)))>14 and not(-50<x<22 and y>-6)]
    B.scatter(B.trees(4,5)+M.thorntrees(2),pt,'vt',.8,1.5,5)
    M.village([(-30,44,20),(-27,56,-15),(-36,66,30),(-3,40,-24),(1,52,14),(-41,52,60),(-34,33,8),(5,64,-20)],1,1.6)
    return f,riv,rl,G,zg,C,zc,pd
def s08(n):
    M.rainy(n,az=205,strength=2.4,D_=900);f,riv,rl,G,zg,C,zc,pd=valleyland(n,'river',1.);ys=np.linspace(4,262,120);mr=M.flowm=D.flowmat('rivw',.30,.35,('#2f6a84','#5fa2b4','#eaf6f4'));ribbon('riv',[(float(riv(y)),y,float(rl(y))-.35) for y in ys][::-1],19.,mr,0.,7);D.run(mr,n,9.)
    p=[(a,b,z-1.55) for (a,b),z in zip(G,zg)];k=len(p);p=[(a,b,min(z,99) if i<k-14 else z) for i,(a,b,z) in enumerate(p)];p[-1]=(p[-1][0],p[-1][1],float(rl(G[-1][1]))-.30);p=[(a,b,max(z,float(rl(b))-.30)) for a,b,z in p];mw=D.flowmat('hillw',.45,.75,('#3a86a6','#7cc0d2','#ffffff'),emit=.10,soft=3.);o=ribbon('hw',p,[2.6+2.4*i/k for i in range(k)],mw,.0,5);D.run(mw,n,16.);fr=at('s08',18.1);keyval(mw,'front',[(1,o['len']*.22),(fr,o['len']+4),(n+1,o['len']+4)])
    M.curt=D.curtain([(-90,330)],0,n,150,170,1,.22,'#c4d0c8');go(35,n,(0,(-6,-14,33),(4,112,7)),(1,(4,-4,30),(12,106,7)))
def s09(n):
    crackfield(n,dict(rot=.5),((0,0,2.2),));r=random.Random(2)
    st=B._hide(maize(3,.42,True));B.scatter([st],[(r.uniform(-2.6,2.6),r.uniform(.9,6),0) for _ in range(46)],'stub',.6,1.0,2);P=person('lb1');cl=give(P,Im.lump(.045,PL('clod2','#b56c42',.95,bump=.6,scale=20),5));cl.hide_render=False;cl.hide_viewport=False
    def fn(p,i,m,t):
        squat(p,22,.34);k=S01(i/(n*.75));c=V((-.02,-.46,.66));a=math.sin(i*.9)*.012
        palm(p,'L',c+V((.035,.0,-.035)),(-.7,-.7,.05),True,.45);fist(p,'R',c+V((-.02+a,.01,.035)),.55-.1*k,(-.2,-.5,1),(.8,-.6,-.3),(-1,.3,-.4));put(P,cl,i,c+V((.01,-.02,.0)),(i*.2,0,0));cl.scale=(P.h*max(.05,1-1.0*k),)*3;cl.keyframe_insert('scale',frame=i+1);u=S01((i-n*.62)/8);p.set('neck',Rx(12-10*u));p.set('head',Rx(10-9*u));p.face(0,0,-15+13*u,0,7)
    act(P,1,n,fn,.2);expr(P,[(1,.7),(n,1.)],'worry');M.lumps(lambda f:(.02,-.44,.60),n,2.2,(.008,.022),1,n,.03);go(38,n,(0,(-.10,-2.05,.98),(0,-.05,.82)),(1,(-.04,-1.80,.98),(0,-.05,.86)))
def maize(k=6,H_=.9,dryk=False,seed=2,name='mz'):
    """a few thin maize plants, about a metre square"""
    r=random.Random(seed);q=K();st=PL('mzs'+str(dryk),'#a08a48' if dryk else '#8f9a44',.8);lf=PL('mzl'+str(dryk),'#b89a58' if dryk else '#94a03e',.7);l2=PL('mzm'+str(dryk),'#8f7440' if dryk else '#b3ae58',.7)
    for i in range(k):
        x,y=r.uniform(-.45,.45),r.uniform(-.45,.45);hh=H_*r.uniform(.7,1.1);bx,by=r.uniform(-.06,.06),r.uniform(-.06,.06);q.add(B.tube((x,y,0),(x+bx,y+by,hh),.011,.006,6),st)
        for j in range(3 if dryk else 7):
            t=.18+j*.115+r.uniform(-.02,.02);a=j*math.pi+r.uniform(-.6,.6);c=V((x+bx*t,y+by*t,hh*t));d=V((math.cos(a),math.sin(a),0));L=hh*r.uniform(.30,.44);w=V((-d.y,d.x,0))*.022;P_=[c,c+d*L*.45+V((0,0,L*.38)),c+d*L*.85+V((0,0,L*.25)),c+d*L*1.12+V((0,0,-L*.12))];W=[.5,1,.7,.05]
            for u in range(3):q.add(([tuple(P_[u]-w*W[u]),tuple(P_[u]+w*W[u]),tuple(P_[u+1]+w*W[u+1]),tuple(P_[u+1]-w*W[u+1])],[(0,1,2,3)]),lf if j%2 else l2)
        if not dryk:q.add(B.tube((x+bx,y+by,hh),(x+bx,y+by,hh*1.14),.010,.003,5),PL('mzt','#d3b868',.8))
    return q.build(name)
def s10(n):
    world(M.dry,dict(az=222,elev=46,rot=.8),dict(seed=8),near=(-6,6,-4,10),fine=.12,clear=((0,1,2.4),(2.6,5.6,4.4),(0,5,2.6)),bush=26,tree=16,big=12,lv=16,grs=60,peb=260,x0=2.4);M.village([(-7.5,17,16),(-2.5,24,-6)],1);b=Im.bus(8.4);b.location=(3.5,8.6,0);b.rotation_euler.z=math.radians(-34)
    fw=int(n*.30)
    for kd,a,z,ph in(('y2',(-.62,2.35,0),(-.72,.30,0),0),('y3',(.72,3.1,0),(.80,.95,0),1.),('y1',(.02,1.75,0),(-.02,-.30,0),2.)):
        P=person(kd)
        def fn(p,i,kd=kd,ph=ph):
            p.set('neck',Rz(4*math.sin(i*.1+ph)));p.face(0,0,0,0,2)
            for S_,x in H.SD:fist(p,S_,chest(p,x*.105,-.150,.085),.8,(0,.2,1),(-x*.5,-.6,-.4),(x*.8,.3,-1))
            if kd=='y1':
                k=bump(i,fw,fw+8,n+20,n+30);w=chest(p,.30,-.16,.44+.0*k)+V((.05*math.sin(i*.8),0,0));g=chest(p,.105,-.15,.085).lerp(w,k)
                if k>.02:armup(p,'L',g,(.10*math.sin(i*.8),-.1,1),curl=.1)
        walk(P,n,[a,z],fn);expr(P,[(1,.3),(n,.6)])
    go(35,n,(0,(-.10,-.55,1.50),(.0,1.8,1.16)),(1,(-.06,-2.72,1.52),(.0,.2,1.18)),e=lin)
# ================= the idea =================
def pasture(n,clr,near=(-5,5,-2.5,9),fine=.07,wetk=.75,light=M.wet,lk=None,**k):
    s,m=world(light,lk or dict(az=215,elev=44,strength=4.4,fill=.72),dict(seed=6,rough=.45),near=near,fine=fine,wetk=wetk,green=.12,clear=clr,**{**dict(bush=34,tree=22,big=12,lv=16,grs=130,peb=260,x0=2.4),**k});return s,m
RILL=[(-1.7,.10),(-1.0,-.12),(-.45,-.30),(.05,-.34),(.6,-.24),(1.2,-.05),(1.9,.25)]
def s11(n):
    pasture(n,((0,.2,1.6),(-1.1,.7,.8),(1.1,.8,.8)));P=person('lb1');P.root.location=(0,.25,0);bpy.context.view_layer.update();st=M.stick(P,1.0);M.goats([(-.92,.62,30,'white',1.0,'look'),(1.05,.9,-26,'black',1.05,'graze'),(.95,2.3,200,'brown',1.,'graze'),(-1.5,2.2,60,'brown',1.0,'graze')],n);G=[(-.42,-.56,0),(-.22,-.62,0),(0,-.66,0),(.16,-.70,0),(.34,-.72,0)]
    p_,L_=M.groove(G,.045,n,[(1,.05),(n,.80)],name='gr1');kd,nk=M.goat('brown',.62);kd.location=(.42,.02,0);kd.rotation_euler.z=math.radians(-18);[key(nk,f,rot=(.35+.10*math.sin(f*.3),0,.2*math.sin(f*.13))) for f in range(1,n+2,3)]
    L=local(0,.25,0,0,P.h)
    def fn(p,i,m,t):kneel(p,24,.27);u=.05+.75*i/n;j=min(len(p_)-1,int(u/L_*len(p_)));q=L(p_[j]);M.hold(p,st,i,q,chest(p,-.13+.16*i/n,-.36,-.17),P);palm(p,'L',L((.42,.02,.36)),(.2,-1,-.1),False,.3);k=S01((i-n*.62)/9);p.look(V((0,-1.1,.25)).lerp(V((.35,-1.6,.95)),k),.55);p.face(0,6*k,-8+7*k,0,4+5*k)
    act(P,1,n,fn,.2);expr(P,[(1,.15),(int(n*.6),.2),(n,.8)]);go(36,n,(0,(-.22,-2.10,.92),(.04,.05,.62)),(1,(-.08,-1.88,.86),(.04,.05,.66)))
def s12(n):
    pasture(n,((0,.6,1.6),(0,-.9,1.6)),fine=.05);M.village([(-3.4,15,16),(3.2,19,-10),(.2,25,4)],1,1.);mw=D.flowmat('rl',2.4,.35,('#3f7f96','#74b0c4','#f0f8fa'));p=[(x,y,h(x,y)+.030) for x,y in RILL];p=M.smooth(p,10);bed=PL('rbed','#5a2f1c',.6);
    ribbon('rb',[(a.x,a.y,a.z-.008) for a in p],.25,bed,0.,3);o=ribbon('rill',p,.17,mw,0.,5);D.run(mw,n,.9)
    for s in(1,-1):sweep('bk',[(a.x,a.y+s*.115,a.z-.006) for a in p],[.028*(1+.4*math.sin(i*1.3+s)) for i in range(len(p))],PL('rbk','#8f4f30',.9,bump=.6,scale=20),7)
    G=[(-.16,-.33,0),(-.12,-.50,0),(-.24,-.68,0),(-.16,-.88,0),(.02,-1.05,0),(.10,-1.28,0),(.04,-1.6,0)];f1=int(n*.62);q_,L_=M.groove(G,.075,n,[(1,.10),(f1,1.02),(n+1,1.10)],z=.016,name='gr2')
    m2=D.flowmat('bw2',3.4,.35,('#3f7f96','#74b0c4','#f0f8fa'),soft=.10);w2=ribbon('w2',[(a.x,a.y,a.z+.012) for a in q_],.078,m2,0.,5);D.run(m2,n,.7);keyval(m2,'front',[(1,-.2),(int(n*.18),0),(int(n*.92),1.12),(n+1,1.15)])
    P=person('lb1');P.root.location=(-.02,.42,0);bpy.context.view_layer.update();st=M.stick(P,.75);L=local(-.02,.42,0,0,P.h)
    def fn(p,i,m,t):
        u=min(1.02,.10+.92*min(1,i/f1));kneel(p,30+8*S01(i/f1)*(1-S01((i-f1)/12)),.30);j=min(len(q_)-1,int(u/L_*len(q_)));k=S01((i-f1)/9);q=L(q_[j])+V((0,0,.12*k));d=V((-.10,.62,.75)).normalized();g=q+d*.42;fist(p,'R',g,.78,tuple(d),(.7,-.7,-.3),(-1,.3,-.3));put(P,st,i,q+d*.22,tq(d,(1,0,0)));p.q.update();palm(p,'L',L((.30,.10,.20)),(.1,-1,-.1),False,.2) if 0 else M.H.Pose.hang(p,'L',8,20,40);e=S01((i-f1-2)/8);p.look(V((0,-1.6,.25)).lerp(V((0,-2.4,.95)),e),.62);p.face(-.1*e,0,-8+7*e,0,5+5*e)
    act(P,1,n,fn,.2);expr(P,[(1,.2),(f1,.35),(n,1.05)]);go(37,n,(0,(.30,-2.20,1.10),(-.04,-.10,.42)),(1,(.10,-2.25,1.04),(-.02,.0,.50)))
# ================= one: the way =================
def s13(n):
    world(M.dry,dict(az=226,elev=44),dict(seed=9),near=(-6,6,-4,14),fine=.10,clear=((0,0,.95),(0,2.2,.95),(0,-2.2,1.2)),**{**FOREST,'bush':150,'tree':60,'x0':1.0});P=person('lb1');st=M.stick(P,1.0);b=M.branch(7,.95);b.location=(1.12,1.30,.86);f=int(n*.34)
    for i in range(1,n+1):k=bump(i,1,f,f+8,f+22);key(b,i,rot=(0,.02,math.radians(180+4-46*k)))
    def fn(p,i):
        k=bump(i,-6,f-6,f+4,f+14);g=chest(p,-.19,-.25,-.10);fist(p,'R',g,.85,(.02,-.08,1),(.6,-.8,0));put(P,st,i,g,(.06,0,0));p.hang('L');a=chest(p,.27,-.34,-.17)
        if k>.02:grip(p,'L',chest(p,.24,-.10,-.35).lerp(a,k),.4,(0,-.2,1),(-.3,-1,.1))
        s=math.sin((i-f-4)*.13)*S01((i-f)/8);p.set('neck',Rz(20*s),Rx(-2));p.set('head',Rz(24*s),Rx(-3));p.face(0,12*s,3,0,4)
    walk(P,n,[(.02,2.0,0),(-.10,-.15,0)],fn);expr(P,[(1,.2),(n,.45)]);go(36,n,(0,(-.24,-.10,1.44),(.05,2.0,1.16)),(1,(-.30,-2.15,1.46),(-.06,-.1,1.16)),e=lin)
def s14(n):
    world(M.dry,dict(az=215,elev=50),dict(seed=11,rough=.3),near=(-4,4,-3,8),fine=.06,clear=((0,0,1.9),),bush=50,tree=26,big=12,lv=0,grs=40,peb=0,x0=1.9);P=person('lb1');y0=.55;P.root.location=(-.10,y0,0);bpy.context.view_layer.update();st=M.stick(P,1.35);L=local(-.10,y0,0,0,P.h);r=random.Random(3)
    B.mesh('pad',*B.lathe(0,-.42,[(.001,.030),(.82,.030),(.92,.012),(1.02,-.03)],60),B.ground('padm',('#a5764a','#c4976a','#dab88a'),2.2,.4,.01),True)
    for q in M._L,:q['f0']=q['f'];q['f']=lambda x,y,f=q['f']:np.where(np.hypot(np.asarray(x,float),np.asarray(y,float)+.42)<.86,.030,f(x,y))
    sm=B.stones(5,9,B.ground('hst',('#5c3a28','#8a5c40','#b58a66'),3.,.6,.03),.5)
    for i in range(24):a=r.uniform(0,TAU);q=.155*math.sqrt(r.random());z=.03+max(0,.13-q*.8)*r.random();inst(sm[i%5],(.44+math.cos(a)*q,-.02+math.sin(a)*q*.7,z),r.uniform(0,360),r.uniform(.09,.15))
    tw=M.ferns(3,77);
    for x,y in((.18,-.12),(.30,-.30),(.05,-.28),(-.12,-.08),(-.28,-.22),(.55,-.40),(.38,-.58),(-.46,-.10),(.10,-.62),(-.20,-.50),(.64,-.22)):inst(tw[r.randrange(3)],(x,y,.02),r.uniform(0,360),r.uniform(.13,.19))
    hs=M.house(5.2,3.6,3,verandah=False)
    for x,y,a in((-.56,-.62,30),(-.30,-.92,-10),(-.50,-.94,14)):inst(hs,(x,y,.012),a,.030)
    pd=(-.40,-.70);B.mesh('mp',*B.lathe(pd[0],pd[1],[(.001,.036),(.075,.036),(.080,.034)],30),PL('mpw','#1f8fc6',.12,emit=.12),True);sweep('mpr',[(pd[0]+math.cos(a)*.090,pd[1]+math.sin(a)*.090,.034) for a in np.linspace(0,TAU,30)],.016,PL('rbk','#8f4f30',.9,bump=.6,scale=20),7)
    G=[(.33,-.10,0),(.22,-.26,0),(.24,-.42,0),(.08,-.46,0),(-.04,-.34,0),(-.16,-.40,0),(-.22,-.58,0),(-.32,-.66,0)];f1=int(n*.80);q_,L_=M.groove(G,.034,n,[(1,.06),(f1,1.2),(n+1,1.2)],z=.006,name='gr3')
    def fn(p,i,m,t):k=min(1,i/f1);kneel(p,34,.30);j=min(len(q_)-1,int((.06/L_+(1-.06/L_)*k)*(len(q_)-1)));e=S01((i-f1)/8);q=L(q_[j])+V((0,0,.05*e));M.hold(p,st,i,q,chest(p,-.02-.16*k,-.37,-.17),P);k_=p.g('thighL')[1].lerp(p.g('shinL')[1],.62);palm(p,'L',k_+V((.004,.085,.150)),(-.2,-1,-.3),False,.25);p.look(V((0,-1.5,.15)).lerp(V((.05,-2.2,.95)),e),.50);p.face(0,0,-10+8*e,0,3+4*e)
    act(P,1,n,fn,.2);expr(P,[(1,.2),(n,.7)]);go(37,n,(0,(.0,-2.15,1.48),(-.03,.0,.42)),(1,(-.06,-2.25,1.42),(-.05,.0,.46)))
# ================= two: the slope =================
def slope(n,humpk=True):
    """a slice cut out of the hillside: the front face shows the ground, the channel bed runs along it from the hill (left) to the village pond (right)"""
    world(M.dry,dict(az=205,elev=46),dict(seed=12,rough=.4),near=(-4,4,-4,8),fine=.12,clear=((0,.4,2.4),),bush=46,tree=26,big=14,lv=20,grs=60,peb=160,x0=2.3);X=np.linspace(-1.02,1.02,200)
    base=lambda x:1.30-.26*(x+1.02);bed=(lambda x:base(x)-.10+(.30*np.exp(-((x-.12)/.22)**2)-.05*np.exp(-((x+.42)/.2)**2))) if humpk else (lambda x:base(x)-.10)
    top=lambda x,y:base(x)+.34*np.exp(-(((x+.78)/.36)**2+((y-.62)/.40)**2))*1.6+.012*fb(x*7,y*7,o=4,s=2)
    s=Sh('cut');p=s.pos();x,y,z=s.xyz(p);dp=(z*-1.+1.30-x*.26-.26*1.02);a=s.noise(s.vec(x*3,y*3,z*9),1.3,7,.62);g=s.noise(p,26,4,.6);c=s.ramp(dp+(a-.5)*.16,(.0,'#8a4a2c'),(.16,'#b0643c'),(.34,'#cf9058'),(.60,'#a35a38'),(1.,'#7a3f28'));v=s.node('ShaderNodeTexVoronoi',feature='F1');s.nt.links.new(p,v.inputs['Vector']);v.inputs['Scale'].default_value=11.;d=D.N(s.nt,v.outputs['Distance']);c=s.mix(d.lt(.20)*a.gt(.50)*.6,c,'#d0a47a');s.set(Base_Color=c,Roughness=.95);s.bump(g+a,.5,.01);cm=s.done()
    Y0,Yb=-.10,1.15;cw=.26                      # the channel lies right behind the cut face
    nx=len(X);vf=[];ff=[]
    for x in X:vf+=[(x,Y0,.0),(x,Y0,float(bed(x)))]
    ff=[(i*2,i*2+2,i*2+3,i*2+1) for i in range(nx-1)];B.mesh('face',vf,ff,cm)
    vb=[];[vb.extend([(x,Y0,float(bed(x))),(x,Y0+cw,float(bed(x)))]) for x in X];B.mesh('bed',vb,ff,PL('bedm','#7a3f26',.9,bump=.5,scale=30),True)
    vk=[];[vk.extend([(x,Y0+cw,float(bed(x))-.02),(x,Y0+cw+.02,float(max(top(x,Y0+cw+.02),bed(x)+.02)))]) for x in X];B.mesh('bk',vk,ff,cm)
    ys=np.linspace(Y0+cw+.02,Yb,50);XX,YY=np.meshgrid(X,ys);ZZ=np.maximum(top(XX,YY),bed(XX)*0+top(XX,YY));M.fastmesh('top',np.stack([XX,YY,ZZ],-1).reshape(-1,3),M.gridf(nx,50),B.ground('topm',('#7a4a26','#a87a3e','#a59a4c'),2.4,.6,.02))
    for x in(-1.02,1.02):
        v=[(x,Y0,0),(x,Yb,0)]+[(x,yy,float(top(x,yy))) for yy in np.linspace(Yb,Y0+cw+.02,16)]+[(x,Y0+cw,float(bed(x))),(x,Y0,float(bed(x)))];B.mesh('sd',v,[tuple(range(len(v)))],cm)
    r=random.Random(5);M.leafcols(0);tr=B.trees(4,5);bs=M.ferns(3,66);z_=lambda x,y:float(top(x,y))
    for i in range(34):
        x,y=r.gauss(-.72,.20),r.uniform(.30,1.05)
        if -1.0<x<-.25:inst(tr[i%4],(x,y,z_(x,y)-.01),r.uniform(0,360),r.uniform(.040,.062))
    for i in range(12):x,y=r.uniform(-.3,.45),r.uniform(.45,1.05);inst(bs[i%3],(x,y,z_(x,y)-.01),r.uniform(0,360),r.uniform(.10,.17))
    hs=M.house(5.2,3.6,3,verandah=True)
    for x,y,a in((.62,.62,-14),(.88,.86,10),(.52,.95,8)):inst(hs,(x,y,z_(x,y)-.004),a,.050)
    xp=.86;k=K();return X,bed,Y0,cw,z_
def waterface(X,z0f,z1f,y,m,name='wf'):
    """front face of the water in the cut, from the bed up to its level"""
    v=[];[v.extend([(x,y,z0f(x)),(x,y,z1f(x))]) for x in X];o=B.mesh(name,v,[(i*2,i*2+2,i*2+3,i*2+1) for i in range(len(X)-1)],m);a=o.data.attributes.new('u','FLOAT','POINT');a.data.foreach_set('value',np.repeat(X-X[0],2).astype(np.float32));a=o.data.attributes.new('v','FLOAT','POINT');a.data.foreach_set('value',np.tile([0.,0.],len(X)).astype(np.float32));return o
def slopeshot(n,humpk,name):
    X,bed,Y0,cw,z_=slope(n,humpk);b=lambda x:float(bed(x));m=M.bluew('sw',7.,.35,soft=.05,emit=.10);m2=M.bluew('sw2',7.,.55,cols=('#1f86bf','#5cbce4','#f2fcff'),soft=.05,emit=.10)
    f0=lambda x:b(x)+.002;f1=lambda x:b(x)+.050;L=X[-1]-X[0]
    waterface(X,f0,f1,Y0-.004,m);o=M.fastmesh('ws',np.array([(x,yy,f1(x)) for x in X for yy in np.linspace(Y0-.004,Y0+cw,5)]),M.gridf(5,len(X)),m2,True,dict(u=np.repeat(X-X[0],5),v=np.tile(np.linspace(-1,1,5),len(X))));[D.run(q,n,.9) for q in(m,m2)]
    if humpk:
        xs=X[(X>-.55)&(X<.14)];xb=float(xs[np.argmin(bed(xs))]);cr=float(bed(X[(X>-.1)&(X<.4)]).max());fr=[(1,.10),(int(n*.34),xb-X[0]+.02),(n+1,xb-X[0]+.06)];[keyval(q,'front',fr) for q in(m,m2)]
        pm=D.tankwater('poolb',5.,0.,'#0f6a9c','#2f9ccb','#7cc8e4');D.run(pm,n,.8);lv0,lv1=b(xb)+.01,cr-.030;top=[];g=np.linspace(-.95,.13,140);Pf=[]
        o=B.mesh('pool',[p for x in g for p in((x,Y0-.006,b(x)-.03),(x,Y0-.006,b(x)-.03),(x,Y0+cw,b(x)-.03))],[f for i in range(len(g)-1) for f in((i*3,i*3+3,i*3+4,i*3+1),(i*3+1,i*3+4,i*3+5,i*3+2))],pm);o.shape_key_add(name='Basis');NK=9
        for j in range(NK):
            k=o.shape_key_add(name='l%d'%j);lv=lv0+(lv1-lv0)*(j/(NK-1))**.8
            for i,x in enumerate(g):z=max(b(x)-.03,lv);k.data[i*3+1].co=(x,Y0-.006,z);k.data[i*3+2].co=(x,Y0+cw,z)
        t0,t1=int(n*.30),int(n*.86)
        for j in range(NK):
            kb=o.data.shape_keys.key_blocks['l%d'%j];c=t0+(t1-t0)*j/(NK-1);w=(t1-t0)/(NK-1);ks=[(c-w,0),(c,1)]+([(c+w,0)] if j<NK-1 else [(n+2,1)])
            for a_,v_ in ks:kb.value=v_;kb.keyframe_insert('value',frame=max(0,a_))
        D.linear_=0
    else:
        fr=[(1,.10),(int(n*.62),L+.02),(n+1,L+.02)];[keyval(q,'front',fr) for q in(m,m2)];sp=B.mesh('fall',[(X[-1]+.002,Y0-.004,f1(X[-1])),(X[-1]+.002,Y0+cw,f1(X[-1]))],[]) if 0 else None
    go(32,n,(0,(-.14,-3.0,1.80),(.0,.25,.86)),(1,(.10,-2.80,1.74),(.02,.25,.88)))
def s15(n):slopeshot(n,True,'s15')
def s16(n):slopeshot(n,False,'s16')
# ================= three: the kudal and the stony ground =================
def trench(n,light=M.dry,lk=None,chan=None,y=(-5,24),w=1.3,x=(-5,5),fine=.075,wetk=0.,green=0.,land_={},**k):
    return world(light,lk or dict(az=218,elev=52),dict(chan=chan or (lambda y:np.asarray(y,float)*0),w=w,d=.90,**{**dict(seed=13),**land_}),near=(*x,*y),fine=fine,wetk=wetk,green=green,**{**dict(FOREST,x0=1.7,peb=600),**k})
def s17(n):
    c=lambda y:np.asarray(y,float)*0;world(M.dry,dict(az=226,elev=46),dict(chan=c,w=1.5,d=.32,bank=.20,seed=13),near=(-4,4,-3,12),fine=.06,**{**dict(FOREST,x0=1.7,peb=900)});P=person('lb1');P.root.location=(-.10,.42,-.32);P.root.rotation_euler.z=math.radians(16);bpy.context.view_layer.update();w=(0,-.74,.02);hits=M.dig(P,1,n+1,w,34,.25);a=math.radians(16);W=V((-.10,.42,-.32))+Matrix.Rotation(a,3,'Z')@V(w);hits=[f for f in hits if f<n]
    M.D.chips(tuple(W+V((0,0,.03))),hits,14,3,.055,2.0,B.ground('chipm',('#6d3a24','#a8643f','#d3a071'),3.,.6,.02),(-.2,-.6,0))
    for j,f in enumerate(hits):D.dust(tuple(W),f,f+3,6,.16,7+j,'#d9a274',.10,(.1,-.1),1.,(12,20))
    r=random.Random(4);st=B.stones(5,6,B.ground('chipm',('#6d3a24','#a8643f','#d3a071'),3.,.6,.02),.5)
    for i in range(46):x,y=r.uniform(-.7,.7),r.uniform(-1.0,.3);inst(st[i%5],(x,y,h(x,y)),r.uniform(0,360),r.uniform(.06,.19))
    expr(P,[(1,.6),(n,.7)],'stern');go(33,n,(0,(.72,-2.25,.42),(.0,-.10,.60)),(1,(.50,-2.10,.46),(.0,-.10,.66)))
def s18(n):
    trench(n,land_=dict(rag=.06,bank=.07));P=person('lb2');P.root.location=(.24,.25,-.90);bpy.context.view_layer.update();sp=kudal(P,.35);f=int(n*.42)
    def fn(p,i,m,t):
        k=S01((i-1)/f);lean(p,44*(1-k)+1,.10*(1-k),.06*(1-k));g=V((-.20,-.32,.70+.04*k));fist(p,'R',g,.9,(0,.05,-1),(.6,-.8,0),(-1,.3,-.3));put(P,sp,i,g+V((0,0,-.12)),tq((0,.05,-1),(.4,-1,0)));u=S01((i-f+4)/9);p.hang('L',10,8,30)
        if u>.02:palm(p,'L',chest(p,.24,-.20,-.30).lerp(V((.50,-.10,1.005)),u),(.6,-1,-.05),False,.25)
        p.look(V((0,-1.4,.6)).lerp(V((.05,-2.2,1.45)),k),.6);p.face(.25*u,0,-4+4*k,2*k,2)
    act(P,1,n,fn,.4);expr(P,[(1,.5),(n,.3)],'stern');go(36,n,(0,(-.10,-2.35,.62),(.16,.25,.08)),(1,(-.16,-2.15,.66),(.18,.25,.16)))
def s19(n):
    ch=lambda y:.95*(1-np.cos(np.maximum(0,np.asarray(y,float)-1.)*.17));trench(n,chan=ch,y=(-4,40),x=(-5,5.6),fine=.09,lk=dict(az=222,elev=50),bush=120,tree=60,mid=300);P=person('lb2');P.root.location=(-.12,0,-.90);bpy.context.view_layer.update();sp=kudal(P,.4)
    def fn(p,i,m,t):
        k=bump(i,2,11,n*.66,n*.66+9);p.set('hips',Rz(10*k));p.set('chest',Rz(14*k));g=V((-.17,-.30,.93));fist(p,'R',g,.8,(0,.03,1),(.6,-.8,0),(-1,.3,-.4));fist(p,'L',g+V((.05,-.02,.09)),.7,(0,.03,1),(-.8,-.6,0),(1,.3,-.5));put(P,sp,i,g+V((0,0,-.33)),tq((0,.02,-1),(.5,-1,0)));p.set('neck',Rz(30*k),Rx(4));p.set('head',Rz(34*k),Rx(3));p.face(.05,18*k,-3,0,6)
    act(P,1,n,fn,.4);expr(P,[(1,.4),(n,.75)],'worry');go(34,n,(0,(-.42,-1.95,.80),(.02,0,.36)),(1,(-.52,-2.20,1.30),(.12,0,.34)))
def s20(n):
    yard(n,M.even,dict(az=236,elev=24,fill=.85),door=.52,y=2.0,seed=4);k=K();k.add(B.box(-.36,.35,-.1,1.1,.46,.52),M.mudw());b=k.build('ledge');bv=b.modifiers.new('b','BEVEL');bv.width=.04;bv.segments=3;import nainsingh as X;X.area((.2,-2.2,1.9),(0,.3,1.0),(1.4,1.2),16,(1,.80,.60));P=person('lb2');P.root.location=(-.30,.24,0);bpy.context.view_layer.update();f=int(n*.62)
    def fn(p,i,m,t):
        p.loc=V((0,.10,.42/P.h+.118));p.set('hips',Rx(5));p.set('spine',Rx(9));p.set('chest',Rx(8))
        for S_,x in H.SD:a=p.J['foot'+S_];p.leg(S_,V((x*.125,-.33,a.z)),Rz(9*x),V((x*.14,-1,.25)));palm(p,S_,V((x*.115,-.36,.80+.012*math.sin(i*.12+x))),(-x*.45,-1,.12),True,.22)
        u=S01((i-f)/10);p.set('neck',Rx(16-10*u));p.set('head',Rx(13-9*u),Rz(4*math.sin(i*.07)));p.face(.1,0,-14+11*u,0,7)
    act(P,1,n,fn,.3);expr(P,[(1,.8),(n,1.05)],'worry')
    def fw(p,i,L):p.look(L((-.30,.2,1.05)),.8);p.face(0,0,-3,0,8);[palm(p,S_,V((x*.055,-.24,1.02+.0*x)),(-x*1.,-.4,.2),False,.3) for S_,x in H.SD]
    def fs(p,i,L):p.look(L((-.30,.2,1.05)).lerp(L((.40,1.3,1.4)),bump(i,n*.35,n*.5,n*.72,n*.86)),.8);p.face(0,0,-2,3*bump(i,n*.40,n*.46,n*.66,n*.72)*abs(math.sin(i*.6)),7);p.hang('L');grip(p,'R',V((-.02,-.27,1.08)),.4,(.8,0,.4),(.5,-.5,.7))
    expr(man('wife',.24,1.30,.0,-20,n,fw),[(1,.9),(n,1.2)],'worry');expr(man('son2',.72,1.45,0,-30,n,fs),[(1,.8),(n,1.1)],'worry');go(33,n,(0,(.10,-2.10,1.30),(.08,.6,1.02)),(1,(.04,-1.90,1.32),(.06,.6,1.04)))
def s21(n):
    hidespot(n,dict(rot=.6));br=M.branch(4,1.05);P=person('lb2');P.root.location=(-.08,.12,0);P.root.rotation_euler.z=math.radians(8);bpy.context.view_layer.update();sp=kudal(P,.45);f=int(n*.46);R_=Matrix.Rotation(math.radians(8),3,'Z');c=V((.22,-.55,.105));dr=V((.98,.05,.0));G=lambda i:V((.10,-.56,.17)).lerp(V((.30,-.40,.60)),S01((i-3)/(f-3)))
    for i in range(1,n+1):w=V((-.08,.12,0))+R_@(G(i-1)*P.h);k=S01((i-4)/(f-3));key(br,i,loc=w+V((-.10,-.0,.0)),rot=(.0,.0-.50*k,-.05-.10*k))
    def fn(p,i,m,t):
        k=S01((i-3)/(f-3));e=S01((i-f+4)/(n*.36));kneel(p,56-14*k,.33);g=G(i);fist(p,'L',g+V((.02,0,.01)),.85,(-1,0,-.1),(0,-.7,-1),(1,.3,.1));u=S01((i-n*.72)/10);cc=c+V((-.10,.03,.30))*u+V((0,0,.035))*e;put(P,sp,i,cc,tq(dr+V((0,0,.18*u)),(0,-1,.1)));a=cc+dr*-.10;fist(p,'R',V((-.26,-.40,.42)).lerp(a+V((0,0,.012)),e),.35+.5*e,tuple(dr),(0,-.7,-1),(-1,.3,.2));p.look(V((.10,-1.1,.28)),.5);p.face(0,3,-10,0,6*e)
    act(P,1,n,fn,.2);expr(P,[(1,.0),(f,.1),(n,.95)]);go(38,n,(0,(-.14,-1.85,.78),(.10,-.15,.50)),(1,(-.08,-1.72,.80),(.10,-.15,.56)))
def s22(n):
    hidespot(n,dict(rot=.6));P=person('lb2');ho=shoulder(P,.45);walk(P,n,[(.05,1.25,0),(-.06,-.05,0)],lambda p,i:(ho(p,i),p.hang('L',9,3+14*math.sin(i*.26),22),p.set('neck',Rz(-3),Rx(-1)),p.set('head',Rz(-3),Rx(-1)),p.face(0,0,1,0,5)));expr(P,[(1,.8),(n,1.2)]);go(38,n,(0,(-.16,-.95,1.44),(.02,1.3,1.26)),(1,(-.20,-1.90,1.46),(-.04,0,1.28)),e=lin)
# ================= three kilometres, and the years =================
def s23(n):
    M.dry(az=225,elev=40,D_=2600);f,riv,rl,G,zg,C,zc,pd=valleyland(n,'chan',0.);B.mesh('pdry',[(pd[0]+math.cos(a)*pd[2]*.8,pd[1]+math.sin(a)*pd[3]*.8,h(pd[0],pd[1])+.60) for a in np.linspace(0,TAU,40)[:-1]],[tuple(range(39))],PL('pmud','#7a4a34',.7));hl=D.flowmat('hlw',.5,.0,('#f0a422','#f7bd45','#ffdc8c'),soft=1.,emit=.45);o=ribbon('hl',[(a,b,max(h(a,b),z_)+.9) for (a,b),z_ in zip(C,zc)],3.0,hl,.0,5);D.run(hl,n,6.);keyval(hl,'front',[(1,o['len']*.06),(int(n*.80),o['len']+2),(n+1,o['len']+2)])
    z=lambda x,y,d:h(x,y)+d;go(32,n,(0,(4,150,z(4,150,26)),(-14,70,z(-14,70,4))) if 0 else (0,(-26,-16,24),(-10,96,10)),(1,(-20,12,27),(-10,112,9)))
def s24(n):
    ch=lambda y:.8*(1-np.cos(np.maximum(0,np.asarray(y,float)-2.)*.2));s,_=trench(n,chan=ch,y=(-6,32),fine=.085,w=1.75,lk=dict(az=236,elev=44));a0,a1=246,206
    for i in range(1,n+1,2):a=math.radians(a0+(a1-a0)*i/n);e=math.radians(46);s.rotation_mode='QUATERNION';s.rotation_quaternion=V((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))).to_track_quat('Z','Y');s.keyframe_insert('rotation_quaternion',frame=i)
    P=person('lb2');ho=shoulder(P,.5);walk(P,n,[(-.36,2.55,-.90),(-.36,-.55,-.90)],lambda p,i:(ho(p,i),p.hang('L',8,3+14*math.sin(i*.26),20),p.set('neck',Rz(5+10*S01((i-8)/12)*(1-S01((i-40)/12))),Rx(4)),p.set('head',Rz(5+14*S01((i-8)/12)*(1-S01((i-40)/12))),Rx(4)),p.face(0,5,-4,0,4)));expr(P,[(1,.7),(n,.95)]);Q=person('boy')
    def fb_(p,i):
        for S_,x in H.SD:fist(p,S_,chest(p,x*.105,-.155,.085),.8,(0,.2,1),(-x*.5,-.6,-.4),(x*.8,.3,-1))
        k=math.sin(i*.075);p.set('neck',Rz(-16*max(0,k)),Rx(-6));p.set('head',Rz(-18*max(0,k)),Rx(-8));p.face(0,-8*max(0,k),4,5*max(0,math.sin(i*.55))*(i%50<28),6)
    walk(Q,n,[(.36,2.40,-.90),(.36,-.70,-.90)],fb_);expr(Q,[(1,.6),(n,.9)]);go(34,n,(0,(.02,.10,.52),(.0,2.5,.16)),(1,(.0,-2.95,.55),(.0,-.6,.16)),e=lin)
def s25(n):
    c=lambda y:np.asarray(y,float)*.0+0.;ax=lambda y:np.asarray(y,float)*0-90.;s,_=world(M.dry,dict(az=165,elev=42,rot=.9,fill=.72),dict(chan=ax,seed=14),near=(-6,6,-4,12),fine=.10,clear=((0,0,1.0),(-1.6,0,1.2),(1.6,0,1.2),(0,-2,2.2)),bush=70,tree=34,big=16,lv=60,x0=-.1);pa=[(-1.75,.25,0),(1.60,.05,0)];v=V(pa[1])-V(pa[0]);X=lambda i:pa[0][0]+v.x*i/n;f1,f2=int(n*.345),int(n*.69)
    # one man, three ages: he changes while a tree trunk hides him
    Ps=[]
    for j,(kd,wr) in enumerate((('lb1',.1),('lb2',.5),('lb3',.95))):
        P=person(kd);ho=shoulder(P,wr);bx=j
        def fn(p,i,ho=ho,j=j):ho(p,i);p.add('spine',Rx((0,2,5)[j]));p.hang('L',8,3+12*math.sin(i*.26),20);p.set('neck',Rz(-24),Rx((1,2,4)[j]));p.set('head',Rz(-30),Rx((1,2,2)[j]));p.face(0,-12,-2,0,3)
        walk(P,n,pa,fn);expr(P,[(1,.35),(n,.6)]);Ps.append((P,ho.o))
    for j,(a,b) in enumerate(((0,f1),(f1,f2),(f2,n+9))):
        for o in(Ps[j][0].body,Ps[j][1]):
            for f,hd in((0,a>0),(a,False),(b,b<n)):o.hide_render=hd;o.keyframe_insert('hide_render',frame=max(0,f))
    cam=lambda i:(X(i)*.86+.42,-2.42,1.40);bk=B.ground('barkb',('#3f2a1e','#6b4a34','#94705030'[:7]),6.,1.,.04)
    for f in(f1,f2):
        cx,cy,cz=cam(f);t=(-1.35-cy)/((pa[0][1]+v.y*f/n)-cy);x=cx+(X(f)-cx)*t;g=np.linspace(0,1,30);a=np.arange(28)*TAU/28;A,G_=np.meshgrid(a,g);R=(.165+.12*np.exp(-G_*9))*(1+.07*np.sin(A*9+G_*5)+.05*fb(np.cos(A)*2,np.sin(A)*2,G_*9,o=4,s=int(f)));M.fastmesh('trunk',np.stack([x+np.cos(A)*R+.05*np.sin(G_*4),-1.35+np.sin(A)*R,-.1+G_*3.6],-1).reshape(-1,3),M.gridf(28,30,True),bk)
    c_=B.cam(34);c_.data.clip_start=.03
    for i in range(1,n+1):p=cam(i);B.look(c_,p,(X(i)*.96+.10,.15,1.18));c_.keyframe_insert('location',frame=i);c_.keyframe_insert('rotation_quaternion',frame=i)
def s26(n):
    yard(n,lk=dict(az=212,elev=48,rot=.5),door=-1.2,seed=6,dc='#8a5a2c',y=1.7);c=M.cot(1.9,.84,.44);c.location=(.0,.22,0);P=person('head');P.root.location=(.02,.10,0);bpy.context.view_layer.update()
    def fn(p,i,m,t):
        p.loc=V((0,.12,.46/P.h+.118));p.set('hips',Rx(3));p.set('spine',Rx(4));p.set('chest',Rx(2+1.5*math.sin(i*.2)))
        for S_,x in H.SD:a=p.J['foot'+S_];p.leg(S_,V((x*.16,-.30,a.z)),Rz(12*x),V((x*.2,-1,.25)))
        k=S01((i-2)/9);w=math.sin(i*.17);armup(p,'R',chest(p,-.24-.02*w,-.34,.06+.05*k+.03*w),(-.15,-.45,1),curl=.10);kk=p.g('thighL')[1].lerp(p.g('shinL')[1],.72);palm(p,'L',kk+V((.0,.03,.115)),(-.1,-1,-.2),False,.25);p.set('neck',Rz(5*math.sin(i*.09)),Rx(1));p.set('head',Rz(6*math.sin(i*.09+.5)),Rx(-1+2*math.sin(i*.3)));p.face(0,0,0,7*abs(math.sin(i*.5))*(i<n*.8),6+3*w)
    act(P,1,n,fn,.3);expr(P,[(1,.3),(n,.6)]);go(40,n,(0,(-.16,-2.0,1.24),(.02,.1,1.08)),(1,(-.06,-1.80,1.26),(.02,.1,1.12)))
# ================= the water comes =================
def s27(n):
    M.rainy(n,az=215,strength=3.0,fill=1.05);M.setland(seed=2);M.land((-6,6,-3,12),.10,M.earthm('earth',.5,.2));M.cover(clear=((0,0,1.7),),seed=4,bush=60,tree=26,big=12,lv=40,peb=300);D.rain(0,.4,0,2.6,n=n,count=1700,hh=7.,speed=9.,eye=(((0,-1.6),),1.35),alpha=.5);P=person('lb3')
    def fn(p,i,m,t):
        k=S01((i-1)/11);p.set('spine',Rx(-4*k));p.set('chest',Rx(-6*k));p.set('neck',Rx(4-15*k));p.set('head',Rx(4-15*k),Rz(3*math.sin(i*.1)));p.face(.30*k,0,6*k,3*k,10*k)
        for S_,x in H.SD:palm(p,S_,chest(p,x*.27,-.30,-.22+.24*k),(-x*.15,-1,.25),True,.15)
    act(P,1,n,fn,.3);expr(P,[(1,.4),(n,1.25)]);go(40,n,(0,(-.10,-1.95,1.26),(0,0,1.30)),(1,(-.05,-1.60,1.22),(0,0,1.34)))
def bluetrench(n,y,ch=None,**k):return trench(n,M.wet,dict(az=212,elev=48,strength=5.4),chan=ch,y=y,wetk=.55,green=.75,**{**dict(bush=100,tree=40,lv=20,grs=260),**k})
def s28(n):
    ch=lambda y:1.1*(1-np.cos(np.maximum(0,np.asarray(y,float)-1.2)*.16));bluetrench(n,(-5,42),ch,fine=.09,land_=dict(fall_=.012));P=person('lb3');P.root.location=(-.16,.10,-.88);P.root.rotation_euler.z=math.radians(10);bpy.context.view_layer.update();sp=kudal(P,.95);m=M.bluew('bw',1.5,.55,soft=.30,emit=.06);o,L=M.chanwater(26,-4.8,n,lambda y:-.90+.012*y+.20,m,1.46,4.2);f=int(n*.52)
    keyval(m,'front',[(1,L-4.8-10.5),(f,L-4.8-.1),(int(n*.86),L+2),(n+1,L+2)]);[key(o,i,loc=(0,0,-.12+.12*S01((i-f*.6)/(n-f*.6)))) for i in range(1,n+1)]
    for i,yy in enumerate(np.linspace(9.5,-2.2,9)):fr=int(1+(f)*(10.4-yy)/10.4);D.spray((float(ch(yy)),yy,-.70),n,.030,9,(0,-1.6,1.3),.8,max(1,fr),i+1,life=14)
    def fn(p,i,m_,t):
        k=S01((i-4)/10);u=S01((i-f-1)/7);g=V((-.20,-.27,.93));fist(p,'R',g,.8,(0,.03,1),(.6,-.8,0),(-1,.3,-.4));put(P,sp,i,g+V((0,0,-.34)),tq((0,.02,-1),(-.5,-1,0)));p.hang('L',10+26*u,6,30+20*u,.12);a=1-S01((i-f+5)/6);p.set('hips',Rz(16*a*k));p.set('neck',Rz(26*a*k),Rx(13*S01((i-f+4)/5)));p.set('head',Rz(28*a*k),Rx(11*S01((i-f+4)/5)));p.face(0,14*a*k,-8*(1-a),7*u,11*k)
    act(P,1,n,fn,.4);expr(P,[(1,.3),(f,.9),(n,1.4)]);go(32,n,(0,(.34,-2.20,.36),(.04,.4,.14)),(1,(.22,-2.30,.44),(.02,.3,.16)))
POND=(.0,-1.55,3.6,2.35,.95)
def pondside(n,lv0=-.62,lv1=-.22,lk=None,near=(-7,7,-5,12),chx=1.05,flow=True,**k):
    """the village pond in front, the channel comes in from the back on the right"""
    ch=lambda y:chx+.7*(1-np.cos(np.maximum(0,np.asarray(y,float)-1.)*.22));world(M.wet,lk or dict(az=212,elev=46,strength=5.4),dict(chan=ch,w=1.0,d=.62,pond=POND,seed=15,rough=.6),near=near,fine=.08,wetk=.35,green=.95,**{**dict(clear=((-.55,1.35,1.5),(-6,14,4.5),(-1.6,18,4),(5.4,15,4)),bush=34,tree=16,big=16,lv=0,grs=420,peb=160,x0=2.0,front=.8),**k});M.village([(-6.2,13,20),(-1.8,18,4),(5.6,15,-16)],1);w,m=M.pondwater(POND,lv0);D.run(m,n,1.2)
    for i in range(1,n+1,2):key(w,i,loc=(0,0,lv0+(lv1-lv0)*i/n))
    if flow:
        m2=M.bluew('bw',1.8,.55,emit=.06);ys=np.linspace(11,1.12,50);zs=[-.36+.004*y for y in ys];p=[(float(ch(y)),y,z) for y,z in zip(ys,zs)];q=p[-1];p+=[(q[0]-.02*j,q[1]-.13*j,q[2]-.012*j-.020*j*j) for j in range(1,7)];ribbon('cw',p,[1.10]*50+[1.05-.03*j for j in range(6)],m2,0.,9);D.run(m2,n,2.6);q=p[-1]
        r=random.Random(3)
        for j in range(5):D.spray((q[0]+r.uniform(-.4,.4),q[1]+.05,lv0+(lv1-lv0)*.5+.04),n,.012,20,(0,-.5,1.1),.8,1,j+1,life=12,every=7)
        fm=D.flowmat('foamr',2.6,1.5,('#3f9fc8','#9fd4e8','#ffffff'),emit=.05,edge=2.2);o=ribbon('fo',[(q[0],q[1]+.10-.22*j,0) for j in range(9)],[1.0+.12*j for j in range(9)],fm,0.,7);D.run(fm,n,1.4)
        for i in range(1,n+1,2):key(o,i,loc=(0,0,lv0+(lv1-lv0)*i/n+.012))
        o.data.materials[0]=fm
    return w,ch
def s29(n):
    pondside(n,chx=.66,clear=((-.55,1.35,1.5),(0,1,1.6),(-6,14,4.5),(-1.6,18,4),(5.4,15,4)));P=person('lb3');P.root.location=(-.40,1.12,h(-.40,1.12));P.root.rotation_euler.z=math.radians(10);bpy.context.view_layer.update();sp=kudal(P,.95)
    def fn(p,i,m,t):
        k=S01((i-2)/10);g=V((-.24,-.24,.88));fist(p,'R',g,.8,(0,.03,1),(.6,-.8,0),(-1,.3,-.4));put(P,sp,i,g+V((0,0,-.43)),tq((0,.02,-1),(-.5,-1,0)));palm(p,'L',chest(p,.30,-.22,-.28).lerp(chest(p,.34,-.34,.02),k),(.35,-1,.2),True,.12);l=abs(math.sin(i*.55));p.add('chest',Rx(-3*k+2.*l));p.set('neck',Rz(14*(1-k)),Rx(9-8*k));p.set('head',Rz(12*(1-k)),Rx(7-9*k+2*l));p.face(.12*l,0,-5*(1-k),6+6*l,10)
    act(P,1,n,fn,.4);expr(P,[(1,1.),(n,1.45)]);go(33,n,(0,(.24,-2.80,1.0),(.10,1.0,.46)),(1,(.06,-2.10,1.22),(.05,1.0,.70)))
# ================= the fields =================
def plot(n,wetp=0):pass
def s30(n):
    s,m=world(M.dry,dict(az=218,elev=46),dict(seed=16,rough=.45),near=(-5,5,-3,10),fine=.09,clear=((0,0,3.2),(0,4,4.2)),bush=26,tree=20,big=14,lv=0,grs=20,peb=420,x0=3.2);M.village([(-7,21,16),(4.5,25,-10)],1);r=random.Random(6);pr=[B._hide(maize(2,.95,False,j+2,'mz%d'%j)) for j in range(4)];pt=[]
    for i in range(9):
        for j in range(9):
            x,y=-2.7+i*.68+r.uniform(-.12,.12),-.75+j*.75+r.uniform(-.1,.1)
            if (abs(x+.0)>.42 or y>.9) and r.random()<.62:pt.append((x,y,h(x,y)-.02))
    B.scatter(pr,pt,'mz',.75,1.05,4);P=person('lb3');P.root.location=(-.02,.35,0);pl=inst(pr[1],(.34,.05,0),30,.95);[key(pl,f,rot=(.02*math.sin(f*.3),.03*math.sin(f*.24),.5)) for f in range(1,n+2,3)]
    def fn(p,i,m_,t):k=S01((i-1)/12);lean(p,12,.0,.02);grip(p,'L',V((.30,-.34,.70+.05*k)),.5,(0,.1,1),(-.2,-1,0));p.hang('R');p.look(V((.35,-.9,.7)).lerp(V((.1,-2,1.3)),S01((i-n*.55)/9)),.7);p.face(0,0,-8*(1-S01((i-n*.55)/9)),0,3)
    act(P,1,n,fn,.4);expr(P,[(1,.4),(n,.5)],'worry');go(37,n,(0,(-.22,-2.40,1.04),(.02,.3,.96)),(1,(-.12,-2.20,1.10),(.02,.3,1.0)))
def s31(n):
    world(M.wet,dict(az=214,elev=46),dict(seed=16,rough=.2),near=(-6,6,-3,12),fine=.12,wetk=.4,green=.9,clear=((0,0,3.4),(0,5,5.2)),bush=20,tree=18,big=16,lv=0,grs=120,peb=40,x0=3.4);M.village([(-7,21,16),(4.5,25,-10)],1);import thanjavur as J;lv=B._M['padw']=D.tankwater('padw',2.,0.,'#2a6a7c','#4f9cae','#cdeaf0');D.run(lv,n,.7);sq=[];C=B.col('crop');ms=[PL('pc%d'%i,c,.6) for i,c in enumerate(('#3f9a2c','#67b83a','#98cf50'))]
    rp=[grower(J.rice(3,.62,4)[j]) for j in range(2)];g=np.linspace(.12,1,2)
    B.mesh('pw',[(-.25,-1.7,.03),(4.6,-1.7,.03),(4.6,9.5,.03),(-.25,9.5,.03)],[(0,1,2,3)],lv)
    for i in range(2):
        for j in range(4):o=B.link(bpy.data.objects.new('ricep',rp[(i+j)%2].data),C);o.location=(1.45+i*2.9,-.55+j*2.9,.02);o.rotation_euler=(0,0,((i+j)%4)*math.pi/2)
    wp=grower(I.barley(.78,('#9fb23e','#c9c04e','#dfc85e'),3,150,'wht',True))
    r=random.Random(3)
    for i in range(5):
        for j in range(12):x,y=-.98-i*.86,-1.5+j*.86;o=B.link(bpy.data.objects.new('wh',wp.data),C);o.location=(x,y,.06);o.rotation_euler=(0,0,r.randrange(4)*math.pi/2);o.scale=(.95,.95,r.uniform(.9,1.1))
    md=B.ground('bundg',('#6a4a2c','#93703c','#8fa044'),1.3,.9,.08,fine=9);sweep('bund',[(-.40+.02*math.sin(i),-3+i*.4,.05) for i in range(36)],[.17*(1+.15*math.sin(i*1.9)) for i in range(36)],md,9)
    for o in rp+[wp]:
        k=o.data.shape_keys.key_blocks['low']
        for f,v in((1,.78),(int(n*.58),.0),(n+1,.0)):k.value=v;k.keyframe_insert('value',frame=f)
    P=person('lb3');P.root.location=(-.40,.55,.17);bpy.context.view_layer.update()
    def fn(p,i,m_,t):k=S01((i-3)/14);lean(p,8+10*k,.0,.02);w=math.sin(i*.16)*.05;palm(p,'L',V((.42+w,-.26,.62+.05*k)),(.4,-1,-.1),False,.15);palm(p,'R',V((-.42-w,-.22,.66+.05*k)),(-.4,-1,-.1),False,.15);u=S01((i-n*.55)/10);p.look(V((.5,-1.,.6)).lerp(V((.05,-2,1.35)),u),.75);p.face(0,0,-8*(1-u),3*u,8)
    act(P,1,n,fn,.4);expr(P,[(1,.6),(n,1.3)]);go(36,n,(0,(-.10,-2.35,1.16),(-.08,.5,1.02)),(1,(-.02,-2.05,1.30),(-.08,.5,1.06)))
def grower(o):
    """gives a crop square a shape key 'low': young and short"""
    if o.data.shape_keys and 'low' in o.data.shape_keys.key_blocks:
        s=o.data.shape_keys.key_blocks['low']
    else:o.shape_key_add(name='Basis');s=o.shape_key_add(name='low')
    for i,v in enumerate(o.data.vertices):s.data[i].co=(v.co.x,v.co.y,v.co.z*.10)
    return o
def s32(n):
    pondside(n,-.24,-.18,chx=2.7,clear=((0,1.2,2.4),(-6,14,4.5),(-1.6,18,4),(5.4,15,4)))
    for kd,x,y,rz,ph in(('n1',-.74,1.36,14,0),('n3',-.26,1.18,6,1.4),('n2',.24,1.24,-6,2.4),('n4',.74,1.38,-14,3.3)):
        def fn(p,i,L,ph=ph):k=S01((i-2-ph)/11);p.look(L((1.7,-.2,.6)).lerp(L((.1,-1.5,-.1)),k),.75);p.face(0,0,-6,2.5*k,9*k);p.hang('R');palm(p,'L',chest(p,.05,-.24,-.02+.16*k) if kd=='n3' else chest(p,.20,-.20,-.36),(-.8,-.5,.3),False,.3)
        q=man(kd,x,y,h(x,y),rz,n,fn);expr(q,[(1,0),(n,.45)])
    go(36,n,(0,(-.10,-2.45,1.10),(.0,1.3,.90)),(1,(.04,-2.15,1.16),(.0,1.3,.98)))
def s33(n):
    pondside(n,-.20,-.18,chx=2.3,lk=dict(az=218,elev=44,strength=5.4,rot=.6),clear=((0,1.2,2.4),(-6,14,4.5),(-1.6,18,4),(5.4,15,4)));f=int(n*.34)
    def me(p,i,L):k=S01((i-f)/9);p.hang('L');p.hang('R');p.set('neck',Rz(-8+3*k),Rx(4+10*k));p.set('head',Rz(-10+6*k),Rx(2+9*k-12*S01((i-n*.72)/9)));p.face(.1,-6*(1-k),-3,0,6)
    def nb(p,i,L):k=S01((i-2)/(f-2));p.look(L((.22,1.05,1.45)),.85);w=L((.06,1.13,1.40+.012*math.sin(max(0,i-f)*.8)));q=chest(p,.20,-.24,-.28).lerp(w,k);palm(p,'L',q,(.55,-.80,-.1),False,.28);p.hang('R');p.add('head',Rx(3*math.sin(i*.5)));p.face(0,0,0,5*abs(math.sin(i*.45)),7)
    expr(man('lb3',.22,1.18,h(.22,1.18),-8,n,me),[(1,.5),(n,1.25)]);expr(man('n1',-.42,1.34,h(-.42,1.34),26,n,nb),[(1,.9),(n,1.2)])
    def ot(p,i,L):p.look(L((.15,1.1,1.4)),.8);p.face(0,0,0,3*abs(math.sin(i*.4)),6);p.add('head',Rx(4*math.sin(i*.4)))
    expr(man('n3',-.06,2.35,h(-.06,2.35),4,n,ot),[(1,.8),(n,1.1)]);expr(man('n2',.78,2.45,h(.78,2.45),-20,n,ot),[(1,.7),(n,1.0)]);go(38,n,(0,(-.04,-1.25,1.42),(-.08,1.2,1.24)),(1,(-.08,-1.00,1.46),(-.09,1.2,1.27)))
# ================= the honest end =================
def s34(n):
    trench(n,lk=dict(az=140,elev=50,fill=.80),land_=dict(rag=.05));P=person('lb3');P.root.location=(.10,.22,-.90);P.root.rotation_euler.z=math.radians(10);bpy.context.view_layer.update();L=local(.10,.22,-.90,10,P.h);r=random.Random(3);wx=.735
    f=int(n*.34);W=lambda i:V((wx-.045+.04*S01((i-f)/8),.02,.02-.10*S01((i-f)/(n-f))))
    def fn(p,i,m,t):k=S01((i+2)/(f*.8));q=L(W(i+1));Q=p.handq('L',V((0,.55,.8)),V((.35,-.75,.55)));p.arm('L',p.gripwr('L',chest(p,.30,-.24,-.15).lerp(q,k),Q),Q,V((.6,.3,-1)));p.curl('L',.10,thumb=.1,spread=5);p.hang('R');p.set('hips',Rz(8));p.set('chest',Rz(10));p.look(q+V((0,-.25,.0)),.62);p.face(0,6,-7,0,6)
    act(P,1,n,fn,.3);expr(P,[(1,.4),(f,.6),(n,1.1)],'worry')
    for a,b,s_ in((wx-.03,-.06,3.),(wx-.03,.06,2.4)):M.lumps(lambda i,a=a,b=b:(a,b,W(i).z-.05),n,s_,(.012,.034),f,n,.06,int(b*50)+9,(-.5,-.1,.1))
    D.dust((wx-.05,-.05,-.55),f,n,9,.14,4,'#d9a274',.10,(-.1,-.1),.7,(14,24));go(38,n,(0,(.0,-2.05,.62),(.30,.15,.18)),(1,(.06,-1.80,.62),(.32,.12,.20)))
def s35(n):
    M.rainy(n,az=215,strength=2.4,D_=260);ch=lambda y:-.25+.55*np.sin(np.asarray(y,float)*.22);M.setland(chan=ch,w=1.7,d=.95,bank=.10,seed=17,rag=.12);M.land((-5,5,-5,24),.08,M.earthm('earth',.85,.15));M.cover(clear=((1.15,1.1,1.2),),seed=6,bush=70,tree=30,big=12,lv=20,peb=300,x0=1.9);mw=M.brownw('brw',1.1,.95);o,L=M.chanwater(20,-4.8,n,lambda y:-.42+.004*y,mw,2.1,4.6);D.rain(0,1.0,0,3.4,n=n,count=2300,hh=7.,speed=9.,eye=(((-.1,-2.3),),1.6),alpha=.5)
    ys=np.linspace(-2.,4.,120);r=random.Random(2);em=M.earthm();fs=(int(n*.16),int(n*.40),int(n*.66))         # three slabs of the bank slide into the water
    for j,(y,f,wd) in enumerate(((.55,fs[0],.62),(-.35,fs[1],.75),(1.35,fs[2],.60))):
        x=float(ch(y))+.88;v,fc=B.ball(0,0,0,.20,wd*.55,.46,18,12);v=[tuple(V(p)*(1+.16*fb(p[0]*4+j,p[1]*4,p[2]*4,o=3,s=j))) for p in v];s_=M.fastmesh('slab',np.array(v),np.array(fc),em);key(s_,1,loc=(x,y,-.28),rot=(0,0,0));key(s_,f,loc=(x,y,-.28),rot=(0,0,0));key(s_,f+7,loc=(x-.10,y-.02,-.32),rot=(.05,-.22,0));key(s_,f+15,loc=(x-.42,y-.10,-.72),rot=(.15,-.95,.1));key(s_,f+24,loc=(x-.60,y-.5,-1.15),rot=(.3,-1.4,.2))
        D.spray((x-.42,y-.1,-.40),n,.016,46,(-.3,-.4,2.4),1.,f+13,j+1,life=16,mat=PL('dropbr','#c69468',.2));M.lumps(lambda i,x=x,y=y:(x-.15,y+r.uniform(-.3,.3),-.05),n,1.3,(.02,.06),f,min(n,f+16),.08,j+5,(-.5,0,.2),to=lambda a,b:-.46)
    P=person('lb3');P.root.location=(1.16,1.05,h(1.16,1.05));P.root.rotation_euler.z=math.radians(-34);bpy.context.view_layer.update()
    def fn(p,i,m,t):p.hang('L',10);grip(p,'R',chest(p,-.12,-.25,.08),.4,(.8,0,.5),(.6,-.5,.6));k=S01((i-fs[0])/10);lean(p,6+5*k);p.look(V((-.1,-1.1,.0)),.62);p.face(0,0,-9,2*k,9)
    act(P,1,n,fn,.5);expr(P,[(1,.6),(fs[1],1.2),(n,1.2)],'worry');go(33,n,(0,(-.10,-2.45,.96),(.46,.7,.42)),(1,(.14,-2.10,1.02),(.58,.7,.48)))
def s36(n):
    """a stopped site: a plain board without any name, a rope across, gravel with weeds, an idle roller"""
    c=lambda y:-2.3+.0*np.asarray(y,float)+.9*np.sin(np.maximum(0,np.asarray(y,float)-2)*.22);world(M.dry,dict(az=216,elev=46,rot=.3),dict(chan=c,w=1.3,d=.9,seed=18),near=(-5,5,-4,14),fine=.09,clear=((0,0,2.0),(1.3,1.9,1.4)),**{**FOREST,'x0':2.0,'bush':110});k=K();wd=PL('hwood','#5b3a24',.8,bump=.5,scale=12);ye=PL('bdy','#d9a62c',.6,bump=.15,scale=20);cr=PL('bdw','#efe6cf',.7,bump=.2,scale=14);rd=PL('bdr','#b23222',.6)
    for x in(-.12,1.02):k.add(B.box(x,.62,-.3,.075,.075,2.05),wd)
    k.add(B.box(.45,.575,.86,1.38,.035,.84),ye);k.add(B.box(.45,.555,.91,1.28,.02,.74),cr);k.add(B.box(.45,.540,1.52,1.28,.02,.10),rd)
    k.build('board')
    kk=K();[kk.add(B.tube((x,-.35,-.2),(x,-.35,.92),.030,.026,8),rd if 0 else wd) for x in(-1.25,1.45)];kk.build('posts');pts=[(-1.25+2.7*t,-.35,.84-.16*4*t*(1-t)) for t in np.linspace(0,1,24)];rp=sweep('rope',pts,.013,PL('rpr','#c2382a',.8),8)
    fl=[];rr=random.Random(3)
    for i in range(8):
        t=.10+.114*i;x=-1.25+2.7*t;z=.84-.16*4*t*(1-t);o=B.mesh('flag',[(-.045,0,0),(.045,0,0),(.0,0,-.17)],[(0,1,2)],(rd,cr)[i%2]);o.location=(x,-.36,z);[key(o,f,rot=(.35*math.sin(f*.22+i*1.3),0,.25*math.sin(f*.17+i))) for f in range(1,n+3,3)]
    g=np.random.default_rng(2);st=B.stones(5,6,B.ground('grav',('#6f645a','#9a8c7e','#c2b4a2'),4.,.5,.02),.5);pt=[]
    for i in range(420):a=g.uniform(0,TAU);q=.85*math.sqrt(g.random());pt.append((1.35+math.cos(a)*q,1.95+math.sin(a)*q*.7,max(0,.62*(1-q/.85))*1.-.02+g.uniform(0,.03)))
    B.scatter(st,pt,'grv',.07,.15,2);B.scatter(M.ferns(3,31),[(1.0,1.45,.12),(1.75,1.55,.15),(1.45,1.9,.52),(.62,1.5,.0),(-.3,.78,0),(1.12,.75,0)],'weed',.35,.6,3)
    b=K();sp=PL('barrow','#3f6f86',.5);b.add(([(-.30,-.42,.30),(.30,-.42,.30),(.38,-.52,.62),(-.38,-.52,.62),(-.26,.36,.34),(.26,.36,.34),(.36,.50,.62),(-.36,.50,.62)],[(0,1,5,4),(0,3,2,1),(4,5,6,7),(0,4,7,3),(1,2,6,5)]),sp);[b.add(B.tube((x*.26,-.60,.22),(x*.30,.98,.50),.018,n=7),wd) for x in(-1,1)];b.add(([(q[2],q[0]-.66,q[1]+.20) for q in D.torus(.165,.035,24,8)[0]],D.torus(.165,.035,24,8)[1]),PL('tyre','#1a1a1c',.9));b.add(B.tube((-.28,-.66,.20),(.28,-.66,.20),.016,n=8),wd);b.add(B.tube((-.012,-.66,.20),(.012,-.66,.20),.150,n=24),sp);[b.add(B.tube((x*.26,-.60,.22),(x*.27,-.68,.20),.018,n=7),wd) for x in(-1,1)];[b.add(B.tube((x*.24,.36,.36),(x*.24,.42,0),.016,n=7),wd) for x in(-1,1)];o=b.build('barrow');o.location=(-.42,.22,0);o.rotation_euler=(0,0,math.radians(28))
    lf=PL('lvd0','#9a6a34',.9)
    for j in range(9):
        o=B.mesh('blow',[(-.035,0,0),(0,.016,.008),(.035,0,0),(0,-.016,.006)],[(0,1,2,3)],lf);z0=rr.uniform(.2,1.5);y=rr.uniform(-.7,.4);[key(o,f,loc=(-1.6+3.6*((f/n*.9+j*.13)%1.),y,z0+.12*math.sin(f*.2+j)),rot=(f*.3+j,f*.21,j)) for f in range(1,n+3,2)];D.linear(o)
    go(33,n,(0,(-.30,-2.75,1.22),(.16,.5,.78)),(1,(.02,-2.45,1.26),(.24,.5,.82)))
def s37(n):
    ch=lambda y:.75*(1-np.cos(np.maximum(0,np.asarray(y,float)-1.)*.18));M.mist(15.);M.setland(chan=ch,seed=13);M.land((-5,5,-5,24),.085,M.earthm('earth',.35,.35));M.cover(clear=((-.90,.4,1.6),),seed=5,bush=90,tree=40,big=16,lv=40,peb=400,x0=1.5);P=person('lb3');P.root.location=(-.90,.45,h(-.90,.45));P.root.rotation_euler.z=math.radians(52);bpy.context.view_layer.update();f=int(n*.50)
    def fn(p,i,m,t):k=S01((i-f)/14);p.hang('L');p.hang('R');p.set('hips',Rz(30*(1-k)));p.set('chest',Rz(14*(1-k)));p.set('neck',Rz(24*(1-k)-10*k),Rx(3));p.set('head',Rz(24*(1-k)-12*k),Rx(2));p.face(0,10*(1-k)-4*k,-3,0,5)
    act(P,1,n,fn,.5);expr(P,[(1,.4),(n,.8)],'worry')
    q=M.B._hide(B.mesh('puff',*B.ball(0,0,0,1,n=20,m=12),None,True));s=Sh('puffm');l=s.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.35;fc=D.N(s.nt,l.outputs['Facing']);s.set(Base_Color='#efece2',Emission_Color='#efece2',Emission_Strength=.25,Roughness=1.,Alpha=((1.-fc)**2.6)*.07);s.m.surface_render_method='BLENDED';q.data.materials.append(s.done());r=random.Random(4)
    for i in range(22):o=B.link(bpy.data.objects.new('puff',q.data));o.visible_shadow=False;y=r.uniform(3.,14);x=float(ch(y))+r.uniform(-3,3);sc=r.uniform(.9,2.2);key(o,1,loc=(x-.5,y,r.uniform(-.3,.6)),sc=(sc*1.6,sc,sc*.6));key(o,n+1,loc=(x+.35,y,o.location.z),sc=(sc*1.6,sc,sc*.62));D.linear(o)
    go(36,n,(0,(.10,-2.20,1.46),(-.42,.7,.98)),(1,(.02,-1.90,1.50),(-.48,.7,1.04)))
# ================= he digs on =================
NP=(.0,1.6,3.6,2.6,1.05)
def newpond(n,**k):
    world(M.wet,dict(az=216,elev=44,strength=5.2,rot=.5),dict(pond=NP,seed=19,rough=.6,pits=((NP[0]+.6,NP[1]+1.05,1.9,.95,.30),)),near=(-7,7,-5,12),fine=.08,wetk=.15,green=.45,**{**dict(clear=((0,-1.6,1.6),),bush=60,tree=26,big=16,lv=30,grs=200,peb=700,x0=2.4),**k});w,m=M.pondwater((NP[0]+.6,NP[1]+1.05,2.0,1.05,1),-1.17,k=.98);D.run(m,n,.7);r=random.Random(3);st=B.stones(5,6,B.ground('chipm',('#6d3a24','#a8643f','#d3a071'),3.,.6,.02),.5)
    for i in range(70):a=r.uniform(0,TAU);q=r.uniform(.3,.85);x,y=NP[0]+math.cos(a)*q*NP[2],NP[1]+math.sin(a)*q*NP[3];inst(st[i%5],(x,y,h(x,y)),r.uniform(0,360),r.uniform(.06,.2))
def s38(n):
    newpond(n);P=person('lb3');ho=shoulder(P,.95);y0,y1=.55,-.95;zz=lambda y:h(0,y);walk(P,n,[(.05,y0,zz(y0)),(.02,-.12,zz(-.12)),(.0,-.62,zz(-.62)),(-.02,y1,zz(y1))],lambda p,i:(ho(p,i),p.add('spine',Rx(7*(1-S01(i/n)))),p.hang('L',9,3+14*math.sin(i*.3),24),p.set('neck',Rx(2)),p.set('head',Rx(-2)),p.face(0,0,1,0,5)));expr(P,[(1,.5),(n,1.1)]);go(36,n,(0,(-.22,-2.30,1.02),(.03,.2,.72)),(1,(-.24,-2.95,1.42),(.0,-.9,1.16)))
def s39(n):
    newpond(n);x,y=-.35,.95;z=h(x,y);P=person('lb3');P.root.location=(x,y,z);P.root.rotation_euler.z=math.radians(20);bpy.context.view_layer.update();w=(0,-.74,.03);hits=[f for f in M.dig(P,1,n+1,w,30,.95) if f<n];W=V((x,y,z))+Matrix.Rotation(math.radians(20),3,'Z')@V(w);D.chips(tuple(W+V((0,0,.05))),hits,14,3,.05,2.0,B.ground('chipm',('#6d3a24','#a8643f','#d3a071'),3.,.6,.02),(-.2,-.6,0))
    for j,f in enumerate(hits):D.dust(tuple(W),f,f+3,5,.15,7+j,'#d9a274',.09,(.1,-.1),1.,(12,20))
    expr(P,[(1,.4),(n,.6)]);go(38,n,(0,(.62,-1.30,.80),(-.16,.95,-.20)),(1,(.45,-1.55,1.10),(-.12,1.05,-.16)))
def lastyard(n):
    s=yard(n,M.even,dict(az=163,elev=30,strength=5.2,fill=.82),door=-1.72,y=1.15,seed=8,dc='#2f7f86',bush=10,x=2.66,cl=((-4,5,7),(-4,11,6)));import thanjavur as J;return s
def leanspot():return V((.34,1.02,.0))
def openkudal(n,push=None):
    """the worn kudal stands against the wall by the door for all to see; push(i) 0..1 sets it straight"""
    o=kudal(None,1.);o.rotation_mode='QUATERNION'
    for i in range(1,n+1):
        k=push(i) if push else 1.;d=V((.20*(1-k)+.02,.26,1)).normalized();b=V((.36,.84,.0));o.location=b+d*.43;o.rotation_quaternion=tq(d,(-.45,-1,.1));o.keyframe_insert('location',frame=i);o.keyframe_insert('rotation_quaternion',frame=i)
    return o
def paddyside():
    import thanjavur as J;B._M['padw']=D.tankwater('padw',2.,0.,'#2a6a7c','#4f9cae','#f0c890');J.paddy([(-9.6,-.6,2.1,14.1)],.60,3,.0)
def s40(n):
    lastyard(n);paddyside();f=int(n*.52);o=openkudal(n,lambda i:S01((i-4)/(f-4)));P=person('son2');P.root.location=(.84,.46,0);P.root.rotation_euler.z=math.radians(-26);bpy.context.view_layer.update();L=local(.84,.46,0,-26,P.h);R=Matrix.Rotation(math.radians(26),3,'Z')
    def fn(p,i,m,t):k=S01((i-4)/(f-4));d=V((.20*(1-k)+.02,.26,1)).normalized();g=V((.36,.84,0))+d*.84;u=S01((i-f-3)/9);q=g;fist(p,'R',L(q),.8-.2*u,tuple(R@d),tuple(R@V((-.6,.8,0))),(-1,.2,-.4));p.hang('L');p.look(L((.36,.2,.8)).lerp(L((-.3,-1.4,1.45)),u),.75);p.face(0,0,-6*(1-u),0,4+4*u)
    act(P,1,n,fn,.3);expr(P,[(1,.3),(n,1.1)]);go(37,n,(0,(.26,-1.75,.96),(.50,.7,.80)),(1,(.18,-1.85,1.12),(.48,.7,.92)))
def s41(n):
    lastyard(n);paddyside();openkudal(n);c=M.cot(1.5,.8,.42);c.location=(-.70,.42,0);c.rotation_euler.z=math.radians(-4);P=person('lb3');P.root.location=(-.34,.28,0);P.root.rotation_euler.z=math.radians(10);bpy.context.view_layer.update()
    def fn(p,i,m,t):
        p.loc=V((0,.12,.43/P.h+.118));p.set('hips',Rx(4));p.set('spine',Rx(6+.6*math.sin(i*.1)));p.set('chest',Rx(4))
        for S_,x in H.SD:a=p.J['foot'+S_];p.leg(S_,V((x*.14,-.30,a.z)),Rz(10*x),V((x*.16,-1,.25)));k=p.g('thigh'+S_)[1].lerp(p.g('shin'+S_)[1],.70);palm(p,S_,k+V((0,.03,.112)),(-x*.15,-1,-.2),False,.25)
        a=bump(i,3,14,n*.42,n*.42+14);p.set('neck',Rz(18*a),Rx(2));p.set('head',Rz(22*a),Rx(1));p.face(0,12*a,-2*a,0,5)
    act(P,1,n,fn,.4);expr(P,[(1,.8),(int(n*.5),1.1),(n,1.3)]);Q=person('son2')
    Q.root.location=(.86,.55,0);Q.root.rotation_euler.z=math.radians(-24);act(Q,1,n,lambda p,i,m,t:(p.look(V((-1.0,-.7,1.1)),.6),p.face(0,0,0,0,4)),.6);expr(Q,[(1,.9),(n,1.1)]);go(36,n,(0,(.24,-2.45,1.14),(.20,.6,.86)),(1,(.10,-2.80,1.28),(.18,.7,.92)))
# ================= signature shots: each replaces the shot of the same number (s28n replaces s28 and s29). The old ones are kept above, outside T =================
def fly(n,fn,near=.02,w=3.5,floor=None):
    """camera placed on every frame: fn(i 1..n) -> position, target, lens. The whole path is smoothed over about w frames, so it starts slowly, glides and lands softly"""
    A=np.array([[*q[0],*q[1],q[2]] for q in(fn(i) for i in range(1,n+1))],float);R=int(w*3);kr=np.exp(-.5*(np.arange(-R,R+1)/w)**2);kr/=kr.sum();Z=np.pad(A,((R,R),(0,0)),'edge');A=np.stack([np.convolve(Z[:,j],kr,'valid') for j in range(7)],1)
    if floor:
        for a in A:a[2]=max(a[2],floor(a[0],a[1]))
    c=B.cam(30);c.data.clip_end=20000;c.data.clip_start=near
    for i in range(1,n+1):
        p,t,l=V(A[i-1,:3]),V(A[i-1,3:6]),A[i-1,6];B.look(c,p,t);c.data.lens=l;c.keyframe_insert('location',frame=i);c.keyframe_insert('rotation_quaternion',frame=i);c.data.keyframe_insert('lens',frame=i)
    return c
def head(P,f):
    """where his face is in the world on frame f"""
    bpy.context.scene.frame_set(f);bpy.context.view_layer.update();b=P.arm.pose.bones['head'];return P.arm.matrix_world@b.matrix@V((0,.02,0))
def s01n(n):
    M.hotworld(dict(az=222,elev=40,rot=.35),dict(seed=1),near=(-6,6,-3,12),fine=.08,clear=((0,.1,1.5),(.0,-1.9,1.25),(.9,-.6,1.25)),**FOREST);P=person('lb1');X0,Y0,A=-.10,.12,12;P.root.location=(X0,Y0,0);P.root.rotation_euler.z=math.radians(A);bpy.context.view_layer.update();sp=kudal(P);f1=int(n*.26);br=M.branch(4,1.05)
    b0,b1=V((-.24,-.60,.11)),V((-.16,-.50,.33));T_=lambda i:(S01((i-f1)/7),S01((i-f1-7)/(n*.26)));G=lambda i:b0.lerp(b1,T_(i)[1])+V((0,-.02,.10))*math.sin(math.pi*T_(i)[1])
    def fn(p,i,m,t):
        k=S01((i-1)/(f1-1));u,d=T_(i);kneel(p,50+4*u-10*d,.33);c=V((-.10+.36*k,-.50,.165-.040*k));dr=V((.97,.05,-.05));lie(P,sp,p,i,c,dr,(0,-1,.05),-.34+.02*k,-.06,'RL' if u<=0 else '')
        if u>0:g=G(i);a=c+dr*-.32;fist(p,'R',a.lerp(g,u),.85,(1,0,-.1),(0,-.7,-1),(-1,.3,.1));fist(p,'L',(c+dr*-.06).lerp(g+V((.19,-.01,.0)),u),.85,(-1,0,.1),(0,-.7,-1),(1,.3,.1))
        lk=S01((i-n*.70)/6)*(1-.9*S01((i-n*.86)/6));e=S01((i-n*.40)/9);p.look(V((.95,-.75,.25)).lerp(V((.5,-1.3,.85)),e).lerp(V((-1.4,-1.2,1.0)),lk),.70);p.face(0,-8*lk,-5*(1-e),0,6*e)
    act(P,1,n,fn,.2);expr(P,[(1,.5),(n,1.)],'worry');R_=Matrix.Rotation(math.radians(A),3,'Z')
    for i in range(1,n+1):u,d=T_(i-1);w=V((X0,Y0,0))+R_@((G(i-1)+V((-.05,0,0)))*P.h);key(br,i,loc=w,rot=(.15*d,.13*d,math.radians(-172+178*d)))
    pr=M.ferns(3,43)                                          # the bush the lens sits in
    for x,y,a,sc in((1.02,-.10,20,.62),(1.30,-.02,130,.7),(1.45,.30,10,.7),(.78,.12,300,.62)):inst(pr[int(a)%3],(x,y,-.02),a,sc)
    b2=M.branch(9,1.0);b2.hide_render=True;fa,fb2=int(n*.38),int(n*.52)           # the cut branch that drops over the lens
    for i in range(1,n+1):k=S01((i-fa)/(fb2-fa))**1.4;key(b2,i,loc=(1.02,-.95,.92-.62*k),rot=(.3-.5*k,-.45+.40*k,math.radians(74+12*k)))
    q=head(P,int(n*.9));q0=head(P,4);a=V((.42,-1.95,1.02));b=V((.52,-1.72,.86));c_=V((1.02,-1.02,.98));e_=V((.54,-1.32,1.03));B_=V((.30,-.40,.30))
    def cam(i):
        k=(i-1)/(n-1);u=S01(k/.46);v=S01((k-.50)/.26);w=S01((k-.64)/.36);p=a.lerp(b,u).lerp(c_,v).lerp(e_,w);t=(B_.lerp(q0,.16+.20*u)).lerp(q+V((.06,0,-.10)),S01((k-.50)/.28));return p,t,26+12*S01((k-.45)/.5)
    fly(n,cam)
def s08n(n):
    M.hot(az=205,elev=48,strength=4.8,rot=.6,cloud=1.,dens=(.44,.60),D_=5200);f,riv,rl,G,zg,C,zc,pd=valleyland(n,'river',.35,hot=1);ys=np.linspace(-240,262,200);mr=D.flowmat('rivw',.30,.35,('#0d5f9e','#2f97d4','#eefaff'));ribbon('riv',[(float(riv(y)),y,float(rl(y))-.35) for y in ys][::-1],19.,mr,0.,7);D.run(mr,n,9.)
    p=[(a,b,max(z-1.62,float(rl(b))-.30)) for (a,b),z in zip(G,zg)];k=len(p);mw=D.flowmat('hillw',.40,.62,('#0f6cb0','#3aa6e0','#ffffff'),emit=.08,soft=3.);o=ribbon('hw',p,[3.0+2.6*i/k for i in range(k)],mw,.0,7);D.run(mw,n,34.);L=o['len'];pa=np.array(p);uu=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pa,axis=0),axis=1))];P_=lambda u:V([float(np.interp(u,uu,pa[:,j])) for j in range(3)])
    f1,f2=int(n*.26),int(n*.74);u0=L*.10;hit=P_(u0);S_=V((hit.x-1.5,hit.y+14,hit.z+74));U=lambda i:u0+(L*.80-u0)*max(0,min(1,(i-f1)/(f2-f1)))**1.05
    keyval(mw,'front',[(1,u0-1),(f1,u0),(f2,L*.80+14),(n+1,L+20)])
    dm=Sh('dropm2');dm.set(Base_Color='#2b8fd8',Roughness=.03,Specular_IOR_Level=.9,Emission_Color='#1f86d8',Emission_Strength=.12);v,fc=B.ball(0,0,0,.62,.62,.78,24,16);v=[(x*(1-.55*max(0,z/.78)**1.5),y*(1-.55*max(0,z/.78)**1.5),z*(1+.7*max(0,z/.78)**2)) for x,y,z in v];dr=B.mesh('bigdrop',v,fc,dm.done(),True)
    D_=lambda i:S_.lerp(hit,((i-1)/(f1-1))**1.25) if i<=f1 else hit
    for i in range(1,f1+2):key(dr,i,loc=D_(i),rot=(0,0,i*.1),sc=(1+.06*math.sin(i*1.3),1-.06*math.sin(i*1.3),1) if i<=f1 else .001)
    r=random.Random(3);q=B._hide(B.mesh('rs',*B.ball(0,0,0,.10,.10,1.1,8,6),dm.m,True))          # other drops falling beside it
    for j in range(46):
        o_=B.link(bpy.data.objects.new('rdrop',q.data));a=r.uniform(0,TAU);R=r.uniform(3,26);w=V((math.cos(a)*R,math.sin(a)*R,r.uniform(-22,26)))
        for i in(1,f1//2,f1,f1+14):key(o_,i,loc=D_(min(i,f1))+w+V((0,0,-3.*max(0,i-f1))))
    D.spray(tuple(hit+V((0,0,.4))),n,.30,70,(0,-2,13),5.5,f1,4,life=20,mat=PL('spl','#dff3ff',.1,emit=.35))
    s=Sh('puffc');l=s.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.35;fc=D.N(s.nt,l.outputs['Facing']);s.set(Base_Color='#ffffff',Emission_Color='#eaf4fb',Emission_Strength=.55,Roughness=1.,Alpha=((1.-fc)**2.6)*.13);s.m.surface_render_method='BLENDED';pf=B._hide(B.mesh('puff',*B.ball(0,0,0,1,n=20,m=12),s.done(),True))
    for j in range(11):o_=B.link(bpy.data.objects.new('puff',pf.data));o_.visible_shadow=False;a=r.uniform(0,TAU);R=r.uniform(9,24);z=r.uniform(-34,-8);o_.location=S_+V((math.cos(a)*R,math.sin(a)*R,z));x=r.uniform(4,9);o_.scale=(x*1.5,x*1.3,x*.7)
    vil=V((24,68,-3))
    def cam(i):
        if i<=f1:d=D_(i);k=(i-1)/(f1-1);up=V((1.2,5.2-1.4*k,6.2-3.0*k));return d+up,d+V((0,-4.0-5*k,-6-2*k)),24
        g=S01((i-f2)/(n-f2));e=S01((i-f1)/7);u=U(i);a,b=P_(u-9),P_(u+15);pos=(hit+V((1.2,3.8,3.2))).lerp(a+V((0,0,4.6)),e);t=(hit+V((0,-9,-8))).lerp(b+V((0,0,-1.)),e)
        if i>f2-8:h_=S01((i-f2+8)/(n-f2+8));pos=pos.lerp(V((31,127,21)),h_);t=t.lerp(vil,S01((i-f2+8)/(n-f2+4)))
        pos.z=max(pos.z,h(pos.x,pos.y)+2.0);return pos,t,24-3*g
    fly(n,cam,.1,4.,lambda x,y:h(x,y)+1.6)
def s12n(n):
    c=lambda y:-.04+.20*np.sin((np.asarray(y,float)+.55)*2.1);M.hot(az=226,elev=42,rot=.8);M.setland(seed=6,rough=.35);f0=M._L['f'];Y0,Y1=-.50,-3.1;W=.25;OV=.05
    M._L['f']=lambda x,y:f0(x,y)-.20*(1-M.S(np.abs(np.asarray(x,float)-c(y)),W-.03,W+.005))*M.S(-np.asarray(y,float),-Y0-.01,-Y0+.05);M.land((-3.2,3.2,-3.4,6),.04,M.earthm('earth',0.,.0,M.HOT));f1=M._L['f'];M._L['f']=f0;M.cover(clear=((0,.6,1.7),(0,-1.2,1.9)),seed=6,bush=40,tree=24,big=12,lv=20,grs=90,peb=0,x0=2.4);M.village([(-3.6,16,16),(3.4,20,-10),(.2,27,4)],1)
    st=B.stones(6,8,B.ground('peb',('#5f3422','#9a5d3e','#cc9a72'),2.,.6,.03),.5);r=random.Random(2);B.scatter(st,[(x,y,h(x,y)-.01) for x,y in((r.uniform(-2.4,2.4),r.uniform(-3,3)) for _ in range(190)) if abs(x-float(c(y)))>W+.06],'pebbles',.03,.14,3)
    fo,fc=int(n*.16),int(n*.66);NN=40;m=M.earthm();ys=np.linspace(Y0-.01,Y1,NN+1);rim=PL('peel','#8a4220',.9,bump=.6,scale=24)   # the page: two rows of flaps, hinged on the outer edge
    for j in range(NN):
        y0,y1=ys[j],ys[j+1];t=j/NN
        for sd in(-1,1):
            xa,xb=float(c(y0)),float(c(y1));hy=(y0+y1)/2;hx=(xa+xb)/2+sd*(W+OV);z0=h(hx,hy)+.007;nx=7;v=[];F=[]
            for a_ in range(nx):
                u=a_/(nx-1);bend=.0
                for (yy,xx) in((y0,xa),(y1-.001,xb)):v.append((xx+sd*(W+OV)*(1-u)-hx,yy-hy,h(xx+sd*(W+OV)*(1-u),yy)+.007-z0))
            k_=len(v);v+=[(x,y,z-.022) for x,y,z in v]
            for a_ in range(nx-1):F+=[(a_*2,a_*2+1,a_*2+3,a_*2+2) if sd>0 else (a_*2,a_*2+2,a_*2+3,a_*2+1),(k_+a_*2,k_+a_*2+2,k_+a_*2+3,k_+a_*2+1)];F+=[(a_*2,a_*2+2,k_+a_*2+2,k_+a_*2),(a_*2+1,k_+a_*2+1,k_+a_*2+3,a_*2+3)]
            e_=(nx-1)*2;F.append((e_,e_+1,k_+e_+1,k_+e_));o=B.mesh('flap',v,F,m,False);o.data.materials.append(rim);o.data.polygons.foreach_set('material_index',[0 if q%4==0 and q<4*(nx-1) else 1 for q in range(len(F))]);o.location=(hx,hy,z0)
            o.shape_key_add(name='Basis');kb=o.shape_key_add(name='curl')
            for q_,vv in enumerate(o.data.vertices):d=abs(vv.co.x)/(W+OV);kb.data[q_].co=(vv.co.x*(1-.25*d*d),vv.co.y,vv.co.z+.10*d*d)
            a0=fo+t*n*.24;b0=fc+t*n*.17
            for i in range(1,n+1):k=S01((i-a0)/9)*(1-S01((i-b0)/7));key(o,i,rot=(0,sd*math.radians(148)*k,0));kb.value=k;kb.keyframe_insert('value',frame=i)
    mw=D.flowmat('glw',3.,.55,('#0560c8','#1f9cf4','#e6f8ff'),emit=.75,soft=.16);yy=np.linspace(Y0-.02,Y1,90);o=ribbon('glow',[(float(c(y)),y,h(float(c(y)),y)-.075) for y in yy],W*1.94,mw,0.,7);L=o['len'];D.run(mw,n,2.4);keyval(mw,'front',[(1,-1),(fo+3,-.1),(int(fo+3+n*.28),L+.3),(n+1,L+.3)]);keyval(mw,'tail',[(1,-9),(fc-4,-.6),(int(fc-4+n*.20),L+.6),(n+1,L+.6)])
    for j in range(5):
        y=Y0-.3-j*.48;d=bpy.data.lights.new('bl','POINT');d.color=(.12,.50,1.);d.shadow_soft_size=.15;q=B.link(bpy.data.objects.new('bl',d));q.location=(float(c(y)),y,.06);a0=fo+6+j*n*.05;b0=fc-2+j*n*.03
        for i in range(1,n+1,2):d.energy=9*S01((i-a0)/8)*(1-S01((i-b0)/8));d.keyframe_insert('energy',frame=i)
    P=person('lb1');P.root.location=(-.02,.26,0);bpy.context.view_layer.update();st=M.stick(P,.95);L_=local(-.02,.26,0,0,P.h);G=[(float(c(y)),y,0) for y in np.linspace(Y0+.03,Y0-.55,7)];q_,Lg=M.groove(G,.045,n,[(1,-.1),(int(n*.80),-.1),(n,.34)],z=.014,name='gr9');fr=int(n*.80)
    def fn(p,i,m_,t):
        dg=.34*max(0,min(1,(i-fr)/(n-fr)));j=min(len(q_)-1,int(dg/Lg*len(q_)));q=L_(q_[j])+V((0,0,.05*(1-S01((i+2)/5))+.10*bump(i,fo,fo+6,fr-8,fr)));kneel(p,32,.30);M.hold(p,st,i,q,chest(p,-.12,-.36,-.15),P);k_=p.g('thighL')[1].lerp(p.g('shinL')[1],.62);palm(p,'L',k_+V((.004,.085,.150)),(-.2,-1,-.3),False,.25);e=bump(i,fo+2,fo+12,fc,fc+14);u=S01((i-n*.90)/5);p.look(V((0,-1.3,.15)).lerp(V((.05,-2.6,.55)),max(e,u)),.58);p.face(-.35*e,0,-8+3*e,5*e,10*e+5*u)
    act(P,1,n,fn,.2);expr(P,[(1,.1),(fo+4,.1),(fo+18,1.1),(fc+8,.7),(n,1.1)])
    a=head(P,n-3)                                             # bird's eye with a slow turn, then a spiral down to his face
    def cam(i):
        k=(i-1)/(n-1);u=S01((k-.22)/.72);th=math.radians(-90-42*(1-S01(k/.96)));R=.16+2.42*u;c0=V((0,-.95,0)).lerp(V((0,-.50,0)),u);return V((c0.x+math.cos(th)*R,c0.y+math.sin(th)*R,4.2-3.25*u)),V((.0,-.95,.0)).lerp(V((.02,-.45,.30)),u).lerp(a+V((0,0,-.30)),S01((k-.55)/.4)*.8),27+6*u
    fly(n,cam)
def s17n(n):
    c=lambda y:np.asarray(y,float)*0;M.hotworld(dict(az=232,elev=44,rot=.15),dict(chan=c,w=1.5,d=.32,bank=.20,seed=13),near=(-4,4,-4,12),fine=.06,**{**FOREST,'x0':1.7,'peb':900,'clear':((0,0,2.5),(-1.5,-.2,1.9))});P=person('lb1');A=10;P.root.location=(-.10,.42,-.32);P.root.rotation_euler.z=math.radians(A);bpy.context.view_layer.update();w=(0,-.74,.02);hold=int(n*.44);hits=[f for f in M.dig(P,1,n-hold+6,w,30,.25) if f<n-hold];f0=hits[0];W=V((-.10,.42,-.32))+Matrix.Rotation(math.radians(A),3,'Z')@V(w);cm=B.ground('chipm',('#7a3a1c','#c0642e','#eaa662'),3.,.6,.02)
    D.chips(tuple(W+V((0,0,.03))),hits[:1],46,3,.044,2.3,cm,(0,-.5,0));D.chips(tuple(W+V((0,0,.03))),hits[:1],60,8,.022,3.0,cm,(0,-.3,0));D.chips(tuple(W+V((.1,.05,.03))),hits[:1],26,12,.045,2.2,cm,(.6,.6,0));D.dust(tuple(W),f0,f0+2,16,.17,7,'#f0a45c',.13,(.1,-.1),1.2,(14,24));D.chips(tuple(W+V((0,0,.03))),hits[1:],14,5,.05,2.,cm,(-.2,-.6,0))
    r=random.Random(4);st=B.stones(5,6,cm,.5)
    for i in range(40):x,y=r.uniform(-.7,.7),r.uniform(-1.0,.3);inst(st[i%5],(x,y,h(x,y)),r.uniform(0,360),r.uniform(.06,.19))
    expr(P,[(1,.6),(n,.8)],'stern');fz=f0+4;M.freeze(fz,hold);a=head(P,fz)
    def cam(i):
        k=S01((i-fz+2)/(hold+1));u=S01((i-1)/fz);z=S01((i-fz-hold)/(n-fz-hold));th=math.radians(-90-8-84*k);R=(1.42-.20*u)+.55*math.sin(math.pi*min(1,k))*.6+.38*k;t=(W+V((0,.05,.62-.10*u))).lerp(W.lerp(a,.66)+V((0,0,.02)),S01(k*1.4));pos=V((W.x+math.cos(th)*R,W.y+.10+math.sin(th)*R,-.12+.10*u+.30*math.sin(math.pi*min(1,k))+.62*k));return pos+V((0,0,.05*z)),t+V((-.10*k,.10*k,.11+.10*z)),26
    fly(n,cam)
def s25n(n):
    ch=lambda y:np.asarray(y,float)*0;s,_=M.hotworld(dict(az=200,elev=40,cloud=.9,dens=(.48,.62)),dict(chan=ch,w=1.3,d=.9,bank=.0,rough=.25,seed=13,rag=.0),near=(-5,5,-9,16),fine=.07,bush=130,tree=60,big=22,lv=60,peb=700,x0=1.5,front=-7.,clear=((-.2,-5.6,1.9),(0,-7,1.9)))
    wd=bpy.context.scene.world;keyval(wd,'drift',[(1,.2),(n,2.1)])
    for i in range(1,n+1):
        k=(i-1)/(n-1);a=math.radians(266-172*k);e=math.radians(20+44*math.sin(math.pi*k));s.rotation_mode='QUATERNION';s.rotation_quaternion=V((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))).to_track_quat('Z','Y');s.keyframe_insert('rotation_quaternion',frame=i);w=math.sin(math.pi*k);s.data.color=(1,.70+.23*w,.42+.40*w);s.data.keyframe_insert('color',frame=i)
    P=person('lb1',beard='full');M.ageing(P,[(1,0.),(int(n*.18),0.),(int(n*.86),1.),(n+1,1.)]);y0,y1=3.2,-1.2;zf=-.90;hs=[]
    ho=shoulder(P,.1);os_=[ho.o,kudal(P,.5),kudal(P,.95)];c1,c2=int(n*.36),int(n*.68)
    def fn(p,i):
        ho(p,i)
        for o in os_[1:]:o.location=ho.o.location;o.rotation_mode='QUATERNION';o.rotation_quaternion=ho.o.rotation_quaternion;o.keyframe_insert('location',frame=i+1);o.keyframe_insert('rotation_quaternion',frame=i+1)
        k=i/n;p.add('spine',Rx(5*k));p.hang('L',9,3+12*math.sin(i*.28),22);p.set('neck',Rz(4*math.sin(i*.09)),Rx(1-7*k));p.set('head',Rz(4*math.sin(i*.09)),Rx(-6*k));p.face(0,0,4*k,0,5)
    walk(P,n,[(-.02,y0,zf),(-.02,y1,zf)],fn);expr(P,[(1,.3),(n,1.)])
    for o,a,b in zip(os_,(0,c1,c2),(c1,c2,n+9)):
        for f,hd in((0,a>0),(a,False),(b,b<n)):o.hide_render=hd;o.keyframe_insert('hide_render',frame=max(0,f))
    # the ground in front is a plug that slides away: the cut end of the trench keeps pace with him
    m=M.earthm();r=random.Random(5);X=np.linspace(-.82,.82,34);Yl=np.linspace(0,-11,150);f=lambda x,y:M.setland and None
    fl=dict(M._L);M.setland(hills=1.,rough=.25,seed=13);hf=M._L['f'];M._L.update(fl)
    def plug(sg,nm):
        XX,YY=np.meshgrid(X,np.linspace(0,sg*16,120));top=fastm(nm+'t',XX,YY,np.zeros_like(XX)+.022,m);Zc=np.linspace(.022,-1.0,16);XX2,ZZ=np.meshgrid(X,Zc);jg=.05*fb(XX2*3,ZZ*4,o=4,s=3)*(ZZ<.0);v=np.stack([XX2,sg*(.02+jg*0)-jg-.02,ZZ],-1).reshape(-1,3);face=M.fastmesh(nm+'f',v,M.gridf(len(X),16),m,True);face.parent=top;return top
    def fastm(nm,XX,YY,Z,m):return M.fastmesh(nm,np.stack([XX,YY,Z],-1).reshape(-1,3),M.gridf(XX.shape[1],XX.shape[0]),m,True)
    a=plug(-1,'pf');b=plug(1,'pb');b.location=(0,y0+.85,0);Y=lambda i:y0+(y1-y0)*(i-1)/n-.46
    for i in range(1,n+2):key(a,i,loc=(0,Y(i),0))
    lp=[B._hide(Im.lump(1.,PL('hclod%d'%j,cc,.95,bump=.6,scale=20),j+40)) for j,cc in enumerate(('#8a4420','#c8682e','#e29a58'))]
    for f_ in range(-6,n,1):
        for _ in range(2):                                         # earth thrown out to both banks as the cut moves on
            o=B.link(bpy.data.objects.new('clod',r.choice(lp).data));sd=r.choice((-1,1));x=sd*r.uniform(.28,.58);sc=r.uniform(.014,.034);vx,vz=sd*r.uniform(1.0,2.1),r.uniform(2.4,3.9);fs=max(1,f_)
            key(o,0,sc=.0001)
            for g in range(0,23,2):
                tt=g/24+(fs-f_)/24;z=-.10+vz*tt-4.9*tt*tt;xx=x+vx*tt;gnd=.05 if abs(xx)>.75 else -.9;key(o,fs+g,loc=(xx,Y(fs)+.10-.9*tt,max(z,gnd)),rot=(tt*9,tt*7,0),sc=sc if fs+g>=f_ else .0001)
    def cam(i):
        k=(i-1)/(n-1);y=y0+(y1-y0)*(i-1)/n;u=S01(k);return V((-.62+.86*u,y-1.80-.10*u,.34+.96*u)),V((.02,y+.1*u,.36-.12*u)),33-3*u
    fly(n,cam)
def s28n(n):
    c=lambda y:.62+1.9*(1-np.cos(np.clip(np.asarray(y,float)-3.2,0,7)*.42));PD=(.15,-1.75,4.4,2.75,1.05);M.hotworld(dict(az=214,elev=46,strength=5.6,rot=.25,cloud=.9),dict(chan=c,w=1.25,d=.66,pond=PD,seed=15,rough=.5,bank=.16),near=(-7,7,-6,13),fine=.08,wetk=.0,green=.30,clear=((-.4,1.3,1.5),(0,1,1.5),(-6,14,4.5),(-1.6,18,4),(5.4,16,4)),bush=46,tree=22,big=18,lv=0,grs=300,peb=300,x0=2.0,front=.8);M.village([(-6.2,13,20),(-1.8,19,4),(6.4,17,-16)],1)
    y0,ym=11.2,.92;f1=int(n*.50);YF=lambda i:y0+(ym-y0)*((i-1)/(f1-1))**.92 if i<=f1 else ym-3.2*(1-math.exp(-(i-f1)/9.));zf,zl=-.66,-.34;ys=np.linspace(12.6,ym,110);pt=[(float(c(y)),y,zl) for y in ys];L0=np.r_[0,np.cumsum([math.hypot(a[0]-b[0],a[1]-b[1]) for a,b in zip(pt,pt[1:])])];m=D.flowmat('bw',1.5,.60,('#075a9c','#1c94d8','#f2fbff'),soft=.35,emit=.08);o=ribbon('cw',pt,1.34,m,0.,9);D.run(m,n,5.)
    keyval(m,'front',[(i,float(np.interp(-YF(i),-ys,L0))-.45) for i in range(1,f1+1)]+[(f1+1,L0[-1]+2),(n+1,L0[-1]+2)])
    w,pm=M.pondwater(PD,-.86);D.run(pm,n,1.6);[key(w,i,loc=(0,0,-.86+.52*S01((i-f1+2)/(n-f1)*.9))) for i in range(1,n+1,2)]
    # the falling lip at the mouth
    m3=D.flowmat('lip',2.,.95,('#1076ba','#4ab4ea','#ffffff'),soft=.15,emit=.12);q=[(float(c(ym)),ym-.16*j,zl-.012*j-.030*j*j) for j in range(6)];o3=ribbon('lip',q,[1.26+.07*j for j in range(6)],m3,.0,9);D.run(m3,n,3.6);keyval(m3,'front',[(1,-1),(f1-1,-.2),(f1+4,2),(n+1,2)])
    # the wall of water: a rolling crest that follows the bend
    nu,nv=33,30;fm=D.flowmat('crest',3.4,1.7,('#3f9fd6','#a9dcf3','#ffffff'),solid=True,emit=.14);D.run(fm,n,4.);A,Bv=np.meshgrid(np.linspace(-1,1,nu),np.linspace(0,1,nv));cr=B._hide(M.fastmesh('crestp',np.zeros((nu*nv,3)),M.gridf(nu,nv),fm,True,dict(u=np.where(Bv<.16,Bv/.16*.75,.75+(Bv-.16)*1.9).ravel(),v=A.ravel()*.55)));cr.hide_render=False;cr.hide_viewport=False;cr.location=(0,0,0);cr.shape_key_add(name='Basis');F_=list(range(1,min(n,f1+17)+1,2))
    for j,i in enumerate(F_):
        y=YF(i);dec=1-S01((i-f1-1)/13);H_=(.40+.03*math.sin(i*.9))*dec+.02;wd=.66+.9*(1-dec);prof=np.where(Bv<.16,np.sin(np.clip(Bv/.16,0,1)*math.pi/2)**.8,1-.35*M.S(Bv,.16,.9));yy=y-.05+Bv*1.9+.09*fb(A*1.8+i*.3,Bv*2+j*.7,o=3,s=3)-.16*(1-A*A)*(1-Bv)*1.-.20*np.exp(-((Bv-.16)/.10)**2);xx=(c(np.maximum(yy,ym)) if i<=f1 else float(c(ym)))+A*wd;base=zf if i<=f1 else (zl-.10-.50*min(1,(i-f1)/5));zz=base+H_*prof*(.95+.13*fb(A*1.6+i*.35,Bv*2.2+i*.2,o=3,s=8))-.10*np.abs(A)**4*prof
        k=cr.shape_key_add(name='w%d'%j);k.data.foreach_set('co',np.stack([xx,yy,zz],-1).astype(np.float32).ravel())
        for f_,v_ in((i-2,0),(i,1),(i+2,0)):k.value=v_ if not(j==len(F_)-1 and f_>i) else 1;k.keyframe_insert('value',frame=f_)
    cr.hide_render=False;cr.keyframe_insert('hide_render',frame=0);cr.hide_render=True;cr.keyframe_insert('hide_render',frame=F_[-1]+1)
    dm=PL('dropw','#e4f6ff',.06,emit=.35)
    for j,i in enumerate(range(2,f1+2,2)):y=YF(i);D.spray((float(c(y)),y+.05,-.24),n,.013,90,(0,-4.4,1.5),1.5,i,j+1,life=13,mat=dm)
    D.spray((float(c(ym)),ym-.5,-.45),n,.007,200,(0,-.9,3.8),1.7,f1+1,77,life=22,mat=dm)
    for j in range(4):D.spray((float(c(ym))+(j-1.5)*.3,ym-.75,-.50),n,.007,26,(0,-.6,1.5),1.,f1+8+j,j+90,life=12,every=7,mat=dm)
    x,y=-.34,1.18;P=person('lb3');P.root.location=(x,y,h(x,y));P.root.rotation_euler.z=math.radians(14);bpy.context.view_layer.update();sp=kudal(P,.95)
    def fn(p,i,m_,t):
        a=1-S01((i-f1+6)/8);k=S01((i-f1-2)/9);l=abs(math.sin(i*.5))*k;g=V((-.24,-.24,.84));fist(p,'R',g,.8,(0,.03,1),(.6,-.8,0),(-1,.3,-.4));put(P,sp,i,g+V((0,0,-.49)),tq((0,.02,-1),(-.5,-1,0)));q=chest(p,.30,-.16,-.40);armup(p,'L',q.lerp(chest(p,.36,-.22,.38+.05*l),k),(.25,-.15,1),curl=.10) if k>.02 else p.hang('L',12);p.set('chest',Rz(10*a),Rx(-5*k+2*l));p.set('neck',Rz(20*a),Rx(10*(1-k)-2));p.set('head',Rz(22*a),Rx(8*(1-k)-3+2*l));p.face(.12*l,8*a,-6*(1-k),3+10*k*l+3*k,11*k)
    act(P,1,n,fn,.4);expr(P,[(1,.5),(f1,.9),(f1+10,1.45),(n,1.45)]);a=head(P,n-4)
    ps=[(0.,V((float(c(4.3)),4.3,-.30))),(.16,V((float(c(3.9)),3.9,-.30)))]
    def cam(i):
        k=(i-1)/(n-1);yc=min(4.3-.5*S01(k/.2),YF(i)-1.25) if i<=f1 else 0;yc=max(yc,ym-1.25)
        if i<=f1:pos=V((float(c(yc)) if yc>ym else float(c(ym)),yc,-.26));e=S01((i-f1+12)/12);t=V((float(c(yc+3.4)),yc+3.4,-.22)).lerp(V((.15,1.2,.20)),e*.55)
        else:
            u=S01((i-f1)/(n-f1)*1.05);p0=V((float(c(ym)),ym-1.25,-.26));pos=p0.lerp(V((.42,-1.95,1.16)),u)+V((0,-.55,.0))*math.sin(math.pi*min(1,u));t=V((.15+.45*float(c(ym))*0+.20,1.9,.02)).lerp(a+V((.36,0,-.70)),S01((i-f1)/(n-f1)*1.5))
        return pos,t,21+12*S01((i-f1-2)/(n-f1-2))
    fly(n,cam)
def s31n(n):
    M.hot(az=212,elev=46,strength=5.6,rot=.45,cloud=.85);M.setland(seed=16,rough=.12);f0=M._L['f'];TX,TY,S_=7,11,1.5;XL=-S_*3-.0;Y0=-4.9
    x0,x1=-5.45,5.45;ya,yb=Y0-.05,Y0+TY*S_+.05;M._L['f']=lambda x,y:np.where((np.abs(np.asarray(x,float))<x1)&(np.asarray(y,float)>ya)&(np.asarray(y,float)<yb),-1.0,f0(x,y));M.land((-9,9,-9,20),.15,M.earthm('earth',0.,.35,M.HOT));M._L['f']=f0;M.cover(clear=((0,2,7.6),(0,8,7.6),(0,-5,7.6)),seed=16,bush=40,tree=36,big=30,lv=0,grs=200,peb=0,x0=6.2,near=20,green=1);M.village([(-8.6,19,18),(7.6,20,-16),(.6,25,2),(-3.6,27,-6)],1)
    em=D.crackm('crackh',('#7a3616','#c6642c','#ec9c54'),3.2);sl=PL('soilh','#7a3a1c',.95,bump=.6,scale=14);wm=M.pondm('padq');D.run(wm,n,1.2);lw=S_-.03;k=K();a=lw/2;k.add(([(-a,-a,0),(a,-a,0),(a,a,0),(-a,a,0)],[(0,1,2,3)]),em);k.add(([(-a,-a,0),(a,-a,0),(a,a,0),(-a,a,0),(-a,-a,-.12),(a,-a,-.12),(a,a,-.12),(-a,a,-.12)],[(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]),sl);k.add(([(-a+.05,-a+.05,-.085),(a-.05,-a+.05,-.085),(a-.05,a-.05,-.085),(-a+.05,a-.05,-.085)],[(3,2,1,0)]),wm)
    for u in(-1,1):k.add(B.box(u*(a-.025),0,-.14,.05,lw,.06),sl);k.add(B.box(0,u*(a-.025),-.14,lw,.05,.06),sl)
    tile=B._hide(k.build('tile'));stub=B._hide(maize(4,.40,True,9,'stubh'));rice=[B._hide(I.barley(.62,('#2f9a2c','#57b83a','#8fd650'),j+3,210,'rc%d'%j)) for j in range(2)];wht=B._hide(I.barley(.74,('#c9a22e','#e6c04a','#f2d873'),9,190,'wh9',True));r=random.Random(4);f1,f2=3,int(n*.66)
    for i in range(TX):
        for j in range(TY):
            x,y=(i-(TX-1)/2)*S_,Y0+(j+.5)*S_;xs=x+(.16 if x>-.1 else -.16)
            e=empty('t');e.location=(xs,y,.0);o=B.link(bpy.data.objects.new('tl',tile.data));o.parent=e
            if r.random()<.75:q=B.link(bpy.data.objects.new('st',stub.data));q.parent=e;q.scale=(1.2,1.2,r.uniform(.7,1.1));q.rotation_euler.z=r.uniform(0,6)
            q=B.link(bpy.data.objects.new('rc',(wht if i<2 else rice[(i+j)%2]).data));q.parent=e;q.location=(0,0,-.085);q.rotation_euler=(math.pi,0,r.randrange(4)*math.pi/2);q.scale=(1.34,1.34,r.uniform(.92,1.1))
            d=(TY-1-j)/(TY-1);fs=f1+(f2-f1)*(d**.9)+abs(i-3)*.9+r.uniform(-.8,.8);T_=10
            for g in range(1,n+1):u=S01((g-fs)/T_);key(e,g,loc=(xs,y,-.115*u*1.0+1.0*math.sin(math.pi*u)),rot=(-math.pi*u,0,0))
            if j%2==0 or i==3:D.spray((xs,y,.15),n,.009,16,(0,-.4,2.6),1.5,int(fs+T_*.55),i*20+j,life=13,mat=PL('dropw','#e4f6ff',.06,emit=.35))
    P=person('lb3');B.mesh('bundm',*B.box(0,-7.1,-1.1,12,4.3,1.115),M.earthm());P.root.location=(-.42,-5.55,.015);bpy.context.view_layer.update()
    def fn(p,i,m_,t):
        k=S01((i-n*.40)/12);l=math.sin(i*.2)
        for S2,x in H.SD:palm(p,S2,chest(p,x*.26,-.16,-.40).lerp(chest(p,x*.46,-.20,.06+.02*l),k),(x*.9,-.55,.2),True,.12)
        a=1-S01((i-n*.56)/9);p.set('neck',Rz(-34*a),Rx(2));p.set('head',Rz(-38*a),Rx(-1));p.set('chest',Rz(-16*a),Rx(-3*k));p.face(0,-12*a,0,4*k,10)
    act(P,1,n,fn,.5);expr(P,[(1,.8),(n,1.45)])
    def cam(i):k=(i-1)/(n-1);u=S01(k*.9+.05)*1.0;v=S01((k-.42)/.58);return V((.55-.15*v,2.4-10.2*(k*.55+.45*u),3.3-1.72*v)),V((.05-.62*v,9.0-14.2*(k*.45+.55*u),.35+.72*v)),25+5*v
    fly(n,cam)
if __name__=='__main__':
    a=B.args();mode=a[0]
    for s in a[1:]:
        s,_,fx=s.partition('@')
        t=time.time();B.reset(3);M._L.clear();n=N(s)
        try:
            globals()[s](n);D.air();B.setup((8 if mode=='draft' else 20) if mode!='film' else 12,blur=mode=='film')
            if s.endswith('n'):bpy.context.scene.view_settings.exposure={'s12n':-.06,'s08n':.02,'s28n':.04}.get(s,.12)      # the blue and orange shots are brighter: keeps them under the brightness and neon limits after the grade
            if mode!='film':
                for i,k in ([(x,int(x)) for x in fx.split(',')] if fx else [(0,max(1,int(n*.12))),(1,int(n*.92))]):t1=time.time();B.still(f'l-{s}-{i}' if not fx else f'lm-{s}-{i}',k,30 if mode=='draft' else 45);print('FRAME',s,k,'of',n,round(time.time()-t1,1),'s',flush=True)
            else:B.film(DIR+'/'+s,1,n)
            print('SHOT',s,n,'frames',round(time.time()-t,1),'s',flush=True)
        except Exception as e:
            import traceback;traceback.print_exc();print('FAILED',s,e,flush=True)
