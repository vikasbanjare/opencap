"""Jind Kaur leaves Chunar, April 1849: second film in the own style "the living shadow". python3 jindan_film.py -- draft|still|film <shot> ...   draft s05@12,30 = only those frames.
FIRST run studio3d/jindan_art.sh: it makes the shadow pictures (studio3d/chhaya_art_jindan/<shot>/0001.png ...). Without them a shot stops with a clear message.
Shot times are raw narration seconds (episodes/uttarpradesh-07-jindan/words.txt); the film runs at TEMPO. Cameras are built inside the shots.

CAMERA PLAN
shot  final s  size              height        direction     move                               place, light                         what changes (shadow in brackets)
s01   3.0      wide              eye           front         slow push in                       yard, purdah, April noon             two guards stand stiff (the queen gets up and walks off the cloth, over the stone)
s02   1.4      close             eye           from left     small arc                          same, at the pillar                  a guard's eyes follow (her hem passes behind him)
s03   3.9      medium two-shot   eye           right > left  half round                         same                                 he bows, listens, writes (a small puppet takes the empty cushion and answers)
s04   1.4      extreme close 1   eye           front         rack focus: fingers > eye          edge of the purdah                   four fingers hold the cloth (one painted eye turns to us)
s05   4.1      face CU > full    eye           left > front  PULL OUT, arc                      stone, barred window                 she lifts her face (the grey shadow gets colour and a crown)
s06   3.7      wide              low           front         TRACK right                        stone, shadow of bars                her hand on the wall (the boy runs, bars drop)
s07   3.1      EXTREME WIDE      low > high    over the river AERIAL rise                       fort, Ganga                          a boat crosses, a litter climbs the ramp
s08   2.8      BIRD'S EYE        above         straight down slow turn                          gate yard                            the litter comes in (the fort's teeth close)
s09   2.9      two-shot, divided eye           from left     dolly in across the cloth's edge   curtain seen from its edge           he turns his face away
s10   2.0      face CU 2         eye           front         push in                            purdah                               he looks down (her face is a hole of light)
s11   2.4      medium, lens long eye           left > right  track                              purdah                               he leans his ear, nods, writes (rings of a voice)
s12   3.2      wide              WORM'S EYE    front         dolly through the opening gate     gate, sun from behind                two men push the leaves, the water carrier comes in
s13   3.7      group             eye           right > left  TRUCK left                         stone wall                           a maid points (her shadow grows and hides the queen)
s14   3.3      extreme close 2>full hip > eye  front         PEDESTAL up, then pull reveal      stone wall                           thread, eyes, veil (THE picture: a seamstress whose shadow wears a crown)
s15   2.2      medium            eye           front         push in with a DUTCH tilt          stone wall                           his arm comes down (all colour leaves, only the arm stays)
s16   1.6      group             slightly low  all round     HALF CIRCLE                        stone wall                           three women talk (words wind round him like thread)
s17   2.7      full              HERO LOW      from left     low arc                            next gate                            a musket comes down (a painted gate falls)
s18   4.0      face CU 3 > wide  eye           front         long pull out, rack focus          late gold light                      he calls, the musket goes up (his shadow bows)
s19   2.4      extreme wide      high          along the wall CRANE up and back                 ramp, rock, Ganga, low sun           she walks out (with each step her shadow grows)
s20   3.8      medium > close    eye           front         DOLLY ZOOM                         purdah                               the pencil stops (the voice stops, only an eye moves)
s21   2.8      two-shot          eye           left > right  arc                                purdah                               the cloth puffs into his face (nose pinched, painted sneeze)
s22   1.6      wide              high          left > right  track, sinking                     night, lantern                       a guard walks his round (twelve diamonds)
s23   2.3      OVER THE SHOULDER eye           behind him    push into the room                 night, lantern                       the cloth is drawn: an empty cushion (a hole of light with her outline)
s24   3.0      full              water level   side          LONG TRACK beside the boat         river mist, sunrise                  the boat glides (on the sail the queen looks back)
s25   1.6      wide              eye           behind them   follow, drift                      green land, blue hills               they walk (on the mist a door opens in the mountains)
s26   2.7      extreme close 3   high          left > right  arc over the box                   table, daylight                      pearls run down, the lid closes
s27   3.5      two-shot          eye           all round     HALF CIRCLE                        1861, green lime wall                her hand finds his face (he steps over the line; pearls come home as birds)
s28   2.9      full              low           left > right  PAN REVEAL round a stone jamb      behind the purdah, half-light        she sews, looks up (the queen's veil slides off)
s29   3.1      close             sitting       front         push in                            same                                 bites the thread, touches her nose (four maids turn away)
s30   3.8      close > wide      low > eye     front         crane up and back                  yard, morning                        she looks up (the queen sets her crown on the maid's shadow)"""
import sys,os,math,random,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,jindan as J
from lib import V
from mathutils import Matrix,Quaternion
from jindan import *
TEMPO=1.08;FPS=24;DIR='kf-jindan'
T=[('s01',0),('s02',3.24),('s03',4.80),('s04',8.96),('s05',10.48),('s06',14.96),('s07',18.96),('s08',23.52),('s09',25.28),('s10',28.36),('s11',30.48),('s12',33.04),('s13',36.48),('s14',40.48),('s15',44.00),('s16',46.40),('s17',48.16),('s18',51.12),('s19',55.44),('s20',58.04),('s21',62.16),('s22',65.20),('s23',67.08),('s24',69.52),('s25',72.80),('s26',74.56),('s27',77.44),('s28',81.20),('s29',84.32),('s30',87.68),('end',91.75)]
F={a:(round(t/TEMPO*FPS),round(T[i+1][1]/TEMPO*FPS)) for i,(a,t) in enumerate(T[:-1])}
frames=lambda s:F[s][1]-F[s][0]
sec=lambda i:(i-1)/24.                                           # seconds since the start of the shot, the same clock as draw(t) in jindan.html
def glide(u):s=u*u*u*(u*(6*u-15)+10);return .18*u+.82*s
def shoot(n,fn,w=2.5,fstop=None,focus=None,near=.03,e=glide):
    """fn(u 0..1, i) -> position, target, lens[, roll in degrees]. focus(i) -> world point that is sharp"""
    A=np.array([[*q[0],*q[1],q[2],q[3] if len(q)>3 else 0.] for q in(fn(e((i-1)/(n-1)),i) for i in range(1,n+1))],float);R=int(w*3);k=np.exp(-.5*(np.arange(-R,R+1)/w)**2);k/=k.sum();P=np.pad(A,((R,R),(0,0)),'edge');A=np.stack([np.convolve(P[:,j],k,'valid') for j in range(8)],1);c=B.cam(30,fstop);c.data.clip_end=9000;c.data.clip_start=near
    for i in range(1,n+1):
        a=A[i-1];B.look(c,a[:3],a[3:6],math.radians(a[7]));c.data.lens=a[6];[c.keyframe_insert(q,frame=i) for q in('location','rotation_quaternion')];c.data.keyframe_insert('lens',frame=i)
        if fstop:c.data.dof.focus_distance=(V(focus(i) if focus else a[3:6])-V(a[:3])).length;c.data.dof.keyframe_insert('focus_distance',frame=i)
    return c
mx=lambda a,b,u:V(a).lerp(V(b),u)
def orb(c,az,el,r):a,e=math.radians(az),math.radians(el);return V(c)+V((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*r       # az 0 = from -y, 90 = from +x
def way(t,K_):
    """position at second t on a path [(second, point), ...]: starts and lands softly"""
    if t<=K_[0][0]:return V(K_[0][1])
    for (a,p),(b,q) in zip(K_,K_[1:]):
        if t<=b:return V(p).lerp(V(q),S01((t-a)/(b-a)))
    return V(K_[-1][1])
k2=lambda p,k:tuple(q*k for q in J.PLAY[p])
ks=lambda n,f,st=1:[(i,f(sec(i))) for i in range(1,n+1,st)]
def say(p,t,a=1.,v=14.):p.q['jaw']=Rx(a*(3.2+3.2*math.sin(t*v)+1.5*math.sin(t*v*1.7)))
def breathe(p,t,ph=0.,a=1.):p.add('chest',Rx(-1.1*a*math.sin(t*2.2+ph)));p.add('spine',Rx(.6*a*math.sin(t*2.2+ph)))
def face(x,y,z,e=9.,dx=0.):M.area((x+dx,y-1.5,z+.25),(x,y,z),(1.2,1.2),e,(1,.93,.84))          # soft light for a face under a cap or a veil
def guard(kind,x,y,rz,n,fn=None,mus=True,**k):
    """a sentry at attention: heels together, musket upright at his right side with the hand round the barrel"""
    def f(p,i,L):
        t=sec(i+1);breathe(p,t,x,.7)
        if mus:fist(p,'R',V((-.285,-.115,.93)),.80,(0,0,1),(.65,-.75,0),(-.9,.5,-.4))
        else:p.hang('R',5,2,8,.3)
        p.hang('L',4,2,8,.3);p.face(0,0,0)
        if fn:fn(p,t,L)
    P=man(kind,x,y,0,rz,n,f,amt=.15)
    if mus:m=give(P,musket());m.location=(-.290*P.h,-.150*P.h,0)
    return P
def seat(kind,x,y,rz,n,fn,z=0.,ln=6,sm=(.1,.2),low=0.,mood='smile',cz=.125,lc=None):
    """a woman on the ground. fn(p,t,L): t seconds, L world point -> her space"""
    def g(p,i,L):crossleg(p,ln+.5*math.sin(i*.07),cz);fn(p,sec(i+1),L)
    P=woman(kind+'f',x,y,z,rz,n,g,low=low);wlap(P,ln,cz,lc or M.LOOKS[kind][1]['skirt_'] if 0 else lc);expr(P,[(1,sm[0]),(n,sm[1])],mood);return P
def knee(p,S_,out=.31,fw=-.27,z=.265):x=1 if S_=='L' else -1;palm(p,S_,V((x*out,fw,z)),(x*.25,-1,-.30))
def carryb(P,p,i,b,S_='L',g=(.225,-.14,.80),sw=0.):
    """the bundle hangs from the closed hand"""
    x=1 if S_=='L' else -1;g=V((abs(g[0])*x,g[1],g[2]));fist(p,S_,g,.86,(0,-1,.1),(0,-.1,-1),(x*.8,.5,-.6));put(P,b,i,g+V((0,0,-.030)),(sw,0,.2))
def court(n,play=None,ox=-4.,oz=0.,size=None,lk={},light=glare,tr=True,pur={},**k):
    """the yard before the queen's rooms: the purdah in the middle, the play runs over cloth and stone"""
    light(**lk);pavilion(n,play,ox,oz,size,**k);o=purdah(play,n,ox=ox,oz=oz,size=size,noband=bool(play),**pur)
    swall(n,None,-26,26,9.5,y=17.,cols=HONEYD,name='bk',st=.5)
    if tr:trees([(-4.6,9,0,1.),(5.2,11,0,1.2),(-9,13,0,1.3),(9,8,0,.9)],n)
    return o
# ================= the hook =================
def s01(n):
    court(n,'s01',lk=dict(elev=50,az=222));
    def lk(d):return lambda p,t,L:(p.look(V((.25*d,-3,1.62)),.5),p.face(0,0,0,0,0))
    guard('g1',-1.62,-.72,10,n,lk(1));guard('g2',1.55,-.72,-10,n,lk(-1));C.birds(n,(6,40,16),4,v=(-3,1,.3),s=.7)
    shoot(n,lambda u,i:(mx((-.22,-7.2,1.50),(.08,-6.75,1.64),u),mx((0,0,1.20),(.06,0,1.36),u),30.5))
def s02(n):
    court(n,'s02',lk=dict(elev=50,az=222))
    def fn(p,t,L):
        k=S01((t-.30)/.25)*(1-S01((t-.95)/.25));p.look(V((-.10,-3,1.60)),.5);p.face(0,26*k,3*k,0,7*k)
    P=guard('g1',1.12,-1.02,-16,n,fn);expr(P,[(1,0),(8,0),(18,.5),(n,.7)],'worry');shoot(n,lambda u,i:(mx((.78,-3.55,1.66),(1.02,-3.50,1.60),u),mx((1.56,0,1.64),(1.56,0,1.64),u),34.5),fstop=7.,focus=lambda i:(1.12,-1.1,1.62))
def officer(x,y,rz,n,fn,mood=None,note=True,**k):
    """the officer with his pocket book in the left hand and a pencil in the right. fn(p,t,L) -> place of the pencil's point on the page (0..1, 0..1), or None: pencil held up"""
    it={}
    def f(p,i,L):
        t=sec(i+1);breathe(p,t,1.);lean(p,2);P=p.P;r=fn(p,t,L) or {};g=V(r.get('book',(.10,-.345,1.13)));Q=p.handq('L',V((-.35,-.45,.55)),V((-.75,-.55,-.10)));p.arm('L',g+V((.055,.055,-.045)),Q,V((.8,.4,-.7)));p.curl('L',.30,thumb=.25)
        if 'nb' in it:put(P,it['nb'],i,g,(.55,0,0))
        w=r.get('pen')
        if w is None:h=V(r.get('hand',(-.16,-.33,1.22)))
        else:h=g+V((-.060+.105*w[0],-.012-.02*w[1],.060-.045*w[1]))
        pinch(p,'R',h+V((.0,.0,.030)),(.55,.1,.75),(.45,-.55,-.55),c=.42)
        if 'pc' in it:a,b=grips(p,'R');q=(a+b)*.5;d=(q-h).normalized() if (q-h).length>.005 else V((0,.3,1));d=(V((-.35,.25,.85))).normalized();put(P,it['pc'],i,q-d*.036,d.to_track_quat('Z','Y'))
    pr=person('off')                                            # the things must exist before the pose is keyed
    pr.root.location=(x,y,0);pr.root.rotation_euler=(0,0,math.radians(rz));bpy.context.view_layer.update();it['nb']=give(pr,notebook());it['pc']=give(pr,pencil());L=local(x,y,0,rz,pr.h);act(pr,1,n,lambda p,i,m,T_:f(p,i,L),.2);return pr
def s03(n):
    court(n,'s03',lk=dict(elev=50,az=226))
    def fn(p,t,L):
        b=S01((t-.9)/.35)*(1-S01((t-1.6)/.35));p.add('spine',Rx(15*b));w=S01((t-2.3)/.25);p.look(L(V((-.25,0,1.05))).lerp(V((.10,-.40,1.10)),w*.8),.8);p.face(0,0,0,0,5*(1-w)+3*b);q=(t-2.3)*1.3;return dict(pen=((q%1.),.25*int(max(0,q))%1.)) if w>.5 else {}
    P=officer(1.08,-1.25,-62,n,fn);expr(P,[(1,0),(40,.3),(n,.8)]);face(.9,-1.6,1.6,5.,-.6)
    shoot(n,lambda u,i:(mx((1.10,-5.9,1.72),(-.30,-5.0,1.45),u),mx((.10,0,1.10),(.22,0,1.16),u),30))
def s04(n):
    """four fingertips hold the cloth shut; beside them one painted eye"""
    glare(elev=46,az=216);pavilion(n,'s04',.16,.20,w=5.4);tg=([2.00,1.40,.030],[(1,.35),(10,1.),(n,.8)]);purdah('s04',n,ox=.16,oz=.20,noband=True,tug=tg,wind=.5)
    def fn(p,i,L):
        t=sec(i+1);k=S01((t-.1)/.25);g=V((2.062-.014*k,-.002,1.40));o=V((2.31,.24,0));Q=p.handq('L',L(o+V((0,.12,1))),L(o+V((-1.,.10,-.05))));p.arm('L',p.gripwr('L',L(g),Q),Q,V((.9,-.1,-.6)));p.curl('L',.16+.05*k,thumb=.30,spread=2);p.hang('R');p.look(V((0,-2,1.3)),.5)
    P=woman('maid',2.31,.24,0,20,n,fn);fine(P);shoot(n,lambda u,i:(mx((1.86,-2.35,1.50),(1.66,-2.10,1.58),u),mx((1.68,0,1.54),(1.66,0,1.60),u),35),fstop=5.,focus=lambda i:mx((2.0,-.03,1.42),(1.5,0,1.7),S01((sec(i)-.25)/.35)),near=.02)
# ================= who she is =================
def s05(n):
    glare(elev=44,az=224,rot=.8);swall(n,'s05',-7,7,5.2,-2.02,.05,0,HONEY,holes=[(-1.78,-.86,1.12,2.42)],name='cw',depth=.5);floor_(n);k=K();ir=PL('ironj','#3a3430',.5,.6,bump=.4,scale=30)
    for i in range(5):k.add(B.tube((-1.78+.92*(i+.5)/5,.14,1.10),(-1.78+.92*(i+.5)/5,.14,2.44),.016,n=10),ir)
    for z in(1.5,2.04):k.add(B.box(-1.32,.14,z,.94,.030,.035),ir)
    k.build('bars');water(n,-28,y0=60,nm='gangam');hillsfar(1400,90,2);trees_far(n,300,-300,300,60,z=-26,s=(14,26))
    def fn(p,i,L):
        t=sec(i+1);breathe(p,t);k=S01((t-.35)/.9);p.hang('L',7,3,16);q=V((-.20,-.20,1.02)).lerp(V((-.10,-.235,1.20)),0);palm(p,'R',V((-.03,-.215,.985)),(.9,-.25,-.1),False,.25);palm(p,'L',V((.04,-.235,1.00)),(-.9,-.25,-.1),False,.25);p.look(L(V((-1.6,1.5,1.9))).lerp(V((.05,-3,1.50)),k),.85);p.face(.12*max(0,1-abs(t-2.9)*8)+.02,0,0)
    P=woman('rani',-.66,-1.35,0,8,n,fn);face(-.66,-1.5,1.55,7.,.5);expr(P,[(1,0),(n,.35)]);shoot(n,lambda u,i:(mx((-1.15,-3.05,1.60),(.35,-5.3,1.45),u),mx((-.50,-1.35,1.52),(-.18,-.5,1.56),u),mx((38,0,0),(31,0,0),u)[0]),fstop=8.,e=lambda k:S01(k/.80)*.9+.1*k)
def s06(n):
    glare(elev=46,az=216,rot=.8);swall(n,'s06',-7,7,5.4,-2.78,1.00,0,HONEY,name='cw',depth=.5);floor_(n,cols=('#a9805a','#c9a474','#e0c296'));lx=.02
    def fn(p,t,L):
        k=S01((t-1.2)/.6);d=S01((t-2.0)/.35);knee(p,'L');g=L(V((lx,-.030,1.02)));palm(p,'R',V((-.28,-.30,.30)).lerp(g,k),V((.1,-1,-.3)).lerp(L(V((lx,1,2.2)))-L(V((lx,0,1.02))),k),False,.10);p.look(L(V((-.9,0,1.75))),.9);p.face(.10*d,0,-4*d)
    P=seat('rani',.34,-.72,-104,n,fn,sm=(.3,0.));expr(P,[(1,0),(40,0),(54,.55),(n,.6)],'worry')
    k=K();ir=PL('ironj','#3a3430',.5,.6,bump=.4,scale=30)
    for i in range(6):k.add(B.tube((-3.2+i*.55,-2.9,-.2),(-3.2+i*.55,-2.9,4.6),.030,n=8),ir)
    o=k.build('barsh');o.visible_camera=False
    shoot(n,lambda u,i:(mx((-1.35,-5.4,1.25),(.30,-5.1,1.50),u),mx((-.30,0,1.90),(.02,0,1.96),u),31.5))
# ================= the place =================
def s07(n):
    glare(elev=34,az=236,strength=5.2,fill=.60,rot=.1,D_=6500);h0=fort(n);water(n,0,2600,-2200,5000);bk=B.ground('bank',('#8a9254','#b7b376','#dccf98'),.012,.4,.6);X,Y=np.meshgrid(np.linspace(-2400,2400,90),np.linspace(560,4200,60));fastmesh('plain',np.stack([X,Y,2+5*fb(X*.004,Y*.004,o=3,s=3)],-1).reshape(-1,3),gridf(90,60),bk,True);trees_far(n,760,-900,1100,160,z=4,s=(9,18));trees_far(n,1300,-1500,1500,160,5,(14,26),4);hillsfar(4300,210,5,('#8fa9a8','#a9bdb4','#c4cfbf'),w=9000);r=random.Random(4)
    trees_far(n,24,-330,120,46,9,(6,11),1.5);trees_far(n,-6,300,500,26,8,(6,11),1.)
    for x,y,rz,s_ in((-120,-210,.25,6),(70,-320,-.15,7),(248,-122,2.9,5),(-330,-380,.2,7)):
        o=rboat(1.);o.scale=(s_*.8,)*3;v=purdah(None,n,w=3.2,hh=3.4,at=(0,0,1.0),folds=0,noband=True,name='sl%d'%x,rod=False,nx=40,wind=3.,cols=('#e0cfa6','#f0e2c0','#fbf2da'));v.parent=o
        for f in(1,n+1):key(o,f,loc=(x+3.4*(f-1)/24*math.cos(rz),y+3.4*(f-1)/24*math.sin(rz),.0),rot=(0,0,rz))
        D.linear(o)
    # the litter and its guards on the ramp, near the gate
    g=lambda s_:V((395-s_,21+(395-s_-150)*.10,h0*1.085*(1-np.clip((395-s_-160)/235,0,1))+5))
    R=dooly(n,None);R.scale=(3.2,)*3
    for f in(1,n+1):p_=g(118+9*(f-1)/24);key(R,f,loc=p_,rot=(0,.19,math.pi+.1))
    D.linear(R);C.birds(n,(40,-120,110),6,v=(6,2,.3),s=2.6);shoot(n,lambda u,i:(mx((330,-190,10),(262,-262,70),u),mx((214,60,42),(196,60,24),u),29))
def s08(n):
    glare(elev=60,az=218);floor_(n,'s08',-7,-7,x0=-11,x1=11,y0=-12,y1=5.62,bw=1.3,bh=.9,peb=90);K_=[]
    swall(n,None,-12,12,4.2,y=5.6,cols=HONEYD,gates=((0,1.5,2.2,1.1),),name='gw',depth=1.6,st=.1);floor_(n,None,x0=-3,x1=3,y0=5.62,y1=9,name='fl2',peb=0);R=dooly(n,None);V_=.78;y=lambda t:-2.9+V_*t
    for f in range(1,n+2):t=sec(f);key(R,f,loc=(0,y(t),.016*math.sin(t*9)),rot=(0,0,math.pi/2))
    for i,(kd,yo,sx) in enumerate((('b1',2.02,.16),('b2',1.12,-.16),('b2',-1.12,.16),('b1',-2.02,-.16))):
        P=person(kd)
        def fn(p,i_,sx=sx):
            s_='L' if sx<0 else 'R';x=1 if s_=='L' else -1;fist(p,s_,V((x*.10,-.10,1.40)),.7,(0,-1,0),(-x*.3,.1,1),(x*.9,-.2,-.5))
        walk(P,n,[(sx*1.7,y(0)+yo,0),(sx*1.7,y(n/24)+yo,0)],fn)
    for x,yy,rz in((-2.25,4.2,0),(2.25,4.2,0)):guard(('g1','g2','g3','sen')[int(abs(x*7+yy))%4],x,yy,rz,n,lambda p,t,L:p.look(V((0,-3,1.2)),.5))
    P=person('hav');walk(P,n,[(1.25,y(0)-.1,0),(1.25,y(n/24)-.1,0)]);shoot(n,lambda u,i:(V((.0,-.15+.3*u,13.2-1.4*u)),V((0,-.14+.3*u,0)),33,-6+12*u))
# ================= the gap in the guard =================
def s09(n):
    """the curtain seen from its edge: on the left he, on the right she"""
    glare(elev=52,az=222,rot=.5);swall(n,None,-7,7,5.2,y=1.7,cols=HONEY,gates=((-1.55,.62,1.75,.75),),name='cw',depth=.7);floor_(n,x0=-8,x1=8,y1=2.2);trees([(-2.4,7,0,.8)],n);water(n,-6,y0=14);o=purdah(None,n,w=3.3,hh=3.0,at=(0,0,.03),rod=True,amp=.055,folds=9,emit=.12);R=empty('pr');R.location=(0,.05,0);R.rotation_euler.z=math.radians(90);o.parent=R;bpy.data.objects['purrod'].parent=R
    def fn(p,t,L):
        k=S01((t-.9)/.5);w=S01((t-2.0)/.2);p.look(L(V((.9,-.4,1.5))).lerp(V((-.75,-1.1,1.12)),k),.95);p.add('chest',Rz(-16*k));p.face(.25*k,0,-5*k,0,3);return {}
    P=officer(-.82,-.55,62,n,fn);expr(P,[(1,0),(n,.3)]);face(-.9,-1.2,1.55,5.,-.3)
    def fr(p,i,L):t=sec(i+1);breathe(p,t);palm(p,'R',V((-.03,-.215,.985)),(.9,-.25,-.1),False,.25);palm(p,'L',V((.04,-.235,1.00)),(-.9,-.25,-.1),False,.25);p.look(L(V((-.9,-.5,1.5))).lerp(V((.3,-2,1.45)),.55-.55*S01((t-1.5)/.5)),.85);say(p,t,.5*S01((t-1.9)/.2),11);p.face(.02)
    woman('rani',.84,-.50,0,-52,n,fr);face(.9,-1.2,1.55,6.,.4);shoot(n,lambda u,i:(mx((-1.05,-5.1,1.80),(.40,-4.2,1.58),u),mx((-.03,-.3,1.16),(.0,-.3,1.24),u),30.5))
def s10(n):
    court(n,'s10',-2.14,.02,lk=dict(elev=46,az=212))
    def fn(p,t,L):
        k=S01((t-.15)/.45);p.look(L(V((.7,0,2.0))).lerp(V((-.30,-1.2,1.02)),k),.95);p.face(.50*k,0,-6*k,0,4*(1-k));p.add('chest',Rz(-8*k));return {}
    P=officer(-.30,-1.45,14,n,fn);expr(P,[(1,.2),(n,.5)]);face(-.3,-1.9,1.6,8.,.2);shoot(n,lambda u,i:(mx((.50,-4.6,1.58),(.02,-3.75,1.66),u),mx((.22,-.5,1.62),(.17,-.5,1.70),u),31),fstop=8.)
def s11(n):
    court(n,'s11',-1.42,.0,lk=dict(elev=48,az=206))
    def fn(p,t,L):
        k=S01((t-.1)/.4);d=S01((t-1.35)/.3);p.add('head',Ry(0));p.look(V((.10,-2,1.58)),.6);p.add('head',Ry(-13*k*(1-d)));p.face(.35*k*(1-d),-18*(1-d)*k,0,0,4+5*d);q=max(0,t-1.5)*1.6;return dict(pen=(q%1.,.3)) if t>1.45 else dict(hand=(-.19,-.33,1.12))
    P=officer(.66,-.62,-12,n,fn);expr(P,[(1,0),(28,.1),(44,1.),(n,1.2)]);face(.78,-1.2,1.6,7.,-.3);shoot(n,lambda u,i:(mx((-.20,-3.95,1.60),(.30,-3.55,1.64),u),mx((.02,-.2,1.56),(.16,-.2,1.58),u),33),fstop=9.,focus=lambda i:(.6,-.6,1.6))
# ================= the way out =================
def yardgate(n,play=None,ox=0.,oz=0.,size=None,light=glare,lk={},gx=0.,a=1.25,y=0.,doors=None,cols=HONEY,far=True,x0=-8.,x1=8.,hh=5.6,**k):
    """a gate wall; doors = function of t -> opening angle of each leaf in degrees"""
    light(**lk);swall(n,play,x0,x1,hh,ox,oz,y,cols,((gx,a,2.35,1.15),),'gw',size=size,**k);floor_(n,y1=12);L_=[]
    if doors:
        for e in(-1,1):
            o=doorleaf(a,3.6,-e);o.location=(gx+e*a,y+.62,0);L_.append(o)
            for i in range(1,n+1,2):key(o,i,rot=(0,0,-e*math.radians(doors(sec(i),e))))
    if far:water(n,-9,y0=40);swall(n,None,-14,14,2.,y=12,cols=HONEYD,name='pw',st=.2);trees([(-4.4,9,0,.8),(4.2,8.5,0,.7)],n);hillsfar(1500,110,4)
    return L_
def s12(n):
    """noon: the gate swings open, a bar of sun runs over the floor, the water carrier comes in"""
    dr=lambda t,e:78*S01((t-.35-.10*(e>0))/1.15);yardgate(n,None,light=glare,lk=dict(elev=33,az=12,strength=6.,fill=.62,rot=2.),doors=dr,far=True);M.area((1.5,-6,4.5),(0,0,1.5),(5,4),300,(1,.90,.74))
    for e,kd in((-1,'g3'),(1,'sen')):                                     # each leaf is pushed by a man who walks with it
        P=person(kd);a=lambda t:math.radians(dr(t,e));r=.86
        def pos(t,e=e):q=math.radians(dr(t,e));c=V((e*1.25-e*r*math.cos(q),.62+r*math.sin(q),0));nn=V((-e*-math.sin(q)*-1,-math.cos(q),0));return c+V((math.sin(q)*-e*1.,-math.cos(q),0))*.46,c,q
        pth=[tuple(pos(q*(n/24)/20)[0]) for q in range(21)];p2=[pth[0]]
        for q in pth[1:]:
            if (V(q)-V(p2[-1])).length>.05:p2.append(q)
        def ge(p,i,L,e=e):
            t=sec(i+1);w,c,q=pos(t,e);rz=-e*math.degrees(q);R=Matrix.Rotation(math.radians(180+rz),3,'Z');lp=lambda v:(R.transposed()@(V(v)-V((w.x,w.y,0))))/p.P.h;k=S01((t-.05)/.25);lean(p,4+9*k*(1-S01((t-1.5)/.3)));u=V((math.cos(q),math.sin(q)*-e*-1,0))
            for S_,x in H.SD:
                T_=c+V((math.cos(q)*-e*.18*(x*-1)*-e,math.sin(q)*.18*(x*-1)*1.*-e*-1,1.28))+V((math.sin(q)*-e,-math.cos(q),0))*.055;palm(p,S_,lp(T_),(x*.1,-.35,1),False,.1) if 0 else palm(p,S_,V((x*.17,-.37,1.26)),(-x*.15,-.42,1),False,.08)
            p.look(V((0,-2,1.5)),.5);P.root.location=w;P.root.rotation_euler=(0,0,math.radians(180+rz));P.root.keyframe_insert('location',frame=i+1);P.root.keyframe_insert('rotation_euler',frame=i+1)
            st=dr(t,e)/78*math.pi*3
            for S_,x in H.SD:an=p.J['foot'+S_];f=.20*math.sin(st+(x>0)*math.pi)*(0<dr(t,e)<77.5);p.leg(S_,V((an.x,an.y-f,an.z+.05*max(0,math.cos(st+(x>0)*math.pi))*(0<dr(t,e)<77.5))),None)
        P.root.rotation_euler=(0,0,0);act(P,1,n,lambda p,i,m,T_,ge=ge,P=P:ge(p,i,None),.2)
    P=person('wat');mk_=give(P,mashk())
    def fw(p,i):
        t=sec(i+1);lean(p,17);g=chest(p,-.10,-.20,.05);fist(p,'R',g,.8,(.3,-.6,.6),(.4,.2,-.9),(-.9,.1,-.5));c=chest(p,0,.20,.03);put(P,mk_,i,c,(0,-.55,0));p.hang('L',10,0,20);p.look(V((0,-3,1.35)),.6)
    walk(P,n,[(.02,3.6,0),(-.10,3.6-1.25*n/24,0)],fw)
    shoot(n,lambda u,i:(mx((.55,-4.9,.55),(-.10,-3.7,1.05),u),mx((.0,.6,1.75),(-.02,.8,1.42),u),27))
def ranisew(x,y,rz,n,fn,low=0.,**k):
    """Jind Kaur in the seamstress's clothes, the bundle in her left hand. fn(p,t,L,i)"""
    b=bundle(.92);it=[]
    def g(p,i,L):
        t=sec(i+1);breathe(p,t);carryb(p.P,p,i,b,'L',(.225,-.13,.79),.03*math.sin(t*2));p.hang('R',6,3,14);p.face(.03);fn(p,t,L,i)
    P=person('ranis');veil(P,M.LOOKS['ranis'][1]['veil'],low);P.root.location=(x,y,0);P.root.rotation_euler=(0,0,math.radians(rz));bpy.context.view_layer.update();give(P,b);L=local(x,y,0,rz,P.h);act(P,1,n,lambda p,i,m,T_:g(p,i,L),.3);return P
def hav(x,y,rz,n,fn,amt=.3):
    P=man('hav',x,y,0,rz,n,lambda p,i,L:(breathe(p,sec(i+1),2.),p.hang('L',8,3,14),p.hang('R',8,3,14),p.face(0),fn(p,sec(i+1),L)),amt=amt);return P
def stonewall(n,play,ox,oz,lk={},light=glare,size=None,gate=None,hh=4.75,tr=True,**k):
    light(**lk);swall(n,play,-8,8,hh,ox,oz,0,HONEY,gate or (),'sw',size=size,**k);floor_(n)
    if gate:water(n,-9,y0=40);hillsfar(1500,110,4)
    if tr:trees([(-3.6,4,0,1.),(3.4,5,0,1.1),(7,3,0,.9),(-7,5,0,1.)],n)
def s13(n):
    stonewall(n,'s13',-2.75,.55,dict(elev=46,az=226,rot=1.2))
    def fm(p,i,L):
        t=sec(i+1);breathe(p,t,1.);k=S01((t-.9)/.3);palm(p,'L',V((.24,-.24,.98)),(-.2,-1,.1),True,.2);palm(p,'R',V((-.22,-.30,1.05)).lerp(L(V((-.28,-1.50,1.28))),k),V((-.2,-1,.2)).lerp(V((-.9,.1,.1)),k),True,.10);p.look(L(V((1.05,-1.6,1.6))).lerp(L(V((-.6,-1.3,1.5))),k*(1-S01((t-2.0)/.3))),.9);p.face(0,0,0,0,6);say(p,t,1.1*S01((t-.3)/.1)*(1-S01((t-3.3)/.2)),14)
    P=woman('maid',.28,-1.55,0,38,n,fm);expr(P,[(1,.6),(n,1.1)])
    ranisew(-.72,-1.25,30,n,lambda p,t,L,i:(p.look(V((.1,-1.,1.0)),.7),p.face(.12)),low=.75)
    P=hav(1.28,-1.75,-58,n,lambda p,t,L:(p.look(L(V((.28,-1.5,1.5))).lerp(L(V((-.7,-1.2,1.3))),S01((t-1.6)/.4)),.9),p.face(0,0,0,0,-4)));face(.3,-2.,1.5,6.,0);shoot(n,lambda u,i:(mx((1.25,-6.3,1.45),(-.20,-6.1,1.62),u),mx((.22,0,1.66),(.24,0,1.80),u),30))
def s14(n):
    """from the needle in her hand up to her eyes, and back until the whole shadow is seen"""
    stonewall(n,'s14',-1.62,.10,dict(elev=46,az=230,rot=.4));nc=needlecase();X,Y=-.50,-1.55
    def fn(p,t,L,i):
        dk=S01((t-2.60)/.35);q=V((-.085,-.300,1.06)).lerp(V((-.112,-.118,1.455-.03*S01((t-2.95)/.2))),dk);pinch(p,'R',q,V((.5,-.25,.8)).lerp(V((.45,-.25,.85)),dk),V((.55,-.35,.35)).lerp(V((.45,.05,.90)),dk),c=.40,pole=(-.55-.35*dk,.5-.3*dk,-.3-.6*dk));p.look(V((.05,-2,.95)).lerp(V((.20,-3,1.50)),S01((t-.75)/.45)*(1-.7*dk)),.85);p.face(.03+.15*dk,0,2*(1-dk));a,b=grips(p,'R');m=(a+b)*.5
        if t<2.62:put(p.P,nc,i,m+V((0,0,-.040)),(.15,.1,.3))
        else:put(p.P,nc,i,V((.0,0,-3)),(0,0,0))
    P=ranisew(X,Y,10,n,fn);give(P,nc);lowkey(P,ks(n,lambda t:.15+.85*S01((t-2.68)/.28)));fine(P);expr(P,[(1,.1),(n,.5)]);face(X,Y-.3,1.5,7.,.4)
    shoot(n,lambda u,i:(lambda a,b:(mx((-.50,-2.55,1.02),(-.42,-2.95,1.46),a).lerp(V((.30,-5.55,1.62)),b),mx((-.57,-1.75,.91),(-.48,-1.55,1.52),a).lerp(V((.12,-.4,1.68)),b),52-12*a-9.5*b))(S01((sec(i)-.15)/.75),S01((sec(i)-.95)/1.15)),fstop=8.,w=3.5)
# ================= the turn =================
def s15(n):
    stonewall(n,'s15',-2.40,.0,dict(elev=40,az=232,rot=.4,strength=4.6));
    def fh(p,t,L):
        d=S01((t-.80)/.22)+.05*math.sin(max(0,t-1.02)*18)*math.exp(-max(0,t-1.02)*6);g=V((-.30,-.16,1.98)).lerp(V((-.46,-.48,1.34)),d);Q=p.handq('R',V((.4,-.3,.8)).lerp(V((.1,.35,.9)),d),V((.1,-.1,1)).lerp(V((-.45,-1,.02)),d));p.arm('R',g,Q,V((-.7,.5,-.6)));p.curl('R',.05,thumb=.15);p.look(L(V((-.6,-1.5,1.45))),.95);p.face(0,0,0,0,-7*S01((t-.7)/.2))
    P=hav(1.00,-1.52,-76,n,fh);expr(P,[(1,0),(n,0)]);face(.9,-2.,1.6,6.,-.5)
    Q_=ranisew(-.78,-1.45,78,n,lambda p,t,L,i:(p.look(L(V((.9,-1.5,1.55))).lerp(L(V((.0,-2.2,1.15))),S01((t-1.15)/.3)),.9),p.face(.05+.12*S01((t-1.2)/.2))),low=.45);face(-.8,-2.,1.5,7.,.6)
    for f in range(1,n+1):k=S01((sec(f)-.0)/.85);key(Q_.root,f,loc=(-.98+.20*k,-1.45,0))
    dustair(n,(0,2.5,1.2),a=.25);shoot(n,lambda u,i:(mx((-.50,-5.7,1.42),(.02,-5.15,1.50),u),mx((.02,-.6,1.52),(.02,-.6,1.50),u),31,mx((0,0,0),(5.,0,0),u)[0]))
def s16(n):
    stonewall(n,'s16',-2.55,1.45,dict(elev=44,az=216,rot=.4),hh=5.8);P=hav(.35,-1.55,-20,n,lambda p,t,L:(p.look(L(V((.35+.9*math.sin(t*5.),-2.6,1.45))),.9),p.face(.15,0,0,0,7),p.add('head',Ry(5*math.sin(t*7))),palm(p,'R',V((-.24,-.33,1.12+.10*S01((t-.8)/.4))),(-.1,-.6,.8),False,.1)));expr(P,[(1,0),(n,.7)])
    for j,(kd,x,y,rz) in enumerate((('maid',-.52,-2.00,62),('mb',1.18,-1.95,-64),('mc',-.25,-1.10,96))):
        def fm(p,i,L,j=j):
            t=sec(i+1)+j*.7;a=math.sin(t*7+j)
            for S_,x_ in H.SD:palm(p,S_,V((x_*.17,-.36,1.13+.05*a*x_)),(-x_*.15,-1,.35),True,.15)
            p.look(L(V((.35,-1.5,1.62))),.9);p.add('chest',Ry(3*a));say(p,t,1.2,15+j);p.face(0,0,0,0,6)
        q=woman(kd,x,y,0,rz,n,fm);expr(q,[(1,.5),(n,1.2)])
    shoot(n,lambda u,i:(orb((.20,-1.3,1.5),-28+50*u,3,5.0),V((.02,-.7,1.95)),28))
def s17(n):
    """the next gate: a musket comes down across her way"""
    glare(elev=38,az=226,rot=1.5);swall(n,'s17',-9,9,5.6,-2.45,.12,0,HONEY,(),'sw');swall(n,None,2.2,9,5.6,y=-2.2,cols=HONEYD,name='sw2');floor_(n);trees([(-4,4,0,1.),(3,5,0,1.1)],n);dustair(n,(0,3,1.),a=.3);m=musket();fd=lambda t:S01((t-1.50)/.28)+.04*math.sin(max(0,t-1.78)*22)*math.exp(-max(0,t-1.78)*7)
    X,Y,rz=1.06,-1.35,-70;ca=lambda t:V((X-.38,Y-.02,.86)).lerp(V((X-.34,Y-.10,1.06)),fd(t));dr=lambda t:V((.04,.02,1)).lerp(V((-.90,-.42,.10)),fd(t)).normalized()
    for i in range(1,n+1):t=sec(i);d=dr(t);key(m,i,loc=ca(t)-d*.62);m.rotation_mode='QUATERNION';m.rotation_quaternion=d.to_track_quat('Z','X');m.keyframe_insert('rotation_quaternion',frame=i)
    def fs(p,i,L):
        t=sec(i+1);breathe(p,t,.5);d=dr(t);R=L(V((X,Y,0))+d)-L(V((X,Y,0)));fist(p,'R',L(ca(t)-d*.20),.75,tuple(R),(.5,-.6,.1),(-.8,.5,-.6));fist(p,'L',L(ca(t)+d*.24),.75,tuple(R),(-.7,-.6,0),(.8,.5,-.6));p.look(L(V((-.5,-1.4,1.5))),.95);p.face(0,0,0,0,-5*fd(t));say(p,t,1.2*S01((t-1.6)/.1)*(1-S01((t-2.1)/.1)),14)
    P=man('sen',X,Y,0,rz,n,fs,amt=.15);face(.9,-2.,1.6,6.,-.5);b=bundle(.92);Q_=person('ranis');veil(Q_,M.LOOKS['ranis'][1]['veil'],.5);give(Q_,b)
    st=1.62;y_=-1.42;pt=lambda t:-1.72+.62*min(t,st)*1.35
    f1=int(st*24)
    def fw(p,i):t=sec(i+1);carryb(Q_,p,i,b,'L',(.235,-.10,.79),.05*math.sin(t*7));p.look(V((.1,-2,1.35)),.5)
    H_=H._gait(Q_,1,f1+1,[(-1.95,y_,0),(-1.95+.98*st,y_,0)]);ps=[q for q,_ in H_[0]];ro=H_[1]
    for i,p in enumerate(ps):fw(p,i)
    last=ps[-1]
    for i in range(len(ps),n+1):
        p=H.Pose(Q_);t=sec(i+1);p.feet();breathe(p,t);fw(p,i);k=S01((t-st)/.3);p.look(V((.15,-2,1.5)),.6);p.add('spine',Rx(-4*k*(1-S01((t-st-.3)/.4))));p.face(.03);ps.append(H.mixp(last,p,k));ro.append(ro[-1])
    H._show(Q_,1,());H._apply(Q_,1,ps[:n+1]);H._roots(Q_,1,ro[:n+1]);face(-.4,-2.,1.5,5.,.4);shoot(n,lambda u,i:(mx((-.95,-5.05,.42),(-.30,-4.75,.72),u),mx((-.10,-.6,1.72),(.16,-.6,1.66),u),26.5))
def s18(n):
    """he calls over from behind; the musket goes up; his own shadow bows"""
    late(elev=30,az=230,rot=.5);swall(n,'s18',-9,9,5.6,-3.45,.10,0,HONEY,(),'sw');floor_(n);trees([(-4,4,0,1.),(3.6,5,0,1.1)],n);X,Y=.78,-2.35
    def fh(p,t,L):
        k=S01((t-.15)/.3)*(1-S01((t-1.75)/.3));w=S01((t-1.9)/.3);wv=math.sin(max(0,t-2.1)*9)*(1-S01((t-3.2)/.4));mo=V((-.075,-.165,1.50));Q=p.handq('R',V((.35,-.15,1)),V((-.15,-.55,.75)));p.arm('R',V((-.20,-.12,.96)).lerp(mo+V((-.075,.045,-.060)),k).lerp(V((-.40,-.33,1.16+.05*wv)),w),Q,V((-.8,.3,-.7)));p.curl('R',.14,thumb=.2);p.look(L(V((-1.5,-1.7,1.5))),.9);p.face(0,0,2,0,3+5*w);say(p,t,1.6*(S01((t-.3)/.1)*(1-S01((t-1.5)/.1))+S01((t-1.95)/.1)*(1-S01((t-3.5)/.1))),13)
    P=hav(X,Y,-52,n,fh);expr(P,[(1,.2),(n,.9)]);face(X-.3,Y-.3,1.6,7.,-.3);m=musket();fd=lambda t:1-S01((t-2.0)/.35);SX,SY=-1.30,-2.10;ca=lambda t:V((SX+.34,SY-.02,.90)).lerp(V((SX+.36,SY-.02,1.08)),fd(t));dr=lambda t:V((-.03,.02,1)).lerp(V((.50,-.10,.86)),fd(t)).normalized()
    for i in range(1,n+1):t=sec(i);d=dr(t);key(m,i,loc=ca(t)-d*.62);m.rotation_mode='QUATERNION';m.rotation_quaternion=d.to_track_quat('Z','X');m.keyframe_insert('rotation_quaternion',frame=i)
    def fs(p,i,L):
        t=sec(i+1);breathe(p,t,.5);d=dr(t);R=L(V((SX,SY,0))+d)-L(V((SX,SY,0)));fist(p,'R',L(ca(t)-d*.20),.75,tuple(R),(.5,-.6,.1),(-.8,.5,-.6));fist(p,'L',L(ca(t)+d*.24),.75,tuple(R),(-.7,-.6,0),(.8,.5,-.6));p.look(L(V((X,Y,1.6))).lerp(L(V((-.6,-1.2,1.4))),S01((t-2.2)/.4)),.95);p.face(0,0,0,0,4)
    man('sen',SX,SY,0,66,n,fs,amt=.15);b=bundle(.92);Q_=person('ranis');veil(Q_,M.LOOKS['ranis'][1]['veil'],.6);give(Q_,b);f0=int(2.05*24);H_=H._gait(Q_,1,n+1-f0,[(-.02,-1.15,0),(-.02-.42*(n-f0)/24,-1.10,0)]);a0=H_[0][0][0];ps=[];ro=[]
    
    for i in range(f0):p=H.Pose(Q_);p.feet();p.hang('R',6,3,14);breathe(p,sec(i+1));ps.append(H.mixp(p,a0,S01((i-f0+9)/9)));ro.append(H_[1][0])
    ps+=[q for q,_ in H_[0]];ro+=H_[1]
    for i,p in enumerate(ps):carryb(Q_,p,i,b,'L',(.235,-.10,.79),.04*math.sin(i*.2));p.look(V((.3,-2,1.4)),.5);p.face(.03)
    H._show(Q_,1,());H._apply(Q_,1,ps[:n+1]);H._roots(Q_,1,ro[:n+1]);kk=lambda i:S01((sec(i)-1.05)/1.25);shoot(n,lambda u,i:(mx((.10,-5.05,1.58),(-.02,-6.8,1.60),kk(i)).lerp(V((-.02,-6.6,1.6)),0),mx((.66,-2.3,1.50),(.02,-.6,1.56),kk(i)),45-14.5*kk(i)),fstop=8.,w=4,focus=lambda i:mx((.7,-2.5,1.55),(.2,-1.5,1.5),kk(i)))
def s19(n):
    """down the ramp, on foot, not hurrying; her shadow on the rock grows with every step"""
    late(elev=22,az=214,rot=.1,strength=5.);m=stonem('rk',('#b98a54','#dcb27a','#f2d5a0'),'s19',n,(-7.4,0,-.2),bw=1.5,bh=.75,var=.34,stain=.45);X,Z=np.meshgrid(np.linspace(-14,7.4,230),np.linspace(-11,9.6,200));rl=.35*np.abs(fb(X*.35,Z*.35,o=4,s=6))+.10*fb(X*1.6,Z*1.6,o=3,s=2);fastmesh('rockw',np.stack([X,-rl+.02*(Z-4)+S(X,5.2,7.4)*2.6+.25,Z],-1).reshape(-1,3),gridf(230,200),m,True);swall(n,None,-14,7.2,1.2,y=.3,cols=HONEY,name='tp',st=.3);o=bpy.data.objects['tp'];o.location.z=9.5;bpy.data.objects['tpx'].location.z=9.5
    gz=lambda x:-.07*(x+6.);X,Y=np.meshgrid(np.linspace(-14,26,160),np.linspace(-3.6,.6,24));fastmesh('ramp',np.stack([X,Y,gz(X)+.02*fb(X*1.2,Y*1.2,o=3,s=5)],-1).reshape(-1,3),gridf(160,24),stonem('rampm',SLAB,ax=(1,0,0),ay=(0,1,0),bw=.9,bh=.6,jt=.5),True);k=K();b=stonem('parb',HONEYD,bw=.6,bh=.3)
    for i in range(44):x=-14+i*.9;k.add(B.box(x+.45,-3.75,gz(x+.45)-.8,.86,.34,1.28),b)
    k.add(([(-14,-3.95,-12),(26,-3.95,-12),(26,-3.95,gz(26)),(-14,-3.95,gz(-14))],[(0,1,2,3)]),b);k.build('par');water(n,-11,2600,-60,5000,deep='#5f9a80');hillsfar(2600,150,5,w=6000);trees_far(n,420,40,900,90,z=-10,s=(12,24));o=rboat(1.6);o.location=(38,60,-11);o.rotation_euler.z=.3
    V_=.92;x0=-1.95;b_=bundle(.92);P=person('ranis');veil(P,M.LOOKS['ranis'][1]['veil'],.2);give(P,b_)
    def fn(p,i):t=sec(i+1);carryb(P,p,i,b_,'L',(.235,-.10,.79),.05*math.sin(t*7));p.look(V((-.2,-3,1.45)),.5);p.face(.02)
    walk(P,n,[(x0,-1.7,gz(x0)),(x0+V_*n/24,-1.7,gz(x0+V_*n/24))],fn);C.birds(n,(14,40,8),5,v=(3,1,.3),s=.8);shoot(n,lambda u,i:(mx((-5.2,-8.6,1.9),(-6.6,-13.4,6.6),u),mx((-.6,-.4,1.9),(1.7,0,3.1),u),27.5))
# ================= the voice =================
def s20(n):
    court(n,'s20',-2.20,.02,lk=dict(elev=48,az=214))
    def fn(p,t,L):
        w=1-S01((t-.95)/.12);a=S01((t-1.0)/.18);b=S01((t-2.0)/.5);p.add('spine',Rx(-5*a*(1-b)+13*b));p.look(V((.06,-.45,1.12)).lerp(L(V((-.45,0,1.35))),a),.95);p.add('head',Ry(-11*b));p.face(0,0,2*a,0,12*a-5*b);q=t*1.5;say(p,t,1.0*S01((t-2.1)/.1)*(1-S01((t-3.1)/.1)),12);return dict(pen=(q%1.,.3)) if w>.5 else dict(hand=(-.17,-.33,1.20))
    P=officer(.78,-1.25,-46,n,fn);expr(P,[(1,.5),(22,.5),(30,0),(n,0)]);expr(P,[(1,0),(24,0),(32,.6),(n,.3)],'worry');face(.6,-1.7,1.6,8.,-.5)
    def cm(u,i):k=S01((sec(i)-.75)/1.1);d=5.5-2.95*k;return V((.06,-.9-d+.55,1.56)),V((.16+.09*k,-.6,1.48+.05*k)),38-15.2*k
    shoot(n,cm,w=4)
def s21(n):
    """'zukaam hai': the painted sneeze puffs the cloth out into his face"""
    sn=lambda t:S01((t-2.04)/.12)*math.exp(-max(0,t-2.16)*3.4)*math.cos(max(0,t-2.16)*9);court(n,'s21',-2.20,.02,lk=dict(elev=48,az=214),pur=dict(sneeze=([.42,1.28,.46],ks(n,sn))))
    def fn(p,t,L):
        a=S01((t-2.08)/.14)*(1-S01((t-2.62)/.2));d=S01((t-1.45)/.2)*(1-S01((t-1.95)/.1));p.add('spine',Rx(8*(1-a)-15*a));p.add('chest',Rx(-7*a));p.look(L(V((-.30,0,1.25))),.95);p.face(.95*a,0,0,0,5+8*d);p.add('head',Rx(-10*a+5*math.sin(t*16)*S01((t-1.5)/.1)*(1-S01((t-1.95)/.05))));return dict(hand=V((-.17,-.33,1.20)).lerp(V((-.10,-.30,1.50)),a),book=V((.10,-.345,1.13)).lerp(V((.14,-.28,1.05)),a))
    P=officer(1.02,-1.18,-70,n,fn);expr(P,[(1,0),(int(1.45*24),0),(int(1.7*24),.9),(n,1.3)]);face(.85,-1.6,1.6,7.,-.5)
    for f in range(1,n+1):k=S01((sec(f)-2.06)/.3);key(P.root,f,loc=(1.02+.13*k,-1.18-.05*k,0))
    shoot(n,lambda u,i:(mx((-.55,-5.0,1.46),(.22,-5.4,1.54),u),mx((.12,0,1.28),(.20,0,1.32),u),33))
# ================= found out =================
def s22(n):
    """twelve days on, night"""
    court(n,'s22',-2.20,.02,light=nightj,lk=dict(strength=1.0,az=222),pur=dict(emit=.07,lit=(0.,1.3,1.7)));R,l=lantern(48,glow=5.);P=person('g2');give(P,R)
    def fn(p,i):t=sec(i+1);g=V((.34,-.22,1.10));fist(p,'L',g,.86,(0,-1,.1),(0,-.1,-1),(.8,.5,-.6));put(P,R,i,g+V((0,0,-.030)),(.05*math.sin(t*6),0,0));p.hang('R',7,2,14);p.look(V((.5,-2,1.6)),.5)
    walk(P,n,[(-1.75,-1.45,0),(-1.75+.60*n/24,-1.45,0)],fn);guard('g3',1.68,-.62,-12,n,lambda p,t,L:(p.look(V((-.3,-3,1.2)),.6),p.face(.75+.2*math.sin(t*2.5)),p.add('head',Rx(5+3*math.sin(t*2.2)))));shoot(n,lambda u,i:(mx((-1.05,-6.4,2.85),(.55,-6.1,2.35),u),mx((-.15,0,1.20),(.08,0,1.35),u),30))
def s23(n):
    """the cloth is drawn aside: cushion, bolster, nobody"""
    nightj(strength=.7,az=222,fill=.30);pavilion(n,None,inside=False,w=4.1);op=lambda t:S01((t-.15)/.85);purdah(None,n,opens=ks(n,op),emit=.05,side=-1);swall(n,'s23',-4,4,3.5,-3.0,-.02,3.1,HONEY,name='inw',merlon=False,emit=.10);q=K();dk=stonem('pavin',HONEYD,bw=.9,bh=.4);[q.add(B.box(e*3.3,1.7,0,.2,2.9,3.5),dk) for e in(-1,1)];q.add(B.box(0,1.7,3.4,7,3.,.15),dk);q.build('ins');cushion(.0,2.05,.0);M.area((.3,-.4,2.3),(0,2.6,1.2),(1.,1.),40,(1,.74,.44));R,l=lantern(60,glow=5.);X,Y=.92,-.95
    def fn(p,i,L):
        t=sec(i+1);breathe(p,t);g=V((-.33,-.32,1.42));fist(p,'R',g,.86,(0,-1,.1),(0,-.1,-1),(-.8,.3,-.8));put(p.P,R,i,g+V((0,0,-.03)),(.04*math.sin(t*5),0,0));p.hang('L',9,3,16);a=S01((t-1.0)/.3);b=S01((t-1.55)/.3);p.look(L(V((0,2.2,1.0))).lerp(L(V((-1.0,-1.2,1.5))),b),.95);p.face(0,0,0,7*a,13*a)
    P=person('off');give(P,R);P.root.location=(X,Y,0);P.root.rotation_euler=(0,0,math.radians(-112));bpy.context.view_layer.update();L=local(X,Y,0,-112,P.h);act(P,1,n,lambda p,i,m,T_:fn(p,i,L),.2);expr(P,[(1,0),(24,0),(32,.9),(n,1.)],'worry')
    def fg(p,i,L):
        t=sec(i+1);k=op(t);gx=-.35-1.45*k;g=L(V((gx,-.02,1.35)));p.look(L(V((.3,2.,1.0))),.9);p.hang('R',8,3,14);fist(p,'L',g,.8,(0,0,1),None,(.8,.4,-.6)) ;p.face(0,0,0,5*S01((t-1.1)/.2),11*S01((t-1.1)/.2))
    P=person('g1')
    for f in range(1,n+1):key(P.root,f,loc=(-.72-1.42*op(sec(f)),-.48,0))
    P.root.rotation_euler=(0,0,math.radians(138))
    def fg2(p,i,m,T_):x=-.72-1.42*op(sec(i+1));fg(p,i,local(x,-.48,0,138,P.h))
    act(P,1,n,fg2,.2);expr(P,[(1,0),(26,0),(34,.8),(n,.9)],'worry');shoot(n,lambda u,i:(mx((-.10,-5.4,1.90),(-.30,-4.5,1.66),u),mx((.10,1.6,1.02),(.22,2.0,1.08),u),29))
# ================= far away =================
def s24(n):
    misty(D_=70);water(n,0,500,-60,900,sp=.9,deep='#8fb4a4',mid='#b3cfbf',lo='#d9e6da',foam=.12);o=rboat(1.);R=empty('bt');o.parent=R;sl=purdah('s24',n,w=3.3,hh=3.3,at=(-.85,.30,1.02),ox=-.85-1.70,oz=.97,folds=0,noband=True,name='sail',patch=True,cols=('#dccfae','#efe4c8','#fbf4e0'),emit=.16,rod=False,wind=2.2,nx=80);sl.parent=R;k=K();w=teak();k.add(B.tube((-.85,.42,.2),(-.85,.42,4.9),.055,.040,10),w);k.add(B.tube((-2.65,.36,4.36),(.95,.36,4.36),.035,.030,8),w);k.add(B.tube((-2.65,.34,1.0),(.95,.34,1.0),.026,.024,8),w);q=k.build('mast',True);q.parent=R;rp=D.ropem()
    for a_,b_ in(((-.85,.42,4.85),(3.1,0,1.2)),((-.85,.42,4.85),(-3.1,0,1.2)),((.9,.34,1.0),(2.1,.85,.75))):l=sweep('rg',[V(a_).lerp(V(b_),i/8)-V((0,0,.10*math.sin(i/8*math.pi))) for i in range(9)],.011,rp,6);l.parent=R
    V_=1.1
    for f in range(1,n+2):t=sec(f);key(R,f,loc=(V_*t,0,-.12+.02*math.sin(t*1.9)),rot=(.018*math.sin(t*1.5),.012*math.sin(t*1.1+1),0))
    def fr(p,t,L):knee(p,'L');st=V((-.30,-.30,.40));fist(p,'R',st,.8,(.05,-.05,1),None,(-.9,.3,-.6));k=S01((t-1.0)/.4)*(1-S01((t-2.3)/.4));p.look(V((.55,-2,.95)).lerp(V((-1.3,-1.2,.95)),k),.9);p.face(.03);breathe(p,t)
    P=seat('ranij',.95,-.30,14,n,fr,z=.58,sm=(.2,.5));P.root.parent=R;s_=B.mesh('staff',*B.tube((0,0,-.62),(0,0,.92),.013,.011,10),teak(),True);give(P,s_);s_.location=V((-.30,-.30,.40))*P.h;s_.rotation_euler=(-.05*-1,.05,0)
    for kd,x,y,rz in(('pun',-1.75,-.30,40),('b2',-1.05,-.35,12)):q=man(kd,x,y,.0,rz,n,lambda p,i,L:(stool(p,.46,8,-.02),palm(p,'L',V((.15,-.30,.60)),(-.1,-1,-.3)),palm(p,'R',V((-.15,-.30,.60)),(.1,-1,-.3)),p.look(V((.6*math.sin(sec(i+1)*.9+rz),-2,1.0)),.7),p.face(0)));q.root.parent=R
    pl=B.mesh('pole',*B.tube((0,0,-1.6),(0,0,2.5),.020,.016,10),teak(),True);k=K();k.add(B.box(.95,-.05,.24,.95,1.25,.34),teak());q=k.build('seatb');q.parent=R;X,Y=2.02,.10;P=person('mal');give(P,pl);P.root.parent=R;P.root.location=(X,Y,.30);P.root.rotation_euler=(0,0,math.radians(20))
    def fb_(p,i,m,T_):
        t=sec(i+1);a=math.sin(t*2.1);lean(p,8+7*a);d=V((.12,-.20-.10*a,1)).normalized();c=V((-.02,-.36-.05*a,1.10));fist(p,'R',c+d*.22,.85,tuple(d),(.5,-.6,0));fist(p,'L',c-d*.16,.85,tuple(d),(-.5,-.6,0));put(P,pl,i,c-d*.1,d.to_track_quat('Z','X'));p.look(V((.2,-2,1.3)),.6)
    act(P,1,n,fb_,.2);C.mist(n,[(0,26,2.5,70,9),(-20,48,5,120,16),(24,70,7,160,22)],.8,'#eef3f0',2);trees_far(n,95,-90,110,50,s=(8,15),z=0);hillsfar(420,60,3,w=1200,name='h1');C.birds(n,(8,40,11),4,v=(2.4,.5,.1),s=.6)
    shoot(n,lambda u,i:(V((1.15+V_*sec(i)*.97-1.0*u,-8.0+.5*u,1.25+.40*u)),V((-.02+V_*sec(i)*.97,0,1.72)),31),e=lambda k:k)
def s25(n):
    misty(elev=24,az=205,strength=3.6,fill=.86,D_=1500,col='#cfe0e6');X,Y=np.meshgrid(np.linspace(-70,70,150),np.linspace(-20,190,170));hz=lambda X,Y:.05*(Y+6)*S(Y,-6,60)+1.6*fb(X*.03,Y*.03,o=4,s=3)*S(np.hypot(X,Y),6,40)+.05*fb(X*.5,Y*.5,o=3,s=6);fastmesh('mead',np.stack([X,Y,hz(X,Y)],-1).reshape(-1,3),gridf(150,170),B.ground('meadm',('#5a6a3c','#7d8c50','#a8ae72'),.35,.6,.06),True);r=random.Random(4);B.scatter(B.tufts(),[(x,y,float(hz(x,y))) for x,y in((r.uniform(-9,9),r.uniform(-3.4,24)) for _ in range(900))],'gr',.5,1.1);hillsfar(520,150,6,('#3f6f9a','#5f8fb4','#8fb4cc'),w=1500,name='h1',k=7.);hillsfar(900,330,9,('#6f9cc0','#93b8d2','#c4dbe8'),w=2600,name='h2',k=8.,sharp=1.3);hillsfar(1600,760,12,('#a9c6dc','#cfe0ec','#f4f8fa'),w=4200,name='h3',k=9.,sharp=1.6);trees_far(n,150,-110,110,80,s=(2.2,4.2),z=4);mistwall('s25',n,120,60,(-60,125,4.5),22,2.,size=k2('s25',1.25),name='raymistp',a=.5)
    st=B.mesh('staff',*B.tube((0,0,-.95),(0,0,.60),.013,.011,10),teak(),True);V_=.95;P=person('ranij');veil(P,M.LOOKS['ranij'][1]['veil'],.0);give(P,st)
    def fn(p,i):t=sec(i+1);c=V((-.30,-.24-.07*math.sin(t*5.5),1.02));fist(p,'R',c,.85,(.02,-.06+.10*math.sin(t*5.5),1),(.5,-.7,0));put(P,st,i,c,(.10*math.sin(t*5.5),0,0));p.add('chest',Rz(26*S01((t-.25)/.35)*(1-S01((t-1.15)/.3))));p.look(V((-.2,-2.,1.6)).lerp(V((1.8,-.9,1.55)),S01((t-.25)/.35)*(1-S01((t-1.15)/.3))),.85)
    walk(P,n,[(-.95,-1.9,float(hz(-.95,-1.9))),(-.55,-1.9+V_*n/24,float(hz(-.5,-.4)))],fn);q=person('pun');walk(q,n,[(1.25,.6,float(hz(1.2,.6))),(1.40,.6+V_*n/24,float(hz(1.3,2.)))]);C.birds(n,(-10,70,26),5,v=(3,1,.3),s=1.);shoot(n,lambda u,i:(mx((-2.9,-6.6,1.25),(-1.1,-7.0,1.75),u),mx((-1.2,2,1.75),(.15,2,2.05),u),31))
# ================= the jewels, the son =================
def s26(n):
    """pearls run down into the iron-bound box, the lid comes down"""
    glare(elev=50,az=222,rot=.4);swall(n,None,-5,5,4.5,y=2.2,cols=HONEYD,name='sw');floor_(n,x0=-5,x1=5,y0=-5,y1=2.4);k=K();k.add(B.box(0,.05,.0,1.5,.95,.44),KD.clothm('tblc','#5f7f6c','#d9b06a',260.));k.build('tab');c,ld=chestobj();c.location=(0,0,.44);z0=.44+.17;r=random.Random(5);g=goldm();pm=pearlm();kk=K();rb=PL('rubyj','#a3162c',.10,sss=.1);em=PL('emj','#0f7a52',.10)
    for i in range(120):x,y=r.uniform(-.29,.29),r.uniform(-.17,.17);h_=.085*(1-(x/.34)**2)*(1-(y/.22)**2)*r.random();kk.add(B.ball(x,y,z0+.012+h_,r.uniform(.010,.016),n=12,m=8),(pm,g,g,pm,rb,em)[i%6])
    for i in range(13):
        x,y=r.uniform(-.24,.24),r.uniform(-.13,.13);v,f=D.torus(r.uniform(.030,.042),.0055,30,8);R=Matrix.Rotation(r.uniform(-.7,.7),3,'X')@Matrix.Rotation(r.uniform(-.7,.7),3,'Y');q_=V((x,y,z0+.055+.045*(1-(x/.3)**2)));kk.add(([tuple(q_+R@V(p)) for p in v],f),g)
    kk.build('pile',True);strand([(-.26,-.10,z0+.06),(-.12,-.15,z0+.085),(.04,-.07,z0+.115),(.14,-.14,z0+.09),(.27,-.04,z0+.06)],.0085,pm,'st1')
    # the string that runs down: each pearl follows the one before it
    N_=62;rb_=.0092;hp=lambda t:way(t,[(0,(.06,-.05,1.22)),(1.35,(.03,-.05,.80)),(1.50,(.05,-.06,.83)),(1.85,(.48,-.18,1.02)),(9,(.48,-.18,1.02))]);pr=bpy.data.objects.new('b0',B.mesh('bpr',*B.ball(0,0,0,rb_,n=14,m=10),pm,True).data);bpy.data.objects['bpr'].hide_render=True
    top=z0+.115;Lh=lambda t:max(.01,hp(t).z-.02-top);rest=[]
    for j in range(N_):a=j*.42;q=.022+.0019*j;rest.append(V((.03+math.cos(a)*q*1.35,-.05+math.sin(a)*q,top-.35*q+.004*math.sin(j*2.))))
    for j in range(N_):
        o=B.link(bpy.data.objects.new('bd',pr.data));s_=(N_-j)*rb_*2.02                        # metres of string from the hand down to this pearl
        for i in range(1,n+1):
            t=min(sec(i),1.42);h_=hp(t);d=s_-rb_*2.02
            if d<h_.z-.02-rest[j].z and t<1.42:sw=.018*math.sin(t*4)*d;p=V((h_.x+sw+(rest[j].x-h_.x)*S01(1-(h_.z-.02-d-rest[j].z)/.10),h_.y+(rest[j].y-h_.y)*S01(1-(h_.z-.02-d-rest[j].z)/.10),h_.z-.02-d))
            else:p=rest[j]
            o.location=p;o.keyframe_insert('location',frame=i)
    lid=lambda t:math.radians(-104+104*S01((t-1.80)/.62))
    for i in range(1,n+1):key(ld,i,rot=(lid(sec(i)),0,0))
    def fn(p,i,L):
        t=sec(i+1);lean(p,17);h_=hp(t);a=lid(t);e=V((0,.225-.38*math.cos(a)-.05*math.sin(a),.78-.38*math.sin(a)+.05*math.cos(a)+.012))
        pinch(p,'L',L(h_),(.15,-.1,.8),(.1,-.85,-.55),c=.42)
        k=S01((t-1.50)/.28);palm(p,'R',V((-.26,-.24,1.06)).lerp(L(e+V((.28,.0,.022))),k),V((.1,-1,-.1)).lerp(V((.2,-1,-.10)),k),False,.10);p.look(L(V((0,-.1,.5))),.85)
    P=man('off',.78,.03,0,-92,n,fn);fine(P);shoot(n,lambda u,i:(mx((-.62,-1.25,1.72),(.05,-1.62,1.52),u),mx((.04,-.02,.76),(.12,.02,.86),u),31),fstop=8.)
def s27(n):
    """1861: she cannot see him well, her hand finds his face"""
    late(elev=34,az=222,rot=.8,strength=4.4);J.stonem('sw27m',('#a9b49c','#c6ceb4','#dfe3cd'),'s27',n,(-2.72,0,.12),bw=40.,bh=40.,jt=0.,bump=.25);swall(n,None,-8,8,4.9,mat=B._M['sw27m'],name='sw27',merlon=False,holes=[(2.55,3.75,.0,2.7)]);fl=stonem('fl27',('#9a8c78','#c2b49c','#dcd0b8'),ax=(1,0,0),ay=(0,1,0),bw=.62,bh=.62,jt=.5,rough=.45);B.mesh('fl',[(-9,-10,0),(9,-10,0),(9,.3,0),(-9,.3,0)],[(0,1,2,3)],fl);k=K();gr=PL('shut','#4f7a6a',.7)
    for a_,b_ in((-3.55,-2.95),(-2.9,-2.3)):
        k.add(B.box((a_+b_)/2,-.10,.9,b_-a_,.05,1.9),gr);[k.add(B.box((a_+b_)/2,-.14,1.0+i*.095,b_-a_-.10,.04,.05),PL('shut2','#6b9a88',.7)) for i in range(18)]
    for x in(2.55,3.75):k.add(B.box(x,-.05,0,.10,.16,2.75),gr)
    k.build('shut');trees([(3.6,7,0,1.)],n);X1,X2,Y=-.44,.34,-1.55
    def fs(p,i,L):t=sec(i+1);k=S01((t-.25)/.6);breathe(p,t);lean(p,4+13*k);p.look(L(V((X2,Y,1.42))).lerp(V((.02,-.7,1.15)),.25*k),.85);p.face(.25*S01((t-1.2)/.4),0,-3*k);p.hang('L',8,3,16);palm(p,'R',V((-.20,-.33,1.00)),(.3,-1,-.05),True,.2)
    S_=man('son',X1-.10,Y,0,84,n,fs);expr(S_,[(1,0),(30,.1),(n,1.)]);q=H.Pose(S_);hd={}
    def ck(t):
        """his right cheek in the world: the same pose as above, without the small extras"""
        p=H.Pose(S_);p.feet();i=int(t*24);L=local(X1-.10,Y,0,84,S_.h);fs(p,i,L);Qh,Xh=p.g('head');m=Xh+Qh@V((-.088,.012,.040));a=math.radians(84);R=Matrix.Rotation(a,3,'Z');return V((X1-.10,Y,0))+R@(m*S_.h)
    def fr(p,i,L):
        t=sec(i+1);breathe(p,t,1.);k=S01((t-.55)/.65);c=L(ck(t));e=(1-k)*V((.02,-.05,-.22));st=.012*math.sin(t*3.5)*S01((t-1.3)/.3);Q=p.handq('L',V((0,.30,1)),V((-.16,-1,.38)));p.arm('L',p.gripwr('L',c+V((.004,.030,-.022+st))+e,Q),Q,V((.8,.3,-.8)));p.curl('L',.13,thumb=.15,spread=2);palm(p,'R',V((-.12,-.26,1.02)),(.8,-.4,0),False,.25);p.look(L(V((X1,Y,1.56))),.9);p.face(.28-.10*S01((t-1.2)/.4),0,0,0,4*k)
    P=woman('rani2',X2,Y,0,-84,n,fr);expr(P,[(1,.1),(30,.4),(n,1.2)]);fine(P);face(-.05,Y-.3,1.5,9.,0);shoot(n,lambda u,i:(orb((-.02,-1.2,1.55),-34+62*u,1,4.5+.3*u),V((.0,-.75,1.74)),31))
# ================= whose voice was it =================
def inside(n,play,ox,oz,size=None,lk={},emit=.42,**k):
    """behind the purdah: warm half-light, the sun stands outside on the cloth"""
    glare(**{**dict(elev=46,az=226,strength=3.0,fill=.52,rot=.2),**lk});swall(n,play,-5,5,4.,ox,oz,.22,HONEY,name='ins',size=size,merlon=False,holes=[(-2.07,2.07,-.1,3.05)]);o=purdah(play,n,ox=ox,oz=oz,size=size,noband=True,emit=emit,lit=(.2,1.6,2.6),**k);rf=K();bm=teak('beamj','#4a2e1c');pl_=stonem('insr',HONEYD,bw=.9,bh=.4);rf.add(B.box(0,-3.,4.0,10.4,7.2,.18),bm)
    for i in range(7):rf.add(B.box(0,-.3-i*.95,3.78,10,.16,.22),bm)
    for e in(-1,1):rf.add(B.box(e*3.6,-3.,0,.25,7.,4.),pl_)
    rf.build('insk');floor_(n,x0=-5,x1=5,y0=-8,y1=.6,cols=('#9a6e48','#bc8f62','#d8b284'),peb=0);return o
def sewing(p,t,L,c,cl_,nd,i,k=1.):
    """left hand holds the cloth, the right hand draws needle and thread up and back"""
    a=.5+.5*math.sin(t*4.2-1.2);pinch(p,'L',c+V((.045,.0,.0)),(-.35,-.3,.8),(-.25,-.8,-.45),c=.45);h=c+V((-.03-.12*a*k,-.02,.02+.17*a*k));pinch(p,'R',h,(.35,-.2,.8),(.3,-.75,-.4),c=.42);put(p.P,cl_,i,c,(0,0,0));put(p.P,nd,i,h,(.6,.5,0));return h
def sewkit(P):
    """a piece of red cloth with a turmeric border over her lap, and a needle with thread"""
    n_=30;U,W_=np.meshgrid(np.linspace(0,1,n_),np.linspace(0,1,n_));X=(U-.5)*.34;Y=-.02-.10*W_+.03*np.sin(U*9);Z=-.20*W_**1.5+.012*np.sin(U*14+W_*4)*(W_+.2);q=fastmesh('sewc',np.stack([X,Y,Z],-1).reshape(-1,3),gridf(n_,n_),KD.clothm('sewm','#a8402e','#d9a53c',300.),True);md=q.modifiers.new('s','SOLIDIFY');md.thickness=.003;k=K();k.add(B.tube((0,0,-.030),(0,0,.034),.0012,.0006,8),PL('needle','#d9dde0',.2,.95));d=k.build('ndl');P_=P;give(P,q);give(P,d);return q,d
def maidsew(x,y,rz,n,fn,z=.14,**k):
    P=person('maidf');veil(P,M.LOOKS['maid'][1]['veil'],0.);P.root.location=(x,y,z);P.root.rotation_euler=(0,0,math.radians(rz));bpy.context.view_layer.update();wlap(P,6,.125);q,d=sewkit(P);L=local(x,y,z,rz,P.h)
    def g(p,i,m,T_):crossleg(p,6);fn(p,sec(i+1),L,q,d,i)
    act(P,1,n,g,.25);return P
def s28(n):
    inside(n,'s28',-1.52,.10);cushion(-.62,-1.42,.0)
    k=K();b=stonem('jmb',HONEYD,bw=.5,bh=.34);k.add(B.box(-1.95,-3.3,0,.55,.5,4.2),b);k.build('jamb');c=V((.02,-.34,.47))
    def fn(p,t,L,q,d,i):
        sewing(p,t,L,c,q,d,i);k_=S01((t-1.25)/.35);p.look(c.lerp(L(V((.3,-5,1.15))),k_*(1-S01((t-2.3)/.3))),.9);p.face(.10*(1-k_),0,-4*(1-k_),0,5*k_);say(p,t,1.*(S01((t-.3)/.1)*(1-S01((t-1.15)/.1))),13)
    P=maidsew(-.62,-1.52,18,n,fn);expr(P,[(1,.2),(30,.3),(44,1.2),(n,.9)]);M.area((-1.4,-4.2,2.6),(-.4,-1.2,.8),(2.,1.6),60,(1,.92,.80));shoot(n,lambda u,i:(mx((-1.95,-5.0,1.20),(.20,-5.0,1.30),u),mx((-.75,-.6,1.20),(.06,-.3,1.34),u),30))
def s29(n):
    """she bites off the thread, looks at us, and touches her nose"""
    inside(n,'s29',-1.50,.82,size=k2('s29',.575));cushion(-.05,-1.50,.0);c=V((.03,-.32,.50))
    def fn(p,t,L,q,d,i):
        b=S01((t-.25)/.40)*(1-S01((t-1.15)/.35));Qh,Xh=p.g('head');s=S01((t-1.55)/.35)
        p.look(c.lerp(L(V((.05,-5,1.05))),S01((t-1.2)/.35)),.9);p.add('head',Rx(10*b));Qh,Xh=p.g('head');m=Xh+Qh@V((.028,-.122,.040));ns=Xh+Qh@V((-.006,-.163,.150));cc=c.lerp(m+V((-.01,-.035,-.035)),b);h=c+V((-.03,-.02,.03));h=h.lerp(m+V((-.055,-.030,-.005)),b)
        pinch(p,'L',cc+V((.045,0,0)),(-.35,-.3,.8),(-.25,-.8,-.45),c=.45);put(p.P,q,i,cc,(0,0,0))
        if s<=0:pinch(p,'R',h,(.35,-.2,.8),(.3,-.75,-.4),c=.42);put(p.P,d,i,h,(.6,.5,0))
        else:
            Q_=p.handq('R',V((.75,-.35,.25)),V((.12,-.10,1)));g=h.lerp(ns,s);e=V((0,0,0))
            for _ in range(3):p.arm('R',g+e-V((0,0,.085)),Q_,V((-.9,-.1,-.8)));p.curl('R',.95,idx=.05,thumb=.75);bb=p.g('ind2R');v=p.s.fg['ind'][3]-p.s.fg['ind'][2];e+=g-(bb[1]+bb[0]@V((-v.x,v.y,v.z))*.7)
            put(p.P,d,i,V((0,0,-3)),(0,0,0))
        w=S01((t-2.25)/.10)*(1-S01((t-2.42)/.10));p.face(w,0,0,3*b*max(0,math.sin(t*16)),3+5*s)
    P=maidsew(-.02,-1.60,2,n,fn);fine(P);expr(P,[(1,.3),(28,.3),(46,1.1),(n,1.5)]);M.area((-.9,-4.0,2.2),(-.05,-1.5,.9),(1.6,1.4),44,(1,.92,.80));shoot(n,lambda u,i:(mx((.55,-4.15,1.12),(-.10,-3.35,1.14),u),mx((.02,-1.2,1.20),(-.02,-1.2,1.20),u),31.5),fstop=7.,focus=lambda i:(0,-1.7,1.05))
def s30(n):
    court(n,'s30',-1.86,.66,size=k2('s30',.70),lk=dict(elev=36,az=226,rot=.6),pur=dict(emit=.14));cushion(-.36,-1.62,.0);c=V((.02,-.34,.47))
    def fn(p,t,L,q,d,i):
        k_=S01((t-2.25)/.45);sewing(p,min(t,2.3),L,c,q,d,i,1-k_);p.look(c.lerp(L(V((-.25,-1.0,2.6))),k_),.85);p.face(.12*(1-k_)+max(0,1-abs(t-3.3)*9),0,-4*(1-k_),0,2+6*k_)
    P=maidsew(-.36,-1.72,10,n,fn);expr(P,[(1,.3),(52,.4),(66,1.4),(n,1.5)]);M.area((-1.0,-4.4,2.6),(-.3,-1.4,.9),(2.,1.6),52,(1,.92,.80));shoot(n,lambda u,i:(mx((-.95,-4.5,1.02),(.10,-6.1,1.55),u),mx((-.15,-.6,1.30),(.05,-.3,1.66),u),30))
EXPO={'s22':.45,'s23':.70,'s12':.22,'s28':.45,'s29':.45,'s24':-.02}
if __name__=='__main__':
    a=B.args();mode=a[0]
    for s in a[1:]:
        s,_,fx=s.partition('@');t=time.time();B.reset(3);KD.fresh();n=frames(s)
        try:
            globals()[s](n);print('BUILT',s,round(time.time()-t,1),flush=True);D.air();B.setup((int(os.environ.get('SM','3')) if mode=='draft' else 16) if mode!='film' else 12,blur=mode=='film');bpy.context.scene.view_settings.exposure=EXPO.get(s,.10)
            if mode!='film':
                kf=[int(x) for x in fx.split(',')] if fx else [1+n//12,n//2,n]
                for i,k in enumerate(kf):t1=time.time();B.still(f'jd-{s}-{i}' if not fx else f'jdm-{s}-{k}',k,int(os.environ.get('PC','30')));print('FRAME',s,k,'of',n,round(time.time()-t1,1),'s',flush=True)
            else:B.film(DIR+'/'+s,1,n)
            print('SHOT',s,n,'frames',round(time.time()-t,1),'s',flush=True)
        except Exception:import traceback;traceback.print_exc();print('FAILED',s,flush=True)
