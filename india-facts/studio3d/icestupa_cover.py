"""Cover art for the ice stupa film (no text), one scene and several cameras: Blender -b --factory-startup -P icestupa_cover.py -- <percent> <name> ..."""
import sys,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,lib as B,icestupa_film as F,kailasa_cover as KC
# camera, target, lens. The cone stands at 0,0 and is 20 m high
V_={'a':((-3,-31,1.5),(0,0,15.5),20),'b':((-7,-26,1.3),(-.5,0,15.5),18),'c':((2,-38,2.2),(0,0,17),24),'d':((-1.5,-22,1.2),(0,0,14.5),16)}
if __name__=='__main__':
    a=B.args();pct=int(a[0]);B.reset(3);N=F.N('s02');F.s02(N)
    KC.plain_sky(top='#2a1238',mid='#8a3566',low='#ffb072')
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.data.type=='SUN':
            o.animation_data_clear();o.data.energy=3.2;o.data.color=(1,.72,.55);o.rotation_euler=(math.radians(66),0,math.radians(-62))
    KC.spot((-26,-24,9),(0,0,9),42000,(.45,.8,1),50,2)
    B.setup(16 if pct<60 else 48,blur=False,exposure=.2)
    for n in a[1:]:
        p,t,ln=V_[n];c=B.cam(ln);c.data.clip_end=6000;B.look(c,p,t);bpy.context.scene.camera=c;B.still('icover-'+n,N-1,pct)
