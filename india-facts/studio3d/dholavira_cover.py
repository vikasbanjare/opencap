"""Cover art for the Dholavira film (no text), one scene and several cameras: Blender -b --factory-startup -P dholavira_cover.py -- <percent> <name> ..."""
import sys,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,lib as B,dholavira_film as F,dholavira as D,kailasa_cover as KC
# camera and target relative to the edge of the well (x, y, floor height), lens
V_={'a':((-.9,-4.6,.75),(0,-.2,2.05),22),'b':((1.6,-4.9,1.1),(.1,-.2,2.2),22),'c':((-.4,-5.6,1.5),(0,-.3,2.3),24),'d':((-1.6,-3.9,.55),(.05,0,1.75),20),'e':((-.6,-5.2,2.4),(0,-.4,1.9),24),'f':((1.15,-3.55,1.25),(.1,-.1,1.62),21),'g':((.75,-3.25,1.5),(.05,-.1,1.5),20),'h':((1.3,-3.9,1.5),(.12,-.1,1.72),23)}
if __name__=='__main__':
    a=B.args();pct=int(a[0]);B.reset(3);N=F.N('s32');F.s32(N);wx,wy=D.EWELL;R=[o for o in bpy.data.objects if o.name.startswith('sill')][0];z=max((R.matrix_world@v.co).z for v in R.data.vertices)
    KC.plain_sky(top='#101a4a',mid='#2c4aa0',low='#ffc98a')
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.data.type=='SUN':o.animation_data_clear();o.data.energy=5.;o.data.color=(1,.74,.46);o.rotation_euler=(math.radians(52),0,math.radians(-40))
        if o.name.startswith('air'):o.hide_render=True
    y=wy+1.62;KC.spot((wx-3.5,y-4.5,z+3.2),(wx,y,z+.7),500,(1,.78,.5),40,.6)
    B.setup(16 if pct<60 else 48,blur=False,exposure=.3)
    for n in a[1:]:
        p,t,ln=V_[n];c=B.cam(ln);c.data.clip_end=6000;B.look(c,(wx+p[0],y+p[1],z+p[2]),(wx+t[0],y+t[1],z+t[2]));bpy.context.scene.camera=c;B.still('dcover-'+n,int(N*.93),pct)
