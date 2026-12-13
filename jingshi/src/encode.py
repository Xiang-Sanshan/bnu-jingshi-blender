"""4K / 24p Rec.709 export from the complete 16-bit PNG sequence.
Dependencies: Python 3, FFmpeg (zscale / libx264 / AAC)."""
import argparse,shutil,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;work=ROOT/'work'
ffmpeg=shutil.which('ffmpeg') or str(next((work/'packages'/'imageio_ffmpeg'/'binaries').glob('ffmpeg*.exe')))
FRAME=work/'frames'
def complete(i):
    p=FRAME/('%04d.png'%i)
    if not p.exists() or p.stat().st_size<500000:return False
    with p.open('rb') as f:
        h=f.read(26);f.seek(-12,2)
        return h[16:25]==b'\x00\x00\x0f\x00\x00\x00\x08\x70\x10' and f.read()[4:8]==b'IEND'
def movie(count=1440,first=1):
    final=count==1440 and first==1
    out=ROOT/'BNU_Jingshi_4K.mp4' if final else work/'test.mp4'
    if final and out.exists():raise FileExistsError(out)
    for n in range(first,first+count):
        if not complete(n):raise ValueError('Missing or incomplete frame '+str(n))
    # An exceptionally mild toe lift retains the cast shadows under the hall.
    grade=("format=gbrp16le,curves=r='0/0.006 0.145/0.154 0.43/0.46 0.74/0.774 0.928/0.946 1/0.997':"
           "g='0/0.008 0.145/0.153 0.43/0.451 0.74/0.765 0.928/0.938 1/0.995':"
           "b='0/0.014 0.145/0.154 0.43/0.445 0.74/0.754 0.928/0.937 1/0.993',"
           f"curves=all='0/0 0.05/0.058 0.16/0.197 0.32/0.35 0.60/0.604 1/1':enable='between(n+{first},673,816)',"
           f"curves=all='0/0 0.12/0.132 0.34/0.375 0.62/0.637 1/1':enable='between(n+{first},1105,1248)',"
           "zscale=matrixin=gbr:rangein=full:matrix=709:range=limited:dither=error_diffusion,format=yuv420p")
    pre=[ffmpeg,'-y','-loglevel','warning','-stats_period','10','-stats','-filter_threads','7',
         '-framerate','24','-start_number',str(first),'-threads','6','-i',str(FRAME/'%04d.png')]
    for name in ('Jingshi','Ambience'):
        pre+=['-ss',str((first-1)/24),'-i',str(ROOT/'audio'/(name+'.wav'))]
    cmd=pre+['-map','0:v:0','-map','1:a:0','-map','2:a:0','-t',str(count/24),'-vf',grade,
         '-c:v','libx264','-profile:v','high','-level:v','5.1','-threads:v','16',
         '-preset','slow' if final else 'veryfast','-crf','15.8','-pix_fmt','yuv420p','-g','48','-keyint_min','12',
         '-maxrate','100M','-bufsize','140M',
         '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
         '-c:a','aac','-b:a:0','256k','-b:a:1','224k','-ar','48000','-ac','2',
         '-disposition:a:0','default','-disposition:a:1','0',
         '-metadata:s:a:0','handler_name=Piano + ambience','-metadata:s:a:1','handler_name=Ambience',
         '-metadata','title=木铎金声 · 京师广场 | Beijing Normal University',
         '-metadata','comment=Blender 3D reconstruction. Original score using Salamander Grand Piano samples by Alexander Holm, CC BY 3.0. https://sfzinstruments.github.io/pianos/salamander/ https://creativecommons.org/licenses/by/3.0/ Edited and mixed. Park ambiences by Thimras, empty city park.wav by Anya_Media, CC0.',
         '-movflags','+faststart',str(out)]
    print('EXPORT',out,flush=True)
    subprocess.run(cmd,check=True)
    print('WRITTEN',out.stat().st_size)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--count',type=int,default=1440)
    ap.add_argument('--first',type=int,default=1)
    args=ap.parse_args()
    movie(args.count,args.first)
