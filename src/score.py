"""Original 60-second score and location-style stereo mix, 48 kHz.
Requires numpy, scipy and ffmpeg. Field recordings and sample credits in Credits.txt.
"""
import sys,subprocess,wave,shutil
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent.parent;work=ROOT/'work'
sys.path.insert(0,str(work/'packages'))
from scipy import signal
ffmpeg=shutil.which('ffmpeg') or str(next((work/'packages'/'imageio_ffmpeg'/'binaries').glob('ffmpeg*.exe')))
rng=np.random.default_rng(1902)
rate=48000
N=rate*60
T=np.arange(N)/rate
def read(f,start=0,length=60):
    b=subprocess.check_output([ffmpeg,'-v','error','-ss',str(start),'-i',str(f),'-t',str(length),'-f','f32le','-ac','2','-ar',str(rate),'-'])
    return np.frombuffer(b,'<f').reshape(-1,2).astype('f')
def window(x):
    return .5-.5*np.cos(np.pi*np.clip(x,0,1))
def change(p):
    return np.interp(T,*zip(*p)).astype('f')[:,None]
def db(x):return 10**(x/20)
def rms(x):return float(np.sqrt((x*x).mean()))
def norm(x,d):return x*(db(d)/rms(x))
def bp(x,f1,f2):
    return signal.sosfilt(signal.butter(2,[f1,f2],fs=rate,btype='bandpass',output='sos'),x,axis=0).astype('f')
def write(name,x):
    v=(np.clip(x,-1,1)*32766).astype('<i2')
    print(name,'rms',round(20*np.log10(rms(x)),2),'peak',round(20*np.log10(np.abs(x).max()),2))
    with wave.open(str(ROOT/'audio'/name),'wb') as w:
        w.setparams((2,2,rate,N,'NONE',''));w.writeframes(v.tobytes())
(ROOT/'audio').mkdir(exist_ok=True)
fade=(window(T/1.4)*window((60-T)/2.65))[:,None].astype('f')
traffic=bp(read(work/'traffic.mp3',46),68,6920)
birds=bp(read(work/'birds.wav',58),620,10240)
# Move from the street to the trees, then under the overhang.
air=norm(traffic,-31.6)*change([(0,1.14),(6,.89),(17,.87),(24,1),(36,.75),(41,.68),(46,.48),(51,.36),(53,.77),(60,.95)])
air+=norm(birds,-42.5)*change([(0,.67),(4,.72),(7,1.13),(12,.84),(18,.31),(21,.87),(26,1.2),(33,.54),(34,.21),(38,.34),(42,.54),(45,.37),(47,.11),(52,.12),(54,.45),(60,.56)])
for i in range(3):
    leaves=rng.normal(size=(N,2)).astype('f')
    env=signal.sosfilt(signal.butter(2,.57+i*.18,fs=rate,output='sos'),rng.normal(size=N))
    rustle=norm(bp(leaves,[146,435,1940][i],[850,4820,7500][i]),[-44,-47,-52][i])
    air+=rustle*(.68+.61*np.abs(env/rms(env)))[:,None]*change([(0,.61),(9,1.),(16,.45),(30,.81),(34,1.48),(39,.59),(45,.3),(51,.20),(53,1.0),(58,1.28)])
# Off-axis bicycle bell in the distance, rapid double strike then long decay.
for s0,volume in [(22.08,.021),(22.263,.015)]:
    tt=np.arange(rate*2)/rate
    ring=sum(a*np.sin(2*np.pi*f*tt)*np.exp(-tt/tau) for f,a,tau in ((1220,.5,.35),(2448,1,.46),(2481,.55,.54),(3794,.41,.27),(4885,.15,.12)))
    air[int(s0*rate):int(s0*rate)+len(tt)]+=volume*(ring*window(tt/.004))[:,None]*np.array([1.,.48])
# Chords and answering phrases for the nine movements. MIDI pitch, time measured in beats.
bars=[
 (0.00,38,57,[(.43,69,.76),(1.82,74,.83),(3.6,76,.66)]),
 (4.04,45,61,[(.23,78,.81),(2.11,76,.6),(3.05,74,.63)]),
 (8.03,43,59,[(.30,71,.72),(2.04,69,.63),(3.08,66,.52)]),
 (12.05,42,57,[(.46,62,.71),(1.82,66,.51),(2.92,69,.54)]),
 (16.04,35,54,[(.15,71,.74),(2.49,74,.67)]),
 (20.06,43,62,[(.13,76,.67),(1.31,78,.6),(2.02,76,.49)]),
 (24.,38,57,[(.33,69,.66),(1.74,74,.83),(3.13,76,.56)]),
 (28.08,45,64,[(.31,78,.74),(1.60,81,.59),(2.72,78,.57)]),
 (32.,35,54,[(.19,76,.76),(1.12,74,.54),(2.91,69,.51)]),
 (36.04,43,59,[(.17,71,.74),(2.11,66,.62),(2.95,69,.46)]),
 (40.11,42,57,[(.12,74,.73),(1.48,76,.6),(2.11,78,.73),(3.04,81,.58)]),
 (44.02,40,59,[(.23,83,.72),(2.02,81,.57),(3.06,78,.56)]),
 (48.,43,62,[(.25,76,.74),(1.37,74,.47),(2.03,71,.67)]),
 (52.05,45,64,[(.14,69,.71),(2.02,73,.58),(3.03,76,.56)]),
 (56.,38,57,[(.32,78,.78),(1.91,76,.62)]),
 (60.,38,54,[(.21,74,.81),(1.04,69,.48)])]
samples={36+3*i:read(work/'piano'/(n+str(octave)+'.mp3'),0,10) for i,(octave,n) in enumerate((q,n) for q in range(2,6) for n in ['C','Ds','Fs','A'])}
music=np.zeros((N,2),'f')
def play(when,key,vel,hold,pan):
    idx=min(samples,key=lambda k:abs(k-key));p=samples[idx]
    delay=.85+when*.904+rng.normal(0,.026)
    start=round(rate*delay)
    dur=min(round(hold*rate),N-start)
    t=np.arange(dur)/rate;r=2**((key-idx)/12)
    v=np.stack([np.interp(t*rate*r,np.arange(len(p)),p[:,i]) for i in [0,1]],axis=1)
    v=bp(v,46,1700+3400*vel)
    v*=window(t/.009)[:,None]*window((hold-t)/min(1.79,hold*.54))[:,None]
    music[start:start+dur]+=v*vel/max(.0001,rms(v[:14000]))*np.array([1.-pan,1.+pan])
for n,(beat,low,mid,notes) in enumerate(bars):
    play(beat,low,.385,5.88,-.15)
    play(beat+.093,mid,.286,4.57,-.03)
    if n%2==0: play(beat+1.03,low+12,.222,3.63,-.075)
    for d,k,a in notes:play(beat+d,k,a,4.24,.075)
wet=np.zeros_like(music)
for i in range(2):
    t=np.arange(int(3.5*rate))/rate
    ir=rng.normal(size=len(t))*np.exp(-t*2.62)*window((t-.027)/.082)
    ir=bp(ir,112,5230)
    wet[:,i]=signal.oaconvolve(music[:,i]*.78+music[:,1-i]*.22,ir/np.linalg.norm(ir))[:N]
music=norm(music+.23*norm(wet,20*np.log10(rms(music))),-24.25)
bed=norm(air,-28.3)*fade
mix=norm((music+.82*air)*fade,-23.6)
mix=np.tanh(1.01*mix)
write('Jingshi.wav',mix)
write('Ambience.wav',bed)
