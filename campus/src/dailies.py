"""24 fps Cycles short takes at the real frame rate. Argument: folder length% nframes spp [list of shot numbers]."""
from pathlib import Path
import sys,json,bpy
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from base import *
from light import optix
optix()
nm,pct,count,spp,*ids=sys.argv[sys.argv.index('--')+1:]
D=ROOT/'review'/nm
D.mkdir(parents=True,exist_ok=True)
R=S.render
R.resolution_percentage=int(pct)
R.use_persistent_data=True;R.use_motion_blur=True;R.motion_blur_shutter=.43
S.cycles.samples=int(spp);S.cycles.use_adaptive_sampling=False
R.image_settings.file_format='JPEG';R.image_settings.quality=98
seq=json.loads((ROOT/'review'/'shots.json').read_text(encoding='utf8'))
for k in (list(map(int,ids)) or range(1,13)):
    s=seq[k-1];n=int(count)
    if k==7:m=784
    elif k==9:m=1032
    else:m=(s['first']+s['last'])//2
    a=max(s['first'],m-n//2);b=min(a+n-1,s['last'])
    S.frame_start=a;S.frame_end=b
    S.frame_set(a);print('REEL',k,a,b,S.camera.name,flush=True)
    R.filepath=str(D/'####')
    bpy.ops.render.render(animation=True)
    assert all((D/('%04d.jpg'%j)).exists() for j in range(a,b+1))
    print('VERIFIED',k,flush=True)
