"""Kolar Gold Fields: one candle goes three kilometres down into hot rock. python3 kolar_film.py -- draft|still|film <shot> [<shot> ...]   (or Blender -b --factory-startup -P kolar_film.py -- ...)
Shot times are raw narration seconds (episodes/karnataka-02-kolar/words.txt); the film runs at TEMPO. draft s05@12,30 = only those frames. The camera is built into every shot: no camera-kolar.json.

CAMERA PLAN      sec  size            height        direction      move                                what changes
s01  hook        4.4  wide            eye, high     from left      LONG TAKE, long fall with the cage  he steps in; rock turns brown to orange
s02  heat        2.7  close-up (1)    eye           right to front profile, arc close                  sweat runs, he looks at the wall
s03  burst       2.2  insert          low           left to right  Dutch tilt, FROZEN moment           a crack runs, stones hang in the air
s04  3 km        3.4  EXTREME WIDE    high to far   back           pull out down the slice             shaft and tunnels light up to the bottom
s05  K G F       3.0  full            ground        left to right  HALF CIRCLE (orbit right)           wheels start, miners walk in
s06  gold        1.4  EXTREME CLOSE 1 eye           from right     push in, shallow focus              gold lights up as the flame passes
s07  sheet       2.2  medium wide     high          right to left  pedestal down beside the sheet      the white sheet goes down into the heat
s08  cage        1.8  wide            BIRD'S EYE    turning        straight down, slow turn            three get in, the cage drops
s09  cage comes  1.5  close           WORM'S EYE    straight up    fixed, the cage grows               grating and candles fill the frame
s10  wheel       2.9  full            low to middle right          pedestal up                         wheel winds, three storeys are drawn beside it
s11  tunnels     1.4  wide            eye           forward        FLY THROUGH                         men and lamps pass
s12  map         2.1  aerial          top           turning back   spiral up, scale jump               tunnels straighten into Delhi to Mumbai
s13  poles       1.8  wide            low           right to left  PANORAMA                            poles stand up, the wire reaches the mine
s14  waterfall   1.8  wide            middle        down, right    tilt down                           water, pipe, then the spark leaves
s15  motor       1.6  full            ground        left to right  tracking right                      motor wakes, belt turns the wheel
s16  candle      2.6  medium to close eye           forward        RACK FOCUS, dolly in                from copper to the hand with the candle
s17  deepest     1.9  group           low           left to right  tracking right past the rocks       three men at work in the heat
s18  tea         1.5  EXTREME CLOSE 2 eye           from left      push in                             steam; a palm nears the wall and draws back
s19  shock       3.4  wide            from deep up  up             LONG RISE, one take through rock    burst, ring of light, cups rattle above
s20  3,400       3.5  high wide       high          right to left  very slow tracking left             candles go out one by one, one stays
s21  they came   2.6  full to wide    ground to high back          CRANE UP                            families walk; huts and tower appear
s22  faces       2.3  two-shot, CU(2) eye           backwards      LEADING IN FRONT                    worry turns to a small smile
s23  saying      2.5  group           eye           right to left  arc close while falling             one starts, the others join in
s24  money       1.7  POINT OF VIEW   up, then down   up             long rise, his own eyes look down     dark to daylight, a silver coin on the palm
s25  fan         2.1  full            low           left to right  Dutch, dolly in                     blades start, air goes orange to teal
s26  breath      2.3  CLOSE-UP (3)    eye           left to right  arc close                           rock stays hot; the air and his face turn cool
s27  cooling     2.8  medium          eye           left to right  tracking right along the pipe       frost grows, air turns cold
s28  cold down   1.5  extreme wide    level         down           one straight drop                   blue at the top, pale, then warm again
s29  one tonne   2.1  wide            high          left to right  high drift                          a tonne of rock becomes powder
s30  15 grams    2.0  EXTREME CLOSE 3 high          down           crane down on the palm              a 9 mm cube drops into the hand
s31  cost        1.9  insert          eye           left to right  arc                                 gold shrinks, coins pile up, beam tips
s32  closed      2.6  wide            high to low   right to left  HALF CIRCLE (orbit left)            wheel stops, rust, grass, one sun sweep
s33  water       2.2  full            water level   up             pedestal up with the water          the tunnel fills round the empty cage
s34  flame       1.3  extreme close   eye           back           dolly out, shallow focus            from the flame to the face
s35  pinch       2.5  medium close    eye           left to right  slow track                          he pinches it out and tucks it away
s36  dark        3.8  full to far     eye to low    back           pull back, he walks on              hand on the wall, only an outline is left"""
import sys,os,math,random,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,kolar as Q
from lib import V
from kolar import *
TEMPO=1.17;FPS=24;DIR='kf-kolar'
T=[('s01',0),('s02',5.20),('s03',8.40),('s04',11.0),('s05',15.02),('s06',18.54),('s07',20.22),('s08',22.84),('s09',24.90),('s10',26.60),('s11',30.02),('s12',31.68),('s13',34.14),('s14',36.24),('s15',38.22),('s16',40.06),('s17',43.10),('s18',45.34),('s19',47.04),('s20',51.04),('s21',55.10),('s22',58.10),('s23',60.80),('s24',63.68),('s25',65.68),('s26',68.16),('s27',70.90),('s28',74.20),('s29',75.94),('s30',78.34),('s31',80.64),('s32',82.84),('s33',85.94),('s34',88.48),('s35',89.96),('s36',92.90),('end',97.3)]
F={a:(round(t/TEMPO*FPS),round(T[i+1][1]/TEMPO*FPS)) for i,(a,t) in enumerate(T[:-1])}
N_=lambda s:F[s][1]-F[s][0]
RAW=dict(T)
def at(s,raw):return max(1,min(N_(s),int((raw-RAW[s])/TEMPO*FPS)+1))          # frame inside shot s of a raw narration time
def bump(i,a,b,c,d):return S01((i-a)/max(1,b-a))*(1-S01((i-c)/max(1,d-c)))
def doll(z0,z1,levels,x=8.,st=.16,mat=None,hw=1.36,seed=0,top=.0):
    """the shaft cut open. levels=[(floor z, x from, x to)]"""
    def op(X,Z):
        o=(np.abs(X)<hw)&(Z<top+.01)
        for zf,a,b in levels:o=o|((X>a)&(X<b)&(Z>zf+.01)&(Z<zf+2.45))
        return o
    return cutwall(-x,x,z0,z1,st,op,2.7,mat,seed=seed)
def s01(n):
    """one long take: he steps into the cage with a candle, and we fall with him"""
    lg=sky(46,222,4.6,.62,rot=.3);zb=-60.0;LV=[(-14.08,-9,0),(-30.08,0,9),(-45.12,-9,0),(zb,-9,9)]
    mt=rockm('rk',zg=(-16.,-58.),e=.9);doll(-65.92,0.,LV,mat=mt);surf(near=(-16,16,0,26),front=0.,hole=(-1.36,1.36,-1,2.75));deco(lambda x,y:not(abs(x)<4.2 and y<9) and not(abs(x)<7 and 12<y<52),2,ymin=1.,bush=40,tree=18);w=headframe();shed(0,45,11,14,7);huts([(-13,24,12),(-19,31,8),(14,27,-14),(21,34,-10)])
    f0=32;G=lambda i:S01((i-f0)/(n-f0-2.));z=lambda i:zb*G(i);c=cage(rope=68)
    for i in range(1,n+1):key(c,i,loc=(0,1.35,z(i)))
    for g in range(1,n+1,3):k=G(g);lg.data.energy=4.6*(1-S01(k/.16))+.25;lg.data.keyframe_insert('energy',frame=g)
    keyval(bpy.context.scene.world,'fill',[(1,.62),(f0+8,.62),(f0+24,.42),(n+1,.42)])
    for o in w:turn(o,n,lambda i:-z(i)/1.9)
    P=person('k1');cd=candle(P,n,h=.20,r=.016,e=13,fh=.085);hd=carry_(P,cd,at=(-.20,-.34,.04))
    def fw(p,i):hd(p,i);p.hang('L',8,2+12*math.sin(i*.24),20);p.set('neck',Rz(10));p.face(0,4,-4)
    walk(P,f0-3,[(-1.95,1.95,0),(-.8,1.92,0),(-.12,1.72,0),(-.02,1.02,0)],fw)
    def fs(p,i,m,t):
        j=i+f0-3;k=S01((i-6)/20);hd(p,j,(.03*k,-.02*k,.05*k));p.hang('L',9,4,18);p.look(V((-.10,-1.3,1.25-.25*k)),.7);p.face(0,0,-6,0,3)
    act(P,f0-2,n,fs,.35);expr(P,[(1,.2),(n,.35)])
    for i in range(f0-2,n+1):P.root.location.z=z(i);P.root.keyframe_insert('location',index=2,frame=i)
    k=0
    for zf,xs in((-14.08,(-2.15,)),(-30.08,(2.1,)),(-45.12,(-2.15,)),(zb,(-2.1,2.1))):
        for x in xs:
            k+=1;q=person('k%d'%(2+k%4));q.root.location=(x,1.15,zf+.12);q.root.rotation_euler.z=math.radians(-62 if x<0 else 62);H.chisel_wall(q,1,n) if k%2 else None;fl=flameobj(.075,n,k,3.2);fl.location=(x*1.3,1.2,zf+.95);rk=inst(B.stones(3,5,mt,.5)[k%3],(x*1.3,1.3,zf+.45),40*k,1.);lamp((x*1.25,.7,zf+1.4),70)
            if not k%2:cc=candle(q,n,e=6,seed=k+3);h2=carry_(q,cc);act(q,1,n,lambda p,i,m,t,h2=h2:(h2(p,i),p.hang('L'),p.look(V((0,-1.5,1.9)),.4)),.5)
    lamp((0,-3.,zb+2.),200,(1,.55,.25),.6);c_=B.cam(30);c_.data.clip_end=20000
    for i in range(1,n+1):
        k=S01((i+4)/(n*.66));p=V(mixv((1.47,-6.1,1.20),(-1.0,-5.9,1.75),k))+V((0,0,z(i)));t=V(mixv((-.25,1.2,.62),(0,1.2,.92),k))+V((0,0,z(i)-.7*math.sin(math.pi*G(i))));B.look(c_,p,t);[c_.keyframe_insert(a,frame=i) for a in('location','rotation_quaternion')]
# ================= the heat and the crack =================
def hotface(n,heat=1.,seed=3,x=3.,z1=3.6,**k):
    """a rock wall that fills the picture, its face near y=0"""
    m=rockm('rk',heat,sc=1.6,**k);X,Y=np.meshgrid(np.linspace(-x,x,90),np.linspace(-4.5,.9,70));fastmesh('flo',np.stack([X,Y,.05*fb(X*1.3,Y*1.3,o=4,s=8)+.5*S(Y,-.2,.9)-.02],-1).reshape(-1,3),gridf(90,70),m);return cutwall(-x,x,-.1,z1,.07,lambda X,Z:X>1e9,1.,m,relief=.30,seed=seed)
def s02(n):
    cave((.80,.58,.44),.60,('#a8481c',14.,.9),'#7a2c12');w=hotface(n,.62,x=9.,z1=4.6);w.location.y=1.1;P=person('k1');P.root.rotation_euler.z=math.radians(24);cd=candle(P,n,e=7,seed=2);hd=carry_(P,cd,at=(-.20,-.33,.10))
    def fn(p,i,m,t):
        k=S01((i-n*.45)/14);hd(p,i);p.hang('L');p.set('neck',Rz(16*k),Rx(4-8*k));p.set('head',Rz(18*k),Rx(5-9*k));p.add('chest',Rx(1.2*math.sin(i*.28)));p.face(.25*(1-k),14*k,-6+12*k,4+2*math.sin(i*.28),4+4*k)
    act(P,1,n,fn,.3);expr(P,[(1,.5),(n,.9)],'worry');beads(P,n,[(.030,.152,.128,-8),(-.022,.155,.130,6),(.060,.140,.062,2),(.066,.100,.030,12),(.008,.158,.132,20),(-.060,.140,.060,-4),(.046,.155,.100,26)])
    lamp((-1.1,-.6,1.2),20,(1,.42,.16),.3);lamp((1.3,.35,2.1),60,(.45,.80,1.),.3);c=headpt(P,1).translation;shoot(n,lambda u:(mixv((.98,-.38,1.60),(.34,-.90,1.62),u),mixv((.0,-.05,1.54),(.0,-.02,1.56),u),56))
def s03(n):
    cave((.80,.58,.44),.60,('#a8481c',16.,.9),'#7a2c12');hotface(n,.66,seed=6);f=int(n*.40);cr=NS.glow('crk','#ffa63a',1.7);dk=NS.glow('crd','#1c0a06',0.);r=random.Random(4);p=[(-1.25,-.34,.35)]
    while p[-1][0]<.28:x,y,z=p[-1];p.append((x+r.uniform(.03,.08),-.33,z+r.uniform(-.05,.12)))
    hit=V(p[-1]);dg=bpy.context.evaluated_depsgraph_get()
    def on(q):ok,h_,*_=bpy.context.scene.ray_cast(dg,V((q[0],-2,q[2])),V((0,1,0)));return (q[0],h_.y-.004 if ok else -.3,q[2])
    bpy.context.view_layer.update();p=[on(q) for q in p];o=sweep('crack',p,[.005+.010*i/len(p) for i in range(len(p))],cr,6);keyval(cr,'front',[(1,.10),(f,o['len']+.05),(n+1,o['len']+.05)]);sweep('crackd',[(a,b+.012,c) for a,b,c in p],[.016+.022*i/len(p) for i in range(len(p))],dk,6);keyval(dk,'front',[(1,.16),(f,o['len']+.08),(n+1,o['len']+.08)])
    for i,(a,b) in enumerate(((3,.5),(6,-.6),(9,.7))):
        if a<len(p)-1:q=[p[a]];[q.append((q[-1][0]+r.uniform(.03,.07),0,q[-1][2]+b*r.uniform(.04,.12))) for _ in range(5)];q=[on(v) for v in q];c2=NS.glow('crk%d'%i,'#ffa63a',1.7);o2=sweep('crb',q,[.008,.007,.006,.004,.003,.001],c2,6);t0=1+f*(a+.5)/len(p);keyval(c2,'front',[(1,-.1),(int(t0),-.1),(int(t0)+8,.9),(n+1,.9)])
    tau=lambda i:-1 if i<f else .10*(1-math.exp(-(i-f)/3.))+.0011*(i-f)+.11*S01((i-f-22)/16.)
    hit=V(on(hit));burst(hit,n,tau,95,3.4,(-.1,-1,.28),1.0,(.02,.17),rockm('rkc',.10),seed=5,f0=f);D.dust(hit+V((0,-.1,-.1)),f-2,f+10,26,.20,3,'#e8a070',.06,(0,-.22),1.,(50,80))
    c=candle(None,n,e=10,seed=4);c.location=(-.95,-.75,.19);inst(B.stones(3,5,rockm(),.5)[1],(-.95,-.75,.0),20,.45);lamp((.3,-.9,1.1),16,(1,.55,.2),.1)
    shoot(n,lambda u:(mixv((-1.15,-2.15,.55),(1.35,-1.75,1.45),u),mixv((-.35,-.2,.72),(.20,-.35,.98),u),33,-13+15*u))
# ================= three kilometres =================
def s04(n):
    sky(38,18,4.4,.60,rot=.5,D_=90000.);bigcut();m=netmat('net1','#ff9c14',1.5);network(m);keyval(m,'front',[(1,20),(int(n*.10),60),(int(n*.80),3150),(n+1,3700)])
    def cam(u):
        d=190*(3350/190)**u;k=(d-190)/(3350-190);return (70*(1-k)-250*k,-d,95*(1-k)-1330*k),(0,0,8*(1-k)-1420*k),29
    shoot(n,cam,far=60000,clip=1.)
# ================= K G F =================
def yard(n,age=0.,s_=None,men=True):
    s_ or sky(34,238,5.0,.60,rot=.2);surf(near=(-34,34,-34,40),fine=.35);deco(lambda x,y:math.hypot(x,y-3)>19 and not(abs(x)<8 and 0<y<60),4,bush=60,tree=34,tuft=230,stone=420,small=lambda x,y:math.hypot(x,y-2.7)>4.6);w=headframe(age=age);B.mesh('coll',*B.box(0,2.7,-.02,5.6,5.4,.10),B.ground('coll',('#6a5346','#94786a','#bda392'),.8,.5,.04));shed(0,46,11,14,7);huts([(-26,8,70),(-27,17,80),(-25,27,100),(28,6,-80),(29,15,-90),(27,26,-70),(-16,40,20),(17,42,-20)]);return w
def s05(n):
    w=yard(n)
    for j,o in enumerate(w):turn(o,n,lambda i:(i*i*.0011 if i<40 else 1.76+.088*(i-40))*(1 if j else -1))
    c=cage(rope=20);c.location=(0,1.6,.1);r=random.Random(3)
    for j,(kd,a,b) in enumerate((('k2',(-2.6,-6.4),(-1.0,-2.6)),('k1',(-.9,-7.6),(-.1,-3.4)),('k3',(1.3,-6.2),(.5,-2.0)),('k4',(3.0,-7.4),(1.5,-3.8)),('k5',(-4.2,-8.2),(-2.2,-4.6)))):
        P=person(kd);walk(P,n,[(*a,0),(*b,0)],lambda p,i:p.face(0,0,0))
    def cam(u):a=math.radians(-62+122*u);R=12.6-1.2*u;return (math.sin(a)*R,2.2-math.cos(a)*R,1.15+.5*u),(0,2.2,9.3),20.5
    shoot(n,cam)
# ================= the thin sheet of gold =================
def quartz(name='qz',spark=1.):
    """white quartz with small uneven flakes of gold, in clouds"""
    s=Sh(name);p=s.pos();x,y,z=s.xyz(p);a=s.noise(p,5.,6,.6);b=s.noise(p,38,4,.6);f1=s.noise(p,62,3,.7,.6);f2=s.noise(p,23,3,.65,.8);cl=s.noise(p,3.4,3,.6);g=((f1*.55+f2*.45)+(cl-.5)*.55).ss(.552,.570);sw=s.val('sweep',-9.);li=(sw-z).ss(-.02,.25);c=s.mix(g,s.ramp(a*.6+b*.4,(.34,'#a3968a'),(.5,'#ded3c4'),(.66,'#fffaf0')),'#ffb01a');s.set(Base_Color=c,Metallic=g*.9,Roughness=.34,Emission_Color=s.mix(g,B.rgb('#fff0dc'),B.rgb('#ff8a00')),Emission_Strength=li*(g*.42+.03)*spark);s.bump(b*.6+a*.5+g*.5,.7,.02);return s.done()
def s06(n):
    cave((.66,.60,.60),.60,('#3a2a26',12.,.8),'#2a1c1a');mt=rockm('rk',.12,sc=1.6,cols=('#2c322f','#4f5a55','#829089'));o=cutwall(-1.6,1.6,0,3.0,.05,lambda X,Z:X>1e9,1.,mt,relief=.22,seed=8);q=quartz();X,Z=np.meshgrid(np.linspace(-1,1,60),np.linspace(0,3,180));cx=.25-.30*(Z-1.5)+.05*np.sin(Z*5);w=.17+.05*fb(Z*2.1,Z*0,o=3);bpy.context.view_layer.update();Y=.22*fb((cx+X*w)*.4,Z*.4,o=3,s=8)+.05*fb((cx+X*w)*2.2,Z*2.2,o=4,s=17)-.055*(1-X**4)-.03*fb(X*3,Z*9,o=3,s=2);fastmesh('vein',np.stack([cx+X*w,Y,Z],-1).reshape(-1,3),gridf(60,180),q);keyval(q,'sweep',[(1,1.35),(n,2.6)])
    c=candle(None,n,e=3.2,seed=3)
    for i in range(1,n+1):u=glide((i-1)/(n-1));key(c,i,loc=(.16-.08*u,-.44,1.10+.34*u))
    for o in bpy.data.objects:
        if o.name.startswith('halo'):o.scale=(.6,)*3
    lamp((.5,-.9,1.9),9,(1,.80,.55),.1)
    shoot(n,lambda u:(mixv((.62,-1.15,1.28),(.24,-.98,1.60),u),mixv((.26,0,1.42),(.10,0,1.60),u),44),fst=2.8)
def s07(n):
    """a slice of rock: we ride down beside the white sheet, past the men who follow it"""
    cave((.76,.64,.58),.60,('#a8481c',60.,.85),'#8a3c1a');mt=rockm('rk',zg=(-10.,-28.),sc=.8,e=.7,cols=('#4a514d','#66706a','#87938c'));cx=lambda z:1.5+.20*z+.35*np.sin(np.asarray(z)*.35)+.16*np.sin(np.asarray(z)*.83)
    H_=[(-7.04,1),(-18.08,-1),(-29.12,1),(-40.16,-1),(-51.04,1)]
    def op(X,Z):
        o=X>1e9
        for zf,s in H_:c=float(cx(zf+1.1));o=o|((X>c-(2.4 if s<0 else 1.0))&(X<c+(2.4 if s>0 else 1.0))&(Z>zf+.01)&(Z<zf+2.45))
        return o
    cutwall(-16,10,-62,3,.16,op,1.9,mt,relief=.35,seed=6);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();sc=bpy.context.scene;zz=np.arange(-61,2.9,.13);nu=15;v=[]
    for z in zz:
        w=.52+.14*math.sin(z*.9)+.08*math.sin(z*2.3)
        for u in np.linspace(-1,1,nu):
            x=float(cx(z))+u*w+.05*math.sin(z*5+u*2);ok,hit,*_=sc.ray_cast(dg,V((x,-6,z)),V((0,1,0)));v.append((x,(hit.y if ok else 0)-.07*(1-u**4)+.01*abs(u)**8,z))
    q=quartz('qz',1.);fastmesh('sheet',v,gridf(nu,len(zz)),q);keyval(q,'sweep',[(1,9.),(n,9.)]);k=0
    for zf,s in H_:
        c=float(cx(zf+1.1));k+=1;P=person('k%d'%(2+k%4));P.root.location=(c+s*1.05,1.05,zf+.12);P.root.rotation_euler.z=math.radians(150-s*28);H.chisel_wall(P,1,n,(0,-.55,1.2),15);fl=flameobj(.07,n,k,2.4);fl.location=(c+s*1.9,.6,zf+.72);inst(B.stones(3,5,mt,.5)[k%3],(c+s*1.9,.7,zf+.25),40*k,.95);lamp((c+s*1.1,-.1,zf+1.9),70)
    z=lambda u:-4.5-24*u;ml=lamp((0,-4,0),420,(1,.88,.72),.5,shadow=False);[key(ml,i,loc=(float(cx(z(glide((i-1)/(n-1)))))+.5,-4.2,z(glide((i-1)/(n-1)))-.5)) for i in range(1,n+1)]
    shoot(n,lambda u:((float(cx(z(u)))+2.1-3.2*u,-6.3-.6*math.sin(math.pi*u),z(u)+2.6),(float(cx(z(u)-2))-.1,.3,z(u)-2.2),28,-9+15*u))
# ================= the iron cage =================
def topside(n,**k):
    surf(near=(-18,18,-16,20),fine=.2,hole=(-1.36,1.36,-.02,2.75));deco(lambda x,y:math.hypot(x,y-1.3)>5.5 and not(abs(x)<8 and 10<y<60),5,bush=30,tree=12,tuft=70);c=B.ground('coll',('#6a5346','#94786a','#bda392'),.8,.5,.04);k_=K()
    for a in((-2.05,1.36,1.38,2.78),(2.05,1.36,1.38,2.78),(0,-.70,5.48,1.36),(0,3.42,5.48,1.36)):k_.add(B.box(a[0],a[1],-.25,a[2],a[3],.33),c)
    k_.build('collar')
def shaftbox(z0,z1,mt,hw=1.36,y0=0.,y1=2.72,st=.3):
    """the shaft with all four walls"""
    U=np.array([(-hw,y0),(hw,y0),(hw,y1),(-hw,y1),(-hw,y0)],float);P=[]
    for a,b in zip(U,U[1:]):m=int(np.hypot(*(b-a))/st);P+=[a+(b-a)*t/m for t in range(m)]
    P=np.array(P);zz=np.arange(z0,z1+st,st);A,Z=np.meshgrid(np.arange(len(P)),zz);c=np.array([0,(y0+y1)/2]);d=P-c;d/=np.linalg.norm(d,axis=1)[:,None];k=.10+.13*fb(P[A][...,0]*1.1,P[A][...,1]*1.1,Z*1.1,o=4,s=3)*S(z1-Z,.2,1.5);X=P[A][...,0]+d[A][...,0]*k;Y=P[A][...,1]+d[A][...,1]*k;return fastmesh('sbox',np.stack([X,Y,np.minimum(Z,z1)],-1).reshape(-1,3),gridf(len(P),len(zz),True)[:,::-1],mt)
def s08(n):
    sky(58,215,5.0,.62);topside(n);mt=rockm('rk',zg=(-6.,-30.),e=1.1);shaftbox(-46,-.0,mt);lamp((0,1.35,-34),1500,(1,.5,.18),1.5);lamp((0,1.3,-14),160,(1,.55,.2),.8);f=int(n*.42);z=lambda i:-15.5*max(0,(i-f)/(n-f))**1.7;c=cage(rope=40);[key(c,i,loc=(0,1.36,z(i))) for i in range(1,n+1)]
    for s in(-1,1):sweep('gd',[(s*1.18,1.36,1),(s*1.18,1.36,-44)],.05,ironm(),8)
    for j,(kd,x,y,rz,ps) in enumerate((('k1',-.42,1.05,10,-1.9),('k3',.42,1.15,-16,-2.3),('k2',.0,1.75,4,-2.9))):
        P=person(kd);cd=candle(P,n,e=8,seed=j);h_=carry_(P,cd,at=(-.14,-.36,-.02));m=int(f*(.72+.1*j));walk(P,m,[(x*1.3,ps,0),(x,y-.5,0),(x,y,0)],lambda p,i,h_=h_:(h_(p,i),p.hang('L',8,2+12*math.sin(i*.24),20)));act(P,m+1,n,lambda p,i,mm,t,h_=h_,m=m:(h_(p,i+m),p.hang('L'),p.set('head',Rx(-4))),.3)
        for i in range(m+1,n+1):P.root.location.z=z(i);P.root.keyframe_insert('location',index=2,frame=i)
    P=person('op');P.root.location=(2.6,.1,.0);P.root.rotation_euler.z=math.radians(-70);act(P,1,n,lambda p,i,m,t:(p.hang('L'),grip(p,'R',V((-.22,-.42,1.02+.14*S01((i-f+8)/8))),.6),p.look(V((-.9,-1.6,.4)),.8)),.4);k=K();k.add(B.tube((0,0,0),(0,0,1.1),.03,.025,8),ironm());k.add(B.ball(0,0,1.12,.05,n=12,m=8),PL('knob','#c23a26',.35));o=k.build('lv');o.location=(2.12,.28,.0)
    shoot(n,lambda u:((.42-.1*u,.55+.3*u,8.0-2.6*u),(.0,1.15+.1*u,-3),27,-9+22*u))
def s09(n):
    sky(52,215,5.0,.66);mt=rockm('rk',zg=(5.,-5.),sc=1.2,e=.8);keyval(bpy.context.scene.world,'fill',[(1,.55)]);shaftbox(-1.6,25.,mt);B.mesh('fl',*B.box(0,1.36,-1.7,4,4,.1),mt);w=headframe(22.,2.9,2.7);[o.__setattr__('location',o.location+V((0,0,25))) for o in bpy.data.objects if o.name.startswith(('tower','axle','sheave','rp'))];c=cage(rope=46);z=lambda i:1.15+17*(1-S01((i+3)/(n*1.03)))
    [key(c,i,loc=(0,1.36,z(i))) for i in range(1,n+1)];bpy.data.objects['cage'].data.materials[0]
    for o in w:turn(o,n,lambda i:-i*.12)
    for s in(-1,1):sweep('gd',[(s*1.22,1.36,25),(s*1.22,1.36,-1)],.05,ironm(),8)
    for j,(kd,x,y,rz) in enumerate((('k1',-.38,.58,-8),('k2',.42,.62,14),('k4',.02,.74,0))):
        P=person(kd);P.root.location=(x,y,0);P.root.rotation_euler.z=math.radians(rz);cd=candle(P,n,e=30,fh=.085,r=.016,seed=j);h_=carry_(P,cd,at=(-.12,-.30,.03+.03*j));act(P,1,n,lambda p,i,m,t,h_=h_:(h_(p,i),p.hang('L',12,8,30),p.look(V((0,-1.1,-.2)),.9),p.face(0,0,-8,0,4)),.3)
        for i in range(1,n+1):P.root.location.z=z(i);P.root.keyframe_insert('location',index=2,frame=i)
    for h_ in(5,12,20):lamp((0,-.0+1.36,h_),120,(1,.66,.40),.6)
    shoot(n,lambda u:((.30-.35*u,.75+.25*u,-1.15),(.03,1.42,7),22,10-22*u))
# ================= the wheel =================
def wheelhall(n,spin,az=205):
    q=sky(40,az,5.2,.60,rot=.1);hall();w=winder();w.location=(0,0,5.75);turn(w,n,spin);rp=PL('ropew','#3a3a38',.45,.7)
    for x in(-.35,.35):B.mesh('rpe',*B.tube((x,-5.05 if x<0 else 5.05,5.75),(x,-5.05 if x<0 else 5.05,14),.05,.05,8),rp) if 0 else None
    a=V((-.3,1.0,5.75+5.0));B.mesh('rpe',*B.tube(tuple(a),(-.3,26,18),.055,.055,8),rp);return w
def s10(n):
    wheelhall(n,lambda i:-i*.042,205);o,Lv=platform(3.3,-4.2,-62);P=person('op');P.root.location=(3.35,-4.3,1.1);P.root.rotation_euler.z=math.radians(-62);L=local(3.35,-4.3,1.1,-62,P.h);bpy.context.view_layer.update()
    for l,s in zip(Lv,(0,1)):
        for i in range(1,n+1,2):l.rotation_euler.x=.30-.55*S01((i-4-s*9)/14);l.keyframe_insert('rotation_euler',frame=i)
    def fn(p,i,m,t):
        for S_,l,s in(('R',Lv[0],0),('L',Lv[1],1)):a=.30-.55*S01((i-4-s*9)/14);q=l.matrix_basis.translation;g=o.matrix_world@(V(l.location)+V((0,-math.sin(a)*.60,math.cos(a)*.60)));fist(p,S_,L(g),.8,(1 if S_=='R' else -1,0,0),(0,-1,0))
        p.look(V((-1.,-1.,3.2)),.8);p.face(0,-4,8,0,3)
    act(P,1,n,fn,.4);fl=storeys(-3.25,-2.6,2.9);f=[at('s10',t) for t in(27.96,28.42,28.76)]
    for o_,g in zip(fl,f):k=[(1,.001),(g-1,.001),(g+9,1.)];[key(o_,a,sc=(1,1,b)) for a,b in k];bpy.context.view_layer.update()
    for i,o_ in enumerate(fl):
        me=o_.data;z0=i*3.5;me.transform(Matrix.Translation((0,0,-z0)));o_.location.z=z0
    shoot(n,lambda u:(mixv((6.3,-11.9,1.7),(4.5,-12.6,4.4),u),mixv((.9,-1.6,3.4),(.25,-1.2,5.6),u),24))
# ================= tunnels =================
def s11(n):
    cave((.66,.68,.74),.46,('#4f3c34',30.,.85),'#5a4034');bend=lambda y:2.6*np.sin(np.asarray(y)*.115)+.9*np.sin(np.asarray(y)*.25);mt=rockm('rk',.07,e=.9);bg=lambda y:.55*np.exp(-((y-13)/2.)**2)+.5*np.exp(-((y-26)/2.)**2);tunnel(-5,62,2.9,2.6,bend,mt,.16,.20,3,bulge=bg);r=random.Random(3);L=[]
    for y in np.arange(1.5,58,5.2):s=1 if int(y/5.2)%2 else -1;x=float(bend(y))+s*1.05;L.append((x,y,1.35))
    sparks(L,.045,3.2)
    for x,y,z in L[:8]:lamp((x*.9+.1*float(bend(y)),y-.3,z+.15),130,shadow=False)
    for j,(y,s,kd) in enumerate(((7.5,-1,'k3'),(13.2,1,'k2'),(19.5,-1,'k5'),(26,1,'k4'),(31,-1,'k1'))):
        x=float(bend(y))+s*.78;P=person(kd);P.root.location=(x,y,.02);P.root.rotation_euler.z=math.radians(s*84 if j%2==0 else -s*12)
        if j%2==0:P.root.rotation_euler.z=math.radians(s*100);H.chisel_wall(P,1,n,(0,-.48,1.25),14)
        else:cd=candle(P,n,e=10,seed=j);h_=carry_(P,cd);act(P,1,n,lambda p,i,m,t,h_=h_:(h_(p,i),p.hang('L'),p.look(V((0,-2,1.5)),.6)),.5)
    y=lambda u:-2.5+12.5*u
    shoot(n,lambda u:((float(bend(y(u)))*.92,y(u),1.42),(float(bend(y(u)+6.5)),y(u)+6.5,1.25),20,-7*math.cos((y(u))*.115)))
def s12(n):
    sky(56,215,4.4,.62,cloud=0.);ind=NS.india(.16);ind.data.materials[0]=B.ground('indr',('#6b2c18','#96482a','#bd6c42'),.9,.5,.02);m=B.ground('seam',('#0a4a66','#10688a','#1d87a4'),.5,.4,.02);B.mesh('sea',[(-60,-60,-.02),(60,-60,-.02),(60,60,-.02),(-60,60,-.02)],[(0,1,2,3)],m);d,b,kg=V((*NS.mpt(77.21,28.61),.20)),V((*NS.mpt(72.88,19.08),.20)),V((*NS.mpt(78.27,12.95),.20));r=random.Random(7);M_=64;gl=PL('tln','#ff9200',.4,emit=.9);gl.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.10,.05,0,1);gl['air']=1;sg=B._hide(B.mesh('sg',*B.tube((0,0,-.5),(0,0,.5),.024,.024,8),gl,True));kn=B._hide(B.mesh('kn',*B.ball(0,0,0,.026,n=10,m=8),gl,True));R_=[]
    for a in range(8):                                            # the tangle of tunnels at Kolar
        p=kg+V((0,0,.02));th=a*TAU/8+.3
        for j in range(M_//8):th+=r.uniform(-.5,.5);q=p+V((math.cos(th),math.sin(th),0))*.082;R_.append((p.copy(),q.copy()));p=q
    f1,f2=int(n*.20),int(n*.80)
    for j in range(M_):
        o=B.link(bpy.data.objects.new('t',sg.data));e=B.link(bpy.data.objects.new('t',kn.data));o.rotation_mode='QUATERNION';o.visible_shadow=e.visible_shadow=False;a0,b0=R_[j];k=(j//8)+(j%8)*8;a1,b1=d.lerp(b,k/M_),d.lerp(b,(k+1)/M_);s=f1+(f2-f1-13)*k/M_
        for i in range(1,n+1,1):
            u=S01((i-s)/13.);up=V((0,0,.75*math.sin(math.pi*u)));p,q=a0.lerp(a1,u)+up,b0.lerp(b1,u)+up*.9;v=q-p;g=min(1,max(.001,(i+6-(j%8)*.9)/5.));o.location=(p+q)/2;o.rotation_quaternion=v.to_track_quat('Z','Y');o.scale=(g*(1+.7*u),g*(1+.7*u),v.length*g);e.location=q;e.scale=(g*(1+.7*u),)*3
            for a in('location','rotation_quaternion','scale'):o.keyframe_insert(a,frame=i)
            e.keyframe_insert('location',frame=i);e.keyframe_insert('scale',frame=i)
    for p,f in((d,f2-26),(b,f2)):
        q=B.mesh('pin',*B.lathe(0,0,[(.001,.0),(.10,.02),(.10,.05),(.001,.07)],30),PL('pinm','#c23a26',.4,emit=.35),True);q.location=(p.x,p.y,.17);key(q,1,sc=.001);key(q,f-1,sc=.001);key(q,f+6,sc=1.25);key(q,f+10,sc=1.)
    shoot(n,lambda u:(mixv((kg.x+.35,kg.y-1.5,1.55),(.25,-2.3,8.8),u),mixv((kg.x,kg.y+.15,.1),(.14,.30,0),u),32,16-20*u))
# ================= electricity from a waterfall =================
def s13(n):
    sky(40,232,5.0,.62,rot=.7);surf(near=(-40,40,-20,60),fine=.5,rough=.8);px=lambda y:8.2-.50*y;ys=[1.5,12,24,37,50];deco(lambda x,y:abs(x-px(y))>3. and not(y>-12 and y<70 and -50<math.degrees(math.atan2(x-.5,y+9.5))<14) and math.hypot(x-.5,y+9.5)>9,9,bush=90,tree=40,small=lambda x,y:abs(x-px(y))>1.);headframe(x=-25,y=54,cy=2.7);shed(-29,98,11,14,7);huts([(-34,50,30),(-37,60,20),(-12,70,-10),(-5,76,-10),(3,80,0)]);pr=B._hide(pole());P_=[];g=NS.glow('spk','#ffd24a',3.)
    for j,y in enumerate(ys):
        x=px(y);o=inst(pr,(x,y,h(x,y)),18+3*j);f=2+j*n*.085;P_.append((V((x,y,h(x,y))),math.radians(18+3*j)))
        for i in range(1,n+1,1):u=S01((i-f)/11);o.rotation_euler.x=math.radians(-86*(1-u)+(4*math.sin((i-f-11)*.5)*math.exp(-(i-f-11)/5.) if i>f+11 else 0));o.keyframe_insert('rotation_euler',frame=i)
    for s in(-.85,.85):
        pts=[]
        for (p,a),(q,c) in zip(P_,P_[1:]):
            A=p+V((math.cos(a)*s,math.sin(a)*s,8.35));C=q+V((math.cos(c)*s,math.sin(c)*s,8.35));pts+=[A.lerp(C,t)-V((0,0,1.1*4*t*(1-t))) for t in np.linspace(0,1,14)[:-1]]
        w=PL('wire2','#3a3230',.5,.5);wm=NS.glow('wgr','#3a3230',.0);o=sweep('w',pts,.035,wm,6);o2=sweep('ws',pts,.055,g,6);L=o['len'];keyval(wm,'front',[(1,-1),(int(n*.18),0),(int(n*.72),L),(n+1,L)]);keyval(g,'front',[(1,-1),(int(n*.52),-1),(n,L*1.02)])
    wm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=B.rgb('#3a3230')
    ang0=lambda i:math.radians(-86*(1-S01((i-2)/11)))
    for j,(kd,x,y,rz) in enumerate((('f2',4.9,-2.9,205),('k3',6.6,-3.4,190))):P=person(kd);P.root.location=(x,y,h(x,y));P.root.rotation_euler.z=math.radians(rz);act(P,1,n,lambda p,i,m,t:(grip(p,'L',V((.12,-.30,1.45)),.6),grip(p,'R',V((-.10,-.30,1.30)),.6),lean(p,-9),grip(p,'L',V((.10,-.42,1.42)),.7),grip(p,'R',V((-.06,-.30,1.24)),.7),p.look(V((0,-1.5,1.2+1.6*S01(i/12))),.8)),.3);D.rod(lambda f,x=x,y=y,rz=rz:(x+math.sin(math.radians(rz))*.42,y-math.cos(math.radians(rz))*.42,1.40),lambda f:(lambda a:P_[0][0]+Matrix.Rotation(P_[0][1],3,'Z')@V((0,-math.sin(a)*7.2,math.cos(a)*7.2)))(PR.evaluate(f) if 0 else ang0(f)),n,.014)
    def cam(u):a=math.radians(34-54*u);c=V((.5,-9.5,1.9));return tuple(c),(c.x+math.sin(a)*20,c.y+math.cos(a)*20,c.z+4.2-.4*u),25
    shoot(n,cam)
def s14(n):
    sky(46,205,5.0,.64,rot=.9,cloud=.7);X,Z=np.meshgrid(np.arange(-46,46.1,.6),np.arange(-3,26.1,.6));st=lambda z:np.floor(z/5.2)*5.2;edge=12+3*np.sin(X*.16)+2*np.sin(X*.37+1);Y=edge-(26-Z)*.16-1.6*fb(X*.16,st(Z)*.3,o=4,s=3)-.9*fb(X*.5,Z*.35,o=4,s=5);ck=B.ground('falr',('#4a3c38','#806c62','#b59c8c'),.5,.9,.15,streak=.5);fastmesh('cliff',np.stack([X,Y,Z],-1).reshape(-1,3),gridf(X.shape[1],X.shape[0]),ck)
    X2,Y2=np.meshgrid(np.arange(-46,46.1,1.),np.arange(9,120,1.5));Zt=np.where(Y2<12+3*np.sin(X2*.16)+2*np.sin(X2*.37+1)+.6,25.2,25.9)+.5*fb(X2*.1,Y2*.1,o=4,s=6);fastmesh('plat',np.stack([X2,Y2,Zt],-1).reshape(-1,3),gridf(X2.shape[1],X2.shape[0]),B.ground('gr2',('#3e5a24','#6d8a34','#a8ae58'),.3,.7,.1));yc=lambda x,z:float(12+3*np.sin(x*.16)+2*np.sin(x*.37+1)-(26-z)*.16-1.6*fb(np.array(x*.16),np.array(math.floor(z/5.2)*5.2*.3),o=4,s=3))
    M_=D.flowmat('fall',.42,.9,('#6fb4cc','#c8e6ee','#ffffff'),emit=.12,soft=1.);
    for x,w in((-13,5.2),(-6.5,3.6),(-1.6,4.6),(3.8,2.8),(8.2,3.8),(-20,4)):
        zz=np.concatenate([[26.35,26.3,26.15],np.arange(25.6,-.9,-.45)]);nu=17;rw=[];ya=np.array([yc(x,26)+5,yc(x,26)+1.]+[yc(x,z)-.5-1.3*(26-z)/26 for z in zz[2:]]);ya[3:-3]=np.convolve(ya,np.ones(7)/7,'valid');U,_=np.meshgrid(np.linspace(-1,1,nu),zz);ln=np.r_[0,np.cumsum(np.hypot(np.diff(ya),np.diff(zz)))];W=w*(1+.30*(26-zz)/26+.10*np.sin(zz*.9+x))
        fastmesh('f',np.stack([x+U*W[:,None]*.5+.25*np.sin(zz*.5+x)[:,None],ya[:,None]-.35*(1-U**2)+.12*fb(U*3+x,zz[:,None]*.35+0*U,o=3),zz[:,None]+0*U],-1).reshape(-1,3),gridf(nu,len(zz))[:,::-1],M_,True,dict(u=np.repeat(ln,nu),v=np.tile(np.linspace(-1,1,nu),len(zz))))
    D.run(M_,n,11.);w_,wm=waterpl(-60,60,-40,12,-.6,'fpool',('#0d5a6c','#2a93a4','#a6dfe2'));D.run(wm,n,2.)
    for x in(-18,-9,-2,6):I.mist(x,7.2,-.4,2.6,8,1,n,1.3,.13,seed=int(x+30))
    k=K();pm=ironm('penst',('#7a2f20','#a8482c'),.05);pts=D.smooth([(15,14,26),(14.5,7.5,24),(13.0,1.,11),(11.6,-3.5,2.2),(10.6,-6.4,1.1)],10);sweep('pipe',pts,.75,pm,22);sh=shed(8.2,-8.6,5.5,7.5,3.1,-16,'ph');B.mesh('isl',*B.lathe(8.5,-7.5,[(7.2,-1.2),(6.6,-.1),(.01,.0)],40),B.ground('gr2',('#3e5a24','#6d8a34','#a8ae58'),.3,.7,.1),True)
    M.leafcols(1);r=random.Random(4);B.scatter(B.trees(4,5),[(r.uniform(-44,44),r.uniform(18,70),25.6) for _ in range(120)]+[(15.5,-3,0),(13.4,-10.5,0)],'ft',.9,1.5,4);B.scatter(B.stones(5,9,ck,.5),[(r.uniform(-24,8),r.uniform(-2,7),-.5) for _ in range(60)],'fs',.8,3.4,5)
    pl=pole(7.);pl.location=(4.6,-11.2,-.2);pl.rotation_euler.z=math.radians(40);g=NS.glow('spk','#ffd24a',3.2)
    for s in(-.85,.85):
        q=V((4.6+s*.766,-11.2+s*.643,6.65));p=[V((7.,-9.,3.4)).lerp(q,t)-V((0,0,.5*4*t*(1-t))) for t in np.linspace(0,1,12)]+[q.lerp(V((-16,-19,9.)),t)-V((0,0,.8*4*t*(1-t))) for t in np.linspace(0,1,18)[1:]];sweep('w',p,.03,PL('wire2','#3a3230',.5,.5),6);o=sweep('ws',p,.06,g,6);keyval(g,'front',[(1,-1),(int(n*.50),-1),(int(n*.94),o['len']+.1),(n+1,o['len']+.1)])
    shoot(n,lambda u:(mixv((-4.5,-25,9.5),(-2.2,-25,5.6),u),mixv((-3.5,10,26),(3.6,-4,5.4),u),25))
def s15(n):
    """the power turns machines: a copper motor wakes up, its belt pulls the great wheel"""
    wheelhall(n,lambda i:-.03*max(0,i-int(n*.35))**1.25*.35,150);cu=PL('cuw','#c8682c',.30,.9,emit=.05);ir=ironm('wdk',('#2e3a40','#4d5f66'));k=K();k.add(B.box(0,0,0,2.6,2.3,.5),B.ground('bedst',('#7a5a44','#a88468','#d3b394'),1.,.5,.03));k.add(torx(1.02,.24,-.55,48,12),ir);k.add(torx(1.02,.24,.55,48,12),ir);k.add(drumx(1.2,-.5,.5,48),ir)
    for s in(-1,1):k.add(B.box(s*1.15,0,.3,.3,.7,1.2),ir)
    o=k.build('mot',True);o.data.set_sharp_from_angle(angle=.7);o.data.transform(Matrix.Translation((0,0,0)));bx=o
    for v in o.data.vertices:pass
    o.location=(-3.1,-7.2,0);k=K()
    for i in range(18):a=i*TAU/18;k.add(rotx(B.box(0,0,.34,1.5,.16,.50),a),cu)
    k.add(B.tube((-1.9,0,0),(2.1,0,0),.11,.11,16),ir);k.add(drumx(.62,1.35,1.95,40),PL('pul','#8a2f22',.5));k.add(torx(.62,.05,1.35,40,6),ir);k.add(torx(.62,.05,1.95,40,6),ir)
    ro=k.build('rotor',True);ro.data.set_sharp_from_angle(angle=.6);ro.location=(-3.1,-7.2,1.55)
    for v in bx.data.vertices:
        if v.co.length and v.co.z>-.9 and abs(v.co.x)<.85 and math.hypot(v.co.y,v.co.z)<1.4:v.co.z+=1.55
    turn(ro,n,lambda i:.0042*max(0,i-5)**2);g=NS.glow('spk','#ffd24a',3.2);p=D.smooth([(-9,-7.6,7.),(-7.2,-7.5,5.5),(-5.6,-7.5,3.0),(-4.4,-7.4,2.7),(-3.5,-7.3,2.85)],12);sweep('cb',p,.05,cu,8);o=sweep('cg',p,.075,g,8);keyval(g,'front',[(1,1.),(int(n*.30),o['len']+.1),(n+1,o['len']+.1)])
    k=K();k.add(drumx(1.5,-1.72,-1.22,64),PL('pul','#8a2f22',.5));k.add(torx(1.5,.07,-1.72,64,6),ir);k.add(torx(1.5,.07,-1.22,64,6),ir);[k.add(rotx(B.tube((-1.47,0,.2),(-1.47,0,1.5),.07,.06,8),a*TAU/6),ir) for a in range(6)];wp=k.build('wp',True);wp.data.set_sharp_from_angle(angle=.6);wp.location=(0,0,5.75);turn(wp,n,lambda i:-.03*max(0,i-int(n*.35))**1.25*.35)
    bl=PL('belt','#4a3324',.7,bump=.5,scale=20);a_,b_=V((0,-7.2,1.55)),V((0,0,5.75));d_=(b_-a_).normalized();nn=V((0,-d_.z,d_.y));[B.mesh('belt',[(x,*(c+nn*s_*r_).yz) for c,r_ in((a_,.64),(b_,1.53)) for x in(-1.66,-1.28)],[(0,1,3,2)],bl) for s_ in(-1,1)]
    lamp((-3.1,-8.9,2.4),160,(1,.72,.40),.3)
    shoot(n,lambda u:(mixv((-6.3,-12.6,1.5),(-1.9,-13.4,1.1),u),mixv((-3.1,-7.0,2.3),(-1.5,-4.,4.5),u),24))
# ================= but his hand holds a candle =================
def s16(n):
    cave((.74,.62,.56),.58,('#5a3526',18.,.9),'#4a2a1c');mt=rockm('rk',.14);tunnel(-4,46,3.3,2.7,lambda y:1.2*np.sin(np.asarray(y)*.12),mt,.14,.18,5);cu=PL('cuw','#c8682c',.30,.9,emit=.06);ir=ironm('wdk',('#2e3a40','#4d5f66'));k=K()
    for i in range(18):a=i*TAU/18;k.add(rotx(B.box(0,0,.16,.62,.075,.24),a),cu)
    k.add(torx(.41,.03,-.31,48,8),ir);k.add(torx(.41,.03,.31,48,8),ir);k.add(B.tube((-.6,0,0),(.6,0,0),.05,.05,12),ir);ro=k.build('rot',True);ro.data.set_sharp_from_angle(angle=.6);ro.location=(-.50,-1.60,.80);ro.rotation_euler.z=.25
    for i in range(1,n+1,2):ro.rotation_euler=(i*.11,0,.25);ro.keyframe_insert('rotation_euler',frame=i)
    D.linear(ro);B.mesh('bd',*B.box(-.50,-1.60,.0,.9,.55,.42),ir);lamp((-.7,-2.3,1.9),14,(1,.80,.55),.2)
    P=person('k1');cd=candle(P,n,e=13,seed=2);P.root.location=(.18,.55,0);P.root.rotation_euler.z=math.radians(-6);f=at('s16',41.5)
    def fn(p,i,m,t):k=S01((i-f+12)/18);g=chest(p,-.13-.02*k,-.27-.05*k,-.12+.20*k);fist(p,'R',g,.86,(0,-.05,1),None,(-.8,.4,-.8));put(P,cd,i,g+V((0,0,.035)));palm(p,'L',g+V((.13,-.03,.10+.02*k)),(-.45,-.25,1),False,.12);p.look(g+V((0,-.3,.10)),.75-.35*S01((i-n*.72)/12));p.face(0,0,-9+6*S01((i-n*.72)/12),0,5)
    act(P,1,n,fn,.3);expr(P,[(1,.15),(n,.45)]);foc=lambda u:1.15+1.05*S01((u-.18)/.42)
    shoot(n,lambda u:(mixv((.05,-2.95,1.52),(.02,-1.02,1.50),u),mixv((-.10,.2,1.18),(.08,.45,1.40),u),36,0,1.35*(1-S01((u-.12)/.40))+ (3.30-1.95*u)*S01((u-.12)/.40)),fst=1.6)
# ================= the deepest place =================
def deep(n,seed=7,W=3.5):
    cave((.82,.66,.56),.54,('#8a3614',26.,.85),'#8a3410');mt=rockm('rk',.74,e=.85);tunnel(-6,46,W,2.9,lambda y:1.4*np.sin(np.asarray(y)*.10),mt,.14,.26,seed);return mt
def s17(n):
    mt=deep(n);r=random.Random(2);rubble([(r.uniform(-1.9,1.9),r.uniform(-1.5,9),.03) for _ in range(150)],mt,(.06,.34));hits=None
    P=person('k3');P.root.location=(-.98,.75,0);P.root.rotation_euler.z=math.radians(-66);hits=H.chisel_wall(P,1,n,(0,-.62,1.25),15)
    for j,g in enumerate(hits or []):D.chips((-1.52,.5,1.25),[g],6,j,.035,1.6,mt,(1,-.4,0))
    P2=person('k2');P2.root.location=(.98,1.75,0);P2.root.rotation_euler.z=math.radians(58);H.chisel_wall(P2,1,n,(0,-.62,1.25),17)
    P3=person('k4');cd=candle(P3,n,e=12);h_=carry_(P3,cd);walk(P3,n,[(.1,6.2,0),(.0,3.9,0),(-.05,2.9,0)],lambda p,i:(h_(p,i),p.hang('L')))
    for x,y,z in((1.05,.15,.34),(-1.15,2.9,.3)):inst(B.stones(3,5,mt,.5)[1],(x,y,.05),30,.62);c=candle(None,n,e=13,seed=int(y*3));c.location=(x,y,z)
    area((.3,-2.2,2.2),(-.2,1.2,1.1),(1.2,1.2),48,(.62,.86,1.))
    shoot(n,lambda u:(mixv((-.62,-3.1,.60),(.42,-2.75,1.15),u),mixv((.04,1.5,1.10),(-.02,1.4,1.10),u),26))
def s18(n):
    cave((.80,.60,.48),.50,('#a83c12',18.,.9),'#8a3410');mt=rockm('rk',1.,sc=2.2,e=.9);cutwall(-1.2,1.2,-.3,1.7,.03,lambda X,Z:X>1e9,1.,mt,relief=.10,seed=12);bpy.context.view_layer.update();gr=B.ground('pale',('#9a8d80','#cfc3b4','#efe6d8'),7.,.5,.006)
    X,Y=np.meshgrid(np.linspace(-.9,.9,120),np.linspace(-.46,.14,50));fx=lambda a:S((.9-np.abs(X))/.2,0,1)*0+a;Zt=.45+.006*fb(X*6,Y*6,o=4,s=3)-.030*S(-Y,.40,.46);fastmesh('ledge',np.stack([X,Y,Zt],-1).reshape(-1,3),gridf(120,50),gr)
    A,B_=np.meshgrid(np.linspace(-.9,.9,120),np.linspace(0,1,14));fastmesh('ledgef',np.stack([A,-.448-.008*fb(A*7,B_*3,o=3,s=5),.426-.16*B_],-1).reshape(-1,3),gridf(120,14)[:,::-1],gr);B.mesh('under',*B.box(0,-.16,-.6,1.9,.56,.86),mt)
    gx,gy=-.10,-.24;gz=.45+.006*float(fb(gx*6,gy*6,o=4,s=3));g=tea(1.15);g.location=(gx,gy,gz);contact(gx+.012,gy+.006,gz+.0025,.090,.85);vapour(gx,gy,gz+.115,n)
    P=person('k1');P.root.location=(.62,-.62,-.68);P.root.rotation_euler.z=math.radians(-118);bpy.context.view_layer.update();L=local(.62,-.62,-.68,-118,P.h);Rw=Matrix.Rotation(math.radians(118),3,'Z');ok,hit,*_=bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(),V((.10,-.9,.73)),V((0,1,0)));wy=hit.y if ok else 0.
    def fn(p,i,m,t):
        k=S01((i+6)/(n*.50));b=S01((i-n*.62)/6);w_=V((.24-.14*k+.03*b,wy-.20+.166*k-.15*b,.71+.02*k+.015*b));Q_=p.handq('R',Rw@V((-.87,0,-.5)),Rw@V((-.5,.0,.87)));p.arm('R',p.gripwr('R',L(w_),Q_),Q_,V((-.7,.4,-.8)));p.curl('R',.05+.22*b,thumb=.05,spread=5);p.hang('L');p.look(L((0,0,.7)),.8)
    act(P,1,n,fn,.2);lamp((-.45,-.85,1.15),8,(1,.74,.46),.12);lamp((.45,-.95,.95),6,(.62,.86,1.),.2);shoot(n,lambda u:(mixv((-.34,-1.15,.80),(-.10,-1.00,.70),u),mixv((.015,-.12,.53),(.03,-.12,.535),u),36),fst=5.)
# ================= the rock bursts; a cup rattles above =================
def s19(n):
    sky(46,22,4.2,.62,rot=.3);zt=-5.44;f=12;src=(.75,1.0,zt+1.35);fr=int(n*.56);mt=rockm('rk',zg=(-.6,-5.2),e=.9,ring=src);keyval(mt,'ring',[(1,-9),(f-1,-9),(f,.15),(fr,5.4),(n+1,11.)]);keyval(mt,'ringk',[(1,1.),(fr-6,.9),(fr+3,.0)])
    doll(-11.2,0.,[(zt,-9,9)],hw=-1.,mat=mt,x=8.,seed=5);surf(near=(-16,16,0,26),front=0.,rough=.4);deco(lambda x,y:not(abs(x)<4.5 and y<8),3,ymin=.6,bush=50,tree=20);huts([(-9,13,10),(9,14,-12),(-3,18,4),(4,22,-4)]);headframe(x=-13,y=42)
    tau=lambda i:(i-f)/24. if i>=f else -1
    burst(src,min(n,66),tau,110,3.1,(-.35,-.8,.30),1.25,(.04,.32),rockm('rkd',.0,cols=('#17100d','#33251e','#57443a')),3,f,ground=zt+.12);D.dust((.9,.7,zt+.8),f,f+14,34,.55,5,'#e8a070',.055,(-1.3,-.2),.7,(40,62))
    for j,(x,y,hh) in enumerate(((-1.15,.75,.42),(-.45,1.45,.30),(2.0,.9,.36))):          # candles stand on stones
        inst(B.stones(3,5,mt,.5)[j],(x,y,zt+.12+hh*.35),40*j,(.55,.55,hh*1.35));c=candle(None,n,e=14,h=.20,r=.017,fh=.085,seed=j);c.location=(x,y,zt+.16+hh*.72)
    lamp((-.4,-.8,zt+1.6),90,(1,.6,.3),.2);area((-1.6,-3.4,3.),(0,1.2,.9),(2,2),170,(1,.95,.88))
    for x in(-1.2,.2,1.5):lamp((x,1.0,1.45),13,(1,.90,.74),.4,shadow=False).data.specular_factor=0.
    # the hut, open to us
    bw=B.ground('bambw2',('#9c7540','#b0864e','#c69c62'),3.,.6,.02,streak=.8);k=K();k.add(B.box(0,2.45,.02,4.6,.10,1.95),bw);k.add(B.box(-2.3,1.3,.02,.1,2.4,1.95),bw);k.add(B.box(2.3,1.3,.02,.1,2.4,1.95),bw);k.add(B.box(0,1.3,0,4.6,2.5,.05),B.ground('floorm',('#7a3a24','#a85a3c','#c98660'),1.2,.4,.02));th=B.ground('thatch2',('#8c6a3a','#ab854c','#c8a262'),2.4,1.,.06,streak=.9)
    for s in(-1,1):v=[(-2.7,1.3+s*1.6,1.72),(2.7,1.3+s*1.6,1.72),(2.7,1.3,2.9),(-2.7,1.3,2.9)];v+=[(a,b,c+.16) for a,b,c in v];k.add((v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]),th)
    wd=NS.wood('shw2','#a5683a');k.add(B.box(.42,1.05,.78,1.5,.62,.05),wd);[k.add(B.tube((.42+a*.65,1.05+b*.24,0),(.42+a*.65,1.05+b*.24,.78),.03,.03,8),wd) for a in(-1,1) for b in(-1,1)];k.build('hutin')
    kk=lambda i:math.exp(-max(0,i-fr)/22.)*S01((i-fr)/3.)
    def cup(x,y,c,R=.055,H_=.085,s=0,tip=0):
        """jumps with the blow, hops twice more and rattles; tip=1 falls over and rolls"""
        k=K();m=PL('cup'+c,c,.3,.3);k.add(B.lathe(0,0,[(R*.7,0),(R*.85,.006),(R,H_),(R*.93,H_),(R*.75,.012),(.001,.010)],30),m);o=k.build('cup',True);o.scale=(1.6,)*3;k=K();k.add(B.lathe(0,0,[(R*1.0,0),(R*1.6,.008),(R*1.7,.014),(R*1.55,.010),(.001,.004)],30),m);d=k.build('saucer',True);d.scale=(1.6,)*3
        def hop(i,f0):
            q=(i-f0)/24.;o_=0
            for a,T_ in((.115,.30),(.045,.19),(.016,.12)):
                if 0<=q<T_:return a*4*(q/T_)*(1-q/T_)
                q-=T_
            return 0.
        for i in range(1,n+1):
            a=kk(i);f0=fr+s;hz=hop(i,f0);ly=S01((i-f0-3)/8.) if tip else 0;ro=max(0,i-f0-11)/24. if tip else 0
            d.location=(x+.008*a*math.sin(i*1.2+s),y,.832+.25*hop(i,f0+1));d.rotation_euler=(.06*a*math.sin(i*1.3),.06*a*math.cos(i*1.1),0)
            o.location=(x+.012*a*math.sin(i*.9+s)+ly*.10+.16*(1-math.exp(-ro*2.2)),y-.05*ly,.842+hz+ly*.078);o.rotation_euler=(.10*a*math.sin(i*1.05+s)*(1-ly),math.radians(97)*ly+.16*a*math.sin(i*.93+s*2)*(1-ly),(.5*(1-math.exp(-ro*2.2)) if tip else 0))
            for q in(o,d):q.keyframe_insert('location',frame=i);q.keyframe_insert('rotation_euler',frame=i)
    cup(.02,.92,'#d9dde0',s=0);cup(.40,.96,'#c8862e',s=1,tip=1);cup(.88,1.0,'#2f7f86',s=2)
    e=empty('ol');e.location=(.30,.85,2.34);k=K();k.add(B.tube((0,0,0),(0,0,-.55),.006,.006,6),ironm());k.add(B.lathe(0,0,[(.045,-.70),(.05,-.69),(.05,-.62),(.02,-.60),(.02,-.55)],18),NS.brass());o=k.build('olo');o.parent=e;fl=flameobj(.05,n,3,2.);fl.parent=e;fl.location=(.03,-.03,-.60)
    for i in range(1,n+1):a=.80*math.exp(-max(0,i-fr)/46.)*math.sin((i-fr)*.215) if i>=fr else 0;e.rotation_euler=(.2*a,a,0);e.keyframe_insert('rotation_euler',frame=i)
    for x in(-.9,-.2,.5,1.2):D.dust((x,.0+.35,1.74),fr,fr+9,9,.10,int(20+x*10),'#e6cfa4',.032,(0,0),-6.,(20,30));burst((x,.25,1.76),n,lambda i:(i-fr-1)/24. if i>fr else -1,26,.35,(0,-.3,-.2),2.2,(.006,.022),PL('straw','#c9a566',.9),int(40+x*10),fr,.06)
    P=person('w1');P.root.location=(-.57,1.10,.05);P.root.rotation_euler.z=math.radians(52);L=local(-.57,1.10,.05,52,P.h)
    def fn(p,i,m,t):k=S01((i-fr-2)/9);lean(p,15*k,.03*k);p.hang('L');palm(p,'R',V((-.14,-.24,.95)).lerp(V((-.10,-.20,1.28)),k),(.4,-.3,1),False,.25);grip(p,'L',V((.14,-.28,.95)).lerp(L((-.25,.79,.800)),k),.7);p.look(L((.42,.8,.95)),.3+.6*k);p.face(0,4*k,-6,7*k,11*k)
    act(P,1,n,fn,.4);expr(P,[(fr,.2),(fr+12,1.1),(n,1.)],'worry')
    def cam(u):
        k=S01((u-.12)/.66);z=zt+1.20+(1.0-(zt+1.20))*k;return (.70-.55*k,-5.2+3.5*k,z+.30+.05*k),(.25-.13*k,1.0,z+.05+.12*k),30
    shoot(n,cam)
# ================= about 3,400 =================
def s20(n):
    cave((.50,.62,.74),.66,('#27495a',34.,.8),'#2c5060');keyval(bpy.context.scene.world,'fill',[(1,.68),(n,.50)]);mt=rockm('rk',.10,sc=.8,cols=('#4a4548','#786e6c','#ada098'));nr,ns=17,13;dp,ht=.62,.30;X=np.arange(-9,9.05,.12);S2=np.arange(-3.4,nr*dp+6,.05);XX,YY=np.meshgrid(X,S2);q=YY/dp;ZZ=ht*(np.floor(q)+S(q%1.,.86,1.))+.03*fb(XX*2,YY*2,o=4,s=3);ZZ=np.where(YY<0,YY*.34-.12*np.abs(fb(XX*.9,YY*.9,o=4,s=6)),ZZ);ZZ=np.where(YY>nr*dp,ht*nr+(YY-nr*dp)*1.6+.3*fb(XX*.7,YY*.7,o=4,s=2),ZZ);o=fastmesh('steps',np.stack([XX,YY,ZZ],-1).reshape(-1,3),gridf(len(X),len(S2)),mt);o.data.set_sharp_from_angle(angle=.7);r=random.Random(11);wb=[]
    for v in range(4):c=candle(None,1,lit=False,h=.16+.05*v,r=.022);wb.append(B._hide(c))
    fm=B._hide(B.mesh('fm',*B.lathe(0,0,FL,14),flamem(),True));hm=B._hide(B.mesh('hm',*B.ball(0,0,.42,2.5,n=18,m=12),halom(),True));al=[]
    for i in range(nr):
        for j in range(ns):x=(j-(ns-1)/2)*.43+r.uniform(-.09,.09)+(i%2)*.16;y=i*dp+r.uniform(.14,.42);al.append((x,y,i,j))
    hero=min(al,key=lambda a:abs(a[0]-.12)+abs(a[1]-1.5));oth=[a for a in al if a is not hero];r.shuffle(oth);f0,f1=int(n*.16),int(n*.97)
    for k_,a in enumerate([hero]+oth):
        x,y,i,j=a;v=r.randrange(4);z=i*ht+.02;s=1.;c=inst(wb[v],(x,y,z+.05),r.uniform(0,360));H_=.16+.05*v;t=None if k_==0 else f0+(f1-f0)*((k_-1)/len(oth))**.85;g=[]
        for src in(fm,hm):
            o=B.link(bpy.data.objects.new('fl',src.data));o.location=(x,y,z+.05+H_-.055);o.visible_shadow=False;sc=.085;ph=r.uniform(0,6)
            if t is None:sc=.11;[key(o,g_,sc=(sc,sc,sc*(1+.06*math.sin(g_*.2)))) for g_ in range(1,n+4,4)]
            else:
                key(o,1,sc=sc*(1+.05*math.sin(ph)));key(o,max(2,t-9),sc=sc);key(o,t-3,sc=(sc*.85,sc*.85,sc*.6));key(o,t+4,sc=.0005)
    for x,y,z,e in((-1.6,2.5,2.4,190),(1.6,4.6,3.4,230),(0,7.6,5.0,260)):
        l=lamp((x,y,z),e,(1,.66,.34),.5,shadow=False)
        for g_ in range(1,n+1,6):l.data.energy=e*(1-.90*S01((g_-f0)/(f1-f0)));l.data.keyframe_insert('energy',frame=g_)
    lamp((hero[0],hero[1]-.2,hero[2]*ht+.5),16,(1,.66,.32),.1);area((-5,-3,7),(0,3,1),(4,4),260,(.50,.76,1.))
    shoot(n,lambda u:(mixv((1.15,-3.7,3.1),(-.85,-3.2,2.5),u),mixv((.35,2.9,1.62),(.02,2.5,1.25),u),30))
# ================= and still they came =================
def s21(n):
    sky(26,238,5.2,.62,rot=.6,low='#ffd9a8',hz='#f4d2b0',mid='#5aa6e6',top='#1663cc',col=(1,.84,.64));surf(near=(-30,30,-22,46),fine=.3,rough=.7);deco(lambda x,y:abs(x+1.2-.12*y)>3.6 and not(y>14 and abs(x)<26) and not(y<0 and abs(x)<5),12,bush=60,tree=24);headframe(x=5.5,y=62);shed(13,104,11,14,7);huts([(x,y,a) for x,y,a in((-15,27,14),(-8.6,28,8),(-2.0,29,2),(-16,36,10),(-9.4,37,6),(-2.6,38,2),(10,31,-10),(16,32,-14),(11,40,-8),(-18,46,10),(-11,47,4),(-4,48,0),(12,49,-4))]);X,Y=np.meshgrid(np.linspace(-9,9,150),np.linspace(-9,12,170));fastmesh('crk',np.stack([X,Y,M._L['f'](X,Y)+.012],-1).reshape(-1,3),gridf(150,170),D.crackm('crackr',('#6e2c1c','#a84c30','#d28a62'),1.5))
    V_=[('f1',-.95,1.0,'#c9a25a',1.0),('w1',.10,.1,'#b8472f',.95),('ch',.72,-1.35,None,0),('w2',1.25,1.9,'#e0cfa4',.95),('f2',-1.9,2.8,'#2f7f86',1.05),('gl',-.35,2.3,None,0),('k5',.5,3.9,'#a8642e',1.)]
    for j,(kd,x,y,c,s) in enumerate(V_):
        P=person(kd);d=2.3 if kd!='ch' else 3.3;hd=onhead(P,bundle(c,s,j+1)) if c else None
        walk(P,n,[(x-.35,y-2.6,0),(x+.25,y-2.6+d,0)],(lambda p,i,hd=hd,j=j:(hd(p,i,'RL'[j%2]),p.face(0,0,0))) if hd else None)
    shoot(n,lambda u:(mixv((1.5,-5.4,.95),(-1.6,-9.2,6.2),u),mixv((.15,-1.0,1.15),(.3,9.,1.5),u),27))
def s22(n):
    sky(30,140,5.0,.66,rot=.6,low='#ffd9a8',hz='#f4d2b0',mid='#5aa6e6',top='#1663cc',col=(1,.86,.68));surf(near=(-12,12,-6,26),fine=.16,rough=.7);deco(lambda x,y:abs(x)>2.2,15,bush=50,tree=20,stone=200);X,Y=np.meshgrid(np.linspace(-9,9,150),np.linspace(-5,18,190));fastmesh('crk',np.stack([X,Y,M._L['f'](X,Y)+.012],-1).reshape(-1,3),gridf(150,190),D.crackm('crackr',('#6e2c1c','#a84c30','#d28a62'),1.5))
    y0,y1=3.0,-.1;Wm=person('w2');hw=onhead(Wm,bundle('#e0cfa4',.95,2));look_=int(n*.45)
    def fw(p,i):k=S01((i-look_)/12);hw(p,i,'R');p.add('neck',Rz(-10*k));p.add('head',Rz(-8*k),Rx(7*k));p.face(0,-8*k,-6*k,0,7)
    walk(Wm,n,[(.20,y0,0),(.12,y1,0)],fw);expr(Wm,[(1,.5),(look_,.5),(n,.15)],'worry');expr(Wm,[(look_,0),(n,.45)])
    C=person('ch');walk(C,n,[(-.42,y0-.25,0),(-.40,y1-.28,0)],lambda p,i:(p.add('neck',Rz(20*S01((i-look_+8)/10)),Rx(-8*S01((i-look_+8)/10))),p.face(0,6,6,0,6)));expr(C,[(1,.3),(n,.7)])
    F_=person('f1');hf=onhead(F_,bundle('#2f7f86',1.05,3));walk(F_,n,[(.95,y0+1.5,0),(.74,y1+1.35,0)],lambda p,i:(hf(p,i,'L'),p.face(0,0,-3,0,5)));expr(F_,[(1,.4),(n,.5)],'worry')
    yc=lambda u:y0+(y1-y0)*u;fl=lamp((-.5,y0-1.6,1.55),55,(1.,.90,.80),.5,shadow=False);[key(fl,i,loc=(-.55,yc((i-1)/(n-1))-1.55,1.5)) for i in range(1,n+1,4)]
    c=B.cam(36);c.data.clip_end=20000
    for i in range(1,n+1):u=(i-1)/(n-1);y=yc(u);d=1.45+.18*math.sin(u*2.2);B.look(c,(-.30+.35*u,y-d-.30,1.22+.18*u),(.0,y-.05,1.27+.02*u));[c.keyframe_insert(a,frame=i) for a in('location','rotation_quaternion')]
# ================= down is death, up is money =================
def s23(n):
    cave((.72,.60,.54),.56,('#6a3a26',20.,.85),'#4a2a1c');z=lambda i:-9.5*(i/n)**1.05;mt=rockm('rk',zg=(-1.,-14.),e=.8);doll(-22.4,8.,[(-19.2,-9,9)],mat=mt,x=6.,top=9.);c=cage(2.5,1.7,rope=30);[key(c,i,loc=(0,1.35,z(i))) for i in range(1,n+1)];t1,t2=at('s23',61.0),at('s23',62.1)
    for j,(kd,x,y,rz) in enumerate((('k4',-.02,.72,2),('k3',-.62,1.02,18),('k2',.60,1.0,-18),('k5',-.28,1.62,8),('k1',.30,1.60,-8))):
        P=person(kd);P.root.location=(x,y,0);P.root.rotation_euler.z=math.radians(rz);cd=candle(P,n,e=9,seed=j) if j in(1,2) else None;h_=carry_(P,cd,at=(-.13,-.27,-.03)) if cd else None
        def fn(p,i,m,t,j=j,h_=h_):
            a=i*.20+j*1.1;sg=S01((i-(t1 if j==0 else t2+2*j))/5);p.add('spine',Ry(2.2*math.sin(a*.55)*sg));p.add('head',Ry(-3.*math.sin(a*.55)*sg),Rz(8*math.sin(a*.3+j)),Rx(-3*sg));p.hang('L');p.face(0,6*math.sin(a*.3),0,sg*(6+5*math.sin(a*1.9)),5*sg)
            if h_:h_(p,i)
            elif j==0:palm(p,'R',chest(p,-.16,-.30,-.03+.03*math.sin(a*.9)*sg),(.3,-.6,.6),True,.3)
        act(P,1,n,fn,.4);expr(P,[(1,.3),(t1 if j==0 else t2+2*j,.55),(n,1.05)])
        for i in range(1,n+1):P.root.location.z=z(i);P.root.keyframe_insert('location',index=2,frame=i)
    l=lamp((.3,-1.3,2.2),75,(1,.70,.40),.3);l2=lamp((-1.6,-1.,1.5),60,(.50,.82,1.),.3)
    for q in(l,l2):
        z0=q.location.z
        for i in range(1,n+1):q.location.z=z0+z(i);q.keyframe_insert('location',frame=i)
    c_=B.cam(32);c_.data.clip_end=5000
    for i in range(1,n+1):u=glide((i-1)/(n-1));a=math.radians(36-60*u);R=2.75-.75*u;B.look(c_,(math.sin(a)*R,.9-math.cos(a)*R,z(i)+1.50+.28*(1-u)),(0,.85,z(i)+1.33));[c_.keyframe_insert(a_,frame=i) for a_ in('location','rotation_quaternion')]
def s24(n):
    """his own eyes: up the shaft into the light; he looks down, and a silver coin lies on his palm"""
    sky(27,20,4.4,.80,rot=.2,cloud=.9);mt=rockm('rk',zg=(-12.,-40.),e=.8,cols=('#655247','#786254','#8d7566'));shaftbox(-44,0.,mt);topside(n);w=headframe(20.,2.9,2.7);shed(1.5,40,11,14,7);huts([(-9,22,12),(-14,28,8),(10,26,-12)])
    for o in w:turn(o,n,lambda i:-i*.10)
    for s in(-1,1):sweep('gd',[(s*1.27,1.9,-.6),(s*1.27,1.9,-44)],.04,ironm(),8)
    up=lambda i:S01((i-1)/(n*.86));z=lambda i:-7.5+9.05*up(i);B.mesh('rp3',*B.tube((-.25,2.35,-46),(-.25,2.35,21),.03,.03,8),PL('wire','#2a2b2c',.5,.6))
    P=person('k1');P.root.location=(0,1.05,0);P.root.rotation_euler.z=math.radians(180);co=silver(.028);give(P,co);co.scale=(P.h,)*3;E_=V((0,-.10,1.60))
    def fn(p,i,m,t):
        k=S01((i-n*.20)/(n*.36));p.hang('L');g=E_+V((-.05,-.36,-.205-.34*(1-k)));Q_=p.handq('R',V((-.93,-.30,-.05)),V((.30,-.80,.50)));p.arm('R',p.gripwr('R',g,Q_),Q_,V((-.7,.5,-.9)));p.curl('R',.10,idx=.07,thumb=.05,spread=4);q=p.g('handR')[0];nn=(q@V(p.ax('R')[2])).normalized();ff=(q@V(p.ax('R')[0])).normalized();put(P,co,i,g-nn*.0155-ff*.004,tq(nn,ff))
    act(P,1,n,fn,.1);onlyarm(P,'R')
    for i in range(1,n+1):P.root.location.z=z(i)-1.60*P.h;P.root.keyframe_insert('location',index=2,frame=i)
    l=lamp((.2,.7,0),2.6,(1,.93,.84),.2);[key(l,i,loc=(.35,1.0,z(i)+.25)) for i in range(1,n+1)]
    l2=lamp((0,1.36,0),60,(1,.66,.40),.6,shadow=False);[(key(l2,i,loc=(0,1.2,z(i)-1.2)),l2.data.__setattr__('energy',16*(1-S01((z(i)+4)/3.5))+.01),l2.data.keyframe_insert('energy',frame=i)) for i in range(1,n+1)]
    c=B.cam(23);c.data.clip_end=20000;c.data.clip_start=.03
    for i in range(1,n+1):e=math.radians(72-94*S01((i-n*.12)/(n*.44)));B.look(c,(0,1.15,z(i)),(-.02,1.15+5*math.cos(e),z(i)+5*math.sin(e)));[c.keyframe_insert(a,frame=i) for a in('location','rotation_quaternion')]
# ================= the big fans =================
def s25(n):
    sky(44,30,4.6,.60);cw=(.50,.72,.76);fanwall();f=fan();f.location=(0,.35,0);turn(f,n,lambda i:-.00115*max(0,i-2)**2 if i<62 else -(.00115*3600+.138*(i-62)),1);am=airm('fan','#ff8a2a','#6fe6e2',.26,1.1,.7);keyval(am,'turn',[(1,9.),(int(n*.25),9.),(int(n*.8),-1.),(n+1,-1.)]);keyval(am,'on',[(1,0.),(int(n*.22),.15),(int(n*.55),1.)]);r=random.Random(4);pp=[]
    for i in range(30):a=r.uniform(0,TAU);R=r.uniform(.5,1.75);pp.append([(math.cos(a+t*.55)*R*(1+.10*t),.6-t*.95,math.sin(a+t*.55)*R*(1+.06*t)) for t in range(5)])
    airs(pp,n,am,4.5,.05);B.mesh('fl',*B.box(0,-4,-2.7,12,9,.12),D.masonry('hallf',('#6a3a28','#95553a','#b97a56'),.6,.6,.02,.35,.7,.25));B.mesh('gr',[(-60,2,-2.6),(60,2,-2.6),(60,300,-2.6),(-60,300,-2.6)],[(0,1,2,3)],B.ground('er',EARTH,.3,.5,.05));B.scatter(B.trees(4,5),[(x,y,-2.7) for x,y in((-4,18),(2.5,24),(5,20),(-1,34),(7,38),(-8,40))],'t',1,1.5,2)
    P=person('k3');P.root.location=(1.12,-1.15,-2.58);P.root.rotation_euler.z=math.radians(-58);L=local(1.12,-1.15,-2.58,-58,P.h);cl=Q_cloth(n,1.35,.34,(.95,-1.0,1.55) if 0 else (-1.32,-.35,1.72),int(n*.34))
    act(P,1,n,lambda p,i,m,t:(p.look(L((-.6,-.4,.5)),.9),p.hang('L'),palm(p,'R',V((-.25,-.30,1.0)).lerp(V((-.26,-.42,1.34)),S01((i-n*.45)/12)),(-.1,-.7,.8),False,.1),p.face(.5*S01((i-n*.6)/8),0,4,0,8)),.5);area((-3.5,-5,3.),(0,0,-.2),(3,3),230,(.72,.92,1.));lamp((2.8,-3.4,-.6),90,(1,.62,.32),.3)
    shoot(n,lambda u:(mixv((-1.35,-5.2,-2.05),(.45,-3.9,-1.35),u),mixv((.25,0,-.55),(.05,0,-.05),u),23,7-9*u))
def Q_cloth(n,L_,w,at_,f,wind=(0,-1,0),c='#e8a13a',seed=1):
    """a strip of cloth: hangs dead, then lifts and streams when the air comes at frame f"""
    nx,nz=7,26;me=None;O=[];wd=V(wind).normalized();sd=V((-wd.y,wd.x,0))
    def shp(i):
        k=S01((i-f)/16.);v=[];p=V(at_);ds=L_/(nz-1)
        for a in range(nz):
            t=a/(nz-1);an=k*(1.22+.20*math.sin(i*.33-t*5.5))*(1-.25*(1-t))+.03*math.sin(i*.1+t*3);sw=k*.05*math.sin(i*.41-t*7.)*t
            for b in range(nx):u=b/(nx-1)-.5;v.append(p+sd*(u*w+sw)+V((0,0,-.02*k*abs(u)))+wd*(.03*math.sin(u*9+t*4)*(1-k*.5)))
            p=p+(wd*math.sin(an)+V((0,0,-math.cos(an))))*ds
        return v
    o=fastmesh('cloth',np.array([tuple(q) for q in shp(1)]),gridf(nx,nz),PL('cl'+c,c,.9,bump=.3,scale=60));o.shape_key_add(name='Basis');fr=list(range(1,n+3,3))
    for g in fr:
        kb=o.shape_key_add(name=f'k{g}');kb.data.foreach_set('co',np.array([tuple(q) for q in shp(g)],np.float32).ravel())
        for d_,v in((-3,0),(0,1),(3,0)):
            if g+d_>=-3:kb.value=v;kb.keyframe_insert('value',frame=g+d_)
    for kb in o.data.shape_keys.key_blocks[1:]:pass
    for cb in D._bags(o.data.shape_keys.animation_data.action):
        for fc in cb.fcurves:
            for p in fc.keyframe_points:p.interpolation='LINEAR'
    return o
def s26(n):
    q=cave((.70,.58,.52),.50,('#5c2414',22.,.88),'#5a2212');mt=rockm('rk',.58,e=.50);f0,f1=int(n*.12),int(n*.72);tunnel(-5,46,2.9,2.6,lambda y:1.5*np.sin(np.asarray(y)*.11),mt,.14,.18,9);P=person('k1');P.root.location=(.10,.40,0);P.root.rotation_euler.z=math.radians(8);lc=carbide(P,n,5.);lc.scale=(P.h*.80,)*3;[o.__setattr__('scale',(.55,)*3) for o in bpy.data.objects if o.name.startswith('halo')]
    am=airm('tun','#ff8a2a','#74e8e4',.20,1.,.6);keyval(am,'on',[(1,0),(f0,0),(f0+12,1),(n+1,1)]);keyval(am,'turn',[(1,40.),(f0+6,40.),(int(n*.55),-1.),(n+1,-1.)]);r=random.Random(3);airs([[(r.uniform(-.9,.9)*.6+(1.1 if r.random()<.5 else -1.1)*.55,y,1.15+r.uniform(-.7,1.0)+.1*math.sin(y)) for y in(-2.5,0,3,7,12,18)] for _ in range(15)],n,am,5.,.030);Q_cloth(n,.62,.15,(-.52,.75,2.10),f0+4,(.25,1,0))
    g0=int(n*.34)
    def fn(p,i,m,t):
        k=S01((i-g0)/12);br=S01((i-g0-8)/14)*(1-S01((i-g0-26)/14));g=chest(p,-.20,-.29,-.02);fist(p,'R',g,.62,(0,-.05,1));put(P,lc,i,g+V((-.030,.012,.030)));p.hang('L');p.clav('L',5*(1-k)-3*k+4*br);p.clav('R',5*(1-k)-3*k+4*br);p.add('chest',Rx(-4*br));p.add('neck',Rx(5-9*k));p.add('head',Rx(4-9*k));p.face(.18*(1-k)+1.*k*(1-S01((i-n*.86)/6)*.9),0,-4,2+3*br,3+3*k)
    act(P,1,n,fn,.3);expr(P,[(1,.6),(g0,.6),(g0+12,0)],'worry');expr(P,[(g0,0),(n,.95)]);l=lamp((.75,-.75,1.9),30,(1,.55,.25),.3);rm=lamp((-.75,1.0,2.0),1.,(.45,.90,1.),.3);[key(rm,a) for a in(1,)];[(rm.data.__setattr__('energy',e_),rm.data.keyframe_insert('energy',frame=a)) for a,e_ in((1,0.),(f0+4,0.),(f0+22,70.),(n,70.))]
    for i,c in((1,(1,.50,.22)),(f0+4,(1,.50,.22)),(f0+20,(.42,.86,1.)),(n,(.42,.86,1.))):l.data.color=c;l.data.keyframe_insert('color',frame=i);l.data.energy=30 if i<=f0+4 else 52;l.data.keyframe_insert('energy',frame=i)
    cl=bpy.data.collections.new('litm');cl.objects.link(P.body);rm.light_linking.receiver_collection=cl;shoot(n,lambda u:(mixv((-.55,-1.45,1.52),(.34,-.82,1.58),u),mixv((.02,.3,1.42),(.08,.35,1.55),u),44))
# ================= air as cold as a fridge =================
def s27(n):
    sky(42,205,4.8,.60,rot=.4);k=K();wl=B.ground('hallw',('#a8543a','#cc7a58','#e6a684'),.5,.3,.03,streak=.3);tr=PL('halltr','#f0e4c8',.8);ir=ironm('wdk',('#2e3a40','#4d5f66'));L_=15.
    for i in range(6):x=-7.5+i*3.;k.add(B.box(x,5.,0,1.5,.3,11),wl);k.add(B.box(x+1.5,5.,0,1.5,.3,1.3),wl);k.add(B.box(x+1.5,5.,4.6,1.5,.3,6.4),wl);k.add(B.box(x+1.5,4.95,1.2,1.7,.5,.12),tr);k.add(B.box(x+1.5,5,1.3,.07,.12,3.3),tr);k.add(B.box(x+1.5,5,2.9,1.5,.12,.07),tr)
    k.add(B.box(0,1,-.2,22,9,.2),D.masonry('hallf',('#3d5c60','#5c8083','#86a9a8'),.6,.6,.02,.35,.7,.25));k.build('pl')
    for s,x in((1,-3.2),(-1,2.6)):                                       # compressors with turning wheels
        q=K();q.add(torx(1.25,.10,0,64,8),PL('fwr','#b8402c',.4));q.add(torx(.18,.10,0,20,8),ir)
        for i in range(6):q.add(rotx(B.tube((0,0,.1),(0,0,1.2),.05,.045,8),i*TAU/6),PL('fwr','#b8402c',.4))
        o=q.build('fw',True);o.location=(x,3.1,1.35);o.rotation_euler.z=.5
        for i in range(1,n+1,2):o.rotation_euler=(i*.10*s,0,.5);o.keyframe_insert('rotation_euler',frame=i)
        D.linear(o);B.mesh('cm',*B.box(x+.9,3.3,0,1.1,1.6,1.5),ir)
    # the pipe, cut open towards us
    s=Sh('pipei');p=s.pos();x,y,z=s.xyz(p);fr=s.val('front',-9.);nz_=s.noise(p,7.,6,.65);g=s.noise(p,60,3,.6);fz=((x*-1.)+fr*1.).ss(-.3,.9)*0.+((x+(nz_-.5)*1.6)-fr).ss(.25,-.05)*0.;ic=s.val('ice',0.);zone=(x+(nz_-.5)*.8).ss(-.45,.10);fz=(zone*ic*1.25-(1.-nz_)*.45*(1.-ic)).max(0.).min(1.);s.set(Base_Color=s.mix(fz,B.rgb('#8a5a3c'),s.ramp(g*.5+nz_*.5,(.35,'#9fdcea'),(.6,'#f2fcff'))),Roughness=.5,Metallic=(1.-fz)*.5,Emission_Color='#aef0f4',Emission_Strength=fz*.22);s.bump(g*fz+nz_*fz,.8,.015);pm=s.done();keyval(pm,'ice',[(1,0.),(int(n*.18),0.),(int(n*.85),1.),(n+1,1.)]);R=.80;zc=1.55;a=np.linspace(math.radians(-38),math.radians(218),54);X=np.arange(-9,9.05,.12);A,XX=np.meshgrid(a,X);Y=R*np.sin(A);Z=R*np.cos(A)
    for rr,nm in((R,'in'),(R+.07,'out')):q=fastmesh('pipe'+nm,np.stack([XX,rr*np.sin(A),zc+rr*np.cos(A)*1.],-1).reshape(-1,3)[:,[0,1,2]],gridf(len(a),len(X)),pm);q.rotation_euler.x=0
    for an in(a[0],a[-1]):sweep('lip',[(x_,(R+.035)*math.sin(an),zc+(R+.035)*math.cos(an)) for x_ in(-9,0,9)],.05,ironm('penst',('#7a2f20','#a8482c'),.05),8)
    co=[];[co.append((-.55+.16*i+.0*j,0,0)) for i in range(0) for j in range(0)];t=np.linspace(0,9*TAU,360);sweep('coil',[(-.75+1.5*u/(9*TAU),.56*math.sin(u),zc+.56*math.cos(u)) for u in t],.045,pm,10)
    for x in(-5.5,-2.2,2.2,5.5):B.mesh('ft',*B.box(x,.15,0,.35,.9,.80),ir)
    am=airm('pl','#ff7a1e','#58dcea',.85,1.7,.9);keyval(am,'turn',[(1,9.0)]);r=random.Random(5);airs([[(x_,.05+rq*math.sin(aq+x_*.25),zc+rq*math.cos(aq+x_*.25)) for x_ in np.linspace(-9,9,12)] for rq,aq in((r.uniform(.08,.66),r.uniform(0,TAU)) for _ in range(34))],n,am,4.2,.028)
    for i in range(3):D.spray((1.5+i*1.6,-.55,1.0),n,.012,8,(0,-.2,.2),.5,int(n*.5)+i*6,i,life=22,mat=PL('snw','#f2fcff',.3,emit=.4))
    P=person('op');P.root.location=(2.0,-1.38,0);P.root.rotation_euler.z=math.radians(112);f=int(n*.52);act(P,1,n,lambda p,i,m,t:(p.hang('L'),palm(p,'L',V((.2,-.3,1.0)).lerp(V((.34,-.42,1.42)),S01((i-f)/10)),(.5,-.8,.2),False,.15),p.look(V((.5,-1.2,1.35)).lerp(V((-1.2,-.8,1.5)),S01((i-f-12)/9)),.8),p.face(0,0,-6,0,7)),.4);expr(P,[(f,.2),(n,1.)]);lamp((-3.5,-2.4,2.6),120,(1,.55,.22),.4);lamp((3.5,-2.4,2.6),110,(.55,.88,1.),.4)
    shoot(n,lambda u:(mixv((-3.3,-4.6,1.75),(2.0,-3.7,2.0),u),mixv((-2.1,0,1.72),(1.55,.2,1.68),u),27))
def s28(n):
    """cold at the top, paler, then warm again on the way down; one straight drop, level"""
    sky(38,18,4.4,.60,rot=.5,D_=90000.);bigcut();m=netmat('net1','#ff9614',.55);network(m,step=354);m2=netmat('net2','#0894c4',1.5,fade=(150.,1150.,2050.));network(m2,-34.,46.,24.,'net2',True,5,472);keyval(m2,'front',[(1,120),(int(n*.90),2750),(n+1,2850)])
    shoot(n,lambda u:((420,-1560,330-1500*u),(20,0,130-1500*u),28),far=60000,clip=1.)
# ================= one tonne, one small die =================
def s29(n):
    sky(48,225,5.0,.62,rot=.1);surf(near=(-14,14,-12,18),fine=.16);deco(lambda x,y:math.hypot(x,y)>3.2 and not(y>9 and abs(x)<9),21,bush=40,tree=16,tuft=110);headframe(x=-4,y=30);shed(-3,70,11,14,7);r=random.Random(6);rk=[B.ground('ore',('#3b403d','#68716b','#a3a89e'),2.4,.9,.05),quartz('qz',.6)];st=B.stones(6,14,rk[0],.5)+B.stones(2,20,rk[1],.5);L=[]
    for i in range(210):
        a=r.uniform(0,TAU);q=.86*math.sqrt(r.random());zm=.62*(1-q/.92)**.9;z=r.uniform(0,zm);L.append((math.cos(a)*q,math.sin(a)*q,z,r.uniform(.17,.33)))
    L.sort(key=lambda p:-p[2]-.15*r.random());co,pw=powder();gs=B.stones(4,31,pw,.5)
    for i in range(260):a=r.uniform(0,TAU);q=min(1.25,abs(r.gauss(.75,.28)));o=inst(gs[i%4],(math.cos(a)*q,math.sin(a)*q,max(.0,.40*(1-q)**.92 if q<1 else 0)+.004),r.uniform(0,360),r.uniform(.018,.060));o.parent=co
    key(co,1,sc=(.5,.5,.01));key(co,int(n*.25),sc=(.6,.6,.2));key(co,int(n*.9),sc=(1,1,1))
    for i,(x,y,z,s) in enumerate(L):
        o=inst(st[i%8 if i%5==0 else i%6],(x,y,z+h(x,y)),r.uniform(0,360),s);f=3+(n*.80)*i/len(L);key(o,1,loc=(x,y,z+.04),sc=s);key(o,f,loc=(x,y,z+.04),sc=s);key(o,f+6,loc=(x*1.02,y*1.02,max(.02,z-.12)),sc=.001)
    D.dust((0,0,.22),3,int(n*.86),90,.34,5,'#e4e5dc',.055,(.05,-.05),.55,(22,38))
    P=person('k3');P.root.location=(-.30,1.32,0);P.root.rotation_euler.z=math.radians(6);H.chisel(P,1,n,(0,-.52,.10),13) if 0 else H.dig(P,1,n,(0,-.92,.28),30);P2=person('w1');P2.root.location=(1.25,.75,0);P2.root.rotation_euler.z=math.radians(-58);bk=give(P2,Im.basket('#8c928a',.24,3));bk.scale=(P2.h,)*3;act(P2,1,n,lambda p,i,m,t:(lean(p,16),put(P2,bk,i,(0,-.42,.74)),[grip(p,S_,V((x*.22,-.40,.90)),.6,(0,0,1)) for S_,x in H.SD],p.look(V((0,-1.1,.3)),.8)),.3)
    def cam(u):a=math.radians(-30+44*u);R=3.9-.9*u;return (math.sin(a)*R,-math.cos(a)*R,3.1-.9*u),(.12,.10,.14-.12*u),30
    shoot(n,cam)
def s30(n):
    cave((.74,.70,.70),.62,('#1d5a62',5.,.9),'#1f5f68');q=cutwall(-3,3,-.5,3,.08,lambda X,Z:X>1e9,1.,rockm('rk',0.,cold=.9),relief=.3,seed=4);q.location.y=1.9;B.mesh('flo',[(-4,-3,0),(4,-3,0),(4,3,0),(-4,3,0)],[(0,1,2,3)],q.data.materials[0]);P=person('k1');P.root.rotation_euler.z=math.radians(0);d=die();f=int(n*.30);pos=V((.03,-.44,1.16))
    def fn(p,i,m,t):
        palm(p,'L',pos+V((.0,.0,-.03)),(-.55,-.83,.06),True,.13+.06*S01((i-f)/10));p.hang('R');p.look(pos+V((0,0,0)),.9)
    act(P,1,n,fn,.12);bpy.context.scene.frame_set(f+4);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();hp=P.arm.matrix_world@P.arm.pose.bones['mid0L'].matrix.translation;hw=P.arm.matrix_world@P.arm.pose.bones['handL'].matrix.translation;c=hw.lerp(hp,.72);ok,hit,nn,*_=bpy.context.scene.ray_cast(dg,c+V((0,0,.2)),V((0,0,-1)));c=hit if ok else c+V((0,0,.02));print('PALM',tuple(c),ok)
    for i in range(1,n+1):
        t=(i-f)/24.;z=max(0,.16-4.9*(t+.18)**2) if t<0 else .006*abs(math.sin(t*16))*math.exp(-t*9);key(d,i,loc=(c.x,c.y,c.z+z-.0006),rot=(0,0,.5+1.0*S01((i-f+6)/18)))
    e=sparks([(c.x,c.y,c.z+.006)],.004,3.4,0.,'#ffcf5a');[key(o,i,sc=.0001) for o in e[1:] for i in range(1,n+1,3)];e[0].hide_render=True
    l=lamp((c.x-.25,c.y-.25,c.z+.35),1.8,(1,.86,.62),.03);[key(l,i,loc=(c.x-.35+.7*i/n,c.y-.22,c.z+.30)) for i in range(1,n+1,4)];area((.9,-1.2,2.1),tuple(c),(.7,.7),16,(.72,.93,1.))
    shoot(n,lambda u:(tuple(c+V(mixv((.16,-.34,.36),(-.04,-.19,.19),u))),tuple(c+V(mixv((0,.01,0),(0,.0,.003),u))),42,-8+10*u),fst=5.6,clip=.01)
# ================= less gold, more cost =================
def s31(n):
    sky(40,222,4.8,.62,rot=.5);surf(near=(-12,12,2,30),fine=.3);deco(lambda x,y:y>12 and not(abs(x)<9 and y<60),24,bush=30,tree=18);headframe(x=-2.2,y=20);wl=B.ground('hallw2',('#2b6d74','#45929a','#7fbcb8'),1.,.3,.02,streak=.3);wd=NS.wood('dsk','#6a3320');k=K();
    for a in((-2.2,2.,0,2.6,.25,3.4),(2.2,2.,0,2.2,.25,3.4),(0,2.,0,2.4,.25,.95),(0,2.,2.35,2.4,.25,1.1)):k.add(B.box(*a),wl)
    k.add(B.box(0,1.93,.90,2.3,.42,.07),PL('halltr','#e6d8b8',.8));k.build('wall');B.mesh('desk',*B.box(0,.55,.62,3.4,1.3,.10),wd);br=NS.brass();z0=.72;k=K();k.add(B.lathe(0,.45,[(.20,z0),(.21,z0+.02),(.16,z0+.04),(.03,z0+.06),(.018,z0+.10),(.016,z0+.70),(.03,z0+.72),(.01,z0+.77)],30),br);k.build('pil',True);bm=K();bm.add(B.tube((-.42,0,0),(.42,0,0),.012,.012,10),br);bm.add(B.ball(0,0,0,.03,n=14,m=10),br);[bm.add(B.ball(s*.42,0,0,.018,n=12,m=8),br) for s in(-1,1)];bo=bm.build('beam',True);bo.location=(0,.45,z0+.70);an=lambda i:math.radians(-15+33*S01((i-n*.12)/(n*.68))+1.6*math.sin(i*.25)*math.exp(-i/40.))
    PN=[]
    for s in(-1,1):
        k=K();k.add(B.lathe(0,0,[(.14,-.40),(.155,-.385),(.15,-.383),(.10,-.395),(.001,-.398)],36),br);[k.add(B.tube((0,0,0),(math.cos(a)*.15,math.sin(a)*.15,-.385),.0025,.0025,5),br) for a in(.5,2.6,4.7)];PN.append(k.build('pan',True))
    g=die(.085);gm=.085;C=[];r=random.Random(3);cp=B._hide(coin(.030,.006));nC=54
    for j in range(nC):a=r.uniform(0,TAU);q=.105*math.sqrt(r.random());C.append((math.cos(a)*q,math.sin(a)*q,-.394+.0052*(j//3)*1.25*(1-q*3.2),r.uniform(-.25,.25),r.uniform(-.25,.25),4+(n*.66)*j/nC,B.link(bpy.data.objects.new('co',cp.data))))
    for i in range(1,n+1):
        a=an(i);bo.rotation_euler=(0,a,0);bo.keyframe_insert('rotation_euler',frame=i);ends=[V((s*.42*math.cos(a),.45,z0+.70-s*.42*math.sin(a))) for s in(-1,1)]
        for o,e in zip(PN,ends):o.location=e;o.keyframe_insert('location',frame=i)
        k=1-.72*S01((i-3)/(n*.62));g.location=ends[0]+V((0,0,-.394));g.scale=(k,)*3;g.rotation_euler.z=.5+i*.006;[g.keyframe_insert(a_,frame=i) for a_ in('location','scale','rotation_euler')]
        for x,y,z,rx,ry,f,o in C:t=(i-f)/24.;dz=max(0,.42-4.9*max(0,t)**2*1.) if t<.30 else 0;o.location=ends[1]+V((x,y,z+(dz if t>=0 else .42)));o.rotation_euler=(rx,ry,0);o.scale=(1,)*3 if t>=-.02 else (.001,)*3;[o.keyframe_insert(a_,frame=i) for a_ in('location','scale')]
    lamp((-.9,-.9,1.9),26,(1,.80,.55),.2);area((1.5,-1.6,2.2),(0,.5,1.1),(1,1),45,(.8,.94,1.))
    shoot(n,lambda u:(mixv((-1.05,-1.55,1.42),(.72,-1.45,1.26),u),mixv((-.10,.45,1.15),(.03,.45,1.12),u),30))
# ================= closed =================
def s32(n):
    l=sky(30,250,4.8,.58,rot=.2);w=yard(n,0.,l,False);m=ironm();keyval(m,'age',[(1,0.),(int(n*.30),.05),(int(n*.92),.62),(n+1,.64)])
    for j,o in enumerate(w):turn(o,n,lambda i,s=(1 if j else -1):s*2.9*(1-(1-min(1,i/(n*.58)))**2.4))
    az0,az1=math.radians(250),math.radians(118)
    for i in range(1,n+1):
        u=S01((i-3)/(n*.97));a=az0+(az1-az0)*u;e=math.radians(30+20*math.sin(math.pi*u)-12*u);l.rotation_euler=V((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))).to_track_quat('Z','Y').to_euler();l.keyframe_insert('rotation_euler',frame=i);l.data.color=(1,.93-.16*u,.82-.34*u);l.data.keyframe_insert('color',frame=i)
    r=random.Random(8);pr=D.drytufts(5,3)+M.ferns();ac=M.thorntrees(3)
    for j in range(240):
        x,y=r.uniform(-9,9),r.uniform(-6.5,8);
        if abs(x)<1.3 and .2<y<2.5:continue
        o=inst(pr[j%len(pr)],(x,y,h(x,y)+(.08 if abs(x)<2.8 and 0<y<5.4 else 0)),r.uniform(0,360));f=int(n*.30)+r.randint(0,int(n*.42));s=r.uniform(1.1,2.3);key(o,1,sc=.001);key(o,f,sc=.001);key(o,f+16,sc=s)
    for x,y,s in((-4.6,-1.4,.55),(4.9,.6,.7),(3.6,-4.2,.42)):o=inst(ac[0],(x,y,0));key(o,1,sc=.001);key(o,int(n*.42),sc=.001);key(o,int(n*.95),sc=s)
    def cam(u):a=math.radians(70-124*u);R=14.4-1.4*u;return (math.sin(a)*R,2.2-math.cos(a)*R,4.3-2.5*u),(0,2.2,9.2),22
    shoot(n,cam)
def s33(n):
    cave((.56,.72,.78),.66,('#1f6672',20.,.85),'#2b7e8a');keyval(bpy.context.scene.world,'fill',[(1,.66)]);mt=rockm('rk',.0,cold=.16);tunnel(-5,46,3.5,2.9,lambda y:1.3*np.sin(np.asarray(y)*.11),mt,.14,.22,11);c=cage(1.9,1.5,2.35);c.location=(.42,2.7,.05);c.rotation_euler.z=.16;w,m=waterpl(-3,3,-6,26,.0,'mwat',('#042a34','#0b525e','#3f98a2'));D.run(m,n,1.4);zw=lambda i:-.06+1.30*S01((i+4)/(n*1.04));[key(w,i,loc=(0,0,zw(i))) for i in range(1,n+1)]
    st=inst(B.stones(3,5,mt,.5)[1],(-.72,.75,.5),30,1.0);rk=cutwall;cd=candle(None,1,lit=False,h=.12);cd.location=(-.70,.60,.98);B.mesh('ldg',*B.box(-.95,.75,-.1,.62,.55,1.02,.86),mt);st.location.z=-.4
    for j,(x,y,z) in enumerate(((.55,1.2,1.0),(-.4,4.,1.4))):D.splashes([(x,y,0.)],n) if 0 else None
    area((1.0,-2.5,2.3),(0,3,.4),(1.4,1.4),60,(.62,.92,1.));lamp((.2,8.5,1.9),240,(.70,.95,1.),.5);lamp((-1.1,-.6,1.7),45,(1,.66,.36),.2)
    shoot(n,lambda u:(mixv((-.25,-2.55,.62),(.20,-2.0,1.80),u),mixv((-.05,1.6,.86),(-.05,1.6,1.06),u),27))
# ================= and that candle? =================
def dimrock(heat=.16,bg=('#4a2c20','#3a221a'),amb=(.66,.58,.56),fill=.50):
    cave(amb,fill,(bg[0],16.,.85),bg[1]);return rockm('rk',heat,e=.8)
def s34(n):
    mt=dimrock();tunnel(-4,46,3.,2.6,lambda y:1.3*np.sin(np.asarray(y)*.12),mt,.14,.18,13);P=person('k1');P.root.location=(.0,.0,0);P.root.rotation_euler.z=math.radians(6);cd=candle(P,n,e=6.5,seed=2);pos=(-.03,-.40,.05)
    def fn(p,i,m,t):g=chest(p,*pos);fist(p,'L',g,.86,(0,-.05,1),None,(.8,.4,-.8));put(P,cd,i,g+V((0,0,.035)));p.hang('R');p.look(g+V((0,0,.10)),.75);p.face(0,0,-8,0,5)
    act(P,1,n,fn,.12);expr(P,[(1,.2),(n,.4)]);bpy.context.scene.frame_set(n//2);bpy.context.view_layer.update();f=cd.matrix_world@V((0,0,.12));print('FLAME',tuple(f));sparks([(-.7,3.,1.7),(.8,5,1.5),(-.3,8,1.6),(.55,11,1.5)],.03,3.)
    shoot(n,lambda u:(tuple(f+V(mixv((.05,-.24,.01),(-.10,-.86,.10),u))),tuple(f+V(mixv((0,0,.0),(.01,.16,.055),u))),40,0,.24+.66*u),fst=2.2,clip=.01)
def s35(n):
    """fingers close on the wick, the flame goes, the candle slides into a fold of the head cloth; the hand lets go"""
    mt=dimrock();w=bpy.context.scene.world;f=at('s35',91.5);keyval(w,'fill',[(1,.50),(f,.50),(f+12,.44),(n+1,.46)]);tunnel(-4,46,3.,2.6,lambda y:1.3*np.sin(np.asarray(y)*.12),mt,.14,.18,13);P=person('k1');P.root.location=(.0,.0,0);P.root.rotation_euler.z=math.radians(6);bpy.context.view_layer.update();fo,S_=fold(P);cd=candle(P,n,e=7.5,seed=2);fl,lp=Q._C[cd.name];key(fl,1,sc=1.);key(fl,f-1,sc=1.);key(fl,f+2,sc=.001);e0=7.5
    for i in range(1,n+1,2):lp.data.energy=e0*(1-S01((i-f+1)/5));lp.data.keyframe_insert('energy',frame=i)
    pos=V((-.02,-.37,.165));WK=.103;W_={}
    def fn(p,i,m,t):
        up=S01((i-f-2)/13);rel=S01((i-f-21)/6);ya=1-S01((i-f-3)/10);p.look(chest(p,*pos)+V((0,0,.10)),.55*ya);p.face(0,3*up,-9*(1-up),0,4)
        g=chest(p,*pos);Qh,Xh=p.g('head');o0=g+V((0,0,.035));ot,dt=tucked(S_);ot=Xh+Qh@ot;dt=Qh@dt;out=Qh@V((.10,-.05,.09));d=V((0,-.05,1)).lerp(dt,S01((i-f-2)/9)).normalized()
        o_=o0.lerp(ot,up)+out*math.sin(math.pi*up)*.9 if up<1 else ot
        put(P,cd,i,o_,tq(d,(1,0,0)));W_[i]=o_+d*WK;put(P,fo,i,Xh,Qh)
        gl=o_+d*(-.035+.100*up)+(Qh@V((.13,-.03,-.03)))*rel;fist(p,'L',gl,.86-.66*rel,tuple(d),None,(.9,.15,-.6))
        k=S01((i-3)/(f-8.));cl=S01((i-f+10)/5);bk=S01((i-f-1)/12);wk=o0+V((0,-.05,1)).normalized()*WK;Q_=p.handq('R',V((.15,-.35,.9)),V((.95,-.10,.25)));c_=dict(idx=.34+.22*cl,thumb=.20+.32*cl);a=V((-.20,-.30,.86)).lerp(wk+V((-.05,0,-.03)),k)
        for _ in range(3 if k>.5 else 0):
            p.arm('R',p.gripwr('R',a,Q_),Q_,V((-.9,.3,-.7)));p.curl('R',.50,**c_);a=a+(wk-tips(p))*S01((k-.5)/.4)
        a=a.lerp(V((-.24,-.24,.74)),bk);p.arm('R',p.gripwr('R',a,Q_),Q_,V((-.9,.3,-.7)));p.curl('R',.50,**c_)
    act(P,1,n,fn,.15);expr(P,[(1,.3),(f,.3),(n,.6)]);sm=smoke((0,0,0),f,n,.20,.34,2,.0042);m_=sm.data.materials[0];keyval(m_,'a',[(f,.34),(f+5,.30),(f+13,.0),(f+22,.0),(f+70,.0)]);bpy.context.view_layer.update();M_=P.root.matrix_world.copy()
    for i,q in W_.items():sm.location=M_@(q*P.h);sm.keyframe_insert('location',frame=i+1)
    k=area((.95,-1.0,1.85),(0,0,1.45),(.4,.6),17,(.45,.82,1.));k2=area((-.75,.95,1.60),(0,0,1.5),(.3,.6),15,(.40,.80,1.))
    for o in(k,k2):
        e=o.data.energy
        for i in range(1,n+1,3):o.data.energy=e*(.35+.65*S01((i-f)/14));o.data.keyframe_insert('energy',frame=i)
    shoot(n,lambda u:(mixv((-.46,-1.22,1.48),(.34,-1.34,1.56),u),mixv((-.01,-.10,1.385),(.03,-.05,1.50),u),41))
def s36(n):
    """he walks on in the dark, one hand on the wall; one man is far ahead; only an outline is left"""
    cave((.50,.68,.78),.50,('#1d4650',17.,.9),'#2c6873');keyval(bpy.context.scene.world,'fill',[(1,.50),(int(n*.35),.44),(n+1,.20)]);cx=lambda y:1.9*np.sin(np.asarray(y)*.080);mt=rockm('rk',.05,cold=.12);tunnel(-5,56,2.7,2.55,cx,mt,.16,.16,17);X=lambda y:float(cx(y));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();sc=bpy.context.scene;rim=[]
    def wall(y,z,s):ok,hit,*_=sc.ray_cast(dg,V((X(y),y,z)),V((s,0,0)));return hit.x if ok else X(y)+s*1.25
    gy=np.arange(-1,16,.15)
    for j,(kd,y0,d,s) in enumerate((('k1',.75,4.2,1),('k3',6.3,4.0,-1))):
        wx=np.array([wall(y,1.30,s) for y in gy]);wx=np.convolve(np.pad(wx,3,'edge'),np.ones(7)/7,'valid');WX=lambda y,wx=wx:float(np.interp(y,gy,wx));foot=lambda y,s=s,WX=WX:WX(y)-s*.56;SD='R' if s>0 else 'L'
        P=person(kd);ys=np.linspace(y0,y0+d,n+1);pa=[(foot(y),y,0) for y in np.linspace(y0,y0+d,9)];cd=None
        if j==0:bpy.context.view_layer.update();fo,S_=fold(P);cd=candle(P,1,lit=False)
        def fn(p,i,P=P,j=j,cd=cd,ys=ys,s=s,SD=SD,WX=WX,foot=foot):
            y=ys[min(i,n)];a=math.atan2(foot(y+.19)-foot(y-.19),.38);R_=Matrix.Rotation(-math.pi+a,3,'Z');yy=y+.27;w=V((WX(yy)+s*.012,yy,1.30));l=R_@(w-V((foot(y),y,0)));l=V(tuple(l))/P.h;Qh=p.handq(SD,V((0,-.90,-.42)),V((0,-.42,.90)));p.hang('L' if SD=='R' else 'R',8,4*math.sin(i*.22),18);p.arm(SD,p.gripwr(SD,l,Qh),Qh,V((-.5*s,.5,-.9)));p.curl(SD,.06,thumb=.05,spread=4);p.add('neck',Rx(3));p.face(0,0,0)
            if cd:Qq,X_=p.g('head');o_,d_=tucked(S_);put(P,cd,i,X_+Qq@o_,Qq@tq(d_,(1,0,0)));put(P,fo,i,X_,Qq)
        walk(P,n,pa,fn)
        r1=lamp((0,0,0),170 if j==0 else 230,(.50,.88,1.),.25);r2=lamp((0,0,0),130 if j==0 else 170,(.50,.88,1.),.25);rim+=[r1,r2];cl=bpy.data.collections.new('lit%d'%j);[cl.objects.link(o) for o in [P.body]+([cd,fo] if cd else [])]
        for o in(r1,r2):o.light_linking.receiver_collection=cl
        for i in range(1,n+1,2):
            y=ys[i];x=foot(y);key(r1,i,loc=(x-s*.75,y+1.15,1.95));key(r2,i,loc=(x+s*.10,y+1.0,2.15))
            for o,e in((r1,170 if j==0 else 230),(r2,130 if j==0 else 170)):o.data.energy=e*(1-.35*S01((i-n*.3)/(n*.6)));o.data.keyframe_insert('energy',frame=i)
    l=lamp((X(21),21,1.7),420,(.45,.85,1.),.8);l2=lamp((.0,-1.6,2.1),26,(.55,.85,1.),.4)
    for o,a,b in((l,1.,.7),(l2,1.,.0)):
        e=o.data.energy
        for i in range(1,n+1,3):o.data.energy=e*(a+(b-a)*S01((i-n*.20)/(n*.72)));o.data.keyframe_insert('energy',frame=i)
    shoot(n,lambda u:(mixv((-.30,-2.15,1.56),(-.46,-2.3,1.42),u),mixv((.72,3.2,1.16),(.55,5.0,1.16),u),30))
if __name__=='__main__':
    a=B.args();mode=a[0]
    for s in a[1:]:
        s,_,fx=s.partition('@');t=time.time();B.reset(3);M._L.clear();n=N_(s)
        try:
            globals()[s](n);D.air();B.setup((4 if mode=='draft' else 20) if mode!='film' else 12,blur=mode=='film')
            if mode=='draft':bpy.context.scene.eevee.shadow_pool_size='128';bpy.context.scene.eevee.shadow_resolution_scale=.5;bpy.context.scene.eevee.gi_irradiance_pool_size='16'
            if mode!='film':
                for i,k in ([(x,int(x)) for x in fx.split(',')] if fx else [(0,2),(1,n//2),(2,n-1)]):t1=time.time();B.still(f'kg-{s}-{i}',k,30);print('FRAME',s,k,'of',n,round(time.time()-t1,1),'s',flush=True)
            else:B.film(DIR+'/'+s,1,n)
            print('SHOT',s,n,'frames',round(time.time()-t,1),'s',flush=True)
        except Exception as e:
            import traceback;traceback.print_exc();print('FAILED',s,e,flush=True)
