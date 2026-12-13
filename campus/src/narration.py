"""Mandarin narration, on-device inference. Only original copy is spoken."""
from pathlib import Path
import sys,os,wave
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'work'/'pydeps'))
import numpy as np, sherpa_onnx as sh
from scipy import signal
from scipy.io.wavfile import write
out=BASE/'work'/'lines'
out.mkdir(exist_ok=True)
folder=BASE/'work'/'kokoro-multi-lang-v1_1'
def model():
    c=lambda name:str(folder/name)
    cfg=sh.OfflineTtsConfig(model=sh.OfflineTtsModelConfig(kokoro=sh.OfflineTtsKokoroModelConfig(
        model=c("model.onnx"),voices=c("voices.bin"),tokens=c("tokens.txt"),
        lexicon=c("lexicon-us-en.txt")+","+c("lexicon-zh.txt")), num_threads=4,provider='cpu'))
    assert cfg.validate()
    return sh.OfflineTts(cfg)
def synth(tts,txt,sid,speed=1.):
    snd=tts.generate(txt,sid=sid,speed=speed)
    sr=snd.sample_rate
    x=np.asarray(snd.samples,dtype=np.float32)
    x=signal.sosfilt(signal.butter(2,65,fs=sr,btype="high",output='sos'),x)
    x/=max(0.05,np.max(abs(x)))
    on=np.where(abs(x)>.012)[0]
    if not len(on):raise ValueError("Empty voice")
    x=x[max(0,on[0]-int(sr*.08)):on[-1]+int(sr*.18)]
    return signal.resample_poly(x,48000,sr)
def save(name,x):
    write(out/(name+'.wav'),48000,(np.clip(x*.87,-1,1)*32767).astype('<i2'))
if __name__=='__main__':
    tts=model()
    if '--cast' in sys.argv:
        clips=[]
        for s in [60,66,72,81,88,94,101,19,34]:
            a=synth(tts,'风，吹过木铎。',s,.94)
            print(s,len(a)/48000,flush=True)
            clips.extend([a,np.zeros(11800)])
        write(out/'casting.wav',24000,(np.clip(signal.resample_poly(np.concatenate(clips),1,2)*.83,-1,1)*32767).astype('<i2'))
    else:
        from script import LINES
        sid=int(sys.argv[1])
        retakes={1:('一九零二年，京师大学堂设师范馆。',1.012),4:('还记得吗，老师俯下身来，陪你等一颗豆子发芽。',.94),
             6:('你快跑不动的时候，他也放慢了脚步。',.91),9:('这一回，是你慢了半步。',.982),11:('这里是，北京师范大学。',.94)}
        for i,(t,duration,caption,spoken) in enumerate(LINES):
            if i in (5,7):continue
            if i in retakes:
                text,rate=retakes[i]
                a=synth(tts,text,sid,rate)
                if i in (4,6):
                    split=round((2.93 if i==4 else 2.41)*48000)
                    save('line%02d'%(i+1),a[split:]);a=a[:split]
                save('line%02d'%i,a)
                continue
            txt=spoken or caption
            a=synth(tts,txt,sid,.897 if i in (0,4,8,9,10) else .93)
            if len(a)>duration*48000:
                a=synth(tts,txt,sid,.94*len(a)/(duration*48000))
            save("line%02d"%i,a)
            print("%02d   %.2f  %.2f / %.2f  %s"%(i,t,len(a)/48000,duration,txt),flush=True)
