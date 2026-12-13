"""Check changing occlusion and clearance at both ends of a camera move.
The pictures are the selected physical cameras, without typography.
Run on the working scene, not in the supplied sound edit.
"""
import sys,bpy
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from base import S,ROOT
from light import optix
optix()
tag,*frames=sys.argv[sys.argv.index('--')+1:]
dest=ROOT/'review'/tag
dest.mkdir(parents=True,exist_ok=True)
S.render.resolution_percentage=40
S.render.use_motion_blur=True
S.render.use_persistent_data=True
S.render.image_settings.file_format='JPEG'
S.render.image_settings.quality=97
S.cycles.samples=10
S.cycles.use_adaptive_sampling=False
for k in map(int,frames):
    assert 0<k<=1440
    S.frame_set(k)
    S.render.filepath=str(dest/('%04d.jpg'%k))
    print(k,S.camera.name)
    bpy.ops.render.render(write_still=True)
