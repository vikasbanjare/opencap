"""Old Pamban Bridge: built, opened by hand, broken and brought back. Blender -b --factory-startup -P pamban_film.py -- still|film <shot> [<shot> ...]
Shot times are raw narration seconds (first word of each picture, episodes/tamilnadu-04-pamban/words.txt); the film runs at TEMPO."""
import sys,os,math,random,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,people as H,pamban as P
from lib import V
from pamban import ZR,ZT,ZC,PITCH,GL,LX,R_,px,sx,Soup,P_,key,show,man,empty,TAU,on,Rx,Ry,Rz
TEMPO=1.15;FPS=24
T=[('s01',0),('s02',1.76),('s03',4.80),('s04',6.68),('s05',9.76),('s06',12.20),('s07',13.72),('s08',16.08),('s09',18.32),('s10',20.72),('s11',23.36),('s12',25.92),('s13',28.16),('s14',32.08),('s15',35.84),('s16',38.08),('s17',40.72),('s18',43.44),('s19',45.44),('s20',47.76),('s21',51.52),('s22',53.12),('s23',54.72),('s24',56.56),('s25',58.80),('s26',60.80),('s27',62.96),('s28',66.32),('s29',68.84),('s30',72.48),('s31',76.36),('s32',78.96),('s33',80.88),('s34',83.04),('s35',86.32),('s36',88.52),('s37',90.64),('s38',93.60),('s39n',95.08),('s40',98.72),('s41',100.64),('s42',102.0),('s43',105.60),('s44',107.60),('s45',109.60),('s46',111.20),('s47',112.88),('s48',114.64),('s49',116.0),('s50',117.60),('s51',120.96),('s52',123.96),('s53',125.92),('s54',129.12),('s55',131.68),('end',135.4)]
F={a:(round(t/TEMPO*FPS),round(T[i+1][1]/TEMPO*FPS)) for i,(a,t) in enumerate(T[:-1])}
N=lambda s:F[s][1]-F[s][0]
def cam(lens,fstop=None,near=.1):
    c=B.cam(lens,fstop);c.data.clip_start=near;c.data.clip_end=6000;return c
def go(c,n,*k):B.move(c,list(k),1,n)
def fr(n,k):return max(1,int(n*k))
def at(s,raw):return max(1,int((raw-dict(T)[s])/TEMPO*FPS)+1)
S01=H.S01
def dayair(d=3000):P.air(d,'#e9f8f5',.85)
def stormair(d=420):P.air(d,'#1f5560',.82)
def boats(n,sea,L):
    """L=[(kind,(x,y),(x2,y2),colour number)]"""
    o=[]
    for kind,a,b,s in L:
        R={'sail':lambda:P.vallam(s,8.2,True,s),'row':lambda:P.vallam(s,8.2,False,s),'coaster':P.coaster,'thoni':P.thoni}[kind]();ln={'coaster':34,'thoni':21}.get(kind,8.2);P.ride(R,sea,[(1,*a),(n,*b)],1,n,L=ln);P.wake(R,ln,ln*.24,ln*.9)
        if kind in('sail','row'):q=P.fisher(40+s,lod=1);on(q,(0,ln*.30,R['deck']),0,R);P.hold(q,1,n,(.38,-.30,1.25),(.5,-.05,.98),amp=.09)
        if kind=='coaster':P.smoke(lambda f,a=a,b=b:(a[0]+(b[0]-a[0])*(f-1)/n,a[1]+(b[1]-a[1])*(f-1)/n+(10.9 if a[1]>b[1] else -10.9),7.3),n,3,.55,4.5,2.6,(1.6,.4),colr='#8f9494',seed=s,a=.2)
        o.append(R)
    return o
def drip(src,n,k=26,seed=1,f0=1,w=(5.5,.8),s=.035,fall=6.):
    """water pouring off a lifted thing: src(f)->V of its middle"""
    r=random.Random(seed);me=B._hide(B.mesh('dr',*B.ball(0,0,0,1,n=6,m=4),P_('dropw','#eafffb',.15,emit=.2))).data
    for i in range(k):
        x,y=r.uniform(-w[0],w[0]),r.choice((-1,1))*w[1];f=f0+r.randint(0,max(1,n-f0));z0=None;q=s*r.uniform(.6,1.3)
        for rep in range(3):
            g=f+rep*16
            if g>n:break
            o=B.link(bpy.data.objects.new('dr',me));p=V(src(g))+V((x,y,-1.45));L=int(24*math.sqrt(max(.05,2*max(.1,p.z)/9.8)));o.scale=(0,0,0);o.keyframe_insert('scale',frame=g-1);o.visible_shadow=False
            for j in range(0,L+2,2):t=j/24;o.location=p-V((0,0,4.9*t*t));o.scale=(q,q,q*(1+3*t));o.keyframe_insert('location',frame=g+j);o.keyframe_insert('scale',frame=g+j)
            o.scale=(0,0,0);o.keyframe_insert('scale',frame=g+L+3)
def staging(x,z=3.4,y=0,a=3.3,b=5.0):
    """timber staging round a pier that is being built"""
    S=Soup()
    for q in(-1,1):
        for w in(-1,0,1):S.tube((x+q*a,y+w*b,-3.6),(x+q*a,y+w*b,z+1.1),.13,.11,m=0)
        S.tube((x+q*a,y-b,-1.5),(x+q*a,y,z-.2),.06,m=0);S.tube((x+q*a,y,-1.5),(x+q*a,y+b,z-.2),.06,m=0);S.tube((x+q*a,y-b-.5,z-.16),(x+q*a,y+b+.5,z-.16),.09,m=0);S.tube((x-a-.5,y+q*b,z-.18),(x+a+.5,y+q*b,z-.18),.09,m=0)
        S.tube((x+q*a,y-b,z+.95),(x+q*a,y+b,z+.95),.04,m=0);S.tube((x-a,y-b,.4),(x+a,y-b,z-.3),.05,m=0)
    r=random.Random(2)
    for q in(-1,1):
        for i in range(6):S.box(x+q*(1.66+i*.31),y,z-.06+r.uniform(-.006,.006),.29,2*b+.9,.06,m=1)
        for i in range(6):S.box(x,y+q*(3.0+i*.36),z-.004+r.uniform(-.004,.004),2*a+.6,.34,.05,m=1)
    return S.obj('staging',[P.wood(),P.plank()])
def swingdrop(n,f0,f1,x,x0,y0,z0,land=ZR,yaw0=.5,seed=1,step=2):
    """frames of a load that comes in, swings and settles at (x,0,land)"""
    o=[]
    for f in range(1,n+step,step):
        t=max(0,min(1,(f-f0)/max(1,f1-f0)));e=B.ease(t);sw=math.sin(f*.16+seed)*(1-e)**.8;q=S01((t-.62)/.38);o.append((f,V((x0+(x-x0)*S01(t/.70)+sw*.55,y0*(1-S01(t/.72))+sw*.30,z0+(land-z0)*q)),yaw0*(1-S01(t/.75))+.05*sw))
    return o
# ================= shots: each builds its scene, keys 1..n and returns nothing =================
def s01(n):
    P.day(52,205);sea=P.Sea(n,'swell',at=(-20,-70),amp=.6);b=P.Bridge(near=(0,-1));b.open([(1,16),(n,44)]);P.collar([(s*x,0,a+.45,5.1) for s in(-1,1) for x,a in((34.6,2.3),(46.2,1.7))],n);boats(n,sea,[('coaster',(-19,-90),(-16,-75),1),('sail',(-34,-44),(-37,-36),0),('row',(26,-66),(24,-58),2)]);P.gulls(n,(-12,-60,17),7,12);dayair()
    c=cam(24);go(c,n,(0,(-44,-140,13),(-1,0,13)),(1,(-34,-126,11),(0,0,14)))
def s02(n):
    P.day(52,200);sea=P.Sea(n,'swell',at=(0,-30),amp=.6);b=P.Bridge(near=(0,-1));b.open([(1,40),(fr(n,.72),75),(n,75)]);P.collar([(s*x,0,a+.45,5.1) for s in(-1,1) for x,a in((34.6,2.3),(46.2,1.7))],n);boats(n,sea,[('coaster',(0,-58),(0,-10),1),('row',(-24,-52),(-21,-46),0)]);P.gulls(n,(6,-20,24),7,14)
    for s in(-1,1):P.platform(min(s*36,s*46),max(s*36,s*46),-7.6,-3.3,ZR-.15);[man('worker',(s*(38+i*1.6),-6.6,ZR-.15),(-s*20),60+i+s,P.wave,(1,n),kw=dict(S='R' if i%2 else 'L',ph=i),lod=1) for i in range(3)]
    dayair();c=cam(23);go(c,n,(0,(-15,-104,10),(0,-10,15)),(1,(-9,-78,8),(0,0,19)))
def s03(n):
    P.day(54,215);sea=P.Sea(n,'swell',at=(40,-10),amp=.6);b=P.Bridge(near=(0,));b.open([(1,26),(n,40)]);P.platform(35.6,47.4,-8.0,-3.25,ZR-.15);P.leverstand(41.2,-5.5,ZR-.15,n,period=30,seed=3);dayair()
    c=cam(37,7);go(c,n,(0,(38.75,-9.3,ZR+2.0),(43.1,-5.55,ZR+.98)),(1,(39.3,-8.6,ZR+1.75),(43.3,-5.5,ZR+1.0)))
def s04(n):
    P.day(50,250);sea=P.Sea(n,'swell',at=(-30,-10),amp=.6);b=P.Bridge(near=(-1,));b.open([(1,5),(fr(n,.92),64),(n,65)]);P.platform(-47.4,-35.6,-8.2,-3.4,ZR-.15);p=man('worker',(-45.0,-6.0,ZR-.15),-12,71,'look_up',(1,n));P.gulls(n,(-20,14,26),6,12);dayair()
    c=cam(22);go(c,n,(0,(-51.5,-8.6,ZR+2.6),(-34,2.5,ZR+4.6)),(1,(-53.4,-10.4,ZR+2.4),(-37,3,ZR+9.6)))
def s05(n):
    P.day(52,205);sea=P.Sea(n,'swell',at=(70,-10),amp=.6);b=P.Bridge(False,False,(0,26))
    for i in range(3,27):b.pier[i].hide_render=i>12
    for i,s in((0,.98),(1,.86),(2,.72)):b.pier[i].scale=(1,1,s);b.pier[i].location.z=-4+4*s
    key(b.pier[1],'scale',[(1,(1,1,.62)),(n,(1,1,.95))]);key(b.pier[1],'location',[(1,(px(1),0,-4+4*.62)),(n,(px(1),0,-4+4*.95))])
    for i in(0,1,2):staging(px(i))
    x=px(1);man('worker',(x-2.4,-3.9,3.4),20,5,'dig',(1,n),kw=dict(work=(0,-.78,.0)));man('worker',(x+2.2,-4.2,3.4),-25,8,'talk',(1,n));q=man('worker',(x+2.6,3,3.4),0,12);H.carry(q,1,n,[(x+2.5,3.6,3.4),(x+2.5,-2.2,3.4)]);R,J,h=P.crane(13,9);R.location=(px(2)-1.6,1.5,3.45)
    sk=P.empty('skip');S=Soup();S.part(B.lathe(0,0,[(.45,0),(.62,.1),(.70,.95),(.62,.95),(.55,.2)],20));o=S.obj('skipm',P.rust(),True,.6,sk);top=lambda f:V((px(2)-1.6,1.5,3.45))+V((9*math.cos(ang(f)),9*math.sin(ang(f)),12.5));ang=lambda f:math.radians(200-26*S01((f-1)/n))
    for f in range(1,n+3,2):J.rotation_euler=(0,0,ang(f));J.keyframe_insert('rotation_euler',frame=f)
    P.hoist(top,sk,[(f,top(f)+V((.35*math.sin(f*.17),.2*math.sin(f*.13),-8.4+2.0*S01((f-20)/30)*-1)),f*.01) for f in range(1,n+3,2)],1.9,.5);boats(n,sea,[('sail',(84,22),(80,20),1),('row',(48.6,-10.5),(50.6,-9.6),3)]);dayair()
    c=cam(27);go(c,n,(0,(47,-23,7.5),(62,0,4.2)),(1,(50,-19,6.4),(63,0,4.4)))
def wreck(n,falls,at_=(80,-10),bore=((0,1),13,-16,4.4,5.),amp=.6,flash=(),near=(0,1,2,3,4),splashes=()):
    """storm over the row of spans. falls=[(span, frame)]: that span is lifted, rolled over and thrown off the far side"""
    P.storm(n,flash=flash);sea=P.Sea(n,'storm',at=at_,amp=amp,bore=bore);b=P.Bridge(near=near);r=random.Random(4)
    for i,f0 in falls:
        o=b.span[i];o.rotation_mode='XYZ';d=r.uniform(-1,1);o.keyframe_insert('location',frame=f0);o.keyframe_insert('rotation_euler',frame=f0);x=sx(i)
        for k in range(1,15):t=k*2/24;o.location=(x+d*1.2*t,5.6*t+1.8*t*t,ZR+1.9*math.sin(min(1,t/.42)*math.pi/2)-(6.6*max(0,t-.36)**2));o.rotation_euler=(-1.5*t-1.1*t*t,.35*d*t,.35*d*t);o.keyframe_insert('location',frame=f0+k*2);o.keyframe_insert('rotation_euler',frame=f0+k*2)
        P.splash((x-4,-2.4,5.2),f0-3,6,3.0,24,i+3,(0,1.2),26,'#d6ebe8');P.splash((x+3,-2.4,5.2),f0-1,5,3.0,22,i+9,(0,1.2),26,'#d6ebe8')
        P.splash((x,9,1),f0+20,5,3.4,20,i+21,(0,.5),22,'#d6ebe8')
    for i,f0,h in splashes:P.splash((px(i),-2.6,3.4),f0,h,2.6,26,i,(0,.9),26,'#d6ebe8')
    return sea,b
def s06(n):
    wreck(n,[(1,9),(2,15)],at_=(66,-8),bore=((0,1),13,-10,4.4,5.),flash=(4,),splashes=((1,6,8),(2,8,7),(3,12,8)));stormair()
    c=cam(25);P.rain(c,n);go(c,n,(0,(50,-25,9.5),(73,0,6.6)),(1,(53,-22,9),(74,2,6.0)))
def liftset(n,x,clear=False,gz=None,men=True,by=-9.5):
    """the lifting barge beside pier row, bow towards the bridge; returns barge root"""
    R=P.barge();R.rotation_euler=(0,0,math.pi);R.location=(x,by,0);return R
def s07(n):
    P.day(50,205);sea=P.Sea(n,'calm',at=(66,-12),alpha=.25);P.seabed(n,(66,-4),44,step=.8);b=P.Bridge(near=(0,1,2));b.drop(range(1,30));x=sx(1);P.wood()
    R=P.barge();R.rotation_euler=(0,0,math.pi);R.location=(x,-15.0,0);P.winch(n,1.1,parent=R,loc=(-1.7,-2.4,.86),seed=5);P.winch(n,1.1,parent=R,loc=(1.7,-2.4,.86),seed=15,men=True)
    g=P.girder_only(True,P.rust());zz=lambda f:2.1+5.6*S01((f+6)/(n+4));pos=lambda f:V((x+.1+.25*math.sin(f*.13),-4.1+.15*math.sin(f*.1),zz(f)));top=(x,-13.2+7.6+2.4,7.6+.9)
    base=V((px(1)-.2,1.2,ZC));aa=math.atan2(-5.0,sx(1)-px(1)+.2);tpp=base+V((9.2*math.cos(aa),9.2*math.sin(aa),13.4));top=lambda f:tpp;P.hoist(top,g,[(f,pos(f),.10*math.sin(f*.09)) for f in range(1,n+3,2)],2.2,4.4);T_=P.crane(13.8,9.2);T_[0].location=(px(1)-.2,1.2,ZC);T_[1].rotation_euler=(0,0,math.atan2(-5.0,sx(1)-px(1)+.2));drip(pos,n,44,2,w=(5.8,.78));P.wet(.36)
    for i,(q,rz,a) in enumerate(((px(2)-.1,20,'point'),(px(2)+.7,-10,'talk'))):p=man('worker',(q,-1.2+i*1.5,ZC),rz,33+i,a,(1,n),kw=dict(target=(x,-2,5)) if a=='point' else {})
    boats(n,sea,[('row',(74,-24),(72,-21),0)]);dayair();c=cam(25);go(c,n,(0,(82,-27,8.6),(66.5,-4,4.8)),(1,(79,-24,9.2),(66.8,-3,5.6)))
def s08(n):
    P.day(54,205);sea=P.Sea(n,'swell',at=(80,-24),amp=.7);b=P.Bridge(near=(1,2,3,4));P.shores(n,near=6,palm=40);t=P.steam1914(1,6);t.run([(1,66),(n,92)]);P.smoke(lambda f:(66+26*(f-1)/n-1.75,0,ZR+3.6),n,2,.30,5,2.6,(-2.,1.),colr='#f0f2ee',seed=2,a=.28);boats(n,sea,[('sail',(70,-30),(76,-28),1),('sail',(120,-46),(124,-42),0),('row',(52,-24),(55,-22),3)]);P.gulls(n,(82,-16,14),6,10);dayair()
    c=cam(27);go(c,n,(0,(108,-30,13.5),(72,0,7.0)),(1,(118,-22,10.5),(88,0,7.6)))
def s09(n):
    P.day(48,215);sea=P.Sea(n,'swell',at=(68,-14),amp=1.25);b=P.Bridge(near=(0,1,2,3));t=P.steam1914(1,5);t.run([(1,48),(n,80)]);P.smoke(lambda f:(48+32*(f-1)/n-1.75,0,ZR+3.6),n,2,.30,5,2.2,(-2.,1.),colr='#f0f2ee',seed=2,a=.28)
    for j,(i,f) in enumerate(((1,2),(2,13),(1,26),(3,20),(2,37),(0,32),(1,46))):P.splash((px(i),-2.9,.4),f,4.2,2.0,34,j+1,(.1,.35),26)
    P.collar([(px(i),0,1.55,3.0) for i in(0,1,2,3)],n,.25,1.3);dayair();c=cam(24);go(c,n,(0,(51.5,-15.5,1.9),(68,0,5.6)),(1,(53.5,-13.2,2.3),(69,0,6.2)))
def s10(n):
    P.day(50,160);sea=P.Sea(n,'swell',at=(-840,-10),amp=.8);b=P.Bridge();P.shores(n,near=6,palm=60);t=P.steam1914(1,6);t.run([(1,-760),(n,-722)]);P.smoke(lambda f:(-760+38*(f-1)/n-1.75,0,ZR+3.6),n,2,.4,5,2.6,(-2.,1.),colr='#f0f2ee',seed=2,a=.28);boats(n,sea,[('sail',(-846,-26),(-840,-24),1),('sail',(-800,30),(-794,28),2),('sail',(-742,-40),(-737,-37),0),('row',(-868,16),(-864,15),3)]);dayair(2600)
    c=cam(24);go(c,n,(0,(-905,-15,17),(-600,0,2)),(1,(-835,-11,24),(-500,0,6)))
def s11(n):
    P.day(56,215);sea=P.Sea(n,'swell',at=(100,-10),amp=.7);b=P.Bridge(near=(1,2,3,4,5));x=108
    for i,(kd,sd,dx,y,k) in enumerate((('villager_man',3,0,-1.75,{}),('villager_woman',6,2.3,-1.86,{}),('worker',9,5.0,-1.75,{}))):
        q=man(kd,(x+dx,y,ZR-.085),0,sd,**k);H.walk(q,1,n,[(x+dx,y,ZR-.085),(x+dx-2.9,y,ZR-.085)])
    P.gulls(n,(116,-10,13),6,9);dayair();c=cam(30);go(c,n,(0,(103.6,-3.5,ZR+1.75),(109.5,-1.0,ZR+.85)),(1,(100.8,-3.4,ZR+1.65),(106.8,-1.0,ZR+.88)))
def heap(x,y,R,h,z,mat,seed=1):
    v=[];f=[];m=26
    for j in range(m+1):
        for i in range(m+1):a=-R+2*R*i/m;b=-R+2*R*j/m;q=math.hypot(a,b)/R;v.append((x+a,y+b,z-.1+h*max(0,1-q)**.8*(1+.35*B.fbm(x+a,y+b,.6,3,seed))))
    for j in range(m):
        for i in range(m):a=j*(m+1)+i;f.append((a,a+1,a+m+2,a+m+1))
    B.mesh('heap',v,f,mat,True);r=random.Random(seed);S=Soup()
    for i in range(90):q=R*math.sqrt(r.random())*1.02;a=r.uniform(0,TAU);S.part(P.xfstone(r,(x+math.cos(a)*q,y+math.sin(a)*q,z+h*max(0,1-q/R)**.8+.03),r.uniform(.12,.28)))
    S.obj('heapst',mat)
def granite():return B.ground('granite',('#6f6a66','#989189','#bdb5aa'),1.5,.5,.03)
def s12(n):
    P.day(54,215);h=P.beach(n,(0,0),120,60,y0=6);sea=P.Sea(n,'swell',at=(0,14),amp=.5,alpha=.25,piers=False);S=Soup();r=random.Random(3)
    for i in range(52):S.box(0+r.uniform(-.04,.04),-1+i*.36,1.72,3.0,.34,.07,m=1)
    for y in np.arange(0,18,2.8):
        for q in(-1.35,1.35):S.tube((q,y,-3.4),(q,y,2.5),.12,m=0)
        S.tube((-1.5,y,1.62),(1.5,y,1.62),.10,m=0)
    S.obj('jetty',[P.wood(),P.plank()]);t=P.thoni();P.ride(t,sea,[(1,5.2,13.4),(n,5.3,13.2)],1,n,yaw=.12,L=21,k=.7);heap(-3.9,.2,1.8,1.3,h(-3.9,.2),granite(),3)
    for i in range(3):
        g=P.girder_only(True,P.rust(),'gir%d'%i);g.location=(8.4,.6-i*2.1,h(7,-1)+1.42);g.rotation_euler=(0,0,.12)
    for i,(x,a,b) in enumerate(((-.62,5.2,2.3),(.62,8.8,5.9),(-.62,12.2,9.3))):q=man('worker',(x,a,1.79),0,20+i*3);H.carry(q,1,n,[(x,a,1.79),(x,b,1.79)])
    q=man('worker',(-2.35,.9,h(-2.35,.9)),-62,31,'dig',(1,n),kw=dict(work=(0,-.80,.42)));P.wet(.4);P.palms(n,[(-13,-1,h(-13,-1)),(-17,2,h(-17,2))]);dayair()
    c=cam(29);go(c,n,(0,(.4,-7.4,3.7),(-1.05,3.4,2.0)),(1,(.2,-6.2,3.5),(-1.15,3.4,2.1)))
def s13(n):
    P.day(50,215);h=P.landing(74,True,40,520);P.longtrack(74,420);sea=P.Sea(n,'swell',at=(74,-60),amp=.6);b=P.Bridge(False,False,(0,2));x0,x1=121,91;t=P.steam1914(-1,0,stone=8);t.run([(1,x0),(n,x1)]);P.smoke(lambda f:(x0+(x1-x0)*(f-1)/n+1.75,0,ZR+3.6),n,2,.32,5,2.8,(2.2,.6),colr='#e9ebe6',seed=2,a=.30)
    for i in range(4):q=man('worker',(-13.9-6.8*i-1.4*(i%2),-.45,1.86),0 if i%2 else 30,50+i,parent=t.R);P.seated(q,1,n,.02);q.root.rotation_euler.z=math.pi+(.3 if i%2 else -.4)
    r=random.Random(5);P.palms(n,[(x,y,h(x,y)) for x,y in ((150,12),(163,20),(139,17),(178,10),(121,13),(112,19),(196,22),(134,-30),(104,12))],near=5);B.scatter(B.tufts(),[(x,y,h(x,y)) for x,y in [(r.uniform(88,150),r.choice((-1,1))*r.uniform(3,16)) for _ in range(900)]],'gr',.7,1.6);dayair()
    c=cam(27);go(c,n,(0,(108.0,-10.0,ZR+2.2),(119,0,ZR+1.3)),(1,(103.4,-11.2,ZR+3.2),(109.5,0,ZR+1.1)))
def s14(n):
    P.day(58,205);x=px(1);sea=P.Sea(n,'calm',at=(x,-6),alpha=.10,amp=.8);P.seabed(n,(x,0),42,step=.7);b=P.Bridge(False,False,(0,22));b.pier[0].hide_render=True;q=b.pier[1]
    for f in range(1,n+3,3):s=.10+.90*S01((f-2)/(n*.86));q.scale=(1,1,s);q.location=(x,0,-4+4*s);q.keyframe_insert('scale',frame=f);q.keyframe_insert('location',frame=f)
    staging(x);R,J,h=P.crane(12.5,6.2);R.location=(x+4.6,3.2,3.4);J.rotation_euler=(0,0,math.pi+.48)
    for a in range(4):S=Soup();S.tube((x+4.6+(-1.4 if a%2 else 1.4),3.2+(1.4 if a>1 else -1.4),-3.6),(x+4.6+(-1.4 if a%2 else 1.4),3.2+(1.4 if a>1 else -1.4),3.4),.14);S.obj('cp',P.wood())
    k=empty('skip');S=Soup();S.part(B.lathe(0,0,[(.42,0),(.60,.1),(.66,.9),(.58,.9),(.5,.2)],20),0);S.part(B.lathe(0,0,[(.3,.72),(.57,.76),(.0,.84)],16),1);S.obj('skipm',[P_('skp','#e8a024',.45),P_('wetconc','#8f8b82',.35)],True,.6,k);tp=lambda f:V((x-.1,.4,3.4+12.1));zz=lambda f:7.2+1.5*abs(math.sin(f*TAU/52));P.hoist(tp,k,[(f,V((x-.1+.12*math.sin(f*.2),.4,zz(f))),f*.012) for f in range(1,n+3,2)],1.8,.45)
    S=Soup();S.part(B.lathe(0,0,[(.22,0),(.17,.6),(.13,1.2),(.09,2.2)],10));j=S.obj('pour',P_('wetconc','#8f8b82',.35),True)
    for f in range(1,n+3,2):top=-4+(.10+.90*S01((f-2)/(n*.86)))*(ZC+4);d=max(.05,zz(f)-top);j.location=(x-.1,.4,top);j.scale=(1+.15*math.sin(f*1.7),1+.15*math.cos(f*1.3),d/2.2);j.keyframe_insert('location',frame=f);j.keyframe_insert('scale',frame=f)
    man('worker',(x-2.6,-2.0,3.4),40,5,'dig',(1,n),kw=dict(work=(.0,-.78,.02)));man('worker',(x+2.4,-4.4,3.4),-28,8,'look_up',(1,n),kw=dict(pitch=20,shade=False));q=man('worker',(x-.6,-4.3,3.4),20,12);H.carry(q,1,n,[(x+1.5,-3.8,3.42),(x-2.6,-4.8,3.42)]);P.fish(n,(x-5,-6,-1.7),12,2.2);boats(n,sea,[('row',(x-8.5,-7.5),(x-7,-6.8),0)]);P.wet(.26);dayair()
    c=cam(25);go(c,n,(0,(x-6.5,-15.5,5.4),(x-.2,-.5,.9)),(1,(x-5.2,-14.5,7.6),(x,0,3.2)))
def s15(n):
    P.day(50,205);sea=P.Sea(n,'swell',at=(90,-16),amp=.7);b=P.Bridge(False,False,(0,NR()));k=0
    for i in range(0,60):
        o=b.pier[i];f=1+(i-1)*1.25 if i<26 else 32+(i-26)*.3
        if i<1:continue
        key(o,'location',[(0,(px(i),0,-10)),(int(f),(px(i),0,-10)),(int(f)+7,(px(i),0,.45)),(int(f)+10,(px(i),0,0))])
        if i<9:P.splash((px(i),-2.8,.2),int(f)+3,3.0,2.3,18,i,(0,-.3),22);P.splash((px(i),2.8,.2),int(f)+3,2.6,2.3,10,i+40,(0,.3),22)
    for i in range(60,NR()+1):
        if i in b.pier:key(b.pier[i],'location',[(0,(px(i),0,-10)),(42,(px(i),0,-10)),(45,(px(i),0,0))])
    boats(n,sea,[('sail',(96,-24),(104,-22),2)]);dayair();c=cam(24);go(c,n,(0,(48,-13,6.2),(84,0,3.4)),(1,(76,-12,7.4),(116,0,3.0)))
NR=lambda:P.NR_
def gapset(n,i=1,clear=False,sun=205,**k):
    """row of piers; spans before i are in place"""
    P.day(54,sun);sea=P.Sea(n,'calm',at=(sx(i),-10),amp=1.2);b=P.Bridge(True,False,near=(i-1,));b.drop(range(i,NR()));[setattr(b.span[j],'hide_render',True) for j in range(-P.NL,0)];return sea,b
def s16(n):
    sea,b=gapset(n);x=sx(1);R,J,h=P.crane(15.5,10.2);R.location=(px(1)-3.4,1.1,ZR-.1);top=lambda f:pos(f)*0+V((pos(f).x,pos(f).y,ZR+14.6))
    fk=swingdrop(n,4,n+16,x,x+1.2,-9,ZR+4.6,ZR+.9,.75);D={f:p for f,p,_ in fk};pos=lambda f:D[f]
    for f,p,y in fk:d=p-R.location;J.rotation_euler=(0,0,math.atan2(d.y,d.x));J.keyframe_insert('rotation_euler',frame=f)
    g=P.girder_only(True,P.rust());P.hoist(top,g,fk,2.6,4.4)
    man('worker',(px(2)-.2,-1.6,ZC),65,5,P.wave,(1,n),kw=dict(S='L',look=(x,-4,ZR+3)));man('worker',(px(2)+.3,.9,ZC),45,9,'point',(1,n),kw=dict(target=(x,-3,ZR+3)));man('worker',(px(1)-1.9,-1.9,ZR-.085),-40,14,P.wave,(1,n),kw=dict(S='R',look=(x,-5,ZR+3),ph=1));boats(n,sea,[('sail',(86,26),(83,24),0)]);dayair()
    c=cam(26);go(c,n,(0,(70,-24,8.6),(66.8,-1.5,7.6)),(1,(68.6,-20.5,8.6),(66.6,0,7.4)))
def s17(n):
    sea,b=gapset(n);x=sx(1);S=Soup();S.box(0,0,-.5,14.6,4.0,1.35,m=0);S.box(0,0,.85,14.9,4.3,.12,m=1);pt=S.obj('pont',[P_('pontc','#1f7f8c',.5),P.plank()]);bs=P.bus();bs.parent=pt;bs.location=(0,0,.97)
    for f in range(1,n+3,3):pt.location=(x-15*(1-S01((f+10)/26))**1.0,-3.8,.06*math.sin(f*.12));pt.rotation_euler=(.012*math.sin(f*.1),.010*math.sin(f*.13),0);pt.keyframe_insert('location',frame=f);pt.keyframe_insert('rotation_euler',frame=f)
    R,J,h=P.crane(15.5,10.2);R.location=(px(1)-3.4,1.1,ZR-.1);J.rotation_euler=(0,0,-.12);g=P.girder_only(True,P.rust());fk=[(f,V((x+.16*math.sin(f*.2)*(1-S01(f/(n*.5))),-.0-.5*(1-S01(f/(n*.5))),ZR+2.4*(1-S01((f-6)/(n*.52))))),0) for f in range(1,n+3,2)];P.hoist(lambda f:V((x,-.1,ZR+14.6)),g,fk,2.6,4.4)
    man('worker',(px(2)-.1,-1.7,ZC),20,5,P.wave,(1,n),kw=dict(S='L'));man('worker',(px(1)-1.9,-1.75,ZR-.085),-15,14,'stand',(1,n));man('villager_man',(px(2)+.5,1.0,ZC),35,9,'talk',(1,n));boats(n,sea,[('sail',(88,-10),(86,-8),3)]);dayair()
    c=cam(48);go(c,n,(0,(x+2.4,-47,5.6),(x,0,4.6)),(1,(x-.4,-43,5.4),(x,0,4.5)))
def s18(n):
    P.day(56,215);sea=P.Sea(n,'swell',at=(66,-10),amp=.7);b=P.Bridge(near=(0,1,2,3));b.drop((1,2,3,4,5,6,7,8));x=66.0;z=ZR
    for i in(1,2):S=Soup();P.girders(S,rv=True);P.track(S,-PITCH/2,PITCH/2,rails=False);o=S.obj('bare',P.smats());o.location=(sx(i),0,ZR)
    S=Soup();P.track(S,0,15.5,False,rails=True,slp=False);S.box(15.52,0,-.12,.02,.01,.01,m=1);r=S.obj('newrail',P.smats());key(r,'location',[(1,(px(1)-9.3,0,ZR)),(fr(n,.80),(px(1)-.2,0,ZR)),(n,(px(1),0,ZR))])          # the new pair of rails slides forward over the sleepers
    for k,(dx,sd,per,ph) in enumerate(((.1,5,30,0),(2.2,9,30,2))):
        q=man('worker',(x+dx,.25,z-.14),0,sd);P.sledge(q);hits=H.dig(q,1-ph*6,n,work=(0,-.78,.17),every=per);P.sparks((x+dx,-.53,z+.04),[h for h in(hits or []) if h>1],9,k,.010,2.2)
    q=man('worker',(x+5.6,-1.75,z-.085),-62,22,P.wave,(1,n),kw=dict(S='R'));dayair()
    c=cam(31,8);go(c,n,(0,(x-2.7,-5.7,z+1.8),(x+1.1,.1,z+.55)),(1,(x-1.9,-5.2,z+1.6),(x+1.35,.1,z+.55)))
def s19(n):
    P.day(52,212);sea=P.Sea(n,'swell',at=(66,-16),amp=.8);b=P.Bridge(near=(0,1,2,3));x=sx(1)+.6;t=P.thoni();P.ride(t,sea,[(1,x,-26),(fr(n,.55),x,-16.8),(fr(n,.7),x,-15.4),(n,x,-15.8)],1,n,L=21,yaw=math.pi+.06,k=.8);P.wake(t,21,5.4,16)
    q=P.fisher(44);on(q,(.35,-6.6,t['deck']+.12),128,t);P.wave(q,1,n,'R');q=P.fisher(47);on(q,(-1.0,-4.9,t['deck']),60,t);P.act(q,1,n,lambda p,i,m:(p.set('neck',Rx(-14)),p.set('head',Rx(-16)),P.reach(p,'R',V((-.10,-.16,1.72)),(-.3,-.6,.4),(.9,0,.4),V((-1,0,-.4)),.2,False),None)[-1]);P.gulls(n,(60,-22,13),5,9);dayair()
    c=cam(24);go(c,n,(0,(x-18,-27,6.2),(x-1.0,-12,7.2)),(1,(x-15.0,-23.5,5.4),(x+.4,-8,6.8)))
def s20(n):
    P.day(52,205);sea=P.Sea(n,'swell',at=(0,-40),amp=.7);b=P.Bridge(near=(0,-1));P.collar([(s*x,0,a+.45,5.1) for s in(-1,1) for x,a in((34.6,2.3),(46.2,1.7))],n);e=[(1,29),(fr(n,.86),.0),(n,0)];P.clipx([P.black(),P.wood(),P.rail(),P.bright()],e);bpy.context.view_layer.update()
    for s in(-1,1):
        S=Soup();S.box(0,0,-.6,13,8,1.7,m=0);S.box(0,0,1.1,13.3,8.3,.15,m=1);o=S.obj('cb',[P_('pontc','#1f7f8c',.5),P.plank()]);R,J,h=P.crane(24,12);R.parent=o;R.location=(0,0,1.25);J.rotation_euler=(0,0,math.pi/2);g=Soup();g.laced((-2.7,0,-2.2),(2.7,0,-2.2),.4,.3,1.,bar=.08);g.laced((-2.7,0,0),(2.7,0,-.6),.4,.3,1.,bar=.08);g.beams([(-2.7,0,-2.2),(2.7,0,-2.2),(-2.7,0,0)],[(-2.7,0,0),(2.7,0,-.6),(2.7,0,-2.2)],.2,.2);pn=g.obj('panel',P.rust());X=lambda f:s*(8.6+22.4*(1-S01((f-1)/(n*.86))));fk=[]
        for f in range(1,n+3,2):o.location=(X(f),-12.8,0);o.keyframe_insert('location',frame=f);u=(f%26)/26;fk.append((f,V((X(f)-s*1.2,-1.5-3*(1-S01(u*1.6)),13.5+4*(1-S01(u*1.5)))),.3*(1-u)*s))
        P.hoist(lambda f:V((X(f),-.8,25)),pn,fk,1.6,2.4,.05);man('worker',(X(1)*0-3.6,-2.6,1.25),20,5+s,P.wave,(1,n),parent=o,kw=dict(S='R'));man('worker',(3.4,-3,1.25),-15,9+s,'point',(1,n),parent=o,kw=dict(target=(0,0,16)))
    boats(n,sea,[('row',(8,-44),(3,-40),1)]);dayair();c=cam(24);go(c,n,(0,(-9,-88,12),(0,0,11)),(1,(-6,-66,9.5),(0,0,11.5)))
def heelplat(s=-1):return P.platform(min(s*35.6,s*47.4),max(s*35.6,s*47.4),-8.2,-3.75,ZR-.15)
def s21(n):
    P.day(52,212);sea=P.Sea(n,'swell',at=(-40,-14),amp=.7);b=P.Bridge(near=(-1,-2));heelplat();w=b.leaf[0].o['weight'];hit=fr(n,.56)
    key(w,'location',[(1,(0,0,4.6)),(hit,(0,0,0)),(hit+2,(0,0,.10)),(hit+4,(0,0,0))],lin=True);L=b.leaf[0]
    for f,a in((1,0),(hit,0),(hit+3,.9),(hit+6,.2),(hit+9,.5),(hit+13,.3)):L.pose(f,a)
    S=Soup();[S.tube((x,y,5.3),(-5.35,0,13),.05) for x in(-6.8,-3.9) for y in(-3.2,3.2)];S.tube((-5.35,0,13),(-5.35,0,40),.09);q=S.obj('sl',P_('wire','#22282c',.6),parent=L.R);key(q,'location',[(1,(0,0,4.6)),(hit,(0,0,0)),(n,(0,0,0))],lin=True)
    P.dust((-38.4,-3.4,ZT+R_+1.3),hit,hit+4,14,.8,3,'#efe6d0',a=.3)
    for i,(x,y,rz) in enumerate(((-43.6,-5.4,18),(-41.2,-6.3,-20),(-38.6,-5.0,-24))):man('worker',(x,y,ZR-.15),rz,70+i*3,P.startle,(1,n),kw=dict(at=hit,look=(-38.4,-3.4,15)))
    dayair();c=cam(23);go(c,n,(0,(-45.6,-14.6,ZR+1.5),(-39.2,-1.5,ZR+6.0)),(1,(-45.0,-13.4,ZR+1.4),(-39.4,-1.5,ZR+5.4)))
def s22(n):
    P.day(54,212);sea=P.Sea(n,'swell',at=(40,-10),amp=.7);b=P.Bridge(near=(0,));P.platform(35.6,47.4,-8.0,-3.25,ZR-.15);P.leverstand(42.0,-5.6,ZR-.15,n,period=44,seed=3,amp=9);dayair()
    c=cam(24);go(c,n,(0,(40.3,-10.0,ZR+1.7),(43.7,-5.2,ZR+1.2)),(.35,(40.0,-10.4,ZR+1.6),(43.0,-4.8,ZR+1.8)),(1,(41.6,-16.5,ZR+1.4),(39.8,0,ZR+3.7)))
def sideview(n,frames,glow=None,x=-26,men=True,d=66):
    P.day(50,200);sea=P.Sea(n,'swell',at=(x,-30),amp=.6);b=P.Bridge(near=(-1,-2,0));b.open(frames);P.collar([(s*q,0,a+.45,5.1) for s in(-1,1) for q,a in((34.6,2.3),(46.2,1.7))],n)
    if glow:P.pulse(P.weightred(),glow)
    if men:heelplat();P.leverstand(-42.2,-5.9,ZR-.15,n,period=30,seed=3)
    return sea,b
def s23(n):
    sea,b=sideview(n,[(1,0),(fr(n,.45),0),(n+10,24)],[(1,0),(6,0),(12,.75),(18,.1),(24,.75),(30,.15),(n,.5)]);dayair();c=cam(28);go(c,n,(0,(-37,-46,11),(-33.5,0,11.6)),(1,(-37.6,-37,11.5),(-36.0,0,12.2)))
def s24(n):
    """see-saw on the beach: a stone lands on one end, the boy goes up on the other, as the leaf does behind him"""
    P.day(52,205);y0=-58;h=P.beach(n,(-18,y0-14),120,56,y0=y0+4,sl=.1);sea=P.Sea(n,'calm',at=(-18,y0+16),amp=1.2,alpha=.3);b=P.Bridge(near=(-1,));f1=fr(n,.28);b.open([(1,0),(f1,0),(fr(n,.85),58),(n,60)]);X,Y=-17.5,y0-3.4;z=h(X,Y)-.04;R=P.seesaw();R.location=(X,Y,z+.70);lg=next(o for o in bpy.data.objects if o.name=='log');lg.location=(X,Y,z);a0=.285
    A=[(1,a0),(f1,a0),(f1+7,-a0*1.02),(f1+11,-a0*.72),(f1+15,-a0)]                        # boy sits at +x: positive angle = his end down
    key(R,'rotation_euler',[(f,(0,a,0)) for f,a in A]);k=H.person('worker',8,turban=None,height=.74,hs=1.24,build=.9,beard=None,moustache=None,dhoti='#efe7d6',sash='#1f7fb0',border=None,shawl=None,stubble=0.);on(k,(1.72,.10,.035),-28,R);P.seated(k,1,n,.0,arms=.0) if False else P.seated(k,1,n,.02,arms=1.)
    st=B.stones(3,5,granite(),1.0)[1];o=B.link(bpy.data.objects.new('rock',st.data));o.scale=(.50,.46,.46)
    for f in range(1,n+3):
        e=R.rotation_euler;bpy.context.scene.frame_set(f);M=R.matrix_basis;p=M@V((-1.72,0,.30));q=max(0,f1-f)/24
        o.location=p+V((0,0,4.9*q*q+1.2*q));o.keyframe_insert('location',frame=f)
    P.dust((X-1.7,Y,z+.1),f1+5,f1+9,10,.28,4,'#f3e8cc',a=.3);man('worker',(X-3.0,Y+.5,h(X-3,Y+.5)),-20,22,P.wave,(1,n),kw=dict(S='R'));P.palms(n,[(-31,y0-5,h(-31,y0-5)),(-6,y0+1,h(-6,y0+1)-.1)]);P.wet(.4);dayair()
    c=cam(26);go(c,n,(0,(X-.1,Y-7.9,z+2.3),(X-1.1,Y+6,z+2.1)),(1,(X-.2,Y-7.4,z+2.2),(X-1.1,Y+6,z+2.5)))
def s25(n):
    P.day(46,212);sea=P.Sea(n,'swell',at=(-38,-14),amp=.7);b=P.Bridge(near=(-1,),lift=False);b.leaf=[P.Leaf(-1,rv=True),P.Leaf(1)];b.base=P.liftpiers();a0,a1=14,50;b.open([(1,a0),(n,a1)]);dayair();q=lambda a:-LX-R_*math.radians(a);c=cam(27)
    go(c,n,(0,(q(a0)-3.6,-17.5,ZT+3.2),(q(a0)-1.3,-2.4,ZT+3.0)),(1,(q(a1)-3.0,-15.0,ZT+2.2),(q(a1)-.9,-2.4,ZT+3.0)))
def s26(n):
    P.day(50,205);y0=-62;h=P.beach(n,(-24,y0-14),120,56,y0=y0+4,sl=.1);sea=P.Sea(n,'calm',at=(-24,y0+16),amp=1.2,alpha=.3);b=P.Bridge(near=(-1,));per=n*1.3;an=lambda f:.5-.5*math.cos(TAU*(f-1)/per*.96);fk=[(f,10+34*an(f)) for f in range(1,n+3,2)];[b.leaf[0].pose(f,a) or b.leaf[1].pose(f,a) for f,a in fk];X,Y=-26.2,y0-4.6;z=h(X,Y)+.02;yaw=math.radians(-62);R=P.rocker();d=V((math.sin(yaw),-math.cos(yaw),0))
    S=Soup();[S.box(0,-1.05+i*.30,-.10,3.0,.285,.12) for i in range(8)];w=S.obj('mat',P.plank());w.location=(X,Y,z+.03);w.rotation_euler=(0,0,.05);z+=.05
    for f in range(1,n+3,2):a=.10-.42*an(f);R.location=V((X,Y,z))+d*(1.1*a);R.rotation_mode='XYZ';M=B.Matrix.Rotation(yaw,3,'Z')@B.Matrix.Rotation(a,3,'X');o=V((0,0,1.1));R.rotation_euler=M.to_euler();R.location=V((X,Y,z+1.1))+d*(1.1*-a*-1)-M@o;R.keyframe_insert('location',frame=f);R.keyframe_insert('rotation_euler',frame=f)
    q=H.person('villager_man',12,shawl=None);on(q,(0,-.02,0),0,R);P.seated(q,1,n,.43);P.wet(.4);dayair();c=cam(27);go(c,n,(0,(X+1.0,Y-5.0,z+1.8),(X+.35,Y+6,z+2.3)),(1,(X+.9,Y-4.6,z+1.75),(X+.30,Y+6,z+2.6)))
def s27(n):
    sea,b=sideview(n,[(1,3),(5,3),(fr(n,.84),75),(n,75)],[(1,.25),(n,.25)]);boats(n,sea,[('coaster',(17,-44),(12,-30),1)]);P.gulls(n,(0,-14,30),5,9);dayair();c=cam(24);go(c,n,(0,(-22.5,-68,14),(-22.5,0,13.5)),(1,(-25.5,-68,17),(-25.5,0,17.5)))
def s28(n):
    P.day(54,215);h=P.landing(74);P.longtrack(74,300);sea=P.Sea(n,'swell',at=(70,-30),amp=.7);b=P.Bridge(near=(0,1));b.drop(range(3,NR()));[setattr(b.pier[i],'hide_render',True) for i in range(3,NR()+1)];t=P.steam1914(1,5,garland=True);x0,x1=84,99.5;t.run([(1,x0),(n,x1)]);P.smoke(lambda f:(x0+(x1-x0)*(f-1)/n-1.75,0,ZR+3.6),n,2,.32,5,2.8,(-1.6,.8),colr='#f0f2ee',seed=2,a=.30)
    for c_,x in enumerate(t.cars[:3]):
        for j in range(3):q=man(('villager_woman','villager_man')[(j+c_)%2],(x-2.2-j*2.5,-.62,.55),0,10+c_*3+j,P.wave,(1,n),parent=t.R,lod=1 if c_ else 0,kw=dict(S='R' if j%2 else 'L',other=False,ph=j))
    z=ZR-.33
    for i,(kd,x,y,rz) in enumerate((('worker',102.6,3.3,-20),('villager_woman',104.0,3.5,-24),('villager_man',105.6,3.4,-28),('villager_man',101.0,3.7,-10),('worker',107.4,3.8,-30))):man(kd,(x,y,z),rz if y>0 else rz-95,30+i,P.wave,(1,n),kw=dict(S='R' if i%2 else 'L',ph=i*.9))
    H.crowd(16,('villager_man','villager_woman','worker'),[(88+i*1.0,3.6+(i%3)*.9,z,.0) for i in range(16)],['talk','look_up','stand'],4,1,n);P.palms(n,[(x,y,h(x,y)) for x,y in((92,10),(101,13),(112,11),(122,16),(86,17),(131,12))]);dayair()
    c=cam(28);go(c,n,(0,(108.8,-5.4,ZR+1.9),(96,.6,ZR+1.3)),(1,(110.2,-5.0,ZR+1.8),(98.6,.7,ZR+1.4)))
def s29(n):
    P.storm(n,flash=(at('s29',70.72),at('s29',71.44)),moon=2.2);h=P.beach(n,(0,-4),150,80,y0=9,sl=.17,step=.8,top=4.2);sea=P.Sea(n,'storm',at=(0,30),amp=.55);b=P.Bridge(rng=(-30,30))
    for o in list(b.pier.values())+list(b.span.values())+[b.base]+[l.base for l in b.leaf]:o.location.y+=74
    P.palms(n,[(-5.2,6.4,h(-5.2,6.4)),(6.6,7.2,h(6.6,7.2)),(-9,5,h(-9,5)),(10,-2,h(10,-2)),(-10,1,h(-10,1)),(-14,-3,h(-14,-3))],1.)
    V_=P.vallam(0);Y=lambda f:-.2-1.0*S01(f/n)
    for f in range(1,n+3,2):V_.location=(1.45,Y(f),h(1.45,Y(f)-1)+.34+.05*math.sin(f*.5));V_.rotation_euler=(-.13,.05*math.sin(f*.31),-.12);V_.keyframe_insert('location',frame=f);V_.keyframe_insert('rotation_euler',frame=f)
    for i,dx in enumerate((-.80,.80)):loc=V((dx,4.3,-.42));q=man('worker',loc,0,30+i*3,parent=V_);P.work(q,1,n,lambda f,dx=dx:V((-.20,-.52,1.05+.03*math.sin(f*.4))),lambda f,dx=dx:V((.20,-.52,1.05+.03*math.sin(f*.4))),thumb='in',local=True,strain=1.6,look=(0,-6,1.2))
    q=P.fisher(45);x=-1.7;H.walk(q,1,n,[(x-.5,2.2,h(x-.5,2.2)),(x+.2,-2.4,h(x+.2,-2.4))]);ln=P.lantern(True);ln.scale=(1.35,)*3;ln.parent=q.arm;ln.parent_type='BONE';ln.parent_bone='handR';ln.location=(0,.42,0);ln.rotation_euler=(math.pi/2,0,0);lp=P.lamp((0,0,.12),70,(1,.62,.28),.1,ln)
    for f,xx in((6,-9),(20,3),(34,-4),(48,9),(60,-6)):P.splash((xx,10.5,.6),f,3.4,3.0,22,f,(.4,-.4),26,'#d6ebe8')
    stormair(320);c=cam(27);P.rain(c,n);go(c,n,(0,(-.2,-9.6,h(0,-9)+1.7),(.1,4,h(0,-2)+1.55)),(1,(.1,-8.6,h(0,-9)+1.6),(.2,4,h(0,-2)+1.65)))
def s30(n):
    """near Dhanushkodi: an empty track on the sand, one lantern, one wave"""
    hit=at('s30',73.92)+8;P.storm(n,flash=(5,at('s30',75.12)),moon=2.0);f=lambda x,y:1.15+.10*B.fbm(x,y,.2,3,5)-max(0,y-7)*.22-max(0,-y-22)*.1;B.terrain(f,-60,60,-34,34,.8,P.sand(),name='spit');P.longtrack(-60,60,1.55);sea=P.Sea(n,'storm',at=(0,4),amp=.34,piers=False,bore=((0,-1),9.0,-3.2-9.0*hit/24-1.5,4.8,4.2));key(sea.o,'location',[(1,(0,0,0)),(hit-6,(0,0,0)),(hit+14,(0,0,2.0)),(n,(0,0,1.7))])
    S=Soup();S.tube((1.9,-1.6,.9),(1.9,-1.6,3.5),.07,.06);S.tube((1.9,-1.6,3.4),(1.15,-1.6,3.4),.04);S.obj('post',P.wood());e=empty('lan',(1.2,-1.6,3.36));l=P.lantern(True);l.parent=e;l.location=(0,0,-.62);l.scale=(2.1,)*3;S=Soup();S.tube((0,0,0),(0,0,-.06),.012);S.obj('hk',P.black(),parent=e);lp=P.lamp((0,0,-.40),420,(1,.60,.25),.12,e)
    for g in range(1,hit+1,2):e.rotation_euler=(.18*math.sin(g*.23),.42*math.sin(g*.29)+.12,0);e.keyframe_insert('rotation_euler',frame=g)
    for k in range(0,10):t=k*2/24;e.location=(1.2+1.0*t,-1.6-6.5*t,3.36+1.2*t-2.2*t*t);e.rotation_euler=(-3*t,4*t,0);e.keyframe_insert('location',frame=hit+k*2);e.keyframe_insert('rotation_euler',frame=hit+k*2)
    key(e,'location',[(1,(1.2,-1.6,3.36))]);lp.data.energy=420;lp.data.keyframe_insert('energy',frame=hit+3);lp.data.energy=0;lp.data.keyframe_insert('energy',frame=hit+9);g=B._M['pb_lampglass'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'];P.nkey(g,[(1,14),(hit+3,14),(hit+9,0)])
    for x,k in((-9,-3),(-3,0),(3,1),(9,-2),(0,5)):P.splash((x,.8,1.8),hit+k,4.6,3.6,26,int(x)+20,(0,-1.),28,'#d6ebe8')
    for q,x in((8,-6),(22,5)):P.splash((x,9.5,.6),q,3.0,3.,18,q,(0,-.5),26,'#d6ebe8')
    stormair(260);c=cam(27);P.rain(c,n);go(c,n,(0,(-3.2,-11.6,3.8),(.9,0,2.6)),(.45,(-3.2,-12.4,5.2),(.8,0,3.0)),(1,(-3.0,-13.4,7.6),(.6,2,3.4)))
def s31(n):
    q=[(0,4),(1,10),(2,17),(3,24),(4,31),(5,37),(6,43)];wreck(n,q,at_=(90,-10),bore=((.34,.94),17,8,4.2,6.),flash=(8,30),near=range(0,8),splashes=[(i,f-2,8) for i,f in q]);stormair()
    c=cam(24);P.rain(c,n);go(c,n,(0,(49,-22,13.5),(66,1,5.5)),(1,(74,-25,14.5),(96,1,5.0)))
def s32(n):
    P.undersea(n,strength=2.2,col_='#0d4a5c',deep='#062a38',top='#2f8a92',dark=.50);P.seabed(n,(0,0),40,z=-6.2,step=.6,caus=.35);o=P.girder_only(True,P_('fallred','#d6532e',.6));hit=fr(n,.62)
    for f in range(1,n+3,2):
        t=min(1,f/hit);e=S01(t*.9+.05);z=-1.4+(-4.72+1.4)*t**1.15;w=max(0,1-t);p=0 if f<hit else math.exp(-(f-hit)/5)*math.sin((f-hit)*.9)*.10;o.location=(.6*w,.2-1.2*w,z+p);o.rotation_euler=(.75*w+.05,.34*w-.03,.18+.55*w);o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
    P.bubbles(lambda f:(random.Random(f).uniform(-5,5),random.Random(f+5).uniform(-1,1),-1.4-3.3*min(1,f/hit)),n,1,3,.055,1.9);[P.splash((u,-.7,-6.2),hit-1+abs(int(u)),.35,1.5,16,int(u)+9,(0,-.10),40,'#b9b48e',False,.55) for u in(-5,-2.5,0,2.5,5)];b2=P.sunkgirder((-6,7.5,-5.6),40);b3=P.sunkgirder((8,10,-5.7),-30)
    P.mood(27,'#0d4a5c',1.);c=cam(26);go(c,n,(0,(-3.4,-12.6,-3.0),(0,0,-2.9)),(1,(-2.6,-11.0,-4.3),(0,0,-4.5)))
def board(n,gone=()):
    """the end of the standing track, a floor beside it, and six blank calendar leaves on a line, one for each month"""
    z=ZR-.13;x=px(1)-3.6;P.platform(px(1)-9.5,px(1)+1.1,-5.8,-1.2,z,rail_=False);P.sheets(n,(x+1.0,-1.5,z+2.45),(x+1.5,-5.35,z+2.45),6,gone,z);return x,z
def s33(n):
    """six months are fixed: six blank calendar leaves, and the empty piers behind them"""
    P.day(50,215);sea=P.Sea(n,'swell',at=(66,-12),amp=.5);b=P.Bridge(near=(0,1));b.drop(range(1,NR()));x,z=board(n);q=man('villager_man',(x+.45,-4.75,z),-78,18,shawl=None);H.talk(q,1,n,look=(x-.2,-1.9,z+1.5))
    q=man('worker',(x+.2,-2.0,z),-62,23,'point',(1,n),kw=dict(target=(x+20,-9,ZR+.5)));dayair();c=cam(27);go(c,n,(0,(x-6.4,-4.5,z+2.6),(x+3.2,-2.9,z+1.05)),(1,(x-5.6,-4.3,z+2.5),(x+3.4,-2.9,z+1.1)))
def s34(n):
    P.day(52,212);sea=P.Sea(n,'swell',at=(60,-10),amp=.6);b=P.Bridge(near=(-3,-2,-1,0,1));b.drop(range(-NR(),-3));x=-56;q=P.engineer();P.scroll(q,'L');z=ZR-.085
    H.walk(q,1,n,[(x-3.2,-1.72,z),(x,-1.72,z)]);H._show(q,1,('scroll',));s=q
    for i,(dx,y) in enumerate(((-1.7,-1.5),(-3.3,-1.95))):p=man('worker' if i else 'villager_man',(x+dx,y,z),0,25+i*4);H.walk(p,1,n,[(x-3.2+dx,y,z),(x+dx,y,z)])
    dayair();c=cam(33,8);go(c,n,(0,(x+1.6,-3.6,z+1.75),(x-3.6,-1.1,z+1.12)),(1,(x+3.4,-3.2,z+1.65),(x-.6,-1.35,z+1.12)))
def s35(n):
    P.day(54,215);h=P.landing(74);P.longtrack(74,330);sea=P.Sea(n,'swell',at=(70,-30),amp=.5);b=P.Bridge(near=(0,1));b.drop(range(-NR(),-2));b.drop(range(1,NR()));[setattr(b.pier[i],'hide_render',True) for i in range(3,NR()+1)];t=P.Train(-1);x=0
    for i in range(5):x-=P.flatcar(t,x)
    t.run([(1,97),(n,91.5)]);z=ZR-.33;R,J,q=P.crane(13,8.5);R.location=(105.4,6.2,z);g=P.girder_only(True,P_('newred','#d6402a',.45));top=lambda f:V((105.4,6.2,z))+V((8.5*math.cos(a(f)),8.5*math.sin(a(f)),12.5));a=lambda f:math.radians(-140+20*S01(f/n));pos=lambda f:top(f)+V((.3*math.sin(f*.15),.2*math.sin(f*.12),-6.6+1.2*S01(f/n)))
    for f in range(1,n+3,2):J.rotation_euler=(0,0,a(f));J.keyframe_insert('rotation_euler',frame=f)
    P.hoist(top,g,[(f,pos(f),.12*math.sin(f*.08)) for f in range(1,n+3,2)],2.4,4.4)
    for i,(xx,y,rz,an) in enumerate(((96.8,-3.1,40,P.wave),(99.4,-3.6,-14,'talk'),(103.0,-3.0,-40,'point'))):man('worker',(xx,y,z),rz,60+i,an,(1,n),kw=dict(target=(101,2,ZR+5)) if an=='point' else {})
    P.palms(n,[(x,y,h(x,y)) for x,y in((94,14),(118,12),(127,17),(87,20))]);dayair();c=cam(26);go(c,n,(0,(97.5,-13.2,ZR+2.6),(101,0,ZR+2.6)),(1,(95.5,-12.2,ZR+2.4),(98.6,0,ZR+2.7)))
def s36(n):
    P.day(52,212);sea=P.Sea(n,'calm',at=(66,-12),alpha=.16,amp=1.3);P.seabed(n,(66,-10),34,step=.7);b=P.Bridge(near=(0,));b.drop(range(1,NR()));z=1.15;S=Soup();x=66
    P.platform(x+.6,x+7,-9.6,-5.6,z,rail_=False);[S.tube((x+u,y,-3.4),(x+u,y,z+.3),.12) for u in(.8,3.6,6.6) for y in(-9.4,-5.8)];S.obj('pl',P.wood());q=P.engineer();P.scroll(q,'L');on(q,(x+1.5,-7.9,z),-62);H.talk(q,1,n,look=(x-1.8,-9.6,1.9));H._show(q,1,('scroll',));man('worker',(x+2.7,-6.9,z),-55,23,'stand',(1,n))
    R=P.vallam(0);P.ride(R,sea,[(1,x-2.6,-9.4),(n,x-2.2,-9.3)],1,n,yaw=.55,k=.8);f=P.fisher(41);on(f,(.35,-1.0,R['deck']),2,R);bpy.context.scene.frame_set(1);H.talk(f,1,at('s36',89.64),look=(x+1.5,-7.9,2.5));H.point(f,at('s36',89.64)+1,n,(x-9,-20,-1.2));f=P.fisher(46);on(f,(.0,2.3,R['deck']),20,R);P.hold(f,1,n,(.38,-.30,1.25),(.5,-.05,.98),amp=.06);P.wet(.3);dayair()
    c=cam(31,9);go(c,n,(0,(x-1.9,-16.0,3.2),(x-.1,-8.4,1.75)),(1,(x-1.6,-15.0,3.0),(x-.2,-8.4,1.8)))
def s37(n):
    P.day(60,200);sea=P.Sea(n,'calm',at=(0,0),alpha=.07,amp=1.0,piers=False);P.seabed(n,(0,0),34,step=.5);P.sunkgirder((3.6,-6.6,-2.45),14,(3,2));P.sunkgirder((-7,7.5,-2.5),-32);P.sunkgirder((15,3,-2.5),60);P.corals([(9.5,-9.4,-2.9),(-1.8,-8.6,-2.9),(-3,-3,-2.9),(8,-3,-2.9),(1,-9.6,-2.9)]);P.fish(n,(4,-7.6,-1.5),18,2.6)
    R=P.vallam(0);P.ride(R,sea,[(1,-1.0,-1.6),(n,.2,-1.9)],1,n,yaw=.75,k=.8);f=P.fisher(41);on(f,(.42,-.9,R['deck']),14,R);bpy.context.scene.frame_set(20);P.pointdown(f,1,n,(9.0,-7.0,-.9),4,'L',14);f=P.fisher(46);on(f,(.35,1.4,R['deck']),24,R);bpy.context.scene.frame_set(20);P.pointdown(f,1,n,(9.0,-5.0,-1.2),16,'L',12);P.wet(.17);dayair()
    c=cam(27);go(c,n,(0,(2.4,-9.6,4.6),(.6,-2.2,.7)),(.45,(3.0,-12.4,6.2),(1.9,-4.4,-.4)),(1,(3.4,-14.8,8.0),(2.6,-6.6,-1.9)))
def s38(n):
    P.day(52,212);h=P.beach(n,(0,0),110,56,y0=9,sl=.07);sea=P.Sea(n,'swell',at=(0,20),amp=.5,piers=False);b=P.Bridge(spans=False,rng=(-30,30));[setattr(o.location,'y',o.location.y+46) for o in list(b.pier.values())+[b.base]+[l.base for l in b.leaf]]
    dx,dy=.80,-.60;yw=math.atan2(dy,dx);L=4.4
    for k,(x0,y0,sd,m) in enumerate(((-1.6,-1.2,21,P.plank()),(-3.6,1.2,33,P.wood()),(1.2,2.2,45,P.plank()))):          # two men to a beam, coming towards us
        for j,w in enumerate((1.4,-1.4)):q=man('worker',(0,0,0),0,sd+j*3);x,y=x0+dx*w,y0+dy*w;P.shoulder(q,1,n,[(x,y,h(x,y)),(x+2.6*dx,y+2.6*dy,h(x+2.6*dx,y+2.6*dy))],'L');hh=q.h
        S=Soup();S.box(0,0,-.09,L,.20,.18);o=S.obj('beam',m)
        for f in range(1,n+2):u=2.6*(f-1)/(n-1);xx,yy=x0+dx*u,y0+dy*u;o.location=(xx+.20*-dy,yy+.20*dx,h(xx,yy)+1.47*hh+.09+.012*math.sin(f*.5));o.rotation_euler=(0,0,yw);o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
    P.wet(.4);dayair();c=cam(30);go(c,n,(0,(1.6,-9.4,h(2,-9)+1.75),(-.9,0,h(0,0)+1.2)),(1,(2.0,-9.0,h(2,-9)+1.75),(-.2,0,h(0,0)+1.15)))
def s39n(n):
    """48 hours: two days and two nights pass while the barge grows on the beach"""
    sun=P.day(52,205);h=P.beach(n,(0,0),110,56,y0=8.6,sl=.07);sea=P.Sea(n,'swell',at=(0,20),amp=.5,piers=False);b=P.Bridge(spans=False,rng=(-30,30));[setattr(o.location,'y',o.location.y+46) for o in list(b.pier.values())+[b.base]+[l.base for l in b.leaf]]
    bg=bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].links[0].from_node
    for i in range(0,n+3,2):
        u=2*(i/n)*.94+.03;ph=(u%1);d=.5-.5*math.cos(TAU*ph);d=.45+.55*S01(d*1.35);az=math.radians(110+190*ph);el=math.radians(24+36*d);sun.rotation_euler=V((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el))).to_track_quat('Z','Y').to_euler();sun.keyframe_insert('rotation_euler',frame=i);sun.data.energy=1.1+4.0*d;sun.data.keyframe_insert('energy',frame=i);sun.data.color=(.55+.45*d,.74+.225*d,1-.1*d);sun.data.keyframe_insert('color',frame=i)
        for k,v0,v1 in((3,.20,.62),(4,.22,1.35)):bg.inputs[k].default_value=v0+(v1-v0)*d;bg.inputs[k].keyframe_insert('default_value',frame=i)
    P.linear(sun);y0=1.2;z=h(0,y0)+.35;W,L=6.2,12.;S=Soup()
    for q in(-2.4,0,2.4):S.box(q,y0,z-.25,.34,L,.34)
    S.obj('keel',P.wood());PL=[]
    def drop(o,f,dz=2.2):show(o,f);l=o.location.copy();key(o,'location',[(f,l+V((0,0,dz))),(f+4,l),(f+6,l+V((0,0,.05))),(f+8,l)])
    m=int(L/.52)
    for i in range(m):S=Soup();S.box(0,0,0,W,.48,.12);o=S.obj('pl',P.plank());o.location=(0,y0-L/2+.26+i*.52,z+.95);drop(o,int(3+i*n*.52/m))
    for s in(-1,1):
        for k in range(3):S=Soup();S.box(0,0,0,.14,L,.30);o=S.obj('side',P.wood());o.location=(s*W/2,y0,z+.05+k*.31);drop(o,int(2+k*7+(s>0)*3),1.2)
    for s,f in((-1,.60),(1,.70)):
        R,_=P.winch(n,.6,men=False);R.location=(s*1.55,y0-2.4,z+1.07);drop(R,int(n*f),3)
    S=Soup();[S.tube((s*2.7,0,0),(s*.35,1.8,6.0),.16,.13) for s in(-1,1)];S.tube((-1.75,.8,2.6),(1.75,.8,2.6),.1);S.tube((-.75,1.85,5.95),(.75,1.85,5.95),.12);o=S.obj('afr',P.wood());o.location=(0,y0+L/2-2,z+1.07);drop(o,int(n*.80),3)
    for i,(x,y,rz,sd) in enumerate(((-3.95,-3.0,72,5),(3.95,-2.0,-72,9),(-3.95,1.6,80,14),(3.95,2.8,-80,17))):q=man('worker',(x,y,h(x,y)),rz,sd);P.sledge(q);H.dig(q,1-i*5,n,work=(0,-.78,.62),every=22)
    for s in(1,):e=empty('lp',(s*2.2,-6.4,h(2,-6)));l=P.lantern(True);l.parent=e;l.scale=(1.9,)*3;P.lamp((0,-.0,.55),130,(1,.62,.3),.15,e)
    q=P.engineer();P.scroll(q,'L');on(q,(-1.9,-6.9,h(-1.9,-7)),24);H.talk(q,1,n,look=(0,0,2));H._show(q,1,('scroll',));P.wet(.4);dayair();c=cam(24);go(c,n,(0,(.8,-15.6,h(0,-14)+4.2),(0,1,z+1.5)),(1,(.2,-14.8,h(0,-13)+4.8),(0,1,z+1.8)))
def s40(n):
    P.undersea(n);P.seabed(n,(0,0),40,step=.5,caus=.8);P.sunkgirder((0,0,-2.45),0,(0,0));P.corals([(-3.4,1.9,-2.9),(3.6,2.4,-2.9),(-5,-1.9,-2.9)]);P.fish(n,(2.6,3.4,-1.5),14,2.2);P.shafts_light(n,(0,3));hit=fr(n,.55);tp=V((.0,-.78,-2.75));S=Soup();S.part(P.ring((0,0,0),.15,.028));sh=S.obj('ringb',P.bright());sh.location=tp+V((0,0,.11));sh.rotation_euler=(0,0,0)
    k=P.hook(.95);hp=lambda f:tp+V((.0,0,.225))+V((-.02,-.03,.30))*(1-S01((f-3)/(hit-3)))+V((0,0,.010*math.sin(f*.3)*(f<hit)))
    for f in range(1,n+3):k.location=hp(f);k.rotation_euler=(0,.35*(1-S01((f-3)/(hit-3))),1.57+0*f);k.keyframe_insert('location',frame=f);k.keyframe_insert('rotation_euler',frame=f)
    l=P.line(.024);P.stretch(l,[(f,hp(f)+V((0,0,.50)),(-1.6,.6,.3)) for f in range(1,n+3,1)])
    M=lambda f:P.lookmat((1.30,-.42+.02*math.sin(f*.2),-1.30+.025*math.sin(f*.17)),(-.74,-.14,-.30),(-.35,-.42,-.80));D=P.diver(31);P.swim(D,1,n,M,lambda f:hp(f)+V((.02,.0,.31)),lambda f:hp(f)+V((.03,-.02,.44)),look=lambda f:hp(f))
    M2=lambda f:P.lookmat((-2.6+.008*f,2.7+.02*math.sin(f*.2+1),-1.25+.03*math.sin(f*.15)),(.80,-.18,-.12),(.25,-.5,-.75));D2=P.diver(32);P.swim(D2,1,n,M2,None,None,look=lambda f:hp(f));P.bubbles(lambda f:(.30,-.72,-1.75),n,3);P.bubbles(lambda f:(-1.5,2.5,-1.4),n,4,5)
    P.mood(10,'#1a9aa0',1.);c=cam(31);go(c,n,(0,(-.55,-3.5,-1.75),(.05,-.4,-2.05)),(1,(-.35,-2.8,-1.9),(.02,-.5,-2.18)))
def s41(n):
    P.day(50,205);sea=P.Sea(n,'calm',at=(66,-12),amp=1.2,alpha=.25);P.seabed(n,(66,-6),34,step=.8);b=P.Bridge(near=(0,1,2));b.drop(range(1,40));x=sx(1);R=P.barge();P.ride(R,sea,[(1,x,-14),(n,x,-14)],1,n,yaw=math.pi,L=15,k=.5);P.winch(n,1.25,parent=R,loc=(0,-1.6,.86),seed=5,flip=True);g=P.girder_only(True,P.rust());g.rotation_euler=(.0,.0,.0)
    pos=lambda f:V((x+.1*math.sin(f*.2),-14+7.5+2.6,.2+2.4*S01((f+4)/(n+4))));tp=V((x,-14+7.5-1.0+2.42,.86+6.9));P.hoist(lambda f:tp,g,[(f,pos(f),.05*math.sin(f*.1)) for f in range(1,n+3,2)],2.2,4.4);l=P.line(.03);P.stretch(l,[(1,V((x,-14+1.75,2.05)),tp)]);drip(pos,n,60,3,w=(5.9,.8),s=.05)
    for k in range(6):P.splash((x-5+k*2,-3.9,.1),2+k*3,1.1,.9,10,k,(0,0),16)
    P.collar([(x,-3.9,6.2,1.0)],n,.1,.8);P.wet(.36);dayair();c=cam(27);go(c,n,(0,(x+.9,-17.6,3.5),(x-.05,-8,2.6)),(1,(x+.7,-16.9,3.4),(x-.05,-8,2.8)))
def rampset(n,i=1,g0=.1,g1=.9,ease=True,sun=205,sweep=False):
    """rails laid as a slope from a barge up to the pier tops; the girder is pulled up along them"""
    s=P.day(54,sun);sea=P.Sea(n,'calm',at=(sx(i),-10),amp=1.2);b=P.Bridge(near=(i-1,));b.drop(range(i,40));x=sx(i);S=Soup();S.box(0,0,-.6,16,5.0,1.5,m=0);S.box(0,0,.9,16.3,5.3,.12,m=1);o=S.obj('rb',[P_('pontc','#1f7f8c',.5),P.plank()]);o.location=(x,-15.0,0);zt=ZC+.10;a,e=V((0,-14.2,1.35)),V((0,-1.6,zt));d=(e-a).normalized()
    for q in(-4.6,4.6):r=P.ramp(a+V((x+q,0,0)),e+V((x+q,0,0))+d*1.6,.40)
    S=Soup()
    for q in(-4.6,4.6):
        for y,zz in((-9.8,3.2),(-5.4,4.6)):
            for w in(-.7,.7):S.tube((x+q+w,y,-3.4),(x+q+w*.6,y,1.35+(y+14.2)*d.z/d.y-.25),.13)
            S.tube((x+q-.8,y,1.35+(y+14.2)*d.z/d.y-.36),(x+q+.8,y,1.35+(y+14.2)*d.z/d.y-.36),.11)
    S.obj('trest',P.wood());g=P.girder_only(True,P.rust());th=math.atan2(d.z,d.y);u=lambda f:g0+(g1-g0)*(S01((f-1)/n) if ease else (f-1)/n)
    pos=lambda f:V((x,a.y,a.z))+d*((e-a).length*u(f))+V((0,-math.sin(th),math.cos(th)))*(1.40+.10)
    for f in range(1,n+3):g.location=pos(f)+d*(.05*math.sin(f*.5) if not ease else 0);g.rotation_euler=(th,0,0);g.keyframe_insert('location',frame=f);g.keyframe_insert('rotation_euler',frame=f)
    return s,sea,b,x,g,pos,d
def pullers(n,x,pos,z=ZC,seeds=(5,9),every=26):
    """two men in a row on each pier top haul a rope that comes up from the girder and runs through their hands"""
    for k,q in enumerate((px(1)+.45,px(2)-.45)):
        for j,y in enumerate((-.35,1.05)):man('worker',(q,y,z),0,seeds[k]+j*4,P.haul,(1,n),kw=dict(every=every+j*0))
        l=P.line(.024);P.stretch(l,[(f,V((q,-.62,z+1.05)),pos(f)+V(((-5.45 if k==0 else 5.45),.3,-.42))) for f in range(1,n+3,2)]);l=P.line(.024);P.stretch(l,[(1,V((q,-.62,z+1.05)),V((q,1.9,z+1.02)))])
def s42(n):
    s,sea,b,x,g,pos,d=rampset(n,1,.06,.86);pullers(n,x,pos);drip(pos,n,30,3,w=(5.9,.8),s=.045)
    for i,(dx,rz) in enumerate(((-6.6,200),(6.6,160))):q=man('worker',(x+dx,-15.2,1.02),rz-180,40+i,P.wave,(1,n),kw=dict(S='R' if i else 'L'))
    boats(n,sea,[('row',(x+14,-20),(x+12,-17),1)]);dayair();c=cam(24);go(c,n,(0,(x-13.5,-23.5,8.2),(x+.2,-6,4.0)),(1,(x-10.6,-23.5,10.2),(x+.2,-6,4.4)))
def s43(n):
    """the first girder: a week of slow heaving. Shadows of several days cross the pier"""
    s,sea,b,x,g,pos,d=rampset(n,1,.80,.86,False);q=pullers(n,x,pos,every=30);i=0
    for f in range(1,n+3,2):
        ph=((f-1)/n*3)%1;az=math.radians(150+120*ph);el=math.radians(34+24*math.sin(math.pi*ph));s.rotation_euler=V((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el))).to_track_quat('Z','Y').to_euler();s.keyframe_insert('rotation_euler',frame=f);s.data.energy=3.0+2.2*math.sin(math.pi*ph);s.data.keyframe_insert('energy',frame=f)
    dayair();c=cam(30,8);go(c,n,(0,(px(1)+4.4,-4.6,ZC+2.3),(px(1)+.35,.1,ZC+.80)),(1,(px(1)+3.9,-4.1,ZC+2.1),(px(1)+.35,.1,ZC+.85)))
def s44(n):
    P.day(54,205);sea=P.Sea(n,'swell',at=(80,-14),amp=.6);b=P.Bridge(near=(0,1,2,3,4));b.drop(range(5,NR()))
    for k,i in enumerate((1,2,3,4)):
        o=b.span[i];f0=[1,8,17,27][k];x=sx(i);show(o,f0);key(o,'location',[(f0,(x,-9.5,ZR-3.4)),(f0+8,(x,-1.2,ZR+.9)),(f0+11,(x,0,ZR)),(f0+13,(x,0,ZR+.10)),(f0+15,(x,0,ZR))]);key(o,'rotation_euler',[(f0,(.42,0,0)),(f0+9,(.1,0,0)),(f0+11,(0,0,0))]);P.dust((px(i),-1.6,ZC+.1),f0+10,f0+13,8,.5,i,'#efe6d0',a=.3);P.dust((px(i+1),-1.6,ZC+.1),f0+10,f0+13,8,.5,i+9,'#efe6d0',a=.3)
    for i in range(1,6):man('worker',(px(i)+.0,1.75,ZC),12-i*4,20+i*3,P.wave,(1,n),kw=dict(S='R' if i%2 else 'L',ph=i),lod=1)
    boats(n,sea,[('sail',(110,16),(113,15),0)]);dayair();c=cam(25);go(c,n,(0,(53,-20,12.6),(73,0,6.4)),(1,(63,-20,12.2),(86,0,6.2)))
def s45(n):
    """four and a half of the six months are not needed: the wind takes the leaves"""
    P.day(50,215);sea=P.Sea(n,'swell',at=(66,-12),amp=.6);b=P.Bridge(near=(0,1,2,3));b.drop(range(5,NR()));x,z=board(n,[(5,3),(4,8),(3,13),(2,18)]);q=man('villager_man',(x+.40,-4.75,z),-78,18,shawl=None);P.wave(q,1,n,'R');q=man('worker',(x+.1,-2.1,z),-70,23);H.look_up(q,1,n,12,False);dayair()
    c=cam(27);go(c,n,(0,(x-6.2,-4.4,z+2.6),(x+3.2,-2.9,z+1.25)),(1,(x-5.7,-4.3,z+2.5),(x+3.4,-2.9,z+1.35)))
def s46(n):
    P.day(52,215);sea=P.Sea(n,'swell',at=(66,-12),amp=.6);b=P.Bridge(near=(0,1,2,3));z=ZR-.13;P.platform(px(1)-7.5,px(1)+1.1,-5.6,-2.6,z,rail_=False);t=P.steam1914(1,5,cream='#f1e3b6',body='#7c1f28');x0,x1=57,75;t.run([(1,x0),(n,x1)]);P.smoke(lambda f:(x0+(x1-x0)*(f-1)/n-1.75,0,ZR+3.6),n,2,.32,5,2.8,(-2,.8),colr='#f0f2ee',seed=2,a=.30);x=px(1)-4
    for i,(dx,y,rz) in enumerate(((.7,-4.6,14),(2.5,-4.4,-8),(4.3,-4.0,-26))):man(('worker','villager_man')[i%2],(x+dx,y,z),rz,60+i,P.wave,(1,n),kw=dict(S='R' if i%2 else 'L',ph=i*1.3))
    dayair();c=cam(27);go(c,n,(0,(x+4.8,-12.0,ZR+1.9),(x+2.1,-1,ZR+1.2)),(1,(x+4.4,-11.0,ZR+1.8),(x+2.1,-1,ZR+1.25)))
def battered(b):
    """the opening span after the storm: the near lower beam is bent, rods hang loose, a piece of the plank walk swings"""
    for part in('truss','deck'):
        me=b.leaf[0].o[part].data;q=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',q);q=q.reshape(-1,3);k=np.exp(-((q[:,0]-19.)/2.1)**2)*(q[:,1]<-1.3);lo=np.clip(1-(q[:,2]+R_)/5.5,0,1);q[:,1]-=1.35*k*lo;q[:,2]-=1.05*k*lo;q[:,0]+=.25*np.sin(q[:,0]*2.)*k*lo;me.vertices.foreach_set('co',q.ravel());me.update()
    w=empty('walkh',(-17.2,-3.35,ZR-.55));S=Soup()
    for i in range(9):S.box(.0,0,-.32*i-.2,1.0,.07,.26,m=0)
    for q in(-.45,.45):S.tube((q,0,.2),(q,0,-2.95),.028,m=1)
    S.obj('hang',[P.plank(),P.rust()],parent=w);L=[(w,1.)]
    for i,x in enumerate((-15.4,-12.9,-11.6)):
        k=math.exp(-((x+33-19.)/2.1)**2);e=empty('rod',(x,-2.75-1.35*k,ZT+.12-1.05*k));S=Soup();p=[(.10*math.sin(j*1.3+i),0,-.42*j) for j in range(5+i%2)];[S.tube(a,c,.045,n=8) for a,c in zip(p,p[1:])];S.obj('rodm',P.rust(),parent=e);L.append((e,.7+.3*i))
    return L
def swinging(L,n,a=.35):
    for i,(o,k) in enumerate(L):
        for f in range(1,n+4,3):o.rotation_euler=(a*k*math.sin(f*.16+i),.3*a*k*math.sin(f*.12+i*2),0);o.keyframe_insert('rotation_euler',frame=f)
def s47(n):
    P.day(46,205);sea=P.Sea(n,'swell',at=(-10,-26),amp=.8);b=P.Bridge(near=(0,-1));swinging(battered(b),n);P.collar([(s*x,0,a+.45,5.1) for s in(-1,1) for x,a in((34.6,2.3),(46.2,1.7))],n)
    boats(n,sea,[('row',(-20,-26),(-15,-21),0),('row',(16,-30),(13,-24),1)]);P.gulls(n,(-8,-14,18),5,10);dayair();c=cam(25);go(c,n,(0,(-27,-64,9),(-23,0,11.0)),(1,(-28,-47,7.5),(-25,0,10.4)))
def s48(n):
    P.day(48,212);sea=P.Sea(n,'swell',at=(-16,-12),amp=.8);b=P.Bridge(near=(0,-1));swinging(battered(b),n,.45);z=ZR-.085;q=P.engineer();on(q,(-10.2,-1.75,z),4);H.point(q,1,n,(-13.6,-4.0,ZR-.6));p=man('worker',(-15.6,-1.9,z),20,23);P.lookdown(p,1,n);dayair()
    c=cam(28);go(c,n,(0,(-11.6,-12.2,ZR+1.8),(-13.0,-1.5,ZR+.35)),(1,(-12.2,-10.6,ZR+1.6),(-13.0,-1.5,ZR+.35)))
def standing(n,flash,bore,at_=(0,-14),amp=.6):
    P.storm(n,flash=flash,moon=2.1);sea=P.Sea(n,'storm',at=at_,amp=amp,bore=bore);b=P.Bridge(near=(0,-1));return sea,b
def s49(n):
    sea,b=standing(n,(6,22),((0,1),14,-14,4.6,5.),at_=(-38,-14));b.drop([i for i in list(range(1,40))+list(range(-40,-1))])
    for i,(x,f) in enumerate(((-34.6,10),(-46.2,12),(-59.7,12),(-73,13),(-22,14),(-10,13),(-34.6,26),(-59.7,27))):P.splash((x,-4.6 if -50<x<-30 else -3,3),f,9 if x<-30 else 5.5,3.2,28,i,(0,.8),28,'#d6ebe8')
    stormair(480);c=cam(24);P.rain(c,n);go(c,n,(0,(-58,-47,12.5),(-41,0,9.5)),(1,(-55,-42,11.5),(-40,0,10)))
def shrug(p,i,m):
    """open hands, a slow shake of the head: nobody knows"""
    k=S01((i-6)/10)*(1-.35*S01((i-46)/12));y=math.sin(i*.30)*9*k
    for S,x in H.SD:p.clav(S,10*k);P.reach(p,S,V((x*.28,-.06,.92)).lerp(V((x*(.46+.02*math.sin(i*.2)),-.24,1.16)),k),(x*.9,-.2,.3),(x*.3,-1,.15),V((x*.7,.6,-.6)),.12,False)
    p.set('neck',Rz(y*.5));p.set('head',Rz(y),Ry(5*k));p.face(0,0,0,jaw=3*k,brow=8*k)
def s50(n):
    """dusk; a lantern beam goes over heel, weight and pier, and finds no answer"""
    P.dawn(12,250,.9,.26,.50);sea=P.Sea(n,'calm',at=(-40,-16),amp=1.3,cols=('#0b4a5c','#12707c','#2d9a98','#7fc8b4'));b=P.Bridge(near=(-1,-2));R=P.vallam(1);P.ride(R,sea,[(1,-45.6,-13.4),(n,-44.2,-13.0)],1,n,yaw=.9,k=.8);q=P.engineer();on(q,(.05,-.6,R['deck']),-10,R);f=P.fisher(46);on(f,(0,1.9,R['deck']),-78,R);P.act(f,1,n,shrug)
    d=bpy.data.lights.new('torch','SPOT');d.energy=26000;d.spot_size=math.radians(24);d.spot_blend=.55;d.color=(1,.72,.38);d.shadow_soft_size=.15;o=B.link(bpy.data.objects.new('torch',d));o.location=(-44.2,-13.2,2.7);o.rotation_mode='QUATERNION';K=[(1,(-34,-2.7,8.2)),(fr(n,.22),(-33.4,-2.7,8.4)),(fr(n,.36),(-38.2,-3.4,17.6)),(fr(n,.55),(-38.4,-3.4,17.8)),(fr(n,.70),(-34.8,-4,3.6)),(fr(n,.84),(-34.8,-4,3.4)),(n,(-29,-2.7,12))]
    tg=lambda f:next((V(a[1]).lerp(V(c_[1]),S01((f-a[0])/(c_[0]-a[0]))) for a,c_ in zip(K,K[1:]) if a[0]<=f<=c_[0]),V(K[-1][1]))
    for g in range(1,n+3):o.rotation_quaternion=(tg(g)-o.location).to_track_quat('-Z','Y');o.keyframe_insert('rotation_quaternion',frame=g)
    def fn(p,i,m):
        g=i+1;t=(tg(min(n,g))-V((-44.2,-13.2,2.5)));Mz=B.Matrix.Rotation(-(.9-math.radians(10)),3,'Z');v=(Mz@t).normalized();P.reach(p,'R',V((-.16,-.20,1.30))+v*.30,(0,0,1),(.1,-1,0),V((-.7,.5,-.5)),.9);P.reach(p,'L',V((.24,-.24,1.0)),(0,0,1),(-.2,-1,0),V((.8,.5,-.4)),.3);p.look(V((0,0,1.55))+v*6,.9);p.face(0,0,0,brow=6,jaw=1.5)
    P.act(q,1,n,fn);l=P.lantern(True);l.scale=(1.25,)*3;l.parent=q.arm;l.parent_type='BONE';l.parent_bone='handR';l.location=(0,.40,0);l.rotation_euler=(math.pi/2,0,0);dayair();P.collar([(-34.6,0,2.75,5.1),(-46.2,0,2.15,5.1)],n)
    c=cam(25);go(c,n,(0,(-51.0,-27.5,3.8),(-41.0,-3,5.0)),(1,(-50.0,-26.0,3.5),(-40.6,-3,5.4)))
def oldmat():
    m=P.rusting('oldpaint',scale=.8);P.rustkeys(m,[(1,.36)]);return [m,P.wood(),P.rail(),P.plank()]
def rustleaf(v=.40):
    m=P.rusting('oldleaf',('#75868a','#97a7a8','#bcc6c2'),.42);P.rustkeys(m,[(1,v)]);return [m,P.bright(),m,P.wood(),P.rail(),m]
def oldbridge(open_=0,near=(),rng=None,v=.40):
    """the bridge as it looked at the end: grey paint eaten by rust"""
    b=P.Bridge(lift=False,near=near,mat=oldmat(),rng=rng);M=rustleaf(v);b.leaf=[P.Leaf(-1,mats=M),P.Leaf(1,mats=M)];b.base=P.liftpiers();[l.pose(1,open_) for l in b.leaf];return b
def s51(n):
    P.day(50,205);sea=P.Sea(n,'swell',at=(60,-16),amp=.8);b=oldbridge(near=(0,1,2,3));t=P.diesel2022(1,5);x0,x1=60,85;t.run([(1,x0),(n,x1)])
    for j,(i,f) in enumerate(((1,6),(2,22),(1,40),(3,48))):P.splash((px(i),-2.9,.4),f,3.2,1.8,24,j+1,(.1,.35),24)
    for i,(dx,rz) in enumerate(((-.1,150),(.0,150))):pass
    boats(n,sea,[('row',(72,-22),(76,-19),3)]);P.gulls(n,(74,6,15),6,10);dayair();c=cam(27);go(c,n,(0,(88,-19,9.6),(65,0,7.6)),(1,(101,-15,10.2),(81,0,8.0)))
def s52(n):
    P.day(52,205);sea=P.Sea(n,'swell',at=(0,-40),amp=.7);b=oldbridge(near=(0,-1));P.newbridge(n,34,((1,0),(fr(n,.10),0),(n+4,16)));boats(n,sea,[('row',(-24,-40),(-20,-34),0)]);P.gulls(n,(-6,-16,24),5,11);dayair();c=cam(24);go(c,n,(0,(-52,-74,16),(-3,14,17)),(1,(-44,-66,20),(-2,16,20)))
def s53(n):
    """the old bridge is taken apart piece by piece: a cutter's flame, a crane barge, a span lifted away"""
    P.day(50,212);sea=P.Sea(n,'swell',at=(66,-16),amp=.6);b=oldbridge(near=(0,1,2,3));b.drop(range(2,16));P.newbridge(n,34);x=sx(1);S=Soup();S.box(0,0,-.8,20,10,2.1,m=0);S.box(0,0,1.3,20.3,10.3,.15,m=1);o=S.obj('cbg',[P_('cbblue','#e8a11c',.5),P_('cbd','#4a5358',.7)]);o.location=(x+13,-13.5,0);R,J,h=P.crane(23,14.76);R.location=(x+8.6,-13,1.45);R.scale=(1,1,1);top=V((x,-1.0,1.45+22.4));dd=top-R.location;J.rotation_euler=(0,0,math.atan2(dd.y,dd.x))
    s=b.span[1];f0=fr(n,.34);P.hoist(lambda f:V((x,-1.0,1.45+22.5)),s,[(f,V((x+.12*math.sin(f*.12)*(f>f0),-2.6*S01((f-f0-8)/34),ZR+4.6*S01((f-f0)/(n-f0+6)))),.10*S01((f-f0-8)/30)) for f in range(1,n+3,2)],2.8,4.6,.05);z=ZR-.10
    q=on(P.cutter(11),(px(1)-1.7,-1.9,z),-38);tip=V((px(1)-.65,-1.25,ZR-.45));P.work(q,1,n,lambda f:V((px(1)-1.12,-2.20+.02*math.sin(f*.4),ZR+.42)),lambda f:V((px(1)-.92,-1.86+.02*math.sin(f*.4),ZR+.12)),thumb='up',look=tuple(tip));S=Soup();S.tube((px(1)-1.18,-2.28,ZR+.50),(px(1)-.72,-1.40,ZR-.32),.022);S.tube((px(1)-.72,-1.40,ZR-.32),(px(1)-.66,-1.27,ZR-.42),.014);S.obj('torchp',P_('brass','#d8a83e',.28,metal=.8));P.sparks(tuple(tip),range(1,n,2),9,3,.016,3.0,(.1,-.5,.1),1.,18);P.lamp(tuple(tip+V((0,-.15,.1))),60,(1,.7,.35),.05)
    q2=on(P.cutter(14),(px(1)-3.3,-1.9,z),-24);H.point(q2,1,n,(x,-1,ZR+5));boats(n,sea,[('row',(52,-24),(55,-21),1)]);dayair();c=cam(25);go(c,n,(0,(px(1)-1.2,-8.2,ZR+1.9),(px(1)-1.7,0,ZR+.7)),(.38,(px(1)-1.4,-9.4,ZR+2.0),(px(1)-1.3,0,ZR+1.0)),(1,(px(1)-5.0,-23.0,ZR+3.2),(x-1.7,0,ZR+2.2)))
def s54(n):
    f1=fr(n,.42);sea,b=standing(n,(f1,f1+16),((0,1),14,-15,5.0,5.),at_=(-36,-14),amp=.65)
    for i,(x,f) in enumerate(((-34.6,20),(-46,23),(-22,26),(-10,25),(-59,24),(-34.6,44))):P.splash((x,-4.8,3),f,11,3.6,34,i,(0,.7),30,'#d6ebe8')
    stormair(460);c=cam(24);P.rain(c,n);go(c,n,(0,(-52,-36,7.5),(-34,0,11)),(1,(-49,-31,8.5),(-33,0,12)))
def s55(n):
    """rust eats the paint of the heel; flakes fall; then the whole old bridge, being taken down, beside the new one"""
    P.dawn(24,232,4.4,.6,1.15);sea=P.Sea(n,'calm',at=(-36,-20),amp=1.4);b=oldbridge(16,near=(-1,-2));m=B._M['oldleaf'];P.rustkeys(m,[(1,.22),(5,.26),(fr(n,.44),.47),(n,.52)]);b.drop(list(range(1,9))+list(range(-14,-1)));P.newbridge(n,34,((1,9),));L=b.leaf[0];r=random.Random(6);S=Soup();S.part(([(-.10,-.05,0),(.03,-.09,.02),(.11,-.01,0),(.05,.08,.03),(-.07,.06,.01)],[(0,1,2,3,4),(4,3,2,1,0)]));fl=B._hide(S.obj('flake',P_('flk','#a4481f',.95)))
    for i in range(46):
        a=math.radians(r.uniform(-6,46));q=B.Vector((r.uniform(-7.2,-1.2),0,0));o=B.link(bpy.data.objects.new('fl',fl.data));p=L.pt(16,-R_*.97*math.sin(math.radians(r.uniform(0,95))),-3.05,-R_*.97*math.cos(math.radians(r.uniform(0,70))));f=r.randint(4,fr(n,.60));sc=r.uniform(.5,1.7);o.scale=(0,0,0);o.keyframe_insert('scale',frame=f-1);o.scale=(sc,)*3;o.keyframe_insert('scale',frame=f);w=r.uniform(0,6)
        for k in range(0,34,3):t=k/24;o.location=p+V((.25*math.sin(t*4+w)+.3*t,-.12-.15*t+.1*math.sin(t*5),-1.9*t-1.1*t*t));o.rotation_euler=(t*6+w,t*4,t*3);o.keyframe_insert('location',frame=f+k);o.keyframe_insert('rotation_euler',frame=f+k)
    boats(n,sea,[('row',(-58,-30),(-54,-27),0)]);P.collar([(s*x,0,a+.45,5.1) for s in(-1,1) for x,a in((34.6,2.3),(46.2,1.7))],n);P.gulls(n,(-30,-10,22),5,12);dayair();h=L.pt(16,-3.6,-2.9,-5.6)
    c=cam(26);go(c,n,(0,(h.x-1.0,-8.0,h.z+.3),(h.x+.3,-2.7,h.z+.3)),(.42,(h.x-1.6,-10.4,h.z+.4),(h.x+.8,-2.7,h.z+1.0)),(.84,(-70,-56,14),(-23,6,12.6)),(1,(-71,-58,14.6),(-23,6,12.8)))
def setup(mode):
    """render settings; the shadow maps are a little smaller than Blender's default, or the clear-water shots overflow its shadow memory"""
    B.setup(16 if mode=='still' else 12,blur=mode!='still');e=bpy.context.scene.eevee
    for a,v in(('shadow_resolution_scale',.6),('shadow_pool_size','1024')):
        try:setattr(e,a,v)
        except Exception as q:print('eevee',q)
if __name__=='__main__':
    a=B.args();mode=a[0]
    for s in a[1:]:
        t=time.time();B.reset(3);n=N(s)
        try:
            globals()[s](n);setup(mode)
            if mode=='still':
                for i,k in enumerate((.15,.9)):B.still(f'p-{s}-{i}',max(1,int(n*k)),40)
            else:B.film('kf-pamban/'+s,1,n)
            print('SHOT',s,n,'frames',round(time.time()-t,1),'s')
        except Exception as e:
            import traceback;traceback.print_exc();print('FAILED',s,e)
