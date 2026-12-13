"""Generate the self-contained production scene in Blender 5.3 (background)."""
import sys, runpy, bpy, os, time
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
if __name__=='__main__': bpy.ops.wm.read_factory_settings(use_empty=True)
from base import *
from light import lighting
from plaza import plaza, MX,MY,FY,HY
def wing(script,pos,angle):
    old=set(bpy.data.objects)
    runpy.run_path(str(ROOT/'src'/script))
    new=set(bpy.data.objects)-old
    bpy.context.view_layer.update()
    R=Matrix.Translation(pos) @ Matrix.Rotation(angle,4,'Z')
    for ob in new:
        if ob.parent is None and ob.users_scene: ob.matrix_world=R @ ob.matrix_world
    print(script,len(new),flush=True)
def build():
    S.name='木铎金声 | Beijing Normal University'
    S.unit_settings.system='METRIC'
    bpy.context.preferences.filepaths.save_version=0
    lighting()
    wing('muduo.py',(MX,MY,.001),-pi/2)
    wing('hall.py',(0,HY,.004),0)
    trees=runpy.run_path(str(ROOT/'src'/'trees.py'))
    if 'breeze' in trees:trees['breeze'](strength=1.24)
    print('Trees',trees['SIZES'],flush=True)
    plaza(trees)
    for part in ['city','details','action','students','shots']:
        if (ROOT/'src'/f'{part}.py').exists(): __import__(part).create()
    S.frame_set(1)
    bpy.context.view_layer.update()
    print('Objects',len(bpy.data.objects),'meshes',len(bpy.data.meshes),'materials',len(bpy.data.materials),flush=True)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active;v.clip_end=1600;v.clip_start=.1
                v.shading.color_type='MATERIAL'
                v.region_3d.view_location=(0,32,7);v.region_3d.view_distance=145
                v.region_3d.view_rotation=Vector((.3,1,-.34)).to_track_quat('-Z','Y')
                if S.camera:
                    v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/('Jingshi.blend' if '--master' in sys.argv else 'work/assembly.blend')),compress=True)
if __name__=='__main__':build()
