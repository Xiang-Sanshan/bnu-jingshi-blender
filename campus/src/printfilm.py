"""Lab timing. Neutral Rec.709, slightly cooler blacks and soft warm highlights.
The 3D lighting system, camera and DOF are rendered by Cycles. No photographic backing plates."""
from pathlib import Path
import sys, json, shutil, subprocess
ROOT=Path(__file__).resolve().parents[1]
work=ROOT/'work'
ffmpeg=shutil.which('ffmpeg') or str(next((work/'pydeps'/'imageio_ffmpeg'/'binaries').glob('ffmpeg*.exe')))
def timeprint(width,mode=1):
    if mode==0:return "format=yuv420p"
    toe=("format=gbrp16le,curves=r='0/.013 .09/.078 .25/.259 .45/.474 .69/.731 .87/.886 1/.987':"
         "g='0/.019 .09/.091 .25/.262 .45/.468 .69/.712 .87/.872 1/.974':"
         "b='0/.031 .09/.103 .25/.269 .45/.454 .69/.676 .87/.836 1/.957',")
    optics="gblur=sigma=%.3f:steps=2,"%(max(.308,.75*width/3840))
    lab=("zscale=matrixin=gbr:rangein=full:matrix=709:range=limited:dither=error_diffusion,format=yuv444p,"
         "eq=saturation=0.899,vignette=angle=PI/8.9:eval=init:mode=forward,"
         "noise=c0s=5:c0f=t+u:c1s=2:c1f=t+u:c2s=2:c2f=t+u:all_seed=1695,format=yuv420p")
    return "crop=trunc(iw/2)*2:trunc(ih/2)*2:0:0,"+toe+optics+lab
def reels(batch,numbers=None):
    idx=json.loads((ROOT/'review'/'shots.json').read_text(encoding='utf8'))
    d=ROOT/'review'/batch
    out=work/'screen'/batch;out.mkdir(parents=True,exist_ok=True)
    clips=sorted(int(p.stem) for p in d.glob('*.jpg') if p.stem.isdigit())
    for i,info in enumerate(idx):
        if numbers and i+1 not in numbers:continue
        frames=[n for n in clips if info['first']<=n<=info['last']]
        if not frames or len(frames)<24:continue
        assert len(frames)==frames[-1]+1-frames[0]
        path=out/('%02d.mp4'%(i+1))
        cmd=[ffmpeg,'-y','-loglevel','error','-threads','4','-filter_threads','4','-framerate','24','-start_number',str(frames[0]),'-i',str(d/'%04d.jpg'),'-vf',timeprint(1152),'-frames:v',str(len(frames)),'-an','-pix_fmt','yuv420p','-c:v','libx264','-threads','6','-preset','fast','-crf','14','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-movflags','+faststart',str(path)]
        subprocess.run(cmd,check=True)
        print(path.name,len(frames),path.stat().st_size,flush=True)
if __name__=='__main__':reels(sys.argv[1],list(map(int,sys.argv[2:])))
