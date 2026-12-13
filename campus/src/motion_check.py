"""Check stored cloth grids, without their rolled hems. Log a shared wind cue."""
from pathlib import Path
import numpy as np
import csv,json,hashlib
from wind import gust,direction,oscillator
P=Path(__file__).resolve().parents[1]
A=P/'assets/flag_motion.npz'
D=P/'review'
def measure(grid):
    q=np.cumsum(grid,axis=2,dtype=np.int16)
    n,h,w,_=q.shape
    length=2.88/(w-1)
    hist=np.zeros((2,10001),np.int64)
    worst=[0.,0.]
    for i in range(0,n,24):
        pts=q[i:i+24].astype('f')*.0001
        for k,axis in enumerate((2,1)):
            change=np.diff(pts,axis=axis)
            strain=100.*np.abs(np.linalg.norm(change,axis=3)/length-1.)
            hist[k]+=np.bincount(np.rint(strain.ravel()*100).astype('i'),minlength=10001)
            worst[k]=max(worst[k],float(strain.max()))
    table={}
    for k,title in enumerate(('warp','weft')):
        c=np.cumsum(hist[k])
        lo,mid,hi=np.searchsorted(c,c[-1]*np.array([.50,.95,.99])).tolist()
        table[title]=dict(p50=lo/100.,p95=mid/100.,p99=hi/100.,maximum=round(worst[k],4))
        assert hi<300
    pole=q[:,:,0].astype('i')
    drift=float(np.max(np.linalg.norm(pole-pole[:1],axis=-1))*.0001)
    tip=q[:,:,-1].astype('f')*.0001
    delta=np.linalg.norm(np.diff(tip,axis=0),axis=-1).mean(axis=1)
    assert drift<.0002 and float(delta.min())>0
    return dict(grid=[w,h],poses=n,edge_strain_absolute_percent=table,hoist_drift_m=drift,
                mean_free_edge_change_m_per_stored_pose=round(float(delta.mean()),6)),tip.mean(axis=1)
def main():
    D.mkdir(exist_ok=True)
    info=dict(condition='96 Hz driven PBD. Measured at stored samples in unscaled local coordinates after quantization to 0.1 mm.',
              cache_sha256=hashlib.sha256(A.read_bytes()).hexdigest())
    with np.load(A,allow_pickle=False) as f:
        for key,fps in [('main',24),('sports',12)]:
            result,free=measure(f[key])
            info[key]=dict(rate=fps,**result)
            if key=='main':tips=free[3:1443]
    (D/'fabric.json').write_text(json.dumps(info,indent=2),encoding='utf8')
    x,y=50,30
    phase=np.cos(x*.39-y*.33)
    response=oscillator(x,y,10,.49+.089*phase,.38+.07*phase)
    with (D/'wind.csv').open('w',encoding='utf8',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['frame','time_s','flag_gust_relative','flag_azimuth_rad','flag_mean_tip_east_m',
                    'flag_mean_tip_north_m','flag_mean_tip_up_local_m','tree_50_30_gust_relative',
                    'tree_50_30_broadleaf_oscillator_before_interpolation_rad'])
        for i,v in enumerate(tips):
            t=i/24
            values=[t,gust(t-.07,0.,29.45,16.),direction(t-.12,0.,29.45),*v,
                    gust(t,x,y,10.),response[i+3]*.021]
            writer.writerow([i+1]+[round(float(u),7) for u in values])
    print(info)
if __name__=='__main__':main()
