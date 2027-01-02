"""The cane bridge of the Siang, Arunachal Pradesh. python3 canebridge_film.py -- draft|still|film <shot> ...   draft s05@12,30 = only those frames.
Shot times are raw narration seconds (episodes/arunachal-01-canebridge/words.txt); the film runs at TEMPO. Cameras are built inside the shots: there is no camera-canebridge.json.

CAMERA PLAN (written before the scenes)
shot  final s  size            height          direction            move                                   what changes
s01   3.8      close>wide      inside>outside  along, then up river  fly-through, out of the side           the last rings close; the woven tube hangs there, a man on it
s02   1.7      ext. close      hand height     from the left        arc close                              a lashing is pulled tight: cane on cane
s03   2.2      wide            worm's eye      along, straight up    rise of 10 m beside the line           a man walks overhead, a leaf falls, no pillar
s04   2.4      wide            beside it       along, other bank     tracking left                          the bridge undoes itself from the lens away, to nothing
s05   1.9      face close-up   eye level       front                rack focus, rope end to face           he lifts his eyes to the far bank
s06   1.8      wide            bird's eye      straight down        slow turn                              the empty raft leaves and is swept away
s07   1.5      medium          water level     upstream             pan right with the raft                the raft shoots past the lens in white water
s08   2.2      medium          eye level       front                leading in front                       three builders leave the river behind them
s09   1.8      full            low             behind               following, through ferns               the forest closes round them
s10   1.1      insert          low, right      side                 small dolly in                         the dao goes through the cane
s11   1.1      medium>tall     low             looking up           tilt up                                cane keeps coming down out of the canopy
s12   2.0      wide            raised          along the bank       dolly out                              two coaches are drawn beside one cane
s13   2.3      extreme wide    aerial          from downstream      high drift                             one cane, and how much is missing
s14   2.5      ext. close      above           right to left        arc close (other way)                  two split ends become one rope
s15   3.1      medium          eye level       all round            panorama right                         the rope grows from hand to hand along the bank
s16   1.6      full            hero low        from the raft        push in, low                           the coil goes on to the raft
s17   1.9      long>medium     over water      along the rope       the rope's own flight                  rope pays out, the raft slides across
s18   1.5      medium          chest           half circle left     orbit                                  the rope runs round a living tree
s19   1.6      close           water level up  along                 rise with the rope                     the wet rope lifts out of the river, water runs off
s20   3.3      wide>very wide  low>high        downstream           crane up                               second rope, third rope, all ropes
s21   2.7      full            eye level       profile              almost still, slow drift               one foot out, and back
s22   1.7      medium close    above           outside, front       arc, sinking a little                   the two ends of the hoop are pulled together
s23   2.7      tunnel          inside          backwards            fly backwards                          ring after ring closes in front of the lens
s24   1.5      close           foot level      front                pedestal                               the path is woven under bare feet
s25   2.5      his eyes        eye level       along                point of view                          two hands move along the two thick ropes
s26   2.4      extreme wide    bird's eye      straight down        descent                                two football pitches beside the bridge
s27   1.8      wide>medium     high>level      side                 crane down                             two villages meet on the bridge
s28   2.3      face close-up   slightly low    three-quarter        push in                                three fingers, a smile
s29   2.2      face close-up   eye level       front                dolly zoom                             the officer's face; the tube stretches behind him
s30   2.1      medium close    rope height     side                  tracking right                         gold turns grey, the hoop springs open, the side sags
s31   3.0      medium          tilted          inside               Dutch                                  the sides lean in on her; she waits
s32   3.2      medium          level           outside, left        tracking left                          old piece out, bright piece in, twice
s33   4.0      wide            turning         all round            full 360, one long take                years pass: grey turns gold, he walks on
s34   1.5      ext. close      foot level      along the weave      low glide with focus pull              new fibres, same footsteps
s35   2.4      wide            high            left                 pan to reveal                          from cane to a steel footbridge
s36   4.4      close>wide      inside>above    home bank, up river   crane up through the roof of the tube  the last knot; the bridge in the evening gorge"""
import sys,os,math,random,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,canebridge as C
from lib import V
from mathutils import Matrix,Quaternion
from canebridge import H,D,K,Sh,PL,keyval,sweep,ribbon,fb,key,act,lean,local,kneel,squat,Rx,Ry,Rz,S01,TAU,man,walk,give,put,chest,fist,grip,palm,expr,person,inst,empty,tq,h,zf,FW,L,Bridge,gorge,smooth
TEMPO=1.17;FPS=24;DIR='kf-canebridge'
T=[('s01',0),('s02',4.46),('s03',6.46),('s04',8.98),('s05',11.74),('s06',13.98),('s07',16.10),('s08',17.86),('s09',20.42),('s10',22.54),('s11',23.82),('s12',25.10),('s13',27.38),('s14',30.10),('s15',33.04),('s16',36.62),('s17',38.46),('s18',40.72),('s19',42.46),('s20',44.30),('s21',48.18),('s22',51.38),('s23',53.34),('s24',56.46),('s25',58.22),('s26',61.10),('s27',63.90),('s28',66.06),('s29',68.70),('s30',71.26),('s31',73.66),('s32',77.22),('s33',80.96),('s34',85.66),('s35',87.42),('s36',90.20),('end',95.3)]
F={a:(round(t/TEMPO*FPS),round(T[i+1][1]/TEMPO*FPS)) for i,(a,t) in enumerate(T[:-1])}
N=lambda s:F[s][1]-F[s][0]
RAW=dict(T)
def at(s,raw):return max(1,min(N(s),int((raw-RAW[s])/TEMPO*FPS)+1))          # frame inside shot s of a raw narration time
def glide(u):
    """slow start, glide, soft landing; never quite still"""
    s=u*u*u*(u*(6*u-15)+10);return .16*u+.84*s
def shoot(n,fn,w=2.5,fstop=None,focus=None,near=.03,e=glide):
    """fn(u 0..1, i) -> position, target, lens[, roll in degrees]. focus(u,i) -> world point that is sharp"""
    A=[]
    for i in range(1,n+1):q=fn(e((i-1)/(n-1)),i);A.append([*q[0],*q[1],q[2],q[3] if len(q)>3 else 0.])
    A=np.array(A,float)
    if w:R=int(w*3);kr=np.exp(-.5*(np.arange(-R,R+1)/w)**2);kr/=kr.sum();Z=np.pad(A,((R,R),(0,0)),'edge');A=np.stack([np.convolve(Z[:,j],kr,'valid') for j in range(8)],1)
    c=B.cam(30,fstop);c.data.clip_end=20000;c.data.clip_start=near
    for i in range(1,n+1):
        a=A[i-1];B.look(c,a[:3],a[3:6],math.radians(a[7]));c.data.lens=a[6];c.keyframe_insert('location',frame=i);c.keyframe_insert('rotation_quaternion',frame=i);c.data.keyframe_insert('lens',frame=i)
        if fstop:c.data.dof.focus_distance=(V(focus((i-1)/(n-1),i) if focus else a[3:6])-V(a[:3])).length;c.data.dof.keyframe_insert('focus_distance',frame=i)
    return c
def mixv(a,b,u):return V(a).lerp(V(b),u)
def orb(c,az,el,r):a,e=math.radians(az),math.radians(el);return V(c)+V((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*r        # az 0 = from -y, 90 = from +x
def two(t,a,b):return S01((t-a)/(b-a))
def deck(x,y=0.,dz=.035):return (x,y,float(zf(x))+dz)
def stroll(P,n,x0,x1,fn=None,y=0.):walk(P,n,[deck(x0+(x1-x0)*i/12,y) for i in range(13)],fn)
def hands_on(p,i,ph=0.,z=1.41,fw=.20,y=.555,amp=.08):
    """both hands glide along the two thick ropes"""
    for S_,x in H.SD:g=V((x*y,-fw-amp*math.sin(i*.16+ph+(0 if x>0 else math.pi)),z));fist(p,S_,g/p.P.h,.72,(0,-1,.05),(x*.25,0,-1),(x*.9,.3,-.5))
# ================= the hook =================
def s01(n):
    """down the tube while the last rings close, out through the side, and the bridge hangs in front of us, woven, with a man on it, away to the far bank"""
    gorge(n,trees=9000,rnear=(-70,70),ma=.4);X0=[q for q in C.HX if q>1.][0]-2.6;xi=X0+6.4;ke=.44;xc=lambda k:X0+6.4*min(1.,k/ke)**1.05
    a=Bridge(win=(X0-9,X0+46),grow='x',fat=1.5,ringd=.017,name='na');a.k('show',[(i,min(1.1,(xc((i-1)/(n-1))+6.2+max(0,i-n*.16)**2.05*.20+L)/(2*L))) for i in range(1,n+1,2)],('hoop','strip','strut'));C.ends(fat=2.);C.birds(n,(60,70,45),5)
    P=person('tado');xp=xi+5.6;stroll(P,n,xp+1.05*n/24,xp,lambda p,i:(hands_on(p,i),p.face(0,0,0,2,4)));expr(P,[(1,.6),(n,1.1)]);E=V((xp-3.7,-4.5,float(zf(xp))+1.65))
    def cam(u,i):
        k=(i-1)/(n-1);o=two(k,.34,.98);x=xc(k);p0=V((x,.03*math.sin(k*9),float(zf(x))+1.32));p=V((p0.x+(E.x-p0.x)*S01(o*1.02),p0.y+(E.y-p0.y)*o,p0.z+(E.z-p0.z)*o+.35*math.sin(math.pi*o)));y=math.radians(90-45*two(k,.36,.96));t=-.035-.165*o;return p,p+V((math.sin(y),math.cos(y),t))*20,21-2.5*o
    c=shoot(n,cam,1.6,e=lambda k:k)
    for i in range(1,n+1):c.data.clip_start=clipout(-c.matrix_world.translation.y if 0 else -cam(0,i)[0].y);c.data.keyframe_insert('clip_start',frame=i)
def clipout(d):
    """how much is cut away in front of the lens while it slips through the wall of the tube (d = how far out): no rope can sweep over the picture"""
    return .74+1.43*S01((d-.10)/.45)+.16*S01((d-2.)/1.5)*(1-S01((d-1.5)/1.3))
def nohead(P):
    """for his own eyes: the head is taken away"""
    o=P.body;v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);g=o.vertex_groups.new(name='hd');g.add([int(i) for i in np.nonzero(np.abs(v[:,0])<.215)[0]],1.,'REPLACE');m=o.modifiers.new('nh','MASK');m.vertex_group='hd';m.invert_vertex_group=True
def copy_full(m):
    """the same material without the 'show' animation: always complete"""
    nm=m.name+'_all'
    if nm in B._M:return B._M[nm]
    q=m.copy();q.name=nm;q.node_tree.animation_data_clear();q.node_tree.nodes['show'].outputs[0].default_value=9.;B._M[nm]=q;return q
def cross(x,a):
    """world point of the tube's skin at angle a"""
    y,z=C.sec(np.array(a));t=math.atan(float(C.dzf(x)));return V((x-float(z)*math.sin(t),float(y),float(zf(x))+float(z)*math.cos(t)))
def s02(n):
    gorge(n,trees=2500,bould=20,rnear=(-20,40),mists=C.MISTS[:3]);x0=C.dehoop(3.);Bridge(win=(x0-2.2,x0+2.2),name='na');a=min(C.RA,key=lambda q:abs(q+1.70));c=cross(x0,a);P=person('tado');P.root.location=(x0,-.40,float(zf(x0))+.17);P.root.rotation_euler.z=0;bpy.context.view_layer.update();l=local(x0,-.40,float(zf(x0))+.17,0,P.h)
    o=C.turns((0,0,0),.060,6,.021,.0085,name='bind',tilt=.012);o.location=c+V((0,-.02,0));o.rotation_euler=(.5,math.radians(90),0);keyval(B._M['c_bind'],'show',[(1,.12),(int(n*.45),.62),(int(n*.55),.62),(int(n*.92),1.05),(n+1,1.05)])
    pl=lambda i:.5-.5*math.cos(TAU*min(1.,i/(n*.96))*2)
    gl=lambda i:c+V((.15+.08*pl(i),-.055-.02*pl(i),.045+.03*pl(i)));gr=lambda i:c+V((-.15-.08*pl(i),-.055-.02*pl(i),-.035-.02*pl(i)))
    def fn(p,i,m,t):
        for S_,g,s in(('L',gl(i+1),1),('R',gr(i+1),-1)):d=(g-c).normalized();fist(p,S_,l(g),.92,tuple(d),(0,-.6,-1),(s*1.,.1,-.25))
        p.look(l(c),.6)
    act(P,1,n,fn,.2)
    for g,s in((gl,1),(gr,-1)):C.rod(lambda f,g=g,s=s:c+V((s*.050,-.065,.01*s)),lambda f,g=g,s=s:g(f)+(g(f)-c).normalized()*.10,n,.0075,C.ropem())
    shoot(n,lambda u,i:(orb(c,26-44*u,9+5*u,.92-.10*u),c+V((0,0,.01)),52),fstop=5.6)
def s03(n):
    gorge(n,trees=7000,rnear=(-40,50),mists=C.MISTS[:2],box=(-260,300,-260,420),up=1.,ma=.25);b=Bridge(win=(-6,34),fat=1.25,keys=('swing',),name='na');b.swing(n,.16,3.);C.ends(fat=1.6);C.birds(n,(60,20,70),4,v=(-5,2,.3),s=.8)
    P=person('boni');stroll(P,n,12.6,12.6-1.1*n/24,lambda p,i:hands_on(p,i));[P.root.keyframe_insert('location',frame=1)]
    k=K();v=[(0,-.5,0),(.20,-.18,.03),(.22,.12,.04),(0,.5,0),(-.22,.12,.04),(-.20,-.18,.03),(0,0,-.02)];k.add((v,[(6,0,1),(6,1,2),(6,2,3),(6,3,4),(6,4,5),(6,5,0)]),PL('leaffall','#ffcf3a',.5,emit=.12));o=k.build('leaf',True);o.scale=(.46,)*3
    for i in range(1,n+1):t=(i-1)/(n-1);key(o,i,loc=(4.6+.7*math.sin(t*9),-2.3+.6*math.sin(t*7.5+.6),11.6-7.2*t),rot=(1.1*math.sin(t*11),.9*math.cos(t*9),t*7))
    shoot(n,lambda u,i:(V((-3.5+6.5*u,-4.3+.9*u,.95+10.6*u)),V((11.+1.2*u,-.2,14.6+1.4*u)),21+1.*u),near=.05,e=lambda k:.35*k+.65*S01(k))
def s04(n):
    """close beside the bridge, looking down its length to the home bank: it lets go from the lens away, hoop by hoop, then rope by rope"""
    gorge(n,trees=9000,rnear=(-70,80),ma=.4);b=Bridge(win=(-6,44),fat=1.7,keys=('loose',),grow='x',ringd=.012,name='na');C.ends((-1,1),30,True,fat=1.6);e1=.64;rv=lambda k:.69*(1-min(1,k/e1)**1.35)-.03
    b.k('show',[(1,.70)]+[(int(1+(n-1)*k),rv(k)) for k in np.linspace(.03,e1,18)]+[(n+1,-.1)],('hoop','strip','foot'));b.k('show',[(1,-1)],('strut',))
    for q in range(10):
        r=(q+.5)/10;k=e1*max(0,min(1,(.66-r)/.69))**(1/1.35);f=1+(n-1)*k;b.sk('l%d'%q,[(max(1,f-1),0),(f+n*.18,1)])
    b.k('show',[(1,1.1),(int(n*.42),1.1),(int(n*.80),.06),(int(n*.90),.03),(int(n*.91),-.01),(n+1,-.01)],('rope',));b.k('show',[(1,1),(int(n*.40),1),(int(n*.41),-1),(n+1,-1)],('hand',));keyval(B._M['c_fan'],'show',[(1,2),(int(n*.90),2),(int(n*.91),-1),(n+1,-1)])
    shoot(n,lambda u,i:(V((34.5+2.0*u,-5.2+.6*u,float(zf(32))+2.3-.3*u)),V((26.6+1.6*u,1.4+.3*u,float(zf(30))+.35)),20.5))
# ================= the river =================
BK=(-56.5,24.)                                       # the work place on the home bank
def beach(n,near=(-70,-44,10,44),fine=.14,trees=6000,light=C.clear,lk={},bridge=False,pb=900,clr=(),**k):
    gorge(n,near,fine,trees,light=light,lk=lk,**{**dict(rnear=(near[2]-30,near[3]+60),bclear=((BK[0],BK[1],9),*clr),bbox=(-66,66,-40,190)),**k});C.pebbles(near,pb,3,clr)
    if near[0]<0:C.green((-90,-62,near[2]-12,near[3]+45),12,110,90,12,4,6,clear=clr,seed=7,dmin=62.5,tr=(7,12))
def s05(n):
    beach(n,(-64,-46,14,34),.10,bclear=((-56,24,6),));x,y=-55.6,25.;P=person('tado');P.root.location=(x,y,h(x,y));P.root.rotation_euler.z=math.radians(16);bpy.context.view_layer.update();z0=h(x,y);l=local(x,y,z0,16,P.h);up=int(n*.50)
    R=Matrix.Rotation(math.radians(16),3,'Z');w=lambda q:V((x,y,z0))+R@(V(q)*P.h);e0=w((-.09,-.40,1.20));e1=w((.13,-.35,1.05));P_=smooth([e0+V((-.012,-.06,.075)),e0,e1+V((0,0,.005)),w((.34,-.32,.86)),w((.56,-.28,.42)),w((.80,-.20,.05))],10);sweep('re',P_,.0165,C.canem('c_re'),12)
    tip=P_[0]
    for j in range(9):a=j*.7;sweep('fr',[tip,tip+V((.018*math.cos(a),-.014,.018*math.sin(a)+.02)),tip+V((.040*math.cos(a)-.01,-.02,.040*math.sin(a)+.062))],[.0042,.0035,.0012],C.canem('c_re'),5)
    def fn(p,i,m,t):
        fist(p,'R',l(e0)+V((0,0,-.005)),.85,(.9,-.2,.2),(.2,-.6,-1),(-1,.2,-.5));fist(p,'L',l(e1),.85,(-.9,.2,-.1),(0,-.6,-1),(1,.2,-.5));k=S01((i-up)/10);p.look(l(e0+V((0,0,.02))).lerp(l(V((x+12,y-9,z0+3.4))),k),.75);p.face(0,0,-12*(1-k),0,-2+9*k)
    act(P,1,n,fn,.3);expr(P,[(1,.35),(up,.5),(n,.85)],'worry');fc=w((0,-.08,1.60))
    shoot(n,lambda u,i:(w((-.32+.10*u,-1.50+.10*u,1.30+.06*u)),w((-.02,-.20,1.36+.05*u)),50),fstop=1.3,focus=lambda k,i:e0.lerp(fc,S01((i-n*.34)/11)))
def swept(i,n,p0=(-46.,30.),k=1.):
    """path of the empty raft: slow at the bank, then taken by the stream. returns x,y,turn"""
    t=i/24*k;s=3.2*t*t/(1+.28*t);return p0[0]+2.6*t+1.0*t*t,p0[1]-s*2.1,math.radians(88)+.30*t*t
def s06(n):
    beach(n,(-66,-42,8,44),.16,rnear=(-60,80),trees=3000,clr=((-51,30,3.2),),amp=1.1,rapid=.35);r=C.raft()
    for i in range(1,n+1):x,y,a=swept(i,n);C.bob(r,i,(x,y,.10),a)
    for kd,x,y,rz in(('c3',-50.9,32.1,80),('boni',-52.0,28.4,70)):
        P=person(kd);P.root.location=(x,y,h(x,y));P.root.rotation_euler.z=math.radians(rz);bpy.context.view_layer.update();l=local(x,y,h(x,y),rz,P.h);pole=B.mesh('pole',*B.tube((0,0,-1.1),(0,0,2.3),.022,.019,8),C.raftm());give(P,pole)
        def fn(p,i,m,t,l=l,pole=pole,P=P):
            k=S01(i/12);e=S01((i-14)/16);tip=V((-.10,-1.35-.55*k,-.15+.5*e));g=V((-.10,-.27-.13*k*(1-e),1.12));d=(g-tip).normalized();p.add('spine',Rx(8+10*k*(1-e)));fist(p,'R',g,.85,tuple(d),(.3,-.8,-.3),(-1,.3,-.3));fist(p,'L',g-d*.26,.85,tuple(d),(-.3,-.8,-.3),(1,.3,-.3));put(P,pole,i,g+d*.5,tq(d,(1,0,0)))
        act(P,1,n,fn,.3)
    def cam(u,i):x,y,a=swept(i,n);q=V((-47.5,26.5,0)).lerp(V((x,y,0)),.05+.58*u);return q+V((.0,-.35,15.5+5.5*u)),q,30,-14+30*u
    shoot(n,cam,3.)
def s07(n):
    R=[*C.RIVROCK[1:],(-34.5,3.5,1.7),(-22.5,9,1.3)];beach(n,(-60,-44,-20,10),.3,rocks=R,rnear=(-26,56),trees=8000,pb=60,amp=.9,speed=3.2,rapid=.0,calm=1.);r=C.raft();p=smooth([(-31.0,3.5,0),(-30.0,0,0),(-28.6,-3.2,0),(-27.2,-6.2,0),(-26.0,-9.3,0),(-25.2,-12.6,0)],20);m=len(p);P0=lambda i:p[min(m-1,int((i-1)/(n-1)*.97*(m-1)))]
    for i in range(1,n+1):k=(i-1)/(n-1);q=P0(i);C.bob(r,i,(q.x,q.y,.66+.12*math.sin(k*7+1)),math.radians(75)+1.1*k+.25*math.sin(k*6),.14,1.)
    for j,(f,cn) in enumerate(((int(n*.08),60),(int(n*.34),80),(int(n*.58),90),(int(n*.78),80))):q=P0(f);D.spray((q.x-.2,q.y-1.,.30),n,.024,cn,(-.3,-1.6,3.0),2.2,f,3+j,life=14)
    def cam(u,i):q=P0(i);c=V((-29.4,-11.6,.95+.2*u));d=V((q.x,q.y,.35))-c;a=min(math.radians(66),math.atan2(d.x,d.y));return c,c+V((math.sin(a),math.cos(a),-.03-.05*u))*8,25
    shoot(n,cam,3.5,e=lambda k:k)
# ================= into the forest =================
WALK=(-108.,-176.,43.4,.34,40.,4.2)
def woods(n,near,line,clr=(),nt=26,trees=5000,lk={},**k):
    gorge(n,near,.14,trees,ramp=WALK,lk=dict(dict(az=205,elev=54),**lk),bould=0,rnear=None,clear_=((-182,40,22),),excl=(near[0]-2,near[1]-1,near[2]-2,near[3]+2),mists=C.MISTS[:3],ma=.4);C.green(near,nt,**{**dict(nshrub=90,nfern=130,nban=9,nbam=5,ntf=7),**k},clear=clr,line=line,seed=5)
def s08(n):
    woods(n,(-140,-104,24,58),[((-142,40),(-112,40),1.15),((-112,40),(-85,30),3.5)],nt=14,nban=12,nfern=190)
    for kd,y,d,ph,sp in(('tado',39.85,0,0,1.25),('boni',40.75,1.15,1.,1.22),('c3',39.15,2.3,2.,1.24)):
        P=person(kd);a=(-117.6+d,y,h(-117.6+d,y));x1=a[0]-sp*n/24
        if kd=='tado':
            def fn(p,i,P=P):p.face(0,0,-2,0,2);p.set('neck',Rz(7*math.sin(i*.08)),Rx(-3))
        elif kd=='c3':
            da=C.dao(P)
            def fn(p,i,P=P,da=da):g=chest(p,-.23,-.10,-.46);fist(p,'R',g,.9,(.05,-.9,-.30),(.3,-.1,-1),(-1,.5,-.3));put(P,da,i,g,tq((.05,-.9,-.30),(0,-.3,1)));p.face(0,0,-2,0,2)
        else:
            co=C.coil(.20,6,.016,'scoil',2,.09);give(P,co)
            def fn(p,i,P=P,co=co):
                g=chest(p,.155,.0,.225);put(P,co,i,g+V((.04,.0,-.16)),tq((1,.05,.55),(0,1,0)));fist(p,'L',chest(p,.20,-.17,.06),.7,(0,.3,1),(-.6,-.6,-.3),(1,.1,-.7));p.face(0,8*math.sin(i*.07),0,2,5)
        walk(P,n,[a,(x1,y+.1,h(x1,y+.1))],fn);expr(P,[(1,.2),(n,.55)])
    shoot(n,lambda u,i:(V((-119.9-1.18*i/24,39.25+.25*u,h(-119.9-1.18*i/24,39.4)+1.30+.10*u)),V((-117.2-1.20*i/24,40.0,h(-117.2-1.2*i/24,40)+1.22)),31),e=lambda k:k)
def s09(n):
    woods(n,(-170,-128,20,62),[((-172,40),(-128,40),1.25)],nt=34,nfern=170,nban=12,ntf=10,tr=(13,19),lk=dict(elev=58,az=196))
    for kd,y,d in(('tado',39.8,0),('boni',40.6,1.3),('c3',39.5,2.7)):
        P=person(kd);x0=-142.5+d;x1=x0-1.3*n/24;walk(P,n,[(x0,y,h(x0,y)),(x1,y,h(x1,y))],lambda p,i:(p.set('neck',Rx(-10-8*S01(i/20))),p.set('head',Rx(-10-8*S01(i/20)))))
    f=C.fern(1,1.5);[inst(f,q,r_,s) for q,r_,s in(((-137.6,39.35,h(-137.6,39.35)-.1),20,1.1),((-137.4,41.15,h(-137.4,41.15)-.1),100,1.0))]
    shoot(n,lambda u,i:(V((-136.2-2.6*u,40.25-.1*u,h(-136.2-2.6*u,40.2)+.70+.75*u)),V((-145-2.2*u,40.1,h(-145-2.2*u,40.1)+1.5+2.2*u)),23))
def s10(n):
    woods(n,(-156,-136,32,48),[((-150,36),(-144,40.5),1.3)],nt=10,nfern=90,nshrub=70);c=V((-146.,40.,h(-146,40)));hit=int(n*.46);P=person('tado');X,Y=c.x-.24,c.y+.30;P.root.location=(X,Y,c.z);P.root.rotation_euler.z=math.radians(34);bpy.context.view_layer.update();l=local(X,Y,c.z,34,P.h)
    R=Matrix.Rotation(math.radians(34),3,'Z');cp=c+V((.0,0,.40));top=[cp,cp+V((.05,.06,.5)),cp+V((.0,.25,1.3)),cp+V((-.3,.8,3.2)),cp+V((-.2,1.4,6.)),cp+V((.3,1.8,9.))];st=C.cane(smooth([c+V((.03,-.02,-.1)),c+V((.015,-.005,.2)),cp],8),.021,'st');up=C.cane(smooth(top,8),.021,'st2');B.mesh('ce',*B.ball(*(cp-V((0,0,.002))),.0205,.0205,.006,12,6),PL('cutw','#fff0c4',.6,emit=.1),True)
    UP=lambda i:V((.050,-.02,.085))*S01((i-hit)/5)
    for i in range(1,n+1):key(up,i,loc=UP(i))
    ce=B.mesh('ce2',*B.ball(*(cp+V((0,0,.002))),.0205,.0205,.005,12,6),PL('cutw','#fff0c4',.6,emit=.1),True);[key(ce,i,loc=UP(i)) for i in range(1,n+1)]
    for o in bpy.data.objects:
        if o.name in('ce','ce2'):key(o,1,hide=True);key(o,hit,hide=False)          # no mark before the blow
    da=C.dao(P);g0=l(cp)
    def fn(p,i,m,t):
        kneel(p,20,.30);a=S01(i/(hit*.55));s=S01((i-hit*.62)/(hit*.38));e=S01((i-hit-2)/10);d0=V((-.42,-.15,.75));d1=V((.55,-.72,.05));g=(g0+V((-.34,.16,.05))).lerp(g0+V((-.42,.26,.52)),a).lerp(g0+V((-.235,.285,.012)),s).lerp(g0+V((-.20,.20,-.055)),e);d=V((.2,-.6,.5)).lerp(d0,a).lerp(V((.60,-.78,.0)),s).normalized();fist(p,'R',g,.92,tuple(d),(.4,-.5,-.7),(-1,.3,-.1));put(P,da,i,g,tq(d,(.55,.45,-.55)));fist(p,'L',l(cp+UP(i+1)+V((.022,.025,.235))),.8,(0,0,1),(-.6,-.7,0),(1,.2,-.2));p.look(g0,.7)
    act(P,1,n,fn,.1);D.chips(tuple(cp),[hit],14,2,.014,1.5,PL('chipw','#f4dca0',.8),(.5,-1,0))
    for a,b_,q in((-.02,-.27,.62),(.20,-.20,.55),(-.27,-.16,.55),(.36,-.05,.6)):inst(C.fern(2,.8),(c.x+a,c.y+b_,h(c.x+a,c.y+b_)-.06),a*400,q)
    shoot(n,lambda u,i:(c+V((.50-.05*u,-.66+.03*u,.60)),c+V((-.045,.02,.445)),49),fstop=5.)
def s11(n):
    woods(n,(-160,-134,30,54),[((-146,35),(-146,46),2.3)],nt=24,nfern=120,nshrub=80,tr=(14,19),lk=dict(elev=58));B_=V((-146.,42.,h(-146,42)))
    path=smooth([(.05,-2.2,.95),(.0,-.9,1.02),(-.05,.3,1.35),(.1,1.8,3.2),(.35,2.6,6.2),(.1,3.0,9.5),(-.5,3.3,13.),(-.9,3.4,17.)],12);path=[V(p)+B_ for p in path];cn=C.cane(path,.028,'pull');u=s=None;nt=B._M['c_pull'].node_tree;d=np.r_[0,np.cumsum([(a-b).length for a,b in zip(path,path[1:])])]
    def on(s):j=int(np.clip(np.searchsorted(d,s)-1,0,len(path)-2));k=(s-d[j])/(d[j+1]-d[j]);q=path[j].lerp(path[j+1],max(0,min(1,k)));return q,(path[j+1]-path[j]).normalized()
    fr=C.feather('ratl',[((0,0,0),(math.cos(a),math.sin(a),.7),1.25,.6,20,.26) for a in(.3,2.4,4.5)],C.leafm('cbfern',('#14532e','#3f8f3a','#a5cf58'),.5),.20,seed=3)
    for j in range(9):
        o=inst(fr,(0,0,0),j*70,.85)
        for i in range(1,n+1,2):q,t=on(4.2+j*1.9-i/24*2.6);key(o,i,loc=q,rot=(0,0,j*1.2))
        rg=B.mesh('kn',*B.ball(0,0,0,.027,.027,.05,10,6),PL('kn','#8a5a20',.7),True)
        for i in range(1,n+1,2):q,t=on(1.2+j*1.1-i/24*2.6+ (0));key(rg,i,loc=q)
    for kd,y,rz,xo in(('c3',-.35,14,-.27),('tado',-1.25,-12,.27),('w1',.55,-10,.27)):
        X,Y=B_.x+xo+.0,B_.y+y+.42;P=person(kd);z0=h(X,Y);P.root.location=(X,Y,z0);P.root.rotation_euler.z=math.radians(rz);bpy.context.view_layer.update();l=local(X,Y,z0,rz,P.h)
        def fn(p,i,m,t,l=l,y=y,P=P):
            w=.5-.5*math.cos(i/24*TAU*1.15+y);lean(p,-6-9*w,.05+.04*w,.05*w)
            for S_,dd in(('R',.02),('L',.36)):q,t_=on(2.1+y+.2+dd+.26*(1-w));fist(p,S_,l(q),.9,tuple((Matrix.Rotation(-math.radians(rz),3,'Z')@t_)*(1 if S_=='L' else 1)),(0,-.3,-1),((1 if S_=='L' else -1),.3,-.4))
            p.look(l(B_+V((0,3,9))),.35);p.face(0,0,8,4,6)
        act(P,1,n,fn,.1);expr(P,[(1,.5),(n,1.)])
    c=C.coil(.62,7,.019,'heap',4,.22);c.location=B_+V((.75,-1.35,h(-145.25,40.65)-B_.z));keyval(B._M['c_coil'],'show',[(1,2),(n,2)])
    shoot(n,lambda u,i:(B_+V((-.75,-3.9,1.0)),(B_+V((.05,0,1.12))).lerp(B_+V((-.1,1.2,6.2)),u),25))
# ================= one cane, two coaches =================
def s12(n):
    y0=16.;beach(n,(-70,-45,8,76),.22,clr=((-57,40,40),),bclear=((-56,20,14),(-56,44,18)),pb=1500,rnear=(-10,120));X=-55.4;V_=1.1
    for j,(kd,y) in enumerate((('tado',y0+1.2),('w1',y0+8.5),('c3',y0+17.),('boni',y0+27),('w3',y0+37),('c5',y0+44.5))):
        P=person(kd,lod=0 if j<3 else 1);a=(X-.17,y,h(X-.17,y));y1=y-V_*n/24
        def fn(p,i):fist(p,'L',chest(p,.215,-.13,.235),.75,(0,-1,.1),(-.5,0,-1),(1,-.1,-.5));p.face(0,0,0,2,3)
        walk(P,n,[a,(X-.17,y1,h(X-.17,y1))],fn)
        if j<3:expr(P,[(1,.5),(n,.8)])
    o=C.cane(smooth([(X,y0+46*k,h(X,y0+46*k)+1.40-.10*abs(math.sin(k*15))) for k in np.linspace(0,1,26)],4),.022,'lc')
    for i in(1,n+1):key(o,i,loc=(0,-V_*(i-1)/24,0))
    D.linear(o);g=C.coaches();g.location=(X-3.3,y0-.5-V_*.9,h(X-3.,y0+10)-.25);g.rotation_euler.z=math.radians(90);keyval(B._M['ghostco'],'show',[(1,-.02),(4,0.),(int(n*.55),1.02),(n+1,1.02)]);g.rotation_euler.y=math.radians(-.3)
    shoot(n,lambda u,i:(V((-53.3+.9*u,y0-3.0-2.6*u,2.55+1.2*u)),V((-57.1,y0+10-2*u,1.75)),27))
def arc(x0,x1,r,name,mat,dz=1.,k=80):return sweep(name,[(x,0,float(zf(x))+dz) for x in np.linspace(x0,x1,k)],r,mat,8)
def s13(n):
    gorge(n,trees=12000,rnear=None,ma=.5,wide=1.4,box=(-520,520,-420,1900),up=1.2,light=C.clear,lk=dict(az=222,elev=46));C.ends((-1,1),0,False);f=int(n*.24)
    a=arc(-L,-L+46,1.75,'one',C.canem('c_one'),1.,40);at_=a.data.attributes.new('rv','FLOAT','POINT');at_.data.foreach_set('value',np.repeat(np.linspace(0,1,40),8).astype(np.float32));keyval(B._M['c_one'],'show',[(1,.35),(f,1.1),(n+1,1.1)])
    m=C.ghostline('ghostmiss','#e8fbff',1.6,.95);J=26
    for j in range(J):
        x0=-L+46+(2*L-46)*(j+.18)/J;x1=-L+46+(2*L-46)*(j+.82)/J;q=sweep('ds',[(x,0,float(zf(x))+1) for x in np.linspace(x0,x1,5)],1.25,m,6);z=q.data.attributes.new('rv','FLOAT','POINT');z.data.foreach_set('value',np.full(30,(j+.5)/J,np.float32))
    keyval(m,'show',[(1,-.1),(f,-.01),(int(n*.80),1.05),(n+1,1.05)]);C.birds(n,(-20,-60,60),5,v=(5,1,.2),s=1.)
    shoot(n,lambda u,i:(V((-58+44*u,-236+22*u,104-12*u)),V((-2+2*u,0,26)),20.5))
# ================= the rope is made on the bank =================
def s14(n):
    beach(n,(-62,-50,18,30),.07,trees=2500,pb=900,bould=40);x,y=-55.8,24.6;z0=h(x,y);P=person('w1');P.root.location=(x,y,z0);P.root.rotation_euler.z=0;bpy.context.view_layer.update();l=local(x,y,z0,0,P.h);c=V((x-.01,y-.43,z0+.60));J=C.K()
    for s in(-1,1):
        q=[c+V((s*1.3,.20,-.55)),c+V((s*.62,.09,-.14)),c+V((s*.28,.008,-.006)),c+V((0,0,.012*s)),c+V((-s*.13,-.004,.014*s))]
        for j in range(3):a=j*TAU/3;off=V((0,math.cos(a),math.sin(a)))*.0092;sweep('sp',[p+off*(1 if i<4 else .6) for i,p in enumerate(smooth(q,8))],[.0088]*32+[.003] if 0 else .0085,C.canem('c_sp%d'%(s>0)),7)
    o=C.turns((0,0,0),.0275,13,.0165,.0074,name='jn');o.location=c;o.rotation_euler=(0,math.radians(90),0);keyval(B._M['c_jn'],'show',[(1,.06),(int(n*.84),1.05),(n+1,1.05)])
    e=lambda i:-.107+.214*min(1.,(.06+.99*(i-1)/(n*.84)))
    def grip_(i):a=i*.52;return c+V((e(i)+.040,-.040-.014*math.sin(a),.046+.012*math.cos(a)))          # the fist stays on the rope and goes round with the strand
    C.rod(lambda f:c+V((e(f)+.004,-.022,.020)),lambda f:grip_(f)+(grip_(f)-c-V((e(f),-.02,.02))).normalized()*.060,n,.0062,C.ropem())
    def fn(p,i,m,t):kneel(p,26,.29);g=grip_(i+1);fist(p,'R',l(g),.95,(.55,-.25,.75),(.45,-.45,-.75),(-1,.3,-.1));fist(p,'L',l(c+V((.175,.0,-.002))),.90,(-1,0,0),(-.1,-.5,-1),(1,.3,-.2));p.look(l(c),.7)
    act(P,1,n,fn,.15);shoot(n,lambda u,i:(orb(c+V((0,-.0,.02)),-30+58*u,36-8*u,.84-.12*u),c+V((.03,.01,-.030)),50),fstop=5.)
def s15(n):
    beach(n,(-70,-44,6,46),.14,trees=9000,pb=1500,bclear=((-56,26,10),),rnear=(-20,110),lk=dict(az=200,elev=52));c=V((-54.6,23.,0));Rr=3.7;AZ=lambda k:math.radians(-62+150*k)           # 0 = +y, + = to the right (+x)
    pt=lambda k,r=Rr:V((c.x+math.sin(AZ(k))*r*(1+.25*max(0,k-.6)),c.y+math.cos(AZ(k))*r*(1+.25*max(0,k-.6)),0))
    KK=[.05,.20,.34,.48,.62,.76];P_=[];zr=.98;gz=lambda q:max(h(q.x,q.y),.12)
    for k in np.linspace(-.12,1.10,90):q=pt(k,Rr-.31);P_.append(V((q.x,q.y,gz(q)+zr-.05*abs(math.sin(k*math.pi*7)))))
    o=sweep('ln',P_,.0165,C.canem('c_ln'),9);a=o.data.attributes.new('rv','FLOAT','POINT');a.data.foreach_set('value',np.repeat(np.linspace(-.12,1.10,90),9).astype(np.float32));FR=lambda i:.16+1.10*((i-1)/(n-1))**.9;keyval(B._M['c_ln'],'show',[(i,FR(i)) for i in range(1,n+2,3)])
    for j,(k,kd) in enumerate(zip(KK,('w2','c3','boni','w1','tado','c4'))):
        q=pt(k);z0=gz(q);rz=-math.degrees(AZ(k));P=person(kd);P.root.location=(q.x,q.y,z0);P.root.rotation_euler.z=math.radians(rz);bpy.context.view_layer.update();l=local(q.x,q.y,z0,rz,P.h);f0=next((i for i in range(1,n+1) if FR(i)>k-.03),n)
        def fn(p,i,m,t,l=l,f0=f0,k=k,j=j,P=P):
            e=S01((i-f0+5)/9);s=.03*math.sin(i*.22+j)
            for S_,x in H.SD:
                kk=k+x*.030;w=pt(kk,Rr-.31);w=V((w.x,w.y,gz(w)+zr-.05*abs(math.sin(kk*math.pi*7))+s*.3));g=l(w);rs=V((x*.22,-.18,.90)).lerp(V((g.x,g.y,g.z)),e);fist(p,S_,rs,.35+.5*e,(-x,0,.05),(0,-.5,-1),(x*.9,.3,-.5))
            p.look(V((-.9,-1.6,1.1)).lerp(V((1.3,-1.5,1.25)),S01((i-f0-3)/12)),.6);p.face(0,0,-4,0,4)
        act(P,1,n,fn,.3);expr(P,[(1,.4),(min(n,f0+8),1.),(n+1,1.)])
    shoot(n,lambda u,i:(V((c.x-.1+.3*u,c.y-.25,gz(c)+1.42)),V((c.x+math.sin(AZ(.12+.60*u))*4,c.y+math.cos(AZ(.12+.60*u))*4,gz(c)+1.10+.06*u)),32),e=lambda k:.3*k+.7*S01(k))
def s16(n):
    beach(n,(-64,-44,14,34),.12,trees=6000,pb=700,bclear=((-51,24,7),),rnear=(-10,70),lk=dict(az=150,elev=48),amp=.5);r=C.raft();rx,ry=-47.3,24.
    for i in range(1,n+1):C.bob(r,i,(rx,ry,.14),math.radians(4),.025)
    co=C.coil(.40,9,.022,'coil',1,.30);f1=int(n*.66);p0=V((-51.3,ry,h(-51.3,ry)+.80));p1=V((rx-.9,ry,.44));cc=lambda i:p0.lerp(p1+V((0,0,.42)),S01((i-1)/(f1*.80)))+V((0,0,-.42*S01((i-f1*.80)/(f1*.24))))
    for i in range(1,n+1):key(co,i,loc=cc(i))
    for kd,sy,rz in(('c3',-.66,160),('tado',.66,20)):
        P=person(kd);x0,x1=-51.35,rx-.95;y=ry+sy;zz=lambda x:max(h(x,y),-.18) if x<-49.2 else max(h(x,y),-.18)*(1-S01((x+49.2)/.9))+.22*S01((x+49.2)/.9);ps,ro,st=H._gait(P,1,n+1,[(x0,y,0),(x1,y,0)])
        poses=[];roots=[]
        for i in range(n+1):
            u=S01(min(1,i/(f1*.80)));j=min(n,int(u*n));p,kk=ps[j];x=x0+(x1-x0)*u;z=zz(x);face=math.radians(rz)
            roots.append((V((x,y,z)),face));poses.append((p,x,z))
        for i,(p,x,z) in enumerate(poses):
            p=H._idle(P,i,n,.3,False);d=S01((i-f1*.80)/(f1*.24));lean(p,16+30*d,.06+.16*d);step=math.sin(i*.55)*(1-S01((i-f1*.6)/(f1*.3)))
            for S_,sx in H.SD:a=p.J['foot'+S_];p.leg(S_,V((a.x+sx*.03,a.y-.10*step*sx,a.z+.05*max(0,step*sx))),Rz(8*sx),V((sx*.2,-1,0)))
            l=local(x,y,z,rz,P.h);c=cc(i+1)
            for S_,sx in H.SD:tw=V((.24*(-1 if (S_=='L')==(kd=='c3') else 1),.36*(1 if sy>0 else -1),.12));g=l(c+tw);fist(p,S_,g,.8,(sx*-1.,-.1,.1),(0,-.6,.8),(sx*.8,.4,-.4))
            p.look(l(c),.5);p.face(0,0,-6,2,4);poses[i]=p
        H._show(P,1,());H._apply(P,1,poses);H._roots(P,1,roots);expr(P,[(1,.5),(n,1.)])
    shoot(n,lambda u,i:(V((-45.2-.2*u,23.3+.2*u,.55+.10*u)),V((-49.9+2.0*u,ry+.05,1.42-.30*u)),29))
def s17(n):
    beach(n,(-62,-44,10,34),.2,trees=8000,rnear=(-50,110),pb=400,amp=.9,lk=dict(az=196,elev=46));A=V((-50.2,17.5,h(-50.2,17.5)+.35));RP=lambda i:V((-22.+15.*(i-1)/(n-1),19.5-7.5*(i-1)/(n-1),.12));r=C.raft()
    co=C.coil(.42,7,.022,'coil',1,.26);co.location=(A.x-.3,A.y,A.z-.34);RZ=math.radians(-24)
    for i in range(1,n+1):q=RP(i);C.bob(r,i,tuple(q),RZ,.05)
    st=lambda i:RP(i)+V((-2.55,1.0,.62))
    def line(i):
        b=st(i);k=16;o=[]
        for j in range(k*2):t=j/(k*2-1);o.append((A.x+(b.x-A.x)*t,A.y+(b.y-A.y)*t-5.8*math.sin(math.pi*t)*(.8+.2*t),(A.z)*(1-t)**6+b.z*t**9+.13+.10*math.sin(t*26+i*.35)*(1-t**8)*t))
        return o
    C.moverope('pay',line,n,.026,32)
    for kd,dx,dy,rz,md in(('boni',-1.75,.35,-96,'pay'),('tado',.1,-.62,40,'pole'),('c3',1.9,.62,140,'pole')):
        P=person(kd);off=Matrix.Rotation(RZ,3,'Z')@V((dx,dy*.75,0))
        for i in range(1,n+1,1):q=RP(i)+off;t=i/24;key(P.root,i,loc=(q.x,q.y,.12+.10+.05*math.sin(t*5)+.03*math.sin(t*8.3)),rot=(0,0,math.radians(rz)))
        if md=='pole':pole=B.mesh('pole',*B.tube((0,0,-2.0),(0,0,1.7),.022,.018,8),C.raftm());give(P,pole);pole.scale=(P.h,)*3
        def fn(p,i,m,t,P=P,md=md,rz=rz,off=off,pole=pole if md=='pole' else None):
            w=.5-.5*math.cos(i*.26+rz);lean(p,10+8*w,.08)
            for S_,x in H.SD:a=p.J['foot'+S_];p.leg(S_,V((a.x+x*.09,a.y-.05*x,a.z)),Rz(14*x),V((x*.3,-1,0)))
            if md=='pole':g=V((-.14,-.29-.08*w,1.20-.10*w));d=V((.30,.28+.25*w,1)).normalized();fist(p,'R',g,.9,tuple(d),(.5,-.8,-.2),(-1,.3,-.3));fist(p,'L',g-d*.27,.9,tuple(d),(-.5,-.8,-.2),(1,.3,-.3));put(P,pole,i,g,tq(d,(1,0,0)));p.look(V((-.4,-3,.9)),.7)
            else:
                q=RP(i+1)+off;l=local(q.x,q.y,.22,rz,P.h);b=l(st(i+1)+V((0,0,.38)))
                fist(p,'R',V((-.10,-.35,1.02+.08*w)),.8,(0,-.8,.3),(.3,-.5,-1),(-1,.3,-.4));fist(p,'L',V((.06,-.30,1.06-.08*w)),.8,(0,-.8,.3),(-.3,-.5,-1),(1,.3,-.4));p.look(V((.1,-4,.9)),.7);p.face(0,0,0,3,4)
        act(P,1,n,fn,.3);expr(P,[(1,.6),(n,1.)])
    def cam(u,i):
        q=RP(i);a=V((A.x-2.3,A.y-1.0,A.z+1.15));b=q+V((-5.0,-1.5,1.7));m=V((-39,6.2,1.5));p=a.lerp(m,u).lerp(m.lerp(b,u),u);t=V((A.x+2.2,A.y-.25,A.z-.35)).lerp(q+V((-.9,.15,1.15)),S01(u*1.25));return p,t,26+3*u
    shoot(n,cam,2.5,e=lambda k:.10*k+.90*S01(k))
# ================= the far bank =================
def top(n,near=(100,134,-18,18),fine=.14,trees=8000,rnear=(-40,90),gr=True,clr=(),anc=True,**k):
    gorge(n,near,fine,trees,rnear=rnear,**{**dict(bould=20,excl=(near[0]-1,near[1]+1,near[2]-1,near[3]+1)),**k})
    sg=1 if near[0]>0 else -1
    if anc:
        for j,(x,y,kd) in enumerate(C.ANC):
            if kd=='t':C.anchortree(sg*x,y,h(sg*x,y),j+1,20,.50)
            else:o=inst(B.stones(6,31+j,C.bouldm(),1.)[j],(sg*x,y,h(sg*x,y)+.35),j*50,1.25);
    if gr:C.green(near,8,46,90,5,2,4,clear=(*((sg*x,y,2.2) for x,y,_ in C.ANC),*clr),line=[((sg*100,0),(sg*116,0),4.2)],seed=9,tr=(8,12))
def s18(n):
    top(n,clr=((116,-9,5),(112,-8,5),(122.5,-9,3.5)),lk=dict(az=212,elev=46));tx,ty=119.,-5.2;tz=h(tx,ty);c=V((tx,ty,tz+1.25));r=.60
    # the rope lies ON the bark: its distance from the axis is measured on the real trunk. It comes in behind the tree, runs round four times and leaves to the right.
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();sc=bpy.context.scene;TT=4*TAU+math.radians(63);m=220;tt=np.linspace(0,1,m);an=math.pi/2-tt*TT;zs=(tt-.5)*.075*4.25
    def bark(a,z):
        d=V((math.cos(a),math.sin(a),0));p=c+V((0,0,z))+d*1.5
        for _ in range(12):
            hit,q,_n,_i,_o,_m=sc.ray_cast(dg,p,-d)
            if not hit:break
            k=math.hypot(q.x-c.x,q.y-c.y)
            if k<.40:break
            if k<.98 and _o.name.startswith('anc'):return k
            p=q-d*.004
        return r
    R0=np.array([max(bark(a,z+dz) for dz in(-.03,0,.03)) for a,z in zip(an,zs)]);R1=np.array([R0[max(0,i-3):i+4].max() for i in range(m)]);R1=np.convolve(np.pad(R1,4,'edge'),np.ones(9)/9,'valid')+.020;print('BARK',R0.min().round(3),R0.max().round(3),(R0==r).mean().round(2))
    WP=[V((c.x+math.cos(q)*k,c.y+math.sin(q)*k,c.z+z)) for q,k,z in zip(an,R1,zs)];o=sweep('wrap',WP,.022,C.canem('c_wrap'),9);at=o.data.attributes.new('rv','FLOAT','POINT');at.data.foreach_set('value',np.repeat(tt,9).astype(np.float32));keyval(B._M['c_wrap'],'show',[(1,.10),(int(n*.80),1.02),(n+1,1.02)])
    sweep('ld',smooth([WP[2],WP[0],WP[0]+V((-.55,.02,-.03)),(112,-4.2,40.1),(108,-3.6,38.9),(100,-3.2,35.6),(80,-2.5,28)],6),.022,C.canem('c_ld'),8)
    for j,(kd,az,rr,rz) in enumerate((('c4',-70,1.55,0),('boni',-22,1.60,0),('w3',150,1.9,0))):
        pass
    ae=lambda i:TAU*4.25*(.10+.92*min(1,(i-1)/(n*.80)))
    # two men pull the free end, backs against the pull
    E=V((tx+2.0,ty-2.55,tz+1.0));A0=WP[-1]
    for j,(kd,t_) in enumerate((('boni',.40),('c4',.86))):
        a=A0.copy();d=(E-a).normalized();q=a+d*(1.05+1.05*j);side=V((-d.y,d.x,0))*(-.20 if j else .20);X,Y=q.x+d.x*.24+side.x*.7,q.y+d.y*.24+side.y*.7;rz=math.degrees(math.atan2(-d.x,d.y));P=person(kd);z0=h(X,Y);P.root.location=(X,Y,z0);P.root.rotation_euler.z=math.radians(rz);bpy.context.view_layer.update();l=local(X,Y,z0,rz,P.h)
        def fn(p,i,m,t,l=l,a=a,d=d,j=j,P=P):
            w=.5-.5*math.cos(i*.33);lean(p,-9-8*w,.10+.05*w,.10*w)
            for S_,x in H.SD:b=p.J['foot'+S_];p.leg(S_,V((b.x+x*.07,b.y-.24-.10*x,b.z)),Rz(10*x),V((x*.2,-1,0)))
            for S_,dd in(('R',.0),('L',-.20)):g=l(a+d*(1.05+1.05*j+dd+.10*w));R_=Matrix.Rotation(-math.radians(rz_(l)),3,'Z') if 0 else None;fist(p,S_,g,.92,(0,-1,.05),((-.4 if S_=='L' else .4),0,-1),((1 if S_=='L' else -1),.3,-.4))
            p.look(V((0,-2.,1.3)),.6);p.face(0,0,0,5,-3)
        act(P,1,n,fn,.1);expr(P,[(1,.7),(n,1.1)])
    a=A0.copy();sweep('fe',[WP[-3],a,a.lerp(E,.5)+V((0,0,-.02)),E,E+V((.5,-.6,-.9))],.022,C.canem('c_ld'),8)
    shoot(n,lambda u,i:(orb(c+V((.35,-.5,.05)),2-102*u,8+4*u,4.5-.2*u),c+V((.42-.1*u,-.50,.05)),29),near=.05)
def s19(n):
    gorge(n,(90,128,-14,14),.4,9000,rnear=(-46,50),amp=1.1,lk=dict(az=196,elev=44),mists=C.MISTS[:2],ma=.3);C.ends((1,),0,True,fat=1.3);xs=np.linspace(-30,L,56)
    zl=lambda x,k:(float(zf(x))+.2)*k+(1-k)*(.03+39.6*max(0,(x-52)/(L-52))**1.5)
    K_=lambda i:.02+.98*S01((i-4)/(n*.90));C.moverope('lift',lambda i:[(x,.10*math.sin(i*.9+x*.5)*(1-K_(i)),zl(x,K_(i))+.10*math.sin(i*.8)*K_(i)*math.sin((x+30)*.05)) for x in xs],n,.085,56)
    dm=PL('dropm','#e6fbf6',.05,emit=.40);rg=random.Random(4);dr=B._hide(B.mesh('dr',*B.ball(0,0,0,.011,.011,.046,7,5),dm,True));zr=lambda f:zl(-4,K_(f))
    for j in range(520):                                       # water runs along the rope and falls in strings
        x=-5.2+24*rg.random()**2.0;f0=rg.randint(3,n-2);z0=zl(x,K_(f0))-.08
        if z0<.25:continue
        o=inst(dr,(x,0,z0),0,rg.uniform(.45,1.25));T_=min(n+2-f0,math.sqrt(2*z0/9.8)*24);vx=rg.uniform(-.1,.1)
        for q in range(0,int(T_)+2,2):t=q/24;key(o,f0+q,loc=(x+vx*t,rg.uniform(-.03,.03),max(-.2,z0-1.2*t-4.9*t*t)))
        key(o,f0-1,hide=True);key(o,f0,hide=False);key(o,f0+int(T_)+2,hide=True)
    for j in range(90):                                        # beads that cling below the rope
        x=-6+18*rg.random()**1.5;o=inst(dr,(x,0,0),0,rg.uniform(.5,.9))
        for f in range(1,n+2,2):key(o,f,loc=(x-.25*((f*.05+j*.37)%1),0,zl(x,K_(f))-.095))
    D.splashes([(x+rg.uniform(-.4,.4),rg.uniform(-.3,.3),.25) for x in np.linspace(-2,30,90)],n,size=.14)
    def cam(u,i):k=K_(i);z=zl(-6.5,k);return V((-7.5+.6*u,-.98,max(1.0,z-.42+.35*(1-k)))),V((6,.25,zl(6,k)*.86+.35*(1-k)+.9*k)),25
    shoot(n,cam,2.,e=lambda k:k)
def workers(pts,n,anim='stand',seed=3,kinds=('tado','boni','w1','c3','c5','w2')):H.crowd(len(pts),kinds,pts,anim,seed,1,n,variants=5)
def s20(n):
    beach(n,(-66,-44,-14,40),.24,trees=11000,rnear=(-60,110),pb=300,amp=.9,lk=dict(az=206,elev=46));b=Bridge(hoops=False,strips=False,hand=False,foot=False,struts=False,fat=13.,big=1.9,keys=('loose','wind'),name='na');C.ends(fat=5.)
    for q in range(10):b.sk('l%d'%q,[(1,1.)])
    b.wind(n,.6);f2,f3=int(n*.20),int(n*.44);b.k('show',[(1,1/30+.0015),(f2,1/30+.0015),(f2+1,2/30+.0015),(f3,2/30+.0015),(f3+1,3/30+.0015),(int(n*.60),3/30+.002),(int(n*.96),1.05),(n+1,1.05)],('rope',))
    for j,(x0,y0,x1,y1,ph) in enumerate(((-40,6,34,-22,0),(-54.,30,14,8,1.))):
        r=C.raft();PP=lambda i,x0=x0,y0=y0,x1=x1,y1=y1:(x0+(x1-x0)*((i-1)/(n-1))**(1. if j==0 else 1.3),y0+(y1-y0)*((i-1)/(n-1)),.12)
        for i in range(1,n+1):C.bob(r,i,PP(i),math.radians(-20),.05,ph)
        for kd,dx,dy,rz in((('tado',-1.6,.2,-60),('c3',1.5,-.3,60)),(('c4',-1.6,.2,-60),('c5',1.5,-.3,60)))[j]:
            P=person(kd,lod=0 if j==0 else 1);o=Matrix.Rotation(math.radians(-20),3,'Z')@V((dx,dy,0));pole=B.mesh('pole',*B.tube((0,0,-2.0),(0,0,1.7),.024,.018,8),C.raftm());give(P,pole);pole.scale=(P.h,)*3
            for i in range(1,n+1):q=PP(i);key(P.root,i,loc=(q[0]+o.x,q[1]+o.y,.22+.05*math.sin(i/24*5+ph)),rot=(0,0,math.radians(rz)))
            def fn(p,i,m,t,P=P,pole=pole,rz=rz):w=.5-.5*math.cos(i*.26+rz);lean(p,10+8*w,.08);g=V((-.14,-.29-.08*w,1.20-.10*w));d=V((.30,.28+.25*w,1)).normalized();fist(p,'R',g,.9,tuple(d),(.5,-.8,-.2),(-1,.3,-.3));fist(p,'L',g-d*.27,.9,tuple(d),(-.5,-.8,-.2),(1,.3,-.3));put(P,pole,i,g,tq(d,(1,0,0)));p.look(V((-.3,-3,1.)),.6)
            act(P,1,n,fn,.3)
        st=lambda i,PP=PP:V(PP(i))+V((-2.6,.8,.55));A=V((-50.5,y0-3,.6))
        C.moverope('pay%d'%j,lambda i,A=A,st=st:[(A.x+(st(i).x-A.x)*t,A.y+(st(i).y-A.y)*t-7*math.sin(math.pi*t),.16+.10*math.sin(t*26+i*.35)+st(i).z*t**9) for t in np.linspace(0,1,26)],n,.085,26,step=2)
    workers([(x,y,h(x,y),a) for x,y,a in((-55,2,1.5),(-56.5,4.5,1.2),(-54.5,9,1.6),(-58,12,1.4),(-55.5,26,1.4),(-110,-3.6,1.5),(-111.5,3.4,1.5),(-113,-4.8,1.3),(110,-3.6,-1.5),(111,3.8,-1.5),(112.5,-4.6,-1.4),(55,-16,-1.5),(57,-10,-1.6),(56,-24,-1.5))],n)
    def cam(u,i):return V((-46+22*u,-7.5-128*u**1.55,3.0+50*u**1.15)),V((-37,8,1.1)).lerp(V((0,6,15)),S01(u*1.35)),24-3.4*u
    shoot(n,cam,3.)
def s21(n):
    top(n,(-130,-100,-16,16),.12,trees=8000,clr=((-106,-7,7),(-112,-8,5)),lk=dict(az=196,elev=40));b=Bridge(win=(-L,-88),hoops=False,strips=False,hand=False,foot=False,struts=False,fat=1.6,keys=('loose','wind'),name='na');C.ends((-1,1),30,fat=1.)
    for q in range(10):b.sk('l%d'%q,[(1,1. if q else .8)])
    b.wind(n,1.1,2.9);x0=-107.55;P=person('tado');z0=h(x0,0);z0=max(z0,39.12);P.root.location=(x0,0,z0);P.root.rotation_euler.z=math.radians(90);a,c,d=int(n*.20),int(n*.48),int(n*.66)
    PLk=B.mesh('sill',*B.box(-107.75,0,38.95,1.0,1.3,.15),C.logm())
    def fn(p,i,m,t):
        k=S01((i-a)/(c-a-6))*(1-S01((i-d)/10));b_=k*(.5+.5*math.sin((i-c)*.5))*.02;p.loc.y-=.12*k;p.loc.z-=.035*k;f=p.J['footL'];p.leg('L',V((f.x-.02,f.y-.46*k,f.z+.10*math.sin(math.pi*min(1,k))-.06*k-b_)),Rx(8*k),V((.1,-1,0)));f=p.J['footR'];p.leg('R',V((f.x,f.y,f.z)),Rz(-8))
        p.add('spine',Rx(5*k));p.look(V((.0,-1.4,.15)).lerp(V((.0,-6,1.35)),S01((i-d-6)/12)),.8);r=S01((i-c)/8)*(1-S01((i-d)/12))
        for S_,x in H.SD:g=V((x*(.30+.16*k),-.10-.05*k,.84+.20*k+.02*math.sin(i*.3)*x));palm(p,S_,g,(x*.6,-.8,-.1),False,.25)
        p.face(0,0,-10*(1-S01((i-d-6)/12)),0,2+5*r)
    act(P,1,n,fn,.4);expr(P,[(1,.3),(c,.9),(n,.7)],'worry')
    shoot(n,lambda u,i:(V((-106.2+.4*u,-3.95+.5*u,z0+1.35-.05*u)),V((-106.75+.15*u,0,z0+.86)),29))
# ================= hoops: the ropes become a tube =================
def s22(n):
    gorge(n,trees=7000,rnear=(-30,60),bould=20,ma=.35);x0=C.dehoop(-22.);b=Bridge(win=(x0-7,x0+7),hand=True,foot=True,strips=True,struts=False,grow='x',keys=('loose',),skip=(x0,),name='na');fr=(x0-.4+L)/(2*L);b.k('show',[(1,fr)],('hoop','strip'));b.k('show',[(1,-1)],('hand',))
    for q in range(10):x=-L+2*L*(q+.5)/10;b.sk('l%d'%q,[(1,0. if x<x0+12 else .75)])
    z0=float(zf(x0))+.035;AM=-1.88;X,Y=x0,-.44;z0+=.05;P=person('tado');P.root.location=(X,Y,z0);bpy.context.view_layer.update();l=local(X,Y,z0,0,P.h);hp=b.hoop(x0,AM,name='hp');f1=int(n*.60);A=lambda i:.915+.10*S01((i-1)/f1);keyval(B._M['c_hp'],'show',[(i,A(i)) for i in range(1,n+2,2)])
    cc=cross(x0,AM);t2=C.turns((0,0,0),.062,5,.021,.009,name='kn2');t2.location=cc+V((0,-.035,0));t2.rotation_euler=(.1,0,0);keyval(B._M['c_kn2'],'show',[(1,-.1),(f1,-.05),(n-3,1.05),(n+1,1.05)])
    def fn(p,i,m,t):
        d=max(.05,1-A(i+1))*math.pi+.05;w=S01((i-f1)/5);pl=.02*math.sin((i-f1)*.9)*w;p.add('spine',Rx(11))
        for S_,s in(('L',1),('R',-1)):
            y,zz=C.sec(np.array(AM-s*(d+.02*w)),.055);g=V((x0-float(zz)*math.sin(math.atan(float(C.dzf(x0))))+s*(.01+.045*w),float(y)-.01-abs(pl),float(zf(x0))+float(zz)+s*pl));fist(p,S_,l(g),.92,(0,0,1),(0,-.5,0) if 0 else (-s*.8,-.5,0),(s*1.,.2,-.3))
        p.look(l(cc+V((0,-.1,.05))),.6);p.face(0,0,-6,3,3)
    act(P,1,n,fn,.2);expr(P,[(1,.5),(f1,.7),(n,1.2)])
    shoot(n,lambda u,i:(V((x0+1.35-.35*u,-2.55+.15*u,z0+2.0-.25*u)),V((x0-.02,-.45,z0+1.27+.03*u)),40))
def s23(n):
    gorge(n,trees=8000,rnear=(-60,60),bould=20,ma=.35);X0=[q for q in C.HX if q>1.][0]-1.2;b=Bridge(win=(X0-6,X0+26),grow='x',keys=('loose',),struts=False,name='na',hand=True);xc=lambda i:X0+21.*((i-1)/(n-1));lead=.6
    b.k('show',[(i,(xc(i)-lead+1.6*0+L)/(2*L)+.0) for i in range(1,n+2,2)],('hoop','strip','foot'));b.k('show',[(1,-1)],('hand',))
    for q in range(10):x=-L+2*L*(q+.5)/10;f=(x-8-X0)/21*(n-1)+1;b.sk('l%d'%q,[(1,1. if f>1 else 0.)]+([(max(1,min(n,f-4)),1.),(max(5,min(n+20,f+16)),0.)] if -6<f<n+20 else []))
    P=person('c3');X=X0-4;P.root.location=deck(X);P.root.rotation_euler.z=math.radians(90);bpy.context.view_layer.update()
    stroll(P,n,X0-3.6,X0-3.6+2.6*n/24,lambda p,i:(hands_on(p,i),p.face(0,0,0,2,4)));expr(P,[(1,.6),(n,1.)])
    shoot(n,lambda u,i:(V((xc(i),.0+.05*math.sin(i*.05),float(zf(xc(i)))+1.28)),V((xc(i)-8,0,float(zf(xc(i)-8))+1.0)),19),2.,e=lambda k:k)
# ================= the path and the hand ropes =================
def s24(n):
    gorge(n,trees=5000,rnear=(-20,50),bould=10,ma=.3);Bridge(win=(-5,6),struts=False,name='na');P=person('w2',lod=0);stroll(P,n,-1.75,-1.75+.95*n/24,lambda p,i:hands_on(p,i));pass
    def cam(u,i):x=-1.75+.95*i/24;k=S01(u*1.75);return V((x+1.72+.35*k,-.13+.05*k,float(zf(0))+.26+.95*k)),V((x+.05,0,float(zf(0))+.16+.86*k)),46-20*k
    shoot(n,cam,2.,fstop=8.,e=lambda k:k)
def s25(n):
    gorge(n,trees=9000,rnear=(-60,70),bould=20,ma=.4);Bridge(win=(-34,10),name='na',hy=.31);P=person('tado');nohead(P);v=1.15;x0=-26.;C.ends((1,),fat=1.5);Q=person('boni');stroll(Q,n,-14,-14+.9*n/24,lambda p,i:hands_on(p,i))
    X=lambda i:x0+v*i/24
    for i in range(1,n+1):key(P.root,i,loc=(X(i),0,float(zf(X(i)))+.03+.012*math.sin(i*.52)),rot=(0,0,math.radians(90)))
    def fn(p,i,m,t):
        for S_,x in H.SD:
            c=((i/24*1.05+(.0 if x>0 else .5))%1.);hold=c<.62;s=(.53-.25*(c/.62)) if hold else (.28+.25*S01((c-.62)/.38));up=0 if hold else .07*math.sin(math.pi*(c-.62)/.38);g=V((x*.305,-s*1.0,1.415+up+.02));fist(p,S_,g/P.h,.86 if hold else .5,(0,-1,.02),(x*.30,0,-1),(x*.8,.2,-.8))
        k=p.g('head');p.set('neck',Rx(-14));p.set('head',Rx(-18))
    act(P,1,n,fn,.3)
    shoot(n,lambda u,i:(V((X(i)-.10,.02*math.sin(i*.26),float(zf(X(i)))+1.68+.016*math.sin(i*.52))),V((X(i)+6,.15*math.sin(i*.05),float(zf(X(i)+6))+.50+.35*u)),15.5),1.5,near=.06,e=lambda k:k)
# ================= how long, how many =================
def s26(n):
    gorge(n,trees=13000,rnear=(-80,80),box=(-330,330,-260,260),up=1.,mists=None,wide=1.,lk=dict(az=215,elev=58),sz=(7,14));Bridge(fat=6.5,big=1.7,name='na');C.ends(fat=3.);zp=92.;G=[C.pitch(0,105,z=0,name='pitch%d'%i,r=.34) for i in range(2)];H_=lambda u:262-34*u;ez=glide
    for i in range(1,n+1):
        u=ez((i-1)/(n-1));zc=H_(u);s=(zc-zp)/(zc-27.5)
        for j,g in enumerate(G):
            e=S01((i-(5 if j==0 else n*.34))/(n*.26));sg=(-1,1)[j];xo=(-105.,0.)[j]+sg*70*(1-e);key(g,i,loc=(xo*s,0,zp),sc=(s,s,s))
    for j in(0,1):f0=5 if j==0 else int(n*.34);keyval(B._M['pitch%d'%j],'show',[(1,-.1),(f0,-.05),(f0+int(n*.24),1.05),(int(n*1.0),1.05),(n+1,1.05)])
    c=B.cam(29);c.data.clip_end=20000
    for i in range(1,n+1):
        u=ez((i-1)/(n-1));c.location=(0,0,H_(u));c.rotation_mode='XYZ';c.rotation_euler=(0,0,math.radians(90-5+10*u));c.keyframe_insert('location',frame=i);c.keyframe_insert('rotation_euler',frame=i)
def s27(n):
    gorge(n,trees=9000,rnear=(-60,60),bould=20,ma=.35,lk=dict(az=205,elev=48));Bridge(win=(-9,9),fat=1.5,name='na');C.ends();r=random.Random(5);v=1.25
    for sg in(-1,1):
        for j in range(9):
            kd=(('tado','w2','c5','boni','w1','c3','w3','c4','c6') if sg<0 else ('w1','c4','c3','w3','c6','boni','w2','tado','c5'))[j];x1=sg*(.55+1.35*j+r.uniform(0,.3));x0=x1+sg*v*n/24*(1 if j else 1);P=person(kd,lod=0 if j<3 else 1)
            def fn(p,i,j=j,sg=sg):
                hands_on(p,i,j)
                if j==0:k=S01((i-n*.58)/12);p.arm('R',V((-.02,-.50,1.25)).lerp(V((-.02,-.46,1.30)),k),None) if 0 else None;p.look(V((0,-3,1.55)),.5);p.face(0,0,0,4*k,6)
            stroll(P,n,x0,x1,fn)
            if j<3:expr(P,[(1,.6),(n,1.3)])
    shoot(n,lambda u,i:(V((-10.5+8.0*u,-15.5+10.9*u,30.5-12.6*u)),V((0,0,float(zf(0))+1.1-.1*u)),25+2*u))
def s28(n):
    top(n,(-130,-100,-16,16),.12,trees=6000,clr=((-112,-3,5),(-110,-6,4)),lk=dict(az=170,elev=46));Bridge(win=(-L,-96),fat=1.2,name='na');C.ends((-1,),30);X,Y=-110.7,-3.3;z0=h(X,Y);P=person('elder');P.root.location=(X,Y,z0);P.root.rotation_euler.z=math.radians(-12);bpy.context.view_layer.update();f=at('s28',66.95)
    def fn(p,i,m,t):
        k=S01((i-f)/10);g=V((-.20,-.28,.98)).lerp(V((-.215,-.335,1.375)),k)+V((.0,0,.012*math.sin(i*.35)*k));Q=p.handq('R',V((.75,-.25,.1)),V((-.06,-.10,1)));p.arm('R',p.gripwr('R',g,Q),Q,V((-.6,.3,-.9)));p.curl('R',.04,thumb=.95,spread=3);nn=p.ax('R');a=nn[0].cross(nn[2])
        for b,m_ in enumerate((74,92,58)):p.q['pin%dR'%b]=Quaternion(a,math.radians(m_*1.0))
        p.hang('L');p.look(V((.35,-2.,1.55)),.55);p.face(0,3,0,1+4*abs(math.sin(i*.42))*(i>f)*(i<n*.9),6+4*k);p.add('head',Rx(3*math.sin(i*.16)))
    act(P,1,n,fn,.5);expr(P,[(1,.6),(f+6,1.15),(n,1.5)])
    for kd,x,y,rz in(('w1',-109.35,-1.75,-16),):q=man(kd,x,y,h(x,y),rz,n,lambda p,i,l:(p.look(l(V((-110.7,-3.3,40.7))),.6),p.face(0,0,0,0,4)));expr(q,[(1,.8),(n,1.2)])
    shoot(n,lambda u,i:(V((-110.22-.13*u,-5.05+.45*u,z0+1.40)),V((-110.82,-3.38,z0+1.44+.03*u)),43),fstop=3.5)
def s29(n):
    top(n,(-130,-100,-16,16),.12,trees=8000,clr=((-108,0,6),(-112,0,5)),lk=dict(az=232,elev=58),rnear=(-50,60));Bridge(win=(-L,-90),fat=1.5,name='na');C.ends((-1,1),30);X=-105.6;z0=float(zf(X))+.04;P=person('off');P.root.location=(X,0.,z0);P.root.rotation_euler.z=math.radians(-90);bpy.context.view_layer.update();bk,pc=C.notebook(P);C.M.area((X-1.7,-.8,z0+1.75),(X,0,z0+1.5),(1.1,1.1),30)          # soft light under the brim
    def fn(p,i,m,t):
        g=V((.10,-.33,1.10));Q=palm(p,'L',g+V((.012,.015,-.062)),(-.55,-.9,-.30),True,.02);put(P,bk,i,g,(.45,0,.25));k=1-S01((i-4)/10);a=V((.03,-.365,1.165+.02*(1-k)))+V((.004*math.sin(i*1.4),0,0))*k;d=V((-.35,.35,.9)).normalized();put(P,pc,i,a,tq(d,(1,0,0)));fist(p,'R',a+d*.05,.62,tuple(d),(.6,-.7,-.5),(-1,.3,-.4))
        e=S01((i-n*.14)/9);p.set('chest',Rx(-2*e));p.look(V((.02,-1.,.85)).lerp(V((.05,-2.5,1.72)),e),.8);p.face(0,4*math.sin(i*.17)*e,-16*(1-e),0+4.5*S01((i-n*.45)/9),-2+15*S01((i-n*.2)/9))
    act(P,1,n,fn,.3);expr(P,[(1,0),(int(n*.3),.5),(n,.95)],'worry');1
    def cam(u,i):d=2.45-1.50*u;return V((X-d,.08-.05*u,z0+1.58)),V((X,.0,z0+1.49-.03*u)),31.*d+1.
    shoot(n,cam)
# ================= cane grows old =================
def s30(n):
    """gold turns grey; the tie of one hoop gives way, the hoop springs open and the side of the tube sags"""
    gorge(n,trees=5000,rnear=(-30,50),bould=10,ma=.3);x0=C.dehoop(6.);AM=-1.80;b=Bridge(win=(x0-4.5,x0+4.5),struts=False,skip=(x0,),keys=('sag',),sqx=x0,sqw=1.7,name='na');hp=b.hoop(x0,AM,name='hp');f=int(n*.50);B._M['c_hp'].node_tree.nodes['show'].outputs[0].default_value=1.05
    for m in('rope','strip','foot','hand','hoop','hp'):keyval(B._M['c_'+m],'age',[(1,0),(3,.0),(int(n*.46),1.),(n+1,1.)])
    me=hp.data;v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);a=np.arctan2(v[:,1]/(C.AW+.05),(C.BH-v[:,2])/(C.BH+.05));d=(a-AM+math.pi)%TAU-math.pi;w=np.clip(1-np.abs(d)/1.9,0,1)**1.3;hp.shape_key_add(name='Basis');k_=hp.shape_key_add(name='open');q=v.copy();q[:,0]+=np.sign(d)*.10*w;q[:,1]-=.50*w;q[:,2]+=np.where(d<0,-.02,-.28)*w;k_.data.foreach_set('co',q.ravel())
    op=lambda i:0. if i<f else 1-math.exp(-(i-f)/3.2)*math.cos((i-f)*.75)
    for i in range(1,n+2):k_.value=op(i)+.03*math.sin(i*2.1)*S01((i-f+9)/8)*(i<f);k_.keyframe_insert('value',frame=i)
    keyval(B._M['c_hp'],'show',[(1,1.05),(f,1.05),(f+2,.955),(n+1,.955)]);b.sk('sag',[(1,0),(f,0)]+[(i,1.05*(1-math.exp(-(i-f)/5.5)*math.cos((i-f)*.42))) for i in range(f+1,n+2)])
    t=C.turns((0,0,0),.064,5,.023,.011,name='kb');c=cross(x0,AM);t.location=c+V((0,-.045,0));keyval(B._M['c_kb'],'age',[(1,0),(3,0),(int(n*.46),1.),(n+1,1.)]);keyval(B._M['c_kb'],'show',[(1,2),(f-3,2),(f+1,-.1),(n+1,-.1)])
    for j in range(9):
        o=B.mesh('sn',*B.tube((0,0,-.05),(.012,0,.05),.011,.008,6),PL('oldc','#8a8472',.8));dr=V(((j-4)*.16,-.7-.1*(j%3),.9-.12*j))
        for i in range(1,n+1):tt=max(0,(i-f-1)/24);key(o,i,loc=c+V(((j%3-1)*.05,-.07,.04*(j%4-1)))+dr*tt+V((0,0,-4.9*tt*tt)),rot=(tt*9,j+tt*6,j))
        key(o,1,hide=True);key(o,f,hide=False)
    z=float(zf(x0));shoot(n,lambda u,i:(V((x0-1.35+1.0*u,-2.75+.1*u,z+1.62-.10*u)),V((x0-.22+.22*u,-.45,z+.98)),31))
def s31(n):
    gorge(n,speed=4.,calm=1.,trees=7000,rnear=(-50,50),bould=10,ma=.5,lk=dict(az=230,elev=34,strength=3.6),mists=[(20,40,24,200,50),*C.MISTS]);xw=-1.2;b=Bridge(win=(-9,12),keys=('squeeze','swing'),struts=False,name='na',sqx=xw+.5,sqw=5.);b.k('age',[(1,1.)]);b.sk('squeeze',[(1,.12),(int(n*.30),.35),(int(n*.62),1.0),(n,1.05)])
    P=person('w1');f=int(n*.30);ps,ro,st=H._gait(P,1,f+1,[deck(-2.2),deck(-2.2+1.0)]);m=len(ps);poses=[];rt=[]
    for i in range(n+1):
        if i<m:p,_=ps[i];r_=ro[i]
        else:p=H._idle(P,i,n,.3,False);r_=(V(deck(-1.2)),ro[-1][1])
        k=S01((i-f)/(n*.28));br=math.sin(i*.20)
        for S_,x in H.SD:g=V((x*(.53-.33*k),-.22-.06*k,1.36+.01*br));fist(p,S_,g,.72,(0,-1,.1),(x*.25,0,-1),(x*.7,.4,-.9))
        p.set('chest',Rx(-2-1.6*br*k));p.set('neck',Rz(14*math.sin((i-f)*.075)*k),Rx(-2));p.set('head',Rz(18*math.sin((i-f)*.075)*k));p.face(1. if n*.72<i<n*.78 else 0,10*math.sin((i-f)*.075)*k,0,2*k,6*k);poses.append(p);rt.append(r_)
    H._show(P,1,());H._apply(P,1,poses);H._roots(P,1,rt);expr(P,[(1,.1),(int(n*.55),.9),(int(n*.82),.8),(n,.35)],'worry')
    shoot(n,lambda u,i:(V((1.60-.45*u,-.05+.08*u,float(zf(0))+1.38)),V((-1.2,0,float(zf(0))+1.20)),25,-3-13*u),near=.05)
# ================= every year a little =================
def swapper(P,x,n,f,sgn=1):
    """stands in the tube, draws one grey cane out through the side and puts a bright one in"""
    return
def s32(n):
    gorge(n,trees=9000,rnear=(-50,50),bould=10,ma=.4,lk=dict(az=196,elev=46));b=Bridge(win=(-7,7),struts=False,name='na');b.k('age',[(1,1.)]);b.k('new',[(1,.06),(int(n*.15),.08),(int(n*.90),.42),(n+1,.44)])
    for j,(kd,x,f0) in enumerate((('boni',2.05,int(n*.02)),('w3',-1.75,int(n*.42)))):
        zz=float(zf(x));P=person(kd);P.root.location=(x,-.40,zz+.17);bpy.context.view_layer.update();l=local(x,-.40,zz+.17,0,P.h);a=C.RA[6];c=cross(x,a)+V((0,-.045,0));og=C.cane([(-.62,0,0),(-.2,0,.01),(.2,0,-.005),(.62,0,0)],.019,'og%d'%j);B._M['c_og%d'%j].node_tree.nodes['age'].outputs[0].default_value=1.;nw=C.cane([(-.62,0,0),(-.2,0,.008),(.2,0,.0),(.62,0,0)],.021,'nw%d'%j);q=int(n*.20)
        off=lambda i,f0=f0:S01((i-f0-3)/(q*.8));on=lambda i,f0=f0:S01((i-f0-q-2)/(q*.7))
        for i in range(1,n+1):u=off(i);v=on(i);key(og,i,loc=c+V((0,-.26*u,.10*u))+V((0,-.5,-3.2))*S01((i-f0-q)/9)**2,rot=(0,.25*u+1.2*S01((i-f0-q)/9),.1*u));key(nw,i,loc=c+V((0,-.30*(1-v),.20*(1-v)-.0)),rot=(0,-.22*(1-v),0));
        key(nw,1,hide=True);key(nw,f0+q,hide=False);key(og,1,hide=False);key(og,f0+q+12,hide=True)
        for s in(-1,1):t=C.turns((0,0,0),.036,5,.018,.007,name='tb%d%d'%(j,s>0));t.location=c+V((s*.30,0,0));t.rotation_euler=(0,math.radians(90),0);keyval(B._M['c_tb%d%d'%(j,s>0)],'show',[(1,-.1),(f0+int(q*1.9),-.05),(f0+int(q*2.6),1.05),(n+60,1.05)])
        def fn(p,i,m,t,l=l,c=c,off=off,on=on,f0=f0,P=P):
            u,v=off(i+1),on(i+1);old=i+1<f0+q
            for S_,x_ in H.SD:
                b0=c+V((x_*.19,-.26*u,.10*u-.045*u*x_)) if old else c+V((x_*.19,-.30*(1-v),.20*(1-v)+.04*(1-v)*x_));fist(p,S_,l(b0),.88,(-x_,0,0),(0,-.5,-1),(x_*.9,.2,-.4))
            p.look(l(c+V((0,-.2,.1))),.55);p.face(0,0,-10,0,3)
        act(P,1,n,fn,.3);expr(P,[(1,.4),(n,.9)])
    shoot(n,lambda u,i:(V((3.1-5.6*u,-3.15,float(zf(0))+1.42+.05*u)),V((2.35-4.5*u,0,float(zf(0))+1.10)),30),e=lambda k:.45*k+.55*S01(k))
def s33(n):
    sn=gorge(n,trees=11000,rnear=(-70,70),bould=40,ma=.45,box=(-430,430,-1100,1300),up=1.);b=Bridge(win=(-12,12),fat=1.5,name='na',keys=('swing',));C.ends(fat=1.6);b.k('age',[(1,1.)]);b.k('new',[(1,-.06),(int(n*.10),.0),(int(n*.88),1.06),(n+1,1.06)])
    P=person('tado');v=1.15;x0=-v*n/48;stroll(P,n,x0,-x0,lambda p,i:(hands_on(p,i),p.face(0,0,0,0,4)));expr(P,[(1,.3),(n,1.)])
    sn.rotation_mode='QUATERNION'
    for i in range(1,n+2,2):k=(i-1)/n;a=math.radians(236-70*k);e=math.radians(38+18*math.sin(math.pi*k));sn.rotation_quaternion=V((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))).to_track_quat('Z','Y');sn.keyframe_insert('rotation_quaternion',frame=i)
    keyval(bpy.context.scene.world,'drift',[(1,.3),(n+1,.62)])
    def cam(u,i):x=x0+v*i/24;az=-38+360*u;r=5.0+3.0*math.sin(math.pi*u)**2;return orb((x*.85,0,float(zf(0))+1.2),az,10+9*math.sin(math.pi*u),r),V((x*.9,0,float(zf(0))+1.35)),25
    shoot(n,cam,2.5,e=lambda k:.45*k+.55*S01(k))
def s34(n):
    gorge(n,trees=3000,rnear=(-20,40),bould=10,ma=.3);Bridge(win=(-3,5),struts=False,name='na');P=person('tado');stroll(P,n,-2.3,-2.3+1.15*n/24,lambda p,i:hands_on(p,i));z=float(zf(0));nr=V((.52,-.02,z+.04))
    shoot(n,lambda u,i:(V((.90-.12*u,.10-.08*u,z+.165+.02*u)),V((-.6,0,z+.10+.05*u)),34),fstop=1.6,focus=lambda k,i:nr.lerp(V((-2.1+1.15*i/24,0,z+.08)),S01((i-n*.25)/12)),near=.02)
# ================= today =================
def s35(n):
    gorge(n,trees=12000,rnear=(-60,200),ma=.4,lk=dict(az=214,elev=48,cloud=1.),clear_=((-70,75,18),(-98,75,20),(98,75,20),(70,75,16)));Bridge(win=(-70,-40),fat=1.8,name='na');C.ends(fat=1.5);o,c0=C.steelbridge(75.,31.,n);K_=('tado','w1','boni','w2','c6');r=random.Random(3)
    for j in range(12):
        sg=(-1,1)[j%2];x0=c0-76+8.*j+r.uniform(-2,2);P=person(K_[j%5],lod=1);walk(P,n,[(x0,75+sg*.4,31.02),(x0+sg*1.3*n/24,75+sg*.4,31.02)])
    Q=person('w3');stroll(Q,n,-52,-52+1.1*n/24,lambda p,i:hands_on(p,i));c=V((-58.,-11.5,float(zf(-58))+3.2))
    def cam(u,i):a=math.radians(70-71*u);d=V((math.sin(a),math.cos(a),-.20+.150*u));return c+V((1.5*u,.5*u,2.5*u)),c+V((1.5*u,.5*u,2.5*u))+d*50,24+4*u
    shoot(n,cam,3.)
# ================= the last knot =================
def s36(n):
    """two friends, face to face with us inside the tube, knot the last tie between the two hand ropes; then up through the roof"""
    gorge(n,trees=12000,rnear=(-60,60),ma=.45,light=C.evening,box=(-470,470,-520,1700),up=1.1);x0=C.dehoop(0.)+1.3;a=Bridge(win=(x0-34,x0+12),struts=False,fat=1.25,name='na');C.ends(fat=2.2)
    zz=float(zf(x0));C.M.area((x0+1.7,-.3,zz+1.9),(x0,0,zz+1.4),(.9,.9),16,(1,.80,.56));c=V((x0+.27,0,zz+1.20));kn=C.turns((0,0,0),.040,7,.021,.0095,name='bind');kn.location=c;kn.rotation_euler=(math.radians(90),0,0);keyval(B._M['c_bind'],'show',[(1,.10),(int(n*.15),.55),(int(n*.19),.55),(int(n*.36),1.05),(n+1,1.05)])
    for sy in(-1,1):
        for q in range(2):sweep('tie',[p+V(((q-.5)*.030,0,(q-.5)*.014)) for p in smooth([(x0+.27,sy*.60,zz+1.40),(x0+.27,sy*.40,zz+1.30),(x0+.27,sy*.20,zz+1.215),c+V((0,-sy*.085,.004))],8)],.0155,C.canem('c_tie'),9)
    tt=[kn]+[o for o in bpy.data.objects if o.name.startswith('tie')];1
    pl=lambda i:.5-.5*math.cos(TAU*min(1,i/(n*.36))*2)
    tl=lambda i,sy:c+V((.045+.05*pl(i),sy*(.085+.085*pl(i)),.055+.050*pl(i)))
    for kd,sy in(('tado',-1),('boni',1)):
        X=x0-.14;Y=sy*.245;z0=zz+.05;rz=90-sy*16;P=person(kd);P.root.location=(X,Y,z0);P.root.rotation_euler.z=math.radians(rz);bpy.context.view_layer.update();l=local(X,Y,z0,rz,P.h);R=Matrix.Rotation(-math.radians(rz),3,'Z')
        def fn(p,i,m,t,l=l,R=R,sy=sy):
            k=S01((i-n*.37)/10);S1,S2=('R','L') if sy<0 else ('L','R');x=1 if S1=='L' else -1;g=tl(i+1,sy);d=(R@(g-c)).normalized()          # the outer hand keeps the tie, the inner hand pulls the tail
            fist(p,S1,l(V((x0+.27,sy*.335,zz+1.272))),.9,(x,0,.3),(0,-.6,-1),(x,.3,-.4));fist(p,S2,l(g),.9,tuple(d),(0,-.5,-1),(-x,.3,-.4));p.look(l(c).lerp(l(V((x0+.25,-sy*.35,zz+1.55))),k),.8);p.face(0,0,-9*(1-k),3*k,6)
        act(P,1,n,fn,.3);expr(P,[(1,.6),(int(n*.38),1.0),(int(n*.48),1.6),(n,1.6)]);C.rod(lambda f,sy=sy:c+V((.03,sy*.03,.02)),lambda f,sy=sy:tl(f,sy)+(tl(f,sy)-c).normalized()*.09,n,.0085,C.ropem())
    def cam(u,i):
        k=(i-1)/(n-1);w=two(k,.36,1.0);d=math.exp(w**.92*math.log(14.5))-1;r=two(k,.0,.36);p0=V((x0+1.42-.16*r,.05,zz+1.47+.02*r));q=S01((d-1.3)/4.5);e=min(1.,d/46.);p=p0+V((-.25*S01(d),0,1))*min(d,2.5)
        if d>1.3:p=p+V((.30,-.93,.04))*(d-1.3)*q
        t0=c+V((-.10,0,.15-.02*r));g=t0-p;pt=max(-math.radians(57),math.atan2(g.z,max(.05,math.hypot(g.x,g.y))));v=two(k,.50,.92);pt=pt*(1-v)-.185*v;y=math.radians(-90+64*v)          # the head turns one way only, it never tips over
        return p,p+V((math.sin(y)*math.cos(pt),math.cos(y)*math.cos(pt),math.sin(pt)))*10,29-8.5*two(k,.36,.85)
    c_=shoot(n,cam,2.2,near=.85,e=lambda k:k)
if __name__=='__main__':
    a=B.args();mode=a[0]
    for s in a[1:]:
        s,_,fx=s.partition('@');t=time.time();B.reset(3);n=N(s);C.DENS[0]=.45 if mode=='draft' else 1.;C.LITE[0]=mode=='draft'
        try:
            globals()[s](n);print('BUILT',s,round(time.time()-t,1),flush=True);D.air();B.setup((int(os.environ.get('SM','1')) if mode=='draft' else 16) if mode!='film' else 12,blur=mode=='film')
            bpy.context.scene.view_settings.exposure={'s36':.25,'s08':.34,'s09':.62,'s11':.62}.get(s,.18)
            if mode=='draft':q=bpy.context.scene.eevee;q.use_raytracing=False;q.use_fast_gi=False;q.shadow_pool_size='128';q.shadow_resolution_scale=.5;q.shadow_ray_count=1;q.shadow_step_count=2;[setattr(l,'use_shadow',bool(os.environ.get('SHADOW'))) for l in bpy.data.lights];[setattr(o,'visible_shadow',False) for o in bpy.data.objects if o.name.startswith(('far','land1','land2','land3','river','fern','shr'))]
            if mode!='film':
                ks=[int(x) for x in fx.split(',')] if fx else [1,n//2,n]
                for i,k in enumerate(ks):t1=time.time();B.still(f'cb-{s}-{i}' if not fx else f'cbm-{s}-{k}',k,30);print('FRAME',s,k,'of',n,round(time.time()-t1,1),'s',flush=True)
            else:B.film(DIR+'/'+s,1,n)
            print('SHOT',s,n,'frames',round(time.time()-t,1),'s',flush=True)
        except Exception as e:
            import traceback;traceback.print_exc();print('FAILED',s,e,flush=True)
