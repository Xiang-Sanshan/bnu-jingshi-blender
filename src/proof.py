"""Render unanimated viewpoint checks, or actual timeline frames."""
import bpy,sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from light import optix
from base import *
from plaza import MX,MY,FY,HY
optix()
args=sys.argv[sys.argv.index('--')+1:]
out,pct,samples,*views=args
D=ROOT/'review'/out;D.mkdir(exist_ok=True,parents=True)
S.render.resolution_percentage=int(pct)
S.cycles.samples=int(samples);S.cycles.use_adaptive_sampling=False
S.render.use_motion_blur='full' in out
S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=97
check={
 'hall':((0,-38,1.61),(0,107,16),28.),
 'bell':((MX+19.8,MY-.65,1.55),(MX,MY,6.68),23.5),
 'axial':((1,-56,45),(0,58,10),26.5),
 'west':((MX+12,MY-15,2.7),(MX+1,MY+6,5.75),25.5),
 'rear':((MX-10,MY-14,4.7),(MX+2,MY+4,5.95),24.5),
 'north':((26,84,22),(-22,4,6),29.5),
 'flag':((-13,0,1.9),(1,FY,13),35),
 'gate':((3,73,2.15),(1,120,13),23),
 'detail':((MX+9,MY+4,6.3),(MX,MY,7.3),42)}
cam=add('Survey',bpy.data.cameras.new('Survey'),S.collection)
for view in views:
    if view.isdigit():S.frame_set(int(view))
    else:
        x,y,l=check[view]
        S.camera=cam;cam.location=x;cam.rotation_euler=(Vector(y)-Vector(x)).to_track_quat('-Z','Y').to_euler()
        cam.data.lens=l;cam.data.clip_end=1600
    if 'rgb' in out:S.cycles.denoising_input_passes='RGB'
    if 'nocmp' in out:S.render.use_compositing=False
    S.render.filepath=str(D/(view+'.jpg'))
    print('PROOF',view,flush=True)
    bpy.ops.render.render(write_still=True)
