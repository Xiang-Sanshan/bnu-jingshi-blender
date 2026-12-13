"""Cycles master. Invoke with the saved blend in Blender background and -- START END [SAMPLES].
Only validated frames are skipped on resume. Filenames are always real scene-frame indices.
"""
import sys, bpy, time, shutil, struct
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from base import ROOT,S
from light import optix
optix()
R=S.render;C=S.cycles
assert S.render.engine=='CYCLES' and len(S.timeline_markers)==9
assert R.fps==24 and R.fps_base==1.0
sizes=[(1,168,12),(169,360,12),(361,504,14),(505,672,12),(673,816,14),(817,936,14),(937,1104,14),(1105,1248,16),(1249,1440,12)]
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
start,end=[int(i) for i in a[:2]] if len(a)>1 else (1,1440)
assert 1<=start<=end<=1440
D=ROOT/'work'/'frames';D.mkdir(parents=True,exist_ok=True)
R.resolution_percentage=100;R.resolution_x=3840;R.resolution_y=2160
R.image_settings.file_format='PNG';R.image_settings.color_depth='16';R.image_settings.color_mode='RGB'
R.image_settings.compression=16
R.use_motion_blur=True;R.motion_blur_shutter=.43
R.use_persistent_data=True;R.use_placeholder=False;R.use_overwrite=True
C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.denoising_use_gpu=True
C.use_adaptive_sampling=False;C.use_animated_seed=False
C.max_bounces=4;C.diffuse_bounces=2;C.glossy_bounces=3;C.transmission_bounces=4
def done(i):
    p=D/('%04d.png'%i)
    if not p.is_file() or p.stat().st_size<500000:return False
    with open(p,'rb') as f:
        h=f.read(26);f.seek(-12,2)
        return h.startswith(b'\x89PNG') and struct.unpack('>II',h[16:24])==(3840,2160) and h[24]==16 and f.read()[4:8]==b'IEND'
print('CYCLES',C.device,'frames',start,end,'work',D,flush=True)
R.filepath=str(D/'####')
for lo,hi,samples in sizes:
    i=max(lo,start);last=min(hi,end)
    while i<=last:
        if done(i):
            i+=1
            continue
        j=i
        while j<last and not done(j+1):j+=1
        assert shutil.disk_usage(D).free>4.0e9,'Insufficient space'
        C.samples=int(a[2]) if len(a)>2 else samples
        S.frame_start=i;S.frame_end=j;S.frame_set(i)
        print('BEGIN',i,j,'spp',C.samples,'camera',S.camera.name,flush=True)
        bpy.ops.render.render(animation=True)
        assert all(done(k) for k in range(i,j+1)),(i,j)
        print('VERIFIED',i,j,flush=True)
        i=j+1
print('DONE',start,end,flush=True)
