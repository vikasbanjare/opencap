"""The painter who gave his own address (Nainsukh of Guler; the search of the 1960s): every model of the film. 1 unit = 1 m, z up. Third film of the "living shadow" style (STYLE.md).
Solid = the search; the coloured shadow = the MISSING painter, a picture sequence made by engine/chhaya/nainsukh.html and multiplied into a real slate wall, cloth, page, floor or plaster.
Artist's guesses: all faces and clothes (the searcher is a generic slim man of the 1960s, no likeness), rooms, villages, the temple town, the look of a page. All pen marks are scribbles that cannot be read; the small pictures are our own.
Colour world: rain-washed green and blue-grey slate, cream paper, blue dusk. DEEP RED BELONGS ONLY TO THE REGISTER (bahi): nothing else may be red."""
import sys,os,math,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,dholavira as D,nainsingh as M,canebridge as C,people as H,kaudi as KD,icestupa as I,chenab as CH,jindan as J
from lib import V
from mathutils import Matrix,Quaternion
from people import A3,Op,ell,Part,CLOTH,GOLD,shell,cloth,torso,limbs,skirt,skirtW,rgb,mix,ss,cap as Cp,sash as _sash
from dholavira import K,Sh,N,keyval,fastmesh,gridf,fb,sweep,smooth,TAU,key,act,lean,local,kneel,Rx,Ry,Rz,S01
from nainsingh import man,walk,give,put,chest,fist,grip,palm,expr,person,empty
from kaudi import crossleg,stool,pinch,press,grips,fine,tip,clothm
PL=B.plain;HERE=os.path.dirname(os.path.abspath(__file__));ART=os.environ.get('ARTN') or os.path.join(HERE,'chhaya_art_nainsukh')
S=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
# the same numbers as SIZE in nainsukh.html: metres wide, metres high. shots = moving plays, STILLS = one picture each
PLAY=dict(s01=(8,3.4),s02=(8,3.4),s07=(3.4,2.3),s08=(3.4,2.3),s09=(3.4,2.3),s13=(.22,.50),s18=(4.2,4.2),s19=(4.2,4.2),s22=(3.2,6),s24=(.22,.50),s26=(.22,.50),s27=(5.4,5.2),s28=(9,7),s30=(.30,.40),s31=(8,3.4),s32=(8,3.4))
STILLS=dict(p1=(.24,.32),p2=(.32,.24),p3=(.24,.32),p4=(.32,.24),p5=(.24,.32),ga=(.22,.50),gb=(.22,.50),gc=(.22,.50),gf=(.22,.50),gn=(.22,.50),sl=(.30,.20))
J.PLAY.clear();J.PLAY.update(PLAY);J.PLAY.update(STILLS);J.ART=ART
def _img(play):
    d=os.path.join(ART,play);fs=sorted(os.listdir(d)) if os.path.isdir(d) else []
    assert fs,'no pictures for '+play+': run studio3d/nainsukh_art.sh first';im=bpy.data.images.load(os.path.join(d,fs[0]))
    if play[0]=='s' and play!='sl':im.source='SEQUENCE'
    return im
J._img=_img;_play0=J._play
def _play(s,play,n,u,v,soft=.0016,sat=1.14,gam=1.20):
    """the picture as a colour; the key colour (magenta) becomes white light: the empty face"""
    c=_play0(s,play,n,u,v,soft,sat,gam);b_=(u.min(1.-u)).min((v.min(1.-v)));c=s.mix(b_.ss(.0022,.0036),'#ffffff',c);q=s.node('ShaderNodeSeparateColor');s.nt.links.new(c,q.inputs[0]);r,g,b=[N(s.nt,o) for o in q.outputs];s.key=(r-g).ss(.20,.50)*(b-g).ss(.20,.50);return s.mix(s.key,c,'#ffffff')
J._play=_play
RED='#8e1420'
# =====================================================================  people
def dress_nk(kind,s,L,body,ops,lod):
    """cut 'gent': trousers, full shirt, sleeveless jacket, strap of a cloth bag. 'panda': dhoti and long kurta with a folded cloth on one shoulder. 'jama': hill painter's knee-long coat with sash over narrow trousers. floor=1: the lower cloth is a separate lap"""
    out=[];hide=[];b=s.b;sd=L['seed']*1.7;to=torso(s);lb=limbs(s);T=lambda p,x:(p[0]*x,p[1],p[2]);f=(s.wr-s.el).normalized();cut=L['cut'];sc,s2=rgb(L['shirt']),rgb(L['shirt2'])
    def add(o,lo,hi,colf,Wf,h=.0058,c_=True):
        v,q=cloth(o,lo,hi,h,lod);c=colf(v) if callable(colf) else np.tile(rgb(colf),(len(v),1));out.append(Part(v,q,CLOTH,np.clip(c,0,1).astype(np.float32),Wf(v,q)))
        if c_:hide.append(o)
        return out[-1]
    weave=lambda v,c:np.tile(c,(len(v),1))*(1+.06*np.sin(v[:,2:3]*420)*np.sin(v[:,0:1]*400));nk=lambda X,Y,Z:-(np.sqrt(X**2+(Y-.008)**2+((Z-1.475)*.9)**2)-.060);wrist=lambda X,Y,Z:np.where(np.abs(X)>.25,(np.abs(X)-s.wr.x)*f.x+(Y-s.wr.y)*f.y+(Z-s.wr.z)*f.z-.006,-.1);ex=[]
    for x in(1,-1):ex+=[Cp(T(s.sh,x),T(s.el,x),.056*b,.050*b,k=.03),Cp(T(s.el,x),T(s.wr,x),.050*b,.041*b,k=.03)]
    AR=lb[0:4]+lb[8:12];tW=lambda v,q:s.weights(v,q,it=8,only=('hips','spine','chest','clav','neck','uparm','fore'))
    if cut in('gent','jama') and not L.get('floor'):
        o=[ell((0,.008,.94),(.150*b,.118*b,.10),k=.05),ell((0,.010,.865),(.075,.085,.065),k=.05)]+[ell((.062*x,.064,.90),(.084*b,.082*b,.090),k=.03) for x in(1,-1)]
        for x in(1,-1):o+=[Cp(T(s.hip,x),T(s.kn,x),.096*b,.072*b,k=.03),Cp(T(s.kn,x),T(s.an-V((0,0,.02)),x),.070*b,.060 if cut=='gent' else .050,k=.03)]
        lo,hi=A3(-.26,-.2,.055),A3(.26,.2,1.02);o+=[Op('d',lambda X,Y,Z:-.0030*np.sin(Z*95+X*34+3*np.sin(Y*20))*(np.exp(-((Z-.47)/.10)**2)+np.exp(-((Z-.12)/.07)**2)*1.4),lo,hi),Op('i',lambda X,Y,Z:np.maximum(.060-Z,Z-1.0),lo,hi,.004)];pc=rgb(L['pants']);add(o,lo,hi,lambda v:mix(weave(v,pc),pc*.72,((np.abs(np.abs(v[:,0])-.095)<.003)&(v[:,1]<-.02))*.6),lambda v,q:s.weights(v,q,it=10,soft=.02,only=('hips','thigh','shin')));out.append(H.shoes(s,L['boot'],lod,'#1c1512'));hide.append([Op('u',lambda X,Y,Z:Z-.105,None,None,.001)])
    if cut=='panda' and not L.get('floor'):
        o,lo,hi=H.legcloth(s,.13,.098,.082,1.,sd);add(o,lo,hi,lambda v:mix(weave(v,rgb(L['dhoti'])),rgb(L['border']),(v[:,2]<.155)*1.),lambda v,q:H.dhotiW(s,v,q),.0066)
    zb={'gent':.87,'panda':.60,'jama':.94}[cut] if not L.get('floor') else .945
    bl=[ell((0,.008,.90),(.160*b,.134*b,.21),k=.06)]+([ell((0,.008,.76),(.180*b,.150*b,.26),k=.08)] if cut=='panda' and not L.get('floor') else [])
    fold=lambda X,Y,Z:-.0018*np.sin((np.abs(X)*.6-Z*.8)*62+sd+Y*20)*(np.abs(X)>.22)-.003*np.sin(Z*50+X*30)*np.exp(-((Z-1.0)/.1)**2)-.0022*np.sin(X*70+2*np.sin(Z*6))*(Z<.9)
    def cs(v):
        x,y,z=v[:,0],v[:,1],v[:,2];c=weave(v,sc);c=mix(c,s2,((nk(x,y,z)>-.020)|(wrist(x,y,z)>-.030))*1.);pk=((np.abs(x)<.011)&(y<-.02)&(z>(1.16 if cut!='gent' else .9)));c=mix(c,s2*.92,pk*1.)
        for zz in np.arange(1.19,1.40,.055):c=mix(c,rgb('#b9a884'),((np.hypot(x,z-zz)<.0095)&(y<-.02))*1.)
        return c
    p=add(shell(to+AR+ex+bl,.013 if cut!='panda' else .017,[lambda X,Y,Z:zb-Z,wrist,nk],fold,.006),A3(-.64,-.26,zb-.03),A3(.64,.27,1.51),cs,tW)
    if cut=='panda' and not L.get('floor'):q=((1-ss(p.v[:,2],.84,.98))*(np.abs(p.v[:,0])<.26))[:,None];p.W=(p.W*(1-q)+skirtW(s,p.v)*q).astype(np.float32)
    if cut=='jama':
        if not L.get('floor'):hem=L.get('hem',.36);o,lo,hi=skirt(s,hem,.215,1.,sd,.3);add(o,lo,hi,lambda v:mix(weave(v,sc),s2,((v[:,2]<hem+.030)&(v[:,2]>hem+.008))*1.),lambda v,q:skirtW(s,v),.0068,False)
        o,lo,hi=_sash(s,1.0,.046,.034,sd);add(o,lo,hi,L['sash'],lambda v,q:s.weights(v,q,it=8,soft=.03,only=('hips','spine')),.005)
        if not L.get('floor'):out.extend(H.tail(s,rgb(L['sash'])*.9,x0=x,w=.030,L=.30,seed=sd+x*9) for x in(-.085,-.06))
    if L.get('vest'):
        vc=rgb(L['vest']);z0=.89;arm=lambda X,Y,Z:np.abs(X)-(.150+.034*np.clip((Z-1.30)/.12,0,1)+.022*(Z<1.24));vee=lambda X,Y,Z:np.where(Y<.0,(Z-1.24)*.34-np.abs(X),-.1)
        def cv(v):
            x,y,z=np.abs(v[:,0]),v[:,1],v[:,2];c=weave(v,vc);c=mix(c,vc*.45,((x<.0045)&(y<0)&(z<1.25))*1.);c=mix(c,vc*.62,((np.abs(z-1.02)<.0045)&(np.abs(x-.088)<.046)&(y<0))*1.)
            for zz in(.97,1.05,1.13,1.21):c=mix(c,rgb('#1a2438'),((np.hypot(v[:,0]-.014,z-zz)<.0115)&(y<-.02))*1.)
            return c
        add(shell(to+[ell((0,.008,.93),(.170*b,.142*b,.20),k=.06)],.027,[lambda X,Y,Z:z0-Z,arm,vee,nk],lambda X,Y,Z:-.002*np.sin(Z*44+X*22+sd)*(Z<1.1),.006),A3(-.25,-.27,z0-.03),A3(.25,.28,1.52),cv,lambda v,q:s.weights(v,q,it=8,soft=.02,only=('hips','spine','chest','clav')),.0056,False)
    if L.get('shawl'):
        o=H.diag(s,to,(-.0,1.235),.60,.075,.026,sd,.026);add(o,A3(-.27,-.24,.80),A3(.27,.24,1.50),L['shawl'],lambda v,q:s.weights(v,q,it=8,soft=.02,only=('hips','spine','chest','clav','neck','uparm')),.0050,False)
    if L.get('bag'):
        bc=rgb(L['bag']);o=H.diag(s,to,(0,1.235),.60,.019,.040,sd,9.);add(o,A3(-.27,-.26,.80),A3(.27,.26,1.50),bc*.72,lambda v,q:s.weights(v,q,it=8,soft=.02,only=('hips','spine','chest','clav','neck','uparm')),.0045,False)
        o=[H.box((-.225,.020,.865),(.050,.125,.115),.035,k=.02)];v,q=cloth(o,A3(-.36,-.20,.70),A3(-.12,.24,1.04),.0065,lod);z=v[:,2];c=np.tile(bc,(len(v),1))*(1+.08*np.sin(v[:,1:2]*300)*np.sin(z[:,None]*300));c=mix(c,rgb('#3f5f6e'),((np.abs(z-.80)<.010)|(np.abs(z-.83)<.004))*1.);c=mix(c,bc*.6,(np.abs(z-.935-.02*np.cos(v[:,1]*14))<.004)*1.);out.append(Part(v,q,CLOTH,c.astype(np.float32),s.one(len(v),'hips')))
    if L.get('tilak'):
        P,g=H.onskin(ops,[(0,-.10,1.645)]);v,q=H.sph(P[0]+g[0]*.0006,(.0042,.0018,.013),12,8);out.append(Part(v,q,CLOTH,rgb('#e8b048'),s.one(len(v),'head')))
    return out,hide
if not hasattr(H,'dress_nk'):
    _d0=H.dress;H.dress=lambda kind,s,L,body,ops,lod:dress_nk(kind,s,L,body,ops,lod) if L.get('outfit')=='nk' else _d0(kind,s,L,body,ops,lod);H.dress_nk=1
_nv=6
_g=dict(outfit='nk',cut='gent',nv=_nv,beard=None,stubble=.04,boot='#4a3022')
_p=dict(outfit='nk',cut='panda',nv=_nv,shirt='#efe4cb',shirt2='#d8c8a2',dhoti='#f2ead6',border='#c98f2e',turban=None,shawl='#dca032',beard=None,stubble=.1,tilak=1)
M.LOOKS.update(
 gos=('visitor_man',dict(_g,shirt='#f0ead8',shirt2='#e4dcc4',vest='#2c4468',pants='#8a8878',skin='#b07c56',moustache=None,hair='#14100f',face=7,height=1.02,build=.93,bag='#c79544')),
 gosx=('visitor_man',dict(_g,shirt='#f0ead8',shirt2='#e4dcc4',vest='#2c4468',pants='#8a8878',skin='#b07c56',moustache=None,hair='#14100f',face=7,height=1.02,build=.93,bag=None)),
 fri=('visitor_man',dict(_g,shirt='#a9c2c6',shirt2='#96b2b8',vest=None,pants='#4f5650',skin='#a06e48',moustache='thin',hair='#1a1512',face=12,height=.99,build=1.02,bag=None)),
 kp=('villager_man',dict(_p,skin='#a9744c',hair='#e9e4d8',beardc='#efeae0',browc='#d8d2c4',moustache='long',beard='full',face=9,height=.98,build=1.02,belly=.5,open=.88)),
 hp=('villager_man',dict(_p,shawl='#7d93a6',shirt='#e9dcc0',skin='#96643f',hair='#8f8b86',beardc='#9a958e',browc='#5a5450',moustache='big',face=16,height=.99,build=1.05,belly=.7)),
 nai=('visitor_man',dict(_g,cut='jama',shirt='#3d8a4c',shirt2='#e2ac3a',sash='#e2ac3a',pants='#efe6d0',boot='#7a5232',bag=None,turban='#2c6a44',turban2='#e2ac3a',turban_size=.98,skin='#a06c46',moustache='big',hair='#17110e',face=20,height=1.0,build=.97)))
for k in('gos','gosx'):pass
M.LOOKS['gosf']=('visitor_man',dict(M.LOOKS['gosx'][1]))
for k in('kp','hp'):M.LOOKS[k+'f']=(M.LOOKS[k][0],dict(M.LOOKS[k][1],floor=1))
M.SEED.update(gos=3,gosx=3,gosf=3,fri=5,kp=4,hp=6,kpf=4,hpf=6,nai=2)
def onbone(P,o,bone,pos=(0,0,0)):
    """o (vertices in the rest space of the body) rides on a bone"""
    o.parent=P.arm;o.parent_type='BONE';o.parent_bone=bone;o.matrix_parent_inverse=Matrix.Translation((0,-.04,0));o.matrix_basis=Matrix.Translation(V(pos)-P.s.J[bone]);return o
def glasses(P):
    """plain round-cornered spectacles of the 1960s, thin dark frame, nearly clear glass"""
    k=K();fr=PL('specf','#1d1816',.6);e=P.s.J['eyeL'];ex,ey,ez=e.x,e.y-.041,e.z-.002;w,h_=.0265,.0205;P_=lambda a,x:(x*ex+w*(abs(math.cos(a))**.72)*math.copysign(1,math.cos(a)),ey+.004*abs(math.cos(a)) if 0 else ey,ez+h_*(abs(math.sin(a))**.72)*math.copysign(1,math.sin(a)))
    for x in(-1,1):
        m_=40;c_=[V(P_(i*TAU/m_,x)) for i in range(m_)];v=[]
        for i in range(m_):
            t_=(c_[(i+1)%m_]-c_[i-1]).normalized();n_=V((-t_.z,0,t_.x));v+=[tuple(c_[i]+n_*math.cos(j*TAU/8)*.0024+V((0,1,0))*math.sin(j*TAU/8)*.0024) for j in range(8)]
        k.add((v,[(i*8+j,i*8+(j+1)%8,((i+1)%m_)*8+(j+1)%8,((i+1)%m_)*8+j) for i in range(m_) for j in range(8)]),fr)
        k.add(B.tube((x*(ex+w),ey,ez+.006),(x*(ex+w+.012),ey+.028,ez+.008),.0021,n=6),fr);k.add(B.tube((x*(ex+w+.012),ey+.028,ez+.008),(x*(ex+w+.014),ey+.112,ez+.004),.0019,n=6),fr)
    k.add(B.tube((-ex+w,ey-.001,ez+.007),(ex-w,ey-.001,ez+.007),.0022,n=6),fr);o=k.build('specs',True);return onbone(P,o,'head')
def gman(kind,x,y,z,rz,n,fn=None,amt=.2,**k):
    """the searcher, with his glasses"""
    P=man(kind,x,y,z,rz,n,fn,amt=amt,**k);glasses(P);return P
def gwalk(P,n,path,fn=None):walk(P,n,path,fn);return P
# =====================================================================  the shadow surfaces and the pages
def slatem(name='slate',cols=('#62757f','#8799a3','#b4c3ca'),play=None,n=1,o=(0,0,0),bw=.46,bh=.105,size=None,ax=(1,0,0),ay=(0,0,1),amt=.98,bump=.9,moss=.5,jt=.75,emit=0.,rough=.75):
    """dry-laid slate: thin long stones, blue-grey, moss in the joints, washed by rain; times the play"""
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();x,y,z=s.xyz(p);dot=lambda a,q=(0,0,0):(x-q[0])*a[0]+(y-q[1])*a[1]+(z-q[2])*a[2];a=dot(ax);w=dot(ay);f=s.noise(p,6.,6,.64);k=s.noise(p,40,4,.6);g=s.noise(p,.6,7,.6);ww=w/bh+(s.noise(p,1.3,4,.5)-.5)*1.1;row=ww._('FLOOR');q=a/bw*(.75+.5*(row*7.7).fr())+(row*17.31).sin()*.5+(f-.5)*.05;cel=q._('FLOOR');fq=q.fr();fr_=ww.fr();e=((fq.min(1.-fq))*bw).min((fr_.min(1.-fr_))*bh)
    wn=s.node('ShaderNodeTexWhiteNoise',noise_dimensions='2D');s.nt.links.new(s.vec(cel,row,0.),wn.inputs['Vector']);rd=N(s.nt,wn.outputs[0]);j=e.ss(.016,.003);c=s.ramp(rd*.42+g*.28+f*.30,(.28,cols[0]),(.50,cols[1]),(.72,cols[2]));c=s.mix(j*jt,c,'#2e3a40');ms=s.noise(p,1.1,7,.66);c=s.mix((ms+(j*.16)).ss(.58,.70)*moss,c,s.ramp(f,(.35,'#4f7a3a'),(.65,'#8aaa52')))
    if play:W,H_=size or J.PLAY[play];pc=_play(s,play,n,dot(ax,o)*(1/W),dot(ay,o)*(1/H_));c=s.mix(amt,c,pc,'MULTIPLY');c=s.mix(s.key*.93,c,'#fffaf0')
    s.set(Base_Color=c,Roughness=rough,Specular_IOR_Level=.3)
    if emit:s.set(Emission_Color=c,Emission_Strength=emit)
    s.bump(j*-1.2+f*.35+k*.15+rd*.5,bump,.03);return s.done()
def plasterm(name,cols,play=None,n=1,o=(0,0,0),size=None,ax=(1,0,0),ay=(0,0,1),amt=.98,emit=0.,lit=None,bump=.25,stain=.3):
    """a limewashed wall. lit=(x,z,r): soft emission there, so that a dim wall still carries the play"""
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();x,y,z=s.xyz(p);dot=lambda a,q=(0,0,0):(x-q[0])*a[0]+(y-q[1])*a[1]+(z-q[2])*a[2];a=s.noise(p,.8,8,.62);b=s.noise(p,9,5,.6);c=s.ramp(a*.7+b*.3,(.34,cols[0]),(.5,cols[1]),(.66,cols[2]));st=s.noise(s.vec(x*1.6,y*1.6,z*.2),1.1,7,.62);c=s.mix(st.ss(.56,.76)*stain,c,s.mix(1.,c,'#9fb0a8','MULTIPLY'))
    if play:W,H_=size or J.PLAY[play];pc=_play(s,play,n,dot(ax,o)*(1/W),dot(ay,o)*(1/H_));c=s.mix(amt,c,pc,'MULTIPLY');c=s.mix(s.key*.95,c,'#fffaf0')
    s.set(Base_Color=c,Roughness=.9,Specular_IOR_Level=.15)
    if emit:
        g=1. if lit is None else (((x-lit[0])*(x-lit[0])+(z-lit[1])*(z-lit[1])).sqrt()).ss(lit[2],0.)*.85+.15;s.set(Emission_Color=c,Emission_Strength=g*emit if lit else emit)
    s.bump(a*.5+b*.4,bump,.015);return s.done()
PAPER=('#dcc99e','#efe0ba','#faf0d4')
def pagem(name,art=None,n=1,cols=PAPER,emit=0.,amt=1.,white=False):
    """paper; attributes pu, pv (0..1) place the picture"""
    if name in B._M:return B._M[name]
    s=Sh(name);tc=s.node('ShaderNodeTexCoord');p=tc.outputs['Object'];a=s.noise(p,9,7,.65);g=s.noise(p,140,4,.7);c=s.ramp(a*.7+g*.3,(.32,cols[0]),(.5,cols[1]),(.66,cols[2]));u,v=s.attr('pu'),s.attr('pv');e=(u.min(1.-u)).min((v.min(1.-v)));c=s.mix((e+(a-.5)*.05).ss(.045,.0)*.45,c,'#b08c54')
    if art:c=s.mix(amt,c,_play(s,art,n,u,v,.0010,1.1,1.1),'MULTIPLY');c=s.mix(s.key*.95,c,'#fffdf8')
    s.set(Base_Color=c,Roughness=.92,Specular_IOR_Level=.12)
    if emit:s.set(Emission_Color=c,Emission_Strength=emit)
    s.bump(g,.2,.001);return s.done()
def sheetm(name,w,h,mat,curl=0.,nx=10,ny=16,bow=0.):
    """a sheet in the x-y plane, centre at the origin, with pu, pv"""
    u,v=np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,ny));return fastmesh(name,np.stack([(u-.5)*w,(v-.5)*h,curl*(4*(v-.5)**2)+bow*(4*(u-.5)**2)],-1).reshape(-1,3),gridf(nx,ny),mat,True,dict(pu=u.ravel(),pv=v.ravel()))
PW,PH=.22,.50
def redm():
    if 'bahired' in B._M:return B._M['bahired']
    s=Sh('bahired');tc=s.node('ShaderNodeTexCoord');x,y,z=s.xyz(tc.outputs['Object']);w=((x*900.).sin()*((y+z)*900.).sin());n_=s.noise(tc.outputs['Object'],14.,6,.62);c=s.ramp(n_,(.34,'#3f060c'),(.5,'#6a0e17'),(.68,'#8a1a24'));c=s.mix(w*.10+.08,c,'#3a060c');s.set(Base_Color=c,Roughness=.82,Specular_IOR_Level=.2);s.bump(n_*.5+w*.2,.4,.003);return s.done()
def bahi(s=1.,name='bahi',tie=True,T=.055):
    """a closed register: long and narrow, deep red cloth, cream leaves, stitched with cord at one short end. length along x, lies on z=0"""
    k=K();r=redm();p=B.ground('leaves',('#c9b688','#e4d4a8','#f4e9c8'),60.,.3,.001,fine=3);k.add(B.box(0,0,.006,PH-.012,PW-.012,T-.012),p)
    for z in(0,T-.006):k.add(B.box(0,0,z,PH+.014,PW+.014,.007),r)
    k.add(B.box(-PH/2-.004,0,0,.010,PW+.014,T+.001),r);cd=PL('bcord','#e9dcb4',.9)
    for y in(-.07,-.025,.025,.07):k.add(B.tube((-PH/2+.022,y,T+.003),(-PH/2+.022,y+.030,T+.003),.0022,n=6),cd)
    for i in range(7):k.add(B.box(.0,-PW/2+.0055,.010+i*.0055,PH-.014,.0012,.0011),PL('leafl','#b39a68',.9))
    if tie:
        for a in(-.04,.05):
            q=[(a,-PW/2-.010,-.001),(a,PW/2+.010,-.001),(a,PW/2+.010,T+.003),(a,-PW/2-.010,T+.003)]
            for u,v in zip(q,q[1:]+q[:1]):k.add(B.tube(u,v,.0026,n=6),cd)
    o=k.build(name);o.scale=(s,)*3;return o
def bahiopen(n,near='ga',far='gb',name='bo',turn=(),tl=.022,tr=.022,emit=0.,sag=.006,turnart=('gc','ga')):
    """an open register: hinge along x at y=0, the lower leaf runs to -y (towards the reader's side), the upper to +y. turn=[fn(t) 0..1,...]: leaves that go over from the lower to the upper half. origin = hinge, underside at z=0"""
    R=empty(name);k=K();r=redm();p=B.ground('leaves',('#c9b688','#e4d4a8','#f4e9c8'),60.,.3,.001,fine=3)
    for e,t in((-1,tl),(1,tr)):k.add(B.box(0,e*(PH/2+.006),0,PW+.014,PH+.014,.006),r);k.add(B.box(0,e*(PH/2+.002),.006,PW-.004,PH-.006,t-.002),p)
    k.add(B.box(0,0,.0,PW+.014,.026,.008),r);o=k.build(name+'b');o.parent=R
    for e,t,a in((-1,tl,near),(1,tr,far)):
        q=sheetm(name+('n' if e<0 else 'f'),PW,PH,pagem(name+'m'+('n' if e<0 else 'f'),a,n,emit=emit),sag);q.location=(0,e*(PH/2+.002),.0058+t);q.parent=R
    for i,f in enumerate(turn):
        nv=18;u,v=np.meshgrid(np.linspace(0,1,8),np.linspace(0,1,nv))
        def sh(a):
            """a = 0 lies on the lower half, 1 on the upper; in between the leaf bends"""
            ang=math.pi*a;L=PH-.006;P=[];y=z=0.;st=L/(nv-1);bend=1.15*math.sin(ang)
            for j in range(nv):
                th=math.pi-ang+bend*(j/(nv-1)-.25)*(1 if a<1 else 0);P.append((y,z));y+=math.cos(th)*st;z+=math.sin(th)*st
            P=np.array(P);return np.stack([(u-.5)*PW,P[:,0][:,None]*np.ones_like(u),.0065+max(tl,tr)+.0015*(i+1)+np.maximum(P[:,1],0)[:,None]*np.ones_like(u)],-1).reshape(-1,3).astype(np.float32)
        q=fastmesh(name+'t%d'%i,sh(0.),gridf(8,nv),[pagem(name+'mt%d'%i,turnart[i%len(turnart)],n,emit=emit)],True,dict(pu=u.ravel(),pv=(1-v).ravel()));q.parent=R;q.shape_key_add(name='Basis');T_=14
        for j in range(1,T_+1):q.shape_key_add(name='k%d'%j).data.foreach_set('co',sh(j/T_).ravel())
        kb=q.data.shape_keys.key_blocks
        for fr in range(1,n+2):
            a=max(0.,min(1.,f((fr-1)/24)))*T_;i0=int(a);w=a-i0
            for j in range(1,T_+1):kb['k%d'%j].value=(1-w if j==i0 else w if j==i0+1 else 0.);kb['k%d'%j].keyframe_insert('value',frame=fr)
    return R
def wrapcloth(w=.66,d=.44,name='wrap',cols=('#4a6a78','#6f93a0','#9dbac2'),seed=3,bumpz=.02):
    """a blue-grey cloth laid out under the register, with soft folds"""
    nx,ny=70,50;u,v=np.meshgrid(np.linspace(-1,1,nx),np.linspace(-1,1,ny));r=np.hypot(u,v);e=1+.06*np.sin(np.arctan2(v,u)*5+seed);z=.004+bumpz*S(r,.45,1.)*(.5+.5*np.sin(np.arctan2(v,u)*9+seed*2+r*4))+.004*fb(u*3,v*3,o=3,s=seed);return fastmesh(name,np.stack([u*w/2*e,v*d/2*e,z],-1).reshape(-1,3),gridf(nx,ny),B.ground(name+'m',cols,14.,.4,.004,fine=5),True)
def bundle(name='bundle'):
    """the register wrapped in a blue-grey cloth and tied: a long soft parcel, length along x, centre at the origin"""
    nx,ny=90,40;t=np.linspace(-1,1,nx);a=np.arange(ny)*TAU/ny;e=(1-np.abs(t)**7)**.5;W,H_=.128,.046;v=[]
    for q,k in zip(t,e):
        for b in a:c,s_=math.cos(b),math.sin(b);r=(abs(c)**3.2+abs(s_)**3.2)**(-1/3.2);f=1+.05*math.sin(b*7+q*9)+.04*math.sin(q*31+b*2)-.14*math.exp(-((q-.05)/.05)**2);v.append((q*.285,c*r*W*(.25+.75*k)*f,s_*r*H_*(.3+.7*k)*f))
    v=np.array(v);i,j=np.meshgrid(np.arange(nx-1),np.arange(ny),indexing='ij');f=np.stack([i*ny+j,(i+1)*ny+j,(i+1)*ny+(j+1)%ny,i*ny+(j+1)%ny],-1).reshape(-1,4);m=B.ground('wrapm',('#4a6a78','#6f93a0','#9dbac2'),14.,.4,.004,fine=5);o=fastmesh(name,v,f,m,True);k=K();k.add(B.ball(.014,-.02,.050,.024,.020,.016,14,9),m)
    for e_ in(-1,1):k.add(B.ball(.014+e_*.035,-.02+e_*.018,.056,.036,.014,.012,12,8,Matrix.Rotation(e_*.5,3,'Z')),m)
    # one red corner of the cover looks out: the eye follows the register
    k.add(B.box(.272,0,-.024,.040,.19,.046),redm());q=k.build('bknot',True);q.parent=o;return o
def reed(name='reed'):
    """reed pen: point at the origin, shaft along +z"""
    k=K();k.add(B.tube((0,0,0),(0,0,.018),.0008,.0042,10),PL('ink0','#1f2140',.5));k.add(B.tube((0,0,.018),(0,0,.175),.0042,.0048,10),PL('reedm','#b98a48',.6));return k.build(name,True)
def brushobj(name='brush'):
    k=K();k.add(B.tube((0,0,0),(0,0,.022),.0004,.0042,10),PL('bhair','#2a1c14',.9));k.add(B.tube((0,0,.022),(0,0,.034),.0046,.0046,10),PL('bfer','#c9b26a',.3,.8));k.add(B.tube((0,0,.034),(0,0,.20),.0044,.0028,10),PL('bwood','#3f6a5a',.5));return k.build(name,True)
# =====================================================================  light
def sky(elev=46,az=214,strength=4.9,fill=.66,rot=.25,D_=5200,cloud=.95,**k):
    """washed morning after rain: real blue, big white cloud, blue-green air"""
    C._sky(fill,((0.,'#d3e9ee'),(.09,'#a3d3ea'),(.30,'#4b9fdb'),(.80,'#1c62b0')),(.66,.77,.84,1),dict(D=D_,col='#a5cbd8',e=.88),cloud,1.2,(.50,.64),('#ffffff','#cfdde6'),rot);return D.sun(elev,az,strength,(1,.95,.84))
def dusk(strength=.42,fill=.34,az=150,elev=24,rot=.2,D_=1100):
    """blue hour"""
    C._sky(fill,((0.,'#f0b48a'),(.05,'#c9a2a8'),(.14,'#7f92c4'),(.38,'#3a5ca6'),(.85,'#16306e')),(.36,.50,.86,1),dict(D=D_,col='#5f7cb8',e=.62),.5,1.3,(.52,.70),('#e7b9a8','#7d8cc0'),rot);return D.sun(elev,az,strength,(.62,.76,1.))
def mistlight(elev=22,az=168,strength=3.0,fill=.95,D_=46,col='#d6e6e6'):
    C._sky(fill,((0.,'#e6efe9'),(.12,'#d5e6e6'),(.30,'#b3d0d8'),(.55,'#8fb9c8'),(.9,'#5f95b0')),(.74,.86,.88,1),dict(D=D_,col=col,e=.94),.3,1.2,(.5,.7),('#ffffff','#e6ecec'),.1);return D.sun(elev,az,strength,(1,.94,.82))
def indoor(fill=.5,amb=(.60,.72,.80,1),D_=900):
    C._sky(fill,((0.,'#dcebee'),(.10,'#b9dbe8'),(.30,'#6cb0dc'),(.80,'#2f72b8')),amb,dict(D=D_,col='#a5cbd8',e=.85),.6,1.2,(.5,.64),('#ffffff','#cfdde6'),.3)
def warm(p,e=40,size=.05,col=(1,.66,.34)):
    d=bpy.data.lights.new('warm','POINT');d.energy=e;d.color=col;d.shadow_soft_size=size;l=B.link(bpy.data.objects.new('warm',d));l.location=p;return l
# =====================================================================  Kangra: terraces, slate roofs, pines, snow
def zh(x,y,snow=False):
    """ground height of the valley. the path and its wall lie at y about 0 on a shoulder; the land falls to a stream at y 52 and climbs again"""
    x=np.asarray(x,float);y=np.asarray(y,float);yy=y+5*fb(x*.012,y*.012,o=3,s=7);fall=-17*S(yy,3,50)+34*S(yy,58,210)+95*S(yy,190,620)+2.2*fb(x*.02,y*.02,o=4,s=3)*S(yy,8,40)+16*fb(x*.005,y*.005,o=4,s=9)*S(yy,120,420);lf=S(-x,-.5,5.)*S(y,1.1,1.6)*0;return fall+lf
def terr(x,y,st=2.3):
    """(height, riser 0..1, number of the field)"""
    z=zh(x,y);k=S(np.asarray(y,float),6,12)*(1-S(np.asarray(y,float),215,300));q=z/st+.35*fb(np.asarray(x,float)*.05,np.asarray(y,float)*.05,o=3,s=5);f=np.floor(q);r=q-f;up=S(r,.84,.99);zt=(f+up)*st-.35*st*fb(np.asarray(x,float)*.05,np.asarray(y,float)*.05,o=3,s=5)*0;zq=(f+up)*st;return z*(1-k)+zq*k,np.clip(4*up*(1-up),0,1)*k,f
def fieldm(snow=0.):
    nm='hillf%.1f'%snow
    if nm in B._M:return B._M[nm]
    s=Sh(nm);p=s.pos();x,y,z=s.xyz(p);ri,ce,wd=s.attr('ri'),s.attr('ce'),s.attr('wd');f=s.noise(p,.9,7,.66);g=s.noise(p,7,5,.65);b=s.noise(p,.035,6,.6);c=s.ramp(ce*.62+b*.20+f*.18,(.14,'#2f7d3a'),(.34,'#57a53c'),(.54,'#8cc34a'),(.80,'#c8d65e'));rw=((y+x*.15)*9.).sin()*.5+.5;c=s.mix(rw*.16,c,'#2f6a30');c=s.mix((ce.ss(.86,.90))*(1.-wd)*.8,c,'#9fc6cf');c=s.mix(ri.ss(.05,.45)*.95,c,s.ramp(g*.6+f*.4,(.34,'#24392a'),(.5,'#3c5440'),(.70,'#5d7266')));c=s.mix(wd,c,s.ramp(f*.6+b*.4,(.34,'#1f4a34'),(.5,'#356a44'),(.66,'#5c8a50')))
    if snow:c=s.mix((f*.5+g*.3+b*.2+(1.-ri)*.12).ss(.66-snow*.4,.72-snow*.4),c,'#f0f5fb')
    s.set(Base_Color=c,Roughness=.9,Specular_IOR_Level=.2);s.bump(f*.6+g*.5,.7,.07);return s.done()
def valley(n,snow=0.,trees=2600,peaks=True,village=True,x0=-130,x1=150,nearfine=True,vseed=2,pines=True):
    """the whole Kangra set behind the path. returns nothing; ground height = terr"""
    m=fieldm(snow);r=random.Random(4);lv=[(x0,x1,3.,240.,.85),(-900,900,-60,1700,9.)]
    for i,(a,b,c,d,st) in enumerate(lv):
        nx,ny=int((b-a)/st)+1,int((d-c)/st)+1;X,Y=np.meshgrid(np.linspace(a,b,nx),np.linspace(c,d,ny));Z,R_,F=terr(X,Y)
        if i:ins=(X>x0+10)&(X<x1-10)&(Y>-2)&(Y<230);Z=np.where(ins,Z-9.,Z);R_=R_*0
        rn=np.sin(F*12.9898+np.floor(X/17+.7*np.sin(F*3.1))*78.233)*43758.5;ce=rn-np.floor(rn);wd=S(Y+18*fb(X*.02,Y*.02,o=3,s=2),225,330);fastmesh('val%d'%i,np.stack([X,Y,Z],-1).reshape(-1,3),gridf(nx,ny),m,True,dict(ri=R_.ravel(),ce=ce.ravel(),wd=wd.ravel()))
    if pines:
        rg=np.random.default_rng(3);k=trees*2;x=rg.uniform(-420,460,k);y=45+900*rg.uniform(0,1,k)**1.1;dn=fb(x*.016,y*.016,o=4,s=3);ok=((y>230)&(dn>-.5))|((y<230)&(dn>.28)&(np.abs(x-VIL[0])+np.abs(y-VIL[1])*.7>34));x,y=x[ok][:trees],y[ok][:trees];z=terr(x,y)[0];v,f,hh=CH.conifer(5,9);s_=rg.uniform(6.,13.,len(x));a=rg.uniform(0,TAU,len(x));c,q=np.cos(a),np.sin(a);P=np.empty((len(x),len(v),3),np.float32);P[...,0]=x[:,None]+(v[:,0]*c[:,None]-v[:,1]*q[:,None])*s_[:,None];P[...,1]=y[:,None]+(v[:,0]*q[:,None]+v[:,1]*c[:,None])*s_[:,None];P[...,2]=z[:,None]-.3+v[:,2]*s_[:,None];fastmesh('pinesf',P.reshape(-1,3),(f[None]+(np.arange(len(x))*len(v))[:,None,None]).reshape(-1,3),CH.leafm(),False,dict(tn=np.repeat(rg.uniform(0,1,len(x)),len(v)),hh=np.tile(hh,len(x))))
        pr=leafy();P=[]
        for _ in range(110):
            X,Y=r.uniform(-60,80),r.uniform(20,215)
            if abs(X-VIL[0])+abs(Y-VIL[1])*.7>12:P.append((X,Y,float(terr(X,Y)[0])-.2))
        B.scatter(pr,P,'broad',.55,1.1,3);tf=gtufts() if not snow else [];P=[(r.uniform(-4,16),r.uniform(3.,24)) for _ in range(1500)];B.scatter(tf,[(a,b,float(terr(a,b)[0])-.03) for a,b in P],'rice',.6,1.15,5) if tf else None
    if village:vil(vseed,snow)
    if peaks:snowrange()
VIL=(13.,76.)
def leafy():
    """round broad trees of the lower hills: bright and dark green"""
    o=[]
    for i in range(3):o.append(C.tree(i,6.5,520,11,.62,.14,C.leafm('klf%d'%i,[('#1f5a2c','#46893a','#98c052'),('#1c4f34','#3b7c46','#7fb35a'),('#2c5f28','#639a36','#b4cc58')][i],.5)))
    return o
def snowrange(seed=6,H_=1750.,y0=1500.,name='dhaula'):
    """the Dhauladhar: a blue-grey wall with much snow right behind green hills"""
    if 'sr' not in M._G:
        st=26.;nx=int(11000/st);ny=int(5600/st);X,Y=np.meshgrid(np.linspace(-5500,5500,nx),np.linspace(y0,y0+5600,ny));wx=X+300*fb(X*.0006,Y*.0006,o=3,s=71);wy=Y+300*fb(X*.0006,Y*.0006,o=3,s=81);e=I.eroded(wx/2100+2.3,wy/2100+4.9,10,seed,.66);Z=60+H_*(e**1.25)*1.35*S(Y,y0,y0+2700)-60*(1-S(Y,y0,y0+500));M._G['sr']=(np.stack([X,Y,Z],-1).reshape(-1,3),gridf(nx,ny))
    v,f=M._G['sr'];s=Sh(name);p=s.pos();x,y,z=s.xyz(p);nz=s.xyz(s.g.outputs['Normal'])[2];big=s.noise(p,.0020,8,.6);fn=s.noise(p,.03,8,.66);c=s.ramp(fn,(.34,'#3a4a5c'),(.50,'#5d7286'),(.68,'#8fa3b2'));gr=s.ramp(fn,(.36,'#2b5340'),(.6,'#4c7a52'));c=s.mix((z+(big-.5)*500+(fn-.5)*200).ss(420.,300.),c,gr);sn=(z+(big-.5)*500+(fn-.5)*380).ss(430.,620.)*(nz+(fn-.5)*.5).ss(.50,.66);c=s.mix(sn,c,'#fbfdff');s.set(Base_Color=c,Roughness=.92-sn*.3,Specular_IOR_Level=.2);s.bump(fn*.8,.9,9.);return fastmesh(name,v,f,s.done())
def roofslate():
    return slatem('roofs',('#3f4e58','#5b6b74','#86959a'),bw=.5,bh=.42,ax=(1,0,0),ay=(0,.8,.6),moss=.25,jt=.8,bump=1.)
def khouse(seed=1,w=7.,d=4.6,snow=0.,hide=True,wall=None):
    """a hill house: stone foot, limewashed upper floor with a wooden gallery, heavy slate roof. front to -y, centre at the origin"""
    r=random.Random(seed);k=K();st=slatem('hst',('#7d8b90','#a2afb0','#c8d0cc'),bw=.5,bh=.16,moss=.15);wl=plasterm('hw%d'%(seed%3),[('#d8d6c6','#ecebdd','#faf9ee'),('#b9cfd2','#d0e2e2','#e6f2f0'),('#d6cfae','#e9e3c4','#f6f1d8')][seed%3]);wd=M.wood('hwd','#5f4630');dk=PL('hdk','#22282c',.9);rf=roofslate()
    k.add(B.box(0,0,-1.2,w,d,3.5),st);k.add(B.box(0,0,2.3,w-.1,d-.1,2.2),wl);k.add(B.box(0,-d/2-.55,2.25,w,1.15,.10),wd)
    for i in range(6):x=-w/2+.15+i*(w-.3)/5;k.add(B.box(x,-d/2-1.05,0.,.12,.12,4.5),wd)
    k.add(B.box(0,-d/2-1.05,3.05,w,.06,.08),wd)
    for i in range(22):k.add(B.box(-w/2+.2+i*(w-.4)/21,-d/2-1.05,2.35,.05,.04,.70),wd)
    for x in(-w*.28,w*.28):k.add(B.box(x,-d/2-.01,2.75,.9,.10,1.1),dk);k.add(B.box(x,-d/2+.02,2.68,1.06,.06,1.24),wd)
    k.add(B.box(0,-d/2-.01,2.33,.95,.10,1.85),PL('hdoor%d'%(seed%3),('#3f7f86','#4f7a4a','#3d5f8a')[seed%3],.7));k.add(B.box(-w*.2,-d/2-.01,.1,1.1,.08,1.7),dk)
    y0,y1,zr,ze=-d/2-1.5,d/2+.6,6.6,4.35;ym=-.4;X0,X1=-w/2-.55,w/2+.55
    for a,b in(((y0,ze),(ym,zr)),((ym,zr),(y1,ze))):
        v=[(X0,a[0],a[1]),(X1,a[0],a[1]),(X1,b[0],b[1]),(X0,b[0],b[1])];v+=[(x,y,z-.16) for x,y,z in v];k.add((v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]),rf)
    for x in(-w/2+.05,w/2-.05):k.add(([(x,-d/2,4.4),(x,d/2,4.4),(x,ym,6.45)],[(0,1,2),(2,1,0)]),wl)
    if snow:
        sn=PL('hsnow','#f2f6fb',.8)
        for a,b in(((y0-.03,ze),(ym,zr)),((ym,zr),(y1+.03,ze))):v=[(X0-.04,a[0],a[1]+.02),(X1+.04,a[0],a[1]+.02),(X1+.04,b[0],b[1]+.02),(X0-.04,b[0],b[1]+.02)];v+=[(x,y,z+.22) for x,y,z in v];k.add((v,[(7,6,5,4)[::-1],(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]),sn)
    o=k.build('khouse%d'%seed);return B._hide(o) if hide else o
def vil(seed=2,snow=0.,k=15,c=None,R=26.):
    """a village of slate roofs, terrace over terrace, in the opposite slope"""
    c=c or VIL;r=random.Random(seed);pr=[khouse(i,6.5+i*.5,4.6,snow) for i in range(4)];P=[];L_=[]
    for row in range(4):
        for j in range(4):
            x=c[0]-17+j*11.6+(row%2)*5.6+r.uniform(-1.2,1.2);y=c[1]-9+row*15+r.uniform(-1,1);L_.append((x,y))
    for i,(x,y) in enumerate(L_[:k]):
        o=B.link(bpy.data.objects.new('vh',pr[i%4].data));o.location=(x,y,float(terr(x,y-1.5)[0])+.1);o.rotation_euler.z=r.uniform(-.22,.22)
def pathset(n,play=None,size=None,x0=-9.,x1=.9,hh=2.95,y=1.2,ox=None,grass=True,near=True,nowall=False):
    """the hill path: paved with slate, a dry slate wall on its inner side that ends at x1, where the valley opens"""
    ox=-7.1 if ox is None else ox
    if not nowall:
        nx,nz=int((x1-x0)/.05)+1,int(hh/.05)+1;X,Z=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(-.1,hh,nz));rw=np.floor(Z/.105+.0);rel=.030*np.abs(fb(X*2.2,rw*3.7,o=2,s=3))+.05*np.abs(fb(X*.5,Z*.5,o=3,s=4));m=slatem('slw',play=play,n=n,o=(ox,y,0),size=size);ms=slatem('slw2');fastmesh('wall',np.stack([X,y-rel,Z],-1).reshape(-1,3),gridf(nx,nz),m,True);q=K();q.add(B.box(x1-.02,y+.42,-2.5,.06,.9,hh+2.5),ms);r=random.Random(5);x=x0
        q.add(B.box((x0+x1)/2,y+.45,hh-.5,x1-x0,.8,.48),ms)
        while x<x1:w=r.uniform(.45,.85);q.add(B.xf(B.box(0,0,hh-.02+r.uniform(-.01,.02),min(w,x1+.06-x)*.98,1.0,r.uniform(.06,.09)),(x+min(w,x1+.06-x)/2,y+.36,0),r.uniform(-.03,.03)),ms);x+=w
        q.build('wcap')
        # the shoulder behind the wall: grass, a tree or two
        X,Y=np.meshgrid(np.linspace(x0-4,x1-.3,40),np.linspace(y+.3,y+9,30));fastmesh('bk',np.stack([X,Y,hh-.05+.10*fb(X*.6,Y*.6,o=3,s=2)+.05*(Y-y)-3.5*S(Y,y+4.5,y+9)],-1).reshape(-1,3),gridf(40,30),B.ground('grs',('#3f7a34','#62a043','#94c155'),.9,.7,.06),True)
    fl=slatem('path',('#74858e','#98a8ae','#c3cdcd'),bw=.62,bh=.46,ax=(1,0,0),ay=(0,1,0),moss=.55,jt=.9,bump=.6);X,Y=np.meshgrid(np.linspace(-16,22,150),np.linspace(-9,3.4,70));ed=S(Y,1.9,3.3)*S(X,x1-.4 if not nowall else -40,x1+.4 if not nowall else -39);fastmesh('path',np.stack([X,Y,-.02+.012*fb(X*1.1,Y*1.1,o=3,s=4)-3.5*ed*S(Y,2.2,3.4)],-1).reshape(-1,3),gridf(150,70),fl,True)
    if grass:
        r=random.Random(7);tf=gtufts();P=[(r.uniform(x0,x1),y-.06-r.uniform(0,.10),0) for _ in range(150)]+[(r.uniform(x0,x1-.1),y+r.uniform(.0,.7),hh+.05) for _ in range(170)]+[(r.uniform(x1,12),r.uniform(1.75,2.3),-.02) for _ in range(300)]+[(r.uniform(-8,8),r.uniform(-4.2,-2.9),-.01) for _ in range(0 if nowall else 30)];B.scatter(tf,[p for p in P if nowall is False or p[2]<1],'tuft',.45,1.05,2)
    if near:
        fe=[C.fern(i,.5) for i in range(2)];B.scatter(fe,[(r_,y+.25,hh+.04) for r_ in(-5.6,-4.1,-2.9,-.9,.3)]+[(1.35,1.9,-.1),(2.6,2.1,-.2),(3.9,2.,-.2)],'ferns',.7,1.1,4) if not nowall else None
def gtufts():
    o=B.tufts(5)
    for i,c in enumerate(('#4a8a38','#6fa944','#8fbf52')):
        m=B._M.get('blade%d'%i)
        if m:m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=B.rgb(c)
    return o
def pinenear(pts,seed=3):
    """tall blue pines near the camera"""
    for i,q in enumerate(pts):o=CH.bigpine(q[3],seed+i);o.location=q[:3]
def paintline(name,pts,w,n,front,col='#f0a41c'):
    """a painted line that grows along the ground: front(t) in metres"""
    o=D.ribbon(name,pts,w,None,.05,3) if 0 else None;P=np.array([tuple(p) for p in pts],float);t=np.gradient(P,axis=0);t[:,2]=0;t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;sd=np.stack([t[:,1],-t[:,0],0*t[:,0]],1);u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];s=Sh(name+'m');uu,vv=s.attr('u'),s.attr('v');fr=s.val('front',0.);e=vv.abs();c=s.mix(e.ss(.62,.72),col,'#241408');s.set(Base_Color=c,Roughness=.8,Emission_Color=c,Emission_Strength=.25,Alpha=uu.lt(fr));m=s.done();keyval(m,'front',[(i,front((i-1)/24)) for i in range(1,n+2)]);W=np.broadcast_to(np.asarray(w,float),(len(P),));v=np.concatenate([P+sd*(W[:,None]*k) for k in(-.5,-.17,.17,.5)]);L=len(P);f=np.concatenate([np.stack([np.arange(L-1)+k*L,np.arange(1,L)+k*L,np.arange(1,L)+(k+1)*L,np.arange(L-1)+(k+1)*L],1) for k in range(3)]);return fastmesh(name,v,f,m,True,dict(u=np.tile(u,4),v=np.repeat([-1.,-.33,.33,1.],L)))
# =====================================================================  rooms, river, road
def shelf(n_,x,y,z,w=2.4,rows=3,seed=1,dy=.34,rz=0.,gap=.34,skip=()):
    """a wooden rack with stacks of registers, ends towards us: all deep red"""
    R=empty('shelf');k=K();wd=M.wood('shw','#6a5238');r=random.Random(seed)
    for j in range(rows+1):k.add(B.box(0,0,j*gap,w,dy+.06,.03),wd)
    for x_ in(-w/2,0,w/2):k.add(B.box(x_,0,-.0,.05,dy+.06,rows*gap+.03),wd)
    o=k.build('shelfw');o.parent=R;b=bahi(1.,'bsh',False);B._hide(b);i=0
    for j in range(rows):
        x_=-w/2+.15
        while x_<w/2-.10:
            if abs(x_)<.13:x_=.15
            m=r.choice((3,4,4,5))
            for q in range(m):
                if (j,i) in skip:continue
                c=B.link(bpy.data.objects.new('bs',b.data));c.parent=R;c.location=(x_+r.uniform(-.006,.006),r.uniform(-.03,.01),.03+j*gap+q*.057);c.rotation_euler.z=math.pi/2+r.uniform(-.04,.04)
            i+=1;x_+=.255
    R.location=(x,y,z);R.rotation_euler.z=math.radians(rz);return R
def pile(x,y,z,k,rz=0.,seed=1,s=1.):
    """a pile of registers on the floor"""
    r=random.Random(seed);b=bahi(s,'bp%d'%seed,False);b.location=(x,y,z);b.rotation_euler.z=math.radians(rz)
    for i in range(1,k):o=B.link(bpy.data.objects.new('bpp',b.data));o.location=(x+r.uniform(-.015,.015),y+r.uniform(-.015,.015),z+i*.056*s);o.rotation_euler.z=math.radians(rz+r.uniform(-7,7));o.scale=(s,)*3
    return z+k*.056*s
def veranda(n,w=7.,cols=('#58a598','#7cc2b2','#a3d8c8'),y=1.6,play=None,garden=True):
    """a priests' house at Kurukshetra: a cool sea-green room wall, open on the left to trees and a tank, wooden pillars, racks of registers"""
    wl=plasterm('verw',cols);m=slatem('verf',('#8fa0a2','#aebcba','#ced8d2'),bw=.8,bh=.8,ax=(1,0,0),ay=(0,1,0),moss=0.,jt=.5,bump=.3,rough=.45);k=K();k.add(B.box(1.2,y+.1,0,w-1.4,.2,3.3),wl);k.add(B.box(w/2+.4,-1.5,0,.2,7,3.3),wl);wd=M.wood('vwd','#5a4430')
    for x in(-2.15,):
        for yy in(-2.2,1.5):k.add(B.lathe(x,yy,[(.16,0),(.16,.20),(.10,.28),(.095,2.5),(.15,2.66),(.16,2.95)],12),wd)
    k.add(B.box(-2.15,-.6,2.95,.24,7,.22),wd)
    for i in range(9):k.add(B.box(.8,-3.4+i*.62,3.1,w,.10,.14),wd)
    k.add(B.box(.8,-.8,3.24,w+.4,7,.08),PL('vceil','#8fa69c',.9));k.build('verk');fastmesh('verf',np.array([(-3.0,-6,0),(5,-6,0),(5,y,0),(-3.0,y,0)],float),np.array([(0,1,2,3)]),m,False);q=K();q.add(B.box(-3.15,-2,-.5,.35,8,.5),m);q.build('verst')
    if garden:
        X,Y=np.meshgrid(np.linspace(-60,20,60),np.linspace(-8,90,60));fastmesh('gard',np.stack([X,Y,-.5+.15*fb(X*.2,Y*.2,o=3,s=1)],-1).reshape(-1,3),gridf(60,60),B.ground('gardm',('#3f7a34','#69a545','#a3c75c'),.5,.6,.05),True);J.water(n,-.38,120,14,26,'gtank',.2,deep='#1f6a70',mid='#3f9a98',lo='#8fcfc6',foam=.05);k=K();st=slatem('gst',('#a9b6b8','#c8d2d0','#e2e8e2'),bw=1.2,bh=.25,moss=.1)
        for i in range(4):k.add(B.box(-30,26+i*.5,-.45+i*.25,80,.5,.25),st)
        k.build('gsteps');pr=leafy();r=random.Random(2);B.scatter(pr,[(r.uniform(-34,-4),r.uniform(6,12),-.5) for _ in range(5)]+[(r.uniform(-60,10),r.uniform(31,60),.4) for _ in range(26)],'gt',.7,1.25,3);shikhara(-12,40,.5,1.);shikhara(-24,46,.5,.8)
def shikhara(x,y,z,s=1.,col=('#cfdada','#e6eeea','#fafcf6')):
    """a plain pale temple tower with a small flag"""
    k=K();w=plasterm('shik',col);pr=[(1.9,0),(1.9,2.4),(2.2,2.5),(2.2,2.8),(1.8,2.9),(1.75,4.2),(1.5,6.2),(1.05,8.2),(.6,9.4),(.75,9.5),(.75,9.8),(.35,10.),(.08,10.8)];k.add(B.lathe(0,0,pr,8,math.pi/8),w);k.add(B.box(0,-2.,0,2.6,2.2,3.),w)
    for i in range(8):a=i*TAU/8;k.add(B.lathe(math.cos(a)*1.72,math.sin(a)*1.72,[(.42,2.9),(.40,4.6),(.24,5.6),(.05,6.2)],6),w)
    k.add(B.tube((0,0,10.7),(0,0,12.3),.04,n=6),PL('shp','#c9a24a',.4,.7));k.add(([(0,0,12.2),(1.1,.1,11.95),(0,0,11.6)],[(0,1,2),(2,1,0)]),PL('shf','#f09a2a',.8));k.add(B.box(0,-3.12,0,1.,.05,2.),PL('hdk','#22282c',.9));o=k.build('shik');o.location=(x,y,z);o.scale=(s,)*3;return o
def ghat(n,steps=11,w=30.,y0=.0,rise=.17,run_=.42,cols=('#9fb0b6','#c0ced0','#dfe8e4'),far=True,water_=True,z0=None,flow=.9,town=True,rough=.5):
    """river steps that go down from us (y=y0, z=0) to the water (+y); on the far side of the river a low town and hills"""
    k=K();m=slatem('ghm',cols,bw=1.1,bh=rise,moss=.12,jt=.5,bump=.35,rough=rough);mt=slatem('ghmt',cols,bw=1.1,bh=run_,ax=(1,0,0),ay=(0,1,0),moss=.08,jt=.5,bump=.3,rough=rough)
    for i in range(steps):
        z=-i*rise;y=y0+i*run_;k.add(([(-w/2,y-(6. if i==0 else 0),z),(w/2,y-(6. if i==0 else 0),z),(w/2,y+run_,z),(-w/2,y+run_,z)],[(0,1,2,3)]),mt);k.add(([(-w/2,y+run_,z-rise),(w/2,y+run_,z-rise),(w/2,y+run_,z),(-w/2,y+run_,z)],[(0,3,2,1)]),m)
    k.build('ghat');zw=-(steps-3)*rise-.06
    if water_:J.water(n,zw,300,y0+(steps-3)*run_+.3-2.,700,'ghw',flow,deep='#2a7f86',mid='#5fb3b2',lo='#b2dfda',foam=.45)
    if far:
        q=K();q.add(B.box(0,64,zw-.5,160,3,2.2),m)
        for i in range(5):q.add(B.box(0,62.5-i*.5,zw-.2,160,.5,1.6-i*.32),m)
        q.build('fbank')
        if town:
            r=random.Random(3);q=K()
            for i in range(26):
                x=-62+i*4.9+r.uniform(-1,1);h_=r.uniform(4,9);c=plasterm('tw%d'%(i%3),[('#c9d8da','#e0ebe9','#f4f9f5'),('#a9c6ce','#c2d9dd','#dcecec'),('#d6d8c0','#e8ead4','#f8f8e8')][i%3]);q.add(B.box(x,70+r.uniform(-1,2),zw+1.5,r.uniform(3.6,5.2),6,h_),c)
                for a in(-1,0,1):
                    for b in range(int(h_/2.6)):q.add(B.box(x+a*1.1,66.3,zw+2.6+b*2.5,.6,.9,1.1),PL('hdk2','#3d5560',.9))
            q.build('town')
            for x,s_ in((-9,1.3),(4,1.7),(21,1.2),(-27,1.1)):shikhara(x,68,zw+1.6,s_)
        pr=leafy();r=random.Random(6);B.scatter(pr,[(r.uniform(-90,90),80+r.uniform(0,14),zw+2) for _ in range(60)],'gtr',1.,1.7,2);J.hillsfar(520,150,6,('#2f6a4a','#4f8a5c','#7fb07a'),w=1700,name='gh1',k=7.);J.hillsfar(1100,330,9,('#4f86a0','#77a8bc','#a6cbd6'),w=3200,name='gh2',k=8.,sharp=1.2)
    return zw
def bus(n=100,s=1.):
    """a round-nosed hill bus of the 1960s: blue-grey and cream, luggage on the roof. front to -y; wheels on z=0"""
    R=empty('bus');k=K();bl=PL('busb','#2f6f86',.35,.1);cr=PL('busc','#f0e8d0',.4);gl=PL('busg','#26363e',.12);bk=PL('tyre','#1c1c1e',.9);ch=PL('chrome','#c9d2d4',.25,.9);n_=14
    L,W=6.4,2.15
    def ring(z0,z1,inn,mat,f0=0.,r_=.55):
        p=[];w=W/2-inn;l=L/2-inn
        for a in range(4):
            cx,cy=((w-r_,-l+r_),(w-r_,l-r_),(-w+r_,l-r_),(-w+r_,-l+r_))[a]
            for i in range(n_+1):t=-math.pi/2+a*math.pi/2+i/n_*math.pi/2;p.append((cx+r_*math.cos(t),cy+r_*math.sin(t)))
        m=len(p);v=[(x,y,z0) for x,y in p]+[(x,y,z1) for x,y in p];k.add((v,[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)]+[tuple(range(m))[::-1],tuple(range(m,2*m))]),mat)
    ring(.45,1.35,0,bl);ring(1.35,1.42,-.01,ch);ring(1.42,2.10,.03,gl);ring(2.10,2.42,0,cr);ring(2.42,2.55,.16,cr)
    for y in np.linspace(-2.1,2.3,6):
        for e in(-1,1):k.add(B.box(e*(W/2-.02),y,1.40,.05,.10,.72),cr)
    k.add(B.box(0,-L/2+.02,1.40,.08,.06,.72),cr)
    for e in(-1,1):
        k.add(B.ball(e*.68,-L/2-.02,.92,.16,.09,.16,16,10),PL('lampg','#f4ecd0',.1));k.add(B.box(e*.35,-L/2-.02,.62,.5,.04,.05),ch)
        for y in(-2.1,1.9):v,f=B.lathe(0,0,[(.46,-.14),(.50,-.10),(.50,.10),(.46,.14)],22);k.add(([(e*(W/2-.10)+z,y+x_,.50+y_) for x_,y_,z in v],f),bk);v,f=B.lathe(0,0,[(.22,-.16),(.20,.16)],16);k.add(([(e*(W/2-.10)+z,y+x_,.50+y_) for x_,y_,z in v],f),ch)
    k.add(B.box(0,-L/2-.06,.45,2.1,.10,.16),ch);r=random.Random(3)
    for i in range(9):k.add(B.box(r.uniform(-.55,.55),-1.6+i*.45,2.55,r.uniform(.5,.8),.40,r.uniform(.2,.42)),PL('lug%d'%(i%4),('#5f7f4a','#c79544','#7d93a6','#8a7458')[i%4],.85))
    o=k.build('busb');o.parent=R;R.scale=(s,)*3;return R
def paperstack(x,y,z,k=12,w=.24,d=.33,seed=1,col='#e9e2cc'):
    r=random.Random(seed);q=K()
    for i in range(k):q.add(B.xf(B.box(0,0,i*.006,w,d,.005),(x,y,z),r.uniform(-.06,.06)),PL('pst%d'%(i%3),('#efe8d2','#ddd6c0','#f6f0de')[i%3],.9))
    return q.build('pstack')
def filef(col='#8fa48a',name='file'):
    """an office file: grey-green boards, white tape, papers inside. hinge along y at x=-.12; returns (bottom, lid)"""
    k=K();c=PL('file'+col,col,.8);k.add(B.box(0,0,0,.25,.34,.004),c);r=random.Random(2)
    for i in range(7):k.add(B.xf(B.box(0,0,.004+i*.0022,.215,.31,.002),(0,0,0),r.uniform(-.03,.03)),PL('pst%d'%(i%3),('#efe8d2','#ddd6c0','#f6f0de')[i%3],.9))
    a=k.build(name);k=K();k.add(B.box(.125,0,0,.25,.34,.004),c);k.add(B.box(.125,-.0,.004,.10,.07,.001),PL('flab','#f0ead6',.9));l=k.build(name+'lid');l.parent=a;l.location=(-.125,0,.022);return a,l
def table2(w=1.5,d=.8,h=.76,col='#6f5f48'):return M.table(w,d,h,col)
def paintjar(x,y,z):
    k=K()
    for i,c in enumerate(('#2f6fb0','#e2a72e','#3d8a4c')):k.add(B.lathe(x+i*.075,y+.01*(i%2),[(.022,z),(.030,z+.006),(.032,z+.022),(.029,z+.024),(.026,z+.014),(.0,z+.013)],18),PL('shell%d'%i,'#e8e2d4',.5));k.add(B.ball(x+i*.075,y+.01*(i%2),z+.014,.025,.025,.006,14,6),PL('pnt%d'%i,c,.35))
    return k.build('jars',True)
def glassm():
    m=PL('glas','#cfe6e6',.06);b=m.node_tree.nodes['Principled BSDF'];b.inputs['Alpha'].default_value=.34;m.surface_render_method='BLENDED';return m
def tumbler(name='tglass',tea='#a8642c'):
    """small tea glass with a little tea left"""
    k=K();k.add(B.lathe(0,0,[(.021,0),(.0235,.002),(.030,.082),(.0285,.082),(.0225,.006)],22),glassm());k.add(B.lathe(0,0,[(.0228,.006),(.0246,.022),(.001,.022)],20),PL('tea'+tea,tea,.3));return k.build(name,True)
def camera60(name='cam60'):
    """a small folding-age camera, black and metal; the lens looks to -y, origin in the middle"""
    k=K();b=PL('camb','#1e1f22',.6);m=PL('chrome','#c9d2d4',.25,.9);k.add(B.box(0,0,-.040,.135,.038,.062),b);k.add(B.box(0,0,.022,.135,.036,.018),m);k.add(B.box(0,0,.040,.040,.030,.012),m)
    v,f=B.lathe(0,0,[(.026,0),(.026,.020),(.022,.022),(.022,.036),(.018,.037),(.014,.030),(.001,.030)],26);k.add(([(x,-.019-z,y-.008) for x,y,z in v],f),m);v,f=B.lathe(0,0,[(.0135,.0305),(.0001,.0325)],20);k.add(([(x,-.019-z,y-.008) for x,y,z in v],f),PL('lens','#1a3550',.05))
    for x in(-.045,.045):k.add(B.lathe(x,0,[(.011,.040),(.011,.048),(.009,.050)],14),m)
    return k.build(name,True)
def urn(name='urn'):
    """a covered brass urn with a white cloth tied over the lid; origin at the bottom"""
    k=K();b=PL('urnb','#c9973c',.28,.9);w=PL('urnw','#f4efe2',.9,bump=.5,scale=60);k.add(B.lathe(0,0,[(.045,0),(.060,.006),(.095,.050),(.112,.105),(.100,.155),(.066,.185),(.060,.196)],34),b);v,f=B.lathe(0,0,[(.088,.176),(.078,.190),(.070,.206),(.060,.222),(.034,.240),(.012,.248),(.001,.249)],40);v=[(x*(1+.06*math.sin(9*math.atan2(y,x))*(z<.20)),y*(1+.06*math.sin(9*math.atan2(y,x))*(z<.20)),z) for x,y,z in v];k.add((v,f),w);k.add(([(x,y,z+.200) for x,y,z in D.torus(.0735,.0045,40,6)[0]],D.torus(.0735,.0045,40,6)[1]),PL('urnc','#e2ac3a',.8));return k.build(name,True)
def lampobj(name='olamp',e=18,glow_=4.):
    """a small oil lamp with a glass chimney"""
    R=empty(name);k=K();b=PL('urnb','#c9973c',.28,.9);k.add(B.lathe(0,0,[(.060,0),(.062,.008),(.030,.020),(.052,.050),(.056,.075),(.036,.092),(.030,.104)],26),b);o=k.build(name+'b',True);o.parent=R;f=B.mesh(name+'f',*B.ball(0,0,.145,.011,.011,.030,12,10),PL('noairfl2','#ffc46a',.5,emit=glow_),True);f.parent=R;f.visible_shadow=False;l=warm((0,0,.17),e,.03);l.parent=R;return R,l
