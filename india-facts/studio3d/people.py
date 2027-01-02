"""People for Studio 3D: stylised humans as code. Blender 5.x, no add-ons, no downloaded models.
Units metres, feet at z=0, facing -y, the person's LEFT is +x. Usage: see the ANIMATION section and crowd().
How it works: bodies and clothes are smooth signed-distance shapes turned into quads, weights are computed from the bones
and spread over the surface, and every bone has a world-aligned rest pose so poses are plain rotations."""
import bpy,math,random
import numpy as np
from mathutils import Vector as V,Matrix,Quaternion,kdtree,noise
import lib as B
rad=math.radians
# =====================================================================  shapes as distance fields
def _smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def A3(*p):return np.array(p,np.float32)
class Op:
    __slots__=('m','fn','lo','hi','k')
    def __init__(s,m,fn,lo=None,hi=None,k=.02):s.m=m;s.fn=fn;s.lo=lo;s.hi=hi;s.k=k
    def ap(s,F,X,Y,Z):
        d=s.fn(X,Y,Z)
        if s.m=='u':return _smin(F,d,s.k)
        if s.m=='s':return -_smin(-F,d,s.k)
        if s.m=='i':return -_smin(-F,-d,s.k)
        return F+d
def _bb(ps,r,k):
    ps=np.array(ps);e=r+k+.035;return ps.min(0)-e,ps.max(0)+e
def cap(a,b,r1,r2=None,k=.02,m='u'):
    r2=r1 if r2 is None else r2;a=[float(q) for q in a];b=[float(q) for q in b];d=[b[i]-a[i] for i in range(3)];L=sum(q*q for q in d)+1e-12
    def fn(X,Y,Z):
        x=X-a[0];y=Y-a[1];z=Z-a[2];t=np.clip((x*d[0]+y*d[1]+z*d[2])/L,0,1);return np.sqrt((x-t*d[0])**2+(y-t*d[1])**2+(z-t*d[2])**2)-(r1+(r2-r1)*t)
    return Op(m,fn,*_bb([a,b],max(r1,r2),k),k)
def ell(c,r,k=.02,m='u',R=None):
    r=[r]*3 if isinstance(r,(int,float)) else r;Q=None if R is None else [list(q) for q in R.transposed()]
    def fn(X,Y,Z):
        x=X-c[0];y=Y-c[1];z=Z-c[2]
        if Q:x,y,z=[q[0]*x+q[1]*y+q[2]*z for q in Q]
        a=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2)+1e-9;b=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)+1e-9;return a*(a-1)/b
    return Op(m,fn,*_bb([c],max(r),k),k)
def box(c,h,r=.01,k=.02,m='u',R=None):
    Q=None if R is None else [list(q) for q in R.transposed()]
    def fn(X,Y,Z):
        x=X-c[0];y=Y-c[1];z=Z-c[2]
        if Q:x,y,z=[q[0]*x+q[1]*y+q[2]*z for q in Q]
        x=abs(x)-h[0]+r;y=abs(y)-h[1]+r;z=abs(z)-h[2]+r;return np.sqrt(np.maximum(x,0)**2+np.maximum(y,0)**2+np.maximum(z,0)**2)+np.minimum(np.maximum(np.maximum(x,y),z),0)-r
    return Op(m,fn,*_bb([c],math.sqrt(sum(q*q for q in h)),k),k)
def ev(ops,X,Y,Z):
    """plain evaluation, any shapes that broadcast"""
    F=np.float32(1.)
    for o in ops:F=o.ap(F,X,Y,Z)
    return F
def grp(ops,k=.02,m='u',grow=0.):
    los=[o.lo for o in ops if o.lo is not None and o.m=='u'];his=[o.hi for o in ops if o.hi is not None and o.m=='u']
    return Op(m,lambda X,Y,Z:ev(ops,X,Y,Z)-grow,np.min(los,0)-grow-k,np.max(his,0)+grow+k,k)
def evp(ops,P):
    F=np.full(len(P),1.,np.float32)
    for o in ops:
        if o.lo is None:F=o.ap(F,P[:,0],P[:,1],P[:,2]);continue
        i=np.nonzero(np.all((P>o.lo)&(P<o.hi),1))[0]
        if len(i):Q=P[i];F[i]=o.ap(F[i],Q[:,0],Q[:,1],Q[:,2])
    return F
def grad(ops,P,e=.0012):
    n=len(P);T=np.array([(1,1,1),(1,-1,-1),(-1,1,-1),(-1,-1,1)],np.float32);g=0
    for t in T:g=g+evp(ops,P+t*e)[:,None]*t
    return g/(4*e)
def axis(*seg):
    """axis((from,to,step),...): grid lines that are dense where detail is needed"""
    out=[]
    for a,b,s in seg:
        n=max(1,int(round((b-a)/s)));out+=[a+(b-a)*i/n for i in range(n)]
    return np.array(out+[seg[-1][1]],np.float32)
def field(ops,ax,K=4):
    """distance on the grid, worked out only in small blocks near the surface"""
    nn=[len(a) for a in ax];nb=[-(-n//K) for n in nn];ci=[np.minimum(np.arange(b)*K+K//2,n-1) for b,n in zip(nb,nn)];cx=[a[i] for a,i in zip(ax,ci)];hw=[np.maximum(a[np.minimum(np.arange(b)*K+K,n-1)]-a[np.arange(b)*K],1e-4)/2 for a,b,n in zip(ax,nb,nn)]
    P=np.stack(np.meshgrid(*cx,indexing='ij'),-1).reshape(-1,3);H_=np.sqrt(hw[0][:,None,None]**2+hw[1][None,:,None]**2+hw[2][None,None,:]**2).ravel();Fc=evp(ops,P);act=np.abs(Fc)<H_*1.5+.004
    F=Fc.reshape(nb)
    for i in range(3):F=np.repeat(F,K,i)
    F=np.sign(F[:nn[0],:nn[1],:nn[2]])
    b=np.array(np.unravel_index(np.nonzero(act)[0],nb));o=np.arange(K);G=[np.minimum(b[i][:,None]*K+o[None],nn[i]-1) for i in range(3)];n=b.shape[1]
    ix=np.broadcast_to(G[0][:,:,None,None],(n,K,K,K));iy=np.broadcast_to(G[1][:,None,:,None],(n,K,K,K));iz=np.broadcast_to(G[2][:,None,None,:],(n,K,K,K));X,Y,Z=ax[0][ix],ax[1][iy],ax[2][iz];D=np.full(X.shape,1.,np.float32);C=P[act];h=H_[act]
    for q in ops:
        if q.lo is None:D=q.ap(D,X,Y,Z);continue
        i=np.nonzero(np.all((C>q.lo-h[:,None])&(C<q.hi+h[:,None]),1))[0]
        if len(i):D[i]=q.ap(D[i],X[i],Y[i],Z[i])
    F[ix,iy,iz]=D;return F
_ED=[(a,b) for a in range(8) for b in range(a+1,8) if bin(a^b).count('1')==1]
def nets(ops,ax,relax=1,exact=True):
    """surface nets on a stretched grid -> verts, quads; then slid on to the exact surface"""
    F=field(ops,ax)
    S=F<0;n=np.zeros([q-1 for q in F.shape],np.uint8);cn=[]
    for c in range(8):
        i,j,k=c&1,c>>1&1,c>>2&1;sl=(slice(i,F.shape[0]-1+i),slice(j,F.shape[1]-1+j),slice(k,F.shape[2]-1+k));cn.append(sl);n+=S[sl]
    act=np.nonzero((n>0)&(n<8));N=len(act[0]);C=np.stack([F[sl][act] for sl in cn],1);P=np.zeros((N,3),np.float32);w=np.zeros(N,np.float32);off=np.array([[c&1,c>>1&1,c>>2&1] for c in range(8)],np.float32)
    for a,b in _ED:
        m=(C[:,a]<0)!=(C[:,b]<0);t=C[m,a]/(C[m,a]-C[m,b]);P[m]+=off[a]+(off[b]-off[a])*t[:,None];w[m]+=1
    P/=w[:,None];v=np.stack([ax[i][act[i]]+(ax[i][act[i]+1]-ax[i][act[i]])*P[:,i] for i in range(3)],1).astype(np.float32)
    I=np.full(n.shape,-1,np.int32);I[act]=np.arange(N);qs=[]
    for d in range(3):
        u,w2=(d+1)%3,(d+2)%3;s0=[slice(1,-1)]*3;s1=[slice(1,-1)]*3;s0[d]=slice(0,-1);s1[d]=slice(1,None);a=S[tuple(s0)];b=S[tuple(s1)];e=list(np.nonzero(a!=b));sg=a[tuple(e)];e=[q+(0 if i==d else 1) for i,q in enumerate(e)]
        def cell(du,dw):
            q=list(e);q[u]=q[u]-du;q[w2]=q[w2]-dw;return I[tuple(q)]
        q=np.stack([cell(1,1),cell(0,1),cell(0,0),cell(1,0)],1);q[~sg]=q[~sg][:,::-1];qs.append(q)
    f=np.concatenate(qs);f=f[(f>=0).all(1)]
    va=VA(f,N)
    for _ in range(relax):v=v*.35+va(v)*.65
    for _ in range(int(exact)):
        d=evp(ops,v);g=grad(ops,v);s=np.clip(d/np.maximum((g*g).sum(1),.2),-.004,.004);v=v-g*s[:,None]
    return v.astype(np.float32),f
class VA:
    """averages vertex values over the faces round each vertex (one smoothing step)"""
    def __init__(s,f,n):
        s.f=f;r=f.ravel();s.o=np.argsort(r,kind='stable')//4;c=np.bincount(r,minlength=n);s.has=c>0;s.ct=c[s.has];s.st=np.concatenate([[0],np.cumsum(s.ct)[:-1]])
    def __call__(s,x):
        m=x[s.f].mean(1);y=x.copy();y[s.has]=np.add.reduceat(m[s.o],s.st,0)/s.ct.reshape((-1,)+(1,)*(x.ndim-1));return y
# =====================================================================  mesh parts
SKIN,CLOTH,HAIR,GOLD,EYE,LEATHER=range(6)
class Part:
    def __init__(s,v,f,mat,col,W=None):
        s.v=np.asarray(v,np.float32);s.f=np.asarray(f,np.int32);s.mat=mat;c=np.asarray(col,np.float32);s.c=np.tile(c[:3],(len(s.v),1)) if c.ndim==1 else c[:,:3];s.W=W
def keep(p,m):
    """keep only the vertices in mask m"""
    fm=m[p.f].any(1);f=p.f[fm];u=np.zeros(len(p.v),bool);u[f.ravel()]=True;I=np.cumsum(u)-1;p.v=p.v[u];p.c=p.c[u];p.f=I[f]
    if p.W is not None:p.W=p.W[u]
    return p
def merge(ps):
    v=[];f=[];c=[];W=[];k=0;m=[]
    for p in ps:
        v.append(p.v);f.append(p.f+k);c.append(p.c);W.append(p.W);m.append(np.full(len(p.f),p.mat,np.int32));k+=len(p.v)
    return [np.concatenate(q) for q in(v,f,c,W,m)]
def tubes(C,r,n=6,closed=False,up=None,sec=None,flat=1.):
    """C (m,s,3): m centre lines of s points; r (m,s) radius. sec(phi,s)->radius factor. up: direction of the thin side for flat ribbons"""
    C=np.asarray(C,np.float32);m,s=C.shape[:2];r=np.broadcast_to(np.asarray(r,np.float32),(m,s));T=(np.roll(C,-1,1)-np.roll(C,1,1)) if closed else np.gradient(C,axis=1);T/=np.linalg.norm(T,axis=2,keepdims=True)+1e-9
    U=np.broadcast_to(np.asarray((.31,.2,.93) if up is None else up,np.float32),C.shape);N=U-(U*T).sum(2,keepdims=True)*T;N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9;Bn=np.cross(T,N);ph=np.arange(n)*2*np.pi/n;co=np.cos(ph)[None,None,:,None];si=np.sin(ph)[None,None,:,None]
    k=np.ones((s,n),np.float32) if sec is None else np.array([[sec(q,i/(s if closed else s-1)) for q in ph] for i in range(s)],np.float32)
    v=C[:,:,None,:]+(N[:,:,None,:]*co*flat+Bn[:,:,None,:]*si)*r[:,:,None,None]*k[None,:,:,None]
    a=np.arange(m)[:,None,None]*s*n;i=np.arange(s if closed else s-1)[None,:,None]*n;j=np.arange(n)[None,None,:];i2=(i+n)%(s*n);j2=(j+1)%n;f=np.stack(np.broadcast_arrays(a+i+j,a+i+j2,a+i2+j2,a+i2+j),-1).reshape(-1,4)
    v=v.reshape(-1,3)
    if not closed:
        cap_=[];ns=len(v);h=n//2
        for e in(0,s-1):
            for q in range(1,h):
                k1=a.ravel()+e*n;qd=np.stack([k1+q-1 if q>0 else k1,k1+q,k1+n-1-q,k1+(n-q)%n],1);cap_.append(qd if e==0 else qd[:,::-1])
        f=np.concatenate([f]+[c[:,::-1] for c in cap_])
    return v,f
def sph(c,r,n=12,m=8,R=None):
    r=[r]*3 if isinstance(r,(int,float)) else r;t=np.linspace(.002,np.pi-.002,m+1)[:,None];a=np.arange(n)[None,:]*2*np.pi/n;v=np.stack(np.broadcast_arrays(np.sin(t)*np.cos(a)*r[0],np.sin(t)*np.sin(a)*r[1],np.cos(t)*r[2]),-1).reshape(-1,3)
    if R is not None:v=v@np.array(R).T
    i=np.arange(m)[:,None]*n;j=np.arange(n)[None,:];f=np.stack(np.broadcast_arrays(i+j,i+n+j,i+n+(j+1)%n,i+(j+1)%n),-1).reshape(-1,4);return (v+np.array(c)).astype(np.float32),f.astype(np.int32)
def balls(P,r,n=8,m=6):
    v0,f0=sph((0,0,0),1.,n,m);P=np.asarray(P,np.float32);r=np.broadcast_to(np.asarray(r,np.float32),(len(P),));v=(P[:,None]+v0[None]*r[:,None,None]).reshape(-1,3);f=(f0[None]+np.arange(len(P))[:,None,None]*len(v0)).reshape(-1,4);return v,f
def strands(P,D,L,r,bend,s=5,n=5):
    """hair locks: start points, directions, lengths, thickness, bend vectors"""
    P=np.asarray(P,np.float32);D=np.asarray(D,np.float32);D=D/(np.linalg.norm(D,axis=1,keepdims=True)+1e-9);t=np.linspace(0,1,s)[None,:,None];L=np.broadcast_to(np.asarray(L,np.float32),(len(P),))[:,None,None];C=P[:,None]+L*(D[:,None]*t+np.broadcast_to(np.asarray(bend,np.float32),P.shape)[:,None]*t*t);w=np.array([.55,1,.95,.65,.1]) if s==5 else np.sin(np.linspace(.35,3.05,s));return tubes(C,np.broadcast_to(np.asarray(r,np.float32),(len(P),))[:,None]*w[None],n)
def rgb(h):return np.array(B.rgb(h)[:3] if isinstance(h,str) else h[:3],np.float32)
def mix(a,b,t):t=np.asarray(t)[...,None];return a*(1-t)+b*t
def ss(x,a,b):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def rnd(P,f=1.,s=0.):
    """cheap smooth noise -1..1 from sines"""
    x,y,z=P[...,0]*f,P[...,1]*f,P[...,2]*f;return (np.sin(x*1.7+y*2.3+s)+np.sin(y*3.1-z*1.9+s*2.1)+np.sin(z*2.7+x*1.3+s*.7)+np.sin((x+y+z)*2.2+s*1.3))/4
# =====================================================================  skeleton
FN=['ind','mid','ring','pin'];SD=(('L',1.),('R',-1.))
class Body:
    """measures and joints. fem 0..1, b = build (1 normal), hs = head scale"""
    def __init__(s,fem=0,b=1.,belly=0.,vary=0):
        s.fem=fem;s.b=b;s.belly=belly;q=random.Random(f'face{vary}');k=lambda a:q.uniform(-a,a) if vary is not None else 0.;s.fv=dict(jaw=k(.0055),chin=k(.004),nw=k(.0022),nl=k(.0045),nb=k(.004),lip=k(.0010),cheek=k(.005),brow=k(.003),ear=k(.10),wide=k(.0035));s.sw=.172-.022*fem;s.hw=.088+.006*fem;J=s.J={};s.par={}
        def j(n,p,par=None):J[n]=V(p);s.par[n]=par
        j('hips',(0,.005,.93));j('spine',(0,.005,1.03),'hips');j('chest',(0,.012,1.16),'spine');j('neck',(0,.02,1.415),'chest');j('head',(0,.012,1.495),'neck');j('jaw',(0,.004,1.562),'head')
        s.eye=V((.0338+s.fv['wide']*.35,-.0775,1.604));s.er=.0196+.0008*fem
        for S,x in SD:
            m=lambda p:(p[0]*x,p[1],p[2]);e=m(s.eye)
            for q in('eye','lidU','lidD','brow'):j(q+S,e,'head')
            j('clav'+S,m((.02,.0,1.395)),'chest');sh=V((s.sw,.014,1.368));el=sh+V((.60,.03,-.80)).normalized()*.272;wr=el+V((.60,-.16,-.785)).normalized()*.242
            j('uparm'+S,m(sh),'clav'+S);j('fore'+S,m(el),'uparm'+S);j('ftw'+S,m(el),'fore'+S);j('hand'+S,m(wr),'ftw'+S)
            f=(wr-el).normalized();t=V((0,-1,0));t=(t-f*t.dot(f)).normalized();n=f.cross(t)
            if x>0:s.hf,s.ht,s.hn=f,t,n
            h=1.1-.09*fem;H=lambda a,b_,c:wr+(f*a+t*b_+n*c)*h;s.H=H;s.hh=h;fg={}
            for i,(q,ln,b0,b1) in enumerate(zip(FN,(.070,.077,.072,.057),(.031,.0105,-.010,-.029),(.042,.014,-.015,-.043))):
                A=H(.086-(.004 if i in(0,2) else .012 if i==3 else 0),b0,0);d=(H(.086+ln,b1,.0)-H(.086,b0,0)).normalized();p=A;L=ln*h;pts=[A]
                for k,fr in enumerate((.45,.30,.25)):
                    d2=(Quaternion(f.cross(n),rad(5+7*k))@d);p=p+d2*L*fr;pts.append(p)
                fg[q]=pts
                for k in range(3):j(f'{q}{k}{S}',m(pts[k]),f'{q}{k-1}{S}' if k else 'hand'+S)
            pts=fg['thu']=[H(.020,.024,.006),H(.050,.050,.016),H(.078,.063,.022),H(.101,.070,.024)]
            for k in range(3):j(f'thu{k}{S}',m(pts[k]),f'thu{k-1}{S}' if k else 'hand'+S)
            if x>0:s.fg=fg;s.sh,s.el,s.wr=sh,el,wr;s.grip=H(.070,.004,.034)
            j('thigh'+S,m((s.hw,.005,.90)),'hips');j('shin'+S,m((s.hw+.006,-.004,.475)),'thigh'+S);j('foot'+S,m((s.hw+.008,.018,.083)),'shin'+S);j('toe'+S,m((s.hw+.016,-.105,.022)),'foot'+S)
        s.hip,s.kn,s.an,s.ball=J['thighL'],J['shinL'],J['footL'],J['toeL']
        j('tail0',(-.075,-.135,.985),'hips');j('tail1',(-.075,-.15,.79),'tail0')
        s.names=list(J);s.ix={n:i for i,n in enumerate(s.names)}
    # ---- envelopes for weights
    def env(s):
        b=s.b;E=[('hips',(0,0,.88),(0,0,.97),.125),('spine',(0,0,1.05),(0,0,1.13),.115),('chest',(0,0,1.2),(0,0,1.33),.13),('neck',(0,.018,1.43),(0,.012,1.48),.05),('head',(0,0,1.55),(0,.01,1.65),.09)];J=s.J
        for S,x in SD:
            T=lambda p:V((p[0]*x,p[1],p[2]));E+=[('clav'+S,T((.06,.005,1.385)),T((s.sw*.8,.012,1.375)),.045),('uparm'+S,T(s.sh),T(s.el),.044),('fore'+S,T(s.el),T(s.wr),.034),('hand'+S,T(s.wr),T(s.H(.075,0,0)),.026),('thigh'+S,T(s.hip)-V((0,0,.05)),T(s.kn),.075),('shin'+S,T(s.kn),T(s.an),.05),('foot'+S,T(s.an),T(s.ball),.035),('toe'+S,T(s.ball),T(s.ball+V((.004,-.06,-.004))),.02)]
            for q in FN+['thu']:
                for k in range(3):E.append((f'{q}{k}{S}',T(s.fg[q][k]),T(s.fg[q][k+1]),.009))
        return E
    def weights(s,P,f=None,it=10,soft=.012,only=None):
        w=s._weights(P,f,it,soft,only)
        if only is None and f is not None:           # hands: tight weights, so fingers do not pull on each other
            h=0
            for S,x in SD:a=np.array(s.J['fore'+S]);d=np.array(s.J['hand'+S])-a;h=h+ss((P-a)@d/(d@d),.99,1.16)*(P[:,0]*x>.3)
            w=w*(1-h)[:,None]+s._weights(P,f,2,.0028,None)*h[:,None]
        return w
    def _weights(s,P,f,it,soft,only):
        E=[e for e in s.env() if only is None or e[0].rstrip('LR') in only];D=np.empty((len(P),len(E)),np.float32)
        for i,(n,a,b,r) in enumerate(E):
            a=np.array(a,np.float32);d=np.array(b,np.float32)-a;q=P-a;t=np.clip(q@d/(d@d),0,1);D[:,i]=np.linalg.norm(q-t[:,None]*d,axis=1)-r
            if n[-1] in 'LR' and n[:-1] not in('clav',):D[:,i]+=np.where(P[:,0]*(1 if n[-1]=='L' else -1)<-.004,.2,0)
        w=np.exp(-(D-D.min(1,keepdims=True))/soft);w[w<.02]=0;w/=w.sum(1,keepdims=True)
        if f is not None:
            for i in range(w.shape[1]):
                m=w[:,i]>0
                if not m.any() or m.all():continue
                for _ in range(it//2+1):m2=np.zeros(len(P),bool);m2[f[m[f].any(1)].ravel()]=True;m=m|m2
                q=f[m[f].all(1)]
                if not len(q):continue
                u=np.nonzero(m)[0];I=np.zeros(len(P),np.int32);I[u]=np.arange(len(u));q=I[q];va=VA(q,len(u));x=w[u,i]
                for _ in range(it):x=va(x)
                w[u,i]=x
            w/=w.sum(1,keepdims=True)+1e-9
        W=np.zeros((len(P),len(s.names)),np.float32)
        for i,e in enumerate(E):W[:,s.ix[e[0]]]=w[:,i]
        for S,x in SD:
            a=np.array(s.J['fore'+S]);d=np.array(s.J['hand'+S])-a;t=np.clip((P-a)@d/(d@d),0,1);k=s.ix['fore'+S];c=ss(t,.15,.95);W[:,s.ix['ftw'+S]]+=W[:,k]*c;W[:,k]*=1-c
        return W
    def one(s,n,bone):
        W=np.zeros((n,len(s.names)),np.float32)
        for q,w in (bone.items() if isinstance(bone,dict) else ((bone,1.),)):W[:,s.ix[q]]=w
        return W
ZM=1.5325
# =====================================================================  body shape
def torso(s,arms=True):
    f=s.fem;b=s.b;o=[ell((0,.008,1.255),((.146-.024*f)*b,(.098-.012*f)*b,.185),k=.05),ell((0,.006,1.09),((.122-.016*f)*b,(.086-.006*f)*b,.16),k=.06),ell((0,.012,.935),((.142+.012*f)*b,(.105+.004*f)*b,.115),k=.06)]
    for x in(1,-1):
        o+=[cap((.035*x,.022,1.445),(s.sw*.93*x,.016,1.383),.036-.006*f,.036-.004*f,k=.035),ell((s.sw*x,.014,1.366),(.053-.009*f)*b,k=.03),ell((.062*x,.066,.90),(.075*b,.07*b,.08),k=.03)]
        if f<.5:o+=[ell((.066*x,-.062*b,1.290),(.076*b,.032,.050),k=.032,R=Matrix.Rotation(-.25*x,3,'Y')),ell((.1*x,.06,1.25),(.055,.04,.12),k=.04),ell((.034*x,-.081*b,1.10),(.026,.010,.09),k=.02)]
        else:o+=[ell((.066*x,-.075,1.245),(.056,.052,.056),k=.03)]
    for x in(1,-1):o.append(cap((.012*x,-.052+.007*f,1.392),(s.sw*.8*x,-.022+.004*f,1.407),.0078-.0018*f,.0066-.0016*f,k=.014))
    if s.belly:o.append(ell((0,-.045,1.05),(.105*b,.07+.03*s.belly,.115),k=.05))
    return o
def limbs(s):
    b=s.b;f=s.fem;o=[]
    for x in(1,-1):
        T=lambda p:(p[0]*x,p[1],p[2]);sh,el,wr=s.sh,s.el,s.wr;bl=1-.14*f;q=lambda a,b_,t:a.lerp(b_,t)
        o+=[cap(T(sh),T(el),.046*b*bl,.036*b*bl,k=.03),ell(T(q(sh,el,.52)+V((-.004,-.012,0))),(.034*bl*b,.034*bl*b,.07),k=.03,R=Matrix.Rotation(-.64*x,3,'Y')),cap(T(el),T(wr),.036*b*bl,.0245*bl,k=.02),cap(T(q(el,wr,.12)),T(q(el,wr,.5)),.036*b*bl,.03*b*bl,k=.02)]
        o+=[cap(T(s.hip+V((0,0,.0))),T(s.kn),(.083+.006*f)*b,.051*b,k=.03),cap(T(s.kn),T(s.an),.047*b,.031,k=.02),ell(T(s.kn.lerp(s.an,.3)+V((.002,.018,0))),(.045*b,.046*b,.10),k=.025),ell(T(s.kn+V((0,-.022,.0))),(.034,.03,.042),k=.02)]
    return o
def handops(s,x,lod):
    T=lambda p:(p[0]*x,p[1],p[2]);H=s.H;h=s.hh;pal=[cap(T(H(.004,t*.45,-.002)),T(H(.082,t,-.003)),.0135*h,.0118*h,k=.012) for t in(.029,.0105,-.009,-.026)]
    pal+=[cap(T(H(.018,.018,.008)),T(H(.052,.034,.011)),.0145*h,.0125*h,k=.012),cap(T(H(.018,-.018,.006)),T(H(.055,-.024,.006)),.012*h,k=.012)]
    fi=[]
    for q in FN+['thu']:
        r=(.0092,.0086,.0079,.0070) if q!='thu' else (.0128,.0115,.0100,.0085);z=.9 if q=='pin' else 1.;z*=1-.06*s.fem
        for k in range(3):fi.append(cap(T(s.fg[q][k]),T(s.fg[q][k+1]),r[k]*h*z,r[k+1]*h*z,k=.0012))
        if q!='thu':fi.append(ell(T(s.fg[q][1]),.0096*h*z,k=.004))
    pal.append(grp(fi,k=.007));return pal
def footops(s,x):
    T=lambda p:(p[0]*x,p[1],p[2]);c=s.an;o=[cap(T((c.x,.03,.06)),T((c.x,.045,.033)),.034,.032,k=.02),cap(T((c.x,.0,.062)),T((c.x+.006,-.095,.026)),.034,.026,k=.03),cap(T((c.x-.022,-.09,.022)),T((c.x+.034,-.075,.02)),.022,.020,k=.02)]
    for i,(a,l,r) in enumerate(((-.022,.06,.0145),(-.003,.058,.0108),(.012,.052,.010),(.026,.044,.0095),(.039,.033,.009))):o.append(cap(T((c.x+a,-.09+.004*i,.020)),T((c.x+a*1.12,-.098-l+.006*i,.0125)),r,r*.92,k=.007))
    o.append(Op('i',lambda X,Y,Z:np.where(Z<.15,.002-Z,-1.),k=.004));return o
def headops(s,L):
    f=s.fem;w=s.fv;o=[cap((0,.02,1.41),(0,.012,1.53),.056-.010*f,.053-.010*f,k=.03),ell((0,.02,1.632),(.087,.101,.092),k=.02),ell((0,-.022,1.567),(.071-.003*f+w['wide'],.075,.085),k=.03)]
    o+=[ell((0,-.036,1.660),(.066,.054,.052),k=.03),cap((0,-.075-w['chin']*.8,1.499-w['chin']),(0,-.066,1.512),.0205-.0045*f,.024,k=.03)]
    for x in(1,-1):
        o+=[cap(((.050-.005*f+w['jaw'])*x,.0,1.540+.004*f),(.016*x,-.066,1.500-w['chin']*.7),.021-.004*f,.020-.004*f,k=.03),ell((.042*x,-.063-w['cheek']*.5,1.565),(.030,.026,.025),k=.022),cap((.014*x,-.088,1.6285+.001*f),(.052*x,-.070,1.632),.0095-.0035*f+w['brow'],.008-.003*f+w['brow']*.5,k=.018),
            ell((s.eye.x*x,-.101,1.604),(.023,.021,.0145),k=.012,m='s')]
    # nose
    o+=[cap((0,-.092,1.613),(0,-.1165-w['nl'],1.576),.0075-.0008*f+w['nw']*.4,.0105-.001*f+w['nw']*.6,k=.014),cap((0,-.099-w['nb'],1.597),(0,-.106-w['nl'],1.588),.0068,k=.010),ell((0,-.1165-w['nl'],1.573-w['nb']*.6),(.0115-.001*f+w['nw'],.0115,.0098),k=.007)]
    for x in(1,-1):o+=[ell((.0118*x+w['nw']*x,-.104-w['nl']*.6,1.569),(.0088,.0115,.0075),k=.006),ell(((.0068+w['nw']*.6)*x,-.112-w['nl']*.7,1.5615-w['nb']*.3),(.0040,.0060,.0035),k=.003,m='s')]
    # lips round a slit that is closed later
    o+=[ell((0,-.076,1.533),(.036,.024,.021),k=.016)]
    for x in(1,-1):
        g=lambda a,z:(a*x,-.0985+a*a*18,z+a*a*8)
        o+=[cap(g(.005,ZM+.0085),g(.016,ZM+.0070),.0056+.0006*f+w['lip'],.0050+w['lip'],k=.006),cap(g(.016,ZM+.0070),g(.026,ZM+.0025),.0050,.0024,k=.006),cap(g(0,ZM-.0092),g(.013,ZM-.0082),.0070+.0008*f+w['lip'],.0062+w['lip'],k=.006),cap(g(.013,ZM-.0082),g(.025,ZM-.0002),.0062,.0024,k=.006)]
    def slit(X,Y,Z):
        c=Z-ZM-X*X*8.;return np.maximum(np.sqrt(c*c+1e-9)-.0024,(np.sqrt((X/.0255)**2+((Y+.088)/.030)**2)-1)*.02)
    o.append(Op('s',slit,A3(-.05,-.15,1.50),A3(.05,-.03,1.56),k=.002))
    for x in(1,-1):
        R=Matrix.Rotation(.42*x,3,'Z')@Matrix.Rotation(-.12*x,3,'Y')@Matrix.Rotation(.16,3,'X');c=(.0885*x,.014,1.589)
        o+=[grp([ell(c,(.0105,.0205,.032),R=R,k=.004),ell((c[0]-.001*x,c[1]+.004,c[2]-.022),(.009,.013,.015),k=.008),ell((c[0]+.010*x,c[1]-.004,c[2]+.003),(.0085,.0125,.0205),R=R,k=.005,m='s'),ell((c[0]+.002*x,c[1]-.015,c[2]-.002),(.006,.005,.009),k=.005)],k=.008)]
    return o
def bodyops(s,lod=0):
    o=torso(s)+limbs(s)
    for x in(1,-1):
        o+=handops(s,x,lod)+footops(s,x)
    if s.fem<.5:o.append(ell((0,-.098*s.b-.05*s.belly,1.045),(.007,.014,.009),k=.010,m='s'))
    return o+headops(s,lod)
def bodyax(s,lod):
    q=(1,2.9)[lod>0];hx=s.wr.x-.03
    x=axis((-.72,-hx,.0037*q),(-hx,-.108,.0085*q),(-.108,.108,.0031*q),(.108,hx,.0085*q),(hx,.72,.0037*q));y=axis((-.19,-.13,.0055*q),(-.13,.045,.0027*q),(.045,.2,.0062*q));z=axis((-.012,.06,.0045*q),(.06,.74,.011*q),(.74,.99,.0037*q),(.99,1.40,.0085*q),(1.40,1.47,.005*q),(1.47,1.655,.0028*q),(1.655,1.75,.005*q));return x,y,z
def jawweight(P):
    """0 above the mouth, 1 on the lower lip and chin, fading to the ears and neck"""
    x,y,z=np.abs(P[:,0]),P[:,1],P[:,2];line=ZM+x*x*8+np.clip(y+.075,0,1)*.38;inner=np.maximum(ss(x,.022,.034),ss(y,-.080,-.055));wd=.0012+inner*.030
    return ss(line-z,-wd*.5,wd)*ss(z,1.445,1.485)*(1-ss(y,-.02,.035))
def skinparts(s,L,lod=0):
    """body, eyes and lids as parts. returns parts and the body ops"""
    ops=bodyops(s,lod);v,f=nets(ops,bodyax(s,lod));hd=(v[:,2]>1.44)&(np.abs(v[:,0])<.12);jw=np.where(hd,jawweight(v),0);sk=rgb(L['skin']);c=np.tile(sk,(len(v),1));fem=s.fem
    x,y,z=np.abs(v[:,0]),v[:,1],v[:,2]
    lipc=rgb(L['lip']);up=ZM+x*x*8;dl=np.sqrt((x/.0265)**2+(np.where(z>up,(z-up)/.0140,(up-z)/.0165))**2);lm=(1-ss(dl,.80,1.02))*(y<-.082)*hd;c=mix(c,lipc,lm*(.85 if fem else .62))
    bl=np.exp(-(((x-.045)/.020)**2+((z-1.568)/.017)**2))*(y<-.04)*hd;c=mix(c,sk*np.array([1.25,.72,.62]),bl*.38);no=np.exp(-((x/.014)**2+((z-1.572)/.014)**2))*(y<-.10);c=mix(c,sk*np.array([1.2,.78,.70]),no*.35)
    ea=((x>.083)&hd);c=mix(c,sk*np.array([1.2,.75,.66]),ea*.35)
    if L.get('stubble') and not fem:
        st=np.maximum(ss(ZM+.022-np.clip(y+.06,0,1)*-.35-z,0,.02)*ss(z,1.455,1.485),0)*(y<.0)*hd*(1-lm);c=mix(c,rgb(L['hair'])*.6+sk*.25,st*L['stubble'])
    eyr=np.sqrt(((x-s.eye.x)/.028)**2+((z-1.602)/.021)**2);c=mix(c,sk*np.array([.72,.60,.58]),(1-ss(eyr,.6,1.25))*(y<-.05)*hd*.36)
    if fem<.5:c=mix(c,sk*np.array([.62,.5,.48]),(1-ss(np.sqrt((x-.083)**2+(z-1.272)**2),.008,.0125))*(y<0)*.75);c=mix(c,sk*.5,(1-ss(np.sqrt(x**2+(z-1.045)**2),.003,.009))*(y<-.05)*.7)
    for S,sg in SD:
        Pm=v*np.array([sg,1,1],np.float32)
        for q in FN+['thu']:
            tip=np.array(s.fg[q][3]);d=np.array((s.fg[q][3]-s.fg[q][2]).normalized());n=np.array(s.hn) if q!='thu' else np.array((s.hn*.65-s.ht*.75).normalized())
            o=tip-n*.0065*s.hh-d*.0005;r=Pm-o;a=r@d;h=r@n;b=np.sqrt(np.maximum((r*r).sum(1)-a*a-h*h,0));c=mix(c,sk*.45+np.array([.42,.25,.2]),(1-ss(np.sqrt((a/.0072)**2+(b/.0058)**2),.8,1.1))*(h<.0035)*.8)
        c=mix(c,sk*np.array([1.32,1.12,1.05]),ss((Pm-np.array(s.wr))@np.array(s.hn),.004,.012)*ss((Pm-np.array(s.wr))@np.array(s.hf),.0,.03)*.55)
    c=mix(c,sk*np.array([1.2,1.05,1.]),(1-ss(z,.004,.012))*.5)
    ins=hd&(x<.024)&(y>-.0905)&(y<-.05)&(np.abs(z-up)<.0075);c=mix(c,np.array([.045,.008,.008]),ins*1.)
    v=v.copy();v[:,2]+=jw*.0046                      # close the mouth
    W=s.weights(v,f,it=12 if not lod else 5);k=s.ix['jaw'];W*=(1-jw)[:,None];W[:,k]+=jw;body=Part(v,f,SKIN,c,W);out=[body]
    # eyes, lids
    for S,sg in SD:
        e=np.array(s.eye)*[sg,1,1];n,m=(20,18) if not lod else (10,8);th=np.radians([.5,7,13.4,14.2,22,30,32,34,35,46,60,75,95,125,179.5] if not lod else [1,13,14.5,31,35.5,60,95,179])
        a=np.arange(n)*2*np.pi/n;vv=[];cc=[];ir=rgb(L['iris'])
        for t in th:
            for q in a:vv.append((math.sin(t)*math.cos(q),-math.cos(t),math.sin(t)*math.sin(q)));g=math.degrees(t);cc.append((.004,.003,.003) if g<14 else tuple(ir*(.55+1.1*(g/33)**2)*(1+.25*math.sin(q*7))) if g<31 else tuple(ir*.18) if g<34.4 else (.86,.84,.81) if g<60 else (.75,.62,.58))
        vv=np.array(vv)*s.er+e;i=np.arange(len(th)-1)[:,None]*n;j=np.arange(n)[None,:];ff=np.stack(np.broadcast_arrays(i+j,i+(j+1)%n,i+n+(j+1)%n,i+n+j),-1).reshape(-1,4);out.append(Part(vv,ff,EYE,np.array(cc),s.one(len(vv),'eye'+S)))
        na=31 if not lod else 11;az=np.radians(np.linspace(-66,104,na)*sg);u=az/np.radians(63);op=L.get('open',1.)
        for up_,bn in((1,'lidU'),(-1,'lidD')):
            shp=np.clip(1-u*u,0,1)**.62;ed=np.radians(((28.+3*fem)*op if up_>0 else -17.5)*shp+np.clip(3.5*u*sg,-4,5)*(1 if up_>0 else .7)-1.);rows=[];rr=[];cr=[]
            lash=rgb('#140a08') if fem else sk*.32
            prof=[(0,1.004,1),(0,1.075,1),(.05,1.095,.9),(.13,1.103,.15),(.22,1.108,0),(.32,1.11,0),(.45,1.11,0),(.6,1.107,0),(.8,1.095,0),(1,1.066,0)] if not lod else [(0,1.0,1),(0,1.09,1),(.25,1.12,0),(.5,1.14,0),(.75,1.14,0),(1,1.1,0)]
            for t,r,dk in prof:
                el=ed+(np.radians(76 if up_>0 else -100)-ed)*t;rows.append(np.stack([np.sin(az)*np.cos(el),-np.cos(az)*np.cos(el),np.sin(el)],1)*(s.er*r));cr.append(np.tile(sk*np.array([.86,.74,.70])*(1-dk*(.8 if up_>0 else .3))+lash*dk*(.8 if up_>0 else .3),(na,1)))
            vv=np.concatenate(rows)+e;m=len(rows);i=np.arange(m-1)[:,None]*na;j=np.arange(na-1)[None,:];ff=np.stack(np.broadcast_arrays(i+j,i+j+1,i+na+j+1,i+na+j),-1).reshape(-1,4)
            if (up_<0)!=(sg<0):ff=ff[:,::-1]
            out.append(Part(vv,ff,SKIN,np.concatenate(cr),s.one(len(vv),bn+S)))
        nt=9 if not lod else 5;t=np.radians(np.linspace(.5,96,nt))[:,None];a=np.arange(n)[None,:]*2*np.pi/n;q=np.stack(np.broadcast_arrays(np.sin(t)*np.cos(a),np.sin(t)*np.sin(a),np.cos(t)),-1).reshape(-1,3)@np.array(Matrix.Rotation(rad(-45),3,'X')).T;i=np.arange(nt-1)[:,None]*n;j=np.arange(n)[None,:];ff=np.stack(np.broadcast_arrays(i+j,i+n+j,i+n+(j+1)%n,i+(j+1)%n),-1).reshape(-1,4);out.append(Part(q*s.er*1.078+e,ff,SKIN,sk*np.array([.86,.74,.70]),s.one(len(q),'lidU'+S)))      # the lid's hidden half: no white above it when the eye shuts
        for aa,ee,rr in((-20,17,.0027),(16,-13,.0013)):
            aa,ee=rad(aa),rad(ee);d=np.array([math.sin(aa)*math.cos(ee),-math.cos(aa)*math.cos(ee),math.sin(ee)]);vv,ff=sph(e+d*s.er*1.0,(rr,rr*.35,rr),10,6,V(d).to_track_quat('-Y','Z').to_matrix());out.append(Part(vv,ff,EYE,(1,1,1),s.one(len(vv),'head')))
    if not lod:                                      # teeth
        a=np.linspace(-1,1,13);C=np.stack([a*.021,-.090+a*a*.018,np.full(13,ZM+.0062)],1);vv,ff=tubes(C[None],.0042,8,up=(0,1,0),flat=.5);out.append(Part(vv,ff,EYE,(.78,.74,.66),s.one(len(vv),'head')))
        C[:,2]-=.0095;C[:,1]+=.004;vv,ff=tubes(C[None],.0036,8,up=(0,1,0),flat=.5);out.append(Part(vv,ff,EYE,(.62,.57,.5),s.one(len(vv),'jaw')))
    return out,ops
# =====================================================================  materials (shared by everybody, colour comes from the mesh)
def _mat(i):
    n=['p_skin','p_cloth','p_hair','p_gold','p_eye','p_leather'][i]
    if n in B._M:return B._M[n]
    m,nt,b=B._nt(n);L=nt.links.new;a=B._n(nt,'ShaderNodeAttribute',attribute_name='Col');I=b.inputs;src=a.outputs['Color']
    if i!=GOLD:L(src,I['Base Color'])
    def bump(scale,st,dist,detail=3,sc=None):
        c=B._n(nt,'ShaderNodeAttribute',attribute_name='rest');t=B._n(nt,'ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=detail;v=c.outputs['Vector']
        if sc:mp=B._n(nt,'ShaderNodeMapping');mp.inputs['Scale'].default_value=sc;L(v,mp.inputs['Vector']);v=mp.outputs[0]
        L(v,t.inputs['Vector']);q=B._n(nt,'ShaderNodeBump');q.inputs['Strength'].default_value=st;q.inputs['Distance'].default_value=dist;L(t.outputs[0],q.inputs['Height']);L(q.outputs[0],I['Normal'])
    if i==SKIN:I['Roughness'].default_value=.55;I['Specular IOR Level'].default_value=.32;I['Subsurface Weight'].default_value=.10;I['Subsurface Radius'].default_value=(.012,.0045,.002);I['Subsurface Scale'].default_value=1.;bump(260,.10,.002)
    if i==CLOTH:I['Roughness'].default_value=.88;I['Specular IOR Level'].default_value=.2;I['Sheen Weight'].default_value=.25;I['Sheen Roughness'].default_value=.4;bump(420,.25,.002,2)
    if i==HAIR:I['Roughness'].default_value=.5;I['Specular IOR Level'].default_value=.35;bump(200,.4,.002,2,(1,1,.12))
    if i==GOLD:I['Base Color'].default_value=B.rgb('#e2a63a');I['Metallic'].default_value=1.;I['Roughness'].default_value=.27
    if i==EYE:I['Roughness'].default_value=.12;I['Specular IOR Level'].default_value=.6;I['Coat Weight'].default_value=.25;I['Coat Roughness'].default_value=.03;g=B._n(nt,'ShaderNodeMath',operation='GREATER_THAN');g.inputs[1].default_value=.97;L(a.outputs['Fac'],g.inputs[0]);I['Emission Color'].default_value=(1,1,1,1);L(g.outputs[0],I['Emission Strength'])
    if i==LEATHER:I['Roughness'].default_value=.6
    B._M[n]=m;return m
def toobj(name,parts,s,arm,col=None):return _obj(name,merge(parts),s,arm,col)
def _obj(name,d,s,arm,col=None):
    v,f,c,W,m=d;me=bpy.data.meshes.new(name);n=len(f);me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(n*4);me.loops.foreach_set('vertex_index',f.ravel().astype(np.int32));me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(n,dtype=np.int32)*4);me.polygons.foreach_set('material_index',m)
    for i in range(6):me.materials.append(_mat(i))
    a=me.attributes.new('Col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate([np.clip(c,0,1),np.ones((len(c),1),np.float32)],1).astype(np.float32).ravel());a=me.attributes.new('rest','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',v.ravel());me.update();me.validate();me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    o=bpy.data.objects.new(name,me)
    top=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,top,1);w/=w.sum(1,keepdims=True)+1e-9;w=np.round(w*200)/200
    for i,nm in enumerate(s.names):o.vertex_groups.new(name=nm)
    for i in range(len(s.names)):
        r,k=np.nonzero(top==i);q=w[r,k];g=o.vertex_groups[i]
        for lv in np.unique(q):
            if lv>0:g.add(r[q==lv].tolist(),float(lv),'REPLACE')
    if arm:md=o.modifiers.new('arm','ARMATURE');md.object=arm;md.use_deform_preserve_volume=True;o.parent=arm
    B.link(o,col);return o
def rig(s,name,col=None):
    ad=bpy.data.armatures.new(name);ao=bpy.data.objects.new(name,ad);bpy.context.scene.collection.objects.link(ao);vl=bpy.context.view_layer;vl.objects.active=ao;bpy.ops.object.mode_set(mode='EDIT')
    for n in s.names:e=ad.edit_bones.new(n);e.head=s.J[n];e.tail=s.J[n]+V((0,.04,0));e.roll=0
    for n in s.names:
        if s.par[n]:ad.edit_bones[n].parent=ad.edit_bones[s.par[n]]
    bpy.ops.object.mode_set(mode='OBJECT')
    if col:bpy.context.scene.collection.objects.unlink(ao);col.objects.link(ao)
    for b in ao.pose.bones:b.rotation_mode='QUATERNION'
    ao.hide_render=True;return ao
# =====================================================================  clothes, hair, ornaments
def onskin(ops,P,off=0.,it=6):
    P=np.asarray(P,np.float32).copy()
    for _ in range(it):d=evp(ops,P)-off;g=grad(ops,P);P-=np.clip(d/np.maximum((g*g).sum(1),.25),-.03,.03)[:,None]*g
    g=grad(ops,P);return P,g/(np.linalg.norm(g,axis=1,keepdims=True)+1e-9)
def cloth(ops,lo,hi,h,lod=0,relax=3):
    h=h*(2.7 if lod else 1);return nets(ops,[axis((lo[i]-.012,hi[i]+.012,h)) for i in range(3)],relax,False)
def shell(base,grow,clips,disp=None,k=.006):
    g=grp(base,grow=grow,k=.01);o=[g]
    if disp:o.append(Op('d',disp,g.lo,g.hi))
    for c in clips:o.append(Op('i',c,g.lo,g.hi,k))
    return o
def nearW(s,P,bv,bW):
    out=np.empty((len(P),bW.shape[1]),np.float32)
    for i in range(0,len(P),256):
        q=P[i:i+256];out[i:i+256]=bW[np.argmin(((q[:,None]-bv[None])**2).sum(2),1)]
    return out
def legcloth(s,hem,r2,r3,amp=1.,seed=0.,k=.03,r1=.108,n=11):
    """dhoti: two draped legs joined at the hips, folds that run down each leg"""
    b=s.b;h=s.hip;kn=s.kn;an=s.an;o=[ell((0,.008,.935),(.150*b,.122*b,.095),k=.05)]+[ell((.060*x,.062,.905),(.090*b,.090*b,.098),k=.04) for x in(1,-1)]
    for x in(1,-1):
        T=lambda p:(p[0]*x,p[1],p[2]);e=kn.lerp(an,(kn.z-hem)/(kn.z-an.z)) if hem<kn.z else kn;o+=[cap(T(h+V((.004,0,.01))),T(kn),r1*b,r2*b,k=k),cap(T(kn),T(e+V((.002,.004,-.02))),r2*b,r3*b,k=.03)]
    lo,hi=A3(-.32,-.22,hem-.02),A3(.32,.22,1.03)
    def disp(X,Y,Z):
        sg=np.where(X>=0,1.,-1.);a=np.arctan2(X*sg-.098,-(Y-.0))+.0;t=np.clip((.95-Z)/(.95-hem),0,1);fade=ss(np.abs(X),.004,.05);p=np.sin(a*n+1.6*np.sin(Z*5.5+sg*1.7+seed)+.9*np.sin(a*3+seed*sg)+seed);p=np.sign(p)*np.abs(p)**.75;q=np.sin((Z*1.0+np.abs(X)*.75+np.abs(Y)*.25)*78+seed+sg)
        return -(amp*(.0022+.0085*t)*(p*.8+.2)*fade+.0032*amp*q*ss(Z,hem+.25,hem+.42)*(1-ss(Z,.93,.99)))
    o.append(Op('d',disp,lo,hi))
    # front pleats hanging from the waist
    e=max(hem+.07,.30);w=.05
    def pl(X,Y,Z):
        t=np.clip((.99-Z)/(.99-e),0,1);yy=-.128*b-.012*np.sin(t*2.6);ww=w*(.62+.55*t);fold=.0105*np.sin(X/ww*8.5+.8*np.sin(Z*7))*(.5+.5*t);dx=np.abs(X)-ww;dy=np.abs(Y-yy+fold)-.013;dz=np.maximum(e-Z+.02*np.sin(X*30),Z-.99);return np.minimum(np.maximum(np.maximum(dx,dy),dz),0)+np.sqrt(np.maximum(dx,0)**2+np.maximum(dy,0)**2+np.maximum(dz,0)**2)-.004
    o.append(Op('u',pl,A3(-.12,-.20,e-.04),A3(.12,-.05,1.02),.012))
    o.append(Op('i',lambda X,Y,Z:np.maximum(hem+.007*np.sin(X*60+Y*40)-Z,Z-1.0),lo,hi,.005))
    for x in(1,-1):
        T=lambda p:(p[0]*x,p[1],p[2]);c=kn.lerp(an,(kn.z-hem)/(kn.z-an.z));o.append(cap(T(c+V((0,0,.05))),T(c-V((0,0,.06))),max(.03,r3*b-.017),k=.006,m='s'))
    return o,lo,hi
def dhotiW(s,v,f):
    W=s.weights(v,f,it=16,soft=.03,only=('hips','thigh','shin'));z=v[:,2];x=v[:,0];h=ss(z,.86,.97)[:,None]*.85;W=W*(1-h);W[:,s.ix['hips']]+=h[:,0]
    m=(np.exp(-(x/.045)**2)*ss(-v[:,1],.06,.11))[:,None]*.95;a=ss(z,.62,.95);M=np.zeros_like(W);M[:,s.ix['hips']]=a*.9+.10;l=ss(x,-.05,.05);M[:,s.ix['thighL']]=(.90-a*.9)*l;M[:,s.ix['thighR']]=(.90-a*.9)*(1-l);return W*(1-m)+M*m
def skirt(s,hem=.03,r0=.205,amp=1.,seed=0.,pleat=1.):
    lo,hi=A3(-.36,-.34,hem-.02),A3(.36,.34,1.04);b=s.b
    def fn(X,Y,Z):
        t=np.clip((1.0-Z)/(1.0-hem),0,1);hp=np.exp(-((Z-.90)/.12)**2);rx=(.132+.035*hp)*b*(1-t)+(r0+.02)*t+.03*np.minimum(t*6,1)*(1-t);ry=(.104+.024*hp)*b*(1-t)+r0*.9*t+.03*np.minimum(t*6,1)*(1-t);a=np.arctan2(X,-Y);fr=np.exp(-(a/.50)**2)*pleat;p=np.sin(a*15+1.3*np.sin(Z*4+seed)+seed)*(1-fr)+np.sin(a*30+.5*np.sin(Z*6))*fr*1.0
        sw=np.sin(Z*46+a*2.6+seed)*np.exp(-((Z-.74)/.16)**2)*(1-fr);d=(np.sqrt((X/rx)**2+((Y-.008)/ry)**2)-1)*np.minimum(rx,ry)-amp*((.0015+.0095*t)*p+.0030*sw+fr*.012*np.minimum(t*5,1));return np.maximum(d,np.maximum(hem-Z,Z-1.02))
    return [Op('u',fn,lo,hi,.001),Op('s',lambda X,Y,Z:np.maximum((np.sqrt(X**2+(Y/.9)**2)-r0+.022),Z-hem-.05),lo,hi,.006)],lo,hi
def skirtW(s,v):
    z=v[:,2];h=ss(z,.70,.95);k=1-ss(z,.40,.56);l=ss(v[:,0],-.12,.12);W=np.zeros((len(v),len(s.names)),np.float32);W[:,s.ix['hips']]=h
    for S,q in(('L',l),('R',1-l)):W[:,s.ix['thigh'+S]]=(1-h)*(1-k)*q;W[:,s.ix['shin'+S]]=(1-h)*k*q
    return W
def sash(s,z0=1.0,hw=.042,grow=.03,seed=0.):
    b=s.b;g=[ell((0,.008,1.0),(.140*b,.108*b+.03*s.belly,.13),k=.03)]
    return shell(g,grow-.012,[lambda X,Y,Z:np.abs(Z-z0+.10*Y*0+.012*np.sin(np.arctan2(X,-Y)+seed))-hw],lambda X,Y,Z:-.0042*np.sin((Z+.013*np.sin(np.arctan2(X,-Y)*2+seed))*300)-.002*np.sin(np.arctan2(X,-Y)*9+Z*50),.012),A3(-.24,-.22,z0-hw-.03),A3(.24,.22,z0+hw+.03)
def diag(s,ops,p0,ang,hw,grow,seed=0.,fr=.021,zmin=.98):
    """a cloth wound over the left shoulder: a slab cut out of the grown body"""
    n=(math.cos(ang),-math.sin(ang));q=lambda X,Z:(X-p0[0])*n[0]+(Z-p0[1])*n[1]
    def disp(X,Y,Z):
        u=q(X,Z);return -(.0044*np.sin(u*2*np.pi/fr+1.1*np.sin(Z*9+Y*14+seed))+.0022*np.sin(u*2*np.pi/fr*.43+seed+Y*20))+.022*(1-ss(Z,1.02,1.10))
    return shell(ops,grow+.003,[lambda X,Y,Z:np.abs(q(X,Z)-.12*(Y*0))-hw,lambda X,Y,Z:zmin-Z],disp,.010)
def backfall(s,ops,x0,hw,z0,z1,grow):
    return shell(ops,grow,[lambda X,Y,Z:np.abs(X-x0+.15*(1.4-Z)*0)-hw,lambda X,Y,Z:np.maximum(z0-Z,Z-z1),lambda X,Y,Z:-.02-Y],lambda X,Y,Z:-.0045*np.sin((X-x0)*2*np.pi/.024+.8*np.sin(Z*11))+.026*(1-ss(Z,1.02,1.10)),.008)
def tail(s,col,x0=-.075,w=.036,L=.36,seed=0.,edge=None):
    n=28;m=14;t=np.linspace(0,1,m);C=np.stack([np.full(m,x0)+.012*np.sin(t*2+seed),-.140*s.b-.012*np.sin(t*3),1.0-L*t],1);v,f=tubes(C[None],1.,n,up=(0,-1,0),sec=lambda p,q:w*(.55+.6*q**.6)*(.30+.70*abs(math.sin(p))),flat=.42);u=(v[:,0]-np.repeat(C[:,0],n));v[:,1]+=.007*np.sin(u*260+seed)*np.repeat(np.minimum(t*3,1),n)
    c=np.tile(col,(len(v),1));
    if edge is not None:c[np.repeat(t,n)>.88]=edge
    W=np.zeros((len(v),len(s.names)),np.float32);q=np.repeat(t,n);W[:,s.ix['tail1']]=ss(q,.3,.75);W[:,s.ix['tail0']]=ss(q,.0,.15)*(1-ss(q,.3,.75));W[:,s.ix['hips']]=1-W.sum(1);return Part(v,f,CLOTH,c,W)
def ring(c,ax,r,t,n=26,m=8,sec=None,bead=0):
    ax=V(ax).normalized();u=ax.orthogonal().normalized();w=ax.cross(u);a=np.arange(n)*2*np.pi/n;C=np.array(c)[None]+np.cos(a)[:,None]*np.array(u)*r+np.sin(a)[:,None]*np.array(w)*r
    if bead:return balls(C,t,8,6)
    return tubes(C[None],t,m,closed=True,up=tuple(ax),sec=sec)
def turban(s,L,lod=0):
    """wound bands over a dome; each band keeps its own long folds"""
    r=random.Random(L['seed']+5);sz=L.get('turban_size',1.);col=rgb(L['turban']);st=rgb(L['turban2']) if L.get('turban2') else col*.78;out=[];n=40 if not lod else 16;m=18 if not lod else 7;dirc=r.choice((1,-1));hw=.0245*sz
    v,f=sph((0,.016,1.668),(.088*sz,.100*sz,.082*sz),24 if not lod else 12,12 if not lod else 6);a=np.arctan2(v[:,0],v[:,1]);d=v-np.array([0,.016,1.668]);v=v+d*(.05*np.sin(d[:,2]*150+d[:,0]*120*dirc))[:,None];out.append(Part(v,f,CLOTH,mix(np.tile(col,(len(v),1)),st,(np.sin(d[:,2]*150+d[:,0]*120*dirc)>.55)*.8),s.one(len(v),'head')))
    lay=[(1.654,.0890,.1040,.15,1.0),(1.666,.0945,.1090,-.20,1.05),(1.676,.0965,.1115,.30,1.1),(1.693,.0930,.1085,-.30,1.08),(1.709,.0835,.0985,.28,1.0),(1.724,.0680,.0820,-.24,.95),(1.737,.047,.060,.22,.9)]
    if lod:lay=lay[::2]+[lay[-1]]
    for i,(z,rx,ry,tl,wd) in enumerate(lay):
        a=np.arange(n)*2*np.pi/n;z=1.648+(z-1.648)*(1+(sz-1)*2.2);rx*=1+(sz-1)*.9;ry*=1+(sz-1)*.9;tl=tl*dirc*r.uniform(.8,1.2);C=np.stack([np.cos(a)*rx,.016+np.sin(a)*ry,z+np.cos(a)*rx*tl-np.sin(a)*ry*.16+.0025*np.sin(a*3+i)],1);U=np.stack([np.cos(a)*.8,np.sin(a)*.8,np.full(n,.60*min(1,i/4.))],1)
        ph=r.uniform(0,6);v,f=tubes(C[None],hw*wd,m,closed=True,up=U,sec=lambda p,q:1+.085*math.sin(p*7+ph+2*math.sin(q*6.28)),flat=.62);k=np.tile(np.arange(m),n);sn=np.sin(k*2*np.pi/m*(4 if L.get('turban2') else 7)+ph+np.repeat(np.sin(a*2)*1.2,m));c=mix(np.tile(col,(len(v),1)),st,np.clip((sn-.25)*3,0,1)*(.85 if L.get('turban2') else .45));out.append(Part(v,f,CLOTH,c,s.one(len(v),'head')))
    if L.get('turban_tail',1):                       # tucked end
        t=np.linspace(0,1,8);C=np.stack([(.062+.018*np.sin(t*2.4))*dirc,.095+.022*t,1.668-.10*t],1);v,f=tubes(C[None],.021,12,up=(0,1,0),sec=lambda p,q:(1-.25*q)*(1+.1*math.sin(p*5)),flat=.4);out.append(Part(v,f,CLOTH,col*.95,s.one(len(v),'head')))
    return out
def haircap(s,L,ops,lod,z0=1.555,front=1.668,vol=.010,style='short',top=2.):
    hc=rgb(L['hair']);b=[o for o in headops(s,lod)[1:4]]
    def clip(X,Y,Z):
        y=Y-.0;line=np.where(y<-.045,front+.010*np.cos(X*32)-.12*np.abs(X),0);fr=(front-.004+.0*X)-Z-(y+.055)*1.15;sidez=z0+.0*X-Z;r=np.maximum(fr,sidez);r=np.maximum(r,-(y+.034)-(Z-1.60)*1.0);return np.maximum(r+.003*np.sin(X*190+Z*60),Z-top)
    dis=(lambda X,Y,Z:-.0022*np.sin(np.arctan2(X,Z-1.60)*30+Y*70+1.5*np.sin(Y*40))-.0022*np.sin(X*60+Y*45)*np.sin(Z*50)) if style=='short' else (lambda X,Y,Z:-.0030*np.sin(np.abs(X)*330+Y*26))
    o=shell(b,vol,[clip],dis,.008);v,f=cloth(o,A3(-.12,-.13,1.50),A3(.12,.15,1.76),.0036,lod);c=np.tile(hc,(len(v),1))*(1+.35*np.sin(v[:,0:1]*400+v[:,1:2]*60)*.4);return Part(v,f,HAIR,c,s.one(len(v),'head'))
def beard(s,L,ops,body,lod,style):
    """style: 'long' chin beard, 'full' short, None; moustache 'big','thin','long' """
    r=np.random.default_rng(L['seed']+9);hc=rgb(L['beardc']);out=[];mst=L.get('moustache');nn=.35 if lod else 1.
    def put(P,D,Ln,rr,bend,W):
        n=5 if not lod else 4;v,f=strands(P,D,Ln,rr*(1.7 if lod else 1),bend,5,n);k=len(v)//len(P);c=np.repeat(hc[None]*r.uniform(.72,1.12,(len(P),1)),k,0);out.append(Part(v,f,HAIR,np.clip(c,0,1),np.repeat(W,k,0)))
    H_=s.one(1,'head')[0];J_=s.one(1,'jaw')[0]
    if style:
        v=body.v;x=np.abs(v[:,0]);y,z=v[:,1],v[:,2];top=ZM-.004+np.clip(y+.075,0,1)*.50+np.where(x>.03,.004,-.016)*1.;m=(z>1.474)&(x<.10)&(y<.004)&(z<top)&~((np.sqrt((x/.031)**2+((z-ZM+.003)/.0175)**2)<1)&(y<-.07))&(y>-.12)&(z<1.60)
        i=np.nonzero(m)[0];N=int((1150 if style=='long' else 900)*nn);i=r.choice(i,N);P=v[i];g=grad(ops,P);g/=np.linalg.norm(g,axis=1,keepdims=True);ch=np.exp(-(P[:,0]/.034)**2)*ss(-P[:,1],.045,.085)*ss(-P[:,2],-1.525,-1.50);jw=jawweight(P);jw=np.maximum(jw,ss(-P[:,1],.03,.06))
        if style=='long':Ln=.017+.082*ch*r.uniform(.65,1,N)+.012*r.random(N);D=g*(.34-.12*ch)[:,None]+np.array([0,.10,-1.])*(.75+ch)[:,None]-P*np.array([1.,0,0])*(ch*9)[:,None]*.6;bn=np.stack([-P[:,0]*3*ch,.10*ch,-.35*np.ones(N)],1);rr=.0044+.0020*ch;D=D+r.normal(0,.10,(N,3))
        else:Ln=.0095+.009*ch;D=g*.30+np.array([0,.05,-.9])+r.normal(0,.10,(N,3));bn=np.tile([0,.0,-.3],(N,1));rr=.0029
        put(P-g*.003,D,Ln,rr,bn,H_[None]*(1-jw)[:,None]+J_[None]*jw[:,None])
        if style=='long':
            o=[cap((0,-.068,1.497),(0,-.088,1.432),.029,.010,k=.02),Op('d',lambda X,Y,Z:-.0022*np.sin(X*520+Y*200+Z*20),A3(-.06,-.14,1.4),A3(.06,0,1.55))];vv,f=cloth(o,A3(-.05,-.13,1.40),A3(.05,-.02,1.54),.0032,lod);out.append(Part(vv,f,HAIR,hc*.85,s.one(len(vv),'jaw')))
    if mst:
        n=int(95*nn);
        for sg in(1,-1):
            u=r.random(n);wd=.030 if mst!='thin' else .026;P=np.stack([(.0015+u*wd*.9)*sg,np.full(n,-.112),ZM+.0195-u*.0065+r.uniform(-.0035,.0035,n)],1);P,g=onskin(ops,P);ln={'big':.021,'thin':.013,'long':.030}[mst]*(1+u*.35)
            if mst=='long':D=np.stack([.55*sg*np.ones(n),-.15*np.ones(n),-.80*np.ones(n)],1)+g*.2;bn=np.stack([.05*sg*np.ones(n),.0*u,-.5*u],1)
            else:D=np.stack([.95*sg*np.ones(n),-.1*np.ones(n),-.42+.1*u],1)+g*.22;bn=np.stack([.0*u,.12*u,(.55 if mst=='big' else .05)*u],1)
            put(P+g*.0012,D,ln,{'big':.0030,'thin':.0019,'long':.0028}[mst],bn,np.tile(H_,(n,1)))
    return out
def brows(s,L,ops,lod):
    r=np.random.default_rng(3+L['seed']);n=46 if not lod else 12;out=[];hc=rgb(L['browc']);f_=s.fem
    for S,sg in SD:
        u=np.linspace(0,1,n);w=(.0036-.0014*f_)*np.sin(np.clip(u*1.05+.2,0,1)*3.0)*1.;P=np.stack([(.013+u*.045)*sg,np.full(n,-.10)+u*.022,1.6335+.0075*np.sin(u*2.5)-.003*u+w*r.uniform(-1,1,n)+.004*f_],1);P,g=onskin(ops,P);D=np.stack([sg*np.ones(n),.25*np.ones(n)*u,.55*(1-u*1.6)],1)+g*.12;v,q=strands(P,D,.0125,(.0021-.0005*f_)*(2 if lod else 1),(0,0,-.1),5,5);out.append(Part(v,q,HAIR,hc,s.one(len(v),'brow'+S)))
    return out
def necklace(s,ops,zf,zb,w,r,n,body,bead=True,col=None,mat=GOLD,pend=0,lift=0.):
    """a string round the neck lying on the chest; zf front height, zb back height"""
    a=np.arange(n)*2*np.pi/n;fr=(1+np.cos(a))/2;P=np.stack([np.sin(a)*w*(1-.35*fr**3),-.02-np.cos(a)*np.where(np.cos(a)>0,.115,.075),zb+(zf-zb)*fr**1.25],1);P,g=onskin(ops,P,r*.8+lift,14);q=np.concatenate([P,P[:1]]);t=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]);P,g=onskin(ops,np.stack([np.interp(np.arange(n)/n*t[-1],t,q[:,i]) for i in range(3)],1),r*.8+lift)
    if bead:v,f=balls(P,r,8,6);k=len(v)//n;W=np.repeat(nearW(s,P,body.v,body.W),k,0)
    else:v,f=tubes(P[None],r,8,closed=True,up=g[None]);W=np.repeat(nearW(s,P,body.v,body.W),8,0)
    out=[Part(v,f,mat,col if col is not None else (1,.7,.2),W)]
    if pend:v,f=sph(P[0]+g[0]*.002+np.array([0,0,-pend*.8]),(pend*.8,pend*.4,pend),12,8);out.append(Part(v,f,mat,(1,1,1),np.tile(nearW(s,P[:1],body.v,body.W),(len(v),1))))
    return out
def bangles(s,where,r,t,n=1,gap=.008,mat=GOLD,col=(1,1,1),lod=0):
    out=[]
    for S,sg in SD:
        for k in range(n):
            T=lambda p:(p[0]*sg,p[1],p[2])
            if where=='wrist':a,b=s.wr,s.el;p=a+(b-a).normalized()*(.016+k*gap);bn='ftw'+S
            elif where=='arm':a,b=s.el,s.sh;p=a+(b-a)*.60+(b-a).normalized()*k*gap;bn='uparm'+S
            else:a,b=s.an,s.kn;p=a+(b-a).normalized()*(.022+k*gap);bn='shin'+S
            v,f=ring(T(p),T((b-a).normalized()),r,t,26 if not lod else 12,8 if not lod else 5,sec=lambda q,u:1.+.0*q);out.append(Part(v,f,mat,col,s.one(len(v),bn)))
    return out
def earrings(s,r=.010):
    out=[]
    for S,sg in SD:v,f=ring(((.0925)*sg,-.001,1.548-r*.6),(1,0,.0),r,.0027,18,6);out.append(Part(v,f,GOLD,(1,1,1),s.one(len(v),'head')));v,f=sph(((.0925)*sg,-.001,1.548-r*1.7),.0052,8,6);out.append(Part(v,f,GOLD,(1,1,1),s.one(len(v),'head')))
    return out
def crown(s,L,big):
    out=[];n=48;pr=[(.093,1.655),(.097,1.660),(.097,1.683),(.093,1.688)]
    if big:pr=[(.0935,1.652),(.099,1.657),(.099,1.670),(.0945,1.674),(.0945,1.700),(.099,1.704),(.098,1.712),(.090,1.717),(.088,1.745),(.080,1.775),(.083,1.779),(.080,1.785),(.066,1.80),(.056,1.825),(.058,1.829),(.050,1.835),(.030,1.850),(.018,1.858),(.022,1.868),(.018,1.880),(.004,1.892)]
    a=np.arange(n)*2*np.pi/n;v=np.array([[math.cos(q)*r*.98,.014+math.sin(q)*r*1.13,z-(.16*(math.sin(q)*r))*(1 if z<1.75 else .8)] for r,z in pr for q in a]);m=len(pr);i=np.arange(m-1)[:,None]*n;j=np.arange(n)[None,:];f=np.stack(np.broadcast_arrays(i+j,i+(j+1)%n,i+n+(j+1)%n,i+n+j),-1).reshape(-1,4);out.append(Part(v,f,GOLD,(1,1,1),s.one(len(v),'head')))
    gem=[rgb('#b3122a'),rgb('#0f7a4a'),rgb('#f4efe2')]
    for k in range(-4,5):
        q=-math.pi/2+k*.30;h=(.030-.0045*abs(k)) if not big else .034-.003*abs(k);r=.0985;z0=1.672 if not big else 1.690;c=(math.cos(q)*r*.98,.014+math.sin(q)*r*1.13,z0+h*.45-.16*math.sin(q)*r);R=Matrix.Rotation(q+math.pi/2,3,'Z');v,f=sph(c,(.0125,.0045,h),12,10,R);out.append(Part(v,f,GOLD,(1,1,1),s.one(len(v),'head')));o=R@V((0,-.0045,0));v,f=sph((c[0]+o.x,c[1]+o.y,c[2]-h*.15),(.0062,.0040,.0085),10,8,R);out.append(Part(v,f,EYE,gem[k%3],s.one(len(v),'head')))
    P=[(math.cos(q)*.0995*.98,.014+math.sin(q)*.0995*1.13,1.659-.16*math.sin(q)*.0995) for q in a];v,f=balls(P,.0032,6,5);out.append(Part(v,f,EYE,(.9,.86,.76),s.one(len(v),'head')));return out
def bun(s,L,flowers=True):
    c=np.array((0,.150,1.640));hc=rgb(L['hair']);v,f=sph(c,(.050,.040,.048),32,18);d=v-c;a=np.arctan2(d[:,0],d[:,2]);v=c+d*(1+.045*np.sin(a*3+np.linalg.norm(d[:,[0,2]],axis=1)*230))[:,None];out=[Part(v,f,HAIR,hc,s.one(len(v),'head'))]
    if flowers:
        r=random.Random(4);P=[];q=[];cl=[]
        for i in range(17):
            t=-.5+i*(math.pi+1.0)/16;ce=np.array((math.cos(t)*.053,.133+r.uniform(-.003,.003),1.640+math.sin(t)*.051))
            for k in range(5):b=k*1.2566+i;P.append(ce+np.array((math.cos(b)*.0068,-.002,math.sin(b)*.0068)));cl.append(rgb('#fff6e4') if i%4 else rgb('#f08a1c'))
            P.append(ce+np.array((0,.006,0)));cl.append(rgb('#f6c445'))
        v,f=balls(P,.0062,7,5);out.append(Part(v,f,CLOTH,np.repeat(np.array(cl),len(v)//len(P),0),s.one(len(v),'head')))
    return out
def shoes(s,col,lod,sole='#f2efe8'):
    o=[];c=s.an
    for x in(1,-1):T=lambda p:(p[0]*x,p[1],p[2]);o+=[cap(T((c.x,.045,.045)),T((c.x+.003,-.08,.034)),.046,.043,k=.02),cap(T((c.x+.003,-.08,.034)),T((c.x+.006,-.135,.030)),.043,.036,k=.02),cap(T((c.x,.025,.05)),T((c.x,.03,.095)),.045,.043,k=.02)]
    lo,hi=A3(-.18,-.20,-.004),A3(.18,.11,.15);o.append(Op('d',lambda X,Y,Z:-.004*(Z<.022),lo,hi));o.append(Op('i',lambda X,Y,Z:np.maximum(-Z,Z-.115),lo,hi,.005));v,f=cloth(o,lo,hi,.005,lod);cc=mix(np.tile(rgb(col),(len(v),1)),rgb(sole),(v[:,2]<.024)*1.);lace=(np.abs(np.abs(v[:,0])-c.x-.003)<.018)&(v[:,1]<-.02)&(v[:,1]>-.10)&(v[:,2]>.055)&(np.sin(v[:,1]*300)>0);cc=mix(cc,rgb(sole),lace*1.);return Part(v,f,LEATHER,cc,s.weights(v,f,it=6,only=('foot','toe','shin')))
def dress(kind,s,L,body,ops,lod):
    """returns clothing parts and the shapes that hide the skin below them"""
    out=[];hide=[];h=.0062;to=torso(s);b=s.b;sd=L['seed']*1.7
    def add(o,lo,hi,mat,colf,Wf,cut=True,h=h):
        v,f=cloth(o,lo,hi,h,lod);c=colf(v) if callable(colf) else rgb(colf);p=Part(v,f,mat,c,Wf(v,f));out.append(p)
        if cut:hide.append(o)
        return p
    tW=lambda v,f:s.weights(v,f,it=8,soft=.02,only=('hips','spine','chest','clav','neck','uparm'))
    def band(o,col,edge=None,lo=(-.27,-.24,.80),hi=(.27,.24,1.50),q=None,hw=0):
        cf=(lambda v:mix(np.tile(rgb(col),(len(v),1)),rgb(edge),ss(np.abs(q(v)),hw-.017,hw-.009))) if edge else col;return add(o,A3(*lo),A3(*hi),CLOTH,cf,tW,h=.0046)
    def sashes(col,z0=1.0,hw=.042,tl=True,edge=None):
        o,lo,hi=sash(s,z0,hw,seed=sd);belt=add(o,lo,hi,CLOTH,col,lambda v,f:s.weights(v,f,it=8,soft=.03,only=('hips','spine')),h=.0045)
        if tl:
            kn=belt.v[(np.abs(belt.v[:,0]+.075)<.012)&(np.abs(belt.v[:,2]-z0)<.02)&(belt.v[:,1]<0)][:,1].min()-.006;kW=nearW(s,np.array([[-.075,kn,z0]],np.float32),belt.v,belt.W);k,q=sph((-.075,kn,z0-.004),(.026,.020,.024),14,10);out.append(Part(k,q,CLOTH,rgb(col)*.95,np.repeat(kW,len(k),0)))
            for T_ in(tail(s,rgb(col),seed=sd,edge=rgb(edge) if edge else None),tail(s,rgb(col)*.86,x0=-.055,w=.028,L=.27,seed=sd+2)):h_=T_.W[:,s.ix['hips']].copy();T_.W[:,s.ix['hips']]=0;T_.W+=h_[:,None]*kW;out.append(T_)      # knot and ends move with the belt
    def dh(hem,r2,r3,col,border=None,amp=1.,r1=.108):
        o,lo,hi=legcloth(s,hem,r2,r3,amp,sd,r1=r1);cf=(lambda v:mix(np.tile(rgb(col),(len(v),1)),rgb(border),((v[:,2]<hem+.028)|((lambda w:(np.abs(v[:,0])>w*.84)&(np.abs(v[:,0])<w*1.12))(.05*(.62+.55*np.clip((.99-v[:,2])/(.99-max(hem+.07,.30)),0,1)))&(v[:,1]<-.108)&(v[:,2]<.95)))*1.)) if border else col;add(o,lo,hi,CLOTH,cf,lambda v,f:dhotiW(s,v,f),h=.0066)
    if kind in('worker','villager_man'):
        long=kind=='villager_man';dh(.16 if long else L.get('hem',.33),.098 if long else .094,.080 if long else .082,L['dhoti'],L.get('border'));sashes(L['sash'])
        if L.get('shawl'):
            o=diag(s,to,(-.0,1.235),.60,.045,.014,sd);band(o,L['shawl'])
    if kind=='master':
        dh(.075,.096,.082,L['dhoti'],L.get('border'),1.1);sashes(L['sash'],1.0,.052,edge='#e2a63a');q=lambda v:(v[:,0]+.0)*math.cos(.62)-(v[:,2]-1.235)*math.sin(.62);o=diag(s,to,(0,1.235),.62,.082,.017,sd,.024);band(o,L['shawl'],L.get('shawl2'),q=q,hw=.082);o=backfall(s,to,.115,.072,.98,1.43,.024);band(o,L['shawl'])
        out+=necklace(s,ops,1.215,1.435,.092,.0074,46,body,col=rgb('#5a2412'),mat=LEATHER,pend=.013);out+=earrings(s,.009);out+=bangles(s,'wrist',.029*b,.0042,1,lod=lod)
    if kind=='king':
        dh(.10,.098,.084,L['dhoti'],'#e2a63a',1.1);sashes(L['sash'],1.0,.045,edge='#e2a63a');v,f=ring((0,.008,1.0),(0,0,1),.150*b,.013,40,8);v[:,1]=.008+(v[:,1]-.008)*.80;out.append(Part(v,f,GOLD,(1,1,1),s.one(len(v),'hips')));q=lambda v:(v[:,0])*math.cos(.6)-(v[:,2]-1.235)*math.sin(.6);o=diag(s,to,(0,1.235),.6,.052,.016,sd,.020);band(o,L['shawl'],'#e2a63a',q=q,hw=.052);o=backfall(s,to,.115,.05,.98,1.43,.022);band(o,L['shawl'])
        out+=necklace(s,ops,1.325,1.44,.085,.0075,38,body);out+=necklace(s,ops,1.20,1.435,.095,.0060,56,body,pend=.018);out+=earrings(s,.014);out+=bangles(s,'wrist',.030*b,.0050,2,.011,lod=lod);out+=bangles(s,'arm',.046*b,.0062,2,.013,lod=lod);out+=bangles(s,'ankle',.040*b,.005,1,lod=lod);out+=crown(s,L,True)
    if kind in('villager_woman','queen'):
        qn=kind=='queen';ub=to+[o for o in limbs(s) if o.lo[2]>1.0];edge=L['border'];o,lo,hi=skirt(s,.028,seed=sd);add(o,lo,hi,CLOTH,lambda v:mix(np.tile(rgb(L['skirt']),(len(v),1)),rgb(edge),((v[:,2]<.075)|(qn and True)&(np.abs(v[:,2]-.115)<.008)|((np.sin(v[:,2]*70)>.965)&(v[:,2]<.80)&bool(L.get('stripe',1))))*1.),lambda v,f:skirtW(s,v),h=.0068)
        dv=lambda p,x:(p[0]*x,p[1],p[2]);sl=.115 if not qn else .05;d=(s.el-s.sh).normalized()
        sleeve=lambda X,Y,Z:np.where(np.abs(X)>s.sw+.008,(np.abs(X)-s.sh.x)*d.x+(Y-s.sh.y)*d.y+(Z-s.sh.z)*d.z-sl,-.1)
        nk=lambda X,Y,Z:-(np.sqrt((X/.080)**2+((Z-1.425)/.105)**2)-1)*.08*np.where(Y<.02,1,.6)-np.where(Y<.02,0,.02)
        zb=1.115
        o=shell(ub,.007,[lambda X,Y,Z:zb-Z,sleeve,nk],lambda X,Y,Z:-.0016*np.sin(Z*110+X*40+Y*30),.004);bc=L['blouse'];add(o,A3(-.33,-.18,1.07),A3(.33,.18,1.46),CLOTH,lambda v:mix(np.tile(rgb(bc),(len(v),1)),rgb(edge),((v[:,2]<zb+.014)|0)*1.+ss(sleeve(v[:,0],v[:,1],v[:,2]),-.018,-.010)*(np.abs(v[:,0])>.17)),lambda v,f:s.weights(v,f,it=8,only=('hips','spine','chest','clav','neck','uparm')),h=.0055)
        w=.098 if not qn else .066;pc=L['pallu'];q=lambda v:(v[:,0])*math.cos(.60)-(v[:,2]-1.215)*math.sin(.60);o=diag(s,to,(0,1.215),.60,w,.020,sd,.026,.955);band(o,pc,edge,q=q,hw=w);o=backfall(s,to,.105,.075,.98,1.43,.027);band(o,pc,edge,q=lambda v:np.maximum(np.abs(v[:,0]-.105),0*v[:,2]),hw=.075)
        o,lo,hi=sash(s,.995,.030,.026,sd);add(o,lo,hi,CLOTH,pc if not qn else edge,lambda v,f:s.weights(v,f,it=8,soft=.03,only=('hips','spine')),h=.005)
        out+=bangles(s,'wrist',.0265,.0026 if not qn else .0034,5,.0068,mat=GOLD if qn else EYE,col=(1,1,1) if qn else rgb(L['bangle']),lod=lod);out+=earrings(s,.010 if not qn else .014);out+=bangles(s,'ankle',.037,.0038,1,lod=lod)
        if qn:
            v,f=ring((0,.008,.975),(0,0,1),.158*b,.010,44,8);v[:,1]=.008+(v[:,1]-.008)*.82;out.append(Part(v,f,GOLD,(1,1,1),s.one(len(v),'hips')));P=[(math.sin(a)*.162*b,.008-math.cos(a)*.133*b,.958-.012*(k%2)) for k,a in enumerate(np.linspace(-2,2,34))];v,f=balls(P,.0065,8,6);out.append(Part(v,f,GOLD,(1,1,1),s.one(len(v),'hips')))
            out+=necklace(s,ops,1.355,1.44,.078,.0066,38,body,pend=.010);out+=necklace(s,ops,1.265,1.435,.085,.0052,56,body,col=rgb('#f3ead8'),mat=EYE,lift=.0075);out+=bangles(s,'arm',.040,.0055,2,.012,lod=lod);out+=crown(s,L,False)
        else:out+=necklace(s,ops,1.345,1.44,.075,.0040,48,body,col=rgb('#1c1412'),mat=EYE,pend=.0085)
        P,g=onskin(ops,[(0,-.10,1.640)]);v,f=sph(P[0]+g[0]*.0004,(.0052,.0018,.0052),12,8);out.append(Part(v,f,CLOTH,rgb('#b3121c'),s.one(len(v),'head')))
        v,f=sph(onskin(ops,[(.0125,-.118,1.571)])[0][0],.0022,8,6);out.append(Part(v,f,GOLD,(1,1,1),s.one(len(v),'head')))
    if kind[:7]=='visitor':
        al=torso(s)+[o for o in limbs(s) if o.lo[2]>1.0];d=(s.el-s.sh).normalized();fm=s.fem>.5;o=[ell((0,.008,.94),(.150*b,.118*b,.10),k=.05),ell((0,.010,.865),(.075,.085,.065),k=.05)]+[ell((.062*x,.064,.90),(.084*b,.082*b,.090),k=.03) for x in(1,-1)]
        for x in(1,-1):T=lambda p:(p[0]*x,p[1],p[2]);o+=[cap(T(s.hip),T(s.kn),.096*b,.066*b,k=.03),cap(T(s.kn),T(s.an-V((0,0,.02))),.064*b,.052 if not fm else .045,k=.03),ell(T(s.kn.lerp(s.an,.3)+V((.002,.020,0))),(.056*b,.058*b,.13),k=.03)]
        lo,hi=A3(-.26,-.2,.055),A3(.26,.2,1.02);o+=[Op('d',lambda X,Y,Z:-.0034*np.sin(Z*95+X*34+3*np.sin(Y*20))*(np.exp(-((Z-.47)/.10)**2)+np.exp(-((Z-.12)/.07)**2)*1.4+np.exp(-((Z-.86)/.05)**2)*.8),lo,hi),Op('i',lambda X,Y,Z:np.maximum(.062-Z,Z-1.0),lo,hi,.004)];jc=rgb(L['jeans']);add(o,lo,hi,CLOTH,lambda v:np.tile(jc,(len(v),1))*(1+.45*np.exp(-((np.abs(v[:,0])-.095)/.03)**2)*(v[:,1]<0)*np.exp(-((v[:,2]-.65)/.18)**2))[:,None],lambda v,f:s.weights(v,f,it=10,soft=.02,only=('hips','thigh','shin')))
        sl=.165;zb=.87;sleeve=lambda X,Y,Z:np.where(np.abs(X)>s.sw+.012,(np.abs(X)-s.sh.x)*d.x+(Y-s.sh.y)*d.y+(Z-s.sh.z)*d.z-sl,-.1);nk=lambda X,Y,Z:-(np.sqrt(X**2+(Y-.005)**2+((Z-1.455)*.8)**2)-.068)
        ex=[ell((0,.008,.88),((.160-.004*fm)*b,.130*b,.21),k=.06)]+[cap((.088*x,.008,.95),(.090*x,.006,.84),.090*b,.099*b,k=.05) for x in(1,-1)]
        o=shell(al+ex,.013,[lambda X,Y,Z:zb-Z,sleeve,nk],lambda X,Y,Z:-.0034*np.sin(Z*52+X*28+2*np.sin(X*15+sd)+Y*22)*np.exp(-((Z-1.0)/.17)**2)-.002*np.sin(Z*30-np.abs(X)*60),.005);sc=rgb(L['shirt']);s2=rgb(L['shirt2']);add(o,A3(-.36,-.2,zb-.03),A3(.36,.2,1.48),CLOTH,lambda v:mix(np.tile(sc,(len(v),1)),s2,((nk(v[:,0],v[:,1],v[:,2])>-.013)|(np.abs(v[:,2]-1.255)<.024)&(np.abs(v[:,0])<.2)*bool(L.get('stripe',0)))*1.),lambda v,f:s.weights(v,f,it=8,only=('hips','spine','chest','clav','neck','uparm')),h=.0056)
        out.append(shoes(s,L['shoes'],lod));hide.append([Op('u',lambda X,Y,Z:Z-.105,None,None,.001)])
        bc=L['bag'];o=[box((0,.205,1.175),(.135,.062,.19),.05,k=.02),box((0,.262,1.09),(.105,.030,.085),.025,k=.012),box((0,.215,1.315),(.110,.050,.05),.045,k=.02)];lo,hi=A3(-.17,.10,.95),A3(.17,.32,1.41);v,f=cloth(o,lo,hi,.0065,lod);cc=mix(np.tile(rgb(bc),(len(v),1)),rgb(bc)*.35,((np.abs(v[:,2]-1.17)<.005)&(v[:,1]>.24)|(np.abs(v[:,2]-1.285)<.005))*1.);out.append(Part(v,f,CLOTH,cc,s.one(len(v),'chest')))
        st=lambda X,Y,Z:np.abs(np.abs(X)-.098-.0*Z)-.021;o=shell(al,.026,[st,lambda X,Y,Z:1.12-Z,lambda X,Y,Z:Y-.15],None,.006);add(o,A3(-.2,-.2,1.08),A3(.2,.2,1.47),CLOTH,rgb(bc)*.55,tW,cut=False,h=.0055)
    return out,hide
# =====================================================================  a person
SKINS=['#a06c49','#8f5a3b','#875338','#ab7852','#835239','#986244']
CLOTHS=dict(saffron='#e8791a',madder='#b8261c',indigo='#24408f',leaf='#3c8a34',mustard='#d9a21c',white='#efe7d6',teal='#157f86',pink='#d6457a',plum='#6d2a6e',cream='#e6d3a8',sky='#4a90c8',brick='#a84a26')
HAIRC='#0f0b0a'
def _look(kind,seed,o):
    r=random.Random(f'{kind}{seed}');c=lambda *n:CLOTHS[r.choice(n)];fem=kind in('queen','villager_woman','visitor_woman')
    L=dict(kind=kind,seed=seed,fem=1. if fem else 0.,skin=r.choice(SKINS),height=r.uniform(.955,1.045),build=r.uniform(.94,1.08) if not fem else r.uniform(.95,1.05),belly=0.,hs=1.13,hair=HAIRC,iris='#3b1d0d',lip='#8a4436' if not fem else '#a5403c',open=1.)
    if kind=='worker':
        t=c('saffron','madder','mustard','white','leaf','teal','white','pink');s=c('madder','indigo','leaf','saffron','plum','teal')
        while s==t:s=c('madder','indigo','leaf','saffron','plum','teal')
        L.update(turban=t,sash=s,dhoti=c('white','white','cream'),border=r.choice([None,s,None]),hem=r.uniform(.29,.36),turban_size=r.uniform(.93,1.04),beard=r.choice([None,None,'full',None]),moustache=r.choice(['big','thin','big']),stubble=r.uniform(.05,.35),shawl=c('mustard','indigo','brick') if r.random()<.2 else None)
    if kind=='master':L.update(skin='#9c6643',hair='#d8d2c6',beardc='#ece7dc',browc='#cfc8ba',turban='#f4eedd',turban2='#dfa92c',turban_size=1.09,sash='#b52a20',dhoti='#f3ecdd',border='#b52a20',shawl='#d98f1f',beard='long',moustache='long',build=.98,height=1.0,open=.86)
    if kind=='king':L.update(skin='#a06844',sash='#b8261c',dhoti='#e8c04a',shawl='#7a1f5c',moustache='big',beard=None,build=1.10,height=1.05,stubble=.08)
    if kind=='queen':L.update(skin='#b07a54',skirt='#b01f3a',border='#e2a63a',blouse='#0f7a6c',pallu='#f0a51e',height=.97)
    if kind=='villager_man':L.update(turban=c('madder','leaf','mustard','sky','pink','saffron'),sash=c('indigo','saffron','leaf','madder'),dhoti=c('white','cream','white'),moustache=r.choice(['big','thin',None]),beard=r.choice([None,'full',None]),stubble=.15,shawl=c('white','sky','mustard','brick','leaf') if r.random()<.75 else None,belly=r.choice([0,.4,.8,0]),turban_size=r.uniform(.9,1.02))
    if kind=='villager_woman':
        a=r.choice([('leaf','madder','mustard'),('pink','indigo','saffron'),('teal','saffron','madder'),('mustard','plum','leaf'),('sky','madder','white'),('madder','leaf','mustard')]);L.update(skirt=CLOTHS[a[0]],pallu=CLOTHS[a[0]],blouse=CLOTHS[a[1]],border=CLOTHS[a[2]],bangle=c('leaf','madder','pink'),height=r.uniform(.91,.98))
    if kind=='visitor_man':L.update(shirt=c('mustard','leaf','sky','madder','white','teal'),shirt2=c('white','indigo'),stripe=r.random()<.4,jeans=r.choice(['#2c4068','#3b3f48','#5a5446']),shoes=r.choice(['#c8452e','#33557a','#3a3a3e']),bag=c('indigo','leaf','madder','mustard'),beard=r.choice([None,'full']),moustache=r.choice([None,'thin']),stubble=.3)
    if kind=='visitor_woman':L.update(shirt=c('madder','pink','teal','mustard','sky'),shirt2=c('white','cream'),stripe=False,jeans=r.choice(['#2c4068','#31343c']),shoes=r.choice(['#e8e4da','#d6457a','#33557a']),bag=c('mustard','teal','brick','plum'),height=r.uniform(.93,.99))
    o={k:(CLOTHS.get(v,v) if isinstance(v,str) else v) for k,v in o.items()};L.update(o);L.setdefault('beardc',L['hair']);L.setdefault('browc',L['hair']);return L
def _build(s,L,lod):
    kind=L['kind'];ps,ops=skinparts(s,L,lod);body=ps[0];cl,hide=dress(kind,s,L,body,ops,lod);par=brows(s,L,ops,lod)
    if s.fem<.5:par+=beard(s,L,ops,body,lod,L.get('beard'))
    if L.get('turban'):par+=turban(s,L,lod)+[haircap(s,L,ops,lod,1.560,1.64,.0045,top=1.655)]
    elif kind=='king':par+=[haircap(s,L,ops,lod,1.50,1.664,.010,top=1.672)]
    elif s.fem<.5:par+=[haircap(s,L,ops,lod,1.560,1.676,.017)]
    else:
        par+=[haircap(s,L,ops,lod,1.548,1.680,.012,'long')]
        if kind=='visitor_woman':
            t=np.linspace(0,1,12);C=np.stack([.012*np.sin(t*4),.115+.055*np.sin(t*2.2)+.0*t,1.675-.27*t],1);v,f=tubes(C[None],.034*np.sin(np.clip(t*.9+.12,0,1)*3.0)[None]+.004,18,up=(0,1,0),sec=lambda p,q:1+.10*math.sin(p*6+q*5));par.append(Part(v,f,HAIR,rgb(L['hair']),s.one(len(v),{'head':.75,'neck':.25})));v,f=ring((0,.128,1.672),(0,1,-.5),.017,.007,16,6);par.append(Part(v,f,CLOTH,rgb(L['shirt']),s.one(len(v),'head')))
        else:par+=bun(s,L)
    k=np.ones(len(body.v),bool)
    for o in hide:k&=evp(o,body.v)>-.003
    k&=~((body.v[:,2]>(.60 if kind[:7]!='visitor' else .0))&(body.v[:,2]<.96)&(np.abs(body.v[:,0])<.25))          # never skin under the hip cloth
    if kind[:7]=='visitor':k[(body.v[:,2]<.07)]=False
    keep(body,k);ps+=cl;hp=par
    hs=L['hs'];c=np.array((0,.012,1.475))
    for p in ps+hp:
        w=np.ones(len(p.v)) if any(p is q for q in hp) else ss(p.v[:,2],1.415,1.475)*(np.abs(p.v[:,0])<.15);p.v=(p.v+(p.v-c)*(w*(hs-1))[:,None]).astype(np.float32)
    return merge(ps+hp)
def _headwarp(s,hs):
    c=V((0,.012,1.475))
    for n in s.names:
        if n=='jaw' or n[:3] in('eye','lid','bro'):s.J[n]=s.J[n]+(s.J[n]-c)*(hs-1)
class Person:pass
def _cachefile(key):
    import hashlib,os
    d=os.path.join(os.path.dirname(os.path.abspath(__file__)),'people_cache');os.makedirs(d,exist_ok=True);src=open(__file__.replace('.pyc','.py'),'rb').read().split(b'=  '+b'tools')[0];return os.path.join(d,hashlib.md5(src+repr(key).encode()).hexdigest()+'.npz')
def person(kind='worker',seed=0,lod=0,col=None,cache=True,**look):
    """kind: worker master queen king villager_man villager_woman visitor_man visitor_woman.
    look: skin hair beard('long','full',None) moustache('big','thin','long',None) turban turban2 sash dhoti border shawl skirt pallu blouse shirt jeans bag (hex or a CLOTHS name), height, build, belly, hs(head size).
    lod=1 is a light version for far away. Returns P: P.root (empty: place, turn, scale it), P.arm, P.body"""
    import os
    L=_look(kind,seed,look);s=Body(L['fem'],L['build'],L['belly'],f"{kind}{L.get('face',seed)}");fn=_cachefile((sorted(L.items(),key=str),lod)) if cache else None;d=None
    if fn and os.path.exists(fn):
        try:z=np.load(fn);W=np.zeros((len(z['v']),len(s.names)),np.float32);np.put_along_axis(W,z['i'].astype(int),z['w'],1);d=[z['v'],z['f'],z['c'],W,z['m']]
        except Exception:d=None
    if d is None:
        d=_build(s,L,lod);W=d[3];i=np.argsort(-W,1)[:,:4]
        if fn:np.savez(fn,v=d[0],f=d[1],c=d[2],m=d[4].astype(np.int8),i=i.astype(np.int8),w=np.take_along_axis(W,i,1))
    _headwarp(s,L['hs']);P=Person();P.kind=kind;P.seed=seed;P.look=L;P.s=s;P.lod=lod;P.col=col;P.h=L['height'];P.keys={};P.last=None;P.lastf=None;P.tools={};P.vis={};P.blend=8;P.touch=None
    P.top=float(d[0][(np.abs(d[0][:,0])<.05)][:,2].max());P.root=B.link(bpy.data.objects.new(f'{kind}{seed}',None),col);P.root.empty_display_size=.2;P.arm=rig(s,f'{kind}{seed}_rig',col);P.arm.parent=P.root;P.arm.scale=(P.h,)*3
    q=Part(d[0],d[1],0,d[2],d[3]);P.body=_obj(f'{kind}{seed}_body',d,s,P.arm,col);P.faces=len(d[1]);P.r=random.Random(seed*7+len(kind));rest(P);return P
# =====================================================================  tools
def _tool(P,name,bone,Mx,parts,col=None):
    v,f,c,m=[],[],[],[];k=0
    for p in parts:v.append(p.v);f.append(p.f+k);c.append(p.c);m.append(np.full(len(p.f),p.mat,np.int32));k+=len(p.v)
    v=np.concatenate(v);f=np.concatenate(f);c=np.concatenate(c);me=bpy.data.meshes.new(name);me.from_pydata(v.tolist(),[],f.tolist())
    for mt in _toolmats():me.materials.append(mt)
    me.polygons.foreach_set('material_index',np.concatenate(m));a=me.attributes.new('Col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate([c,np.ones((len(c),1))],1).astype(np.float32).ravel());a=me.attributes.new('rest','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',v.astype(np.float32).ravel());me.polygons.foreach_set('use_smooth',np.ones(len(f),bool));me.update();me.set_sharp_from_angle(angle=.7)
    o=B.link(bpy.data.objects.new(f'{P.root.name}_{name}',me),P.col);o.parent=P.arm;o.parent_type='BONE';o.parent_bone=bone;o.matrix_parent_inverse=Matrix.Translation((0,-.04,0));o.matrix_basis=Mx;P.tools[name]=o;return o
WOOD,STEEL,STONE=0,1,2
def _toolmats():
    w=B._M.get('p_wood')
    if not w:
        w,nt,b=B._nt('p_wood');a=B._n(nt,'ShaderNodeAttribute',attribute_name='Col');nt.links.new(a.outputs['Color'],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.6;B._M['p_wood']=w
    return [w,B.plain('p_steel','#8d9298',.34,.9,bump=.15,scale=30),B.cutstone()]
def _lathe(pr,n=14,mat=WOOD,col='#8a5a2c',ax='z',c=(0,0,0),sq=(1,1)):
    a=np.arange(n)*2*np.pi/n;pr=[(1e-4,pr[0][1])]+list(pr)+[(1e-4,pr[-1][1])];v=np.array([[math.cos(q)*r*sq[0],math.sin(q)*r*sq[1],z] for r,z in pr for q in a]);m=len(pr);i=np.arange(m-1)[:,None]*n;j=np.arange(n)[None,:];f=np.stack(np.broadcast_arrays(i+j,i+(j+1)%n,i+n+(j+1)%n,i+n+j),-1).reshape(-1,4)
    if ax=='x':v=v[:,[2,0,1]]
    if ax=='y':v=v[:,[1,2,0]]
    return Part(v+np.array(c),f,mat,rgb(col))
def _gripM(P,S,ft=None):
    """tool space: z = shaft towards the thumb side, x = the way the fingers point"""
    s=P.s;x=1 if S=='L' else -1;mr=lambda p:V((p[0]*x,p[1],p[2]));t=mr(s.ht);f=mr(s.hf);y=t.cross(f);M=Matrix((f,y,t)).transposed().to_4x4();M.translation=mr(s.grip-s.wr);return M
HAM_L,CHI_L,CHS_L,HAM_R=.225,.40,.265,rad(52)
def tool(P,name,S='R'):
    if name in P.tools:return P.tools[name]
    if name=='hammer':p=[_lathe([(.0125,-.085),(.0145,-.07),(.0125,0),(.0115,.1),(.0125,.235),(.010,.24)]),_lathe([(.021,-.062),(.026,-.056),(.026,-.034),(.019,-.024),(.022,0),(.019,.024),(.026,.034),(.026,.056),(.021,.062)],16,STEEL,ax='x',c=(0,0,HAM_L))]
    if name=='tapper':p=[_lathe([(.0085,-.07),(.010,-.06),(.0085,0),(.0075,.2),(.007,.205)]),_lathe([(.010,-.036),(.0135,-.032),(.0135,-.016),(.010,-.008),(.010,.008),(.0135,.016),(.0135,.032),(.010,.036)],14,STEEL,ax='x',c=(0,0,.19))]
    if name=='chisel':p=[_lathe([(.0125,.115),(.0175,.110),(.0155,.098),(.0130,.08),(.0125,-.19),(.0135,-.235),(.013,-.25)],12,STEEL),_lathe([(.0135,-.248),(.0160,-.26),(.0175,-.283),(.0175,-.285)],12,STEEL,sq=(.25,1.2))]
    if name=='chisel_short':p=[_lathe([(.0125,.105),(.0170,.100),(.0150,.088),(.0125,.07),(.0120,-.08),(.0130,-.115),(.0125,-.125)],12,STEEL),_lathe([(.0130,-.123),(.0155,-.135),(.0170,-.158),(.0170,-.16)],12,STEEL,sq=(.25,1.2))]
    if name=='pick':
        x=np.linspace(-1,1,15);C=np.stack([x*.25,0*x,.60-.055*x*x],1);v,f=tubes(C[None],(.0215*(1-.75*np.abs(x)**2.2)+.002)[None],10,up=(0,1,0));p=[_lathe([(.0135,-.42),(.0165,-.41),(.0145,-.37),(.0145,0),(.0140,.4),(.0165,.58),(.0165,.645),(.012,.65)]),Part(v,f,STEEL,(.5,.5,.5)),_lathe([(.026,-.028),(.029,-.02),(.029,.02),(.026,.028)],14,STEEL,ax='z',c=(0,0,.60))]
    if name=='basket':
        r=random.Random(P.seed);p=[];n=30;rw=9
        for k in range(rw):
            t=k/(rw-1);R=.115+.095*t**.7;z=.012+.115*t;a=np.arange(n)*2*np.pi/n;C=np.stack([np.cos(a)*(R+.005*np.cos(a*n/2+k*math.pi)),np.sin(a)*(R+.005*np.cos(a*n/2+k*math.pi)),np.full(n,z)],1);v,f=tubes(C[None],.0088 if k<rw-1 else .013,6,closed=True,up=(0,0,1));p.append(Part(v,f,WOOD,rgb('#c08a3e')*(.85+.3*(k%2))))
        p.append(_lathe([(.11,.004),(.12,.012),(.19,.10),(.17,.10)],20,WOOD,'#8a5c26'))
        for k in range(15):
            a=k*2.4;q=.145*math.sqrt(k/15);R=r.uniform(.045,.066);v,f=sph((0,0,0),1,9,6);v=v*(1+.28*rnd(v,2.1,k*2.7)[:,None])*[R,R*r.uniform(.75,1),R*r.uniform(.65,.9)]+[math.cos(a)*q,math.sin(a)*q,.125+.055*(1-k/15)+r.uniform(0,.015)];p.append(Part(v,f,STONE,(.5,.45,.4)))
        return _tool(P,name,'head',Matrix.Translation(V((0,.012,P.top-.022))-P.s.J['head']),p)
    M=_gripM(P,S)
    if name=='hammer':M=M@Matrix.Rotation(HAM_R,4,'Z')      # face turned so the wrist stays straight
    return _tool(P,name,'hand'+S,M,p)
# =====================================================================  poses: rotations + two-bone reach
def Rx(d):return Quaternion((1,0,0),rad(d))
def Ry(d):return Quaternion((0,1,0),rad(d))
def Rz(d):return Quaternion((0,0,1),rad(d))
ID=Quaternion()
def _fr(d,a):
    d=d.normalized();a=(a-d*a.dot(d)).normalized();return Matrix((d,a,d.cross(a))).transposed()
class Pose:
    def __init__(p,P):p.P=P;p.s=P.s;p.J=P.s.J;p.loc=P.s.J['hips'].copy();p.q={};p.open=0.
    def set(p,b,*q):
        r=ID.copy()
        for k in q:r=r@k
        p.q[b]=r;return p
    def add(p,b,*q):
        r=p.q.get(b,ID).copy()
        for k in q:r=r@k
        p.q[b]=r;return p
    def g(p,b):
        a=p.s.par[b]
        if a is None:return p.q.get(b,ID),p.loc
        Q,X=p.g(a);return Q@p.q.get(b,ID),X+Q@(p.J[b]-p.J[a])
    def setg(p,b,Q):p.q[b]=p.g(p.s.par[b])[0].inverted()@Q
    def _two(p,a,b,c,t,pole,pole0):
        J=p.J;A=p.g(a)[1];l1=(J[b]-J[a]).length;l2=(J[c]-J[b]).length;d=t-A;L=min(max(d.length,abs(l1-l2)+.02),(l1+l2)*.9985);u=d.normalized();pl=(pole-u*pole.dot(u)).normalized();x=(l1*l1-l2*l2+L*L)/(2*L);h=math.sqrt(max(l1*l1-x*x,0));K=A+u*x+pl*h;T=A+u*L;ax=u.cross(pl);d0=(J[c]-J[a]);ax0=d0.cross(pole0).normalized()
        p.setg(a,(_fr(K-A,ax)@_fr(J[b]-J[a],ax0).transposed()).to_quaternion());p.setg(b,(_fr(T-K,ax)@_fr(J[c]-J[b],ax0).transposed()).to_quaternion());return T
    def leg(p,S,an,foot=None,pole=V((0,-1,0)),toe=0):
        p._two('thigh'+S,'shin'+S,'foot'+S,an,pole,V((0,-1,0)))
        if foot is not None:p.setg('foot'+S,foot)
        if toe:p.q['toe'+S]=Rx(toe)
    def clav(p,S,up=0,fw=0):x=1 if S=='L' else -1;p.q['clav'+S]=Ry(-up*x)@Rz(-fw*x)
    def arm(p,S,wr,hand=None,pole=None,auto=True):
        x=1 if S=='L' else -1
        if auto:
            Q,C=p.g('chest');l=Q.inverted()@(wr-(C+Q@(p.J['uparm'+S]-p.J['chest'])));p.clav(S,max(-4,min(26,l.z*48+ (4 if l.z>-.2 else 0))),max(-8,min(22,(-l.y-.12)*42)))
        pole=pole or V((x*.55,.75,-.5));p._two('uparm'+S,'fore'+S,'hand'+S,wr,pole,V((0,1,0)))
        if hand is not None:p.hand(S,hand)
    def hand(p,S,Q):
        F=p.g('fore'+S)[0];r=F.inverted()@Q;d=(p.J['hand'+S]-p.J['fore'+S]).normalized();k=V((r.x,r.y,r.z)).dot(d);tw=Quaternion((r.w,d.x*k,d.y*k,d.z*k))
        if tw.magnitude<1e-5:tw=ID.copy()
        tw.normalize();p.q['ftw'+S]=tw;p.q['hand'+S]=tw.inverted()@r
    def ax(p,S):
        x=1 if S=='L' else -1;m=lambda v:V((v[0]*x,v[1],v[2]));return m(p.s.hf),m(p.s.ht),m(p.s.hn)
    def handq(p,S,thumb,fing):
        """world rotation of a hand whose thumb side points along `thumb` and fingers along `fing`"""
        f,t,n=p.ax(S);return (_fr(V(thumb),V(fing))@_fr(t,f).transposed()).to_quaternion()
    def gripwr(p,S,pos,Q):
        x=1 if S=='L' else -1;o=p.s.grip-p.s.wr;return V(pos)-Q@V((o.x*x,o.y,o.z))
    def curl(p,S,c=.25,idx=None,thumb=None,spread=0):
        f,t,n=p.ax(S);a=f.cross(n);thumb=c if thumb is None else thumb
        for i,b in enumerate(FN):
            k=c if (idx is None or b!='ind') else idx
            for j,m in enumerate((74,92,58)):p.q[f'{b}{j}{S}']=Quaternion(a,rad(m*k*(1+.05*i*(c<.6))))@(Quaternion(f.cross(t),rad(-(9.,2.6,-4.,-13.5)[i]*min(1,max(k,c)*1.1)+(1.5-i)*spread)) if j==0 else ID)
        T=(f*.75+t*.6).normalized();b=T.cross(n*.9-t*.55)
        for j,m in enumerate((26,40,52)):p.q[f'thu{j}{S}']=Quaternion(b,rad(m*thumb))
    def hang(p,S,out=6,fw=4,bend=14,c=.28):
        """arm hanging at the side"""
        x=1 if S=='L' else -1;p.clav(S,-3,0);p.q['uparm'+S]=Rx(-fw)@Ry(x*(36-out));d=(p.J['hand'+S]-p.J['fore'+S]).normalized();p.q['fore'+S]=Quaternion(d.cross(V((0,-1,0))).normalized(),rad(bend));p.q['ftw'+S]=Quaternion(d,rad(-x*8));p.q['hand'+S]=ID;p.curl(S,c,thumb=.15)
    def feet(p,w=0.0,turn=9,fwd=0.):
        for S,x in SD:a=p.J['foot'+S];p.leg(S,V((a.x+w*x,a.y+fwd*x,a.z)),Rz(turn*x),V((x*.16,-1,0)))
    def face(p,blink=0,yaw=0,pitch=0,jaw=0,brow=0):
        blink=.24+.76*blink  # relaxed upper lids; wide-open eyes look startled
        for S,x in SD:p.q['lidU'+S]=Rx(43*blink+pitch*-.45*(1-blink));p.q['lidD'+S]=Rx(-5*blink-pitch*.2*(1-blink));p.q['eye'+S]=Rz(yaw)@Rx(-pitch);p.q['brow'+S]=Rx(-brow)
        p.q['jaw']=Rx(jaw)
    def look(p,t,w=1.,mx=62):
        """turn neck and head so the face points at t (person space)"""
        Q,X=p.g('neck');h=p.g('head')[1]+V((0,0,.1));d=(p.g('chest')[0].inverted())@(V(t)-h);y=math.degrees(math.atan2(d.x,-d.y));e=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y)));y=max(-mx,min(mx,y))*w;e=max(-50,min(52,e))*w;p.q['neck']=Rz(y*.4)@Rx(-e*.42);p.q['head']=Rz(y*.55)@Rx(-e*.5)
def mixp(a,b,t):
    r=Pose(a.P);r.loc=a.loc.lerp(b.loc,t);T=t
    for k in set(a.q)|set(b.q):
        x=a.q.get(k,ID);y=b.q.get(k,ID)
        if x.dot(y)<0:y=-y
        if 0<=T<=1:r.q[k]=x.slerp(y,T)
        else:
            d=x.inverted()@y;u,g=d.to_axis_angle();r.q[k]=x@Quaternion(u,g*T)       # a little past the pose: overshoot
    return r
def curve(keys):
    """smooth curve through (x,y) keys that never overshoots (monotone cubic)"""
    x=[k[0] for k in keys];y=[k[1] for k in keys];n=len(x);d=[(y[i+1]-y[i])/(x[i+1]-x[i]) for i in range(n-1)];m=[d[0]]+[0 if d[i-1]*d[i]<=0 else 2*d[i-1]*d[i]/(d[i-1]+d[i]) for i in range(1,n-1)]+[d[-1]]
    if abs(y[0]-y[-1])<1e-9:m[0]=m[-1]=0 if d[0]*d[-1]<=0 else 2*d[0]*d[-1]/(d[0]+d[-1])
    def f(t):
        t=min(max(t,x[0]),x[-1]);i=0
        while i<n-2 and t>x[i+1]:i+=1
        h=x[i+1]-x[i];u=(t-x[i])/h;return y[i]*(1+2*u)*(1-u)**2+m[i]*h*u*(1-u)**2+y[i+1]*u*u*(3-2*u)+m[i+1]*h*u*u*(u-1)
    return f
S01=lambda x:(lambda t:t*t*(3-2*t))(max(0,min(1,x)))
BACK=curve([(0,0),(.12,-.035),(.62,1.06),(.82,.985),(1,1)])   # anticipation, overshoot, settle
# ---------------------------------------------------------------------  writing keys
def _chan(o):
    ad=o.animation_data or o.animation_data_create()
    if not ad.action:ad.action=bpy.data.actions.new(o.name)
    a=ad.action
    if not ad.action_slot:ad.action_slot=a.slots[0] if a.slots else a.slots.new(id_type='OBJECT',name=o.name)
    from bpy_extras import anim_utils as U
    return U.action_ensure_channelbag_for_slot(a,ad.action_slot)
def _write(o,store,interp=1):
    cb=_chan(o)
    for (path,i),d in store.items():
        fc=cb.fcurves.find(path,index=i) or cb.fcurves.new(path,index=i);k=sorted(d);fc.keyframe_points.clear();fc.keyframe_points.add(len(k));fc.keyframe_points.foreach_set('co',np.array([[f,d[f]] for f in k],np.float32).ravel());fc.keyframe_points.foreach_set('interpolation',np.full(len(k),interp,np.int32));fc.update()
def _apply(P,f0,poses,loop=True):
    """poses for frames f0.. : adds the hanging cloth, blends in from the pose before, writes the keys"""
    n=len(poses);ph=[0.,0.];ve=[0.,0.];s=P.s
    tg=[]
    for p in poses:
        Q=p.g('hips')[0];d=p.g('shinR')[1]-p.g('thighR')[1];a=math.degrees(math.atan2(d.y,-d.z));up=Q@V((0,-1,0));lean=math.degrees(math.atan2(up.z,-up.y));tg.append((min(-2.,a*.96-2 if a<0 else -2.),Q))
    ph=[tg[0][0],tg[0][0]]
    for rep in range(2):
        for i,p in enumerate(poses):
            a,Q=tg[i];b=p.g('shinR')[0]@V((0,0,-1));a2=min(0,max(a,math.degrees(math.atan2(b.y,-b.z)))) if a<-60 else a*.55
            for j,(t,k,c) in enumerate(((a,.22,.62),(a2,.13,.72))):ve[j]=(ve[j]+(t-ph[j])*k)*c;ph[j]+=ve[j]
            ph[0]=min(ph[0],a+1.5)
            if rep:p.q['tail0']=Q.inverted()@Rx(ph[0]);p.q['tail1']=Rx(ph[1]-ph[0])
    if P.last and P.lastf is not None and 0<=f0-P.lastf<=3:
        for i in range(min(P.blend,n-1)):poses[i]=mixp(P.last,poses[i],S01((i+1)/(P.blend+1)))
    K=P.keys;pv={}
    for (path,i),d in K.items():
        for f in [f for f in d if f>=f0]:del d[f]
    for i,p in enumerate(poses):
        f=f0+i;l=p.loc-s.J['hips']
        for a in range(3):K.setdefault(('pose.bones["hips"].location',a),{})[f]=l[a]
        for b in s.names:
            q=p.q.get(b,ID)
            if b in pv and pv[b].dot(q)<0:q=-q
            pv[b]=q
            for a in range(4):K.setdefault((f'pose.bones["{b}"].rotation_quaternion',a),{})[f]=q[a]
    _write(P.arm,K);P.last=poses[-1];P.lastf=f0+n-1
def _show(P,f0,names):
    """only these tools are visible from f0 on"""
    for n,o in P.tools.items():
        d=P.vis.setdefault(n,{});on=n in names
        for f in [f for f in d if f>=f0]:del d[f]
        if not d:d[min(0,f0-1)]=1. if on and f0>1 else (0. if on else 1.)
        d[f0]=0. if on else 1.;_write(o,{('hide_render',0):d,('hide_viewport',0):d},0)
def _blinks(P,n,seed=0):
    r=random.Random(P.seed*13+seed+n);b=[0.]*n;f=r.randint(8,40)
    while f<n-6:
        for i,v in enumerate((.55,1,1,.6,.2)):b[f+i]=v
        f+=r.randint(38,95)
    return b
def rest(P):
    p=Pose(P);p.hang('L');p.hang('R');p.feet();_pose(P,p);P.last=None
def _pose(P,p):
    for b in P.s.names:P.arm.pose.bones[b].rotation_quaternion=p.q.get(b,ID)
    P.arm.pose.bones['hips'].location=p.loc-P.s.J['hips']
def _loc(P,w,f=None):
    """world point -> person space"""
    if f is not None:bpy.context.scene.frame_set(f)
    bpy.context.view_layer.update();return P.arm.matrix_world.inverted()@V(w)
# =====================================================================  ANIMATION.  All keyed at 24 fps on every frame; first and last pose match, so clips loop.
def _idle(P,i,n,amt=1.,look=True):
    """standing, breathing, weight moving from foot to foot"""
    p=Pose(P);T=2*math.pi*i/max(1,n-1);br=max(1,round(n/80));sw=max(1,round(n/170));o=P.seed*1.3;B_=math.sin(T*br+o);W=math.sin(T*sw+o)-math.sin(o)*0
    p.loc=p.J['hips']+V((.020*W*amt,.004*math.sin(T*sw*2+o),-.010-.003*abs(W)));p.set('hips',Ry(1.6*W*amt),Rz(1.5*math.sin(T*sw+o+1)));p.set('spine',Rx(1+.7*B_),Ry(-1.4*W*amt));p.set('chest',Rx(-1-1.3*B_),Ry(-.8*W*amt),Rz(-1.2*math.sin(T*sw+o+.6)))
    p.set('neck',Rx(3+.6*B_),Rz(4*math.sin(T*sw+o+2)*look));p.set('head',Rx(-2),Rz(7*math.sin(T*sw+o+1.7)*look),Ry(1.5*W));p.hang('L',7+B_*.8,3+2*math.sin(T*sw+o+.4),16+2*B_);p.hang('R',7+B_*.8,3-2*math.sin(T*sw+o+.4),16+2*B_);p.clav('L',-3+1.6*B_);p.clav('R',-3+1.6*B_);p.feet(.012);return p
def stand(P,f0,f1):
    n=f1-f0+1;bl=_blinks(P,n);ps=[]
    for i in range(n):p=_idle(P,i,n);p.face(bl[i],3*math.sin(i/(n-1 or 1)*6.283+1));ps.append(p)
    _show(P,f0,());_apply(P,f0,ps)
def _path(path):
    p=[V(q) for q in path];d=[0]
    for a,b in zip(p,p[1:]):d.append(d[-1]+math.hypot(b.x-a.x,b.y-a.y))
    def at(s):
        i=0
        while i<len(p)-2 and s>d[i+1]:i+=1
        u=(s-d[i])/((d[i+1]-d[i]) or 1);return p[i].lerp(p[i+1],u)
    def yaw(s,w=.38):
        a=at(max(s-w,0));b=at(min(s+w,d[-1]))
        t=b-a;return math.atan2(t.x,-t.y)
    return at,yaw,d[-1]
def _gait(P,f0,f1,path,load=0.,inplace=False,cyc=None):
    s=P.s;sc=P.root.scale.x*P.h;n=f1-f0
    if inplace:L=1.;at=lambda q:V((0,0,0));yw=lambda q:0.
    else:at,yw,L=_path(path)
    sp=L/n;nat=sc*(.56 if not load else .47)*(1-.14*s.fem);
    if inplace:N=max(2,2*round(n/(cyc or 26)));step=nat
    else:N=max(1,round(L/min(nat*1.12,max(nat*.55,.16+sp*10.5))));step=L/N
    lat=.070*sc;an0=s.an;ps=[];roots=[];bl=_blinks(P,n+1);o=P.r.uniform(-.5,.5)
    def plant(k):
        """world place and heading of footfall k"""
        q=k*step;S=1 if k%2 else -1
        if inplace:return V((S*lat,0,0)),0.
        c=at(max(0,min(L,q)));y=yw(max(0,min(L,q)))
        if q<0 or q>L:c=c+V((math.sin(y),-math.cos(y),0))*(q-max(0,min(L,q)))
        return c+V((math.cos(y),math.sin(y),0))*S*lat,y
    ball=(s.ball-s.an);heel=V((0,.045,-s.an.z+.004));ball0=V((ball.x,ball.y,-s.an.z+.004))
    def ank(u,sd):
        """ankle offset from the planted spot and foot pitch while on the ground; u in steps from passing"""
        if u<-.28:a=-20*(1-S01((u+.5)/.22));pv=heel
        elif u<.12:a=0;pv=heel
        else:a=46*S01((u-.12)/.62)**1.15;pv=ball0
        off=V((0,0,an0.z))+pv-(Rx(a)@pv);return off,a
    for i in range(n+1):
        k=i/n*N;p=Pose(P);qb=k*step;Rm=V((0,0,0));yb=0.
        if not inplace:Rm=at(qb);yb=yw(qb)
        roots.append((Rm.copy(),yb));Ri=Matrix.Rotation(-yb,3,'Z');toL=lambda w:Ri@(w-Rm)/sc
        tau=2*math.pi*k;c1=math.cos(math.pi*k);s1=math.sin(math.pi*k)
        # k even: right foot is passing under the body, odd: left foot. c1=+1 right stance, -1 left stance
        bob=(.018-.007*(load>0))*math.cos(tau);p.loc=s.J['hips']+V((-.022*c1*1.,-.004,-.040+bob-.012*(load>0)));pel=7.*math.sin(math.pi*(k))
        p.set('hips',Rx(3.),Rz(pel*.9),Ry(2.4*c1*-1*-1.));lean=2. if not load else 0.
        p.set('spine',Rx(lean),Rz(-pel*.8),Ry(-1.6*c1));p.set('chest',Rx(1.5+1.2*math.cos(tau+.6)),Rz(-pel*1.05),Ry(-.9*c1));p.set('neck',Rx(1),Rz(pel*.5));p.set('head',Rx(-3-1.2*math.cos(tau+1.1)),Rz(pel*.45),Ry(.3*c1))
        feet={}
        for S,sd,par in(('R',-1,0),('L',1,1)):
            j=2*math.floor((k+.5-par)/2)+par          # last footfall that has touched down (contact at u=-.5)
            u=k-j
            if u<.74:
                w,y=plant(j);off,a=ank(u,sd);
                if inplace:w=w+V((0,u*step,0))
                g=toL(w)+Rz(math.degrees(y-yb)+7*sd)@off;yy=y;toe=-max(0,a)*.92 if u>.12 else 0
            else:
                v=(u-.74)/.76;w0,y0=plant(j);w1,y1=plant(j+2);e=S01(v)*.65+v*.35;o0,a0=ank(.74,sd);o1,a1=ank(-.5,sd)
                if inplace:w0=w0+V((0,.74*step,0));w1=w1+V((0,-.5*step,0))
                yy=y0+((y1-y0+math.pi)%(2*math.pi)-math.pi)*e;a=curve([(0,a0),(.35,30),(.75,-12),(1,a1)])(v);g=toL(w0).lerp(toL(w1),e)+Rz(math.degrees(yy-yb)+7*sd)@(o0.lerp(o1,e))+V((0,0,(.052+.0*load)*math.sin(math.pi*min(1,v**.8))));toe=-max(0,a0)*.92*(1-S01(v*3))
            feet[S]=(g,a,yy,toe)
        need=min(g.z+math.sqrt(max(.01,(((s.kn-s.hip).length+(s.an-s.kn).length)*.994)**2-(g.x-p.loc.x-(s.hw if S=='L' else -s.hw))**2-(g.y-p.loc.y)**2)) for S,(g,a,yy,t) in feet.items())+(s.J['hips'].z-s.hip.z)
        p.loc.z=min(p.loc.z,need) if need>s.J['hips'].z-.25 else p.loc.z
        for S,sd in(('L',1),('R',-1)):g,a,yy,toe=feet[S];h=math.degrees(yy-yb)+7*sd;p.leg(S,g,Rz(h)@Rx(a),V((math.sin(rad(h))*1.+.05*sd,-1,0)),toe)
        for S,sd in SD:
            w=math.sin(math.pi*k-.25)*(1 if S=='L' else -1);am=(1-.45*(load>0))*(1-.3*s.fem);p.hang(S,8+1.5*abs(w),2+w*21*am,20+10*max(0,w)*am+3,.32)
        p.face(bl[i],0,0);ps.append((p,k))
    return ps,roots,step
def _roots(P,f0,roots,scale=True):
    P.rk=getattr(P,'rk',{});P.root.rotation_mode='XYZ';py=None
    for i,(l,y) in enumerate(roots):
        if py is not None:y=py+((y-py+math.pi)%(2*math.pi)-math.pi)
        py=y;f=f0+i
        for a in range(3):P.rk.setdefault(('location',a),{})[f]=l[a]
        P.rk.setdefault(('rotation_euler',2),{})[f]=y
    for d in P.rk.values():
        for f in [f for f in d if f>f0+len(roots)-1]:del d[f]
    _write(P.root,P.rk)
def walk(P,f0,f1,path=None):
    """walk along path [(x,y,z) in world space] at an even speed: about 1.2 m a second looks natural (path=None: on the spot, for loops). Planted feet are fixed to the ground. Moves and turns P.root."""
    ps,ro,st=_gait(P,f0,f1,path,inplace=path is None)
    _show(P,f0,());_apply(P,f0,[p for p,k in ps]);path and _roots(P,f0,ro);P.step=st
def carry(P,f0,f1,path=None,hands=None):
    """walk with a basket of stones on the head. hands: 1 or 2 hands up"""
    tool(P,'basket');ps,ro,st=_gait(P,f0,f1,path,load=1.,inplace=path is None);hands=hands or (2 if P.seed%3==0 else 1);sd='R' if P.seed%2 else 'L';out=[]
    for p,k in ps:
        Q=p.g('spine')[0];c=math.cos(2*math.pi*k+1.);p.set('neck',ID);p.setg('head',Rx(-1+.5*c));p.q['neck']=p.q['head'].copy();p.q['neck']=ID.slerp(p.q['head'],.5);p.setg('head',Rx(-1+.5*c));H,X=p.g('head')
        for S,x in SD:
            if hands==2 or S==sd:
                g=X+H@V((x*.205,-.035,P.top+.055-p.J['head'].z));q=p.handq(S,V((0,-.5,.25)),V((-x*.10,-.15,1)));p.arm(S,g-q@((p.J['hand'+S]*-1)+V((p.s.H(.085,0,0).x*x,p.s.H(.085,0,0).y,p.s.H(.085,0,0).z))),q,V((x*1.,-.25,-.35)));p.curl(S,.42,thumb=.2)
        out.append(p)
    _show(P,f0,('basket',));_apply(P,f0,out);path and _roots(P,f0,ro);P.step=st
def _kneel(P,lean,hz=.285,hy=.13,sway=0.):
    p=Pose(P);p.loc=V((sway,hy,hz+.03));p.set('hips',Rx(lean*.30));p.set('spine',Rx(lean*.36));p.set('chest',Rx(lean*.34))
    for S,x in SD:
        h=p.g('thigh'+S)[1];l=(p.J['shin'+S]-p.J['thigh'+S]).length;sh=(p.J['foot'+S]-p.J['shin'+S]).length;kz=.062;dz=h.z-kz;kx=x*.165;K=V((kx,h.y-math.sqrt(max(.001,l*l-dz*dz-(kx-h.x)**2)),kz));A=K+V((-x*.055,math.sqrt(sh*sh-.012),.012)).normalized()*sh;p.leg(S,A,Rz(-x*8)@Rx(158),(K-(h+A)*.5).normalized())
    return p
def _fitlean(P,need,lo,hi,**k):
    """smallest lean for which need(pose) is true"""
    a=lo
    while a<hi and not need(_kneel(P,a,**k)):a+=2.5
    return a
def _strike(p,top,c,u,a0,a1,s1,h1,bulge,pole):
    """right arm and hammer. u=0: the hammer face sits exactly on `top`, striking along c, shaft along a0 (hand to head). u=1: hand at h1, shaft along a1, face towards s1. bulge pushes the middle of the swing clear of the body"""
    a0=a0-c*(a0.dot(c)/c.dot(c));A=_fr(a0,c).to_quaternion();Z=_fr(a1,s1).to_quaternion();Z=-Z if A.dot(Z)<0 else Z;k=max(0,min(1,u));M=A.slerp(Z,k).to_matrix();a=M.col[0].copy();sd=M.col[1].copy();h0=top-c*.062-_fr(a0,c).col[0]*HAM_L;hand=h0.lerp(h1,1-(1-k)**LEAD)+bulge*math.sin(math.pi*k)
    Q=p.handq('R',a,Quaternion(a,-HAM_R)@sd);p.arm('R',p.gripwr('R',hand,Q),Q,pole);p.curl('R',.92,thumb=.75)
LEAD=1.4       # the hand moves out before the hammer turns up
def _beat(every):
    """hammer curve u(t) and push curve j(t) of one blow: lift, short wait, fast drop, two frames on the chisel, rebound"""
    hit=int(every*.62);e=every/16;return hit,curve([(0,.50),(3*e,.90),(5*e,1.0),(7.2*e,1.0),(8.6*e,.55),(hit,0),(hit+1,0),(hit+3*e,.13),(every,.50)]),curve([(0,0),(hit,0),(hit+1,1),(hit+2.5*e,.3),(hit+4.5*e,0),(every,0)])
def chisel(P,f0,f1,work=(0.,-.48,0.),every=16):
    """kneel and carve: hammer in the right hand, chisel in the left. work = where the chisel meets the rock, in P's own space (metres, before root scale). Returns the frames of the blows; P.touch = work point in P.root space."""
    tool(P,'hammer','R');tool(P,'chisel','L');w=V(work)/P.h;P.touch=V(work);n=f1-f0+1;c=V((-.10,-.34,-.93)).normalized();s=P.s;reach=(s.el-s.sh).length+(s.wr-s.el).length;tipoff=.285
    gl=w-c*tipoff;qf=lambda p:p.handq('L',-c,V((-.80,-.62,0)))
    lean=_fitlean(P,lambda p:(p.gripwr('L',gl,qf(p))-p.g('uparmL')[1]).length<reach*.955,18,80);hit,q,jolt=_beat(every)
    bl=_blinks(P,n);ps=[];hits=[];a0=V((.90,-.30,.02));br=max(1,round(n/60))
    r=_kneel(P,lean);r.add('chest',Rz(3));h1=r.g('uparmR')[1]+V((-.235,-.135,.075))
    for i in range(n):
        t=i%every;u=q(t);j=jolt(t);T=2*math.pi*i/max(1,n-1)
        if t==hit:hits.append(f0+i)
        p=_kneel(P,lean+2.2*j-1.5*u+.6*math.sin(T*br),sway=.004*math.sin(T*max(1,br//2)));p.add('chest',Rz(-5*u+3),Ry(-3.*u));p.add('spine',Rz(-3*u))
        cj=c*(.006*j);wob=Rx(1.2*math.sin(T*2))@Ry(1.5*math.sin(T*3));cc=wob@c;g=w-cc*tipoff+cj;Q=p.handq('L',-cc,V((-.80,-.62,0)));p.arm('L',p.gripwr('L',g,Q),Q,V((.9,.35,-.05)));p.curl('L',.93,thumb=.75)
        _strike(p,w-cc*CHI_L+cj,cc,u,a0,V((-.30,.05,.95)),V((.30,-.93,.10)),h1,V((-.15,-.02,-.11)),V((-.65,.75,-.35)))
        p.look(w+V((0,0,.16)),.52);p.add('head',Rx(1.4*j));p.face(max(bl[i],.45*j),0,-9,brow=-3);ps.append(p)
    _show(P,f0,('hammer','chisel'));_apply(P,f0,ps);return hits
def chisel_wall(P,f0,f1,work=(0.,-.55,1.25),every=16):
    """stand and carve a wall in front. work = where the chisel meets the wall, in P's own space; the wall's face is the plane y = work y. Returns the frames of the blows; P.touch as in chisel()"""
    tool(P,'hammer','R');tool(P,'chisel_short','L');w=V(work)/P.h;P.touch=V(work);n=f1-f0+1;c=V((.66,-.66,-.30)).normalized();s=P.s;tipoff=.16;hit,q,jolt=_beat(every);bl=_blinks(P,n);ps=[];hits=[];br=max(1,round(n/60))
    a0=V((.12,-.18,.96));f_=V((-.55,-.75,.25));dz=w.z-1.25
    def base(u,j,T):
        p=Pose(P);p.loc=p.J['hips']+V((-.015,-.045+.01*math.sin(T*br)*.3,-.035-min(0,dz)*-.12));p.set('hips',Rx(5-8*dz),Rz(-12));p.set('spine',Rx(5+1.2*j-1.*u-9*dz),Rz(-8-3*u));p.set('chest',Rx(3+.8*math.sin(T*br)-6*dz),Rz(-7-4*u))
        p.leg('L',V((.13,-.17,p.J['footL'].z)),Rz(6),V((.15,-1,0)));p.leg('R',V((-.13,.13,p.J['footR'].z)),Rz(-24),V((-.35,-1,0)));return p
    h1=base(0,0,0).g('uparmR')[1]+V((-.27,-.12,.02))
    for i in range(n):
        t=i%every;u=q(t);j=jolt(t);T=2*math.pi*i/max(1,n-1)
        if t==hit:hits.append(f0+i)
        p=base(u,j,T);cj=c*(.005*j);cc=Rx(1.0*math.sin(T*2))@Rz(1.2*math.sin(T*3))@c;g=w-cc*tipoff+cj;Q=p.handq('L',-cc,f_);p.arm('L',p.gripwr('L',g,Q),Q,V((.6,.25,-1.)));p.curl('L',.93,thumb=.75)
        _strike(p,w-cc*CHS_L+cj,cc,u,a0,V((-.45,.12,.88)),V((.75,-.62,.10)),h1,V((-.03,-.02,0)),V((-.45,.55,-1.)))
        p.look(w,.85);p.add('head',Rx(1.2*j));p.face(max(bl[i],.4*j),0,-3,brow=-3);ps.append(p)
    _show(P,f0,('hammer','chisel_short'));_apply(P,f0,ps);return hits
def listen_rock(P,f0,f1,z=.42):
    """kneel at a rock whose top is z metres high, ear on the stone, tapping with a small hammer. Returns tap frames; P.touch = where the ear meets the rock (P.root space). Put the rock's near edge about 0.25 m in front of P."""
    tool(P,'tapper','R');zr=z/P.h;n=f1-f0+1;s=P.s;per=48;taps=(10,18,26);u=V((-.30,-.95,.12)).normalized();lf=V((.0,.0,-1.));lf=(lf-u*lf.dot(u)).normalized();Hq=(Matrix((lf,-(lf.cross(u)),u)).transposed()).to_quaternion();ear=V((.105*P.look['hs'],.012,s.J['head'].z+.105))-s.J['head']
    hz=max(.30,min(.50,zr-.02));need=lambda p:(p.g('neck')[1].z+.03)<zr+.135
    lean=_fitlean(P,need,25,92,hz=hz,hy=.10);ps=[];hits=[];bl=_blinks(P,n)
    tq=curve([(0,.25),(6,.9),(8,1.),(10,0),(11.5,.35),(15,.85),(16,.9),(18,0),(19.5,.35),(23,.85),(24,.9),(26,0),(28,.30),(36,.25),(48,.25)])
    for i in range(n):
        t=i%per;k=tq(t);T=2*math.pi*i/max(1,n-1);ls=S01((t-27)/6)*(1-S01((t-42)/6));p=_kneel(P,lean+.6*math.sin(T*max(1,round(n/70)))+1.5*ls,hz=hz,hy=.10);p.add('chest',Ry(9),Rz(-8));nk=p.g('neck')[0];p.setg('head',Hq);p.q['neck']=ID.slerp(p.q['head'],.42);p.setg('head',Hq)
        H,X=p.g('head');E=X+H@ear
        if i==0:dz=zr+.004-E.z
        p.loc.z+=dz;K=p;
        for S,x in SD:
            h=p.g('thigh'+S)[1];l=(p.J['shin'+S]-p.J['thigh'+S]).length;sh=(p.J['foot'+S]-p.J['shin'+S]).length;kz=.062;v=max(-l*.98,min(l*.98,h.z-kz));kx=x*.15;KN=V((kx,h.y-math.sqrt(max(.0004,l*l-v*v-(kx-h.x)**2)),kz));A=KN+V((-x*.04,math.sqrt(sh*sh-.012),.012)).normalized()*sh;p.leg(S,A,Rz(-x*8)@Rx(158),(KN-(h+A)*.5).normalized()+V((0,-.3,0)))
        E=p.g('head')[1]+H@ear
        if i==0:P.touch=V((E.x,E.y,zr))*P.h
        for q in taps:
            if t==q:hits.append(f0+i)
        tp=E+V((-.33,-.08,0));tp.z=zr;a0=V((.25,-.95,.10)).normalized();dn=V((0,0,-1));dn=(dn-a0*dn.dot(a0)).normalized();R=Quaternion(a0.cross(-dn).normalized(),rad(38*k));a=R@a0;sd=R@dn;hand=tp-dn*.036-a0*.19+V((-.01,.02,.055))*k;Q=p.handq('R',a,sd);p.arm('R',p.gripwr('R',hand,Q),Q,V((-1.,.45,.25)));p.curl('R',.98,thumb=.9)
        lp=E+V((.24,.02,0));lp.z=zr+.030;Q=p.handq('L',V((-.75,-.45,.0)),V((.35,-.93,-.02)));p.arm('L',lp,Q,V((1.,.3,.35)));p.curl('L',.05,thumb=.0,spread=2);p.face(max(bl[i],.9*ls),6*(1-ls),-4,brow=2-3*ls);ps.append(p)
    _show(P,f0,('tapper',));_apply(P,f0,ps);return hits
def dig(P,f0,f1,work=(0.,-.78,0.),every=40):
    """standing blows with a pick. work = where the point lands. Returns the frames of the blows"""
    tool(P,'pick','R');w=V(work)/P.h;P.touch=V(work);n=f1-f0+1;hit=int(every*.60);e=every/40;s=P.s;bl=_blinks(P,n);ps=[];hits=[];LG=.60-.055;ar=.25
    # u: 0 blow, 1 overhead
    u_=curve([(0,.12),(4*e,.26),(13*e,.92),(17*e,1.0),(19*e,1.02),(21.5*e,.62),(hit,0),(hit+1*e,-.012),(hit+4*e,.0),(hit+9*e,.02),(every,.12)]);jl=curve([(0,0),(hit-1,0),(hit,1),(hit+4*e,.2),(hit+8*e,0),(every,0)])
    thA=-131.;thB=22.
    def dirs(th):
        t=rad(th);d=V((-.06,math.sin(t),math.cos(t))).normalized();return d,(V((0,-math.cos(t),math.sin(t)))-d*0).normalized()
    d0,s0=dirs(thA);tip=lambda d,sd:d*(.60-.055)+sd*ar;gA=w-tip(d0,s0)*1.
    for i in range(n):
        t=i%every;u=u_(t);j=jl(t);T=2*math.pi*i/max(1,n-1)
        if t==hit:hits.append(f0+i)
        th=thA+(thB-thA)*u;d,sd=dirs(th);up=max(0,u);gr=gA.lerp(V((-.12,-.26,1.52)),S01(up)*.5+up*.5)+V((0,-.10,.0))*math.sin(math.pi*min(1,up))
        p=Pose(P);L=46*(1-up)-9*up+2*j;p.loc=p.J['hips']+V((.0,.10*(1-up)+.0*up,-.135*(1-up)-.02));p.set('hips',Rx(L*.42),Rz(-6*up));p.set('spine',Rx(L*.32),Rz(-4*up));p.set('chest',Rx(L*.30),Rz(-5*up-2*(1-up)))
        p.leg('L',V((.17,-.20,p.J['footL'].z)),Rz(10),V((.2,-1,0)));p.leg('R',V((-.18,.20,p.J['footR'].z+.0)),Rz(-22),V((-.35,-1,0)))
        slide=.0;gl=gr-d*(.30+.0*up)
        for S,g,pl in(('R',gr,V((-1,.25,-.35))),('L',gl,V((1,.25,-.45)))):Q=p.handq(S,d,sd);wr=p.gripwr(S,g,Q);p.arm(S,wr,Q,pl);p.curl(S,.92,thumb=.75)
        p.look(w+V((0,0,.05)),.75-.35*up);p.face(max(bl[i],.5*j),0,-6,brow=-3);ps.append(p)
    _show(P,f0,('pick',));_apply(P,f0,ps);return hits
def _speech(P,n):
    r=random.Random(P.seed+77);j=[0.]*n;f=2
    while f<n-6:
        w=r.randint(3,5);a=r.uniform(4.5,11)
        for k in range(w):
            if f+k<n:j[f+k]=max(j[f+k],a*math.sin(math.pi*(k+.5)/w))
        f+=w+(r.randint(6,11) if r.random()<.13 else 0)
    return j
def talk(P,f0,f1,look=None):
    """talking with the hands; look = world point of the listener"""
    n=f1-f0+1;jw=_speech(P,n);bl=_blinks(P,n,3);ps=[];g=max(1,round(n/62));lk=_loc(P,look,f0) if look else None
    for i in range(n):
        T=2*math.pi*i/max(1,n-1);p=_idle(P,i,n,.7,False);env=[S01(.5+.9*math.sin(T*g+o)) for o in(-1.2,.5)];p.add('chest',Rx(2.0*math.sin(T*g*2)),Rz(4*math.sin(T*g)))
        for S,x,e in(('R',-1,env[0]),('L',1,env[1])):
            b=.018*math.sin(T*g*4+x);tg=p.g('chest')[1]+V((x*(.235+.06*math.sin(T*g+x)),-.30-.03*e,-.10+.05*math.sin(T*g*2+x)+b));q=Pose(P);q.loc=p.loc;q.q=dict(p.q);Q=q.handq(S,V((x*.55,.05,.75)),V((-x*.25,-1.,.28+2.2*b)));q.arm(S,tg,Q,V((x*.6,.7,-.8)));q.curl(S,.16+.10*math.sin(T*g*2+x),thumb=.05,spread=3)
            for k in list(q.q):
                if k.endswith(S) and k[:2] in('cl','up','fo','ft','ha','in','mi','ri','pi','th') and k[:5] not in('thigh',):p.q[k]=p.q.get(k,ID).slerp(q.q[k],.12+.88*e if p.q.get(k,ID).dot(q.q[k])>=0 else 0.)
        if lk:p.look(lk,.9)
        p.add('head',Rx(2.8*math.sin(T*g*3+.6)+.12*jw[i]),Ry(2.5*math.sin(T*g)));p.face(bl[i],2*math.sin(T*g),0,jw[i],3+3*math.sin(T*g*2));ps.append(p)
    _show(P,f0,());_apply(P,f0,ps)
def point(P,f0,f1,target,hand=None):
    """raise an arm, point at a world target, hold"""
    n=f1-f0+1;t=_loc(P,target,f0);S=hand or ('L' if t.x>.15 else 'R');x=1 if S=='L' else -1;bl=_blinks(P,n,5);ps=[];L=min(22,max(6,n//2))
    for i in range(n):
        a=_idle(P,i,n,.6,False);b=_idle(P,i,n,.6,False);sh=b.g('uparm'+S)[1];d=(t-sh).normalized();yaw=max(-28,min(28,math.degrees(math.atan2(d.x,-d.y))*.3));b.add('spine',Rz(yaw*.4));b.add('chest',Rz(yaw*.6),Rx(-2));sh=b.g('uparm'+S)[1];d=(t-sh).normalized();r=.500+.004*math.sin(i*.12);Q=b.handq(S,V((-x*.30,0,1)),d);b.arm(S,sh+d*r,Q,V((x*.5,.35,-1)));b.curl(S,.86,idx=.02,thumb=.55);b.look(t,.92);k=BACK(i/L) if i<L else 1.;h=S01((i+3)/L*1.5);p=mixp(a,b,k)
        for q in('neck','head'):p.q[q]=a.q[q].slerp(b.q[q],h)
        p.face(bl[i],0,0,brow=4*h);ps.append(p)
    _show(P,f0,());_apply(P,f0,ps)
def look_up(P,f0,f1,pitch=34,shade=True):
    """lift the face to something high, one hand shading the eyes"""
    n=f1-f0+1;bl=_blinks(P,n,6);ps=[];L=min(26,max(8,n//2))
    for i in range(n):
        a=_idle(P,i,n,.6,False);b=_idle(P,i,n,.6,False);sw=3*math.sin(2*math.pi*i/max(1,n-1));b.add('hips',Rx(-2));b.add('spine',Rx(-4));b.add('chest',Rx(-6));b.set('neck',Rx(-pitch*.38),Rz(sw));b.set('head',Rx(-pitch*.45),Rz(sw));H,X=b.g('head')
        if shade:
            c=X+H@(V((-.050,-.172,.170))*(P.look['hs']/1.13));Q=H@b.handq('R',V((0,-1,.10)),V((1,-.10,.12)));f=b.ax('R')[0];b.arm('R',c-Q@(f*.105),Q,V((-1,-.15,-.55)));b.curl('R',.10,thumb=.2)
        k=BACK(i/L) if i<L else 1.;p=mixp(a,b,k);h=S01((i+2)/L*1.35)
        for q in('neck','head'):p.q[q]=a.q[q].slerp(b.q[q],h)
        p.face(bl[i],0,10*h,2.5*h,6*h);ps.append(p)
    _show(P,f0,());_apply(P,f0,ps)
def sit(P,f0,f1,seat=0.):
    """seat=0: on the ground, resting on the heels, hands on the thighs. seat 0.25 to 0.6: on a step, rock or stool that high, feet on the ground in front"""
    n=f1-f0+1;bl=_blinks(P,n,7);ps=[];z=seat/P.h;o=P.seed
    for i in range(n):
        T=2*math.pi*i/max(1,n-1);b=math.sin(T*max(1,round(n/80))+o);sw=math.sin(T*max(1,round(n/170))+o)
        if z<.2:p=_kneel(P,9+.8*b,hz=.245,hy=.16,sway=.006*sw)
        else:
            p=Pose(P);p.loc=V((.006*sw,.16,z+.118));p.set('hips',Rx(4));p.set('spine',Rx(6+.7*b));p.set('chest',Rx(5))
            for S,x in SD:a=p.J['foot'+S];p.leg(S,V((x*.125,-.27-.05*(x>0),a.z)),Rz(9*x),V((x*.14,-1,.25)))
        p.add('chest',Rx(-1.3*b),Ry(-1.2*sw));p.set('neck',Rx(-1),Rz(6*sw));p.set('head',Rx(-7),Rz(9*sw))
        for S,x in SD:k=p.g('thigh'+S)[1].lerp(p.g('shin'+S)[1],.66);Q=p.handq(S,V((-x*.85,-.35,.10)),V((-x*.18,-.90,-.30)));p.arm(S,k+V((x*.004,.085,.150+.002*b)),Q,V((x*.85,.6,-.3)));p.curl(S,.20,thumb=.1)
        p.face(bl[i],2*sw,0);ps.append(p)
    _show(P,f0,());_apply(P,f0,ps)
ANIM=dict(walk=walk,carry=carry,chisel=chisel,chisel_wall=chisel_wall,dig=dig,stand=stand,talk=talk,sit=sit,listen_rock=listen_rock,look_up=look_up)
# =====================================================================  many people far away
def crowd(n,kinds,points,anim='stand',seed=0,f0=1,f1=240,face=None,variants=8,scale=1.):
    """n far-away people as instances of a few light, really moving people.
    points: list of (x,y,z) or (x,y,z,yaw), or paths [[(x,y,z),...],...] for walk and carry (they then move along them, back to the start when done).
    anim: one name or a list ('chisel','dig','carry','walk','stand','talk','sit'). face: world point everybody turns to. Returns the list of empties."""
    r=random.Random(seed);kinds=[kinds] if isinstance(kinds,str) else list(kinds);an=[anim] if isinstance(anim,str) else list(anim);protos=[];combo=[(k,a) for a in an for k in kinds];m=max(variants,len(combo));per=dict(chisel=48,chisel_wall=48,dig=40,walk=52,carry=52).get
    for i in range(m):
        k,a=combo[i%len(combo)];c=bpy.data.collections.new(f'crowd{seed}_{i}');P=person(k,seed*100+i,lod=1,col=c);L=per(a) or 96;L=min(L,max(12,f1-f0+60));off=r.randrange(L);ANIM[a](P,1,1+L)
        for fc in _chan(P.arm).fcurves:fc.modifiers.new('CYCLES')
        _shift(P,-off-L*2);protos.append((a,c,P))
    out=[];holder=B.col('crowd%d'%seed);speed={}
    for i in range(n):
        q=points[i%len(points)];a,c,P=r.choice(protos) if len(an)>1 else protos[r.randrange(len(protos))];e=bpy.data.objects.new('cr',None);e.instance_type='COLLECTION';e.instance_collection=c;e.empty_display_size=.1;s=scale*r.uniform(.95,1.05);e.scale=(s,)*3;holder.objects.link(e)
        if isinstance(q[0],(tuple,list,V)):
            if a not in('walk','carry'):
                w=[x for x in protos if x[0] in('walk','carry')]
                if w:a,c,P=r.choice(w);e.instance_collection=c
            at,yw,L=_path(q);v=P.step*4/(per(a) or 52)*s;d0=r.uniform(0,L);K={}
            for f in range(f0,f1+1,2):
                d=(d0+v*(f-f0))%L;l=at(d)
                for j in range(3):K.setdefault(('location',j),{})[f]=l[j]
                y=yw(d);pv=K.setdefault(('rotation_euler',2),{});o=pv.get(f-2,y);pv[f]=o+((y-o+math.pi)%(2*math.pi)-math.pi)
            _write(e,K)
        else:
            e.location=q[:3];yaw=q[3] if len(q)>3 else (math.atan2(face[0]-q[0],-(face[1]-q[1]))+r.uniform(-.3,.3) if face else r.uniform(0,6.28));e.rotation_euler=(0,0,yaw)
        out.append(e)
    return out
def _shift(P,d):
    for fc in _chan(P.arm).fcurves:
        k=len(fc.keyframe_points);a=np.empty(k*2,np.float32);fc.keyframe_points.foreach_get('co',a);a[::2]+=d;fc.keyframe_points.foreach_set('co',a);fc.update()
