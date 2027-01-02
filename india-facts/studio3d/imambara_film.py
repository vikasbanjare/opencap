"""How the great hall of the Bada Imambara stands without a pillar. Blender -b --factory-startup -P imambara_film.py -- still|film <shot> [<shot> ...]
Shot times are raw narration seconds (first word of each picture, episodes/uttarpradesh-06-imambara/words.txt); the film runs at TEMPO."""
import sys,os,math,random,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,imambara as M
from lib import V
from mathutils import Matrix
from imambara import H,I,J,Q,D,K,Soup,PL,keyval,act,lean,reach,local,kneel,squat,both,hold,Rx,Ry,Rz,S01,key,grip,palm,inst,A,ZS,RISE,TV,LEN,ZT,G,X1,X2,X3,TAU
TEMPO=1.16;FPS=24;DIR='kf-imambara'
T=[('s01',0),('s02',2.24),('s03',4.60),('s04',6.88),('s05',9.813),('s06',11.64),('s07',14.72),('s08',17.68),('s09',19.36),('s10',21.60),('s11',24.56),('s12',28.48),('s13',30.32),('s14',34.04),('s15',36.24),('s16',38.72),('s17',41.68),('s18',44.40),('s19',47.12),('s20',49.20),('s21',53.04),('s22',55.92),('s23',58.40),('s24',61.32),('s25',63.20),('s26',66.96),('s27',70.56),('s28',74.24),('s29',75.76),('s30',77.32),('s31',79.12),('s32',80.36),('s33',82.88),('s34',84.40),('s35',87.44),('s36',89.76),('s37',92.56),('s38',95.04),('s39',98.00),('s40',99.28),('end',102.8)]
F={a:(round(t/TEMPO*FPS),round(T[i+1][1]/TEMPO*FPS)) for i,(a,t) in enumerate(T[:-1])}
N=lambda s:F[s][1]-F[s][0]
RAW=dict(T)
def at(s,raw):return max(1,min(N(s),int((raw-RAW[s])/TEMPO*FPS)+1))          # frame inside shot s of a raw narration time
def cam(lens,fstop=None):c=B.cam(lens,fstop);c.data.clip_end=9000;c.data.clip_start=.04;return c
def go(lens,n,*k,e=B.ease,fstop=None):c=cam(lens,fstop);B.move(c,list(k),1,n,e);return c
def man(kind,x,y,z,rz,n,fn=None,anim=None,kw={},amt=.45,**k):
    """rz 0 looks at the camera (-y), + turns to the picture's right. fn(p,i,L) works in world metres: L(world point) -> the person's own space"""
    P=M.person(kind,**k);P.root.location=(x,y,z);P.root.rotation_euler=(0,0,math.radians(rz));bpy.context.view_layer.update()
    if anim:P.hits=getattr(H,anim)(P,1,n,**kw)
    if fn:L=local(x,y,z,rz,P.h);act(P,1,n,lambda p,i,m,T_:fn(p,i,L),amt)
    return P
def vis(o,ks):
    for x in(o if isinstance(o,(list,tuple)) else [o]):
        for f,v in ks:x.hide_render=not v;x.keyframe_insert('hide_render',frame=int(f))
def rnd(k,x0,x1,y0,y1,z=0.,seed=1,gap=1.):
    r=random.Random(seed);o=[];q=0
    while len(o)<k and q<4000:
        q+=1;x,y=r.uniform(x0,x1),r.uniform(y0,y1)
        if all(math.hypot(x-p[0],y-p[1])>gap for p in o):o.append((x,y,z))
    return o
def crowd(k,pts,n,kinds=M.VIS,anim=('stand','talk','look_up'),seed=1,face=None):return H.crowd(k,list(kinds),pts,list(anim),seed,1,n,face)
def area(loc,to,size,e,col=(1,.86,.64)):
    d=bpy.data.lights.new('ar','AREA');d.shape='RECTANGLE';d.size,d.size_y=size;d.energy=e;d.color=col;o=B.link(bpy.data.objects.new('ar',d));o.location=loc;o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler()
    try:d.use_shadow=False
    except Exception:pass
    return o
def box(x,y,z,w,d,h,m,name='bx'):return B.mesh(name,*B.box(x,y,z,w,d,h),m)
def inside(n,painted=True,elev=27,az=100,strength=7.,fill=.34,up=1500,trim=True,L=LEN,light={}):
    """the hall from inside, garden light falling in from the right"""
    r={'sun':M.day(n,elev,az,strength,fill,**{**dict(amb=(.86,.76,.60,1)),**light})};area((-2.5,-1.,5.5),(0,9,1.),(4,4),260);wl=None if painted else [M.lakh('lakhin',.36,.11)]*3
    for s in(-1,1):
        r['w%d'%s]=M.sidewall(s,L,mats=wl);box(s*(A+.8),L/2,6.0,1.6,L,2.85,M.lime('limei',('#c8a566','#e3c78f','#f2dfb2'),dirt=.2) if painted else M.lakh('lakhin',.36,.11))
        if trim and painted:M.trimhall(s,L)
    r['vault']=M.ring(L,mats=[M.conc(),M.paint() if painted else M.under(),M.skin()]);M.endwall(L,not painted);M.sidewall(-1,L,False);box(-15.5,L/2,6.0,15,L,.3,M.lime());box(0,L/2,-.5,60,L+30,.5,M.floorm() if painted else M.earthm(),'floor');M.lawn(-.52);M.treeline(-10,70,48,95,26,-.5,5,(1.6,2.4));M.hedge(34,25,1.2,60,1.1,-.5)
    if up:area((0,L*.30,.4),(0,L*.30,9),(13,L*.55),up);area((0,L*.75,.4),(0,L*.75,9),(13,L*.4),up*.6)
    return r
def section(n,passages=True,elev=38,az=212,strength=4.6,fill=.60,up=2200,front=True,vault=True,mass=True,painted=True,trees=True,**k):
    """the building cut through, seen from outside"""
    r=dict(sun=M.day(n,elev,az,strength,fill));r.update(M.hall(painted,passages=passages,vault=vault,mass=mass,trim=painted,roof=mass,**k));M.lawn(-.5)
    if front:(box(0,-3.05,-.49,60,6,.49,M.pavem(),'fr'),box(0,-26,-.49,7.,40,.47,M.pavem(),'fr'),box(0,-26,-.495,140,40,.465,M.lawnm(),'fr'),[M.flowers(s*4.2 if s>0 else -20,20 if s>0 else -4.2,-6.8,-.03,3+s,220) for s in(-1,1)])
    if trees:M.treeline(60,120,-130,130,46,-.5,7,(2.2,3.4))
    if up:area((0,12,.4),(0,12,9),(13,24),up)
    return r
def garden(n,z=0.,light={},trees=True,front=True):
    r=dict(sun=M.day(n,**light));M.lawn(z);return r
def question(p,i,f0=0):
    """open hands: how can that be?"""
    k=S01((i-f0)/9)
    for S_,x in H.SD:palm(p,S_,V((x*.24,-.14,.92)).lerp(V((x*.36,-.36,1.12+.02*math.sin(i*.25+x))),k),(x*.35,-1,.15),True,.14)
def dash(p0,p1,r=.05,name='meas',c='#ffcf4a',e=1.8,d=.8,g=.45):return J.dashes([p0,p1],r,d,g,J.chalk(name,c,e))
# ================= opening =================
def s01(n):
    inside(n)
    man('vw',-.95,6.6,0,22,n,anim='look_up',kw=dict(pitch=36,shade=False));man('child',-.10,6.2,0,8,n,anim='look_up',kw=dict(pitch=38));man('vm',1.05,7.3,0,-24,n,anim='look_up',kw=dict(pitch=34));crowd(9,[(-4.6,17,0),(-3.4,19,0),(2.8,16,0),(4.4,21,0),(-1.6,26,0),(1.0,31,0),(5.0,33,0),(-5.0,35,0),(-.5,40,0)],n,face=(0,0,20))
    go(17,n,(0,(.10,3.1,1.15),(0,14,4.4)),(1,(.0,2.4,1.25),(0,14,6.6)))
def s02(n):
    inside(n);a,b,c=at('s02',2.5),at('s02',3.45),at('s02',4.35);gm=M.ghostm('ghostp','#f05a00');S=Soup()
    for x in(-3.9,3.9):
        for y in(13,20.5,28,35.5):S.part(B.lathe(x,y,[(.85,0),(.85,.35),(.55,.5),(.50,.9),(.46,10.6),(.62,11.0),(.92,11.5),(.92,12.0)],20))
    P=S.obj('gp',gm);P.visible_shadow=False;key(P,1,sc=(1,1,.001));key(P,a-4,sc=(1,1,.001));key(P,a+8,sc=(1,1,1));keyval(gm,'a',[(1,1.),(b-6,1.),(b+4,0.),(n+1,0.)]);gb=M.ghostm('ghostb','#f05a00');S=Soup()
    for y in(13,20.5,28,35.5):S.box(0,y,10.6,14.6,.7,.8)
    for x in(-3.9,3.9):S.box(x,24,11.4,.55,34,.6)
    W=S.obj('gb',gb);W.visible_shadow=False;keyval(gb,'a',[(1,0.),(b+1,0.),(b+9,1.),(c-2,1.),(c+8,0.),(n+12,0.)])
    def fn(p,i,L):k=S01((i-b)/12);question(p,i,int(n*.70));p.look(V((-1.6,-2.2,2.5)).lerp(V((.9,-1.6,3.0)),k),.8);p.face(0,0,8,3,7)
    man('vm2',-3.4,7.0,0,-20,n,fn);go(18,n,(0,(-5.3,4.0,1.5),(-.2,15,4.6)),(1,(-5.5,3.7,1.6),(0,15,5.0)))
# ================= the maze =================
def lampof(P,S_='R',e=55):
    """a small torch in the hand, with its light"""
    p=[H._lathe([(.012,-.07),(.014,-.06),(.014,.05),(.024,.07),(.024,.09)],14,H.STEEL)];H._tool(P,'torch','hand'+S_,H._gripM(P,S_),p)
    return P
def s03(n):
    M.day(n,58,205,4.4,.75);op=M.mazeplan(7,11,5,.10);o,C,_=M.maze(7,11,seed=5,op=op);M.lawn(-14.)
    def lost(ph):
        def fn(p,i,L):a=math.sin(i*.13+ph);p.add('chest',Rz(16*a));p.look(V((1.5*a,-1.,1.75+.5*max(0,math.sin(i*.09+ph)))),.95);p.hang('L',9,4,20);palm(p,'R',V((-.32,-.34,1.18+.03*a)),(-.3,-1,.2),True) if ph<2 else p.hang('R',9,4,20);p.face(0,8*a,6,3,8)
        return fn
    ok=[(i,j) for j in(1,2,3,4,5,6) for i in range(1,6) if frozenset(((i,j-1),(i,j))) in op];random.Random(6).shuffle(ok);ch=[]
    for q in sorted(ok,key=lambda q:q[1]):
        if all(abs(q[0]-u)+abs(q[1]-v)>1 for u,v in ch) and len(ch)<7:ch.append(q)
    for m,(i,j) in enumerate(ch):x,y,z=C(i,j);man(('vm','vw','vm2','vw2','child','vm','vw')[m],x,y-.1,z,(-1)**m*12,n,lost(m*.9))
    for (i,j),(a,b) in(((1,6),(1,7)),((5,7),(5,8))):
        p,q=C(i,j),C(a,b);w=M.person('vw2');H.walk(w,1,n,[(p[0],p[1]+.3,0),(q[0],q[1]+2,0)])
    go(27,n,(0,(.2,-2.7,5.8),(.1,2.9,.9)),(1,(.1,-3.4,8.8),(.0,4.4,.5)))
def corridor(w=1.12,hh=2.5,fork=0.):
    """a passage towards the camera that splits left and right at y=fork"""
    m=M.lime('corr',('#8a6338','#b98e56','#d8b67e'),dirt=.6,reveal=.42,bh=.075);S=Soup()
    for s in(-1,1):S.box(s*(w/2+1.),-4.,0,2.,7.2+fork*2,hh+1.,m=0);S.box(s*2.6,fork+1.25,0,3.2,.35,hh+1,m=0)
    S.box(0,fork+1.72,0,8,.6,hh+1,m=0);v=[];f=[];g=12
    for y in(-7.6,fork-.4):
        for i in range(g+1):a=math.pi*i/g;v.append((-math.cos(a)*w/2,y,hh-.42+.42*math.sin(a)))
    S.add(v,I.gridf(g+1,2));S.box(0,fork+.5,hh,8,2.4,.5,m=0);S.box(0,-2,-.2,9,14,.2,m=1);S.obj('corr',[m,M.pavem()])
def s04(n):
    I.night(150,50,.25,.10,stars=False);M.prime();corridor()
    def fn(p,i,L):
        t=i/n;a=-1 if t<.30 else 1 if t<.62 else 0;a0=math.sin(i*.12);k=S01((i-n*.30)/8);k2=S01((i-n*.66)/8);y=(-1+2*k)*(1-k2);p.add('chest',Rz(26*y),Rx(4));p.look(V((1.5*y,-1.0+.2*abs(y),1.55+.25*k2)),.95);grip(p,'R',V((-.20+.20*y,-.40,1.18+.01*a0)),.8,(0,-1,.25),(.4,0,.6));palm(p,'L',V((.30,-.26,1.02+.22*k2)),(.3,-1,.1),True);p.face(0,10*y,0,2+2*k2,6)
    P=man('vm2',0,-.30,0,0,n,fn);lampof(P)
    def fb_(p,i,L):p.look(V((-.9+.5*math.sin(i*.1),-1.6,1.5)),.9);p.add('hips',Ry(4));grip(p,'R',V((-.30,-.18,1.25)),.3);p.hang('L',8,4,18);p.face(0,0,0,2,8)
    man('vw',.98,.62,0,-24,n,fb_);l=Q.lamp((-.12,-.95,1.35),17,(1,.76,.44),.05);key(l,1,loc=(-.45,-.95,1.35));key(l,int(n*.30),loc=(-.45,-.95,1.35));key(l,int(n*.30)+9,loc=(.35,-.95,1.35));key(l,int(n*.66),loc=(.35,-.95,1.35));key(l,int(n*.66)+9,loc=(-.10,-1.0,1.35))
    Q.lamp((2.2,.55,1.9),70,(1,.82,.55),.2);Q.lamp((-2.2,.55,1.9),70,(1,.82,.55),.2);Q.lamp((0,-3.0,2.0),18,(1,.80,.55),.4);go(27,n,(0,(.10,-3.35,1.45),(.05,0,1.28)),(1,(-.06,-2.85,1.45),(0,0,1.32)))
def s05(n):
    section(n,passages=True);f=at('s05',10.3)
    def fa(p,i,L):k=S01((i-f)/10);question(p,i,f);p.look(V((.5,-1.2,1.7)).lerp(V((.05,-2,1.72)),k),.9);p.face(0,0,0,4+3*math.sin(i*.6),9)
    man('vw',-.72,-29.2,0,14,n,fa);man('vm',.85,-28.5,0,196,n,anim='point',kw=dict(target=(1.2,0,15),hand='R'));go(24,n,(0,(0,-33.6,2.0),(0,-10,5.0)),(1,(0,-33.1,2.1),(0,-10,5.1)))
def lights(n,f0,f1,side=1,e=5.):
    """warm light goes on in the passages, one after the other"""
    P=sorted(M.PASS,key=lambda q:(q[1],q[0]));m=len(P)
    for i,(x,z) in enumerate(P):
        g=M.glow('pl%d'%i,'#ffb347',.05);f=int(f0+(f1-f0)*i/m);keyval(g,'e',[(1,.02),(f,.02),(f+5,1.6),(n+8,1.6)]);o=B.mesh('pg',[(side*x-.5,2.4,z),(side*x+.5,2.4,z),(side*x+.5,2.4,z+1.93),(side*x-.5,2.4,z+1.93)],[(0,1,2,3)],g);o.visible_shadow=False
def s06(n):
    section(n);lights(n,at('s06',12.2),at('s06',14.0));r=random.Random(3);pp=[(12.0,9.7),(16.3,9.7),(20.5,9.7),(10.7,12.4),(15.0,12.4),(19.3,12.4),(11.75,15.05),(16.05,15.05)]
    for i,(x,z) in enumerate(pp):man(M.VIS[i%4],x,.55,z,r.uniform(-30,30),n,anim=('look_up','talk','stand')[i%3])
    go(27,n,(0,(5.,-19,4.0),(9.5,0,5.6)),(.45,(12.5,-16,11.),(14.2,0,12.2)),(1,(15.0,-14.0,12.3),(14.9,0,12.7)))
# ================= the place =================
def plaza(n,light={},y=0.,W=9.,z=0.):
    """garden with a brick walk along y"""
    r=garden(n,z,light);box(0,60,z-.3,W,240,.33,M.pavem(),'walk');[box(s*(W/2+.2),60,z-.3,.4,240,.42,M.lime('kerb',('#b08f5c','#d8bb84','#ead3a2'))) for s in(-1,1)];return r
def s07(n):
    plaza(n,dict(az=214,elev=38));M.gate(y=18.);o=M.facade(lit=False);o.location=(0,120,2.);T_=[(s*x,y) for s in(-1,1) for x,y in((17,26),(22,44),(27,64),(19,86),(30,20))];M.grove(T_,0,3,(1.5,2.0));c=M.cypress();[inst(c[i%3],(s*7.2,26+i*9,0),i*40,.9) for i in range(8) for s in(-1,1)]
    for s in(-1,1):M.hedge(s*8.2,4,5.,2.2,.8);M.flowers(s*5.6 if s>0 else -11,11 if s>0 else -5.6,1.6,0,3+s,150)
    for k,x,y,v in(('vw',-1.15,1.6,.8),('vm',.10,3.0,.8),('vw2',1.35,2.0,.8)):P=M.person(k);H.walk(P,1,n,[(x,y+1.2,0.03),(x*.9,y+1.2-v*n/24*1.2,0.03)])
    crowd(8,rnd(8,-3.6,3.6,14,34,.03,3),n,anim=('stand','talk'));go(25,n,(0,(.6,-3.6,1.5),(0,18,6.2)),(1,(.2,-3.9,1.5),(0,18,8.0)))
def front(n,light={},gd=True,**k):
    r=garden(n,G,{**dict(az=222,elev=36),**light});o=M.facade(**k);box(0,-60,G-.3,11,96,.33,M.pavem(),'walk');[box(s*5.7,-60,G-.3,.4,96,.42,M.lime('kerb',('#b08f5c','#d8bb84','#ead3a2'))) for s in(-1,1)];c=M.cypress()
    if gd:
        for s in(-1,1):
            [inst(c[i%3],(s*(9.0+(i%2)*.2),-19-i*9.5,G),i*40,.85) for i in range(6)]
            M.hedge(s*22,-24,8,1.2,.9,G);M.flowers(s*18 if s>0 else -27,27 if s>0 else -18,-30,G,5+s,200)
        M.treeline(40,80,-120,120,46,G,7,(2.4,3.4));M.grove([(-52,-30),(-58,-12),(54,-34),(60,-14),(-49,-52),(50,-58)],G,3,(1.6,2.1))
    return o
def s08(n):
    front(n,dict(az=226));y=-62.
    v=n/24*.95
    for k,x,y,dx in(('vw2',-15.4,-38.6,-.25),('vm',-14.2,-37.4,.1),('child',-14.75,-39.4,0)):P=M.person(k);H.walk(P,1,n,[(x,y+v,G+.03),(x+dx,y,G+.03)])
    box(-14.6,-34,G-.3,3.2,30,.33,M.pavem(),'walk2');crowd(16,rnd(16,-5,5,-44,-14,G+.03,4),n,anim=('stand','talk','look_up'),face=(0,0,4));go(23,n,(0,(-16.2,-43.0,G+1.5),(-4.,0,2.6)),(1,(-16.8,-43.4,G+1.9),(-3.,0,3.0)))
# ================= length =================
def s09(n):
    inside(n,az=98);L=M.linem('lenl','#ffb21e',5.);o=I.sweep('lenline',[(0,y,.06) for y in np.linspace(9.,LEN-.3,60)],[.09]*60,L,8);o.visible_shadow=False;f=at('s09',20.9);keyval(L,'front',[(1,0),(4,0),(f,o['len']+1),(n+1,o['len']+1)])
    for y in np.arange(9,49,5):box(0,y,.0,1.5,.10,.03,PL('tick','#e08a10',.6,emit=.5))
    m=man('vm',-.95,8.8,0,24,n,lambda p,i,L_:(lean(p,30,.10,.05),palm(p,'L',L_((-.12,8.9,.95)),(.8,-.6,0),True),p.hang('R',9,4,18),p.look(V((1.2,-1.0,1.2)),.8),p.face(0,0,0,3,6)));man('vw2',1.1,48.0,0,-8,n,anim='stand')
    def fn(p,i,L_):p.add('chest',Rz(-20));reach(p,'L',V((.42,.30,1.35)),(0,0,1),(.4,.9,.1),.15);p.hang('R',9,4,18);p.look(V((-.3,-1.4,1.6)),.8);p.face(0,0,0,6*abs(math.sin(i*.4)),7)
    man('vw',1.25,9.6,0,-20,n,fn);go(20,n,(0,(.45,4.6,1.7),(0,18,3.0)),(1,(.15,4.3,3.4),(0,20,2.6)))
def s10(n):
    inside(n,trim=True,az=98);bs=[];P=9.6+.28
    for q in('#0f7a5c','#b5442f','#d9982c'):b=B._hide(M.bus());b.data.materials[0]=PL('busg'+q[1:],q,.35);bs.append(b);f1=int(n*.62)
    for i in range(5):
        y=.25+4.8+P*i;o=inst(bs[i%3],(0,y,0))
        g=2+i*max(3,int(f1/5.5));vis(o,[(0,False),(4+(4-i)*0+i*int(n*.11),True)])
        for f,z in((4+i*int(n*.11),.9),(8+i*int(n*.11),-.03),(11+i*int(n*.11),0)):o.location=(0,y,z);o.keyframe_insert('location',frame=f)
    man('vm',3.2,3.2,0,-16,n,anim='look_up',kw=dict(pitch=10,shade=False));man('child',-3.0,2.2,0,18,n,anim='point',kw=dict(target=(0,20,2.2),hand='L'))
    go(19,n,(0,(5.2,-5.6,5.6),(-.2,13,1.6)),(1,(4.6,-6.6,11.2),(-.4,17,.6)))
# ================= the four steps =================
def site(n,walls=True,top=4.,L=LEN,light={},end=True,scaf=True):
    """raw brick walls under the open sky"""
    r=dict(sun=M.day(n,**{**dict(az=214,elev=44,strength=5.),**light}));m=M.lakh('lakhin',.36,.11)
    if walls:
        for s in(-1,1):M.sidewall(s,L,mats=[m]*3);box(s*(A+.8),L/2,6.0,1.6,L,2.8,m);M.sidewall(s,L,False,mats=[m]*3)
    M.lawn(-.52);box(0,8,-.5,120,90,.5,B.ground('sitem',('#8a6040','#b08258','#cda679'),.5,.7,.05,fine=10),'gr');M.treeline(62,110,-110,110,44,-.5,7,(2.4,3.6))
    if scaf:J.scaffold(8.6,10.8,-1.6,-.3,0,9.4,1.8,3);J.scaffold(-10.8,-8.6,-1.6,-.3,0,9.4,1.8,4)
    return r
def tools(x,y,seed=1):M.heap(x,y,.75,.55,M.conc('heapc',sc=14.),seed=seed)
def s11(n):
    site(n);M.mouldgrow([(1,2.3,.6),(n+1,4.4,.6)]);bt=.74;bench=M.mudm('bench');st=Soup();st.box(0,-2.6,0,4.6,1.0,bt,m=0);st.obj('bench',bench);md=B.ground('wetmud',('#4a3322','#6b4c32','#87633f'),3.,.8,.02,rough=.5);box(0,-2.6,bt-.005,4.55,.95,.035,md)
    r=random.Random(2);bz=bt+.03
    for i in range(14):
        x=-2.1+i*.32
        if abs(x+.55)<.34 or abs(x-.72)<.34:continue
        q=M.brick(1.45,'lb%d'%i);q.location=(x,-2.86+.02*r.random(),bz);q.rotation_euler.z=r.uniform(-.05,.05)
        q=M.brick(1.45,'lc%d'%i);q.location=(x+.1,-2.62,bz);q.rotation_euler.z=r.uniform(-.05,.05)
    M.brickpile(-1.45,-2.42,bt+.03,2,2,5,8,1);M.brickpile(1.60,-2.45,bt+.03,2,2,5,-6,2);per=30
    def mason(sx,px):
        """takes a brick from the pile, lays it on the wet mud, presses it"""
        def W(i):
            t=(i%per)/per;a=V((px,-2.30,bz+.36));b=V((sx,-2.88,bz+.03));u=S01(t/.42);p=a.lerp(b,u);p.z+=.22*math.sin(math.pi*u);return p if t<.72 else b
        return W
    for k,sx,mx,px,ph in(('w0',-.55,-.60,-.98,0),('w2',.72,.77,1.15,13)):
        W=mason(sx,px)
        for c in range(-1,n//per+2):
            q=M.brick(1.45,'mv');g0=c*per-ph
            vis(q,[(0,False),(max(0,g0)+1,g0+per>1),(g0+per+1 if g0+per+1>1 else 1,False)] if c<99 else [])
            for f in range(max(1,g0+1),min(n,g0+per)+1):q.location=W(f+ph)+V((0,0,-.03));q.rotation_euler.z=.06*c;q.keyframe_insert('location',frame=f)
        s0=M.brick(1.45,'fix');s0.location=(sx,-2.88,bz)
        def fn(p,i,L,W=W,ph=ph,sx=sx,px=px):
            w=W(i+1+ph);lean(p,34+4*math.sin((i+ph)*.2),.10,.10);S1,S2=('R','L') if px<sx else ('L','R');x=1 if S1=='L' else -1;palm(p,S1,L(w+V((0,.04,.045))),(0,-1,-.25),False,.35);palm(p,S2,L((sx+(.30 if px<sx else -.30),-2.62,bz+.07)),(0,-1,-.2),False,.2);p.look(L((sx,-3.1,1.0)),.55);p.face(0,0,-4,2,2)
        man(k,mx,-1.90,0,0,n,fn)
    c1=H.crowd(5,['w1','w3','w4'],[[(-6+i*2.6,2+i*1.4,0),(-5+i*2.6,9,0)] for i in range(5)],'carry',4,1,n);
    for e in c1:
        for f,z in((1,2.3),(n,4.4)):e.location.z=z;e.keyframe_insert('location',index=2,frame=f)
    go(27,n,(0,(.40,-5.5,1.75),(.08,-1,1.25)),(1,(.15,-5.05,1.85),(.10,-1,1.30)))
def s12(n):
    site(n,scaf=True);f=int(n*.62);M.mouldgrow([(1,6.6,0.),(f,15.4,0.)],slope=.02,rough=.05);L=M.linem('shape','#ffb21e',5.);o=M.curveline(-.2,L,.13,A+.02,RISE+.02);keyval(L,'front',[(1,-1),(int(n*.30),-1),(int(n*.86),o['len']+1),(n+1,o['len']+1)])
    for k,x,y,d in(('w3',-1.3,-20.8,.9),('w4',.35,-19.6,.9),('w0',1.15,-21.0,.9)):P=M.person(k);v=n/24*1.05;H.carry(P,1,n,[(x-.4,y+1.2,0),(x-.4+v*.35,y+1.2-v,0)])
    pts=[(x,1.2,15.0*0) for x in(-3.5,-1.2,1.4,3.6)];crowd(10,rnd(10,-15,15,-14,-3,0,3),n,M.WK,('stand','talk'),face=(0,0,8));go(24,n,(0,(.2,-26.0,1.9),(0,-6,5.6)),(1,(0,-26.6,2.1),(0,-6,6.0)))
def zc(x):return RISE*(math.sqrt(max(0,1-(x/A)**2))-1)
def crownset(n,th,skinm=None,wet=0.,light={},w=6.4,face=0.,dep=16.,back=True):
    """the top of the mould near the crown, brought down to z=0; a coat of thickness th begins at y=face and is cut towards the camera"""
    r=dict(sun=M.day(n,**{**dict(az=216,elev=44,strength=5.),**light}));M.lawn(-16.);xs=np.linspace(-w,w,61);mm=M.mudm('moulds')
    if face>-3:g=np.linspace(-6,face+.3,24);X,Y=np.meshgrid(xs,g);Z=np.vectorize(zc)(X)+.02*I.fb(X*2.2,Y*2.2,o=4);M.fastmesh('mtop',np.stack([X,Y,Z],-1).reshape(-1,3),I.gridf(61,24),mm,True)
    S=Soup();a=[(x,zc(x)) for x in xs];b=[(x,zc(x)+th) for x in xs];v=[(x,face,z) for x,z in a]+[(x,face,z) for x,z in b];S.add(v,I.gridf(61,2),0);v=[(x,y,z) for y in(face,face+dep) for x,z in b];S.add(v,I.gridf(61,2),1);o=S.obj('coat',[M.conc('conc13',sc=7.),skinm or M.conc('conctop',sc=9.)]);r['coat']=o
    if back:M.treeline(24,70,-70,70,60,-16.,7,(2.0,3.0))
    return r
def s13(n):
    r=crownset(n,.62,w=6.2);X,Y=-.92,-.72;per=n+2;bk=M.basket();q=.86
    def bpos(i):k=S01((i-5)/14);return V((X+.22+.10*k,Y-.0+.34*0-.46,1.02+.10*k)),math.radians(8+78*k)
    P=[]
    def fa(p,i,L):
        c,t=bpos(i+1);lean(p,12,.03,.04);u=V((math.cos(t),0,-math.sin(t)))
        grip(p,'R',L(c+V((-.22*math.cos(t*.5),.05,.12+.05*math.sin(t)))),.5,(0,0,1),(.3,-1,0));grip(p,'L',L(c+V((.10,.05,.10-.16*math.sin(t)))),.5,(0,0,1),(-.3,-1,0));p.look(L((.2,-1.4,.9)),.7);p.face(0,0,-4,3,2)
    man('w3',X,Y+.0,zc(X),14,n,fa);xs_=X+.62
    for f in range(1,n+1):c,t=bpos(f);key(bk,f,loc=tuple(c+V((0,0,-.02))),rot=(0,t,0))
    M.falling(lambda f:(X+.62,Y-.44,1.02) if 9<f<n-4 else None,n,lambda x,y:zc(x)+.05+.22*max(0,1-math.hypot(x+.15,y+1.15)/.6),2.6,(.025,.06),spread=.05,v0=(.45,0,.1));h=M.heap(-.12,-1.16,.62,.34,M.conc('heapc',sc=15.),0,3);key(h,1,sc=(.7,.7,.45));key(h,n,sc=(1.05,1.05,1.15))
    X2,Y2=1.05,.95;z2=zc(X2)+.62;hit=13;S=Soup();S.box(0,0,0,.24,.17,.11,m=0);S.tube((0,0,.1),(0,0,1.25),.021,m=0,n=10);bt=S.obj('beater',M.wood())
    lift=lambda f:.30*(abs(math.sin(math.pi*((f%hit)/hit)))**.8 if f%hit else 0)
    for f in range(1,n+1):key(bt,f,loc=(X2-.16,Y2-.50,z2+lift(f)))
    M.H._show
    w=M.person('w2');w.root.location=(X2,Y2,z2);bpy.context.view_layer.update();Q.work(w,1,n,R=lambda f:(X2-.16,Y2-.50,z2+lift(f)+1.12),L=lambda f:(X2-.16,Y2-.50,z2+lift(f)+.80),look=(X2-.3,Y2-2.4,z2+.7))
    Q.dust((X2-.16,Y2-.5,z2+.05),1,n,12,.14,3,'#e6d3a6',.12,.5);[inst(bk,(x,y,zc(x)+.62),40*x,1.) for x,y in((-2.3,.9),(2.5,1.8))];H.crowd(4,['w0','w1','w4'],[[(-3.6,5+i*2,.45),(3.6,5.5+i*2,.45)] for i in range(4)],'carry',4,1,n);go(27,n,(0,(.30,-4.7,1.60),(.05,0,.86)),(1,(.05,-4.15,1.65),(.06,0,.90)))
def s14(n):
    crownset(n,1.42,w=6.0);X=-.60;f=at('s14',34.6);d=M.linem('meas14','#ffb21e',5.);o=I.sweep('ms',[(.62,-.18,z) for z in np.linspace(0,1.40,12)],[.028]*12,d,8);o.visible_shadow=False;keyval(d,'front',[(1,0),(f,0),(f+10,1.6),(n+1,1.6)])
    for z in(.0,1.40):t=box(.62,-.18,z,.44,.05,.045,M.linem('tk14','#ffb21e',5.) if 0 else M.glow('tk14','#ff9d0a',1.5));vis(t,[(0,False),(f if z<1 else f+9,True)])
    def fn(p,i,L):k=S01((i-3)/9);p.add('chest',Rz(16));palm(p,'L',V((.24,-.1,.9)).lerp(L((-.13,-.075,1.30)),k),(.5,.4,.7),False,.1);p.hang('R',9,4,18);p.look(V((.9,-1.2,1.35)).lerp(V((.1,-2,1.66)),S01((i-n*.5)/8)),.9);p.face(0,0,0,4*abs(math.sin(i*.4)),7)
    man('w4',X,-.34,zc(X),-8,n,fn);z=1.42
    for k,x,rz in(('w0',1.15,-10),):man(k,x,1.6,zc(x)+z,rz,n,anim='stand')
    M.brickpile(2.6,-1.0,zc(2.6),4,3,6,20);go(28,n,(0,(.9,-3.95,1.42),(.02,0,.92)),(1,(.35,-3.6,1.42),(.02,0,.95)))
AX,BX=A+TV*1.1,RISE+TV;RZ=-(ZS+BX)                       # the outer curve of the vault, crown at z=0
def zr(x):return BX*(math.sqrt(max(0,1-(x/AX)**2))-1)
def roofset(n,wet0,wet1):
    """the finished coat seen from outside, still on its mould, between the brick walls: crown at z=0, ground 17 m below"""
    r=dict(sun=M.day(n,42,236,4.6));sk=M.skin();y0=-3.2;o=M.ring(LEN,y0,[M.conc(sc=3.),M.under(),sk]);o.location.z=RZ;q=M.mouldfill(y0=y0+.12);q.location.z=RZ;m=M.lakh('lakhin',.36,.11);keyval(sk,'wet',[(1,wet0),(n+1,wet1)])
    for s in(-1,1):box(s*(A+1.5),y0+LEN/2,RZ,3.,LEN,ZS+.1,m);box(s*20.6,y0+LEN/2,RZ,3.,LEN,ZS-1.4,m);box(s*15,y0+LEN/2,RZ+ZS-2.2,10,LEN,.5,M.lime());J.scaffold(min(s*9.4,s*12.6),max(s*9.4,s*12.6),y0-1.9,y0-.4,RZ,RZ+ZS+2.4,1.6,3+s)
    M.lawn(RZ-.5);box(0,8,RZ-.5,90,96,.5,M.earthm());M.treeline(58,110,-110,110,60,RZ-.5,7,(2.2,3.4));M.treeline(-10,50,-90,-50,16,RZ-.5,8,(2.,3.));M.treeline(-10,50,50,90,16,RZ-.5,9,(2.,3.));return r
def s15(n):
    r=roofset(n,1.,.96)
    def fn(p,i,L):
        k=S01((i-n*.42)/12);kneel(p,26-16*k,.27);palm(p,'R',L((-.32,-1.02,zr(-.3)+.05)).lerp(L((-.22,-.55,.42)),k),(-.1,-1,-.12),False,.10);palm(p,'L',L((.24,-.55,.43)),(-.1,-1,-.2),False,.2);p.look(L((-.3,-1.3,.0)).lerp(L((.1,-4.,1.0)),k),.85);p.add('head',Rz(9*math.sin((i-n*.42)*.42)*k*(1-S01((i-n*.85)/8))));p.face(0,0,-10*(1-k),2+2*k,3*k)
    man('mas',.05,-.35,zr(0),6,n,fn);o=M.pot(.15,.30);o.location=(-.95,-.15,zr(-.95));bk=M.basket('#caa878');bk.location=(.98,.0,zr(1.));man('w1',1.25,1.7,zr(1.25),-24,n,anim='stand');go(28,n,(0,(-.35,-3.6,1.25),(.10,0,.62)),(1,(-.20,-3.2,1.25),(.10,0,.66)))
def s16(n):
    r=roofset(n,1.05,-.15);s=r['sun']
    for f in range(1,n+2):
        k=(f-1)/n;a=math.radians(262-104*k);e=math.radians(26+28*math.sin(math.pi*(.15+.72*k)));s.rotation_euler=V((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))).to_track_quat('Z','Y').to_euler();s.keyframe_insert('rotation_euler',frame=f)
    X=-.35
    def fn(p,i,L):
        p.loc=V((0,.16,.16));p.set('hips',Rx(-4));p.set('spine',Rx(10));p.set('chest',Rx(8+math.sin(i*.09)))
        for S_,x in H.SD:p.leg(S_,V((x*.16,-.34,p.J['footL'].z)),Rz(12*x),V((x*.35,-1,.8)));grip(p,S_,V((x*.10,-.40,.52)),.5,(0,-.2,1),(-x*.9,-.3,0))
        a=-1+2*i/n;p.look(V((1.3*a,-1.6,1.25+.3*math.cos(a*1.4))),.8);p.face(0,0,0,0,2)
    man('mas',X,-1.7,zr(X),8,n,fn);o=M.pot(.15,.30);o.location=(.45,-1.5,zr(.45));go(24,n,(0,(.35,-5.3,1.35),(-.05,2.5,.50)),(.30,(.6,-6.4,2.1),(-.05,2.5,.2)),(1,(4.4,-14.5,8.2),(.2,5.,-3.2)))
def s17(n):
    inside(n,painted=False,az=104,elev=30,up=3000,fill=.52);M.mouldgrow([(1,99.,10.5),(n+1,99.,26.)],slope=.35,rough=.5,L=LEN+14);rub=B.ground('rubb',('#6b4430','#94603f','#b98a60'),1.6,1.,.08,fine=8)
    for i,(x,y,R,h_) in enumerate(((-4.6,11,2.0,1.0),(4.8,12.5,2.2,1.2),(-3.0,16,2.4,1.3),(2.4,17.5,2.4,1.1))):M.heap(x,y,R,h_,rub,0,i)
    for i,(k,x,y) in enumerate((('w3',-1.35,8.6),('w0',.10,10.2),('w4',1.45,8.9))):P=M.person(k);v=n/24*1.05;H.carry(P,1,n,[(x,y+1.,0),(x*.85,y+1.-v,0)])
    for k,x,y,rz in(('w1',-2.7,11.6,150),('w2',3.0,12.4,205)):P=M.person(k);P.root.location=(x,y,0);P.root.rotation_euler.z=math.radians(rz);H.dig(P,1,n)
    crowd(6,rnd(6,-5,5,20,30,0,2),n,M.WK,('stand',)) if 0 else None;D.dust((0,13,.6),1,n,22,1.5,3,'#e0c094',.10);go(19,n,(0,(.2,3.4,1.5),(0,14,3.8)),(1,(0,2.9,1.6),(0,14,4.4)))
def s18(n):
    inside(n,painted=False,az=104,elev=30,up=3000,fill=.52);rub=B.ground('rubb',('#6b4430','#94603f','#b98a60'),1.6,1.,.08,fine=8);[M.heap(x,y,R,h_,rub,0,i) for i,(x,y,R,h_) in enumerate(((-5.6,12,1.6,.7),(5.8,15,1.6,.7),(-5.2,24,1.7,.6)))];f=at('s18',45.6)
    for k,x,y,rz,sh in(('w0',-1.15,7.5,22,0),('mas',.10,7.0,2,0),('w2',1.25,7.8,-22,1)):man(k,x,y,0,rz,n,anim='look_up',kw=dict(pitch=36,shade=bool(sh)))
    crowd(7,[(-3.4,13,0),(3.3,14,0),(-1.8,18,0),(2.0,21,0),(-3.9,27,0),(0,30,0),(4,32,0)],n,M.WK,('look_up',),2);D.dust((0,12,.5),1,int(n*.4),14,1.4,5,'#e0c094',.08);go(18,n,(0,(0,3.4,1.35),(0,12,2.9)),(f/n,(0,2.9,1.35),(0,12,5.6)),(1,(0,2.7,1.35),(0,12,6.0)))
# ================= the secret =================
def s19(n):
    o=front(n,dict(az=214,elev=42));x0,y0=.0,-58.;z0=G+.03;th=.80;t=M.ctable(1.9,.62,th);t.location=(x0,y0,z0);R0,tk=.36,.115;st=M.archstones(R0,tk,.22,11);zt=z0+th;top=zt+R0+tk
    for s in(-1,1):w=M.brick(2.1,'foot');w.location=(x0+s*(R0+tk+.21),y0,zt);w.rotation_euler.z=0;w.scale.z=2.2
    press=lambda i:S01((i-6)/7)*(.5-.5*math.cos(max(0,i-12)*.34)*.6)
    for q in st:
        for f in range(1,n+1,1):key(q,f,loc=(x0,y0,zt),sc=(1+.010*press(f),1,1-.020*press(f)))
    def fn(p,i,L):
        k=S01(i/8);z=top-.012*press(i+1)+.012+.10*(1-k);lean(p,20+5*press(i+1),.03,.05);palm(p,'R',L((x0-.045,y0+.03,z)),(.5,-.85,-.05),False,.10);palm(p,'L',L((x0+.055,y0+.02,z+.022)),(-.5,-.85,-.05),False,.10);p.look(L((x0,y0-1.5,z0+1.35)),.75);p.face(0,0,-4*(1-k),2,3)
    man('w2',x0,y0+.66,z0,0,n,fn);man('child',.80,y0+.62,z0,-34,n,lambda p,i,L:(p.look(L((x0,y0,top)),.9),p.hang('L',9,4,18),p.hang('R',9,4,18),p.face(0,0,0,4,8)));go(33,n,(0,(-.40,y0-2.9,z0+1.85),(.12,y0,z0+1.24)),(1,(-.15,y0-2.5,z0+1.80),(.12,y0,z0+1.26)))
def s20(n):
    section(n,passages=False,az=206);m=M.glow('load',M.LOAD,1.15);f=at('s20',49.8)
    for s in(-1,1):M.runarrows(M.loadpath(s),n,m,6,6.2,2.1,.23,3);w=M.glow('wallg','#ff7a2a',0.)
    g=at('s20',50.68)
    for s in(-1,1):
        v=M.ghostm('wallgh','#e04a00');o=B.mesh('wg',[(s*A,-.12,0),(s*X1,-.12,0),(s*X1,-.12,8.6),(s*A,-.12,8.6)],[(0,1,2,3)],v);o.visible_shadow=False
    keyval(v,'a',[(1,0),(g,0),(g+8,1.),(n+1,1.)]);man('vm',-.95,-20.2,0,196,n,anim='look_up',kw=dict(pitch=22,shade=False)) if 0 else None
    def fn(p,i,L):
        k=S01((i-g)/12);u=.5-.5*math.cos(i*.0);
        for S_,x in H.SD:palm(p,S_,V((x*.10,-.22,1.92)).lerp(V((x*.52,-.22,.98)),k),(x*.2,-.9,.2),False,.12)
        p.look(V((0,-2,1.7)),.9);p.face(0,0,0,5*abs(math.sin(i*.45)),6)
    man('vw2',0,-18.6,0,0,n,fn);go(22,n,(0,(0,-23.4,2.1),(0,0,5.9)),(1,(0,-22.6,2.2),(0,0,6.1)))
def s21(n):
    section(n,passages=False,az=206);m=M.glow('load',M.LOAD,1.15);h_=M.glow('hold','#008f86',1.0)
    for s in(-1,1):
        M.runarrows(M.loadpath(s),n,m,6,6.2,1.9,.21,1)
        for z in(2.6,5.0,7.6):M.runarrows([(s*21.6,-.5,z),(s*16.2,-.5,z),(s*11.6,-.5,z)],n,h_,3,4.4,1.7,.20,4)
        v=M.ghostm('vergh','#008f80');P=[(s*X1,0),(s*X1,ZT-.1),(s*X3,ZT-.1),(s*X3,0)];o=B.mesh('vg',[(x,-.10,z) for x,z in P],[(0,1,2,3)],v);o.visible_shadow=False
    keyval(v,'a',[(1,0.),(5,0.),(16,.42),(n+1,.42)])
    man('vm',-12.6,-13.5,0,8,n,anim='point',kw=dict(target=(-15.,0,8),hand='R'));man('vw',12.8,-13.6,0,-8,n,anim='point',kw=dict(target=(15,0,8),hand='L'));go(24,n,(0,(-11.4,-19.6,2.4),(-13.2,0,6.8)),(.30,(-11.0,-19.6,2.4),(-12.8,0,6.8)),(.75,(11.0,-19.6,2.4),(12.8,0,6.8)),(1,(11.4,-19.6,2.4),(13.2,0,6.8)))
def s22(n):
    front(n,dict(az=216,elev=42));y=-60.;z=G+.03;S=0;st=M.archstones(.50,.21,.42,13,rise=1.05);PH=1.02
    for q in st:q.location=(0,y,z+PH)
    for s in(-1,1):
        for j in range(6):b=box(s*.605,y,z+j*.17,.23+.02*(j%2),.44,.162,PL('wed%d'%(j%3),M.ROSE[j%3] if j%3 else '#94482f',.9,bump=.5,scale=40),'pier')
    for x in(-.46,.0,.46):pass
    w=[box(x,y,z+PH+.752+dz,.36,.40,.13,PL('wed%d'%i,'#a95540',.9),'ld') for i,(x,dz) in enumerate(((-.19,.0),(.19,.0),(0,.135)))]
    for s,k in((-1,'w3'),(1,'w2')):
        X=s*1.17
        def fn(p,i,L,s=s):
            b=.012*math.sin(i*.55);S1,S2=('L','R') if s<0 else ('R','L');lean(p,16+1.5*math.sin(i*.55),.12,.02);d=1 if s<0 else -1;a=p.J['footL'].z;p.leg('L',V((.13,-.20 if s<0 else .26,a)),Rz(8),V((.2,-1,0)));p.leg('R',V((-.13,.26 if s<0 else -.20,a)),Rz(-10),V((-.2,-1,0)))
            palm(p,S1,L((s*.735,y-.05,z+1.30)),(-s*.0,0,1),False,.08);palm(p,S2,L((s*.735,y-.16,z+.90)),(0,-.2,1),False,.08);p.look(L((s*.4,y-3.4,z+1.5)),.8);p.face(0,0,0,3+2*math.sin(i*.5),-2)
        man(k,X,y+.02,z,-s*-56 if s<0 else -56,n,fn)
    go(30,n,(0,(.25,y-5.1,z+1.55),(0,y,z+1.05)),(1,(.0,y-4.75,z+1.5),(0,y,z+1.08)))
# ================= why the maze =================
def side(n,**k):return section(n,az=204,trees=True,**k)
def s23(n):
    side(n,passages=False);f=at('s23',59.84);v=M.ghostm('fillgh','#d83200');X=[(8.6,ZT-.2),(X3-.1,ZT-.2),(X3-.1,8.7),(X1,8.7)]+[(x,z) for x,z in reversed(M.curve(A+TV*1.2,RISE+TV+.1,40)) if 8.7<x or (z<ZT-.2 and x>8.6)][:0];P=[(X3-.1,8.7),(X3-.1,ZT-.2),(5.2,ZT-.2),(7.6,14.1),(9.2,11.6),(9.9,8.7)]
    o=B.mesh('fg',[(x,-.12,z) for x,z in P],[tuple(range(len(P)))],v);o.visible_shadow=False;keyval(v,'a',[(1,0),(f,0),(f+8,.7),(n+1,.7)])
    def fn(p,i,L):k=S01((i-4)/10);p.add('chest',Rz(-14*k));palm(p,'R',V((-.26,-.18,.95)).lerp(V((-.34,-.40,1.18)),k),(-.4,-1,.2),True);p.hang('L',9,4,18);p.look(V((.6,-1.3,1.9)).lerp(V((0,-2,1.7)),S01((i-n*.25)/9)),.9);p.face(0,0,0,5*abs(math.sin(i*.45)),8)
    man('vm2',12.2,-14.9,0,-6,n,fn);go(20,n,(0,(13.0,-19.3,2.1),(13.2,0,6.6)),(1,(13.1,-19.2,2.2),(13.4,0,6.7)))
def s24(n):
    side(n,passages=True);PP=sorted(M.PASS,key=lambda q:(-q[1],q[0]));m=B._M['cutbrick'];f0,f1=3,int(n*.62)
    for i,(x,z) in enumerate(PP):
        S=Soup();M.panel(S,M.passhole(x,z,1.0,1.95),[],0,.5,lambda u,w,q:(u,w,q),(0,0,0));o=S.obj('plug',m);f=int(f0+(f1-f0)*i/len(PP));key(o,1,loc=(0,-.012,0));key(o,f,loc=(0,-.012,0));key(o,f+3,loc=(0,-.45,0));vis(o,[(0,True),(f+5,False)]);g=M.glow('pl%d'%i,'#ffb347',1.4);q=B.mesh('pg',[(x-.5,3.,z),(x+.5,3.,z),(x+.5,3.,z+1.93),(x-.5,3.,z+1.93)],[(0,1,2,3)],g);q.visible_shadow=False
    for i,(x,z) in enumerate(((12.0,9.7),(16.3,9.7),(10.7,12.4),(15.0,12.4),(17.15,12.4),(13.9,15.05),(18.2,15.05))):man(M.WK[i%6],x,.9,z,(-1)**i*20,n,anim=('stand','look_up')[i%2],**({} if not i%2 else dict()))
    go(27,n,(0,(14.0,-13.5,10.6),(14.4,0,12.0)),(1,(14.4,-11.6,11.6),(14.6,0,12.6)))
def s25(n):
    front(n,dict(az=214,elev=42));y0=-58.;z0=G+.03;t=M.ctable(1.7,.5,.40);t.location=(0,y0,z0);zt=z0+.40;root,b,pans=balance(1.30,1.05);root.location=(0,y0,zt)
    m=M.lakh('mini',.075,.024);hs=.20
    def cube(h_):
        S=Soup();P=[(-.15,0),(.15,0),(.15,.24),(-.15,.24)];ho=[M.shift(M.cusp(.052,.066,3,k=3),x,z) for x in(-.095,0,.095) for z in(.016,.092,.166)] if h_ else [];M.panel(S,P,ho,-.12,.12,lambda u,w,z:(u,w,z),(0,1,0));return S.obj('cube',[m,M.lime('mini2',('#5a3a26','#7a5236','#9a6c48'))])
    a,c=cube(False),cube(True);a.parent=pans[0];c.parent=pans[1]
    for q in(a,c):q.location=(0,0,-.545)
    f=at('s25',64.3)
    for g in range(1,n+1):k=S01((g-f)/16);w=k*(1+.18*math.exp(-max(0,g-f-14)/12)*math.sin((g-f-14)*.35)*(g>f+14));tilt(b,pans,-11*w,g)
    def fa(p,i,L):lean(p,6);palm(p,'R',V((-.25,-.2,.95)).lerp(V((-.34,-.36,1.13+.015*math.sin(i*.3))),S01((i-6)/9)),(-.35,-1,.15),True);p.hang('L',9,4,18);p.look(L((-.1,y0,zt+.5)).lerp(L((.2,y0-4,z0+1.6)),S01((i-n*.45)/9)),.85);p.add('head',Ry(9*S01((i-n*.45)/9)));p.face(0,0,-3,4*abs(math.sin(i*.4)),8)
    man('schol',-1.0,y0+.72,z0,8,n,fa);man('reader',1.0,y0+.75,z0,-14,n,lambda p,i,L:(grip(p,'R',V((-.05,-.165,1.36)),.4,(0,-.6,.8),(.5,-.2,.8)),grip(p,'L',V((.02,-.26,1.10)),.3,(0,0,1),(-1,-.2,0)),p.look(L((.2,y0,zt+.45)),.9),p.face(0,0,-6,0,3)));go(31,n,(0,(.4,y0-4.0,z0+1.55),(0,y0,z0+.92)),(1,(.12,y0-3.6,z0+1.5),(0,y0,z0+.95)))
def balance(W=1.15,H_=1.15):
    root=Q.empty('bal');w=M.wood();br=PL('brs','#c08a34',.3,.85);k=K();k.add(B.box(0,0,0,.52,.30,.06),w).add(B.tube((0,0,.05),(0,0,H_),.030,.022,14),w).add(B.ball(0,0,H_+.02,.036,n=14,m=9),br);k=k.build('balst');k.parent=root;b=K().add(B.box(0,-.045,-.02,W,.03,.04),w).add(B.tube((0,-.075,0),(0,.02,0),.028,n=16),br).build('beam');b.parent=root;b.location=(0,0,H_-.03);pans=[]
    for s in(-1,1):
        q=K().add(B.lathe(0,0,[(.02,-.56),(.21,-.555),(.235,-.525),(.225,-.525),(.20,-.543),(.01,-.547)],36),br)
        for a in(.5,2.6,4.7):q.add(B.tube((0,0,0),(math.cos(a)*.225,math.sin(a)*.225,-.525),.004,n=5),PL('chain','#8a6a34',.4,.7))
        q=q.build('pan',False);q.parent=root;q['s']=s;pans.append(q)
    b['W']=W;b['H']=H_-.03;return root,b,pans
def tilt(b,pans,deg,f):
    a=math.radians(deg);b.rotation_euler=(0,a,0);b.keyframe_insert('rotation_euler',frame=f)
    for q in pans:s=q['s'];q.location=(s*math.cos(a)*(b['W']/2-.03),-.045,b['H']-s*math.sin(a)*(b['W']/2-.03));q.keyframe_insert('location',frame=f)
# ================= the story and its trial =================
def dry(n,light={}):
    """fields without rain: cracked earth, dead stalks, bare trees"""
    r=dict(sun=M.day(n,**{**dict(az=236,elev=40,strength=4.6,fill=.55,col=(1,.78,.50),top='#4f8a94',mid='#b9b48c',low='#f0cf92',cloud=.9),**light}));M.AIR.update(D=420,col='#e0bd84');m=D.crackm('dryc',('#80593a','#ad8054','#cfa677'),1.5);M.fastmesh('dryl',np.array([(-900,-900,0),(900,-900,0),(900,900,0),(-900,900,0)]),np.array([(0,1,2,3)]),m,False)
    r_=random.Random(4);k=[]
    for j in range(3):
        S=Soup()
        for i in range(9):a=r_.uniform(0,TAU);q=r_.uniform(0,.14);h_=r_.uniform(.18,.55);x,y=math.cos(a)*q,math.sin(a)*q;S.tube((x,y,0),(x+r_.uniform(-.10,.10),y+r_.uniform(-.1,.1),h_),.006,.003,5)
        k.append(B._hide(S.obj('stalk%d'%j,PL('straw','#b98f50',.95))))
    B.scatter(k,[(x*.62+r_.uniform(-.1,.1),y*.9+r_.uniform(-.2,.2)+3.2,0) for x in range(-34,35) for y in range(0,34) if r_.random()<.62 and abs(x*.62)>.0],'stalks',.7,1.25,4)
    for x,y,s in((-9,26,1.),(12,34,1.2),(-20,48,1.3),(24,56,1.4)):baretree(x,y,s)
    return r
def baretree(x,y,s=1.,seed=3):
    r=random.Random(int(x*7+y));S=Soup()
    def br(p,d,L,w,k):
        q=p+d*L;S.tube(p,q,w,w*.68,7)
        if k:
            for _ in range(3 if k>2 else 2):e=(d+V((r.uniform(-.8,.8),r.uniform(-.8,.8),r.uniform(-.1,.5)))).normalized();br(q,e,L*r.uniform(.62,.82),w*.62,k-1)
    br(V((0,0,-.1)),V((.06,0,1)),1.9*s,.17*s,5);o=S.obj('bare',B.plain('bark','#5a4130',.95,bump=.6,scale=9));o.location=(x,y,0)
def s26(n):
    dry(n);y=.55;ps=[(-.50,-.20,.20,.40,0),(-.10,-.62,.15,.30,0),(.36,-.14,.22,.42,0),(-1.15,.1,.17,.34,1)]
    for i,(x,yy,R,h_,t) in enumerate(ps):
        o=M.pot(R,h_);o.location=(x,yy,0 if not t else R*.9)
        if t:o.rotation_euler=(math.radians(-82),0,.5)
    def fw(p,i,L):
        k=S01((i-n*.35)/12);kneel(p,14-6*k,.27);p.look(L((-.4,-.45,.35)).lerp(V((.4,-2.2,2.4)),k),.9)
        palm(p,'R',L((-.42,-.16,.42)),(-.2,-1,-.1),False,.25);palm(p,'L',L((.29,-.10,.44)),(.2,-1,-.1),False,.2);p.face(0,0,-8*(1-k)+6*k,0,6)
    man('f1',-.10,y-.28,0,4,n,fw);man('f2',.98,1.5,0,-16,n,anim='look_up',kw=dict(pitch=16));D.dust((-2,7,.4),1,n,16,1.8,3,'#e3c08a',.10,drift=(1.2,0),rise=.4);go(28,n,(0,(-.35,-3.8,1.25),(.16,0,.88)),(1,(-.1,-3.4,1.2),(.18,0,.90)))
def halfbuilt(n,light={}):
    r=site(n,light={**dict(az=226,elev=40,col=(1,.78,.50),top='#4f8a94',mid='#a9b494',low='#f0cf92'),**light},scaf=False,walls=False);M.AIR.update(D=700,col='#e6c48c');S=Soup();m=M.lakh('lakhin',.36,.11);hs=[7.6,9.4,8.2,10.6,9.0,7.2];b=6.6
    for i,h_ in enumerate(hs):c=(i-2.5)*b;M.panel(S,M.arcade(c-b/2,c+b/2,0,h_,[(c,4.2,5.9)]),[],0,2.2,M.MX(14.),(0,0,0))
    S.obj('hb',[m]);[J.scaffold(x-3,x+3,12.2,13.6,0,h_+.3,2.0,3+i) for i,(x,h_) in enumerate(((-9.9,9.4),(3.3,10.6),(16.5,8.)))];crowd(8,[(x,13,z) for x,z in((-11,9.5),(-8.6,9.5),(1.6,10.7),(4.4,10.7),(5.6,10.7),(15,8.2),(17.6,8.2),(-10,9.5))],n,M.WK,('stand','talk'),3);return r
def s27(n):
    halfbuilt(n);f=at('s27',71.6)
    P=man('noble',-.62,.7,0,168,n,anim='point',kw=dict(target=(2.6,14,6.),hand='R'));v=n/24*1.0
    for i,(k,x,y) in enumerate((('w0',.42,3.9),('w3',1.15,5.0),('w1',.62,6.6),('w4',1.75,6.4))):p=M.person(k);H.carry(p,1,n,[(x+.5,y,0),(x,y-v,0)])
    H.crowd(8,['w1','w2','w5'],[[(-14+i*3.,8+i%3,0),(12,9+i%3,0)] for i in range(8)],'carry',5,1,n);M.brickpile(-2.7,2.6,0,6,4,11,18);go(27,n,(0,(.35,-3.0,1.6),(.30,6,1.75)),(1,(.15,-2.7,1.6),(.40,6,1.80)))
def s28(n):
    dry(n);y=.62;R,h_=.19,.34;o=M.pot(R,h_);f=int(n*.18);c=V((-.02,-.16,.56))
    ps=[(-.72,-.20,.21,.40),(-.62,.62,.17,.32),(.72,-.05,.22,.42),(.98,.75,.19,.36),(-1.15,.5,.2,.38)]
    for x,yy,r_,q in ps:p=M.pot(r_,q);p.location=(x,yy,0)
    def tl(i):return math.radians(-8+128*S01((i-3)/(n*.45)))
    def pose(i):t=tl(i);return t
    for g in range(1,n+1):
        t=pose(g);u=V((0,-math.sin(t),math.cos(t)));key(o,g,loc=tuple(c-u*(h_*.45)),rot=(t,0,0))
    def fw(p,i,L):
        t=pose(i+1);kneel(p,12,.27);w=.0
        for S_,x in H.SD:grip(p,S_,L(c+V((x*(R+.012),.0,.0))),.35,(0,-math.sin(t)*.6,math.cos(t)*.6+.5),(-x*.3,-1,-.1))
        p.look(L(c+V((0,-.35,-.25))),.8);p.face(0,0,-6,0,4)
    man('f1',.0,y-.10,0,0,n,fw);go(33,n,(0,(.35,-2.9,1.45),(0,0,.66)),(1,(.22,-2.5,1.4),(0,0,.66)))
def s29(n):
    halfbuilt(n);z=.0;X=-.55;o=M.pot(.19,.32,D.terra('terrap','#a14e2e'));sack=PL('grainm','#e2ae4a',.8);c=V((.02,.02,.92));o.location=tuple(c-V((0,0,.16)));me=B.mesh('meas',*B.lathe(0,0,[(.01,0),(.085,.004),(.095,.13),(.088,.13),(.078,.012),(.01,.012)],24),PL('brassm','#c08a34',.35,.7),True)
    for g in range(1,n+1):
        t=S01((g-2)/8);key(me,g,loc=tuple(c+V((.20,.0,.33))),rot=(0,-math.radians(25+85*t),0))
    from imambara import falling
    q=random.Random(1);gr=[PL('grainm','#e2ae4a',.8)];falling(lambda f:(.05,.0,1.27),n,lambda x,y:c.z+.05,12.,(.011,.017),gr,7,n,.014,(-.10,0,-.2),3)
    def fa(p,i,L):
        for S_,x in H.SD:grip(p,S_,L(c+V((x*.19,.0,-.02))),.35)
        p.look(L(c+V((.1,-.2,.2))),.8);p.face(0,0,0,3,6)
    man('w5',-.30,.46,0,18,n,fa)
    def fb_(p,i,L):reach(p,'R',L(c+V((.26,.03,.37))),(-.2,-.3,.9),(-.8,-.4,.2),.7);p.hang('L',9,4,18);p.look(L(c+V((-.2,-.4,.2))),.8);p.face(0,0,0,2,3)
    man('clerk',.78,.42,0,-26,n,fb_);crowd(5,[(-1.5,2.4,0),(-.4,3.0,0),(.7,3.6,0),(1.8,3.2,0),(-2.4,4.4,0)],n,M.WK,('stand',),2,(0,0,1));go(33,n,(0,(.25,-3.0,1.50),(.12,.3,1.16)),(1,(.12,-2.6,1.45),(.10,.3,1.18)))
def study(n,light={}):
    """a writer's room with a cusped window to the garden"""
    r=dict(sun=M.day(n,**{**dict(az=118,elev=33,strength=6.,fill=.42),**light}));m=M.lime('room',('#4f8076','#6fa294','#95bda8'),dirt=.2);S=Soup();w=[M.shift(M.cusp(1.25,2.15,7),x,.62) for x in(-1.15,1.15)];M.panel(S,[(-7,0),(-7,4.2),(7,4.2),(7,0)],w,0,.5,M.MX(1.7),(0,1,0));f=lambda u,q,z:(u,1.7-q,z)
    for l,x in zip(w,(-1.15,1.15)):M.panel(S,[(x-.86,.40),(x-.86,3.0),(x+.86,3.0),(x+.86,.40)],[M.shift(M.cusp(1.32,2.2,7),x,.60)],0,.07,f,(1,1,1))
    S.box(-4.1,-1,0,.2,6,4.2,m=0);S.obj('room',[m,M.lime('limei',('#c8a566','#e3c78f','#f2dfb2'),dirt=.2)]);box(0,-1.2,-.2,14,6.4,.2,M.floorm());M.lawn(-1.2);M.grove([(-7,17),(3,20),(9,15),(-14,24),(15,25)],-1.2,3,(1.0,1.5));M.hedge(0,9,30,1.2,1.0,-1.2);M.carpet(3.0,2.4,0,-.1);area((-2.6,-3.2,2.9),(0,0,.6),(2,2),90,(1,.88,.70));return r
def s30(n):
    study(n);d=M.desk(.95,.56,.34);d.location=(0,-.30,.02);zt=.36;pg=M.page(.30,.42,11,0,.52,3);pg.location=(0,-.29,zt+.003);fr=M.framelines(.30,.42);fr.location=pg.location;pg.rotation_euler.z=fr.rotation_euler.z=math.pi;ik=M.inkpot();ik.location=(-.32,-.34,zt)
    rz=0;w=lambda i:V((.09-.0045*(i%34),-.285-.0,zt+.012+.004*abs(math.sin(i*.9))))
    def fn(p,i,L):
        kneel(p,20,.245,.16);t=w(i);q=p.handq('R',V((.28,.38,.85)),V((.25,-.75,-.55)));p.arm('R',p.gripwr('R',L(t+V((.035,.045,.10))),q),q,V((-.8,.5,-.4)));p.curl('R',.72,idx=.5,thumb=.6);palm(p,'L',L((.24,-.25,zt+.022)),(-.4,-1,-.05),False,.12);p.look(L((0,-.42,zt)),.95);p.face(0,0,-14,0,0)
    P=man('writer',0,.20,.02,0,n,fn);M.reedpen(P);bk=[M.oldbook(.2,.28,.05,c) for c in('#6a2418','#0f4a3a','#8a5a20')]
    for i,b in enumerate(bk):b.location=(.95,.15,.02+i*.052);b.rotation_euler.z=.3*i
    go(32,n,(0,(-1.85,-1.95,1.25),(.02,-.05,.62)),(1,(-1.45,-1.85,1.20),(.02,-.10,.62)))
def s31(n):
    study(n);d=M.desk(.95,.56,.34);d.location=(0,-.30,.02);zt=.36;pg=M.page(.34,.46,12,0,.40,3);pg.location=(0,-.29,zt+.003);fr=M.framelines(.34,.46);fr.location=pg.location;ik=M.inkpot();ik.location=(-.32,-.20,zt);pen=B.mesh('pen',*B.lathe(0,0,[(.001,0),(.0036,.022),(.004,.15),(.003,.16)],10),PL('reedp','#7a4a22',.6),True)
    for f,p,r in((1,(.10,-.36,zt+.07),1.1),(max(2,int(n*.45)),(.13,-.41,zt+.012),1.571),(n,(.13,-.41,zt+.012),1.571)):key(pen,f,loc=p,rot=(0,-r,.35))
    m=M.linem('emp','#ff4a00',3.);q=I.sweep('em',[(x,-.29+y,zt+.012) for x,y in((-.13,-.20),(-.13,.02),(.13,.02),(.13,-.20),(-.13,-.20))],[.0022]*5,m,6);q.visible_shadow=False;keyval(m,'front',[(1,0),(4,0),(int(n*.75),1.1),(n+1,1.1)]);go(50,n,(0,(0,-.95,zt+.82),(0,-.30,zt)),(1,(0,-.88,zt+.70),(0,-.315,zt)))
def lib_(n):
    """a long shelf in a reading room"""
    M.day(n,34,128,5.6,.42);box(0,2.2,-.5,30,6,.5,M.floorm());m=M.lime('room',('#4f8076','#6fa294','#95bda8'),dirt=.2);box(0,1.4,0,30,.3,4.5,m);area((0,-3.5,3.2),(0,0,1.),(6,2),260,(1,.88,.70))
def s32(n):
    """eighty years as a row of eight lamps, lit one by one on the way from the handwritten page to the printed books"""
    lib_(n);z=.86;t=M.ctable(6.4,.56,z);t.location=(0,-.55,0);dx=.37;x0=-1.12;Y=-.62
    for x in np.arange(-3.6,3.7,1.2):
        S=Soup();M.panel(S,[(x-.6,0),(x-.6,3.6),(x+.6,3.6),(x+.6,0)],[M.shift(M.cusp(.86,2.35,7),x,.55)],0,.12,lambda u,w,q:(u,1.25-w,q),(0,0,0));S.obj('nic',[M.lime('limei',('#c8a566','#e3c78f','#f2dfb2'),dirt=.2)])
    pg=M.page(.34,.46,11,0,.42,3);pg.location=(x0-.48,Y+.02,z+.20);pg.rotation_euler=(math.radians(66),0,0);fr=M.framelines(.34,.46);fr.location=pg.location;fr.rotation_euler=pg.rotation_euler;box(x0-.48,Y+.16,z,.38,.05,.34,M.wood());v=1.25;xs=lambda f:-1.35+v*(f-1)/24
    P=M.person('clerk');ps,ro,st=H._gait(P,1,n,[(-1.35,.02,0),(-1.35+v*n/24,.02,0)]);out=[]
    for p,k in ps:p.add('chest',Rz(-24));reach(p,'R',V((-.50,-.30,1.03)),(-.15,-.25,1),(-.75,-.6,0),.7,V((-.7,.5,-.5)));p.look(V((-.75,-.75,1.05)),.8);p.face(0,0,0,0,3);out.append(p)
    H._show(P,1,());H._apply(P,1,out);H._roots(P,1,ro);H._tool(P,'taper','handR',H._gripM(P,'R'),[H._lathe([(.006,-.10),(.006,.16)],10,H.WOOD,'#e8d6a6')])
    for i in range(8):
        o,f=M.diya();x=x0+i*dx;o.location=(x,Y,z);o.scale=(1.35,)*3;g=int(max(2,min(n-6,1+(x-.30+1.35)/v*24)));f.scale=(.001,)*3;f.keyframe_insert('scale',frame=max(1,g-1));f.scale=(1.2,1.2,1.35);f.keyframe_insert('scale',frame=g+2);f.scale=(1,1,1);f.keyframe_insert('scale',frame=g+6);l=Q.lamp((x,Y-.10,z+.2),0,(1,.6,.25),.03);l.data.keyframe_insert('energy',frame=max(1,g-1));l.data.energy=4.;l.data.keyframe_insert('energy',frame=g+4)
    r=random.Random(2);x=x0+7*dx+.24
    for i in range(9):
        t=r.uniform(.045,.07);h_=r.uniform(.26,.34);S=Soup();S.box(x+t/2,Y+.02,z,t,.22,h_,m=0);S.box(x+t/2,Y-.092,z+h_*.8,t*.9,.012,.012,m=1);S.box(x+t/2,Y-.092,z+h_*.12,t*.9,.012,.012,m=1);S.obj('pb',[PL('bc%d'%(i%4),('#6a2418','#0f4a3a','#8a5a20','#2b3f73')[i%4],.65),PL('gilt',M.GILT,.4,.35)]);x+=t+.004
    go(31,n,(0,(-1.12,-3.1,1.72),(-1.02,0,1.20)),(1,(.95,-3.1,1.72),(1.05,0,1.20)))
def bookpose(p,i,n,o=.45):
    lean(p,5)
    for S_,s in H.SD:reach(p,S_,(s*.235,-.40,1.17),(s*.2,-.55,.8),(-s*.95,-.15,.05),.30)
    k=S01((i-n*o)/10);p.look(V((0,-.62,1.18)).lerp(V((-.1,-2,1.62)),k),.9);p.face(0,0,-14*(1-k),4*abs(math.sin(i*.4)),5*k)
def openbook(P):b=J.book(P);b.parent=P.arm;b.location=(0,-.41,1.17);b.rotation_euler=(math.radians(38),0,0);return b
def shelves(x0,x1,y,z0=.0,rows=6,seed=2):
    r=random.Random(seed);S=Soup();S.box((x0+x1)/2,y+.16,z0,x1-x0+.1,.04,rows*.42+.1,m=0)
    for j in range(rows+1):S.box((x0+x1)/2,y,z0+j*.42,x1-x0+.1,.34,.035,m=0)
    for q in(x0,(x0+x1)/2,x1):S.box(q,y,z0,.05,.34,rows*.42,m=0)
    S.obj('case',M.wood());c=['#6a2418','#0f4a3a','#8a5a20','#2b3f73','#a8432f','#c9a45a'];S=Soup()
    for j in range(rows):
        x=x0+.05
        while x<x1-.08:
            t=r.uniform(.03,.065);h_=r.uniform(.25,.36)
            if r.random()<.94:S.box(x+t/2,y-.03+r.uniform(-.02,.01),z0+j*.42+.036,t*.95,.22,h_,m=r.randrange(6));S.box(x+t/2,y-.145,z0+j*.42+.036+h_*.78,t*.8,.012,.012,m=6)
            x+=t+.003
    S.obj('books',[PL('bc%d'%i,q,.65) for i,q in enumerate(c)]+[PL('gilt',M.GILT,.4,.35)])
def s33(n):
    lib_(n);shelves(-2.6,2.6,1.0,0,7);P=M.person('clerk');P.root.location=(-.10,.15,0);P.root.rotation_euler.z=math.radians(6);bpy.context.view_layer.update();act(P,1,n,lambda p,i,m,t:bookpose(p,i,m,.55));openbook(P);go(33,n,(0,(.45,-2.7,1.62),(-.08,.2,1.22)),(1,(.20,-2.3,1.60),(-.09,.1,1.24)))
def s34(n):
    lib_(n);shelves(-2.6,2.6,1.15,0,7,4);t=M.ctable(1.9,.85,.82);t.location=(0,-.45,0);z=.82;pg=M.page(.42,.58,11,0,.42,3);pg.location=(-.42,-.55,z+.004);fr=M.framelines(.42,.58);fr.location=pg.location;pg.rotation_euler.z=fr.rotation_euler.z=.10;bk=J.book(None);bk.location=(.44,-.55,z+.015);bk.scale=(1.25,)*3;f=at('s34',85.5)
    def fn(p,i,L):
        k=S01((i-f+4)/10);lean(p,17-9*k,.02,.03);palm(p,'L',L((.40,-.36,z+.07)),(.0,-1,-.15),False,.12);palm(p,'R',L((-.42,-.40,z+.03)).lerp(L((-.44,-.62,z+.03)),k),(.05,-1,-.1),False,.10);p.look(L((.4,-.6,z)).lerp(L((-.40,-.8,z+.05)),S01((i-n*.28)/8)).lerp(L((0,-3.4,1.5)),S01((i-f-6)/9)),.9);j=S01((i-f-8)/6);p.add('head',Rz(8*math.sin((i-f-8)*.42)*j));p.face(0,0,-12*(1-j),2*j,2*j)
    man('schol',0,.10,0,0,n,fn);go(31,n,(0,(.15,-2.55,2.25),(0,-.2,.98)),(1,(-.05,-2.35,2.15),(0,-.2,.98)))
# ================= guns under the roof =================
def guns(n,mv=True):
    r=inside(n,az=100,trim=True);g=B._hide(M.cannon());out=[]
    for i,(x,y) in enumerate(((-3.9,10.6),(3.9,12.8),(-3.9,17.6),(3.9,20),(-3.9,25),(3.9,27.5),(-3.9,33),(3.9,35))):out.append(inst(g,(x,y,0),0,1.12))
    S=Soup()
    for x in(-6.6,6.6):
        for y in(13,21,29):
            for k in range(4):
                for i in range(4-k):
                    for j in range(4-k):S.ball(x+(i-(3-k)/2)*.21,y+(j-(3-k)/2)*.21,.10+k*.155,.10,n=10,m=7)
    S.obj('shot',PL('iron2','#2c2a2a',.5,.6),True);return r,g
def s35(n):
    r,g=guns(n);o,wh=M.cannon(True);o.scale=(1.15,)*3;y0,y1=9.6,7.6
    for f in range(1,n+1):k=(f-1)/n;key(o,f,loc=(0,y0+(y1-y0)*S01(k*1.05),0),rot=(0,0,0));[key(w,f,rot=((y0+(y1-y0)*S01(k*1.05)-y0)/(.74*1.15),0,0)) for w in wh]
    # two men push at the wheels
    for s,k in((-1,'w1'),(1,'w3')):
        P=M.person(k);X=s*1.42;yy=lambda f:y0+(y1-y0)*S01((f-1)/n*1.05)
        ps=[(X,yy(f)+.80,0) for f in range(1,n+1)];P.root.rotation_euler=(0,0,math.radians(-s*10))
        for f in range(1,n+1):P.root.location=ps[f-1];P.root.keyframe_insert('location',frame=f)
        def fn(p,i,m,T_,s=s):
            a=p.J['footL'].z;lean(p,30,.12,.06);st=i*.30;u=math.sin(st);p.leg('L',V((.12,-.05-.26*u,a+.05*max(0,math.cos(st)))),Rz(5),V((.1,-1,0)));p.leg('R',V((-.12,-.05+.26*u,a+.05*max(0,-math.cos(st)))),Rz(-5),V((-.1,-1,0)))
            S1,S2=('R','L') if s>0 else ('L','R');x=-1 if S1=='R' else 1;palm(p,S1,V((x*.44,-.50,1.25)),(0,-1,.3),False,.25);palm(p,S2,V((-x*.12,-.46,1.02)),(x*.6,-1,.1),False,.25);p.look(V((x*.2,-2,1.35)),.8);p.face(0,0,0,4,-3)
        act(P,1,n,fn,.2)
    go(24,n,(0,(2.5,4.0,1.25),(-.2,9.2,1.75)),(1,(2.2,3.3,1.15),(-.2,8.4,1.55)))
def s36(n):
    guns(n);P=M.person('reader');P.root.location=(-.15,7.4,0);P.root.rotation_euler.z=math.radians(6);bpy.context.view_layer.update();act(P,1,n,lambda p,i,m,t:bookpose(p,i,m,.62));openbook(P);go(30,n,(0,(1.5,4.9,1.62),(-.40,8.4,1.22)),(1,(1.15,5.0,1.60),(-.36,8.4,1.24)))
def s37(n):
    guns(n);man('vm2',-.45,7.4,0,14,n,anim='point',kw=dict(target=(1.2,12,14.6),hand='L'));L=M.linem('l37','#ffb21e',4.);go(18,n,(0,(1.6,3.9,1.25),(-1.8,12,2.6)),(.35,(1.5,3.9,1.25),(-1.4,12,3.4)),(1,(.9,3.9,1.25),(.3,13,10.4)))
# ================= the answer =================
def s38(n):
    inside(n,az=101,elev=28);f=at('s38',96.24)
    def fn(p,i,L):k=S01((i-f+6)/12);question(p,i,f-4);p.look(V((0,-1.8,1.7)).lerp(V((.1,-1.0,3.2)),k*(1-S01((i-n*.80)/8))),.9);p.face(0,0,8*k,3,9)
    man('vw2',.35,6.3,0,-12,n,fn);crowd(6,[(-4.4,18,0),(3.6,17,0),(-2,26,0),(2.2,30,0),(5,24,0),(-5,33,0)],n,face=(0,0,18));go(21,n,(0,(-1.2,3.4,1.5),(.2,7,1.45)),(.35,(-1.2,3.35,1.5),(.2,7,1.55)),(1,(-1.4,2.9,1.45),(.35,9.5,4.4)))
def s39(n):
    front(n,dict(az=214,elev=42));x0,y0=0.,-58.;z0=G+.03;th=.80;t=M.ctable(1.9,.62,th);t.location=(x0,y0,z0);R0,tk=.36,.115;st=M.archstones(R0,tk,.22,11);zt=z0+th;top=zt+R0+tk
    for q in st:q.location=(x0,y0,zt)
    for s in(-1,1):w=M.brick(2.1,'foot');w.location=(x0+s*(R0+tk+.21),y0,zt);w.scale.z=2.2
    m=M.glow('load',M.LOAD,1.15)
    for s in(-1,1):p=[(x0+s*math.sin(a)*(R0+tk*.5),y0-.14,zt+math.cos(a)*(R0+tk*.5)) for a in np.linspace(.10,1.5,16)];M.runarrows(p,n,m,3,.62,.13,.014,1)
    def hands(b):
        def fn(p,i,L):lean(p,22,.04,.05);palm(p,'R',L((x0-.05,y0+.03,top+.012)),(.5,-.85,-.05),False,.10);palm(p,'L',L((x0+.05,y0+.02,top+.034)),(-.5,-.85,-.05),False,.10);p.look(L((x0,y0-3,z0+1.45)),.9);p.face(0,0,0,5,6)
        return fn
    man('child',x0+.02,y0+.50,z0+.42,0,n,hands(0));box(x0,y0+.62,z0,.9,.5,.42,M.wood());go(38,n,(0,(.12,y0-2.7,z0+1.55),(0,y0,z0+1.22)),(1,(.0,y0-2.4,z0+1.5),(0,y0,z0+1.22)))
def s40(n):
    inside(n,az=101,elev=28);L=M.linem('ray_l40','#ffb21e',5.);g=at('s40',99.7);f=at('s40',101.0)
    for i,y in enumerate((13.,20.,27.,34.,41.)):
        m=M.linem('ray_l40_%d'%i,'#ffb21e',5.) if i else L;o=M.curveline(y,m,.17);a=g+i*4;keyval(m,'front',[(1,-1),(a,-1),(a+int(1.15*24),o['len']+1),(n+1,o['len']+1)])
    man('vm',-1.10,7.2,0,24,n,anim='look_up',kw=dict(pitch=36,shade=False));man('child',-.05,6.7,0,4,n,anim='look_up',kw=dict(pitch=38,shade=False));man('vw',1.10,7.4,0,-22,n,anim='look_up',kw=dict(pitch=36));crowd(9,[(-4.6,17,0),(-3.4,19,0),(2.8,16,0),(4.4,21,0),(-1.6,26,0),(1.0,31,0),(5.0,33,0),(-5.0,35,0),(-.5,40,0)],n,face=(0,0,20));go(17,n,(0,(0,3.1,1.2),(0,14,6.4)),(1,(0,2.1,1.35),(0,14,5.8)))
if __name__=='__main__':
    a=B.args();mode=a[0]
    for s in a[1:]:
        t=time.time();B.reset(3);n=N(s)
        try:
            globals()[s](n);M.air();B.setup((6 if mode in('draft','mid') else 16) if mode!='film' else 12,blur=mode=='film')
            if mode!='film':
                if mode in('draft','mid'):bpy.context.scene.eevee.use_raytracing=False
                for i,k in enumerate((.12,.92) if mode!='mid' else (.36,.64)):t1=time.time();B.still(f'{dict(draft="bd",mid="bm").get(mode,"b")}-{s}-{i}',max(1,int(n*k)),25 if mode in('draft','mid') else 45);print('FRAME',s,round(time.time()-t1,1),'s',flush=True)
            else:B.film(DIR+'/'+s,1,n)
            print('SHOT',s,n,'frames',round(time.time()-t,1),'s',flush=True)
        except Exception as e:
            import traceback;traceback.print_exc();print('FAILED',s,e,flush=True)
