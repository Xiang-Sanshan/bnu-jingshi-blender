"""Thumbnail strips of the actual frames for shot approval."""
import sys
from pathlib import Path
from PIL import Image,ImageDraw
folder=Path(sys.argv[1])
w=int(sys.argv[2]);h=round(w*9/16)
frames=sorted([a for a in folder.glob('*.jpg') if a.stem.isdigit()],key=lambda a:int(a.stem))
for n in range(0,len(frames),9):
    out=Image.new('RGB',(w*3,h*3+3*24),(24,26,30))
    p=ImageDraw.Draw(out)
    for k,f in enumerate(frames[n:n+9]):
        im=Image.open(f)
        x=k%3*w;y=k//3*(h+24)
        out.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        p.text((x+7,y+h+5),f.stem,fill='white')
    out.save(folder/f'strip_{n//9}.jpg',quality=93)
