"""The two maps. One continuous 24 kHz reading, 48 kHz stereo dub.
Timing decisions are in the source clock. Only move a whole sentence group,
or remove a measured gap between thoughts. No insertions between words.
"""
from mixer import *

def pace(x,tempo):
    # Gentle varispeed, then waveform similarity overlap-add, with
    # head and tail handles for the analysis window.
    x=trans(x,.978)
    y=np.pad(x,(F(.19),F(.26)))
    out=subprocess.check_output([ff,'-v','error','-f','f32le','-ar','48000','-ac','1','-i','-',
        '-af',f'atempo={tempo}','-f','f32le','-'],input=y.astype('<f4').tobytes())
    return np.frombuffer(out,'<f4')[F(.19/tempo):F((.19+len(x)/sr+.08)/tempo)]

def render():
    x=decode(ROOT/'assets'/'voice'/'read.wav')
    bus=stereo()
    cues=[]
    def cue(t,a,b,tempo,gain,pairs):
        raw=x[F(a):F(b)]
        v=pace(taper(raw,.010,.056),tempo)
        v=eq(v,72,'high')
        v=v+.18*eq(v,[153,342],'bandpass')-.102*eq(v,[3260,8830],'bandpass')+.075*eq(v,[1125,2570],'bandpass')
        hi=eq(v,5330,'high')
        sib=np.sqrt(np.maximum(0,ndimage.uniform_filter1d(hi*hi,1005)))
        v-=hi*np.clip((sib-.032)*6.2,0,.51)
        v=unit(v)
        env=np.sqrt(np.maximum(ndimage.uniform_filter1d(v*v,4227),1.e-12))
        v=unit(v/np.maximum(.52,env)**.33,.93)
        put(bus,t,v,-16.96+gain)
        for start,end,zh in pairs:
            cues.append([round(t+(start-a)/(.978*tempo)-.06,3),
                         round(t+(end-a)/(.978*tempo)+.132,3),zh])
        print('VOICE',round(t,2),round(t+len(v)/sr,2))

    # The comma after 他们 contained a 610 ms gap with a prominent inhale.
    # Crossfade in the breath, away from the consonants. Keep the small rise
    # of air before the verb, and the long release of the very last vowel.
    assert abs(len(x)/sr-25.44)<.01
    x=x*db(shape([(0,0),(5.62,0),(5.74,-8.9),(6.24,-8.9),(6.35,0),
                 (22.867,0),(22.978,-9.6),(23.372,-9.6),(23.448,0),
                 (24.945,0),(25.08,2.32),(25.39,2.32)],len(x)))
    u=F(23.014);v=F(23.356);w=F(.043)
    r=np.linspace(0,pi/2,w,dtype='f')
    x=np.r_[x[:u],x[u:u+w]*np.cos(r)+x[v:v+w]*np.sin(r),x[v+w:]]
    cue(3.12,0,5.51,.890,-.08,[(.04,1.37,'一九零二年的冬天，'),
             (1.94,5.16,'京师大学堂师范馆在北京景山东街开学了。')])
    cue(11.34,5.58,12.55,.933,-.28,[(6.37,8.81,'师大的校门，曾经开在和平门外。'),
             (9.60,12.24,'上世纪五十年代，又开到了北太平庄。')])
    cue(23.89,13.70,17.42,.912,-.31,[(13.93,16.9,'要找这几座校门，一张北京地图就够了。')])
    cue(37.82,17.78,21.86,.821,.02,[(18.02,20.05,'可一代代从这里走出去的老师，'),
             (20.29,21.42,'后来都在哪儿教书呢？')])
    cue(49.54,21.91,len(x)/sr,.813,.045,[(22.12,24.978,'要找他们，就得慢慢铺开一幅中国地图。')])
    bus=bus+.094*space(bus,.676,.017,4800)
    save('Narration',protect(bus,.854))
    (ROOT/'review'/'spotting.json').write_text(json.dumps(cues,indent=1,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':render()
