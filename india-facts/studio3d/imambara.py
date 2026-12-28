"""Bada Imambara, Lucknow: every model of the film. 1 unit = 1 m, z up.
THE HALL: its length runs along +y from the cut at y=0, x across, floor z=0. 49.4 long, 16.3 wide, about 15 high (episodes/uttarpradesh-06-imambara/research.md).
THE FRONT: a second set, 80 m along x, facing -y, terrace at z=0 and garden 18 steps lower at z=G.
Not known and drawn as an idea: thickness of the vault (1.4 m), exact curve of the vault, number and height of the passages. No holy person or ritual object is shown."""
import sys,os,math,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,dholavira as D,icestupa as I,pamban as Q,thanjavur as J,people as H
from lib import V
from mathutils import Matrix,Quaternion
from mathutils.geometry import tessellate_polygon
from icestupa import K,Sh,N,keyval,fastmesh,gridf,fb,sweep,smooth
from pamban import Soup
from dholavira import act,lean,reach,local,kneel,squat,both,hold,Rx,Ry,Rz,S01,key
TAU=2*math.pi;PL=B.plain;G=-3.06
CREAM=('#a8895a','#d2b27c','#ead3a2');ROSE=('#7e3b2c','#a95540','#cb7f60');EMER=('#04301f','#0b5a36','#23804a');PIST='#8fae86';TURQ='#1c8c8f';GILT='#d59a34';LOAD='#ff3300'
# =====================================================================  materials
def lime(name='lime',cols=CREAM,reveal=.0,dirt=.40,bh=.11,rough=.86):
    """cream lime plaster with rain streaks; reveal 0..1 lets the rose lakhauri brick show through"""
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();u,w,tp,z=D._uv(s,p);n=s.noise(p,.42,7,.6);g=s.noise(p,5,6,.62);st=s.noise(s.vec(u*1.1,z*.10,0.),.9,7,.64);c=s.ramp(n*.42+g*.22+st*.36,(.34,cols[0]),(.50,cols[1]),(.64,cols[2]));c=s.mix(st.ss(.54,.74)*dirt,c,s.mix(1.,c,'#8d7257','MULTIPLY'));b=g*.35+n*.5
    if reveal:
        r=w/bh;row=r._('FLOOR');q=u/(bh*2.3)+(row*.5).fr();fq=q.fr();fr_=r.fr();e=((fq.min(1.-fq))*2.3).min(fr_.min(1.-fr_));jt=e.ss(.17,.05);op=(n*.65+g*.35).ss(.64-reveal*.3,.66-reveal*.3)*(1.-tp);bc=s.ramp(s.noise(s.vec((q._('FLOOR'))*7.7,row*3.1,0.),1.,1,.5),(.3,ROSE[0]),(.5,ROSE[1]),(.7,ROSE[2]));bc=s.mix(jt*.7,bc,'#c9a883');c=s.mix(op,c,bc);b=b-op*.6-op*jt*.7
    s.set(Base_Color=c,Roughness=rough,Specular_IOR_Level=.25);s.bump(b,.45,.03);return s.done()
def lakh(name='lakh',bw=.40,bh=.12,cols=ROSE):return D.masonry(name,cols,bw,bh,.022,.7,.88,.25)
def conc(name='conc',front=False,y=False,sc=5.):
    """coarse lime concrete: broken brick in lime. With front=True the value 'front' (0 foot .. 1 crown, attribute s) shows how far it is laid; 'wet' 1 = fresh and dark"""
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();v=s.node('ShaderNodeTexVoronoi',feature='F1');s.nt.links.new(p,v.inputs['Vector']);v.distance='CHEBYCHEV';v.inputs['Scale'].default_value=sc;d=N(s.nt,v.outputs['Distance']);cs=s.node('ShaderNodeSeparateColor');s.nt.links.new(v.outputs['Color'],cs.inputs[0]);r=N(s.nt,cs.outputs[0]);r2=N(s.nt,cs.outputs[1]);n=s.noise(p,7,6,.65);wet=s.val('wet',0.);sz=r2*.20+.24;ch=(d+(n-.5)*.22).ss(sz,sz-.05)*r.gt(.22);lm=s.ramp(n,(.35,'#b79a6c'),(.65,'#ecd9ae'));bk=s.ramp(r,(.3,ROSE[0]),(.6,ROSE[1]),(1.,ROSE[2]));c=s.mix(ch,lm,bk);c=s.mix(wet,c,s.mix(1.,c,'#75706a','MULTIPLY'));s.set(Base_Color=c,Roughness=.92-wet*.35,Specular_IOR_Level=.3)
    if front:
        a=s.attr('s');f=s.val('front',2.);s.set(Alpha=(a+(n-.5)*.03).lt(f))
    s.bump(ch*.7+n*.5,.8,.04);return s.done()
def skin(name='skin'):
    """the smoothed upper face of the coat: 'wet' 1 dark and shiny, 0 pale cream; 'front' as in conc"""
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();n=s.noise(p,.5,7,.62);g=s.noise(p,8,6,.64);wet=s.val('wet',0.);w=((wet*1.5-.25)+(n-.5)*.9).ss(0.,.55);dry=s.ramp(n*.6+g*.4,(.36,'#ab8c5b'),(.52,'#c9ad7a'),(.66,'#dcc698'));wc=s.ramp(g*.5+n*.5,(.38,'#5c4e41'),(.62,'#8a7762'));v=s.node('ShaderNodeTexVoronoi',feature='F1');v.distance='CHEBYCHEV';s.nt.links.new(p,v.inputs['Vector']);v.inputs['Scale'].default_value=6.;cs=s.node('ShaderNodeSeparateColor');s.nt.links.new(v.outputs['Color'],cs.inputs[0]);fk=(N(s.nt,v.outputs['Distance'])+(g-.5)*.3).ss(.24,.18)*N(s.nt,cs.outputs[0]).gt(.55);dry=s.mix(fk*.75,dry,'#b56a50');wc=s.mix(fk*.7,wc,'#6a3528');s.set(Base_Color=s.mix(w,dry,wc),Roughness=.88-w*.5,Specular_IOR_Level=.35);s.bump(g*.7+n*.4,.6,.03);return s.done()
def mudm(name='mould',axis=2):
    """rough brick and mud: rows of thin brick with thick wet mud. 'top' = how high (axis 2) or from where on (axis 1) it stands"""
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();x,y,z=s.xyz(p);u,w,tp,_=D._uv(s,p);n=s.noise(p,1.1,6,.62);g=s.noise(p,9,5,.62);r=w/.085+(n-.5)*.7;row=r._('FLOOR');q=u/.25+(row*.5).fr()+(row*17.3).sin()*.3;fq=q.fr();fr_=r.fr();e=((fq.min(1.-fq))*2.4).min(fr_.min(1.-fr_));jt=(e+(g-.5)*.25).ss(.26,.12);wn=s.node('ShaderNodeTexWhiteNoise',noise_dimensions='2D');s.nt.links.new(s.vec(q._('FLOOR'),row,0.),wn.inputs['Vector']);bc=s.ramp(N(s.nt,wn.outputs[0]),(.1,'#83402c'),(.5,'#a9583c'),(.9,'#c27850'));mc=s.ramp(n*.5+g*.5,(.38,'#4a3322'),(.62,'#7a5a3c'));c=s.mix(jt,bc,mc);s.set(Base_Color=c,Roughness=.9)
    s.bump(jt*-.9+g*.5,.9,.05);return s.done()
def paint(name='paint',NU=6.,PY=3.1):
    """the painted plaster of the vault: turquoise ribs with gilt lines, pistachio panels with a white stucco flower. u, v = metres along the curve and along the hall"""
    if name in B._M:return B._M[name]
    s=Sh(name);u=s.attr('u');v=s.attr('v');p=s.pos();n=s.noise(p,.7,6,.6);g=s.noise(p,5,5,.6);a=(u*NU).fr();b=(v/PY).fr();ua=(a-.5)*2.9;vb=(b-.5)*PY;du=1.45-ua.abs();dv=PY/2-vb.abs();e=du.min(dv);rib=e.lt(.17);ln=(e-.24).abs().lt(.035);r=(ua*ua+vb*vb).sqrt();th=vb._('ARCTAN2',ua);pet=(th*8.).cos()*.10+.62;fl=(r-pet).abs().lt(.045);fl2=r.lt(.20);ring=(r-.92).abs().lt(.03);di=((ua.abs()+vb.abs())-1.55).abs().lt(.035)
    c=s.mix(n*.6+g*.4,'#7c9c74','#b4c79a');c=s.mix(r.lt(.90),c,s.mix(n,'#d9be86','#efdcae'));c=s.mix((fl+ring).min(1.),c,'#b9812c');c=s.mix(fl2,c,TURQ);c=s.mix(di*r.gt(.95),c,'#f0e2bd');c=s.mix(rib,c,s.mix(n,'#e2c990','#f2e0b4'));c=s.mix(ln,c,'#b9812c');c=s.mix(e.lt(.06),c,TURQ);c=s.mix(n.ss(.55,.75)*.45,c,s.mix(1.,c,'#a88f70','MULTIPLY'));s.set(Base_Color=c,Roughness=.7,Specular_IOR_Level=.3);s.bump((rib+fl+ring+fl2+di).min(1.)+g*.2,.5,.03);return s.done()
def floorm(name='floor'):
    """cream and rose stone squares with a soft polish"""
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();x,y,z=s.xyz(p);n=s.noise(p,.8,7,.6);g=s.noise(p,6,5,.6);a=x/.82+.5;b=y/.82;f=((a._('FLOOR')+b._('FLOOR'))*.5).fr().gt(.25);af,bf=a.fr(),b.fr();e=(af.min(1.-af)).min(bf.min(1.-bf));c=s.mix(f,s.ramp(n*.6+g*.4,(.36,'#b9995f'),(.62,'#dcc18c')),s.ramp(n*.6+g*.4,(.36,'#7b3f30'),(.62,'#a4614a')));c=s.mix(e.lt(.018),c,'#5e4630');s.set(Base_Color=c,Roughness=.30+g*.25,Specular_IOR_Level=.45);s.bump(e.ss(.03,.0)*-1.+g*.1,.3,.01);return s.done()
def pavem(name='pave'):return D.masonry(name,('#8a7048','#b89a66','#d6bc88'),.92,.46,.03,.5,.8,.35)
def under(name='under'):
    """raw underside of the vault: lime that still shows the rows of the brick mould"""
    if name in B._M:return B._M[name]
    s=Sh(name);u=s.attr('u');v=s.attr('v');p=s.pos();n=s.noise(p,.6,7,.62);g=s.noise(p,6,6,.64);r=u*96.+(n-.5)*.8;row=r._('FLOOR');q=v/.42+(row*.5).fr();fq,fr_=q.fr(),r.fr();e=((fq.min(1.-fq))*2.4).min(fr_.min(1.-fr_));jt=(e+(g-.5)*.2).ss(.22,.08);wn=s.node('ShaderNodeTexWhiteNoise',noise_dimensions='2D');s.nt.links.new(s.vec(q._('FLOOR'),row,0.),wn.inputs['Vector']);w=N(s.nt,wn.outputs[0]);c=s.ramp(n*.6+g*.32+w*.08,(.34,'#a08053'),(.50,'#cdae7a'),(.66,'#e6cf9f'));c=s.mix(jt*.34,c,'#7a5a3a');c=s.mix(w.gt(.95)*.5,c,'#b56a4c');s.set(Base_Color=c,Roughness=.9);s.bump(jt*-.8+g*.5+w*.3,.8,.04);return s.done()
def earthm():return B.ground('sitem',('#8a6040','#b08258','#cda679'),.5,.7,.05,fine=10)
def lawnm(name='lawnm'):
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();n=s.noise(p,.12,6,.6);g=s.noise(p,2.4,7,.68);h_=s.noise(p,22,4,.7);c=s.ramp(n*.35+g*.35+h_*.30,(.36,'#04351f'),(.50,'#0d6a38'),(.64,'#3a9a45'));s.set(Base_Color=c,Roughness=.85,Specular_IOR_Level=.2);s.bump(h_*.8+g*.5,.8,.05);return s.done()
def leafy(name='hedge',cols=EMER,sc=5.):
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();n=s.noise(p,sc,6,.7);g=s.noise(p,sc*.2,4,.6);s.set(Base_Color=s.ramp(n*.7+g*.3,(.38,cols[0]),(.52,cols[1]),(.66,cols[2])),Roughness=.8,Specular_IOR_Level=.25);s.bump(n,1.,.12);return s.done()
def wood():return Q.wood()
def paper():
    if 'paper' in B._M:return B._M['paper']
    s=Sh('paper');p=s.node('ShaderNodeTexCoord').outputs['Object'];n=s.noise(p,6,6,.6);g=s.noise(p,60,4,.6);s.set(Base_Color=s.ramp(n*.7+g*.3,(.35,'#cfae74'),(.65,'#ecd6a4')),Roughness=.9);s.bump(g,.2,.002);return s.done()
def ink():return PL('ink','#2a1710',.8)
def glow(name,c,e):return D and (B._M.get(name) or _glow(name,c,e))
def _glow(name,c,e):
    s=Sh(name);s.set(Base_Color=(0,0,0,1),Specular_IOR_Level=0.,Roughness=1.,Emission_Color=c,Emission_Strength=s.val('e',e));return s.done()
def ghostm(name='ghost',c='#ff8a4a',a=.42):
    """see-through: what is NOT there. value 'a' fades it"""
    if name in B._M:return B._M[name]
    s=Sh(name);l=s.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.4;f=N(s.nt,l.outputs['Facing']);k=s.val('a',a);s.set(Base_Color=c,Emission_Color=c,Emission_Strength=.75,Roughness=1.,Specular_IOR_Level=0.,Alpha=((1.-f)*.0+f*.75+.30)*k);s.m.surface_render_method='BLENDED';return s.done()
# =====================================================================  shapes
def cusp(w,h,lobes=9,zs=.56,d=None,pt=1.12,k=5):
    """a scalloped (cusped) pointed arch, width w, height h: points from the left foot over the top to the right foot, (u,z)"""
    a=w/2;s0=h*zs;r=h-s0;d=d if d is not None else w*.052;n=lobes*k;P=[]
    t=np.linspace(0,1,n+1);x=-a*np.cos(np.pi*t);z=r*(1-np.abs(np.cos(np.pi*t))**2.05)**(1/2.)*(1-.0*t);z=z*(1-.10*np.sin(np.pi*t))+r*.10*np.sin(np.pi*t)**7*1.0;z=np.clip(z,0,None);z*=r/max(z.max(),1e-6)
    dx=np.gradient(x);dz=np.gradient(z);L=np.hypot(dx,dz)+1e-9;s=np.cumsum(np.hypot(np.diff(x,prepend=x[0]),np.diff(z,prepend=z[0])));s/=s[-1];o=d*(1-np.abs(np.sin(np.pi*lobes*s))**.75);x=x+dz/L*o;z=z-dx/L*o
    for q,y in zip(x,z):P.append((float(max(-a,min(a,q))),float(s0+max(0,y))))
    return [(-a,0.)]+P+[(a,0.)]
def faces(loops):return [tuple(t) for t in tessellate_polygon([[V((a,b,0)) for a,b in l] for l in loops])]
def panel(S,outer,holes,w0,w1,M,m=(0,1,0)):
    """a slab with holes: outline and holes in (u,z), from depth w0 to w1; M(u,w,z)->world. m = materials of (faces, reveals of the holes, outer edge)"""
    L=[outer]+list(holes);F=faces(L);pts=[p for l in L for p in l]
    for w in(w0,w1):S.add([M(a,w,b) for a,b in pts],np.array(F),m[0])
    for i,l in enumerate(L):
        n=len(l);v=[M(a,w0,b) for a,b in l]+[M(a,w1,b) for a,b in l];S.add(v,np.array([(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]),m[2] if i==0 else m[1])
def arcade(u0,u1,z0,z1,arches):
    """outline of a wall with open arches standing on its lower edge. arches=[(centre,width,height)]"""
    P=[(u0,z1),(u0,z0)]
    for c,w,h in sorted(arches):P+=[(c+a,z0+b) for a,b in cusp(w,h)]
    return P+[(u1,z0),(u1,z1)]
def shift(l,c,z):return [(a+c,b+z) for a,b in l]
MY=lambda x0,s=1:(lambda u,w,z:(x0+s*w,u,z))        # wall along y; depth goes away from the hall
MX=lambda y0,s=1:(lambda u,w,z:(u,y0+s*w,z))        # wall along x; depth goes away from the camera
# =====================================================================  the hall
A,ZS,RISE,TV,LEN=8.15,8.8,6.2,1.4,49.4                 # half width, foot of the vault, rise, thickness, length
X1,X2,X3=11.05,19.2,22.1;ZT=17.6                       # inner wall, veranda, outer wall, terrace
def curve(a=A,b=RISE,n=48,z=ZS):return [(-a*math.cos(math.pi*i/n),z+b*math.sin(math.pi*i/n)) for i in range(n+1)]
BAY=LEN/8
def bays():return [BAY*(i+.5) for i in range(8)]
PASS=[(12.0,9.7),(14.15,9.7),(16.3,9.7),(18.45,9.7),(20.5,9.7),(10.7,12.4),(12.85,12.4),(15.0,12.4),(17.15,12.4),(19.3,12.4),(9.6,15.05),(11.75,15.05),(13.9,15.05),(16.05,15.05),(18.2,15.05),(20.35,15.05)]
def passhole(x,z,w=1.0,h=1.95):return [(x-w/2,z),(x+w/2,z),(x+w/2,z+h*.72),(x+w*.3,z+h*.93),(x,z+h),(x-w*.3,z+h*.93),(x-w/2,z+h*.72)]
def ring(L=LEN,y0=0.,mats=None,name='vault',ks=None,n=64):
    """the vault itself, as one shell. attributes: s 0 at the foot .. 1 at the crown, u and v in metres for the painting. materials: cut face, underside, top"""
    a=np.array(curve(n=n));b=np.array(curve(A+TV*1.1,RISE+TV,n));ys=np.linspace(y0,y0+L,max(2,int(L/2.2)+1));S=Soup();at=dict(s=[],u=[],v=[]);sv=np.array([1-abs(2*i/n-1) for i in range(n+1)]);ul=np.linspace(0,1,n+1)
    def add(v,f,m,s_,u_,v_):S.add(v,f,m);at['s'].append(s_);at['u'].append(u_);at['v'].append(v_)
    for c,m in((a,1),(b,2)):v=np.array([(p[0],y,p[1]) for y in ys for p in c]);add(v,gridf(n+1,len(ys)),m,np.tile(sv,len(ys)),np.tile(ul,len(ys)),np.repeat(ys,n+1))
    for y in(y0,y0+L):v=np.array([(p[0],y,p[1]) for c in(a,b) for p in c]);add(v,gridf(n+1,2),0,np.tile(sv,2),np.tile(ul,2),np.zeros(2*n+2))
    v=np.concatenate(S.v);f=np.concatenate(S.f);o=fastmesh(name,v,f,mats or [conc(),paint(),skin()],False,{k:np.concatenate(q) for k,q in at.items()},np.concatenate(S.m));me=o.data;sm=np.concatenate(S.m)>0
    if len(me.polygons)==len(sm):me.polygons.foreach_set('use_smooth',sm)
    return o
def cutb():return lakh('cutbrick',.40,.12,('#743a2b','#9a563f','#bb7d5f'))
def body(L=LEN,y0=0.,passages=True,sides=(-1,1),mats=None,name='mass',ver=True,crown=True):
    """all masonry above the side walls: spandrels, vaults of the verandas, terrace; the passages run through it"""
    ex=curve(A+TV*1.1-.02,RISE+TV-.02,40);vz=curve(4.075,2.2,18,6.0);S=Soup();out=[]
    for s in sides:
        e=[(s*abs(p[0]),p[1]) for p in ex[20:]] if s>0 else [(-abs(p[0]),p[1]) for p in ex[20:]]            # crown -> foot
        P=[(0,ZT)]+[(q[0],q[1]) for q in e]+[(s*(A+TV*1.1-.02),ZS),(s*A,ZS),(s*A,6.0)]+[(s*X1,6.0)]
        P+=[(s*(15.125+p[0]),p[1]) for p in vz[1:-1]] if ver else []
        P+=[(s*X2,6.0),(s*X3,6.0),(s*X3,ZT)]
        ho=[passhole(s*x,z) for x,z in PASS] if passages else [];panel(S,P,ho,y0,y0+L,lambda u,w,z:(u,w,z),(0,1,2))
    return S.obj(name,mats or [cutb(),lime('passw',('#8e6f45','#bd9a62','#d9bc84')),lime()])
def sidewall(s,L=LEN,inner=True,arches=True,mats=None,trim=True,name='wall'):
    """one long wall with cusped arches: between hall and veranda (inner) or towards the garden"""
    S=Soup();x0,x1=(A,X1) if inner else (X2,X3);n=int(round(L/BAY));ar=[(BAY*(i+.5),3.9,5.55) for i in range(n)] if arches else [];panel(S,arcade(0,L,0,6.0,ar),[],0,x1-x0,MY(s*x0,s),(0,1,0));o=S.obj(name,mats or [lime(),lime(),cutb()])
    return o
def trimhall(s,L=LEN):
    """what decorates a long wall inside: frames round the arches, a row of blind cusped niches, two cornices"""
    S=Soup();x=s*A;n=int(round(L/BAY));f=lambda u,w,z:(x-s*w,u,z)
    for i in range(n):
        c=BAY*(i+.5);fr=[(c-2.6,0),(c-2.6,5.98),(c+2.6,5.98),(c+2.6,0)];ar=cusp(4.15,5.75);panel(S,[(c-2.62,5.95)]+[(c-2.62,0)]+[(c+a,b) for a,b in ar]+[(c+2.62,0),(c+2.62,5.95)],[],.0,.10,f,(1,1,1));panel(S,[(c-2.45,.0),(c-2.45,5.78),(c+2.45,5.78),(c+2.45,.0),(c+2.28,.0),(c+2.28,5.6),(c-2.28,5.6),(c-2.28,.0)],[],.10,.15,f,(2,2,2))
        for q in(-1,1):S.add([f(c+q*1.75+.30*math.cos(a)*r,.16,5.02+.30*math.sin(a)*r) for a in np.linspace(0,TAU,17)[:-1] for r in(1.,)],np.array([(0,j,j+1) for j in range(1,15)]),4)
        for j in range(3):
            u=c+(j-1)*2.02;h=shift(cusp(1.35,1.75,7),u,6.62);S.add([f(a,.03,b) for a,b in h],np.array(faces([h])),3)
    ho=[shift(cusp(1.35,1.75,7),BAY*(i+.5)+(j-1)*2.02,6.62) for i in range(n) for j in range(3)];panel(S,[(0,6.42),(0,8.55),(L,8.55),(L,6.42)],ho,.0,.16,f,(1,4,1))
    for z,h,d,m in((6.0,.16,.30,1),(6.16,.10,.38,2),(6.26,.16,.22,1),(8.55,.12,.24,2),(8.67,.15,.42,1),(8.82,.09,.50,4),(0,.32,.17,5)):S.add([f(u,w,zz) for u in(0,L) for w in(0,d) for zz in(z,z+h)],np.array([(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)]),m)
    return S.obj('trim',[lime(),lime('limei',('#c8a566','#e3c78f','#f2dfb2'),dirt=.2),PL('gilt',GILT,.4,.35),PL('pist',PIST,.8),PL('turq',TURQ,.7),PL('dado','#8e4735',.6)])
def endwall(y=LEN,raw=False):
    """far end: one great arch into the eight-sided room, small windows above"""
    S=Soup();e=curve(A+.02,RISE+.02,40);P=[(-A-.02,0)]+[(c,d) for c,d in cusp(5.6,7.6,11)]+[(A+.02,0)]+[(-p[0],p[1]) for p in e];ho=[shift(cusp(1.5,2.4,7),x,9.6) for x in(-3.4,0,3.4)];panel(S,P,ho,0,1.4,MX(y),(0,1,0));f=lambda u,w,z:(u,y-w,z);panel(S,[(-3.6,0),(-3.6,8.6),(3.6,8.6),(3.6,0),(3.35,0),(3.35,8.35),(-3.35,8.35),(-3.35,0)],[],0,.12,f,(2,2,2)) if not raw else None
    for z,h,d,m in() if raw else ((8.8,.15,.36,1),(8.95,.09,.44,3)):S.box(0,y-d/2,z,2*A,d,h,m=m)
    o=S.obj('end',[lakh('lakhin',.36,.11)]*4 if raw else [lime('limei',('#c8a566','#e3c78f','#f2dfb2'),dirt=.2),lime(),PL('gilt',GILT,.4,.35),PL('turq',TURQ,.7)]);w=B.mesh('glowback',[(-A,y+1.9,0),(A,y+1.9,0),(A,y+1.9,14),(-A,y+1.9,14)],[(0,1,2,3)],glow('endlight','#ffdf9a',1.25));w.visible_shadow=False;return o
def domelet(S,x,y,z,r=.55,m=0,g=1):
    S.part(B.lathe(x,y,[(r*.95,z),(r*.95,z+r*.18),(r*.72,z+r*.24),(r*.72,z+r*.9),(r*1.05,z+r*1.0),(r*1.05,z+r*1.12),(r*.86,z+r*1.16),(r*1.02,z+r*1.5),(r*.98,z+r*1.9),(r*.7,z+r*2.35),(r*.34,z+r*2.7),(r*.10,z+r*2.95)],16),m);S.part(B.lathe(x,y,[(r*.10,z+r*2.9),(r*.18,z+r*3.05),(r*.06,z+r*3.2),(r*.13,z+r*3.35),(.01,z+r*3.8)],8),g)
def parapet(S,p0,p1,z,step=2.05,h=1.25,m=0,g=1,big=4):
    """pierced parapet with a small dome on every post"""
    a,b=V(p0),V(p1);d=b-a;L=d.length;d/=L;n=max(1,int(round(L/step)));f=lambda u,w,q:tuple(a+d*u+V((-d.y,d.x,0))*(w-.15)+V((0,0,q)));st=L/n
    for i in range(n):panel(S,[(i*st,z),(i*st,z+h),((i+1)*st,z+h),((i+1)*st,z)],[shift(cusp(st*.52,h*.72,5,d=.03,k=4),(i+.5)*st,z+h*.12)],0,.3,f,(m,m,m))
    for i in range(n+1):q=a+d*(i*st);domelet(S,q.x,q.y,z+h*.75,.62 if i%big==0 else .38,m,g)
def roofline(L=LEN,sides=(-1,1)):
    S=Soup()
    for s in sides:parapet(S,(s*(X3-.3),0,0),(s*(X3-.3),L,0),ZT)
    return S.obj('para',[lime(),PL('gilt',GILT,.4,.35)],True,.5)
def hall(painted=True,L=LEN,out=(-1,1),inn=(-1,1),mass=True,passages=True,trim=True,end=True,vault=True,roof=False,fl=True):
    """the whole hall, cut open at y=0"""
    r={}
    for s in inn:
        r['in%d'%s]=sidewall(s,L,mats=None if painted else [lakh('lakhin',.36,.11)]*3)
        if trim and painted:r['tr%d'%s]=trimhall(s,L)
    for s in out:r['out%d'%s]=sidewall(s,L,False)
    if mass:r['mass']=body(L,passages=passages)
    if vault:r['vault']=ring(L,mats=[conc(),paint() if painted else under(),skin()])
    if end:r['end']=endwall(L)
    if roof:r['para']=roofline(L)
    if fl:S=Soup();S.box(0,L/2-6 if 0 else L/2,-.5,2*X3,L,.5);r['floor']=S.obj('floor',floorm() if painted else pavem())
    return r
def mouldgrow(ks,mat=None,a=A-.04,b=RISE-.04,slope=.25,rough=.12,seed=1,L=LEN):
    """the mould as one mass whose top and front move: ks=[(frame, top height, y of the front)]"""
    nx,nv,nb=70,26,14;x=np.linspace(-a,a,nx);zc=ZS+b*np.sqrt(np.maximum(0,1-(x/a)**2))
    def pts(top,yf):
        zt=np.minimum(top,zc);v=np.linspace(0,1,nv)[:,None];X=np.tile(x,(nv,1));Z=v*zt[None];Y=yf+slope*Z+rough*fb(X*1.1,Z*1.1,o=4,s=seed)*2;F=np.stack([X,Y,Z],-1).reshape(-1,3);t=np.linspace(0,1,nb)[1:,None];Y2=Y[-1][None]*(1-t)+L*t;return np.concatenate([F,np.stack([np.tile(x,(nb-1,1)),Y2,np.tile(zt,(nb-1,1))],-1).reshape(-1,3)])
    o=fastmesh('mouldg',pts(ks[0][1],ks[0][2]),gridf(nx,nv+nb-1),mat or mudm(),True);o.data.polygons.foreach_set('use_smooth',[False]*len(o.data.polygons))
    if len(ks)>1:
        o.shape_key_add(name='Basis')
        for i,(f,top,yf) in enumerate(ks[1:],1):
            k=o.shape_key_add(name='k%d'%i);k.data.foreach_set('co',pts(top,yf).astype(np.float32).ravel())
            for g,_,_ in [ks[i-1]]:k.value=0;k.keyframe_insert('value',frame=int(g))
            k.value=1;k.keyframe_insert('value',frame=int(f))
            if i<len(ks)-1:k.value=0;k.keyframe_insert('value',frame=int(ks[i+1][0]))
        I.linear(o.data.shape_keys)
    return o
def mouldfill(L=LEN,a=A-.04,b=RISE-.04,name='mouldo',mat=None,y0=0.):
    c=curve(a,b,60);P=[(-a,0)]+c+[(a,0)];S=Soup();panel(S,P,[],y0,y0+L,lambda u,w,z:(u,w,z),(0,0,0));return S.obj(name,mat or mudm())
# =====================================================================  garden, front, gate
def prime():
    """emerald leaves and grass: must run before lib.trees() and tufts()"""
    for i,c in enumerate((('#05291a','#0e5a34','#3f8f4a'),('#083222','#146a3c','#55a050'),('#062c1e','#0f6038','#3a8a50'),('#0c3a22','#23753c','#6aa850'))):B.ground('leaf%d'%i,c,1.6,1.,.25)
    for i,c in enumerate(('#0f6a36','#2a8a42','#57a548')):PL('blade%d'%i,c,.8)
    B._M['cutstone']=B.ground('loadst',ROSE,3.,.6,.03)
def day(n=100,elev=36,az=232,strength=5.0,fill=.62,col=(1,.80,.55),top='#1f86a6',mid='#74c4c4',low='#ffe0a6',cloud=.50,drift=.10,amb=(.74,.74,.72,1)):
    prime();o=J.day(elev,az,strength,fill,top,mid,low,cloud,n,drift,col);nt=bpy.context.scene.world.node_tree;lp=[x for x in nt.nodes if x.type=='LIGHT_PATH'][0]
    for x in nt.nodes:
        if x.type=='MIX' and x.inputs[0].links and x.inputs[0].links[0].from_node==lp:x.inputs[6].default_value=amb
    return o
AIR=dict(D=2600,col='#e8cf9c',top=.80,e=.72)
def air():D.air(**AIR)
_T={}
def cypress(k=3):
    out=[];r=random.Random(4)
    for i in range(k):
        v,f=B.lathe(0,0,[(.10,0),(.12,.5),(.75,.7),(.98,1.8),(.90,3.4),(.62,5.2),(.30,6.8),(.03,7.9)],18);v=[tuple(V(p)*1+V((p[0],p[1],0))*.22*fbm1(p,i)) for p in v];out.append(B._hide(B.mesh('cyp%d'%i,v,f,leafy('cyp',('#032318','#0a4a2e','#1e6a3e'),7.),True)))
    return out
def fbm1(p,i):return math.sin(p[2]*5+i)*.5+math.sin(math.atan2(p[1],p[0])*5+p[2]*3)*.5
def lawn(z=0.,R=2600.):
    o=fastmesh('lawnp',np.array([(-R,-R,z),(R,-R,z),(R,R,z),(-R,R,z)]),np.array([(0,1,2,3)]),lawnm(),False);return o
def turf(cx,cy,R,z=0.,k=900,clear=(),seed=3,path=None):
    r=random.Random(seed);P=[]
    while len(P)<k:
        q=R*r.random()**.6;a=r.uniform(0,TAU);x,y=cx+math.cos(a)*q,cy+math.sin(a)*q
        if path and path[0]<x<path[1]:k-=1;continue
        if all(math.hypot(x-u,y-v)>d for u,v,d in clear):P.append((x,y,z-.02))
        else:k-=1
    B.scatter(B.tufts(5),P,'turf',.22,.5,seed)
def grove(pts,z=0.,seed=3,s=(1.2,2.0)):B.scatter(B.trees(4,5),[(x,y,z-.1) for x,y in pts],'grove',s[0],s[1],seed)
def treeline(y0,y1,x0,x1,k=60,z=0.,seed=4,s=(1.6,2.8),gap=None):
    r=random.Random(seed);P=[]
    for i in range(k):
        x=r.uniform(x0,x1)
        if gap and gap[0]<x<gap[1]:continue
        P.append((x,r.uniform(y0,y1)))
    grove(P,z,seed,s)
def hedge(x,y,w,d,h=.9,z=0.):return B.mesh('hedge',*B.box(x,y,z,w,d,h,.96),leafy())
def flowers(x0,x1,y,z=0.,seed=1,k=160,cols=('#e8a31c','#c92a4a','#f3e4c0'),w=.5,h=.35):
    r=random.Random(seed);ps=[B._hide(B.mesh('flw%d'%i,*B.ball(0,0,0,.055,n=8,m=5),PL('fl%d'%i,c,.7),True)) for i,c in enumerate(cols)];B.scatter(ps,[(r.uniform(x0,x1),y+r.uniform(-w,w),z+h+r.uniform(-.06,.10)) for _ in range(k)],'fl',.7,1.4,seed);hedge((x0+x1)/2,y,x1-x0,w*2,h,z)
def facade(W=80.5,arches=11,H1=17.4,z=0.,steps=True,mat=None,lit=True):
    """the front of the Imambara: rows of cusped arches, cornices, parapet of small domes"""
    M=[mat or lime('limef',reveal=.10),lime('limer',('#8b6a42','#b8925a','#d6b57c')),lime('limet',('#c8a566','#e0c48c','#f0dcae'),dirt=.25),PL('gilt',GILT,.4,.35),PL('niche','#8a4a38',.9),PL('turq',TURQ,.7)];S=Soup();b=(W-3.5)/arches;cx=[(i-(arches-1)/2)*b for i in range(arches)];ar=[(c,4.7 if abs(c)>b*1.4 else 5.2,6.9 if abs(c)>b*1.4 else 7.5) for c in cx]
    win=[shift(cusp(1.25,2.2,7),c+q,10.2) for c in cx for q in(-1.8,0,1.8)];panel(S,arcade(-W/2,W/2,0,H1,ar),win,0,1.3,MX(0),(0,1,0));f=lambda u,w,q:(u,-w,q)
    for c,w,h in ar:
        a=[(c+p,q) for p,q in cusp(w+.3,h+.18)];panel(S,[(c-3.25,8.45),(c-3.25,0)]+a+[(c+3.25,0),(c+3.25,8.45)],[],0,.14,f,(2,2,2));panel(S,[(c-3.05,0),(c-3.05,8.25),(c+3.05,8.25),(c+3.05,0),(c+2.88,0),(c+2.88,8.08),(c-2.88,8.08),(c-2.88,0)],[],.14,.22,f,(0,0,0))
        for q in(-1,1):S.add([f(c+q*2.2+.38*math.cos(t),.24,7.2+.38*math.sin(t)) for t in np.linspace(0,TAU,17)[:-1]],np.array([(0,j,j+1) for j in range(1,15)]),5)
        for q in(-1.8,0,1.8):h2=shift(cusp(1.5,2.4,7),c+q,10.12);panel(S,[(c+q-.86,9.95),(c+q-.86,12.75),(c+q+.86,12.75),(c+q+.86,9.95)],[h2],0,.12,f,(2,2,2))
        for q in(-2.4,-1.2,0,1.2,2.4):h3=shift(cusp(.85,1.7,5),c+q,14.3);S.add([f(p,.03,r_) for p,r_ in h3],np.array(faces([h3])),4);panel(S,[(c+q-.56,14.1),(c+q-.56,16.3),(c+q+.56,16.3),(c+q+.56,14.1)],[h3],0,.10,f,(2,2,2))
    for i in range(arches+1):x=(i-arches/2)*b;S.box(x,-.20,0,.62,.40,H1,m=2);S.box(x,-.28,0,.8,.56,.6,m=2)
    for z0,h,d,m in((8.7,.18,.6,2),(8.88,.16,1.15,0),(9.04,.10,.7,2),(13.1,.16,.55,2),(13.26,.14,.95,0),(16.7,.18,.6,2),(16.88,.2,1.2,0),(17.08,.32,.5,2)):S.box(0,-d/2+.02,z0,W+.6,d,h,m=m)
    parapet(S,(-W/2,-.15,0),(W/2,-.15,0),H1,2.33,1.35,0,3,3)
    for s in(-1,1):
        x=s*(W/2+.6);S.part(B.lathe(x,.6,[(2.0,-.1),(2.0,1.),(1.75,1.1),(1.75,8.7),(2.1,8.9),(2.1,9.1),(1.7,9.2),(1.7,13.1),(2.05,13.3),(1.65,13.5),(1.65,17.),(2.1,17.2),(2.1,17.5)],8,TAU/16),2);S.part(B.lathe(x,.6,[(1.5,17.5),(1.5,20.),(2.,20.2),(2.,20.4),(1.45,20.5),(1.75,21.2),(1.6,22.1),(.95,23.),(.3,23.7),(.05,24.1)],16),0);S.part(B.lathe(x,.6,[(.08,24.),(.22,24.4),(.06,24.7),(.15,25.),(.01,25.9)],8),3)
    S.box(0,9.4,0,W,.6,H1,m=0);S.box(0,5.3,9.0,W,8.2,.4,m=1);S.box(0,22,0,W-1,24,H1-.2,m=1)
    for c in cx:h4=[(c+p,q) for p,q in cusp(3.6,5.8)];S.add([(p,9.05,q) for p,q in h4],np.array(faces([h4])),4)
    o=S.obj('front',M);o.location=(0,0,z)
    if steps:
        T=Soup();T.box(0,20,G-.3,W+26,54,-G+.29,m=0)
        for i in range(18):T.box(0,-7.0-.36*(17-i)/1.-.18-.0,G+i*.17-.4,34,.40,.57,m=1)
        T.obj('terr',[lakh(),lime('steps',('#a88658','#c7a56e','#dcc08a'))])
    if lit:
        for c in cx[::3]:J_lamp((c,4.5,4.5+z),260,(1,.72,.38),1.)
    return o
def J_lamp(loc,e,col=(1,.62,.28),r=.15):return Q.lamp(loc,e,col,r)
def fish(S,x,y,z,s=1.,flip=1,m=0,m2=1):
    """the fish of Awadh: curved body, fins, forked tail, in raised plaster"""
    t=np.linspace(0,1,15);P=[(x+flip*s*(-1.35+2.35*q),y,z+s*(.95*math.sin(q*2.7+.05)-.25)) for q in t];r=[s*(.07+.52*math.sin(math.pi*min(1,.10+.92*q))**.8*(1-.45*(1-q)**2)) for q in t];n=14;v=[];f=[]
    for i,(p,q) in enumerate(zip(P,r)):
        a,b=P[max(0,i-1)],P[min(14,i+1)];d=V((b[0]-a[0],0,b[2]-a[2])).normalized();u=V((-d.z,0,d.x))
        for j in range(n):h=TAU*j/n;w=V(p)+u*(q*math.cos(h))+V((0,-.5*q*math.sin(h),0));v.append(tuple(w))
    for i in range(14):
        for j in range(n):f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    f+=[tuple(range(n)),tuple(range(14*n,15*n))];S.part((v,f),m);a=P[0]
    def fin(pts,mm):k=[(x_,y-.10*s,z_) for x_,z_ in pts]+[(x_,y+.10*s,z_) for x_,z_ in pts];q=len(pts);S.part((k,[tuple(range(q)),tuple(range(2*q-1,q-1,-1))]+[(i,(i+1)%q,q+(i+1)%q,q+i) for i in range(q)]),mm)
    X=lambda dx,dz:(a[0]+flip*s*dx,a[2]+s*dz);fin([X(.15,0),X(-.75,.75),X(-.42,.05),X(-.80,-.62)],m2);c=P[8];Y=lambda dx,dz:(c[0]+flip*s*dx,c[2]+s*dz);fin([Y(-.35,.38),Y(-.25,.85),Y(.35,.70),Y(.45,.30)],m2);fin([Y(-.2,-.38),Y(-.4,-.8),Y(.15,-.62),Y(.3,-.40)],m2)
    e=P[13];S.ball(e[0]-flip*s*.03,y-.20*s,e[2]+.10*s,.085*s,n=12,m=8,mat=m2);g=P[11];S.part(Q.ring((g[0],y-.03*s,g[2]),.33*s,.035*s),m2)
def gate(W=21.,z=0.,y=0.):
    """gateway with the pair of fish over a great cusped arch"""
    S=Soup();panel(S,arcade(-W/2,W/2,0,15.5,[(0,8.4,10.6)]),[shift(cusp(1.7,3.,7),s*7.6,z_) for s in(-1,1) for z_ in(1.6,6.4)],0,4.,MX(0),(0,1,0));f=lambda u,w,q:(u,-w,q);panel(S,[(-5.6,13.6),(-5.6,0)]+cusp(8.9,10.9)+[(5.6,0),(5.6,13.6)],[],0,.25,f,(2,2,2));panel(S,[(-5.3,0),(-5.3,13.3),(5.3,13.3),(5.3,0),(5.08,0),(5.08,13.08),(-5.08,13.08),(-5.08,0)],[],.25,.38,f,(0,0,0))
    for s in(-1,1):
        for z_ in(1.6,6.4,11.2):h2=shift(cusp(1.9,2.35 if z_>11 else 3.2,7),s*7.6,z_-.05);panel(S,[(s*7.6-1.3,z_-.3),(s*7.6-1.3,z_+min(3.6,2.6 if z_>11 else 3.6)),(s*7.6+1.3,z_+min(3.6,2.6 if z_>11 else 3.6)),(s*7.6+1.3,z_-.3)],[h2],0,.16,f,(2,2,2))
        h3=shift(cusp(1.7,2.2,7),s*7.6,11.2);S.add([f(p,.03,q) for p,q in h3],np.array(faces([h3])),5);fish(S,s*2.75,-.52,11.35,1.15,-s,3,4)
        S.box(s*6.15,-.2,0,.7,.5,15.5,m=2);S.part(B.lathe(s*(W/2+.3),1.,[(1.6,0),(1.6,.8),(1.35,.9),(1.35,15.5),(1.8,15.8),(1.8,16.1),(1.2,16.2),(1.2,18.4),(1.65,18.6),(1.2,18.8),(1.42,19.4),(1.25,20.2),(.7,20.9),(.05,21.6)],12),2)
    S.part(B.lathe(0,-.42,[(.02,12.5)],3),2) if 0 else None
    for z0,h,d,m in((13.9,.2,.7,2),(14.1,.2,1.3,0),(15.2,.3,.7,2)):S.box(0,-d/2,z0,W+1.,d,h,m=m)
    parapet(S,(-W/2,0,0),(W/2,0,0),15.5,2.1,1.35,0,6,2);o=S.obj('gate',[lime('limef',reveal=.10),lime('limer',('#8b6a42','#b8925a','#d6b57c')),lime('limet',('#c8a566','#e0c48c','#f0dcae'),dirt=.25),PL('fishg','#d99a2e',.4,.25),PL('fishf','#15807f',.5),PL('niche','#8a4a38',.9),PL('gilt',GILT,.4,.35)]);o.location=(0,y,z);return o
# =====================================================================  the maze
def mazeplan(nx,ny,seed=3,loops=.12):
    """walls of a maze on a grid; returns a set of open links"""
    r=random.Random(seed);seen={(0,0)};st=[(0,0)];op=set()
    while st:
        x,y=st[-1];q=[(x+a,y+b) for a,b in((1,0),(-1,0),(0,1),(0,-1)) if 0<=x+a<nx and 0<=y+b<ny and (x+a,y+b) not in seen]
        if not q:st.pop();continue
        w=r.choice(q);seen.add(w);op.add(frozenset(((x,y),w)));st.append(w)
    for x in range(nx):
        for y in range(ny):
            for w in((x+1,y),(x,y+1)):
                if w[0]<nx and w[1]<ny and r.random()<loops:op.add(frozenset(((x,y),w)))
    return op
def maze(nx=7,ny=11,cell=1.9,gap=1.0,hh=2.25,seed=3,z=0.,op=None,name='maze'):
    """narrow passages cut open from above: thick brick, cream plaster inside. returns (object, centre(i,j))"""
    op=op or mazeplan(nx,ny,seed);S=Soup();t=(cell-gap)/2;X=lambda i:(i-(nx-1)/2)*cell;Y=lambda j:j*cell
    for i in range(nx+1):
        for j in range(ny+1):S.box(X(i)-cell/2,Y(j)-cell/2,z,2*t,2*t,hh,m=0)
    for i in range(nx+1):
        for j in range(ny):
            if not(0<i<nx and frozenset(((i-1,j),(i,j))) in op):S.box(X(i)-cell/2,Y(j),z,2*t,gap+.004,hh,m=0)
    for i in range(nx):
        for j in range(ny+1):
            if not(0<j<ny and frozenset(((i,j-1),(i,j))) in op):S.box(X(i),Y(j)-cell/2,z,gap+.004,2*t,hh,m=0)
    S.box(0,(ny-1)*cell/2,z-.3,nx*cell+2*t,ny*cell+2*t,.3,m=1);o=S.obj(name,[mazem(z+hh),pavem()]);return o,lambda i,j:(X(i),Y(j),z),op
def mazem(top):
    """plaster on the sides, rose brick where the cut goes through"""
    k='mazem%d'%int(top*100)
    if k in B._M:return B._M[k]
    s=Sh(k);p=s.pos();u,w,tp,z=D._uv(s,p);x,y,_=s.xyz(p);n=s.noise(p,.9,6,.6);g=s.noise(p,7,5,.6);r=y/.13;row=r._('FLOOR');q=x/.32+(row*.5).fr();fq,fr_=q.fr(),r.fr();e=((fq.min(1.-fq))*2.4).min(fr_.min(1.-fr_));jt=e.ss(.2,.07);bc=s.ramp(s.noise(s.vec(q._('FLOOR')*7.7,row*3.3,0.),1.,1,.5),(.3,'#7a3a2a'),(.5,'#9c523c'),(.7,'#bb7656'));bc=s.mix(jt*.8,bc,'#e8c79a');c=s.ramp(n*.6+g*.4,(.36,'#a9824c'),(.5,'#cfaa6e'),(.64,'#e6c78e'));c=s.mix(z.ss(top-1.,top-2.2)*.45,c,'#6b4526');c=s.mix(tp,c,bc);s.set(Base_Color=c,Roughness=.88);s.bump(g*.4-jt*tp*.8,.5,.03);return s.done()
# =====================================================================  tools and small things
def bus(L=9.6):
    """a 9.6 m town bus: five in a row with small gaps are 49 m. Front towards -y, wheels on z=0"""
    S=Soup();W=2.45
    def b(y,z,w,l,h,m,x=0,t=1.):S.box(x,y,z,w,l,h,m=m,taper=t)
    b(0,.38,W,L,1.0,0);b(0,1.38,W+.02,L+.01,.14,1);b(0,1.52,W-.10,L-.08,1.0,2);b(0,2.52,W,L,.40,0,t=.96);b(0,2.92,W-.5,L-1.2,.12,1)
    for s in(-1,1):
        for i in range(8):b(-L/2+.10+i*(L-.2)/7,1.50,.10,.15,1.04,0,s*(W/2-.05))
        for y in(-L/2+1.9,L/2-2.5):S.part(B.tube((s*(W/2-.28),y,.47),(s*(W/2+.02),y,.47),.47,n=22),3);S.part(B.tube((s*(W/2),y,.47),(s*(W/2+.04),y,.47),.22,n=14),1)
        S.part(B.tube((s*.86,-L/2-.03,.82),(s*.86,-L/2+.02,.82),.15,n=16),4)
    b(-L/2+.01,1.42,W-.26,.10,1.12,2);b(-L/2-.05,.42,W*.94,.14,.24,5);b(-L/2-.012,.68,1.0,.05,.26,5);b(-L/2-.0,2.60,1.5,.06,.24,6);return S.obj('bus',[PL('busg','#0f7a5c',.35),PL('busc','#f3dfb0',.45),PL('bglass','#16323a',.12),PL('tyre','#17181a',.9),PL('lampg','#fff0b8',.2,emit=2.),PL('bump','#33383a',.6),PL('board','#e7a62c',.6)])
def cannon(split=False):
    """a field gun of the 1850s, muzzle towards -y, axle at y=0"""
    S=Soup();br=PL('gunb','#8a6a2a',.35,.75);ir=PL('ironb','#2f2b28',.55,.6);wd=PL('gunw','#4c5a3a',.75,bump=.3,scale=14);R=.72;v,f=B.lathe(0,0,[(.03,-1.0),(.10,-.96),(.06,-.86),(.19,-.78),(.21,-.70),(.185,-.3),(.175,.05),(.19,.08),(.16,.14),(.145,.9),(.17,.98),(.175,1.06),(.10,1.06),(.095,.9)],26);S.part(([(x,-z,y+1.02+.04*z) for x,y,z in v],f),0)
    S0=S;wh=[]
    for s in(-1,1):
        S=Soup() if split else S0
        x=s*.80;S.part([( [ (b[0]+x,b[1],b[2]+R) for b in q[0]],q[1]) for q in[Q.ring((0,0,0),R-.05,.055,'x',36,8)]][0],2);S.tube((x-.10,0,R),(x+.10,0,R),.12,n=16,m=2);S.part([( [ (b[0]+x,b[1],b[2]+R) for b in q[0]],q[1]) for q in[Q.ring((0,0,0),R+.005,.028,'x',36,6)]][0],1)
        for i in range(12):a=i*TAU/12;S.tube((x,0,R),(x,math.cos(a)*(R-.06),R+math.sin(a)*(R-.06)),.030,.024,8,2)
        if split:
            for a in S.v:a-=np.array([x,0,R],np.float32)
            o=S.obj('wheel',[br,ir,wd],True,.6);o.location=(x,0,R);wh.append(o);S=S0
        S.beams([(s*.24,-.35,.98)],[(s*.13,2.35,.20)],.11,.26,2)
    S.tube((-.95,0,R),(.95,0,R),.055,n=12,m=1);S.box(0,2.3,.08,.42,.35,.2,m=1);S.tube((-.3,0,1.02),(.3,0,1.02),.06,m=0,n=12);g=S.obj('gun',[br,ir,wd],True,.6)
    if split:
        for o in wh:o.parent=g
        return g,wh
    return g
def basket(fill='#caa878',R=.24,seed=1,name='bask'):
    """a cane basket heaped with lime and broken brick"""
    k=K();c=PL('cane','#b8853c',.85,bump=.8,scale=60);d=PL('cane2','#8a5c26',.9)
    for i in range(8):t=i/7;r=R*(.62+.38*t**.7);v,f=Q.ring((0,0,.015+.17*t),r,.013 if i<7 else .02,'z',30,6);k.add((v,f),c if i%2 else d)
    k.add(B.lathe(0,0,[(.01,.01),(R*.6,.012),(R*.98,.17),(R*.93,.165),(.01,.10)],24),d);r_=random.Random(seed);ms=(PL('lump1',fill,.95),PL('lump2','#a95540',.95),PL('lump3','#e6d3a6',.95))
    if fill:
        for i in range(34):a=i*2.4;q=R*.82*math.sqrt(i/34);s=r_.uniform(.028,.055);v,f=B.ball(math.cos(a)*q,math.sin(a)*q,.17+.075*(1-i/34),s,s*r_.uniform(.6,1),s*r_.uniform(.5,.9),7,5);k.add((v,f),ms[i%3])
    return k.build(name,False)
def brick(s=1.,name='brk',m=None):
    """lakhauri: a thin flat brick, 19 x 11 x 2.5 cm; drawn a little thicker so that it reads"""
    return B.mesh(name,*B.box(0,0,0,.20*s,.12*s,.038*s,.985),m or B.ground('brk1',ROSE,9.,.5,.004,rough=.9))
def pot(R=.20,H_=.40,mat=None):return B.mesh('pot',*D.jar(H_,R),mat or D.terra('terrap','#a14e2e'),True)
def heap(x,y,R,h,mat,z=0.,seed=1):o=J.heap(x,y,R,h,mat,seed);o.location.z+=z;return o
def brickpile(x,y,z=0.,nx=6,ny=3,nz=9,rz=0.,seed=1):
    S=Soup();r=random.Random(seed)
    for k in range(nz):
        for i in range(nx):
            for j in range(ny):
                if k==nz-1 and r.random()<.45:continue
                S.box((i-(nx-1)/2)*.235+r.uniform(-.008,.008),(j-(ny-1)/2)*.135+r.uniform(-.008,.008),k*.05,.215,.122,.046,m=r.randrange(3))
    o=S.obj('bpile',[PL('bk%d'%i,c,.9,bump=.4,scale=40) for i,c in enumerate(ROSE)]);o.location=(x,y,z);o.rotation_euler.z=math.radians(rz);return o
def arrowmesh(name,mat,L=1.,r=.10):
    """a flat bold arrow along +z, faces -y, centre at the origin"""
    w=r;P=[(-w,-L/2),(w,-L/2),(w,.02*L),(w*2.6,.02*L),(0,L/2),(-w*2.6,.02*L),(-w,.02*L)];S=Soup();panel(S,P,[],-.05,.05,lambda u,q,z:(u,q,z),(0,0,0));o=B._hide(S.obj(name,mat));return o
def runarrows(path,n,mat,count=7,speed=3.2,L=1.1,r=.13,f0=1,name='arr',fade=.10,end=None):
    """arrows that keep moving along a path in a plane of equal y; they grow at the start and shrink at the end"""
    P=np.array(path,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];T=d[-1];a=arrowmesh(name,mat,L,r);out=[]
    for i in range(count):
        o=B.link(bpy.data.objects.new(name,a.data));o.visible_shadow=False;out.append(o);pv=None
        for f in range(1,n+2):
            s=((f-f0)/24*speed+i*T/count);on=f>=f0;s=s%T;p=[float(np.interp(s,d,P[:,k])) for k in range(3)];q=[float(np.interp(min(T,s+.25),d,P[:,k])-np.interp(max(0,s-.25),d,P[:,k])) for k in range(3)];z=min(1,s/(T*fade),(T-s)/(T*fade));z=max(.001,z)*(S01((f-f0)/8) if on else 0)+.001;o.location=p;o.rotation_euler=(0,math.atan2(q[0],q[2]),0);o.scale=(z,z,z)
            if pv is not None and s<pv:                         # jump back to the start while invisible
                pass
            pv=s;[o.keyframe_insert(w,frame=f) for w in('location','rotation_euler','scale')]
        for cb in I._bags(o.animation_data.action):
            for fc in cb.fcurves:
                for k in fc.keyframe_points:k.interpolation='CONSTANT' if 0 else 'LINEAR'
    return out
def loadpath(s,y=-.35):
    """from the crown down the middle of the vault into the side wall and the ground"""
    c=curve(A+TV*.5,RISE+TV*.5,40)[20:];p=[(s*abs(a),y,b) for a,b in c][1:];return p+[(s*9.5,y,7.),(s*9.6,y,4.),(s*9.6,y,1.2)]
def curveline(y,mat,r=.11,a=A-.12,b=RISE-.12,n=64):
    """a bright line along the underside of the vault, attribute u in metres from the left foot"""
    p=[(x,y,z) for x,z in curve(a,b,n)];o=sweep('line',p,[r]*len(p),mat,8);o.visible_shadow=False;return o
def linem(name='linem',c='#ff9d0a',e=4.):
    e=1.15;c='#ff6400' if c in('#ffb21e','#ff9d0a') else c
    s=B._M.get(name)
    if s:return s
    s=Sh(name);u=s.attr('u');s.set(Base_Color=(0,0,0,1),Specular_IOR_Level=0.,Emission_Color=c,Emission_Strength=e,Alpha=u.lt(s.val('front',99.)));return s.done()
def archstones(R0=.42,t=.12,d=.20,n=11,gap=.010,mat=None,rise=1.):
    """a small arch of loose wedge bricks: list of objects standing on z=0"""
    out=[]
    for i in range(n):
        a0=math.pi*(i+gap*2)/n;a1=math.pi*(i+1-gap*2)/n;P=[(-math.cos(a)*r,math.sin(a)*r*rise) for a,r in((a0,R0),(a1,R0),(a1,R0+t),(a0,R0+t))];S=Soup();panel(S,P,[],-d/2,d/2,lambda u,w,z:(u,w,z),(0,0,0));o=S.obj('wedge',mat or PL('wed%d'%(i%3),ROSE[i%3] if i%3 else '#94482f',.9,bump=.5,scale=40));out.append(o)
    return out
def page(w=.30,h=.42,lines=9,frm=.0,upto=1.,seed=1,name='page',blank=None):
    """a sheet with made-up pen strokes, no real letters: text runs from `frm` to `upto` of the height. lies flat, top of the page towards +y"""
    k=K();k.add(B.box(0,0,0,w,h,.004),paper());r=random.Random(seed);x0,x1=-w*.40,w*.40;ys=np.linspace(h*.40,-h*.40,lines)
    for j,y in enumerate(ys):
        q=(h*.40-y)/(h*.80)
        if not frm<=q<=upto:continue
        x=x1
        while x>x0+.02:
            L=r.uniform(.018,.045);y1=y+r.uniform(-.002,.004);k.add(B.box(x-L/2,y1,.0045,L,.0042,.0012),ink())
            if r.random()<.6:k.add(B.box(x-L*r.uniform(.2,.8),y1+.006,.0045,.004,.014,.0012),ink())
            if r.random()<.6:k.add(B.box(x-L*r.uniform(.2,.8),y1-.010*r.choice((-1.4,1)),.0045,.0045,.0045,.0012),ink())
            x-=L+r.uniform(.006,.012)
    return k.build(name)
def framelines(w,h,m='#a83a24',t=.003,off=.018):
    k=K();c=PL('rule',m,.8);a,b=w/2-off,h/2-off
    for x in(-a,a):k.add(B.box(x,0,.0045,t,2*b,.0012),c)
    for y in(-b,b):k.add(B.box(0,y,.0045,2*a,t,.0012),c)
    return k.build('rules')
def inkpot():
    k=K();k.add(B.lathe(0,0,[(.03,0),(.045,.01),(.045,.05),(.025,.065),(.03,.075),(.02,.075),(.015,.05)],20),PL('brassk','#b98a34',.3,.8));k.add(B.lathe(0,0,[(.018,.06),(.001,.0605)],12),ink());return k.build('inkpot',True)
def reedpen(P,S_='R'):
    p=[H._lathe([(.0045,-.13),(.0055,-.10),(.0055,.10),(.0045,.115)],10,H.WOOD,'#7a4a22')];M=H._gripM(P,S_)@Matrix.Rotation(math.radians(0),4,'X');return H._tool(P,'reed','hand'+S_,M,p)
def desk(w=.9,d=.52,h=.34):
    """low writing desk with a sloping top"""
    S=Soup();S.box(0,0,h-.03,w,d,.035,m=0)
    for a in(-1,1):S.box(a*(w/2-.05),0,0,.05,d*.9,h-.03,m=0);S.box(a*(w/2-.05),0,h*.4,.03,d*.95,.03,m=1)
    S.box(0,-d/2+.02,h*.55,w-.1,.02,h*.35,m=1);return S.obj('desk',[wood(),PL('gilt',GILT,.4,.35)])
def carpet(w,d,x=0,y=0,z=.0):
    s=Sh('carpet%d'%int(w*100));p=s.node('ShaderNodeTexCoord').outputs['Object'];a,b,_=s.xyz(p);e=(w/2-a.abs()).min(d/2-b.abs());n=s.noise(p,60,3,.6);m=((a*21).sin()*(b*21).sin()).abs();c=s.mix(m.gt(.55),'#0c5a44','#d9a441');c=s.mix(m.lt(.12),c,'#0a4436');c=s.mix(e.lt(.26),c,'#8d2f2c');c=s.mix((e-.15).abs().lt(.025),c,'#e3c48a');c=s.mix(e.lt(.05),c,'#e3c48a');s.set(Base_Color=s.mix(n*.4,c,'#3a1a14'),Roughness=.95);s.bump(n,.5,.006);o=B.mesh('carpet',*B.box(0,0,0,w,d,.02),s.done());o.location=(x,y,z);return o
def oldbook(w=.17,h=.24,t=.05,c='#6a2418',name='obook'):
    """closed printed book, spine towards -x"""
    k=K();cv=PL('cv'+c[1:],c,.6);k.add(B.box(0,0,0,w,h,.007),cv);k.add(B.box(0,0,t-.007,w,h,.007),cv);k.add(B.box(-w/2+.003,0,0,.008,h,t),cv);k.add(B.box(.004,0,.007,w-.014,h-.014,t-.014),paper())
    for y in(-.33,.33):k.add(B.box(-w/2-.002,y*h,.002,.006,.008,t-.004),PL('gilt',GILT,.4,.35))
    return k.build(name)
def diya(lit=True):
    k=K();k.add(B.lathe(0,0,[(.03,0),(.06,.012),(.075,.04),(.066,.04),(.05,.022),(.01,.018)],20),D.terra('terrap','#a14e2e'));o=k.build('diya',True);f=B.mesh('flame',*B.lathe(0,-.05,[(.004,.04),(.014,.058),(.012,.075),(.001,.11)],10),glow('flame','#ff9a1c',2.2),True);f.parent=o;return o,f
def lump(r,mat,seed=1):v,f=B.ball(0,0,0,r,r*.85,r*.7,9,6);q=random.Random(seed);return B._hide(B.mesh('lmp%d'%seed,[tuple(V(p)*q.uniform(.8,1.15)) for p in v],f,mat))
def falling(src,n,to,rate=1.5,r=(.02,.05),mats=None,f0=1,f1=None,spread=.10,v0=(0,0,0),seed=2):
    """lumps that fall from src(f) down to the height to(x,y)"""
    q=random.Random(seed);ps=[lump(1.,m,i) for i,m in enumerate(mats or (PL('lump1','#caa878',.95),PL('lump2','#a95540',.95),PL('lump3','#e6d3a6',.95)))];f1=f1 or n;f=float(f0)
    while f<f1:
        a=int(f);f+=1/rate;s0=src(a)
        if s0 is None:continue
        o=B.link(bpy.data.objects.new('fall',q.choice(ps).data));p=V(s0)+V([q.gauss(0,spread) for _ in range(3)])*1.;v=V(v0)+V([q.gauss(0,.15) for _ in range(3)]);s=q.uniform(*r);o.scale=(0,0,0);o.keyframe_insert('scale',frame=a-1);o.scale=(s,)*3;o.keyframe_insert('scale',frame=a)
        for g in range(0,40,2):
            t=g/24;w=p+v*t+V((0,0,-4.9*t*t));gz=to(w.x,w.y)+s*.5;hit=w.z<=gz;w.z=max(w.z,gz);o.location=w;o.rotation_euler=(t*5+a,t*7,0);o.keyframe_insert('location',frame=a+g);o.keyframe_insert('rotation_euler',frame=a+g)
            if hit:break
# =====================================================================  people of Awadh
from people import A3,Op,cap as Cp,ell,Part,CLOTH,shell,cloth as _cl,torso,limbs,legcloth,dhotiW,skirt,skirtW,sash as _sash,rgb,mix,ss,shoes
_VER=7
def dress_aw(kind,s,L,body_,ops,lod):
    """'jama': long full robe with long sleeves and a sash. 'kurta': knee-long shirt over loose trousers. 'mirzai': short sleeved tunic over a dhoti (workers)"""
    out=[];hide=[];b=s.b;sd=L['seed']*1.7;to=torso(s);lb=limbs(s);T=lambda p,x:(p[0]*x,p[1],p[2]);f=(s.wr-s.el).normalized();o_=L['outfit'];rc,tr=rgb(L['robe']),rgb(L['trim'])
    def add(o,lo,hi,colf,Wf,h=.0062,cut=True):
        v,q=_cl(o,lo,hi,h,lod);c=colf(v) if callable(colf) else np.tile(rgb(colf),(len(v),1));out.append(Part(v,q,CLOTH,c.astype(np.float32),Wf(v,q)))
        if cut:hide.append(o)
    nk=lambda X,Y,Z:-(np.sqrt(X**2+(Y-.006)**2+((Z-1.465)*.85)**2)-.066);tW=lambda v,q:s.weights(v,q,it=8,only=('hips','spine','chest','clav','neck','uparm','fore'))
    if o_=='mirzai':
        hem=L.get('hem',.34);o,lo,hi=legcloth(s,hem,.094,.084,1.,sd);dc=rgb(L['dhoti']);add(o,lo,hi,lambda v:mix(np.tile(dc,(len(v),1)),tr,((v[:,2]<hem+.026)*1.)),lambda v,q:dhotiW(s,v,q),.0066);al=to+[q for q in lb if q.lo[2]>1.0];d=(s.el-s.sh).normalized();zb=.845;sl=L.get('sl',.13);sleeve=lambda X,Y,Z:np.where(np.abs(X)>s.sw+.012,(np.abs(X)-s.sh.x)*d.x+(Y-s.sh.y)*d.y+(Z-s.sh.z)*d.z-sl,-.1)
        ex=[ell((0,.008,.88),(.168*b,.140*b,.21),k=.06)]+[Cp((.088*x,.008,.95),(.094*x,.006,.84),.098*b,.108*b,k=.05) for x in(1,-1)];o=shell(al+ex,.013,[lambda X,Y,Z:zb-Z,sleeve,nk],lambda X,Y,Z:-.0036*np.sin(Z*52+X*28+2*np.sin(X*15+sd)+Y*22)*np.exp(-((Z-1.0)/.17)**2)-.002*np.sin(Z*30-np.abs(X)*60),.005);add(o,A3(-.36,-.22,zb-.03),A3(.36,.22,1.48),lambda v:mix(np.tile(rc,(len(v),1)),tr,((v[:,2]<zb+.02)|(sleeve(v[:,0],v[:,1],v[:,2])>-.018)&(np.abs(v[:,0])>.17)|((np.abs(v[:,0]-.028)<.006)&(v[:,1]<-.04)&(v[:,2]>1.02)))*1.),tW,.0056)
        o,lo,hi=_sash(s,1.0,.040,.060,sd);add(o,lo,hi,L['belt'],lambda v,q:s.weights(v,q,it=8,soft=.03,only=('hips','spine')),.005)
        return out,hide
    ex=[]
    for x in(1,-1):ex+=[Cp(T(s.sh,x),T(s.el,x),.058*b,.050*b,k=.03),Cp(T(s.el,x),T(s.wr,x),.049*b,.041*b,k=.03)]
    wrist=lambda X,Y,Z:np.where(np.abs(X)>.25,(np.abs(X)-s.wr.x)*f.x+(Y-s.wr.y)*f.y+(Z-s.wr.z)*f.z-.004,-.1);jm=o_=='jama';zb=.955 if jm else .90;fold=lambda X,Y,Z:-.0034*np.sin(Z*48+X*30+2*np.sin(X*14+sd)+Y*24)*np.exp(-((Z-1.05)/.14)**2)-.0028*np.sin((np.abs(X)*.6-Z*.8)*95+sd)*(np.abs(X)>.22);q_=lambda v:(v[:,0]+.012)*math.cos(.62)+(v[:,2]-1.22)*math.sin(.62)
    def cf(v):
        w=wrist(v[:,0],v[:,1],v[:,2]);e=(np.abs(q_(v))<.010)&(v[:,1]<-.03)&(np.abs(v[:,0])<.17) if jm else (np.abs(v[:,0])<.012)&(v[:,1]<-.04)&(v[:,2]>1.18);return mix(np.tile(rc,(len(v),1)),tr,(e|(w>-.022))*1.)
    add(shell(to+lb[0:4]+lb[8:12]+ex,.012,[lambda X,Y,Z:zb-Z,wrist,nk],fold,.005),A3(-.62,-.24,zb-.03),A3(.62,.24,1.50),cf,tW)
    if not jm:
        o=[ell((0,.008,.94),(.150*b,.118*b,.10),k=.05),ell((0,.010,.865),(.075,.085,.065),k=.05)]
        for x in(1,-1):o+=[Cp(T(s.hip,x),T(s.kn,x),.080*b,.068*b,k=.03),Cp(T(s.kn,x),T(s.an-V((0,0,.02)),x),.068*b,.058,k=.03)]
        lo,hi=A3(-.26,-.2,.055),A3(.26,.2,1.02);o+=[Op('d',lambda X,Y,Z:-.0036*np.sin(Z*95+X*34+3*np.sin(Y*20))*(np.exp(-((Z-.47)/.10)**2)+np.exp(-((Z-.12)/.07)**2)*1.4),lo,hi),Op('i',lambda X,Y,Z:np.maximum(.062-Z,Z-1.0),lo,hi,.004)];add(o,lo,hi,L['pants'],lambda v,q:s.weights(v,q,it=10,soft=.02,only=('hips','thigh','shin')))
    hem=L.get('hem',.20 if jm else .50);o,lo,hi=skirt(s,hem,.225 if jm else .200,1.15 if jm else .6,sd,1. if jm else .3);add(o,lo,hi,lambda v:mix(np.tile(rc,(len(v),1)),tr,(v[:,2]<hem+(.030 if jm else .014))*1.),lambda v,q:skirtW(s,v),.0068)
    if L.get('belt'):o,lo,hi=_sash(s,1.005,.050 if jm else .03,.036,sd);add(o,lo,hi,L['belt'],lambda v,q:s.weights(v,q,it=8,soft=.03,only=('hips','spine')),.005)
    if L.get('scarf'):
        sc=rgb(L['scarf'])
        for z,r,t,tl in((1.428,.076,.022,-.30),(1.448,.070,.019,-.16)):v,q=H.ring((0,.012,z),(0,tl,1),r,t,40,12,sec=lambda p,a:1+.10*math.sin(p*5+a*19));out.append(Part(v,q,CLOTH,np.tile(sc,(len(v),1)).astype(np.float32),s.one(len(v),{'neck':.55,'chest':.45})))
        for x in(-1,1):t=np.linspace(0,1,14);C=np.stack([x*(.055+.05*t),-.085-.075*np.minimum(t*2.5,1),1.43-.44*t],1);P_,_=H.onskin(shell(to,.026,[lambda X,Y,Z:Z*0-1]),C.astype(np.float32));v,q=H.tubes(P_[None],.030,10,up=(0,-1,0),flat=.35);out.append(Part(v,q,CLOTH,np.tile(sc*.95,(len(v),1)).astype(np.float32),s.weights(v,q,it=6,only=('hips','spine','chest'))))
        if s.fem>.5:                                  # the end of the scarf laid over the head
            hd=H.headops(s,L);y0=lambda Z:np.interp(Z,[1.47,1.60,1.66,1.705,1.74],[-.045,-.035,-.050,-.085,-.20]);o=shell(hd[1:2]+hd[3:4],.027,[lambda X,Y,Z:y0(Z)-Y,lambda X,Y,Z:1.455-Z],lambda X,Y,Z:-.0022*np.sin(Y*70+Z*55+X*20),.006);v,q=_cl(o,A3(-.16,-.17,1.43),A3(.16,.21,1.82),.0050,lod);e=np.abs(y0(v[:,2])-v[:,1])<.012;out.append(Part(v,q,CLOTH,mix(np.tile(sc,(len(v),1)),rc,e*.8).astype(np.float32),s.one(len(v),'head')))
    out.append(shoes(s,L['shoe'],lod,'#4a2f1e'));hide.append([Op('u',lambda X,Y,Z:Z-.105,None,None,.001)]);return out,hide
_dprev=H.dress
H.dress=lambda kind,s,L,body_,ops,lod:dress_aw(kind,s,L,body_,ops,lod) if L.get('outfit') in('jama','kurta','mirzai') else _dprev(kind,s,L,body_,ops,lod)
SK=('#9a6644','#83533a','#a97452','#754730');RO,EM,TU,OC,CR,WH,IN='#a8432f','#0f6a4a','#17868c','#d1912e','#e2c891','#efe4cb','#2b3f73'
_w=lambda r,t,d,b,tb,k,**o:('worker',dict(outfit='mirzai',robe=r,trim=t,dhoti=d,belt=b,turban=tb,skin=SK[k],shawl=None,border=None,**{**dict(moustache='thin',stubble=.2,beard=None),**o}))
_k=lambda r,t,p,k,g='man',**o:('visitor_'+g,dict(outfit='kurta',robe=r,trim=t,pants=p,skin=SK[k],shoe='#5a3a26',**{**(dict(moustache=None,beard=None,stubble=.15) if g=='man' else {}),**o}))
LOOKS=dict(w0=_w(CR,RO,WH,RO,RO,0,moustache='big'),w1=_w(IN,CR,WH,OC,WH,1),w2=_w(OC,RO,WH,EM,EM,2,build=1.06),w3=_w('#b9543c',CR,'#e6d8b8',TU,CR,3,moustache='big',beard='full'),w4=_w(TU,CR,WH,RO,OC,1,build=1.04),w5=_w('#d9c7a2',EM,'#d8c49a',OC,TU,2,beard='full'),
 mas=('master',dict(sash=EM,border=EM,shawl=RO,shawl2=OC,turban=WH,turban2=OC,skin=SK[0])),
 writer=('visitor_man',dict(outfit='jama',robe=WH,trim='#c9a45a',belt=EM,turban=WH,turban2='#cdb98c',skin=SK[2],shoe='#6a2f22',hair='#d8d2c6',browc='#cfc8ba',beardc='#e6e0d4',beard='full',moustache='big',hem=.16)),
 noble=('visitor_man',dict(outfit='jama',robe='#0f6a4a',trim='#e0ab3e',belt='#c0392b',turban='#e9d6a2',turban2='#c0392b',skin=SK[2],shoe='#7a2a20',moustache='big',beard=None,hem=.14,build=1.06)),
 clerk=('visitor_man',dict(outfit='jama',robe='#dcc79a',trim=RO,belt=RO,turban=RO,skin=SK[0],shoe='#4a2f1e',moustache='thin',beard=None,hem=.18)),
 vm=_k(WH,OC,'#e7dcc2',2),vm2=_k(TU,WH,'#efe4cb',0,moustache='thin'),vw=_k('#b52f4a','#f0c25a','#f0e2c0',2,'woman',scarf='#f0c25a',hem=.42),vw2=_k('#0f7a5a','#f4e2b4','#f4e2b4',0,'woman',scarf='#e8733a',hem=.42),
 schol=_k('#22697a','#f0e0b8','#2e3340',0,'woman',scarf='#efd9a4',hem=.44),reader=_k('#c98a34','#f3e6c4','#efe4cb',1,hair='#cfc8bc',browc='#bdb6aa',moustache='big',beardc='#d8d2c6'),
 child=_k('#e09a2a',WH,WH,2,height=.70,hs=1.36,build=.93,stubble=0,browc='#1a1210'),
 f1=('villager_woman',dict(skirt='#34507a',pallu='#c9a45a',blouse='#7a2f2a',border='#d9b06a',skin=SK[1],bangle='#c9a45a')),f2=('villager_man',dict(turban='#d8c49a',dhoti='#d9cba8',sash='#8c4632',shawl=None,skin=SK[1],beard='full',belly=0,moustache='thin')))
SEED=dict(w0=0,w1=1,w2=2,w3=3,w4=4,w5=5,mas=1,writer=3,noble=2,clerk=4,vm=1,vm2=2,vw=1,vw2=3,schol=2,reader=5,child=6,f1=2,f2=3);WK=('w0','w1','w2','w3','w4','w5');VIS=('vm','vw','vm2','vw2')
def person(kind,seed=None,lod=0,col=None,cache=True,**k):
    a,l=LOOKS[kind];L={**l,**k};L['ver']=_VER;return H.person0(a,SEED[kind] if seed is None else seed,lod,col,cache,**L)
_pp=H.person
H.person=lambda kind='worker',seed=0,lod=0,col=None,cache=True,**look:person(kind,seed%3,lod,col,cache,**look) if kind in LOOKS else _pp(kind,seed,lod,col,cache,**look)      # so crowd() knows them
def grip(p,S_,t,curl=.35,thumb=(0,0,1),fing=None):
    """a hand laid on the side of a thing at t, palm inward"""
    x=1 if S_=='L' else -1;q=p.handq(S_,V(thumb),V(fing or (-x*.35,-1.,0)));p.arm(S_,p.gripwr(S_,V(t),q),q,V((x*.8,.5,-.5)));p.curl(S_,curl,thumb=.2,spread=2)
def palm(p,S_,t,fing=(0,-1,-.1),up=False,curl=.12):
    """the flat hand on top of (up=True: under) the point t"""
    x=1 if S_=='L' else -1;s=-1 if up else 1;q=p.handq(S_,V((-x*s,0,0)),V(fing));p.arm(S_,p.gripwr(S_,V(t),q),q,V((x*.8,.6,-.4)));p.curl(S_,curl,thumb=.1,spread=3)
def inst(o,loc,rz=0,s=1.,name='i'):
    q=B.link(bpy.data.objects.new(name,o.data));q.location=loc;q.rotation_euler=(0,0,math.radians(rz));q.scale=(s,)*3;return q

def ctable(w=1.9,d=.8,h=.8,c='#0b5a41'):
    """a table under a long emerald cloth with a gold border"""
    S=Soup();S.box(0,0,.02,w,d,h-.02,m=0,taper=.985)
    for z in(.10,h-.10):S.box(0,0,z,w*(1-.015*z/h)+.012,d*(1-.015*z/h)+.012,.045,m=1)
    return S.obj('ctable',[PL('tcloth',c,.85,bump=.3,scale=30),PL('tgold','#cf9a3a',.6)])
