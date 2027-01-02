"""How the Chenab Rail Bridge was built: a cracked mountain sewn with steel. python3 chenab_film.py -- draft|still|film <shot>[@frame,frame] ...   (or Blender -b --factory-startup -P chenab_film.py -- ...)
Shot times are raw narration seconds (episodes/jammukashmir-02-chenab/words.txt); the film runs at TEMPO. One or two shots per process: every shot builds the whole valley."""
import sys,os,math,random,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import chenab as C,bpy,numpy as np,lib as B
from lib import V
from mathutils import Matrix,Quaternion
from chenab import H,M,D,HW,Soup,K,PL,keyval,sweep,key,act,lean,local,kneel,squat,Rx,Ry,Rz,S01,TAU,man,walk,give,put,chest,fist,grip,palm,expr,inst,empty,ORG,DECK,HALF,FX,zg
TEMPO=1.17;FPS=24;DIR='kf-chenab'
T=[('s01n',0),('s02',2.40),('s03',5.20),('s04',7.52),('s05n',9.96),('s06',12.40),('s07',14.64),('s08',17.04),('s09n',19.28),('s10',22.40),('s11',24.04),('s12',25.76),('s13',27.36),('s14',30.00),('s15',32.12),('s16',34.00),('s17',35.16),('s18',36.64),('s19',39.36),('s20',40.80),('s21n',42.96),('s22',46.04),('s23',49.64),('s24',52.52),('s25',54.36),('s26n',56.56),('s27',58.80),('s28',61.88),('s29',65.24),('s30',68.12),('s31',70.48),('s32n',73.28),('s33',75.12),('s34',76.84),('s35',79.20),('s36',81.44),('s37',83.32),('s38',86.40),('s39',89.72),('s40',91.52),('s41',93.60),('s42',95.36),('end',98.6)]
F={a:(round(t/TEMPO*FPS),round(T[i+1][1]/TEMPO*FPS)) for i,(a,t) in enumerate(T[:-1])}
N=lambda s:F[s][1]-F[s][0]
RAW=dict(T)
for _a in[k for k in RAW if k.endswith('n')]:RAW[_a[:-1]]=RAW[_a];F[_a[:-1]]=F[_a]      # the older version of a replaced shot can still be made
def at(s,raw):return max(1,min(N(s),int((raw-RAW[s])/TEMPO*FPS)+1))          # frame inside shot s of a raw narration time
def go(lens,n,*k,e=B.ease,fstop=None):
    c=B.cam(lens,fstop);c.data.clip_end=20000;c.data.clip_start=.03;B.move(c,list(k),1,n,e);return c
# ================= places =================
VP1=(-255,-500);VPR=(172,-152)
def valley(n,vp,rz=0.,up=5.,state='none',light={},z=None,**k):
    """daylight, and the gorge as seen from a ledge at vp (world metres of the bridge)"""
    C.SINK[0]=None;C.day(**light)
    if z is None:z=float(zg(*vp)[0])+up;C.SINK[0]=(vp[0],vp[1],z)
    return C.gorge(n,(vp[0],vp[1],z),rz,state,**k)
def face(x,y,z,to,e=9,size=.9):
    """soft light on a face under a helmet"""
    return M.area((x,y,z),to,(size,size),e,(1,.94,.86))
def bar(p,S_,g,curl=.9):
    """a hand round a level bar or cable that runs across the body"""
    x=1 if S_=='L' else -1;Q=p.handq(S_,V((-x,0,.05)),V((0,-.8,-.6)));p.arm(S_,p.gripwr(S_,V(g),Q),Q,V((x*.75,.45,-.6)));p.curl(S_,curl,thumb=curl*.75)
def onrock(p,S_,g,up=(0,0,1),side=1):
    """open hand flat on a wall behind or beside the person; fingers along `up`, palm away from the body side"""
    x=1 if S_=='L' else -1;Q=p.handq(S_,V((-x*.25,-1,.0)),V(up));p.arm(S_,p.gripwr(S_,V(g),Q),Q,V((x*.6,-.3,-.9)));p.curl(S_,.08,thumb=.05,spread=5)
def hook_set(n,rows=5,close=True,**k):
    ed=k.pop('edge',-.30);cr=[([(.02,4.9),(.10,3.6),(.30,2.5),(.34,1.8),(.52,1.1),(.50,.5),(.70,-.3)],.085)];w=C.cliff(-1.25,2.6,-.3,4.8,.42,.021,5,cracks=cr,edge=ed);yf=C.surf();xc=lambda z:float(np.interp(z,[p[1] for p in reversed(cr[0][0])],[p[0] for p in reversed(cr[0][0])]))
    C.ledge(-3.2,3.4,-4.,2.6,drop=lambda X,Y:np.maximum(-X-1.7,(Y-1.0)*1.0+(X>-.4)*-9));return w,yf,xc
def rows_(yf,xc,z0,k,dz=.29,w=.19):return [((xc(z0-j*dz)-w,z0-j*dz),(xc(z0-j*dz-.07)+w,z0-j*dz-.08)) for j in range(k)]
# ================= the hook =================
def s01(n):
    valley(n,VPR,0,6.,light=dict(az=222,elev=36));w,yf,xc=hook_set(n);st=rows_(yf,xc,2.02,6,.24);fd=[(-1.15,-.30,.30),(-.92,-.46,.70),(-.66,-.52,1.02),(-.36,-.46,1.20),(-.12,-.14,1.62),(st[0][0][0]-.02,yf(*st[0][0])-.10,2.0)]
    s=C.Stitch(st,fd,yf,.023,.17,.03);s.run([(1,s.beg[1]+.45),(n*.55,s.beg[3]+.6),(n+1,s.beg[5]+.30)],n);C.skey(w,'close',[(1,.1),(n,1.)])
    def fn(p,i,L):
        g=L((-.50,-.50,1.12));p.set('hips',Rz(6));lean(p,3);Q=p.handq('R',V((.75,.2,.62)),V((.3,-.9,-.2)));q=g+V((0,0,.012*math.sin(i*.5)));p.arm('R',p.gripwr('R',q,Q),Q,V((-.8,.4,-.7)));p.curl('R',.92,thumb=.7);onrock(p,'L',L((-.06,yf(-.06,1.46)-.035,1.46)),(.25,.1,1));k=S01((i-n*.45)/8);p.look(L((.45,.2,1.45+.1*math.sin(i*.12))).lerp(L((-.15,-2.6,1.55)),k),.80);p.face(-.1,0,0,0,4+4*k)
    face(-.3,-2.2,1.0,(-.45,0,1.5),8);P=man('prof',-.52,-.04,0,16,n,fn,amt=.2);expr(P,[(1,.15),(n*.5,.3),(n,.8)]);go(35,n,(0,(-.22,-2.40,1.42),(-.15,0,1.38)),(1,(-.14,-2.72,1.44),(-.10,0,1.35)))
def s02(n):
    valley(n,VPR,0,6.,light=dict(az=222,elev=38));w,yf,xc=hook_set(n,edge=-.95);st=rows_(yf,xc,2.62,7,.24)
    # the free end comes forward from the last hole and runs along in front of the men
    C._M_=0;s=C.Stitch(st,[(xc(2.9)-.4,yf(0,2.9)+.3,2.9),(xc(2.8)-.3,yf(0,2.8)+.2,2.75)],yf,.024,.12,.03);m=s.o.data.materials[0];E=st[-1][1]
    tl=C.strand('tail',M.smooth([(E[0]-.02,yf(*E)+.1,E[1]),(E[0]+.02,yf(*E)-.06,E[1]),(E[0]+.12,-.25,1.06),(.72,-.58,1.03),(1.1,-.60,1.03),(1.7,-.60,1.02),(2.6,-.7,.8)],8),.024,m)
    s.n.hide_render=True;off=lambda i:.42*(i/n)+.05*math.sin(i*TAU/16);[keyval(m,'sl',[(i,off(i))],False) for i in range(1,n+2)];[setattr(k,'value',1.) for k in s.keys];C.skey(w,'close',[(1,.55),(n,1.)])
    for x0,z0,k2 in((-.55,2.5,4),(1.32,2.35,5)):
        xx=lambda z,x0=x0:x0+.05*math.sin(z*3);r2=[((xx(z0-j*.30)-.16,z0-j*.30),(xx(z0-j*.30)+.16,z0-j*.30-.09)) for j in range(k2)];q=C.Stitch(r2,[(x0-.3,yf(x0,z0)+.3,z0+.2),(x0-.2,yf(x0,z0)+.2,z0+.1)],yf,.022,.12,.03);q.n.hide_render=True;[setattr(k,'value',1.) for k in q.keys]
    def pull(ph):
        def fn(p,i,L):
            w_=math.sin(i*TAU/16+ph);p.loc=p.J['hips']+V((.05+.035*w_,.05,-.05));p.set('hips',Ry(4+2*w_),Rx(-3));p.set('spine',Ry(4+2*w_),Rx(5));p.leg('L',V((.19,0,p.J['footL'].z)),Rz(16));p.leg('R',V((-.15,.02,p.J['footR'].z)),Rz(-14))
            for S_,x in H.SD:c=L((P0[ph]+x*.16+.05*w_,-.59,1.03));bar(p,S_,c)
            p.look(L((P0[ph]-.6,-2.,1.35)).lerp(L((.2,-4,1.5)),S01((i-n*.4)/10)),.6);p.face(0,0,0,3+3*w_,-2)
        return fn
    P0={0.:.36,.4:1.04}
    for k,ph,e in(('w1',0.,.45),('w2',.4,.7)):expr(man(k,P0[ph],-.20,0,-4,n,pull(ph)),[(1,.2),(n,e)])
    def pf(p,i,L):k=S01((i-3)/10);lean(p,2);p.hang('R');q=L((-.44,-.32,1.05)).lerp(L((-.17,-.12,1.62)),k);Q=p.handq('L',V((-.2,-.3,1)),V((.8,.5,.35)));p.arm('L',p.gripwr('L',q,Q),Q,V((.7,.2,-1)));p.curl('L',.85*k,idx=.03,thumb=.5);u=S01((i-n*.5)/9);p.look(L((.4,.2,1.7)).lerp(L((-.1,-4,1.5)),u),.8);p.face(0,0,0,2*math.sin(i*.5)*(1-u),4)
    expr(man('prof',-.62,-.32,0,14,n,pf),[(1,.2),(n,.8)]);face(.3,-3.4,.9,(.2,0,1.5),26);go(34,n,(0,(.16,-3.7,1.55),(.20,0,1.42)),(1,(.24,-4.6,1.72),(.24,0,1.42)))
# ================= the broken rock =================
def section(n,top=((-2.6,.02),(2.6,.02)),z0=-3.2,cs=(.60,.48),seed=2,**k):
    top=[tuple(q) for q in top];b=C.Blocks(top[0][0],top[-1][0],z0,top,cs,seed,**k);C.groundstrip(top[0][0],top[-1][0],top,.02,3.2);r=random.Random(seed);C.grass([(r.uniform(-2.5,2.5),r.uniform(.1,.25) if i%2 else r.uniform(1.4,3.),b.top(0)) for i in range(26)],seed);return b
def s03(n):
    valley(n,VPR,0,6.,light=dict(az=214,elev=42));b=section(n,cs=(.78,.40));b.spread(0,(0,-1.),1.6,[(1,.015),(int(n*.18),.02),(int(n*.62),.13),(n+1,.15)])
    def lk(x,z,ph):
        def fn(p,i,L):
            k=S01((i-2-ph)/9);lean(p,20*k,.05*k);p.look(L((x,-1.3,z)).lerp(L((0,-3.5,1.1)),S01((i-n*.62-ph)/8)*.75),.72)
            for S_,a in H.SD:q=p.g('shin'+S_)[1]+V((a*.01,-.09,.10));palm(p,S_,V((a*.26,-.02,.86)).lerp(q,k*.9),(-a*.1,-.5,-1),False,.2)
            p.face(0,0,-6*(1-S01((i-n*.62)/8)),0,6*k)
        return fn
    expr(man('prof',-.48,.42,.0,10,n,lk(-.1,-.8,0)),[(1,.2),(n,.7)],'worry');expr(man('w1',.45,.46,0,-12,n,lk(.2,-.9,3)),[(1,.2),(n,.9)],'worry')
    D.dust((0,-.05,-.4),int(n*.2),int(n*.7),24,.07,3,'#cdb088',.10,(0,-.1),.9);face(0,-2.8,.6,(0,.4,1.4),16);go(35,n,(0,(.35,-4.1,.55),(0,0,.16)),(1,(-.05,-3.7,.35),(0,0,.0)))
def s04(n):
    valley(n,VPR,0,6.,light=dict(az=220,elev=38));w=C.cliff(-1.4,2.8,-.3,3.9,.65,.022,8,edge=-.85);C.ledge(-3.2,3.4,-4.,2.6,drop=lambda X,Y:np.maximum(-X-1.9,(Y-1.0)*1.0+(X>-.9)*-9));f=at('s04',8.44)
    # a wedge of rock between two cracks
    nx,nz=70,80;U,W=np.meshgrid(np.linspace(-1,1,nx),np.linspace(0,1,nz));wd=.62-.30*W;X=U*wd+.05*C.fb(U*2,W*3,o=4,s=3);Z=W*1.9+.06*C.fb(U*2+5,W*2,o=4,s=4)*(W>0);b1,b2,r,du,dw=C._vor(X,Z,(.42,.36),4);g=1-C.S(b2-b1,0,.1);Y=-.42*(1-np.abs(U)**6)*(1-.35*W)*np.minimum(1,(1-W)*9)-(r-.5)*.10+g*.05+.03*C.fb(X*4,Z*4,o=4,s=9);o=C.fastmesh('wedge',np.stack([X,Y,Z],-1).reshape(-1,3),C.gridf(nx,nz),C.rockm(),True,dict(ck=(g*.6).ravel(),tn=r.ravel()));bq=np.stack([X*1.07,np.minimum(Y,0)*.10-.02,(Z-.9)*1.035+.92],-1).reshape(-1,3);bk=C.fastmesh('gapb',bq,C.gridf(nx,nz),PL('voidm','#1a120b',1.),True);bk.location=(.72,.50,.42)
    p0=V((.72,.55,.42));dr=V((-.03,-.16,-.40))
    for i in range(1,n+2):k=S01((i-f)/5)*1.03-.03*S01((i-f-5)/4);key(o,i,loc=p0+dr*k,rot=(-.05*k,.035*k,0))
    D.dust((.7,-.05,.06),f+2,f+12,26,.09,5,'#cdb088',.13,(-.05,-.10),1.2);D.chips((.6,-.1,.75),(f+2,f+5),9,3,.05,1.4,C.rockm())
    def wk(p,i,L):
        k=S01((i-f+1)/6);u=S01((i-f-9)/9);p.loc=p.J['hips']+V((0,.04*k,-.05*k));p.set('spine',Rx(4-10*k));p.leg('L',V((.11,-.02-.10*k,p.J['footL'].z)),Rz(10));p.leg('R',V((-.13,.02+.16*k,p.J['footR'].z)),Rz(-16));p.look(L((.75,.1,1.0)).lerp(L((-.2,-3,1.4)),u*.8),.85);p.face(-.3*k*(1-u),0,0,9*k*(1-u*.6),9*k)
        palm(p,'L',V((.24,-.30,1.0)).lerp(V((.32,-.34,1.32)),k),(.3,-.3,1),False,.15);p.hang('R')
    X0=lambda i:.08-.22*S01((i-f)/8);A=man('w5',.08,-.42,0,24,n,wk);[key(A.root,i,loc=(X0(i),-.42,0)) for i in range(1,n+1)]
    def pf(p,i,L):
        k=S01((i-f+3)/5);lean(p,4*k);sh=V((X0(i)-.20,-.40,1.27));fist(p,'L',L(V((-.38,-.45,1.12)).lerp(sh,k)),.75,(0,.2,1),(.9,-.2,0),(.6,.3,-1));p.hang('R',14);p.look(L((.7,.1,1.2)).lerp(L((-.1,-3,1.4)),S01((i-f-12)/8)*.8),.8);p.face(-.1*k,0,0,6*k,8*k)
    expr(man('prof',-.62,-.38,0,14,n,pf),[(1,.2),(f,.5),(f+5,1.)],'worry');expr(A,[(1,.1),(f,.2),(f+4,1.2)],'worry');face(-.2,-2.6,1.0,(-.2,0,1.5),12);go(34,n,(0,(.20,-3.45,1.35),(.06,0,1.22)),(1,(.10,-3.55,1.40),(.10,0,1.20)))
# ================= the question: the bridge =================
def s05(n):
    R,b=valley(n,(-318,-322),37,58.,'done',light=dict(az=222,elev=40));t=C.train(R,10);key(t,1,loc=(-60,0,DECK));key(t,n+1,loc=(5,0,DECK));D.linear(t);C.ledge(-6,6,-6.,2.2,.07,drop=lambda X,Y:(Y-.9));r=random.Random(2);C.grass([(r.uniform(-2.5,2.5),r.uniform(-1,.8),0) for i in range(40)])
    def pf(p,i,L):k=S01((i-2)/9);p.set('chest',Rz(8*k));q=V((-.24,-.05,.95)).lerp(V((-.52,.02,1.42)),0);p.hang('R');p.hang('L');p.look(L((3.,8,3)).lerp(L((.2,-3.,1.6)),S01((i-3)/9)),.95);p.face(0,0,0,0,6)
    face(-.3,-1.9,1.5,(-.5,0,1.5),7);P=man('prof',-.60,.05,0,28,n,pf);expr(P,[(1,.4),(n,1.)]);go(23,n,(0,(-.38,-1.45,1.72),(-.06,1.0,1.60)),(1,(.0,-2.9,2.30),(.04,1.,2.02)))
def window(x0,z,w=1.5,h_=.86,L=6.,mat='#f1ece0'):
    """the outside of a coach close up, facing -y at y=0, with windows; floor of the coach at z"""
    S_=Soup();M_=C.tmats();S_.box(x0,.05,z-.05,L,.10,1.0,m=0);S_.box(x0,.03,z+.55,L,.10,.10,m=1);S_.box(x0,.05,z+.95+h_,L,.10,.75,m=0);k=int(L/2)
    for i in range(-2,3):S_.box(x0+i*(w+.45)+(w+.45)/2,.05,z+.95,.45,.10,h_,m=0)
    for i in range(-2,3):
        for a in(-1,1):S_.box(x0+i*(w+.45)+a*(w/2-.02),-.01,z+.93,.05,.05,h_+.04,m=3)
        S_.box(x0+i*(w+.45),-.01,z+.91,w,.05,.05,m=3);S_.box(x0+i*(w+.45),-.01,z+.95+h_-.02,w,.05,.05,m=3)
    S_.box(x0,1.6,z-.1,L,3.1,.1,m=4);S_.box(x0,2.9,z,L,.08,2.6,m=0);S_.box(x0,1.6,z+2.45,L,3.0,.08,m=0);[S_.box(x0+a*(w+.45)*.5,1.0,z,.12,1.0,1.25,m=1) for a in(-1,1,3,-3)];S_.box(x0,.05,z-.45,L,.12,.4,m=3);return S_.obj('coachn',M_,parent=None)
def s06(n):
    c=(140.,-1.55,DECK+.0);R,b=valley(n,None or (c[0],c[1]),0,0,'done',light=dict(az=205,elev=42),z=c[2]);window(0,1.05);f=int(n*.42);M.area((0,-.4,2.75),(0,.8,2.),(1.4,.5),14)
    def g(p,i,L):lean(p,26,.0,.0);k=S01((i-2)/9);[palm(p,S_,L((x*.24,.09,2.03)),(-x*.1,-.9,-.35),False,.25) for S_,x in H.SD];p.look(L((.25,-1.4,1.0+.6*(1-k))),.9);p.face(-.35,0,-14*k,5,10)
    G=man('girl',.0,.48,1.05,0,n,g);G.root.scale=(1.0,)*3;expr(G,[(1,.6),(n,1.1)]);N_=man('nani',.62,.75,1.05,-10,n,lambda p,i,L:(p.look(L((.2,-1.,1.4)),.7),p.face(0,0,-8,0,4)));expr(N_,[(1,.7)])
    e=lambda k:k;go(28,n,(0,(-.10,-1.32,2.22),(.14,.2,2.14)),(f/n,(-.05,-1.22,2.24),(.16,.2,2.10)),(.62,(6,-26,2.),(30,0,-26)),(1,(34,-98,-52),(88,0,-108)),e=B.ease)
def s07(n):
    valley(n,VPR,0,6.,light=dict(az=218,elev=36));C.cliff(-.4,2.8,-.3,3.9,.8,.022,11,edge=.05);C.ledge(-3.2,3.4,-4.,2.6,drop=lambda X,Y:np.maximum(-X-2.2,(Y-1.4)+(X>-.1)*-9));nb=C.notebook();pn=K().add(B.tube((0,0,0),(0,0,.15),.0045,n=8),PL('pen',ORG,.5)).build('pen');f=at('s07',15.76)
    def fn(p,i,m,t):
        k=S01((i-f+8)/9);g=V((.03,-.34,1.14));R_=(.62,0,.05);put(P,nb,i,g,R_);palm(p,'L',g+V((.10,.015,-.055)),(-.9,-.35,.1),True,.35);q=g+V((-.07+.03*math.sin(i*.55)*(1-k),-.02+.014*math.sin(i*.9)*(1-k),.075+.02*k));fist(p,'R',q+V((-.01,.02,.03)),.7,(.1,-.2,1),(.5,-.7,-.5));put(P,pn,i,q+V((.03,-.03,-.055)),(.5,-.35,0));p.set('neck',Rx(15*(1-k)));p.set('head',Rx(14*(1-k)-1),Rz(-5*k));p.face(0,0,-14*(1-k),0,5*k)
    P=C.person('prof');give(P,nb);give(P,pn);P.root.location=(-.12,0,0);act(P,1,n,fn,.3);expr(P,[(1,.1),(f-4,.15),(f+8,1.05),(n,1.1)]);face(-.7,-1.6,1.1,(-.1,0,1.5),9);go(42,n,(0,(-.42,-1.95,1.46),(-.05,0,1.40)),(1,(-.18,-1.70,1.42),(-.06,0,1.44)))
def s08(n):
    R,b=valley(n,VP1,24,70.,'done',light=dict(az=222,elev=40));t=C.train(R,9);key(t,1,loc=(40,0,DECK));key(t,n+1,loc=(100,0,DECK));D.linear(t);C.ledge(-6,6,-6.,2.2,.07,drop=lambda X,Y:(Y-1.0));f=at('s08',18.0)
    def pf(p,i,L):k=S01((i-2)/10);q=L((-.05,-.30,1.05)).lerp(L((.06,.10,1.72)),k);p.set('chest',Rz(18*k));Q=p.handq('L',V((-.2,.2,1)),V((.75,.45,.62)));p.arm('L',p.gripwr('L',q,Q),Q,V((.6,-.2,-1)));p.curl('L',.12,thumb=.1);p.hang('R');p.look(L((.2,-3,1.6)).lerp(L((2.4,4.,3.2)),k*.72),.9);p.face(0,8*k,0,0,5)
    expr(man('prof',-.52,-.02,0,16,n,pf),[(1,.9),(n,1.)]);face(-.3,-2.3,1.3,(-.5,0,1.5),9);go(23,n,(0,(-.42,-1.95,1.70),(-.22,0,1.62)),(1,(-.02,-2.95,2.20),(.0,0,1.98)))
def s09(n):
    R,b=valley(n,(0,0),0,0,'done',light=dict(az=212,elev=40),z=0.);t=C.train(R,9);key(t,1,loc=(-30,0,DECK));key(t,n+1,loc=(110,0,DECK));D.linear(t);e=C.eiffel(.93);k=at('s09',21.6)
    for i in range(1,n+2):u=S01((i-4)/(k-4));key(e,i,loc=(-8,-85,2),sc=(1,1,max(.02,u)))
    m=PL('dl',ORG,.6,emit=.4);o=B.mesh('dl',*B.box(0,-88,DECK-.4,1,1.2,1.2),m);[key(o,i,sc=(s_,1,1)) for i,s_ in((1,.01),(k-2,.01),(k+9,170),(n,170))]
    go(24,n,(0,(-110,-430,70),(-6,-40,120)),(1,(-50,-520,345),(-4,0,232)))
# ================= the stop, and the start again =================
def s10(n):
    valley(n,VPR,0,6.,light=dict(az=214,elev=30));C.cliff(-1.6,3.2,-.3,4.4,.9,.026,8,edge=-1.0);C.ledge(-5,5,-5.,3.,drop=lambda X,Y:np.maximum(-X-3.4,(Y-1.6)*1.0+(X>-1.)*-9));f=int(n*.42)
    d=C.Digger((1.25,-.25,0),197,s=.52);d.run([(1,8,46,-62,-50),(f,4,30,-72,-86),(f+3,4,31,-72,-86),(f+6,4,30,-72,-86)]);D.dust((-.95,-.7,.1),1,f,9,.16,3,'#d2b68c',.14,(-.05,-.05),.8)
    R,st=C.rockdrill(.9);y=C.surf()(-.55,1.15);R.location=(-.55,y-.95,1.15);S_=Soup();S_.tube((-.55,y-.75,1.10),(-.80,y-1.25,0),.028);S_.tube((-.55,y-.75,1.10),(-.25,y-1.25,0),.028);S_.obj('legs',PL('exs','#8d979e',.35,.6));key(st,1,rot=(0,0,0));st.rotation_euler=(0,5.,0);st.keyframe_insert('rotation_euler',frame=int(n*.3))
    h=C.hat_obj();h.location=(-.41,y-1.0,1.03)
    for i in range(1,n+2):a=.42*math.cos(i*.42)*math.exp(-i/16);key(h,i,rot=(-1.15,a,.35))
    go(33,n,(0,(-.35,-4.35,1.45),(.05,0,1.20)),(1,(-.45,-3.75,1.40),(-.05,0,1.15)))
def s11(n):
    M.day(az=150,elev=34,fill=.85);M.room(4.4,3.6,3.2,PL('cabw','#9fb2b0',.85),winx=-1.15,wz=1.15,ww=1.0,wh=1.1);M.area((.7,-2.0,2.4),(0,.3,1.4),(1.6,1.4),75);C.fastmesh('hills',np.stack([(q:=np.meshgrid(np.linspace(-40,20,80),np.linspace(14,60,40)))[0],q[1],-8+22*C.S(q[1],14,50)*(.7+.5*C.fb(q[0]*.05,q[1]*.05,o=4,s=3))],-1).reshape(-1,3),C.gridf(80,40),PL('hillw','#5c7a62',.95),True);t=M.table(1.45,.95,.80);t.location=(0,-.10,0);q_=1/760.;g,b=C.gorgemodel(q_);g.location=(0,-.10,.885);f=at('s11',24.68)
    U=lambda i:S01((i-f+6)/12);bp=lambda i:V((.0,-.10-.02*U(i),0.885+.13*U(i)))
    for i in range(1,n+2):key(b,i,loc=bp(i),rot=(.16*U(i),.0,0))
    zb=(DECK-6)*q_
    def e1(p,i,L):
        lean(p,8-4*U(i),.0,.03);q=bp(i+1)
        for S_,x in H.SD:Q=p.handq(S_,V((-x*.2,-.5,.8)),V((-x*.6,-.8,.1)));p.arm(S_,p.gripwr(S_,L(q+V((x*.40,.03-.05*U(i),zb-.012))),Q),Q,V((x*.8,.3,-.8)));p.curl(S_,.7,thumb=.6)
        p.look(L((0,-1.0,1.12)).lerp(L((0,-1.6,1.45)),U(i)*.6),.70);p.face(0,0,-8,0,6)
    def o(tx,ty,tz,late):
        def fn(p,i,L):k=S01((i-f-late)/7);lean(p,6+5*k,.0,.02);p.look(L((tx,ty,tz)).lerp(L((.02,-.75,1.10)),k),.70);p.face(0,0,-6*k,2*abs(math.sin(i*.5))*(1-k),6*k);palm(p,'L',V((.24,-.30,.90)),(-.2,-1,-.1),False,.2)
        return fn
    k0=dict(helmet=None);expr(man('e1',0,.56,0,0,n,e1,**k0),[(1,.4),(f+6,.8)],'worry');expr(man('e3',-.60,.72,0,18,n,o(0,.3,1.45,2),**k0),[(1,.3),(n,.8)],'worry');expr(man('ew',.60,.72,0,-18,n,o(0,.3,1.45,5),**k0),[(1,.3),(n,.8)],'worry');go(38,n,(0,(.14,-2.75,1.98),(0,.2,1.26)),(1,(.0,-2.50,1.92),(0,.2,1.28)))
def s12(n):
    valley(n,VPR,0,6.,light=dict(az=214,elev=36));C.cliff(-1.7,2.8,-.3,3.9,.62,.022,14,edge=-1.15);C.ledge(-3.2,3.4,-4.,2.6,drop=lambda X,Y:np.maximum(-X-2.0,(Y-1.2)*1.0+(X>-1.2)*-9));f=at('s12',26.05);y=C.surf();X0,Z0=.36,1.20;hp=V((X0,y(X0,Z0)-.02,Z0));d=V((.90,.44,0)).normalized();rz=-math.atan2(d.x,d.y);R,st=C.rockdrill(.62);on=lambda i:float(i>=f)
    gd=lambda i:hp-d*(.98-.16*S01((i-f)/n))+V((0,0,.005*math.sin(i*2.2)*on(i)))+d*(.004*math.sin(i*2.7)*on(i))
    for i in range(1,n+2):key(R,i,loc=gd(i),rot=(0,0,rz))
    key(st,1,rot=(0,0,0));key(st,f,rot=(0,0,0));key(st,n+1,rot=(0,TAU*2.3*(n-f)/6,0));D.linear(st)
    for a,b in((-.45,2.0),(.55,2.05),(1.35,1.95)):C.plate(a,y(a,b)-.02,b,.12)
    w0=hp-d*1.36;az=math.degrees(math.atan2(d.x,-d.y))
    def wk(p,i,L):
        k=S01((i-f+4)/6);u=S01((i-f-13)/7);lean(p,8*k,.03);p.leg('L',V((.12,-.20,p.J['footL'].z)),Rz(10));p.leg('R',V((-.13,.18,p.J['footR'].z)),Rz(-18));g=L(gd(i+1))
        for S_,x in H.SD:bar(p,S_,g+V((x*.115,0,0)),.92)
        sh=.004*math.sin(i*2.4)*on(i);p.loc+=V((sh,sh,0));p.look(L(hp+V((-.1,-.5,.2))).lerp(L((.1,-2.8,1.45)),u),.95,80);p.face(0,0,0,3*u,3)
    W=man('w1',w0.x,w0.y,0,az,n,wk);expr(W,[(1,.1),(f+12,.3),(n,1.2)])
    def pt(p,i,L):u=S01((i-f-4)/7);p.hang('L');p.look(L(hp+V((0,-.4,.2))).lerp(L((.0,-3,1.5)),u),.85);q=V((-.28,-.22,1.02)).lerp(V((-.24,-.30,1.28)),u);fist(p,'R',q,.92,(.6,0,.8),(.2,-.6,.8));p.curl('R',.92,thumb=-.1);p.face(0,0,0,4*u,6*u)
    expr(man('w2',.92,-.22,0,-16,n,pt),[(1,.3),(f+4,.5),(n,1.2)]);D.dust((hp.x,hp.y-.06,hp.z),f,n,20,.05,3,'#d8c09a',.13,(-.05,-.10),1.);face(.1,-2.6,1.0,(0,0,1.5),16);go(34,n,(0,(.30,-3.95,1.45),(.21,0,1.24)),(1,(.24,-3.70,1.43),(.21,0,1.26)))
def s13(n):
    valley(n,VPR,0,6.,light=dict(az=222,elev=36));w=C.cliff(-1.7,3.6,-.3,4.6,.95,.024,9,edge=-1.1,cracks=[([(.45,2.6),(.62,1.9),(.42,1.2),(.66,.4)],.10)]);C.ledge(-5,5,-5.,3.,drop=lambda X,Y:np.maximum(-X-3.,(Y-1.6)*1.0+(X>-1.1)*-9));f=at('s13',28.2);C.skey(w,'close',[(1,1.),(f,1.),(f+6,0.)])
    d=C.Digger((2.75,-1.0,0),160,s=.58);d.run([(1,0,62,-22,-20),(f-5,-2,50,-38,-28),(f+7,-4,36,-66,-95),(n,-3,40,-60,-110)]);r=random.Random(3);st=B.stones(6,3,C.rockm('rb',C.OCH3),.5)
    for k in range(26):
        o=B.link(bpy.data.objects.new('rb',r.choice(st).data));p0=V((r.uniform(.2,.9),.55,r.uniform(.7,2.0)));p1=V((p0.x+r.uniform(-.8,.35),r.uniform(-1.3,.2),.08));t0=f-2+r.randint(0,10);s_=r.uniform(.14,.42);ff=int(24*math.sqrt(2*p0.z/9.8))+1
        key(o,1,loc=p0,sc=.001);key(o,t0-1,sc=.001);key(o,t0,sc=s_)
        for q in range(0,22):
            u=q/ff;z=max(s_*.22,p0.z*(1-min(1,u)**2)) if q<=ff else s_*.22+.10*abs(math.sin((q-ff)*.5))*math.exp(-(q-ff)/5);v=min(1,q/20);v=1-(1-v)**2;key(o,t0+q,loc=(p0.x+(p1.x-p0.x)*v,p0.y+(p1.y-p0.y)*v,z),rot=(q*.28*(1-v*.5),q*.2,0))
    D.dust((.55,.35,.7),f,f+14,34,.12,5,'#cdb088',.11,(-.03,-.10),1.2);face(-.6,-3.2,1.0,(-.8,-.7,1.5),16)
    def wt(ph,h0):
        def fn(p,i,L):k=S01((i-f-ph)/5);p.loc=p.J['hips']+V((0,.05*k,-.03*k));p.set('spine',Rx(-5*k));p.look(L((.6,.7,1.4)).lerp(L((.3,-3,1.6)),S01((i-f-12-ph)/9)*.8),.9);p.face(-.2*k,0,0,8*k,9*k);p.hang('R');palm(p,'L',V((.26,-.16,.95)).lerp(V((.30,-.30,1.22)),k),(.2,-.3,1),False,.15)
        return fn
    expr(man('prof',-.72,-.95,0,24,n,wt(1,0)),[(1,.2),(f+3,.9)],'worry');expr(man('w3',-1.10,-.35,0,30,n,wt(4,0)),[(1,.1),(f+5,.9)],'worry');go(31,n,(0,(-.30,-4.5,1.55),(-.05,0,1.30)),(1,(-.20,-4.15,1.50),(-.06,0,1.24)))
def s14(n):
    valley(n,VPR,0,6.,light=dict(az=222,elev=36));C.cliff(-.5,2.8,-.3,3.9,.62,.020,17,cs=(.34,.27),edge=-.02,amp=1.5,cracks=[([(.35,3.4),(.62,2.3),(.42,1.6),(.75,.9),(.62,-.2)],.07),([(.62,2.3),(1.3,2.0)],.05),([(.42,1.6),(-.1,1.25)],.05)]);C.ledge(-3.2,3.4,-4.,2.6,drop=lambda X,Y:np.maximum(-X-2.,(Y-1.2)*1.0+(X>-.1)*-9));f=at('s14',31.04);bd=C.sketchboard('layers',.46,.58);P=C.person('prof');give(P,bd);P.root.location=(-.20,-.05,0);P.root.rotation_euler.z=math.radians(8)
    def fn(p,i,m,t):
        k=S01((i-2)/9);u=S01((i-f+4)/7);g=V((-.02,-.36,1.02)).lerp(V((.10,-.40,1.10)),k)
        put(P,bd,i,g,(-.16,0,math.radians(-8)))
        for S_,x in H.SD:Q=p.handq(S_,V((-x*.3,-.2,1)),V((-x*.9,-.3,.1)));p.arm(S_,p.gripwr(S_,g+V((x*.245,-.0,-.10)),Q),Q,V((x*.8,.3,-.8)));p.curl(S_,.6,thumb=.5)
        lk=V((.02,-1,1.15)).lerp(V((1.4,-.25,1.75)),S01((i-3)/8)*(1-u)) if u<1 else V((0,-3,1.6));p.look(lk.lerp(V((.05,-3,1.55)),u),.82);p.face(-.35*u,0,0,7*u*(1-S01((i-f-9)/6))+1,13*u)
    act(P,1,n,fn,.25);expr(P,[(1,.2),(f-3,.4),(f+3,1.1)],'worry');go(37,n,(0,(.05,-2.45,1.45),(.06,0,1.36)),(1,(.0,-2.1,1.46),(.03,0,1.40)))
def s15(n):
    valley(n,VPR,0,6.,light=dict(az=222,elev=38));C.cliff(-.9,2.8,-.3,3.9,.75,.022,19,edge=-.45);r=random.Random(5);C.ledge(-3.2,3.4,-4.,2.6,drop=lambda X,Y:np.maximum(-X-2.2,(Y-1.2)*1.0+(X>-.5)*-9));st=B.stones(6,3,C.rockm('rb',C.OCH3),.5);B.scatter(st,[(.12+r.uniform(-.75,.75),-.72+r.gauss(0,.13),-.02+r.uniform(0,.06)) for i in range(80)],'pile',.10,.34,2)
    P=C.person('w5');P.root.location=(-.55,-.05,0);P.root.rotation_euler.z=math.radians(14);H.dig(P,1,n+1,(0,-.78,.14),30);expr(P,[(1,.2),(n,.4)]);W=C.person('w4');W.root.location=(.80,.0,0);W.root.rotation_euler.z=math.radians(-12);H.dig(W,1,n+1,(0,-.78,.12),26);expr(man('prof',.13,.46,0,2,n,lambda p,i,L:(p.look(L((-.1,-1.3,.6)).lerp(L((0,-4,1.5)),S01((i-n*.35)/9)),.8),p.face(0,0,0,0,4))),[(1,.3),(n,.9)]);D.chips((-.2,-.70,.12),[k for k in range(9,n,15)],6,3,.05,1.6,C.rockm());D.dust((.1,-.7,.05),6,n,16,.07,4,'#cdb088',.11,(0,-.05),.9);face(.1,-3.,.7,(.1,0,1.3),22);go(34,n,(0,(-.05,-3.9,1.25),(.14,0,1.12)),(1,(.10,-3.5,1.15),(.14,0,1.08)))
def s16(n):
    valley(n,VPR,0,6.,light=dict(az=232,elev=36));cr=[(.02,2.5),(.20,1.85),(.10,1.45),(.34,1.12),(.30,.4)];C.cliff(-.5,1.6,.3,2.8,.22,.010,23,cs=(.42,.33),edge=-.30,cracks=[(cr,.026)]);y=C.surf();xc=lambda z:float(np.interp(z,[q[1] for q in reversed(cr)],[q[0] for q in reversed(cr)]))
    def fn(p,i,L):
        k=S01((i-1)/(n-3));z=1.62-.36*k;g=V((xc(z)-.02,y(xc(z)-.09,z)-.045,z));lean(p,4);x=L(g);Q=p.handq('L',V((-.3,-.9,.3)),V((.45,.55,.55)));p.arm('L',p.gripwr('L',x-Q@V((0,0,0))+V((-.05,-.07,-.06)),Q),Q,V((.6,-.1,-1)));p.curl('L',.80,idx=.06,thumb=.5);p.hang('R');p.look(L(g+V((0,-.35,.05))),.72);p.face(-.05,8,-6,1,3)
    expr(man('prof',-.33,-.22,0,34,n,fn,amt=.2),[(1,.3),(n,.6)]);face(-.5,-1.8,1.1,(-.3,0,1.5),7);go(46,n,(0,(.02,-2.2,1.60),(-.10,0,1.50)),(1,(-.04,-1.98,1.50),(-.12,0,1.44)))
def s17(n):
    valley(n,VPR,0,6.,light=dict(az=222,elev=36));C.ledge(-3.2,3.4,-4.,2.6,drop=lambda X,Y:np.maximum(-X-2.4,Y-1.1));bd,ln=C.sketchboard('plan',.66,.80);bd.location=(.30,.02,1.32);bd.rotation_euler=(-.12,0,math.radians(-12));k=K();[k.add(B.tube((.30+a*1.5,.14+b*.2,1.60),(.30+a*2.4,.30+abs(b)*3,0),.02,n=8),M.wood('es','#8a6540')) for a,b in((-.18,-.03),(.18,-.03),(0,.14))];k.build('easel');bpy.context.view_layer.update();Lh=[.10,.11]*5
    m=len(ln);fr=lambda i:(i-1)/(n*.86)*m;tip=[]
    for j,u in enumerate(ln):
        for i in range(1,n+2):key(u,i,sc=(max(.001,min(1,fr(i)-j)),1,1))
    M_=bd.matrix_world.copy();pts=[M_@u.location for u in ln];d=[(ln[j].rotation_euler.to_matrix()@V((Lh[j%2],0,0))) for j in range(m)];pen=K().add(B.tube((0,0,0),(-.03,-.10,.08),.007,n=8),PL('pen',ORG,.5)).build('pen')
    def w(i):q=max(0,min(m-1e-3,fr(i)));j=int(q);return M_@(ln[j].location+d[j]*(q-j)+V((0,-.012,0)))
    for i in range(1,n+2):key(pen,i,loc=w(i))
    def fn(p,i,L):g=w(i+1);lean(p,5);q=L(g+V((-.045,-.10,.055)));fist(p,'L',q,.72,(-.2,-.2,1),(.6,.7,-.1),(.6,-.1,-1));p.hang('R');p.look(L(g+V((0,-.35,.1))),.72);p.face(0,8,-4,0,3)
    expr(man('prof',-.40,-.28,0,40,n,fn,amt=.2),[(1,.3),(n,.7)])
    def nd(p,i,L):p.look(L((.35,-.2,1.3)),.8);p.add('head',Rx(9*max(0,math.sin(i*.5))));p.face(0,0,-6,0,3)
    expr(man('e2',.86,.28,0,-26,n,nd),[(1,.4),(n,.9)]);face(-.2,-2.4,1.0,(0,0,1.5),12);go(36,n,(0,(.10,-3.0,1.48),(.10,0,1.32)),(1,(.06,-2.75,1.46),(.08,0,1.31)))
# ================= step one: benches =================
def s18(n):
    valley(n,(-300,-70),64,3.,light=dict(az=222,elev=40),bench=0.);C.ledge(-6,6,-5.,3.4,.06,drop=lambda X,Y:(Y-1.9+.25*X));f=at('s18',38.56);d=C.Digger((1.85,1.0,0),166,s=.50);d.run([(1,6,44,-30,-30),(int(n*.35),2,22,-66,-70),(int(n*.55),0,34,-60,-120),(int(n*.78),-14,42,-40,-60),(n,-14,38,-40,-20)]);D.dust((-1.2,.9,.05),int(n*.25),int(n*.6),14,.25,3,'#d2b68c',.18,(0,-.05),.8);D.chips((-1.1,.9,.2),(int(n*.33),int(n*.42)),9,3,.08,2.,C.rockm())
    def sg(p,i,L):
        a=S01((i-2)/7);w=math.sin(i*.38);p.hang('R');q=V((.34+.10*w,-.18,1.32+.24*w))*1.;q=V((.30,-.1,.95)).lerp(q,a);palm(p,'L',q,(-.25,-.15,1),False,.1);p.look(L((.8,1.2,1.6)).lerp(L((-.1,-3,1.5)),.35+.65*S01((i-n*.35)/10)),.75);p.face(0,0,0,5+4*math.sin(i*.45),5)
    P=man('w2',-.50,-.75,0,8,n,sg);expr(P,[(1,.3),(n,.8)]);S_=Soup();S_.tube((-.42,-.38,1.02),(-1.0,.9,.05),.012);S_.tube((-1.0,.9,.5),(-1.0,.9,-.3),.03);S_.obj('rope',PL('lrope',ORG,.7));face(-.5,-2.9,1.0,(-.4,0,1.5),14);go(31,n,(0,(-.10,-4.0,1.70),(.06,0,1.36)),(1,(-.02,-3.6,1.85),(.08,0,1.24)))
def s19(n):
    R,b=valley(n,(-10,-150),0,0.,light=dict(az=208,elev=38),z=250.,bench=0.);o=bpy.data.objects['gorge0'];a,bb,c,d,st=-372,-96,-92,92,1.6;nx,ny=int((bb-a)/st)+1,int((d-c)/st)+1;X,Y=np.meshgrid(np.linspace(a,bb,nx),np.linspace(c,d,ny));Z0,_=zg(X,Y,0.);_,w=zg(X,Y,1.);o.data.attributes['cut'].data.foreach_set('value',(w*.98).astype(np.float32).ravel());o.shape_key_add(name='Basis');base=np.stack([X,Y,Z0],-1);pv=Z0;lv=[300,274,248,222,196,170,144]
    for j,kz in enumerate(lv):
        Z,_=zg(X,Y,1.,kz-3);q=base.copy();q[...,2]=Z0+(Z-pv);k=o.shape_key_add(name='b%d'%j);k.data.foreach_set('co',q.astype(np.float32).ravel());f0=1+int(j*(n-12)/len(lv));k.value=0;k.keyframe_insert('value',frame=f0);k.value=1.08;k.keyframe_insert('value',frame=f0+5);k.value=1.;k.keyframe_insert('value',frame=f0+8);pv=Z
        x=-34-kz/1.075-9;D.dust(tuple(R.matrix_world@V((x,-6,kz))),f0+1,f0+6,7,5.,10+j,'#d2b68c',.16,(0,-1),.5)
    D_=[C.Digger((-34-(kz)/1.075-12,yy,float(zg(-34-kz/1.075-12,yy,1.)[0])),20,R,1.7) for kz,yy in((286,-24),(247,-40),(208,-18))]
    for j,q in enumerate(D_):q.run([(1,10,48,-40,-40),(int(n*.5),10,30,-60,-80),(n,-20,45,-45,-60)]);q.R.scale=(.001,)*3;f0=1+int(j*(n-10)/3);key(q.R,max(1,f0-1),sc=.001);key(q.R,f0+4,sc=1.7)
    go(30,n,(0,(-80,-105,42),(-212,150,-2)),(1,(-92,-85,30),(-214,150,-16)))
# ================= step two: the sewing =================
def s20(n):
    valley(n,VPR,0,6.,light=dict(az=222,elev=36));C.ledge(-3.2,3.4,-4.,2.6,drop=lambda X,Y:np.maximum(-X-2.4,Y-1.3));sg=empty('sew');sg.location=(.03,-.62,.98);sg.rotation_euler=(-.62,0,.04);cv=C.clothtear(.62,.42);cv.parent=sg;C.skey(cv,'shut',[(1,.15),(n,.95)]);k=6;xs=np.linspace(-.17,.17,k);st=[((x,-.032),(x+.022,.032)) for x in xs];th=PL('thread',ORG,.6)
    s=C.Stitch(st,[(-.24,.05,-.07),(-.22,.04,-.05)],lambda x,z:-.014,.0042,.050,.004,False);s.o.data.materials[0]=C.strandm('threadm',('#c85a0c','#f07a14','#ffa24a'));s.o.parent=sg;s.n.parent=sg;s.n.scale=(1.0,)*3;s.run([(1,s.beg[1]+.02),(n*.42,s.beg[3]+.06),(n,s.beg[5]+.03),(n+1,s.beg[5]+.03)],n);f_=np.array([1,n*.42,n]);v_=np.array([s.beg[1]+.02,s.beg[3]+.06,s.beg[5]+.03]);bpy.context.view_layer.update();MW=sg.matrix_world.copy()
    def wk(p,i,L):
        q=float(np.interp(i+1,f_,v_));a=V([float(np.interp(q+.03,s.u,s.p[:,c])) for c in range(3)]);g=MW@V((a.x*.9+.0,-.05-.02*math.sin(i*.6),a.z*.7-.01));lean(p,14,.0,.02);t=L(g+V((-.03,-.02,.0)));Q=p.handq('R',V((.35,-.45,.8)),V((.75,-.35,-.75)));p.arm('R',p.gripwr('R',t,Q),Q,V((-.9,.3,-.4)));p.curl('R',.62,idx=.45,thumb=.45);e=MW@V((.29,-.01,-.05));grip(p,'L',L(e),.6,(-.2,-.5,.8),(-.9,-.4,-.1));p.look(L((.02,-1.05,.98)).lerp(L((0,-3,1.5)),S01((i-n*.66)/8)),.62);p.face(-.05,0,-12*(1-S01((i-n*.66)/8)),0,3)
    expr(man('w4',0,-.02,0,0,n,wk,amt=.2),[(1,.3),(n*.6,.4),(n,1.1)]);face(0,-2.2,1.4,(0,0,1.4),10);go(38,n,(0,(.10,-2.0,1.70),(.02,-.35,1.24)),(1,(.0,-2.05,1.70),(.0,-.3,1.27)))
def barm(name,c,e=0.,metal=.6,fr=0.):
    if name in B._M:return B._M[name]
    s=C.Sh(name);u=s.attr('u');f=s.val('front',fr);s.set(Base_Color=c if not e else (.03,.01,0,1),Metallic=metal,Roughness=.35,Alpha=u.lt(f))
    if e:s.set(Emission_Color=c,Emission_Strength=e);s.m['air']=1
    return s.done()
def s21(n):
    valley(n,VPR,0,6.,light=dict(az=214,elev=42));b=section(n,seed=7,cs=(.66,.52));f1,f2,f3=at('s21',43.92),at('s21',44.08),at('s21',45.05);c0=(.25,-1.2);b.spread(0,c0,1.2,[(1,.10),(f3,.10),(f3+9,.012),(n+1,.012)]);A=V((-.62,-.06,.05));d=V((.46,0,-.888)).normalized();Lr=3.3;pl=K();E=A+d*Lr
    hole=sweep('hole',[tuple(A+d*t) for t in np.linspace(0,Lr,30)],[.062]*30,barm('holem','#120c08',0,0),12);keyval(hole.data.materials[0],'front',[(1,.35),(f1,Lr+.1),(n+1,Lr+.1)]);rod=sweep('rod',[tuple(A+d*t+V((0,-.03,0))) for t in np.linspace(0,Lr,30)],[.034]*30,barm('rodm','#b9c4cb',0,.7),10);keyval(rod.data.materials[0],'front',[(1,.35),(f1,Lr),(f1+1,Lr),(f1+6,0.),(n+1,0.)])
    cb=C.strand('anch',[tuple(A-d*1.2+V((-.10,.05,.0)))]+[tuple(A+d*t+V((0,-.045,0))) for t in np.linspace(-.25,Lr-.1,34)],.046);keyval(cb.data.materials[0],'front',[(1,0),(f2-3,0),(f3-3,Lr+1.3),(n+1,Lr+1.3)]);keyval(cb.data.materials[0],'sl',[(1,0),(f3-3,3.),(f3,3.),(f3+9,2.75),(n+1,2.72)])
    gl=sweep('glow',[tuple(A+d*t+V((0,-.05,0))) for t in np.linspace(0,Lr-.1,34)],[.053]*34,barm('glowm','#ff7a08',1.5),12);keyval(gl.data.materials[0],'front',[(1,0),(f3+2,0),(f3+10,Lr),(n+1,Lr)]);gl.visible_shadow=False
    ang=math.atan2(d.x,-d.z);pt=C.plate(0,0,0,.24);jr,jp=C.stressjack(1.05);e=empty('hd');e.location=A;e.rotation_mode='QUATERNION';e.rotation_quaternion=(-d).to_track_quat('-Y','X')
    for o in(pt,jr):o.parent=e;key(o,1,sc=.001);key(o,f3-5,sc=.001);key(o,f3-2,sc=1.)
    key(jp,1,loc=(0,0,0));key(jp,f3,loc=(0,0,0));key(jp,f3+9,loc=(0,-.16,0))
    dr,sd=C.rockdrill(.2);dr.rotation_mode='QUATERNION';dr.rotation_quaternion=d.to_track_quat('Y','X');dp=lambda i:A-d*(1.02-.16*S01(i/f1))+V((.0,.03+.004*math.sin(i*2.4),0))
    for i in range(1,f1+4):key(dr,i,loc=dp(i),sc=1. if i<=f1 else .001)
    key(sd,1,rot=(0,0,0));key(sd,f1,rot=(0,20,0));D.linear(sd)
    def wk(p,i,L):
        k=S01((i-f1)/4);u=S01((i-f3+5)/5);lean(p,13+6*k,.03+.05*k);g=dp(min(i+1,f1));cg=A-d*(.62+.10*math.sin(i*.9)*(1-u))+V((-.06,.04,0));jg=A-d*.40+V((0,.05,0))
        for S_,x in H.SD:bar(p,S_,(L(g)+V((x*.115,0,0))).lerp(L(cg)+V((x*.05,-.0,.05*x)),k).lerp(L(jg)+V((x*.12,.02,0)),u),.85)
        p.look(L((.1,-1.3,.2)).lerp(L((.1,-3.6,1.2)),S01((i-f3-6)/8)),.7);p.face(0,0,-8*(1-u),0,3)
    expr(man('w1',-1.10+.0,.50,0,10,n,wk) if 0 else man('w1',-1.12,.52,0,2,n,wk),[(1,.1),(f3+4,.3),(n,1.1)])
    def pf(p,i,L):p.look(L((.2,-1.4,-.4)).lerp(L((.0,-3.6,1.3)),S01((i-f3-7)/8)),.75);p.set('spine',Rx(5));p.hang('L');p.hang('R');p.face(0,0,-8*(1-S01((i-f3-7)/8)),0,4)
    expr(man('prof',.30,.62,0,-6,n,pf),[(1,.2),(f3+4,.4),(n,1.)]);D.dust(tuple(A+V((0,0,.02))),1,f1,10,.06,3,'#d8c09a',.16,(0,-.05),.8);go(34,n,(0,(-.25,-3.9,.75),(-.25,0,.35)),(.45,(-.05,-4.0,.10),(-.12,0,-.25)),(1,(-.05,-4.3,.35),(-.12,0,-.10)))
def plateau(n,rz=0.,state='none',z=2.,light={},far=26.,**k):
    """level ground on the right bank with the gorge behind"""
    r=valley(n,(250,-260),rz,z,state,light=dict(dict(az=218,elev=40),**light),**k);C.ledge(-44,44,-30,far,.45,7,drop=lambda X,Y:Y-(far-7),rubble=0,name='plat');C.ledge(-6,6,-9,4,.06,8,rubble=1.5,name='platn').location.z=.03;q=random.Random(4);C.grass([(q.uniform(-6,6),q.uniform(-6,4),.02) for i in range(90)]);return r
def s22(n):
    plateau(n,far=62.);b=C.flats13();b.location=(4.6,38.,0);f=at('s22',48.5);X,Y=-6.0,32.4;m=C.strand('hang',[(X,Y,z) for z in np.linspace(0,40,60)],.24,C.strandm('strandb',('#c85a0c','#f07a14','#ffb15e')),14);g=[]
    keyval(m.data.materials[0],'front',[(1,3.),(4,3.),(f,40.2),(n+1,40.2)]);k=K();k.add(B.box(-6.0,2.4,40.3,.9,.9,.35),PL('exd','#2e3338',.6));k.add(B.box(-2.8,2.6,40.5,7.2,.35,.35),PL('exs','#8d979e',.35,.6));k.add(B.box(.6,4.0,39.9,.5,3.,.9),PL('exs','#8d979e',.35,.6));k.build('beam').location.y=30
    for z in(0.05,40.):
        o=B.mesh('mk',*B.box(-4.2,32.4,z,3.6,.2,.2),PL('mk','#f3efdc',.6));key(o,1,sc=.001 if z>1 else 1);key(o,max(2,f-2),sc=.001 if z>1 else 1);key(o,f+4,sc=1.)
    zz=lambda i:float(np.interp(i,[1,4,f,n],[3,3,40,40]))
    def wk(p,i,L):
        u=S01((i-f-2)/9);t=V((-3.,14.,2+zz(i)*.4));p.look(L(t).lerp(L((.2,-7.5,1.7)),u),.95);q=V((-.28,-.12,.98)).lerp(V((-.62,.10,1.86)),S01((i-3)/12)*(1-.35*u));Q=p.handq('R',V((.2,-.2,1)),V((-.35,.2,1)));p.arm('R',p.gripwr('R',q,Q),Q,V((-.6,.1,-1)));p.curl('R',.10,thumb=.1);p.hang('L');p.face(0,0,0,5,8)
    expr(man('w3',.46,-6.75,.03,-24,n,wk),[(1,.4),(f,.7),(n,1.1)]);H.crowd(5,('w1','w2','e1'),[(-7.6,31.,0,.4),(-4.6,30,0,-.3),(-6.6,29,0,.2),(1.6,30.,0,.3),(3.0,29,0,0)],['stand','talk'],5,1,n);face(.2,-9.2,1.,(.46,-6.75,1.5),16);go(24,n,(0,(.0,-9.2,1.45),(-.25,0.,1.95)),(1,(.0,-9.6,1.40),(-.10,0.,3.45)))
def s23(n):
    valley(n,VPR,0,6.,light=dict(az=214,elev=42));b=section(n,seed=11,cs=(.72,.56));b.spread(0,(0,-1.),1.4,[(1,.13),(n+1,.13)]);f=at('s23',50.88);nx,nz=60,70;X,Z=np.meshgrid(np.linspace(-2.5,2.5,nx),np.linspace(-3.2,-.02,nz));o=C.fastmesh('slurry',np.stack([X,X*0+.07,Z],-1).reshape(-1,3),C.gridf(nx,nz),C.slurrym(),True,dict(u=(np.abs(Z)+np.abs(X-.05)*.55).ravel()));keyval(o.data.materials[0],'front',[(1,-.4),(f-2,-.3),(n*.97,2.9),(n+1,3.)])
    A=V((.10,-.02,.0));hs=M.smooth([(-2.6,1.9,.12),(-1.7,1.2,.10),(-1.0,.75,.35),(-.45,.42,.95),(-.08,.12,.92),(.06,.0,.55),(.10,-.02,.30)],8);sweep('hose',hs,[.055]*len(hs),PL('hosem','#35424c',.6),14);k=K();k.add(B.tube((.055,.002,.56),(.10,-.02,.24),.068,n=18),PL('eye',ORG,.45));k.build('noz');D.pour('sl',(.105,-.02,.25),(.12,-.03,-.35),.045,n,[(1,0),(f-3,0),(f,1)],C.slurrym() if 0 else PL('slp','#c6cbca',.35)) if 0 else None
    p=sweep('pour',[(.105,-.02,.26-.62*t) for t in np.linspace(0,1,14)],[.046-.008*t for t in np.linspace(0,1,14)],barm('pourm','#cdd2d0',0,0),12);keyval(p.data.materials[0],'front',[(1,0),(f-5,0),(f-1,.63),(n+1,.63)])
    def wk(p,i,L):
        lean(p,15,.04)
        for S_,g in(('R',V((-.30,.29,.98))),('L',V((.00,.06,.72)))):x=1 if S_=='L' else -1;fist(p,S_,L(g+V((0,.0,.008*math.sin(i*.8)))),.72,(.35,-.35,.5) if S_=='R' else (-.2,-.2,1),(-x*.4,-.9,-.2))
        p.look(L((.1,-.9,.0)).lerp(L((0,-3.6,1.2)),S01((i-n*.68)/9)*.9),.7);p.face(0,0,-9*(1-S01((i-n*.68)/9)),0,3)
    expr(man('w2',-.28,.62,0,8,n,wk),[(1,.2),(n*.7,.3),(n,1.)])
    def lt(p,i,L):lean(p,18,.05);q=L((.42,.24,.80));fist(p,'R',q,.85,(-.5,-.6,-.6),(-.6,-.6,.3));p.hang('L');p.look(L((.2,-1.1,-.3)),.7);p.face(0,0,-10,0,4)
    W=man('ew',.72,.60,0,-16,n,lt);expr(W,[(1,.3),(n,.6)]);k=K();k.add(B.tube((.42,.24,.80),(.36,.12,.68),.024,.034,n=14),PL('exd','#2e3338',.6));k.add(B.tube((.362,.124,.684),(.358,.116,.676),.031,n=14),PL('torch','#fff3c8',.3,emit=6.));k.build('torch');go(34,n,(0,(.15,-3.9,.55),(.05,0,.25)),(1,(.0,-3.75,.25),(.02,0,-.12)))
# ================= step three: the foot =================
def s24(n):
    valley(n,VPR,0,6.,light=dict(az=220,elev=40));C.ledge(-6,6,-5.,7.,.06,drop=lambda X,Y:np.maximum(-X-4.6,Y-5.6));S_=Soup();r=random.Random(3)
    C.cliff(1.75,6.,-.3,4.6,3.2,.04,31,edge=2.2);S_.box(.3,2.2,0,4.4,3.6,.9);S_.obj('stepb',C.shot());cg=C.cagebars(3.6,2.6,3.2,.40,.026);cg.location=(.3,2.1,.9);c=B.mesh('pourc',*B.box(0,0,0,3.75,2.75,1.),C.conc());c.location=(.3,2.1,.9);f=at('s24',53.64);key(c,1,sc=(1,1,.05));key(c,int(n*.25),sc=(1,1,.08));key(c,n+1,sc=(1,1,1.7))
    hs=M.smooth([(4.2,3.4,5.6),(2.6,2.7,6.3),(1.2,2.2,5.9),(.75,2.0,5.0),(.72,2.0,4.2)],8);sweep('hose2',hs,[.10]*len(hs),PL('hosem','#35424c',.6),14);p=sweep('pour2',[(.72+.03*math.sin(q*3),2.0,4.25-2.9*q) for q in np.linspace(0,1,16)],[.085]*16,barm('pourm','#b9beba',0,0),12);keyval(p.data.materials[0],'front',[(1,1.2),(6,3.),(n+1,3.)])
    def tie(px,ph,sd):
        def fn(p,i,L):
            w=math.sin(i*.55+ph);lean(p,5);g=(px,.79,1.52)
            for S_,x in H.SD:grip(p,S_,L((px+x*(.07+.02*w),.71,1.46+.03*x*w)),.72,(0,-.2,1),(-x*.5,-1,.1))
            p.look(L((px,.75,1.5)).lerp(L((0,-3.4,1.5)),S01((i-n*.42-ph*2)/8)),.8,70);p.face(0,0,0,0,3)
        return fn
    k=K();k.add(B.box(.0,.10,.0,2.6,.9,.03),M.wood('pk','#a57c4c'));k.build('plank');S_=Soup();S_.tube((-1.6,0,0),(1.6,0,0),.026,n=8);[S_.tube((x,0,0),(x+.012,0,0),.031,n=8) for x in np.arange(-1.55,1.6,.09)];rb=S_.obj('rbar',B._M['rebar']);zb=lambda i:1.02+.10*S01((i-3)/12)+.015*math.sin(i*.5)
    for i in range(1,n+2):key(rb,i,loc=(.03*math.sin(i*.3),-.42,zb(i)))
    def carry(x0,ph):
        def fn(p,i,L):
            lean(p,4,.02)
            for S_,x in H.SD:bar(p,S_,L((x0+x*.20,-.42,zb(i+1))),.92)
            p.look(L((0,-1.2,1.1)).lerp(L((x0*.3,-3.6,1.5)),S01((i-n*.35-ph)/8)),.85);p.face(0,0,0,3*abs(math.sin(i*.4+ph)),4)
        return fn
    for k_,x,ph in(('w1',-.62,0),('w4',.66,2)):expr(man(k_,x,-.06,.03,0,n,carry(x,ph)),[(1,.3),(n,1.)])
    def eg(p,i,L):p.hang('L');q=V((-.30,-.12,1.02)).lerp(V((-.40,-.10,1.62+.05*math.sin(i*.4))),S01((i-3)/9));Q=p.handq('R',V((.3,-.2,1)),V((-.1,-.1,1)));p.arm('R',p.gripwr('R',q,Q),Q,V((-.9,.2,-.5)));p.curl('R',.12,thumb=.1);p.look(L((.75,2,3.6)).lerp(L((0,-3.5,1.5)),S01((i-n*.35)/9)),.8);p.face(0,0,0,4*abs(math.sin(i*.5)),4)
    expr(man('ew',.03,.38,.03,0,n,eg),[(1,.4),(n,.9)]);face(0,-3.2,1.2,(0,0,1.5),14);go(33,n,(0,(-.10,-3.3,1.60),(.02,0,1.52)),(1,(.04,-3.9,1.75),(.03,0,1.72)))
def s25(n):
    R,b=valley(n,(-150,-88),-51,22.,'arms',built=(0,0),deck=False,light=dict(az=205,elev=40),feet=True);C.ledge(-6,6,-6.,3.,.07,drop=lambda X,Y:(Y-1.1));[setattr(bpy.data.objects[q],'hide_render',True) for q in('fpier','approach','shoes')];f=at('s25',55.5)
    for q in('foot','foot.001'):
        o=bpy.data.objects[q];me=o.data;v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);v[:,2]-=150;me.vertices.foreach_set('co',v.ravel());key(o,1,loc=(0,0,150),sc=(1,1,.66));key(o,int(n*.12),sc=(1,1,.68));key(o,f,sc=(1,1,1.))
    pts=[C.lw(R,(-246-3*(j%3),-21+j*4.2,223.3)) for j in range(11)];cr=H.crowd(11,('w1','w3','e1'),[tuple(q)+(random.Random(i).uniform(-.5,.5),) for i,q in enumerate(pts)],['stand','talk'],5,1,n)
    for e in cr:key(e,1,loc=e.location-V((0,0,23.4)));key(e,int(n*.12),loc=e.location);key(e,f,loc=e.location+V((0,0,23.4)))
    def eg(p,i,L):
        u=S01((i-n*.45)/10);p.look(L((.8,9,4.8)).lerp(L((.1,-3,1.6)),u),.95);q=V((.28,-.12,.98)).lerp(V((.52,.06,1.62)),S01((i-2)/9));Q=p.handq('L',V((-.2,.2,1)),V((.6,.45,.7)));p.arm('L',p.gripwr('L',q,Q),Q,V((.6,-.1,-1)));p.curl('L',.12,thumb=.1);p.hang('R');p.face(0,0,0,4*u,6)
    expr(man('e1',-.55,-.10,0,18,n,eg),[(1,.5),(n,1.)]);go(27,n,(0,(-.35,-2.9,1.35),(.15,0,1.75)),(1,(-.15,-3.4,1.30),(.22,0,2.05)))
# ================= step four: the arch =================
def grow_panels(b,ks):
    """ks: {panel index: frame it arrives}. it comes down the last metres and sits"""
    for i,f in ks.items():
        o=b.p[i];key(o,1,sc=.001);key(o,max(1,f-1),sc=.001);key(o,f,sc=1.,loc=(0,0,16));key(o,f+6,loc=(0,0,0))
def s26(n):
    R,b=valley(n,VP1,24,70.,'arms',built=(15,15),deck=False,light=dict(az=222,elev=40));C.ropeway(R);C.ledge(-6,6,-6.,2.2,.07,drop=lambda X,Y:(Y-1.0));f=at('s26',57.68);ks={}
    for j in range(3,15):fr=int(2+(j-3)*(n-9)/12);ks[j]=fr;ks[C.NP-1-j]=fr+1
    grow_panels(b,ks)
    def wk(p,i,L):
        k=S01((i-2)/8);p.hang('R');w=.05*math.sin(i*.4);q=V((.26,-.1,.95)).lerp(V((.48,.10+w,1.66)),k);Q=p.handq('L',V((-.2,.2,1)),V((.6,.45,.7)));p.arm('L',p.gripwr('L',q,Q),Q,V((.6,-.1,-1)));p.curl('L',.85,idx=.03,thumb=.5);p.look(L((3,9,4.)).lerp(L((.2,-3,1.6)),S01((i-n*.42)/9)),.95);p.face(0,0,0,4*k,6)
    expr(man('w1',-.62,-.05,0,20,n,wk),[(1,.4),(n,1.1)]);go(21,n,(0,(-.02,-2.9,2.10),(.0,0,1.92)),(1,(-.02,-2.6,2.10),(.0,0,1.92)))
def s27(n):
    R,b=valley(n,VP1,24,70.,'arms',built=(17,17),deck=False,cables=True,light=dict(az=222,elev=40));C.ledge(-6,6,-6.,2.2,.07,drop=lambda X,Y:(Y-1.0));sg=C.segment(9.);sl=C.slings(9.,4.);sl.parent=sg;S_=Soup();[S_.tube((-60,15+y,17.6),(60,15+y,19.0),.09,n=6) for y in(-.5,.5)];S_.obj('ln',PL('staym','#2f3c48',.45,.4));hk=K();hk.add(B.tube((0,0,0),(0,0,30),.05,n=6),PL('staym','#2f3c48',.45,.4));hk.add(B.box(0,0,5.3,1.8,1.3,.5),PL('eye',ORG,.45));w=hk.build('hk')
    xx=lambda i:-9.5+11.2*B.ease(min(1,i/(n*.92)))
    for i in range(1,n+2):x=xx(i);z=7.2-1.6*S01((i-n*.45)/(n*.5));sw=.05*math.sin(i*.12);key(sg,i,loc=(x,15,z),rot=(0,sw,.22+.03*math.sin(i*.09)));zt=17.6+(x+60)/120*1.4;key(w,i,loc=(x,15,z+5.6),sc=(1,1,(zt-z-5.6)/30) if 0 else 1)
    w.data.materials[0];top=[v for v in w.data.vertices if v.co.z>20]
    for v in top:v.co.z=6.5
    for v in w.data.vertices:
        if 5.2<v.co.z<5.9:v.co.z+=.6
    def sg_(p,i,L):
        a=math.sin(i*.36);u=S01((i-n*.40)/10)
        for S_,x in H.SD:q=V((x*(.40-.10*a),-.16-.06*a,1.62+.16*a));Q=p.handq(S_,V((-x*.3,-.3,.9)),V((x*.1-x*.35*a,-.2,1)));p.arm(S_,p.gripwr(S_,q,Q),Q,V((x,.3,-.4)));p.curl(S_,.12,thumb=.1,spread=3)
        p.look(L((xx(i)*.3,8,5.5)).lerp(L((.1,-3,1.7)),u),.9);p.face(0,0,0,5+5*max(0,math.sin(i*.4)),6)
    expr(man('w3',-.05,-.10,0,6,n,sg_),[(1,.5),(n,1.1)]);go(27,n,(0,(-.15,-3.1,1.35),(-.05,0,1.95)),(1,(.10,-3.3,1.30),(.0,0,1.98)))
def s28(n):
    plateau(n);bm=empty('beam');bm.location=(0,0,10.2);S_=Soup();S_.laced((-6.6,0,0),(6.6,0,0),1.1,.9,1.3,flange=.25,bar=.12);S_.box(0,0,-.5,1.6,1.5,1.);S_.obj('bmm',PL('exs','#8d979e',.35,.6),parent=bm);S_=Soup();[S_.beams([(x,y,0)],[(0,0,9.9)],.55,.55,0) for x in(-1.7,1.7) for y in(-1.6,1.6)];S_.box(0,0,0,5,4.6,.35);S_.tube((0,-1.,10.2),(0,1.,10.2),.42,n=18);S_.obj('stand',C.steel());f=at('s28',64.0);a=lambda i:math.radians(9.5*(1-S01((i-4)/(f-4)))+1.6*math.sin((i-f)*.30)*math.exp(-max(0,i-f)/9)*(i>=f))
    pan=empty('panL');pr=empty('panR');S_=Soup();S_.box(0,.3,-.25,7.0,8.4,.28)
    for x in(-3.2,3.2):
        for y in(-3.6,4.2):S_.tube((x,y,0),(0,.3,5.6),.06,n=6)
    S_.tube((0,.3,5.6),(0,.3,6.4),.10,n=6);S_.obj('panl',[M.wood('pk','#a57c4c')],parent=pan) ;HE=HW.elephants([(x,y,0) for x,y in((-2.2,-1.9),(0,-2.1),(2.2,-1.9),(-1.2,1.2),(1.2,1.2),(-1.2,4.0),(1.2,4.0))],n,2,0.);[setattr(e,'parent',pan) for e in HE]
    for e in HE:e.scale=(.92,)*3
    sg=C.segment(9.);sg.parent=pr;sg.rotation_euler=(0,0,math.pi/2-.45);sg.location=(0,0,1.);q=C.slings(9.,3.6);q.parent=sg;S_=Soup();S_.tube((0,0,5.5),(0,0,6.4),.10,n=6);S_.obj('rr',PL('staym','#2f3c48',.45,.4),parent=pr)
    for i in range(1,n+2):t=a(i);key(bm,i,rot=(0,t,0));[key(o,i,loc=(s*6.2*math.cos(t),-.3 if s<0 else 0,10.2-s*6.2*math.sin(t)-6.4)) for o,s in((pan,-1),(pr,1))]
    def eg(p,i,L):u=S01((i-f+2)/9);p.look(L((-1.5,2.,5.)).lerp(L((.2,-26,2.2)),u),.95);p.hang('R');q=V((.28,-.12,.98)).lerp(V((.46,-.05,1.62)),S01((i-3)/9));Q=p.handq('L',V((-.2,.0,1)),V((.5,.2,.8)));p.arm('L',p.gripwr('L',q,Q),Q,V((.6,-.1,-1)));p.curl('L',.12,thumb=.1);p.face(0,0,0,4*u,8)
    P=man('e2',-.95,-20.9,0,-2,n,eg);expr(P,[(1,.5),(n,1.2)]);face(-1.2,-24,1.2,(-.95,-21,1.5),16);go(25,n,(0,(-1.45,-24.0,2.0),(-1.42,-18,2.45)),(1,(-1.55,-23.4,1.95),(-1.52,-18,2.42)))
def s29(n):
    i0=26;x,y,z=C.rn(i0,1,-1);R,b=valley(n,(x+.4,y,z+.95),84,0,'arms',built=(i0,i0),deck=False,cables=True,light=dict(az=205,elev=40),z=z+.95);S_=Soup();fl=M.wood('pk','#a57c4c');S_.box(0,-1.2,-.10,2.5,3.6,.08);[S_.box(-1.25+.25*q,-1.2,-.02,.012,3.6,.006) for q in range(1,10)];S_.obj('plat',fl);S_=Soup()
    for px in(-1.2,1.2):
        for py in(.50,-.9,-2.4):S_.tube((px,py,-.1),(px,py,1.05),.03,n=8)
        [S_.tube((px,-2.9,q),(px,.55,q),.022,n=8) for q in(.55,1.02)]
    S_.obj('rails',PL('eye',ORG,.45));S_=Soup();S_.box(0,-1.1,-1.1,1.8,3.6,.98);[S_.part(B.tube((qx,.66,qz),(qx,.76,qz),.055,n=8),1) for qx in(-.65,-.22,.22,.65) for qz in(-.95,-.30)];S_.obj('stub',[C.steel(),C.dsteel()]);f=at('s29',67.05);S_=Soup();S_.tube((-.42,-.10,1.0),(-1.2,-.35,1.02),.012);S_.obj('rope',PL('lrope','#e6d7b0',.7))
    def wk(p,i,L):
        d=S01((i-1)/7)*(1-S01((i-f+4)/9));lean(p,15*d,.02*d);p.leg('L',V((.12,-.12,p.J['footL'].z)),Rz(10));p.leg('R',V((-.14,.16,p.J['footR'].z)),Rz(-18));p.look(L((.9,1.9,-1.6)).lerp(L((.10,-3.2,1.7)),1-d),.95,78);q=L((-.95,-.02,1.10));p.hang('R',16);p.hang('L',18);p.face(-.2*d,0,-8*d,4*(1-d),9)
    expr(man('w5',-.40,-.12,-.02,62,n,wk),[(1,.7),(f,.6),(n,.9)],'worry');face(.2,-2.6,1.4,(-.4,0,1.5),14);go(25,n,(0,(.22,-2.05,1.98),(-.02,.3,1.32)),(1,(.10,-2.45,2.05),(.0,.3,1.40)))
def s30(n):
    at_=(-FX-104,-4.4,DECK-.47);R,b=valley(n,at_,82,0,'arms',built=(24,24),cables=False,light=dict(az=215,elev=40),z=at_[2]);b.stays((24,24),(9,14,19,24));S_=Soup();M_=[C.dsteel(),PL('eye',ORG,.45),PL('nut','#c4ccd2',.3,.7)]
    A=[V((-.30+j*.62,1.4+.5*j,.55)) for j in range(3)];hd=C.lw(R,(-FX-3,-2.6,DECK+46));sw=[]
    for j,a in enumerate(A):
        S_.box(a.x,a.y-.25,0,.46,1.1,.42,m=0);d=(hd+V((j*1.2,0,0))-a).normalized();S_.part(B.tube(a-d*.10,a+d*.34,.12,n=18),1);S_.part(B.tube(a-d*.22,a-d*.10,.085,n=6),2);q=C.strand('st%d'%j,[tuple(a+d*t) for t in np.r_[np.linspace(.2,20,30),np.linspace(24,(hd-a).length,20)]],.075,C.strandm('stm',('#5a6772','#9aa7b0','#d3dade')));q.data.materials[0]['air']=0;ky=q;ky.shape_key_add(name='Basis');k=ky.shape_key_add(name='hum');c=np.empty(len(ky.data.vertices)*3,np.float32);ky.data.vertices.foreach_get('co',c);c=c.reshape(-1,3);t_=c[:,1]/20;c[:,2]+=.035*np.sin(np.clip(t_,0,1)*math.pi*2);k.data.foreach_set('co',c.ravel())
        for i in range(1,n+2,1):k.value=math.sin(i*1.9+j)*.7*math.exp(-i/40);k.keyframe_insert('value',frame=i)
    S_.obj('anch',M_)
    def wk(p,i,L):
        a=A[0];d=(hd-a).normalized();g=a+d*1.02;lean(p,8);u=S01((i-n*.40)/9);t=L(g+V((0,-.02,.085+.004*math.sin(i*1.9))));Q=p.handq('L',V((-1,.1,0)),V((.15,.6,.6)));p.arm('L',p.gripwr('L',t,Q),Q,V((.7,.2,-.8)));p.curl('L',.35,thumb=.3);p.hang('R');p.look(L(g+V((0,.5,.4))).lerp(L((0,-3,1.5)),u),.85);p.face(0,0,0,3*u,5)
    expr(man('w4',-.86,1.55,0,42,n,wk),[(1,.2),(n,1.1)])
    def eg(p,i,L):k=S01((i-3)/9);q=V((.28,-.12,.98)).lerp(V((.44,.12,1.64)),k);q.x*=-1;Q=p.handq('R',V((.2,.2,1)),V((-.5,.45,.7)));p.arm('R',p.gripwr('R',q,Q),Q,V((-.6,-.1,-1)));p.curl('R',.85,idx=.03,thumb=.5);p.hang('L');p.look(L((-.6,20,9)).lerp(L((-.2,-3,1.5)),S01((i-n*.5)/9)),.9);p.face(0,0,0,4,6)
    expr(man('ew',1.30,2.1,0,-20,n,eg),[(1,.5),(n,1.)]);face(0,-1.3,1.9,(0,1.8,1.5),16);go(26,n,(0,(-.45,-1.70,1.55),(.02,1.2,1.52)),(1,(-.05,-2.0,1.70),(.10,1.2,1.62)))
def crown(n,light={}):
    """the top of the arch: two steel ends and a gap, a work platform behind"""
    z=C.ZCR+C.DEP/2-1.;R,b=valley(n,(0,-10,z),0,0,'arms',built=(29,29),deck=True,cables=True,light=dict(dict(az=214,elev=40),**light),z=z);C.ropeway(R);s=.56;E=[]
    for q in(-1,1):o=C.segment(9.);o.scale=(s,)*3;E.append(o)
    S_=Soup();S_.box(0,1.35,-.62,7,1.7,.07);[S_.tube((x,2.15,-.6),(x,2.15,.5),.025,n=8) for x in np.arange(-3.4,3.5,.85)];[S_.tube((-3.4,2.15,q),(3.4,2.15,q),.02,n=8) for q in(-.05,.48)];S_.obj('plat',[M.wood('pk','#a57c4c')]);return R,b,E,s
def s31(n):
    R,b,E,s=crown(n);f=at('s31',72.0);g=lambda i:.50+.17*S01((i-f+3)/(n-f-2));J=[]
    for q in(-1,1):
        j,p=HW.jack();j.scale=(.42,)*3;j.rotation_euler=(0,0,0 if q>0 else math.pi) if 0 else (0,0,0);J.append((j,p,q))
    for i in range(1,n+2):
        [key(o,i,loc=(q*(g(i)+4.5*s),0,.0)) for o,q in zip(E,(-1,1))]
        for j,p,q in J:key(j,i,loc=(-g(i)+.68,-.30+.60*(q>0),.10));key(p,i,loc=((2*g(i)-.68)/.42-.56,0,0))
    def wk(x0,ph,S0):
        def fn(p,i,L):
            w=math.sin(i*.5+ph);u=S01((i-n*.60-ph)/8);lean(p,12+4*w*(1-u),.0,.02)
            for S_,x in H.SD:palm(p,S_,L((x0+x*.17,.64,.60+(.05*w if x*S0>0 else 0))),(-x*.15,-1,-.15),False,.3)
            p.look(L((0,-.1,.35)).lerp(L((0,-3.2,.9)),u),.8);p.face(0,0,-9*(1-u),4*u,5)
        return fn
    for k,x,ph in(('w1',-.94,0),('w3',-.33,1.4),('e3',.33,.6),('w4',.94,2.)):expr(man(k,x,1.08,-.55,0,n,wk(x,ph,1)),[(1,.1),(n*.6,.3),(n,.95)])
    go(33,n,(0,(.35,-3.3,1.35),(.0,.3,.58)),(1,(.0,-2.95,1.12),(.0,.3,.60)))
def s32(n):
    R,b,E,s=crown(n,dict(elev=42));G=.70;[setattr(o,'location',(q*(G+4.5*s),0,0)) for o,q in zip(E,(-1,1))];f=at('s32',74.10);L_=2*G/s-.06;c=C.segment(L_);c.scale=(s,)*3;sl=C.slings(L_,5.,.95);sl.parent=c;l=B.mesh('ln',*B.tube((0,0,6.5),(0,0,60),.05,n=6),PL('staym','#2f3c48',.45,.4));l.parent=c;[key(q,i,loc=(0,0,7.*S01((i-f-1)/9))) for q in(sl,l) for i in range(1,n+2)];o=B.mesh('gm',*B.box(0,0,-.57,2*G,1.18,1.14),barm('gm','#ff7a08',1.2)) if 0 else None
    for i in range(1,n+2):k=min(1,(i-1)/(f-1));z=1.75*(1-k)**1.25+.0-.0;z+=.025*math.sin((i-f)*1.6)*math.exp(-(i-f)/3) if i>=f else 0;key(c,i,loc=(.03*(1-k),0,z),rot=(0,0,.06*(1-k)))
    def wk(x0,ph):
        def fn(p,i,L):
            u=S01((i-f-1-ph)/5);w=abs(math.sin((i-f)*.42+ph));lean(p,4*(1-u));p.loc+=V((0,0,-.03*w*u))
            for S_,x in H.SD:
                a=L((x0+x*.15,.66,1.0+max(0,.5*(1-(i/f))) if abs(x0)<.5 else .62));bq=V((x*(.34+.03*w),-.12,1.86+.10*w));q=a.lerp(bq,u);Q=p.handq(S_,V((-x*(1-.2*u),-.2,.2+.8*u)),V((-x*.1,-1+u*.7,.4+.5*u)));p.arm(S_,p.gripwr(S_,q,Q),Q,V((x*.9,.2,-.6)));p.curl(S_,.2+.7*u,thumb=.2+.4*u)
            p.look(L((0,-.2,1.2-.6*min(1,i/f))).lerp(L((x0*.4,-3,1.0)),u),.8);p.face(0,0,0,11*u*(.6+.4*w),4+8*u)
        return fn
    for k,x,ph in(('w1',-1.05,1),('w3',-.40,0),('ew',.42,1.5),('w4',1.05,2.5)):expr(man(k,x,1.10,-.55,0,n,wk(x,ph)),[(1,.2),(f,.4),(f+5,1.3),(n,1.3)])
    go(31,n,(0,(-.35,-3.6,1.45),(.0,.3,.95)),(1,(.0,-3.25,1.25),(.0,.3,.86)))
def loadlines(R,n,f0,f1,y0=0):
    """warm lines that run from the crown down both ribs into the feet"""
    m=C.loadm();out=[]
    for sd in(-1,1):
        for q in(-1,1):
            P=[]
            for i in range(30,-1,-1):j=i if q<0 else C.NP-i;p=C.rn(j,1,sd);p[2]+=1.5;P.append(tuple(p))
            o=sweep('load',P,[1.15]*len(P),m,8);o.parent=R;o.visible_shadow=False;out.append(o);L=o['len']
    keyval(m,'front',[(1,0),(f0,0),(f1,L+1),(n+1,L+1)]);return m
def s33(n):
    R,b=valley(n,VP1,24,70.,'arms',built=(30,30),cables=True,light=dict(az=222,elev=40));C.ledge(-6,6,-6.,2.2,.07,drop=lambda X,Y:(Y-1.0));cs=sorted(b.cab,key=lambda q:-(q[1] if q[0]<0 else C.NP-q[1]));bpy.data.objects['deck'].hide_render=False
    for j,(s,i,o) in enumerate(b.cab):f=2+(4-j%5)*2;key(o,1,hide=False);key(o,f,hide=True)
    loadlines(R,n,5,int(n*.90))
    def wk(p,i,L):p.look(L((3,9,4.5)).lerp(L((.2,-3,1.6)),S01((i-n*.5)/8)),.95);p.hang('L');p.hang('R');p.face(0,0,0,3,8)
    expr(man('w4',-.66,-.05,0,24,n,wk),[(1,.5),(n,1.1)]);expr(man('e1',.72,.10,0,-24,n,wk),[(1,.5),(n,1.)]);go(23,n,(0,(-.02,-3.3,2.2),(.0,0,1.98)),(1,(.0,-2.9,2.2),(.0,0,1.96)))
def s34(n):
    """the left foot, the slope cut open along the bridge: real sizes, 40 m anchors"""
    C.SINK[0]=None;C.day(az=206,elev=44);R=empty('gorge');a0=(-238,-98,171.);R.matrix_world=Matrix.Translation(-V(a0));bpy.context.view_layer.update();X,Y=np.meshgrid(np.arange(-430,120,3.),np.arange(0,560,4.));Z,w=zg(X,Y,1.);o=C.fastmesh('gorgec',np.stack([X,Y+.4,Z],-1).reshape(-1,3),C.gridf(X.shape[1],X.shape[0]),C.landm(),True,dict(cut=w.ravel()));o.parent=R;C.pinefar(R,3500,3,box=(-430,110,20,520));R2=empty('br');R2.parent=R;R2.location=(0,25.8,0);b=C.Bridge(R2,'done',feet=True);C.rivers(R,n)
    xs=np.arange(-345,-100,2.);tp=[(float(x),float(zg(x,0.,1.)[0])+.1) for x in xs];tp=[(x,min(z,176.5) if -263<x<-221 else z) for x,z in tp];bl=C.Blocks(-345,-101,60,[(q[0],q[1]) for q in tp[::1]],(13,10.5),5,0.,8.);[setattr(q[0],'parent',R) for q in bl.o]
    for q,c,r in bl.o:q.modifiers['b'].width=.45;q.location=c;q.scale=(.965,1,.965);top=float(np.interp(c[0],[w_[0] for w_ in tp],[w_[1] for w_ in tp]));q.hide_render=q.hide_viewport=max(v.co.z for v in q.data.vertices)*.965+c[2]>top+2.5
    bpy.data.objects['bk'].parent=R;m=C.loadm();gm=barm('glowm','#ff7a08',1.7);k=K();r=random.Random(4)
    for i in range(15):
        z=183-8.5*i;x=float(np.interp(z,[q[1] for q in reversed(tp) if q[0]>-221],[q[0] for q in reversed(tp) if q[0]>-221]))
        if i>=9:x=-268-8.*(i-9);z=float(np.interp(x,[q[0] for q in tp],[q[1] for q in tp]))
        d=V((-math.cos(.38),0,-math.sin(.38)));A=V((x+.6,-1.2,z-1.5));g=sweep('an%d'%i,[tuple(A+d*t) for t in np.linspace(0,40,12)],[.62]*12,gm,8);g.parent=R;g.visible_shadow=False;h_=B.mesh('pl%d'%i,*B.box(x+.5,-1.2,z-3.,1.3,2.6,2.8),PL('plo',ORG,.45));h_.parent=R
    keyval(gm,'front',[(1,3.),(int(n*.12),5.),(int(n*.55),40.5),(n+1,40.5)]);D.AIR['D']=9000
    P=[tuple(C.rn(i,1,-1)+np.array([0,-1.2,1.3])) for i in range(16,-1,-1)];lo=sweep('load',P,[1.0]*len(P),m,8);lo.parent=R2;keyval(m,'front',[(1,40),(int(n*.22),lo['len']+1),(n+1,lo['len']+1)])
    # she stands on her own ledge, close to us
    C.ledge(-6,6,-6.,1.4,.07,drop=lambda X,Y:(Y-.75)).location.z=.0
    def pf(p,i,L):k=S01((i-n*.45)/9);p.hang('L');q=V((-.26,-.12,.98)).lerp(V((-.44,.10,1.58)),S01((i-2)/8));Q=p.handq('R',V((.2,.2,1)),V((-.55,.45,.6)));p.arm('R',p.gripwr('R',q,Q),Q,V((-.6,-.1,-1)));p.curl('R',.12,thumb=.1);p.look(L((-3,9,1.5)).lerp(L((-.1,-3,1.6)),k),.95);p.face(0,0,0,0,6)
    expr(man('prof',.50,-.62,0,-18,n,pf),[(1,.4),(n,1.)]);face(.3,-2.8,1.3,(.5,-.6,1.5),12);go(24,n,(0,(.10,-3.9,1.95),(.0,0,1.84)),(1,(.06,-3.6,1.95),(-.02,0,1.80)))
# ================= the bridge at work =================
def s35(n):
    a0=(-96,-5.05,DECK-.47);R,b=valley(n,a0,0,0,'done',light=dict(az=208,elev=38),z=a0[2]);t=C.train(R,9);f=int(n*.40);key(t,1,loc=(-113,0,DECK));key(t,n+1,loc=(-84,0,DECK));D.linear(t);Ks=(('e3',-1.35),('w1',-.80),('ew',-.26),('e1',.28),('w5',.82),('w4',1.36))
    for j,(k,x) in enumerate(Ks):
        def fn(p,i,L,j=j,x=x):
            u=S01((i-f+8-j)/6)*(1-S01((i-n*.66-j)/7));p.look(L((.2+x*.2,-4,1.55)).lerp(L((-14,3.,3.2)),u),.9,70);p.hang('L');p.hang('R')
            if j in(1,4):q=V((-.30,-.12,1.0)).lerp(V((-.40,-.10,1.82+.05*math.sin(i*.5))),S01((i-f-j)/6));Q=p.handq('R',V((.3,-.2,1)),V((-.1,-.1,1)));p.arm('R',p.gripwr('R',q,Q),Q,V((-.9,.2,-.5)));p.curl('R',.10,thumb=.1)
            p.face(0,0,0,4*abs(math.sin(i*.4+j)),6)
        expr(man(k,x,.35+.12*(j%2),0,-x*8,n,fn),[(1,.5),(n,1.1)])
    face(0,-3.4,1.8,(0,.3,1.5),30,1.6);go(31,n,(0,(-.40,-3.7,2.10),(-.18,.2,1.62)),(1,(.25,-3.9,2.10),(.12,.2,1.62)))
def s36(n):
    a0=(-40,-1.55,DECK);R,b=valley(n,a0,0,0,'done',light=dict(az=205,elev=40),z=a0[2],deck=True);window(0,1.05);mv=lambda i:.9*24/24*i*.35;[key(R,i,loc=R.location+V((0,0,0))) for i in(1,)];l0=R.location.copy();ax=R.matrix_world.to_3x3()@V((1,0,0));key(R,1,loc=l0);key(R,n+1,loc=l0-ax*4.5);D.linear(R);M.area((0,-.5,2.75),(0,.8,2.),(1.6,.6),16)
    def gl(p,i,L):
        lean(p,20,.0,.0);w=math.sin(i*.5);palm(p,'L',L((.26,.09,2.02)),(-.1,-.9,-.35),False,.25);k=S01((i-5)/8);q=L((-.30,-.02,2.20+.06*w));Q=p.handq('R',V((.4,-.3,.9)),V((-.35*w,-.3,1)));p.arm('R',p.gripwr('R',q,Q),Q,V((-.8,.2,-.6)));p.curl('R',.10,thumb=.1);p.look(L((.3,-2.,1.3)).lerp(L((-1.4,-1.5,2.3)),S01((i-n*.4)/9)),.9);p.face(-.2,0,-8*(1-S01((i-n*.4)/9)),6*k,9)
    expr(man('girl',.02,.42,1.05,-34,n,gl),[(1,.8),(n,1.3)])
    def nn(p,i,L):lean(p,10);p.hang('L');p.hang('R');p.look(L((.2,-2.5,1.6)).lerp(L((-1.2,-1.4,2.25)),S01((i-n*.45)/9)),.8);p.face(0,0,-4,0,5)
    expr(man('nani',.60,.62,1.05,-36,n,nn),[(1,.6),(n,1.1)]);go(29,n,(0,(-1.05,-1.75,2.32),(.26,.05,2.06)),(1,(-.92,-1.50,2.30),(.24,.05,2.09)))
def bendpines(n,pts,seed=1):
    pr=[C.bigpine(5.5,i+1) for i in range(2)]
    for j,o in enumerate(pr):
        c=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',c);c=c.reshape(-1,3);o.shape_key_add(name='Basis');k=o.shape_key_add(name='w');q=c.copy();t=np.clip(c[:,2]/5.5,0,1.1);q[:,0]+=1.35*t**2;q[:,2]-=.42*t**2;k.data.foreach_set('co',q.ravel());k.slider_max=1.6
        for i in range(1,n+2):k.value=.62+.30*math.sin(i*.24+j)+.12*math.sin(i*.61+j*2);k.keyframe_insert('value',frame=i)
        B._hide(o)
    r=random.Random(seed)
    for j,(x,y,z,s) in enumerate(pts):o=B.link(bpy.data.objects.new('bp',pr[j%2].data));o.location=(x,y,z);o.scale=(s,)*3
def s37(n):
    R,b=valley(n,VP1,24,70.,'done',light=dict(az=222,elev=40));t=C.train(R,9);key(t,1,loc=(-60,0,DECK));key(t,n+1,loc=(70,0,DECK));D.linear(t);C.ledge(-8,8,-6.,2.2,.07,drop=lambda X,Y:(Y-1.0));wm=C.windmeter(n,16);wm.location=(.50,-.35,0);bendpines(n,[(-2.1,3.4,-2.6,.85),(-3.5,6.,-3.6,1.1),(2.1,3.6,-2.9,.80),(-1.2,8.5,-6.2,1.1)]);f=at('s37',84.64);r=random.Random(5)
    lf=[]
    for j in range(16):o=B.mesh('leaf',[(-.03,0,0),(0,.012,.012),(.03,0,0),(0,-.012,.006)],[(0,1,2,3)],PL('dryl','#a8803c',.9));y=r.uniform(-1.6,3);z=r.uniform(.5,3.2);x0=r.uniform(-6,3);[key(o,i,loc=(x0+.17*i,y,z+.18*math.sin(i*.3+j)),rot=(i*.3+j,i*.2,j)) for i in range(1,n+2,2)]
    def eg(p,i,L):
        w=.5+.5*math.sin(i*.24);p.set('spine',Rx(4),Ry(-3-3*w));Q0,X0=p.g('head');h_=X0+Q0@V((-.13,-.02,.27));Q=p.handq('R',V((.6,-.6,.2)),V((.45,.1,.8)));p.arm('R',p.gripwr('R',h_,Q),Q,V((-.9,.1,-.3)));p.curl('R',.35,thumb=.2);p.hang('L');u=S01((i-f+4)/9);p.look(L((.5,-.4,2.05)).lerp(L((2.2,9,4.)),S01((i-10)/8)).lerp(L((.1,-3,1.6)),u),.62);p.face(.12,0,0,0,5)
    expr(man('e2',-.46,-.10,0,14,n,eg),[(1,.3),(n,.95)]);face(-.2,-2.8,1.4,(-.4,0,1.6),16);go(23,n,(0,(.0,-2.9,2.1),(.02,0,1.90)),(1,(.0,-3.35,2.2),(.02,0,1.98)))
def s38(n):
    R,b=valley(n,VP1,24,70.,'done',light=dict(az=222,elev=38));t=C.train(R,9);key(t,1,loc=(0,0,DECK));key(t,n+1,loc=(120,0,DECK));D.linear(t);C.ledge(-6,6,-6.,2.2,.07,drop=lambda X,Y:(Y-1.2));S_=Soup()
    S_.box(.52,.42,-.2,.62,.55,5.,m=0);S_.beams([(.52,.42,2.6)],[(3.6,.9,4.6)],.34,.34,0);S_.beams([(.52,.42,.5)],[(3.6,.9,-1.)],.34,.34,0);[S_.part(B.tube((.52+a,.15,z),(.52+a,.115,z),.032,n=8),1) for a in(-.22,.22) for z in np.arange(.3,4.4,.30)];S_.obj('post',[C.steel(),C.dsteel()]);se=C.sensor();se.location=(.52,.14,1.52);se.scale=(1.35,)*3;f=at('s38',87.4);tb,m=C.tablet(1.15);keyval(m,'t',[(1,0),(n+1,n*.42)]);P=C.person('w4');give(P,tb);P.root.location=(-.22,-.10,0);P.root.rotation_euler.z=math.radians(16);bpy.context.view_layer.update();lp=B.mesh('blink',*B.ball(0,0,0,.024,n=12,m=8),PL('grl2','#46e08a',.3,emit=3.));lp.location=(.58,-.0,1.60);lp.visible_shadow=False
    for i in range(1,n+2,2):key(lp,i,sc=1.+.35*math.sin(i*.35))
    LP=local(-.22,-.10,0,16,P.h)
    def fn(p,i,mm,t):
        k=S01((i-4)/9);u=S01((i-f+2)/9);g=V((-.14,-.40,1.17));lean(p,3);put(P,tb,i,g,(-.45,0,.12))
        Q=p.handq('R',V((.1,-.2,1)),V((.9,-.3,.05)));p.arm('R',p.gripwr('R',g+V((-.135,.0,-.05)),Q),Q,V((-.8,.3,-.8)));p.curl('R',.55,thumb=.5)
        q=LP((.40,.05,1.36));Q=p.handq('L',V((-.2,-.6,.8)),V((.5,.5,.6)));p.arm('L',p.gripwr('L',V((.25,-.2,1.)).lerp(q,k).lerp(V((.27,-.16,1.02)),u),Q),Q,V((.7,.2,-.8)));p.curl('L',.3,thumb=.2);p.look(LP((.5,0,1.5)).lerp(g+V((0,-.35,.12)),u).lerp(LP((0,-3,1.5)),S01((i-n*.72)/8)),.8);p.face(0,0,-4,0,4)
    act(P,1,n,fn,.3);expr(P,[(1,.3),(n*.7,.4),(n,1.05)]);go(35,n,(0,(.35,-2.55,1.55),(.14,0,1.45)),(1,(.0,-2.25,1.52),(.08,0,1.44)))
# ================= who sewed it =================
def s39(n):
    M.day(az=20,elev=16,fill=.60,strength=6.);M.room(4.2,3.2,2.7,PL('roomh','#c9c4b0',.9),winx=.55,wz=.95,ww=1.5,wh=1.35);M.area((-.9,-1.6,2.3),(0,.2,1.1),(1.4,1.4),46);X,Y=np.meshgrid(np.linspace(-60,60,120),np.linspace(30,150,60));Z=-6+34*C.S(Y,40,140)*(.6+.5*C.fb(X*.03,Y*.03,o=5,s=3));C.fastmesh('hills',np.stack([X,Y,Z],-1).reshape(-1,3),C.gridf(120,60),PL('hillw2','#a3bd92',.95,emit=.25),True);t=M.table(1.5,.72);t.location=(0,-.05,0);z=.785;k=K();d=PL('exd','#2e3338',.6);g=PL('exs','#8d979e',.35,.6);k.add(B.box(0,-.02,z,.36,.25,.014),g);k.add(B.box(0,.0,z+.0142,.31,.13,.002),d);k.build('lap');k=K();k.add(B.box(0,0,0,.36,.010,.235),g);l=k.build('lid');l.location=(0,-.148,z+.012);l.rotation_euler=(math.radians(22),0,0);h_=C.hat_obj();h_.location=(-.50,-.02,z+.01);h_.rotation_euler=(0,0,.5);nb=C.notebook();nb.location=(.47,-.10,z+.002);nb.rotation_euler=(0,0,-.25);f=int(n*.55)
    def fn(p,i,L):
        lean(p,15,.0,.05);u=S01((i-f)/8)
        for S_,x in H.SD:palm(p,S_,L((x*.09,.02,z+.075+.010*abs(math.sin(i*.8+x))*(1-u))).lerp(L((.03+x*.04,.12,z+.16)),u*(x<0)*0),(-x*.2,-1,-.1),False,.35)
        p.look(L((0,-.35,z+.12)).lerp(L((1.2,-1.0,1.55)),u),.62);p.face(-.05,0,-8*(1-u),0,4*u)
    expr(man('desk',0,.52,0,0,n,fn),[(1,.2),(f,.3),(n,.85)]);go(37,n,(0,(-.32,-2.05,1.62),(.02,.2,1.20)),(1,(-.16,-1.80,1.58),(.02,.2,1.26)))
GR=(('w1',-.92,.55),('e1',.98,.62),('w4',-.45,1.05),('ew',.50,1.10),('w3',-1.45,1.25),('w5',1.55,1.30),('e3',.05,1.65))
def backcrowd(n,seed=6,y0=2.4,k=26,w=3.4):
    r=random.Random(seed);pt=[]
    for i in range(k):row=i//7;pt.append((-w/2-row*.25+(i%7)*(w+row*.5)/6+r.uniform(-.12,.12),y0+row*.75+r.uniform(-.1,.1),.10*row,r.uniform(-.2,.2)))
    return H.crowd(k,('w1','w2','w3','e1','e2','w5'),pt,['stand','talk'],seed,1,n,variants=6)
def s40(n):
    R,b=valley(n,VP1,24,70.,'done',light=dict(az=224,elev=38));C.ledge(-8,8,-6.,6.2,.07,drop=lambda X,Y:(Y-5.4));f=at('s40',91.76);backcrowd(n)
    for j,(k,x,y) in enumerate(GR):
        d=1 if x>0 else -1
        def fn(p,i,L,j=j,x=x):p.look(L((.0,-.4,1.5)).lerp(L((0,-4,1.6)),S01((i-n*.42-j*1.5)/8)),.85);p.hang('L');p.hang('R');p.face(0,0,0,3*abs(math.sin(i*.4+j)),5)
        P=man(k,x,y,0,-x*10,n,fn);s_=max(0,(1.3-.15*j))
        if j<2:[key(P.root,i,loc=(x+d*.55*(1-S01((i-2)/12)),y,0)) for i in range(1,n+1)]
        expr(P,[(1,.4),(n,1.1)])
    P=C.person('prof');walk(P,n,[(.02,-.75,0),(.03,.12,0)],lambda p,i:None) if 0 else None;P.root.location=(.02,.0,0)
    def pf(p,i,m,t):k=S01((i-3)/12);p.loc+=V((0,-.10*(1-k),0));p.set('neck',Rz(-22*(1-k)));p.set('head',Rz(-24*(1-k)),Rx(-2));[p.hang(S_) for S_ in 'LR'];p.face(0,0,0,5*abs(math.sin(i*.5))*k,6)
    act(P,1,n,pf,.4);expr(P,[(1,.7),(n,1.15)]);face(0,-3.6,1.6,(0,.4,1.5),45,2.);go(26,n,(0,(-.10,-1.9,1.62),(.0,0,1.52)),(1,(.0,-3.5,2.25),(.0,.4,1.86)))
def s41(n):
    valley(n,VPR,0,6.,light=dict(az=214,elev=36));cr=[(.02,3.),(.10,2.0),(-.06,1.5),(.08,1.1),(.0,-.2)];C.cliff(-2.4,2.4,-.3,3.9,.30,.018,41,cracks=[(cr,.05)],amp=.7,slope=.05);C.ledge(-3.2,3.4,-4.,1.6);yf=C.surf();xc=lambda z:float(np.interp(z,[q[1] for q in reversed(cr)],[q[0] for q in reversed(cr)]));bpy.data.objects['cliff'].data.shape_keys.key_blocks['close'].value=.8;st=[((xc(1.86-j*.24)-.12,1.86-j*.24),(xc(1.80-j*.24)+.12,1.80-j*.24)) for j in range(5)];s=C.Stitch(st,[(-.4,.7,2.1),(-.3,.6,2.0)],yf,.024,.12,.04);s.n.hide_render=True;[setattr(k,'value',1.) for k in s.keys]
    def hd(S_,g,f0,tw,up):
        def fn(p,i,L):
            k=S01((i-f0)/6);u=S01((i-n*.62-f0*.2)/8);x=1 if S_=='L' else -1;t=L((g[0],yf(*g)-.055,g[1]));r0=V((x*.30,-.12,1.0));q=r0.lerp(t,k);Q=p.handq(S_,V((-x*.1,-.0,1)) if up else V((0,-.3,1)),V((x,.25,.12)));Q=p.handq(S_,V((0,-.35,1)),V((x*1.,.2,.25)));p.arm(S_,p.gripwr(S_,q,Q),Q,V((x*.4,-.4,-1)));p.curl(S_,.12,thumb=.08,spread=5);p.hang('R' if S_=='L' else 'L');p.look(L((g[0],-.1,g[1])).lerp(L((0,-3,1.5)),u),.8,70);p.face(-.05,0,-3,0,4)
        return fn
    for k,x,y,rz,S_,g,f0,h0 in(('prof',-.62,-.16,16,'L',(-.17,1.42),-9,0),('w1',.66,-.14,-16,'R',(.20,1.50),4,0),('ew',-.94,-.52,22,'L',(-.30,1.17),9,0),('w4',.96,-.55,-22,'R',(.28,1.22),8,0)):expr(man(k,x,y,h0,rz,n,hd(S_,g,f0,0,0)),[(1,.4),(n,1.1)])
    face(0,-2.8,1.0,(0,0,1.4),16);go(34,n,(0,(-.10,-2.05,1.48),(-.12,0,1.42)),(1,(.0,-3.75,1.56),(.0,0,1.38)))
def s42(n):
    R,b=valley(n,VP1,24,70.,'done',light=dict(az=224,elev=38));t=C.train(R,11);key(t,1,loc=(-140,0,DECK));key(t,n+1,loc=(70,0,DECK));D.linear(t);C.ledge(-8,8,-6.,6.2,.07,drop=lambda X,Y:(Y-5.4));backcrowd(n);f=at('s42',96.24)
    for j,(k,x,y) in enumerate(GR+(('prof',.02,.50),)):
        def fn(p,i,L,j=j,x=x):
            u=S01((i-f-j*2)/9);p.hang('L');p.hang('R');p.look(L((0,-4,1.6)),.85);S_='L' if x>0 else 'R';s_=1 if x>0 else -1
            if j in(0,1,4,5,6):w=math.sin(i*.42+j);q=V((s_*.28,-.12,1.0)).lerp(V((s_*(.36+.07*w),-.10,1.80+.03*w)),u);Q=p.handq(S_,V((-s_*.3,-.2,1)),V((s_*.35*w,-.1,1)));p.arm(S_,p.gripwr(S_,q,Q),Q,V((s_*.9,.2,-.5)));p.curl(S_,.10,thumb=.1)
            p.face(0,0,0,5*abs(math.sin(i*.35+j)),6)
        expr(man(k,x,y,0,-x*9,n,fn),[(1,.7),(f,.9),(f+10,1.25),(n,1.25)])
    face(0,-3.6,1.6,(0,.4,1.5),45,2.);go(24,n,(0,(.0,-2.5,1.80),(.0,.2,1.62)),(1,(.0,-3.45,2.25),(.0,.2,2.02)))
# ================= six signature shots (1 January 2027): "n" shots stand in for the older ones of the same number =================
def dayx(elev=40,az=215,strength=5.4,fill=.78,rot=0.,air_=11000.,cloud=.45):
    """the same morning with a truly blue sky"""
    D.AIR.update(D=air_,col='#86b1dc',e=.80);q=D._world(fill);z=q.z;c=q.ramp(z,(0.,'#a6cbe8'),(.10,'#74acdf'),(.30,'#337fce'),(.75,'#124a9c'));d=z.max(.03)+.14;u,v=q.x/d,q.y/d;w=q.noise(q.vec(u*.7+rot,v*.5,5.1),1.4,10,.6,.3);c=q.mix(w.ss(.56,.72)*cloud*z.ss(.02,.14),c,'#fbfaf4');D._wset(q,c,(.66,.73,.84,1));return D.sun(elev,az,strength,(1,.92,.78))
def valleyx(n,vp,rz=0.,up=5.,state='none',light={},z=None,**k):
    C.SINK[0]=None;dayx(**light)
    if z is None:z=float(zg(*vp)[0])+up;C.SINK[0]=(vp[0],vp[1],z)
    return C.gorge(n,(vp[0],vp[1],z),rz,state,**k)
def herm(F_,P_,f):
    """smooth curve through values P_ at frames F_; never overshoots much"""
    F_=np.asarray(F_,float);P_=np.asarray(P_,float);i=int(np.clip(np.searchsorted(F_,f)-1,0,len(F_)-2));m=np.zeros_like(P_)
    for j in range(1,len(F_)-1):m[j]=(P_[j+1]-P_[j-1])/(F_[j+1]-F_[j-1])
    m[0]=(P_[1]-P_[0])/(F_[1]-F_[0]);m[-1]=.3*(P_[-1]-P_[-2])/(F_[-1]-F_[-2]);h=F_[i+1]-F_[i];u=np.clip((f-F_[i])/h,0,1);return P_[i]*(1+2*u)*(1-u)**2+m[i]*h*u*(1-u)**2+P_[i+1]*u*u*(3-2*u)+m[i+1]*h*u*u*(u-1)
def fly(n,keys,clip=.01,soft=2.6):
    """one continuous camera move with weight. keys=[(frame, position, target, lens),...]; the curve through them is smoothed over `soft` frames, so it starts slowly, glides and lands softly"""
    c=B.cam(keys[0][3]);c.data.clip_start=clip;c.data.clip_end=20000;F_=[k[0] for k in keys];P=[[*k[1],*k[2],k[3]] for k in keys]
    w=np.exp(-.5*(np.arange(-9,10)/soft)**2);w/=w.sum();Q=np.stack([herm(F_,P,np.clip(f,1,n)) for f in range(1-9,n+11)]);Q=np.stack([np.convolve(Q[:,j],w,'valid') for j in range(7)],1)
    for f in range(1,n+2):q=Q[f-1];B.look(c,V(q[:3]),V(q[3:6]));c.data.lens=float(q[6]);c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_quaternion',frame=f);c.data.keyframe_insert('lens',frame=f)
    return c
def split(w,xc,y0,wd,depth=3.2):
    """opens the crack of a cliff right through and gives it two inner walls. returns set(k): k=1 open .. 0 pressed shut, as a shape key 'shut' on every part"""
    import bmesh
    me=w.data;n_=len(me.vertices);v=np.empty(n_*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);X,Z=v[:,0],v[:,2];c=np.interp(Z,*xc);sd=np.sign(X-c);d=np.abs(X-c);w.shape_key_clear();ck=np.empty(n_,np.float32);me.attributes['ck'].data.foreach_get('value',ck)
    q=v.copy();near=d<wd;q[near,0]=c[near]+sd[near]*wd;me.vertices.foreach_set('co',q.ravel());bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bm.verts.index_update();kill=[f for f in bm.faces if min(sd[x.index] for x in f.verts)<0<max(sd[x.index] for x in f.verts)];bmesh.ops.delete(bm,geom=kill,context='FACES_ONLY');bm.to_mesh(me);bm.free();out=[w]
    for s in(-1,1):
        y=np.linspace(y0-.02,y0+depth,110);z=np.linspace(float(Z.min()),float(Z.max()),230);Y,Z2=np.meshgrid(y,z);b1,b2,r,du,dw=C._vor(Y+.1*C.fb(Y*2,Z2*2,o=4,s=3),Z2,(.55,.38),7+s);g=1-C.S(b2-b1,0,.09);ri=wd+.05*C.S(Y,y0,y0+.5)*(.6+C.fb(Y*1.6,Z2*1.6,o=5,s=11+s))-(r-.5)*.05+g*.03;X2=np.interp(Z2,*xc)+s*np.maximum(.02,ri);o=C.fastmesh('inner',np.stack([X2,Y,Z2],-1).reshape(-1,3),C.gridf(110,230),C.rockm(),True,dict(ck=(g*.6).ravel(),tn=r.ravel()));out.append(o)
    for o in out:
        m=len(o.data.vertices);a=np.empty(m*3,np.float32);o.data.vertices.foreach_get('co',a);a=a.reshape(-1,3);cc=np.interp(a[:,2],*xc);dd=a[:,0]-cc;s=np.sign(dd);o.shape_key_add(name='Basis');k=o.shape_key_add(name='shut');b=a.copy();b[:,0]-=s*(wd-.012)*np.exp(-np.maximum(0,np.abs(dd)-wd)/.45);k.data.foreach_set('co',b.ravel());k.value=0
    return out
def s01n(n):
    """we ride the tip of the cable"""
    valleyx(n,VPR,0,6.,light=dict(az=222,elev=36));w,yf,xc=hook_set(n);zs=np.linspace(-.3,4.8,60);XC=(zs,np.array([xc(z) for z in zs]));wd=.10;parts=split(w,XC,.50,wd);st=rows_(yf,xc,2.02,6,.24,.24);z0=1.52
    for o in parts:C.skey(o,'shut',[(1,0),(26,0),(40,.80),(n,.90)])
    fd=[(-1.15,-.30,.30),(-.92,-.46,.70),(-.66,-.52,1.02),(-.36,-.46,1.20),(-.12,-.14,1.62),(st[0][0][0]-.02,yf(*st[0][0])-.10,2.0)]
    s=C.Stitch(st[:2],fd,yf,.023,.17,.03);s.n.hide_render=True;keyval(s.o.data.materials[0],'sl',[(1,0),(n+1,.9)]);[(setattr(k,'value',0),k.keyframe_insert('value',frame=24+5*j),setattr(k,'value',1.),k.keyframe_insert('value',frame=33+5*j)) for j,k in enumerate(s.keys)]
    for j in(3,4):
        for a in st[j]:C.plate(a[0],yf(*a)-.015,a[1],.10)
    # the bolt on the right, the hole on the left
    bx,lx=xc(z0)+.27,xc(z0)-.24;by,ly=yf(bx,z0),yf(lx,z0-.06);C.plate(bx,by-.02,z0,.14);k=K();k.add(B.tube((0,0,0),(0,-.20,0),.030,n=18),PL('exs','#8d979e',.35,.6));k.add(B.tube((0,-.20,0),(0,-.235,0),.050,n=6),PL('nut','#c4ccd2',.3,.7));b=k.build('pin',True);b.location=(bx,by-.02,z0);b.data.set_sharp_from_angle(angle=.6);C.plate(lx,ly-.015,z0-.06,.12);x0=xc(z0);yo=by-.13;r=.056
    P=C.smooth([(xc(z0),3.0,z0),(x0,2.2,z0+.02),(x0+.01,1.4,z0-.02),(x0,.8,z0),(x0,.35,z0+.01),(x0+.02,.02,z0+.04),(x0+.10,yo-.05,z0+.07)]+[(bx+math.sin(a)*r,yo,z0+math.cos(a)*r) for a in np.linspace(-.5,3.5,8)]+[(x0+.06,yo-.05,z0-.075),(x0-.10,yo-.07,z0-.07),(lx+.03,ly-.13,z0-.062),(lx,ly-.05,z0-.06),(lx,ly+.15,z0-.06),(lx,ly+1.2,z0-.06)],8)
    cb=C.strand('ride',P,.023,C.strandm('ride',('#c85a0c','#f07a14','#ffb15e')));pa=np.array([tuple(q) for q in P]);u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pa,axis=0),axis=1))];U=lambda y:float(u[np.argmin(np.abs(pa[:80,1]-y))]);ur=u[7*8];ul=float(u[-9]);kf=[(1,U(1.55)),(13,U(.02)),(19,ur-.02),(28,ur+.36),(38,ul-.05),(44,ul+.5),(n+1,ul+.9)]
    nd=K();nd.add(B.lathe(0,0,[(.024,-.03),(.034,0),(.032,.10),(.02,.20),(.002,.29)],20),PL('needle','#e8edf0',.18,.85));nd=nd.build('tip',True);nd.rotation_mode='QUATERNION';m=cb.data.materials[0];at_=lambda q:V([float(np.interp(q,u,pa[:,c])) for c in range(3)])
    for f in range(1,n+2):q=float(herm([a for a,_ in kf],[[b] for _,b in kf],f)[0]);keyval(m,'front',[(f,q)],False);keyval(m,'sl',[(f,q)],False);a=at_(q);d=at_(q+.05)-a;nd.location=a;nd.rotation_quaternion=(d if d.length>1e-4 else V((0,1,0))).to_track_quat('Z','Y');nd.keyframe_insert('location',frame=f);nd.keyframe_insert('rotation_quaternion',frame=f)
    M.area((x0,2.3,z0+1.4),(x0,1.,z0),(.14,.14),5,(1,.74,.48));B.mesh('dark',*B.box(x0,3.7,-.3,1.4,.05,5.2),PL('voidm','#1a120b',1.));D.dust((x0,.25,z0-.1),30,36,18,.06,3,'#d8c09a',.16,(0,-.08),.6);D.chips((x0,.25,z0),(33,37),8,3,.03,1.2,C.rockm())
    def fn(p,i,L):
        g=L((-.50,-.50,1.12));p.set('hips',Rz(6));lean(p,3);Q=p.handq('R',V((.75,.2,.62)),V((.3,-.9,-.2)));q=g+V((0,0,.012*math.sin(i*.5)));p.arm('R',p.gripwr('R',q,Q),Q,V((-.8,.4,-.7)));p.curl('R',.92,thumb=.7);onrock(p,'L',L((-.06,yf(-.06,1.46)-.035,1.46)),(.25,.1,1));k=S01((i-34)/8);p.look(L((.3,.1,1.5)).lerp(L((-.15,-2.6,1.5)),k),.80);p.face(-.1,0,0,0,4+4*k)
    face(-.3,-2.2,1.0,(-.45,0,1.5),9);expr(man('prof',-.52,-.04,0,16,n,fn,amt=.2),[(1,.2),(34,.3),(44,1.05),(n,1.1)])
    fly(n,[(1,(x0+.0,2.10,z0+.13),(x0,1.2,z0+.0),22),(7,(x0+.01,1.30,z0+.13),(x0,.3,z0+.0),22),(13,(x0-.01,.42,z0+.13),(x0+.06,-.5,z0+.03),22),(17,(x0-.06,-.10,z0+.13),(bx,yo-.06,z0),22),(22,(x0-.20,-.62,z0+.10),(bx-.04,by-.05,z0),23),(29,(-.02,-1.15,1.58),(x0-.02,.1,1.49),26),(38,(-.10,-1.95,1.50),(-.08,.05,1.42),31),(n,(-.16,-2.62,1.44),(-.13,0,1.37),35)])
def clouds(pts,name='cloud'):
    """soft white puffs; pts=[(x,y,z,radius)]"""
    s=C.Sh('puffcl');l=s.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.30;f=C.N(s.nt,l.outputs['Facing']);p=s.pos();nn=s.noise(p,.05,5,.6);s.set(Base_Color='#c3d2e2',Roughness=1.,Emission_Color='#b9cbe0',Emission_Strength=.16,Alpha=((1.-f.ss(.0,.75))*nn.ss(.30,.62)*.44)*s.val('fade',1.));s.m.surface_render_method='BLENDED';s.done();o=B._hide(B.mesh('puffm',*B.ball(0,0,0,1,n=26,m=16),s.m,True))
    for x,y,z,r in pts:q=B.link(bpy.data.objects.new(name,o.data));q.location=(x,y,z);q.scale=(r*1.35,r,r*.62);q.visible_shadow=False
    return s.m
def s05n(n):
    """from the clouds, past the train, down to the river, and the arch stands over us"""
    R,b=valleyx(n,(0,0),0,0,'done',light=dict(az=208,elev=44),z=0.);t=C.train(R,10);key(t,1,loc=(28,0,DECK));key(t,n+1,loc=(150,0,DECK));D.linear(t);r=random.Random(4);cm=clouds([(r.uniform(-95,110),r.uniform(-85,55),r.uniform(425,478),r.uniform(20,36)) for i in range(4)]+[(r.uniform(-260,260),r.uniform(60,260),r.uniform(400,450),r.uniform(25,45)) for i in range(8)]);keyval(cm,'fade',[(1,1.),(5,.9),(13,0.),(n+1,0.)])
    fly(n,[(1,(34,-92,508),(22,8,372),22),(8,(30,-84,450),(24,2,362),22),(15,(25,-72,388),(36,0,360),21),(21,(20,-78,322),(20,2,345),20),(28,(12,-96,210),(6,0,318),18),(37,(6,-160,66),(1,0,268),17),(44,(4,-250,20),(0,0,242),17),(n,(3,-278,11),(0,0,238),17)],.3)
def s09n(n):
    """the tower shoots out of the river bed and stops short of the rails"""
    R,b=valleyx(n,(0,0),0,0,'done',light=dict(az=212,elev=40),z=0.);t=C.train(R,9);key(t,1,loc=(-120,0,DECK));key(t,n+1,loc=(110,0,DECK));D.linear(t);e=C.eiffel(.93);f1=at('s09n',21.44);X0,Y0=-8,-85
    hh=lambda i:S01((i-3)/(f1-3))**1.0*(1+.028*math.exp(-max(0,i-f1)/4)*math.sin(max(0,i-f1)*.9))
    for i in range(1,n+2):u=hh(i);w_=.35+.65*S01((i-2)/14);key(e,i,loc=(X0,Y0,1.5),sc=(w_,w_,max(.01,u)))
    mw=PL('dl2','#f6f3e6',.6,emit=.5);o=B.mesh('dl',*B.box(0,-88,DECK-.4,1,1.2,1.2),mw);[key(o,i,sc=(s_,1,1)) for i,s_ in((1,.01),(f1-3,.01),(f1+6,170),(n,170))]
    fly(n,[(1,(-46,-262,9),(X0,Y0,26),20),(9,(-48,-285,26),(X0,Y0,46),20),(int(f1*.5),(-50,-330,120),(X0,Y0,158),21),(int(f1*.8),(-50,-410,250),(-5,-60,238),22),(f1+2,(-46,-470,330),(-4,-20,243),23),(n,(-34,-492,350),(-3,0,240),23.5)],.3)
def s21n(n):
    """down the drill hole with the cable, and back out into the day"""
    valleyx(n,VPR,0,6.,light=dict(az=218,elev=38));hx,hz=.22,1.30;w=C.cliff(-1.6,2.8,-.3,4.8,.55,.021,14,edge=-1.05);yf=C.surf();C.ledge(-3.2,3.4,-4.,2.6,drop=lambda X,Y:np.maximum(-X-2.0,(Y-1.2)*1.0+(X>-1.1)*-9));ym=yf(hx,hz);f1,f2=at('s21n',44.36),at('s21n',45.10)
    import bmesh
    bm=bmesh.new();bm.from_mesh(w.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if math.hypot(v.co.x-hx,v.co.z-hz)<.115],context='VERTS');bm.to_mesh(w.data);bm.free();L_=10.5
    # the hole: a long tube through layers; the open cracks are wide dark slots that press shut
    nu,na=1300,128;u=np.linspace(0,1,nu)**1.15*L_;a=np.arange(na)*TAU/na;A,U_=np.meshgrid(a,u);R0=.125+.235*C.S(U_,.05,1.1);cr=[6.4];g=np.zeros_like(U_)
    for j,c in enumerate(cr):uu=U_-c-(.30+.1*(j%3))*np.cos(A-j*1.9)-.07*C.fb(np.cos(A)*1.5+j,np.sin(A)*1.5,o=4,s=j);g=np.maximum(g,1-C.S(np.abs(uu),.07,.16+.05*(j%2)))
    ro=.030*C.fb(np.cos(A)*1.6,np.sin(A)*1.6,U_*1.6,o=5,s=3)+.010*np.sin(U_*34+A*2)
    def tube_(k):rr=R0*(1+ro*2.2)+g*k*.45;return np.stack([hx+np.cos(A)*rr,ym-.03+U_,hz+np.sin(A)*rr],-1).reshape(-1,3).astype(np.float32)
    lay=np.array([.15,.85,.45,.05,.95,.35,.7,.2,.9,.5,.1,.8])[np.clip((U_+.25*np.cos(A)+.12*C.fb(np.cos(A),np.sin(A),U_,o=3,s=5)).astype(int)%12,0,11)]
    s=C.Sh('holem');p=s.pos();nn=s.noise(p,3.,7,.65);f3=s.noise(p,16,5,.6);tn=s.attr('tn');c=s.ramp(tn*.16+.24+nn*.34+f3*.12,(.15,'#7a4a22'),(.42,'#9c642a'),(.68,'#b8803c'),(.95,'#c99a58'));c=s.mix(s.attr('ck')*s.val('cl',1.),c,'#8f5d2c');s.set(Base_Color=c,Roughness=.85,Specular_IOR_Level=.3);s.bump(nn*.6+f3*.5,.9,.03);hm=s.done();keyval(hm,'cl',[(1,1.),(f1,1.),(f1+7,.12),(n+1,.12)]);F_=C.gridf(na,nu,True);o=C.fastmesh('hole',tube_(1.),F_[:,::-1],hm,True,dict(ck=C.S(g,.01,.14).ravel(),tn=lay.ravel()));o.shape_key_add(name='Basis');k=o.shape_key_add(name='shut');k.data.foreach_set('co',tube_(.03).ravel());C.skey(o,'shut',[(1,0),(f1,0),(f1+8,1.)]);B.mesh('end',*B.box(hx,ym+L_+.02,hz-1,2,.1,2),hm)
    # the cable runs along the floor of the hole, its head spreads and bites
    yt=lambda i:float(np.interp(i,[1,f1-2,f1,n+1],[1.9,L_-2.2,L_-1.9,L_-1.9]));cz=lambda y:hz-.02-.13*float(C.S(y,.1,1.4));pts=[(hx,ym-.75,hz+.0),(hx,ym-.3,hz)]+[(hx,ym+y,cz(y)) for y in np.linspace(.05,L_-1.9,60)];cb=C.strand('down',pts,.050,C.strandm('down',('#c85a0c','#f07a14','#ffb15e')));m=cb.data.materials[0];hd=empty('head');kk=K();kk.add(B.lathe(0,0,[(.060,-.04),(.085,0),(.085,.34),(.05,.50),(.004,.62)],22),PL('needle','#e8edf0',.18,.85));q=kk.build('hdm',True);q.data.set_sharp_from_angle(angle=.6);q.parent=hd;q.rotation_euler=(-math.pi/2,0,0);fins=[]
    for j in range(5):e=empty('fh');e.parent=hd;ang=j*TAU/5+.3;e.rotation_euler=(0,ang,0);h_=empty('fi');h_.parent=e;h_.location=(0,.10,.075);b=B.mesh('fin',*B.box(0,.17,-.012,.055,.34,.03),PL('exs','#8d979e',.35,.6));b.parent=h_;fins.append(h_)
    for i in range(1,n+2):
        y=yt(i);keyval(m,'front',[(i,y+.75)],False);keyval(m,'sl',[(i,y-.30*S01((i-f2)/6))],False);key(hd,i,loc=(hx,ym+y-.05,cz(y)));v_=S01((i-f1+1)/3)
        for h_ in fins:key(h_,i,rot=(.95*v_,0,0))
    D.dust((hx,ym+L_-1.8,hz-.1),f1,f1+3,18,.07,3,'#e3bb78',.22,(0,-.35),.5)
    d=bpy.data.lights.new('lampn','POINT');d.energy=2.6;d.color=(1,.84,.62);d.shadow_soft_size=.05;lp=B.link(bpy.data.objects.new('lampn',d));[key(lp,i,loc=(hx,ym+yt(i)-.75 if i<=f1+1 else ym+max(-3.,yt(i)-.75-(i-f1-1)*1.35),hz+.10)) for i in range(1,n+2)];d2=bpy.data.lights.new('lampm','POINT');d2.energy=2.2;d2.color=(1,.66,.34);d2.shadow_soft_size=.1;l2=B.link(bpy.data.objects.new('lampm',d2));l2.location=(hx,ym+L_-1.,hz+.1)
    C.plate(hx,ym-.06,hz,.30);pl=bpy.data.objects['plate'];pl.hide_render=False;key(pl,1,hide=True);key(pl,f2,hide=True);key(pl,f2+1,hide=False);jr,jp=C.stressjack(1.1);jr.location=(hx,ym-.13,hz)
    tl=sweep('tail',[(hx,ym-.25-.1*j,hz-.012*j**1.6) for j in range(8)],[.034]*8,PL('tailm','#e8741a',.4),10);key(tl,1,hide=True);key(tl,f2,hide=True);key(tl,f2+1,hide=False)
    for q in jr.children:key(q,1,hide=True);key(q,f2,hide=True);key(q,f2+1,hide=False)
    for i in range(1,n+2):key(jp,i,loc=(0,-.20*S01((i-f2-1)/9),0))
    def wk(p,i,L):
        u=S01((i-f2-6)/7);w_=.02*math.sin(i*.7);lean(p,7)
        for S_,g in(('L',V((hx-.11,ym-.33+w_,hz+.07))),('R',V((hx-.16,ym-.52+w_,hz-.05)))):x=1 if S_=='L' else -1;fist(p,S_,L(g),.55,(0,.1,1),(.8,.35,-.1),(x*.5,-.4,-1))
        p.look(L((hx,ym-.5,hz+.1)).lerp(L((.1,-3.4,1.5)),u),.85,72);p.face(0,0,0,4*u,5)
    expr(man('w1',hx-.72,ym-.58,0,58,n,wk),[(1,.2),(f2+6,.3),(n,1.15)])
    def pf(p,i,L):u=S01((i-f2-4)/8);p.look(L((hx,ym-.3,hz)).lerp(L((.1,-3.4,1.5)),u),.85);p.hang('R');onrock(p,'L',V((.30,-.1,1.0)),(0,-.3,1)) if 0 else p.hang('L');p.face(0,0,0,0,6)
    expr(man('prof',hx+.74,ym-.40,0,-20,n,pf),[(1,.3),(n,1.1)]);face(.1,-2.7,1.0,(.1,0,1.5),16)
    c0=lambda i,b:(hx+.0,ym+yt(i)-b,hz+.095);fly(n,[(1,(hx,ym+.35,hz+.055),(hx,ym+2.4,hz),17),(7,(hx,ym+yt(7)-1.45,hz+.10),(hx,ym+yt(7)+.5,hz-.02),17),(int(f1*.55),c0(int(f1*.55),1.2),(hx,ym+yt(int(f1*.55))+.6,hz-.03),17),(f1-2,c0(f1-2,1.0),(hx,ym+L_,hz-.05),17),(f1+4,(hx,ym+yt(n)-1.0,hz+.09),(hx,ym+L_,hz-.05),17),(f2,(hx,ym+1.9,hz+.05),(hx,ym+6.,hz),19),(f2+3,(hx,ym-.75,hz+.07),(hx,ym+1.,hz),22),(f2+9,(.20,-2.5,1.42),(.20,.3,1.26),31),(n,(.20,-3.15,1.47),(.20,.3,1.24),33)],.02)
def s26n(n):
    """one orbit: pieces fly in from both banks and lock in order, cables pull tight"""
    R,b=valleyx(n,(0,0),0,0,'arms',built=(28,28),deck=False,light=dict(az=222,elev=42),z=0.);C.ropeway(R);t0=lambda j:max(-30,1+int((j-13)*(n-12)/9.5));T_=8
    for i,o in b.p.items():
        L_=i<30;j=i if L_ else C.NP-1-i;me=o.data;v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);c=v.mean(0);me.vertices.foreach_set('co',(v-c).ravel());c=V(c);o.location=c
        if j<2:continue
        r=random.Random(i);f=t0(j)+(0 if L_ else 1);s=-1 if L_ else 1;off=V((s*r.uniform(120,170),r.uniform(-60,-10),r.uniform(70,130)));rt=V((r.uniform(-.7,.7),s*r.uniform(.5,1.2),r.uniform(-.8,.8)))
        for k in range(0,T_+1):u=k/T_;e=1-(1-u)**2.2;key(o,f-T_+k+4,loc=c+off*(1-e)+V((0,0,0)),rot=tuple(rt*(1-e)))
        key(o,1,sc=.001) if f-T_+4>1 else None;key(o,max(1,f-T_+3),sc=.001) if f-T_+4>1 else None;key(o,max(1,f-T_+5),sc=1.);key(o,f+4,sc=1.);key(o,f+5,sc=1.10);key(o,f+8,sc=1.)
    S_=Soup();zt=DECK+46
    for s in(-1,1):C.tower(S_,s*(FX+3),DECK-.4,zt,9,6,5,3.4,9.,1.2);S_.box(s*(FX+3),0,zt,5,8,2.4)
    o=S_.obj('pylon',[PL('pyl','#54687a',.5,.3)]);o.parent=b.root;m=PL('staym','#2f3c48',.45,.4)
    for s in(-1,1):
        for q,k in enumerate((7,13,19,26)):
            f=t0(k)+5;i=k if s<0 else C.NP-k
            for y in(-1,1):
                p=V(C.rn(i,1,y));tp=V((s*(FX+3),y*2.6,zt+1.2-q*1.1));bk=V((s*(FX+118+q*5),y*4.6,DECK-.4))
                for a_,b_ in((p,tp),(bk,tp)):
                    pth=lambda g:[tuple(a_.lerp(b_,t)+V((0,0,-g*4*t*(1-t)))) for t in np.linspace(0,1,22)];L_=(b_-a_).length;o=sweep('st',pth(L_*.13),[.42]*22,m,6);o2=sweep('st2',pth(0),[.42]*22,m,6);co=np.empty(len(o2.data.vertices)*3,np.float32);o2.data.vertices.foreach_get('co',co);bpy.data.objects.remove(o2);o.shape_key_add(name='Basis');kk=o.shape_key_add(name='tight');kk.data.foreach_set('co',co);C.skey(o,'tight',[(1,0),(f,0),(f+4,1.06),(f+6,.97),(f+8,1.)]);key(o,1,hide=True);key(o,max(2,f-2),hide=True);key(o,max(3,f-1),hide=False)
    ks=[]
    # starts close beside the left arm while pieces lock in front of us, then swings out until both arms meet
    A_,B_=V((-128,-205,262)),V((math.cos(math.radians(-58))*345,math.sin(math.radians(-58))*345,415));Ta,Tb=V((-112,0,282)),V((0,0,284))
    for f in np.linspace(1,n,9):g=(f-1)/(n-1);g=g*.2+.8*S01(g);p=A_.lerp(B_,g)+V((0,-95*4*g*(1-g)*.35,0));ks.append((f,tuple(p),tuple(Ta.lerp(Tb,min(1,g*1.15))),22-2.2*g))
    fly(n,ks,.3)
def s32n(n):
    """the last piece: time stops a hand's width before the end, we slip through the gap, and it locks"""
    fz,fe,fl=10,20,24;tw=lambda i:i if i<=fz else (fz+(i-fz)*.04 if i<=fe else fz+.4+(i-fe))
    z=C.ZCR+C.DEP/2-1.;R,b=valleyx(n,(0,-10,z)[:2],0,0,'arms',built=(29,29),deck=True,cables=True,light=dict(az=214,elev=44),z=z);s=.56;G=.70;HW_=.15;E=[]
    for q in(-1,1):o=C.segment(9.);o.scale=(s,)*3;E.append(o)
    S_=Soup();S_.box(0,1.55,-.62,7,1.3,.07);[S_.tube((x,2.15,-.6),(x,2.15,.5),.025,n=8) for x in np.arange(-3.4,3.5,.85)];[S_.tube((-3.4,2.15,q),(3.4,2.15,q),.02,n=8) for q in(-.05,.48)];S_.obj('plat',[M.wood('pk','#a57c4c')]);L_=2*G/s-.06;c=C.segment(L_);c.scale=(s,)*3
    zz=lambda i:.34+2.3*(1-i/fz)**1.5 if i<=fz else (.34-.006*(i-fz) if i<=fe else (.28*(1-((i-fe)/(fl-fe))**2) if i<=fl else .022*math.sin((i-fl)*1.7)*math.exp(-(i-fl)/2.5)));gp=lambda i:HW_*(1-S01((i-fe)/(fl-fe)))
    for i in range(1,n+2):
        key(c,i,loc=(0,0,zz(i)),rot=(0,.025*(1-S01((i-fe)/(fl-fe))),0));key(E[0],i,loc=(-(G+4.5*s+gp(i)),0,0));key(E[1],i,loc=(G+4.5*s+gp(i)*.5,0,0))
    # slings: tight under load, slack after the lock
    rg=L_*.3*s
    for e in(-1,1):
        t_=[tuple(V((e*rg,0,.62)).lerp(V((0,0,4.4)),t)) for t in np.linspace(0,1,26)];sl=[tuple(V((e*rg,0,.62)).lerp(V((0,0,3.7)),t)+V((e*.62*math.sin(math.pi*t)**1.2,-.10*math.sin(math.pi*t),-.10*math.sin(TAU*t)))) for t in np.linspace(0,1,26)];o=sweep('sl',t_,[.026]*26,PL('staym','#2f3c48',.45,.4),8);o2=sweep('sl2',sl,[.026]*26,None,8);co=np.empty(len(o2.data.vertices)*3,np.float32);o2.data.vertices.foreach_get('co',co);bpy.data.objects.remove(o2);o.shape_key_add(name='Basis');k=o.shape_key_add(name='slack');k.data.foreach_set('co',co);C.skey(o,'slack',[(1,0),(fl,0),(fl+4,1.15),(fl+7,.9),(n,1.)]);[key(o,i,loc=(0,0,zz(i))) for i in range(1,n+2)]
    for s_,i_,o in b.cab:key(o,1,hide=False);key(o,fl+5-1,hide=False)
    def wk(x0,ph):
        def fn(p,i,L):
            j=tw(i+1);u=S01((i+1-fl-ph)/5);w=abs(math.sin((i-fl)*.42+ph));lean(p,5*(1-u));p.loc+=V((0,0,-.03*w*u))
            for S_,x in H.SD:
                a=L((x0+x*.15,.66,.66+.05*math.sin(j*.5+x))) if abs(x0)>.6 else L((x0+x*.15,.74,1.0+.25*max(0,1-j/fz)));bq=V((x*(.34+.03*w),-.12,1.86+.10*w));q=a.lerp(bq,u);Q=p.handq(S_,V((-x*(1-.2*u),-.2,.2+.8*u)),V((-x*.1,-1+u*.7,.4+.5*u)));p.arm(S_,p.gripwr(S_,q,Q),Q,V((x*.9,.2,-.6)));p.curl(S_,.2+.7*u,thumb=.2+.4*u)
            p.look(L((-.3,-.1,.9+.9*max(0,1-j/fz))).lerp(L((x0*.4,-3,1.0)),u),.8);p.face(0,0,0,11*u*(.6+.4*w),6+6*u)
        return fn
    for k,x,ph in(('w1',-1.02,1),('w3',-.38,0),('ew',.40,1.5),('w4',1.02,2.5)):expr(man(k,x,1.16,-.55,0,n,wk(x,ph),amt=.1),[(1,.2),(fl,.4),(fl+5,1.3),(n,1.3)])
    # small things that hang in the air while time stands still
    r=random.Random(6);nb=K();nb.add(B.tube((0,0,-.02),(0,0,.02),.034,n=6),PL('nut','#c4ccd2',.3,.7));nb=B._hide(nb.build('nutp'));st=B.stones(3,4,C.rockm('rb',C.OCH3),.5)
    for k in range(34):
        o=B.link(bpy.data.objects.new('bit',nb.data if k%3==0 else r.choice(st).data));p0=V((r.uniform(-1.3,.9),r.uniform(-.95,.5),r.uniform(.7,2.1)));vx,vy=r.uniform(-.5,.5),r.uniform(-.7,.1);sc=1. if k%3==0 else r.uniform(.02,.055);a=r.uniform(0,6)
        for i in range(1,n+2):t=(tw(i)-2)/24;key(o,i,loc=p0+V((vx*t,vy*t,.5*t-3.2*t*t)),rot=(a+t*7,t*5,a*2+t*3),sc=sc if i<fl+6 else .001)
    for x in(-G-.05,G+.03):D.dust((x,-.35,.1),fl,fl+2,22,.07,int(40+x),'#f0e6d2',.24,(x*.25,-.28),1.1,(10,18))
    face(-.1,-2.9,1.3,(0,1.,1.),16,1.2);sx=-(G+.075);fly(n,[(1,(.10,-2.05,-1.75),(-.05,.05,1.0),20),(6,(-.12,-1.75,-1.45),(-.15,.0,.75),20),(fz,(-.52,-1.20,-.80),(-.66,-.05,.45),20),(13,(sx,-.74,-.34),(sx+.01,.5,.34),19),(16,(sx,-.46,.16),(sx+.02,.7,.62),18),(19,(sx+.02,-.44,.80),(sx+.14,1.1,.92),19),(22,(-.52,-.95,1.22),(-.32,1.1,.92),22),(27,(-.22,-2.1,1.36),(-.08,.6,.88),27),(n,(.0,-3.15,1.28),(.0,.35,.88),31)],.01)
#MAIN
if __name__=='__main__':
    a=B.args();mode=a[0]
    for s in a[1:]:
        s,_,fx=s.partition('@')
        t=time.time();B.reset(3);n=N(s)
        try:
            globals()[s](n);D.air();B.setup((8 if mode=='draft' else 20) if mode!='film' else 12,blur=mode=='film')
            if mode!='film':
                for i,k in ([(x,int(x)) for x in fx.split(',')] if fx else [(0,max(1,int(n*.10))),(1,int(n*.93))]):t1=time.time();B.still(f'c-{s}-{i}' if not fx else f'cm-{s}-{i}',k,28 if mode=='draft' else 45);print('FRAME',s,k,'of',n,round(time.time()-t1,1),'s',flush=True)
            else:B.film(DIR+'/'+s,1,n)
            print('SHOT',s,n,'frames',round(time.time()-t,1),'s',flush=True)
        except Exception as e:
            import traceback;traceback.print_exc();print('FAILED',s,e,flush=True)
