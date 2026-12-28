"""Nain Singh Rawat, the way to Lhasa 1865-66: every model for the film. 1 unit = 1 m, z up, cameras look to +y.
Colour world: ochre earth, whitewash, maroon cloth, high blue sky, snow only far away (and on the pass).
Artist's guesses, not in the research: his clothes, the faces, the plan of the town (a generic hill town, nobody's likeness).
Things carried by a person hang on P.root and are keyed from the pose itself (put), so a hand and its object cannot part."""
import sys,os,math,random,re;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,icestupa as I,dholavira as D,people as H
from lib import V
from mathutils import Matrix,Quaternion
from mathutils.geometry import tessellate_polygon
from dholavira import K,Sh,N,keyval,fastmesh,gridf,fb,sweep,smooth,TAU,key,act,lean,reach,local,kneel,squat,both,hold,Rx,Ry,Rz,S01,run
from people import A3,Op,cap as Cp,ell,Part,CLOTH,LEATHER,HAIR,shell,cloth,torso,limbs,skirt,skirtW,sash as _sash,ring,sph,rgb,mix,ss,tubes,headops,shoes
PL=B.plain
MAR,OCH,CRM,GRN='#4d1f17','#c9892e','#eadfc6','#3f5a3a'
EARTH=('#7a4520','#b3763a','#dca868')
S=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
# =====================================================================  clothes
def hat(s,L,lod=0,grow=0.):
    """felt cap with a turned-up fleece brim ('fur'), or an official's wide hat ('wide')"""
    out=[];sk=headops(s,L)[1:2]+headops(s,L)[3:4];kind=L.get('hat','fur');cc,c2=rgb(L['cap']),rgb(L['cap2']);one=lambda v:s.one(len(v),'head')
    def add(o,lo,hi,c,h=.0045):v,q=cloth(o,lo,hi,h,lod);out.append(Part(v,q,CLOTH,c(v) if callable(c) else c,one(v)))
    line=lambda Y:1.660-.020*ss(Y,-.06,.03)-.040*ss(Y,.03,.10);an=lambda X,Y:np.arctan2(X,-(Y-.02))
    if kind=='fur':
        add(shell(sk,.030,[lambda X,Y,Z:line(Y)-Z],lambda X,Y,Z:-.0022*np.cos(an(X,Y)*6)*(1-ss(Z,1.76,1.79))-.030*ss(Z,1.70,1.78),.006),A3(-.15,-.16,1.55),A3(.15,.18,1.84),lambda v:mix(np.tile(cc,(len(v),1)),cc*.55,(np.abs(np.sin(an(v[:,0],v[:,1])*3))<.10)*1.))
        fz=lambda X,Y,Z:-.0035*np.sin(X*230+Z*90)*np.sin(Y*210+Z*130)-.002*np.sin(X*420+Y*380+Z*400)
        add(shell(sk,.050,[lambda X,Y,Z:np.abs(Z-line(Y)-.012)-(.026+.010*ss(-Y,.02,.09))],fz,.012),A3(-.18,-.19,1.52),A3(.18,.21,1.76),lambda v:mix(np.tile(c2,(len(v),1)),c2*1.7,(np.sin(v[:,0]*330+v[:,2]*250)*np.sin(v[:,1]*310+v[:,2]*200)>.35)*.55),.0045)
    else:
        n=40;pr=[(.088,1.655),(.105,1.668),(.150,1.672),(.196,1.690),(.200,1.697),(.192,1.698),(.150,1.684),(.108,1.690),(.100,1.722),(.080,1.755),(.045,1.778),(.012,1.786)];a=np.arange(n)*TAU/n;v=np.array([[math.cos(q)*r,.016+math.sin(q)*r*1.05,z-.05*math.sin(q)*r] for r,z in pr for q in a]);m=len(pr);i=np.arange(m-1)[:,None]*n;j=np.arange(n)[None,:];f=np.stack(np.broadcast_arrays(i+j,i+(j+1)%n,i+n+(j+1)%n,i+n+j),-1).reshape(-1,4);c=np.repeat(np.array([c2]*3+[c2]*4+[cc]*5),n,0);out.append(Part(v,f,CLOTH,c,one(v)))
        v,f=sph((0,.016,1.795),(.016,.016,.020),14,10);out.append(Part(v,f,CLOTH,rgb('#b8402a'),one(v)));r=random.Random(2)
        for k in range(26):t=k*TAU/26;C=np.array([[math.cos(t)*q,.016+math.sin(t)*q,z] for q,z in((.006,1.796),(.050,1.782),(.088,1.752+r.uniform(-.004,.004)))]);v,f=tubes(C[None],.0045,5);out.append(Part(v,f,CLOTH,rgb('#a8321f'),one(v)))
    return out
def dress_t(kind,s,L,body,ops,lod):
    """outfit 'chuba': long wool robe, V neck with cream shirt, fleece collar, broad sash, felt boots, hat. outfit 'coat': plain long coat over trousers"""
    out=[];hide=[];b=s.b;sd=L['seed']*1.7;to=torso(s);lb=limbs(s);AR=lb[0:4]+lb[8:12];T=lambda p,x:(p[0]*x,p[1],p[2]);f=(s.wr-s.el).normalized();ch=L['outfit']=='chuba'
    def add(o,lo,hi,mat,colf,Wf,cut=True,h=.0062):
        v,q=cloth(o,lo,hi,h,lod);c=colf(v) if callable(colf) else rgb(colf);out.append(Part(v,q,mat,c,Wf(v,q)))
        if cut:hide.append(o)
    wrist=lambda X,Y,Z:np.where(np.abs(X)>.25,(np.abs(X)-s.wr.x)*f.x+(Y-s.wr.y)*f.y+(Z-s.wr.z)*f.z-.006,-.1);nk=lambda X,Y,Z:-(np.sqrt(X**2+(Y-.008)**2+((Z-1.475)*.9)**2)-.064);ex=[]
    for x in(1,-1):ex+=[Cp(T(s.sh,x),T(s.el,x),.060*b,.055*b,k=.03),Cp(T(s.el,x),T(s.wr,x),.055*b,.050*b,k=.03)]
    aW=lambda v,q:s.weights(v,q,it=8,only=('hips','spine','chest','clav','neck','uparm','fore'));rc,tr,sh=rgb(L['robe']),rgb(L['trim']),rgb(L['shirt']);cb=rgb(L['belt'])
    def vee(v):x,y,z=np.abs(v[:,0]),v[:,1],v[:,2];return x-(z-(1.255 if ch else 1.30))*.42+(y>-.02)*9
    def cf(v):
        w=wrist(v[:,0],v[:,1],v[:,2]);c=np.tile(rc,(len(v),1))*(1+.10*np.sin(v[:,2:3]*260)*np.sin(v[:,0:1]*240));d=vee(v);c=mix(c,tr,(d<.022)*1.);c=mix(c,sh,(d<.004)*1.);c=mix(c,tr,(w>-.050)*1.)
        if not ch:
            for z in(1.24,1.16,1.08):c=mix(c,rgb('#c89a40'),(np.hypot(v[:,0]-.028,v[:,2]-z)<.010)*(v[:,1]<-.04)*1.)
        return c
    if ch:
        zb=.955;fold=lambda X,Y,Z:-.0040*np.sin(Z*48+X*30+2*np.sin(X*14+sd)+Y*24)*np.exp(-((Z-1.06)/.10)**2)-.0032*np.sin((np.abs(X)*.6-Z*.8)*80+sd)*(np.abs(X)>.22)
        blouse=[ell((0,.004,1.06),(.150*b,.120*b,.075),k=.05)]
        add(shell(to+AR+ex+blouse,.015,[lambda X,Y,Z:zb-Z,wrist,nk],fold,.005),A3(-.62,-.26,zb-.03),A3(.62,.26,1.50),CLOTH,cf,aW)
        hem=L.get('hem',.19);o,lo,hi=skirt(s,hem,.205,.95,sd,.35);bd=L.get('band');add(o,lo,hi,CLOTH,lambda v:mix(mix(np.tile(rc,(len(v),1)),tr,(v[:,2]<hem+.035)*1.),rgb(bd) if bd else tr,((np.abs(v[:,2]-hem-.075)<.012)&bool(bd))*1.),lambda v,q:skirtW(s,v),h=.0068)
        if L.get('apron'):
            ap=[rgb(c) for c in L['apron']];g=[q for q in o];oo=[H.grp(g,k=.004,grow=.008),Op('i',lambda X,Y,Z:np.maximum(np.abs(X)-.13,Y+.03),lo,hi,.004),Op('i',lambda X,Y,Z:np.maximum(hem+.10-Z,Z-.98),lo,hi,.004)];add(oo,lo,hi,CLOTH,lambda v:np.array(ap)[(np.floor((v[:,2]+.02*np.sign(v[:,0]))/.034).astype(int)+(v[:,0]>0)*1)%len(ap)],lambda v,q:skirtW(s,v),False)
        o,lo,hi=_sash(s,1.000,.052,.040,sd);add(o,lo,hi,CLOTH,L['belt'],lambda v,q:s.weights(v,q,it=8,soft=.03,only=('hips','spine')),h=.005)
    else:
        o=[ell((0,.008,.94),(.150*b,.118*b,.10),k=.05),ell((0,.010,.865),(.075,.085,.065),k=.05)]+[ell((.062*x,.064,.90),(.084*b,.082*b,.090),k=.03) for x in(1,-1)]
        for x in(1,-1):o+=[Cp(T(s.hip,x),T(s.kn,x),.096*b,.068*b,k=.03),Cp(T(s.kn,x),T(s.an-V((0,0,.02)),x),.066*b,.056,k=.03)]
        lo,hi=A3(-.26,-.2,.055),A3(.26,.2,1.02);o+=[Op('d',lambda X,Y,Z:-.0036*np.sin(Z*95+X*34+3*np.sin(Y*20))*(np.exp(-((Z-.47)/.10)**2)+np.exp(-((Z-.12)/.07)**2)*1.4),lo,hi),Op('i',lambda X,Y,Z:np.maximum(.062-Z,Z-1.0),lo,hi,.004)];add(o,lo,hi,CLOTH,L['pants'],lambda v,q:s.weights(v,q,it=10,soft=.02,only=('hips','thigh','shin')))
        zb=.72;e2=ex+[ell((0,.008,.86),(.172*b,.146*b,.26),k=.07)]
        add(shell(to+AR+e2,.018,[lambda X,Y,Z:zb-Z,wrist,nk],lambda X,Y,Z:-.003*np.sin((np.abs(X)*.6-Z*.8)*80+sd)*(np.abs(X)>.22)-.003*np.sin(Z*50+X*30)*np.exp(-((Z-1.02)/.1)**2),.006),A3(-.64,-.26,zb-.03),A3(.64,.27,1.51),CLOTH,cf,lambda v,q:s.weights(v,q,it=8,only=('hips','spine','chest','clav','neck','uparm','fore')))
    bc=L['boot'];out.append(shoes(s,bc,lod,'#2a1c14'));hide.append([Op('u',lambda X,Y,Z:Z-.105,None,None,.001)])
    if ch:
        o=[Cp(T(s.kn-V((0,0,.05)),x),T(s.an+V((0,.006,.0)),x),.066*b,.052,k=.02) for x in(1,-1)];lo,hi=A3(-.22,-.14,.05),A3(.22,.16,.46);o.append(Op('i',lambda X,Y,Z:np.maximum(.07-Z,Z-.42),lo,hi,.004));add(o,lo,hi,CLOTH,lambda v:mix(np.tile(rgb(bc)*.8,(len(v),1)),rgb(L.get('bootband',OCH)),((v[:,2]>.22)&(v[:,2]<.25))*1.),lambda v,q:s.weights(v,q,it=6,only=('shin','foot')))
    if L.get('collar'):
        sc=rgb(L['collar']);v,q=ring((0,.016,1.430),(0,-.34,1),.078,.026,44,12,sec=lambda p,a:1+.10*math.sin(p*7+a*61)+.08*math.sin(a*97));v[:,1]-=.012*(v[:,1]<0);out.append(Part(v,q,CLOTH,mix(np.tile(sc,(len(v),1)),sc*.72,(np.sin(v[:,0]*310+v[:,2]*260)*np.sin(v[:,1]*290)>.2)*.7),s.one(len(v),{'neck':.45,'chest':.55})))
    if L.get('cap'):out.extend(hat(s,L,lod))
    if L.get('braid'):
        t=np.linspace(0,1,24);C=np.stack([.010*np.sin(t*5),.112+.050*np.sin(np.minimum(t*1.8,1)*1.6)-.020*t,1.60-.52*t],1);v,q=tubes(C[None],(.0165-.006*t)[None],12,up=(0,1,0),sec=lambda p,a:1+.20*math.sin(a*70+p));out.append(Part(v,q,HAIR,rgb(L['hair']),s.one(len(v),{'chest':.85,'head':.15})))
    if s.fem>.5 and ch:
        for x in(1,-1):t=np.linspace(0,1,16);C=np.stack([x*(.072+.030*t),-.050-.085*np.minimum(t*2.2,1)+.02*t,1.56-.34*t],1);v,q=tubes(C[None],(.0135-.004*t)[None],10,up=(0,1,0),sec=lambda p,a:1+.22*math.sin(a*52+p));out.append(Part(v,q,HAIR,rgb(L['hair']),s.one(len(v),{'head':.25,'chest':.75})))
    return out,hide
_VER=5
if not hasattr(H,'dress_ns'):
    _d0=H.dress;H.dress=lambda kind,s,L,body,ops,lod:dress_t(kind,s,L,body,ops,lod) if L.get('outfit') in('chuba','coat') else _d0(kind,s,L,body,ops,lod);H.dress_ns=1
_c=dict(outfit='chuba',shirt=CRM,beard=None,cap='#a8652a',cap2='#3a2216',boot='#4a2c1e',collar=None,bag=OCH)
LOOKS=dict(
 # the same man in every shot
 ns=('visitor_man',dict(_c,robe=MAR,trim='#c08a3a',belt=OCH,shirt='#f2e8d2',cap='#c47a28',cap2='#2e1a12',collar='#d8c6a2',boot='#3a2218',bootband='#9a3a28',skin='#b67c54',moustache='big',stubble=.35,hair='#1c1614',browc='#17110f',braid=1,height=1.0,build=1.02,face=5)),
 off=('visitor_man',dict(_c,hat='wide',robe='#22355c',trim='#c9973c',belt='#8c2f22',cap='#d9a63a',cap2='#c98f2a',collar=None,boot='#2c1d18',bootband='#c9973c',skin='#b98560',moustache='thin',stubble=.05,height=1.05,build=1.08,face=11,band='#c9973c')),
 t1=('visitor_man',dict(_c,robe='#8a5a34',trim='#4a2a1c',belt='#8c2f22',cap='#6d3a22',cap2='#5a4230',skin='#a9724e',moustache=None,stubble=.15,face=2)),
 t2=('visitor_man',dict(_c,robe='#d8c5a0',trim='#7a2a1e',belt='#7a2a1e',cap='#7a2a1e',cap2='#6a5136',skin='#b27c56',moustache='thin',stubble=.1,face=3)),
 t3=('visitor_man',dict(_c,robe='#4c4a38',trim=OCH,belt=OCH,cap='#c9892e',cap2='#4a3424',skin='#9c6844',moustache='big',stubble=.3,face=4,build=1.05)),
 tw=('visitor_woman',dict(_c,robe='#4a2430',trim='#c9973c',belt='#c9892e',cap=None,skin='#b98562',apron=('#8c2f22','#d9a63a','#3f6a5a','#eadfc6','#a8502a'),height=.95,shirt='#d98a5a')),
 tw2=('visitor_woman',dict(_c,robe='#6d4a2c',trim='#7a2a1e',belt='#7a2a1e',cap=None,skin='#ad7852',apron=('#c9892e','#7a2a1e','#eadfc6','#2f5a6a'),height=.93,shirt='#8c2f22')),
 # survey office
 clerk=('visitor_man',dict(outfit='coat',robe='#3c4a3a',trim='#2a3428',shirt='#f2ead8',pants='#cdbb94',boot='#2e2019',belt=OCH,cap=None,collar=None,bag=OCH,skin='#9a6846',moustache='thin',beard=None,stubble=.1,face=7,hair='#241c18')),
 sahib=('visitor_man',dict(outfit='coat',robe='#7a5a3c',trim='#4a3424',shirt='#f4eee0',pants='#e0d3b4',boot='#3a2619',belt=OCH,cap=None,collar=None,bag=OCH,skin='#d3a184',moustache='big',beard='full',stubble=.1,face=8,hair='#3a2618',beardc='#7a563a',browc='#5a3c28',height=1.04)))
SEED=dict(ns=5,off=11,t1=2,t2=3,t3=4,tw=6,tw2=7,clerk=8,sahib=9)
def person(kind,seed=None,lod=0,col=None,cache=True,**k):
    a,l=LOOKS[kind];L={**l,**k};L['ver']=_VER;P=H.person0(a,SEED[kind] if seed is None else seed,lod,col,cache,**L);P.look2=L
    if not lod:faces(P)
    return P
_pp=H.person
H.person=lambda kind='worker',seed=0,lod=0,col=None,cache=True,**look:person(kind,seed%3+1,lod,col,cache,**look) if kind in LOOKS else _pp(kind,seed,lod,col,cache,**look)
# ---------------------------------------------------------------------  faces: smile and worry as shape keys (the shared body has no mouth corners to move)
def faces(P):
    o=P.body;me=o.data;n=len(me.vertices);v=np.empty(n*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3);hs=P.look['hs'];c=np.array((0,.012,1.475));q=c+(v-c)/hs;x=np.abs(q[:,0]);sg=np.sign(q[:,0]);y,z=q[:,1],q[:,2];fr=S(-y,.045,.075)*(z>1.47)*(z<1.72);g=lambda a,b,r,r2=None:np.exp(-((x-a)/r)**2-((z-b)/(r2 or r))**2)*fr
    o.shape_key_add(name='Basis')
    def add(nm,dx,dy,dz):d=np.stack([dx*sg,dy,dz],1)*hs;k=o.shape_key_add(name=nm);k.data.foreach_set('co',(v+d).astype(np.float32).ravel());k.value=0
    co=g(.028,1.540,.0135,.016);ch=g(.046,1.570,.018);lo=g(0,1.522,.018,.010);br=(z>1.617)*(z<1.655)*fr;iw=np.exp(-((x-.012)/.018)**2);ow=np.exp(-((x-.055)/.020)**2)
    add('smile',co*.0085,co*.0035-ch*.0045,co*.0100+ch*.0050-lo*.0012);add('worry',-co*.0020,co*0,-co*.0060+br*(iw*.0085-ow*.0045));add('stern',co*0,co*0,-co*.0020-br*iw*.0060)
def expr(P,ks,name='smile'):
    k=P.body.data.shape_keys.key_blocks[name]
    for f,v in ks:k.value=v;k.keyframe_insert('value',frame=int(f))
# ---------------------------------------------------------------------  acting
def man(kind,x,y,z,rz,n,fn=None,anim=None,kw={},amt=.45,**k):
    """rz 0 looks at the camera (-y), + turns to the picture's right. fn(p,i,L) works in world metres: L(world point) -> the person's own space"""
    P=person(kind,**k);P.root.location=(x,y,z);P.root.rotation_euler=(0,0,math.radians(rz));P.items={};bpy.context.view_layer.update()
    if anim:getattr(H,anim)(P,1,n,**kw)
    if fn:L=local(x,y,z,rz,P.h);P.fn=1;act(P,1,n,lambda p,i,m,T_:fn(p,i,L),amt)
    return P
def walk(P,n,path,fn=None,f0=1):
    """walk along path in world metres and do something with the arms and the head: fn(p,i)"""
    ps,ro,st=H._gait(P,1,n+1,path)
    if fn:
        for i,(p,k) in enumerate(ps):fn(p,i)
    H._show(P,1,());H._apply(P,1,[p for p,k in ps]);H._roots(P,1,ro);P.step=st;return st
def give(P,o):o.parent=P.root;return o
def put(P,o,i,g,rot=(0,0,0)):
    """object o (child of P.root) stands at g in the person's space on frame i+1"""
    o.location=V(g)*P.h;o.rotation_mode='XYZ' if len(rot)==3 else 'QUATERNION'
    if len(rot)==3:o.rotation_euler=rot;o.keyframe_insert('rotation_euler',frame=i+1)
    else:o.rotation_quaternion=rot;o.keyframe_insert('rotation_quaternion',frame=i+1)
    o.keyframe_insert('location',frame=i+1)
def chest(p,x,y,z):"""a point carried by the chest""";Q,X=p.g('chest');return X+Q@V((x,y,z))
def fist(p,S_,g,curl=.85,thumb=(0,0,1),fing=None,pole=None):
    """the fist closes round a thing at g, shaft along `thumb`"""
    x=1 if S_=='L' else -1;Q=p.handq(S_,V(thumb),V(fing or (-x*.75,-.8,0)));p.arm(S_,p.gripwr(S_,V(g),Q),Q,V(pole or (x*.7,.45,-.9)));p.curl(S_,curl,thumb=curl*.75);return Q
def grip(p,S_,t,curl=.35,thumb=(0,0,1),fing=None):
    x=1 if S_=='L' else -1;Q=p.handq(S_,V(thumb),V(fing or (-x*.35,-1.,0)));p.arm(S_,p.gripwr(S_,V(t),Q),Q,V((x*.8,.5,-.5)));p.curl(S_,curl,thumb=.2,spread=2)
def palm(p,S_,t,fing=(0,-1,-.1),up=False,curl=.12):
    x=1 if S_=='L' else -1;s=-1 if up else 1;Q=p.handq(S_,V((-x*s,0,0)),V(fing));p.arm(S_,p.gripwr(S_,V(t),Q),Q,V((x*.8,.6,-.4)));p.curl(S_,curl,thumb=.1,spread=3)
def capobj(P):
    """his cap as a separate object: vertices measured from the head joint, so put(P,o,i,*headm(p)) wears it"""
    L=dict(P.look2);L.update(cap=LOOKS['ns'][1]['cap'],cap2=LOOKS['ns'][1]['cap2'],seed=5);s=P.s;hs=P.look['hs'];c=np.array((0,.012,1.475));J=np.array(H.Body(0,P.look['build'],0).J['head']);ps=hat(s,L);v,f,cc,m=[],[],[],0
    for p in ps:v.append(c+(p.v-c)*hs-J);f.append(p.f+m);cc.append(p.c);m+=len(p.v)
    o=fastmesh('capo',np.concatenate(v),np.concatenate(f),H._mat(CLOTH),True);a=o.data.attributes.new('Col','FLOAT_COLOR','POINT');q=np.concatenate(cc);a.data.foreach_set('color',np.concatenate([q,np.ones((len(q),1))],1).astype(np.float32).ravel());a=o.data.attributes.new('rest','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',np.concatenate(v).astype(np.float32).ravel());o.scale=(P.h,)*3;return give(P,o)
# =====================================================================  things he carries
def copper():return PL('copper','#b8622e',.30,.9)
def brass():return PL('brass','#c99a3c',.28,.9)
def silver():return PL('silverm','#d8d4cc',.22,.95)
def wood(n='wd',c='#6e4226'):return PL(n,c,.7,bump=.5,scale=14)
def coral():return PL('coral','#c8321f',.35)
def bead2():return PL('bead2','#2c1812',.4)
def cord():return PL('cordm','#e2c48c',.9)
def empty(name='e'):return B.link(bpy.data.objects.new(name,None))
def wheel(n,s=1.25,spin=1.1,lid=False):
    """copper prayer wheel, 7.5 cm across, origin in the fist. returns (root, drum, lid). No letters on it."""
    r=empty('wheel');k=K();k.add(B.lathe(0,0,[(.008,-.075),(.012,-.07),(.010,-.03),(.0085,.03),(.010,.052),(.013,.058),(.004,.060)],16),wood('whd','#5a2f1a'));k.add(B.tube((0,0,.05),(0,0,.172),.0035,n=8),brass());h=k.build('whandle',True);h.parent=r
    k=K();k.add(B.lathe(0,0,[(.010,.066),(.034,.066),(.0385,.070),(.0385,.076),(.0355,.079),(.0355,.128),(.034,.130)],36),copper())
    for i in range(12):a=i*TAU/12;k.add(B.ball(math.cos(a)*.0365,math.sin(a)*.0365,.103,.0052,.0052,.016,8,6),brass() if i%3 else coral())
    for z in(.082,.124):k.add(D.torus(.0362,.0018,40,6) if 0 else ([(x,y,q+z) for x,y,q in D.torus(.0362,.0018,40,6)[0]],D.torus(.0362,.0018,40,6)[1]),silver())
    c=[(math.cos(t*.5)*(.037+.06*t),math.sin(t*.5)*(.037+.06*t),.100-.018*t*t) for t in np.linspace(0,1,8)]
    for a,b in zip(c,c[1:]):k.add(B.tube(a,b,.0014,n=5),brass())
    k.add(B.ball(*c[-1],.0085,n=10,m=8),coral());d=k.build('wdrum',True);d.parent=r
    k=K();k.add(B.lathe(0,0,[(.0385,.128),(.0395,.131),(.0385,.136),(.030,.143),(.014,.150),(.008,.156),(.010,.160),(.006,.166),(.001,.172)],36),copper());k.add(B.lathe(0,0,[(.0392,.1335),(.0402,.1345),(.0392,.1355)],36),silver());l=k.build('wlid',True);l.parent=r if lid else d
    r.scale=(s,)*3
    if spin:
        for f in(1,n+1):d.rotation_euler=(0,0,-TAU*spin*f/24);d.keyframe_insert('rotation_euler',frame=f)
        D.linear(d)
    return r,d,l
def malabeads(P_,big,r,name='mala',r2=1.55):
    """beads at points P_, big = indices of the large dark ones"""
    k=K();c,d=coral(),bead2()
    for i,p in enumerate(P_):q=r*r2 if i in big else r;k.add(B.ball(*p,q,q,q*.92,12 if q>.004 else 9,8 if q>.004 else 6),d if i in big else c)
    k.add(([tuple(p) for p in []],[]),cord());return k
def mala(L_=.40,w=.052,r=.0056):
    """rosary of 100 coral beads, every tenth larger and dark, hanging in a loop; origin at the top where the hand holds it"""
    t=np.linspace(0,1,400);x=w*np.sin(TAU*t)*(.35+.65*np.sin(math.pi*t));z=-L_*(1-np.cos(TAU*t))/2;p=np.stack([x*.55,-x*.75,z],1);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];u=np.linspace(0,d[-1],101)[:-1];q=np.stack([np.interp(u,d,p[:,i]) for i in range(3)],1);k=malabeads(q.tolist(),set(range(5,100,10)),r)
    k.add(B.lathe(0,0,[(.003,-L_+.0),(.007,-L_-.012),(.010,-L_-.05),(.002,-L_-.052)],10),PL('tassel','#8c2f22',.9));return k.build('mala',True)
def paperm(name='paperm',cols=('#cfb482','#e6d2a4','#f4e8c8')):
    if name in B._M:return B._M[name]
    s=Sh(name);tc=s.node('ShaderNodeTexCoord');p=tc.outputs['Object'];n=s.noise(p,6,7,.65);g=s.noise(p,90,4,.7);s.set(Base_Color=s.ramp(n*.7+g*.3,(.32,cols[0]),(.5,cols[1]),(.66,cols[2])),Roughness=.92,Specular_IOR_Level=.15);s.bump(g,.25,.001);return s.done()
def ink():return PL('inkm','#2a1a14',.8)
def strokes(k,w,h,lines,frm=0.,upto=1.,seed=1,m=None,z=.0012,th=.004,skip=()):
    """made-up pen strokes, no real letters"""
    r=random.Random(seed);x0,x1=-w*.40,w*.40
    for j,y in enumerate(np.linspace(h*.40,-h*.40,lines)):
        if j in skip or not frm<=(h*.40-y)/(h*.80)<=upto:continue
        x=x0
        while x<x1-.02*w/.3:
            L=r.uniform(.05,.13)*w;L=min(L,x1-x);k.add(B.box(x+L/2,y,z,L,th,.0008),m or ink())
            if r.random()<.55:q=x+L*r.uniform(.2,.8);k.add(B.box(q,y+th*1.6,z,th*.9,th*2.6,.0008),m or ink())
            if r.random()<.35:q=x+L*r.uniform(.2,.8);k.add(B.box(q,y-th*1.5,z,th*.9,th*2.2,.0008),m or ink())
            x+=L+r.uniform(.02,.045)*w
    return k
def sheet(w=.24,h=.32,lines=9,seed=1,name='sheet',upto=1.,frm=0.,curl=.0,skip=(),mat=None,th=.004):
    k=K();n=9;v=[];f=[]
    for j in range(n):
        for i in range(n):a,b=i/(n-1)-.5,j/(n-1)-.5;v.append((a*w,b*h,curl*(4*b*b)*(1 if b<0 else .4)))
    f=[(j*n+i,j*n+i+1,j*n+n+i+1,j*n+n+i) for j in range(n-1) for i in range(n-1)];k.add((v,f),mat or paperm())
    if lines:strokes(k,w,h,lines,frm,upto,seed,skip=skip,th=th)
    return k.build(name)
def sealobj(r=.022):
    k=K();v,f=B.lathe(0,0,[(r*.2,0),(r,.0),(r*1.08,.003),(r*.95,.006),(r*.72,.0062),(r*.68,.0045),(r*.1,.0045)],28);v=[(x*(1+.07*math.sin(5*math.atan2(y,x))),y*(1+.06*math.sin(4*math.atan2(y,x)+1)),z) for x,y,z in v];k.add((v,f),PL('wax','#b3201a',.35));return k.build('seal',True)
def stamp():
    k=K();k.add(B.lathe(0,0,[(.019,0),(.020,.004),(.020,.014),(.010,.022),(.008,.05),(.013,.064),(.010,.078),(.002,.082)],20),brass());return k.build('stamp',True)
def sextant(s=1.):
    """brass sextant, radius 15 cm, in the x-z plane"""
    k=K();b=brass();R=.15;A=[math.radians(q) for q in np.linspace(-120,-60,14)];p=[(math.cos(a)*R,0,math.sin(a)*R) for a in A]
    for a,c in zip(p,p[1:]):k.add(B.tube(a,c,.0075,n=6),b)
    for q in(p[0],p[-1],(0,0,-R)):k.add(B.tube((0,0,0),q,.005,n=6),b)
    for a in np.linspace(-118,-62,15):a=math.radians(a);k.add(B.tube((math.cos(a)*R*.95,-.008,math.sin(a)*R*.95),(math.cos(a)*R*1.04,-.008,math.sin(a)*R*1.04),.0012,n=4),PL('tick','#2a1a10',.6))
    k.add(B.ball(0,0,0,.012,n=10,m=8),b);k.add(B.box(0,0,.0,.03,.004,.035),PL('mirr','#cfe0ee',.05,.8));k.add(B.tube((-.10,-.02,-.045),(.02,-.02,-.045),.011,.014,12),b);k.add(B.tube((0,.0,-.09),(0,.05,-.10),.010,n=10),wood());o=k.build('sextant',True);o.scale=(s,)*3;return o
def thermo(L_=.32,r=.007,frame=False):
    """a long glass thermometer standing on its bulb at the origin; column.scale.z = 0..1. returns (root, column)"""
    e=empty('thermo');g=B._M.get('tglass')
    if not g:q=Sh('tglass');l=q.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.35;f=N(q.nt,l.outputs['Facing']);q.set(Base_Color='#eef6f8',Roughness=.05,Specular_IOR_Level=.6,Alpha=(f**2.)*.6+.10);q.m.surface_render_method='BLENDED';g=q.done()
    k=K();k.add(B.lathe(0,0,[(r*.5,0),(r*1.7,r*1.2),(r*1.7,r*3.5),(r,r*5),(r,L_-r),(r*.4,L_)],20),g);t=k.build('tglass_',True);t.parent=e;t.visible_shadow=False;red=PL('tred','#d8100c',.4,emit=.9)
    k=K();k.add(B.ball(0,0,r*2.3,r*1.25,n=14,m=10),red);b=k.build('tbulb',True);b.parent=e;c=B.mesh('tcol',*B.lathe(0,0,[(r*.78,0),(r*.78,L_*.86)],12),red,True);c.location=(0,0,r*4);c.parent=e
    k=K()
    m_=21 if r<.02 else 11
    for i in range(m_):k.add(B.box(r*1.5,-r*.2,r*5+(L_*.82-r*2)*i/(m_-1),r*(.9 if i%5 else 1.5),r*.1,r*(.13 if i%5 else .20)),PL('tick2','#20140e',.6))
    if frame:k.add(B.box(0,r*1.9,r*3,r*5.4,r*.5,L_*.95),PL('plate','#fbf6ea',.7,emit=.1))
    q=k.build('tticks');q.parent=e;return e,c
def potm(R_=.17,water=True,hh=.20):
    """wide copper pot; origin at the bottom. returns (pot, water)"""
    k=K();k.add(B.lathe(0,0,[(R_*.55,0),(R_*.92,hh*.16),(R_*1.02,hh*.45),(R_*.96,hh*.78),(R_*.88,hh*.90),(R_*1.02,hh),(R_*1.04,hh*1.03),(R_*.96,hh*1.02),(R_*.84,hh*.90),(R_*.90,hh*.6)],40),PL('potc','#a8562a',.38,.75,bump=.1,scale=30));o=k.build('pot',True);w=None
    if water:
        s=Sh('boil%d'%len(bpy.data.materials));p=s.pos();x,y,z=s.xyz(p);t=s.val('t',0.);b=s.val('boil',0.);a=s.noise(s.vec(x*22/R_*.17,y*22/R_*.17,t*3.),1.,4,.6,.6);s.set(Base_Color=s.mix(a.ss(.52,.66)*b,'#3a6f80','#f2fafa'),Roughness=.08,Specular_IOR_Level=.5);s.bump(a*b,.9,.03*R_/.17);m=s.done();g=np.linspace(-1,1,40);v,f=B.lathe(0,0,[(R_*.01,hh*.80),(R_*.4,hh*.80),(R_*.90,hh*.80)],36);w=B.mesh('potw',v,f,m,True);w.parent=o
    return o,w
def bubbles(cx,cy,z,R_,n,f0,seed=1,k=26,s=.012):
    """bubbles that swell on the boiling water and burst"""
    r=random.Random(seed);m=PL('bubw','#f4fbfb',.05,emit=.15);q=B._hide(B.mesh('bubp',*B.ball(0,0,0,1,n=12,m=8),m,True))
    for i in range(k):
        o=B.link(bpy.data.objects.new('bubb',q.data));f=f0+r.uniform(0,10)*1.;key(o,1,sc=.0001)
        while f<n+4:
            a,d=r.uniform(0,TAU),R_*.78*math.sqrt(r.random());L=r.randint(4,8);z_=s*r.uniform(.6,1.5);o.location=(cx+math.cos(a)*d,cy+math.sin(a)*d,z)
            f=int(f);key(o,max(1,f),loc=o.location,sc=.0001);key(o,f+L,loc=o.location,sc=z_);key(o,f+L+1,loc=o.location,sc=.0001);f+=L+r.randint(2,6)
def flame(x,y,z,s=1.,n=60,seed=1):
    m=B._M.get('fire')
    if not m:
        q=Sh('fire');l=q.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.4;f=N(q.nt,l.outputs['Facing']);tc=q.node('ShaderNodeTexCoord');_,_,zz=q.xyz(tc.outputs['Object']);q.set(Base_Color=(0,0,0,1),Emission_Color=q.ramp(zz,(0.,'#ffb01e'),(.35,'#ff6a08'),(1.,'#b81c02')),Emission_Strength=1.7,Alpha=(1.-f.ss(.05,.75))*.9*(1.-zz.ss(.35,1.0))*zz.ss(.0,.10),Roughness=1.);q.m.surface_render_method='BLENDED';m=q.done()
    v,f=B.lathe(0,0,[(.02,0),(.10,.06),(.15,.20),(.135,.38),(.09,.58),(.05,.78),(.02,.94),(.003,1.05)],16);o=B.mesh('flame',v,f,m,True);o.visible_shadow=False;r=random.Random(seed);o.location=(x,y,z);a,b=r.uniform(0,6),r.uniform(.28,.42)
    for g in range(1,n+1,2):k=1+.22*math.sin(g*b+a)+.10*math.sin(g*b*2.3+a*2);o.scale=(s*(1.1-.2*(k-1)),s,s*k);o.rotation_euler=(.10*math.sin(g*b*.7+a),.14*math.sin(g*b*.9+a),a);o.keyframe_insert('scale',frame=g);o.keyframe_insert('rotation_euler',frame=g)
    return o
def hearth(x,y,z,n,R_=.17,s=1.,hh=.20,seed=1,boil=1):
    """three stones, sticks, fire and a pot of water. returns (top of the water, water material, pot)"""
    st=B.stones(3,4+seed,B.ground('hst',('#4a3a30','#75604e','#a08a70'),3.,.6,.03),.5);zp=z+.17*s
    for i in range(3):a=i*TAU/3+.5;q=B.link(bpy.data.objects.new('hs',st[i].data));q.location=(x+math.cos(a)*R_*.95,y+math.sin(a)*R_*.95,z+.07*s);q.scale=(.20*s,.18*s,.24*s)
    k=K()
    for i in range(7):a=i*TAU/7+.2;k.add(B.tube((x+math.cos(a)*R_*1.5,y+math.sin(a)*R_*1.5,z+.02*s),(x+math.cos(a)*R_*.1,y+math.sin(a)*R_*.1,z+.07*s),.014*s,.010*s,6),PL('stick','#4a2e1c',.9))
    k.build('sticks')
    for i in range(6):a=i*TAU/6;flame(x+math.cos(a)*R_*.55,y+math.sin(a)*R_*.55,z+.02*s,.26*s*(1+.2*(i%2)),n,i+seed*7)
    p,w=potm(R_,True,hh);p.location=(x,y,zp);m=w.data.materials[0];run(m,n,1.)
    if boil:m.node_tree.nodes['boil'].outputs[0].default_value=1.
    return zp+hh*.80,m,p
def steam(x,y,z,n,f0=1,s=.22,a=.16,k=12,rise=.7,pre=True,seed=1,wind=.0):
    r=random.Random(seed);m=B._M.get('puffst')
    if not m:q=Sh('puffst');l=q.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.5;f=N(q.nt,l.outputs['Facing']);q.set(Base_Color='#ffffff',Emission_Color='#f4f2ee',Emission_Strength=.35,Roughness=1.,Alpha=((1.-f)**3.)*a*1.6);q.m.surface_render_method='BLENDED';m=q.done()
    p=B._hide(B.mesh('puffp',*B.ball(0,0,0,1,n=16,m=10),m,True));T_=34;i=0;f=f0-(T_ if pre else 0)
    while f<n:
        o=B.link(bpy.data.objects.new('puff',p.data));o.visible_shadow=False;dx,dy=r.uniform(-.25,.25)*s,r.uniform(-.25,.25)*s
        for j in range(0,T_+1,4):u=j/T_;o.location=(x+dx+.25*s*math.sin(u*4+i)+wind*u*u,y+dy,z+rise*u);q=s*(.18+.55*u)*max(.0001,min(1,u*6)*min(1,(1-u)*2.2));o.scale=(q,q,q*1.2);o.keyframe_insert('location',frame=f+j);o.keyframe_insert('scale',frame=f+j)
        key(o,f-1,sc=.0001) if f>f0 or not pre else None;i+=1;f+=max(1,T_//k)
def bowl(R_=.085,h=.055):
    k=K();w=wood('bowlw','#7a4424');k.add(B.lathe(0,0,[(R_*.45,0),(R_*.5,h*.08),(R_*.8,h*.35),(R_,h*.85),(R_*1.02,h),(R_*.95,h),(R_*.86,h*.75),(R_*.5,h*.35),(.002,h*.30)],44),w);return k.build('bowl',True)
def mercm():
    if 'merc' in B._M:return B._M['merc']
    s=Sh('merc');s.set(Base_Color='#e6ebf2',Metallic=1.,Roughness=.03);return s.done()
def cowrie(s=1.):
    v,f=B.ball(0,0,0,.028,.019,.016,20,14);k=K();v=[(x,y*(1-.12*(x>0)),z if z>-.004 else -.004+z*.15) for x,y,z in v];k.add((v,f),PL('cow','#f3e4c4',.25));k.add(B.box(0,0,-.0082,.044,.004,.004),PL('cow2','#7a4a2c',.6));o=k.build('cowrie',True);o.scale=(s,)*3;return o
def medal(r=.045,s=1.):
    """plain gold medal: rim and a laurel wreath, the middle smooth. Nothing is engraved."""
    k=K();g=PL('gold','#f0b440',.30,.9,emit=.16);k.add(B.lathe(0,0,[(.001,-.004),(r*.97,-.004),(r,-.002),(r,.004),(r*.985,.0055),(r*.93,.0055),(r*.91,.003),(.001,.0034)],64),g)
    for sd in(-1,1):
        for i in range(9):
            a=math.radians(-78+sd*0)+sd*(.18+i*.30);x,y=math.cos(a)*r*.72,math.sin(a)*r*.72;t=a+sd*math.pi/2
            for q in(-1,1):b=t+q*.55;R=Matrix.Rotation(b,3,'Z');k.add(B.ball(x+math.cos(b)*r*.10,y+math.sin(b)*r*.10,.0040,r*.115,r*.042,.0020,10,6,R),g)
    o=k.build('medal',True);o.scale=(s,)*3;return o
def pin(c='#c8261a',h=.12,r=.018,name='pin'):
    k=K();k.add(B.ball(0,0,h,r,n=18,m=12),PL('pin'+c,c,.3,emit=.08));k.add(B.tube((0,0,0),(0,0,h),r*.10,r*.16,8),PL('pinst','#e0ddd6',.3,.9));return k.build(name,True)
def table(w=1.3,d=.7,h=.78,c='#6e4226'):
    k=K();m=wood('tb'+c,c);k.add(B.box(0,0,h-.05,w,d,.05),m);k.add(B.box(0,0,h-.14,w-.10,d-.10,.09),m)
    for x in(-1,1):
        for y in(-1,1):k.add(B.box(x*(w/2-.07),y*(d/2-.07),0,.07,.07,h-.05),m)
    o=k.build('table');b=o.modifiers.new('b','BEVEL');b.width=.008;return o
def glow(name='line',c='#ff8a08',e=1.6):
    """a line of light that runs along a sweep: keyval 'front' in metres"""
    if name in B._M:return B._M[name]
    s=Sh(name);u=s.attr('u');f=s.val('front',999.);s.set(Base_Color=(.02,.01,0,1),Emission_Color=c,Emission_Strength=e,Alpha=u.lt(f),Roughness=1.);m=s.done();m['air']=1;return m
def lineobj(a,b,r,m,name='ln',k=24):
    a,b=V(a),V(b);o=sweep(name,[tuple(a.lerp(b,t)) for t in np.linspace(0,1,k)],[r]*k,m,8);o.visible_shadow=False;return o
# =====================================================================  land
_G={}
def hz(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);r=np.hypot(x,y);side=S(np.abs(x)+14*np.sin(y*.013),16,130);z=.045*fb(x*.35,y*.35,o=4,s=9)+S(r,10,40)*.12*fb(x*.09,y*.09,o=3,s=4);z=z+side*(17*np.maximum(-.1,fb(x*.0095,y*.0095,o=5,s=5)+.30))+S(np.abs(x),150,800)*(60*(fb(x*.0022,y*.0022,o=5,s=8)+.45));return z+S(y,650,1500)*70*(fb(x*.0016,y*.0016,o=6,s=3)+.55)
h=lambda x,y:float(hz(x,y))
def P3(x,y,dz=0.):return (x,y,h(x,y)+dz)
def landm(snow=0.):
    n_='land%.1f'%snow
    if n_ in B._M:return B._M[n_]
    s=Sh(n_);p=s.pos();x,y,z=s.xyz(p);n=s.noise(p,.020,8,.62);f=s.noise(p,.8,7,.66);g=s.noise(p,14,5,.66);k=s.noise(p,70,3,.6);nz=s.xyz(s.g.outputs['Normal'])[2];c=s.ramp(n*.38+f*.34+g*.18+k*.10,(.36,EARTH[0]),(.50,EARTH[1]),(.63,EARTH[2]));st=s.noise(s.vec(x*.02,y*.02,z*.35),1.,6,.6);c=s.mix((1.-nz.ss(.80,.95))*.7,c,s.ramp(st,(.36,'#6a3420'),(.52,'#a4582f'),(.66,'#cf9158')))
    pt=((x+(f-.5)*.9+(y*.05).sin()*.0).abs()).ss(1.5,.7)*(y.abs()).ss(120.,60.);c=s.mix(pt*.45,c,'#e6bd84')
    if snow:c=s.mix((f*.55+g*.25+n*.2).ss(.60-snow*.25,.66-snow*.25),c,'#f4f6fa')
    s.set(Base_Color=c,Roughness=.95,Specular_IOR_Level=.15);s.bump(f*.5+g*.45+k*.2,.8,.05);return s.done()
def land(cx=0,cy=0,near=22,deco=1.,seed=1,snow=0.,clear=(),far=True,fine=.3):
    m=landm(snow);lv=[(cx-near,cx+near,cy-near,cy+near,fine),(-240,240,-120,420,3.),(-4200,4200,-400,2600,32.)]
    for i,(a,b,c,d,st) in enumerate(lv):
        nx,ny=int(round((b-a)/st))+1,int(round((d-c)/st))+1;X,Y=np.meshgrid(np.linspace(a,b,nx),np.linspace(c,d,ny));Z=hz(X,Y)
        if i:q=lv[i-1];g=st*1.05;ins=(X>q[0]+g)&(X<q[1]-g)&(Y>q[2]+g)&(Y<q[3]-g);Z=np.where(ins,Z-(1. if st<9 else 26.),Z)
        fastmesh('land%d'%i,np.stack([X,Y,Z],-1).reshape(-1,3),gridf(nx,ny),m)
    r=random.Random(seed);ok=lambda x,y,g=0:all(math.hypot(x-a,y-b)>c+g for a,b,c in clear)
    if deco:
        st=B.stones(6,8,B.ground('peb',('#6d4730','#a57a55','#d8b68c'),2.,.6,.03),.5);pt=[]
        for k in range(int(1500*deco)):
            q=near*1.3*math.sqrt(r.random());a=r.uniform(0,TAU);x,y=cx+math.cos(a)*q,cy+math.sin(a)*q
            if ok(x,y) and abs(x)>.75:pt.append((x,y,h(x,y)))
        B.scatter(st,pt,'pebbles',.03,.20,seed);pt=[]
        for k in range(int(26*deco)):
            x=cx+r.choice((-1,1))*r.uniform(3.5,near);y=cy+r.uniform(-4,near*1.4)
            if ok(x,y,1.):pt.append((x,y,h(x,y)+.05))
        B.scatter(st,pt,'boulders',.6,2.2,seed+5);pt=[]
        for k in range(int(330*deco)):
            q=near*1.2*math.sqrt(r.random());a=r.uniform(0,TAU);x,y=cx+math.cos(a)*q,cy+math.sin(a)*q
            if ok(x,y) and abs(x)>1.1:pt.append((x,y,h(x,y)-.02))
        B.scatter(D.drytufts(5,seed),pt,'grass',.6,1.3,seed+1)
    if far:mountains()
def mountains(seed=6,step=24.,H_=1950.):
    """far snow peaks across the whole back of the picture"""
    if 'mt' not in _G:
        nx=int(15000/step);ny=int(8200/step);X,Y=np.meshgrid(np.linspace(-7500,7500,nx),np.linspace(1700,9900,ny));wx=X+300*fb(X*.0006,Y*.0006,o=3,s=71);wy=Y+300*fb(X*.0006,Y*.0006,o=3,s=81);e=I.eroded(wx/2500+2.3,wy/2500+4.9,10,seed,.66);Z=40+H_*(e**1.35)*1.35*S(Y,1700,5200)*(.72+.28*S(np.abs(X-300),0,2600))-60*(1-S(Y,1700,2300));_G['mt']=(np.stack([X,Y,Z],-1).reshape(-1,3),gridf(nx,ny))
    v,f=_G['mt'];s=Sh('mtn');p=s.pos();x,y,z=s.xyz(p);nz=s.xyz(s.g.outputs['Normal'])[2];big=s.noise(p,.0020,8,.6);st=s.noise(s.vec(x*.25,y*.25,z*1.6),.016,9,.68,.6);fn=s.noise(p,.03,8,.66);c=s.ramp(st*.7+fn*.3,(.34,'#4a2f2c'),(.46,'#7a4e3e'),(.58,'#a87552'),(.70,'#cfa27a'));sn=(z+(big-.5)*700+(fn-.5)*380).ss(470.,640.)*(nz+(fn-.5)*.4).ss(.40,.56);c=s.mix(sn,c,'#fbfcff');s.set(Base_Color=c,Roughness=.92-sn*.3,Specular_IOR_Level=.2);s.bump(fn*.8+st,.9,9.);return fastmesh('mtn',v,f,s.done())
def day(elev=46,az=215,strength=5.2,fill=.50,cloud=.55,rot=0.,air=16000.,top='#0b3a9c',mid='#3f8fe0',low='#d4e6f0'):
    """thin high air: deep blue overhead, a few small bright clouds"""
    D.AIR.update(D=air,col='#a9c6e4',e=.92);q=D._world(fill);z=q.z;c=q.ramp(z,(0.,low),(.06,'#a9cff0'),(.22,mid),(.62,top));d=z.max(.03)+.14;u,v=q.x/d,q.y/d;n=q.noise(q.vec(u*.8+rot,v*.55,2.7),1.5,10,.58,.25);m=n.ss(.56,.66)*cloud*z.ss(.02,.12);c=q.mix(m,c,q.mix(n.ss(.60,.78),'#ffffff','#d3dcea'));D._wset(q,c,(.66,.69,.76,1));return D.sun(elev,az,strength,(1,.94,.83))
def night(strength=1.5,fill=.62,stars=1.,az=200,elev=42):
    """clear indigo night, thousands of stars, a warm glow low down"""
    D.AIR.update(D=9000.,col='#3b4a86',e=.55);q=D._world(fill);z=q.z;c=q.ramp(z,(0.,'#6a5a86'),(.10,'#3a4288'),(.35,'#182663'),(.85,'#0b1440'));nt=q.nt
    for sc,th,am in((70,.10,5.),(150,.11,2.4),(260,.12,1.2)):
        v=q.node('ShaderNodeTexVoronoi');nt.links.new(q.dir,v.inputs['Vector']);v.inputs['Scale'].default_value=sc;dd=N(nt,v.outputs['Distance']);w=q.node('ShaderNodeSeparateColor');nt.links.new(v.outputs['Color'],w.inputs[0]);k=dd.lt(th)*N(nt,w.outputs[0]).gt(.60)*(N(nt,w.outputs[1])*am+.4)*stars;cc=q.node('ShaderNodeCombineColor');[nt.links.new((k*g).k,cc.inputs[i]) for i,g in enumerate((1.,.93,.80))];c=q.mix(1.,c,cc.outputs[0],'ADD')
    D._wset(q,c,(.30,.36,.66,1));return D.sun(elev,az,strength,(.66,.78,1.),'moon',1.)
def world(n,light={},**k):day(**light);land(**k)
# =====================================================================  the town
def white(name='whitew',dirt=.5):
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();n=s.noise(p,.7,7,.6);g=s.noise(p,6,5,.6);x,y,z=s.xyz(p);st=s.noise(s.vec(x*1.8,y*1.8,z*.16),1.2,7,.64);c=s.ramp(n*.35+st*.45+g*.20,(.33,'#c9ab80'),(.46,'#ecdfc6'),(.62,'#fffaf0'));s.set(Base_Color=c,Roughness=.9,Specular_IOR_Level=.2);s.bump(n*.6+g*.5,.5,.03);return s.done()
def ochw(name='ochw',cols=('#a8652a','#cf9040','#e6b468')):return B.ground(name,cols,.8,.5,.03,streak=.3)
def maroon():return B.ground('marw',('#4a1612','#6d241c','#8c382a'),2.,.7,.03)
def roofm():return PL('roofm','#a88256',.95,bump=.6,scale=4)
def win(k,x,y,z,w,h_,cloth_=True,red=False):
    """window on a wall face that looks to -y: black flared frame, wooden bars, a pleated white strip with a coloured hem above"""
    dk,ti=PL('winblk','#1c1210',.85),wood('wtim','#5a2f1c');k.add(([(x-w/2-.16,y-.03,z-.10),(x+w/2+.16,y-.03,z-.10),(x+w/2+.08,y-.03,z+h_+.08),(x-w/2-.08,y-.03,z+h_+.08),(x-w/2-.16,y+.2,z-.10),(x+w/2+.16,y+.2,z-.10),(x+w/2+.08,y+.2,z+h_+.08),(x-w/2-.08,y+.2,z+h_+.08)],[(0,1,2,3),(1,5,6,2),(4,0,3,7),(3,2,6,7),(4,5,1,0)]),dk);k.add(B.box(x,y-.05,z,w,.05,h_),ti);k.add(B.box(x,y-.065,z+.06,w-.12,.04,h_-.12),PL('wing','#2a2626',.25));nb=max(2,int(w/.42))
    for i in range(1,nb):k.add(B.box(x-w/2+i*w/nb,y-.085,z+.04,.05,.04,h_-.08),ti)
    k.add(B.box(x,y-.085,z+h_*.58,w-.06,.04,.05),ti);k.add(B.box(x,y-.16,z+h_+.08,w+.42,.34,.08),ti)
    if cloth_:
        m=max(6,int((w+.4)/.09));v=[];f=[]
        for i in range(m+1):q=x-w/2-.18+(w+.36)*i/m;yy=y-.30-.03*(i%2);v+=[(q,yy,z+h_+.09),(q,yy,z+h_-.10),(q,yy,z+h_-.17)]
        for i in range(m):a=i*3;f+=[(a+1,a+4,a+3,a)]
        k.add((v,f),PL('val','#fbf5e6',.9));k.add((v,[(i*3+2,i*3+5,i*3+4,i*3+1) for i in range(m)]),PL('val2','#a8322a' if not red else '#c9892e',.9))
def house(w=8.,d=6.,fl=2,seed=1,hide=True,mat=0,st=2.7):
    """flat-roofed stone house with walls leaning in, a maroon band under the roof; front to -y"""
    r=random.Random(seed);k=K();wm=(white(),ochw(),white())[mat];H_=fl*st+.5;t=.94;k.add(B.box(0,0,-.8,w,d,H_+.8,t),wm);fc=lambda z:-d/2*(1-(1-t)*(z+.8)/(H_+.8));mr,ti=maroon(),wood('wtim','#5a2f1c');k.add(B.box(0,0,H_-.62,w*t+.06,d*t+.06,.46),mr);k.add(B.box(0,0,H_-.70,w*t+.16,d*t+.16,.08),white('whitep'));k.add(B.box(0,0,H_-.16,w*t+.34,d*t+.34,.12),ti);k.add(B.box(0,0,H_-.04,w*t+.16,d*t+.16,.34),wm);k.add(B.box(0,0,H_+.30,w*t+.30,d*t+.30,.10),roofm())
    dx=r.choice((-w*.28,w*.26,0));k.add(B.box(dx,fc(1)-.02,-.1,1.5,.12,2.35,.93),PL('winblk','#1c1210',.85));k.add(B.box(dx,fc(1)-.07,-.1,1.05,.10,2.05),PL('doorm','#8a3a22',.7,bump=.5,scale=9));k.add(B.box(dx,fc(1)-.22,2.25,1.8,.44,.10),ti)
    for f in range(fl):
        z=f*st+1.05;xs=np.linspace(-w*.32,w*.32,max(2,int(w/2.4)))
        for x in xs:
            if f==0 and abs(x-dx)<1.5:continue
            win(k,x,fc(z+.5),z+(.15 if f else .0),1.05 if f<fl-1 or fl==1 else 1.35,1.15 if f else .95)
    if r.random()<.7:k.add(B.box(w*.25,d*.15,H_,1.8,1.6,1.5,.95),wm);k.add(B.box(w*.25,d*.15,H_+1.5,2.1,1.9,.12),ti)
    for i in range(3):k.add(B.tube((-w*.4+.2*i,d*.3,H_+.3),(-w*.4+.2*i+.05,d*.3,H_+1.7-.2*i),.03,n=5),ti)
    o=k.build('house%d'%seed);return B._hide(o) if hide else o
def inst(o,loc,rz=0,s=1.,name='i'):
    q=B.link(bpy.data.objects.new(name,o.data));q.location=loc;q.rotation_euler=(0,0,math.radians(rz));q.scale=(s,)*3 if not isinstance(s,tuple) else s;return q
def city(x=0,y=430,z=0,s=1.,rz=0,town=130,seed=4):
    """a hill town below a great white and red palace; generic, all sizes are guesses"""
    e=empty('city');wm,rd,go,dk=white('whitec'),B.ground('redc',('#5a1a14','#7d2a1e','#9c4230'),.2,.4,.1),PL('goldr','#e0a63a',.32,.9),PL('winblk','#1c1210',.85);dk['far']=1
    # hill
    n=90;g=np.linspace(-1,1,n);X,Y=np.meshgrid(g*230,g*150);R_=np.sqrt((X/215)**2+(Y/125)**2);Z=78*(1-S(R_,.12,1.0))*(1+.12*fb(X*.02,Y*.02,o=5,s=7))+7*fb(X*.05,Y*.05,o=5,s=2)*(1-S(R_,.7,1.))-10*S(R_,.93,1.);hl=fastmesh('hill',np.stack([X,Y,Z],-1).reshape(-1,3),gridf(n,n),landm());hl.parent=e
    k=K();A=[]
    def blk(cx,cy,z0,w,d,hh,m=None,t=.90,rows=0,band=True,cols=None):
        m=m or wm;k.add(B.box(cx,cy,z0,w,d,hh,t),m)
        if band:k.add(B.box(cx,cy,z0+hh-3.4,w*(t+.012),d*(t+.012),2.6),maroon());k.add(B.box(cx,cy,z0+hh-.3,w*t+1.,d*t+1.,1.1),wm if m is not wm else roofm())
        cols=cols or max(2,int(w/6.5))
        for r_ in range(rows):
            zz=z0+hh-8.5-r_*7.
            q=(zz-z0)/hh;yy=cy-d/2*(1-(1-t)*q)
            for i in range(cols):xx=cx+(i-(cols-1)/2)*(w*(1-(1-t)*q)*.88/cols);k.add(B.box(xx,yy-.05,zz,2.1,.9,3.6,.86),dk);k.add(B.box(xx,yy-.35,zz+3.6,3.0,1.0,.5),PL('val','#fbf5e6',.9))
    blk(0,-6,34,230,64,52,rows=2);blk(-84,-2,52,66,56,46,rows=4);blk(88,-2,50,74,56,42,rows=4);blk(0,0,66,96,52,34,wm,.93,rows=2)
    blk(4,2,92,84,46,40,rd,.94,rows=4);blk(-44,2,88,22,40,30,B.ground('yelc',('#b0752a','#d49a3e','#ecc06a'),.2,.4,.1),.94,rows=2);blk(-88,8,96,30,34,14,rd,.95,rows=1);blk(96,8,90,34,34,14,rd,.95,rows=1)
    for cx,cy,w,d in((-20,4,17,13),(8,6,22,15),(34,4,15,12),(-88,8,12,10),(96,8,12,10)):
        z0=133 if abs(cx)<50 else (111 if cx<0 else 105);k.add(B.box(cx,cy,z0,w*.8,d*.8,3.),rd);q=[(-w/2-1.4,-d/2-1.4,z0+3),(w/2+1.4,-d/2-1.4,z0+3),(w/2+1.4,d/2+1.4,z0+3),(-w/2-1.4,d/2+1.4,z0+3),(-w*.28,0,z0+9),(w*.28,0,z0+9)];k.add(([(cx+a,cy+b,c) for a,b,c in q],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)]),go);k.add(B.tube((cx,cy,z0+9),(cx,cy,z0+13),.8,.1,8),go)
    for sg,x0 in((-1,-20),(1,26)):          # stairways that climb the front of the hill
        p=[(x0+sg*95,-118,4),(x0+sg*20,-96,18),(x0+sg*78,-74,34),(x0+sg*22,-52,48)]
        for a,b in zip(p,p[1:]):
            m=12
            for i in range(m):u,v_=V(a).lerp(V(b),i/m),V(a).lerp(V(b),(i+1)/m);k.add(B.box((u.x+v_.x)/2,u.y+1.5,u.z-6,abs(v_.x-u.x)+.4,7,7.5+(i%2)*.0),wm)
    o=k.build('palace');o.parent=e
    pr=[house(9,7,2,31),house(12,8,3,32),house(8,7,2,33,mat=1),house(14,8,2,34)];r=random.Random(seed)
    for i in range(town):
        a=r.uniform(-math.pi*.98,-.02)
        q=r.uniform(1.06,2.1);xx,yy=math.cos(a)*215*q,math.sin(a)*125*q
        if abs(xx)<26 and yy<-135:continue
        c=inst(pr[i%4],(xx,yy,-1),r.choice((0,0,90,-90,180))*0+r.uniform(-12,12),r.uniform(1.15,1.7));c.parent=e
    e.location=(x,y,z);e.rotation_euler.z=math.radians(rz);e.scale=(s,)*3;return e
def awning(x,y,z,w,d,c='#7a2a1e',c2='#d9a63a',sag=.18,rz=0,h0=.35,n=60,seed=1):
    """a cloth shade on poles, moving a little"""
    g=9;v=[];f=[]
    for j in range(g):
        for i in range(g*2):a,b=i/(g*2-1)-.5,j/(g-1);v.append((a*w,-b*d,-b*h0-sag*math.sin(math.pi*b)*(1-.3*math.cos(a*9))))
    f=[(j*g*2+i,j*g*2+i+1,j*g*2+g*2+i+1,j*g*2+g*2+i) for j in range(g-1) for i in range(g*2-1)];o=B.mesh('awn',v,f,PL('aw'+c,c,.9),True);o.data.materials.append(PL('aw'+c2,c2,.9));o.data.polygons.foreach_set('material_index',[1 if (q//(g*2-1))in(0,g-2) else 0 for q in range(len(f))]);so=o.modifiers.new('s','SOLIDIFY');so.thickness=.012
    for sx in(-1,1):p=B.mesh('pole',*B.tube((sx*w*.48,-d*.98,-z),(sx*w*.48,-d*.98,-h0+.03),.035,n=7),wood());p.parent=o
    o.location=(x,y,z);o.rotation_euler=(0,0,math.radians(rz));return o
def stall(x,y,rz=0,kind=0,seed=1):
    """a low bench with goods: wool, butter, copper pots, rolled cloth"""
    e=empty('stall');k=K();k.add(B.box(0,0,.0,1.7,.75,.62),wood('stw','#7a4c2c'));k.add(B.box(0,-.02,.62,1.8,.85,.05),wood('stw2','#94603a'));r=random.Random(seed);z=.67
    if kind==0:
        for i in range(9):a,b=(i%5-2)*.33,(i//5-.5)*.32;k.add(B.ball(a+r.uniform(-.04,.04),b,z+.13,.17,.16,.14,12,8),PL('wool%d'%(i%3),('#efe4cc','#d9c39a','#8a6040')[i%3],1.,bump=1.,scale=18))
    if kind==1:
        for i in range(11):c=('#7a2a1e','#c9892e','#eadfc6','#2f5a6a','#8c4a2a')[i%5];k.add(B.tube((-.72+.24*(i%7),-.32,z+.07+.13*(i//7)),(-.72+.24*(i%7),.32,z+.07+.13*(i//7)),.07,n=12),PL('roll'+c,c,.95))
    if kind==2:
        for i in range(6):a=(i-2.5)*.28;q=r.uniform(.09,.13);k.add(B.lathe(a,r.uniform(-.12,.12),[(q*.6,z),(q,z+q*.7),(q*.8,z+q*1.3),(q*.4,z+q*1.6),(q*.5,z+q*1.9),(q*.4,z+q*1.9)],18),copper() if i%2 else brass())
    if kind==3:
        for i in range(8):k.add(B.ball((i%4-1.5)*.38,(i//4-.5)*.34,z+.09,.13,.13,.10,14,8),PL('butter','#f0cf6a',.5))
    o=k.build('stall',False);o.parent=e;e.location=(x,y,0);e.rotation_euler.z=math.radians(rz);return e
def street(n,W=2.9,y0=-4,y1=44,light=None,seed=2,goods=True,end=True,awn=True):
    """a market street that runs along +y, the palace at its end; ground is flat at z=0"""
    day(**(light or dict(az=206,elev=52,fill=.62)));fastmesh('stg',np.array([(-60,-30,0),(60,-30,0),(60,120,0),(-60,120,0)],float),np.array([[0,1,2,3]]),B.ground('streetm',('#8f6238','#bd8f5c','#dcb684'),.8,.7,.05));r=random.Random(seed);pr=[house(8,6,2,41),house(9,6,3,42),house(7,6,2,43,mat=1),house(8.5,6,3,44)]
    for sd in(-1,1):
        y=y0
        i=0
        while y<y1:o=pr[(i+(sd>0)*2)%4];w=(8,9,7,8.5)[(i+(sd>0)*2)%4];inst(o,(sd*(W+3.0+r.uniform(0,.3)),y+w/2,0),-90 if sd<0 else 90);o_=0;y+=w+.05;i+=1
    if goods:
        for i in range(8):sd=(-1,1)[i%2];y=y0+4+i*3.6;stall(sd*(W-.45),y,90*sd*1.0 if 0 else (90 if sd<0 else -90),i%4,i)
    if awn:
        for i,(sd,y,c) in enumerate(((-1,6.,'#7a2a1e'),(1,10.,'#c9892e'),(-1,16.,'#eadfc6'),(1,21.,'#7a2a1e'),(-1,27.,'#c9892e'))):awning(sd*(W+.05),y,2.75,3.0,1.7,c,('#d9a63a','#7a2a1e','#a8322a')[i%3],rz=90 if sd<0 else -90,seed=i)
    st=B.stones(5,8,B.ground('peb',('#6d4730','#a57a55','#d8b68c'),2.,.6,.03),.5);B.scatter(st,[(r.uniform(-W,W),r.uniform(-4,24),0) for _ in range(240)],'pebbles',.015,.07,3)
    if end:city(12,360,2,1.,0,40);mountains()
def room(w=3.4,d=3.2,hh=2.5,mat=None,winx=.6,wz=1.05,ww=.9,wh=1.0,open_=True,side='back'):
    """a small room, open to the camera; window in the back wall (y=d/2)"""
    m=mat or B.ground('roomw',('#8a5a34','#b98450','#d9ac78'),1.,.5,.03);k=K();y=d/2;a,b=winx-ww/2,winx+ww/2;f=lambda x0,x1,z0,z1:k.add(B.box((x0+x1)/2,y+.15,z0,x1-x0,.3,z1-z0),m);f(-w/2,a,0,hh);f(b,w/2,0,hh);f(a,b,0,wz);f(a,b,wz+wh,hh)
    for s in(-1,1):k.add(B.box(s*(w/2+.15),0,0,.3,d+.6,hh),m)
    k.add(B.box(0,0,-.2,w+.6,d+.6,.2),wood('flr','#6a452c'));bm=wood('beam','#4a2a1a')
    for i in range(6):k.add(B.box(0,-d/2+i*d/5,hh-.05,w,.13,.14),bm)
    k.add(B.box(0,0,hh+.09,w+.6,d+.6,.12),wood('ceil','#7a5032'));t=wood('wtim','#5a2f1c')
    for x in(a,b):k.add(B.box(x,y-.02,wz-.06,.09,.10,wh+.12),t)
    for z in(wz-.08,wz+wh):k.add(B.box((a+b)/2,y-.02,z,ww+.2,.12,.09),t)
    return k.build('room')
def area(loc,to,size,e,c=(1,.86,.64)):
    d=bpy.data.lights.new('ar','AREA');d.shape='RECTANGLE';d.size,d.size_y=size;d.energy=e;d.color=c;o=B.link(bpy.data.objects.new('ar',d));o.location=loc;o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler()
    try:d.use_shadow=False
    except Exception:pass
    return o
# =====================================================================  maps
def mapsheet(w=1.5,d=1.05,name='map'):
    """a drawn chart: hills, rivers, a road that stops; the middle is empty. No borders, no labels. Lies flat, origin in the middle."""
    k=K();k.add(B.box(0,0,0,w,d,.006),paperm('mapp',('#d2b27a','#ead09a','#f8ecc8')));r=random.Random(5);z=.0065;br,bl=PL('mapbr','#7a4424',.9),PL('mapbl','#3f78a0',.9)
    def ln(p,m,t=.004):
        for a,b in zip(p,p[1:]):a,b=V(a),V(b);q=(b-a).normalized();s=V((-q.y,q.x,0))*t/2;k.add(([(a.x-s.x,a.y-s.y,z),(b.x-s.x,b.y-s.y,z),(b.x+s.x,b.y+s.y,z),(a.x+s.x,a.y+s.y,z)],[(0,1,2,3)]),m)
    for i in range(95):
        a=r.uniform(0,TAU);q=r.uniform(.72,1.);x,y=math.cos(a)*q*w*.47,math.sin(a)*q*d*.46
        if max(abs(x)/(w*.47),abs(y)/(d*.45))>1 or (abs(x)<w*.27 and abs(y)<d*.27):continue
        s=r.uniform(.018,.034);ln([(x-s,y-s*.6,0),(x,y+s*.7,0),(x+s,y-s*.6,0)],br,.0045);ln([(x,y+s*.7,0),(x+s*.35,y-s*.5,0)],br,.003)
    for p in([(-.72,.22,0),(-.60,.16,0),(-.50,.19,0),(-.42,.10,0)],[(.72,-.12,0),(.60,-.18,0),(.50,-.12,0),(.42,-.17,0)],[(-.35,-.52,0),(-.30,-.42,0),(-.36,-.35,0),(-.30,-.30,0)]):ln([tuple(q) for q in smooth(p,6)],bl,.009)
    for f in(.985,.96):
        a,b=w/2*f,d/2*(1-(1-f)*w/d);ln([(-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0),(-a,-b,0)],br,.004 if f>.97 else .0025)
    return k.build(name)
def svgpolys():
    if 'ind' in _G:return _G['ind']
    t=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../node_modules/@svg-maps/india/india.svg')).read();out=[]
    for d in re.findall(r'<path[^>]*?\sd="([^"]+)"',t):
        tk=re.findall(r'[mlLzZ]|-?\d*\.?\d+(?:e-?\d+)?',d);i=0;x=y=0.;c=[];cm='m';sx=sy=0.
        while i<len(tk):
            q=tk[i]
            if q in 'mlLzZ':
                cm=q;i+=1
                if q in 'zZ':
                    if len(c)>2:out.append(c)
                    c=[];x,y=sx,sy
                continue
            a,b=float(tk[i]),float(tk[i+1]);i+=2
            if cm=='L':x,y=a,b
            else:x+=a;y+=b
            if cm=='m':
                if len(c)>2:out.append(c)
                c=[];sx,sy=x,y;cm='l'
            c.append((x,y))
        if len(c)>2:out.append(c)
    _G['ind']=out;return out
MAPS=1/110.
def mpt(lon,lat):return ((27+(lon-69.5)*20.8-306)*MAPS,-((37.1-lat)*24.2+10-348)*MAPS)      # same pin rule as engine/scenes.js
def india(th=.10):
    """the project's own India outline (@svg-maps/india), one colour, no inner lines; north = +y, about 6.2 m long"""
    v=[];f=[];g=[]
    for c in svgpolys():
        p=[((x-306)*MAPS,-(y-348)*MAPS) for x,y in c];q=[p[0]]
        for a in p[1:]:
            if math.hypot(a[0]-q[-1][0],a[1]-q[-1][1])>.004:q.append(a)
        if len(q)<3:continue
        ar=abs(sum(q[i-1][0]*q[i][1]-q[i][0]*q[i-1][1] for i in range(len(q))))/2;t_=th if ar>.05 else .025
        k=len(v);m=len(q);v+=[(a,b,t_) for a,b in q]+[(a,b,0) for a,b in q]
        for t in tessellate_polygon([[V((a,b,0)) for a,b in q]]):
            A,B_,C=[q[i] for i in t];cr=(B_[0]-A[0])*(C[1]-A[1])-(B_[1]-A[1])*(C[0]-A[0]);t=t if cr>0 else t[::-1];f.append(tuple(k+i for i in t))
        for i in range(m):f.append((k+m+i,k+m+(i+1)%m,k+(i+1)%m,k+i))
    s=Sh('indm');p=s.pos();n=s.noise(p,1.1,7,.6);gg=s.noise(p,14,5,.65);s.set(Base_Color=s.ramp(n*.6+gg*.4,(.34,'#c07a30'),(.5,'#dba04c'),(.66,'#efc47c')),Roughness=.95,Specular_IOR_Level=.15);s.bump(gg,.5,.01);return B.mesh('india',v,f,s.done())
def footprint(name='foot',m=None,s=1.):
    k=K();m=m or PL('fpm','#5a3218',.95);q=lambda x,y,a,b:([(x+math.cos(t)*a,y+math.sin(t)*b,0) for t in np.linspace(0,TAU,17)[:-1]],[tuple(range(16))]);k.add(q(0,-.045,.046,.085),m);k.add(q(.004,.10,.036,.045),m);o=k.build(name);o.scale=(s,)*3;return o
# =====================================================================  the printing press
def press():
    """a hand press of wood and iron. returns (root, platen, bed z): move platen.location.z, 0 = pressed"""
    e=empty('press');k=K();w=wood('prw','#5c3620');ir=PL('iron','#3a3a3e',.45,.7)
    for x in(-.52,.52):k.add(B.box(x,.10,0,.16,.26,2.05),w)
    k.add(B.box(0,.10,1.86,1.30,.32,.24),w);k.add(B.box(0,.10,.62,1.30,.40,.16),w);k.add(B.box(0,-.10,.78,.88,1.15,.08),w);k.add(B.box(0,-.10,.86,.74,.98,.04),ir);o=k.build('pressf');b=o.modifiers.new('b','BEVEL');b.width=.012;o.parent=e
    k=K();k.add(B.box(0,.02,0,.70,.62,.09),ir);k.add(B.box(0,.06,.09,.34,.30,.07),w);k.add(B.tube((0,.10,.16),(0,.10,.80),.055,n=16),ir)
    for i in range(9):k.add(B.lathe(0,.10,[(.056,.24+i*.06),(.070,.255+i*.06),(.056,.27+i*.06)],18),ir)
    p=k.build('platen');p.parent=e;return e,p,.90
