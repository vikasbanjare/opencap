"""Brihadeeswara, Thanjavur: every model of the film. 1 unit = 1 m, z up, the plain is flat at z=0, cameras look to +y, the sun stands behind the camera.
Sizes from episodes/tamilnadu-03-brihadeeswara/research.md. The heights in print disagree (60 to 66 m), so the pyramid tiers are 2.6 m: slab at 54 m, tip of the pot at about 62 m, 'about 60'.
Both ramps are drawn as ideas: see-through earth with a dashed chalk outline. Nothing here copies a real person or an image of worship."""
import sys,os,math,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,icestupa as I,pamban as Q,temple as TP
from lib import V
from mathutils import Matrix
from icestupa import Sh,N,K,fastmesh,gridf,keyval,smooth,ribbon,sweep,fb,H
TAU=2*math.pi;PL=B.plain;S01=H.S01;lean,reach=I.lean,I.reach
GR=('#75695b','#a89678','#d3bd94')            # warm grey-gold granite
# =====================================================================  people: bare chest, knee-length cloth, topknot, small earrings
def _dress(kind,s,L,body,ops,lod):
    o,h_=_d0(kind,s,L,body,ops,lod)
    if L.get('knot'):
        v,f=H.sph((.030,.062,1.722),(.040,.042,.036),20,12);v=v*(1+.0*v);o.append(H.Part(v,f,H.HAIR,H.rgb(L['hair']),s.one(len(v),'head')));v,f=H.ring((.028,.056,1.698),(.25,.35,1),.026,.006,18,6);o.append(H.Part(v,f,H.CLOTH,H.rgb('#b8321f'),s.one(len(v),'head')));o+=H.earrings(s,.009)
    return o,h_
if not hasattr(H,'dress_tj'):_d0=H.dress;H.dress=_dress;H.dress_tj=1
SK=('#7d4d30','#93603c','#6d4329','#9c6a46')
_m=lambda d,s,k,**o:('worker',dict(turban=None,knot=1,dhoti=d,sash=s,skin=SK[k],shawl=None,border=None,beard=None,moustache='thin',stubble=.12,hem=.36,**o))
LOOKS=dict(m0=_m('#efe6d2','#b23222',0,build=1.04),m1=_m('#b23a26','#efe3c6',1),m2=_m('#ece0c4','#c98a1e',2,build=1.07,moustache2=1),m3=_m('#f1e8d6','#7c2430',3,build=.97),m4=_m('#a83424','#e8c878',2),m5=_m('#e9dcbc','#a83a24',1,build=1.02),
 master=('master',dict(turban=None,knot=1,hair='#d9d3c8',beard=None,moustache='thin',browc='#bdb5a8',beardc='#d9d3c8',skin='#7d4e30',dhoti='#f3ead6',border='#b0301e',sash='#b0301e',shawl='#c8861c',shawl2='#e6b04a')),
 king=('king',dict(skin='#7f5232',dhoti='#f0dca8',sash='#b0261c',shawl='#8c1c2c',moustache='thin')),
 ryot=('villager_man',dict(turban='#efe3c4',dhoti='#efe6d2',sash='#b23222',shawl=None,skin=SK[0],beard=None,belly=0,moustache='thin')),
 wom=('villager_woman',dict(skirt='#a8242e',pallu='#a8242e',blouse='#d59a22',border='#e8b03a',skin='#7d4c2e',bangle='#3c8a34')),wom2=('villager_woman',dict(skirt='#d98a1c',pallu='#d98a1c',blouse='#8c1c3a',border='#8c1c3a',skin='#6f4329',bangle='#b8261c')),
 boy=('worker',dict(turban=None,knot=1,dhoti='#ece0c4',sash='#c98a1e',skin=SK[1],shawl=None,border=None,beard=None,moustache=None,stubble=0,height=.72,hs=1.38,build=.92,hem=.36,browc='#1a1210')),
 sch=('visitor_man',dict(shirt='#efe9da',shirt2='#d9d0ba',stripe=False,jeans='#4a4438',shoes='#4a2f1e',bag='#ff00ff',beard=None,moustache='thin',stubble=.1,skin='#83512f',hair='#6a645c')),
 sch2=('visitor_woman',dict(shirt='#b02a3c',shirt2='#f0d9a0',stripe=False,jeans='#3a3440',shoes='#4a2f1e',bag='#ff00ff',skin='#7d4c2e')),
 vm=('visitor_man',dict(shirt='#d8952a',shirt2='#f4ecd8',stripe=False,jeans='#38435a',bag='#7a3a22',skin='#83512f')),vw=('visitor_woman',dict(shirt='#a8243c',shirt2='#f4ecd8',stripe=False,jeans='#3a3440',bag='#c98a1e',skin='#7d4c2e')))
SEED=dict(m0=0,m1=1,m2=2,m3=3,m4=4,m5=5,master=1,king=1,ryot=1,wom=1,wom2=2,boy=6,sch=2,sch2=1,vm=1,vw=2)
_p1=H.person
def body(kind,seed=None,**k):
    a,l=LOOKS[kind];L={**l,**k};L.pop('moustache2',None);L['ver']=12;P=H.person0(a,SEED[kind] if seed is None else seed,**L)
    if L.get('bag')=='#ff00ff':Q.nobag(P)
    return P
H.person=lambda kind='worker',seed=0,lod=0,col=None,cache=True,**look:body(kind,seed%4,lod=lod,col=col,cache=cache,**look) if kind in LOOKS else _p1(kind,seed,lod,col,cache,**look)   # so crowd() knows these kinds
MEN=('m0','m1','m2','m3','m4','m5')
RX,RZ=.27,1.06                                # the rope runs this far beside the middle of the body, this high
def tow(P,f0,f1,path,x=-1,ln=15,z=RZ,ph=0.):
    """walks and pulls a rope that runs beside the body (x=-1 on the right side), both hands on it at the waist, leaning into the pull"""
    ps,ro,st=H._gait(P,f0,f1,path,load=1.);out=[];h_=P.h;near,far=(('R',-1),('L',1)) if x<0 else (('L',1),('R',-1))
    for i,(p,k) in enumerate(ps):
        w=math.sin(math.pi*2*k);a=ln+2.*w;p.add('hips',H.Rx(a*.35));p.add('spine',H.Rx(a*.40),H.Rz(8*x));p.add('chest',H.Rx(a*.25),H.Rz(8*x))
        reach(p,near[0],V((x*RX/h_,-.20,z/h_)),(0,-1,.05),(-x*.5,-.1,-.85),.95,V((x*.9,.5,-.1)));reach(p,far[0],V((x*RX/h_,-.42,z/h_)),(0,-1,.05),(x*.75,-.1,-.5),.95,V((-x*.7,.1,-.7)))
        p.add('neck',H.Rx(-a*.45),H.Rz(-7*x));p.add('head',H.Rx(-a*.45),H.Rz(-7*x));p.face(0,0,0,jaw=3+3*max(0,w),brow=-3);out.append(p)
    H._show(P,f0,());H._apply(P,f0,out);H._roots(P,f0,ro);P.step=st;return P
# =====================================================================  sky, light, air
def day(elev=48,az=215,strength=5.0,fill=.55,top='#174a9e',mid='#3f82c8',low='#a9c8de',cloud=.52,n=100,drift=.10,col=(1,.90,.74)):
    """monsoon sky after rain: deep blue with big white clouds that have grey undersides"""
    s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;nt=w.node_tree;L=nt.links.new;bg=nt.nodes['Background'];q=Sh.__new__(Sh);q.m=w;q.nt=nt;q.b=None;q.name='world';tc=q.node('ShaderNodeTexCoord');x,y,z=q.xyz(tc.outputs['Generated'])
    c=q.ramp(z,(0.,low),(.13,mid),(.62,top));t=q.val('t',0.);zz=z.max(0.)+.16;p=q.vec(x/zz+t,y/zz,t*.3);a=q.noise(p,1.15,9,.56,.25);b=q.noise(q.vec(x/zz+t-.09,y/zz+.10,t*.3),1.15,5,.56,.25);m=a.ss(cloud,cloud+.10)*z.ss(.015,.10);sh=((a-b)*3.2+.55).ss(.1,.9)
    c=q.mix(m*.94,c,q.mix(sh,'#8ea2ba','#ffffff'));lp=q.node('ShaderNodeLightPath');c2=q.mix(N(nt,lp.outputs['Is Camera Ray']),(.60,.70,.86,1),c);L(c2,bg.inputs[0]);bg.inputs[1].default_value=fill
    mr=q.node('ShaderNodeMapRange');mr.inputs[3].default_value=fill;mr.inputs[4].default_value=.82;L(lp.outputs['Is Camera Ray'],mr.inputs[0]);L(mr.outputs[0],bg.inputs[1])
    keyval(w,'t',[(1,0.),(n+1,drift*n/72)]);return sun(elev,az,strength,col)
def sun(elev,az,strength,col=(1,.90,.74)):
    d=bpy.data.lights.new('sun','SUN');d.energy=strength;d.angle=math.radians(.7);d.color=col;o=B.link(bpy.data.objects.new('sun',d));a,e=math.radians(az),math.radians(elev);o.rotation_euler=V((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))).to_track_quat('Z','Y').to_euler();return o
AIR=dict(D=5200,col='#9dbfdb',top=.90,e=.80)
def air():I.air(**AIR)
# =====================================================================  the green plain
def landmat(site=None,dry=0.):
    s=Sh('land');p=s.pos();x,y,z=s.xyz(p);w1=s.noise(p,.013,3,.5);a=.16;u=x*math.cos(a)+y*math.sin(a)+w1*26;v=y*math.cos(a)-x*math.sin(a)+w1*14;br=s.node('ShaderNodeTexBrick');s.nt.links.new(s.vec(u,v,0.),br.inputs['Vector'])
    for k_,q in(('Scale',1/19.),('Mortar Size',.028),('Mortar Smooth',.35),('Bias',0.),('Brick Width',1.75),('Row Height',1.)):br.inputs[k_].default_value=q
    br.inputs['Color1'].default_value=(0,0,0,1);br.inputs['Color2'].default_value=(1,1,1,1);br.offset=.42;br.squash=1.25;br.squash_frequency=3;t=N(s.nt,s.node('ShaderNodeSeparateColor').outputs[0]);s.nt.links.new(br.outputs['Color'],t.k.node.inputs[0]);bund=N(s.nt,br.outputs['Fac'])
    f=s.noise(p,.9,8,.68);g=s.noise(p,6.,5,.7);big=s.noise(p,.05,5,.6);row_=((u*.985+v*.17)*6.2).sin()*.5+.5
    c=s.ramp(t+(big-.5)*.30,(.05,'#2f7d1c'),(.28,'#57a51f'),(.5,'#3c8f1d'),(.72,'#86bd2a'),(.92,'#4a9a22'));c=s.mix(((f*.6+g*.4).ss(.62,.38))*.55,c,'#1e5514');c=s.mix(row_*.20,c,'#a9d044');wet=t.gt(.93);c=s.mix(wet*(g*.5+f*.5).ss(.72,.52)*.85,c,'#3c6272');c=s.mix(bund,c,s.ramp(f,(.35,'#5c6b2c'),(.6,'#93803f')));rg=.85-wet*(1-bund)*.72
    if site:
        cx,cy,hw,hh=site;d=((x-cx).abs()-hw).max((y-cy).abs()-hh)+(big-.5)*9+(f-.5)*3.;m=d.ss(1.2,-1.2);e=s.ramp(f*.55+g*.25+big*.2,(.36,'#5f4a30'),(.5,'#80653f'),(.64,'#a08457'));gm=s.noise(p,.22,7,.66).ss(.47,.58)*.85;e=s.mix(gm,e,s.ramp(g,(.35,'#3f7a1e'),(.65,'#78a832')));c=s.mix(m,c,e);rg=rg*(1-m)+m*.93
    s.set(Base_Color=c,Roughness=rg,Specular_IOR_Level=.35);s.bump(f*.6+g*.5+(1-bund)*-.0+bund*.8,.7,.16);return s.done()
def land(site=None,R=7000.):
    m=landmat(site);o=[]
    for r,z in((R,0.),):o.append(fastmesh('land',np.array([(-r,-r,z),(r,-r,z),(r,r,z),(-r,r,z)]),np.array([(0,1,2,3)]),m,False));o[-1].visible_shadow=False
    return o
def rice(n=3,hh=.55,seed=2):
    """3 x 3 m patches of standing rice, in rows"""
    r=random.Random(seed);out=[];ms=[PL('rice%d'%i,c,.6) for i,c in enumerate(('#4c9a1e','#74b52a','#a3cc3c'))]
    for k in range(n):
        R_=[[],[]] ;v=[];f=[];mi=[]
        for i in range(13):
            for j in range(13):
                cx,cy=-1.5+(i+.5)*.23+r.uniform(-.03,.03),-1.5+(j+.5)*.23+r.uniform(-.03,.03);a0=r.uniform(0,TAU)
                for b in range(8):
                    a=a0+b*TAU/8+r.uniform(-.3,.3);hh_=hh*r.uniform(.7,1.12);o=r.uniform(.08,.20);dx,dy=math.cos(a),math.sin(a);w=.011;q=len(v);v+=[(cx-dy*w,cy+dx*w,0),(cx+dy*w,cy-dx*w,0),(cx+dx*o*.45+dy*w*.9,cy+dy*o*.45-dx*w*.9,hh_*.68),(cx+dx*o*.45-dy*w*.9,cy+dy*o*.45+dx*w*.9,hh_*.68),(cx+dx*o*1.25,cy+dy*o*1.25,hh_*(1. if b%3 else .82))];f+=[(q,q+1,q+2,q+3),(q+3,q+2,q+4)];m=r.choice((0,1,1,2));mi+=[m,m]
        o=B.mesh('rice%d'%k,v,f);[o.data.materials.append(m) for m in ms];o.data.polygons.foreach_set('material_index',mi);out.append(B._hide(o))
    return out
def paddy(rects,hh=.55,seed=2,z=0.,water=True):
    """rects=[(x0,x1,y0,y1)]: standing rice in shallow water, raised mud bunds round each field"""
    pr=rice(3,hh,seed);r=random.Random(seed);C=B.col('paddy');k=K();md=B.ground('bund',('#54502a','#7d7038','#a08c50'),1.3,.9,.08,fine=9)
    for x0,x1,y0,y1 in rects:
        if water:B.mesh('pw',[(x0,y0,z+.03),(x1,y0,z+.03),(x1,y1,z+.03),(x0,y1,z+.03)],[(0,1,2,3)],padwater())
        for i in range(int(round((x1-x0)/3))):
            for j in range(int(round((y1-y0)/3))):o=bpy.data.objects.new('ricep',r.choice(pr).data);o.location=(x0+1.5+i*3,y0+1.5+j*3,z+.02);o.rotation_euler=(0,0,r.randrange(4)*math.pi/2);o.scale=(1,1,r.uniform(.9,1.1));C.objects.link(o)
        for a,b in(((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))):
            L=math.hypot(b[0]-a[0],b[1]-a[1]);m=max(2,int(L/.5));p=[(a[0]+(b[0]-a[0])*i/m,a[1]+(b[1]-a[1])*i/m,z+.03) for i in range(m+1)];sweep('bund',p,[.27*(1+.22*math.sin(i*1.9+a[0])) for i in range(m+1)],md,8)
def padwater():
    if 'padw' in B._M:return B._M['padw']
    s=Sh('padw');p=s.pos();n=s.noise(p,1.5,4,.6);s.set(Base_Color=s.ramp(n,(.35,'#4a4326'),(.65,'#6d6a3a')),Roughness=.08,Specular_IOR_Level=.7);s.bump(n,.12,.02);return s.done()
def river(pts,w,n,speed=1.2,bank=5.,z=.05,scale=.35,name='river',foam=.12):
    p=smooth(pts,12);ribbon(name+'b',[(a.x,a.y,z-.03) for a in p],w+bank,B.ground('rbank',('#5d6a34','#a08a52','#cdb27a'),.35,.5,.05),0.,5);m=I.watermat('w'+name,('#2c6a86','#4b93a8','#dfeef0'),scale=scale,foam=foam);o=ribbon(name,[(a.x,a.y,z) for a in p],w,m,0.,7);I.runwater(m,n,speed);return o
def palms(n,pts,near=0,seed=3):return Q.palms(n,pts,.10,seed,near)
def groves(n,view=(0,1),clear=(),seed=5,k=90,r0=70,r1=1500,near=0,wide=.75):
    """coconut palms in clumps over the plain in front of the camera; clear=[(x,y,r)]"""
    r=random.Random(seed);p=[];a0=math.atan2(view[1],view[0])
    while len(p)<k:
        d=r0*(r1/r0)**(r.random()**.8);a=a0+r.uniform(-wide,wide);cx,cy=math.cos(a)*d,math.sin(a)*d
        for i in range(r.randint(2,6)):
            x,y=cx+r.gauss(0,5+d*.02),cy+r.gauss(0,4+d*.02)
            if all(math.hypot(x-u,y-v)>q for u,v,q in clear):p.append((x,y,-.1))
    p.sort(key=lambda q:math.hypot(q[0],q[1]));palms(n,p,near,seed)
def thatch():return B.ground('thatch',('#6b5130','#94733f','#c09a58'),3.,.9,.06,fine=12)
def hut(seed=1):
    r=random.Random(seed);k=K();w,d=r.uniform(5,7),r.uniform(3.6,4.4);k.add(B.box(0,0,0,w,d,2.1),B.ground('mudw',('#a5835a','#c9a878','#e2c79c'),.8,.4,.03));a,b=w/2+.8,d/2+.8;e=w*.22;v=[(-a,-b,1.75),(a,-b,1.75),(a,b,1.75),(-a,b,1.75),(-e,0,4.),(e,0,4.)];k.add((v,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(3,2,1,0)]),thatch());k.add(B.box(.4,-d/2-.01,0,1.,.06,1.7),PL('door','#3b2616',.9));return B._hide(k.build('hut'))
def huts(pts,seed=1):B.scatter([hut(i+seed) for i in range(3)],pts,'huts',.95,1.2,seed)
def grass(n=6,seed=9):
    """short fresh grass after rain"""
    r=random.Random(seed);out=[]
    for k in range(n):
        v=[];f=[]
        for i in range(46):
            a=r.uniform(0,TAU);q=.30*math.sqrt(r.random());x,y=math.cos(a)*q,math.sin(a)*q;hh=r.uniform(.05,.17);b,c=r.uniform(-.07,.07),r.uniform(-.07,.07);w=.007;d=r.uniform(0,3.14);dx,dy=math.cos(d)*w,math.sin(d)*w;j=len(v);v+=[(x-dx,y-dy,0),(x+dx,y+dy,0),(x+b,y+c,hh)];f.append((j,j+1,j+2))
        out.append(B._hide(B.mesh('gr%d'%k,v,f,PL('grb%d'%(k%3),('#4c8f22','#6aa62c','#8ab53a')[k%3],.8))))
    return out
def litter(cx,cy,R,k=160,seed=3,clear=(),tuft=1.):
    """stone chips, pebbles and low grass on the work ground"""
    r=random.Random(seed);P=[];G=[]
    for i in range(k*2):
        q=R*math.sqrt(r.random());a=r.uniform(0,TAU);x,y=cx+math.cos(a)*q,cy+math.sin(a)*q
        if all(math.hypot(x-u,y-v)>d for u,v,d in clear):(P if i%2 else G).append((x,y,-.01))
    B.scatter(B.stones(6,seed,granite(),.5),P,'pebbles',.05,.24,seed);B.scatter(B.tufts(5),G[:int(len(G)*tuft*.5)],'grass',.35,.7,seed);A=[]
    for i in range(1500):q=R*r.random()**.75;a=r.uniform(0,TAU);x,y=cx+math.cos(a)*q,cy+math.sin(a)*q;(len(clear)==0 or all(math.hypot(x-u,y-v)>min(d,.95) for u,v,d in clear)) and A.append((x,y,-.01))
    B.scatter(grass(),A,'lawn',.7,1.3,seed)
# =====================================================================  granite
def granite(name='granite',cols=GR,fine=1.,dirt=.5):
    if name in B._M:return B._M[name]
    s=Sh(name);tc=s.node('ShaderNodeTexCoord');g=s.node('ShaderNodeNewGeometry');p=g.outputs['Position'];ob=tc.outputs['Object'];n=s.noise(p,.55,7,.62);f=s.noise(ob,9.*fine,6,.72);sp=s.noise(ob,62.*fine,2,.6);x,y,z=s.xyz(p);st=s.noise(s.vec(x*1.4,y*1.4,z*.10),1.,7,.6);oi=s.node('ShaderNodeObjectInfo');rnd=N(s.nt,oi.outputs['Random'])
    c=s.ramp(n*.5+f*.40+(rnd-.5)*.16+.05,(.34,cols[0]),(.5,cols[1]),(.66,cols[2]));c=s.mix(sp.ss(.58,.66)*.45,c,'#4c4238');c=s.mix(sp.ss(.40,.33)*.35,c,'#f3e6c8');c=s.mix(st.ss(.56,.40)*dirt*.6,c,'#5f5344');s.set(Base_Color=c,Roughness=.86,Specular_IOR_Level=.3);s.bump(f*.8+sp*.35,.55,.018/fine);return s.done()
def fresh():return granite('fresh',('#a59378','#cdb78f','#ead9b2'),1.,.15)
def temple_stone():return TP.stone(cols=GR,dirt='#2a2119',reach=1.3)
def blockmesh(w,d,hh,seed=1,c=.05,rough=.02,sub=.22):
    """a hand-cut block: bevelled edges, uneven faces; origin at the middle of its base"""
    import bmesh
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1.);
    for v in bm.verts:v.co=V((v.co.x*w,v.co.y*d,(v.co.z+.5)*hh))
    bmesh.ops.bevel(bm,geom=bm.edges[:],offset=c,segments=2,affect='EDGES');e=[q for q in bm.edges if q.calc_length()>sub*1.6];bmesh.ops.subdivide_edges(bm,edges=e,cuts=max(1,min(7,int(max(w,d,hh)/sub/2))),use_grid_fill=True);me=bpy.data.meshes.new('blk');bm.to_mesh(me);bm.free();a=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',a);a=a.reshape(-1,3);r=np.random.RandomState(seed);o=r.uniform(0,50,3)
    for i in range(3):a[:,i]+=rough*fb(a[:,0]*2.6+o[0]+i*9,a[:,1]*2.6+o[1],a[:,2]*2.6+o[2],3,seed)
    me.vertices.foreach_set('co',a.ravel());me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool));me.update();me.set_sharp_from_angle(angle=.7);return me
def block(w,d,hh,loc=(0,0,0),rz=0.,seed=1,mat=None,parent=None,**k):
    me=blockmesh(w,d,hh,seed,**k);me.materials.append(mat or granite());o=B.link(bpy.data.objects.new('blk',me));o.location=loc;o.rotation_euler=(0,0,math.radians(rz))
    if parent:o.parent=parent
    return o
def stack(x,y,nx=3,ny=2,nz=2,s=(1.5,.9,.7),seed=1,rz=0.,miss=.25):
    r=random.Random(seed);c=[blockmesh(*[q*r.uniform(.92,1.02) for q in s],seed+i,.05,.02) for i in range(4)];[m.materials.append(granite()) for m in c];M=Matrix.Rotation(math.radians(rz),3,'Z')
    for k in range(nz):
        for i in range(nx):
            for j in range(ny):
                if k and r.random()<miss*k:continue
                q=M@V(((i-(nx-1)/2)*s[0]*1.05+k*.07,(j-(ny-1)/2)*s[1]*1.08,0));o=B.link(bpy.data.objects.new('stk',r.choice(c)));o.location=(x+q.x,y+q.y,k*s[2]*1.01);o.rotation_euler=(0,0,math.radians(rz+r.uniform(-3,3)))
def masonry(x0,x1,y,z0,z1,bw=1.5,bh=.62,dep=.7,seed=1,mat=None,top=None,gap=.012,ax='x',jit=.021,rough=.6):
    """a wall of single blocks in the plane y (front face towards -y; ax='y' turns it: x0..x1 run along y, y is the x of the face, front to -x). top(x)->z cuts the wall"""
    r=random.Random(seed);v=[];f=[];k=0;z=z0;row=0;out=[]
    while z<z1-.05:
        h_=min(bh*r.uniform(.94,1.06),z1-z);x=x0-(bw*.5 if row%2 else 0)
        while x<x1-.05:
            w=bw*r.uniform(.82,1.2);a,b=max(x,x0),min(x+w,x1);x+=w
            if b-a<.12 or (top and z+h_>top((a+b)/2)):continue
            e=r.uniform(-jit,jit);p=TP.cb((a+b)/2,y+dep/2+e,z,b-a-gap,dep,h_-gap,.028);out.append(p)
        z+=h_;row+=1
    if not out:return None
    if ax=='y':out=[(np.stack([p[0][:,1],-p[0][:,0]*-1,p[0][:,2]],1),p[1][::-1],p[2]) for p in out]
    return TP.tomesh('mas',out,mat or granite(),rough)
# =====================================================================  the temple
Z1,Z2,ZP=1.40,4.98,20.22;TH=2.6;NT=13;ZT=ZP+TH*NT                      # platform top, plinth top, wall top, tier height; ZT=54.02 the seat of the slab
sq=lambda a:TP.rect(-a,a,-a,a)
def half(z):
    """outer half width of the tower at height z"""
    return 12.19 if z<=ZP else 11.9-(11.9-4.05)*(z-ZP)/(ZT-ZP)
def inner(z):return 6.2-(6.2-2.5)*max(0,z-ZP)/(ZT-ZP)
_KU={}
def kuta(w=1.,wide=False):
    """small parapet shrine, light: about 1.45 high for w=1"""
    if (w,wide) in _KU:return _KU[(w,wide)]
    a=.5*w*(1.65 if wide else 1);b=.5*w;P=[TP.bx(0,0,0,2*a*.86,2*b*.86,.52),TP.bx(0,0,0,2*a,2*b,.10),TP.bx(0,0,.52,2*a*1.06,2*b*1.06,.11)]
    P+=[TP.bx(s*a*.72,-b*.86,.08,.10,.10,.46) for s in(-1,1)]+[TP.bx(0,-b*.84,.10,a*.55,.10,.40)]
    if wide:
        S=[(math.cos(t)*b*1.02,.66+math.sin(t)*.52) for t in np.linspace(0,math.pi,9)];P.append(TP.grid([[(x,-y,z) for y,z in S] for x in(-a*.95,a*.95)]));P.append(TP.T(TP.kudu(.27,8),0,-b*.86,.62));P+=[TP.T(TP.finial(.24,5),x,0,1.14) for x in(-a*.6,0,a*.6)]
    else:P.append(TP.lathe([(b*.72,.62),(b*1.12,.66),(b*1.14,.78),(b*.95,1.0),(b*.55,1.17),(b*.2,1.23)],10));P.append(TP.T(TP.kudu(.17,8),0,-b*.92,.66));P.append(TP.T(TP.finial(.26,5),0,0,1.2))
    _KU[(w,wide)]=TP.cat(P);return _KU[(w,wide)]
def _sides(h_):
    for r in(0,math.pi/2,math.pi,-math.pi/2):yield r,math.sin(r),-math.cos(r)
def tierparts(i):
    z=ZP+i*TH;a=half(z+.1);nx=half(z+TH);P=[TP.mould(sq(a),[(-.26,z),(-.26,z+.92),(.02,z+.95),(.20,z+1.0),(.27,z+1.12),(.18,z+1.30),(-.02,z+1.42)],1.6,False),TP.mould(sq(a),[(-.02,z+1.42),(-.9,z+1.44),(-.9,z+TH+.02),(-2.4,z+TH+.02)],99.,False)]
    n=max(3,int(2*a/1.62));st=(2*a-1.0)/n
    for r,c,s in _sides(a):
        for j in range(n):
            u=-a+.5+j*st;e=a-.42;mid=abs(u+st*0)<st*.75 and False;x=c*e-s*u*1;y=s*e+c*u
            P.append(TP.T(kuta(1.02,False),x,y,z+1.42,r,(1,1,.93)))
        P.append(TP.T(kuta(1.25,True),c*(a-.18),s*(a-.18),z+1.42,r,(1.05,1.,1.12)))
        for j in range(2*n+1):u=-a+.35+j*(2*a-.7)/(2*n);P.append(TP.T(TP.bx(0,-.05,0,.20,.16,.94),c*(a-.26)-s*u,s*(a-.26)+c*u,z,r))
        for j in range(n+1):u=-a+.4+j*(2*a-.8)/n;P.append(TP.T(TP.kudu(.16,8),c*(a+.2)-s*u,s*(a+.2)+c*u,z+1.04,r))
    return P
def baseparts(hall=False):
    P=[TP.mould(sq(15.09),[(0,-.3),(0,.32),(-.12,.38),(-.12,.98),(.02,1.04),(.05,1.4)],2.,False),TP.mould(sq(15.09),[(.05,1.4),(-3.,1.4)],99.,False)];n=16
    for r,c,s in _sides(0):
        for j in range(n+1):u=-14.6+j*29.2/n;P.append(TP.T(TP.bx(0,-.02,0,.35,.16,.62),c*14.98-s*u,s*14.98+c*u,.37,r))
    q=TP.base_prof(Z1,Z2-Z1,.92);P.append(TP.mould(sq(12.19),q[:-1],1.6,False));P.append(TP.mould(sq(12.19),q[-2:],99.,False));return P
def wallparts(k):
    """storey k (0,1) of the sheer wall"""
    hh=(ZP-Z2)/2;z=Z2+k*hh;P=[TP.mould(sq(12.19),[(-.6,z),(0,z),(0,z+hh-1.05)],2.,False)];P+=TP.eave(sq(12.19),z+hh-1.05,.72,.62,1.6,TP.kudu(.24,8),2.1,False,False);P.append(TP.mould(sq(12.19),[(.05,z+hh-.34),(.05,z+hh),(-1.6,z+hh)],99.,False));q=TP.pil(round(hh-1.05,2),.40)
    pos=[-11.75,-9.3,-7.5,-5.6,-3.6,-1.35,1.35,3.6,5.6,7.5,9.3,11.75]
    for r,c,s in _sides(0):
        for u in pos:P.append(TP.T(q,c*12.19-s*u,s*12.19+c*u,z,r))
        for u,w in((-10.5,1.0),(-4.6,1.0),(4.6,1.0),(10.5,1.0),(0,1.7)):
            x,y=c*12.21-s*u,s*12.21+c*u;P+=[TP.T(TP.bx(e*w*.5,-.10,.55,.16,.26,hh*.50),x,y,z,r) for e in(-1,1)]+[TP.T(TP.bx(0,-.10,.40,w*1.3,.34,.16),x,y,z,r),TP.T(TP.bx(0,-.12,.55+hh*.5,w*1.35,.40,.16),x,y,z,r),TP.T(TP.kudu(w*.30,10),x+c*.05,y+s*.05,z+.70+hh*.5,r)]
    return P
def _darkniches():
    """deep shade inside the niches"""
    hh=(ZP-Z2)/2;k=K();m=PL('niche','#2b221a',1.)
    for st in(0,1):
        for r,c,s in _sides(0):
            for u,w in((-10.5,1.0),(-4.6,1.0),(4.6,1.0),(10.5,1.0),(0,1.7)):x,y=c*12.215-s*u,s*12.215+c*u;k.add(B.xf(B.box(0,0,.56,w*.84,.03,hh*.49),(x,y,Z2+st*hh),r),m)
    return k.build('niches')
def hallparts():
    """long flat hall behind the tower (away from the camera)"""
    R_=TP.rect(-10.5,10.5,12.5,62);P=[TP.mould(R_,TP.base_prof(0.,4.4,.8),2.5,False),TP.mould(R_,[(0,4.4),(0,9.2)],3.,False)]+TP.eave(R_,9.2,.7,.7,2.,None,2.,False);q=TP.pil(4.8,.42);P+=TP.row(R_,3.1,q,4.4);return P
def slabparts():return [TP.cb(0,0,ZT,7.77,7.77,.5,.04)]
def neckparts():return [TP.lathe([(3.0,ZT+.5),(3.05,ZT+.62),(2.75,ZT+.7),(2.75,ZT+1.45),(3.1,ZT+1.5)],8,math.pi/8)]
def nandiparts():
    b=TP.bull(1500);P=[]
    for x in(-1,1):
        for y in(-1,1):P+=[TP.T(b,x*3.0,y*2.25,ZT+.56,math.pi/2*x,.62),TP.T(b,x*2.2,y*3.05,ZT+.56,0 if y<0 else math.pi,.62)]
    return P
def domeparts(n=96):
    f=TP.finial;ku=TP.kudu;TP.finial=lambda h=1.,n=10:TP.lathe([(.01,0),(.01,.01)],4);TP.kudu=lambda r=.3,n=14,rich=False:ku(r,n,False)          # plain lotus boss, no figure
    try:P=[TP.T(TP.octdome(3.55,3.55,n),0,0,ZT+1.45)]
    finally:TP.finial=f;TP.kudu=ku
    return P
KAL=[(.30,0),(.62,.03),(.66,.10),(.40,.18),(.26,.26),(.24,.34),(.40,.40),(.44,.46),(.30,.54),(.52,.66),(.80,.86),(.93,1.10),(.90,1.34),(.70,1.54),(.42,1.66),(.30,1.74),(.33,1.82),(.52,1.88),(.55,1.95),(.30,2.02),(.16,2.10),(.24,2.22),(.28,2.34),(.20,2.50),(.08,2.72),(.01,2.86)]
def gold():
    if 'gild' in B._M:return B._M['gild']
    s=Sh('gild');p=s.pos();n=s.noise(p,3.,5,.6);s.set(Base_Color=s.ramp(n,(.35,'#d8901a'),(.65,'#f2b23a')),Metallic=1.,Roughness=.27,Emission_Color='#ffb030',Emission_Strength=s.val('shine',.05));s.bump(n,.12,.02);return s.done()
def kalash(loc=(0,0,ZT+4.95),s=1.,name='kalash'):
    v,f=B.lathe(0,0,KAL,40);o=B.mesh(name,v,f,gold(),True);o.data.set_sharp_from_angle(angle=1.0);o.location=loc;o.scale=(s,)*3;return o
def tower(parts=None,hall=False,mat=None,dome_n=96):
    """the finished tower as separate objects: base, w0, w1, t0..t12, slab, nandi, neck, dome, kalash. parts=names to build"""
    m=mat or temple_stone();O={};G=dict(base=baseparts,w0=lambda:wallparts(0),w1=lambda:wallparts(1),slab=slabparts,neck=neckparts,nandi=nandiparts,dome=lambda:domeparts(dome_n));G.update({'t%d'%i:(lambda i=i:tierparts(i)) for i in range(NT)})
    for k,g in G.items():
        if parts is None or k in parts:O[k]=TP.tomesh('tw_'+k,g(),m,1.)
    if parts is None or 'w0' in parts:O['nic']=_darkniches()
    if parts is None or 'kalash' in parts:O['kalash']=kalash()
    if hall:O['hall']=TP.tomesh('tw_hall',hallparts(),m,1.)
    return O
TIERS=['t%d'%i for i in range(NT)];TOP=['slab','nandi','neck','dome','kalash']
def cuttower(O,y=0.):
    """removes the half in front of the plane y from the tower objects and shows the masonry inside: double wall, corridor, hollow stepped cone"""
    import bmesh
    for k,o in list(O.items()):
        if k in('kalash','hall','neck','nandi','dome'):continue
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,y,0),plane_no=(0,-1,0),clear_outer=True);bm.to_mesh(o.data);bm.free();o.data.update()
    r=random.Random(4);A=[];In=[];m=.06
    def sect(x0,x1,z,h_,s):
        x=x0;w0=1.25
        while x<x1-.05:
            w=min(w0*r.uniform(.8,1.25),x1-x);w=x1-x if x1-x-w<.4 else w;A.append(TP.cb(s*(x+w/2),y+.55+r.uniform(-.03,.02),z,w-.03,1.1,h_-.025,.03));x+=w
    z=Z1
    while z<ZT-.05:
        h_=min(.62,(ZP if z<ZP else ZT)-z)
        if h_<.2:h_+=.0
        o=half(z)-(.35 if z>ZP else .15);
        if z<ZP:
            for s in(-1,1):
                sect(8.99,12.0,z,h_,s)
                if not(z>12.2 and z<12.9):sect(3.885,7.315,z,h_,s)
                else:sect(3.885,8.99,z,h_,s)
            iw=3.885;In.append(TP.cb(0,y+iw+.4+r.uniform(-.02,.02),z,2*iw+.3,.8,h_-.02,.03))
            for s in(-1,1):In.append(TP.cb(s*(iw+.35+r.uniform(-.015,.015)),y+iw/2+.5,z,.7,iw,h_-.02,.03));In.append(TP.cb(s*(7.6),y+4.5,z,.55,8.,h_-.02,.03));In.append(TP.cb(s*8.7,y+4.6,z,.6,8.,h_-.02,.03));In.append(TP.cb(s*8.15,y+8.2,z,1.8,.5,h_-.02,.03))
        else:
            iw=inner(math.floor((z-ZP)/1.24)*1.24+ZP)
            for s in(-1,1):sect(iw,o,z,h_,s);In.append(TP.cb(s*(iw+.4),y+iw/2+.5,z,.8,iw+.6,h_-.02,.03))
            In.append(TP.cb(0,y+iw+.4,z,2*iw+1.2,.8,h_-.02,.03))
        z+=h_
    O['sect']=TP.tomesh('sect',A,fresh(),.5);O['inn']=TP.tomesh('inn',In,granite('inside',('#806f58','#b09a78','#d8c198'),1.,.1),.5);k=K();k.add(B.box(0,y+4.,ZP-.5,12.4,8.2,.5),granite());k.add(B.box(0,y+7.5,Z1-.02,24,15,.12),granite());k.add(B.box(0,y+6.5,-.2,30,13.,1.55),granite());O['floors']=k.build('floors');return O
def enclosure(front=-46,back=150,hw=61):
    """courtyard wall with a pillared walk inside, 7 m high"""
    P=[]
    for R_ in(TP.rect(-hw,-hw+5,front,back),TP.rect(hw-5,hw,front,back),TP.rect(-hw,hw,back,back+5)):P.append(TP.mould(R_,[(0,0),(0,5.6),(.35,5.8),(.35,6.2),(0,6.4),(0,7.0),(-1.,7.0)],8.,True))
    o=TP.tomesh('encl',P,temple_stone(),.4);k=K();m=granite()
    for y in np.arange(front+2,back,4.):
        for s in(-1,1):k.add(B.box(s*(hw-6.2),y,0,.5,.5,5.4),m)
    for s in(-1,1):k.add(B.box(s*(hw-6.),(front+back)/2,5.4,1.6,back-front,.5),m)
    k.build('cols');return o
def paving(x0,x1,y0,y1,z=.02):
    s=Sh('pave');p=s.pos();br=s.node('ShaderNodeTexBrick');s.nt.links.new(p,br.inputs['Vector'])
    for k_,q in(('Scale',.8),('Mortar Size',.010),('Brick Width',1.3),('Row Height',.75)):br.inputs[k_].default_value=q
    br.inputs['Color1'].default_value=B.rgb('#86704f');br.inputs['Color2'].default_value=B.rgb('#a68c64');br.inputs['Mortar'].default_value=B.rgb('#4f6b2a');n=s.noise(p,.5,7,.65);s.set(Base_Color=s.mix(s.noise(p,.16,7,.7).ss(.55,.64)*.8,s.mix(n.ss(.35,.65)*.5,br.outputs['Color'],'#75674a'),'#5b8a2c'),Roughness=.9);s.bump(n,.3,.03);s.done();return B.mesh('pave',[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],[(0,1,2,3)],s.m)
# =====================================================================  ideas: see-through earth with a dashed outline
def ghost(name='idea',col='#b4541f',a=.42,emit=.12):
    if name in B._M:return B._M[name]
    s=Sh(name);u=s.attr('u');fr=s.val('front',1e6);l=s.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.3;fc=N(s.nt,l.outputs['Facing']);p=s.pos();n=s.noise(p,.18,6,.6);c=s.mix(n.ss(.35,.65)*.35,col,'#d98a45');s.set(Base_Color=c,Roughness=.9,Emission_Color=c,Emission_Strength=emit,Alpha=(fc*.25+a)*u.lt(fr));s.m.surface_render_method='BLENDED'
    try:s.m.use_transparency_overlap=False
    except Exception:pass
    return s.done()
def chalk(name='chalk',col='#fff3d0',e=1.3):
    if name in B._M:return B._M[name]
    s=Sh(name);u=s.attr('u');fr=s.val('front',1e6);s.set(Base_Color=col,Emission_Color=col,Emission_Strength=e,Roughness=1.,Alpha=u.lt(fr));return s.done()
def dashes(pts,r,dash=6.,gap=4.,mat=None,name='dash',u0=0.,us_=1.):
    """dashed line through points, attribute u = metres"""
    P=np.array([tuple(p) for p in pts],float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];at=lambda s:np.array([np.interp(s,d,P[:,i]) for i in range(3)]);v=[];f=[];us=[];s=0.
    while s<d[-1]-.01:
        e=min(s+dash,d[-1]);q=[s]+[x for x in d if s<x<e]+[e]
        for a,b in zip(q,q[1:]):
            A,C=at(a),at(b)
            if np.linalg.norm(C-A)<1e-4:continue
            x,y=B.tube(tuple(A),tuple(C),r,n=6);k=len(v);v+=x;f+=[[i+k for i in g] for g in y if len(g)==4];us+=[u0+a*us_]*len(x)
        s=e+gap
    o=fastmesh(name,np.array(v),np.array(f),mat or chalk(),False,dict(u=us));o.visible_shadow=False;return o
def straight(L=6000.,w=10.,hh=ZT,y0=4.5,mat=None,seg=60,bat=1.,r=.7,dash=60.,gap=34.,base=True,xs=0.):
    """the straight ramp of the legend, from the tower top (y0) away to +y, L long. u = metres from its far foot"""
    v=[];u=[];y=np.linspace(0,1,seg+1)
    for t in y:
        z=hh*(1-t);b=w/2+z*bat;yy=y0+t*L;v+=[(xs-b,yy,.06),(xs-w/2,yy,z+.08),(xs+w/2,yy,z+.08),(xs+b,yy,.06)];u+=[L*(1-t)]*4
    f=[(i*4+j,(i+1)*4+j,(i+1)*4+j+1,i*4+j+1) for i in range(seg) for j in range(3)];f=[tuple(reversed(q)) for q in f]+[(0,1,2,3)];o=fastmesh('ramp',np.array(v),np.array(f),mat or ghost(),False,dict(u=u));o.visible_shadow=False;D=[]
    for i in range(4):
        if i in(0,3) and not base:continue
        p=[v[k*4+i] for k in range(seg,-1,-1)];D.append(dashes(p,r,dash,gap,name='rd'))
    D.append(dashes([v[i] for i in range(4)],r,8,5,chalk(),'rd',L-1));return o,D
def spiralpath(turns_to=ZT-1.,w=5.,slope=1/7.,off=.9,ds=1.,start=-1):
    """centre line of a square ramp that wraps the tower and climbs; returns [(x,y,z,half)]"""
    z=0.;out=[];side=0;a=lambda z:(15.3 if z<Z1+.3 else 12.19 if z<ZP else half(z))+off+w/2;c=[(-1,-1),(1,-1),(1,1),(-1,1)];p=V((-a(0)*1.0-26,-a(0),0));tgt=0
    out.append((p.x,p.y,z));k=1
    while z<turns_to and k<60:
        g=c[k%4];A=a(z);q=V((g[0]*A,g[1]*A,0));d=q-p;d.z=0;L=d.length
        if L<ds:k+=1;continue
        d/=L;axis=0 if abs(d.x)>abs(d.y) else 1;n=max(1,int(L/ds))
        for i in range(n):
            z+=ds*slope
            if z>=turns_to:break
            A=a(z);p=p+d*ds
            if axis==0:p.y=g[1]*A
            else:p.x=g[0]*A
            out.append((p.x,p.y,z))
        k+=1
        if axis==0:p.x=g[0]*a(z)
        else:p.y=g[1]*a(z)
    return out
def spiral(mat=None,w=5.,thick=2.6,outline=True,r=.16,dash=2.6,gap=1.7,**k):
    """the ramp that wraps the tower. u = metres from its foot"""
    P=np.array(spiralpath(w=w,**k));d=np.gradient(P[:,:2],axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-9;sd=np.stack([d[:,1],-d[:,0]],1);nrm=sd.copy()
    m=np.abs(sd[:-1]-sd[1:]).sum(1)>.2                        # mitre the corners a little
    u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];v=[];U=[];E=[[],[]]
    for i,p in enumerate(P):
        t=min(thick,p[2]+.02);o=p[:2]+sd[i]*w/2;n_=p[:2]-sd[i]*w/2;o2=o+sd[i]*.5;v+=[(n_[0],n_[1],p[2]-t),(n_[0],n_[1],p[2]),(o[0],o[1],p[2]),(o2[0],o2[1],p[2]-t)];U+=[u[i]]*4;E[0].append((o[0],o[1],p[2]+.05));E[1].append((o2[0],o2[1],p[2]-t))
    n=len(P);f=[(i*4+j,(i+1)*4+j,(i+1)*4+(j+1)%4,i*4+(j+1)%4) for i in range(n-1) for j in range(4)];o=fastmesh('spiral',np.array(v),np.array(f),mat or ghost(),False,dict(u=U));o.visible_shadow=False;D=[dashes(e,r*(1 if i==0 else .7),dash,gap,name='sd',us_=float(u[-1]/np.linalg.norm(np.diff(np.array(e),axis=0),axis=1).sum())) for i,e in enumerate(E)] if outline else [];o['len']=float(u[-1]);return o,D,P,u
def earth(name='earth',cols=('#7c4e2c','#a56c3c','#c98f58')):return B.ground(name,cols,.35,.9,.25,fine=8)
def heap(x,y,R,hh,mat=None,seed=1,n=90,ks=None):
    """a pile of loose earth"""
    a=np.linspace(0,TAU,n,endpoint=False);q=np.linspace(1,0,34);X=[];
    for t in q:rr=R*t*(1+.06*np.sin(a*3+seed)+.03*np.sin(a*7+seed*2));z=hh*(1-t)**1.0*(1-.10*t)+hh*.045*fb(np.cos(a)*t*4+seed,np.sin(a)*t*4,t*3,4,seed)*np.sqrt(np.maximum(t*(1-t),0))*3;X.append(np.stack([np.cos(a)*rr,np.sin(a)*rr,z-.05],1))
    o=fastmesh('heap',np.concatenate(X),gridf(n,34,True)[:, ::-1] if 0 else gridf(n,34,True),mat or earth());o.location=(x,y,0);return o
# =====================================================================  elephants
_EL={}
def _elmesh():
    if 'v' not in _EL:
        e,c=H.ell,H.cap;k=.16;b=[e((0,.35,1.92),(.86,1.42,.90),k=k),e((0,-.55,1.98),(.74,.72,.88),k=k),e((0,1.05,1.95),(.78,.70,.86),k=k),e((0,-1.42,2.42),(.48,.52,.56),k=.14),e((-.19,-1.50,2.76),(.24,.28,.22),k=.10),e((.19,-1.50,2.76),(.24,.28,.22),k=.10),e((0,-1.72,2.12),(.30,.30,.38),k=.12)]
        for x in(1,-1):b+=[c((.44*x,-.72,1.55),(.47*x,-.74,.10),.33,.235,k=.14),c((.44*x,1.18,1.55),(.47*x,1.28,.80),.40,.25,k=.14),c((.47*x,1.28,.80),(.47*x,1.20,.10),.25,.24,k=.06),e((.47*x,-.80,.07),(.27,.29,.10),k=.05),e((.47*x,1.14,.07),(.27,.29,.10),k=.05)]
        T_=[(0,-1.80,2.10),(0,-2.02,1.72),(0,-2.12,1.28),(0,-2.10,.86),(0,-2.16,.52),(0,-2.36,.34),(0,-2.52,.42)];r=[.25,.20,.165,.14,.12,.10,.085]
        b+=[c(a,q,s,t,k=.05) for a,q,s,t in zip(T_,T_[1:],r,r[1:])];lo,hi=(-1.1,-2.75,-.02),(1.1,2.0,3.12);v,f=H.nets(b,[H.axis((lo[i],hi[i],.062)) for i in range(3)],2,False);_EL['v']=(np.array(v),np.array(f))
    return _EL['v']
def elmat():
    if 'elsk' in B._M:return B._M['elsk']
    s=Sh('elsk');tc=s.node('ShaderNodeTexCoord');p=tc.outputs['Object'];x,y,z=s.xyz(p);n=s.noise(p,1.6,6,.6);w=s.noise(s.vec(x*5,y*5,z*16),1.6,5,.65,.6);c=s.ramp(n*.6+w*.4,(.34,'#4d4845'),(.52,'#6f6864'),(.70,'#8f8681'));s.set(Base_Color=c,Roughness=.82,Specular_IOR_Level=.3);s.bump(w*.8+n*.3,.7,.03);return s.done()
def elephant(cloth_=True,hide=True,seed=0):
    """2.8 m at the shoulder, about 5 t, facing -y"""
    v,f=_elmesh();o=fastmesh('elep',v,f,elmat());k=K();iv=PL('ivory','#f0e4c8',.35);dk=PL('eleye','#0f0b09',.15);m=elmat()
    for x in(1,-1):
        P_=smooth([(.22*x,-1.72,2.02),(.30*x,-2.04,1.74),(.33*x,-2.38,1.68),(.30*x,-2.68,1.84)],4)
        for i,(a,c) in enumerate(zip(P_,P_[1:])):r0=.075*(1-i/len(P_))+.018;k.add(B.tube(tuple(a),tuple(c),r0,r0*.93,10),iv)
        k.add(B.ball(.40*x,-1.72,2.46,.045,n=10,m=8),dk)
        # the ear: a thin flap, wide on top
        n1,n2=9,11;ev=[];ef=[]
        for sd in(0,1):
            for i in range(n1):
                for j in range(n2):
                    t=j/(n2-1)*math.pi;q=i/(n1-1);rx=.72*q*(1.-.18*math.cos(t));px=x*(.42+rx*math.sin(t)*1.0);pz=2.50+.42*math.cos(t)*q*1.15-.45*q*math.sin(t)**2*.55-.42*q*(1-math.cos(t))*.28;ev.append((px,-1.12+.34*q*math.sin(t)+.07*math.sin(q*5+j)*q+sd*.045,pz))
        for sd in(0,1):
            for i in range(n1-1):
                for j in range(n2-1):a=sd*n1*n2+i*n2+j;g=(a,a+1,a+n2+1,a+n2);ef.append(g if (sd==0)==(x>0) else g[::-1])
        k.add((ev,ef),m)
    k.add(B.tube((0,1.78,2.35),(.06,1.98,1.3),.05,.03,8),m);k.add(B.ball(.06,1.99,1.2,.06,.05,.14,n=8,m=6),dk)
    d=k.build('eld',True);c_=[o.data,d.data]
    if cloth_:
        q=K();red=PL('elcl%d'%(seed%2),('#a8281e','#c07a16')[seed%2],.9,bump=.5,scale=30);gd=PL('elgold','#e0a63a',.4,.5)
        a=np.linspace(-1.95,1.95,15);R=[]
        for yy,s in((-.42,1.),(1.05,1.)):R.append([(math.sin(t)*.95*(1+.03*abs(t)),yy,1.98+math.cos(t)*.98) for t in a])
        q.add((R[0]+R[1],[(i,i+1,i+16,i+15) for i in range(14)]),red);
        for yy in(-.42,1.05):
            for p_,p2 in zip(a,a[1:]):f_=lambda t:(math.sin(t)*.97*(1+.03*abs(t)),yy,1.98+math.cos(t)*1.0);q.add(B.tube(f_(p_),f_(p2),.045,n=6),gd)
        for yy in(-.85,):
            for p_,p2 in zip(np.linspace(0,TAU,20),np.linspace(0,TAU,20)[1:]):f_=lambda t:(math.sin(t)*.80,yy-.12*math.cos(t),1.98+math.cos(t)*.93);q.add(B.tube(f_(p_),f_(p2),.05,n=6),PL('rope','#c9a56a',.9))
        c_.append(q.build('elc',True).data)
    for ob in [x for x in bpy.data.objects if x.name.startswith(('elep','eld','elc'))]:
        if ob.data in c_:bpy.data.objects.remove(ob)
    return c_
def herd(pts,n,rz=0.,s=1.,cloth_=True,parent=None):
    """elephants at pts [(x,y,z)], swaying a little; returns the roots"""
    A=[elephant(cloth_,seed=i) for i in range(2)];out=[]
    for i,p in enumerate(pts):
        e=B.link(bpy.data.objects.new('el',None));e.location=p[:3];r=math.radians(p[3] if len(p)>3 else rz);e.scale=(s,)*3
        for me in A[i%2]:o=B.link(bpy.data.objects.new('elp',me));o.parent=e
        for f in range(1,n+8,6):e.rotation_euler=(.010*math.sin(f*.13+i),.020*math.sin(f*.10+i*1.7),r+.03*math.sin(f*.07+i));e.keyframe_insert('rotation_euler',frame=f)
        if parent:e.parent=parent
        out.append(e)
    return out
def walker(e,n,v=.62,ph=0.,f0=1):
    """makes one elephant of herd() walk on the spot (move its root yourself): four legs swing and lift through shape keys"""
    o=[c for c in e.children if len(c.data.vertices)>9000 or c.data.name.startswith('elep')][0];o.data=o.data.copy();o.shape_key_add(name='b');a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a);a=a.reshape(-1,3);T_=1.25/max(.2,v)*24;w=S_(1.65-a[:,2],0,.75)*np.clip((1.65-a[:,2])/1.6,0,1)
    for i,(sx,y0,o_) in enumerate(((1,-.75,0.),(-1,-.75,.5),(1,1.2,.75),(-1,1.2,.25))):
        g=w*(a[:,0]*sx>.08)*(np.abs(a[:,1]-y0)<.75)*(a[:,1]>-1.25)
        for nm in('s','l'):
            k=o.shape_key_add(name=nm+str(i));b=a.copy()
            if nm=='s':b[:,1]-=.34*g
            else:b[:,2]+=.20*g
            k.data.foreach_set('co',b.ravel());k.slider_min=-1
        for f in range(f0,f0+n+2,2):
            q=((f-f0)/T_+o_+ph)%1.;sw=1-2*q/.68 if q<.68 else -1+2*S01((q-.68)/.32);li=0 if q<.68 else math.sin((q-.68)/.32*math.pi)
            for nm,val in(('s',sw),('l',li)):k=o.data.shape_keys.key_blocks[nm+str(i)];k.value=val;k.keyframe_insert('value',frame=f)
S_=I.S
# =====================================================================  things at work
def wood():return Q.wood()
def ropem():return PL('rope','#d2ae72',.95,bump=.6,scale=60)
def rope(a,b,r=.022,sag=0.,parent=None):
    o=Q.rope(a,b,r,sag,ropem(),14)
    if parent:o.parent=parent
    return o
def sledge(L=3.2,w=1.7,parent=None):
    k=K();m=wood()
    for s in(-1,1):
        p=smooth([(s*w*.42,L*.5,.16),(s*w*.42,0,.15),(s*w*.42,-L*.42,.16),(s*w*.42,-L*.58,.34),(s*w*.42,-L*.64,.50)],4)
        for a,b in zip(p,p[1:]):k.add(B.tube(tuple(a),tuple(b),.12,n=10),m)
    for y in np.linspace(-L*.40,L*.42,5):k.add(B.tube((-w*.56,y,.32),(w*.56,y,.32),.085,n=10),Q.plank())
    k.add(B.tube((-w*.5,-L*.60,.45),(w*.5,-L*.60,.45),.07,n=8),m);o=k.build('sledge',True)
    if parent:o.parent=parent
    return o
def lash(w,d,z0,hh,parent,ys=(-.35,.35),r=.03):
    k=K();m=ropem()
    for y in ys:
        q=[(-w/2-.03,y*d,z0-.05),(-w/2-.035,y*d,z0+hh+.03),(w/2+.035,y*d,z0+hh+.03),(w/2+.03,y*d,z0-.05)]
        for a,b in zip(q,q[1:]):k.add(B.tube(a,b,r,n=8),m)
    o=k.build('lash',True);o.parent=parent;return o
def train(n,p0,rz=0.,v=.75,size=(1.5,2.3,1.15),men=6,rowgap=1.25,rollers=True,elephants_=0,seed=0,pushers=0,kinds=MEN,first=3.0,xm=.62,slab=None,rail=True):
    """a loaded sledge pulled along a straight line by men with ropes over the shoulder. p0 = place of the sledge at frame 1, front towards rz (0 = towards the camera). Returns the moving root"""
    R=B.link(bpy.data.objects.new('train',None));a=math.radians(rz);M=Matrix.Rotation(a,3,'Z');p0=V(p0);D=M@V((0,-1,0));R.rotation_euler=(0,0,a);d=v*n/24
    for f,q in((1,p0),(n+1,p0+D*d)):R.location=q;R.keyframe_insert('location',frame=f)
    I.linear(R);z=.20 if rollers else 0.;w,L,hh=size;s=sledge(L+.7,w+.3,R);s.location.z=z;b=block(w,L,hh,(0,0,z+.41),0,seed+3,parent=R) if slab is None else slab;b.parent=R;lash(w,L,z+.41,hh,R)
    if rollers:
        k=K();k.add(B.tube((-w*.5-.65,0,0),(w*.5+.65,0,0),.10,n=14),wood());k.add(B.tube((-w*.5-.66,.03,.03),(w*.5+.66,.03,.03),.075,n=8),Q.plank());ro=B._hide(k.build('roll',True))
        for i in range(int((L+6)/ .85)):
            y=L*.75-i*.85;o=B.link(bpy.data.objects.new('ro',ro.data));q=p0+M@V((0,y,.10))
            for f,t in((1,0.),(n+1,d*.5)):o.location=q+D*t;o.rotation_euler=(-t/.10,0,a);o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
            I.linear(o)
    nr=(men+1)//2;yl=-first-(nr-1)*rowgap-.55
    for sx in(-1,1):
        x=sx*(xm-RX);rope((sx*w*.36,-(L+.7)*.60,z+.45),(x,-first+.22,RZ),.022,.02,R);rope((x,-first+.22,RZ),(x,yl,RZ),.022,.0,R)
    P=[]
    for i in range(men):
        sx=-1 if i%2 else 1;y=-first-(i//2)*rowgap-(.0 if sx<0 else .28);q=p0+M@V((sx*xm,y,0));p=body(kinds[(i+seed)%len(kinds)]);z_=RZ;p.root.location=q;bpy.context.view_layer.update();tow(p,1,n+1,[tuple(q),tuple(q+D*d)],x=-1 if sx>0 else 1,z=z_);P.append(p)
    for i in range(pushers):
        sx=-1 if i%2 else 1;q=p0+M@V((sx*w*.28,L*.5+.52,0));p=body(kinds[(i+seed+2)%len(kinds)]);p.root.location=q;push(p,1,n+1,[tuple(q),tuple(q+D*d)],z+.41+hh*.62)
    R['d']=d;return R,P
def push(P,f0,f1,path,z=1.1,y=-.46):
    ps,ro,st=H._gait(P,f0,f1,path,load=1.);out=[]
    for i,(p,k) in enumerate(ps):
        w=math.sin(TAU*k);a=22+max(0,1.05-z)*62+2*w;p.add('hips',H.Rx(a*.30));p.add('spine',H.Rx(a*.40));p.add('chest',H.Rx(a*.3))
        for S,x in H.SD:Q_=p.handq(S,V((-x,0,.15)),V((0,-.25,1)));p.arm(S,V((x*.19,y/P.h+.03,z/P.h)),Q_,V((x*.8,.3,-.5)));p.curl(S,.08,thumb=.1)
        p.add('neck',H.Rx(-a*.5));p.add('head',H.Rx(-a*.4));p.face(0,0,0,jaw=4,brow=-3);out.append(p)
    H._show(P,f0,());H._apply(P,f0,out);H._roots(P,f0,ro);return P
def pole(a,b,r=.035,mat=None):return B.mesh('pole',*B.tube(a,b,r,r*.92,12),mat or wood(),True)
def raft(L=8.,W=4.2):
    """logs tied side by side; deck at z=.42 above the water"""
    R=Q.empty('raft');k=K();m=[B.ground('log%d'%i,c,2.,.6,.03,fine=8) for i,c in enumerate((('#5a3c22','#80592f','#a57c48'),('#6b4a2c','#946b3c','#ba9158')))];r=random.Random(3);nn=int(W/.42)
    for i in range(nn):x=-W/2+.21+i*.42;e=r.uniform(-.3,.3);k.add(B.tube((x,-L/2+e,.12+r.uniform(-.01,.01)),(x,L/2+e,.12),.215,.20,14),m[i%2])
    for y in(-L*.36,0,L*.36):k.add(B.tube((-W/2-.1,y,.40),(W/2+.1,y,.40),.10,n=10),m[0]);[k.add(B.tube((-W/2+.21+i*.42,y-.13,.35),(-W/2+.21+i*.42,y+.13,.35),.035,n=6),ropem()) for i in range(nn)]
    o=k.build('raftm',True);o.parent=R;return R
def lines(x0,x1,z0,z1,y,seed=1,rowh=.17,s=.085,gap=(),mat=None,r=.0055,dep=.0,name='marks',smooth_=True):
    """rows of cut marks that look like old writing but spell nothing; on a wall in the plane y, facing -y"""
    R=random.Random(seed);S=Q.Soup();z=z1-rowh*.6
    def st(P_):
        for a,b in zip(P_,P_[1:]):S.tube((a[0],y-dep,a[1]),(b[0],y-dep,b[1]),r,n=5)
    while z>z0+rowh*.4:
        x=x0+R.uniform(0,.03)
        while x<x1-s:
            k=R.randrange(6);w=s*R.uniform(.75,1.15);h_=s*R.uniform(.85,1.1)
            if not any(a<x+w/2<b and c<z<d for a,b,c,d in gap):
                cx,cz=x+w/2,z;A=lambda a0,a1,rx,rz,ox=0,oz=0,m=7:[(cx+ox+math.cos(t)*rx,cz+oz+math.sin(t)*rz) for t in np.linspace(a0,a1,m)]
                a0=R.uniform(0,6.28);st(A(a0,a0+R.uniform(2.6,5.0),w*.40,h_*.38,0,0,9))
                if k<4:a1=R.uniform(0,6.28);st(A(a1,a1+R.uniform(1.8,3.6),w*.20,h_*.20,w*R.uniform(-.2,.2),h_*R.uniform(-.25,.25)))
                if k==5:st(A(R.uniform(2.6,3.4),R.uniform(5.6,6.4),w*.34,h_*.16,0,-h_*.42))
            x+=w+s*(.30 if R.random()>.14 else .75)
        z-=rowh
    return S.obj(name,mat or PL('cutmark','#5a4833',1.),smooth_,None)
def building20(w=17.,d=13.):
    """a plain block of twenty floors, 3 m each"""
    k=K();c=PL('bw','#c98f63',.8);c2=PL('bw2','#e6d4b4',.8);g=PL('bglass','#27465c',.12);dk=PL('brail','#5e6a70',.5);k.add(B.box(0,0,0,w,d,60),c);k.add(B.box(0,0,60,w+.5,d+.5,.9),c2);k.add(B.box(w*.2,1,60.9,4,4,2.4),c2)
    for f in range(20):
        z=f*3.;k.add(B.box(0,0,z+2.72,w+.34,d+.34,.28),c2)
        for x in np.linspace(-w/2+2.1,w/2-2.1,4):
            bal=abs(x)<w*.25;k.add(B.box(x,-d/2-.02,z+(.3 if bal else .95),2.2,.10,2.1 if bal else 1.4),g);k.add(B.box(x,-d/2-.05,z+(.3 if bal else .95),.08,.10,2.1 if bal else 1.4),c2)
            if bal:k.add(B.box(x,-d/2-.75,z+.02,3.2,1.5,.16),c2);k.add(B.box(x,-d/2-1.45,z+.18,3.2,.06,.85),dk)
        for y in np.linspace(-d/2+2.2,d/2-2.2,3):
            for s in(-1,1):k.add(B.box(s*(w/2+.02),y,z+.95,.10,1.9,1.4),g)
    return k.build('b20')
def book(P,open_=1.):
    """an open book with blank pages, held in front of the chest: child of the left hand is not needed, the pose keeps still"""
    k=K();cv=PL('bookc','#8a2418',.6);pg=PL('page','#f3e6c4',.9)
    for s in(-1,1):
        k.add(([(0,-.155,0),(s*.225,-.155,.035),(s*.225,.155,.035),(0,.155,0),(0,-.155,-.012),(s*.23,-.16,.022),(s*.23,.16,.022),(0,.155,-.012)],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3)]),cv);v=[];n=9
        for i in range(n):t=i/(n-1);v+=[(s*.215*t,-.147,.004+.030*t+.030*math.sin(math.pi*min(1,t*1.25))**.8),(s*.215*t,.147,.004+.030*t+.030*math.sin(math.pi*min(1,t*1.25))**.8)]
        k.add((v,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n-1)]),pg);[k.add(([(s*(.03+.0*j),-.12+j*.022,.052),(s*.19,-.12+j*.022,.056),(s*.19,-.113+j*.022,.056),(s*.03,-.113+j*.022,.052)],[(0,1,2,3)]),PL('ln','#8d7a5c',1.)) for j in range(11)]
    return k.build('book',True)
def scaffold(x0,x1,y0,y1,z0,z1,step=2.4,seed=1,deck=True):
    """bamboo poles tied with rope"""
    k=K();m=B.ground('bamboo',('#8d6f35','#b8954c','#d9ba70'),3.,.3,.01);r=random.Random(seed);xs=np.linspace(x0,x1,max(2,int(round((x1-x0)/step))+1))
    for y in(y0,y1):
        for x in xs:k.add(B.tube((x+r.uniform(-.05,.05),y,z0),(x+r.uniform(-.08,.08),y,z1+r.uniform(.2,.9)),.05,.04,8),m)
        for z in np.arange(z0+1.6,z1+.1,1.8):k.add(B.tube((x0-.4,y+.05,z),(x1+.4,y+.05,z+r.uniform(-.05,.05)),.045,n=8),m)
    if deck:
        for i in range(int((y1-y0)/.26)):k.add(B.box((x0+x1)/2,y0+.13+i*.26,z1-.1,x1-x0+.6,.24,.05),Q.plank())
    return k.build('scaf',True)

def doublewall(n,cy=0.,z0=Z1,courses=16,first=3,f0=2,f1=None,side=1,seed=3):
    """right half of the double wall, cut open at y=cy: outer wall 3.2 m, corridor 1.7 m, inner wall 3.4 m. Courses appear one after the other"""
    r=random.Random(seed);f1=f1 or int(n*.92);z=z0;st=fresh();ins=granite('inside',('#806f58','#b09a78','#d8c198'),1.,.1)
    for c in range(courses):
        h_=.62;A=[];In=[]
        for x0,x1 in((8.99,12.19),(3.885,7.315)):
            x=x0
            while x<x1-.05:
                w=min(1.25*r.uniform(.8,1.25),x1-x);w=x1-x if x1-x-w<.45 else w;A.append(TP.cb(x+w/2,cy+.55+r.uniform(-.03,.03),z,w-.025,1.1,h_-.02,.03));x+=w
        for y in np.arange(cy+1.1,cy+13,1.3):
            d=1.28;o=(c%2)*.5
            In+=[TP.cb(8.99+.45+r.uniform(-.015,.015),y+d/2+o,z,.9,d,h_-.02,.03),TP.cb(7.315-.45+r.uniform(-.015,.015),y+d/2+o,z,.9,d,h_-.02,.03),TP.cb(12.19-.45+r.uniform(-.015,.015),y+d/2+o,z,.9,d,h_-.02,.03),TP.cb(3.885+.45,y+d/2+o,z,.9,d,h_-.02,.03)]
        In+=[TP.cb(10.6,cy+7,z,2.6,12,h_-.03,.03),TP.cb(5.6,cy+7,z,2.6,12,h_-.03,.03)]
        for P_,m,nm in((A,st,'dwA'),(In,ins,'dwB')):
            o=TP.tomesh(nm,P_,m,.5)
            if c>=first:
                f=int(f0+(c-first)/(courses-first)*(f1-f0));o.hide_render=True;o.keyframe_insert('hide_render',frame=0);o.hide_render=False;o.keyframe_insert('hide_render',frame=f)
                for g,q in((f,.35),(f+3,0)):o.location.z=q;o.keyframe_insert('location',frame=g)
        z+=h_
    return z
def steps(x0,x1,y0,z0,rows=6,back=.32,bh=.62,dep=2.6,seed=1,ax='x',mat=None,skip_top=None):
    """courses of blocks, each one set a little further in (+y) than the one below"""
    out=[]
    for i in range(rows):
        o=masonry(x0,x1,y0+i*back,z0+i*bh,z0+(i+1)*bh-.02,1.35,bh,dep,seed+i,mat)
        out.append(o)
    return out
def ground_block(w=36.8,name='cube',mat=None,z=0.):return B.mesh(name,*B.box(0,0,z,w,w,w),mat or granite())
def cubemat(name,cols,line='#5f5344',s_=.10):
    """a big cube made of many small blocks"""
    s=Sh(name);tc=s.node('ShaderNodeTexCoord');g=s.node('ShaderNodeNewGeometry');x,y,z=s.xyz(g.outputs['Position']);nx,ny,nz=s.xyz(g.outputs['Normal']);u=x*(1-nx.abs().gt(.5))+y*nx.abs().gt(.5);v=z*(1-nz.gt(.5))+y*nz.gt(.5);br=s.node('ShaderNodeTexBrick');s.nt.links.new(s.vec(u,v,0.),br.inputs['Vector'])
    for k_,q in(('Scale',s_*3),('Mortar Size',.022),('Brick Width',1.6),('Row Height',.8)):br.inputs[k_].default_value=q
    br.inputs['Color1'].default_value=B.rgb(cols[0]);br.inputs['Color2'].default_value=B.rgb(cols[1]);br.inputs['Mortar'].default_value=B.rgb(line);n=s.noise(g.outputs['Position'],.4,6,.65);s.set(Base_Color=s.mix(n.ss(.35,.65)*.35,br.outputs['Color'],line),Roughness=.9);s.bump(n,.3,.1);return s.done()
def meru(x,y,s=1.,mat=None,seed=5):
    """a mountain with the outline of the tower: ridges and gullies, blue with distance"""
    n=170;g=np.linspace(-1,1,n);X,Y=np.meshgrid(g,g);d=np.maximum(np.abs(X),np.abs(Y))*.55+np.hypot(X,Y)*.45;e=I.eroded(X*2.6+4,Y*2.6+7,7,seed,.7);Z=np.clip(1.06-d*1.55,0,2)**1.18*(1+.38*(e-.5))-.03;Z=np.where(d>.82,-.05,Z);o=fastmesh('meru',np.stack([X*62*s,Y*62*s,Z*92*s],-1).reshape(-1,3),gridf(n,n),mat or B.ground('merum',('#3e5a86','#5f7fae','#93aed0'),.05/s,.9,.8*s));o.location=(x,y,0);return o
def table(w=2.3,d=1.0,h_=.80):
    k=K();m=Q.plank()
    for i in range(5):k.add(B.box(0,-d/2+d/10+i*d/5,h_-.06,w,d/5-.006,.06),m)
    for a in(-1,1):
        k.add(B.box(a*(w/2-.10),0,h_-.16,.07,d*.9,.10),wood())
        for b in(-1,1):k.add(B.box(a*(w/2-.10),b*(d/2-.10),0,.09,.09,h_-.06),wood())
    k.add(B.box(0,0,.22,w-.3,.07,.07),wood());return k.build('table')
