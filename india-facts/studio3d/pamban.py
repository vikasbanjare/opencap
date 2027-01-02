"""Old Pamban Bridge kit: every model of the film, made in code. 1 unit = 1 m, z up, sea level z=0.
The bridge runs along x (mainland x<0, island x>0, the opening span in the middle, x=-33..33); open sea is at y<0 and y>0.
Sizes from episodes/tamilnadu-04-pamban/research.md: 145 spans of 12.2 m, opening span about 66 m, new lifting span 72.5 m.
Rail level is set at 7.5 m above the water, as the bridge looks in photographs ("12.5 m" in the notes would look twice as high)."""
import sys,os,math,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,people as H
from lib import V
from mathutils import Matrix,Quaternion
TAU=2*math.pi;ID=H.ID;Rx,Ry,Rz=H.Rx,H.Ry,H.Rz
P_=lambda n,c,r=.7,**k:B.plain('pb_'+n,c,r,**k)
# =====================================================================  tools shared with the Howrah kit (copied, so that film stays untouched)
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
def blended(m):
    try:m.surface_render_method='BLENDED'
    except Exception:pass
def air(dist=4600,colr='#efe9cf',mx=.8):
    """air between the camera and far things: mixed into every surface by distance, costs nothing to render. Call last."""
    for m in bpy.data.materials:
        if not m.use_nodes or m.get('air') or m.get('noair') or (m.surface_render_method=='BLENDED' and not m.name.startswith('seawater')):continue          # haze over see-through things would show their outline
        nt=m.node_tree;o=next((x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'),None)
        if not o or not o.inputs[0].links:continue
        sh=o.inputs[0].links[0].from_socket;c=B._n(nt,'ShaderNodeCameraData');d=B._n(nt,'ShaderNodeMath',operation='DIVIDE');nt.links.new(c.outputs['View Distance'],d.inputs[0]);d.inputs[1].default_value=-dist;e=B._n(nt,'ShaderNodeMath',operation='EXPONENT');nt.links.new(d.outputs[0],e.inputs[0]);f=B._n(nt,'ShaderNodeMapRange');f.inputs[1].default_value=1;f.inputs[2].default_value=0;f.inputs[4].default_value=mx;nt.links.new(e.outputs[0],f.inputs[0]);em=B._n(nt,'ShaderNodeEmission');em.inputs[0].default_value=B.rgb(colr);em.inputs[1].default_value=.8;x=B._n(nt,'ShaderNodeMixShader');nt.links.new(f.outputs[0],x.inputs[0]);nt.links.new(sh,x.inputs[1]);nt.links.new(em.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],o.inputs[0]);m['air']=1
def _ramp(*c):
    q=next(x for x in bpy.context.scene.world.node_tree.nodes if x.type=='VALTORGB').color_ramp.elements
    while len(q)>1:q.remove(q[-1])
    q[0].position,q[0].color=c[0][0],B.rgb(c[0][1])
    for p,h in c[1:]:e=q.new(p);e.color=B.rgb(h)
def _skyb(fill,sky):
    nt=bpy.context.scene.world.node_tree;bg=nt.nodes['Background'];lp=B._n(nt,'ShaderNodeLightPath');m=B._n(nt,'ShaderNodeMapRange');m.inputs[3].default_value=fill;m.inputs[4].default_value=sky;nt.links.new(lp.outputs['Is Camera Ray'],m.inputs[0]);nt.links.new(m.outputs[0],bg.inputs[1])
def lamp(loc,energy=300,colr=(1,.62,.28),r=.15,parent=None):
    d=bpy.data.lights.new('lamp','POINT');d.energy=energy;d.color=colr;d.shadow_soft_size=r;o=B.link(bpy.data.objects.new('lamp',d));o.location=loc
    if parent:o.parent=parent
    return o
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
def foam():
    if 'foam' in B._M:return B._M['foam']
    m,nt,b=B._nt('foam');L=nt.links.new;b.inputs['Base Color'].default_value=B.rgb('#f2f1df');b.inputs['Roughness'].default_value=.8;g=B._n(nt,'ShaderNodeNewGeometry');t=B._n(nt,'ShaderNodeTexNoise');t.inputs['Scale'].default_value=1.5;t.inputs['Detail'].default_value=6;L(g.outputs['Position'],t.inputs['Vector']);a=B._n(nt,'ShaderNodeAttribute',attribute_name='fade');mr=B._n(nt,'ShaderNodeMapRange');mr.inputs[1].default_value=.42;mr.inputs[2].default_value=.62;L(t.outputs[0],mr.inputs[0]);k=B._n(nt,'ShaderNodeMath',operation='MULTIPLY');L(mr.outputs[0],k.inputs[0]);L(a.outputs['Fac'],k.inputs[1]);L(k.outputs[0],b.inputs['Alpha']);blended(m);B._M['foam']=m;return m
def wake(R,L=11,W=2.3,len_=26,sp=.32):
    """foam that opens behind a boat; child of the boat"""
    v=[];f=[];fa=[]
    for s in(-1,1):
        for i in range(15):
            t=i/14;y=-L*.42+t*(L*.8+len_);x=s*(W*.12+W*.45*min(1,t*5)+max(0,y+L*.1)*sp*.42);w=(.12+.75*t)*max(1,W*.20);k=len(v);v+=[(x-w*.5,y,.05),(x+w*.5,y,.05)];fa+=[(1-t)**1.1]*2
            if i:f.append((k-2,k-1,k+1,k))
    for i in range(9):
        t=i/8;y=L*.46+t*len_*.8;w=W*.34*(1-t*.55);k=len(v);v+=[(-w,y,.045),(w,y,.045)];fa+=[.6*(1-t)**1.6]*2
        if i:f.append((k-2,k-1,k+1,k))
    o=B.mesh('wake',v,f,foam());a=o.data.attributes.new('fade','FLOAT','POINT');a.data.foreach_set('value',fa);o.parent=R
    try:o.visible_shadow=False
    except Exception:pass
    return o
def sail_to(R,p0,p1,f0,f1,bob=.06,yaw=None):
    """move a boat in a straight line, bow first, bobbing"""
    a,b=V(p0),V(p1);d=b-a;y=math.atan2(d.x,-d.y) if yaw is None else yaw
    for f in range(f0,f1+1,3):
        t=(f-f0)/max(1,f1-f0);p=a.lerp(b,t);R.location=(p.x,p.y,p.z+bob*math.sin(f*.13+a.x));R.rotation_euler=(.35*bob*math.sin(f*.11+a.y),.5*bob*math.sin(f*.09+a.x),y);R.keyframe_insert('location',frame=f);R.keyframe_insert('rotation_euler',frame=f)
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
def act(P,f0,f1,fn,tools=(),idle=.7):
    """own animation: fn(p,i,n) changes a standing pose; arms are set with reach()"""
    n=f1-f0+1;bl=H._blinks(P,n,5);ps=[]
    for i in range(n):
        p=H._idle(P,i,n,idle,False);p.face(bl[i]);q=fn(p,i,n) or p;ps.append(q)
    H._show(P,f0,tools);H._apply(P,f0,ps);return P
def reach(p,S,pt,thumb=(0,0,1),fing=(0,-1,0),pole=None,curl=.9,grip=True):
    """hand S takes hold at pt (person space, metres)"""
    x=1 if S=='L' else -1;Q=p.handq(S,V(thumb),V(fing));t=V(pt);w=p.gripwr(S,t,Q) if grip else t;p.arm(S,w,Q,pole or V((x*.6,.7,-.6)));p.curl(S,curl,thumb=.7*curl)
def hold(P,f0,f1,a,b,amp=.0,sp=.11,look=None,lean=8):
    """both hands on a pole or rope: a = right hand, b = left hand, pushed and pulled by amp"""
    lk=H._loc(P,look,f0) if look else None
    def fn(p,i,n):
        w=math.sin(i*sp+P.seed)*amp;p.add('spine',Rx(lean+30*w));p.add('chest',Rx(lean*.5+18*w));d=(V(a)-V(b)).normalized();reach(p,'R',V(a)+V((0,-w,w*.35)),d,(.5,-.7,0));reach(p,'L',V(b)+V((0,-w,w*.35)),d,(-.5,-.7,0))
        if lk:p.look(lk,.85)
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
def haul(P,f0,f1,z=1.05,every=26,back=.10):
    """pull a rope hand over hand, leaning back; the rope comes from -y"""
    def fn(p,i,n):
        t=(i%every)/every;w=math.sin(TAU*t);p.loc=p.J['hips']+V((0,.05+back*(.5+.5*w),-.07));p.set('hips',Rx(-10-7*w));p.set('spine',Rx(6));p.set('chest',Rx(8),Rz(8*w));p.leg('L',V((.13,-.34,p.J['footL'].z)),Rz(8));p.leg('R',V((-.14,.24,p.J['footR'].z)),Rz(-20))
        reach(p,'R',(-.06,-.50+.17*w,z+.03),(0,-1,.1),(1,0,-.2));reach(p,'L',(.06,-.50-.17*w,z+.06),(0,-1,.1),(-1,0,-.2));p.set('neck',Rx(4));p.set('head',Rx(2));p.face(0,0,0,jaw=2+3*max(0,w),brow=-3)
    return act(P,f0,f1,fn)
def wave(P,f0,f1,S='R',other=True,ph=0,look=None):
    lk=H._loc(P,look,f0) if look else None
    def fn(p,i,n):
        x=1 if S=='L' else -1;a=H.S01(i/9+.35);w=math.sin(i*.52+ph);p.add('chest',Rz(-6*x*a));reach(p,S,V((x*(.34+.20*w*a),-.16,1.0+.92*a)),(-x*.5*w,.0,1),(-x*.2+x*.45*w,-.25,1),V((x,.2,-.3)),.12,False)
        if other:reach(p,'R' if x>0 else 'L',V((-x*(.40+.16*w*a),-.16,.95+.86*a)),(x*.5,0,1),(x*.2-x*.4*w,-.25,1),V((-x,.2,-.3)),.12,False)
        if lk:p.look(lk,.9)
        p.face(0,0,0,jaw=5+4*math.sin(i*.4),brow=4)
    return act(P,f0,f1,fn)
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
def glow(n,c,e):
    """glowing colour that stays orange in daylight: the surface itself is dark, only its light is coloured"""
    k='pb_'+n
    if k not in B._M:m=P_(n,c,.6,emit=e);m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.02,.004,.0,1)
    return B._M[k]
def lantern(lit=True):
    S=Soup();S.part(B.lathe(0,0,[(.10,0),(.11,.03),(.08,.07)],16),0);S.part(B.lathe(0,0,[(.065,.07),(.085,.13),(.06,.22)],16),1);S.part(B.lathe(0,0,[(.08,.22),(.05,.27),(.02,.29)],16),0);S.part(ring((0,0,.27),.10,.008),0);return S.obj('lantern',[P_('dark','#3a3f46',.5),P_('lampglass','#ffb648',.3,emit=14 if lit else .3)],True,.6)# =====================================================================  colours
def rust():return B.ground('rustred',('#4a1a12','#84301f','#ad4a2a'),.9,.3,.02,rough=.62,fine=7)
def black():
    m=B.ground('blackiron',('#1b2025','#2e353b','#4a5359'),.8,.2,.015,rough=.45,fine=6);m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.35;return m
def bright():return P_('tread','#cfd6d8',.28,metal=.85)
def rail():return P_('rail','#a7a09a',.32,metal=.7)
def weightred(e=0):return P_('cwred','#c8351d',.5)
def wood():return B.ground('wood',('#5b3a20','#83592f','#ab7c46'),1.2,.4,.02,fine=7)
def plank():return B.ground('plank',('#93703f','#bd9558','#dcb87a'),1.1,.35,.015,fine=8)
def sand():return B.ground('sand',('#cdbf98','#efe3c2','#fff8e6'),.5,.5,.05,fine=9)
def rope_m():return P_('rope','#c9a768',.9)
def concrete():
    """pale sea concrete with a dark, green tide band just above the water"""
    if 'seaconc' in B._M:return B._M['seaconc']
    m=B.ground('seaconc',('#a29a8a','#c9c0ad','#e6decb'),.55,.35,.03,streak=.35);nt=m.node_tree;b=nt.nodes['Principled BSDF'];L=nt.links.new;old=b.inputs['Base Color'].links[0].from_socket;g=B._n(nt,'ShaderNodeNewGeometry');s=B._n(nt,'ShaderNodeSeparateXYZ');L(g.outputs['Position'],s.inputs[0]);t=B._n(nt,'ShaderNodeTexNoise');t.inputs['Scale'].default_value=1.3;L(g.outputs['Position'],t.inputs['Vector']);a=B._n(nt,'ShaderNodeMath',operation='MULTIPLY_ADD');L(t.outputs[0],a.inputs[0]);a.inputs[1].default_value=1.1;L(s.outputs[2],a.inputs[2]);r=B._n(nt,'ShaderNodeMapRange');r.inputs[1].default_value=.9;r.inputs[2].default_value=1.7;r.inputs[3].default_value=.85;r.inputs[4].default_value=0;L(a.outputs[0],r.inputs[0]);x=B._n(nt,'ShaderNodeMix',data_type='RGBA');L(r.outputs[0],x.inputs[0]);L(old,x.inputs[6]);x.inputs[7].default_value=B.rgb('#3c4a35');L(x.outputs[2],b.inputs['Base Color']);return m
def rusting(name,paint=('#9fb0b4','#c3d0d0','#e2e8e4'),scale=1.2):
    """painted iron that rusts: m.node_tree.nodes['rust'].inputs[1] goes from 0 (paint) to 1 (all rust)"""
    if name in B._M:return B._M[name]
    m=B.ground(name,paint,.7,.1,.01,rough=.5,fine=5);nt=m.node_tree;b=nt.nodes['Principled BSDF'];L=nt.links.new;old=b.inputs['Base Color'].links[0].from_socket;c=B._n(nt,'ShaderNodeTexCoord');t=B._n(nt,'ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=6;t.inputs['Roughness'].default_value=.55;L(c.outputs['Object'],t.inputs['Vector']);q=B._n(nt,'ShaderNodeMath',operation='ADD');q.name='rust';L(t.outputs[0],q.inputs[0]);q.inputs[1].default_value=0;r=B._n(nt,'ShaderNodeMapRange');r.inputs[1].default_value=.86;r.inputs[2].default_value=.93;L(q.outputs[0],r.inputs[0]);t2=B._n(nt,'ShaderNodeTexNoise');t2.inputs['Scale'].default_value=scale*7;t2.inputs['Detail'].default_value=6;L(c.outputs['Object'],t2.inputs['Vector']);k=B._n(nt,'ShaderNodeValToRGB');e=k.color_ramp.elements;e[0].position=.32;e[0].color=B.rgb('#34110a');e[1].position=.68;e[1].color=B.rgb('#b4582a');z=e.new(.5);z.color=B.rgb('#7c2b17');L(t2.outputs[0],k.inputs[0]);x=B._n(nt,'ShaderNodeMix',data_type='RGBA');L(r.outputs[0],x.inputs[0]);L(old,x.inputs[6]);L(k.outputs[0],x.inputs[7]);L(x.outputs[2],b.inputs['Base Color']);ro=B._n(nt,'ShaderNodeMapRange');ro.inputs[3].default_value=.45;ro.inputs[4].default_value=.95;L(r.outputs[0],ro.inputs[0]);L(ro.outputs[0],b.inputs['Roughness']);bp=B._n(nt,'ShaderNodeBump');bp.inputs['Strength'].default_value=.7;bp.inputs['Distance'].default_value=.03;ml=B._n(nt,'ShaderNodeMath',operation='MULTIPLY');L(r.outputs[0],ml.inputs[0]);L(t2.outputs[0],ml.inputs[1]);L(ml.outputs[0],bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal']);return m
def rustkeys(m,frames):nkey(m.node_tree.nodes['rust'].inputs[1],frames)
def pulse(mat,frames,colr='#ff5a10'):
    """a warm glow that points at one part of the machine"""
    b=mat.node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=B.rgb(colr);nkey(b.inputs['Emission Strength'],frames)
# =====================================================================  light and air
def day(elev=56,az=150,strength=5.,fill=.62,sky=1.35):
    """hot white noon: almost white at the horizon, pale turquoise blue above"""
    o=B.day(elev,az,strength,fill=fill);o.data.color=(1,.965,.90);_skyb(fill,sky);_ramp((0,'#fbfdf8'),(.04,'#e2f5f2'),(.20,'#7ccbdc'),(.70,'#1583bd'));return o
def dawn(elev=24,az=120,strength=4.2,fill=.55,sky=1.1):
    o=B.day(elev,az,strength,fill=fill);o.data.color=(1,.80,.60);_skyb(fill,sky);_ramp((0,'#ffe9cf'),(.06,'#ffd9b0'),(.2,'#b9dcd6'),(.80,'#3d94b4'));return o
def storm(n,fill=.62,moon=1.9,elev=44,az=150,flash=(),sky=.75):
    """dark blue-green storm night that stays readable; flash = frames of lightning"""
    o=B.day(elev,az,moon,fill=fill);o.data.color=(.66,.92,1.);_skyb(fill,sky);_ramp((0,'#3f7f80'),(.06,'#2c6468'),(.25,'#174249'),(.8,'#0a242c'));nt=bpy.context.scene.world.node_tree
    for q in nt.nodes:
        if q.type=='MIX' and not q.inputs[6].links and tuple(round(x,2) for x in q.inputs[6].default_value)[:3]==(.66,.72,.82):q.inputs[6].default_value=(.16,.42,.46,1)
        if q.type=='MIX' and not q.inputs[7].links:q.inputs[7].default_value=(.10,.24,.26,1)
        if q.type=='MAPPING':nkey(q.inputs['Location'],[(1,(0,0,0)),(n,(.35*n/60,.12*n/60,0))])
        if q.type=='MAP_RANGE' and abs(q.inputs[1].default_value-.52)<.01:q.inputs[1].default_value=.40;q.inputs[4].default_value=1.
    k=[(1,moon)]
    for f in flash:k+=[(f-1,moon),(f,moon*4.2),(f+2,moon*1.5),(f+3,moon*3.4),(f+8,moon)]
    k=sorted(k);last=-9
    for f,v in k:
        if f>last:o.data.energy=v;o.data.keyframe_insert('energy',frame=f);last=f
    return o
def mood(dist,colr,mx=.85):air(dist,colr,mx)
def rain(c,n,m=420,speed=16.,wind=(5.,2.),box_=(7,16,9),seed=4,w=.0032,L=.5,a=.21):
    """slanting rain in front of the camera; loops without a jump"""
    r=random.Random(seed);S=Soup();h=box_[2];d=V((wind[0],wind[1],-speed)).normalized();A=[];C=[]
    for i in range(m):
        z=-r.uniform(1.6,box_[1]);p=V((r.uniform(-1,1)*abs(z)*.42,r.uniform(-1,1)*abs(z)*.62,z));A.append(p);C.append(p+V((d.x*L*.5,d.z*L,d.y*L*.5)))
    S.beams([tuple(p) for p in A],[tuple(p) for p in C],w,w);m_=P_('rain','#d8f2f0',.4,emit=.35);m_.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=a;blended(m_);m_['noair']=1;o=S.obj('rain',m_);o.parent=c
    try:o.visible_shadow=False
    except Exception:pass
    rr=random.Random(seed+1)
    for f in range(0,n+2):o.location=(rr.uniform(-.8,.8),rr.uniform(-1.5,1.5),rr.uniform(-.6,.2));o.keyframe_insert('location',frame=f)
    for fc in H._chan(o).fcurves:
        for k in fc.keyframe_points:k.interpolation='CONSTANT'
    return o
# =====================================================================  the sea: real moving waves (geometry nodes) + ripples and foam in the shader
XP0,PITCH,GL,ZR,ZT,LX,NL,NR_=46.3,13.4,12.2,7.5,7.0,33.,72,73       # first ordinary pier, pier pitch, girder length, rail level, track level, half opening, spans left and right
BED=-3.
def _waveset(kind,amp):
    r=random.Random(11);o=[]
    if kind=='calm':q=[(13,.075),(9,.06),(6.5,.045),(4.6,.035),(3.1,.024),(2.2,.016)];q=[(l,a,.75) for l,a in q];base=70;spr=55
    elif kind=='swell':q=[(26,.32),(17,.22),(11,.14),(7,.08),(4.5,.05),(3,.03)];q=[(l,a,.9) for l,a in q];base=80;spr=35
    else:q=[(62,1.15),(44,.85),(33,.62),(24,.44),(18,.32),(13,.22),(9,.14),(6.3,.09),(4.4,.055)];q=[(l,a,1.05) for l,a in q];base=84;spr=34
    for i,(l,a,Q) in enumerate(q):
        t=math.radians(base+r.uniform(-1,1)*spr);k=TAU/l;o.append((math.cos(t),math.sin(t),k,math.sqrt(9.8*k)*(1. if kind!='calm' else .8),a*amp,Q,r.uniform(0,TAU)))
    return o
class Sea:
    """s.z(x,y,frame) gives the height of the water, so boats can ride on it"""
    def __init__(s,n,kind='calm',at=(0,0),amp=1.,alpha=1.,piers=True,step=.34,bore=None,cols=None,caps=None,N=230,far=3600,clearcol='#35c9bf'):
        s.w=_waveset(kind,amp);s.bore=bore;s.kind=kind;b=6.6;a=step*N/2/b/1.0;u=np.linspace(-1,1,N+1);g=a*np.sinh(b*u);g=g*(1+(far/g[-1]-1)*np.abs(u)**6);X,Y=np.meshgrid(at[0]+g,at[1]+g);v=np.stack([X.ravel(),Y.ravel(),0*X.ravel()],1);i=np.arange(N*(N+1)).reshape(N,N+1)[:,:-1].ravel();S=Soup();S.add(v,np.stack([i,i+1,i+N+2,i+N+1],1));m=seamat(n,kind,alpha,piers,cols,caps,sum(w[4] for w in s.w),clearcol);s.o=S.obj('sea',m,True,None);s.at=at
        try:s.o.visible_shadow=False
        except Exception:pass
        s._gn()
    def z(s,x,y,f):
        t=f/24;q=sum(A*math.sin((dx*x+dy*y)*k-w*t+p) for dx,dy,k,w,A,Q,p in s.w)
        if s.bore:
            (dx,dy),c,p0,A,wd=s.bore;e=(dx*x+dy*y-p0-c*t)/wd;q+=A*math.exp(-e*e)
        return q
    def _gn(s):
        g=bpy.data.node_groups.new('waves','GeometryNodeTree');g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');L=g.links.new;N=g.nodes.new;i=N('NodeGroupInput');o=N('NodeGroupOutput');ps=N('GeometryNodeInputPosition');tm=N('GeometryNodeInputSceneTime')
        def M(op,a,b=None,c=None):
            q=N('ShaderNodeMath');q.operation=op
            for j,x in enumerate((a,b,c)):
                if x is None:continue
                if isinstance(x,(int,float)):q.inputs[j].default_value=x
                else:L(x,q.inputs[j])
            return q.outputs[0]
        def dot(d):q=N('ShaderNodeVectorMath');q.operation='DOT_PRODUCT';L(ps.outputs[0],q.inputs[0]);q.inputs[1].default_value=d;return q.outputs['Value']
        t=M('DIVIDE',tm.outputs['Frame'],24.);ds=N('ShaderNodeVectorMath');ds.operation='DISTANCE';L(ps.outputs[0],ds.inputs[0]);ds.inputs[1].default_value=(*s.at,0);X=Y=Z=None
        for dx,dy,k,w,A,Q,p in s.w:
            ph=M('ADD',dot((dx*k,dy*k,0)),M('MULTIPLY_ADD',t,-w,p));lam=TAU/k;fd=N('ShaderNodeMapRange');L(ds.outputs['Value'],fd.inputs[0]);fd.inputs[1].default_value=lam*12;fd.inputs[2].default_value=lam*34;fd.inputs[3].default_value=A;fd.inputs[4].default_value=0;si=M('MULTIPLY',M('SINE',ph),fd.outputs[0]);co=M('MULTIPLY',M('COSINE',ph),fd.outputs[0]);Z=si if Z is None else M('ADD',Z,si);X=M('MULTIPLY',co,dx*Q) if X is None else M('MULTIPLY_ADD',co,dx*Q,X);Y=M('MULTIPLY',co,dy*Q) if Y is None else M('MULTIPLY_ADD',co,dy*Q,Y)
        amp=sum(w[4] for w in s.w);cr=M('DIVIDE',Z,amp)
        if s.bore:
            (dx,dy),c,p0,A,wd=s.bore;e=M('DIVIDE',M('SUBTRACT',dot((dx,dy,0)),M('MULTIPLY_ADD',t,c,p0)),wd);E=M('EXPONENT',M('MULTIPLY',M('MULTIPLY',e,e),-1.));wob=N('ShaderNodeTexNoise');wob.inputs['Scale'].default_value=.09;L(ps.outputs[0],wob.inputs['Vector']);E=M('MULTIPLY',E,M('MULTIPLY_ADD',wob.outputs[0],.7,.65));Z=M('MULTIPLY_ADD',E,A,Z);le=M('MULTIPLY',M('POWER',E,2.2),A*.75);X=M('MULTIPLY_ADD',le,dx,X);Y=M('MULTIPLY_ADD',le,dy,Y);cr=M('MULTIPLY_ADD',M('POWER',E,1.4),1.15,cr)
        c=N('ShaderNodeCombineXYZ');L(X,c.inputs[0]);L(Y,c.inputs[1]);L(Z,c.inputs[2]);sp=N('GeometryNodeSetPosition');L(i.outputs[0],sp.inputs['Geometry']);L(c.outputs[0],sp.inputs['Offset']);st=N('GeometryNodeStoreNamedAttribute');st.data_type='FLOAT';st.domain='POINT';st.inputs['Name'].default_value='crest';L(sp.outputs[0],st.inputs['Geometry']);L(cr,next(x for x in st.inputs if x.name=='Value' and x.enabled));L(st.outputs[0],o.inputs[0]);m=s.o.modifiers.new('waves','NODES');m.node_group=g
SEACOL=dict(calm=('#04707f','#0a9a98','#22bfae','#7fe0c4'),swell=('#0a6f80','#0f959a','#2dbcae','#7fe0c8'),storm=('#031b27','#07303d','#0c4a57','#2a7d86'))
def seamat(n,kind='calm',alpha=1.,piers=True,cols=None,caps=None,amp=1.,clearcol='#35c9bf'):
    cols=cols or SEACOL[kind];stm=kind=='storm';caps={'calm':.0,'swell':.35,'storm':1.}[kind] if caps is None else caps
    m,nt,b=B._nt('seawater');L=nt.links.new;N=lambda t,**k:B._n(nt,t,**k);g=N('ShaderNodeNewGeometry');cd=N('ShaderNodeCameraData');b.inputs['Roughness'].default_value=.10 if not stm else .38;b.inputs['Specular IOR Level'].default_value=.5 if not stm else .3
    def Mt(op,a,c=None,d=None):
        q=N('ShaderNodeMath',operation=op)
        for j,x in enumerate((a,c,d)):
            if x is None:continue
            if isinstance(x,(int,float)):q.inputs[j].default_value=x
            else:L(x,q.inputs[j])
        return q.outputs[0]
    def noise(sc,st,vy,vw,det=3,rough=.55):
        mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=st;L(g.outputs['Position'],mp.inputs['Vector']);nkey(mp.inputs['Location'],[(1,(0,0,0)),(n,(0,vy*n/24,0))]);t=N('ShaderNodeTexNoise',noise_dimensions='4D' if vw else '3D');t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=det;t.inputs['Roughness'].default_value=rough;L(mp.outputs[0],t.inputs['Vector'])
        if vw:nkey(t.inputs['W'],[(1,0),(n,vw*n/24)])
        return t.outputs[0]
    def rng(x,a,c,d=0.,e=1.):q=N('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP');q.inputs[1].default_value=a;q.inputs[2].default_value=c;q.inputs[3].default_value=d;q.inputs[4].default_value=e;L(x,q.inputs[0]);return q.outputs[0]
    k=1.6 if stm else 1.
    rid=lambda x:Mt('SUBTRACT',1.,Mt('ABSOLUTE',Mt('MULTIPLY_ADD',x,3.2,-1.6)))                                  # sharp little crests
    r1=rid(noise(.42,(1,.55,1),-1.1*k,.8*k,3));r2=rid(noise(1.9,(1,.6,1),-1.7*k,1.5*k,2));h=Mt('ADD',Mt('MULTIPLY',r1,.34*k),Mt('MULTIPLY',r2,.075*k));q=N('ShaderNodeBump');q.inputs['Distance'].default_value=.5;L(rng(cd.outputs['View Distance'],15,600,.9,.18),q.inputs['Strength']);L(h,q.inputs['Height']);L(q.outputs[0],b.inputs['Normal'])
    pat=noise(.011,(.55,1.5,1),0,0,5,.6);r=N('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.34;e[0].color=B.rgb(cols[0]);e[1].position=.68;e[1].color=B.rgb(cols[3])
    for p,hx in((.46,cols[1]),(.57,cols[2])):z=e.new(p);z.color=B.rgb(hx)
    L(pat,r.inputs[0]);col=r.outputs[0];at=N('ShaderNodeAttribute',attribute_name='crest');cr=at.outputs['Fac']
    def mix(a,c,f):
        x=N('ShaderNodeMix',data_type='RGBA');L(f,x.inputs[0]);L(a,x.inputs[6])
        if isinstance(c,str):x.inputs[7].default_value=B.rgb(c)
        else:L(c,x.inputs[7])
        return x.outputs[2]
    if kind!='calm':col=mix(col,cols[3],rng(cr,.05,.75,0,.75))
    tex=Mt('ADD',Mt('MULTIPLY',r1,.6),Mt('MULTIPLY',r2,.4));fdc=rng(cd.outputs['View Distance'],25,420,1,.12);dk=N('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');dk.inputs[0].default_value=1;L(col,dk.inputs[6]);sh=N('ShaderNodeMapRange');sh.inputs[1].default_value=.1;sh.inputs[2].default_value=1.;L(tex,sh.inputs[0]);cc=N('ShaderNodeMix',data_type='RGBA');cc.inputs[6].default_value=(.50,.72,.78,1);cc.inputs[7].default_value=(1.22,1.10,1.02,1);L(sh.outputs[0],cc.inputs[0]);c2=N('ShaderNodeMix',data_type='RGBA');c2.inputs[6].default_value=(.86,.93,.94,1);L(fdc,c2.inputs[0]);L(cc.outputs[2],c2.inputs[7]);L(c2.outputs[2],dk.inputs[7]);col=dk.outputs[2]
    lace=noise(1.15,(1,.55,1),-1.2*k,.5,5,.62);fo=None
    if caps:
        big=noise(.13,(1,.45,1),-2.2,.3,2);fo=Mt('MULTIPLY',rng(Mt('ADD',cr,Mt('MULTIPLY',big,.55)),.62-.10*caps,1.05-.10*caps),rng(lace,.60-.08*caps,.76-.06*caps))
    if piers:
        s=N('ShaderNodeSeparateXYZ');L(g.outputs['Position'],s.inputs[0]);ax=Mt('SUBTRACT',Mt('ABSOLUTE',s.outputs[0]),XP0);u=Mt('ABSOLUTE',Mt('SUBTRACT',Mt('FLOORED_MODULO',Mt('ADD',ax,PITCH/2),PITCH),PITCH/2));u=Mt('ADD',u,Mt('MULTIPLY',Mt('LESS_THAN',ax,-3.),50.));sw=Mt('MULTIPLY',noise(.35,(1,1,1),0,1.4,1),1.5 if not stm else 2.6);d=Mt('MAXIMUM',Mt('SUBTRACT',u,1.15),Mt('SUBTRACT',Mt('ABSOLUTE',s.outputs[1]),2.4));ringf=rng(Mt('SUBTRACT',d,sw),-.15,.75,1,0);ly=Mt('SUBTRACT',s.outputs[1],2.2);lee=Mt('MULTIPLY',rng(Mt('SUBTRACT',u,Mt('MULTIPLY',ly,.10)),.5,1.7,1,0),Mt('MULTIPLY',rng(ly,-.2,.6),rng(ly,2,20,.85,0)));pf=Mt('MULTIPLY',Mt('MAXIMUM',ringf,lee),rng(lace,.40,.56));fo=pf if fo is None else Mt('MAXIMUM',fo,pf)
    if fo is not None:
        col=mix(col,'#f6fffb' if not stm else '#cfe6e2',fo);ro=N('ShaderNodeMapRange');ro.inputs[3].default_value=b.inputs['Roughness'].default_value;ro.inputs[4].default_value=.85;L(fo,ro.inputs[0]);L(ro.outputs[0],b.inputs['Roughness'])
    L(col,b.inputs['Base Color']);L(col,b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.20 if not stm else .16
    if alpha<1:
        lw=N('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;f=rng(lw.outputs['Facing'],.18,.90,alpha,1.);f=f if fo is None else Mt('MAXIMUM',f,Mt('MULTIPLY',fo,.95));L(f,b.inputs['Alpha']);blended(m)
    return m
def ride(R,sea,path,f0,f1,yaw=None,L=8.,step=2,dz=0.,k=1.,roll=1.):
    """a boat on the waves: path=[(frame,x,y),...]; bow is -y"""
    dz+=max(0,.16-R.get('deck',1.)) if R.name.startswith('vallam') else 0
    P=[(f,V((x,y,0))) for f,x,y in path];d=P[-1][1]-P[0][1];y0=math.atan2(d.x,-d.y) if yaw is None else yaw
    for f in range(f0,f1+step,step):
        i=0
        while i<len(P)-2 and f>P[i+1][0]:i+=1
        a,b=P[i],P[i+1];u=max(0,min(1,(f-a[0])/max(1,b[0]-a[0])));p=a[1].lerp(b[1],u);bx,by=math.sin(y0)*L*.35,-math.cos(y0)*L*.35;zb=sea.z(p.x+bx,p.y+by,f);zs=sea.z(p.x-bx,p.y-by,f);zl=sea.z(p.x-by*.4,p.y+bx*.4,f);zr=sea.z(p.x+by*.4,p.y-bx*.4,f);R.location=(p.x,p.y,(zb+zs)/2*k+dz);R.rotation_euler=(-math.atan2(zb-zs,L*.7)*k,-math.atan2(zr-zl,L*.28)*.5*k*roll,y0);R.keyframe_insert('location',frame=f);R.keyframe_insert('rotation_euler',frame=f)
def spraymat(colr,a):
    """ragged white water: noise eats the edge, so no puff looks like a ball"""
    k='puffspray'+colr
    if k in B._M:return B._M[k]
    m,nt,b=B._nt(k);L=nt.links.new;b.inputs['Base Color'].default_value=B.rgb(colr);b.inputs['Roughness'].default_value=1;b.inputs['Emission Color'].default_value=B.rgb(colr);b.inputs['Emission Strength'].default_value=.10;lw=B._n(nt,'ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;c=B._n(nt,'ShaderNodeTexCoord');oi=B._n(nt,'ShaderNodeObjectInfo');ad=B._n(nt,'ShaderNodeVectorMath',operation='MULTIPLY_ADD');L(oi.outputs['Random'],ad.inputs[0]);ad.inputs[1].default_value=(37,19,53);L(c.outputs['Object'],ad.inputs[2]);t=B._n(nt,'ShaderNodeTexNoise');t.inputs['Scale'].default_value=1.5;t.inputs['Detail'].default_value=6;t.inputs['Roughness'].default_value=.68;L(ad.outputs[0],t.inputs['Vector'])
    q=B._n(nt,'ShaderNodeMath',operation='MULTIPLY_ADD');L(lw.outputs['Facing'],q.inputs[0]);q.inputs[1].default_value=-1.75;q.inputs[2].default_value=-.62;p=B._n(nt,'ShaderNodeMath',operation='MULTIPLY_ADD');L(t.outputs[0],p.inputs[0]);p.inputs[1].default_value=2.6;L(q.outputs[0],p.inputs[2]);r=B._n(nt,'ShaderNodeMapRange',interpolation_type='SMOOTHSTEP');r.inputs[1].default_value=0;r.inputs[2].default_value=.85;r.inputs[4].default_value=a;L(p.outputs[0],r.inputs[0]);L(r.outputs[0],b.inputs['Alpha']);blended(m);B._M[k]=m;return m
def splash(pos,f0,h=3.,w=1.6,n=26,seed=1,dirn=(0,.5),life=22,colr='#f4fffc',drops=True,a=.52):
    """a wave breaks: white water shoots up and falls back"""
    r=random.Random(seed*31+f0);me=_puffmesh(spraymat(colr,a));dm=B._hide(B.mesh('drop',*B.ball(0,0,0,1,n=6,m=4),P_('drop',colr,.3,emit=.12))).data if drops else None;p0=V(pos);out=[]
    for i in range(int(n*2.)):
        dr=drops and i%3==0;o=B.link(bpy.data.objects.new('spl',dm if dr else me));out.append(o);d=r.uniform(-1,1);t0=r.randint(0,4);vz=math.sqrt(2*9.8*h)*r.uniform(.45,1.0)*(1.1 if dr else .9);vx=d*w*1.5+dirn[0]*2;vy=r.uniform(-.6,.6)*w+dirn[1]*3;s0=(r.uniform(.018,.05) if dr else r.uniform(.28,.60)*min(1.,2.3/w))*w*.7;q=p0+V((d*w*.6,r.uniform(-.4,.4)*w*.4,-.2));T=min(life,int(2*vz/9.8*24*.95));o.visible_shadow=False
        o.scale=(0,0,0);o.location=q;o.keyframe_insert('scale',frame=f0+t0-1);o.keyframe_insert('location',frame=f0+t0-1)
        for k in range(0,7):
            t=k/6*T/24;o.location=q+V((vx*t,vy*t,vz*t-4.9*t*t));u=k/6;s=s0*((1-.6*u) if dr else (.6+1.7*u**.7)*(1 if u<.99 else .01));o.scale=(s,s,s*(1.5 if dr else 1.45-.5*u));o.keyframe_insert('location',frame=f0+t0+int(k/6*T));o.keyframe_insert('scale',frame=f0+t0+int(k/6*T))
        o.scale=(0,0,0);o.keyframe_insert('scale',frame=f0+t0+T+2)
    return out
def collar(rects,n,z=.12,w=.9,seed=1):
    """foam lapping round things that stand in the water. rects=[(x,y,half x,half y)]"""
    out=[]
    for j,(x,y,a,b) in enumerate(rects):
        k=40;v=[];fa=[];f=[]
        for i in range(k):
            t=TAU*i/k;c,s=math.cos(t),math.sin(t);q=(abs(c)**5+abs(s)**5)**(-.2);v+=[(a*c*q,b*s*q,0),((a+w)*c*q,(b+w)*s*q,-.02)];fa+=[1.,0.];f.append((2*i,2*i+1,(2*i+3)%(2*k),(2*i+2)%(2*k)))
        o=B.mesh('collar',v,f,foam());at=o.data.attributes.new('fade','FLOAT','POINT');at.data.foreach_set('value',fa);o.location=(x,y,z);o.visible_shadow=False;out.append(o)
        for g in range(1,n+8,6):s=1+.07*math.sin(g*.16+j*1.7+seed);o.scale=(s,s,1);o.location.z=z+.05*math.sin(g*.16+j*1.7+seed);o.keyframe_insert('scale',frame=g);o.keyframe_insert('location',frame=g)
    return out
def wet(k=.42,colr='#1fb0a8',mx=.93):
    """clear water between the eye and everything below z=0: the deeper, the more turquoise. Call before air()"""
    for m in bpy.data.materials:
        if not m.use_nodes or m.get('wet') or m.name.startswith(('seawater','foam','puff','pb_rain')):continue
        nt=m.node_tree;o=next((x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'),None)
        if not o or not o.inputs[0].links:continue
        L=nt.links.new;sh=o.inputs[0].links[0].from_socket;g=B._n(nt,'ShaderNodeNewGeometry');s=B._n(nt,'ShaderNodeSeparateXYZ');L(g.outputs['Position'],s.inputs[0]);a=B._n(nt,'ShaderNodeMath',operation='MULTIPLY');L(s.outputs[2],a.inputs[0]);a.inputs[1].default_value=k;c=B._n(nt,'ShaderNodeMath',operation='MINIMUM');L(a.outputs[0],c.inputs[0]);c.inputs[1].default_value=0;e=B._n(nt,'ShaderNodeMath',operation='EXPONENT');L(c.outputs[0],e.inputs[0]);f=B._n(nt,'ShaderNodeMapRange');f.inputs[1].default_value=1;f.inputs[2].default_value=0;f.inputs[4].default_value=mx;L(e.outputs[0],f.inputs[0]);d=B._n(nt,'ShaderNodeEmission');d.inputs[0].default_value=B.rgb(colr);d.inputs[1].default_value=.75;x=B._n(nt,'ShaderNodeMixShader');L(f.outputs[0],x.inputs[0]);L(sh,x.inputs[1]);L(d.outputs[0],x.inputs[2]);L(x.outputs[0],o.inputs[0]);m['wet']=1
def seabed(n,at=(0,0),R=60,z=BED,step=.5,hf=None,caus=.9,weed=True):
    """white sand with ripples, dark sea grass and moving light lines"""
    if 'seabed' not in B._M:
        m=B.ground('seabed',('#d8c79a','#f2e5bf','#fff9e4'),.35,.6,.08,fine=9);nt=m.node_tree;b=nt.nodes['Principled BSDF'];L=nt.links.new;old=b.inputs['Base Color'].links[0].from_socket;g=B._n(nt,'ShaderNodeNewGeometry')
        if weed:
            t=B._n(nt,'ShaderNodeTexNoise');t.inputs['Scale'].default_value=.12;t.inputs['Detail'].default_value=7;t.inputs['Roughness'].default_value=.65;L(g.outputs['Position'],t.inputs['Vector']);r=B._n(nt,'ShaderNodeMapRange');r.inputs[1].default_value=.57;r.inputs[2].default_value=.66;r.inputs[4].default_value=.8;L(t.outputs[0],r.inputs[0]);x=B._n(nt,'ShaderNodeMix',data_type='RGBA');L(r.outputs[0],x.inputs[0]);L(old,x.inputs[6]);x.inputs[7].default_value=B.rgb('#2f6a4a');old=x.outputs[2]
        L(old,b.inputs['Base Color']);w=B._n(nt,'ShaderNodeTexNoise');w.inputs['Scale'].default_value=.8;L(g.outputs['Position'],w.inputs['Vector']);ad=B._n(nt,'ShaderNodeVectorMath',operation='MULTIPLY_ADD');L(w.outputs['Color'],ad.inputs[0]);ad.inputs[1].default_value=(1.1,1.1,1.1);L(g.outputs['Position'],ad.inputs[2]);v=B._n(nt,'ShaderNodeTexVoronoi',voronoi_dimensions='4D',feature='SMOOTH_F1');v.inputs['Scale'].default_value=1.15;v.inputs['Smoothness'].default_value=.35;L(ad.outputs[0],v.inputs['Vector']);nkey(v.inputs['W'],[(1,0),(n,1.1*n/24)]);p=B._n(nt,'ShaderNodeMath',operation='POWER');L(v.outputs['Distance'],p.inputs[0]);p.inputs[1].default_value=4.;q=B._n(nt,'ShaderNodeMath',operation='MULTIPLY');L(p.outputs[0],q.inputs[0]);q.inputs[1].default_value=caus*2.4;b.inputs['Emission Color'].default_value=(.85,1,.9,1);L(q.outputs[0],b.inputs['Emission Strength'])
    f=hf or (lambda x,y:z+.35*B.fbm(x,y,.05,3,4)+.05*math.sin((x*.5+y)*2.6+2*B.fbm(x,y,.1,2,2)));return B.terrain(f,at[0]-R,at[0]+R,at[1]-R,at[1]+R,step,B._M['seabed'],name='bed'),f
# =====================================================================  the bridge
def stadium(S,x,y,rings,m=0,k=9):
    """solid with half-round ends: rings=[(half x, half y, z),...]"""
    v=[];f=[]
    for a,b,z in rings:
        for i in range(k):t=math.pi*i/(k-1);v.append((x+a*math.cos(t),y+b-a+a*math.sin(t),z))
        for i in range(k):t=math.pi+math.pi*i/(k-1);v.append((x+a*math.cos(t),y-b+a+a*math.sin(t),z))
    q=2*k
    for j in range(len(rings)-1):
        for i in range(q):f.append((j*q+i,j*q+(i+1)%q,(j+1)*q+(i+1)%q,(j+1)*q+i))
    f+=[tuple(reversed(range(q))),tuple((len(rings)-1)*q+i for i in range(q))];S.part((v,f),m);return S
ZC=ZR-1.52                                                     # top of an ordinary pier
def piermesh(top=ZC,bot=-4.):
    S=Soup();stadium(S,0,0,[(1.62,3.1,bot),(1.55,3.0,-1.2),(1.55,3.0,-.9),(1.28,2.6,-.9),(1.05,2.25,top-.55)] if top>1 else [(1.62,3.1,bot),(1.55,3.0,-1.2)]);stadium(S,0,0,[(1.22,2.5,top-.56),(1.30,2.6,top-.45),(1.30,2.6,top)])
    for z in np.arange(.6,top-.8,1.25):a=1.28-(1.28-1.05)*(z+.9)/(top+.35);stadium(S,0,0,[(a+.012,2.6-.35*(z+.9)/(top+.35)+.012,z),(a+.012,2.6-.35*(z+.9)/(top+.35)+.012,z+.05)])
    return S
def girders(S,L=GL,rv=False,z=-.30,h=1.10,m=0,y0=.78):
    """two plate girders with cross bracing; z = their top"""
    for s in(-1,1):
        y=s*y0;S.box(0,y,z-h,L,.045,h,m=m);S.box(0,y,z-.05,L,.36,.05,m=m);S.box(0,y,z-h,L,.36,.05,m=m);xs=np.linspace(-L/2+.08,L/2-.08,11)
        for q in(-1,1):S.beams([(x,y+q*.09,z-h+.05) for x in xs],[(x,y+q*.09,z-.05) for x in xs],.05,.13,m,up=(0,1,0))
        if rv:
            x=np.arange(-L/2+.1,L/2,.17)
            for q in(-1,1):
                for zz in(-.14,-h+.14):S.rivets([(a,y+q*.024,z+zz) for a in x],(0,q,0),.022,n=6)
                S.rivets([(a,y+q*.12,z+.0) for a in x],(0,0,1),.022,n=6);S.rivets([(a,y+q*.12,z-h) for a in x],(0,0,-1),.022,n=6)
    xs=np.linspace(-L/2+.3,L/2-.3,7);S.beams([(x,-y0,z-.2) for x in xs]+[(x,-y0,z-h+.15) for x in xs],[(x,y0,z-.2) for x in xs]+[(x,y0,z-h+.15) for x in xs],.09,.09,m)
    S.beams([(a,(-1)**i*y0,z-h+.12) for i,a in enumerate(xs[:-1])]+[(a,(-1)**i*y0,z-.18) for i,a in enumerate(xs[:-1])],[(a,-(-1)**i*y0,z-h+.12) for i,a in enumerate(xs[1:])]+[(a,-(-1)**i*y0,z-.18) for i,a in enumerate(xs[1:])],.08,.05,m);return S
def track(S,x0,x1,walk=True,ms=1,mr=2,mp=3,rails=True,slp=True):
    """sleepers, metre-gauge rails and a plank walk; z=0 is the top of the rail"""
    n=max(2,int(round((x1-x0)/.72)));xs=x0+(np.arange(n)+.5)*(x1-x0)/n;r=random.Random(5)
    if slp:
        for x in xs:S.box(x,0,-.30,.24,2.5+r.uniform(-.05,.05),.16,m=ms)
    if rails:
        for y in(-.53,.53):S.box((x0+x1)/2,y,-.05,x1-x0,.07,.05,m=mr);S.box((x0+x1)/2,y,-.11,x1-x0,.022,.06,m=mr);S.box((x0+x1)/2,y,-.14,x1-x0,.13,.03,m=mr)
    if walk:
        for i in range(4):S.box((x0+x1)/2,-1.42-.24*i,-.13,x1-x0-.02,.215,.045,m=mp)
        S.beams([(x,-.9,-.20) for x in xs[1::3]],[(x,-2.3,-.20) for x in xs[1::3]],.10,.12,ms)
    return S
def smats():return [rust(),wood(),rail(),plank()]
def spanmesh(rv=False,walk=True):S=Soup();girders(S,rv=rv);track(S,-PITCH/2,PITCH/2,walk);return S
def px(i):
    """x of ordinary pier i: 0,1,2.. on the island side, -1,-2.. on the mainland side"""
    return XP0+i*PITCH if i>=0 else -XP0+(i+1)*PITCH
def sx(i):
    """x of the middle of span i: 0,1.. island side, -1,-2.. mainland side"""
    return XP0+(i+.5)*PITCH if i>=0 else -XP0+(i+.5)*PITCH
class Bridge:
    """b.pier[i], b.span[i]: instances, so 145 spans cost almost nothing. b.leaf = [mainland leaf, island leaf]"""
    def __init__(b,spans=True,lift=True,rng=None,near=(),mat=None,walk=True):
        pm=B._hide(piermesh().obj('pierp',concrete()));sm=B._hide(spanmesh(walk=walk).obj('spanp',mat or smats()));sn=B._hide(spanmesh(True,walk).obj('spann',mat or smats())) if near else sm;C=B.col('bridge');b.pier={};b.span={};r=random.Random(3)
        for i in range(-NL-1,NR_+1):
            if rng and not rng[0]<=i<=rng[1]:continue
            o=bpy.data.objects.new('pier',pm.data);o.location=(px(i),0,0);o.rotation_euler=(0,0,0 if i%2 else math.pi);C.objects.link(o);b.pier[i]=o
            if spans and -NL<=i<NR_:o=bpy.data.objects.new('span',(sn if i in near else sm).data);o.location=(sx(i),0,ZR);C.objects.link(o);b.span[i]=o
        b.leaf=[]
        if lift:b.leaf=[Leaf(-1),Leaf(1)];b.base=liftpiers()
    def drop(b,which):
        for i in which:
            if i in b.span:b.span[i].hide_render=True
    def open(b,frames):
        """frames=[(frame, degrees),...] for both leaves"""
        for l in b.leaf:l.swing(frames)
R_=7.2;TILT=75.
def liftpiers():
    """the two heavy piers of the opening span on each side, with the flat rolling track"""
    S=Soup()
    for s in(-1,1):
        for x,a in((34.6,2.3),(XP0-.1,1.7)):stadium(S,s*x,0,[(a+.5,5.2,-4),(a+.45,5.1,-.9),(a+.1,4.5,-.9),(a-.1,4.2,ZT-2.2),(a+.15,4.5,ZT-2.1),(a+.15,4.5,ZT-1.55)],0)
        for y in(-2.7,2.7):
            S.box(s*39.6,y,ZT-1.55,15.2,.06,1.45,m=1);S.box(s*39.6,y,ZT-1.55,15.2,.62,.07,m=1);S.box(s*39.6,y,ZT-.12,15.2,.74,.08,m=1);S.box(s*39.6,y,ZT-.04,15.2,.56,.04,m=2)
            xs=np.linspace(32.2,47,14);S.beams([(s*x,y+q*.15,ZT-1.5) for x in xs for q in(-1,1)],[(s*x,y+q*.15,ZT-.12) for x in xs for q in(-1,1)],.06,.24,1,up=(0,1,0));
            for q in(-1,1):S.beams([(s*(33.3+i*.62)-.10,y+q*.17,ZT+.02) for i in range(19)],[(s*(33.3+i*.62)+.10,y+q*.17,ZT+.02) for i in range(19)],.10,.05,1)
        for x in np.linspace(33,46.5,6):S.beams([(s*x,-2.7,ZT-1.0)],[(s*x,2.7,ZT-1.0)],.2,.5,1)
        track(S,min(s*33.05,s*46.4),max(s*33.05,s*46.4),False,3,4)
    o=S.obj('liftpier',[concrete(),black(),bright(),wood(),rail()]);me=o.data;q=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',q);q=q.reshape(-1,3);mi=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('material_index',mi)
    up=set()
    for p in me.polygons:
        if p.material_index in(3,4):up.update(p.vertices)
    q[list(up),2]+=ZR;me.vertices.foreach_set('co',q.ravel());me.update();return o
class Leaf:
    """one rolling leaf. side -1 = mainland (tip towards +x). l.swing([(frame, degrees)]) rolls it back on its heel.
    Parts: heel (curved iron with a bright tread), truss, red counterweight behind"""
    N=6
    def __init__(l,side,parts=None,rv=False,mats=None):
        l.side=side;l.base=empty('leaf',(side*LX,0,ZT+R_),rz=0 if side<0 else math.pi);l.R=empty('roll',(0,0,0),l.base);M=list(mats) if mats else [black(),bright(),weightred(),wood(),rail(),rust()];M.append(P_('rollband','#f2b01c',.5) if not mats else mats[0]);l.o={};L=32.95;n=l.N;xs=[0]+[L*(i/n) for i in range(1,n+1)];bz=-R_+.38;tz=lambda x:-R_+2.7+(9.2)*(1-x/L)**1.25;Y=2.7
        S=Soup()                                               # heel: curved plate girder from straight below the centre to behind it
        ph=np.linspace(math.radians(-4),math.radians(98),34);pt=lambda r,a:(-r*math.sin(a),-r*math.cos(a))
        for y in(-Y,Y):
            for r0,r1,w,m in((R_-.06,R_,.56,1),(R_-.40,R_-.06,.66,6),(R_-1.5,R_-1.42,.5,0)):
                v=[];f=[]
                for a in ph:
                    for r,q in((r0,-1),(r0,1),(r1,1),(r1,-1)):x,z=pt(r,a);v.append((x,y+q*w/2,z))
                k=len(ph)
                for i in range(k-1):
                    for j in range(4):f.append((i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j))
                f+=[(0,1,2,3),tuple((k-1)*4+j for j in(3,2,1,0))];S.part((v,f),m)
            v=[];f=[]
            for a in ph:
                for r in(R_-1.45,R_-.1):
                    for q in(-.035,.035):x,z=pt(r,a);v.append((x,y+q,z))
            for i in range(len(ph)-1):a=i*4;f+=[(a,a+4,a+6,a+2),(a+1,a+3,a+7,a+5)]
            S.part((v,f),0);b=ph[1::3];S.beams([(*pt(R_-1.42,a)[:1],y,pt(R_-1.42,a)[1]) for a in b],[(pt(R_-.14,a)[0],y,pt(R_-.14,a)[1]) for a in b],.10,.34,0,up=(0,1,0))
            for a in(5,35,65,95):x,z=pt(R_-1.4,math.radians(a));S.beams([(0,y,0)],[(x,y,z)],.42,.30,0,up=(0,1,0))
            S.part(B.tube((0,y-.28,0),(0,y+.28,0),.62,n=20),0);S.part(B.tube((0,y-.36,0),(0,y+.36,0),.26,n=16),1)
            for i in range(19):
                a=(.3+i*.62)/R_;x,z=pt(R_-.02,a);t=(math.cos(a)*-.11,-math.sin(a)*-.11)
                for q in(-1,1):S.beams([(x-t[0],y+q*.17,z-t[1])],[(x+t[0],y+q*.17,z+t[1])],.12,.07,0,up=(math.sin(a),0,math.cos(a)))
            P=[]                                                # rivets on the web of the heel
            for a in np.linspace(0,math.radians(96),46):
                for r in(R_-.30,R_-1.28):P.append((pt(r,a)[0],y,pt(r,a)[1]))
            for q in(-1,1):S.rivets([(p[0],p[1]+q*.036,p[2]) for p in P],(0,q,0),.05,0,n=7)
        l.o['heel']=S.obj('heel',M,parent=l.R);S=Soup()
        for y in(-Y,Y):                                         # truss
            g=np.linspace(0,L,67);S.beams([(a,y,bz) for a in g[:-1]],[(b_+.02,y,bz) for b_ in g[1:]],.5,.62,0)
            for i in range(n):a,b_=xs[i],xs[i+1];S.beams([(a,y,tz(a))],[(b_,y,tz(b_))],.5,.5,0);S.beams([(b_,y,bz)],[(b_,y,tz(b_))],.34,.3,0,up=(0,1,0));S.beams([(a,y,tz(a))],[(b_,y,bz)],.32,.26,0,up=(0,1,0))
            S.beams([(0,y,bz)],[(0,y,tz(0))],.6,.5,0,up=(0,1,0));S.beams([(-6.6,y,1.4),(0,y,tz(0)),(-1.0,y,0)],[(0,y,0.2),(-6.2,y,5.2),(-6.2,y,3.4)],.4,.34,0,up=(0,1,0))
            for i in range(n+1):
                for z in(bz,tz(xs[i])):S.box(xs[i],y+.0,z-.45,.95 if i<n else .5,.56,.9,m=0)
            if rv:S.rivets([(x,y+q*.255,bz+w) for x in np.arange(.3,L,.3) for w in(-.2,.2) for q in(-1,1)],(0,-1,0),.035,n=6)
        for i in range(n+1):
            z=tz(xs[i])
            if z-(-R_)>5.2:S.beams([(xs[i],-Y,z)],[(xs[i],Y,z)],.3,.36,0)
            S.beams([(xs[i],-Y,bz-.05)],[(xs[i],Y,bz-.05)],.26,.6,0)
        for i in range(n-1):
            if tz(xs[i+1])+R_>5.2:S.beams([(xs[i],-Y,tz(xs[i])),(xs[i],Y,tz(xs[i]))],[(xs[i+1],Y,tz(xs[i+1])),(xs[i+1],-Y,tz(xs[i+1]))],.16,.16,0)
        S.beams([(0,y,bz-.02) for y in(-.6,.6)],[(L,y,bz-.02) for y in(-.6,.6)],.2,.5,0);l.o['truss']=S.obj('truss',M,parent=l.R)
        S=Soup();track(S,.12,L+.02,True,3,4,3);q=ZR-ZT-R_;S.v=[v+np.array([0,0,q],np.float32) for v in S.v];l.o['deck']=S.obj('ldeck',M,parent=l.R)
        S=Soup();S.box(-5.35,0,1.35,3.5,6.9,4.0,m=2)            # counterweight: a big riveted red box with black straps
        for x in(-6.6,-5.35,-4.1):
            for y in(-3.47,3.47):S.box(x,y,1.3,.28,.06,4.1,m=0)
        for z in(1.3,5.2):S.box(-5.35,0,z,3.62,7.02,.2,m=0)
        for y in(-3.46,3.46):S.rivets([(x,y,z) for x in np.linspace(-6.95,-3.75,12) for z in(1.7,4.95)],(0,np.sign(y),0),.06,0,n=7)
        l.o['weight']=S.obj('cweight',M,parent=l.R);l.pose(1,0)
    def pose(l,f,deg):
        a=math.radians(deg);l.R.location=(-R_*a,0,0);l.R.rotation_euler=(0,-a,0);l.R.keyframe_insert('location',frame=f);l.R.keyframe_insert('rotation_euler',frame=f)
    def swing(l,frames):
        F=frames;f=F[0][0]
        for a,b in zip(F,F[1:]):
            for g in range(a[0],b[0]+1,2):u=B.ease((g-a[0])/max(1,b[0]-a[0]));l.pose(g,a[1]+(b[1]-a[1])*u)
        l.pose(F[-1][0],F[-1][1])
    def pt(l,deg,x,y,z):
        """world point of a leaf point (x along the leaf from the heel, z from the centre of the curve) at an opening angle"""
        a=math.radians(deg);p=V((x*math.cos(a)-z*math.sin(a)-R_*a,y,x*math.sin(a)+z*math.cos(a)));return V((p.x-LX,p.y,p.z+ZT+R_)) if l.side<0 else V((-p.x+LX,-p.y,p.z+ZT+R_))
def platform(x0,x1,y0,y1,z,mat=None,seed=1,rail_=True):
    """plank floor with a light handrail along y0"""
    S=Soup();r=random.Random(seed);y=y0
    while y<y1-.02:S.box((x0+x1)/2+r.uniform(-.05,.05),y+.14,z-.07+r.uniform(-.006,.006),x1-x0,.268,.06,m=0);y+=.28
    for x in np.arange(x0+.4,x1,1.9):S.box(x,(y0+y1)/2,z-.22,.14,y1-y0,.15,m=1)
    if rail_:
        for x in np.arange(x0+.1,x1+.1,1.9):S.tube((x,y0+.05,z-.1),(x,y0+.05,z+1.0),.03,m=1)
        for h in(.55,1.0):S.tube((x0,y0+.05,z+h),(x1,y0+.05,z+h),.022,m=1)
    return S.obj('platform',[mat or plank(),wood()])
def leverstand(x,y,z,n,rz=0,period=34,men=True,seed=1,amp=11.5,who=4):
    """hand gear: a toothed wheel in an iron frame, turned by two long levers that men pull down in turn. Returns root and crew"""
    R=empty('lever',(x,y,z),rz=rz);S=Soup()
    for s in(-1,1):
        S.beams([(-.55,s*.42,0),(.55,s*.42,0)],[(0,s*.42,1.28),(0,s*.42,1.28)],.10,.13,0,up=(0,1,0));S.beams([(-.75,s*.42,.06)],[(.75,s*.42,.06)],.16,.12,0)
    S.tube((0,-.95,1.25),(0,.95,1.25),.06,m=1);S.obj('lframe',[black(),bright()],parent=R);W=empty('lw',(0,0,1.25),R);S=Soup();S.part(B.tube((0,-.07,0),(0,.07,0),.62,n=30),2);S.part(B.tube((0,-.10,0),(0,.10,0),.2,n=16),0)
    for i in range(26):a=TAU*i/26;S.beams([(math.cos(a)*.60,0,math.sin(a)*.60)],[(math.cos(a)*.72,0,math.sin(a)*.72)],.08,.13,2,up=(0,1,0))
    S.obj('gear',[black(),bright(),rust()],parent=W);key(W,'rotation_euler',[(1,(0,0,0)),(n,(0,TAU*n/(period*6),0))],lin=True);crew=[];ang=lambda f,s:math.radians(amp*math.sin(TAU*f/period+(0 if s<0 else math.pi)))
    LL=2.15
    for s in(-1,1):                                             # two levers, one on each side of the gear, working against each other
        e=empty('arm',(0,s*.72,1.25),R);S=Soup();S.beams([(-LL,0,0)],[(LL,0,0)],.09,.12,0);S.part(B.tube((0,-.08,0),(0,.08,0),.17,n=16),1)
        for q in(-1,1):S.part(B.tube((q*LL,-.55,0),(q*LL,.55,0),.032,n=12),3)
        S.obj('armb',[black(),bright(),rust(),wood()],parent=e)
        for f in range(1,n+3):e.rotation_euler=(0,ang(f,s),0);e.keyframe_insert('rotation_euler',frame=f)
        for q in(-1,1):
            if not men or len(crew)>=who:continue
            i=len(crew);loc,yaw=V((q*(LL+.30),s*.72,0)),-90 if q>0 else 90;P=man('worker',loc,yaw,seed+i*3,parent=R);to=near_(P,loc,yaw);sd=1 if q>0 else -1
            def hz(f,h,s=s,q=q):a=ang(f,s);return V((q*LL*math.cos(a),s*.72+h,1.25-q*LL*math.sin(a)))
            work(P,1,n,lambda f,hz=hz,sd=sd,to=to:to(hz(f,.24*sd)),lambda f,hz=hz,sd=sd,to=to:to(hz(f,-.24*sd)),thumb='in',look=to((0,s*.3,1.3)),strain=1.,local=True);crew.append(P)
    return R,crew
# =====================================================================  trains
class Train:
    """moves along x. t.run([(frame, x of the front)]) turns the wheels too. face=+1: front towards +x"""
    def __init__(t,face=1,z=ZR):
        t.R=empty('train',(0,0,z),rz=0 if face>0 else math.pi);t.face=face;t.wh=[];t.rods=[]
    def wheels(t,xs,r,y=.53,spokes=0,mat=1):
        for x in xs:
            e=empty('ax',(x,0,r),t.R);S=Soup()
            for s in(-1,1):
                if spokes:
                    S.part(ring((0,s*y,0),r-.05,.055,n=30),2);S.part(B.tube((0,s*y-.05,0),(0,s*y+.05,0),r*.24,n=14),0);a=np.arange(spokes)*TAU/spokes;S.beams([(math.cos(q)*r*.2,s*y,math.sin(q)*r*.2) for q in a],[(math.cos(q)*(r-.06),s*y,math.sin(q)*(r-.06)) for q in a],.05,.06,0,up=(0,1,0))
                else:S.part(B.tube((0,s*y-.05,0),(0,s*y+.05,0),r,n=20),0);S.part(B.tube((0,s*y-.07,0),(0,s*y+.07,0),r*.3,n=10),2)
            S.obj('wheel',[P_('whl','#241f1e',.5),black(),P_('whlrim','#b7b4ae',.35,metal=.6)],parent=e);t.wh.append((e,r))
    def run(t,frames,step=2):
        x0=frames[0][1]
        for a,b in zip(frames,frames[1:]):
            for f in range(a[0],b[0]+step,step):
                f=min(f,b[0]);u=(f-a[0])/max(1,b[0]-a[0]);x=a[1]+(b[1]-a[1])*u;t.R.location.x=x;t.R.keyframe_insert('location',frame=f);d=(x-x0)*t.face
                for e,r in t.wh:e.rotation_euler=(0,d/r,0);e.keyframe_insert('rotation_euler',frame=f)
                for o,r,y in t.rods:q=d/r;o.location=(math.sin(-q+math.pi/2)*.24*0+.24*math.cos(q+(0 if y<0 else math.pi/2)),0,-.24*math.sin(q+(0 if y<0 else math.pi/2)));o.keyframe_insert('location',frame=f)
        linear(t.R);[linear(e) for e,_ in t.wh];[linear(o) for o,_,_ in t.rods]
def steam1914(face=1,cars=5,garland=False,stone=0,z=ZR,cream='#ecd9a6',body='#8a2a22'):
    """metre-gauge 4-6-0 of about 1914 with tender and short wooden coaches (or open stone wagons). Front buffer at local x=0, train towards -x"""
    t=Train(face,z);M=[P_('lblack','#1d2226',.32,metal=.2),P_('brass','#d8a83e',.28,metal=.8),P_('lred','#c4321f',.45),P_('lgreen','#1e5a48',.4),P_('cabin','#120f0e',.9)];S=Soup();R=t.R
    S.part(B.tube((-1.1,0,2.02),(-2.4,0,2.02),.74,n=28),0);S.part(B.tube((-1.06,0,2.02),(-1.12,0,2.02),.66,n=28),0);S.part(B.tube((-2.4,0,2.02),(-6.3,0,2.02),.70,n=28),3)
    for x in(-2.45,-3.6,-4.8,-6.0):S.part(B.tube((x,0,2.02),(x-.07,0,2.02),.715,n=28),1)
    S.part(B.lathe(-1.75,0,[(.24,2.6),(.20,2.75),(.20,3.35),(.27,3.42),(.27,3.5),(.2,3.5)],18),0);S.part(B.lathe(-1.75,0,[(.285,3.36),(.285,3.42)],18),1);S.part(B.lathe(-3.3,0,[(.30,2.6),(.30,2.95),(.22,3.12),(.05,3.18)],18),1);S.part(B.lathe(-4.9,0,[(.2,2.6),(.2,2.9),(.1,3.0)],14),0)
    S.part(B.tube((-1.02,0,2.55),(-.86,0,2.55),.15,n=16),1);S.part(B.tube((-.86,0,2.55),(-.84,0,2.55),.125,n=16),5)   # head lamp
    S.box(-.32,0,.72,.18,2.1,.42,m=2);S.box(-3.4,0,1.10,6.2,2.1,.08,m=0);S.box(-3.4,0,.72,6.4,.7,.35,m=0)
    for s in(-1,1):S.part(B.tube((-.22,s*.75,.95),(.0,s*.75,.95),.17,n=14),0);S.part(B.tube((-1.25,s*.98,.72),(-2.15,s*.98,.72),.22,n=16),0);S.part(B.tube((-1.2,s*.98,.72),(-1.26,s*.98,.72),.24,n=16),1);S.box(-3.9,s*1.03,1.12,3.9,.05,.34,m=3);S.box(-3.9,s*1.06,1.40,3.9,.02,.04,m=1)
    S.box(-6.5,0,.95,.10,2.1,1.7,m=3)
    for s in(-1,1):S.box(-7.15,s*1.03,.95,1.4,.06,1.05,m=3);S.box(-7.15,s*1.065,1.05,1.2,.012,.80,m=0);S.box(-6.52,s*1.02,1.95,.1,.08,1.15,m=3);S.box(-7.85,s*1.02,1.95,.08,.08,1.15,m=3)
    S.box(-7.25,0,3.08,1.9,2.4,.10,m=0);S.box(-8.05,0,.72,.3,1.8,.3,m=0);S.box(-10.0,0,.95,3.4,2.0,1.35,m=3);S.box(-10.0,0,2.3,3.5,2.1,.07,m=0);r=random.Random(2)
    for i in range(50):S.ball(-10+r.uniform(-1.4,1.4),r.uniform(-.8,.8),2.36+r.uniform(-.05,.18),r.uniform(.12,.24),n=6,m=4,mat=0)
    S.box(-10,0,.70,3.5,1.6,.26,m=0);S.obj('loco',M+[P_('lampg','#fff0b8',.2,emit=2.5)],True,.5,R)
    t.wheels((-2.9,-4.15,-5.4),.56,spokes=10);t.wheels((-1.15,-1.95),.33);t.wheels((-8.9,-10.0,-11.1),.38)
    for s in(-1,1):e=empty('rodp',(0,0,.56),R);q=empty('rod',(0,0,0),e);S=Soup();S.beams([(-2.7,s*.72,0),(-1.9,s*.80,.12)],[(-5.6,s*.72,0),(-4.15,s*.76,0)],.05,.10,0);S.obj('rodm',[bright()],parent=q);t.rods.append((q,.56,s))
    if garland:
        S=Soup();a=np.linspace(-2.5,-.64,16)
        for k in range(2):
            for i in range(40):q=-math.pi*(.02+.96*i/39);S.ball(-.98,math.cos(q)*(.70-.18*k),2.10+math.sin(q)*(.62-.2*k)+.2,.075,n=7,m=5,mat=(i+k)%2)
        for i in range(24):S.ball(-.22,-1+i*2/23,1.16-.10*abs(math.sin(i*.55)),.065,n=7,m=5,mat=i%2)
        S.obj('garland',[P_('mari','#ff9a12',.8),P_('mari2','#ffd23c',.8)],True,None,R)
    x=-12.4;t.cars=[]
    for c in range(stone or cars):
        if stone:x-=wagon1(t,x,seed=c)
        else:t.cars.append(x);x-=coach(t,x,cream,body)
    t.len=-x;return t
def coach(t,x,cream='#ecd9a6',body='#8a2a22',L=9.4):
    """short wooden coach with real window openings"""
    S=Soup();c=x-L/2-.3;W=2.3
    S.box(c,0,.62,L,1.9,.3,m=2);S.box(c,0,.92,L,W,.06,m=2)
    for s in(-1,1):
        S.box(c,s*(W/2-.04),.95,L,.08,.95,m=1);S.box(c,s*(W/2+.005),1.84,L,.03,.07,m=0);S.box(c,s*(W/2-.04),2.62,L,.08,.32,m=0)
        for i in range(9):S.box(c-L/2+.06+i*(L-.12)/8,s*(W/2-.04),1.9,.14 if i%2 else .22,.085,.75,m=0)
        S.box(c+s*(L/2-.03),0,.95,.06,W,1.98,m=1)
    v=[];f=[];k=11
    for q in(-1,1):
        for i in range(k):a=math.pi*i/(k-1);v.append((c+q*(L/2+.18),math.cos(a)*(W/2+.12),2.92+math.sin(a)*.34))
    for i in range(k-1):f.append((i,i+1,k+i+1,k+i))
    f+=[tuple(range(k)),tuple(range(2*k-1,k-1,-1))];S.part((v,f),3);S.box(c,0,.96,L-.2,W-.3,.03,m=4);S.box(c+L/2+.15,0,.72,.35,.18,.12,m=2)
    S.obj('coach',[P_('ccream',cream,.5),P_('cbody',body,.42),P_('lblack','#1d2226',.32,metal=.2),P_('croof','#e9e5d8',.6),P_('cabin','#3a2a20',.9)],True,.5,t.R);t.wheels((c-L*.33,c+L*.33),.40);return L+.6
def wagon1(t,x,L=6.2,seed=1,load='stone'):
    S=Soup();c=x-L/2-.3;S.box(c,0,.70,L,2.0,.22,m=0)
    for s in(-1,1):S.box(c,s*1.0,.92,L,.07,.75,m=0);S.box(c+s*(L/2-.04),0,.92,.07,2.0,.75,m=0);S.beams([(c+q,s*1.05,.9) for q in(-2.6,-.9,.9,2.6)],[(c+q,s*1.05,1.68) for q in(-2.6,-.9,.9,2.6)],.10,.08,1,up=(0,1,0))
    r=random.Random(seed)
    for i in range(52):S.part(xfstone(r,(c+r.uniform(-L*.43,L*.43),r.uniform(-.78,.78),1.55+r.uniform(-.1,.28)),r.uniform(.18,.34)),2)
    S.obj('wagon',[rust(),black(),B.ground('granite',('#6f6a66','#989189','#bdb5aa'),1.5,.5,.03)],parent=t.R);t.wheels((c-1.9,c+1.9),.40);return L+.6
def xfstone(r,p,s):
    v,f=B.ball(0,0,0,s,s*r.uniform(.7,1),s*r.uniform(.6,.9),n=6,m=4);j=r.uniform(0,9);v=[tuple(V(p)+V(q)*(1+.45*math.sin(q[0]*31/s*.2+j)*math.cos(q[1]*27/s*.2+j*2))) for q in v];return v,f
def diesel2022(face=1,cars=6,z=ZR):
    """broad-gauge passenger train of the last years: a blue and cream diesel and long blue coaches"""
    t=Train(face,z);M=[P_('dblue','#1c55a8',.35),P_('dcream','#f0e6c8',.4),P_('ddark','#20262c',.4),P_('dglass','#26414f',.12),P_('dred','#d4351f',.45),P_('lampg','#fff0b8',.2,emit=2.5)];S=Soup();R=t.R;S.box(-7.4,0,.95,14.2,2.9,.35,m=2);S.box(-2.0,0,1.3,2.2,2.8,2.35,m=0);S.box(-1.7,0,3.6,2.9,2.95,.12,m=1);S.box(-.75,0,1.3,.8,2.3,1.15,m=0);S.box(-8.6,0,1.3,11.2,2.2,2.1,m=0);S.box(-8.6,0,3.4,11.0,1.9,.2,m=1);S.box(-8.6,0,2.1,11.25,2.22,.32,m=1);S.box(-2.0,0,1.75,2.24,2.84,.3,m=1);S.box(-.89,0,2.75,.05,2.2,.62,m=3)
    for s in(-1,1):S.box(-2.0,s*1.41,2.75,1.2,.05,.6,m=3);S.part(B.tube((-.36,s*.7,2.15),(-.33,s*.7,2.15),.14,n=14),5)
    S.box(-.32,0,.95,.12,2.8,.5,m=4);S.obj('diesel',M,parent=R);t.wheels((-2,-3.4,-4.8,-9.8,-11.2,-12.6),.5,y=.84);x=-14.9
    for c in range(cars):
        L=21.;q=x-L/2;S=Soup();S.box(q,0,.95,L,2.9,1.05,m=0);S.box(q,0,2.0,L,2.92,.06,m=1);S.box(q,0,2.9,L,2.9,.5,m=0);S.box(q,0,3.4,L,2.7,.22,m=6,taper=.96);S.box(q,0,2.05,L-.3,2.5,.85,m=2)
        for s in(-1,1):
            for i in range(17):S.box(q-L/2+.12+i*(L-.24)/16,s*1.43,2.05,.34,.06,.86,m=0)
        S.obj('icf',M+[P_('droof','#c8ccca',.5)],parent=R);t.wheels((q-8.4,q-6,q+6,q+8.4),.46,y=.84);x-=L+.7
    t.len=-x;return t
# =====================================================================  boats
def hull(L,W,D,bow,stern,M,parent,sq=2.3,flat=.2,n=19,deck=.32,name='hull'):
    """painted hull, bow towards -y. M=[top strake, second strake, bottom, deck, rim]"""
    v=[];f=[];mi=[];q=[(-1,1.),(-1.0,.80),(-.97,.52),(-.74,.10),(-.3,-.14),(.3,-.14),(.74,.10),(.97,.52),(1.0,.80),(1,1.)];k=len(q);sh=lambda t:(bow if t<0 else stern)*abs(t)**3
    for i in range(n):
        t=-1+2*i/(n-1);w=W/2*max(.04,1-abs(t)**sq*(1-.45*flat*(t>0)))
        for a,z in q:v.append((a*w,t*L/2,-D*.35+z*D*.75+sh(t)*(.35+.65*max(0,z))))
    S=Soup();cl={0:0,8:0,1:1,7:1};by={}
    for i in range(n-1):
        for j in range(k-1):by.setdefault(cl.get(j,2),[]).append((i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j))
    S.part((v,by[2]),2);S.part((v,by[0]),0);S.part((v,by[1]),1);S.part((v,[tuple(range(k)),tuple(reversed(range((n-1)*k,n*k)))]),1);dk=[];df=[]
    for i in range(n):t=-1+2*i/(n-1);w=W/2*max(.03,1-abs(t)**sq*(1-.45*flat*(t>0)))*.96;z=-D*.35+D*.75*deck+sh(t)*.55;dk+=[(-w,t*L/2,z),(w,t*L/2,z)]
    S.part((dk,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n-1)]),3);z1=lambda t:-D*.35+D*.75+sh(t)
    for s in(-1,1):
        p=[(s*W/2*max(.04,1-abs(t)**sq*(1-.45*flat*(t>0))),t*L/2,z1(t)) for t in np.linspace(-1,1,n)]
        for a,b in zip(p,p[1:]):S.tube(a,b,max(.03,D*.045),n=6,m=4)
    o=S.obj(name,M,True,.5,parent);o['deck']=-D*.35+D*.75*deck;return o
BOATCOL=[('#e8432a','#ffd034','#1f7fb0'),('#1b74b8','#ffffff','#e2452c'),('#ffc21f','#1f8f6a','#b8301f'),('#15958c','#ffdc4a','#d8402a'),('#f07a1c','#f6f3e4','#17618f')]
def vallam(ci=0,L=8.2,sail=False,seed=0):
    """bright fishing boat. The floor for standing people is at z=R['deck']"""
    R=empty('vallam');c=BOATCOL[ci%5];W=L*.235;o=hull(L,W,1.15,1.0,.45,[P_('bt%d'%(ci%5),c[0],.45),P_('bm%d'%(ci%5),c[1],.45),P_('bb%d'%(ci%5),c[2],.5),plank(),P_('brim','#f7efda',.5)],R);R['deck']=o['deck'];S=Soup()
    for y in(-L*.24,L*.02,L*.27):S.box(0,y,R['deck']+.22,W*.90*(1-abs(2*y/L)**2.3),.26,.06,m=0)
    r=random.Random(seed);nm=1
    for i in range(16):S.ball(r.uniform(-.3,.3)*W,L*.36+r.uniform(-.4,.4),R['deck']+.12+r.uniform(0,.2),r.uniform(.12,.2),n=7,m=5,mat=1)
    for s in(-1,1):S.part(B.tube((s*W*.30,-L*.375,.62),(s*W*.345,-L*.375,.62),.10,n=14),2);S.part(B.tube((s*W*.31,-L*.375,.62),(s*W*.352,-L*.375,.62),.05,n=12),3)
    if sail:
        S.tube((0,-L*.12,R['deck']),(0,-L*.12,L*.72),.06,.04,m=0);v=[];f=[];k=9;A=V((0,-L*.44,1.3));C_=V((0,L*.30,1.25));T=V((0,-L*.10,L*.86))
        for i in range(k+1):
            for j in range(k+1):u=i/k;w=j/k*(1-u);p=A+(T-A)*u+(C_-A)*w;p=p+V((.75*math.sin(math.pi*min(1,w*1.1))*math.sin(math.pi*min(1,.15+u))*(L/8),0,0));v.append(tuple(p))
        for i in range(k):
            for j in range(k):a=i*(k+1)+j;f.append((a,a+1,a+k+2,a+k+1))
        S.part((v,f),4);S.tube(tuple(A),tuple(T),.05,m=0)
    S.obj('bits',[plank(),P_('net','#2d8f86',.95),P_('eyew','#ffffff',.5),P_('eyeb','#101418',.4),P_('sail%d'%(ci%3),('#f4ead0','#e9dcc0','#f0d9a0')[ci%3],.85)],True,.5,R);return R
def coaster():
    """small steam cargo ship, 34 m, bow towards -y; top of the mast 17 m"""
    R=empty('coaster');hull(34,6.8,4.4,1.9,.9,[P_('csw','#f5f1e4',.45),P_('csk','#1a2c38',.4),P_('csr','#b9321f',.5),plank(),P_('brim','#f7efda',.5)],R,sq=3.2,flat=.8,deck=.70);S=Soup();z=.85;S.box(0,8.6,z,4.6,7.6,2.3,m=0);S.box(0,8.6,z+2.3,5.4,8.6,.14,m=1);S.box(0,7.0,z+2.44,3.8,3.4,2.1,m=0);S.box(0,7.0,z+4.54,4.6,4.2,.14,m=1);S.box(0,5.28,z+3.3,3.4,.06,.8,m=3)
    for s in(-1,1):S.box(s*1.92,7.0,z+3.3,.06,2.8,.8,m=3);[S.part(B.tube((s*2.31,y,z+1.3),(s*2.34,y,z+1.3),.22,n=14),3) for y in(5.6,7.2,8.8,10.4,11.8)]
    S.part(B.tube((0,10.6,z+2.4),(0,10.9,z+6.2),.62,n=20),2);S.part(B.tube((0,10.82,z+5.4),(0,10.9,z+6.25),.64,n=20),4);S.tube((0,-5,z),(0,-5,15.6),.16,.09,m=5);S.tube((0,-5,z+2.2),(0,-11.5,z+7.2),.10,.07,m=5);S.tube((0,-5,14.4),(0,-11.5,z+7.2),.025,m=4)
    for y in(-9.0,-1.0):S.box(0,y,z-.1,3.6,5.0,.7,m=5);S.box(0,y,z+.6,3.9,5.3,.08,m=6)
    S.box(0,-14.6,1.7,1.2,1.0,.8,m=4)
    for s in(-1,1):S.beams([(s*3.0,y,z+.75) for y in(-6,)],[(s*3.0,4,z+.75)],.04,.05,m=4)
    S.obj('csup',[P_('csw','#f5f1e4',.45),P_('csteak','#c98a45',.5),P_('csf','#f0a51e',.5),P_('dglass','#26414f',.12),black(),wood(),P_('tarp','#3f7f66',.8)],True,.5,R);return R
def thoni(seed=0):
    """two-masted wooden cargo sailer, 21 m long, masts 19 m: far too tall for the closed bridge"""
    R=empty('thoni');o=hull(21,5.4,3.3,1.7,1.2,[P_('ths','#f2c230',.5),P_('thm','#2a6f86',.5),P_('thb','#5a2a18',.6),plank(),P_('brim','#f7efda',.5)],R,deck=.66);R['deck']=o['deck'];S=Soup();z=o['deck'];S.box(0,6.6,z,3.4,3.4,1.7,m=0);S.box(0,6.6,z+1.7,3.9,3.9,.12,m=1)
    for y,h,w in((-3.6,18.6,7.2),(4.0,15.6,6.0)):
        S.tube((0,y,z),(0,y,h),.17,.09,m=1);S.tube((-w*.55,y-.25,h*.83),(w*.55,y-.25,h*.90),.09,m=1);S.tube((-w*.5,y-.3,3.6),(w*.5,y-.3,3.9),.08,m=1);v=[];f=[];k=8
        for j in range(k+1):
            for i in range(k+1):a=-1+2*i/k;c=j/k;zz=3.7+(h*.865-3.7)*c+a*.3*(.5+.5*c);v.append((a*w*(.49+.04*c),y-.32-1.35*math.sin(math.pi*c)**.8*(1-.45*a*a)-.1,zz))
        for j in range(k):
            for i in range(k):q=j*(k+1)+i;f.append((q,q+1,q+k+2,q+k+1))
        S.part((v,f),2)
        for s in(-1,1):S.tube((0,y,h*.95),(s*2.4,y+1.6,1.7),.025,m=3)
    S.tube((0,-9.6,2.4),(0,-14.6,4.4),.12,.06,m=1);S.obj('rig',[P_('thcab','#b9502a',.6),wood(),P_('thsail','#f6ecd4',.85),rope_m()],True,.5,R);return R
def barge(L=17,W=7.5):
    """timber lifting barge with two hand winches and an A-frame over the bow (-y). Deck at z=.95"""
    R=empty('barge');S=Soup();r=random.Random(2)
    S.box(0,0,-.55,W,L,1.3,m=0)
    for i in range(int(L/.42)):S.box(0,-L/2+.21+i*.42,.75,W+.24+r.uniform(-.06,.06),.38,.10+r.uniform(0,.012),m=1)
    for s in(-1,1):
        S.box(s*(W/2+.02),0,.35,.14,L,.32,m=2)
        for y in np.linspace(-L/2+1,L/2-1,6):S.part(B.tube((s*(W/2+.3),y,-.2),(s*(W/2+.3),y,.6),.26,n=12),3)
    S.obj('bargeh',[wood(),plank(),P_('bstripe','#f2b21c',.55),black()],parent=R);A=empty('aframe',(0,-L/2+1.0,.85),R);S=Soup()
    for s in(-1,1):S.tube((s*2.7,0,0),(s*.35,-2.4,7.0),.17,.13,m=0);S.tube((s*2.4,5.8,0),(s*.3,-2.35,6.9),.035,m=1)
    S.tube((-1.75,-.98,2.9),(1.75,-.98,2.9),.10,m=0);S.tube((-.75,-2.42,6.95),(.75,-2.42,6.95),.13,m=2);S.part(ring((0,-2.42,6.6),.24,.06,ax='x'),2);S.obj('afr',[wood(),rope_m(),black()],parent=A);R['deck']=.86;return R
def winch(n,turns=1.,men=True,seed=5,parent=None,loc=(0,0,0),rz=0,crank=.30,z0=1.04,dirn=1,flip=False):
    """hand winch: rope drum along x, a crank handle at each end, one man at each handle. The rope leaves towards -y. Returns root, crew"""
    R=empty('winch',loc,parent,rz);S=Soup()
    for s in(-1,1):S.beams([(s*.62,-.5,0),(s*.62,.5,0)],[(s*.62,0,z0+.12),(s*.62,0,z0+.12)],.10,.10,0,up=(1,0,0));S.box(s*.62,0,0,.16,1.3,.10,m=0)
    S.box(0,.5,.0,1.4,.12,.10,m=0);S.obj('wfr',[rust()],parent=R);D=empty('drum',(0,0,z0),R);S=Soup();S.part(B.tube((-.55,0,0),(.55,0,0),.17,n=18),2)
    for s in(-1,1):S.part(B.tube((s*.55,0,0),(s*.50,0,0),.34,n=22),0)
    for x in np.arange(-.42,.43,.062):S.part(ring((x,0,0),.19,.03,ax='x',n=18,m=6),2)
    a0=0
    for s in(-1,1):a=0 if s<0 else math.pi;c,q=math.cos(a)*crank,math.sin(a)*crank;S.beams([(s*.86,0,0)],[(s*.86,c,q)],.05,.09,1,up=(1,0,0));S.tube((s*.5,0,0),(s*.88,0,0),.045,m=1);S.part(B.tube((s*.86,c,q),(s*1.32,c,q),.026,n=10),3)
    S.obj('drm',[black(),bright(),rope_m(),wood()],True,.6,D);w=lambda f:dirn*TAU*turns*(f/24);key(D,'rotation_euler',[(0,(w(0),0,0)),(n+2,(w(n+2),0,0))],lin=True);crew=[]
    if men:
        for s in(-1,1):
            fl=-1 if flip else 1;loc=V((s*1.09,.60*fl,0));P=man('worker',loc,180 if flip else 0,seed+(0 if s<0 else 4),parent=R);to=near_(P,loc,180 if flip else 0);a=0 if s<0 else math.pi
            g=lambda f,dx,a=a,s=s:V((s*1.09+dx,math.cos(a+w(f))*crank,z0+math.sin(a+w(f))*crank))
            work(P,1,n,lambda f,g=g,to=to,fl=fl:to(g(f,-.11*fl)),lambda f,g=g,to=to,fl=fl:to(g(f,.11*fl)),thumb='in',look=to((0,-3*fl,1.1)),strain=1.,local=True);crew.append(P)
    return R,crew
# =====================================================================  shore, palms, props
def palms(n,pts,storm=0.,seed=3,near=0):
    """coconut palms that move in the wind; storm 0..1 bends them. Returns nothing"""
    r=random.Random(seed);C=B.col('palms');tr=B.plain('pb_trunk','#9a7d5c',.9,bump=.5,scale=12);lf=[P_('frond0','#3f8f3a',.6),P_('frond1','#6bab3e',.6)];protos=[]
    for k in range(3):
        S=Soup();b=r.uniform(.6,1.5)+storm*2.6;h=r.uniform(8,10.5);p=[(b*(t**2),0,h*t*(1-.10*storm*t)) for t in np.linspace(0,1,8)]
        for i in range(7):S.tube(p[i],p[i+1],.21-.013*i,.20-.013*i,n=9)
        S.part(B.lathe(0,0,[(.36,-.1),(.24,.5)],10));T=S.obj('ptr',tr,True,.8);B._hide(T);S=Soup()
        for j in range(15):
            a=TAU*j/15+r.uniform(-.15,.15);L=r.uniform(3.0,3.9);up=r.uniform(.15,.95)-(j%3==0)*.6;m=j%2;d=V((math.cos(a),math.sin(a),0));d=(d*(1-.62*storm)+V((1,0,0))*1.0*storm);d.normalize();s_=d.cross(V((0,0,1))).normalized();q=[]
            for t in np.linspace(0,1,15):q.append(d*L*t*(1-.10*t)+V((0,0,up*L*t*.75-1.12*L*t*t*(1-.45*storm))))
            v=[];f=[]
            for i,(c,t) in enumerate(zip(q,np.linspace(0,1,15))):
                w=.62*math.sin(math.pi*min(1,.12+t*.92))**.7;v+=[tuple(c)]+[tuple(c+s_*w*e+V((0,0,-.30*w))+d*.28*w) for e in(-1,1)]
            for i in range(14):
                for e in(1,2):c=V(v[3*i+3])*.55+V(v[3*i])*.45;v.append(tuple(V(v[3*i+e])*.92+c*.08));g=len(v)-1;f.append((3*i,g,3*i+3) if e==1 else (3*i,3*i+3,g));v.append(tuple(V(v[3*i+3+e])*.7+V(v[3*i+e])*.3));f.append((3*i+3,g,len(v)-1) if e==1 else (3*i+3,len(v)-1,g))
            S.part((v,f),m)
        for j in range(6):a=TAU*j/6;S.ball(math.cos(a)*.24,math.sin(a)*.24,-.28,.15,n=8,m=6,mat=2)
        K=S.obj('pcr',lf+[P_('coco','#7d8f2f',.6)]);B._hide(K);protos.append((T,K,p[-1]))
    for i,q in enumerate(pts):
        T,K,top=r.choice(protos);s=r.uniform(.8,1.15);e=bpy.data.objects.new('palm',None);e.location=q[:3];e.scale=(s,)*3;e.rotation_euler=(0,0,r.uniform(-.3,.3) if storm else r.uniform(0,TAU));C.objects.link(e);a=bpy.data.objects.new('t',T.data);a.parent=e;C.objects.link(a);b=bpy.data.objects.new('c',K.data);b.parent=e;b.location=top;C.objects.link(b);ph=r.uniform(0,6);sp=.13+.32*storm;am=.05+.13*storm;rz=r.uniform(0,6) if not storm else r.uniform(-.2,.2)
        if near and i>=near:b.rotation_euler=(0,0,rz);continue
        for f in range(1,n+6,3 if storm else 6):b.rotation_euler=(am*math.sin(f*sp+ph),am*math.sin(f*sp*1.37+ph*2)+.10*storm,rz+am*math.sin(f*sp*.8+ph));e.rotation_euler.x=am*.18*math.sin(f*sp+ph+.5);e.rotation_euler.y=am*.25*math.sin(f*sp*.9+ph);b.keyframe_insert('rotation_euler',frame=f);e.keyframe_insert('rotation_euler',frame=f)
def shores(n,near=0,palm=70,seed=6):
    """the two flat ends of the bridge: white beach, scrub, coconut palms"""
    r=random.Random(seed);xe=XP0+NR_*PITCH;out=[]
    for s in(-1,1):
        def h(x,y,s=s):
            d=s*x-(xe-14)-26*math.sin(y*.011+s)-10*math.sin(y*.031)+18*math.exp(-(y/40)**2);return max(-3.5,min(3.2+.7*B.fbm(x,y,.02,3,3),d*.055))+(0 if abs(y)>5.5 else max(0,min(1,(d-10)/16))*(ZR-4.2))
        out.append(B.terrain(h,min(s*(xe-60),s*(xe+900)),max(s*(xe-60),s*(xe+900)),-900,900,11,B.ground('shore',('#5f7a3e','#b9ab74','#f3e8c8'),.03,.4,.05,fine=20,mixf=.35)));p=[]
        while len(p)<palm:
            x=s*(xe+r.uniform(20,420)*r.random()+12);y=r.uniform(-420,420)
            if abs(y)>11 and h(x,y)>1.4:p.append((x,y,h(x,y)-.1))
        palms(n,p,near=near,seed=seed+s)
    return out
def beach(n,at=(0,0),w=140,d=60,sl=.075,step=.6,y0=0.,mat=None,top=1.9):
    """white beach: the water line lies at y=y0 (world), dry sand towards -y"""
    f=lambda x,y:max(-3.4,min(top,(y0-y)*sl))+.16*B.fbm(x,y,.16,3,7)+.03*B.fbm(x,y,.9,2,3);o=B.terrain(f,at[0]-w/2,at[0]+w/2,at[1]-d/2,at[1]+d/2,step,mat or sand(),name='beach');return f
def seesaw():
    """plank on a log; root turns about y (the log lies along y). plank 4.4 m, z of the pivot .62"""
    S=Soup();S.part(B.tube((0,-.8,.34),(0,.8,.34),.34,n=20),0);S.obj('log',[wood()],True,.5);R=empty('plank',(0,0,.70));S=Soup();S.box(0,0,-.035,4.4,.44,.07,m=0);S.box(0,0,-.09,.34,.5,.06,m=1)
    for x in(-2.1,2.1):S.box(x,0,-.036,.12,.45,.073,m=1)
    S.obj('plk',[P_('seesaw','#f0a024',.5),P_('seesaw2','#c4321f',.5)],parent=R);return R
def rocker():
    """wooden rocking chair on curved runners, 1.05 m high, facing -y. Radius of the runners 1.1 m: turn the root about x, roll it by R*angle"""
    R=empty('rocker');M=[wood(),P_('cane','#d9b26a',.8)];S=Soup();rad=1.1;zc=rad
    for s in(-1,1):
        a=np.linspace(-.62,.72,18);p=[(s*.27,math.sin(t)*rad,zc-math.cos(t)*rad+.022) for t in a]
        for q,w in zip(p,p[1:]):S.beams([q],[w],.05,.045,0)
        S.beams([(s*.27,-.24,.05),(s*.27,.27,.06)],[(s*.27,-.24,.68),(s*.25,.40,1.18)],.045,.05,0,up=(0,1,0));S.beams([(s*.27,-.30,.68)],[(s*.27,.33,.70)],.07,.035,0);S.beams([(s*.27,-.24,.42)],[(s*.27,.30,.40)],.04,.05,0)
    S.box(0,.03,.405,.54,.56,.035,m=1);S.beams([(-.27,-.24,.42),(-.27,.28,.40),(-.25,.40,1.16),(-.26,.33,.80)],[(.27,-.24,.42),(.27,.28,.40),(.25,.40,1.16),(.26,.33,.80)],.045,.05,0);S.beams([(x,.300,.44) for x in np.linspace(-.2,.2,6)],[(x*.95,.398,1.15) for x in np.linspace(-.2,.2,6)],.035,.018,1,up=(0,1,0));S.obj('rock',M,parent=R);return R
def bus():
    """city bus, 12.2 m long, 2.55 m wide, front towards +x, wheels on z=0"""
    S=Soup();L=12.2;W=2.55;S.box(0,0,.35,L,W,1.15,m=0);S.box(0,0,1.5,L,W+.02,.14,m=1);S.box(0,0,1.64,L-.06,W-.14,1.0,m=2);S.box(0,0,2.64,L,W,.42,m=0);S.box(0,0,3.06,L-.3,W-.3,.12,m=1)
    for s in(-1,1):
        for i in range(10):S.box(-L/2+.1+i*(L-.2)/9,s*(W/2-.05),1.62,.16,.10,1.04,m=0)
        for x in(-3.4,3.7):S.part(B.tube((x,s*(W/2-.28),.5),(x,s*(W/2+.02),.5),.5,n=22),3);S.part(B.tube((x,s*(W/2),.5),(x,s*(W/2+.04),.5),.24,n=14),1)
        S.part(B.tube((L/2,s*.9,.85),(L/2+.04,s*.9,.85),.15,n=14),4)
    S.box(L/2-.02,0,1.55,.08,W-.3,1.15,m=2);return S.obj('bus',[P_('busred','#d8321f',.35),P_('busw','#fbf3dd',.4),P_('dglass','#26414f',.12),P_('tyre','#17181a',.9),P_('lampg','#fff0b8',.2,emit=2.5)])
def crane(h=17,reach=13,mats=None):
    """timber and iron derrick crane, hand worked. root 'R' at the foot, 'S' slews about z, hook point S-space (reach,0,h-1)"""
    R=empty('crane');S=Soup();S.box(0,0,0,3.4,3.4,.4,m=1);S.tube((0,0,.3),(0,0,h*.72),.26,.2,m=0);S.obj('crf',[P_('crred','#d8432a',.5),wood(),black()],parent=R);J=empty('slew',(0,0,0),R);S=Soup()
    S.laced((.4,0,1.2),(reach,0,h),.62,.55,1.1,flange=.2,bar=.07);S.tube((0,0,h*.72),(reach,0,h),.045,m=2);S.tube((-.1,0,1.4),(-2.2,0,h*.45),.06,m=2);S.tube((-2.2,0,h*.45),(0,0,h*.72),.05,m=2);S.box(-1.9,0,.7,1.5,1.9,1.6,m=1);S.part(B.tube((reach,-.12,h-.1),(reach,.12,h-.1),.36,n=18),2);S.tube((-1.0,-1.0,1.5),(-1.0,1.0,1.5),.26,m=2);S.obj('crj',[P_('crred','#d8432a',.5),wood(),black()],parent=J);return R,J,(reach,0,h-.45)
def hoist(top,obj,frames,sling=2.4,halfs=4.2,r=.035,offs=(0,0,0)):
    """ropes from a moving or fixed top point to an object that hangs under it. top(f)->V, frames=[(f, V position of the object's rail-top origin, yaw)]. Rebuilt per key with an empty that stretches"""
    e=empty('hst');S=Soup();S.tube((0,0,0),(0,0,1),r,n=7);w=S.obj('hw',P_('wire','#22282c',.6),parent=None);w.rotation_mode='QUATERNION';k=empty('hk');S=Soup();S.part(ring((0,0,0),.20,.055),0);S.beams([(0,0,-.1),(0,0,-.1)],[(-halfs,0,-sling),(halfs,0,-sling)],r*2,r*2,1);S.obj('sl',[black(),P_('wire','#22282c',.6)],parent=k);obj.rotation_mode='XYZ'
    for f,p,y in frames:
        p=V(p);obj.location=p;obj.rotation_euler=(0,0,y);obj.keyframe_insert('location',frame=f);obj.keyframe_insert('rotation_euler',frame=f);h=p+V((0,0,sling-.35))+V(offs);k.location=h;k.rotation_euler=(0,0,y);k.keyframe_insert('location',frame=f);k.keyframe_insert('rotation_euler',frame=f);t=V(top(f)) if callable(top) else V(top);d=t-h;w.location=h;w.scale=(1,1,d.length);w.rotation_quaternion=d.to_track_quat('Z','Y');w.keyframe_insert('location',frame=f);w.keyframe_insert('scale',frame=f);w.keyframe_insert('rotation_quaternion',frame=f)
    return w,k
def girder_only(rv=True,mat=None,name='girder'):
    """one bridge girder without track, 12.2 m, origin at its rail level like a span"""
    S=Soup();girders(S,rv=rv);return S.obj(name,mat or rust())
def newbridge(n=100,y=34,lift=((1,0),),rng=30,zd=13.):
    """the new bridge beside the old one: longer spans, and a 72.5 m truss that goes straight up between four towers"""
    M=[P_('nbsteel','#dfe8ea',.4,metal=.2),P_('nbconc','#e9e6dc',.8),P_('nbblue','#2f86b8',.4)];S=Soup();S.box(0,0,-2.2,18.2,.5,2.0,m=0)
    for s in(-1,1):S.box(0,s*1.2,-2.0,18.3,.4,1.8,m=0)
    S.box(0,0,-.2,18.3,5.4,.2,m=1);S.beams([(-9.15,s*2.6,z) for s in(-1,1) for z in(.6,1.1)],[(9.15,s*2.6,z) for s in(-1,1) for z in(.6,1.1)],.05,.06,0);S.beams([(x,s*2.6,0) for s in(-1,1) for x in np.arange(-8,9,2.6)],[(x,s*2.6,1.1) for s in(-1,1) for x in np.arange(-8,9,2.6)],.06,.06,0);sp=B._hide(S.obj('nbspan',M));S=Soup();stadium(S,0,0,[(1.1,3.2,-4),(1.1,3.2,zd-3.2),(1.3,3.6,zd-2.6),(1.3,3.6,zd-2.2)],1);pr=B._hide(S.obj('nbpier',M));C=B.col('newb');X0=40.5
    for s in(-1,1):
        for i in range(rng):
            for p,x in((sp,X0+9.15+i*18.3),(pr,X0+i*18.3+18.3)):o=bpy.data.objects.new('nb',p.data);o.location=(s*x,y,zd if p is sp else 0);C.objects.link(o)
    S=Soup()
    for s in(-1,1):
        stadium(S,s*38.8,y,[(3.4,6,-4),(3.4,6,zd-2.4)],1)
        for a in(-1,1):
            for b in(-1,1):S.beams([(s*(38.8+a*1.9),y+b*4.0,zd-2.4)],[(s*(38.8+a*1.5),y+b*3.8,zd+34)],.7,.7,2)
        for k in range(9):
            z=zd+4+k*3.5
            for b in(-1,1):S.beams([(s*37,y+b*3.95,z),(s*37,y+b*3.95,z)],[(s*40.6,y+b*3.95,z+(3.5 if k%2 else 0)),(s*40.6,y+b*3.95,z+(0 if k%2 else 3.5))],.25,.25,2)
            if k>1:S.beams([(s*37,y-4,z)],[(s*37,y+4,z)],.3,.3,2)
        S.box(s*38.8,y,zd+33.6,5.4,10,1.6,m=2);S.box(s*39.9,y,zd+8,1.5,7.0,5.5,m=1)
        for b in(-1,1):S.part(B.tube((s*37.2,y+b*3.2,zd+36),(s*37.2,y+b*3.8,zd+36),1.3,n=22),0)
    S.obj('nbtower',M);R=empty('nblift',(0,y,zd));S=Soup();L=36.0;k=12;xs=np.linspace(-L,L,k+1);H_=9.
    S.box(0,0,-.35,2*L,5.6,.3,m=1)
    for b in(-1,1):
        y_=b*3.0;S.beams([(-L,y_,-.4),(-L+6,y_,H_)],[(L,y_,-.4),(L-6,y_,H_)],.55,.7,0)
        for i in range(1,k):S.beams([(xs[i],y_,-.4)],[(xs[i],y_,H_)],.35,.35,0)
        S.beams([(-L,y_,-.4),(L,y_,-.4)],[(-L+6,y_,H_),(L-6,y_,H_)],.5,.5,0)
        for i in range(1,k-1):S.beams([(xs[i],y_,-.4 if i%2 else H_)],[(xs[i+1],y_,H_ if i%2 else -.4)],.3,.3,0)
    S.beams([(xs[i],-3,H_) for i in range(1,k)],[(xs[i],3,H_) for i in range(1,k)],.3,.4,0);S.obj('nbtruss',M,parent=R);key(R,'location',[(f,(0,y,zd+z)) for f,z in lift]);return R
def sunkgirder(loc,rz=0,tilt=(4,3),mat=None):
    """a lost girder lying on the sand"""
    o=girder_only(True,mat or B.ground('sunkiron',('#3e2a22','#7a3b26','#b07a4e'),1.4,.6,.03,fine=8),'sunk');o.location=loc;o.rotation_euler=(math.radians(tilt[0]),math.radians(tilt[1]),math.radians(rz));return o
def corals(pts,seed=5):
    r=random.Random(seed);pr=[]
    for k,c in enumerate(('#e2705a','#e8b04a','#b46aa0','#6fae7a')):
        S=Soup()
        for j in range(16):a=r.uniform(0,TAU);q=r.uniform(.05,.35);h=r.uniform(.25,.7);p=(math.cos(a)*q,math.sin(a)*q,0);e=(math.cos(a)*q*2,math.sin(a)*q*2,h);S.tube(p,e,.05,.03,n=7);S.ball(*e,.055,n=7,m=5)
        pr.append(B._hide(S.obj('coral%d'%k,P_('coral%d'%k,c,.8),True,None)))
    B.scatter(pr,pts,'corals',.6,1.4,seed)
def fish(n,centre,k=16,R=2.6,seed=4,col_=('#ffc62c','#2f7fd0')):
    """a small shoal that circles"""
    r=random.Random(seed);S=[]
    for c in col_:
        q=Soup();q.ball(0,0,0,.045,.15,.075,n=9,m=7);q.part(([(0,.13,0),(0,.23,.075),(0,.23,-.075)],[(0,1,2),(2,1,0)]));S.append(B._hide(q.obj('fish',P_('fish'+c[1:],c,.4),True,None)))
    for i in range(k):
        o=B.link(bpy.data.objects.new('fsh',S[i%len(S)].data));a0=r.uniform(0,TAU);q=R*r.uniform(.6,1.15);dz=r.uniform(-.5,.6);w=r.uniform(.5,.8);s=r.uniform(.9,1.6);o.scale=(s,)*3
        for f in range(1,n+3,3):a=a0+w*f/24;o.location=(centre[0]+math.cos(a)*q,centre[1]+math.sin(a)*q*.7,centre[2]+dz+.1*math.sin(f*.1+i));o.rotation_euler=(0,0,a+math.pi+.25*math.sin(f*.8+i));o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
def bubbles(src,n,every=3,seed=2,s=.03,rise=1.1,top=0.,life=60):
    """src(f)->world point"""
    r=random.Random(seed);m=P_('bub','#eafffb',.05,emit=.5);m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.6;blended(m);me=B._hide(B.mesh('bub',*B.ball(0,0,0,1,n=9,m=7),m,True)).data
    for f in range(-20,n,every):
        for j in range(2):
            o=B.link(bpy.data.objects.new('bb',me));p=V(src(max(1,f)))+V((r.uniform(-.05,.05),r.uniform(-.05,.05),0));q=s*r.uniform(.5,1.5);o.visible_shadow=False;o.scale=(0,0,0);o.keyframe_insert('scale',frame=f-1)
            for k in range(6):t=k*life/5/24;o.location=p+V((.10*math.sin(k*2+j+f),.08*math.cos(k*1.7+f),rise*t));o.scale=(q*(1+.12*k),)*3 if o.location.z<top else (0,0,0);o.keyframe_insert('location',frame=f+int(k*life/5));o.keyframe_insert('scale',frame=f+int(k*life/5))
def undersea(n,elev=66,az=150,strength=4.2,col_='#1a9aa0',deep='#0b5a68',top='#8ff0e0',dist=13.,surf=0.,dark=1.):
    """light under water; call mood(dist, col_) at the end of the shot. Adds the bright moving surface seen from below"""
    o=B.day(elev,az,strength*.72,fill=.6);o.data.color=(.62,1,.90);_skyb(.6*dark,.8);_ramp((0,col_),(.12,col_),(.5,top),(.9,'#d8fff4'))
    for q in bpy.context.scene.world.node_tree.nodes:
        if q.type=='MAP_RANGE' and abs(q.inputs[1].default_value-.52)<.01:q.inputs[4].default_value=0
        if q.type=='MIX' and not q.inputs[6].links and tuple(round(x,2) for x in q.inputs[6].default_value)[:3]==(.66,.72,.82):q.inputs[6].default_value=(.28,.66,.66,1)
    m,nt,b=B._nt('undersurf');L=nt.links.new;g=B._n(nt,'ShaderNodeNewGeometry');t=B._n(nt,'ShaderNodeTexNoise',noise_dimensions='4D');t.inputs['Scale'].default_value=1.7;t.inputs['Detail'].default_value=3;L(g.outputs['Position'],t.inputs['Vector']);nkey(t.inputs['W'],[(1,0),(n,1.2*n/24)]);r=B._n(nt,'ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.47;e[0].color=B.rgb('#25a9a8');e[1].position=.66;e[1].color=B.rgb('#d6fff0');L(t.outputs[0],r.inputs[0]);em=B._n(nt,'ShaderNodeEmission');L(r.outputs[0],em.inputs[0]);em.inputs[1].default_value=1.1*dark;out=next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL');L(em.outputs[0],out.inputs[0]);p=B.mesh('undersurf',[(-90,-90,surf),(90,-90,surf),(90,90,surf),(-90,90,surf)],[(3,2,1,0)],m);p.visible_shadow=False;return o
def shafts_light(n,at=(0,0),k=7,R=5,top=0.,bot=BED,seed=3):
    """soft slanting beams of sunlight under water"""
    m=P_('beam','#d8fff2',1.,emit=.55);b=m.node_tree.nodes['Principled BSDF'];nt=m.node_tree
    if not m.get('noair'):
        a=B._n(nt,'ShaderNodeAttribute',attribute_name='fade');q=B._n(nt,'ShaderNodeMath',operation='MULTIPLY');nt.links.new(a.outputs['Fac'],q.inputs[0]);q.inputs[1].default_value=.13;nt.links.new(q.outputs[0],b.inputs['Alpha']);blended(m);m['noair']=1
    r=random.Random(seed)
    for i in range(k):
        x,y=at[0]+r.uniform(-R,R),at[1]+r.uniform(-R*.6,R);w=r.uniform(.25,.7);d=(-1.1,.5);v=[(x-w*.5,y,top),(x+w*.5,y,top),(x+d[0]+w*1.4,y+d[1],bot),(x+d[0]-w*1.2,y+d[1],bot),(x,y,top),(x+d[0]+.1,y+d[1],bot)];o=B.mesh('beam',v,[(0,4,5,3),(4,1,2,5)],m);at_=o.data.attributes.new('fade','FLOAT','POINT');at_.data.foreach_set('value',[0,0,0,0,1,.35]);o.visible_shadow=False
        for f in range(1,n+8,8):o.location.x=.25*math.sin(f*.05+i);o.scale=(1,1,1);o.keyframe_insert('location',frame=f)
# =====================================================================  people at this work (built on people.py, which stays untouched)
def near_(P,loc,yaw):
    """turns a point of the parent's space into the space of a person who stands at loc: use with work(local=True) on anything that moves"""
    M=Matrix.Rotation(-math.radians(yaw),3,'Z');return lambda v:M@(V(v)-V(loc))/P.h
def work(P,f0,f1,R=None,L=None,thumb='up',look=None,strain=0.,local=False,step=.16,M=None,idle=.35,fing=None,crouch=1.,back=0.):
    """hands follow world points R(f), L(f): the body leans, bends its knees and keeps its feet planted.
    thumb: 'up' (vertical pole), 'in' (level bar across the body), or a pair of vectors (right, left)"""
    bpy.context.view_layer.update();inv=ID if local else P.arm.matrix_world.inverted();lk=(V(look) if local else H._loc(P,look,f0)) if look is not None and not callable(look) else None;q=lambda g,f:None if g is None else (V(g(f)) if local else inv@V(g(f)));pf=min((f for f in(f0,f1)),default=1);mid=[]
    for f in range(f0,f1+1,max(1,(f1-f0)//12)):mid+=[x for x in(q(R,f),q(L,f)) if x is not None]
    avg=sum(mid,V())/max(1,len(mid));tw=max(-26,min(26,math.degrees(math.atan2(avg.x,-avg.y))*.5)) if avg.y<-.05 else 0
    def fn(p,i,n):
        f=i+f0;a,b=q(R,f),q(L,f);pts=[x for x in(a,b) if x is not None];m=sum(pts,V())/len(pts);fw=max(0,-m.y);low=max(0,1.02-m.z);d=min(.42,low*.52)*crouch;ln=min(62,low*62+max(0,fw-.42)*62+4*strain)-back;hi=max(0,m.z-1.45);ln-=hi*12;p.loc=p.J['hips']+V((0,.0045*max(0,ln)+.02,-d-.02-.03*strain));p.set('hips',Rx(ln*.40),Rz(tw*.3));p.set('spine',Rx(ln*.34),Rz(tw*.35));p.set('chest',Rx(ln*.26),Rz(tw*.35));p.leg('L',V((.13,-step,p.J['footL'].z)),Rz(10),V((.18,-1,0)));p.leg('R',V((-.14,step,p.J['footR'].z)),Rz(-20),V((-.3,-1,0)))
        for S,t,x in(('R',a,-1),('L',b,1)):
            if t is None:continue
            th,fi={'up':((0,-.1,1),(x*-.35,-.95,0)),'in':((-x,0,.05),(0,-.8,-.6))}.get(thumb) if isinstance(thumb,str) else ((thumb[0],(x*-.2,-1,0)) if S=='R' else (thumb[1],(x*-.2,-1,0)));fi=fing or fi;reach(p,S,t,th,fi,V((x*.75,.45,-.6)),.92)
        t=lk if lk is not None else ((V(look(f)) if local else H._loc(P,look(f))) if callable(look) else m+V((0,-.2,.1)));p.look(t,.8);p.face(0,0,0,jaw=(3+2*math.sin(i*.4))*strain,brow=-3*strain)
    return act(P,f0,f1,fn,idle=idle)
def pointdown(P,f0,f1,target,at=8,S=None,lean=26):
    """bends over the side of the boat and points at something in the water"""
    t=H._loc(P,target,f0);S=S or('L' if t.x>0 else 'R');x=1 if S=='L' else -1
    def fn(p,i,n):
        k=H.BACK(min(1,max(0,(i-at)/12)));b=.5+.5*math.sin(i*.3);ln=lean*k;p.loc=p.J['hips']+V((0,.10*k,-.09*k));p.set('hips',Rx(ln*.4));p.set('spine',Rx(ln*.35),Rz(8*x*k));p.set('chest',Rx(ln*.25),Rz(8*x*k));p.feet(.03);sh=p.g('uparm'+S)[1];d=(t-sh).normalized();g=sh+d*(.50+.035*b*k);h=V((x*.28,-.12,.95));reach(p,S,h.lerp(g,max(0,k)),V((-x*.3,0,1)),V((0,-1,-.1)).lerp(d,max(0,min(1,k))),V((x*.6,.3,-.7)),.2,False);p.curl(S,.25+.6*max(0,k),idx=.25*(1-k)+.02,thumb=.5);o='R' if S=='L' else 'L';reach(p,o,V((-x*.27,-.10,.86)),(x*.2,-.3,1),(0,-1,-.4),V((-x*.7,.5,-.4)),.35);p.look(t+V((0,0,.2)),.8);p.face(0,0,0,jaw=(6+5*math.sin(i*.55))*k,brow=6*k)
    return act(P,f0,f1,fn,idle=.5)
def swim(P,f0,f1,root,R=None,L=None,look=None,kick=.42):
    """a diver. root(f)->world Matrix of the person (head along +z of it, face along -y); hands R(f),L(f) are world points or None (then they stroke)"""
    P.root.rotation_mode='QUATERNION'
    for f in range(f0,f1+1):M=root(f);P.root.location=M.to_translation();P.root.rotation_quaternion=M.to_quaternion();P.root.keyframe_insert('location',frame=f);P.root.keyframe_insert('rotation_quaternion',frame=f)
    sc=Matrix.Scale(P.h,4)
    def fn(p,i,n):
        f=i+f0;inv=(root(f)@sc).inverted();p.loc=p.J['hips'].copy();p.set('hips',Rx(4));p.set('spine',Rx(-5+3*math.sin(i*.25)));p.set('chest',Rx(-4))
        for S,x in H.SD:a=math.sin(i*kick+(0 if x>0 else math.pi));p.leg(S,V((x*.10,.10-.20*a,p.J['foot'+S].z+.05+.03*abs(a))),Rx(48-14*a),V((x*.1,-1,0)))
        for S,g,x in(('R',R,-1),('L',L,1)):
            t=inv@V(g(f)) if g else None
            if t is None:a=math.sin(i*.2+1);t=V((x*(.34+.16*a),-.30-.10*math.cos(i*.2),1.25+.25*a));reach(p,S,t,(0,-.4,1),(x*.3,-.4,.8),V((x,.2,-.2)),.15,False)
            else:reach(p,S,t,(-x*.5,-.3,.8),(-x*.3,-1,.2),V((x*.45,.9,.1)),.9)
        if look is not None:p.look(inv@V(look(f) if callable(look) else look),.9)
        p.face(0,0,0,jaw=0,brow=-2)
    return act(P,f0,f1,fn,idle=0.)
def lookmat(p,head,face):
    """world matrix of a person at p: body axis along `head`, chest and face towards `face`"""
    z=V(head).normalized();y=-V(face);y=(y-z*y.dot(z)).normalized();x=y.cross(z);return Matrix.Translation(V(p))@Matrix((x,y,z)).transposed().to_4x4()
def nobag(P):
    """takes the rucksack off a visitor made with bag='#ff00ff'"""
    me=P.body.data;a=me.attributes['Col'];c=np.empty(len(a.data)*4,np.float32);a.data.foreach_get('color',c);c=c.reshape(-1,4);bad=(c[:,0]>2.5*c[:,1]+.04)&(c[:,2]>2.5*c[:,1]+.04)&(abs(c[:,0]-c[:,2])<.12*c[:,0]+.02)
    import bmesh
    bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.nonzero(bad)[0]],context='VERTS');bm.to_mesh(me);bm.free();return P
def helmet(P,colr='#ffd21c'):
    p=[H._lathe([(.158,-.012),(.128,.0),(.126,.05),(.105,.10),(.060,.132),(.004,.142)],22,H.WOOD,colr,c=(0,.004,0),sq=(1,1.12))];o=H._tool(P,'helmet','head',Matrix.Translation(V((0,.004,P.top-.088))-P.s.J['head']),p);P.tools.pop('helmet');return P
def cutter(seed,**k):
    """a worker of today: orange shirt, yellow helmet"""
    return helmet(nobag(H.person('visitor_man',seed,shirt='#f0741a',shirt2='#f6e04a',stripe=True,jeans='#33414f',bag='#ff00ff',beard=None,**k)))
def engineer(seed=21,**k):
    """a young railway engineer of 1964: plain white shirt, khaki trousers. An ordinary face, no likeness of anybody"""
    P=H.person('visitor_man',seed,shirt='#f4f1e6',shirt2='#e4dfd0',stripe=False,jeans='#a98d5a',shoes='#4a2f1e',bag='#ff00ff',beard=None,moustache='thin',stubble=.05,build=.94,skin='#8f5a3b',**k);return nobag(P)
def scroll(P,S='L'):
    """rolled drawings in one hand"""
    p=[H._lathe([(.030,-.30),(.032,-.29),(.032,.36),(.030,.37),(.018,.37)],16,H.WOOD,'#fff8e4'),H._lathe([(.034,.10),(.034,.13)],16,H.WOOD,'#d8402a')];return H._tool(P,'scroll','hand'+S,H._gripM(P,S),p)
def diver(seed=31,**k):return H.person('worker',seed,turban=None,sash=('#c4321f','#f0a51e','#1f7fb0')[seed%3],dhoti='#efe7d6',border=None,shawl=None,hem=.41,beard=None,**k)
def fisher(seed=41,**k):return H.person('worker',seed,turban=('#f2efe2','#e8432a','#ffc21f','#1f8f8a')[seed%4],dhoti=('#2f6fb4','#c4452c','#2f8f6a','#efe7d6')[(seed//2)%4],sash='#f0e6cc',border='#f0e6cc',shawl=None,**k)
def on(P,loc,rz=0,parent=None):
    P.root.location=loc;P.root.rotation_euler=(0,0,math.radians(rz))
    if parent:P.root.parent=parent
    bpy.context.view_layer.update();return P

def shoulder(P,f0,f1,path,S='R',z=1.47):
    """walk with a beam on one shoulder, that hand on the beam. The beam lies z*P.h above the ground, .19 m to that side"""
    ps,ro,st=H._gait(P,f0,f1,path,load=1.);x=1 if S=='L' else -1;out=[]
    for p,k in ps:Q=p.handq(S,V((-x*.2,-1,.2)),V((-x*.9,-.1,.5)));p.arm(S,p.gripwr(S,V((x*.21,-.17,z+.05)),Q),Q,V((x*.9,-.1,-.6)));p.curl(S,.55,thumb=.3);p.face(0,0,0,jaw=2,brow=-2);out.append(p)
    H._show(P,f0,());H._apply(P,f0,out);H._roots(P,f0,ro);return P
def seated(P,f0,f1,seat,hands=None,arms=0.):
    """sitting pose for chairs, wagons, planks: seat height in the parent's space. arms 0..1 = both arms thrown up"""
    z=seat/P.h
    def fn(p,i,n):
        b=math.sin(i*.16+P.seed);p.loc=V((0,.16,z+.118));p.set('hips',Rx(4));p.set('spine',Rx(5+b));p.set('chest',Rx(4))
        for S,x in H.SD:a=p.J['foot'+S];p.leg(S,V((x*.13,-.29,max(a.z,a.z+z-.44))),Rz(8*x),V((x*.14,-1,.3)))
        for S,x in H.SD:
            if arms:reach(p,S,V((x*(.36+.05*b),-.18,1.02+z-.32+arms*(.62+.06*math.sin(i*.45+x)))),(-x*.5,0,1),(x*.2,-.2,1),V((x,.2,-.4)),.15,False)
            else:k=p.g('thigh'+S)[1].lerp(p.g('shin'+S)[1],.66);reach(p,S,k+V((x*.03,.05,.10)),(-x*.85,-.35,.1),(-x*.1,-.95,-.25),V((x*.85,.6,-.3)),.3,False)
        p.face(0,0,0,jaw=5+4*math.sin(i*.4) if arms else 2,brow=4)
    return act(P,f0,f1,fn,idle=.2)
def gulls(n,centre,k=7,R=14,seed=3,s=1.):
    """white sea birds that circle and flap"""
    r=random.Random(seed);m=[P_('gull','#fbfaf4',.7),P_('gullt','#5c666b',.7)];b=Soup();b.ball(0,0,0,.09,.30,.09,n=9,m=7);w=[]
    bm=B._hide(b.obj('gb',m,True,None))
    for x in(-1,1):q=Soup();q.part(([(0,-.10,0),(x*.42,-.16,.05),(x*.42,.08,.05),(0,.12,0)],[(0,1,2,3)]),0);q.part(([(x*.42,-.16,.05),(x*.92,.06,.0),(x*.42,.08,.05)],[(0,1,2)]),1);w.append(B._hide(q.obj('gw',m)))
    for i in range(k):
        e=empty('gull');a0=r.uniform(0,TAU);q=R*r.uniform(.5,1.2);z=r.uniform(-.25,.25)*R;v=r.uniform(.35,.55)*(1 if i%2 else -1);sc=s*r.uniform(.9,1.2);e.scale=(sc,)*3;o=B.link(bpy.data.objects.new('b',bm.data));o.parent=e;W=[]
        for x in(0,1):o=B.link(bpy.data.objects.new('w',w[x].data));o.parent=e;W.append(o)
        ph=r.uniform(0,6)
        for f in range(1,n+3,2):
            a=a0+v*f/24;e.location=(centre[0]+math.cos(a)*q,centre[1]+math.sin(a)*q*.7,centre[2]+z+.6*math.sin(f*.06+ph));e.rotation_euler=(0,.35*(1 if v<0 else -1),a+(math.pi if v>0 else 0));e.keyframe_insert('location',frame=f);e.keyframe_insert('rotation_euler',frame=f);g=.55*math.sin(f*.62+ph)*(.5+.5*math.sin(f*.07+ph))
            W[0].rotation_euler=(0,g,0);W[1].rotation_euler=(0,-g,0);[x.keyframe_insert('rotation_euler',frame=f) for x in W]
def landing(x0=74.,red=False,w=70,far=420):
    """flat shore at rail level where the bridge ends (x>x0), with white (or red) sand. returns the height function"""
    def h(x,y):
        d=x-x0-5*math.sin(y*.09)-2*math.sin(y*.31);k=max(0,min(1,d/16)) if abs(y)>4.5 else max(0,min(1,(x-x0)/3));return -3.4+(ZR-.36+3.4)*k*k*(3-2*k)+(0 if abs(y)<3.2 else .14*B.fbm(x,y,.12,3,5))
    B.terrain(h,x0-6,x0+far,-w,w,1.5,B.ground('redsoil',('#8a4a2a','#b96f40','#dba26c'),.3,.6,.06) if red else sand(),name='landing');return h
def longtrack(x0,x1,z=ZR):
    S=Soup();track(S,x0,x1,False,0,1);o=S.obj('ltrack',[wood(),rail()]);o.location.z=z;return o
def flatcar(t,x,mat=None):
    """bogie flat wagon with two new bridge girders side by side"""
    L=12.8;c=x-L/2-.3;S=Soup();S.box(c,0,.72,L,2.1,.22,m=1);S.obj('flat',[rust(),black()],parent=t.R)
    g=girder_only(True,mat or P_('newred','#d6402a',.45),'load');g.parent=t.R;g.location=(c,0,.94+1.40)
    S=Soup()
    for q in(-4.5,0,4.5):S.beams([(c+q,-1.0,.95)],[(c+q,1.0,.95)],.2,.02,0);S.tube((c+q,-1.0,.95),(c+q,-.95,2.1),.03,m=1);S.tube((c+q,-.95,2.1),(c+q,.95,2.1),.03,m=1);S.tube((c+q,1.0,.95),(c+q,.95,2.1),.03,m=1)
    S.obj('chain',[wood(),black()],parent=t.R);t.wheels((c-4.8,c-3.5,c+3.5,c+4.8),.40);return L+.6
def sheets(n,p0,p1,k=6,gone=(),floor=None,size=(.46,.60),seed=2):
    """k blank calendar leaves pegged on a line between two poles, moving in the wind. gone=[(index, frame),...] fly away"""
    r=random.Random(seed);a,b=V(p0),V(p1);d=(b-a);u=d.normalized();S=Soup()
    for q in(a,b):S.tube(q+V((0,0,-1.9 if floor is None else floor-q.z)),q+V((0,0,.12)),.035,m=0)
    S.tube(a,b,.010,m=1,n=6);S.obj('line',[wood(),rope_m()]);nx,nz=5,8;out=[]
    for i in range(k):
        c=a+d*((i+.5)/k);v=[];f=[];w,h=size
        for j in range(nz+1):
            for q in range(nx+1):v.append((-w/2+w*q/nx,0,-h*j/nz))
        for j in range(nz):
            for q in range(nx):g=j*(nx+1)+q;f.append((g,g+1,g+nx+2,g+nx+1))
        o=B.mesh('leaf',v,f,P_('paper','#fffbee',.8),True);o.data.materials.append(P_('paperred','#d8402a',.7))
        for p in o.data.polygons:p.material_index=1 if p.index<nx*1 else 0
        o.shape_key_add(name='Basis');R=math.atan2(u.y,u.x);o.location=c;o.rotation_euler=(0,0,R);ks=[]
        for m in range(2):
            K=o.shape_key_add(name='w%d'%m)
            for j,e in enumerate(v):t=-e[2]/h;K.data[j].co=(e[0],.17*t*math.sin(t*3.2+m*1.57+e[0]*3),e[2]*(1-.05*t))
            ks.append(K)
        g=dict(gone).get(i,10**6)
        for fr_ in range(1,n+3,2):
            ph=fr_*.42+i*.9;ks[0].value=.55+.45*math.sin(ph);ks[1].value=.5+.5*math.cos(ph);[K.keyframe_insert('value',frame=fr_) for K in ks]
            if fr_<=g:o.rotation_euler=(.25+.22*math.sin(ph*.8),0,R);o.location=c
            else:t=(fr_-g)/24;o.location=c+V((3.4*t+.5*math.sin(t*6),2.2*t,1.1*t*t+.5*math.sin(t*7)));o.rotation_euler=(.25+4*t,3*t,R+2.5*t)
            o.keyframe_insert('location',frame=fr_);o.keyframe_insert('rotation_euler',frame=fr_)
        out.append(o)
    return out
def hook(big=1.):
    """iron hook with an eye; the inside of the bend is at the origin, the shank goes up"""
    S=Soup();r=.11*big;p=[(0,0,.42*big),(0,0,.16*big)]+[(r*math.sin(a)-r*0,0,-r*math.cos(a)) for a in np.linspace(-math.pi*.62,math.pi*.60,13)]
    p=[(0,0,.46*big),(-.02*big,0,.26*big)]+p[2:]
    for i,(a,b) in enumerate(zip(p,p[1:])):S.tube(a,b,.030*big,.030*big if i<len(p)-3 else .018*big,n=10)
    for a in p[1:-1]:S.ball(*a,.030*big,n=10,m=6)
    S.part(ring((0,0,.52*big),.065*big,.020*big));return S.obj('hook',P_('hookm','#e0a02c',.35,metal=.55),True,.7)
def stretch(o,frames):
    """keys a unit rope (made along z, length 1) between two points: frames=[(f,a,b)]"""
    o.rotation_mode='QUATERNION'
    for f,a,b in frames:d=V(b)-V(a);o.location=a;o.scale=(1,1,max(.01,d.length));o.rotation_quaternion=d.to_track_quat('Z','Y');[o.keyframe_insert(q,frame=f) for q in('location','scale','rotation_quaternion')]
def line(r=.03,mat=None):S=Soup();S.tube((0,0,0),(0,0,1),r,n=8);return S.obj('line',mat or rope_m())
def ramp(p0,p1,half=.78):
    """two steel rails with cross ties, a slope from p0 up to p1"""
    S=Soup();a,b=V(p0),V(p1);d=(b-a).normalized();s_=d.cross(V((0,0,1))).normalized()
    for q in(-1,1):S.beams([tuple(a+s_*q*half)],[tuple(b+s_*q*half)],.14,.20,0)
    n=int((b-a).length/1.1)
    for i in range(n):c=a.lerp(b,(i+.5)/n)-V((0,0,.14));S.tube(c-s_*(half+.35),c+s_*(half+.35),.07,m=1)
    return S.obj('ramp',[rail(),wood()])
def clipx(mats,frames):
    """shows only what is farther than v from the middle of the opening: the leaves grow towards each other"""
    for m in mats:
        nt=m.node_tree;b=nt.nodes['Principled BSDF'];L=nt.links.new;g=B._n(nt,'ShaderNodeNewGeometry');s=B._n(nt,'ShaderNodeSeparateXYZ');L(g.outputs['Position'],s.inputs[0]);a=B._n(nt,'ShaderNodeMath',operation='ABSOLUTE');L(s.outputs[0],a.inputs[0]);q=B._n(nt,'ShaderNodeMath',operation='GREATER_THAN');L(a.outputs[0],q.inputs[0]);nkey(q.inputs[1],frames);L(q.outputs[0],b.inputs['Alpha'])
def lookdown(P,f0,f1):
    """leans over the edge and looks at the damage below, one hand out"""
    def fn(p,i,n):
        k=H.S01(i/10);s=math.sin(i*.12);p.loc=p.J['hips']+V((0,.05*k,-.05*k));p.set('hips',Rx(8*k));p.add('spine',Rx(8*k));p.add('chest',Rx(6*k),Rz(5*s));p.set('neck',Rx(9*k),Rz(6*s));p.set('head',Rx(11*k),Rz(9*s));p.face(0,0,0,jaw=5*k,brow=6*k);p.feet(.02)
        reach(p,'L',V((.30,-.05,.95)).lerp(V((.34+.05*s,-.46,1.10)),k),(0,0,1),(.2,-1,-.3),V((.8,.6,-.4)),.15,False);reach(p,'R',V((-.30,-.05,.95)).lerp(V((-.22,-.16,1.00)),k),(0,0,1),(-.2,-.9,0),V((-.8,.6,-.4)),.3,False)
    return act(P,f0,f1,fn)
