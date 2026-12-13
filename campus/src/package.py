"""Build and read back a release archive from a fixed set of project files.
The working directory, personal settings and reference photographs are out of scope.
"""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED,ZIP_STORED
import hashlib,json,sys
ROOT=Path(__file__).resolve().parent.parent
files=set()
def add(path):
    p=ROOT/path
    assert p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(ROOT)
    assert p.stat().st_size>0 and p.relative_to(ROOT).parts[0].casefold()!='work'
    files.add(relative_name(p))
def relative_name(p):
    return p.relative_to(ROOT).as_posix()
def directory(folder,suffixes):
    for f in (ROOT/folder).rglob('*'):
        if f.is_file() and f.suffix.lower() in suffixes and not f.name.startswith('.'):
            add(relative_name(f))
def digest(f):
    with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def register():
    for a in ['BNU_Campus.blend','BNU_Campus_4K.mp4','BNU_Campus_Clean_4K.mp4','BNU_Preview_1080p.mp4',
              'Credits.txt','ReadMe.txt','Rebuild.txt','Iterations.txt','Index.html','Review.html']:
        add(a)
    directory('src',{'.html','.txt','.py','.json','.cpp'})
    directory('assets',{'.wav','.ogg','.aif','.aiff','.flac','.mp3','.jpg','.hdr','.npz'})
    directory('audio',{'.wav'})
    directory('captions',{'.ass','.srt'})
    for d in ['LICENSES','prompts']:directory(d,{'.txt'})
    for f in ['Acceptance.txt','FirstMotion.mp4','TwelveShots.mp4','Opening_02_cn.mp4','Garden_4K.mp4','FirstHalf_1080p.mp4','Campus_30s.mp4','Site.en.svg','Site.zh-Hans.svg',
              'Plan_Campus.jpg','Plan_Jingshi.jpg','cameras.csv','wind.csv','fabric.json','roads.json',
              'districts.json','shots.json','steps.json','spotting.json','scene.json',
              'editions.json','clean.json','video.json','preview.json','Iterations/manifest.json']:
        add('review/'+f)
    for path in sorted((ROOT/'review').glob('Profiles*')):
        if path.is_dir():directory('review/'+path.name,{'.jpg','.json','.csv'})
    for d in ['Film','Street']:
        for k in range(1,13):add('review/%s/%02d.jpg'%(d,k))
    for d in ['NativeCheck','Iterations','Rolls','Range46','Range48','Range49','Range50','Range51']:directory('review/'+d,{'.mp4','.json','.jpg'})
    for name in [f'{k:02d}.jpg' for k in range(1,17)]+['Muduo.csv','profiles.json','angles.json']:
        assert 'review/Profiles51/'+name in files,name
    for item in json.loads((ROOT/'src/orchestra.json').read_text(encoding='utf8')):
        name='assets/instruments/'+item['name']
        assert name in files and digest(ROOT/name)==item['sha256'],name
    for clip in json.loads((ROOT/'review/Iterations/manifest.json').read_text(encoding='utf8')):
        for movie in clip['clips']:
            assert movie['url'] in files and digest(ROOT/movie['url'])==movie['sha256']
    for parent in ['audio','assets','LICENSES','prompts','captions','src']:
        for p in (ROOT/parent).rglob('*'):
            if p.is_file() and p.suffix!='.pyc':assert relative_name(p) in files,relative_name(p)
    for key in ['video','clean','preview']:
        meta=json.loads((ROOT/f'review/{key}.json').read_text(encoding='utf8'))
        assert meta['decoded_frames']==1440 and meta['expected']==meta['largest_11_transitions']
        assert meta['bytes']==(ROOT/meta['file']).stat().st_size
    editions=json.loads((ROOT/'review'/'editions.json').read_text(encoding='utf8'))
    for name in ['BNU_Campus_4K.mp4','BNU_Campus_Clean_4K.mp4','BNU_Preview_1080p.mp4']:
        assert editions[name]['sha256']==digest(ROOT/name)
    assert len(editions['comparison'])==12
    assert len([f for f in files if f.startswith('review/Rolls/')])==24
def main():
    register()
    hashfile=ROOT/'SHA256SUMS.txt'
    hashes={name:digest(ROOT/name) for name in sorted(files)}
    hashfile.write_text(''.join(f'{h}  {name}\n' for name,h in hashes.items()),encoding='utf8',newline='\n')
    hashes[hashfile.name]=digest(hashfile)
    print('Files',len(hashes),'bytes',sum((ROOT/file).stat().st_size for file in hashes),flush=True)
    if '--manifest-only' in sys.argv:return
    target=ROOT/'BNU_Campus_Package.zip'
    work=ROOT/'work'
    work.mkdir(exist_ok=True)
    dest=work/'BNU_Campus_Package.unverified.zip'
    with ZipFile(dest,'w',compression=ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
        for file in sorted(hashes):
            mode=ZIP_STORED if Path(file).suffix in {'.blend','.mp4','.npz','.jpg','.hdr','.flac','.ogg','.mp3'} else ZIP_DEFLATED
            z.write(ROOT/file,'BNU_Campus/'+file,compress_type=mode)
    with ZipFile(dest) as z:
        assert set(z.namelist())=={'BNU_Campus/'+p for p in hashes}
        for file,expected in hashes.items():
            h=hashlib.sha256()
            with z.open('BNU_Campus/'+file,'r') as s:
                while block:=s.read(1024*1024):h.update(block)
            assert h.hexdigest()==expected,file
    dest.replace(target)
    sha=digest(target)
    (ROOT/'BNU_Campus_Package.sha256').write_text(sha+'  '+target.name+'\n',encoding='ascii')
    print('VERIFIED',target.name,target.stat().st_size,sha)
if __name__=='__main__':main()
