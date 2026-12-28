"""Ramappa temple: floating bricks on a bed of sand. Blender -b --factory-startup -P ramappa_film.py -- still|film <shot> [<shot> ...]
Shot times are raw narration seconds (first word of each picture, episodes/telangana-03-ramappa/words.txt); the film runs at TEMPO."""
import sys,os,math,random,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,people as H,dholavira as D,temple as Tm,ramappa as R
from lib import V
from mathutils import Matrix
from ramappa import K,Sh,N as Nd,keyval,fb,key,act,lean,reach,local,kneel,squat,both,hold,Rx,Ry,Rz,S01,TAU,P3,h
TEMPO=1.12;FPS=24
T=[('s01',0),('s02',2.08),('s03',4.56),('s04',7.68),('s05',9.44),('s06',13.28),('s07',16.12),('s08',18.68),('s09',20.96),('s10',23.04),('s11',25.08),('s12',26.68),('s13',28.48),('s14',30.08),('s15',32.40),('s16',34.52),('s17',36.24),('s18',38.96),('s19',41.12),('s20',44.693),('s21',46.48),('s22',48.72),('s23',50.32),('s24',52.40),('s25',55.12),('s26',56.80),('s27',58.68),('s28',61.76),('s29',63.28),('s30',66.16),('s31',69.56),('s32',72.16),('s33',75.40),('s34',78.28),('s35',81.84),('s36',83.88),('s37',87.04),('s38',88.88),('s39',92.08),('s40',94.08),('end',97.6)]
F={a:(round(t/TEMPO*FPS),round(T[i+1][1]/TEMPO*FPS)) for i,(a,t) in enumerate(T[:-1])}
N=lambda s:F[s][1]-F[s][0]
RAW=dict(T)
def at(s,raw):return max(1,min(N(s),int((raw-RAW[s])/TEMPO*FPS)+1))          # frame inside shot s of a raw narration time
def cam(lens,fstop=None):c=B.cam(lens,fstop);c.data.clip_end=6000;c.data.clip_start=.03;return c
def go(c,n,*k,e=B.ease):B.move(c,list(k),1,n,e)
def man(kind,x,y,z,rz,n,fn=None,**k):
    """a person whose act fn(p,i,L) works in world metres: L(world point) -> the person's own space"""
    P=R.folk(kind,(x,y,z),rz,**k)
    if fn:L=local(x,y,z,rz,P.h);act(P,1,n,lambda p,i,m,T_:fn(p,i,L),.45)
    return P
def look(p,L,w,k=.8):p.look(L(w),k)
def follow(o,fn,n):
    """fn(frame)->(loc, rot euler)"""
    for f in range(1,n+1):key(o,f,loc=fn(f)[0],rot=fn(f)[1])
def inst(o,loc,rz=0,s=1.,name='i'):
    q=B.link(bpy.data.objects.new(name,o.data));q.location=loc;q.rotation_euler=(0,0,math.radians(rz));q.scale=(s,)*3;return q
def clear(*pts,r=1.6):
    for o in bpy.data.objects:
        if o.name.startswith(('grass','pebbles')) and any(math.hypot(o.location.x-x,o.location.y-y)<r for x,y in pts):o.hide_render=True
def world(era='new',cx=0,cy=-30,near=26,light={},tem=True,parts=None,tiers=6,**k):
    R.day(**light);R.land(era,cx,cy,near,**k);return R.temple(parts,tiers) if tem else {}
def grip(p,S_,t,curl=.35,thumb=(0,0,1),fing=None,out=.0):
    """a hand laid on the side of a thing at t, palm inward"""
    x=1 if S_=='L' else -1;Q=p.handq(S_,V(thumb),V(fing or (-x*.35,-1.,0)));p.arm(S_,p.gripwr(S_,V(t),Q),Q,V((x*.8,.5,-.5)));p.curl(S_,curl,thumb=.2,spread=2)
def palm(p,S_,t,fing=(0,-1,-.1),up=False,curl=.12):
    """the flat hand on top of (or, up=True, under) the point t: the palm looks down (up)"""
    x=1 if S_=='L' else -1;s=-1 if up else 1;Q=p.handq(S_,V((-x*s,0,0)),V(fing));p.arm(S_,p.gripwr(S_,V(t),Q),Q,V((x*.8,.6,-.4)));p.curl(S_,curl,thumb=.1,spread=3)
def visitors(k,pts,n,anim=('stand','talk','walk'),seed=3,face=None):H.crowd(k,('wa','mb2','en2x','wb'),pts,list(anim),seed,1,n,face)
D.LOOKS.update(mb2=('villager_man',dict(turban='#f4efe2',dhoti='#f1ead8',sash='#1f7a52',shawl='#e8a51c',skin='#8a5638')),en2x=('villager_man',dict(turban='#e8a51c',dhoti='#e6d8b4',sash='#d2571f',shawl='#f1ead8',skin='#7a4a30')))
D.SEED.update(mb2=1,en2x=2)
OLD=('ma','mb','mc','md')
# ================= the tank: two bricks in clear water =================
TX,TY=-15.,-58.;TZ=.62
def tankset(n):
    e,l=R.tank(1.06,.50,.56,.43);e.location=(TX,TY,TZ);k=R.plinth(TX,TY,1.30,.76,TZ);clear((TX,TY),(TX,TY-2),r=1.5);D.run(B._M['tsurf'],n,1.);return TZ+l
def float_z(t,zs,z0,s=1.):
    """height of the middle of the light brick t seconds after it is let go at z0: falls, dips under, bobs, then lies with a finger's breadth above the water"""
    ze=zs-R.BH*s/2+R.BH*s*.13;tf=math.sqrt(2*max(.001,z0-ze)/9.81)
    if t<0:return z0
    if t<tf:return z0-4.905*t*t
    q=t-tf;return ze-.115*math.exp(-q*4.2)*math.sin(q*8.5)*1.25
def s01(n):
    world(cx=TX,cy=TY,near=16);zs=tankset(n);A=lambda f:V((TX-.30,TY-.02,zs+.42+.03*math.sin(f*.12)));lb=R.lightbrick();rb=R.redbrick()
    a=lambda f:V((TX+.27,TY-.02,zs+.30));b0=lambda f:V((TX-.27,TY-.05,zs+.30)).lerp(V((TX-.34,TY-.22,zs+.60)),S01((f-4)/16))
    follow(lb,lambda f:(b0(f),(.25*S01((f-4)/16),.18*math.sin(f*.13),math.pi/2+.55*S01((f-4)/16)+.2*math.sin(f*.13))),n);follow(rb,lambda f:(a(f),(0,0,math.pi/2)),n)
    def fn(p,i,L):lean(p,5);q=L(b0(i+1));w=L(a(i+1));grip(p,'R',q+V((-.075,0,0)),.45);grip(p,'L',w+V((.075,0,0)),.45);look(p,L,(TX-.2,TY-3.2,1.5),.75);p.face(0,0,0,4+4*math.sin(i*.5),7)
    man('sc',TX+.02,TY+.50,0,-2,n,fn);c=cam(34);go(c,n,(0,(TX-.85,TY-2.75,1.36),(TX+.22,TY,1.56)),(1,(TX-.65,TY-2.35,1.40),(TX+.16,TY,1.58)))
def s02(n):
    world(cx=TX,cy=TY,near=16);zs=tankset(n);f0=at('s02',2.5);lb=R.lightbrick();rb=R.redbrick();ZA,ZB=V((TX-.27,TY-.04,zs+.24)),V((TX+.27,TY-.04,zs+.24));fl=lambda f:TZ+.02+R.BH/2
    def lp(f):t=(f-f0)/24;q=max(0,t-.2);return (V((ZA.x,ZA.y,float_z(t,zs,ZA.z))),(.10*math.exp(-q*1.5)*math.sin(q*7),.13*math.exp(-q*1.2)*math.sin(q*6+1)*(t>.2),math.radians(12)+.1*q))
    def rp(f):
        t=(f-f0)/24;tf=math.sqrt(2*.24/9.81);z=ZB.z if t<0 else ZB.z-4.905*t*t if t<tf else max(TZ+.02+R.BH/2,zs-(t-tf)*.95);return (V((ZB.x+.02*max(0,t),ZB.y,z)),(0,.25*S01((t-tf)*3)*(z>TZ+.03+R.BH/2),math.radians(-10)))
    follow(lb,lp,n);follow(rb,rp,n);keyval(B._M['spongy'],'wet',[(1,0),(f0+3,0),(f0+9,1),(n+1,1)])
    for x,s in((ZA.x,1),(ZB.x,2)):D.spray((x,ZA.y,zs+.01),n,.0065,34,(0,0,1.7),1.,f0+4,s,life=13)
    R.bubbles(lambda f:rp(f)[0],n,f0+6,n-4,zs-.004,2,3,.007,.55,3);R.bubbles(lambda f:lp(f)[0],n,f0+6,f0+16,zs-.004,2,4,.006,.5,2)
    def fn(p,i,L):
        k=S01((i+1-f0)/7);lean(p,7)
        for S_,q,x in(('R',ZA,-1),('L',ZB,1)):grip(p,S_,L(q+V((x*.075+x*.06*k,0,.07*k))),.45-.35*k)
        look(p,L,(TX-.15+.1*math.sin(i*.1),TY-.25,zs-.1),.8);p.face(0,0,0,3+6*S01((i-f0-10)/8),8*S01((i-f0-10)/8))
    man('sc',TX+.0,TY+.50,0,0,n,fn);c=cam(30);go(c,n,(0,(TX-.10,TY-2.05,zs+.30),(TX,TY,zs+.10)),(1,(TX+.06,TY-1.75,zs+.16),(TX,TY,zs+.03)))
# ================= the cut-away =================
YC=-5.1
def cutworld(n,light={},near=40,y=YC,cut=True,**k):
    R.day(**light);R.land('new',0,0,near,ycut=y,hole=lambda a,b:(np.abs(a)<20.2)&(b<22.2),trees=1.);t=R.temple(**k);R.cutall(y);o=R.cutground(y);strata();return t,o
def strata():
    """layers in the deep clay, so the lower half of the picture is ground and not a blank"""
    m=B._M['clay'];nt=m.node_tree;b=nt.nodes['Principled BSDF'];src=b.inputs['Base Color'].links[0].from_socket;s=Sh.__new__(Sh);s.m,s.nt,s.b,s.name=m,nt,b,'clay';p=s.pos();x,y,z=s.xyz(p);w=s.noise(s.vec(x*.06,y,z*.05),1.,5,.55);q=z+(w-.5)*5.;c=s.ramp(q*(-1/40.),(0.,'#ffffff'),(.09,'#ecd8c8'),(.10,'#b0927f'),(.22,'#d4b6a2'),(.235,'#93847e'),(.42,'#bba89c'),(.44,'#857879'),(1.,'#4a4044'));m2=s.mix(.7,src,c,'MULTIPLY');nt.links.new(m2,b.inputs['Base Color'])
def s03(n):
    cutworld(n,dict(az=200,elev=46));H.crowd(6,('wa','mb2','wb'),[(-9,-3.6,2),(-11.6,-2.6,2),(9.4,-3.8,2),(12,-2.4,2),(-14.5,-1.5,2),(15,-2,2)],['stand','talk'],4,1,n,(0,-60,0));c=cam(26);go(c,n,(0,(-3,-29,11.5),(-2,0,11)),(.6,(-9,-43.5,3.8),(-7.6,0,7.2)),(1,(-9.8,-43,2.4),(-8.2,0,6.6)))
def s04(n):
    world(cx=TX,cy=TY,near=16);zs=tankset(n);lb=R.lightbrick();ze=zs-R.BH/2+R.BH*.13;f1=int(n*.42);B._M['spongy'].node_tree.nodes['wet'].outputs[0].default_value=1.
    def z(f):
        if f<=f1:return ze-.17*S01((f-2)/(f1-6))
        q=(f-f1)/24;return ze-.17*math.exp(-q*4.2)*math.cos(q*10.)
    lp=lambda f:(V((TX-.02,TY-.05,z(f))),(.03*math.sin(f*.5),.05*math.sin(f*.4)*(f>f1),math.radians(8)));follow(lb,lp,n);R.bubbles(lambda f:lp(f)[0]+V((0,-.06,.03)),n,1,n-3,zs-.004,1,5,.0052,.5,4)
    def fn(p,i,L):
        k=S01((i-f1-1)/7);lean(p,14,.02);palm(p,'R',L(V((TX-.03,TY-.03,z(i+1)+.052+.16*k))),(-.1,-1,-.12*(1-k)));grip(p,'L',L(V((TX+.52,TY+.24,TZ+.57))),.6,(-1,0,0),(0,-1,-.6));look(p,L,(TX,TY-.1,zs-.1),.8);p.face(0,0,0,2+5*k,6*k)
    man('sc',TX+.12,TY+.50,0,-4,n,fn);D.spray((TX,TY-.05,zs+.01),n,.008,26,(0,0,1.1),1.,f1+3,4,life=11);c=cam(36,5.6);go(c,n,(0,(TX-.30,TY-1.50,zs+.20),(TX,TY,zs+.09)),(1,(TX-.20,TY-1.30,zs+.12),(TX,TY,zs+.05)))
def s05(n):
    X,Y=-10.,-50.;world(cx=X,cy=Y,near=16);clear((X,Y),r=2.6);f0=at('s05',10.3);R.sandhill(X,Y+.1,2.1,.30,[(X+.10,Y,.62,.22,.10)],[(1,0),(f0-3,0),(f0+24,1),(n,1)]);st=R.slab(0,0,0,.80,.60,.80,5,B.ground('gran',('#54494a','#8a7a78','#b5a5a0'),1.6,.5,.03));z0=.70
    def pos(f):k=S01((f-f0)/26);d=1-math.exp(-max(0,f-f0)/16);return V((X+.06*k,Y,.29-.17*d)),(0,math.radians(20)*k+.01*math.sin(f*.8)*(f>f0)*(1-k),.15)
    follow(st,pos,n);R.grains('gs',lambda f:(X+.62,Y-.32,.42),n,5,(.5,-.4,.5),.07,.010,.30,f0+2,f0+30,2)
    def fn(p,i,L):
        k=S01((i-f0)/8);lean(p,5-9*k,0);t=pos(i+1)[0]
        for S_,x in H.SD:grip(p,S_,L(V((X-.42,Y+.02+x*-.22,z0+.22))).lerp(V((x*.34,-.30,1.18)),k),.25,(0,0,1),(-x*.2,-1,.5))
        look(p,L,(X+.1,Y-.6,.7),.8 if i<n*.62 else .3);p.face(0,0,0,9*k,9*k)
    man('en',X-.95,Y+.22,.27,42,n,fn);man('sc',X+1.40,Y+.55,.12,-30,n,lambda p,i,L:(look(p,L,V((X,Y-.8,.7)).lerp(V((X-1.5,Y+.2,3.4)),S01((i-n*.62)/9)),.75),p.face(0,0,0,4,5)))
    c=cam(27);go(c,n,(0,(X-.35,Y-4.1,1.35),(X+.1,Y,1.35)),(.45,(X-.25,Y-3.9,1.30),(X+.15,Y,1.30)),(1,(X+.2,Y-5.0,1.25),(X+.55,Y,2.35)))
def s06(n):
    world(cy=-34,near=24,light=dict(az=222,elev=44));H.crowd(12,('wa','mb2','wb','en2x'),[[(-1.,-46-i*1.6,0),(-.6,-24+i,0)] for i in range(4)]+[(-3-i*1.3,-25-.7*(i%3),0) for i in range(4)]+[(6+i*1.4,-16,2) for i in range(4)],['walk','stand','talk'],5,1,n,(0,-60,0));man('wa',-14.2,-29.5,h(-14,-29),-18,n,None,anim='walk',f=(1,n),kw=dict(path=[(-14.0,-29.6,0),(-12.6,-32.2,0)]));man('mb2',-12.4,-28.8,h(-12,-29),0,n,None,anim='walk',f=(1,n),kw=dict(path=[(-12.9,-29.0,0),(-11.4,-31.4,0)]));c=cam(33);go(c,n,(0,(-30,-36,2.6),(-2.5,-1,7.2)),(1,(-15.5,-41,3.6),(-2.0,-1,6.8)))
def s07(n):
    w=world(cy=-24,near=12,light=dict(az=196,elev=40),trees=.6);su=[o for o in bpy.data.objects if o.name=='sun'][0]
    for f,a,e in((1,-150,24),(n,-206,44)):a,e=math.radians(a),math.radians(e);su.rotation_mode='QUATERNION';su.rotation_quaternion=V((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))).to_track_quat('Z','Y');su.keyframe_insert('rotation_quaternion',frame=f)
    man('wa',-4.3,-17.0,2.,-34,n,lambda p,i,L:(look(p,L,(-3.2,-19.5,5.2),.8*S01((i+6)/12)),p.face(0,0,6,3,7)));c=cam(25);go(c,n,(0,(-5.6,-20.9,3.1),(-2.6,-14,5.1)),(1,(-4.6,-21.4,3.3),(-3.0,-14,5.2)))
# ================= step one: the pit and the sand =================
PX,PY=20.2,22.2
def pitworld(n,lvl=-3.,light={},cx=0,cy=-20,near=26,wall=0,sand=False,trees=1.):
    """the whole pit, 40 x 44 m and 3 m deep, on the empty site; lvl = floor, or the top of the sand"""
    R.day(**light);R.land('old',cx,cy,near,hole=lambda a,b:(np.abs(a)<PX)&(np.abs(b)<PY),trees=trees);c=R.claym();B.mesh('pw',[(-PX,-PY,-3.2),(PX,-PY,-3.2),(PX,PY,-3.2),(-PX,PY,-3.2),(-PX,-PY,.02),(PX,-PY,.02),(PX,PY,.02),(-PX,PY,.02)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c)
    g=np.linspace(-1,1,150);X,Y=np.meshgrid(g*PX,g*PY);return D.fastmesh('floor',np.stack([X,Y,lvl+(.05 if sand else .10)*fb(X*.8,Y*.8,o=4,s=3)],-1).reshape(-1,3),D.gridf(150,150),R.sandm() if sand else c,True)
def s08(n):
    R.day(az=214,elev=46);R.land('old',0,-24,20);p=[(x,y,.06) for x,y in R.STAR];p.append(p[0]);q=[]
    for a,b in zip(p,p[1:]):q+=[tuple(V(a).lerp(V(b),t)) for t in np.linspace(0,1,10)[:-1]]
    o=D.sweep('line',q,.045,R.flat('lime','#fbf4e2',.75),6);pg=R.wood()
    for x,y in R.STAR:B.mesh('peg',*B.tube((x,y,-.1),(x,y,.55),.045,.05,8),pg)
    y=-23.4
    for i,(k,x,r_) in enumerate((('ma',-1.12,20),('mb',1.18,-22))):
        P=R.folk(k,(x,y+.3*i,0),r_);hits=H.dig(P,1-6-9*i,n+4,(0,-.78,0),30);w=V((x+.78*math.sin(math.radians(r_)),y+.3*i-.78*math.cos(math.radians(r_)),.02));[inst(s,w+V((.25*math.sin(j*2.4),.2*math.cos(j*2.4),0)),j*50,.18+.05*(j%3)) for j,s in enumerate(B.stones(3,4+i,R.claym(),.6)*3)];D.chips(tuple(w),[f for f in hits if 1<f<n],10,3+i,.05,1.6,R.claym(),(0,-.6,0))
    man('mas',.05,-21.7,0,2,n,lambda p,i,L:(reach(p,'R',V((-.42,-.44,1.02+.05*math.sin(i*.2))),(0,.2,1),(-.3,-1,-.5),.15),look(p,L,(-.8,-25,.6),.6),p.face(0,0,0,5+5*math.sin(i*.6),4)))
    H.crowd(10,OLD,[(R.STAR[i][0]*.96,R.STAR[i][1]*.96,0) for i in range(3,20,2)][:10],['dig','stand'],4,1,n,(0,-60,0));c=cam(28);go(c,n,(0,(-.5,-28.6,2.2),(.05,-20,.75)),(1,(.35,-28.0,2.5),(.05,-20,.45)))
def s09(n):
    f0=pitworld(n,-.55,cy=-24,near=20,light=dict(az=208));x,y=.05,-19.6;z=-.55;m=R.wetclay();r=random.Random(3)
    for i in range(16):q=R.lump('cl%d'%i,.22+.12*r.random(),m,i,(1.2,1,.6));a=r.uniform(0,TAU);q.location=(x+math.cos(a)*r.uniform(.75,1.5),y-.2+math.sin(a)*r.uniform(.6,1.2),z+.03)
    A=lambda f:.075+.15*S01((f-n*.22)/(n*.55));C=V((x,y-.50,z+.66));a,b=R.lump('la',.085,m,5),R.lump('lb',.08,m,9);st=[B.mesh('str',*B.lathe(0,0,[(.052,-.5),(.030,-.36),(.016,-.12),(.013,.08),(.018,.22),(.034,.38),(.055,.5)],12),m,True) for _ in range(5)]
    for f in range(1,n+1):
        d=A(f);key(a,f,loc=C+V((-d,0,0)),rot=(f*.01,.2,0));key(b,f,loc=C+V((d,0,.02)),rot=(0,-.2,f*.01))
        for j,q in enumerate(st):w=max(.34,(1.35-d*3.4)*(1-.12*j));key(q,f,loc=C+V((0,.03*math.sin(j*2.5),.05*math.cos(j*2.5)-.25*max(0,d-.1)*(.3+j*.12))),rot=(0,math.pi/2,0),sc=(w,w,2*d*.96))
    def fn(p,i,L):
        kneel(p,16);d=A(i+1)
        for S_,s in(('R',-1),('L',1)):grip(p,S_,L(C+V((s*(d+.045),.02,0))),.62,(0,-.35,1))
        look(p,L,C+V((0,-.5,.2)),.62);p.face(0,0,0,4,5)
    man('mb',x,y,z,0,n,fn);P=R.folk('md',(x+1.9,y+2.2,z),-24);H.dig(P,-8,n+4,(0,-.78,0),32);c=cam(33,5.6);go(c,n,(0,(x-.45,y-2.75,z+1.20),(x+.02,y-.2,z+.74)),(1,(x-.25,y-2.2,z+1.18),(x+.02,y-.2,z+.80)))
def s10(n):
    y=-20.;R.day(az=205,elev=50);R.land('new',0,-18,18,ycut=y,hole=lambda a,b:(np.abs(a)<4.2)&(b<-16.4),trees=1.);R.claym();B.mesh('cf',[(-30,y,-14),(30,y,-14),(30,y,-1.7),(-30,y,-1.7),(-30,y,-1.7),(-4.2,y,-1.7),(-4.2,y,0),(-30,y,0),(4.2,y,-1.7),(30,y,-1.7),(30,y,0),(4.2,y,0)],[(0,1,2,3),(4,5,6,7),(8,9,10,11)],B._M['clay']);strata();cm=R.claym('softc',('#3a2219','#6a4130','#97644a'),.42)
    g=np.linspace(-4.2,4.2,85);yy=np.linspace(y,-16.4,20);X,Y=np.meshgrid(g,yy);S0=.10*np.exp(-((X-.6)/2.)**2);S1=-.62*np.exp(-((X-1.05)/1.15)**2)-.05;nx=85;top=lambda S_:np.stack([X,Y,S_+.02*fb(X*3,Y*3,o=3,s=2)],-1).reshape(-1,3)
    v=np.concatenate([top(S0),np.stack([g,0*g+y,0*g-1.75],-1)]);f=np.concatenate([D.gridf(85,20),np.array([(1700+i,1701+i,i+1,i) for i in range(84)])]);o=D.fastmesh('soft',v,f,cm,True);v2=np.concatenate([top(S1),v[1700:]]);o.shape_key_add(name='a');k=o.shape_key_add(name='b');k.data.foreach_set('co',v2.astype(np.float32).ravel());k.value=0;k.keyframe_insert('value',frame=int(n*.28));k.value=1;k.keyframe_insert('value',frame=int(n*.86))
    e=B.link(bpy.data.objects.new('w',None));r=random.Random(2);e.location=(-.35,y+.55,.06);m=D.ashm('wst',R.RED)
    for j in range(7):
        xx=-.05-(j%2)*.22
        while xx<1.9:q=D.rbox(xx+.22,0,j*.24,.42,.40,.225,j*9+int(xx*7),.008,m);q.parent=e;xx+=.44
    for f,a,z in((1,0,.06),(int(n*.30),0,.06),(int(n*.86),13,-.12),(n,13.6,-.13)):key(e,f,loc=(-.35,y+.55,z),rot=(0,math.radians(a),0))
    for i,(x,w,d) in enumerate(((-.62,.045,.85),(2.55,.05,1.0),(3.3,.035,.6))):
        q=B.mesh('crk',[(x-w,y-.012,-.05),(x+w,y-.012,-.05),(x+w*.6+.05,y-.012,-d*.45),(x+.03,y-.012,-d),(x-w*.6+.05,y-.012,-d*.5)],[(0,4,3,2,1)],R.flat('crkm','#140b08',1.));[key(q,f_,sc=(s_,1,s_)) for f_,s_ in((1,.001),(int(n*.45),.001),(int(n*.85),1.))]
    D.rain(0,y+1,-.6,5.5,None,n,2600,8,9.5,.0035,.34,(-.6,.2),[(1,1),(int(n*.34),1),(int(n*.46),.001)],2)
    man('mc',-1.55,y+.75,.03,28,n,lambda p,i,L:(look(p,L,(.6,y-.6,.9),.8),lean(p,5*S01((i-n*.4)/8)),[reach(p,S_,V((x*(.26+.10*S01((i-n*.45)/9)),-.30,.98+.26*S01((i-n*.45)/9))),(-x*.4,-.1,1),(x*.3,-1,.3),.15) for S_,x in H.SD],p.face(0,0,0,8*S01((i-n*.45)/8),8*S01((i-n*.45)/8))));c=cam(29);go(c,n,(0,(-.6,y-6.2,1.3),(.1,y,.35)),(1,(-.2,y-5.6,1.1),(.2,y,.35)))
def carriers(n,k,x0,x1,y,z,seed=5,anim='carry',kinds=OLD+('wa','wb')):
    B._M['cutstone']=R.sandm() if anim=='carry' else B.cutstone();H.crowd(k,kinds,[[(x0,y+i*.9,z),(x1,y+.4+i*.9,z)] if i%2 else [(x1,y+i*.9,z),(x0,y+.4+i*.9,z)] for i in range(k)],['carry'],seed,1,n)
def s11(n):
    pitworld(n,-3.,cy=-10,near=30,light=dict(az=210,elev=56));B._M['cutstone']=R.claym();z=-2.97;y=-14.5
    for k,x,yy,r_,o in(('mc',-1.35,y,26,0),('md',1.25,y+.5,-20,13),('ma',-.1,y+3.6,8,20)):P=R.folk(k,(x,yy,z),r_);hits=H.dig(P,1-o,n+4,(0,-.78,0),32);w=(x+.78*math.sin(math.radians(r_)),yy-.78*math.cos(math.radians(r_)),z+.03);D.chips(w,[f for f in hits if 1<f<n],14,int(o)+2,.07,2.2,R.claym(),(0,-.5,0));q=R.lump('lp%d'%o,.42,R.claym(),o,(1.3,1,.45));q.location=(w[0]+.7,w[1]+.4,z)
    H.crowd(8,OLD+('wa','wb'),[[(-16+i*3.4,6-i*.6,z),(12+i,8-i,z)] for i in range(5)]+[(-12,-4,z),(8,-3,z),(13,2,z)],['carry','dig'],4,1,n);H.crowd(7,OLD+('wa',),[[(-18,22.9+i*.5,.05),(18,23+i*.5,.05)] for i in range(7)],['carry'],7,1,n);r=random.Random(6);cs=B.stones(5,3,R.claym(),.6);[inst(cs[i%5],(r.uniform(-1.6,1.6),y-r.uniform(1.2,3.),z),i*40,r.uniform(.08,.34)) for i in range(46)];b,s_=R.basket();s_.data.materials[0]=R.claym();b.location=(.55,y-1.75,z);b.rotation_euler=(.1,0,.4);c=cam(27);go(c,n,(0,(-.7,y-4.7,-1.05),(.0,y+1,-2.05)),(1,(.30,y-4.2,-1.25),(.05,y+1,-2.15)))
def s12(n):
    pitworld(n,-1.7,cy=-10,near=30,sand=True,light=dict(az=212,elev=52));z=-1.68;y=-14.
    for i,(k,x,yy,rz,f0) in enumerate((('mb',-.92,y,14,-4),('wa',1.02,y+.35,-14,int(n*.30)))):
        a=math.radians(rz);fw=V((math.sin(a),-math.cos(a),0));b,s=R.basket();O=V((x,yy,z));C=lambda f,O=O,fw=fw,f0=f0:O+fw*.46+V((0,0,1.02+.10*S01((f-f0)/10)));tl=lambda f,f0=f0:math.radians(112)*S01((f-f0-4)/14);b.rotation_mode='XYZ';
        for f in range(1,n+1):key(b,f,loc=C(f)-V((0,0,.10)),rot=(tl(f),0,a));key(s,f,sc=max(.02,1-S01((f-f0-8)/22)))
        def fn(p,i_,L,O=O,fw=fw,C=C,tl=tl,a=a):
            f=i_+1;t=tl(f);lean(p,6+10*t/2);sd=V((math.cos(a),math.sin(a),0));up=V((0,0,1))*math.cos(t)*.07+fw*math.sin(t)*.07
            for S_,x_ in H.SD:grip(p,S_,L(C(f)+sd*x_*.215+up),.55,(0,-math.sin(t)*.6,1))
            look(p,L,C(f)+fw*.6-V((0,0,.6)),.6);p.face(0,0,0,3,3)
        man(k,x,yy,z,rz,n,fn);e=O+fw*.80;R.stream('sd%d'%i,tuple(O+fw*.70+V((0,0,.98))),tuple(e+V((0,0,.12))),.10,.075,n,(f0+9,f0+36),seed=i+1);q=R.pile('pp%d'%i,[(1,.45,.12),(max(2,f0+14),.45,.12),(f0+40,.72,.36),(max(f0+41,n+1),.74,.37)],n);q.location=e+V((0,0,-.02));R.grains('gr%d'%i,lambda f,e=e:e+V((0,0,.55)),n,5,(0,-.1,-1.),.07,.008,.5,max(1,f0+12),min(n,f0+38),i+4)
    B._M['cutstone']=R.sandm();H.crowd(9,OLD+('wb',),[[(-14+i*2,-6+i*1.6,z),(15-i,-5+i*1.6,z)] for i in range(9)],['carry'],6,1,n);c=cam(27);go(c,n,(0,(-.7,y-4.5,z+2.0),(.05,y,z+.92)),(1,(.3,y-3.8,z+1.7),(.05,y,z+.88)))
def wallring(n,f0,f1,keys=True):
    """the stone border: courses rise one after the other, all four sides"""
    m=B.ground('wallst',('#74402f','#a8644c','#d29a7e'),1.2,.5,.03);nz=6;out=[]
    for j in range(nz):
        r=random.Random(j);P=[]
        for sx in(0,1):
            for sg in(-1,1):
                W=PY if sx==0 else PX;t=-W
                while t<W:
                    L=min(r.uniform(1.6,2.6),W-t+.01);c=t+L/2;t+=L;P.append(Tm.cb(sg*(PX-.55),c,-3+j*.52,1.1,L-.06,.50,.05) if sx==0 else Tm.cb(c,sg*(PY-.55),-3+j*.52,L-.06,1.1,.50,.05))
        o=Tm.tomesh('wr%d'%j,P,m,.3);out.append(o)
        if keys:
            a=f0+(f1-f0)*j/nz;key(o,1,loc=(0,0,5.5),hide=True);key(o,max(2,a),loc=(0,0,5.5),hide=False);key(o,max(3,a+9),loc=(0,0,0))
    return out
def stores(seed=7):
    """dressed stone, sand and baskets waiting in front of the pit"""
    r=random.Random(seed);m=R.platm()
    for x,y in((-12,-29),(-7.5,-31.5),(-2.5,-29.5),(3,-32),(8,-29.5),(13,-31.5),(-10,-36),(-4.5,-36.5),(1.5,-37.5),(7,-36),(-14,-33)):
        for i in range(r.randint(2,5)):R.slab(x+r.uniform(-.15,.15),y+r.uniform(-.15,.15),.36*i,r.uniform(1.8,2.4),r.uniform(1.1,1.5),.35,r.randrange(999),m,r.uniform(-.25,.25))
    for x,y,q in((-5.5,-28.2,1.7),(10.5,-34.,2.0),(-12.5,-39.,1.9),(4.6,-28.6,1.3)):R.pile('st',[(1,q,q*.62)],1).location=(x,y,0)
    H.crowd(9,OLD+('wa','wb'),[(-9.4,-29.4,0),(-5,-33.6,0),(.6,-31.2,0),(5.6,-33.8,0),(10,-30.8,0),(-7.6,-38,0),(-1.6,-34.6,0),(3.9,-36.,0),(-13.8,-30.6,0)],['dig','stand','talk'],12,1,80,(0,0,0))
def s13(n):
    fl=pitworld(n,-1.2,cy=0,near=34,sand=True,light=dict(az=205,elev=50));wallring(n,-8,int(n*.72))
    for f,z in((1,-1.4),(int(n*.8),1.02),(n,1.02)):fl.location.z=z;fl.keyframe_insert('location',frame=f)
    fl.scale=(.95,.95,1);stores();H.crowd(16,OLD+('wa','wb'),[(-23.5,-18+i*4,.05) for i in range(8)]+[(-14+i*4.2,-24.2,.05) for i in range(8)],['stand','talk','dig'],8,1,n,(0,0,0),scale=1.);c=cam(27);go(c,n,(0,(-17,-52,25),(0,1.5,-2)),(1,(-7,-50,31),(0,1.0,-2)))
def s14(n):
    X,Y=0.,-26.4;fl=pitworld(n,-.35,cy=-24,near=22,sand=True,light=dict(az=212));wallring(n,0,1,False);R.plinth(X,Y,1.04,.62,.73);zt=.73;w=R.wood('wd2','#8a5a30');W,Dp,Hh=.86,.46,.20
    for x,y,a,b in((0,-Dp/2,W+.05,.025),(0,Dp/2,W+.05,.025),(-W/2,0,.025,Dp),(W/2,0,.025,Dp)):B.mesh('bx',*B.box(X+x,Y+y,zt,a,b,Hh),w)
    s=R.sandblock(X-W/2+.012,X+W/2-.012,Y-Dp/2+.012,Y+Dp/2-.012,zt,zt+Hh-.035,step=.012,rough=.004);xs=lambda f:X-.27+.56*S01((f-3)/(n*.62));z=zt+Hh
    q=B.mesh('strip',*B.box(0,0,-.028,.030,Dp-.05,.075),R.wood('wd3','#c89458'));hp=R.lump('hpp',.12,R.sandm(),3,(.42,1.55,.36),.18)
    for f in range(1,n+1):u=(xs(f)-X)/.29;key(q,f,loc=(xs(f),Y,z),rot=(0,math.radians(-14),0));key(hp,f,loc=(xs(f)+.055,Y,z-.030),sc=(1,1,max(.2,1.1-.4*(u+1)/2)))
    def fn(p,i,L):
        lean(p,24,.03);x=xs(i+1);palm(p,'R',L(V((x-.015,Y-.10,z+.055))),(.2,-1,-.35),curl=.35);palm(p,'L',L(V((x+.015,Y+.12,z+.055))),(-.5,-1,-.35),curl=.35);look(p,L,(x+.1,Y-.5,z+.12),.65);p.face(0,0,0,3,3)
    man('mas',X+.03,Y+.52,0,0,n,fn);R.grains('gf',lambda f:(xs(f)+.05,Y-Dp/2-.015,z-.01),n,3,(.1,-.25,.1),.04,.005,.30,3,int(n*.6),3);c=cam(33,5.6);go(c,n,(0,(X-.55,Y-2.30,1.75),(X,Y+.1,1.10)),(1,(X+.20,Y-1.95,1.80),(X,Y+.1,1.08)))
# ================= step two: the platform =================
def s15(n):
    pitworld(n,-.12,cy=-24,near=22,sand=True,light=dict(az=215));wallring(n,0,1,False);X,Y=0.,-17.6;f1=int(n*.62);z=lambda f:.50*(1-S01((f-4)/(f1-4)))-.085;r=random.Random(4)
    for i in range(-3,4):
        for j in range(1,4):R.slab(i*1.75,Y+j*1.12,-.14,1.70,1.06,.24,i*7+j)
    for i in(-3,-2,2,3):R.slab(i*1.75,Y,-.14,1.70,1.06,.24,i+30)
    R.slab(-1.75,Y,-.14,1.70,1.06,.24,31);sl=R.slab(0,0,0,1.70,1.06,.24,40)
    for f in range(1,n+1):key(sl,f,loc=(X,Y,z(f)))
    for i,(k,x,yy,rz) in enumerate((('ma',-1.22,Y+.04,58),('md',1.22,Y+.04,-58),('mc',.0,Y+.98,0))):
        def fn(p,i_,L,x=x,yy=yy,k_=k):
            f=i_+1;u=S01((f-4)/(f1-4));p_=p;q=S01((f-f1-3)/9);squat(p,30+4*u-18*q,.40+.05*(1-u)+.10*q,-.02,.15)
            for S_,s in H.SD:
                w=V((X+math.copysign(.86,x),Y+(-s if x<0 else s)*.24,z(f)+.10)) if x else V((X+s*.30,Y+.54,z(f)+.10));t=L(w);t=t.lerp(V((s*.24,-.30,.62)),q);reach(p,S_,t,(0,-.2,1),(-s*.2,-1,-.5),.45)
            look(p,L,(X,Y-1.5,.5),.55);p.face(0,0,0,2,-2+6*q)
        man(k,x,yy,.10 if yy>Y+.5 else -.05,rz,n,fn)
    D.dust((X,Y-.4,.05),f1-1,f1+10,8,.28,5,'#e6bf78',.10,rise=.4,life=(12,20));[R.slab(1.0,Y-1.55,-.10+.18*i,1.2,.75,.17,60+i,rz=.2+.1*i) for i in range(2)];c=cam(28);go(c,n,(0,(-.75,Y-4.7,2.3),(0,Y+.2,.42)),(1,(.35,Y-4.2,2.05),(0,Y+.2,.36)))
def s16(n):
    fl=pitworld(n,-.14,cy=0,near=34,sand=True,light=dict(az=205,elev=50));wallring(n,0,1,False);o=R.temple(('platform',));o=o['platform']
    for f,z in((1,.02),(3,.02),(int(n*.55),1.0),(n,1.0)):key(o,f,sc=(1,1,z))
    r=random.Random(5);cells=[]
    def inside(x,y):
        c=False;P=R.STAR
        for (x1,y1),(x2,y2) in zip(P,P[1:]+P[:1]):
            if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1:c=not c
        return c
    for i in range(-9,10):
        for j in range(-10,11):
            x,y=i*2.05,j*2.05
            if all(inside(x+a,y+b) for a in(-.98,.98) for b in(-.98,.98)):cells.append((math.hypot(x,y),x,y))
    cells.sort();stores();pr=[R.slab(0,0,0,1.98,1.98,.16,k) for k in range(5)];[B._hide(q) for q in pr];M=cells[-1][0]
    for d,x,y in cells:
        q=B.link(bpy.data.objects.new('pv',r.choice(pr).data));a=n*.12+n*.60*d/M+r.uniform(0,3);rt=r.choice((0,math.pi/2));z1=2.0
        key(q,1,loc=(x,y,z1+7),rot=(0,0,rt),hide=True);key(q,max(2,a),loc=(x,y,z1+7),hide=False);key(q,a+8,loc=(x,y,z1))
    H.crowd(16,OLD+('wa','wb'),[(-23.5,-18+i*4,.05) for i in range(8)]+[(-14+i*4.2,-25.5,.05) for i in range(8)],['look_up','stand','talk'],8,1,n,(0,0,0));c=cam(27);go(c,n,(0,(-9,-50,29),(0,1.5,-1)),(1,(5,-49,25),(0,2,-1)))
def s17(n):
    cutworld(n,dict(az=200,elev=46));m=R.loadm();L=22.;R.loadlines(YC,m,.085);keyval(m,'front',[(1,-1),(3,0),(int(n*.62),L),(n+1,L+4)]);keyval(m,'t',[(1,0),(n,5.)])
    s=B._M['sand'];g=Sh.__new__(Sh);nt=s.node_tree;g.m,g.nt,g.b,g.name=s,nt,nt.nodes['Principled BSDF'],'sand';k=g.val('glow',0.);g.set(Emission_Color='#ff9a2a',Emission_Strength=k);keyval(s,'glow',[(1,0),(int(n*.5),0),(int(n*.75),.30),(n+1,.32)]);c=cam(27);go(c,n,(0,(-9,-46,6.),(-7.2,0,6.6)),(1,(-8,-42,1.8),(-7.0,0,5.6)))
# ================= step three: the tower =================
def s18(n):
    R.day(az=214,elev=44);R.land('old',0,-20,18,deco=.4);R.temple(('platform','base','walls','pillars','roof'),figs=False);B._M['cutstone']=R.brickm()
    for k in range(2):R.tier(k)
    for k in range(2,6):
        o=R.tier(k);z0=R.tierz(k) if k<5 else R.HT[1];a=n*(.03+.20*(k-2));e=B.link(bpy.data.objects.new('e',None));e.location=(0,0,z0);o.parent=e;o.location=(0,0,-z0);key(e,1,sc=(1,1,.001),hide=None);key(o,1,hide=True);key(o,max(2,a),hide=False);key(e,max(2,a),sc=(1,1,.02));key(e,a+n*.19,sc=(1,1,1))
    zr=9.77;lbm=R.lightbrick('pb');B._hide(lbm)
    for i in range(26):inst(lbm,(1.25+.27*(i%4),-8.4+.17*((i//4)%3),zr+.05+.085*(i//12)),0,1.)
    def hod(p,i,L):
        for S_,x in H.SD:grip(p,S_,L(V((-.95+x*.15,-10.26,zr+1.10+.012*math.sin(i*.3)))),.55)
        look(p,L,V((-.9,-12.5,zr+1.5)).lerp(V((1.6,-9.5,zr+3.2)),S01((i-n*.25)/12)),.8);p.face(0,0,0,4,6)
    for j in range(4):b=inst(lbm,(0,0,0),0,1.);follow(b,lambda f,j=j:(V((-.95,-10.26,zr+1.06+.083*j+.012*math.sin((f-1)*.3))),(0,0,.05*math.sin(j*3))),n)
    man('mb',-.95,-9.86,zr,0,n,hod);man('mas',.85,-9.3,zr,-24,n,None,anim='point',f=(1,n),kw=dict(target=(-4.2,-8.6,14.6),hand='R'));H.crowd(5,OLD,[[(-6+i,-5.2+i*.9,zr),(6-i,-5+i*.9,zr)] for i in range(3)]+[(-3.2,3.,zr),(3.4,3.2,zr)],['carry','stand'],4,1,n);c=cam(25);go(c,n,(0,(-.75,-13.4,zr+1.35),(.05,-6,zr+2.0)),(1,(.15,-13.9,zr+1.25),(.05,-6,zr+2.35)))
def s19(n):
    t,g=cutworld(n,dict(az=200,elev=46),tiers=0);f0=at('s19',42.8);s=Sh('stonet');p=s.pos();q=s.noise(p,.9,7,.6);l=s.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.35;f=Nd(s.nt,l.outputs['Facing']);s.set(Base_Color=s.ramp(q,(.35,'#4a4a52'),(.5,'#74747e'),(.66,'#a2a2ac')),Roughness=.8,Emission_Color='#cfe0ff',Emission_Strength=f*.35,Alpha=.86);s.bump(q,.5,.05);sm=s.done();e=B.link(bpy.data.objects.new('st',None))
    for k in range(6):R.tier(k,sm).parent=e
    al=B.link(bpy.data.objects.new('all',None))
    for o in list(t.values())+[e]:o.parent=al
    for a,z in((1,13.),(f0-5,11.5),(f0+2,0),(n,0)):key(e,a,loc=(0,0,z))
    for a,z in((1,0),(f0+2,0),(f0+7,-.62),(f0+12,-.52),(n,-.60)):key(al,a,loc=(0,0,z))
    sb=g['sand'];sb.shape_key_add(name='a');k=sb.shape_key_add(name='b')
    for i,v in enumerate(sb.data.vertices):
        if v.co.z>-1.:k.data[i].co=V((v.co.x,v.co.y,v.co.z-.60*float(1-R.S(abs(v.co.x),17.2,19))))
    for a,z in((1,0),(f0+2,0),(f0+7,1),(n,1)):k.value=z;k.keyframe_insert('value',frame=int(a))
    m=R.loadm('loadr','#ff3a1a',3.6);R.loadlines(YC,m,.16,False);keyval(m,'front',[(1,-1),(f0+1,-1),(f0+12,13.),(n+1,14)]);keyval(m,'t',[(1,0),(n,8.)]);c=cam(27)
    sh=lambda f:.16*math.exp(-(f-f0-2)/5)*math.sin(f*2.1) if f>=f0+2 else 0
    for f in range(1,n+1):u=S01((f-f0+8)/(n-f0+2));B.look(c,V((-9,-47,4.)).lerp(V((-8,-42,1.6)),u)+V((0,0,sh(f))),V((-7.4,0,8.4)).lerp(V((-7.2,0,5.8)),u)+V((0,0,sh(f))));[c.keyframe_insert(q,frame=f) for q in('location','rotation_quaternion')]
# ================= the light brick =================
WX,WY=-7.,-38.
def yard(n,az=214,trees=1.):
    """the brick makers' place beside the half-built temple"""
    R.day(az=az,elev=46);R.land('old',WX,WY,16,trees=trees);R.temple(('platform','base','walls','pillars','roof'),figs=False);[R.tier(k) for k in range(2)]
def bricks(x,y,z,nx,ny,sx=.36,sy=.26,wet=0.,seed=1):
    q=B._hide(R.lightbrick('bk'));r=random.Random(seed);[inst(q,(x+i*sx,y+j*sy,z+R.BH/2),r.uniform(-4,4)) for i in range(nx) for j in range(ny)]
def knead(p,i,L,C,w=.34,dx=0.):
    a=math.sin(i*w);kneel(p,30+5*a)
    for S_,x in H.SD:b=math.sin(i*w+(0 if x>0 else 1.2));palm(p,S_,L(C+V((x*.13+dx,-.02-.05*b,.155-.045*max(0,b)))),(-x*.25,-1,-.35),curl=.35)
    look(p,L,C+V((0,-.55,.35)),.62);p.face(0,0,0,3,1)
def clayset(n,bowls=False):
    m=R.wetclay();x,y=WX,WY;C=V((x,y-.50,.03));R.slab(x,y-.55,-.06,1.7,.95,.10,3,R.platm());q=R.lump('mass',.30,m,4,(1.25,.95,.52),.28);q.location=C+V((0,0,.04))
    for f in range(1,n+1):a=math.sin(f*.34);key(q,f,sc=(1+.05*a,1-.04*a,1-.07*a))
    q=R.lump('m2',.16,m,8,(1.2,1,.7));q.location=(x-.62,y-.35,.10);return C
def s20(n):
    yard(n);C=clayset(n);man('ma',WX,WY,0,0,n,lambda p,i,L:knead(p,i,L,C));bricks(WX+1.2,WY+1.3,0,6,4);R.folk('wb',(WX+2.0,WY+2.7,0),-16,anim='carry',f=(1,n),kw=dict(path=[(WX+3.4,WY+3.2,0),(WX+1.3,WY+2.6,0)]));c=cam(32,6.3);go(c,n,(0,(WX-.75,WY-3.0,1.35),(WX,WY-.2,.62)),(1,(WX-.35,WY-2.45,1.30),(WX,WY-.25,.58)))
def s21(n):
    yard(n);C=clayset(n);x,y=WX,WY;R.bowl(.17,.10,fill=R.dustm()).location=(x+.62,y-.62,.04)
    # what else it may have been: husk in the second bowl
    R.bowl(.15,.09,fill=R.dustm('husk',('#a8842c','#d8b84e','#f3dd8a')),name='b2').location=(x-.62,y-.78,.04);man('ma',x-.12,y,0,2,n,lambda p,i,L:knead(p,i,L,C,.34,-.12));X,Y=x+.72,y-.10;hd=lambda f:C+V((.24+.05*math.sin(f*.28),.02+.03*math.cos(f*.28),.66))
    def fn(p,i,L):lean(p,34,.10,.02);reach(p,'R',L(hd(i+1)),(-.3,-.8,.1),(-.6,-.5,-.7),.55);reach(p,'L',V((.26,-.26,.86)),(0,-.5,1),(-.5,-1,-.2),.4);look(p,L,C+V((.1,-.35,.5)),.7);p.face(0,0,0,3,3)
    man('wa',X,Y,0,-52,n,fn);dm=R.dustm('sawf');R.grains('sw',lambda f:hd(f)+V((-.02,-.03,-.07)),n,15,(0,0,-.2),.035,.0062,.36,1,n,3,dm,pre=8,slow=1.3)
    q=R.lump('swp',.12,dm,3,(1.3,1,.35));q.location=C+V((.22,.0,.15));[key(q,f,sc=s) for f,s in((1,.3),(n,1.1))];c=cam(32,6.3);go(c,n,(0,(x-.35,y-2.85,1.45),(x+.20,y-.2,.74)),(1,(x+.05,y-2.55,1.35),(x+.26,y-.2,.70)))
def s22(n):
    yard(n);x,y=WX,WY;R.slab(x,y-.62,-.06,2.0,.80,.42,3,R.platm());z=.36;S_=1.;lb=R.lightbrick('nb',S_,None);wb=lb.data.copy();lb.data=wb;wb.materials.clear();m=R.lightbrick('q').data.materials[0].copy();m.name='wetb';bpy.data.objects.remove(bpy.data.objects['q']);wb.materials.append(m);m.node_tree.nodes['wet'].outputs[0].default_value=.8;lb.location=(x,y-.62,z+R.BH/2)
    for i in(-2,-1,1,2):
        if abs(i)>1 or i==-1:q=inst(lb,(x+i*.36,y-.62,z+R.BH/2),3*i)
    k=K();w=R.wood('wd4','#9a6a38');a,b,t=R.BL_+.012,R.BW+.012,.022
    for sx in(-1,1):k.add(B.box(sx*(a/2+t/2),0,0,t,b+2*t,.085),w);k.add(B.box(sx*(a/2+t+.05),0,.030,.12,.034,.028),w)
    for sy in(-1,1):k.add(B.box(0,sy*(b/2+t/2),0,a,t,.085),w)
    mo=k.build('mould');f0=int(n*.18);up=lambda f:.26*S01((f-f0)/12);sh=lambda f:.10*S01((f-f0-7)/12)
    for f in range(1,n+1):key(mo,f,loc=(x,y-.62+sh(f),z+up(f)),rot=(math.radians(18)*S01((f-f0-6)/12),0,0))
    def fn(p,i,L):
        f=i+1;kneel(p,26-12*S01((f-f0)/12),.30)
        for S_,s in H.SD:reach(p,S_,L(V((x+s*(a/2+t+.065),y-.62+sh(f),z+.045+up(f)))),(0,-.3,1) if 0 else (-s,0,.1),(0,-1,-.3),.75)
        look(p,L,(x+.03,y-1.0,z+.25),.65);p.face(0,0,0,3+4*S01((f-f0-8)/8),6*S01((f-f0-8)/8))
    man('mb',x,y-.06,.05,0,n,fn);bricks(x+1.4,y+1.2,0,6,5);bricks(x-3.2,y+1.6,0,5,4);R.folk('wa',(x-1.6,y+2.6,0),18,anim='walk',f=(1,n),kw=dict(path=[(x-3.4,y+3.0,0),(x-1.5,y+2.4,0)]));c=cam(34,5.6);go(c,n,(0,(x-.45,y-2.45,1.30),(x,y-.45,.62)),(1,(x-.10,y-2.10,1.20),(x,y-.45,.58)))
def kilnset(n):
    """inside the kiln: walls of red-hot brick round one brick, cut open and 8 times its size"""
    D.AIR.update(D=9000,col='#3a1408',e=.4);q=D._world(.10);D._wset(q,B.rgb('#2a0c05'),(.5,.2,.1,1));m=D.masonry('kiln',('#5a1a0c','#93331a','#cc5a2a'),.62,.22,.03,.9,.85,.2);m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=B.rgb('#ff5a18');m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.10
    B.mesh('kw',[(-3,2.2,-2.4),(3,2.2,-2.4),(3,2.2,3.4),(-3,2.2,3.4)],[(0,1,2,3)],m);B.mesh('kf',*B.box(0,0,-1.10,6,4.6,.5),m);[B.mesh('ks',*B.box(s*.72,.5,-.60,.34,1.3,.28),m) for s in(-1,1)];[B.mesh('ks2',*B.box(s*1.75,1.2,-.6,.5,1.6,4.),m) for s in(-1,1)]
    for x,y,z,e,c in((-1.6,-1.6,1.6,170,(1,.62,.30)),(1.5,-1.9,-.3,110,(1,.45,.16)),(0,1.4,1.7,150,(1,.42,.14))):l=bpy.data.lights.new('k','POINT');l.energy=e;l.color=c;l.shadow_soft_size=.35;o=B.link(bpy.data.objects.new('k',l));o.location=(x,y,z)
def s23(n):
    kilnset(n);o,m=R.cutbrick();keyval(m,'burn',[(1,0.),(int(n*.14),.02),(int(n*.80),.98),(n+1,1.)]);o.location=(0,0,0);r=random.Random(4)
    for i in range(46):x=-1.6+3.2*(i%23)/22;R.flame(x+r.uniform(-.08,.08),r.uniform(.75,1.7),-.62,r.uniform(1.1,2.2),n,i)
    for i in range(16):R.flame(-1.25+2.5*i/15,r.uniform(-.75,-.35),-.62,r.uniform(.30,.50),n,60+i)
    st=B.stones(5,3,B.plain('coal','#1c0a06',.9),.5);eb=[B.plain('emb%d'%k,c,.8,emit=e) for k,(c,e) in enumerate((('#e83404',.42),('#8a1602',.30)))];es=[]
    for k,m_ in enumerate(eb):q=B._hide(B.link(bpy.data.objects.new('es%d'%k,st[k].data.copy())));q.data.materials.clear();q.data.materials.append(m_);es.append(q)
    for i in range(420):inst((st+es*3)[r.randrange(11)],(r.uniform(-1.7,1.7),r.uniform(-1.9,1.5),-.60),r.uniform(0,360),r.uniform(.10,.26))
    R.grains('em',lambda f:(r.uniform(-.9,.9),-.05,r.uniform(-.25,.3)),n,2,(0,-.15,.5),.05,.0075,.1,int(n*.15),int(n*.8),3,R.flat('ember','#ff9a2a',3.),g=-1.0,slow=2.2);c=cam(31);go(c,n,(0,(-.35,-3.3,.28),(0,0,.16)),(1,(.15,-2.35,.20),(.02,0,.06)))
def s24(n):
    kilnset(n);o,m=R.cutbrick(1.6,1.9,1.2,3,.034,900,3400);m.node_tree.nodes['burn'].outputs[0].default_value=1.;[bpy.data.lights.remove(l) for l in list(bpy.data.lights)];D._wset(D._world(.55),B.rgb('#5a2410'),(.9,.72,.6,1));D.sun(38,236,3.6,(1,.90,.78),angle=3.)
    for x,y,z,e,c_ in((-1.2,-1.0,1.0,30,(1,.90,.76)),):l=bpy.data.lights.new('k','POINT');l.energy=e;l.color=c_;l.shadow_soft_size=.06;q=B.link(bpy.data.objects.new('k',l));q.location=(x,y,z);[(setattr(q.location,'x',x+d*(1 if x<0 else 0)),q.keyframe_insert('location',frame=f)) for f,d in((1,0),(n,.9))]
    c=cam(40,8.);go(c,n,(0,(-.42,-1.55,.30),(-.18,0,.12)),(1,(.30,-.80,-.04),(.16,0,-.06)))
def s25(n):
    world(cx=TX,cy=TY,near=16);x,y=TX,TY;R.plinth(x,y,1.1,.58,.88);f0=at('s25',55.44);b,m=R.cutbrick(2.0,.64,.9,3,.05,420);m.node_tree.nodes['burn'].outputs[0].default_value=1.;b.scale=(.125,)*3;sl=R.loafslice()
    A=lambda f:V((x-.17,y-.13,1.30+.008*math.sin(f*.2)));C=lambda f:V((x+.17,y-.13,1.02+.29*S01((f-1)/f0/1.)+.008*math.sin(f*.2+1)))
    follow(b,lambda f:(A(f),(.10,0,.12)),n);follow(sl,lambda f:(C(f),(.10,0,-.12)),n);lf=K();cr=B.plain('crustm','#a4622a',.8,bump=.4,scale=60);lf.add(B.box(x+.30,y+.02,.88,.24,.13,.11),cr);lf=lf.build('loaf');q=lf.modifiers.new('b','BEVEL');q.width=.04;q.segments=4
    def fn(p,i,L):
        lean(p,4);grip(p,'R',L(A(i+1)+V((-.135,.05,-.01))),.35);reach(p,'L',L(C(i+1)+V((.080,.012,-.035))),(-.2,-.2,1),(-.5,-1,.1),.55);look(p,L,V((x-.1,y-2.8,1.55)).lerp(V((x+.15,y-.5,1.25)),S01((i-2)/6)*(1-S01((i-n*.62)/8))),.75);p.face(0,0,0,5+5*S01((i-n*.6)/8),8)
    man('sc',x,y+.42,0,0,n,fn);c=cam(38,6.);go(c,n,(0,(x-.10,y-1.95,1.42),(x,y,1.36)),(1,(x+.05,y-1.35,1.38),(x,y,1.32)))
def s26(n):
    R.day(az=214,elev=44);R.land('old',0,-20,18,deco=.3);R.temple(('platform','base','walls','pillars','roof'),figs=False);[R.tier(k) for k in range(4)];zr=9.77;x,y=-.25,-9.6;lb=R.lightbrick('tb');per=26;up=16;f0=5
    def hz_(f):t=(f-f0)%per;return 1.10+(.10*math.sin(math.pi*min(1,(per-t)/ (per-up))) *-1 if t>=up else 0)
    def b(f):
        if f<f0:return V((x-.22,y-.42,zr+1.10-.10*S01(f/f0)+.03)),0
        t=(f-f0)%per
        if t<up:u=t/up;return V((x-.22,y-.42,zr+1.13+.56*4*u*(1-u))),u*TAU
        return V((x-.22,y-.42,zr+hz_(f)+.03)),0
    hdz=lambda f:zr+1.10-.10*S01(f/f0) if f<f0 else zr+hz_(f)
    follow(lb,lambda f:(b(f)[0]+V((0,0,R.BH/2)),(b(f)[1],0,.3)),n)
    def fn(p,i,L):
        f=i+1;palm(p,'R',L(V((x-.22,y-.41,hdz(f)))),(-.1,-1,.05),True,.15);reach(p,'L',V((.30,-.10,.94)),(-.4,-.4,1),(-.5,-.8,-.3),.5);look(p,L,b(f)[0]+V((0,-.05,.05)),.8);p.face(0,0,0,6+4*math.sin(i*.3),8)
    man('mb',x,y,zr,-6,n,fn);man('mc',1.05,y+1.3,zr,-28,n,lambda p,i,L:(look(p,L,b(i+1)[0],.8),p.face(0,0,0,9,8)));lbm=B._hide(R.lightbrick('pb'))
    for i in range(20):inst(lbm,(-1.75+.27*(i%4),y+.9+.17*((i//4)%2),zr+.05+.085*(i//8)))
    c=cam(29);go(c,n,(0,(-.75,y-3.0,zr+1.35),(.05,y,zr+1.42)),(1,(-.25,y-2.7,zr+1.25),(.02,y,zr+1.42)))
def s27(n):
    world(cx=TX,cy=TY,near=16);x,y=TX,TY;R.plinth(x,y,1.4,.68,.62);zt=.62;f0=at('s27',59.76);r,b,pans=R.balance(.92,.69);r.location=(x,y,zt);lb=R.lightbrick('bb');s=Sh('wcube');l=s.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.4;fc=Nd(s.nt,l.outputs['Facing']);tc=s.node('ShaderNodeTexCoord');q=s.noise(tc.outputs['Object'],6,2,.4);s.set(Base_Color=s.mix(q,'#0a6ea6','#2fa8d4'),Roughness=.03,Specular_IOR_Level=.9,Alpha=.72+fc*.28,Emission_Color='#2fb4e0',Emission_Strength=.20);s.bump(q,.5,.01);w=R._brick('wb_',s.done(),1.,.16)
    lb.parent=pans[0];lb.location=(0,0,-.545+R.BH/2);w.parent=pans[1];w.location=(0,0,-.545+R.BH/2);A=lambda f:0 if f<f0 else 9.5*(1-math.exp(-(f-f0)/7)*math.cos((f-f0)*.42))
    for f in range(1,n+1):R.tilt(b,pans,A(f),f)
    def fn(p,i,L):
        k=S01((i+1-f0)/7);lean(p,6)
        for S_,sx,j in(('R',-1,0),('L',1,1)):g=V((x+sx*(.445+.0),y-.045,zt+.90-.545));g=V((x+sx*.68,y-.05,zt+.13));palm_=L(g+V((sx*.12*k,0,.10*k)));grip(p,S_,palm_,.3,(0,-.2,1),(-sx*.8,-1,0))
        look(p,L,V((x,y-1.2,1.25)).lerp(V((x+.45,y-.4,.95)),k),.75);p.face(0,0,0,3+7*k,9*k)
    man('sc',x,y+.52,0,0,n,fn);c=cam(33);go(c,n,(0,(x-.30,y-2.55,1.45),(x,y,1.12)),(1,(x-.12,y-2.15,1.32),(x,y,1.05)))
# ================= 2018: the model on a shaking table =================
def lab(n):
    """a bright test hall: green outside the windows"""
    R.leafs();R.day(az=205,elev=50,strength=3.4,fill=.95);w=B.plain('lwall','#7fa39a',.9);fl=B.ground('lfloor',('#8a5a44','#a87058','#c08a70'),.7,.15,.01);B.mesh('lf',*B.box(0,1.5,-.1,9,8,.1),fl);d=B.plain('ldado','#2f5f5a',.8)
    for x0,x1,z0,z1 in((-4.5,-1.7,0,6.5),(1.7,4.5,0,6.5),(-1.7,1.7,0,1.05),(-1.7,1.7,2.55,6.5)):B.mesh('lw',*B.box((x0+x1)/2,3.6,z0,x1-x0,.16,z1-z0),w)
    B.mesh('ld',*B.box(0,3.50,0,9,.06,.95),d);[B.mesh('lm',*B.box(x,3.55,1.05,.06,.1,1.5),B.plain('lfr','#e9e4d6',.6)) for x in(-1.68,-.57,.57,1.68)];g=B.mesh('gr',*B.box(0,20,-1,90,.1,1.6),R.landmat('new'));tr=B.trees(4,5);B.scatter(tr,[(-9+i*3.2,12+3*(i%3),-1.2) for i in range(8)],'trees',.7,1.1,3);k=K()
    for x in(-3.6,3.5):
        for z in(.9,1.35,1.8):k.add(B.box(x,3.25,z,1.3,.40,.04),R.wood('ls','#a06a3a'))
        for j in range(8):k.add(B.box(x-.5+.14*j,3.2,.94+.45*(j%3),.09,.2,.18+.05*(j%2)),B.plain('lb%d'%(j%4),('#c8573a','#e8b040','#2f7f86','#efe6d0')[j%4],.7))
    k.build('shelf')
def table(n,amp,x=0.,y=0.,w=1.35):
    """shaking table: steel plate on rollers. returns the moving empty; amp(f) in metres"""
    k=K();st=B.plain('tst','#39474d',.45,.5);tb=B.plain('tbody','#235a62',.5);[k.add(B.box(x+a*w*.43,y+b*.29,0,.06,.06,.70),tb) for a in(-1,1) for b in(-1,1)];k.add(B.box(x,y,.16,w*.92,.60,.04),tb);k.add(B.box(x,y+.29,.60,w*.92,.04,.08),tb)
    for i,(q,c) in enumerate(((-.38,'sand'),(.02,'soil'),(.40,'sand'))):bk=B.plain('pail%d'%i,('#c8d0d2','#e8b040','#c8573a')[i],.4,.3 if i==0 else 0.);k.add(B.lathe(x+q*w/1.35,y-.05,[(.11,.20),(.155,.46),(.165,.47),(.150,.47),(.140,.43),(.01,.43)],26),bk);k.add(B.lathe(x+q*w/1.35,y-.05,[(.145,.44),(.08,.50),(.004,.52)],24),R.sandm() if c=='sand' else B.plain('soilr','#7a2c1a',.95,bump=.6,scale=30))
    k.add(B.box(x,y,.70,w,.72,.04),st);[k.add(B.tube((x+a*w*.4,y-.33,.765),(x+a*w*.4,y+.33,.765),.025,n=14),B.plain('chr','#c8d0d4',.25,.9)) for a in(-1,-.33,.33,1)];k.build('tbl');e=B.link(bpy.data.objects.new('tab',None));e.location=(x,y,.79);q=B.mesh('plate',*B.box(0,0,0,w*.98,.70,.035),B.plain('plt','#d8dcd8',.35,.6));q.parent=e
    for f in range(1,n+1):key(e,f,loc=(x+amp(f)*math.sin(f*1.55),y,.79))
    return e
def soilbox(e,x,mat,w=.46,d=.34,hh_=.34,name='sb'):
    """clear box of soil with stone rim on the table; keep the block tower separate"""
    o=B.link(bpy.data.objects.new(name,None));o.parent=e;o.location=(x,0,.035);s=B.mesh(name+'s',*B.box(0,0,.008,w-.012,d-.012,hh_*.80),mat);s.parent=o;g=B.mesh(name+'g',*B.box(0,0,0,w,d,hh_),R.glassm());g.parent=o;g.visible_shadow=False;k=K();fr=B.plain('tframe','#e4eef0',.25,.2)
    for a in(-1,1):
        for b in(-1,1):k.add(B.box(a*w/2,b*d/2,0,.014,.014,hh_),fr)
    for z in(0,hh_):
        for b in(-1,1):k.add(B.box(0,b*d/2,z,w,.014,.014),fr)
        for a in(-1,1):k.add(B.box(a*w/2,0,z,.014,d,.014),fr)
    k=k.build(name+'f');k.parent=o;return o,hh_*.80+.008
def modeltemple(o,z,n,sway):
    """a plain little temple of blocks: base, four posts, roof, stepped top. sway(f) = lean in radians"""
    r=B.link(bpy.data.objects.new('mt',None));r.parent=o;r.location=(0,0,z);k=K();a,b,c=B.plain('mr','#b5513a',.6),B.plain('mk','#1d2023',.35),B.plain('mt_','#e6a877',.7);k.add(B.box(0,0,0,.26,.22,.035),a)
    for i in(-1,1):
        for j in(-1,1):k.add(B.box(i*.09,j*.07,.035,.026,.026,.085),b)
    k.add(B.box(0,0,.12,.25,.21,.03),a);[k.add(B.box(0,0,.15+.033*i,.19-.036*i,.17-.034*i,.034),c) for i in range(4)];q=k.build('mtm');m=q.modifiers.new('b','BEVEL');m.width=.003;q.parent=r
    for f in range(1,n+1):key(r,f,rot=(0,sway(f),0))
    return r
def s28(n):
    lab(n);e=table(n,lambda f:0);sm=R.softm('wsand',('#8f6420','#c08f3a','#e0b862'),.6);o,z=soilbox(e,0,sm,.62,.40,.29);t=modeltemple(o,z,n,lambda f:0);f1=int(n*.55);t.scale=(1.05,)*3
    for f in range(1,n+1):t.location=(0,0,z+.10*(1-S01((f-2)/(f1-2))));t.keyframe_insert('location',frame=f)
    def fn(p,i,L):
        f=i+1;q=S01((f-f1-2)/7);lean(p,17-6*q)
        for S_,s in H.SD:grip(p,S_,L(V((s*(.140+.10*q),-.02,.825+z+.055+.10*(1-S01((f-2)/(f1-2)))+.12*q))),.4)
        look(p,L,(0,-.4,1.15),.7);p.face(0,0,0,4,5)
    man('en',0,.56,0,0,n,fn);man('sc',1.02,.75,0,-34,n,lambda p,i,L:(look(p,L,(0,-.3,1.15),.75),p.face(0,0,0,5,6)));c=cam(30);go(c,n,(0,(-.65,-2.65,1.78),(.14,0,1.12)),(1,(-.25,-2.45,1.70),(.12,0,1.12)))
def s29(n):
    lab(n);f0=at('s29',64.64);A=lambda f:.022*S01((f-f0+2)/5);e=table(n,A);sm=R.softm('wsand',('#8f6420','#c08f3a','#e0b862'),.6);keyval(sm,'amp',[(1,0),(f0,0),(f0+6,1),(n+1,1)]);keyval(sm,'t',[(1,0),(n,n/24*4.)]);sm.node_tree.nodes['dec'].outputs[0].default_value=2.6;o,z=soilbox(e,0,sm,.62,.40,.29);t=modeltemple(o,z,n,lambda f:.05*S01((f-f0)/6)*math.sin(f*1.55+.9));t.scale=(1.05,)*3
    bx=K().add(B.box(0,0,0,.24,.16,.10),B.plain('ctl','#e8b040',.5)).build('ctl');bx.location=(-.98,-.05,.82);K().add(B.box(-.98,-.02,0,.40,.36,.82),B.plain('std','#2f6f78',.5)).build('std');kn=K().add(B.tube((0,0,0),(0,0,.035),.035,.03,16),B.plain('knob','#c8321e',.4)).add(B.box(0,-.02,.03,.01,.03,.012),B.plain('kn2','#fff4dc',.5)).build('knob');kn.location=(-.98,-.05,.92);[key(kn,f,rot=(0,0,a)) for f,a in((1,.6),(f0-5,.6),(f0+3,-1.4))]
    def fn(p,i,L):lean(p,12);reach(p,'R',L(V((-.98,-.05,.95))),(.6,-.3,-.2),(.2,-.6,-1),.6);reach(p,'L',V((.24,-.24,.96)),(-.4,-.2,1),(-.6,-.8,0),.4);k=S01((i-f0+2)/7);look(p,L,V((-.9,-.6,1.1)).lerp(V((.05,-.6,1.2)),k),.8);p.face(0,0,0,4+6*k,8*k)
    man('en',-.86,.50,0,4,n,fn);man('sc',.92,.72,0,-32,n,lambda p,i,L:(look(p,L,(0,-.3,1.15),.75),p.face(0,0,0,5+4*S01((i-f0)/6),7)));c=cam(30);go(c,n,(0,(-.45,-2.95,1.66),(-.06,0,1.10)),(1,(.02,-2.80,1.52),(-.04,0,1.10)))
def s30(n):
    lab(n);e=table(n,lambda f:.020,0,0,1.42);a=R.softm('wsand',('#8f6420','#c08f3a','#e0b862'),.6);b=R.softm('rsoil',('#5a1c10','#8a3420','#b0563a'))
    for m,d in((a,6.5),(b,.45)):keyval(m,'t',[(1,0),(n,n/24*4.2)]);m.node_tree.nodes['amp'].outputs[0].default_value=1.;m.node_tree.nodes['dec'].outputs[0].default_value=d
    for x,m,s,nm in((-.335,a,.030,'A'),(.335,b,.135,'B')):o,z=soilbox(e,x,m,.56,.36,.36,nm);t=modeltemple(o,z,n,lambda f,s=s:s*math.sin(f*1.55+.9));t.scale=(1.35,)*3
    man('en2',0,.72,0,0,n,lambda p,i,L:(lean(p,12),look(p,L,V((-.34,-.5,1.15)).lerp(V((.36,-.5,1.15)),S01((i-n*.42)/10)),.8),[reach(p,S_,V((x*.30,-.22,.98)),(-x*.5,-.2,1),(-x*.3,-1,0),.35) for S_,x in H.SD],p.face(0,0,0,4+5*S01((i-n*.5)/8),7*S01((i-n*.5)/8))));c=cam(32);go(c,n,(0,(-.40,-2.35,1.52),(-.03,0,1.14)),(1,(.25,-2.20,1.46),(.02,0,1.14)))
# ================= what the inspectors found =================
def s31(n):
    world(cy=-24,near=14,light=dict(az=208,elev=42));x,y=-5.6,-18.9;yb=y-.05;z=0;tp=V((x+.50,yb-.10,.62))
    tor=K().add(B.tube((0,0,-.09),(0,0,.07),.017,.017,12),B.plain('tor','#2a2c30',.4)).add(B.tube((0,0,.07),(0,0,.10),.017,.027,14),B.plain('tor2','#e8b040',.4)).add(B.tube((0,0,.1005),(0,0,.102),.023,n=14),R.flat('torl','#fff2c0',6.)).build('torch');X,Y=x-.15,y-.95;hd=lambda f:V((X+.30+.05*math.sin(f*.12),Y-.12,.92));d=V((.95,.55,-.35))
    def fn(p,i,L):
        kneel(p,10);g=hd(i+1);dd=(V((x+1.25+.25*math.sin(i*.1),y+.05,.45))-g).normalized();q=L(g+dd)-L(g);reach(p,'L',L(g),q,(-.3,-1,0),.8);reach(p,'R',V((-.22,-.30,.62)),(0,0,1),(.2,-1,-.3),.3);look(p,L,(x+1.2,y-1.9,.70),.75);p.face(0,0,0,4,4)
    for f in range(1,n+1):g=hd(f);dd=(V((x+1.25+.25*math.sin((f-1)*.1),y+.05,.45))-g).normalized();tor.rotation_mode='QUATERNION';tor.location=g;tor.rotation_quaternion=dd.to_track_quat('Z','Y');tor.keyframe_insert('location',frame=f);tor.keyframe_insert('rotation_quaternion',frame=f)
    man('en2',X,Y,0,34,n,fn);nb=K().add(B.box(0,0,0,.20,.27,.012),B.plain('nbk','#8a2a3a',.6)).add(B.box(0,0,.012,.185,.255,.004),B.plain('pap','#fbf6e6',.8)).build('note');A=V((x+1.12,y-1.62,1.10));nb.location=A;nb.rotation_euler=(math.radians(28),0,math.radians(-22));pen=K().add(B.tube((0,0,0),(.02,-.02,.13),.0045,n=8),B.plain('pen','#1f3f8a',.4)).build('pen')
    P0=lambda f:A+V((-.03+.05*math.sin(f*.55),-.02+.02*math.sin(f*.21),.030));follow(pen,lambda f:(P0(f),(0,0,0)),n)
    def g2(p,i,L):reach(p,'L',L(A+V((.09,.03,-.01))),(-.6,-.2,.7),(-.6,-.8,.2),.45);reach(p,'R',L(P0(i+1)+V((.012,-.01,.055))),(.1,.1,1),(.3,-1,-.5),.75);k=.5+.5*math.sin(i*.09);look(p,L,A+V((-.2,-.9,.12+.12*k)),.72);p.face(0,0,0,4,4)
    man('sc',x+1.20,y-1.22,0,-20,n,g2);clear((x,y-2.2),(x+1,y-3),r=2.);c=cam(28);go(c,n,(0,(x-.1,y-4.7,1.45),(x+.50,y,1.28)),(1,(x+.5,y-4.2,1.30),(x+.50,y,1.20)))
def s32(n):
    """the stone border cut open, seen from the side: gold sand on the left, clay on the right; through one open joint a little sand slips out"""
    R.day(az=200,elev=36,strength=4.8,fill=.45);c=R.claym('clayb',('#2a1a14','#4a3026','#6e4a39'),.8);m=D.ashm('wst2',('#74402f','#a8644c','#d29a7e'));zg=-.62;B.mesh('bk',[(-7,1.6,-5),(7,1.6,-5),(7,1.6,4),(-7,1.6,4)],[(0,1,2,3)],c)
    R.sandblock(-5,.0,0.,1.6,-2.2,.40,step=.05,rough=.03)                                   # the sand bed
    for z,h_,sd in((-2.2,.50,1),(-1.68,.50,2),(-1.16,.42,3),(-.42,.40,4),(0.,.40,5)):q=D.rbox(.46,.8,z,.90,1.6,h_-.02,sd,.012,m,'w')
    # the open joint: sand lies in it as a slope and falls out at the right
    g=np.linspace(0,.95,40);yy=np.linspace(.0,1.6,30);X,Y=np.meshgrid(g,yy);Z=-.76+.27*(1-g/.95)**1.0*np.ones_like(Y)+.018*fb(X*9,Y*9,o=3,s=2);v=np.concatenate([np.stack([X,Y,Z],-1).reshape(-1,3),np.stack([g,0*g,0*g-.76],-1)]);D.fastmesh('slope',v,np.concatenate([D.gridf(40,30),np.array([(1200+i,1201+i,i+1,i) for i in range(39)])]),R.sandm(),True)
    R.slab(-1.7,.8,.42,3.3,1.6,.42,6);R.slab(1.72,.8,.42,3.4,1.6,.42,7);R.slab(-2.4,.8,.86,3.6,1.6,.42,8);R.slab(1.4,.8,.86,3.8,1.6,.42,9)
    q=D.rbox(3.55,.8,-3,3.7,1.6,3.42,3,.0,c,'cl');q=D.rbox(1.35,.8,-3.4,2.0,1.6,1.36,4,.0,c,'cl2');q=D.rbox(-2.6,.8,-3.4,6.,1.6,1.18,5,.0,c,'cl3')
    r=random.Random(8);st=B.stones(5,6,B.ground('gr2',('#4a3a34','#7a6458','#a08a7a'),2.,.5,.03),.5)
    for i in range(60):x,z=r.uniform(1.8,4.5),r.uniform(-2.2,.3);inst(st[i%5],(x,.0,z),i*40,r.uniform(.04,.14))
    R.grains('lk',lambda f:(.96,.16+.10*math.sin(f*.7),-.735),n,5.5,(.20,-.05,.0),.030,.0088,1.18,1,n,5,pre=16,slow=1.5);R.grains('rl',lambda f:(.35,.10,-.60),n,1.2,(.55,-.05,-.12),.05,.008,.12,1,n,9,pre=6,slow=2.2,g=2.);p=R.pile('pl',[(1,.30,.24),(n,.40,.34)],n);p.location=(1.22,.30,-2.05);c_=cam(37,9.);go(c_,n,(0,(.30,-4.6,.25),(.55,.3,-.86)),(1,(.95,-3.3,-.25),(.98,.3,-1.12)))
def s33(n):
    """rain passes, the sun comes back, the temple is where it was"""
    w=world(cx=20,cy=-30,near=20,light=dict(az=150,elev=42));su=[o for o in bpy.data.objects if o.name=='sun'][0];f=int(n*.42)
    for g,e in((1,1.5),(int(n*.25),1.6),(int(n*.68),5.6),(n,5.6)):su.data.energy=e;su.data.keyframe_insert('energy',frame=g)
    keyval(bpy.context.scene.world,'camk',[(1,.42),(int(n*.25),.45),(int(n*.68),1.),(n+1,1.)]);D.rain(22,-34,0,9,([(23.8,-38.4),(22.2,-39.2),(23.,-38.8)],2.6),n,5200,11,10.5,.0055,.45,(-1.2,.4),[(1,1),(f,1),(int(n*.62),.001)],3)
    H.crowd(8,('wa','mb2','wb','en2x'),[(4.5+i*1.3,-15.6-.5*(i%2),2) for i in range(4)]+[[(24,-24,0),(18,-27,0)],[(13,-25,0),(20,-28,0)],(12.6,-10.5,2),(14.,-9.8,2)],['walk','stand','talk'],6,1,n,(30,-60,0));man('sc',20.9,-34.4,0,16,n,lambda p,i,L:(look(p,L,V((24,-36,1.5)).lerp(V((20,-36,3.2)),S01((i-f)/14)),.7),p.face(0,0,0,4+4*S01((i-f)/10),6+3*S01((i-f)/10))));c=cam(30);go(c,n,(0,(23.8,-38.4,1.55),(4,-2,7.4)),(1,(22.6,-39.2,1.70),(4.4,-2,7.0)))
# ================= what is certain, and what is not =================
def s34(n):
    world(cx=TX,cy=TY,near=16,light=dict(az=222,elev=42));x,y=TX+1.,TY;R.plinth(x,y,1.0,.84,.57);zt=.57;br=B.plain('urli','#b8792a',.28,.9);k=K();k.add(B.lathe(0,0,[(.20,0),(.34,.03),(.42,.12),(.44,.22),(.47,.235),(.47,.25),(.42,.25),(.40,.13),(.30,.05),(.01,.04)],48),br);k=k.build('urli',True);k.location=(x,y,zt);zs=zt+.205;w=B.mesh('uw',*B.lathe(x,y,[(.418,zs),(.004,zs)],48),D.tankwater('uwm',5.,0.,'#0b6478','#2a9db4','#bfeef2',.42));w.visible_shadow=False;D.run(B._M['uwm'],n,1.);f0=at('s34',80.32);lb=R.lightbrick();z0=zs+.17
    def lp(f):
        t=(f-f0)/24
        if t<0:return V((x,y-.08,zs+.40-.27*S01((f-4)/(f0-6)))),(0,0,.25)
        q=max(0,t-.12);return V((x+.02*q,y-.08,float_z(t,zs,zs+.13))),(.07*math.exp(-q*1.5)*math.sin(q*7),.09*math.exp(-q*1.3)*math.sin(q*6),.25+.15*q)
    follow(lb,lp,n);D.spray((x,y-.08,zs+.01),n,.009,26,(0,0,1.3),1.,f0+3,2,life=12);keyval(B._M['spongy'],'wet',[(1,0),(f0+3,0),(f0+9,1),(n+1,1)])
    def fn(p,i,L):
        f=i+1;k=S01((f-f0)/8);lean(p,16-6*k);q=lp(min(f,f0-1))[0]
        for S_,s in H.SD:grip(p,S_,L(q+V((s*(.150+.14*k),.02,.16*k))),.4-.2*k)
        look(p,L,V((x,y-.6,zs+.25)).lerp(V((x-.2,y-2.6,1.5)),S01((f-f0-14)/8)),.75);p.face(0,0,0,3+6*k,7*k)
    man('sc',x+.02,y+.56,0,0,n,fn);man('kid',x-.70,y+.22,0,26,n,lambda p,i,L:(look(p,L,(x,y-.3,zs+.1),.8),p.face(0,0,0,4+9*S01((i-f0)/6),10),_joy(p,S01((i-f0-3)/8),i)));c=cam(31);go(c,n,(0,(x-.40,y-2.85,1.75),(x-.20,y,1.06)),(1,(x-.25,y-2.35,1.80),(x-.18,y,.96)))
def _joy(p,k,i):
    for S_,x in H.SD:b=.04*math.sin(i*.55+x);reach(p,S_,V((x*.26,-.20,.92)).lerp(V((x*(.24+b),-.26,1.28+b)),k),(-x*.4,-.1,1),(-x*.1,-.5,1),.2)
def s35(n):
    x,y=-5.2,-20.2;R.day(az=212,elev=48);R.land('new',x,y,13,hole=lambda a,b:(np.abs(a-x)<1.4)&(np.abs(b-y+.5)<1.1));R.temple();z=-.38;c_=R.claym();B.mesh('pt',[(x-1.4,y-1.6,-1),(x+1.4,y-1.6,-1),(x+1.4,y+.6,-1),(x-1.4,y+.6,-1),(x-1.4,y-1.6,.04),(x+1.4,y-1.6,.04),(x+1.4,y+.6,.04),(x-1.4,y+.6,.04)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c_);R.sandblock(x-1.4,x+1.4,y-1.6,y+.6,-1.1,z,step=.03,rough=.07);X,Y=x,y+.10;f0=int(n*.42);H_=lambda f:V((x,Y-.55,z+.12+.60*S01((f-4)/(f0-4))));clear((x,y-3),(x,y-2),r=1.8)
    h1=R.pile('hs',[(1,.12,.07),(f0,.12,.075),(n,.085,.045)],n);[key(h1,f,loc=H_(f)+V((0,0,.005))) for f in range(1,n+1)];R.grains('hg',lambda f:H_(f)+V((.0,-.02,-.05)),n,9,(0,0,-.1),.030,.0058,.55,int(f0*.7),n,4);R.grains('hg2',lambda f:H_(f)+V((-.07,-.03,-.03)),n,4,(-.1,0,0),.02,.005,.55,int(f0*.7),n,6)
    def fn(p,i,L):
        q=H_(i+1);k=S01((i-3)/(f0-4));kneel(p,44-26*k)
        for S_,s in H.SD:palm(p,S_,L(q+V((s*.062,.03,-.035))),(-s*.45,-1,.05),True,.38)
        look(p,L,q+V((0,-.7,.45*k+.1)),.65);p.face(0,0,0,4+4*k,6*k)
    man('en',X,Y,z,0,n,fn);c=cam(31);go(c,n,(0,(x-.45,y-3.7,1.45),(x,y,.55)),(1,(x-.10,y-2.8,1.30),(x,y,.52)))
def s36(n):
    """waves come up from below; what the sand does to them is drawn faint and broken, because nobody has measured it"""
    t,g=cutworld(n,dict(az=200,elev=46));m=B._M['clay'];nt=m.node_tree;s=Sh.__new__(Sh);s.m,s.nt,s.b,s.name=m,nt,nt.nodes['Principled BSDF'],'clay';x,y,z=s.xyz(s.pos());tt=s.val('wt',0.);d=((x-3.)*(x-3.)+(z+46.)*(z+46.)).sqrt();w=((d*.95-tt).sin()).ss(.72,.98);front=(tt/.95+32.-d).ss(0.,2.);s.set(Emission_Color='#ffb03a',Emission_Strength=w*front*1.5);keyval(m,'wt',[(1,0),(n,30.)])
    sm=B._M['sand'];nt=sm.node_tree;s=Sh.__new__(Sh);s.m,s.nt,s.b,s.name=sm,nt,nt.nodes['Principled BSDF'],'sand';p=s.pos();x,y,z=s.xyz(p);t2=s.val('wt',0.);d=((x-3.)*(x-3.)+(z+46.)*(z+46.)).sqrt();br=s.noise(s.vec(x*.9,y,z*2.),1.6,4,.6).ss(.50,.58);w=((d*.95-t2).sin()).ss(.80,.98)*br;fr=(t2/.95+32.-d).ss(0.,2.);s.set(Emission_Color='#fff6dc',Emission_Strength=w*fr*.9);keyval(sm,'wt',[(1,0),(n,30.)])
    al=B.link(bpy.data.objects.new('all',None))
    for o in t.values():o.parent=al
    f0=int(n*.45);[key(al,f,loc=(.07*S01((f-f0)/8)*math.sin(f*1.1),0,0)) for f in range(1,n+1)];c=cam(27);go(c,n,(0,(-9,-46,1.),(-7.6,0,1.6)),(1,(-8,-43,1.8),(-7.2,0,5.4)))
def s37(n):
    lab(n);e=table(n,lambda f:0,0,0,1.35);a=R.softm('wsand',('#8f6420','#c08f3a','#e0b862'),.6);o,z=soilbox(e,-.02,a,.62,.40,.29);t=modeltemple(o,z,n,lambda f:0);t.scale=(1.05,)*3
    man('en2',-.74,.52,0,24,n,lambda p,i,L:(reach(p,'R',V((-.03,-.17,1.43)) if 0 else V((-.05,-.20,1.40)),(.2,-.1,1),(.5,-.3,.9),.55),reach(p,'L',V((.10,-.24,1.08)),(-.8,0,.5),(-1,-.3,0),.5),look(p,L,(0,-.5,1.12),.7),p.face(0,0,0,1,-4)))
    man('sc',.74,.58,0,-18,n,lambda p,i,L:(look(p,L,(.35,-2.6,1.45),.75),p.add('head',Rz(13*math.sin(i*.42))),[reach(p,S_,V((x*(.34),-.30,1.02)),(x*.6,-.2,.7),(x*.3,-1,.2),.12) for S_,x in H.SD],p.face(0,0,0,4,7)));c=cam(31);go(c,n,(0,(-.35,-3.0,1.58),(.02,0,1.12)),(1,(-.10,-2.75,1.52),(.02,0,1.12)))
# ================= the ending =================
def s38(n):
    """a child's house of sand at the edge of the lake"""
    Y0=-60.;R.day(az=218,elev=36,air=2600.);R.leafs();m=R.sandm('beach');f0=at('s38',90.0);g=lambda x,y:.10*(-(y-Y0-.9))*.9 if 0 else None;X,Y=np.meshgrid(np.linspace(-7,7,180),np.linspace(Y0-7,Y0+4,150));Z=-.085*(Y-Y0)+.03*fb(X*1.2,Y*1.2,o=4,s=4);D.fastmesh('bch',np.stack([X,Y,Z],-1).reshape(-1,3),D.gridf(180,150),m)
    wm=R.water('shore','#0f5a70','#3aa6bc','#c4ecf2',1.1);w=D.fastmesh('lk',np.array([(-700,Y0-9,0),(700,Y0-9,0),(700,900,0),(-700,900,0)]),np.array([[0,1,2,3]]),wm);D.run(wm,n,1.6);R.landmat('new');G=np.meshgrid(np.linspace(-900,900,120),np.linspace(500,1700,60));zz=150*np.maximum(0,fb(G[0]*.0014,G[1]*.0014,o=6,s=3)+.38)*R.S(G[1],520,900)+5*R.S(G[1],500,540)-2;D.fastmesh('far',np.stack([G[0],G[1],zz],-1).reshape(-1,3),D.gridf(120,60),B._M['land_new']);r=random.Random(3);B.scatter(B.trees(4,5),[(r.uniform(-420,420),r.uniform(505,580),3) for _ in range(260)],'trees',1.5,3.,3)
    lev=lambda f:-.05+.02*math.sin(f*.15)+.235*S01((f-f0)/13)*(1-S01((f-f0-24)/26));[key(w,f,loc=(0,-0,lev(f))) for f in range(1,n+1)];hx,hy=.42,Y0-1.15;hz0=.085;wt=lambda f:S01((f-f0-7)/26);P=[]
    fo=D.fastmesh('foam',np.array([(x,y,0) for y in np.linspace(-.35,.35,9) for x in np.linspace(-6,6,160)]),D.gridf(160,9),(lambda s:(s.set(Base_Color='#f6fffc',Emission_Color='#eafaf6',Emission_Strength=.2,Roughness=.6,Alpha=s.noise(s.pos(),5.,6,.7).ss(.44,.56)),s.done())[1])(Sh('foamm')))
    for f in range(1,n+1):key(fo,f,loc=(0,Y0-lev(f)/.085+.12,lev(f)+.022))
    k=K();sm=R.sandm('sand');bk=B._M['sand'];bk.node_tree.nodes['wet'].outputs[0].default_value=.45;k.add(B.box(0,0,0,.52,.42,.20,.96),bk);k.add(B.box(0,0,.20,.58,.48,.035),bk)
    for i in range(4):k.add(B.box(0,0,.235+.065*i,.40-.085*i,.34-.07*i,.066,.86),bk)
    k.add(B.ball(0,0,.51,.05,n=12,m=8),bk);o=k.build('house');o.location=(hx,hy,hz0);sd=o.modifiers.new('s','SUBSURF');sd.subdivision_type='SIMPLE';sd.levels=sd.render_levels=4;tx=bpy.data.textures.new('c','CLOUDS');tx.noise_scale=.10;dm=o.modifiers.new('d','DISPLACE');dm.texture=tx;dm.strength=.018;dr=B._hide(B.mesh('door',*B.box(hx,hy-.215,hz0+.02,.12,.03,.12),R.flat('dk','#4a2c10',.5)));dr.hide_render=False;dr.location=(0,0,0)
    for f in range(1,n+1):u=wt(f);key(o,f,sc=(1+.55*u,1+.45*u,max(.06,1-.94*u)),rot=(.10*u,.16*u,0));dm.strength=.018+.10*u;dm.keyframe_insert('strength',frame=f);key(dr,f,sc=(1,1,1) if u<.12 else (.001,)*3)
    kx,ky=-.42,Y0-.98;kz=.09
    def fn(p,i,L):
        q=S01((i-f0-9)/9);squat(p,20-8*q,.34)
        for S_,s in H.SD:a=L(V((hx-.30,hy+.02-s*.13,hz0+.26)));b=V((s*.30,-.22,.72));reach(p,S_,a.lerp(b,q),(0,-.2,1),(-s*.2+.3,-1,-.2),.25)
        look(p,L,V((hx,hy-.35,.34)),.72);p.face(0,0,0,3+8*q,10*q)
    man('kid',kx,ky,kz,36,n,fn);c=cam(33,8.);go(c,n,(0,(-.35,Y0-3.75,.98),(.10,Y0,.46)),(1,(.25,Y0-3.35,.86),(.12,Y0,.38)))
def s39(n):
    X,y=-14.,-36.;R.day(az=218,elev=38);R.land('old',X,-44,18);R.temple();rows=(('mas',0,y,0),('ma',-1.0,y+.55,10),('wa',1.0,y+.5,-10),('mb',-1.7,y+1.7,14),('mc',1.75,y+1.6,-14),('wb',-.52,y+1.7,4),('md',.58,y+1.8,-6))
    for i,(k,x,yy,rz) in enumerate(rows):
        def fn(p,j,L,i=i,x=x):
            q=S01((j-2-i*2)/12);look(p,L,V((X+x*.4,y-6,1.7+.5*q)),.6);p.face(0,0,0,3+3*q,6*q)
            if i==0:both(p,V((.06,-.27,1.02)),V((-.06,-.27,1.05)),.45,(0,-.3,1),(.8,-.5,0))
            if i in(1,2,4):S_='L' if x>0 else 'R';s=1 if S_=='L' else -1;reach(p,S_,V((s*.24,-.20,.96)),(-s*.6,-.2,.5),(-s*.6,-.4,-.6),.5)
        man(k,X+x,yy,0,rz,n,fn)
    R.slab(X-1.35,y-.45,0,.55,.42,.34,1);lb=B._hide(R.lightbrick('pb'));[inst(lb,(X+1.05+.27*(i%3),y-.45+.16*((i//3)%2),.04+.082*(i//6)),4*(i%3)) for i in range(18)];r=random.Random(3);cs=B.stones(5,3,R.redp(),.6);[inst(cs[i%5],(X+r.uniform(-1.6,1.6),y-r.uniform(.8,2.8),0),i*40,r.uniform(.03,.12)) for i in range(40)];c=cam(27);go(c,n,(0,(X-1.4,y-4.4,1.45),(X+.25,y+1,1.75)),(1,(X-.9,y-5.4,1.50),(X+.25,y+1,1.95)))
def s40(n):
    R.dusk();R.land('new',0,-46,30,deco=1.);R.temple();f=B.link(bpy.data.objects.new('x',None));W=R.water('paddy','#0d2430','#2c4a5a','#8a6a6a',.5);b_=W.node_tree.nodes['Principled BSDF'];b_.inputs['Specular IOR Level'].default_value=1.;b_.inputs['Roughness'].default_value=.03;[setattr(q.inputs['Strength'],'default_value',.10) for q in W.node_tree.nodes if q.type=='BUMP'];D.run(W,n,.8)
    for i,(x0,x1,y0,y1) in enumerate(((-26,-1.6,-62,-44),(1.6,26,-62,-44),(-26,-1.6,-42.6,-31),(1.6,26,-42.6,-31))):D.fastmesh('pd',np.array([(x0,y0,.07),(x1,y0,.07),(x1,y1,.07),(x0,y1,.07)]),np.array([[0,1,2,3]]),W)
    clear(*[(x,y) for x in range(-26,27,3) for y in range(-62,-30,3)],r=2.3);gr=B.tufts(3,4);r=random.Random(2);B.scatter(gr,[(x*.62+r.uniform(-.1,.1),y*.62,.04) for x in range(-41,42) for y in range(-99,-51) if abs(x*.62)>2.2 and not(-44<y*.62<-42.6) and r.random()<.42],'rice',.45,.85,3);H.crowd(7,('wa','mb2','wb','en2x'),[[(.9,-40,.05),(.6,-30,.05)],[(-.9,-38,.05),(-.7,-28,.05)],(-3.5,-19,2),(2.6,-18.6,2),(5,-17,2),(-7,-15,2),(3.2,-18,2)],['walk','talk','stand'],6,1,n,(0,-70,0));man('kid',.55,-52.2,.05,0,n,lambda p,i,L:(look(p,L,(-.6,-55,1.7),.5),p.face(0,0,4,6,8)));man('sc',-.30,-52.,.05,4,n,lambda p,i,L:(look(p,L,V((.6,-53.5,1.)).lerp(V((.4,-57,1.7)),S01((i-20)/14)),.7),p.face(0,0,0,5,7)));c=cam(31);go(c,n,(0,(-1.7,-57.6,1.45),(.5,-20,3.0)),(1,(-6.0,-63.0,1.70),(-1.0,0,4.2)))
if __name__=='__main__':
    a=B.args();mode=a[0]
    for s in a[1:]:
        t=time.time();B.reset(3);D.STAGE.clear();D.CLEAR.clear();n=N(s)
        try:
            globals()[s](n);D.air();B.setup(12,blur=mode!='still')
            if mode=='still':
                for i,k in enumerate((.12,.9)):B.still(f'r-{s}-{i}',max(1,int(n*k)),40)
            else:B.film('kf-ramappa/'+s,1,n)
            print('SHOT',s,n,'frames',round(time.time()-t,1),'s',flush=True)
        except Exception as e:
            import traceback;traceback.print_exc();print('FAILED',s,e,flush=True)
