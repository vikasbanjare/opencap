"""Puducherry 1768, Nana Muttu and the cowries: every model of the film. 1 unit = 1 m, z up. First film of the "living shadow" style (STYLE.md).
Solid = what happened; the coloured shadow = a picture sequence made by engine/chhaya/kaudi.html and multiplied into the colour of a real wall, cloth or ground (playm).
Artist's guesses: both faces and clothes (no portrait of Nana Muttu exists; the Frenchman is no likeness), the houses, the telescope's stand, the clay ball.
Colour world: lime white and deep sea blue, red earth; turmeric and vermilion only on Muttu and in the shadow."""
import sys,os,math,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,dholavira as D,nainsingh as M,canebridge as C,pamban as Q,people as H
from lib import V
from mathutils import Matrix,Quaternion
from people import Part,CLOTH,rgb,mix,ss
from dholavira import K,Sh,N,keyval,fastmesh,gridf,fb,sweep,smooth,TAU,key,act,lean,local,kneel,Rx,Ry,Rz,S01
from nainsingh import man,walk,give,put,chest,fist,grip,palm,expr,person,empty
PL=B.plain;HERE=os.path.dirname(os.path.abspath(__file__));ART=os.environ.get('ART') or os.path.join(HERE,'chhaya_art')
S=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
# the same numbers as SIZE in kaudi.html: metres wide, metres high
PLAY=dict(s01=(5,6),s02=(5,6),s03=(5,6),s04=(3.4,4),s05=(7,2.3),s06=(6,5),s08=(10,4),s11=(1.9,1.5),s12=(5,5),s13=(5,5),s14=(3,3),s15=(5,5),s16=(5,5),s17=(4.4,3.9),s18=(4.4,3.9),s19=(5,9),s20=(5,6),s22=(5,5),s23=(4,4),s24=(5.4,5.4),s25=(7,4),s27=(3.6,1.5),s28=(5,4.4),s29=(14,4),s31=(4.4,3.9),s32=(5,6))
# =====================================================================  people
def tricorne():
    n=72;ph=np.arange(n)*TAU/n;c=np.abs(np.cos(1.5*ph))**1.5;pr=[];cc=[];hc,gd=rgb('#1c1d2c'),rgb('#d3a640')
    def ring(r,z,col):pr.append(np.stack([np.sin(ph)*r,.016-np.cos(ph)*r*1.10,z+.055*np.cos(ph)*r*-1],1));cc.append(np.tile(col,(n,1)))
    o=np.ones(n)
    for q,col in((.0,hc),(.5,hc),(.93,hc),(1.,gd),(1.02,gd)):ring(.104+q*(.014+.082*c),1.668+q*(.092*(1-c)+.018*c)+.006*q*q*c,col)
    for q,col in((1.0,gd),(.93,hc),(.5,hc),(.06,hc)):ring(.112+q*(.014+.082*c)*.97,1.676+q*(.092*(1-c)+.018*c),col)
    for r,z in((.110,1.690),(.108,1.722),(.098,1.752),(.070,1.776),(.035,1.786),(.001,1.789)):ring(r*o,z*o,hc)
    return np.concatenate(pr),gridf(n,len(pr),True),np.concatenate(cc)
def dress_fr(kind,s,L,body,ops,lod):
    """a gentleman's suit of the 1760s: long blue coat with gold edges and big cuffs, pale yellow waistcoat, breeches, white stockings, buckled shoes, neck cloth, queue, three-cornered hat"""
    out,hide=M.dress_t(kind,s,{**L,'outfit':'coat'},body,ops,lod);p,c=out[0],out[1];st=rgb('#efe7d6');z=p.v[:,2];p.c=mix(p.c,st,(z<.49)*1.);p.c=mix(p.c,rgb('#d3a640'),((z>.478)&(z<.497))*1.);gd=rgb('#d3a640');wc=rgb('#eccb7c')
    x,y,z=c.v[:,0],c.v[:,1],c.v[:,2];fr=(y<-.02);op=.030+.045*ss(1.25-z,0,.5);col=np.tile(rgb(L['robe']),(len(c.v),1))*(1+.06*np.sin(z*240)*np.sin(x*260))[:,None];col=mix(col,gd,(fr&(np.abs(x)<op+.013))*1.);col=mix(col,wc,(fr&(np.abs(x)<op)&(z<1.40))*1.);col=mix(col,gd,(z<.733)*1.)
    w=np.hypot(np.abs(x)-s.wr.x,z-s.wr.z);cf=(np.abs(x)>.25);f=(s.wr-s.el).normalized();d=(np.abs(x)-s.wr.x)*f.x+(y-s.wr.y)*f.y+(z-s.wr.z)*f.z;col=mix(col,wc,(cf&(d>-.085))*1.);col=mix(col,gd,(cf&(np.abs(d+.085)<.007))*1.);col=mix(col,st,(cf&(d>-.010))*1.);c.c=col.astype(np.float32)
    c.v=(c.v+np.stack([np.sign(x)*.012,0*y,0*z],1)*(cf&(d>-.09)&(d<-.01))[:,None]*0).astype(np.float32);q=((1-ss(z,.90,1.0))*(np.abs(x)<.24))[:,None];c.W=(c.W*(1-q)+H.skirtW(s,c.v)*q).astype(np.float32)
    F=c.v[fr&(np.abs(x)<.12)]
    for i,zz in enumerate(np.linspace(.80,1.30,9)):
        xx=.030+.045*float(ss(np.array(1.25-zz),0,.5))+.022;j=np.argmin(np.hypot(F[:,0]-xx,F[:,2]-zz)+0*F[:,1]);P=F[j];v,f_=H.sph((xx,P[1]-.002,zz),(.0095,.006,.0095),10,8);h=float(ss(np.array(zz),.90,1.0));W=s.weights(np.array([[xx,P[1],zz]],np.float32),it=1) if zz>.95 else H.skirtW(s,np.array([[xx,P[1],zz]],np.float32));out.append(Part(v,f_,H.GOLD,(1,1,1),np.repeat(W,len(v),0)))
    for k_,(dx,r) in enumerate(((0,.030),(-.016,.022),(.016,.022))):v,f_=H.sph((dx*1.2,-.072-.004*k_,1.392-.022*(k_>0)),(r,.016,.034),14,10);v[:,1]+=.004*np.sin(v[:,0]*300);out.append(Part(v,f_,CLOTH,st,s.one(len(v),'chest')))
    v,f_,cc=tricorne();out.append(Part(v,f_,CLOTH,cc.astype(np.float32),s.one(len(v),'head')))
    for dy in(0,):v,f_=H.sph((0,.134,1.522),(.030,.017,.016),14,10);out.append(Part(v,f_,CLOTH,rgb('#15151c'),s.one(len(v),{'head':.5,'chest':.5})))
    return out,hide
def dress_sit(kind,s,L,body,ops,lod):
    """for sitting on the ground: the wrapped cloth is a separate shape (lap), made for the crossed legs"""
    out,hide=_d0(kind,s,L,body,ops,lod);return [out[1]]+out[5:],hide[1:]
if not hasattr(H,'dress_kd'):
    _d0=H.dress;H.dress=lambda kind,s,L,body,ops,lod:dress_fr(kind,s,L,body,ops,lod) if L.get('outfit')=='fr' else dress_sit(kind,s,L,body,ops,lod) if L.get('onfloor') else _d0(kind,s,L,body,ops,lod);H.dress_kd=1
VERM,TURM,INDI='#c22a1a','#e3a317','#23428f'
_m=dict(turban=VERM,turban_size=.97,sash=INDI,dhoti='#f4ead6',border=INDI,shawl=TURM,moustache='big',beard=None,stubble=.10,skin='#8d5636',hair='#15100d',belly=0.,build=1.0)
M.LOOKS.update(muttu=('villager_man',dict(_m,face=14,height=.98)),muttus=('villager_man',dict(_m,face=14,height=.98,onfloor=3,open=.94)),gentil=('visitor_man',dict(M.LOOKS['sahib'][1],outfit='fr',kd=8,robe='#1f4a8c',trim='#d3a640',shirt='#efe7d6',pants='#1f4a8c',boot='#221d22',cap=None,beard=None,moustache=None,stubble=.02,face=9,skin='#cf9168',hair='#cfc4b4',browc='#8a7460',beardc='#8a7460',braid=1,height=1.03,build=1.0)),
 t1=('villager_man',dict(_m,turban='#1f6e5a',shawl='#b8d0d8',sash='#7a2a5a',border='#7a2a5a',face=3,height=.97)),t2=('villager_man',dict(_m,turban='#f0e6d0',shawl='#2f6f9a',sash=VERM,border=VERM,face=6,height=1.0,belly=.5)))
M.SEED.update(muttu=3,muttus=3,gentil=9,t1=4,t2=5)
def crossleg(p,lean_=6,z=.125,back=.0,sway=0.):
    """on the ground, legs crossed"""
    p.loc=V((sway,.06+back,z));p.set('hips',Rx(lean_*.3-4));p.set('spine',Rx(lean_*.4+4));p.set('chest',Rx(lean_*.3))
    for S_,x in H.SD:
        h=p.g('thigh'+S_)[1];l=(p.J['shin'+S_]-p.J['thigh'+S_]).length;sh=(p.J['foot'+S_]-p.J['shin'+S_]).length;kz=.118;kx=x*.335;dz=h.z-kz;K_=V((kx,h.y-math.sqrt(max(.002,l*l-dz*dz-(kx-h.x)**2)),kz));A=V((-x*.075,h.y-.262-(.055 if x>0 else 0),.060+(.03 if x>0 else 0)));d=(A-K_);A=K_+d.normalized()*min(d.length,sh*.995);p.leg(S_,A,None,(K_-(h+A)*.5).normalized());t=V((-x*.75,-.45,-.16)).normalized()
        p.setg('foot'+S_,(t.to_track_quat('-Y','Z')@Ry(-x*58)))
def lap(P,lean_=6,z=.125,back=0.):
    """the white wrapped cloth over crossed legs, with its blue border: one still shape in the person's space"""
    p=H.Pose(P);crossleg(p,lean_,z,back);g=lambda b:p.g(b)[1];c=g('hips');T=H.A3;o=[H.ell((0,c.y+.01,z+.02),(.168,.135,.155),k=.05)]
    for S_,x in H.SD:h,k_,a=g('thigh'+S_),g('shin'+S_),g('foot'+S_);a=k_.lerp(a,.86);o+=[H.cap(tuple(h),tuple(k_),.112,.084,k=.07),H.cap(tuple(k_),tuple(a),.080,.064,k=.06)]
    o.append(H.ell((0,c.y-.17,z-.02),(.20,.13,.075),k=.07));lo,hi=H.A3(-.52,-.50,-.005),H.A3(.52,.32,.36);an=lambda X,Y:np.arctan2(X,-(Y-c.y-.06));R_=lambda X,Y:np.hypot(X,Y-c.y-.06)
    o+=[H.Op('d',lambda X,Y,Z:-.0052*np.sin(an(X,Y)*26+5*R_(X,Y)+1.2*np.sin(Z*20))*ss(R_(X,Y),.10,.26)-.0035*np.sin(R_(X,Y)*52+np.sin(an(X,Y)*5)*2.)*ss(Z,.05,.12),lo,hi),H.Op('i',lambda X,Y,Z:np.maximum(np.maximum(.002-Z,Z-.262),np.minimum(Z-.172,.172-np.hypot(X,(Y-c.y)*1.18))),lo,hi,.006)]
    v,f=H.cloth(o,lo,hi,.0062,0);e=v[:,2]-.030-.012*np.sin(v[:,0]*9);q_=lambda d,w:np.clip((w-np.abs(d))/.005+.5,0,1);b=q_(e,.013)*(v[:,1]<c.y+.02);cc=mix(np.tile(rgb('#f4ead6'),(len(v),1)),rgb(INDI),b*1.);q=fastmesh('lap',v,f,H._mat(CLOTH),True);a=q.data.attributes.new('Col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate([cc,np.ones((len(cc),1))],1).astype(np.float32).ravel());a=q.data.attributes.new('rest','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',v.astype(np.float32).ravel());q.scale=(P.h,)*3;return give(P,q)
def stool(p,z,lean_=5,back=0.):
    """on a seat z metres high (person space), feet on the ground"""
    p.loc=V((0,.16+back,z+.105));p.set('hips',Rx(lean_*.3));p.set('spine',Rx(lean_*.4));p.set('chest',Rx(lean_*.3))
    for S_,x in H.SD:a=p.J['foot'+S_];p.leg(S_,V((x*.13,-.28-.07*(x>0),a.z)),Rz(9*x),V((x*.20,-1,.25)))
def pinch(p,S_,t,thumb=(0,-.3,1),fing=(0,-.55,-.85),c=.46,pole=None,it=4):
    """thumb and first finger meet at t (person space)"""
    x=1 if S_=='L' else -1;t=V(t);Q_=p.handq(S_,V((thumb[0]*x,thumb[1],thumb[2])),V((fing[0]*x,fing[1],fing[2])));s0,c0=p.q.get('spine',H.ID).copy(),p.q.get('chest',H.ID).copy()
    def go(a):
        """upper body leans a degrees further; returns how far the fingertips miss"""
        p.q['spine']=s0@Rx(a*.65);p.q['chest']=c0@Rx(a*.35);g=t.copy()
        for q in range(it):
            p.arm(S_,g,Q_,V(pole or (x*.8,.5,-.3)));p.curl(S_,c+.16,idx=c,thumb=.74);T=tip(p,S_)
            if q<it-1:g+=t-T
        return (t-T).length
    if go(0.)>.004:
        a,b=0.,46.
        for _ in range(9):
            m=(a+b)/2
            if go(m)>.004:a=m
            else:b=m
        go(b)
    return Q_
def press(p,S_,t,fing=(0,-1,-.05),curl=.06):
    """flat hand on the ground: fingertips touch the floor when t has z = .005 (person space, target = the hollow of the hand). The upper body leans as far as needed"""
    x=1 if S_=='L' else -1;t=V(t);s0,c0=p.q.get('spine',H.ID).copy(),p.q.get('chest',H.ID).copy();Q_=p.handq(S_,V((-x,0,0)),V(fing));w=p.gripwr(S_,t,Q_)
    def go(a):p.q['spine']=s0@Rx(a*.65);p.q['chest']=c0@Rx(a*.35);p.arm(S_,w,Q_,V((x*.75,.15,.75)));p.curl(S_,curl,thumb=.1,spread=3);return (p.g('hand'+S_)[1]-w).length
    a,b=0.,50.
    if go(0.)>.003:
        for _ in range(10):
            m=(a+b)/2
            if go(m)>.003:a=m
            else:b=m
        go(b)
def grips(p,S_):
    """the two finger pads of a pinch: first finger, thumb (person space)"""
    x=1 if S_=='L' else -1;m=lambda v:V((v[0]*x,v[1],v[2]));a,b=p.g('ind2'+S_),p.g('thu2'+S_);return a[1]+a[0]@(m(p.s.fg['ind'][3]-p.s.fg['ind'][2])*.85),b[1]+b[0]@(m(p.s.fg['thu'][3]-p.s.fg['thu'][2])*.85)
def fine(P,l=1):
    """smoother skin for shots with the hand near the lens"""
    m=P.body.modifiers.new('sub','SUBSURF');m.levels=m.render_levels=l
def tip(p,S_):
    """where thumb and first finger meet"""
    a=p.g('ind2'+S_);b=p.g('thu2'+S_);x=1 if S_=='L' else -1;m=lambda v:V((v[0]*x,v[1],v[2]));e=a[1]+a[0]@(m(p.s.fg['ind'][3]-p.s.fg['ind'][2]))*.85;f=b[1]+b[0]@(m(p.s.fg['thu'][3]-p.s.fg['thu'][2]))*.85;return e.lerp(f,.5)
def nobody(P):P.body.hide_render=True
# =====================================================================  the shadow: a play multiplied into a real surface
def _img(play):
    f=os.path.join(ART,play,'0001.png');fs=sorted(os.listdir(os.path.dirname(f))) if os.path.isdir(os.path.dirname(f)) else []
    assert fs,'no pictures for '+play+': run studio3d/kaudi_art.sh first';im=bpy.data.images.load(os.path.join(ART,play,fs[0]));im.filepath=f;im.source='SEQUENCE';return im
def playm(name,cols,play=None,n=1,o=(0,0,0),ax=(1,0,0),ay=(0,0,1),uv=False,sc=.9,bump=.45,dist=.02,soft=.0016,amt=.98,rough=.9,stain=0.,emit=0.,size=None,wv=0.):
    """surface colour (3 tones) times the play. o = world point of the play's lower left corner, ax and ay = directions of its width and height (metres). uv: use attributes pu,pv (0..1) instead"""
    s=Sh(name);p=s.pos();a=s.noise(p,sc,8,.62);b=s.noise(p,sc*9,5,.6);x,y,z=s.xyz(p);c=s.ramp(a*.66+b*.34,(.34,cols[0]),(.5,cols[1]),(.66,cols[2]))
    if stain:st=s.noise(s.vec(x*1.3,y*1.3,z*.22),1.1,7,.62);c=s.mix(((z+(a-.5)*.6).ss(.55,.0)*.55+st.ss(.56,.74)*.30)*stain,c,'#b08a62')
    if wv:w=((x*wv).sin()*(z*wv).sin());c=s.mix(w*.10+.05,c,'#8a7a66')
    if play:
        W,H_=size or PLAY[play];im=_img(play)
        if uv:u,v=s.attr('pu'),s.attr('pv')
        else:
            dx,dy,dz=x-o[0],y-o[1],z-o[2];u=(dx*ax[0]+dy*ax[1]+dz*ax[2])*(1/W);v=(dx*ay[0]+dy*ay[1]+dz*ay[2])*(1/H_)
        r=soft;col=None
        for i,(a_,b_) in enumerate(((r,r*.5),(-r,r*.5),(0,-r*.9))):
            t=s.node('ShaderNodeTexImage');t.image=im;t.extension='CLIP';t.interpolation='Cubic';t.image_user.frame_duration=n+1;t.image_user.frame_start=1;t.image_user.use_auto_refresh=True;s.nt.links.new(s.vec(u+a_,v+b_,0.),t.inputs[0]);q=s.mix(N(s.nt,t.outputs['Alpha']),'#ffffff',t.outputs['Color']);col=q if col is None else s.mix(1/(i+1),col,q)
        hs=s.node('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=1.16;s.nt.links.new(col,hs.inputs['Color']);ga=s.node('ShaderNodeGamma');ga.inputs[1].default_value=1.22;s.nt.links.new(hs.outputs[0],ga.inputs[0]);col=ga.outputs[0]          # strong as dyed leather, against a bright wall
        c=s.mix(amt,c,col,'MULTIPLY')
    s.set(Base_Color=c,Roughness=rough,Specular_IOR_Level=.2)
    if emit:s.set(Emission_Color=c,Emission_Strength=emit)
    s.bump(a*.5+b*.5,bump,dist);return s.done()
LIME=('#e2d6c0','#f4ecdd','#fffaf0');ROSE=('#e3bfa6','#f3d8c4','#fdebdc');LEMON=('#e8cf96','#f6e3b4','#fff1cf');MILK=('#cfdde2','#e6eff1','#f8fcfc');COTTON=('#ece5d6','#f8f3e8','#fffdf6');SANDW=('#d9c29a','#eddcb8','#fbf0d6');RED=('#8a4f38','#b87a5c','#d9a684')
def rel(x,z,k=1.,s=3):return k*(.060*fb(x*.45,z*.45,o=3,s=s)+.014*fb(x*2.1,z*2.1,o=3,s=s+4))
def wall(play,n,x0=-6.,x1=6.,hh=5.,ox=-2.5,oz=0.,y=0.,cols=LIME,holes=(),name='wall',st=.06,cop='#b9532f',k=1.,stain=1.,base=None,floor=None,**kw):
    """a big old lime wall that looks to -y. ox, oz = lower left corner of the play. holes=[(x0,x1,z0,z1)]. floor=1: the play runs on over the ground in front of the wall"""
    nx,nz=int((x1-x0)/st)+1,int(hh/st)+1;X,Z=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(-.05,hh,nz));f=gridf(nx,nz);cx=X.ravel()[f].mean(1);cz=Z.ravel()[f].mean(1);ok=np.ones(len(f),bool)
    for a,b_,c,d in holes:ok&=~((cx>a)&(cx<b_)&(cz>c)&(cz<d))
    ay=(0,1,1) if floor else (0,0,1);m=playm(name+'m',cols,play,n,(ox,y,oz),(1,0,0),ay,stain=stain,**kw);o=fastmesh(name,np.stack([X,y-np.abs(rel(X,Z,k)),Z],-1).reshape(-1,3),f[ok],m,True);q=K();b=PL('lime0',cols[1],.9,bump=.3,scale=6)
    q.add(B.box((x0+x1)/2,y+.22,0,x1-x0,.05,hh),b) if not holes else None
    if cop:
        t=B.ground('tilec',('#7a3320','#b5532f','#d98a5c'),2.5,.5,.02);q.add(B.box((x0+x1)/2,y+.10,hh-.02,x1-x0+.1,.46,.07),b)
        for i in range(int((x1-x0)/.17)):q.add(B.tube((x0+.09+i*.17,y-.20,hh+.065),(x0+.09+i*.17,y+.42,hh+.15),.085,.085,8),t)
    for a,b_,c,d in holes:
        for w in(a,b_):q.add(B.box(w,y+.12,c,.05,.34,d-c),b)
        q.add(B.box((a+b_)/2,y+.12,d-.01,b_-a,.34,.05),b);tm=M.wood('teak','#4a2a18')
        for w in(a+.05,b_-.05):q.add(B.box(w,y+.02,c,.10,.12,d-c),tm)
        q.add(B.box((a+b_)/2,y+.02,d-.10,b_-a,.12,.11),tm)
    q.build(name+'x');return o
def ground(cols=RED,x0=-14.,x1=14.,y0=-14.,y1=6.,play=None,n=1,o=(0,0,0),st=.10,rough=1.,name='earth',peb=160,hf=None,seed=3,**kw):
    """swept earth with faint broom lines"""
    nx,ny=int((x1-x0)/st)+1,int((y1-y0)/st)+1;X,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny));q=S(np.hypot(X,Y+2.4),2.6,6.);Z=rough*(.030*q*fb(X*.5,Y*.5,o=3,s=seed)+(.0016+.0044*q)*(fb(X*3,Y*3,o=3,s=seed+5)-.6*(1-q))+.0022*q*np.sin((X*1.2+Y*.5+.3*np.sin(Y*1.3))*34))          # flat where things are laid down
    if hf:Z=Z+hf(X,Y)
    m=playm(name,cols,play,n,o,(1,0,0),(0,1,0),sc=2.6,bump=.6,dist=.012,rough=.95,**kw);fastmesh(name+'g',np.stack([X,Y,Z],-1).reshape(-1,3),gridf(nx,ny),m,True)
    if peb:r=random.Random(seed);B.scatter(B.stones(5,4,B.ground('peb',('#8a5a44','#b98a6a','#e0c0a0'),2.,.5,.03),.5),[(r.uniform(x0*.5,x1*.5),r.uniform(y0*.6,-.1),.0) for _ in range(peb)],'peb',.010,.045,seed)
# =====================================================================  cowries
def _cowrie(nu=64,nv=88,s=.011,seed=0,knob=1.):
    """money cowrie: egg outline with low knobs at the sides, round back, flat white underside with a narrow slit and its teeth. half length s. long axis x, underside at z=0"""
    u=np.linspace(0,1,nv);a=np.arange(nu)*TAU/nu;U,A=np.meshgrid(u,a,indexing='ij');t=1-2*U;e=np.sqrt(np.clip(1-np.abs(t)**2.5,0,1));x=t*s;wid=s*.74*(1+.13*t)*e*(1+knob*(.05*np.cos(t*9)+.03*np.sin(t*17+1))*np.abs(np.cos(A))**3);ca,sa=np.cos(A),np.sin(A);y=wid*np.sign(ca)*np.abs(ca)**.86;top=s*.62*e**.9*(1+.10*t);bot=s*.20*e**.7;z=np.where(sa>0,np.abs(sa)**.9*top,-np.abs(sa)**.62*bot)
    un=sa<-.10;d=np.abs(y-.06*s*np.sin(t*2));sl=np.exp(-(d/(s*.065))**2)*un*(np.abs(t)<.93);te=np.exp(-((d-s*.17)/(s*.105))**2)*un*(np.cos(t*s/(s*.056)*1.)*.5+.5)*(np.abs(t)<.86);gr=np.exp(-((d-s*.17)/(s*.105))**2)*un*(.5-np.cos(t/.056)*.5)*(np.abs(t)<.86);z=z+sl*s*.26+te*-s*.028+gr*s*.035
    k=np.clip(sl*1.3+gr*.38,0,1);b=np.clip(sa,0,1)*e;return np.stack([x,y,z+s*.20],-1).reshape(-1,3),gridf(nu,nv,True),k.ravel(),b.ravel(),t.ravel()
def cowm():
    if 'cowm' in B._M:return B._M['cowm']
    s=Sh('cowm');k,b,t=s.attr('slit'),s.attr('back'),s.attr('lt');i=s.node('ShaderNodeObjectInfo');r=N(s.nt,i.outputs['Random']);tc=s.node('ShaderNodeTexCoord');n=s.noise(tc.outputs['Object'],170.,4,.55);c=s.mix(b.ss(.35,.9),'#fbf3e4',s.ramp(r*.7+n*.3,(.15,'#f0dca4'),(.5,'#f6e7bd'),(.85,'#e9cf8f')));bn=((t*7.5+n*1.6).sin()).ss(.55,.95)*b.ss(.55,.95);c=s.mix(bn*.35,c,'#8fa0a8');c=s.mix(k,c,'#4a2414');s.set(Base_Color=c,Roughness=.17,Specular_IOR_Level=.62,Coat_Weight=.55,Coat_Roughness=.06,Subsurface_Weight=.10);s.b.inputs['Subsurface Radius'].default_value=(.006,.004,.003);return s.done()
_CW={}
def cowrie(hi=True,seed=0,name='cowrie'):
    k=(hi,seed%3)
    if k not in _CW or _CW[k].name not in bpy.data.meshes:v,f,a,b,t=_cowrie(*((72,96) if hi else (20,16)),s=(.0112,.0105,.0118)[seed%3],knob=(1.,.6,1.3)[seed%3]);o=fastmesh('cwp',v,f,cowm(),True,dict(slit=a,back=b,lt=t));_CW[k]=o.data;o.name=name;return o
    return B.link(bpy.data.objects.new(name,_CW[k]))
def fresh():_CW.clear();M._G.clear()
def lay(o,x,y,z=0.,rz=0.,up=False,s=1.,tilt=0.):
    """up: it lies on its round back and shows the slit"""
    o.location=(x,y,z+(.0082*s if up else 0));o.rotation_mode='XYZ';o.rotation_euler=(math.pi+tilt if up else tilt,0,rz);o.scale=(s,)*3;return o
def heap(k,x,y,z=0.,s=1.,seed=1,hi=True,r=None):
    """k shells lying loosely side by side so that they can be counted. returns objects"""
    R=random.Random(seed*13+k);P=[(0,0)] if k==1 else [(math.cos(a)*.030*s,math.sin(a)*.030*s) for a in(i*TAU/(k-1)+.3*seed for i in range(k-1))]+[(0,0)] if k<8 else [(math.cos(i*TAU/8+.2*seed)*.033*s,math.sin(i*TAU/8+.2*seed)*.033*s) for i in range(8)]+[(0,0)]
    return [lay(cowrie(hi,i+seed),x+a+R.uniform(-.002,.002)*s,y+b+R.uniform(-.002,.002)*s,z,R.uniform(0,TAU),R.random()<.45,s) for i,(a,b) in enumerate(P)]
def seed_(x,y,z=0.,s=1.):
    """tamarind seed: flat, squarish, dark brown, shining"""
    v,f=B.ball(0,0,0,.0075*s,.0062*s,.0032*s,24,16);v=[(a*(1+.18*abs(b)/(.0062*s)*.5),b,c) for a,b,c in v];o=B.mesh('tseed',v,f,PL('tams','#3d1a10',.16),True);o.location=(x,y,z+.0032*s);o.rotation_euler.z=.5;return o
def clothm(name,c,c2=None,wv=900.):
    if name in B._M:return B._M[name]
    s=Sh(name);tc=s.node('ShaderNodeTexCoord');x,y,z=s.xyz(tc.outputs['Object']);w=((x*wv).sin()*((y+z)*wv).sin());n=s.noise(tc.outputs['Object'],22.,5,.6);cc=s.mix((w*.5+.5)*.25+n*.25,c,'#1a0d10')
    if c2:cc=s.mix(((z*1.).ss(.082,.084))*(1-(z*1.).ss(.096,.098)),cc,c2)
    s.set(Base_Color=cc,Roughness=.92,Specular_IOR_Level=.15);s.bump(n*.7+w*.15,.5,.004);return s.done()
def bag(R=.085,hh=.15,open_=0.,name='bag'):
    """small cotton bag, plum with a turmeric stripe, pulled together by a string. open_ 0..1"""
    n,m=72,40;t=np.linspace(0,1,m);a=np.arange(n)*TAU/n;nk=.30+.55*open_;rr=np.interp(t,[0,.05,.30,.55,.74,.82,.92,1.],[.02,.62,1.,.92,.55,nk*.8,nk,nk*1.35])*R;zz=np.interp(t,[0,.05,.30,.55,.74,.82,.92,1.],[.0,.004,.055,.105,.137,.148,.165,.185])*hh/.15;fo=S(t,.45,.8)[:,None]*(.16*np.cos(a*11)+.07*np.cos(a*17+1))[None]+.03*np.sin(a*3+t[:,None]*6);r_=rr[:,None]*(1+fo);v=np.stack([np.cos(a)*r_,np.sin(a)*r_,np.broadcast_to(zz[:,None],r_.shape)],-1).reshape(-1,3);o=fastmesh(name,v,gridf(n,m,True),clothm('bagc','#6d2350','#e3a317'),True);md=o.modifiers.new('s','SOLIDIFY');md.thickness=.0025
    k=sweep('str',[(math.cos(q)*R*(.30*.8+.44*open_)*1.12,math.sin(q)*R*(.30*.8+.44*open_)*1.12,.148*hh/.15+.002*math.sin(q*3)) for q in np.linspace(0,TAU*1.95,70)],.0022,PL('strm','#efe2c4',.9),6);k.parent=o;return o
def leafbookm(name='olam'):
    if name in B._M:return B._M[name]
    s=Sh(name);tc=s.node('ShaderNodeTexCoord');x,y,z=s.xyz(tc.outputs['Object']);f=s.noise(s.vec(x*6,y*160,z*50),1.,6,.6);n=s.noise(tc.outputs['Object'],14.,5,.6);c=s.ramp(f*.55+n*.45,(.34,'#b98a44'),(.5,'#dcb472'),(.66,'#f0d6a0'));ln=((y*260.).sin()).ss(.45,.8)*((x*240.+(y*90.).sin()*3.).sin()*((x*97.).sin())).ss(-.2,.3)*(1-(x.abs()).ss(.098,.102))*(1-(y.abs()).ss(.011,.013));hole=1-((x.abs()-.062).abs()*1.+y.abs()).ss(.003,.005);c=s.mix(ln*.62,c,'#4a2b12');c=s.mix(hole,c,'#3a200e');s.set(Base_Color=c,Roughness=.55,Specular_IOR_Level=.35);s.bump(f,.3,.001);return s.done()
def leafbook(k=14,name='olai',fan=None):
    """palm-leaf booklet: k long narrow leaves, 22 by 3.2 cm, written with a needle (wavy scratches only), thin boards, string. returns (holder, leaves, string). origin in the middle of the underside"""
    R=empty(name);r=random.Random(3);L_=[];bd=M.wood('bdw','#6a3b1e')
    for i in range(k+2):
        w,d,t=(.226,.034,.004) if i in(0,k+1) else (.220+r.uniform(-.002,.002),.0315,.00095);n=18;X=np.linspace(-w/2,w/2,n);z=.0012*np.sin(X*22+i)*(0 if i in(0,k+1) else 1);c4=[(-d/2,0),(d/2,0),(d/2,t),(-d/2,t)];v=np.array([(x,y,zz+h_) for x,zz in zip(X,z) for y,h_ in c4]);f=np.concatenate([gridf(4,n,True),[[0,1,2,3],[4*n-1,4*n-2,4*n-3,4*n-4]]]);o=fastmesh('leaf',v,f,bd if i in(0,k+1) else leafbookm(),False);o.parent=R;o.location=(r.uniform(-.002,.002),r.uniform(-.0008,.0008),.0045+.00115*(i-1) if 0<i<k+1 else (0 if i==0 else .0045+.00115*k));L_.append(o)
    hh=.0045+.00115*k+.004;P=[]
    for j in range(5):
        for q in np.linspace(0,TAU,14)[:-1]:P.append(((j-2)*.0042+.0042*q/TAU,math.copysign(min(.0185,abs(math.cos(q))*.026),math.cos(q)),hh/2+math.copysign(min(hh/2+.0022,abs(math.sin(q))*hh),math.sin(q))))
    st=sweep('ost',smooth(P,3),.0013,PL('strm2','#c2371f',.85),6);st.parent=R;return R,L_,st
# =====================================================================  the telescope
def brassm():
    if 'brs' in B._M:return B._M['brs']
    s=Sh('brs');p=s.node('ShaderNodeTexCoord').outputs['Object'];n=s.noise(p,9.,5,.6);e=s.noise(p,60.,3,.6);c=s.ramp(n*.7+e*.3,(.34,'#a8742a'),(.5,'#cf9a3e'),(.66,'#e6bb62'));s.set(Base_Color=c,Metallic=1.,Roughness=n*.18+.16);return s.done()
def telescope(L_=1.15,out=1.,stand=True,z=1.12):
    """brass refractor of the 1760s: main tube, two draw tubes, on a brass fork and a turned wooden pillar with three feet. returns (stand, tube holder). The tube points to -y of its holder's +x... along +x, eyepiece at -x"""
    k=K();b=brassm();lt=PL('scl','#4a1f16',.5,bump=.5,scale=70);R=L_*.045
    def tb(x0,x1,r,m):k.add(B.tube((x0,0,0),(x1,0,0),r,r,32),m)
    a=L_*.58;tb(-.02,a,R*.90,lt);tb(a-.16,a+.02,R*1.10,b);tb(a+.01,a+.03,R*1.22,b);tb(-.05,.03,R*1.12,b);tb(a*.45,a*.45+.03,R*1.02,b);k.add(B.tube((a+.0305,0,0),(a+.031,0,0),R*.98,R*.98,32),PL('lens','#16323c',.05,metal=.3))
    d1,d2=-.05-.21*out*L_,-.05-.40*out*L_;tb(d1,0,R*.80,b);tb(d1-.014,d1+.006,R*.92,b);tb(d2,d1,R*.62,b);tb(d2-.02,d2+.004,R*.78,b);tb(d2-.034,d2-.018,R*.55,PL('eyec','#1a1310',.4));T=k.build('scope',True);T.data.set_sharp_from_angle(angle=.7);T['eye']=d2-.034;T['mouth']=a+.03;H_=None
    if stand:
        q=K();w=M.wood('mah','#5a2716');q.add(B.lathe(0,0,[(.030,.20),(.052,.24),(.030,.30),(.022,.42),(.034,.50),(.022,.58),(.019,z-.24),(.034,z-.20),(.024,z-.15),(.012,z-.10)],24),w)
        for i in range(3):a_=i*TAU/3+.5;c=V((math.cos(a_),math.sin(a_),0));[q.add(B.tube(tuple(p0),tuple(p1),.018,.016,10),w) for p0,p1 in zip(*(lambda P:(P,P[1:]))(smooth([V((0,0,.27)),c*.12+V((0,0,.29)),c*.27+V((0,0,.13)),c*.36+V((0,0,.02))],5)))];q.add(B.ball(c.x*.37,c.y*.37,.018,.026,.026,.018,12,8),w)
        for s_ in(-1,1):q.add(B.tube((0,s_*.008,z-.11),(0,s_*(R*1.25),z-.04),.008,.008,8),b);q.add(B.tube((0,s_*R*1.25,z-.045),(0,s_*R*1.25,z+.02),.008,.008,8),b);q.add(B.tube((0,s_*R*.9,z),(0,s_*R*1.5,z),.012,.012,12),b)
        H_=q.build('stand',True);H_.data.set_sharp_from_angle(angle=.7)
    return H_,T
def stoolobj(z=.44,w=.40):
    k=K();m=M.wood('mah','#5a2716');k.add(B.box(0,0,z-.045,w,w*.9,.035),m);k.add(B.box(0,0,z-.012,w*.94,w*.84,.022),clothm('stc','#a8321f',None,500.))
    for x in(-1,1):
        for y in(-1,1):k.add(B.tube((x*w*.42,y*w*.38,z-.04),(x*w*.46,y*w*.42,0),.019,.014,10),m)
    for y in(-1,1):k.add(B.tube((-w*.44,y*w*.40,.16),(w*.44,y*w*.40,.16),.010,n=8),m)
    return k.build('stool')
# =====================================================================  places
def sky(elev=46,az=212,strength=4.7,fill=.78,rot=.3,cloud=.8,D_=900,warm=(1,.94,.82)):
    C._sky(fill,((0.,'#cfe6ee'),(.08,'#9fd0ec'),(.30,'#3f97de'),(.80,'#1258b4')),(.66,.74,.80,1),dict(D=D_,col='#b4d4e6',e=.9),cloud,1.15,(.53,.66),('#ffffff','#dbe6ee'),rot);return D.sun(elev,az,strength,warm)
def morning(elev=20,az=238,strength=4.4,fill=.70,rot=.1,D_=900):
    C._sky(fill,((0.,'#ffe2b4'),(.10,'#ffd2a0'),(.24,'#b9cfe0'),(.45,'#5fa2d8'),(.85,'#1f62b0')),(.66,.70,.80,1),dict(D=D_,col='#e4d2c0',e=.86),.7,1.2,(.52,.68),('#fff1d6','#e6c4a8'),rot);return D.sun(elev,az,strength,(1,.84,.60))
def palms(n,pts,seed=6,z=0.):Q.palms(n,pts,0.,seed,len(pts))
def behind(n,y=2.,seed=1,xs=(-7.5,-4.6,4.2,7.6),house=True):
    """what looks over the wall: palms and a tiled roof"""
    r=random.Random(seed);palms(n,[(x+r.uniform(-.6,.6),y+r.uniform(1.,5.),0) for x in xs],seed)
    if house:
        k=K();t=B.ground('tilec',('#7a3320','#b5532f','#d98a5c'),2.5,.5,.02);w=PL('hw','#f3dfae',.9);k.add(B.box(1.5,y+9,0,9,5,4.6),w)
        for s_ in(-1,1):k.add(([(-3.4,y+9,7.2),(6.4,y+9,7.2),(6.8,y+9+s_*3.2,4.5),(-3.8,y+9+s_*3.2,4.5)],[(0,1,2,3)]),t)
        k.build('bhouse')
def seam(n,name='seam',z0=0.,sp=.5,tt=0.):
    """the Bay of Bengal: deep blue, turquoise near the sand, foam that comes and goes. y grows away from the beach"""
    s=Sh(name);p=s.pos();x,y,z=s.xyz(p);t=s.val('t',tt);a=s.noise(s.vec(x*.35,y*.9-t*.6,t*.2),1.4,7,.6,.5);b=s.noise(s.vec(x*.06,y*.16-t*.1,0.),1.3,6,.6,.4);f=s.noise(s.vec(x*1.3,y*2.2,t*.4),1.6,7,.66,.8);c=s.ramp(y*.018+(b-.5)*.25,(.02,'#3fb3b0'),(.25,'#1784ac'),(.75,'#0d4f96'));br=((y*.19-t*.22+(b-.5)*1.6).fr());w=br.ss(.80,.97)*(1-br.ss(.97,1.))*(f+a*.4).ss(.52,.74)*(1-y.ss(26.,60.));c=s.mix(w,c,'#f6fbf8');s.set(Base_Color=c,Roughness=w*.5+.16,Specular_IOR_Level=.5,Emission_Color=c,Emission_Strength=.05);s.bump(a*.7+f*.3+w*.5,.7,.10);m=s.done();keyval(m,'t',[(1,tt),(n+1,tt+sp*n/24)]);return m
def sea(n,y0=3.,z=-.12,ang=0.,sp=.5,x=0.,nm='seam'):
    X,Y=np.meshgrid(np.linspace(-1,1,40),np.r_[np.linspace(0,30,60),np.geomspace(31,2500,24)]);W=30+Y*1.6;o=fastmesh('sea',np.stack([X*W,Y,0*X],-1).reshape(-1,3),gridf(40,84),seam(n,nm,sp=sp));o.location=(x,y0,z);o.rotation_euler.z=ang;return o
def beach(n,y0=6.,ys=-30.,play=None,o=(0,0,0),cols=SANDW,st=.12,w=22.,peb=120,ripples=1.):
    """sand that falls gently into the sea at y=y0"""
    def hf(X,Y):return -.9*S(Y,y0-7.,y0+4.)+.05*fb(X*.35,Y*.35,o=3,s=8)+.012*ripples*np.sin((Y*1.0+.5*np.sin(X*.9))*11)*S(Y,y0-1.,y0-4.)
    ground(cols,-w,w,ys,y0+5,play,n,o,st,1.,'sand',peb,hf);return sea(n,y0-1.5,-.62)
def sail(play,n,w=4.4,hh=3.9,at=(0,0,0),rz=0.,lift=.35,name='sail',cols=COTTON,amp=.16,poles=True,emit=.0,sew=True,line=False):
    """a big cloth that breathes in the wind; the play is painted on it by its own coordinates"""
    nx,nz=70,60;u,v=np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,nz));m=playm(name+'m',cols,play,n,uv=True,sc=1.2,bump=.25,dist=.006,emit=emit);edge=np.sin(u*math.pi)*(1-v*.9 if line else np.sin(v*math.pi)*.7+.3*(1-v))
    def sh(t):return -amp*edge*(1.0+.55*math.sin(t))-amp*.30*np.sin(u*7.5-t*1.0+v*2)*edge-amp*.10*np.sin(u*19+v*5-t*2)*edge
    X=(u-.5)*w;Z=lift+v*hh-.05*np.sin(u*math.pi)*v*(1 if line else .4);o=fastmesh(name,np.stack([X,sh(0),Z],-1).reshape(-1,3),gridf(nx,nz),m,True,dict(pu=u.ravel(),pv=v.ravel()));o.shape_key_add(name='Basis');T=12
    for i in range(1,T):k=o.shape_key_add(name='w%d'%i);k.data.foreach_set('co',np.stack([X,sh(TAU*i/T),Z],-1).astype(np.float32).ravel())
    kb=o.data.shape_keys.key_blocks
    for f in range(1,n+3,2):
        ph=(f/24/3.4*T)%T;i=int(ph);q=ph-i
        for j in range(1,T):kb['w%d'%j].value=(1-q if j==i else q if j==(i+1)%T else 0.);kb['w%d'%j].keyframe_insert('value',frame=f)
    R=empty(name+'R');o.parent=R;R.location=at;R.rotation_euler.z=math.radians(rz);md=o.modifiers.new('s','SOLIDIFY');md.thickness=.006;q=K();wd=C.logm()
    if poles:
        a,c=w/2+.16,lift+hh+.10
        for s_ in(-1,1):q.add(C.post((s_*a,.02,-.5),(s_*a,.02,c+.35),.050,5+s_),wd)
        if not line:q.add(C.post((-a-.35,.02,c),(a+.35,.02,c),.045,8),wd)
        q_=q.build(name+'P');q_.parent=R;r=D.ropem()
        if line:l=sweep('line',[((i/20-.5)*2*a,.0,lift+hh+.03-.05*math.sin(i/20*math.pi)) for i in range(21)],.010,r,7);l.parent=R
        for i in range(0 if line else 12):x=(i/11-.5)*w*.98;l=sweep('tie',[(x,-.01,lift+hh-.05),(x+.01,-.03,c),(x,.05,c+.045),(x-.01,.04,lift+hh-.02)],.007,r,5);l.parent=R
    return R,o
def boat(s=1.,name='boat'):
    """a sewn surf boat drawn up on the beach"""
    n,m=30,15;t=np.linspace(-1,1,n);a=np.linspace(-1,1,m);X,A=np.meshgrid(t,a,indexing='ij');w=.95*(1-np.abs(X)**2.6);d=.95*(1-.25*np.abs(X)**2);Y=np.sign(A)*np.abs(np.sin(A*math.pi/2))**.8*w;Z=(1-np.cos(A*math.pi/2)**.8)*d+.55*np.abs(X)**3;v=np.stack([X*3.4,Y,Z],-1).reshape(-1,3);wd=B.ground('boatw',('#4a3322','#7d5a3a','#a8835a'),1.4,.6,.03,fine=8);o=fastmesh(name,v,gridf(m,n),wd,True);md=o.modifiers.new('s','SOLIDIFY');md.thickness=.05;k=K()
    for x in(-1.7,-.6,.5,1.6):k.add(B.box(x,0,.72,.22,1.5,.04),wd)
    c=sweep('gun',[(x*3.4,.95*(1-abs(x)**2.6),.95*(1-.25*x*x)+.55*abs(x)**3) for x in np.linspace(-1,1,40)],.035,PL('gunr','#b8301c',.7),8);c2=c.copy();B.link(c2);c2.scale.y=-1;q=k.build('thw');[setattr(z_,'parent',o) for z_ in(c,c2,q)];o.scale=(s,)*3;return o
def town(n,y=0.,seed=2,k=9,x0=-30.,x1=40.,hmin=4.,hmax=7.5):
    """low white and yellow houses with tiled roofs along the beach"""
    r=random.Random(seed);q=K();ws=[PL('tw0','#f6efe0',.9),PL('tw1','#f0cf86',.9),PL('tw2','#e9dccb',.9)];t=B.ground('tilec',('#7a3320','#b5532f','#d98a5c'),2.5,.5,.02);dk=PL('tdk','#3c4a5a',.7);bl=PL('tbl','#2f6fa6',.7);x=x0;P=[]
    while x<x1:
        w=r.uniform(6,11);h_=r.uniform(hmin,hmax);d=7;c=ws[r.randrange(3)];yy=y+r.uniform(-1,2);q.add(B.box(x+w/2,yy+d/2,0,w-.6,d,h_),c);q.add(B.box(x+w/2,yy+d/2,h_*.52,w-.4,d+.2,.14),ws[0]);xa,xb=x+.0,x+w-.0
        if r.random()<.65:q.add(([(xa,yy-.5,h_),(xb,yy-.5,h_),(xb-.5,yy+d/2,h_+1.9),(xa+.5,yy+d/2,h_+1.9),(xa,yy+d+.5,h_),(xb,yy+d+.5,h_)],[(0,1,2,3),(3,2,5,4),(0,3,4),(1,5,2)]),t)
        else:q.add(B.box(x+w/2,yy+.1,h_,w-.5,.25,.7),ws[0])
        for i in range(int(w/2.2)):
            X=x+1.2+i*2.1
            for z in((.9,2.0),(h_*.52+.7,1.5))[:1 if h_<4.6 else 2]:q.add(B.box(X,yy-.02,z[0],.95,.10,z[1]),dk if r.random()<.4 else bl);q.add(B.box(X,yy-.05,z[0]+z[1],1.15,.14,.09),ws[0])
        P.append((x+w,yy+r.uniform(8,13),0));x+=w
    q.build('town');k and palms(n,P[:k],seed);return P
def room(play,n,cols=LIME,w=6.2,d=5.2,hh=3.9,ox=-2.5,oz=0.,door=None,right=None,wl=None,roof=True,floor=('#7a2f20','#a34630','#bf6a4c'),**kw):
    """inside: back wall (y=0) carries the play; door=(x0,x1,z1) in the back wall, right=(y0,y1,z1) a door in the right wall, wl=(y0,y1,z0,z1) a window in the left wall"""
    wall(play,n,-w/2,w/2,hh,ox,oz,0.,cols,holes=[(door[0],door[1],-.1,door[2])] if door else (),cop=None,**kw);m=playm('rside',cols,stain=.8);k=K()
    def side(x,hole):
        for a,b_,z0,z1 in ([(-d,0,0,hh)] if not hole else [(-d,hole[0],0,hh),(hole[1],0,0,hh),(hole[0],hole[1],hole[3],hh)]+([(hole[0],hole[1],0,hole[2])] if hole[2]>0 else [])):k.add(B.box(x,(a+b_)/2,z0,.24,b_-a,z1-z0+(.5 if z1==hh else 0)),m)
        if hole:
            t=M.wood('teak','#4a2a18');[k.add(B.box(x,y_,hole[2],.28,.09,hole[3]-hole[2]),t) for y_ in hole[:2]];k.add(B.box(x,(hole[0]+hole[1])/2,hole[3]-.04,.28,hole[1]-hole[0],.09),t)
    side(-w/2-.12,wl);side(w/2+.12,(right[0],right[1],0.,right[2]) if right else None);k.build('sides')
    if roof:
        q=K();t=M.wood('beam','#4a2a1a')
        for i in range(8):q.add(B.box(0,-d*(i+.5)/8,hh-.02,w+.3,.13,.17),t)
        q.add(B.box(0,-d/2,hh+.15,w+.5,d+.4,.10),M.wood('ceil','#8a5a36'));q.build('ceil')
    fl=B.ground('rfloor',floor,1.3,.3,.01,rough=.42);nx=60;q=K();r=random.Random(4);s_=.42
    for i in range(int(w/s_)+1):
        for j in range(int(d/s_)+1):q.add(B.box(-w/2+(i+.5)*s_,-(j+.5)*s_,-.05,s_-.008,s_-.008,.05+r.uniform(-.001,.001)),fl)
    q.build('tiles');B.mesh('sub',*B.box(0,-d/2,-.08,w,d,.06),PL('grout','#5a2a1e',.95))
def frondshade(n,at=(0,0,0),k=5,s=1.,seed=3,amp=.05):
    """palm leaves outside the picture: only their moving shadows are seen"""
    o=C.feather('fsh',[((0,0,0),(math.cos(a),math.sin(a),.25),2.3*s,.5,34,.5*s) for a in np.linspace(.2,2.9,k)],C.leafm('cbfern',('#14532e','#3f8f3a','#a5cf58'),.5),.15,False,seed=seed);o.location=at;o.visible_camera=False
    for f in range(1,n+2,4):key(o,f,rot=(amp*math.sin(f*.09),amp*.7*math.sin(f*.07+1),.3+amp*math.sin(f*.05)))
    return o
