"""Optional Mandarin recognition/timing cross-check, not used to write captions.
Run with recording filenames. Acoustically similar tokens can be confused.
"""
import json,sys,os,subprocess
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'work'/'pydeps'))
import sherpa_onnx as sh
from printfilm import ffmpeg
def inspect(rec,path):
    p=Path(path)
    a=np.frombuffer(subprocess.check_output([ffmpeg,'-v','error','-i',str(p),'-ar','16000','-ac','1','-f','f32le','-']),'<f')
    s=rec.create_stream()
    s.accept_waveform(16000,np.r_[np.zeros(2560,dtype='f'),a,np.zeros(8000,dtype='f')])
    rec.decode_stream(s)
    t=s.result
    y=a[:len(a)//160*160].reshape((-1,160))
    envelope=np.sqrt((y*y).mean(axis=1))
    level=max(.0008,.0175*float(np.quantile(envelope,.937)))
    active=np.flatnonzero(envelope>level)
    gaps=[[round(float(active[i]+1)*.01,2),round(float(active[i+1])*.01,2)] for i in np.flatnonzero(np.diff(active)>=22)]
    offsets=[round(float(v)-.16,3) for v in t.timestamps]
    # The byte-BPE recognizer may split a single CJK character across tokens.
    # Its boundary markers group subunits. Only label exact one-to-one matches.
    beginnings=[tm for tok,tm in zip(t.tokens,offsets) if tok.startswith(chr(9601))]
    timing=list(zip(t.text,beginnings)) if len(t.text)==len(beginnings) else []
    low_floor=max(.00021,.0079*float(np.quantile(envelope,.937)))
    runs=np.flatnonzero(envelope>low_floor)
    quiet=[]
    for i in np.flatnonzero(np.diff(runs)>=9):
        start=round(float(runs[i]+1)*.01,2);end=round(float(runs[i+1])*.01,2)
        order=sum(st<start-.074 for _,st in timing)
        frag=t.text[max(order-3,0):order]+' | '+t.text[order:order+3] if timing else ''
        quiet.append(dict(start=start,end=end,ms=round(1000*(end-start)),approx=frag))
    if quiet and len(a)<320000:print('LOW',[(w['ms'],w['approx']) for w in quiet if w['ms']>99],flush=True)
    print(p.name,round(len(a)/16000.,3),t.text,gaps,flush=True)
    return dict(path=p.name,transcript=t.text,timing=timing,low_runs=quiet,detected_activity=[float(active[0])*.01,float(active[-1])*.01],
          internal_gaps_s=gaps,duration=len(a)/16000.)
if __name__=='__main__':
    a=ROOT/'work'/'asr'
    rec=sh.OfflineRecognizer.from_zipformer_ctc(model=str(a/'model.int8.onnx'),tokens=str(a/'tokens.txt'),num_threads=2)
    results=[inspect(rec,f) for f in sys.argv[1:]]
    (ROOT/'work'/'transcript.json').write_text(json.dumps(results,ensure_ascii=False,indent=1),encoding='utf8')
