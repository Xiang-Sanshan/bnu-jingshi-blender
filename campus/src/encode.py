"""24p Rec.709 editorial print. The source of every picture is a 16-bit 3840×2160 Cycles frame.
Run from the Campus directory. Compatible with FFmpeg with libass, libx264, zscale and AAC.
"""
import argparse,subprocess,sys,os
from pathlib import Path
from printfilm import ROOT,work,ffmpeg,timeprint
from titles import create
FRAME=work/'frames'
def complete(i):
    p=FRAME/('%04d.png'%i)
    if not p.exists() or p.stat().st_size<500000:return False
    with p.open('rb') as f:
        h=f.read(26);f.seek(-12,2)
        return h.startswith(b'\x89PNG') and h[16:25]==b'\x00\x00\x0f\x00\x00\x00\x08\x70\x10' and f.read()[4:8]==b'IEND'
def finishing(width=3840,version='cn',first=1):
    filters=[timeprint(width)]
    if first!=1:filters+=['setpts=PTS+%d/24/TB'%(first-1)]
    if version=='cn':
        filters+=['fade=t=out:st=55.70:d=5.32:color=0x100e0c','ass=captions/Mandarin.ass']
    if version=='titles':filters+=['fade=t=out:st=55.7:d=5.32:color=0x100e0c','ass=captions/Titles.ass']
    if version!='clean':filters+=['fade=t=in:st=0:d=0.58','fade=t=out:st=59.27:d=0.69']
    if first!=1:filters+=['setpts=PTS-STARTPTS']
    return ','.join(filters)
def movie(count=1440,first=1,version='cn',test=False):
    final=(count,first)==(1440,1) and not test
    create()
    names={'cn':'BNU_Campus_4K','clean':'BNU_Campus_Clean_4K','titles':'BNU_Campus_Titles_4K'}
    out=ROOT/(names[version]+'.mp4') if final else work/'test.mp4'
    ins=[]
    if test:
        # A typography and delivery rehearsal, always kept outside the export folder.
        ins=['-loop','1','-framerate','24','-i','review/NativeCheck/'+('68' if first<800 else '1387')+'.jpg']
    else:
        for n in range(first,first+count):
            if not complete(n):raise ValueError('Missing or incomplete frame '+str(n))
        ins=['-framerate','24','-start_number',str(first),'-i',str(FRAME/'%04d.png')]
    seek=['-ss',str((first-1)/24.)]
    cmd=[ffmpeg,'-v','warning','-stats','-stats_period','12','-y','-threads','6','-filter_threads','8',*ins,
         *seek,'-i','audio/Master.wav',*seek,'-i','audio/MusicFX.wav','-map','0:v:0','-map','1:a:0','-map','2:a:0',
         '-t',str(count/24.),'-vf',finishing(3840,version,first),'-fps_mode','passthrough','-pix_fmt','yuv420p',
         '-c:v','libx264','-preset','medium','-threads','12','-profile:v','high','-level:v','5.1','-crf','16.8',
         '-x264-params','keyint=48:min-keyint=1:aq-mode=3:aq-strength=0.77:ref=4:bframes=4',
         '-maxrate','100M','-bufsize','128M','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
         '-color_range','tv','-c:a','aac','-b:a','320k','-ar','48000','-ac','2',
         '-metadata:s:a:0','title=普通话 | Mandarin','-metadata:s:a:0','language=zho',
         '-metadata:s:a:0','handler_name=普通话 | Mandarin','-disposition:a:0','default',
         '-metadata:s:a:1','title=配乐与音效 | Music & effects','-metadata:s:a:1','language=zxx',
         '-metadata:s:a:1','handler_name=配乐与音效 | Music & effects','-disposition:a:1','0',
         '-metadata','title=风过木铎 | A Lesson Remembered',
         '-metadata','comment=北京师范大学海淀校园三维重建习作 | Independent 3D reconstruction. Synthetic narration.',
         '-movflags','+faststart','-video_track_timescale','24000',str(out)]
    print('EXPORT',out,flush=True)
    subprocess.run(cmd,cwd=ROOT,check=True)
    print('WRITTEN',out.stat().st_size,flush=True)
def preview():
    subprocess.run([ffmpeg,'-v','warning','-stats','-y','-i','BNU_Campus_4K.mp4','-map','0:v','-map','0:a:0',
             '-vf','scale=1920:1080:flags=lanczos','-c:v','libx264','-preset','fast','-crf','17.6','-pix_fmt','yuv420p',
             '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','copy','-movflags','faststart',
             'BNU_Preview_1080p.mp4'],cwd=ROOT,check=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--count',type=int,default=1440)
    ap.add_argument('--first',type=int,default=1)
    ap.add_argument('--type',choices=['clean','cn','titles','preview'],default='cn')
    ap.add_argument('--title-test',action='store_true')
    args=ap.parse_args()
    if args.type=='preview':preview()
    else:movie(args.count,args.first,args.type,args.title_test)
