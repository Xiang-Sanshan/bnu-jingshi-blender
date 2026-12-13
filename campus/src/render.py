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
assert S.render.engine=='CYCLES' and len(S.timeline_markers)==12
assert R.fps==24 and R.fps_base==1.0
import json
cue=json.loads((ROOT/'review'/'shots.json').read_text(encoding='utf-8'))
levels=[16,14,14,18,16,20,16,12,18,14,16,14]
sizes=[(c['first'],c['last'],spp) for c,spp in zip(cue,levels)]
assert len(sizes)==12 and sizes[0][0]==1 and sizes[-1][1]==1440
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
# Optional local pacing. Rest outside the render computation, in wall time only.
import os,subprocess
if os.getenv("BNU_RENDER_REST")=="1":
    def pause_after_frame(scene,*_):
        frame=scene.frame_current
        since=time.monotonic()
        time.sleep(12.0 if frame%48==0 else 1.5)
        value=None
        while True:
            try:
                reading=subprocess.check_output(
                    ["nvidia-smi","--query-gpu=temperature.gpu","--format=csv,noheader,nounits"],
                    creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0),timeout=2,
                    stderr=subprocess.DEVNULL,text=True)
                value=max(int(i.strip()) for i in reading.splitlines())
            except (ValueError,OSError,subprocess.SubprocessError):
                break
            if value<=73 or time.monotonic()-since>=6.0:break
            time.sleep(.9)
        if frame%12==0 or frame==scene.frame_start:
            print("REST",frame,round(time.monotonic()-since,2),"s",value,"C",flush=True)
    bpy.app.handlers.render_write.append(pause_after_frame)
    print("RENDER REST ENABLED",flush=True)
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
