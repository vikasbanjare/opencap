"""Nana Muttu and the cowries, Puducherry 1768: first film in our own style, "the living shadow". python3 kaudi_film.py -- draft|still|film <shot> ...   draft s05@12,30 = only those frames.
FIRST run studio3d/kaudi_art.sh: it makes the shadow pictures (studio3d/chhaya_art/<shot>/0001.png ...). Without them a shot stops with a clear message.
Shot times are raw narration seconds (episodes/puducherry-01-kaudi/words.txt); the film runs at TEMPO. Cameras are built inside the shots.

CAMERA PLAN
shot  final s  size              height        direction     move                              place, light                        what changes (shadow in brackets)
s01   3.1      close>medium      floor         front         rise and pull back                courtyard, lime wall, morning       a shell is laid (grey wakes in colour, lifts the moon, two bites)
s02   1.8      over the shoulder eye           behind him    arc right                         same wall, nearer                   he holds a shell up (three more bites)
s03   3.2      face CU 1         eye           from right    slow push, half round             milk-blue wall, veranda shade       lips go on (verse pours out, shrug, the signs drop)
s04   2.4      extreme close 1   eye           front         slow arc                          same                                one shell turns in his fingers (the eaten moon waits)
s05   1.9      full              hip           side          tracking right                    cloth on a line, yard               he walks to the meeting (carries a bag on a stick, waves)
s06   3.8      wide two-shot     eye           front         slow crane down                   rose garden wall, door to the sea   he taps the tube (both wake, the tube grows to the turban)
s07   3.0      hero low          knee          from left     push in, tilt up                  sky and palms                       his arm goes up to the sky
s08   1.9      wide              eye           front         PANORAMA right                    long lemon wall, noon               he counts on his fingers (eight moons, the last dark)
s09   1.6      EXTREME WIDE      high          along shore   high drift                        beach and town, sunrise             he comes, the longest grey shadow
s10   3.0      close             high          front         arc left, sinking                 red floor                           shells pour out, string comes off the leaves
s11   2.3      BIRD'S EYE        above         straight down slow turn                         red earth                           heaps of 1,7,9,9 and a seed (a flower with as many petals)
s12   3.6      wide, inside      low           from right    arc left                          lime room, door to blue sky         fingers beat time (verse unrolls, signs turn into dots)
s13   2.3      extreme close 2   floor         from left     track with the hand               same room                           the palm wipes the row (the signs fall like leaves)
s14   4.0      medium            eye           left          half circle right                 dim room, window patch              he leans back, the patch creeps (dark comes, dark goes)
s15   2.3      face CU 2         eye           over Muttu    push in                           rose wall                           the Frenchman leans in (his shadow grabs for the words)
s16   2.0      face CU 3         slightly low  round him     HALF CIRCLE                       lime wall                           silence (the play stops and loses its colour)
s17   2.3      wide              low           front left    crane up                          beach, white sail                   he remembers (the boy listens behind the palm)
s18   2.3      close profile     eye           side right    arc left                          same sail, nearer                   his mouth forms the word (a hand covers the last sign)
s19   3.0      very wide         WORM'S EYE    straight on   rise with the snake               high milk wall, pale floor          he looks puzzled (the painted word opens, the snake uncoils from it round the moon)
s20   2.5      medium            eye           from left     arc right                         lime wall                           a hand lifts a clay ball (a plain round shadow pushes the snake off)
s21   1.2      extreme close 3   floor         side          small dolly                       sand, low sun                       the ball's real shadow slides over a shell
s22   1.6      POINT OF VIEW     sitting       up            small rise                        lemon wall                          he begs with open hands (Muttu hugs the chest)
s23   2.2      face close-up     eye           front         lean-in, arc                      milk wall                           finger on the lips (the chest is locked)
s24   1.6      BIRD'S EYE        high          straight down turning                           sand                                round and round (the shadows chase each other)
s25   2.3      wide              eye           front         pan right to the door             lime wall, blue door                he goes (the shadow looks round and leaves last)
s26   3.3      wide              low           behind right  crane up                          beach, the only night               the real moon turns dark
s27   4.0      insert, long      floor         along         ONE LONG TAKE, tracking right     sand, low rose wall                 the last four shells are laid, one too many (puppet moon and real moon cover)
s28   2.7      medium            floor         from right    dolly out                         same                                the row slides (the moon comes running, late)
s29   3.9      wide              eye           along         long track right                  long wall, evening gold             nobody, then Muttu (from mouth to ear through the centuries)
s30   2.1      close             eye           profile       from eyepiece to lens             beach, morning                      he sets his eye to the tube and laughs
s31   3.8      wide              low           front right   slow push                         beach, sail                         light goes, the tube sinks (a cloud eats sun and dot)
s32   4.4      close>medium      floor         front         pull back, rise                   courtyard, evening gold             the last shell, a look at us (moon whole, shrug)"""
import sys,os,math,random,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,kaudi as Z
from lib import V
from mathutils import Matrix,Quaternion
from kaudi import *
TEMPO=1.17;FPS=24;DIR='kf-kaudi'
T=[('s01',0),('s02',3.60),('s03',5.72),('s04',9.50),('s05',12.28),('s06',14.50),('s07',19.00),('s08',22.50),('s09',24.68),('s10',26.58),('s11',30.04),('s12',32.68),('s13',36.92),('s14',39.64),('s15',44.28),('s16',46.92),('s17',49.24),('s18',51.92),('s19',54.60),('s20',58.12),('s21',61.00),('s22',62.44),('s23',64.36),('s24',66.92),('s25',68.84),('s26',71.48),('s27',75.40),('s28',80.04),('s29',83.16),('s30',87.72),('s31',90.22),('s32',94.70),('end',99.8)]
F={a:(round(t/TEMPO*FPS),round(T[i+1][1]/TEMPO*FPS)) for i,(a,t) in enumerate(T[:-1])}
frames=lambda s:F[s][1]-F[s][0]
sec=lambda i:(i-1)/24.                                           # seconds since the start of the shot, the same clock as draw(t) in kaudi.html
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
def sitter(x,y,rz,n,fn,kind='muttus',z=0.,ln=6,sm=(.3,.6),mood='smile',amt=.35):
    """Muttu on the ground. fn(p,t,L): t seconds, L world point -> his space"""
    def g(p,i,L):crossleg(p,ln+.5*math.sin(i*.07));fn(p,sec(i+1),L)
    P=man(kind,x,y,z,rz,n,g,amt=amt);lap(P,ln);expr(P,[(1,sm[0]),(n,sm[1])],mood);return P
def rest(p,S_,out=.31,fw=-.27,z=.235):
    """hand on the knee"""
    x=1 if S_=='L' else -1;palm(p,S_,V((x*out,fw,z)),(x*.25,-1,-.35))
def say(p,t,a=1.,v=14.):p.q['jaw']=Rx(a*(3.2+3.2*math.sin(t*v)+1.5*math.sin(t*v*1.7)))
def carry(o,n,path,rz=0.,up=False,s=1.,spin=0.,tilt=0.):
    """a shell goes with the fingers: path(t) = world point"""
    for i in range(1,n+1):p=path(sec(i));lay(o,p.x,p.y,p.z,rz+spin*sec(i),up,s,tilt);o.keyframe_insert('location',frame=i);o.keyframe_insert('rotation_euler',frame=i)
def aim(T_,at,d,i=None):
    d=V(d).normalized();T_.rotation_mode='QUATERNION';T_.location=at;T_.rotation_quaternion=d.to_track_quat('X','Z')
    if i:T_.keyframe_insert('rotation_quaternion',frame=i);T_.keyframe_insert('location',frame=i)
k2=lambda p,k:tuple(q*k for q in Z.PLAY[p])
GOLDEN=dict(elev=24,az=232,strength=4.6,fill=.74,warm=(1,.80,.54))
def face(x,y,z,e=9.,dx=0.):M.area((x+dx,y-1.5,z+.25),(x,y,z),(1.2,1.2),e,(1,.92,.84))          # soft light under a hat brim
# ================= the hook =================
def court(n,play,k=.80,ox=-2.15,oz=.10,light={},cols=LIME,seed=1,y=0.,**kw):
    sky(**{**dict(elev=44,az=206),**light});ground(RED);wall(play,n,-7,7,5.6,ox,oz,y,cols,size=k2(play,k),**kw);behind(n,y+1.5,seed)
def row(x0,y,k,dx=.030,seed=1,rz=1.45,s=1.):
    r=random.Random(seed);return [lay(cowrie(True,i+seed),x0+i*dx,y+r.uniform(-.0015,.0015),.0,rz+r.uniform(-.25,.25),i%3==1,s) for i in range(k)]
def s01(n):
    court(n,'s01',.74,-1.50,.05);X,Y=-.50,-2.62;ry=-3.13;row(-.47,ry,5,.034,2,s=1.2);a=V((-.285,ry,.0));b=V((-.245,ry-.002,.0));o1,o2=cowrie(True,1),cowrie(True,2)
    p1=lambda t:way(t,[(0,a+V((.00,.0,.050))),(.06,a+V((.0,0,.048))),(.46,a+V((0,0,.0005))),(9,a+V((0,0,.0005)))]);p2=lambda t:way(t,[(.95,b+V((-.02,.20,.16))),(1.30,b+V((.01,.03,.075))),(1.60,b+V((0,0,.0005))),(9,b+V((0,0,.0005)))])
    carry(o1,n,p1,1.5,s=1.2);carry(o2,n,p2,1.35,True,1.2)
    def fn(p,t,L):
        g=way(t,[(.0,a+V((0,0,.053))),(.06,a+V((0,0,.051))),(.46,a+V((0,0,.006))),(.60,a+V((0,0,.008))),(.95,b+V((-.02,.20,.163))),(1.30,b+V((.01,.03,.078))),(1.60,b+V((0,0,.008))),(1.76,b+V((0,0,.010))),(2.2,b+V((.02,.10,.14))),(2.45,b+V((.02,.07,.10)))]);pinch(p,'L',L(g),(-.9,-.15,.25),(.0,-.45,-.9));rest(p,'R');p.look(L(a),.8);p.face(0,0,-10)
    sitter(X,Y,16,n,fn,sm=(.4,.9));shoot(n,lambda u,i:(mx((-.255,-3.50,.070),(-.12,-3.98,.25),u),mx((-.24,-2.2,.13),(-.03,-1.6,.70),u),25.5),fstop=7.,focus=lambda i:mx((-.28,-3.13,.02),(-.45,-2.6,.6),S01((sec(i)-.7)/.9)),near=.02)
def s02(n):
    court(n,'s02',.74,-1.72,.05);X,Y=-.62,-2.55;h_=lambda t:V((-.30,-2.02,.98+.02*math.sin(t*3)))
    def fn(p,t,L):pinch(p,'R',L(h_(t)+V((0,0,.006))),(.4,-.2,1),(.1,-.6,.55),pole=(-.8,.2,-.9));rest(p,'L');p.look(L(V((.75,0,2.55))),.9)
    sitter(X,Y,196,n,fn);o=cowrie(True,1);carry(o,n,lambda t:h_(t),.3,False,1.4,.0,1.2);row(-.70,-2.05,5,.034,2)
    shoot(n,lambda u,i:(mx((-1.02,-3.45,1.12),(-.52,-3.55,1.02),u),mx((.02,0,1.72),(-.05,0,1.80),u),25),fstop=5.,focus=lambda i:(.2,-1.,1.8))
# ================= he does not know =================
def veranda(n,play,k,ox,oz,light={},cols=MILK,pill=True):
    sky(**{**dict(elev=40,az=222,rot=.6),**light});ground(('#a8744e','#cf9c72','#e8c19a'));wall(play,n,-7,7,4.6,ox,oz,0,cols,size=k2(play,k));behind(n,1.5,3)
    if pill:
        q=K();m=PL('pil','#f1cf86',.85,bump=.3,scale=8);w=PL('pilw','#fff8ea',.85)
        for x in(-3.4,2.9):q.add(B.lathe(x,-1.3,[(.20,0),(.20,.30),(.15,.34),(.15,3.6),(.21,3.7),(.24,3.9)],28),m);q.add(B.box(x,-1.3,3.9,.52,.52,.16),w)
        q.build('pill')
def s03(n):
    veranda(n,'s03',.50,-1.16,.66);X,Y=-.30,-1.75
    def fn(p,t,L):rest(p,'L');g=V((-.18,-.44,.44+.035*math.sin(t*6)));palm(p,'R',g,(.25,-1,.25),True,.3);p.look(V((-.15,-1,.75)),.55);p.face(.15,-4,3,0,2);say(p,t,1.,13.)
    sitter(X,Y,34,n,fn,sm=(.2,.5));shoot(n,lambda u,i:(orb((-.16,-1.75,.92),26-34*u,-5+2*u,1.45-.20*u),mx((-.12,-1.4,.90),(-.12,-1.4,.93),u),32),fstop=5.6,focus=lambda i:(-.25,-1.9,.82))
def s04(n):
    """the shell is held between thumb and first finger and turns about the line between the two"""
    veranda(n,'s04',.34,-.58,.50);c=V((-.03,-1.05,.74));o=cowrie(True,0);o.rotation_mode='QUATERNION';o.scale=(1.3,)*3;pt=lambda t:c+V((.002*math.sin(t*2),0,.004*math.sin(t*2.6)));X,Y,rz=-.30,-.72,30
    def fn(p,t,L):
        pinch(p,'R',L(pt(t)),(.75,-.15,.55),(.35,-.25,.75),pole=(-.9,.1,-.9));rest(p,'L');i=int(round(t*24))+1
        if 1<=i<=n:
            a,b=grips(p,'R');R=Matrix.Rotation(math.radians(rz),3,'Z');d=(R@(b-a)).normalized();u=V((0,-1,.25));u=(u-d*u.dot(d)).normalized();l=d.cross(u);q=Matrix((l,d,u)).transposed().to_quaternion();q=Quaternion(d,2.9*S01((t-.25)/1.5)+.25*math.sin(t*1.3))@q;m=V((X,Y,0))+R@((a+b)*.5*p.P.h);o.rotation_quaternion=q;o.location=m-q@V((0,0,.0052*1.3));o.keyframe_insert('location',frame=i);o.keyframe_insert('rotation_quaternion',frame=i)
    P=sitter(X,Y,rz,n,fn);fine(P,1);shoot(n,lambda u,i:(c+V((.07-.13*u,-.56,-.02+.03*u)),c+V((.010,.0,.052)),44),fstop=6.3,focus=lambda i:c,near=.02)
# ================= two men =================
def s05(n):
    sky(48,214,rot=.9);ground(('#b08a5a','#d6b27e','#ecd2a4'),peb=200);sail('s05',n,5.6,1.84,(0,0,0),0,.66,'wash',COTTON,.20,True,line=True);wall(None,n,-12,12,2.3,y=4.5,cols=LEMON,name='bw');behind(n,5.5,5,(-7,-3.4,1.5,5.5,9));x0=-1.62
    P=Z.person('muttu');st=B.mesh('stick',*B.tube((0,0,-.72),(0,0,.34),.011,.013,10),M.wood('stk','#8a5a30'),True);give(P,st);bg=bag(.085,.16);give(P,bg);V_=1.0
    def fn(p,i):
        t=sec(i+1);g=chest(p,-.175,-.20,.10);d=V((.10,-.80,-.34)).normalized();fist(p,'R',g,.85,tuple(d),(.3,-.2,-1),(-1,.3,-.5));put(P,st,i,g,d.to_track_quat('Z','X'));b=g-d*.69;put(P,bg,i,b+V((0,.02*math.sin(t*6),-.165)),(.10*math.sin(t*6.2),0,0));k=S01((t-.5)/.35);p.look(V((.9,-2,1.5)),.55*k);p.face(0,0,0,2,3)
    walk(P,n,[(x0,-.80,0),(x0+V_*n/24,-.80,0)],fn);expr(P,[(1,.4),(n,1.1)]);k=K();pm=B.ground('pot',('#7a3320','#a9502f','#cf7a4e'),3.,.4,.01)
    for x,y,s in((.15,-2.35,.75),(1.35,-2.0,.6)):k.add(B.xf(B.lathe(0,0,[(q.x,q.y) for q in smooth([V((a,b,0)) for a,b in((.11,0),(.17,.10),(.20,.20),(.17,.32),(.10,.39),(.105,.42),(.135,.45),(.12,.45),(.09,.41))],6)],64),(x,y,0),0,s),pm)
    k.build('pots',True);shoot(n,lambda u,i:(V((x0+.62+V_*sec(i)*.96,-4.7,1.05)),V((x0+.55+V_*sec(i)*.98,0,.86)),38),e=lambda k:k)
DOOR=(1.02,1.98,-.1,2.25)
def garden(n,play,k,ox,oz,light={},cols=ROSE,holes=(DOOR,),**kw):
    sky(**{**dict(elev=47,az=216,rot=.2),**light});ground(('#a3683f','#c98f60','#e6bd92'));wall(play,n,-8,8,4.9,ox,oz,0,cols,holes,size=k2(play,k),**kw);sea(n,14,-1.2);behind(n,2.,7,(-7,-4,4.6,8),False)
def hold_scope(z=1.02,out=1.,at=(0,0,0),d=(1,0,0)):
    st,T_=telescope(1.10,out,True,z);st.location=at;st.rotation_euler.z=math.atan2(d[1],d[0]);aim(T_,V(at)+V((0,0,z))-V(d).normalized()*.12,d);return st,T_
def s06(n):
    garden(n,'s06',.60,-1.92,1.38,holes=((1.75,2.7,-.1,2.25),));hold_scope(1.0,.75,(.28,-2.75,0),(-.93,.10,.10));X,Y=.92,-2.32;stl=stoolobj(.45);rz=-62;a=math.radians(rz);stl.location=(X-.16*math.sin(a),Y+.16*math.cos(a),0);stl.rotation_euler.z=a;tp=V((.36,-2.76,1.07))
    def ge(p,i,L):
        t=sec(i+1);stool(p,.44,8);k=math.sin(min(1,max(0,(t-.15)/.55))*math.pi*2);g=tp+V((0,0,.05*abs(k)*(t<.70)));palm(p,'R',L(g),(.2,-1,-.1));palm(p,'L',V((.16,-.36,.60)),(-.1,-1,-.3));p.look(L(V((-.8,-2.1,.9))).lerp(L(V((-.3,0,2.6))),S01((t-.8)/.5)*(1-S01((t-2.6)/.4))),.8);p.face(0,0,0,0,4*S01((t-.8)/.4))
    P=man('gentil',X,Y,0,rz,n,ge);expr(P,[(1,.3),(n,.9)])
    def fn(p,t,L):rest(p,'R');palm(p,'L',V((.12,-.33,.27)),(-.3,-1,0),True,.35);p.look(L(V((.8,-2.3,1.2))).lerp(L(V((0,0,2.5))),S01((t-2.5)/.35)),.8);p.face(0,0,4)
    sitter(-.78,-2.45,58,n,fn,sm=(.3,.7));b=bag(.08,.13);b.location=(-.46,-2.80,0);shoot(n,lambda u,i:(mx((-.34,-6.6,2.25),(.10,-6.15,1.35),u),mx((.06,-1.2,.86),(.06,-1.2,.72),u),29))
def s07(n):
    sky(50,222,rot=1.1,cloud=.9);ground(('#a3683f','#c98f60','#e6bd92'));wall(None,n,-9,-1.2,3.4,y=2.5,cols=ROSE,name='cw');Z.palms(n,[(-3.2,5.5,0),(2.6,6.5,0),(4.6,4.5,0),(-6,8,0)],4);X,Y=.10,-1.6
    def ge(p,i,L):
        t=sec(i+1);k=S01((t-.55)/.75);lean(p,2-7*k);g=V((-.20,-.34,1.10)).lerp(V((-.34,-.34,1.93)),k)+V((-.10,-.10,0))*math.sin(k*math.pi);Q_=p.handq('R',V((.6,-.2,.5)).lerp(V((.9,-.3,-.1)),k),V((.2,-1,.2)).lerp(V((-.20,-.35,1)),k));p.arm('R',g,Q_,V((-.8,.4,-.5)));p.curl('R',.30+.55*k,idx=.25*(1-k),thumb=.5);p.hang('L',9,2,22,.3);p.look(V((.3,-3,1.3)).lerp(V((-.9,-2.4,3.6)),S01((t-.75)/.6)*(1-.85*S01((t-2.0)/.5))),.9);p.face(0,0,4*k,3*(.5+.5*math.sin(t*15)),5*k)
    P=man('gentil',X,Y,0,14,n,ge);expr(P,[(1,.2),(n,.9)]);shoot(n,lambda u,i:(mx((.62,-3.62,.52),(-.10,-3.20,.62),u),mx((.08,-1.6,1.22),(.0,-1.6,1.42),u),27))
def s08(n):
    sky(58,196,rot=.5);ground(('#a3683f','#c98f60','#e6bd92'));wall('s08',n,-9,10,4.3,-4.4,.62,0,LEMON,size=k2('s08',.88));behind(n,1.5,9,(-8,-5,-1,3.2,7.4),False);X,Y=2.86,-2.2
    def fn(p,i,L):
        t=sec(i+1);lean(p,3);c=V((.07,-.42,1.20));palm(p,'L',c+V((.045,0,0)),(-.45,-.5,.75),True,.10);j=int(t*4.6);q=c+V((.0,-.060,.045+.022*(j%4)));pinch(p,'R',q,(.3,.1,1),(.55,.15,.35),c=.15);p.look(L(V((3.2,0,2.6))).lerp(c,1-S01((t-.9)/.35)),.9);say(p,t,.5)
    P=man('muttu',X,Y,0,-22,n,fn);expr(P,[(1,.2),(n,.5)]);shoot(n,lambda u,i:(mx((-1.5,-6.1,1.35),(1.55,-5.8,1.40),u),mx((-2.9,0,1.75),(2.95,0,1.05),u),29))
def s09(n):
    morning(13,18,6.0,.74);beach(n,7.,cols=('#c99e62','#e4c186','#f6dca8'));town(n,-13.5,3,0,-10,80,4.5,8.5);Z.palms(n,[(9,-11,0),(17,-10.5,0),(26,-11,0),(38,-10,0),(50,-11,0)],5)
    for o in bpy.data.objects:
        if o.name.startswith('town'):o.scale.y=-1;o.location.y=-22
    b=boat(1.);b.location=(5.5,2.6,.02);b.rotation_euler=(.06,.0,.35);b2=boat(.9);b2.location=(13,3.4,.0);b2.rotation_euler=(-.05,0,-.2);P=Z.person('muttu');V_=1.2;bg=bag(.10,.17);give(P,bg)
    def fn(p,i):g=V((-.25,-.04+.10*math.sin(i*.17),.80));fist(p,'R',g,.8,(0,0,1),(0,-.3,-1));put(P,bg,i,g-V((0,0,.19)));p.face(0,0,0)
    walk(P,n,[(1.2,-.6,.04),(1.2-V_*n/24,-.55,.04)],fn);C.birds(n,(18,12,7),4,v=(-3,1,.2),s=.6);shoot(n,lambda u,i:(mx((-6.6,-.2,2.0),(-6.0,-.6,2.6),u),mx((3,-1.75,.35),(3,-1.75,.15),u),29))
# ================= how it is done =================
def pourcow(n,src,c,k,f0,f1,seed=4,R=.16,hi=True):
    """k shells roll out of the bag's mouth and come to rest side by side"""
    r=random.Random(seed);P=[];t=0
    while len(P)<k and t<9000:
        t+=1;a=r.uniform(0,TAU);d=R*math.sqrt(r.random());q=(c[0]+math.cos(a)*d*1.35,c[1]+math.sin(a)*d*.8)
        if all(math.hypot(q[0]-x,q[1]-y)>.0215 for x,y in P):P.append(q)
    s0=src(f0);P.sort(key=lambda q:-math.hypot(q[0]-s0[0],q[1]-s0[1]))
    for j,(x,y) in enumerate(P):
        f=int(f0+(f1-f0)*j/len(P));o=cowrie(hi,j);up=r.random()<.4;rz=r.uniform(0,TAU);a=V(src(f));L_=r.uniform(7,11);e=V((x,y,0));sp=r.uniform(4,9)*r.choice((-1,1));lay(o,0,0,-1);o.keyframe_insert('location',frame=1);o.keyframe_insert('location',frame=f-1)
        for i in range(f,min(n+1,f+13)):u=min(1,(i-f)/L_);v=1-(1-u)**1.7;p=a.lerp(e,v);p.z=a.z*(1-u*u)+.012*abs(math.sin(u*math.pi*2.5))*(1-u);w=(1-u)**1.5;lay(o,p.x,p.y,p.z,rz+w*1.5,up);o.rotation_euler.x+=w*sp;o.keyframe_insert('location',frame=i);o.keyframe_insert('rotation_euler',frame=i)
def s10(n):
    sky(52,214);ground(RED,-6,6,-6,6,st=.05,peb=0);X,Y=0.,.20;bt=lambda t:S01((t-.12)/.40);b=bag(.085,.16,.6);bp=lambda t:V((-.17,-.26,.02)).lerp(V((-.19,-.25,.085)),bt(t))
    for i in range(1,n+1):t=sec(i);key(b,i,loc=bp(t),rot=(1.95*bt(t),0,.35+.03*math.sin(t*22)*(t<1.3)))
    pourcow(n,lambda f:(-.235,-.415,.045),(-.14,-.60),42,7,32);Rb,Lv,st=leafbook(15);lk=lambda t:way(t,[(.70,(.42,-.10,.20)),(1.15,(.155,-.49,.030)),(1.28,(.155,-.49,.001)),(9,(.155,-.49,.001))])
    for i in range(1,n+1):
        t=sec(i);key(Rb,i,loc=lk(t),rot=(0,0,-.16));k=S01((t-1.50)/.42);key(st,i,loc=(.15*k,.03*k-.10*math.sin(k*math.pi),.055*math.sin(k*math.pi)+.03*k),rot=(.9*k,0,.5*k),sc=(1+.25*k,1+1.1*k,max(.5,1-.9*k)))
        for j,o in enumerate(Lv):u=S01((t-1.85-.012*j)/.62)*(j/16);key(o,i,rot=(0,0,-1.15*u))
    def fn(p,t,L):
        g=bp(t)+V((-.01,.01,.145)).lerp(V((-.01,.045,.052)),bt(t));q=lk(t)+V((.035,.030,.045));e=S01((t-1.30)/.2);s=S01((t-1.50)/.42);z=S01((t-1.95)/.35);q=q.lerp(V((.16,-.52,.045)),e).lerp(V((.20,-.66,.09)),s).lerp(V((.30,-.46,.06)),z);pinch(p,'L',L(q),(-.3,-.35,.8),(-.15,-.7,-.7),c=.5);palm(p,'R',L(g),(.1,-.75,-.55) if bt(t)<.5 else (.15,-.5,-.85),False,.55);p.look(L(V((0,-.6,0))),.8)
    sitter(X,Y,0,n,fn);shoot(n,lambda u,i:(mx((.32,-1.34,.92),(-.02,-1.24,.70),u),mx((-.01,-.56,.0),(.01,-.60,.0),u),38),fstop=8.)
def s11(n):
    sky(56,222);k=.44;ox=-.94*k;oy=-.80*k;ground(('#8f5a42','#b57e62','#d3a486'),-5,5,-5,5,'s11',n,(ox,oy,0),.045,.35,'redg',40,size=k2('s11',k));S_=[(.34,1,.22),(.74,7,.72),(1.14,9,1.18),(1.54,9,1.58)];t0=-.05
    for j,(x,c,t1) in enumerate(S_):
        for i,o in enumerate(heap(c,ox+x*k,0,0,.96,j+1)):
            e=V(o.location);f=max(1,int(1+24*(t0+(t1-t0)*(i+.5)/c)));ro=V(o.rotation_euler)
            for q in range(6):u=min(1,q/5);o.location=(e.x,e.y+.02*(1-u),e.z+.085*(1-u*u));o.rotation_euler=(ro.x+2.2*(1-u),ro.y,ro.z+1.2*(1-u));[o.keyframe_insert(w,frame=f+q) for w in('location','rotation_euler')]
            if f>2:key(o,1,hide=True);key(o,f,hide=False)
        t0=t1+.10
    hx=lambda t:way(t,[(-.2,(ox+.34*k,.020,.10)),(.22,(ox+.34*k,.02,.10)),(.40,(ox+.74*k-.02,.02,.105)),(.72,(ox+.74*k+.02,.02,.10)),(.90,(ox+1.14*k-.02,.02,.105)),(1.18,(ox+1.14*k+.02,.02,.10)),(1.32,(ox+1.54*k-.02,.02,.105)),(1.58,(ox+1.54*k+.02,.02,.10)),(1.82,(.10,-.155,.010)),(1.88,(.10,-.155,.012)),(2.16,(.24,.24,.14))]);sd=seed_(.10,-.155,0,1.25)
    for i in range(1,n+1):t=sec(i);p=hx(t)-V((0,0,.005)) if t<1.85 else V((.10,-.155,.003));key(sd,i,loc=p if t>1.6 else (0,0,-1))
    def fn(p,t,L):pinch(p,'L',L(hx(t)),(-.9,-.2,.2),(.0,-.55,-.85),c=.45);rest(p,'R',.34);p.add('spine',Rx(0))
    sitter(-.13,.60,0,n,fn);shoot(n,lambda u,i:(V((0,-.36,1.66-.20*u)),V((.0,-.10,0)),40,-5+10*u))
def chamber(n,play,ox,oz,door,k=.66):
    sky(46,214,rot=.7);room(play,n,LIME,6.4,5.6,4.1,ox,oz,door=door,size=k2(play,k));sea(n,9,-1.6);Z.palms(n,[(3.6,6.5,-1),(5.4,9,-1)],5)
def s12(n):
    chamber(n,'s12',-2.45,1.05,(1.42,2.42,2.3));M.area((-.6,-5.2,3.4),(-.4,0,1.6),(3.6,2.4),150,(1,.95,.88));X,Y=-.62,-2.35
    def fn(p,t,L):
        w=abs(math.sin(t*4.2));g=V((-.15,-.40,.40+.05*w));Q_=p.handq('R',V((.3,-.1,1)),V((.15,-1,.25)));p.arm('R',g,Q_,V((-.8,.5,-.5)));p.curl('R',.75,idx=.05,thumb=.5);rest(p,'L');p.look(L(V((.2,-5,1.0))).lerp(L(V((.4,0,2.9))),S01((t-1.35)/.4)*(1-S01((t-2.9)/.4))),.75);p.face(.05,0,0,0,3);say(p,t,1.1,14)
    sitter(X,Y,26,n,fn,sm=(.4,.8));[heap(k,-.52+j*.13,-2.98,0,1.,j+2) for j,k in enumerate((3,7,1,5))];b,_,_=leafbook();b.location=(-.95,-2.92,0);b.rotation_euler.z=.25;shoot(n,lambda u,i:(mx((.95,-5.25,.95),(-.25,-5.45,.80),u),mx((.10,-1.2,1.08),(.02,-1.2,1.10),u),25.5))
def s13(n):
    """the flat hand lies on the floor; a shell starts to move when the edge of the hand reaches it, and the heaps are pushed into one"""
    chamber(n,'s13',-1.55,.42,(1.95,2.85,2.3));M.area((-.6,-5.2,3.4),(-.4,-1,.8),(3.6,2.4),170,(1,.95,.88));ry=-2.86;hy=ry+.050;hx=lambda t:way(t,[(0,(-.375,hy+.01,.050)),(.28,(-.355,hy,.005)),(1.34,(.10,hy,.005)),(1.62,(.10,hy,.005)),(2.1,(.03,hy+.03,.17)),(3,(.03,hy+.03,.17))]);r=random.Random(5);edge=.069;S_=[o for j in range(5) for o in heap((1,7,9,9,4)[j],-.235+j*.105,ry,0,1.15,j+3)];S_.sort(key=lambda o:-o.location.x);off=[];q=0
    while len(off)<len(S_) and q<60000:
        q+=1;a=(r.uniform(0,.045+.0035*len(off)+q*2e-6),r.uniform(-.058,.052))
        if all(math.hypot(a[0]-b[0],a[1]-b[1])>.0225 for b in off):off.append(a)
    off.sort(key=lambda a:-a[0])
    for o,(ax,ay) in zip(S_,off):
        e=V(o.location);z=o.rotation_euler.z;up=o.rotation_euler.x;w=r.uniform(-5,5)
        for i in range(1,n+1):
            t=min(sec(i),1.34);x=e.x;k=0.
            if t>.28:
                E_=hx(t).x+edge;k=S01((E_-e.x)/.16)
                if E_>e.x:x=E_+ax*k
            d=x-e.x;lay(o,x,e.y+(ry+ay-e.y)*k,0,z+w*d*2.2,abs(up)>1,1.15);o.keyframe_insert('location',frame=i);o.keyframe_insert('rotation_euler',frame=i)
    def fn(p,t,L):press(p,'R',L(hx(t)));rest(p,'L');p.look(L(V((hx(t).x+.08,ry,0))),.8)
    sitter(-.13,-2.385,0,n,fn);shoot(n,lambda u,i:(V((-.21+.34*u,-3.42,.19)),V((-.13+.25*u,-2.6,.10)),30),fstop=5.,focus=lambda i:(hx(sec(i)).x+.05,ry,.02),near=.02)
def s14(n):
    sun_=sky(17.2,250,5.6,.36,rot=.2,warm=(1,.86,.62));room('s14',n,LIME,6.2,5.4,4.3,-1.03,1.03,wl=(-1.44,-.76,2.06,3.94),size=k2('s14',.64));M.area((1.5,-5.,3.),(0,-1,1),(3.5,2.5),42,(.80,.88,1.))
    for i in range(1,n+1):a=math.radians(250.9-1.8*(i-1)/n);sun_.rotation_euler=V((math.sin(a)*math.cos(.30),math.cos(a)*math.cos(.30),math.sin(.30))).to_track_quat('Z','Y').to_euler();sun_.keyframe_insert('rotation_euler',frame=i)
    def fn(p,t,L):
        k=S01((t-.15)/.6);p.add('spine',Rx(-9*k));p.add('chest',Rx(-4*k))
        for S_,x in H.SD:palm(p,S_,V((x*.31,-.27,.235)).lerp(V((x*.34,.26,.07)),k)+V((x*.05,0,.07))*math.sin(k*math.pi),(x*.35,-1,-.35) if k<.5 else (x*.9,.35,-.25))
        p.look(L(V((-.1,0,1.95))).lerp(L(V((.3,-5,.9))),S01((t-3.0)/.45)),.85);p.face(0,0,3)
    sitter(.34,-1.72,-38,n,fn,ln=4,sm=(.5,1.1));[heap(k,-.02+j*.12,-2.28,0,1.,j+2) for j,k in enumerate((2,1,4,8))];M.area((-.6,-3.2,2.2),(.3,-1.7,.6),(1.2,1.2),16,(1,.90,.74));shoot(n,lambda u,i:(orb((.10,-1.1,1.1),30-52*u,1-1*u,3.9),V((.08,-.9,1.12)),30))
# ================= the turn =================
def s15(n):
    garden(n,'s15',.50,-1.66,1.20,holes=(),light=dict(az=208));X,Y=.38,-1.85
    def ge(p,i,L):
        t=sec(i+1);k=S01((t-.1)/1.5);lean(p,8+20*k,.05*k,.05*k);g=V((-.20,-.38,1.10)).lerp(V((-.24,-.52,1.06)),k);palm(p,'R',g+V((0,0,.02*math.sin(t*9))),(.15,-1,-.40),True,.16);palm(p,'L',V((.24,-.22,.84)),(-.1,-.8,-.5));p.look(V((-.35,-2.,.95)),.9);p.face(0,-4,-6,0,6*S01((t-.6)/.4));say(p,t,1.,13)
    face(.3,-2.3,1.3);P=man('gentil',X,Y,0,-8,n,ge);expr(P,[(1,0),(n,.4)]);sitter(-.44,-3.02,184,n,lambda p,t,L:(rest(p,'L'),rest(p,'R'),p.look(L(V((.3,-1.9,1.4))),.9)),sm=(0,0));shoot(n,lambda u,i:(mx((.0,-4.05,1.18),(.06,-3.55,1.22),u),mx((.10,-1.9,1.34),(.22,-1.9,1.26),u),37),fstop=3.6,focus=lambda i:(X-.05,Y-.35,1.35))
def s16(n):
    court(n,'s16',.50,-1.05,.55,dict(elev=46,az=196,rot=.8),seed=4)
    def fn(p,t,L):
        k=S01((t-.85)/.55);rest(p,'L');palm(p,'R',V((-.17,-.42,.45)).lerp(V((-.24,-.33,.26)),k),(.2,-1,.2-.5*k),k<.5,.25);p.look(V((.10,-2,.95)).lerp(V((-.05,-.55,.05)),k),.85);p.face(.25*k,0,-8*k,0,3*(1-k))
        if t<.80:say(p,t,1.1,14)
    P=sitter(-.02,-1.72,0,n,fn,sm=(.5,0));expr(P,[(1,0),(22,0),(38,.9),(n,1.)],'worry');shoot(n,lambda u,i:(orb((-.02,-1.72,.80),34-62*u,-6+3*u,1.72),(-.02,-1.3,.90),32),fstop=5.,focus=lambda i:(0,-1.85,.82),e=lambda k:.35*k+.65*S01(k))
# ================= memory =================
def shore(n,play,light=sky,lk={},**k):
    light(**lk);beach(n,7.,**k);R,o=sail(play,n,*Z.PLAY[play],(0,0,0),0,.42,'sail',COTTON,.14);b=boat(1.);b.location=(4.6,2.2,.02);b.rotation_euler=(.10,0,.5);b2=boat(.9);b2.location=(-5.6,3.0,0);b2.rotation_euler=(-.08,0,-.4);Z.palms(n,[(-8.5,-1,0),(9.,1.5,0),(11,-2,0)],5);return R
def s17(n):
    shore(n,'s17',lk=dict(elev=42,az=214,rot=.4));X,Y=.80,-1.7
    def fn(p,t,L):rest(p,'L');rest(p,'R');p.look(L(V((-.4,0,1.9))),.9);p.face(0,0,0)
    sitter(X,Y,142,n,fn,sm=(.1,.1));b=bag(.085,.15);b.location=(.38,-1.95,0);C.birds(n,(-8,22,8),4,v=(3,1,.2),s=.6);shoot(n,lambda u,i:(mx((-1.25,-6.9,.62),(-.25,-6.3,1.25),u),mx((.08,0,1.12),(.05,0,1.28),u),30))
def s18(n):
    shore(n,'s18',lk=dict(elev=42,az=214,rot=.4));X,Y=.66,-2.05
    def fn(p,t,L):rest(p,'L');k=S01((t-.9)/.5);palm(p,'R',V((-.30,-.27,.235)),(-.2,-1,-.3));p.look(L(V((-.55,0,2.2))),.95);p.face(.1+.2*k,0,-2,0,-2*k);say(p,t,.7*(1-k),12)
    P=sitter(X,Y,-112,n,fn,sm=(0,0));expr(P,[(1,.1),(24,.2),(40,.9),(n,1.)],'worry');shoot(n,lambda u,i:(mx((.35,-4.75,1.00),(-.15,-4.70,.95),u),mx((.10,0,1.42),(.14,0,1.40),u),30),fstop=8.,focus=lambda i:(0,-1.1,1.5))
def s19(n):
    sky(56,204,rot=1.3);ground(('#cfc3ae','#e6dcc8','#f6efe0'),-14,14,-14,.2,None,n,st=.07,rough=.25,name='court',peb=30);wall('s19',n,-8,8,6.6,-2.7,-3.2,0,MILK,size=Z.PLAY['s19']);behind(n,1.5,8,(-7,-4.5,4.8,7.5),False)
    def gg(p,i,L):
        """he has said the word; now he looks at what comes out of it, a hand at his chin, head on one side"""
        t=sec(i+1);k=S01((t-.45)/.5);lean(p,3-5*S01((t-1.2)/.5));palm(p,'L',V((.10,-.20,1.02)),(-.9,-.3,.05),True,.3);g=V((-.20,-.26,1.10)).lerp(V((-.05,-.165,1.43)),k);Q_=p.handq('R',V((.6,-.3,.5)),V((.45,.15,.85)));p.arm('R',g-V((0,.0,.06)),Q_,V((-.8,-.1,-.8)));p.curl('R',.55,idx=.35,thumb=.3);a=S01((t-1.15)/1.1);p.look(L(V((-1.72,0,3.1)).lerp(V((-.55,0,3.0)),a)),.95);p.add('head',Ry(9*k-16*S01((t-1.7)/.5)))
    P=man('muttu',.80,-.80,0,-96,n,gg);expr(P,[(1,.1),(n,.5)],'worry');shoot(n,lambda u,i:(mx((-.45,-6.3,.34),(.02,-6.1,.62),u),mx((-.28,0,1.50),(.02,0,2.05),u),22.5))
# ================= the truth =================
def claym():return B.ground('ball',('#8a4528','#b5653c','#d08a5c'),14.,.35,.004,rough=.85)
def s20(n):
    court(n,'s20',.56,-1.30,.0,dict(elev=40,az=200,rot=1.5),seed=6);b=B.mesh('ball',*B.ball(0,0,0,.078,n=40,m=26),claym(),True);bp=lambda t:way(t,[(0,(.92,-3.00,.58)),(.35,(.80,-2.98,.68)),(1.9,(.16,-2.92,.96)),(3,(.15,-2.92,.97))]);X,Y=.69,-2.52
    for i in range(1,n+1):key(b,i,loc=bp(sec(i)),rot=(0,0,sec(i)*.8))
    def ge(p,i,L):
        t=sec(i+1);lean(p,4);c=L(bp(t));Q_=p.handq('R',V((.55,-.15,.8)),V((.55,-.75,.15)));p.arm('R',c+V((-.092,.095,-.055)),Q_,V((-.7,.4,-.8)));p.curl('R',.42,idx=.36,thumb=.35,spread=3);p.look(c,.8)
    P=man('gentil',X,Y,-.42,-34,n,ge);P.body.visible_shadow=False;shoot(n,lambda u,i:(mx((-.42,-4.3,1.02),(.10,-4.25,1.10),u),mx((.05,-.9,1.22),(.06,-.9,1.26),u),33),fstop=7.,focus=lambda i:(0,-1.2,1.4))
def s21(n):
    sky(25,268,5.4,.42,rot=.3,warm=(1,.86,.62));ground(RED,-5,5,-5,6,st=.02,rough=.22,name='sd',peb=0);wall(None,n,-7,7,3.,y=3.4,cols=ROSE);r=.040;b=B.mesh('ball',*B.ball(0,0,0,r,n=48,m=32),claym(),True);lay(cowrie(True,1),.026,-.014,.001,.55,False,1.5);by=lambda t:-.115+.112*S01((t-.05)/.75)
    for i in range(1,n+1):key(b,i,loc=(-.075,by(sec(i)),r),rot=(by(sec(i))/r*-1,0,.4))
    def fn(p,i,L):c=V((-.075,by(sec(i+1)),r));Q_=p.handq('R',V((.2,-.25,.9)),V((.55,-.25,-.75)));p.arm('R',L(c+V((-.070,.0,.098))),Q_,V((-.9,.3,.2)));p.curl('R',.34,idx=.30,thumb=.25,spread=4)
    P=man('gentil',-.46,.42,-1.06,28,n,fn);P.body.visible_shadow=False;shoot(n,lambda u,i:(mx((.040,-.34,.085),(.000,-.31,.100),u),(-.030,0,.006),40),fstop=8.,near=.02)
# ================= the secret =================
def s22(n):
    garden(n,'s22',.52,-1.42,1.62,cols=LEMON,holes=(),light=dict(az=196,rot=.9))
    def ge(p,i,L):
        t=sec(i+1);k=S01((t-.05)/.8);lean(p,10+18*k,.10*k,.06*k)
        for S_,x in H.SD:palm(p,S_,V((x*.17,-.42,.98)).lerp(V((x*.15,-.56,.98)),k)+V((0,0,.012*math.sin(t*11+x))),(-x*.25,-1,-.42),True,.10)
        p.look(V((.0,-2.2,.72)),.95);p.face(0,0,-8,0,7);say(p,t,.9,13)
    face(0,-2.5,1.2);P=man('gentil',.02,-2.05,0,2,n,ge);expr(P,[(1,.3),(n,1.1)]);shoot(n,lambda u,i:(mx((.10,-4.05,.86),(-.04,-3.95,.92),u),mx((.0,-1.7,1.24),(.0,-1.7,1.18),u),32))
def s23(n):
    veranda(n,'s23',.46,-.92,1.02,dict(az=204,rot=.3),pill=False)
    def fn(p,t,L):
        k=S01((t-.05)/.7);p.add('spine',Rx(15*k));p.add('chest',Rx(5*k));p.look(V((.02,-2.,.98-.10*k)),.9);w=S01((t-1.45)/.12)*(1-S01((t-1.62)/.12));u=S01((t-.30)/.45);p.face(w,0,2,0,3+4*u);Qh,Xh=p.g('head');m=Xh+Qh@V((-.004,-.140,.045));g=V((-.22,-.36,.50)).lerp(m,u);Q_=p.handq('R',V((.75,-.35,.25)),V((.12,-.10,1)));e=V((0,0,0))
        for _ in range(3):p.arm('R',g+e-V((0,0,.085)),Q_,V((-.9,-.1,-.8)));p.curl('R',.95,idx=.04,thumb=.75);b=p.g('ind2R');v=p.s.fg['ind'][3]-p.s.fg['ind'][2];e+=g-(b[1]+b[0]@V((-v.x,v.y,v.z))*.6)
        rest(p,'L')
    sitter(.02,-2.2,4,n,fn,sm=(.3,1.2));shoot(n,lambda u,i:(mx((.30,-3.92,.88),(-.06,-3.62,.86),u),mx((.0,-1.9,.99),(-.02,-1.9,.95),u),31),fstop=5.,focus=lambda i:(0,-2.42,.84))
def s24(n):
    """from high above: they walk on opposite sides of a circle, 1.3 m apart, and never meet; each pulls his own shadow along"""
    sky(64,230,rot=.5);k=.64;ground(('#c6a06c','#dcbd8a','#eed6aa'),-8,8,-8,8,'s24',n,(-2.7*k,-2.7*k,0),.05,.3,'snd',30,size=k2('s24',k));r0=.62
    for kd,a0 in(('muttu',0.),('gentil',-math.pi)):
        P=Z.person(kd);w=lambda t:1.6*t+.55+a0;pth=[(math.sin(w(q*n/24/24))*r0,math.cos(w(q*n/24/24))*r0,0) for q in range(25)]
        def fn(p,i,kd=kd):
            t=sec(i+1)
            if kd=='gentil':palm(p,'R',V((-.20,-.44,1.14+.04*math.sin(t*9))),(.2,-1,.2),True,.2);palm(p,'L',V((.20,-.36,1.02)),(-.1,-1,.1),True,.2);p.look(V((.9,-.6,1.6)),.7);p.face(0,0,0,6,6);say(p,t,.8)
            else:palm(p,'R',V((-.36,-.10,1.28+.05*math.sin(t*8))),(-.5,-.2,.8),False,.1);p.look(V((.5,-1,1.9)),.4)
        walk(P,n,pth,fn);expr(P,[(1,.6),(n,.9)])
    shoot(n,lambda u,i:(V((.0,-2.25,7.3-.35*u)),V((0,-.42,0)),46,-6+12*u))
def s25(n):
    sky(45,212,rot=1.0);ground(RED);wall('s25',n,-8,8,4.4,-3.35,.12,0,LIME,((1.18,2.20,-.1,2.35),),size=k2('s25',.72));sea(n,16,-1.2);Z.palms(n,[(3.4,7,-.6),(-4.5,4,0),(-7,5,0),(6.5,4,0)],4);P=Z.person('muttu');bg=bag(.09,.16);give(P,bg);pth=smooth([(.55,-1.15,0),(1.15,-.85,0),(1.60,-.25,0),(1.78,.6,0),(1.95,1.7,0),(2.1,2.7,0)],6);L_=1.35*n/24;q=[pth[0]];d=0
    def fn(p,i):g=V((-.24,-.05+.08*math.sin(i*.17),.775));put(P,bg,i,g-V((0,0,.19)));fist(p,'R',g,.85,(0,0,1),(0,-.3,-1));p.face(0,0,0,0,2)
    for a,b in zip(pth,pth[1:]):
        d+=(b-a).length;q.append(b)
        if d>L_:break
    walk(P,n,q,fn);expr(P,[(1,.5),(n,.8)]);shoot(n,lambda u,i:(mx((-.15,-5.9,1.25),(.45,-5.7,1.20),u),mx((-.05,0,.92),(.75,0,.92),u),29))
# ================= the night =================
def moonball(at,R):
    """the real moon: first bright, then the Earth's shadow slides over it and it turns dull copper"""
    s=Sh('noairmoon');tc=s.node('ShaderNodeTexCoord');x,y,z=s.xyz(tc.outputs['Object']);cv=s.val('cv',3.);v=s.noise(tc.outputs['Object'],1.5,7,.55);f=s.noise(tc.outputs['Object'],6.,6,.6);a=s.ramp(v*.72+f*.28,(.36,'#8f8c86'),(.50,'#cfcabb'),(.62,'#f6f0dc'));d=((x-cv)*(x-cv)+(z-cv*.16)*(z-cv*.16)).sqrt();u=d.ss(1.62,1.42);c=s.mix(u,a,s.mix(1.,a,'#7a2c14','MULTIPLY'));s.set(Base_Color='#000000',Roughness=1.,Specular_IOR_Level=0.,Emission_Color=c,Emission_Strength=u*-.42+1.05);m=s.done();o=B.mesh('moonb',*B.ball(0,0,0,1,n=64,m=40),m,True);o.scale=(R,)*3;o.location=at;o.visible_shadow=False;return m,o
def s26(n):
    M.night(1.25,.42,.26,206,40);MP=V((34,300,168));m,o=moonball(MP,30);keyval(m,'cv',[(1,2.63)]+[(i,2.63*(1-S01((sec(i)-.55)/2.0))) for i in range(4,n+2,2)]);sl=[q for q in bpy.data.lights if q.type=='SUN'][0]
    for i in range(1,n+1,3):k=S01((sec(i)-.8)/1.9);sl.energy=1.35-.75*k;sl.color=mx((.66,.78,1.),(.95,.62,.50),k);sl.keyframe_insert('energy',frame=i);sl.keyframe_insert('color',frame=i)
    beach(n,7.,cols=('#b8a888','#d6c8a8','#ece2c8'));b=boat(1.);b.location=(-3.4,3.0,.02);b.rotation_euler=(.1,0,.5);dr=(MP-V((.25,-.5,1.3))).normalized();st,T_=hold_scope(1.22,1.,(.22,-.28,0),dr);e=V(T_.location)+dr*T_['eye'];M.area((-2.4,-3.6,2.2),(.3,-.8,1.2),(1.6,1.6),26,(1,.72,.44))
    def ge(p,i,L):
        t=sec(i+1);k=S01((t-2.0)/.5);lean(p,9-9*k,.06*(1-k));fist(p,'L',L(e+dr*.22+V((.02,0,-.055))),.6,(0,-.9,.35),(-.5,-.6,-.2));palm(p,'R',V((-.22,-.24,1.02)).lerp(V((-.26,-.30,1.16)),k),(.1,-.9,.2),True);p.look(L(MP),.95);p.face(.0,0,4*k,4*k,6*k)
    P=man('gentil',e.x+.36,e.y-.10,0,172,n,ge);expr(P,[(1,.2),(n,1.)]);shoot(n,lambda u,i:(mx((-.95,-5.0,.60),(-.45,-4.9,1.05),u),mx((.30,0,1.36),(.30,0,1.62),u),29))
# ================= how good was it =================
RX=.0262;N1,N2=45,46
def rows(n,tm,y=(-2.90,-2.965),x0=-.59,sh=None,last=0):
    """two rows of shells: real length (upper) and computed length (lower, one more: 219 minutes against 214.5). tm(j,q) = second at which shell j lands. sh(t) = slide of the lower row"""
    r=random.Random(7)
    for q,(k,yy) in enumerate(((N1,y[0]),(N2-last,y[1]))):
        for j in range(k):
            o=cowrie(True,j+q);rz=1.57+r.uniform(-.14,.14);e=V((x0+j*RX,yy,0));up=q==1;t0=tm(j,q) if tm else -1
            if sh:
                for i in range(1,n+1):s_=sh(sec(i)-.0025*(N2-j)) if q else 0;lay(o,e.x+s_,e.y,0,rz+(s_*2.*math.sin(j)),up,1.2);o.keyframe_insert('location',frame=i);o.keyframe_insert('rotation_euler',frame=i)
            elif t0<0:lay(o,*e,rz,up,1.2)
            else:
                f=max(1,int(1+t0*24))
                for c in range(6):u=min(1,c/4);lay(o,e.x,e.y,.05*(1-u*u),rz+(1-u)*.8,up,1.2);o.keyframe_insert('location',frame=f+c);o.keyframe_insert('rotation_euler',frame=f+c)
                key(o,1,hide=True);key(o,max(2,f),hide=False)
def sandyard(n,play,k,ox,oz,hh):
    sky(40,214,rot=.8);ground(('#c6a06c','#dcbd8a','#eed6aa'),-7,7,-8,2,st=.05,rough=.35,name='sd',peb=0);wall(play,n,-8,8,hh,ox,oz,0,ROSE,size=k2(play,k));behind(n,1.2,5,(-6,-3,2.2,5.5),False)
def s27(n):
    """the row is nearly done; his hand lays the last four shells, the last one is one too many. On the wall the moon of the shells and the real moon slide together"""
    sandyard(n,'s27',.62,-.35,.0,3.0);TL=[1.75,2.20,2.65,3.10];slot=lambda j:V((-.59+(N2-4+j)*RX,-2.965,0.));pile=[V((-.59+N2*RX+.045+.030*(j%2),-2.93-.034*(j//2),0.)) for j in range(4)];rows(n,lambda j,q:-1.,last=4);ps=slot(3);K_=[(0,slot(0)+V((.14,.22,.16))),(1.05,slot(0)+V((.10,.14,.11)))]
    for j,tl in enumerate(TL):K_+=[(tl-.27,pile[j]+V((0,0,.010))),(tl-.22,pile[j]+V((0,0,.012))),(tl-.10,pile[j].lerp(slot(j),.55)+V((0,0,.040))),(tl,slot(j)+V((0,0,.010))),(tl+.05,slot(j)+V((0,0,.012)))]
    K_+=[(3.65,ps+V((.16,.20,.15))),(9,ps+V((.16,.20,.15)))];hp=lambda t:way(t,K_)
    for j,tl in enumerate(TL):
        o=cowrie(True,j+N2)
        for i in range(1,n+1):t=sec(i);p=pile[j] if t<tl-.245 else slot(j) if t>tl else hp(t)-V((0,0,.010));lay(o,p.x,p.y,max(0.,p.z),1.57+.12*math.sin(j*3)+(.9 if t<tl-.245 else .9*(1-S01((t-tl+.245)/.2))),True,1.2);o.keyframe_insert('location',frame=i);o.keyframe_insert('rotation_euler',frame=i)
    def fn(p,t,L):pinch(p,'R',L(hp(t)),(-.30,-.95,.15),(.25,-.10,-.95));rest(p,'L');p.look(L(slot(1)),.8)
    sitter(ps.x+.33,-2.47,-10,n,fn);shoot(n,lambda u,i:(mx((-.56,-3.36,.17),(ps.x-.07,-3.46,.20),u),mx((-.34,-2.72,.0),(ps.x-.01,-2.72,.03),u),31),fstop=6.3,focus=lambda i:mx((-.35,-2.93,.01),(ps.x,-2.95,.01),glide((i-1)/(n-1))),near=.02,e=lambda k:S01(k/.72)*.9+.1*k)
def s28(n):
    sandyard(n,'s28',.46,-1.56,.34,3.6);sh=lambda t:.125*S01((t-.40)/1.0);rows(n,None,sh=sh);x0=-.59;hp=lambda t:V((x0-.016+sh(t),-2.965,.016)) if t<1.5 else way(t,[(1.5,(x0-.016+.125,-2.965,.016)),(2.1,(x0-.02,-2.80,.13))])
    def fn(p,i,L):kneel(p,24);g=L(hp(sec(i+1)));Q_=p.handq('L',V((.1,-.3,1)),V((.35,-.75,-.55)));p.arm('L',g+V((-.05,.13,.075)),Q_,V((.8,.4,.2)));p.curl('L',.55,idx=.12,thumb=.5);palm(p,'R',V((-.20,-.36,.42)),(.1,-1,-.3));p.look(L(V((-.3,-2.95,0))),.8)
    man('gentil',-.95,-2.50,0,30,n,fn);shoot(n,lambda u,i:(mx((-.36,-3.50,.22),(-.34,-3.98,.44),u),mx((-.38,-2.5,-.04),(-.36,-1.6,.0),u),26),fstop=8.,focus=lambda i:mx((-.4,-2.96,.0),(-.2,-1.5,.8),S01((sec(i)-.6)/.7)),near=.02)
# ================= where the knowledge was =================
def s29(n):
    sky(**{**GOLDEN,'rot':.4});ground(RED,-14,14,-10,1);wall('s29',n,-10,11,4.4,-4.9,.55,0,LIME,size=k2('s29',.70));behind(n,1.5,11,(-8,-5,-2,1.5,4.8,8.5));xm=-4.9+(1.15+6*1.92)*.70
    def fn(p,t,L):rest(p,'L');k=S01((t-3.0)/.45);rest(p,'R');p.look(L(V((xm-1.4,-.2,1.3))).lerp(L(V((xm-.6,-6,1.1))),k),.85);p.face(0,0,0,0,3*k)
    sitter(xm-.15,-1.05,-10,n,fn,sm=(.3,1.0));b=bag(.085,.15);b.location=(xm-.62,-1.35,0);lay(cowrie(True,1),xm-.42,-1.62,.0,.4,False,1.2);shoot(n,lambda u,i:(mx((-4.3,-4.7,1.22),(xm-.22,-4.45,1.05),u),mx((-3.35,0,1.22),(xm-.20,0,.98),u),29),e=lambda k:.45*k+.55*S01(k))
# ================= the cloud =================
def s30(n):
    morning(26,232,4.6,.74,rot=.7);beach(n,7.);b=boat(1.);b.location=(-2.6,3.2,.02);b.rotation_euler=(.1,0,.6);dr=V((-.95,-.20,.22)).normalized();st,T_=hold_scope(1.835,1.,(-.10,-1.55,0),dr);e=V(T_.location)+dr*T_['eye']
    def ge(p,i,L):
        t=sec(i+1);k=1-S01((t-.15)/.55);z=S01((t-1.35)/.35);lean(p,13-11*z,.0);fist(p,'R',L(e+dr*.30+V((0,0,-.055))),.55,(.1,-.9,.4),(.5,-.5,-.2));palm(p,'L',V((.22,-.26,1.02)).lerp(V((.26,-.34,1.25)),z),(-.1,-.9,.3),True);p.look(L(e+dr*9+V((0,0,-.4*k))),.95);p.face(.55*(1-k)*(1-z),0,3*z,5*z,7*z)
    face(e.x+.1,e.y-.1,1.5,6.,-.6);P=man('gentil',e.x+.200,e.y+.078,0,-78,n,ge);expr(P,[(1,.2),(int(n*.6),.5),(n,1.4)]);shoot(n,lambda u,i:(mx((.95,-3.05,1.36),(.12,-3.15,1.30),u),mx((.50,-1.7,1.42),(.38,-1.6,1.42),u),37),fstop=4.,focus=lambda i:(e.x+.1,e.y-.05,1.5))
def s31(n):
    shore(n,'s31',morning,dict(elev=28,az=214,strength=4.8,fill=.78,rot=1.4));sl=[q for q in bpy.data.lights if q.type=='SUN'][0]
    for i in range(1,n+1,3):sl.energy=4.8-2.9*S01((sec(i)-1.15)/.75);sl.keyframe_insert('energy',frame=i)
    X,Y=1.02,-1.97;d0=V((-.72,.50,.46)).normalized();d1=V((-.80,.42,-.34)).normalized();st,T_=hold_scope(1.20,1.,(.62,-1.75,0),d0);c=V((.62,-1.75,1.20));f=lambda t:S01((t-2.35)/.65)
    for i in range(1,n+1):d=d0.lerp(d1,f(sec(i))).normalized();aim(T_,c-d*.12,d,i)
    def ge(p,i,L):
        t=sec(i+1);k=f(t);d=d0.lerp(d1,k).normalized();e=c-d*.12+d*T_['eye'];a=S01((t-1.5)/.3);lean(p,6+3*k,.02);fist(p,'R',L(e.lerp(c,.45)+V((0,0,-.06))),.55,(.1,-.9,.3),(.5,-.5,-.2));palm(p,'L',V((.24,-.24,.95)).lerp(V((.20,-.05,.86)),k),(-.1,-.9,.1-.8*k),True);p.look(L(V((-.3,0,2.9))).lerp(V((-.1,-1.,.2)),k),.9);p.face(.3*k,0,-5*k,3*a*(1-k),-3*k)
    P=man('gentil',X,Y,0,-116,n,ge);expr(P,[(1,.9),(31,.9),(45,0),(n,0)]);expr(P,[(1,0),(34,0),(48,1.),(n,1.1)],'worry');shoot(n,lambda u,i:(mx((1.30,-7.0,1.05),(.45,-6.2,1.10),u),mx((.14,0,1.35),(.12,0,1.20),u),30))
def s32(n):
    court(n,'s32',.74,-1.50,.05,GOLDEN,seed=2);X,Y=-.50,-2.62;ry=-3.13;row(-.47,ry,6,.034,2,s=1.2);b=V((-.262,ry-.002,.0));o=cowrie(True,1);carry(o,n,lambda t:way(t,[(0,b+V((.0,.02,.060))),(.05,b+V((.0,.02,.058))),(.40,b+V((0,0,.0005))),(9,b+V((0,0,.0005)))]),1.45,s=1.2)
    def fn(p,t,L):
        g=way(t,[(.0,b+V((0,.02,.063))),(.05,b+V((0,.02,.061))),(.40,b+V((0,0,.006))),(.55,b+V((0,0,.008))),(1.10,b+V((-.02,.22,.14))),(1.5,V((-.24,-2.86,.235)))]);pinch(p,'L',L(g),(-.9,-.15,.25),(.0,-.45,-.9))
        if t>1.2:
            k=S01((t-1.2)/.4);q=dict(p.q);rest(p,'L');r_=p.q;p.q={a:(q[a].slerp(r_[a],k) if a in q and a in r_ else r_.get(a,q.get(a))) for a in set(q)|set(r_)}
        rest(p,'R');c=S01((t-.75)/.45);p.look(L(b).lerp(L(V((-.06,-5.2,.62))),c),.85);p.face(0,0,-10*(1-c),0,2+5*S01((t-1.45)/.3)*(1-S01((t-2.9)/.4)));p.add('head',Ry(-5*S01((t-1.5)/.4)))
    P=sitter(X,Y,16,n,fn);expr(P,[(1,.4),(26,.5),(48,1.3),(n,1.4)]);shoot(n,lambda u,i:(mx((-.255,-3.44,.065),(-.10,-4.45,.42),u),mx((-.28,-2.2,.07),(-.08,-1.6,.72),u),25.5),fstop=7.,focus=lambda i:mx((-.28,-3.13,.02),(-.45,-2.6,.6),S01((sec(i)-.5)/.7)),near=.02)
EXPO={'s14':.42,'s26':.35,'s12':.34,'s13':.34}
if __name__=='__main__':
    a=B.args();mode=a[0]
    for s in a[1:]:
        s,_,fx=s.partition('@');t=time.time();B.reset(3);fresh();n=frames(s)
        try:
            globals()[s](n);print('BUILT',s,round(time.time()-t,1),flush=True);D.air();B.setup((int(os.environ.get('SM','3')) if mode=='draft' else 16) if mode!='film' else 12,blur=mode=='film');bpy.context.scene.view_settings.exposure=EXPO.get(s,.16)
            if mode!='film':
                ks=[int(x) for x in fx.split(',')] if fx else [1+n//7,n//2,n]
                for i,k in enumerate(ks):t1=time.time();B.still(f'kd-{s}-{i}' if not fx else f'kdm-{s}-{k}',k,int(os.environ.get('PC','30' if mode=='still' else '20')));print('FRAME',s,k,'of',n,round(time.time()-t1,1),'s',flush=True)
            else:B.film(DIR+'/'+s,1,n)
            print('SHOT',s,n,'frames',round(time.time()-t,1),'s',flush=True)
        except Exception:import traceback;traceback.print_exc();print('FAILED',s,flush=True)
