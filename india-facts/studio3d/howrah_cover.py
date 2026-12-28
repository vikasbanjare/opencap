"""Cover art for the Howrah film (no text): Blender -b --factory-startup -P howrah_cover.py -- <name> ..."""
import sys,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,lib as B,howrah_film as F,howrah as K,kailasa_cover as KC
from lib import V
YT=F.YT
# camera and target relative to the joint (x, y from the near truss, z), lens, frame part of the shot
V_={'a':((-3.2,-7.4,-1.0),(.15,0,2.3),30,.34),'b':((-1.2,-6.0,-1.6),(0,0,2.5),26,.34),'c':((-6.5,-10.5,-3.2),(.3,0,3.4),30,.34),'d':((0,-9.0,-2.2),(0,0,3.0),30,.36)}
if __name__=='__main__':
    for n in B.args():
        c0,t0,ln,k=V_[n];B.reset(3);N=F.N('s34');F.s34(N)
        z=K.ztop(F.HALF)+1.6 if hasattr(F,'HALF') else K.ztop(K.HALF)+1.6
        KC.plain_sky(top='#0a2238',mid='#1d5a78',low='#f2a15a')
        for o in bpy.data.objects:
            if o.type=='LIGHT' and o.data.type=='SUN':o.data.energy=2.6;o.data.color=(1,.78,.55)
        KC.spot((-9,-YT-9,z+7),(0,-YT,z+.6),2600,(1,.58,.2),50,.8);KC.spot((8,-YT-7,z+5),(0,-YT,z+.6),900,(.55,.8,1),50,.8)
        c=B.cam(ln,8);B.look(c,(c0[0],-YT+c0[1],z+c0[2]),(t0[0],-YT+t0[1],z+t0[2]));c.data.clip_end=6000;B.setup(48,blur=False,exposure=.35);B.still('hcover-'+n,max(1,int(N*k)),100)
