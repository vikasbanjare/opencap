"""How an ice stupa is made. Blender -b --factory-startup -P icestupa_film.py -- still|film <shot> [<shot> ...]
Shot times are raw narration seconds; the film runs at TEMPO."""
import sys,os,math,random,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib as B,icestupa as I
from lib import V
from icestupa import H,P3,h
TEMPO=1.12;FPS=24
T=[('s01',0),('s02',1.88),('s03',5.12),('s04',8.08),('s05',10.72),('s06',13.16),('s07',16.88),('s08',19.28),('s09',22.64),('s10',26.88),('s11',30.28),('s12',32.587),('s13',36.08),('s14',38.96),('s15',43.52),('s16',46.96),('s17',49.64),('s18',52.24),('s19',55.12),('s20',56.88),('s21',58.64),('s22',61.84),('s23',64.48),('s24',67.36),('s25',71.20),('s26',74.0),('s27',78.08),('s28',81.44),('s29',84.08),('s30',87.68),('s31',89.92),('s32',92.72),('s33',94.24),('s34',98.24),('s35',101.44),('s36',103.16),('s37',105.24),('s38',109.04),('s39',113.36),('s40',117.84),('s41',122.08),('s42n',126.08),('end',130.3)]
F={a:(round(t/TEMPO*FPS),round(T[i+1][1]/TEMPO*FPS)) for i,(a,t) in enumerate(T[:-1])}
N=lambda s:F[s][1]-F[s][0]
RAW=dict(T)
def at(s,raw):return max(1,min(N(s),int((raw-RAW[s])/TEMPO*FPS)+1))          # frame inside shot s of a raw narration time
SEED=dict(farmer=1,farmer2=2,farmer3=3,woman=2,woman2=4,vol=3,vol2=4,volw=5,elder=5,child=6,boy=6,man=7,sci=1,sciw=2)
def folk(kind,loc,rz=0,seed=None,anim=None,f=(1,100),fn=None,kw={},**look):
    """rz 0 looks at the camera (-y), + turns to the picture's right"""
    p=I.body(kind,SEED[kind] if seed is None else seed,**look);p.root.location=loc;p.root.rotation_euler=(0,0,math.radians(rz))
    if anim:getattr(H,anim)(p,f[0],f[1],**kw)
    if fn:I.act(p,f[0],f[1],fn)
    return p
def cam(lens,fstop=None):c=B.cam(lens,fstop);c.data.clip_end=24000;c.data.clip_start=.03;return c
def world(n,season='winter',snow=.35,cx=0,cy=0,near=26,vil=True,mode='valley',lit='day',count=14,at_=(0,0),light={},**k):
    I.MODE=mode;r={}
    r['sun']=(I.day if lit=='day' else I.night)(**light);r['land']=I.land(cx,cy,season,snow,near,**k)
    if vil:r['houses']=I.village(n,season,count=count,at=at_)
    return r
def hide(o,ks):
    for f,v in ks:o.hide_render=v;o.keyframe_insert('hide_render',frame=int(f))
def pop(o,f,s=1.,k=6):
    for g,v in((1,.001),(f,.001),(f+k*.65,s*1.10),(f+k,s)):o.scale=(v,)*3;o.keyframe_insert('scale',frame=int(g))
def snowkey(ks,season='winter'):I.keyval(B._M['land_'+season],'snow',ks)
def inst(o,loc,rz=0,s=1.,name='i'):
    q=B.link(bpy.data.objects.new(name,o.data));q.location=loc;q.rotation_euler=(0,0,math.radians(rz));q.scale=(s,)*3;return q
def empty(loc=(0,0,0)):e=B.link(bpy.data.objects.new('e',None));e.location=loc;return e
def link2(o,fa,fb,n,r=1.):
    """keeps a unit rod (made by I.ray) between two moving points"""
    for f in range(1,n+1):
        a,b=V(fa(f)),V(fb(f));o.location=a;o.rotation_quaternion=(b-a).to_track_quat('Z','Y');o.scale=(r,r,(b-a).length)
        for p in('location','rotation_quaternion','scale'):o.keyframe_insert(p,frame=f)
def rope():return B.plain('rope','#c9a56a',.9)
def chan(name,pts,w,n,ks,speed=1.5,mat=None,bed=True,lift=.05):
    """an irrigation channel: earth banks and water whose front moves. ks=[(frame, share of the length)]"""
    p=I.smooth(pts,10);L=sum((b-a).length for a,b in zip(p,p[1:]))
    if bed:
        I.ribbon(name+'bed',p,w*1.9,B.plain('mud','#4d382c',.8,bump=.6,scale=9),lift-.035,3)
        for s in(-1,1):
            t=np.gradient(np.array([tuple(q) for q in p]),axis=0);sd=np.stack([t[:,1],-t[:,0]],1);sd/=np.linalg.norm(sd,axis=1)[:,None];q=[(a.x+d[0]*s*w*.78,a.y+d[1]*s*w*.78,a.z+lift-.02) for a,d in zip(p,sd)];I.sweep(name+'bk',q,[w*.24*(1+.3*math.sin(i*1.7+s)) for i in range(len(q))],I.furrow(),7)
    m=I.watermat('w'+name,scale=1.6/w**.5,foam=.6);o=I.ribbon(name,p,w,m,lift,5);I.runwater(m,n,speed);I.keyval(m,'front',[(f,k*L) for f,k in ks]);return o,m,L
CLAP=lambda up:(lambda p,i,n,T:_cheer(p,i,n,T,up))
def _cheer(p,i,n,T,f0):
    k=H.S01((i-f0)/9)
    if k<=0:return
    q=H.Pose(p.P);q.loc=p.loc;q.q=dict(p.q);b=.05*math.sin((i-f0)*.55)
    for S_,x in H.SD:Q=q.handq(S_,V((-x*.2,-.4,.9)),V((x*.35,-.15,1)));q.arm(S_,V((x*(.40+b*.3),-.16,1.80+b)),Q,V((x*1.,.2,-.4)));q.curl(S_,.12,thumb=.05,spread=4)
    r=H.mixp(p,q,k);p.q=r.q;p.add('chest',H.Rx(-6*k));p.add('head',H.Rx(-12*k));p.q['jaw']=H.Rx(11*k)
def lookat(P,t,amt=1.):
    w=H._loc(P,t,1);return lambda p,i,n,T:p.look(w,amt*H.S01(i/10))
# ================= shots: each builds its scene, keys 1..n and returns nothing =================
def s01(n):
    world(n,snow=.22,near=18);I.pipestand(0,0,-.3,2.5);I.fountain(0,0,2.72,2.5,.55,9000,.0125,cone=(.05,0,40));p=folk('boy',P3(1.05,.75),-18,anim='look_up',f=(1,n));folk('woman',P3(-1.0,3.4),14,anim='look_up',f=(1,n),kw=dict(shade=False))
    c=cam(24);B.move(c,[(0,(-.75,-3.5,.62),(.12,0,1.72)),(1,(-1.0,-4.1,1.25),(.1,0,2.25))],1,n)
def s02(n):
    w=world(n,snow=.30,near=34);st=[(.9,.7),(3.2,2.),(7,3.8),(12,6.),(16.5,8.2),(20,10)];o=I.stupa(0,0,0,st);f=at('s02',4.7);I.stagekeys(o,[(1,.0),(f*.3,1.2),(f*.65,3.2),(f,5),(n,5)]);e=empty()
    j,co=I.fountain(0,0,0,4.2,.7,9000,.030);p=I.pipestand(0,0,-6,1.7,.09)
    for q in(j,co,p):q.parent=e
    j.location=(0,0,1.9);co.location=(0,0,1.9)
    for g,z in((1,0),(f*.3,2.4),(f*.65,8.),(f,19.6),(n,19.6)):e.location.z=z;e.keyframe_insert('location',frame=int(g))
    pt=[(math.sin(a)*q,-math.cos(a)*q,h(math.sin(a)*q,-math.cos(a)*q)) for a,q in((-1.2,14),(-.95,13.2),(-.62,13),(-.52,14),(.25,12.6),(.36,13.4),(.7,13),(.82,14.4),(1.15,13.6),(1.3,14.5),(-1.4,15),(-.1,13.8))];H.crowd(12,('vol','woman','farmer','volw'),pt,['stand','talk'],3,1,n,(0,-60,0))
    a=w['sun'].rotation_euler.copy();w['sun'].keyframe_insert('rotation_euler',frame=1);w['sun'].rotation_euler.z=a.z+.75;w['sun'].keyframe_insert('rotation_euler',frame=n)
    c=cam(24);B.move(c,[(0,(-2.4,-8.5,1.3),(0,0,1.9)),(.35,(-5,-17,2.1),(0,0,4.2)),(1,(-13,-39,4.2),(0,0,8.6))],1,n)
def s03(n):
    world(n,snow=.25,near=16);I.pipestand(0,0,-.3,1.95);f=at('s03',6.88);I.fountain(0,0,2.17,1.75,.6,9000,.0105,on=[(1,0),(f-1,0),(f+7,1),(n,1)],cone=(.05,0,40))
    def fn(p,i,m,T_):                      # opens the hands to the bare foot of the pipe: nothing there
        k=H.S01(i/9)*(1-H.S01((i-f)/10));q=H.Pose(p.P);q.loc=p.loc;q.q=dict(p.q)
        for S_,x in H.SD:Q=q.handq(S_,V((x*.8,0,.5)),V((-x*.15,-1.,.1)));q.arm(S_,V((x*.36,-.34,.98)),Q);q.curl(S_,.1,thumb=0,spread=3)
        r=H.mixp(p,q,k);p.q=r.q;p.look(V((-.8,-.4,.3)).lerp(V((-1.2,-.6,2.6)),H.S01((i-f)/9)),1.)
    folk('vol',P3(.95,.35),-22,fn=fn,f=(1,n));st=B.stones(3,4,I.rockm(),.5)
    for i in range(7):a=i*.9;inst(st[i%3],P3(math.cos(a)*.24,math.sin(a)*.24,.03),i*50,.26)
    c=cam(28,8);B.move(c,[(0,(-.9,-3.1,.75),(.35,0,.85)),(at('s03',6.4)/n,(-.8,-3.1,1.0),(.32,0,1.0)),(1,(-.8,-3.9,1.55),(.32,0,1.95))],1,n)
def s04(n):
    world(n,snow=.25,near=14,light=dict(az=215));ic=I.stupa(.25,1.05,0,((3.1,1.5),),700,300,seed=4,icicles=520);zt=1.78;r=random.Random(4)
    s=I.Sh('bigdrop');k=s.val('fz',0.);p=s.pos();tc=s.node('ShaderNodeTexCoord');m_=s.noise(tc.outputs['Object'],2.2,6,.6);m=(k*1.5-m_).ss(0.,.18);l=s.node('ShaderNodeLayerWeight');l.inputs[0].default_value=.35;fc=I.N(s.nt,l.outputs['Facing']);nz=s.xyz(s.node('ShaderNodeNewGeometry').outputs['Normal'])[2];c0=s.mix(fc.ss(.35,1.)*.8,s.ramp(nz*.5+.5,(.0,'#f4fcff'),(.30,'#7fd0f8'),(.62,'#0b63bc'),(1.,'#04347c')),'#eafaff');co=s.mix(m,c0,'#f7fcff');s.set(Base_Color=co,Roughness=m*.35+.03,Specular_IOR_Level=.8,Emission_Color=co,Emission_Strength=.12);s.bump(m_*m,.8,.01);mat=s.done()
    f1=int(n*.74);z0=3.5;E_=lambda f:zt+.035+(z0-zt)*max(0,1-f/f1)**1.0
    v,f=B.ball(0,0,0,.055,.055,.066,n=40,m=28);d=B.mesh('drop',v,f,mat,True);d.location=(-.12,.02,z0);sp=I.K()
    for i in range(520):
        q=V((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized();sp.add(B.tube(tuple(q*.050),tuple(q*r.uniform(.056,.0625)),.0026,.0004,4),B.plain('spike','#f4fbff',.2,emit=.25))
    sp=sp.build('spikes');sp.parent=d
    for g in range(1,n+1):
        t=g;d.location.z=E_(t);w=.10*math.sin(g*.5)*(1-min(1,g/(n*.45)));sq=1+w if t<f1 else 1-.30*math.exp(-(t-f1)*.35);d.scale=(1/math.sqrt(sq),1/math.sqrt(sq),sq);d.rotation_euler=(g*.012,g*.02,g*.03);[d.keyframe_insert(q,frame=g) for q in('location','scale','rotation_euler')]
    I.keyval(mat,'fz',[(1,0),(int(n*.22),0),(int(n*.62),1.),(n,1.)])
    for g,q in((1,.3),(int(n*.35),.3),(int(n*.66),1)):sp.scale=(q,)*3;sp.keyframe_insert('scale',frame=g)
    for i in range(34):                                        # the others, falling and white below, blue above
        o=B.link(bpy.data.objects.new('dr',d.data.copy()));o.data.materials.clear();m2=B.plain('dw','#eef8ff',.2,emit=.25) if i%3 else B.plain('db','#5fbdf0',.05,emit=.2);o.data.materials.append(m2);x,y=r.uniform(-.75,.75),r.uniform(-.25,1.1);sc=r.uniform(.12,.42);zz=r.uniform(1.4,5);vv=(z0-zt)/f1*r.uniform(1.1,1.9)
        o.scale=(sc,sc,sc*1.5)
        for g in(1,n):o.location=(x,y,zz-vv*g);o.keyframe_insert('location',frame=g)
        I.linear(o)
    g=np.linspace(-1,1,190);GX,GY=np.meshgrid(g*1.0,g*.62+.30);dd=np.hypot(GX+.10,(GY-.02)*1.25);b1=I.noise3(GX*9,GY*9,0*GX,3);b1=1-np.abs(2*b1-1);b2=I.noise3(GX*23,GY*23,0*GX,5);zz=zt-.012+.050*(b1**1.6-.5)*I.S(dd,.02,.22)+.014*b2+.05*I.fb(GX*2.2,GY*2.2,o=3,s=4)*I.S(dd,.05,.4)+.35*np.maximum(GY-.35,0)-1.7*np.maximum(-GY-.02,0)**1.5;I.fastmesh('ledge',np.stack([GX,GY,zz],-1).reshape(-1,3),I.gridf(190,190),I.icemat('iceled',scale=6.,deep='#0f64b4',mid='#4aa6e4',light='#d4effc',frost=.0),True,dict(cav=np.clip(.15+.6*b1+.3*b2,0,1).ravel()))
    c=cam(50,2.4);B.move(c,[(0,(-.42,-1.15,z0+.05),(-.10,.02,z0-.05)),(f1/n,(-.46,-1.12,zt+.34),(-.10,.02,zt+.02)),(1,(-.42,-.98,zt+.30),(-.11,.02,zt+.02))],1,n,lambda k:k)
def s05(n):
    world(n,snow=.22,near=16);pts=I.smooth([(6,3.4,h(6,3.4)+.10),(3,1.6,.12),(1.2,.5,.10),(.35,.08,.10),(.06,0,.20),(0,0,.55),(0,0,1.2),(0,0,2.1),(0,0,2.9)],10);L=sum((b-a).length for a,b in zip(pts,pts[1:]));f=int(n*.62);I.seepipe(pts,.085,n,front=[(1,L-3.6),(f,L),(n,L+2)],speed=2.2);I.pipestand(0,0,2.86,2.92,.085);I.fountain(0,0,3.1,1.5,.6,7000,.0110,on=[(1,0),(f-1,0),(f+5,1),(n,1)])
    def fn(p,i,m,T_):
        k=H.S01((i-1)/12)*(1-H.S01((i-n*.55)/12));I.lean(p,38*k,.05*k,.06*k)
        for S_,x in H.SD:p.hang(S_,8,4,16)
        if k>.02:I.reach(p,'R',V((-.30,-.30,.62)).lerp(V((-.26,-.05,.8)),1-k),(0,0,1),(0,-1,-.2),.3)
        p.look(V((-1.0,-.35,.35)).lerp(V((-1.05,-.3,3.6)),H.S01((i-n*.5)/11)),1.);p.face(0,0,0,4+5*H.S01((i-n*.5)/11),6)
    folk('boy',P3(.72,.42),-20,fn=fn,f=(1,n));c=cam(30,7);B.move(c,[(0,(.75,-3.05,.95),(.22,0,.95)),(1,(-1.15,-3.35,1.25),(.22,.05,1.45))],1,n)
def s06(n):
    world(n,snow=.9,near=24,light=dict(az=238,elev=56,strength=5.8));snowkey([(1,1.0),(int(n*.75),-.4),(n,-.6)]);I.stupa(0,3,0,((6,3),),icicles=700,seed=1);I.pipestand(0,3,5,6.7,.055)
    folk('elder',P3(.75,-3.4),-30,anim='look_up',f=(1,n),kw=dict(pitch=22));d=B.mesh('drip',*B.ball(0,0,0,.030,.030,.042,n=16,m=12),B.plain('dripm','#8fd2f8',.03,emit=.35),True)
    for s0 in(int(n*.25),int(n*.62)):
        for q in range(0,13):t=q/24;d.location=(-.82,-.02,1.9-4.9*t*t);d.scale=(1,)*3 if d.location.z>.05 else (.001,)*3;d.keyframe_insert('location',frame=s0+q);d.keyframe_insert('scale',frame=s0+q)
    c=cam(25);B.move(c,[(0,(-2.9,-9.2,1.1),(.2,3,3.4)),(1,(-1.6,-8.6,1.5),(.3,3,2.7))],1,n)
def s07(n):
    world(n,'april',snow=0,near=16);o,z=I.field(-6,-3,14,14);ap=I.apricot(2,7);[inst(ap[i%2],P3(x,y),i*70,s) for i,(x,y,s) in enumerate(((-4.6,14,1.),(3.8,15.5,1.1),(8,13,.95)))];I.wall([(-6,11.4),(8,11.4)],.7,.5,5)
    # the empty channel, dry mud and stones
    pts=I.smooth([(-1.45,-3.6,z+.12),(-1.25,-1,z+.12),(-1.4,2,z+.12),(-1.15,6,z+.12),(-1.3,11,z+.12)],8);I.ribbon('dry',pts,.62,B.plain('drymud','#b7a08a',.95,bump=.9,scale=16),.05,3)
    for s in(-1,1):I.sweep('bk',[(p.x+s*.40,p.y,p.z+.02) for p in pts],[.15*(1+.3*math.sin(i*2.1+s)) for i in range(len(pts))],I.furrow(),8)
    st=B.stones(4,6,I.rockm(),.5);[inst(st[i%4],(p.x+.12*math.sin(i*9),p.y,p.z+.07),i*40,.10+.05*(i%3)) for i,p in enumerate(pts) if i%2]
    x,y=.35,.2;R_=random.Random(2);sd=B._hide(B.mesh('seed',*B.ball(0,0,0,.0075,.0075,.014,n=8,m=6),B.plain('seedm','#f2c55a',.5,emit=.25),True));per=26;bag=B.mesh('bag',*B.lathe(0,0,[(.03,-.13),(.09,-.12),(.125,-.05),(.115,.03),(.125,.06),(.10,.05),(.02,.02)],22),B.plain('bagm','#b98a4c',.95,bump=.8,scale=60),True);bag.scale=(1.05,.72,1);P=None
    def fn(p,i,m,T_):
        t=(i%per)/per;u=H.S01(t/.35)*(1-H.S01((t-.5)/.5));I.lean(p,12+5*u,.03);dip=V((-.05,-.26,1.0));out=V((-.42,-.50,.93));I.reach(p,'R',dip.lerp(out,u),(.2,-.3,.9),(-.3,-1,-.2),.75-.6*u*(t<.6));I.reach(p,'L',(.17,-.26,.98),(0,-.3,1),(-1,-.3,0),.55);p.look(V((-.45,-.9,.35)),.55);p.face(0,0,-6)
    P=folk('farmer',(x,y,z+.06),-14,fn=fn,f=(1,n));a=math.radians(-14);W=lambda q:V((x+q[0]*math.cos(a)-q[1]*math.sin(a),y+q[0]*math.sin(a)+q[1]*math.cos(a),z+.06+q[2]));bag.location=W((.12,-.27,.94))
    for i0 in range(-per,n,per):
        for j in range(60):
            s0=i0+int(per*.26)+j%7+1
            if s0<1:continue
            o=inst(sd,(0,0,0));p0=W((-.42,-.50,.92));vx=V((R_.uniform(-.9,-.1),R_.uniform(-1.5,-.2),R_.uniform(.1,.9)));o.scale=(.001,)*3;o.keyframe_insert('scale',frame=s0-1);o.scale=(1.2,)*3;o.keyframe_insert('scale',frame=s0)
            for g in range(0,14,2):t=g/24;q=p0+vx*t+V((0,0,-4.9*t*t));q.z=max(q.z,z+.07);o.location=q;o.rotation_euler=(t*9*R_.random(),t*7,0);o.keyframe_insert('location',frame=s0+g);o.keyframe_insert('rotation_euler',frame=s0+g)
    c=cam(31,7);B.move(c,[(0,(-1.0,-3.5,z+1.45),(-.18,.1,z+1.02)),(1,(-1.25,-3.9,z+1.9),(-.52,.4,z+.80))],1,n)
def s08(n):
    world(n,'april',snow=0,near=30,cy=6,light=dict(az=235,elev=52));I.keyval(B._M['mtn'],'sl',[(1,-150),(int(n*.18),0),(int(n*.86),1500),(n,1620)]);f=int(n*.42)
    I.field(-9,-9,18,22,seed=3)
    for i in range(4):I.wall([(-9.4+i*6.2,13.4),(-4.6+i*6.2,13.4)],.7,.5,i)
    mw=I.watermat('meltw',('#2f8fd8','#8fd0f8','#ffffff'),scale=.02,foam=1.,emit=.5);k=0
    for x,y in((-900,3300),(-420,4300),(260,3900),(820,3000),(1250,3500),(-620,2500),(520,5200),(60,3000),(-250,3300),(520,2700),(-700,4000),(900,4300)):
        q=I.rill(x,y)
        if len(q)>12:q=I.smooth(q[::4],5);q=[V((a_.x,a_.y,a_.z)) for a_ in q];I.ribbon('rill%d'%k,q,[(20+34*i/len(q))*(.5+y/5000) for i in range(len(q))],mw,7.,3);k+=1
    I.runwater(mw,n,300.);I.keyval(mw,'front',[(1,-50),(int(n*.30),-50),(n,2600)])
    folk('farmer2',P3(.95,-1.2,.18),-20,anim='point',f=(1,n),kw=dict(target=(-7,-1.6,6.5),hand='R'))
    c=cam(30);B.move(c,[(0,(-.5,-7.4,1.9),(.2,10,3.4)),(1,(-.35,-7.9,2.5),(.1,40,12.5))],1,n)
def flatice(n,cy=86,walls=4,frz=None):
    I.MODE='valley';out=[];z0=None
    for i in range(walls):
        y=cy+i*8.;z=h(0,y)+.62+i*.10;I.wall([(-9+.6*math.sin(i*2),y),(-4,y-.5),(1,y+.2),(5,y-.4),(9.5+.5*math.sin(i),y)],1.05,.75,i+1);m=I.freezemat('frz%d'%i);o=I.sheet(-8.8,9.2,y+.25,7.3,z,m,'sheet%d'%i,step=.16,seed=i);out.append((o,m,y,z))
    for s in(-1,1):I.wall([(s*9.4,cy-1),(s*9.9,cy+8),(s*9.2,cy+17),(s*9.8,cy+8*walls+1)],1.5,.9,9+s)
    return out
def s09(n):
    cy=86;world(n,snow=.30,cx=0,cy=cy+8,near=24,vil=False,deco=.8);S_=flatice(n,cy);f=at('s09',26.0)
    for i,(o,m,y,z) in enumerate(S_):
        b=int(n*(.06+.13*(3-i)));I.keyval(m,'frz',[(1,0),(b+6,0),(min(n,b+34),1.05),(n+1,1.05)])
        for g,d in((1,-.34),(max(2,b-6),-.26),(b+8,0),(n,0)):o.location.z=d;o.keyframe_insert('location',frame=int(g))
    x,y=.95,cy-2.3;P=folk('elder',P3(x,y),-26,anim='point',f=(1,n),kw=dict(target=(-3.5,cy+9,h(0,cy+9)+.6),hand='R'));c=cam(25);z=h(0,cy);B.move(c,[(0,(-1.4,cy-7.8,z+4.0),(.3,cy+4,z+.6)),(1,(-1.9,cy-8.8,z+6.0),(.2,cy+6,z+.3))],1,n)
def sunrays(pts,d,n,f0=1,L=26,r=.022,sp=10):
    """rays that fall one after the other on the points, with a gold spot where they land"""
    R_=random.Random(1);sm=B.plain('rayspot','#ff9a12',1,emit=2.6)
    for i,p in enumerate(pts):
        a=V(p);b=a+d*L;o=I.ray(b,a,r);s=f0+R_.randint(0,sp);ln=(a-b).length;o.scale=(1,1,.001);o.keyframe_insert('scale',frame=s);o.scale=(1,1,ln);o.keyframe_insert('scale',frame=s+7);q=B.mesh('spot',*B.lathe(0,0,[(r*6,0),(r*6,.012)],16),sm);q.location=a+V((0,0,.03));q.visible_shadow=False;pop(q,s+6)
def s10(n):
    cy=86;w=world(n,snow=.12,cx=0,cy=cy+8,near=24,vil=False,deco=.8,light=dict(elev=58,az=220,strength=5.8));S_=flatice(n,cy,4);d=I.sunvec(w['sun'])
    for i,(o,m,y,z) in enumerate(S_):
        I.keyval(m,'frz',[(1,1.05),(n,1.05)]);I.keyval(m,'melt',[(1,.05),(int(n*.35),.12),(n,.74)]);m2=I.freezemat('pud%d'%i,deep='#2a7fb8');q=I.sheet(-8.8,9.2,y+.25,7.3,z-.10,m2,'pud');I.keyval(m2,'melt',[(1,0),(n,.25)])
    R_=random.Random(5);pt=[(x*2.6+R_.uniform(-.5,.5)-.5,y+1+j*2.1+R_.uniform(-.4,.4),z+.02) for (o,m,y,z) in S_[:3] for x in range(-3,4) for j in range(3)];sunrays(pt,d,n,1,30,.030,26)
    z=h(0,cy);folk('woman2',P3(.85,cy-2.3),-22,anim='look_up',f=(1,n),kw=dict(pitch=16));c=cam(26);B.move(c,[(0,(-2.4,cy-8.6,z+6.6),(.6,cy+5,z+.4)),(1,(-1.4,cy-8.0,z+5.4),(.7,cy+4,z+.3))],1,n)
def bridgeset(n,**k):
    I.MODE='valley';x0=float(I.STREAM(0));world(n,'april',snow=0,cx=x0,cy=2,near=17,vil=True,at_=(-38,-34),**k);b=I.footbridge(6.4,2.2,1.6);b.location=(x0,0,.32);ap=I.apricot(2,7);[inst(ap[i%2],P3(x0+x,y),i*60,s) for i,(x,y,s) in enumerate(((-6.8,6,1.),(7.5,7.5,1.1),(5.6,13,1.),(-8,13,1.05)))]
    g=I.barley(.22,n=70,name='shoot');r=random.Random(4);pt=[]
    for i in range(420):
        x,y=r.uniform(-13,13),r.uniform(-8,17)
        if 3.4<abs(x) and not(abs(y)<1.5 and abs(x)<6):pt.append((x0+x,y,h(x0+x,y)-.02))
    B.scatter([g],pt,'shoots',.7,1.2,4);return x0
def s11(n):
    x0=bridgeset(n);I.stream(-20,60,.9,n,1.2,False);z=.40;folk('man',(x0+2.4,.1,z),0,anim='walk',f=(1,n),kw=dict(path=[(x0+2.3,.15,z),(x0-.2,-.10,z)]));c=cam(30);B.move(c,[(0,(x0-4.3,-4.2,1.9),(x0+1.3,0,1.05)),(1,(x0-4.0,-3.1,1.7),(x0+.1,0,1.10))],1,n)
def s12(n):
    x0=bridgeset(n,light=dict(elev=60,az=222,fill=1.1));zb=-1.25;f=int(n*.34);m=I.icemat('bice',scale=2.2,deep='#3aa0de',mid='#a6dcf7')
    v,q=B.ball(0,0,0,.62,.46,.30,n=110,m=70);v=np.array(v);nn=1+.30*I.fb(v[:,0]*4,v[:,1]*4,v[:,2]*4,5,3);v=v*nn[:,None];o=I.fastmesh('lump',v,np.array(q),m,True,dict(cav=np.clip(.6+1.6*(nn-1),0,1)));o.location=(x0-.26,-.35,zb+.20)
    g=B.plain('glint','#ffffff',.05,emit=3.)
    for i,(a,b,c_) in enumerate(((-.32,-.80,.10),(.02,-.84,.22),(.24,-.80,.06))):s=B.mesh('gl',*B.lathe(0,0,[(.001,-.05),(.008,0),(.001,.05)],8),g);s.location=(x0-.26+a,b,zb+.2+c_);[(setattr(s,'scale',(k,k,k)),s.keyframe_insert('scale',frame=max(1,f+8+i*9+j*4))) for j,k in enumerate((.001,1.4,.001))]
    I.ribbon('trick',I.smooth([(x0+.95,8,zb+.06),(x0+.8,3,zb+.05),(x0+1.0,0,zb+.05),(x0+.7,-3,zb+.05),(x0+.9,-8,zb+.05)],8),.55,I.watermat('trickw',scale=2.2),.02,5);I.runwater(B._M['trickw'],n,1.2)
    def fn(p,i,m_,T_):
        k=H.S01((i+9)/(f*.9+9));I.lean(p,62*k,.20*k,.22*k)
        for S_,x in H.SD:kn=p.g('shin'+S_)[1];I.reach(p,S_,V((x*.17,kn.y-.09,kn.z+.10)),(-x*.7,-.4,.2),(0,-.7,-.7),.4) if k>.45 else p.hang(S_,8,4+20*k,18)
        p.look(V((-.1,-2.2,.45)),.9*k);p.face(0,0,0,3*k+5*H.S01((i-f)/8),7*H.S01((i-f)/8))
    folk('man',P3(x0+.30,1.55),-8,fn=fn,f=(1,n));c=cam(27);B.move(c,[(0,(x0-.75,-4.6,-.05),(x0+.05,1.2,-.05)),(f/n,(x0-.45,-3.6,-.18),(x0+.02,.8,-.30)),(1,(x0-.25,-2.9,-.30),(x0-.08,.6,-.42))],1,n)
def s13(n):
    world(n,'winter',snow=.1,near=24,light=dict(elev=60,az=140,strength=5.6));I.iceflat(-7.5,7.5,.0,13,.02,th=.42);hp=(-.55,.62,2.06);u=I.umbrella(.42);u.location=(hp[0],hp[1],hp[2]+.52);x,y=-.18,.95
    def fn(p,i,m,T_):w=.02*math.sin(i*.22);I.reach(p,'R',((hp[0]-x)/p.P.h+.02,(hp[1]-y)/p.P.h,(hp[2]-.44)/p.P.h),(0,0,1),(-.3,-1,0),.95);p.look(V((-.5,-.9,.2 if i%52>26 else 2.1)),.75);p.face(0,0,0,4,5)
    folk('vol2',(x,y,.42),0,fn=fn,f=(1,n));folk('child',P3(1.35,-.75),-24,fn=lambda p,i,m,T_:(p.look(V((-1.6,.8,1.9)),.7),p.face(0,0,0,9+4*math.sin(i*.8),6)),f=(1,n))
    c=cam(26);B.move(c,[(0,(-1.0,-2.7,1.8),(-.1,.8,1.55)),(.3,(-1.0,-2.9,1.9),(-.1,.8,1.5)),(1,(-2.9,-9.8,6.6),(-.05,4,.9))],1,n)
R0,H0,HC,RC=4.2,.36,4.7,2.02                 # the sheet and the cone hold the same ice: 20 cubic metres each
def s14(n):
    world(n,snow=.12,near=24,light=dict(az=222,elev=50));o=I.disccone(R0,H0,HC,RC,1);o.location=(0,3,0);a,b=at('s14',39.44),at('s14',40.9)
    for f,k in((1,0),(a,0),(a+4,-.02),(b-4,1.06),(b+2,.985),(b+8,1),(n,1)):I.stage(o,max(0,min(1,k)),f)
    for x,y,rz,k,t in((1.9,-2.2,-22,'volw',1),(-2.0,-2.4,20,'boy',0),(2.75,-1.2,-30,'farmer3',1)):p=folk(k,P3(x,y),rz);I.act(p,1,n,lambda q,i,m,T_,p=p,t=t:(q.look(V((0,-1.4,.9)).lerp(V((0,-1.4,3.4)),H.S01((i-a)/22)),.42),_cheer(q,i,m,T_,b+2) if not t else q.face(0,0,0,6*H.S01((i-b)/8),6)))
    c=cam(25);B.move(c,[(0,(-3.4,-10.4,4.8),(.1,2.4,.9)),(.45,(-2.4,-10.2,3.4),(0,2.6,1.7)),(1,(2.2,-10.4,2.7),(0,2.8,1.9))],1,n)
def s15(n):
    w=world(n,snow=.10,near=24,light=dict(az=205,elev=56,strength=5.6));d=I.sunvec(w['sun']);A,C=V((-1.95,1.6,0)),V((3.55,2.6,0));m=I.icemat();a=I.disccone(R0*.86,H0*.86,HC,RC,1);a.location=A;I.stage(a,0);k=.86;co=I.stupa(C.x,C.y,0,((HC*k,RC*k),),icicles=300);hits=[[],[]];g=1.12
    def hit(o,kind):
        for s in range(900):
            p=o+d*(14-s*.02)
            if kind==0 and p.z<H0*k and (p-A).xy.length<R0*k*.95:return p
            if kind==1 and p.z>0 and (p-C).xy.length<RC*k*max(0,1-p.z/(HC*k))**1.08:return p
            if p.z<0:return None
    for q,(o,kind) in enumerate(((A,0),(C,1))):
        for i in range(-6,7):
            for j in range(-9,10):
                p=hit(V((o.x+i*g,o.y+j*g,0)),kind)
                if p:hits[kind].append(p)
    print('RAYS sheet',len(hits[0]),'cone',len(hits[1]));f=at('s15',44.0);sunrays(hits[0]+hits[1],d,n,3,22,.026,at('s15',45.4)-6)
    for g_,z in((1,1),(int(n*.55),1),(n,.45)):a.scale=(1,1,z);a.keyframe_insert('scale',frame=g_)
    s=I.freezemat('pudd',deep='#3b97cf');t=np.linspace(0,I.TAU,90);I.fastmesh('pud',np.array([[A.x,A.y,.03]]+[[A.x+math.cos(q)*R0*(.93+.05*math.sin(q*5)),A.y+math.sin(q)*R0*(.93+.05*math.sin(q*7)),.03] for q in t]),np.array([[0,i+1,(i+1)%90+1] for i in range(90)]),s,attrs=dict(edge=[3]+[0]*90));I.keyval(s,'melt',[(1,1.),(int(n*.5),1.),(n,.1)])
    folk('boy',P3(1.25,-2.6),-4,fn=lambda p,i,m_,T_:p.look(V((-1.7,.2,.9)).lerp(V((1.9,.2,1.6)),H.S01((i-n*.5)/10)),.6),f=(1,n));c=cam(22);B.move(c,[(0,(-.2,-12.2,5.2),(.05,1.4,1.5)),(1,(.4,-11.6,4.7),(.05,1.4,1.45))],1,n)
def pipeline(pts,r=.055,name='pl'):return I.sweep(name,I.smooth(pts,8),r,I.blackpipe(),12)
def highworld(n,**k):
    world(n,mode='high',snow=.08,near=22,vil=False,**k);r=random.Random(3);pr=[I.house(8,6.5,2,1),I.house(9.5,7,2,2),I.house(8.5,7,3,4)]
    for i in range(26):x,y=r.uniform(-56,60),r.uniform(222,330);inst(pr[i%3],(x,y,min(h(x-4,y-4),h(x+4,y-4),h(x,y))+.2),r.uniform(-15,15),1.)
    pp=I.poplars(3,2);B.scatter(pp,[(x,y,h(x,y)) for x,y in((r.uniform(-60,55),r.uniform(205,335)) for _ in range(70))],'pops',.8,1.2,3)
    for i in range(12):x,y=-50+(i%6)*17,196+(i//6)*-17;I.field(x,y,14,12,seed=i)
def s16(n):
    highworld(n,light=dict(az=215));I.stream(-14,150,1.5,n,2.4);d=2.55;zz=lambda x,y:h(x,y)
    pts=[(.62,5.0,zz(.6,5.1)+1.50),(.64,6.2,zz(.64,6.2)+1.46),(.70,7.8,zz(.7,7.8)+1.40),(.80,9.2,zz(.8,9.2)+1.02),(.95,10.6,zz(.95,10.6)+.45),(1.1,12,zz(1.1,12)+.14)]+[(1.1+.05*(y-12)+1.2*math.sin((y-12)*.12),y,zz(1.1+.05*(y-12)+1.2*math.sin((y-12)*.12),y)+.10) for y in range(15,215,6)];o=pipeline(pts,.06)
    for f,y in((1,0),(n,-d)):o.location=(0,y,0);o.keyframe_insert('location',frame=f)
    I.linear(o)
    for i,(k,y,x) in enumerate((('vol',5.75,.86),('volw',7.75,.92))):
        p=folk(k,(x,y,zz(x,y)));H.walk(p,1,n,[(x,y,zz(x,y)),(x,y-d,zz(x,y-d))]);ps=[];_onpipe(p,n,V((-.22,0,1.44)))
    c=cam(27,11);B.move(c,[(0,(-1.5,1.0,2.7),(.62,7,.70)),(1,(-1.7,-1.3,2.9),(.52,5,.62))],1,n)
def _onpipe(P,n,g):
    """right hand up on a pipe carried on the shoulder (added on top of a walk)"""
    for f in range(1,n+1):
        K_=P.keys;q=H.Pose(P);q.loc=P.s.J['hips']+V([K_[('pose.bones["hips"].location',a)][f] for a in range(3)])
        for b in P.s.names:q.q[b]=H.Quaternion([K_[(f'pose.bones["{b}"].rotation_quaternion',a)][f] for a in range(4)])
        Q=q.handq('R',V((.3,0,1)),V((.2,-1,.1)));t=V((g.x/P.h,-.24,g.z/P.h));q.arm('R',q.gripwr('R',t,Q),Q,V((-1,-.1,-.6)));q.curl('R',.8,thumb=.6);q.look(V((-.3,-3,1.5)),.6)
        for b in P.s.names:
            if b.endswith('R') or b in('neck','head'):
                v=q.q.get(b,H.ID);pv=K_.get((f'pose.bones["{b}"].rotation_quaternion',0),{}).get(f-1)
                if f>1 and sum(K_[(f'pose.bones["{b}"].rotation_quaternion',a)][f-1]*v[a] for a in range(4))<0:v=-v
                for a in range(4):K_[(f'pose.bones["{b}"].rotation_quaternion',a)][f]=v[a]
    H._write(P.arm,P.keys)
def kneelfn(tg,ln=34,face=5,look=None):
    """kneeling, both hands at points tg(i)->(left,right) in person space"""
    def fn(p,i,n,T_):
        q=H._kneel(p.P,(ln(i) if callable(ln) else ln)+1.5*math.sin(T_*2));p.loc=q.loc;bl={k:v for k,v in p.q.items() if k[:3] in('lid','eye','bro','jaw')};p.q=q.q;p.q.update(bl);L_,R_=tg(i)
        for S_,t in(('L',L_),('R',R_)):I.reach(p,S_,t,(0,-.35,.9),(-.35 if S_=='L' else .35,-1,-.1),.8)
        p.look(V(look(i) if look else ((L_[0]+R_[0])/2,-.9,.5)),.62)
    return fn
def s17(n):
    highworld(n,light=dict(az=222,elev=50));I.stream(-14,150,1.5,n,2.2);x,y=-1.35,.9;xs=float(I.STREAM(.2));zw=h(xs,.2)+.42;f=int(n*.40)
    a=V((xs-.28,.0,zw-.12));base=[a,a+V((.62,.30,.20)),a+V((1.22,.66,.40)),V((-.6,1.0,h(-.6,1.0)+.22)),V((.6,2.6,h(.6,2.6)+.1)),V((1.6,6,h(1.6,6)+.1)),V((2.2,14,h(2.2,14)+.1)),V((3,40,h(3,40)+.1)),V((4,90,h(4,90)+.15)),V((2,170,h(2,170)+.2))];o=pipeline(base,.062);off=V((.42,.26,.30))
    for g,k in((1,1),(4,1),(f,0),(n,0)):o.location=off*k;o.keyframe_insert('location',frame=int(g))
    X,Y,Z=-.98,1.12,h(-.98,1.12)
    sp=I.smooth(base,8);G=[min(sp,key=lambda v:abs((v-a).length-q)) for q in(.62,.98)]
    def tg(i):
        k=1-H.S01((i-4)/(f-4));q=G[0]+off*k;q2=G[1]+off*k;A=math.radians(-38);l=lambda w:V(((w.x-X)*math.cos(A)+(w.y-Y)*math.sin(A),-(w.x-X)*math.sin(A)+(w.y-Y)*math.cos(A),w.z-Z));return tuple(l(q2)),tuple(l(q))
    folk('vol2',(X,Y,Z),-38,fn=kneelfn(tg,lambda i:26+24*H.S01((i-4)/(f-4)),look=lambda i:(-.25,-1.6,.85)),f=(1,n));st=B.stones(4,5,I.rockm(),.5)
    for i,(dx,dy,s) in enumerate(((.42,.02,.42),(.40,.42,.36),(.74,.18,.34),(.15,.34,.30))):
        q=inst(st[i],a+V((dx,dy,.03)),i*70,s)
        for g,z in((1,1.4 if i==0 else 0),(f+4,1.4 if i==0 else 0),(f+12,0)):q.location.z=a.z+.03+z*(1 if i==0 else 0);q.keyframe_insert('location',frame=int(g))
        if i==0:hide(q,[(1,True),(f+4,False)])
    c=cam(30,5);B.move(c,[(0,(xs-.75,-2.35,zw+1.15),(xs+.75,.8,zw+.42)),(1,(xs-.70,-1.95,zw+.95),(xs+.72,.8,zw+.40))],1,n)
def bankset(n,up):
    I.MODE='bank';world(n,mode='bank',snow=.0,near=24,vil=False,light=dict(az=150,elev=48));I.stream(-22,60,2.2,n,2.0,False,'bstream');zs=h(float(I.STREAM(0)),0)+.42
    pr=[I.house(8,6.5,2,1),I.house(9.5,7,2,2)];[inst(pr[i%2],(x,y,min(h(x-4,y-3),h(x+4,y-3))+.1),a) for i,(x,y,a) in enumerate(((8,72,-8),(19,76,6),(29,74,-5),(13,90,3),(24,92,2),(2,88,6)))];pp=I.poplars(3,2);B.scatter(pp,[(x,y,h(x,y)) for x,y in((2,68),(4,69),(13.5,68),(15,70),(24,69),(9,84),(19,84),(-2,82),(32,80))],'pops',.7,1.,3)
    x0=float(I.STREAM(0))+.3;P_=[(x0,0,zs-.15),(-8.9,0,h(-8.9,0)+.22),(-8.0,0,h(-8.0,0)+.16),(-7,0,h(-7,0)+.15),(-5.4,0,h(-5.4,0)+.15),(-3.6,0,h(-3.6,0)+.15),(-2,0,h(-2,0)+.15),(0,0,.17),(1.2,0,.16),(2.0,0,.16)];P_+=[(2.45,0,.25),(2.6,0,.9),(2.6,0,1.7),(2.6,0,2.6)] if up else [];return I.smooth(P_,10),zs
def s18(n):
    p,zs=bankset(n,False);L=[0]
    for a,b in zip(p,p[1:]):L.append(L[-1]+(b-a).length)
    s,w,m=I.seepipe(p,.16,n,front=[(1,.1),(int(n*.42),.6),(n-3,L[-1]),(n,L[-1])],speed=3.);f=int(n*.62);sm=B._M['clear'];cl=sm.copy();s.data.materials[0]=cl;nt=cl.node_tree;b=nt.nodes['Principled BSDF'];at_=B._n(nt,'ShaderNodeAttribute',attribute_name='u');v=nt.nodes.new('ShaderNodeValue');v.name='end';q=I.N(nt,at_.outputs['Fac']).lt(I.N(nt,v.outputs[0]))*I.N(nt,b.inputs['Alpha'].links[0].from_socket);nt.links.new(q.k,b.inputs['Alpha']);ks=[(1,L[-1]*.30),(f,L[-1]),(n,L[-1])];I.keyval(cl,'end',ks)
    X=[a.x for a in p];xat=lambda l:float(np.interp(l,L,X))
    # two volunteers walk the free end down the bank and across the flat
    for i,(k,dy,lag) in enumerate((('vol',-.55,.0),('volw',.55,1.1))):
        q=folk(k,(0,0,0));a=[];m0=max(2,f)
        x1=xat(L[-1]);xs=[x1-3.0*(1-j/8)-lag for j in range(9)];H.walk(q,1,m0,[(x,dy,h(x,dy)) for x in xs]);H.stand(q,m0+1,n)
    o=I.K();rp=rope()
    for i in range(9):o.add(B.tube((2.0+.0,-.4+i*.1,.1),(2.0,-.3+i*.1,.1),.02,n=5),rp)
    c=cam(24);B.move(c,[(0,(-1.9,-21.0,12.4),(-3.2,0,4.3)),(1,(-1.9,-19.4,11.0),(-3.2,0,4.2))],1,n)
def s19(n):
    world(n,snow=.2,near=14);lv=1.30;j=I.K();gl=I.glassm('jar');x0=-.44;k=26;prof=[(.13,1.02),(.145,1.04),(.145,1.42),(.15,1.44)];y=-.30
    B.mesh('jar',*B.lathe(x0,y,prof,k),gl,True);wm=B.plain('jw','#1f8fee',.05,emit=.35);w=B.mesh('jw',*B.lathe(x0,y,[(.132,1.035),(.132,lv)],k),wm,True)
    st=I.K();[st.add(B.box(x0,y,z,.52-.03*i,.42,.25,.96),I.rockm()) for i,z in enumerate((0,.25,.5,.75))];st.add(B.box(x0,y,.98,.46,.40,.045),I.timber('#7a5233','plank'));st.build('stand')
    p=I.smooth([(x0+.12,y-.02,1.08),(x0+.24,y-.03,.98),(x0+.30,y-.04,.70),(x0+.42,y-.05,.44),(x0+.60,y-.05,.40),(x0+.76,y-.04,.56),(x0+.82,y-.03,.85),(x0+.83,y-.02,1.15),(x0+.83,y-.02,lv),(x0+.83,y-.02,1.46)],12);L=[0]
    for a,b in zip(p,p[1:]):L.append(L[-1]+(b-a).length)
    e=[l for a,l in zip(p,L) if a.z<=lv+.004][-1];f=int(n*.62);I.seepipe(p,.028,n,'hose',[(1,.05),(int(n*.15),.35),(f,e*1.02),(f+4,e*.985),(f+8,e),(n,e)],1.6,scale=9.)
    ln=I.ray((x0-.22,y-.17,lv),(x0-.21,y-.17,lv),.0065,'levelm','#ff9a12',2.4);ln.scale=(1,1,.001);ln.keyframe_insert('scale',frame=int(n*.30));ln.scale=(1,1,1.28);ln.rotation_quaternion=V((1,0,0)).to_track_quat('Z','Y');ln.keyframe_insert('scale',frame=f)
    X,Y=.62,.10;s_=.70
    def fn(q,i,m,T_):t=V((x0+.83-X,y-.02-Y,1.41-.30));I.reach(q,'R',t/q.P.h,(0,0,1),(.4,-1,0),.8);I.reach(q,'L',V((.16,-.30,.80))/q.P.h*1.,(0,0,1),(-1,-.3,0),.4);q.look(V((-.45,-.8,1.42))/q.P.h,.65);q.face(0,0,0,3+7*H.S01((i-f)/7),8*H.S01((i-f)/7))
    folk('boy',P3(X,Y,.30),0,fn=fn,f=(1,n),height=.80);B.mesh('step',*B.box(X,Y,-.05,.7,.5,.345),I.drystone());c=cam(40,6);B.move(c,[(0,(-.1,-3.75,1.5),(.14,0,.98)),(1,(.05,-3.35,1.45),(.16,0,1.02))],1,n)
def s20(n):
    p,zs=bankset(n,True);L=sum((b-a).length for a,b in zip(p,p[1:]));f=int(n*.42);I.seepipe(p,.16,n,front=[(1,L*.30),(f,L),(n,L+3)],speed=5.);I.pipestand(2.6,0,2.55,2.6,.15);H_=(zs-2.85)*.88;I.fountain(2.6,0,2.85,H_,.42,12000,.034,on=[(1,0),(f,0),(f+7,1.04),(f+11,1),(n,1)])
    x0=float(I.STREAM(0));lm=B.plain('levelm','#ff9a12',.6,emit=2.4);k=26
    for i in range(k):a=x0+.6+i*(4.6-x0)/k;o=B.mesh('dash',*B.tube((a,-.25,zs),(a+.42,-.25,zs),.075,n=8),lm);o.visible_shadow=False;hide(o,[(1,True),(2+int(i*f*.9/k),False)])
    folk('volw',P3(.6,-1.5),20,anim='look_up',f=(1,n));folk('vol2',P3(4.3,-.9),-30,anim='look_up',f=(1,n));c=cam(24);B.move(c,[(0,(-1.9,-19.4,11.0),(-3.2,0,4.2)),(1,(-1.7,-18.8,10.2),(-3.0,0,4.4))],1,n)
def s21(n):
    world(n,snow=.25,near=18);d=I.domeframe(1.7,2.5);d.location=(0,2,0);p=I.pipestand(0,0,-.05,5.6,.055);p.location=(0,2,.1);p.rotation_mode='XYZ';f=int(n*.74);A=lambda i:math.radians(58)*(1-H.S01(i/f))-math.radians(2)*math.exp(-max(0,i-f)*.3)*(i>f)*math.sin((i-f)*.8)
    for i in range(1,n+1):p.rotation_euler.y=A(i);p.keyframe_insert('rotation_euler',frame=i)
    I.linear(p);tip=lambda i,l=4.4:V((math.sin(A(i))*l,2,.1+math.cos(A(i))*l));ps=[(-2.1,.75,42,'vol',4.6),(-1.0,-1.0,26,'volw',4.6)]
    for X,Y,rz,k,l in ps:
        a=math.radians(rz)
        def hp(i,X=X,Y=Y,a=a,l=l):c0=V((X,Y,h(X,Y)));t=(tip(i,l)-c0-V((0,0,1.15))).normalized();sw=.10*math.sin(i*.42);return c0+V((0,0,1.18))+V((t.x,t.y,t.z*.6)).normalized()*(.44+sw)
        def fn(q,i,m,T_,X=X,Y=Y,a=a,hp=hp):
            w=hp(i+1)-V((X,Y,h(X,Y)));t=V((w.x*math.cos(a)+w.y*math.sin(a),-w.x*math.sin(a)+w.y*math.cos(a),w.z))/q.P.h;s=.5+.5*math.sin(i*.42);I.lean(q,-9-5*s,.09,.05);I.reach(q,'R',t,(-.1,.6,.4),(.8,-.4,0),.9);I.reach(q,'L',t+V((.02,.17,-.09)),(-.1,.6,.4),(-.8,-.4,0),.9);q.look(V((-.3 if a>.8 else .1,-2.,2.6)),.5);q.face(0,0,0,4,-4)
        folk(k,P3(X,Y),rz,fn=fn,f=(1,n));o=I.ray((0,0,0),(0,0,1),.013,'ropem','#d8b070',.0);link2(o,lambda i,hp=hp:hp(i),lambda i,l=l:tip(i,l),n)
    folk('farmer',P3(2.0,.7),-34,fn=lambda q,i,m,T_:(I.reach(q,'R',(-.30,-.42,1.30),(0,.2,1),(0,-1,.3),.15),I.reach(q,'L',(.26,-.42,1.22),(0,.2,1),(0,-1,.3),.15),q.look(V((-1.2,-1,2.6)),.5)),f=(1,n));c=cam(25);B.move(c,[(0,(-.5,-6.6,1.7),(.15,2,2.1)),(1,(-.8,-7.0,1.3),(.05,2,2.75))],1,n)
def s22(n):
    world(n,snow=.25,near=18);d=I.domeframe(1.7,2.5);d.location=(0,2.6,0);I.pipestand(0,2.6,-.05,3.5);f=at('s22',62.32)-3;I.fountain(0,2.6,3.72,3.1,.75,11000,.0125,on=[(1,0),(f,0),(f+6,1.08),(f+11,1),(n,1)],cone=(.05,0,40))
    for k,x,y,rz,t in(('vol',-1.45,-.5,16,2),('woman',1.35,-.35,-18,5),('child',.35,-1.15,-4,0),('farmer3',2.25,1.1,-30,8)):folk(k,P3(x,y),rz,fn=CLAP(f+3+t),f=(1,n))
    I.mist(0,2.6,3.0,1.5,14,f,n+30,-.3,.09,pre=False);c=cam(24);B.move(c,[(0,(-.6,-5.4,1.4),(.1,1,1.75)),(f/n,(-.6,-5.6,1.4),(.1,1,1.9)),(1,(-1.0,-7.0,1.7),(.1,1.4,3.0))],1,n)
def s23(n):
    world(n,snow=.0001,near=22,lit='night',light=dict(moon=(11,30),az=215,elev=44));snowkey([(1,-.25),(n,.95)]);I.stupa(0,4,0,((3.4,1.9),),icicles=360);I.pipestand(0,4,2.6,4.6);I.fountain(0,4,4.8,2.4,.7,9000,.0135,cone=(3.4,0,1.9))
    P=folk('volw',P3(1.55,-.3),-30,anim='look_up',f=(1,n),kw=dict(shade=False,pitch=24));folk('vol',P3(-2.3,.6),30,fn=lambda q,i,m,T_:([I.reach(q,S_,(x*.06,-.30+.012*math.sin(i*1.3),1.26),(0,-.3,1),(-x*.9,-.35,.3),.25) for S_,x in H.SD],q.look(V((.4,-2,2.2)),.4)),f=(1,n))
    I.mist(0,4,4.6,1.3,12,1,n,-.25,.09,col='#cfe4ff',seed=9,emit=.12);c=cam(24);B.move(c,[(0,(-2.7,-6.2,1.25),(.1,3,3.5)),(1,(-.9,-6.4,1.35),(.15,3,3.3))],1,n)
def s24(n):
    world(n,snow=.75,near=20,lit='night',light=dict(az=205,elev=38,strength=2.6,fill=.6));b,fc,mb,mf=I.section(5.6,2.95,2,9)
    for o in(b,fc):o.location=(0,3,0)
    f0,f1=2,int(n*.94)
    for m in(mb,mf):I.keyval(m,'grow',[(1,.22),(f0,.22),(f1,1.02),(n,1.02)])
    e=empty();p=I.pipestand(0,2.98,-6,1.6,.055);j,co=I.fountain(0,2.98,1.8,1.8,.75,9000,.0145)
    for q in(p,j,co):q.parent=e
    for g,z in((1,.55),(int(n*.36),.55),(int(n*.46),2.5),(int(n*.72),2.5),(int(n*.82),4.4),(n,4.4)):e.location.z=z;e.keyframe_insert('location',frame=g)
    folk('volw',P3(2.0,-.0),-32,fn=lambda q,i,m,T_:q.look(V((-.9,-.4,1.2+1.6*H.S01(i/m))),.6),f=(1,n));c=cam(26);B.move(c,[(0,(-1.5,-7.4,2.0),(.2,3,2.35)),(1,(-.4,-6.9,2.2),(.15,3,2.8))],1,n)
def s25(n):
    world(n,snow=.25,near=22,count=0);[inst(I.house(8,6.5,2,1),P3(3.6,6.5),-4)];o=I.stupa(-3.2,4,0,((4.2,2.4),(6.16,3.05)),icicles=0,seed=3);f=at('s25',72.9);I.stagekeys(o,[(1,0),(4,0),(f,1),(n,1)]);e=empty();p=I.pipestand(-3.2,4,-4,.7);j,co=I.fountain(-3.2,4,.9,1.6,.7,6000,.0165)
    for q in(p,j,co):q.parent=e
    for g,z in((1,4.),(4,4.),(f,5.95),(n,5.95)):e.location.z=z;e.keyframe_insert('location',frame=g)
    pr=[I.house(9.5,7,2,2),I.house(7,6,1,3)];[inst(pr[i%2],P3(x,y),a) for i,(x,y,a) in enumerate(((-18,40,8),(-6,46,-4),(15,38,6),(26,44,-8)))];I.flags((1,3.4,6.5),(-12,14,5),24,1.2,.42,n);pp=I.poplars(3,4);B.scatter(pp,[(x,y,h(x,y)) for x,y in((9.5,8),(11,10),(-9,16),(-11,18),(-13,17),(13,13))],'pops',.7,.95,2)
    folk('woman',P3(1.4,-1.6),-24,anim='point',f=(1,n),kw=dict(target=(-3.2,4,5.6),hand='R'));folk('child',P3(.15,-1.95),8,anim='look_up',f=(1,n),kw=dict(shade=False));folk('farmer2',P3(2.7,-.8),-30,fn=lambda q,i,m,T_:q.look(V((-1.6,-1.2,3.)),.45),f=(1,n))
    c=cam(24);B.move(c,[(0,(-.9,-13.6,1.9),(-.15,4,2.9)),(1,(.2,-13.4,2.1),(-.15,4,3.0))],1,n)
def s26(n):
    world(n,'april',snow=0,near=34,cy=6,vil=True,light=dict(az=215,elev=52));tk=[I.tanker(i) for i in range(3)];f0,f1=at('s26',74.3),at('s26',76.0);k=0;st=[(.3,1.4)]+[(6.1*(i/15)**(1/2.2),.9+2.15*(i/15)**.5) for i in range(1,16)];o=I.stupa(0,25,0,st,300,120,seed=3);ks=[(1,0)];wm=B.plain('blob','#3aa8f0',.05,emit=.35);bl=B._hide(B.mesh('blob',*B.ball(0,0,0,1.,n=24,m=16),wm,True))
    for r in(2,1,0):
        for c_ in range(5):
            x,y=-6.3+c_*3.15,-1+r*8.6;q=inst(tk[(r+c_)%3],P3(x,y));f=int(f0+(f1-f0)*k/14)+1
            for g,s in((1,1),(f,1),(f+2,1.06),(f+6,.001)):q.scale=(s,)*3;q.keyframe_insert('scale',frame=g)
            b=inst(bl,(x,y,2))
            for g in range(0,11):t=g/10;b.location=V((x,y,2)).lerp(V((0,25,2.5)),t)+V((0,0,5*math.sin(math.pi*t)));s=.95*math.sin(math.pi*min(1,.25+t*.7));b.scale=(s*.8,s*1.7,s*.8);b.rotation_euler=(math.cos(math.pi*t)*.9,0,0);b.keyframe_insert('rotation_euler',frame=f+2+g);b.keyframe_insert('location',frame=f+2+g);b.keyframe_insert('scale',frame=f+2+g)
            for g in(1,f+1,f+13):b.scale=(.001,)*3;b.keyframe_insert('scale',frame=g)
            k+=1;ks.append((f+11,k))
    I.stagekeys(o,ks+[(max(n,ks[-1][0]+1),15)]);g=I.barley(.32,n=60,name='may');r_=random.Random(3);a=at('s26',76.0);I.grow(g,[(1,0),(a,0),(min(n,a+18),1),(n+1,1)]);B.scatter([g],[(x,y,h(x,y)) for x,y in((r_.uniform(-17,17),r_.uniform(-8,36)) for _ in range(1500)) if math.hypot(x,y-25)>3.6],'maygrass',1.0,1.7,2);ap=I.apricot(2,7)
    for i,(x,y) in enumerate(((-5.6,19),(5.9,18.5),(-8.6,26),(8.8,27),(-7.4,11),(7.6,10.5),(-4.8,32),(5.2,33))):pop(inst(ap[i%2],P3(x,y),i*77),a+i*2,1.2,9)
    c=cam(22);B.move(c,[(0,(-.8,-20.5,11.6),(0,9,1.2)),(.55,(-.2,-19.5,11.2),(0,11,1.4)),(1,(.9,-2.0,4.2),(0,20,1.6))],1,n)
def s27(n):
    world(n,snow=.3,near=36,cy=8,vil=True,at_=(0,26),count=10);t=I.tower11();t.location=(13.2,20,h(13.2,20));o=I.stupa(-9.2,20,0,((22,12.5),(33.5,15.)),420,200,seed=5);f=at('s27',80.9);I.stagekeys(o,[(1,0),(3,0),(f,1),(n,1)]);e=empty();p=I.pipestand(-9.2,20,-4,1.2,.12);j,co=I.fountain(-9.2,20,1.5,4.2,.7,3600,.06)
    for q in(p,j,co):q.parent=e
    for g,z in((1,21.7),(3,21.7),(f,33.),(n,33.)):e.location.z=z;e.keyframe_insert('location',frame=g)
    H.crowd(22,('vol','woman','farmer','volw','woman2'),[(-22+i*1.55+.6*math.sin(i*3),-1.5+2.2*math.sin(i*1.9),0) for i in range(22)],['stand','talk'],5,1,n,(-2,-60,0));q=I.K();c=cam(24);B.move(c,[(0,(-5,-38,2.2),(-.8,20,11.5)),(1,(1.5,-43,10),(-.8,20,13.2))],1,n)
def s28(n):
    world(n,'april',snow=0,near=44,cy=4,fine=.55,vil=False,light=dict(az=220,elev=54));I.stupa(0,47,0,((33.5,15.),),420,190,icicles=700,seed=5,melt=[.25]);r=random.Random(2);pr=[I.house(8,6.5,2,1),I.house(7,6,1,3),I.house(9.5,7,2,2)];W,D=12.5,15.;zf=.30
    for i,(x,y0) in enumerate(((-13.6,8),(-10.4,-15),(10.4,-15),(13.6,8))):
        I.field(x-W/2,y0,W,D,zf,name='f%d'%i,seed=i);g=I.barley(.62,seed=i,name='b%d'%i,n=130);far=i in(0,3);s=n*(.30 if far else .46);I.grow(g,[(1,0),(s,0),(s+20,1),(n+32,1)]);I.plant(g,x-W/2,y0,W,D,zf+.04,i,.9);q=1 if x>0 else -1
        pts=[(q*(6 if far else 2),31.5,.30),(q*(10 if far else 2.0),27.5,.30),(x,y0+D+.6,.40),(x+.4*q,y0+D*.5,.46),(x,y0+.4,.46)] if far else [(q*2,31.5,.30),(q*2.0,20,.30),(q*2.2,5,.30),(q*6,1.2,.32),(x,y0+D-.6,.44),(x+.4*q,y0+D*.5,.46),(x,y0+.4,.46)]
        chan('ch%d'%i,pts,1.35,n,[(1,.05),(n*(.42 if far else .62),1),(n,1.02)],5.,lift=.10)
        for j in range(3):
            a,b_=(q*(26+j*7.5),13+j*9) if far else (x-9.5+j*9.6,y0-8-(j%2)*2.5);inst(pr[(i+j)%3],P3(a,b_),r.uniform(-8,8))
        I.wall([(x-W/2-.4,y0-.5),(x+W/2+.4,y0-.5),(x+W/2+.4,y0+D)],.8,.6,i)
    ap=I.apricot(2,7);[inst(ap[i%2],P3(x,y),i*50,1.35) for i,(x,y) in enumerate(((-21.8,4),(-22,-8),(21.8,4),(22,-8),(-5,24),(5,24),(-24,20),(24,20)))];pp=I.poplars(3,4,('#6f9a3a','#a3bf55'));B.scatter(pp,[(x,y,h(x,y)) for x,y in [(sg*(23+i*2.6),36+3*math.sin(i*2)) for i in range(9) for sg in(-1,1)]+[(r.uniform(-60,60),r.uniform(66,100)) for _ in range(40)]],'pops',.8,1.1,3)
    H.crowd(8,('farmer','woman','farmer2','woman2'),[(-6,.2,.05),(-3.4,-6,.05),(3.6,-4,.05),(6.4,2.2,.05),(-4.8,9,.05),(4.9,12,.05),(-3.8,16,.05),(3.9,-12,.05)],['stand','talk'],4,1,n,(0,-80,0));c=cam(24);B.move(c,[(0,(-4,-49,33),(0,17,3.5)),(1,(3,-52,40),(0,12,1.5))],1,n)
def s29(n):
    world(n,snow=.0001,near=18,lit='night',light=dict(moon=(-7,33),az=210,elev=42));snowkey([(1,.1),(n,1.)]);f=at('s29',86.08);zt=2.55;I.pipestand(0,1.2,-.3,zt);I.fountain(0,1.2,zt+.22,2.1,.6,9000,.0120,on=[(1,1),(int(n*.30),1),(int(n*.36),.45),(int(n*.42),.72),(f,.18),(f+5,.0),(n,0)])
    r=random.Random(3);q=[]                                   # icicles close over the nozzle
    for i in range(46):a=r.uniform(0,I.TAU);z=zt+.24-r.random()**1.5*.9;L=r.uniform(.08,.34);d=.075;q.append(B.tube((math.cos(a)*d*.8,math.sin(a)*d*.8,z),(math.cos(a)*d*1.15,math.sin(a)*d*1.15,z-L),r.uniform(.016,.034),.002,7))
    q.append(B.ball(0,0,zt+.20,.105,.105,.12,n=18,m=12));o=B.join_mesh('nzi',q,I.icemat('nz',scale=5.,mid='#b9e2f8'),True);o.location=(0,1.2,0)
    for g,s in((1,.35),(int(n*.35),.5),(f+6,1.0),(n,1.12)):o.scale=(s,s,1);o.keyframe_insert('scale',frame=g)
    folk('vol',P3(-.95,.55),18,fn=lambda q,i,m,T_:(q.look(V((.55,-1.0,2.7)),.55),q.face(0,0,0,3,9*H.S01((i-f)/8))),f=(1,n));folk('volw',P3(1.1,.75),-20,fn=lambda q,i,m,T_:(q.look(V((-.7,-1.,2.7)),.55),([I.reach(q,S_,(x*.05,-.28+.012*math.sin(i*1.3),1.24),(0,-.3,1),(-x*.9,-.35,.3),.25) for S_,x in H.SD])),f=(1,n))
    c=cam(29);B.move(c,[(0,(-.8,-4.9,1.45),(.03,1,2.25)),(1,(-.3,-3.5,1.6),(.03,1,2.0))],1,n)
def s30(n):
    world(n,snow=.9,near=16,lit='night',count=8,light=dict(az=205,elev=36,strength=2.6,fill=.7));r,Lh,zc=.115,.95,1.05;k=I.K();m=B.plain('halfp','#101116',.35);nn=26;v=[];X=(-Lh,Lh)
    for q in(1.0,1.16):                                       # the back half of the pipe, cut lengthwise
        for x in X:
            for i in range(nn+1):a=math.pi*i/nn;v.append((x,math.sin(a)*r*q,zc+math.cos(a)*r*q))
    w=nn+1;f=[]
    for i in range(nn):f+=[(i,i+1,w+i+1,w+i),(2*w+i,3*w+i,3*w+i+1,2*w+i+1),(i,2*w+i,2*w+i+1,i+1),(w+i,w+i+1,3*w+i+1,3*w+i)]
    f+=[(0,w,3*w,2*w),(nn,2*w+nn,3*w+nn,w+nn)];k.add((v,f),m);k.build('half',True)
    s=I.Sh('inside');u=s.attr('u');a=s.attr('v').abs();t=s.val('t',0.);cl=s.val('cl',0.);ps=s.pos();n1=s.noise(ps,9,6,.62);n2=s.noise(ps,40,4,.6);gap=(1.06-cl*((u*u*-9.)._('EXPONENT')*1.05+.22))+(n1-.5)*.34*cl;ice=(a-gap).ss(-.02,.03);rim=((a-gap).abs()).ss(.07,.0)
    p=s.vec((u-t)*2.2,a*2.0,t*.3);q1=s.noise(p,2.2,5,.6,1.);q2=s.noise(s.vec((u-t)*1.0,s.attr('v')*4.5,t*.5),4.,5,.6,.7);wc=s.mix(q2.ss(.56,.66)*.85,s.ramp(q1,(.3,'#0748a0'),(.7,'#1f8df0')),'#d8f1ff');ic=s.ramp(n1*.55+n2*.3+(a-gap).ss(0.,.7)*.15,(.36,'#6fbdea'),(.50,'#c4e7fa'),(.64,'#ffffff'));c=s.mix(ice,wc,ic);c=s.mix(rim*.9*cl.ss(0.,.1),c,'#ffffff');s.set(Base_Color=c,Roughness=ice*.2+.06,Emission_Color=c,Emission_Strength=.30);s.bump(n2*ice+q1*.5,.4,.006);sm=s.done()
    g=np.linspace(-1,1,80);h_=np.linspace(-1,1,16);U,V_=np.meshgrid(g,h_);I.fastmesh('cutface',np.stack([U*Lh,0*U+.012,zc+V_*r],-1).reshape(-1,3),I.gridf(80,16)[:,::-1],sm,False,dict(u=U.ravel(),v=V_.ravel()))
    f=int(n*.80);I.keyval(sm,'cl',[(1,.04),(int(n*.12),.12),(f,1.),(n,1.02)]);x=0;ks=[]
    for i in range(1,n+1):x+=.075*max(0,1-i/(f*.98))**.8;ks.append((i,x))
    I.keyval(sm,'t',ks);st=B.stones(4,5,I.rockm(),.5);[inst(st[i%4],(x_,y_,z_),i*40,s_) for i,(x_,y_,z_,s_) in enumerate(((-.62,.12,.80,.34),(.64,.12,.79,.36),(-.60,.14,.55,.50),(.66,.14,.53,.52),(-.62,.16,.2,.8),(.66,.16,.2,.8)))]
    rr=random.Random(3);o=B.join_mesh('hang',[B.tube((x_,-.02+rr.uniform(0,.1),zc-r*1.10),(x_,.0+rr.uniform(0,.1),zc-r*1.10-rr.uniform(.05,.26)),rr.uniform(.008,.017),.001,7) for x_ in [rr.uniform(-.9,.9) for _ in range(34)]],I.icemat('hang',scale=6.),True);o.location=(0,0,0)
    for g_,q in((1,.3),(n,1.)):o.scale=(1,1,q);o.location.z=(zc-r*1.1)*(1-q);o.keyframe_insert('scale',frame=g_);o.keyframe_insert('location',frame=g_)
    c=cam(34,5);B.move(c,[(0,(-.34,-1.30,1.24),(.02,0,.99)),(1,(.0,-.98,1.12),(.0,0,.99))],1,n)
def s31(n):
    w=world(n,snow=.85,near=18,lit='night',light=dict(moon=(-24,20),az=212,elev=38,fill=.8,strength=2.5));mo=[o for o in bpy.data.objects if o.name.startswith('moondisc')][0]
    for i in range(0,7):
        k=i/6;a,e=math.radians(-18+36*k),math.radians(21+11*math.sin(math.pi*k));mo.location=V((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)))*9000;mo.keyframe_insert('location',frame=1+int((n-1)*k))
    l=w['sun'][0] if isinstance(w['sun'],tuple) else w['sun'];z0=l.rotation_euler.z
    for g,d in((1,.55),(n,-.55)):l.rotation_euler.z=z0+d;l.keyframe_insert('rotation_euler',frame=g)
    y=-.1;zp=.62;pp=[(-9,3.0,h(-9,3)+.1),(-4.5,1.2,.20),(-2.6,.3,.45),(-1.4,y,zp),(0,y,zp),(1.5,y,zp),(2.0,y-.05,zp-.02)];o=pipeline(pp,.062);st=B.stones(4,5,I.rockm(),.5)
    for i,x in enumerate((-1.55,.05,1.55)):inst(st[i],(x,y+.04,zp-.06-.30*.75),i*50,.75,'prop')
    for i in range(1,n+1):o.location=(0,.012*math.sin(i*1.9)*(math.sin(i*.35)>0),.014*math.sin(i*2.3)*(math.sin(i*.35)>0));o.keyframe_insert('location',frame=i)
    ke=I.K();km=B.plain('kettle','#c9a04a',.28,.9);ke.add(B.lathe(0,0,[(.10,0),(.14,.04),(.145,.12),(.10,.20),(.045,.23),(.02,.26)],24),km);ke.add(B.tube((-.10,0,.10),(-.25,0,.22),.028,.015,10),km);[ke.add(B.tube((math.cos(a)*.12,0,.18+math.sin(a)*.16),(math.cos(a+.4)*.12,0,.18+math.sin(a+.4)*.16),.010,n=7),km) for a in(0,.4,.8,1.2,1.6,2.0,2.4,2.74)];ke=ke.build('kettle',True);kp=V((.14,-.12,1.10));wm=I.watermat('hot',scale=4.,foam=1.5,emit=.3);sp=I.smooth([(kp.x-.24,kp.y,kp.z+.02),(kp.x-.31,kp.y+.0,kp.z-.10),(kp.x-.33,kp.y+.01,zp+.06)],8);I.sweep('pour',sp,.014,wm,8);I.runwater(wm,n,2.4)
    for i in range(1,n+1):ke.location=kp;ke.rotation_euler=(0,-.62-.10*math.sin(i*.2),0);ke.keyframe_insert('rotation_euler',frame=i)
    X,Y=.42,.42;folk('woman',P3(X,Y),-6,fn=lambda q,i,m,T_:(I.lean(q,16,.03),I.reach(q,'R',((kp.x+.03-X)/q.P.h,(kp.y-Y)/q.P.h,(kp.z+.33)/q.P.h),(-1,0,.1),(0,-1,-.2),.9),I.reach(q,'L',((kp.x+.10-X)/q.P.h,(kp.y+.02-Y)/q.P.h,(kp.z+.04)/q.P.h),(0,0,1),(-1,-.4,.1),.35),q.look(V((-.5,-1.2,1.0)),.6)),f=(1,n))
    def sh(x0,rz):
        def fn(q,i,m,T_):
            j=(math.sin(i*.35)>0);dz=.014*math.sin((i+1)*2.3)*j;I.lean(q,40,.13,.10)
            for S_,s in H.SD:I.reach(q,S_,(s*.24/q.P.h,(y-.42)/q.P.h,(zp+dz)/q.P.h),(-s,0,.1),(0,-.5,-1),.9)
            q.look(V((.1,-1.5,1.15)),.65)
        return fn
    folk('vol',P3(-.85,.42),0,fn=sh(-.85,0),f=(1,n));folk('vol2',P3(1.42,.42),0,fn=sh(1.42,0),f=(1,n));I.mist(-.12,-.15,.75,.17,12,1,n,.16,.12,seed=6,drift=(-.10,-.06),emit=.15);f=int(n*.84);m2=I.watermat('cough',scale=3.,foam=1.2,emit=.2);I.ribbon('cgh',I.smooth([(2.02,y-.05,zp),(2.22,y-.08,zp-.10),(2.36,y-.10,.18),(2.42,y-.2,.05)],8),.11,m2,.0,5);I.runwater(m2,n,2.5);I.keyval(m2,'front',[(1,-1),(f,-1),(f+6,2),(n,2)])
    c=cam(28);B.look(c,(.12,-5.0,1.75),(.25,.3,1.42));B.move(c,[(0,(.12,-5.05,1.75),(.25,.3,1.42)),(1,(.12,-4.85,1.72),(.25,.3,1.42))],1,n)
def s32(n):
    world(n,snow=.25,near=18);I.stupa(-1.5,3.6,0,((5.6,2.8),),icicles=600,seed=3);I.pipestand(-1.5,3.6,4.6,6.4);I.fountain(-1.5,3.6,6.6,1.6,.6,4000,.0135,cone=(5.6,0,2.8));k=I.K();m=(B.plain('poler','#d2323a',.5),B.plain('polew','#f6f4ee',.5));[k.add(B.tube((0,0,i*.3),(0,0,i*.3+.3),.022,n=10),m[i%2]) for i in range(13)];p=k.build('pole');X,Y=.62,.05;p.location=(X-.34,Y-.40,0)
    for g,z in((1,-2.2),(int(n*.7),0),(n,0)):p.location.z=z;p.keyframe_insert('location',frame=g)
    folk('sciw',P3(X,Y),-16,fn=lambda q,i,m_,T_:(I.reach(q,'R',(-.31/q.P.h,-.42/q.P.h,1.30+.05*math.sin(i*.4)),(0,0,1),(-.3,-1,0),.9),q.look(V((-.8,-.5,2.6)),.5)),f=(1,n));bd=B.mesh('board',*B.box(0,0,0,.24,.32,.012),B.plain('boardm','#8a5a34',.6));pa=B.mesh('sheetp',*B.box(0,0,.012,.21,.28,.003),B.plain('paper','#fbf8f0',.8));pa.parent=bd;X2,Y2=1.62,.35;bd.location=(X2-.08,Y2-.38,1.10);bd.rotation_euler=(-.75+1.5,0,-.2)
    folk('sci',P3(X2,Y2),-20,fn=lambda q,i,m_,T_:(I.reach(q,'L',(.17,-.33,1.12),(0,-.3,1),(-1,-.4,0),.6),I.reach(q,'R',(-.03+.03*math.sin(i*.9),-.44,1.19+.012*math.sin(i*1.7)),(.2,-.3,1),(.2,-1,-.2),.7),q.look(V((-.1,-.8,1.0)) if i%30>14 else V((-1.6,-.7,2.2)),.55)),f=(1,n));c=cam(28,8);B.move(c,[(0,(-.6,-5.2,1.6),(.35,1,1.75)),(1,(-.2,-4.6,1.6),(.45,1,1.7))],1,n)
def s33(n):
    world(n,snow=.05,near=16);I.stupa(.4,9.5,0,((5.6,2.8),),icicles=400,seed=3);I.pipestand(.4,9.5,4.6,6.4);I.fountain(.4,9.5,6.6,1.6,.6,4000,.017,cone=(5.6,0,2.8));X=(-1.17,-.39,.39,1.17);sc=1.55;y=.6;f=[at('s33',94.5),at('s33',95.1),at('s33',95.75)]
    for i,x in enumerate(X):
        b,w=I.bucket();b.scale=(sc,)*3;b.location=(x,y,.02);b.rotation_mode='XYZ'
        if i<3:                                             # three buckets go over, their water runs away to the front
            g=f[i]
            for q,a in((1,0),(g,0),(g+3,-.10),(g+10,1.45),(g+13,1.36),(g+16,1.40)):b.rotation_euler=(a,0,.12*(i-1));b.location=(x,y-.10*min(1,max(0,a)),.02+.22*min(1,max(0,a)));b.keyframe_insert('rotation_euler',frame=q);b.keyframe_insert('location',frame=q)
            hide(w,[(1,False),(g+9,True)]);p=I.smooth([(x,y-.5,.10),(x+.06,y-1.,.05),(x-.10*(1-i)*2.2,y-1.7,.05),(x-.25*(1-i),y-2.6,.05),(x-.5*(1-i),y-4.4,.05)],10);m=I.watermat('run%d'%i,('#0f6cb8','#3ba4e6','#eaf8ff'),2.4,foam=.8);I.ribbon('r%d'%i,p,[.40+.42*math.sin(min(1,j/len(p)*1.7)*1.5)+.07*math.sin(j*1.1+i) for j in range(len(p))],m,.035,9);I.runwater(m,n,1.6);I.keyval(m,'front',[(1,-1),(g+7,-.4),(g+34,3.4),(n+40,4.3)])
        else:                                               # the fourth freezes
            g=int(n*.56);o=I.stupa(x,y,.02+.34*sc*.80,((.03,.24),(.62,.255)),200,90,seed=6,mat=I.icemat('small',scale=7.));I.stagekeys(o,[(1,0),(g,0),(min(n,g+20),1),(n+30,1)]);hide(o,[(1,True),(g-2,False)])
    folk('sci',P3(.15,2.1),-3,fn=lambda q,i,m_,T_:(q.look(V((-.9+.6*(i>f[1])+.5*(i>f[2]),-1.5,.4)).lerp(V((1.0,-1.4,.9)),H.S01((i-n*.56)/9)),.6),q.face(0,0,-4,4,-3)),f=(1,n));c=cam(29);B.move(c,[(0,(-.15,-4.4,2.4),(.0,.8,.98)),(1,(.12,-4.1,2.35),(.0,.7,.88))],1,n)
def twov(n,**k):
    """the lower village in front, the upper one with its ice cone behind, one stream between them"""
    I.MODE='valley';world(n,snow=.12,cx=-30,cy=4,near=26,vil=False,**k);xs=lambda y:float(I.STREAM(y));pr=[I.house(8,6.5,2,1),I.house(9.5,7,2,2),I.house(7,6,1,3),I.house(8.5,7,3,4)]
    for i,(x,y,a) in enumerate(((-14,34,-10),(-3,30,-14),(-10,46,4),(-62,30,14),(-70,42,10),(-8,176,-6),(4,184,4),(-22,190,3),(-46,186,8),(-60,178,10),(-34,204,-4),(-12,200,3))):inst(pr[i%4],(x,y,min(h(x-3,y-3),h(x+3,y-3))+.1),a)
    pp=I.poplars(3,3);r=random.Random(5);B.scatter(pp,[(x,y,h(x,y)) for x,y in [(-19+i*1.9,27+.5*(i%2)) for i in range(8)]+[(-66+i*2,25) for i in range(5)]+[(r.uniform(-66,6),r.uniform(168,205)) for _ in range(30)]],'pops',.7,1.1,3);I.stream(-30,330,1.7,n,1.6);I.stupa(-19,150,h(-19,150)-.3,((14,7),),icicles=100,seed=2);I.fountain(-19,150,h(-19,150)+14.6,4,.7,1500,.06);return xs
def s34(n):
    xs=twov(n);x=xs(3);folk('farmer3',P3(x+4.6,3.4),-26,anim='point',f=(1,n),kw=dict(target=(x+10,150,h(0,150)+9),hand='R') if 0 else dict(target=(x+1.2,20,1.6),hand='R'));folk('woman2',P3(x+5.7,3.0),-34,anim='stand',f=(1,n));folk('farmer2',P3(x+6.7,3.9),-40,anim='stand',f=(1,n));z=h(x+4,-4);c=cam(26);B.move(c,[(0,(x+7,2.,15),(x+15,120,6)),(.5,(x+5.6,-4.2,5.2),(x+7,60,2.6)),(1,(x+3.7,-3.2,z+1.9),(x+5.35,6,z+1.25))],1,n)
def s35(n):
    xs=twov(n);x=xs(3);X,Y=x+4.9,2.6;folk('woman2',P3(X,Y),-14,anim='talk',f=(1,n));folk('farmer3',P3(X+.80,Y+.70),-24,anim='stand',f=(1,n));folk('farmer2',P3(X-.66,Y+.85),6,anim='stand',f=(1,n));z=h(X,Y);c=cam(33,6);B.move(c,[(0,(X-.45,Y-3.5,z+1.6),(X+.04,Y+.2,z+1.16)),(1,(X-.25,Y-3.1,z+1.55),(X+.04,Y+.2,z+1.18))],1,n)
def s36(n):
    world(n,snow=.2,near=16);f=int(n*.62);I.stupa(-1.9,12,0,((6,3.1),),icicles=300,seed=2);I.pipestand(-1.9,12,5,6.8);I.fountain(-1.9,12,7,2.4,.6,5000,.022,cone=(6,0,3.1),on=[(1,1),(int(n*.35),1),(f+3,0),(n,0)]);v,w=I.valve(.075);v.location=(-.12,.15,.27);pipeline([(5.5,1.6,.12),(2.2,.6,.14),(.9,.2,.24),(0,.15,.27),(-.8,.15,.27),(-1.7,.6,.2),(-3,2.2,.12),(-2.6,8.6,.12)],.075)
    for i in range(1,n+1):w.rotation_euler.z=-5.2*H.S01((i-3)/(f-3));w.keyframe_insert('rotation_euler',frame=i)
    I.linear(w);st=B.stones(3,5,I.rockm(),.5);[inst(st[i],(x,y,z),a,s) for i,(x,y,z,a,s) in enumerate(((-.52,.17,.05,0,.42),(.34,.2,.05,50,.42)))];sl=B.mesh('slab',*B.box(.56,-.42,-.1,.62,.44,.40,.9),I.drystone());X,Y=-.06,.66
    def tg(i):                                               # the hands turn with the wheel, then let go and take a new grip
        a=5.2*H.S01((i-2)/(f-3));u=(a/.9)%1;o=-.9*u if u<.85 else -.765*(1-(u-.85)/.15);r=math.radians(-6);out=[]
        for t in(.35+o,math.pi+.35+o):w=V((-.12+math.cos(t)*.205-X,.15+math.sin(t)*.205-Y,.27+.45+(.05 if u>=.85 else 0)));out.append((( w.x*math.cos(r)+w.y*math.sin(r))/.97,(-w.x*math.sin(r)+w.y*math.cos(r))/.97,w.z/.97))
        return out
    folk('elder',P3(X,Y),-6,fn=kneelfn(tg,9,look=lambda i:(.12,-1.1,.72)),f=(1,n));k=I.K();pm=B.plain('paper','#fffaf0',.8);k.add(([(-.15,-.105,0),(0,-.105,.030),(0,.105,.030),(-.15,.105,0),(.15,-.105,0),(.15,.105,0)],[(0,1,2,3),(1,4,5,2)]),pm);k.add(B.ball(.09,-.05,.028,.018,.018,.006,n=14,m=8),B.plain('seal','#b8202c',.5));p=k.build('order');P0=V((.55,-.46,.31))
    for g,z,a in((1,.30,.5),(int(n*.22),0,0),(n,0,0)):p.location=P0+V((0,0,z));p.rotation_euler=(.12,a,.3);p.keyframe_insert('location',frame=g);p.keyframe_insert('rotation_euler',frame=g)
    c=cam(32,6);B.move(c,[(0,(.50,-3.3,1.35),(.16,.3,.66)),(1,(.22,-3.0,1.38),(.10,.4,.72))],1,n)
def s37(n):
    world(n,snow=.3,near=18,lit='night',light=dict(dusk=True,az=200,elev=30,strength=3.,fill=.75));snowkey([(1,-.1),(int(n*.5),.4),(n,.95)]);m,cu,l=I.mast(2.6);m.location=P3(-1.05,.9)
    for i in range(1,n+1):cu.rotation_euler.z=i*.55;cu.keyframe_insert('rotation_euler',frame=i)
    I.linear(cu);a=at('s37',107.0);f=at('s37',107.56);I.keyval(l.data.materials[0],'e',[]) if 0 else None;b=l.data.materials[0].node_tree.nodes['Principled BSDF'].inputs
    for g,c_,e in((1,'#ff8a2a',3.),(a-1,'#ff8a2a',3.),(a+1,'#2ee07a',9.),(n,'#2ee07a',9.)):b['Emission Color'].default_value=B.rgb(c_);b['Base Color'].default_value=B.rgb(c_);b['Emission Strength'].default_value=e;[b[q].keyframe_insert('default_value',frame=g) for q in('Emission Color','Base Color','Emission Strength')]
    v,w=I.valve(.085,'#e8b02c');v.location=(.25,.1,.45);mo=B.mesh('motor',*B.box(.25,.1,.86,.26,.26,.30),B.plain('motorm','#e9edf0',.4));cb=B.plain('cable','#22252b',.5);I.sweep('cable',I.smooth([(-1.05,.72,1.2),(-.95,.5,.5),(-.6,.3,.12),(-.1,.2,.2),(.1,.1,.75),(.14,.1,.95)],8),.012,cb,7)
    for i in range(1,n+1):w.rotation_euler.z=4.5*H.S01((i-a)/16);w.keyframe_insert('rotation_euler',frame=i)
    pts=I.smooth([(-6,1.2,.12),(-2.6,.4,.25),(-1.2,.1,.43),(0,.1,.45),(1.0,.1,.45),(1.75,.5,.35),(2.05,2.2,.15),(1.55,3.9,.12),(1.12,4.4,.2),(1.0,4.5,.8),(1.0,4.5,1.8),(1.0,4.5,2.9)],10);L=sum((q-p).length for p,q in zip(pts,pts[1:]));lv=5.9;I.seepipe(pts,.085,n,'auto',[(1,lv),(a+3,lv),(f+14,L),(n,L+3)],3.);I.pipestand(1.0,4.5,2.85,2.92,.085);I.fountain(1.0,4.5,3.1,2.5,.7,9000,.0145,on=[(1,0),(f+13,0),(f+20,1),(n,1)]);st=B.stones(3,5,I.rockm(),.5);[inst(st[i],(x,.1,.15),i*50,.75) for i,x in enumerate((-.25,.75))]
    folk('sci',P3(.15,2.3),-10,fn=lambda q,i,m_,T_:(q.look(V((-1.0,-1.2,1.1)).lerp(V((.9,-.6,3.4)),H.S01((i-f-10)/9)),.5),q.face(0,0,0,3,5)),f=(1,n));c=cam(26);B.move(c,[(0,(-1.7,-2.6,1.75),(-.75,.9,1.62)),(at('s37',106.56)/n,(-1.2,-3.3,1.5),(-.35,.8,1.35)),(1,(-.5,-5.6,1.7),(.35,1.6,1.95))],1,n)
def s38(n):
    I.MODE='valley';I.day(40,232,4.3,.42,sky=('#1a55b8','#6ea8e8'));I.land(0,0,'winter',1.6,24,far=False,deco=.8);I.mountains('winter',seed=11,snowline=350);pn=I.pines(3);r=random.Random(4);pt=[]
    while len(pt)<330:
        x,y=r.uniform(-70,70),r.uniform(14,120)
        if r.random()<18/y+.25:pt.append((x,y,h(x,y)-.2))
    B.scatter(pn,pt,'pines',.55,1.05,4);wm=I.Sh('cube');p=wm.pos();q=wm.noise(p,3.,4,.6);l=wm.node('ShaderNodeLayerWeight');fc=I.N(wm.nt,l.outputs['Facing']);wm.set(Base_Color=wm.mix(fc,wm.ramp(q,(.3,'#0f6fce'),(.7,'#46b0f4')),'#d9f2ff'),Roughness=.06,Emission_Color='#2a90e6',Emission_Strength=.25);cm=wm.done();a=.86;L_,R_=-1.95,2.2;y=-.3
    cb=B.mesh('cube',*B.box(0,0,0,a,a,a),cm);md=cb.modifiers.new('b','BEVEL');md.width=.05;md.segments=3;dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(cb.evaluated_get(dg));cb.modifiers.clear();cb.data=me;B._hide(cb);S7=[(-.95,0),(0,0),(.95,0),(-.48,1),(.48,1)];S7=[(-.93,0,0),(0,0,0),(.93,0,0),(-.93,0,1),(0,0,1),(.93,0,1),(0,0,2)];f1=at('s38',110.08);g=at('s38',111.64)
    for i,(dx,dy,k) in enumerate(S7):pop(inst(cb,(L_+dx,y,.06+k*(a+.03))),2+i*2)
    pop(inst(cb,(R_,y,.06)),f1,1.,8);HH,RR=3.6,1.75
    for j,(x,s) in enumerate(((L_,3),(R_,3))):
        o=I.stupa(x,4.2,.0,((.15,.9),(1.2,1.15),(2.5,1.5),(HH,RR)),300,130,seed=3,mat=I.icemat('icesw',deep='#1674be',mid='#6dbcec',frost=.1));I.stagekeys(o,[(1,0),(g-2,0),(min(n-6,g+20),3),(n+40,3)]);m=I.watermat('cw%d'%j,scale=2.2,foam=.7);w=.95 if j==0 else .30;I.ribbon('cwr%d'%j,I.smooth([(x,y+.4,.12),(x+.06,1.0,.12),(x-.05,2.0,.12),(x,3.3,.12)],8),w,m,.02,6);I.runwater(m,n,2.);I.keyval(m,'front',[(1,-1),(g-14,-1),(g+2,3.2),(n,3.2)]);I.pipestand(x,4.2,-.3,HH+.35,.05);J=I.fountain(x,4.2,HH+.6,1.1,.6,4000,.0135,on=[(1,0),(g-3,0),(g+3,1),(n,1)])
    folk('sciw',P3(.35,2.7),-2,fn=lambda q,i,m_,T_:(q.look(V((-1.5,-1.4,1.5)).lerp(V((1.4,-1.4,1.2)),H.S01((i-f1)/8)),.55),q.face(0,0,0,4,5)),f=(1,n));c=cam(25);B.move(c,[(0,(-.9,-9.8,3.5),(.0,1.4,1.95)),(1,(.6,-10.0,3.9),(.12,1.8,2.0))],1,n)
def s39(n):
    world(n,'april',snow=0,near=28,cy=6,light=dict(az=222,elev=50));f=n*.62;o=I.stupa(-1.2,17,0,((8.2,4.2),(6.6,3.9),(5.0,3.5)),icicles=0,seed=5,melt=[.35,.6,.85]);I.stagekeys(o,[(1,0),(n,1.8)]);I.pipestand(-1.2,17,3,9.4,.06);zf=.24;W,D=5.6,11.
    ap=I.apricot(3,7,1.3);[inst(ap[i%3],P3(x,y),i*66,s) for i,(x,y,s) in enumerate(((-3.6,-1.4,1.25),(6.6,9,1.3),(-7.4,8,1.3),(-8.6,16,1.3),(7.8,17,1.35),(4.6,23,1.2),(-7,25,1.2)))]
    for i,x in enumerate((-3.6,2.9)):
        y0=-1.2 if i else 1.4;d=D if i else 8.6;I.field(x-W/2,y0,W,d,zf,name='sf%d'%i,seed=i);g=I.barley(.42,seed=i,name='sb%d'%i,n=140);I.grow(g,[(1,.0),(n*.22,.05),(n*.8,1),(n+30,1)]);I.plant(g,x-W/2,y0,W,d,zf+.04,i,.85)
    chan('main',[(-.9,13.2,.22),(-.55,11,.22),(-.35,7,.24),(-.35,3,.24),(-.3,-1,.22),(-.5,-6,.18)],.62,n,[(1,.12),(n*.55,1),(n,1.02)],2.4,lift=.10);r=random.Random(5);pm=B._hide(B.mesh('petal',[(-.018,-.013,0),(.018,-.013,.004),(.018,.013,0),(-.018,.013,.006)],[(0,1,2,3)],B.plain('petal','#fbd3da',.6,emit=.15)))
    for i in range(70):
        q=inst(pm,(0,0,0),0,r.uniform(.8,1.6));x,y,z=r.uniform(-5.5,1.5),r.uniform(-4.5,2),r.uniform(1,5.5)
        for g in(1,n//2,n):t=g/24;q.location=(x+.5*t+.15*math.sin(g*.2+i),y+.1*t,max(.3,z-.55*t));q.rotation_euler=(t*2+i,t*3,i);q.keyframe_insert('location',frame=g);q.keyframe_insert('rotation_euler',frame=g)
    folk('woman',P3(.62,1.1,.02),-14,fn=lambda q,i,m,T_:(I.lean(q,10,.02),q.look(V((-.7,-1.6,.5)).lerp(V((-.2,-3,1.7)),H.S01((i-n*.45)/12)),.5),q.face(0,0,0,4+4*H.S01((i-n*.5)/9),7)),f=(1,n));c=cam(26);B.move(c,[(0,(-1.7,-6.0,4.3),(-.4,9,2.4)),(1,(.3,-4.3,2.0),(-.15,8,2.0))],1,n)
def s40(n):
    world(n,snow=.16,near=30,cy=0,vil=False,back=1.1,light=dict(az=236,elev=42));I.glacier();o=I.stupa(0,24,0,((33.5,15.),),icicles=500,seed=5);I.pipestand(0,24,32,35,.12);I.fountain(0,24,35.4,4,.7,2600,.07,cone=(33.5,0,15));H.crowd(16,('vol','woman','farmer','volw'),[(-13+i*1.8+math.sin(i*4),2.+1.8*math.sin(i*2.3),0) for i in range(16)],['stand','talk'],6,1,n,(0,-60,0));c=cam(26);B.move(c,[(0,(-9,-26,3),(0,24,13)),(.25,(-14,-52,9),(0,30,16)),(1,(-165,-560,150),(-20,700,128))],1,n)
def s41(n):
    world(n,snow=.0001,near=24,lit='night',light=dict(moon=(13,33),az=214,elev=44));snowkey([(1,-.2),(n,1.1)]);nt=bpy.context.scene.world.node_tree
    tc=[x for x in nt.nodes if x.type=='TEX_COORD'][0];mp=B._n(nt,'ShaderNodeMapping')                      # the stars turn: a whole night in one shot
    for lk in list(nt.links):
        if lk.from_node==tc and lk.to_node.type=='TEX_VORONOI':nt.links.new(mp.outputs[0],lk.to_socket)
    nt.links.new(tc.outputs['Generated'],mp.inputs[0])
    for g,a in((1,0),(n,.42)):mp.inputs['Rotation'].default_value=(.0,a,a*.3);mp.inputs['Rotation'].keyframe_insert('default_value',frame=g)
    o=I.stupa(0,6,0,((.5,.8),(2.2,1.5),(4.2,2.3),(6.2,3.1)),seed=1);f=int(n*.9);I.stagekeys(o,[(1,.3),(f,3),(n+1,3)]);e=empty();p=I.pipestand(0,6,-5,1.1);j,co=I.fountain(0,6,1.35,2.3,.75,9000,.0155)
    for q in(p,j,co):q.parent=e
    for g,z in((1,.6),(f*.33,2.0),(f*.66,4.0),(f,5.9),(n,5.9)):e.location.z=z;e.keyframe_insert('location',frame=int(g))
    folk('boy',P3(.85,-1.3),-28,anim='look_up',f=(1,n),kw=dict(shade=False,pitch=20));folk('elder',P3(1.42,-.85),-32,fn=lambda q,i,m,T_:q.look(V((-1.6,-1.6,2.3)),.5),f=(1,n));
    la=I.K();lm=B.plain('lamp2','#ffb04a',.5,emit=9.);la.add(B.box(0,0,0,.13,.13,.20),lm);[la.add(B.box(a*.07,b*.07,-.01,.02,.02,.23),B.plain('iron','#2a2420',.5)) for a in(-1,1) for b in(-1,1)];la.add(B.box(0,0,.21,.18,.18,.03),B.plain('iron','#2a2420',.5));la=la.build('lantern');la.location=P3(.42,-1.6,.02);pl=bpy.data.lights.new('lan','POINT');pl.energy=26;pl.color=(1,.62,.28);pl.shadow_soft_size=.08;q=B.link(bpy.data.objects.new('lan',pl));q.location=P3(.42,-1.8,.45)
    c=cam(24);B.move(c,[(0,(-1.2,-6.6,1.5),(.25,5,2.7)),(1,(-2.0,-7.2,1.6),(.15,5,3.5))],1,n)
def s42(n):
    world(n,'april',snow=0,near=18,lit='night',light=dict(dusk=True,az=238,elev=24,strength=3.6,fill=.8));zf=.1;x0,y0,W,D=-8.4,-6,17,18;I.field(x0,y0,W,D,zf);g=I.barley(.55,n=150,ears=True,name='lastb');I.plant(g,x0,y0,W,D,zf+.02,3,.8);zt=2.5;I.pipestand(0,0,-.3,zt)
    fg=bpy.context.scene.world.node_tree.nodes['Background'].inputs[1];su=[o for o in bpy.data.objects if o.type=='LIGHT'][0]
    for f,a,b in((1,1.0,4.2),(n,.55,2.0)):fg.default_value=a;fg.keyframe_insert('default_value',frame=f);su.data.energy=b;su.data.keyframe_insert('energy',frame=f)
    su.data.color=(1,.72,.55);su.data.keyframe_insert('color',frame=1);su.data.color=(.62,.75,1);su.data.keyframe_insert('color',frame=n);wd=g.data.shape_keys
    s=I.Sh('lastdrop');k=s.val('fz',0.);tc=s.node('ShaderNodeTexCoord');m_=s.noise(tc.outputs['Object'],30.,5,.6);m=(k*1.6-m_).ss(0.,.2);l=s.node('ShaderNodeLayerWeight');fc=I.N(s.nt,l.outputs['Facing']);co=s.mix(m,s.ramp(fc,(0,'#1d86d8'),(1,'#d8f2ff')),s.ramp(m_*.6+fc*.5,(.3,'#a8dcf8'),(.7,'#ffffff')));s.set(Base_Color=co,Roughness=m*.4+.03,Emission_Color=co,Emission_Strength=m*.12+.25,Specular_IOR_Level=.8);dm=s.done();v,f=B.lathe(0,0,[(.001,.062),(.012,.048),(.026,.022),(.033,-.004),(.030,-.022),(.018,-.036),(.001,-.041)],28);d=B.mesh('ldrop',v,f,dm,True);d.location=(-.062,-.045,zt+.10);d.parent=None
    f1=at('s42',127.6);f2=at('s42',128.48)
    for q,sc in((1,.05),(int(n*.12),.2),(f1,.92),(n,1.0)):d.scale=(sc,)*3;d.location.z=zt+.13-.062*sc;d.keyframe_insert('scale',frame=q);d.keyframe_insert('location',frame=q)
    I.keyval(dm,'fz',[(1,0),(f2-6,0),(min(n-4,f2+14),1.),(n+1,1.)]);r=random.Random(2);sp=I.K()
    for i in range(150):q=V((r.gauss(0,1),r.gauss(0,1),r.gauss(0,.9))).normalized();b=V((q.x*.030,q.y*.030,q.z*(.050 if q.z>0 else .036)-.002));sp.add(B.tube(tuple(b*.9),tuple(b+q*r.uniform(.003,.011)),.0017,.0003,5),B.plain('spk','#e6f6ff',.15,emit=.25))
    sp=sp.build('spk');sp.parent=d
    for q,sc in((1,.3),(f2,.3),(min(n-3,f2+14),1.)):sp.scale=(sc,)*3;sp.keyframe_insert('scale',frame=q)
    folk('woman2',P3(2.5,3.4,.05),-24,fn=lambda q,i,m,T_:(q.look(V((-1.2,-1.6,2.3)),.5),q.face(0,0,0,3,6)),f=(1,n));c=cam(27,3.5);B.move(c,[(0,(-1.5,-6.0,1.5),(.15,0,1.75)),(.42,(-1.0,-3.0,2.1),(.04,0,2.25)),(1,(-.28,-.52,zt+.10),(-.035,0,zt+.035))],1,n)
def s42n(n):
    """the right night: water rises in the dark, falls on the finished cone and stays; replaces s42 (a dusk field), which a reviewer found did not match the last words"""
    world(n,snow=.8,near=26,lit='night',light=dict(moon=(-11,30),az=214,elev=44));o=I.stupa(0,9,0,((.5,.8),(4,2.2),(8,4.),(12,5.6)),seed=1);I.stagekeys(o,[(1,2.7),(int(n*.9),3),(n+1,3)])
    e=empty();p=I.pipestand(0,9,-5,1.1);j,co=I.fountain(0,9,1.35,2.6,.8,9000,.022)
    for q in(p,j,co):q.parent=e
    for g,z in((1,10.6),(int(n*.9),11.7),(n,11.7)):e.location.z=z;e.keyframe_insert('location',frame=g)
    folk('boy',P3(-1.05,-1.2),30,anim='look_up',f=(1,n),kw=dict(shade=False,pitch=20));folk('elder',P3(1.35,-.8),-28,fn=lambda q,i,m,T_:q.look(V((-1.2,-1.6,2.6)),.5),f=(1,n));folk('woman2',P3(2.1,-.2),-34,fn=lambda q,i,m,T_:q.look(V((-1.2,-1.6,2.6)),.5),f=(1,n))
    la=I.K();lm=B.plain('lamp2','#ffb04a',.5,emit=9.);la.add(B.box(0,0,0,.13,.13,.20),lm);la.add(B.box(0,0,.21,.18,.18,.03),B.plain('iron','#2a2420',.5));la=la.build('lantern');la.location=P3(.35,-1.5,.02);pl=bpy.data.lights.new('lan','POINT');pl.energy=40;pl.color=(1,.62,.28);pl.shadow_soft_size=.08;q=B.link(bpy.data.objects.new('lan',pl));q.location=P3(.35,-1.7,.45)
    c=cam(23);B.move(c,[(0,(-3.0,-3.5,8.5),(0,9,12.0)),(.45,(-2.2,-8.2,2.6),(.1,8,6.6)),(1,(-1.4,-9.6,1.5),(.1,8,5.9))],1,n)
if __name__=='__main__':
    a=B.args();mode=a[0]
    for s in a[1:]:
        t=time.time();B.reset(3);n=N(s)
        try:
            globals()[s](n);I.air();B.setup(16 if mode=='still' else 12,blur=mode!='still')
            if mode=='still':
                for i,k in enumerate((.15,.9)):t1=time.time();B.still(f'i-{s}-{i}',max(1,int(n*k)),40);print('FRAME',round(time.time()-t1,1),'s')
            else:B.film('kf-icestupa/'+s,1,n)
            print('SHOT',s,n,'frames',round(time.time()-t,1),'s')
        except Exception as e:
            import traceback;traceback.print_exc();print('FAILED',s,e)
