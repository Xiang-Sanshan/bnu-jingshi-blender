"""Spot, de-ess and space the reading. Keep lettering different from phonetic TTS substitutions."""
from mixer import *
from script import LINES
def render():
    bus=stereo();cues=[]
    takes=(WORK/'lines') if '--retake' in sys.argv else (ROOT/'assets'/'voice')
    # Performer's breaths between phrases have been spaced to the running time, rather than a metronome.
    breaks={0:(1.61,.22),2:(1.1,.23),4:(1.04,.43),9:(.852,.274),11:(.78,.287),10:(1.25,.645)}
    spec=[(-.53,0),(-.18,-.5),(-.48,-.2),(-.55,.1),(-.11,-1.46),(-.23,-1.11),
          (-.42,-.43),(-.4,-.3),(-.61,-.12),(-.44,-.11),(-.77,.18),(-.68,.46)]
    for i,(t,d,txt,_) in enumerate(LINES):
        x=decode(takes/('line%02d.wav'%i))
        if i in (4,5):x=eq(x,9973)+.087*eq(x,678)
        if i==9:
            x=x*shape([(0,.97),(.94,1.0),(1.13,1.29),(1.311,1.42),(1.553,.946),(1.976,.81),(2.4,.755)],len(x))
        end={10:2.435,11:2.622}.get(i,len(x)/sr-.072)
        x=taper(x[:F(end)],.008,.111 if i==10 else .091)
        if i in breaks:
            u,v=breaks[i];a=F(u)
            x=np.concatenate([taper(x[:a],.004,.031),np.zeros(F(v)),taper(x[a:],.029,.021)])
        x=trans(x,2**(spec[i][0]/12))
        # A short, natural proximity lift and controlled sibilants.
        x=eq(x,74,'high')
        x=x+.255*eq(x,[124,321],'bandpass')-.116*eq(x,[3200,9400],'bandpass')+.09*eq(x,[1310,2530],'bandpass')
        hi=eq(x,5550,'high');de=np.sqrt(np.maximum(0,ndimage.uniform_filter1d(hi*hi,1061)))
        x=x-hi*np.clip((de-.025)*7,0,.55)
        y=unit(x)
        env=np.sqrt(np.maximum(ndimage.uniform_filter1d(y*y,5307),1.e-12))
        y=y/np.maximum(.46,env)**.41
        y=unit(y,.93)
        put(bus,t,y,-16.9+spec[i][1])
        print('%02d %.3f - %.3f'%(i,t,t+len(y)/sr))
        cues.append([t-.095,t+len(y)/sr+.2,txt])
    bus=bus+.112*space(bus,.69,.021,5350)
    bus=protect(bus,.863)
    save('Narration',bus)
    (ROOT/'review'/'spotting.json').write_text(json.dumps(cues,indent=1,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':render()
