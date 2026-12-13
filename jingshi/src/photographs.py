"""Off-timeline, full-resolution photographic views built from the packed project.
This script changes only the live in-memory view and never saves the blend.
"""
import sys,bpy
from mathutils import Vector
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from light import optix
root=Path(__file__).resolve().parent.parent
sc=bpy.context.scene
optix()
# scene frame, eye, look at, lens, aperture, focus distance, vertical shift
views={
    'Court':(891,(26.0,84.0,22.0),(-22,4,6),29.5,8,69.5,0),
    'Eaves':(608,(-57.5,-9.2,5.35),(-42.2,16.8,6.6),24.2,5.6,24.8,.066),
    'Casting':(392,(-40.45,8.03,7.65),(-42.65,10.01,7.94),60,3.5,3.12,0),
    'Back':(802,(-56.95,-8.6,4.1),(-42.1,17.8,6.4),24.45,5.6,23.9,.039),
    'Plinth':(876,(-56.7,-9.25,5.1),(-41.7,17.1,6.67),24.1,4.8,24.3,.044),
    'Ginkgo':(875,(-55.55,-8.25,3.8),(-40.3,17.2,6.64),23.55,5.6,22.8,.026),
    'Bronze':(392,(-39.7,8.93,7.4),(-42.45,11.5,9.19),54,4,3.99,0),
    'Angle':(711,(-49.2,6.05,5.1),(-46.5,11.8,8.33),31,4,6.35,.041),
    'Title':(711,(-50.1,4.4,5.28),(-46.25,12.1,8.19),33,5.6,8.3,.011),
    'Tower':(711,(-50.35,5.55,5.1),(-46.55,11.8,8.23),33,5.6,7.5,.016),
    'Arc':(302,(-41.1,4.06,2.42),(-44.32,11.02,5.08),36,3.2,7,0),
    'East':(248,(1.7,87.6,18),(-6,8.5,5.4),30.5,8,72.0,0),
    'West':(576,(-35.6,0.32,1.85),(-43.3,11.7,5.94),19.8,3.5,14.2,.017),
    'Lawn':(760,(16,81,31.4),(-15,8.7,4.0),26.5,5.6,72,0),
    'Courtyard':(230,(-6.8,73.6,1.8),(4,118,12.2),20.85,6.3,46,.047),
    'Front':(295,(-34.8,8.1,1.4),(-43.5,11.3,6.28),18.8,4.5,9.65,.011),
}
params=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
test='--test' in params
names=[q for q in params if not q.startswith('--')] or (list(views) if test else ['Back','Title','Court'])
out=root/('work/view_trials' if test else 'review/Photographs')
out.mkdir(exist_ok=True,parents=True)
sc.timeline_markers.clear()
cam=bpy.data.objects.new('Field camera',bpy.data.cameras.new('Field camera'))
sc.collection.objects.link(cam)
sc.camera=cam
cam.data.clip_end=1600
cam.data.dof.use_dof=True
cam.data.dof.aperture_blades=9
cam.data.sensor_width=36
sc.render.resolution_percentage=20 if test else 100
sc.render.use_motion_blur=False
sc.render.use_persistent_data=True
sc.render.image_settings.file_format='JPEG'
sc.render.image_settings.quality=99
sc.cycles.samples=4 if test else 160
sc.cycles.use_adaptive_sampling=not test
sc.cycles.adaptive_threshold=.012
sc.cycles.adaptive_min_samples=32
for name in names:
    k,eye,aim,mm,t,depth,shift=views[name]
    sc.frame_set(k)
    cam.location=eye
    cam.rotation_euler=(Vector(aim)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=mm
    cam.data.shift_y=shift
    cam.data.dof.aperture_fstop=t
    cam.data.dof.focus_distance=depth
    sc.render.filepath=str(out/(name+'.jpg'))
    print('VIEW',name,k,mm,flush=True)
    bpy.ops.render.render(write_still=True)
