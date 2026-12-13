"""Second recording conform. Burn changed captions onto a VERIFIED clean
native UHD intermediate when its linear source frames have been retired.
Never rescale or reapply the lab grade. In silent passages copy bit for bit.
For a fresh production use cutroom.py print on the 16-bit frames as usual.
"""
import json,subprocess,shutil,sys
from cutroom import ROOT,OUT,manifest,validate,video_name,span,verified,ffmpeg,print_one,complete
from titles import create
def conform(k):
    assert 1<k<12
    a,b=verified(k)
    clean=video_name(k,'clean')
    target=video_name(k,'cn')
    tmp=target.with_suffix('.conforming.mp4')
    cues=json.loads((ROOT/'review'/'spotting.json').read_text(encoding='utf8'))
    keep=any(x-.09<b/24 and y+.15>(a-1)/24. for x,y,*_ in cues)
    if not keep:
        shutil.copyfile(clean,tmp)
        source='Bit-exact clean UHD, no speech or lettering in this shot.'
    elif all(complete(i) for i in range(a,b+1)):
        print_one(k,'cn',True)
        return
    else:
        source='Revised subtitles from verified clean UHD, 1:1. Original Cycles 16-bit RGB, no second grade.'
        filt='setpts=PTS+%d/24/TB,ass=captions/Mandarin.ass,setpts=PTS-STARTPTS'%(a-1)
        cmd=[ffmpeg,'-y','-v','error','-xerror','-threads','4','-filter_threads','4','-i',str(clean),
             '-an','-vf',filt,'-fps_mode','passthrough','-pix_fmt','yuv420p','-c:v','libx264',
             '-preset','medium','-profile:v','high','-level:v','5.1','-crf','12.5','-threads','9',
             '-x264-params','keyint=48:min-keyint=1:aq-mode=3:aq-strength=0.77:ref=4:bframes=4:rc-lookahead=24',
             '-maxrate','125M','-bufsize','144M','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
             '-color_range','tv','-video_track_timescale','24000',str(tmp)]
        subprocess.run(cmd,check=True,cwd=ROOT)
    st=validate(tmp,b-a+1)
    ok=manifest/('%02d_cn.json'%k)
    tmp.replace(target)
    ok.write_text(json.dumps(dict(first=a,last=b,format=source,stream=st),ensure_ascii=False,indent=2),encoding='utf8')
    print('RECONFORMED',k,verified(k),source,flush=True)
if __name__=='__main__':
    create()
    for k in map(int,sys.argv[1:]):conform(k)
