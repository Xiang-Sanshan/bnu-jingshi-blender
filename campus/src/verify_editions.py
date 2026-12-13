"""Verify stream identity, audio roles, editorial differences and preview timing.
After verify_video.py, run with no arguments in the extracted project.
No temporary frames or per-shot source reels are needed.
"""
import subprocess, struct, json, wave, hashlib
import numpy as np
from verify_video import boxes, ROOT, ffmpeg, track_info

def metadata(path):
    with path.open('rb') as f:
        while True:
            n,t=struct.unpack('>I4s',f.read(8))
            if t==b'moov':
                moov=f.read(n-8)
                break
            assert n>=8
            f.seek(n-8,1)
    answer=[]
    for typ,chunk in boxes(moov):
        if typ!='trak':continue
        t=dict(boxes(chunk))
        md=dict(boxes(t['mdia']))
        if md['hdlr'][8:12]!=b'soun':continue
        langbits=struct.unpack_from('>H',md['mdhd'],20)[0]
        lang=''.join(chr(((langbits>>bit)&31)+96) for bit in (10,5,0))
        desc=dict(boxes(dict(boxes(md['minf']))['stbl']))['stsd']
        assert desc[12:16]==b'mp4a'
        stereo=struct.unpack_from('>H',desc,32)[0]
        answer.append(dict(language=lang,enabled=bool(t['tkhd'][3]&1),channels=stereo,
            name=md['hdlr'][24:].rstrip(b'\0').decode('utf8')))
    return answer

def correlation(x,y):
    a=x.astype('f8').ravel()
    b=y.astype('f8').ravel()
    return round(float(np.sum(a*b)/np.sqrt(np.sum(a*a)*np.sum(b*b))),7)

def tracks(path,preview=False,count=1440):
    tags=metadata(path)
    names=['Master'] if preview else ['Master','MusicFX']
    assert len(tags)==len(names)
    for i,(tag,src) in enumerate(zip(tags,names)):
        assert tag['language']==['zho','zxx'][i] and tag['enabled']==(i==0) and tag['channels']==2,tag
        raw=subprocess.check_output([ffmpeg,'-xerror','-v','error','-i',str(path),
                   '-map','0:a:'+str(i),'-f','f32le','-'])
        dec=np.frombuffer(raw,'<f').reshape(-1,2)
        ref=ROOT/'audio'/(src+'.wav')
        with wave.open(str(ref),'rb') as w:
            assert (w.getnchannels(),w.getframerate(),w.getsampwidth())==(2,48000,2)
            orig=np.frombuffer(w.readframes(count*2000),'<i2').reshape(-1,2)/32768.
        assert abs(len(dec)-len(orig))<2048
        end=min(len(dec),len(orig))
        coeff=[correlation(dec[:end,k],orig[:end,k]) for k in (0,1)]
        tag.update(original=ref.name,correlation_LR=coeff,reference_samples=len(orig),
                   decoded_samples=len(dec),decoded_pcm_sha256=hashlib.sha256(raw).hexdigest())
        assert min(coeff)>.988,tag
    return tags

def frame(path,k):
    time=max(0,(k-1)/24-0.00005)
    data=subprocess.check_output([ffmpeg,'-v','error','-xerror','-threads','4',
        '-ss',f'{time:.7f}','-i',str(path),'-map','0:v:0','-frames:v','1',
        '-vf','scale=960:540:flags=area','-pix_fmt','gray','-f','rawvideo','-'])
    return np.frombuffer(data,'u1').reshape(540,960).astype('f')

def main():
    files=[ROOT/f for f in ('BNU_Campus_4K.mp4','BNU_Campus_Clean_4K.mp4','BNU_Preview_1080p.mp4')]
    doc={}
    for i,path in enumerate(files):
        assert track_info(path)[0]['samples']==1440
        with path.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
        tags=tracks(path,preview=i==2)
        print(path.name,[tag['correlation_LR'] for tag in tags],flush=True)
        doc[path.name]=dict(sha256=sha,audio=tags)
    for path in files[1:]:
        t=doc[path.name]['audio']
        for idx,info in enumerate(t):
            ref=doc[files[0].name]['audio'][idx]
            assert info['decoded_pcm_sha256']==ref['decoded_pcm_sha256'],(path,idx)
    doc['comparison']=[]
    # One caption or title sample per shot, plus fade endpoints. The image
    # comparison excludes caption bands from shots 2–11 to verify alignment.
    shotlist=json.loads((ROOT/'review'/'shots.json').read_text(encoding='utf8'))
    cues=json.loads((ROOT/'review'/'spotting.json').read_text(encoding='utf8'))
    import re
    subs={}
    def ticks(ts):
        h,m,s,f=[int(item) for item in re.split('[:,]',ts)]
        return f+1000*(s+60*m+3600*h)
    for code in ['zh-Hans','en']:
        lines=(ROOT/'captions'/f'Wind.{code}.srt').read_text(encoding='utf-8-sig').strip().split('\n\n')
        ts=[]
        assert len(lines)==len(cues)
        for n,block in enumerate(lines):
            number,timing,*caption=block.splitlines()
            a,b=map(ticks,timing.split(' --> '))
            assert int(number)==n+1 and 0<=a<b<60000 and caption
            if n:assert ts[-1][1]<a
            if code=='zh-Hans':assert ''.join(caption)==cues[n][2]
            ts.append([a,b])
        subs[code]=ts
    assert subs['en']==subs['zh-Hans']
    doc['subtitle_intervals_ms']=subs['en']
    # In addition to the per-shot check, verify the date/location caption.
    a=frame(files[0],196);b=frame(files[1],196)
    corner=int((np.abs(a-b)[22:83,18:220]>30).sum())
    assert corner>56,corner
    doc['location_caption_pixels']=corner
    for i,shot in enumerate(shotlist):
        # The revised narration spans cuts and deliberately yields to the
        # track sound. In a wordless shot verify the absence of a caption.
        start=(shot['first']-1)/24.;end=shot['last']/24.
        spans=[(max(start,a),min(end,b)) for a,b,_ in cues if min(end,b)-max(start,a)>.45]
        lettered=True
        if i==0:k=73
        elif i==11:k=1379
        elif spans:
            lo,hi=max(spans,key=lambda v:v[1]-v[0])
            k=round(12*(lo+hi))+1
        else:
            k=(shot['first']+shot['last'])//2
            lettered=False
        assert shotlist[i]['first']<=k<=shotlist[i]['last']
        main,clean,small=[frame(p,k) for p in files]
        diff=np.abs(main-clean)
        preview_mae=float(np.mean(np.abs(main-small)))
        assert preview_mae<5,(k,preview_mae)
        roi=diff[446:531,133:827]
        if i==0:roi=diff[48:171,:333]
        if i==11:roi=diff[165:338,180:780]
        changed=int((roi>34.).sum())
        common_mae=round(float(diff[:412].mean()),4)
        print('CHECK',k,changed,common_mae,round(preview_mae,3),flush=True)
        if lettered:assert changed>110,(k,changed)
        else:assert changed<44 and float(np.mean(diff))<1.9,(k,changed)
        if 0<i<11:assert common_mae<4,(k,common_mae)
        doc['comparison'].append(dict(frame=k,lettering_expected=lettered,title_or_caption_pixels_above_34_at_960=changed,
            upper_image_mae=common_mae,preview_mae=round(preview_mae,4)))
    doc['fades']={}
    for k in (1,1440):
        x,y=[round(float(frame(p,k).mean()),3) for p in files[:2]]
        assert x<8 and y>15,(k,x,y)
        doc['fades'][k]=dict(titled_mean=x,clean_mean=y)
    (ROOT/'review'/'editions.json').write_text(json.dumps(doc,indent=2,ensure_ascii=False),encoding='utf8')
    print('EDITIONS PASS')
if __name__=='__main__':main()
