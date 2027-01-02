"""How long one full frame takes under different settings: Blender -b --factory-startup -P speed.py -- <film module> <shot>"""
import sys,os,time,importlib;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,lib as B
a=B.args();F=importlib.import_module(a[0]+'_film');s=a[1];n=F.N(s);B.reset(3);getattr(F,s)(n);B.setup(24,blur=True);sc=bpy.context.scene;os.makedirs(B.OUT+'/speed',exist_ok=True)
sc.render.resolution_percentage=100;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=93
def go(tag,k=4):
    f=n//2;sc.frame_set(f)
    for i in range(2):sc.frame_set(f+i);sc.render.filepath=f'{B.OUT}/speed/warm.jpg';bpy.ops.render.render(write_still=True)
    t=time.time()
    for i in range(k):sc.frame_set(f+2+i);sc.render.filepath=f'{B.OUT}/speed/{a[0]}-{s}-{tag}.jpg';bpy.ops.render.render(write_still=True)
    print('SPEED',a[0],s,tag,round((time.time()-t)/k,2),'s/frame',flush=True)
e=sc.eevee;print('SETTINGS',{k:getattr(e,k) for k in('taa_render_samples','use_shadows','shadow_ray_count','shadow_step_count','shadow_resolution_scale','use_raytracing','use_volumetric_shadows','motion_blur_steps') if hasattr(e,k)},sc.render.use_motion_blur,getattr(e,'motion_blur_steps',None),flush=True)
go('now')
e.taa_render_samples=12;go('12samples')
sc.render.use_motion_blur=False;go('12samples-noblur')
sc.render.use_motion_blur=True;e.shadow_resolution_scale=.5;go('12samples-halfshadow')
