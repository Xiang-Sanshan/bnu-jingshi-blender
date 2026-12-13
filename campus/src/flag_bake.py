"""Optional CPU rebake: python -B src/flag_bake.py [compiled_solver]

Needs Python, NumPy and a C++17 compiler on PATH. With a supplied executable
the compiler is skipped. The supplied .npz is sufficient for build.py, and
the packed .blend has no runtime dependency on this script or the .npz.
"""
import os,sys,tempfile,subprocess,shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from wind import gust,direction
ROOT=Path(__file__).resolve().parents[1]

def compile_solver(exe):
    compiler=Path(shutil.which('g++') or 'g++')
    args=[str(compiler),'-O3','-ffast-math','-std=c++17']
    cwd=None
    if os.name=='nt':
        args+=['-static']
        # WinLibs ld may not resolve an absolute non-ASCII toolchain path.
        # Search its own runtime libraries relative to the bin directory.
        if not str(compiler).isascii():
            cwd=compiler.parent
            sub=next((cwd.parent/'lib/gcc').glob('*/*/crtbegin.o'))
            target,version=sub.parts[-3:-1]
            args+=['-no-canonical-prefixes','-B',f'../lib/gcc/{target}/{version}/',
                   '-B',f'../{target}/lib/','-L','../lib/']
    args+=[str(ROOT/'src'/'flag_dynamics.cpp'),'-o',str(exe)]
    env={**os.environ,'TEMP':str(exe.parent),'TMP':str(exe.parent)}
    subprocess.run(args,cwd=cwd,env=env,check=True)

def bake(exe,tmp,w,h,x,y,scale,first=-2,last=1443):
    skip=96
    frames=(last-first)*4+1+skip
    t=(np.arange(frames)-skip)/96.+(first-1)/24.
    wind=np.array([(gust(u-.07,x,y,16.*scale),direction(u-.12,x,y)) for u in t],'f')
    inlet=tmp/('air%d.f32'%w);out=tmp/('out%d.f32'%w)
    wind.tofile(inlet)
    subprocess.run([str(exe),str(w),str(h),str(frames),str(skip),
                    str(.87+.014*x),str(scale),inlet.name,out.name],cwd=tmp,check=True)
    p=np.fromfile(out,'f').reshape((last-first+1,h,w,3))
    assert np.isfinite(p).all() and np.max(abs(p))<3.27
    step=2.88/(w-1)
    for axis in [1,2]:
        err=np.abs(np.linalg.norm(np.diff(p,axis=axis),axis=3)/step-1)
        print('grid',w,'axis',axis,'stretch p50 / p95 / p99 / worst (%)',
              np.round(np.percentile(err,[50,95,99,100])*100,3),flush=True)
    p=p[::1 if scale==1 else 2]
    return np.rint(p*10000).astype(np.int16)

def main():
    (ROOT/'work').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=ROOT/'work') as t:
        tmp=Path(t)
        if len(sys.argv)>1:
            exe=Path(sys.argv[1]).resolve()
        else:
            exe=tmp/('cloth.exe' if os.name=='nt' else 'cloth')
            compile_solver(exe)
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures=[pool.submit(bake,exe,tmp,*args)
                     for args in [(103,69,0.,29.45,1.),(49,33,-428.,270.9,.752)]]
            pairs=[f.result() for f in futures]
        # Spatial delta coding improves compression without accumulating error.
        np.savez_compressed(tmp/'cache.npz',**{key:np.diff(v,axis=2,prepend=np.int16(0))
                           for key,v in zip(('main','sports'),pairs)})
        (tmp/'cache.npz').replace(ROOT/'assets'/'flag_motion.npz')

if __name__=='__main__':main()
