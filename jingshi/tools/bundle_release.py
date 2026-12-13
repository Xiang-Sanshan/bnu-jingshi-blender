# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline packager. The source tree never contains the .blend files. No uploads."""
from pathlib import Path
import argparse,zipfile,hashlib
repo=Path(__file__).resolve().parents[1]
names=['Jingshi','Muduo','MainHall','Outdoor','Layout','Rebuild']
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()
def add(z,p,key):
    store=p.suffix.lower() in {'.png','.jpg','.blend','.mp4'}
    z.write(p,key,compress_type=zipfile.ZIP_STORED if store else zipfile.ZIP_DEFLATED,compresslevel=None if store else 6)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--blends',type=Path,required=True)
    ap.add_argument('--inputs',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    common=['LICENSE.txt','NOTICE.txt','LICENSES/CC-BY-4.0.txt','docs/Use.zh-CN.md','docs/Use.en.md']
    log=[]
    for key in names:
        f=a.out/('BNU-'+key+'-v1.0.0.zip')
        with zipfile.ZipFile(f,'x',allowZip64=True) as z:
            prefix='REBUILD-NOTICES/' if key=='Rebuild' else ''
            for n in common:add(z,repo/n,prefix+n)
            if key in names[:4]:
                b='BNU_'+key+'.blend'
                add(z,a.blends/b,b)
                cover=('cover' if key=='Jingshi' else 'BNU_'+key)+'.jpg'
                add(z,repo/'preview'/cover,'Preview.jpg')
            if key in ['Jingshi','Layout']:
                for item in sorted((repo/'layout').iterdir()):
                    if item.suffix in ('.csv','.json','.jpg','.svg','.png'):add(z,item,'layout/'+item.name)
            if key=='Jingshi':
                for n in ['config/production.json','prompts/Initial.zh-CN.txt','prompts/Initial.en.txt','review/scene.json','review/assets.json']:
                    add(z,repo/n,n)
            if key=='Rebuild':
                for n in ['assets/sky48.hdr','assets/stone.jpg','assets/turf.jpg','assets/gravel.jpg','audio/Ambience.wav','audio/Jingshi.wav']:
                    add(z,a.inputs/n,n)
        with zipfile.ZipFile(f) as z:assert z.testzip() is None
        log.append(sha(f)+'  '+f.name)
        print(f.name,f.stat().st_size,'bytes',flush=True)
    (a.out/'SHA256SUMS.txt').write_text(chr(10).join(log)+chr(10),encoding='utf8')
if __name__=='__main__':main()
