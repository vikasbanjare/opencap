"""Cover art for the Kailasa film (no text): Blender -b --factory-startup -P kailasa_cover.py -- <name> ..."""
import sys,os,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,lib as B,kailasa_film as K,people as H,ellora as E
from lib import V
def plain_sky(top='#072b40',mid='#12606e',low='#e8a35a'):
    """plain dark sky for lettering, warm glow behind the subject, no clouds"""
    w=bpy.data.worlds.new('cv');bpy.context.scene.world=w;w.use_nodes=True;nt=w.node_tree;L=nt.links.new;bg=nt.nodes['Background'];c=B._n(nt,'ShaderNodeTexCoord');sp=B._n(nt,'ShaderNodeSeparateXYZ');L(c.outputs['Generated'],sp.inputs[0]);r=B._n(nt,'ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=0.0;e[0].color=B.rgb(low);e[1].position=.62;e[1].color=B.rgb(top);q=e.new(.26);q.color=B.rgb(mid);L(sp.outputs[2],r.inputs[0]);L(r.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.75
def spot(pos,at,watt,colr,size=60,soft=1.2):
    d=bpy.data.lights.new('sp','SPOT');d.energy=watt;d.color=colr;d.spot_size=math.radians(size);d.spot_blend=.6;d.shadow_soft_size=soft;o=B.link(bpy.data.objects.new('sp',d));o.location=pos;o.rotation_euler=(V(at)-V(pos)).to_track_quat('-Z','Y').to_euler()
V_={ # name: (rock height, sun elev, sun az, camera, target, lens, worker x,y,turn, frame)
'a':(17.2,30,150,(-3.6,30.6,18.6),(-.6,44,23.6),24,(-1.9,34.2,-28),20),
'b':(17.2,24,215,(3.4,30.0,18.5),(.2,44,23.8),24,(1.5,33.6,20),20),
'c':(19.4,30,150,(-2.8,33.4,20.9),(-.4,46,25.2),26,(-1.5,36.6,-24),20),
'd':(19.2,26,128,(-2.7,33.9,20.6),(-.55,46,24.9),27,(-1.45,36.5,-26),20),
'e':(18.6,26,128,(-2.9,33.2,20.0),(-.35,46,24.8),25,(-1.35,35.9,-30),20),
'f':(19.2,26,128,(-2.7,33.9,20.6),(-.35,46,26.5),26.5,(-1.72,36.4,-22),20),
'g':(19.2,26,128,(-2.7,33.9,20.6),(-.15,46,26.3),25.5,(-1.78,36.2,-20),21)}
if __name__=='__main__':
  for n in B.args():
    L,el,az,cam,tg,ln,(x,y,r),fr=V_[n];B.reset(3);B.day(el,az,6.0,sky=('#0b3350','#d9b48a'),fill=.55);P=E.hill();P['t']=K.TM.build(mat=K.TM.stone());E.set_levels(P,6,L);K.parts(P,('shikhara','roof','walls'));K.bounce(200,.35,20);plain_sky();bpy.data.objects['sun'].data.energy=3.1;bpy.data.objects['sun'].data.color=(1,.80,.58);spot((-13,33,31),(0,46,24),9000,(1,.55,.16));spot((9,36,30),(0,47,25),3500,(1,.62,.24))
    z=K.top_z(x,y,L);p=H.person('worker',81);p.root.location=(x,y,z);p.root.rotation_euler=(0,0,math.radians(r));st=H.chisel(p,1,60);K.chips((x-.12,y-.46,z+.06),st,26,s=.03,v=3.2)
    c=B.cam(ln,5.6);B.look(c,(cam[0],cam[1],max(cam[2],K.top_z(cam[0],cam[1],L)+.55)),tg)
    B.setup(64,blur=False,exposure=.35);B.still('cover-'+n,fr,100)
