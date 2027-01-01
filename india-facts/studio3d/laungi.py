"""Laungi Bhuiyan's channel, Gaya district, Bihar: every model for the film. 1 unit = 1 m, z up, cameras look to +y.
Colour world: dry red-ochre earth and thorn green under a pale dusty sky; it turns to bright water blue and paddy green when the water comes.
Artist's guesses, not in the research: his face (invented, nobody's likeness), clothes, houses, goats, the shape of the land. The channel is 1.3 m wide and 0.9 m deep (reports: 4 to 5 ft by 3 ft).
कुदाल is the Bihar digging hoe: a broad blade set across the end of a wooden shaft."""
import sys,os,math,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,dholavira as D,icestupa as I,imambara as Im,nainsingh as M,people as H
from lib import V
from mathutils import Matrix,Quaternion
from people import A3,Op,cap as Cp,ell
from dholavira import K,Sh,N,keyval,fastmesh,gridf,fb,sweep,smooth,ribbon,TAU,key,act,lean,reach,local,kneel,squat,Rx,Ry,Rz,S01,run
from nainsingh import man,walk,give,put,chest,fist,grip,palm,expr,person,inst,empty
PL=B.plain
S=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
EARTH=('#6f4529','#a9744a','#d6ab78')
BLUE=('#0c5580','#2a92bf','#f0faff')
# =====================================================================  people (added to the shared table of looks at run time)
SK=('#8a5a3c','#7d4e33','#94633f','#6f4530')
_lb=dict(outfit='mirzai',robe='#d9ccb0',trim='#a8977a',dhoti='#c9b690',belt='#58753f',turban='#5c7c42',turban_size=.97,skin=SK[0],shawl=None,border=None,moustache='big',beard=None,build=.95,height=.95,face=4,sl=.12,hem=.30)
_w=lambda r,t,d,b,tb,k,**o:('worker',dict(dict(outfit='mirzai',robe=r,trim=t,dhoti=d,belt=b,turban=tb,skin=SK[k],shawl=None,border=None,moustache='thin',stubble=.15,beard=None),**o))
_s=lambda c,t,k,**o:('visitor_woman',dict(dict(outfit='kurta',robe=c,trim=t,pants=c,scarf=c,skin=SK[k],shoe='#5a3a26',hem=.07,height=.92),**o))
M.LOOKS.update(
 lb1=('worker',dict(_lb,hair='#15110f',stubble=.18)),                                             # younger
 lb2=('worker',dict(_lb,hair='#7d766d',browc='#5c554d',stubble=.12)),                              # middle
 lb3=('worker',dict(_lb,hair='#efe9de',browc='#dcd5c8',beardc='#f2ede3',beard='full',stubble=.02,open=.88,build=.93,height=.935)),  # 70 and after
 son=_w('#c98a35','#8a5a20','#4a5a72','#4a5a72',None,2,face=7,height=.97),
 son2=_w('#c98a35','#8a5a20','#4a5a72','#4a5a72',None,2,face=7,height=.97,moustache='big',hair='#2c2622'),
 wife=_s('#9a2f3c','#dba83e',2,face=3),
 n1=_w('#3f7a78','#e6d9b8','#e2d3b0','#b0532e','#c9672e',1,face=1,moustache='big'),
 n2=_w('#b0552f','#efe0bd','#dccaa2','#3f6a72','#e0cd9c',3,face=2,build=1.05,belly=.3),
 n3=_s('#a03a62','#e0b25a',1,face=5),
 n4=_w('#e3d4b0','#7a3a26','#c9b688','#7a3a26','#8c3440',0,face=9,moustache=None),
 head=('visitor_man',dict(outfit='kurta',robe='#f0e6cd',trim='#c9b48a',pants='#a8936e',scarf='#2f6f78',turban='#e9d6a0',turban2='#a8432f',skin=SK[2],shoe='#4a2f1e',hair='#8c857b',browc='#6a635a',moustache='big',beard=None,stubble=.1,face=11,build=1.06)),
 boy=('visitor_man',dict(shirt='#9cc4dc',shirt2='#f2f4f2',stripe=False,jeans='#26365c',shoes='#3a2a22',bag='#c4472e',beard=None,moustache=None,stubble=0,skin=SK[2],height=.70,hs=1.34,build=.93,browc='#15100e',face=6)),
 y1=('visitor_man',dict(shirt='#d9b13c',shirt2='#f4ecd8',stripe=False,jeans='#3c4660',shoes='#4a2f1e',bag='#7a3a26',moustache='thin',beard=None,stubble=.1,skin=SK[1],face=8)),
 y2=('visitor_man',dict(shirt='#5a9a8a',shirt2='#f4ecd8',stripe=False,jeans='#5a4a3a',shoes='#3a3a3e',bag='#36526a',moustache=None,beard=None,stubble=.15,skin=SK[0],face=10,height=.98)),
 y3=('visitor_man',dict(shirt='#c25a3a',shirt2='#f4ecd8',stripe=True,jeans='#39404a',shoes='#4a2f1e',bag='#8a7a3a',moustache='thin',beard=None,stubble=.1,skin=SK[3],face=12,height=1.0)))
M.SEED.update(lb1=4,lb2=4,lb3=4,son=3,son2=3,wife=2,n1=1,n2=2,n3=4,n4=5,head=3,boy=6,y1=1,y2=2,y3=3)
def tq(z,x):
    """rotation that lays an object's z along z and its x near x"""
    z=V(z).normalized();x=V(x);x=(x-z*x.dot(z)).normalized();return Matrix((x,z.cross(x),z)).transposed().to_quaternion()
# =====================================================================  the kudal
def _bladem():
    if 'kblade' in B._M:return B._M['kblade']
    s=Sh('kblade');e=s.attr('edge');p=s.node('ShaderNodeTexCoord').outputs['Object'];n=s.noise(p,28,5,.6);s.set(Base_Color=s.mix((e+(n-.5)*.35).ss(.80,.96),s.ramp(n,(.35,'#4a4644'),(.65,'#7c7672')),'#c9d0d4'),Metallic=.75,Roughness=.36,Specular_IOR_Level=.6);s.bump(n,.25,.002);return s.done()
def kudalmesh(wear=0.):
    """shaft along z (the hand holds z=0, the lower end is at -.42), blade across the end towards +x. wear 0 new .. 1 worn short and round"""
    nm='kudal%.2f'%wear
    if nm in bpy.data.meshes:return bpy.data.meshes[nm]
    k=K();wd=PL('kshaft',('#a8703c' if wear<.5 else '#8a5c38'),.55,bump=.35,scale=26);k.add(B.lathe(0,0,[(.014,-.42),(.018,-.41),(.0165,-.36),(.0160,0),(.0165,.40),(.0185,.57),(.0185,.665),(.013,.675)],14),wd);bl=_bladem();k.add(B.lathe(0,0,[(.020,.570),(.029,.574),(.030,.634),(.020,.638)],18),bl)
    L=.255*(1-.40*wear);nx,ny=15,11;v=[];ed=[]
    for sd in(1,-1):
        for i in range(nx):
            t=i/(nx-1);w=.062+.050*S01(t*2.6)-.018*wear*S01((t-.55)/.45)
            for j in range(ny):
                q=j/(ny-1)*2-1;x=.018+L*t*(1-.16*wear*abs(q)**2.2*t);z=.606-.040*t*t+.010*q*q*(1-t)+sd*(.0045*(1-t)+.0008);v.append((x,q*w,z));ed.append(t)
    f=[];o=nx*ny
    for i in range(nx-1):
        for j in range(ny-1):a=i*ny+j;f.append((a,a+ny,a+ny+1,a+1));f.append((o+a,o+a+1,o+a+ny+1,o+a+ny))
    for i in range(nx-1):
        for j in(0,ny-1):a=i*ny+j;f.append((a,a+ny,o+a+ny,o+a) if j==0 else (a,o+a,o+a+ny,a+ny))
    for j in range(ny-1):a=(nx-1)*ny+j;f.append((a,o+a,o+a+1,a+1))
    n0=k.n;k.add((v,f),bl);ob=k.build(nm,True);at=ob.data.attributes.new('edge','FLOAT','POINT');at.data.foreach_set('value',np.array([0.]*n0+ed,np.float32));ob.data.set_sharp_from_angle(angle=.7);me=ob.data;me.name=nm;bpy.data.objects.remove(ob);return me
def kudal(P=None,wear=0.):
    o=B.link(bpy.data.objects.new('kudal',kudalmesh(wear)))
    if P:give(P,o);o.scale=(P.h,)*3
    return o
def dig(P,f0,f1,work,every=40,wear=.3):
    """the shared two-hand blow, with the kudal in place of the pick"""
    H.tool(P,'pick','R');P.tools['pick'].data=kudalmesh(wear);return H.dig(P,f0,f1,work,every)
SH_=V((-.142,.030,.292))                                   # where the shaft lies on the shoulder, in chest space
def shoulder(P,wear=0.):
    """the kudal over his right shoulder; returns hands(p,i)"""
    o=kudal(P,wear)
    def hands(p,i,gx=-.150,gy=-.265,gz=.035):
        g=chest(p,gx,gy,gz);s=chest(p,*SH_);Q=p.g('chest')[0];d=(s-g).normalized();fist(p,'R',g,.9,tuple(d),tuple(Q@V((.85,-.45,.1))),(-1,.25,-.75));put(P,o,i,g+d*.34,tq(d,Q@V((-.25,.35,-1))))
    hands.o=o;return hands
# =====================================================================  sky and light
def _sky(fill,cl,amb,air,cloud=.4,rot=0.,sc=1.5,dens=(.54,.72),cc=('#ffffff','#e6dcc8')):
    D.AIR.update(**air);q=D._world(fill);z=q.z;c=q.ramp(z,*cl);d=z.max(.03)+.14;u,v=q.x/d,q.y/d;n=q.noise(q.vec(u*.8+rot,v*.5,2.7),sc,9,.6,.3);m=n.ss(*dens)*cloud*z.ss(.02,.14);c=q.mix(m,c,q.mix(n.ss(.60,.80),cc[0],cc[1]));D._wset(q,c,amb)
def dry(elev=46,az=215,strength=5.0,fill=.62,rot=0.,col=(1,.91,.76),D_=1500):
    """hot dry season: pale dusty sky"""
    _sky(fill,((0.,'#f1e2c2'),(.10,'#ead9b8'),(.34,'#c6cfc0'),(.80,'#8fb4ba')),(.76,.71,.62,1),dict(D=D_,col='#ead8b4',e=.95),.35,rot,1.3);return D.sun(elev,az,strength,col)
def even(az=232,elev=20,strength=4.6,fill=.62,rot=.4,D_=900):
    """low warm light at the end of the day"""
    _sky(fill,((0.,'#ffd59a'),(.10,'#f6bd84'),(.34,'#e2b48a'),(.80,'#93a0a6')),(.80,.68,.62,1),dict(D=D_,col='#f0be88',e=.9),.45,rot,1.4,cc=('#ffe9c4','#e79c70'));return D.sun(elev,az,strength,(1,.76,.50))
def wet(elev=50,az=215,strength=5.2,fill=.62,rot=.2,D_=3500):
    """after the rain: washed blue, white clouds"""
    _sky(fill,((0.,'#dff1f3'),(.10,'#bfe2ee'),(.34,'#69b4dc'),(.80,'#2277b8')),(.68,.74,.78,1),dict(D=D_,col='#cfe6e8',e=.95),.85,rot,1.2,(.50,.64),('#ffffff','#cfdde6'));return D.sun(elev,az,strength,(1,.95,.84))
def rainy(n,elev=52,az=215,strength=1.9,fill=.95,D_=420,seed=0.):
    """monsoon: grey-green cloud"""
    D.AIR.update(D=D_,col='#a3b3aa',e=.72);q=D._world(fill);z=q.z;d=z.max(.02)+.16;u,v=q.x/d,q.y/d;a=q.noise(q.vec(u*.6+seed,v*.6,1.),1.3,9,.6,.35);b=q.noise(q.vec(u*1.6,v*1.5,3.+seed),1.6,8,.62,.6);c=q.ramp(a*.66+b*.34,(.32,'#4a5a5a'),(.44,'#6c7d7a'),(.55,'#96a69f'),(.68,'#c9d4c8'));c=q.mix(z.ss(.10,-.02)*.7,c,'#b4c2b6');D._wset(q,c,(.64,.70,.68,1));return D.sun(elev,az,strength,(.92,.97,.95),angle=8.)
def mist(D_=11.,az=150,elev=26):
    _sky(.95,((0.,'#e9e6da'),(.3,'#e4e4dc'),(.8,'#cdd6d4')),(.82,.80,.74,1),dict(D=D_,col='#e6e3d6',e=.93),0.);return D.sun(elev,az,2.6,(1,.93,.80),angle=6.)
# =====================================================================  land
_L={}
def h(x,y):return float(_L['f'](x,y))
def P3(x,y,dz=0.):return (x,y,h(x,y)+dz)
def earthm(name='earth',wetk=0.,green=0.,cols=EARTH):
    """red-ochre stony ground; 'wet' 0..1 darkens it, 'green' 0..1 lets young grass through"""
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();x,y,z=s.xyz(p);w=s.val('wet',wetk);gr=s.val('green',green);n=s.noise(p,.10,8,.62);f=s.noise(p,1.1,7,.66);g=s.noise(p,13,5,.68);k=s.noise(p,55,3,.6);nz=s.xyz(s.g.outputs['Normal'])[2]
    c=s.ramp(n*.30+f*.36+g*.24+k*.10,(.36,cols[0]),(.50,cols[1]),(.64,cols[2]))
    st=s.noise(s.vec(x*1.2,y*1.2,z*7.),1.6,7,.64);c=s.mix((1.-nz.ss(.55,.86))*.85,c,s.ramp(st*.6+g*.4,(.36,'#5c2a1a'),(.50,'#96502f'),(.60,'#c08455'),(.70,'#dcb184')))          # cut faces: layers with stones
    far=(n*.5+f*.5).ss(.44,.56);c=s.mix(far*nz.ss(.7,.9)*z.ss(-.45,-.12)*(gr*.85+.10),c,s.ramp(g*.6+f*.4,(.38,'#5d7a2c'),(.52,'#86a03e'),(.66,'#b3b85a')))
    dist=((x*x+y*y).sqrt()).ss(70.,220.);c=s.mix(dist*.80,c,s.ramp(n*.5+f*.3+g*.2,(.38,'#4c5a2c'),(.50,'#75783e'),(.62,'#a0824a')))
    c=s.mix(w*.62,c,s.mix(1.,c,'#6a4a3a','MULTIPLY'));s.set(Base_Color=c,Roughness=.95-.45*w if isinstance(w,float) else (w*-.5+.95),Specular_IOR_Level=.22);s.bump(f*.45+g*.5+k*.25,.85,.045);return s.done()
def setland(chan=None,w=1.3,d=.9,bank=.24,pond=None,hills=1.,tilt=0.,rough=1.,flat=None,fall_=0.,seed=0,rag=.05,pits=()):
    """makes the height function. chan(y)->x centre line of the channel, fall_ = metres it drops per metre towards the camera; pond=(cx,cy,rx,ry,depth)"""
    def f(x,y):
        x=np.asarray(x,float);y=np.asarray(y,float);r=np.hypot(x,y);z=rough*(.035*fb(x*.45,y*.45,o=4,s=9+seed)+S(r,8,40)*.35*fb(x*.05,y*.05,o=3,s=4+seed));z=z+tilt*y
        z=z+hills*S(y,60,420)*(10+62*np.maximum(0,fb(x*.0052,y*.0040,o=5,s=5+seed)+.32))+hills*S(np.abs(x),45,260)*22*np.maximum(0,fb(x*.009,y*.009,o=4,s=8+seed)+.35)
        if pond:
            cx,cy,rx,ry,dp=pond;q=np.hypot((x-cx)/rx,(y-cy)/ry)+.05*fb(x*.8,y*.8,o=3,s=6);z=z*S(q,1.,1.5)-dp*(1-S(q,.70,1.0))+.16*np.exp(-((q-1.10)/.09)**2)
        for cx,cy,rx,ry,dp in pits:z=z-dp*(1-S(np.hypot((x-cx)/rx,(y-cy)/ry)+.10*fb(x*1.1,y*1.1,o=3,s=16),.72,1.))
        if chan:
            q=np.abs(x-chan(y))+rag*fb(x*1.7,y*1.7,o=4,s=21);k=1-S(q,w/2-.02,w/2+.15);zf=-d+fall_*y+.03*fb(x*2.2,y*2.2,o=3,s=3);on=(1-S(y,55,75)) if not pond else S(np.hypot((x-pond[0])/pond[2],(y-pond[1])/pond[3]),.55,.8)*1.
            z=z+bank*np.exp(-((q-w/2-.48)/.26)**2)*(1+.6*fb(x*1.3,y*1.3,o=4,s=31))*on;z=z*(1-k*on)+np.minimum(z,zf)*k*on
        return z
    _L.update(f=f,chan=chan,w=w,pond=pond);return f
def land(near=(-8,8,-4,14),fine=.10,mat=None,mid=True):
    m=mat or earthm();f=_L['f'];lv=[(*near,fine)]
    if mid:lv+=[(-420,420,-90,660,4.),(-3200,3200,-300,2400,34.)]
    for i,(a,b,c,d,st) in enumerate(lv):
        nx,ny=int(round((b-a)/st))+1,int(round((d-c)/st))+1;X,Y=np.meshgrid(np.linspace(a,b,nx),np.linspace(c,d,ny));Z=f(X,Y)
        if i:q=lv[i-1];g=st*1.05;ins=(X>q[0]+g)&(X<q[1]-g)&(Y>q[2]+g)&(Y<q[3]-g);Z=np.where(ins,Z-(3.5 if st<9 else 26.),Z)
        o=fastmesh('land%d'%i,np.stack([X,Y,Z],-1).reshape(-1,3),gridf(nx,ny),m)
    return m
def leafcols(green=0):
    """thorn-forest greens; must run before the trees are made"""
    for i,c in enumerate((('#39491f','#66752f','#98984c'),('#425023','#737c36','#a59f55'),('#33451f','#5b6d2e','#8a9046'),('#4d5226','#837f3a','#b5a35c')) if not green else (('#1f4a1c','#3f7f2c','#7fb045'),('#285620','#4c8a30','#8cb84c'),('#1c4420','#397529','#74a840'),('#33601f','#5c9433','#9cc054'))):B.ground('leaf%d'%i,c,1.6,1.,.25)
def thorntrees(n=4,seed=4):
    """flat-topped thorn trees with fine leaves, 3 to 4.5 m"""
    r=random.Random(seed);out=[];bk=PL('acbark2','#6a4c38',.95,bump=.6,scale=9);lf=[PL('acl%d'%i,c,.8) for i,c in enumerate(('#6a7a35','#8b9447','#4f6129'))]
    for k in range(n):
        q=K();H_=r.uniform(3.0,4.4);tp=[];f=V((r.uniform(-.25,.25),r.uniform(-.25,.25),H_*.36));q.add(B.tube((0,0,-.2),tuple(f),.12,.085,7),bk)
        for i in range(7):
            a=i*TAU/7+r.uniform(-.3,.3);R_=r.uniform(.5,1.7);e=V((math.cos(a)*R_,math.sin(a)*R_,H_*r.uniform(.78,.98)));m=f.lerp(e,.5)+V((0,0,-.12));q.add(B.tube(tuple(f),tuple(m),.055,.035,5),bk);q.add(B.tube(tuple(m),tuple(e),.035,.010,4),bk);tp+=[e,e.lerp(m,.35)]
        P=[];F=[];M_=[]
        for i in range(2400):
            t=r.choice(tp);gs=lambda q:max(-1.7,min(1.7,r.gauss(0,1)))*q;p=V((t.x+gs(.40),t.y+gs(.40),t.z+gs(.12)));u=V((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.5,.5))).normalized()*.095;w=V((-u.y,u.x,r.uniform(-.04,.04)))*.5;q.add(([tuple(p-u),tuple(p+w),tuple(p+u),tuple(p-w)],[(0,1,2,3)]),lf[i%3])
        out.append(B._hide(q.build('thorntree%d'%k)))
    return out
def leaves(n=4,seed=5):
    """a square metre of fallen dry leaves"""
    r=random.Random(seed);ms=[PL('lvd%d'%i,c,.9) for i,c in enumerate(('#9a6a34','#7a4a26','#b98a48','#6f6a34'))];out=[]
    for k in range(n):
        q=K()
        for i in range(34):
            x,y=r.uniform(-.5,.5),r.uniform(-.5,.5);a=r.uniform(0,TAU);l=r.uniform(.025,.05);w=l*.45;z=r.uniform(.006,.022);dx,dy=math.cos(a),math.sin(a);t=r.uniform(-.02,.02);q.add(([(x-dx*l,y-dy*l,z+t),(x-dy*w,y+dx*w,z+.006),(x+dx*l,y+dy*l,z-t+.012),(x+dy*w,y-dx*w,z+.002)],[(0,1,2,3)]),ms[i%4])
        out.append(B._hide(q.build('leaves%d'%k)))
    return out
def ferns(n=4,seed=8,cols=('#6b7a30','#87903e','#566628')):
    """thorn bush: thin grey twigs, small leaves, long pale thorns"""
    r=random.Random(seed);tw=PL('twig','#6a5038',.95);th=PL('thorn','#e2d2ac',.7);lf=[PL('tl'+c,c,.8) for c in cols];out=[]
    for k in range(n):
        q=K()
        for i in range(17):
            a=r.uniform(0,TAU);e=r.uniform(.25,1.35);L=r.uniform(.45,.85);d=V((math.cos(a)*math.sin(e),math.sin(a)*math.sin(e),math.cos(e)));m=d*L*.5+V((0,0,.05));t=d*L+V((r.uniform(-.08,.08),r.uniform(-.08,.08),-.10*L));P_=[V((0,0,0)),m,t]
            q.add(B.tube(tuple(P_[0]),tuple(m),.010,.007,5),tw);q.add(B.tube(tuple(m),tuple(t),.007,.002,4),tw)
            for j in range(26):
                u=r.uniform(.25,1);c=P_[0].lerp(m,u*2) if u<.5 else m.lerp(t,u*2-1);g=V((r.gauss(0,1),r.gauss(0,1),r.gauss(.2,1))).normalized();c=c+g*r.uniform(0,.07);l=g.orthogonal().normalized()*r.uniform(.014,.026);w=g.cross(l)*.5
                q.add(([tuple(c-l),tuple(c+w),tuple(c+l),tuple(c-w)],[(0,1,2,3)]),lf[j%3])
                if j%6==0:q.add(B.tube(tuple(c-g*.02),tuple(c+g*.04),.0022,.0003,3),th)
        out.append(B._hide(q.build('thornb%d'%k)))
    return out
def branch(seed=1,L=1.25,name='branch'):
    """one cut thorn branch that a hand can drag: butt end at the origin, runs along +x"""
    r=random.Random(seed);q=K();tw=PL('twig2','#5b4230',.95);th=PL('thorn','#e2d2ac',.7);lf=[PL('tl'+c,c,.8) for c in('#6b7a30','#87903e','#566628')]
    def tw_(a,b,r0,r1,n):
        P_=[a.lerp(b,i/n)+V((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.5,1)))*.025*(i>0) for i in range(n+1)]
        for i in range(n):q.add(B.tube(tuple(P_[i]),tuple(P_[i+1]),r0+(r1-r0)*i/n,r0+(r1-r0)*(i+1)/n,6),tw)
        return P_
    M_=tw_(V((0,0,0)),V((L,0,.10)),.015,.005,7);S_=[]
    for i in range(15):
        c=M_[1+i%6].lerp(M_[2+i%6],r.random());sd=(-1,1)[i%2];S_.append(tw_(c,c+V((r.uniform(.12,.34),sd*r.uniform(.15,.36),r.uniform(-.02,.26))),.007,.002,3))
    for P_ in S_+[M_]:
        for a,b in zip(P_,P_[1:]):
            for j in range(9):
                if P_ is M_ and a.x<.25:continue
                c=a.lerp(b,r.random());g=V((r.gauss(0,1),r.gauss(0,1),r.gauss(.3,1))).normalized();l=g.orthogonal().normalized()*r.uniform(.016,.030);w=g.cross(l)*.5;c2=c+g*r.uniform(.0,.05);q.add(([tuple(c2-l),tuple(c2+w),tuple(c2+l),tuple(c2-w)],[(0,1,2,3)]),lf[j%3])
                if j<3:q.add(B.tube(tuple(c),tuple(c+g*.055),.0030,.0004,4),th)
    return q.build(name)
def cover(clear=(),near=16,seed=1,bush=60,tree=26,big=10,peb=700,lv=80,grs=160,path=1.0,green=0,mid=260,x0=2.2,front=-2.):
    """everything that grows and lies about. clear=[(x,y,r)]; |x|<path stays free in front; nothing stands in the channel or the pond"""
    r=random.Random(seed);ch,w,pd=_L['chan'],_L['w'],_L['pond'];leafcols(green)
    def ok(x,y,g=0.):
        if any(math.hypot(x-a,y-b)<c+g for a,b,c in clear):return False
        if ch and abs(x-float(ch(y)))<w/2+.12+g:return False
        if pd and math.hypot((x-pd[0])/(pd[2]+g),(y-pd[1])/(pd[3]+g))<1.08:return False
        return True
    def pts(k,x_min,ymax,g,wide=.55,y0=front):
        o=[];t=0
        while len(o)<k and t<k*12:
            t+=1;y=y0+(ymax-y0)*r.random()**.8;W=3.2+wide*max(0,y+2);x=r.uniform(-W,W)
            if abs(x)>x_min and ok(x,y,g):o.append((x,y,h(x,y)-.02))
        return o
    B.scatter(B.stones(6,8,B.ground('peb',('#5f3422','#9a5d3e','#cc9a72'),2.,.6,.03),.5),pts(peb,0,near,0.),'pebbles',.03,.17,seed)
    if lv:B.scatter(leaves(),pts(lv,0,near*.7,.2),'lv',.7,1.2,seed+1)
    if grs:B.scatter(D.drytufts(5,seed) if not green else J_grass(),pts(grs,.5,near,.05),'grass',.7,1.5,seed+2)
    B.scatter(ferns() if not green else ferns(4,8,('#4c8a2c','#6fae3a','#3a7026')),pts(bush,x0,near*2.2,.6),'bush',.8,2.0,seed+3);ac=thorntrees(3)
    B.scatter(ac,pts(tree,x0+1.2,near*3.4,1.6,y0=2.),'aca',.75,1.25,seed+4)
    if big:B.scatter(B.trees(4,5),pts(big,x0+2.5,near*4,2.4,y0=5.),'tree',.7,1.15,seed+5)
    if mid:
        o=[]
        for i in range(mid):y=r.uniform(near*2.2,240);x=r.uniform(-1,1)*(8+y*.62);(ok(x,y,2.) and o.append((x,y,h(x,y)-.1)))
        B.scatter(B.trees(4,5)+ac,o,'treefar',.7,1.4,seed+6)
def J_grass():
    import thanjavur as J;return J.grass()
def world(light=dry,lk={},land_=dict(),near=(-8,8,-4,14),fine=.10,wetk=0.,green=0.,**k):
    s=light(**lk);setland(**land_);m=land(near,fine,earthm('earth',wetk,green));cover(green=green>.3,**k);return s,m
# =====================================================================  water
def bluew(name='bw',scale=1.,foam=.45,cols=BLUE,**k):return D.flowmat(name,scale,foam,cols,**k)
def brownw(name='brw',scale=1.,foam=.7):return D.flowmat(name,scale,foam,('#5a3420','#a06a42','#ecd8b8'))
def chanwater(y0,y1,n,z,mat,w=1.42,speed=3.,step=.25):
    """water that runs down the channel from y0 to y1; z(y) = level. returns (object, length)"""
    c=_L['chan'];ys=np.linspace(y0,y1,int(abs(y1-y0)/step)+2);o=ribbon('cw',[(float(c(y)),y,z(y)) for y in ys],w,mat,0.,9);run(mat,n,speed);return o,o['len']
def pondm(name='pw'):
    """clear blue pond: dark when you look down into it, mirror-like far away, small ripples; keyval 't'"""
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();x,y,z=s.xyz(p);t=s.val('t',0.);a=s.noise(s.vec(x*1.3+t*.30,y*2.4,t*.5),1.6,5,.6,.5);b=s.noise(s.vec(x*1.5-t*.25,y*3.0,t*.7),5.5,4,.6,.6);l=s.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.45;f=N(s.nt,l.outputs['Facing']);c=s.ramp(f*.80+(a-.5)*.45,(.10,'#083c5c'),(.45,'#126a96'),(.80,'#3f9fc8'),(1.,'#8fcde4'));s.set(Base_Color=c,Roughness=.045,Specular_IOR_Level=.55);s.bump(a*.7+b*.4,.55,.05);return s.done()
def pondwater(pd,z0,name='pw',k=.97):
    """round sheet of water for a pond (cx,cy,rx,ry,depth) with small moving ripples"""
    m=pondm(name);cx,cy,rx,ry,dp=pd;n=80;R=np.linspace(.001,1,18);v=np.array([(cx+math.cos(a)*q*rx*k,cy+math.sin(a)*q*ry*k,0) for q in R for a in np.arange(n)*TAU/n]);o=fastmesh('pondw',v,gridf(n,18,True),m);o.location.z=z0;return o,m
def drops(P_,n,**k):return D.splashes(P_,n,**k)
# =====================================================================  village
def mudw(name='mudwl',cols=('#7f4a2e','#b0744a','#cd9668')):
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();x,y,z=s.xyz(p);n=s.noise(p,1.1,7,.62);g=s.noise(p,9,5,.6);c=s.ramp(n*.65+g*.35,(.34,cols[0]),(.5,cols[1]),(.66,cols[2]));c=s.mix((z+(n-.5)*.12).ss(.52,.46),c,s.ramp(n,(.35,'#5f2f20'),(.65,'#84452e')));s.set(Base_Color=c,Roughness=.95,Specular_IOR_Level=.15);s.bump(n*.6+g*.5,.6,.03);return s.done()
def tiles(w,d,pitch=.115,rows=9,seed=1):
    """one slope of country tiles, w wide (x), d long down the slope; lies flat, origin at the ridge, runs to -y"""
    r=random.Random(seed);nx=int(w/pitch)*6;v=[];f=[]
    for j in range(rows):
        y0=-d*j/rows+.05;y1=-d*(j+1)/rows
        for i in range(nx+1):
            x=-w/2+w*i/nx;t=int(i/6);q=.030*abs(math.sin(math.pi*i/6))**.7+.006*math.sin(t*7.3+j*3.1);v+=[(x,y0,q+.004),(x,y1,q+.034)]
        a=j*(nx+1)*2
        for i in range(nx):f.append((a+i*2,a+i*2+1,a+i*2+3,a+i*2+2))
    return v,f
def tilem():return B.ground('tilem',('#6d2f1f','#a14e30','#c67a4e'),1.6,.6,.02,fine=9)
def house(w=5.2,d=3.6,seed=1,hh=2.05,door=0.,verandah=True,hide=True,dc='#3c6f68',plinth=True):
    """mud house with a country-tile roof; front to -y, front wall at y=0"""
    k=K();wm=mudw();k.add(B.box(0,d/2,-.4,w,d,hh+.4),wm);k.add(B.box(0,d/2,-.4,w+(.5 if plinth else .06),d+(.9 if plinth else .06),.62),mudw('mudpl',('#6e3a26','#99573a','#b87650')));wd=PL('hwood','#5b3a24',.8,bump=.5,scale=12)
    k.add(B.box(door,-.02,.22,1.02,.08,1.72),wd);k.add(B.box(door,-.045,.22,.86,.06,1.62),PL('hd'+dc,dc,.7,bump=.4,scale=10));k.add(B.box(door,-.08,.22,.02,.03,1.62),wd)
    for x in(-w*.33,w*.33):
        if abs(x-door)>1.:k.add(B.box(x,-.02,1.05,.55,.06,.55),wd);k.add(B.box(x,-.03,1.09,.47,.06,.47),PL('hdark','#1f120c',.9));[k.add(B.box(x-.16+.16*i,-.05,1.09,.03,.04,.47),wd) for i in range(3)]
    an=math.radians(27);ov=1.15 if verandah else .5;L1=(d/2+ov)/math.cos(an);zr=hh+math.tan(an)*(d/2)+.10
    for sg in(1,-1):
        v,f=tiles(w+.8,L1,seed=seed);c,s=math.cos(an),math.sin(an);k.add(([(x*sg,d/2+sg*(y*c),zr+y*s+z) for x,y,z in v],f),tilem())
    k.add(B.tube((-w/2-.42,d/2,zr+.03),(w/2+.42,d/2,zr+.03),.075,n=10),tilem())
    for x in(-w/2,w/2):k.add(([(x-.08,0,hh),(x-.08,d,hh),(x-.08,d/2,zr-.05),(x+.08,0,hh),(x+.08,d,hh),(x+.08,d/2,zr-.05)],[(0,2,1),(3,4,5),(0,3,5,2),(1,2,5,4)]),wm)
    if verandah:
        zv=zr-math.tan(an)*(d/2+ov-.12)-.10
        for x in(-w*.46,-w*.17,w*.17,w*.46):
            if abs(x-door)>.35:k.add(B.tube((x,-ov+.12,-.1),(x,-ov+.12,zv),.045,.038,8),wd)
        k.add(B.box(0,-ov+.12,zv,w+.5,.08,.09),wd)
    o=k.build('mhouse%d'%seed);return B._hide(o) if hide else o
def village(pts,seed=1,s=1.):
    pr=[house(5.2,3.6,seed+i,door=(0,.9,-.8)[i],verandah=i!=1,dc=('#3c6f68','#8a5a2c','#5a4a6a')[i]) for i in range(3)]
    for i,(x,y,rz) in enumerate(pts):inst(pr[i%3],(x,y,h(x,y)-.1),rz,s)
def cot(L=1.85,w=.86,z=.42):
    """string cot, long side along x"""
    k=K();wd=PL('cotw','#7a4c2a',.7,bump=.4,scale=14);st=PL('cots','#d8bf8c',.95,bump=.6,scale=50)
    for x in(-1,1):
        for y in(-1,1):k.add(B.lathe(x*L/2,y*w/2,[(.026,0),(.036,.05),(.030,.12),(.042,.30),(.042,z+.02),(.030,z+.06)],12),wd)
        k.add(B.tube((x*L/2,-w/2,z-.02),(x*L/2,w/2,z-.02),.026,n=8),wd)
    for y in(-1,1):k.add(B.tube((-L/2,y*w/2,z-.02),(L/2,y*w/2,z-.02),.028,n=8),wd)
    for i in range(24):x=-L/2+.05+(L-.1)*i/23;k.add(B.box(x,0,z-.012+.006*(i%2),.030,w,.007),st)
    for i in range(12):y=-w/2+.05+(w-.1)*i/11;k.add(B.box(0,y,z-.009+.006*(i%2),L,.028,.007),st)
    return k.build('cot')
def well(x,y,R=.95,hh=.72):
    """village well: a round brick kerb, two posts and a pulley"""
    k=K();br=D.masonry('wellb',('#6f3324','#a4563a','#c67f58'),.24,.075,.012,.6,.9,.3);wd=PL('hwood','#5b3a24',.8,bump=.5,scale=12);v,f=B.lathe(0,0,[(R,0),(R,hh),(R-.22,hh),(R-.22,-.3)],36);k.add((v,f[:-2]),br)
    for s in(-1,1):k.add(B.tube((s*(R-.1),0,hh-.1),(s*(R-.1),0,2.05),.05,.045,8),wd)
    k.add(B.tube((-R-.1,0,2.0),(R+.1,0,2.0),.045,n=8),wd);k.add(([(q[2],q[0],q[1]) for q in D.torus(.12,.03,20,6)[0]],D.torus(.12,.03,20,6)[1]),PL('pul','#4a4440',.5,.6));k.add(B.tube((0,-.12,2.0),(0,-.12,.4),.010,n=5),D.ropem())
    o=k.build('well');o.location=(x,y,h(x,y));B.mesh('wellw',[(math.cos(a)*(R-.2)+x,math.sin(a)*(R-.2)+y,.1) for a in np.arange(20)*TAU/20],[tuple(range(20))],PL('wdk','#0f1a1c',.1));return o
def brasspot(s=1.):
    o=B.mesh('bpot',*B.lathe(0,0,[(.05,0),(.11,.03),(.150,.11),(.135,.19),(.065,.245),(.060,.265),(.085,.285),(.070,.285),(.045,.26)],28),M.brass(),True);o.scale=(s,)*3;return o
# =====================================================================  goats
_GC=dict(black=('#1d1815','#3a2a20'),brown=('#8a4e28','#5a2f18'),white=('#e9dfc9','#a8794c'))
def goat(kind='brown',s=1.):
    """a village goat, .62 m at the shoulder, front to -y. returns (root, neck): turn neck about x, - looks up, + grazes"""
    c1,c2=_GC[kind];nm='goat'+kind
    if nm not in B._M:q=Sh(nm);p=q.node('ShaderNodeTexCoord').outputs['Object'];n=q.noise(p,4.5,4,.5);g=q.noise(p,60,3,.7);q.set(Base_Color=q.mix((n+(g-.5)*.12).ss(.52,.58),c1,c2),Roughness=.85,Specular_IOR_Level=.25);q.bump(g,.5,.004);q.done()
    mt=B._M[nm];hn=PL('ghorn','#4a3a2e',.5);R=empty('goat')
    b=[ell((0,.08,.50),(.125,.27,.145),k=.05),ell((0,-.17,.49),(.105,.12,.15),k=.05),ell((0,.28,.52),(.105,.12,.125),k=.05)]
    for x in(1,-1):b+=[Cp((.075*x,-.19,.44),(.075*x,-.185,.25),.052,.030,k=.03),Cp((.075*x,-.185,.25),(.075*x,-.19,.04),.027,.020,k=.02),Cp((.080*x,.29,.46),(.085*x,.33,.27),.066,.034,k=.03),Cp((.085*x,.33,.27),(.085*x,.30,.04),.028,.020,k=.02)]
    b+=[Cp((0,.38,.60),(0,.44,.66),.022,.012,k=.02)];o=D._sdf('goatb',b,(-.2,-.34,.01),(.2,.5,.72),.014,mt);o.parent=R;q=K()
    for x in(1,-1):
        for y in(-.192,.30):q.add(B.tube((x*(.075 if y<0 else .085),y,.045),(x*(.075 if y<0 else .085),y-.008,0),.021,.026,8),hn)
    q=q.build('hoof',True);q.parent=R;nk=empty('gneck');nk.parent=R;nk.location=(0,-.22,.56)
    b=[Cp((0,.03,-.02),(0,-.13,.20),.078,.050,k=.04),ell((0,-.17,.235),(.050,.075,.055),k=.03),Cp((0,-.18,.225),(0,-.285,.165),.040,.026,k=.03)]
    for x in(1,-1):b+=[ell((.082*x,-.135,.215),(.050,.016,.024),k=.012)]
    o=D._sdf('goath',b,(-.15,-.34,-.12),(.15,.12,.32),.010,mt);o.parent=nk;q=K()
    for x in(1,-1):
        q.add(B.ball(.043*x,-.200,.245,.0105,n=10,m=7),PL('geye','#d8a23a',.2));q.add(B.ball(.050*x,-.203,.245,.006,n=8,m=6),PL('gpup','#0a0807',.2));P_=[(.022*x,-.125,.28),(.030*x,-.095,.34),(.044*x,-.05,.375)]
        for a,c,r_ in((P_[0],P_[1],.013),(P_[1],P_[2],.009)):q.add(B.tube(a,c,r_,r_*.6,7),hn)
    q.add(B.tube((0,-.225,.150),(0,-.235,.085),.012,.003,6),hn);q=q.build('goatd',True);q.parent=nk;R.scale=(s,)*3;return R,nk
def goats(L_,n,seed=1):
    """L_=[(x,y,rz,kind,scale,mode)]; mode 'graze', 'look' or 'chew'"""
    r=random.Random(seed);o=[]
    for x,y,rz,kd,s,md in L_:
        R,nk=goat(kd,s);R.location=(x,y,h(x,y));R.rotation_euler.z=math.radians(rz);a=r.uniform(0,6)
        for f in range(1,n+2,3):
            t=f*.13+a;q={'graze':1.75+.10*math.sin(t*2.1),'look':.05+.10*math.sin(t*.7),'chew':.30+.05*math.sin(t*3)}[md];key(nk,f,rot=(q,0,(.18 if md!='look' else .30)*math.sin(t*.6)))
        o.append(R)
    return o
# =====================================================================  ground drawings, lines, small things
def markm(name,c,rough=.95,emit=0.):
    """a mark that appears along a ribbon or tube: keyval 'front' in metres"""
    if name in B._M:return B._M[name]
    s=Sh(name);u=s.attr('u');f=s.val('front',999.);p=s.pos();n=s.noise(p,40,4,.6);s.set(Base_Color=s.mix(n.ss(.35,.65)*.35,c,'#3a1a10'),Roughness=rough,Alpha=u.lt(f))
    if emit:s.set(Emission_Color=c,Emission_Strength=emit)
    s.bump(n,.5,.004);return s.done()
def groove(pts,w,n,front,z=.006,name='gr',edge=True):
    """a line scratched in soft earth, growing with front=[(frame,metres)]"""
    p=smooth(pts,10);p=[V((a.x,a.y,h(a.x,a.y)+z)) for a in p];m=markm(name+'m','#4e2314',.8);o=ribbon(name,p,w,m,0.,3);keyval(m,'front',front);m2=markm(name+'e','#b8683f');t=np.array([tuple(q) for q in p]);g=np.gradient(t,axis=0);sd=np.stack([g[:,1],-g[:,0],0*g[:,0]],1);sd/=np.linalg.norm(sd,axis=1)[:,None]
    if edge:
        for s in(1,-1):sweep(name+'s',(t+sd*s*w*.62).tolist(),[w*.26*(1+.35*math.sin(i*1.9+s)) for i in range(len(t))],m2,7)
        keyval(m2,'front',front)
    return p,o['len']
def stick(P,L=.62):
    k=K();k.add(B.tube((0,0,-.22),(.012,0,.10),.0085,.0095,7),PL('stk','#7a5332',.85,bump=.5,scale=20));k.add(B.tube((.012,0,.10),(0,.01,L-.22),.0095,.006,7),PL('stk','#7a5332',.85,bump=.5,scale=20));o=k.build('stick',True);give(P,o);o.scale=(P.h,)*3;return o
def hold(p,st,i,tip,rest,P):
    """a long stick: its point stays at tip, the right fist closes round it near `rest`"""
    d=(V(rest)-V(tip)).normalized();fist(p,'R',rest,.78,tuple(d),(.7,-.7,-.3),(-1,.3,-.3));put(P,st,i,V(tip)+d*.22,tq(d,(1,0,0)))
def lumps(src,n,rate=2.,r=(.012,.035),f0=1,f1=None,spread=.05,seed=2,v0=(0,0,0),to=None):
    return Im.falling(src,n,to or (lambda x,y:h(x,y)),rate,r,(PL('clod1','#8a4a2c',.95,bump=.6,scale=20),PL('clod2','#b56c42',.95,bump=.6,scale=20),PL('clod3','#6a3420',.95)),f0,f1,spread,v0,seed)
# =====================================================================  signature shots: blue against orange
HOT=('#7b3e22','#bd693a','#e0a066')
def hot(elev=46,az=215,strength=5.2,fill=.62,rot=0.,cloud=.8,D_=5200,dens=(.52,.66)):
    """deep blue sky with white clouds over hot orange earth; the world value 'drift' moves the clouds"""
    D.AIR.update(D=D_,col='#a9d0ee',e=.95);q=D._world(fill);z=q.z;c=q.ramp(z,(0.,'#bcdcf0'),(.10,'#84bce4'),(.34,'#4590d0'),(.80,'#1f5ca8'));d=z.max(.03)+.14;u,v=q.x/d,q.y/d;dr=q.val('drift',rot);n=q.noise(q.vec(u*.8+dr,v*.5+dr*.35,2.7+dr*.2),1.25,9,.6,.3);m=n.ss(*dens)*cloud*z.ss(.02,.14);c=q.mix(m,c,q.mix(n.ss(.60,.80),'#ffffff','#cfe0ee'));D._wset(q,c,(.70,.74,.80,1));return D.sun(elev,az,strength,(1,.93,.80))
def hotworld(lk={},land_=dict(),near=(-8,8,-4,14),fine=.10,wetk=0.,green=0.,**k):
    s=hot(**lk);setland(**land_);m=land(near,fine,earthm('earth',wetk,green,HOT));cover(green=green>.3,**k);return s,m
def freeze(f,hold):
    """stops time at frame f for `hold` frames: every key after f moves later. Call it before the camera is made"""
    for a in bpy.data.actions:
        for cb in D._bags(a):
            for fc in cb.fcurves:
                kp=fc.keyframe_points
                if not len(kp):continue
                v=fc.evaluate(f);last=kp[-1].co.x
                co=[(q.co.x,q.co.y,q.interpolation) for q in kp]
                if last<=f:continue
                out=[c for c in co if c[0]<f]+[(f,v,'LINEAR' if co[0][2]!='CONSTANT' else 'CONSTANT'),(f+hold,v,'LINEAR' if co[0][2]!='CONSTANT' else 'CONSTANT')]+[(x+hold,y,i) for x,y,i in co if x>f]
                kp.clear();kp.add(len(out))
                for q,(x,y,i) in zip(kp,out):q.co=(x,y);q.interpolation=i
                fc.update()
def ageing(P,keys):
    """hair, brows and moustache turn white and the beard grows: keys=[(frame,0..1)]. P must be built with beard='full'"""
    o=P.body;me=o.data;hm=H._mat(H.HAIR);ix=[i for i,m in enumerate(me.materials) if m.name==hm.name][0];m=hm.copy();m.name='hairage';me.materials[ix]=m;nt=m.node_tree;b=nt.nodes['Principled BSDF'];src=b.inputs['Base Color'].links[0].from_socket;v=B._n(nt,'ShaderNodeValue');v.name='age';mx=B._n(nt,'ShaderNodeMix',data_type='RGBA');nt.links.new(v.outputs[0],mx.inputs[0]);nt.links.new(src,mx.inputs[6]);mx.inputs[7].default_value=B.rgb('#f0eade');nt.links.new(mx.outputs[2],b.inputs['Base Color']);keyval(m,'age',keys)
    hv=np.zeros(len(me.vertices),bool)
    for p in me.polygons:
        if p.material_index==ix:hv[list(p.vertices)]=True
    co=np.empty(len(hv)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);c=np.array((0,.012,1.475));q=c+(co-c)/P.look['hs'];x,y,z=np.abs(q[:,0]),q[:,1],q[:,2];bd=hv&(z<1.60)&(y<.012)&~((z>1.533)&(x<.056)&(y<-.080));k=o.shape_key_add(name='shave');c2=c+(np.array((0,.005,1.56))-c)*P.look['hs'];w=co.copy();w[bd]=c2+(co[bd]-c2)*.80;k.data.foreach_set('co',w.ravel())
    for f,a in keys:k.value=1-a;k.keyframe_insert('value',frame=int(f))
