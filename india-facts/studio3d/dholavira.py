"""Dholavira: every model for the film. 1 unit = 1 m. The world is the real plan turned by half a circle:
+y is SOUTH (the high side, castle), -y is north (the low side), +x is west, -x is east, so a camera looking to +y sees the city climb to the castle.
Outer wall 771 x 617 m, 13 m fall, castle and bailey, ceremonial ground 283 x 47 m, middle and lower town, sixteen reservoirs, two streams.
Land, salt and water are numpy height fields and shaders; nothing is simulated."""
import sys,os,math,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B
from lib import V
from mathutils import Matrix
TAU=2*math.pi
# =====================================================================  noise and grids
def _hash(i,j,k,s):
    n=(i.astype(np.int64)*374761393+j.astype(np.int64)*668265263+k.astype(np.int64)*2147483647+s*1274126177)&0xffffffff;n=((n^(n>>13))*1274126177)&0xffffffff;return ((n^(n>>16))&0xffff)/65535.
def noise3(x,y,z,s=0):
    """value noise 0..1, any arrays"""
    x,y,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float),np.asarray(z,float));i,j,k=np.floor(x),np.floor(y),np.floor(z);u,v,w=x-i,y-j,z-k;f=lambda t:t*t*t*(t*(t*6-15)+10);u,v,w=f(u),f(v),f(w);H=lambda a,b,c:_hash(i+a,j+b,k+c,s)
    L=lambda a,b,t:a+(b-a)*t;return L(L(L(H(0,0,0),H(1,0,0),u),L(H(0,1,0),H(1,1,0),u),v),L(L(H(0,0,1),H(1,0,1),u),L(H(0,1,1),H(1,1,1),u),v),w)
def fb(x,y,z=0.,o=5,s=0):
    """fractal noise about -1..1"""
    a=1.;t=0.;q=0.;x,y,z=[np.asarray(c,float) for c in(x,y,z)]
    for i in range(o):t=t+a*(noise3(x,y,z,s+i)*2-1);q+=a;a*=.5;x,y=x*1.62-y*1.18+3.1,x*1.18+y*1.62+1.7;z=z*2+5.3
    return t/q*1.6
S=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def fastmesh(name,v,f,mats=None,smooth=True,attrs=None,mi=None,col=None):
    """v (n,3), f (m,4) or (m,3) as numpy"""
    v=np.asarray(v,np.float32);f=np.asarray(f,np.int32);k=f.shape[1];me=bpy.data.meshes.new(name);me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(len(f),dtype=np.int32)*k)
    for m in(mats if isinstance(mats,(list,tuple)) else [mats] if mats else []):me.materials.append(m)
    if mi is not None:me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    for n,a in(attrs or {}).items():
        a=np.asarray(a,np.float32);q=me.attributes.new(n,'FLOAT' if a.ndim==1 else 'FLOAT_VECTOR','POINT');q.data.foreach_set('value' if a.ndim==1 else 'vector',a.ravel())
    me.update();me.validate();me.polygons.foreach_set('use_smooth',np.full(len(me.polygons),smooth));o=bpy.data.objects.new(name,me);return B.link(o,col)
def gridf(nx,ny,wrap=False):
    i,j=np.meshgrid(np.arange(nx if wrap else nx-1),np.arange(ny-1));a=j*nx+i;b=j*nx+(i+1)%nx;return np.stack([a,b,b+nx,a+nx],-1).reshape(-1,4)
class K:
    """collects parts with different materials into one object"""
    def __init__(k):k.v=[];k.f=[];k.m=[];k.mats=[];k.n=0
    def add(k,part,mat):
        if mat not in k.mats:k.mats.append(mat)
        v,f=part;k.v+=[tuple(p) for p in v];k.f+=[[i+k.n for i in q] for q in f];k.m+=[k.mats.index(mat)]*len(f);k.n+=len(v);return k
    def build(k,name,smooth=False,col=None):
        o=B.mesh(name,k.v,k.f,None,smooth,col)
        for m in k.mats:o.data.materials.append(m)
        o.data.polygons.foreach_set('material_index',k.m);return o
# =====================================================================  small language for node trees: sockets with + - * /
class N:
    def __init__(s,nt,k):s.nt=nt;s.k=k
    def _(s,op,b=None,c=None,cl=False):
        n=s.nt.nodes.new('ShaderNodeMath');n.operation=op;n.use_clamp=cl
        for i,q in enumerate((s,b,c)):
            if q is None:continue
            if isinstance(q,N):s.nt.links.new(q.k,n.inputs[i])
            else:n.inputs[i].default_value=q
        return N(s.nt,n.outputs[0])
    def __add__(s,b):return s._('ADD',b)
    __radd__=__add__
    def __sub__(s,b):return s._('SUBTRACT',b)
    def __rsub__(s,b):return (s*-1.)+b
    def __mul__(s,b):return s._('MULTIPLY',b)
    __rmul__=__mul__
    def __truediv__(s,b):return s._('DIVIDE',b)
    def __pow__(s,b):return s._('POWER',b)
    def fr(s):return s._('FRACT')
    def abs(s):return s._('ABSOLUTE')
    def sin(s):return s._('SINE')
    def cos(s):return s._('COSINE')
    def sqrt(s):return s._('SQRT')
    def lt(s,b):return s._('LESS_THAN',b)
    def gt(s,b):return s._('GREATER_THAN',b)
    def min(s,b):return s._('MINIMUM',b)
    def max(s,b):return s._('MAXIMUM',b)
    def ss(s,a,b):
        n=s.nt.nodes.new('ShaderNodeMapRange');n.interpolation_type='SMOOTHSTEP';s.nt.links.new(s.k,n.inputs[0])
        for i,q in((1,a),(2,b)):
            if isinstance(q,N):s.nt.links.new(q.k,n.inputs[i])
            else:n.inputs[i].default_value=q
        return N(s.nt,n.outputs[0])
def _in(nt,sock,v):
    if isinstance(v,N):nt.links.new(v.k,sock)
    elif hasattr(v,'is_output'):nt.links.new(v,sock)
    else:sock.default_value=v
class Sh:
    """a material and its helpers"""
    def __init__(s,name):s.m,s.nt,s.b=B._nt(name);s.name=name
    def node(s,t,**k):return B._n(s.nt,t,**k)
    def pos(s):
        g=s.node('ShaderNodeNewGeometry');s.g=g;return g.outputs['Position']
    def attr(s,n,kind='GEOMETRY'):a=s.node('ShaderNodeAttribute',attribute_name=n,attribute_type=kind);return N(s.nt,a.outputs['Fac'])
    def xyz(s,v):q=s.node('ShaderNodeSeparateXYZ');s.nt.links.new(v,q.inputs[0]);return [N(s.nt,o) for o in q.outputs]
    def vec(s,x,y,z):
        q=s.node('ShaderNodeCombineXYZ')
        for i,c in enumerate((x,y,z)):_in(s.nt,q.inputs[i],c)
        return q.outputs[0]
    def noise(s,v,sc,det=5,rough=.55,dist=0.):
        t=s.node('ShaderNodeTexNoise');s.nt.links.new(v,t.inputs['Vector']);t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=det;t.inputs['Roughness'].default_value=rough;t.inputs['Distortion'].default_value=dist;return N(s.nt,t.outputs[0])
    def ramp(s,f,*st):
        r=s.node('ShaderNodeValToRGB');e=r.color_ramp.elements;_in(s.nt,r.inputs[0],f)
        for i,(p,c) in enumerate(st):
            q=e[i] if i<1 else (e[1] if i==1 and len(st)==2 else e.new(p) if i<len(st)-1 else e[len(st)-1]);q.position=p;q.color=B.rgb(c) if isinstance(c,str) else c
        return r.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        x=s.node('ShaderNodeMix',data_type='RGBA',blend_type=mode)
        for i,q in((0,f),(6,a),(7,b)):_in(s.nt,x.inputs[i],B.rgb(q) if isinstance(q,str) else q)
        return x.outputs[2]
    def bump(s,h,st=.5,d=.05):
        q=s.node('ShaderNodeBump');q.inputs['Strength'].default_value=st;q.inputs['Distance'].default_value=d;_in(s.nt,q.inputs['Height'],h);s.nt.links.new(q.outputs[0],s.b.inputs['Normal']);return q
    def set(s,**k):
        for n,v in k.items():n=n.replace('_',' ');_in(s.nt,s.b.inputs[n],B.rgb(v) if isinstance(v,str) else v)
        return s
    def val(s,name,v):q=s.node('ShaderNodeValue');q.name=name;q.outputs[0].default_value=v;return N(s.nt,q.outputs[0])
    def done(s):B._M[s.name]=s.m;return s.m
def keyval(m,name,keys,lin=True):
    """keys on a named value node of a material or a geometry node tree"""
    nt=m.node_tree if hasattr(m,'node_tree') else m;q=nt.nodes[name].outputs[0]
    for f,v in keys:q.default_value=v;q.keyframe_insert('default_value',frame=f)
    if lin:
        for cb in _bags(nt.animation_data.action):
            for fc in cb.fcurves:
                if name in fc.data_path:
                    for p in fc.keyframe_points:p.interpolation='LINEAR'
def _bags(a):
    for l in a.layers:
        for st in l.strips:
            for cb in st.channelbags:yield cb
def linear(o):
    for cb in _bags(o.animation_data.action):
        for fc in cb.fcurves:
            for p in fc.keyframe_points:p.interpolation='LINEAR'
def keys(o,path,ks,lin=False):
    """ks=[(frame,value),...]"""
    for f,v in ks:setattr(o,path,v);o.keyframe_insert(path,frame=int(f))
    if lin:linear(o)
def sunvec(o):return (o.rotation_euler.to_matrix()@V((0,0,1))).normalized()
def smooth(pts,k=8):
    """Catmull-Rom through points"""
    P=[V(p) for p in pts];P=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]];o=[]
    for i in range(1,len(P)-2):
        for j in range(k):t=j/k;a,b,c,d=P[i-1:i+3];o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[P[-2]]
def sweep(name,pts,r,mat,n=10,cap=True):
    """tube along points; attribute u = metres from the start"""
    p=np.array([tuple(q) for q in pts],float);m=len(p);t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;up=np.array([0,0,1.]);sd=np.cross(t,up);bad=np.linalg.norm(sd,axis=1)<.12
    if bad.any():
        g=np.nonzero(~bad)[0];ref=sd[g[0]] if len(g) else np.array([1.,0,0])
        for i in np.nonzero(bad)[0]:q=sd[g[np.argmin(abs(g-i))]] if len(g) else ref;sd[i]=q-t[i]*(q@t[i])
    sd/=np.linalg.norm(sd,axis=1)[:,None]+1e-9;nn=np.cross(sd,t);u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];a=np.arange(n)*TAU/n;R=np.broadcast_to(np.asarray(r,float),(m,))
    v=p[:,None]+(np.cos(a)[None,:,None]*sd[:,None]+np.sin(a)[None,:,None]*nn[:,None])*R[:,None,None];f=gridf(n,m,True);o=fastmesh(name,v.reshape(-1,3),f,mat,True,dict(u=np.repeat(u,n)));o['len']=float(u[-1]);return o
def ribbon(name,pts,w,mat,lift=.03,cr=5):
    """flat strip of water along points; u = metres along, v = -1..1 across"""
    p=np.array([tuple(q) for q in pts],float);t=np.gradient(p,axis=0);sd=np.stack([t[:,1],-t[:,0]],1);sd/=np.linalg.norm(sd,axis=1)[:,None]+1e-9;k=np.linspace(-1,1,cr);W=np.broadcast_to(np.asarray(w,float),(len(p),));u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    v=np.empty((len(p),cr,3));v[...,:2]=p[:,None,:2]+sd[:,None]*k[None,:,None]*W[:,None,None]*.5;v[...,2]=p[:,None,2]+lift;o=fastmesh(name,v.reshape(-1,3),gridf(cr,len(p)),mat,True,dict(u=np.repeat(u,cr),v=np.tile(k,len(p))));o['len']=float(u[-1]);return o
def bushes(n=4,col='#7d6a4a',seed=5):
    """low cushion bushes of the cold desert"""
    r=random.Random(seed);out=[];m=[B.plain('bush'+col,col,.95),B.plain('bushd'+col,'#5a4a3a',.95)]
    for k in range(n):
        q=K()
        for i in range(130):a=r.uniform(0,TAU);e=r.uniform(.15,1.4);L=r.uniform(.22,.46);d=V((math.cos(a)*math.sin(e),math.sin(a)*math.sin(e),math.cos(e)*.8));p=d*L*.25;t=p+d*L;s_=d.orthogonal().normalized()*.018;q.add(([tuple(p-s_),tuple(p+s_),tuple(t)],[(0,1,2)]),m[i%4==0]);s2=d.cross(s_).normalized()*.03;c=p.lerp(t,.7);q.add(([tuple(c-s2),tuple(c+s2),tuple(c+d*.09+s2*.4)],[(0,1,2)]),m[0])
        out.append(B._hide(q.build('bush%d'%k)))
    return out
def drytufts(n=5,seed=3):
    r=random.Random(seed);out=[]
    for k in range(n):
        v=[];f=[]
        for i in range(30):
            a=r.uniform(0,TAU);q=r.uniform(0,.13);x,y=math.cos(a)*q,math.sin(a)*q;H_=r.uniform(.08,.26);b=math.cos(a)*r.uniform(.02,.16);c=math.sin(a)*r.uniform(.02,.16);w=.006;j=len(v);d=r.uniform(0,3.14);dx,dy=math.cos(d)*w,math.sin(d)*w;v+=[(x-dx,y-dy,0),(x+dx,y+dy,0),(x+dx*.7+b*.4,y+dy*.7+c*.4,H_*.6),(x-dx*.7+b*.4,y-dy*.7+c*.4,H_*.6),(x+b,y+c,H_)];f+=[(j,j+1,j+2,j+3),(j+3,j+2,j+4)]
        out.append(B._hide(B.mesh('dry%d'%k,v,f,B.plain('dryb%d'%(k%3),('#8a6a42','#a98a58','#6f5a44')[k%3],.9))))
    return out
# =====================================================================  light and air
def sun(elev,az,strength,col=(1,.91,.78),name='sun',angle=.8):
    """az 90 = light from +x, 180 = from -y (behind a camera that looks to +y)"""
    d=bpy.data.lights.new(name,'SUN');d.energy=strength;d.angle=math.radians(angle);d.color=col;o=B.link(bpy.data.objects.new(name,d));a,e=math.radians(az),math.radians(elev);o.rotation_euler=V((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))).to_track_quat('Z','Y').to_euler();return o
AIR=dict(D=9000,col='#e4d8e6',e=1.)
def _world(fill,ground_=(.80,.74,.70,1)):
    s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;nt=w.node_tree;q=Sh.__new__(Sh);q.nt=nt;q.name='sky';q.m=w;c=q.node('ShaderNodeTexCoord');q.dir=c.outputs['Generated'];q.x,q.y,q.z=q.xyz(q.dir);q.fill=q.val('fill',fill);q.camk=q.val('camk',1.);return q
def _wset(q,cam,amb):
    lp=q.node('ShaderNodeLightPath');f=N(q.nt,lp.outputs['Is Camera Ray'])+N(q.nt,lp.outputs['Is Glossy Ray']);c=q.mix(f.min(1.),amb,cam);q.nt.links.new(c,q.nt.nodes['Background'].inputs[0]);g=f.min(1.);q.nt.links.new((q.fill*(1.-g)+q.camk*g).k,q.nt.nodes['Background'].inputs[1])
def day(elev=48,az=215,strength=6.2,fill=.42,top='#3f68c4',mid='#aab6e6',low='#fff0e6',cloud=.55,rot=0.):
    """hot clear day over the salt: lavender horizon, thin high cloud"""
    AIR.update(D=13000,col='#e6dae6',e=1.);q=_world(fill);z=q.z;c=q.ramp(z,(0.,low),(.09,'#e2d6ea'),(.26,mid),(.80,top));d=z.max(.03)+.10;u,v=q.x/d,q.y/d
    n=q.noise(q.vec(u*.9+rot,v*.32,1.7),1.5,9,.62,.5);m=n.ss(.50,.74)*cloud*z.ss(.02,.16);c=q.mix(m,c,'#fffaf6');_wset(q,c,(.74,.72,.80,1));return sun(elev,az,strength)
def storm(elev=44,az=215,strength=2.6,fill=.95,gap=.30,t=0.,speed=None,n=100,glow='#ffcf8e',col=(1,.86,.68)):
    """grey-violet monsoon cloud with breaks of light. keys on the world tree: 'gap' (0 closed .. 1 open), 'fill', 'mt' (cloud drift)"""
    AIR.update(D=3200,col='#8d86a4',e=.62);q=_world(fill);z=q.z;g=q.val('gap',gap);mt=q.val('mt',t);d=z.max(.02)+.16;u,v=q.x/d,q.y/d
    a=q.noise(q.vec(u*.55+mt,v*.55,mt*.6),1.25,10,.60,.35);b=q.noise(q.vec(u*1.5+mt*1.7,v*1.5,3.+mt),1.6,8,.62,.6);h_=a*.68+b*.32;c=q.ramp(h_,(.30,'#38334d'),(.42,'#5d5674'),(.52,'#8a81a0'),(.62,'#bdb2c2'),(.74,'#eee0da'))
    op=(b*.45+a*.55+(z*-.10)).ss(.62-g*.42+.0,.70-g*.36);sky_=q.ramp(z,(0.,'#ffd79c'),(.14,'#f3bf98'),(.34,'#c3a9c0'),(.8,'#6f88c8'));c=q.mix(op*g.ss(.02,.25),c,sky_);c=q.mix(z.ss(.13,-.02)*(.35+g*.5),c,glow);_wset(q,c,(.66,.64,.78,1))
    if speed:keyval(q.m,'mt',[(1,t),(n,t+speed*n/24)])
    return sun(elev,az,strength,col)
def skykey(name,ks):keyval(bpy.context.scene.world,name,ks)
def air(D=None,col=None,top=.90,e=None):
    """distance: every material fades to the sky's colour"""
    D=D or AIR['D'];col=col or AIR['col'];e=e or AIR['e']
    for m in bpy.data.materials:
        if not m.use_nodes or m.get('air') or m.name.startswith(('ray','puff','rain','noair','dust')):continue
        nt=m.node_tree;o=[x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'][0]
        if not o.inputs[0].links:continue
        s=o.inputs[0].links[0].from_socket;c=B._n(nt,'ShaderNodeCameraData');f=(N(nt,c.outputs['View Distance'])*(-1./D))._('EXPONENT');f=(1.-f)*top;em=B._n(nt,'ShaderNodeEmission');em.inputs[0].default_value=B.rgb(col);em.inputs[1].default_value=e;mx=B._n(nt,'ShaderNodeMixShader');nt.links.new(f.k,mx.inputs[0]);nt.links.new(s,mx.inputs[1]);nt.links.new(em.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],o.inputs[0]);m['air']=1
# =====================================================================  the plan (metres)
XA,XB,YA,YB=-385.5,385.5,-308.5,308.5;FALL=13.;SALT=-4.4
CAS=(-62,78,85,203);BAI=(90,208,85,203);MID=(-95,255,-215,75);LOWT=(-335,-118,-215,70);GRD=(-35,248,28,75)
STREET=80.                                     # main street of the middle town, runs along y to the castle's north gate
RES=dict(S1=(-352,-290,234,284,5.5),S2=(-275,-212,234,284,5.5),S3=(-197,-128,234,284,5.5),E=(-150,-120.7,110,183.4,10.6),S4=(-30,3.4,226,235,7.),S5=(40,128,234,284,5.5),S6=(145,232,234,284,5.5),
 W1=(285,343,206,284,5.5),W2=(285,343,121,190,5.5),W3=(285,343,36,105,5.5),W4=(285,343,-49,20,5.),W5=(285,343,-134,-65,5.),N1=(-350,-232,-287,-240,4.5),N2=(-216,-92,-287,-240,4.5),N3=(-76,58,-287,-240,4.5),N4=(74,232,-287,-240,4.5))
ORDER=['S1','S2','S3','E','S4','S5','S6','W1','W2','W3','W4','W5','N1','N2','N3','N4']
LINKS=[('S1','S2'),('S2','S3'),('S3','E'),('S3','S4'),('S4','S5'),('S5','S6'),('S6','W1'),('W1','W2'),('W2','W3'),('W3','W4'),('W4','W5'),('N1','N2'),('N2','N3'),('N3','N4')]
BUND=6.
def fall(x,y):return FALL*np.clip(.75*(np.asarray(y,float)-YA)/(YB-YA)+.25*(XB-np.asarray(x,float))/(XB-XA),-.12,1.12)
def rim(k):x0,x1,y0,y1,_=RES[k];return float(max(fall(x,y) for x in(x0,x1) for y in(y0,y1)))+.55
def full(k):return rim(k)-.40
_ST={}
def stream(k):
    """centre line of a stream: 'N' Mansar in the north (front), 'S' Manhar in the south (back)"""
    if k not in _ST:
        P=[(-1500,560),(-1150,240),(-820,-60),(-600,-262),(-440,-352),(-250,-385),(-40,-372),(170,-395),(390,-380),(560,-440),(760,-560),(1000,-700)] if k=='N' else [(-1500,1150),(-1100,860),(-760,560),(-560,425),(-380,372),(-180,388),(30,368),(230,384),(400,352),(520,230),(590,60),(660,-120),(790,-250),(1000,-330)];_ST[k]=np.array([tuple(p)[:2] for p in smooth([(a,b,0) for a,b in P],18)])
    return _ST[k]
def sdist(x,y,k):
    x=np.asarray(x,float);y=np.asarray(y,float);sh=np.broadcast(x,y).shape;X=np.broadcast_to(x,sh).ravel();Y=np.broadcast_to(y,sh).ravel();p=stream(k);a=p[:-1];d=p[1:]-a;L=(d*d).sum(1);o=np.full(len(X),1e3)
    for i in range(0,len(X),60000):
        u=np.stack([X[i:i+60000],Y[i:i+60000]],1)[:,None]-a[None];t=np.clip((u*d).sum(2)/L,0,1);o[i:i+60000]=np.sqrt(((u-t[...,None]*d)**2).sum(2).min(1))
    return o.reshape(sh)
def inr(x,y,r,g=0.):return (x>r[0]-g)&(x<r[1]+g)&(y>r[2]-g)&(y<r[3]+g)
def rdist(x,y,r):return np.hypot(np.maximum(np.maximum(r[0]-x,x-r[1]),0),np.maximum(np.maximum(r[2]-y,y-r[3]),0))
STAGE=[]                                       # extra height functions of a shot: f(x,y,z)->z
def isle(x,y):e=rdist(x,y,(-1500,470,-335,1500))+70*fb(x*.006,y*.006,o=4,s=12);return 1-S(e,40,190)
def hz(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);z=fall(x,y);out=rdist(x,y,(XA,XB,YA,YB));k=S(out,10,90);z=z+k*(1.3*fb(x*.012,y*.012,o=4,s=5))+.10*fb(x*.3,y*.3,o=3,s=9)*(.3+.7*k);z=z+S(y,480,1150)*24*(.65+.7*fb(x*.0032,y*.0032,o=5,s=31))+S(-x,560,1300)*13*(.6+.7*fb(x*.004+4,y*.004,o=5,s=33))
    rp=np.clip((y-52)/33.,0,1)*8.*np.where((np.abs(x-8)<3.4)&(y<86.5)&(y>50),1,0);z=z+np.where(inr(x,y,CAS),0,rp)
    d=np.minimum(sdist(x,y,'N'),sdist(x,y,'S')+0*x);z=z-(2.3+.2*fb(x*.08,y*.08,o=2,s=3))*(1-S(d,4.,10.));m=isle(x,y);z=SALT+(z-SALT)*m+(1-m)*.05*fb(x*.05,y*.05,o=3,s=8)
    z=z+8.*np.where(inr(x,y,CAS),1,0)+4.*np.where(inr(x,y,BAI),1,0)
    for r in RES.values():z=np.where(inr(x,y,r,2.6),np.minimum(z,fall(np.clip(x,r[0],r[1]),np.clip(y,r[2],r[3]))-r[4]-1.2),z)
    for f in STAGE:z=f(x,y,z)
    return z
h=lambda x,y:float(hz(x,y))
def P3(x,y,dz=0.):return (x,y,h(x,y)+dz)
# =====================================================================  materials
OCH=('#6e4a28','#a97a45','#d8b47c');HON=('#ae7636','#d6a455','#efcf90');PNK=('#b98d74','#dbb89c','#f3dcc2');MUDC=('#a5652f','#cd8f4a','#e6b774')
def landmat():
    if 'land' in B._M:return B._M['land']
    s=Sh('land');p=s.pos();x,y,z=s.xyz(p);n=s.noise(p,.030,8,.62);f=s.noise(p,.9,7,.65);g=s.noise(p,11,4,.62);nz=s.xyz(s.g.outputs['Normal'])[2];c=s.ramp(n*.45+f*.38+g*.17,(.36,OCH[0]),(.50,OCH[1]),(.64,OCH[2]));scr=s.noise(p,.055,7,.7).ss(.52,.66)*z.ss(SALT+1.2,SALT+3.);c=s.mix(scr*.38,c,'#8c8448')
    wp=s.vec(x+f*.55,y+g*.12+n*.8,0.);v=s.node('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE');s.nt.links.new(wp,v.inputs['Vector']);v.inputs['Scale'].default_value=.62;e=N(s.nt,v.outputs[0]);rd=e.ss(.085,.0);cd=s.node('ShaderNodeCameraData');near=N(s.nt,cd.outputs['View Distance']).ss(260.,25.);big=s.noise(p,.011,6,.6)
    sc=s.ramp(big*.6+f*.4,(.36,'#cfc8dd'),(.50,'#efeaf0'),(.62,'#fffdf8'));sc=s.mix(e.ss(.30,.05)*(1-rd)*near*.45,sc,'#b9aecb');sc=s.mix(rd*near,sc,'#ffffff');m=(z+(f-.5)*.7+(n-.5)*1.7).ss(SALT+.95,SALT+.30)
    sea=s.val('sea',0.);wet=s.val('wet',0.);t=s.val('t',0.);c=s.mix(wet*.55,c,s.mix(1.,c,'#6b5648','MULTIPLY'));wn=s.noise(s.vec(x+t*1.6,y*2.2,t*.8),.16,7,.62);wd=s.ramp(big*.55+wn*.45,(.38,'#2c5f5e'),(.52,'#56857c'),(.66,'#a3b9a3'));sm=((z*-1.+SALT+.62+(f-.5)*.5)+(big-.5)*1.4+sea*2.6-1.55).ss(-.12,.12)*m*sea.ss(.0,.15);fo=((sm*2-1).abs()).ss(1.,.35)*sm.ss(.0,.3)
    c=s.mix(m,c,sc);c=s.mix(sm,c,wd);c=s.mix(fo*.6,c,'#f3f6ea');s.set(Base_Color=c,Roughness=(.92-m*.22-wet*.35)*(1-sm)+sm*.13,Specular_IOR_Level=.3);s.bump((f*.55+g*.35)*(1-m)*(1-sm)+rd*near*m*(1-sm)*.8+g*m*.12*(1-sm)+wn*sm*.8,.75,.09);return s.done()
def _uv(s,p):
    """u along the wall, z up, whatever way the wall faces; on flat tops the ground plan"""
    x,y,z=s.xyz(p);nx,ny,nz=s.xyz(s.g.outputs['Normal']);k=nx.abs().gt(ny.abs());u=y*k+x*(1.-k);tp=nz.gt(.75);return u*(1.-tp)+x*tp,z*(1.-tp)+y*tp,tp,z
def masonry(name='stone',cols=HON,bw=.85,bh=.32,joint=.05,bump=.9,rough=.88,dirt=.35):
    """coursed dressed stone from a shader, for walls seen from a few metres to a kilometre away"""
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();u,w,tp,z=_uv(s,p);n=s.noise(p,.35,7,.6);g=s.noise(p,8,5,.6);r=w/bh+(g-.5)*.12;row=r._('FLOOR');q=u/bw+(row*.5).fr()+(row*17.31).sin()*.4;cel=q._('FLOOR');fq=q.fr();fr_=r.fr();e=((fq.min(1.-fq))*bw).min((fr_.min(1.-fr_))*bh);wn=s.node('ShaderNodeTexWhiteNoise',noise_dimensions='2D');s.nt.links.new(s.vec(cel,row,0.),wn.inputs['Vector']);rd=N(s.nt,wn.outputs[0]);jt=e.ss(joint*.75,joint*.15)
    c=s.ramp(rd*.26+n*.46+g*.28,(.32,cols[0]),(.50,cols[1]),(.66,cols[2]));c=s.mix(jt*.50,c,'#7a5230');st=s.noise(s.vec(u*.9,z*.10,0.),.8,7,.65);c=s.mix(st.ss(.52,.72)*dirt,c,s.mix(1.,c,'#a07c5e','MULTIPLY'));s.set(Base_Color=c,Roughness=rough,Specular_IOR_Level=.25);s.bump(jt*-1.+g*.35+rd*.25,bump,.045);return s.done()
def ashm(name='ash',cols=HON):
    """for real modelled blocks: colour from the attribute rnd; 'wl' = height below which the stone is wet"""
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();x,y,z=s.xyz(p);r=s.attr('rnd');n=s.noise(p,.5,7,.6);g=s.noise(p,9,6,.65);k=s.noise(p,34,4,.6);wl=s.val('wl',-99.);c=s.ramp(r*.52+n*.26+g*.22,(.26,cols[0]),(.50,cols[1]),(.74,cols[2]));c=s.mix(k.ss(.58,.72)*.30,c,'#8a6238');w=(z+(n-.5)*.5).ss(wl+.06,wl-.05);c=s.mix(w,c,s.mix(1.,c,'#8a7a66','MULTIPLY'));s.set(Base_Color=c,Roughness=.88-w*.45,Specular_IOR_Level=.3);s.bump(g*.65+k*.35,.55,.02);return s.done()
def mud(name='mud0',cols=MUDC,seed=0):
    """mud plaster, hand smoothed, with rain streaks and a few brick courses showing through"""
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();u,w,tp,z=_uv(s,p);n=s.noise(p,.55,7,.6);g=s.noise(p,6,6,.62);st=s.noise(s.vec(u*1.6,z*.14,seed*3.1),1.1,7,.62);r=w/.12;row=r._('FLOOR');q=u/.32+(row*.5).fr();fq=q.fr();fr_=r.fr();e=((fq.min(1.-fq))*.32).min((fr_.min(1.-fr_))*.12);jt=e.ss(.016,.004);op=(n*.7+g*.3).ss(.575,.60)*(1.-tp);c=s.ramp(n*.40+g*.25+st*.35,(.36,cols[0]),(.50,cols[1]),(.63,cols[2]));c=s.mix(op*.55,c,'#b87b45');c=s.mix(op*jt*.7,c,'#6d4324');s.set(Base_Color=c,Roughness=.93,Specular_IOR_Level=.2);s.bump(g*.5+n+op*(-.5)+op*jt*-.8,.6,.035);return s.done()
def rockm(name='rockcut',cols=('#a9714c','#d2a07a','#eccdaa')):
    """living rock: pinkish limestone in beds, with pick marks"""
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();u,w,tp,z=_uv(s,p);n=s.noise(p,.45,8,.62);g=s.noise(p,7,6,.62);b=s.noise(s.vec(u*.12,z*2.6,n),1.5,7,.6);k=s.noise(s.vec(u*5.,z*1.3+u*.9,0.),2.2,4,.6);wl=s.val('wl',-99.);c=s.ramp(b*.45+n*.30+g*.25,(.36,cols[0]),(.50,cols[1]),(.62,cols[2]));w_=(z+(n-.5)*.5).ss(wl+.06,wl-.05);c=s.mix(w_,c,s.mix(1.,c,'#7d7264','MULTIPLY'));s.set(Base_Color=c,Roughness=.9-w_*.5,Specular_IOR_Level=.3);s.bump(k*.8+g*.5+b*.6,.8,.05);return s.done()
def wood(n='wood0',c='#6b4527'):return B.plain(n,c,.75,bump=.5,scale=14)
def reed():return B.plain('reed','#c79a55',.95,bump=1.,scale=30)
def terra(n='terra',c='#94482a'):return B.plain(n,c,.88,bump=.35,scale=22)
WAT=('#021f27','#08474e','#e9f4ea')
def tankwater(name='tank',scale=1.,rain=0.,deep=WAT[0],mid=WAT[1],sky_='#2f7f80',alpha=1.):
    """standing water: deep blue-green, small moving ripples; 'rain' 0..1 adds rings of falling drops, 't' moves it"""
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();x,y,z=s.xyz(p);t=s.val('t',0.);rn=s.val('rain',rain);a=s.noise(s.vec(x*scale+t*.35,y*scale*1.6,t*.5),.9,5,.6,.4);b=s.noise(s.vec(x*scale-t*.2,y*scale,t*.6),3.2,5,.62,.5);v=s.node('ShaderNodeTexVoronoi',feature='F1');s.nt.links.new(s.vec(x,y,0.),v.inputs['Vector']);v.inputs['Scale'].default_value=2.4;d=N(s.nt,v.outputs['Distance']);cr=s.node('ShaderNodeSeparateColor');s.nt.links.new(v.outputs['Color'],cr.inputs[0]);ph=(t*1.5+N(s.nt,cr.outputs[0])).fr();rg=((d-ph*.42).abs()).ss(.045,.0)*(1.-ph)*rn
    l=s.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.5;f=N(s.nt,l.outputs['Facing']);c=s.ramp(f*.75+a*.35,(.12,deep),(.62,mid),(1.,sky_));c=s.mix(rg*.55,c,WAT[2]);s.set(Base_Color=c,Roughness=.07+rn*.05,Specular_IOR_Level=.28)
    if alpha<1:s.set(Alpha=f*(1-alpha)+alpha)
    s.bump(a*.6+b*.35+rg*1.2,.5,.05);return s.done()
def flowmat(name='flow',scale=1.,foam=.5,cols=WAT,emit=0.,soft=.6,alpha=1.,solid=False,edge=0.):
    """running water on a ribbon: keyval 't' (metres run) and 'front' (how far it has come)"""
    if name in B._M:return B._M[name]
    s=Sh(name);u=s.attr('u');v=s.attr('v');t=s.val('t',0.);fr=s.val('front',1e5);tl=s.val('tail',-1e5);a=(u-t)*scale;p=s.vec(a,v*1.3*scale,t*.25);n1=s.noise(p,1.5,5,.6,.8);n2=s.noise(s.vec(a*.45,v*2.6*scale,t*.4),2.6,6,.65,1.);fm=(n2+v.abs()*.10).ss(.57,.70)*foam;c=s.ramp(n1,(.30,cols[0]),(.68,cols[1]));c=s.mix(fm,c,cols[2]);head=((fr-u).abs()/soft).ss(1.,.0)*.8;c=c if edge else s.mix(head,c,cols[2]);w=(n2-.5)*soft;s.set(Base_Color=c,Roughness=.09+fm*.4,Specular_IOR_Level=.4)
    if edge:s.set(Alpha=(u+w).lt(fr)*((1.-v.abs())*1.4+(n2-.5)*2.2-u/edge).gt(.22))
    elif not solid:s.set(Alpha=(u+w).lt(fr)*(u-w).gt(tl)*alpha)
    if emit:s.set(Emission_Color=c,Emission_Strength=emit)
    s.bump(n1+n2*.7,.5,.05/scale);return s.done()
def run(m,n,speed=1.6,f0=1):keyval(m,'t',[(f0,0),(f0+n,speed*n/24)])
# =====================================================================  land
def land(cx=0,cy=0,near=26,fine=.4,mid=True,deco=1.,seed=1,far=True,scrub=True):
    m=landmat();lv=[(cx-near,cx+near,cy-near,cy+near,fine)]
    if mid:lv.append((cx-170,cx+170,cy-170,cy+170,2.))
    lv.append((-1000,1000,-1000,1050,4.));lv.append((-9000,9000,-9000,9000,75.));out=[]
    for i,(a,b,c,d,st) in enumerate(lv):
        nx,ny=int((b-a)/st)+1,int((d-c)/st)+1;X,Y=np.meshgrid(np.linspace(a,b,nx),np.linspace(c,d,ny));Z=hz(X,Y)
        if i:
            q=lv[i-1];g=st*1.05;ins=(X>q[0]+g)&(X<q[1]-g)&(Y>q[2]+g)&(Y<q[3]-g);Z=np.where(ins,Z-(.16 if st<3 else 2.6 if st<10 else 30.),Z)
        out.append(fastmesh('land%d'%i,np.stack([X,Y,Z],-1).reshape(-1,3),gridf(nx,ny),m))
    if deco:
        r=random.Random(seed);st=B.stones(6,8,ston(),.5);bz=[inr]
        def ok(x,y,g=0):return all(not inr(x,y,q,BUND+3+g) for q in RES.values()) and h(x,y)>SALT+.8
        pt=[]
        for k in range(int(700*deco)):
            q=near*1.5*math.sqrt(r.random());a=r.uniform(0,TAU);x,y=cx+math.cos(a)*q,cy+math.sin(a)*q
            if ok(x,y):pt.append((x,y,h(x,y)))
        B.scatter(st,pt,'pebbles',.04,.26,seed);tf=drytufts(5,seed);pt=[]
        for k in range(int(300*deco)):
            q=near*1.3*math.sqrt(r.random());a=r.uniform(0,TAU);x,y=cx+math.cos(a)*q,cy+math.sin(a)*q
            if ok(x,y):pt.append((x,y,h(x,y)-.02))
        B.scatter(tf,pt,'grass',.5,1.1,seed+1)
    if scrub:
        r=random.Random(seed+3);pt=[];k=0
        X=np.array([r.uniform(-980,640) for _ in range(3000)]);Y=np.array([r.uniform(-520,1040) for _ in range(3000)]);o=(rdist(X,Y,(XA,XB,YA,YB))>14)&(isle(X,Y)>.75)&(np.minimum(sdist(X,Y,'N'),sdist(X,Y,'S'))>8);X,Y=X[o],Y[o];Z=hz(X,Y);pt=[(a,b,c-.05) for a,b,c in zip(X.tolist(),Y.tolist(),Z.tolist())];B.scatter(bushes(4,'#7f7a45'),pt[::2],'bushes',1.0,3.2,seed+6);B.scatter(acacia(3),pt[1::9],'acacia',.8,1.35,seed+7)
    return out
def ston():return B.ground('rubble',HON,.9,.6,.05)
def acacia(n=3,seed=4):
    """small flat-topped thorn trees"""
    r=random.Random(seed);out=[];bk=B.plain('acbark','#5b4030',.95,bump=.6,scale=9);lf=[B.plain('acleaf%d'%i,c,.8) for i,c in enumerate(('#6f7440','#8b8a4c','#55602f'))]
    for k in range(n):
        q=K();H_=r.uniform(3.2,4.6);tp=[]
        for i in range(5):
            a=r.uniform(0,TAU);e=V((math.cos(a)*H_*.45,math.sin(a)*H_*.45,H_*r.uniform(.80,.95)));m=V((e.x*.35,e.y*.35,H_*.5));q.add(B.tube((0,0,-.2),tuple(m),.10,.06,6),bk);q.add(B.tube(tuple(m),tuple(e),.06,.02,5),bk);tp.append(e)
        for i in range(420):
            t=r.choice(tp);p=V((t.x+r.gauss(0,.62),t.y+r.gauss(0,.62),t.z+r.gauss(0,.14)));u=V((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.4,.4))).normalized()*.27;w=V((-u.y,u.x,r.uniform(-.05,.05)))*.55;q.add(([tuple(p-u),tuple(p+w),tuple(p+u),tuple(p-w)],[(0,1,2,3)]),lf[i%3])
        out.append(B._hide(q.build('acacia%d'%k)))
    return out
def saltnear(cx,cy,R=16,step=.07,seed=3):
    """real raised salt ridges round a low camera"""
    n=int(2*R/step);X,Y=np.meshgrid(cx+np.linspace(-R,R,n),cy+np.linspace(-R,R,n));sc=.62;x=X*sc+.25*fb(X*.8,Y*.8,o=3,s=2);y=Y*sc+.25*fb(X*.8,Y*.8,o=3,s=5);i,j=np.floor(x),np.floor(y);d1=np.full(X.shape,9.);d2=np.full(X.shape,9.)
    for a in(-1,0,1):
        for b in(-1,0,1):q=_hash(i+a,j+b,i*0,seed);w=_hash(i+a,j+b,i*0,seed+9);d=np.hypot(i+a+q-x,j+b+w-y);d2=np.where(d<d1,d1,np.minimum(d2,d));d1=np.minimum(d1,d)
    e=d2-d1;rg=1-S(e,0,.16);w=np.maximum(np.abs(X-cx),np.abs(Y-cy))/R;Z=hz(X,Y)+(.055*rg**1.4*(.6+.5*fb(X*3,Y*3,o=3,s=7))+.012*fb(X*7,Y*7,o=3,s=8)+.02)*(1-S(w,.8,1.))-.03*S(w,.9,1.);return fastmesh('saltn',np.stack([X,Y,Z],-1).reshape(-1,3),gridf(n,n),landmat())
# =====================================================================  stone built block by block
def ashlar(p0,p1,z0,z1,bw=.85,bh=.32,dep=.34,seed=1,mat=None,skip=None,batter=0.,name='ash',rough=.03,top=True,gap=.012):
    """a wall face of single hand-dressed blocks from p0 to p1; the visible face looks to the right of the way p0->p1. z1 may be a function of u. skip(u,z) arrays -> True leaves blocks out"""
    p0,p1=np.array(p0[:2],float),np.array(p1[:2],float);L=np.linalg.norm(p1-p0);d=(p1-p0)/L;nr=np.array([d[1],-d[0]]);rg=np.random.default_rng(seed);U=[];Z=[];W=[];H_=[];zt=z1 if callable(z1) else (lambda u:np.full_like(u,z1));mx=float(np.max(zt(np.linspace(0,L,60))));z=z0;row=0
    while z<mx-.03:
        hh=bh*rg.uniform(.85,1.15);e=[0.];e[0]=-rg.uniform(0,bw*.8)
        while e[-1]<L:e.append(e[-1]+bw*rg.uniform(.6,1.4))
        e=np.clip(np.array(e),0,L);w=np.diff(e);k=w>.06;u=(e[1:]+e[:-1])[k]/2;w=w[k];U.append(u);W.append(w);Z.append(np.full(len(u),z));H_.append(np.full(len(u),hh));z+=hh;row+=1
    U,Z,W,H_=[np.concatenate(q) for q in(U,Z,W,H_)];t=zt(U);k=Z<t-.03;U,Z,W,H_,t=U[k],Z[k],W[k],H_[k],t[k];H_=np.minimum(H_,t-Z)
    if skip is not None:k=~skip(U,Z+H_/2);U,Z,W,H_=U[k],Z[k],W[k],H_[k]
    n=len(U);j=rg.uniform(-1,1,n)*rough;c=np.array([(-1,0,0),(1,0,0),(1,1,0),(-1,1,0),(-1,0,1),(1,0,1),(1,1,1),(-1,1,1)],float);u=U[:,None]+c[None,:,0]*(W[:,None]/2-gap)+rg.uniform(-1,1,(n,8))*rough*.45;o=j[:,None]-c[None,:,1]*dep+rg.uniform(-1,1,(n,8))*rough*.4;z=Z[:,None]+gap+c[None,:,2]*(H_[:,None]-gap*1.6)+rg.uniform(-1,1,(n,8))*rough*.3;o=o-(z-z0)*batter
    v=np.stack([p0[0]+d[0]*u+nr[0]*o,p0[1]+d[1]*u+nr[1]*o,z],-1).reshape(-1,3);q=np.array([(0,1,5,4),(1,2,6,5),(3,0,4,7),(4,5,6,7)]);f=(np.arange(n)[:,None,None]*8+q[None]).reshape(-1,4);return fastmesh(name,v,f,mat or ashm(),False,dict(rnd=np.repeat(rg.uniform(0,1,n),8)))
def backing(p0,p1,z0,z1,off=.30,mat=None):
    p0,p1=V((*p0[:2],0)),V((*p1[:2],0));d=(p1-p0).normalized();n=V((d.y,-d.x,0));a,b=p0-n*off,p1-n*off;return B.mesh('back',[(a.x,a.y,z0),(b.x,b.y,z0),(b.x,b.y,z1),(a.x,a.y,z1)],[(0,1,2,3)],mat or B.plain('mortar','#7d5230',.95))
def rbox(x,y,z,w,d,hh,seed=0,j=.012,mat=None,name='slab',rz=0.):
    """one dressed stone with worn edges"""
    o=B.mesh(name,*B.box(0,0,0,w,d,hh),mat or ashm());r=random.Random(seed)
    for p in o.data.vertices:p.co+=V((r.uniform(-j,j),r.uniform(-j,j),r.uniform(-j,j)))
    a=o.data.attributes.new('rnd','FLOAT','POINT');a.data.foreach_set('value',[r.random()]*len(o.data.vertices));m=o.modifiers.new('b','BEVEL');m.width=min(w,d,hh)*.10;m.segments=2;o.location=(x,y,z);o.rotation_euler=(0,0,rz);return o
def wetline(z,mats=('ash','rockcut','ashp')):
    for m in mats:
        if m in B._M:B._M[m].node_tree.nodes['wl'].outputs[0].default_value=z
# =====================================================================  walls of the city
def rampart(pts,H_,wt,wb,mat,name='wall',step=5.,para=.9,wob=0.,seed=1,z0=None,ragged=0.,col=None):
    """thick sloping wall along points on the ground: broad walk on top with a low parapet. H_ above the ground"""
    p=[]
    for a,b in zip(pts,pts[1:]):n=max(1,int(math.dist(a,b)/step));p+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
    p.append(tuple(pts[-1]));p=np.array(p,float);t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];sd=np.stack([t[:,1],-t[:,0]],1);g=fall(p[:,0],p[:,1]) if z0 is None else np.full(len(p),z0);top=g+H_
    if ragged:top=g+np.maximum(.25,H_*(1-ragged*(.5+.7*fb(p[:,0]*.09,p[:,1]*.09,o=4,s=seed))))
    a,b=wb/2,wt/2;pr=[(a,-2.5),(a,0),(b,1),(b,1.0001),(b-.55,1.0001),(b-.55,1),(-b,1),(-a,0),(-a,-2.5)];v=[]
    for i in range(len(p)):
        for s_,k in pr:
            zz=g[i]-2.5 if k<0 else g[i] if k==0 else top[i]+(para if k>1 else 0);w_=wob*fb(p[i,0]*.3+s_,p[i,1]*.3,o=3,s=seed) if wob else 0;v.append((p[i,0]+sd[i,0]*(s_+w_),p[i,1]+sd[i,1]*(s_+w_),zz))
    m=len(pr);f=gridf(m,len(p));o=fastmesh(name,v,f[:,::-1],mat,False,col=col)
    for e in(0,len(p)-1):q=v[e*m:(e+1)*m];B.mesh(name+'cap',q,[tuple(range(m)) if e else tuple(reversed(range(m)))],mat,col=col).parent=o
    return o
def tower(x,y,w,d,H_,mat,taper=.86,rz=0.,name='tower'):
    g=min(float(fall(x-w/2,y-d/2)),float(fall(x+w/2,y+d/2)));o=B.mesh(name,*B.box(0,0,0,w,d,H_+2.,taper),mat);o.location=(x,y,g-2.);o.rotation_euler=(0,0,rz);return o
CLOTHC=('#1c2a58','#7f2a22','#e9dfc8','#b57c34')
def jar(H_=.55,R=.21,mat=None,n=22):return B.lathe(0,0,[(R*.42,0),(R*.75,H_*.12),(R,H_*.42),(R*.93,H_*.64),(R*.55,H_*.83),(R*.48,H_*.89),(R*.62,H_),(R*.52,H_*1.0),(R*.40,H_*.88)],n)
def house(w=9.,d=8.,fl=1,seed=1,mt=0,court=False,hide=True,cloth=True,full_=True):
    """flat-roofed house: stone footing, mud plaster, parapet, roof beams, stairs to the roof, jars, a reed shade, cloth drying. Front to -y"""
    r=random.Random(seed);k=K();m=mud('mud%d'%mt,(MUDC,('#b5763f','#dda763','#f1cf96'),('#8d5429','#b97a3f','#d8a462'))[mt],mt);st=masonry();wd=wood();dk=B.plain('dark','#24140d',.95);rf=B.plain('roofm','#c99c66',.95,bump=.5,scale=3);H_=3.1*fl+r.uniform(0,.3);t=.985
    k.add(B.box(0,0,-1.6,w+.24,d+.24,2.3),st);k.add(B.box(0,0,.7,w,d,H_-.7,t),m);W,D=w*t,d*t
    for x,y,a,b in((0,-D/2+.16,W,.32),(0,D/2-.16,W,.32),(-W/2+.16,0,.32,D-.6),(W/2-.16,0,.32,D-.6)):k.add(B.box(x,y,H_,a,b,.62+.05*r.random()),m)
    k.add(B.box(0,0,H_-.02,W-.5,D-.5,.06),rf);nb=int(w/.95)
    for i in range(nb):
        x=-w/2+.6+i*(w-1.2)/max(1,nb-1);k.add(B.tube((x,-d/2-.32,H_-.34),(x,-d/2+.3,H_-.34),.075,n=7),wd);k.add(B.tube((x,d/2+.32,H_-.34),(x,d/2-.3,H_-.34),.075,n=7),wd)
    dx=r.choice((-1,1))*w*r.uniform(.08,.24);k.add(B.box(dx,-d/2-.01,.0,1.12,.14,2.05),dk)
    for s_ in(-1,1):k.add(B.box(dx+s_*.62,-d/2-.05,-.05,.14,.22,2.15),wd)
    k.add(B.box(dx,-d/2-.05,2.05,1.7,.26,.17),wd);k.add(B.box(dx,-d/2-.45,-.9,1.7,.8,.98),st)
    for f in range(fl):
        for x in(-w*.34,w*.34) if f==0 else(-w*.30,w*.02,w*.32):
            if f==0 and abs(x-dx)<1.3:continue
            z=f*3.1+1.75;k.add(B.box(x,-d/2-.0,z,.74,.12,.62),dk);k.add(B.box(x,-d/2-.05,z+.62,1.05,.20,.11),wd)
            for q in range(3):k.add(B.box(x-.2+q*.2,-d/2-.05,z,.05,.05,.62),wd)
        for y in(-d*.2,d*.24):
            for s_ in(-1,1):k.add(B.box(s_*w/2,y,f*3.1+1.8,.12,.62,.52),dk);k.add(B.box(s_*(w/2+.02),y,f*3.1+2.32,.18,.92,.10),wd)
    k.add(B.box(-w*.30,-d/2-.28,H_-.05,.24,.62,.13),terra())                # terracotta spout
    if full_:
        n=11;sx=w/2+.55                                                      # stairs up the side
        for i in range(n):k.add(B.box(sx,-d*.38+i*.42,-1.,1.0,.44,1.+(i+1)*(3.1/n)),m)
        q=r.random()
        if q<.45 or fl==1 and q<.6:
            a,b=w*.42,d*.42;x0,y0=-w*.18,d*.14
            for i in(-1,1):
                for j in(-1,1):k.add(B.tube((x0+i*a/2,y0+j*b/2,H_),(x0+i*a/2,y0+j*b/2,H_+2.1),.06,n=6),wd)
            k.add(B.box(x0,y0,H_+2.1,a+.7,b+.7,.14),reed())
        elif q<.85:a,b=w*.40,d*.46;k.add(B.box(w*.2,d*.14,H_,a,b,2.5,.98),m);k.add(B.box(w*.2,d*.14,H_+2.5,a+.35,b+.35,.18),wd);k.add(B.box(w*.2,d*.14-b/2-.01,H_+.05,.95,.1,1.8),dk)
        for i in range(r.randint(1,4)):
            v,f=jar(r.uniform(.45,.7),r.uniform(.18,.28),n=12);x,y=r.uniform(-w*.4,w*.4),-d*.36+r.uniform(-.2,.2);k.add(([(a+x,b+y,c+H_+.04) for a,b,c in v],f),terra())
        if cloth and r.random()<.75:
            x=-w*.34;c=B.plain('cl%d'%(q0:=r.randrange(4)),CLOTHC[q0],.9);L=r.uniform(1.5,2.6);v=[];f=[]
            for i in range(9):
                for j in range(4):v.append((x+i*L/8,-d/2-.03-.05*math.sin(i*2.1+j)-(.03 if j else -.12),H_+.70-j*.42))
            f=[(i*4+j,(i+1)*4+j,(i+1)*4+j+1,i*4+j+1) for i in range(8) for j in range(3)];k.add((v,f),c)
    o=k.build('house%d'%seed);return B._hide(o) if hide else o
def ruin(w=9.,d=8.,seed=1):
    """the same house today: footings and broken stubs of wall"""
    r=random.Random(seed+50);st=masonry('stoneold',('#a87a4e','#c99c6a','#e2c194'),.55,.22,.05);k=K();rm=((-w/2,-d/2,w/2,-d/2),(w/2,-d/2,w/2,d/2),(w/2,d/2,-w/2,d/2),(-w/2,d/2,-w/2,-d/2),(-w*.05,-d/2,-w*.05,d*.1),(-w/2,d*.1,w/2,d*.1))
    for x0,y0,x1,y1 in rm:
        L=math.hypot(x1-x0,y1-y0);n=max(2,int(L/.9));hh=r.uniform(.4,.9)
        for i in range(n):
            hh=max(.12,min(1.5,hh+r.uniform(-.28,.28)));a,b=(i+.5)/n,L/n+.02;x,y=x0+(x1-x0)*a,y0+(y1-y0)*a
            if r.random()<.12:continue
            k.add(B.box(x,y,-1.5,b if y0==y1 else .55,.55 if y0==y1 else b,1.5+hh),st)
    for i in range(16):
        s_=r.uniform(.16,.4);k.add(B.box(r.uniform(-w*.55,w*.55),r.uniform(-d*.55,d*.55),-.12,s_*1.4,s_,s_*.8+.1),st)
    return B._hide(k.build('ruin%d'%seed))
PROTO=[(9,8,1,0),(11,9,1,1),(8,7.5,2,2),(12,10,1,2),(9.5,8.5,2,0),(7.5,7,1,1),(10.5,8,2,1),(13,9,1,0)]
def protos(live=True):return [(house(w,d,fl,i+1,mt) if live else ruin(w,d,i+1),w,d) for i,(w,d,fl,mt) in enumerate(PROTO)]
def grp(name):
    o=bpy.data.objects.get(name)
    if not o:o=B.link(bpy.data.objects.new(name,None))
    return o
def place(pr,x,y,a,par=None,dz=0.):
    o=bpy.data.objects.new('hs',pr[0].data);w,d=pr[1],pr[2];c,s=abs(math.cos(a)),abs(math.sin(a));ex,ey=(w*c+d*s)/2,(w*s+d*c)/2;z=min(h(x-ex,y-ey),h(x+ex,y+ey),h(x-ex,y+ey),h(x+ex,y-ey));o.location=(x,y,z+.45+dz);o.rotation_euler=(0,0,a);B.col('houses').objects.link(o)
    if par:o.parent=par
    return o
def quarter(pr,r,rect,par,lanes=(4.5,3.2),street=None,keep=None,seed=1,dens=1.):
    """rows of houses back to back with lanes between"""
    x0,x1,y0,y1=rect;y=y0+7;row=0;n=0
    while y<y1-5:
        x=x0+6
        while x<x1-6:
            p=r.choice(pr);w=p[1];cx=x+w/2
            if street and abs(cx-street)<w/2+3.6:x=street+3.7 if cx<=street+w/2+3.6 else x+1;x=max(x,street+3.7);cx=x+w/2
            if cx+w/2>x1-5:break
            if (keep is None or keep(cx,y)) and not any(cx+w/2>c[0] and cx-w/2<c[1] and y+5>c[2] and y-5<c[3] for c in CLEAR) and r.random()<dens:place(p,cx,y,0 if row%2==0 else math.pi,par);n+=1
            x+=w+(1.4 if r.random()<.72 else 4.4)
        y+=9.6 if row%2==0 else 13.6;row+=1
    return n
CLEAR=[]                                       # rectangles (x0,x1,y0,y1) a shot needs free of houses
def city(live=True,walls=True,dens=1.,castle=True,sfx=''):
    """the whole walled city on its slope. live=False: the excavated ruin of today"""
    r=random.Random(5);pr=protos(live);st=masonry('citywall',HON,1.1,.42,.05) if live else masonry('stoneold',('#a87a4e','#c99c6a','#e2c194'),.55,.22,.05);rg=0. if live else 1.;q=1. if live else .42;G={k:grp('g'+k+sfx) for k in('castle','middle','lower','outer')}
    n=quarter(pr,r,(MID[0],MID[1],MID[2],GRD[2]-3),G['middle'],street=STREET,dens=dens);n+=quarter(pr,r,(LOWT[0],LOWT[1],LOWT[2],LOWT[3]),G['lower'],street=-226.,dens=.88*dens);big=[p for p in pr if p[1]>9]
    if castle is True:n+=quarter(big,r,(CAS[0]+6,CAS[1]-6,CAS[2]+5,CAS[3]-4),G['castle'],street=8.);n+=quarter(pr,r,(BAI[0]+5,BAI[1]-5,BAI[2]+5,BAI[3]-4),G['castle'],street=150.)
    print('HOUSES',n)
    if not walls:return G
    def ring_(rc,H_,wt,wb,par,gates=(),tw=38,lt=.62,**k):
        x0,x1,y0,y1=rc;c=[(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0)]
        for i in range(4):
            a,b=c[i],c[i+1];L=math.dist(a,b);cut=sorted(u for s_,u in gates if s_==i);u0=0.;d=((b[0]-a[0])/L,(b[1]-a[1])/L);P=lambda u:(a[0]+d[0]*u,a[1]+d[1]*u)
            for u in cut+[None]:
                e=L if u is None else u-2.6
                rampart([P(u0),P(e)],H_*q,wt,wb,st,ragged=rg,seed=i+3,**k).parent=par
                if u is not None:
                    for s_ in(-1,1):
                        o=tower(*P(u+s_*6.2),7.2 if d[0] else wb+2.2,wb+2.2 if d[0] else 7.2,(H_+2.2)*q,st);o.parent=par
                    if live:
                        x,y=P(u);z=float(fall(x,y));o=B.mesh('lintel',*B.box(x,y,z+H_*lt,6.4 if d[0] else wt+1,wt+1 if d[0] else 6.4,.5),wood());o.parent=par;o=B.mesh('lintelw',*B.box(x,y,z+H_*lt+.5,6.4 if d[0] else wt+.4,wt+.4 if d[0] else 6.4,H_*(1-lt)+.4),st);o.parent=par
                    u0=u+2.6
            if tw:
                m=int(L/tw)
                for j in range(m+1):
                    u=j*L/m
                    if all(abs(u-g)>14 for g in cut):o=tower(*P(u),wb*1.5,wb*1.5,(H_+.8)*q,st,.88);o.parent=par
    ring_((XA,XB,YA,YB),8.5,5.2,9.,G['outer'],[(0,400.),(1,330.),(3,300.)],52);ring_(MID,6.2,3.4,5.6,G['middle'],[(0,STREET-MID[0]),(2,MID[1]-STREET)],0);ring_(LOWT,4.6,2.6,4.,G['lower'],[(0,109.),(1,150.)],0)
    if castle:ring_(CAS,16.6,5.,11.1,G['castle'],[(0,70.)],34,.78);live and [setattr(B.mesh('rampw',*B.box(8+s*3.9,69,float(fall(8,69))-1.5,1.0,33,3.),st),'parent',G['castle']) for s in(-1,1)];ring_(BAI,11.6,4.,7.,G['castle'],[(0,58.)],40)
    return G
# =====================================================================  reservoirs
def notch(a,b):
    """where the water leaves tank a for tank b: (side of a, start xy, end xy)"""
    A,Bb=RES[a],RES[b]
    if Bb[0]>=A[1]-1:y=max(A[2],Bb[2])*.5+min(A[3],Bb[3])*.5;return 'x+',(A[1],y),(Bb[0],y)
    if Bb[3]<=A[2]+1:x=max(A[0],Bb[0])*.5+min(A[1],Bb[1])*.5;return 'y-',(x,A[2]),(x,Bb[3])
    return 'y+',((A[0]+A[1])/2,A[3]),((A[0]+A[1])/2,Bb[2])
def tank(k,mat=None,level=1.,n=100,open_=(),wmat=None,water=True):
    """reservoir with a broad flat bank and stepped stone sides. Returns the water sheet: levels are 0 empty .. 1 brim"""
    x0,x1,y0,y1,dp=RES[k];R=rim(k);m=mat or masonry('tankst',PNK if k in('S4',) else HON,.9,.34,.05);L=[]
    lp=lambda o,z:[(x0-o,y0-o,z),(x1+o,y0-o,z),(x1+o,y1+o,z),(x0-o,y1+o,z)]
    out=1.5;b=BUND if k!='S4' else 3.5
    loops=[lp(-1.9,R-dp),lp(-1.7,R-dp*.62),lp(-.95,R-dp*.62),lp(-.8,R-dp*.30),lp(-.12,R-dp*.30),lp(0,R),lp(b,R+.02),lp(b+1.6,R-1.3),lp(b+3.4,R-3.4)] if k!='S4' else [lp(-.1,R-dp),lp(0,R),lp(b,R+.02),lp(b+1.,R-1.2),lp(b+2.,R-3.)]
    v=[p for l in loops for p in l];f=[(i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j) for i in range(len(loops)-1) for j in range(4)];o=B.mesh('res'+k,v,f,m);bk=B.plain('banktop','#d3a468',.95,bump=.7,scale=1.2);o.data.materials.append(bk);nq=(6 if k!='S4' else 2)-1
    for i,pg in enumerate(o.data.polygons):
        if i//4>=nq:pg.material_index=1
    fl=B.mesh('floor'+k,lp(-1.9 if k!='S4' else -.1,R-dp+.01),[(0,1,2,3)],B.ground('siltf',('#9c7a55','#c2a077','#d9bd94'),.35,.7,.08))
    if not water:return None
    w=B.mesh('w'+k,lp(-.02 if k!='S4' else 0,0.),[(0,1,2,3)],wmat or tankwater('tank'));w['r']=R;w['d']=dp;setlevel(w,level);return w
def setlevel(w,k,f=None):
    """water level as a share of the depth; the sheet shrinks a little with the stepped sides"""
    w.location.z=w['r']-w['d']+.02+k*(w['d']-.42);w.hide_render=False
    if f is not None:w.keyframe_insert('location',frame=int(f))
def levels(w,ks):
    for f,k in ks:setlevel(w,k,f)
    linear(w)
def spill(a,b,n,ks=None,speed=5.,w=2.6,mat=None,drop=.75):
    """water crossing the bank from tank a to tank b in an open stone channel, then falling down the side. ks=[(frame, share 0..1)]"""
    sd,p,q=notch(a,b);za,zb=rim(a)-.02,rim(b)-.02;P,Q=V((*p,0)),V((*q,0));d=(Q-P).normalized();dp=RES[b][4];s=[P-d*1.2+V((0,0,za-.35)),P-d*.2+V((0,0,za+.05)),P.lerp(Q,.5)+V((0,0,max(za,zb)*.5+min(za,zb)*.5+.06 if za>zb else za+.06)),Q-d*.4+V((0,0,min(za,zb)+.05)),Q+d*.25+V((0,0,min(za,zb)-.35)),Q+d*.6+V((0,0,min(za,zb)-dp*drop))]
    if za<=zb:s[2].z=za+.08;s[3].z=zb+.08
    pts=smooth(s,8);m=mat or (flowmat('sp%s%s'%(a,b),scale=.7,foam=.95,emit=.12) if ks else flowmat('spall',scale=.7,foam=.95,emit=.12,solid=True));o=ribbon('spill',pts,w,m,.03,5);o.visible_shadow=False;run(m,n,speed);L=o['len']
    if ks:keyval(m,'front',[(f,-1+k*(L+2)) for f,k in ks])
    k=K();st=masonry('tankst')
    an=math.atan2(d.y,d.x);M=P.lerp(Q,.5)
    for s_ in(-1,1):
        e=V((-d.y,d.x,0))*s_*(w/2+.25)
        for a_,b_,z_ in((P,M,za),(M,Q,zb)):c=(a_+b_)/2+e;k.add(B.xf(B.box(0,0,0,(b_-a_).length,.42,1.4),(c.x,c.y,z_-1.18),an),st)
    k.build('kerb');return o,m,L
def dam(k,x,L=46,H_=3.2,w=9.,mat=None,face=False,name='dam'):
    """low plain bank of earth and rubble across a stream at x. open_ = width of the gap still left in the middle"""
    p=stream(k);i=int(np.argmin(abs(p[:,0]-x)));c=p[i];t=p[min(i+2,len(p)-1)]-p[i-2];t/=np.linalg.norm(t);nr=np.array([-t[1],t[0]]);nu,nv=160,26;u=np.linspace(-L/2,L/2,nu);v=np.linspace(-1,1,nv);U,Vv=np.meshgrid(u,v);X=c[0]+nr[0]*U+t[0]*Vv*w;Y=c[1]+nr[1]*U+t[1]*Vv*w;zt=float(np.mean(fall(*c)))+H_-1.6
    Z=zt-np.maximum(np.abs(Vv)-.28,0)*w*.62+.16*fb(X*1.1,Y*1.1,o=4,s=4)+.08*fb(X*4,Y*4,o=3,s=6);Z=np.where(face&(Vv*w>2.35),Z-6.,Z);o=fastmesh(name,np.stack([X,Y,Z],-1).reshape(-1,3),gridf(nu,nv)[:,::-1],mat or B.ground('damearth',('#8a5c36','#b98650','#d9ad74'),.7,1.,.12));return o,V((c[0],c[1],zt)),V((t[0],t[1],0)),V((nr[0],nr[1],0))
def flood(k,n,w=9.,speed=5.,x0=-1500,x1=1000,ks=None,name='flood',mat=None,lift=1.25,scale=.35,foam=.8):
    """water in a stream bed; ks=[(frame,x of the front)]"""
    p=stream(k);p=p[(p[:,0]>=x0)&(p[:,0]<=x1)];q=np.array([p[0]]+[p[i] for i in range(1,len(p))]);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];u=np.linspace(0,d[-1],max(8,int(d[-1]/4)));X=np.interp(u,d,q[:,0]);Y=np.interp(u,d,q[:,1]);z=hz(X,Y);z=np.minimum.accumulate(np.convolve(np.pad(z,4,'edge'),np.ones(9)/9,'valid'));pts=[V(a) for a in zip(X,Y,z)];m=mat or flowmat(name,scale=scale,foam=foam,soft=6.);o=ribbon(name,pts,w,m,lift,7);o.visible_shadow=False;run(m,n,speed)
    if ks:keyval(m,'front',[(f,float(np.interp(x,X,u)) if x>x0 else -9.) for f,x in ks])
    return o,m
def waters(n,lv=None,rain=0.,names=ORDER,detail=()):
    """all reservoirs; lv = level or {name: level or keys}. returns the sheets"""
    m=tankwater('tank',.35,rain);run(m,n,1.);out={}
    for k in names:
        if k in detail:continue
        q=lv.get(k,1.) if isinstance(lv,dict) else (1. if lv is None else lv);w=tank(k,level=q if not isinstance(q,(list,tuple)) else 0.)
        if isinstance(q,(list,tuple)):levels(w,q)
        elif q<=0:w.hide_render=True
        out[k]=w
    return out
# =====================================================================  people in wrapped cotton (people.py is not changed, only wrapped)
import people as H
if not hasattr(H,'person0'):H.person0=H.person;H.dress0=H.dress;H.bun0=H.bun
from people import np as _np,A3,Op,cap as Cp,ell,Part,CLOTH,LEATHER,HAIR,EYE,shell,cloth as _cl,torso,legcloth,dhotiW,skirt,skirtW,sash as _sash,ring,sph,rgb,mix,ss,tubes,necklace,bangles,diag,backfall,tail as _tail
_VER=8;SHELL='#f3e9d6';CARN='#93351f'
def dress_h(s,L,body,ops,lod):
    """one length of cotton wrapped at the waist, held by a twisted band; a shawl over the left shoulder; shell bangles, stone beads, a band round the hair. Nothing is sewn."""
    out=[];hide=[];b=s.b;sd=L['seed']*1.7;to=torso(s);wc,ec=rgb(L['wrap']),rgb(L['edge'])
    def add(o,lo,hi,colf,Wf,hh,cut=True):
        v,q=_cl(o,lo,hi,hh,lod);c=colf(v) if callable(colf) else np.tile(rgb(colf),(len(v),1));out.append(Part(v,q,CLOTH,c.astype(np.float32),Wf(v,q)))
        if cut:hide.append(o)
    tW=lambda v,q:s.weights(v,q,it=8,soft=.02,only=('hips','spine','chest','clav','neck','uparm'))
    if s.fem<.5:
        hem=L.get('hem',.36);o,lo,hi=legcloth(s,hem,.096,.088,.9,sd);add(o,lo,hi,lambda v:mix(np.tile(wc,(len(v),1)),ec,((v[:,2]<hem+.030)&(v[:,2]>hem+.008))*1.),lambda v,q:dhotiW(s,v,q),.0066)
    else:
        hem=L.get('hem',.13);o,lo,hi=skirt(s,hem,.185,.9,sd,.6);add(o,lo,hi,lambda v:mix(np.tile(wc,(len(v),1)),ec,((v[:,2]<hem+.055)&(v[:,2]>hem+.012))*1.),lambda v,q:skirtW(s,v),.0068)
        up=lambda X,Y,Z:Z-(1.352+.010*np.sin(X*22+sd));o=shell(to,.0135,[lambda X,Y,Z:.955-Z,up,lambda X,Y,Z:np.abs(X)-.1675],lambda X,Y,Z:-.0040*np.sin((Z+.18*X)*2*np.pi/.030+1.2*np.sin(X*18+sd))-.0016*np.sin(Z*95),.006);add(o,A3(-.24,-.22,.93),A3(.24,.22,1.39),lambda v:mix(np.tile(wc,(len(v),1)),ec,(v[:,2]>1.330)*1.),tW,.0052)
    o,lo,hi=_sash(s,.998,.026,.031,sd);add(o,lo,hi,L['band'],lambda v,q:s.weights(v,q,it=8,soft=.03,only=('hips','spine')),.0048)
    if s.fem<.5:
        T_=_tail(s,rgb(L['band']),seed=sd,L=.24,w=.024);out.append(T_)
    if L.get('shawl'):
        sc=rgb(L['shawl']);se=rgb(L.get('shawl2') or L['shawl']);w=.074 if s.fem<.5 else .070;q=lambda v:v[:,0]*math.cos(.61)-(v[:,2]-1.232)*math.sin(.61);o=diag(s,to,(0,1.232),.61,w,.020,sd,.025);add(o,A3(-.27,-.24,.90),A3(.27,.24,1.50),lambda v:mix(np.tile(sc,(len(v),1)),se,ss(np.abs(q(v)),w-.020,w-.013)),tW,.0050);o=backfall(s,to,.112,.066,.93,1.43,.026);add(o,A3(-.27,-.24,.90),A3(.27,.24,1.50),lambda v:mix(np.tile(sc,(len(v),1)),se,ss(np.abs(v[:,0]-.112),.046,.053)),tW,.0050)
    cr,sh=rgb(CARN),rgb(SHELL)
    out+=necklace(s,ops,1.318,1.440,.082,.0060,42,body,col=cr if L['seed']%2 else rgb('#2f6f78'),mat=EYE,lift=.006 if L.get('shawl') or s.fem>.5 else .001)
    if L.get('beads2'):out+=necklace(s,ops,1.262,1.436,.088,.0050,56,body,col=sh,mat=EYE,lift=.017)
    if not L.get('nobangle'):
        out+=bangles(s,'wrist',.0275*b if s.fem<.5 else .0262,.0040,L.get('nb',2 if s.fem<.5 else 6),.0095,mat=EYE,col=sh,lod=lod)
        if s.fem>.5:out+=bangles(s,'arm',.0385,.0046,3,.012,mat=EYE,col=sh,lod=lod)
    n=40 if not lod else 16;a=np.arange(n)*TAU/n;e=.017 if s.fem<.5 else .012;C=np.stack([np.cos(a)*(.0885+e),.017+np.sin(a)*(.1035+e),1.683-np.sin(a)*.018],1);C,gn=H.onskin(H.headops(s,L)[1:4],C,e+.0035,8);v,f=tubes(C[None],.0105,8,closed=True,up=gn[None],flat=.36);out.append(Part(v,f,CLOTH,np.tile(rgb(L['hband']),(len(v),1)),s.one(len(v),'head')))
    if s.fem<.5 and L.get('knot',1):v,f=sph((0,.128,1.602),(.034,.030,.034),18,12);d=v-np.array((0,.128,1.602));v=v+d*(.06*np.sin(d[:,2]*240+d[:,0]*120))[:,None];out.append(Part(v,f,HAIR,rgb(L['hair']),s.one(len(v),'head')))
    return out,hide
H.dress=lambda kind,s,L,body,ops,lod:dress_h(s,L,body,ops,lod) if L.get('outfit')=='harappa' else H.dress0(kind,s,L,body,ops,lod)
H.bun=lambda s,L,flowers=True:H.bun0(s,L,flowers and L.get('outfit')!='harappa')
IND,MAD,RAW_,OCR,BRN,SKY_='#1d2b5c','#7f2a22','#e9dec6','#b57a34','#6d4329','#6f8fb4'
SKN=('#95623f','#83513a','#a26d48','#774733')
_m=dict(outfit='harappa',turban=None,moustache='thin',stubble=.2);_w=dict(outfit='harappa')
LOOKS=dict(
 man1=('worker',dict(_m,wrap=RAW_,edge=IND,band=MAD,hband=RAW_,skin=SKN[0],beard=None,nb=2)),
 man2=('worker',dict(_m,wrap=OCR,edge=RAW_,band=IND,hband=MAD,skin=SKN[1],beard='full',shawl=IND,shawl2=RAW_)),
 man3=('worker',dict(_m,wrap=IND,edge=RAW_,band=OCR,hband=RAW_,skin=SKN[2],beard=None,moustache='big')),
 man4=('worker',dict(_m,wrap=RAW_,edge=MAD,band=BRN,hband=IND,skin=SKN[3],beard='full',build=1.05)),
 man5=('worker',dict(_m,wrap=MAD,edge=RAW_,band=RAW_,hband=RAW_,skin=SKN[0],beard=None,shawl=RAW_,shawl2=IND)),
 old=('worker',dict(_m,wrap=RAW_,edge=BRN,band=BRN,hband=RAW_,skin=SKN[2],hair='#cdc6ba',beardc='#e0dace',browc='#bdb6aa',beard='full',moustache='big',stubble=.05,shawl=MAD,shawl2=OCR,height=.97,open=.85)),
 wom1=('villager_woman',dict(_w,wrap=MAD,edge=RAW_,band=OCR,hband=RAW_,skin=SKN[2],shawl=RAW_,shawl2=IND,beads2=1,height=.96)),
 wom2=('villager_woman',dict(_w,wrap=IND,edge=OCR,band=MAD,hband=MAD,skin=SKN[0],shawl=OCR,shawl2=RAW_,height=.94)),
 wom3=('villager_woman',dict(_w,wrap=RAW_,edge=MAD,band=IND,hband=IND,skin=SKN[1],shawl=MAD,shawl2=RAW_,beads2=1,height=.95)),
 wom4=('villager_woman',dict(_w,wrap=OCR,edge=IND,band=RAW_,hband=RAW_,skin=SKN[3],shawl=IND,shawl2=OCR,height=.93)),
 girl=('villager_woman',dict(_w,wrap=OCR,edge=MAD,band=IND,hband=MAD,skin=SKN[2],shawl=IND,shawl2=RAW_,height=.74,hs=1.36,build=.92,nb=3,hem=.18)),
 boy=('worker',dict(_m,wrap=RAW_,edge=IND,band=MAD,hband=IND,skin=SKN[0],beard=None,moustache=None,stubble=0,height=.68,hs=1.40,build=.93,nb=1)))
SEED=dict(man1=1,man2=2,man3=3,man4=4,man5=5,old=6,wom1=1,wom2=2,wom3=3,wom4=4,girl=7,boy=7)
def body(kind,seed=0,**k):a,l=LOOKS[kind];L={**l,**k};L['ver']=_VER;return H.person0(a,seed,**L)
H.person=lambda kind='worker',seed=0,lod=0,col=None,cache=True,**look:body(kind,seed%2,lod=lod,col=col,cache=cache,**look) if kind in LOOKS else H.person0(kind,seed,lod,col,cache,**look)
FOLK=('man1','wom1','man2','wom2','man3','wom3','man5','wom4','man4');MEN=('man1','man2','man3','man4','man5')
def bronze():
    """people.py asks for steel tools and grey stone: here they are bronze and honey stone"""
    B.plain('p_steel','#a8703a',.42,.85,bump=.2,scale=30);B._M['cutstone']=B.ground('loadst',HON,1.4,.6,.03)
def folk(kind,loc,rz=0,seed=None,anim=None,f=(1,100),fn=None,kw={},**look):
    """rz 0 looks at the camera (-y), + turns to the picture's right"""
    p=body(kind,SEED[kind] if seed is None else seed,**look) if kind in LOOKS else H.person0(kind,seed or 0,**look);p.root.location=loc;p.root.rotation_euler=(0,0,math.radians(rz));r=None
    if anim:r=getattr(H,anim)(p,f[0],f[1],**kw)
    if fn:act(p,f[0],f[1],fn)
    p.hits=r;return p
# ---------------------------------------------------------------------  extra actions, built on the poses of people.py
def act(P,f0,f1,fn,amt=.6,eyes=0.):
    """fn(p,i,n,T) changes an idle pose; p.arm / p.look take points in the person's own space (metres before scaling)"""
    n=f1-f0+1;bl=H._blinks(P,n,4);ps=[]
    for i in range(n):p=H._idle(P,i,n,amt,False);p.face(bl[i],0,eyes);fn(p,i,n,TAU*i/max(1,n-1));ps.append(p)
    H._show(P,f0,());H._apply(P,f0,ps)
def lean(p,deg,drop=0.,back=0.):
    p.loc=p.J['hips']+V((0,back,-drop));p.set('hips',H.Rx(deg*.42));p.set('spine',H.Rx(deg*.32));p.set('chest',H.Rx(deg*.26));p.feet(.02)
def reach(p,S_,t,thumb=(0,0,1),fing=(0,-1,0),curl=.7,pole=None):
    """hand S_ closes round the point t; the thumb side points along `thumb`"""
    Q=p.handq(S_,V(thumb),V(fing));p.arm(S_,p.gripwr(S_,V(t),Q),Q,pole);p.curl(S_,curl,thumb=curl*.8)
Rx,Ry,Rz,S01=H.Rx,H.Ry,H.Rz,H.S01
def lookat(P,t,amt=1.):w=H._loc(P,t,1);return lambda p,i:p.look(w,amt*S01(i/10))
def local(X,Y,Z,rz,hh=1.):
    """world point -> the space of a person standing at X,Y,Z turned by rz degrees, scaled hh"""
    a=math.radians(rz);c,s=math.cos(a),math.sin(a);return lambda w:V((((w[0]-X)*c+(w[1]-Y)*s)/hh,(-(w[0]-X)*s+(w[1]-Y)*c)/hh,(w[2]-Z)/hh))
def kneel(p,lean_,hz_=.285,hy=.13):
    """turns pose p into a kneeling one, face kept"""
    q=H._kneel(p.P,lean_,hz=hz_,hy=hy);p.loc=q.loc;bl={k:v for k,v in p.q.items() if k[:3] in('lid','eye','bro','jaw')};p.q=q.q;p.q.update(bl)
def squat(p,lean_=18,z=.36,fw=-.02,w=.13):
    """squatting on both feet"""
    p.loc=V((0,.16+fw,z));p.set('hips',Rx(lean_*.35));p.set('spine',Rx(lean_*.35));p.set('chest',Rx(lean_*.3))
    for S_,x in H.SD:a=p.J['foot'+S_];p.leg(S_,V((x*w,a.y-.10,a.z)),Rz(16*x),V((x*.45,-1,.25)))
def both(p,L_,R_,curl=.6,thumb=(0,0,1),fing=(0,-1,0)):reach(p,'L',L_,thumb,(-abs(fing[0]) if fing[0] else 0,fing[1],fing[2]),curl);reach(p,'R',R_,thumb,(abs(fing[0]) if fing[0] else 0,fing[1],fing[2]),curl)
def hold(p,c,r,dz=0.,curl=.35,tilt=0.):
    """both hands round a pot: centre c, radius r (person space)"""
    for S_,x in H.SD:Q=p.handq(S_,V((-x*.25,-.25,1)),V((-x*.55,-1.,.0)));g=V((c[0]+x*r,c[1]+.02,c[2]+dz));p.arm(S_,p.gripwr(S_,g,Q),Q,V((x*.8,.5,-.5)));p.curl(S_,curl,thumb=.1,spread=2)
# =====================================================================  rain
def rain(cx,cy,z0,R=9.,eye=None,n=100,count=5200,hh=11.,speed=9.5,size=.0030,L_=.34,wind=(-.9,.3),ks=None,seed=2,alpha=.5,col='#e9eef6'):
    """streaks falling through a box round the camera's subject; ks=[(frame,0..1)] opens it by letting the curtain come down"""
    s=B._M.get('rainm')
    if not s:q=Sh('rainm');q.set(Base_Color=col,Emission_Color=col,Emission_Strength=.45,Roughness=.3);s=q.done()
    rg=np.random.default_rng(seed);T=hh+speed*n/24+1;m=int(count*T/hh);P=np.stack([cx+rg.uniform(-R,R,m),cy+rg.uniform(-R,R,m),rg.uniform(0,T,m)],1);
    if eye:P=P[np.min([np.hypot(P[:,0]-a,P[:,1]-b) for a,b in eye[0]],0)>eye[1]];m=len(P)
    d=np.array([wind[0],wind[1],-speed]);d/=np.linalg.norm(d);l=L_*rg.uniform(.6,1.3,m);w=size*rg.uniform(.6,1.3,m);A=P;E_=P-d*l[:,None];c=np.array([[1,0,0],[-.5,.87,0],[-.5,-.87,0]])
    v=np.concatenate([A[:,None]+c[None]*w[:,None,None],E_[:,None]+c[None]*w[:,None,None]*.35],1).reshape(-1,3);f=(np.arange(m)[:,None,None]*6+np.array([(0,1,4,3),(1,2,5,4),(2,0,3,5)])[None]).reshape(-1,4);o=fastmesh('rain',v,f,s,False);o.visible_shadow=False;k0=0.
    for g in(1,n):t=(g-1)/24;o.location=(wind[0]*t,wind[1]*t,z0-speed*t);o.keyframe_insert('location',frame=g)
    linear(o)
    if ks:
        for g,k in ks:o.scale=(1,1,max(k,.001));o.keyframe_insert('scale',frame=g)
    return o
def curtain(pts,z0,n,W=160,hh=260,seed=1,a=.30,col='#c9c4d6'):
    """far shafts of rain hanging from the cloud"""
    s=Sh('rainc%d'%seed);tc=s.node('ShaderNodeTexCoord');x,y,z=s.xyz(tc.outputs['UV']) if 0 else s.xyz(s.pos());u=s.attr('u');v=s.attr('v');t=s.val('t',0.);q=s.noise(s.vec(u*14.,v*.6+t,seed*1.),2.,6,.7);al=(1-(u*2-1).abs()).ss(0.,.7)*v.ss(.0,.10)*(1-v.ss(.75,1.))*q.ss(.35,.65)*a;s.set(Base_Color=col,Emission_Color=col,Emission_Strength=.35,Alpha=al,Roughness=1.);s.m.surface_render_method='BLENDED';m=s.done();keyval(m,'t',[(1,0),(n,1.6*n/24)])
    for x,y in pts:
        g=np.linspace(0,1,20);U,Vv=np.meshgrid(g,np.linspace(0,1,12));o=fastmesh('curt',np.stack([x+(U-.5)*W-Vv*30,0*U+y,z0+Vv*hh],-1).reshape(-1,3),gridf(20,12),m,True,dict(u=U.ravel(),v=Vv.ravel()));o.visible_shadow=False
def splashes(pts,n,rate=3.5,size=.05,seed=1,on=None,name='spl'):
    """small crowns where drops land. pts=(k,3) places; each lives a moment, then jumps to another place"""
    rg=np.random.default_rng(seed);pts=np.asarray(pts,float);me=[];K_=5
    s=B.plain('splm','#eef5ee',.2,emit=.25);v=[];f=[]
    for i in range(7):a=i*TAU/7;j=len(v);v+=[(math.cos(a-.2)*.35,math.sin(a-.2)*.35,0),(math.cos(a+.2)*.35,math.sin(a+.2)*.35,0),(math.cos(a)*1.,math.sin(a)*1.,1.3)];f.append((j,j+1,j+2))
    for k in range(K_):
        m=len(pts)//K_;q=pts[k*m:(k+1)*m];V0=(q[:,None]+np.array(v)[None]*size*rg.uniform(.5,1.3,(m,1,1))).reshape(-1,3);F0=(np.arange(m)[:,None,None]*len(v)+np.array(f)[None]).reshape(-1,3)
        z0=q[:,2].min();o=fastmesh(name,V0,F0,s,False);o.visible_shadow=False;per=6;g=1+k*per//K_
        for fr in range(1-per+k,n+per,per):
            for a_,h_ in((0,1),(2,0)):o.hide_render=bool(h_);o.keyframe_insert('hide_render',frame=fr+a_)
    return
def spray(p0,n,size=.03,count=60,v=(0,0,1.8),spread=1.,f0=1,seed=1,g=9.81,life=18,mat=None,name='drops',every=None):
    """drops thrown from p0 at frame f0 (and again every `every` frames)"""
    r=random.Random(seed);m=mat or B.plain('dropm','#cfe9e4',.05,emit=.25);q=B._hide(B.mesh('dropp',*B.ball(0,0,0,1,1,1.35,n=8,m=6),m,True));st=[f0] if not every else list(range(f0,n,every))
    for s0 in st:
        for i in range(count):
            o=B.link(bpy.data.objects.new(name,q.data));o.visible_shadow=False;w=V((v[0]+r.gauss(0,.45)*spread,v[1]+r.gauss(0,.45)*spread,v[2]*r.uniform(.4,1.15)));a=s0+r.randint(0,(every or 4)-1);S_=size*r.uniform(.35,1.)
            for f_,k in((max(0,a-1),.001),(a,S_),(a+life-3,S_*.7),(a+life,.001)):o.scale=(k,)*3;o.keyframe_insert('scale',frame=f_)
            for k in range(0,life+1,3):t=k/24;o.location=V(p0)+w*t+V((0,0,-.5*g*t*t));o.keyframe_insert('location',frame=a+k)
def dust(pos,f0,f1,n=14,r0=1.2,seed=3,colr='#e0c094',a=.13,drift=(0,0),rise=1.,life=(20,40)):
    """soft dust: growing, thinning puffs"""
    r=random.Random(seed);s=Sh('dust%d'%seed);l=s.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.35;f=N(s.nt,l.outputs['Facing']);s.set(Base_Color=colr,Roughness=1.,Emission_Color=colr,Emission_Strength=.15,Alpha=(1-f.ss(0.,.85))*a);s.m.surface_render_method='BLENDED';q=B._hide(B.mesh('puff',*B.ball(0,0,0,1,n=16,m=10),s.done(),True))
    for i in range(n):
        o=B.link(bpy.data.objects.new('puff',q.data));o.visible_shadow=False;st=f0+int((f1-f0)*r.random()*.8);p=V(pos)+V((r.uniform(-1,1)*r0*2,r.uniform(-1,1)*r0*2,0));L=r.randint(*life)
        for k,(e,z) in enumerate(((0,0),(.35,.7),(1,1.25))):o.scale=(max(.001,e*r0*(1 if k<2 else 1.5)),)*3;o.location=p+V((drift[0]*k,drift[1]*k,z*r0*rise));o.keyframe_insert('scale',frame=st+int(L*k/2));o.keyframe_insert('location',frame=st+int(L*k/2))
        o.scale=(.001,)*3;o.keyframe_insert('scale',frame=st+L+1)
def chips(pos,frames,n=9,seed=1,s=.05,v=2.6,mat=None,dirn=(0,-1,0)):
    r=random.Random(seed);st=B.stones(4,seed,mat or ston(),1.0)
    for f in frames:
        for i in range(n):
            o=B.link(bpy.data.objects.new('chip',r.choice(st).data));a=r.uniform(-1.2,1.2);d=V((math.sin(a),0,0))+V(dirn)*r.uniform(.3,1);d=d.normalized()*v*r.uniform(.5,1.2);up=r.uniform(1.2,3);S_=s*r.uniform(.35,1.1);o.scale=(0,0,0);o.keyframe_insert('scale',frame=f-1);o.scale=(S_,)*3;o.keyframe_insert('scale',frame=f)
            for k in range(0,15,2):t=k/24;o.location=V(pos)+d*t+V((0,0,up*t-4.9*t*t));o.rotation_euler=(t*9*r.random(),t*12,t*7);o.keyframe_insert('location',frame=f+k);o.keyframe_insert('rotation_euler',frame=f+k)
            o.scale=(0,0,0);o.keyframe_insert('scale',frame=f+15)
# =====================================================================  oxen, carts, boats
def _sdf(name,ops,lo,hi,st,mat):
    v,f=H.nets(ops,[H.axis((lo[i],hi[i],st)) for i in range(3)],2,False);return fastmesh(name,v,f,mat)
_OX={}
def ox(col='#e9dcc8',horn='#3a2c22',seed=0):
    """humped bull, 1.45 m at the shoulder, front to -y. returns (root, legs)"""
    m=Sh('ox'+col) if 'ox'+col not in B._M else None
    if m:p=m.pos();tc=m.node('ShaderNodeTexCoord');n=m.noise(tc.outputs['Object'],3.,5,.6);m.set(Base_Color=m.mix(n.ss(.35,.7)*.5,col,'#b39c84' if col[1]=='e' else '#6d3b22'),Roughness=.8,Specular_IOR_Level=.3);m.done()
    mt=B._M['ox'+col];hn=B.plain('horn',horn,.4);k=.09
    b=[ell((0,.20,1.02),(.30,.74,.35),k=k),ell((0,-.40,1.00),(.27,.38,.40),k=k),ell((0,-.30,1.46),(.11,.22,.19),k=.07),Cp((0,-.56,1.20),(0,-.98,1.44),.20,.13,k=k),ell((0,-.80,.98),(.04,.28,.24),k=.06),Cp((0,-1.02,1.49),(0,-1.40,1.20),.125,.078,k=.05),ell((0,-1.45,1.16),(.078,.07,.062),k=.04),ell((0,.74,1.14),(.25,.24,.27),k=k)]
    for x in(1,-1):b+=[ell((.19*x,-1.03,1.50),(.12,.03,.055),k=.03),ell((.115*x,-1.12,1.44),(.03,.05,.03),k=.03),Cp((.17*x,-.42,.92),(.17*x,-.44,.62),.13,.085,k=.06),Cp((.17*x,.70,1.0),(.18*x,.74,.62),.16,.09,k=.06)]
    root=_sdf('ox',b,(-.45,-1.6,.5),(.45,1.12,1.8),.036,mt);q=K()
    for x in(1,-1):
        P_=smooth([(.075*x,-1.02,1.58),(.20*x,-1.02,1.70),(.27*x,-1.05,1.90),(.20*x,-1.10,2.08)],5)
        for i,(a,c) in enumerate(zip(P_,P_[1:])):r0=.040*(1-i/len(P_))+.006;q.add(B.tube(tuple(a),tuple(c),r0,r0*.9,8),hn)
        q.add(B.ball(.108*x,-1.17,1.41,.020,n=10,m=7),B.plain('eyeox','#120c0a',.15))
    q.add(B.ball(0,-1.515,1.16,.045,.02,.035,n=10,m=6),B.plain('nose','#2a201c',.35))
    T_=smooth([(0,.96,1.25),(0,1.05,1.05),(.02,1.06,.75),(0,1.04,.50)],4)
    for a,c in zip(T_,T_[1:]):q.add(B.tube(tuple(a),tuple(c),.022,n=6),mt)
    q.add(B.ball(0,1.04,.44,.04,.04,.10,n=8,m=6),hn);q=q.build('oxd',True);q.parent=root;legs=[]
    for i,(x,y,z) in enumerate(((.17,-.44,.74),(-.17,-.44,.74),(.18,.74,.76),(-.18,.74,.76))):
        u=B.join_mesh('legu',[B.tube((0,0,.12),(0,.02 if y>0 else 0,-.34),.095,.058,10),B.ball(0,.02 if y>0 else 0,-.34,.062,n=10,m=7)],mt,True);u.parent=root;u.location=(x,y,z);w=B.join_mesh('legl',[B.tube((0,0,0),(0,0,-.32),.052,.040,10),B.ball(0,0,-.30,.050,.055,.05,n=10,m=7)],mt,True);w.parent=u;w.location=(0,.02 if y>0 else 0,-.34);hf=B.mesh('hoof',*B.tube((0,-.01,-.30),(0,-.015,-(z-.34)),.045,.062,10),hn,True);hf.parent=w;legs.append((u,w,i))
    return root,legs
def oxwalk(legs,n,v=1.05,f0=1,ph=0.):
    """leg swing that fits a walking speed of v metres a second"""
    st=1.15;T=st/v*24
    for u,w,i in legs:
        o=(0,.5,.75,.25)[i]+ph
        for f in range(f0,f0+n+1):
            q=((f-f0)/T+o)%1.;a=(.40-.80*q/.62) if q<.62 else (-.40+.80*S01((q-.62)/.38));b=0 if q<.62 else math.sin((q-.62)/.38*math.pi)*.75;u.rotation_euler.x=-a*.72;w.rotation_euler.x=b*(1 if i<2 else .9);u.keyframe_insert('rotation_euler',frame=f);w.keyframe_insert('rotation_euler',frame=f)
def cart(load='pots',seed=1):
    """two-wheeled cart with solid plank wheels; pole to the front (-y). returns (root, wheels)"""
    r=random.Random(seed);k=K();w1,w2=wood(),wood('wood1','#8a5d36')
    for x in(-.52,.52):k.add(B.box(x,0,.66,.09,2.7,.12),w1)
    for i in range(9):k.add(B.box(0,-1.15+i*.29,.78,1.22,.26,.045),w2)
    for x in(-.6,.6):
        for i in range(6):k.add(B.tube((x,-1.15+i*.46,.8),(x*1.12,-1.15+i*.46,1.35),.026,n=6),w1)
        for z in(1.08,1.33):k.add(B.tube((x*(1.06 if z<1.2 else 1.11),-1.25,z),(x*(1.06 if z<1.2 else 1.11),1.25,z),.028,n=6),w1)
    k.add(B.tube((-.86,0,.56),(.86,0,.56),.055,n=10),w1);k.add(B.tube((0,1.1,.72),(0,-3.25,1.36),.06,.045,10),w1);k.add(B.tube((-.95,-3.15,1.38),(.95,-3.15,1.38),.055,n=10),w1)
    for x in(-.80,-.32,.32,.80):k.add(B.tube((x,-3.15,1.5),(x,-3.15,1.0),.018,n=6),w1)
    if load=='pots':
        for i in range(9):v,f=jar(r.uniform(.5,.62),r.uniform(.19,.23),n=16);x,y=(-.33,0,.33)[i%3],-.75+(i//3)*.62;k.add(([(a+x+r.uniform(-.02,.02),b+y,c+.83) for a,b,c in v],f),terra())
    elif load=='goods':
        for i in range(7):k.add(B.ball(r.uniform(-.32,.32),-.9+i*.3,1.0+r.uniform(0,.12),.26,.24,.22,n=14,m=9),B.plain('sack%d'%(i%3),('#d8c39a','#1c2a58','#7f2a22')[i%3],.95,bump=.6,scale=20))
        v,f=jar(.6,.22,n=16);k.add(([(a+.25,b+.9,c+.83) for a,b,c in v],f),terra())
    o=k.build('cart');W=[]
    for x in(-.76,.76):
        q=K();q.add(B.tube((-.045,0,0),(.045,0,0),.54,n=32),w2);q.add(B.tube((-.11,0,0),(.11,0,0),.11,n=16),w1)
        for y in(-.18,.18):q.add(B.box(0,y,-.50,.096,.012,1.0),B.plain('seam','#3a2416',.95))
        for z in(-.26,.22):q.add(B.box(0,0,z,.115,.9,.07),w1)
        w=q.build('wheel');w.parent=o;w.location=(x,0,.56);W.append(w)
    return o,W
def oxcart(path,n,v=1.0,load='pots',seed=1,driver='man2',cols=('#e9dcc8','#a5633a'),f0=1):
    """cart, two bulls and a driver moving along path [(x,y)] at v m a second; ground heights from h()"""
    c,W=cart(load,seed);ox_=[ox(cols[0]),ox(cols[1])]
    for (o,l),x in zip(ox_,(-.56,.56)):o.parent=c;o.location=(x,-2.72,0);oxwalk(l,n,v,f0,x*.2)
    at,yw,L=H._path([(x,y,0) for x,y in path]);py=None
    for f in range(f0,f0+n+1):
        s=min(L,v*(f-f0)/24);p=at(s);y=yw(s,1.2);y=y if py is None else py+((y-py+math.pi)%(TAU)-math.pi);py=y;d=V((math.sin(y),-math.cos(y),0));z0,z1=h(p.x,p.y),h(p.x+d.x*2.7,p.y+d.y*2.7);c.location=(p.x,p.y,z0);c.rotation_euler=(math.atan2(z1-z0,2.7)*-1.,0,y);c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_euler',frame=f)
        for w in W:w.rotation_euler.x=s/.54;w.keyframe_insert('rotation_euler',frame=f)
    if driver:
        p=body(driver,SEED[driver],lod=1);p.root.parent=c;p.root.location=(0,-.95,.83);act(p,f0,f0+n,_drive)
    return c
def _drive(p,i,n,T_):
    kneel(p,10+1.5*math.sin(i*.35),.245,.16);both(p,(.14,-.36,.62),(-.14,-.36,.62),.85);p.look(V((.3*math.sin(i*.05),-3,1.1)),.6)
def boat(seed=0):
    """small plank boat with a square sail"""
    k=K();w1,w2=wood('wood1','#8a5d36'),wood();v=[];f=[];nx,ny=15,9
    for i in range(nx):
        t=i/(nx-1)*2-1;w=.95*(1-abs(t)**2.6)+.05;up=.55*abs(t)**2.4
        for j in range(ny):a=math.pi*j/(ny-1);v.append((-math.cos(a)*w,t*3.4,.62+up-math.sin(a)*.72*(1-.35*abs(t)**3)))
    f=[(i*ny+j,(i+1)*ny+j,(i+1)*ny+j+1,i*ny+j+1) for i in range(nx-1) for j in range(ny-1)];k.add((v,f),w1);k.add((v,[tuple(reversed(q)) for q in f]),w2)
    for y in(-1.6,0,1.6):k.add(B.box(0,y,.45,1.6,.25,.06),w2)
    k.add(B.tube((0,-.2,0),(0,-.2,4.6),.06,.04,8),w2);k.add(B.tube((-1.5,-.25,4.3),(1.5,-.25,4.3),.04,n=6),w2);c=B.plain('sail%d'%(seed%3),('#f1e6cf','#c08a3e','#8a3028')[seed%3],.9);g=9;v=[(-1.45+2.9*i/(g-1),-.30-.55*math.sin(math.pi*i/(g-1))*math.sin(math.pi*min(1,.25+j/g)),4.25-j*.36) for j in range(g) for i in range(g)];fa=[(j*g+i,j*g+i+1,(j+1)*g+i+1,(j+1)*g+i) for j in range(g-1) for i in range(g-1)];k.add((v,fa),c)
    return k.build('boat%d'%seed,True)
# =====================================================================  the ten signs: outlines only, no reading
def _sign(k):
    """strokes in a unit box, simplified from the published sign list: 391 wheel with six spokes (four times), 256, 327, 261 lozenge, 134, 98, 53"""
    ring_=[(math.cos(a)*.46,math.sin(a)*.5) for a in np.linspace(0,TAU,29)]
    if k=='wheel':return [ring_]+[[(math.cos(a)*.46,math.sin(a)*.5),(-math.cos(a)*.46,-math.sin(a)*.5)] for a in(math.pi/2,math.pi/6,-math.pi/6)]
    if k=='cross':return [[(-.42,.5),(.42,.5),(-.42,-.5),(.42,-.5),(-.42,.5)]]
    if k=='leaf':return [[(0,-.5),(0,.1)],[(0,.5),(.22,.30),(.42,.08),(.36,-.18),(.14,-.24),(0,-.10),(-.14,-.24),(-.36,-.18),(-.42,.08),(-.22,.30),(0,.5)]]
    if k=='loz':return [[(0,.5),(.40,0),(0,-.5),(-.40,0),(0,.5)]]
    if k=='bow':return [[(-.40,.5),(-.12,.25),(-.06,0),(-.12,-.25),(-.40,-.5)],[(.40,.5),(.12,.25),(.06,0),(.12,-.25),(.40,-.5)],[(-.06,0),(.06,0)]]
    if k=='bars':return [[(-.13,-.5),(-.13,.5)],[(.13,-.5),(.13,.5)]]
    if k=='tree':return [[(0,-.5),(0,.5)]]+[[(x*.40,z+.24),(0,z)] for x in(-1,1) for z in(-.12,.08,.26)]
SIGNS=('wheel','cross','leaf','wheel','loz','bow','bars','wheel','wheel','tree')
def signboard(broken=0.,seed=1,W=3.4,hide_board=False):
    """wooden board with ten signs of white gypsum paste, each 37 cm high and 27 cm wide; lies in the x-z plane, face to -y, centre at 0"""
    k=K();w=wood('board','#5a3a22');g=B.plain('gypsum','#fbf6ea',.7,bump=.35,scale=26)
    if not hide_board:
        for i in range(3):k.add(B.box(0,.03,-.30+i*.202,W,.055,.194),w)
        for x in(-W/2+.14,W/2-.14,0):k.add(B.box(x,.075,-.32,.10,.05,.66),wood())
    def dot(x,z,r):return ([(x+math.cos(a)*r,-.018,z+math.sin(a)*r) for a in np.linspace(0,TAU,11)[:-1]]+[(x+math.cos(a)*r,.004,z+math.sin(a)*r) for a in np.linspace(0,TAU,11)[:-1]],[tuple(range(10))]+[(i,i+10,(i+1)%10+10,(i+1)%10) for i in range(10)])
    st=(W-.24)/10
    for i,q in enumerate(SIGNS):
        cx=-W/2+.12+st*(i+.5)
        for l in _sign(q):
            p=[(cx+a*.27,b*.37) for a,b in l]
            for (a,b),(c,d) in zip(p,p[1:]):
                L=math.hypot(c-a,d-b);nx,nz=-(d-b)/L*.017,(c-a)/L*.017;v=[(a-nx,-.018,b-nz),(c-nx,-.018,d-nz),(c+nx,-.018,d+nz),(a+nx,-.018,b+nz)];v+=[(x,.004,z) for x,_,z in v];k.add((v,[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]),g);k.add(dot(a,b,.017),g)
            k.add(dot(*p[-1],.017),g)
    return k.build('signs')
def roundhut(seed=1):
    """the round huts of the last settlers"""
    r=random.Random(seed);k=K();R=r.uniform(1.9,2.4);k.add(B.lathe(0,0,[(R+.1,-.6),(R+.08,.35),(R+.02,.4),(R,1.55)],26),mud());k.add(B.lathe(0,0,[(R+.55,1.42),(R+.5,1.62),(R*.5,2.7),(.10,3.35),(.04,3.55)],26),reed());k.add(B.box(0,-R+.02,.0,.85,.30,1.45),B.plain('dark','#24140d',.95));k.add(B.box(0,-R-.10,1.42,1.2,.2,.12),wood())
    for x in(-.52,.52):k.add(B.box(x,-R-.05,0,.10,.18,1.45),wood())
    return k.build('hut%d'%seed)
def potobj(H_=.42,R=.17,water=True,mat=None,name='pot'):
    """round terracotta water pot with a dark band; returns (pot, water)"""
    v,f=B.lathe(0,0,[(R*.35,0),(R*.72,H_*.08),(R*.97,H_*.30),(R,H_*.45),(R*.90,H_*.63),(R*.60,H_*.78),(R*.52,H_*.85),(R*.56,H_*.92),(R*.72,H_),(R*.66,H_*1.005),(R*.46,H_*.90),(R*.44,H_*.80)],36);f=f[:-1];o=B.mesh(name,v,f,mat or terra(),True);bd=B.plain('band','#3a221a',.7)
    o.data.materials.append(bd)
    for p in o.data.polygons:
        if H_*.50<p.center.z<H_*.60:p.material_index=1
    w=None
    if water:w=B.mesh(name+'w',*B.lathe(0,0,[(R*.455,0),(.001,.001)],28),tankwater('potw',3.),True);w.parent=o;w.location=(0,0,H_*.86)
    return o,w
# =====================================================================  carried pots instead of baskets
if not hasattr(H,'tool0'):H.tool0=H.tool
def _tool2(P,name,S_='R'):
    if name=='basket' and name not in P.tools and P.look.get('outfit')=='harappa' and not P.look.get('basket'):
        R=.165;p=[H._lathe([(R*.45,0),(R*.85,.05),(R,.14),(R*.92,.22),(R*.58,.29),(R*.52,.32),(R*.74,.37),(R*.60,.375),(R*.45,.32)],26,H.WOOD,'#a04c28'),H._lathe([(R*1.005,.165),(R*.985,.195)],26,H.WOOD,'#3a221a'),H._lathe([(.075,-.035),(.095,-.02),(.075,.0)],20,H.WOOD,'#e9dec6')];return H._tool(P,name,'head',Matrix.Translation(V((0,.012,P.top+.012))-P.s.J['head']),p)
    return H.tool0(P,name,S_)
H.tool=_tool2
# =====================================================================  sets for the close shots
def ghat(k,x,nst=9,w=5.,run_=.40,rise=.27,seed=2,mat=None):
    """broad stone steps from the far bank of tank k down into the water, coming towards the camera. returns [(y centre, top z)] from the top step down"""
    y1=RES[k][3];R=rim(k);m=mat or ashm();r=random.Random(seed);out=[]
    for i in range(nst):
        y=y1-.05-(i+.5)*run_;z=R-(i+.35)*rise;out.append((y,z));u=-w/2
        while u<w/2-.05:
            L=min(r.uniform(.8,1.5),w/2-u);L=L if w/2-u-L>.4 else w/2-u;rbox(x+u+L/2,y-.01,z-rise-.35,L-.015,run_+.05,rise+.35,r.randint(0,999),.010,m,'step');u+=L
    for s_ in(-1,1):
        for i in range(0,nst,2):rbox(x+s_*(w/2+.28),y1-(i+1)*run_,R-(i+1.2)*rise-1.6,.50,run_*2+.03,1.85,i+77,.014,m,'cheek')
    bz=B.mesh('gb',*B.box(x,y1-nst*run_/2,R-nst*rise-3.5,w+.3,nst*run_,3.2),masonry('tankst',HON,.9,.34,.05));return out
def bank(k,side='y1',n=1.,seed=3,z=0.,off=.0,mat=None,skip=None):
    """real blocks over the upper part of one inner wall of a tank"""
    x0,x1,y0,y1,dp=RES[k];R=rim(k);a,b=dict(y1=((x1,y1),(x0,y1)),y0=((x0,y0),(x1,y0)),x0=((x0,y1),(x0,y0)),x1=((x1,y0),(x1,y1)))[side];q=dict(y1=(0,-.10),y0=(0,.10),x0=(.10,0),x1=(-.10,0))[side];a=(a[0]+q[0],a[1]+q[1]);b=(b[0]+q[0],b[1]+q[1]);return ashlar(b,a,R-dp*.32,R+.03,1.0,.30,.5,seed,mat,skip)
def channel(pts,w=.55,wall=.30,d=.34,seed=1,mat=None,n=100,front=None,speed=1.6,wat=True,scale=None,name='chan',lift=.10,foam=.6,soft=None):
    """open stone-lined channel along points (z = floor). returns (water ribbon, material, length)"""
    p=smooth(pts,8);m=mat or ashm();r=random.Random(seed);d_=[0.]
    for a,b in zip(p,p[1:]):d_.append(d_[-1]+(b-a).length)
    L=d_[-1];X=[np.array([tuple(q) for q in p])[:,i] for i in range(3)];at_=lambda u:V([float(np.interp(u,d_,X[i])) for i in range(3)]);fl=ribbon(name+'f',p,w+wall*1.2,masonry('chanfloor',HON,.55,.40,.04),.0,3)
    for s_ in(-1,1):
        u=0.
        while u<L-.1:
            l=min(r.uniform(.45,.95),L-u);a,b=at_(u),at_(u+l);c=(a+b)/2;t=(b-a);an=math.atan2(t.y,t.x);nr=V((-math.sin(an),math.cos(an),0));q=c+nr*s_*(w/2+wall/2);o=rbox(q.x,q.y,c.z-.25,l+.01,wall*r.uniform(.92,1.08),d+.25+r.uniform(-.025,.025),r.randint(0,999),.010,m,name+'k',an);o.rotation_euler.y=-math.atan2(t.z,math.hypot(t.x,t.y));u+=l
    if not wat:return None,None,L
    wm=flowmat('w'+name,scale or 1.1/w**.5,foam,soft=soft or .35,solid=not front);o=ribbon(name,p,w+.03,wm,lift,5);o.visible_shadow=False;run(wm,n,speed)
    if front:keyval(wm,'front',front)
    return o,wm,L
def ERIM():return rim('E')
EF,ED=8.2,10.6                                 # depth of the main floor and of the deepest cutting
EDEEP=(-142.,-125.,139.,179.);EWELL=(-132.6,158.)
def flight(x,y,z,n=30,w=2.2,run_=.34,rise=.2733,dx=0,dy=-1,seed=1,mat=None):
    """a straight flight of dressed steps going down from (x,y,z) along (dx,dy)"""
    m=mat or ashm();rg=np.random.default_rng(seed);vs=[];fs=[];rn=[];k=0
    for i in range(n):
        for j in range(2):
            c=.5+(i);u=(j-.5)*w/2+.0;L=w/2-.012;cx,cy=x+dx*c*run_-dy*u,y+dy*c*run_+dx*u;a,b=(L,run_+.03) if dy else (run_+.03,L);v,f=B.box(cx,cy,z-(i+1)*rise-1.2,a,b,1.2+rise*0,1.);v=[(p[0]+rg.uniform(-.008,.008),p[1]+rg.uniform(-.008,.008),p[2]+(rg.uniform(-.008,.008) if p[2]>z-(i+1)*rise-.1 else 0)) for p in v];vs+=v;fs+=[[q+k for q in g] for g in f];rn+=[rg.random()]*8;k+=8
        v,f=B.box(x+dx*(i+.5)*run_,y+dy*(i+.5)*run_,z-n*rise-3,(w-.1) if dy else run_,run_ if dy else (w-.1),(n-i)*rise+2.,1.);vs+=v;fs+=[[q+k for q in g] for g in f];rn+=[.2]*8;k+=8
    o=fastmesh('flight',np.array(vs),np.array(fs),m,False,dict(rnd=np.array(rn)));md=o.modifiers.new('b','BEVEL');md.width=.018;md.segments=1;return o
def east(n,old=False,near=True,crack=False):
    """the eastern reservoir in full: 73.4 x 29.3 m, walls of dressed stone, 30 steps in three corners, a deeper cutting in the rock, the well in its floor"""
    x0,x1,y0,y1,_=RES['E'];R=rim('E');m=ashm();rk=rockm();z0=R-EF
    for i,(a,b) in enumerate((((x0,y1),(x1,y1)),((x1,y1),(x1,y0)),((x1,y0),(x0,y0)),((x0,y0),(x0,y1)))):
        if not near and i==2:continue
        zt=R if not old else (lambda u,i=i:R-.15-.9*np.clip(fb(u*.16,u*0+i*3.,o=3,s=4),0,1));ashlar(a,b,z0-.1,zt,1.05,.34,.55,i+2,m,rough=.035 if not old else .06);backing(a,b,z0-.2,R-(.0 if not old else 1.2),.42)
    # bank round it
    b=BUND;bk=B.plain('banktop','#d3a468',.95,bump=.7,scale=1.2);bt=masonry('tankst',HON,.9,.34,.05);lp=lambda o,z:[(x0-o,y0-o,z),(x1+o,y0-o,z),(x1+o,y1+o,z),(x0-o,y1+o,z)];v=lp(.05,R-1.2 if old else R-.01)+lp(b,R+.02)+lp(b+3.4,R-3.);B.mesh('ebank',v,[(i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j) for i in range(2) for j in range(4)],bk)
    # floor with the deep cutting and the well as a height field
    nx,ny=int((x1-x0+1)/.16),int((y1-y0+1)/.16);X,Y=np.meshgrid(np.linspace(x0-.5,x1+.5,nx),np.linspace(y0-.5,y1+.5,ny));d=EDEEP;e=np.maximum(np.maximum(d[0]-X,X-d[1]),np.maximum(d[2]-Y,Y-d[3]))+.35*fb(X*.35,Y*.35,o=3,s=6);t=S(e,-.55,.25);Z=z0*t+(R-ED)*(1-t)+.10*fb(X*.8,Y*.8,o=5,s=2)*(.5+.5*(1-t));wx,wy=EWELL;q=np.hypot(X-wx,Y-wy);Z=np.where(q<1.42,R-ED-3.4,Z)
    fm=crackm() if crack else rk;o=fastmesh('efloor',np.stack([X,Y,Z],-1).reshape(-1,3),gridf(nx,ny),fm);
    for i in range(5):                          # rock-cut steps beside the mouth
        a_=math.radians(200+i*30);rbox(wx+math.cos(a_)*1.02,wy+math.sin(a_)*1.02,R-ED-.42-.24*i,.62,.60,.36,i+9,.015,rk,'wstep',a_)
    ringwall(wx,wy,1.30,R-ED-3.2,R-ED+.10,rk,9)
    if near or True:
        flight(x0+1.35,y1-.1,R,30,2.3,.34,EF/30,0,-1,1,m);flight(x1-1.35,y1-.1,R,30,2.3,.34,EF/30,0,-1,2,m);flight(x0+1.35,y0+.1,R,30,2.3,.34,EF/30,0,1,3,m)
    return R
def ewater(level,n,ks=None,rain=0.):
    """water of the detailed eastern reservoir; level and keys in metres below the rim"""
    x0,x1,y0,y1,_=RES['E'];R=rim('E');m=tankwater('tank',.6,rain);run(m,n,1.);w=B.mesh('wE',[(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)],[(0,1,2,3)],m)
    for f,d in(ks or [(1,level)]):w.location.z=R-d;w.keyframe_insert('location',frame=int(f));wl=[('ash',R-d+.25),('rockcut',R-d+.25)]
    if ks:linear(w)
    for a in('ash','rockcut'):
        if a in B._M and not ks:B._M[a].node_tree.nodes['wl'].outputs[0].default_value=R-level+.22
    return w
def crackm(name='crack',cols=('#7f5c3a','#a9825a','#cdb088'),sc=1.5):
    """dried mud: curling plates"""
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();x,y,z=s.xyz(p);n=s.noise(p,.6,6,.6);g=s.noise(p,9,5,.6);wp=s.vec(x+n*.7,y+g*.10,z*.3);v=s.node('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE');s.nt.links.new(wp,v.inputs['Vector']);v.inputs['Scale'].default_value=sc*2.2;e=N(s.nt,v.outputs[0]);fl_=s.xyz(s.g.outputs['Normal'])[2].ss(.60,.85);cr=e.ss(.055,.012)*fl_;c=s.ramp(n*.6+g*.4,(.36,cols[0]),(.5,cols[1]),(.64,cols[2]));c=s.mix(e.ss(.20,.05)*.35,c,cols[2]);c=s.mix(cr,c,'#3d2718');s.set(Base_Color=c,Roughness=.95);s.bump(cr*-1.6+e.ss(.22,.05)*.5+g*.25,1.,.05);return s.done()
def ringwall(x,y,R_,z0,z1,mat=None,n=24,bh=.30,dep=.35,seed=1,top=True):
    """round well lining of wedge-shaped stones, seen from inside and on top"""
    rg=np.random.default_rng(seed);v=[];f=[];rn=[];k=0;z=z0;row=0;n=max(n,int(TAU*R_/.55))
    while z<z1-.02:
        hh=min(bh*rg.uniform(.9,1.1),z1-z)
        for i in range(n):
            a0=(i+.5*(row%2)+.03)/n*TAU;a1=(i+1+.5*(row%2)-.03)/n*TAU;j=rg.uniform(-.018,.018);vs=[]
            for zz in(z+.008,z+hh-.008):
                for a,r_ in((a0,R_+j),(a1,R_+j),(a1,R_+dep),(a0,R_+dep)):vs.append((x+math.cos(a)*r_,y+math.sin(a)*r_,zz))
            v+=vs;f+=[[q+k for q in g] for g in((0,1,5,4),(4,5,6,7),(2,3,7,6),(1,2,6,5),(3,0,4,7))];rn+=[rg.random()]*8;k+=8
        z+=hh;row+=1
    return fastmesh('ringw',np.array(v),np.array(f),mat or ashm(),False,dict(rnd=np.array(rn)))
def pool(L=50.,W=25.,hide=True):
    """an Olympic pool, 50 x 25 m, eight lanes; no marks"""
    k=K();ti=B.plain('pooltile','#f3f3ee',.4);wm=B._M.get('poolw')
    if not wm:s=Sh('poolw');p=s.pos();x,y,z=s.xyz(p);t=s.val('t',0.);n=s.noise(s.vec(x+t*.3,y,t),1.1,5,.6,.8);s.set(Base_Color=s.ramp(n,(.35,'#2c86c2'),(.6,'#58b3dd'),(.72,'#c9ecf6')),Roughness=.08,Specular_IOR_Level=.4);s.bump(n,.3,.05);wm=s.done()
    for x,y,a,b in((0,-L/2-.6,W+2.4,1.2),(0,L/2+.6,W+2.4,1.2),(-W/2-.6,0,1.2,L),(W/2+.6,0,1.2,L)):k.add(B.box(x,y,-2.2,a,b,2.5),ti)
    k.add(B.box(0,0,-2.2,W,L,2.1),wm);rp=[B.plain('rope0','#d8402c',.5),B.plain('rope1','#f4efe4',.5)]
    for i in range(1,8):
        x=-W/2+i*W/8
        for j in range(20):k.add(B.box(x,-L/2+(j+.5)*L/20,-.12,.34,L/20-.02,.16),rp[j%2])
    for i in range(8):k.add(B.box(-W/2+(i+.5)*W/8,-L/2-.5,.3,.7,.8,.65),B.plain('block','#2b5f92',.5))
    o=k.build('pool');return B._hide(o) if hide else o
def storeytower(k_,seed=1,w=8.,d=7.):
    """one 3.25 m storey of a Harappan house, for stacking"""
    k=K();m=mud('mud1',('#b5763f','#dda763','#f1cf96'),1);dk=B.plain('dark','#24140d',.95);wd=wood();k.add(B.box(0,0,0,w,d,3.05),m);k.add(B.box(0,0,3.05,w+.5,d+.5,.20),wd)
    for s_ in(-1,1):
        for x in(-2.4,0,2.4):
            if k_==0 and x==0 and s_<0:k.add(B.box(0,-d/2-.01,0,1.2,.12,2.1),dk);k.add(B.box(0,-d/2-.05,2.1,1.7,.2,.16),wd);continue
            k.add(B.box(x,s_*(d/2+.01),1.15,1.0,.12,1.05),dk);k.add(B.box(x,s_*(d/2+.05),2.2,1.4,.2,.13),wd)
        for y in(-1.8,1.8):k.add(B.box(s_*(w/2+.01),y,1.15,.12,1.0,1.05),dk);k.add(B.box(s_*(w/2+.05),y,2.2,.2,1.4,.13),wd)
    for i in range(8):x=-w/2+.5+i*(w-1)/7;k.add(B.tube((x,-d/2-.4,2.85),(x,-d/2+.2,2.85),.08,n=7),wd)
    return k.build('storey%d'%k_)
def tunnel(x,y0,y1,z,w=1.5,hh=2.35,shafts=(),old=False):
    """the great storm drain: paved floor, stone walls, capstones, air shafts. runs along y"""
    m=ashm();cap_=[];ashlar((x-w/2,y0),(x-w/2,y1),z,z+hh,.75,.27,.3,3,m,gap=.007);ashlar((x+w/2,y1),(x+w/2,y0),z,z+hh,.75,.27,.3,4,m,gap=.007);y=y0;r=random.Random(5)
    while y<y1:
        L=r.uniform(.6,.95)
        if not any(abs(y+L/2-s_)<.62 for s_ in shafts):rbox(x,y+L/2,z+hh,w+.9,L-.02,.32,r.randint(0,99),.02,m,'capst')
        y+=L
    y=y0
    while y<y1:
        L=r.uniform(.5,.9)
        for s_ in(-1,1):rbox(x+s_*w/4,y+L/2,z-.30,w/2-.01,L-.012,.30+r.uniform(-.012,.012),r.randint(0,99),.008,m,'pave')
        y+=L
    for s_ in shafts:
        for a,b in(((x-w/2,s_-.62),(x-w/2,s_+.62)),((x+w/2,s_+.62),(x+w/2,s_-.62)),((x-w/2,s_+.62),(x+w/2,s_+.62)),((x+w/2,s_-.62),(x-w/2,s_-.62))):ashlar(a,b,z+hh,z+hh+1.7,.6,.27,.3,int(s_*7)%50,m)
    for q in(-1,1):B.mesh('tb',*B.box(x+q*(w/2+.45),(y0+y1)/2,z-.4,.25,y1-y0,hh+.5),B.plain('mortar','#7d5230',.95))
def shaftlight(x,y,z0,z1,r0=.42,a=.16,col='#ffe9c4'):
    """a visible beam in an air shaft"""
    s=B._M.get('raybeam')
    if not s:q=Sh('raybeam');l=q.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.3;f=N(q.nt,l.outputs['Facing']);q.set(Base_Color=col,Emission_Color=col,Emission_Strength=1.,Alpha=((1-f)**1.6)*a,Roughness=1.);q.m.surface_render_method='BLENDED';s=q.done()
    o=B.mesh('beam',*B.tube((x+.55,y-.12,z0),(x,y,z1),r0*1.15,r0,n=28),s,True);o.visible_shadow=False;return o
def rockpit(x0,x1,y0,y1,R,dp,step=.11,seed=4,m=3.,rough=.10,bench=0.,trough=True,flats=()):
    """a tank cut straight down into living rock; everything is rock, floor and rim"""
    nx,ny=int((x1-x0+2*m)/step),int((y1-y0+2*m)/step);X,Y=np.meshgrid(np.linspace(x0-m,x1+m,nx),np.linspace(y0-m,y1+m,ny));e=np.maximum(np.maximum(x0-X,X-x1),np.maximum(y0-Y,Y-y1))+.10*fb(X*1.3,Y*1.3,o=4,s=seed);t=S(e,-.10,.12);fl=R-dp+rough*fb(X*.9,Y*.9,o=5,s=seed+1)+(-1.4*S(-X,-(x0+6.5),-(x0+5.9)) if trough else 0)
    if bench:fl=fl+bench*np.floor(2.*np.clip(.5+.5*fb(X*.16,Y*.16,o=2,s=seed+5),0,.99))
    for a,b,r_ in flats:w_=S(np.hypot(X-a,Y-b),r_,r_+.7);q=fl[np.unravel_index(np.argmin(np.hypot(X-a,Y-b)),X.shape)];fl=fl*w_+q*(1-w_)
    Z=fl*(1-t)+(R+.05*fb(X*.7,Y*.7,o=4,s=3)-.6*S(np.maximum(np.abs(X-(x0+x1)/2)-(x1-x0)/2,np.abs(Y-(y0+y1)/2)-(y1-y0)/2),m*.55,m))*t;return fastmesh('pit',np.stack([X,Y,Z],-1).reshape(-1,3),gridf(nx,ny),rockm())
def potwheel():
    """low potter's wheel; returns the turning part"""
    k=K();k.add(B.lathe(0,0,[(.30,0),(.31,.02),(.31,.06),(.29,.07)],36),wood('wood1','#8a5d36'))
    for i in range(6):a=i*TAU/6;k.add(B.box(math.cos(a)*.22,math.sin(a)*.22,.068,.05,.05,.012),wood())
    return k.build('wheelp',False)
def bagobj(H_=.46,R=.19):
    """leather water bag with a wooden ring mouth"""
    k=K();le=B.plain('leath','#6d3f22',.55,bump=.5,scale=16);v,f=B.lathe(0,0,[(.02,0),(R*.72,.03),(R*1.03,H_*.30),(R*.98,H_*.55),(R*.72,H_*.82),(R*.80,H_),(R*.72,H_),(R*.62,H_*.84)],30);k.add(([(x*(1+.05*math.sin(5*math.atan2(y,x)+z*9)),y*(1+.05*math.sin(5*math.atan2(y,x)+z*9)),z) for x,y,z in v],f[:-1]),le)
    for i in range(26):a,b=i*TAU/26,(i+1)*TAU/26;k.add(B.tube((math.cos(a)*R*.80,math.sin(a)*R*.80,H_),(math.cos(b)*R*.80,math.sin(b)*R*.80,H_),.016,n=7),wood())
    k.add(B.tube((-R*.8,0,H_),(R*.8,0,H_),.014,n=7),wood());o=k.build('bag',True);w=B.mesh('bagw',*B.lathe(0,0,[(R*.66,H_*.90),(.001,H_*.905)],24),tankwater('potw',3.),True);w.parent=o;return o,w
def ropem():return B.plain('rope','#b8965e',.95,bump=.6,scale=60)
def rod(fa,fb_,n,r=.011,mat=None,name='rope'):
    """a straight rope between two moving points fa(frame), fb_(frame)"""
    o=B.mesh(name,*B.tube((0,0,0),(0,0,1),r,n=8),mat or ropem(),True);o.rotation_mode='QUATERNION'
    for f in range(1,n+1):
        a,b=V(fa(f)),V(fb_(f));o.location=a;o.rotation_quaternion=(b-a).to_track_quat('Z','Y');o.scale=(1,1,max(.001,(b-a).length))
        for p in('location','rotation_quaternion','scale'):o.keyframe_insert(p,frame=f)
    return o
def key(o,f,loc=None,rot=None,sc=None,hide=None):
    f=int(f)
    if loc is not None:o.location=loc;o.keyframe_insert('location',frame=f)
    if rot is not None:o.rotation_euler=rot;o.keyframe_insert('rotation_euler',frame=f)
    if sc is not None:o.scale=(sc,)*3 if not hasattr(sc,'__len__') else sc;o.keyframe_insert('scale',frame=f)
    if hide is not None:o.hide_render=hide;o.keyframe_insert('hide_render',frame=f)
def pour(name,a,b,r,n,on,mat=None,speed=3.,arc=.0,foam=1.):
    """a falling stream of water from a to b; on=[(frame, 0..1)] thickness"""
    a,b=V(a),V(b);p=[a.lerp(b,t)+V((0,0,arc*4*t*(1-t))) for t in np.linspace(0,1,16)];g=[V((a.x+(b.x-a.x)*t**.75,a.y+(b.y-a.y)*t**.75,a.z+(b.z-a.z)*t**1.35)) for t in np.linspace(0,1,16)];m=mat or flowmat('pour'+name,3.,foam,cols=('#0d5f63','#5fb0a8','#f2faf0'),emit=.10);o=sweep(name,g,[r*(1.15-.45*t) for t in np.linspace(0,1,16)],m,10);run(m,n,speed);o.visible_shadow=False;c=(a+b)/2;fr=m.node_tree.nodes['front'];L=o['len']
    ks=[(f,(L+1) if k>0 else -1.) for f,k in on];out=[]
    for (f,k),(f2,k2) in zip(on,on[1:]+[(n+1,on[-1][1])]):out.append((f,(L+1)*(k>0)-1.*(k<=0)))
    ks=[]
    for i,(f,k) in enumerate(out):
        if i and f-1>out[i-1][0]:ks.append((f-1,out[i-1][1]))
        ks.append((f,k))
    keyval(m,'front',ks+[(max(n+1,ks[-1][0]+1),ks[-1][1])]);return o
# =====================================================================  the far river
def mounts(X,Y,s=3):
    a=0.;b=1.;x,y=X/2600.,Y/2600.
    for i in range(8):q=1-np.abs(2*noise3(x,y,0*x,s+i)-1);a=a+b*q**1.6;b*=.5;x,y=x*1.62-y*1.18+3.1,x*1.18+y*1.62+1.7
    return a/1.5

def torus(R_=1.,r=.03,n=44,m=6):
    v=[((R_+r*math.cos(b))*math.cos(a),(R_+r*math.cos(b))*math.sin(a),r*math.sin(b)) for a in np.arange(n)*TAU/n for b in np.arange(m)*TAU/m];return v,[(i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m) for i in range(n) for j in range(m)]
