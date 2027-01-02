"""Chunar 1849, Maharani Jind Kaur walks out of the fort dressed as her seamstress: every model of the film. 1 unit = 1 m, z up. Second film of the "living shadow" style (STYLE.md).
Solid = what happened; the coloured shadow = a picture sequence made by engine/chhaya/jindan.html and multiplied into the colour of a real purdah, stone, ground, sail or mist (stonem, purdah, mistwall).
Artist's guesses: all faces and clothes (no likeness of any portrait), the rooms, the yards and gates, the dooly. The crown exists only in the shadow.
Colour world: honey sandstone and April glare against the pale green Ganga, later river mist and blue hills. People wear quiet colours; vermilion, turmeric, plum and leaf green belong to the shadow."""
import sys,os,math,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,dholavira as D,nainsingh as M,canebridge as C,people as H,kaudi as KD
from lib import V
from mathutils import Matrix,Quaternion
from people import A3,Op,ell,Part,CLOTH,GOLD,shell,cloth,torso,limbs,skirt,skirtW,rgb,mix,ss,cap as Cp,sash as _sash
from dholavira import K,Sh,N,keyval,fastmesh,gridf,fb,sweep,smooth,TAU,key,act,lean,local,kneel,Rx,Ry,Rz,S01
from nainsingh import man,walk,give,put,chest,fist,grip,palm,expr,person,empty
from kaudi import crossleg,stool,pinch,press,grips,fine,tip
PL=B.plain;HERE=os.path.dirname(os.path.abspath(__file__));ART=os.environ.get('ARTJ') or os.path.join(HERE,'chhaya_art_jindan')
S=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
# the same numbers as SIZE in jindan.html: metres wide, metres high
PLAY=dict(s01=(8,3.6),s02=(8,3.6),s03=(8,3.6),s04=(2.4,2.4),s05=(4.4,4.4),s06=(5,3.6),s08=(14,14),s10=(4.4,3.2),s11=(3,3),s13=(5.4,4.4),s14=(4.4,4.6),s15=(5,4.4),s16=(5,3.8),s17=(4.6,4.4),s18=(6,4),s19=(16,11),s20=(4.4,3.2),s21=(4.4,3.2),s22=(4.4,3.2),s23=(6,3.4),s24=(3.4,3.4),s25=(60,36),s27=(5.4,4.2),s28=(4.4,3.2),s29=(5,3.2),s30=(6,3.6))
# =====================================================================  people
def dress_jd(kind,s,L,body,ops,lod):
    """cut 'w': long shirt over a wide skirt (women, all quiet cloth). 'sep': sepoy of the Company, madder coatee, white cross belts, white trousers. 'off': British officer in the white summer jacket, dark trousers, sash. 'frock': dark frock coat of 1861"""
    out=[];hide=[];b=s.b;sd=L['seed']*1.7;to=torso(s);lb=limbs(s);T=lambda p,x:(p[0]*x,p[1],p[2]);f=(s.wr-s.el).normalized();cut=L['cut'];rc,tr=rgb(L['robe']),rgb(L['trim'])
    def add(o,lo,hi,colf,Wf,h=.0060,c_=True):
        v,q=cloth(o,lo,hi,h,lod);c=colf(v) if callable(colf) else np.tile(rgb(colf),(len(v),1));out.append(Part(v,q,CLOTH,np.clip(c,0,1).astype(np.float32),Wf(v,q)))
        if c_:hide.append(o)
    one=lambda v,bn:s.one(len(v),bn);tW=lambda v,q:s.weights(v,q,it=8,only=('hips','spine','chest','clav','neck','uparm','fore'))
    nk=lambda X,Y,Z:-(np.sqrt(X**2+(Y-.006)**2+((Z-(1.478 if cut!='w' else 1.462))*.88)**2)-(.056 if cut!='w' else .068))
    wrist=lambda X,Y,Z:np.where(np.abs(X)>.25,(np.abs(X)-s.wr.x)*f.x+(Y-s.wr.y)*f.y+(Z-s.wr.z)*f.z-.004,-.1);ex=[]
    for x in(1,-1):ex+=[Cp(T(s.sh,x),T(s.el,x),.055*b,.048*b,k=.03),Cp(T(s.el,x),T(s.wr,x),.047*b,.039*b,k=.03)]
    fold=lambda X,Y,Z:-.0032*np.sin(Z*48+X*30+2*np.sin(X*14+sd)+Y*24)*np.exp(-((Z-1.03)/.12)**2)*(np.abs(X)<.20)-.0013*np.sin((np.abs(X)*.6-Z*.8)*70+sd)*(np.abs(X)>.22);al=to+lb[0:4]+lb[8:12]+ex
    weave=lambda v,c:np.tile(c,(len(v),1))*(1+.07*np.sin(v[:,2:3]*420)*np.sin(v[:,0:1]*400))
    if cut!='w':
        o=[ell((0,.008,.94),(.150*b,.118*b,.10),k=.05),ell((0,.010,.865),(.075,.085,.065),k=.05)]+[ell((.062*x,.064,.90),(.084*b,.082*b,.090),k=.03) for x in(1,-1)]
        for x in(1,-1):o+=[Cp(T(s.hip,x),T(s.kn,x),.096*b,.070*b,k=.03),Cp(T(s.kn,x),T(s.an-V((0,0,.02)),x),.068*b,.060,k=.03)]
        lo,hi=A3(-.26,-.2,.055),A3(.26,.2,1.02);o+=[Op('d',lambda X,Y,Z:-.0032*np.sin(Z*95+X*34+3*np.sin(Y*20))*(np.exp(-((Z-.47)/.10)**2)+np.exp(-((Z-.12)/.07)**2)*1.4),lo,hi),Op('i',lambda X,Y,Z:np.maximum(.062-Z,Z-1.0),lo,hi,.004)];pc=rgb(L['pants']);st=L.get('stripe_')
        add(o,lo,hi,lambda v:mix(weave(v,pc),rgb(st),((np.abs(v[:,0])>.128+.02*ss(v[:,2],.2,.9))&(np.abs(v[:,1])<.016))*1.) if st else weave(v,pc),lambda v,q:s.weights(v,q,it=10,soft=.02,only=('hips','thigh','shin')))
        out.append(H.shoes(s,L.get('boot','#1d1714'),lod,'#120e0c'));hide.append([Op('u',lambda X,Y,Z:Z-.105,None,None,.001)])
    if cut in('sep','off'):
        zb=.905 if cut=='sep' else .93;e2=ex+[ell((0,.008,.96),(.162*b,.134*b,.14),k=.06)];cu=rgb(L.get('cuff',L['trim']));br=rgb('#d9a441')
        q1=lambda v:v[:,0]*math.cos(.66)-(v[:,2]-1.185)*math.sin(.66);q2=lambda v:-v[:,0]*math.cos(.66)-(v[:,2]-1.185)*math.sin(.66)
        def cf(v):
            x,y,z=v[:,0],v[:,1],v[:,2];c=weave(v,rc);w=wrist(x,y,z);c=mix(c,cu,(w>-.058)*1.);c=mix(c,tr,(nk(x,y,z)>-.030)*1.)
            bt=(y<-.03)&(np.abs(x)<.012)
            if cut=='sep':
                c=mix(c,tr,((np.abs(x)<.019)&(y<-.02))*1.)
                for zz in np.arange(1.0,1.38,.055):c=mix(c,tr,((np.abs(z-zz)<.0055)&(np.abs(x)<.058)&(y<-.02))*1.)
                m=(np.abs(x)<.172);wh=rgb('#f3ecdd');c=mix(c,wh,((np.abs(q1(v))<.026)&m)*1.);c=mix(c,wh,((np.abs(q2(v))<.026)&m)*1.);c=mix(c,br,((np.hypot(x,z-1.185)<.026)&(y<-.02))*1.)
                if L.get('chev'):
                    for k in range(3):c=mix(c,rgb('#f0e6cf'),((np.abs((z-1.262+k*.020)+.55*np.abs(np.abs(x)-.262))<.0058)&(np.abs(np.abs(x)-.262)<.046)&(np.abs(x)>.20)&(y<.03))*1.)
            else:
                for zz in np.arange(1.02,1.38,.060):c=mix(c,br,((np.hypot(x,z-zz)<.0095)&(y<-.02))*1.)
                c=mix(c,rc*.78,((np.abs(np.abs(x)-.014)<.0022)&(y<-.02))*1.)
            return c
        add(shell(to+lb[0:4]+lb[8:12]+e2,.0145,[lambda X,Y,Z:zb-Z,wrist,nk],fold,.005),A3(-.62,-.24,zb-.03),A3(.62,.24,1.50),cf,tW,.0048)
        if L.get('belt'):o,lo,hi=_sash(s,.985,.036 if cut=='off' else .030,.040,sd);add(o,lo,hi,L['belt'],lambda v,q:s.weights(v,q,it=8,soft=.03,only=('hips','spine')),.005)
        if L.get('chev') or cut=='off':
            for T_ in(H.tail(s,rgb(L['belt']),x0=.105,w=.030,L=.30,seed=sd),H.tail(s,rgb(L['belt'])*.85,x0=.085,w=.024,L=.22,seed=sd+2)):T_.v[:,1]+=.012;out.append(T_)
        if L.get('hat_'):out+=caps(s,L,lod)
    if cut=='frock':
        zb=.62;e2=ex+[ell((0,.008,.80),(.178*b,.152*b,.30),k=.08)]
        def cf(v):
            x,y,z=v[:,0],v[:,1],v[:,2];c=weave(v,rc);op=.012+.055*ss(z,1.16,1.40);c=mix(c,rgb('#efe6d6'),((np.abs(x)<op)&(y<-.02)&(z>1.16))*1.);c=mix(c,tr,((np.abs(np.abs(x)-op-.012)<.013)&(y<-.02)&(z>1.16))*1.)
            for zz in(1.12,1.05,.98):c=mix(c,rgb('#c9a45a'),((np.hypot(x-.03,z-zz)<.009)&(y<-.02))*1.)
            return c
        add(shell(to+lb[0:4]+lb[8:12]+e2,.018,[lambda X,Y,Z:zb-Z,wrist,nk],fold,.005),A3(-.64,-.27,zb-.03),A3(.64,.27,1.50),cf,tW,.0056);p=out[-1];q=((1-ss(p.v[:,2],.84,.98))*(np.abs(p.v[:,0])<.26))[:,None];p.W=(p.W*(1-q)+skirtW(s,p.v)*q).astype(np.float32)
        v,q=H.ring((0,.010,1.446),(0,-.25,1),.062,.018,36,10);out.append(Part(v,q,CLOTH,np.tile(rgb(L.get('neck','#7a2434')),(len(v),1)).astype(np.float32),one(v,{'neck':.5,'chest':.5})))
    if cut=='w' and L.get('floor'):
        add(shell(al,.011,[lambda X,Y,Z:.945-Z,wrist,nk],fold,.005),A3(-.62,-.24,.92),A3(.62,.24,1.50),lambda v:mix(weave(v,rc),tr,((wrist(v[:,0],v[:,1],v[:,2])>-.020)|((np.abs(v[:,0])<.008)&(v[:,1]<-.03)&(v[:,2]>1.24)))*1.),tW)
    elif cut=='w':
        hem=L.get('hem',.045);sk=rgb(L['skirt_']);o,lo,hi=skirt(s,hem,.215,1.0,sd,.25);add(o,lo,hi,lambda v:mix(weave(v,sk),tr*.9,((v[:,2]<hem+.030)&(v[:,2]>hem+.010))*1.),lambda v,q:skirtW(s,v),.0068)
        k2=L.get('knee',.50);o,lo,hi=skirt(s,k2,.200,.75,sd+2,.2);o2=[H.grp(o,k=.004,grow=.010),Op('i',lambda X,Y,Z:np.maximum(k2-Z,Z-1.0),lo,hi,.004)];add(o2,lo,hi,lambda v:mix(weave(v,rc),tr,(v[:,2]<k2+.018)*1.),lambda v,q:skirtW(s,v),.0068,False)
        add(shell(al,.011,[lambda X,Y,Z:.945-Z,wrist,nk],fold,.005),A3(-.62,-.24,.92),A3(.62,.24,1.50),lambda v:mix(weave(v,rc),tr,((wrist(v[:,0],v[:,1],v[:,2])>-.020)|(nk(v[:,0],v[:,1],v[:,2])>-.014)|((np.abs(v[:,0])<.008)&(v[:,1]<-.03)&(v[:,2]>1.24)))*1.),tW)
        out.append(H.shoes(s,L.get('boot','#7a4a2c'),lod,'#4a2c1a'));hide.append([Op('u',lambda X,Y,Z:Z-.105,None,None,.001)])
    return out,hide
def _turned(s,pr,cols,mat=CLOTH,back=.05,n=44,w=1.10):
    a=np.arange(n)*TAU/n;v=np.array([[math.cos(q)*r,.014+math.sin(q)*r*w,z-back*math.sin(q)*r] for r,z in pr for q in a]);return Part(v,gridf(n,len(pr),True),mat,np.repeat(np.array(cols,np.float32),n,0),s.one(len(v),'head'))
def caps(s,L,lod):
    """'shako': tall felt cap of a sentry with a brass plate; 'round': soft round cap; 'peak': an officer's cap with a white summer cover and a peak"""
    k=L['hat_'];bl,wh,br,rd=rgb('#23242c'),rgb('#f1ead9'),rgb('#d9a441'),rgb('#8a2a22');o=[]
    if k=='shako':
        o.append(_turned(s,[(.096,1.648),(.100,1.652),(.100,1.668),(.099,1.669),(.098,1.74),(.101,1.795),(.104,1.799),(.104,1.806),(.100,1.809),(.050,1.806),(.001,1.806)],[br*.8,br*.8,br*.8,bl,bl,bl,wh,wh,bl,bl*1.4,bl*1.4]));v,f=H.sph((0,-.098,1.728),(.022,.006,.027),14,10);o.append(Part(v,f,GOLD,(1,1,1),s.one(len(v),'head')))
    if k=='round':o.append(_turned(s,[(.096,1.645),(.101,1.649),(.101,1.676),(.100,1.677),(.109,1.706),(.108,1.722),(.092,1.738),(.040,1.744),(.001,1.744)],[rd,rd,rd,bl,bl*1.15,bl*1.15,bl*1.3,bl*1.3,bl*1.3]))
    if k=='peak':
        o.append(_turned(s,[(.095,1.640),(.1005,1.644),(.1005,1.676),(.1005,1.677),(.116,1.716),(.116,1.728),(.098,1.742),(.040,1.747),(.001,1.747)],[rgb('#1d2744')]*3+[wh*1.0]*6));a=np.linspace(-1.15,1.15,22);r=np.linspace(0,1,7);v=[];c=[]
        for q in r:
            for t in a:R=.099+.052*q*math.cos(t*.95);v.append((math.sin(t)*R,.012-math.cos(t)*R*1.12,1.656-.020*q*q-.006*q+.05*.1*math.cos(t)));c.append(rgb('#15161c'))
        v=np.array(v);v2=v-np.array([0,0,.003]);f=gridf(22,7);o.append(Part(np.concatenate([v,v2]),np.concatenate([f,f[:,::-1]+len(v)]),H.LEATHER,np.array(c*2,np.float32),s.one(len(v)*2,'head')))
    return o
if not hasattr(H,'dress_jd'):
    _d0=H.dress;H.dress=lambda kind,s,L,body,ops,lod:dress_jd(kind,s,L,body,ops,lod) if L.get('outfit')=='jd' else _d0(kind,s,L,body,ops,lod);_b0=H.bun;H.bun=lambda s,L,flowers=True:_b0(s,L,flowers and L.get('outfit')!='jd');H.dress_jd=1
IVORY,PLUMQ,OCHRE,SAGE,DUST='#efe6d4','#6a4259','#c98a3a','#7f8c6a','#b08a74'
_jv=5
_w=lambda robe,sk_,trim,veil,k,**o:('villager_woman',dict(dict(outfit='jd',cut='w',jv=_jv,robe=robe,skirt_=sk_,trim=trim,veil=veil,skin=('#a8714c','#8f5b3c','#9c6746','#b27d56')[k],height=.94,border=trim),**o))
_s=lambda face,**o:('visitor_man',dict(dict(outfit='jd',cut='sep',jv=_jv,robe='#9a4030',trim='#eee3cb',cuff='#e8d9b0',pants='#ece3d0',belt='#eee6d4',hat_='shako',beard=None,moustache='big',stubble=.10,skin='#8a583a',hair='#17110e',face=face,height=1.01,build=1.03),**o))
M.LOOKS.update(
 rani=_w('#c0b094','#a8977a','#96845f','#c9bb9f',3,face=21,height=.97,lip='#9a4f44',open=.90),                              # the same woman in every shot: white, no ornament
 ranis=_w('#9c8468','#6e5f50','#7a3f2a','#76899a',3,face=21,height=.97,lip='#9a4f44',open=.90),                       # the same face in the seamstress's faded cloth
 ranij=_w('#b8691f','#a35a1c','#84461a','#c0721f',3,face=21,height=.97,lip='#9a4f44',open=.90),                       # as a wandering holy woman: ochre cloth, nothing else
 rani2=_w('#b9ae9b','#a39780','#8f8369','#c0b6a4',3,face=21,height=.96,lip='#8a4a42',open=.84,hair='#8d857c',browc='#6c645c'),   # 1861
 maid=_w('#8a5a70','#5f4a56','#d8b56a',PLUMQ,1,face=5,height=.92),mb=_w('#8f8a5a','#6a6a4c','#d8c89a',SAGE,2,face=12,height=.93),mc=_w('#b58a5a','#7d5a44','#ead9b4',DUST,0,face=8,height=.90),
 g1=_s(3),g2=_s(7,skin='#7c4c32',moustache='thin',height=1.0),g3=_s(10,skin='#946040',height=.99,build=.97),sen=_s(13,moustache='thin',stubble=.04,height=1.0,build=.98,skin='#87553a'),
 hav=_s(6,chev=1,hat_='round',belt='#7a2434',moustache='long',hair='#6e665e',browc='#4c443c',beardc='#8a8278',belly=.55,build=1.08,height=1.0,skin='#8f5c3e'),
 off=('visitor_man',dict(outfit='jd',cut='off',jv=_jv,robe='#efe8d8',trim='#dfd5c0',cuff='#efe8d8',pants='#34405a',stripe_='#a8402e',belt='#8a2a34',hat_='peak',beard=None,moustache='thin',stubble=.04,skin='#d09a78',hair='#6a4a30',browc='#5a3e28',beardc='#7a5636',face=17,height=1.04,build=1.0,open=1.04)),
 son=('visitor_man',dict(outfit='jd',cut='frock',jv=_jv,robe='#2b3a4a',trim='#1f2b38',pants='#5a5a60',beard=None,moustache='thin',stubble=.10,skin='#a8714c',hair='#15100e',face=24,height=1.03,build=.99,turban='#e9dcc0',turban2='#cbb68c',turban_size=.98)),
 wat=('worker',dict(turban='#d8c8a4',sash='#7c5a40',dhoti='#e6dac0',border=None,shawl=None,moustache='thin',beard=None,stubble=.2,skin='#6f4630',hem=.42,height=.97,face=4)),
 pun=('villager_man',dict(turban='#c9b896',sash='#6a5a48',dhoti='#e9dec6',shawl='#8f7a5c',beard=None,moustache='big',stubble=.25,skin='#9a6645',belly=0,height=1.03,face=15)),
 mal=('worker',dict(turban='#a8b0a0',sash='#4f6a68',dhoti='#e2d8c0',border=None,shawl=None,moustache='big',beard=None,stubble=.2,skin='#6a422c',hem=.36,height=.98,face=18)),
 b1=('worker',dict(turban='#c8a070',sash='#5a4a58',dhoti='#e6dac0',shawl=None,skin='#754a32',moustache='thin',beard=None,hem=.36,face=2)),b2=('worker',dict(turban='#a8b0a0',sash='#8a5a3c',dhoti='#ddd0b4',shawl=None,skin='#67402b',moustache='big',beard=None,hem=.34,face=9)))
for _k in('rani','maid','ranij'):M.LOOKS[_k+'f']=(M.LOOKS[_k][0],dict(M.LOOKS[_k][1],floor=1));M.SEED[_k+'f']=3 if _k=='maid' else 2
M.SEED.update(rani=2,ranis=2,ranij=2,rani2=2,maid=3,mb=4,mc=5,g1=1,g2=2,g3=3,sen=4,hav=5,off=6,son=7,wat=1,pun=2,mal=3,b1=1,b2=2)
def veil(P,col,low=0.,edge=None,long=.62,name='veil'):
    """a big soft cloth over head, shoulders and back, open in front of the face: its own object on the same bones. shape key 'low' pulls the front edge down over the eyes (a seamstress before strange men)"""
    s=P.s;hs=P.look['hs'];zl=1.38-long
    hd=[ell((0,.026,1.630),(.106,.118,.113),k=.04),ell((0,.125,1.632),(.070,.068,.070),k=.05),Cp((0,.040,1.56),(0,.062,1.42),.094,.100,k=.06),ell((0,-.026,1.668),(.092,.088,.081),k=.03)]
    bd=[Cp((.03,.040,1.405),(.158,.030,1.352),.070,.060,k=.06),Cp((-.03,.040,1.405),(-.158,.030,1.352),.070,.060,k=.06),Cp((.160,.040,1.340),(.205,.075,zl+.10),.062,.050,k=.06),Cp((-.160,.040,1.340),(-.205,.075,zl+.10),.062,.050,k=.06),ell((0,.085,1.20),(.19,.080,.26),k=.08),Cp((-.10,.115,1.10),(-.11,.155,zl+.05),.100,.090,k=.08),Cp((.10,.115,1.10),(.11,.155,zl+.05),.100,.090,k=.08),ell((0,-.016,1.27),(.170,.158,.190),k=.05)]
    def front(Z,X):
        a=np.interp(Z,[1.40,1.47,1.50,1.56,1.62,1.655,1.680,1.70,1.73],[-.30,-.075,-.040,-.036,-.050,-.074,-.096,-.125,-.30]);lo_=1.115+.10*np.sin(X*6+.5)+.9*np.maximum(np.abs(X)-.10,0)   # the face is open; below the chin the cloth lies across the chest and ends in a slanting hem
        return np.where(Z>1.40,a,np.where(Z>lo_,-.30,np.minimum(.02,-.30+(lo_-Z)*9)))
    disp=lambda X,Y,Z:-.0050*np.sin(np.arctan2(X,Y-.02)*13+Z*7+2*np.sin(Z*5))*(1-ss(Z,1.40,1.56))-.0016*np.sin(Y*80+Z*60+X*22)*ss(Z,1.45,1.6)-.0030*np.sin(Z*44+np.abs(X)*50)*np.exp(-((Z-1.40)/.09)**2)
    o=[H.grp(hd+bd,k=.05),Op('d',disp,A3(-.34,-.24,zl-.05),A3(.34,.32,1.82)),Op('i',lambda X,Y,Z:np.maximum(front(Z,X)-Y,zl+.012*np.sin(X*30)-Z),A3(-.34,-.24,zl-.05),A3(.34,.32,1.82),.008)]
    v,q=cloth(o,A3(-.32,-.21,zl-.03),A3(.32,.30,1.79),.0068,P.lod);c0=rgb(col);e=np.abs(front(v[:,2],v[:,0])-v[:,1]);g=q_=np.zeros(len(v))
    nrm=np.zeros((len(v),3));a,b_,c_=v[q[:,0]],v[q[:,1]],v[q[:,2]];fn=np.cross(b_-a,c_-a)
    for i in range(4):np.add.at(nrm,q[:,i],fn)
    nrm/=np.linalg.norm(nrm,axis=1)[:,None]+1e-9;ins=(nrm[:,1]<-.55)&(e<.012)&(v[:,2]>1.45)&(v[:,2]<1.70);cc=np.tile(c0,(len(v),1))*(1+.06*np.sin(v[:,2:3]*420)*np.sin(v[:,0:1]*400));ed=rgb(edge) if edge else c0*.80
    out_=(e<.020)&~ins&(v[:,2]>1.44)|(np.abs(front(v[:,2],v[:,0])-v[:,1])<.05)&(v[:,2]<1.40)&(v[:,1]<-.02);cc=mix(cc,ed,out_*.9);cc=mix(cc,c0*.34,ins*1.)
    W=s.weights(v,q,it=14,soft=.03,only=('hips','spine','chest','neck'));hw=ss(v[:,2],1.47,1.56)[:,None];W=W*(1-hw);W[:,s.ix['head']]+=hw[:,0]
    w=ss(v[:,2],1.415,1.475);c=np.array((0,.012,1.475));v0=v.copy();v=(v+(v-c)*(w*(hs-1))[:,None]).astype(np.float32);P2=Part(v,q,CLOTH,np.clip(cc,0,1).astype(np.float32),W.astype(np.float32));ob=H.toobj(name,[P2],s,P.arm)
    ob.shape_key_add(name='Basis');k=ob.shape_key_add(name='low');t=ss(-v0[:,1],.02,.095)*ss(v0[:,2],1.60,1.655)*(1-ss(v0[:,2],1.705,1.765));d=np.stack([0*t,-.036*t,-.058*t],1);k.data.foreach_set('co',(v+d).astype(np.float32).ravel());k.value=low;P.veil=ob;P.rim=None;return ob
def lowkey(P,ks):
    k=P.veil.data.shape_keys.key_blocks['low']
    for f,v in ks:k.value=v;k.keyframe_insert('value',frame=int(f))
def woman(kind,x,y,z,rz,n,fn=None,low=0.,amt=.35,**k):
    P=man(kind,x,y,z,rz,n,fn,amt=amt,**k);veil(P,M.LOOKS[kind][1]['veil'],low);return P
def wwalk(kind,n,path,fn=None,low=0.,**k):
    P=person(kind,**k);veil(P,M.LOOKS[kind][1]['veil'],low);walk(P,n,path,fn);return P
# =====================================================================  the shadow: a play multiplied into a real surface
def _img(play):
    d=os.path.join(ART,play);fs=sorted(os.listdir(d)) if os.path.isdir(d) else []
    assert fs,'no pictures for '+play+': run studio3d/jindan_art.sh first';im=bpy.data.images.load(os.path.join(d,fs[0]));im.source='SEQUENCE';return im
def _play(s,play,n,u,v,soft=.0016,sat=1.14,gam=1.20):
    im=_img(play);col=None;r=soft
    for i,(a_,b_) in enumerate(((r,r*.5),(-r,r*.5),(0,-r*.9))):
        t=s.node('ShaderNodeTexImage');t.image=im;t.extension='CLIP';t.interpolation='Cubic';t.image_user.frame_duration=n+1;t.image_user.frame_start=1;t.image_user.use_auto_refresh=True;s.nt.links.new(s.vec(u+a_,v+b_,0.),t.inputs[0]);q=s.mix(N(s.nt,t.outputs['Alpha']),'#ffffff',t.outputs['Color']);col=q if col is None else s.mix(1/(i+1),col,q)
    hs=s.node('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=sat;s.nt.links.new(col,hs.inputs['Color']);ga=s.node('ShaderNodeGamma');ga.inputs[1].default_value=gam;s.nt.links.new(hs.outputs[0],ga.inputs[0]);return ga.outputs[0]
HONEY=('#c69a5e','#e3bd82','#f3d9a8');HONEYD=('#9c7442','#c49a62','#dcb982');SLAB=('#b98e5a','#d5ae78','#e9cb9a');WARMW=('#b9b29a','#d6cfb4','#e9e3cc')
def stonem(name,cols=HONEY,play=None,n=1,o=(0,0,0),ax=(1,0,0),ay=(0,0,1),size=None,bw=.92,bh=.40,jt=.6,var=.30,bump=.6,amt=.98,rough=.9,emit=0.,stain=.25,soft=.0016):
    """big sandstone blocks (or floor slabs) times the play. o = world point of the play's lower left corner, ax and ay = directions of its width and height"""
    if name in B._M:return B._M[name]
    s=Sh(name);p=s.pos();x,y,z=s.xyz(p);dot=lambda a,q=(0,0,0):(x-q[0])*a[0]+(y-q[1])*a[1]+(z-q[2])*a[2];a=dot(ax);w=dot(ay);g=s.noise(p,.55,8,.62);f=s.noise(p,7.5,6,.64);k=s.noise(p,36,4,.6);r=w/bh+(f-.5)*.05;row=r._('FLOOR');q=a/bw+(row*.5).fr()+(row*17.31).sin()*.3+(f-.5)*.02;cel=q._('FLOOR');fq=q.fr();fr_=r.fr();e=((fq.min(1.-fq))*bw).min((fr_.min(1.-fr_))*bh)
    wn=s.node('ShaderNodeTexWhiteNoise',noise_dimensions='2D');s.nt.links.new(s.vec(cel,row,0.),wn.inputs['Vector']);rd=N(s.nt,wn.outputs[0]);j=e.ss(.022,.004);c=s.ramp(rd*var+g*(.68-var)+f*.32,(.30,cols[0]),(.50,cols[1]),(.68,cols[2]));c=s.mix(j*jt,c,s.mix(1.,c,'#8a5f3a','MULTIPLY'));c=s.mix(k.ss(.60,.74)*.16,c,'#8f6a42')
    if stain:st=s.noise(s.vec(a*.9,w*.12,0.),.9,7,.62);c=s.mix(st.ss(.54,.74)*stain,c,s.mix(1.,c,'#a88560','MULTIPLY'))
    if play:
        W,H_=size or PLAY[play];pc=_play(s,play,n,dot(ax,o)*(1/W),dot(ay,o)*(1/H_),soft);c=s.mix(amt,c,pc,'MULTIPLY')
    s.set(Base_Color=c,Roughness=rough,Specular_IOR_Level=.2)
    if emit:s.set(Emission_Color=c,Emission_Strength=emit)
    s.bump(j*-1.1+f*.35+k*.18+rd*.12,bump,.03);return s.done()
def archz(x,a,zs,rise):t=np.clip(np.abs(np.asarray(x,float))/a,0,1);return zs+rise*(1-t**1.35)**.58
def outline(c,a,zs,rise,k=26):
    """gate opening, from the left foot over the pointed top to the right foot"""
    x=a*np.sin(np.linspace(-math.pi/2,math.pi/2,2*k+1));return [(c-a,-.05)]+[(c+q,float(archz(q,a,zs,rise))) for q in x]+[(c+a,-.05)]
def swall(n,play=None,x0=-7.,x1=7.,hh=5.,ox=0.,oz=0.,y=0.,cols=HONEY,gates=(),name='sw',st=.06,size=None,depth=.9,merlon=True,mat=None,holes=(),**kw):
    """a sandstone wall that looks to -y. gates=[(centre, half width, spring height, rise)]; holes=[(x0,x1,z0,z1)]; the play lies on it in world metres"""
    nx,nz=int((x1-x0)/st)+1,int(hh/st)+1;X,Z=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(-.05,hh,nz));f=gridf(nx,nz);cx=X.ravel()[f].mean(1);cz=Z.ravel()[f].mean(1);ok=np.ones(len(f),bool)
    for c,a,zs,r in gates:ok&=~((np.abs(cx-c)<a+.03)&(cz<archz(cx-c,a+.03,zs,r+.03)))
    for a,b_,c,d in holes:ok&=~((cx>a)&(cx<b_)&(cz>c)&(cz<d))
    m=mat or stonem(name+'m',cols,play,n,(ox,y,oz),size=size,**kw);o=fastmesh(name,np.stack([X,y-.05*np.abs(fb(X*.5,Z*.5,o=3,s=3))-.012*fb(X*2.3,Z*2.3,o=3,s=9),Z],-1).reshape(-1,3),f[ok],m,True);q=K();b=stonem('swt',cols,bw=.5,bh=.34)
    for c,a,zs,r in gates:
        P=np.array(outline(c,a,zs,r));P2=np.array(outline(c,a+.22,zs,r+.24));v=[];F=[];k=len(P)
        for d_,Q in((y-.10,P2),(y-.10,P),(y+depth,P)):v+=[(u,d_,w) for u,w in Q]
        v+=[(u,y+.0,w) for u,w in P2]
        for i in range(k-1):F+=[(i,i+1,k+i+1,k+i),(k+i,k+i+1,2*k+i+1,2*k+i),(3*k+i,3*k+i+1,i+1,i)]
        q.add((v,F),b)
    for a,b_,c,d in holes:
        for w in(a,b_):q.add(B.box(w,y+depth/2-.03,c,.10,depth,d-c),b)
        [q.add(B.box(w,y-.06,c-.10,.16,.10,d-c+.22),b) for w in(a-.04,b_+.04)] if c>.2 else None;[q.add(B.box((a+b_)/2,y-.075,w,b_-a+.34,.13,.13),b) for w in(c-.12,d-.02)] if c>.2 else None;q.add(B.box((a+b_)/2,y+depth/2-.03,c-.10,b_-a+.1,depth,.10),b);q.add(B.box((a+b_)/2,y+depth/2-.03,d,b_-a+.1,depth,.10),b)
    if merlon:
        q.add(B.box((x0+x1)/2,y+.02,hh-.22,x1-x0,.34,.14),b);i=x0+.1
        while i<x1-.4:q.add(([(i,y-.05,hh),(i+.62,y-.05,hh),(i+.62,y-.05,hh+.55),(i+.31,y-.05,hh+.86),(i,y-.05,hh+.55),(i,y+.35,hh),(i+.62,y+.35,hh),(i+.62,y+.35,hh+.55),(i+.31,y+.35,hh+.86),(i,y+.35,hh+.55)],[(0,1,2,3,4),(9,8,7,6,5),(1,6,7,2),(2,7,8,3),(3,8,9,4),(4,9,5,0),(0,5,6,1)]),b);i+=.86
        q.add(B.box((x0+x1)/2,y+.5,0,x1-x0,.05,hh),b) if not gates and not holes else None
    q.build(name+'x');return o
def teak(n='teakj',c='#5a3620'):return B.ground(n,(c,'#7a4c2c','#94643c'),2.4,.5,.01,fine=7)
def doorleaf(w=1.2,h_=3.6,side=1,name='leaf'):
    """heavy gate leaf with iron bands and bosses; hinge at the origin, the leaf runs along +x*side"""
    k=K();t=teak();ir=PL('ironj','#3a3430',.5,.6,bump=.4,scale=30)
    for i in range(5):k.add(B.box(side*(i+.5)*w/5,0,.04,w/5-.008,.09,h_),t)
    for z in(.35,1.25,2.15,3.05):
        k.add(B.box(side*w/2,-.055,z,w*.98,.025,.11),ir)
        for i in range(6):k.add(B.ball(side*(i+.5)*w/6,-.075,z+.055,.032,.030,.032,10,6),ir)
    return k.build(name)
def floor_(n,play=None,ox=0.,oy=0.,size=None,x0=-9.,x1=9.,y0=-12.,y1=3.,cols=SLAB,z=0.,name='flo',bw=1.05,bh=.72,st=.12,und=.010,peb=60,**kw):
    nx,ny=int((x1-x0)/st)+1,int((y1-y0)/st)+1;X,Y=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(y0,y1,ny));m=stonem(name+'m',cols,play,n,(ox,oy,z),(1,0,0),(0,1,0),size,bw,bh,.55,.26,.45,stain=.1,**kw);o=fastmesh(name,np.stack([X,Y,z+und*fb(X*.6,Y*.6,o=3,s=5)-und],-1).reshape(-1,3),gridf(nx,ny),m,True)
    if peb:r=random.Random(3);B.scatter(B.stones(5,4,B.ground('pebj',HONEYD,2.,.5,.03),.5),[(r.uniform(x0*.5,x1*.5),r.uniform(y0*.55,-.6),z) for _ in range(peb)],'peb',.010,.036,3)
    return o
# ---------------------------------------------------------------------  the purdah
CLOTH_=('#d6bd8c','#ead4a4','#f6e5bd')
def purdah(play,n,w=4.1,hh=2.95,at=(0,.06,.03),ox=None,oz=0.,size=None,name='pur',cols=CLOTH_,folds=15,amp=.062,emit=.10,lit=(0.,1.5,1.4),opens=(),sneeze=(),band_='#2f6a58',wind=1.,tug=(),rod=True,nx=220,side=-1,patch=False,hem=True,noband=False):
    """a big cotton curtain with soft folds; the play lies on the cloth itself, so it follows every fold. opens / sneeze / tug = [(frame, 0..1)]. ox, oz = lower left corner of the play in world metres (the cloth hanging shut); lit = (x, z, size) of the soft light behind it; side = the side to which it is drawn"""
    nz=46;u,v=np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,nz));X0=at[0]+(u-.5)*w;Z0=at[2]+v*hh;s=Sh(name+'m');p=s.pos();pu,pv,lu,lv=[s.attr(q) for q in('pu','pv','lu','lv')]
    a=s.noise(s.vec(lu*w,lv*hh*.35,0.),1.6,7,.6);wv=((lu*w*620.).sin()*(lv*hh*620.).sin());c=s.ramp(a,(.34,cols[0]),(.5,cols[1]),(.66,cols[2]));c=s.mix(wv*.05+.04,c,'#b9a47c')
    if not noband:
        y_=lv*hh;bd=(y_.ss(.055,.060)*(1.-y_.ss(.150,.155))+(1.-((hh*1.-y_)).ss(.10,.105))).min(1.);c=s.mix(bd*.86,c,band_);ln=((y_-.175).abs().ss(.008,.005)+(y_-.033).abs().ss(.008,.005)).min(1.);c=s.mix(ln*.8,c,'#b5793a')
    if patch:
        for (a0,b0,da,db,cc) in((.20,.20,.07,.09,'#d9b67e'),(.80,.16,.06,.08,'#c9c6a8'),(.88,.72,.05,.07,'#dcc095'),(.10,.80,.06,.06,'#c9b08a')):q=((lu-a0).abs().lt(da))*((lv-b0).abs().lt(db));ed=q*(1.-((lu-a0).abs().lt(da-.007))*((lv-b0).abs().lt(db-.005)));c=s.mix(q*.75,c,cc);c=s.mix(ed*.5,c,'#7a5a3a')
    pc=None
    if play:pc=_play(s,play,n,pu,pv);c=s.mix(.98,c,pc,'MULTIPLY')
    d=((pu*0.+(lu-.5)*w-lit[0])*((lu-.5)*w-lit[0])+(lv*hh-lit[1])*(lv*hh-lit[1])).sqrt();g=d.ss(lit[2]*1.6,0.);s.set(Base_Color=c,Roughness=.95,Specular_IOR_Level=.1,Emission_Color=c,Emission_Strength=g*emit*1.6+emit*.5);s.bump(a*.6+wv*.05,.25,.006);m=s.done();W,H_=size or (PLAY[play] if play else (w,hh));ox=at[0]-w/2 if ox is None else ox
    ph=TAU*folds*u+.9*np.sin(u*17)+.5*np.sin(u*41+1);top=(1-v)*.75+.25
    def sh(t=None,op=0.,sn=0.,tg=0.):
        A=amp*top*(1+.25*np.sin(u*23+2));Y=A*np.sin(ph+.35*np.sin(v*3+u*9))
        if t is not None:Y=Y+wind*.030*(1-v)**1.2*np.sin(u*6.5-t+v*1.5)+wind*.012*(1-v)*np.sin(u*15+2*t+v*3)
        X=X0.copy()
        if op:
            gx=at[0]+side*w*.5-side*(.5-side*(u-.5))*w*.13;X=X0*(1-op)+gx*op;Y=Y*(1-op)+op*(.085*np.sin(ph*1.6)*(1.1-.35*v));X=X+op*side*-.05*np.sin(v*math.pi)
        if sn:r2=((X0-sn[0])/.55)**2+((Z0-sn[1])/.50)**2;Y=Y-sn[2]*np.exp(-r2)-sn[2]*.25*np.exp(-r2*.25)*np.cos(np.sqrt(r2)*3.2)
        if tg:r2=((X0-tg[0])/.30)**2+((Z0-tg[1])/.45)**2;Y=Y-tg[2]*np.exp(-r2)*(.6+.4*np.sin(u*150));X=X+(tg[0]-X0)*.35*np.exp(-r2)
        return np.stack([X,at[1]+Y,Z0-.015*np.sin(u*math.pi*9)*0],-1).reshape(-1,3).astype(np.float32)
    o=fastmesh(name,sh(0.),gridf(nx,nz),m,True,dict(pu=((X0-ox)/W).ravel(),pv=((Z0-oz)/H_).ravel(),lu=u.ravel(),lv=v.ravel()));o.shape_key_add(name='Basis');T=12
    for i in range(1,T):o.shape_key_add(name='w%d'%i).data.foreach_set('co',sh(TAU*i/T).ravel())
    kb=o.data.shape_keys.key_blocks
    for f in range(1,n+3,2):
        q=(f/24/4.2*T)%T;i=int(q);q-=i
        for j in range(1,T):kb['w%d'%j].value=(1-q if j==i else q if j==(i+1)%T else 0.);kb['w%d'%j].keyframe_insert('value',frame=f)
    if opens:
        o.shape_key_add(name='op').data.foreach_set('co',sh(0.,1.).ravel());[(setattr(kb['op'],'value',q),kb['op'].keyframe_insert('value',frame=int(f))) for f,q in opens]
    for nm,L_ in(('sn',sneeze),('tg',tug)):
        if L_:
            pr,ks=L_;o.shape_key_add(name=nm).data.foreach_set('co',sh(0.,0.,pr if nm=='sn' else 0.,pr if nm=='tg' else 0.).ravel());kb[nm].slider_min=-1.;[(setattr(kb[nm],'value',q),kb[nm].keyframe_insert('value',frame=int(f))) for f,q in ks]
    md=o.modifiers.new('s','SOLIDIFY');md.thickness=.004
    if rod:
        k=K();br=PL('brassj','#c0913e',.35,.85);zt=at[2]+hh+.05;k.add(B.tube((at[0]-w/2-.12,at[1],zt),(at[0]+w/2+.12,at[1],zt),.022,.022,14),br)
        for e in(-1,1):k.add(B.ball(at[0]+e*(w/2+.14),at[1],zt,.045,n=14,m=10),br)
        k.build(name+'rod',True)
    return o
def pavilion(n,play=None,ox=0.,oz=0.,size=None,w=4.1,hh=3.05,cols=HONEY,floorplay=None,inside=True,seed=1,x0=-7.,x1=7.,top=4.35):
    """the queen's rooms seen from the yard: stone front with a wide opening for the purdah, pillars, brackets, a stone eave, a parapet; the play runs on from the cloth over the stone"""
    swall(n,play,x0,x1,top,ox,oz,.22,cols,(),'pav',.06,size,.6,True,None,[(-w/2-.02,w/2+.02,-.1,hh)]);k=K();b=stonem('pavb',cols,play,n,(ox,0,oz),size=size,bw=.44,bh=.5);d=stonem('pavd',HONEYD,bw=.6,bh=.3)
    for e in(-1,1):
        x=e*(w/2+.10);k.add(B.lathe(x,.05,[(.19,0),(.19,.28),(.155,.34),(.145,.40),(.135,2.55),(.15,2.62),(.19,2.72),(.21,2.90),(.21,hh)],8,math.pi/8),b)
        for i in range(3):k.add(B.box(x-e*.16*i*.9,.02,hh-.10-.10*i+.0,.30-.05*i,.30,.11),b)
    k.add(B.box(0,-.20,top-.86,x1-x0,.80,.10),d);k.add(B.box(0,-.30,top-.96,x1-x0,.75,.10),d)
    for i in range(int((x1-x0)/.9)):k.add(B.box(x0+.45+i*.9,-.20,top-1.16,.16,.42,.22),d)
    k.build('pavk');floor_(n,floorplay)
    if inside:
        q=K();dk=stonem('pavin',HONEYD,bw=.9,bh=.4);q.add(B.box(0,3.6,0,7,.2,3.4),dk);q.add(B.box(-3.3,2,0,.2,3.4,3.4),dk);q.add(B.box(3.3,2,0,.2,3.4,3.4),dk);q.add(B.box(0,1.95,3.3,7,3.5,.15),dk);q.build('pavr')
NEEM=[None]
def trees(pts,n,seed=3,s=1.,am=.035):
    """broad trees behind the walls that move a little in the hot wind"""
    pr=[C.tree(k,9.,1700,seed,.40,.15,C.leafm('neem%d'%k,[('#2f4a1e','#5d7a30','#a9b45a'),('#3a4f20','#6f8636','#b9bd66')][k],.5)) for k in(0,1)]
    for i,q in enumerate(pts):
        o=B.link(bpy.data.objects.new('neem',pr[i%2].data));o.location=q[:3];k=(q[3] if len(q)>3 else 1.)*s;o.scale=(k,)*3;o.rotation_euler.z=i*2.1
        for f in range(1,n+6,5):key(o,f,rot=(am*.5*math.sin(f*.11+i),am*.5*math.sin(f*.083+i*2),i*2.1))
def glare(elev=52,az=214,strength=5.0,fill=.66,rot=.3,**k):
    """April noon: pale hot sky low down, blue above"""
    C._sky(fill,((0.,'#f1e4c4'),(.07,'#dfe0cc'),(.20,'#9fcbdc'),(.46,'#559fce'),(.85,'#2a6fb0')),(.76,.74,.72,1),dict(D=k.get('D_',900),col='#ead9b4',e=.86),.45,1.3,(.56,.72),('#fff8e8','#f0e0c4'),rot);return D.sun(elev,az,strength,(1,.92,.76))
def late(elev=24,az=236,strength=4.8,fill=.60,rot=.2,D_=1400):
    """late afternoon gold"""
    C._sky(fill,((0.,'#ffd9a0'),(.09,'#fbc98e'),(.24,'#c9c4b4'),(.45,'#6fa6c4'),(.85,'#2c6498')),(.70,.70,.74,1),dict(D=D_,col='#e9c492',e=.84),.55,1.3,(.52,.70),('#fff0cf','#e9b88c'),rot);return D.sun(elev,az,strength,(1,.80,.52))
def misty(elev=20,az=150,strength=2.8,fill=.92,rot=.1,D_=75,col='#dfe7e4'):
    """river mist at sunrise"""
    C._sky(fill,((0.,'#f6dcc2'),(.10,'#f3dcc4'),(.24,'#cfd9da'),(.45,'#a3c4d4'),(.85,'#6a9abc')),(.78,.82,.84,1),dict(D=D_,col=col,e=.93),.3,1.2,(.5,.7),('#ffffff','#e6ecec'),rot);return D.sun(elev,az,strength,(1,.90,.74))
def nightj(strength=1.1,fill=.34,az=205,elev=46):M.night(strength,fill,.5,az,elev)
# ---------------------------------------------------------------------  water, land
def gangam(name='gangam',sp=.5,n=100,deep='#5f9a80',mid='#8fbf9c',lo='#bcd9b4',foam=.3):
    """the Ganga in April: pale green, slow, silky"""
    s=Sh(name);p=s.pos();x,y,z=s.xyz(p);t=s.val('t',0.);a=s.noise(s.vec(x*.20-t*.4,y*.75,t*.15),1.4,7,.6,.6);b=s.noise(s.vec(x*.02-t*.03,y*.05,0.),1.2,6,.6,.5);f=s.noise(s.vec(x*1.1-t,y*3.4,t*.4),1.5,6,.62,.5);l=s.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.35;fc=N(s.nt,l.outputs['Facing']);c=s.ramp(fc*.55+b*.35+a*.18,(.25,deep),(.50,mid),(.85,lo));c=s.mix((f*.5+a*.5).ss(.56,.72)*foam,c,'#eef4e2');s.set(Base_Color=c,Roughness=.16,Specular_IOR_Level=.5,Emission_Color=c,Emission_Strength=.05);s.bump(a*.7+f*.25,.45,.06);m=s.done();keyval(m,'t',[(1,0),(n+1,sp*n/24)]);return m
def water(n,z=-.1,w=900.,y0=-200.,y1=2500.,nm='gangam',sp=.5,**k):return B.mesh('ganga',[(-w,y0,z),(w,y0,z),(w*3,y1,z),(-w*3,y1,z)],[(0,1,2,3)],gangam(nm,sp,n,**k))
def hillsfar(Y=900.,h_=160.,seed=3,col=('#6f93a8','#86a8b8','#a4c0ca'),x=0.,w=2600.,k=5.,name='hf',sharp=1.,z=-5.):
    """a far row of hills: one soft ridge"""
    X=np.linspace(-w/2,w/2,260);hh=h_*(.35+.65*np.clip(.5+.5*fb(X/w*k,0*X+seed,o=5,s=seed),0,1)**sharp);v=[];nz=8
    for j in range(nz):t=j/(nz-1);v+=[(x+a,Y+(1-t)*-h_*1.2,z+b*t**.8) for a,b in zip(X,hh)]
    return fastmesh(name,v,gridf(len(X),nz),B.ground(name+'m',col,.012,.5,2.),True)
def trees_far(n,y,x0,x1,k,seed=2,s=(5,10),z=0.,name='tf'):
    pr=C.farproto(seed) if 0 else None;r=random.Random(seed);P=[]
    for i in range(4):
        q=random.Random(seed*9+i);V_=[]
        for j in range(7):v,f=B.ball(q.uniform(-.45,.45),q.uniform(-.3,.3),q.uniform(.35,.85),q.uniform(.28,.46),n=10,m=7);V_.append((v,f))
        P.append(B._hide(B.join_mesh('tfp%d'%i,V_,B.ground('tfm%d'%(i%2),[('#3f5a2a','#6a8440','#9aa85e'),('#4a5f30','#7a8c4a','#aab06c')][i%2],.9,.9,.3),True)))
    B.scatter(P,[(r.uniform(x0,x1),y+r.uniform(-1,1)*abs(y)*.03,z) for _ in range(k)],name,s[0],s[1],seed)
# =====================================================================  things
def musket(L_=1.46,name='musket'):
    """smooth-bore with brass bands; butt at z=0, muzzle up"""
    k=K();w=teak('stockj','#4a2614');st=PL('barrel','#8b8f92',.30,.9);br=PL('brassj','#c0913e',.35,.85);P=[(0,.055,0),(0,.045,.16),(0,.022,.30),(0,.008,.42)];R=[.034,.032,.024,.021]
    for i in range(3):k.add(B.tube(P[i],P[i+1],R[i],R[i+1],12),w)
    k.add(B.box(0,.055,-.004,.050,.085,.012),br);k.add(B.tube((0,.008,.42),(0,.008,L_-.14),.019,.014,12),w);k.add(B.tube((0,-.010,.44),(0,-.010,L_),.0115,.0095,12),st)
    for z in(.62,.88,1.12):k.add(B.tube((0,0,z),(0,0,z+.022),.024,.023,14),br)
    k.add(B.box(.024,.0,.46,.008,.05,.11),st);k.add(B.tube((.030,-.02,.50),(.034,.03,.55),.008,.006,8),st);k.add(B.tube((0,.030,.40),(0,.050,.455),.004,.004,6),br);k.add(B.tube((0,.050,.455),(0,.030,.49),.004,.004,6),br);o=k.build(name,True);o.data.set_sharp_from_angle(angle=.7);return o
def bundle(s=1.,cols=('#b9763c','#7a3f2a'),name='bundle'):
    """a cloth tied round other cloth: round belly, knot and two ears. origin under the knot, where a hand carries it"""
    n,m=60,34;t=np.linspace(0,1,m);a=np.arange(n)*TAU/n;r=np.interp(t,[0,.12,.35,.62,.82,.93,1],[.01,.085,.145,.130,.062,.026,.030]);z=np.interp(t,[0,.12,.35,.62,.82,.93,1],[-.25,-.245,-.19,-.10,-.035,-.004,.012]);R=r[:,None]*(1+.10*np.sin(a*5+t[:,None]*3)*S(t,.3,.85)[:,None]+.05*np.sin(a*3+1)*(1-t)[:,None]);v=np.stack([np.cos(a)*R,np.sin(a)*R*.82,np.broadcast_to(z[:,None],R.shape)],-1).reshape(-1,3);mt=KD.clothm('bundm',cols[0],cols[1],300.);o=fastmesh(name,v,gridf(n,m,True),mt,True);k=K()
    for e in(-1,1):k.add(B.ball(e*.050,0,.030,.046,.016,.026,14,9,Matrix.Rotation(-e*.6,3,'Y')),mt)
    q=k.build('ears',True);q.parent=o;o.scale=(s,)*3;return o
def needlecase(name='ncase'):
    """a bobbin of white thread with a needle stuck through it, and the thread running off"""
    k=K();w=teak('bobw','#7a4a28');k.add(B.lathe(0,0,[(.020,0),(.020,.006),(.010,.008),(.010,.042),(.020,.044),(.020,.050)],20),w);k.add(B.lathe(0,0,[(.0105,.009),(.0165,.014),(.0172,.025),(.0165,.036),(.0105,.041)],24),PL('thr','#f4ead2',.9,bump=.8,scale=160));k.add(B.tube((-.030,-.012,.030),(.034,.012,.020),.0011,.0005,8),PL('needle','#d9dde0',.2,.95));return k.build(name,True)
def notebook(name='nbook'):
    """officer's pocket book, open: dark cover, pale pages, ruled lines only. lies in the palm"""
    k=K();k.add(B.box(0,0,0,.150,.110,.006),PL('nbc','#3a2a22',.6));k.add(B.box(-.036,0,.006,.068,.102,.005),PL('nbp','#efe6cf',.9));k.add(B.box(.036,0,.006,.068,.102,.005),PL('nbp','#efe6cf',.9))
    for x in(-.036,.036):
        for j in range(6):k.add(B.box(x,-.036+j*.0145,.0112,.052,.0012,.0003),PL('nbl','#8f8672',.9))
    return k.build(name)
def pencil(name='pencil'):
    k=K();k.add(B.tube((0,0,0),(0,0,.018),.0008,.0045,10),PL('pnw','#d9b98a',.8));k.add(B.tube((0,0,.018),(0,0,.145),.0045,.0045,10),PL('pnr','#8a2a22',.5));return k.build(name,True)
def lantern(e=40.,name='lantj',glow=5.):
    """iron hand lantern; origin at the ring where it is held"""
    R=empty(name);k=K();ir=PL('ironj','#3a3430',.5,.6,bump=.4,scale=30)
    for z,r in((-.40,.075),(-.17,.080)):k.add(B.lathe(0,0,[(r,z),(r,z+.018),(r*.9,z+.020)],8),ir)
    for i in range(4):a=i*TAU/4+.4;k.add(B.tube((math.cos(a)*.066,math.sin(a)*.066,-.39),(math.cos(a)*.066,math.sin(a)*.066,-.16),.005,n=6),ir)
    k.add(B.lathe(0,0,[(.080,-.152),(.050,-.10),(.022,-.07),(.022,-.05)],8),ir);k.add(D.torus(.030,.005,20,6),ir);o=k.build(name+'b');o.parent=R;fl=B.mesh('lflame',*B.ball(0,0,-.29,.020,.020,.046,12,10),PL('noairfl','#ffc46a',.5,emit=glow),True);fl.parent=R;fl.visible_shadow=False;d=bpy.data.lights.new(name+'L','POINT');d.energy=e;d.color=(1,.66,.34);d.shadow_soft_size=.05;l=B.link(bpy.data.objects.new(name+'L',d));l.parent=R;l.location=(0,0,-.27);return R,l
def mashk(name='mashk'):
    """water skin carried on the back: a fat brown bag with a narrow neck forward and a strap"""
    k=K();m=B.ground('mashm',('#4a2c1c','#6e4630','#8f6444'),6.,.5,.01,rough=.55);P=[V((.30,.02,-.16)),V((.18,.03,-.10)),V((0,.05,-.04)),V((-.18,.03,-.06)),V((-.30,.0,-.0)),V((-.37,-.06,.05)),V((-.40,-.12,.03))];o=sweep(name,smooth(P,7),list(np.interp(np.linspace(0,1,43),[0,.08,.3,.55,.72,.82,1],[.03,.10,.150,.140,.07,.032,.024])),m,20);return o
def dooly(n,path,z=lambda x,y:0.,men=True,cols=('#3f6a78','#d9b06a'),speed=.9):
    """closed litter with a curved pole and four bearers. path(t) -> (x,y), heading"""
    R=empty('dooly');k=K();w=teak();c=KD.clothm('dolc',cols[0],cols[1],300.);k.add(B.box(0,0,.42,1.15,.66,.05),w)
    for x in(-.55,.55):
        for y in(-.31,.31):k.add(B.tube((x,y,.42),(x,y,1.30),.022,n=8),w)
    k.add(B.box(0,0,.47,1.10,.60,.80),c);k.add(B.lathe(0,0,[(.84,1.27),(.80,1.30),(.50,1.47),(.18,1.56),(.02,1.58)],4,math.pi/4),c);k.add(B.ball(0,0,1.60,.045,n=10,m=8),PL('brassj','#c0913e',.35,.85));P=[V((-2.1,0,1.42)),V((-1.0,0,1.44)),V((0,0,1.66)),V((1.0,0,1.44)),V((2.1,0,1.42))];o=k.build('dolb');o.parent=R;q=sweep('dolp',smooth(P,6),.035,w,10);q.parent=R;return R
def chestobj(name='ichest'):
    """iron-bound box, open; lid is separate (hinge at the back edge). 70 x 45 x 40 cm"""
    k=K();w=B.ground('chw',('#6e4a2c','#93663e','#b58552'),2.2,.5,.01,fine=9);ir=PL('ironj','#3a3430',.5,.6,bump=.4,scale=30);br=PL('brassj','#c0913e',.35,.85);W,D_,H_=.70,.45,.34
    for x in(-1,1):k.add(B.box(x*(W/2-.0125),0,0,.025,D_,H_),w)
    for y in(-1,1):k.add(B.box(0,y*(D_/2-.0125),0,W,.025,H_),w)
    k.add(B.box(0,0,0,W,D_,.02),w);k.add(B.box(0,0,.02,W-.05,D_-.05,.004),PL('chl','#7a2a2e',.95))
    for x in(-.25,0,.25):k.add(B.box(x,-D_/2-.003,0,.05,.008,H_),ir)
    for x in(-1,1):
        for z in(0,H_-.05):k.add(B.box(x*(W/2-.03),-D_/2-.004,z,.07,.010,.05),br)
    k.add(B.box(0,-D_/2-.008,H_-.10,.09,.014,.09),br);o=k.build(name);k=K();k.add(B.box(0,-D_/2,0,W+.01,D_+.01,.03),w)
    for x in(-.25,0,.25):k.add(B.box(x,-D_/2,.028,.05,D_+.02,.008),ir);k.add(B.box(x,-D_-.006,-.04,.05,.010,.07),ir)
    l=k.build(name+'lid');l.parent=o;l.location=(0,D_/2,H_);return o,l
def pearlm():
    s=Sh('pearl') if 'pearl' not in B._M else None
    if s:s.set(Base_Color='#f6eddc',Roughness=.16,Specular_IOR_Level=.6,Coat_Weight=.6,Coat_Roughness=.08);s.done()
    return B._M['pearl']
def goldm():return PL('goldj','#e0a63a',.24,.92)
def strand(pts,r,m,name='strand',big=None):
    """beads threaded along a line of points"""
    P=smooth(pts,10);L=[0.]
    for a,b in zip(P,P[1:]):L.append(L[-1]+(b-a).length)
    k=K();n=int(L[-1]/(r*2.02));X=np.interp(np.linspace(0,L[-1],n),L,[p.x for p in P]);Y=np.interp(np.linspace(0,L[-1],n),L,[p.y for p in P]);Z=np.interp(np.linspace(0,L[-1],n),L,[p.z for p in P])
    for i in range(n):k.add(B.ball(X[i],Y[i],Z[i],r,n=10,m=7),m if not big or i%big[0] else big[1])
    return k.build(name,True)
def cushion(x=0.,y=0.,z=0.,name='cush'):
    """a flat mattress with a bolster"""
    k=K();c=KD.clothm('cusc','#b9a67c',None,260.);c2=KD.clothm('cusb','#8f5a44',None,260.);v,f=B.ball(0,0,.07,.74,.50,.085,40,16);v=[(a*(1+.10*math.cos(4*math.atan2(b,a))*-1),b*(1+.10*math.cos(4*math.atan2(b,a))*-1),q) for a,b,q in v];k.add((v,f),c);v,f=B.ball(0,.36,.22,.50,.13,.13,30,14);k.add((v,f),c2);o=k.build(name,True);o.location=(x,y,z);return o
def mistwall(play,n,w,hh,at,ox,oz,size=None,name='raymistp',col='#e9eeea',a=.75,rz=0.):
    """a bank of mist that carries the play"""
    s=Sh(name);u,v=s.attr('u'),s.attr('v');t=s.val('t',0.);W,H_=size or PLAY[play];k=s.noise(s.vec(u*3.+t,v*1.6,t*.6),1.5,7,.62,.4);pc=_play(s,play,n,(u*w-ox)*(1/W),(v*hh-oz)*(1/H_));sp=s.node('ShaderNodeSeparateColor');s.nt.links.new(pc,sp.inputs[0]);r,g,b=[N(s.nt,q) for q in sp.outputs];dk=1.-r.min(g).min(b);al=(1-(u*2-1).abs()).ss(0.,.45)*(1-(v*2-1).abs()).ss(0.,.75)*(k.ss(.30,.66)*.5+.5)*a;al=(al+dk*.55).min(.97)*(1-(u*2-1).abs()).ss(0.,.10);c=s.mix(1.,pc,col,'MULTIPLY');s.set(Base_Color=c,Emission_Color=c,Emission_Strength=.42,Alpha=al,Roughness=1.,Specular_IOR_Level=0.);s.m.surface_render_method='BLENDED';m=s.done();keyval(m,'t',[(1,0),(n+1,.06*n/24)]);g_=np.linspace(0,1,30);U,Vv=np.meshgrid(g_,np.linspace(0,1,12));o=fastmesh('mistp',np.stack([U*w,.02*w*np.sin(U*5),Vv*hh],-1).reshape(-1,3),gridf(30,12),m,True,dict(u=U.ravel(),v=Vv.ravel()));o.location=at;o.rotation_euler.z=math.radians(rz);o.visible_shadow=False;return o
def dustair(n,c,k=8,R=3.,seed=2,a=.10,col='#e9c894',v=(.5,.1,.05),s=1.2):D.dust(lambda f:V(c),1,n,k,s,seed,col,a,(v[0],v[1]),.4) if 0 else C.mist(n,[(c[0]+(i-1)*R,c[1]+i*1.3,c[2]+.4*i,R*3,R*.9) for i in range(3)],a,col,seed)

def wlap(P,lean_=6,z=.125,col=None,trim=None):
    """the wide skirt of a woman who sits on the ground: one still shape over the crossed legs"""
    p=H.Pose(P);crossleg(p,lean_,z);g=lambda b:p.g(b)[1];c=g('hips');L=P.look;o=[ell((0,c.y+.01,z+.03),(.185,.150,.165),k=.05)]
    for S_,x in H.SD:h,k_,a=g('thigh'+S_),g('shin'+S_),g('foot'+S_);o+=[Cp(tuple(h),tuple(k_),.120,.098,k=.08),Cp(tuple(k_),tuple(a),.100,.105,k=.08),Cp(tuple(a),tuple(a+V((-x*.10,-.13,-.02))),.095,.080,k=.08)]
    o+=[ell((0,c.y-.20,z-.02),(.30,.20,.085),k=.09),ell((0,c.y-.05,.02),(.50,.40,.040),k=.09)];lo,hi=A3(-.66,-.66,-.005),A3(.66,.46,.40);an=lambda X,Y:np.arctan2(X,-(Y-c.y-.06));R_=lambda X,Y:np.hypot(X,Y-c.y-.06)
    o+=[Op('d',lambda X,Y,Z:-.0070*np.sin(an(X,Y)*24+4*R_(X,Y)+1.2*np.sin(Z*16))*ss(R_(X,Y),.10,.28),lo,hi),Op('i',lambda X,Y,Z:np.maximum(np.maximum(.002-Z,Z-.285),np.minimum(Z-.190,.190-np.hypot(X,(Y-c.y)*1.1))),lo,hi,.006)]
    v,f=cloth(o,lo,hi,.0072,0);r=R_(v[:,0],v[:,1]);sk=rgb(col or L['robe']);e=ss(.050-v[:,2],-.004,.004)*ss(r,.34,.36);cc=np.tile(sk,(len(v),1))*(1+.05*np.sin(v[:,0:1]*400)*np.sin(v[:,1:2]*400));cc=mix(cc,rgb(trim or L['trim'])*.9,e*.8);q=fastmesh('lap',v,f,H._mat(CLOTH),True);a=q.data.attributes.new('Col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate([np.clip(cc,0,1),np.ones((len(cc),1))],1).astype(np.float32).ravel());a=q.data.attributes.new('rest','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',v.astype(np.float32).ravel());q.scale=(P.h,)*3;return give(P,q)
def fort(n,zt=46.):
    """Chunar: a long sandstone rock over the Ganga with the wall on its edge (our plan, not a survey). The river runs along y<0; the rock's nose points at the water"""
    nx,ny=300,200;X,Y=np.meshgrid(np.linspace(-420,520,nx),np.linspace(-130,620,ny));ed=lambda X,Y:np.sqrt(((X-40)/255)**2+((Y-150)/(118+30*np.sin(X*.012)))**2)
    nz_=fb(X*.012,Y*.012,o=5,s=4);r=ed(X,Y)+.05*nz_;top=S(r,1.10,.90);Z=zt*top*(.93+.07*nz_)+6*S(Y,-60,60)*(1-top)+2.5*nz_*(1-top)+3.5*fb(X*.05,Y*.05,o=4,s=8)*np.sin(np.clip(top,0,1)*math.pi)
    rr=np.hypot((X-235)*1.,0)*0;ra=np.exp(-((Y-(20+(X-150)*.10))/15.)**2)*S(X,130,160)*(1-S(X,390,420));hr=zt*.98*(1-np.clip((X-160)/235,0,1))+4;Z=Z*(1-ra)+np.maximum(Z*0+hr,0)*ra;Z=np.where(Y<-62,-3.,Z-4*S(Y,-40,-64))
    s=Sh('rockj');p=s.pos();x,y,z=s.xyz(p);nzz=s.xyz(s.g.outputs['Normal'])[2];g=s.noise(p,.02,8,.62);f=s.noise(p,.22,7,.64);b=s.noise(s.vec(x*.02,y*.02,z*.22),1.6,7,.6);c=s.ramp(b*.45+f*.35+g*.20,(.36,'#a87c4c'),(.50,'#d0a26a'),(.64,'#eccb94'));gr=s.ramp(f*.6+g*.4,(.36,'#7f8a48'),(.5,'#a9a763'),(.66,'#d6c68c'));c=s.mix((nzz+(f-.5)*.35).ss(.80,.92),c,gr);s.set(Base_Color=c,Roughness=.92,Specular_IOR_Level=.2);s.bump(b*.7+f*.6,.8,1.1);m=s.done();fastmesh('rock',np.stack([X,Y,Z],-1).reshape(-1,3),gridf(nx,ny),m,True)
    q=K();w=D.masonry('fortw',('#b08450','#d9ae74','#f0d09c'),3.4,1.3,.10,.7,.9,.3);P=[];k=92
    for i in range(k):
        a=i*TAU/k;cx,cy=math.cos(a),math.sin(a);x=40+255*.90*cx;yy=150+(118+30*math.sin(x*.012))*.90*cy;P.append((x,yy))
    h0=zt*.90
    for i in range(k):
        a_,b_=P[i],P[(i+1)%k];d=math.dist(a_,b_);rz=math.atan2(b_[1]-a_[1],b_[0]-a_[0]);mx,my=(a_[0]+b_[0])/2,(a_[1]+b_[1])/2
        if abs(mx-178)<9 and my<80:continue
        H_=13.;q.add(B.xf(B.box(0,0,h0-7,d+.8,4.,H_+7),(mx,my,0),rz),w)
        for j in range(int(d/3.)):q.add(B.xf(B.box(-d/2+1.5+j*3.,-1.2,h0+H_,1.9,1.2,2.3,.8),(mx,my,0),rz),w)
        if i%9==0:q.add(B.lathe(a_[0],a_[1],[(9.4,h0-16),(8.0,h0+15.5),(8.5,h0+16),(8.5,h0+17.5),(7.5,h0+17.5)],22),w);[q.add(B.xf(B.box(7.7,0,h0+17.5,1.1,2.,2.2,.8),(a_[0],a_[1],0),t),w) for t in np.arange(12)*TAU/12]
    for x,e in((166,1),(190,1)):q.add(B.lathe(x,44,[(8,h0-22),(6.8,h0+20),(7.4,h0+21),(7.4,h0+23),(6,h0+23)],20),w)
    q.add(B.box(178,46,h0+6,26,6,15),w);dk=PL('dkg','#3a2a1e',.9);q.add(B.box(178,41.6,h0-3,7,1.2,10),dk)
    hs=stonem('hsw',('#c49a66','#e6c592','#f6e2ba'),bw=3.,bh=1.4)
    for x,y,a,b_,c in((-60,170,46,20,15),(20,190,30,26,22),(95,160,40,16,13),(-110,140,22,20,12),(60,120,18,14,10)):q.add(B.box(x,y,h0,a,b_,c),hs);q.add(B.box(x,y,h0+c,a+2,b_+2,.9),hs)
    for x,y,r_ in((20,190,7.5),(-110,140,5.)):q.add(B.lathe(x,y,[(r_,h0+12),(r_,h0+24),(r_*1.05,h0+26),(r_*.9,h0+30),(r_*.5,h0+34),(.3,h0+36)],20),hs)
    q.build('fortx');return h0
def rboat(s=1.,name='rboat',deck=True):
    """a broad wooden river boat; bow to +x"""
    n,m=34,15;t=np.linspace(-1,1,n);a=np.linspace(-1,1,m);X,A=np.meshgrid(t,a,indexing='ij');w=.98*(1-np.abs(X)**3.2)+.03;d=.62;Y=np.sign(A)*np.abs(np.sin(A*math.pi/2))**.75*w;Z=(1-np.cos(A*math.pi/2)**.75)*d+.75*np.abs(X)**3.4;v=np.stack([X*3.3,Y,Z],-1).reshape(-1,3);wd=B.ground('rbw',('#3d2a1c','#6a4a2e','#93704a'),1.6,.6,.02,fine=8);o=fastmesh(name,v,gridf(m,n),wd,True);md=o.modifiers.new('s','SOLIDIFY');md.thickness=.045;k=K()
    for x in(-2.1,-1.0,.1,1.2,2.1):k.add(B.box(x,0,.40,.20,1.72*(1-abs(x/3.3)**3.2),.035),wd)
    if deck:k.add(B.box(-.2,0,.22,3.4,1.5,.03),wd)
    for e in(-1,1):
        P=[(x*3.3,e*(.98*(1-abs(x)**3.2)+.03),.62+.75*abs(x)**3.4+.01) for x in np.linspace(-1,1,40)]
        for a_,b_ in zip(P,P[1:]):k.add(B.tube(a_,b_,.035,.035,7),teak())
    q=k.build(name+'k');q.parent=o;o.scale=(s,)*3;return o
