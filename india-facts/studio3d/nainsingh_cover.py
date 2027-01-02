"""Cover art for the Nain Singh film (no text), one scene and several cameras: Blender -b --factory-startup -P nainsingh_cover.py -- <percent> <name> ..."""
import sys,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,lib as B,nainsingh_film as F,kailasa_cover as KC
from lib import V
# shot, frame share, camera moves from the film camera's own place (right, back, up), aim up, lens factor
V_={'a':('s22',.9,(0,.0,-.05),.35,.86),'b':('s22',.9,(-.18,.35,-.12),.42,.86),'c':('s22',.4,(0,.25,-.1),.40,.9),'d':('s04',.35,(0,.15,-.05),.30,.95)}
if __name__=='__main__':
    a=B.args();pct=int(a[0])
    for nm in a[1:]:
        s,k,(r,b,u),up,lf=V_[nm];B.reset(3);N=F.N(s);getattr(F,s)(N);sc=bpy.context.scene;f=max(1,int(N*k));sc.frame_set(f);c0=sc.camera;p0=c0.matrix_world.translation.copy();q=c0.matrix_world.to_quaternion();fw=q@V((0,0,-1));rt=q@V((1,0,0));ln=c0.data.lens
        KC.plain_sky(top='#1a0f1c',mid='#5a2430',low='#ffb072')
        for o in bpy.data.objects:
            if o.name.startswith('air'):o.hide_render=True
        B.setup(16 if pct<60 else 48,blur=False,exposure=.12);p=p0+rt*r-fw*b+V((0,0,u));c=B.cam(ln*lf);c.data.clip_end=6000;B.look(c,tuple(p),tuple(p0+fw*2.2+V((0,0,up))));sc.camera=c;B.still('ncover-'+nm,f,pct)
