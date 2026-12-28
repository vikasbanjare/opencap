"""Cover art for the Kailasa film (no text): Blender -b --factory-startup -P kailasa_cover.py -- <name> ..."""
import sys,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,lib as B,kailasa_film as K,people as H,ellora as E
from lib import V
V_={ # name: (rock height, sun elev, sun az, camera, target, lens, worker x,y,turn, frame)
'a':(17.2,30,150,(-3.6,30.6,18.6),(-.6,44,23.6),24,(-1.9,34.2,-28),7),
'b':(17.2,24,215,(3.4,30.0,18.5),(.2,44,23.8),24,(1.5,33.6,20),7),
'c':(19.4,30,150,(-2.8,33.4,20.9),(-.4,46,25.2),26,(-1.5,36.6,-24),7)}
for n in B.args():
    L,el,az,cam,tg,ln,(x,y,r),fr=V_[n];B.reset(3);B.day(el,az,6.0,sky=('#0b3350','#d9b48a'),fill=.55);P=E.hill();P['t']=K.TM.build(mat=K.TM.stone());E.set_levels(P,6,L);K.parts(P,('shikhara','roof','walls'));K.bounce(200,.8,20)
    z=K.top_z(x,y,L);p=H.person('worker',81);p.root.location=(x,y,z);p.root.rotation_euler=(0,0,math.radians(r));st=H.chisel(p,1,60);K.chips((x-.12,y-.46,z+.06),st,26,s=.03,v=3.2)
    c=B.cam(ln,2.2);c.location=(cam[0],cam[1],max(cam[2],K.top_z(cam[0],cam[1],L)+.55));B.look(c,tg) if hasattr(B,'look') else None
    B.setup(64,blur=False,exposure=.35);B.still('cover-'+n,fr,100)
