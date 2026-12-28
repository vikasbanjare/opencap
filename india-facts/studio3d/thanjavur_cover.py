"""Cover art for the Thanjavur film (no text), one scene and several cameras: Blender -b --factory-startup -P thanjavur_cover.py -- <percent> <name> ..."""
import sys,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,lib as B,thanjavur_film as F,kailasa_cover as KC
V_={'a':((-6,-74,5),(0,0,41),22),'b':((-14,-62,4),(0,0,42),19),'c':((3,-84,7),(0,0,42),25),'d':((-3,-58,3.4),(0,0,42),17)}
if __name__=='__main__':
    a=B.args();pct=int(a[0]);B.reset(3);N=F.N('s21');F.s21(N)
    KC.plain_sky(top='#0d2230',mid='#1f5c58',low='#ffd27a')
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.data.type=='SUN':o.animation_data_clear();o.data.energy=3.2;o.data.color=(1,.8,.6);o.rotation_euler=(math.radians(60),0,math.radians(-48))
        if o.name.startswith('air'):o.hide_render=True
        if o.name=='in':o.data.energy=26000
    KC.spot((-40,-90,14),(0,0,26),90000,(1,.78,.5),60,2)
    for z,e in((26,16000),(38,9000),(48,5000)):
        pl=bpy.data.lights.new('inn','POINT');pl.energy=e;pl.color=(1,.62,.26);pl.shadow_soft_size=1.5;o=B.link(bpy.data.objects.new('inn',pl));o.location=(0,-1.5,z)
    B.setup(16 if pct<60 else 48,blur=False,exposure=.3)
    for n in a[1:]:
        p,t,ln=V_[n];c=B.cam(ln);c.data.clip_end=6000;B.look(c,p,t);bpy.context.scene.camera=c;B.still('tcover-'+n,N-1,pct)
