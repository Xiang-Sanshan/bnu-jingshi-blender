"""Keep 24 consecutive motion samples for each shot across peer-review rounds.
This does not contribute any frames to the 60-second UHD master.
"""
import subprocess,sys
from printfilm import ROOT,ffmpeg,work
def cut(name,table,sound=True):
    total=len(table)
    # Re-encode a reduced sample for each edit prior to concatenation. Avoid
    # simultaneous decoders because Cycles uses most of the host memory.
    d=work/'milestone';d.mkdir(exist_ok=True)
    files=[]
    for j,(ver,k) in enumerate(table):
        path=work/'screen'/('R%02d'%ver)/('%02d.mp4'%k)
        if not path.exists():path=ROOT/'review'/'Iterations'/path.parent.name/path.name
        f=d/('%03d.mp4'%j)
        subprocess.run([ffmpeg,'-y','-v','error','-threads','2','-i',str(path),
            '-vf','scale=1152:648:flags=lanczos,setsar=1','-an','-c:v','libx264','-threads','3','-preset','veryfast',
            '-crf','15','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
            '-video_track_timescale','24000',str(f)],check=True)
        files.append("file '"+f.name+"'")
    (d/'roll.txt').write_text('\n'.join(files),encoding='ascii')
    audio=['-ss','48','-i',str(ROOT/'audio/MusicFX.wav'),'-af','afade=in:st=0:d=0.27','-c:a','aac','-b:a','256k'] if sound else ['-an']
    path=ROOT/'review'/(name+'.mp4')
    subprocess.run([ffmpeg,'-y','-v','error','-f','concat','-safe','0','-i',str(d/'roll.txt'),*audio,
         '-t',str(total),'-c:v','copy','-movflags','+faststart','-metadata','title=风过木铎 | Camera tests · 1s per shot',str(path)],check=True)
    subprocess.run([ffmpeg,'-xerror','-v','error','-threads','4','-i',str(path),'-f','null','-'],check=True)
    print(path,total,'seconds',path.stat().st_size)
if __name__=='__main__':
    if 'before' in sys.argv:cut('FirstMotion',[(6,k+1) for k in range(12)],False)
    else:cut('TwelveShots',[(ver,k+1) for k,ver in enumerate((6,7,13,6,13,11,6,6,8,11,6,10))])
