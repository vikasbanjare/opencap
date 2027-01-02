"""Studio 3D: Blender scenes as code. Runs on the Mac: Blender -b --factory-startup -P <scene>.py -- <args>
1 unit = 1 metre, z up. Everything is made here: no downloaded models, no pictures."""
import bpy, math, random, sys, os
from mathutils import Vector, Matrix, noise
V=Vector
def reset(seed=1):
    bpy.ops.wm.read_factory_settings(use_empty=True);random.seed(seed);noise.seed_set(seed);_M.clear()
def link(o,col=None):
    (col or bpy.context.scene.collection).objects.link(o);return o
def col(name,hide=False):
    c=bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if name not in bpy.context.scene.collection.children and not hide:bpy.context.scene.collection.children.link(c)
    return c
def mesh(name,verts,faces,mat=None,smooth=False,col=None):
    m=bpy.data.meshes.new(name);m.from_pydata([tuple(v) for v in verts],[],faces);m.update()
    if smooth:m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    o=bpy.data.objects.new(name,m)
    if mat:m.materials.append(mat)
    return link(o,col)
def join_mesh(name,parts,mat=None,smooth=False,col=None):
    """parts=[(verts,faces),...] -> one object: use this for models with many pieces, it renders far faster than many objects"""
    vs=[];fs=[]
    for v,f in parts:
        k=len(vs);vs+=v;fs+=[[i+k for i in q] for q in f]
    return mesh(name,vs,fs,mat,smooth,col)
# ---------- building blocks: each returns (verts, faces) ----------
def box(x,y,z,w,d,h,taper=1.0):
    """centre x,y, bottom z, width x, depth y, height; taper scales the top"""
    a,b=w/2,d/2;t=taper
    v=[(x-a,y-b,z),(x+a,y-b,z),(x+a,y+b,z),(x-a,y+b,z),(x-a*t,y-b*t,z+h),(x+a*t,y-b*t,z+h),(x+a*t,y+b*t,z+h),(x-a*t,y+b*t,z+h)]
    return v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def lathe(x,y,prof,n=24,rot=0.0):
    """prof=[(radius,z),...] turned around a vertical axis; n=4 or 8 gives square or eight-sided forms"""
    v=[];f=[]
    for r,z in prof:
        for i in range(n):
            a=rot+i*2*math.pi/n;v.append((x+math.cos(a)*r,y+math.sin(a)*r,z))
    for k in range(len(prof)-1):
        for i in range(n):
            j=(i+1)%n;f.append((k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i))
    f.append(tuple(reversed(range(n))));f.append(tuple((len(prof)-1)*n+i for i in range(n)));return v,f
def ball(x,y,z,rx,ry=None,rz=None,n=12,m=8,rot=None):
    ry=ry or rx;rz=rz or rx;v=[];f=[];R=rot or Matrix.Identity(3)
    for j in range(m+1):
        t=math.pi*j/m
        for i in range(n):
            a=2*math.pi*i/n;p=R@V((rx*math.sin(t)*math.cos(a),ry*math.sin(t)*math.sin(a),rz*math.cos(t)));v.append((x+p.x,y+p.y,z+p.z))
    for j in range(m):
        for i in range(n):
            k=(i+1)%n;f.append((j*n+i,(j+1)*n+i,(j+1)*n+k,j*n+k))
    return v,f
def tube(a,b,r1,r2=None,n=10):
    a=V(a);b=V(b);r2=r1 if r2 is None else r2;d=(b-a).normalized();u=d.orthogonal().normalized();w=d.cross(u);v=[];f=[]
    for p,r in((a,r1),(b,r2)):
        for i in range(n):
            t=2*math.pi*i/n;q=p+u*math.cos(t)*r+w*math.sin(t)*r;v.append(tuple(q))
    for i in range(n):
        j=(i+1)%n;f.append((i,j,n+j,n+i))
    f+=[tuple(reversed(range(n))),tuple(range(n,2*n))];return v,f
def xf(part,loc=(0,0,0),rz=0.0,s=1.0):
    M=Matrix.Translation(V(loc))@Matrix.Rotation(rz,4,'Z')@Matrix.Scale(s,4);return [tuple(M@V(p)) for p in part[0]],part[1]
# ---------- materials ----------
_M={}
def _nt(name):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;return m,nt,nt.nodes['Principled BSDF']
def _n(nt,t,**k):
    n=nt.nodes.new(t)
    for a,b in k.items():
        if a.startswith('i_'):n.inputs[a[2:].replace('_',' ')].default_value=b
        else:setattr(n,a,b)
    return n
def rgb(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)];return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
def plain(name,hexc,rough=.7,metal=0.0,emit=0.0,sss=0.0,bump=0.0,scale=40):
    if name in _M:return _M[name]
    m,nt,b=_nt(name);b.inputs['Base Color'].default_value=rgb(hexc);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if emit:b.inputs['Emission Color'].default_value=rgb(hexc);b.inputs['Emission Strength'].default_value=emit
    if sss:b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=(.02,.008,.004)
    if bump:
        t=_n(nt,'ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=6;c=_n(nt,'ShaderNodeTexCoord');nt.links.new(c.outputs['Object'],t.inputs['Vector']);q=_n(nt,'ShaderNodeBump');q.inputs['Strength'].default_value=bump;q.inputs['Distance'].default_value=.02;nt.links.new(t.outputs[0],q.inputs['Height']);nt.links.new(q.outputs[0],b.inputs['Normal'])
    _M[name]=m;return m
def ground(name,cols,scale=.35,bump=.5,dist=.15,rough=.95,streak=0.0,slope=None,slope_cols=None,fine=6.0,mixf=.28):
    """noisy natural surface. cols = 3 hex colours dark to light. streak>0 adds vertical weather streaks and chisel lines.
    slope=(a,b): steeper faces (normal z below a..b) take slope_cols: grass on top, bare rock on the sides"""
    if name in _M:return _M[name]
    m,nt,b=_nt(name);L=nt.links.new;b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=.25;g=_n(nt,'ShaderNodeNewGeometry')
    def layer(cs,sc):
        t=_n(nt,'ShaderNodeTexNoise');t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=9;t.inputs['Roughness'].default_value=.62;L(g.outputs['Position'],t.inputs['Vector']);t2=_n(nt,'ShaderNodeTexNoise');t2.inputs['Scale'].default_value=sc*fine*2;t2.inputs['Detail'].default_value=6;L(g.outputs['Position'],t2.inputs['Vector']);mx=_n(nt,'ShaderNodeMath',operation='MULTIPLY_ADD');L(t.outputs[0],mx.inputs[0]);mx.inputs[1].default_value=1-mixf;ml=_n(nt,'ShaderNodeMath',operation='MULTIPLY');L(t2.outputs[0],ml.inputs[0]);ml.inputs[1].default_value=mixf;L(ml.outputs[0],mx.inputs[2]);r=_n(nt,'ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.34;e[0].color=rgb(cs[0]);e[1].position=.68;e[1].color=rgb(cs[2]);q=e.new(.5);q.color=rgb(cs[1]);L(mx.outputs[0],r.inputs[0]);return r.outputs[0],mx.outputs[0]
    c,h=layer(cols,scale)
    if streak:
        mp=_n(nt,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.6,1.6,.06);L(g.outputs['Position'],mp.inputs['Vector']);w=_n(nt,'ShaderNodeTexNoise');w.inputs['Scale'].default_value=1.1;w.inputs['Detail'].default_value=7;L(mp.outputs[0],w.inputs['Vector']);r=_n(nt,'ShaderNodeValToRGB');r.color_ramp.elements[0].position=.36;r.color_ramp.elements[0].color=(.32,.3,.3,1);r.color_ramp.elements[1].position=.62;r.color_ramp.elements[1].color=(1,1,1,1);L(w.outputs[0],r.inputs[0]);mx=_n(nt,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');mx.inputs[0].default_value=streak;L(c,mx.inputs[6]);L(r.outputs[0],mx.inputs[7]);c=mx.outputs[2]
    if slope:
        c2,h2=layer(slope_cols,scale*1.6);sp=_n(nt,'ShaderNodeSeparateXYZ');L(g.outputs['Normal'],sp.inputs[0]);ad=_n(nt,'ShaderNodeMath',operation='MULTIPLY_ADD');L(h,ad.inputs[0]);ad.inputs[1].default_value=.35;L(sp.outputs[2],ad.inputs[2]);mr=_n(nt,'ShaderNodeMapRange');mr.inputs[1].default_value=slope[0]+.17;mr.inputs[2].default_value=slope[1]+.17;L(ad.outputs[0],mr.inputs[0]);mx=_n(nt,'ShaderNodeMix',data_type='RGBA');L(mr.outputs[0],mx.inputs[0]);L(c2,mx.inputs[6]);L(c,mx.inputs[7]);c=mx.outputs[2]
    L(c,b.inputs['Base Color'])
    if bump:
        q=_n(nt,'ShaderNodeBump');q.inputs['Strength'].default_value=bump;q.inputs['Distance'].default_value=dist;L(h,q.inputs['Height']);L(q.outputs[0],b.inputs['Normal'])
    _M[name]=m;return m
BASALT=('#5a4f47','#8a7a6a','#b3a08a');CUT=('#6f6052','#a08b74','#cdb798');GRASS=('#3b4a26','#66733a','#a3965a');DIRT=('#7a5632','#a87a48','#cda06a')
def rock():return ground('rock',BASALT,.5,.8,.18,streak=.55)
def cutstone():return ground('cutstone',CUT,.9,.55,.05,streak=.5)
def hill():return ground('hill',GRASS,.12,.9,.22,slope=(.62,.8),slope_cols=BASALT,fine=16,mixf=.45)
def dirt():return ground('dirt',DIRT,.3,.6,.08)
def plaster():return ground('plaster',('#e9e2d2','#f6f1e6','#ffffff'),.6,.25,.03,rough=.8)
# ---------- light ----------
def day(elev=42,az=130,strength=4.2,sky=('#2f7fd8','#a9d4f2'),fill=.9,haze=None):
    """bright sunny day. elev, az in degrees: az 90 = sun from +x, 180 = from -y (behind the camera when it looks to +y)"""
    s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;nt=w.node_tree;L=nt.links.new;bg=nt.nodes['Background'];c=_n(nt,'ShaderNodeTexCoord');sp=_n(nt,'ShaderNodeSeparateXYZ');L(c.outputs['Generated'],sp.inputs[0]);r=_n(nt,'ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=0.0;e[0].color=rgb(haze or '#dfeaf0');e[1].position=.75;e[1].color=rgb(sky[0]);q=e.new(.16);q.color=rgb(sky[1]);L(sp.outputs[2],r.inputs[0])
    mp=_n(nt,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(1.4,3.6,7);mp.inputs['Rotation'].default_value=(0,.2,.5);L(c.outputs['Generated'],mp.inputs['Vector']);t=_n(nt,'ShaderNodeTexNoise');t.inputs['Scale'].default_value=1.7;t.inputs['Detail'].default_value=9;t.inputs['Roughness'].default_value=.6;L(mp.outputs[0],t.inputs['Vector']);k=_n(nt,'ShaderNodeMapRange');k.inputs[1].default_value=.52;k.inputs[2].default_value=.78;k.inputs[4].default_value=.85;L(t.outputs[0],k.inputs[0]);mx=_n(nt,'ShaderNodeMix',data_type='RGBA');L(k.outputs[0],mx.inputs[0]);L(r.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(1,1,1,1);lp=_n(nt,'ShaderNodeLightPath');m2=_n(nt,'ShaderNodeMix',data_type='RGBA');L(lp.outputs['Is Camera Ray'],m2.inputs[0]);m2.inputs[6].default_value=(.66,.72,.82,1);L(mx.outputs[2],m2.inputs[7]);L(m2.outputs[2],bg.inputs[0]);bg.inputs[1].default_value=fill
    d=bpy.data.lights.new('sun','SUN');d.energy=strength;d.angle=math.radians(.8);d.color=(1,.93,.82);o=link(bpy.data.objects.new('sun',d));a=math.radians(az);el=math.radians(elev);o.rotation_euler=V((math.sin(a)*math.cos(el),-(-math.cos(a))*math.cos(el),math.sin(el))).to_track_quat('Z','Y').to_euler();return o
def haze(density=.0016,colr='#cfe0ec'):
    """distance haze as a large thin volume; keep it small"""
    s=bpy.context.scene;nt=s.world.node_tree;v=_n(nt,'ShaderNodeVolumePrincipled');v.inputs['Density'].default_value=density;v.inputs['Color'].default_value=rgb(colr);nt.links.new(v.outputs[0],nt.nodes['World Output'].inputs['Volume'])
# ---------- land ----------
def terrain(h,x0,x1,y0,y1,step,mat,hole=None,name='land'):
    """h(x,y)->z; hole(x,y)->True leaves a gap"""
    nx=int((x1-x0)/step)+1;ny=int((y1-y0)/step)+1;vs=[(x0+i*step,y0+j*step,h(x0+i*step,y0+j*step)) for j in range(ny) for i in range(nx)];fs=[]
    for j in range(ny-1):
        for i in range(nx-1):
            if hole and hole(x0+(i+.5)*step,y0+(j+.5)*step):continue
            a=j*nx+i;fs.append((a,a+1,a+nx+1,a+nx))
    return mesh(name,vs,fs,mat,True)
def fbm(x,y,s=.02,o=5,seed=0):return noise.fractal(V((x*s+seed,y*s-seed,seed*.37)),1.0,2.0,o)
def scatter(protos,pts,name='sc',smin=.7,smax=1.3,seed=2):
    """instances of prototype objects at pts [(x,y,z)]: cheap, so use thousands"""
    r=random.Random(seed);c=col(name)
    for p in pts:
        a=r.choice(protos);o=bpy.data.objects.new(name,a.data);o.location=p;s=r.uniform(smin,smax);o.scale=(s,s,s*r.uniform(.85,1.15));o.rotation_euler=(0,0,r.uniform(0,6.28));c.objects.link(o)
    return c
def _hide(o):
    o.hide_render=True;o.hide_viewport=True;o.location=(0,0,-500);return o
def tufts(n=5,seed=9):
    """small clumps of grass blades for near ground"""
    r=random.Random(seed);out=[]
    for k in range(n):
        v=[];f=[]
        for i in range(26):
            a=r.uniform(0,6.28);q=r.uniform(0,.22);x,y=math.cos(a)*q,math.sin(a)*q;h=r.uniform(.14,.42);b=r.uniform(-.16,.16);c=r.uniform(-.16,.16);w=.012;j=len(v);d=r.uniform(0,3.14);dx,dy=math.cos(d)*w,math.sin(d)*w;v+=[(x-dx,y-dy,0),(x+dx,y+dy,0),(x+dx*.7+b*.4,y+dy*.7+c*.4,h*.6),(x-dx*.7+b*.4,y-dy*.7+c*.4,h*.6),(x+b,y+c,h)];f+=[(j,j+1,j+2,j+3),(j+3,j+2,j+4)]
        out.append(_hide(mesh('tuft%d'%k,v,f,plain('blade%d'%(k%3),('#5f7030','#7d8840','#9c9450')[k%3],.8))))
    return out
def trees(n=4,seed=5):
    """round leafy trees, about 5 m tall. returns prototypes for scatter()"""
    r=random.Random(seed);out=[]
    for k in range(n):
        P=[];h=r.uniform(4,6.4)
        for i in range(r.randint(9,14)):
            a=r.uniform(0,6.28);q=r.uniform(0,1.7);v,f=ball(math.cos(a)*q,math.sin(a)*q,h*.62+r.uniform(-.9,1.4),r.uniform(.8,1.5),n=12,m=9);v=[tuple(V(p)+V(p).normalized()*noise.noise(V(p)*1.9)*.42) for p in v];P.append((v,f))
        o=join_mesh('tree%d'%k,P,ground('leaf%d'%k,[('#22401c','#446228','#7d8f42'),('#2b4a20','#56702e','#8f9a4a'),('#263f20','#48602c','#7f8c48'),('#3a5120','#6a7a34','#a59c50')][k%4],1.6,1.0,.25),True);v,f=tube((0,0,0),(r.uniform(-.2,.2),0,h*.62),.2,.12);t=len(o.data.vertices);o.data.materials.append(plain('bark','#5a4130',.95,bump=.6,scale=9));me=o.data
        import bmesh
        bm=bmesh.new();bm.from_mesh(me);vv=[bm.verts.new(p) for p in v];[setattr(bm.faces.new([vv[i] for i in q]),'material_index',1) for q in f];bm.to_mesh(me);bm.free();out.append(_hide(o))
    return out
def stones(n=6,seed=8,mat=None,r0=.5):
    r=random.Random(seed);out=[]
    for k in range(n):
        v,f=ball(0,0,0,r0,r0*r.uniform(.7,1),r0*r.uniform(.55,.85),n=13,m=9);v=[tuple(V(p)*(1+noise.noise(V(p)*1.3/r0+V((k*3.1,0,0)))*.5+noise.noise(V(p)*4.5/r0+V((0,k*2.2,0)))*.14)) for p in v];out.append(_hide(mesh('stone%d'%k,v,f,mat or cutstone(),False)))
    return out
# ---------- camera and render ----------
def cam(lens=32,fstop=None):
    d=bpy.data.cameras.new('cam');d.lens=lens;d.sensor_fit='VERTICAL';d.sensor_height=36;d.clip_end=3000;o=link(bpy.data.objects.new('cam',d));bpy.context.scene.camera=o
    if fstop:d.dof.use_dof=True;d.dof.aperture_fstop=fstop
    return o
def look(o,p,t,roll=0):
    p=V(p);q=(V(t)-p).to_track_quat('-Z','Y');o.location=p;o.rotation_mode='QUATERNION';o.rotation_quaternion=q@Matrix.Rotation(roll,3,'Z').to_quaternion()
    if o.data.dof.use_dof:o.data.dof.focus_distance=(V(t)-p).length
ease=lambda k:k*k*(3-2*k)
def move(o,keys,f0,f1,e=ease):
    """keys=[(k 0..1,(pos),(target)),...]; keyed on every frame, so the camera never jerks"""
    for f in range(f0,f1+1):
        k=(f-f0)/max(1,f1-f0);i=0
        while i<len(keys)-2 and k>keys[i+1][0]:i+=1
        a,b=keys[i],keys[i+1];u=e(max(0,min(1,(k-a[0])/(b[0]-a[0]))));look(o,V(a[1]).lerp(V(b[1]),u),V(a[2]).lerp(V(b[2]),u));o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f)
        if o.data.dof.use_dof:o.data.dof.keyframe_insert('focus_distance',frame=f)
def setup(samples=24,blur=True,exposure=.42,look_='AgX - Medium High Contrast',pct=100):
    s=bpy.context.scene;s.render.engine='BLENDER_EEVEE';s.eevee.taa_render_samples=samples;s.eevee.use_raytracing=True;s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=pct;s.render.fps=24;s.view_settings.view_transform='AgX'
    try:s.view_settings.look=look_
    except Exception as e:print('look',e)
    s.view_settings.exposure=exposure;s.render.use_motion_blur=blur;s.render.motion_blur_shutter=.35
    try:s.eevee.shadow_ray_count=2;s.eevee.shadow_step_count=6;s.eevee.fast_gi_method='GLOBAL_ILLUMINATION'
    except Exception as e:print('eevee',e)
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out')
def still(name,frame=1,pct=50):
    s=bpy.context.scene;s.frame_set(frame);s.render.resolution_percentage=pct;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=90;os.makedirs(OUT,exist_ok=True);s.render.filepath=f'{OUT}/{name}.jpg';bpy.ops.render.render(write_still=True);print('STILL',name)
def film(name,f0,f1):
    """frames as high-quality JPEG: OUT/<name>/0001.jpg; frames already there are SKIPPED, so a stopped render can go on. To redo a shot, first move its old folder away"""
    s=bpy.context.scene;s.frame_start=f0;s.frame_end=f1;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93;s.render.use_overwrite=False;s.render.use_placeholder=True;os.makedirs(f'{OUT}/{name}',exist_ok=True);s.render.filepath=f'{OUT}/{name}/';bpy.ops.render.render(animation=True);print('FILM',name,f0,f1)
args=lambda:sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
