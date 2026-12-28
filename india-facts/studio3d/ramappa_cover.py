"""Cover art for the Ramappa film (no text), one scene and several cameras: Blender -b --factory-startup -P ramappa_cover.py -- <percent> <name> ..."""
import sys,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,lib as B,ramappa_film as F,kailasa_cover as KC
from lib import V
# camera and target as offsets from the film camera's own place and aim (side, forward, up), lens factor
V_={'a':((0,-.15,-.05),(0,0,.42),1.),'b':((.45,-.1,-.1),(0,0,.45),1.05),'c':((-.4,.15,-.05),(0,0,.36),1.1),'d':((0,.35,-.1),(0,0,.40),1.)}
if __name__=='__main__':
    a=B.args();pct=int(a[0]);B.reset(3);N=F.N('s02');F.s02(N);sc=bpy.context.scene;sc.frame_set(N-1);c0=sc.camera;M=c0.matrix_world;p0=M.translation.copy();q=M.to_quaternion();fw=q@V((0,0,-1));rt=q@V((1,0,0));d=c0.data.dof.focus_distance if c0.data.dof.use_dof and c0.data.dof.focus_distance>.2 else 4.;t0=p0+fw*d;ln=c0.data.lens;print('CAM',tuple(p0),d,ln)
    KC.plain_sky(top='#0e2a2c',mid='#1f6b5a',low='#ffd08c')
    for o in bpy.data.objects:
        if o.name.startswith('air'):o.hide_render=True
    B.setup(16 if pct<60 else 48,blur=False,exposure=.15)
    for n in a[1:]:
        (s,f,u),(x,y,z),k=V_[n];p=p0+rt*s*d*.3+fw*f*d*.5+V((0,0,u));t=t0+V((0,0,z*d*.35));c=B.cam(ln*k);c.data.clip_end=6000;B.look(c,tuple(p),tuple(t));sc.camera=c;B.still('rcover-'+n,N-1,pct)
