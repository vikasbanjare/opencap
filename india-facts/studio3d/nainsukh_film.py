"""The painter who gave his own address (Himachal, Nainsukh of Guler): third film in the own style "the living shadow". python3 nainsukh_film.py -- draft|still|film <shot> ...   draft s05@12,30 = only those frames.
FIRST run studio3d/nainsukh_art.sh: it makes the shadow pictures and the painted papers (studio3d/chhaya_art_nainsukh/<shot>/0001.png ...). Without them a shot stops with a clear message.
Shot times are raw narration seconds (episodes/himachal-02-nainsukh/words.txt); the film runs at TEMPO. Cameras are built inside the shots.

CAMERA PLAN   ** = one of the seven living-shadow moments; the HOW (s03-s06, s10-s12, s14-s17, s20, s21, s23-s25) is solid
shot  final s  size                 height             direction        move                       place                                    what changes
s01   1.6      full                 eye                front            slow push in               hill path, slate wall, snow range        ** he walks on, his shadow stays, turns green and has no face
s02   1.7      wide                 eye > high         front > right    PAN REVEAL off the wall    same, terraces, slate roofs              ** the faceless painter steps up and points to a village
s03   3.7      medium               HIGH, top down     above            crane down                 his desk, cool room                      four small paintings are laid down, one by one
s04   2.9      medium               eye                right > left     arc close                  same                                     he turns the picture: the back is empty
s05   1.7      insert > close       low > eye          front            PEDESTAL up, rack focus    same                                     a brush comes out of the water, behind it his eyes
s06   3.7      full                 eye                front            DOLLY OUT through a door   office                                   he shuts the file, takes the strap, walks out to us
s07   1.8      full                 eye                right > left     track                      cloth on a line, morning                 ** his hand wakes a grey boy and a priest
s08   3.4      wide on the cloth    low > eye          left > right     push in                    same                                     ** each stroke of the pen becomes one of the family
s09   2.9      full                 eye                left > right     TRACK right                same                                     ** pilgrims walk off the cloth, one has no face; he follows
s10   4.1      wide > medium        high > low         left > front     CRANE down and in          Kurukshetra veranda, red registers       the priest lifts a register into his hands
s11   2.8      medium               high               left > right     HALF CIRCLE, part          same, light sweeps once                  leaves go over, tea glasses pile up
s12   1.8      EXTREME CLOSE 1      BIRD'S EYE         above            sinking                    open register                            the finger comes down and stops at five lines
s13   4.0      medium               level > high       left > right     ORBIT, slow                same                                     ** five painters stand up out of five lines and bow
s14   1.0      full                 LOW                from right       ride past                  hill road, bus                           the bus swings by
s15   0.9      full                 HIGH               front            tilt with him              river steps                              he comes up from the water
s16   0.9      full                 water level        side             LONG TRACK                 boat, first light                        the boat glides
s17   1.0      medium               WORM'S EYE, near   front            push in                    snow road                                he walks through falling snow
s18   2.7      close > wide         eye                left > front     PULL REVEAL                blue wall, paper slips, thread           ** he pins a name, a painted family tree grows
s19   2.9      two-shot             eye                left > right     push in                    same                                     ** the faceless one sits on the empty branch, turns away
s20   2.8      two-shot             eye                right > left     arc                        Haridwar, river steps                    empty hands; the notebook is shut
s21   2.7      wide > full          low                left > right     push in                    guest house, blue hour, one warm window  a priest with a parcel and a lamp
s22   2.1      wide                 HIGH               front            crane down                 room, lamp                               ** his shadow comes in first: in the parcel sits a painter
s23   1.4      medium               high               right > front    push in                    same, low stool                          the last fold goes back: deep red
s24   4.0      EXTREME CLOSE 2      low over the page  along the water  FLY over the page, pull out pen drawing                              only the painted water runs
s25   2.7      two-shot             high > eye         left > right     arc                        same room                                his finger goes along the lines, they look at each other
s26   2.3      EXTREME CLOSE 3      high               right > left     track                      page                                     three forefathers rise; the writer still has no face
s27   3.1      THE PICTURE, wide    low                front            very slow push             blue wall, lamp                          ** the face is drawn in one line and the eye opens
s28   3.9      CLOSE > full         eye > low          right > front    PULL OUT and down          1763, river mist                         he sets the covered urn down (in the mist a grey man waits)
s29   2.4      medium               low > eye          right > left     pull out, arc              same room, morning                       the cloth is lifted: nothing
s30   2.6      medium               HIGH               right > front    crane down                 desk                                     a friend lays down the one photograph; the painter blinks
s31   2.9      full                 low                left > right     TRACK                      the wall of s01                          ** now he has a face and sits beside him, dips his pen
s32   4.1      full > EXTREME WIDE  eye > high         right, then out  ONE LONG FLIGHT            wall, valley, village                    ** one stroke leaves the wall and runs to his village"""
import sys,os,math,random,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,nainsukh as W
from lib import V
from mathutils import Matrix,Quaternion
from nainsukh import *
TEMPO=1.14;FPS=24;DIR='kf-nainsukh'
T=[('s01',0),('s02',1.86),('s03',6.35),('s04',8.10),('s05',11.35),('s06',13.30),('s07',17.50),('s08',19.50),('s09',23.40),('s10',26.75),('s11',31.40),('s12',34.60),('s13',36.70),('s14',41.30),('s15',42.45),('s16',43.50),('s17',44.50),('s18',45.60),('s19',48.70),('s20',52.05),('s21',55.20),('s22',58.30),('s23',60.70),('s24',62.30),('s25',66.85),('s26',69.90),('s27',72.50),('s28',76.00),('s29',80.40),('s30',83.10),('s31',86.05),('s32',89.30),('end',94.00)]
F={a:(round(t/TEMPO*FPS),round(T[i+1][1]/TEMPO*FPS)) for i,(a,t) in enumerate(T[:-1])}
frames=lambda s:F[s][1]-F[s][0]
sec=lambda i:(i-1)/24.                                           # seconds since the start of the shot, the same clock as draw(t) in nainsukh.html
def glide(u):s=u*u*u*(u*(6*u-15)+10);return .18*u+.82*s
def shoot(n,fn,w=2.5,fstop=None,focus=None,near=.03,e=glide):
    """fn(u 0..1, i) -> position, target, lens[, roll in degrees]. focus(i) -> world point that is sharp"""
    A=np.array([[*q[0],*q[1],q[2],q[3] if len(q)>3 else 0.] for q in(fn(e((i-1)/(n-1)),i) for i in range(1,n+1))],float);R=int(w*3);k=np.exp(-.5*(np.arange(-R,R+1)/w)**2);k/=k.sum();P=np.pad(A,((R,R),(0,0)),'edge');A=np.stack([np.convolve(P[:,j],k,'valid') for j in range(8)],1);c=B.cam(30,fstop);c.data.clip_end=12000;c.data.clip_start=near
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
k2=lambda p,k:tuple(q*k for q in W.PLAY[p])
def breathe(p,t,ph=0.,a=1.):p.add('chest',Rx(-1.1*a*math.sin(t*2.2+ph)));p.add('spine',Rx(.6*a*math.sin(t*2.2+ph)))
def face(x,y,z,e=9.,dx=0.,col=(1,.95,.88)):M.area((x+dx,y-1.5,z+.25),(x,y,z),(1.2,1.2),e,col)          # soft light for a face
def knee(p,S_,out=.31,fw=-.27,z=.265):x=1 if S_=='L' else -1;palm(p,S_,V((x*out,fw,z)),(x*.25,-1,-.30))
def strap(p,S_='R'):
    """one hand on the strap of the bag, in front of the chest"""
    x=1 if S_=='L' else -1;fist(p,S_,chest(p,x*.055,-.202,-.005),.70,(x*-.3,-.1,1),(-x*.9,-.45,0),(x*.9,.1,-.7))
def pointat(p,S_,g,fing,down=(0,0,-1),curl=.85):
    """first finger stretched, its tip at g (person space)"""
    x=1 if S_=='L' else -1;g=V(g);Q_=p.handq(S_,V((-x,0,0)) if abs(V(fing).normalized().x)<.8 else V((0,0,1)),V(fing));e=V((0,0,0));b0=g-V(fing).normalized()*.17
    for _ in range(5):
        p.arm(S_,b0+e,Q_,V((x*.8,.5,-.3)));p.curl(S_,curl,idx=.04,thumb=.7);bb=p.g('ind2'+S_);v=p.s.fg['ind'][3]-p.s.fg['ind'][2];e+=g-(bb[1]+bb[0]@V((v.x*x,v.y,v.z))*.95)
def sitter(kind,x,y,rz,n,fn,z=0.,ln=6,cz=.125,lc=None,tr=None,specs=False):
    """somebody cross-legged on the floor. kind 'kp' or 'hp' (priests, with their lap) or 'gosf' (trousers). fn(p,t,L)"""
    gos=kind=='gosf'
    def g(p,i,L):crossleg(p,ln+.5*math.sin(i*.07),cz);fn(p,sec(i+1),L)
    P=man(kind if gos else kind+'f',x,y,z,rz,n,g,amt=.2)
    if gos or specs:glasses(P)
    if not gos:J.wlap(P,ln,cz,lc or M.LOOKS[kind][1]['dhoti'],tr or M.LOOKS[kind][1]['border'])
    return P
def staywalk(P,n,x,y,z,rz,k,fa,path,fw):
    """acts on the spot until frame k, then walks on. fa(p,i,L), fw(p,i)"""
    P.root.location=(x,y,z);P.root.rotation_euler=(0,0,math.radians(rz));bpy.context.view_layer.update();L=local(x,y,z,rz,P.h);act(P,1,k,lambda p,i,m,T_:fa(p,i,L),.15)
    for f in range(1,k):key(P.root,f,loc=(x,y,z),rot=(0,0,math.radians(rz)))
    ps,ro,st=H._gait(P,k,n+1,path)
    for i,(p,_) in enumerate(ps):fw(p,i+k-1)
    H._apply(P,k,[p for p,_ in ps])
    for i,(l,a) in enumerate(ro):
        a=math.radians(rz)+(((a-math.radians(rz)+math.pi)%(2*math.pi))-math.pi);a=math.radians(rz)+(a-math.radians(rz))*S01((i+1)/9.);key(P.root,k+i,loc=l,rot=(0,0,a))
def hangobj(P,o,i,S_,d=(0,0,-.030),rot=(0,0,0)):put(P,o,i,V((0,0,0)),rot)
# ================= the hook: a shadow without a face =================
def s01(n):
    sky(elev=40,az=216);pathset(n,'s01');valley(n);pinenear([(-4.6,6.5,1.5,7.5),(-2.4,8.5,.6,6.4),(3.9,7.5,-3.2,6.)]);C.birds(n,(14,70,16),5,v=(-3,1,.3),s=.7)
    P=person('gos');glasses(P)
    def fn(p,i):t=sec(i+1);strap(p,'R');p.look(V((.10,-2,1.56)),.6);p.face(0,0,0)
    walk(P,n,[(-1.50,.20,0),(-.02,-.80,0)],fn);expr(P,[(1,.3),(n,.5)]);shoot(n,lambda u,i:(mx((-.95,-4.75,1.36),(-.62,-4.45,1.50),u),mx((-.95,1,1.62),(-.70,1,1.58),u),32.5))
def s02(n):
    sky(elev=40,az=216);pathset(n,'s02');valley(n);pinenear([(-4.6,6.5,1.5,7.5),(-2.4,8.5,.6,6.4)]);C.birds(n,(20,60,4),5,v=(-3,1,.3),s=.7);shoot(n,lambda u,i:(mx((-.55,-4.35,1.50),(.25,-3.75,2.15),u),mx((-.70,1.2,1.70),(.72,1.2,1.38),u),mx((32,0,0),(31,0,0),u)[0]))
# ================= the pictures, and the empty back =================
def study(n,win=True,cols=('#cf9f45','#e2b964','#f0d28c')):
    """his work room: cool green-grey wall, a window on the hills"""
    indoor(.62);wl=plasterm('stw',cols);k=K();wd=M.wood('stwd','#5d4a36');x0,x1,z0,z1=.55,1.75,1.15,2.45
    if win:
        for a,b_,c,d in((-4,x0,0,3.4),(x1,4,0,3.4),(x0,x1,0,z0),(x0,x1,z1,3.4)):k.add(B.box((a+b_)/2,1.9,c,b_-a,.16,d-c),wl)
        for x in(x0,x1,(x0+x1)/2):k.add(B.box(x,1.84,z0,.07,.12,z1-z0),wd)
        for z in(z0,z1,(z0+z1)/2):k.add(B.box((x0+x1)/2,1.84,z-.03,x1-x0+.1,.12,.06),wd)
        v=CH.conifer(5,9);J.hillsfar(70,26,3,('#3f7f42','#6fa850','#a5cb62'),w=160,name='wh1',k=5.);J.hillsfar(600,190,6,('#4f86a0','#77a8bc','#a6cbd6'),w=1800,name='wh2',k=7.)
    else:k.add(B.box(0,1.9,0,8,.16,3.4),wl)
    fl=slatem('stf',('#7f8d8c','#a0aba6','#c2c9c0'),bw=.7,bh=.7,ax=(1,0,0),ay=(0,1,0),moss=0,jt=.5,bump=.2,rough=.5);k.build('study');fastmesh('stf',np.array([(-5,-6,0),(5,-6,0),(5,2,0),(-5,2,0)],float),np.array([(0,1,2,3)]),fl,False);D.sun(44,232,3.4,(1,.95,.86));M.area((-1.8,-2.6,2.8),(0,0,1.),(2.2,1.8),70,(1,.97,.92))
def s03(n):
    """he lays out small paintings, one after the other"""
    study(n);table2(1.7,.95,.76);zt=.762;X,Y=0,.94;P=person('gosx');glasses(P);L=local(X,Y,0,0,P.h)
    PT=[('p1',(-.285,.04,.02),(-.58,.36),-9.,'R'),('p4',(.020,.215,.03),(.58,.36),-9.,'L'),('p3',(.300,.01,-.03),(.50,.30),-.22,'L'),('p2',(-.01,-.065,-.02),(-.58,.36),.55,'R')];O=[]
    for a,(x,y,r),s0,t0,S_ in PT:w,h_=W.STILLS[a];q=sheetm('pt'+a,w,h_,pagem('pm'+a,a),.004);q.rotation_euler.z=r;b=B.mesh('pb'+a,*B.box(0,0,-.003,w+.012,h_+.012,.0025),PL('mount','#efe3c4',.9));b.parent=q;O.append((q,w,h_))
    def pos(j,t):
        a,(x,y,r),s0,t0,S_=PT[j];k=S01((t-t0)/.55);return V((x,y,zt+.004+.002*j)).lerp(V((s0[0],s0[1],zt+.03)),1-k)+V((0,0,.10*math.sin(k*math.pi))),k
    for f in range(1,n+1):
        for j,(q,w,h_) in enumerate(O):p_,k=pos(j,sec(f));q.location=p_;q.keyframe_insert('location',frame=f)
    def fn(p,i,m,T_):
        t=sec(i+1);lean(p,34);tg={}
        for j,(a,(x,y,r),s0,t0,S_) in enumerate(PT):
            h_=O[j][2];w=O[j][1]
            if t>=t0-.25 and t<t0+.95:tg[S_]=(j,t)
        for S_,x in(('R',-1),('L',1)):
            rest=V((x*.40,.34,zt+.02))
            if S_ in tg:
                j,_=tg[S_];p_,k=pos(j,t);g=p_+V((x*O[j][1]*.30*(-1 if j==1 else 1) if j!=3 else -O[j][1]*.28,O[j][2]/2-.012,.004));a=S01((t-PT[j][3]+.25)/.30)*(1-S01((t-PT[j][3]-.68)/.25));g=rest.lerp(g,a)
            else:g=rest;a=0
            pinch(p,S_,L(g+V((0,0,.004))),(0,-.35,.85),(0,-.75,-.65),c=.42)
        p.look(L(V((.1*math.sin(t*1.2),-.05,.78))),.9)
    P.root.location=(X,Y,0);bpy.context.view_layer.update();act(P,1,n,fn,.15);expr(P,[(1,.2),(n,.9)]);shoot(n,lambda u,i:(mx((.02,-.75,2.12),(-.02,-.34,1.76),u),mx((0,.14,.80),(0,.035,.77),u),30))
def s04(n):
    """he holds one up to us, turns it over: the back is empty"""
    study(n);table2(1.7,.8,.76).location=(0,-.35,0);k0=.42
    for i,(a,x,y,r) in enumerate((('p4',-.42,-.44,.1),('p3',.45,-.42,-.12),('p2',.02,-.58,.03))):q=sheetm('pt'+a,*W.STILLS[a],pagem('pm'+a,a),.004);q.location=(x,y,.766);q.rotation_euler.z=r
    w,h_=.30,.40;R=empty('pic');a_=sheetm('pf',w,h_,pagem('pm1','p1'),.0);a_.parent=R;a_.rotation_euler=(math.pi/2,0,0);a_.location=(0,-.0022,0);b_=sheetm('pbk',w,h_,pagem('pbk',None),.0);b_.parent=R;b_.rotation_euler=(-math.pi/2,0,0);b_.location=(0,.0022,0);e=B.mesh('pe',*B.box(0,0,-h_/2,w,.003,h_),PL('mount','#efe3c4',.9));e.parent=R;S_=math.radians;P=person('gosx');glasses(P);give(P,R)
    tu=lambda t:S01((t-.62)/.62)
    def fn(p,i,L):
        t=sec(i+1);k=tu(t);breathe(p,t);c=V((0,-.43-.05*math.sin(k*math.pi),1.20));put(P,R,i,c,(math.pi*k-.10*(1-k)+.06*k,0,0));dr=S01((t-1.95)/.3);p.look(V((0,-.5,1.20)).lerp(V((.0,-3,1.52)),dr*(1-0)),.95);p.face(0,0,0,0,9*S01((t-1.5)/.3));p.add('head',Ry(5*math.sin((t-2.1)*9)*S01((t-2.0)/.15)*(1-S01((t-2.65)/.15))) if 0 else Rz(7*math.sin((t-2.05)*10)*S01((t-2.05)/.1)*(1-S01((t-2.7)/.15))))
        for S2,x in H.SD:
            a=math.pi*k;up=V((-x*.15,-.25*math.sin(a)*0-.30,.90));fist(p,S2,c+V((x*(w/2+.004),0,-.02)),.62,(-x*.10,-.15,1),(-x*.55,-.80,0),(x*.8,.3,-.8))
    P_=P;P.root.location=(0,.42,0);bpy.context.view_layer.update();L=local(0,.42,0,0,P.h);act(P,1,n,lambda p,i,m,T_:fn(p,i,L),.15);expr(P,[(1,.8),(22,.7),(40,0),(n,0)]);expr(P,[(1,0),(34,0),(50,.9),(n,1.)],'worry');shoot(n,lambda u,i:(mx((.62,-1.72,1.46),(-.10,-1.42,1.42),u),mx((.02,.1,1.27),(0,.1,1.27),u),31))
def s05(n):
    """a brush comes up out of the glass of water; behind it his eyes"""
    study(n);table2(1.7,.8,.76).location=(0,-.35,0);paintjar(.14,-.50,.762);g=tumbler('wgl','#7fb4c0');g.location=(-.06,-.46,.762);g.scale=(1.25,)*3;P=person('gosx');glasses(P);br=give(P,brushobj());sh_=sheetm('pg1',.24,.32,pagem('pmb'),.004);sh_.location=(.22,-.24,.766);sh_.rotation_euler.z=-.2
    def fn(p,i,L):
        t=sec(i+1);lean(p,13);k=S01((t-.15)/.75);c=V((-.045,-.455,.80)).lerp(V((-.035,-.30,1.245)),k);d=V((.10*(1-k)-.25*k,.10+.15*k,1)).normalized();h=c+d*.125;pinch(p,'R',L(h),(.25,.1,.8),(.5,-.65,-.45),c=.40);put(P,br,i,L(c),d.to_track_quat('Z','Y'));palm(p,'L',L(V((.30,-.10,.79))),(-.2,-1,-.05),False,.10);p.look(L(c+V((0,-.05,.08))).lerp(V((.10,-3,1.60)),S01((t-1.05)/.25)),.9);p.face(0,0,0,0,7*S01((t-1.0)/.3))
    P.root.location=(0,.22,0);bpy.context.view_layer.update();L=local(0,.22,0,0,P.h);act(P,1,n,lambda p,i,m,T_:fn(p,i,L),.1);face(0,.1,1.5,7.,-.4);shoot(n,lambda u,i:(mx((-.20,-1.22,.98),(.10,-1.32,1.43),u),mx((-.05,-.44,.90),(.0,-.1,1.40),u),mx((44,0,0),(33,0,0),u)[0]),fstop=5.6,focus=lambda i:mx((-.05,-.42,.95),(0,.12,1.5),S01((sec(i)-.55)/.5)),e=lambda k:S01(min(1,k/.72))*.94+.06*k)
# ================= he leaves the office =================
def s06(n):
    """the file is shut, the bag is on his shoulder, he walks out of the door"""
    sky(elev=44,az=206);k=K();wl=plasterm('ofw',('#cf9f45','#e2b964','#f0d28c'));out=plasterm('ofo',('#6fb09c','#93c9b4','#b7decb'));wd=M.wood('ofd','#4f5f52');dx,dw,dh=.05,.62,2.25
    k.add(B.box(-2.4,-1.5,0,5.1-2*dw,.20,3.3),out) if 0 else None
    for a,b_,c,d in((-4,dx-dw,0,3.4),(dx+dw,4,0,3.4),(dx-dw,dx+dw,dh,3.4)):k.add(B.box((a+b_)/2,-1.5,c,b_-a,.20,d-c),out)
    for x in(dx-dw-.04,dx+dw+.04):k.add(B.box(x,-1.62,0,.12,.10,dh+.06),wd)
    k.add(B.box(dx,-1.62,dh-.02,2*dw+.2,.10,.12),wd);k.add(B.box(0,2.6,0,8,.2,3.4),wl);k.add(B.box(-2.6,.5,0,.2,4.4,3.4),wl);k.add(B.box(2.6,.5,0,.2,4.4,3.4),wl);k.add(B.box(0,.5,3.3,6,4.6,.1),PL('ofc','#d9dfd2',.9))
    for s_ in(-1,1):o=K();o.add(B.box(s_*.30,0,0,.60,.05,dh-.05),PL('ofleaf','#5f8a7f',.6));[o.add(B.box(s_*.30,-.03,z,.42,.02,.8),PL('ofleaf2','#7aa597',.6)) for z in(.2,1.2)];q=o.build('leaf');q.location=(dx-s_*dw,-1.45,0);q.rotation_euler.z=s_*math.radians(-98)*-1*-1 if 0 else math.radians(98 if s_>0 else -98)
    k.build('office');fl=slatem('off',('#7f8d8c','#a0aba6','#c2c9c0'),bw=.7,bh=.7,ax=(1,0,0),ay=(0,1,0),moss=0,jt=.5,bump=.2,rough=.5);fastmesh('off',np.array([(-5,-7,0),(5,-7,0),(5,3,0),(-5,3,0)],float),np.array([(0,1,2,3)]),fl,False);table2(1.3,.75,.76).location=(-.62,.62,0);K2=[paperstack(-1.05,.75,.762,26,seed=2),paperstack(-1.06,.42,.762,16,seed=3)];sh=shelf2(1.35,2.3);a,ld=filef();a.location=(-.42,.60,.762);a.rotation_euler.z=-.1;M.area((-.4,-.9,3.0),(-.3,.8,1.),(2.2,1.2),60,(1,.98,.94));M.area((.3,-5.,3.4),(.1,-2,1.3),(2.4,1.6),120,(1,.98,.94))
    for f in range(1,n+1):t=sec(f);key(ld,f,rot=(0,-math.radians(150*(1-S01((t-.20)/.42))),0))
    P=person('gos');glasses(P);k_=24
    def fa(p,i,L):
        t=sec(i+1);c=S01((t-.20)/.42);breathe(p,t);lean(p,12*(1-S01((t-.8)/.25)));th=math.radians(150*(1-c));e=V((-.42-.125,.60,.784))+V((.235*math.cos(th),-.10,.235*math.sin(th)+.012));q=1-S01((t-.80)/.2);palm(p,'R',V((-.25,-.10,.95)).lerp(L(e),max(.0,min(1,q))),(-.1,-1,-.15),False,.10);p.hang('L',8,3,16);p.look(L(V((-.42,.6,.78))).lerp(V((.1,-2,1.5)),S01((t-.72)/.25)),.9)
    def fw(p,i):t=sec(i+1);kk=S01((t-1.0)/.35);strap(p,'R');p.look(V((.05,-2,1.58)),.6)
    staywalk(P,n,.02,.72,0,-38,k_,fa,[(.02,.72,0),(.10,-.4,0),(.05,-2.90,0)],fw);expr(P,[(1,0),(20,0),(40,.9),(n,1.1)]);shoot(n,lambda u,i:(mx((.55,-2.1,1.50),(-.22,-5.35,1.42),u),mx((-.18,.7,1.18),(.04,-2.2,1.32),u),30))
def shelf2(x,y):
    """office shelf: grey-green files in bundles"""
    k=K();wd=M.wood('shw','#6a5238');r=random.Random(5)
    for z in(.1,.6,1.1,1.6,2.1):k.add(B.box(x,y,z,1.5,.36,.03),wd)
    for xx in(-.75,.75):k.add(B.box(x+xx,y,0,.05,.36,2.15),wd)
    for z in(.13,.63,1.13,1.63):
        xx=x-.68
        while xx<x+.62:w=r.uniform(.05,.10);k.add(B.box(xx+w/2,y-.02,z,w*.94,.28,r.uniform(.30,.40)),PL('fl%d'%r.randrange(4),('#8fa48a','#a9b59a','#7f97a0','#c9c4a4')[r.randrange(4)],.85));xx+=w
    return k.build('ofshelf')
# ================= a cloth in the sun: what he remembered =================
def clothset(n,play,ox=-1.7,oz=.62,wind=1.,w=3.5,hh=2.35,z0=.50,y=.9,**k):
    sky(elev=42,az=212,rot=.6);pathset(n,nowall=True);valley(n);pinenear([(-5.,10,-1.,8.),(5.6,13,-3.,8.5),(-8,15,-3,9.)]);o=J.purdah(play,n,w=w,hh=hh,at=(0,y,z0),ox=ox,oz=oz,cols=('#dbe2dc','#eef2ec','#fdfef8'),folds=5,amp=.035,emit=.05,rod=False,noband=True,wind=wind,name='sheet',hem=False,**k);q=K();bm=M.wood('bamb','#a9935a');zt=z0+hh+.03
    for x in(-2.0,2.0):q.add(B.tube((x,y+.05,-.1),(x*.985,y+.03,zt+.18),.030,.024,10),bm)
    q.build('poles',True);sweep('rope',[V((-2.0+4*i/16,y+.01,zt+.05-.05*math.sin(i/16*math.pi))) for i in range(17)],.008,PL('ropec','#d9cfae',.9),6);q=K()
    for i in range(6):q.add(B.box(-1.6+i*.64,y-.01,zt-.06,.022,.045,.085),PL('peg','#c79544',.8))
    q.build('pegs');return o
def s07(n):
    clothset(n,'s07',tug=([-1.22,1.45,.05],[(1,0),(13,0),(20,1.),(n,.7)]));P=person('gos');glasses(P);k_=13;X,Y=-1.58,.10
    def fw0(p,i):strap(p,'L')
    def fn(p,i,L):
        t=sec(i+1);breathe(p,t);k=S01((t-.15)/.42);g=L(V((-1.22,.83,1.45)));palm(p,'L',V((.22,-.30,1.10)).lerp(g,k),V((.1,-.3,1)).lerp(L(V((-1.22+.35,1.2,2.2)))-L(V((-1.22,.9,1.45))),k),False,.08);strap(p,'R');p.look(V((.2,-2,1.5)).lerp(L(V((-.9,.9,1.2))),S01((t-.1)/.4)),.9);p.face(0,0,0,0,6*S01((t-.8)/.2))
    P.root.location=(X,Y,0);P.root.rotation_euler=(0,0,math.radians(74));bpy.context.view_layer.update();L=local(X,Y,0,74,P.h);act(P,1,n,lambda p,i,m,T_:fn(p,i,L),.15);expr(P,[(1,0),(20,.2),(n,1.)]);face(X+.3,Y-.3,1.55,10.,.5);shoot(n,lambda u,i:(mx((.10,-4.1,1.20),(-.62,-3.95,1.45),u),mx((-.58,.5,1.34),(-.50,.6,1.36),u),31))
def s08(n):
    clothset(n,'s08',wind=.8);shoot(n,lambda u,i:(mx((-.75,-3.75,1.30),(.10,-3.55,1.66),u),mx((-.10,.9,1.52),(.02,.9,1.66),u),mx((33,0,0),(38,0,0),u)[0]))
def s09(n):
    clothset(n,'s09',wind=.9);P=person('gos');glasses(P);k_=int(1.45*24)
    def fa(p,i,L):t=sec(i+1);breathe(p,t);strap(p,'R');p.hang('L',8,3,16);p.look(L(V((.1+.5*t,.9,1.5))),.9);p.face(0,0,0,0,5)
    def fw(p,i):strap(p,'R');p.look(V((-.3,-2,1.6)),.5)
    staywalk(P,n,1.62,-.35,0,-62,k_,fa,[(1.62,-.35,0),(1.90,-.60,0),(2.38,-.92,0)],fw);expr(P,[(1,.3),(24,.9),(n,1.2)]);face(1.7,-.6,1.55,9.,-.4);shoot(n,lambda u,i:(mx((.10,-4.3,1.70),(1.75,-4.6,1.32),u),mx((.72,.6,1.46),(1.50,.3,1.36),u),30.5))
# ================= the first step: Kurukshetra =================
LAPZ=.30
def deskl(x,y,z=.0,w=.44,d=.60,h=.24,rz=0.):
    """low writing desk of a priest"""
    k=K();wd=M.wood('lowd','#6a4c34');k.add(B.box(0,0,h-.03,w,d,.03),wd)
    for a in(-1,1):k.add(B.box(a*(w/2-.03),0,0,.05,d-.06,h-.03),wd)
    o=k.build('lowdesk');o.location=(x,y,z);o.rotation_euler.z=math.radians(rz);return o
def mat_(x,y,w,d,col='#6f93a0',c2='#e0d8b8'):
    k=K();k.add(B.box(0,0,0,w,d,.018),clothm('mat'+col,col,None,120.));[k.add(B.box(0,e*(d/2-.05),.0005,w*.99,.03,.0185),PL('mats',c2,.9)) for e in(-1,1)];o=k.build('mat');o.location=(x,y,0);return o
def s10(n):
    sky(elev=40,az=226,rot=.5);veranda(n);shelf(n,1.10,1.38,.10,2.6,4,2);shelf(n,3.1,1.38,.10,1.2,4,5) if 0 else None;mat_(.05,-.45,2.5,1.5);pile(1.42,-.75,.018,5,80,3);pile(1.50,-.20,.018,3,95,4);M.area((-1.6,-3.4,2.7),(.1,-.4,.8),(2.2,1.8),85,(1,.97,.92))
    zp=.018+5*.056;K0=V((1.42,-.75,zp));K1=V((.30,-.86,.78));K2=V((-.28,-.72,.55));bk=lambda t:way(t,[(1.05,K0),(1.85,K1),(2.75,K2)]);rz=lambda t:math.radians(80-62*S01((t-1.05)/.8)-10*S01((t-1.9)/.8));o=bahi(1.,'bh')
    for f in range(1,n+1):t=sec(f);key(o,f,loc=bk(t),rot=(0,0,rz(t)))
    def edge(t,a,b):r=rz(t);c,s_=math.cos(r),math.sin(r);return bk(t)+V((a*c-b*s_,a*s_+b*c,0))
    def kp(p,t,L):
        h=S01((t-.6)/.4)*(1-S01((t-2.9)/.35));th=(0,-.2,1)
        for S_,x,a in(('L',1,.12),('R',-1,-.16)):g=L(edge(t,a,.0)+V((0,0,-.006)));k=V((x*.20,-.34,.40));q=k.lerp(g,h);palm(p,S_,q,(x*-.35,-1,.15),True,.10)
        p.look(L(bk(t)+V((0,0,.05))).lerp(L(V((-.85,-.5,1.2))),S01((t-2.4)/.35) if t>1.5 else 1-S01((t-.5)/.3)),.85);p.add('chest',Rz(18*S01((t-.6)/.45)*(1-S01((t-1.5)/.6))));p.face(.1)
    def go(p,t,L):
        k=S01((t-1.9)/.55);b=S01((t-3.1)/.35);breathe(p,t);nm=1-S01((t-.75)/.3)
        for S_,x,a in(('R',-1,-.17),('L',1,.10)):
            q=L(edge(max(t,2.55),a,.0)+V((0,0,-.006)))
            if t<1.05:Q=V((x*.016,-.235,1.06-.33));palm(p,S_,Q.lerp(V((x*.24,-.33,.36)),1-nm),V((0,-.55,1)).lerp(V((x*.2,-1,-.2)),1-nm),False,.04)
            else:palm(p,S_,V((x*.24,-.33,.36)).lerp(q,k),(-x*.35,-1,.15),True,.10)
        p.add('spine',Rx(10*nm*S01((t-.1)/.3)));p.look(L(V((.55,-.3,1.2))).lerp(L(bk(t)),S01((t-1.2)/.4)),.88);p.face(0)
    P=sitter('kp',.72,-.42,-52,n,kp,.018);expr(P,[(1,.6),(n,.9)]);P=sitter('gosf',-.80,-.50,52,n,go,.018);expr(P,[(1,.3),(60,.5),(n,1.1)]);face(.3,-1.1,1.2,7.,0);shoot(n,lambda u,i:(mx((-1.25,-5.0,1.95),(.06,-3.75,1.15),u),mx((.10,.2,1.05),(.02,-.4,.86),u),mx((29,0,0),(31,0,0),u)[0]))
def reader(n,fn,near='ga',far='gb',turn=(),x=0.,y=.72,light=True,**k):
    """he sits behind a low desk with the long register open in front of him; camera looks to +y"""
    veranda(n);shelf(n,1.10,1.38,.10,2.6,4,2);mat_(0,.35,1.6,1.9);deskl(0,-.02,.018,.44,1.02,.22);b=bahiopen(n,near,far,turn=turn,**k);b.location=(0,-.02,.240);P=sitter('gosf',x,y,0,n,fn,.018);return P,b
TIP=lambda a,L=.494:(-L*math.cos(math.pi*a),L*math.sin(math.pi*a)*.90)
def s11(n):
    """three days in one sweep of light: leaves go over, glasses of tea pile up"""
    sun=sky(elev=30,az=248,rot=.5);ts=[.12,.84,1.56];f_=[(lambda t,a=a:1-S01((t-a)/.56)) for a in ts]
    for f in range(1,n+1):q=S01((f-1)/(n-1));a=math.radians(252-104*q);e=math.radians(30+20*math.sin(q*math.pi));sun.rotation_euler=V((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))).to_track_quat('Z','Y').to_euler();sun.keyframe_insert('rotation_euler',frame=f)
    def fn(p,t,L):
        tr=S01((t-2.12)/.25);g=None
        for a,q in zip(ts,f_):
            if a-.16<t<a+.62:g=(a,q)
        lf=V((.30,-.30,.33));palm(p,'L',lf,(-.1,-1,-.2),False,.10);r0=V((-.26,-.34,.36))
        if g and not tr:
            a,q=g;k=q(t);ty,tz=TIP(k);kk=max(k,.44);ty,tz=TIP(kk);h=V((-.05,-.02+ty,.265+tz));w=S01((t-a+.16)/.14)*(1-S01((t-a-.30)/.22));pinch(p,'R',r0.lerp(L(h),w),(.2,-.2,.9),(.25,-.85,-.45),c=.42)
        else:Qh,Xh=p.g('head');palm(p,'R',r0,(.1,-1,-.2),False,.12)
        p.add('spine',Rx(6*tr));p.look(L(V((0,-.1,.26))).lerp(V((-.15,-2.,1.05)),S01((t-2.12)/.3)),.95);p.face(.75*tr*(1-0)*S01((t-2.2)/.2)*.7,0,-5,0,3)
        if tr:p.add('head',Rz(8*math.sin((t-2.25)*9)*S01((t-2.25)/.12)))
    P,b=reader(n,fn,'ga','gb',turn=f_,turnart=('gc','gb','ga'));expr(P,[(1,0),(40,.3),(n,1.)],'worry')
    for i,(x,y_,a) in enumerate(((.42,.05,.25),(.52,-.06,.80),(.43,-.15,1.30),(.55,-.24,1.75),(.44,-.33,2.10))):
        o=tumbler('tg%d'%i);o.location=(x,y_,.018);o.scale=(1.35,)*3
        for f in range(1,n+1):o.scale=(max(.001,1.35*S01((sec(f)-a)/.16)),)*3;o.keyframe_insert('scale',frame=f)
    M.area((-1.2,-2.8,2.4),(0,.3,.8),(2.,1.6),40,(1,.97,.92));face(0,.5,1.1,6.,-.3);shoot(n,lambda u,i:(mx((-.95,-1.95,1.75),(.42,-1.80,1.30),u),mx((.04,.15,.66),(.03,.35,.76),u),30))
def s12(n):
    """the finger runs down the page and stops at five lines"""
    sky(elev=46,az=222,rot=.5);zt=.262+.006
    def fn(p,t,L):
        k=S01((t-.05)/.95);y_=.02-.150*k;g=V((.030+.012*math.sin(t*7)*(1-k)-.045*S01((t-.55)/.45)+.10*S01((t-1.25)/.5),-.02+y_,zt+.0075-.0045*S01((t-1.0)/.08)));p.add('spine',Rx(26));p.add('chest',Rx(14));pointat(p,'R',L(g),V((.10,-1,-.42)).normalized());palm(p,'L',L(V((.19,.20,zt+.01))),(-.25,-1,-.1),False,.12);p.look(L(V((0,-.25,.26))),.95)
    P,b=reader(n,fn,'gf','gb',y=.62);fine(P);M.area((-.9,-1.2,1.6),(0,-.3,.3),(1.2,1.),24,(1,.97,.92));shoot(n,lambda u,i:(mx((-.10,-.50,1.06),(.03,-.56,.80),u),mx((0,-.16,.27),(.005,-.300,.27),u),33),fstop=9.,near=.01,focus=lambda i:(0,-.28,.27))
def s13(n):
    """he holds the page up to us: five painters stand up out of the five lines"""
    sky(elev=44,az=222,rot=.5);veranda(n);shelf(n,1.10,1.38,.10,2.6,4,2);mat_(0,.35,1.6,1.9);sc=1.16;R=empty('held');k=K();k.add(B.box(0,0,-.030,PW+.014,PH+.014,.008),redm());k.add(B.box(0,0,-.022,PW-.004,PH-.004,.020),B.ground('leaves',('#c9b688','#e4d4a8','#f4e9c8'),60.,.3,.001,fine=3));k.build('hb').parent=R;q=sheetm('hp',PW,PH,pagem('hpm','s13',n,emit=.05),.003);q.parent=R;q.location.z=.0005;P=person('gosf');glasses(P);give(P,R);R.scale=(sc/P.h,)*3;X,Y=0,.55
    def fn(p,i,L):
        t=sec(i+1);crossleg(p,4,.125);breathe(p,t);c=V((0,-.400,.488+.008*math.sin(t*1.7)));a=math.radians(90-13);put(P,R,i,L(V((X,Y,.018))+c),(a,0,0));p.look(V((0,-1.,.95)).lerp(V((.0,-3,1.18)),S01((t-1.9)/.4)),.95);p.face(0,0,-6*(1-S01((t-1.9)/.4)),0,6*S01((t-.3)/.3));w=(PW+.014)*sc/2
        for S_,x in H.SD:fist(p,S_,L(V((X,Y,.018))+c+V((x*(w+.002),.012,-.075))),.60,(-x*.10,-.10,1),(-x*.55,-.80,0),(x*.9,.3,-.6))
    P.root.location=(X,Y,.018);bpy.context.view_layer.update();L=local(X,Y,.018,0,P.h);act(P,1,n,lambda p,i,m,T_:fn(p,i,L),.15);expr(P,[(1,.2),(20,.5),(50,1.2),(n,1.5)]);M.area((-1.0,-2.6,2.0),(0,.2,.8),(1.8,1.5),42,(1,.97,.92));shoot(n,lambda u,i:(orb((0,.20,.80),-26+44*u,1.5+3*u,1.52+.34*S01((u-.5)/.5)),mx((0,.2,.62),(0,.3,.80),S01(u*1.3)),33))
# ================= the second step: four quick places =================
def s14(n):
    sky(elev=42,az=208,rot=.1);pathset(n,nowall=True,grass=True);valley(n);pinenear([(-6.5,7.5,-2.6,9.),(8.5,12,-3,9.5),(5.4,6.5,-2.4,7.)]);R=bus(n);P=person('gos');glasses(P);rz=math.radians(-38)
    for f in range(1,n+2):t=sec(f);key(R,f,loc=(-2.6+2.9*t,2.2-3.6*t+.0,0),rot=(.004*math.sin(t*19),.006*math.sin(t*23),math.radians(39)))
    D.linear(R);P.root.location=(-4,-40,0);P.body.hide_render=True;[setattr(c,'hide_render',True) for c in P.arm.children];C.dust if 0 else None;shoot(n,lambda u,i:(mx((1.15,-7.6,.70),(1.05,-8.7,1.05),u),mx((-.9,-1.5,1.60),(.55,-2.6,1.45),u),28.5),e=lambda k:k)
def s15(n):
    sky(elev=42,az=212,rot=.4);zw=ghat(n,13);P=person('gos');glasses(P);run_,ri=.42,.17;v=1.15;y0=2.45
    def fn(p,i):strap(p,'R');p.look(V((.15,-2,1.62)),.6)
    zz=lambda y:-max(0,(y-.02)/run_)*ri+.115;walk(P,n,[(-.45,y0,zz(y0)),(-.15,y0-v*n/24,zz(y0-v*n/24))],fn);bells(n,1.55,.9);shoot(n,lambda u,i:(mx((.85,-1.75,2.15),(.55,-1.55,2.0),u),mx((-.10,2,.42),(-.06,2,.62),u),30),e=lambda k:k)
def bells(n,x,y):
    """a stone post with a brass bell that swings, a small flag"""
    k=K();st=slatem('ghm');k.add(B.box(x,y,-.4,.24,.24,2.6),st);k.add(B.box(x-.35,y,2.14,.95,.10,.10),st);k.build('bpost');o=B.mesh('bell',*B.lathe(0,0,[(.10,-.20),(.095,-.17),(.065,-.10),(.055,-.03),(.02,0)],24),PL('urnb','#c9973c',.28,.9),True);o.location=(x-.62,y,2.08)
    for f in range(1,n+2):key(o,f,rot=(0,.35*math.sin(sec(f)*6),0))
def s16(n):
    """a boat at first light"""
    sky(elev=17,az=236,strength=4.6,rot=1.1,D_=700);bpy.data.objects['sun'].data.color=(1,.80,.56);J.water(n,0,500,-60,900,'bw',.9,deep='#1f6f80',mid='#4fa3a8',lo='#b9dcd6',foam=.10);o=J.rboat(1.);R=empty('bt');o.parent=R;V_=1.3
    for f in range(1,n+2):t=sec(f);key(R,f,loc=(V_*t,0,-.12+.02*math.sin(t*2.1)),rot=(.02*math.sin(t*1.7),.012*math.sin(t*1.3+1),0))
    k=K();k.add(B.box(.35,0,.24,.34,1.2,.30),M.wood('bst','#6a4c34'));q=k.build('seatb');q.parent=R
    def fn(p,i,L):stool(p,.32,5,-.02);knee(p,'L',.14,-.30,.60);strap(p,'R');p.look(V((.5,-2,1.25)),.7);p.face(0)
    P=man('gos',.35,-.02,.24,18,n,fn,amt=.1);glasses(P);P.root.parent=R;pl=B.mesh('pole',*B.tube((0,0,-1.6),(0,0,2.5),.020,.016,10),M.wood('bamb','#a9935a'),True);X,Y=-1.75,.05;P=person('mal',sash='#4f6a68',turban='#a8b0a0');give(P,pl);P.root.parent=R;P.root.location=(X,Y,.26);P.root.rotation_euler=(0,0,math.radians(-14))
    def fb_(p,i,m,T_):
        t=sec(i+1);a=math.sin(t*2.4);lean(p,8+7*a);d=V((-.12,-.20-.10*a,1)).normalized();c=V((.02,-.36-.05*a,1.10));fist(p,'L',c+d*.22,.85,tuple(d),(-.5,-.6,0));fist(p,'R',c-d*.16,.85,tuple(d),(.5,-.6,0));put(P,pl,i,c-d*.1,d.to_track_quat('Z','X'));p.look(V((-.2,-2,1.3)),.6)
    act(P,1,n,fb_,.2);J.trees_far(n,95,-90,110,60,s=(8,15),z=0);J.hillsfar(420,90,3,('#4f7f86','#6f9fa4','#94bcb8'),w=1200,name='h1');C.birds(n,(6,40,9),4,v=(2.4,.5,.1),s=.6);shoot(n,lambda u,i:(V((.35+V_*sec(i)*.8,-4.9,1.10)),V((-.55+V_*sec(i)*.9,0,1.12)),31),e=lambda k:k)
def s17(n):
    """snow on the road: the same bag"""
    sky(elev=30,az=224,strength=4.2,fill=.72,rot=.9);valley(n,1.,trees=1800);m=B.ground('snw',('#c9dbea','#e9f1f8','#ffffff'),.5,.7,.05);X,Y=np.meshgrid(np.linspace(-14,20,150),np.linspace(-9,4,80));tr=np.exp(-((X*.55+Y*.84+.1)/.36)**2)*0+np.exp(-((X-.25*Y-.1)/.34)**2);fastmesh('snow',np.stack([X,Y,.10*fb(X*.35,Y*.35,o=4,s=2)+.05-.07*tr+.02*tr*fb(X*3,Y*3,o=3,s=5)-3.*S(Y,2.4,3.9)],-1).reshape(-1,3),gridf(150,80),m,True);h=khouse(1,6.5,4.6,1.,False);h.location=(-4.9,6.,-1.6);h.rotation_euler.z=.25;pinenear([(3.1,5.,-2.2,7.5),(5.4,8,-3.4,9.)])
    P=person('gos');glasses(P);sc=K();v,f=H.ring((0,.008,1.452),(0,-.18,1),.070,.030,40,12);sc.add((v.tolist(),f.tolist()),clothm('scarf','#6f93a0',None,300.));sc.add(B.box(.055,-.150,1.13,.070,.022,.30),clothm('scarf','#6f93a0',None,300.));o=sc.build('scarf',True);onbone(P,o,'chest')
    def fn(p,i):strap(p,'R');lean_=4;p.add('spine',Rx(5));p.look(V((.1,-2,1.5)),.6)
    walk(P,n,[(-.25,1.10,.05),(.0,-.02,.05)],fn);r=random.Random(3);fl=B.mesh('flk',*B.ball(0,0,0,.016,n=6,m=4),PL('noairflk','#ffffff',.9),True);fl.hide_render=True
    for i in range(110):
        q=B.link(bpy.data.objects.new('fk',fl.data));q.visible_shadow=False;a=V((r.choice((-1,1))*r.uniform(.75,2.6)-.25,r.uniform(-2.6,3.5),r.uniform(0,4.2)));q.location=a;q.keyframe_insert('location',frame=1);q.location=a+V((.5,-.1,-1.1))*(n/24);q.keyframe_insert('location',frame=n+1);D.linear(q)
    shoot(n,lambda u,i:(mx((-.62,-3.5,.70),(-.42,-3.25,.86),u),mx((.02,.5,1.16),(.04,.3,1.20),u),30),e=lambda k:k)
# ================= names join, a tree grows =================
TS=.74;TX,TZ=-1.38,.16                                           # size and lower left corner of the tree on the wall
tp=lambda x,y:V((TX+x*TS,1.0,TZ-y*TS))
SL=lambda x,y:(x+(.42 if x<3 else .0),y-(.10 if x<3 else -.24))                     # the paper hangs beside the painted person
NODES=[(2.10,-.78),(1.22,-1.72),(2.28,-1.98),(.72,-2.86),(1.72,-3.05),(3.20,-2.42)];LINKS=[(0,1),(0,2),(1,3),(1,4),(2,5)]
def wallroom(n,play):
    indoor(.60);z=TS*4.2;wl=plasterm('trw',('#cf8f80','#e4ae9b','#f2ccb8'),play,n,(TX,1.0,TZ),(z,z),emit=.04);k=K();X,Z=np.meshgrid(np.linspace(-4,4,60),np.linspace(0,8.,66));fastmesh('tw',np.stack([X,1.0-.02*np.abs(fb(X*.6,Z*.6,o=3,s=3)),Z],-1).reshape(-1,3),gridf(60,66),wl,True);fl=M.wood('trf','#6f6250');fastmesh('tf',np.array([(-5,-7,0),(5,-7,0),(5,1,0),(-5,1,0)],float),np.array([(0,1,2,3)]),fl,False);k.add(B.box(0,.97,0,8,.03,.12),M.wood('shw','#6a5238'));k.build('skirting');D.sun(40,226,3.6,(1,.95,.86));M.area((-1.6,-3.,2.8),(0,.9,1.5),(2.2,1.8),60,(1,.97,.92))
def slip(x,y,i,w=.17,h_=.115,name='sl'):
    x,y=SL(x,y)
    q=sheetm(name,w,h_,pagem('slm','sl' if i!=5 else None) if i!=5 else pagem('slb'),.003);q.rotation_euler=(math.pi/2,.05*math.sin(i*2.3),0);p=tp(x,y);q.location=p+V((0,-.030,0));k=K();k.add(B.ball(0,h_/2-.014,.006,.0075,n=10,m=8),PL('pinh','#e2ac3a',.3,.6));o=k.build('pn',True);o.parent=q;return q
def threads(n,t0=None,full=False):
    """cotton thread from slip to slip, drawn tight one after the other"""
    for j,(a,b) in enumerate(LINKS):
        A,B_=tp(*SL(*NODES[a]))+V((0,-.045,.040)),tp(*SL(*NODES[b]))+V((0,-.045,.040));o=B.mesh('thr',*B.tube((0,0,0),(0,0,1),.0042,n=6),PL('thrd','#f6f0dc',.8),True);d=B_-A;o.location=A;o.rotation_mode='QUATERNION';o.rotation_quaternion=d.to_track_quat('Z','Y')
        for f in range(1,n+1):k=1. if full else S01((sec(f)-t0[j])/.30);o.scale=(1,1,max(.001,d.length*k));o.keyframe_insert('scale',frame=f)
def turner(kind,x,y,rzf,n,fn,amt=.15):
    """somebody who turns on the spot: rzf(t) in degrees. fn(p,i,L) with L for the heading of that frame"""
    P=person(kind);glasses(P) if kind[:3]=='gos' else None;P.root.location=(x,y,0);act(P,1,n,lambda p,i,m,T_:fn(p,i,local(x,y,0,rzf(sec(i+1)),P.h)),amt)
    for f in range(1,n+1):key(P.root,f,loc=(x,y,0),rot=(0,0,math.radians(rzf(sec(f)))))
    return P
def s18(n):
    wallroom(n,'s18');[slip(x,y,i) for i,(x,y) in enumerate(NODES)];threads(n,[.30,.45,.85,1.0,1.25]);X,Y=-.92,.46;tg=tp(*SL(*NODES[1]))+V((0,-.04,.045))
    def fn(p,i,L):
        t=sec(i+1);breathe(p,t);k=1-S01((t-.55)/.35);b=.010*math.sin(min(1,max(0,(t-.1)/.25))*math.pi);pinch(p,'L',V((.20,-.30,1.16)).lerp(L(tg+V((0,-.012+b,0))),k),(-.2,-.2,.9),(-.1,-.95,.1),c=.42);p.hang('R',8,3,16);p.look(L(tg).lerp(L(V((.25,.7,1.75))),S01((t-.7)/.5)),.92);p.face(0,0,0,0,7*S01((t-1.)/.3))
    P=turner('gosx',X,Y,lambda t:112-46*S01((t-.62)/.7),n,fn);expr(P,[(1,.2),(24,.5),(50,1.3),(n,1.4)]);face(X,Y-.2,1.5,9.,1.0);shoot(n,lambda u,i:(mx((-.95,-2.35,1.50),(.16,-3.75,1.42),S01(u*1.1)),mx((-.52,.9,1.42),(.10,.9,1.50),S01(u*1.1)),mx((34,0,0),(31,0,0),u)[0]))
def s19(n):
    """the empty branch. he sits there, and turns his back"""
    wallroom(n,'s19');[slip(x,y,i) for i,(x,y) in enumerate(NODES)];threads(n,full=True);X,Y=-.62,-.25
    def fn(p,i,L):t=sec(i+1);breathe(p,t);p.hang('L',7,3,15);p.hang('R',7,3,15);h=S01((t-.25)/.5)*(1-S01((t-2.0)/.4));palm(p,'L',V((.24,-.30,1.05)).lerp(L(V((-.02,.12,1.58))),h),(.1,-1,.25),True,.12);p.look(L(tp(3.2,-2.75)),.95);p.face(0,0,0,0,7*(1-S01((t-2.1)/.2)));p.add('spine',Rx(5*S01((t-2.15)/.3)))
    P=man('gosx',X,Y,0,72,n,fn,amt=.15);glasses(P);expr(P,[(1,.6),(40,.5),(58,0),(n,0)]);expr(P,[(1,0),(50,0),(64,.9),(n,1.)],'worry');face(X+.2,Y-.3,1.5,8.,.9);shoot(n,lambda u,i:(mx((-.30,-3.9,1.15),(.42,-3.30,1.50),u),mx((.10,.9,1.52),(.17,.9,1.66),u),33))
# ================= Haridwar: nothing =================
def s20(n):
    sky(elev=42,az=214,rot=.2);ghat(n,11,y0=.55);bells(n,1.75,.5);X1,X2=-.42,.50
    def hp(p,t,L):
        k=S01((t-.45)/.45);breathe(p,t)
        p.hang('L',9,3,16);palm(p,'R',V((-.16,-.22,.98)).lerp(V((-.06,-.20,1.20)),k),V((.2,-1,.2)).lerp(V((.75,-.25,.45)),k),False,.14)
        p.look(L(V((X1,-.3,1.5))),.8);p.add('head',Rz(9*math.sin((t-.7)*7.5)*S01((t-.7)/.12)*(1-S01((t-1.9)/.2))));p.face(.05);p.add('spine',Rx(3*k))
    P=man('hp',X2,-.05,0,-32,n,lambda p,i,L:hp(p,sec(i+1),L),amt=.2);expr(P,[(1,0),(20,.5),(n,.6)],'worry')
    nb=None;P=person('gos');glasses(P);a=K();a.add(B.box(0,.0,0,.110,.150,.006),PL('nbcov','#35525c',.6));a.add(B.box(0,0,.006,.102,.142,.005),PL('nbp2','#f3ecd8',.9));A_=a.build('nba');give(P,A_);a=K();a.add(B.box(.055,0,0,.110,.150,.005),PL('nbcov','#35525c',.6));a.add(B.box(.055,0,-.004,.102,.142,.004),PL('nbp2','#f3ecd8',.9));Bn=a.build('nbb');Bn.parent=A_;Bn.location=(-.055,0,.0125)
    for f in range(1,n+1):t=sec(f);key(Bn,f,rot=(0,-math.radians(168*(1-S01((t-1.55)/.45))),0))
    def go(p,i,L):
        t=sec(i+1);breathe(p,t,1.);c=V((.06,-.34,1.12));Q=p.handq('L',V((-.35,-.45,.55)),V((-.75,-.55,-.10)));p.arm('L',c+V((.055,.055,-.045)),Q,V((.8,.4,-.7)));p.curl('L',.30,thumb=.25);put(P,A_,i,c,(.45,0,0));th=math.radians(168*(1-S01((t-1.55)/.45)));e=c+V((-.055+.105*math.cos(th),-.01,.012+.105*math.sin(th)));k=S01((t-1.3)/.25);palm(p,'R',V((-.20,-.30,1.05)).lerp(e+V((-.02,0,.014)),k),V((.3,-1,0)),False,.12);d=S01((t-1.75)/.3);p.look(L(V((X2,-.3,1.5))).lerp(V((.1,-.9,1.05)),d),.85);p.face(.15*d,0,-4*d)
    X,Y=X1,-.10;P.root.location=(X,Y,0);P.root.rotation_euler=(0,0,math.radians(31));bpy.context.view_layer.update();L=local(X,Y,0,31,P.h);act(P,1,n,lambda p,i,m,T_:go(p,i,L),.15);expr(P,[(1,.4),(24,0),(n,0)]);expr(P,[(1,0),(24,.2),(44,.9),(n,1.)],'worry');face(0,-.5,1.5,8.,0);shoot(n,lambda u,i:(mx((.85,-2.95,1.46),(-.45,-2.75,1.44),u),mx((.05,.2,1.22),(.05,.2,1.24),u),31))
# ================= one evening =================
def s21(n):
    """blue hour: a guest house, one warm window, and somebody on the path"""
    dusk();pathset(n,nowall=True);valley(n,trees=1800,village=True);h=khouse(2,7.,4.8,0,False);h.location=(.35,4.9,.02);h.rotation_euler.z=-.12;wn=PL('noairwin','#ffb45a',.5,emit=3.2);k=K()
    k.add(B.box(1.96,-2.475,2.77,.88,.02,1.06),wn);[k.add(B.box(1.96+x,-2.49,2.77,.05,.03,1.06),PL('hdk','#22282c',.9)) for x in(0,)];k.add(B.box(1.96,-2.49,3.28,.88,.03,.05),PL('hdk','#22282c',.9));q=k.build('win');q.parent=h;warm((2.3,1.5,3.3),110,.2);warm((1.6,.9,1.3),34,.2);pinenear([(-5.2,7,-2.6,10.),(7.4,7,-2.4,9.),(-2.6,11,-3.4,9.)]);P=person('hp');b=give(P,bundle());R,l=lampobj('hl',20);give(P,R)
    def fn(p,i):
        t=sec(i+1);c=V((-.225,-.055,1.085));put(P,b,i,c,(0,math.radians(6),math.radians(84)) if 0 else (math.radians(82),math.radians(0),math.radians(82)));armwrap(p,'R',c);g=V((.27,-.26,1.00));fist(p,'L',g,.86,(0,-1,.1),(0,-.1,-1),(.8,.5,-.6));put(P,R,i,g+V((0,0,-.30)),(.05*math.sin(t*6),0,0));p.look(V((.15,-2,1.5)),.6)
    hk=K();hk.add(D.torus(.055,.004,20,6),PL('ironn','#2a2a2c',.5,.6));o=hk.build('ring');o.rotation_euler.x=math.pi/2;o.location=(0,0,.245);o.parent=R;walk(P,n,[(-1.75,.75,0),(.35,-.95,0)],fn);face(-.4,-.8,1.5,5.,.3,(.75,.85,1.));M.area((-1.6,-4.6,2.6),(-.3,0,1.),(2.,1.6),46,(.62,.74,1.));shoot(n,lambda u,i:(mx((-.95,-5.9,1.05),(.42,-4.35,1.32),u),mx((.10,1,1.95),(.12,.3,1.55),u),29))
def armwrap(p,S_,c):
    """a long parcel held under the arm: forearm below and in front of it, hand flat on its front"""
    x=1 if S_=='L' else -1;g=c+V((-x*.005,-.115,-.055));Q=p.handq(S_,V((0,-.25,1)),V((-x*.55,-.45,.35)));p.arm(S_,p.gripwr(S_,c+V((-x*.03,-.145,-.03)),Q),Q,V((x*.75,.6,-.6)));p.curl(S_,.30,thumb=.25)
GX=.55
def guest(n,play=None,fplay=None,size=None,fsize=None,light=True,door=True,wallcols=('#8796ad','#a7b6c8','#c9d6e0'),ox=-2.2,oz=.6,emit=.0,lit=None,fo=(0,0),hh=6.2,night=True):
    """the guest-house room: blue-grey limewash, a door that looks into the dusk, a lamp"""
    if night:dusk(strength=.5,fill=.30,az=20,elev=18)
    wl=plasterm('gsw',wallcols,play,n,(ox,2.0,oz),size,emit=emit,lit=lit);k=K();x0,x1,z1=GX,GX+1.0,2.15
    X,Z=np.meshgrid(np.arange(-5,5.01,.05),np.arange(0,hh,.05));nx,nz=X.shape[1],X.shape[0];f=gridf(nx,nz);cx=X.ravel()[f].mean(1);cz=Z.ravel()[f].mean(1);ok=~((cx>x0)&(cx<x1)&(cz<z1)) if door else np.ones(len(f),bool);fastmesh('gwall',np.stack([X,2.0-.015*np.abs(fb(X*.6,Z*.6,o=3,s=3)),Z],-1).reshape(-1,3),f[ok],wl,True);wd=M.wood('gwd','#4f4334')
    if door:
        for x in(x0,x1):k.add(B.box(x,2.06,0,.10,.30,z1+.05),wd)
        k.add(B.box((x0+x1)/2,2.06,z1,x1-x0+.1,.30,.10),wd);lf=K();lf.add(B.box(.48,0,.02,.95,.05,z1-.04),PL('gdoor','#3f6f7f',.6));[lf.add(B.box(.48,-.03,z,.70,.02,.75),PL('gdoor2','#568a99',.6)) for z in(.2,1.15)];o=lf.build('gleaf');o.location=(x1-.02,2.0,0);o.rotation_euler.z=math.radians(-64)
    for s_ in(-1,1):k.add(B.box(s_*5.,-1.5,0,.2,7.2,hh),plasterm('gside',wallcols))
    k.build('guestk');fl=slatem('gsf',('#66757f','#8b9aa2','#b2bfc3'),fplay,n,(fo[0],fo[1],0),.72,.72,fsize,(1,0,0),(0,1,0),.98,.25,0.,.5,0.,.6);X,Y=np.meshgrid(np.linspace(-6,6,40),np.linspace(-7,2.05,30));fastmesh('gfloor',np.stack([X,Y,0*X],-1).reshape(-1,3),gridf(40,30),fl,True)
    if door:
        X,Y=np.meshgrid(np.linspace(-160,160,60),2.1+238*np.linspace(0,1,60)**2.2);fastmesh('gout',np.stack([X,Y,-.05-2.*S(Y,7,16)],-1).reshape(-1,3),gridf(60,60),B.ground('gog',('#2f5a44','#4a7a54','#6f9a66'),.5,.6,.05),True);J.hillsfar(260,70,4,('#24406a','#33558a','#4a70a4'),w=900,name='gh1',k=6.);J.hillsfar(900,330,9,('#6f86b4','#9db0d2','#dfe4f0'),w=2600,name='gh2',k=8.,sharp=1.3);pinenear([(-1.2,9,-.6,7.),(3.4,11,-1.,8.)])
def stoolo(x,y,h=.42,w=.72,d=.50):
    k=K();wd=M.wood('stl','#6a5038');k.add(B.box(0,0,h-.035,w,d,.035),wd)
    for a in(-1,1):
        for b in(-1,1):k.add(B.box(a*(w/2-.05),b*(d/2-.05),0,.05,.05,h-.03),wd)
    k.add(B.box(0,0,.14,w-.1,.03,.03),wd);o=k.build('stool');o.location=(x,y,0);return o
def charpoy(x,y,rz=0.,l=1.7,w=.8,h=.42):
    k=K();wd=M.wood('chp','#6f5238');cl_=clothm('chc','#4f7f86','#e0d8b8',300.)
    for a in(-1,1):
        for b in(-1,1):k.add(B.lathe(a*l/2,b*w/2,[(.04,0),(.045,h*.6),(.035,h*.7),(.045,h+.06)],12),wd)
        k.add(B.tube((a*l/2,-w/2,h-.03),(a*l/2,w/2,h-.03),.025,n=8),wd)
    for b in(-1,1):k.add(B.tube((-l/2,b*w/2,h-.03),(l/2,b*w/2,h-.03),.025,n=8),wd)
    k.add(B.box(0,0,h-.02,l-.04,w-.02,.05),cl_);o=k.build('charpoy');o.location=(x,y,0);o.rotation_euler.z=math.radians(rz);return o
def s22(n):
    """first comes the shadow, then the man; the shadow does not carry a parcel"""
    k=.72;guest(n,None,'s22',fsize=k2('s22',k),fo=(GX+.36-1.78*k,2.02-6*k));charpoy(-1.15,.35,90);R,l=lampobj('gl',26);stoolo(-1.25,1.55,.50,.45,.40);R.location=(-1.25,1.50,.50);d=bpy.data.lights.new('dl','AREA');d.energy=150;d.size=.9;d.color=(.72,.82,1.);M.area((.7,-1.2,2.4),(.6,-.3,0),(1.1,1.1),48,(.95,.93,.90));o=B.link(bpy.data.objects.new('dl',d));o.location=(GX+.5,4.2,2.6);o.rotation_euler=(V((GX+.5,-.5,0))-V(o.location)).to_track_quat('-Z','Y').to_euler();M.area((-.4,-3.4,3.2),(.2,0,.6),(2.6,2.),62,(.80,.88,1.))
    def fn(p,t,L):stool(p,.44,6,-.02);knee(p,'L',.15,-.30,.58);knee(p,'R',.15,-.30,.58);q=S01((t-.45)/.3);p.look(V((.1,-1.2,.9)).lerp(L(V((.6,.6,.25))),q).lerp(L(V((GX+.5,1.8,1.5))),S01((t-1.35)/.3)),.9);p.face(0,0,0,0,7*q)
    P=man('gosx',-.98,.28,0,62,n,lambda p,i,L:fn(p,sec(i+1),L),amt=.1);glasses(P);face(-.9,0,1.15,8.,.6);P=person('hp');b=give(P,bundle());k_=int(.75*24)
    def fw(p,i):c=V((-.225,-.055,1.085));put(P,b,i,c,(math.radians(82),0,math.radians(82)));armwrap(p,'R',c);p.hang('L',8,3,16);p.look(V((-.3,-2,1.35)),.7)
    walk(P,n,[(GX+.62,5.1,0),(GX+.50,3.3,0),(GX+.46,1.95,0)],fw);expr(P,[(1,.3),(n,.8)]);face(GX+.5,1.2,1.5,9.,-.5,(1,.86,.70));shoot(n,lambda u,i:(mx((.30,-4.1,3.35),(.10,-3.65,2.45),u),mx((.16,.35,.62),(.16,.7,.80),u),29))
# ================= the register =================
def lampside(n,x=-.52,y=.42,z=.42,e=30):R,l=lampobj('ll',e,4.);R.location=(x,y,z);return R
def s23(n):
    """the last fold goes back: deep red"""
    guest(n);stoolo(0,0,.42,.86,.66);wrapcloth(.80,.60).location=(0,0,.421);o=bahi(1.12,'bh');o.location=(.02,0,.428);o.rotation_euler.z=.0;lampside(n,-.62,.42,.0,34).location=(-.34,.24,.424);m=B.ground('wrapm2',('#4a6a78','#6f93a0','#9dbac2'),14.,.4,.004,fine=5);nx,ny=24,26;u,v=np.meshgrid(np.linspace(-1,1,nx),np.linspace(0,1,ny));Lf=.46
    def sh(a):
        ang=math.pi*a;y=.155;z=.012;P_=[];st=Lf/(ny-1);over=.062*1.12+.010
        for j in range(ny):
            s_=j/(ny-1);th=(math.pi-ang)+1.3*math.sin(ang)*(s_-.3);P_.append((y,z));y+=math.cos(th)*st;z+=math.sin(th)*st
        P_=np.array(P_);zz=np.maximum(P_[:,1],0.)
        if a<.5:lid=over*min(1,2.6*(1-2*a))*S(.17-P_[:,0],-.02,.028)*(1-S(-P_[:,0],.150,.20));zz=np.maximum(zz,lid)
        return np.stack([u*(.345-.05*np.linspace(0,1,ny)[:,None]*(1-a)),P_[:,0][:,None]+0*u,.421+zz[:,None]+.006*np.sin(u*7+v*6)*v],-1).reshape(-1,3).astype(np.float32)
    q=fastmesh('flap',sh(0.),gridf(nx,ny),m,True);q.shape_key_add(name='Basis');N_=14;[q.shape_key_add(name='k%d'%j).data.foreach_set('co',sh(j/N_).ravel()) for j in range(1,N_+1)];kb=q.data.shape_keys.key_blocks;q.modifiers.new('s','SOLIDIFY').thickness=.004;fl=lambda t:.25+.75*S01((t-.05)/.70)
    for f in range(1,n+2):
        a=fl(sec(f))*N_;i0=int(a);w=a-i0
        for j in range(1,N_+1):kb['k%d'%j].value=(1-w if j==i0 else w if j==i0+1 else 0.);kb['k%d'%j].keyframe_insert('value',frame=f)
    def edge(t):v_=sh(fl(t)).reshape(ny,nx,3)[ny-1,5];return V(v_)
    def hp(p,i,L):
        t=sec(i+1);lean(p,24);kneel(p,26);e=edge(t);k=1-S01((t-.86)/.25);pinch(p,'R',V((-.2,-.4,.62)).lerp(L(e+V((0,0,.004))),k) if k<1 else L(e+V((0,0,.004))),(.2,-.2,.9),(.1,-.85,-.5),c=.42);palm(p,'L',L(V((.30,.16,.45))),(-.2,-1,-.1),False,.1);p.look(L(V((0,0,.45))),.9);p.face(.1)
    P=man('hp',-.06,.64,0,0,n,hp,amt=.1);expr(P,[(1,.3),(n,1.)]);M.area((.9,-1.2,1.9),(0,.1,.5),(1.2,1.),26,(1,.90,.76));face(-.1,.4,1.1,5.,.2,(1,.88,.72));shoot(n,lambda u,i:(mx((.55,-1.35,1.50),(.10,-1.15,1.28),u),mx((0,.16,.62),(.0,.16,.60),u),30))
def s24(n):
    """the small pen picture. only the water moves"""
    guest(n);stoolo(0,0,.42,.86,1.20);wrapcloth(.80,1.16).location=(0,0,.421);b=bahiopen(n,'s24','gb',emit=.03);b.location=(0,0,.428);zt=.458;lampside(n).location=(-.24,.06,.424);M.area((.5,-.9,1.3),(0,-.2,.46),(.9,.8),11,(1,.93,.82));M.area((-.6,-.5,1.2),(0,-.2,.46),(.6,.6),5,(1,.84,.64));c=V((.0,-.245+.0,zt));yy=lambda y:-.002-PH-y
    P0=V((-.004,yy(-.372),zt));P1=V((.030,yy(-.318),zt));P2=V((.000,yy(-.322),zt));shoot(n,lambda u,i:(way(u,[(0,P0+V((-.035,-.105,.150))),(.45,P1+V((.030,-.120,.175))),(1,P2+V((.004,-.190,.345)))]),way(u,[(0,P0),(.45,P1),(1,P2)]),36),fstop=11.,near=.005)
def book2(n,near='gn',turn=()):
    guest(n);stoolo(0,0,.42,.62,1.16);wrapcloth(.60,1.14).location=(0,0,.421);b=bahiopen(n,near,'gb',emit=.02);b.location=(0,0,.437);return b
def s25(n):
    """the two sit with the long register between them; his finger goes along the lines"""
    book2(n);zt=.467;yy=lambda y:-.002-PH-y;R,l=lampobj('hl',34);R.location=(-.23,.44,.424)
    def go(p,i,L):
        t=sec(i+1);kneel(p,20);k=(t-.25)/2.1;row=min(3,int(max(0,k)*4));q=max(0,min(1,k*4-row));e=S01(q);x=-.085+.17*e;y_=yy(-.236+row*.0235+.008);nx=V((-.085,yy(-.236+(row+1)*.0235+.008),0));g=V((x,y_,zt+.005))
        if q>.80 and row<3:g=V((.085,y_,zt+.005)).lerp(V((nx.x,nx.y,zt+.005)),S01((q-.80)/.20))+V((0,0,.014*math.sin((q-.80)/.20*math.pi)))
        pointat(p,'R',L(g),V((.12,-1,-.50)).normalized());palm(p,'L',V((.17,-.27,.50)),(.1,-1,-.1),False,.14);p.look(L(V((.02,-.30,.46))).lerp(L(V((.62,-.15,1.1))),S01((t-1.95)/.3)),.92);p.face(.02,0,-4*(1-S01((t-1.95)/.3)),0,8*S01((t-.4)/.3))
    P=man('gosx',-.66,-.20,0,70,n,go,amt=.1);glasses(P);expr(P,[(1,.2),(24,.6),(n,1.4)])
    def hp(p,i,L):t=sec(i+1);kneel(p,13);palm(p,'L',V((.16,-.28,.52)),(0,-1,-.1),False,.15);palm(p,'R',V((-.16,-.28,.52)),(0,-1,-.1),False,.15);p.look(L(V((0,-.25,.46))).lerp(L(V((-.55,-.2,1.05))),S01((t-1.1)/.35)),.88);p.face(.05);p.add('head',Rx(6*max(0,math.sin((t-1.6)*9))*S01((t-1.6)/.1)*(1-S01((t-2.3)/.15))))
    P=man('hp',.64,-.05,0,-62,n,hp,amt=.15);expr(P,[(1,.5),(n,1.2)]);M.area((.2,-1.9,2.2),(0,0,.7),(1.6,1.2),40,(1,.90,.76));face(0,.0,1.0,6.,0,(1,.88,.72));shoot(n,lambda u,i:(mx((-.50,-2.35,2.05),(.12,-2.75,1.36),u),mx((-.02,-.05,.74),(.0,.05,.82),u),30))
def s26(n):
    """father, grandfather, great-grandfather stand up beside the lines"""
    b=book2(n,'s26');zt=.467;lampside(n).location=(-.235,.14,.424);M.area((.5,-.9,1.3),(0,-.3,.46),(.9,.8),14,(1,.93,.82));yy=lambda y:-.002-PH-y;c=V((0,yy(-.100),zt))
    shoot(n,lambda u,i:(mx((.100,c.y-.235,zt+.255),(-.022,c.y-.225,zt+.335),u),mx((.035,c.y+.005,zt),(-.002,c.y+.010,zt),u),35),fstop=11.,near=.005,e=lambda k:S01(k)*.9+.1*k)
# ================= himself =================
def s27(n):
    """THE picture. near silence: the empty face is drawn, and the eye opens"""
    k=.90;guest(n,'s27',size=k2('s27',k),door=False,ox=-2.28,oz=.80,hh=8.,emit=.24,lit=(.15,3.0,4.6),wallcols=('#93a5bb','#b3c3d2','#d3dfe7'));stoolo(-.98,-.62,.30,.50,1.06);b=bahiopen(n,'gn','gb',emit=.05);b.location=(-.98,-.62,.305);R,l=lampobj('ll',46,4.);R.location=(-.64,-.10,.0);d=M.area((.3,-3.4,3.9),(.2,2,3.1),(3.4,3.),230,(1,.93,.82))
    def fn(p,t,L):breathe(p,t,0,1.2);knee(p,'L');knee(p,'R');q=S01((t-1.1)/.7);p.look(L(V((-.9,-.7,.3))).lerp(L(V((.25,2.,3.3))),q),.95);p.face(.25*(1-q),0,4*q,2.5*S01((t-2.1)/.4),8*q)
    P=sitter('gosf',-1.0,.18,46,n,fn,.0);expr(P,[(1,0),(54,.2),(n,1.)]);face(-.9,-.1,1.05,7.,.5,(1,.86,.66));shoot(n,lambda u,i:(mx((-.55,-5.0,1.25),(-.12,-4.65,1.50),u),mx((-.16,2,1.92),(.02,2,2.02),u),mx((29,0,0),(30,0,0),u)[0]),e=lambda k:k*k*(3-2*k))
def s28(n):
    """1763: the same face, solid now, in river mist. he sets the covered urn down"""
    mistlight(D_=85);zw=ghat(n,12,y0=.9,far=False,flow=.5);J.mistwall('s28',n,16,9,(-8,15,zw),3.5,.2,name='raymistp',a=.55,col='#dfeceb');J.hillsfar(150,46,4,('#3f7a6a','#5f9684','#8fb8a6'),w=420,name='mh1',k=5.);C.mist(n,[(0,12,-.6,26,3.2),(-10,26,1,50,6),(14,38,2,70,8)],.5,'#e6f0ee',2);J.trees_far(n,60,-60,60,26,s=(8,14),z=zw);P=person('nai');u_=give(P,urn());X,Y=0.,.35;k0=1.55
    st=K();st.add(B.box(0,0,-.02,.62,.50,.50),slatem('ghm'));st.add(B.box(0,0,.47,.70,.58,.05),slatem('ghm'));o=st.build('ledge');o.location=(X+.255,Y-.48,0);o.rotation_euler.z=math.radians(28)
    def fn(p,i,m,T_):
        t=sec(i+1);k=S01((t-k0)/1.0);lean(p,33*k);breathe(p,t);c=V((0,-.33,1.03)).lerp(V((0,-.545,.525)),k)+V((0,-.05*math.sin(k*math.pi),0));rel=S01((t-k0-1.12)/.4)
        for S_,x in H.SD:palm(p,S_,(c+V((x*.112,-.005,.105))).lerp(V((x*.055,-.40,.98)),rel),V((-x*.62,-.95,.05)).lerp(V((-x*.25,-.45,1)),rel),False,.26*(1-rel)+.04)
        put(P,u_,i,c,(0,0,0));dn=S01((t-1.0)/.4);p.look(V((.9,-1.6,1.55)).lerp(c+V((0,-.1,.05)),dn),.92);p.face(.10*dn+.5*rel,0,-3*dn)
    P.root.location=(X,Y,0);P.root.rotation_euler=(0,0,math.radians(28));bpy.context.view_layer.update();act(P,1,n,fn,.15);face(.1,0,1.5,11.,.3,(1,.97,.92));shoot(n,lambda u,i:(mx((.62,-1.15,1.56),(-.35,-3.25,1.25),S01(u*1.12)),mx((.03,.3,1.42),(.12,.2,.88),S01(u*1.12)),mx((34,0,0),(31,0,0),u)[0]))
# ================= it was never seen again; one photograph =================
def s29(n):
    """morning. the cloth is there, the register is not"""
    sky(elev=38,az=216);guest(n,night=False,wallcols=('#5f9dbb','#86b9d0','#aed5e3'),hh=3.6);D.sun(38,200,2.2,(1,.95,.86));stoolo(0,0,.42,.86,.66);M.area((-1.,-2.6,2.6),(0,.2,.8),(2.,1.6),62,(1,.97,.92));nx,ny=40,34;u,v=np.meshgrid(np.linspace(-.40,.40,nx),np.linspace(-.29,.29,ny));cm=B.ground('wrapm',('#4a6a78','#6f93a0','#9dbac2'),14.,.4,.004,fine=5);lf=lambda t:S01((t-.88)/.65)*.40
    A=V((-.34,.26,0));G=lambda t:V((-.34+.10*lf(t),.27-.02*lf(t),.440+lf(t)))
    def sh(h_):
        d=np.hypot(u+.34,v-.27);w=np.clip(1-d/(.22+h_*1.05),0,1)**1.15;x=u+(.10*h_/.40*.4)*w;y=v-.02*w;z=.436+h_*w+.006*np.sin(u*22+v*9)*(1-w)+.010*np.sin((u-v)*26)*w*(h_/.4);return np.stack([x,y,z],-1).reshape(-1,3).astype(np.float32)
    q=fastmesh('wrapl',sh(0.),gridf(nx,ny),cm,True);q.shape_key_add(name='Basis');N_=8;[q.shape_key_add(name='k%d'%j).data.foreach_set('co',sh(.40*j/N_).ravel()) for j in range(1,N_+1)];kb=q.data.shape_keys.key_blocks;q.modifiers.new('s','SOLIDIFY').thickness=.004
    for f in range(1,n+2):
        a=lf(sec(f))/.40*N_;i0=int(a);w=a-i0
        for j in range(1,N_+1):kb['k%d'%j].value=(1-w if j==i0 else w if j==i0+1 else 0.);kb['k%d'%j].keyframe_insert('value',frame=f)
    def fn(p,i,L):
        t=sec(i+1);lean(p,10+28*S01(t/.75)-26*S01((t-.92)/.65));k=S01((t-.0)/.70);v_=sh(lf(t)).reshape(ny,nx,3);d=V(v_[ny-2,3]);pinch(p,'R',V((-.25,-.30,1.0)).lerp(L(d),k),(.2,-.2,.9),(.1,-.8,-.55),c=.42);palm(p,'L',V((.24,-.30,1.0)).lerp(V((.34,-.30,1.10)),S01((t-1.5)/.35)),(.3,-1,.1),True,.12);p.look(L(V((0,0,.43))).lerp(V((.25,-2,1.45)),S01((t-1.45)/.35)),.92);p.face(0,0,0,0,7*S01((t-1.3)/.3))
    P=man('gosx',-.12,.60,0,0,n,fn,amt=.15);glasses(P);expr(P,[(1,0),(28,.3),(40,1.),(n,1.1)],'worry');face(-.1,.3,1.45,8.,.3);shoot(n,lambda u,i:(mx((.75,-1.55,1.12),(-.25,-2.30,1.42),u),mx((.02,.2,.66),(0,.3,.98),u),31))
def s30(n):
    """a friend lays the one print on the desk; on it the painter is still there"""
    study(n,cols=('#86ac78','#abc99a','#cfe2bd'));table2(1.7,1.0,.76);zt=.762;w,h_=.40,.5333;q=sheetm('print',w,h_,pagem('prm','s30',n,('#f4f3ee','#fbfaf6','#ffffff')),.003);cb=B.mesh('prb',*B.box(0,0,-.0035,w,h_,.003),PL('prbm','#f4f3ee',.6));cb.parent=q;cm=camera60();cm.location=(.44,.06,zt+.042);cm.rotation_euler.z=.5;sp=sweep('cstrap',smooth([(.37,.08,zt+.05),(.32,.20,zt+.01),(.45,.30,zt+.006),(.56,.18,zt+.01),(.50,.09,zt+.05)],8),.005,PL('camb','#1e1f22',.6),6);Y=.80;ps=lambda t:way(t,[(0,(-.30,.26,zt+.16)),(.72,(-.05,-.14,zt+.004))]);rz=lambda t:.30*(1-S01(t/.72))+.02
    for f in range(1,n+1):t=sec(f);key(q,f,loc=ps(t),rot=(0,0,rz(t)))
    def fn(p,i,L):
        t=sec(i+1);lean(p,22-8*S01((t-1.3)/.4));c=ps(t);r=rz(t);e=c+V((-.10*math.cos(r)-(h_/2-.012)*math.sin(r),(h_/2-.012)*math.cos(r)-.10*math.sin(r),.004));k=S01((t-.95)/.3);pinch(p,'R',L(e.lerp(V((-.42,.34,zt+.03)),k)+V((0,0,.05*math.sin(k*math.pi)))),(.1,-.3,.9),(.1,-.8,-.55),c=.42);palm(p,'L',L(V((.40,.30,zt+.012))),(-.1,-1,-.06),False,.08);p.look(L(V((0,-.1,.77))),.92);p.face(0)
    P=man('fri',-.02,Y,0,0,n,fn,amt=.1);expr(P,[(1,.4),(n,1.2)]);face(0,.5,1.35,6.,.2);shoot(n,lambda u,i:(mx((.38,-1.10,1.74),(-.05,-1.02,1.62),u),mx((.0,.12,.92),(.01,.10,.94),u),30))
# ================= the address =================
def s31(n):
    sky(elev=40,az=216);pathset(n,'s31');valley(n);pinenear([(-4.6,6.5,1.5,7.5),(-2.4,8.5,.6,6.4)]);k=K();k.add(B.box(-3.62,.72,-.08,.62,.46,.48),slatem('slw2'));k.build('seatst');X,Y=-3.60,.62
    def fn(p,i,L):
        t=sec(i+1);stool(p,.40,2,-.02);breathe(p,t,0,1.3);knee(p,'L',.15,-.31,.55);knee(p,'R',.15,-.31,.55);q=S01((t-.85)/.45);p.look(V((.35,-2,1.0)).lerp(L(V((-2.55,1.1,1.05))),q),.92);p.face(.5*(1-S01((t-.5)/.3)),0,0,0,5*q)
    P=man('gosx',X,Y,0,22,n,fn,amt=.1);glasses(P);expr(P,[(1,.2),(30,.5),(n,1.3)]);bg=K();bm=clothm('bagc','#c79544',None,300.);bg.add(B.box(0,0,0,.32,.13,.25,.94),bm);bg.add(B.box(0,-.068,.10,.325,.014,.155),bm);bg.add(B.box(0,-.070,.055,.322,.006,.018),PL('bagst','#3f5f6e',.9));o=bg.build('bagf');o.modifiers.new('b','BEVEL').width=.018;o.location=(-3.05,.66,0);o.rotation_euler=(-.12,0,.25);sweep('bagstr',smooth([(-3.20,.64,.22),(-3.16,.56,.05),(-3.0,.46,.015),(-2.86,.54,.03),(-2.90,.66,.22)],8),.014,bm,8);face(X,Y-.2,1.2,10.,.4);shoot(n,lambda u,i:(mx((-3.95,-3.15,1.02),(-2.62,-3.35,1.28),u),mx((-3.20,.9,1.02),(-2.92,.9,1.14),u),31))
def s32(n):
    """the stroke leaves the wall and runs down to his village: there is the address"""
    sky(elev=40,az=216);pathset(n,'s32');valley(n);pinenear([(-4.6,6.5,1.5,7.5),(-2.4,8.5,.6,6.4)]);C.birds(n,(16,52,2),6,v=(-3,1,.3),s=.7);k=K();k.add(B.box(-3.62,.72,-.08,.62,.46,.48),slatem('slw2'));k.build('seatst')
    def fn(p,i,L):t=sec(i+1);stool(p,.40,2,-.02);knee(p,'L',.15,-.31,.55);knee(p,'R',.15,-.31,.55);p.look(V((.9,-1.2,1.1)),.9);p.face(0)
    P=man('gosx',-3.60,.62,0,30,n,fn,amt=.1);glasses(P);expr(P,[(1,1.2),(n,1.2)]);Q=[];c=VIL
    for s_ in np.linspace(0,1,150):
        x=.95+(c[0]-.95)*s_+4.5*math.sin(s_*math.pi*2.)*s_*(1-s_)*3.2;y=1.35+(c[1]-6-1.35)*s_;z=float(terr(x,y)[0])
        z=max(z,.30-3.*S(y,1.9,4.)*1.) if y<4 else z;Q.append((x,y,z+.22+.25*S(y,4,20)))
    Zs=np.array([q[2] for q in Q]);Zs=np.array([Zs[max(0,i-7):i+8].max() for i in range(len(Zs))]);ker=np.hanning(23)[1:-1];ker/=ker.sum();Zs=np.convolve(np.pad(Zs,10,'edge'),ker,'valid')+.18;Q=[(a,b,float(z)) for (a,b,_),z in zip(Q,Zs)];Lg=sum(math.dist(a,b) for a,b in zip(Q,Q[1:]));paintline('stroke',Q,[.10+.95*S(q[1],3,26)+.0 for q in Q],n,lambda t:Lg*S01((t-1.05)/2.05)**1.1)
    shoot(n,lambda u,i:(way(u,[(0,(-2.80,-3.35,1.28)),(.34,(.05,-3.5,1.75)),(1,(3.6,3.,5.6))]),way(u,[(0,(-2.95,.9,1.14)),(.34,(.75,1.3,1.05)),(.66,(5.2,20,-3.)),(1,(c[0]-1.5,c[1],-4.5))]),32),w=6.,e=lambda k:S01(k/.93)*.92+.08*k)
EXPO={'s16': 0.0, 's21': 0.75, 's22': 0.6, 's23': 0.45, 's24': -0.45, 's25': 0.45, 's26': 0.3, 's27': 0.62, 's28': -0.05, 's17': -0.1}
if __name__=='__main__':
    a=B.args();mode=a[0]
    for s in a[1:]:
        s,_,fx=s.partition('@');t=time.time();B.reset(3);KD.fresh();n=frames(s)
        try:
            globals()[s](n);print('BUILT',s,round(time.time()-t,1),flush=True);D.air();B.setup((int(os.environ.get('SM','3')) if mode=='draft' else 16) if mode!='film' else 12,blur=mode=='film');bpy.context.scene.view_settings.exposure=EXPO.get(s,.12)
            if mode!='film':
                kf=[int(x) for x in fx.split(',')] if fx else [1+n//12,n//2,n]
                for i,k in enumerate(kf):t1=time.time();B.still(f'ns-{s}-{i}' if not fx else f'nsm-{s}-{k}',k,int(os.environ.get('PC','30')));print('FRAME',s,k,'of',n,round(time.time()-t1,1),'s',flush=True)
            else:B.film(DIR+'/'+s,1,n)
            print('SHOT',s,n,'frames',round(time.time()-t,1),'s',flush=True)
        except Exception:import traceback;traceback.print_exc();print('FAILED',s,flush=True)
