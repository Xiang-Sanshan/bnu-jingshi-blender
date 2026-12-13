"""Full-campus and central-campus plan views. No edits are saved back into the project."""
import sys,bpy
from mathutils import Vector
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from light import optix
from base import ROOT,S,add
optix()
for marker in list(S.timeline_markers):S.timeline_markers.remove(marker)
D=ROOT/'review'
d=bpy.data.cameras.new('North up')
cam=add('Survey • 北向上',d,S.collection)
d.type='ORTHO';d.clip_start=.1;d.clip_end=3950
S.camera=cam
R=S.render;C=S.cycles
R.use_sequencer=False;R.use_motion_blur=False;R.use_compositing=False
R.resolution_x=R.resolution_y=2880;R.resolution_percentage=100
C.use_denoising=True;C.use_adaptive_sampling=False;C.samples=22
R.image_settings.file_format='JPEG';R.image_settings.quality=97
for name,x,y,size in [('Campus',-234,275,1160),('Jingshi',-74,140,436)]:
    S.frame_set(445)
    S.view_settings.exposure=.094
    d.ortho_scale=size
    cam.location=(x,y,845.)
    cam.rotation_euler=(0,0,0)
    R.filepath=str(D/('Plan_'+name+'.jpg'))
    bpy.ops.render.render(write_still=True)
