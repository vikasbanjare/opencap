"""Style test "Chhaya": a real 3D man in daylight, his shadow is a living painted leather puppet play. python3 chhaya_test.py still <frame> <pct> | film <f0> <f1> <pct>; ART = folder with the moving shadow pictures"""
import sys,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,canebridge as C
from lib import V
from canebridge import H,man,fist,expr,local,smooth,sweep,act,S01
ART=os.environ['ART'];N=int(os.environ.get('N','120'))
def wallmat():
    """lime-washed rock; the painted shadow multiplies its colour, so it lies IN the wall and follows every bump"""
    m=B.ground('wall',('#e6d3b0','#f3e6cb','#fff8e8'),.9,.55,.05,rough=.92);nt=m.node_tree;L=nt.links.new;b=nt.nodes['Principled BSDF'];src=b.inputs['Base Color'].links[0].from_socket
    g=B._n(nt,'ShaderNodeNewGeometry');sp=B._n(nt,'ShaderNodeSeparateXYZ');L(g.outputs['Position'],sp.inputs[0]);co=B._n(nt,'ShaderNodeCombineXYZ')
    for i,(o,a,c) in enumerate(((0,1/4.2,.5),(2,1/7.,0.))):q=B._n(nt,'ShaderNodeMath',operation='MULTIPLY_ADD');L(sp.outputs[o],q.inputs[0]);q.inputs[1].default_value=a;q.inputs[2].default_value=c;L(q.outputs[0],co.inputs[i])
    def tex(dx,dy):
        v=B._n(nt,'ShaderNodeVectorMath',operation='ADD');L(co.outputs[0],v.inputs[0]);v.inputs[1].default_value=(dx,dy,0);t=B._n(nt,'ShaderNodeTexImage');t.image=IM;t.extension='CLIP';t.image_user.frame_duration=N;t.image_user.use_auto_refresh=True;L(v.outputs[0],t.inputs[0]);return t
    global IM;IM=bpy.data.images.load(ART+'/0001.png')
    if len(os.listdir(ART))>1:IM.source='SEQUENCE'
    c=None;r=.0016;K=[(0,0),(r,0),(-r,0),(0,r*.6),(0,-r*.6)]                                   # soft edge of a real shadow
    for i,(x,y) in enumerate(K):
        t=tex(x,y)
        mxw=B._n(nt,'ShaderNodeMix',data_type='RGBA');L(t.outputs['Alpha'],mxw.inputs[0]);mxw.inputs[6].default_value=(1,1,1,1);L(t.outputs['Color'],mxw.inputs[7]);o=mxw.outputs[2]
        if c is None:c=o
        else:q=B._n(nt,'ShaderNodeMix',data_type='RGBA');q.inputs[0].default_value=1/(i+1);L(c,q.inputs[6]);L(o,q.inputs[7]);c=q.outputs[2]
    mu=B._n(nt,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');mu.inputs[0].default_value=.98;L(src,mu.inputs[6]);L(c,mu.inputs[7]);L(mu.outputs[2],b.inputs['Base Color'])
    sm=B._n(nt,'ShaderNodeMix',data_type='RGBA',blend_type='SCREEN');L(c,b.inputs['Emission Color']) if 0 else None;return m
def build():
    B.reset(3);from mathutils import noise
    rel=lambda x,z:.10*noise.noise(V((x*.55,z*.5,3)))+.035*noise.noise(V((x*1.9,z*1.7,9)))
    vs=[];nx,nz=150,170
    for j in range(nz):
        for i in range(nx):x=-4+i*8/(nx-1);z=-.1+j*8/(nz-1);vs.append((x,rel(x,z),z))
    B.mesh('wall',vs,[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(nz-1) for i in range(nx-1)],wallmat(),True)
    h=lambda x,y:.05*noise.noise(V((x*.9,y*.9,0)))+.02*noise.noise(V((x*3,y*3,5)));B.terrain(h,-5,5,-9,.3,.08,B.ground('sand',('#b9824a','#dba968','#f0c98c'),1.2,.6,.04))
    st=B.stones(5,4,B.ground('peb',('#9a8266','#c2aa88','#e2cfae'),2.,.5,.03),.09);import random;r=random.Random(2);B.scatter(st,[(x,y,h(x,y)) for x,y in((r.uniform(-4,4),r.uniform(-.4,-.02) if k%2 else r.uniform(-6,-.3)) for k in range(90))],smin=.3,smax=1.3)
    B.day(elev=50,az=214,strength=4.6,fill=.75)
    x,y,rz=-1.02,-.95,52;P=H.person('tado',robe='#c01a28',trim='#e8a81c',edge='#e8a81c',belt='#e8a81c',pants='#1e4fa0');z0=h(x,y);P.root.location=(x,y,z0);P.root.rotation_euler.z=math.radians(rz);bpy.context.view_layer.update();l=local(x,y,z0,rz,P.h)
    e1=V((-.70,-.52,1.22));e0=V((-.86,-1.14,1.10));tip=V((-.60,-.06,1.28));Q=smooth([V((-1.75,-1.75,.25)),V((-1.35,-1.42,.72)),e0,e1,tip],10);sweep('cane',Q,.021,C.canem('c_re'),12)
    def fn(p,i,m,t):
        k=S01((i-22)/26);d=(e1-e0).normalized();R=V((0,0,0));lz=l(e1)-l(e0);lz.normalize()
        fist(p,'L',l(e1),.9,tuple(lz),(.2,-.5,-1),(1,.2,-.5));fist(p,'R',l(e0),.9,tuple(lz),(.2,-.6,-1),(-1,.3,-.5));p.look(l(V((.0,-.1,1.2))).lerp(l(V((.9,0,2.9))),k),.9);p.face(0,0,0,1+3*k,2+8*k)
    act(P,1,N,fn,.35);expr(P,[(1,.2),(24,.3),(54,1.2),(N,1.4)])
    c=B.cam(39)
    for f in range(1,N+1):
        u=S01((f-1)/(N-1));a=math.radians(-16+25*u);d=6.6-1.0*S01(1-(f-1)/40.);t=V((-.62+.72*S01((f-14)/70.),-.2,1.20+.10*u));p=t+V((math.sin(a)*d,-math.cos(a)*d,.18+.35*u));B.look(c,p,t);[c.keyframe_insert(q,frame=f) for q in('location','rotation_quaternion')]
if '--' in sys.argv:sys.argv=['x']+B.args()
m=sys.argv[1];build();B.setup(16,blur=m=='film',exposure=.25)
if m=='still':
    for f in sys.argv[3:]:
        B.still('chh-'+f,int(f),int(sys.argv[2]))
else:
    s=bpy.context.scene;pct=int(sys.argv[4]);s.frame_start,s.frame_end=int(sys.argv[2]),int(sys.argv[3]);s.render.resolution_percentage=pct;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93;s.render.use_overwrite=False;o=B.OUT+'/kf-chhaya/';os.makedirs(o,exist_ok=True);s.render.filepath=o;bpy.ops.render.render(animation=True)
