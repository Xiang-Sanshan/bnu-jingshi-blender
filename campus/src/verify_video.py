"""Validate structure and tracks, fully decode the video, scan for freezes and extract the gallery."""
import json,sys,subprocess,hashlib,struct,math
from pathlib import Path
import numpy as np
from encode import ROOT,work,ffmpeg
def boxes(d):
    a=0
    while a+8<=len(d):
        n,k=struct.unpack_from('>I4s',d,a);extra=0
        if n==1:n=struct.unpack_from('>Q',d,a+8)[0];extra=8
        if not n:return
        yield k.decode('ascii','replace'),d[a+8+extra:a+n]
        a+=n
def track_info(p):
    with p.open('rb') as f:
        while True:
            n,k=struct.unpack('>I4s',f.read(8))
            if k==b'moov':h=f.read(n-8);break
            f.seek(n-8,1)
    tracks=[]
    for name,x in boxes(h):
        if name!='trak':continue
        t=dict(boxes(x));md=dict(boxes(t['mdia']));st=dict(boxes(dict(boxes(md['minf']))['stbl']))
        tk=t['tkhd']
        scale,full=struct.unpack_from('>II',md['mdhd'],12)
        timescale=scale
        n=struct.unpack_from('>I',st['stsz'],8)[0]
        kind=md['hdlr'][8:12].decode();codec=st['stsd'][12:16].decode()
        tr=dict(kind=kind,codec=codec,samples=n,duration=full/scale)
        if kind=='vide':
            tr.update(width=struct.unpack('>I',tk[-8:-4])[0]>>16,height=struct.unpack('>I',tk[-4:])[0]>>16,fps=n/tr['duration'])
        if kind=='soun':tr['sample_rate']=timescale
        tracks.append(tr)
    return tracks
def run(file,count,label="video",preview=False):
    tested=count==1440
    tracks=track_info(file)
    print(tracks,flush=True)
    assert [a['codec'] for a in tracks]==(['avc1','mp4a'] if preview else ['avc1','mp4a','mp4a'])
    t=tracks[0]
    assert t['samples']==count and t['fps']==24 and (t['width'],t['height'])==((1920,1080) if preview else (3840,2160)) and t['duration']==count/24
    assert all(t['sample_rate']==48000 and abs(t['duration']-count/24)<.04 for t in tracks[1:])
    cmd=[ffmpeg,'-xerror','-loglevel','error','-threads','8','-i',str(file)]
    frames=subprocess.Popen(cmd+['-map','0:v','-vf','scale=320:180:flags=area,format=gray','-pix_fmt','gray','-fps_mode','passthrough','-f','rawvideo','-'],stdout=subprocess.PIPE)
    ds=[];avg=[];var=[]
    a=None
    while True:
        raw=frames.stdout.read(320*180)
        if not raw:break
        b=np.frombuffer(raw,np.uint8).astype('f')
        avg.append(float(b.mean()));var.append(float(b.std()))
        if a is not None:ds.append(float(np.abs(b-a).mean()))
        a=b
    assert frames.wait()==0 and len(avg)==count
    ii=slice(14,-24) if tested else slice(None)
    if tested:assert min(avg[ii])>10 and min(var[ii])>5 and min(ds[ii])>.005
    scene=json.loads((ROOT/'review'/'shots.json').read_text('utf8'))
    expected=[c['first'] for c in scene[1:]]
    cuts=sorted((np.argsort(ds)[-11:]+2).tolist()) if tested else []
    print('Luma',min(avg),max(avg),'lowest change',min(ds),'largest changes',cuts,flush=True)
    audio=[]
    for k in range(len(tracks)-1):
        x=np.frombuffer(subprocess.check_output(cmd+['-map',f'0:a:{k}','-f','f32le','-ac','2','-ar','48000','-']),'<f').reshape(-1,2)
        y=dict(samples=len(x),peak_db=round(20*math.log10(float(np.abs(x).max())),2),rms_db=round(10*math.log10(float((x*x).mean())),2))
        print(k,y)
        assert -44<y['rms_db']<-10 and y['peak_db']<0 and abs(len(x)-count*2000)<2048
        audio.append(y)
    if tested:
        report=dict(file=file.name,bytes=file.stat().st_size,tracks=tracks,decoded_frames=count,luma_range=[round(min(avg),2),round(max(avg),2)],min_spatial_std_excluding_fades=round(min(var[ii]),4),min_interframe_difference_excluding_fades=round(min(ds[ii]),5),largest_11_transitions=cuts,expected=expected,audio=audio)
        (ROOT/'review'/(label+'.json')).write_text(json.dumps(report,indent=2),encoding='utf-8')
        print('Cuts match:',cuts==expected)
        assert expected==cuts,(expected,cuts)
        if label!='video':return
        folder=ROOT/'review'/'Film'
        folder.mkdir(exist_ok=True)
        targets=[65,198,337,443,583,687,783,898,1030,1135,1272,1377]
        for j,k in enumerate(targets):
            subprocess.run([ffmpeg,'-loglevel','error','-y','-ss','%.9f'%((k-1)/24),'-i',str(file),'-frames:v','1','-q:v','1',str(folder/f'{j+1:02d}.jpg')],check=True)
    print('DECODE PASS',flush=True)
if __name__=='__main__':
    arg=sys.argv[1] if len(sys.argv)>1 else 'master'
    if arg.isnumeric():run(work/'test.mp4',int(arg))
    elif arg=='preview':run(ROOT/'BNU_Preview_1080p.mp4',1440,'preview',True)
    elif arg=='clean':run(ROOT/'BNU_Campus_Clean_4K.mp4',1440,'clean')
    else:run(ROOT/'BNU_Campus_4K.mp4',1440)
