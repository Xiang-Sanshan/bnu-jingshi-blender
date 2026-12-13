"""Disk-efficient equivalent of encode.py. Print once, spool native UHD by cut and mux without a video transcode.
Commands: cutroom.py print 1 2   /   cutroom.py join 12   /   cutroom.py check 1 12
The intermediate video has no audio. Both final tracks come directly from the WAV mixes.
"""
import json,hashlib,math,struct,sys,subprocess,os
from pathlib import Path
from encode import complete,ffmpeg,ROOT,work,finishing,create
from verify_video import track_info
names={'cn':'BNU_Campus_4K','clean':'BNU_Campus_Clean_4K'}
data=json.loads((ROOT/'review/shots.json').read_text('utf8'))
OUT=work/'rolls';OUT.mkdir(exist_ok=True)
manifest=ROOT/'review'/'Rolls';manifest.mkdir(exist_ok=True)
def digest(f):
    with f.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def video_name(k,kind):
    return OUT/('%02d_%s.mp4'%(k,kind))
def span(k):
    return data[k-1]['first'],data[k-1]['last']
def validate(file,count,full=True):
    tracks=track_info(file)
    t=tracks[0]
    assert len(tracks)==1 and t['codec']=='avc1' and t['samples']==count and t['fps']==24 and t['width']==3840 and t['height']==2160 and t['duration']==count/24,tracks
    if full:subprocess.run([ffmpeg,'-xerror','-v','error','-threads','5','-i',str(file),'-map','0:v:0','-f','null','-'],check=True,cwd=ROOT)
    return dict(bytes=file.stat().st_size,sha256=digest(file),**t)
def print_one(k,kind,force=False):
    first,last=span(k);n=last-first+1
    dest=video_name(k,kind)
    ok=manifest/('%02d_%s.json'%(k,kind))
    if ok.is_file() and dest.is_file() and not force:
        i=json.loads(ok.read_text('utf8'))
        if validate(dest,n,False)==i['stream']:return
    assert all(complete(i) for i in range(first,last+1)),f'Incomplete shot {k}'
    # Limit concurrent image decoders and the x264 lookahead to bound RAM usage.
    tmp=dest.with_suffix('.writing.mp4')
    cmd=[ffmpeg,'-xerror','-v','error','-y','-threads','3','-filter_threads','5',
         '-framerate','24','-start_number',str(first),'-i','work/frames/%04d.png',
         '-map','0:v','-frames:v',str(n),'-vf',finishing(3840,kind,first),'-fps_mode','passthrough','-pix_fmt','yuv420p',
         '-c:v','libx264','-preset','medium','-threads','10','-profile:v','high','-level:v','5.1','-crf','16.6',
         '-x264-params','keyint=48:min-keyint=1:aq-mode=3:aq-strength=0.77:ref=4:bframes=4:rc-lookahead=24',
         '-maxrate','100M','-bufsize','128M','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
         '-color_range','tv','-an','-video_track_timescale','24000',str(tmp)]
    print('PRINT',k,kind,first,last,flush=True)
    subprocess.run(cmd,check=True,cwd=ROOT)
    stat=validate(tmp,n)
    tmp.replace(dest)
    info=dict(first=first,last=last,format='3840×2160 RGB 16-bit PNG, direct Cycles render',stream=stat)
    ok.write_text(json.dumps(info,indent=2,ensure_ascii=False),encoding='utf8')
    print('DECODED',k,kind,n,'frames',stat['bytes'],'bytes',flush=True)
def verified(k):
    a,b=span(k)
    for key in names:
        meta=manifest/('%02d_%s.json'%(k,key))
        record=json.loads(meta.read_text('utf8'))
        assert record['first']==a and record['last']==b
        assert validate(video_name(k,key),b-a+1,False)==record['stream']
    return a,b
def assemble(kind,stop):
    assert stop in range(1,13)
    num=span(stop)[1]
    for k in range(1,stop+1):verified(k)
    table=OUT/(kind+'.concat')
    # Explicit durations avoid drift from rounded MP4 movie-header durations.
    table.write_text(''.join("file '%s'\nduration %.9f\n"%(video_name(k,kind).name,(span(k)[1]-span(k)[0]+1)/24.) for k in range(1,stop+1)),encoding='ascii')
    file=ROOT/(names[kind]+'.mp4') if stop==12 else ROOT/'review'/('Opening_%02d_%s.mp4'%(stop,kind))
    args=[ffmpeg,'-v','warning','-y','-f','concat','-safe','1','-i',str(table),'-i','audio/Master.wav','-i','audio/MusicFX.wav',
        '-map','0:v:0','-map','1:a:0','-map','2:a:0','-t','%.10f'%(num/24.),'-c:v','copy','-video_track_timescale','24000',
        '-c:a','aac','-b:a','320k','-ar','48000','-ac','2','-disposition:a:0','default','-disposition:a:1','0',
        '-metadata:s:a:0','language=zho','-metadata:s:a:1','language=zxx',
        '-metadata:s:a:0','handler_name=普通话 | Mandarin','-metadata:s:a:1','handler_name=配乐与音效 | Music & effects',
        '-metadata','title=风过木铎 | A Lesson Remembered',
        '-metadata','comment=北京师范大学海淀校园三维重建习作 | Independent 3D reconstruction. Synthetic narration.',
        '-movflags','+faststart',str(file)]
    print('MUX',file.name,num,flush=True)
    subprocess.run(args,cwd=ROOT,check=True)
    tr=track_info(file)
    assert tr[0]['samples']==num and tr[0]['fps']==24 and len(tr)==3,tr
    if stop!=12:
        subprocess.run([ffmpeg,'-xerror','-v','error','-threads','6','-i',str(file),'-map','0','-f','null','-'],check=True)
    print('VIDEO',file.name,num,file.stat().st_size,flush=True)
def main():
    action=sys.argv[1]
    create()
    if action=='join':
        last=int(sys.argv[2])
        for key in (names if last==12 else ['cn']):assemble(key,last)
    else:
        start,end=map(int,sys.argv[2:4])
        assert 1<=start<=end<=12
        for k in range(start,end+1):
            if action=='print':
                for key in names:print_one(k,key,'--force' in sys.argv)
            elif action!='check':raise ValueError(action)
            print('VERIFIED',k,*verified(k),flush=True)
if __name__=='__main__':main()
