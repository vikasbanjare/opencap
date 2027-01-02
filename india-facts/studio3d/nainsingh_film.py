"""Nain Singh Rawat walks to Lhasa and measures the way. python3 nainsingh_film.py -- draft|still|film <shot> [<shot> ...]   (or Blender -b --factory-startup -P nainsingh_film.py -- ...)
Shot times are raw narration seconds (first word of each picture, episodes/uttarakhand-03-nainsingh/words.txt); the film runs at TEMPO."""
import sys,os,math,random,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,nainsingh as M
from lib import V
from mathutils import Matrix,Quaternion
from nainsingh import H,D,I,K,Sh,PL,keyval,sweep,fb,key,act,lean,reach,local,kneel,squat,Rx,Ry,Rz,S01,TAU,man,walk,give,put,chest,fist,grip,palm,expr,person,inst,P3,h,world,empty
TEMPO=1.15;FPS=24;DIR='kf-nainsingh'
T=[('s01',0),('s02',2.40),('s03',5.28),('s04',7.36),('s05',10.56),('s06',12.88),('s07',14.72),('s08',16.68),('s09',19.76),('s10',22.80),('s11',24.16),('s12',25.92),('s13',28.24),('s14',31.36),('s15',33.52),('s16',35.84),('s17',37.28),('s18',39.28),('s19',42.00),('s20',46.00),('s21',47.76),('s22',48.76),('s23',49.96),('s24',51.20),('s25',52.56),('s26',55.52),('s27',58.40),('s28',60.48),('s29',63.28),('s30',65.36),('s31',68.72),('s32',70.40),('s33',73.44),('s34',76.08),('s35',78.96),('s36',81.76),('s37',83.36),('end',86.0)]
F={a:(round(t/TEMPO*FPS),round(T[i+1][1]/TEMPO*FPS)) for i,(a,t) in enumerate(T[:-1])}
N=lambda s:F[s][1]-F[s][0]
RAW=dict(T)
def at(s,raw):return max(1,min(N(s),int((raw-RAW[s])/TEMPO*FPS)+1))          # frame inside shot s of a raw narration time
def go(lens,n,*k,e=B.ease,fstop=None):
    c=B.cam(lens,fstop);c.data.clip_end=20000;c.data.clip_start=.03;B.move(c,list(k),1,n,e);return c
def hush(s=0):"""nothing"""
SX,LX=-.17,.17
def carry(P,n,beads=True,wh=True,spin=1.2):
    """wheel and rosary for a walking or standing man; returns hands(p,i) that holds them at the chest"""
    w=give(P,M.wheel(n,1.25,spin)[0]) if wh else None;m=give(P,M.mala()) if beads else None
    def hands(p,i,rx=-.17,rz=.02,ry=-.30,lx=.15,lz=-.10,ly=-.30):
        if w:g=chest(p,rx,ry,rz);fist(p,'R',g,.9,(.10,-.12,1));put(P,w,i,g,(.12,.10,0))
        if m:g=chest(p,lx,ly,lz);fist(p,'L',g,.80+.12*math.sin(i*.55),(0,-.1,1),(-1,-.35,0));put(P,m,i,g+V((-.022,-.035,-.012)),(.05*math.sin(i*.26),.06*math.sin(i*.26+1),.3))
    return hands
def count(i,a=6):"""lips that count""";return a*max(0,math.sin(i*.62))**1.5
def glowm(name='gold',c='#ff9a08',e=1.5):
    if name in B._M:return B._M[name]
    q=Sh(name);q.set(Base_Color=(.03,.012,0,1),Emission_Color=c,Emission_Strength=e,Roughness=1.,Specular_IOR_Level=0.);return q.done()
def printm():return PL('printw','#ffe9a8',.8,emit=2.6)
def prints(P,n,path,after=0,m=None,back=0,z=.022,x=lambda y:0.):
    """footprints that light up as the feet leave them, and `back` older ones behind; path runs towards -y or along any straight line"""
    a,b=V(path[0]),V(path[-1]);d=(b-a);d.z=0;L=d.length;d.normalize();sd=V((-d.y,d.x,0));st=P.step;pr=M._hide_foot=B._hide(M.footprint('fpp',m or printm()));yaw=math.atan2(d.y,d.x)-math.pi/2;NN=round(L/st)
    for k in range(-back,NN+1):
        s=1 if k%2 else -1;q=a+d*(k*st)-V((d.y*0,0,0))+V((math.cos(math.atan2(d.x,-d.y)),math.sin(math.atan2(d.x,-d.y)),0))*s*.070*P.h;q.x+=x(q.y) if k<0 else 0;o=B.link(bpy.data.objects.new('fp',pr.data));o.location=(q.x,q.y,M.h(q.x,q.y)+z);o.rotation_euler=(0,0,yaw);o.visible_shadow=False;f=int((k+.72)/NN*n)+1
        if f>1:key(o,1,sc=.001);key(o,f,sc=.001);key(o,f+3,sc=1.45);key(o,f+6,sc=1.25)
        else:o.scale=(1.25,)*3
def noshadow(o):o.visible_shadow=False;return o
# ================= the hook =================
def s01(n):
    world(n,dict(az=222,elev=35,fill=.6,rot=.3));P=person('ns');pa=[(.10,3.2,0),(.04,.55,0)];ho=carry(P,n)
    walk(P,n,pa,lambda p,i:(ho(p,i),p.set('neck',Rz(-6),Rx(4)),p.face(0,-6,-3+6*S01((i-26)/10),count(i),4)));expr(P,[(1,.25)],'stern');v=(3.2-.55)/n
    go(35,n,(0,(-.46,3.2-1.75,1.42),(.06,3.2,1.36)),(1,(-.36,.55-1.62,1.44),(.03,.55,1.38)),e=lambda k:k)
def s02(n):
    world(n,dict(az=222,elev=44,rot=.3),clear=((0,4,1.4),));P=person('ns');pa=[(-.15,3.4,0),(-.15,.25,0)];ho=carry(P,n);walk(P,n,pa,lambda p,i:(ho(p,i),p.set('neck',Rx(6)),p.face(0,0,-4,count(i),3)));prints(P,n,pa,back=110,x=lambda y:1.7*(1-math.cos((y-3.4)*.115))*(1+.012*y))
    go(27,n,(0,(.95,.6,.42),(-.05,3.4,1.02)),(1,(.95,-1.75,2.0),(.22,1.0,1.02)))
def border(n,**k):
    world(n,dict(az=205,elev=50,fill=.58,**k.get('light',{})),clear=((0,0,3.2),),near=18);w=M.house(9,5,1,51,False,st=3.2);w.location=(-1.2,4.9,0);inst(w,(8.5,6.5,0),-8);D_=B.mesh('pole',*B.tube((2.4,1.7,0),(2.4,1.7,4.2),.05,n=8),M.wood());M.I.flags((2.4,1.7,4.1),(-5.6,2.3,3.6),18,.5,.34,n,2)
def s03(n):
    border(n);t=M.table(1.25,.62);t.location=(0,-.02,0);z=.785;f=at('s03',6.05);sh=M.sheet(.25,.33,9,3,'pledge',.72);sl=lambda i:S01((i-1)/9);pp=lambda i:V((.12,.12,z)).lerp(V((-.27,.15,z)),sl(i));se=M.sealobj(.021);st=M.stamp()
    for i in range(1,n+1):key(sh,i,loc=pp(i),rot=(0,0,-.35+.25*sl(i)))
    s0=pp(n)+V((.02,-.075,.003));se.location=s0;key(se,1,sc=.001);key(se,f,sc=.001);key(se,f+1,sc=1.)
    def sp(i):u=S01((i-10)/(f-12)) if i<f else 1;k=max(0,1-u)+S01((i-f-4)/7);return s0+V((-.03*k,-.0,.20*k+.004))
    for i in range(1,n+1):key(st,i,loc=sp(i))
    def ns(p,i,L):lean(p,31,.04,.02);q=sp(i+1);fist(p,'R',L(q+V((0,0,.048))),.8,(0,.05,1),(.5,-.9,0),(-1,.3,-.3));palm(p,'L',L((-.12,.19,z+.02)),(-.1,-1,-.05));p.look(L(s0+V((0,-.25,0))).lerp(L((.30,-.15,1.62)),S01((i-f-5)/8)),.10+.50*S01((i-f-5)/8));p.face(0,0,-14+12*S01((i-f-5)/8),0,5)
    def of(p,i,L):k=S01((i-12)/8);lean(p,28-13*k,.02*(1-k),.0);q=pp(i+1);palm(p,'R',L(q+V((.10,.05,.018))).lerp(L((.20,.20,z+.02)),k),(-.35,-1,-.05));p.hang('L');p.look(L((-.25,-.15,.95)).lerp(L((-.45,-.10,1.55)),S01((i-f-2)/8)),.15+.45*S01((i-f-2)/8));p.face(0,0,-13+11*S01((i-f-2)/8),0,-2)
    expr(man('ns',-.44,.47,0,30,n,ns),[(1,.5),(f,.6),(n,.9)],'worry');expr(man('off',.42,.47,0,-34,n,of),[(1,.6)],'stern');man('t2',1.75,2.5,0,-30,n,anim='stand');go(34,n,(0,(-.02,-1.90,1.80),(-.02,.30,1.14)),(1,(.0,-1.70,1.74),(.0,.30,1.15)))
def s04(n):
    border(n);f=at('s04',8.7);sh=M.sheet(.25,.33,9,3,'pledge',.72);se=M.sealobj(.024);se.parent=sh;se.location=(.045,-.105,.001);P=[None]
    def fn(p,i,L):
        k=S01((i-3)/10);u=S01((i-f)/9);c=V((0,-.37,1.13-.04*u));R=Matrix.Rotation(math.radians(62),3,'X')
        for S_,x in H.SD:Q=p.handq(S_,V((-x*.25,.45,.9)),V((-x*.95,-.35,.1)));p.arm(S_,p.gripwr(S_,c+V((x*.135,.012,-.02)),Q),Q,V((x*.8,.3,-.9)));p.curl(S_,.55,thumb=.35)
        put(P[0] or q_,sh,i,c,(math.radians(62),0,0));p.set('neck',Rx(9*(1-k)-2*k));p.set('head',Rx(10*(1-k)-3*k),Rz(5*k));p.face(-.30*k,7*k*math.sin(i*.11),-14*(1-k)+3*k,3*k+4*max(0,math.sin((i-f-6)*.45))*(f+6<i<f+13),9*k)
    q_=person('ns');q_.root.location=(0,0,0);give(q_,sh);act(q_,1,n,lambda p,i,m,t:fn(p,i,None),.35);expr(q_,[(1,.3),(12,1.),(n,1.25)],'worry')
    a,e=math.radians(205),math.radians(50);s=V((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)));O=person('off');act(O,1,n,lambda p,i,m,t:None,.2);O.body.visible_camera=False
    for i,x in((1,1.5),(f-4,1.5),(f+12,.30),(n,.24)):key(O.root,i,loc=(s.x*1.0+x,s.y*1.0,.62))
    go(42,n,(0,(-.10,-1.75,1.55),(0,0,1.42)),(1,(-.03,-1.12,1.56),(0,0,1.50)))
def s05(n):
    world(n,dict(az=216,elev=44,rot=.1),clear=((0,0,2),));M.city(20,430,-2);P=person('ns');pa=[(.52,1.5,0),(.20,-.45,0)];ho=carry(P,n);f=at('s05',11.35)
    def fn(p,i):ho(p,i);k=S01((i-f+8)/7)*(1-S01((i-f-9)/8));p.set('neck',Rz(26*k));p.set('head',Rz(34*k),Rx(-4*k));p.face(-.1,16*k,2,1.5,6)
    walk(P,n,pa,fn);expr(P,[(1,.2),(f,.1),(n,.55)]);man('tw',-3.4,9,h(-3.4,9),40,n,anim='stand');man('t1',-2.6,9.4,h(-2.6,9.4),-50,n,anim='talk');go(30,n,(0,(-.05,-.75,1.62),(.50,1.5,1.62)),(1,(-.30,-2.45,1.66),(.10,.5,1.60)))
def s06(n):
    M.day(az=222,elev=38,fill=.62);B.mesh('w',*B.box(0,1.0,-1,9,.3,6),M.ochw());B.mesh('g',*B.box(0,0,-.1,9,9,.1),M.landm());w=M.K();M.win(w,1.35,.85,1.0,.9,1.1);w.build('wn');P=person('ns');ho=carry(P,n,wh=False)
    def fn(p,i,m,t):p.set('hips',Rz(-14));k=S01((i-5)/12);ho(p,i,lz=.06,lx=.12);p.set('neck',Rz(-4+12*k),Rx(5-5*k));p.set('head',Rz(-6+14*k),Rx(6-8*k));p.hang('R');p.face(0,-5+8*k,-10+12*k,0,4*k)
    act(P,1,n,fn,.5);expr(P,[(1,0),(8,0),(22,.95),(n,1.)]);go(46,n,(0,(-.25,-1.95,1.52),(0,0,1.60)),(1,(-.12,-1.60,1.55),(0,0,1.62)))
def s07(n):
    M.day(az=150,elev=32,fill=.8);M.room(3.4,3.0,2.7,winx=-.85,wz=1.1,ww=.8,wh=1.0);M.area((.9,-1.6,2.2),(0,0,1.4),(1.2,1.2),38);k=K();k.add(B.box(.75,1.44,1.95,.9,.05,.08),M.wood());[k.add(B.tube((x,1.44,1.98),(x,1.32,2.02),.014,n=7),M.wood()) for x in(.5,.95)];k.add(B.box(.95,1.37,1.42,.26,.02,.34),PL('slate','#2f3438',.6));k.add(B.box(.95,1.375,1.40,.30,.02,.38),M.wood());k.add(B.tube((.95,1.36,1.76),(.95,1.34,2.0),.004,n=4),M.cord());k.build('peg')
    ct=B.join_mesh('coat',[B.box(.5,1.36,1.02,.46,.09,.92,.62),B.xf(B.box(0,0,0,.13,.08,.62),(.28,1.36,1.10),.05),B.xf(B.box(0,0,0,.13,.08,.62),(.72,1.36,1.10),-.05)],PL('coatg','#6d7a6a',.95,bump=.4,scale=60));b=ct.modifiers.new('b','BEVEL');b.width=.03;b.segments=3
    P=person('ns',cap=None);c=M.capobj(P);f=at('s07',15.75)
    def fn(p,i,m,t):
        k=S01((i-4)/(f-4));u=S01((i-f-3)/8);p.set('neck',Rx(6*(1-k)));p.set('head',Rx(8*(1-k)-6*u+3),Rz(9*u));Q,X=p.g('head');up=Q@V((0,-.14*(1-k),.27*(1-k)));put(P,c,i,X+up,Q)
        for S_,x in H.SD:g=X+up+Q@V((x*.142,-.045,.235));q=p.handq(S_,V((-x*.15,-.45,1)),V((-x*.45,-.2,1)));rest=chest(p,x*.27,-.10,-.30);t_=g.lerp(rest,u);p.arm(S_,p.gripwr(S_,t_,q),q,V((x*1.,.15,-.6)));p.curl(S_,.35,thumb=.2)
        p.face(0,6*u,-6*(1-k)+2*u,0,5*u)
    act(P,1,n,fn,.3);expr(P,[(1,0),(f+3,0),(n,.8)]);go(40,n,(0,(.10,-2.05,1.55),(.02,0,1.56)),(1,(.06,-1.80,1.56),(.02,0,1.60)))
def office(n,wall='#',win_=-.95):
    M.day(az=150,elev=34,fill=.85);M.room(4.4,3.6,2.8,winx=win_,wz=1.05,ww=1.0,wh=1.15);M.area((1.0,-1.8,2.5),(0,.2,1.1),(1.6,1.4),60)
def s08(n):
    office(n);t=M.table(1.5,.92);t.location=(0,-.05,0);z=.785;m=M.mapsheet(1.40,.82);m.location=(0,-.08,z);p_=M.pin();p_.scale=(1.25,)*3
    def q(i):a=i*.115;return V((-.02+.20*math.sin(a),.02+.11*math.sin(a*1.7+.6),z+.030+.02*abs(math.sin(i*.22))))
    for i in range(1,n+1):key(p_,i,loc=q(i),rot=(-.25,.2,0))
    def fn(p,i,L):lean(p,33,.02,.05);w=q(i+1);fist(p,'R',L(w+V((-.035,.05,.165))),.62,(-.2,-.45,1),(.3,-1,-.5),(-1,.4,-.2));palm(p,'L',L((.40,.20,z+.022)),(.0,-1,-.05));p.look(L(w+V((0,-.75,.25))),.16);p.face(-.1,0,-15+9*S01((i-n*.55)/10),0,7*S01((i-n*.5)/10))
    P=man('ns',.0,.60,0,0,n,fn);expr(P,[(1,.2),(int(n*.5),.4),(n,1.)],'worry');go(34,n,(0,(.10,-1.85,1.66),(0,.20,1.12)),(1,(.0,-1.58,1.60),(0,.20,1.14)))
# ================= one: the equal step =================
def s09(n):
    world(n,dict(az=150,elev=40,fill=.6,rot=.5),clear=((0,0,3.4),));P=person('ns');a,b=V((-1.45,1.15,0)),V((1.35,-.30,0));ho=carry(P,n,spin=.8);walk(P,n,[tuple(a),tuple(b)],lambda p,i:(ho(p,i),p.set('neck',Rz(-16),Rx(5)),p.set('head',Rz(-10),Rx(3)),p.face(0,-6,-5,count(i),4)))
    d=(b-a).normalized();sd=V((-d.y,d.x,0));st=P.step;NN=round((b-a).length/st);wm=PL('chalk','#fdf6e4',.9,emit=.25);go_=glowm('redarr','#d01505',1.1)
    for k in range(-1,NN+2):
        q=a+d*(k*st-.05);B.mesh('ln',*B.tube(tuple(q-sd*.42+V((0,0,.035))),tuple(q+sd*.42+V((0,0,.035))),.014,n=6),wm)
        if k<=NN:
            c=a+d*((k+.5)*st-.05)-sd*.46;o=B.join_mesh('bar',[B.tube(tuple(-d*(st/2-.09)),tuple(d*(st/2-.09)),.016,n=8),B.tube(tuple(d*(st/2-.10)),tuple(d*(st/2-.015)),.045,.001,10),B.tube(tuple(-d*(st/2-.10)),tuple(-d*(st/2-.015)),.045,.001,10)],go_,True);o.location=c+V((0,0,.06));o.visible_shadow=False;f=int((k+.95)/NN*n)
            if f>1:key(o,1,sc=.001);key(o,f,sc=.001);key(o,f+4,sc=1.15);key(o,f+7,sc=1.)
    go(31,n,(0,(-.85,-1.95,1.40),(-.75,.7,1.14)),(1,(.62,-2.75,1.40),(.92,.1,1.04)))
def s10(n):
    world(n,dict(az=222,elev=46,rot=.5),clear=((0,1,1.2),),near=16);P=person('ns');a,b=(-.12,2.3,0),(-.12,.75,0);ho=carry(P,n);walk(P,n,[a,b],lambda p,i:ho(p,i));prints(P,n,[a,b],back=100,x=lambda y:1.5*(1-math.cos((y-2.3)*.13))+.05*(y-2.3))
    go(46,n,(0,(.95,.40,.86),(.04,2.3,.42)),(1,(1.0,-1.15,.88),(.05,.75,.40)),e=lambda k:k)
def s11(n):
    world(n,dict(az=222,elev=44,fill=.6,rot=.3));P=person('ns');f=at('s11',24.80);r=.0085;k=K();co,dk=M.coral(),M.bead2()
    # the string runs through his fist: counted beads below, waiting beads above
    def strand(z0,m,dz,big):
        return [((0,0,z0-dz*j),big(j)) for j in range(m)]
    k.add(B.tube((0,0,.05),(0,0,-.325),.0016,n=6),M.cord());dn=strand(-.150,10,.0175,lambda j:j==6)
    for q,b in dn:k.add(B.ball(*q,r*(1.35 if b else 1),n=16,m=10),dk if b else co)
    for j in range(14):a=.06+j*.0175;q=(.030*math.sin(a*9)+.012,.05*S01(a*5),.035+.5*a-1.7*a*a);k.add(B.ball(*q,r*(1.35 if j==8 else 1),n=14,m=9),dk if j==8 else co)
    S_=give(P,k.build('strand',True));bd=give(P,B.mesh('one',*B.ball(0,0,0,r*1.2,n=20,m=14),PL('hot','#ff5a2a',.3,emit=1.1),True))
    def fn(p,i,m,t):
        g=V((.105,-.33,1.44));z=(-.040 if i<f else max(-.1315,-.040-.0085*(i-f)**1.6*.6));fist(p,'L',g,.80-.12*S01((i-f+4)/3)*(1-S01((i-f-4)/4)),(0,-.05,1),(-1,-.3,0),(1.,.2,-.6));put(P,S_,i,g+V((-.03,-.052,0)));put(P,bd,i,g+V((-.03,-.052,z)));p.hang('R');p.set('neck',Rx(14));p.set('head',Rx(10),Rz(-6));p.face(.1,2,-16,3*(i>f and i<f+6),3)
    act(P,1,n,fn,.2);expr(P,[(1,0),(f,.1),(n,.5)]);go(46,n,(0,(-.12,-1.55,1.42),(.03,-.2,1.36)),(1,(-.06,-1.36,1.38),(.035,-.2,1.35)))
def s12(n):
    world(n,dict(az=205,elev=48,rot=.2),clear=((0,0,2.),));P=person('ns');P.root.location=(-.24,0,0);P.root.rotation_euler.z=math.radians(6);ho=carry(P,n,spin=1.7);f=int(n*.45)
    def fn(p,i,m,t):k=S01((i-4)/12);ho(p,i,rx=-.13,rz=.02+.07*k,ry=-.33);p.set('neck',Rx(6+9*k));p.set('head',Rx(4+6*k),Rz(-5*k));p.face(.25*k,(14*S01((i-6)/4)*(1-S01((i-18)/5))),-10*k,count(i,7),4)
    act(P,1,n,fn,.5);expr(P,[(1,.2),(n,.45)],'worry');Q=person('t3');walk(Q,n,[(.90,2.6,0),(.58,.55,0)],lambda p,i:(p.set('neck',Rz(-22*S01((i-10)/10)),Rx(10*S01((i-n*.55)/6)*(1-S01((i-n*.8)/6)))),p.set('head',Rz(-24*S01((i-10)/10)),Rx(8*S01((i-n*.55)/6)*(1-S01((i-n*.8)/6)))),p.face(0,-4,0,0,3)));expr(Q,[(1,.5)])
    go(34,n,(0,(.20,-2.25,1.50),(.06,0,1.40)),(1,(.08,-2.05,1.52),(.06,0,1.42)))
def s13(n):
    world(n,dict(az=222,elev=44,fill=.6,rot=.3));P=person('ns');w,d,l=M.wheel(n,1.7,0,True);give(P,w);f=at('s13',28.95);g0=V((.03,-.40,1.13));top=.135*1.7
    # the paper: a strip rolled in the drum that comes up, bends over and hangs down
    pts=M.smooth([(0,0,-.02),(0,-.005,.06),(0,-.045,.105),(0,-.095,.085),(0,-.112,.0),(0,-.110,-.12),(0,-.118,-.26),(0,-.112,-.36)],10);p_=np.array([tuple(q) for q in pts]);u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p_,axis=0),axis=1))];W=.052;m=len(p_);s=Sh('slip');uu=s.attr('u');fr=s.val('front',0.);v_=s.attr('v');a=((uu*62.).fr()).lt(.30);b=s.noise(s.vec(uu*62.,v_*5.5,2.),1.6,3,.6).gt(.47);ed=(v_.abs()).lt(.80);s.set(Base_Color=s.mix(a*b*ed,'#f6e9c6','#3a2014'),Roughness=.9,Alpha=uu.lt(fr));mt=s.done()
    v=np.stack([np.concatenate([(q+np.array((x*W/2,0,0)))[None] for x in np.linspace(-1,1,5)]) for q in p_]).reshape(-1,3);o=give(P,M.fastmesh('slip',v,M.gridf(5,m),mt,True,dict(u=np.repeat(u,5),v=np.tile(np.linspace(-1,1,5),m))));keyval(mt,'front',[(1,0),(f,0),(int(n*.86),u[-1]+.01),(n+1,u[-1]+.01)]);ro=give(P,B.mesh('roll',*B.lathe(0,0,[(.001,-.09),(.028,-.09),(.028,.0),(.001,.0)],24),PL('rollp','#ecdcb4',.9),True))
    def fn(p,i,m_,t):
        k=S01((i-5)/(f-5));g=g0+V((0,0,.006*math.sin(i*.12)));fist(p,'L',g,.92,(0,0,1),(-.9,-.45,0),(1.,.3,-.7));put(P,w,i,g);put(P,o,i,g+V((0,0,top)));put(P,ro,i,g+V((0,0,top-.012+.0*k)));l.location=(-.115*k/1.7*1.0,0,.085*math.sin(k*math.pi*.5)/1.7);l.rotation_euler=(0,-.5*k,0);l.keyframe_insert('location',frame=i+1);l.keyframe_insert('rotation_euler',frame=i+1)
        c=g+V((-.115*k-.048,0,(.128+.022)*1.7+.085*k));grip(p,'R',c+V((-.012,-.0,.0)),.45,(.3,-.1,1),(.75,-.6,.1));p.set('neck',Rx(12-10*S01((i-n*.72)/8)));p.set('head',Rx(9-9*S01((i-n*.72)/8)));p.face(0,0,-14+16*S01((i-n*.72)/8),0,5*S01((i-n*.72)/8))
    act(P,1,n,fn,.2);expr(P,[(1,.1),(int(n*.7),.2),(n,.95)]);go(42,n,(0,(-.10,-1.75,1.42),(0,0,1.36)),(1,(-.05,-1.45,1.40),(0,-.1,1.36)))
# ================= two: a star in a bowl of mercury =================
def star(loc,s,name='star',flat=False,c='#fff1c4',e=5.):
    """a four-pointed star of light; flat: it lies on a surface and looks up"""
    k=K();m=PL('starm',c,.6,emit=e)
    for r_,w in((1.,.10),(.52,.10)):
        for a in((0,.5,1,1.5) if r_==1 else (.25,.75,1.25,1.75)):a*=math.pi;d=V((math.cos(a),0,math.sin(a)))*r_;q=V((-math.sin(a),0,math.cos(a)))*w;k.add(([tuple(q),tuple(d),tuple(-q)],[(0,1,2)]),m)
    k.add(([(math.cos(t)*.17,-.001,math.sin(t)*.17) for t in np.linspace(0,TAU,25)[:-1]],[tuple(range(24))]),m);o=k.build(name);o.scale=(s,)*3;o.location=loc;o.visible_shadow=False;m['air']=1
    if flat:o.rotation_euler=(-math.pi/2,0,0)
    return o
def roof(n,**k):
    """a flat roof at night"""
    M.night(**k);M.mountains();M.land(0,60,12,0,far=False);kk=K();wm=M.white();kk.add(B.box(0,2.2,-3,8.4,8.4,3),M.roofm())
    for x,y,w,d in((0,6.3,8.4,.35),(-4.1,2.2,.35,8.4),(4.1,2.2,.35,8.4)):kk.add(B.box(x,y,0,w,d,.62),wm);kk.add(B.box(x,y,.40,w+.05,d+.05,.16),M.maroon());kk.add(B.box(x,y,.62,w+.14,d+.14,.08),M.roofm())
    kk.build('roof');k=K();k.add(B.box(0,0,0,.95,1.25,.03),PL('rug','#6a2018',.95));k.add(B.box(0,0,.031,.80,1.10,.004),PL('rug2','#c08a34',.95));k.add(B.box(0,0,.036,.70,1.0,.004),PL('rug','#6a2018',.95));return k.build('rug')
def lamp(x,y,z,n,e=22):
    k=K();k.add(B.lathe(0,0,[(.03,0),(.035,.01),(.012,.03),(.012,.05),(.05,.075),(.052,.09),(.045,.085),(.01,.07)],20),M.brass());o=k.build('lamp',True);o.location=(x,y,z);M.flame(x,y,z+.078,.075,n,3);d=bpy.data.lights.new('lp','POINT');d.energy=e;d.color=(1,.62,.28);d.shadow_soft_size=.05;q=B.link(bpy.data.objects.new('lp',d));q.location=(x,y-.02,z+.17);return o
def stool(x,y,h_=.30,r=.17):
    k=K();w=M.wood('stl','#5a341e');k.add(B.lathe(x,y,[(r,h_-.04),(r*1.04,h_-.03),(r*1.04,h_-.005),(r,h_)],28),w)
    for i in range(3):a=i*TAU/3+.4;k.add(B.tube((x+math.cos(a)*r*.7,y+math.sin(a)*r*.7,h_-.03),(x+math.cos(a)*r*1.0,y+math.sin(a)*r*1.0,0),.018,.014,7),w)
    return k.build('stool')
def rest_(p,S_):
    """a hand resting on the thigh of a kneeling man"""
    x=1 if S_=='L' else -1;k=p.g('thigh'+S_)[1].lerp(p.g('shin'+S_)[1],.62);Q=p.handq(S_,V((-x*.85,-.35,.10)),V((-x*.18,-.90,-.30)));p.arm(S_,k+V((x*.004,.085,.165)),Q,V((x*.85,.6,-.3)));p.curl(S_,.22,thumb=.1)
def sightpose(P,sx,i,p,up=30,tw=0,S_='L'):
    """kneels upright, sextant at one eye, face lifted by `up` degrees; returns where the eye is (person space)"""
    x=1 if S_=='L' else -1;o_='R' if S_=='L' else 'L';kneel(p,4);p.set('neck',Rx(-up*.40),Rz(tw*.5));p.set('head',Rx(-up*.45),Rz(tw*.5));Q,X=p.g('head');e=X+Q@V((x*.040,-.135,.150))
    g=e+Q@V((x*.012,-.075,-.105));fist(p,S_,g,.8,tuple(Q@V((-x*.1,-.35,1))),tuple(Q@V((-x*.85,-.35,.0))),(x,.25,-.6));put(P,sx,i,e+Q@V((0,-.065,.040)),(Q.to_matrix()@Matrix.Rotation(math.radians(-90),3,'Z')).to_quaternion())
    rest_(p,o_);return e
def s14(n):
    ru=roof(n,strength=1.7,fill=.75,az=215,elev=34);P=person('ns');sx=give(P,M.sextant(1.15));st=star((.85,4.2,3.45),.34);bw=M.bowl(.10,.06);bw.location=(.42,-.12,.0);lamp(-.52,-.30,0,n,14)
    def fn(p,i,m,t):
        k=S01((i-2)/14);kneel(p,4);p.set('neck',Rx(4-20*k),Rz(6*k));p.set('head',Rx(4-20*k),Rz(8*k));g=V((-.235,-.34,.90+.10*k));fist(p,'R',g,.85,(0,-.05,1),(.75,-.65,0),(-1,.3,-.6));put(P,sx,i,g+V((.02,-.02,.150)),(0,0,.15));rest_(p,'L');p.face(-.15,8*k,4+8*k,1.5*k,7*k)
    act(P,1,n,fn,.3);expr(P,[(1,.1),(n,.6)])
    for f in range(1,n+1,3):key(st,f,sc=.34*(1+.14*math.sin(f*.55)))
    go(31,n,(0,(.10,-2.05,.86),(.05,0,1.16)),(1,(.0,-1.75,.80),(.05,0,1.24)))
def s15(n):
    roof(n,strength=1.9,fill=1.05,az=205,elev=40);P=person('ns');z=.42;x0,y0=.03,-.50;stool(x0,y0,z,.15);bw=M.bowl(.115,.07);bw.location=(x0,y0,z);lamp(x0-.30,y0+.06,0,n,16);cw=give(P,M.cowrie(1.7));f0,f1,f2=3,at('s15',34.75),at('s15',34.96);me=B.mesh('pool',*B.lathe(0,0,[(.001,.006),(.8,.006),(.95,.003),(1.,-.004)],44),M.mercm(),True);S_=lambda i:S01((i-f0-3)/(f1-f0-3))
    for i in range(1,n+1):u=S_(i);key(me,i,loc=(x0,y0,z+.024+.026*u),sc=(.052+.050*u,.052+.050*u,1.))
    zt=z+.050
    lp=V((x0-.035,y0+.0,z+.235));sm=B.mesh('pour',*B.lathe(0,0,[(.0052,0),(.0040,-.35),(.0046,-.8),(.0075,-1.)],14),M.mercm(),True)
    for i in range(1,n+1):on=i>=f0;off=S01((i-f1)/4);zb=z+.03+.02*S_(i);L=(lp.z-zb)*S01((i-f0+1)/3);key(sm,i,loc=(lp.x+.035,lp.y,lp.z-(lp.z-zb)*off),sc=(1-off*.6,1-off*.6,max(.001,L*(1-off))) if on and off<.98 else .0001)
    st=star((x0,y0,zt+.0075),.001,flat=True,e=6.)
    for i in range(1,n+1,2):key(st,i,sc=max(.0005,.088*S01((i-f2)/6)*(1+.10*math.sin(i*.6))))
    def fn(p,i,m,t):
        kneel(p,14);tl=S01((i-f1)/6);c=lp+V((-.045,.012,.022+.0*tl));fist(p,'R',c+V((-.035,.01,.012)),.62,(.25,-.1,1),(.9,-.45,-.05),(-1,.3,-.3));put(P,cw,i,c+V((.0,0,.0)),(.1,.55*(1-tl)+.05,0));palm(p,'L',V((x0+.135,y0+.03,z+.035)),(-.35,-1,-.1),False,.5);p.set('neck',Rx(4));p.set('head',Rx(4));p.face(0,0,-17,0,6*S01((i-f2)/6))
    act(P,1,n,fn,.2);expr(P,[(1,0),(f2,.05),(min(n,f2+9),.9)]);go(38,n,(0,(x0+.12,y0-1.22,z+.66),(x0,y0+.15,z+.36)),(1,(x0+.03,y0-.98,z+.60),(x0,y0+.15,z+.32)))
def s16(n):
    roof(n,strength=1.7,fill=.8,az=200,elev=36);P=person('ns');P.root.location=(-.42,0,0);P.root.rotation_euler.z=math.radians(62);bpy.context.view_layer.update();sx=give(P,M.sextant(1.15));sp=V((.62,.35,2.30));star(sp,.24);bx,by=.50,-.12;stool(bx,by,.26,.15);bw=M.bowl(.115,.07);bw.location=(bx,by,.26);q=B.mesh('pool',*B.lathe(bx,by,[(.001,.312),(.095,.311),(.10,.305)],40),M.mercm(),True);star((bx,by,.318),.075,flat=True);lamp(-.66,-.62,0,n,12)
    EY=[None]
    def fn(p,i,m,t):EY[0]=sightpose(P,sx,i,p,20,0)*P.h;p.face(.0,0,3,0,4)
    act(P,1,n,fn,.2);expr(P,[(1,.3)]);R_=Matrix.Rotation(math.radians(62),3,'Z');ey=V((-.42,0,0))+R_@(EY[0]+V((0,-.10,.02)));bo=V((bx,by,.33));g=M.glow('ray1','#ff9a12',2.);g2=M.glow('ray2','#3f9cff',2.);a=M.lineobj(sp,ey,.008,g,'l1');b=M.lineobj(sp,bo,.008,g2,'l2');keyval(g,'front',[(1,.0),(int(n*.28),a['len']),(n+1,a['len'])]);keyval(g2,'front',[(1,0),(int(n*.40),b['len']),(n+1,b['len'])]);g3=M.glow('ray3','#3f9cff',2.);c=M.lineobj(bo,ey,.008,g3,'l3');keyval(g3,'front',[(1,0),(int(n*.40),0),(int(n*.58),c['len']),(n+1,c['len'])])
    u,w=(sp-ey).normalized(),(bo-ey).normalized();r=.30;ang=u.angle(w);ax=u.cross(w).normalized();v=[tuple(ey)]+[tuple(ey+Quaternion(ax,ang*t)@u*r) for t in np.linspace(0,1,25)];fm=glowm('fan','#ff8a08',.8);fm['air']=1
    for j in range(24):o=B.mesh('fan',[v[0],v[1+j],v[2+j]],[(0,1,2)],fm);o.visible_shadow=False;f=int(n*(.52+.30*j/24));o.hide_render=True;o.keyframe_insert('hide_render',frame=1);o.hide_render=False;o.keyframe_insert('hide_render',frame=f)
    go(33,n,(0,(.10,-2.85,1.22),(.04,0,1.24)),(1,(.04,-2.60,1.22),(.05,0,1.24)))
def s17(n):
    office(n);t=M.table(1.5,.92);t.location=(0,-.05,0);z=.785;m=M.mapsheet(1.40,.82);m.location=(0,-.08,z);f=int(n*.62);p_=M.pin();p_.scale=(1.25,)*3;ty=.02;g=M.glow('lat','#ff5a00',1.1);ln=M.lineobj((-.66,0,0),(.66,0,0),.006,g)
    for i in range(1,n+1):key(ln,i,loc=(0,-.46+(ty+.46)*S01((i-2)/(f-4)),z+.016))
    w=lambda i:V((.02,ty,z+.006+.26*(1-S01((i-f+7)/8))))
    for i in range(1,n+1):key(p_,i,loc=w(i),rot=(-.12,.10,0))
    def fn(p,i,L):lean(p,28,.02,.05);q=w(i+1);k=S01((i-f-4)/7);fist(p,'R',L(q+V((-.03,.04,.165+.10*k))),.62-.3*k,(-.15,-.3,1),(.3,-1,-.5),(-1,.4,-.2));palm(p,'L',L((.44,.20,z+.022)),(.0,-1,-.05));p.look(L((0,-.75,z+.15)).lerp(L((0,-1.6,1.6)),S01((i-f-4)/8)),.40);p.face(-.05,0,-14*(1-k)-3*k,0,6*k)
    P=man('ns',.02,.60,0,0,n,fn);expr(P,[(1,.0),(f,.2),(n,.95)]);ri=B.mesh('ring',*D.torus(1.,.05,44,6),glowm('goldr2'),True);ri.visible_shadow=False;[key(ri,i,loc=(.02,ty,z+.012),sc=s) for i,s in((1,.0001),(f,.0001),(f+6,.10),(n,.13))]
    go(34,n,(0,(.08,-1.72,1.88),(0,.18,1.08)),(1,(.0,-1.45,1.80),(0,.18,1.10)))
# ================= three: boiling water =================
def s18(n):
    world(n,dict(az=215,elev=34,fill=.62,rot=.6),clear=((0,-.4,1.4),),near=14);x0,y0=.0,-.42;zw,wm,pt=M.hearth(x0,y0,0,n,.18,1.,.20);M.bubbles(x0,y0,zw,.18,n,1);M.steam(x0+.12,y0-.02,zw,n,s=.22,a=.045,k=17,rise=.7,wind=.34);P=person('ns');tr,tc=M.thermo(.42,.0085);give(P,tr);f=at('s18',40.56)
    def fn(p,i,m,t):squat(p,15,.33);k=S01((i-3)/(f-3));b=V((x0-.05,y0-.03,zw+.22-.30*k));put(P,tr,i,b,(.0,-.10,0));g=b+V((-.036,0,.345));fist(p,'R',g+V((0,0,.0)),.72,(-.1,0,1),(.8,-.6,-.1),(-1,.3,-.4));q=V((.22,-.24,.50));palm(p,'L',q,(-.5,-1,-.1),False,.3);p.set('neck',Rx(3));p.set('head',Rx(2),Rz(-5));p.face(.05,-5,-19,0,4)
    act(P,1,n,fn,.3);expr(P,[(1,.1),(n,.5)]);[key(tc,i,sc=(1,1,s)) for i,s in((1,.18),(f,.22),(f+14,.86),(n,.90))];go(37,n,(0,(.18,-2.35,.98),(.0,0,.84)),(1,(.08,-2.08,.94),(.0,0,.83)))
def crag(x,y,H_=2.0,r=.72,seed=3):
    """a rock tower with snow on its shoulders: it stands for a high place"""
    g=np.linspace(0,1,40);a=np.linspace(0,TAU,73)[:-1];A,G=np.meshgrid(a,g);R=r*(1.55-.62*G**.6)*(1+.16*fb(np.cos(A)*1.6,np.sin(A)*1.6,G*3.,o=5,s=seed));X,Y=x+np.cos(A)*R,y+np.sin(A)*R*.85;Z=H_*G;v=np.stack([X,Y,Z],-1).reshape(-1,3);v=np.vstack([v,[[x,y,H_]]]);s=Sh('crag');p=s.pos();n1=s.noise(p,1.6,8,.65);n2=s.noise(p,9,5,.6);zz=s.xyz(p)[2];nz=s.xyz(s.g.outputs['Normal'])[2];c=s.ramp(n1*.6+n2*.4,(.34,'#5a3826'),(.5,'#96633f'),(.66,'#cf9f70'));sn=(zz+(n1-.5)*1.1).ss(H_*.62,H_*.80)*(nz+n2*.7).ss(.22,.42);s.set(Base_Color=s.mix(sn,c,'#fafcff'),Roughness=.92);s.bump(n1+n2*.6,.9,.08);m=s.done();o=M.fastmesh('crag',v[:-1],M.gridf(72,40,True),m);B.mesh('cragt',[tuple(q) for q in v[-73:-1]]+[tuple(v[-1])],[(i,(i+1)%72,72) for i in range(72)],m);return o
def s19(n):
    world(n,dict(az=212,elev=42,fill=.60,rot=.6),clear=((0,0,3.),),near=16);xl,xr=-.70,.70;yh=-.10;HH=1.32;crag(xr,yh+.05,HH,.40);RP=.24;zl,ml,_=M.hearth(xl,yh,0,n,RP,1.35,.28,1,0);zr,mr,_=M.hearth(xr,yh,HH-.02,n,RP,1.35,.28,2,0);f1,f2=at('s19',43.5),at('s19',44.95)
    L_=.95
    for (x,z,m,f,top,sd) in((xl,zl,ml,f2,.94,1),(xr,zr,mr,f1,.60,2)):
        r_,c=M.thermo(L_,.040,True);r_.location=(x,yh-.02,z-.16);a0=.10;[key(c,i,sc=(1,1,a0+(top-a0)*S01((i-2)/(f-2))**1.0)) for i in range(1,n+1)];keyval(m,'boil',[(1,0),(f-3,0),(f+5,1),(n+1,1)]);M.bubbles(x,yh,z,RP,n,f,sd,20,.022);M.steam(x+.05,yh+.1,z,n,f,.26,.05,16,.6,False,sd,.22)
        ri=B.mesh('mk',*D.torus(.075,.015,30,8),glowm('goldb'),True);ri.location=(x,yh-.02,z-.16+.040*4+L_*.86*top);ri.visible_shadow=False;key(ri,1,sc=.001);key(ri,f,sc=.001);key(ri,f+5,sc=1.25);key(ri,f+9,sc=1.)
    def fn(p,i,L):k=S01((i-f1+4)/9)*(1-S01((i-f2+3)/8));p.look(L((xl,yh,1.2)).lerp(L((xr,yh,2.3)),k),.8);p.face(0,0,0,0,8*k);q=S01((i-f1+3)/8);palm(p,'L',L((.02+.0*k,.36,1.02)).lerp(L((.18,.05,1.50)),k),(.5,-.8,.45),True,.15)
    P=man('ns',-.13,.42,0,0,n,fn);expr(P,[(1,.1),(f1+4,.4),(n,.9)]);go(31,n,(0,(-.40,-2.9,1.35),(-.32,0,1.16)),(.42,(.02,-3.95,1.50),(.0,0,1.42)),(1,(.0,-3.45,1.50),(.0,0,1.41)))
# ================= the street =================
def s20(n):
    M.street(n);P=person('ns');ho=carry(P,n);walk(P,n,[(.05,3.0,0),(-.05,1.05,0)],lambda p,i:(ho(p,i),p.set('neck',Rz(16*math.sin(i*.12)),Rx(2)),p.set('head',Rz(14*math.sin(i*.12))),p.face(0,8*math.sin(i*.12),0,0,4)));expr(P,[(1,.7),(n,.8)])
    for k,x,y,rz,a in(('t1',-1.55,3.7,60,'talk'),('tw',1.62,3.5,-55,'stand'),('t2',1.25,5.6,-20,'talk'),('tw2',-1.35,6.6,30,'stand')):man(k,x,y,0,rz,n,anim=a)
    Q=person('t3');walk(Q,n,[(.75,6.2,0),(.80,4.6,0)]);H.crowd(12,('t1','t2','t3','tw','tw2'),[(-1.0,9.5,0),(1.2,10.5,0),(-1.6,12,0),(.5,13,0),(-.4,15.5,0),(1.7,16,0),(-1.4,19,0),(1.0,21,0),[(.0,24,0),(.2,12,0)],[(-.6,11,0),(-.8,26,0)],(1.5,25,0),(-1.6,28,0)],['stand','talk','walk'],5,1,n,(0,0,0));go(33,n,(0,(-.30,.85,1.55),(.05,3.0,1.44)),(1,(-.30,-.95,1.55),(.03,1.05,1.44)))
def s21(n):
    M.street(n);f=int(n*.30)
    def of(p,i,L):lean(p,3);k=S01((i-n*.62)/9);p.look(L((-.95,2.6,1.35)).lerp(L((.9,1.0,1.6)),k),.85);p.face(0,6*k,0,2.5*max(0,math.sin(i*.7))*(1-k),-3);reach(p,'R',V((-.12,-.40,1.10+.02*math.sin(i*.4))),(0,0,1),(.2,-1,0),.5);p.hang('L')
    O=man('off',.12,3.5,0,-10,n,of);expr(O,[(1,.7)],'stern');sh=give(O,M.sheet(.17,.24,7,6));[put(O,sh,i,(-.12,-.44,1.17+.02*math.sin(i*.4)),(1.15,0,.1)) for i in range(n)];man('t2',-.88,3.35,0,48,n,anim='talk')
    A=person('t1');walk(A,n,[(.15,2.2,0),(-1.2,1.75,0)]);W=person('tw');walk(W,n,[(.55,2.55,0),(1.75,2.0,0)]);H.crowd(9,('t1','t2','t3','tw','tw2'),[(-1.3,8,0),(1.3,7.4,0),(-1.6,10,0),(1.0,12,0),(-.4,15,0),(1.7,16,0),(-1.4,19,0),(1.0,21,0),(.3,11,0)],['stand','talk'],5,1,n,(0,0,0));go(34,n,(0,(-.05,-.10,1.60),(.05,3.4,1.42)),(1,(.02,1.30,1.60),(.10,3.5,1.50)))
def s22(n):
    M.street(n,light=dict(az=212,elev=40,fill=.66),awn=False);f=int(n*.42)
    def ns(p,i,L):
        k=S01((i-f)/6);p.set('hips',Rz(-6*k));p.set('neck',Rz(-10+24*k),Rx(1+8*k));p.set('head',Rz(-10+26*k),Rx(2+6*k));p.face(-.32,-24+8*k,2,5*(1-k)+1,10);x=.0
        w=ho_g(p);fist(p,'R',chest(p,-.08,-.29,-.02+.05*k),.95,(.1,-.1,1));put(q_,wh,i,chest(p,-.08,-.29,-.02+.05*k),(.1,.05,0));grip(p,'L',chest(p,.13,-.30,.02+.06*k),.75,(0,0,1),(-.6,-.8,0))
    ho_g=lambda p:None;q_=person('ns');wh=give(q_,M.wheel(n,1.25,1.4)[0]);q_.root.location=(.22,.0,0);act(q_,1,n,lambda p,i,m,t:ns(p,i,None),.25);expr(q_,[(1,.8),(f,1.2),(n,1.3)],'worry')
    def of(p,i,L):k=S01((i-3)/14);p.look(L((-3.2,1.0,1.5)).lerp(L((-.5,-1.0,1.5)),k),.9);p.face(0,0,0,0,-3)
    expr(man('off',-.50,2.45,0,6,n,of),[(1,.8)],'stern');man('t2',-1.75,3.5,0,40,n,anim='talk');H.crowd(8,('t1','t2','t3','tw','tw2'),[(1.3,6.5,0),(-1.6,8,0),(1.0,10,0),(-.4,12,0),(1.7,14,0),(-1.4,17,0),(1.0,19,0),(.3,8.8,0)],['stand','talk'],5,1,n,(0,0,0));A=M.awning(1.02,-.28,2.35,1.05,.10,'#7a2a1e','#c9892e',.02,0,2.1);go(37,n,(0,(-.10,-1.75,1.58),(.03,0,1.50)),(1,(-.06,-1.50,1.58),(.03,0,1.51)))
def dark(n,**k):M.day(az=k.get('az',215),elev=k.get('elev',30),fill=k.get('fill',.22),strength=k.get('st',7.))
def s23(n):
    M.day(az=20,elev=50,fill=.75,strength=5.5);M.room(3.2,3.0,2.6,winx=.10,wz=0,ww=1.15,wh=2.12);B.mesh('yard',*B.box(0,7,-.2,30,11,.2),M.landm());w=M.house(9,5,2,61,False);w.location=(-1,9.5,0);M.area((.4,-1.6,2.3),(0,.6,1.3),(1.4,1.4),70);P=person('ns');k=K();v,f=B.ball(0,0,0,.21,.17,.17,28,18);v=[(x*(1+.05*math.sin(z*40+x*20)),y*(1+.05*math.sin(x*37)),z) for x,y,z in v];k.add((v,f),PL('bun','#c08a3a',.95,bump=.6,scale=30));k.add(B.ball(.02,0,.18,.05,.045,.05,14,9),PL('bun','#c08a3a',.95));k.add([(q[0],q[2]*.86,q[1]) for q in D.torus(.195,.008,36,6)[0]] and ([(q[0],q[2],q[1]*.86) for q in D.torus(.205,.010,36,6)[0]],D.torus(.205,.010,36,6)[1]),M.wood('rp','#6a3a22'));b=give(P,k.build('bundle',True));d=B.mesh('doorl',*B.box(-.5,0,0,1.0,.05,2.06),PL('doorm','#8a3a22',.7,bump=.5,scale=9));d.location=(.66,1.42,0)
    for i,a in((1,-100),(int(n*.55),-96),(n+3,-35)):key(d,i,rot=(0,0,math.radians(a)))
    def fn(p,i):
        g=chest(p,.0,-.33,-.10);put(P,b,i,g,(0,.1,.2));k=S01((i-3)/6)*(1-S01((i-13)/6))
        for S_,x in H.SD:grip(p,S_,g+V((x*.19,.0,-.03)),.35,(0,-.2,1),(-x*.5,-1,.1))
        p.set('neck',Rz(26*k),Rx(4));p.set('head',Rz(36*k));p.face(-.15,18*k,0,2,7)
    walk(P,n,[(.12,2.05,0),(-.02,.55,0)],fn);expr(P,[(1,.9)],'worry');go(33,n,(0,(-.35,-1.50,1.52),(.08,1.5,1.36)),(1,(-.25,-1.40,1.52),(.02,.6,1.42)))
def s24(n):
    az,el=203,13;dark(n,az=az,elev=el,fill=.30,st=8.);k=K();m=B.ground('roomd',('#6a4228','#8f5e3a','#b07c50'),1.,.5,.03);k.add(B.box(0,1.3,0,5,.3,3),m);k.add(B.box(0,0,-.1,5,4,.1),m);k.build('bk');a,e=math.radians(az),math.radians(el);s=V((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)));P=person('ns');eye=V((0,-.10,1.605));c=eye+s*1.6;R=s.to_track_quat('Z','Y')
    u=R@V((0,1,0))
    for sg in(1,-1):
        o=B.mesh('shut',[(-4,0,0),(4,0,0),(4,5,0),(-4,5,0)],[(0,1,2,3)],M.wood());o.rotation_mode='QUATERNION';o.rotation_quaternion=R;o.visible_camera=False
        if sg<0:o.rotation_quaternion=R@Quaternion((0,0,1),math.pi)
        for i in range(1,n+1):g=.040+.40*(1-S01((i-2)/9));key(o,i,loc=c+u*sg*g)
    for sg in(-1,1):o=B.mesh('side',[(0,-6,0),(5,-6,0),(5,6,0),(0,6,0)] if sg>0 else [(-5,-6,0),(0,-6,0),(0,6,0),(-5,6,0)],[(0,1,2,3)],M.wood());o.rotation_mode='QUATERNION';o.rotation_quaternion=R;o.location=c+(R@V((1,0,0)))*sg*.75+s*.05;o.visible_camera=False
    act(P,1,n,lambda p,i,m_,t:(p.set('hips',Rz(-4)),p.set('chest',Rx(1.5*math.sin(i*.5))),p.set('head',Rz(3),Rx(-1)),p.face(.9 if n-11<i<n-7 else -.25,-14+30*S01((i-9)/6),0,1.5,8)),.25);expr(P,[(1,1.),(n,1.1)],'worry');go(46,n,(0,(-.08,-1.45,1.62),(0,0,1.58)),(1,(-.03,-1.15,1.64),(0,0,1.60)))
# ================= the way back, and the count =================
def snowfall(n,cx,cy,k=420,seed=2):
    rg=np.random.default_rng(seed);v,f=B.ball(0,0,0,.008,n=6,m=4);v=np.array(v);f=np.array([q for q in f]);T_=n/24;P_=np.stack([rg.uniform(-3,5,k)+cx,rg.uniform(-2.6,7,k)+cy,rg.uniform(0,5.6,k)],1);sz=rg.uniform(.5,1.4,k);W=(P_[:,None]+v[None]*sz[:,None,None]).reshape(-1,3);F_=(np.arange(k)[:,None,None]*len(v)+f[None]).reshape(-1,4);o=M.fastmesh('snow',W,F_,PL('snowf','#ffffff',.9,emit=.5),False);o.visible_shadow=False;key(o,1,loc=(0,0,1.2));key(o,n+1,loc=(-2.6*T_*.8,-.3,1.2-1.5*T_*.8));D.linear(o)
def s25(n):
    world(n,dict(az=214,elev=36,fill=.60,rot=.9),snow=1.,clear=((0,1,1.6),),seed=5);st=B.stones(5,8,B.ground('cst',('#5d4636','#8a6a50','#b8967a'),2.,.6,.03),.5);r=random.Random(3)
    for j in range(26):q=inst(st[j%5],(-1.75+r.uniform(-.5,.5)*(1-j/30),3.6+r.uniform(-.4,.4)*(1-j/30),.10+j*.045),r.uniform(0,360),r.uniform(.30,.62)*(1-j/45))
    B.mesh('pol',*B.tube((-1.75,3.6,.5),(-1.75,3.6,3.0),.035,n=8),M.wood());M.I.flags((-1.75,3.6,2.9),(4.5,7.5,2.2),16,.7,.34,n,3);P=person('ns');ho=carry(P,n,spin=.9);walk(P,n,[(.12,3.1,0),(.05,.65,0)],lambda p,i:(ho(p,i),p.add('spine',Rx(5)),p.set('neck',Rx(4)),p.set('head',Rx(2),Rz(3*math.sin(i*.1))),p.face(.15,0,-2+4*S01((i-30)/12),count(i,4),2)));expr(P,[(1,.1),(int(n*.5),.2),(n,.75)]);snowfall(n,0,1)
    go(34,n,(0,(-.42,1.02,1.42),(.10,3.1,1.40)),(1,(-.32,-1.20,1.46),(.04,.65,1.42)))
def s26(n):
    M.day(az=215,elev=44,fill=.62,rot=.4);s_=Sh('sea');p=s_.pos();q=s_.noise(p,.9,6,.6);s_.set(Base_Color=s_.ramp(q,(.35,'#1c4a6e'),(.65,'#2d688f')),Roughness=.75);B.mesh('sea',[(-3000,-40,0),(3000,-40,0),(3000,6000,0),(-3000,6000,0)],[(0,1,2,3)],s_.done());o=M.india(.10);a,b=V((*M.mpt(77.2,28.6),.10)),V((*M.mpt(80.2,13.1),.10));z=.10;P=person('ns');P.root.scale=(.85,)*3;pa=[(a.x+.10,a.y-.05,z),(b.x-.26,b.y+.22,z)];ho=carry(P,n);walk(P,n,pa,lambda p,i:(ho(p,i),p.set('neck',Rx(4)),p.face(0,0,0,count(i),4)));expr(P,[(1,.4),(n,.8)])
    d=(V(pa[1])-V(pa[0]));L=d.length;d.normalize();yaw=math.atan2(d.y,d.x)-math.pi/2;sd=V((-d.y,d.x,0));fp=B._hide(M.footprint('fpp',PL('fpr','#a01f14',.8)));NN=round(L/P.step)
    for k in range(0,NN*2):
        s=1 if k%2 else -1;q=V(pa[0])+d*(k*P.step*.5)+sd*s*-.05;w=B.link(bpy.data.objects.new('fp',fp.data));w.location=(q.x,q.y,z+.006);w.rotation_euler=(0,0,yaw);f=int((k*.5+.72)/NN*n)+1;key(w,1,sc=.001);key(w,f,sc=.001);key(w,f+3,sc=.95)
    for q in(a,b):g=M.pin('#c8261a',.55,.095);g.location=q+V((-.12 if q is a else -.03,.03,0))
    go(30,n,(0,(-.10,-6.0,4.7),(-.16,-.10,.25)),(1,(-.35,-5.6,2.5),(-.58,-1.6,.72)))
def slips(n,z,k,seed=2,box=(-.55,.55,-.34,.12)):
    r=random.Random(seed);S_=[]
    for j in range(k):o=M.sheet(.085,.26 if j%3 else .20,11,j+3,'sl%d'%j,th=.0028);o.location=(r.uniform(box[0],box[1]),r.uniform(box[2],box[3]),z+.0014*j);o.rotation_euler=(0,0,r.uniform(-.9,.9));S_.append(o)
    return S_
def s27(n):
    office(n,win_=-1.35);t=M.table(1.55,.80);t.location=(0,-.05,0);z=.785;slips(n,z,13,box=(-.60,.55,-.30,.10));P=[None]
    def ns(p,i,L):k=S01((i-8)/9);lean(p,17-11*k);q=L((-.40,.14,z+.03));(palm(p,'R',q,(.3,-1,0),False,.3),palm(p,'L',L((-.16,.16,z+.03)),(-.3,-1,0),False,.3)) if k<=0 else (fist(p,'R',q.lerp(chest(p,-.035,-.29,-.10),k),.3+.45*k,(.2,-.3,1),(.8,-.55,0)),fist(p,'L',L((-.16,.16,z+.05)).lerp(chest(p,.045,-.32,-.13),k),.3+.45*k,(-.2,-.3,1),(-.8,-.55,0)));p.look(L((-.1,-.2,.9)).lerp(L((.45,.10,1.62)),S01((i-6)/8)),.15+.55*k);p.face(0,4*k,-13+14*k,0,5*k)
    def sa(p,i,L):lean(p,4);g=V((.0,-.36,1.13));sh.location;[Q_ for Q_ in()];
    e_=man('ns',-.40,.50,0,24,n,ns);expr(e_,[(1,.2),(n,.95)],'worry');O=person('sahib');O.root.location=(.45,.62,0);O.root.rotation_euler.z=math.radians(-22);sh=give(O,M.sheet(.10,.26,11,21,'rd',th=.003))
    def so(p,i,m,t):
        c=V((-.02,-.36,1.14+.01*math.sin(i*.2)))
        for S_,x in H.SD:Q=p.handq(S_,V((-x*.1,.35,1)),V((-x*.95,-.35,.1)));p.arm(S_,p.gripwr(S_,c+V((x*.065,.012,-.05)),Q),Q,V((x*.8,.3,-.9)));p.curl(S_,.62,thumb=.4)
        put(O,sh,i,c,(1.05,0,0));p.set('neck',Rx(13));p.set('head',Rx(10),Rz(4*math.sin(i*.1)));p.face(.2,0,-10,0,-2)
    act(O,1,n,so,.3);expr(O,[(1,.6)],'stern');go(35,n,(0,(.05,-1.85,1.86),(0,.35,1.20)),(1,(-.03,-1.75,1.80),(-.03,.35,1.22)))
def s28(n):
    office(n,win_=-1.35);t=M.table(1.55,.80);t.location=(0,-.05,0);z=.785;slips(n,z,7,4,(-.62,-.20,-.30,.02));k=K();lt=PL('leath','#5e2018',.6,bump=.3,scale=40);w,d=.26,.36;k.add(B.box(w/2,0,0,w+.02,d+.02,.012),lt);k.add(B.box(w/2,0,.012,w,d,.045),M.paperm());b=k.build('bookb');bx=V((.10,-.06,z));b.location=bx;pg=M.sheet(w*.96,d*.96,13,9,'pgt',th=.0035);pg.location=bx+V((w/2,0,.0575));c=B.mesh('cover',*B.box(w/2,0,0,w+.02,d+.02,.012),lt);bn=B.mesh('band',*B.box(w/2,0,.012,w-.05,.012,.003),M.brass());bn.parent=c;bn2=B.mesh('band2',*B.box(w/2,-.13,.012,w-.05,.006,.003),M.brass());bn2.parent=c;f0,f1=at('s28',60.95),at('s28',61.9);A=lambda i:math.radians(-172+172*S01((i-f0)/(f1-f0))**1.2)
    for i in range(1,n+1):key(c,i,loc=bx+V((0,0,.060)),rot=(0,A(i),0))
    def cl(p,i,L):lean(p,23,.02,.02);a=A(i+1);e=bx+V((0,0,.066))+V((math.cos(a)*(w*.92),.05,-math.sin(a)*(w*.92)));k=S01((i-f0+6)/6);palm(p,'R',L(V((.05,.14,z+.03))).lerp(L(e+V((0,0,.02))),k),(-.25 if a<-1.5 else -.15,-1,-.1));palm(p,'L',L((.52,.10,z+.03)),(0,-1,-.1));p.look(L(bx+V((.1,-.1,0))),.35);p.face(0,0,-13,0,0)
    def ns(p,i,L):lean(p,17);k=S01((i-f1-3)/10);p.hang('R');palm(p,'L',L((-.30,.14,z+.03)),(.1,-1,-.05));p.look(L(bx+V((.05,-.25,.10))).lerp(L((-.50,-.55,z)),k),.25);p.face(.12*k,0,-13,0,7*(1-k));p.add('chest',Rx(2.5*k))
    expr(man('ns',-.38,.50,0,22,n,ns),[(1,.5),(f1,.8),(n,1.2)],'worry');man('clerk',.36,.50,0,-16,n,cl);go(34,n,(0,(.05,-1.90,1.86),(.0,.35,1.18)),(1,(.02,-1.72,1.80),(.03,.35,1.20)))
def s29(n):
    office(n);t=M.table(1.5,.92);t.location=(0,-.05,0);z=.785;m=M.mapsheet(1.40,.82);m.location=(0,-.08,z);a=M.pin();a.scale=(1.35,)*3;a.location=(-.028,-.02,z+.005);g=M.pin('#f0b02a');g.scale=(1.35,)*3;f=at('s29',64.35);ri=B.mesh('ring',*D.torus(1.,.045,44,6),glowm('goldr2'),True);ri.visible_shadow=False;[key(ri,i,loc=(-.005,-.0,z+.012),sc=s) for i,s in((1,.0001),(f,.0001),(f+7,.12),(n,.15))]
    for i in range(1,n+1):key(g,i,loc=(.022,.034,z+.005+.62*(1-min(1,max(0,(i-4)/(f-4)))**2.2)+.018*math.exp(-max(0,i-f)*.5)*abs(math.sin(max(0,i-f)*1.1))))
    def fn(p,i,L):lean(p,30,.03,.05);[palm(p,S_,L((x*.44,.22,z+.022)),(-x*.15,-1,-.05)) for S_,x in H.SD];p.look(L((0,-.75,z+.15+.5*(1-S01((i-4)/(f-4))))),.42);p.face(-.15,0,-14,2*(i<f),8)
    P=man('ns',.0,.60,0,0,n,fn);expr(P,[(1,.9),(f+2,.9),(n,.2)],'worry');expr(P,[(1,0),(f+3,0),(n,.9)]);go(36,n,(0,(.05,-1.65,1.80),(0,.18,1.10)),(1,(.0,-1.28,1.70),(0,.16,1.07)))
def s30(n):
    world(n,dict(az=214,elev=40,fill=.6,rot=.1),clear=((0,2,2.),));M.city(30,470,-2);P=person('ns');pa=[(.42,3.9,0),(.10,.45,0)];ho=carry(P,n,wh=False);walk(P,n,pa,lambda p,i:(ho(p,i),p.hang('R',8,2-16*math.cos(i*.27),18),p.set('neck',Rz(-4),Rx(2)),p.face(0,0,0,0,4)));expr(P,[(1,.5),(n,1.)]);prints(P,n,pa)
    a=M.pin('#c8261a',1.75,.17);a.location=(-.25,4.5,0);b=M.pin('#f0b02a',1.45,.14);b.location=(-.80,.62,0);g=M.glow('ns','#ff7a00',1.2);l=M.lineobj((-.28,4.4,.04),(-.77,.75,.04),.022,g);keyval(g,'front',[(1,0),(int(n*.65),l['len']),(n+1,l['len'])]);go(32,n,(0,(-.15,1.15,1.58),(.08,4.0,1.40)),(1,(-.42,-1.95,1.56),(-.24,.45,1.32)))
def s31(n):
    world(n,dict(az=214,elev=40,fill=.6,rot=.7),clear=((0,0,2.),));M.city(150,520,-2,.9);k=K();w=PL('polew','#f6efdf',.8);k.add(B.box(.52,.10,0,.13,.05,2.75),w)
    for i in range(27):k.add(B.box(.52-.03*(i%5>0)-.0,.07,.06+i*.1,.07 if i%5 else .13,.012,.012),PL('tick2','#20140e',.6))
    k.build('gauge');go_=glowm('goldb');rd=PL('redb','#d3201a',.5,emit=.5);g=B.join_mesh('gm',[B.box(.52,.06,2.42,.52,.06,.035),B.tube((.26,.06,2.437),(.14,.06,2.437),.07,.001,12)],go_);r_=B.join_mesh('rm',[B.box(.52,.06,0,.52,.06,.035),B.tube((.26,.06,.017),(.14,.06,.017),.07,.001,12)],rd);f=int(n*.55);[key(r_,i,loc=(0,0,.9+1.27*S01((i-2)/(f-2)))) for i in range(1,n+1)]
    def fn(p,i,L):z=.9+1.27*S01((i-2)/(f-2));k=S01((i-f-3)/6);p.look(L((.45,-.75,z+.1)).lerp(L((.45,-.75,2.25)),k),.62);p.face(0,0,2,0,8*k);grip(p,'L',L((.44,.05,1.12)),.6,(0,0,1),(.5,-.8,0));p.hang('R')
    P=man('ns',.02,.22,0,6,n,fn);expr(P,[(1,.2),(f,.3),(n,.9)],'worry');go(33,n,(0,(.10,-2.75,1.55),(.18,0,1.55)),(1,(.14,-2.45,1.60),(.20,0,1.62)))
def s32(n):
    world(n,dict(az=218,elev=36,fill=.62,rot=.7),clear=((0,0,2.),));P=person('ns');a,ca=M.thermo(.145,.0095);b,cb=M.thermo(.145,.0095);[o.__setattr__('hide_render',True) for o in b.children if o.name.startswith(('tbulb','tcol'))];give(P,a);give(P,b);ca.scale.z=.55;k=K();r=random.Random(1)
    for j in range(7):x,y=r.uniform(-.02,.02),r.uniform(-.02,.02);k.add(([(x,y,0),(x+.011,y+.003,.002),(x+.004,y+.012,.003)],[(0,1,2)]),PL('shard','#eaf6f8',.05,emit=.2))
    sh=give(P,k.build('shards'))
    def fn(p,i,m,t):
        k=S01((i-2)/12);c=V((0,-.35,1.20+.05*k));br=S01((i-14)/10)
        for S_,x in H.SD:Q=p.handq(S_,V((-x*.10,-1.,.12)),V((-x*.92,-.10,-.30)));Q=p.handq(S_,V((x*.15,-1.,.1)),V((-x*1.,-.15,-.18)));p.arm(S_,p.gripwr(S_,c+V((x*.085,.01,-.035)),Q),Q,V((x*.8,.3,-.9)));p.curl(S_,.32,thumb=.25,spread=2)
        put(P,a,i,c+V((-.160-.012*br,-.025,-.002)),(0,math.radians(84),0));put(P,b,i,c+V((.008+.018*br,-.025,.012)),(0,math.radians(97),.25*br));put(P,sh,i,c+V((0,-.03,-.014)))
        u=S01((i-n*.52)/8);p.set('neck',Rx(15-13*u));p.set('head',Rx(12-10*u),Rz(-9*u),Ry(8*u));p.face(0,0,-11+13*u,2*u,9*u)
    act(P,1,n,fn,.3);expr(P,[(1,.5),(int(n*.5),.7),(n,1.1)],'worry');go(43,n,(0,(-.05,-1.62,1.62),(0,-.05,1.44)),(1,(.0,-1.45,1.60),(0,-.05,1.46)))
# ================= the blank, and the name =================
ink_=lambda:M.ink()
def rpage(w=.46,h_=.66,line=True):
    """a printed page: rules of made-up marks, and one line that is only a stroke"""
    pg=M.sheet(w,h_,17,31,'rep',skip=(0,1,2,3,4,5),mat=M.paperm('prn',('#e2d3ac','#f2e7c8','#fbf5e2')),th=.006*w/.46);k=K();[k.add(B.box(x*w,h_*.40,.0012,q*w,.016*w/.46,.0008),ink_()) for x,q in((-.22,.16),(-.02,.18),(.20,.20))];t=k.build('hd');t.location=(0,0,0);t.parent=pg;return pg
def s33(n):
    office(n,win_=-1.35);e,pl,bz=M.press();e.location=(.12,.25,0);pg=rpage(.46,.66);pg.location=(.12,.06,bz+.012);f1,f2=int(n*.24),int(n*.42);zz=lambda i:.008+.42*(1-S01((i-1)/(f1-1))**1.4) if i<=f1 else .008+.50*S01((i-f2)/9)
    for i in range(1,n+1):key(pl,i,loc=(0,-.18,bz+zz(i)+.004))
    for o in [pg]+list(pg.children):o.hide_render=True;o.keyframe_insert('hide_render',frame=1);o.hide_render=False;o.keyframe_insert('hide_render',frame=f1)
    bl=M.sheet(.46,.66,0,1,'blank',mat=pg.data.materials[0]);bl.location=(.12,.06,bz+.0105)
    ha=B.mesh('bar',*B.tube((0,0,0),(-.62,-.05,.0),.022,.028,12),M.wood('barw','#8a5a34'),True);A=lambda i:zz(i)
    hp=lambda i:V((.12,.17,bz+zz(i)+.23))
    for i in range(1,n+1):key(ha,i,loc=hp(i),rot=(0,0,.35-.9*(1-min(1,zz(i)/.42))))
    def cl(p,i,L):
        lean(p,9);a=.35-.9*(1-min(1,zz(i+1)/.42));g=hp(i+1)+V((-.55*math.cos(a),-.55*math.sin(a)-.04,0));fist(p,'L',L(g),.9,(.8,-.3,.1),(-.1,-.9,-.3),(1,.3,-.4));p.hang('R');p.look(L((.12,-.1,bz+.1)),.75);p.face(0,0,-4,0,2)
    man('clerk',-.62,.40,0,34,n,cl);go(33,n,(0,(.02,-2.10,1.92),(-.05,.10,1.18)),(.45,(.05,-1.85,1.95),(-.02,.10,1.14)),(1,(.12,-1.05,1.98),(.11,.02,1.0)))
def s34(n):
    office(n,win_=-1.45);W_,Hh=.62,.88;pg=rpage(W_,Hh);pg.rotation_euler=(math.pi/2,0,0);pg.location=(-.30,.70,1.50);bd=B.mesh('bd',*B.box(-.30,.735,1.50-Hh/2-.04,W_+.08,.05,Hh+.08),M.wood());f=at('s34',77.30);bm=PL('blk','#120b08',.8);yl=1.50+Hh*(.40-.8*4/16)
    ln=B.mesh('ln',*B.box(.5,0,-.007,1,.004,.014),bm);ln.location=(-.30-.20,.697,yl);key(ln,1,sc=(.0001,1,1));key(ln,f,sc=(.0001,1,1));key(ln,f+9,sc=(.40,1,1))
    def fn(p,i,L):k=S01((i-3)/(f-3));q=V((-.04,.60,yl+.10-.10*S01((i-3)/10)-.05));u=S01((i-f-9)/9);x=L(q);Q=p.handq('R',V((.25,-.25,1)),V((-.9,-.25,.12)));p.arm('R',p.gripwr('R',x+V((.03,-.03,-.05*u-.02)),Q),Q,V((-.7,.4,-1.)));p.curl('R',.85,idx=.04,thumb=.6);p.hang('L');p.look(L((-.36,.55,yl)).lerp(L((-.10,-1.2,1.35)),u*.75),.85);p.face(-.05+.25*u,0,-1-5*u,0,6*(1-u))
    P=man('ns',.34,.42,0,-20,n,fn);expr(P,[(1,.1),(f,.3),(n,1.15)],'worry');go(35,n,(0,(.02,-1.70,1.62),(-.04,.5,1.52)),(1,(-.06,-1.42,1.64),(-.05,.5,1.56)))
def s35(n):
    office(n,win_=-1.30);f=at('s35',80.45);k=K();lt=PL('casel','#7a1f1a',.6);cs=.085;k.add(B.box(0,0,0,cs*2,cs*2,.028),lt);k.add(B.box(0,0,.026,cs*1.84,cs*1.84,.004),PL('velv','#26345e',.95));c=k.build('case');c.scale=(1.35,)*3;l=K();l.add(B.box(0,-cs,0,cs*2,cs*2,.020),lt);l.add(B.box(0,-cs,-.003,cs*1.84,cs*1.84,.004),PL('velv','#26345e',.95));l=l.build('caselid');l.parent=c;l.location=(0,cs,.029);me=M.medal(.050,1.25);me.parent=c;me.location=(0,0,.036);A=person('sahib');A.root.location=(.40,.46,0);A.root.rotation_euler.z=math.radians(-40);give(A,c)
    [key(l,i,rot=(math.radians(-100*S01((i-4)/11)),0,0)) for i in range(1,n+1)]
    def so(p,i,m,t):
        k=S01((i-1)/14);g=V((.02,-.34-.10*k,1.13+.03*k))
        for S_,x in H.SD:palm(p,S_,g+V((x*.075,.02,-.022)),(-x*.25,-1,.05),True,.25)
        put(A,c,i,g+V((0,0,.012)),(.50,0,math.radians(14)));p.set('neck',Rx(5));p.set('head',Rx(3));p.face(0,0,-4,0,3)
    act(A,1,n,so,.3);expr(A,[(1,.5)])
    def ns(p,i,L):lean(p,5);u=S01((i-f+4)/9);both_=[palm(p,S_,L((.02+x*.0,.0,1.0)) if 0 else V((x*.17,-.27-.05*u,1.02+.06*u)),(-x*.4,-1,.1),True,.3) for S_,x in H.SD];p.look(L((.18,-.30,1.15)),.72);p.face(0,0,-2,3*u*(1-S01((i-f-12)/8)),9*u)
    P=man('ns',-.36,.40,0,30,n,ns);expr(P,[(1,.1),(f-3,.1),(f+10,1.1),(n,1.1)]);go(36,n,(0,(-.05,-1.80,1.80),(.0,.25,1.34)),(1,(.0,-1.55,1.80),(.02,.22,1.34)))
def proud(n):
    world(n,dict(az=222,elev=36,fill=.62,rot=.3),clear=((0,0,1.5),));P=person('ns');me=give(P,M.medal(.052,1.35));return P,me
def holdm(P,me,p,i,g,tip=0.):
    for S_,x in H.SD:Q=p.handq(S_,V((-x*.15,.30,1)),V((-x*.95,-.42,.05)));p.arm(S_,p.gripwr(S_,g+V((x*.082,.020,-.028)),Q),Q,V((x*.8,.3,-.9)));p.curl(S_,.55,thumb=.35)
    put(P,me,i,g,(math.pi/2-.20-tip,0,0))
def s36(n):
    office(n,win_=-1.30);t=M.table(1.5,.92);t.location=(0,-.05,0);z=.785;W_,Hh=.42,.58;pg=rpage(W_,Hh);pg.location=(0,-.06,z);yl=-.06+Hh*.2;B.mesh('ln',*B.box(0,yl,z+.001,.26,.009,.002),PL('blk','#120b08',.8));me=M.medal(.050,1.9);f=at('s36',82.55)
    w=lambda i:V((.0,yl,z+.008)).lerp(V((-.06,yl+.16,z+.24)),1-S01((i-2)/(f-2)))
    for i in range(1,n+1):k=S01((i-2)/(f-2));key(me,i,loc=w(i),rot=(.55*(1-k),-.25*(1-k),0))
    def fn(p,i,L):lean(p,29,.02,.05);k=S01((i-f-2)/8);q=w(i+1);fist(p,'R',L(q+V((-.090-.12*k,.035+.05*k,.055+.03*k))),.55-.25*k,(-.2,-.25,1),(.6,-.8,-.35),(-1,.4,-.2));palm(p,'L',L((.38,.16,z+.022)),(-.1,-1,-.05));p.look(L((0,-.75,z+.2)).lerp(L((0,-1.6,1.55)),k),.25);p.face(0,0,-16*(1-k)-3*k,0,4)
    P=man('ns',.0,.59,0,0,n,fn);expr(P,[(1,.5),(f,.6),(n,1.1)]);go(38,n,(0,(.06,-1.45,1.74),(0,.18,1.08)),(1,(.0,-1.32,1.72),(0,.18,1.12)))
def s37(n):
    P,me=proud(n);prints(P,n,[(0,.1,0),(0,-.001,0)],back=0) if 0 else None;pr=B._hide(M.footprint('fpp',printm()))
    for k in range(1,120):s=1 if k%2 else -1;y=k*.60;x=-.30*y**1.05+.9*math.sin(y*.10)+s*.075;w=B.link(bpy.data.objects.new('fp',pr.data));w.location=(x,y,h(x,y)+.012);w.visible_shadow=False;w.scale=(1.25,)*3
    def fn(p,i,m,t):k=S01((i-2)/12);holdm(P,me,p,i,V((0,-.31,1.235)),.10*math.sin(i*.1));p.set('neck',Rx(8-9*k));p.set('head',Rx(5-7*k),Rz(5*math.sin(i*.05)));p.set('chest',Rx(-3*k));p.face(0,0,-7*(1-k)+1,0,7*k)
    act(P,1,n,fn,.5);expr(P,[(1,.6),(14,1.1),(n,1.2)]);go(38,n,(0,(-.12,-1.55,1.50),(0,0,1.50)),(1,(.02,-1.80,1.62),(-.10,0,1.46)))
if __name__=='__main__':
    a=B.args();mode=a[0]
    for s in a[1:]:
        s,_,fx=s.partition('@')
        t=time.time();B.reset(3);M._MT_=None;n=N(s)
        try:
            globals()[s](n);D.air();B.setup((8 if mode=='draft' else 20) if mode!='film' else 12,blur=mode=='film')
            if mode!='film':
                for i,k in ([(x,int(x)) for x in fx.split(',')] if fx else [(0,max(1,int(n*.12))),(1,int(n*.92))]):t1=time.time();B.still(f'n-{s}-{i}' if not fx else f'nm-{s}-{i}',k,30 if mode=='draft' else 45);print('FRAME',s,k,'of',n,round(time.time()-t1,1),'s',flush=True)
            else:B.film(DIR+'/'+s,1,n)
            print('SHOT',s,n,'frames',round(time.time()-t,1),'s',flush=True)
        except Exception as e:
            import traceback;traceback.print_exc();print('FAILED',s,e,flush=True)
