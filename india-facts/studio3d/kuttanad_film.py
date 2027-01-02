"""Kuttanad, Kerala: fields on the bottom of a lake, taken back from the water every year. python3 kuttanad_film.py -- draft|still|film <shot> [<shot> ...]
Shot times are raw narration seconds (episodes/kerala-02-kuttanad/words.txt); the film runs at TEMPO. draft s05@12,30 = only those frames.
CAMERA PLAN  (seconds are final; size / height / direction / move / what changes)
s01 3.4 wide, full / water level to high to eye level / forward, then to the right  | flies behind the boat, over the wall, down into the field | the field opens below the boat
s02 3.2 wide cut / eye level / from the front, slides right      | truck_r            | boat goes out high, farmer comes in low
s03 2.0 insert, full / low / along the cut, left to right        | fly through        | water, poles, sand, twigs, clay, then the farmer
s04 2.1 full / worm's eye / from the furrow, up                  | worm_rise          | a sailing boat passes over the farmer's head
s05 3.4 wide / straight down                                     | birds_eye          | water rises, the field is a lake again, the wall sinks
s06 1.8 extreme wide / rising / from behind                      | extreme_wide       | bamboo marks stand up one by one to the horizon
s07 2.0 full / from the water up / front                         | pedestal           | two blows, the pole goes down
s08 2.1 wide / low to high / from behind left                    | crane_up           | two rows of poles land, mats unroll
s09 1.5 wide / water level / straight ahead                      | point of view: a boat in the lane | mats close on both sides
s10 2.3 full / under water, downwards / from behind              | behind_follow      | from the bright surface to the bottom
s11 1.4 extreme close-up / low / from the side                   | extreme_close      | hands break a lump of clay out
s12 1.4 close-up / high angle / front                            | close_up, push in  | he bursts out of the water, clay falls into the boat
s13 2.1 medium / high to middle / front                          | crane_down         | sand, twigs, clay rise in the lane
s14 2.4 extreme wide / low to sky / turning round                | spiral_up          | the ring closes
s15 2.5 close-up / eye level / front                             | rack focus         | his face, then the water behind him
s16 1.4 full / hero low / walks left                             | hero_low           | planks fly in and lock into a wheel
s17 2.9 full / water level to middle / from the right            | tilt_up            | wheel turns, two men one above the other give its size
s18 2.5 extreme close-up to full / middle to high / from the side to the front | pull_reveal | from the feet to all fourteen
s19 1.9 wide / water level / from the lake                       | ground level       | water crosses the wall
s20 4.2 full / high / round the wheel                            | full_360 (240 degrees) in one long take | day, lamps, day; the water inside sinks
s21 1.7 wide / eye level / the head turns left to right          | panorama_r         | wet bed turns green round the camera
s22 1.6 insert to wide / low to high / backwards                 | pull_reveal        | from one footprint to the people leaving
s23 3.1 close-up / eye level / along the faces                   | close_up, track    | each one looks at us
s24 2.1 extreme close-up / high angle / down                     | extreme_close, tilt| grain fills the cloth, one more knot
s25 2.9 medium to extreme wide / low to sky / backwards          | crane_up           | wheel stops, engine turns, new rings rise far out
s26 1.8 wide / water level, tilted / along the wall              | dutch              | rain, the lake comes over the top
s27 2.5 extreme wide / very high / turns right                   | high_drift, orbit_r| the field fills up
s28 2.6 sky to full / low / the head goes down                   | tilt_down          | cloud leaves, bed appears, seed flies
s29 3.4 insert to wide cut / low / sideways and back             | dolly out          | seepage, ditch, pump, back to the lake
s30 2.4 insert to wide / low / back                              | vertigo            | a small hole, then the wall opens
s31 1.8 wide / water level / forward                             | follows the water  | people carry things up, a lamp goes to a higher shelf
s32 2.7 extreme close-up to close-up / low to eye level / front  | pedestal           | hands press clay, then his face
s33 2.4 wide cut / rising / to the right                         | one year in one move | green, flood, green
s34 2.9 extreme wide / low to sky / backwards                    | extreme_wide, rise | many fields like bowls in the lake"""
import sys,os,math,random,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,kuttanad as K_
from lib import V
from mathutils import Matrix,Quaternion
from kuttanad import *
W=K_
TEMPO=1.17;FPS=24;DIR='kf-kuttanad'
T=[('s01',0),('s02',4.0),('s03',7.72),('s04',10.04),('s05',12.5),('s06',16.5),('s07',18.6),('s08',20.92),('s09',23.32),('s10',25.08),('s11',27.8),('s12',29.4),('s13',31.0),('s14',33.4),('s15',36.2),('s16',39.16),('s17',40.76),('s18',44.2),('s19',47.1),('s20',49.32),('s21',54.2),('s22',56.2),('s23',58.08),('s24',61.68),('s25',64.16),('s26',67.56),('s27',69.64),('s28',72.6),('s29',75.64),('s30',79.6),('s31',82.44),('s32',84.6),('s33',87.8),('s34',90.65),('end',94.1)]
F={a:(round(t/TEMPO*FPS),round(T[i+1][1]/TEMPO*FPS)) for i,(a,t) in enumerate(T[:-1])}
N=lambda s:F[s][1]-F[s][0]
RAW=dict(T)
def at(s,raw):return max(1,min(N(s),int((raw-RAW[s])/TEMPO*FPS)+1))          # frame inside shot s of a raw narration time
def glide(u):"""slow start, glide, soft landing; never quite still""";u=max(0.,min(1.,u));s=u*u*u*(u*(6*u-15)+10);return .14*u+.86*s
def shot(n,keys,fstop=None,e=glide,focus=None,clip=.04):
    """one smooth move. keys=[(k 0..1, position, target, lens, roll)]; every number runs on a curve that never overshoots. focus=[(k, metres)] = rack focus"""
    c=B.cam(keys[0][3],fstop);c.data.clip_start=clip;c.data.clip_end=20000;ks=[(k,*p,*t,l,(r[0] if r else 0.)) for k,p,t,l,*r in keys];cv=[H.curve([(q[0],q[j]) for q in ks]) for j in range(1,9)];fc=H.curve(focus) if focus else None
    for f in range(1,n+2):
        k=(f-1)/max(1,n-1);u=e(k);v=[g(u) for g in cv];c.data.lens=v[6];B.look(c,v[:3],v[3:6],math.radians(v[7]))
        if fstop:
            if fc:c.data.dof.focus_distance=fc(k)
            c.data.dof.keyframe_insert('focus_distance',frame=f)
        c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_quaternion',frame=f);c.data.keyframe_insert('lens',frame=f)
    return c
def orbit(n,c,ks,lens,**k):
    """ks=[(k, azimuth in degrees (0 = camera on the -y side, + to the right), height, radius, aim height)] round the point c"""
    return shot(n,[(k_,(c[0]+math.sin(math.radians(a))*r,c[1]-math.cos(math.radians(a))*r,z),(c[0],c[1],ah),lens) for k_,a,z,r,ah in ks],**k)
lin=lambda k:k
def bump(i,a,b,c,d):return S01((i-a)/max(1,b-a))*(1-S01((i-c)/max(1,d-c)))
def setup_(n,cut=None,sky=W.day,lk={},aim=(2,2),R=17.,grass=.8,mats=True,poles=True,rice_=True,hh=.52,shore_=True,level=None,wet=.35,green=1.,box=MAIN,near=12.,clear=None,band=None,pal=5,tufts=True,top=.40,rb=None,sk=420,fine=.34,breach=None,lakez=0.,wl=.06):
    """the finished set. returns a dict of what can be keyed"""
    o={};o['sun']=sky(n=n,**lk) if sky in(W.day,W.gold) else sky(n,**lk) if sky else None;pt=rect(*box,cut=cut,at=aim,near=R,fine=fine);o['path']=pt;o['lake']=lake(n,pt,z=lakez);o['wall']=wallmesh(pt,mat=claym('clay%d'%int(grass*10),grass,wl=wl),breach=breach)
    if poles:o['poles']=polerows(pt,.60,top,at=aim,R=R*1.5)
    if mats:o['mat']=matrow(pt,-(LANE+.17),z1=.10,at=aim,R=R)
    m=fieldm(wet=wet,green=green if rice_ else 0.);o['fm']=m;field(box,cut,(max(aim[0],0)+5,aim[1]+(6 if cut is not None else 0)),12.,.14,m)
    if rice_:o['rice']=rice(box,cut,(max(aim[0],0)+4,aim[1]+(4 if cut is not None else 0)),near,hh,clear,band=band)
    if level is not None:o['in']=inside(n,level,box,cut)
    if grass and tufts:tuftsn(pt,260,aim,R)
    if shore_:shore(n,k=sk)
    if pal:
        r=random.Random(9);c=[q for q in along(pt,6.,.2) if math.hypot(q[0]-aim[0],q[1]-aim[1])>17];wallpalms(n,[(x,y,.1) for x,y,_ in c if r.random()<pal/10.])
    return o
def farmer(n,path,kind='far',tool_=True,turn=0.,pitch=0.,**k):
    """walks with a spade on the shoulder; path in world metres"""
    P=person(kind,**k);ho=M.shoulder(P,.3) if tool_ else None
    def fn(p,i):
        if ho:ho(p,i)
        p.hang('L',9,3+10*math.sin(i*.24),22);p.set('neck',Rz(turn*.45),Rx(3-pitch*.4));p.set('head',Rz(turn*.5),Rx(-pitch*.5));p.face(0,turn*.1,0,0,2)
    walk(P,n,path,fn);expr(P,[(1,.3),(n,.6)]);return P
# ================= the hook =================
def s01(n):
    setup_(n,lk=dict(az=205,elev=50,rot=.35),aim=(1,-1),R=20,near=13);R=vallam(cargo='straw');sail(R,(-2.75,-9.0),(-2.6,3.0),n);wake(R);poler(R,(0,2.25,R['deck']),0,n,'k1');z=lambda y:hfl(4.3,y)
    farmer(n,[(4.35,6.4,z(6)),(4.30,1.6,z(1.6))],turn=-16,pitch=8);egrets(n,[(8.2,5,FIELD),(9.5,8,FIELD),(7.5,11,FIELD)])
    shot(n,[(0,(-3.3,-17.5,1.25),(-2.4,-6.0,.7),30),(.34,(-.1,-14.6,3.9),(-.2,-3.0,-.5),28),(.68,(4.1,-11.2,3.2),(1.2,.3,-.9),27),(1,(6.9,-7.9,1.75),(1.5,1.9,-.95),26)])
def slice_(n,sky=W.day,lk={},**k):
    o=setup_(n,cut=0.,sky=sky,lk=lk,**{**dict(aim=(0,3),R=17),**k});o['wf']=cutface();run(o['wf'],n,1.);return o
def s02(n):
    slice_(n,lk=dict(az=200,elev=46,rot=.1),pal=0);R=vallam(cargo='straw');sail(R,(-2.35,2.1),(-2.25,5.4),n);wake(R);poler(R,(0,2.3,R['deck']),0,n,'k1');z=lambda y:hfl(4.3,y);farmer(n,[(4.35,9.4,z(9.4)),(4.15,5.2,z(5.2))],turn=-22,pitch=10);egrets(n,[(7,9,FIELD),(8.6,12,FIELD)])
    shot(n,[(0,(-2.3,-10.2,1.0),(-.25,0,-.75),29),(1,(1.25,-9.6,.45),(.24,0,-.70),29)])
def fishes(n,pts,seed=2,y=-.03):
    """small fish gliding in the plane of the cut: pts=[(x0,z0,x1,z1,size)]"""
    k=K();m=PL('fishb','#d9dfc8',.35);k.add(B.ball(0,0,0,.13,.022,.045,12,8),m);k.add(([(-.11,0,0),(-.19,0,.045),(-.17,0,0),(-.19,0,-.045)],[(0,1,2,3),(3,2,1,0)]),PL('fisht','#7a8a5a',.5));k.add(B.ball(.095,-.02,.010,.009,.005,.009,8,6),PL('fishe','#101010',.2));p=B._hide(k.build('fishy',True))
    for j,(a,b,c,d,s) in enumerate(pts):
        o=inst(p,(a,y,b),0,s);fl=1 if c>a else -1;o.scale=(s*fl,s,s)
        for f in range(1,n+3,2):u=f/n;o.location=(a+(c-a)*u,y,b+(d-b)*u+.02*math.sin(f*.3+j));o.rotation_euler=(0,0,.22*math.sin(f*.9+j));o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
def s03(n):
    slice_(n,lk=dict(az=195,elev=40,strength=5.6),shore_=False,pal=0,near=8);fishes(n,[(-3.1,-.8,-1.9,-1.0,1.),(-2.6,-1.35,-3.4,-1.2,.8),(-2.2,-.5,-1.7,-.62,.7)]);z=hfl(4.9,.5);farmer(n,[(6.3,.55,hfl(6.3,.5)),(4.7,.42,z)],tool_=True)
    shot(n,[(0,(-2.75,-2.55,-.55),(-2.35,0,-.85),30),(1,(4.45,-2.75,-1.30),(4.15,0,-1.22),30)],e=lambda u:.5*glide(u)+.5*u)
def s04(n):
    setup_(n,lk=dict(az=150,elev=52,rot=.5),aim=(2,1),R=17,clear=lambda x,y:-1.9<y<1.3 and x<9.2,green=.25,wet=.8);R=vallam(11.5,hood=True,W=2.2,D_=1.25,hh=2.1,sail_=True);sail(R,(-2.7,-.2),(-2.7,6.4),n);poler(R,(0,3.9,R['deck']+.25),0,n,'k1',L=5.4);P=person('far');Q.on(P,(4.75,1.05,hfl(4.75,1)),40);ho=M.shoulder(P,.3);L=local(4.75,1.05,FIELD,40,P.h)
    def fn(p,i,m,t):ho(p,i);p.hang('L',9,4,20);p.look(L((-2.,-2.6+7*i/n,1.1)),.9,75);p.face(0,0,0,0,6)
    act(P,1,n,fn,.3);expr(P,[(1,.3),(n,.9)]);shot(n,[(0,(8.0,-2.9,-1.93),(3.3,1.1,-.30),25),(1,(7.5,-2.5,-1.62),(3.1,1.2,.70),24)])
def lift(obs,ks,name='lift'):
    """several objects rise or sink together: ks=[(frame,z)]"""
    e=empty(name)
    for o in obs:
        if o.parent is None:o.parent=e
    zkeys(e,ks);return e
def s05(n):
    o=setup_(n,lk=dict(az=230,elev=52),aim=(3,3),R=18,near=16,level=-2.8,pal=0,shore_=False);a,b=3,int(n*.50);zkeys(o['in'],[(1,-2.35),(a,-2.30),(int(n*.24),-1.45),(b,-.012),(n+1,-.012)]);lift([o['wall'],o['mat']]+o['poles']+[q for q in bpy.data.objects if q.name.startswith('tf')],[(1,0),(int(n*.36),0),(int(n*.58),-1.05),(n+1,-1.05)])
    o['lake'].hide_render=True;o['lake']=lake(n,o['path'],inner=-.6)
    o['in'].data.materials[0]=o['lake'].data.materials[0]
    R=vallam(cargo=None);sail(R,(-7.4,-4.8),(4.6,5.6),n,yaw=math.radians(131));wake(R);poler(R,(0,2.3,R['deck']),0,n,'k2');z=lambda y:hfl(4.3,y)
    shot(n,[(0,(2.9,2.2,17.5),(2.9,3.6,-1),30,-10),(1,(2.2,2.4,12.0),(2.2,3.4,0),30,12)])
# ================= the wall =================
def openlake(n,lk={},z=0.,**k):
    s=W.day(n=n,**lk);m=lakem();o=fastmesh('lake',[(-5000,-5000,z),(5000,-5000,z),(5000,5000,z),(-5000,5000,z)],[(0,1,2,3)],m);run(m,n,1.);shore(n,**k);return o
def idle(P,n,fn,smile=(.2,.4)):act(P,1,n,fn,.3);expr(P,[(1,smile[0]),(n,smile[1])]);return P
def s06(n):
    openlake(n,dict(az=225,elev=44,rot=.75,cloud=1.),R=210,k=520);k=K();m=PL('bamb','#a5834a',.5,bump=.2,scale=10);k.add(B.tube((0,0,-2.5),(.03,0,2.6),.045,.03,8),m);k.add(([(0.03,0,2.55),(.03,0,2.05),(.75,0,2.25)],[(0,1,2),(2,1,0)]),PL('flagy','#e0a21a',.8));p=B._hide(k.build('mark',True))
    for j in range(13):
        y=-4+j*7.5;x=1.2;q=inst(p,(x,y,0),0,1.);f=2+int((n*.72)*(j/12)**.85)
        for a_,z in((1,-3.2),(f,-3.2),(f+8,.12),(f+12,0),(n+1,0)):q.location.z=z;q.keyframe_insert('location',index=2,frame=a_)
    for (a,b),(c,d),kd in(((-1.6,-3.5),(-.9,6.0),'k1'),((4.6,12),(4.0,22),'k2')):R=vallam();sail(R,(a,b),(c,d),n);wake(R);poler(R,(0,2.3,R['deck']),0,n,kd);q=person('k7' if kd=='k1' else 'k3');Q.on(q,(0,-1.2,R['deck']),20,R);idle(q,n,lambda p,i,m,t:None)
    birds(n,(0,18,9),9,12);shot(n,[(0,(-7,-25,2.0),(1.5,8,4.2),27),(1,(-1.6,-21,5.2),(1.2,10,1.6),27)])
def s07(n):
    openlake(n,dict(az=150,elev=46,rot=.2));pr=poleproto();ev=20;hits=[12,32]
    zz=lambda f:1.36-sum(.20*S01((f-h_)/2.5) for h_ in hits);p0=inst(pr,(0,0,1.36),0)
    for f in range(1,n+2):p0.location=(0,0,zz(f)+0);p0.rotation_euler=(.012*math.sin(f*.9)*math.exp(-min([f-h_ for h_ in hits if f>=h_] or [99])/4.),0,0);p0.keyframe_insert('location',frame=f);p0.keyframe_insert('rotation_euler',frame=f)
    for y in(.62,1.24,1.86,2.48,3.1):inst(pr,(.02*math.sin(y*9),y,.45),y*50)
    for s in(-1,1):R=vallam(seed=s);R.location=(s*1.35+.15,.3,0);R.rotation_euler.z=math.radians(4*s)
    k=K();wd=PL('vwood2','#5b3822',.6,bump=.4,scale=16);[k.add(B.box(0.,.30+j*.31,.44,3.4,.27,.05),wd) for j in range(3)];k.build('deckp');dz=.49
    P=person('k6');Q.on(P,(.0,.86,dz),0);hammer(P,n,(0.,-.86,1.36-dz-.10),ev);expr(P,[(1,0),(n,.2)],'stern')
    q=person('k7');Q.on(q,(-.86,.42,dz),62);L=local(-.86,.42,dz,62,q.h)
    def fq(p,i,m,t):
        lean(p,15,.03)
        for S_,x,z in(('R',-1,.72),('L',1,.50)):g=L((-.10,.0+.0*x,dz+z-.10));palm(p,S_,g+V((x*.045,0,0)),(-x*.5,-1,.1),False,.5)
        p.look(L((.0,0,1.5)),.6);p.face(.4 if any(0<=i+1-h_<4 for h_ in hits) else 0,0,0,0,0)
    idle(q,n,fq)
    for j,h_ in enumerate(hits):D.spray((0,0,.03),n,.013,80,(0,0,1.6),1.9,h_,j+1,life=15)
    shot(n,[(0,(-1.15,-3.35,.20),(-.06,.2,.95),31),(1,(.75,-3.0,2.0),(-.10,.4,1.22),31)])
def s08(n):
    o=setup_(n,lk=dict(az=205,elev=46,rot=.15),aim=(0,4),R=16,mats=False,poles=False,rice_=False,level=-.004,pal=0,grass=0,green=0) if 0 else None;openlake(n,dict(az=205,elev=46,rot=.15));pr=poleproto();r=random.Random(4);pt=(np.stack([np.zeros(90),np.linspace(-4,40,90)],1),np.tile([1.,0.],(90,1)),False)
    for s in(-1,1):
        for j in range(70):
            y=-3.6+j*.60;q=inst(pr,(s*LANE+r.uniform(-.02,.02),y,0),r.uniform(0,360));f=-14+int(n*.50*(j/40)**.8)+(3 if s>0 else 0);z=.42+r.uniform(-.06,.06)
            for a_,b in((f-1,3.4),(f+8,z-.06),(f+12,z)):q.location.z=b;q.keyframe_insert('location',index=2,frame=a_)
            for a_,h_ in((-20,True),(f-1,False)):q.hide_render=h_;q.keyframe_insert('hide_render',frame=a_)
    k=K();m=matm('rollm');k.add(B.tube((0,0,-.55),(0,0,.62),.20,n=18),PL('rollmat','#c09a54',.85,bump=1.,scale=30));roll=B._hide(k.build('roll',True))
    for s in(-1,1):
        mt=matm('bm%d'%s);a=matrow(pt,s*(LANE+.16),z1=.26,mat=mt,name='mt%d'%s);lead=lambda f,s=s:2.2+(f/n)*12.5+(0 if s<0 else 1.4);keyval(mt,'front',[(1,lead(1)),(n+1,lead(n+1))]);q=inst(roll,(0,0,0),0,1.)
        for f in range(1,n+2):q.location=(s*(LANE+.30),-4+lead(f),.0);q.rotation_euler=(0,0,-s*f*.32);q.keyframe_insert('location',frame=f);q.keyframe_insert('rotation_euler',frame=f)
        R=vallam(seed=s+2);x=s*(LANE+1.25)
        for f in range(1,n+2):R.location=(x,-4+lead(f)+.9,.02*math.sin(f*.13));R.rotation_euler=(0,.02*math.sin(f*.1),math.pi);R.keyframe_insert('location',frame=f);R.keyframe_insert('rotation_euler',frame=f)
        wake(R);P=person('k5' if s<0 else 'k2');P.root.parent=R;P.root.location=(s*.16,1.0,R['deck']);P.root.rotation_euler=(0,0,math.radians(180-s*(-58)))
        def fn(p,i,m,t,s=s):
            lean(p,26,.06,.02);w=.05*math.sin(i*.35)
            for S_,x_ in H.SD:palm(p,S_,V((x_*.15,-.50+w*x_,.62+.05*x_)),(-x_*.3,-1,-.1),False,.45)
            p.look(V((.1,-2.2,.9)),.5)
        act(P,1,n,fn,.2);expr(P,[(1,.2),(n,.6)]);poler(R,(0,-2.3,R['deck']),0,n,'k3' if s<0 else 'k8')
    shot(n,[(0,(-3.9,-8.2,1.1),(.1,2.0,.3),30),(1,(-3.3,-5.6,3.3),(.2,6.0,-.35),30)])
def s09(n):
    openlake(n,dict(az=190,elev=58,rot=.6));pr=poleproto();r=random.Random(4);pt=(np.stack([np.zeros(90),np.linspace(-6,44,90)],1),np.tile([1.,0.],(90,1)),False)
    for s in(-1,1):
        for j in range(46):inst(pr,(s*LANE+r.uniform(-.02,.02),-5.5+j*1.05,.95+r.uniform(-.08,.08)),r.uniform(0,360))
        mt=matm('bm%d'%s);matrow(pt,s*(LANE+.13),z1=.78,mat=mt);keyval(mt,'front',[(1,8.2),(int(n*.85),34),(n+1,40)])
    k=K();[k.add(B.tube((-1.25,y,.62),(1.25,y,.62),.045,n=8),PL('bamb','#a5834a',.5,bump=.2,scale=10)) for y in(6.5,12.5,18.5)];k.build('tie')
    R=vallam(W=1.05);sail(R,(0,12.0),(0,7.6),n,yaw=0);P=poler(R,(0,-1.2,R['deck']),0,n,'k7');expr(P,[(1,.5),(n,.9)])
    shot(n,[(0,(-.10,-4.2,.42),(.0,4,.62),21),(1,(.08,.2,.66),(0,9,.80),21)])
# ================= under water =================
def under(n,lk=None,bed=True,D_=6.5,rays=9,at_=(0,0),x=7,top='#a8fff0'):
    Q.undersea(n,62,160,4.6,'#1c8f8a','#0a4f58',top,surf=0.,**(lk or {}));D.AIR.update(D=D_,col='#1f918c',e=.62)
    if bed:bedland(-x,x,-5,9,.12);r=random.Random(3);B.scatter(B.stones(5,8,claym('bclay',cols=('#4a3128','#74503e','#9c7058'),wl=-9),.5),[(r.uniform(-4,4),r.uniform(-1,8),BED-.02) for _ in range(90)],'bl',.08,.34,2);weeds([(r.uniform(-4.5,4.5),r.uniform(1.2,8.5)) for _ in range(46)],n)
    if rays:Q.shafts_light(n,at_,rays,4,.0,BED-.1)
def weeds(pts,n,seed=3):
    """long soft water plants that sway"""
    r=random.Random(seed);ms=[PL('wd%d'%i,c,.6) for i,c in enumerate(('#2f7a3a','#5a9a3c','#1f5f3a'))];out=[]
    for k_ in range(4):
        k=K()
        for b in range(12):
            a=r.uniform(0,TAU);h_=r.uniform(.5,1.15);o=r.uniform(.05,.25);w=.014;q=[V((math.cos(a)*o*t*t+.03*math.sin(t*7+b),math.sin(a)*o*t*t,h_*t)) for t in np.linspace(0,1,7)];v=[];[v.extend([tuple(c+V((-w*(1-i/8),0,0))),tuple(c+V((w*(1-i/8),0,0)))]) for i,c in enumerate(q)];k.add((v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(6)]),ms[b%3])
        out.append(B._hide(k.build('weed%d'%k_)))
    for j,(x,y) in enumerate(pts):
        o=inst(out[j%4],(x,y,BED+.0),0,r.uniform(.7,1.2));a=r.uniform(0,6);ph=r.uniform(0,6)
        for f in range(1,n+6,6):o.rotation_euler=(.10*math.sin(f*.06+ph),.14*math.sin(f*.05+ph),a);o.keyframe_insert('rotation_euler',frame=f)
def s10(n):
    """behind him, from the bright surface down to the clay"""
    under(n,D_=7.5,at_=(0,2));P0=lambda f:V((.0,-2.2,-.86)).lerp(V((.05,.55,-1.56)),glide((f-1)/(n-1)));dr=lambda f:V((0,.90,-.42)).lerp(V((.02,.62,-.78)),S01((f-1)/(n*.5))).lerp(V((.0,.80,-.60)),S01((f-n*.6)/(n*.4))).normalized();D1=person('dv')
    def M_(f):d=dr(f);z=d;y=(V((0,0,1))-z*z.z).normalized();x=y.cross(z);R_=Matrix((x,y,z)).transposed().to_4x4();R_.translation=P0(f)-d*.95*D1.h;return R_
    def hnd(f,s_):
        d=dr(f);a=P0(f)+d*(.62+.20*math.cos(f*.24))+V((s_*(.26-.16*math.cos(f*.24)),0,-.06));return a.lerp(V((.05+s_*.15,1.12,BED+.16)),S01((f-n*.72)/(n*.24)))
    Q.swim(D1,1,n,M_,lambda f:hnd(f,1),lambda f:hnd(f,-1),look=lambda f:P0(f)+dr(f)*3,kick=.5);Q.bubbles(lambda f:P0(f)+V((.10,.25,.10)),n,3,2,.018,1.0,-.02);r=random.Random(5)
    for i in range(90):
        o=B.link(bpy.data.objects.new('bb',bpy.data.objects['bub'].data));p=V((r.uniform(-.5,.5),r.uniform(-3.0,-1.2),r.uniform(-.9,-.1)));s_=r.uniform(.008,.040);o.visible_shadow=False;f0=r.randint(1,8)
        for f,k_ in((f0-1,.0),(f0,1.),(f0+12,.8),(f0+22,0.)):o.scale=(s_*k_,)*3;o.location=p+V((0,0,min(.0-p.z,.035*(f-f0))));o.keyframe_insert('scale',frame=f);o.keyframe_insert('location',frame=f)
    cl=claylump(.2,4);cl.location=(.05,1.18,BED+.06);Q.fish(n,(1.3,3.4,-1.2),9,1.5,4,('#d9dfc8','#9fb08a'));shot(n,[(0,(1.45,-4.1,-1.05),(.0,-2.5,-.30),26,-4),(.5,(.8,-2.9,-.62),(.02,-.1,-1.05),26,2),(1,(-.55,-1.5,-1.28),(.05,1.0,-1.90),27,0)])
def claylump(r=.15,seed=1):
    k=K();m=claym('bclay',cols=('#4a3128','#74503e','#9c7058'),wl=-9);q=random.Random(seed);k.add(B.ball(0,0,0,r,r*.78,r*.66,18,12),m);[k.add(B.ball(q.uniform(-.6,.6)*r,q.uniform(-.5,.5)*r,q.uniform(-.3,.4)*r,r*.42,r*.36,r*.34,12,8),m) for _ in range(7)];o=k.build('clump',True);return o
def silt(pos,n,f0,seed=2,col='#8a6a54',k=16,a=.16,r0=.10):D.dust(pos,f0,f0+10,k,r0,seed,col,a,(.05,-.04),.10,(26,44))
def s11(n):
    under(n,D_=8.,at_=(0,1),rays=7);P=person('dv');f=int(n*.42);c=V((.0,-.05,BED+.12));cl=claylump(.155)
    pit=B.mesh('pit',*B.lathe(0,-.05,[(.30,BED+.10),(.20,BED+.09),(.12,BED-.02),(.01,BED-.05)],24),claym('bclayd',cols=('#33211b','#573a2e','#7a5644'),wl=-9),True)
    bm=B.mesh('mnd',*B.lathe(0,-.05,[(.62,BED-.06),(.46,BED+.05),(.34,BED+.10),(.20,BED+.115),(.005,BED+.12)],36),claym('bclay',cols=('#4a3128','#74503e','#9c7058'),wl=-9),True)
    L=lambda i:c+V((0,-.02,.26*S01((i-f)/(n-f))))
    M_=lambda fr:Q.lookmat((1.42+.01*math.sin(fr*.2),.16,-1.12+.10*S01((fr-f)/n)),(-.86,-.06,-.50),(-.46,-.30,-.84))
    Q.swim(P,1,n,M_,lambda fr:L(fr)+V((.02,.13+.05*(1-S01(fr/f)),.02+.08*(1-S01(fr/(f*.7))))),lambda fr:L(fr)+V((.02,-.13-.05*(1-S01(fr/f)),.02+.08*(1-S01(fr/(f*.7))))),look=lambda fr:L(fr)+V((0,0,-.05)),kick=.25);expr(P,[(1,.1),(n,0)],'stern')
    for i in range(1,n+2):cl.location=L(i);cl.rotation_euler=(.1*math.sin(i*.1),0,.15);cl.keyframe_insert('location',frame=i);cl.keyframe_insert('rotation_euler',frame=i)
    silt((.0,-.1,BED+.16),n,int(f*.5),2);silt((.18,-.2,BED+.14),n,f,4);Q.bubbles(lambda fr:(.04,.30,-1.35),n,4,3,.010,1.,-.02)
    shot(n,[(0,(-.62,-1.45,-1.72),(.08,.02,-2.02),34),(1,(-.25,-1.35,-1.52),(.10,.05,-1.82),34)],fstop=5.6)
def s12(n):
    openlake(n,dict(az=215,elev=40,strength=5.6,rot=.3));R=vallam(cargo='clay');R.location=(.88,.55,0);X0,Y0,A_=-.17,-.05,34
    P=person('dv2');P.root.location=(X0,Y0,0);P.root.rotation_euler.z=math.radians(A_);cl=claylump(.125);fd=int(n*.66);zt=lambda i:-2.05+1.0*S01((i+3)/12)-.05*S01((i-14)/8)+.02*math.sin(i*.25);L=local(X0,Y0,0,A_,P.h);q0,q1,q2,q3=V((-.10,-.55,.10)),V((-.02,-.46,.60)),V((.40,-.24,.56)),V((.66,-.10,.40));pq=H.curve
    G=lambda i:q0.lerp(q1,S01((i-2)/10)).lerp(q2,S01((i-11)/(fd-12)))
    for i in range(1,n+2):P.root.location.z=zt(i);P.root.keyframe_insert('location',index=2,frame=i);q=G(i) if i<fd else q2.lerp(q3,((i-fd)/5)**1.6) if i<fd+5 else q3;cl.location=q;cl.rotation_euler=(.2*i/n,.5*S01((i-fd)/6),0);cl.keyframe_insert('location',frame=i);cl.keyframe_insert('rotation_euler',frame=i)
    def fn(p,i,m,t):
        u=G(min(i+1,fd))-V((.10,.05,.05))*S01((i+1-fd)/6);g=L(V((u.x,u.y,u.z-zt(i+1))));op=S01((i-fd)/4)
        for S_,x in H.SD:palm(p,S_,g+V((x*(.120+.05*op),.02,-.02)),(-x*.3*(1-op),-.9,.35),False,.5-.3*op)
        k=S01((i-fd+4)/7);p.look(L(V((-.7,-2.4,.9))).lerp(L(V((.6,-.3,.35-zt(i+1)))),bump(i,9,14,fd,fd+6)),.72);p.add('head',Rx(-7*(1-S01((i-3)/12))));p.face(.75*(1-S01((i-5)/4)),0,0,11*bump(i,5,9,15,24)+3*k,5)
    act(P,1,n,fn,.2);expr(P,[(1,0),(fd,.3),(n,1.0)]);rg=np.random.default_rng(3);foamat(np.stack([X0+rg.uniform(-.55,.55,40),Y0+rg.uniform(-.55,.35,40),np.full(40,.008)],1),n,.013);D.spray((X0,Y0-.1,.05),n,.012,130,(0,-.2,2.1),1.8,2,2,life=17);D.spray((X0+.1,Y0-.2,.60),n,.006,60,(0,-.15,.3),.9,8,4,life=14);D.spray((.7,-.05,.42),n,.018,16,(0,-.1,1.0),.8,fd+4,4,life=12,mat=PL('dropb2','#6a4a38',.3))
    shot(n,[(0,(-.80,-2.65,.55),(.02,-.1,.34),35),(1,(-.25,-2.15,1.25),(.06,-.1,.46),35)])
# ================= filling the lane, closing the ring =================
def s13(n):
    openlake(n,dict(az=205,elev=50,rot=.45)) if 0 else None;W.day(n=n,az=205,elev=50,rot=.45);shore(n);pt=(np.stack([np.zeros(130),np.linspace(0,44,130)],1),np.tile([1.,0.],(130,1)),False);m=lakem();run(m,n,1.)
    fastmesh('lk',[(-1.3,17,0),(1.3,17,0),(1.3,900,0),(-1.3,900,0)],[(0,1,2,3)],m)
    for a,b in((-60.,-1.22),(1.22,60.)):fastmesh('lk',[(a*(20 if a<-2 else 1),0,0),(b*(20 if b>2 else 1),0,0),(b*(20 if b>2 else 1),900,0),(a*(20 if a<-2 else 1),900,0)],[(0,1,2,3)],m)
    polerows(pt,.60,.52);[matrow(pt,s*(LANE+.15),z1=.34,name='m%d'%s) for s in(-1,1)];wf=waterface();run(wf,n,1.);ec=earthcut();B.mesh('ec',[(-60,0,-60),(60,0,-60),(60,0,BED),(-60,0,BED)],[(0,1,2,3)],ec)
    for a,b in((-60,-1.24),(1.24,60)):o=B.mesh('wf',[(a,-.01,BED),(b,-.01,BED),(b,-.01,0),(a,-.01,0)],[(0,1,2,3)],wf);o.visible_shadow=False
    B.mesh('bp',[(-60,.01,BED),(60,.01,BED),(60,40,BED),(-60,40,BED)],[(0,1,2,3)],claym('bedclay',cols=('#4a3128','#7a5340','#a87c60'),wl=-9))
    f=[2,at('s13',31.72),at('s13',32.45),n-4];Z=[BED,-1.52,-.95,.20];ms=[B.ground('sandf',('#b98a50','#d8b074','#efd09a'),5.,.5,.01),B.ground('twigf',('#4a4a22','#7a7234','#a08a4a'),7.,1.,.05),claym('fillclay',cols=('#54281b','#7c3f28','#9f5c3e'),wl=-9)]
    for j in range(3):
        nx,ny=14,90;X_,Y=np.meshgrid(np.linspace(-1.03,1.03,nx),np.linspace(0,16,ny));h_=Z[j+1]-Z[j];zt=h_+(.09 if j!=1 else .12)*fb(X_*1.7,Y*1.7,o=4,s=j+2)*S(Y,.0,.2)-.10*S(Y,2.,14.)*h_;v=np.stack([X_,Y,zt],-1).reshape(-1,3);o=fastmesh('lay%d'%j,v,gridf(nx,ny),ms[j]);o.location.z=Z[j]
        q=fastmesh('lf%d'%j,np.stack([np.r_[X_[0],X_[0]],np.full(nx*2,-.002),np.r_[np.zeros(nx),zt[0]]],1),[(i,i+1,nx+i+1,nx+i) for i in range(nx-1)],ms[j]);q.location.z=Z[j]
        for w in(o,q):
            for fr,k in((1,.001),(f[j],.001),(f[j+1]+(4 if j<2 else 2),1.)):w.scale=(1,1,k);w.keyframe_insert('scale',frame=fr)
            for fr,hd in((0,True),(f[j],False)):w.hide_render=hd;w.keyframe_insert('hide_render',frame=fr)
    r=random.Random(3);k=K();tw=[PL('tw%d'%i,c,.9) for i,c in enumerate(('#8a6a3a','#5f7a2c','#a98a52','#4a3520'))]
    for i in range(170):a,b=r.uniform(-.9,.9),r.uniform(.05,5.);z=Z[1]+r.uniform(.05,.66);an=r.gauss(1.57,.35);l=r.uniform(.3,.6);k.add(B.tube((a,b,z),(max(-1,min(1,a+math.cos(an)*l)),b+math.sin(an)*l,z+r.uniform(-.05,.05)),r.uniform(.012,.026),.008,6),tw[i%4])
    t=k.build('twl');[(setattr(t.location,'z',z),t.keyframe_insert('location',index=2,frame=fr)) for fr,z in((1,2.4),(f[1]-2,1.6),(f[1]+9,0))];[(setattr(t,'hide_render',hd),t.keyframe_insert('hide_render',frame=fr)) for fr,hd in((0,True),(f[1]-2,False))]
    k=K();wd=PL('vwood2','#5b3822',.6,bump=.4,scale=16);[k.add(B.box(0,y,.52,3.1,.30,.05),wd) for y in(1.35,1.68,3.55,3.88)];k.build('planks')
    for kd,x,y,rz,fl,ph in(('k2',-.95,1.5,48,'sand',0),('k8',.98,1.55,-48,'clay',7),('wm',-.9,3.7,40,'twigs',4),('k6',.95,3.75,-40,'clay',11)):
        P=person(kd);Q.on(P,(x,y,.57),rz);b=give(P,basket(fl));b.scale=(P.h,)*3
        def fn(p,i,m_,t,ph=ph):
            u=S01((i+6-ph)/12);w=.5-.5*math.cos(max(0,i-ph-6)*.35);lean(p,8+16*u,.03*u);c=V((0,-.40-.05*u,.98-.06*u));tl=math.radians(-62*u-9*w*u);put(p.P,b,i,c,(-tl*-1,0,0));hold(p,c,.235,.13,.5);p.look(V((0,-1.2,.2)),.8);p.face(0,0,-8,0,2)
        act(P,1,n,fn,.2);expr(P,[(1,.2),(n,.4)])
    for s in(-1,1):R=vallam(cargo='clay' if s>0 else None,seed=s+3);R.location=(s*2.45,3.2,0);R.rotation_euler.z=math.radians(4*s)
    sz=lambda x,y:-1.2;Im.falling(lambda f_:(-.3,1.0,.75),n,lambda x,y:-1.6,2.6,(.018,.045),(ms[0],),1,f[1]+4,.13,(.5,-.3,0),2);Im.falling(lambda f_:(.35,1.0,.75),n,lambda x,y:-.2,1.5,(.05,.10),(claym('bclay',cols=('#4a3128','#74503e','#9c7058'),wl=-9),),f[2]-3,n,.14,(-.5,-.3,0),4)
    shot(n,[(0,(1.5,-6.6,4.4),(0,.6,-.75),30),(1,(-1.1,-6.2,2.7),(0,.6,-.55),30)])
RB=(0.,34.,-20.,30.)
def s14(n):
    W.day(n=n,az=220,elev=46,rot=.3);pt=rect(*RB,r=6.,at=(0,-10),near=14,fine=.5,far=1.);P_,R_,_=pt;m0=int(np.argmin(np.hypot(P_[:,0]-0,P_[:,1]+9)));k=len(P_);idx=np.roll(np.arange(k),-m0);PP,RR=P_[idx],R_[idx];L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[PP,PP[:1]],axis=0),axis=1))];tot=L_[-1];op=lakem();o=fastmesh('lake',[(-5000,-5000,0),(5000,-5000,0),(5000,5000,0),(-5000,5000,0)],[(0,1,2,3)],op);run(op,n,1.);shore(n,R=190,c=(17,5))
    f1=at('s14',35.45);G=26;cm=claym('clay0',.0);st=np.linspace(0,k,G+1).astype(int);pr=poleproto();r=random.Random(2)
    for g in range(G):
        a,b=st[g],st[g+1];ii=np.arange(a,b+1)%k;w=wallmesh((PP[ii],RR[ii],True),'ws%d'%g,cm,rough=.0,sub=1);me=w.data
        import bmesh
        bm=bmesh.new();bm.from_mesh(me);np_=len(PROF);bm.faces.ensure_lookup_table();bad=[f for f in bm.faces if (max(v.index for v in f.verts)-min(v.index for v in f.verts))>2*np_+1];bmesh.ops.delete(bm,geom=bad,context='FACES');bm.to_mesh(me);bm.free()
        u=min(g,G-1-g)/(G/2-1);fr=int(1+(f1-1)*(1-u)**.9)-5;e=empty('g');w.parent=e
        for q in along((PP[ii],RR[ii],False),.8,-LANE)+along((PP[ii],RR[ii],False),.8,LANE):o_=inst(pr,(q[0],q[1],.42+r.uniform(-.06,.06)),0);o_.parent=e
        zkeys(e,[(1,-3.2 if fr>1 else 0),(max(2,fr),-3.2 if fr>1 else 0),(max(3,fr+9),.10 if fr>1 else 0),(max(4,fr+13),0)])
        if fr>1 and g%2==0:x,y=PP[ii[len(ii)//2]];D.spray((x-1.5,y,.02),n,.045,18,(0,0,1.6),1.6,fr+2,g,life=16)
    for (a,b),(c,d),kd in(((-2.9,-14),(-2.6,-9.5),'k1'),((-3.4,-3),(-2.8,-7.2),'k5'),((11,-3),(4.2,-8.0),'k2'),((-9,-20),(-6,-13),'k3')):R=vallam(cargo='clay' if kd!='k3' else None);sail(R,(a,b),(c,d),n);wake(R);poler(R,(0,2.3,R['deck']),0,n,kd)
    shot(n,[(0,(-9.5,-21.,2.4),(2.,-4.,.4),25),(.45,(-4,-27.,19.),(7.,-4.,-1.),25),(1,(16.,-15.,52.),(16.5,3.5,0),25)])
def s15(n):
    o=setup_(n,lk=dict(az=232,elev=44,rot=.1),aim=(0,2),R=14,grass=0,level=-.03,rice_=False,pal=0,tufts=False,box=(0.,40.,-36.,46.));P=person('k4');rz=8;Q.on(P,(.05,0,topz(.05)),rz);a,b=at('s15',36.9),at('s15',37.7)
    def fn(p,i,m,t):
        k=-34*bump(i,2,11,a+2,a+12)+40*bump(i,a+4,a+15,n+20,n+30);p.set('neck',Rz(k*.42),Rx(4));p.set('head',Rz(k*.5),Rx(2));p.set('chest',Rz(k*.16));p.face(0,k*.25,-5,0,-1);g=chest(p,-.33,-.20,-.04);fist(p,'R',g,.9,(0,.05,1));put(p.P,bm,i,g,(-.05,0,0));p.hang('L')
    bm=give(P,bamboo(3.4));bm.scale=(P.h,)*3;act(P,1,n,fn,.4);expr(P,[(1,.5),(n,.9)],'worry');R=vallam();sail(R,(7.5,14),(3.5,12),n);wake(R);poler(R,(0,2.3,R['deck']),0,n,'k1')
    shot(n,[(0,(-.62,-1.75,1.98),(.04,0,1.86),50),(1,(-.28,-1.62,2.05),(.10,0,1.82),46)],fstop=1.8,focus=[(0,1.72),(.55,1.66),(.80,11.),(1,13.)])
# ================= the chakram =================
CH=(3.20,2.0,-.20);SPD=1.25
def wheelset(n,sky=None,lk={},level=-.35,at_=CH,gal=True,tr=True,w=SPD,a0=0.,keys=None,R=15,**k):
    """the wall with water on both sides, the wheel in its stand, the trough"""
    o=setup_(n,sky=sky or W.day,lk={**dict(az=214,elev=44),**lk},**{**dict(aim=(1,2),R=R,grass=0,level=level,rice_=False,pal=0,tufts=False,wet=1.,green=0.,sk=360),**k});o['w']=wheel();o['w'].location=at_;spin(o['w'],n,w,a0,keys)
    if gal:g=gallery();g.location=at_;o['g']=g
    if tr:o['tr']=trough(at_,n)
    return o
def stand_():
    k=K();wd=woodw('galw',('#54331f','#7a4e2e','#a37448'))
    for s in(-1,1):k.add(B.box(0,s*1.0,-4.,.20,.20,4.02),wd);k.add(B.box(0,s*1.0,.02,.34,.26,.12),wd);k.add(B.tube((-1.3,s*1.0,-2.),(0,s*1.0,-.1),.05,n=8),wd);k.add(B.tube((1.3,s*1.0,-2.6),(0,s*1.0,-.1),.05,n=8),wd)
    return k.build('stand')
def s16(n):
    o=setup_(n,lk=dict(az=160,elev=46,rot=.5),aim=(1,2),R=14,grass=0,level=-.35,rice_=False,pal=0,tufts=False,green=0.,wet=1.);s=stand_();s.location=CH;e=empty('ax');e.location=CH;e.scale=(1,1,1);r=random.Random(5);by={}
    for p,m,j in wheelparts():by.setdefault(j,[]).append((p,m))
    for j,ps in by.items():
        k=K();[k.add(p,m) for p,m in ps];q=k.build('wp%d'%j);at_=q.data.attributes.new('rnd','FLOAT','POINT');at_.data.foreach_set('value',[r.random()]*len(q.data.vertices));q.parent=e
        if j<0:continue
        a=((j%NB)+(.5 if j>=NB else 0))*TAU/NB;f=(-7+int(j*1.3)) if j<NB else 13+int((j-NB)%NB*.55);d=V((math.cos(a),0,math.sin(a)))*(2.4 if j<NB else .5)+V((0,0 if j<NB else (1.2 if j>=2*NB else -1.2),0))
        for fr,u in((1,1.),(f,1.),(f+5,.35),(f+8,-.012),(f+10,0)):q.location=d*u;q.keyframe_insert('location',frame=fr)
        for fr,h_ in((0,True),(max(1,f-1),f>3),(f+1,False)):q.hide_render=h_;q.keyframe_insert('hide_render',frame=fr)
    for fr in(1,22,n+1):e.rotation_euler=(0,math.radians(-14+(0 if fr<23 else 26)),0);e.keyframe_insert('rotation_euler',frame=fr)
    for kd,x,y,rz in(('k5',.45,6.6,60),('k7',.2,7.5,70)):
        P=person(kd);Q.on(P,(x,y,topz(x)),rz);act(P,1,n,lambda p,i,m,t:(p.look(V((0,-2.5,1.2+.5*math.sin(i*.2))),.8),[fist(p,S_,V((x_*.16,-.50,1.25+.05*math.sin(i*.4+x_))),.5,(0,0,1)) for S_,x_ in H.SD]),.4);expr(P,[(1,.5),(n,1.)])
    shot(n,[(0,(5.0,-3.7,-.10),(3.15,2.0,-.02),36),(1,(3.5,-4.3,-.02),(3.10,2.0,.02),36)])
def s17(n):
    o=setup_(n,lk=dict(az=196,elev=46,rot=.25),aim=(1,2),R=14,grass=0,level=-1.85,rice_=False,pal=0,tufts=False,green=0.,wet=1.) ;c=(3.3,2.0,-.20);o['w']=wheel();o['w'].location=c;spin(o['w'],n,0,0,[(1,0),(int(n*.5),4),(n+1,62)]);s=stand_();s.location=c
    k=K();bm=PL('bamb','#a5834a',.5,bump=.2,scale=10);wd=woodw('galw',('#54331f','#7a4e2e','#a37448'));zb=-1.97;x0=5.30
    k.add(B.box(x0,1.55,-2.6,1.3,1.5,.6),wd);zt=zb+.0+1.66
    for a in(-.42,.50):
        for b in(-.02,.9):k.add(B.tube((x0+a,1.55+b,zb),(x0+a*.96,1.55+b,zt+1.0 if b>.5 else zt),.036,n=8),bm)
    for j in range(5):k.add(B.box(x0+.03,1.62+j*.19,zt-.02,1.05,.16,.04),wd)
    for z in(.5,1.1):k.add(B.tube((x0-.42,2.45,zb+z),(x0+.5,2.45,zb+z),.03,n=7),bm)
    k.build('bstand')
    A=person('k6',height=.965);Q.on(A,(x0-.02,1.30,zb),-22);C=person('k3',height=.96);Q.on(C,(x0-.02,1.98,zt+.02),-30);LA,LC=local(x0-.02,1.30,zb,-22,A.h),local(x0-.02,1.98,zt+.02,-30,C.h)
    def fa(p,i,m,t):k_=S01((i-4)/12);p.hang('L');palm(p,'R',LA((x0-.52,1.35,zb+.95)).lerp(LA((x0-.62,1.60,-.05)),k_),(-.4,-.6,.6),False,.15) if k_>.02 else p.hang('R');p.look(LA((3.2,1.5,.6)).lerp(LA((x0-.6,-6,-.2)),S01((i-n*.55)/12)),.8);p.face(0,0,0,0,4)
    def fc(p,i,m,t):k_=S01((i-n*.35)/12);p.hang('L');palm(p,'R',V((-.3,-.3,1.1)).lerp(LC((x0-.9,1.85,1.52)),k_),(-.9,-.3,-.2),False,.1) if k_>.02 else p.hang('R');p.look(LC((3.2,1.6,1.5)).lerp(LC((x0-.7,-6,1.6)),S01((i-n*.7)/12)),.8);p.face(0,0,0,0,6)
    idle(A,n,fa,(.3,.7));idle(C,n,fc,(.3,1.1));shot(n,[(0,(3.5,-5.6,-1.25),(4.1,1.9,-1.15),32),(1,(3.95,-6.0,-.15),(4.05,1.9,-.15),31)])
def s18(n):
    o=wheelset(n,lk=dict(az=262,elev=42,rot=.2),level=-.55);crew(n,SPD,0.,CH);shot(n,[(0,(2.5,-.75,1.25),(3.45,1.9,1.00),36),(.38,(1.5,-2.3,1.95),(3.40,1.95,1.45),30),(1,(-1.9,-3.5,2.45),(3.1,2.0,1.15),29)])
def s19(n):
    o=wheelset(n,lk=dict(az=250,elev=40,rot=.6),level=-.8);crew(n,SPD,0.,CH,lod=range(6,14));R=vallam(cargo=None);R.location=(-4.6,7.5,0);R.rotation_euler.z=.1
    shot(n,[(0,(-5.6,-1.9,.20),(.1,2.0,.95),29),(1,(-4.8,.3,.60),(.35,2.0,1.10),29)])
def s20(n):
    """the long take: day, lamps, day again, round the wheel; the water inside sinks all the time"""
    ks=[(1,0),(int(n*.20),0),(int(n*.40),1),(int(n*.62),1),(int(n*.84),0),(n+2,0)];o=wheelset(n,sky=lambda n,**k:W.turning(n,ks,second='night',**k),lk=dict(az=235,elev=40,rot=.2),level=-.8);crew(n,SPD,0.,CH);zkeys(o['in'],[(1,-.8),(n+1,-1.75)]);gx=V(CH)
    for x,y,z in((-.98,-.80,2.85),(-.98,.80,2.85),(.78,-.80,2.75),(.78,.80,2.75),(1.62,-.80,1.75),(1.62,.80,1.75)):
        R,l,f=lantern(s=1.5);R.location=gx+V((x,y,z-.38))
        for fr,k in ks:
            l.energy=95*k;l.keyframe_insert('energy',frame=fr)
            f.scale=(max(.001,k),)*3;f.keyframe_insert('scale',frame=fr)
    for kd,x,y,rz in(('k5',.1,6.4,70),('k8',-.1,7.3,110)):
        P=person(kd);Q.on(P,(x,y,topz(x)),rz);act(P,1,n,lambda p,i,m,t:(p.look(V((0,-3,2.0)),.7),[p.hang(S_,10) for S_ in'LR']),.6);expr(P,[(1,.4),(n,.6)])
    for (a,b),(c,d),kd in(((-5,-8),(-4.2,12),'k1'),((-15,22),(-12,4),'k2')):R=vallam(cargo='straw');sail(R,(a,b),(c,d),n);poler(R,(0,2.3,R['deck']),0,n,kd)
    orbit(n,CH[:2],[(0,-118,2.5,7.7,1.05),(.5,10,2.8,7.3,1.00),(1,122,2.5,7.9,1.00)],27)
# ================= the field, and who made it =================
def s21(n):
    c=(9.,2.5)
    def band(x,y):return int(np.clip((math.degrees(math.atan2(x-c[0],y-c[1]))+75)/17,0,10))
    o=setup_(n,lk=dict(az=230,elev=44,rot=.1),aim=(1,2),R=15,grass=0,rice_=True,band=band,hh=.50,wet=.75,green=0.,pal=0,tufts=False,clear=lambda x,y:math.hypot(x-c[0],y-c[1])<1.35,level=None)
    for b,q in o['rice']:f=int(2+n*.066*b);grow(q,[(1,-.16),(f,-.16),(f+12,1.04),(f+17,1.)])
    keyval(o['fm'],'green',[(1,0),(int(n*.35),0.),(n+1,.75)]);keyval(o['fm'],'wet',[(1,.75),(n+1,.5)]);w=wheel();w.location=CH;g=gallery();g.location=CH;trough(CH,n,False);egrets(n,[(5.2,7,hfl(5,7)),(12,9.5,FIELD),(14,7,FIELD)])
    P=person('wm2');z=lambda x,y:hfl(x,y);walk(P,n,[(11.6,11.5,z(11,11)),(12.0,9.7,z(12,9))],lambda p,i:[p.hang(S_,9,4,20) for S_ in'LR'])
    a=lambda d,r=6.:(c[0]+math.sin(math.radians(d))*r,c[1]+math.cos(math.radians(d))*r,-1.50);shot(n,[(0,(*c,-.62),a(-74),22),(.5,(c[0]+.1,c[1]+.05,-.60),a(-18),22),(1,(c[0]+.2,c[1]+.1,-.55),a(38),22)])
def footprints(pts,n=0):
    """bare feet pressed into the mud: pts=[(x,y,z,heading,side)]"""
    m=PL('fprint','#2c1810',.22);rm=PL('fprim','#8a5a3c',.7,bump=.4,scale=30);k=K();r2=K();P_=[(-.040,.105),(-.030,.128),(0,.134),(.030,.126),(.044,.10),(.046,.055),(.030,0),(.030,-.06),(.030,-.10),(0,-.125),(-.030,-.10),(-.032,-.05),(-.020,0),(-.036,.055)];n_=len(P_);k.add(([(0,0,0)]+[(a,b,0) for a,b in P_],[(0,i+1,(i+1)%n_+1) for i in range(n_)]),m)
    for i in range(5):k.add(B.ball(-.034+i*.019,.150-.006*i-.004*(i==0),-.004,.0105-.001*i,.013,.006,8,5),m)
    for i in range(n_):a,b=P_[i],P_[(i+1)%n_];r2.add(B.tube((a[0]*1.12,a[1]*1.07,-.002),(b[0]*1.12,b[1]*1.07,-.002),.0085,n=6),rm)
    A,C=B._hide(k.build('fpa')),B._hide(r2.build('fpb',True))
    for x,y,z,h_,s in pts:
        for o,d in((A,.010),(C,.006)):q=inst(o,(x,y,z+d),h_,1.05);q.scale=(s*1.05,1.05,1.05)
def s22(n):
    o=setup_(n,lk=dict(az=150,elev=38,rot=.35),aim=(2,2),R=15,grass=0,rice_=True,hh=.34,wet=.5,green=.0,pal=0,tufts=False,clear=lambda x,y:x<8.6 and y<6.5);fp=[]
    for j in range(26):
        for a,(x0,y0,x1,y1) in enumerate(((8.6,-3.2,3.2,.9),(8.9,-1.8,3.2,2.4),(8.6,-.2,3.2,3.9))):
            u=j/25;x,y=x0+(x1-x0)*u,y0+(y1-y0)*u;h_=math.degrees(math.atan2(-(x1-x0),y1-y0));s=1 if j%2 else -1;nx,ny=(y1-y0),-(x1-x0);l=math.hypot(nx,ny);fp.append((x+nx/l*.10*s,y+ny/l*.10*s,hfl(x,y),h_,s))
    footprints(fp);who=[('k1',.9),('wm',2.4),('k2',3.9),('k5',5.3),('k8',-.4)]
    for j,(kd,y) in enumerate(who):
        P=person(kd);s0=2.55-j*.32 if j<4 else .6;tool_=kd in('k1','k5');ho=M.shoulder(P,.6) if tool_ else None;pth=[(s_,y+(2.3-s_)*.25+(1.2*(.2-s_) if s_<.2 else 0),topz(s_)) for s_ in np.linspace(s0,-.45 if j<4 else -.3,10)]
        def fn(p,i,ho=ho,kd=kd,j=j):
            if ho:ho(p,i)
            else:p.hang('R',9,3,22)
            p.hang('L',9,3,22)
            if kd in('wm','k2'):k=S01((i-n*.35)/12);d=150 if kd=='wm' else -140;p.set('chest',Rz(d*.16*k));p.set('neck',Rz(d*.22*k));p.set('head',Rz(d*.32*k))
        walk(P,n,pth,fn)
    shot(n,[(0,(8.1,-3.55,-1.35),(7.45,-2.5,-2.1),34),(.25,(8.3,-3.9,-1.25),(6.9,-1.9,-2.0),32),(1,(10.0,-6.4,1.05),(2.4,2.1,-.75),28)])
def s23(n):
    """five of the people who built the wall stand together and look at us: near, still, sharp"""
    o=setup_(n,lk=dict(az=285,elev=34,strength=4.6,rot=.3,fill=.80),aim=(1,2),R=13,grass=.4,hh=.55,pal=3)
    for j,(kd,y,x) in enumerate((('k1',.20,-.10),('wm',.76,-.16),('k4',1.32,-.08),('k3',.46,.52),('wm2',1.06,.50))):
        P=person(kd);rz=-90+(7,0,-7,4,-4)[j];Q.on(P,(x,y,topz(x)),rz)
        def fn(p,i,m,t,j=j):
            k=1-S01((i-2-j*3)/16);p.set('neck',Rz((9 if j%2 else -8)*k),Rx(5*k));p.set('head',Rz((8 if j%2 else -7)*k),Rx(3*k));p.face(-.03,0,0,0,3);p.hang('R');p.hang('L')
        act(P,1,n,fn,.3);expr(P,[(1,.05),(n,.22)])
    dz=topz(0)+1.42;shot(n,[(0,(-2.25,.45,dz+.02),(0,.68,dz-.13),42),(1,(-2.02,.92,dz+.05),(0,.80,dz-.11),42)],fstop=8.)

def s24(n):
    o=setup_(n,lk=dict(az=205,elev=36,strength=4.8,rot=.5),aim=(0,4),R=10,grass=0,hh=.5,pal=0,tufts=False);zt=topz(0)+.02;k=K();wd=woodw('tblw',('#4a2c1a','#70462a','#98683e'));[k.add(B.box(-.02,-.34+j*.22,zt+.02,1.5,.205,.035),wd) for j in range(4)];k.build('board');z0=zt+.056
    cl=B.ground('yclo',('#c98a14','#e6a81e','#f4c850'),14.,.5,.01);X_,Y=np.meshgrid(np.linspace(-.27,.27,40),np.linspace(-.20,.20,30));rr=np.hypot(X_/.27,Y/.20);fastmesh('ycloth',np.stack([X_+.10,Y-.22,z0+.006+.055*rr**2.4+.012*np.sin(np.arctan2(Y,X_)*9)*rr**2],-1).reshape(-1,3),gridf(40,30),cl)
    gm=grains();a,b=.10,-.22;pl=B.mesh('pile',*B.lathe(0,0,[(.115,0),(.085,.028),(.045,.055),(.004,.075)],40),gm,True);pl.location=(a,b,z0+.008);f0,f1=4,int(n*.66)
    for f,s in((1,.35),(f0+3,.38),(f1,1.),(n+1,1.02)):pl.scale=(s,s,s);pl.keyframe_insert('scale',frame=f)
    gk=K();r=random.Random(2)
    for i in range(520):q=.125*math.sqrt(r.random());t=r.uniform(0,TAU);gk.add(B.ball(math.cos(t)*q,math.sin(t)*q,.079*(1-q/.118)+.003,.0062,.0030,.0028,6,4),gm)
    g=gk.build('pgr');g.parent=pl
    A=person('k2');Q.on(A,(.43,.23,topz(.43)),-52);L=local(.43,.23,topz(.43),-52,A.h);me=give(A,measure());me.scale=(A.h,)*3
    def fa(p,i,m,t):
        kneel(p,34,.30);u=S01((i+1-f0)/10)*(1-S01((i-f1)/10));w=V((a+.075,b+.10,z0+.20)).lerp(V((a+.065,b+.085,z0+.225)),u);ax=V((.10,.05,1)).lerp(V((-.62,-.55,-.42)),u).normalized();q=tq(ax,(1,0,0));c=L(w);R_=Matrix.Rotation(math.radians(52),3,'Z');ax2=(R_@ax).normalized();put(p.P,me,i,c-ax2*.08,tq(ax2,(1,0,0)));fist(p,'R',L(w+V((.045,.075,.0))),.45,tuple(ax2),(-.3,-.9,-.2),(-1,.3,-.2));k_=p.g('thighL')[1].lerp(p.g('shinL')[1],.6);palm(p,'L',k_+V((.0,.08,.14)),(-.2,-1,-.3),False,.25);p.look(c,.6);p.face(0,0,-8)
    act(A,1,n,fa,.1);src=lambda f:(a+.018,b+.022,z0+.19) if f0+4<f<f1 else None
    gs=[B._hide(B.mesh('gg%d'%i,*B.ball(0,0,0,.9,.45,.42,7,5),gm)) for i in range(2)];rq=random.Random(3)
    for f in range(f0+5,f1):
        for _ in range(13):
            o_=B.link(bpy.data.objects.new('gf',gs[_%2].data));s=.0066;p0=V((a+.018+rq.gauss(0,.013),b+.022+rq.gauss(0,.013),z0+.185));t1=rq.uniform(.13,.17)
            for h_ in range(0,5):t=t1*h_/4;o_.location=p0+V((-.10*t,-.10*t,-4.9*t*t*1.15));o_.rotation_euler=(h_*1.3,h_*.9,_);o_.keyframe_insert('location',frame=f+h_);o_.keyframe_insert('rotation_euler',frame=f+h_)
            for fr,k_ in((f-1,0),(f,s),(f+4,s),(f+5,0)):o_.scale=(k_,)*3;o_.keyframe_insert('scale',frame=fr)
    C=person('wm');Q.on(C,(-.33,.20,topz(-.33)),38);LC=local(-.33,.20,topz(-.33),38,C.h)
    def fc(p,i,m,t):
        kneel(p,30,.30);g1=LC(V((a-.255,b+.10,z0+.055)));g2=LC(V((a-.10,b+.205,z0+.06)));fist(p,'R',g1,.6,(.2,-.6,.5),(.6,-.7,-.3));fist(p,'L',g2,.6,(-.2,-.5,.5),(-.3,-.9,-.3));p.look(LC((a,b,z0)),.6);p.face(0,0,-10)
    act(C,1,n,fc,.1);c,ks=cordknots(9);c.location=(-.02,-.47,z0+.030);c.rotation_euler=(0,0,.05);c.scale=(1.35,)*3;fk=at('s24',62.9)
    for x in(-.17,.66):B.mesh('peg',*B.tube((x,-.485 if x<0 else -.445,z0-.02),(x,-.485 if x<0 else -.445,z0+.06),.011,n=10),wd)
    q=ks[-1];x=q.location.x
    for f,dx,s in((1,.16,0.),(fk-1,.16,0.),(fk,.13,2.2),(fk+9,0,1.15),(fk+12,0,1.)):q.location.x=x+dx;q.scale=(s,)*3;q.keyframe_insert('location',frame=f);q.keyframe_insert('scale',frame=f)
    for q_ in ks[6:8]:q_.hide_render=False
    shot(n,[(0,(.02,-1.12,zt+.98),(.06,-.20,zt+.08),40),(1,(.20,-1.18,zt+.52),(.16,-.40,zt+.02),44)],fstop=7.,e=glide)
# ================= engines, the lake comes back =================
FB=[MAIN,(0.,58.,62.,150.),(70.,140.,-10.,70.),(-120.,-34.,70.,150.),(-60.,-12.,165.,240.),(4.,78.,166.,250.),(72.,150.,84.,150.),(-210.,-136.,40.,120.)]
def s25(n):
    W.day(n=n,az=228,elev=46,rot=.45);m=lakem();run(m,n,1.);shore(n,R=420,k=420,c=(10,90));pt=mainring(at=(0,0),near=18.);lake(n,pt,m,inner=0.);wallmesh(pt,mat=claym('clay4',.4));polerows(pt,.60,.40,at=(0,0),R=26);matrow(pt,-(LANE+.17),z1=.10,at=(0,0),R=18);field(near=12,at=(6,3));rice(at=(5,3));tuftsn(pt,160,(0,0),16);r=random.Random(3)
    for j,b in enumerate(FB[1:]):
        q=rect(*b,r=1.5,at=(0,0),near=5.,far=3.);f=at('s25',65.45)+int(j*2.4);e=empty('ring');w=wallmesh(q,'r%d'%j,claym('clay4',.4),lift=.15,sub=1);w.parent=e;fl=fastmesh('rf%d'%j,[(b[0]+.5,b[2]+.5,.02),(b[1]-.5,b[2]+.5,.02),(b[1]-.5,b[3]-.5,.02),(b[0]+.5,b[3]-.5,.02)],[(0,1,2,3)],PL('fgreen%d'%(j%2),('#3b7c22','#5c9a30')[j%2],.8,bump=.6,scale=3));fl.parent=e;zkeys(e,[(1,-1.2),(f,-1.2),(f+14,0)])
    w=wheel();w.location=(3.2,6.4,-.2);spin(w,n,0,0,[(1,0),(12,9),(22,12),(n+1,12)]);g=gallery();g.location=(3.2,6.4,-.2);trough((3.2,6.4,-.2),n,False)
    R,fl=engine();R.location=(.1,.9,topz(0)+.02);R.rotation_euler.z=math.radians(90)
    for f,a in((1,0),(6,-20),(n+1,-20-15*(n-5))):fl.rotation_euler=(0,math.radians(a),0);fl.keyframe_insert('rotation_euler',frame=f)
    D.linear(fl);s=pipe([(3.6,-.9,-2.6),(3.5,-.9,-1.2),(2.4,-.9,.25),(.6,-.9,.72),(-1.2,-.9,.78),(-1.75,-.9,.70)],.16);jet('e',(-1.78,-.9,.68),(-3.7,-.9,0.),.15,n,[(1,0.),(7,1.)],4.2,.25);rg=np.random.default_rng(3);foamat(np.stack([rg.uniform(-4.5,-3.1,60),-.9+rg.uniform(-.7,.7,60),np.full(60,.01)],1),n,.05);Q.smoke(lambda f:(.1,.12,topz(0)+2.6),n,3,.14,5.,2.2,(.3,.5),colr='#5a5a5a',seed=2) if 0 else None
    for kd,x,y,rz in(('k5',-.86,1.3,-50),('k7',-.3,2.75,-60)):P=person(kd);Q.on(P,(x,y,topz(x)),rz);act(P,1,n,lambda p,i,m_,t:(p.look(V((.2,-2,1.0)),.6),p.hang('R'),p.hang('L')),.6);expr(P,[(1,.3),(n,.7)])
    shot(n,[(0,(-5.3,-5.0,1.7),(-.75,.5,.72),29),(.42,(-5.2,-6.4,3.0),(-.2,1.6,.45),29),(1,(-5.5,-17.,25.),(6.,46.,-9.),27)])
def rainy_(n,o,cx,cy,z0,cam_=None,R=8.,count=3000,**k):D.rain(cx,cy,z0,R,eye=cam_,n=n,count=count,hh=11,speed=9.5,**k)
def s26(n):
    o=setup_(n,sky=W.rainy,lk=dict(az=200,strength=2.4),aim=(0,3),R=18,grass=.8,lakez=-.10,hh=.5,pal=6);zkeys(o['lake'],[(1,-.10),(n+1,.17)]);m=lakem();m.node_tree.nodes['rain'].outputs[0].default_value=1.;wallpalms(n,[(.5,9.5,.1)],3);rg=np.random.default_rng(2);foamat(np.stack([rg.uniform(-4,-1,90),rg.uniform(-3,5,90),np.full(90,.16)],1),n,.018)
    rainy_(n,o,-1,1,-.2,(((-2.6,-3.6),(-2.2,-3.0)),.8),8.,2600);mw=flow('ov',2.4,.9,emit=.05);p=[(s,z) for s,z in PROF if -1.2<=s<=2.8]
    for j,y in enumerate((-.9,1.1,3.4,6.2)):q=[(a,y+.10*math.sin(a*3+j),b+.05) for a,b in p];w_=ribbon('ov%d'%j,q,.55+.12*j,mw,0.,5)
    run(mw,n,2.4);keyval(mw,'front',[(1,0.),(int(n*.45),.3),(n+1,4.6)]);shot(n,[(0,(-3.0,-4.6,.42),(-.5,2.2,.55),25,-13),(1,(-2.2,-3.3,.85),(.3,2.6,.20),25,8)])
def s27(n):
    box=(0.,30.,-18.,26.);o=setup_(n,sky=W.rainy,lk=dict(az=215,strength=2.6,D_=330),aim=(4,-6),R=26,grass=.8,lakez=.10,hh=.5,level=-2.3,box=box,near=10,pal=6,fine=.5);zkeys(o['in'],[(1,-2.15),(int(n*.15),-1.95),(int(n*.80),-.05),(n+1,.06)]);[m.node_tree.nodes['rain'].outputs[0].__setattr__('default_value',1.) for m in(o['lake'].data.materials[0],o['in'].data.materials[0])];mw=flow('ov',1.6,.9,emit=.05)
    for j,y in enumerate((-12.,-7.5,-3.,2.5,8.)):q=[(a,y+.2*math.sin(a*2+j),b+.07) for a,b in PROF if -1.25<=a<=2.8];ribbon('ov%d'%j,q,1.3+.3*(j%3),mw,0.,5)
    run(mw,n,3.);rainy_(n,o,6,-10,0,(((8,-22),),2.5),15.,4200);orbit(n,(8,-4),[(0,-34,5.5,15,-1.),(1,10,30,22,-.5)],26)
def s28(n):
    f0=at('s28',73.6);fs=at('s28',74.76);o=setup_(n,sky=lambda n,**k:W.turning(n,[(1,.85),(int(n*.12),.8),(int(n*.50),0),(n+2,0)],second='storm',**k),lk=dict(az=215,elev=44,rot=.1),aim=(1,2),R=15,grass=.8,rice_=False,green=0.,wet=.6,level=-1.3,pal=0,tufts=True);zkeys(o['in'],[(1,-1.2),(int(n*.30),-1.35),(int(n*.86),-2.16),(n+1,-2.2)]);pettipara((4.2,6.2),n)
    X0,Y0=5.9,-.2;P=person('far');Q.on(P,(X0,Y0,FIELD),-12);bg=give(P,B.mesh('sbag',*B.ball(0,0,0,.16,.11,.17,14,10),B.ground('yclo',('#c98a14','#e6a81e','#f4c850'),14.,.5,.01),True));bg.scale=(P.h,)*3
    def fn(p,i,m,t):
        k=bump(i,fs-9,fs-3,fs,fs+5);u=S01((i-fs+5)/9);a=V((-.10,-.30,.98));b=V((.30,-.25,1.02)) if 0 else V((-.46,-.05,1.15));c=V((-.34,-.62,1.28));g=a.lerp(b,S01((i-fs+14)/8)).lerp(c,u);fist(p,'R',g,.75-.65*u,(0,-.3,1),(-.3,-1,.2));put(p.P,bg,i,chest(p,.20,-.21,-.30));palm(p,'L',chest(p,.16,-.30,-.38),(-.9,-.4,.1),True,.4);p.set('chest',Rz(-16*S01((i-fs+14)/8)+30*u));p.look(V((-.5,-2.2,.3)).lerp(V((-.2,-2.6,1.2)),0),.6);p.face(0,0,-6,0,4)
    act(P,1,n,fn,.3);expr(P,[(1,.3),(n,1.)]);L_=V((X0,Y0,FIELD));D.spray((X0-.45,Y0-.55,FIELD+1.27),n,.009,160,(-.5,-1.5,1.3),.9,fs-1,3,life=14,mat=grains())
    egrets(n,[(8.6,4.8,FIELD),(3.9,-1.6,FIELD)]);shot(n,[(0,(6.6,-5.2,-.75),(5.2,1.6,4.4),29),(.55,(6.5,-4.9,-.72),(5.3,1.6,.9),29),(1,(6.3,-4.3,-.72),(5.35,1.4,-1.05),29)])
def s29(n):
    """the cut again: the lake pushes, a little water comes through, the pump lifts it back"""
    o=slice_(n,lk=dict(az=200,elev=46,rot=.3),pal=0,hh=.55,near=10);y=.44;X_=4.0;pettipara((X_,y),n,roof=True);f=[3,int(n*.24),int(n*.36),int(n*.50),int(n*.62)]
    def line(nm,p,w,ks,sp=1.6,sc=2.6):m=flow(nm,sc,.45,emit=.35,soft=.25);o_=ribbon(nm,p,w,m,0.,5) if 0 else None;v=[];u=[];vv=[];q=smooth([(a,0,b) for a,b in p],8);acc=0.
    def strip(nm,p,w,ks,yy,sp=1.6):
        q=smooth([(a,yy,b) for a,b in p],8);P_=np.array([tuple(c) for c in q]);t=np.gradient(P_,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];nn=np.stack([-t[:,2],0*t[:,0],t[:,0]],1);L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P_,axis=0),axis=1))];k=np.linspace(-1,1,5);v=(P_[:,None]+nn[:,None]*k[None,:,None]*w/2).reshape(-1,3);m=flow(nm,2.4,.5,emit=.35,soft=.2);o_=fastmesh(nm,v,gridf(5,len(P_)),m,True,dict(u=np.repeat(L_,5),v=np.tile(k,len(P_))));o_.visible_shadow=False;run(m,n,sp);keyval(m,'front',[(1,-.3),(ks[0],-.3),(ks[1],L_[-1]+.5),(n+2,L_[-1]+.5)])
    for j,(z,d) in enumerate(((-.72,0),(-1.30,5),(-1.85,2))):strip('sp%d'%j,[(-1.25,z),(-.6,z-.07),(.1,z-.05),(.8,z-.22),(1.5,min(z-.35,-1.15)),(2.3,-1.98),(3.3,-2.22)],.05+.015*j,(f[0]+d,f[1]+d),-.05,1.1)
    dw=B.mesh('ditchw',[(3.05,-.02,0),(X_+.4,-.02,0),(X_+.4,.9,0),(3.05,.9,0)],[(0,1,2,3)],lakem('lakein',deep='#06383a',mid='#136a66',lo='#3f9a92'));zkeys(dw,[(1,-2.50),(f[1],-2.40),(f[2],-2.14),(f[4],-2.22),(n+1,-2.18)])
    strip('up',[(X_,-2.35),(X_,-1.6),(X_,-.8),(X_,.05)],.50,(f[2],f[3]),-.09,2.6);strip('bx',[(X_,.20),(2.4,.22),(.6,.22),(-1.95,.20)],.20,(f[3]-4,f[4]),y-.34,2.8)
    R=vallam(cargo='straw');sail(R,(-4.9,6.4),(-3.3,3.4),n,yaw=math.radians(28));poler(R,(0,2.3,R['deck']),0,n,'k1');P=person('p2');Q.on(P,(6.35,.9,hfl(6.3,.9)),-20);idle(P,n,lambda p,i,m,t:(p.hang('L'),p.hang('R'),p.look(V((-.9,-1.4,1.9)),.8)))
    shot(n,[(0,(-1.1,-4.3,-.55),(-.6,0,-.90),30),(.34,(1.0,-4.9,-.75),(.9,0,-1.05),30),(1,(1.9,-11.8,.55),(1.25,0,-.95),27)])
# ================= 2023 =================
BR=('#4a3a2a','#8a6a48','#e8dcc4')
def s30(n):
    W_=1.5;y0=2.0;fb_=at('s30',81.15);o=setup_(n,sky=W.rainy,lk=dict(az=160,elev=42,strength=3.4,D_=600),aim=(1,2),R=14,grass=.8,breach=(y0,W_),hh=.5,pal=4,poles=True,wl=.1,clear=lambda x,y:x<8 and abs(y-2)<2.2);kb=o['wall'].data.shape_keys.key_blocks['open']
    for f,v in((1,0),(fb_,0),(fb_+10,.72),(n+1,1.)):kb.value=v;kb.keyframe_insert('value',frame=f)
    for q in o['poles']+[q for q in bpy.data.objects if q.name.startswith('tf')]:
        if abs(q.location.y-y0)<W_*1.05 and abs(q.location.x)<2:
            d=(q.location.x+2)*1.2;l=q.location.copy();rt=q.rotation_euler.copy()
            for f,u in((fb_-1,0),(fb_+4,.25),(fb_+12,1.)):q.location=l+V((1.2+2.2*u,(q.location.y-y0)*.1*u,-2.3*u))*u;q.rotation_euler=(rt.x,rt.y+1.35*u,rt.z);q.keyframe_insert('location',frame=f);q.keyframe_insert('rotation_euler',frame=f)
    o['mat'].hide_render=False;o['mat'].keyframe_insert('hide_render',frame=1);o['mat'].hide_render=True;o['mat'].keyframe_insert('hide_render',frame=fb_+2)
    B.mesh('core',*B.box(-.1,y0,-3.,2.4,5.2,1.15),claym('bclay',cols=('#4a3128','#74503e','#9c7058'),wl=-9));hx,hz=1.62,-.58;B.mesh('hole',*B.ball(hx-.02,y0,hz,.07,.09,.08,14,10),PL('holem','#1a0e0a',.3),True).name='hole';hl=bpy.data.objects['hole'];hl.hide_render=False;hl.keyframe_insert('hide_render',frame=1);hl.hide_render=True;hl.keyframe_insert('hide_render',frame=fb_+2);[(setattr(hl,'scale',(s,)*3),hl.keyframe_insert('scale',frame=f)) for f,s in((1,1.),(fb_-1,1.)) ]if 0 else None
    MUD=PL('mudjet','#b99668',.18);sc=bpy.context.scene;sc.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
    def face(x,y):                                             # the real surface of the wall below the crack
        p=V((x,y,1.2))
        for _ in range(10):
            hit,q,_n,_i,ob,_m=sc.ray_cast(dg,p,V((0,0,-1)))
            if not hit:return FIELD
            if ob.name.startswith(('wall','land','field','ground','mud')):return q.z
            p=q-V((0,0,.01))
        return q.z
    xs=np.linspace(hx+.03,hx+2.6,26)
    for j,(f0,w0,w1,dy) in enumerate(((-18,.05,.30,0.),(int(fb_*.20),.05,.60,.16),(int(fb_*.42),.06,.95,-.18),(int(fb_*.66),.08,1.7,.05))):   # muddy water runs down the wall, each time wider
        path=[(x,y0+dy*(x-xs[0])/1.2+.05*math.sin(x*5+j*2),face(x,y0+dy*(x-xs[0])/1.2)+.018+.008*j) for x in xs]
        m=D.flowmat('lk%d'%j,1.6,.8,BR,emit=.05,soft=.35);ribbon('lk%d'%j,path,[(w0+(w1-w0)*((x-xs[0])/2.7)**.8)*(1+.10*math.sin(x*9+j)) for x in xs],m,0.,7);run(m,n,3.2);keyval(m,'front',[(1,-.3 if f0>0 else 1.2),(max(2,f0),-.3 if f0>0 else 1.3),(max(3,f0+13),3.6),(n+1,3.6)])
    for j,(vx,sz,k_) in enumerate(((1.1,.007,60),(1.6,.009,80))):D.spray((hx+.02,y0,hz+.03),n,sz,k_,(vx,0,.25),.8,1+int(fb_*.45*j),11+j,every=5,life=11,mat=MUD)
    D.spray((hx+1.7,y0,FIELD+.08),n,.012,40,(.6,0,1.5),1.6,1,3,every=8,life=12,mat=PL('dropb','#d9c8a8',.1,emit=.2))
    mt=D.flowmat('tor',.9,1.0,BR,emit=.05,soft=1.2);xs=np.linspace(-3.5,15,40);p=[(x,y0+.15*math.sin(x),float(np.interp(x,[-3.5,-1.2,.6,2.2,4.2,15],[-.02,-.10,-.55,-1.45,-1.85,-1.95]))) for x in xs];ribbon('tor',p,[float(np.interp(x,[-3.5,-1,1.5,4,15],[4.6,3.9,3.6,5.,11.])) for x in xs],mt,0.,9);run(mt,n,7.5);keyval(mt,'front',[(1,-2),(fb_,-2),(fb_+2,2.5),(n+1,17.)])
    for j in range(5):D.spray((2.6+j*.9,y0+(-1)**j*.5,-1.6),n,.022,90,(2.0,0,2.4),3.,fb_+3+j*2,j,every=9,life=15,mat=PL('dropb','#d9c8a8',.1,emit=.2))
    D_=6.2;shot(n,[(0,(4.05,1.1,-.95),(1.4,2.0,-.70),30),(.38,(5.0,.6,-.95),(1.2,2.0,-.72),33),(.62,(7.8,-.3,-.62),(.9,2.0,-.72),35),(1,(11.4,-1.6,.15),(.9,2.1,-.80),38)])
def s31(n):
    W.rainy(n,az=215,strength=3.2,D_=420);M.setland(seed=3,rough=.25,hills=0.);f0=M._L['f'];M._L['f']=lambda x,y:f0(x,y)*.5-.02;M.land((-9,9,-6,22),.15,B.ground('yard',('#5a4030','#8a6446','#b08c64'),1.4,.7,.04),mid=True);M.leafcols(1)
    hs=[khouse('#2f8f8c',1),khouse('#d8a63a',2),khouse('#c8705a',3)];inst(hs[0],(-1.3,8.2,0),6);inst(hs[1],(6.6,13,0),-14);inst(hs[2],(-9.0,14,0),16);Q.palms(n,[(4.0,6.8,0),(-5.6,7.6,0),(3.0,18,0),(-3,20,0),(9,20,0),(-12,22,0),(12,8,0),(-10,8,0),(0,26,0),(6,28,0)],.25,3,10);B.scatter(B.trees(3,6),[(x,30+abs(x)*.3,-.3) for x in range(-26,28,5)],'tb',1.,1.5,2)
    wm=D.tankwater('fldw',1.3,0.,'#4a3a2a','#8a6a48','#b89a74');run(wm,n,2.2);X_,Y=np.meshgrid(np.linspace(-16,16,60),np.linspace(-9,10.2,60));y=Y+.0;o=fastmesh('fw',np.stack([X_,Y,.16-.34*S(Y+.9*fb(X_*.35,0*Y,o=3,s=3),-2.,10.)],-1).reshape(-1,3),gridf(60,60),wm);zkeys(o,[(1,-.14),(n+1,.24)])
    rg=np.random.default_rng(2);foamat(np.stack([rg.uniform(-5,5,110),rg.uniform(-4,7,110),np.full(110,.10)],1),n,.020);D.rain(0,0,-.1,9.,eye=(((0,-5.2),),1.2),n=n,count=1400,hh=11)
    def wade(kd,pth,fn):P=person(kd);walk(P,n,pth,lambda p,i:fn(p,i,P));expr(P,[(1,.5),(n,.5)],'worry');return P
    bx=K();bx.add(B.box(0,0,-.15,.50,.34,.30),PL('trunkb','#2f5f9a',.45,.3));[bx.add(B.box(x,0,-.155,.03,.35,.31),X.brass()) for x in(-.15,.15)];bx=bx.build('trunk');sk=B.mesh('sack',*B.ball(0,0,0,.20,.19,.30,14,10),B.ground('sackm',('#b99a66','#d8bd8a','#efdcb4'),6.,.5,.01),True)
    def f1(p,i,P):
        if not bx.parent:give(P,bx)
        c=chest(p,0,-.36,-.06);put(P,bx,i,c);[palm(p,S_,c+V((x*.265,0,-.03)),(-x*.2,-1,.1),False,.4) for S_,x in H.SD];p.set('neck',Rz(-10));p.face()
    def f2(p,i,P):
        if not sk.parent:give(P,sk)
        c=chest(p,-.14,.06,.42);put(P,sk,i,c,(0,1.25,.3));fist(p,'R',chest(p,-.30,-.10,.44),.4,(0,-1,.2),(.4,0,1),(-1,-.2,-.2));p.hang('L',12,4,26);p.face()
    wade('p1',[(1.15,1.2,0),(-.15,4.9,0)],f1);wade('p2',[(2.9,3.3,0),(.9,6.0,0)],f2);z=.62
    A=person('p3');Q.on(A,(-2.55,7.35,z),14);lm,l,fl=lantern(s=1.5);l.energy=12;k=K();k.add(B.box(-2.9,8.02,z+1.72,1.1,.26,.04),PL('kdoor','#6a3a22',.65,bump=.4,scale=12));k.build('shelf');LA=local(-2.55,7.35,z,14,A.h);give(A,lm);lm.scale=(1.5*A.h,)*3
    def fa(p,i,m,t):k=S01((i-3)/(n*.7));g=V((-.14,-.38,1.05)).lerp(V((-.20,-.30,1.72)),k);fist(p,'R',g,.8,(0,-.1,1),(.3,-.9,.1));put(p.P,lm,i,g+V((0,-.02,-.50)));palm(p,'L',V((.30,-.30,1.10)),(.1,-.8,.5),True,.2);p.look(g.lerp(V((.5,-2.5,.9)),1-k),.7);p.face(0,0,0,0,2)
    act(A,1,n,fa,.3);expr(A,[(1,.6),(n,.3)],'worry');C=person('boy');Q.on(C,(-1.45,7.25,z),-6);act(C,1,n,lambda p,i,m,t:(p.look(V((.5,-2.5,.5)),.8),p.hang('R'),palm(p,'L',V((.30,-.24,1.15+.1*math.sin(i*.5))),(.2,-.6,.8),True,.15)),.4)
    shot(n,[(0,(1.5,-5.0,.42),(.5,4.5,1.05),29),(1,(.45,-1.5,1.05),(-.75,7.0,1.50),31)])
# ================= every year =================
def s32(n):
    o=setup_(n,lk=dict(az=222,elev=36,strength=5.,rot=.35),aim=(1,2),R=13,grass=.5,hh=.5,pal=4);P=person('far');x,y=.30,1.05;Q.on(P,(x,y,topz(.3)),14);L=local(x,y,topz(.3),14,P.h);c=V((.21,.71,topz(.2)-.015));cl=claylump(.135,3);cl.location=c+V((0,0,.03));f2=int(n*.55)
    for f in range(1,n+2):q=1-.35*S01(f/f2)-.03*abs(math.sin(f*.22))*(f<f2);cl.scale=(1.05+.22*S01(f/f2),1.0+.2*S01(f/f2),q);cl.keyframe_insert('scale',frame=f)
    def fn(p,i,m,t):
        k=S01((i-f2)/12);kneel(p,42-15*k,.30);pr=abs(math.sin(i*.22))*(1-k);[palm(p,S_,L(c+V((xx*.085,.01,.145-.030*pr-.028*S01(i/f2)))),(-xx*.35,-.95,-.12),False,.14) for S_,xx in H.SD];p.look(L(c).lerp(L((.0,-2.6,1.9)),k),.72);p.face(0,0,-10*(1-k),0,3+3*k)
    act(P,1,n,fn,.2);expr(P,[(1,.15),(f2,.2),(n,.95)]);R=vallam(cargo='straw');sail(R,(-3.6,10),(-3.0,4.6),n);wake(R);poler(R,(0,2.3,R['deck']),0,n,'k1');zz=topz(.3)
    shot(n,[(0,(-.12,-.62,zz+.62),(.18,.45,zz+.06),40),(.45,(-.10,-.85,zz+.70),(.19,.50,zz+.22),40),(1,(-.28,-1.05,zz+1.06),(.20,.72,zz+.74),40)],fstop=5.)
def s33(n):
    """one move, one year: green, rain and flood, the water leaves, green again"""
    a,b,c,d=int(n*.12),int(n*.40),int(n*.56),int(n*.80);o=slice_(n,sky=lambda n,**k:W.turning(n,[(1,0),(a,.15),(b,1.),(c,.85),(d,0),(n+2,0)],second='storm',**k),lk=dict(az=205,elev=44,rot=.15),pal=0,level=-2.6,near=10);zkeys(o['in'],[(1,-2.6),(a,-2.35),(b,-.03),(c,-.06),(d-4,-2.2),(d+6,-2.7)]);f2=waterface('wface2',.78);run(f2,n,1.);q=B.mesh('wf2',[(1.0,-.02,-1.),(58,-.02,-1.),(58,-.02,0),(1.0,-.02,0)],[(0,1,2,3)],f2);q.visible_shadow=False;q.location.z=0
    H_=2.35;q.data.vertices[0].co.z=q.data.vertices[1].co.z=-1;q.location.z=-H_
    for v in q.data.vertices:v.co.z=(v.co.z+1)*1.
    lv=lambda f:float(np.interp(f,[1,a,b,c,d-4,d+6,n+2],[-2.6,-2.35,-.03,-.06,-2.2,-2.7,-2.7]))
    for f in range(1,n+2):q.scale=(1,1,max(.001,lv(f)+H_));q.keyframe_insert('scale',frame=f)
    for _,r in o['rice']:grow(r,[(1,1.),(b,1.),(b+2,0.),(d-3,0.),(n-1,1.)])
    wm=[(s,z) for s,z in PROF if s>=1.0];P_=[(3.0,-.03,-2.35)]+[(s,-.03,z) for s,z in reversed(wm)]
    keyval(o['fm'],'green',[(1,1.),(b,.6),(c,0.),(d,.1),(n+1,.9)]);R=vallam(cargo='straw');sail(R,(-2.5,1.4),(-2.35,7.5),n);poler(R,(0,2.3,R['deck']),0,n,'k1');D.rain(0,-1,-2.,9.,eye=(((1,-10),),2.),n=n,count=2200,hh=11,ks=None) if 0 else None
    shot(n,[(0,(-1.5,-9.9,.75),(-.30,0,-.72),29),(1,(3.4,-12.5,4.6),(1.2,1.5,-1.35),29)])
LB=[(0.,58.,-36.,50.),(0.,60.,62.,140.),(0.,64.,152.,240.),(70.,132.,-30.,40.),(70.,140.,52.,130.),(74.,138.,142.,230.),(150.,215.,-10.,70.),(152.,220.,84.,170.),(-96.,-30.,30.,100.),(-100.,-32.,112.,190.),(-104.,-34.,202.,280.),(-180.,-112.,60.,140.),(-184.,-112.,152.,240.),(2.,66.,252.,330.),(78.,150.,242.,320.),(-98.,-34.,-52.,18.),(230.,300.,40.,130.),(-270.,-196.,90.,180.)]
def s34(n):
    W.gold(elev=17,az=262,n=n,rot=.35,D_=2200,cloud=.9,strength=6.2);pp=fields(n,LB,flood=(6,10,14),main=0,wgrass=.8);shore(n,R=430,k=360,c=(20,120),w=120);pt=rect(*MAIN,r=2.2,at=(0,0),near=26.,fine=.5,far=3.5);polerows(pt,.60,.40,at=(0,0),R=26);tuftsn(pt,260,(0,0),20);field(at=(6,0),near=12);rice(at=(5,-1),near=10);wallpalms(n,[(.2,y,.1) for y in(22,31,39)]+[(57.5,y,.1) for y in(0,20,40)])
    R=vallam(cargo='straw');sail(R,(-2.9,-9.5),(-2.7,-3.0),n);wake(R);poler(R,(0,2.3,R['deck']),0,n,'k1');z=lambda y:hfl(4.3,y);farmer(n,[(4.35,1.5,z(1.5)),(4.3,-2.9,z(-3))],turn=-14,pitch=8);birds(n,(10,30,26),14,26,5,1.1)
    shot(n,[(0,(7.2,-13.5,2.2),(1.2,-1.5,-.7),27),(.30,(8.5,-20.,7.5),(3.,4.,-1.5),27),(1,(14.,-70.,60.),(16.,88.,-4.),27)])
EXPO=dict(s34=.28,s20=.22,s10=.2,s11=.2)
def quick():
    """layout check without the heavy renderer: flat colours in Workbench"""
    FIX=dict(p_skin='#6b432b',p_cloth='#e6d3a0',p_hair='#15100e',p_eye='#f0ece4',lake='#0e6f7c',lakein='#1f7f78',wface='#1f9a9c',fieldm='#5c9a34',wheelw='#97623a',shorem='#4f8a30',bmat='#c49c55')
    for m in bpy.data.materials:
        c=FIX.get(m.name);col=B.rgb(c) if c else None
        if not col and m.use_nodes:
            rs=[q for q in m.node_tree.nodes if q.type=='VALTORGB'];b=m.node_tree.nodes.get('Principled BSDF')
            col=tuple(rs[0].color_ramp.evaluate(.55)) if rs else tuple(b.inputs['Base Color'].default_value) if b else (.5,.5,.5,1)
        a=1.
        if m.name in('wface',):a=.55
        if m.name.startswith(('beam','foam','puff','dust','rain')):a=.25
        m.diffuse_color=(*[x**.8 for x in col[:3]],a)
    s=bpy.context.scene;s.render.engine='BLENDER_WORKBENCH';h=s.display.shading;h.light='STUDIO';h.color_type='MATERIAL';h.show_shadows=True;h.show_cavity=True;h.background_type='VIEWPORT';h.background_color=(.45,.70,.88);s.display.render_aa='FXAA';s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0
if __name__=='__main__':
    a=B.args();mode=a[0]
    for s in a[1:]:
        s,_,fx=s.partition('@');t=time.time();B.reset(3);W.AIRS.clear();W.POST.clear();M._L.clear();n=N(s)
        try:
            globals()[s](n);W.air();B.setup((4 if mode=='draft' else 20) if mode!='film' else 12,blur=mode=='film',exposure=EXPO.get(s,.14))
            if mode=='wb':quick()
            if mode=='draft':q=bpy.context.scene;q.eevee.use_raytracing=False;q.eevee.shadow_ray_count=1;q.eevee.shadow_step_count=2;q.render.use_persistent_data=True
            if mode!='film':
                for i,k in ([(x,int(x)) for x in fx.split(',')] if fx else [(0,1),(1,n//2),(2,n)]):t1=time.time();B.still(f'{"kw" if mode=="wb" else "kt"}-{s}-{i}',k,dict(draft=27,wb=25).get(mode,40));print('FRAME',s,k,'of',n,round(time.time()-t1,1),'s',flush=True)
            else:B.film(DIR+'/'+s,1,n)
            print('SHOT',s,n,'frames',round(time.time()-t,1),'s',flush=True)
        except Exception as e:
            import traceback;traceback.print_exc();print('FAILED',s,e,flush=True)
