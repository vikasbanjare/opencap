"""Kolar Gold Fields, Karnataka: every model for the film. 1 unit = 1 m, z up, cameras look to +y.
Colour world: ember orange rock against teal air, red Kolar earth under true blue sky; the one accent is candle yellow (also the gold).
Artist's guesses, not in the research: faces, clothes (plain short dhoti, cloth round the head), the shape of cage, shaft tower, hall, huts, tunnels. Hot rock does not glow at 65 degrees: the glow is only our picture of heat.
From the research: wheel 35 feet = 10.67 m across, about 3 km deep, huts 18 x 9 feet, gold of one tonne = a cube of 9 mm."""
import sys,os,math,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,laungi as M
from lib import V
from mathutils import Matrix,Quaternion
from laungi import H,D,I,Im,K,Sh,N,PL,keyval,sweep,ribbon,fb,key,act,lean,local,kneel,squat,Rx,Ry,Rz,S01,TAU,walk,give,put,chest,fist,grip,palm,expr,person,inst,empty,tq,fastmesh,gridf,S
NS=M.M
ROCK=('#54423a','#8a6f60','#bfa48c');HOT=('#3f1a12','#8e3a1c','#d97a3a');COLD=('#064550','#148c98','#74d8d4');EARTH=('#6b2818','#a5401f','#cf7242')
SK=('#6e4431','#5d3828','#7c4e38','#68402e')
_m=lambda tb,dh,k,**o:('worker',{**dict(turban=tb,turban_size=.86,sash=dh,dhoti=dh,border=None,hem=.44,shawl=None,skin=SK[k],beard=None,moustache='thin',stubble=.12,belly=0.,build=.97,height=.97),**o})
_w=lambda r,t,d,b,tb,k,**o:('worker',dict(dict(outfit='mirzai',robe=r,trim=t,dhoti=d,belt=b,turban=tb,skin=SK[k],shawl=None,border=None,moustache='thin',stubble=.15,beard=None),**o))
_f=lambda s,b,e,k,**o:('villager_woman',{**dict(skirt=s,pallu=s,blouse=b,border=e,bangle=e,skin=SK[k],stripe=0,height=.93),**o})
NS.LOOKS.update(
 k1=_m('#c23a26','#eadfc6',0,face=3,moustache='big'),                                  # the man with the candle: red head cloth in every shot
 k2=_m('#d9a441','#d8c7a2',1,face=5),k3=_m('#ece3cf','#c9b48c',2,face=7,moustache='big',build=1.03),
 k4=_m('#3f8a86','#e2d6ba',3,face=9,hair='#b8b0a4',browc='#8d857a',beardc='#c9c2b6',moustache='big',stubble=.3),k5=_m(None,'#cdb78e',1,face=11,moustache=None,stubble=.03,height=.94),
 op=_w('#3d7f86','#e8dcc0','#e6dcc4','#3d7f86','#e9dfc8',2,face=8,moustache='big'),
 f1=_w('#d8c8a4','#a05a36','#e2d6ba','#a05a36','#4a8f8a',3,face=4),f2=_w('#c9803a','#efe2c2','#d9caa6','#c9803a','#ece2cc',1,face=10,moustache='big'),
 w1=_f('#1f7f86','#c8622c','#e8b64a',0,face=2),w2=_f('#b8412c','#2c6f78','#edc66a',1,face=6),
 ch=_w('#e0b04a','#b5532f','#e2d6ba','#b5532f',None,2,face=6,height=.66,hs=1.36,build=.92,moustache=None,stubble=0,browc='#15100e'),
 gl=_f('#d98a2e','#2c7f86','#b8412c',2,face=8,height=.62,hs=1.38))
NS.SEED.update(k1=3,k2=5,k3=7,k4=9,k5=11,op=8,f1=4,f2=10,w1=2,w2=6,ch=6,gl=8)
glide=lambda u:.14*u+.86*(u*u*u*(u*(6*u-15)+10))
def shoot(n,f,fst=None,clip=.03,far=20000):
    """f(u) -> position, aim, lens(, roll degrees(, focus distance)); u runs 0..1, slow start, soft landing"""
    c=B.cam(30,fst);c.data.clip_start=clip;c.data.clip_end=far
    for i in range(1,n+1):
        q=f(glide((i-1)/max(1,n-1)));B.look(c,q[0],q[1],math.radians(q[3]) if len(q)>3 else 0);c.data.lens=q[2]
        if fst:c.data.dof.focus_distance=q[4] if len(q)>4 else (V(q[1])-V(q[0])).length;c.data.dof.keyframe_insert('focus_distance',frame=i)
        c.keyframe_insert('location',frame=i);c.keyframe_insert('rotation_quaternion',frame=i);c.data.keyframe_insert('lens',frame=i)
    return c
mixv=lambda a,b,u:tuple(p+(q-p)*u for p,q in zip(a,b))
# =====================================================================  light
def cave(amb=(.74,.60,.52),fill=.62,air=('#6a3c28',70.,.8),bg='#3a221a'):
    """underground: even soft light so that the rock can be seen; lamps do the rest"""
    q=D._world(fill);D._wset(q,B.rgb(bg),(*amb,1.));D.AIR.update(D=air[1],col=air[0],e=air[2]);return q
def sky(elev=44,az=215,strength=5.0,fill=.60,rot=0.,cloud=.8,D_=5200,col=(1,.93,.82),low='#f6dfc0',hz='#a6d4f2',mid='#3f97ea',top='#0f5ccc',amb=(.74,.76,.80,1)):
    M._sky(fill,((0.,low),(.08,hz),(.34,mid),(.80,top)),amb,dict(D=D_,col='#cfdde6',e=.95),cloud,rot,1.25,(.54,.70),('#ffffff','#dce8f0'));return D.sun(elev,az,strength,col)
def lamp(loc,e=40,col=(1,.60,.26),r=.06,parent=None,shadow=True):
    d=bpy.data.lights.new('lamp','POINT');d.energy=e;d.color=col;d.shadow_soft_size=r;d.use_shadow=shadow;o=B.link(bpy.data.objects.new('lamp',d));o.location=loc
    if parent:o.parent=parent
    return o
area=NS.area
# =====================================================================  rock
def rockm(name='rk',heat=0.,zg=None,cold=0.,front=None,ax='y',e=1.,sc=1.,ring=None,cols=ROCK,wave=1.3):
    """rock that can be cool brown, ember hot or teal cold. heat 0..1 or zg=(z cool, z hot); 'front' (metres along ax): teal behind it, orange ahead; ring=(x,y,z): a shock wave of light, key 'ring' in metres"""
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();x,y,z=s.xyz(p);h=s.val('heat',heat);cv=s.val('cold',cold)
    if zg:h=(h+z.ss(zg[0],zg[1])).min(1.)
    a=s.noise(p,.55*sc,7,.62);b=s.noise(p,2.6*sc,6,.62);g=s.noise(p,15*sc,4,.6);n=a*.40+b*.38+g*.22
    if front is not None:fr=s.val('front',front);q=dict(x=x,y=y,z=z)[ax];cv=(cv+((q+(a-.5)*wave*3.)-fr).ss(wave*.5,wave*-.5)).min(1.)
    st=(n-.5)*1.0
    c=s.mix(h,s.ramp(n,(.34,cols[0]),(.50,cols[1]),(.66,cols[2])),s.ramp(n,(.34,HOT[0]),(.50,HOT[1]),(.66,HOT[2])));c=s.mix(cv,c,s.ramp(n,(.34,COLD[0]),(.50,COLD[1]),(.66,COLD[2])))
    v=s.node('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE');q=s.vec(x+(b-.5)*.9/sc,y+(a-.5)*.9/sc,z+(b-.5)*.9/sc);s.nt.links.new(q,v.inputs['Vector']);v.inputs['Scale'].default_value=.62*sc;d=N(s.nt,v.outputs['Distance']);vein=d.ss(.055,.0)*a.ss(.42,.56)
    em=h*(1.-cv)*e*(vein*.62+n.ss(.42,.66)*.24+.03);ec=s.mix(vein*.7,B.rgb('#ff4a0c'),B.rgb('#ff9a34'))
    if ring:
        r=s.val('ring',-9.);w=(((x-ring[0])**2.+(z-ring[2])**2.).sqrt()+(b-.5)*.5-r).abs().ss(.20,0.);k=s.val('ringk',1.);em=em+w*k*.34;ec=s.mix(w*k,ec,B.rgb('#ffb04a'))
    s.set(Base_Color=c,Roughness=.9,Specular_IOR_Level=.25,Emission_Color=ec,Emission_Strength=em);s.bump(b*.55+g*.45-vein*.35,.9,.06/sc);return s.done()
def cutwall(x0,x1,z0,z1,st,op,Dp=2.7,mat=None,relief=.16,seed=0,name='cut',yb=0.,back=.16):
    """the earth sliced open like a doll's house: one height field seen from the front, op(x,z) True = a hollow Dp deep"""
    nx,nz=int(round((x1-x0)/st))+1,int(round((z1-z0)/st))+1;X,Z=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(z0,z1,nz));J=.10*fb(X*1.1,Z*1.1,o=3,s=seed+40);o=op(X+J,Z);Y=np.where(o,Dp+back*fb(X*.8,Z*.8,o=4,s=seed+3),(relief*fb(X*.4,Z*.4,o=3,s=seed)+.05*fb(X*2.2,Z*2.2,o=4,s=seed+9))*np.clip((z1-Z)/(6*st),0,1))
    q=fastmesh(name,np.stack([X,Y+yb,Z],-1).reshape(-1,3),gridf(nx,nz),mat or rockm());q.data.set_sharp_from_angle(angle=.75);return q
def tunnel(y0=-4.,y1=30.,W=2.9,Hh=2.55,cx=lambda y:0.*y,mat=None,st=.13,rough=.15,seed=0,name='tun',bulge=None,na=56):
    """a rock passage along y; cx(y) = its bend; bulge(y) widens it. floor at z=0"""
    ys=np.arange(y0,y1+st,st);a=np.linspace(0,TAU,na,endpoint=False);c,s=np.cos(a),np.sin(a);px=np.sign(c)*np.abs(c)**.62*.5;pz=np.sign(s)*np.abs(s)**.66*.5+.5;A,Y=np.meshgrid(np.arange(na),ys);bw=1+(bulge(Y) if bulge else 0*Y);X=px[A]*W*bw;Zz=pz[A]*Hh*(1+.35*(bw-1));n1=fb(X*.9+3,Y*.9,Zz*.9,o=4,s=seed);n2=fb(X*3.1,Y*3.1,Zz*3.1,o=3,s=seed+5);k=(rough*n1+rough*.30*n2);fl=S(Zz,.02,.35);nxv=c[A];nzv=s[A]
    X=X+nxv*k*fl+cx(Y);Zz=np.where(Zz<.03,.025*n2+.02*n1,Zz+nzv*k*fl);f=gridf(na,len(ys),True)[:,::-1];o=fastmesh(name,np.stack([X,Y,Zz],-1).reshape(-1,3),f,mat or rockm());o.data.set_sharp_from_angle(angle=.9);return o
def rubble(pts,mat,s=(.05,.2),seed=3,name='rub'):B.scatter(B.stones(5,seed,mat,.5),pts,name,*s,seed)
# =====================================================================  flame and candle
def flamem(name='cflame',e=2.3):
    """yellow heart, orange rim, a little blue at the wick"""
    if name in B._M:return B._M[name]
    q=Sh(name);tc=q.node('ShaderNodeTexCoord');_,_,z=q.xyz(tc.outputs['Object']);l=q.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.45;f=N(q.nt,l.outputs['Facing']);c=q.mix(f.ss(.15,.85),q.ramp(z,(0.,'#4a6aff'),(.12,'#ff8a10'),(.34,'#ffcf3a'),(.95,'#ffae1a')),'#ff6208');q.set(Base_Color=(0,0,0,1),Emission_Color=c,Emission_Strength=e,Roughness=1.,Specular_IOR_Level=0.);m=q.done();m['air']=1;return m
def halom(name='noairhalo',c='#ff9a2c',a=.30,e=1.3):
    if name in B._M:return B._M[name]
    q=Sh(name);l=q.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.5;f=1.-N(q.nt,l.outputs['Facing']);q.set(Base_Color=(0,0,0,1),Emission_Color=c,Emission_Strength=e,Roughness=1.,Alpha=(f**2.2)*(f**4.5+.12)*a*1.15*f.ss(0.,.35),Specular_IOR_Level=0.);q.m.surface_render_method='BLENDED';return q.done()
FL=[(.03,0),(.13,.07),(.19,.20),(.175,.36),(.12,.56),(.06,.76),(.02,.93),(.003,1.)]
def flameobj(h=.05,n=60,seed=1,halo=2.2,f=3):
    """soft candle flame with a round glow; it sways slowly, it never blinks. key o (the empty) to grow or put it out"""
    e=empty('fl');o=B.mesh('flame',*B.lathe(0,0,FL,18),flamem(),True);o.visible_shadow=False;o.parent=e;r=random.Random(seed);a,b=r.uniform(0,6),r.uniform(.16,.22)
    for g in range(1,n+f,f):k=1+.07*math.sin(g*b+a)+.03*math.sin(g*b*1.9+a*2);o.scale=(h*(1.05-.5*(k-1)),h,h*k);o.rotation_euler=(.05*math.sin(g*b*.6+a),.08*math.sin(g*b*.7+a),0);o.keyframe_insert('scale',frame=g);o.keyframe_insert('rotation_euler',frame=g)
    if halo:q=B.mesh('halo',*B.ball(0,0,h*.42,h*halo,n=24,m=16),halom(),True);q.visible_shadow=False;q.parent=e
    return e
def wax():
    if 'wax' in B._M:return B._M['wax']
    return PL('wax','#e6d3a6',.5,sss=.2,emit=.03)
def candle(P=None,n=60,h=.15,r=.0125,e=9.,lit=True,seed=1,fh=.052):
    """tallow candle; the hand holds z=0. children: .fl (flame empty), .lp (its light)"""
    k=K();k.add(B.lathe(0,0,[(r*.96,-.055),(r,-.05),(r*.97,h-.062),(r*.80,h-.055),(.003,h-.057)],18),wax());k.add(B.tube((0,0,h-.058),(.001,0,h-.046),.0016,.0014,6),PL('wick','#2a1c14',.9));v,f=B.ball(r*.85,-.002,h-.085,.0034,.0034,.020,8,8);k.add((v,f),wax());o=k.build('candle',True);o.data.set_sharp_from_angle(angle=.8)
    if P:give(P,o);o.scale=(P.h,)*3
    o_fl=o_lp=None
    if lit:
        o_fl=flameobj(fh,n,seed);o_fl.parent=o;o_fl.location=(0,0,h-.052);o_lp=lamp((0,-.02,h+.02),e,parent=o,r=.05);r_=random.Random(seed)
        for g in range(1,n+6,6):o_lp.data.energy=e*(1+.05*math.sin(g*.13+seed));o_lp.data.keyframe_insert('energy',frame=g)
    _C[o.name]=(o_fl,o_lp);return o
_C={}
def carry_(P,c,S_='R',at=(-.16,-.31,.0),lean_=(.0,-.05,1)):
    """returns hold(p,i): the candle upright in his fist in front of him"""
    def f(p,i,d=(0,0,0)):g=chest(p,at[0]+d[0],at[1]+d[1],at[2]+d[2]);fist(p,S_,g,.86,lean_,None,((-1 if S_=='R' else 1)*.8,.4,-.8));put(P,c,i,g+V((0,0,.035)),(0,0,0));return g
    return f
def sparks(pts,s=.035,halo=2.6,e=3.,c='#ffc24a',name='spark'):
    """tiny far lights"""
    m=PL('lt'+c,c,.5,emit=e);p=B._hide(B.mesh('ltp',*B.ball(0,0,0,1,n=10,m=8),m,True));q=B._hide(B.mesh('lth',*B.ball(0,0,0,halo,n=16,m=12),halom(),True));o=[]
    for x in pts:
        for z in(p,q):a=B.link(bpy.data.objects.new(name,z.data));a.location=x;a.scale=(s,)*3;a.visible_shadow=False;o.append(a)
    return o
# =====================================================================  surface
def ironm(name='iron',c=('#39464c','#5d7078'),age=0.):
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.node('ShaderNodeTexCoord').outputs['Object'];g=s.val('age',age);n=s.noise(p,2.1,7,.66);f=s.noise(p,16,4,.6);r=(n*.7+f*.3+g*.55).ss(.62,.72);s.set(Base_Color=s.mix(r,s.mix(f,c[0],c[1]),s.ramp(f,(.35,'#6a2c16'),(.65,'#b3592a'))),Metallic=(1.-r)*.55,Roughness=.45+r*.4 if False else .55);s.bump(f,.25,.004);return s.done()
def torx(R,r,x=0.,n=64,m=8):
    """ring round the x axis"""
    v=[(x+r*math.sin(b),(R+r*math.cos(b))*math.cos(a),(R+r*math.cos(b))*math.sin(a)) for a in np.arange(n)*TAU/n for b in np.arange(m)*TAU/m];return v,[(i*m+j,i*m+(j+1)%m,((i+1)%n)*m+(j+1)%m,((i+1)%n)*m+j) for i in range(n) for j in range(m)]
def drumx(R,x0,x1,n=64,k=1):
    v=[(x0+(x1-x0)*j/k,R*math.cos(a),R*math.sin(a)) for j in range(k+1) for a in np.arange(n)*TAU/n];return v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k) for i in range(n)]
def rotx(part,a):c,s=math.cos(a),math.sin(a);return [(x,y*c-z*s,y*s+z*c) for x,y,z in part[0]],part[1]
def sheave(R=1.9,m=None):
    k=K();m=m or ironm();k.add(torx(R,.10,-.10),m);k.add(torx(R,.10,.10),m);k.add(drumx(R-.05,-.12,.12),m);k.add(torx(.28,.14,0,24),m)
    for i in range(8):a=i*TAU/8;k.add(rotx(B.tube((0,0,.25),(0,0,R-.05),.055,.045,8),a),m)
    return k.build('sheave',True)
def headframe(Ht=20.,base=2.9,cy=2.7,age=0.,x=0.,y=0.):
    """steel tower over the shaft: four legs, cross bars, two back legs, two wheels side by side. returns the wheels"""
    m=ironm(age=age);k=K();T=1.15;leg=lambda sx,sy,t:(x+sx*(base+(T-base)*t),y+cy+sy*(2.5+(1.05-2.5)*t),Ht*t);bar=lambda a,b,r:k.add(B.tube(a,b,r,r,6),m)
    for sx in(-1,1):
        for sy in(-1,1):bar(leg(sx,sy,-.01),leg(sx,sy,1),.16)
    L=[0.02,.20,.38,.55,.71,.86,1.]
    for a,b in zip(L,L[1:]):
        for (s1,t1),(s2,t2) in(((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))):
            bar(leg(s1,t1,b),leg(s2,t2,b),.085)
            if a>.1 or t1==t2==1:bar(leg(s1,t1,a),leg(s2,t2,b),.055);bar(leg(s2,t2,a),leg(s1,t1,b),.055)
    for sx in(-1,1):bar((x+sx*1.1,y+cy+1,Ht-.4),(x+sx*3.0,y+cy+15,-.1),.17);bar((x+sx*2.0,y+cy+7.5,Ht*.5),(x-sx*2.0,y+cy+7.5,Ht*.5),.08)
    bar((x-1.1,y+cy+3.8,Ht*.76),(x+1.1,y+cy+3.8,Ht*.76),.08);k.add(B.box(x,y+cy,Ht,3.3,3.0,.16),m)
    for u in(-1.5,1.5):k.add(B.box(x+u,y+cy,Ht+.1,.16,3.,.5),m);k.add(B.box(x+u,y+cy-1.45,Ht+1.15,.06,.06,1.),m)
    k.build('tower');w=[]
    for u in(-.62,.62):o=sheave();o.location=(x+u,y+cy,Ht+1.75);w.append(o)
    k=K();k.add(B.tube((x-1.5,y+cy,Ht+1.75),(x+1.5,y+cy,Ht+1.75),.09,.09,10),m)
    for u in(-1.5,1.5):k.add(B.box(x+u,y+cy,Ht+.5,.2,.9,1.3,.5),m)
    k.build('axle');rp=PL('wire','#2a2b2c',.5,.6)
    for u in(-.62,.62):o=B.mesh('rp',*B.tube((x+u,y+cy+1.3,Ht+3.1),(x+u*1.3,y+cy+44,4.5),.035,.035,6),rp)
    return w
def turn(o,n,f,ax=0):
    """f(frame)->radians"""
    for i in range(1,n+1,2):r=[0,0,0];r[ax]=f(i);o.rotation_euler=r;o.keyframe_insert('rotation_euler',frame=i)
    D.linear(o)
def cagem():return ironm('cageiron',('#6a4630','#a06a44'),.12)
def cage(w=1.9,d=1.7,h=2.45,rope=0.):
    """iron cage, open to us. origin = middle of its floor"""
    m=cagem();k=K()
    for sx in(-1,1):
        for sy in(-1,1):k.add(B.box(sx*w/2,sy*d/2,0,.075,.075,h),m)
        for z in(.55,1.1):k.add(B.tube((sx*w/2,-d/2,z),(sx*w/2,d/2,z),.022,.022,6),m)
        k.add(B.tube((sx*w/2,-d/2,.05),(sx*w/2,d/2,h),.018,.018,6),m)
    [k.add(B.box(a,b,z,*q,.08),m) for z in(-.09,h) for a,b,q in((0,-d/2,(w+.1,.09)),(0,d/2,(w+.1,.09)),(-w/2,0,(.09,d+.1)),(w/2,0,(.09,d+.1)),(0,0,(w,.07)))]
    for i in range(1,int(d/.19)+1):k.add(B.box(0,-d/2+i*.19,-.05,w,.085,.035),m)
    for i in range(1,int(w/.30)):k.add(B.box(-w/2+i*.30,0,h+.02,.03,d,.03),m)
    for z in(.55,1.1,1.75):k.add(B.tube((-w/2,d/2,z),(w/2,d/2,z),.020,.020,6),m)
    for i in range(1,6):x=-w/2+i*w/6;k.add(B.tube((x,d/2,0),(x,d/2,h),.011,.011,5),m)
    for sx in(-1,1):k.add(B.tube((sx*w/2,0,h+.06),(0,0,h+.75),.035,.03,8),m)
    k.add(B.lathe(0,0,[(.07,h+.68),(.09,h+.74),(.07,h+.86),(.03,h+.9)],12),m)
    if rope:k.add(B.tube((0,0,h+.85),(0,0,h+rope),.020,.020,8),PL('wire','#2a2b2c',.5,.6))
    return k.build('cage')
def surf(near=(-24,24,-24,30),fine=.28,front=None,hole=None,mat=None,seed=0,rough=.6,hills=.55,cols=EARTH,lift=0.):
    """red Kolar earth on every side; front=0 cuts it off there (the slice)"""
    M.setland(seed=seed,rough=rough,hills=hills);f0=M._L['f']
    def f(x,y):r=np.hypot(np.asarray(x,float),np.asarray(y,float)-2);return f0(x,y)*S(r,3.,9.)+lift
    M._L['f']=f;m=mat or M.earthm('earth',cols=cols);lv=[(*near,fine),(-420,420,-420,620,5.),(-3400,3400,-3200,3000,50.)]
    for i,(a,b,c,d,st) in enumerate(lv):
        if front is not None:c=front
        nx,ny=int(round((b-a)/st))+1,int(round((d-c)/st))+1;X,Y=np.meshgrid(np.linspace(a,b,nx),np.linspace(c,d,ny));Z=f(X,Y)
        F=gridf(nx,ny)
        if i:
            q=lv[i-1];g=st*1.05;ins=(X>q[0]+g)&(X<q[1]-g)&(Y>(q[2]+g if front is None else front-9e3))&(Y<q[3]-g)
            if front is None and not hole:Z=np.where(ins,Z-(3.5 if st<9 else 26.),Z)
            else:F=F[~ins.ravel()[F].all(1)];Z=Z-.02*i
        if hole and not i:cxy=np.stack([X.ravel(),Y.ravel()],1)[F].mean(1);F=F[~((cxy[:,0]>hole[0])&(cxy[:,0]<hole[1])&(cxy[:,1]>hole[2])&(cxy[:,1]<hole[3]))]
        fastmesh('surf%d'%i,np.stack([X,Y,Z],-1).reshape(-1,3),F,m)
    return m
h=lambda x,y:float(M._L['f'](x,y))
def deco(ok,seed=1,R=34.,bush=60,tree=26,stone=300,tuft=160,boul=14,far=180,ymin=-1e9,small=None):
    """bushes, trees, granite boulders all round; ok(x,y) False = stays free"""
    r=random.Random(seed);M.leafcols(0)
    def pts(k,a,b,pw=1.6,ok=ok):
        o=[];t=0
        while len(o)<k and t<k*20:
            t+=1;q=a+(b-a)*r.random()**pw;w=r.uniform(0,TAU);x,y=math.cos(w)*q,math.sin(w)*q+2
            if y>ymin and ok(x,y):o.append((x,y,h(x,y)-.03))
        return o
    B.scatter(B.stones(6,8,B.ground('peb',('#5f2a1c','#9c4a30','#cf8a66'),2.,.6,.03),.5),pts(stone,1,R*.7,ok=small or ok),'pebbles',.03,.18,seed);B.scatter(D.drytufts(5,seed),pts(tuft,1,R,ok=small or ok),'grass',.7,1.6,seed+2);B.scatter(M.ferns(),pts(bush,3,R*1.6),'bush',.9,2.1,seed+3)
    T_=B.trees(4,5);ac=M.thorntrees(3);B.scatter(ac+T_[:2],pts(tree,8,R*2.2),'tr',.8,1.3,seed+4);B.scatter(B.stones(5,18,B.ground('gran',('#6f6460','#a3958c','#d2c5b8'),.7,.6,.05),.5),pts(boul,7,R*2.4),'boul',1.,4.5,seed+5);B.scatter(T_+ac,pts(far,R*2.2,300,1.1),'trfar',.9,1.7,seed+6)
def hut(seed=1,w=5.5,d=2.75):
    """18 x 9 feet, split bamboo walls, thatch"""
    k=K();wl=B.ground('bambw',('#8d6532','#c0935a','#e0bd86'),3.,.6,.02,streak=.8);th=B.ground('thatch',('#5f4526','#96713c','#c79f60'),2.4,1.,.06,streak=.9);dk=PL('dkd','#2a1a12',.95);po=PL('pole','#6b4a2a',.85,bump=.5,scale=18);H_=1.75;a,b=w/2,d/2
    k.add(B.box(0,0,0,w,d,H_),wl);k.add(([(-a,-b,H_),(-a,b,H_),(-a,0,H_+1.0),(a,-b,H_),(a,b,H_),(a,0,H_+1.0)],[(0,2,1),(3,4,5)]),wl)
    for s in(-1,1):
        u=b+.45;v=[(-a-.35,s*u,H_-.42),(a+.35,s*u,H_-.42),(a+.35,0,H_+1.12),(-a-.35,0,H_+1.12)];v+=[(x,y,z+.17) for x,y,z in v];k.add((v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]),th)
    k.add(B.box(-.6,-b-.01,0,.75,.05,1.5),dk);k.add(B.box(1.3,-b-.01,.85,.55,.05,.45),dk)
    for x in(-a,-a/2+.3,a/3,a):k.add(B.tube((x,-b-.03,0),(x,-b-.03,H_),.035,.035,6),po)
    return B._hide(k.build('hut%d'%seed))
def huts(pts,seed=1):
    o=hut(seed)
    for x,y,a in pts:inst(o,(x,y,h(x,y)-.05),a,1.)
def shed(x,y,w=9.,d=14.,hh=6.,rz=0.,name='shed'):
    """winding house: lime walls, tall windows, iron roof"""
    k=K();wl=B.ground('limew',('#b9a68a','#ddcdb2','#f0e6d2'),.6,.3,.03,streak=.5);rf=B.ground('irrf',('#5f2c1e','#8f4730','#b56a48'),.8,.3,.02,streak=.7);gl=PL('glz','#1d4a58',.25);a,b=w/2,d/2;k.add(B.box(0,0,-.3,w,d,hh+.3),wl);k.add(([(-a,-b,hh),(a,-b,hh),(0,-b,hh+2.4),(-a,b,hh),(a,b,hh),(0,b,hh+2.4)],[(0,1,2),(3,5,4)]),wl)
    for s in(-1,1):v=[(s*(a+.4),-b-.4,hh-.25),(s*(a+.4),b+.4,hh-.25),(0,b+.4,hh+2.5),(0,-b-.4,hh+2.5)];v+=[(p[0],p[1],p[2]+.14) for p in v];k.add((v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]),rf)
    for i in range(4):
        for s in(-1,1):k.add(B.box(s*a,-b+2+i*(d-4)/3,1.6,.1,1.2,2.6),gl)
    for x_ in(-2.6,0,2.6):k.add(B.box(x_,-b,1.5,1.2,.1,2.8),gl)
    o=k.build(name);o.location=(x,y,0);o.rotation_euler.z=math.radians(rz);return o
# =====================================================================  the winding wheel
def winder(R=5.335,half=1.05):
    """35 feet across, axis along x, origin in the middle"""
    k=K();red=ironm('wred',('#8a2f22','#b5452f'),.02);dk=ironm('wdk',('#2e3a40','#4d5f66'));br=NS.brass()
    for x in(-half,half):
        k.add(torx(R-.16,.16,x,96,10),red);k.add(torx(R-.62,.09,x,96,8),red)
        for i in range(12):a=i*TAU/12;k.add(rotx(B.box(x,0,.5,.12,.26,R-1.15,.62),a),red)
        k.add(torx(.55,.16,x,32,8),dk);k.add(drumx(.55,x-.16,x+.16,32),dk);k.add(torx(.30,.05,x*1.17,24,6),br)
    k.add(drumx(R-.32,-half,half,120),PL('drumw','#5b3a26',.8,bump=.5,scale=6));rp=PL('ropew','#3a3a38',.45,.7)
    for j in range(13):k.add(torx(R-.27,.05,-.84+j*.14,96,6),rp)
    k.add(B.tube((-half-1.5,0,0),(half+1.5,0,0),.27,.27,24),dk)
    for i in range(12):a=(i+.5)*TAU/12;k.add(rotx(B.tube((-half,0,3.2),(half,0,3.2),.05,.05,8),a),dk)
    o=k.build('winder',True);o.data.set_sharp_from_angle(angle=.7);return o
def hall(cz=5.75,half=1.05,w=15.,d=20.,hh=13.5,back=True):
    """winding house inside: teal lime walls, tall windows with blue sky behind, stone beds for the axle"""
    wl=B.ground('hallw',('#2f7178','#4b9799','#86c0ba'),.5,.3,.03,streak=.4);tr=PL('halltr','#e6d8b8',.8);st=B.ground('bedst',('#7a5a44','#a88468','#d3b394'),1.,.5,.03);fl=D.masonry('hallf',('#6a3a28','#95553a','#b97a56'),.6,.6,.02,.35,.7,.25);k=K();k.add(B.box(0,0,-.3,w+2,d+2,.3),fl);ir=ironm('wdk',('#2e3a40','#4d5f66'))
    def wall(f,L,n_):
        ww,wb,wt=1.7,2.0,8.6;c=[-L/2+(i+.5)*L/n_ for i in range(n_)];xs=[-L/2]+[q for x in c for q in(x-ww/2,x+ww/2)]+[L/2]
        for a,b in zip(xs[::2],xs[1::2]):k.add(f((a+b)/2,0,b-a,hh),wl)
        for x in c:k.add(f(x,0,ww,wb),wl);k.add(f(x,wt,ww,hh-wt),wl);k.add(f(x,wb-.12,ww+.3,.14,.55),tr);[k.add(f(x+u,wb,.07,wt-wb,.12),tr) for u in(-.56,0,.56)];[k.add(f(x,wb+(wt-wb)*q,ww,.07,.12),tr) for q in(.25,.5,.75)]
    wall(lambda x,z,a,h_,t=.4:B.box(x,d/2,z,a,t,h_),w,4)
    for s in(-1,1):wall(lambda y,z,a,h_,t=.4,s=s:B.box(s*w/2,y,z,t,a,h_),d,5)
    for i in range(5):y=-d/2+i*d/4;k.add(B.box(0,y,hh-.1,w,.22,.3),ir);[k.add(B.tube((q*w/2,y,hh),(0,y,hh+4.2),.10,.10,6),ir) for q in(-1,1)];k.add(B.tube((0,y,hh),(0,y,hh+4.2),.07,.07,6),ir);[k.add(B.tube((q*w/4,y,hh),(q*w/4,y,hh+2.1),.06,.06,6),ir) for q in(-1,1)]
    for s in(-1,1):k.add(B.box(s*(half+1.15),0,0,.9,3.6,cz-.42,.55),st);k.add(B.box(s*(half+1.15),0,cz-.45,.75,1.1,.9),ir)
    return k.build('hall')
def platform(x,y,rz=0.,z=1.1):
    """where the operator stands: boards, rail, three levers, a dial"""
    k=K();w=NS.wood('plw','#7a4a2c');ir=ironm('wdk',('#2e3a40','#4d5f66'));br=NS.brass();k.add(B.box(0,0,0,2.4,1.7,z),w)
    for i in range(4):k.add(B.box(-1.55-i*.28,0,0,.28,.9,z-.27*(i+1)),w)
    for a,b in(((-1.15,.8),(1.15,.8)),((1.15,.8),(1.15,-.8))):
        k.add(B.tube((*a,z+.95),(*b,z+.95),.028,.028,8),br)
        for t in(0,.5,1):p=V((*a,z)).lerp(V((*b,z)),t);k.add(B.tube(p,p+V((0,0,.95)),.022,.022,8),ir)
    k.add(B.box(.25,-.62,z,.9,.35,.75),ir);o=k.build('platf');o.location=(x,y,0);o.rotation_euler.z=math.radians(rz);L=[]
    for i in range(2):q=K();q.add(B.tube((0,0,0),(0,0,.62),.018,.015,8),ir);q.add(B.ball(0,0,.64,.038,n=12,m=8),PL('knob','#c23a26',.35));e=q.build('lever',True);e.parent=o;e.location=(.02+i*.34,-.62,z+.74);L.append(e)
    return o,L
def storeys(x,y,w=3.4,fh=3.5,n=3):
    """a three-floor house drawn in light beside the wheel; returns one object per floor"""
    m=PL('ghostl','#ffa012',.5,emit=1.25);m['air']=1;o=[]
    for i in range(n):
        k=K();z=i*fh;c=[(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+fh),(x-w/2,y,z+fh)]
        for a,b in zip(c,c[1:]+c[:1]):k.add(B.tube(a,b,.07,.07,8),m)
        for u in(-.8,.8):q=[(x+u-.38,y,z+1.0),(x+u+.38,y,z+1.0),(x+u+.38,y,z+2.3),(x+u-.38,y,z+2.3)];[k.add(B.tube(a,b,.04,.04,6),m) for a,b in zip(q,q[1:]+q[:1])]
        o.append(k.build('fl%d'%i,True));o[-1].visible_shadow=False
    return o
# =====================================================================  the whole mine, true depth
SHAFTS=[(0.,-3100.),(-360.,-1750.),(430.,-2250.),(-760.,-980.),(820.,-1350.)]
def netmat(name,c,e,far=1e5,fade=None):
    if name in B._M:return B._M[name]
    s=Sh(name);d=s.attr('d');f=s.val('front',far);hd=((d-f).abs()).ss(160.,0.);base=s.mix(d.ss(fade[1],fade[2]),s.mix(d.ss(fade[0],fade[1]),B.rgb(c),B.rgb('#b9dcd6')),B.rgb('#f08a3c')) if fade else B.rgb(c);s.set(Base_Color=(0,0,0,1),Emission_Color=s.mix(hd*.7,base,B.rgb('#fff0c0')),Emission_Strength=hd*e*1.2+e,Alpha=d.lt(f),Roughness=1.);s.m.surface_render_method='BLENDED';return s.done()
def network(mat,y=-22.,ws=13.,wl=7.,name='net',main=False,seed=3,step=None):
    r=random.Random(seed);v=[];f=[];d=[]
    def q(a,b,w,d0,d1,horiz):
        k=len(v);o=(0,0,w/2) if horiz else (w/2,0,0);v.extend([(a[0]-o[0],y,a[1]-o[2]),(b[0]-o[0],y,b[1]-o[2]),(b[0]+o[0],y,b[1]+o[2]),(a[0]+o[0],y,a[1]+o[2])]);f.append((k,k+1,k+2,k+3));d.extend([d0,d1,d1,d0])
    for i,(x,zb) in enumerate(SHAFTS):
        if main and i:continue
        N_=int(-zb/60)
        for j in range(N_):q((x,-60*j),(x,-60*(j+1)),ws if not i else ws*.7,60*j,60*(j+1),False)
        for z in np.arange(-130,zb-5,-(step or (118 if not main else 236))):
            for s in(-1,1):
                if r.random()<.12 and not main:continue
                L=r.uniform(90,400) if not main else 300;p=V((x,0,z+r.uniform(-14,14)*(not main)));dd=-z;m=max(2,int(L/45))
                for g in range(m):e=p+V((s*L/m,0,r.uniform(-4,4)));q((p.x,p.z),(e.x,e.z),wl,dd+g*L/m*.6,dd+(g+1)*L/m*.6,True);p=e;dd+=0
    return fastmesh(name,v,np.array(f),mat,False,dict(d=np.array(d)))
def bigcut(seed=1,cold=False):
    """three kilometres of rock in true size, sliced open, with the town on top"""
    op=lambda X,Z:X>1e9;s_=dict(front=-99999.) if 0 else {};mt=rockm('bigrk',zg=(-450.,-2950.),sc=.011,e=1.7);o=cutwall(-1700,1700,-4400,0,16.,op,1.,mt,relief=11.,seed=4,name='big');surf(near=(-420,420,0,620),fine=5.,front=0.,rough=3.,hills=.55,mat=B.ground('bigearth',('#6b2818','#9c4022','#a8713c'),.012,.5,.6));r=random.Random(seed)
    lode=PL('lode','#f2e8d6',.35,emit=.35);v=[];z=0
    while z>-4300:x=-140-.16*-z+26*math.sin(z*.006)+9*math.sin(z*.021);w=6+2.5*math.sin(z*.013);v+=[(x-w,-19.,z),(x+w,-19.,z)];z-=20
    B.mesh('lodeo',v,[(2*i+1,2*i,2*i+2,2*i+3) for i in range(len(v)//2-1)],lode)
    hs=hut(1);pt=[]
    for i in range(330):x,y=r.gauss(-60,330),r.uniform(20,420);(abs(x)>26 or y>90) and pt.append((x,y,0.))
    B.scatter([hs],pt,'town',1.3,2.3,3);M.leafcols(0);B.scatter(B.trees(4,5)+M.thorntrees(2),[(r.uniform(-900,900),r.uniform(6,900),-.1) for _ in range(420)],'bt',1.2,2.2,4)
    for x in(0,-360,430,-760,820):headframe(26.,3.6,6.,x=x)
    for x,y in((26,52),(-330,58),(455,66)):shed(x,y,13,18,8)
    return o
# =====================================================================  air
def airm(name,c0='#ff8a2a',c1='#4fd8d4',a=.55,e=1.3,sc=.55):
    """moving air: soft dashes on a sweep. keys 't' metres run, 'turn' metre where it changes from warm to cold, 'on' 0..1"""
    name='noair'+name
    if name in B._M:return B._M[name]
    s=Sh(name);u=s.attr('u');t=s.val('t',0.);tn=s.val('turn',1e5);on=s.val('on',1.);o=s.node('ShaderNodeObjectInfo');rd=N(s.nt,o.outputs['Random']);q=(u-t)*sc+rd*37.;k=(q*TAU*.32).sin()*.5+(q*TAU*.13+1.7).sin()*.5;al=k.ss(-.1,.9);l=s.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.5;f=1.-N(s.nt,l.outputs['Facing']);s.set(Base_Color=(0,0,0,1),Emission_Color=s.mix((u-tn).ss(-.5,.5),B.rgb(c0),B.rgb(c1)),Emission_Strength=e,Alpha=al*f*a*on,Roughness=1.,Specular_IOR_Level=0.);s.m.surface_render_method='BLENDED';return s.done()
def airs(paths,n,mat,speed=4.,r=.03):
    keyval(mat,'t',[(1,0),(n+1,speed*n/24)])
    for p in paths:
        p=D.smooth(p,8);L=len(p);o=sweep('air',p,[r*(.25+.75*math.sin(math.pi*min(1,max(0,j/(L-1))))) for j in range(L)],mat,8);o.visible_shadow=False
def fan(R=1.95,nb=6):
    """big mine fan, axis along y"""
    k=K();m=ironm('fanm',('#3b6e74','#6fa5a4'),.0);d=ironm('wdk',('#2e3a40','#4d5f66'));z2y=lambda part:([(x,-z,y) for x,y,z in part[0]],part[1])
    k.add(z2y(B.lathe(0,0,[(.10,-.34),(.34,-.28),(.42,-.10),(.42,.22),(.20,.30)],28)),d)
    for i in range(nb):
        a0=i*TAU/nb;v=[];n=12
        for j in range(n):
            t=j/(n-1);rr=.38+(R-.44)*t;w=(.34+.30*math.sin(t*2.4));tw=math.radians(52-26*t)
            for s in(-1,0,1):a=a0+s*w/rr*.55*math.cos(tw)+.16*t;y=s*w*.55*math.sin(tw)+(.03 if s==0 else 0);v.append((rr*math.cos(a),y,rr*math.sin(a)))
        k.add((v,[(j*3+q,j*3+q+1,j*3+q+4,j*3+q+3) for j in range(n-1) for q in(0,1)]),m)
    o=k.build('fan',True);o.data.set_sharp_from_angle(angle=.9);return o
def fanwall(R=2.0,w=3.4,z0=-2.6,z1=3.4,dp=1.1,mat=None):
    """wall round the fan (in the plane y=0), with an iron ring and three bars"""
    m=mat or D.masonry('fanw',('#8a4a34','#b56a4c','#d8977a'),.5,.16,.02,.7,.85,.3);k=K();n=64;c=[];q=[]
    for i in range(n):
        a=i*TAU/n;x,z=math.cos(a),math.sin(a);s=min(w/abs(x) if x else 1e9,(z1 if z>0 else -z0)/abs(z) if abs(z)>1e-6 else 1e9);c.append((x*R,z*R));q.append((x*s,z*s))
    v=[(x,-.0,z) for x,z in c]+[(x,0.,z) for x,z in q]+[(x,dp,z) for x,z in c];k.add((v,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[(i,2*n+i,2*n+(i+1)%n,(i+1)%n) for i in range(n)]),m);ir=ironm('wdk',('#2e3a40','#4d5f66'));t=D.torus(R,.09,72,8);k.add(([(x,-z-.02,y) for x,y,z in t[0]],t[1]),ir)
    for i in range(3):a=i*TAU/3+math.pi/2;k.add(B.tube((0,.62,0),(math.cos(a)*R,.62,math.sin(a)*R),.055,.055,8),ir)
    o=k.build('fanwall');return o
# =====================================================================  small things
def tea(s=1.):
    """a small glass of tea"""
    k=K();g=I.glassm('teag','#dff2f2',.10);t=PL('teal','#7c3208',.12,emit=.10);k.add(B.lathe(0,0,[(.024,.004),(.029,.05),(.0325,.088),(.0322,.0885),(.001,.0886)],32),t);k.add(D.torus(.0365,.0016,40,6),g);o=k.build('tea',True);v,f=B.lathe(0,0,[(.027,0),(.029,.004),(.0325,.05),(.0365,.105)],32);q=B.mesh('teagl',v,f[:-2],g,True);q.parent=o;rim=B.mesh('rim',*D.torus(.0365,.0014,40,6),PL('rimw','#f2fbfa',.1,emit=.3),True);rim.parent=o;rim.location.z=.105;b=B.mesh('bse',*B.lathe(0,0,[(.026,0),(.027,.004),(.024,.006)],32),PL('rimw','#f2fbfa',.1,emit=.3),True);b.parent=o;o.scale=(s,)*3;return o
def goldm(e=.35):
    if 'gold' in B._M:return B._M['gold']
    s=Sh('gold');p=s.node('ShaderNodeTexCoord').outputs['Object'];n=s.noise(p,600,3,.5);s.set(Base_Color='#ffc02e',Metallic=1.,Roughness=.24,Emission_Color='#ffb01e',Emission_Strength=e);s.bump(n,.12,.0003);return s.done()
def die(a=.009):
    """the gold of an average tonne: a cube of 9 mm"""
    o=B.mesh('die',*B.box(0,0,0,a,a,a),goldm());b=o.modifiers.new('b','BEVEL');b.width=a*.09;b.segments=3;return o
def coinm():return PL('coinm','#a9a294',.50,.75)
def coin(r=.016,t=.0022):return B.mesh('coin',*B.lathe(0,0,[(r*.96,0),(r,t*.2),(r,t*.8),(r*.95,t),(r*.88,t*.82),(r*.5,t*.80),(.001,t*1.0)],36),coinm(),False)
def bundle(c='#c9a25a',s=1.,seed=1):
    """belongings tied in a cloth"""
    r=random.Random(seed);k=K();m=PL('bd'+c,c,.95,bump=.5,scale=30);v,f=B.ball(0,0,.13,.20,.17,.14,22,16);v=[tuple(V(p)+V((p[0],p[1],0)).normalized()*.018*math.sin(math.atan2(p[1],p[0])*9+p[2]*14)*(1-abs(p[2]-.13)/.16)) for p in v];k.add((v,f),m)
    for a in(.4,2.0,3.6,5.1):k.add(B.tube((0,0,.25),(math.cos(a)*.10,math.sin(a)*.08,.33),.022,.034,8),m)
    k.add(B.ball(0,0,.265,.045,.04,.03,12,8),m);o=k.build('bundle',True);o.scale=(s,)*3;return o
def onhead(P,o,dz=.0):
    """returns hold(p,i): a load on the head"""
    give(P,o);o.scale=(P.h*o.scale.x,)*3
    def f(p,i,S_='R'):
        Q,X=p.g('head');put(P,o,i,X+Q@V((0,.012,P.top-p.J['head'].z-.025+dz)),Q)
        if S_:x=-1 if S_=='R' else 1;grip(p,S_,X+Q@V((x*.185,-.02,P.top-p.J['head'].z+.10)),.35,(0,-.3,1),(-x*.3,-.2,1))
    return f
def carbide(P=None,n=60,e=12.):
    """brass lamp with a small white flame (after the 1930s)"""
    k=K();b=NS.brass();k.add(B.lathe(0,0,[(.030,-.05),(.034,-.045),(.034,.0),(.028,.008),(.028,.045),(.018,.055),(.010,.065),(.004,.066)],24),b);k.add(B.tube((0,-.02,.03),(0,-.055,.04),.005,.004,8),b);a=np.linspace(0,TAU,24,endpoint=False);v=[(math.cos(q)*.012,-.030,.04+math.sin(q)*.012) for q in a]+[(math.cos(q)*.045,-.048,.04+math.sin(q)*.045) for q in a];k.add((v,[(i,(i+1)%24,24+(i+1)%24,24+i) for i in range(24)]),b);o=k.build('carb',True);fl=flameobj(.030,n,4,2.6);fl.parent=o;fl.location=(0,-.056,.040);fl.rotation_euler.x=1.2;l=lamp((0,-.12,.06),e,(1,.90,.74),.04,o)
    if P:give(P,o);o.scale=(P.h,)*3
    return o
def smoke(p,f0,n,H_=.34,a=.5,seed=1,r=.006,dx=0.):
    """one thread of smoke that rises and thins out"""
    m=B._M.get('noairsmoke')
    if not m:
        s=Sh('noairsmoke');u=s.attr('u');f=s.val('front',0.);k=s.val('a',a);s.set(Base_Color=(0,0,0,1),Emission_Color='#cfe2e6',Emission_Strength=.9,Roughness=1.,Alpha=(u-f).ss(.02,-.06)*k*(1.-u/H_*.85),Specular_IOR_Level=0.);s.m.surface_render_method='BLENDED';m=s.done()
    q=random.Random(seed);P=[(p[0]+dx*t*t+.022*math.sin(t*9+seed)*t*2,p[1]+.01*math.sin(t*7),p[2]+H_*t) for t in np.linspace(0,1,40)];o=sweep('smk',P,[r*(.35+1.6*j/39) for j in range(40)],m,8);o.visible_shadow=False;keyval(m,'front',[(max(1,f0-1),-.1),(f0,0.),(f0+int(H_*80),H_*1.1),(n+f0+60,H_*1.1)]);keyval(m,'a',[(f0,a),(f0+22,a*.8),(f0+70,a*.25)]);return o
def burst(pos,n,tau,count=60,v=3.2,dirn=(0,-1,.1),spread=.9,s=(.02,.12),mat=None,seed=2,f0=1,ground=None):
    """stones thrown out of the wall; tau(frame) = seconds since the burst (slow it to freeze them)"""
    r=random.Random(seed);st=B.stones(5,seed+30,mat or rockm(),.5);dv=V(dirn).normalized()
    for i in range(count):
        o=B.link(bpy.data.objects.new('bst',st[i%5].data));d=(dv+V((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1)))*.45*spread).normalized()*v*r.uniform(.25,1.15);p0=V(pos)+V((r.gauss(0,.16),0,r.gauss(0,.22)));sz=s[0]+(s[1]-s[0])*r.random()**2.2;w=V((r.uniform(-7,7),r.uniform(-7,7),r.uniform(-7,7)))
        for g in range(1,n+1,2):
            t=tau(g);q=p0+d*max(t,0)+V((0,0,-4.9*max(t,0)**2))
            if ground is not None:q.z=max(q.z,ground+sz*.3)
            o.location=q;o.rotation_euler=w*max(0,t);o.scale=(sz*min(1,max(0,t*14)),)*3
            for a in('location','rotation_euler','scale'):o.keyframe_insert(a,frame=g)
def headpt(P,f):
    bpy.context.scene.frame_set(int(f));bpy.context.view_layer.update();return P.arm.matrix_world@P.arm.pose.bones['head'].matrix
def beads(P,n,L,r=.0034):
    """sweat: L=[(x, z from, z to, frame it starts)] in head space (metres from the head joint); each bead slides down on the skin"""
    m=B._M.get('sweat') or PL('sweat','#e8b890',.03,emit=.02);dg=bpy.context.evaluated_depsgraph_get();sc=bpy.context.scene;O=[B.mesh('bead',*B.ball(0,0,0,r,r*.8,r*1.35,14,10),m,True) for _ in L];mt={}
    for o in O:o.hide_render=False
    for g in list(range(1,n+1,2))+[n+1]:
        M_=headpt(P,g);ev=P.body.evaluated_get(bpy.context.evaluated_depsgraph_get());I_=ev.matrix_world.inverted();R=(I_.to_3x3()@M_.to_3x3())
        for o,(x,z0,z1,f0) in zip(O,L):
            k=max(0,(g-f0)/max(1,n-f0));z=z0+(z1-z0)*k**1.5;a=I_@(M_@V((x,-.45,z)));ok,hit,nn,_=ev.ray_cast(a,(R@V((0,1,0))).normalized(),distance=1.)
            if ok:o.location=ev.matrix_world@hit;o.keyframe_insert('location',frame=g)
            q=.35+.65*min(1,max(0,(g-f0+10)/10));o.scale=(q,)*3;o.keyframe_insert('scale',frame=g)
def onlyarm(P,S_='R'):
    """hide everything but one arm (for a look through his own eyes)"""
    o=P.body;nm={g.index:g.name for g in o.vertex_groups};keep_=('fore'+S_,'ftw'+S_,'hand'+S_)+tuple(f'{q}{i}{S_}' for q in('ind','mid','ring','pin','thu') for i in range(3));g=o.vertex_groups.new(name='armonly');ix=[v.index for v in o.data.vertices if v.groups and nm[max(v.groups,key=lambda q:q.weight).group] in keep_];g.add(ix,1.,'REPLACE');m=o.modifiers.new('mk','MASK');m.vertex_group='armonly'
def waterpl(x0,x1,y0,y1,z=0.,name='mwat',cols=('#06363f','#0f6f7a','#7fd0cf')):
    m=D.tankwater(name,1.,0.,*cols);o=B.mesh('wat',[(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)],[(0,1,2,3)],m);o.location.z=z;return o,m
def pole(hh=8.5):
    k=K();w=PL('jarrah','#6d3222',.85,bump=.5,scale=8);c=PL('insul','#e6f0ea',.2);k.add(B.tube((0,0,-.6),(0,0,hh),.15,.10,10),w)
    for z in(hh-.45,hh-1.35):
        k.add(B.box(0,0,z,2.0,.12,.14),w)
        for x in(-.85,.85):k.add(B.lathe(x,0,[(.05,z+.14),(.075,z+.18),(.06,z+.24),(.075,z+.28),(.03,z+.34)],12),c)
    return k.build('pole')
def wire(a,b,sag,r=.02,mat=None,k=26):
    a,b=V(a),V(b);return sweep('wr',[tuple(a.lerp(b,t)-V((0,0,sag*4*t*(1-t)))) for t in np.linspace(0,1,k)],[r]*k,mat or PL('wire2','#3a3230',.5,.5),6)
def vapour(x,y,z,n,s=.07,rise=.26,a=.05,k=3,seed=1):
    """thin steam: soft puffs that are born, rise and vanish"""
    r=random.Random(seed);m=B._M.get('puffva')
    if not m:q=Sh('puffva');l=q.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.5;f=1.-N(q.nt,l.outputs['Facing']);q.set(Base_Color=(0,0,0,1),Emission_Color='#f4efe8',Emission_Strength=.8,Roughness=1.,Alpha=(f**2.5)*a,Specular_IOR_Level=0.);q.m.surface_render_method='BLENDED';m=q.done()
    p=B._hide(B.mesh('puffv',*B.ball(0,0,0,1,n=18,m=12),m,True))
    for f0 in range(-40,n,k):
        o=B.link(bpy.data.objects.new('pv',p.data));o.visible_shadow=False;dx=r.uniform(-.2,.2)*s;h_=r.uniform(0,6)
        for j in range(0,41,4):u=j/40;q=max(.00001,s*(.22+.75*u)*min(1,u*5)*min(1,(1-u)*2.));o.location=(x+dx+.30*s*math.sin(u*5+f0*.13),y+dx*.5,z+rise*u);o.scale=(q,q,q*1.35);o.keyframe_insert('location',frame=f0+j);o.keyframe_insert('scale',frame=f0+j)
# =====================================================================  second pass: pinch, turban fold, coin, powder
def tips(p,S_='R',l=.020):
    """where the tips of first finger and thumb meet (person space)"""
    o=[]
    for b in('ind','thu'):a,c=p.g(b+'1'+S_)[1],p.g(b+'2'+S_)[1];J=p.J;o.append(c+(p.g(b+'2'+S_)[0]@(J[b+'2'+S_]-J[b+'1'+S_])).normalized()*l)
    return (o[0]+o[1])/2
TUCK=V((.16,.22,.96)).normalized()
def fold(P,at_=(.092,-.005),c='#c23a26'):
    """an extra fold on the side of his head cloth that holds the candle. returns (fold object, S): S = where the candle goes in, head space. key it with put(P,o,i,X,Q) of the head"""
    M_=headpt(P,1);ev=P.body.evaluated_get(bpy.context.evaluated_depsgraph_get());I_=ev.matrix_world.inverted();a=I_@(M_@V((at_[0],at_[1],.60)));d=(I_.to_3x3()@M_.to_3x3()@V((0,0,-1))).normalized();ok,hit,*_=ev.ray_cast(a,d,distance=1.);s=M_.inverted()@(ev.matrix_world@hit) if ok else V((at_[0],at_[1],.22))
    p=[];n=15
    for j in range(n):t=j/(n-1);w=math.pi*(1.08-1.16*t);p.append((s.x-.012+.034*math.sin(w),s.y-.050*math.cos(w)*1.15,s.z-.006-.020*abs(2*t-1)**2))
    o=sweep('fold',p,[.010+.008*math.sin(math.pi*j/(n-1)) for j in range(n)],PL('foldm',c,.9,bump=.5,scale=60),12);give(P,o);o.scale=(P.h,)*3;return o,s
def tucked(s,slide=0.):
    """candle origin and direction when its lower half is in the fold"""
    return s-TUCK*(.022-slide),TUCK
def silver(r=.024,t=.0030):
    """a silver coin: raised rim, a ring of petals, a dot"""
    m=PL('silv','#d9dade',.30,.75,emit=.06);m2=PL('silvd','#2f3138',.75,.2);k=K();k.add(B.lathe(0,0,[(r*.97,0),(r,t*.2),(r,t),(r*.985,t*1.25),(r*.90,t*1.25),(r*.87,t*.75)],48)[0:2] and (lambda q:(q[0],q[1][:-1]))(B.lathe(0,0,[(r*.97,0),(r,t*.2),(r,t),(r*.985,t*1.25),(r*.90,t*1.25),(r*.87,t*.75)],48)),m);k.add(B.lathe(0,0,[(r*.875,t*.5),(r*.875,t*.76)],48),m2)
    for i in range(8):a=i*TAU/8;c=(math.cos(a)*r*.50,math.sin(a)*r*.50);v,f=B.ball(0,0,0,r*.24,r*.085,t*.5,12,8);k.add(([(c[0]+x*math.cos(a)-y*math.sin(a),c[1]+x*math.sin(a)+y*math.cos(a),t*.78+z) for x,y,z in v],f),m)
    k.add(B.ball(0,0,t*.78,r*.13,r*.13,t*.6,14,8),m);o=k.build('silver',True);o.data.set_sharp_from_angle(angle=.6);return o
def powder(R=1.,H_=.40,seed=3):
    """a rough heap of crushed rock: steep grainy sides, small slides, bits at the foot"""
    na,nr=170,80;a=np.linspace(0,TAU,na,endpoint=False);q=np.linspace(0,1.12,nr);A,Q_=np.meshgrid(a,q);ed=1+.13*fb(np.cos(A)*1.6,np.sin(A)*1.6,o=4,s=seed);X,Y=np.cos(A)*Q_*R*ed,np.sin(A)*Q_*R*ed;Z=H_*np.clip(1-Q_,0,1)**.92+.055*fb(X*3.2,Y*3.2,o=4,s=seed+2)*S(1.05-Q_,0,.3)+.030*fb(X*13,Y*13,o=3,s=seed+5)*S(1.1-Q_,0,.25)-.03*S(Q_,.95,1.12)
    m=B.ground('powd',('#6f756e','#a9aea4','#dcded4'),11.,1.,.02);o=fastmesh('cone',np.stack([X,Y,Z],-1).reshape(-1,3),gridf(na,nr,True),m,False);return o,m
def contact(x,y,z,r=.06,a=.62):
    """soft dark shadow where a thing stands"""
    m=B._M.get('noairshade')
    if not m:
        s=Sh('noairshade');_,_,_z=s.xyz(s.pos());tc=s.node('ShaderNodeTexCoord');u,v,_w_=s.xyz(tc.outputs['Object']);d=(u*u+v*v).sqrt();s.set(Base_Color=(.02,.008,.004,1),Roughness=1.,Specular_IOR_Level=0.,Alpha=d.ss(1.,.35)*a);s.m.surface_render_method='BLENDED';m=s.done()
    o=B.mesh('shade',[(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[(0,1,2,3)],m);o.location=(x,y,z);o.scale=(r,r*.8,1);o.visible_shadow=False;return o
