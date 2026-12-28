"""Howrah Bridge, how it was built. Blender -b --factory-startup -P howrah_film.py -- still|film <shot> [<shot> ...]
Shot times are raw narration seconds (first word of each line, episodes/westbengal-03-howrah/words.txt); the film runs at TEMPO."""
import sys,os,math,random,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,people as H,howrah as K
from lib import V
from howrah import HALF,LAND,DK,YT,BOXW,BOXD,NC,NS,NA,CA,AA,X,node,ztop,zbot,Soup,P_,key,show,man,empty,TAU
TEMPO=1.12;FPS=24
T=[('s01',0),('s02',2.48),('s03',4.40),('s04',6.04),('s05',9.60),('s06',11.36),('s07',14.72),('s08',16.60),('s09',19.12),('s10',21.96),('s11',25.44),('s12',27.68),('s13',29.88),('s14',32.08),('s15',33.60),('s16',36.48),('s17',38.48),('s18',41.16),('s19',43.44),('s20',45.52),('s21',47.68),('s22',51.48),('s23',53.80),('s24',56.12),('s25',57.72),('s26',60.80),('s27',64.00),('s28',66.36),('s29',68.48),('s30',71.92),('s31',74.00),('s32',78.00),('s33',81.20),('s34',83.20),('s35',85.80),('s36',89.00),('s37',92.32),('s38',94.48),('s39',97.20),('s40',100.04),('s41',102.80),('s42',105.24),('s43',107.44),('s44',110.04),('s45',112.72),('s46',115.52),('s47',119.08),('s47b',120.8),('s48',122.90),('end',127.0)]
F={a:(round(t/TEMPO*FPS),round(T[i+1][1]/TEMPO*FPS)) for i,(a,t) in enumerate(T[:-1])}
N=lambda s:F[s][1]-F[s][0]
def cam(lens,fstop=None,near=.1):
    c=B.cam(lens,fstop);c.data.clip_start=near;c.data.clip_end=6000;return c
def go(c,n,*k):B.move(c,list(k),1,n)
def fr(n,k):return max(1,int(n*k))
def wp(P,p):
    bpy.context.view_layer.update();return P.arm.matrix_world@V(p)
def crane_at(cr,side,u,f=None):
    """stand the crane on the top chord, u metres from the tower"""
    a=math.atan2(ztop(u+3)-ztop(u-3),6);cr.R.location=(X(side,u),0,ztop(u)+.85);cr.R.rotation_euler=(0,-a if side<0 else -a,0 if side<0 else math.pi)
    if f is not None:cr.R.keyframe_insert('location',frame=f);cr.R.keyframe_insert('rotation_euler',frame=f)
def creep(cr,side,u0,u1,f0,f1):
    for f in range(f0,f1+1,3):crane_at(cr,side,u0+(u1-u0)*(f-f0)/max(1,f1-f0),f)
def boats(n,L):
    """L=[(kind,(x,y),(x2,y2),seed)]"""
    o=[]
    for kind,a,b,s in L:
        R=K.countryboat(kind!='row',kind!='far',s,n) if kind in('sail','row','far') else (K.launch() if kind=='launch' else K.steamer());K.sail_to(R,(*a,0),(*b,0),1,n)
        if kind=='launch':K.wake(R,16,3.8,34);K.smoke(lambda f,a=a,b=b:(a[0]+(b[0]-a[0])*(f-1)/n,a[1]+(b[1]-a[1])*(f-1)/n+.5,5.8),n,2,.5,4,2.4,seed=s,a=.14)
        elif kind=='steamer':K.wake(R,46,9,70,.25);K.smoke(lambda f,a=a,b=b:(a[0]+(b[0]-a[0])*(f-1)/n,a[1]+(b[1]-a[1])*(f-1)/n+3.3*(1 if b[1]>a[1] else -1),14.4),n,3,.9,4,3.4,colr='#b9b6ae',seed=s)
        else:K.wake(R,11,2.3,14)
        o.append(R)
    return o
def ghatfolk(side,k=26,seed=1,y=(-126,-46),n=100):H.crowd(k,('worker','villager_man','villager_woman'),K.ghatpts(side,k,seed,y),['stand','talk','sit','look_up'],seed,1,n,variants=9)
def chordset(L=14.,rv=True,plank=(1,),w=1.6,z=1.5,mat=None,skip=None):
    """a level piece of top chord, 1:1, top at z=0, running along x: plates, rivets, laced posts below, plank walk beside it"""
    S=Soup();S.box(0,0,-z,L,w,z)
    for s in(-1,1):S.box(0,s*(w/2+.02),-z*.86,L*.36,.05,z*.72);S.box(0,s*w*.385,-.004,L,.25*w,.034)
    S.box(0,0,.0,2.9,w*.96,.04)
    if rv:
        xs=np.arange(-L/2+.12,L/2,.21)
        for s in(-1,1):
            for y in(.30,.42):S.rivets([(x,s*y*w,.03) for x in xs if abs(x)>1.45],(0,0,1),.034,n=10)
            for zz in(-.12,-.24,-z+.12,-z+.24):S.rivets([(x,s*(w/2+(.045 if abs(x)<L*.18 and -z*.86<zz<-z*.14 else 0)),zz) for x in xs],(0,s,0),.034,n=8)
            S.rivets([(x,s*(w/2+.045),zz) for x in np.arange(-L*.17,L*.17,.21) for zz in np.arange(-z*.8,-z*.16,.19)],(0,s,0),.034,n=8)
        S.rivets([(x,y,.04) for x in np.arange(-1.35,1.36,.18) for y in np.arange(-w*.42,w*.43,.17) if not(skip and skip(x,y))],(0,0,1),.034,n=10)
    for x in(-L*.36,L*.36):S.laced((x,0,-z-9),(x,0,-z),1.0,.9,1.1,bar=.09)
    S.laced((-L*.36,0,-z-9),(L*.36,0,-z),1.,.8,1.1,bar=.09)
    R=empty('chordset');S.obj('chord',mat or K.steel(),parent=R)
    if plank:
        S=Soup();r=random.Random(3)
        for s in plank:
            for i in range(9):y=s*(w/2+.16+i*.29);S.box(r.uniform(-.12,.12),y,-.07+r.uniform(-.006,.006),L*.99,.27,.05)
            for x in np.arange(-L/2+.6,L/2,2.6):S.box(x,s*(w/2+1.3),-.2,.14,2.9,.13);S.tube((x,s*(w/2+2.75),-.2),(x,s*(w/2+2.75),1.0),.035)
            S.tube((-L/2,s*(w/2+2.75),.95),(L/2,s*(w/2+2.75),.95),.022);S.tube((-L/2,s*(w/2+2.75),.5),(L/2,s*(w/2+2.75),.5),.018)
        S.obj('planks',K.wood(),parent=R)
    return R
def heap(x,y,R,h,seed=1,z=LAND,mat=None):
    v=[];f=[];m=26
    for j in range(m+1):
        for i in range(m+1):a=-R+2*R*i/m;b=-R+2*R*j/m;q=math.hypot(a,b)/R;v.append((x+a,y+b,z-.1+h*max(0,1-q)**.8*(1+.35*B.fbm(x+a,y+b,.5,3,seed))))
    for j in range(m):
        for i in range(m):a=j*(m+1)+i;f.append((a,a+1,a+m+2,a+m+1))
    return B.mesh('heap',v,f,mat or K.clay(),True)
def site(n,top=6.4,az=215,elev=50,night=False,side=1,cityon=True,derr=True,floor=-7,crew=True):
    """the work place on the Kolkata bank: ground open for the box, the box itself, derricks, clay heaps"""
    K.night() if night else K.day(elev,az)
    K.steel();K.river(n);K.banks(holes=True)
    if cityon:K.city(near=300 if side>0 else 280);K.farshore()
    m=K.monolith();m.location=(side*HALF,0,top);S=Soup()
    for x,y in K.shafts():S.box(x,y,-1,6.3,6.3,1)
    d=S.obj('shaftclay',K.clay());d.location=(side*HALF,0,top+floor);D=[]
    if derr:
        for x,y,rz in((17.5,-15,180),(17.5,8,180),(-13.6,20,0)):o=K.derrick();o.location=(side*HALF+side*x,y,LAND);o.rotation_euler=(0,0,math.radians(rz if side>0 else 180-rz));D.append(o)
        for i,(x,y,R,h) in enumerate(((30,-22,7,3.2),(31,2,8,3.8),(29,24,6,2.6),(26,-38,6,2.4))):heap(side*(HALF+x),y,R,h,i)
    return m,d,D
def crewpts(top,k=26,seed=3,side=1):
    """men standing on the walls between the shafts"""
    r=random.Random(seed);tx=(BOXW-18.75)/4;o=[]
    for i in range(k):
        if r.random()<.6:x=-BOXW/2+tx/2+r.randrange(4)*(6.25+tx)+r.uniform(-.3,.3);y=r.uniform(-26.5,26.5)
        else:x=r.uniform(-11.5,11.5);ty=(BOXD-43.75)/8;y=-BOXD/2+ty/2+r.randrange(8)*(6.25+ty)
        o.append((side*HALF+x,y,top))
    return o
# ================= shots: each builds its scene, keys 1..n and returns nothing =================
def s01(n):
    K.world(n,az=165,elev=44);R,=boats(n,[('sail',(-9,-103),(1.5,-88),2)]);R.scale=(1.15,)*3;boats(n,[('row',(48,-30),(42,-10),5),('far',(-60,40),(-52,58),7)]);K.air()
    c=cam(21);go(c,n,(0,(4,-134,2.6),(-6,-20,17)),(1,(9,-118,3.4),(-6,0,30)))
def s02(n):
    K.world(n,az=160,elev=46);boats(n,[('steamer',(-40,-50),(-36,10),1),('sail',(-120,-100),(-116,-80),2),('sail',(95,-60),(92,-45),3),('launch',(-110,-40),(-108,-85),4),('far',(-20,60),(-24,72),5),('sail',(150,-150),(146,-135),6)]);K.air()
    c=cam(21);go(c,n,(0,(-300,-262,60),(-80,0,24)),(1,(-280,-285,74),(-74,0,22)))
def s03(n):
    b=K.world(n,deck=False,az=160,elev=48);b.upto(16)
    for s in(-1,1):
        cr=K.Crane();crane_at(cr,s,node(16)-5);g=K.girder(10);cr.hang(g,-1.6);cr.run([(0,0,40,12),(1,18*s,46,26)],1,n)
    boats(n,[('launch',(18,-95),(10,-38),1),('sail',(-26,-52),(-20,-32),2),('sail',(52,-20),(47,0),3),('row',(-6,-10),(-3,6),4),('far',(30,55),(27,70),5)]);K.air()
    c=cam(27);go(c,n,(0,(42,-172,62),(0,0,30)),(1,(30,-148,54),(0,0,33)))
def s04(n):
    b=K.world(n,deck=False,az=160,elev=46);b.upto(8);b.grow(8,18,2,fr(n,.92),drop=14)
    for s in(-1,1):
        cr=K.Crane();creep(cr,s,node(8)-5,node(18)-7,2,fr(n,.94));cr.run([(0,0,30,20),(.12,0,45,8),(.25,0,30,20),(.37,0,45,8),(.5,0,30,20),(.62,0,45,8),(.75,0,30,20),(.87,0,45,8),(1,0,36,14)],1,n)
    boats(n,[('launch',(-30,-120),(-24,-30),1),('sail',(44,-96),(40,-70),2),('sail',(-6,-60),(-2,-36),3)]);K.air()
    c=cam(25);go(c,n,(0,(-22,-318,76),(0,0,26)),(1,(-4,-205,64),(0,0,38)))
def lookdown(P,f0,f1):
    def fn(p,i,n):
        k=H.S01(i/12);p.loc=p.J['hips']+V((0,.05*k,-.05*k));p.set('hips',K.Rx(7*k));p.add('spine',K.Rx(7*k));p.add('chest',K.Rx(5*k));p.set('neck',K.Rx(7*k),K.Rz(6*math.sin(i*.09)));p.set('head',K.Rx(9*k),K.Rz(8*math.sin(i*.09)));p.face(0,0,0,jaw=6*k,brow=6*k)
        K.reach(p,'L',V((.30,-.05,.95)).lerp(V((.42,-.22,1.10)),k),(0,0,1),(.4,-.9,0),V((.8,.6,-.4)),.15);K.reach(p,'R',V((-.30,-.05,.95)).lerp(V((-.40,-.05,1.12)),k),(0,0,1),(-.4,-.9,0),V((-.8,.6,-.4)),.15)
    return K.act(P,f0,f1,fn)
def s05(n):
    b=K.world(n,deck=False,az=215,elev=50,rv=((1,12),(1,11)));b.upto(12)
    for (s,k),o in b.pan.items():
        if s<0 and k>0:o.hide_render=True
    u=CA;z=ztop(u)+.9;x=X(1,u);S=Soup()
    for i in range(5):S.box(x+5.5,-YT-.62+i*.31,z,14,.29,.06)
    S.obj('walk',K.wood());m=fr(n,.55);P=man('worker',(x+2.6,-YT,z+.06),-90,11);H.walk(P,1,m,[(x+2.6,-YT,z+.06),(x+.55,-YT,z+.06)]);lookdown(P,m+1,n);boats(n,[('sail',(66,2),(62,22),2),('launch',(100,-60),(96,20),4)]);K.air()
    c=cam(27,9);go(c,n,(0,(x-5.2,-YT-2.6,z+4.4),(x+1.6,-YT+.35,z+.55)),(1,(x-3.6,-YT-1.7,z+2.5),(x+.8,-YT+.15,z+.62)))
def s06(n):
    b=K.world(n,deck=False,az=205,elev=50,rv=((1,19),(-1,19),(1,18)));b.upto(19);x=X(1,node(19));z=ztop(node(19))+.95
    for s in(-1,1):
        S=Soup();S.box(s*(x+4.6),-YT+1.7,z-.02,10,4.6,.08);S.obj('plat',K.wood())
    z+=.06;man('worker',(x+.55,-YT+.7,z),-38,21,K.wave,(1,n),kw=dict(S='L',look=(-x*.3,-YT-3,z+1.2)));man('villager_man',(x+.45,-YT+2.7,z),-26,8,K.wave,(1,n),kw=dict(S='R',other=False,ph=1.4),shawl=None)
    for i in range(4):man('worker',(-x-.4-(i//2)*1.2,-YT+.5+(i%2)*1.7,z),62-i*6,40+i,K.wave,(1,n),kw=dict(S='R' if i%2 else 'L',ph=i*1.1),lod=1)
    for s in(-1,1):
        cr=K.Crane();crane_at(cr,s,node(19)-24);cr.run([(0,-6*s,50,16),(1,8*s,44,20)],1,n)
    boats(n,[('sail',(0,40),(-4,62),2),('launch',(12,-60),(5,30),4)]);K.air()
    c=cam(23,14);go(c,n,(0,(x+7.4,-YT-4.8,z+2.7),(x-3.4,-YT+.5,z+.7)),(1,(x+6.9,-YT-4.0,z+2.3),(x-3.7,-YT+.75,z+.75)))
def s07(n):
    K.CLEAR[:]=[(240,-205,42),(262,-235,30)];K.world(n,az=205,elev=46);ghatfolk(1,34,2,n=n);r=random.Random(5);g=[(r.uniform(217.5,240),r.uniform(-183,-158),LAND) for i in range(15)];H.crowd(15,('villager_man','villager_woman','worker'),g,['stand','talk','look_up'],7,1,n,face=(232,-215));B.scatter(B.tufts(),[(x,y,LAND) for x,y in [(r.uniform(216,262),r.uniform(-190,-140)) for i in range(2600)]],'gr',.7,1.4);boats(n,[('steamer',(40,-70),(36,-20),1),('sail',(150,-105),(146,-88),2),('sail',(110,-50),(106,-36),3),('launch',(-20,30),(-16,-20),4),('row',(182,-84),(178,-74),5),('sail',(-60,-90),(-56,-72),6)]);K.air()
    c=cam(21);go(c,n,(0,(236,-196,13),(110,0,36)),(1,(300,-268,84),(78,0,22)))
def s08(n):
    K.world(n,az=165,elev=44);r=random.Random(3)
    for i,(x,y,z,s) in enumerate(((HALF-46,-26,122,1.35),(HALF-108,14,140,1.3),(HALF+34,34,150,1.35),(60,-6,128,1.2),(-20,30,134,1.2),(HALF-4,-60,176,1.3),(-120,10,130,1.2))):
        R=empty('bal',(x,y,z));o=K.balloon();o.parent=R;o.scale=(s,)*3;S=Soup();S.tube((0,0,-3.6*s),(0,0,-z),.07,n=6);w=S.obj('cable',P_('wire','#30353b',.6),parent=R)
        for f in range(1,n+7,6):t=f/n;R.location=(x+1.6*math.sin(f*.05+i),y,z-26*(1-H.S01(t*1.25+.15)));o.rotation_euler=(.05*math.sin(f*.07+i),.06*math.sin(f*.06+i*2),.5+.12*math.sin(f*.045+i));R.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
    K.air();c=cam(24);go(c,n,(0,(HALF-75,-128,22),(HALF-26,0,58)),(1,(HALF-88,-120,30),(HALF-52,0,98)))
def ghostpiers(n,f):
    """three heavy piers that were never built; f=[(frame, top z)]"""
    m=K.ghost();o=[]
    for i,x in enumerate((-114,0,114)):
        S=Soup();S.box(x,0,-34,15,34,32);S.box(x,0,-2,18,38,2.2);S.part(B.tube((x,-17,-34),(x,-17,-2),7.5,n=24));q=S.obj('gpier',m);o.append(q)
        key(q,'location',[(a+i*3,(0,0,z)) for a,z in f])
    return o
def s09(n):
    b=K.world(n,az=170,elev=50);ghostpiers(n,[(1,-12),(fr(n,.34),13),(fr(n,.42),12)]);R=K.steamer();f1=fr(n,.62);K.sail_to(R,(2,-128,0),(2,-66,0),1,f1,yaw=math.pi);K.wake(R,46,9,60,.25)
    for f in range(f1,n+1,3):R.location=(2,-66+2.2*H.S01((f-f1)/14),.05*math.sin(f*.13));R.keyframe_insert('location',frame=f)
    K.smoke(lambda f:(2,-128+62*min(1,max(-.9,(f-1)/f1))+3.5,14.4),n,3,.9,4,3.6,(1.2,.6),colr='#d8d5cc',seed=2);boats(n,[('sail',(-52,-86),(-54,-70),2),('sail',(60,-112),(63,-90),3),('row',(28,-60),(30,-50),6)]);K.air()
    c=cam(25);go(c,n,(0,(-88,-232,104),(2,-34,6)),(1,(-70,-196,74),(2,-24,10)))
def s10(n):
    b=K.world(n,az=165,elev=46);ghostpiers(n,[(1,12),(6,12.8),(fr(n,.30),-14)]);R=K.steamer();K.sail_to(R,(3,-72,0),(3,24,0),1,n,yaw=math.pi);K.wake(R,46,9,60,.25);K.smoke(lambda f:(3,-72+96*(f-1)/n+3.5,14.4),n,3,.9,4,2.2,(1.,-1.),colr='#d8d5cc',seed=2)
    K.pulse([(1,-60),(fr(n,.30),-20),(fr(n,.64),330),(fr(n,.65),-20),(n,300)]);boats(n,[('sail',(-52,-70),(-54,-48),2),('sail',(74,-80),(72,-62),3)]);K.air()
    c=cam(21.5);go(c,n,(0,(-232,-246,64),(-62,0,14)),(1,(-262,-262,60),(-74,0,20)))
def dropin(o,z,f0,h=46,f=None):
    """fall, land, settle"""
    x,y=o.location.x,o.location.y;show(o,f0);key(o,'location',[(f0,(x,y,z+h)),(f0+9,(x,y,z)),(f0+12,(x,y,z+h*.025)),(f0+15,(x,y,z))]);return f0+9
def s11(n):
    K.day(48,205);K.steel();K.river(n);K.banks(holes=True);K.city(near=300);K.farshore()
    for s,f in((1,3),(-1,fr(n,.42))):
        m=K.monolith(name='mono%d'%s);m.location=(s*HALF,0,9);l=dropin(m,9,f,60);S=Soup()
        for x,y in K.shafts():S.box(x,y,-9,6.3,6.3,1)
        d=S.obj('clayf',K.clay(),parent=m)
        K.dust((s*(HALF-10),-24,LAND),l,l+4,20,4.6 if s>0 else 8,3+s,a=.2);K.dust((s*(HALF+8),10,LAND+2),l,l+4,14,5 if s>0 else 9,7+s,a=.2)
    H.crowd(22,('worker','villager_man'),[(HALF+random.Random(i).uniform(-13,30),random.Random(i+50).uniform(-46,-31),LAND) for i in range(22)],['talk','look_up','stand'],2,1,n,face=(HALF,0));boats(n,[('steamer',(20,-60),(20,-30),1),('sail',(120,-20),(118,-6),2),('sail',(-60,20),(-62,34),3)]);K.air()
    c=cam(27);go(c,n,(0,(HALF+132,-36,112),(HALF-66,-6,0)),(1,(HALF+116,-32,94),(HALF-78,-5,0)))
def s12(n):
    m,d,D=site(n,az=205,elev=54);H.crowd(26,('worker','villager_man'),crewpts(6.4,26,3),['stand','talk','dig'],3,1,n);H.crowd(12,('worker',),[[(HALF-9+i*4.5,-31-i%3,LAND),(HALF+18+i*2.,-33-i%3,LAND)] for i in range(12)],'carry',5,1,n);grabs(n,m,6.4,[(3,1),(10,2),(16,0)]);K.air()
    c=cam(28);go(c,n,(0,(HALF-34,-54,46),(HALF+1,-3,4)),(1,(HALF-11,-43,29),(HALF+1,-9,4)))
def grabs(n,m,top,L,side=1,up=9.,dep=6.,per=52,ph=0):
    """buckets going up and down in shafts L=[(shaft, phase)]"""
    sh=K.shafts();out=[]
    for i,p in L:
        R,J,C=K.grab();x,y=sh[i];S=Soup();S.tube((-.15,0,0),(-.15,0,1),.03,n=5);S.tube((.15,0,0),(.15,0,1),.03,n=5);w=S.obj('gw',P_('wire','#30353b',.6))
        for f in range(1,n+1,2):t=((f+ph)/per+p/3)%1;u=H.S01(t*2.2)*(1-H.S01((t-.62)*3));z=top-dep+(up+dep)*u;R.location=(side*HALF+x,y,z);w.location=(side*HALF+x,y,z+3);w.scale=(1,1,max(1,top+17-z));R.keyframe_insert('location',frame=f);w.keyframe_insert('location',frame=f);w.keyframe_insert('scale',frame=f);C.scale=(1,)*3 if t<.62 else (.001,)*3;C.keyframe_insert('scale',frame=f)
        out.append((R,J,C))
    return out
def s13(n):
    m,d,D=site(n,az=215,elev=58,derr=False)
    for i in range(5):
        o=K.court();o.location=(HALF,-22.05+i*11.02,6.42);dropin(o,6.42,2+int(i*n*.125),34)
    H.crowd(30,('worker','villager_man'),[(HALF+BOXW/2+random.Random(i*3).uniform(1.2,8),-30+i*2,LAND) for i in range(30)],['stand','talk','look_up'],3,1,n,face=(HALF,0))
    for i,(x,y,r) in enumerate(((9.5,-21,-90),(-9.5,-23,90))):man('villager_man',(HALF+x,y,6.62),r,60+i,K.act,(1,n),kw=dict(fn=lambda p,i,n:K.reach(p,'R',(-.45,-.35,1.15+.28*math.sin(i*.35)),(-.3,-.5,.8),(0,-1,0),V((-1,.4,-.4)),.9)),lod=1)
    K.air();c=cam(29);go(c,n,(0,(HALF-5,-47,60),(HALF+1,-6.5,5)),(1,(HALF-2,-42,62),(HALF+1,-7,5)))
def s14(n):
    top=6.4;m,d,D=site(n,top,az=205,elev=62,floor=-6.5);sx,sy=K.shafts()[4];x,y=HALF+sx,sy;R,J,C=K.grab();R.rotation_euler=(0,0,math.radians(18));S=Soup();S.tube((-.18,0,0),(-.18,0,26),.035,n=6);S.tube((.18,0,0),(.18,0,26),.035,n=6);S.obj('gw',P_('wire','#30353b',.6),parent=R).location=(0,0,3)
    key(R,'location',[(1,(x,y,top-6.3)),(4,(x,y,top-6.5)),(fr(n,.75),(x,y,top+2.6)),(n+4,(x+.6,y-.3,top+3.6))]);K.jaws(J,[(1,16),(5,4)]);r=random.Random(4)
    for i in range(16):
        o=B.link(bpy.data.objects.new('drip',C.data));o.scale=(r.uniform(.05,.14),)*3;f=r.randint(4,n-6);show(o,f);z0=top-6.3+8.9*min(1,f/(n*.75));px,py=x+r.uniform(-1,1),y+r.uniform(-.7,.7);key(o,'location',[(f+k,(px,py,z0-4.9*(k/24)**2-.2)) for k in range(0,22,3)])
    for i,(a,b_,rz,an) in enumerate(((4.05,-3.2,-35,'talk'),(4.1,1.6,-60,'look_up'),(-4.0,1.9,40,'stand'),(-3.9,4.4,30,'talk'))):man('worker',(x+a,y+b_,top),rz,70+i,an,(1,n))
    K.air();c=cam(27,9);go(c,n,(0,(x-2.6,y-7.4,top+6.6),(x+.2,y+.6,top-2.2)),(1,(x-2.9,y-8.6,top+4.2),(x+.4,y+.4,top+1.9)))
def under(n,sink,flat=False,night=False):
    """the ground cut open through the middle of the box on the Kolkata bank. sink=[(frame, depth of the bottom below ground)]"""
    K.night() if night else K.day(50,190);K.steel();K.river(n,y0=0);K.banks(y0=0,holes=True);K.city(near=300,y0=40);K.farshore();yc=0.
    d1=max(d for _,d in sink);m=K.monolith(cut=True);m.location=(HALF,yc,0)
    mt=m.data.materials[0]=m.data.materials[0].copy();nt=mt.node_tree;g=B._n(nt,'ShaderNodeNewGeometry');sp=B._n(nt,'ShaderNodeSeparateXYZ');nt.links.new(g.outputs['Position'],sp.inputs[0]);q=B._n(nt,'ShaderNodeMath',operation='LESS_THAN');q.inputs[1].default_value=LAND+2.4;nt.links.new(sp.outputs[2],q.inputs[0]);nt.links.new(q.outputs[0],nt.nodes['Principled BSDF'].inputs['Alpha'])
    for f,d in sink:m.location=(HALF,yc,LAND-d+31.4);m.keyframe_insert('location',frame=f)
    st=K.strata();x0,x1=HALF-BOXW/2,HALF+BOXW/2;B.mesh('cutL',[(-300,yc,-90),(x0,yc,-90),(x0,yc,LAND),(214,yc,LAND),(214,yc,-1),(180,yc,-9),(-300,yc,-13)],[(0,1,2,3,4,5,6)],st);B.mesh('cutR',[(x1,yc,-90),(900,yc,-90),(900,yc,LAND),(x1,yc,LAND)],[(0,1,2,3)],st)
    w=B.ground('cutwater',('#33503e','#48684d','#5f7f5c'),.05,.1,.05,rough=.25);B.mesh('cutw',[(-300,yc-.02,-13),(180,yc-.02,-9),(214,yc-.02,-1),(214,yc-.02,0),(-300,yc-.02,0)],[(0,1,2,3,4)],w)
    e=B.mesh('cutM',[(x0,yc+.03,-90),(x1,yc+.03,-90),(x1,yc+.03,0),(x0,yc+.03,0)],[(0,1,2,3)],st);e.location=(0,0,0)
    v=[(x0-.3,yc+.03,-90),(x1+.3,yc+.03,-90)]
    for i in range(25):v.append((x1+.3-(x1-x0+.6)*i/24,yc+.03,0))
    bpy.data.objects.remove(e);e=B.mesh('cutM',v,[tuple(range(len(v)))],st);S=Soup();S.box(HALF,BOXD/4,-.6,BOXW,BOXD/2,.6);fl=S.obj('shaftfloor',K.clay())
    e.shape_key_add(name='Basis');ks=e.shape_key_add(name='deep')
    for i in range(2,len(v)):ks.data[i].co.z=-40
    ks.slider_max=1
    for f,d in sink:bz=LAND-d+1.0;ks.value=max(0,-bz/40);ks.keyframe_insert('value',frame=f);fl.location.z=bz;fl.keyframe_insert('location',frame=f)
    return m
def s15(n):
    sink=[(f,7+20.5*(f-1)/(n-1)+.5*math.sin(f*.5)) for f in range(1,n+1,3)]+[(n,27.5)];m=under(n,sink);dep=lambda f:7+20.5*(f-1)/(n-1);tx=(BOXW-18.75)/4
    for i in range(3):
        R,J,C=K.grab();x=HALF-BOXW/2+tx+3.125+i*(6.25+tx);S=Soup();S.tube((-.18,0,0),(-.18,0,45),.05,n=6);S.tube((.18,0,0),(.18,0,45),.05,n=6);S.obj('gw',P_('wire','#30353b',.6),parent=R).location=(0,0,3);R.scale=(1.55,)*3
        for f in range(1,n+1,2):t=((f/30)+i*.37)%1;u=H.S01(t*1.7)*(1-H.S01((t-.68)*3.6));lo=LAND-dep(f)+3.2;R.location=(x,3.2,lo+(LAND+6-lo)*u);R.keyframe_insert('location',frame=f);C.scale=(1,)*3 if .06<t<.7 else (.001,)*3;C.keyframe_insert('scale',frame=f)
    H.crowd(14,('worker',),[(HALF+BOXW/2+1.2+i*.9,1.2+(i%3)*1.4,LAND) for i in range(14)],['talk','dig','stand'],4,1,n,face=(HALF,-40));boats(n,[('sail',(190,24),(196,40),2)]);K.air()
    c=cam(28);go(c,n,(0,(HALF-13,-62,14),(HALF,0,0)),(1,(HALF-9,-66,-2),(HALF,0,-9.5)))
def s16(n):
    m=under(n,[(1,27.5),(fr(n,.3),31.4),(n,31.4)]);K.air();a=K.flats();x=HALF+BOXW/2+8.6;a.location=(x,-4.9,LAND-30);S=Soup();S.box(x,-.1,LAND-30.6,12.6,.12,30.6);sl=S.obj('slot',P_('slot','#5d4a34',.9));f=fr(n,.10);show(a,f);show(sl,f+6);key(a,'location',[(f,(x,-4.9,LAND+26)),(f+13,(x,-4.9,LAND-30.5)),(f+16,(x,-4.9,LAND-29.4)),(f+19,(x,-4.9,LAND-30.5))]);K.dust((x,-8,LAND-28),f+12,f+18,16,2.4,5,a=.18)
    H.crowd(12,('worker','villager_man'),[(HALF+BOXW/2+16+i*.9,1.2+(i%3)*1.4,LAND) for i in range(12)],['talk','stand','look_up'],4,1,n,face=(HALF+10,-40));c=cam(28);go(c,n,(0,(HALF-7,-66,-2),(HALF+3,0,-9.5)),(1,(HALF+4,-72,-5),(HALF+7.4,0,-10)))
def lamps(L,z=LAND,e=520,h=3.4):
    for x,y in L:S=Soup();S.tube((x,y,z),(x,y,z+h),.05);S.box(x,y,z+h,.34,.34,.06);S.part(B.ball(x,y,z+h-.14,.13,n=10,m=8),1);S.obj('wlamp',[P_('dark','#3a3f46',.5),P_('bulb','#ffd58a',.3,emit=30)]);K.lamp((x,y-.1,z+h-.45),e,(1,.66,.33),.2)
def s17(n):
    top=6.4;m,d,D=site(n,top,night=True);lamps([(HALF-4,-29.6),(HALF+9,-29.6),(HALF-12.8,-29.4),(HALF+14,-20),(HALF-.4,-13)],e=900);y=-31.6;f=fr(n,.62)
    for i,(x,a,rz) in enumerate(((-2.3,'dig',35),(-.3,'carry',60),(1.7,'talk',-30),(3.1,'stand',-45))):
        P=man('worker',(HALF+x,y+(i%2)*.9,LAND),rz,80+i)
        if a=='carry':H.carry(P,1,n,[(HALF-2.2,y-.9,LAND),(HALF+.1,y-1.5,LAND)])
        else:getattr(H,a)(P,1,n)
    S=Soup();r=random.Random(5)                                        # the crack: dark jagged opening along the box
    px=[(HALF-13+i*.65,-28.35-.35*abs(math.sin(i*1.7))-r.uniform(0,.3)) for i in range(42)];v=[];q=[]
    for i,(a,b_) in enumerate(px):w=.16+.26*r.random();v+=[(a,b_-w,LAND+.02),(a,b_+w,LAND+.02)]
    o=B.mesh('crack',v,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(41)],P_('void','#14100c',1.));md=o.modifiers.new('b','BUILD');md.frame_start=f;md.frame_duration=10
    st=B.stones(5,6,K.earth(),.12)
    for i in range(46):
        o=B.link(bpy.data.objects.new('clod',r.choice(st).data));s=r.uniform(.4,1.3);o.scale=(s,)*3;x=HALF+r.uniform(-12,12);g=f+r.randint(0,14);z=LAND+.08;key(o,'location',[(1,(x,-29.4-r.random()*1.4,z)),(g,o.location[:])]);key(o,'location',[(g+3,(x,-28.7,z+.35)),(g+9,(x,-28.0,z-1.8))]);key(o,'rotation_euler',[(g,(0,0,0)),(g+9,(5,2,1))])
    K.dust((HALF,-28.6,LAND),f,n,16,1.3,4,'#8a8f9c',.12);K.air(2600,'#35548a',.6)
    c=cam(31,9);go(c,n,(0,(HALF-4.6,-41.2,LAND+3.7),(HALF+.5,-29.4,LAND+.9)),(1,(HALF-2.9,-39.6,LAND+3.3),(HALF+.5,-29.2,LAND+.6)))
def jolt(n,at,A):
    """vertical jump that dies away"""
    return lambda f:0 if f<at else A*math.exp(-(f-at)/7)*abs(math.sin((f-at)*.75))
def s18(n):
    """the box carries an orange band on its top edge; a fixed rail on posts in the ground stands at the same height. The box drops, the rail stays"""
    top=LAND+1.75;D=.61;m,d,_=site(n,top,night=True);at=fr(n,.30);G=empty('fall');S=Soup();S.box(HALF,-BOXD/2-.04,top-.24,BOXW+.1,.06,.24);S.obj('band',K.orange(),parent=G);m.parent=G;d.parent=G
    key(G,'location',[(1,(0,0,0)),(at,(0,0,0)),(at+3,(0,0,-D)),(at+5,(0,0,-D+.05)),(at+7,(0,0,-D)),(at+9,(0,0,-D+.02)),(at+11,(0,0,-D))]);S=Soup();y=-BOXD/2-.42
    for q in(-2.6,.7,4.0):S.box(HALF+q,y,LAND,.14,.14,1.95)
    S.box(HALF+.7,y-.09,top-.12,7.2,.05,.13);S.obj('rail',P_('chalkw','#fbf8ec',.7))
    lamps([(HALF-4.6,-29.6),(HALF+5.6,-29.4),(HALF+13.5,-22)],e=900)
    for i,(x,k,sd) in enumerate(((-1.25,'worker',91),(2.1,'villager_man',92))):man(k,(HALF+x,-27.0,top),(16,-22)[i],sd,K.startle,(1,n),G,kw=dict(at=at,look=(HALF+.4,-29.5,LAND+.6)),shawl=None)
    man('worker',(HALF+4.7,-29.6,LAND),-50,93,K.startle,(1,n),kw=dict(at=at+2,look=(HALF+1,-27.4,LAND+1)));K.dust((HALF-3,-27.9,LAND+.1),at,at+8,20,.9,4,'#8a8f9c',.14);K.dust((HALF+3.5,-27.9,LAND+.1),at,at+8,18,.9,9,'#8a8f9c',.14);K.air(2600,'#35548a',.6)
    c=cam(33,8);B.move(c,[(0,(HALF-2.7,-37.4,LAND+3.2),(HALF+.8,-27.6,LAND+1.95)),(1,(HALF-1.9,-36.5,LAND+3.0),(HALF+.8,-27.6,LAND+1.7))],1,n);shakecam(c,at,n,.10)
def shakecam(c,at,n,A):
    for f in range(at,min(n,at+26)+1):
        bpy.context.scene.frame_set(f);k=A*math.exp(-(f-at)/6);c.location=c.location+V((k*.6*math.sin(f*2.3),0,k*math.sin(f*3.1+1)));c.keyframe_insert('location',frame=f)
def s19(n):
    site(n,LAND+.02,night=True);x,y=HALF-4,-33.;z=LAND;S=Soup();S.box(x,y,z,1.5,.8,.46)
    for i in range(4):S.box(x,y-.41,z+.02+i*.115,1.52,.03,.10)
    for q in(-.72,.72):S.box(x+q,y-.44,z,.09,.04,.46)
    S.obj('crate',K.wood());z+=.46;at=6;r=random.Random(2);items=[(K.teaglass(),-.42,-.22),(K.teaglass(),-.16,-.25),(K.teaglass(),.08,-.20),(K.lantern(),.44,-.05)]
    for i,(o,a,b_) in enumerate(items):
        o.scale=(1.75,)*3 if i<3 else (1.45,)*3
        for f in range(1,n+1):
            h=0;t=f-at-i
            for hop,(A,L) in enumerate(((.17,11),(.09,8),(.10,9),(.04,6))):
                s0=(0,12,21,31)[hop]
                if s0<=t<s0+L:h=A*4*(t-s0)/L*(1-(t-s0)/L)
            o.location=(x+a+.03*max(0,min(1,t/20))*(-1)**i,y+b_,z+h);o.rotation_euler=(h*1.6*math.sin(f*.9+i),h*1.9*math.cos(f*.8+i),0);o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
    L=K.lamp((x+.44,y-.05,z+.55),60,(1,.6,.25),.12)
    man('worker',(x-.55,y+1.25,LAND),-4,95,K.startle,(1,n),kw=dict(at=at-1,look=(x,y-.1,z)));man('villager_man',(x+.75,y+1.5,LAND),-22,96,K.startle,(1,n),kw=dict(at=at+1,look=(x,y-.1,z)),shawl=None);K.sparks((x,y-.1,z+.02),[at+1,at+13],14,3,.006,.9,(0,-.2,1),1.4,16,P_('drops','#c97a34',.15));K.dust((x,y+3.4,LAND),at,at+8,16,1.2,6,'#8a8f9c',.12);lamps([(x-2.6,y+2.6),(x+3.2,y+2.4)],e=700);K.air(2600,'#35548a',.6)
    c=cam(34,5.6);go(c,n,(0,(x-.7,y-3.4,z+.95),(x+.02,y+.35,z+.36)),(1,(x-.45,y-3.0,z+.9),(x+.02,y+.35,z+.36)));shakecam(c,at,n,.05)
def seesaw(n,tied,bk):
    """a long plank over a block at the river's edge, the half-built bridge behind it in the same pose"""
    K.CLEAR[:]=[(223,-146+i*16,15) for i in range(9)]+[(260,-60,30),(256,-110,24)];b=K.world(n,deck=False,az=195,elev=48);b.upto(bk)
    for (s,k),o in b.pan.items():
        if k<-bk:o.hide_render=True
    x,y=213.4,-152.;z=LAND+.4;S=Soup();S.box(x+.2,y,LAND,.75,1.0,.62);S.obj('block',K.concrete());R=empty('plank',(x+.2,y,LAND+.72));S=Soup();S.box(0,0,-.05,5.5,.62,.10)
    for q in(-2.6,-1.,1.,2.6):S.box(q,0,.05,.10,.66,.05)
    S.obj('pl',K.wood(),parent=R);return R,x+.2,y
def s20(n):
    R,x,y=seesaw(n,False,1)
    for f in range(1,n+1,2):R.rotation_euler=(0,math.radians(5.2*math.sin(f*.17)*(.35+.65*math.exp(-f/26))),0);R.keyframe_insert('rotation_euler',frame=f)
    def bal(p,i,n):
        w=math.sin(i*.17+.5);p.add('spine',K.Ry(5*w))
        for S,a in H.SD:K.reach(p,S,V((a*(.66),-.12,1.36+.14*w*a)),(0,-.3,1),(a*.9,-.4,.1),V((a*.5,.9,-.3)),.12,False)
        p.face(0,0,0,jaw=3+3*math.sin(i*.3),brow=3)
    man('worker',(-2.1,0,.06),14,101,K.act,(1,n),R,kw=dict(fn=bal));man('worker',(2.1,0,.06),-14,102,K.act,(1,n),R,kw=dict(fn=bal));boats(n,[('sail',(176,24),(170,42),3)]);K.air()
    c=cam(26,16);go(c,n,(0,(x-1.0,y-9.2,LAND+2.4),(x+.45,y+4.4,LAND+3.6)),(1,(x-.5,y-8.2,LAND+2.2),(x+.3,y+5.4,LAND+3.3)))
def s21(n):
    b=K.world(n,deck=False,az=170,elev=46);b.upto(0,anchor=False);b.end[1].hide_render=True
    for (s,k),o in b.pan.items():
        if s<0:o.hide_render=True
    for o in(b.tow[-1],b.end[-1]):o.hide_render=True
    t=b.tow[1];fz=fr(n,.40);t.data.materials[0]=m=K.steel().copy();nt=m.node_tree;g=B._n(nt,'ShaderNodeNewGeometry');sp=B._n(nt,'ShaderNodeSeparateXYZ');nt.links.new(g.outputs['Position'],sp.inputs[0]);q=B._n(nt,'ShaderNodeMath',operation='LESS_THAN');nt.links.new(sp.outputs[2],q.inputs[0]);nt.links.new(q.outputs[0],nt.nodes['Principled BSDF'].inputs['Alpha']);K.nkey(q.inputs[1],[(1,14),(fz,TOP:=K.TT+4)])
    D=[]
    for s in(-1,1):o=K.derrick(13,10);o.rotation_euler=(0,0,math.radians(90*s-60));o.scale=(1.2,)*3;key(o,'location',[(1,(HALF,s*YT,13)),(fz,(HALF,s*YT,K.TT+1))],lin=True)
    b.grow(0,6,fz+2,n-3,side=1,drop=10,anchor=(0,6));H.crowd(30,('worker','villager_man'),[(HALF+random.Random(i).uniform(-13,34),random.Random(i+9).uniform(-48,-30),LAND) for i in range(30)],['look_up','talk','stand','dig'],3,1,n);boats(n,[('sail',(180,-70),(176,-44),2),('sail',(150,-20),(146,2),3)]);K.air()
    c=cam(24);go(c,n,(0,(HALF-34,-112,14),(HALF,0,28)),(.4,(HALF-30,-128,40),(HALF,0,50)),(1,(HALF-20,-168,52),(HALF,0,44)))
def s22(n):
    x=X(1,-AA);K.day(50,205);K.steel();K.river(n);yc=-16.6;K.quads('land',[(214,3000,yc,2600)],LAND,K.earth());st=K.strata();B.mesh('cut',[(150,yc,-70),(900,yc,-70),(900,yc,LAND),(150,yc,LAND)],[(0,1,2,3)],st);K.city(near=372,y0=30);K.farshore();b=K.Bridge(1.6,False);b.upto(12)
    S=Soup();S.box(x,yc-.02+.1,-20,16.4,.5,25);S.box(x,yc-.4,LAND-.1,17.4,1.5,1.0);S.obj('anch',K.concrete());S=Soup()                                     # the anchor foundation, seen in the cut
    for q in(-1,1):S.box(x+q*3.9,yc-.2,-18.6,4.9,.12,16)
    S.obj('wells',K.clay());g=empty('arm',(0,0,0));f1=fr(n,.34)
    S=Soup();S.laced((x,yc-1.2,LAND+1.4),(x,yc-1.2,37),2.2,1.4,1.7,bar=.16);S.box(x,yc-1.2,LAND+.5,3.4,1.5,1.7);S.laced((x-13,yc-1.2,43.6),(x,yc-1.2,37),1.9,1.3,1.7,bar=.16);S.laced((x-13,yc-1.2,24),(x,yc-1.2,22.5),1.7,1.2,1.7,bar=.16);S.laced((x-13,yc-1.2,33.4),(x,yc-1.2,37),1.5,1.,1.7,bar=.14);S.laced((x-13,yc-1.2,33.4),(x,yc-1.2,22.5),1.5,1.,1.7,bar=.14);S.laced((x-13,yc-1.2,24),(x-13,yc-1.2,43.6),1.5,1.,1.7,bar=.14);S.obj('armend',K.steel(),parent=g);key(g,'location',[(1,(0,0,5)),(f1,(0,0,.0)),(f1+3,(0,0,.18)),(f1+6,(0,0,0))])
    tie=[]                                                                         # four long ties come up out of the ground and lock on
    for i,q in enumerate((-1.25,-.55,.55,1.25)):S=Soup();S.beams([(x+q,yc-1.0,-17.5)],[(x+q,yc-1.0,LAND+2.7)],.34,.5);S.part(K.ring((x+q,yc-1.0,LAND+2.9),.32,.14),0);o=S.obj('tie',K.orange());f=f1+6+i*3;key(o,'location',[(1,(0,0,-9)),(f,(0,0,-9)),(f+8,(0,0,.3)),(f+11,(0,0,0))]);show(o,f)
    f=f1+27;S=Soup();S.part(B.tube((x-1.9,yc-1.0,LAND+2.9),(x+1.9,yc-1.0,LAND+2.9),.2,n=16));o=S.obj('pin',P_('chrome','#dfe6ea',.12,metal=.95));f=min(f,n-10);show(o,f);key(o,'location',[(f,(-4.5,0,0)),(f+7,(0,0,0))]);K.sparks((x+1.4,yc-1.4,LAND+2.9),[f+6],26,4,.05,7,(.4,-.6,.6),1.2,16)
    for i,(a,rz,an) in enumerate(((-5.4,50,K.haul),(-6.9,60,K.haul),(5.2,-35,'look_up'),(6.6,-50,'talk'))):man('worker',(x+a,yc+1.2,LAND),rz,110+i,an,(1,n))
    K.air();c=cam(27);go(c,n,(0,(x-11,yc-44,15),(x-1,yc,7)),(1,(x-7,yc-33,8),(x-.6,yc,.8)))
def s23(n):
    b=K.world(n,deck=False,az=165,elev=46);b.upto(6)
    for (s,k),o in b.pan.items():
        if s<0:o.hide_render=True
    for o in(b.tow[-1],b.end[-1]):o.hide_render=True
    b.grow(6,14,1,fr(n,.9),side=1,drop=12);cr=K.Crane();creep(cr,1,node(6)-4,node(14)-6,1,fr(n,.92));cr.run([(0,0,45,8),(.2,0,30,20),(.32,0,45,8),(.5,0,30,20),(.62,0,45,8),(.8,0,30,20),(1,0,42,10)],1,n);K.pulse([(1,-900),(2,-900)])
    S=Soup();x=X(1,-AA)
    for y in(-YT,YT):S.box(x,y,-3,6,6,11)
    S.obj('hold',K.orange());boats(n,[('launch',(60,-70),(58,0),1),('sail',(110,-60),(106,-42),2),('sail',(20,-20),(24,0),3)]);K.air();c=cam(24);go(c,n,(0,(96,-196,30),(208,0,34)),(1,(70,-214,34),(182,0,36)))
def s24(n):
    R,x,y=seesaw(n,True,9);S=Soup();S.box(x+2.45,y,LAND-.1,.16,.86,.72);S.obj('stake',K.wood());S=Soup()
    for q in(-.16,0,.16):S.part(K.ring((x+2.45+q*.6,y,LAND+.42),.42,.035,'x'))
    S.obj('tie',P_('rope','#b89a63',.9))
    for f in range(1,n+1,2):R.rotation_euler=(0,math.radians(-.6+.8*math.sin(f*.45)*math.exp(-f/20)),0);R.keyframe_insert('rotation_euler',frame=f)
    P=H.person('worker',101);P.root.parent=R;m=fr(n,.55);H.walk(P,1,m,[(-.9,0,.06),(-2.2,0,.06)])
    def bal(p,i,n):
        w=math.sin(i*.42)*math.exp(-i/16);k=H.S01(i/6);p.add('spine',K.Ry(9*w))
        for S,a in H.SD:K.reach(p,S,V((a*(.3+.42*k),-.12,.95+(.55+.2*w*a)*k)),(0,-.3,1),(a*.9,-.4,.3),V((a*.5,.9,-.3)),.12,False)
        p.look(V((1.4,-3,1.5)),.7*k);p.face(0,0,0,jaw=6*k,brow=6*k)
    K.act(P,m+1,n,bal)
    for f,a in((m,-90),(m+9,-22),(n+1,-22)):P.root.rotation_euler=(0,0,math.radians(a));P.root.keyframe_insert('rotation_euler',frame=f)
    man('villager_man',(x+2.9,y+1.1,LAND),-35,104,'talk',(1,n),shawl=None);boats(n,[('sail',(176,24),(170,42),3)]);K.air()
    c=cam(26,16);go(c,n,(0,(x-.9,y-9.0,LAND+2.4),(x+.3,y+4.4,LAND+3.5)),(1,(x-1.0,y-8.0,LAND+2.2),(x+.1,y+5.4,LAND+3.2)))
def s25(n):
    b=K.world(n,deck=False,az=200,elev=50,rv=((1,6),(1,7),(1,8)));b.upto(8);u0,u1=node(5)+2,node(6)+9;cr=K.Crane();creep(cr,1,u0,u1,1,n);g=K.girder(11);cr.hang(g,-1.7);g.rotation_euler=(0,0,.5);cr.run([(0,-28,46,14),(.5,-10,40,12),(1,6,34,9)],1,n)
    for i,(dx,y,rz) in enumerate(((4.3,-2.9,-14),(4.4,2.7,10))):man('worker',(dx,y,1.88),90+rz,120+i,'point' if i==0 else 'stand',(1,n),cr.R,**(dict(kw=dict(target=(X(1,node(8)),-6,ztop(node(8))+6))) if i==0 else {}))
    x=X(1,node(8));z=ztop(node(8))+.85;up=lambda d:ztop(node(8)-d)+.92;man('worker',(x+1.2,-YT-.1,up(1.2)),-60,124,K.wave,(1,n),kw=dict(S='L'));man('worker',(x+3.0,-YT+.2,up(3.0)),-40,125,'look_up',(1,n));boats(n,[('sail',(120,10),(116,30),2),('launch',(60,-60),(56,20),4)]);K.air()
    X0=X(1,u0);c=cam(28,16);go(c,n,(0,(X0-38,-27,ztop(u0)+7),(X0-7,-1,ztop(u0)+3.2)),(1,(X0-41,-22,ztop(u0)+2.5),(X0-15,-1,ztop(u0)-.6)))
def fly(P,Q,at,every,n,k=17,r=.05):
    """hot rivets tossed by P into the tin of Q. returns catch frames"""
    out=[]
    for f in range(at-every,n,every):
        if f+k<2:continue
        o=K.rivet(r,.17);a=wp(P,(-.30,-.62,1.36));b=wp(Q,(.33,-.60,1.36));show(o,max(1,f),f+k+1);K.toss(o,a,b,f,f+k,.75,1.3);out.append(f+k)
    return out
def gang(n,at=(0,0,60),anim=True,seed=130,hits=None):
    """a riveting gang on the level chord: fire, thrower, catcher, two men closing a rivet. at = top of the chord"""
    x,y,z=at;R=chordset(16,skip=lambda a,b:abs(a+.45)<.05 and abs(b+.32)<.12);R.location=at;bpy.context.view_layer.update();return R
def s26(n):
    b=K.world(n,deck=False,az=215,elev=50);b.upto(16);b2=b;x,y,z=-40,-48,64;gang(n,(x,y,z));A=man('worker',(x-.42,y+.28,z+.04),14,131);h=H.chisel(A,1,n,(0.,-.50,.05));p=A.root.matrix_world@V((0,-.50,.05));hr=K.rivet(.045);hr.location=p;C=man('villager_man',(x+.62,y-.30,z+.04),-104,132,shawl=None);h2=H.chisel(C,5,n,(0.,-.62,.05));K.sparks(tuple(p+V((0,0,.05))),h or [10,26,42],34,2,.017,3.6,(-.1,-.7,.55),1.1,15)
    q=C.root.matrix_world@V((0,-.62,.05));o=K.rivet(.045);o.location=q;K.sparks(tuple(q+V((0,0,.05))),h2 or [14,30],18,5,.015,2.9,(-.3,-.6,.5),1.1,13)
    zp=z-.02;D=man('worker',(x+2.9,y+2.6,zp),-52,133);K.thrower(D,1,n,14);br=K.brazier();br.location=(x+3.25,y+1.75,zp);K.lamp((x+3.25,y+1.75,zp+1.1),40);Q=man('worker',(x-.9,y+2.5,zp),52,134);cf=fly(D,Q,14,34,n);K.catcher(Q,1,n,cf,wp(D,(0,-.3,1.4)))
    cr=K.Crane();cr.R.rotation_euler=(0,0,math.pi);S=Soup();S.beams([(x+30,y+30+s*YT,z+3) for s in(-1,1)],[(x-60,y+30+s*YT,z+3) for s in(-1,1)],1.2,1.6);S.obj('chords',K.steel());key(cr.R,'location',[(1,(x+15,y+30,z+3.8)),(n,(x+6.5,y+30,z+3.8))]);g=K.girder(9);cr.hang(g,-1.6);cr.run([(0,20,42,10),(1,-10,36,13)],1,n);boats(n,[('sail',(-60,-10),(-62,10),2),('launch',(-20,-30),(-24,40),4)]);K.air()
    c=cam(33,6.5);go(c,n,(0,(x-2.5,y-4.4,z+1.85),(x+.35,y+.7,z+.75)),(1,(x-2.0,y-4.0,z+1.75),(x+.12,y+.7,z+.76)))
def s27(n):
    K.day(48,205);K.steel();K.river(n);K.banks(holes=False);K.city(near=300,y0=-60);K.farshore();x0,y0=262,-150;R=empty('train',(x0,y0,LAND));q=math.radians(96);R.rotation_euler=(0,0,q);S=Soup()
    for s in(-.78,.78):S.beams([(-160,s,-.0)],[(160,s,-.0)],.09,.16)
    for i in range(420):S.box(-160+i*.76,0,-.12,.26,2.6,.12,m=1)
    tr=S.obj('track',[K.steel(),K.wood()]);tr.location=(x0,y0,LAND+.12);tr.rotation_euler=(0,0,q);T_=empty('roll',(0,0,0),R);l=K.loco();l.parent=T_;l.location=(-7.5,0,.2);l.rotation_euler=(0,0,0)
    for i in range(10):
        m=B.ground('stk%d'%i,('#5a3a2c','#70493a','#875c49'),.8,.2,.02,rough=.4);nt=m.node_tree;b=nt.nodes['Principled BSDF'];old=b.inputs['Base Color'].links[0].from_socket;mx=B._n(nt,'ShaderNodeMix',data_type='RGBA');nt.links.new(old,mx.inputs[6]);mx.inputs[7].default_value=B.rgb('#eef4f8');nt.links.new(mx.outputs[2],b.inputs['Base Color']);w=K.wagon();w.parent=T_;w.location=(3.6+i*8.7,0,.2);s=K.steelstack(m);s.parent=w
        if i>0:
            f=4+int((9-i)*(n*.72)/9);K.nkey(mx.inputs[0],[(f,0),(f+3,1)]);K.nkey(b.inputs['Metallic'],[(f,0),(f+3,.35)]);key(s,'location',[(f,(0,0,0)),(f+3,(0,0,.75)),(f+7,(0,0,0))])
            b.inputs['Emission Color'].default_value=B.rgb('#ffd9a0');K.nkey(b.inputs['Emission Strength'],[(f-1,0),(f+2,1.6),(f+9,.05)])
    key(T_,'location',[(1,(6,0,0)),(n,(-1.5,0,0))],lin=True);bpy.context.view_layer.update();M=R.matrix_world;K.smoke(lambda f:tuple(M@V((6-7.5*(f-1)/n-12.2,0,5.1))),n,3,.4,4,3.,(1.5,1.),colr='#d8d5cc');ps=[tuple(M@V((2+i*5.2,3.4+(i%2)*1.1,0))) for i in range(14)]+[tuple(M@V((2+i*7.2,-3.9-(i%2)*1.1,0))) for i in range(10)];H.crowd(24,('worker','villager_man'),ps,['stand','talk','look_up'],6,1,n,face=tuple(M@V((30,0,0))));K.air()
    c=cam(28);go(c,n,(0,tuple(M@V((-24,9.5,10.5))),tuple(M@V((22,-1.2,.5)))),(1,tuple(M@V((-19,10.5,13.5))),tuple(M@V((22,-1.2,.0)))))
def s28(n):
    K.day(44,215,4.6,fill=.8);ox,oy=600,0;K.quads('floor',[(400,900,-300,500)],0,K.earth());S=Soup()
    for y in(6,18,30,42):
        for x in(-9,9):S.laced((ox+x,oy+y,0),(ox+x,oy+y,11),1.1,.9,1.3,bar=.1)
        S.laced((ox-9,oy+y,11),(ox,oy+y,14.5),.9,.7,1.3,bar=.09);S.laced((ox+9,oy+y,11),(ox,oy+y,14.5),.9,.7,1.3,bar=.09)
    S.obj('shed',K.steel());B.mesh('roof',[(ox-10,oy+20,11.2),(ox,oy+20,15),(ox+10,oy+20,11.2),(ox-10,oy+46,11.2),(ox,oy+46,15),(ox+10,oy+46,11.2)],[(0,1,4,3),(1,2,5,4)],P_('roof','#9a5a44',.8));pr=K.cityprotos();B.scatter([pr[5],pr[6],pr[8]],[(ox-110+i*22+7*(i%2),oy+80+(i*37)%60,0) for i in range(12)],'works',1.1,1.5);S=Soup();S.box(ox,oy+40,0,13,7,8,m=0);S.box(ox,oy+36.45,.6,4.4,.2,3.6,m=1);S.box(ox,oy+36.3,4.2,5.2,.5,.6,m=2)
    for q in(-5,5):S.part(B.lathe(ox+q,oy+44,[(1.4,8),(1.0,27),(1.25,27.4)],16),0)
    S.obj('furnace',[K.brick(),K.glow('glow','#ff7810',1.1),K.steel()]);S=Soup()
    for i in range(44):S.part(B.tube((ox-1.2,oy-3+i*.9,.72),(ox+1.2,oy-3+i*.9,.72),.15,n=14),0)
    for q in(-1.35,1.35):S.box(ox+q,oy+16,.3,.26,40,.62,m=1)
    S.obj('rollers',[P_('chrome','#dfe6ea',.12,metal=.95),K.steel()]);m=B.ground('hotsteel',('#f04c00','#ff7a10','#ffa430'),1.4,.1,.01);b=m.node_tree.nodes['Principled BSDF'];m.node_tree.links.new(b.inputs['Base Color'].links[0].from_socket,b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.8;m.node_tree.links.remove(b.inputs['Base Color'].links[0]);b.inputs['Base Color'].default_value=(.02,.004,0,1)
    for j,(a,c_) in enumerate(((27,3.2),(47,24))):
        S=Soup();S.box(0,0,.88,.95,13,.10);S.box(0,0,.98,.10,13,.55);S.box(0,0,1.53,.95,13,.10);o=S.obj('hotbeam',m);key(o,'location',[(1,(ox,oy+a,0)),(n,(ox,oy+c_,0))],lin=True)
        for q in(-3,3):l=K.lamp((0,q,2.3),420,(1,.42,.1),.6);l.parent=o
    K.sparks(lambda f:(ox+.5,oy+27-23.8*f/n-6,1.0),range(2,n,5),16,3,.018,3.6,(.4,-.3,.9),1.2,18)
    for i,(x,y,rz) in enumerate(((-2.5,1.6,62),(-2.6,6.4,70),(2.5,3.6,-60),(2.7,9.6,-70),(-2.8,13,80))):man('worker',(ox+x,oy+y,0),rz,140+i,K.hold,(1,n),kw=dict(a=(-.02,-.62,.92),b=(.16,-.30,1.05),amp=.05,sp=.16));bar(ox+x,oy+y,rz)
    c=cam(30,9);go(c,n,(0,(ox-3.9,oy-6.6,3.1),(ox+.1,oy+7,1.75)),(1,(ox-3.0,oy-5.6,2.7),(ox+.1,oy+6.6,1.65)))
def bar(x,y,rz,z=0.):
    a=math.radians(rz);M=B.Matrix.Translation((x,y,z))@B.Matrix.Rotation(a,4,'Z');S=Soup();S.tube(tuple(M@V((.30,-.02,1.14))),tuple(M@V((-.24,-1.35,.80))),.02,m=0);S.obj('bar',P_('dark','#3a3f46',.5))
def s29(n):
    K.day(50,205);K.steel();K.river(n);K.banks(holes=False);K.city(near=290,y0=60);K.farshore();x,y0=236,-165;S=Soup();L=99.;z=LAND+.18
    S.box(x,y0+L/2,z,1.3,L,1.5)
    for y in np.arange(y0+6.2,y0+L-2,12.375):
        for s in(-1,1):S.box(x+s*.67,y,z+.12,.05,2.6,1.26);S.rivets([(x+s*.70,y+a,z+.24+h) for a in np.arange(-1.2,1.21,.2) for h in(0,.2,.4,.6,.8,1.)],(s,0,0),.034,n=7)
    ys=np.arange(y0+.2,y0+L,.3)
    for s in(-1,1):
        for h in(.1,1.4):S.rivets([(x+s*.65,y,z+h) for y in ys],(s,0,0),.034,n=7)
        S.rivets([(x+s*.55,y,z+1.5) for y in ys],(0,0,1),.034,n=7)
    S.obj('longchord',K.steel());S=Soup()
    for y in np.arange(y0+3,y0+L,8):S.box(x,y,LAND,2.4,.5,.18)
    S.obj('trestles',K.wood());S=Soup();S.box(0,.5,0,.16,1,.012);t=S.obj('tape',P_('tape','#ffcf3a',.4,emit=.25));t.location=(x-.12,y0+L,z+1.515);f1=fr(n,.86)
    S=Soup();S.part(B.tube((-.09,0,0),(.09,0,0),.24,n=26),0);S.part(B.tube((-.10,0,0),(.10,0,0),.07,n=14),1);rl=S.obj('reel',[P_('jackred','#cf5a26',.45),P_('brass','#c9a048',.3,metal=.8)])
    # the tape runs from the near end to the far end; the camera chases the reel
    for f in range(1,n+1):u=.10+.89*B.ease(min(1,(f-1)/(f1-1)));t.location=(x-.12,y0+.2,z+1.515);t.scale=(1,L*u,1);t.keyframe_insert('scale',frame=f);t.keyframe_insert('location',frame=f);rl.location=(x-.12,y0+.2+L*u,z+1.74);rl.rotation_euler=(-L*u/.24,0,0);rl.keyframe_insert('location',frame=f);rl.keyframe_insert('rotation_euler',frame=f)
    for i in range(8):man('worker' if i%3 else 'villager_man',(x+1.45*(1 if i%2 else -1),y0+9+i*10.6,LAND),(-30 if i%2 else 30),150+i,'point' if i%4==1 else ('stand','talk')[i%2],(1,n),**(dict(kw=dict(target=(x,y0+14+i*10.6,z+1.5))) if i%4==1 else {}))
    S=Soup();S.box(x,y0+L+1.2,LAND,2.6,1.3,.75);S.obj('step',K.wood());man('master',(x+.55,y0+L+1.0,LAND+.75),-14,2,'talk',(1,n));man('worker',(x-.55,y0+L+1.0,LAND+.75),16,160,'point',(1,n),kw=dict(target=(x-.1,y0+L-.3,z+1.5)));K.air();c=cam(27);k=[]
    for i in range(9):u=.10+.89*B.ease(min(1,i/8/.86));k.append((i/8,(x-2.4+.9*i/8,y0+L*u-7.6+1.2*i/8,z+3.5),(x-.1,y0+L*u+1.4,z+1.35)))
    B.move(c,k,1,n,e=lambda q:q)
def s30(n):
    """the end of the chord against the end stop: a gap of 2 mm, and a coin 2 mm thick slides in. Real size, seen from 20 cm"""
    K.day(48,205);K.steel();K.river(n);K.banks(holes=False);K.city(near=290,y0=60,x1=520);K.farshore();x,y,z=236,-60,LAND+2.5;S=Soup();S.box(x,y-2,z-1.5,1.3,4,1.5);S.box(x,y-.16,z,.9,.30,.012);S.rivets([(x+a,y+b_,z+.012) for a in np.arange(-.4,.41,.1) for b_ in(-.06,-.16,-.26)],(0,0,1),.017,n=20);S.obj('end',K.steel(),True,.6)
    S=Soup();S.box(x,y+.002+.06,z-.30,.9,.12,.34,m=0);S.obj('stop',[P_('stopbrass','#a9925c',.32,metal=.75,bump=.05)]);S=Soup();S.box(x-.045,y-.6,z+.0125,.028,1.199,.0009,m=0)
    for i in range(60):S.box(x-.045+(.006 if i%5 else 0),y-.0005-i*.01,z+.0134,.016 if i%5 else .027,.0011,.0002,m=1)
    S.obj('tape',[P_('tape2','#ffd24a',.35),P_('dark','#3a3f46',.5)]);S=Soup();S.part(B.tube((0,-.00093,0),(0,.00093,0),.0128,n=48),0);S.part(K.ring((0,-.00093,0),.0118,.00035),0)
    o=S.obj('coin',P_('copper','#c8703a',.28,metal=.9),True,.5);f=fr(n,.30);key(o,'location',[(1,(x+.022,y+.001,z+.075)),(f,(x+.022,y+.001,z+.060)),(f+12,(x+.022,y+.001,z+.0085)),(f+15,(x+.022,y+.001,z+.0095)),(n,(x+.022,y+.001,z+.0085))]);key(o,'rotation_euler',[(1,(0,-1.6,0)),(f+12,(0,0,0)),(n,(0,.1,0))]);g=K.lamp((x+.02,y+.0,z-.25),.4,(1,.85,.6),.02)
    c=cam(50,11,.004);go(c,n,(0,(x-.13,y-.24,z+.21),(x+.004,y-.004,z+.02)),(1,(x-.075,y-.135,z+.105),(x+.012,y-.002,z+.014)))
def s31(n):
    b=K.world(n,deck=False,az=165,elev=46);b.upto(12);f1=fr(n,.80);b.grow(12,19,3,f1,drop=12)
    for s in(-1,1):
        cr=K.Crane();creep(cr,s,node(12)-4,node(19)-6,1,f1+4);cr.run([(0,0,46,8),(.12,0,32,18),(.24,0,46,8),(.38,0,32,18),(.5,0,46,8),(.62,0,32,18),(.76,0,46,8),(1,0,56,10)],1,n);o=b.pan[(s,20)];show(o,f1+2);key(o,'location',[(f1+2,(s*2.0,0,13)),(f1+8,(s*2.0,0,1)),(f1+11,(s*2.0,0,0))])
    boats(n,[('sail',(-14,-60),(-10,-32),2),('launch',(26,-90),(20,-10),1),('sail',(44,10),(40,34),3)]);K.air();c=cam(25);go(c,n,(0,(-34,-205,40),(0,0,36)),(1,(-14,-104,50),(0,0,46)))
def s32(n):
    K.day(50,205);K.steel();K.river(n);K.banks(holes=True);K.city(near=470,x1=900,dens=.9);K.city(sides=(-1,),near=250,seed=6);K.farshore();b=K.Bridge(2.6,False);b.upto(12);K.piers();G=empty('half',(262,-60,-32.4));G.rotation_euler=(0,0,math.radians(0))
    for k in range(NC+1,NC+NS+1):o=B.link(bpy.data.objects.new('hp',b.pan[(1,k)].data));o.parent=G
    S=Soup()
    for i in range(9):
        for y in(-YT,YT):S.box(262+i*10.7,-60+y,LAND,2.2,2.2,2.2)
    S.obj('blocks',K.wood());r=random.Random(2);pts=[(265+i*4.35,-206+j*6.4+r.uniform(-.4,.4),LAND) for j in range(20) for i in range(20)];E=K.elephants(pts,n,3,math.radians(0));print('ELEPHANTS',len(E))
    for i,e in enumerate(E):j=i//20;f=1+int(j*n*.022);show(e,f);s=e.scale[0];key(e,'scale',[(f,(s*.05,)*3),(f+4,(s*1.12,)*3),(f+7,(s,)*3)])
    H.crowd(10,('worker',),[(258,-200+i*13,LAND,1.3) for i in range(10)],['stand','talk'],5,1,n);K.air();c=cam(27);go(c,n,(0,(259,-213,8.6),(297,-120,7)),(1,(252,-254,62),(305,-114,2)))
def s33(n):
    b=K.world(n,deck=False,az=215,elev=48);b.upto(19);x,y,z=0,-46,62;S=Soup();S.box(x-2.55,y+4.6,z-1.6,.9,12.4,4.9);S.box(x-1.6,y+4.6,z-.95,1.2,12.3,.18);S.box(x-1.2,y+4.6,z+.62,1.9,12.3,.12)
    for yy in np.arange(y-1.3,y+10.8,.4):S.rivets([(x-2.09,yy,z+h) for h in(-1.4,-1.2,2.9,3.1)],(1,0,0),.04,n=8);S.rivets([(x-2.55+a,yy,z+3.3) for a in(-.3,.3)],(0,0,1),.04,n=8)
    S.rivets([(x-2.55+a,y-1.6,z+h) for a in(-.32,0,.32) for h in np.arange(-1.4,3.2,.25)],(0,-1,0),.04,n=8);S.obj('bulk',K.steel());S=Soup();S.box(x+1.35,y+4.6,z-1.6,1.1,12.4,4.9)
    for yy in np.arange(y-1.3,y+10.8,.4):S.rivets([(x+.80,yy,z+h) for h in(-1.4,-1.2,2.9,3.1)],(-1,0,0),.04,n=8);S.rivets([(x+1.35+a,yy,z+3.3) for a in(-.35,.35)],(0,0,1),.04,n=8)
    S.rivets([(x+1.35+a,y-1.6,z+h) for a in(-.4,0,.4) for h in np.arange(-1.4,3.2,.25)],(0,-1,0),.04,n=8);S.laced((x+1.9,y-1,z-.6),(x+13,y-1,z-.6),1.5,1.2,1.4,bar=.12);S.laced((x+1.9,y-1,z+2.2),(x+13,y-1,z+2.2),1.5,1.2,1.4,bar=.12);mv=S.obj('bulk2',K.steel());f0,f1=fr(n,.22),fr(n,.72);D=.30
    key(mv,'location',[(1,(-.0,0,0)),(f0,(0,0,0)),(f1,(D,0,0))])
    for i in range(8):
        for j in range(2):
            R,P=K.jack(.9);R.location=(x-.42,y-.7+i*1.5,z-.05+j*1.58);R.scale=(1.08,1.0,1.0);key(P,'location',[(1,(.17,0,0)),(f0,(.17,0,0)),(f1,(.17+D/1.08,0,0))])
    S=Soup();S.box(x-.6,y-2.35,z-1.62,7.4,1.5,.08);S.obj('plk',K.wood());S=Soup();S.box(x-3.3,y-2.3,z-1.54,.5,.5,.8,m=0);S.tube((x-3.3,y-2.3,z-.9),(x-3.3,y-2.3,z-.35),.05,m=1);S.obj('pump',[P_('jackblue','#2f6485',.35),K.steel()]);man('worker',(x-2.0,y-2.4,z-1.54),20,171,'talk',(1,n));man('worker',(x+2.1,y-2.4,z-1.54),-30,172,K.hold,(1,n),kw=dict(a=(-.12,-.46,1.0),b=(.14,-.46,1.05),amp=.10,sp=.45));S=Soup();S.tube((0,0,0),(.0,0,.5),.02);boats(n,[('sail',(-20,20),(-22,40),2)]);K.sparks((x+.72,y-.7,z+.2),[f0+4,f0+16],6,3,.006,.8,(0,-1,.3),1,10,P_('drops2','#e8f2f4',.1));K.air();c=cam(30,10);go(c,n,(0,(x-1.7,y-9.6,z+6.4),(x-.35,y+2.6,z+.1)),(1,(x-.75,y-7.7,z+2.0),(x-.42,y+1.5,z+.12)))
def s34(n):
    b=K.world(n,deck=False,az=205,elev=50);b.upto(20);z=ztop(HALF)+1.6;at=fr(n,.58);cl=fr(n,.40);W=[]
    for s in(-1,1):
        R=chordset(8,plank=());R.location=(s*4,-YT,z);W.append(R)
        for (q,k),o in b.pan.items():
            if q==s and k>0:o.parent=R;o.matrix_parent_inverse=B.Matrix.Translation(R.location).inverted()
    bpy.context.view_layer.update();S=Soup();S.box(-3.98,0,-.02,.05,1.7,.1);meet=(.0,-YT-.06,z+1.02);A=man('worker',(-.40,-YT+.05,z+.04),66,181);C=man('villager_man',(.46,-YT-.02,z+.04),-66,184,shawl=None,moustache='big',turban='#e8791a')
    A.root.parent=W[0];A.root.matrix_parent_inverse=W[0].matrix_world.inverted();C.root.parent=W[1];C.root.matrix_parent_inverse=W[1].matrix_world.inverted();bpy.context.view_layer.update();K.shake(A,1,n,meet,at,(.46,-YT-.05,z+1.55));K.shake(C,1,n,meet,at,(-.40,-YT,z+1.55))
    for s,R in zip((-1,1),W):key(R,'location',[(1,(s*4.62,-YT,z)),(cl,(s*4.0,-YT,z)),(cl+2,(s*4.015,-YT,z)),(cl+4,(s*4.,-YT,z))])
    K.sparks((0,-YT-.8,z-.3),[cl],26,5,.012,3,(0,-.6,.6),1.2,14)
    for i in range(3):
        for s in(-1,1):man('worker',(s*(2.6+i*1.1),-YT+.15*(i%2),z+.04),s*-55,190+i+5*(s>0),K.wave,(1,n),W[0 if s<0 else 1],kw=dict(ph=i*1.2)).root.location=(s*(2.6+i*1.1)-s*4,.1*(i%2),.04)
    boats(n,[('sail',(8,40),(6,60),2),('launch',(-24,10),(-20,80),4)]);K.air();c=cam(36,5.6);go(c,n,(0,(-1.5,-YT-6.6,z+2.0),(.05,-YT,z+.72)),(1,(-.95,-YT-4.7,z+1.75),(.02,-YT,z+.92)))
def s35(n):
    b=K.world(n,az=170,elev=48);k0=17
    for (s,k),o in b.deck.items():
        if k>=k0 and not(s==1 and k==k0):o.hide_render=True
    hs=sorted(b.hang.items(),key=lambda q:q[0][1])
    for (s,k),o in hs:
        f=2+int((k-1)/20*n*.42);h=zbot(node(k))-DK;show(o,f);key(o,'location',[(f,(0,0,h)),(f+6,(0,0,-.4)),(f+9,(0,0,0))]) if k>=9 else None
    d=b.deck[(1,k0)];x=X(1,node(k0)-5.4);f0,f1=fr(n,.18),fr(n,.93);key(d,'location',[(1,(0,0,3.4)),(f0,(0,0,3.4)),(f1,(0,0,DK-.25)),(f1+3,(0,0,DK))]);ropes=[]
    for a in(node(k0-1),node(k0)):
        for s in(-1,1):
            X_=X(1,a);S=Soup();S.tube((0,0,-1),(0,0,0),.07,n=6);o=S.obj('hr',P_('wire','#30353b',.6));o.location=(X_,s*(YT-.6),zbot(a));key(o,'scale',[(1,(1,1,zbot(a)-3.4)),(f0,(1,1,zbot(a)-3.4)),(f1,(1,1,zbot(a)-DK))])
    p=K.pontoon(30,36);p.location=(x,-3,0);bob(p,n)
    for i,(a,c_) in enumerate(((-9,-17),(-6.6,-18.2),(8,-17.4),(5.4,-18.6))):man('worker',(x+a,c_-1.5,1.58),(28,16,-26,-14)[i],200+i,(K.haul,'look_up',K.haul,'look_up')[i],(1,n))
    r1=boats(n,[('launch',(x-26,-26),(x-26,-22),1),('sail',(x+60,20),(x+58,38),3)]);P=[man('worker',(X(1,node(k0))+2+i*3,-13.5,.0),8,210+i,'look_up' if i else 'point',(1,n),d,**({} if i else dict(kw=dict(target=(x,-YT,42))))) for i in range(2)];K.air()
    c=cam(24);go(c,n,(0,(x-13,-41,5.0),(x+2.5,0,9.5)),(1,(x-10,-46,8.5),(x+4.5,0,16.5)))
def bob(o,n):
    l=o.location.copy()
    for f in range(1,n+1,4):o.location=l+V((0,0,.07*math.sin(f*.11)));o.rotation_euler=(.006*math.sin(f*.09),.005*math.sin(f*.12),0);o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
def plate(W=2.6,H_=2.6,loc=(0,0,0),pts=(),r=.045):
    """a big upright joint plate facing -y with angle bars; returns object"""
    S=Soup();S.box(0,.10,-H_/2,W*1.7,.08,H_*1.5);S.box(0,.04,-H_/2,W,.06,H_)
    for a in(-38,38):c,s=math.cos(math.radians(a)),math.sin(math.radians(a));S.beams([(-c*W*1.2,-.02,-s*W*1.2)],[(c*W*1.2,-.02,s*W*1.2)],.07,.62,up=(-s,0,c)) if 0 else None
    S.beams([(-W*1.3,-.02,.0)],[(W*1.3,-.02,.0)],.06,.80,up=(0,0,1));S.beams([(0,-.02,.4)],[(0,-.02,H_*1.4)],.70,.06,up=(0,1,0))
    if len(pts):S.rivets(pts,(0,-1,0),r,n=18)
    o=S.obj('plate',K.steel(),True,.5);o.location=loc;return o
def s36(n):
    b=K.world(n,deck=False,az=205,elev=42);b.upto(20);x,y,z=20,-60,50;zc=z+1.1;R=[];fz=-.05;g=[(a*.24,-.05 if abs(c*.24)<.38 else (.01 if abs(a*.24)<1.3 and abs(c*.24)<1.3 else .06),c*.24) for a in range(-7,8) for c in range(-5,6)];g=[(a,(-.05 if abs(c)<.38 or (abs(a)<.34 and c>.38) else .01),c) for a,_,c in g if abs(a)<1.28 and abs(c)<1.28];ctr=[p for p in g if abs(p[0])<.62 and abs(p[2])<.62];rest=[p for p in g if p not in ctr];plate(loc=(x,y,zc),pts=rest)
    B0=K.nutbolt(.062);r=random.Random(4);rv=K.rivet(.055,.05,K.steel('steelrv',('#8fa0ae','#b3bfc9','#d9e0e5')))
    for i,(a,q,c_) in enumerate(sorted(ctr,key=lambda p:p[0]+p[2]*.6)):
        f=fr(n,.26)+int(i*n*.40/len(ctr));o=B.link(bpy.data.objects.new('bolt',B0.data));o.rotation_mode='XYZ';p=V((x+a,y+q,zc+c_));o.location=p;o.rotation_euler=(math.pi/2,0,0);show(o,None,f+17);v=V((r.uniform(-.5,.5),-1.3,.7))
        for k in range(0,17,2):t=k/24;o.location=p+v*t+V((0,0,-4.9*t*t));o.rotation_euler=(math.pi/2+t*3,t*9*r.random(),t*14);o.keyframe_insert('location',frame=f+k);o.keyframe_insert('rotation_euler',frame=f+k)
        w=B.link(bpy.data.objects.new('rv',rv.data));w.rotation_euler=(math.pi/2,0,0);show(w,f+3);key(w,'location',[(f+3,p+V((0,-.35,0))),(f+7,p)]);
        if i%2==0:K.sparks(tuple(p),[f+7],7,i,.008,1.6,(0,-1,.3),1.2,9)
    B0.hide_render=True;rv.hide_render=True;man('worker',(x+1.62,y-1.15,z-.92),-34,221,'point',(1,n),kw=dict(target=(x+.2,y-.1,zc+.1)));S=Soup();S.box(x,y-1.2,z-1.0,6,2.0,.08);S.obj('plk',K.wood());boats(n,[('sail',(10,20),(8,40),2)]);K.air();c=cam(33,7);go(c,n,(0,(x-1.2,y-5.6,zc+.5),(x+.72,y,zc-.12)),(1,(x-.5,y-5.1,zc+.35),(x+.84,y,zc-.12)))
def s37(n):
    b=K.world(n,deck=False,az=215,elev=48);b.upto(16);x,y,z=-36,-46,64;gang(n,(x,y,z));zp=z-.02;D=man('worker',(x+1.55,y+1.55,zp),-58,231);K.thrower(D,1,n,12,every=30);br=K.brazier();br.location=(x+1.25,y+.95,zp);br.scale=(.95,)*3;K.lamp((x+1.2,y+.8,zp+1.1),30)
    Q=man('villager_man',(x-1.65,y+1.9,zp),58,232,shawl=None);cf=fly(D,Q,12,30,n,15,.055);K.catcher(Q,1,n,cf,wp(D,(0,-.3,1.4)));A=man('worker',(x-.28,y+.25,z+.04),20,233);h=H.chisel(A,1,n,(0.,-.50,.05));p=A.root.matrix_world@V((0,-.50,.05));o=K.rivet(.045);o.location=p;K.sparks(tuple(p+V((0,0,.05))),h or [10,26],34,2,.017,3.4,(-.1,-.7,.55),1.1,14);boats(n,[('sail',(-50,0),(-52,20),2)]);K.air()
    c=cam(32,7);go(c,n,(0,(x-.7,y-5.2,z+1.9),(x+.0,y+1.2,z+.95)),(1,(x-.3,y-4.5,z+1.7),(x+.0,y+1.2,z+.95)))
def s38(n):
    b=K.world(n,deck=False,az=205,elev=46);x,y,z=30,-60,DK+2;S=Soup();S.beams([(x-4,y,z+1.6)],[(x+4,y,z+1.6)],.5,1.3);S.beams([(x-4,y-.32,z+q) for q in(1.0,2.2)],[(x+4,y-.32,z+q) for q in(1.0,2.2)],.32,.07);S.rivets([(x+a,y-.26,z+q) for a in np.arange(-3.9,3.9,.2) for q in(1.12,2.08)],(0,-1,0),.032,n=9)
    S.box(x,y-.38,z+.55,1.5,.10,1.5);S.box(x,y-.72,z+.55,1.5,.62,.09);S.box(x-.68,y-.68,z+.62,.08,.54,.55);S.box(x+.68,y-.68,z+.62,.08,.54,.55);S.beams([(x-4,y-.75,z+.44)],[(x+4,y-.75,z+.44)],.30,.16);S.obj('guide',K.steel());S=Soup()
    for q in(-.36,.36):S.part(B.tube((x+q,y-.95,z+.24),(x+q,y-.55,z+.24),.17,n=26),0);S.part(B.tube((x+q,y-1.0,z+.24),(x+q,y-.5,z+.24),.05,n=14),1)
    S.box(x,y-.75,z-.16,1.3,.5,.26,m=0);S.obj('trolley',[K.orange(),P_('dark','#3a3f46',.5)]);bo=[]
    for i,(a,c_) in enumerate([(a,c_) for c_ in(1.86,1.35) for a in(-.56,-.19,.19,.56)]):
        o=K.nutbolt(.075);o.rotation_euler=(math.pi/2,0,0);f=3+i*5;p=(x+a,y-.44,z+c_);key(o,'location',[(1,(p[0],p[1]-.5,p[2])),(f,(p[0],p[1]-.5,p[2])),(f+7,p)]);key(o,'rotation_euler',[(f,(math.pi/2,0,0)),(f+7,(math.pi/2,9,0))]);show(o,f)
    P=man('villager_man',(x+1.32,y-1.35,z-.30),-36,241,shawl=None);S=Soup();S.box(x+.6,y-1.6,z-.40,4.6,1.7,.08);S.obj('plk',K.wood())
    def scratch(p,i,n):
        k=H.S01((i-4)/10);w=.02*math.sin(i*.8);H_,X_=p.g('head');K.reach(p,'R',V((-.28,-.1,.95)).lerp(X_+V((-.15,.02+w,.22)),k),(-.2,-.6,.7),(.6,.2,.6),V((-1,-.1,.2)),.3);K.reach(p,'L',V((.28,-.1,.95)).lerp(V((.12,-.30,1.18)),k),(-.6,0,.8),(-.7,-.4,.2),V((.8,.4,-.5)),.3);p.look(V((-.4,-1.4,1.45)),.8);p.face(0,-6,0,jaw=2,brow=5*k)
    K.act(P,1,n,scratch);boats(n,[('sail',(20,-14),(18,4),2)]);K.air();c=cam(34,7);go(c,n,(0,(x-.9,y-5.9,z+1.7),(x+.62,y-.4,z+.98)),(1,(x-.3,y-5.3,z+1.6),(x+.60,y-.4,z+1.0)))
def hood(name='hood',mat=None,h=.95,w=.62,t=0.):
    S=Soup();S.box(0,0,0,w+.16+t,w+.16+t,.07);S.box(0,0,.05,w+t,w+t,h-.05,taper=.80);S.box(0,0,h,w*.86+t,w*.86+t,.05);return S.obj(name,mat)
def path(n,az=200):
    """today's footpath beside the road, at the foot of the hangers"""
    b=K.world(n,az=az,elev=48);k=6;x=X(1,node(k));return b,x,-YT,DK+.15
def hoodmat():
    m=K.steel('hoodsteel',('#7c8b97','#a3b0ba','#c7d0d6')).copy();return m
def stains(x,y,z,f0,n,seed=3,big=1.):
    r=random.Random(seed);m=P_('paan','#7d0f0a',.25);o=[]
    for i in range(17):
        S=Soup();a=r.uniform(-.22,.22);c=r.uniform(.12,.66);s=r.uniform(.018,.07)*big;ty=y-.315+(c/.95)*.06
        S.part(B.ball(0,0,0,s,.006,s*r.uniform(.8,1.3),n=12,m=8));q=r.uniform(.05,.24);S.part(B.ball(0,.0,-q*.5,s*.16,.006,q*.55,n=8,m=6));p=S.obj('stain',m,True,None);p.location=(x+a,ty,z+c);p.rotation_euler=(-.065,0,0);f=f0+r.randint(0,7);show(p,f);key(p,'scale',[(f,(.2,1,.2)),(f+3,(1.1,1,.8)),(f+22,(1,1,1.25))]);o.append(p)
    return o
def s39(n):
    b,x,y,z=path(n);yy=y;h=hood(mat=hoodmat());h.location=(x,yy,z);f=fr(n,.34)
    for q in(-1,1):h2=hood(mat=hoodmat());h2.location=(x+q*node(1)*1.,yy,z) if 0 else (X(1,node(6+q)),yy,z)
    K.sparks((x-1.5,yy-1.1,z+1.0),[f,f+2],34,5,.016,5.6,(1.35,.72,.10),.16,9,P_('paanfly','#93130c',.25),6.);stains(x,yy,z,f+6,n);stains(x,yy,z,f+14,n,9,.7)
    H.crowd(9,('visitor_man','visitor_woman','villager_woman'),[[(x+44,yy-1.6-(i%3)*.75,z),(x+2.2,yy-1.6-(i%3)*.75,z)] if i%4 else [(x+3,yy-3.6,z),(x+44,yy-3.6,z)] for i in range(9)],'walk',5,1,n);K.air()
    c=cam(28,8);go(c,n,(0,(x-3.9,yy-2.6,z+1.5),(x+6,yy+.2,z+4.4)),(.42,(x-2.9,yy-2.0,z+1.25),(x+.6,yy-.45,z+.75)),(1,(x-2.0,yy-1.75,z+1.2),(x+.5,yy-.35,z+.62)))
def s40(n):
    b,x,y,z=path(n);m=hoodmat();nt=m.node_tree;b0=nt.nodes['Principled BSDF'];t=B._n(nt,'ShaderNodeTexNoise');t.inputs['Scale'].default_value=7;t.inputs['Detail'].default_value=5;g=B._n(nt,'ShaderNodeNewGeometry');L=nt.links.new;L(g.outputs['Position'],t.inputs['Vector']);sp=B._n(nt,'ShaderNodeSeparateXYZ');L(g.outputs['Position'],sp.inputs[0]);w=B._n(nt,'ShaderNodeMath',operation='MULTIPLY_ADD');L(sp.outputs[2],w.inputs[0]);w.inputs[1].default_value=.42;w.inputs[2].default_value=-.42*z;s=B._n(nt,'ShaderNodeMath',operation='ADD');L(w.outputs[0],s.inputs[0]);L(t.outputs[0],s.inputs[1]);q=B._n(nt,'ShaderNodeMath',operation='GREATER_THAN');L(s.outputs[0],q.inputs[0]);f1=fr(n,.50);K.nkey(q.inputs[1],[(1,.40),(f1,.68)]);L(q.outputs[0],b0.inputs['Alpha'])
    d=B._n(nt,'ShaderNodeMath',operation='SUBTRACT');L(s.outputs[0],d.inputs[0]);L(q.inputs[1].links[0].from_socket if q.inputs[1].links else s.outputs[0],d.inputs[0]);d.inputs[1].default_value=.4;K.nkey(d.inputs[1],[(1,.40),(f1,.68)]);mr=B._n(nt,'ShaderNodeMapRange');mr.inputs[1].default_value=0;mr.inputs[2].default_value=.13;L(d.outputs[0],mr.inputs[0]);mx=B._n(nt,'ShaderNodeMix',data_type='RGBA');old=b0.inputs['Base Color'].links[0].from_socket;L(mr.outputs[0],mx.inputs[0]);mx.inputs[6].default_value=B.rgb('#8a3a18');L(old,mx.inputs[7]);L(mx.outputs[2],b0.inputs['Base Color'])
    h=hood(mat=m);h.location=(x,y,z);S=Soup();S.box(x,y,z,.40,.40,1.6);S.rivets([(x+a,y-.2,z+c_) for a in(-.13,.13) for c_ in np.arange(.08,1.5,.14)],(0,-1,0),.022,n=10);S.obj('core',K.steel());st=stains(x,y,z,1,n)
    for o in st:
        for q in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:pass
        o.animation_data_clear();o.hide_render=False;o.hide_viewport=False;o.scale=(1,1,1.2);key(o,'scale',[(1,(1,1,1.2)),(int(f1*.55),(1,1,1.2)),(f1,(.02,1,.02))])
    N_=hood('fibre',P_('fibre','#f2c230',.28),1.02,.70);f2=f1+4;show(N_,f2);key(N_,'location',[(f2,(x,y,z+2.6)),(f2+11,(x,y,z)),(f2+13,(x,y,z+.05)),(f2+15,(x,y,z))]);r=random.Random(3);fl=B.stones(3,5,P_('rust','#8a3a18',.9),.03)
    for i in range(26):
        o=B.link(bpy.data.objects.new('flake',r.choice(fl).data));f=r.randint(3,f1);show(o,f);a,c_=r.uniform(-.28,.28),r.uniform(.05,.5);key(o,'location',[(f+k,(x+a+.12*(i%5-2)*k/12,y-.33-(.12+.09*(i%7))*k/12,max(z+.01,z+c_-4.9*(k/24)**2))) for k in range(0,13,3)])
    man('visitor_man',(x+.86,y-.62,z),-38,251,K.hold,(1,n),kw=dict(a=(-.22,-.42,1.0),b=(.12,-.42,1.0),amp=.03));K.air();c=cam(33,7);go(c,n,(0,(x-1.15,y-3.9,z+1.45),(x+.40,y,z+.72)),(1,(x-.7,y-3.6,z+1.4),(x+.42,y,z+.74)))
def bluelamps(b=None,n=9,e=160):
    m=[P_('dark','#3a3f46',.5),P_('hoodlamp','#6fb4ff',.3,emit=14)]
    for s in(-1,1):
        for i in range(-n,n+1):
            x=i*22.86;S=Soup();S.tube((x,s*10.6,DK),(x,s*10.6,DK+6),.07,m=0);S.tube((x,s*10.6,DK+6),(x,s*8.8,DK+6.4),.05,m=0);S.part(B.lathe(x,s*8.8,[(.5,DK+6.05),(.18,DK+6.5)],14),0);S.part(B.ball(x,s*8.8,DK+6.06,.22,n=10,m=8),1);S.obj('hl',m)
            if abs(i)<=e and i%2==0:K.lamp((x,s*8.6,DK+5.7),420,(.45,.68,1.),.3)
def s41(n):
    b=K.world(n,light=False);K.night();bluelamps(e=0)
    for i,(x,y,z,s) in enumerate(((HALF-60,-30,118,1.5),(HALF-150,20,134,1.5),(20,-40,112,1.5),(-60,30,136,1.4),(HALF+20,40,150,1.5),(-150,-10,126,1.4))):
        R=empty('bal',(x,y,z));o=K.balloon();o.parent=R;o.scale=(s,)*3;S=Soup();S.tube((0,0,-3.6*s),(0,0,-z),.08,n=6);S.obj('cable',P_('wire','#30353b',.6),parent=R)
        for f in range(1,n+7,6):R.location=(x+2*math.sin(f*.05+i),y,z+2*math.sin(f*.04+i*2));o.rotation_euler=(.05*math.sin(f*.07+i),.05*math.sin(f*.06+i*2),.5+.12*math.sin(f*.045+i));R.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
    m,nt,q=B._nt('beam');q.inputs['Emission Color'].default_value=B.rgb('#cfe4ff');q.inputs['Emission Strength'].default_value=.9;q.inputs['Alpha'].default_value=.05;q.inputs['Base Color'].default_value=(0,0,0,1);K.blended(m);m['noair']=1
    for i,(x,y,a0,a1) in enumerate(((HALF+30,110,-34,-6),(-HALF-30,60,30,8),(HALF+60,-40,-12,-38))):
        o=B.join_mesh('beam',[B.tube((0,0,0),(0,0,420),1.2,17,n=28)],m,True);o.location=(x,y,LAND)
        try:o.visible_shadow=False
        except Exception:pass
        key(o,'rotation_euler',[(1,(.12,math.radians(a0),0)),(n,(-.05,math.radians(a1),0))])
    K.air(2600,'#35548a',.6);c=cam(23);go(c,n,(0,(HALF-168,-200,24),(HALF-74,0,56)),(1,(HALF-158,-178,30),(HALF-76,0,64)))
def s42(n):
    b=K.world(n,light=False);K.night(.6,1.7);bluelamps(e=9);x=X(1,node(3));S=Soup();S.box(x+1.5,-3.4,DK,1.1,1.0,.5);S.obj('crate',K.wood());l=K.lantern();l.location=(x+1.5,-3.6,DK+.5);l.scale=(1.6,)*3;K.lamp((x+1.2,-3.9,DK+1.3),170,(1,.6,.25),.15);P=man('villager_man',(x+.35,-3.3,DK),42,261,turban='#efe7d6',shawl='#4a90c8')
    def shr(p,i,n):
        k=H.S01((i-6)/9)*(1-H.S01((i-n+12)/12)*.8);p.clav('L',10*k);p.clav('R',10*k)
        for S,a in H.SD:K.reach(p,S,V((a*.27,-.08,.93)).lerp(V((a*.40,-.30,1.12)),k),(a*.8,.1,.35),(a*.35,-.9,.1),V((a*.4,.9,-.6)),.10,False)
        p.set('head',K.Rx(-3),K.Rz(24*math.sin(i*.10)));p.set('neck',K.Rz(12*math.sin(i*.10)));p.face(0,0,0,brow=6*k,jaw=2)
    K.act(P,1,n,shr);S=Soup()
    for i in range(7):S.box(x-9+i*.0,-8+i*2.6,DK,.12,.12,1.1)
    r=random.Random(3)
    for i in range(9):                                       # dry leaves blow over the empty road
        S=Soup();S.box(0,0,0,.20,.13,.01);o=S.obj('leaf',K.orange());y0=r.uniform(-7,5);x0=x-r.uniform(1,16)
        for f in range(1,n+1,3):t=f/24;o.location=(x0+2.6*t+.5*math.sin(f*.2+i),y0+.6*math.sin(f*.1+i),DK+.08+.28*abs(math.sin(f*.22+i)));o.rotation_euler=(f*.2,f*.13+i,f*.1);o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
    K.air(2600,'#35548a',.6);c=cam(26,9);go(c,n,(0,(x+5.6,-8.2,DK+2.4),(x-7,.4,DK+2.3)),(1,(x+4.6,-7.4,DK+2.2),(x-7,.4,DK+2.6)))
def s43(n):
    b=K.world(n,light=False);K.night(.6,1.7);bluelamps(e=9);R=K.tram();x0=X(1,node(14));key(R,'location',[(1,(x0+7,3.68,DK+.03)),(n,(x0-12,3.68,DK+.03))],lin=True);D=man('worker',(-8.35,.15,.75),-90,271,'stand',(1,n),R,lod=1);K.sparks(lambda f:(x0+7-19*f/n+1.5,3.68,DK+5.3),[8,21,34,47],8,2,.016,2,(0,0,1),1.2,12,P_('arc','#bfe0ff',.4,emit=20));K.air(2600,'#35548a',.6)
    c=cam(25,11);go(c,n,(0,(x0-14,-9.4,DK+2.5),(x0+3,4.0,DK+4.2)),(1,(x0-31,-8.0,DK+2.2),(x0-15.5,3.8,DK+3.6)))
def cantilever(S,span,arm,h,base=6,sus=16,anchor=100,seed=0,tube=False,y=0,x0=0):
    """a simple true-size outline of another cantilever bridge: towers at x0 and x0+span"""
    W=8
    for s,xt in((1,x0),(-1,x0+span)):
        if tube:                                                       # tube bridge with diamond towers
            for q in(-W,W):
                for d in(-1,1):
                    S.tube((xt+d*21,y+q*1.6,base),(xt+d*21,y+q*.55,h),1.9,n=10);S.tube((xt+d*21,y+q*1.6,base),(xt-d*21,y+q*.55,h),1.1,n=8);a=np.linspace(0,1,7);L=arm-21
                    top=[(xt+d*(21+L*t),y+q*.55,h-(h-52)*t**1.0) for t in a];bot=[(xt+d*(21+L*t),y+q*(1.6-.8*t),base+(40-base)*math.sin(t*math.pi/2)) for t in a]
                    for i in range(6):S.tube(top[i],top[i+1],1.0,n=8);S.tube(bot[i],bot[i+1],1.7,n=8);S.tube(bot[i],top[i+1],1.0,n=6);S.tube(top[i],bot[i+1],.7,n=6)
                    S.tube(top[6],bot[6],1.,n=6)
                S.tube((xt-21,y+q*.55,h),(xt+21,y+q*.55,h),1.2,n=8);S.tube((xt-21,y+q*1.6,base),(xt+21,y+q*1.6,base),1.7,n=8)
            for d in(-1,1):S.part(B.lathe(xt+d*21,y,[(15,-12),(12,base)],24),1)
        else:
            zt=lambda u:62+(h-62)*(1-min(1,abs(u)/arm))**1.35;zb=lambda u:(base+(42-base)*math.sin(min(1,u/arm)*math.pi/2)) if u>0 else base+16*math.sin(min(1,-u/anchor)*math.pi/2);pt=lambda u:xt+s*u;n=12
            for q in(-W*1.4,W*1.4):
                S.laced((xt,y+q,0),(xt,y+q,h),4.,3,6,bar=.6);U=[-anchor+anchor*i/7 for i in range(8)]+[arm*i/n for i in range(1,n+1)]
                for a,b_ in zip(U,U[1:]):
                    S.beams([(pt(a),y+q,zt(a)),(pt(a),y+q,zb(a))],[(pt(b_),y+q,zt(b_)),(pt(b_),y+q,zb(b_))],1.8,2.4);o,i_=(b_,a) if b_>0 else (a,b_);m=(zt(o)+zb(o))/2;S.beams([(pt(o),y+q,zb(o)),(pt(o),y+q,m),(pt(o),y+q,m)],[(pt(o),y+q,zt(o)),(pt(i_),y+q,zt(i_)),(pt(i_),y+q,zb(i_))],1.1,1.5)
            S.box(xt,y,-10,24,46,base+10,m=1)
    a=np.linspace(0,1,11);sx=x0+arm;L=span-2*arm;z0=52 if tube else 62;z1=40 if tube else 42
    for q in(-W*(.7 if tube else 1.4),W*(.7 if tube else 1.4)):
        T_=[(sx+L*t,y+q,z0+(9 if tube else 10)*math.sin(t*math.pi)-(0 if tube else 0)) for t in a];B_=[(sx+L*t,y+q,z1) for t in a]
        S.beams(T_[:-1]+B_[:-1]+B_+B_[:-1],T_[1:]+B_[1:]+T_+T_[1:],1.3,1.7)
    S.box(x0+span/2,y,34 if not tube else 40,span+2*(anchor if not tube else arm),14,1.8)
def three(n,upto):
    """three real spans drawn to one scale, one behind another, all starting on the left bank: 457 m, 521 m, 549 m"""
    K.day(46,165);K.steel();x=lambda s:s
    K.quads('river',[(-HALF,1400,-4200,5200)],0,K.water(n));K.quads('land',[(-3000,-HALF+13,-4200,5200)],LAND,K.earth());K.city(near=300,y0=-1500,y1=2600,x1=560,trees=False);b=K.Bridge(3.2,True);K.piers();S=Soup();S.box(HALF+387,-2000,-10,800,4420,LAND+10);S.box(-HALF+549+387,3200,-10,800,4300,LAND+10);S.obj('bankR',K.earth());O=[*b.all()]
    G=[]
    for nm,y,span,arm,h,tb,cl in(('forth',420,521,207,110,True,('#8e3b2a','#b0503a','#c96a50')),('quebec',840,549,177,106,False,('#4d6a72','#6d8a92','#93adb3'))):
        S=Soup();cantilever(S,span,arm,h,tube=tb,y=y,x0=-HALF);S.box(-HALF+span+387,y,-10,800,420,LAND+10,m=2);G.append(S.obj(nm,[B.ground(nm,cl,.5,.1,.02,rough=.5),K.concrete(),K.earth()]))
    return b,G
def MB(n):
    """more boats, so the wide river lives"""
    r=random.Random(4);boats(n,[('sail' if i%4 else 'launch',(x,y),(x+r.uniform(-6,6),y+r.choice((-1,1))*r.uniform(16,34)),20+i) for i,(x,y) in enumerate([(-150,-420),(-20,-260),(120,-520),(60,-820),(-120,-960),(150,-190),(-90,190),(90,250),(-30,620),(170,660)])])
def s44(n):
    b,G=three(n,0);boats(n,[('steamer',(-40,-110),(-36,-60),1),('sail',(70,-130),(66,-110),2),('sail',(30,60),(26,76),3)])
    for i,g in enumerate(G):f=fr(n,.30+.28*i);show(g,f);key(g,'location',[(f,(0,0,-120)),(f+11,(0,0,5)),(f+15,(0,0,0))]);K.dust((-HALF+(521,549)[i],(420,840)[i]-24,4),f+4,f+14,12,20,3+i,'#eef0de',.16)
    MB(n);K.air(90000);c=cam(262,near=60);c.data.clip_end=20000;go(c,n,(0,(10,-4650,1720),(10,0,-20)),(1,(44,-8120,3110),(44,330,-60)))
def s45(n):
    b,G=three(n,0);boats(n,[('steamer',(-40,-60),(-36,-20),1),('sail',(70,-110),(66,-90),2),('sail',(30,60),(26,76),3)]);xs=(HALF,-HALF+521,-HALF+549);m=K.glow('mark','#ff6600',.7)
    for i,(xx,y) in enumerate(zip(xs[::-1],(840,420,0))):                                      # a glowing line runs along each true span, longest first
        S=Soup();S.box(.5,0,0,1,12,9);o=S.obj('ln',m);o.location=(-HALF,y-(34 if y else 26),5);f=2+int(i*n*.26);show(o,f);key(o,'scale',[(f,(.5,1,1)),(f+15,(xx+HALF,1,1))]);S=Soup();S.box(0,0,0,11,12,1);p=S.obj('post',m);p.location=(xx,y-(34 if y else 26),5);show(p,f+13);key(p,'scale',[(f+13,(1,1,1)),(f+18,(1,1,30)),(f+21,(1,1,26))])
    f=fr(n,.80);K.nkey(B._M['steel'].node_tree.nodes['pulse'].inputs[1],[(f-1,-900),(f,-20),(n+4,250)]);MB(n);K.air(90000);c=cam(262,near=60);c.data.clip_end=20000;go(c,n,(0,(44,-8120,3110),(44,330,-60)),(1,(44,-7900,3030),(44,350,-50)))
def s46(n):
    b=K.world(n,deck=False,az=205,elev=44);x,y,z=30,-70,46;S=Soup();W,H_=26,17;S.box(x,y+.15,z-2,W,.3,H_+3)
    for q in np.arange(-W/2,W/2+.1,3.25):S.box(x+q,y-.04,z-2,.62,.08,H_+3)
    for h in np.arange(0,H_+.1,3.4):S.box(x,y-.07,z+h-.3,W,.06,.6)
    S.obj('wall',K.steel());m=K.steel('steelrv',('#8fa0ae','#b3bfc9','#d9e0e5'));c0=(x,z+1.65);P=[(a,h) for a in np.arange(x-W/2+.12,x+W/2,.27) for h in np.arange(z-1.8,z+H_,.27)];lev=lambda a,h:-.10 if abs(((h-z+1.7)%3.4)-1.7)<.32 else (-.08 if abs(((a-x+W/2+1.625)%3.25)-1.625)<.33 else 0);D=[math.hypot(a-c0[0],(h-c0[1])*.8) for a,h in P];E=[0,.2,.6,1.1,1.7,2.4,3.2,4.1,5.2,6.4,7.8,9.4,11.2,13.2,30];cnt=0
    for i in range(len(E)-1):
        q=[(a,y+lev(a,h),h) for (a,h),d in zip(P,D) if E[i]<=d<E[i+1]]
        if not q:continue
        cnt+=len(q);S=Soup();S.rivets(q,(0,-1,0),.062,n=16 if E[i]<2 else (10 if E[i]<5 else 6));o=S.obj('rv',m,True,.7)
        if i:f=3+int(i*n*.66/14);show(o,f);key(o,'location',[(f,(0,-.25,0)),(f+4,(0,.0,0))]);
    print('RIVETS',cnt);S=Soup();S.box(x+1.2,y-1.0,z-.09,9,1.9,.09)
    for q in(-3,0,3,6):S.box(x+q,y-.9,z-.35,.15,2.0,.26)
    S.obj('plk',K.wood());man('worker',(x+1.15,y-1.05,z),-42,281,'point',(1,n),kw=dict(target=(x+.1,y,z+1.6)));man('villager_man',(x+2.6,y-1.1,z),-20,282,K.act,(1,n),kw=dict(fn=lambda p,i,n:(p.clav('L',9*H.S01((i-n*.45)/9)),p.clav('R',9*H.S01((i-n*.45)/9)),[K.reach(p,S,V((a*.27,-.08,.93)).lerp(V((a*.40,-.30,1.12)),H.S01((i-n*.45)/9)),(a*.8,.1,.35),(a*.35,-.9,.1),V((a*.4,.9,-.6)),.10,False) for S,a in H.SD],p.face(0,0,0,jaw=3,brow=5),None)[-1]),shawl=None)
    boats(n,[('sail',(0,-40),(-4,-10),2)]);K.air();c=cam(30);go(c,n,(0,(x-.15,y-3.1,z+1.75),(x+.62,y,z+1.42)),(.35,(x-.9,y-5.8,z+2.2),(x+.9,y,z+1.55)),(1,(x-2.4,y-13.5,z+4.4),(x+.8,y,z+2.7)))
def s47(n):
    K.world(n,az=165,elev=44);R,=boats(n,[('sail',(-7,-84),(-1,-66),2)]);boats(n,[('steamer',(56,30),(54,-22),1),('sail',(-64,20),(-60,40),3),('row',(20,-58),(17,-46),5),('launch',(-30,70),(-28,-8),4)]);ghatfolk(1,14,3,(44,118),n);K.air()
    c=cam(23);go(c,n,(0,(16,-132,4.2),(-2,0,24)),(1,(6,-112,3.0),(-2,0,21)))
def s47b(n):raise SystemExit('s47b is the second part of s47: copy its frames')
def s48(n):
    """down past the bank: both feet stand deep in the clay; first one, then a cut to the other, both large to the end.
    The near half of river and land is taken away only while the camera is below the water line, so the change is never seen"""
    Y=-28.2;K.CLEAR[:]=[(s*221,-98,16) for s in(-1,1)];K.day(44,165);K.steel();K.river(n,y0=Y);K.banks(y0=Y,holes=True);K.city(y0=-20);K.farshore();K.Bridge();K.piers();K.section(Y,deep=-900);near=[K.river(n,y1=Y),*K.banks(y1=Y,holes=True)]
    R=K.countryboat(True,'sail',2,n);R.scale=(1.15,)*3;K.sail_to(R,(-26.2,-127.6,0),(-9,-103,0),1,n);K.wake(R,11,2.3,14);near+=[R,*R.children_recursive]
    o=B.link(bpy.data.objects.new('dummy',None));f1=fr(n,.16);S=Soup();m=K.glow('foot','#ff6600',.7)
    for s,z in((1,-26.4),(-1,-22.4)):
        x=s*HALF;S.beams([(x-12.4,Y-.5,z),(x+12.4,Y-.5,z),(x-12.4,Y-.5,z+.0),(x-12.4,Y-.5,LAND)],[(x-12.4,Y-.5,LAND),(x+12.4,Y-.5,LAND),(x+12.4,Y-.5,z),(x+12.4,Y-.5,LAND)],1.3,1.3)
        for i in range(3):S.beams([(x-12.4,Y-.4,z+(LAND-z)*(i+1)/4)],[(x+12.4,Y-.4,z+(LAND-z)*(i+1)/4)],.5,.5)
    e=S.obj('edge',m);show(e,f1);K.air(5200)
    c=cam(21);go(c,n,(0,(168,-108,8),(196,0,24)),(.20,(HALF-14,-108,-7),(HALF-3,-28,-4)),(.52,(HALF-7,-98,-7),(HALF,-28,-6)),(.52+1/n,(-HALF+14,-108,-7),(-HALF+3,-28,-4)),(1,(-HALF+7,-98,-7),(-HALF,-28,-5)));old=False
    for q in near:q.hide_render=False;q.keyframe_insert('hide_render',frame=0)
    for f in range(1,n+1):
        bpy.context.scene.frame_set(f);u=c.location.z<.4
        if u!=old:
            for q in near:q.hide_render=u;q.keyframe_insert('hide_render',frame=f)
            old=u
if __name__=='__main__':
    a=B.args();mode=a[0]
    for s in a[1:]:
        t=time.time();B.reset(3);K.CLEAR.clear();n=N(s)
        try:
            globals()[s](n);B.setup(16 if mode=='still' else 12,blur=mode!='still')
            if mode=='still':
                for i,k in enumerate((.15,.9)):B.still(f'h-{s}-{i}',max(1,int(n*k)),40)
            else:B.film('kf-howrah/'+s,1,n)
            print('SHOT',s,n,'frames',round(time.time()-t,1),'s')
        except Exception as e:
            import traceback;traceback.print_exc();print('FAILED',s,e)
