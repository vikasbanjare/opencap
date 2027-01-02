"""How Dholavira stored water. Blender -b --factory-startup -P dholavira_film.py -- still|film <shot> [<shot> ...]
Shot times are raw narration seconds; the film runs at TEMPO. +y is south (the high side), a camera looking to +y sees the city climb to the castle."""
import sys,os,math,random,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,dholavira as D
from lib import V
from dholavira import H,P3,h,rim,RES,folk,act,reach,lean,kneel,squat,both,hold,local,keyval,key,smooth,S01
TEMPO=1.13;FPS=24;DIR='kf-dholavira'
T=[('s01n',0),('s02',2.80),('s03',4.96),('s04',7.56),('s05',10.56),('s06',13.12),('s07',16.88),('s08',20.58),('s09',23.52),('s10',26.04),('s11n',29.36),('s12',31.84),('s13',33.44),('s14',35.12),('s15',38.24),('s16',40.72),('s17',44.40),('s18',48.16),('s19',51.08),('s20',54.72),('s21',57.52),('s22',60.64),('s23',63.12),('s24',66.20),('s25',68.72),('s26',72.52),('s27',74.60),('s28',77.52),('s29',79.92),('s30',81.80),('s31',85.36),('s32',88.20),('s33',89.64),('s34',92.28),('s35n',94.80),('s36',96.52),('s37',100.20),('s38n',101.72),('s39',105.48),('s40',108.44),('s41',111.04),('s42',112.88),('s43',114.68),('s44',117.92),('s45',120.72),('s46',121.60),('s47',122.64),('s48',123.56),('s49',124.44),('s50',127.56),('s51',129.56),('end',131.6)]
F={a:(round(t/TEMPO*FPS),round(T[i+1][1]/TEMPO*FPS)) for i,(a,t) in enumerate(T[:-1])}
N=lambda s:F[s][1]-F[s][0]
RAW=dict(T)
def at(s,raw):return max(1,min(N(s),int((raw-RAW[s])/TEMPO*FPS)+1))          # frame inside shot s of a raw narration time
def cam(lens,fstop=None):c=B.cam(lens,fstop);c.data.clip_end=26000;c.data.clip_start=.04;return c
def back(c,t,side=38):
    """compass angle of a sun that stands behind the camera, `side` degrees to its left (+) or right (-)"""
    return (math.degrees(math.atan2(c[0]-t[0],c[1]-t[1]))+side)%360
def world(n,cx,cy,near=16,fine=.2,sky='day',light={},city=True,water=True,lv=None,names=D.ORDER,detail=(),rain=0.,links=(),land={},walls=True,live=True,wet=0.,**k):
    D.bronze();r={'sun':(D.day if sky=='day' else D.storm)(**({} if sky=='day' else dict(n=n)),**light)};r['land']=D.land(cx,cy,near,fine,**land)
    if city:r['city']=D.city(live,walls,**k)
    if water:
        r['w']=D.waters(n,lv,rain,names,detail)
        for a,b in links:D.spill(a,b,n)
    if wet:D.keyval(B._M['land'],'wet',[(1,wet),(n+1,wet)])
    return r
def mark():return set(bpy.data.objects)
def since(m):return [o for o in bpy.data.objects if o not in m]
def show(obs,ks):
    for o in obs:
        for f,v in ks:o.hide_render=not v;o.keyframe_insert('hide_render',frame=int(f))
def inst(o,loc,rz=0,s=1.,name='i'):
    q=B.link(bpy.data.objects.new(name,o.data));q.location=loc;q.rotation_euler=(0,0,math.radians(rz));q.scale=(s,)*3;return q
def clearnear(*pts,r=1.6):
    """no tufts or stones right in front of the lens"""
    for o in bpy.data.objects:
        if o.name.startswith(('grass','pebbles')) and any(math.hypot(o.location.x-x,o.location.y-y)<r for x,y in pts):o.hide_render=True
def jars(pts,seed=1,s=(.8,1.3)):
    r=random.Random(seed);k=[D.K().add(D.jar(a,b,n=22),D.terra(*c)).build('jr%d'%i,True) for i,(a,b,c) in enumerate(((.60,.22,('terra',)),(.42,.20,('terra2','#8f4527')),(.74,.20,('terra',))))]
    for o in k:B._hide(o)
    for x,y,z in pts:inst(k[r.randrange(3)],(x,y,z),r.uniform(0,360),r.uniform(*s),'jar')
def carrier(kind,path,n,seed=None,**k):
    """a person walking with a water pot on the head"""
    return folk(kind,path[0],0,seed,'carry',(1,n),kw=dict(path=path),**k)
def follow(o,fn,n):
    """fn(frame)->(loc, rot euler)"""
    for f in range(1,n+1):
        l,r=fn(f);o.location=l;o.rotation_euler=r;o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
def bounce(az,e=1.4,elev=28,col=(1,.93,.82)):
    """sunlight thrown back by pale stone: lifts deep shade, casts no shadow"""
    o=D.sun(elev,az,e,col,'bounce');o.data.use_shadow=False;return o
# ================= shots: each builds its scene, keys 1..n and returns nothing =================
def s01(n):
    world(n,255,-490,22,.35,light=dict(az=205,elev=46),links=D.LINKS);H.crowd(9,D.FOLK,[[P3(236+i*2.2,-492-i*3.),P3(214+i*2.2,-456-i*3.)] for i in range(9)],['carry','walk'],4,1,n);D.oxcart([(229,-512),(207,-480)],n,1.1,'pots');folk('boy',P3(264,-498),0,anim='walk',f=(1,n),kw=dict(path=[P3(231.5,-510),P3(230,-507)]))
    c=cam(33);B.move(c,[(0,(258,-612,60),(128,-150,-28)),(1,(196,-440,52),(84,-60,-12))],1,n)
def dip(n,k,x,lvl,i0,kind,cy,rz=0,up=.62,f0=0,seed=1,look2=(.1,-2.,1.0)):
    """someone squats on the water stair, sinks a pot, lifts it full; water runs off it"""
    st=D.ghat(k,x);R=rim(k);zw=R-lvl;y,z=st[i0];return (st,)+dipat(n,x,y,z,zw,kind,rz,up,f0,look2)
def dipat(n,x,y,z,zw,kind,rz=0,up=.62,f0=0,look2=(.1,-2.,1.0)):
    P,w=D.potobj(.40,.17);hh=D.LOOKS[kind][1].get('height',1.);L=local(x,y+.06,z,rz,hh);a,b=int(n*f0)+3,int(n*up)
    yd=.37 if hh<.85 else .46
    def pos(f):
        u=S01((f-a)/7);v=S01((f-a-10)/(b-a-10));q=V((x-.02,y-yd,zw-.16-.05*u));e=V((x-.02,y-.50,z+(.34 if hh>.85 else .05)));l=q.lerp(e,v);l.z+=.02*math.sin(f*.5)*(1-v)*(1-u);t=.75*u*(1-S01((f-a-7)/7));return l,(t,.05*math.sin(f*.21),0)
    follow(P,pos,n)
    def fn(p,i,m,T_):
        l,t=pos(i+1);v=S01((i+1-a-10)/(b-a-10));kneel(p,74-54*v,.27,.10);c=L(l+V((0,-.10*math.sin(t[0]),.31-.11*v)));hold(p,c,(.125+.04*v)/hh,.0,.30);er=max((p.g('hand'+S_)[1]-p.gripwr(S_,V((c.x+x_*(.125+.04*v)/hh,c.y+.02,c.z)),p.handq(S_,V((-x_*.25,-.25,1)),V((-x_*.55,-1.,.0))))).length for S_,x_ in H.SD);(i%6==0 and i<m*.7) and print('STEP reach miss',i,round(er*hh,3));p.look(V((c.x,c.y-.2,c.z+.05)).lerp(V(look2),S01((i-b+4)/10)),.8);p.face(0,0,-6*(1-v),3*v,5*v)
    folk(kind,(x,y+.06,z),rz,fn=fn,f=(1,n));return zw,pos,a,b
def s01n(n):
    """the hook: over the white salt, down to the town and its full blue tanks; replaces s01, where the town was a flat brown line"""
    world(n,40,-420,22,.35,light=dict(az=214,elev=44),links=D.LINKS);c=cam(27);B.move(c,[(0,(170,-690,150),(20,-150,-20)),(1,(84,-560,176),(14,-90,-20))],1,n)
def s02(n):
    world(n,0,-232,14,.18,light=dict(az=208,elev=50),lv=dict(N3=.80),detail=(),land=dict(deco=.6));R=rim('N3');lvl=.40+.2*4.1;st,zw,pos,a,b=dip(n,'N3',0,lvl,4,'wom1',-240,0,.70)
    l=pos(b)[0];D.spray((l.x,l.y-.1,zw+.02),n,.007,26,(0,-.2,.9),.6,a+16,3,life=9,every=6)
    folk('girl',(.86,st[2][0],st[2][1]),-24,anim='stand',f=(1,n));jars([(-1.4,st[1][0],st[1][1]),(-1.75,st[0][0],st[0][1]),(1.9,st[0][0],st[0][1])]);D.wetline(zw+.12);c=cam(44,4.);B.move(c,[(0,(-1.15,-245.1,zw+1.15),(.0,-242.1,zw+.42)),(1,(-.75,-244.8,zw+1.2),(.05,-241.9,zw+.66))],1,n)
def plan(n,**k):
    r=world(n,0,0,12,.6,land=dict(mid=False,deco=0),links=D.LINKS,**k);return r
def s03(n):
    plan(n,light=dict(az=300,elev=50));f=at('s03',5.6);D.flood('N',n,13,40,-900,620,[(1,-880),(f,-560),(n,600)],'fN',scale=.10,foam=.6);D.flood('S',n,13,40,-900,640,[(1,-880),(f+6,-640),(n,560)],'fS',scale=.10,foam=.6)
    c=cam(22);B.move(c,[(0,(-800,0,800),(-10,0,0)),(1,(-785,0,790),(0,0,0))],1,n)
def s04(n):
    x0=-262;p=D.stream('N');yb=float(np.interp(x0,p[:,0],p[:,1]));r=world(n,x0+4,yb,18,.2,'storm',light=dict(az=128,elev=48,strength=3.2,gap=.95,fill=.85,speed=.05),lv=.35,wet=0.);a=int(n*.10);D.skykey('gap',[(1,.95),(a,.9),(int(n*.55),.10),(n,.05)]);s=r['sun'].data
    for f,e in((1,4.6),(a,4.4),(int(n*.5),2.2),(n,2.0)):s.energy=e;s.keyframe_insert('energy',frame=f)
    D.keyval(B._M['land'],'wet',[(1,0),(a,0),(int(n*.6),1),(n+1,1)]);D.flood('N',n,9.,7.,-420,-150,[(1,-420),(int(n*.22),-300),(n,-225)],'fN',lift=.85,scale=.55,foam=1.25);z=h(x0,yb)
    m=D.crackm();g=np.linspace(-1,1,140);X,Y=np.meshgrid(x0+14+g*26,yb+g*4.4);d=D.sdist(X,Y,'N');D.fastmesh('bedm',np.stack([X,Y,D.hz(X,Y)+.05-.25*D.S(d,2.4,4.2)],-1).reshape(-1,3),D.gridf(140,140),m)
    for k,x,y,rz in(('boy',x0+4.6,yb+7.4,58),('wom2',x0+3.2,yb+8.4,62),('girl',x0+2.2,yb+7.3,66)):folk(k,P3(x,y),rz,fn=cheer(int(n*.42)+int(x)%5),f=(1,n))
    cx=x0+15.5;D.rain(cx-5,yb+3,z-1,9,([(cx,yb-1.2),(cx+.6,yb-1.4)],2.0),n,5200,12,ks=[(1,.001),(a,.001),(a+2,1),(n,1)]);c=cam(25);B.move(c,[(0,(cx,yb-1.2,z+2.0),(x0,yb+4.6,z+1.7)),(1,(cx+.6,yb-1.4,z+2.5),(x0,yb+4.4,z+1.9))],1,n)
def cheer(f0,amp=1.):
    def fn(p,i,n,T_):
        k=S01((i-f0)/9);b=.05*math.sin((i-f0)*.55);p.look(V((-.4,-2,1.7+.5*k)),.6)
        if k>0:
            q=H.Pose(p.P);q.loc=p.loc+V((0,0,max(0,.05*math.sin((i-f0)*.55))*k));q.q=dict(p.q)
            for S_,x in H.SD:Q=q.handq(S_,V((-x*.2,-.4,.9)),V((x*.35,-.15,1)));q.arm(S_,V((x*(.40+b*.3),-.16,1.78+b)),Q,V((x*1.,.2,-.4)));q.curl(S_,.12,thumb=.05,spread=4)
            r=H.mixp(p,q,k*amp);p.q=r.q;p.loc=r.loc
        p.face(0,0,0,3+7*k,6*k)
    return fn
SX=D.STREET
def streetset(n,pots=True):
    """the main street with its life; returns everything that is alive"""
    m=mark();r=random.Random(4);y0=-184
    D.oxcart([(SX+1.7,y0+22),(SX+1.5,y0-6)],n,1.15,'goods',2,'man4',('#e9dcc8','#8f5230'));z=lambda x,y:h(x,y)
    carrier('wom1',[P3(SX-1.5,y0+7.5),P3(SX-1.9,y0+7.5-n/24*1.0)],n);carrier('wom4',[P3(SX-2.4,y0+10),P3(SX-2.6,y0+10-n/24*.95)],n,lod=1)
    folk('boy',P3(SX-.3,y0+8),0,anim='walk',f=(1,n),lod=1,kw=dict(path=[P3(SX-.3,y0+8.6),P3(SX-.5,y0+8.6-n/24*1.5)]));folk('girl',P3(SX+.4,y0+9),0,anim='walk',f=(1,n),lod=1,kw=dict(path=[P3(SX+.2,y0+9.8),P3(SX+.1,y0+9.8-n/24*1.45)]))
    potter(n,SX-2.9,y0+3.4,46,'old');jars([(SX-3.0+.35*(i%3),y0+4.6+.33*(i//3),h(SX-3,y0+4.6)) for i in range(9)],3);folk('man5',P3(SX+2.9,y0+5.2),-50,anim='talk',f=(1,n),lod=1);folk('wom3',P3(SX+2.6,y0+6.4),-60,anim='talk',f=(1,n),lod=1);folk('man3',P3(SX-2.2,y0+14),20,anim='walk',f=(1,n),lod=1,kw=dict(path=[P3(SX-.8,y0+15),P3(SX-.9,y0+12)]))
    H.crowd(14,D.FOLK,[[(SX+a,y0+b,h(SX,y0+b)+.02),(SX+a*.8,y0+b-22,h(SX,y0+b-22)+.02)] for a,b in((r.uniform(-2.6,2.6),r.uniform(28,60)) for _ in range(14))],['walk','carry'],3,1,n);
    for i,(x,y,cl) in enumerate(((SX-3.2,y0+8.5,1),(SX+3.3,y0+13,0),(SX-3.2,y0+19,3))):awning(x,y,cl,1 if x<SX else -1)
    return since(m)
def awning(x,y,cl,s):
    k=D.K();w=D.wood();z=h(x,y)
    for j in(-1.3,1.3):k.add(B.tube((x+s*.7,y+j,z),(x+s*.7,y+j,z+2.3),.045,n=7),w)
    v=[(x-s*.8+s*1.65*i/6,y-1.45+2.9*j/8,z+2.85-.55*i/6-.10*math.sin(i/6*math.pi)-.04*math.sin(j*1.7)) for i in range(7) for j in range(9)];k.add((v,[(i*9+j,i*9+j+1,(i+1)*9+j+1,(i+1)*9+j) for i in range(6) for j in range(8)]),B.plain('aw%d'%cl,D.CLOTHC[cl],.9));k.build('awning',True)
def potter(n,x,y,rz,kind='old',grow_=(.55,1.),speed=.9):
    """a potter turns a jar: both hands on the wet clay"""
    z=h(x,y);a=math.radians(rz);fw=V((math.sin(a),-math.cos(a),0));c=V((x,y,z))+fw*.50;w=D.potwheel();w.location=c+V((0,0,.12));bs=B.mesh('whb',*B.lathe(c.x,c.y,[(.10,z-.05),(.10,z+.13)],18),D.wood());v,f=B.lathe(0,0,[(.075,0),(.115,.05),(.145,.13),(.140,.21),(.095,.28),(.085,.31),(.105,.345),(.09,.345),(.07,.30)],40);j=B.mesh('clay',v,f[:-1],B.plain('clayw','#8a4a2c',.22,bump=.12,scale=30),True);j.location=c+V((0,0,.19));hh=D.LOOKS[kind][1].get('height',1.);L=local(x,y,z,rz,hh)
    for i in range(1,n+1):
        w.rotation_euler.z=j.rotation_euler.z=-i*speed;w.keyframe_insert('rotation_euler',frame=i);j.keyframe_insert('rotation_euler',frame=i);u=S01(i/n);k=grow_[0]+(grow_[1]-grow_[0])*u;j.scale=(1.25-.25*k,1.25-.25*k,k);j.keyframe_insert('scale',frame=i)
    def fn(p,i,m,T_):
        kneel(p,24+2*math.sin(i*.12),.27,.15);u=S01((i+1)/n);k=grow_[0]+(grow_[1]-grow_[0])*u;s=.5+.5*math.sin(i*.16);zz=.19+(.09+.17*s)*k;t=L(c);hold(p,(t.x,t.y,zz/hh),(.150-.030*s)*(1.25-.25*k)/hh,0,.22);p.look(V((t.x,t.y,.34)),.7);p.face(0,0,-10,0,3)
    return folk(kind,(x,y,z),rz,fn=fn,f=(1,n))
def s05(n):
    world(n,SX,-182,15,.15,light=dict(az=222,elev=50),names=(),water=False);streetset(n);z=h(SX,-190);c=cam(42);B.move(c,[(0,(SX-.5,-189.6,z+2.1),(SX-.2,-170,z+1.0)),(1,(SX-.3,-187.0,z+1.95),(SX-.2,-167,z+1.1))],1,n,lambda k:k)
def s06(n):
    m0=mark();D.bronze();D.day(az=222,elev=50);D.land(SX,-178,15,.15);m=mark();D.city(True);streetset(n);A=since(m);m=mark();D.city(False,sfx='r');Bb=since(m);f=at('s06',15.24);show([o for o in A if not o.hide_render],[(1,True),(f,False)]);show([o for o in Bb if not o.hide_render],[(1,False),(f,True)])
    z=h(SX,-184);D.dust((SX,-179.5,z+.6),f-16,f-2,44,1.5,5,a=.26,drift=(1.4,.2),life=(13,20));D.dust((SX,-168,z+.6),f-12,f+6,22,2.4,6,a=.14,drift=(2.,.3),life=(14,24));D.dust((SX-1,-181,z+.1),f+12,n+20,14,.5,7,a=.10,drift=(1.5,0))
    pt=[(SX-1.1,-181.4),(SX+1.5,-180.2),(SX-1.9,-178.5),(SX+.7,-177.0)];q=mark();[inst(D.potobj(.42,.17,False)[0],(x,y,h(x,y)+.08),i*70) for i,(x,y) in enumerate(pt[:2])]
    for o in since(q):o.rotation_euler=(1.4,.2,o.rotation_euler.z)
    show(since(q),[(1,False),(f,True)]);c=cam(42);B.move(c,[(0,(SX-.3,-187.0,z+1.95),(SX-.2,-167,z+1.1)),(1,(SX-.1,-184.2,z+1.8),(SX-.2,-164,z+.9))],1,n,lambda k:k)
def s07(n):
    r=world(n,0,-330,20,.8,light=dict(az=212,elev=46),land=dict(deco=0),lv={k:[(1,.0),(at('s07',18.64)+i,.0),(min(n,at('s07',18.64)+i+16),1.),(n+1,1.)] for i,k in enumerate(D.ORDER)});g=r['city']
    for k,a,dz in(('outer',2,-14),('castle',at('s07',17.12),-34),('middle',at('s07',17.7),-15),('lower',at('s07',18.3),-15)):
        for f,z in((1,dz),(a,dz),(a+11,1.0),(a+16,0)):g[k].location.z=z;g[k].keyframe_insert('location',frame=f)
        D.dust((20 if k!='lower' else -220,-215 if k=='middle' else 80 if k=='castle' else -215,6),a,a+18,16,26,abs(hash(k))%90+3,a=.12,rise=.4)
    c=cam(31);B.move(c,[(0,(190,-450,96),(70,-40,-26)),(1,(70,-520,250),(30,-10,-40))],1,n)
def s08(n):
    x,y=SX-1.0,-150;world(n,x,y,11,.12,light=dict(az=218,elev=52),water=False);potter(n,x,y,8,'old',(.35,1.));z=h(x,y);jars([(x-1.05+.36*i,y+.95+.1*(i%2),z) for i in range(3)]+[(x-1.0,y+.2,z),(x-1.2,y-.25,z)],5);folk('girl',P3(x+.95,y+.55),-34,fn=lambda p,i,m,T_:(kneel(p,16,.25,.14),both(p,(.10,-.30,.34),(-.10,-.30,.34),.4),p.look(V((-.8,-.75,.35)),.75),p.face(0,0,0,3,5)),f=(1,n));folk('man3',P3(x+2.0,y+3.4),0,anim='walk',f=(1,n),kw=dict(path=[P3(x+2.6,y+5.4),P3(x+2.2,y+5.4-n/24*1.0)]))
    D.oxcart([(x+1.4,y+22),(x+1.6,y+8)],n,1.1,'pots');clearnear((x-.3,y-1.6),(x-.1,y-2.6),(x,y-.9),r=1.2);c=cam(38,3.6);B.move(c,[(0,(x-.55,y-3.6,z+1.05),(x+.22,y,z+.62)),(1,(x-.15,y-3.0,z+.95),(x+.20,y,z+.60))],1,n)
def orbit(n):c=cam(26);B.move(c,[(0,(432,-500,22),(215,-190,-34)),(1,(408,-516,25),(205,-180,-32))],1,n,lambda k:k);return c
def s09(n):
    world(n,418,-480,20,.3,light=dict(az=200,elev=48),live=False,lv=0.,water=True);pass
    for i,(k,x,y) in enumerate((('visitor_man',417.5,-478),('visitor_woman',419.2,-476.4))):folk(k,P3(x,y,.03),0,3+i,'walk',(1,n),kw=dict(path=[P3(x,y,.03),P3(x-1.7*n/53,y+2.2*n/53,.03)]))
    orbit(n)
def s10(n):
    world(n,418,-480,20,.3,light=dict(az=200,elev=48),links=D.LINKS);D.keyval(B._M['land'],'sea',[(1,0),(4,.05),(int(n*.62),1.),(n+1,1.02)]);D.run(B._M['land'],n,1.4);f=at('s10',26.96)
    for i,(x,y,vx,vy) in enumerate(((402,-462,-1.5,.35),(372,-470,1.3,.30),(420,-430,-1.2,.3),(330,-470,1.2,0))):
        b=D.boat(i);b.rotation_euler.z=math.atan2(vx,-vy);b.scale=(1.15,)*3
        for g in range(1,n+1,2):t=g/24;b.location=(x+vx*t*1.4,y+vy*t*1.4,D.SALT-.12+.05*math.sin(t*2.4+i));b.rotation_euler=(.03*math.sin(t*1.9+i),.05*math.sin(t*1.5+i*2),math.atan2(vx,-vy));b.keyframe_insert('location',frame=g);b.keyframe_insert('rotation_euler',frame=g)
        for g,s in((1,.001),(f+i*3,.001),(f+i*3+14,1.15)):b.scale=(s,)*3;b.keyframe_insert('scale',frame=g)
    D.dust((400,-470,-4),1,n,24,16,8,'#f2ecf0',.10,(6,1),.5);orbit(n)
def heave(P,n,X,Y,Z,rz,hh,f1,to,seed=1,s=.40):
    """a stone lifted from the chest over the head and thrown; returns (pose function, stone, frame it lands)"""
    st=B.stones(3,seed+3,D.ston(),.5);o=B.link(bpy.data.objects.new('boulder',st[seed%3].data));o.scale=(s*1.25,s,s*.95);a=math.radians(rz);W=lambda q:V((X+(q[0]*math.cos(a)-q[1]*math.sin(a))*hh,Y+(q[0]*math.sin(a)+q[1]*math.cos(a))*hh,Z+q[2]*hh))
    def c(f):
        u=S01((f-(f1-15))/11);v=S01((f-(f1-4))/4);return V((0,-.36,1.02)).lerp(V((0,-.02,1.92)),u).lerp(V((0,-.46,1.72)),v)
    T_=.62;fl=f1+int(T_*24);g=9.81;p0=W(c(f1));tt=V(to);v0=(tt-p0)/T_+V((0,0,.5*g*T_))
    for f in range(1,n+1):
        if f<=f1:o.location=W(c(f));o.rotation_euler=(.2,.1,rz*.02)
        else:t=min((f-f1)/24,T_+.12);o.location=p0+v0*t+V((0,0,-.5*g*t*t));o.rotation_euler=(.2+t*5,.1,0)
        o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
    r=s*.30/hh
    def fn(p,i,m,T__):
        f=i+1;k=c(min(f,f1));u=S01((f-(f1-15))/11);e=S01((f-f1)/8);lean(p,6-16*u*(1-e)+26*e,.05+.05*u,.02)
        for S_,x in H.SD:
            t=k.lerp(V((0,-.42,1.05)),e);Q=p.handq(S_,V((-x*.2,-.5,.7)) if u<.5 else V((-x*.4,.6,.5)),V((-x*.35,-.7,.45)) if u<.5 else V((-x*.2,-.2,1)));p.arm(S_,p.gripwr(S_,V((x*(r+.02+.10*e),t.y+.0,t.z-.06)),Q),Q,V((x*.9,.3,-.5)));p.curl(S_,.32,thumb=.1)
        p.look(V((0,-2.4,1.5)).lerp(V((0,-2.4,.0)),e),.8);p.face(0,0,0,6*u*(1-e),-3)
    return fn,o,fl
def splash(p,n,f,s=1.,seed=1):
    D.spray(p,n,.045*s,70,(0,0,3.6*s),1.3*s,f,seed,life=17);w=B.plain('foamr','#9cc9c2',.25)
    for j in range(3):
        o=B.mesh('ring',*D.torus(1.,.012),w,True);o.visible_shadow=False;o.location=V(p)+V((0,0,.005))
        for g,k,z in((0,.001,1),(f+j*4,.001,1),(f+j*4+1,.15*s,1.),(f+j*4+16,(1.5-.2*j)*s,.5),(f+j*4+26,(2.2-.3*j)*s,.001)):o.scale=(k,k,z);o.keyframe_insert('scale',frame=g)
def site(k,x):
    p=D.stream(k);i=int(np.argmin(abs(p[:,0]-x)));t=p[i+2]-p[i-2];t/=np.linalg.norm(t);return V((*p[i],0)),V((*t,0)),V((-t[1],t[0],0))
def s11n(n):
    c0,t,nr=site('N',-470);cx,cy=c0.x,c0.y;az=back((0,0),tuple(nr[:2]),-42);world(n,cx+nr.x*6,cy+nr.y*6,18,.18,light=dict(az=az,elev=48),names=('N1','N2'));D.flood('N',n,10.5,2.4,-640,-250,None,'fN',lift=1.15,scale=.75,foam=.3);zb=h(cx,cy);zw=zb+1.05
    for i,(k,u,d,f1,s) in enumerate((('man1',-1.0,7.8,at('s11n',30.0),.50),('man3',1.05,7.9,at('s11n',30.95),.56))):
        q=c0+nr*d+t*(-u);z=h(q.x,q.y);rz=math.degrees(math.atan2(-nr.x,nr.y))+(9 if u<0 else -9);hh=1.;to=c0+nr*(3.9)+t*(-u*.75);fn,o,fl=heave(None,n,q.x,q.y,z,rz,hh,f1,(to.x,to.y,zw),i+1,s);folk(k,(q.x,q.y,z),rz,fn=fn,f=(1,n),height=1.);splash((to.x,to.y,zw),n,fl,1.1,i)
    st=B.stones(4,6,D.ston(),.5);r=random.Random(3)
    for i in range(22):q=c0+nr*r.uniform(8.6,10.2)+t*r.uniform(-4.2,4.2);inst(st[i%4],(q.x,q.y,h(q.x,q.y)+.1),i*40,r.uniform(.4,.8))
    q=c0+nr*10.6-t*3.0;folk('man4',(q.x,q.y,h(q.x,q.y)),math.degrees(math.atan2(-nr.x,nr.y))-20,anim='carry',f=(1,n),basket=1,kw=dict(path=[(q.x,q.y,h(q.x,q.y)),tuple(q+t*2.4)[:2]+(h(*(q+t*2.4)[:2]),)]))
    a=c0-nr*1.2;b=c0+nr*8;c=cam(36);B.move(c,[(0,(a.x+t.x*1.2,a.y+t.y*1.2,zw+1.25),(b.x,b.y,zw+1.15)),(1,(a.x-t.x*.6-nr.x*.7,a.y-t.y*.6-nr.y*.7,zw+1.55),(b.x,b.y,zw+.75))],1,n)
def gapdam(k,x,u0,u1,ks,L=46,H_=3.2):
    """dam with a gap between u0 and u1 (metres along the crest) that closes; ks=[(frame, 0 open..1 closed)]"""
    o,c,t,nr=D.dam(k,x,L,H_,face=True);co=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',co);v=co.reshape(-1,3);u=(v[:,0]-c.x)*nr.x+(v[:,1]-c.y)*nr.y;g=D.S(u,u0-.7,u0+.9)*(1-D.S(u,u1-.9,u1+.7));w=v.copy();w[:,2]-=g*(H_-.35);o.shape_key_add(name='Basis');b=o.shape_key_add(name='open');b.data.foreach_set('co',w.ravel())
    for f,q in ks:b.value=1-q;b.keyframe_insert('value',frame=int(f))
    return o,c,t,nr
def s12(n):
    c0,t,nr=site('N',-490);az=back(tuple(t[:2]),(0,0),40);world(n,c0.x,c0.y,20,.2,light=dict(az=az,elev=48),names=('N1','N2'));o,c,t,nr=gapdam('N',-490,2.7,8.2,[(1,.15),(n,.75)]);D.flood('N',n,8,3.,-720,-486,None,'fN',lift=1.0,scale=.7,foam=.9);D.flood('N',n,3.2,4.,-489,-300,None,'fN2',lift=.35,scale=.9,foam=1.2)
    rz=math.degrees(math.atan2(t.x,-t.y));a=math.radians(rz);ax=V((math.cos(a),math.sin(a),0));P=13;st=B.stones(4,5,D.ston(),.5);K_=5;sp=1.06;X0=-3.1;base=c+t*1.55
    def hand(i,f):
        """where the hands of person i are, along the chain"""
        s=math.cos(math.pi*(f/P-i));return s*(.40+.0)          # -.40 takes, +.40 gives
    pw=[base+ax*(X0+i*sp) for i in range(K_+1)];zs=[h_z(o,p,c) for p in pw];kinds=('man2','wom1','man1','man5','wom2','man4')
    def zc(f):return 1.02+.06*math.sin(math.pi*f/P*2)
    for i in range(K_+1):
        def fn(p,j,m,T_,i=i):
            f=j+1;x=hand(i,f);p.set('spine',Rz_(x*16));p.set('chest',Rz_(x*24));z=zc(f)
            for S_,e in H.SD:Q=p.handq(S_,V((-e*.2,-.5,.8)),V((-e*.45,-.9,.1)));p.arm(S_,p.gripwr(S_,V((x+e*.15,-.36+.05*abs(x),z-.03)),Q),Q,V((e*.8,.4,-.7)));p.curl(S_,.4,thumb=.1)
            p.look(V((x*2.2,-1.5,1.15)),.55);p.face(0,3*x,-4,2)
        folk(kinds[i],(pw[i].x,pw[i].y,zs[i]),rz,seed=i+1,fn=fn,f=(1,n),height=1.)
    fw=V((math.sin(a),-math.cos(a),0))
    for s in range(-K_,int(n/P)+3):                                # each stone moves one person further every P frames
        if s%2:continue
        q=B.link(bpy.data.objects.new('pass',st[s%4].data));q.scale=(.44,.36,.34)
        for f in range(1,n+1):
            g=f/P-s;i=int(math.floor(g))
            if i<0 or i>K_:q.scale=(.001,)*3;q.location=(0,0,-50)
            elif i==K_ and g-i>.55:
                u=(g-i-.55)*P/24;p=pw[K_]+ax*(.30+2.6*u)+fw*.36;q.location=(p.x,p.y,zs[K_]+1.1+1.2*u-4.9*u*u);q.scale=(.44,.36,.34)
            else:
                e=-.40*math.cos(math.pi*(g-i));p=pw[i]+ax*e+fw*(.36+.05*abs(e)*-1);q.location=(p.x,p.y,zs[i]+zc(f)+.03);q.scale=(.44,.36,.34)
            q.keyframe_insert('location',frame=f);q.keyframe_insert('scale',frame=f)
    r=random.Random(2)
    for i in range(46):p=c+ax*r.uniform(2.6,7.6)+t*r.uniform(-1.5,3.4);inst(st[i%4],(p.x,p.y,c.z-1.75+r.uniform(-.7,.1)),i*50,r.uniform(.5,1.1))
    D.dust(tuple(c+ax*4.6+t*1.5+V((0,0,-1.))),1,n,12,.6,4,a=.10);damface(c,t,nr,-9.,2.6);cc=c+t*7.4-ax*3.2;tt=c+t*1.2-ax*.75;C=cam(29);B.move(C,[(0,(cc.x,cc.y,c.z+1.45),(tt.x,tt.y,c.z+.62)),(1,(cc.x+ax.x*2.2,cc.y+ax.y*2.2,c.z+1.7),(tt.x+ax.x*.5,tt.y+ax.y*.5,c.z+.55))],1,n)
def damface(c,t,nr,u0,u1,off=2.7,mat=None):
    """rough stone facing on the downstream side of a dam"""
    a,b=c+t*off+nr*u0,c+t*off+nr*u1;D.ashlar(a,b,c.z-3.4,lambda u:c.z-.12-.22*np.clip(D.fb(u*.35,u*0+2,o=3,s=4),0,1),.62,.27,.8,6,mat or D.ashm('ashp',('#8f6238','#b98b55','#d8b27c')),rough=.055,batter=.07)
Rz_=lambda d:H.Rz(-d)
def h_z(o,p,c):
    """height of the dam top under a point"""
    bpy.context.view_layer.update();ok,l,_,_=o.ray_cast(V((p.x,p.y,c.z+5)),V((0,0,-1)));return l.z if ok else c.z
def s13(n):
    c0,t,nr=site('S',-425);world(n,c0.x+4,c0.y-6,22,.22,light=dict(az=back((c0.x+t.x*12+nr.x*6,c0.y+t.y*12+nr.y*6),(c0.x,c0.y),40),elev=48),names=('S1','S2','S3','E'));o,c,t,nr=gapdam('S',-425,-3.4,3.4,[(1,.05),(int(n*.75),1.05),(n,1.)]);D.flood('S',n,8,3.,-640,-428,None,'fS',lift=1.35,scale=.6,foam=.9);st=B.stones(4,5,D.ston(),.5);r=random.Random(6)
    for i in range(34):                                            # the last stones roll into the gap from both ends
        s=-1 if i%2 else 1;f=int(1+i*n*.75/34);q=inst(st[i%4],(0,0,0),i*40,r.uniform(.4,.85));v=r.uniform(-1.7,1.7);a=c+nr*s*4.6+t*v;b=c+nr*s*r.uniform(.2,2.4)+t*v;zb=c.z-2.6+2.6*i/34
        for g,k in((0,0),(7,.55),(12,1)):p=a.lerp(b,k);key(q,f+g,(p.x,p.y,(c.z+.45)*(1-k)+zb*k),(g*.4,g*.3,i))
        for g,k in((0,.001),(f-1,.001),(f,q.scale.x)):key(q,g,sc=k)
    for s,ks in((1,('man4','man1','wom3')),(-1,('man5','man2','wom1'))):
        for i,k in enumerate(ks):
            p=c+nr*s*(5.2+i*1.5)+t*(.3-.8*(i%2));e=c+nr*s*(4.2+i*1.5)+t*(.3-.8*(i%2));folk(k,(p.x,p.y,c.z),0,seed=i+2,anim='carry',f=(1,n),basket=1,kw=dict(path=[(p.x,p.y,h_z(o,p,c)),(e.x,e.y,h_z(o,e,c))]))
    D.dust((c.x,c.y,c.z-.5),1,n,14,1.,4,a=.11);damface(c,t,nr,-16,-3.2);damface(c,t,nr,3.2,16);C=cam(28);a=c+t*18.+nr*2.;b=c+t*16.+nr*1.;e=c+t*.6;B.move(C,[(0,(a.x,a.y,c.z+2.6),(e.x,e.y,c.z-.2)),(1,(b.x,b.y,c.z+2.2),(e.x,e.y,c.z+.0))],1,n)
def s14(n):
    c0,t,nr=site('N',-490);world(n,-440,-318,38,.4,'storm',light=dict(az=back((-560,-338),(-400,-290),-35),elev=46,strength=3.4,gap=.45,fill=.95,speed=.03),lv=dict(N1=[(1,.15),(int(n*.62),.15),(n,.95)],N2=.3,N3=.3),wet=.8);o,c,t,nr=gapdam('N',-490,0,1,[(1,1)],54);f1=int(n*.26);D.flood('N',n,12,9.,-900,-491,[(1,-640),(f1,-496),(n,-490)],'fN',lift=1.2,scale=.40,foam=1.3)
    m=D.tankwater('pond',.5,.8);D.run(m,n,1.4);a=c-t*2.2;w=B.mesh('pondw',[tuple(a-nr*34),tuple(a+nr*40),tuple(a+nr*40-t*120),tuple(a-nr*34-t*120)],[(0,1,2,3)],m);z0=h(c0.x,c0.y);zt=c.z-.42
    for f,z in((1,-60),(f1-1,-60),(f1,z0+.9),(int(n*.62),zt),(n,zt+.04)):w.location.z=z-0*c.z;w.keyframe_insert('location',frame=f)
    for v in w.data.vertices:v.co.z=0
    D.linear(w);s=c-t*3.2+nr*9.;pts=[(s.x-6,s.y+1,zt-.25),(s.x+1,s.y+3.5,zt-.28),(-462,-300,zt-.34),(-430,-289,zt-.42),(-400,-280,zt-.50),(-386,-275,zt-.55),(-366,-269,zt-.60),(-353,-265,zt-.66)];D.STAGE.append(lambda x,y,z:z);trench(pts,2.6);wr,wm,L=D.channel(pts,2.2,.55,.55,3,None,n,[(1,-1),(int(n*.50),-1),(n-6,136),(n,150)],9.,lift=.34,scale=.55,foam=1.2,soft=2.)
    gate=[];x=-385.5;g_=float(D.fall(x,-273));B.mesh('sluice',*B.box(x,-273.4,g_-1,12.5,4.6,4.0),B.plain('dark','#24140d',.95));H.crowd(9,D.FOLK,[(-448+i*7.0,-287+3.*(i%2)+i*.9,h(-448+i*7,-287+3*(i%2)+i*.9)) for i in range(7)]+[tuple(c-nr*6+V((0,0,.05))),tuple(c+nr*3+V((0,0,.05)))],['stand','talk'],4,1,n,(-560,-338,0))
    D.rain(-515,-325,c.z-3,34,([(-560+i*5.2,-338+i*.8) for i in range(11)],7.),n,7000,26,11,.011,1.0,seed=3);D.curtain([(-330,-60),(-520,160),(-180,120)],-10,n,220,230,2,.34);C=cam(25);B.move(C,[(0,(-560,-338,c.z+13),(-492,-318,c.z-1)),(.42,(-552,-338,c.z+12),(-484,-314,c.z-1.5)),(1,(-508,-330,c.z+12),(-398,-279,c.z-4))],1,n)
def sink(x0,x1,y0,y1,dz=6.):
    """keeps the coarse land out of a pit that the fine land already shows"""
    for o in bpy.data.objects:
        if not o.name.startswith('land') or o.name=='land0':continue
        m=3. if o.name=='land1' else 6.;co=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',co);v=co.reshape(-1,3);k=(v[:,0]>x0-m)&(v[:,0]<x1+m)&(v[:,1]>y0-m)&(v[:,1]<y1+m);v[k,2]-=dz;o.data.vertices.foreach_set('co',co);o.data.update()
def trench(pts,w=1.6,d=.55,bl=3.):
    """cuts a channel bed into the land that is already there: only the visible meshes are lowered"""
    p=np.array([tuple(q) for q in smooth(pts,8)]);
    for o in bpy.data.objects:
        if not o.name.startswith('land'):continue
        n=len(o.data.vertices);co=np.empty(n*3,np.float32);o.data.vertices.foreach_get('co',co);v=co.reshape(-1,3);k=(v[:,0]>p[:,0].min()-4)&(v[:,0]<p[:,0].max()+4)&(v[:,1]>p[:,1].min()-4)&(v[:,1]<p[:,1].max()+4);i=np.nonzero(k)[0]
        if not len(i):continue
        a=p[:-1,:2];s=p[1:,:2]-a;L=(s*s).sum(1);u=v[i][:,None,:2]-a[None];t=np.clip((u*s).sum(2)/L,0,1);D_=np.sqrt(((u-t[...,None]*s)**2).sum(2));j=D_.argmin(1);dd=D_.min(1);tt=t[np.arange(len(i)),j];zz=p[j,2]+(p[j+1,2]-p[j,2])*tt;q=dd<w;v[i[q],2]=np.minimum(v[i[q],2],zz[q]-.12);q=(dd>=w)&(dd<w+bl);b=(dd[q]-w)/bl;v[i[q],2]=np.minimum(v[i[q],2],v[i[q],2]*b+(1-b)*(zz[q]+d-.05));o.data.vertices.foreach_set('co',v.ravel());o.data.update()
def s15(n):
    x,y=24,66.;world(n,x,y-3,14,.14,light=dict(az=214,elev=50),water=False);z=h(x,y);f=[];pts=[(x-.1,y-.45-i*1.5,z+.30-i*.13) for i in range(9)];trench(pts,.62,.24,.25);a=int(n*.22);w,m,L=D.channel(pts,.46,.20,.12,2,None,n,[(1,-1),(a+4,-.2),(n,8.6)],2.6,lift=.07,foam=.8,scale=1.8);P,pw=D.potobj(.44,.185);hh=.96;X,Y=x+.02,y+.30;L_=local(X,Y,z+.06,0,hh)
    def pos(f):
        u=S01((f-a+12)/14);return V((x-.03,y-.10-.14*u,z+.96+.05*u)),(1.55*u+.03*math.sin(f*.4)*u,0,0)
    follow(P,pos,n);key(pw,1,hide=False);key(pw,a-9,hide=True);l,_=pos(n);D.pour('p15',(x-.03,l.y-.44,l.z-.02),(x-.05,y-.80,z+.36),.040,n,[(1,0),(a-2,1)],speed=3.4);D.spray((x-.05,y-.80,z+.42),n,.014,10,(0,-.4,1.1),.8,a+3,2,life=8,every=4)
    def fn(p,i,m_,T_):
        l,r=pos(i+1);u=S01((i+1-a+12)/14);lean(p,8+10*u,.02);c=L_(l+V((0,-.20*u,.20-.10*u)));hold(p,c,.178/hh,0,.3);p.look(V((0,-1.3,.95)).lerp(V((-.1,-2.6,.6)),u),.7);p.face(0,0,-3,3*u,4*u)
    folk('wom2',(X,Y,z+.06),0,fn=fn,f=(1,n));q=(x-1.25,y-1.2);folk('man5',P3(*q),30,fn=lambda p,i,m_,T_:(kneel(p,22,.26,.12),reach(p,'L',(.24,-.46-.10*S01((i-a)/20),.34),(0,-.2,1),(0,-1,-.3),.2),reach(p,'R',(-.12,-.30,.50),(0,0,1),(0,-1,-.3),.4),p.look(V((.9,-1.0-.5*S01((i-a)/25),.25)),.7),p.face(0,0,-6,3,3)),f=(1,n));q=(x+1.25,y-2.2);folk('boy',P3(*q),-46,fn=lambda p,i,m_,T_:(squat(p,18,.34),both(p,(.10,-.32,.44),(-.10,-.32,.44),.4),p.look(V((-.6,-1.0,.3)),.75),p.face(0,0,-4,5,6)),f=(1,n))
    c=cam(31,7);B.move(c,[(0,(x-1.0,y-4.9,z+1.75),(x-.05,y-.7,z+.62)),(1,(x-.8,y-6.2,z+1.65),(x,y-1.7,z+.34))],1,n)
def s16(n):
    world(n,352,-292,16,.3,light=dict(az=222,elev=46),links=D.LINKS);x,y=345,-268;z0=min(h(x-4,y-4),h(x+4,y+4));zt=float(D.fall(-385,308));k=(zt-z0)/13.;f=at('s16',41.92)
    for i in range(4):
        o=D.storeytower(i);o.location=(x,y,z0+i*3.25*k);a=f-12+i*8
        for g,s in((1,.001),(a,.001),(a+5,1.05*k),(a+8,k)):o.scale=(max(s,.001),)*3;o.keyframe_insert('scale',frame=g)
    lm=D.Sh('raylev');lm.set(Base_Color='#ffb53a',Emission_Color='#ffb53a',Emission_Strength=2.6);lm=lm.done();a=V((x-3,y+3,zt+.05));b=V((-383,306,zt+.05));o=B.mesh('level',*B.tube((0,0,0),(0,0,1),.17,n=8),lm);o.rotation_mode='QUATERNION';o.rotation_quaternion=(b-a).to_track_quat('Z','Y');o.location=a;o.visible_shadow=False;L=(b-a).length;f2=at('s16',42.7)
    for g,q in((1,.001),(f2,.001),(min(n,f2+20),1.)):o.scale=(1,1,L*q);o.keyframe_insert('scale',frame=g)
    H.crowd(8,D.FOLK,[(x+a_,y-7-b_,h(x+a_,y-7-b_)) for a_,b_ in((-3,0),(-1.6,.6),(2.4,.3),(4,1),(-5.5,1.4),(5.6,-.4),(0,1.6),(7,1.5))],['stand','talk'],5,1,n,(380,-340,0));c=cam(26);B.move(c,[(0,(372,-322,z0+6),(338,-262,z0+6.2)),(.45,(376,-327,z0+12),(322,-230,z0+7)),(1,(384,-338,z0+19),(285,-180,z0+8))],1,n)
def s17(n):
    r=plan(n,light=dict(az=205,elev=50),lv={k:0. for k in()},names=(),water=False);f0,f1=at('s17',44.9),at('s17',47.5);m=D.tankwater('tank',.35);D.run(m,n,1.);ti={}
    for i,k in enumerate(D.ORDER):
        f=int(f0+(f1-f0)*i/15);ti[k]=f;w=D.tank(k,level=0);D.levels(w,[(1,-.08),(f,-.08),(min(n+3,f+13),1.)])
    for a,b in D.LINKS:g=ti[b];D.spill(a,b,n,[(1,0),(max(2,g-6),0),(g+5,1.),(n+1,1)],w=4.)
    D.flood('S',n,13,40,-900,640,[(1,-620),(f0+4,-352),(n,560)],'fS',scale=.16,foam=1.1);D.flood('N',n,13,40,-900,640,[(1,-700),(ti['N1'],-352),(n,560)],'fN',scale=.16,foam=1.1)
    c=cam(23);B.move(c,[(0,(-170,-500,520),(10,-10,0)),(1,(110,-540,520),(10,-5,0))],1,n)
def cascade(k,x,seed=3,w=2.6,steps=5):
    """stone stairs under a spillway on the far wall of tank k; the water tumbles down them"""
    y1=RES[k][3];R=rim(k);dp=RES[k][4];pts=[]
    for i in range(steps):
        z=R-.5-i*(dp-.8)/steps;d=.45+i*.62;rbox=D.rbox
        for j in range(3):rbox(x+(j-1)*(w+.8)/3,y1-d/2-.0,z-1.15,(w+.8)/3-.02,d+.3,1.15,i*7+j+seed,.02)
        pts+=[(x,y1-d+.20,z+.05),(x,y1-d-.14,z-.02),(x,y1-d-.26,z-.45)]
    return pts
def s18(n):
    x=314.;f0=at('s18',48.4);f1=at('s18',49.08);world(n,x,20,14,.2,light=dict(az=220,elev=46),names=[k for k in D.ORDER if k not in('W3','W4')],links=[('W1','W2'),('W2','W3')],land=dict(deco=.5));m=D.tankwater('tank',.35)
    a=D.tank('W3',level=0);D.levels(a,[(1,.86),(f1,1.07),(n+1,1.075)]);b=D.tank('W4',level=0);D.levels(b,[(1,.10),(f1+8,.10),(n+1,.42)]);pts=cascade('W4',x);R3,R4=rim('W3'),rim('W4');P=smooth([(x,37.4,R3-.02),(x,35.5,R3+.03),(x,30,R3+.04),(x,28,(R3+R4)/2+.05),(x,24,R4+.10),(x,20.6,R4+.06),(x,20.0,R4-.05)]+[(x,p[1],p[2]) for p in pts],6);wm=D.flowmat('hero',.9,1.05,emit=.10,soft=.5);o=D.ribbon('hero',P,2.7,wm,.03,9);D.run(wm,n,5.);keyval(wm,'front',[(1,-1),(f1-6,-1),(f1+20,o['len']+1),(n+1,o['len']+1)])
    for y0,y1,z in((29,36,R3),(20.2,27.4,R4)):
        for s in(-1,1):
            for i in range(6):D.rbox(x+s*1.62,y0+(i+.5)*(y1-y0)/6,z-.5,.5,(y1-y0)/6-.02,.86,i+int(s*3)+7,.02)
    D.spray((x,16.4,R4-4.),n,.055,60,(0,-1.2,2.2),2.2,f1+18,4,life=16,every=7);fp=D.flowmat('foamp',.55,1.25,soft=1.2,edge=9.);fo=D.ribbon('foamp',smooth([(x,17.2,0),(x-.1,15,0),(x-.3,12,0),(x-.4,7,0)],10),[3.2+3.6*q/30 for q in range(31)],fp,.03,9);fo.parent=b;D.run(fp,n,2.2);keyval(fp,'front',[(1,-1),(f1+16,-1),(n+1,8.)]);D.wetline(R4-3.2)
    for i,(k,dx,y,rz) in enumerate((('wom1',-3.2,24.,24),('girl',-4.1,23.2,30),('man2',3.3,23.6,-26))):folk(k,(x+dx,y,R4+.03),rz,fn=lambda p,j,m_,T_,s=-1 if dx>0 else 1:(p.look(V((s*1.2,-.6,1.2)).lerp(V((s*1.4,-1.8,.0)),S01((j-f1)/16)),.6),p.face(0,0,0,5*S01((j-f1)/10),6*S01((j-f1)/10))),f=(1,n))
    for q in(0,1):carrier(('wom4','wom2')[q],[(x-12+q*1.6,28+q*.8,R3+.4),(x-12+q*1.6+n/24,28+q*.8,R3+.4)],n)
    c=cam(34);B.move(c,[(0,(x-1.9,6.5,R4+3.3),(x+.1,30,R4-.2)),(.35,(x-2.1,5.6,R4+2.8),(x,27,R4-.8)),(1,(x-2.6,4.2,R4+.9),(x-.1,20,R4-1.6))],1,n)
def s19(n):
    world(n,-135,146,14,.4,light=dict(az=208,elev=54),names=[k for k in D.ORDER if k!='E']);R=D.east(n,near=True);D.ewater(1.2,n);x0,x1,y0,y1,_=RES['E'];cx=(x0+x1)/2;o=D.pool(hide=False);yb=y1-26.4;f=at('s19',52.04)
    for g,z,a in((1,46,.10),(max(2,f-12),44,.10),(f+4,0,0),(f+7,.5,.012),(f+11,0,0),(n,0,0)):o.location=(cx,yb,R-.45+z);o.rotation_euler=(0,a,a);o.keyframe_insert('location',frame=g);o.keyframe_insert('rotation_euler',frame=g)
    D.run(B._M['poolw'],n,1.);g0=at('s19',53.2);q=D.Sh('rayhalf');q.set(Base_Color='#ffb53a',Emission_Color='#ffb53a',Emission_Strength=1.5,Alpha=.55);q.m.surface_render_method='BLENDED';q=q.done();ln=(yb-25.-1.2)-y0;hb=B.mesh('half',*B.box(0,-ln/2,0,25,ln,.25),q);hb.location=(cx,yb-26.2,R-.35);hb.visible_shadow=False
    for g,s in((1,.001),(g0,.001),(g0+12,1.),(n,1)):hb.scale=(1,s,1);hb.keyframe_insert('scale',frame=g)
    pts=[(x0-2.5,y0+8+i*8.5,R+.03) for i in range(8)]+[(x1+2.5,y0+5+i*9,R+.03) for i in range(8)]+[(cx-8+i*4,y0-2.6,R+.03) for i in range(5)];H.crowd(21,D.FOLK,pts,['stand','talk'],6,1,n,(cx,146,0));c=cam(27);B.move(c,[(0,(cx+16,64,R+52),(cx,138,R-2)),(1,(cx+5,58,R+66),(cx,140,R-4))],1,n)
def s20(n):
    world(n,-135,150,10,.4,light=dict(az=196,elev=62,strength=5.6,fill=.7),names=[k for k in D.ORDER if k!='E'],land=dict(deco=0));R=D.east(n,near=False);D.ewater(D.ED-.25,n);bounce(180,1.3,24);x0,x1,y0,y1,_=RES['E'];x=x0+1.35;st0=9;m=int(round(n/24*1.75));tr=.34
    def track(kind,dx,i0,seed):
        a=(x+dx,y1-.1-(i0+.5)*tr,R-(i0+1)*D.EF/30);b=(x+dx,y1-.1-(i0+m+.5)*tr,R-(i0+m+1)*D.EF/30);return folk(kind,a,0,seed,'walk',(1,n),kw=dict(path=[a,b]))
    p=track('man1',.42,st0,None);print('STEP',p.step,tr,'steps',m);q=track('girl',-.45,st0+4,None);print('STEP',q.step)
    for i in range(3):o=D.storeytower(i,w=7.,d=6.);o.location=(-138.0,171.5,R-D.ED+i*3.25*.94);o.scale=(.94,)*3
    H.crowd(3,D.FOLK,[(-144,y1+1.5,R+.03),(-140.8,y1+1.6,R+.03),(-128,y1+1.6,R+.03)],['stand'],8,1,n,(-138,150,0));zq=R-(st0+1)*.273
    c=cam(24);B.move(c,[(0,(-142.6,165.5,R+1.4),(-142.8,184,R-2.6)),(1,(-141.4,157.0,R-4.2),(-142.6,184,R-4.9))],1,n)
def walkfn(P,n,path,fn):
    """a walk with something added to every pose: fn(pose, i, root xyz, yaw)"""
    ps,ro,st=H._gait(P,1,n,path)
    for i,((p,k),(l,yw)) in enumerate(zip(ps,ro)):fn(p,i,l,yw)
    H._show(P,1,());H._apply(P,1,[p for p,k in ps]);H._roots(P,1,ro);P.step=st;return ro
def paved(x0,x1,y0,y1,z,s=1.15,seed=3,skip=None,mat=None,dz=.012):
    """a floor of fitted stone slabs"""
    r=random.Random(seed);y=y0;m=mat or D.ashm()
    while y<y1-.2:
        d=s*r.uniform(.75,1.15);x=x0-r.uniform(0,.6)
        while x<x1:
            w=s*r.uniform(.8,1.45)
            if not(skip and skip(x+w/2,y+d/2,w,d)):D.rbox(x+w/2,y+d/2,z-.30,w-.018,d-.018,.30+r.uniform(-dz,dz),r.randint(0,999),.008,m,'pv')
            x+=w
        y+=d
def s21(n):
    D.CLEAR.append((-9,26,92,134));world(n,8,112,16,.25,'storm',light=dict(az=214,elev=46,strength=3.6,gap=.42,fill=1.,speed=.03),names=(),water=False,wet=1.);z=h(8,112)+.12;ho=D.house(9.5,8,1,3,0,hide=False,cloth=False);ho.location=(8,124,z);sx=8-9.5*.30;sy=124-4.62;zs=z+3.12
    for x_,s in((-3.4,5),(19.6,7)):o=D.house(9,8,2,s,1,hide=False);o.location=(x_,125.5,z)
    slot=(sx+.55,114.6);paved(-6,22,101,120,z,1.2,3,lambda x,y,w,d:abs(x-slot[0])<w/2+.24 and abs(y-slot[1])<d/2+.24 or abs(x-sx)<w/2+.05 and 114.9<y<119.4);hb=B.box(slot[0],slot[1],z-1.7,.84,.80,1.68);B.mesh('hole',hb[0],[f_ for i,f_ in enumerate(hb[1]) if i!=1],B.plain('dark2','#2a1a10',.95));trench([(slot[0],slot[1]+.30,z-1.8),(slot[0],slot[1]-.30,z-1.8)],.40,1.7,.12);gp=[(sx,119.0,z-.02),(sx,117.4,z-.05),(sx+.15,116,z-.08),(slot[0],115.05,z-.12)];w,m,L=D.channel(gp,.34,.10,.12,4,None,n,None,2.2,lift=.05,scale=2.4,foam=1.1)
    for s in(-1,1):D.rbox(slot[0]+s*.52,slot[1],z-.27,.26,1.05,.34,9+s,.012)
    D.rbox(slot[0],slot[1]-.50,z-.27,1.28,.24,.34,14,.012);P=smooth([(slot[0],115.0,z-.08),(slot[0],114.75,z-.16),(slot[0],114.62,z-.6),(slot[0],114.55,z-1.3)],8);fm=D.flowmat('fall',2.2,1.2,emit=.1);o=D.ribbon('fall',P,.36,fm,0.,5);D.run(fm,n,3.)
    D.pour('sp',(sx,sy,zs),(sx,sy-.42,z+.40),.058,n,[(1,1)],speed=4.,foam=1.1);D.spray((sx,sy-.42,z+.42),n,.017,16,(0,-.3,1.3),1.0,1,2,life=9,every=4);Pt,pw=D.potobj(.46,.20);Pt.location=(sx,sy-.42,z);X,Y=sx+.62,sy-.55
    for xs in(-1.6,3.9):D.pour('ed%d'%int(xs*10),(8+xs,119.75,z+3.45),(8+xs,119.62,z+.02),.016,n,[(1,1)],speed=4.,foam=1.2)
    folk('wom3',(X,Y,z),-52,fn=lambda p,i,m_,T_:(kneel(p,22,.26,.12),both(p,local(X,Y,z,-52,.95)((sx+.02,sy-.62,z+.44)),local(X,Y,z,-52,.95)((sx+.12,sy-.22,z+.44)),.35),p.look(local(X,Y,z,-52,.95)((sx-.4,sy-1.7,z+1.3)),.7),p.face(0,0,0,4,6)),f=(1,n));folk('boy',(sx+2.0,116.6,z),-30,fn=cheer(int(n*.3)),f=(1,n))
    pts=np.array([(random.Random(i).uniform(-2,15),random.Random(i+900).uniform(107,119.5),z+.01) for i in range(420)]);D.splashes(pts,n,size=.035);clearnear((sx,118),(sx+.2,116.5),(slot[0],115),(slot[0],slot[1]),r=.75);D.rain(sx+1.5,113,z-1,8,([(sx-1,110.6),(sx-.5,111.2)],1.8),n,4800,12);c=cam(28);B.move(c,[(0,(sx-1.0,110.6,z+3.1),(sx+.6,119,z+2.0)),(.45,(sx-.9,110.4,z+2.6),(sx+.5,118.5,z+1.4)),(1,(sx-.5,111.2,z+2.3),(slot[0]+.05,115.6,z+.55))],1,n)
def gutter(pts,w,d,n,front,speed=6.,name='g',foam=.8):
    """open stone drain with water in it, for the see-through view of the castle"""
    p=smooth(pts,6);q=np.array([tuple(a) for a in p]);t=np.gradient(q,axis=0);sd=np.stack([t[:,1],-t[:,0]],1);sd/=np.linalg.norm(sd,axis=1)[:,None]+1e-9;W=w/2;e=.35 if w<1.4 else .55;pr=[(-W-e,-.4),(-W-e,d),(-W,d),(-W,0),(W,0),(W,d),(W+e,d),(W+e,-.4)];v=np.stack([np.stack([q[:,0]+sd[:,0]*a,q[:,1]+sd[:,1]*a,q[:,2]+b],1) for a,b in pr],1).reshape(-1,3);D.fastmesh(name,v,D.gridf(8,len(q))[:,::-1],D.masonry('drainst',D.HON,.8,.35,.05),False);m=D.flowmat('f'+name,.8/w**.5,foam,emit=.25,soft=1.2);o=D.ribbon(name+'w',p,w-.02,m,.28*min(1.6,w),3);D.run(m,n,speed);keyval(m,'front',front);return o['len']
def s22(n):
    x0,x1,y0,y1=D.CAS;D.STAGE.append(lambda x,y,z:np.where(D.inr(x,y,D.CAS,-1),z-14,np.where(D.inr(x,y,D.BAI,-1),z-7,z)));world(n,10,140,60,1.,light=dict(az=205,elev=52),castle='walls',links=[],land=dict(deco=0,mid=False));zt=14.4;s=D.Sh('ghost');a=s.val('al',1.);p=s.pos();ns=s.noise(p,.5,6,.6);s.set(Base_Color=s.ramp(ns,(.36,D.OCH[1]),(.62,D.OCH[2])),Roughness=.9,Alpha=a);s.m.surface_render_method='BLENDED';gm=s.done();o=B.mesh('gsheet',[(x0+3,y0+3,zt),(x1-3,y0+3,zt),(x1-3,y1-3,zt),(x0+3,y1-3,zt)],[(0,1,2,3)],gm);o.visible_shadow=False;f=int(n*.24);keyval(gm,'al',[(1,1.),(2,1.),(f,.06),(n+1,.03)]);pr=D.protos(True);r=random.Random(6)
    hs=[]
    for i,(x,y) in enumerate(((-48,98),(-36,112),(-50,128),(-49,160),(-38,178),(-50,194),(66,98),(52,96),(68,122),(66,166),(66,192),(48,194),(-12,196),(18,194),(-14,95),(16,96))):q=inst(pr[i%8][0],(x,y,zt+.4),(0,180)[i%2]);hs.append(q)
    f0=f-4;tr=[(-46,146,11.6),(-28,146,11.0),(-10,145,10.2),(12,145,9.2),(34,146,8.2),(56,146,7.4),(74,146,6.8),(92,146,6.4)];L=gutter(tr,3.6,1.0,n,[(1,-1),(f0+10,-1),(n-4,140),(n+1,150)],9.,'trunk',1.2);k=0
    for x,yy,jx in((-34,176,-24),(-6,184,6),(22,182,32),(48,176,56),(-30,112,-20),(0,106,10),(30,110,38),(52,116,60)):
        q=.20 if yy>146 else -.20;zj=float(np.interp(jx,[a_[0] for a_ in tr],[a_[2] for a_ in tr]))+.9;ym=146+(2.2 if yy>146 else -2.2);pts=[(x,yy,zj+2.6),(x+(jx-x)*.2,yy+(ym-yy)*.33,zj+1.9),(x+(jx-x)*.6,yy+(ym-yy)*.66,zj+1.0),(jx,ym,zj+.1),(jx,146+(1. if yy>146 else -1.),zj-.7)];g=f0+(k%4)*2;gutter(pts,1.25,1.1,n,[(1,-1),(g,-1),(g+16,46),(n+1,60)],7.,'b%d'%k,1.)
        for j,(dx,dy) in enumerate(((-9,6),(8,9))):a_=(x+dx,yy+dy*(1 if yy>146 else -1),zj+3.7);gutter([a_,(x+dx*.4,yy+dy*.4*(1 if yy>146 else -1),zj+3.1),(x+dx*.06,yy,zj+2.8)],.8,.8,n,[(1,-1),(g-4,-1),(g+5,14),(n+1,20)],5.,'c%d%d'%(k,j),1.);D.pour('v%d%d'%(k,j),(a_[0],a_[1],zt+.1),(a_[0],a_[1],a_[2]+.3),.34,n,[(1,0),(max(2,g-9),1)],speed=8.,foam=1.2)
        k+=1
    w=D.tankwater('tank',.35);D.run(w,n,1.);b=(94,128,128,166);B.mesh('bt',*B.lathe(0,0,[(1,0),(1,1)],4),D.masonry());bx=D.K()
    for x,y,a_,b_ in((111,127,38,2),(111,167,38,2),(93.5,138,2,14),(93.5,157,2,18),(128.5,147,2,40)):bx.add(B.box(x,y,1.,a_,b_,6.6),D.masonry())
    bx.build('btank');q=B.mesh('btw',[(94,128,0),(128,128,0),(128,166,0),(94,166,0)],[(0,1,2,3)],w)
    for g,z in((1,2.),(int(n*.6),2.),(n,5.8)):q.location.z=z;q.keyframe_insert('location',frame=g)
    c=cam(30);B.move(c,[(0,(6,84,66),(10,142,10)),(1,(40,96,56),(36,147,7))],1,n)
def s23(n):
    D.bronze();D.day(az=182,elev=78,strength=9.,fill=.16);x=0.;y0,y1=-1.5,17.;D.tunnel(x,y0,y1,0.,1.55,2.35,(3.4,8.2,13.0));m=D.flowmat('floorw',1.3,.9);w=D.ribbon('fw',[V((x+.05*math.sin(y*.9),y,0.)) for y in np.linspace(y1,y0,60)],.62,m,.02,5);D.run(m,n,1.8);B.mesh('gr',*B.box(0,24,-1.4,40,14,1.2),D.ston());hh=1.
    B.mesh('under',*B.box(x,8,-.9,5,22,.62),D.ston());[B.mesh('sidef',*B.box(x+s*1.35,8,-.4,1.1,20,2.7),B.plain('mortar','#7d5230',.95)) for s in(-1,1)]
    for y in(8.2,13.0):D.shaftlight(x-.25,y,.02,3.95,.34,.022)
    p=D.body('man1',1,height=1.);v=1.12;ps=[(x+.06,8.4,.0),(x+.06,8.4-v*n/24,.0)];lamp=D.K();lamp.add(B.lathe(0,0,[(.02,0),(.055,.012),(.075,.04),(.07,.05),(.03,.03)],22),D.terra());lamp.add(B.box(0,-.075,.032,.035,.05,.014),D.terra());lamp=lamp.build('lamp',True);fl=B.mesh('flame',*B.lathe(0,-.085,[(.002,.045),(.011,.060),(.008,.085),(.001,.115)],10),B.plain('rayflame','#ffb347',1,emit=14),True);fl.parent=lamp;ld=bpy.data.lights.new('lampl','POINT');ld.energy=22;ld.color=(1,.66,.30);ld.shadow_soft_size=.05;lo=B.link(bpy.data.objects.new('lampl',ld));lo.parent=lamp;lo.location=(0,-.16,.16)
    def fn(p_,i,l,yw):
        t=V((-.20,-.40,1.22+.012*math.sin(i*.5)));Q=p_.handq('R',V((.2,-.1,1)),V((.3,-1,.1)));p_.arm('R',p_.gripwr('R',t,Q),Q,V((-.8,.3,-.8)));p_.curl('R',.45,thumb=.3);p_.look(V((.25*math.sin(i*.07),-2.4,1.72)),.6);p_.face(0,0,2,2,5);key(lamp,i+1,(l.x+t.x,l.y+t.y-.01,l.z+t.z+.035),(0,0,.1*math.sin(i*.3)))
    walkfn(p,n,ps,fn);fi=bpy.data.lights.new('fil','AREA');fi.energy=20;fi.size=1.2;fi.color=(1,.84,.62);q=B.link(bpy.data.objects.new('fil',fi));q.parent=lamp;q.location=(.3,-2.6,.75);q.rotation_euler=(math.radians(82),0,0)
    c=cam(25);B.move(c,[(0,(x-.22,4.75,1.55),(x+.05,9.5,1.12)),(1,(x-.20,2.05,1.55),(x+.05,7.0,1.12))],1,n,lambda k:k)
def zat(o,x,y,top=60):
    bpy.context.view_layer.update();ok,l,_,_=o.ray_cast(V((x,y,top)),V((0,0,-1)));return l.z if ok else 0.
S4=RES['S4']
def s24(n):
    x,y=-13.4,230.6;names=[k for k in D.ORDER if k!='S4'];world(n,-13,230,13,.25,light=dict(az=206,elev=56),names=(),water=False,land=dict(deco=.5));R=rim('S4');o=D.rockpit(*S4[:4],R,2.5,.10,flats=((x,y-.3,1.0),(x+1.75,y+1.55,1.1)),trough=False,rough=.22,bench=.5);z=zat(o,x,y);p=folk('man3',(x,y,z),-16,anim='chisel',f=(1,n));a=math.radians(-16);t=V((x+math.sin(a)*.48,y-math.cos(a)*.48,z+.04));D.chips(tuple(t),p.hits,16,3,.026,2.2,D.rockm());D.dust(tuple(t),1,n,10,.16,5,a=.14)
    x2,y2=x+1.75,y+1.55;z2=zat(o,x2,y2);q=folk('man4',(x2,y2,z2),-28,anim='dig',f=(1,n));a=math.radians(-28);D.chips((x2+math.sin(a)*.78,y2-math.cos(a)*.78,z2+.04),q.hits,14,5,.05,2.4,D.rockm())
    st=B.stones(4,8,D.rockm(),.5);r=random.Random(5)
    for i in range(46):a_,b_=x+r.uniform(-4,4),y+r.uniform(-2.8,3.6);q_=(a_,b_);d=min(math.hypot(a_-x,b_-y+.2),math.hypot(a_-x2,b_-y2+.3));d>.95 and inst(st[i%4],(a_,b_,zat(o,a_,b_)+.03),i*50,r.uniform(.08,.34))
    folk('man5',(x-1.9,y+2.8,zat(o,x-1.9,y+2.8)),0,anim='carry',f=(1,n),basket=1,kw=dict(path=[(x-3.2,y+3.0,zat(o,x-3.2,y+3.)),(x-3.2+n/24*.9,y+3.1,zat(o,x-1.2,y+3.1))]));folk('wom3',(x+.2,S4[3]+1.3,zat(o,x+.2,S4[3]+1.3)),0,anim='look_up' if 0 else 'stand',f=(1,n))
    c=cam(38,4.);B.move(c,[(0,(x-1.3,y-2.6,z+1.0),(x+.20,y+.1,z+.60)),(1,(x-.75,y-2.35,z+.72),(x+.16,y,z+.52))],1,n)
def s25(n):
    x0,x1,y0,y1,_=S4;yc=(y0+y1)/2;world(n,-14,230,24,.4,light=dict(az=252,elev=58,fill=.75),names=[k for k in D.ORDER if k!='S4'],land=dict(deco=.4));R=rim('S4');o=D.rockpit(x0,x1,y0,y1,R,6.3,.12,rough=.12);bounce(262,1.5,30);m=D.tankwater('tank',.7);D.run(m,n,1.2);w=B.mesh('w4',[(x0-1,y0-1,0),(x1+1,y0-1,0),(x1+1,y1+1,0),(x0-1,y1+1,0)],[(0,1,2,3)],m);ks=[(1,R-7.2),(int(n*.2),R-6.3),(n,R-1.7)]
    for f,z in ks:w.location.z=z;w.keyframe_insert('location',frame=f)
    D.linear(w);pts=[(x1+7,yc-.2,R+.06),(x1+3.5,yc,R+.02),(x1+1.2,yc,R-.02),(x1+.1,yc,R-.06)];trench(pts,1.4,.3);D.channel(pts,1.5,.4,.35,5,None,n,None,5.,lift=.16,scale=.9,foam=1.2);fm=D.flowmat('wf',1.1,1.25,emit=.12);q=D.ribbon('wf',smooth([(x1+.3,yc,R+.10),(x1-.25,yc,R-.05),(x1-.9,yc,R-1.1),(x1-1.35,yc,R-3.2),(x1-1.6,yc,R-6.6)],8),1.5,fm,0.,7);D.run(fm,n,6.);fr=[]
    for f in range(1,n,6):z=float(np.interp(f,[k[0] for k in ks],[k[1] for k in ks]));D.spray((x1-1.5,yc,max(z,R-6.2)),n,.05,26,(-.8,0,2.),1.6,f,f,life=14)
    H.crowd(9,D.FOLK,[(x0+5+i*5.2,y1+.9,R+.05,0) for i in range(5)]+[(x0+9+i*6.,y0-1.,R+.05,math.pi) for i in range(4)],['stand','talk'],7,1,n);c=cam(24);B.move(c,[(0,(x0-1.2,yc-1.3,R+2.0),(x1-6,yc+.2,R-3.6)),(1,(x0+4.5,yc-.9,R+1.0),(x1-2,yc+.1,R-2.2))],1,n)
def s26(n):
    D.bronze();D.day(az=150,elev=62,strength=6.,fill=.9);R=2.05;D.ringwall(0,0,R,-11.5,.55,None,seed=3);B.mesh('gr',*B.lathe(0,0,[(R+.3,.0),(9,.0)],40)[:1],B.lathe(0,0,[(R+.3,.0),(9,.0)],40)[1][:40],D.ston());wd=D.wood();k=D.K();k.add(B.tube((-2.7,.55,1.75),(2.7,.55,1.75),.11,n=12),wd);[k.add(B.tube((s*2.6,.55,0),(s*2.6,.55,2.),.10,n=10),wd) for s in(-1,1)];k.build('beam');Bg,bw=D.bagobj(.5,.21);f1=n+1;zf=lambda f:-.8-3.55*(f/n)**1.25 if f<=f1 else -9.1+.25*math.sin((f-f1)*.5)*math.exp(-(f-f1)*.15)
    follow(Bg,lambda f:((.12*math.sin(f*.16),.30+.05*math.cos(f*.13),zf(f)),(.08*math.sin(f*.2),.06*math.sin(f*.17),f*.03)),n);bw.hide_render=True;D.rod(lambda f:(0.,.55,1.72),lambda f:(.12*math.sin(f*.16),.30+.05*math.cos(f*.13),zf(f)+.52),n,.016);m=D.tankwater('tank',1.2);D.run(m,n,1.5);B.mesh('ww',*B.lathe(0,0,[(R+.05,-10.0),(.01,-10.0)],40),m)
    for i,(k_,a) in enumerate((('man1',90),('wom2',128),('girl',52))):
        x,y=math.cos(math.radians(a))*(R+.30),math.sin(math.radians(a))*(R+.30);rz=a-90
        folk(k_,(x,y,.02 if i<2 else .30),rz,fn=(lambda p,i_,m_,T_:(lean(p,50,.05,.10),p.look(V((0,-1.6,-2.5)),.85),[reach(p,S_,(x_*.12,-.42,.92+.10*math.sin(i_*.5+x_*1.57)),(0,-.2,1),(-x_,-.2,0),.9) for S_,x_ in H.SD],p.face(0,0,-8,3,4))) if i==0 else (lambda p,i_,m_,T_:(lean(p,54,.05,.10),both(p,(.2,-.42,.62),(-.2,-.42,.62),.3),p.look(V((0,-1.6,-2.5)),.85),p.face(0,0,-8,4,6))),f=(1,n))
    D.spray((0,.3,-9.9),n,.03,60,(0,0,4.6),1.2,f1,2,life=20);bounce(200,2.4,-35);c=cam(28);B.move(c,[(0,(.35,-1.15,-6.2),(.05,1.05,0)),(1,(.25,-1.25,-5.2),(.05,1.15,0))],1,n)
WX,WY=14.,112.
def wellset(n,sky={}):
    """the castle well with its beam, stone trough and channel"""
    D.CLEAR.append((-9,38,90,132));world(n,WX,WY,14,.2,light=dict(dict(az=212,elev=50),**sky),names=(),water=False);z=h(WX,WY)+.08;paved(WX-8,WX+9,WY-9,WY+5,z,1.2,4,lambda x,y,w,d:math.hypot(x-WX,y-WY)<2.75,dz=.008);D.ringwall(WX,WY,2.05,z-3.6,z+.62,None,seed=3,dep=.42);k=D.K();wd=D.wood();k.add(B.tube((WX-2.9,WY,z+2.35),(WX+2.9,WY,z+2.35),.11,n=12),wd)
    for s in(-1,1):
        k.add(B.tube((WX+s*2.72,WY,z-.1),(WX+s*2.72,WY,z+2.55),.12,n=12),wd);k.add(B.tube((WX+s*2.72,WY+1.0,z),(WX+s*2.72,WY,z+1.7),.07,n=10),wd)
    k.build('beam');m=D.tankwater('tank',1.);D.run(m,n,1.);B.mesh('ww',*B.lathe(WX,WY,[(2.1,z-3.2),(.01,z-3.2)],40),m)
    for i,(x,y) in enumerate(((WX-11,WY+15),(WX+12,WY+16))):o=D.house(10,8,2 if i else 1,4+i,i,hide=False);o.location=(x,y,z)
    return z
TRO=(WX-1.75,WY-3.35)
def trough(z,lv=.8):
    tx,ty=TRO;m=D.ashm();
    for a,b,w,d in((0,-.36,1.75,.16),(0,.36,1.75,.16),(-.80,0,.16,.58),(.80,0,.16,.58)):D.rbox(tx+a,ty+b,z,w,d,.52 if not(a>.5) else .40,int(a*9+b*5)+20,.008,m,'tr')
    D.rbox(tx,ty,z,1.6,.62,.14,5,.004,m,'trf');w=B.mesh('trw',[(tx-.73,ty-.29,0),(tx+.73,ty-.29,0),(tx+.73,ty+.29,0),(tx-.73,ty+.29,0)],[(0,1,2,3)],D.tankwater('trw',3.));D.run(B._M['trw'],100,1.);w.location.z=z+lv;return w
def s27(n):
    z=wellset(n);w=trough(z);tx,ty=TRO;f1=at('s27',75.68)
    for f,l in((1,.17),(f1,.17),(n,.40)):w.location.z=z+l;w.keyframe_insert('location',frame=f)
    Bg,bw=D.bagobj(.44,.185);a=int(n*.30);b=f1-2;X,Y=tx-.10,ty+1.02;hh=1.
    def pos(f):
        u=S01(f/a);v=S01((f-a)/(b-a));t=S01((f-b)/9);A=V((WX-1.25,WY-1.35,z-.7+1.65*u));C=V((tx-.05,ty+.50,z+1.02));l=A.lerp(C,v)+V((0,0,.12*math.sin(math.pi*v)))+V((0,-.02,.06))*t;return l,((1.75*t+.04*math.sin(f*.5)*t) if f>b else 0,0,0)
    follow(Bg,pos,n);key(bw,1,hide=False);key(bw,b+6,hide=True);lz=pos(b+12)[0];D.pour('tr',(tx-.05,lz.y-.42,lz.z+.0),(tx-.05,ty+.02,z+.30),.050,n,[(1,0),(b+5,1)],speed=3.6);D.spray((tx-.05,ty+.0,z+.36),n,.016,12,(0,-.2,1.2),.9,b+8,2,life=9,every=4);L_=local(X,Y,z,0,hh)
    D.rod(lambda f:(WX-1.25+(.0),WY-.55,z+2.40),lambda f:tuple(pos(min(f,a+4))[0]+V((0,0,.44))),n,.013);R_=D.rod(lambda f:(WX-1.25,WY-.0,z+2.40),lambda f:(WX+.65,WY+2.62,z+1.32-.0*f),n,.013)
    def fnB(p,i,m,T_):
        f=i+1;l,r=pos(f);t=S01((f-b)/9);g=S01((f-a+6)/8);lean(p,10+8*t,.03);c=l+V((0,-.20*math.sin(r[0])*1.,.22*math.cos(min(r[0],1.6))+.02));q=L_(c);c0=V((.25,-.55,.95));q=c0.lerp(q,g);hold(p,q,.175,0,.30);p.look(q+V((0,-.3,-.1)),.7);p.face(0,0,-5,3*t,2)
    folk('man1',(X,Y,z),0,fn=fnB,f=(1,n),height=1.);per=22
    def fnA(p,i,m,T_):
        u=(i%per)/per;s=.5+.5*math.cos(u*TAU_);lean(p,-6-6*(1-s),.05,.03)
        for S_,x,ph in(('L',1,0),('R',-1,.5)):
            w_=((i/per+ph)%1.);k=1-w_ if w_<.72 else (w_-.72)/.28;t=V((-.02+x*.03,-.34-.16*k,.98+.42*k));reach(p,S_,t,(0,-.35,1),(-x,-.2,.1),.92)
        p.look(V((-.3,-2,1.6)),.6);p.face(0,0,0,3,-3)
    folk('man3',(WX+.65,WY+3.02,z),-14,fn=fnA,f=(1,n));folk('wom2',(WX-3.4,WY-1.9,z),34,anim='talk',f=(1,n));jars([(WX-3.2,WY-3.6,z),(WX-3.6,WY-3.1,z),(WX+.3,WY-3.9,z)],4);c=cam(33);B.move(c,[(0,(WX+.3,WY-8.6,z+2.3),(WX-1.1,WY-.8,z+.95)),(f1/n,(WX-.6,WY-7.8,z+2.0),(WX-1.35,WY-2.4,z+.78)),(1,(WX-.8,WY-6.8,z+2.25),(WX-1.65,WY-3.1,z+.55))],1,n)
TAU_=2*math.pi
def s28(n):
    z=wellset(n);w=trough(z,.40);tx,ty=TRO;pts=[(tx+.86,ty,z+.24),(tx+1.6,ty-.05,z+.16),(tx+2.9,ty-.35,z+.10),(tx+4.2,ty-1.1,z+.04),(tx+5.0,ty-2.3,z-.02),(tx+5.2,ty-3.4,z-.06)];e=pts[-1];q=(e[0],e[1]-1.55)
    for o in list(bpy.data.objects):
        if o.name.startswith('pv') and (abs(o.location.x-q[0])<1.95 and abs(o.location.y-q[1])<1.95):o.hide_render=True
        elif o.name.startswith('pv') and min((V((o.location.x,o.location.y,0))-V((p[0],p[1],0))).length for p in smooth(pts,6))<.75:o.location.z-=.42
    trench([(q[0],q[1]-1.3,z-1.6),(q[0],q[1]+1.3,z-1.6)],1.35,1.55);wr,m,L=D.channel(pts,.34,.22,.20,6,None,n,[(1,.4),(int(n*.80),7.8),(n,9.5)],3.4,lift=.07,scale=2.2,foam=1.);x0,x1,y0,y1=q[0]-1.1,q[0]+1.1,q[1]-1.15,q[1]+1.15
    for a,b in(((x0,y1),(x1,y1)),((x1,y1),(x1,y0)),((x1,y0),(x0,y0)),((x0,y0),(x0,y1))):D.ashlar(a,b,z-1.45,z+.06,.6,.24,.42,int(a[0])%9,D.ashm())
    B.mesh('btf',*B.box(q[0],q[1],z-1.6,2.6,2.7,.2),D.masonry('chanfloor',D.HON,.55,.40,.04))
    for i in range(4):D.rbox(x1-.28-.0*i,y0+.30+i*.34,z-1.5,.55,.33,1.30-i*.27,i+3,.006)
    tw=D.tankwater('btw',2.);D.run(tw,n,1.);W=B.mesh('btwm',[(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)],[(0,1,2,3)],tw)
    for f,k in((1,-1.0),(int(n*.8),-.95),(n,-.55)):W.location.z=z+k;W.keyframe_insert('location',frame=f)
    f1=int(n*.80);D.pour('bt',(e[0],e[1]-.02,e[2]+.05),(e[0],e[1]-.40,z-.8),.085,n,[(1,0),(f1,1)],speed=3.);D.spray((e[0],e[1]-.42,z-.72),n,.02,20,(0,-.3,1.4),1.,f1+3,4,life=10,every=4);X,Y=q[0]-1.62,q[1]-.1
    folk('girl',(X,Y,z),62,fn=lambda p,i,m_,T_:(kneel(p,34,.26,.10),reach(p,'L',(.12,-.50,.12+.03*math.sin(i*.4)),(0,-.3,.6),(0,-1,-.5),.1),reach(p,'R',(-.12,-.30,.45),(0,0,1),(0,-1,0),.3),p.look(V((.8,-.9,.45)),.7),p.face(0,0,-3,6*S01((i-f1)/8),7)),f=(1,n))
    P=smooth(pts,12);d=np.r_[0,np.cumsum([(b-a).length for a,b in zip(P,P[1:])])];X_=[np.array([tuple(p) for p in P])[:,i] for i in range(3)];fr=lambda k:float(np.interp(k*n,[1,n*.80,n],[.4,7.8,8.4]));A=lambda s:V([float(np.interp(s,d,c_)) for c_ in X_]);ks=[]
    for k in np.linspace(0,1,9):s=fr(k);p=A(max(0,min(s,d[-1])-.1));o=V((-.75,-1.05,.74)).lerp(V((-1.55,-3.1,1.7)),S01((k-.62)/.38));t=p.lerp(V((q[0]-.25,q[1]+.35,z-.05)),S01((k-.68)/.32));ks.append((float(k),tuple(p+o),tuple(t+V((.12,0,.03)))))
    c=cam(30,5.6);B.move(c,ks,1,n,lambda k:k)
EN=[k for k in D.ORDER if k!='E'];EX0,EX1,EY0,EY1,_=RES['E'];EXC=(EX0+EX1)/2
def s29(n):
    world(n,EXC,EY1+1,13,.2,light=dict(az=214,elev=52),names=EN,land=dict(deco=.4));R=D.east(n);D.ewater(1.0,n,[(1,.75),(int(n*.35),.75),(n,1.5)]);zr=R+.03;x=EXC+.6;f1=int(n*.28);st=B.mesh('pebble',*B.ball(0,0,0,.055,.05,.045,n=10,m=8),D.ston(),True);p0=V((x-.42,EY1-.35,R+.75))
    for f in range(1,n+1):t=max(0,(f-f1)/24);st.location=p0+V((0,-1.1*t,-4.9*t*t));st.keyframe_insert('location',frame=f)
    fl=f1+int(24*math.sqrt(1.55/4.9));splash((x-.42,EY1-.35-1.1*.56,R-.88),n,fl,.55,3)
    def girl(p,i,m,T_):kneel(p,34,.27,.05);u=S01((i-f1+5)/7);reach(p,'R',V((.10,-.40,.42)).lerp(V((-.12,-.62,.62)),u),(0,.3,1),(0,-1,.1),.8*(1-u)+.05);reach(p,'L',(.24,-.36,.07),(-.5,-.4,.2),(.2,-1,0),.1);p.look(V((-.1,-1.5,-.4)),.8);p.face(0,0,-6,4*u,6*u)
    folk('girl',(x-.30,EY1+.42,zr),0,fn=girl,f=(1,n));folk('man2',(x+.62,EY1+.75,zr),-14,fn=lambda p,i,m,T_:(lean(p,20,.03),reach(p,'R',(-.24,-.62,1.02+.02*math.sin(i*.3)),(.3,0,1),(0,-1,-.6),.35),p.curl('R',.8,idx=.02,thumb=.5),p.look(V((-.4,-1.9,.1)),.75),p.face(0,0,-5,5+4*math.sin(i*.8),3)),f=(1,n));folk('wom1',(x-1.45,EY1+.9,zr),16,fn=lambda p,i,m,T_:(lean(p,16,.02),p.look(V((.6,-1.9,.1)),.75),p.face(0,0,-5,2,5)),f=(1,n))
    c=cam(33,8);B.move(c,[(0,(x-1.0,EY1-5.0,R+1.55),(x-.35,EY1+.4,R+.55)),(1,(x-.7,EY1-4.2,R+1.45),(x-.32,EY1+.2,R+.15))],1,n)
def s30(n):
    world(n,EXC,150,10,.4,light=dict(az=205,elev=60,strength=5.4,fill=.7),names=EN,land=dict(deco=0));R=D.east(n);bounce(185,1.2,26);f=at('s30',83.5);D.ewater(1.,n,[(1,1.5),(f,D.ED+.05),(f+4,D.ED+.6),(n+1,D.ED+.7)]);wx,wy=D.EWELL;zb=R-D.ED;m=D.tankwater('wellw',1.6,sky_='#7fc4bc');D.run(m,n,1.);B.mesh('mw',*B.lathe(wx,wy,[(1.32,zb-1.15),(.01,zb-1.15)],40),m)
    H.crowd(8,D.FOLK,[(EX0+4+i*3.6,EY1+1.2,R+.03) for i in range(7)],['stand','talk'],9,1,n,(EXC,140,0));c=cam(25);B.move(c,[(0,(EXC+1.5,113,R+11),(EXC,162,R-5)),(.55,(wx-1.,130,R+2.5),(wx-.6,163,R-9.0)),(1,(wx-.6,wy-3.0,zb+3.3),(wx-.05,wy+.05,zb-.4))],1,n)
def stairs_walk(kind,x,i0,m,n,R,seed=None,anim='carry',**k):
    """someone goes down the corner flight at x: every footfall lands on a tread"""
    tr=.34;a=(x,EY1-.1-(i0+.5)*tr,R-(i0+1)*D.EF/30);b=(x,EY1-.1-(i0+m+.5)*tr,R-(i0+m+1)*D.EF/30);p=folk(kind,a,0,seed,anim,(1,n),kw=dict(path=[a,b]),**k);print('STEP',kind,round(p.step,3),'treads',round(p.step/tr,2));return p
def s31(n):
    world(n,EXC,160,8,.4,light=dict(az=200,elev=62,strength=5.8,fill=.65),names=EN,land=dict(deco=0),water=False);R=D.east(n,crack=True,near=False);bounce(190,1.0,22);x=EX1-1.35;m=int(round(n/24*1.25));stairs_walk('girl',x-.15,20,m,n,R);z0=R-D.EF;y=EY1-.1-24*.34;zg=R-25*D.EF/30
    wx,wy=D.EWELL;D.dust((x-3,166,z0-2),1,n+20,8,1.,6,a=.07,drift=(1.2,0));st=B.stones(4,8,D.rockm(),.5);r=random.Random(5);[inst(st[i%4],(x-r.uniform(-1.2,5),EY1-11.6-r.uniform(0,3),z0),i*40,r.uniform(.12,.4)) for i in range(20)]
    c=cam(34);B.move(c,[(0,(x-1.9,EY1-12.6,z0+2.3),(x-.25,EY1-6.8,z0+2.75)),(1,(x-1.8,EY1-12.7,z0+2.0),(x-.3,EY1-7.6,z0+2.0))],1,n)
def s32(n):
    world(n,EXC,150,8,.4,light=dict(az=208,elev=62,strength=5.6,fill=.8),names=EN,land=dict(deco=0),water=False);R=D.east(n,crack=True);bounce(195,1.4,26);wx,wy=D.EWELL;zb=R-D.ED;zw=zb+.03;m=D.tankwater('wellw',2.2,sky_='#7fc4bc');D.run(m,n,1.3);B.mesh('mw',*B.lathe(wx,wy,[(1.32,zw),(.01,zw)],40),m);x=wx;y=wy+1.62;D.rbox(x,y+.12,zb-.4,1.7,.62,.52,4,.015,D.rockm(),'sill');zz=zb+.12
    _,pos,a,b=dipat(n,x,y,zz,zw,'girl',0,.92,-.12,(.1,-2.,1.15));l=pos(n)[0];D.spray((x,y-.45,zw+.03),n,.008,28,(0,-.2,1.1),.7,int(n*.35),3,life=9,every=5);c=cam(36,5);B.move(c,[(0,(x-.95,y-3.1,zz+1.35),(x,y-.35,zz+.26)),(1,(x-.6,y-2.6,zz+1.25),(x,y-.2,zz+.38))],1,n)
def s33(n):
    world(n,314,-150,20,.5,light=dict(az=214,elev=44),links=D.LINKS,lv=.98,land=dict(deco=.4));r=random.Random(4)
    for i,(y,s) in enumerate(((-57,1),(28,-1),(113,1),(-58.5,1))):x=300+i*5;carrier(('wom1','wom2','wom3','wom4')[i],[(x,y,h(314,y)+1.1 if 0 else rim(('W5','W4','W3','W5')[i])+.03),(x+s*n/24,y,rim(('W5','W4','W3','W5')[i])+.03)],n)
    H.crowd(12,D.FOLK,[(x,y,z) for x,y,z in [(281.5,-120+i*18,rim('W5')+.03 if -120+i*18<-60 else 0) for i in range(4)]+[(346.5,-128+i*14,rim('W5')+.03) for i in range(4)]],['stand','talk'],5,1,n);c=cam(23);B.move(c,[(0,(316,-160,15.5),(311,0,4)),(1,(309,-118,13.5),(306,40,6))],1,n,lambda k:k)
def s34(n):
    plan(n,light=dict(az=208,elev=48));o=D.pool();D.run(B._M['poolw'],n,2.);C=B.col('pools');f0,f1=3,at('s34',93.4);r=random.Random(2)
    for j in range(10):
        for i in range(10):
            q=bpy.data.objects.new('pl',o.data);q.location=(-112+i*31.,-560-j*57.,D.SALT+2.3);C.objects.link(q);g=int(f0+(f1-f0)*(i*.35+j)/12.5)
            for f,s in((1,.001),(g,.001),(g+5,1.06),(g+8,1.)):q.scale=(s,)*3;q.keyframe_insert('scale',frame=f)
    c=cam(22);B.move(c,[(0,(20,-900,190),(40,-300,-20)),(1,(28,-1370,470),(28,-560,-30))],1,n)
def s35n(n):
    world(n,20,46,20,.3,light=dict(az=140,elev=40),water=False);su=bpy.data.objects['sun'];d=1
    for j in range(d*8+1):
        u=j/8;f=1+int(j/(d*8)*(n-1));a=math.radians(118+165*u);e=math.radians(20+38*math.sin(math.pi*u));su.rotation_euler=V((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))).to_track_quat('Z','Y').to_euler();su.keyframe_insert('rotation_euler',frame=f);su.data.energy=4.4+1.4*math.sin(math.pi*u);su.data.keyframe_insert('energy',frame=f)
    D.oxcart([(13,68),(11,40)],n,1.6,'pots');D.oxcart([(-6,34),(20,52)],n,1.6,'goods',3,'man5',('#b9804f','#e9dcc8'));r=random.Random(7);H.crowd(46,D.FOLK,[(lambda e,q:[(8+q,84,h(8,84)),(8+q,53,h(8,52)),(e,34+abs(q)*2,h(e,36))])(r.uniform(-6,30),r.uniform(-2.6,2.6))[::(1 if i%2 else -1)] for i in range(46)],['carry','walk'],3,1,n);[awning(x,y,i%4,1) for i,(x,y) in enumerate(((-6,62),(-7,68),(24,64)))]
    z=h(12,30);c=cam(26);B.move(c,[(0,(19,24,z+4.6),(8,84,z+4.0)),(1,(15,30,z+3.9),(8,84,z+6.0))],1,n)
def s36(n):
    x0,y=30.,40.;D.STAGE.append(lambda x,yy,z:np.where(D.inr(x,yy,(x0-12,x0+22,y-14,y+6)),h0,z));h0=float(D.fall(x0,y));D.bronze();D.day(az=214,elev=48);D.land(x0+4,y-4,17,.2);D.city(True);z=h0
    split=4.2;D.ashlar((x0-9,y),(x0+split,y),z-.1,lambda u:np.full_like(u,z+3.3),.95,.33,.5,3,D.ashm(),lambda u,q:(u>11.6)&(np.sin(q*7.3)+u*1.3>16.6),rough=.018);old=D.ashm('ashp',('#8f6238','#b98b55','#d8b27c'));r=random.Random(8);st=B.stones(9,12,D.masonry('rubm',('#8f6238','#b98b55','#d8b27c'),4.,4.,.01),.5);B.mesh('core',*B.box(x0+split+5.4,y+.45,z-.2,12.4,.7,2.75,.96),B.plain('mudcore','#96673e',.95,bump=1.2,scale=5));u=x0+split+.1;k=0
    zz=z
    for row in range(9):
        u=x0+split-.3+r.uniform(0,.3);hh=.30+.05*r.random()
        while u<x0+17:
            w=r.uniform(.26,.72);top=z+2.75-.5*max(0,math.sin((u-x0)*.6))
            if zz+hh*.6<top and not(row>2 and abs(u+w/2-(x0+7.7))<.42+.16*(row-2)):
                if r.random()<.22:D.rbox(u+w/2,y-.05,zz,w,.5,hh*.95,r.randint(0,99),.05,old,'reuse',r.uniform(-.10,.10))
                else:q=inst(st[r.randrange(9)],(u+w/2,y+r.uniform(-.10,.05),zz+hh/2),r.uniform(0,360));q.scale=(w*1.15,.62,hh*1.25)
            u+=w*.93
        zz+=hh
    X,Y=x0+7.25,y-.80;per=34;P=[]                               # a man fits field stones into the gap, one after another
    q=B.link(bpy.data.objects.new('fit',st[2].data));q.scale=(.46,.36,.34);L_=local(X,Y,z,140,1.);tz=z+1.16
    def sp(f):t=(f%per)/per;a=V((X+.10,y-1.30,z+.95));b=V((X+.35,y-.14,tz));u=S01((t-.12)/.34);return a.lerp(b,u)+V((0,-.10,.12))*math.sin(math.pi*u),t
    for f in range(1,n+1):
        l,t=sp(f);k=.001 if t<.03 else 1.;q.scale=(.46*k,.36*k,.34*k);q.location=l;q.rotation_euler=(.1,.2*(1-t),.3);[q.keyframe_insert(a,frame=f) for a in('location','scale','rotation_euler')]
    def fn(p,i,m,T_):
        l,t=sp(i+1);c=L_(l);e=V((.35,-.35,.80)) if 0 else V((c.x,c.y,c.z));w=S01((t-.72)/.12)*(1-S01((t-.93)/.07)) if 0 else 0;lean(p,8,.02);hold(p,(e.x,e.y-.02,e.z-.02),.20,0,.25);p.look(V((e.x,e.y-.4,e.z)),.7);p.face(0,0,0,0,-4)
    folk('man4',(X,Y,z),140,fn=fn,f=(1,n),height=1.);X2,Y2=x0+9.15,y-1.75;folk('old',(X2,Y2,z),-48,fn=lambda p,i,m,T_:(p.look(V((-1.5,-.9,1.45)),.6),reach(p,'R',(-.05,-.16,1.44),(.3,0,1),(.4,-.1,1),.5),p.face(0,0,-3,0,-7),p.add('head',H.Rz(5*math.sin(i*.16)))),f=(1,n))
    for i in range(26):inst(st[i%9],(x0+r.uniform(5,14),y-r.uniform(.7,2.2),z+.06),i*50).scale=(r.uniform(.15,.4),)*3
    D.dust((X,y-.6,z+1.2),1,n,10,.4,5,a=.08);c=cam(28);B.move(c,[(0,(x0-2.2,y-5.6,z+1.7),(x0-1.6,y,z+1.25)),(.38,(x0+1.8,y-5.4,z+1.7),(x0+3.4,y,z+1.2)),(1,(x0+7.0,y-4.9,z+1.65),(x0+8.05,y-.4,z+1.12))],1,n)
def s37(n):
    x,y=-20.,-330.;D.STAGE.append(lambda X,Y,z:np.where(D.inr(X,Y,(x-16,x+16,y-12,y+2.2)),z0-.0,z));z0=float(D.fall(x,y))-.4;D.bronze();D.day(az=214,elev=50);D.land(x,y,14,.15,land=None) if 0 else D.land(x,y,14,.15);D.city(False);z=z0;kq=D.K()
    lay=D.Sh('layers');p=lay.pos();a,b_,c_=lay.xyz(p);nn=lay.noise(p,.8,6,.6);g=lay.noise(p,9,5,.6);q=(c_+nn*.35)*1.;lay.set(Base_Color=lay.mix(g*.4,lay.ramp((q*1.35).fr(),(0.,'#8a5c34'),(.22,'#c79a62'),(.45,'#a9784a'),(.62,'#e2c596'),(.80,'#94653c'),(1.,'#c4935a')),'#d9b483'),Roughness=.95);lay.bump(g+nn,.7,.04);lm=lay.done();B.mesh('trench',*B.box(x,y+2.6,z-.3,30,1.6,2.3),lm);gm=B.plain('fine','#c79f6c',.95,bump=.6,scale=26)
    G=np.linspace(-1,1,110);U,Vv=np.meshgrid(G,G);r2=np.hypot(U,Vv);Z=.16*(1-D.S(r2,.35,1.))+.02*D.fb(U*4,Vv*4,o=4,s=3)-.03;X,Y=x+.05,y+.34;cx,cy=x-.02,y-.24;D.fastmesh('mound',np.stack([cx+U*.62,cy+Vv*.5,z+Z],-1).reshape(-1,3),D.gridf(110,110),gm);sh=B.plain('shellm','#f6ecda',.35);rg=D.K()
    for i in range(40):a,b=i*TAU_/40,(i+1)*TAU_/40;rg.add(B.tube((math.cos(a)*.040,math.sin(a)*.040,0),(math.cos(b)*.040,math.sin(b)*.040,0),.0075,n=10),sh)
    o=rg.build('bangle',True);o.location=(cx-.05,cy-.03,z+.128);o.rotation_euler=(.35,.18,0);cv=B.mesh('cover',*B.ball(cx-.05,cy-.03,z+.115,.085,.08,.042,n=24,m=12),gm,True)
    for f,k in((1,1.),(int(n*.62),.35),(n,.2)):cv.scale=(1,1,1);key(cv,f,(0,0,-.055*(1-k)))
    bd=[B.ball(cx+.07+.022*math.cos(i*.9),cy+.02+.03*math.sin(i*1.3),z+.140,.0085,n=10,m=7) for i in range(6)];B.join_mesh('beads',bd,B.plain('carn','#a5401f',.3),True);br=D.K();br.add(B.tube((0,0,.04),(0,0,.22),.011,.009,10),D.wood('wood1','#8a5d36'));br.add(B.box(0,0,.0,.052,.016,.055,1.0),B.plain('brist','#d8b888',.9,bump=1.,scale=80));br=br.build('brush',True);hh=1.;L_=local(X,Y,z,0,hh);tip=lambda f:V((cx-.05+.055*math.sin(f*.75),cy-.02+.012*math.cos(f*.5),z+.150+.006*abs(math.cos(f*.75))))
    dr=V((-.30,.42,.86)).normalized()
    for f in range(1,n+1):
        br.location=tip(f)-dr*.02;br.rotation_mode='QUATERNION';br.rotation_quaternion=dr.to_track_quat('Z','Y');br.keyframe_insert('location',frame=f);br.keyframe_insert('rotation_quaternion',frame=f)
    def fn(p,i,m,T_):
        kneel(p,50,.28,.10);g_=L_(tip(i+1)+dr*.14);Q=p.handq('R',V(dr),V((.7,-.6,-.2)));p.arm('R',p.gripwr('R',g_,Q),Q,V((-.8,.4,-.2)));p.curl('R',.85,thumb=.7);reach(p,'L',L_(V((cx+.27,cy+.10,z+.09))),(-.6,-.3,.3),(-.2,-1,-.2),.15);p.look(L_(V((cx-.05,cy-.25,z+.10))),.72);p.face(0,0,-10,0,2)
    folk('visitor_woman',(X,Y,z),0,2,fn=fn,f=(1,n),bag='#8a6a42',shirt='#e9dec6',shirt2='#e9dec6',height=1.);clearnear((cx,cy-.9),(cx-.3,cy-1.6),r=1.1);c=cam(48,4.);B.move(c,[(0,(cx-.42,cy-1.85,z+.86),(cx+.02,cy+.10,z+.38)),(1,(cx-.36,cy-1.62,z+.80),(cx-.01,cy+.06,z+.35))],1,n)
def s38n(n):
    f1=int(n*.86);world(n,0,-228,16,.2,light=dict(az=140,elev=40),lv=dict(N3=[(1,.90),(f1,.0),(n+1,-.02)],N1=0,N2=0,N4=0),land=dict(deco=.6));R=rim('N3');dp=RES['N3'][4];st=D.ghat('N3',4,12);fl=bpy.data.objects['floorN3'];fl.data.materials[0]=D.crackm();x0,x1,y0,y1,_=RES['N3'];s=D.masonry('tankst')
    for i in range(6):                                             # a pale line left on the stone for every old level
        z=R-.62-i*.62;f=1+(f1-1)*(.62*i+.15)/(dp*.95);b=B.mesh('ringl',[(x0-.0-.10-i*.27,y1-.02+.10+i*.27,z),(x1+.10+i*.27,y1+.08+i*.27,z)]+[(x1+.10+i*.27,y1+.06+i*.27,z+.09),(x0-.10-i*.27,y1+.06+i*.27,z+.09)],[(0,1,2,3)],B.plain('scale','#f6eddc',.8));b.location.y=-.05
    su=bpy.data.objects['sun'];d=2;ct=[]
    for j in range(d*8+1):
        u=(j%8)/8;f=1+int(j/(d*8)*(n-1));a=math.radians(112+150*u);e=math.radians(24+36*math.sin(math.pi*u));su.rotation_euler=V((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))).to_track_quat('Z','Y').to_euler();su.keyframe_insert('rotation_euler',frame=f);su.data.energy=4.6+1.6*math.sin(math.pi*u);su.data.keyframe_insert('energy',frame=f)
    ds=B.mesh('sundisc',*B.ball(0,0,0,115,n=36,m=22),B.plain('noairsun','#fff4d6',1,emit=6.),True);ds.visible_shadow=False
    for f in range(1,n+1):
        u=((f-1)/(n-1)*d)%1.;a=math.radians(-17+34*u);e=math.radians(5+15*math.sin(math.pi*u));ds.location=V((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)))*5000;ds.keyframe_insert('location',frame=f)
    P,w=D.potobj(.42,.17,False);y,z=st[2];P.location=(4.62,y-.05,z);folk('wom4',(3.75,y+.05,z),8,fn=lambda p,i,m,T_:(kneel(p,14,.25,.14),reach(p,'L',(.15,-.30,.30),(-.5,0,1),(-.6,-.6,0),.3),reach(p,'R',(-.10,-.18,.72 if 0 else .60),(.2,0,1),(.3,-.4,.8),.4),p.look(V((.1,-2,1.3)).lerp(V((-.1,-1.8,-.5)),S01((i-n*.12)/18)),.7),p.face(0,0,-4,0,-6)),f=(1,n))
    c=cam(30);B.move(c,[(0,(1.4,-255.5,R+2.7),(2.6,-240,R+1.0)),(1,(2.2,-253.0,R+2.0),(3.2,-240,R+.0))],1,n)
def s39(n):
    D.day(az=236,elev=38,strength=5.6);xs=np.linspace(-5200,5200,640);ys=np.linspace(-400,11000,700);X,Y=np.meshgrid(xs,ys);rx=lambda y:(620*np.sin(y*.00115+.6)+260*np.sin(y*.0031))*D.S(np.asarray(y,float),200,2200)+90*np.sin(np.asarray(y,float)*.004);e=D.mounts(X,Y);v=D.S(np.abs(X-rx(Y)),120+Y*.02,900+Y*.17);H_=2500*D.S(Y,3000,7600)*(.10+.90*v)*(e**1.6)*1.5+130*D.fb(X*.0016,Y*.0016,o=5,s=4)*D.S(Y,400,3000)*v+Y*.035*D.S(Y,1500,5000);H_=H_-12*(1-D.S(np.abs(X-rx(Y)),70,190))
    s=D.Sh('relief');p=s.pos();a,b,z=s.xyz(p);nz=s.xyz(s.g.outputs['Normal'])[2];n1=s.noise(p,.0022,9,.65);n2=s.noise(p,.02,7,.65);c=s.ramp(n1*.6+n2*.4,(.36,'#8d6238'),(.5,'#c39a62'),(.64,'#e6cda2'));c=s.mix(z.ss(260.,900.),c,s.ramp(n1*.5+n2*.5,(.36,'#5d4a55'),(.5,'#8a7580'),(.64,'#b8a4a4')));sl=s.val('sl',900.);sn=(z+(n1-.5)*900+(n2-.5)*500).ss(sl-80.,sl+140.)*(nz+(n2-.5)*.4).ss(.42,.60);c=s.mix(sn,c,'#fbf8fa');s.set(Base_Color=c,Roughness=.9);s.bump(n2+n1,.8,7.);D.fastmesh('rel',np.stack([X,Y,H_],-1).reshape(-1,3),D.gridf(640,700),s.done());keyval(B._M['relief'],'sl',[(1,650),(n,1500)])
    yy=np.linspace(8600,-380,520);zz=np.interp(yy,ys,H_[:,0]*0);from_=lambda x,y:float(H_[int(np.clip(np.searchsorted(ys,y),0,699)),int(np.clip(np.searchsorted(xs,x),0,639))]);zz=np.array([from_(rx(y),y) for y in yy]);zz=np.minimum.accumulate(zz)+9.;pts=[V((float(rx(y)),y,q)) for y,q in zip(yy,zz)];wm=D.flowmat('river',.012,.5,soft=40.,emit=.10);D.run(wm,n,420.)
    W=lambda k:[(150*k+10)*(.75+.35*math.sin(i*.09)) for i in range(520)];o=D.ribbon('river',pts,W(1.),wm,3.,7);q=D.ribbon('r2',pts,W(.02),wm,3.,7);co=np.empty(len(q.data.vertices)*3,np.float32);q.data.vertices.foreach_get('co',co);o.shape_key_add(name='Basis');k=o.shape_key_add(name='thin');k.data.foreach_set('co',co);bpy.data.objects.remove(q)
    for f,a_ in((1,0),(int(n*.12),0),(int(n*.88),1.),(n,1.)):k.value=a_;k.keyframe_insert('value',frame=f)
    bm=B.ground('riverbed',('#c9b28a','#e6d6b4','#f7eedb'),.02,.5,1.);D.ribbon('bed',pts,W(1.12),bm,1.2,7);gm=B.plain('bankg','#7f8a46',.95)
    r=random.Random(3);bu=D.bushes(4,'#6f7d3c');pt=[]
    for i in range(1500):y=r.uniform(-300,3800);x=float(rx(y))+r.choice((-1,1))*(95+abs(r.gauss(0,60)));pt.append((x,y,from_(x,y)-1))
    B.scatter(bu,pt,'bushes',26,60,3);D.AIR.update(D=11000);c=cam(27);x=float(rx(300));B.move(c,[(0,(x-150,-900,560),(140,3600,330)),(1,(x-40,-560,360),(120,3300,360))],1,n)
GX=14.5                                        # the north gate of the outer wall
def s40(n):
    world(n,GX,-345,20,.25,light=dict(az=205,elev=40,strength=5.),lv=0.,water=True,land=dict(deco=1.));y0=-318;z=h(GX,-340);D.oxcart([(GX+1.4,y0-3),(GX+.2,y0-30)],n,1.05,'goods',2,'man2');D.oxcart([(GX-.2,y0+13),(GX-.2,y0-16)],n,1.0,'pots',3,'man4',('#b9804f','#e9dcc8'));w=lambda k,x,y,v=1.,s=None,a='walk',**q:folk(k,P3(x,y),0,s,a,(1,n),kw=dict(path=[P3(x,y),P3(x-.15,y-v*n/24)]),**q)
    w('wom1',GX-1.6,y0-5.5,.95,None,'carry');w('girl',GX-2.4,y0-6.6,.9);w('man5',GX-3.0,y0-4.2,.95);w('old',GX+3.7,y0-7.2,.85);w('wom3',GX+4.4,y0-5.6,.9,None,'carry');w('boy',GX-1.0,y0-8.6,.9)
    for i,y in enumerate((y0-10,y0-4,y0+4)):D.dust((GX,y,z),1,n+20,14,1.1,5+i,a=.13,drift=(1.0,.2),rise=.7)
    clearnear((GX-3,y0-15),r=2.5);c=cam(36);B.move(c,[(0,(GX-2.6,y0-16.4,z+2.0),(GX+.6,y0,z+1.3)),(1,(GX-3.0,y0-18.6,z+1.9),(GX+.4,y0-2,z+1.1))],1,n)
def s41(n):
    x,y=-38,-392 if 0 else -352;D.bronze();x,y=-30.,-20.;D.day(az=214,elev=44);D.land(x,y,22,.25);z0_=h(x,y);D.CLEAR.append((x-14,x+15,y-14,y+12));D.city(False);D.dust((x+7,y+3,z0_),1,n+10,8,1.,9,a=.10,drift=(1.4,.2));[carrier(k,[(x+3.2+i*1.3,y+3.6-i*.4,h(x+3,y+3)),(x+3.2+i*1.3+n/24*.95,y+3.4-i*.4,h(x+5,y+3))],n) for i,k in enumerate(('wom3','man5'))];z=h(x,y)
    for i,(dx,dy,rz) in enumerate(((-3.0,4.2,14),(3.2,6.0,-18),(-7.6,11.,8),(9.,13.,-6))):o=D.roundhut(i+1);o.location=(x+dx,y+dy,h(x+dx,y+dy));o.rotation_euler=(0,0,math.radians(rz))
    a=(x+.1,y+1.2);D.dust((a[0],a[1]+2.2,z+.5),1,n+30,12,.22,4,'#d9d4dc',.16,(.25,.1),6.);fr=D.K();[fr.add(B.tube((a[0]+math.cos(i)*.32,a[1]+2.2+math.sin(i)*.32,z+.05),(a[0],a[1]+2.2,z+.22),.035,n=7),D.wood()) for i in range(7)];fr.build('fire');fl=B.mesh('flame',*B.lathe(a[0],a[1]+2.2,[(.05,z+.12),(.12,z+.25),(.07,z+.45),(.01,z+.62)],9),B.plain('rayfire','#ff9a35',1,emit=5),True)
    for f in range(1,n+1,2):key(fl,f,sc=(1,1,1+.03*math.sin(f*1.7)))
    folk('wom2',(x+1.15,y+3.3,z+.02),-38,fn=lambda p,i,m,T_:(kneel(p,20,.25,.14),reach(p,'R',(-.18+.05*math.sin(i*.35),-.46,.42+.05*math.cos(i*.35)),(.2,.2,1),(0,-1,-.2),.8),reach(p,'L',(.16,-.30,.46),(0,0,1),(0,-1,0),.4),p.look(V((-.3,-1.2,.4)),.7),p.face(0,0,-4,2,1)),f=(1,n));P,w=D.potobj(.34,.17,False);P.location=(a[0],a[1]+2.2,z+.24);folk('old',(x-1.3,y+3.1,z+.02),40,anim='sit',f=(1,n));folk('boy',P3(x+.3,y+.8),6,anim='walk',f=(1,n),kw=dict(path=[P3(x-1.2,y+.4),P3(x-1.2+n/24*.9,y+.2)]))
    c=cam(27);B.move(c,[(0,(x-.6,y-6.4,z+2.0),(x+.1,y+4,z+1.4)),(1,(x-.9,y-9.6,z+3.6),(x+.1,y+5,z+1.3))],1,n)
def gate(x,y,z,seed=2):
    """a gateway a cart can pass, with the ten signs over it"""
    st=D.ashm()
    for s in(-1,1):
        a=x+s*2.05;b=x+s*5.4;q=sorted((a,b));D.ashlar((q[0],y),(q[1],y),z-.2,z+5.3,.9,.33,.5,seed+s,st);D.ashlar(*(((a,y+4),(a,y)) if s<0 else ((a,y),(a,y+4))),z-.2,z+3.3,.8,.33,.4,seed+3+s,st);B.mesh('gc',*B.box((a+b)/2,y+2.4,z-.3,3.3,4.2,5.5),D.masonry())
    D.ashlar((x-2.1,y),(x+2.1,y),z+3.75,z+5.3,.9,.33,.5,seed+9,st);B.mesh('gl',*B.box(x,y+2.2,z+3.3,4.7,4.6,.45),D.wood('wood0'));B.mesh('gb',*B.box(x,y+2.4,z+3.75,4.4,4.2,1.5),D.masonry());B.mesh('gp',*B.box(x,y+2.2,z+5.3,11.2,4.8,.25),D.ashm('ashp'));s=D.signboard();s.location=(x,y-.10,z+4.50);return s
def s42(n):
    D.CLEAR.append((-10,26,60,140));x,y=8,72.;world(n,x,y-6,14,.18,light=dict(az=216,elev=44),water=False);z=h(x,y)+.03;s=gate(x,y,z);carrier('wom1',[(x-1.1,y+2.8,z),(x-1.25,y+2.8-n/24*1.0,z)],n);folk('man1',(x+.9,y+4,z),0,anim='walk',f=(1,n),kw=dict(path=[(x+.9,y+4.4,z),(x+.8,y+4.4-n/24*1.1,z)]));folk('boy',(x+1.7,y-1.7,z),165,anim='look_up' if 0 else 'stand',f=(1,n));folk('girl',(x-2.6,y-1.5,z),40,anim='talk',f=(1,n));D.dust((x,y-1,z),1,n,8,1.,4,a=.07,drift=(1.,0));c=cam(27);B.move(c,[(0,(x-1.3,y-8.6,z+1.5),(x-.1,y,z+3.2)),(1,(x-.8,y-5.8,z+2.0),(x,y,z+3.9))],1,n)
def s43(n):
    x,y=8.,64.;D.bronze();D.day(az=206,elev=38,strength=5.4);D.land(x,y,12,.12);D.CLEAR.append((-6,22,54,84));D.city(False);z=h(x,y);s=D.signboard(hide_board=False);bd=B._M['board'];al=B._n(bd.node_tree,'ShaderNodeValue');s.rotation_euler=(-math.radians(90-17),0,.05);s.location=(x,y,z+.17);dm=D.Sh('dustcov');p=dm.pos();a,b,c_=dm.xyz(p);n1=dm.noise(p,2.4,7,.65);k=dm.val('k',0.);cx=dm.val('cx',x-3.);dm.set(Base_Color=dm.ramp(n1,(.36,D.OCH[1]),(.62,D.OCH[2])),Roughness=.95,Alpha=(n1*1.0+(a-cx)*.9).ss(.62,.80)*.96);dm.bump(n1,.6,.02);dm=dm.done();g=np.linspace(-1,1,60);U,Vv=np.meshgrid(g*1.85,g*.40);o=D.fastmesh('dcov',np.stack([U,0*U-.030,Vv],-1).reshape(-1,3),D.gridf(60,60),dm);o.location=s.location;o.rotation_euler=s.rotation_euler;o.visible_shadow=False;f1=int(n*.62);keyval(dm,'cx',[(1,x-2.2),(f1,x+1.8),(n+1,x+2.4)])
    hx=lambda f:x-1.95+4.0*min(1,(f-1)/(f1-1))*.93;st=B.stones(5,9,D.ston(),.5);r=random.Random(6);[inst(st[i%5],(x+r.uniform(-3.2,3.2),y+r.choice((-1,1))*r.uniform(.62,1.6),z+.02),i*50,r.uniform(.08,.36)) for i in range(40)];kx=x+.35;X,Y=kx,y+1.10;L_=local(X,Y,z,0,1.)
    def fn(p,i,m,T_):
        f=i+1;kneel(p,44,.28,.10);u=.5+.5*math.sin(f*.42);e=S01((f-f1)/12);t=V((-.34+.62*u,-.62,.30));t=t.lerp(V((-.05,-.17,1.30-.35)),0);Q=p.handq('R',V((.55,-.3,.35)),V((.1,-1,-.35)));p.arm('R',L_(V((kx-.45+.95*u,y+.18,z+.33))),Q,V((-.8,.4,.2)));p.curl('R',.06,thumb=0,spread=2);reach(p,'L',(.30,-.44,.22),(-.4,-.3,.4),(.0,-1,-.3),.12);p.look(V((-.3+.6*u,-1.3,.15)).lerp(V((.05,-2.,1.0)),e),.75);p.face(0,0,-6*(1-e),2,5+4*e);p.add('head',H.Rz(7*e*math.sin((f-f1)*.35)))
    folk('visitor_man',(X,Y,z),0,4,fn=fn,f=(1,n),bag='#8a6a42',shirt='#dfe3e6',shirt2='#c9ced2',height=1.);D.dust((x,y+.2,z+.25),1,int(n*.7),26,.35,5,a=.14,drift=(.7,-.1),rise=.8)
    c=cam(33,9);B.move(c,[(0,(x-1.25,y-2.6,z+2.05),(x-1.05,y+.05,z+.30)),(.6,(x+.75,y-2.9,z+2.15),(x+.72,y+.1,z+.32)),(1,(x+.05,y-4.7,z+2.5),(x+.10,y+.35,z+.55))],1,n)
def s44(n):
    world(n,EXC,160,8,.4,light=dict(az=212,elev=50,strength=5.4,fill=.7),live=False,names=EN,lv=0.,land=dict(deco=0),water=False);R=D.east(n,old=True,crack=True,near=False);bounce(195,.9,24);yw=EY1;x=EXC+1.;z=R-D.EF+.02;D.rbox(x,yw-1.0,z-.4,3.4,1.9,.42,4,.03,D.rockm(),'ledge');v=1.0;X0=x+.9
    def fn(p,i,l,yaw):
        s=1 if math.cos(yaw)>0 else -1;f=i+1;t=V((0,0,0));a=yaw;c,q=math.cos(a),math.sin(a);W=V((l.x-.32,yw-.02,l.z+1.34+.03*math.sin(i*.3)))-V(l);w=V((W.x*c+W.y*q,-W.x*q+W.y*c,W.z))
        S_='R' if w.x<0 else 'L';e=-1 if S_=='R' else 1;Q=p.handq(S_,V((0,-.6,.6)),V((e*.55,-.35,.55)));p.arm(S_,w-Q@V((0,0,0))+V((-e*.10,0,-.10)),Q,V((e*.6,.3,-.8)));p.curl(S_,.05,thumb=0,spread=3);p.look(V((w.x*1.5,-1.0,1.35)),.75);p.face(0,0,0,3,6)
    p=D.H.person0('visitor_woman',1,height=1.,jeans='#4a4640',shirt='#7f2a22',shirt2='#e9dec6',bag='#8a6a42');p.root.location=(X0,yw-.62,z);walkfn(p,n,[(X0,yw-.60,z),(X0-v*n/24*.62,yw-.60,z)],fn);st=B.stones(4,8,D.ston(),.5);r=random.Random(5);[inst(st[i%4],(x+r.uniform(-4,4),yw-r.uniform(2.,4.),z+.02),i*40,r.uniform(.1,.4)) for i in range(26)]
    c=cam(35,5);B.move(c,[(0,(x-1.9,yw-3.7,z+1.55),(x+.4,yw-.3,z+1.28)),(1,(x-2.1,yw-3.2,z+1.5),(x-.42,yw-.3,z+1.26))],1,n)
def sweepsun(n,a0,a1,e0=24,e1=52,s=5.6):
    su=bpy.data.objects['sun']
    for f in range(1,n+1,2):u=f/n;a=math.radians(a0+(a1-a0)*u);e=math.radians(e0+(e1-e0)*u);su.rotation_euler=V((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))).to_track_quat('Z','Y').to_euler();su.keyframe_insert('rotation_euler',frame=f)
def s45(n):
    c0,t,nr=site('N',-490);world(n,c0.x,c0.y,22,.2,light=dict(az=200,elev=40),live=False,lv=0.,water=False);o,c,t,nr=D.dam('N',-490,40,2.9,9.,face=True);damface(c,t,nr,-13,13);st=B.stones(6,5,D.ston(),.5);r=random.Random(2)
    for i in range(60):p=c+nr*r.uniform(-9,9)+t*r.uniform(3.2,7.);inst(st[i%6],(p.x,p.y,h(p.x,p.y)),i*50,r.uniform(.15,.7))
    a=back(tuple(t[:2]),(0,0),0);sweepsun(n,a+60,a+22);D.dust(tuple(c+t*3),1,n+10,8,1.6,4,a=.09,drift=(1.4,.3));cc=c+t*11.5-nr*5.;tt=c+nr*1.2;C=cam(29);B.move(C,[(0,(cc.x,cc.y,c.z+.9),(tt.x,tt.y,c.z-1.0)),(1,tuple(cc-t*2.6+nr*.8)[:2]+(c.z+.7,),(tt.x,tt.y,c.z-1.0))],1,n)
def s46(n):
    world(n,EXC,160,8,.4,light=dict(az=205,elev=50,strength=5.4,fill=.65),live=False,names=EN,land=dict(deco=0),water=False);R=D.east(n,old=True,crack=True,near=False);bounce(195,.9,24);sweepsun(n,160,212,34,56);x=EX0+1.35;c=cam(26);D.dust((x+2,EY1-10,R-8),1,n+10,6,1.,4,a=.07,drift=(1.4,0));B.move(c,[(0,(x+5.4,EY1-17,R-6.0),(x+.9,EY1-3.5,R-4.3)),(1,(x+3.6,EY1-14.4,R-6.3),(x+.6,EY1-4,R-4.6))],1,n)
def s47(n):
    x,y=8.,112.;D.CLEAR.append((-10,30,92,136));D.STAGE.append(lambda X,Y,z:np.where(D.inr(X,Y,(x-1.7,x+1.7,y-14,y+16)),z-3.2,z));world(n,x,y,15,.2,light=dict(az=190,elev=52,strength=5.6,fill=.6),live=False,water=False,land=dict(deco=.6));sink(x-1.7,x+1.7,y-14,y+15.5);z=h(x+3,y);b=z-2.6;D.ashlar((x-.95,y-11),(x-.95,y+15),b,lambda u:z+.05-.5*np.clip(D.fb(u*.3,u*0+3,o=3,s=2),0,1),.8,.30,.5,3,D.ashm('ashp',('#8f6238','#b98b55','#d8b27c')));D.ashlar((x+.95,y+15),(x+.95,y-11),b,lambda u:z+.05-.5*np.clip(D.fb(u*.3,u*0+9,o=3,s=2),0,1),.8,.30,.5,4,D.ashm('ashp'))
    for s in(-1,1):B.mesh('tbk',*B.box(x+s*1.62,y+2,b-.3,.9,26,2.75),B.plain('mortar','#7d5230',.95))
    paved(x-.95,x+.95,y-11,y+15,b+.03,.75,4,None,D.ashm('ashp'));st=B.stones(5,6,D.ston(),.5);r=random.Random(7);[inst(st[i%5],(x+r.uniform(-.8,.8),y+r.uniform(-8,14),b+.05),i*50,r.uniform(.08,.34)) for i in range(34)]
    for i,yy in enumerate((y+2.6,y+3.7,y+4.8,y+8.6,y+9.7)):D.rbox(x,yy,z-.05,3.0,1.0,.34,i+3,.03,D.ashm('ashp'),'capst')
    folk('visitor_man',(x+.1,y+7.,b+.05),0,4,'walk',(1,n),shirt='#dfe3e6',shirt2='#c9ced2',bag='#8a6a42',kw=dict(path=[(x+.1,y+7.2,b+.05),(x+.05,y+7.2-n/24*1.1,b+.05)]));sweepsun(n,214,186,56,64);bounce(190,1.,24);c=cam(26);B.move(c,[(0,(x-.25,y-6.0,b+2.3),(x+.05,y+5,b+1.35)),(1,(x-.2,y-3.8,b+2.1),(x+.05,y+6,b+1.3))],1,n)
def s48(n):
    x,y=14.,112.;D.CLEAR.append((-9,38,90,132));world(n,x,y,14,.2,light=dict(az=212,elev=50),live=False,water=False);z=h(x,y)+.05;D.STAGE.append(lambda X,Y,q:np.where(np.hypot(X-x,Y-y)<2.3,q-9,q))
    for o in bpy.data.objects:
        if o.name.startswith('land'):
            co=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',co);v=co.reshape(-1,3);v[:,2]-=9*(np.hypot(v[:,0]-x,v[:,1]-y)<2.35);o.data.vertices.foreach_set('co',co);o.data.update()
    sink(x-2.6,x+2.6,y-2.6,y+2.6,12.);m=D.ashm('ashp',('#8f6238','#b98b55','#d8b27c'));D.ringwall(x,y,2.05,z-8,z+.42,m,seed=3,dep=.5);D.ringwall(x,y,2.55,z-.6,z+.16,m,seed=8,dep=.5);D.ringwall(x,y,2.9,z-.6,z+.05,m,seed=9,dep=.6);wm=D.tankwater('wellw',2.,sky_='#7fc4bc');D.run(wm,n,1.);B.mesh('mw',*B.lathe(x,y,[(2.04,z-5.2),(.01,z-5.2)],40),wm);sweepsun(n,165,205,46,66);st=B.stones(5,6,D.ston(),.5);r=random.Random(7);[inst(st[i%5],(x+math.cos(i)*r.uniform(3.6,7),y+math.sin(i)*r.uniform(3.6,7),z),i*50,r.uniform(.1,.4)) for i in range(30)];D.dust((x+2,y+3,z),1,n+10,6,1.,4,a=.08,drift=(1.4,0));c=cam(26);B.move(c,[(0,(x-2.4,y-6.6,z+6.0),(x+.1,y+.3,z-.9)),(1,(x-1.2,y-3.6,z+6.0),(x,y+.2,z-2.2))],1,n)
def finale(n,lv,**k):
    return world(n,250,-250,20,.6,'storm',light=k,links=(),lv=lv,rain=.0,land=dict(deco=.3))
def s49(n):
    r=finale(n,.98,az=216,elev=40,strength=3.4,gap=.25,fill=1.,speed=.05,glow='#ffcf8e');D.skykey('gap',[(1,.18),(int(n*.35),.26),(n,.66)]);su=r['sun'].data
    for f,e in((1,1.6),(int(n*.35),2.0),(n,5.8)):su.energy=e;su.keyframe_insert('energy',frame=f)
    keyval(B._M['tank'],'rain',[(1,1.),(n,.35)]);D.run(B._M['tank'],n,2.);[D.spill(a,b,n,w=3.4) for a,b in D.LINKS];D.keyval(B._M['land'],'wet',[(1,.9),(n+1,.9)]);D.curtain([(-160,60),(60,330),(-300,250),(300,420)],-6,n,240,260,2,.42);C0,C1=(332,-218,42),(323,-184,35);D.rain(322,-190,20,12,([(332,-218),(323,-184),(328,-201)],4.),n,2600,30,13,.009,1.0,seed=3)
    x=RES['N4'];H.crowd(16,D.FOLK,[(110+i*9,-237+.8*(i%2),rim('N4')+.03) for i in range(12)]+[(281,-130+i*13,rim('W5')+.03) for i in range(4)],['look_up','talk','stand'],5,1,n,(330,-400,0));c=cam(25);B.move(c,[(0,C0,(262,20,-14)),(1,C1,(250,60,-10))],1,n)
def s50(n):
    ks=[(1,.90),(int(n*.12),.90),(int(n*.70),.0),(n+1,-.02)];r=finale(n,{k:ks for k in D.ORDER},az=216,elev=40,strength=5.8,gap=.66,fill=.9,speed=.30,glow='#ffdcae');D.skykey('gap',[(1,.66),(n,1.55)]);D.keyval(B._M['land'],'wet',[(1,.8),(int(n*.5),.0),(n+1,0)]);AIRK=D.AIR.update(D=6000,col='#d9cfdc',e=.95);D.dust((250,-200,4),int(n*.3),n+20,16,14,5,a=.07,drift=(12,2),rise=.4);c=cam(25);B.move(c,[(0,(323,-184,35),(250,60,-10)),(1,(318,-172,37),(256,50,-16))],1,n)
def s51(n):
    x,y=30.,64.;world(n,x,y+2,14,.18,light=dict(az=222,elev=34,strength=5.2),lv=0.,water=False);z=h(x,y);D.ashlar((x+.2,y+.55),(x+3.4,y+.55),z-.2,z+2.6,.7,.30,.45,4);m=D.ashm();sp=D.rbox(x+.02,y+.10,z+1.62,.30,1.1,.10,3,.006,m,'spout')
    for s in(-1,1):D.rbox(x+.02+s*.125,y+.10,z+1.70,.05,1.1,.075,4+s,.004,m,'spk')
    D.ashlar((x-.5,y+.62),(x+.2,y+.62),z-.2,z+1.62,.7,.30,.45,5) if 0 else None;v,f=B.lathe(0,0,[(max(.0008,.0262*math.sin(math.pi*q/36)*(.5-.5*math.cos(math.pi*q/36))**.62),.062-.0495*(1-math.cos(math.pi*q/36))) for q in range(37)],48);dm=D.Sh('lastdrop');l=dm.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.4;fc=D.N(dm.nt,l.outputs['Facing']);nz=dm.xyz(dm.node('ShaderNodeNewGeometry').outputs['Normal'])[2];dm.set(Base_Color=dm.mix(fc.ss(.45,1.),dm.ramp(nz*.5+.5,(0.,'#d9f0e6'),(.35,'#1f6f70'),(1.,'#04282f')),'#eafaf2'),Roughness=.02,Specular_IOR_Level=.8,Emission_Color='#2c8f8c',Emission_Strength=.06);dm=dm.done();d=B.mesh('ldrop',v,f,dm,True);X=V((x+.02,y-.455,z+1.62));f1=at('s51',130.2)
    for g in range(1,n+1):u=S01(g/f1);w=.05*math.sin(g*.55)*math.exp(-max(0,g-f1)*.06)*u;s=.55+.62*u;d.scale=(s*(1-w),s*(1-w),s*(1+w*1.4));d.location=X+V((0,0,-.034*s));d.keyframe_insert('scale',frame=g);d.keyframe_insert('location',frame=g)
    P,_=D.potobj(.40,.18,False);P.location=(x+.02,y-.46,z+.02);ck=D.crackm();B.mesh('crk',[(x-16,y-6,z+.03),(x+16,y-6,z+.03),(x+16,y+17,z+.03),(x-16,y+17,z+.03)],[(0,1,2,3)],ck);clearnear((x,y),r=9);X2,Y2=x-.40,y+2.1;folk('girl',P3(X2,Y2,.03),24,fn=lambda p,i,m_,T_:(p.look(V((.35,-1.4,1.62)),.75),p.face(0,0,3,2,8)),f=(1,n));c=cam(44,3.);B.move(c,[(0,(x-.62,y-2.6,z+1.62),(x-.22,y+.2,z+1.42)),(.62,(x-.44,y-2.05,z+1.56),(x-.12,y-.3,z+1.46)),(1,(x-.42,y-1.95,z+1.555),(x-.11,y-.3,z+1.47))],1,n)
if __name__=='__main__':
    a=B.args();mode=a[0]
    for s in a[1:]:
        t=time.time();B.reset(3);D.STAGE.clear();D.CLEAR.clear();n=N(s)
        try:
            globals()[s](n);D.air();B.setup(12,blur=mode!='still')
            if mode=='still':
                for i,k in enumerate((.15,.9)):t1=time.time();B.still(f'd-{s}-{i}',max(1,int(n*k)),40);print('FRAME',s,round(time.time()-t1,1),'s',flush=True)
            else:B.film(DIR+'/'+s,1,n)
            print('SHOT',s,n,'frames',round(time.time()-t,1),'s',flush=True)
        except Exception as e:
            import traceback;traceback.print_exc();print('FAILED',s,e,flush=True)
