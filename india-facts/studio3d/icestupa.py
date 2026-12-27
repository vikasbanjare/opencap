"""Ice stupas of Ladakh: every model for the film. 1 unit = 1 m, village floor at z=0, +y is up the valley, cameras look to +y.
Land, mountains and ice are numpy height fields; water, spray and growth are shaders and geometry nodes, so nothing is simulated."""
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
def _n2(x,y,s):
    i,j=np.floor(x),np.floor(y);u,v=x-i,y-j;U=u*u*u*(u*(u*6-15)+10);W=v*v*v*(v*(v*6-15)+10);dU=30*u*u*(u*(u-2)+1);dW=30*v*v*(v*(v-2)+1);z=np.zeros_like(i);a,b,c,d=_hash(i,j,z,s),_hash(i+1,j,z,s),_hash(i,j+1,z,s),_hash(i+1,j+1,z,s);k=a-b-c+d
    return a+(b-a)*U+(c-a)*W+k*U*W,dU*((b-a)+k*W),dW*((c-a)+k*U)
def eroded(x,y,o=9,s=0,sharp=.55):
    """mountain noise 0..about 1: slopes smooth, ridges stay sharp, gullies run down the sides"""
    a=0.;b=1.;dx=dy=0.
    for i in range(o):
        n,u,v=_n2(x,y,s+i);r=1-np.abs(2*n-1);n=n*(1-sharp)+r*sharp;dx=dx+u*b*1.0;dy=dy+v*b*1.0;a=a+b*n/(1+.55*(dx*dx+dy*dy));b*=.5;x,y=x*1.6-y*1.2+7.7,x*1.2+y*1.6+2.3
    return a/1.35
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
# =====================================================================  light
SKY=('#0639ab','#3f8ae0');HAZE='#b9d4ee'
def day(elev=46,az=228,strength=5.2,fill=.55,sky=SKY,haze=HAZE):return B.day(elev,az,strength,sky=sky,fill=fill,haze=haze)
def sunvec(o):return (o.rotation_euler.to_matrix()@V((0,0,1))).normalized()
def night(az=140,elev=46,strength=2.1,fill=.5,moon=None,stars=True,dusk=False):
    """moonlit ultramarine, stars; moon=(az from +y to +x in degrees, height in degrees) puts the disc in the picture"""
    s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;nt=w.node_tree;L=nt.links.new;bg=nt.nodes['Background'];c=B._n(nt,'ShaderNodeTexCoord');sp=B._n(nt,'ShaderNodeSeparateXYZ');L(c.outputs['Generated'],sp.inputs[0]);r=B._n(nt,'ShaderNodeValToRGB');e=r.color_ramp.elements
    st=((0,'#4a78c8'),(.22,'#1c449c'),(.8,'#0a1f63')) if not dusk else ((0,'#f0a878'),(.10,'#c987a8'),(.26,'#5566b8'),(.8,'#14286f'))
    e[0].position=0;e[0].color=B.rgb(st[0][1]);e[1].position=st[-1][0];e[1].color=B.rgb(st[-1][1])
    for p,h in st[1:-1]:e.new(p).color=B.rgb(h)
    L(sp.outputs[2],r.inputs[0]);col=r.outputs[0]
    if stars:
        for sc,th,am in((90,.045,3.2),(190,.05,1.5)):
            v=B._n(nt,'ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=sc;L(c.outputs['Generated'],v.inputs['Vector']);d=N(nt,v.outputs['Distance']);wn=B._n(nt,'ShaderNodeSeparateColor');L(v.outputs['Color'],wn.inputs[0]);q=(d.lt(th*2.2 if not dusk else th*1.6))*(N(nt,wn.outputs[0]).gt(.72 if not dusk else .93))*(N(nt,wn.outputs[1])*am+.4)
            m=B._n(nt,'ShaderNodeMix',data_type='RGBA',blend_type='ADD');m.inputs[0].default_value=1;L(col,m.inputs[6]);cc=B._n(nt,'ShaderNodeCombineColor');[L(q.k,cc.inputs[i]) for i in range(3)];L(cc.outputs[0],m.inputs[7]);col=m.outputs[2]
    lp=B._n(nt,'ShaderNodeLightPath');m2=B._n(nt,'ShaderNodeMix',data_type='RGBA');L(lp.outputs['Is Camera Ray'],m2.inputs[0]);m2.inputs[6].default_value=B.rgb('#5b83d6') if not dusk else B.rgb('#8a8fd0');L(col,m2.inputs[7]);L(m2.outputs[2],bg.inputs[0]);bg.inputs[1].default_value=fill
    d=bpy.data.lights.new('moon','SUN');d.energy=strength;d.angle=.012;d.color=(.62,.78,1) if not dusk else (1,.72,.55);o=B.link(bpy.data.objects.new('moon',d));a=math.radians(az);el=math.radians(elev);o.rotation_euler=V((math.sin(a)*math.cos(el),math.cos(a)*math.cos(el),math.sin(el))).to_track_quat('Z','Y').to_euler()
    if moon:
        a,h=[math.radians(q) for q in moon];p=V((math.sin(a)*math.cos(h),math.cos(a)*math.cos(h),math.sin(h)))*9000;q=B.mesh('moondisc',*B.ball(0,0,0,190,n=40,m=24),B.plain('moonm','#fff6dc',1,emit=3.),True);q.location=p;q.visible_shadow=False;return o,q
    return o
def air(D=30000,col='#86aee2',top=.86,e=.9):
    """blue distance: every material fades to the sky colour with distance from the camera"""
    for m in bpy.data.materials:
        if not m.use_nodes or m.get('air') or m.name.startswith(('moonm','ray','puff','levelm')):continue
        nt=m.node_tree;o=[x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'][0]
        if not o.inputs[0].links:continue
        s=o.inputs[0].links[0].from_socket;c=B._n(nt,'ShaderNodeCameraData');f=(N(nt,c.outputs['View Distance'])*(-1./D))._('EXPONENT');f=(1.-f)*top;em=B._n(nt,'ShaderNodeEmission');em.inputs[0].default_value=B.rgb(col);em.inputs[1].default_value=e;mx=B._n(nt,'ShaderNodeMixShader');nt.links.new(f.k,mx.inputs[0]);nt.links.new(s,mx.inputs[1]);nt.links.new(em.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],o.inputs[0]);m['air']=1
# =====================================================================  land
MODE='valley'        # 'valley' the village floor; 'high' a shelf 60 m above the village, which lies ahead; 'bank' an 8 m bank on the left with the stream on top
def STREAM(y):
    y=np.asarray(y,float)
    if MODE=='high':return -2.6+.5*np.sin(y*.35)-.05*np.maximum(y,0)
    if MODE=='bank':return -10.2+.4*np.sin(y*.3)
    return -46+13*np.sin(y*.017)+5*np.sin(y*.045+1)
def hz(x,y):
    """valley floor: flat stage round (0,0), climbing gently to the north, hills on both sides, a stream bed on the left"""
    x=np.asarray(x,float);y=np.asarray(y,float);r=np.hypot(x,y);z=.055*np.maximum(y-45,0)+.03*np.minimum(y+60,0)*0;k=S(r,30,130);z=z+k*(1.6*fb(x*.012,y*.012,o=3,s=5))+.10*fb(x*.35,y*.35,o=3,s=9)*(.35+.65*k)
    w=np.maximum(np.abs(x+8)-(118+34*fb(x*.0,y*.007,o=3,s=21)),0);wl=.62*w*w/(w+55);z=z+wl*(1+.42*fb(x*.011,y*.011,o=6,s=31))+4*S(w,5,60)*fb(x*.04,y*.04,o=5,s=41)
    d=np.abs(x-STREAM(y))
    if MODE=='high':
        q=S(y,6,86);z=z*.35-62*q+q*(1-q)*18*fb(x*.05,y*.05,o=5,s=61)+S(np.abs(x)-7,0,40)*(1-q)*14*(.6+.5*fb(x*.04,y*.04,o=4,s=62));return z-.75*(1-S(d,.9,2.3))
    if MODE=='bank':
        q=1-S(x+.5*fb(x*.3,y*.3,o=3,s=63),-7.6,-.8);q=q*(1-S(y,70,230));z=z*(1-.8*q)+8*q+.35*q*(1-q)*4*fb(x*.7,y*.7,o=4,s=64);return z-.75*(1-S(d,.9,2.0))
    return z-1.25*(1-S(d,1.6,5.2))
h=lambda x,y:float(hz(x,y))
def P3(x,y,dz=0.):return (x,y,h(x,y)+dz)
PAL=dict(winter=('#4f4348','#77676a','#a08d88'),april=('#6f5a48','#957a62','#b99c80'),summer=('#6a5d50','#948069','#bba585'))
def landmat(season='winter',snow=.0):
    s=Sh('land_'+season);p=s.pos();x,y,z=s.xyz(p);n=s.noise(p,.055,9,.62);f=s.noise(p,2.3,7,.65);g=s.noise(p,14,4,.6);c=s.ramp(n*.62+f*.30+g*.10,(.36,PAL[season][0]),(.5,PAL[season][1]),(.66,PAL[season][2]));nz=s.xyz(s.g.outputs['Normal'])[2]
    c=s.mix(1-nz.ss(.72,.92),c,s.ramp(s.noise(s.vec(x*.3,y*.3,z*2.2),.5,8,.65),(.35,'#5c5466'),(.52,'#857b8e'),(.68,'#b0a5b2')))
    if season=='summer':gn=s.noise(p,.09,6,.6).ss(.50,.62)*nz.ss(.9,.97);c=s.mix(gn*.75,c,s.ramp(f,(.35,'#4d6a2a'),(.65,'#8fa24a')))
    if snow:
        sv=s.val('snow',snow);m=(s.noise(p,.10,8,.66)+(f-.5)*.35).ss(sv*-.3+.63,sv*-.3+.67)*nz.ss(.80,.95);c=s.mix(m,c,'#f1f6ff');s.set(Roughness=.9-m*.35)
    else:s.set(Roughness=.92)
    s.set(Base_Color=c,Specular_IOR_Level=.25);s.bump(f*.7+g*.35+n*2,.75,.10);return s.done()
def land(cx=0,cy=0,season='winter',snow=.35,near=26,fine=.4,far=True,deco=1.,seed=1,view=0.,back=.35):
    """nested grids round (cx,cy): fine near the camera's subject, coarse far away, then the mountains"""
    m=landmat(season,snow);lv=[(near,fine),(150,2.0),(950,11.)];out=[]
    for i,(R,st) in enumerate(lv):
        n=int(2*R/st)+1;a=cx+np.linspace(-R,R,n);b=cy+np.linspace(-R,R,n) if i<2 else cy+np.linspace(-R*back,R*(2-back),n);X,Y=np.meshgrid(a,b);Z=hz(X,Y)
        if i:                                    # duck under the finer level
            r0,s0=lv[i-1];ins=(np.abs(X-cx)<r0-st*1.05)&(np.abs(Y-cy)<r0-st*1.05) if i==1 else (np.abs(X-cx)<r0-st)&(np.abs(Y-cy)<r0-st);Z=np.where(ins,Z-(.35 if i==1 else 6.),Z-.0)
        out.append(fastmesh('land%d'%i,np.stack([X,Y,Z],-1).reshape(-1,3),gridf(n,n),m))
    if deco:
        r=random.Random(seed);st=B.stones(6,8,rockm(),.5);pt=[]
        for k in range(int(900*deco)):
            q=near*1.6*math.sqrt(r.random());a=r.uniform(0,TAU);x,y=cx+math.cos(a)*q,cy+math.sin(a)*q
            if abs(x-float(STREAM(y)))>1.5:pt.append((x,y,h(x,y)))
        B.scatter(st,pt,'pebbles',.05,.34,seed);tf=drytufts(5,seed) if season!='summer' else B.tufts(5);pt=[]
        for k in range(int(420*deco*(1 if season!='summer' else 4))):
            q=near*1.3*math.sqrt(r.random());a=r.uniform(0,TAU);x,y=cx+math.cos(a)*q,cy+math.sin(a)*q
            if abs(x-float(STREAM(y)))>2.4:pt.append((x,y,h(x,y)-.02))
        B.scatter(tf,pt,'grass',.5,1.1,seed+1)
        q=B.stones(4,14,rockm(),.5);pt=[]                    # boulders and low thorn bushes further out, so no slope is ever bare
        for k in range(int(1500*deco)):
            u=near*1.2+(170-near)*r.random()**1.3;a=r.uniform(0,TAU);x,y=cx+math.cos(a)*u,cy+math.sin(a)*u
            if abs(x-float(STREAM(y)))>2.4:pt.append((x,y,h(x,y)-.05))
        B.scatter(q,pt[::2],'boulders',.25,1.5,seed+5);B.scatter(bushes(4,'#7d6a4a' if season!='summer' else '#6d8a3a'),pt[1::2],'bushes',.6,1.7,seed+6)
    if far:mountains(season,view=view)
    return out
def rockm():
    if 'rockm' in B._M:return B._M['rockm']
    s=Sh('rockm');p=s.pos();n=s.noise(p,1.7,8,.62);s.set(Base_Color=s.ramp(n,(.33,'#5d5563'),(.5,'#8b8292'),(.68,'#bcb1b6')),Roughness=.9,Specular_IOR_Level=.3);s.bump(n,.6,.05);return s.done()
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
_MT={}
def mountains(season='winter',view=0.,seed=3,snowline=820,step=17.,hmax=2350,col=None):
    """the Ladakh range: 9 km wide, 10 km deep, peaks about 2,000 m above the village, a valley left open in the middle"""
    key=(seed,step,hmax)
    if key not in _MT:
        nx=int(9600/step);ny=int(9800/step);X,Y=np.meshgrid(np.linspace(-4800,4800,nx),np.linspace(640,10400,ny));wx=X+260*fb(X*.0007,Y*.0007,o=3,s=71);wy=Y+260*fb(X*.0007,Y*.0007,o=3,s=81)
        e=eroded(wx/2300+5.3,wy/2300+1.9,10,seed,.62);mid=130*np.sin(Y*.0011+1);val=np.maximum(S(np.abs(X-mid),60+Y*.03,900+Y*.16),.92*S(Y,4300,7000));fr=S(Y,640,2600);en=(.16+.84*S(Y,1200,7600))*(.10+.90*val)
        Z=hz(np.clip(X,-900,900),np.minimum(Y,1500))*(1-fr)+.04*Y*fr+hmax*en*(e**1.25)*1.25*S(Y,600,1900)-14;_MT[key]=(np.stack([X,Y,Z],-1).reshape(-1,3),gridf(nx,ny))
    v,f=_MT[key];s=Sh('mtn');p=s.pos();x,y,z=s.xyz(p);nz=s.xyz(s.g.outputs['Normal'])[2];big=s.noise(p,.0022,8,.6);st=s.noise(s.vec(x*.25,y*.25,z*1.6),.018,9,.68,.6);fn=s.noise(p,.03,8,.66)
    c=s.ramp(st*.7+fn*.3,(.34,'#2f2a40'),(.46,'#574e69'),(.57,'#7d7088'),(.70,'#a8979f'));c=s.mix(big.ss(.48,.66)*.55,c,'#8a6f6b')
    sl=s.val('sl',snowline*(1 if season=='winter' else 1.5));sn=(z+(big-.5)*1100+(fn-.5)*600).ss(sl-60.,sl+160.)*(nz+(fn-.5)*.5).ss(.50,.64);c=s.mix(sn,c,'#f6faff');s.set(Base_Color=c,Roughness=.92-sn*.3,Specular_IOR_Level=.2);s.bump(fn*.8+st,.9,9.);o=fastmesh('mtn',v,f,s.done(),col=col);o.rotation_euler=(0,0,math.radians(-view));return o
# =====================================================================  water, pipe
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
def watermat(name='water',cols=('#0b4f86','#2b8fc4','#e8f7ff'),scale=1.,alpha=1.,foam=.5,emit=.0):
    """running water: ripples and foam slide along u. keyval(m,'t',..) moves it, keyval(m,'front',..) is how far it has come (metres)"""
    if name in B._M:return B._M[name]
    s=Sh(name);u=s.attr('u');v=s.attr('v');t=s.val('t',0.);fr=s.val('front',1e5);a=(u-t)*scale;p=s.vec(a,v*1.3*scale,t*.25);n1=s.noise(p,1.5,5,.6,.8);n2=s.noise(s.vec(a*.45,v*2.6*scale,t*.4),2.6,6,.65,1.);fm=(n2+v.abs()*.10).ss(.57,.70)*foam;c=s.ramp(n1,(.32,cols[0]),(.66,cols[1]));c=s.mix(fm,c,cols[2]);head=((fr-u).abs()*1.).ss(.5,.0)*0.7;c=s.mix(head,c,cols[2])
    s.set(Base_Color=c,Roughness=.10+fm*.5,Specular_IOR_Level=.6,Alpha=(u+(n2-.5)*.6).lt(fr)*alpha)
    if emit:s.set(Emission_Color=c,Emission_Strength=emit)
    s.bump(n1+n2*.7,.55,.05/scale);return s.done()
def runwater(m,n,speed=1.6,f0=1):keyval(m,'t',[(f0,0),(f0+n,speed*n/24)])
def stream(y0=-40,y1=320,w=3.2,n=100,speed=2.2,ice=True,name='stream'):
    ys=np.arange(y1,y0,-.25 if y1-y0<200 else -.8);pts=[(float(STREAM(y)),y,h(float(STREAM(y)),y)) for y in ys];m=watermat('streamw',scale=.9,foam=.75);o=ribbon(name,pts,w,m,.42,7);runwater(m,n,speed)
    if ice:                                      # ice shelves on both banks
        yf=np.arange(y1,y0,-.22) if y1-y0<200 else np.arange(y1,y0,-.6)
        for sd in(-1,1):
            q=[];W=[]
            for y in yf:x=float(STREAM(y))+sd*(w*.5+.16*math.sin(y*.9+sd)+.10*math.sin(y*2.3)+.05*math.sin(y*6.1+sd*2));q.append((x,y,h(float(STREAM(y)),y)+.43));W.append(.75+.18*math.sin(y*1.7+sd)+.10*math.sin(y*4.3)+.05*math.sin(y*9.7))
            ribbon('shelf',q,W,icemat('iceflat'),.02,5)
    return o
def blackpipe():return B.plain('pipeblk','#17181c',.38)
def glassm(name='clear',col='#bfe0fa',a=.05):
    """clear plastic: seen at the edges, open in the middle"""
    if name in B._M:return B._M[name]
    s=Sh(name);l=s.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.45;f=N(s.nt,l.outputs['Facing']);s.set(Base_Color=col,Roughness=.06,Specular_IOR_Level=.8,Alpha=(f**2.2)*.7+a);s.m.surface_render_method='BLENDED';return s.done()
def seepipe(pts,r,n,name='sp',front=None,speed=3.,scale=None,emit=.18):
    """see-through pipe with blue water inside. front=[(frame,metres),...]. returns shell, water, water material"""
    a=sweep(name,pts,r,glassm());m=watermat('w'+name,('#003a9e','#0a70dc','#9fd6ff'),scale or .25/r,foam=.45,emit=emit);w=sweep(name+'w',pts,r*.80,m)
    try:a.visible_shadow=False
    except Exception:pass
    runwater(m,n,speed)
    if front:keyval(m,'front',front)
    return a,w,m
def pipestand(x,y,z0,z1,r=.055,mat=None,nozzle=True):
    k=K();m=mat or blackpipe();k.add(B.tube((x,y,z0),(x,y,z1),r,n=16),m);st=B.plain('brass','#b98a3e',.3,.9)
    for z in((z1-.45,z0+1.2) if z1-z0>2 else ()):k.add(B.tube((x,y,z),(x,y,z+.09),r*1.35,n=16),m)
    if nozzle:k.add(B.tube((x,y,z1),(x,y,z1+.10),r*1.25,r*1.1,16),st).add(B.tube((x,y,z1+.10),(x,y,z1+.24),r*1.05,r*.55,16),st)
    return k.build('stand',True)
# =====================================================================  spray
def fountain(x,y,z,H_=3.,spread=.35,n=2600,size=.017,wind=(.25,0.),cone=None,on=None,seed=1,stretch=.03,white=.45,slow=1.,name='jet',col='#eaf6ff',emit=.32):
    """jet that rises H_ metres above (x,y,z) and falls as drops. cone=(top_z,base_z,R): drops vanish when they meet it.
    on=[(frame,0..1),...] opens and closes the valve. Drops turn from clear blue to white as they freeze (share `white` of the flight)."""
    ng=bpy.data.node_groups.new(name,'GeometryNodeTree');ng.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');nw=ng.nodes.new;L=ng.links.new
    def vv(nm,v):q=nw('ShaderNodeValue');q.name=nm;q.outputs[0].default_value=v;return N(ng,q.outputs[0])
    def rnd(a,b,s):q=nw('FunctionNodeRandomValue');q.data_type='FLOAT';sk=[i for i in q.inputs if i.enabled];sk[0].default_value=a;sk[1].default_value=b;sk[-1].default_value=s+seed*20;return N(ng,[o for o in q.outputs if o.enabled][0])
    def vec(a,b,c):
        q=nw('ShaderNodeCombineXYZ')
        for i,k in enumerate((a,b,c)):_in(ng,q.inputs[i],k)
        return q.outputs[0]
    sec=N(ng,nw('GeometryNodeInputSceneTime').outputs[0])*(1/slow);o_=vv('on',1.);h1=rnd(.62,1.,1)*H_*o_;vz=((h1*19.62).max(.01)).sqrt();fall=(H_ if not cone else (z-cone[1])*1.0);T=vz/9.81+(((h1+fall)*2)/9.81).max(.01).sqrt();T0=math.sqrt(2*H_*.8/9.81)+math.sqrt(2*(H_*.8+fall)/9.81);ph=(sec/T0+rnd(0,1,2)).fr();t=ph*T
    a=rnd(0,TAU,3);q=(rnd(0,1,4)**.6)*spread*rnd(.7,1.3,9);vx=a.cos()*q*vz*.34+wind[0]*t*.5;vy=a.sin()*q*vz*.34+wind[1]*t*.5;px=vx*t;py=vy*t;pz=vz*t-t*t*4.905;vzz=vz-t*9.81
    sc=((rnd(0,1,5)**2.2)*1.05+.32)*size*(ph.ss(0.,.05))*(1-ph.ss(.94,1.))*o_.gt(.03)
    if cone:rr=(px*px+py*py).sqrt();sf=(1-rr/cone[2])*(cone[0]-cone[1])+cone[1]-z;sc=sc*pz.gt(sf-.05)
    pn=nw('GeometryNodePoints');pn.inputs[0].default_value=n;L(vec(px,py,pz),pn.inputs['Position']);ic=nw('GeometryNodeMeshIcoSphere');ic.inputs['Subdivisions'].default_value=1;al=nw('FunctionNodeAlignRotationToVector');al.axis='Z';L(vec(vx,vy,vzz),al.inputs['Vector']);iop=nw('GeometryNodeInstanceOnPoints');L(pn.outputs[0],iop.inputs['Points']);L(ic.outputs[0],iop.inputs['Instance']);L(al.outputs[0],iop.inputs['Rotation']);sp=(vx*vx+vy*vy+vzz*vzz).sqrt();L(vec(sc,sc,sc*(1+sp*stretch/size*.10)),iop.inputs['Scale'])
    sa=nw('GeometryNodeStoreNamedAttribute');sa.data_type='FLOAT';sa.domain='INSTANCE';L(iop.outputs[0],sa.inputs['Geometry']);sa.inputs['Name'].default_value='ph';_in(ng,[i for i in sa.inputs if i.enabled][-1],ph)
    s=Sh('drop'+name);p=s.attr('ph','INSTANCER');c=s.mix(p.ss(white-.2,white+.15),'#7cc4f2',col);s.set(Base_Color=c,Roughness=.15,Emission_Color=c,Emission_Strength=emit);mt=s.done();sm=nw('GeometryNodeSetMaterial');sm.inputs['Material'].default_value=mt;L(sa.outputs[0],sm.inputs['Geometry']);go=nw('NodeGroupOutput');L(sm.outputs[0],go.inputs[0])
    me=bpy.data.meshes.new(name);o=B.link(bpy.data.objects.new(name,me));md=o.modifiers.new('g','NODES');md.node_group=ng;o.location=(x,y,z)
    try:o.visible_shadow=False
    except Exception:pass
    if on:keyval(ng,'on',on)
    # the solid core of the jet
    zz=np.linspace(0,1,40);r0=.02+size*.9;prof=r0*(1+zz*3.2)*(1-.55*S(zz,.72,1));cp=[(wind[0]*.12*q*q*H_*.3,0,q*H_*.86) for q in zz];cm=watermat('core'+name,('#8fd0f6','#d6efff','#ffffff'),2.2/max(.3,H_**.5),.82,1.,emit);co=sweep('core',cp,prof,cm,12);co.location=(x,y,z);runwater(cm,300,7./slow)
    try:co.visible_shadow=False
    except Exception:pass
    if on:
        for f,k in on:co.scale=(1 if k>.03 else .001,1 if k>.03 else .001,max(k,.001));co.keyframe_insert('scale',frame=f)
        linear(co)
    return o,co
def mist(x,y,z,R=1.4,n=16,f0=1,f1=100,rise=.5,a=.10,col='#f2f8ff',seed=3,drift=(.6,.1),emit=.25,s0=.6,pre=True):
    """soft white puffs that grow and thin out"""
    r=random.Random(seed);s=Sh('puff%d'%seed);l=s.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.35;f=N(s.nt,l.outputs['Facing']);al=(1-f.ss(.0,.85))*a;s.set(Base_Color=col,Roughness=1.,Emission_Color=col,Emission_Strength=emit,Alpha=al);s.m.surface_render_method='BLENDED';q=B._hide(B.mesh('puff',*B.ball(0,0,0,1,n=16,m=10),s.done(),True));L=48
    for i in range(n):
        o=B.link(bpy.data.objects.new('puffo',q.data));st=(f0-L if pre else f0)+int(i*(L*1.0)/n);p=V((x,y,z))+V((r.uniform(-1,1)*R*.6,r.uniform(-1,1)*R*.6,r.uniform(-.3,.3)*R));o.visible_shadow=False
        while st<f1:
            for k,(e,m) in enumerate(((.02,0),(.55,.5),(1.,1.))):
                o.scale=(e*R*s0*(1 if k<2 else 1.3),)*3;o.location=p+V((drift[0]*m*2,drift[1]*m*2,rise*m*2));o.keyframe_insert('scale',frame=st+int(L*k/2.2));o.keyframe_insert('location',frame=st+int(L*k/2.2))
            if not pre:o.scale=(.001,)*3;o.keyframe_insert('scale',frame=1)
            o.scale=(.001,)*3;o.keyframe_insert('scale',frame=st+L-1);st+=L
# =====================================================================  ice
def icemat(name='ice',deep='#1f86c9',mid='#8fcdf0',light='#f4fbff',scale=1.,frost=.32):
    """glacier ice: deep blue in the hollows, white on the ribs, light coming through the thin edges"""
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();x,y,z=s.xyz(p);cv=s.attr('cav');n=s.noise(p,1.1*scale,7,.6);v=s.noise(s.vec(x*2.4,y*2.4,z*.35),2.2*scale,6,.62);ly=s.noise(s.vec(x*.2,y*.2,z*3.2),1.2*scale,5,.6);k=cv*.55+v*.35+n*.25+ly*.12
    c=s.ramp(k,(.36,deep),(.56,mid),(.80,light));nz=s.xyz(s.g.outputs['Normal'])[2];c=s.mix((nz+(n-.5)*.8).ss(.62,.95)*frost,c,'#ffffff')
    l=s.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.4;f=N(s.nt,l.outputs['Facing']);s.set(Base_Color=c,Roughness=.13+n*.25,Specular_IOR_Level=.62,Subsurface_Weight=.55,Subsurface_Scale=.35,Coat_Weight=.35,Coat_Roughness=.08,Emission_Color=s.mix(.5,c,'#58b4ee'),Emission_Strength=(f**2.)*.26+.03);s.b.inputs['Subsurface Radius'].default_value=(.35,.8,1.)
    s.bump(v*1.0+n*.5,.45,.06/scale);return s.done()
def _stupa(H_,R,na,nz,seed=1,melt=0.,rib=1.,led=1.):
    """rows of rings -> verts and the hollow value"""
    a=np.arange(na)*TAU/na+math.pi/2;u=np.linspace(0,1,nz);A,U=np.meshgrid(a,u);ca,sa=np.cos(A),np.sin(A);z=U*H_;e=1-U;pr=e**1.12*.80+e**.5*.16+.04*(1-S(U,.93,1));w=1-S(U,.90,1.)*.75
    zz=z/max(H_,.1)*6;lo=fb(ca*1.3+9,sa*1.3,zz*.35,3,seed);lob=fb(ca*3.1,sa*3.1+4,zz*.5,3,seed+3)
    k=zz*1.15+lob*.9;saw=1-(k-np.floor(k));saw=saw**1.6*S(k-np.floor(k),0,.10)                # ledges: thick at the bottom of each skirt
    rf=9+3*0;r1=noise3(ca*rf,sa*rf,zz*.22,seed+7);r1=1-np.abs(2*r1-1);r2=noise3(ca*rf*2.7,sa*rf*2.7,zz*.30,seed+8);r2=1-np.abs(2*r2-1);ribs=(r1**1.6*.65+r2**1.5*.35)
    g=(1-melt);d=.13*lo+.05*lob+led*(.085*saw)*(1-.55*melt)+rib*.105*(ribs-.45)*(.35+.65*g)-melt*.12*np.maximum(fb(ca*2.1,sa*2.1,zz*.9,4,seed+11),0)
    r=R*pr*(1+d*w)+R*.03*(1-S(U,0,.05))*ribs;cav=np.clip(.30+.55*(ribs-.4)+.35*saw+.25*lo,0,1);v=np.stack([ca*r,sa*r,z-(.25*(1-S(U,0,.03)))],-1).reshape(-1,3);return v,cav.reshape(-1)
def stupa(x=0,y=0,z=0,stages=((6.,3.),),na=360,nz=150,seed=1,mat=None,name='stupa',melt=None,icicles=0,rib=1.):
    """ice cone. stages=[(height,base radius),...]: with more than one, stage(o,k,frame) moves through them. melt=[0..1 for each stage]"""
    ml=melt or [0]*len(stages);v,cav=_stupa(*stages[0],na,nz,seed,ml[0],rib);v=np.concatenate([v,[[0,0,stages[0][0]*1.004]]]);cav=np.r_[cav,.8];top=len(v)-1;f=gridf(na,nz,True);o=fastmesh(name,v,f,mat or icemat(),True,dict(cav=cav));o.location=(x,y,z)
    if len(stages)>1:
        o.shape_key_add(name='Basis')
        for i,q in enumerate(stages[1:]):w,_=_stupa(*q,na,nz,seed,ml[i+1],rib);w=np.concatenate([w,[[0,0,q[0]*1.004]]]);k=o.shape_key_add(name='s%d'%(i+1));k.data.foreach_set('co',w.astype(np.float32).ravel())
        ks=o.data.shape_keys;ks.use_relative=False
        for k in ks.key_blocks:k.interpolation='KEY_LINEAR'
    if icicles:
        q=[];w=v[:-1].reshape(nz,na,3);r=random.Random(seed);H_=stages[0][0];rr_=np.hypot(w[...,0],w[...,1]);j0=int(nz*.05);j1=int(nz*.88);ov=np.zeros((nz,na));ov[2:-2]=rr_[4:]-rr_[:-4]      # hang them under the lips of the ledges
        cand=np.argwhere(ov[j0:j1]>np.quantile(ov[j0:j1],.955));cand[:,0]+=j0;cand=cand.tolist();r.shuffle(cand)
        for j,a in cand[:icicles]:
            p=V(w[min(nz-1,j+3),a]);n=V((p.x,p.y,0)).normalized();L=H_*r.uniform(.014,.062)*(.6+.8*r.random());rr=L*r.uniform(.05,.085)+.004;t=p-n*rr*.8;e=[(t.x,t.y,t.z+L*.10),(t.x+n.x*L*.02,t.y+n.y*L*.02,t.z-L*.35),(t.x+n.x*L*.02,t.y+n.y*L*.02,t.z-L)];q.append(B.tube(e[0],e[1],rr,rr*.62,7));q.append(B.tube(e[1],e[2],rr*.62,rr*.05,7))
        c_=B.join_mesh('icic',q,icemat('icicle',mid='#b5dff6',scale=2.),True);c_.location=(x,y,z);o['ic']=c_.name;at_=c_.data.attributes.new('cav','FLOAT','POINT');at_.data.foreach_set('value',[.62]*len(c_.data.vertices))
    return o
def stage(o,k,frame=None):
    ks=o.data.shape_keys;ks.eval_time=k*10
    if frame is not None:ks.keyframe_insert('eval_time',frame=int(frame))
def stagekeys(o,ks,lin=True):
    for f,k in ks:stage(o,k,f)
    if lin:
        for cb in _bags(o.data.shape_keys.animation_data.action):
            for fc in cb.fcurves:
                for p in fc.keyframe_points:p.interpolation='LINEAR'
def section(H_,R,seed=1,rings=9,name='cut'):
    """cone cut open: the back half as ice and a flat face with one band for every night. keyval(m,'grow',..) 0..1 shows it freezing layer on layer"""
    na,nz=361,140;v,cav=_stupa(H_,R,720,nz,seed);v=v.reshape(nz,720,3);cav=cav.reshape(nz,720);a0=180;idx=np.arange(-180,181);w=v[:,idx%720];cw=cav[:,idx%720]
    # layer value of a point: size of the smaller similar cone that passes through it (all grow from the pipe foot)
    def lay(p):r=np.hypot(p[...,0],p[...,1]);return np.clip(.93*r/R+p[...,2]/H_,0,1.2)
    def mk(nm,face):
        s=Sh(nm);g=s.val('grow',1.);l=s.attr('lay');p=s.pos();n=s.noise(p,.9,6,.6);n2=s.noise(p,5.,5,.6);q=l+(n-.5)*.05
        if face:
            b=(q*rings).fr();c=s.ramp(b,(.0,'#0d5fae'),(.10,'#3f9fdc'),(.45,'#a9dcf6'),(.92,'#f7fcff'));c=s.mix(n2.ss(.55,.75)*.35,c,'#ffffff');s.set(Roughness=.18,Emission_Color=c,Emission_Strength=.16,Subsurface_Weight=.3)
        else:cc=s.attr('cav');c=s.ramp(cc*.6+n*.5,(.3,'#2a8fd0'),(.55,'#9ad3f2'),(.75,'#f4fbff'));s.set(Roughness=.2,Subsurface_Weight=.4)
        hd=((g-q).abs()).ss(.035,.0);c=s.mix(hd*.9,c,'#ffffff');s.set(Base_Color=c,Alpha=q.lt(g),Specular_IOR_Level=.6);s.bump(n2,.25,.03);return s.done()
    mb,mf=mk(name+'b',0),mk(name+'f',1);bk=fastmesh(name+'back',w.reshape(-1,3),gridf(361,nz),mb,True,dict(cav=cw.ravel(),lay=lay(w).ravel()));L_,R_=w[:,0],w[:,-1];k=np.linspace(0,1,60)[None,:,None];F=L_[:,None]*(1-k)+R_[:,None]*k;fc=fastmesh(name+'face',F.reshape(-1,3),gridf(60,nz)[:,::-1],mf,False,dict(lay=lay(F).ravel()));return bk,fc,mb,mf
def iceflat(x0,x1,y,d,z,mat=None,seed=2,name='sheet',th=.35):
    """a flat sheet of ice with a rounded, frozen edge"""
    nx=max(8,int((x1-x0)/.25));ny=max(8,int(d/.25));X,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y,y+d,ny));e=np.minimum(np.minimum(X-x0,x1-X),np.minimum(Y-y,y+d-Y));Z=z+th*S(e+.12*fb(X*.8,Y*.8,o=3,s=seed),0,.7)+.035*fb(X*.5,Y*.5,o=4,s=seed+1);return fastmesh(name,np.stack([X,Y,Z],-1).reshape(-1,3),gridf(nx,ny),mat or icemat('iceflat',deep='#2f90d2',mid='#7fc6ee',frost=.12),True,dict(cav=np.clip(.55+.5*fb(X*.35,Y*.35,o=4,s=seed+3),0,1).ravel()))
# =====================================================================  the village
def whitem():
    if 'white' in B._M:return B._M['white']
    s=Sh('white');p=s.pos();n=s.noise(p,1.1,7,.6);x,y,z=s.xyz(p);st=s.noise(s.vec(x*3,y*3,z*.25),1.2,6,.6);s.set(Base_Color=s.ramp(n*.5+st*.5,(.34,'#cbbfb0'),(.5,'#efe8dc'),(.66,'#fffdf7')),Roughness=.88);s.bump(n,.5,.05);return s.done()
def timber(c='#4a2c1c',n='timber'):return B.plain(n,c,.75,bump=.4,scale=12)
def drystone():
    if 'dryst' in B._M:return B._M['dryst']
    s=Sh('dryst');v=s.node('ShaderNodeTexVoronoi',feature='F1');p=s.pos();x,y,z=s.xyz(p);s.nt.links.new(s.vec(x,y,z*1.7),v.inputs['Vector']);v.inputs['Scale'].default_value=3.2;d=N(s.nt,v.outputs['Distance']);c=s.node('ShaderNodeSeparateColor');s.nt.links.new(v.outputs['Color'],c.inputs[0]);n=s.noise(p,7,5,.6);k=N(s.nt,c.outputs[0])*.6+n*.4;co=s.ramp(k,(.25,'#6b6170'),(.5,'#94889a'),(.8,'#c4b6b4'));co=s.mix(d.ss(.38,.62),co,'#3a3440');s.set(Base_Color=co,Roughness=.92);s.bump((d*-1.),1.,.10);return s.done()
def house(w=8.,d=6.5,fl=2,seed=1,hide=True,storey=2.8):
    """whitewashed Ladakhi house: sloping walls, flat roof with a dark edge of stacked twigs, timber windows with black frames, a balcony, a stone base"""
    r=random.Random(seed);k=K();wh,ti,dk,gl=whitem(),timber(),B.plain('winblk','#1d1512',.85),B.plain('winglass','#22384a',.12);tw=B.plain('twig','#5b3f2a',.95,bump=1.,scale=22);H_=fl*storey;t=.95;k.add(B.box(0,0,-.6,w+.1,d+.1,1.1),drystone());k.add(B.box(0,0,.45,w,d,H_-.45,t),wh);k.add(B.box(0,0,H_,w*t+.34,d*t+.34,.16),ti);k.add(B.box(0,0,H_+.16,w*t+.22,d*t+.22,.40),tw);k.add(B.box(0,0,H_+.10,w*t-.7,d*t-.7,.48),B.plain('mudroof','#a08a70',.95))
    k.add(B.box(w*.22,d*.12,H_+.5,1.6,1.3,1.0,.96),wh);k.add(B.box(w*.22,d*.12,H_+1.5,1.9,1.6,.14),ti);k.add(B.box(-w*.25,d*.18,H_+.5,1.9,.8,.55,.9),tw);k.add(B.box(-w*.12,-d*.20,H_+.5,.9,.9,.10),ti);k.add(B.tube((w*.02,d*.3,H_+.5),(w*.02,d*.3,H_+1.35),.10,n=8),dk)
    face=lambda z:-d/2*(1-(1-t)*(z-.45)/(H_-.45))
    def win(x,z,ww,hh,bal=False):
        y=face(z);k.add(B.box(x,y-.01,z-.14,ww+.42,.12,hh+.24,.90),dk);k.add(B.box(x,y-.06,z,ww,.10,hh),ti);k.add(B.box(x,y-.10,z+.08,ww-.16,.06,hh-.16),gl);nb=max(2,int(ww/.55))
        for i in range(nb+1):k.add(B.box(x-ww/2+.06+i*(ww-.12)/nb,y-.13,z+.04,.07,.06,hh-.08),ti)
        k.add(B.box(x,y-.13,z+hh*.62,ww-.1,.06,.06),ti);k.add(B.box(x,y-.14,z+hh+.10,ww+.60,.34,.10),ti);k.add(B.box(x,y-.10,z+hh+.20,ww+.46,.26,.09),wh)
        for i in range(int(ww/.28)+2):k.add(B.box(x-ww/2-.15+i*.28,y-.22,z+hh+.02,.09,.24,.08),B.plain('endred','#8c2f2a',.7))
        if bal:
            k.add(B.box(x,y-.45,z-.30,ww+.5,.9,.12),ti)
            for i in range(int(ww/.22)+2):k.add(B.box(x-ww/2-.15+i*.22,y-.86,z-.18,.06,.06,.62),ti)
            k.add(B.box(x,y-.86,z+.42,ww+.5,.09,.08),ti)
    for f in range(fl):
        z=f*storey+1.0
        if f==0:
            y=face(.5);k.add(B.box(-w*.02,y-.02,.0,1.55,.16,2.3,.92),dk);k.add(B.box(-w*.02,y-.08,.05,1.1,.12,2.0),B.plain('door','#7a3b22',.7,bump=.4,scale=9));k.add(B.box(-w*.02,y-.35,-.25,1.7,.7,.30),drystone())
            for x in(-w*.31,w*.29):win(x,z+.1,1.0,1.0)
        elif f==fl-1:win(0,z-.05,2.7,1.35,True);[win(x,z,1.0,1.15) for x in(-w*.34,w*.34)]
        else:[win(x,z,1.05,1.15) for x in(-w*.33,0,w*.33)]
    for x in(-w*.40,w*.40):                       # side windows
        pass
    for sd in(-1,1):
        for f in range(fl):k.add(B.box(sd*(w/2*(1-(1-t)*(f*storey+1.4)/H_)),.2,f*storey+1.1,.10,1.3,1.4,.95),dk);k.add(B.box(sd*(w/2*(1-(1-t)*(f*storey+1.4)/H_)+.02),.2,f*storey+1.25,.10,.9,1.0),gl)
    o=k.build('house%d'%seed);return B._hide(o) if hide else o
FLAG=('#2a62c8','#f4f2ec','#c22a34','#2f9a58','#f0b52a')
def flags(a,b,n=22,sag=.9,size=.34,f1=100,seed=1,name='flags'):
    """string of plain prayer flags (no marks), moving in the wind"""
    A,E=V(a),V(b);r=random.Random(seed);d=(E-A);hx=V((d.x,d.y,0)).normalized();sd=V((-hx.y,hx.x,0));m=[B.plain('flag%d'%i,c,.8) for i,c in enumerate(FLAG)];P=lambda t:A.lerp(E,t)-V((0,0,4*sag*t*(1-t)));k=K();pts=[tuple(P(i/24)) for i in range(25)]
    for p,q in zip(pts,pts[1:]):k.add(B.tube(p,q,.008,n=4),B.plain('cord','#efe6d6',.9))
    base=[];w=size
    for i in range(n):
        t=(i+.6)/(n+.2);c=P(t);v=[];f=[]
        for j in range(5):
            for g in range(4):v.append(tuple(c+hx*((g/3-.5)*w)+V((0,0,-j/4*w*1.15-.01))))
        f=[(j*4+g,j*4+g+1,j*4+g+5,j*4+g+4) for j in range(4) for g in range(3)];base+=[(k.n+q,i,q//4/4) for q in range(20)];k.add((v,f),m[i%5])
    o=k.build(name,True);o.shape_key_add(name='Basis');co=[p.co.copy() for p in o.data.vertices]
    for nm,ph in(('a',0.),('b',math.pi/2)):
        s=o.shape_key_add(name=nm)
        for q,i,j in base:s.data[q].co=co[q]+(sd*(.55*math.sin(j*3.4-ph+i*.9))+hx*.25*math.sin(j*2-ph+i*.7)+V((0,0,.22*j)))*j*w*.9
        for f in range(1,f1+2,3):s.value=.55+.0+.45*math.cos(f*.42-ph);s.keyframe_insert('value',frame=f)
    return o
def poplars(n=3,seed=4,leaf=None):
    """tall narrow poplars: bare in winter, leaf=hex colours for summer"""
    r=random.Random(seed);out=[];bk=B.plain('popbark','#9a8b80',.9,bump=.5,scale=8)
    for k in range(n):
        q=K();H_=r.uniform(8.5,11.5);q.add(B.tube((0,0,-.2),(0,0,H_*.55),.13,.075,7),bk);q.add(B.tube((0,0,H_*.55),(.05,0,H_),.075,.015,6),bk)
        for i in range(64):
            z=H_*(.16+.80*r.random());a=r.uniform(0,TAU);L=(1.9*(1-z/H_)+.5)*r.uniform(.7,1.1);e=(math.cos(a)*L*.30,math.sin(a)*L*.30,z+L*.95);q.add(B.tube((0,0,z),e,.026,.007,4),bk)
            for j in range(2):b=r.uniform(0,TAU);s=V((0,0,z)).lerp(V(e),.55+.2*j);q.add(B.tube(tuple(s),(s.x+math.cos(b)*.16,s.y+math.sin(b)*.16,s.z+.5),.010,.004,3),bk)
        if leaf:
            v=[];f=[]
            for i in range(2600):
                z=H_*(.17+.84*r.random()**.9);R=(.95*math.sin(min(1,(1.03-z/H_)*1.9)*1.57)+.05)*math.sqrt(r.random());a=r.uniform(0,TAU);c=V((math.cos(a)*R,math.sin(a)*R,z));u=V((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.4,1))).normalized();w=u.orthogonal().normalized();s=r.uniform(.07,.13);j=len(v);v+=[tuple(c-u*s),tuple(c+w*s*.7),tuple(c+u*s),tuple(c-w*s*.7)];f.append((j,j+1,j+2,j+3))
            half=len(f)//2;q.add((v,f[:half]),B.plain('leafa',leaf[0],.7));q.k=0;n0=len(v);v2,f2=v,f[half:];q.add((v2,f2),B.plain('leafb',leaf[1],.7))
        out.append(B._hide(q.build('poplar%d'%k,True)))
    return out
def apricot(n=2,seed=7,bloom=1.):
    """apricot trees in blossom: dark spreading branches, thousands of pale pink petals"""
    r=random.Random(seed);out=[];bk=B.plain('aprbark','#4d3a34',.9,bump=.6,scale=10);pk=[B.plain('bl%d'%i,c,.6,emit=.10,sss=.0) for i,c in enumerate(('#fff1f2','#f8c4cf','#f39bb0'))]
    for k in range(n):
        q=K();tips=[]
        def grow(p,d,L,rad_,lv):
            e=p+d*L;q.add(B.tube(tuple(p),tuple(e),rad_,rad_*.68,7 if lv<2 else 4),bk)
            if lv>=2:tips.append((p,e))
            if lv<4:
                for i in range(3 if lv<3 else 2):a=V((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.25,.75))).normalized();grow(e if i<2 else p.lerp(e,.65),(d*.75+a*.78).normalized(),L*r.uniform(.62,.82),rad_*.62,lv+1)
        grow(V((0,0,-.1)),V((r.uniform(-.12,.12),r.uniform(-.1,.1),1)).normalized(),1.35,.15,0)
        if bloom:
            G=[([],[]) for _ in pk]
            for p,e in tips:
                for i in range(int(17*bloom)):
                    c=p.lerp(e,r.random())+V((r.gauss(0,.085),r.gauss(0,.085),r.gauss(0,.085)));v,f=G[r.choice((0,0,0,1,1,2))];s=r.uniform(.028,.052)
                    for m in range(2):u=V((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-1,1))).normalized();w=u.orthogonal().normalized();j=len(v);v+=[tuple(c-u*s-w*s),tuple(c+u*s-w*s),tuple(c+u*s+w*s),tuple(c-u*s+w*s)];f.append((j,j+1,j+2,j+3))
            for (v,f),m in zip(G,pk):q.add((v,f),m)
        out.append(B._hide(q.build('apricot%d'%k,True)))
    return out
def wall(pts,H_=.9,w=.55,seed=1,mat=None,ground=True,rough=.10,name='wall'):
    """dry stone wall along points: a lumpy strip with loose stones on top"""
    p=[];
    for a,b in zip(pts,pts[1:]):
        n=max(1,int(math.dist(a[:2],b[:2])/.35));p+=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n)]
    p.append(tuple(pts[-1][:2]));p=np.array(p);t=np.gradient(p,axis=0);sd=np.stack([t[:,1],-t[:,0]],1);sd/=np.linalg.norm(sd,axis=1)[:,None]+1e-9;g=hz(p[:,0],p[:,1]) if ground else np.zeros(len(p));top=np.maximum(g,g)+H_+.10*fb(p[:,0]*1.3,p[:,1]*1.3,o=3,s=seed)
    pr=[(-1,0),(-.95,.35),(-.88,.72),(-.7,1),(0,1.06),(.7,1),(.88,.72),(.95,.35),(1,0)];v=[]
    for i in range(len(p)):
        for s_,k in pr:o=s_*w/2+rough*(noise3(p[i,0]*2.2+s_,p[i,1]*2.2,k*3,seed)-.5);v.append((p[i,0]+sd[i,0]*o,p[i,1]+sd[i,1]*o,g[i]-.35+(top[i]-g[i]+.35)*k))
    o=fastmesh(name,v,gridf(9,len(p)),mat or drystone(),False);r=random.Random(seed);st=B.stones(5,seed+3,rockm(),.5);B.scatter(st,[(float(p[i,0]),float(p[i,1]),float(top[i])) for i in range(0,len(p),2)],'cope',w*.35,w*.75,seed);return o
def furrow(name='soil',cols=('#4a3022','#73503a','#9c7354')):
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();n=s.noise(p,2.,7,.65);f=s.noise(p,11,5,.6);a=s.attr('fur');s.set(Base_Color=s.ramp(n*.4+f*.35+a*.28,(.30,cols[0]),(.5,cols[1]),(.72,cols[2])),Roughness=.95);s.bump(f+n,.8,.05);return s.done()
def field(x0,y0,w,d,z=None,mat=None,pitch=.55,fh=.09,name='field',seed=1,ang=0):
    """ploughed terrace: furrows run along y. returns (object, z)"""
    zt=max(h(x,y) for x in(x0,x0+w/2,x0+w) for y in(y0,y0+d/2,y0+d))+.06 if z is None else z;nx=int(w/(pitch/7));ny=max(4,int(d/.35));X,Y=np.meshgrid(np.linspace(x0,x0+w,nx),np.linspace(y0,y0+d,ny));q=.5+.5*np.cos((X-x0)*TAU/pitch+.5*fb(X*.3,Y*.3,o=2,s=seed));Z=zt+fh*q+.05*fb(X*2.4,Y*2.4,o=3,s=seed)*.8;Z=np.where((X<=x0)|(X>=x0+w)|(Y<=y0)|(Y>=y0+d),zt-1.2,Z);return fastmesh(name,np.stack([X,Y,Z],-1).reshape(-1,3),gridf(nx,ny),mat or furrow(),True,dict(fur=q.ravel())),zt
def barley(H_=.5,cols=('#4f8a2a','#7fb13a','#a8c94c'),seed=1,n=130,name='bar',ears=False):
    """1 m square of barley as one prototype with a growth key: grow(proto,[(frame,0..1)]). every instance grows with it"""
    r=random.Random(seed);k=K();P=[];ms=[B.plain(f'{name}{i}',c,.65) for i,c in enumerate(cols)]
    for i in range(n):
        x,y=r.uniform(-.5,.5),r.uniform(-.5,.5);q=H_*r.uniform(.7,1.1);d=r.uniform(0,TAU);b=r.uniform(.05,.22)*q;w=.011;dx,dy=math.cos(d)*w,math.sin(d)*w;bx,by=-math.sin(d)*b,math.cos(d)*b;v=[(x-dx,y-dy,0),(x+dx,y+dy,0),(x+dx*.8+bx*.35,y+dy*.8+by*.35,q*.6),(x-dx*.8+bx*.35,y-dy*.8+by*.35,q*.6),(x+bx,y+by,q)];k.add((v,[(0,1,2,3),(3,2,4)]),ms[i%len(ms)])
        if ears and i%2==0:k.add(B.tube((x+bx,y+by,q-.02),(x+bx*1.35,y+by*1.35,q+.09),.011,.005,5),B.plain('ear','#d8c56a',.7))
    o=k.build(name);o.shape_key_add(name='Basis');s=o.shape_key_add(name='low');s.value=0.
    for i,p in enumerate(o.data.vertices):s.data[i].co=(p.co.x,p.co.y,-.03+p.co.z*.02)
    return B._hide(o)
def grow(o,ks):
    s=o.data.shape_keys.key_blocks['low']
    for f,v in ks:s.value=1-v;s.keyframe_insert('value',frame=int(f))
def plant(proto,x0,y0,w,d,z,seed=1,step=.8,name='crop'):
    r=random.Random(seed);B.scatter([proto],[(x0+(i+.5)*step+r.uniform(-.1,.1),y0+(j+.5)*step+r.uniform(-.1,.1),z) for i in range(int(w/step)) for j in range(int(d/step))],name,.9,1.15,seed)
HOUSES=[(-20,62,8),(-9,70,-6),(4,64,4),(16,72,-10),(28,63,14),(-31,74,16),(38,78,-4),(9,86,6),(-14,88,-8),(24,92,3),(-2,101,-3),(40,97,10),(-26,104,6),(15,110,0)]
def village(n=100,season='winter',trees=True,at=(0,0),count=14,flag=True,smoke=True,seed=2,fields=False):
    """flat-roofed houses stepping up the slope behind the stage, poplars, walls, flags"""
    r=random.Random(seed);pr=[house(8,6.5,2,1),house(9.5,7,2,2),house(7,6,1,3),house(8.5,7,3,4)];c=B.col('village');dx,dy=at;out=[]
    for i,(x,y,a) in enumerate(HOUSES[:count]):
        x+=dx;y+=dy;o=bpy.data.objects.new('hs',pr[(0,1,3,0,1,2,0)[i%7]].data);o.location=(x,y,min(h(x-3,y-3),h(x+3,y-3),h(x,y))+.1);o.rotation_euler=(0,0,math.radians(a));c.objects.link(o);out.append(o)
    if trees:
        pp=poplars(3,seed,None if season!='summer' else ('#4f7a30','#86a848'));pt=[]
        for i in range(34):x=r.uniform(-44,48)+dx;y=r.uniform(52,118)+dy;pt.append((x,y)) if all(math.hypot(x-a[0]-dx,y-a[1]-dy)>6.5 for a in HOUSES) else None
        pt+=[(-35+i*2.3+dx,52+dy+.5*(i%2)) for i in range(7)]+[(20+i*2.2+dx,54+dy) for i in range(8)];B.scatter(pp,[(x,y,h(x,y)) for x,y in pt],'pops',.75,1.15,seed)
    wall([(-42+dx,50+dy),(-22+dx,48+dy),(-4+dx,51+dy),(18+dx,49+dy),(44+dx,52+dy)],1.0,.6,3)
    if flag and len(out)>4:
        a,b,c_=[out[i].location for i in(0,2,4)];flags(a+V((3.5,-3,6.6)),b+V((-3,-3,9.2)),26,1.8,.5,n,1);flags(b+V((3,-3,9.2)),c_+V((-3,-3,6.6)),26,1.8,.5,n,2,'flags2')
    return out
# =====================================================================  things
def domeframe(R=1.7,H_=2.5,seed=1,net=True):
    """dome of bent sticks with a net and thorn branches at the foot"""
    k=K();w=B.plain('stick','#8a623c',.85,bump=.5,scale=14);n=12
    for i in range(n):
        a=i*TAU/n;q=[V((math.cos(a)*R*math.cos(t),math.sin(a)*R*math.cos(t),H_*math.sin(t))) for t in np.linspace(0,1.45,9)]
        for p,e in zip(q,q[1:]):k.add(B.tube(tuple(p),tuple(e),.024,n=6),w)
    for z in(.18,.42,.66,.86):
        rr=R*math.sqrt(1-z*z)
        for i in range(24):a,b=i*TAU/24,(i+1)*TAU/24;k.add(B.tube((math.cos(a)*rr,math.sin(a)*rr,H_*z),(math.cos(b)*rr,math.sin(b)*rr,H_*z),.013,n=5),w)
    o=k.build('dome',True)
    if net:
        r=random.Random(seed);q=[]
        for i in range(330):
            a=r.uniform(0,TAU);t=r.uniform(.0,.75);p=V((math.cos(a)*R*math.cos(t)*1.04,math.sin(a)*R*math.cos(t)*1.04,H_*math.sin(t)));d=V((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.4,1))).normalized()*r.uniform(.25,.6);q.append(B.tube(tuple(p),tuple(p+d),.008,.003,4))
            for j in range(3):s=p+d*r.uniform(.3,.9);e=V((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-1,1))).normalized()*.13;q.append(B.tube(tuple(s),tuple(s+e),.004,.002,3))
        B.join_mesh('thorn',q,B.plain('thorn','#6a4a34',.9)).parent=o
    return o
def tanker(seed=0,hide=True):
    """10,000-litre water tanker, 7.4 m long, front to -y"""
    k=K();cab=B.plain('tkcab%d'%(seed%3),('#e88a1c','#1c9aa0','#c23040')[seed%3],.4);tk=B.plain('tktank','#dfe8ee',.35,.1);dk=B.plain('tyre','#1c1a1a',.9);gl=B.plain('glass','#20303c',.12);bl=B.plain('tkband','#1f74c4',.5)
    k.add(B.box(0,-2.75,.75,2.2,1.6,1.9,.94),cab);k.add(B.box(0,-3.54,1.55,1.9,.06,.85),gl);k.add(B.box(0,-3.60,.65,2.25,.18,.35),B.plain('bump','#d8d8d8',.4));k.add(B.box(0,1.0,.70,1.1,6.0,.22),dk)
    for s in(-.8,.8):k.add(B.box(s,-3.62,1.05,.28,.08,.2),B.plain('lamp','#fff2c8',.3,emit=.8))
    n=22;v=[];f=[]
    for j,(y,q) in enumerate(((-1.75,.0),(-1.75,.9),(-1.65,1.),(3.75,1.),(3.85,.9),(3.85,0))):
        for i in range(n):a=i*TAU/n;v.append((math.cos(a)*1.08*q,y,1.95+math.sin(a)*.86*q))
    f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(5) for i in range(n)];k.add((v,f),tk)
    for y in(-.6,1.0,2.6):k.add(([(math.cos(i*TAU/n)*1.095,y+q,1.95+math.sin(i*TAU/n)*.875) for q in(0,.10) for i in range(n)],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]),bl)
    k.add(B.tube((0,1,2.75),(0,1,2.95),.3,n=14),tk)
    for x in(-.95,.95):
        for y in(-2.6,1.6,2.8):k.add(B.tube((x-.16,y,.5),(x+.16,y,.5),.5,n=16),dk);k.add(B.tube((x-.18,y,.5),(x+.18,y,.5),.2,n=10),tk)
    o=k.build('tanker%d'%seed);return B._hide(o) if hide else o
def tower11():
    """an eleven-storey block, 3 m a storey, 33 m"""
    k=K();a,b,g=B.plain('flat','#efe2cc',.8),B.plain('flatb','#c8643c',.8),B.plain('flatw','#2c4a66',.12);ra=B.plain('rail','#f8f4ea',.6);W,D=11.,9.
    for i in range(11):
        z=i*3.;k.add(B.box(0,0,z,W,D,2.8),a);k.add(B.box(0,0,z+2.8,W+.3,D+.3,.2),b)
        for x in(-3.6,3.6):k.add(B.box(x,-D/2-.7,z,2.9,1.4,.16),b);k.add(B.box(x,-D/2-1.36,z+.16,2.9,.07,.9),ra);k.add(B.box(x,-D/2-.02,z+.2,2.3,.08,2.2),g)
        k.add(B.box(0,-D/2-.02,z+.9,1.7,.08,1.4),g)
        for y in(-2.6,0,2.6):
            for s in(-1,1):k.add(B.box(s*W/2,y,z+.9,.08,1.5,1.4),g)
    k.add(B.box(0,0,33,W*.98,D*.98,.12),b);k.add(B.box(0,1,33.1,2.8,2.6,0.25),a);return k.build('tower')
def footbridge(L=6.,w=2.2,H_=1.5):
    """small road bridge of timber and stone over a dry stream bed; runs along x"""
    k=K();ti=timber('#6b4a30','bridgewood');st=drystone()
    for s in(-1,1):k.add(B.box(s*(L/2+.45),0,-H_-.8,1.4,w+.7,H_+.8,.96),st)
    for y in(-w*.36,0,w*.36):k.add(B.tube((-L/2-.6,y,-.12),(L/2+.6,y,-.12),.13,n=10),ti)
    for i in range(int((L+1.4)/.26)):k.add(B.box(-L/2-.6+i*.26,0,0,.235,w,.075),ti)
    for s in(-1,1):
        for i in range(5):k.add(B.box(-L/2-.2+i*(L+.4)/4,s*(w/2-.06),.05,.10,.10,.95),ti)
        k.add(B.tube((-L/2-.3,s*(w/2-.06),.98),(L/2+.3,s*(w/2-.06),.98),.05,n=8),ti)
    return k.build('bridge')
def mast(H_=2.6):
    """weather mast: spinning cups, vane, a sensor shade, a grey box with a green lamp. returns (mast, cups, lamp material)"""
    k=K();m=B.plain('mastm','#c9d0d6',.35,.7);w=B.plain('mastw','#f4f6f8',.5);k.add(B.tube((0,0,0),(0,0,H_),.035,n=12),m)
    for a in range(3):q=a*TAU/3+.3;k.add(B.tube((math.cos(q)*.7,math.sin(q)*.7,0),(0,0,1.0),.018,n=7),m)
    k.add(B.box(0,-.10,1.15,.42,.18,.52),w);k.add(B.box(0,-.20,1.22,.34,.02,.38),B.plain('boxface','#dfe5ea',.5));k.add(B.tube((-.45,0,H_-.35),(.45,0,H_-.35),.018,n=8),m)
    for i in range(6):k.add(B.tube((-.42,0,H_-.75+i*.055),(-.42,0,H_-.73+i*.055),.10,.075,14),w)
    k.add(B.tube((-.42,0,H_-.75),(-.42,0,H_-.35),.012,n=6),m);k.add(B.tube((.42,0,H_-.35),(.42,0,H_-.10),.012,n=6),m);o=k.build('mast');c=K()
    for i in range(3):a=i*TAU/3;c.add(B.tube((0,0,0),(math.cos(a)*.20,math.sin(a)*.20,0),.008,n=6),m);c.add(B.ball(math.cos(a)*.21,math.sin(a)*.21,0,.055,n=12,m=8),B.plain('cup','#d8392c',.5))
    cu=c.build('cups',True);cu.location=(.42,0,H_-.10);cu.parent=o;l=B.plain('lampg','#39d67a',.3,emit=4.);q=B.mesh('lamp',*B.ball(0,0,0,.045,n=14,m=10),l,True);q.location=(.0,-.215,1.50);q.parent=o;return o,cu,q
def valve(r=.055,col='#c8322a',n=1):
    """gate valve on a pipe that runs along x, with a hand wheel on top. returns (body, wheel); turn wheel.rotation_euler.z"""
    s=r/.055;k=K();b=B.plain('valveb','#3f7fae',.45,.4);k.add(B.tube((-.16*s,0,0),(.16*s,0,0),.095*s,n=18),b)
    for x in(-.17,.17):k.add(B.tube(((x-.02)*s,0,0),((x+.02)*s,0,0),.13*s,n=18),b)
    k.add(B.tube((0,0,0),(0,0,.21*s),.06*s,n=14),b);k.add(B.tube((0,0,.2*s),(0,0,.34*s),.018*s,n=10),B.plain('stem','#d8dde2',.25,.9));o=k.build('valve',True);w=K();m=B.plain('wheel',col,.4);R=.15*s
    for i in range(24):a,c=i*TAU/24,(i+1)*TAU/24;w.add(B.tube((math.cos(a)*R,math.sin(a)*R,0),(math.cos(c)*R,math.sin(c)*R,0),.017*s,n=8),m)
    for i in range(5):a=i*TAU/5;w.add(B.tube((0,0,0),(math.cos(a)*R,math.sin(a)*R,0),.011*s,n=7),m)
    q=w.build('wheel',True);q.location=(0,0,.33*s);q.parent=o;return o,q
def bucket(water=True,col='#3f8fbe',R=.17,H_=.34):
    k=K();m=B.plain('bkt'+col,col,.35,.25);n=26;k.add(([(math.cos(i*TAU/n)*r,math.sin(i*TAU/n)*r,z) for r,z in((R*.74,0),(R,H_),(R*1.07,H_+.005),(R*1.07,H_-.03),(R*.97,H_-.015),(R*.72,.02)) for i in range(n)],[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(5) for i in range(n)]),m);k.add((( [(math.cos(i*TAU/n)*R*.74,math.sin(i*TAU/n)*R*.74,0) for i in range(n)]),[tuple(reversed(range(n)))]),m)
    for i in range(14):a,b=math.pi*i/14,math.pi*(i+1)/14;k.add(B.tube((math.cos(a)*R*1.05,-.02,H_+math.sin(a)*R*.95),(math.cos(b)*R*1.05,-.02,H_+math.sin(b)*R*.95),.006,n=6),B.plain('hoop','#dfe4e8',.3,.8))
    o=k.build('bucket',True);w=None
    if water:w=B.mesh('bw',*B.lathe(0,0,[(R*.90,H_*.82),(.001,H_*.825)],26),B.plain('bwat','#2f9be0',.06,emit=.15),True);w.parent=o
    return o,w
def umbrella(R=.55,col='#c8283c'):
    k=K();m=[B.plain('umb0',col,.6),B.plain('umb1','#f3e9d8',.6)];n=8
    for i in range(n):
        a,b=i*TAU/n,(i+1)*TAU/n;v=[];f=[]
        for j in range(7):
            t=j/6*1.12
            for g in range(5):q=a+(b-a)*g/4;s=1-.07*math.sin(g/4*math.pi)*j/6;v.append((math.cos(q)*R*math.sin(t)*1.1*s,math.sin(q)*R*math.sin(t)*1.1*s,R*.62*math.cos(t)+.03*math.sin(g/4*math.pi)*j/6))
        f=[(j*5+g,j*5+g+1,j*5+g+6,j*5+g+5) for j in range(6) for g in range(4)];k.add((v,f),m[i%2])
    k.add(B.tube((0,0,-.62),(0,0,R*.70),.011,n=8),B.plain('stick2','#2b2320',.5));return k.build('umbrella',True)
def ray(a,b,r=.03,name='raym',col='#ff9a12',e=2.6):
    """one sunbeam as a thin gold rod"""
    s=B._M.get(name)
    if not s:q=Sh(name);q.set(Base_Color=col,Emission_Color=col,Emission_Strength=e,Roughness=1.);s=q.done()
    o=B.mesh('ray',*B.tube((0,0,0),(0,0,1),r,n=8),s,True);A,E=V(a),V(b);o.location=A;o.rotation_mode='QUATERNION';o.rotation_quaternion=(E-A).to_track_quat('Z','Y');o.scale=(1,1,(E-A).length);o.visible_shadow=False;return o
def freezemat(name='frz',deep='#1c6fb4',ice_=('#58b0e2','#b7e0f6','#f4fbff')):
    """still water that freezes: keyval(m,'frz',..) 0 water .. 1 ice, from the edges inward (attribute edge = metres to the rim); keyval(m,'melt',..) 0..1 eats it away again"""
    s=Sh(name);p=s.pos();e=s.attr('edge');n=s.noise(p,.9,7,.65);n2=s.noise(p,4.5,5,.6);z=s.val('frz',0.);ml=s.val('melt',0.);q=n*.55+e*.10+n2*.08;m=(z*1.35-q).ss(0.,.10);rim=((z*1.35-q).abs()).ss(.08,.0);w=s.mix(n2.ss(.4,.7),deep,'#3c97d2');i=s.ramp(n*.6+n2*.4,(.33,ice_[0]),(.5,ice_[1]),(.66,ice_[2]));c=s.mix(m,w,i);c=s.mix(rim*z.ss(0.,.05),c,'#ffffff');s.set(Base_Color=c,Roughness=m*.22+.05,Specular_IOR_Level=.6,Subsurface_Weight=.2,Alpha=(n*.75+e*.16).gt(ml*1.5));s.bump(n2*m+n*.4,.35,.03);return s.done()
def sheet(x0,x1,y,d,z,mat,name='sheet',round_=False,step=.2,seed=2):
    """flat water or ice, attribute edge for freezemat()"""
    nx=int((x1-x0)/step)+1;ny=int(d/step)+1;X,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y,y+d,ny));e=np.minimum(np.minimum(X-x0,x1-X),np.minimum(Y-y,y+d-Y))+.35*fb(X*.6,Y*.6,o=3,s=seed)*S(np.minimum(np.minimum(X-x0,x1-X),np.minimum(Y-y,y+d-Y)),0,.6);return fastmesh(name,np.stack([X,Y,z+.012*fb(X*.7,Y*.7,o=3,s=seed)],-1).reshape(-1,3),gridf(nx,ny),mat,True,dict(edge=np.maximum(e,0).ravel()))
def disccone(R0,h0,H_,Rr,seed=1,na=360,nz=150,mat=None):
    """a round flat sheet that folds up into a cone of the same volume: stage 0 sheet, 1 cone"""
    v,cav=_stupa(H_,Rr,na,nz,seed);a=np.arange(na)*TAU/na+math.pi/2;u=np.linspace(0,1,nz);A,U=np.meshgrid(a,u);wob=1+.05*fb(np.cos(A)*1.5,np.sin(A)*1.5,o=3,s=seed);r=np.where(U<.10,R0*(1-.03*(U/.10)**2),R0*.97*(1-(U-.10)/.90))*wob;z=np.where(U<.10,h0*np.sqrt(np.clip(U/.10,0,1)),h0)+.03*fb(np.cos(A)*r*.6,np.sin(A)*r*.6,o=4,s=seed+2)*(U>.05);f0=np.stack([np.cos(A)*r,np.sin(A)*r,z],-1).reshape(-1,3);f0=np.concatenate([f0,[[0,0,h0]]]);v=np.concatenate([v,[[0,0,H_*1.004]]]);o=fastmesh('fold',f0,gridf(na,nz,True),mat or icemat(),True,dict(cav=np.r_[cav,.8]*.5+.28));o.shape_key_add(name='Basis');k=o.shape_key_add(name='cone');k.data.foreach_set('co',v.astype(np.float32).ravel());ks=o.data.shape_keys;ks.use_relative=False
    for q in ks.key_blocks:q.interpolation='KEY_LINEAR'
    return o
def pines(n=3,seed=6):
    """snowy firs for the neutral alpine valley"""
    r=random.Random(seed);out=[]
    for k in range(n):
        q=K();H_=r.uniform(9,13);q.add(B.tube((0,0,-.3),(0,0,H_*.9),.2,.04,7),B.plain('bark','#4a382e',.9));g=B.plain('fir%d'%(k%2),('#1f4a3a','#2a5a42')[k%2],.9);sn=B.plain('firsnow','#f2f7ff',.7);m=11
        for i in range(m):
            z=H_*(.12+.85*i/m);R_=(1-i/m)**.85*2.3+.25;nb=int(9+6*(1-i/m));a0=r.uniform(0,TAU)
            for j in range(nb):
                a=a0+j*TAU/nb+r.uniform(-.1,.1);L=R_*r.uniform(.8,1.1);e=V((math.cos(a)*L,math.sin(a)*L,z-L*.32));sd=V((-math.sin(a),math.cos(a),0))*L*.26;b=V((0,0,z+.12));md=b.lerp(e,.55);v=[tuple(b),tuple(md+sd),tuple(e),tuple(md-sd),tuple(md+V((0,0,.16)))];q.add((v,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)]),g);v2=[tuple(V(p)*1.0+V((0,0,.05))) for p in v];s_=.72;c=md;v2=[tuple(c+(V(p)-c)*s_+V((0,0,.10))) for p in v];q.add((v2,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)]),sn)
        out.append(B._hide(q.build('pine%d'%k)))
    return out
_GL={}
def mz(x,y,key=(3,17.,2350)):
    """height of the mountains at (x,y), after mountains() has run"""
    v,_=_MT[key];step=key[1];nx=int(9600/step);ny=int(9800/step);i=int(round((x+4800)/9600*(nx-1)));j=int(round((y-640)/9760*(ny-1)));i=max(0,min(nx-1,i));j=max(0,min(ny-1,j));return v[j*nx+i]
def rill(x,y,n=170,key=(3,17.,2350)):
    """the way melt water takes down the mountain from (x,y): steepest descent on the grid"""
    v,_=_MT[key];step=key[1];nx=int(9600/step);ny=int(9800/step);i=int(round((x+4800)/9600*(nx-1)));j=int(round((y-640)/9760*(ny-1)));out=[];Z=v[:,2].reshape(ny,nx);seen=set()
    for _ in range(n):
        out.append(tuple(v[j*nx+i]));seen.add((i,j));b=min(((Z[j+b,i+a]-Z[j,i])/math.hypot(a,b),a,b) for a in(-1,0,1) for b in(-1,0,1) if (a or b) and 0<=i+a<nx and 0<=j+b<ny and (i+a,j+b) not in seen)
        if j<=1 or b[0]>.6:break
        i+=b[1];j+=b[2]
    return out
def glacier(w=1500,y0=420,y1=5200,top=720,seed=4):
    """a real glacier: a tongue more than a kilometre wide, broken by crevasses, ending in an ice cliff"""
    nx,ny=520,640;U,T_=np.meshgrid(np.linspace(-1,1,nx),np.linspace(0,1,ny));Y=y0+(y1-y0)*T_**1.35;W=w*(.5+.10*T_)*(1+.10*fb(U*0+T_*4,T_*0,o=3,s=seed));X=U*W+260*np.sin(T_*2.4)*T_;prof=(1-np.abs(U)**3.2);cr=noise3(X*.004+.3*fb(X*.004,Y*.004,o=2,s=8),Y*.034,X*0,seed+2);cr=1-np.abs(2*cr-1);cr2=noise3(X*.030,Y*.012,X*0,seed+5);cr2=1-np.abs(2*cr2-1);z=(34+top*T_**1.05)+72*prof*S(T_,-.02,.05)-26*cr**5*prof-16*cr2**5*prof*(1-S(T_,.1,.5))+16*fb(X*.012,Y*.012,o=6,s=seed+7);z=np.where(T_<=0,-8,z);z=z-120*(1-prof)*S(np.abs(U),.86,1.);Y=Y+np.where(T_<.01,0,24*fb(X*.02,z*.02,o=4,s=9))
    o=fastmesh('glacier',np.stack([X,Y,z],-1).reshape(-1,3),gridf(nx,ny),icemat('glac',deep='#1d7ec2',mid='#86c5ec',light='#f6fbff',scale=.05,frost=.75),True,dict(cav=np.clip(1-.9*cr**4-.6*cr2**5+.1,0,1).ravel()));return o
# =====================================================================  clothes for people.py (its own dress() is not changed, only wrapped)
import people as H
if not hasattr(H,'person0'):H.person0=H.person;H.dress0=H.dress
from people import np as _np,A3,Op,cap as Cp,ell,Part,CLOTH,LEATHER,HAIR,shell,cloth,torso,limbs,skirt,skirtW,sash as _sash,ring,sph,rgb,mix,ss,tubes,headops,shoes
_VER=3
def dress_ladakh(kind,s,L,body,ops,lod):
    """outfit 'goncha': long wool robe, wide sash, scarf, boots, knitted cap. outfit 'jacket': quilted jacket, trousers, boots, cap"""
    out=[];hide=[];b=s.b;sd=L['seed']*1.7;to=torso(s);lb=limbs(s);AR=lb[0:4]+lb[8:12];T=lambda p,x:(p[0]*x,p[1],p[2]);f=(s.wr-s.el).normalized();go=L['outfit']=='goncha'
    def add(o,lo,hi,mat,colf,Wf,cut=True,h=.0062):
        v,q=cloth(o,lo,hi,h,lod);c=colf(v) if callable(colf) else rgb(colf);out.append(Part(v,q,mat,c,Wf(v,q)))
        if cut:hide.append(o)
    wrist=lambda X,Y,Z:np.where(np.abs(X)>.25,(np.abs(X)-s.wr.x)*f.x+(Y-s.wr.y)*f.y+(Z-s.wr.z)*f.z-.004,-.1)
    nk=lambda X,Y,Z:-(np.sqrt(X**2+(Y-.008)**2+((Z-1.475)*.9)**2)-.064);ex=[]
    for x in(1,-1):ex+=[Cp(T(s.sh,x),T(s.el,x),.060*b,.052*b,k=.03),Cp(T(s.el,x),T(s.wr,x),.053*b,.046*b,k=.03)]
    aW=lambda v,q:s.weights(v,q,it=8,only=('hips','spine','chest','clav','neck','uparm','fore'));rc=rgb(L['robe']);tr=rgb(L['trim'])
    if go:
        zb=.955;fold=lambda X,Y,Z:-.0036*np.sin(Z*48+X*30+2*np.sin(X*14+sd)+Y*24)*np.exp(-((Z-1.05)/.14)**2)-.0030*np.sin((np.abs(X)*.6-Z*.8)*95+sd)*(np.abs(X)>.22);q=lambda v:(v[:,0]+.012)*math.cos(.62)+(v[:,2]-1.22)*math.sin(.62)
        def cf(v):
            w=wrist(v[:,0],v[:,1],v[:,2]);c=np.tile(rc,(len(v),1));c=mix(c,tr,((np.abs(q(v))<.0125)&(v[:,1]<-.03)&(np.abs(v[:,0])<.17))*1.);c=mix(c,tr,(w>-.040)*1.);return c
        add(shell(to+AR+ex,.013,[lambda X,Y,Z:zb-Z,wrist,nk],fold,.005),A3(-.62,-.24,zb-.03),A3(.62,.24,1.50),CLOTH,cf,aW)
        hem=L.get('hem',.25);o,lo,hi=skirt(s,hem,.200,.85,sd,.25);add(o,lo,hi,CLOTH,lambda v:mix(np.tile(rc,(len(v),1)),tr,(v[:,2]<hem+.028)*1.),lambda v,q:skirtW(s,v),h=.0068)
        o,lo,hi=_sash(s,1.005,.058,.036,sd);add(o,lo,hi,CLOTH,L['belt'],lambda v,q:s.weights(v,q,it=8,soft=.03,only=('hips','spine')),h=.005)
    else:
        o=[ell((0,.008,.94),(.150*b,.118*b,.10),k=.05),ell((0,.010,.865),(.075,.085,.065),k=.05)]+[ell((.062*x,.064,.90),(.084*b,.082*b,.090),k=.03) for x in(1,-1)]
        for x in(1,-1):o+=[Cp(T(s.hip,x),T(s.kn,x),.098*b,.070*b,k=.03),Cp(T(s.kn,x),T(s.an-V((0,0,.02)),x),.068*b,.056,k=.03)]
        lo,hi=A3(-.26,-.2,.055),A3(.26,.2,1.02);o+=[Op('d',lambda X,Y,Z:-.0036*np.sin(Z*95+X*34+3*np.sin(Y*20))*(np.exp(-((Z-.47)/.10)**2)+np.exp(-((Z-.12)/.07)**2)*1.4),lo,hi),Op('i',lambda X,Y,Z:np.maximum(.062-Z,Z-1.0),lo,hi,.004)];add(o,lo,hi,CLOTH,L['pants'],lambda v,q:s.weights(v,q,it=10,soft=.02,only=('hips','thigh','shin')))
        zb=.84;e2=ex+[ell((0,.008,.90),(.170*b,.142*b,.21),k=.06)];qu=lambda X,Y,Z:-.0125*(np.abs(np.sin(Z*39+.25*np.sin(X*9)))**.55-.55)*np.where(np.abs(X)<.21,1,.0)-.0095*(np.abs(np.sin(((np.abs(X)-s.sh.x)*.55-(Z-s.sh.z)*.83)*42))**.55-.55)*np.where(np.abs(X)>=.21,1,0)
        def cf(v):
            c=np.tile(rc,(len(v),1));c=mix(c,tr,((v[:,2]>1.245)&(np.abs(v[:,0])<.21))*float(bool(L.get('yoke',1))));c=mix(c,rgb('#20242c'),((np.abs(v[:,0])<.0065)&(v[:,1]<-.05))*1.);return mix(c,rc*.45,(wrist(v[:,0],v[:,1],v[:,2])>-.022)*1.)
        add(shell(to+AR+e2,.022,[lambda X,Y,Z:zb-Z,wrist,nk],qu,.006),A3(-.64,-.26,zb-.03),A3(.64,.27,1.51),CLOTH,cf,aW)
    # boots
    bc=L['boot'];out.append(shoes(s,bc,lod,'#2a211c'));hide.append([Op('u',lambda X,Y,Z:Z-.105,None,None,.001)])
    if go:
        o=[];
        for x in(1,-1):o+=[Cp(T(s.kn-V((0,0,.05)),x),T(s.an+V((0,.006,.0)),x),.066*b,.052,k=.02)]
        lo,hi=A3(-.22,-.14,.05),A3(.22,.16,.46);o.append(Op('i',lambda X,Y,Z:np.maximum(.07-Z,Z-.42),lo,hi,.004));add(o,lo,hi,CLOTH,lambda v:mix(np.tile(rgb(bc)*.8,(len(v),1)),tr,((v[:,2]>.20)&(v[:,2]<.225))*1.),lambda v,q:s.weights(v,q,it=6,only=('shin','foot')))
    # scarf: two soft turns
    sc=rgb(L['scarf'])
    for z,r,t,tl in((1.432,.070,.021,-.30),(1.452,.066,.018,-.16)):v,q=ring((0,.012,z),(0,tl,1),r,t,40,12,sec=lambda p,a:1+.10*math.sin(p*5+a*19));c=mix(np.tile(sc,(len(v),1)),sc*.72,(np.sin(v[:,0]*300+v[:,2]*260)>.3)*.6);out.append(Part(v,q,CLOTH,c,s.one(len(v),{'neck':.55,'chest':.45})))
    # knitted cap: rolled brim, ribs, pompom
    cc,c2=rgb(L['cap']),rgb(L['cap2']);sk=headops(s,L)[1:2]+headops(s,L)[3:4];line=lambda Y:1.652-.045*ss(Y,-.06,.03)-.030*ss(Y,.03,.10);an=lambda X,Y:np.arctan2(X,-(Y-.02))
    o=shell(sk,.026,[lambda X,Y,Z:line(Y)-Z],lambda X,Y,Z:-.0026*np.sin(an(X,Y)*34)*(1-ss(Z,1.72,1.75))-.02*ss(Z,1.70,1.76),.006);cz=lambda v:v[:,2]-line(v[:,1]);add(o,A3(-.14,-.15,1.55),A3(.14,.17,1.80),CLOTH,lambda v:mix(np.tile(cc,(len(v),1)),c2,((np.abs(cz(v)-.050)<.007)|((np.abs(cz(v)-.066)<.0045)))*1.),lambda v,q:s.one(len(v),'head'),False,.0042)
    o=shell(sk,.036,[lambda X,Y,Z:np.abs(Z-line(Y)-.012)-.017],lambda X,Y,Z:-.0030*np.sin(an(X,Y)*34),.008);add(o,A3(-.15,-.16,1.53),A3(.15,.18,1.72),CLOTH,cc*.0+c2 if L.get('brim2') else L['cap'],lambda v,q:s.one(len(v),'head'),False,.0042)
    if L.get('pom'):v,q=sph((0,.018,1.782),.030,18,12);v=v*(1+.0*v);out.append(Part(v,q,CLOTH,c2,s.one(len(v),'head')))
    if s.fem>.5 and go:                            # two long plaits and a string of turquoise
        for x in(1,-1):t=np.linspace(0,1,16);C=np.stack([x*(.070+.035*t),-.045-.085*np.minimum(t*2.2,1)+.02*t,1.56-.36*t],1);v,q=tubes(C[None],(.0135-.004*t)[None],10,up=(0,1,0),sec=lambda p,a:1+.22*math.sin(a*52+p));out.append(Part(v,q,HAIR,rgb(L['hair']),s.one(len(v),{'head':.25,'chest':.75})))
    if go and L.get('beads'):
        a=np.linspace(-1.9,1.9,26);P,_=H.onskin(shell(to,.030,[lambda X,Y,Z:Z*0-1]),[(math.sin(t)*.088,-.10-.03*math.cos(t),1.345-.085*math.cos(t*.8)) for t in a]);v,q=H.balls(P,.0085,8,6);k=len(v)//len(P);c=np.repeat(np.array([rgb('#18a5a8') if i%4 else rgb('#d8432f') for i in range(len(P))]),k,0);out.append(Part(v,q,H.EYE,c,s.one(len(v),'chest')))
    return out,hide
_dress0=H.dress0
def _dress(kind,s,L,body,ops,lod):return dress_ladakh(kind,s,L,body,ops,lod) if L.get('outfit') else _dress0(kind,s,L,body,ops,lod)
H.dress=_dress
MAR,TUR,WHI,COB,APR='#6e1428','#1a9ca4','#f1ebdf','#1c3f94','#e8923c'
SK=('#b07a58','#a56d4c','#b98563','#9a6444')
LOOKS=dict(
 farmer=('visitor_man',dict(outfit='goncha',robe=MAR,trim='#d9a53c',belt='#c23a7a',boot='#4a3226',scarf=WHI,cap='#1a7f88',cap2=WHI,skin=SK[1],moustache='thin',beard=None,stubble=.2)),
 farmer2=('visitor_man',dict(outfit='goncha',robe='#7d6a5a',trim=TUR,belt=MAR,boot='#3c2a24',scarf='#c98a3a',cap='#7a1c30',cap2='#e6c060',skin=SK[3],moustache=None,beard=None,stubble=.25)),
 farmer3=('visitor_man',dict(outfit='goncha',robe='#27457e',trim='#e0c070',belt=APR,boot='#4a3226',scarf=WHI,cap='#d0c4b0',cap2='#7a1c30',skin=SK[0],moustache='thin',beard=None,stubble=.15)),
 elder=('visitor_man',dict(outfit='goncha',robe='#5e1a2c',trim='#c8a050',belt='#d08a2c',boot='#3c2a24',scarf='#9fb4c0',cap='#5c6068',cap2='#b9bcc0',skin=SK[1],hair='#cfcac2',browc='#bdb7ae',beard=None,moustache=None,stubble=.05,open=.8,height=.97)),
 woman=('visitor_woman',dict(outfit='goncha',robe=MAR,trim=TUR,belt=TUR,boot='#5a3a2c',scarf=WHI,cap=TUR,cap2='#f0d8b0',skin=SK[2],beads=1,hem=.20)),
 woman2=('visitor_woman',dict(outfit='goncha',robe='#14707c',trim='#e6b04a',belt='#b8264c',boot='#5a3a2c',scarf='#f0b6a0',cap='#b8264c',cap2=WHI,skin=SK[0],beads=1,hem=.20)),
 vol=('visitor_man',dict(outfit='jacket',robe=TUR,trim='#0f5f74',pants='#33363f',boot='#5a4030',scarf='#d8d0c4',cap='#7a1c30',cap2=WHI,skin=SK[0],pom=1,moustache=None,beard=None,stubble=.2)),
 vol2=('visitor_man',dict(outfit='jacket',robe=APR,trim='#a8501c',pants='#3f4a5c',boot='#3a2c28',scarf='#1a7f88',cap='#1c3f94',cap2='#f0d060',skin=SK[3],moustache=None,beard=None,stubble=.3)),
 volw=('visitor_woman',dict(outfit='jacket',robe='#a81f44',trim='#f0e4d0',pants='#2f3440',boot='#6a4a3a',scarf=WHI,cap=WHI,cap2=TUR,skin=SK[2],pom=1)),
 man=('visitor_man',dict(outfit='jacket',robe='#38527e',trim='#2a3c60',pants='#54483e',boot='#3a2c28',scarf='#b8925a',cap='#8a8478',cap2='#5c574e',skin=SK[0],moustache=None,beard=None,stubble=.12)),
 sci=('visitor_man',dict(outfit='jacket',robe='#d8dee6',trim='#3a6ea8',pants='#2f3440',boot='#3a2c28',scarf='#c03a3a',cap='#3a6ea8',cap2=WHI,skin='#c49070',moustache=None,beard=None,stubble=.2)),
 sciw=('visitor_woman',dict(outfit='jacket',robe='#e0a030',trim='#f0e4d0',pants='#2f3440',boot='#3a2c28',scarf='#3a6ea8',cap='#c03a3a',cap2=WHI,skin='#c89878',pom=1)),
 child=('visitor_woman',dict(outfit='jacket',robe='#d2324a',trim=APR,pants='#2c4a78',boot='#7a4a30',scarf='#f4d060',cap=TUR,cap2='#f8f0e0',skin=SK[2],pom=1,height=.66,hs=1.42,build=.92)),
 boy=('visitor_man',dict(outfit='goncha',robe='#8c2238',trim='#e0b040',belt=TUR,boot='#5a4030',scarf='#f4ead8',cap='#e8923c',cap2='#7a1c30',skin=SK[2],pom=1,height=.70,hs=1.38,build=.94,moustache=None,beard=None,stubble=0,browc='#1a1210')))
def body(kind,seed=0,**k):
    a,l=LOOKS[kind];L={**l,**k};L['ver']=_VER;return H.person0(a,seed,**L)
H.person=lambda kind='worker',seed=0,lod=0,col=None,cache=True,**look:body(kind,seed%3,lod=lod,col=col,cache=cache,**look) if kind in LOOKS else H.person0(kind,seed,lod,col,cache,**look)      # so crowd() knows the Ladakhi kinds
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
