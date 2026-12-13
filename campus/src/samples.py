"""Retrieve selected CC0 single notes from the pinned sources. No executable payload."""
import json,hashlib,subprocess,concurrent.futures,sys
from pathlib import Path
from urllib.parse import urlparse
p=Path(__file__).resolve().parent
A=p.parent/'assets'/'instruments'
A.mkdir(exist_ok=True)
manifest=json.loads((p/'orchestra.json').read_text(encoding='utf8'))
def grab(row):
    url=row['source'];name=row['name']
    assert name==Path(name).name and urlparse(url).hostname in ('cdn.freesound.org','raw.githubusercontent.com') and url.startswith('https://')
    out=A/name
    def valid():
        return out.exists() and hashlib.sha256(out.read_bytes()).hexdigest()==row['sha256']
    if valid():return True
    result=subprocess.run(['curl.exe' if sys.platform=='win32' else 'curl','-LfsS','--retry','1','--max-time','53',url,'-o',str(out)],capture_output=True)
    if not valid():
        print('Unavailable',name,result.stderr[:110],flush=True)
        return False
    return True
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        print('verified',sum(ex.map(grab,manifest)),'/',len(manifest),flush=True)
