"""Optional new reading with qwentts.cpp. Managed entirely offline, on CPU.
Each call is a complete sentence or a grammatical group. No voice references.
Microsoft console code pages do not affect the UTF-8 text on stdin.
"""
import subprocess,sys,os,wave,time,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'work'
BOOTH=WORK/'booth'
BOOTH.mkdir(exist_ok=True)
STYLES=[
 'A mature Chinese documentary narrator. Speak Mandarin slowly and intimately, in a low warm natural voice. Tell a remembered story to one listener. Keep connected phrases, gentle falling endings and subtle breath. Understated.',
 'Speak standard Mandarin Chinese in a calm, lived-in, resonant lower register. A restrained, reflective historical film voiceover. Unhurried, conversational and warm, with very natural phrasing.',
 'Soft-spoken Mandarin. An older teacher recalling a winter long ago, reading his own prose with quiet affection. Dark velvety tone. Slow, connected and intimate, with a small wistful smile.',
]
TEXT=[
 '一九零二年冬，京师大学堂师范馆在北京景山东街开学了。',
 '师大的校门，曾经开在和平门外，后来又开在了北太平庄。',
 '这几座校门，一张北京地图就标得下。',
 '可要找齐那些年轻人日后教过书的地方，',
 '就得把一幅中国地图，慢慢铺开。'
]
def record(tag,txt,voice='uncle_fu',mood=0,seed=27,temperature=.76,cap=215):
    exe=Path(os.getenv('QWEN_TTS_EXE',WORK/'qcpu'/'qwen-tts.exe'))
    name=BOOTH/(tag+'.wav')
    style=STYLES[mood] if isinstance(mood,int) else mood
    cmd=[str(exe),'--model','work/talker.gguf','--codec','work/codec.gguf',
         '--device','CPU','--lang','Chinese','--speaker',voice,'--instruct',style,
         '--seed',str(seed),'--max-new',str(cap),'--temp',str(temperature),
         '--sub-temp','.83','--top-p','.92','--codec-chunk-dur','18',
         '-o',str(name)]
    if voice=='design':
        cmd[2]='work/design.gguf'
        idx=cmd.index('--speaker')
        del cmd[idx:idx+2]
    log=BOOTH/(tag+'.log')
    tick=time.monotonic()
    print('RECORD',tag,txt,flush=True)
    with log.open('wb') as f:
        r=subprocess.run(cmd,cwd=ROOT,input=(txt+'\n').encode('utf8'),stdout=f,stderr=f,
             env={**os.environ,'OMP_NUM_THREADS':'6'},timeout=550)
    if r.returncode:
        print(log.read_text(encoding='utf8',errors='replace')[-715:],flush=True)
        raise RuntimeError(r.returncode)
    with wave.open(str(name),'rb') as w:
        assert w.getframerate()==24000 and w.getnchannels()==1
        d=w.getnframes()/24000.
    print(tag,'duration',round(d,3),'wall',round(time.monotonic()-tick,2),flush=True)
    meta=dict(tag=tag,txt=txt,voice=voice,mood=style,seed=seed,temperature=temperature,cap=cap)
    name.with_suffix('.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
    return d
if __name__=='__main__':
    if '--cast' in sys.argv:
        for i in (0,2,4):
            for s,voice,mood,seed,t in [('a','uncle_fu',0,27,.78),('b','uncle_fu',2,53,.82)]:
                record(s+str(i),TEXT[i],voice,mood,seed,t)
    elif '--first' in sys.argv:
        for i,t in enumerate(TEXT):record('a'+str(i),t)
    elif '--takes' in sys.argv:
        for take in json.loads((WORK/'takes.json').read_text(encoding='utf8')):record(**take)
    else:
        for take in json.loads((ROOT/'src'/'reading.json').read_text(encoding='utf8')):record(**take)
