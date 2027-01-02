"""Howrah Bridge kit: every model of the film, made in code. 1 unit = 1 m, z up, high water at z=0.
The bridge runs along x (Howrah side x<0, Kolkata side x>0, middle of the river x=0); the river runs along y.
Sizes from episodes/westbengal-03-howrah/research.md: 457.2 m between towers, 99 m anchor arms, 142.6 m cantilever arms,
85.95 m suspended halves, 82 m towers, 39 pairs of hangers, foundation 55.31 x 24.8 m with 21 shafts of 6.25 m."""
import sys,os,math,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,people as H
from lib import V
from mathutils import Matrix,Quaternion
TAU=2*math.pi
# =====================================================================  mesh soup: thousands of pieces in one fast mesh
class Soup:
    def __init__(s):s.v=[];s.f=[];s.m=[];s.k=0
    def add(s,v,f,m=0):
        v=np.asarray(v,np.float32).reshape(-1,3);s.v.append(v);f=np.asarray(f,np.int64);s.f.append(f+s.k);s.m.append(np.full(len(f),m,np.int32));s.k+=len(v);return s
    def part(s,p,m=0):
        """a (verts, faces) part from lib.py; faces of mixed size are kept"""
        v,f=p;by={}
        for q in f:by.setdefault(len(q),[]).append(q)
        k=s.k;s.v.append(np.asarray([tuple(a) for a in v],np.float32).reshape(-1,3));s.k+=len(v)
        for q in by.values():a=np.asarray(q,np.int64);s.f.append(a+k);s.m.append(np.full(len(a),m,np.int32))
        return s
    def box(s,x,y,z,w,d,h,m=0,taper=1.):return s.part(B.box(x,y,z,w,d,h,taper),m)
    def tube(s,a,b,r,r2=None,n=10,m=0):return s.part(B.tube(a,b,r,r2,n),m)
    def ball(s,*a,mat=0,**k):return s.part(B.ball(*a,**k),mat)
    def beams(s,A,C,w,h,m=0,up=(0,0,1)):
        """straight bars from A[i] to C[i]; w = width across `up`, h = size along `up`"""
        A=np.atleast_2d(np.asarray(A,float));C=np.atleast_2d(np.asarray(C,float));n=len(A);d=C-A;d/=np.linalg.norm(d,axis=1)[:,None]+1e-9;u=np.broadcast_to(np.asarray(up,float),d.shape);x=np.cross(d,u);b=np.linalg.norm(x,axis=1)<1e-3
        if b.any():x[b]=np.cross(d[b],np.array([[1.,0,0]]))
        x/=np.linalg.norm(x,axis=1)[:,None];y=np.cross(x,d);j=1+((np.arange(n)*5+s.k//8*3)%11)[:,None]*.0011;w=np.broadcast_to(np.asarray(w,float),(n,))[:,None]/2*j;h=np.broadcast_to(np.asarray(h,float),(n,))[:,None]/2*j   # j: no two faces lie exactly in one plane
        v=np.stack([P+x*w*a+y*h*b_ for P in(A,C) for a,b_ in((-1,-1),(1,-1),(1,1),(-1,1))],1).reshape(-1,3);q=np.array([(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]);return s.add(v,(q[None]+np.arange(n)[:,None,None]*8).reshape(-1,4),m)
    def laced(s,a,b,w,h,pitch=2.4,m=0,out=(0,1,0),flange=.24,bar=.13):
        """a built-up steel member: solid edges with crossed lacing between them on the two faces that look along `out`"""
        a=np.array(a,float);b=np.array(b,float);d=b-a;L=np.linalg.norm(d);d/=L;o=np.array(out,float);x=np.cross(d,o);x/=np.linalg.norm(x);o=np.cross(x,d);fw=w*flange;A=[];C=[]
        for q in(-1,1):A.append(a+x*q*(w-fw)/2);C.append(b+x*q*(w-fw)/2)
        s.beams(A,C,fw,h,m,up=o)
        k=max(1,int(round(L/pitch)));t=np.linspace(0,L,k+1);i=np.arange(k);e=(w-fw)/2;P=[];Q=[]
        for g in(-1,1):
            for q in(-1,1):of=o*g*(h/2-bar*.25-.012-(q>0)*.014);P.append(a+d*t[i][:,None]+x*q*e+of);Q.append(a+d*t[i+1][:,None]-x*q*e+of)
        s.beams(np.concatenate(P),np.concatenate(Q),bar,bar*.5,m,up=o);return s
    def rivets(s,P,N,r=.03,m=0,n=8,flat=.62):
        """round rivet heads at points P, standing on normals N"""
        P=np.asarray(P,float).reshape(-1,3);N=np.broadcast_to(np.asarray(N,float),P.shape).copy();N/=np.linalg.norm(N,axis=1)[:,None];X=np.cross(N,np.array([[.31,.17,.93]]));X/=np.linalg.norm(X,axis=1)[:,None];Y=np.cross(N,X);pr=[(1,-.05),(.93,.30),(.66,.68),(.28,.9)];T=[]
        for q,z in pr:
            for i in range(n):a=i*TAU/n;T.append((q*math.cos(a),q*math.sin(a),z*flat))
        T.append((0,0,.96*flat));T=np.array(T)*r;v=(P[:,None]+X[:,None]*T[None,:,:1]+Y[:,None]*T[None,:,1:2]+N[:,None]*T[None,:,2:]).reshape(-1,3);k=len(T);f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(3) for i in range(n)];g=[(3*n+i,3*n+(i+1)%n,4*n) for i in range(n)];o=np.arange(len(P))[:,None,None]*k
        ks=s.k;s.add(v,(np.array(f)[None]+o).reshape(-1,4),m);s.f.append((np.array(g)[None]+o).reshape(-1,3)+ks);s.m.append(np.full(len(g)*len(P),m,np.int32));return s
    def obj(s,name,mats,smooth=False,sharp=.6,parent=None,col=None):
        me=bpy.data.meshes.new(name);v=np.concatenate(s.v);cnt=np.concatenate([np.full(len(f),f.shape[1],np.int32) for f in s.f]);lo=np.concatenate([f.ravel() for f in s.f]).astype(np.int32);me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(len(lo));me.loops.foreach_set('vertex_index',lo);me.polygons.add(len(cnt));me.polygons.foreach_set('loop_start',np.concatenate([[0],np.cumsum(cnt)[:-1]]).astype(np.int32))
        for m in(mats if isinstance(mats,(list,tuple)) else [mats]):me.materials.append(m)
        me.polygons.foreach_set('material_index',np.concatenate(s.m));me.update(calc_edges=True);me.validate()
        me.polygons.foreach_set('use_smooth',np.full(len(me.polygons),bool(smooth)))
        if smooth and sharp:me.set_sharp_from_angle(angle=sharp)
        o=B.link(bpy.data.objects.new(name,me),col)
        if parent:o.parent=parent
        return o
def empty(name='e',loc=(0,0,0),parent=None,rz=0):
    o=B.link(bpy.data.objects.new(name,None));o.location=loc;o.rotation_euler=(0,0,rz);o.empty_display_size=.3
    if parent:o.parent=parent
    return o
def key(o,path,frames,i=-1,lin=False):
    """frames=[(frame,value),...]"""
    for f,v in frames:setattr(o,path,v);o.keyframe_insert(path,frame=f)
    if lin:linear(o)
def linear(o):
    for fc in H._chan(o).fcurves:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
def show(o,on=None,off=None):
    """visible from frame `on` until frame `off`"""
    for x in([o]+list(o.children_recursive)):
        if on is None:x.hide_render=False;x.keyframe_insert('hide_render',frame=0)
        if on is not None:x.hide_render=True;x.keyframe_insert('hide_render',frame=min(0,on-1));x.hide_render=False;x.keyframe_insert('hide_render',frame=on)
        if off is not None:x.hide_render=True;x.keyframe_insert('hide_render',frame=off)
def nkey(sock,frames,lin=True):
    """keys on a material value"""
    for f,v in frames:sock.default_value=v;sock.keyframe_insert('default_value',frame=f)
    nt=sock.id_data
    if lin and nt.animation_data and nt.animation_data.action:
        from bpy_extras import anim_utils as U
        cb=U.action_ensure_channelbag_for_slot(nt.animation_data.action,nt.animation_data.action_slot)
        for fc in cb.fcurves:
            for k in fc.keyframe_points:k.interpolation='LINEAR'
# =====================================================================  colours
def steel(name='steel',cols=('#66788a','#8fa0ae','#bcc7cf'),rough=.42,metal=.25):
    """silver-grey bridge paint. m['pulse'] = a socket: distance from mid-river of a warm band that shows the load running along the steel"""
    if name in B._M:return B._M[name]
    m=B.ground(name,cols,.55,.12,.02,rough=rough,fine=5);nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Metallic'].default_value=metal;b.inputs['Specular IOR Level'].default_value=.5;L=nt.links.new
    g=B._n(nt,'ShaderNodeNewGeometry');sp=B._n(nt,'ShaderNodeSeparateXYZ');L(g.outputs['Position'],sp.inputs[0]);a=B._n(nt,'ShaderNodeMath',operation='ABSOLUTE');L(sp.outputs[0],a.inputs[0]);d=B._n(nt,'ShaderNodeMath',operation='SUBTRACT');L(a.outputs[0],d.inputs[0]);d.inputs[1].default_value=-900;d.name='pulse'
    e=B._n(nt,'ShaderNodeMapRange');e.inputs[1].default_value=-95;e.inputs[2].default_value=0;L(d.outputs[0],e.inputs[0]);c=B._n(nt,'ShaderNodeMath',operation='LESS_THAN');c.inputs[1].default_value=3;L(d.outputs[0],c.inputs[0]);q=B._n(nt,'ShaderNodeMath',operation='MULTIPLY');L(e.outputs[0],q.inputs[0]);L(c.outputs[0],q.inputs[1]);w=B._n(nt,'ShaderNodeMath',operation='MULTIPLY');L(q.outputs[0],w.inputs[0]);w.inputs[1].default_value=.35;b.inputs['Emission Color'].default_value=B.rgb('#ff8408');L(w.outputs[0],b.inputs['Emission Strength']);old=b.inputs['Base Color'].links[0].from_socket;mx=B._n(nt,'ShaderNodeMix',data_type='RGBA');L(q.outputs[0],mx.inputs[0]);L(old,mx.inputs[6]);mx.inputs[7].default_value=B.rgb('#ff8408');L(mx.outputs[2],b.inputs['Base Color']);return m
def pulse(frames,name='steel'):nkey(B._M[name].node_tree.nodes['pulse'].inputs[1],frames)
P_=lambda n,c,r=.7,**k:B.plain('hw_'+n,c,r,**k)
def concrete():return B.ground('concrete',('#a79f8d','#c5bda9','#ddd6c4'),.5,.35,.03,streak=.35)
def brick():return B.ground('brickred',('#6e372a','#8f4a38','#a9644f'),.8,.35,.03,fine=9)
def clay():return B.ground('clay',('#8a7038','#a98d4d','#c4ab6c'),.6,.8,.08,rough=.7)
def mud():return B.ground('mud',('#5d5b4a','#7a7660','#96917a'),.6,.8,.08,rough=.6)
def earth():return B.ground('earth',('#5f6a3c','#8a8558','#b0a37a'),.10,.6,.06,fine=16,mixf=.34)
def wood():return B.ground('wood',('#6b4526','#8f6238','#b0834f'),1.2,.4,.02,fine=7)
def glow(n,c,e):
    """glowing colour that stays orange in daylight: the surface itself is dark, only its light is coloured"""
    k='hw_'+n
    if k not in B._M:m=P_(n,c,.6,emit=e);m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.02,.004,.0,1)
    return B._M[k]
def hot():return glow('hot','#ff7208',1.0)
def orange():return P_('orange','#e87a1e',.65)
def strata():
    """the cut face of the ground: dark top soil, grey river silt, then yellow clay with thin bands"""
    if 'strata' in B._M:return B._M['strata']
    m,nt,b=B._nt('strata');L=nt.links.new;b.inputs['Roughness'].default_value=.85;g=B._n(nt,'ShaderNodeNewGeometry');sp=B._n(nt,'ShaderNodeSeparateXYZ');L(g.outputs['Position'],sp.inputs[0]);t=B._n(nt,'ShaderNodeTexNoise');t.inputs['Scale'].default_value=.045;t.inputs['Detail'].default_value=5;L(g.outputs['Position'],t.inputs['Vector']);a=B._n(nt,'ShaderNodeMath',operation='MULTIPLY_ADD');L(t.outputs[0],a.inputs[0]);a.inputs[1].default_value=7;L(sp.outputs[2],a.inputs[2]);r=B._n(nt,'ShaderNodeMapRange');r.inputs[1].default_value=-46;r.inputs[2].default_value=14;L(a.outputs[0],r.inputs[0]);c=B._n(nt,'ShaderNodeValToRGB');E=c.color_ramp;E.interpolation='EASE';e=E.elements;pos=[(0,'#7d6636'),(.16,'#a1854a'),(.17,'#86703c'),(.20,'#b69a58'),(.40,'#c4a964'),(.42,'#a58b4c'),(.45,'#bfa35e'),(.56,'#b39758'),(.585,'#77745f'),(.70,'#8d8a72'),(.72,'#6c6a57'),(.80,'#85806a'),(.835,'#5d4a34'),(1,'#7a6245')]
    e[0].position,e[0].color=0,B.rgb(pos[0][1]);e[1].position,e[1].color=1,B.rgb(pos[-1][1])
    for p,h in pos[1:-1]:q=e.new(p);q.color=B.rgb(h)
    L(r.outputs[0],c.inputs[0]);t2=B._n(nt,'ShaderNodeTexNoise');t2.inputs['Scale'].default_value=1.1;t2.inputs['Detail'].default_value=9;L(g.outputs['Position'],t2.inputs['Vector']);mr=B._n(nt,'ShaderNodeMapRange');mr.inputs[1].default_value=.3;mr.inputs[2].default_value=.7;mr.inputs[3].default_value=.72;mr.inputs[4].default_value=1.18;L(t2.outputs[0],mr.inputs[0]);mx=B._n(nt,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');mx.inputs[0].default_value=1;L(c.outputs[0],mx.inputs[6]);L(mr.outputs[0],mx.inputs[7]);L(mx.outputs[2],b.inputs['Base Color']);q=B._n(nt,'ShaderNodeBump');q.inputs['Strength'].default_value=.6;q.inputs['Distance'].default_value=.25;L(t2.outputs[0],q.inputs['Height']);L(q.outputs[0],b.inputs['Normal']);B._M['strata']=m;return m
def water(n=100,name='river',cols=('#2a3a28','#40543a','#5c6f49'),speed=1.):
    """jade-olive river: three sizes of ripples that really move, and drifting pale streaks. Ripples fade far away, so nothing flickers"""
    if name in B._M:return B._M[name]
    m,nt,b=B._nt(name);L=nt.links.new;b.inputs['Roughness'].default_value=.13;b.inputs['Specular IOR Level'].default_value=.55;g=B._n(nt,'ShaderNodeNewGeometry');cd=B._n(nt,'ShaderNodeCameraData');H_=None
    def rip(sc,st,amp,vy,vw,det=3):
        mp=B._n(nt,'ShaderNodeMapping');mp.inputs['Scale'].default_value=st;L(g.outputs['Position'],mp.inputs['Vector']);nkey(mp.inputs['Location'],[(1,(0,0,0)),(n,(0,vy*n/24*speed,0))]);t=B._n(nt,'ShaderNodeTexNoise',noise_dimensions='4D');t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=det;L(mp.outputs[0],t.inputs['Vector']);nkey(t.inputs['W'],[(1,0),(n,vw*n/24*speed)]);k=B._n(nt,'ShaderNodeMath',operation='MULTIPLY');L(t.outputs[0],k.inputs[0]);k.inputs[1].default_value=amp;return k.outputs[0],t.outputs[0]
    a,ra=rip(.16,(1,.55,1),1.0,-.45,.5,4);c,_=rip(.75,(1,.6,1),.30,-1.0,.9);d,_=rip(3.2,(1,.7,1),.055,-1.7,1.6)
    s1=B._n(nt,'ShaderNodeMath',operation='ADD');L(a,s1.inputs[0]);L(c,s1.inputs[1]);s2=B._n(nt,'ShaderNodeMath',operation='ADD');L(s1.outputs[0],s2.inputs[0]);L(d,s2.inputs[1]);fd=B._n(nt,'ShaderNodeMapRange');fd.inputs[1].default_value=20;fd.inputs[2].default_value=650;fd.inputs[3].default_value=.95;fd.inputs[4].default_value=.22;L(cd.outputs['View Distance'],fd.inputs[0]);q=B._n(nt,'ShaderNodeBump');q.inputs['Distance'].default_value=.55;L(fd.outputs[0],q.inputs['Strength']);L(s2.outputs[0],q.inputs['Height']);L(q.outputs[0],b.inputs['Normal'])
    _,big=rip(.012,(1.6,.5,1),1,-.25,.1,5);r=B._n(nt,'ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.33;e[0].color=B.rgb(cols[0]);e[1].position=.70;e[1].color=B.rgb(cols[2]);z=e.new(.5);z.color=B.rgb(cols[1]);L(big,r.inputs[0])
    _,fo=rip(.09,(1.3,.6,1),1,-.8,.35,10);k=B._n(nt,'ShaderNodeMapRange');k.inputs[1].default_value=.58;k.inputs[2].default_value=.92;k.inputs[4].default_value=.22;L(fo,k.inputs[0]);mx=B._n(nt,'ShaderNodeMix',data_type='RGBA');L(k.outputs[0],mx.inputs[0]);L(r.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=B.rgb('#cdd3a8');L(mx.outputs[2],b.inputs['Base Color']);B._M[name]=m;return m
def foam():
    if 'foam' in B._M:return B._M['foam']
    m,nt,b=B._nt('foam');L=nt.links.new;b.inputs['Base Color'].default_value=B.rgb('#f2f1df');b.inputs['Roughness'].default_value=.8;g=B._n(nt,'ShaderNodeNewGeometry');t=B._n(nt,'ShaderNodeTexNoise');t.inputs['Scale'].default_value=1.5;t.inputs['Detail'].default_value=6;L(g.outputs['Position'],t.inputs['Vector']);a=B._n(nt,'ShaderNodeAttribute',attribute_name='fade');mr=B._n(nt,'ShaderNodeMapRange');mr.inputs[1].default_value=.42;mr.inputs[2].default_value=.62;L(t.outputs[0],mr.inputs[0]);k=B._n(nt,'ShaderNodeMath',operation='MULTIPLY');L(mr.outputs[0],k.inputs[0]);L(a.outputs['Fac'],k.inputs[1]);L(k.outputs[0],b.inputs['Alpha']);blended(m);B._M['foam']=m;return m
def blended(m):
    try:m.surface_render_method='BLENDED'
    except Exception:pass
def ghost():
    """see-through warning colour for piers that were never built"""
    m=P_('ghost','#e2532a',.6,emit=.25);m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.72;blended(m);return m
def air(dist=4600,colr='#efe9cf',mx=.8):
    """air between the camera and far things: mixed into every surface by distance, costs nothing to render. Call last."""
    for m in bpy.data.materials:
        if not m.use_nodes or m.get('air') or m.get('noair'):continue
        nt=m.node_tree;o=next((x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'),None)
        if not o or not o.inputs[0].links:continue
        sh=o.inputs[0].links[0].from_socket;c=B._n(nt,'ShaderNodeCameraData');d=B._n(nt,'ShaderNodeMath',operation='DIVIDE');nt.links.new(c.outputs['View Distance'],d.inputs[0]);d.inputs[1].default_value=-dist;e=B._n(nt,'ShaderNodeMath',operation='EXPONENT');nt.links.new(d.outputs[0],e.inputs[0]);f=B._n(nt,'ShaderNodeMapRange');f.inputs[1].default_value=1;f.inputs[2].default_value=0;f.inputs[4].default_value=mx;nt.links.new(e.outputs[0],f.inputs[0]);em=B._n(nt,'ShaderNodeEmission');em.inputs[0].default_value=B.rgb(colr);em.inputs[1].default_value=.8;x=B._n(nt,'ShaderNodeMixShader');nt.links.new(f.outputs[0],x.inputs[0]);nt.links.new(sh,x.inputs[1]);nt.links.new(em.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],o.inputs[0]);m['air']=1
SKY=('#74aedb','#f6f0c4')
def day(elev=46,az=150,strength=5.,fill=.6,sky=1.55,**k):
    """bright morning: pale lemon near the horizon, blue above. sky = how bright the sky itself looks"""
    o=B.day(elev,az,strength,sky=SKY,fill=fill,haze='#fff8d8',**k);_skyb(fill,sky);_ramp((0,'#fff3c4'),(.07,'#fbf0b8'),(.24,'#a9d3ea'),(.80,'#3c8fd6'));return o
def _ramp(*c):
    q=next(x for x in bpy.context.scene.world.node_tree.nodes if x.type=='VALTORGB').color_ramp.elements
    while len(q)>1:q.remove(q[-1])
    q[0].position,q[0].color=c[0][0],B.rgb(c[0][1])
    for p,h in c[1:]:e=q.new(p);e.color=B.rgb(h)
def _skyb(fill,sky):
    nt=bpy.context.scene.world.node_tree;bg=nt.nodes['Background'];lp=B._n(nt,'ShaderNodeLightPath');m=B._n(nt,'ShaderNodeMapRange');m.inputs[3].default_value=fill;m.inputs[4].default_value=sky;nt.links.new(lp.outputs['Is Camera Ray'],m.inputs[0]);nt.links.new(m.outputs[0],bg.inputs[1])
def night(fill=.55,moon=1.5,elev=48,az=150):
    """clear blue night: the shapes stay readable"""
    o=B.day(elev,az,moon,sky=('#0d1c48','#2c4f8c'),fill=fill,haze='#4b74a8');o.data.color=(.62,.76,1.);_skyb(fill,.62);_ramp((0,'#3d6296'),(.10,'#2a4b82'),(.32,'#14295a'),(.8,'#081538'));_stars();nt=bpy.context.scene.world.node_tree
    for q in nt.nodes:
        if q.type=='MIX' and not q.inputs[6].links and tuple(round(x,2) for x in q.inputs[6].default_value)[:3]==(.66,.72,.82):q.inputs[6].default_value=(.16,.27,.60,1)
        if q.type=='MIX' and not q.inputs[7].links:q.inputs[7].default_value=(.10,.18,.38,1)
    return o
def _stars():
    r=random.Random(8);S=Soup()
    for i in range(420):
        a=r.uniform(0,TAU);e=math.asin(r.uniform(.10,.98));d=V((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)))*4200;S.part(B.ball(*d,r.uniform(2.2,5.5),n=5,m=3))
    m=P_('star','#e8f0ff',.5,emit=5);m['noair']=1;o=S.obj('stars',m)
    try:o.visible_shadow=False
    except Exception:pass
def lamp(loc,energy=300,colr=(1,.62,.28),r=.15,parent=None):
    d=bpy.data.lights.new('lamp','POINT');d.energy=energy;d.color=colr;d.shadow_soft_size=r;o=B.link(bpy.data.objects.new('lamp',d));o.location=loc
    if parent:o.parent=parent
    return o
# =====================================================================  the bridge
HALF=228.6;CA=142.6;AA=99.;TB=4.;TT=86.;DK=11.5;YT=11.6;NC,NA,NS=12,8,8      # half span, cantilever arm, anchor arm, tower bottom/top, road level, truss plane, panels
def ztop(u):
    """top chord height; u = metres from the tower towards mid-river, negative = towards the land"""
    if u<0:return 38+(TT-38)*(1+u/AA)**1.22 if u>-AA else 38
    if u<=CA:return 59+(TT-59)*(1-u/CA)**1.75
    q=(u-CA)/(HALF-CA);return 59+6.5*math.sin(min(1,q)*math.pi/2)
def zbot(u):
    if u<0:q=min(1,-u/AA);return 13+9.5*math.sin(q*math.pi/2)
    if u<=CA:return 13+27*math.sin(u/CA*math.pi/2)
    return 40+2.2*math.sin(min(1,(u-CA)/(HALF-CA))*math.pi/2)
def node(k):
    """panel point k: -8..0 anchor arm, 0 tower, 1..12 cantilever arm, 13..20 hanging half. returns u"""
    return k*AA/NA if k<=0 else (k*CA/NC if k<=NC else CA+(k-NC)*(HALF-CA)/NS)
X=lambda side,u:side*(HALF-u)
def _panel(S,sd,k,pitch=2.6,heavy=1.,rv=False):
    """truss panel between points k-1 and k (k>=1) or k and k+1 (k<=-1); K bracing opens towards the tower"""
    i=k-1 if k>0 else k+1;u0,u1=node(i),node(k);x0,x1=X(sd,u0),X(sd,u1);t0,t1,b0,b1=ztop(u0),ztop(u1),zbot(u0),zbot(u1);c=(1.75 if k<=NC else 1.35)*heavy;w=(1.25 if k<=NC else 1.0)*heavy;m1=(t1+b1)/2
    end=k==NC+NS and sd<0                                          # the middle post belongs to the Kolkata half
    for y in(-YT,YT):
        for a,b in(((x0,y,t0),(x1,y,t1)),((x0,y,b0),(x1,y,b1))):S.beams([a],[b],c*.72,c)
        if not end:S.laced((x1,y,b1),(x1,y,t1),w,c*.62,pitch)
        S.laced((x1,y,m1),(x0,y,t0),w*.92,c*.55,pitch);S.laced((x1,y,m1),(x0,y,b0),w*.92,c*.55,pitch)
        g=c*1.25                                                   # joint plates
        for z in(t1,b1,m1) if not end else():
            for q in(-1,1):S.beams([(x1-g,y+q*c*.39,z)],[(x1+g,y+q*c*.39,z)],.05,g*1.35)
        if rv:
            L=math.dist((x0,t0),(x1,t1));n=int(L/.32)
            for (xa,za),(xb,zb) in(((x0,t0),(x1,t1)),((x0,b0),(x1,b1))):
                t=np.linspace(0,1,n);d=np.array([xb-xa,0,zb-za]);d/=np.linalg.norm(d);up=np.array([-d[2],0,d[0]])*(1 if d[0]>0 else -1);P=np.array([xa,y,za])+np.outer(t,[xb-xa,0,zb-za])
                for q in(-1,1):
                    for o in(-.36,.36):S.rivets(P+up*c*o+np.array([0,q*c*.36,0]),(0,q,0),.05,n=7)
                    S.rivets(P+up*c*.5+np.array([0,q*c*.24,0]),up,.05,n=7)
            r=np.linspace(-g*.85,g*.85,8);h=np.linspace(-g*.55,g*.55,6)
            for z in(t1,b1,m1):
                for q in(-1,1):S.rivets([(x1+a,y+q*(c*.39+.025),z+b) for a in r for b in h if abs(a)>g*.35 or abs(b)>g*.3],(0,q,0),.05,n=7)
    S.beams([(x1,-YT,t1)],[(x1,YT,t1)],.7,.9);S.beams([(x0,-YT,t0),(x0,YT,t0)],[(x1,YT,t1),(x1,-YT,t1)],.4,.4)            # top wind bracing
    if end:return
    lo=max(b1,DK+9);dz=t1-lo;nx=max(1,round(dz/16));zz=np.linspace(lo,t1,nx+1)                                                # cross frames, clear of the road
    S.beams([(x1,-YT,z) for z in zz[:-1]],[(x1,YT,z) for z in zz[:-1]],.45,.7)
    S.beams([(x1,-YT,z) for z in zz[:-1]]+[(x1,YT,z) for z in zz[:-1]],[(x1,YT,z) for z in zz[1:]]+[(x1,-YT,z) for z in zz[1:]],.32,.32)
def _tower(S,sd,pitch=2.):
    x=X(sd,0)
    for y in(-YT,YT):
        S.laced((x,y,TB+1.2),(x,y,TT),3.4,2.3,pitch,flange=.2,bar=.2);S.beams([(x,y,TB+1.2)],[(x,y,TT)],2.6,1.0)
        for q in(-1,1):S.beams([(x+q*5.2,y,TB+1),(x+q*3.4,y,30)],[(x+q*3.4,y,30),(x+q*1.2,y,58)],.55,.9);S.beams([(x,y,13+z) for z in(0,8.5,17)],[(x+q*(4.6-z*.05),y,13+z) for z in(0,8.5,17)],.4,.6)
        S.box(x,y,TB,8.5,4.2,1.25);S.box(x,y,TT-.3,4.4,3.2,1.2);S.box(x,y,TT+.9,2.6,2.2,1.3,taper=.4)
    zz=[DK+9.5,34,48,62,75,TT-1];S.beams([(x,-YT,z) for z in zz],[(x,YT,z) for z in zz],1.1,1.5);S.beams([(x,-YT,z) for z in zz[:-1]]+[(x,YT,z) for z in zz[:-1]],[(x,YT,z) for z in zz[1:]]+[(x,-YT,z) for z in zz[1:]],.7,.7)
def _anchor_end(S,sd):
    """end posts of the anchor arm, going down into the anchor foundation"""
    x=X(sd,-AA)
    for y in(-YT,YT):S.laced((x,y,-3),(x,y,38),1.7,1.2,2.2);S.box(x,y,-3,8.2,8.2,8.6,m=1)
    S.beams([(x,-YT,24),(x,-YT,38)],[(x,YT,24),(x,YT,38)],.7,1)
def deckpiece(S,x0,x1,hang=True,sd=1,k=None,cross=True):
    """road between x0 and x1 (z=0 is the road surface): cross girder, stringers, slab, kerbs, rails, footpaths, fences"""
    L=x1-x0;c=(x0+x1)/2
    if cross:S.beams([(x1,-YT-1,-1.5)],[(x1,YT+1,-1.5)],.7,2.0);S.beams([(x1,s*(YT+.5),-1.3) for s in(-1,1)],[(x1,s*(YT+5.2),-.5) for s in(-1,1)],.35,.8)
    S.beams([(x0,y,-.8) for y in(-9,-5.4,-1.8,1.8,5.4,9)],[(x1,y,-.8) for y in(-9,-5.4,-1.8,1.8,5.4,9)],.35,.9)
    S.box(c,0,-.34,L,21.4,.34,m=2)
    for s in(-1,1):S.box(c,s*13.65,-.15,L,4.94,.3,m=3);S.box(c,s*11.0,0,L,.35,.22,m=3);S.beams([(x0,s*16.0,z) for z in(.75,1.2)],[(x1,s*16.0,z) for z in(.75,1.2)],.06,.08);n=max(2,int(abs(L)/1.5));xs=np.linspace(x0,x1,n,endpoint=False);S.beams([(x,s*16.0,.1) for x in xs],[(x,s*16.0,1.2) for x in xs],.07,.07);S.beams([(x0,s*16.2,-.35)],[(x1,s*16.2,-.35)],.25,.6)
    for y in(-4.4,-2.96,2.96,4.4):S.box(c,y,0,L,.08,.03,m=0)
def deckmats():return [steel(),concrete(),B.ground('road',('#4c5257','#5f666b','#747b7f'),.8,.3,.01,fine=9),B.ground('path',('#a9a493','#bfb9a6','#d3cdb9'),.9,.3,.01)]
class Bridge:
    """b.pan[(side,k)] panels, b.tow[side], b.end[side], b.deck[(side,k)] road pieces, b.hang[(side,k)] hangers"""
    def __init__(b,pitch=2.6,deck=True,rv=()):
        b.pan={};b.tow={};b.end={};b.deck={};b.hang={};st=steel();dm=deckmats()
        for sd in(-1,1):
            S=Soup();_tower(S,sd);b.tow[sd]=S.obj('tower',[st,concrete()]);S=Soup();_anchor_end(S,sd);b.end[sd]=S.obj('end',[st,concrete()])
            for k in [q for q in range(-NA,NC+NS+1) if q]:
                S=Soup();_panel(S,sd,k,1.2 if (sd,k) in rv else pitch,rv=(sd,k) in rv);b.pan[(sd,k)]=S.obj('pan',st)
            if deck:
                for k in range(1,NC+NS+1):
                    x0,x1=X(sd,node(k-1)),X(sd,node(k));S=Soup();deckpiece(S,x0,x1);o=S.obj('deck',dm);o.location.z=DK;b.deck[(sd,k)]=o
                    if k<NC+NS or sd==1:
                        S=Soup()
                        for y in(-YT,YT):z=zbot(node(k));S.beams([(x1,y,DK-1.2),(x1,y,DK-1.2)],[(x1,y,z),(x1,y,z)],[.42,.16],[.16,.42])
                        b.hang[(sd,k)]=S.obj('hanger',st)
                S=Soup();x0=X(sd,0);n=8;q=(AA+34)/n
                for i in range(n):deckpiece(S,x0+sd*i*q,x0+sd*(i+1)*q)
                o=S.obj('appr',dm);o.location.z=DK;b.deck[(sd,0)]=o;S=Soup()
                for i in range(1,n+1):
                    for y in(-8,0,8):S.box(x0+sd*i*q,y,4.5,1.6,1.6,DK-7,m=1)
                o=S.obj('trestle',dm);b.deck[(sd,-1)]=o
    def all(b):return [*b.pan.values(),*b.tow.values(),*b.end.values(),*b.deck.values(),*b.hang.values()]
    def upto(b,k,anchor=True,deck=False,side=None):
        """hide every panel beyond point k"""
        for (sd,q),o in b.pan.items():
            if side is None or sd==side:o.hide_render=q>k or (q<0 and not anchor)
        for d in(b.deck,b.hang):
            for (sd,q),o in d.items():
                if side is None or sd==side:o.hide_render=not deck and q>=0 or (not deck and q==-1)
    def grow(b,k0,k1,f0,f1,side=None,drop=9,anchor=None):
        """panels k0+1..k1 arrive one after another between frames f0 and f1, lowered into place. anchor=(j0,j1): land side panels at the same time"""
        def go(o,f):
            o.location.z=drop;show(o,int(f));key(o,'location',[(int(f),(0,0,drop)),(int(f)+4,(0,0,drop*.12)),(int(f)+6,(0,0,0))])
        for sd in(-1,1):
            if side is not None and sd!=side:continue
            n=k1-k0
            for i in range(n):go(b.pan[(sd,k0+1+i)],f0+(f1-f0)*i/max(1,n))
            if anchor:
                m=anchor[1]-anchor[0]
                for i in range(m):go(b.pan[(sd,-(anchor[0]+1+i))],f0+(f1-f0)*i/max(1,m))
# =====================================================================  land, river, city
BANK=214.;LAND=5.
def quads(name,rects,z,mat):
    return B.mesh(name,[p for x0,x1,y0,y1 in rects for p in((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z))],[(4*i,4*i+1,4*i+2,4*i+3) for i in range(len(rects))],mat)
BOXW,BOXD=24.8,55.31
def river(n,y0=-1500,y1=2600,x=BANK+2):return quads('river',[(-x,x,y0,y1)],0,water(n))
def banks(y0=-1500,y1=2600,holes=True,ghat=True,sides=(-1,1)):
    """flat land with a red-brick river wall, broken by flights of ghat steps. holes: openings for the two foundations"""
    g=earth();R=[];hx0,hx1=HALF-BOXW/2,HALF+BOXW/2;hy=BOXD/2
    for s in sides:
        q=lambda a,b,c,d:R.append((min(s*a,s*b),max(s*a,s*b),c,d))
        if holes and y0<-hy:q(BANK,hx0,y0,y1);q(hx1,3000,y0,y1);q(hx0,hx1,y0,-hy);q(hx0,hx1,hy,y1)
        elif holes:q(BANK,hx0,y0,y1);q(hx1,3000,y0,y1);q(hx0,hx1,hy,y1)
        else:q(BANK,3000,y0,y1)
    out=[quads('land',R,LAND,g)];S=Soup()
    if holes:quads('pit',[(s*HALF-BOXW/2-1,s*HALF+BOXW/2+1,max(y0,-hy-1),hy+1) for s in sides],-28,clay());PS=Soup()
    if holes:
        for s in sides:
            ya=max(y0,-hy);PS.box(s*HALF-BOXW/2-.1,(ya+hy)/2,-28,.2,hy-ya,LAND+27.96);PS.box(s*HALF+BOXW/2+.1,(ya+hy)/2,-28,.2,hy-ya,LAND+27.96);PS.box(s*HALF,hy+.1,-28,BOXW+.4,.2,LAND+27.96)
            if y0<-40:PS.box(s*HALF,-hy-.1,-28,BOXW+.4,.2,LAND+27.96)
        if not y0<y1<=-hy:PS.obj('pitwall',strata())
    if y0>-100:y0+=.12
    for s in sides:
        S.box(s*(BANK+.6),(max(y0,-1500)+y1)/2,-4,1.4,y1-max(y0,-1500),9.35)
        if ghat:
            for a,b in GHATS:
                a=max(a,y0)
                if b<=a:continue
                for i in range(15):S.box(s*(BANK-.1-i*.42),(a+b)/2,-4,.84+i*0,b-a,LAND+4-i*.42+.05)
                for y in(a,b):S.box(s*(BANK-3.2),y,-4,7.6,1.2,LAND+4.5)
    out.append(S.obj('ghats',brick()));return out
GHATS=((-128,-44),(44,120),(170,240),(300,380),(-260,-180))
def ghatpts(side,n,seed=1,y=(-126,-46),steps=(1,13)):
    r=random.Random(seed);o=[]
    for _ in range(n):i=r.randint(*steps);o.append((side*(BANK-.1-i*.42),r.uniform(*y),LAND+.05-i*.42,math.radians(-90 if side>0 else 90)+r.uniform(-.7,.7)))
    return o
def _citymats():return [brick(),P_('cream','#ead9ad',.8),P_('shut','#4d7d6a',.7),P_('dark','#3a3f46',.5),P_('roof','#9a5a44',.8),P_('trim','#f6ecd0',.8),P_('ochre','#d9a85c',.8)]
def cityprotos():
    out=[];M=_citymats()
    def win(S,x,y,z,w,h,ax,m=2):
        S.box(x,y,z,w if ax=='x' else .16,.16 if ax=='x' else w,h,m=m);S.box(x,y,z+h,(w+.4) if ax=='x' else .3,.3 if ax=='x' else w+.4,.22,m=5)
    def block(w,d,fl,m,ver=False,ht=4.):
        S=Soup();z=0
        for f in range(fl):
            S.box(0,0,z,w,d,ht,m=m);S.box(0,0,z+ht-.25,w+.5,d+.5,.25,m=5);nx=max(2,int(w/3.2));ny=max(2,int(d/3.2))
            for s in(-1,1):
                for i in range(nx):win(S,-w/2+(i+.5)*w/nx,s*d/2,z+.9,1.3,2.1,'x',2 if f else 3)
                for i in range(ny):win(S,s*w/2,-d/2+(i+.5)*d/ny,z+.9,1.3,2.1,'y',2 if f else 3)
                if ver:
                    S.box(0,s*(d/2+1.1),z+ht-.3,w,2.3,.3,m=5)
                    for i in range(nx+1):S.box(-w/2+i*w/nx,s*(d/2+2.05),z,.42,.42,ht,m=5)
                    S.box(0,s*(d/2+2.05),z+.3,w,.1,.7,m=5)
            z+=ht
        S.box(0,0,z,w+.2,d+.2,.9,m=m);S.box(0,0,z+.7,w+.6,d+.6,.25,m=5);S.box(w*.22,-d*.15,z+.9,3,3,2.6,m=1);return S
    def godown(w,d):
        S=Soup();S.box(0,0,0,w,d,7,m=0);n=max(2,int(w/12));q=w/n
        for i in range(n):
            x=-w/2+(i+.5)*q;S.part(([(x-q/2-.3,-d/2-.4,7),(x+q/2+.3,-d/2-.4,7),(x,-d/2-.4,10.5),(x-q/2-.3,d/2+.4,7),(x+q/2+.3,d/2+.4,7),(x,d/2+.4,10.5)],[(0,1,2),(5,4,3),(1,4,5,2),(3,0,2,5),(0,3,4,1)]),4)
            for s in(-1,1):S.box(x,s*d/2,0,3.4,.3,4.4,m=3);S.box(x,s*d/2,4.4,4,.4,.4,m=5)
        for s in(-1,1):
            for i in range(int(d/4)):win(S,s*w/2,-d/2+(i+.5)*4,2.4,1.5,2.4,'y',3)
        return S
    for i,S in enumerate((block(18,14,3,1,True),block(14,16,4,6),block(22,13,2,0,True),block(10,11,3,1),block(12,12,2,0),godown(26,16),godown(38,18),block(16,14,3,5,True))):out.append(B._hide(S.obj('bld%d'%i,M)))
    S=Soup();S.part(B.lathe(0,0,[(2.1,0),(1.9,5),(1.25,34),(1.6,34.3),(1.6,35.6),(1.2,35.8)],16),0);out.append(B._hide(S.obj('chimney',M)));return out
def station():
    """long red-brick railway station with square towers on the Howrah bank"""
    M=_citymats();S=Soup();S.box(0,0,0,26,120,13,m=0);S.box(0,0,13,27,121,.6,m=5);S.box(0,0,6.3,26.6,120.6,.5,m=5)
    for i in range(24):
        y=-57.5+i*5
        for z in(1,7.6):
            for s in(-1,1):S.box(s*13.02,y,z,.3,2.5,3.8,m=3);S.box(s*13.05,y,z+3.8,.5,3.1,.4,m=5)
    for y,h in((-61,24),(-22,30),(22,30),(61,24)):
        S.box(0,y,0,11,11,h,m=0);S.box(0,y,h,12.4,12.4,.8,m=5);S.box(0,y,h+.8,10,10,5,m=4,taper=.1)
        for z in(8,15,21):
            for s in(-1,1):S.box(s*5.55,y,z,.3,2.6,3.6,m=3);S.box(0,y+s*5.55,z,2.6,.3,3.6,m=3)
    return S.obj('station',M)
def pavilion():
    """pillared pavilion at the head of a ghat"""
    M=_citymats();S=Soup();S.box(0,0,0,9,20,.8,m=5)
    for y in np.linspace(-9,9,6):
        for x in(-3.6,3.6):S.part(B.lathe(x,y,[(.62,.8),(.5,1.2),(.42,5.6),(.65,6)],12),5)
    S.box(0,0,6,9,20.4,1.3,m=1);S.box(0,0,7.3,9.8,21.2,.35,m=5);v=[(-4.7,-10.4,7.6),(4.7,-10.4,7.6),(4.7,10.4,7.6),(-4.7,10.4,7.6),(0,-10.4,10),(0,10.4,10)];S.part((v,[(0,1,4),(2,3,5),(1,2,5,4),(3,0,4,5)]),4);return S.obj('pav',M)
CLEAR=[]          # (x, y, radius) kept free of trees and houses in front of a camera
def city(sides=(-1,1),y0=-420,y1=1500,x1=760,seed=4,near=250,dens=1.,trees=True):
    pr=cityprotos();tr=B.trees() if trees else [];r=random.Random(seed);C=B.col('city')
    def put(p,x,y,z=LAND,s=1.,rz=0):
        if any(math.hypot(x-a,y-b)<q for a,b,q in CLEAR):return
        o=bpy.data.objects.new('b',p.data);o.location=(x,y,z);o.scale=(s,s,s*r.uniform(.9,1.15));o.rotation_euler=(0,0,rz);C.objects.link(o)
    for s in sides:
        x=near
        while x<x1:
            y=y0+r.uniform(0,20)
            while y<y1:
                if abs(y)>27 and not(s<0 and x<330 and 60<y<230):
                    if r.random()<.86*dens:p=pr[8] if r.random()<.035 else r.choice(pr[:8]);put(p,s*(x+r.uniform(-4,4)),y,rz=r.choice((0,math.pi/2))*(p is not pr[8])+r.uniform(-.04,.04),s=r.uniform(.85,1.2)*(1.5 if p is pr[8] else 1))
                    if tr and r.random()<.55:put(r.choice(tr),s*(x+r.uniform(-17,17)),y+13,s=r.uniform(1.,2.1))
                y+=r.uniform(24,36)*(1+max(0,y)/900)
            x+=34+max(0,x-420)*.12
        if tr:
            for i in range(46):
                y=r.uniform(y0,y1*.7)
                if abs(y)>34 and not any(a-3<y<b+3 for a,b in GHATS):put(r.choice(tr),s*(BANK+r.uniform(5,14)),y,s=r.uniform(.9,1.7))
        for a,b in GHATS[:4]:
            o=pavilion() if a==GHATS[0][0] else None
            if o:put(o,s*(BANK+7),(a+b)/2-12,s=1);B._hide(o);PV=o
            else:put(PV,s*(BANK+7),(a+b)/2,s=1)
    if -1 in sides:o=station();o.location=(-292,145,LAND)
def farshore(y=2300):
    """the river bends away: a low pale line of trees and roofs closes the view"""
    S=Soup();r=random.Random(5)
    for i in range(170):x=-1100+i*13;S.ball(x,y+r.uniform(-30,30),4,r.uniform(9,17),14,r.uniform(9,22),n=8,m=5)
    for i in range(26):x=r.uniform(-800,800);S.box(x,y-20,0,r.uniform(14,40),10,r.uniform(12,34),m=1)
    S.obj('far',[P_('farleaf','#7f9270',.9),P_('farwall','#d9cda6',.9)])
def world(n,bridge=True,deck=True,cityon=True,holes=False,pitch=2.6,rv=(),light=True,y1=2300,**k):
    if light:day(**k)
    steel();river(n);banks(holes=holes)
    if cityon:city();farshore()
    b=Bridge(pitch,deck,rv) if bridge else None
    if bridge:piers()
    return b
def piers(z=None):
    """the tops of the two finished foundations, just above the ground"""
    S=Soup()
    for s in(-1,1):S.box(s*HALF,0,-30,BOXW,BOXD,30+TB)
    return S.obj('pier',concrete())
def section(ycut=-28.2,boxes=((-1,-22.4),(1,-26.4)),deep=-95,gap=True):
    """the ground cut open along the bridge at y=ycut: soil layers, river bed, water. boxes: (side, bottom z) openings where the foundations stand"""
    xs=sorted({*np.linspace(-BANK,BANK,60).tolist(),-1600,1600,*[s*(HALF+q*BOXW/2) for s,_ in boxes for q in(-1,1)]});bed=lambda x:LAND if abs(x)>=BANK else -1-12.5*min(1,(BANK-abs(x))/75)**.7-1.2*math.sin(x*.05);v=[];f=[];m=strata()
    for a,b in zip(xs,xs[1:]):
        c=(a+b)/2;z=next((q for s,q in boxes if gap and abs(c-s*HALF)<BOXW/2),None);za,zb=(z,z) if z is not None else (bed(a+1e-6),bed(b-1e-6)) if abs(c)<BANK else (LAND,LAND);k=len(v);v+=[(a,ycut,deep),(b,ycut,deep),(b,ycut,zb),(a,ycut,za)];f.append((k,k+1,k+2,k+3))
    B.mesh('cut',v,f,m);x2=[x for x in xs if abs(x)<=BANK];v=[];f=[]
    for a,b in zip(x2,x2[1:]):k=len(v);v+=[(a,ycut-.05,bed(a)),(b,ycut-.05,bed(b)),(b,ycut-.05,0),(a,ycut-.05,0)];f.append((k,k+1,k+2,k+3))
    w=B.ground('cutwater',('#33503e','#48684d','#5f7f5c'),.05,.1,.05,rough=.25);B.mesh('cutw',v,f,w)
def monolith(h=31.4,cut=False,name='mono'):
    """the hollow box, top at z=0: 24.8 m along x, 55.31 m along y, 21 shafts of 6.25 m. cut=True keeps only the half behind y=0, so the shafts show"""
    S=Soup();tx=(BOXW-3*6.25)/4;ty=(BOXD-7*6.25)/8;xs=[-BOXW/2+i*(6.25+tx)+tx/2 for i in range(4)];ys=[-BOXD/2+i*(6.25+ty)+ty/2 for i in range(8)]
    if cut:
        for x in xs:S.box(x,BOXD/4,-h,tx,BOXD/2,h)
        for y in [q for q in ys if q>0]:S.box(0,y,-h,BOXW,ty,h)
    else:
        for x in xs:S.box(x,0,-h,tx,BOXD-.03,h)
        for y in ys:S.box(0,y,-h,BOXW-.03,ty,h-.012)
    for z in((-h+.1,) if cut else (-1.35,-h+.1)):                                      # steel bands round the box
        for s in(-1,1):S.box(s*(BOXW/2+.04),BOXD/4 if cut else 0,z,.1,BOXD/2 if cut else BOXD,1.2,m=1)
        if not cut:
            for s in(-1,1):S.box(0,s*(BOXD/2+.04),z,BOXW+.1,.1,1.2,m=1)
    return S.obj(name,[concrete(),steel()])
def shafts():
    tx=(BOXW-3*6.25)/4;ty=(BOXD-7*6.25)/8;return [(-BOXW/2+tx+3.125+i*(6.25+tx),-BOXD/2+ty+3.125+j*(6.25+ty)) for j in range(7) for i in range(3)]
# =====================================================================  boats and things on the water
def _hull(L,W,D,bow=.9,stern=.6,n=17,flat=.0,sq=2.2):
    """boat hull, bow towards -y; returns outside shell and an inner deck"""
    v=[];f=[];q=[(-1,1),(-.97,.55),(-.72,.12),(-.3,-.12),(.3,-.12),(.72,.12),(.97,.55),(1,1)]
    for i in range(n):
        t=-1+2*i/(n-1);w=W/2*max(.03,(1-abs(t)**sq*(1-.35*flat*(t>0))));up=(bow if t<0 else stern)*abs(t)**3.2
        for a,z in q:v.append((a*w,t*L/2,-D*.35+(z)*D*.75+up*(1 if z>0 else .8)))
    k=len(q)
    for i in range(n-1):
        for j in range(k-1):f.append((i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j))
    f+=[tuple(range(k)),tuple(reversed(range((n-1)*k,n*k)))];dk=[];df=[]
    for i in range(n):
        t=-1+2*i/(n-1);w=W/2*max(.03,(1-abs(t)**sq))*.97;up=(bow if t<0 else stern)*abs(t)**3.2;dk+=[(-w,t*L/2,D*.30+up*.95),(w,t*L/2,D*.30+up*.95)]
    for i in range(n-1):df.append((2*i,2*i+1,2*i+3,2*i+2))
    return (v,f),(dk,df)
def countryboat(sail=True,man=True,seed=0,n=100,hood=True):
    """wooden river boat, 11 m, bow towards -y. returns the root"""
    R=empty('boat');S=Soup();h,d=_hull(11,2.3,1.0,1.0,1.35);S.part(h,0);S.part(d,1);S.v[0]=S.v[0]
    for y in(-3,-1.6,2.6):S.box(0,y,.33,1.9,.22,.12,m=1)
    for q in(-1,1):S.tube((q*1.12,-2.5,.55),(q*1.12,2.5,.55),.05,m=2)
    o=S.obj('hull',[wood(),B.plain('hw_plank','#a97b48',.8,bump=.4,scale=5),P_('rim','#5b3218',.7)],True,.5,R)
    if hood:
        S=Soup();a=np.linspace(0,math.pi,13);v=[(math.cos(t)*1.02,y,.5+math.sin(t)*1.35) for y in(-.6,3.0) for t in a];S.add(v,[(i,i+1,14+i,13+i) for i in range(12)],0);v=[(math.cos(t)*1.08,y,.5+math.sin(t)*1.42) for y in(-.65,-.45,1.1,1.3,2.85,3.05) for t in a]
        for g in range(3):S.add(v[g*26:(g+1)*26],[(i,i+1,14+i,13+i) for i in range(12)],1)
        S.obj('hood',[B.ground('mat',('#9a7440','#c29a58','#dcb877'),2.5,.6,.03),wood()],True,.5,R)
    if sail:
        S=Soup();S.tube((0,-1.4,.3),(0,-1.4,7.6),.085,.05,m=0);S.tube((-2.2,-1.52,7.0),(2.2,-1.52,7.3),.05,m=0);S.tube((-1.9,-1.52,1.9),(1.9,-1.52,1.9),.045,m=0);r=random.Random(seed);nx,nz=6,7;v=[];f=[]
        for j in range(nz+1):
            for i in range(nx+1):a=-1+2*i/nx;c=j/nz;v.append((a*(1.85+.3*c),-1.55-.95*math.sin(c*math.pi)*(1-.35*a*a)-.12,1.95+c*5.1+.15*a*c))
        for j in range(nz):
            for i in range(nx):f.append((j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i))
        S.add(v,f,1)
        o=S.obj('sail',[wood(),orange()],True,None,R)
        for p in o.data.polygons[-42:]:
            if r.random()<.0:p.material_index=0
    S=Soup();S.tube((.5,3.6,2.3),(2.1,6.6,-.55),.045,m=0);S.box(2.2,6.75,-1.0,.3,.08,.8,m=0);S.obj('oar',[wood()],parent=R)
    if man:
        P=H.person('worker',400+seed,lod=0 if man==2 else 1);P.root.parent=R;P.root.location=(.0,3.9,.62);P.root.rotation_euler=(0,0,math.radians(20));hold(P,1,n,(.42,-.30,1.35),(.55,-.05,1.05),amp=.10)
    return R
def wake(R,L=11,W=2.3,len_=26,sp=.32):
    """foam that opens behind a boat; child of the boat"""
    v=[];f=[];fa=[]
    for s in(-1,1):
        for i in range(15):
            t=i/14;y=-L*.42+t*(L*.8+len_);x=s*(W*.12+W*.45*min(1,t*5)+max(0,y+L*.1)*sp*.42);w=.12+.75*t;k=len(v);v+=[(x-w*.5,y,.05),(x+w*.5,y,.05)];fa+=[(1-t)**1.1]*2
            if i:f.append((k-2,k-1,k+1,k))
    for i in range(9):
        t=i/8;y=L*.46+t*len_*.8;w=W*.34*(1-t*.55);k=len(v);v+=[(-w,y,.045),(w,y,.045)];fa+=[.6*(1-t)**1.6]*2
        if i:f.append((k-2,k-1,k+1,k))
    o=B.mesh('wake',v,f,foam());a=o.data.attributes.new('fade','FLOAT','POINT');a.data.foreach_set('value',fa);o.parent=R
    try:o.visible_shadow=False
    except Exception:pass
    return o
def launch():
    """small steam launch, 16 m"""
    R=empty('launch');S=Soup();h,d=_hull(16,3.8,1.7,1.0,.35,flat=.6);S.part(h,0);S.part(d,1);S.box(0,1.2,.5,2.7,7.2,1.7,m=2);S.box(0,.8,2.95,3.3,10.4,.12,m=3)
    for y in(-4,-1.4,1.2,3.8,5.8):
        for q in(-1,1):S.tube((q*1.5,y,.5),(q*1.5,y,2.95),.04,m=2)
    for y in(-1.4,.2,1.8,3.4):
        for q in(-1,1):S.box(q*1.37,y,1.2,.06,1.0,.7,m=4)
    S.tube((0,-.6,2.9),(0,-.6,5.6),.33,m=4);S.tube((0,-.6,4.7),(0,-.6,5.1),.35,m=3);S.box(0,-3.3,.5,1.7,1.5,2.2,m=2);S.box(0,-4.07,1.6,1.4,.06,.8,m=4)
    S.obj('launch',[P_('hullgreen','#27504a',.5),B.plain('hw_plank','#a97b48',.8,bump=.4,scale=5),P_('white','#f3eeda',.6),orange(),P_('dark','#3a3f46',.5)],True,.5,R);return R
def steamer():
    """two-deck paddle steamer, 46 m, bow towards -y. root['wheel'] children turn"""
    R=empty('steamer');S=Soup();h,d=_hull(46,8.6,3.4,1.5,.6,flat=.8,sq=3.2);S.part(h,0);S.part(d,1);S.box(0,2,1.0,7.4,33,2.5,m=2);S.box(0,2,3.5,8.8,36,.22,m=2);S.box(0,1,3.7,5.6,24,2.4,m=2);S.box(0,1.5,6.2,8.4,31,.2,m=3);S.box(0,-9.5,6.4,3.4,3.2,1.75,m=2);S.box(0,-9.5,8.15,4,3.8,.16,m=3)
    for y in np.arange(-14,19,2.6):
        for q in(-1,1):S.tube((q*4.1,y,3.7),(q*4.1,y,6.2),.06,m=2,n=6)
    for q in(-1,1):
        S.beams([(q*4.2,-15,z) for z in(4.2,4.65)],[(q*4.2,19,z) for z in(4.2,4.65)],.05,.06,m=2)
        for y in np.arange(-12,17,2.2):S.box(q*3.72,y,1.7,.08,1.1,.95,m=4)
        for y in np.arange(-9,12,2.2):S.box(q*2.82,y,4.4,.08,1.1,.95,m=4)
    S.box(0,-11.12,6.9,2.8,.06,.9,m=4);S.tube((0,-3.5,6.2),(0,-3.5,8.7),.85,m=4,n=18);S.tube((0,-3.5,7.3),(0,-3.5,8.1),.88,m=3,n=18);S.tube((0,-17,3),(0,-17,8.6),.12,.07,m=1)
    for q in(-1,1):S.part(B.tube((q*4.3,1,1.6),(q*6.3,1,1.6),3.0,n=26),2);S.part(B.tube((q*6.3,1,1.6),(q*6.36,1,1.6),2.4,n=26),3)
    S.obj('steamer',[P_('hullblack','#2c3036',.45),B.plain('hw_plank','#a97b48',.8,bump=.4,scale=5),P_('white','#f3eeda',.6),P_('funnelred','#c8472a',.55),P_('dark','#3a3f46',.5)],True,.5,R);S=Soup();S.box(0,0,-.55,8.75,41,.42,m=0);return R
def sail_to(R,p0,p1,f0,f1,bob=.06,yaw=None):
    """move a boat in a straight line, bow first, bobbing"""
    a,b=V(p0),V(p1);d=b-a;y=math.atan2(d.x,-d.y) if yaw is None else yaw
    for f in range(f0,f1+1,3):
        t=(f-f0)/max(1,f1-f0);p=a.lerp(b,t);R.location=(p.x,p.y,p.z+bob*math.sin(f*.13+a.x));R.rotation_euler=(.35*bob*math.sin(f*.11+a.y),.5*bob*math.sin(f*.09+a.x),y);R.keyframe_insert('location',frame=f);R.keyframe_insert('rotation_euler',frame=f)
def pontoon(L=34,W=15):
    S=Soup();S.box(0,0,-1,L,W,2.4,m=0);S.box(0,0,1.4,L+.6,W+.6,.18,m=1)
    for x in np.linspace(-L/2+1,L/2-1,6):
        for s in(-1,1):S.tube((x,s*W/2,1.5),(x,s*W/2,2.1),.16,m=0)
    for x in np.linspace(-L/2+2,L/2-2,9):
        for s in(-1,1):S.tube((x,s*(W/2+.25),-.2),(x,s*(W/2+.25),1.2),.22,m=2,n=8)
    return S.obj('pontoon',[P_('oxide','#8a4a35',.7),B.plain('hw_plank','#a97b48',.8,bump=.4,scale=5),P_('dark','#3a3f46',.5)])
def balloon():
    """barrage balloon, 19 m long, nose towards -y, centre at 0"""
    S=Soup();v,f=B.ball(0,0,0,3.7,9.5,3.7,n=28,m=22,rot=None);v=[(x*(1-.018*y) ,y,z*(1-.018*y)) for x,y,z in v];S.part((v,f),0)
    for a in(90,210,330):
        c,s=math.cos(math.radians(a)),math.sin(math.radians(a));R=Matrix.Rotation(math.radians(a-90),3,'Y');S.part(B.ball(c*3.6,7.2,s*3.6,1.0,3.6,2.9,n=14,m=10,rot=R.inverted()),0)
    for y in(-5,-1.5,2,5.4):S.part(ring((0,y,0),3.7*math.sqrt(max(0,1-(y/9.5)**2))*(1-.018*y)+.02,.05),1)
    return S.obj('balloon',[B.ground('silver',('#a9b6c2','#c9d3da','#e6ebee'),.5,.25,.05,rough=.35),P_('seam','#7f8d9b',.5)],True,None)
def ring(c,r,t,ax='y',n=36,m=6):
    v=[];f=[]
    for i in range(n):
        a=TAU*i/n
        for j in range(m):b=TAU*j/m;q=r+t*math.cos(b);p=(q*math.cos(a),t*math.sin(b),q*math.sin(a));p=p if ax=='y' else ((p[0],p[2],p[1]) if ax=='z' else (p[1],p[0],p[2]));v.append((c[0]+p[0],c[1]+p[1],c[2]+p[2]))
    for i in range(n):
        for j in range(m):f.append((i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m))
    return v,f
def rope(a,b,r=.05,sag=0.,mat=None,n=12):
    S=Soup();a,b=V(a),V(b);p=[a.lerp(b,i/n)+V((0,0,-sag*4*(i/n)*(1-i/n))) for i in range(n+1)]
    for q,w in zip(p,p[1:]):S.tube(q,w,r,n=6)
    return S.obj('rope',mat or P_('rope','#b89a63',.9))
# =====================================================================  machines
class Crane:
    """creeper crane. root sits on the top chord; +x is the way it climbs. pose(frame, slew, luff, drop)"""
    def __init__(c,boom=27.,scale=1.,load=True):
        c.R=empty('crane');c.L=boom;st=steel();og=orange();dk=P_('dark','#3a3f46',.5);S=Soup()
        S.beams([(x,-YT,1.2) for x in(-4,4)],[(x,YT,1.2) for x in(-4,4)],.8,1.1);S.beams([(-5,y,.75) for y in(-YT,YT)],[(5,y,.75) for y in(-YT,YT)],.9,.7);S.beams([(-4,0,1.4)],[(4,0,1.4)],1.4,.9)
        for y in(-YT,YT):
            for x in(-4,-1.4,1.4,4):S.tube((x,y-.45,.42),(x,y+.45,.42),.42,m=1,n=14)
        S.box(0,0,1.75,5.6,5.0,.35);S.box(3.9,0,1.76,2.6,8,.12);S.obj('crbase',[og,dk],parent=c.R)
        c.S=empty('slew',(0,0,2.1),c.R);S=Soup();S.part(B.lathe(0,0,[(2.3,0),(2.3,.5)],22),1);S.box(-2.2,0,.5,4.2,3.6,.3);S.box(-3.0,0,.8,2.4,3.2,2.4,m=2);S.box(-3.0,0,3.2,2.9,3.7,.18);S.box(-1.78,0,1.7,.06,2.3,1.1,m=1)
        S.tube((-1.2,-1.5,1.4),(-1.2,1.5,1.4),.55,m=1,n=16)
        S.beams([(1.6,-1.5,.6),(1.6,1.5,.6),(-4,-1.4,.7),(-4,1.4,.7)],[(-.6,-.3,8.6),(-.6,.3,8.6),(-.6,-.3,8.6),(-.6,.3,8.6)],.28,.28);S.box(-.6,0,8.4,.7,1.2,.6);S.obj('crcab',[og,dk,P_('cream','#ead9ad',.8)],parent=c.S)
        c.B=empty('boom',(2.0,0,.9),c.S);S=Soup();n=int(boom/2.2)
        for q in(-1,1):
            for z in(-1,1):S.beams([(0,q*.35,z*.15),(3,q*.75,z*.65),(boom-3,q*.6,z*.55)],[(3,q*.75,z*.65),(boom-3,q*.6,z*.55),(boom,q*.18,z*.12)],.16,.16)
        t=np.linspace(3,boom-3,n+1);A=[];C=[]
        for i in range(n):
            for q in(-1,1):A.append((t[i],q*.7,-.6));C.append((t[i+1],q*.7,.6));A.append((t[i],-.7*q,.6*q*(1 if i%2 else -1)));C.append((t[i+1],.7*q,.6*q*(1 if i%2 else -1)))
        S.beams(A,C,.09,.09);S.tube((boom,-.25,0),(boom,.25,0),.42,m=1,n=14);S.obj('crboom',[og,dk],parent=c.B)
        c.K=empty('hook',(0,0,0),c.S);S=Soup();S.box(0,0,-.2,.5,.35,.9,m=1);S.part(ring((0,0,-.55),.24,.07),1);S.obj('crhook',[og,dk],parent=c.K);S=Soup();S.tube((-.12,0,0),(-.12,0,1),.045,m=0,n=6);S.tube((.12,0,0),(.12,0,1),.045,m=0,n=6);c.W=S.obj('crwire',P_('wire','#30353b',.6),parent=c.S);S=Soup();S.tube((0,0,0),(0,0,1),.06,n=6);c.G=S.obj('crguy',P_('wire','#30353b',.6),parent=c.S);c.G.rotation_mode='QUATERNION';c.load=None
    def tip(c,luff):a=math.radians(luff);return V((2.0+math.cos(a)*c.L,0,.9+math.sin(a)*c.L))
    def pose(c,f,slew=0,luff=45,drop=10):
        c.S.rotation_euler=(0,0,math.radians(slew));c.B.rotation_euler=(0,-math.radians(luff),0);t=c.tip(luff);c.K.location=t-V((0,0,drop));c.W.location=c.K.location+V((0,0,.6));c.W.scale=(1,1,max(.1,drop-.6));a=V((-.6,0,8.9));d=t-a;c.G.location=a;c.G.scale=(1,1,d.length);c.G.rotation_quaternion=d.to_track_quat('Z','Y')
        for o,q in((c.S,'rotation_euler'),(c.B,'rotation_euler'),(c.K,'location'),(c.W,'location'),(c.W,'scale'),(c.G,'scale'),(c.G,'rotation_quaternion')):o.keyframe_insert(q,frame=f)
    def run(c,keys,f0,f1):
        """keys=[(k 0..1, slew, luff, drop),...] smoothly on every second frame"""
        for f in range(f0,f1+1,2):
            k=(f-f0)/max(1,f1-f0);i=0
            while i<len(keys)-2 and k>keys[i+1][0]:i+=1
            a,b=keys[i],keys[i+1];u=B.ease(max(0,min(1,(k-a[0])/(b[0]-a[0]))));c.pose(f,*[a[j]+(b[j]-a[j])*u for j in(1,2,3)])
    def hang(c,o,dz=-1.):o.parent=c.K;o.location=(0,0,dz)
def girder(L=11,w=1.,h=1.3,rv=True,mat=None):
    """a riveted, laced beam along x, centred"""
    S=Soup();S.laced((-L/2,0,0),(L/2,0,0),h,w,1.0,flange=.26,bar=.1)
    for s in(-1,1):S.beams([(-L/2,0,s*h/2)],[(L/2,0,s*h/2)],w*1.05,.05)
    if rv:
        xs=np.arange(-L/2+.15,L/2,.24)
        for s in(-1,1):
            for z in(-1,1):S.rivets([(x,s*w/2,z*h*.38) for x in xs],(0,s,0),.035,n=7);S.rivets([(x,s*w*.36,z*(h/2+.025)) for x in xs],(0,0,z),.035,n=7)
    return S.obj('girder',mat or steel())
def grab():
    """clamshell bucket: root, two jaws that open, a lump of clay inside"""
    R=empty('grab');S=Soup();S.box(0,0,1.7,1.1,.9,.7);S.tube((-.2,0,2.4),(-.2,0,3),.06);S.tube((.2,0,2.4),(.2,0,3),.06);S.part(ring((0,0,3.05),.3,.07))
    for q in(-1,1):S.beams([(q*.45,s*.6,1.9) for s in(-1,1)],[(q*1.15,s*.6,.75) for s in(-1,1)],.12,.12)
    S.obj('grabhead',[P_('oxide','#b5532f',.6)],parent=R);J=[]
    for q in(-1,1):
        e=empty('jaw',(0,0,1.45),R);S=Soup();a=np.linspace(0,math.pi/2,9);v=[(q*1.45*math.sin(t),y,-1.45*math.cos(t)) for y in(-.85,.85) for t in a]+[(0,-.85,0),(0,.85,0)];f=[(i,i+1,10+i,9+i) for i in range(8)]+[(18,)+tuple(range(9)),(19,)+tuple(range(17,8,-1))];S.part((v,f),0)
        for y in(-.55,0,.55):S.box(q*.09,y,-1.54,.16,.2,.16,m=1)
        S.obj('jawm',[P_('oxide','#b5532f',.6),steel()],parent=e);J.append(e)
    S=Soup();v,f=B.ball(0,0,1.25,1.25,.85,.75,n=18,m=12);v=[tuple(V(p)*(1+.16*B.noise.noise(V(p)*2.2))) for p in v];S.part((v,f));C=S.obj('clay',clay(),True,None,R);R['n']=1;return R,J,C
def jaws(J,frames):
    """frames=[(frame, opening angle)]"""
    for f,a in frames:
        for q,e in zip((-1,1),J):e.rotation_euler=(0,-q*math.radians(a),0);e.keyframe_insert('rotation_euler',frame=f)
def derrick(h=16,reach=11):
    """a simple guyed derrick for the pit edge: root at the foot, arm towards +x"""
    S=Soup();S.laced((0,0,0),(0,0,h),.8,.8,1.2,flange=.2,bar=.08);S.laced((0,0,1.5),(reach,0,h*.92),.6,.6,1.2,flange=.2,bar=.08);S.tube((0,0,h),(reach,0,h*.92),.05);S.box(-1.6,0,0,2.4,2.2,1.8,m=1);S.tube((-1.6,-1.3,1.6),(-1.6,1.3,1.6),.5,m=2)
    for a in(140,220):S.beams([(0,0,h)],[(math.cos(math.radians(a))*9,math.sin(math.radians(a))*9,0)],.3,.3)
    return S.obj('derrick',[orange(),P_('cream','#ead9ad',.8),P_('dark','#3a3f46',.5)])
def jack(big=1.):
    """hydraulic jack lying along x: body at x<0, piston moves out to +x. returns root, piston"""
    R=empty('jack');S=Soup();S.part(B.tube((-1.5,0,0),(0,0,0),.52,n=30),0);S.part(B.tube((-1.62,0,0),(-1.5,0,0),.62,n=30),1);S.part(B.tube((-.18,0,0),(.05,0,0),.60,n=30),1);S.part(B.tube((-1.15,0,.5),(-1.15,0,.82),.09,n=12),2);S.part(B.tube((-1.15,0,.8),(-1.15,.0,.86),.15,n=12),2);S.box(-.8,0,-.72,1.2,.9,.22,m=1)
    for i in range(12):a=TAU*i/12;S.part(B.tube((.05,math.cos(a)*.5,math.sin(a)*.5),(.11,math.cos(a)*.5,math.sin(a)*.5),.045,n=6),2)
    S.obj('jackb',[P_('jackblue','#2f6485',.35),P_('jackred','#cf5a26',.45),P_('brass','#c9a048',.3,metal=.8)],True,.5,R);S=Soup();S.part(B.tube((-1.3,0,0),(.42,0,0),.36,n=30),0);S.part(B.tube((.42,0,0),(.56,0,0),.50,n=30),1);P=S.obj('jackp',[P_('chrome','#dfe6ea',.12,metal=.95),steel()],True,.5,R);return R,P
def tram(lit=True):
    """two-car 1940s tram, front towards -x, wheels on z=0, 17 m"""
    R=empty('tram');M=[P_('tramgreen','#2f6a58',.4),P_('tramcream','#f0e2b8',.45),P_('tramwin','#ffc566',.25,emit=3.2 if lit else 0) if lit else P_('tramglass','#53707c',.15),P_('dark','#3a3f46',.5),P_('tramlight','#fff0c8',.3,emit=22 if lit else .5),wood()]
    for x0 in(-4.6,4.6):
        S=Soup();L=8.4;S.box(x0,0,.55,L,2.15,1.15,m=0);S.box(x0,0,1.7,L,2.17,.12,m=1);S.box(x0,0,1.82,L-.1,1.95,.95,m=2);S.box(x0,0,2.77,L+.2,2.25,.18,m=1);S.box(x0,0,2.95,L,1.9,.3,m=0,taper=.9);S.box(x0,0,.30,L-1,1.8,.3,m=3)
        for i in range(8):
            for s in(-1,1):S.box(x0-L/2+.12+i*(L-.24)/7,s*1.03,1.8,.16,.12,1.0,m=1)
        for s in(-1,1):
            for q in(-.7,.7):S.box(x0+s*L/2,q,1.78,.12,.14,1.0,m=1)
            S.box(x0,s*1.09,1.25,L-.3,.03,.08,m=1);S.box(x0+s*(L/2),0,.6,.14,2.0,1.1,m=1)
        for x in(-2,-.8,.8,2):
            for s in(-1,1):S.part(B.tube((x0+x,s*.68,.34),(x0+x,s*.80,.34),.34,n=16),3)
        S.obj('car',M,parent=R)
    S=Soup();S.part(B.tube((-9.0,0,1.15),(-8.85,0,1.15),.20,n=16),4);S.tube((-3,0,3.2),(1.5,0,5.3),.04,m=3);S.box(0,0,.5,1.4,.2,.14,m=3);S.obj('tramx',M,parent=R)
    if lit:
        d=bpy.data.lights.new('head','SPOT');d.energy=9000;d.spot_size=math.radians(62);d.spot_blend=.6;d.color=(1,.82,.5);o=B.link(bpy.data.objects.new('head',d));o.parent=R;o.location=(-9.15,0,1.3);o.rotation_euler=(math.radians(78),0,math.radians(90))
        for x in(-4.6,4.6):
            for s in(-1,1):lamp((x,s*2.0,2.2),190,(1,.66,.3),.5,R)
    return R
def wagon():
    S=Soup();S.box(0,0,.95,7.6,2.6,.28,m=0)
    for x in(-2.6,-1.4,1.4,2.6):
        for s in(-1,1):S.part(B.tube((x,s*.68,.46),(x,s*.84,.46),.46,n=16),1)
    for x in(-3,-1,1,3):
        for s in(-1,1):S.box(x,s*1.28,1.2,.12,.1,.9,m=0)
    for s in(-1,1):S.part(B.tube((s*3.8,0,1.05),(s*4.1,0,1.05),.12,n=10),1)
    return S.obj('wagon',[P_('oxide','#8a4a35',.7),P_('dark','#3a3f46',.5)])
def steelstack(mat):
    """beams and plates tied on a wagon"""
    S=Soup()
    for j in range(4):
        for i in range(5-j%2):
            y=-1.0+i*.5+(j%2)*.25;z=1.24+j*.36;S.beams([(-3.4,y,z+.03),(-3.4,y,z+.31)],[(3.4,y,z+.03),(3.4,y,z+.31)],.42,.05);S.beams([(-3.4,y,z+.17)],[(3.4,y,z+.17)],.06,.26)
    return S.obj('stack',mat)
def loco():
    S=Soup();S.part(B.tube((-4.4,0,2.4),(1.2,0,2.4),.95,n=24),0);S.part(B.tube((-5.2,0,2.4),(-4.4,0,2.4),1.02,n=24),0);S.tube((-4.7,0,3.2),(-4.7,0,4.6),.26,.34,m=0,n=16);S.part(B.lathe(-2.6,0,[(.45,3.1),(.45,3.7),(.2,4.0)],16),1);S.box(2.4,0,1.2,2.6,2.7,2.5,m=2);S.box(2.4,0,3.7,3.2,3.1,.16,m=0);S.box(-1,0,1.1,9,2.5,.3,m=3);S.box(5.8,0,1.1,3.4,2.6,1.9,m=2)
    for x in(-3,-1.2,.6):
        for s in(-1,1):S.part(B.tube((x,s*.8,.8),(x,s*.98,.8),.8,n=20),3)
    for x in(2.6,4.8,6.6):
        for s in(-1,1):S.part(B.tube((x,s*.8,.5),(x,s*.98,.5),.5,n=16),3)
    return S.obj('loco',[P_('locoblack','#2b3036',.4),P_('brass','#c9a048',.3,metal=.8),P_('hullgreen','#27504a',.5),P_('funnelred','#c8472a',.55)],True,.5)
def elephant():
    """2.8 m at the shoulder, about 5 t, facing -y; returns (body, trunk) meshes under a root"""
    m=B.ground('eleph',('#85807a','#a09a92','#b9b2a8'),1.2,.5,.03);S=Soup();S.ball(0,.3,1.95,.98,1.65,1.0,n=20,m=14);S.ball(0,-.75,2.12,.80,.95,.88,n=18,m=12);S.ball(0,-1.75,2.45,.56,.62,.66,n=18,m=12);S.ball(0,-1.72,2.82,.40,.42,.36,n=14,m=9)
    for x in(-.52,.52):
        for y in(-.85,1.15):S.tube((x,y,1.7),(x,y+.03,.55),.37,.27,n=14);S.tube((x,y+.03,.56),(x,y,0),.26,.31,n=14)
    for q in(-1,1):
        R=Matrix.Rotation(q*.5,3,'Z');S.ball(q*.78,-1.42,2.32,.55,.07,.68,n=16,m=10,rot=R);S.tube((q*.30,-2.1,2.05),(q*.36,-2.75,1.75),.075,.03,m=1);S.part(B.ball(q*.43,-2.08,2.55,.05,n=8,m=6),2)
    S.tube((0,1.85,2.3),(.05,2.15,1.2),.05,.03);a=S.obj('elbody',[m,P_('tusk','#f4ecd6',.4),P_('dark','#3a3f46',.5)],True,None);S=Soup();p=[(0,0,0),(0,-.32,-.35),(0,-.42,-.85),(0,-.38,-1.35),(0,-.52,-1.75)];r=[.30,.24,.18,.13,.09]
    for i in range(4):S.tube(p[i],p[i+1],r[i],r[i+1],n=14);S.ball(*p[i+1],r[i+1],n=14,m=8)
    return B._hide(a),B._hide(S.obj('trunk',m,True,None))
def elephants(pts,n,seed=1,face=0.):
    """instances with swinging trunks, six different rhythms"""
    a,t=elephant();r=random.Random(seed);C=[]
    for i in range(6):
        c=bpy.data.collections.new('eleph%d'%i);b=bpy.data.objects.new('eb',a.data);c.objects.link(b);q=bpy.data.objects.new('et',t.data);q.location=(0,-2.12,2.35);c.objects.link(q);C.append(c);ph=i*1.05
        for f in range(1,n+1,4):q.rotation_euler=(.18*math.sin(f*.11+ph)+.05,.28*math.sin(f*.085+ph*2),0);q.keyframe_insert('rotation_euler',frame=f)
        for f in range(1,n+1,6):b.rotation_euler=(0,.018*math.sin(f*.08+ph),0);b.keyframe_insert('rotation_euler',frame=f)
    out=[];H_=B.col('herd')
    for p in pts:e=bpy.data.objects.new('el',None);e.instance_type='COLLECTION';e.instance_collection=r.choice(C);e.location=p;s=r.uniform(.96,1.04);e.scale=(s,)*3;e.rotation_euler=(0,0,face+r.uniform(-.12,.12));H_.objects.link(e);out.append(e)
    return out
def court():
    """tennis court, 23.77 x 10.97 m, long side along x"""
    w=P_('chalkw','#fbf8ec',.7);S=Soup();S.box(0,0,0,23.77,10.9,.18,m=0);z=.19;t=.12
    for y in(-5.4,-4.11,4.11,5.4):S.box(0,y,z,23.6,t,.01,m=1)
    for x in(-11.7,11.7,):S.box(x,0,z,t,10.9,.01,m=1)
    for x in(-6.4,6.4):S.box(x,0,z,t,8.23,.01,m=1)
    S.box(0,0,z,12.8,t,.01,m=1);S.box(0,0,.95,.07,11.2,.12,m=1)
    for y in np.linspace(-5.4,5.4,28):S.box(0,y,.2,.03,.035,.8,m=2)
    for zz in np.linspace(.3,.9,6):S.box(0,0,zz,.03,10.9,.025,m=2)
    for s in(-1,1):S.part(B.tube((0,s*5.6,.1),(0,s*5.6,1.1),.07),2)
    return S.obj('court',[B.ground('court',('#2f7a5c','#3d8f6c','#54a47f'),.7,.1,.01),w,P_('dark','#3a3f46',.5)])
def flats():
    """ten-storey block of flats, 30 m high, base at z=0"""
    S=Soup()
    for i in range(10):
        z=i*3.;S.box(0,0,z,11,9,2.8,m=0);S.box(0,0,z+2.8,11.5,9.5,.2,m=1)
        for x in(-3.6,-1.2,1.2,3.6):S.box(x,-4.52,z+.8,1.4,.08,1.35,m=2)
        for x in(-3.6,1.2):S.box(x+1.2,-5.0,z+.02,4.2,1.0,.12,m=1);S.box(x+1.2,-5.48,z+.1,4.2,.05,.75,m=3)
        for y in(-2.4,0,2.4):S.box(-5.52,y,z+.8,.08,1.3,1.35,m=2);S.box(5.52,y,z+.8,.08,1.3,1.35,m=2)
    S.box(0,0,30,11.4,9.4,.5,m=1);return S.obj('flats',[P_('flat','#f4e3bd',.7),P_('trim','#f6ecd0',.8),P_('flatwin','#35566b',.2),orange()])
def nutbolt(r=.05):
    """hexagon bolt head with a nut's collar, standing on z=0"""
    S=Soup();S.part(B.lathe(0,0,[(r*1.25,0),(r*1.25,r*.18)],20),0);S.part(B.lathe(0,0,[(r,r*.18),(r,r*.85),(r*.86,r)],6),0);S.part(B.lathe(0,0,[(r*.5,r),(r*.5,r*1.5),(r*.42,r*1.6)],14),1);return S.obj('bolt',[P_('boltsteel','#c4ccd2',.3,metal=.7),P_('brass','#c9a048',.3,metal=.8)])
def brazier():
    """rivet fire on three legs: glowing coals, 0.8 m high"""
    S=Soup();S.part(B.lathe(0,0,[(.20,.42),(.34,.55),(.36,.80),(.33,.80),(.30,.62)],20),0);r=random.Random(2)
    for i in range(3):a=i*TAU/3;S.tube((math.cos(a)*.24,math.sin(a)*.24,.5),(math.cos(a)*.36,math.sin(a)*.36,0),.025,m=0)
    for i in range(46):a=r.uniform(0,6.28);q=.28*math.sqrt(r.random());S.part(B.ball(math.cos(a)*q,math.sin(a)*q,.76+r.uniform(-.03,.05),r.uniform(.04,.065),n=7,m=5),1 if i%3 else 2)
    return S.obj('brazier',[P_('dark','#3a3f46',.5),glow('coal','#ff6a08',.85),P_('coal2','#2a2220',.9)])
def rivet(r=.045,L=.16,mat=None):
    """one loose rivet, head up, base of the head at z=0"""
    S=Soup();S.rivets([(0,0,0)],(0,0,1),r,n=16);S.part(B.tube((0,0,-L),(0,0,.0),r*.56,n=14));return S.obj('rivet',mat or hot(),True,.7)
def lantern(lit=True):
    S=Soup();S.part(B.lathe(0,0,[(.10,0),(.11,.03),(.08,.07)],16),0);S.part(B.lathe(0,0,[(.065,.07),(.085,.13),(.06,.22)],16),1);S.part(B.lathe(0,0,[(.08,.22),(.05,.27),(.02,.29)],16),0);S.part(ring((0,0,.27),.10,.008),0);return S.obj('lantern',[P_('dark','#3a3f46',.5),P_('lampglass','#ffb648',.3,emit=14 if lit else .3)],True,.6)
def teaglass():
    S=Soup();S.part(B.lathe(0,0,[(.026,0),(.030,.01),(.036,.085),(.033,.085),(.028,.012)],18),0);S.part(B.lathe(0,0,[(.028,.012),(.032,.066)],18),1);g=P_('glassy','#dfe9e4',.05);g.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.32;blended(g);return S.obj('tea',[g,P_('tea','#c8641c',.2,emit=.22)],True,.6)
# =====================================================================  moving bits: smoke, sparks, clay
def puffs(name,colr,a=.13):
    k='puff_'+name
    if k in B._M:return B._M[k]
    m,nt,b=B._nt(k);b.inputs['Base Color'].default_value=B.rgb(colr);b.inputs['Roughness'].default_value=1;lw=B._n(nt,'ShaderNodeLayerWeight');lw.inputs[0].default_value=.35;mr=B._n(nt,'ShaderNodeMapRange');mr.inputs[1].default_value=0;mr.interpolation_type='SMOOTHERSTEP';mr.inputs[2].default_value=.92;mr.inputs[3].default_value=a;mr.inputs[4].default_value=0;nt.links.new(lw.outputs['Facing'],mr.inputs[0]);nt.links.new(mr.outputs[0],b.inputs['Alpha']);blended(m);B._M[k]=m;return m
def _puffmesh(m):
    q=bpy.data.meshes.get('puff_'+m.name)
    if not q:v,f=B.ball(0,0,0,1,n=16,m=10);o=B._hide(B.mesh('puff_'+m.name,v,f,m,True));q=o.data
    return q
def smoke(src,n,every=3,r0=.5,grow=5.,rise=3.,drift=(0,1.6),life=70,pre=60,colr='#cfcfc6',a=.20,seed=1):
    """funnel smoke. src(f) -> world point at frame f; puffs born every few frames, also before frame 1"""
    r=random.Random(seed);me=_puffmesh(puffs('smoke'+colr,colr,a))
    for f in range(-pre,n,every):
        o=B.link(bpy.data.objects.new('smoke',me));p=V(src(f));j=V((r.uniform(-.3,.3),r.uniform(-.3,.3),0))
        try:o.visible_shadow=False
        except Exception:pass
        o.scale=(.001,)*3;o.keyframe_insert('scale',frame=f-1)
        for i in range(6):
            t=i/5;s=r0*(1+grow*t**.8)*(1 if i<5 else .01);o.scale=(s,)*3;q=t*life/24;o.location=p+V((drift[0]*q,drift[1]*q,rise*q*(1-.35*t)))+j*t*grow*r0;o.keyframe_insert('scale',frame=f+int(t*life));o.keyframe_insert('location',frame=f+int(t*life))
def dust(pos,f0,f1,n=14,r0=1.2,seed=3,colr='#d8c6a8',a=.14,flat=1.):
    r=random.Random(seed);me=_puffmesh(puffs('dust'+colr,colr,a))
    for i in range(n):
        o=B.link(bpy.data.objects.new('puff',me));s=f0+int((f1-f0)*r.random()*.8);p=V(pos)+V((r.uniform(-1,1)*r0*2,r.uniform(-1,1)*r0*2,0));L=r.randint(20,40)
        try:o.visible_shadow=False
        except Exception:pass
        for k,(e,z) in enumerate(((0,0),(.35,.7),(1,1.25))):q=max(.001,e*r0*(1 if k<2 else 1.5));o.scale=(q,q,q*flat);o.location=p+V((0,0,z*r0*flat));o.keyframe_insert('scale',frame=s+int(L*k/2));o.keyframe_insert('location',frame=s+int(L*k/2))
        o.scale=(.001,)*3;o.keyframe_insert('scale',frame=s+L+1)
def sparks(pos,frames,n=16,seed=1,s=.012,v=3.2,dirn=(0,-.4,.5),spread=1.,life=14,mat=None,g=9.8):
    """orange sparks thrown from pos at every strike; pos may be a function of the frame"""
    r=random.Random(seed);m=mat or glow('spark','#ff8c1c',1.7);v_,f_=B.ball(0,0,0,1,n=6,m=4);me=B._hide(B.mesh('spk',v_,f_,m)).data
    for f in frames:
        for i in range(n):
            o=B.link(bpy.data.objects.new('sp',me));d=(V((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1)))*spread*.55+V(dirn)).normalized()*v*r.uniform(.35,1.25);p0=V(pos(f) if callable(pos) else pos);S=s*r.uniform(.5,1.3);L=int(life*r.uniform(.5,1));o.rotation_mode='QUATERNION'
            o.scale=(0,0,0);o.keyframe_insert('scale',frame=f-1)
            for k in range(0,L+1,2):
                t=k/24;w=d+V((0,0,-g*t));o.location=p0+d*t+V((0,0,-g/2*t*t));o.rotation_quaternion=w.to_track_quat('Z','Y');u=1-k/L*.7;o.scale=(S*u,S*u,S*u*(1+w.length*1.3));o.keyframe_insert('location',frame=f+k);o.keyframe_insert('rotation_quaternion',frame=f+k);o.keyframe_insert('scale',frame=f+k)
            o.scale=(0,0,0);o.keyframe_insert('scale',frame=f+L+2)
def toss(o,p0,p1,f0,f1,h=1.,spin=2.):
    """throw an object in an arc"""
    p0,p1=V(p0),V(p1)
    for f in range(f0,f1+1):t=(f-f0)/max(1,f1-f0);o.location=p0.lerp(p1,t)+V((0,0,h*4*t*(1-t)));o.rotation_euler=(spin*TAU*t,.6*spin*t,0);o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
# =====================================================================  people at this work (built on people.py, which stays untouched)
ID=H.ID;Rx,Ry,Rz=H.Rx,H.Ry,H.Rz
def act(P,f0,f1,fn,tools=(),idle=.7):
    """own animation: fn(p,i,n) changes a standing pose; arms are set with reach()"""
    n=f1-f0+1;bl=H._blinks(P,n,5);ps=[]
    for i in range(n):
        p=H._idle(P,i,n,idle,False);p.face(bl[i]);q=fn(p,i,n) or p;ps.append(q)
    H._show(P,f0,tools);H._apply(P,f0,ps);return P
def reach(p,S,pt,thumb=(0,0,1),fing=(0,-1,0),pole=None,curl=.9,grip=True):
    """hand S takes hold at pt (person space, metres)"""
    x=1 if S=='L' else -1;Q=p.handq(S,V(thumb),V(fing));t=V(pt);w=p.gripwr(S,t,Q) if grip else t;p.arm(S,w,Q,pole or V((x*.6,.7,-.6)));p.curl(S,curl,thumb=.7*curl)
def wave(P,f0,f1,S='R',other=True,ph=0,look=None):
    lk=H._loc(P,look,f0) if look else None
    def fn(p,i,n):
        x=1 if S=='L' else -1;a=H.S01(i/9+.35);w=math.sin(i*.52+ph);p.add('chest',Rz(-6*x*a));reach(p,S,V((x*(.34+.20*w*a),-.16,1.0+.92*a)),(-x*.5*w,.0,1),(-x*.2+x*.45*w,-.25,1),V((x,.2,-.3)),.12,False)
        if other:reach(p,'R' if x>0 else 'L',V((-x*(.40+.16*w*a),-.16,.95+.86*a)),(x*.5,0,1),(x*.2-x*.4*w,-.25,1),V((-x,.2,-.3)),.12,False)
        if lk:p.look(lk,.9)
        p.face(0,0,0,jaw=5+4*math.sin(i*.4),brow=4)
    return act(P,f0,f1,fn)
def hold(P,f0,f1,a,b,amp=.0,sp=.11,look=None,lean=8):
    """both hands on a pole or rope: a = right hand, b = left hand, pushed and pulled by amp"""
    lk=H._loc(P,look,f0) if look else None
    def fn(p,i,n):
        w=math.sin(i*sp+P.seed)*amp;p.add('spine',Rx(lean+30*w));p.add('chest',Rx(lean*.5+18*w));d=(V(a)-V(b)).normalized();reach(p,'R',V(a)+V((0,-w,w*.35)),d,(.5,-.7,0));reach(p,'L',V(b)+V((0,-w,w*.35)),d,(-.5,-.7,0))
        if lk:p.look(lk,.85)
    return act(P,f0,f1,fn)
def haul(P,f0,f1,z=1.05,every=26,back=.10):
    """pull a rope hand over hand, leaning back; the rope comes from -y"""
    def fn(p,i,n):
        t=(i%every)/every;w=math.sin(TAU*t);p.loc=p.J['hips']+V((0,.05+back*(.5+.5*w),-.07));p.set('hips',Rx(-10-7*w));p.set('spine',Rx(6));p.set('chest',Rx(8),Rz(8*w));p.leg('L',V((.13,-.34,p.J['footL'].z)),Rz(8));p.leg('R',V((-.14,.24,p.J['footR'].z)),Rz(-20))
        reach(p,'R',(-.06,-.50+.17*w,z+.03),(0,-1,.1),(1,0,-.2));reach(p,'L',(.06,-.50-.17*w,z+.06),(0,-1,.1),(-1,0,-.2));p.set('neck',Rx(4));p.set('head',Rx(2));p.face(0,0,0,jaw=2+3*max(0,w),brow=-3)
    return act(P,f0,f1,fn)
def startle(P,f0,f1,at,look=None):
    """stands, then the ground jumps: knees bend, arms fly out, wide eyes"""
    lk=H._loc(P,look,f0) if look else None
    def fn(p,i,n):
        t=i-at;k=0 if t<0 else H.S01(t/4)*(1-.45*H.S01((t-14)/16));sw=math.sin(t*.9)*math.exp(-max(0,t)/9) if t>=0 else 0
        if k:
            p.loc=p.J['hips']+V((.03*sw,.10*k,-.20*k));p.set('hips',Rx(16*k),Ry(5*sw));p.set('spine',Rx(6*k),Ry(-8*sw));p.set('chest',Rx(2*k));p.leg('L',V((.12+.12*k,-.10*k,p.J['footL'].z)),Rz(14));p.leg('R',V((-.12-.12*k,.06*k,p.J['footR'].z)),Rz(-14));q=H.mixp(H._idle(P,i,n,.7,False),p,1.)
            for S,x in H.SD:reach(p,S,V((x*(.24+.42*k),-.22-.16*k,.80+(.42+.12*sw*x)*k)),(-x*.3,-.4,1),(x*.5,-.8,.2),V((x*.5,.8,-.6)),.10,False)
        if lk and t>=-2:p.look(lk,min(1,k+.25))
        p.face(0,0,0,jaw=11*k,brow=9*k)
    return act(P,f0,f1,fn)
def shake(P,f0,f1,meet,at,look):
    """step up and shake hands: meet = world point of the hands, at = frame they touch"""
    m=H._loc(P,meet,f0);lk=H._loc(P,look,f0)
    def fn(p,i,n):
        f=i+f0;k=H.S01((f-at+13)/13);w=.045*math.sin((f-at)*.75)*(f>=at);p.add('spine',Rx(5*k));p.add('chest',Rz(9*k),Rx(3*k));t=V((-.20,-.02,.88)).lerp(m+V((0,0,w)),k);reach(p,'R',t,(0,0,1),(.05,-1,-.05),V((-.5,.8,-.6)),.28+.34*H.S01((f-at)/4));p.look(lk,.9);j=H.S01((f-at)/6);p.face(0,0,0,jaw=5*j*(.6+.4*math.sin(i*.5)),brow=5*k)
        if j>0:reach(p,'L',V((.26,-.06,.92)).lerp(V((m.x+.16,m.y+.10,m.z+.16)),j),(-.4,0,.9),(-.55,-.8,-.1),V((.8,.5,-.4)),.25)
    return act(P,f0,f1,fn)
def _tongs(P,S='R'):
    if 'tongs' in P.tools:return P.tools['tongs']
    p=[]
    for q in(-1,1):C=np.array([[q*.012,0,-.12],[q*.010,0,.10],[0,0,.30],[-q*.030,0,.36],[-q*.022,0,.46]]);v,f=H.tubes(C[None],np.full((1,5),.0085),8,up=(0,1,0));p.append(H.Part(v,f,H.STEEL,(.3,.3,.3)))
    return H._tool(P,'tongs','hand'+S,H._gripM(P,S),p)
def _bucket(P,S='L'):
    if 'cup' in P.tools:return P.tools['cup']
    p=[H._lathe([(.075,-.16),(.082,-.15),(.105,.03),(.112,.04),(.098,.04),(.078,-.13)],20,H.STEEL,c=(.17,0,.0)),H._lathe([(.014,-.09),(.016,-.08),(.016,.07),(.012,.08)],10,H.WOOD,'#6b4526',ax='x',c=(.05,0,-.02))];return H._tool(P,'cup','hand'+S,H._gripM(P,S),p)
def thrower(P,f0,f1,at,every=34):
    """rivet heater: takes a hot rivet from the fire at his right side and tosses it underhand. at = first release frame"""
    _tongs(P)
    def fn(p,i,n):
        t=((i+f0-at)%every)/every;u=H.curve([(0,1.),(.10,1.12),(.30,.55),(.52,-.55),(.70,-.62),(.86,-.35),(.95,.55),(1,1.)])(t);a=math.radians(-28+78*u);g=V((-.24,-.10-.40*math.sin(max(-.6,a)),1.18-.48*math.cos(a)));p.add('chest',Rz(-12*(1-u)*.6),Rx(5-5*u));p.add('spine',Rx(5*(1-u)));reach(p,'R',g,V((0,-math.cos(a)*1.,.15+math.sin(a))),(.3,0,-1),V((-.6,.7,-.3)),.95);reach(p,'L',(.30,-.16,1.0),(0,0,1),(-.2,-1,0),V((.8,.6,-.5)),.3);p.set('neck',Rx(4*(1-u)));p.set('head',Rx(10*(1-u)-6*u),Rz(-14*(1-u)));p.face(0,0,0,brow=2)
    return act(P,f0,f1,fn,('tongs',))
def catcher(P,f0,f1,frames,look):
    """holds up a tin and catches: frames = when a rivet lands. The tin's mouth is near (.30,-.52,1.32) in his own space"""
    _bucket(P);lk=H._loc(P,look,f0)
    def fn(p,i,n):
        d=min([abs(i+f0-q) for q in frames] or [99]);a=min([q-(i+f0) for q in frames if q>=i+f0] or [99]);k=H.S01(1-a/12) if a<12 else 0;dip=.07*max(0,1-d/4) if d<4 else 0;p.add('spine',Rx(3));reach(p,'L',V((.26,-.36-.07*k,1.16+.13*k-dip)),(0,0,1),(.1,-1,0),V((.7,.5,-.6)),.95);reach(p,'R',V((-.20,-.28,1.02+.2*k)),(0,0,1),(.4,-1,0),V((-.7,.6,-.6)),.2);p.look(lk,.85);p.face(0,0,0,brow=3*k,jaw=3*k)
    return act(P,f0,f1,fn,('cup',))
def sledge(P):
    """swap the pick used by people.dig for a two-hand sledge hammer (same grip and reach)"""
    if 'pick' not in P.tools:p=[H._lathe([(.0135,-.42),(.0165,-.41),(.0145,-.37),(.0145,0),(.0140,.4),(.0165,.58),(.0165,.645)]),H._lathe([(.040,-.25),(.048,-.24),(.050,-.16),(.036,-.10),(.036,.10),(.050,.12),(.050,.14)],14,H.STEEL,ax='x',c=(0,0,.60))];H._tool(P,'pick','handR',H._gripM(P,'R'),p)
    return P
def man(kind,loc,rz=0,seed=0,anim=None,f=(1,100),parent=None,**k):
    kw=k.pop('kw',{});P=H.person(kind,seed,**k);P.root.location=loc;P.root.rotation_euler=(0,0,math.radians(rz))
    if parent:P.root.parent=parent
    bpy.context.view_layer.update();r=None
    if anim:r=(anim if callable(anim) else getattr(H,anim))(P,f[0],f[1],**kw)
    P.ret=r;return P
