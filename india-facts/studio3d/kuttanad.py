"""Kuttanad, Kerala: fields on the bottom of a lake. Every model for the film. 1 unit = 1 m, z up, cameras look mostly to +y.
THE SET: the wall runs along y at x=0. Lake on the left (x<0), its surface at z=0. The field lies on the right (x>0) at z=-2.1 (FAO proposal: 6 to 8 feet below the water outside).
Wall (FAO proposal): two rows of coconut poles 2.1 m apart, bamboo mats outside them, the lane between filled with sand, twigs and sedge, clay. Its height over the water is not given: kept low.
Wheel: 3.5 m across (10 to 12 ft), 16 flat planks .45 m broad (1 to 1.5 ft) from a hub, held by a wooden ring. 14 men tread it from a raised gallery: one foot on the gallery, one on the planks. The gallery's exact shape was not found: ours.
Artist's guesses: clothes (plain short mundu, head cloth), faces, the cord of knots for the debt, the engine's shape, the houses.
Colour: deep blue-green lake, fresh green rice, red-brown clay, big monsoon clouds; accent: turmeric yellow on people."""
import sys,os,math,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,dholavira as D,icestupa as I,imambara as Im,nainsingh as X,laungi as M,pamban as Q,thanjavur as J,people as H
from lib import V
from mathutils import Matrix,Quaternion
from people import A3,Op,ell,Part,CLOTH,shell,cloth,torso,skirt,sash as _sash,diag,rgb,mix,ss,cap as Cp
from dholavira import hold,K,Sh,N,keyval,fastmesh,gridf,fb,sweep,smooth,ribbon,TAU,key,act,lean,reach,local,kneel,squat,Rx,Ry,Rz,S01,run
from nainsingh import man,walk,give,put,chest,fist,grip,palm,expr,person,empty
from imambara import inst
from laungi import tq
PL=B.plain
S=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
FIELD,BED,TOP,LANE=-2.1,-2.35,.34,1.05
CLAY=('#54291c','#7f4029','#a86243')
# =====================================================================  people: short mundu and head cloth
_VK=3
def dress_k(kind,s,L,body,ops,lod):
    """one plain cloth wrapped round the hips and folded up over the knee; women: a second cloth round the chest and over the shoulder"""
    out=[];hide=[];sd=L['seed']*1.7;b=s.b
    def add(o,lo,hi,cf,Wf,h=.0062,cut=True):
        v,q=cloth(o,lo,hi,h,lod);c=cf(v) if callable(cf) else np.tile(rgb(cf),(len(v),1));out.append(Part(v,q,CLOTH,c.astype(np.float32),Wf(v,q)))
        if cut:hide.append(o)
    hem=L.get('hem',.50);dc,bd=rgb(L['dhoti']),rgb(L.get('border') or L['dhoti'])
    def W_(v,q):
        h=ss(v[:,2],.74,.96);l=ss(v[:,0],-.10,.10);W=np.zeros((len(v),len(s.names)),np.float32);W[:,s.ix['hips']]=h;W[:,s.ix['thighL']]=(1-h)*l;W[:,s.ix['thighR']]=(1-h)*(1-l);return W
    o,lo,hi=skirt(s,hem,.175,.62,sd,.55);add(o,lo,hi,lambda v:mix(np.tile(dc,(len(v),1)),bd,((v[:,2]<hem+.030)&(v[:,2]>hem+.008))*1.),W_,.0066)
    o,lo,hi=skirt(s,hem+.13,.172,.5,sd+2,.7);o2=[H.grp(o,k=.004,grow=.010),Op('i',lambda X_,Y,Z:np.maximum(Y-.02-X_*.10,(hem+.13)-Z-.10*X_),lo,hi,.004)];add(o2,lo,hi,dc*1.04,W_,.0066,False)
    o,lo,hi=_sash(s,.995,.026,.028,sd);add(o,lo,hi,dc*.96,lambda v,q:s.weights(v,q,it=8,soft=.03,only=('hips','spine')),.0045)
    if s.fem>.5:
        uc=rgb(L['upper']);to=torso(s);tW=lambda v,q:s.weights(v,q,it=8,soft=.02,only=('hips','spine','chest','clav','neck','uparm'))
        add(shell(to,.012,[lambda X_,Y,Z:np.maximum(1.00-Z,Z-1.338+.25*np.abs(X_)*0)],lambda X_,Y,Z:-.003*np.sin(Z*70+X_*26+sd)-.0016*np.sin(Z*33-X_*50),.006),A3(-.28,-.24,.97),A3(.28,.24,1.37),uc,tW,.005);o=diag(s,to,(0,1.235),.60,.075,.022,sd,.026,.98);add(o,A3(-.28,-.24,.94),A3(.28,.24,1.50),uc*1.05,tW,.005)
    return out,hide
if not hasattr(H,'dress_kn'):
    _dk=H.dress;H.dress=lambda kind,s,L,body,ops,lod:dress_k(kind,s,L,body,ops,lod) if L.get('outfit')=='mundu' else _dk(kind,s,L,body,ops,lod);_bn=H.bun;H.bun=lambda s,L,flowers=True:_bn(s,L,flowers and not L.get('plain'));H.dress_kn=1
SK=('#6e442b','#5d3824','#7b4e32','#52321f','#66402a')
YEL,CRM,WHT,RED='#e0a21a','#e6d8b6','#efe8d8','#a8402a'
def _w(d,t,k,**o):return ('worker',dict(dict(outfit='mundu',kv=_VK,dhoti=d,border=None,turban=t,turban_size=.90,skin=SK[k],shawl=None,beard=None,moustache='thin',stubble=.12,hair='#120d0b',hem=.50,height=.955),**o))
_m=lambda c,t,p,k,**o:('visitor_man',dict(dict(outfit='kurta',robe=c,trim=t,pants=p,skin=SK[k],shoe='#4a3020',moustache='thin',beard=None,stubble=.1,height=.96),**o))
_f=lambda c,t,k,**o:('visitor_woman',dict(dict(outfit='kurta',robe=c,trim=t,pants=c,scarf=c,skin=SK[k],shoe='#5a3a26',hem=.07,height=.91),**o))
X.LOOKS.update(
 k1=_w(CRM,YEL,0,face=1,moustache='big'),k2=_w(YEL,WHT,1,face=2,stubble=.2),k3=_w(WHT,RED,2,face=7,moustache=None,stubble=.05,build=.97),k4=_w(CRM,YEL,3,face=9,moustache='big',hair='#8d857b',browc='#6c655d',height=.94),
 k5=_w('#d8c8a2',WHT,4,face=4,moustache='thin',build=1.05),k6=_w(WHT,YEL,1,face=11,moustache='big',stubble=.05),k7=_w(YEL,CRM,0,face=12,moustache=None),k8=_w(CRM,RED,2,face=5,beard='full',moustache='big'),
 dv=_w(YEL,None,0,face=7,moustache=None,stubble=.06,hem=.54,build=.98),dv2=_w(CRM,None,3,face=3,hem=.54),
 wm=('villager_woman',dict(outfit='mundu',kv=_VK,plain=1,dhoti=CRM,upper='#d99a1c',lip='#7c443a',border='#a8402a',skin=SK[1],height=.90,hem=.24,face=3)),
 wm2=('villager_woman',dict(outfit='mundu',kv=_VK,plain=1,dhoti=WHT,upper='#efe4cc',lip='#7c443a',border='#2f6f6a',skin=SK[2],height=.89,hem=.24,face=8)),
 far=_w(WHT,YEL,0,face=1,moustache='big',border='#2f7a4a',hem=.47,height=.965),                     # the farmer of today
 p1=_m('#3f8a9a','#d8eef0','#e8e2d2',0,face=2),p2=_m('#d9a62a','#8a5a12','#3c4660',2,face=8),p3=_f('#b0403a','#e8c04a',1,face=5),p4=_f('#2f7f6a','#f0d060',2,face=3),
 boy=('visitor_man',dict(shirt='#e0a82a',shirt2='#f2f4f2',stripe=False,jeans='#26485c',shoes='#3a2a22',bag='#c4472e',beard=None,moustache=None,stubble=0,skin=SK[2],height=.70,hs=1.34,build=.93,browc='#15100e',face=6)))
X.SEED.update(k1=1,k2=2,k3=3,k4=4,k5=5,k6=6,k7=7,k8=8,dv=3,dv2=5,wm=2,wm2=4,far=1,p1=1,p2=2,p3=4,p4=2,boy=6)
CREW=['k1','k2','k3','k4','k5','k6','k7','k8']
# =====================================================================  sky, light, air
AIRS=[];POST=[]
def air(D_=None,col=None,top=.90,e=None):
    """distance haze as in dholavira.air, but its nodes stay reachable: AIRS=[(1/D input, colour input, strength input)]"""
    D_=D_ or D.AIR['D'];col=col or D.AIR['col'];e=e or D.AIR['e']
    for m in bpy.data.materials:
        if not m.use_nodes or m.get('air') or m.name.startswith(('ray','puff','rain','noair','dust','beam')):continue
        nt=m.node_tree;o=[x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'][0]
        if not o.inputs[0].links:continue
        s=o.inputs[0].links[0].from_socket;c=B._n(nt,'ShaderNodeCameraData');q=N(nt,c.outputs['View Distance'])*(-1./D_);nd=q.k.node;f=(1.-q._('EXPONENT'))*top;em=B._n(nt,'ShaderNodeEmission');em.inputs[0].default_value=B.rgb(col);em.inputs[1].default_value=e;mx=B._n(nt,'ShaderNodeMixShader');nt.links.new(f.k,mx.inputs[0]);nt.links.new(s,mx.inputs[1]);nt.links.new(em.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],o.inputs[0]);m['air']=1;AIRS.append((nd.inputs[1],em.inputs[0],em.inputs[1]))
    for f in POST:f()
def airkey(ks):
    """ks=[(frame,D,colour,strength)]: the haze itself changes (day to night, over and under water)"""
    def go():
        for d,c,e in AIRS:
            for f,D_,col,st in ks:
                d.default_value=-1./D_;c.default_value=B.rgb(col);e.default_value=st
                for q in(d,c,e):q.keyframe_insert('default_value',frame=int(f))
    POST.append(go)
def _clouds(q,cloud,rot,dens=(.47,.60),sc=1.05,cc=('#ffffff','#c3d3de'),drift=0.,n=100):
    z=q.z;d=z.max(.03)+.16;dr=q.val('drift',rot);u,v=q.x/d,q.y/d;a=q.noise(q.vec(u*.75+dr,v*.5+dr*.3,2.7),sc,9,.60,.25);m=a.ss(*dens)*cloud*z.ss(.015,.12)
    if drift:keyval(q.m,'drift',[(1,rot),(n,rot+drift*n/24)])
    return m,q.mix(a.ss(dens[1]-.02,dens[1]+.16),cc[0],cc[1])
def day(elev=48,az=215,strength=5.2,fill=.62,rot=0.,cloud=.95,D_=3600,drift=.02,n=100,dens=(.47,.60)):
    """washed monsoon blue with big white clouds"""
    D.AIR.update(D=D_,col='#a9d3de',e=.80);q=D._world(fill);c=q.ramp(q.z,(0.,'#bfe2e8'),(.09,'#86c4dc'),(.32,'#3c92cf'),(.80,'#1654a6'));m,cl=_clouds(q,cloud,rot,dens,drift=drift,n=n);D._wset(q,q.mix(m,c,cl),(.66,.75,.78,1));return D.sun(elev,az,strength,(1,.94,.82))
def gold(elev=13,az=300,strength=5.0,fill=.60,rot=.3,D_=1500,n=100,cloud=.85):
    """golden hour"""
    D.AIR.update(D=D_,col='#f2c48e',e=.92);q=D._world(fill);c=q.ramp(q.z,(0.,'#ffdca0'),(.08,'#fbc486'),(.26,'#a9bfc4'),(.75,'#3f7fb4'));m,cl=_clouds(q,cloud,rot,(.48,.62),cc=('#ffe9c8','#d98f6a'),drift=.02,n=n);D._wset(q,q.mix(m,c,cl),(.74,.72,.68,1));return D.sun(elev,az,strength,(1,.76,.48))
def rainy(n,elev=54,az=210,strength=2.0,fill=.95,D_=260,rot=.2,drift=.10):
    """monsoon: dark blue-grey cloud, wet light"""
    D.AIR.update(D=D_,col='#8fa9ad',e=.72);q=D._world(fill);c=q.ramp(q.z,(0.,'#a9bfc0'),(.12,'#7f989f'),(.5,'#50676f'),(.9,'#3c5059'));m,cl=_clouds(q,.95,rot,(.40,.58),1.2,('#8ea3a8','#3a4b54'),drift=drift,n=n);D._wset(q,q.mix(m*.9,c,cl),(.60,.70,.72,1));return D.sun(elev,az,strength,(.88,.97,.98),angle=7.)
def turning(n,ks,elev=48,az=215,strength=5.2,fill=.62,rot=0.,cloud=.95,second='storm',D_=3600,drift=.05,e2=None):
    """one sky that changes: ks=[(frame,0 day .. 1 other)], second 'storm' or 'night'. Sun, light and haze follow"""
    nt_=second=='night';D.AIR.update(D=D_,col='#b9dde4',e=.92);q=D._world(fill);g=q.val('ng',0.);c=q.ramp(q.z,(0.,'#d3ecee'),(.09,'#9fd3e4'),(.32,'#4a9fd6'),(.80,'#1a5cae'));m,cl=_clouds(q,cloud,rot,drift=drift,n=n);c=q.mix(m,c,cl)
    c2=q.ramp(q.z,(0.,'#35557a'),(.10,'#223f68'),(.40,'#122750'),(.9,'#0a1738')) if nt_ else q.ramp(q.z,(0.,'#a9bfc0'),(.12,'#7f989f'),(.5,'#50676f'),(.9,'#3c5059'));c2=q.mix(m*(.35 if nt_ else .9),c2,'#4a6a94' if nt_ else '#465a63');D._wset(q,q.mix(g,c,c2),q.mix(g,(.66,.75,.78,1),(.20,.34,.62,1) if nt_ else (.60,.70,.72,1)));keyval(q.m,'ng',ks);s=D.sun(elev,az,strength,(1,.94,.82))
    for f,k in ks:
        s.data.energy=strength*(1-k)+(e2 or (.9 if nt_ else 1.7))*k;s.data.keyframe_insert('energy',frame=int(f));a=V((1,.94,.82)).lerp(V((.42,.60,1.) if nt_ else (.86,.96,.98)),k);s.data.color=a;s.data.keyframe_insert('color',frame=int(f))
    lp=lambda a,b,k:a+(b-a)*k;cA,cB=V((185,221,228)),V((40,66,100) if nt_ else (143,169,173));airkey([(f,1/lp(1/D_,1/(900. if nt_ else 420.),k),'#%02x%02x%02x'%tuple(int(x) for x in cA.lerp(cB,k)),lp(.92,.62 if nt_ else .72,k)) for f,k in ks]);return s
# =====================================================================  water
def lakem(name='lake',rain=0.,deep='#05444e',mid='#0a626c',lo='#178690',sky_='#4fabb8'):
    """the lake: deep blue-green looking down, sky far away; ripples fade with distance. values 't','rain'"""
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();x,y,z=s.xyz(p);t=s.val('t',0.);rn=s.val('rain',rain);ds=N(s.nt,s.node('ShaderNodeCameraData').outputs['View Distance']);a=s.noise(s.vec(x*.55+t*.25,y*.85,t*.28),1.,4,.55,.4);b=s.noise(s.vec(x*1.5-t*.3,y*2.3,t*.5),2.4,4,.6,.5);big=s.noise(s.vec(x*.016+t*.003,y*.045,0.),1.,4,.6);l=s.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.42;f=N(s.nt,l.outputs['Facing'])
    c=s.ramp(f*.82+(a-.5)*.34*ds.ss(160.,10.)+(big-.5)*.42,(.06,deep),(.40,mid),(.76,lo),(1.,sky_));v=s.node('ShaderNodeTexVoronoi',feature='F1');s.nt.links.new(s.vec(x,y,0.),v.inputs['Vector']);v.inputs['Scale'].default_value=2.2;d=N(s.nt,v.outputs['Distance']);cr=s.node('ShaderNodeSeparateColor');s.nt.links.new(v.outputs['Color'],cr.inputs[0]);ph=(t*1.5+N(s.nt,cr.outputs[0])).fr();rg=((d-ph*.42).abs()).ss(.05,.0)*(1.-ph)*rn*ds.ss(40.,8.)
    c=s.mix(rg*.5,c,'#d8eeea');s.set(Base_Color=c,Roughness=ds.ss(10.,300.)*.16+.06+rn*.06,Specular_IOR_Level=.30);q=s.bump(a*.7+b*.4+rg*1.1,.5,.06);s.nt.links.new((ds.ss(220.,6.)*.50+.06).k,q.inputs['Strength']);return s.done()
def flow(name,scale=1.,foam=.5,emit=.06,soft=.5,**k):return D.flowmat(name,scale,foam,('#0e6a72','#4fb3b4','#f2fbf8'),emit=emit,soft=soft,**k)
def foamat(pts,n,size=.10,seed=1,rate=3.):D.splashes(pts,n,rate,size,seed)
# =====================================================================  ground plan
def rect(x0,x1,y0,y1,r=7.,cut=None,at=(0,0),near=16.,fine=.34,far=2.4):
    """clockwise line round a field, starting at the bottom of the left side: (points, vectors that point into the field). cut=y: only what lies behind y"""
    L=[];arc=lambda cx,cy,a0:[(cx+math.cos(a0-t)*r,cy+math.sin(a0-t)*r) for t in np.linspace(0,math.pi/2,9)];b=cut if cut is not None else y0+r
    L+=[(x0,b)]+arc(x0+r,y1-r,math.pi)+arc(x1-r,y1-r,math.pi/2)
    if cut is not None:L+=[(x1,cut)]
    else:L+=arc(x1-r,y0+r,0.)+arc(x0+r,y0+r,-math.pi/2)
    L=np.array(L);o=[L[0]]
    for p,q in zip(L,L[1:]):
        d=np.linalg.norm(q-p);u=0.
        while True:
            c=p+(q-p)*min(1,u/max(d,1e-6));st=fine if math.hypot(c[0]-at[0],c[1]-at[1])<near else far;u+=st
            if u>=d-.3*st:break
            o.append(p+(q-p)*u/d)
        if d>.02:o.append(q)
    o=np.array(o);keep_=np.r_[True,np.linalg.norm(np.diff(o,axis=0),axis=1)>.02];o=o[keep_]
    if cut is None:o=o[:-1] if np.linalg.norm(o[0]-o[-1])<.05 else o
    t=(np.roll(o,-1,0)-np.roll(o,1,0)) if cut is None else np.gradient(o,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];return o,np.stack([t[:,1],-t[:,0]],1),cut is None
MAIN=(0.,58.,-36.,50.)
def mainring(cut=None,**k):return rect(*MAIN,cut=cut,**k)
PROF=[(-1.95,-2.9),(-1.34,-.55),(-1.16,-.02),(-.90,.20),(-.35,.31),(.35,.34),(.90,.24),(1.20,.06),(1.85,-.95),(2.75,-2.12),(3.1,-2.35)]
topz=lambda s:float(np.interp(s,[a for a,_ in PROF],[b for _,b in PROF]))
def claym(name='clay',grass=.0,cols=CLAY,wl=.06):
    """wet red-brown clay; grass 0..1 on top; darker and shiny near the water"""
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();x,y,z=s.xyz(p);nz=s.xyz(s.g.outputs['Normal'])[2];n=s.noise(p,.5,7,.62);f=s.noise(p,2.6,6,.64);g=s.noise(p,13,5,.66);c=s.ramp(n*.34+f*.38+g*.28,(.36,cols[0]),(.50,cols[1]),(.64,cols[2]));w=(z+(f-.5)*.22).ss(wl+.10,wl-.04);c=s.mix(w*.62,c,s.mix(1.,c,'#5a3a30','MULTIPLY'))
    if grass:c=s.mix(((n*.5+f*.5)+nz*.16-.64+grass*.16).ss(.0,.10)*nz.ss(.5,.85)*z.ss(-.5,.0),c,s.ramp(g*.6+f*.4,(.36,'#2f6420'),(.52,'#4f8428'),(.66,'#7d9c3e')))
    s.set(Base_Color=c,Roughness=.88-w*.45,Specular_IOR_Level=.32);s.bump(f*.6+g*.45,.8,.05);return s.done()
def wallmesh(path,name='wall',mat=None,prof=None,rough=.07,lift=0.,breach=None,sub=3):
    """the finished wall. breach=(y0,half width): adds the shape key 'open' that tears it down there"""
    P_,R_,closed=path;pr=np.array(prof or PROF);t=np.linspace(0,len(pr)-1,(len(pr)-1)*sub+1);ps=np.interp(t,np.arange(len(pr)),pr[:,0]);pz=np.interp(t,np.arange(len(pr)),pr[:,1]);k=len(ps);x=P_[:,0,None]+R_[:,0,None]*ps[None];y=P_[:,1,None]+R_[:,1,None]*ps[None];e=1. if closed else S(np.arange(len(P_))[:,None],0.,3.)
    nz=fb(x*.9,y*.9,o=4,s=31)*rough+fb(x*3.3,y*3.3,o=3,s=7)*rough*.45;z=pz[None]+lift+nz*e*S(pz[None],-2.3,-1.2);x=x+R_[:,0,None]*nz*e*.7;y=y+R_[:,1,None]*nz*e*.7;v=np.stack([x,y,z],-1).reshape(-1,3)
    f=gridf(k,len(P_));
    if closed:a=(len(P_)-1)*k+np.arange(k-1);f=np.concatenate([f,np.stack([a,a+1,np.arange(k-1)+1,np.arange(k-1)],1)])
    o=fastmesh(name,v,f[:,::-1],mat or claym());
    if breach:
        o.shape_key_add(name='Basis');kb=o.shape_key_add(name='open');y0,w=breach;j=np.abs(y-y0+.35*fb(x*.8,y*.8,o=3,s=5));q=1-S(j,w*.55,w*1.15);z2=np.minimum(z,-1.75+.25*fb(x*1.2,y*1.2,o=3,s=8))*q+z*(1-q);v2=np.stack([x+R_[:,0,None]*q*.5,y,z2],-1).reshape(-1,3);kb.data.foreach_set('co',v2.astype(np.float32).ravel());kb.value=0.
    return o
def polem():
    if 'cpole' in B._M:return B._M['cpole']
    s=Sh('cpole');p=s.node('ShaderNodeTexCoord').outputs['Object'];x,y,z=s.xyz(p);n=s.noise(s.vec(x*3,y*3,z*.6),2.,5,.6);r=((z*7.+(n-.5)*1.2)*TAU).sin();g=s.noise(p,30,4,.6);s.set(Base_Color=s.ramp(n*.5+g*.3+r*.10+.05,(.30,'#4a3222'),(.50,'#7c5a3e'),(.70,'#a98a66')),Roughness=.85,Specular_IOR_Level=.25);s.bump(r*.5+g*.5,.6,.015);return s.done()
def poleproto(L=4.4,r=.105,name='cpolem'):
    """coconut trunk pole, top at the origin"""
    if name in bpy.data.objects:return bpy.data.objects[name]
    k=K();k.add(B.lathe(0,0,[(r*.30,-L),(r*.95,-L+.45),(r,-L*.5),(r*.97,-.03),(r*.86,0)],14),polem());k.add(B.lathe(0,0,[(r*.84,.001),(r*.55,.006),(.005,.008)],14),PL('cpend','#c39a68',.8,bump=.4,scale=30));o=k.build(name,True);o.data.set_sharp_from_angle(angle=.6);return B._hide(o)
def along(path,step,s=0.,y0=None,y1=None,at=None,R=1e9):
    """points every `step` metres on the line, moved s metres into the field"""
    P_,R_,cl=path;o=[];acc=0.;n=len(P_);seg=n if cl else n-1;last=None
    for i in range(seg):
        a,b=P_[i],P_[(i+1)%n];ra,rb=R_[i],R_[(i+1)%n];d=float(np.linalg.norm(b-a));u=step-acc if last is not None else 0.
        while u<=d:
            k=u/max(d,1e-6);p=a+(b-a)*k;r=ra+(rb-ra)*k;q=p+r*s;last=1
            if (y0 is None or y0<=q[1]<=y1) and (at is None or math.hypot(q[0]-at[0],q[1]-at[1])<R):o.append((float(q[0]),float(q[1]),math.degrees(math.atan2(r[1],r[0]))))
            u+=step
        acc=d-(u-step)
    return o
def polerows(path,step=.60,top=.40,seed=1,sides=(-1,1),**k):
    r=random.Random(seed);pr=poleproto();c=B.col('poles');o=[]
    for s in sides:
        for x,y,a in along(path,step,s*LANE,**k):q=bpy.data.objects.new('pl',pr.data);q.location=(x+r.uniform(-.02,.02),y+r.uniform(-.03,.03),top+r.uniform(-.07,.07));q.rotation_euler=(r.uniform(-.02,.02),r.uniform(-.02,.02),r.uniform(0,6));c.objects.link(q);o.append(q)
    return o
def matm(name='bmat'):
    """woven bamboo mat: u along, z up; the weave fades out far away so that it does not flicker"""
    if name in B._M:return B._M[name]
    s=Sh(name);u=s.attr('u');p=s.pos();x,y,z=s.xyz(p);ds=N(s.nt,s.node('ShaderNodeCameraData').outputs['View Distance']).ss(16.,4.);a=u*9.;b=z*9.;ia,ib=a._('FLOOR'),b._('FLOOR');ch=((ia+ib)*.5).fr()*2.;ea=a.fr();eb=b.fr();h_=ch*((eb-.5)*3.14).cos()+(1.-ch)*((ea-.5)*3.14).cos();n=s.noise(p,1.1,5,.6);g=s.noise(p,26,4,.6);fr=s.val('front',999.);c=s.ramp(n*.5+g*.25+(h_*.30*ds+.10),(.30,'#7a5a2a'),(.52,'#b48d48'),(.74,'#ddbd7a'));wt=z.ss(.12,-.03);c=s.mix(wt*.6,c,'#4a3a22');s.set(Base_Color=c,Roughness=.8,Alpha=(u+(n-.5)*.1).lt(fr));q=s.bump(h_,.8,.02);s.nt.links.new((ds*.8).k,q.inputs['Strength']);return s.done()
def matrow(path,s,z0=-2.5,z1=.20,mat=None,y0=None,y1=None,name='mat',at=None,R=1e9):
    """a mat standing along the poles, s metres from the middle of the lane"""
    pt=along(path,.20,s,y0=y0,y1=y1,at=at,R=R);v=[];u=[]
    for i,(x,y,a) in enumerate(pt):
        w=.02*math.sin(i*.9)
        for z in np.linspace(z0,z1,5):v.append((x+math.cos(math.radians(a))*w,y+math.sin(math.radians(a))*w,z));u.append(i*.20)
    f=gridf(5,len(pt));q=np.array(v);f=f[np.linalg.norm(q[f[:,0]]-q[f[:,3]],axis=1)<.6];m=mat or matm();o=fastmesh(name,v,f,m,True,dict(u=np.array(u)));o['len']=.20*len(pt);return o
# =====================================================================  the lake round a field, the field, the bed
def lake(n,path,mat=None,z=0.,speed=1.,inner=0.):
    """water outside the line of the wall"""
    P_,R_,cl=path;m=mat or lakem();d=[inner,1.5,4,10,24,60,160,500,1600,5000];v=np.stack([np.concatenate([P_-R_*q,np.full((len(P_),1),z)],1) for q in d]);k=len(P_);f=gridf(k,len(d),cl);o=fastmesh('lake',v.reshape(-1,3),f[:,::-1],m);run(m,n,speed);return o
def inside(n,z,box=MAIN,cut=None,mat=None):
    """the sheet of water inside the wall; key its z to empty it"""
    x0,x1,y0,y1=box;y0=cut if cut is not None else y0;m=mat or lakem('lakein',deep='#06383a',mid='#136a66',lo='#3f9a92');run(m,n,1.);o=fastmesh('inw',[(x0+.2,y0+(0 if cut is not None else .2),0),(x1-.2,y0+(0 if cut is not None else .2),0),(x1-.2,y1-.2,0),(x0+.2,y1-.2,0)],[(0,1,2,3)],m);o.location.z=z;return o
def zkeys(o,ks):
    for f,z in ks:o.location.z=z;o.keyframe_insert('location',index=2,frame=int(f))
def hf(x,y):
    """height of the field: nearly flat mud, a ditch along the foot of the wall"""
    x=np.asarray(x,float);y=np.asarray(y,float);return FIELD+.035*fb(x*.7,y*.7,o=4,s=6)-.34*np.exp(-((x-3.55)/.34)**2)
hfl=lambda x,y:float(hf(x,y))
def fieldm(name='fieldm',wet=.3,green=1.,edge=True):
    """mud of the lake bed: 'wet' gives shining pools, 'green' the colour of standing rice seen from far"""
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();x,y,z=s.xyz(p);w=s.val('wet',wet);gr=s.val('green',green)*((x).ss(4.1,4.7) if edge else 1.);n=s.noise(p,.22,7,.62);f=s.noise(p,1.5,6,.64);g=s.noise(p,9,5,.66);c=s.ramp(n*.35+f*.38+g*.27,(.36,'#4a2a1c'),(.50,'#7a4a30'),(.64,'#a87850'));pool=(n*.45+f*.55).ss(.57,.47)*w.ss(.15,.9);c=s.mix(w*.5,c,s.mix(1.,c,'#6a5a54','MULTIPLY'));c=s.mix(pool*.75,c,'#2f5a5c');c=s.mix(gr*.86,c,s.ramp(n*.5+g*.5,(.36,'#28661a'),(.52,'#3f8424'),(.66,'#659e34')));s.set(Base_Color=c,Roughness=(1.-pool)*.50+.17+(1.-w)*.28,Specular_IOR_Level=.35);s.bump(((f*.5+g*.5)*(1.-pool)),.8,.05);return s.done()
def field(box=MAIN,cut=None,at=(6,8),near=14.,fine=.14,mat=None):
    x0,x1,y0,y1=box;y0=cut if cut is not None else y0;m=mat or fieldm();a,b,c,d=max(x0+1.5,at[0]-near),min(x1,at[0]+near),max(y0,at[1]-near),min(y1,at[1]+near)
    def g(xa,xb,ya,yb,st,nm):
        if xb-xa<.1 or yb-ya<.1:return
        nx,ny=max(2,int((xb-xa)/st)+1),max(2,int((yb-ya)/st)+1);X_,Y=np.meshgrid(np.linspace(xa,xb,nx),np.linspace(ya,yb,ny));fastmesh(nm,np.stack([X_,Y,hf(X_,Y)],-1).reshape(-1,3),gridf(nx,ny),m)
    g(a,b,c,d,fine,'fn')
    for r in((x0+1.5,x1,y0,c),(x0+1.5,x1,d,y1),(x0+1.5,a,c,d),(b,x1,c,d)):g(*r,1.2,'ff')
    return m
def bedland(x0,x1,y0,y1,st=.25,z=BED,mat=None):
    """lake bottom: soft clay with small humps"""
    nx,ny=int((x1-x0)/st)+1,int((y1-y0)/st)+1;X_,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny));return fastmesh('bed',np.stack([X_,Y,z+.10*fb(X_*.5,Y*.5,o=5,s=3)+.03*fb(X_*3,Y*3,o=3,s=5)],-1).reshape(-1,3),gridf(nx,ny),mat or claym('bedclay',cols=('#4a3128','#7a5340','#a87c60'),wl=-9))
# =====================================================================  rice
RICE=('#277a18','#46a024','#7cc238')
def ricepatch(name='rc',hh=.55,rows=8,bl=7,w=.013,seed=2,size=2.,cols=RICE):
    """size x size metres of rice in rows; shape key 'low' = just planted"""
    r=random.Random(seed);ms=[PL('rk%d'%i+cols[1],c,.6) for i,c in enumerate(cols)];v=[];lo=[];f=[];mi=[];st=size/rows
    for i in range(rows):
        for j in range(rows):
            cx,cy=-size/2+(i+.5)*st+r.uniform(-.03,.03),-size/2+(j+.5)*st+r.uniform(-.03,.03);a0=r.uniform(0,TAU)
            for b in range(bl):
                a=a0+b*TAU/bl+r.uniform(-.3,.3);h_=hh*r.uniform(.72,1.12);o=r.uniform(.07,.17)*hh/.55;dx,dy=math.cos(a),math.sin(a);q=len(v);P_=[(cx-dy*w,cy+dx*w,-.02),(cx+dy*w,cy-dx*w,-.02),(cx+dx*o*.45+dy*w*.9,cy+dy*o*.45-dx*w*.9,h_*.68),(cx+dx*o*.45-dy*w*.9,cy+dy*o*.45+dx*w*.9,h_*.68),(cx+dx*o*1.25,cy+dy*o*1.25,h_*(1. if b%3 else .82))];v+=P_;k=.02 if b>2 else .16;lo+=[(cx+(p[0]-cx)*k*1.6,cy+(p[1]-cy)*k*1.6,-.03+p[2]*k) for p in P_];f+=[(q,q+1,q+2,q+3),(q+3,q+2,q+4)];m=r.choice((0,1,1,2));mi+=[m,m]
    o=B.mesh(name,v,f);[o.data.materials.append(m) for m in ms];o.data.polygons.foreach_set('material_index',mi);o.shape_key_add(name='Basis');s=o.shape_key_add(name='low');s.data.foreach_set('co',np.array(lo,np.float32).ravel());s.value=0.;return B._hide(o)
def grow(o,ks):
    """ks=[(frame, 0 planted .. 1 grown)]"""
    q=o.data.shape_keys.key_blocks['low']
    for f,k in ks:q.value=1-k;q.keyframe_insert('value',frame=int(f))
def rice(box=MAIN,cut=None,at=(5,6),near=12.,hh=.52,clear=None,seed=3,band=None,far=True,x0=4.4):
    """rice over the whole field: fine plants near `at`, simpler ones further off. band(x,y)->0..k-1 gives groups with their own growth. Returns the list of prototypes [(band, object)]"""
    r=random.Random(seed);X0,X1,Y0,Y1=box;Y0=cut if cut is not None else Y0+3.2;nb=1+max(band(x,y) for x in np.linspace(X0,X1,30) for y in np.linspace(Y0,Y1,30)) if band else 1;c=B.col('rice');near_=[ricepatch('rn%d'%b,hh,8,8,.011,b+seed) for b in range(nb)];far_=[ricepatch('rf%d'%b,hh*1.05,5,5,.034,b+seed+20) for b in range(nb)] if far else None
    nx=int((X1-3-X0-x0)/2);ny=int((Y1-3-Y0)/2)
    for i in range(nx):
        for j in range(ny):
            x,y=X0+x0+1+i*2,Y0+1+j*2+(.04 if cut is not None else 0);d=math.hypot(x-at[0],y-at[1])
            if clear and clear(x,y) or (d>near and not far):continue
            b=band(x,y) if band else 0;q=bpy.data.objects.new('r',(near_ if d<near else far_)[b].data);q.location=(x,y,FIELD);q.rotation_euler=(0,0,r.randrange(4)*math.pi/2);q.scale=(1,1,r.uniform(.9,1.1));c.objects.link(q)
    return [(b,o) for b in range(nb) for o in ([near_[b]]+([far_[b]] if far else []))]
def tuftsn(path,k=260,at=(0,0),R=18,seed=5,s=(.7,1.6),ss_=(-.9,1.5)):
    """grass on the wall"""
    r=random.Random(seed);o=[]
    for x,y,a in along(path,.17,0.,at=at,R=R):
        if r.random()<.75:q=r.uniform(*ss_);o.append((x+math.cos(math.radians(a))*q,y+math.sin(math.radians(a))*q,topz(q)+.0))
    r.shuffle(o);B.scatter(J.grass()+B.tufts(3,seed),o[:k],'tf',*s,seed)
# =====================================================================  the cut: a slice through lake, wall and field at y=YC, seen from -y
def waterface(name='wface',a=.80):
    s=Sh(name);p=s.pos();x,y,z=s.xyz(p);t=s.val('t',0.);n=s.noise(s.vec(x*1.1+z*.5+t*.12,t*.2,z*.35),1.3,4,.55,.4);b=(n.ss(.50,.72))*z.ss(-2.3,-.1);c=s.ramp(z*.43+1.,(.0,'#0b4f57'),(.5,'#12808a'),(1.,'#4cc0c0'));c=s.mix(b*.42,c,'#c6f4ea');c=s.mix(z.ss(-.045,-.01),c,'#e4fbf6');s.set(Base_Color=c,Emission_Color=c,Emission_Strength=.22,Roughness=.25,Alpha=a);s.m.surface_render_method='BLENDED';return s.done()
def earthcut():
    """section of the ground: dark clay on top, red-brown below, darker with depth"""
    s=Sh('ecut');p=s.pos();x,y,z=s.xyz(p);n=s.noise(s.vec(x*.6,y,z*2.4),1.2,7,.62);g=s.noise(p,9,5,.62);d=z*-1.-2.1+(n-.5)*.5;c=s.ramp(d*.16,(.0,'#432a22'),(.05,'#5e3323'),(.14,'#713b25'),(.34,'#582c1d'),(.75,'#331a14'),(1.,'#24120e'));v=s.node('ShaderNodeTexVoronoi',feature='F1');s.nt.links.new(p,v.inputs['Vector']);v.inputs['Scale'].default_value=7.;q=N(s.nt,v.outputs['Distance']);c=s.mix(q.lt(.16)*n.gt(.56)*.35,c,'#a8765a');s.set(Base_Color=c,Roughness=.9,Specular_IOR_Level=.25);s.bump(g*.6+n*.5,.6,.03);return s.done()
def fillm():
    """inside of the wall: sand, twigs and sedge, clay"""
    s=Sh('wfill');p=s.pos();x,y,z=s.xyz(p);n=s.noise(s.vec(x*1.3,y,z*3.),1.3,6,.6);g=s.noise(p,16,5,.66);h_=(z+(n-.5)*.30);c=s.ramp((h_+2.5)*.345,(.0,'#c79a5c'),(.24,'#dbb478'),(.27,'#5a2f20'),(.40,'#8a4930'),(.43,'#5c5a28'),(.55,'#7a7234'),(.58,'#8f4a2e'),(1.,'#a85c38'))
    for e in [q for q in s.nt.nodes if q.type=='VALTORGB']:e.color_ramp.interpolation='LINEAR'
    s.set(Base_Color=s.mix((g-.5).ss(-.1,.2)*.25,c,'#3a2016'),Roughness=.92,Specular_IOR_Level=.2);s.bump(g+n*.5,.7,.025);return s.done()
def cutface(y=0.,x0=-60.,x1=58.,zb=-60.,water=True,wall=True,seed=3):
    e=earthcut();B.mesh('ec1',[(x0,y,zb),(x1+40,y,zb),(x1+40,y,FIELD),(3.1,y,FIELD-.0),(1.3,y,-2.3),(-1.3,y,BED),(x0,y,BED)],[tuple(range(7))],e);wf=None
    B.mesh('bedp',[(x0,y+.01,BED),(-1.3,y+.01,BED),(-1.3,y+40,BED),(x0,y+40,BED)],[(0,1,2,3)],claym('bedclay',cols=('#4a3128','#7a5340','#a87c60'),wl=-9)) if water else None
    X_=np.linspace(3.1,x1,160);Z=hf(X_,X_*0+y);v=[];[v.extend([(a,y-.004,FIELD-.5),(a,y-.004,float(b))]) for a,b in zip(X_,Z)];fastmesh('ec2',v,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(159)],e,False)
    if water:wf=waterface();o=B.mesh('wf',[(x0,y-.01,BED),(-1.24,y-.01,BED),(-1.24,y-.01,-.0),(x0,y-.01,0)],[(0,1,2,3)],wf);o.visible_shadow=False
    if wall:
        pr=[(s,z) for s,z in PROF if z>-2.36];ps=np.linspace(-1.9,3.0,60);B.mesh('wc',[(-1.9,y-.006,-2.4)]+[(a,y-.006,max(-2.4,topz(a))) for a in ps]+[(3.0,y-.006,-2.4)],[tuple(range(62))[::-1]],claym('claycut',cols=('#54281b','#7c3f28','#9f5c3e'),wl=-9));B.mesh('wc2',[(-LANE,y-.012,-2.42),(LANE,y-.012,-2.42)]+[(a,y-.012,topz(a)-.07) for a in np.linspace(LANE,-LANE,14)],[tuple(range(16))],fillm());r=random.Random(seed);k=K();tw=[PL('tw%d'%i,c,.9) for i,c in enumerate(('#8a6a3a','#5f7a2c','#a98a52','#4a3520'))]
        for i in range(150):
            a=r.uniform(-.92,.92);z=r.uniform(-1.30,-.96) if i<110 else r.uniform(-1.34,-.92);q=r.uniform(.010,.026);b=r.uniform(-.25,.25);k.add(B.tube((a,y+.1,z),(a+b*.2,y-.03-r.uniform(0,.05),z+r.uniform(-.03,.03)),q,n=7),tw[i%4])
        k.build('twigs');pl=poleproto()
        for s in(-1,1):
            o=inst(pl,(s*LANE,y-.02,.40),0);m=matm();B.mesh('mc',*B.box(s*(LANE+.15),y-.02,-2.5,.035,.05,2.72),PL('mcut','#d8b56c',.8))
    return wf
# =====================================================================  boats
def vallam(L=6.4,cargo=None,seed=0,hood=False,W=None,D_=.78,hh=.95,sail_=False):
    """dark wooden country boat of the backwaters, bow to -y, pointed ends. Floor at z=R['deck'], water at z=0"""
    R=empty('vallam');W=W or 1.18;wd=PL('vwood','#3a2317',.55,bump=.4,scale=16);w2=PL('vwood2','#5b3822',.6,bump=.4,scale=16);o=Q.hull(L,W,D_,.62*D_/.78,.52*D_/.78,[wd,w2,PL('vbot','#241510',.5),w2,PL('vrim','#8a5a34',.55,bump=.3,scale=18)],R,sq=2.6,flat=.1,n=25,deck=.22);R['deck']=o['deck'];k=K();r=random.Random(seed)
    for y in(-L*.27,L*.02,L*.30):k.add(B.box(0,y,R['deck']+.20,W*.92*(1-abs(2*y/L)**2.6),.18,.045),w2)
    for s in(-1,1):k.add(B.tube((0,s*(L/2-.10),.82),(0,s*(L/2+.16),1.16),.05,.018,8),wd)
    if cargo=='clay':
        m=claym('bclay',cols=('#4a3128','#74503e','#9c7058'),wl=-9)
        for i in range(46):a=r.uniform(-1,1);y=a*L*.26;k.add(B.ball(r.uniform(-.30,.30)*(1-abs(a)*.4),y,R['deck']+.10+.24*(1-a*a)*r.random(),r.uniform(.12,.20),r.uniform(.10,.17),r.uniform(.08,.13),8,6),m)
    if cargo=='straw':
        m=[PL('paddys%d'%i,c,.9) for i,c in enumerate(('#c9a23a','#dfbf58','#a98a30'))]
        for i in range(30):y=r.uniform(-L*.22,L*.20);k.add(B.ball(r.uniform(-.22,.22),y,R['deck']+.25+r.uniform(0,.42),.30,.34,.17,9,6),m[i%3])
    if hood:
        v=[];n=12
        for y in np.linspace(-L*.16,L*.22,9):
            for i in range(n+1):a=math.pi*i/n;v.append((math.cos(a)*W*.47,y,.28+math.sin(a)*hh))
        k.add((v,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(8) for i in range(n)]),PL('hoodm','#b08a4e',.9,bump=1.,scale=18))
    if sail_:
        k.add(B.tube((0,-L*.24,R['deck']),(0,-L*.24,5.6),.07,.045,10),wd);k.add(B.tube((-1.75,-L*.24-.1,5.15),(1.75,-L*.24-.1,5.35),.045,n=8),PL('bamb','#a5834a',.5,bump=.2,scale=10));v=[];n=12
        for j in range(n+1):
            for i in range(n+1):a,c=i/n,j/n;v.append(((a-.5)*3.3*(1-.12*c),-L*.24-.12-.55*math.sin(math.pi*a)*math.sin(math.pi*min(1,c*.9+.05)),5.15+a*.2-c*3.1))
        k.add((v,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]),PL('sailm','#d9a441',.85,bump=.5,scale=10))
    b=k.build('vbits',True);b.data.set_sharp_from_angle(angle=.7);b.parent=R;return R
def sail(R,p0,p1,n,bob=.03,yaw=None):Q.sail_to(R,(*p0,0) if len(p0)==2 else p0,(*p1,0) if len(p1)==2 else p1,1,n+3,bob,yaw)
def wake(R,L=6.4,len_=7):
    """a slow boat leaves only two thin lines"""
    o=Q.wake(R,L,.55,len_,.34);o.location.z=-.02;a=o.data.attributes['fade'].data;v=[q.value*.38 for q in a]
    for i in range(60,len(v)):v[i]=0.
    a.foreach_set('value',v);return o
def bamboo(L=4.2,r=.020,name='bam'):
    """pole along z, origin where the lower hand holds it, 1.5 m above the lower end"""
    k=K();m=PL('bamb','#a5834a',.5,bump=.2,scale=10);d=PL('bamd','#8a6c34',.6);k.add(B.tube((0,0,-L*.62),(0,0,L*.38),r*1.1,r*.8,9),m)
    for i in range(12):z=-L*.62+L*(i+.5)/12;k.add(B.tube((0,0,z-.008),(0,0,z+.008),r*1.22,n=9),d)
    return k.build(name,True)
def poler(par,loc,rz,n,kind='k1',side=-1,ph=0.,look=None,L=4.2):
    """a boatman who pushes the boat on with a long bamboo pole"""
    p_=person(kind);Q.on(p_,loc,rz,par);b=give(p_,bamboo(L));b.scale=(p_.h,)*3
    def fn(p,i,m,t):
        k=.5-.5*math.cos(i*.085+ph);a=math.radians(-10+34*k);d=V((side*.10,math.sin(a),math.cos(a))).normalized();lean(p,6+11*k,.02+.03*k,.0);c=V((side*.27,-.33+.13*k,1.00-.06*k));put(p_,b,i,c,tq(d,(1,0,0)));o='R' if side<0 else 'L';u='L' if side<0 else 'R';fist(p,o,c,.9,tuple(d));fist(p,u,c+d*.34,.9,tuple(d),None,(-side*.5,.3,-.9));p.look(V(look) if look else V((side*.3,-4,1.2)),.6);p.face(0,0,-3,0,2)
    act(p_,1,n,fn,.2);return p_
# =====================================================================  land on the horizon
def shore(n,R=250.,k=420,seed=4,c=(28,8),near=0,span=(0,TAU),w=90):
    """the lake's far bank all round: low land, coconut palms, dark trees"""
    r=random.Random(seed);a=np.linspace(*span,181);rad=R*(1+.16*np.sin(a*3+1.)+.07*np.sin(a*7+2));v=[]
    for d,z in((0,-.4),(5,.5),(40,1.1),(6000,8.)):v+=[(c[0]+math.cos(t)*(q+d),c[1]+math.sin(t)*(q+d),z) for t,q in zip(a,rad)]
    fastmesh('shore',v,gridf(181,4)[:,::-1],B.ground('shorem',('#2c5a22','#4f8a30','#8aa850'),.08,.5,.2));pt=[];tr=[]
    for i in range(k):
        t=r.uniform(*span);q=float(np.interp(t,a,rad))+4+r.random()**1.7*w;pt.append((c[0]+math.cos(t)*q,c[1]+math.sin(t)*q,.5))
    for i in range(int(k*.7)):t=r.uniform(*span);q=float(np.interp(t,a,rad))+5+r.random()**1.5*w*.7;tr.append((c[0]+math.cos(t)*q,c[1]+math.sin(t)*q,-.6))
    M.leafcols(1);Q.palms(n,pt,0.,seed,near or 1);B.scatter(B.trees(3,6),tr,'strees',.7,1.5,seed)
def wallpalms(n,pts,seed=6):Q.palms(n,pts,0.,seed,len(pts))
def egrets(n,pts,seed=2):
    """white birds standing in the field"""
    r=random.Random(seed);k=K();w=PL('egw','#f6f4ec',.7);k.add(B.ball(0,.02,.34,.07,.15,.075,12,8),w);k.add(B.tube((0,-.10,.38),(0,-.15,.56),.022,.014,7),w);k.add(B.ball(0,-.17,.58,.026,.045,.024,9,6),w);k.add(B.tube((0,-.20,.58),(0,-.29,.565),.007,.002,5),PL('egb','#e0a21a',.5));[k.add(B.tube((x,.02,.30),(x,.02,0),.006,n=5),PL('egl','#2a2420',.6)) for x in(-.025,.025)];o=B._hide(k.build('egret',True))
    for x,y,z in pts:
        q=inst(o,(x,y,z),r.uniform(0,360),r.uniform(.9,1.15));a=q.rotation_euler.z
        for f in range(1,n+6,6):q.rotation_euler=(.12*math.sin(f*.11+x),0,a+.12*math.sin(f*.07+y));q.keyframe_insert('rotation_euler',frame=f)
def birds(n,c,k=9,R=16,seed=3,s=.7):Q.gulls(n,c,k,R,seed,s)
# =====================================================================  the chakram
RW,NB=1.75,16
def obox(c,e,f,g,a,b,d):
    """box with half sizes a,b,d along unit vectors e,f,g"""
    c,e,f,g=V(c),V(e),V(f),V(g);v=[tuple(c+e*(a*i)+f*(b*j)+g*(d*k)) for k in(-1,1) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))];return v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def woodw(name='wheelw',cols=('#6a4024','#97623a','#c08a58')):
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.node('ShaderNodeTexCoord').outputs['Object'];x,y,z=s.xyz(p);r=s.attr('rnd');n=s.noise(s.vec(x*1.2,y*9.,z*1.2),3.,6,.62);g=s.noise(p,24,4,.6);rr=(x*x+z*z).sqrt();c=s.ramp(n*.55+g*.20+r*.25,(.30,cols[0]),(.50,cols[1]),(.70,cols[2]));w=rr.ss(1.0,1.5);c=s.mix(w*.45,c,s.mix(1.,c,'#6a5040','MULTIPLY'));s.set(Base_Color=c,Roughness=.72-w*.34,Specular_IOR_Level=.35);s.bump(n*.7+g*.4,.5,.012);return s.done()
def wheelparts(nb=NB,only=None):
    """list of (part, material, angle) round the origin, axle along y"""
    m=woodw();m2=woodw('wheelw2',('#5a3520','#82502e','#a8744a'));o=[]
    for j in range(nb):
        a=j*TAU/nb;e=V((math.cos(a),0,math.sin(a)));g=V((-math.sin(a),0,math.cos(a)));o.append((obox(e*(RW+.17)*.5,e,(0,1,0),g,(RW-.17)*.5,.225,.024),m,j))
    for s in(-1,1):
        for j in range(nb):
            a=(j+.5)*TAU/nb;e=V((math.cos(a),0,math.sin(a)));g=V((-math.sin(a),0,math.cos(a)));R_=.98;o.append((obox(e*R_*math.cos(math.pi/nb)+V((0,s*.255,0)),g,(0,1,0),e,R_*math.sin(math.pi/nb)+.03,.028,.055),m2,nb+j))
    o.append((([(x,z,y) for x,y,z in B.lathe(0,0,[(.19,-.36),(.21,-.33),(.21,.33),(.19,.36)],16)[0]],[q[::-1] for q in B.lathe(0,0,[(.19,-.36),(.21,-.33),(.21,.33),(.19,.36)],16)[1]]),m2,-1));o.append((B.tube((0,-1.15,0),(0,1.15,0),.075,n=14),m2,-1));return o
def wheel():
    """the whole turning wheel as one object"""
    k=K();r=random.Random(2);at=[]
    for p,m,j in wheelparts():k.add(p,m);at+=[r.random()]*len(p[0])
    o=k.build('chakram');q=o.data.attributes.new('rnd','FLOAT','POINT');q.data.foreach_set('value',np.array(at,np.float32));b=o.modifiers.new('b','BEVEL');b.width=.008;b.segments=1;return o
def spin(o,n,w,a0=0.,ks=None):
    """turns so that the planks go down on the +x side. w in degrees a frame; ks=[(frame,angle)] instead"""
    for f in(range(1,n+2) if not ks else []):o.rotation_euler=(0,math.radians(a0+w*(f-1)),0);o.keyframe_insert('rotation_euler',frame=f)
    for f,a in ks or []:o.rotation_euler=(0,math.radians(a),0);o.keyframe_insert('rotation_euler',frame=int(f))
TU=[-.60+.322*k for k in range(7)]                     # the seven steps of the gallery, metres from the axle
tz=lambda u:math.sqrt(max(0.,RW*RW-u*u))
def gallery(z0=-4.,lamps=False):
    """bamboo and wood stand on both sides of the wheel; origin = axle. Steps outside the planks, rails for the hands"""
    k=K();bm=PL('bamb','#a5834a',.5,bump=.2,scale=10);wd=woodw('galw',('#54331f','#7a4e2e','#a37448'));rp=D.ropem()
    for s in(-1,1):
        for u in TU:k.add(B.box(u,s*.44,tz(u)-.055,.26,.27,.045),wd)
        pu=[TU[0]-.32]+TU+[TU[-1]+.22,TU[-1]+.42];zz=lambda u:tz(u) if u<1.5 else tz(1.5)-(u-1.5)*1.6
        for y,dz,r in((s*.34,-.10,.036),(s*.55,-.10,.036),(s*.72,.98,.026)):
            for a,b in zip(pu,pu[1:]):k.add(B.tube((a,y,zz(a)+dz),(b,y,zz(b)+dz),r,n=8),bm)
        for u in(TU[0]-.30,TU[1],TU[3],TU[5],TU[6]+.22):
            k.add(B.tube((u,s*.72,zz(u)+1.08),(u+.04,s*.72,z0),.038,.05,8),bm);k.add(B.tube((u,s*.72,zz(u)-.10),(u,s*.30,zz(u)-.10),.030,n=7),bm)
            for z in(zz(u)-.10,zz(u)+.96):k.add(B.tube((u,s*.72,z-.05),(u,s*.72,z+.05),.060,n=8),rp)
        for a,b in((TU[0]-.3,TU[3]),(TU[3],TU[6]+.2)):k.add(B.tube((a,s*.74,-1.4),(b,s*.74,zz(b)-.3),.026,n=7),bm)
        k.add(B.box(0,s*1.0,-4.,.20,.20,4.02),wd);k.add(B.box(0,s*1.0,.02,.34,.26,.12),wd)
    for u in TU[:-1]+[TU[-1]+.22]:pass
    pu=[TU[0]-.34]+TU+[TU[-1]+.2]
    for a,b in zip(pu,pu[1:]):k.add(B.tube((a-.14,0,tz(a)+1.02),(b-.14,0,tz(min(b,1.5))+1.02),.024,n=8),bm)
    for u in(TU[0]-.30,TU[3],TU[6]+.20):k.add(B.tube((u-.14,-.74,tz(min(u,1.5))+1.00),(u-.14,.74,tz(min(u,1.5))+1.00),.026,n=8),bm)
    return k.build('gallery')
def tread(P_,k,row,n,w,a0,at,f0=1,amp=1.,still=None):
    """one of the 14: step k (0..6) of the gallery, row -1/+1 (y side). The inner foot rides a plank down, lifts, takes the next. w degrees a frame, a0 as in spin; at = axle"""
    u=TU[k];th=math.degrees(math.acos(u/RW));z=tz(u);rt=V((at[0]+u,at[1]+row*.37,at[2]+z));P_.root.location=rt;P_.root.rotation_euler=(0,0,math.radians(-90));bpy.context.view_layer.update();L=local(rt.x,rt.y,rt.z,-90,P_.h);st=360/NB;I_,O_=('L','R') if row>0 else ('R','L');xi=1 if I_=='L' else -1;win=8.6;r=random.Random(k*7+row);lk=r.uniform(-.3,.3)
    def foot(a):a=math.radians(a);return V((at[0]+math.cos(a)*RW,at[1]+row*.125,at[2]+math.sin(a)*RW))
    def fn(p,i,m,t):
        ph=(th+win-(-(a0+w*i)))%st      # how far the next plank has gone past the top of this man's window
        if ph<2*win:g=foot(th+win-ph);up=0.;down=1
        else:q=(ph-2*win)/(st-2*win);e=S01(q);g=foot(th-win).lerp(foot(th+win+0.),e);up=.13*math.sin(math.pi*q);down=0
        pr=ph/st;b=math.sin(pr*TAU);p.loc=p.J['hips']+V((xi*.018*b,.045,-.055-.022*math.cos(pr*TAU)+min(0,(g.z-rt.z))*.35));p.set('hips',Rx(9),Ry(-2.5*b*xi));p.set('spine',Rx(9+2*b),Rz(3*b*xi));p.set('chest',Rx(4),Rz(3*b*xi))
        gl=L(g+V((.02,0,up)));p.leg(I_,V((gl.x,gl.y+.03,gl.z+.088)),Rx(-10+14*(1-down)),V((xi*.08,-1,.1)));p.leg(O_,V((-xi*.10,.03,p.J['foot'+O_].z+.0)),Rz(-xi*6),V((-xi*.14,-1,0)))
        h1=L((rt.x-.34,at[1]+row*.72,rt.z+.99+.0));h2=L((rt.x-.36,at[1]+row*.03,rt.z+1.03));fist(p,O_,h1,.85,(0,-1,.15),(0,-.5,-.8));fist(p,I_,h2+V((0,.02*k%2,0)),.85,(0,-1,.1),(0,-.5,-.8));p.look(V((lk+.25*math.sin(i*.05+k),-2.4,1.25)),.7);p.face(0,0,0,2*abs(b),3)
    act(P_,1,n,fn,.1);expr(P_,[(1,.25),(n,.4)]) if not P_.lod else None
def crew(n,w,a0,at,lod=(),who=None,skip=()):
    o=[];q=who or [CREW[(j*3+j//4)%8] for j in range(14)]
    for j in range(14):
        if j in skip:continue
        P_=person(q[j],lod=1 if j in lod else 0);tread(P_,j//2,-1 if j%2==0 else 1,n,w,a0,at);o.append(P_)
    return o
def trough(at,n,on=True,flowk=1.):
    """curved wooden channel under the wheel up to the top of the wall, then across it to the lake. Water in it runs to -x"""
    wd=woodw('trw',('#4a2c1a','#6e4528','#94683e'));x,y,z=at;R_=RW+.10;pts=[(x+math.cos(math.radians(a))*R_,z+math.sin(math.radians(a))*R_) for a in np.linspace(-80,-172,16)];lip=.16;pts+=[(x-R_+.02,z+.10),(x-R_-.22,lip+.08),(-1.9,lip-.02)];k=K()
    for (a,b),(c,d) in zip(pts,pts[1:]):
        e=V((c-a,0,d-b));L=e.length;e.normalize();g=V((-e.z,0,e.x));m=V(((a+c)/2,y,(b+d)/2));k.add(obox(m,e,(0,1,0),g,L/2+.01,.31,.022),wd)
        for s in(-1,1):k.add(obox(m+V((0,s*.31,0))-g*.15,e,(0,1,0),g,L/2+.01,.022,.19),wd)
    o=k.build('trough')
    if on:
        m=flow('trf',2.2,.7,emit=.08);q=[(a,y,b+.10) for a,b in pts[6:]];o2=ribbon('trw',q,.56,m,0.,5);run(m,n,2.4*flowk);a,b=V(q[-1]),V((-2.45,y,-.02));m2=flow('trp',2.6,.9,emit=.10);p_=[a.lerp(b,t)+V((0,0,.10*4*t*(1-t))) for t in np.linspace(0,1,10)];o3=ribbon('trfall',p_,[.56-.10*t for t in np.linspace(0,1,10)],m2,0.,5);run(m2,n,3.2*flowk);rg=np.random.default_rng(3);foamat(np.stack([rg.uniform(-3.0,-2.1,60),y+rg.uniform(-.4,.4,60),np.full(60,.01)],1),n,.055);D.spray((-2.4,y,.02),n,.012,50,(-.5,0,1.5),1.4,1,3,every=12,life=14)
    return o
# =====================================================================  tools and small things
def mallet():
    """big wooden mallet, same grip space as the kit's pick"""
    if 'malm' in bpy.data.meshes:return bpy.data.meshes['malm']
    k=K();w=woodw('malw',('#5a3a22','#86582f','#b08048'));k.add(B.lathe(0,0,[(.014,-.42),(.019,-.41),(.0165,-.3),(.0165,.50),(.018,.60)],12),w);k.add(B.tube((-.15,0,.60),(.25,0,.60),.085,n=16),w);[k.add(B.tube((x-.012,0,.60),(x+.012,0,.60),.090,n=16),PL('iron','#3a3430',.5,.7)) for x in(-.11,.21)];o=k.build('malm',True);o.data.set_sharp_from_angle(angle=.7);me=o.data;me.name='malm';bpy.data.objects.remove(o);return me
def hammer(P_,n,work,every=20):H.tool(P_,'pick','R');P_.tools['pick'].data=mallet();return H.dig(P_,1,n,work,every)
def basket(fill='sand',s=1.,hide=False):
    """cane basket R .24 with a heap in it; fill sand, clay, twigs or None"""
    k=K();c=PL('cane','#b98a44',.85,bump=1.,scale=34)
    for j in range(8):t=j/7;R_=.15+.10*t**.7;k.add(([(x,y,z+.02+.17*t) for x,y,z in D.torus(R_,.013,28,6)[0]],D.torus(R_,.013,28,6)[1]),c)
    k.add(B.lathe(0,0,[(.15,.01),(.24,.17),(.225,.17),(.14,.02)],24),c);r=random.Random(4)
    if fill=='sand':k.add(B.lathe(0,0,[(.23,.15),(.17,.22),(.08,.265),(.01,.275)],24),B.ground('sandf',('#b98a50','#d8b074','#efd09a'),5.,.5,.01))
    if fill=='clay':[k.add(B.ball(math.cos(a*2.4)*.12*math.sqrt(a/12),math.sin(a*2.4)*.12*math.sqrt(a/12),.19+.05*(1-a/12),.085,.075,.06,9,6),claym('bclay',cols=('#4a3128','#74503e','#9c7058'),wl=-9)) for a in range(13)]
    if fill=='twigs':[k.add(B.tube((r.uniform(-.2,.2),r.uniform(-.2,.2),.16),(r.uniform(-.34,.34),r.uniform(-.34,.34),r.uniform(.22,.42)),.008,.004,5),PL('tw%d'%(i%4),('#8a6a3a','#5f7a2c','#a98a52','#4a3520')[i%4],.9)) for i in range(60)]
    o=k.build('bask_'+str(fill),True);o.scale=(s,)*3;return B._hide(o) if hide else o
def grains(name='paddyg'):return PL(name,'#e0b040',.6,bump=.3,scale=60)
def measure():
    """wooden grain measure (a plain turned pot), rim up; origin at its bottom"""
    k=K();w=woodw('measw',('#3a2014','#5f3620','#8a5632'));k.add(B.lathe(0,0,[(.060,0),(.078,.006),(.085,.05),(.086,.14),(.090,.150),(.082,.152),(.078,.145),(.076,.03),(.02,.02)],30),w)
    for z in(.03,.125):k.add(([(a,b,c+z) for a,b,c in D.torus(.0865,.004,36,6)[0]],D.torus(.0865,.004,36,6)[1]),Q.P_('brassb','#c99a3c',.3) if 0 else X.brass())
    return k.build('measure',True)
def cordknots(k_=9,gap=.045,name='knots'):
    """a cord hanging along x with knots; knots are single objects so that one can be added"""
    o=sweep('kcord',[(-.10+i*.02,0,.004*math.sin(i*.8)-.02*math.sin(i/30*math.pi)) for i in range(31)],.0042,D.ropem(),8);ks=[]
    for i in range(k_):k=K();k.add(B.ball(0,0,0,.0125,.010,.0115,12,8),D.ropem());k.add(([(y,x,z) for x,y,z in D.torus(.011,.0038,18,6)[0]],D.torus(.011,.0038,18,6)[1]),D.ropem());q=k.build('knot',True);x=-.075+i*gap;q.location=(x,0,.004*math.sin((x+.1)/.02*.8)-.02*math.sin((x+.1)/.6*math.pi));q.parent=o;ks.append(q)
    return o,ks
def engine():
    """an early engine with a flywheel, a chimney and a pump pipe; about 2.4 m long along x, belt wheel to -y. returns (root, flywheel)"""
    R=empty('engine');k=K();b=PL('eblack','#1f2426',.42,.6);r_=PL('ered','#9a2f22',.5,.2);br=X.brass();gr=PL('egreen','#1f5a4a',.45,.3);k.add(B.tube((-1.0,0,.95),(.75,0,.95),.36,n=28),gr)
    for x in(-1.0,-.45,.1,.75):k.add(B.tube((x-.025,0,.95),(x+.025,0,.95),.375,n=28),br)
    k.add(B.tube((-1.06,0,.95),(-1.0,0,.95),.30,n=24),b);k.add(B.lathe(-.78,0,[(.12,1.25),(.11,2.35),(.17,2.42),(.17,2.50),(.11,2.52)],18),b);k.add(B.lathe(.30,0,[(.13,1.28),(.13,1.46),(.05,1.56)],16),br)
    for x in(-.8,.6):k.add(B.box(x,0,0,.16,.62,.66),b)
    k.add(B.box(0,0,-.08,2.3,.86,.12),b);k.add(B.tube((-.1,-.46,1.02),(.55,-.46,1.02),.095,n=16),br);k.add(B.tube((.55,-.46,1.02),(1.0,-.46,1.02),.028,n=8),PL('esteel','#c8ccd0',.25,.9));k.add(B.box(1.05,-.2,0,.14,.5,1.02),b);o=k.build('ebody',True);o.data.set_sharp_from_angle(angle=.6);o.parent=R
    k=K();v,f=D.torus(.52,.045,40,8);k.add(([(x,z,y) for x,y,z in v],[q[::-1] for q in f]),r_)
    for j in range(6):a=j*TAU/6;k.add(B.tube((0,0,0),(math.cos(a)*.5,0,math.sin(a)*.5),.030,.024,7),r_)
    k.add(B.tube((0,-.10,0),(0,.10,0),.085,n=14),b);w=k.build('fly',True);w.parent=R;w.location=(1.12,-.62,1.02);return R,w
def pipe(pts,r=.13,mat=None,name='pipe'):return sweep(name,smooth(pts,6),r,mat or PL('pipem','#3c4a4c',.45,.5),16)
def jet(name,a,b,r,n,on=None,speed=3.4,arc=.35):
    m=flow('jet'+name,2.6,.85,emit=.10);return D.pour(name,a,b,r,n,on or [(1,1.)],m,speed,arc)
def pettipara(at=(4.2,1.6),n=100,y=None,run_=True,roof=True):
    """the pump of today: a wooden barrel (para) in the ditch, a long open wooden box (petti) from it through the wall, a motor with a belt. Stream falls into the lake"""
    x,y=at;k=K();w=woodw('petw',('#5a3a24','#855634','#ad7c50'));bl=PL('motb','#1f6f8f',.4,.3);b=PL('eblack','#1f2426',.42,.6);z0=FIELD-.35;k.add(B.lathe(x,y,[(.44,z0),(.47,z0+.1),(.47,.42),(.44,.44),(.40,.44),(.40,z0)],28),w)
    for z in(z0+.3,-1.1,.15):k.add(([(a+x,b_+y,c+z) for a,b_,c in D.torus(.475,.018,36,6)[0]],D.torus(.475,.018,36,6)[1]),b)
    L=x+2.0;cx=(x-2.0)/2;[k.add(q,w) for q in(B.box(cx,y,.02,L,.60,.045),B.box(cx,y-.30,.02,L,.045,.40),B.box(cx,y+.30,.02,L,.045,.40))]
    k.add(B.tube((x,y,z0+.4),(x,y,1.15),.035,n=10),b);k.add(B.tube((x,y,.98),(x,y,1.10),.22,n=24),b);k.add(B.box(x,y+.02,.42,1.05,.10,.10),w)
    k.add(B.box(x+1.05,y,-2.4,.8,.9,2.9),w);k.add(B.tube((x+1.05,y-.02,.52),(x+1.05,y-.02,1.0),.24,n=22),bl);k.add(B.tube((x+1.05,y,1.0),(x+1.05,y,1.12),.10,n=16),b)
    for s in(-1,1):k.add(obox((x+.525,y+s*(.155),1.05),V((1.05,-s*.11,0)).normalized(),V((s*.11,1.05,0)).normalized(),(0,0,1),.53,.006,.035),b)
    if roof:
        for a in(-.7,1.7):
            for c in(-.9,.9):k.add(B.tube((x+a,y+c,-2.3),(x+a,y+c,2.35),.04,n=7),PL('bamb','#a5834a',.5,bump=.2,scale=10))
        for s in(-1,1):v,f=M.tiles(3.0,1.35,seed=2,rows=7);c_,s_=math.cos(.42),math.sin(.42);k.add(([(q[0]+x+.5,y+s*(q[1]*-c_)*-1,2.85+q[1]*s_+q[2]) for q in v],f),M.tilem())
    o=k.build('petti')
    if run_:
        m=flow('ptf',2.,.75,emit=.08);q=[(a,y,.28) for a in np.linspace(x,-2.0,24)];ribbon('ptw',q,.54,m,0.,5);run(m,n,2.6);a,b_=V(q[-1]),V((-2.75,y,-.02));m2=flow('ptp',2.6,.95,emit=.10);p_=[a.lerp(b_,t)+V((0,0,.14*4*t*(1-t))) for t in np.linspace(0,1,10)];ribbon('ptfall',p_,[.54-.10*t for t in np.linspace(0,1,10)],m2,0.,5);run(m2,n,3.4);rg=np.random.default_rng(3);foamat(np.stack([rg.uniform(-3.4,-2.4,60),y+rg.uniform(-.45,.45,60),np.full(60,.01)],1),n,.055);D.spray((-2.7,y,.02),n,.012,50,(-.6,0,1.6),1.4,1,3,every=12,life=14)
    return o
def khouse(c='#2f8f8c',seed=1,w=6.4,d=4.6,hh=2.7,pl=.62):
    """a small painted village house: plinth, steps, verandah posts, tiled roof. front to -y, front wall at y=0"""
    k=K();wm=B.ground('kw'+c,(c,c,c),.7,.25,.02,rough=.85) if 0 else PL('kw'+c,c,.85,bump=.3,scale=5);wt=PL('kwhite','#f1ebdc',.8);wd=PL('kdoor','#6a3a22',.65,bump=.4,scale=12);k.add(B.box(0,d/2-.5,-1.2,w+.5,d+1.7,1.2+pl),PL('kpl','#b8b0a0',.9,bump=.4,scale=6));k.add(B.box(0,d/2,pl,w,d,hh),wm)
    for i in range(3):k.add(B.box(0,-1.5-i*.28,-1.2,1.7,.30,1.2+pl-(i+1)*.18),PL('kpl','#b8b0a0',.9,bump=.4,scale=6))
    k.add(B.box(0,-.03,pl,1.05,.09,2.05),wt);k.add(B.box(0,-.06,pl,.88,.08,1.95),wd)
    for x in(-w*.31,w*.31):k.add(B.box(x,-.03,pl+.85,1.15,.09,1.15),wt);k.add(B.box(x,-.05,pl+.93,.98,.08,.98),PL('kwin','#28383c',.3));[k.add(B.box(x-.33+.22*i,-.08,pl+.93,.03,.05,.98),wt) for i in range(4)]
    an=math.radians(28);ov=1.35;zr=pl+hh+math.tan(an)*(d/2)+.10;L1=(d/2+ov)/math.cos(an)
    for sg in(1,-1):v,f=M.tiles(w+1.1,L1,seed=seed,rows=12);c_,s_=math.cos(an),math.sin(an);k.add(([(x*sg,d/2+sg*(y*c_),zr+y*s_+z) for x,y,z in v],f),M.tilem())
    k.add(B.tube((-w/2-.55,d/2,zr+.03),(w/2+.55,d/2,zr+.03),.08,n=10),M.tilem())
    for x in(-w/2,w/2):k.add(([(x-.08,0,pl+hh),(x-.08,d,pl+hh),(x-.08,d/2,zr-.05),(x+.08,0,pl+hh),(x+.08,d,pl+hh),(x+.08,d/2,zr-.05)],[(0,2,1),(3,4,5),(0,3,5,2),(1,2,5,4)]),wm)
    zv=zr-math.tan(an)*(d/2+ov-.15)-.12
    for x in(-w*.47,-w*.17,w*.17,w*.47):k.add(B.tube((x,-1.15,pl),(x,-1.15,zv),.075,n=10),wt)
    k.add(B.box(0,-1.15,zv,w+.7,.12,.12),wd);return B._hide(k.build('khouse%d'%seed))
def lantern(e=3.,s=1.,light=60):
    """oil lamp hung from a hook: brass bowl and a flame"""
    R=empty('lamp');k=K();k.add(B.lathe(0,0,[(.01,-.05),(.07,-.03),(.085,.01),(.07,.012),(.02,-.01)],20),X.brass());k.add(B.tube((0,0,.0),(0,0,.34),.005,n=6),PL('iron','#3a3430',.5,.7));o=k.build('lampb',True);o.parent=R;f=B.mesh('flm',*B.ball(0,-.03,.06,.022,.022,.055,10,8),PL('flame','#ffb040',.5,emit=14.),True);f.parent=R;R.scale=(s,)*3;l=bpy.data.lights.new('ll','POINT');l.color=(1,.55,.20);l.energy=0;l.shadow_soft_size=.08;q=B.link(bpy.data.objects.new('ll',l));q.parent=R;q.location=(0,-.05,.08);R['l']=1;return R,l,f
# =====================================================================  many fields
def warp(x,y):x=np.asarray(x,float);y=np.asarray(y,float);k=S(np.hypot(x-20,y),60,180);return x+k*(11*np.sin(y/90+.6)+6*np.sin((x+y)/55)),y+k*(10*np.sin(x/75+.3)+5*np.sin((x-y)/60))
def fields(n,boxes,lakemat=None,flood=(),palm=True,seed=3,main=None,wgrass=1.):
    """a lake full of walled fields: one sheet of water with holes, a wall round each hole, the field low inside. main: index of the detailed one (its inside is made by the caller)"""
    m=lakemat or lakem();run(m,n,1.);xs=sorted({*[q for b in boxes for q in b[:2]],*np.arange(-420,420,14.),-5000,-1500,-800,800,1500,5000});ys=sorted({*[q for b in boxes for q in b[2:]],*np.arange(-320,560,14.),-5000,-1500,-700,900,1800,6000});X_,Y=np.meshgrid(xs,ys);Wx,Wy=warp(X_,Y);nx=len(xs);f=[]
    for j in range(len(ys)-1):
        for i in range(nx-1):
            cx,cy=(xs[i]+xs[i+1])/2,(ys[j]+ys[j+1])/2
            if not any(a<cx<b and c<cy<d for a,b,c,d in boxes):a=j*nx+i;f.append((a,a+1,a+nx+1,a+nx))
    fastmesh('lake',np.stack([Wx,Wy,0*Wx],-1).reshape(-1,3),f,m);r=random.Random(seed);pp=[];cm=claym('clayg',wgrass);gm=[fieldm('fd%d'%i,.5,g,False) for i,g in enumerate((1.,.85,.35))];
    for i,(a,b,c,d) in enumerate(boxes):
        pt=rect(a,b,c,d,2.2,at=(0,0),near=26.,fine=.5,far=3.5);P_=np.stack(warp(pt[0][:,0],pt[0][:,1]),1);pt=(P_,pt[1],True);wallmesh(pt,'wl%d'%i,cm,rough=.09,sub=2)
        if i==main:continue
        gx,gy=np.meshgrid(np.linspace(a+1,b-1,18),np.linspace(c+1,d-1,18));gx,gy=warp(gx,gy);z=-.10 if i in flood else FIELD+.5;fastmesh('fl%d'%i,np.stack([gx,gy,0*gx+z],-1).reshape(-1,3),gridf(18,18),lakem('lakein',deep='#06383a',mid='#136a66',lo='#3f9a92') if i in flood else gm[r.choice((0,0,0,1,1,2))])
        if palm:
            for x,y,_ in along(pt,6.5,.2):
                if r.random()<.42:pp.append((x,y,.1))
    if pp:Q.palms(n,pp,0.,seed,1)
    return pp
