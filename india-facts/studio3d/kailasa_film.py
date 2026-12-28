"""Kailasa, how it was cut. Blender -b --factory-startup -P kailasa_film.py -- still|film <shot> [<shot> ...]
Shot times are raw narration seconds; the film runs at TEMPO."""
import sys,os,math,random,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,lib as B,ellora as E,temple as TM
from lib import V
TEMPO=1.12;FPS=24
T=[('s01',0),('s02',2.94),('s03',4.70),('s04',7.58),('s05',11.17),('s06',14.90),('s07',16.30),('s08',18.80),('s09',21.02),('s10',24.14),('s11',26.70),('s12',29.26),('s13',32.33),('s14',36.01),('s15',38.14),('s16',40.60),('s17',45.10),('s18',48.12),('s19',51.98),('s20',54.30),('s21',58.94),('s22',62.38),('s23',65.82),('s24',69.31),('s25',72.30),('s26',75.34),('s26b',77.34),('s27',80.22),('s28',82.94),('s29',87.74),('s29b',90.62),('s30',93.00),('s30b',96.90),('s31',98.78),('s32',103.80),('s33',107.98),('s34',110.86),('s35',115.88),('s36',119.42),('s37',121.98),('s38',124.95),('end',127.7)]
F={a:(round(t/TEMPO*FPS),round(T[i+1][1]/TEMPO*FPS)) for i,(a,t) in enumerate(T[:-1])}
N=lambda s:F[s][1]-F[s][0]
SUN=dict(elev=46,az=152,strength=5.0,fill=.5)
def world(temple=True,plaster=False,rim=True,near=None,far=True,**k):
    q={**SUN,**k};B.day(**q);P=E.hill(rimmed=rim,near=near,far=far);P['t']=TM.build(mat=B.plaster() if plaster else TM.stone()) if temple else {};return P
def parts(P,show):
    for k,o in P['t'].items():
        for x in(o if isinstance(o,(list,tuple)) else [o]):
            if hasattr(x,'hide_render'):x.hide_render=k not in show
ALL=('shikhara','roof','walls','plinth','nandi','gate','pillars','elephants');BODY=ALL[:5]+('pillars','elephants')
def done(P):E.set_levels(P,0,0);P['block'].hide_render=True;parts(P,ALL)
def chips(pos,frames,n=9,seed=1,s=.05,v=2.6,mat=None,dirn=(0,-1,0)):
    """stone chips thrown from pos at each strike frame"""
    r=random.Random(seed);st=B.stones(4,seed,mat or TM.stone(),1.0)
    for f in frames:
        for i in range(n):
            o=B.link(bpy.data.objects.new('chip',r.choice(st).data));a=r.uniform(-1.2,1.2);d=V((math.sin(a),0,0))+V(dirn)*r.uniform(.3,1);d=d.normalized()*v*r.uniform(.5,1.2);up=r.uniform(1.2,3);S=s*r.uniform(.35,1.1);o.scale=(0,0,0);o.keyframe_insert('scale',frame=f-1);o.scale=(S,)*3;o.keyframe_insert('scale',frame=f)
            for k in range(0,15,2):
                t=k/24;p=V(pos)+d*t+V((0,0,up*t-4.9*t*t));o.location=p;o.rotation_euler=(t*9*r.random(),t*12,t*7);o.keyframe_insert('location',frame=f+k);o.keyframe_insert('rotation_euler',frame=f+k)
            o.scale=(0,0,0);o.keyframe_insert('scale',frame=f+15)
def dust(pos,f0,f1,n=14,r0=1.2,seed=3,colr='#d8c6a8',a=.13):
    """soft dust: growing, thinning puffs"""
    r=random.Random(seed);m,nt,b=B._nt('dust%d'%seed);b.inputs['Base Color'].default_value=B.rgb(colr);b.inputs['Roughness'].default_value=1;lw=B._n(nt,'ShaderNodeLayerWeight');lw.inputs[0].default_value=.35;mr=B._n(nt,'ShaderNodeMapRange');mr.inputs[1].default_value=0;mr.inputs[2].default_value=.8;mr.inputs[3].default_value=a;mr.inputs[4].default_value=0;nt.links.new(lw.outputs['Facing'],mr.inputs[0]);nt.links.new(mr.outputs[0],b.inputs['Alpha'])
    try:m.surface_render_method='BLENDED'
    except Exception:pass
    v,f=B.ball(0,0,0,1,n=16,m=10);q=B._hide(B.mesh('puff',v,f,m,True))
    for i in range(n):
        o=B.link(bpy.data.objects.new('puff',q.data));s=f0+int((f1-f0)*r.random()*.8);p=V(pos)+V((r.uniform(-1,1)*r0*2,r.uniform(-1,1)*r0*2,0));L=r.randint(20,40)
        try:o.visible_shadow=False
        except Exception:pass
        for k,(e,z) in enumerate(((0,0),(.35,.7),(1,1.25))):o.scale=(max(.001,e*r0*(1 if k<2 else 1.5)),)*3;o.location=p+V((0,0,z*r0));o.keyframe_insert('scale',frame=s+int(L*k/2));o.keyframe_insert('location',frame=s+int(L*k/2))
        o.scale=(.001,)*3;o.keyframe_insert('scale',frame=s+L+1)
def truck():
    c=[B.plain('trk%d'%i,h,.45) for i,h in enumerate(('#e8a020','#c23a28','#2a6fb0','#3a9a58'))];dk=B.plain('tyre','#1c1a1a',.9);gl=B.plain('glass','#20303c',.15);out=[]
    for i,m in enumerate(c):
        ob=B.join_mesh('truck%d'%i,[B.box(0,-2.6,1.0,2.4,1.7,2.0,.96),B.box(0,1.2,1.0,2.5,5.6,.25),B.box(-1.2,1.2,1.2,.1,5.6,1.5),B.box(1.2,1.2,1.2,.1,5.6,1.5),B.box(0,3.95,1.2,2.5,.1,1.5),B.box(0,-1.6,1.2,2.5,.1,1.9)],m)
        g=B.join_mesh('tw',[B.box(0,-3.47,1.9,2.0,.06,.85)],gl);w=B.join_mesh('tt',[B.tube((x-.22,y,.5),(x+.22,y,.5),.5,n=14) for x in(-1.0,1.0) for y in(-2.6,1.4,2.7)],dk);st=B.join_mesh('tl',[B.ball(random.Random(k*7+i).uniform(-.8,.8),random.Random(k*3+i).uniform(-1,3.4),2.4,.6,.7,.55,n=7,m=5) for k in range(16)],TM.stone())
        for q in(g,w,st):
            q.data.materials;q.select_set(True)
        ob.select_set(True);bpy.context.view_layer.objects.active=ob;bpy.ops.object.join();ob.select_set(False);out.append(B._hide(ob))
    return out
def tower10():
    """a ten-storey block of flats, 30 m"""
    P=[];W=[];
    for i in range(10):
        z=i*3.0;P.append(B.box(0,0,z,5.4,7.0,2.86));P.append(B.box(0,0,z+2.86,5.9,7.6,.14))
        for y in(-2.2,0,2.2):W+= [B.box(-2.71,y,z+.8,.06,1.2,1.4),B.box(2.71,y,z+.8,.06,1.2,1.4)]
        for x in(-1.5,1.5):W.append(B.box(x,-3.51,z+.8,1.3,.06,1.5))
    a=B.join_mesh('flats',P,B.plain('flat','#f3e6cf',.7));w=B.join_mesh('win',W,B.plain('win','#ffcf70',.3,emit=2.2));w.parent=a;return a
def scaffold(z1,w=16,d=22,y=0):
    P=[]
    for i in range(7):
        for s in(-1,1):P.append(B.tube((s*w/2,y-d/2+i*d/6,0),(s*w/2,y-d/2+i*d/6,z1),.13))
    for i in range(6):P+=[B.tube((-w/2+i*w/5,y-d/2,0),(-w/2+i*w/5,y-d/2,z1),.13)]
    for k in range(int(z1/3)+1):
        z=k*3+.4
        for s in(-1,1):P+=[B.tube((s*w/2,y-d/2-.6,z),(s*w/2,y+d/2+.6,z),.11),B.box(s*(w/2-.5),y,z,1.1,d,.09)]
        P+=[B.tube((-w/2-.6,y-d/2,z),(w/2+.6,y-d/2,z),.11),B.box(0,y-d/2+.5,z,w,1.1,.09)]
    return B.join_mesh('scaf',P,B.plain('bamboo','#b98a4c',.8,bump=.4,scale=6))
def clip_grow(obs,z0,z1,f0,f1,below=True):
    """show a model only below (or above) a rising (or falling) height, by a boolean-free trick: a holdout in the material"""
    for o in obs:
        for sl in o.material_slots:
            m=sl.material
            if not m or m.get('clip'):continue
            nt=m.node_tree;b=nt.nodes['Principled BSDF'];g=B._n(nt,'ShaderNodeNewGeometry');s=B._n(nt,'ShaderNodeSeparateXYZ');nt.links.new(g.outputs['Position'],s.inputs[0]);q=B._n(nt,'ShaderNodeMath',operation='LESS_THAN' if below else 'GREATER_THAN');nt.links.new(s.outputs[2],q.inputs[0]);nt.links.new(q.outputs[0],b.inputs['Alpha']);m['clip']=1
            for f,z in((f0,z0),(f1,z1)):q.inputs[1].default_value=z;q.inputs[1].keyframe_insert('default_value',frame=f)
try:import people as H
except Exception as e:H=None;print('NO PEOPLE',e)
def folk(kind,loc,rz=0,seed=0,anim=None,f=(1,100),**k):
    p=H.person(kind,seed,**{a:b for a,b in k.items() if a in('build','beard','skin')});p.root.location=loc;p.root.rotation_euler=(0,0,math.radians(rz));r=None
    if anim:r=getattr(H,anim)(p,f[0],f[1],**k.get('kw',{}))
    return p,r
def top_z(x,y,L):return min(E.h(x,y),max(0,L+E.rough(x+7,y-3,0)*.9))
def floor_z(x,y,L):return min(E.h(x,y),max(0,L+E.rough(x,y,0)*.8))
def gz(x,y):
    """ground a person stands on: the cut floor in front of the gate is level"""
    return 0.0 if abs(x)<E.X0 and y>E.Y0 else E.h(x,y)
def bounce(az=270,e=1.6,elev=30):
    """sunlight thrown back by the pale rock: lifts deep shade, casts no shadow"""
    d=bpy.data.lights.new('bounce','SUN');d.energy=e;d.use_shadow=False;d.color=(1,.94,.86);o=B.link(bpy.data.objects.new('bounce',d));a,q=math.radians(az),math.radians(elev);o.rotation_euler=V((math.sin(a)*math.cos(q),math.cos(a)*math.cos(q),math.sin(q))).to_track_quat('Z','Y').to_euler()
def slab(cx,cy,R=3.2,H_=.5,seed=3,g=None):
    """a bare rock outcrop on the grass; returns its height function"""
    g=g or E.h;z=lambda x,y:g(x,y)-.25+(H_+.25)*max(0,1-(math.hypot(x-cx,(y-cy)*1.15)/R)**4)*(1+.10*B.fbm(x,y,.7,4,seed))
    k=56;v=[(cx-R+2*R*i/k,cy-R+2*R*j/k) for j in range(k+1) for i in range(k+1)];B.mesh('slab',[(x,y,z(x,y)) for x,y in v],[(j*(k+1)+i,j*(k+1)+i+1,(j+1)*(k+1)+i+1,(j+1)*(k+1)+i) for j in range(k) for i in range(k)],TM.stone(),True);return z
def clear_trees(x0,x1,y0,y1):
    for o in bpy.data.objects:
        if o.name.startswith(('trees','tree','rim','bush')) and x0<o.location.x<x1 and y0<o.location.y<y1:o.hide_render=True
def rk(x,y,z,L,up=.6):return(x,y,max(z,top_z(x,y,L)+up))  # camera never inside the rock
# ================= shots: each builds its scene, keys 1..n and returns nothing =================
def s01(n):
    P=world();done(P);c=B.cam(24);B.move(c,[(0,(-34,-46,58),(0,40,20)),(1,(-20,-52,30),(0,34,10))],1,n)
def s02(n):
    P=world();parts(P,ALL);a=max(3,n-7);E.set_levels(P,40,40,1)
    for f,l,k in((1,40,40),(int(n*.35),2,36),(a,0,0),(n,0,0)):E.set_levels(P,l,k,f)
    for q,u in(('gate',.62),('nandi',.6),('pillars',.6),('elephants',.7)):
        o=P['t'][q]
        for f,h in((1,True),(int(n*u),False)):o.hide_render=h;o.keyframe_insert('hide_render',frame=f)
    c=B.cam(24);B.move(c,[(0,(-46,-50,52),(0,34,12)),(1,(-38,-50,46),(0,34,12))],1,n)
def s03(n):
    P=world(az=228,elev=52);done(P);bounce(262,2.2,30);c=B.cam(38,8);B.move(c,[(0,(-20.3,24,6),(-10,33,6.4)),(1,(-20.5,30,10.5),(-10,38.5,11))],1,n)
def s04(n):
    P=world();done(P);c=B.cam(26);B.move(c,[(0,(-6,8,34),(0,46,22)),(1,(-44,-58,72),(0,38,8))],1,n)
def heap(cx,cy,R,H_,n,seed=4,s=(.5,1.8)):
    r=random.Random(seed);m=TM.stone()
    def z(x,y):
        q=math.hypot(x-cx,y-cy)/R;return H_*max(0,1-q)**.9*(1+.16*B.fbm(x,y,.12,3,8))-.3
    st=int(R*2);v=[];f=[]
    for j in range(st+1):
        for i in range(st+1):x=cx-R+2*R*i/st;y=cy-R+2*R*j/st;v.append((x,y,z(x,y)))
    for j in range(st):
        for i in range(st):a=j*(st+1)+i;f.append((a,a+1,a+st+2,a+st+1))
    B.mesh('heap',v,f,m,True);S=B.stones(8,seed,m);pt=[]
    for i in range(n):
        q=R*math.sqrt(r.random());a=r.uniform(0,6.28);x,y=cx+math.cos(a)*q,cy+math.sin(a)*q;pt.append((x,y,z(x,y)+.05))
    B.scatter(S,pt,'heapst',s[0],s[1],seed);return z
def s05(n):
    P=world();done(P);heap(-4,-52,24,21,5200);c=B.cam(26);B.move(c,[(0,(-30,-96,6),(-3,-50,10)),(1,(-14,-104,17),(-2,-40,12))],1,n)
def s06(n):
    P=world();done(P);c=B.cam(24);B.move(c,[(0,(-14,-104,17),(-2,-40,8)),(1,(-14,-104,17),(-40,-60,4))],1,n)
def s07(n):
    P=world(az=165,elev=38);done(P);c=B.cam(22);B.move(c,[(0,(-13,-50,13),(0,24,13)),(1,(-3,-42,22),(0,32,14))],1,n)
def s08(n):
    P=world();done(P);c=B.cam(26);B.move(c,[(0,(150,-330,300),(0,40,0)),(1,(24,-70,60),(0,34,8))],1,n)
def s09(n):
    y=-30;P=world(temple=False,rim=False,az=212,elev=42,near=(3,y,13,5200));E.intact(P);g=E.h
    folk('king',(0,y,g(0,y)),-42,1,'talk',(1,n));folk('master',(1.5,y+1.0,g(1.5,y+1)),-60,2,'stand',(1,n))
    for i,(x,d) in enumerate(((2.9,2.0),(-1.7,2.4),(3.6,3.6))):folk('worker',(x,y+d,g(x,y+d)),-45+i*12,10+i,'stand',(1,n))
    z=g(0,y);c=B.cam(40,4.6);B.move(c,[(0,(-2.9,y-4.0,z+1.3),(.45,y+.4,z+1.45)),(1,(-2.3,y-3.3,z+1.45),(.45,y+.5,z+1.5))],1,n)
def model(P,x,y,s,keep=('shikhara','roof','walls','plinth')):
    e=B.link(bpy.data.objects.new('m',None));o2=[]
    for k in keep:
        o=B.link(bpy.data.objects.new('c'+k,P['t'][k].data));o.parent=e;o2.append(o)
    e.location=(x,y,0);e.scale=(s,)*3;return e,o2
def flat(col_='#d9b98a'):
    B.mesh('g',[(-400,-400,0),(400,-400,0),(400,400,0),(-400,400,0)],[(0,1,2,3)],B.ground('sand',('#b98f5c','#d8b27c','#ecd0a0'),.12,.4,.05))
def meadow():
    """green valley floor with trees and low hills, for the two building methods"""
    r=random.Random(5);h=lambda x,y:max(0,(math.hypot(x,y-40)-95)*.16)*(1+.7*B.fbm(x,y,.012,4,3))+.12*B.fbm(x,y,.08,3,8)
    B.terrain(h,-330,330,-150,520,4,B.hill());pt=[]
    while len(pt)<420:
        x,y=r.uniform(-300,300),r.uniform(-60,480);d=math.hypot(x,y-40)
        if d>46 and not(x<-30 and y<70 and y>-70) and r.random()<min(1,d/170):pt.append((x,y,h(x,y)-.1))
    B.scatter(B.trees(),pt,'mtrees',.7,1.5,6)
def s10(n):
    B.day(46,150,5,fill=.5);meadow();P={'t':TM.build(mat=TM.stone())}
    for k in P['t']:P['t'][k].hide_render=k not in('shikhara','roof','walls','plinth')
    clip_grow([P['t'][k] for k in('shikhara','roof','walls','plinth')],25.5,-.5,1,int(n*.9),False)
    c=B.cam(26);B.move(c,[(0,(-52,-34,34),(0,42,14)),(1,(-60,-20,30),(0,42,16))],1,n)
def s11(n):
    y=-30;P=world(temple=False,rim=False,az=215,elev=40,near=(4,y,13,5200));E.intact(P);z=E.h(0,y);folk('queen',(0,y,z),-58,1,'talk',(1,n));c=B.cam(52,3.2);B.move(c,[(0,(-3.0,y-1.5,z+1.5),(.1,y,z+1.28)),(1,(-2.35,y-1.1,z+1.52),(.1,y,z+1.36))],1,n)
def s12(n):
    y=-30;P=world(temple=False,rim=False,az=212,elev=42,near=(0,y+2,12,4200));E.intact(P);z=E.h(0,y);folk('queen',(0,y,z),160,1,'look_up',(1,n));folk('king',(1.2,y+.2,E.h(1.2,y+.2)),200,3,'stand',(1,n));c=B.cam(32,4.6);B.move(c,[(0,(.3,y-3.3,z+1.3),(.6,y+3,z+2.2)),(1,(.1,y-4.6,z+1.2),(.8,y+7,z+4.2))],1,n)
def s13(n):
    B.day(46,150,5,fill=.5);meadow();P={'t':TM.build(mat=TM.stone())};K=('shikhara','roof','walls','plinth')
    for k in P['t']:P['t'][k].hide_render=k not in K
    clip_grow([P['t'][k] for k in K],.2,31.5,1,int(n*.86));s=scaffold(30,31,49,40);clip_grow([s],3,33,1,int(n*.86));c=B.cam(26);B.move(c,[(0,(-52,-26,20),(0,40,8)),(1,(-58,-20,34),(0,42,18))],1,n)
def s14(n):
    y=-30;P=world(temple=False,rim=False,az=215,elev=42,near=(4,y,13,5200));E.intact(P);z=E.h(0,y);folk('master',(0,y,z),-66,2,'talk',(1,n));folk('king',(1.7,y+1.9,E.h(1.7,y+1.9)),-62,3,'stand',(1,n));folk('queen',(2.5,y+.1,E.h(2.5,y+.1)),-80,1,'stand',(1,n));c=B.cam(46,3.6);B.move(c,[(0,(-3.4,y-1.7,z+1.45),(.4,y+.25,z+1.35)),(1,(-3.0,y-1.4,z+1.5),(.5,y+.35,z+1.35))],1,n)
def s15(n):
    y=50;P=world(temple=False,rim=False,az=170,elev=44,near=(0,y+9,14,3600));E.intact(P);f=slab(0,y+.6,3.6,.7);z=f(0,y);p,st=folk('master',(0,y,z),-20,2,'chisel',(1,n));chips((-.16,y-.45,z+.06),st or [12],14,s=.022);c=B.cam(36,3.0);B.move(c,[(0,(-1.7,y-2.3,z+.95),(0,y-.1,z+.55)),(1,(-2.4,y-3.3,z+1.5),(.1,y+.4,z+.62))],1,n)
def onrock(P,L,pts,f,anims=('chisel','dig'),seed=0):
    out=[]
    for i,(x,y,r) in enumerate(pts):
        z=top_z(x,y,L);_,s=folk('worker',(x,y,z),r,seed+i,anims[i%len(anims)],f);out.append((x,y,z,r,s))
    return out
def s16(n):
    P=world(az=150);L=25.0;E.set_levels(P,20,L);parts(P,('shikhara',));q=onrock(P,L,[(-8,42,140),(-9.5,49,95),(8,43,215),(6.8,39,180),(-3,38,170),(9,51,260),(-11,56,60),(0,34,180)],(1,n),seed=20);c=B.cam(28);B.move(c,[(0,(-26,12,44),(0,48,26)),(1,(-20,22,36),(0,49,27))],1,n)
def s17(n):
    P=world(az=150);L=24.0;E.set_levels(P,16,L);parts(P,('shikhara',));q=onrock(P,L,[(-7.2,41.5,110),(-6.4,46.5,85),(6.5,44,250),(-3.6,40.2,160),(1.5,40.2,190),(8,50,265)],(1,n),('chisel',),seed=30);c=B.cam(34,5.5);z=top_z(-7,41,L);B.move(c,[(0,rk(-10.6,35.4,z+1.5,L),(-3.5,44,z+1.7)),(1,rk(-9.6,34.4,z+3.6,L),(-1.8,45,z+1.8))],1,n)
def s18(n):
    P=world(az=175,elev=44);L=22.0;E.set_levels(P,12,L);parts(P,('shikhara',));x,y=-6,37;z=top_z(x,y,L);_,st=folk('worker',(x,y,z),-25,41,'chisel',(1,n));chips((x-.2,y-.44,z+.08),st or [10,26,42],16,s=.022);folk('worker',(x+2.6,y+2.0,top_z(x+2.6,y+2.0,L)),-20,43,'dig',(1,n));c=B.cam(42,3.4);B.move(c,[(0,rk(x-1.8,y-2.9,z+1.0,L),(x+.1,y-.1,z+.6)),(1,rk(x-2.9,y-2.6,z+1.6,L),(x+.7,y+.5,z+.7))],1,n)
def s19(n):
    P=world(temple=False,rim=False);E.intact(P);c=B.cam(24);B.move(c,[(0,(-30,-70,60),(0,30,14)),(1,(-20,-52,74),(0,36,16))],1,n)
    w=B.plain('chalk','#fffaf0',.8,emit=1.2)
    def strip(a,b,k0,k1):
        m=60;v=[];
        for i in range(m+1):
            x=a[0]+(b[0]-a[0])*i/m;y=a[1]+(b[1]-a[1])*i/m;dx,dy=((.45,0) if a[0]==b[0] else (0,.45));v+=[(x-dx,y-dy,E.h(x-dx,y-dy)+.22),(x+dx,y+dy,E.h(x+dx,y+dy)+.22)]
        o=B.mesh('ln',v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(m)],w);md=o.modifiers.new('b','BUILD');md.frame_start=1+int(n*k0);md.frame_duration=max(2,int(n*(k1-k0)));md.use_random_order=False
    X=E.BX;strip((-23,6),(-23,82),.05,.3);strip((-23,82),(23,82),.3,.45);strip((23,82),(23,6),.45,.7);strip((-X,7),(-X,65),.15,.4);strip((-X,65),(X,65),.4,.5);strip((X,65),(X,7),.5,.75)
def s20(n):
    P=world(temple=False)
    for f,l in((1,38),(int(n*.9),3),(n,2)):E.set_levels(P,l,40,f)
    c=B.cam(24);B.move(c,[(0,(-22,-52,76),(0,36,14)),(1,(-58,-30,58),(0,38,10))],1,n)
def s21(n):
    P=world(temple=False,az=165,elev=58);E.set_levels(P,0,40);a=tower10();a.location=(-19.4,34,62)
    for f,z in((1,62),(int(n*.40),0),(int(n*.46),.8),(int(n*.52),0),(n,0)):a.location.z=z;a.keyframe_insert('location',frame=f)
    if H:H.crowd(26,('worker',),[(random.Random(i).uniform(-22,-16.8),4+i*1.1+(12 if 4+i*1.1>26 else 0),0) for i in range(26)],'carry',4)
    dust((-19.4,30,0),int(n*.4),n,16,1.6);c=B.cam(20);B.move(c,[(0,(-19.4,-3,3),(-19.4,36,22)),(1,(-19.4,2,5),(-19.4,36,17))],1,n)
def s22(n):
    P=world(temple=False);E.set_levels(P,0,40);c=B.cam(24);B.move(c,[(0,(-56,-34,50),(0,36,12)),(.5,(-20,-58,44),(0,36,12)),(1,(24,-56,46),(0,36,12))],1,n)
def s23(n):
    P=world();E.set_levels(P,0,40);parts(P,('shikhara','roof','walls','plinth'))
    for f,b in((1,36),(n,26)):E.set_levels(P,None,b,f)
    if H:H.crowd(40,('worker',),[(x,y,top_z(x,y,30)) for x,y in [(random.Random(i).uniform(-14,14),random.Random(i+90).uniform(12,40)) for i in range(40)]],'chisel',6)
    c=B.cam(26);B.move(c,[(0,(-40,-30,52),(0,44,24)),(1,(-32,-6,46),(0,48,25))],1,n)
def s24(n):
    P=world();E.set_levels(P,0,26);parts(P,BODY);t=lambda r:max(1,min(n,int((r-69.31)/TEMPO*FPS)))
    for q in('nandi','pillars','elephants'):
        o=P['t'][q]
        for f,hd in((1,True),(t(71.7),False)):o.hide_render=hd;o.keyframe_insert('hide_render',frame=f)
    for f,b in((1,26),(t(70.3),17.5),(t(70.7),16.2),(t(71.3),14.2),(n,8.6)):E.set_levels(P,None,b,f)
    c=B.cam(26);B.move(c,[(0,(-24,-2,46),(0,46,23)),(1,(-21,-20,33),(0,40,11))],1,n)
def s25(n):
    P=world(az=205,elev=62,fill=.8);done(P);bounce(262,2.0,28);parts(P,BODY);P['block'].hide_render=False
    for f,b in((1,5.4),(int(n*.62),.2),(n,0)):E.set_levels(P,0,b,f)
    P['block'].hide_render=False;P['block'].keyframe_insert('hide_render',frame=int(n*.6));P['block'].hide_render=True;P['block'].keyframe_insert('hide_render',frame=int(n*.68))
    dust((-16.6,31,.6),1,int(n*.6),16,1.0,9);c=B.cam(34,8);B.move(c,[(0,(-21.4,24,4.8),(-13,34.5,3.8)),(1,(-20.6,26,2.0),(-13.2,33.6,2.6))],1,n)
def s26(n):
    P=world(az=150);L=16.0;E.set_levels(P,5,L);parts(P,('shikhara','roof'));q=onrock(P,L-1.8,[(-13.5,30,110),(-13.2,36,95),(-13.8,25,120)],(1,n),('chisel',),seed=60)
    for i in range(8):
        x,y=-20+(i%3)*1.7-.6,14+i*3.4;folk('worker',(x,y,floor_z(x,y,5)),150+i*23,70+i,('dig','carry')[i%2] if i%2==0 else 'dig',(1,n))
    c=B.cam(28);B.move(c,[(0,(-20.6,4.5,9.6),(-18.6,20,5.6)),(1,(-20.4,7,10.4),(-18.4,22,6.2))],1,n)
def s26b(n):
    P=world(az=212,elev=58,fill=.8);L=8.2;E.set_levels(P,3,L);bounce(262,1.5,28);parts(P,('shikhara','roof','walls'));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();best=[]
    walls=P['t']['walls'];inv=walls.matrix_world.inverted()
    def wall(y,z):
        ok,loc,nr,_=walls.ray_cast(inv@V((-17,y,z)),(inv.to_3x3()@V((1,0,0))).normalized());return (walls.matrix_world@loc).x if ok else None
    for i in range(60):  # flat stretches of wall where a carver can stand
        y=26+i*.5;z=top_z(-15,y,L)+1.25;h_=[wall(y+d,z) for d in(-.3,0,.3)]
        if all(v is not None and v<-9 for v in h_) and max(h_)-min(h_)<.35:best.append((y,h_[1]))
    print('CARVE SPOTS',[(round(a,1),round(b,1)) for a,b in best]);base=min(best,key=lambda q:abs(q[0]-36));pick=[base]
    for q in best:
        if len(pick)<3 and all(abs(q[0]-w[0])>=1.7 for w in pick) and abs(q[0]-base[0])<5 and abs(q[1]-base[1])<1.2:pick.append(q)
    for i,(y,wx) in enumerate(pick):
        x=wx-.60;z=top_z(x,y,L);p=H.person('worker',61+i);p.root.location=(x,y,z);p.root.rotation_euler=(0,0,math.radians(90));st=H.chisel_wall(p,1,n);chips((x+.53,y,z+1.25),st or [8,24],10,20+i,s=.018,v=1.6,dirn=(-1,0,0))
    y,wx=base;z=top_z(wx-.6,y,L);c=B.cam(38,3.6);B.move(c,[(0,rk(wx-3.9,y-3.4,z+1.55,L,.9),(wx-.5,y+.5,z+1.15)),(1,rk(wx-3.3,y-2.9,z+1.5,L,.9),(wx-.45,y+.4,z+1.2))],1,n)
def s27(n):
    P=world(az=175,elev=42);L=14;E.set_levels(P,4,L);parts(P,('shikhara','roof'));x,y=-14.2,22;z=top_z(x,y,L);_,st=folk('worker',(x,y,z),-15,81,'chisel',(1,n));chips((x-.12,y-.46,z+.06),st or [8,24,40],20,s=.022);c=B.cam(52,2.9);B.move(c,[(0,rk(x-1.5,y-3.3,z+.85,L,.4),(x-.16,y-.2,z+.60)),(1,rk(x-1.2,y-2.75,z+.72,L,.4),(x-.14,y-.25,z+.52))],1,n)
def s28(n):
    P=world(az=214,elev=62,fill=.8);done(P);bounce(262,1.6,28);parts(P,BODY);folk('master',(-17.2,31.0,0),58,2,'point',(1,n),kw=dict(target=(-13.2,32.6,2.5)));folk('worker',(-18.3,28.8,0),66,91,'stand',(1,n))
    r=random.Random(4);S=B.stones(5,6,TM.stone());B.scatter(S,[(-15.4+r.uniform(-.8,.8),33+r.uniform(-1.2,1.2),.04) for _ in range(26)],'broken',.12,.7,5)
    c=B.cam(36,5);B.move(c,[(0,(-21.3,26.2,1.7),(-15.9,31.4,1.75)),(1,(-20.7,27.0,1.7),(-15.4,31.7,1.8))],1,n)
def s29(n,near=False):
    P=world(az=168,elev=44);done(P);y=-13;f=slab(-.75,y+.3,2.0,.35,5,gz);z=f(-.75,y);p=H.person('worker',95);p.root.location=(-.75,y,z);p.root.rotation_euler=(0,0,math.radians(14));st=H.dig(p,1,n);chips((-.55,y-.76,z+.05),st or [24,64],14,s=.03);m=TM.stone();ft=.3048
    for i in range(4):
        o=B.join_mesh('cube%d'%i,[B.box(0,0,0,ft,ft,ft)],m);md=o.modifiers.new('b','BEVEL');md.width=.012;md.segments=2;x,q=(.62+(i%2)*(ft+.02),(i//2)*(ft+.01));k=int(n*(.12+i*.12)) if near else 10**5
        for g,q2 in((1,0),(k,0),(k+5,1.12),(k+8,1)):o.scale=(max(q2,.001),)*3;o.keyframe_insert('scale',frame=g)
        o.location=(x,y-1.0,max(gz(x,y-1),f(x,y-1) if math.hypot(x+.75,-1.3)<2 else -9)+q)
    c=B.cam(38,4.6)
    if near:B.move(c,[(0,(.9,y-5.7,z+1.3),(-.05,y-.2,z+.80)),(1,(.7,y-5.1,z+1.2),(-.02,y-.3,z+.76))],1,n)
    else:B.move(c,[(0,(-2.6,y-4.2,z+1.4),(-.6,y,z+.95)),(1,(-2.0,y-3.5,z+1.3),(-.6,y,z+.9))],1,n)
def s29b(n):s29(n,True)
def s30(n):
    P=world(az=165,elev=42);done(P);clear_trees(-20,20,-64,-14);pt=[]
    for i in range(250):
        x=(i%14-6.5)*2.1;y=-20-(i//14)*2.2;pt.append((x,y,E.h(x,y)))
    if H:H.crowd(250,('worker',),pt,'stand',9)
    c=B.cam(26);B.move(c,[(0,(-4,-64,E.h(-4,-64)+2.3),(0,-40,2)),(1,(-15,-86,27),(0,-18,4))],1,n)
def s30b(n):
    P=world(az=165,elev=42);done(P);clear_trees(-20,20,-64,-8);sun=bpy.data.objects['sun'];pt=[]
    for i in range(44):
        s_=1 if i%2 else -1;x=s_*2.2+random.Random(i).uniform(-.5,.5);a=-6-i*1.05;q=[(x,a-j*2.4,gz(x,a-j*2.4)) for j in range(9)];pt.append(q if s_>0 else q[::-1])
    H.crowd(44,('worker',),pt,'carry',14)
    for d in range(3):  # three days pass
        for j in range(9):
            u=j/8;f=1+int((d+u)*(n-1)/3);a=math.radians(110+140*u);e=math.radians(26+34*math.sin(math.pi*u));sun.rotation_euler=V((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))).to_track_quat('Z','Y').to_euler();sun.keyframe_insert('rotation_euler',frame=f);sun.data.energy=1.6+3.6*math.sin(math.pi*u);sun.data.keyframe_insert('energy',frame=f)
    c=B.cam(28);B.move(c,[(0,(-6,-46,E.h(-6,-46)+7),(0,-8,5)),(1,(-4,-38,E.h(-4,-38)+6),(0,-4,6.5))],1,n)
def s31(n):
    P=world(far=False);done(P);tr=truck();pt=[]
    for j in range(64):
        for i in range(160):
            x=-238.5+i*3.0;y=-70-j*8.6
            if abs(x)<6:continue
            pt.append((x,y,.02))
    flat2=B.mesh('g2',[(-1500,-1500,-.05),(1500,-1500,-.05),(1500,900,-.05),(-1500,900,-.05)],[(0,1,2,3)],B.hill());r=random.Random(3);C=B.col('trk')
    for p in pt:
        o=bpy.data.objects.new('tr',r.choice(tr).data);o.location=p;o.rotation_euler=(0,0,math.pi);C.objects.link(o)
    print('TRUCKS',len(pt));c=B.cam(24);B.move(c,[(0,(-1.5,-104,5.6),(0,-40,7)),(1,(-14,-214,46),(0,-76,6))],1,n)
def s32(n):
    P=world(temple=False);E.set_levels(P,14,40);r=random.Random(8);S=B.stones(7,3,TM.stone())
    for i in range(130):
        o=B.link(bpy.data.objects.new('roll',r.choice(S).data));o.scale=(r.uniform(.6,2.0),)*3;x=r.uniform(-20,20);y=r.uniform(-4,6);s=r.randint(-50,n-10);v=r.uniform(4,8);px=x
        for k in range(0,130,3):
            t=k/24;yy=y-v*t-1.6*t*t;xx=x+math.sin(t*2+i)*.8;z=E.h(xx,max(-88,yy))+o.scale.x*.32+abs(math.sin(t*5+i))*1.1*max(0,1-t/4);o.location=(xx,yy,z);o.rotation_euler=(-t*v*1.4,t*2,i);o.keyframe_insert('location',frame=s+k);o.keyframe_insert('rotation_euler',frame=s+k)
    dust((0,-14,3),1,n,26,3.2,5);heap(0,-40,15,5,900,6,(.6,2));c=B.cam(26);B.move(c,[(0,(-26,-52,8),(2,-12,8)),(1,(-20,-58,11),(2,-10,9))],1,n)
def s33(n):
    P=world(elev=34,az=200,near=(-3,-60,13,4200));done(P);folk('visitor_man',(-3,-62,E.h(-3,-62)),176,5,'stand',(1,n));c=B.cam(26,8);B.move(c,[(0,(-3.9,-65.6,E.h(-4,-66)+1.6),(-1.6,-20,5)),(1,(-4.6,-68.5,E.h(-5,-68)+2.4),(-1.6,-10,6))],1,n)
def s34(n):
    P=world(az=150);done(P);w={}
    for k,o in list(P['t'].items()):
        q=B.link(bpy.data.objects.new('w'+k,o.data.copy()));q.data.materials.clear();q.data.materials.append(B.plaster());md=q.modifiers.new('d','DISPLACE');md.strength=.03;md.mid_level=0;w[k]=q
    clip_grow(list(w.values()),32,-1,int(n*.35),int(n*.95),False);c=B.cam(26);B.move(c,[(0,(-34,-40,44),(0,38,13)),(1,(-28,-30,38),(0,40,14))],1,n)
def s35(n):
    B.day(34,128,3.9,sky=('#1f66c0','#9fcdf0'),fill=.6);P={'t':TM.build(mat=B.plaster())}
    def hk(x,y):
        a,b=abs(x*.92+(y-420)*.28),abs((y-420)*.86-x*.26);q=(max(a,b)*.72+math.hypot(a,b)*.28);r=B.fbm(x,y,.012,6,5);k=max(0,1-q/250);z=345*(1-(1-k)**1.22)*(k>0)*(1+.13*r+.05*B.fbm(x,y,.05,4,2));z+=3.4*math.sin(z/7.5)*min(1,k*3)-15*max(0,1-abs(x*.92+10+z*.05)/9)*min(1,k*2);return max(z,34*max(0,r+.35)*(1-k))-6
    B.terrain(hk,-620,620,80,900,5,B.ground('snow',('#9fb0c4','#e6eef6','#ffffff'),.02,.8,1.2,rough=.6,slope=(.50,.68),slope_cols=('#3f4654','#6a7486','#98a4b6')));B.mesh('g',[(-900,-300,-.1),(900,-300,-.1),(900,900,-.1),(-900,900,-.1)],[(0,1,2,3)],B.ground('snowfield',('#c9d6e4','#eef4fa','#ffffff'),.05,.4,.1));c=B.cam(26);B.move(c,[(0,(-30,-66,14),(0,60,40)),(1,(-24,-58,20),(0,60,44))],1,n)
def s36(n):
    P=world(az=196,elev=26);done(P);ps=((-3.2,-14),(-1.1,-16),(1.4,-13.6),(3.4,-15.6),(5.2,-13.2))
    for i,(x,y) in enumerate(ps):folk('master' if i==1 else 'worker',(x,y,gz(x,y)),0,100+i,'walk',(1,n),kw=dict(path=[(x,y,gz(x,y)),(x*1.2,y-6.5,gz(x*1.2,y-6.5))]))
    c=B.cam(26,8);B.move(c,[(0,(-.6,-22.5,gz(-1,-22)+1.4),(1,-8,3.2)),(1,(0,-28,gz(0,-28)+1.7),(1,0,5))],1,n)
def s37(n):
    P=world(az=160,elev=44,strength=5.4);parts(P,ALL)
    for f,l,k in((1,40,40),(int(n*.40),1,34),(int(n*.86),0,0),(n,0,0)):E.set_levels(P,l,k,f)
    for q,u in(('gate',.60),('nandi',.62),('pillars',.62),('elephants',.70)):
        o=P['t'][q]
        for f,h in((1,True),(int(n*u),False)):o.hide_render=h;o.keyframe_insert('hide_render',frame=f)
    c=B.cam(26);B.move(c,[(0,(-24,-56,38),(0,36,14)),(1,(-14,-48,30),(0,36,14))],1,n)
def s38(n):
    P=world(az=160,elev=44,strength=5.4,near=(-1,-22,9,2600));done(P)
    for i,(x,y,k) in enumerate(((-2,-20,'visitor_man'),(-.6,-20.6,'visitor_woman'),(.9,-19.8,'visitor_man'))):folk(k,(x,y,E.h(x,y)),180+i*6-6,120+i,'look_up' if i==1 else 'stand',(1,n))
    c=B.cam(25);B.move(c,[(0,(-2.4,-27.4,E.h(-2,-27)+2.0),(0,0,7.0)),(1,(-5,-40,15.5),(0,16,10.5))],1,n)
if __name__=='__main__':
    a=B.args();mode=a[0]
    for s in a[1:]:
        t=time.time();B.reset(3);n=N(s)
        try:
            globals()[s](n);B.setup(16 if mode=='still' else 12,blur=mode!='still')
            if mode=='still':
                for i,k in enumerate((.15,.9)):B.still(f'k-{s}-{i}',max(1,int(n*k)),40)
            else:B.film('kf/'+s,1,n)
            print('SHOT',s,n,'frames',round(time.time()-t,1),'s')
        except Exception as e:
            import traceback;traceback.print_exc();print('FAILED',s,e)
