"""Offline multitrack recorder. Stereo 48 kHz, floating point. No plugin dependency."""
from pathlib import Path
import numpy as np
from math import pi,tau,sqrt,cos,sin
import sys, json, shutil, subprocess, wave, functools
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'work';OUT=ROOT/'audio';OUT.mkdir(exist_ok=True)
sys.path.insert(0,str(WORK/'pydeps'))
from scipy import signal,ndimage
ff=shutil.which('ffmpeg') or str(next((WORK/'pydeps'/'imageio_ffmpeg'/'binaries').glob('ffmpeg*.exe')))
sr=48000
F=lambda t:round(t*sr)
N=60*sr
def db(v):return 10**(np.asarray(v)/20.)
def stereo():return np.zeros((N,2),np.float32)
def clock(t):return np.arange(F(t))/sr
def decode(path,channels=1):
    return np.frombuffer(subprocess.check_output([ff,'-v','error','-i',str(path),'-ac',str(channels),'-ar','48000','-f','f32le','-']),'<f4').reshape(-1,channels).squeeze()
def eq(x,freq,kind='low',n=2):
    return signal.sosfilt(signal.butter(n,freq,btype=kind,fs=sr,output='sos'),x,axis=0).astype('f')
def rms(x):return np.sqrt(np.mean(x*x))
def unit(x,quant=.96):
    y=x[:(len(x)//960)*960].reshape(-1,960)
    return x/(np.quantile(np.sqrt(np.mean(y*y,axis=1)),quant)+1e-7)
def taper(x,at=.013,rel=.11):
    y=x.copy()
    for z,d in ((y,at),(y[::-1],rel)):
        n=min(len(z),F(d))
        if n>1:z[:n]*=(np.sin(np.linspace(0,pi*.5,n))**2).reshape((n,)+(1,)*(x.ndim-1))
    return y
def put(bus,t,x,level=0,pan=0):
    i=F(t)
    if i>=len(bus):return
    if i<0:x=x[-i:];i=0
    x=x[:len(bus)-i]
    pos=(pan+1)*pi*.25
    if x.ndim==1:x=x[:,None]
    bus[i:i+len(x),:]+=x*db(level)*np.array([cos(pos)*sqrt(2),sin(pos)*sqrt(2)],'f')
def space(x,rt=1.7,predelay=.028,f=6200):
    R=np.random.default_rng(2963)
    t=clock(rt+predelay)
    ans=[]
    for ch in [0,1]:
        imp=eq(R.normal(size=len(t)),f)
        env=np.exp(-6.93*(t-predelay)/rt)*np.clip((t-predelay)/.047,0,1)
        u=env*imp
        u=u/np.sqrt(np.sum(u*u))
        for j,m in enumerate([.34,.21,.18,.12]):
            u[F(predelay+.007+j*.014+R.uniform(0,.007))]+=m
        y=signal.oaconvolve(.72*x[:,ch]+.28*x[:,1-ch],u.astype('f'),mode='full')[:len(x)]
        ans.append(y)
    return eq(np.stack(ans,axis=1),114,'high')
def save(name,bus):
    print(name,'peak',round(20*np.log10(np.max(abs(bus))+1e-8),2),'rms',round(20*np.log10(rms(bus)+1e-8),2),flush=True)
    with wave.open(str(OUT/(name+'.wav')),'wb') as w:
        w.setparams((bus.shape[1] if bus.ndim>1 else 1,2,sr,len(bus),'NONE',''))
        w.writeframes((np.clip(bus,-1,1)*32766).astype('<i2').tobytes())
def shape(points,n=N):
    a,v=zip(*points)
    return np.interp(np.arange(n),np.array(a)*sr,v).astype('f')
def protect(bus,ceiling=.847):
    a=np.max(abs(bus),axis=1)
    scale=ndimage.maximum_filter1d(a,3301)
    z=np.minimum(1.,ceiling/(scale+1e-6))
    return bus*ndimage.uniform_filter1d(z,1151)[:,None]
def trans(x,rate):
    ix=np.arange(0,len(x)-1,rate)
    return np.interp(ix,np.arange(len(x)),x).astype('f')
