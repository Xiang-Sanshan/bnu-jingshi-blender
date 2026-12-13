"""Wind through the Muduo. Source for the Haidian exterior. Run with Blender in background."""
import sys,bpy,time,runpy,importlib
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
if __name__=='__main__':bpy.ops.wm.read_factory_settings(use_empty=True)
from base import *
import districts,plaza
def section(name,fn,xyz=(0,0,0),angle=0):
    start=time.monotonic();old=set(bpy.data.objects)
    fn()
    new=set(bpy.data.objects)-old
    if angle or xyz!=(0,0,0):
        bpy.context.view_layer.update()
        transform=Matrix.Translation(xyz)@Matrix.Rotation(angle,4,'Z')
        for o in new:
            if o.parent is None and o.users_scene: o.matrix_world=transform@o.matrix_world
    print('STAGE',name,len(new),'%.2f'%(time.monotonic()-start),flush=True)
def wing(script,pos,angle):
    section(script,lambda:runpy.run_path(str(ROOT/'src'/script)),pos,angle)

def make():
    import library,science,sports,action,city,wind,details,academy,runners,students,fabric,grounds,garden
    S.name='风过木铎 | A Lesson Remembered'
    S.unit_settings.system='METRIC'
    S.unit_settings.length_unit='METERS'
    S.render.fps=24;S.render.fps_base=1.;S.frame_start=1;S.frame_end=1440
    bpy.context.preferences.filepaths.save_version=0
    S['Coordinates']='Origin at plaza inlay • east X / north Y / up Z / metres • estimates, not a survey'
    S['Campus']='海淀校本部 • 案头复原。非学校官方宣传材料。'
    districts.plan()
    districts.ledger()
    wing('muduo.py',(plaza.MX,plaza.MY,.001),-pi/2)
    wing('hall.py',(0,plaza.HY,.004),0)
    section('Library',library.create,(0,268.5,0))
    section('Xuetang',academy.create,(-240,265,0))
    section('Quadrangle',academy.quad,(-278,135,0))
    section('Science',science.create,(-292,375,0))
    section('Electronics',science.electronic,(-124,312,0))
    section('Dome',sports.gym,(-416,135,0))
    section('West',lambda:sports.track(west=True),(-558,365,0))
    section('East',sports.track,(-428,365,0))
    section('Fabrics',fabric.create)
    section('East gate district',city.create)
    section('People',students.create)
    section('Street furniture',details.create)
    trees=runpy.run_path(str(ROOT/'src'/'trees.py'))
    if (ROOT/'src'/'sprays.py').exists():importlib.import_module('sprays').create(trees)
    for m in ('bridge','perimeter','courts','skyline','crossing'):
        if (ROOT/'src'/(m+'.py')).exists():section(m,importlib.import_module(m).create)
    section('Runners',runners.create)
    section('Flag',action.create)
    section('Field flag',lambda:action.stadium(-428,270.9))
    section('Peony',lambda:garden.peony(trees),(-102,134,0))
    section('Biology',lambda:garden.create(trees),(-567,710,0))
    section('Inlay',lambda:plaza.plaza(trees))
    if (ROOT/'src'/'forecourt.py').exists():section('Forecourt',importlib.import_module('forecourt').create)
    section('Street scape',lambda:grounds.vegetation(trees,grounds.roads()))
    if (ROOT/'src'/'undergrowth.py').exists():section('Ground layer',importlib.import_module('undergrowth').create)
    section('Wind',lambda:wind.sway(trees))
    if '--layout' not in sys.argv:
        import sequence
        sequence.attach()
    S.frame_set(1);bpy.context.view_layer.update()
    for s in bpy.data.screens:
        for a in s.areas:
            if a.type=='VIEW_3D':
                v=a.spaces.active;v.clip_end=5000;v.clip_start=.035;v.shading.color_type='MATERIAL'
                v.region_3d.view_location=(-242,301,0);v.region_3d.view_distance=1050
                v.region_3d.view_rotation=Vector((-.5,1,-.66)).to_track_quat('-Z','Y')
                v.overlay.show_overlays=False
                if S.camera:v.region_3d.view_perspective='CAMERA'
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    print('TOTAL',len(bpy.data.objects),'meshes',len(bpy.data.meshes),'materials',len(bpy.data.materials),'verts',sum(len(m.vertices) for m in bpy.data.meshes),'faces',sum(len(m.polygons) for m in bpy.data.meshes),flush=True)
    S.render.use_sequencer=False
    if '--layout' in sys.argv:
        dest=ROOT/'work'/'CampusBase.blend'
    else:
        dest=ROOT/'work'/'Cut.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
if __name__=='__main__':make()
