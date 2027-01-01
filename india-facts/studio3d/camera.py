"""Cinema camera for scenes that exist: re-films any shot with a real camera move, smooth, with weight.
Blender -b --factory-startup -P camera.py -- <film module> film|still <shot> ...      moves per shot: camera-<film>.json {"s02":{"m":"orbit_l","amt":1,"up":0,"side":0,"d":1}}
A move turns round the point the old camera looked at, so the subject and its walking are kept. Frames go to out/kf-<film>-c/<shot>.
  az = round the subject (right +), el = height angle (top +, ground -), d = distance (1 = as before), roll = tilted frame, lens = 1 as before, tx/tz = aim aside/up in parts of the distance, tr = camera and aim slide sideways together"""
import sys,os,json,math,importlib,re,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,lib as B
from lib import V
from mathutils import Matrix
K_=('az','el','d','roll','lens','tx','tz','tr','pan','tilt')   # pan, tilt = degrees the camera turns its head without moving
def P(**k):return [k.get(x,1. if x in('d','lens') else 0.) for x in K_]
# start -> (middle) -> end
MOVES={
 'push_in':[P(az=-7,el=7,d=1.30),P(az=5,el=3,d=.74)],                      # dolly in
 'pull_reveal':[P(az=6,el=2,d=.62),P(az=-10,el=17,d=1.75)],               # dolly out, the place opens up
 'orbit_l':[P(az=46,el=7,d=1.08),P(az=-40,el=11,d=.98)],                  # half circle to the left
 'orbit_r':[P(az=-46,el=10,d=1.05),P(az=40,el=5,d=.98)],                  # half circle to the right
 'crane_up':[P(az=-10,el=-9,d=.92),P(az=12,el=44,d=1.40)],                # from low to high
 'crane_down':[P(az=14,el=58,d=1.65),P(az=-4,el=2,d=.88)],                # from high to the face
 'birds_eye':[P(az=-20,el=84,d=1.75,roll=-16),P(az=14,el=80,d=1.32,roll=20)],   # straight down, slow turn
 'worm_rise':[P(az=-24,el=-24,d=.78,tz=.06),P(az=14,el=-6,d=.92,tz=.02)], # from the ground, looking up
 'hero_low':[P(az=26,el=-17,d=1.02,lens=.82),P(az=-10,el=-13,d=.74,lens=.82)],  # low wide lens, walking in
 'truck_l':[P(az=18,el=3,d=1.0,tr=.13),P(az=-18,el=4,d=.96,tr=-.12)],      # slides to the left past the foreground
 'truck_r':[P(az=-18,el=5,d=1.0,tr=-.13),P(az=14,el=3,d=.96,tr=.12)],      # slides to the right
 'pedestal':[P(az=-15,el=-10,d=.86,tz=-.26),P(az=-3,el=7,d=.90,tz=.05)],  # from the feet up to the face
 'dutch':[P(az=-26,el=-7,d=.98,roll=-15),P(az=18,el=3,d=.86,roll=9)],     # tilted frame that turns
 'vertigo':[P(az=0,el=2,d=1.9,lens=1.82),P(az=4,el=3,d=.72,lens=.74)],    # dolly zoom: he stays, the world stretches
 'spiral_down':[P(az=-105,el=66,d=2.05,roll=-8),P(az=8,el=6,d=.92)],      # circles down like a bird
 'spiral_up':[P(az=-8,el=1,d=.80),P(az=92,el=48,d=1.85,roll=6)],          # circles up and away
 'over_shoulder':[P(az=150,el=13,d=.72,tx=.10),P(az=116,el=9,d=.84,tx=.04)],    # from behind, we see what he sees
 'behind_follow':[P(az=172,el=9,d=.95),P(az=196,el=20,d=1.15)],           # walks after him
 'profile':[P(az=82,el=2,d=.86),P(az=54,el=4,d=.74)],                     # from the side, turning to the face
 'tilt_up':[P(az=5,el=-5,d=.92,tz=-.34),P(az=5,el=-9,d=.92,tz=.14)],      # the camera only lifts its head
 'extreme_wide':[P(az=-16,el=13,d=3.6,lens=.80),P(az=8,el=9,d=2.7,lens=.80)],   # tiny person, huge place
 'close_up':[P(az=-20,el=3,d=.52),P(az=10,el=0,d=.38)],                    # the face: give 'up' so that the aim is on it
 'extreme_close':[P(az=-26,el=10,d=.30,lens=1.15),P(az=14,el=4,d=.22,lens=1.15)],   # a hand, a knot, an eye
 'arc_close':[P(az=38,el=4,d=.60),P(az=-30,el=1,d=.48)],
 'panorama_l':[P(el=7,d=1.05,lens=.78,pan=-48),P(el=7,d=1.05,lens=.78,pan=40)],   # the head turns, the whole place goes by
 'panorama_r':[P(el=7,d=1.05,lens=.78,pan=48),P(el=7,d=1.05,lens=.78,pan=-40)],
 'pan_reveal':[P(az=6,el=2,d=.92,pan=34),P(az=-4,el=3,d=.86)],             # starts beside the subject and finds it
 'tilt_down':[P(az=-5,el=-4,d=.98,tilt=42),P(az=4,el=2,d=.92)],            # from the sky to the person
 'full_360':[P(az=-180,el=12,d=1.15),P(az=180,el=8,d=1.0)],                # once all round; the set must be built all round
 'lead_front':[P(az=-10,el=1,d=.80),P(az=8,el=5,d=1.22)],                  # goes back in front of someone walking to us
 'high_drift':[P(az=-30,el=36,d=1.30),P(az=6,el=27,d=1.02)],              # from above, drifting in
}
def glide(u):
    """slow start, glide, soft landing; never quite still"""
    s=u*u*u*(u*(6*u-15)+10);return .16*u+.84*s
REC={}
def record():
    L=B.look
    def look(o,p,t,roll=0):REC.setdefault(o.name,[]).append((V(p),V(t),o.data.lens));return L(o,p,t,roll)
    B.look=look
def refilm(n,q):
    sc=bpy.context.scene;c0=sc.camera;R=REC.get(c0.name) or [];R=R[-n:] if len(R)>=n else [R[-1]]*n if R else None;assert R,'no camera record';k=MOVES[q['m']];amt=q.get('amt',1.);flip=-1 if q.get('flip') else 1
    p0,t0,ln=R[len(R)//2];v=p0-t0;D=v.length*q.get('d',1.);az0=math.atan2(v.x,-v.y);el0=math.asin(max(-1,min(1,v.z/v.length)));c=B.cam(ln*q.get('lens',1.),q.get('fstop'));c.data.clip_start=.03;c.data.clip_end=20000;dg=bpy.context.evaluated_depsgraph_get();low=1e9
    N_=P();mid=[(a+b)/2 for a,b in zip(k[0],k[-1])]
    for f in range(1,n+1):
        u=glide((f-1)/max(1,n-1));w=[a+(b-a)*u for a,b in zip(k[0],k[-1])]
        if amt!=1:w=[m+(x-m)*amt for m,x in zip(mid,w)]
        az,el,d,roll,lens,tx,tz,tr,pan,tilt=w;az*=flip;roll*=flip;tx*=flip;tr*=flip;pan*=flip;t=R[f-1][1]+V((0,0,q.get('up',0.)));A=az0+math.radians(az);E=max(-1.2,min(1.53,(el0 if abs(el)<60 else 0)+math.radians(el)));r=D*d;h=V((math.sin(A),-math.cos(A),0));s=V((math.cos(A),math.sin(A),0))
        aim=t+s*(tx+tr+q.get('side',0.))*D+V((0,0,tz*D));p=t+h*(r*math.cos(E))+V((0,0,r*math.sin(E)))+s*(tr+q.get('side',0.))*D
        ok,hit,*_=sc.ray_cast(dg,V((p.x,p.y,max(p.z,t.z)+.25)),V((0,0,-1)),distance=60)
        if ok and p.z<hit.z+q.get('floor',.14):p.z=hit.z+q.get('floor',.14)
        if pan or tilt:
            g_=aim-p;g_=Matrix.Rotation(math.radians(pan),3,'Z')@g_;ax=V((g_.y,-g_.x,0)).normalized();aim=p+Matrix.Rotation(math.radians(tilt),3,ax)@g_
        up=V((0,1,0)) if E>1.3 else None;B_=(aim-p).to_track_quat('-Z','Y')
        if up is not None:                                    # straight down: keep the frame's top away from us, no spinning
            fw=(aim-p).normalized();x=fw.cross(-h).normalized();y=x.cross(fw);B_=Matrix((x,y,-fw)).transposed().to_quaternion()
        c.location=p;c.rotation_mode='QUATERNION';c.rotation_quaternion=B_@Matrix.Rotation(math.radians(roll),3,'Z').to_quaternion();c.data.lens=ln*q.get('lens',1.)*lens
        for a in('location','rotation_quaternion'):c.keyframe_insert(a,frame=f)
        c.data.keyframe_insert('lens',frame=f)
        if c.data.dof.use_dof:c.data.dof.focus_distance=(t-p).length;c.data.dof.keyframe_insert('focus_distance',frame=f)
    return c
if __name__=='__main__':
    a=B.args();nm,mode=a[0],a[1];H_=os.path.dirname(os.path.abspath(__file__))+'/';F=importlib.import_module(nm+'_film');src=open(H_+nm+'_film.py').read();air=re.search(r'(\w+)\.air\(\)',src);tb=json.load(open(H_+f'camera-{nm}.json')) if os.path.exists(H_+f'camera-{nm}.json') else {};record()
    for s in a[2:]:
        t=time.time();B.reset(3);REC.clear();n=F.N(s)
        for w,x in(('D','STAGE'),('D','CLEAR')):
            try:getattr(getattr(F,w),x).clear()
            except Exception:pass
        try:
            getattr(F,s)(n)
            if s in tb:refilm(n,tb[s])
            sk=tb.get('_sky')
            if sk and s not in sk.get('not',[]) and not s.endswith('n'):
                import kailasa_cover as KC;KC.plain_sky(top=sk['top'],mid=sk['mid'],low=sk['low'])
            if air:getattr(F,air[1]).air()
            B.setup(12,blur=mode=='film')
            if mode=='film':B.film(f'kf-{nm}-c/{s}',1,n)
            else:
                for i,k in enumerate((.04,.5,.97)):B.still(f'cam-{nm}-{s}-{i}',max(1,int(n*k)),30)
            print('SHOT',s,tb.get(s,{}).get('m','as built'),n,'frames',round(time.time()-t,1),'s',flush=True)
        except Exception as e:
            import traceback;traceback.print_exc();print('FAILED',s,e,flush=True)
