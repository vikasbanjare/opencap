"""How the Brihadeeswara temple was built. Blender -b --factory-startup -P thanjavur_film.py -- still|film <shot> [<shot> ...]
Shot times are raw narration seconds; the film runs at TEMPO. x35 to x37 are dropped by cutdown.py and never built."""
import sys,os,math,random,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,thanjavur as J
from lib import V
from thanjavur import H,I,Q,K,body,reach,lean,S01,ZT,ZP,TH,half
TEMPO=1.15;FPS=24;DIR='kf-thanjavur'
T=[('s01',0),('s02',2.08),('s03',5.20),('s04',8.44),('s05n',10.20),('s07',14.32),('s08',17.36),('s09',19.40),('s10',21.48),('s11',23.92),('s12',26.80),('s13',29.04),('s14',31.44),('s15',33.36),('s16',35.68),('s17',38.52),('s18',40.56),('s19',42.64),('s20',44.32),('s21',47.44),('s22',49.84),('s24',52.44),('s25',54.52),('s26',57.04),('s27',59.36),('s28',62.24),('s29',65.92),('s31',68.80),('s32',71.92),('s33',73.44),('s34',75.76),('x35',78.08),('x36',81.40),('x37',84.70),('s38',88.00),('s40',91.92),('s41',94.20),('s42',96.88),('s43',98.52),('s44',101.04),('s45',104.56),('s46',106.28),('end',110.6)]
F={a:(round(t/TEMPO*FPS),round(T[i+1][1]/TEMPO*FPS)) for i,(a,t) in enumerate(T[:-1])}
N=lambda s:F[s][1]-F[s][0]
RAW=dict(T)
def at(s,raw):return max(1,min(N(s),int((raw-RAW[s])/TEMPO*FPS)+1))          # frame inside shot s of a raw narration time
def cam(lens,fstop=None):c=B.cam(lens,fstop);c.data.clip_end=26000;c.data.clip_start=.05;return c
def world(n,site=None,light={},groves={},river=None,huts=None):
    r={'sun':J.day(n=n,**light)};r['land']=J.land(site)
    if groves is not None:J.groves(n,**groves)
    if river:J.river(n=n,**river)
    if huts:J.huts(huts)
    return r
def folk(kind,loc,rz=0,anim=None,f=(1,100),fn=None,kw={},seed=None,**look):
    """rz 0 looks at the camera (-y), + turns to the picture's right"""
    p=body(kind,seed,**look);p.root.location=loc;p.root.rotation_euler=(0,0,math.radians(rz));bpy.context.view_layer.update()
    if anim:getattr(H,anim)(p,f[0],f[1],**kw)
    if fn:I.act(p,f[0],f[1],fn)
    return p
def key(o,path,ks,lin=False):
    for f,v in ks:setattr(o,path,v);o.keyframe_insert(path,frame=int(round(f)))
    if lin:I.linear(o)
def vis(o,ks):
    for x in (o if isinstance(o,(list,tuple)) else [o]):
        for f,v in ks:x.hide_render=not v;x.keyframe_insert('hide_render',frame=int(f))
def drop(o,f,h_=2.2,k=5):
    """the object is absent, then comes down into its place at frame f"""
    z=o.location.z;vis(o,[(0,False),(max(1,f-k),True)] if f-k>1 else [(0,True)])
    for g,q in((f-k,h_),(f,-.02),(f+2,0)):o.location.z=z+q;o.keyframe_insert('location',frame=int(g))
def crowdon(k,pts,anim=('stand','talk','look_up'),n=100,kinds=('m0','m1','m2','m4'),seed=1,face=None):return H.crowd(k,list(kinds),pts,list(anim),seed,1,n,face)
def rnd(k,x0,x1,y0,y1,seed=1,clear=()):
    r=random.Random(seed);o=[]
    while len(o)<k:
        x,y=r.uniform(x0,x1),r.uniform(y0,y1)
        if all(math.hypot(x-a,y-b)>c for a,b,c in clear) and all(math.hypot(x-p[0],y-p[1])>1. for p in o):o.append((x,y,0))
    return o
ROAD=(0,90,2.7,260)
def road(n,groves=None,near=((-24.6,-3.,-6,24),(3.3,24.3,-6,24)),**k):
    """a cart road through the paddies, seen along its length"""
    w=world(n,site=ROAD,groves=groves or dict(k=95,r0=55,r1=1700,wide=.6),**k);J.paddy(near,seed=3);J.litter(0,6,11,150,clear=((0,-3,1.2),));return w
def turn(O,deg):
    """shows the temple (and its courtyard wall) over the corner, so that not every view is the same front"""
    for o in list(O.values())+[q for q in bpy.data.objects if q.name.startswith(('encl','cols','pave'))]:o.rotation_euler.z=math.radians(deg)
def s01(n):
    road(n);J.train(n,(.15,6.4,0),7,.70,size=(1.7,2.2,1.35),men=6,rowgap=1.15,seed=0);B.scatter(B.tufts(5),[(random.Random(i).uniform(-2.6,2.6),random.Random(i+99).uniform(-1.6,3.),0) for i in range(60)],'gr2',.5,.9,4);c=cam(26);B.move(c,[(0,(-.60,-3.1,1.25),(.56,2.2,1.18)),(1,(-.55,-4.0,1.35),(.72,1.2,1.13))],1,n)
def rise(O,f0,f1,names,h_=2.2,k=4):
    m=len(names)
    for i,q in enumerate(names):drop(O[q],int(f0+(f1-f0)*i/max(1,m-1)),h_,k)
def s02(n):
    world(n,site=(0,40,70,140),light=dict(az=222,elev=44),groves=dict(k=110,r0=120,r1=1800,clear=((0,0,40),)));O=J.tower(dome_n=48);O['nic'].hide_render=False;rise(O,1,at('s02',4.35),['w0','w1']+J.TIERS+['slab','neck'],3.,4)
    for q in('nandi','dome','kalash'):drop(O[q],at('s02',4.45),4,4)
    vis(O['nic'],[(0,False),(6,True)]);J.litter(0,-88,16,140,clear=((-.3,-93,1.4),(1.1,-92.6,1.2)));J.stack(6.5,-80,3,2,2,seed=2,rz=20);J.stack(-7.5,-78,3,2,3,seed=4,rz=-15)
    folk('master',(-1.02,-93.1,0),160,'point',(1,n),kw=dict(target=(0,0,46),hand='R')) if 0 else None
    p=folk('m2',(-1.0,-93.2,0),58);H.point(p,1,n,(3.6,-86,7.5),'L');folk('boy',(1.05,-93.0,0),-30,'look_up',(1,n),kw=dict(pitch=30,shade=False))
    H.crowd(10,['m0','m1','m4'],[[(-20+i*3,-50+i*4,0),(22,-40+i*3,0)] for i in range(6)],'carry',5,1,n)
    c=cam(24);B.move(c,[(0,(.1,-97.6,1.0),(0,-60,9.2)),(1,(.25,-98.2,1.05),(0,-60,10.4))],1,n)
def clay():return B.ground('clay',('#3a2a1c','#5c4128','#7d5a38'),2.2,1.,.05,rough=.55,fine=6)
def clods(x,y,R,k=70,seed=1,s=(.08,.22),z=.0):
    r=random.Random(seed);st=[B._hide(o) for o in B.stones(4,seed,clay(),.5)];P=[]
    for i in range(k):a=r.uniform(0,6.283);q=R*(1+r.gauss(0,.16));P.append((x+math.cos(a)*q,y+math.sin(a)*q*.8,z+r.uniform(-.02,.08)))
    B.scatter(st,P,'clods',s[0]*2,s[1]*2,seed)
def s03(n):
    world(n,site=(0,2,5.2,5.5),light=dict(az=218,elev=50),groves=dict(k=95,r0=45,r1=1600));J.paddy([(-24.4,-6.4,-2,22),(6.4,24.4,-2,22),(-6,6,8.5,23.5)],seed=4)
    x,y=-.55,.95;v,f=B.lathe(0,0,[(.52,.03),(.40,.012),(.001,.008)],30);o=B.mesh('pit',v,f,clay(),True);o.location=(x+.1,y-.80,0);J.litter(0,-.5,4.5,90,clear=((-.45,.15,.95),(-.45,.4,.95),(.98,.35,.3),(.2,-3.3,.9)));clods(x+.1,y-.80,.66,90,2);clods(x-1.2,y-.5,.30,34,5,z=.10)
    p=folk('m1',(x,y,0),8);hits=H.dig(p,1,n,work=(0,-.78,.03),every=34)
    for h_ in hits:Q.sparks((x+.1,y-.80,.08),[h_],14,h_,.030,2.2,(0,-.2,1.),.8,14,clay())
    q=folk('m2',(.98,.35,0),-22);l=B.stones(1,3,clay(),.12)[0];l.hide_render=False;l.hide_viewport=False;a=math.radians(-22);hl=V((0,-.40,1.13));l.location=(.98+hl.x*math.cos(a)-hl.y*math.sin(a),.35+hl.x*math.sin(a)+hl.y*math.cos(a),1.13);l.scale=(1.05,.9,.8)
    def fn(p,i,n,T_):
        w=.012*math.sin(i*.2)
        for S,s_ in H.SD:reach(p,S,(s_*.085,-.395,1.055+w),(s_*.9,-.1,.35),(-s_*.45,-.8,.1),.35)
        sh=math.sin(i*.34)*S01((i-n*.35)/8);p.look(V((.12*sh+.0,-1.6,1.45)) if i>n*.3 else V((0,-.8,1.1)),.9);p.add('head',H.Rz(11*sh));p.face(0,0,0,4*abs(math.sin(i*.5)),4)
    I.act(q,1,n,fn);key(l,'location',[(1,tuple(l.location)),(n,tuple(l.location))])
    c=cam(28);B.move(c,[(0,(.15,-3.6,1.30),(.08,.6,.90)),(1,(.30,-3.2,1.35),(.13,.5,.94))],1,n)
def s04(n):
    world(n,site=(0,300,3.4,320),light=dict(az=225,elev=44),groves=dict(k=110,r0=60,r1=2200,wide=.6));J.paddy([(-22,-4,-3,18),(4,22,-3,18)],seed=6);J.block(1.6,1.4,1.25,(.92,1.9,0),16,5)
    m=B.ground('rut',('#5c4328','#76583a','#8d6c48'),.8,.6,.05)
    for s in(-1,1):I.ribbon('rut',[(s*.55+.3+.25*math.sin(y*.05),y,.022) for y in np.r_[np.arange(2,40,1.),np.arange(40,600,8.)]],.28,m,.0,3)
    J.litter(0,4,9,110,clear=((0,-3,1.),(-.75,-.3,.7)))
    def fn(p,i,n,T_):
        reach(p,'R',(-.10,-.02,1.70+.012*math.sin(i*.7)),(-.2,-.6,.6),(.75,.3,.3),.25,V((-1,.1,.2)));p.hang('L',12,8,24);p.look(V((.9,-.7,1.0)).lerp(V((.2,-1.8,1.7)),S01((i-n*.45)/9)),.9);p.face(0,0,0,6*S01((i-n*.45)/9),7)
    folk('boy',(-.80,-.35,0),12,fn=fn,f=(1,n));c=cam(27);B.move(c,[(0,(-.1,-3.4,1.15),(.10,2,.90)),(1,(-.05,-3.7,1.85),(.10,2,.90))],1,n)
def s05(n):
    world(n,site=(0,30,55,75),light=dict(az=220,elev=48),groves=dict(k=140,r0=90,r1=2200));O=J.tower(hall=True);f=at('s05',11.5);e=Q.empty('lift')
    for q in('neck','nandi','dome','kalash'):O[q].parent=e
    key(e,'location',[(1,(0,0,.0)),(5,(0,0,0)),(f,(0,0,3.7)),(n,(0,0,3.7))])
    z=ZT+.5;a=folk('m0',(-1.05,-3.50,z),12);H.look_up(a,1,n,30,False);b=folk('m1',(1.15,-3.52,z),-16);H.point(b,1,n,(3.4,-9,z-2.6),'L');folk('m4',(2.7,-3.45,z),-30,'look_up',(1,n),kw=dict(pitch=30))
    J.scaffold(-6,-4.6,-5.2,-3.2,ZT-10,ZT-.2,1.4,2);ed=J.dashes([(-3.95,-3.95,ZT+.25),(3.95,-3.95,ZT+.25)],.045,.55,.3,J.chalk('slabline','#ffd45a',1.6));vis(ed,[(0,False),(f,True)])
    c=cam(27);k=at('s05',12.35)/n;B.move(c,[(0,(-3.2,-13.2,ZT+3.),(.1,-1,ZT+2.4)),(k,(-2.4,-13.8,ZT+3.3),(.1,-1,ZT+2.7)),(1,(-19,-64,41),(0,0,37))],1,n)
def courtyard(n,front=-110,**k):
    r=world(n,site=(0,30,75,135),**{'light':dict(az=222,elev=46),'groves':dict(k=120,r0=170,r1=2200),**k});J.paving(-55,55,front,150);J.enclosure(front-8);return r
def s07(n):
    courtyard(n);O=J.tower(hall=True);turn(O,25);crowdon(22,rnd(22,-24,24,-66,-20,4),n=n,face=(0,0,10),kinds=('m0','m1','wom','wom2'));y=-90.6
    for k,x,d,s in(('wom',-1.55,0,1.),('ryot',-.65,.55,1.),('boy',.1,-.05,1.),('wom2',.85,.7,1.)):p=folk(k,(x,y+d,0));v=n/24*1.0;H.walk(p,1,n,[(x-.0,y+d,0),(x+v*.42,y+d-v*.9,0)])
    c=cam(24);B.move(c,[(0,(.2,-96.6,1.25),(0,-60,10.2)),(1,(.35,-97.6,1.3),(0,-60,10.6))],1,n)
def s08(n):
    world(n,site=(0,40,70,140),light=dict(az=218,elev=46),groves=dict(k=110,r0=120,r1=1800,clear=((0,0,40),)));O=J.tower(['base','w0','w1']+J.TIERS[:7]);J.scaffold(-9,9,-13.2,-11.6,ZP+7*TH-6,ZP+7*TH+1.5,2.4,3);J.scaffold(-14.4,-13,-9,9,8,ZP,2.4,4);crowdon(8,[(x,-8.8,ZP+7*TH+.05) for x in(-6,-4,-1,1,3,5,6.5,7.4)],n=n,face=(0,-90,0));J.litter(0,-66,14,110,clear=((-.6,-70,1.2),(1,-69.6,1.)))
    J.stack(5.5,-60,3,2,2,seed=2,rz=20);J.stack(-6.2,-58,3,2,3,seed=4,rz=-12)
    p=folk('king',(-.55,-70.4,0),20);H.point(p,1,n,(3.4,-52,14.),'L')
    def fn(p,i,n,T_):p.look(V((-1.,-.9,1.62)),.85);p.add('chest',H.Rx(5+2*math.sin(i*.3)));reach(p,'R',(-.04,-.27,1.18),(-.4,.1,.9),(.5,-.2,.85),.1);reach(p,'L',(.04,-.27,1.18),(.4,.1,.9),(-.5,-.2,.85),.1);p.face(0,0,0,3,5)
    folk('master',(.95,-69.9,0),-30,fn=fn,f=(1,n));c=cam(28);B.move(c,[(0,(.1,-74.6,1.25),(.1,-66,2.35)),(1,(.0,-74.1,1.3),(.1,-66,2.45))],1,n)
def s09(n):
    courtyard(n,light=dict(az=236,elev=40,strength=5.4));m=J.granite('temple9',J.GR,.35,1.);O=J.tower(hall=True);turn(O,-32);y=-45.
    folk('vw',(-.72,y,0),26,'look_up',(1,n),kw=dict(pitch=26,shade=True));folk('vm',(.78,y+.25,0),-24,'look_up',(1,n),kw=dict(pitch=30,shade=False));crowdon(12,rnd(12,-14,14,-30,-18,3),n=n,kinds=('vm','vw','wom','ryot'),face=(0,0,20),anim=('stand','look_up','talk'))
    c=cam(24);B.move(c,[(0,(.05,y-4.4,1.05),(0,-20,8.6)),(1,(-.15,y-4.1,1.0),(0,-20,9.2))],1,n)
def s10(n):
    courtyard(n);O=J.tower(hall=True);folk('ryot',(-.9,-20.6,0),18,'look_up',(1,n),kw=dict(pitch=30));folk('wom',(.55,-20.2,0),-20,'look_up',(1,n),kw=dict(pitch=30,shade=False));r=J.dashes([(-18.2,0,.1),(-18.2,0,61.6)],.16,1.5,.75,J.chalk('meas','#ffe07a',1.5));m=[J.dashes([(-19.4,0,z),(-17.,0,z)],.16,9,1,J.chalk('meas')) for z in(.1,61.6)];I.keyval(B._M['meas'],'front',[(1,0),(int(n*.15),2),(int(n*.86),64),(n,64)])
    c=cam(25);B.move(c,[(0,(-.3,-26.2,1.4),(-.2,-14,3.0)),(.22,(-.6,-27.,3.),(-.5,-12,8.)),(1,(-9,-96,27),(-2,0,30.))],1,n)
def s11(n):
    world(n,site=(8,20,75,125),light=dict(az=222,elev=46),groves=dict(k=120,r0=150,r1=2200));O=J.tower();b=J.building20();f=at('s11',25.4)
    for o in O.values():o.location.x-=15.5
    b.location=(16.5,-2,0);key(b,'scale',[(1,(1,1,.001)),(at('s11',24.2),(1,1,.001)),(f,(1,1,1.03)),(f+4,(1,1,1)),(n,(1,1,1))]);r=J.dashes([(-30,.5,60.4),(30,.5,60.4)],.16,1.6,.9,J.chalk('lev','#ffe07a',1.5));vis(r,[(0,False),(f+2,True)])
    crowdon(24,rnd(24,-26,26,-60,-22,3),n=n,face=(0,0,30),kinds=('vm','vw','wom','ryot'));p=folk('vm',(-1.25,-86.3,0),20,'look_up',(1,n),kw=dict(pitch=26,shade=False));folk('wom2',(-.15,-86.0,0),2,'look_up',(1,n),kw=dict(pitch=26))
    c=cam(24);B.move(c,[(0,(.3,-91.2,1.15),(.2,-55,9.4)),(1,(.6,-92.6,1.2),(.4,-55,10.4))],1,n)
def rockhill(x,y,R,hh,seed=1):
    n=120;g=np.linspace(-1,1,n);X,Y=np.meshgrid(g,g);d=np.hypot(X,Y);Z=hh*np.clip(1-d*d*1.05,0,1)**.75*(1+.28*I.fb(X*2.3+seed,Y*2.3,o=5,s=seed))-.4;o=I.fastmesh('hill',np.stack([X*R,Y*R*.8,Z],-1).reshape(-1,3),I.gridf(n,n),J.granite('hillg',('#4f5a38','#7d745f','#a39678'),.12,1.));o.location=(x,y,0);return o
def s12(n):
    world(n,site=(0,4,30,22),light=dict(az=214,elev=48),groves=dict(k=80,r0=70,r1=1500));rockhill(-26,64,34,17,2);rockhill(22,90,44,24,5);rockhill(60,70,30,12,8);J.litter(0,2,13,190,clear=((0,-3,1.3),))
    zt=.95;bk=J.block(7.6,3.2,zt,(0,1.75,0),0,3,rough=.05);fr=J.block(7.6,.95,zt-.01,(0,-.335,0),0,8,rough=.045);f=at('s12',28.24);key(fr,'location',[(1,(0,-.335,0)),(f,(0,-.335,0)),(f+4,(0,-.50,-.03)),(n,(0,-.56,-.04))]);key(fr,'rotation_euler',[(1,(0,0,0)),(f,(0,0,0)),(f+4,(math.radians(2.6),0,0)),(n,(math.radians(3.4),0,0))])
    B.mesh('crack',*B.box(0,-.1,.05,7.5,.494,zt-.17),B.plain('crackd','#17110c',1.));hy=.15;h_=K();dk=B.plain('hole','#1d1712',1.);ir=B.plain('wedge','#50545a',.4,.8)
    for i in range(17):
        x=-3.4+i*.425;h_.add(B.box(x,hy+.02,zt-.03,.17,.085,.036),dk)
        if i not in(7,10):h_.add(B.box(x,hy+.02,zt,.12,.045,.09,.9),ir)
    h_.build('holes');tk=[]
    for k,x,rz,sd in(('m0',-.95+.10,14,0),('m2',1.02+.0,-14,1)):
        hx=-3.4+(7 if x<0 else 10)*.425;a=math.radians(rz);w=.50;p=folk(k,(hx-w*math.sin(a)*1.,hy+w*math.cos(a),zt+.0),rz);hits=H.chisel(p,1-sd*5 if 0 else 1,n,work=(0,-w,.02),every=15+sd);tk+=hits;Q.sparks((hx,hy,zt+.05),hits,8,sd+3,.012,1.8,(0,-.4,1),.8,10,J.fresh())
    folk('m4',(.35,2.3,zt),-8,fn=lambda p,i,n,T_:(p.look(V((-1.4,-1.1,.8)),.8),reach(p,'R',(-.24,-.1,.99),(0,-1,0),(.3,0,-1),.3),reach(p,'L',(.24,-.1,.99),(0,-1,0),(-.3,0,-1),.3)),f=(1,n))
    Q.dust((0,-.1,.4),f,f+12,12,.35,3,'#cbb798',.16);c=cam(28);B.move(c,[(0,(.30,-2.65,2.05),(.18,.5,1.28)),(1,(.18,-2.75,2.25),(.18,.5,1.12))],1,n)
def s13(n):
    w=world(n,site=(0,60,3.0,200),light=dict(az=240,elev=46),groves=dict(k=95,r0=45,r1=1500,wide=.7));J.litter(0,4,11,140,clear=((-2.,-5,1.6),));J.paddy([(3.6,24.6,-6,27),(-24.8,-3.8,2,26)],seed=5);v=.72;D=v*n/24
    R,P=J.train(n,(.2,9.2,0),6,v,size=(1.7,2.6,1.4),men=2,seed=1,first=6.9,xm=1.5,pushers=2);a=math.radians(6);M=lambda x,y:V((.2+x*math.cos(a)-y*math.sin(a),9.2+x*math.sin(a)+y*math.cos(a),0));e=J.herd([(0,0,0)],n)[0];e.animation_data_clear();d=M(0,-1)-M(0,0);p0=M(0,-5.4);key(e,'location',[(1,p0),(n+1,p0+d*D)],True);e.rotation_euler=(0,0,a);J.walker(e,n,v)
    for s in(-1,1):J.rope((s*.62,-1.95,.62),(s*.86,-5.9,1.75),.035,.05,R)
    c=cam(26);B.move(c,[(0,(-2.2,-3.7,1.15),(.95,3.,1.62)),(1,(-2.3,-4.5,1.2),(1.05,2.,1.62))],1,n)
def s14(n):
    w=world(n,site=(0,40,60,8),light=dict(az=214,elev=44),groves=dict(k=90,r0=48,r1=900,wide=.65));J.river([(-300,18,0),(-100,8,0),(0,2,0),(100,4,0),(300,20,0)],52,n,1.4,9,scale=.8,foam=.22);J.huts([(-13,43,0),(9,45,0),(21,48,0)])
    R=J.raft(7.4,4.4);b=J.block(1.7,2.3,1.35,(0,.9,.50),4,6);b.parent=R;J.lash(1.7,2.3,.5,1.35,R).location.y=.9;D=.85*n/24;p0=V((.55,3.2,0));dr=V((-.45,-.89,0));yaw=-14
    for f in range(1,n+2,3):t=(f-1)/n;q=p0+dr*D*t;R.location=(q.x,q.y,.02+.03*math.sin(f*.12));R.rotation_euler=(.012*math.sin(f*.11),.016*math.sin(f*.09+1),math.radians(yaw));R.keyframe_insert('location',frame=f);R.keyframe_insert('rotation_euler',frame=f)
    for i,(k,x,y,rz) in enumerate((('m0',-1.22,-2.2,8),('m1',1.28,-1.7,-14))):
        s=-1 if x<0 else 1;P=body(k);P.root.parent=R;P.root.location=(x,y,.42);P.root.rotation_euler=(0,0,math.radians(rz));bpy.context.view_layer.update();to=Q.near_(P,(x,y,.42),rz);A=lambda f,s=s,x=x,y=y:V((x+s*.62,y-.62+.5*((f*.022+.3*s)%1.),-1.0));Bp=lambda f,s=s,x=x,y=y:V((x+s*.30,y-.30+.12*math.sin(f*.14+s),3.0))
        g=lambda f,t,A=A,Bp=Bp:A(f).lerp(Bp(f),t);Q.work(P,1,n,lambda f,to=to,g=g:to(g(f,.655)),lambda f,to=to,g=g:to(g(f,.54)),'up',look=to((x*.4,y-5,1.3)),strain=.7,local=True);l=Q.line(.032,J.wood());l.parent=R;Q.stretch(l,[(f,A(f),Bp(f)) for f in range(1,n+2,2)])
    c=cam(27);B.move(c,[(0,(-.3,-4.9,1.75),(.38,1.2,1.12)),(1,(-.6,-5.9,1.95),(.10,1.2,1.12))],1,n)
def platform_():
    return TPm('plat',[J.TP.mould(J.sq(15.09),[(0,-.3),(0,.32),(-.12,.38),(-.12,.98),(.02,1.04),(.05,1.36),(-3.,1.36)],2.,False)])
def TPm(nm,P,m=None):return J.TP.tomesh(nm,P,m or J.temple_stone(),.6)
def s15(n):
    world(n,site=(0,10,40,45),light=dict(az=225,elev=50),groves=dict(k=100,r0=70,r1=1600));platform_();B.mesh('fill',*B.box(0,0,.0,28,28,1.05),J.earth());r=random.Random(3);bl=[J.blockmesh(1.86,1.86,.40,i,.04,.012) for i in range(4)];[m.materials.append(J.fresh()) for m in bl];nx=15;f1=int(n*.82)
    for j in range(nx):
        for i in range(nx):
            x,y=-13+i*13*2/(nx-1),-13+j*13*2/(nx-1)
            o=B.link(bpy.data.objects.new('pv',r.choice(bl)));o.location=(x,y,1.0)
            if j>=3 and not(j==3 and abs(x+1.0)>9):
                f=2+int((j-3)/(nx-3)*(f1-2)+r.uniform(0,4));vis(o,[(0,False),(f,True)])
                for g,z in((f,1.5),(f+3,.99),(f+5,1.0)):o.location.z=z;o.keyframe_insert('location',frame=g)
    y=-13.7;b=J.block(1.35,1.0,.88,(0,0,0),0,4);d=.55;key(b,'location',[(1,(.45,y,1.40)),(n,(.45+d,y,1.40))],True);p=folk('m1',(0,0,0));J.push(p,1,n,[(-.74,y+.05,1.40),(-.74+d,y+.05,1.40)],.74,-.46)
    folk('m2',(1.62,y+.75,1.40),-30,fn=lambda p,i,n,T_:(lean(p,16,.05,.03),reach(p,'R',(-.30,-.42,1.10+.03*math.sin(i*.3)),(0,-.4,1),(-.4,-.9,0),.15),reach(p,'L',(.24,-.46,1.10+.04*math.sin(i*.3+1)),(0,-.4,1),(-.2,-.9,.1),.1),p.look(V((-1.,-1.1,.7)),.8),p.face(0,0,0,5*abs(math.sin(i*.4)),2)),f=(1,n));crowdon(9,[(x,y_,1.4) for x,y_ in((-9,2),(-6,7),(-3,4),(3,6),(7,3),(9,9),(5,-4),(-8,-5),(0,11))],('stand','talk'),n,seed=4,face=(0,-30,0))
    c=cam(27);B.move(c,[(0,(-.3,-18.0,3.1),(.35,-9.,2.05)),(1,(-.5,-18.9,4.5),(.4,-6,1.75))],1,n)
def s16(n):
    world(n,site=(8,10,40,45),light=dict(az=200,elev=50,fill=.8),groves=dict(k=80,r0=70,r1=1500));J.doublewall(n,0.,1.4,15,3,2,int(n*.9));B.mesh('fl',*B.box(8.2,4,.0,16,16,1.4),J.granite());TPm('cor',[J.TP.cb(8.15,1.+k*1.3,1.36,1.62,1.26,.06,.02) for k in range(9)],J.fresh())
    p=folk('m0',(8.15,4.,1.42));v=.95*n/24;H.carry(p,1,n,[(8.12,1.7,1.42),(8.16,1.7-v,1.42)]);folk('m1',(6.0,-1.2,1.40),18,'look_up',(1,n),kw=dict(pitch=24,shade=False)) if 0 else None
    folk('m3',(9.75,-1.35,1.40),-20,'look_up',(1,n),kw=dict(pitch=28));c=cam(25);B.move(c,[(0,(7.95,-5.5,2.5),(8.7,0,2.7)),(1,(7.6,-6.6,3.6),(8.45,0,3.9))],1,n)
def highset(n,**k):
    """work far above the plain: z=36 is the top of the wall"""
    world(n,site=(0,-10,70,90),groves=dict(k=150,r0=60,r1=2500,wide=.8),**k)
def s17(n):
    highset(n,light=dict(az=222,elev=46));z=36.;J.steps(-5.6,5.6,-1.6,z-.62*5,5,.34,.62,3.2,3,mat=J.fresh());B.mesh('in',*B.box(0,3.6,z-6,11.4,8,5.98),J.granite());b=J.block(1.55,.95,.62,(0,0,0),0,4,mat=J.fresh());y0=.10;d=.62;f0,f1=4,int(n*.86);key(b,'location',[(1,(0,y0-.35,z)),(f0,(0,y0-.35,z)),(f1,(0,y0-.35+d,z)),(n,(0,y0-.35+d,z))]);J.masonry(-5.6,-.92,.42,z,z+.61,1.35,.62,.95,8,J.fresh());J.masonry(.95+d*0,5.6,.42,z,z+.61,1.35,.62,.95,9,J.fresh())
    lp=J.lash(1.55,.95,0,.62,b,(0.,));R=[]
    for s,k in((-1,'m2'),(1,'m1')):
        P=folk(k,(s*.42,2.05,z),-s*4);Q.haul(P,1,n,1.0,22);l=Q.line(.02,J.ropem());Q.stretch(l,[(f,V((s*.42,b_y(f,y0-.35,d,f0,f1)+.5,z+.42)),V((s*.42+s*.02,1.48,z+1.02))) for f in range(1,n+1,2)])
    folk('m4',(-2.3,1.9,z),26,fn=lambda p,i,n,T_:(p.look(V((.9,-.9,.5)),.8),p.face(0,0,0,5*abs(math.sin(i*.5)),3),reach(p,'R',(-.2,-.45,1.1+.05*math.sin(i*.35)),(0,0,1),(.3,-.9,.1),.2)),f=(1,n));J.scaffold(4.2,6.2,-2.6,-1.2,z-7,z+.3,2.,2)
    c=cam(27);B.move(c,[(0,(-.7,-2.75,z+2.0),(.05,1.,z+.74)),(1,(-.45,-2.35,z+2.05),(.05,1.1,z+.80))],1,n)
def b_y(f,y,d,f0,f1):return y+d*S01((f-f0)/max(1,f1-f0))
def s18(n):
    highset(n,light=dict(az=205,elev=46));z=36.;x0=-1.9;bk=.36;R_=6
    for i in range(R_):
        o=J.masonry(0,7.,0,0,.61,1.3,.62,2.7+(R_-1-i)*bk,i+3,J.fresh());o.rotation_euler=(0,0,-math.pi/2);o.location=(x0+i*bk,7.0,z-.62*(R_-i))
    B.mesh('in',*B.box(x0+(R_-1)*bk+2.72+5,3.5,z-8,10,7,7.98),J.granite());X=x0+(R_-1)*bk+1.35/2;f0,f1=3,int(n*.80);b=J.block(1.30,.95,.62,(0,0,0),0,4,mat=J.fresh());key(b,'location',[(1,(X-.02,.55,z)),(f0,(X-.02,.55,z)),(f1,(X+bk,.55,z)),(n,(X+bk,.55,z))])
    for i in range(3):J.block(1.30,1.5,.61,(X+bk,1.9+i*1.55,z),0,i+7,mat=J.fresh())
    ln=[J.dashes([(x0+i*bk+dx,-.03,z-.62*(R_-i)) if 0 else (x0+i*bk,-.03,z-.62*(R_-i)) for dx in(0,)]+[(x0+i*bk,-.03,z-.62*(R_-i-1)),(x0+(i+1)*bk,-.03,z-.62*(R_-i-1))],.022,9,1,J.chalk('stp','#ffcf4a',1.5),u0=i*1.) for i in range(R_)];I.keyval(B._M['stp'],'front',[(1,0),(int(n*.7),R_+1),(n,R_+1)])
    for k,x,y,rz in(('m0',2.35,.55,-62),('m1',2.95,1.35,-52)):P=folk(k,(x,y,z),rz);Q.haul(P,1,n,1.0,22)
    l=Q.line(.02,J.ropem());Q.stretch(l,[(f,V((X+bk*S01((f-f0)/(f1-f0))+.6,.5,z+.42)),V((1.84,.36,z+1.02))) for f in range(1,n+1,2)]);c=cam(28);B.move(c,[(0,(.7,-4.9,z+1.25),(1.02,.5,z+.20)),(1,(.8,-4.6,z+1.15),(1.05,.5,z+.22))],1,n)
def s19(n):
    world(n,site=(0,40,60,100),light=dict(az=222,elev=46),groves=dict(k=120,r0=110,r1=2000));O=J.tower(['base','w0','w1']+J.TIERS);f1=at('s19',43.75);rise(O,1,f1,J.TIERS,3.4,3);crowdon(16,rnd(16,-18,18,-40,-18,3),n=n,face=(0,0,30))
    for i in range(NTs):Q.dust((0,-half(ZP+i*TH),ZP+i*TH+.3),1+int(f1*i/12),4+int(f1*i/12),4,2.2,i,'#d9c7a4',.10)
    c=cam(26);B.move(c,[(0,(-22,-58,16),(0,0,24)),(1,(-14,-72,34),(0,0,32))],1,n)
NTs=J.NT
def s20(n):
    world(n,site=(0,30,60,85),light=dict(az=228,elev=42,strength=5.6),groves=dict(k=150,r0=90,r1=2500));O=J.tower();z=ZP+5*TH;hh=half(z)
    J.scaffold(-7.5,-2.5,-hh-1.9,-hh-.35,z-5.4,z+.0,2.4,5);P=folk('m0',(-3.6,-hh-1.2,z-.05),18,'look_up',(1,n),kw=dict(pitch=22));folk('m1',(-5.4,-hh-1.1,z-.05),-10);q=folk('m4',(-6.6,-hh-1.2,z-.05),30);H.talk(q,1,n)
    c=cam(28);B.move(c,[(0,(-5.7,-hh-6.4,z+1.35),(-5.1,-hh,z+1.35)),(.28,(-7.5,-hh-8.,z+1.4),(-4.4,-hh,z+2.0)),(1,(-25,-66,26),(0,0,35))],1,n)
def s21(n):
    world(n,site=(0,40,60,80),light=dict(az=203,elev=44,fill=.85),groves=dict(k=120,r0=100,r1=2200));import bmesh
    f0,f1=at('s21',48.25),at('s21',49.25);W=J.tower(['base','w0','w1']+J.TIERS+['slab']);C=J.tower();J.cuttower(C)
    for k,o in W.items():
        for sd in(-1,1):
            q=B.link(bpy.data.objects.new('qr',o.data.copy()));bm=bmesh.new();bm.from_mesh(q.data);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(0,1,0),clear_outer=True);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(-sd,0,0),clear_outer=True);bm.to_mesh(q.data);bm.free();key(q,'location',[(1,(0,-.05,0)),(f0,(0,-.05,0)),(f1,(sd*62,-22,0)),(n,(sd*80,-24,0))])
        bpy.data.objects.remove(o)
    pl=bpy.data.lights.new('in','POINT');pl.energy=5200;pl.color=(1,.70,.36);pl.shadow_soft_size=2.;o=B.link(bpy.data.objects.new('in',pl));o.location=(0,-1.5,ZP+7);folk('m1',(1.6,1.6,1.5),-14,'look_up',(1,n));folk('m0',(-1.2,2.0,1.5),14,'look_up',(1,n))
    c=cam(27);B.move(c,[(0,(-10,-92,26),(0,0,29.5)),(f1/n,(-5,-84,29),(0,0,30.5)),(1,(-2,-70,31),(0,0,31.5))],1,n)
def bookpose(p,i,n,T_,up=.3,o=None):
    k=S01((i-n*up)/10);lean(p,4,.0,.0)
    for S,s in H.SD:reach(p,S,(s*.235,-.40,1.17),(s*.2,-.55,.8),(-s*.95,-.15,.05),.30)
    p.look(V((0,-.62,1.18)).lerp(V((-.45,-1.7,2.05)),k),.9);p.face(0,0,-14*(1-k),4*abs(math.sin(i*.4)),5*k)
def s22(n):
    courtyard(n,light=dict(az=232,elev=44));O=J.tower(hall=True);turn(O,35);y=-58;rz=10;p=folk('sch',(-.42,y,0),rz);hh=p.h if hasattr(p,'h') else 1.;I.act(p,1,n,lambda q,i,m,t:bookpose(q,i,m,t,.62));b=J.book(p);b.parent=p.arm;b.location=(0,-.41,1.17);b.rotation_euler=(math.radians(38),0,0);folk('sch2',(.78,y+.35,0),-22,fn=lambda q,i,m,t:(q.look(V((-.9,-.8,1.2)).lerp(V((-.35,-1.6,2.1)),S01((i-m*.7)/9)),.85),q.face(0,0,0,0,4)),f=(1,n));crowdon(8,rnd(8,-14,14,-44,-26,3),n=n,kinds=('vm','vw','wom','ryot'),face=(0,0,20))
    c=cam(27);B.move(c,[(0,(.15,y-3.0,1.72),(.05,y+4,1.72)),(1,(-.05,y-3.9,1.25),(.05,y+14,6.1))],1,n)
def s05n(n):
    # the heavy stone is the flat slab under the dome, not the dome (many joined stones): the slab alone hangs over the open top
    world(n,site=(0,30,55,75),light=dict(az=220,elev=40),groves=dict(k=140,r0=90,r1=2200));O=J.tower(['base','w0','w1']+J.TIERS+['slab'],hall=True);f=at('s05n',11.6);e=Q.empty('lift');O['slab'].parent=e
    key(e,'location',[(1,(0,0,2.75)),(f,(0,0,3.5)),(n,(0,0,3.8))])
    wd=B.plain('deckwood','#a8743f',.9)
    for i in range(13):o=B.box(-3.6+i*.6,0,ZT+.02,.56,7.3,.07);B.mesh('deck%d'%i,o[0],o[1],wd,False)
    z=ZT+.09;a=folk('m0',(-1.05,-3.30,z),12);H.look_up(a,1,n,30,False);b=folk('m1',(1.15,-3.32,z),-16);H.point(b,1,n,(3.0,-4.6,z+3.4),'L');folk('m4',(2.7,-3.25,z),-30,'look_up',(1,n),kw=dict(pitch=30))
    J.scaffold(-6,-4.6,-5.2,-3.2,ZT-10,ZT-.2,1.4,2)
    c=cam(27);k=at('s05n',12.35)/n;B.move(c,[(0,(-3.6,-14.2,ZT+1.5),(.1,-1,ZT+2.1)),(k,(-2.6,-14.8,ZT+2.0),(.1,-1,ZT+2.3)),(1,(-19,-64,41),(0,0,37))],1,n)

def s24(n):
    world(n,site=(0,30,55,75),light=dict(az=220,elev=48),groves=dict(k=140,r0=90,r1=2200));O=J.tower(['base','w0','w1']+J.TIERS+['slab']);z=ZT+.5
    ps=[(-3.92,-3.92,z+.03),(3.92,-3.92,z+.03),(3.92,3.92,z+.03),(-3.92,3.92,z+.03),(-3.92,-3.92,z+.03)];J.dashes(ps,.05,.6,.3,J.chalk('sl','#ffcf4a',1.5));J.dashes([(-3.95,-3.95,ZT+.02),(3.95,-3.95,ZT+.02)],.05,.6,.3,B._M['sl'],u0=8);I.keyval(B._M['sl'],'front',[(1,3),(int(n*.6),32),(n,33)])
    folk('m2',(-1.75,-2.9,z),20,'look_up',(1,n),kw=dict(pitch=12,shade=False)) if 0 else None
    P=folk('m0',(-1.9,-2.7,z),22);H.point(P,1,n,(1.,-5.2,z-.9),'L');folk('m1',(1.25,-2.3,z),-20,fn=lambda p,i,m,t:(lean(p,40*S01(i/9),.16*S01(i/9),.05),[reach(p,S,(s*.24,-.30,.62),(-s*.8,-.3,.1),(0,-.7,-.7),.3) for S,s in H.SD],p.look(V((-.3,-1.3,.6)),.8)),f=(1,n));folk('m4',(2.9,.4,z),-28,'talk',(1,n));folk('m3',(-3.1,1.2,z),24,'stand',(1,n))
    c=cam(27);B.move(c,[(0,(.6,-9.4,z+1.75),(.1,-1.2,z+.25)),(1,(-.8,-10.8,z+2.7),(0,-1,z-.05))],1,n)
def s25(n):
    world(n,site=(0,4,26,24),light=dict(az=222,elev=48),groves=dict(k=120,r0=90,r1=2000));wd=J.wood();k=K();zp=19.;pv=V((1.6,2,0));k.add(B.tube((1.6,2,0),(1.6,2,zp),.62,.46,16),wd)
    for a in range(4):t=a*math.pi/2+.78;k.add(B.tube((1.6+math.cos(t)*4.,2+math.sin(t)*4.,0),(1.6,2,5.2),.28,.22,10),wd)
    k.build('post',True);bm=Q.empty('beam',(1.6,2,zp));L=12.;yw=math.radians(50);k=K();k.add(B.box(0,0,-.35,2*L+1.,.75,.75),Q.plank());k.add(B.tube((0,-.7,0),(0,.7,0),.62,n=20),B.plain('hub','#7d4a24',.6));o=k.build('bm');o.parent=bm;f=at('s25',55.8);tl=[(1,-9.),(at('s25',54.9),-9.),(f,1.6),(f+6,-.6),(f+11,0),(n,0)];ez=lambda g:np.interp(g,[t for t,_ in tl],[v for _,v in tl])
    PA=[]
    for s,sz in((-1,(11.6,19.6)),(1,(9.4,9.4))):
        R=Q.empty('pan');k=K();w,d=sz
        for i in range(int(d/.8)):k.add(B.box(0,-d/2+.4+i*.8,-.35,w,.76,.3),Q.plank())
        for x in(-1,1):k.add(B.box(x*(w/2-.3),0,-.62,.4,d,.3),wd)
        for x in(-1,1):
            for y in(-1,1):k.add(B.tube((x*w*.47,y*d*.47,-.1),(0,0,11.5),.07,n=8),J.ropem())
        k.build('panm').parent=R;PA.append((s,R))
    J.herd([(-4.2+i*2.8,-6.6+j*4.7,0,0) for j in range(4) for i in range(4)],n,parent=PA[0][1]);b=J.block(7.77,7.77,.5,(0,0,0),0,3,mat=J.fresh());b.parent=PA[1][1]
    for g in range(1,n+1):
        a=math.radians(float(ez(g)));bm.rotation_euler=(0,a,yw);bm.keyframe_insert('rotation_euler',frame=g)
        for s,R in PA:e=V((s*L*math.cos(a)*math.cos(yw),s*L*math.cos(a)*math.sin(yw),-s*L*math.sin(a)));R.location=V((1.6,2,zp-.35-11.5))+e;R.keyframe_insert('location',frame=g)
    folk('m0',(9.6,-14,0),-26,'look_up',(1,n)) if 0 else None;c=cam(26);B.move(c,[(0,(-9,-37,15),(-1.2,0,9.6)),(1,(-6.5,-38,16.5),(-1.4,0,9.6))],1,n)
def s26(n):
    world(n,site=(0,50,14,200),light=dict(az=218,elev=46),groves=dict(k=95,r0=70,r1=1500));J.litter(0,3,11,90,clear=((0,-5,2),));v=.5;D=v*n/24;R=Q.empty('tr');key(R,'location',[(1,(0,9.6,0)),(n+1,(0,9.6-D,0))],True);z=.22
    b=J.block(7.77,7.77,.62,(0,0,z+.30),0,3,mat=J.fresh(),parent=R);k=K()
    for x in(-3,-1,1,3):k.add(B.tube((x,-4.4,z+.15),(x,4.4,z+.15),.15,n=10),J.wood())
    k.build('run').parent=R;rk=K();rk.add(B.tube((-4.6,0,0),(4.6,0,0),.11,n=14),J.wood());ro=B._hide(rk.build('rl',True))
    for i in range(12):
        o=B.link(bpy.data.objects.new('ro',ro.data));y=9.6+4.6-i*1.05;key(o,'location',[(1,(0,y,.11)),(n+1,(0,y-D*.5,.11))],True)
    i=0
    for x in(-1.75,-.62,.62,1.75):
        J.rope((x*.9,-4.0,z+.62),(x,-5.6,J.RZ),.024,.03,R);J.rope((x,-5.6,J.RZ),(x,-9.3,J.RZ),.024,0,R)
        for j in range(3 if abs(x)<1 else 2):
            sx=1 if x<0 else -1;y=9.6-5.9-j*1.35-.2*(abs(x)<1);p=body(J.MEN[(i*5+j)%6]);i+=1;X=x+(J.RX if x>0 else -J.RX);J.tow(p,1,n+1,[(X,y,0),(X,y-D,0)],x=-1 if x>0 else 1)
    for q in(-1,1):J.dashes([(q*5.6,-6,.05),(q*5.6,200,.05)],.06,1.1,.7)
    B.mesh('rs',[(-5.6,-9,.03),(5.6,-9,.03),(5.6,300,.03),(-5.6,300,.03)],[(0,1,2,3)],J.earth())
    c=cam(26);B.move(c,[(0,(-.55,-3.1,1.45),(.05,3.,1.18)),(1,(-.75,-4.4,2.7),(.05,3,1.0))],1,n)
def s27(n):
    J.AIR.update(D=9000);world(n,site=(0,0,34,34),light=dict(az=235,elev=44),groves=dict(k=170,r0=120,r1=3500,wide=.5));O=J.tower(dome_n=48);g=J.ghost(a=.60);o,Dl=J.straight(6000,10,ZT,4.5,g,60,1.,1.3,46,26);L=6000;f0,f1=3,at('s27',61.3)
    for m in(g,B._M['chalk']):I.keyval(m,'front',[(1,1500),(f1,L+90),(n,L+90)])
    J.huts([(random.Random(i).uniform(-190,190),6060+random.Random(i+50).uniform(0,160),0) for i in range(26)]);e=J.herd([(0,0,0)]*3,n,rz=180) if 0 else None
    c=cam(28);B.move(c,[(0,(-60,-190,120),(20,420,20)),(1,(-190,-310,275),(75,620,0))],1,n);
def s28(n):
    world(n,site=(5,-10,75,140),light=dict(az=222,elev=46),groves=dict(k=110,r0=130,r1=2000));O=J.tower(dome_n=48);[setattr(o.location,'x',o.location.x-21) for o in O.values()];cm=J.cubemat('cubeG',('#b09c78','#d3bd94'));w=36.8;r=random.Random(2);f1=at('s28',65.4)
    for i in range(8):
        o=B.mesh('cl',*B.box(16.5,4,0,w,w,w/8*.985),cm);o.location.z=i*w/8;f=at('s28',64.2)+int((f1-at('s28',64.2))*i/8);vis(o,[(0,False),(f,True)]);key(o,'location',[(f,(0,0,i*w/8+5)),(f+4,(0,0,i*w/8))])
    y=-99
    def fn(p,i,n,T_):
        k=S01((i-at('s28',63.4))/10);p.add('chest',H.Rz(10*k));t=V((.24,-.32,1.12)).lerp(V((.62,-.22,1.30+.02*math.sin(i*.3))),k);reach(p,'L',t,(.2,.2,1),V((.0,-1,.2)).lerp(V((.9,-.4,.15)),k),.10);reach(p,'R',(-.16,-.33,1.06+.03*math.sin(i*.35)),(-.2,.1,1),(.3,-.9,.1),.15);p.look(V((-.05,-2,1.5)).lerp(V((1.5,-1.3,1.75)),k*(1-S01((i-n*.86)/7))),.9);p.face(0,0,0,7*abs(math.sin(i*.42)),5)
    folk('master',(-.72,y,0),16,fn=fn,f=(1,n));J.litter(0,y+3,11,100,clear=((-.7,y,1.),(0,y-4,1.5)));J.stack(5,y+9,2,2,1,seed=2,rz=15);c=cam(24);B.move(c,[(0,(.15,y-4.1,1.1),(.0,y+30,7.0)),(1,(.2,y-4.5,1.1),(.0,y+30,7.0))],1,n)
def s29(n):
    J.AIR.update(D=7000);world(n,site=(0,0,40,40),light=dict(az=235,elev=46),groves=dict(k=100,r0=900,r1=3500,wide=.6));O=J.tower(dome_n=48);[setattr(o.location,'x',o.location.x-34) for o in O.values()];w=36.8;c0=B.mesh('gc',*B.box(24,0,0,w,w,w),J.cubemat('cubeG',('#b09c78','#d3bd94')));em=J.cubemat('cubeE',('#a35c30','#c17a45'),'#6e3c20');me=B._hide(B.mesh('ec',*B.box(0,0,0,w,w,w),em)).data;f0,f1=at('s29',65.95),at('s29',67.9);k=0;tot=180
    for j in range(15):
        for i in range(12):
            o=B.link(bpy.data.objects.new('ec',me));o.location=((i-5.5)*46-10,120+j*48,0);f=f0+int((f1-f0)*(k/tot)**.75);k+=1
            for g,z in((f,.001),(f+4,1.08),(f+6,1)):o.scale=(1,1,z);o.keyframe_insert('scale',frame=g)
            vis(o,[(0,False),(f,True)])
    c=cam(27);B.move(c,[(0,(-40,-150,70),(0,40,24)),(1,(-130,-330,265),(5,300,0))],1,n)
def s31(n):
    world(n,site=(0,0,48,48),light=dict(az=228,elev=44),groves=dict(k=140,r0=110,r1=2500));O=J.tower();g=J.ghost(a=.72,emit=.30);o,D,P,u=J.spiral(g,r=.20);L=o['len'];f0,f1=2,at('s31',71.5)
    for m in(g,B._M['chalk']):I.keyval(m,'front',[(1,12),(f1,L+2),(n,L+2)])
    c=cam(27);B.move(c,[(0,(-46,-66,16),(-2,0,21)),(1,(16,-92,47),(0,0,28.5))],1,n)
def s32(n):
    world(n,site=(-20,20,70,90),light=dict(az=138,elev=46),groves=dict(k=150,r0=70,r1=2500,wide=.9));z=30.;t=Q.empty('tilt',(0,0,z));t.rotation_euler=(math.radians(-7),0,0);a=set(bpy.data.objects);R,P=J.train(n,(0,6.6,0),0,.62,size=(1.4,2.0,1.1),men=6,rowgap=1.15,xm=.60,seed=2);k=K();e=J.earth();o=I.fastmesh('rs',np.array([(-2.4,-14,0),(2.4,-14,0),(2.4,40,0),(-2.4,40,0),(3.4,-14,-4),(3.4,40,-4)]),np.array([(0,1,2,3),(1,4,5,2)]),J.earth(),False);J.dashes([(2.36,-14,.04),(2.36,40,.04)],.035,.8,.5)
    for q in set(bpy.data.objects)-a:
        if q.parent is None and not q.hide_viewport:q.parent=t
    W=J.masonry(-13,45,-2.55,z-7,z+9,1.5,.62,.8,3,J.granite(),ax='y');W.scale.x=1
    c=cam(27);B.move(c,[(0,(1.15,-2.5,z+1.9),(-.05,3,z+.80)),(1,(1.35,-3.3,z+2.2),(-.05,2,z+.80))],1,n)
def s33(n):
    world(n,site=(0,0,48,48),light=dict(az=228,elev=44),groves=dict(k=140,r0=110,r1=2500));O=J.tower(['base','w0','w1']+J.TIERS+['slab']);g=J.ghost(a=.72,emit=.30);o,D,P,u=J.spiral(g,r=.20);f0,f1=1,int(n*.86);nm=J.TIERS[2:]+['slab'];zs=[ZP+(i+2)*TH for i in range(len(nm))];ks=[(1,float(np.interp(ZP+2*TH-1,P[:,2],u)))]
    for i,q in enumerate(nm):f=int(f0+(f1-f0)*(i+1)/len(nm));drop(O[q],f,3.,4);ks.append((f,float(np.interp(zs[i]+TH-1.2,P[:,2],u))))
    for m in(g,B._M['chalk']):I.keyval(m,'front',ks+[(n+1,ks[-1][1]+1)])
    c=cam(28);B.move(c,[(0,(24,-62,30),(0,0,27)),(1,(34,-74,56),(0,0,34))],1,n)
def s34(n):
    world(n,site=(0,40,90,130),light=dict(az=230,elev=44),groves=dict(k=90,r0=170,r1=2000));J.heap(-27,66,37,38,seed=2);J.heap(8.4,24,2.7,2.3,seed=5);H.crowd(9,['m0','m1','m2'],[[(-24+i*2,24,0),(-14+i,36-i,0)] for i in range(5)],'carry',4,1,n);J.litter(0,2,10,110,clear=((0,-3,1.4),))
    for k,x,y in(('m1',-1.05,.9),('wom',-.05,1.7)):p=folk(k,(x,y,0));v=.85*n/24;H.carry(p,1,n,[(x-.1,y,0),(x+v*.30,y-v*.9,0)])
    c=cam(25);B.move(c,[(0,(.1,-4.1,1.25),(.15,6,2.6)),(1,(.25,-4.9,1.35),(.2,6,2.7))],1,n)
def wallset(n,gap=(),W=9.,**k):
    world(n,site=(0,-20,60,70),**k);J.masonry(-W,W,.03,-.1,4.2,1.9,.78,.7,3,J.granite('inwall',('#8f7e66','#bfa984','#dcc79e'),1.,.35),gap=.006,jit=0.,rough=.05);J.litter(0,-4,7,60);B.mesh('wb',*B.box(0,.45,0,W*2,.6,4.1),J.granite())
def s38(n):
    wallset(n,light=dict(az=205,elev=52),groves=None);J.lines(-4.2,.72,.62,2.32,.028,3,.150,.092);J.lines(2.9,6.5,.62,2.32,.028,5,.150,.092);f=at('s38',90.4);x=-.28
    def fn(p,i,n,T_):
        k=S01((i-f+4)/11);t=V((.44,-.20-.03*math.sin(i*.16),1.50-.16*S01(i/34))).lerp(V((.40,-.24,1.06)),k);reach(p,'L',t,(0,.2,1),(.95,-.3,.2),.10);p.curl('L',.65*(1-k)+.12,idx=.02,thumb=.4);q=V((-.22,-.28,1.02)).lerp(V((-.40,-.26,1.10)),k);reach(p,'R',q,(-.3,.1,1),(-.5*k-.1,-.9,.1),.15);p.look(V((.75,-.75,1.5)).lerp(V((-.95,-1.35,1.58)),k),.95);p.add('head',H.Rz(10*math.sin((i-f)*.42)*k));p.face(0,0,0,5*abs(math.sin(i*.4))*k,5)
    folk('sch',(x,-.58,0),62,fn=fn,f=(1,n));folk('sch2',(1.35,-.80,0),-30,fn=lambda p,i,n,T_:(p.look(V((-.75,-1.1,1.4)),.8),reach(p,'L',(.10,-.24,1.36),(-.3,-.4,.8),(-.5,.2,.8),.4),reach(p,'R',(.04,-.22,1.02),(0,-.2,1),(1,-.2,0),.3)),f=(1,n))
    c=cam(28);B.move(c,[(0,(-.35,-3.2,1.45),(.05,0,1.28)),(.45,(-.1,-3.3,1.45),(.2,0,1.26)),(1,(.55,-4.1,1.5),(.62,0,1.18))],1,n)
def mini(x,y,z,s=.0115,kind=0,L=60.):
    e=Q.empty('mini',(x,y,z));e.scale=(s,)*3;O=J.tower(dome_n=48,parts=['base','w0','w1']+J.TIERS+['slab','neck','dome','kalash']);[setattr(o,'parent',e) for o in O.values()];g=J.ghost('ideam',a=.80,emit=.25)
    if kind==0:o,D=J.straight(L,9,ZT,4.5,g,20,.35,.45,5,3)
    else:o,D,P,u=J.spiral(g,r=.42,dash=4,gap=2.6)
    for q in [o]+D:q.parent=e
    return e
def s40(n):
    courtyard(n,light=dict(az=214,elev=46));O=J.tower(hall=True);y=-74;J.table(2.5,1.05,.62).location=(0,y,0);a=mini(-.02,y+.12,.62,.0090,0,95);a.rotation_euler=(0,0,math.radians(104));b=mini(.72,y-.08,.62,.0090,1);key(b,'rotation_euler',[(1,(0,0,.1)),(n,(0,0,.75))],True)
    for m in('ideam','chalk'):I.keyval(B._M[m],'front',[(1,1e6),(n+1,1e6)])
    p=folk('sch',(-.55,y+.95,0),8);I.act(p,1,n,lambda p,i,n,T_:(lean(p,8),reach(p,'R',(-.36,-.40,1.24+.03*math.sin(i*.3)),(-.3,.2,1),(-.5,-.8,.2),.1),reach(p,'L',(.34,-.42,1.24+.03*math.sin(i*.3+2)),(.3,.2,1),(.5,-.8,.2),.1),p.look(V((.1,-2,1.45)),.8),p.add('head',H.Ry(5*math.sin(i*.17))),p.face(0,0,0,5*abs(math.sin(i*.45)),7)));folk('sch2',(.62,y+.95,0),-8,fn=lambda p,i,n,T_:(lean(p,10),reach(p,'R',(-.18,-.46,1.26),(-.2,-.3,1),(.5,-.75,-.4),.55),p.curl('R',.75,idx=.02,thumb=.5),reach(p,'L',(.20,-.30,.92),(-1,0,0),(0,-.9,-.3),.2),p.look(V((-.1,-1.5,1.2)),.9)),f=(1,n))
    c=cam(28);B.move(c,[(0,(-.25,y-3.2,1.95),(0,y+.4,1.02)),(1,(.2,y-2.8,1.9),(.0,y+.4,1.04))],1,n)
def litter_pot(parent=None):
    R=Q.empty('bier');k=K()
    for s in(-1,1):k.add(B.tube((s*.62,-1.75,0),(s*.62,1.75,0),.045,n=12),J.wood())
    for y in(-.48,-.16,.16,.48):k.add(B.box(0,y,.0,1.24,.24,.05),Q.plank())
    k.add(B.box(0,0,.05,1.0,.95,.05),B.plain('redcl','#a01f22',.9,bump=.5,scale=30));k.build('br',True).parent=R;p=J.kalash((0,0,.10),.46);p.parent=R;return R,p
def s41(n):
    world(n,site=(0,30,70,140),light=dict(az=216,elev=46),groves=dict(k=110,r0=120,r1=1800,clear=((0,0,40),)));O=J.tower(['base','w0','w1']+J.TIERS+['slab','neck','nandi','dome']);turn(O,-27);y=-62;J.litter(0,y+1,10,90,clear=((0,y-3,1.6),));R,p=litter_pot();v=.55*n/24;z=1.42;key(R,'location',[(1,(0,y,z)),(n,(0,y-v,z))],True)
    for i,(sx,dy) in enumerate(((-1,-1.35),(1,-1.35),(-1,1.35),(1,1.35))):P=body(('m0','m2','m1','m4')[i],height=1.0);X=sx*.81;P.root.location=(X,y+dy,0);bpy.context.view_layer.update();Q.shoulder(P,1,n,[(X,y+dy,0),(X,y+dy-v,0)],'L' if sx<0 else 'R',1.42)
    crowdon(14,[(s*(2.6+.4*(i%3)),y-1+i*1.5,0) for i in range(7) for s in(-1,1)],('stand','talk'),n,kinds=('m0','m1','wom','wom2','ryot'),face=(0,y-2,1))
    c=cam(27);B.move(c,[(0,(-.35,y-6.6,1.35),(0,y+2,1.95)),(1,(-.15,y-6.1,1.5),(0,y+2,1.90))],1,n)
def s42(n):
    world(n,site=(0,30,70,140),light=dict(az=216,elev=46),groves=dict(k=110,r0=120,r1=1800,clear=((0,0,40),)));O=J.tower(['base','w0','w1']+J.TIERS+['slab','neck','nandi','dome']);y=-50;J.litter(0,y,8,60,clear=((0,y-3.4,1.),));k=K();[k.add(B.box(s*.36,d*.32,0,.12,.12,.70),J.wood()) for s in(-1,1) for d in(-1,1)];k.add(B.box(0,0,.70,.94,.84,.07),Q.plank());k.add(B.box(0,0,.77,1.0,.90,.05),B.plain('redcl','#a01f22',.9,bump=.5,scale=30));k.build('legs').location=(0,y,0);p=J.kalash((0,y,.82),.42);pz=.82+.42*1.15
    def hands(rz,X,Y,sx):
        a=math.radians(rz)
        def loc(q):d=V(q)-V((X,Y,0));return V((d.x*math.cos(a)+d.y*math.sin(a),-d.x*math.sin(a)+d.y*math.cos(a),d.z))
        return loc
    X,Y,rz=-.86,y+.12,48;lo=hands(rz,X,Y,1)
    def fk(p,i,n,T_):
        h_=p.P.h;lean(p,9+3*math.sin(i*.12),.0,.0)
        reach(p,'L',lo((-.10,y+.40,pz+.02))/h_,(0,0,1),(.5,-.8,0),.15);reach(p,'R',lo((-.27,y-.30,pz+.0))/h_,(0,0,1),(.2,-1,0),.15);p.look(V((-.75,-1.3,1.55)),.75);p.face(0,0,0,5*abs(math.sin(i*.4)),4)
    p1=folk('king',(X,Y,0),rz,fn=fk,f=(1,n));X2,Y2,r2=.88,y+.16,-46;l2=hands(r2,X2,Y2,1)
    def fm(p,i,n,T_):h_=p.P.h;lean(p,13+2*math.sin(i*.14+1),.02,.0);reach(p,'R',l2((.10,y+.40,pz))/h_,(0,0,1),(-.5,-.8,0),.15);reach(p,'L',l2((.27,y-.30,pz-.04))/h_,(0,0,1),(-.2,-1,0),.15);p.look(V((.25,-1.4,1.5)),.8);p.face(0,0,0,0,6)
    folk('master',(X2,Y2,0),r2,fn=fm,f=(1,n));crowdon(9,[(-3,y+3.5,0),(-2,y+4.2,0),(-1.1,y+4.8,0),(0,y+4.4,0),(1.2,y+4.8,0),(2.1,y+4.,0),(3.1,y+3.6,0),(-3.9,y+5,0),(3.8,y+5,0)],('stand','talk'),n,kinds=('m0','m1','wom','wom2'),face=(0,y-6,1));c=cam(29);B.move(c,[(0,(.05,y-3.9,1.5),(0,y+2,1.62)),(1,(-.05,y-3.5,1.5),(0,y+2,1.58))],1,n)
def s43(n):
    wallset(n,light=dict(az=128,elev=48),groves=dict(k=70,r0=40,r1=1400,view=(-1,-.25),wide=.6));J.paving(-60,20,-60,0) if 0 else None;zc=1.42;xw=.0;J.lines(-3.6,-.16,.70,2.3,.028,3,.165,.10,gap=((-.30,1.5,.3,zc-.02),));J.lines(-.10,1.6,zc+.17,2.3,.028,8,.150,.092);p=folk('m5',(xw+.02,-.555,0),180);hits=H.chisel_wall(p,1,n,work=(0,-.55,zc),every=15);Q.sparks((xw,-.02,zc),hits,10,3,.012,1.5,(0,-1,.2),.7,12,J.fresh())
    folk('m3',(-2.1,-.78,0),62,fn=lambda p,i,n,T_:(p.look(V((.35,-1.2,1.5)),.8),reach(p,'R',(-.20,-.30,1.12),(-.2,0,1),(.5,-.8,0),.5),reach(p,'L',(.16,-.30,1.05),(.2,0,1),(-.5,-.8,0),.5)),f=(1,n));k=B.mesh('scr',*B.box(0,0,0,.40,.055,.012),B.plain('palmleaf','#d7bd7c',.8));
    k.parent=None;k.hide_render=True;c=cam(30);B.move(c,[(0,(2.75,-1.55,1.62),(-.05,-.50,1.22)),(1,(2.40,-1.45,1.60),(-.03,-.46,1.26))],1,n)
def s44(n):
    J.AIR.update(D=4200);world(n,site=(0,40,75,120),light=dict(az=230,elev=42),groves=dict(k=120,r0=150,r1=2000));O=J.tower(hall=True);J.paving(-55,55,-100,150);m=J.meru(0,640,7.6,B.ground('merum',('#1f3f78','#34609c','#6a93c4'),.006,.9,6.));f=at('s44',101.6);key(m,'location',[(1,(0,640,-760)),(at('s44',101.04),(0,640,-760)),(at('s44',103.2),(0,640,0)),(n,(0,640,0))]);y=-64
    crowdon(20,rnd(20,-24,24,-52,-20,3),n=n,kinds=('m0','m1','wom','wom2'),face=(0,0,30));folk('wom',(-.85,y,0),24,'look_up',(1,n),kw=dict(pitch=24,shade=False));folk('boy',(.0,y-.2,0),6,'look_up',(1,n),kw=dict(pitch=26));folk('ryot',(1.05,y+.1,0),-22,'look_up',(1,n),kw=dict(pitch=24,shade=False))
    c=cam(24);B.move(c,[(0,(.05,y-4.2,1.05),(0,y+30,11.2)),(1,(.0,y-5.2,1.1),(0,y+30,11.9))],1,n)
def s45(n):
    world(n,site=None,light=dict(az=222,elev=44),groves=dict(k=100,r0=150,r1=2200,wide=.6));J.paddy([(-12,0,-4.5,1.5),(0,12,-4.5,1.5),(-22,-1,2.2,26.2),(-.3,20.7,2.2,26.2)],.34,seed=3)
    def fn(p,i,n,T_):
        u=.5+.5*math.sin(i*.26);k=1-S01((i-n*.55)/12);lean(p,58*k,.22*k,.12*k)
        for S,s in H.SD:reach(p,S,V((s*.13,-.42,.36+.20*u*(s>0)+.12*(1-u)*(s<0))) if k>.5 else V((s*.2,-.30,.98)),(0,-.3,.9),(0,-.6,-.75),.5)
        p.look(V((0,-1.6,1.3-.5*k)),.8);p.face(0,0,0,3,4)
    folk('wom',(-.55,-.2,.0),14,fn=fn,f=(1,n));folk('ryot',(1.0,.7,0),-20,'stand',(1,n));c=cam(26);B.move(c,[(0,(.2,-3.9,1.6),(.1,4,1.22)),(1,(.15,-4.3,1.7),(.1,4,1.32))],1,n)
def cheer(p,i,n,T_,ph=0.,f0=0):
    k=S01((i-f0)/9);b=.05*math.sin(i*.45+ph)
    for S,s in H.SD:h_=V((s*.26,-.1,.86)).lerp(V((s*(.36+b*.3),-.14,1.84+b)),k);reach(p,S,h_,(-s*.2,-.4,.9),(s*.3*k,-.2,2*k-1),.12)
    p.look(V((0,-2,1.75)),.8);p.face(0,0,0,9*k,5)
def x35(n):raise SystemExit('dropped by cutdown.py: never built')
x36=x37=x35
def s46(n):
    world(n,site=(0,40,75,130),light=dict(az=222,elev=44),groves=dict(k=130,r0=140,r1=2400,clear=((0,0,45),)));J.paddy([(-30,-4.2,-92,-74),(4.2,30,-92,-74)],.45,seed=3);O=J.tower();turn(O,20);y=-88;J.litter(0,y-2,12,60,clear=((0,y-4,1.),));ks=J.MEN
    for i,(x,d,k) in enumerate(((-1.15,0,'m0'),(-.35,.75,'m1'),(.42,.05,'m2'),(1.22,.65,'wom'),(-1.75,1.3,'m4'),(1.9,1.6,'m3'))):folk(k,(x,y+d,0),-x*14,fn=(lambda ph,f0:lambda p,i,n,T_:cheer(p,i,n,T_,ph,f0))(i*1.3,i*2),f=(1,n))
    crowdon(34,rnd(34,-24,24,-66,-20,4),n=n,kinds=('m0','m1','wom','wom2','m4'),face=(0,-90,0));a=at('s46',108.7);I.keyval(J.gold(),'shine',[(1,.05),(a,.05),(a+8,1.3),(a+20,.35),(n+1,.35)])
    c=cam(24);B.move(c,[(0,(.05,y-3.9,1.45),(0,y+20,4.4)),(.30,(.05,y-4.6,1.4),(0,y+30,8.2)),(.80,(-.5,y-7.6,2.0),(0,y+30,8.6)),(1,(-.6,y-8.2,2.1),(0,y+30,8.8))],1,n)
if __name__=='__main__':
    a=B.args();mode=a[0]
    for s in a[1:]:
        t=time.time();B.reset(3);n=N(s) if s in F else 60
        try:
            globals()[s](n);J.air();B.setup((8 if mode=='draft' else 16) if mode!='film' else 12,blur=mode=='film')
            if mode!='film':
                for i,k in enumerate((.12,.92)):t1=time.time();B.still(f't-{s}-{i}',max(1,int(n*k)),25 if mode=='draft' else 45);print('FRAME',s,round(time.time()-t1,1),'s',flush=True)
            else:B.film(DIR+'/'+s,1,n)
            print('SHOT',s,n,'frames',round(time.time()-t,1),'s',flush=True)
        except Exception as e:
            import traceback;traceback.print_exc();print('FAILED',s,e,flush=True)
