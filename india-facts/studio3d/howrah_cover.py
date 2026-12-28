"""Cover art for the Howrah film (no text), one scene and several cameras:
Blender -b --factory-startup -P howrah_cover.py -- <percent> <name> ..."""
import sys,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,lib as B,howrah_film as F,howrah as K,kailasa_cover as KC
# camera, target, lens. The bridge runs along x; its towers stand at x = -229 and 229, 86 m tall
V_={'a':((165,-120,3),(20,0,62),17),'b':((330,-190,34),(-60,0,64),30),'c':((95,-105,2.6),(-70,0,66),17),'d':((-150,-150,3),(40,0,72),20),
    'e':((250,-330,20),(-30,0,95),30),'f':((40,-150,2.4),(-60,0,78),17),
    'g':((95,-105,2.6),(-66,0,98),17),'h':((110,-112,3.2),(-52,0,96),18),'i':((95,-105,2.6),(-62,0,104),16)}
if __name__=='__main__':
    a=B.args();pct=int(a[0]);B.reset(3);K.world(10,az=118,elev=17)
    KC.plain_sky(top='#0a2238',mid='#1a5470',low='#f0a052')
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.data.type=='SUN':o.data.energy=6.5;o.data.color=(1,.66,.34)
    F.boats(10,[('sail',(75.5,-88.5),(75,-88),2)]);F.boats(10,[('row',(-20,-62),(-21,-60),5)])
    KC.spot((60,-150,30),(75,-88,4),90000,(1,.62,.3),40,2)
    KC.spot((40,-260,14),(60,0,60),6e6,(1,.55,.2),60,6);KC.spot((-120,-240,14),(-120,0,50),6e6,(1,.55,.2),60,6)
    B.setup(16 if pct<60 else 48,blur=False,exposure=.3)
    for n in a[1:]:
        p,t,ln=V_[n];c=B.cam(ln);c.data.clip_start=.5;c.data.clip_end=6000;B.look(c,p,t);bpy.context.scene.camera=c;B.still('hcover-'+n,5,pct)
