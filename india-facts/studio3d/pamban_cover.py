"""Cover art for the Pamban film (no text), one scene and several cameras: Blender -b --factory-startup -P pamban_cover.py -- <percent> <name> ..."""
import sys,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,lib as B,pamban_film as F,kailasa_cover as KC
Z=F.ZR
V_={'a':((-54,-14,Z+1.6),(-33,2,Z+17),17),'b':((-44,-40,3),(-27,0,Z+19),20),'c':((-55,-11.5,Z+2.2),(-36,3,Z+15),18),'d':((-30,-48,2.4),(-24,0,Z+20),22),'e':((-58,-22,Z+.6),(-30,2,Z+18),20)}
if __name__=='__main__':
    a=B.args();pct=int(a[0]);B.reset(3);N=F.N('s04');F.s04(N)
    KC.plain_sky(top='#04262b',mid='#0c5c63',low='#ffc27a')
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.data.type=='SUN':o.animation_data_clear();o.data.energy=4.6;o.data.color=(1,.76,.5);o.rotation_euler=(math.radians(58),0,math.radians(-38))
        if o.name.startswith('air'):o.hide_render=True
    KC.spot((-60,-30,Z+8),(-36,0,Z+8),60000,(1,.7,.42),60,2)
    B.setup(16 if pct<60 else 48,blur=False,exposure=.3)
    for n in a[1:]:
        p,t,ln=V_[n];c=B.cam(ln);c.data.clip_end=6000;B.look(c,p,t);bpy.context.scene.camera=c;B.still('pcover-'+n,N-1,pct)
