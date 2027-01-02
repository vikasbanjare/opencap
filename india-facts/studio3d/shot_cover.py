"""Cover art from any shot of a film (no text): Blender -b --factory-startup -P shot_cover.py -- <film module> <percent> <out prefix> <name:shot:share:right:back:up:aim:lens> ... [sky=top,mid,low]"""
import sys,os,importlib;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,lib as B,kailasa_cover as KC
from lib import V
if __name__=='__main__':
    a=B.args();F=importlib.import_module(a[0]+'_film');pct=int(a[1]);pre=a[2];sky=next((x[4:].split(',') for x in a if x.startswith('sky=')),['#071a2e','#0f4a66','#ffc98a'])
    for x in a[3:]:
        if x.startswith('sky='):continue
        nm,s,k,r,b,u,up,lf=x.split(':');k,r,b,u,up,lf=map(float,(k,r,b,u,up,lf));B.reset(3);N=(getattr(F,'N_',None) or F.N)(s);getattr(F,s)(N);sc=bpy.context.scene;f=max(1,int(N*k));sc.frame_set(f);c0=sc.camera;p0=c0.matrix_world.translation.copy();q=c0.matrix_world.to_quaternion();fw=q@V((0,0,-1));rt=q@V((1,0,0));ln=c0.data.lens
        if sky!=['none']:KC.plain_sky(top=sky[0],mid=sky[1],low=sky[2])
        for o in bpy.data.objects:
            if o.name.startswith('air'):o.hide_render=True
        B.setup(16 if pct<60 else 48,blur=False,exposure=.12);p=p0+rt*r-fw*b+V((0,0,u));c=B.cam(ln*lf);c.data.clip_end=6000;B.look(c,tuple(p),tuple(p0+fw*2.4+V((0,0,up))));sc.camera=c;B.still(pre+'-'+nm,f,pct)
