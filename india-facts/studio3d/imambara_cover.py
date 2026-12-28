"""Cover art for the Imambara film (no text), one scene and several cameras: Blender -b --factory-startup -P imambara_cover.py -- <percent> <name> ..."""
import sys,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,lib as B,imambara_film as F,kailasa_cover as KC
# camera, target, lens, person (x, y, turn)
V_={'a':((0,-23.6,1.5),(0,0,9.6),20,(0,-17.4,180)),'b':((-3.2,-22.6,1.2),(.6,0,9.4),20,(-1.2,-17.6,170)),'c':((0,-13.,1.3),(0,0,8.2),16,(0,-8.6,180)),'d':((2.6,-20.,1.0),(0,0,10.2),19,(1.0,-15.4,185))}
if __name__=='__main__':
    a=B.args();pct=int(a[0])
    for nm in a[1:]:
        p,t,ln,(x,y,r)=V_[nm];B.reset(3);N=48;F.section(N,passages=False,az=206);KC.plain_sky(top='#071a2e',mid='#0f4a66',low='#ffc98a')
        F.man('vm',x,y,0,r,N,anim='look_up',kw=dict(pitch=34,shade=False))
        for o in bpy.data.objects:
            if o.name.startswith('air'):o.hide_render=True
        B.setup(16 if pct<60 else 48,blur=False,exposure=.15);bpy.context.scene.frame_set(N-1);c=B.cam(ln);c.data.clip_end=6000;B.look(c,p,t);bpy.context.scene.camera=c;B.still('icover-'+nm,N-1,pct)
