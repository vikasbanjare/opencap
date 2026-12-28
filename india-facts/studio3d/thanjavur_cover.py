"""Cover art for the Thanjavur film (no text), one scene and several cameras: Blender -b --factory-startup -P thanjavur_cover.py -- <percent> <name> ..."""
import sys,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,lib as B,thanjavur_film as F,kailasa_cover as KC
V_={'a':('s31',(-44,-104,7),(0,0,40),25),'b':('s31',(-30,-84,4),(0,0,41),21),'c':('s33',(-44,-104,7),(0,0,40),25),'d':('s33',(-26,-80,5),(0,0,41),21),'e':('s31',(26,-92,5),(0,0,40),23),'f':('s31',(26,-92,4),(1,0,43.5),30),'g':('s31',(-30,-84,4),(-2,0,43.5),27)}
def light():
    KC.plain_sky(top='#0d1c3c',mid='#1f4f8c',low='#ffcf86')
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.data.type=='SUN':o.animation_data_clear();o.data.energy=4.4;o.data.color=(1,.78,.54);o.rotation_euler=(math.radians(58),0,math.radians(-44))
        if o.name.startswith('air'):o.hide_render=True
if __name__=='__main__':
    a=B.args();pct=int(a[0]);last=None
    for n in a[1:]:
        s,p,t,ln=V_[n]
        if s!=last:B.reset(3);N=F.N(s);getattr(F,s)(N);light();B.setup(16 if pct<60 else 48,blur=False,exposure=.25);last=s
        c=B.cam(ln);c.data.clip_end=6000;B.look(c,p,t);bpy.context.scene.camera=c;B.still('tcover-'+n,N-1,pct)
