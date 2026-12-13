"""Produce the 21.5–30.5 second excerpt from the same final camera negatives and score."""
import subprocess
from cutroom import OUT,ROOT,verified,ffmpeg,video_name,track_info
def garden():
    table=OUT/'garden.concat'
    spans=[verified(k) for k in (5,6)]
    assert spans==[(517,636),(637,732)]
    table.write_text(''.join("file '%s'\nduration %.9f\n"%(video_name(k,'cn').name,(b-a+1)/24.)
                             for k,(a,b) in zip((5,6),spans)),encoding='ascii')
    path=ROOT/'review'/'Garden_revision_4K.mp4'
    cmd=[ffmpeg,'-y','-v','error','-f','concat','-safe','1','-i',str(table),
         '-ss','21.5','-i',str(ROOT/'audio'/'Master.wav'),'-t','9',
         '-map','0:v:0','-map','1:a:0','-c:v','copy','-video_track_timescale','24000',
         '-c:a','aac','-b:a','320k','-ar','48000','-ac','2','-metadata:s:a:0','language=zho',
         '-metadata','title=风过木铎 · 片段 | A Lesson Remembered · Excerpt',
         '-movflags','+faststart',str(path)]
    subprocess.run(cmd,check=True)
    subprocess.run([ffmpeg,'-xerror','-v','error','-threads','4','-i',str(path),'-map','0','-f','null','-'],check=True)
    t,a=track_info(path)
    assert (t['width'],t['height'],t['fps'],t['samples'],t['duration'])==(3840,2160,24,216,9)
    assert a['sample_rate']==48000 and abs(a['duration']-9)<.04
    print(t,a,path.stat().st_size)
def first_half():
    spans=[verified(k) for k in range(1,7)]
    assert spans[0][0]==1 and spans[-1][1]==732
    table=OUT/'half.concat'
    table.write_text(''.join("file '%s'\nduration %.9f\n"%(video_name(k,'cn').name,(b-a+1)/24.)
                             for k,(a,b) in enumerate(spans,1)),encoding='ascii')
    path=ROOT/'review'/'Campus_30s.mp4'
    cmd=[ffmpeg,'-y','-v','error','-threads','2','-filter_threads','2','-f','concat','-safe','1','-i',str(table),
         '-i',str(ROOT/'audio'/'Master.wav'),'-t','30.5','-map','0:v:0','-map','1:a:0',
         '-vf','scale=1920:1080:flags=lanczos','-c:v','libx264','-preset','veryfast','-threads','3',
         '-crf','17.5','-pix_fmt','yuv420p','-video_track_timescale','24000','-colorspace','bt709',
         '-color_trc','bt709','-color_primaries','bt709','-c:a','aac','-b:a','256k','-ar','48000',
         '-ac','2','-metadata:s:a:0','language=zho','-metadata','title=风过木铎 · 上半段 | A Lesson Remembered · Preview',
         '-movflags','+faststart',str(path)]
    subprocess.run(cmd,check=True)
    subprocess.run([ffmpeg,'-xerror','-v','error','-threads','3','-i',str(path),'-map','0','-f','null','-'],check=True)
    t,a=track_info(path)
    assert (t['width'],t['height'],t['fps'],t['samples'],t['duration'])==(1920,1080,24,732,30.5)
    assert a['sample_rate']==48000 and abs(a['duration']-30.5)<.04
    print(t,a,path.stat().st_size)
if __name__=='__main__':
    import sys
    if '--half' in sys.argv:first_half()
    else:garden()
