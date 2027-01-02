"""Ellora hill, cut in stages. hill(): land + pit walls + trench floor + central rock. Two dials, both animatable:
   P['floor'] trench floor height and P['block'] top of the central rock, in metres: set_levels(P, floor, block, frame=None)"""
import sys,os,math,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lib as B,bpy
from lib import V
S=lambda x,a,b:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))))
X0,Y0,Y1=23.0,-16.0,82.0            # pit
BX,BY0,BY1=16.0,7.0,65.0           # central rock left standing
LV=[40,30,26,22,18,14,10,6,3,0]    # absolute shape-key steps
def h(x,y):
    n=B.fbm(x,y,.018,5,3);f=B.fbm(x,y,.11,4,9)
    up=S(y,-14,2)*16+S(y,-2,46)*18.5+S(y,80,230)*16
    side=1-.35*S(abs(x),60,190)
    z=up*side+n*(1.2+5*S(y,-10,30))+f*(.25+.7*S(y,-16,0))
    if y>-14:z+=max(0,B.fbm(x,y*.4,.05,3,21))*4*S(y,-14,-2)
    return z*S(y,-40,-14) if y<-14 else z
def pit(x,y):return abs(x)<X0 and Y0<y<Y1
def _keys(o,fn):
    """absolute shape keys: eval_time 0,10,20.. moves through LV"""
    me=o.data;co=[v.co.copy() for v in me.vertices];o.shape_key_add(name='Basis')
    for i,L in enumerate(LV[1:]):
        k=o.shape_key_add(name='L%d'%L);k.data.foreach_set('co',[c for p in co for c in fn(p,L)])
    K=me.shape_keys;K.use_relative=False
    for k in K.key_blocks:k.interpolation='KEY_LINEAR'
    return K
def _time(L):
    for i in range(len(LV)-1):
        if L>=LV[i+1]:return 100*0+ (i+(LV[i]-L)/(LV[i]-LV[i+1]))*10
    return (len(LV)-1)*10
def cutmat():
    """grass while untouched, fresh cut basalt as soon as the surface has been lowered"""
    if 'cuthill' in B._M:return B._M['cuthill']
    m=B.ground('cuthill',B.CUT,.7,.7,.12,streak=.35);nt=m.node_tree;L=nt.links.new;b=nt.nodes['Principled BSDF'];old=b.inputs['Base Color'].links[0].from_socket
    g=B.hill().node_tree;a=B._n(nt,'ShaderNodeAttribute',attribute_name='orig');ge=B._n(nt,'ShaderNodeNewGeometry');sp=B._n(nt,'ShaderNodeSeparateXYZ');L(ge.outputs['Position'],sp.inputs[0]);d=B._n(nt,'ShaderNodeMath',operation='SUBTRACT');L(a.outputs['Fac'],d.inputs[0]);L(sp.outputs[2],d.inputs[1]);mr=B._n(nt,'ShaderNodeMapRange');mr.inputs[1].default_value=.15;mr.inputs[2].default_value=.7;L(d.outputs[0],mr.inputs[0])
    t=B._n(nt,'ShaderNodeTexNoise');t.inputs['Scale'].default_value=.13;t.inputs['Detail'].default_value=13;t.inputs['Roughness'].default_value=.68;L(ge.outputs['Position'],t.inputs['Vector']);r=B._n(nt,'ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.36;e[0].color=B.rgb(B.GRASS[0]);e[1].position=.66;e[1].color=B.rgb(B.GRASS[2]);q=e.new(.5);q.color=B.rgb(B.GRASS[1]);L(t.outputs[0],r.inputs[0])
    mx=B._n(nt,'ShaderNodeMix',data_type='RGBA');L(mr.outputs[0],mx.inputs[0]);L(r.outputs[0],mx.inputs[6]);L(old,mx.inputs[7]);L(mx.outputs[2],b.inputs['Base Color']);return m
def _orig(o,vals):
    a=o.data.attributes.new('orig','FLOAT','POINT');a.data.foreach_set('value',vals)
def rough(x,y,L):
    """broken, stepped cutting surface"""
    return B.fbm(x,y,.16,4,5)*1.1+math.floor((B.fbm(x,y,.07,2,31)+1)*3)*.55-.9
def hill(detail=1.0,tree=1.0,far=True,rimmed=True,near=None):
    P={};st=1.0/detail
    P['land']=B.terrain(h,-150,150,-90,190,st*1.0,B.hill(),pit)
    if far:
        def hf(x,y):
            r=math.hypot(x,y-40);return S(r,230,520)*(38+46*(B.fbm(x,y,.006,5,50)+.5))+min(h(max(-150,min(150,x)),max(-90,min(190,y))),30)*(1-S(r,150,300))-1.2
        P['far']=B.terrain(hf,-900,900,-700,1100,18,B.hill(),lambda x,y:abs(x)<140 and -80<y<180,'far')
    # pit walls, a little rough, with vertical chisel ribs
    pts=[];n=2.2*detail
    def edge(a,b):
        k=max(2,int(math.dist(a,b)*n))
        for i in range(k):u=i/k;pts.append((a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u))
    edge((-X0,Y0),(-X0,Y1));edge((-X0,Y1),(X0,Y1));edge((X0,Y1),(X0,Y0));pts.append((X0,Y0));m=int(30*detail);vs=[];cx,cy=0,(Y0+Y1)/2
    for x,y in pts:
        top=h(x,y)-.02
        for j in range(m+1):
            z=top*j/m;d=B.fbm(x+y*.3,z*1.4,.13,4,12)*.9+math.sin((x+y)*5.2)*.035;nx=0 if abs(x)<X0-.01 and y>Y1-.5 else (1 if x>0 else -1);ny=1 if y>Y1-.5 and abs(x)<X0-.01 else 0;out=0;d*=1-(z/top)**5
            vs.append((x+nx*(max(0,d)+out),y+ny*(max(0,d)+out),z))
    fs=[(i*(m+1)+j,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1,i*(m+1)+j+1) for i in range(len(pts)-1) for j in range(m)];P['wall']=B.mesh('wall',vs,fs,B.rock(),True)
    # trench floor over the whole pit
    s=.8/detail;nx=int(2*X0/s)+1;ny=int((Y1-Y0)/s)+1;E=1.3;g=[(-X0-E+i*2*(X0+E)/(nx-1),Y0+j*(Y1+E-Y0)/(ny-1)) for j in range(ny) for i in range(nx)];H=[h(x,y)-(.1 if abs(x)>X0+.05 or y>Y1+.05 else 0) for x,y in g];fq=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)]
    o=B.mesh('floor',[(x,y,z) for (x,y),z in zip(g,H)],fq,cutmat(),True);_orig(o,H);R=[rough(x,y,0) for x,y in g];q={(round(p[0],3),round(p[1],3)):r for p,r in zip(g,R)}
    P['fk']=_keys(o,lambda p,L:(p.x,p.y,min(p.z,max(0,L+q[(round(p.x,3),round(p.y,3))]*(.12 if L<=0 else .8)))));P['floor']=o
    # central rock: rough top and sides in one skin
    s=.7/detail;nx=int(2*BX/s)+1;ny=int((BY1-BY0)/s)+1;g=[(-BX+i*2*BX/(nx-1),BY0+j*(BY1-BY0)/(ny-1)) for j in range(ny) for i in range(nx)];H=[h(x,y) for x,y in g];vs=[(x,y,z) for (x,y),z in zip(g,H)];fs=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)]
    rim=[i for i in range(nx)]+[j*nx+nx-1 for j in range(1,ny)]+[(ny-1)*nx+i for i in range(nx-2,-1,-1)]+[j*nx for j in range(ny-2,0,-1)];m=int(22*detail);base=len(vs);orig=H[:];meta=[None]*len(vs)
    for a in rim:
        x,y,z=vs[a]
        for j in range(1,m+1):
            u=1-j/m;zz=z*u;d=max(0,B.fbm(x*1.3+y,zz*1.3,.15,4,40))*.8;ox=(1 if x>BX-.01 else -1 if x<-BX+.01 else 0);oy=(1 if y>BY1-.01 else -1 if y<BY0+.01 else 0);vs.append((x+ox*d,y+oy*d,zz));orig.append(z);meta.append((a,u))
    N=len(rim)
    for k in range(N):
        k2=(k+1)%N;A=[rim[k]]+[base+k*m+j for j in range(m)];C=[rim[k2]]+[base+k2*m+j for j in range(m)]
        for j in range(m):fs.append((A[j],A[j+1],C[j+1],C[j]))
    o=B.mesh('block',vs,fs,cutmat(),True);_orig(o,orig);me=o.data;co=[v.co.copy() for v in me.vertices];o.shape_key_add(name='Basis');R=[rough(x+7,y-3,0) for x,y in g]
    for L in LV[1:]:
        T=[min(co[i].z,max(-.6,L+R[i]*(.9 if L>0 else 0))) for i in range(len(g))]
        out=[]
        for i,p in enumerate(co):
            if i<len(g):out+=[p.x,p.y,T[i]]
            else:a,u=meta[i];out+=[p.x,p.y,T[a]*u if T[a]>0 else -.6]
        k=o.shape_key_add(name='L%d'%L);k.data.foreach_set('co',out)
    me.shape_keys.use_relative=False
    for k in me.shape_keys.key_blocks:k.interpolation='KEY_LINEAR'
    P['bk']=me.shape_keys;P['block']=o
    if tree:
        r=random.Random(4);T=B.trees(5);pt=[]
        while len(pt)<int(620*tree):
            x,y=r.uniform(-148,148),r.uniform(-60,186)
            if abs(x)<X0+3 and Y0-26<y<Y1+3:continue
            if B.fbm(x,y,.03,3,70)<-.02+(.25 if y<-14 else 0):continue
            pt.append((x,y,h(x,y)-.15))
        B.scatter(T,pt,'trees',.55,1.25);sh=[(r.uniform(-120,120),r.uniform(-50,150)) for _ in range(int(900*tree))];B.scatter(T,[(x,y,h(x,y)-.9) for x,y in sh if not(abs(x)<X0+1.5 and Y0-18<y<Y1+1.5)],'bush',.16,.3,3)
        rim=[]
        for x,y in pts:
            if y>2 and r.random()<.5:rim.append((x*1.03+r.uniform(-.4,.6)*(1 if x>0 else -1),y+(1.1 if y>=Y1-.01 else 0),h(x,y)-.5))
        if rimmed:B.scatter(T,rim,'rim',.14,.34,11)
        if far:
            pt=[]
            while len(pt)<int(900*tree):
                a=r.uniform(0,6.28);q=r.uniform(170,520);x,y=math.cos(a)*q,40+math.sin(a)*q
                pt.append((x,y,hf(x,y)-.3))
            B.scatter(T,pt,'fartrees',1.2,2.4,6)
    if near:
        cx,cy,R,n=near;r=random.Random(12);q=[]
        for _ in range(n):
            a=r.uniform(0,6.28);d=R*math.sqrt(r.random());x,y=cx+math.cos(a)*d,cy+math.sin(a)*d
            if h(x,y)<.02 or B.fbm(x,y,.05,3,70)>-.25:q.append((x,y,h(x,y)-.02))
        B.scatter(B.tufts(),q,'tufts',.28,.72,4)
    return P
def intact(P):
    """untouched hill: same grass everywhere, no outline of the coming pit"""
    set_levels(P,40,40)
    for k in('floor','block'):P[k].data.materials.clear();P[k].data.materials.append(B.hill())
    P['block'].hide_render=True;P['wall'].hide_render=True
def set_levels(P,floor=None,block=None,frame=None):
    for L,k in((floor,'fk'),(block,'bk')):
        if L is None:continue
        P[k].eval_time=_time(L)
        if frame is not None:P[k].keyframe_insert('eval_time',frame=frame)
def rubble(P,n,zone,z,seed=1,smin=.4,smax=1.6):
    """loose cut stone lying in a zone (x0,x1,y0,y1)"""
    r=random.Random(seed);st=B.stones(7);return B.scatter(st,[(r.uniform(zone[0],zone[1]),r.uniform(zone[2],zone[3]),z+r.uniform(-.1,.15)) for _ in range(n)],'rubble%d'%seed,smin,smax,seed)
if __name__=='__main__':
    import time;t=time.time();B.reset();B.day(44,150);P=hill();print('BUILD',round(time.time()-t,1));c=B.cam(26);B.setup(16,blur=False)
    V1=((-74,-66,70),(0,30,8));V2=((0,-46,9),(0,30,14));V3=((-19.7,4,2.4),(-19.7,60,14))
    for name,f,b,v in(('e0',40,40,V1),('e1',14,40,V1),('e2',0,18,V1),('e3',0,40,V2),('e4',0,40,V3),('e5',0,0,V1)):
        set_levels(P,f,b);B.look(c,*v);t=time.time();B.still(name,1,50);print('T',name,round(time.time()-t,1))
