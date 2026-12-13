# SPDX-License-Identifier: GPL-3.0-or-later
"""Build bilingual SVG sheets with embedded Blender overhead renders and optional PNG output."""
from pathlib import Path
import csv,sys,base64
from xml.sax.saxutils import escape
here=Path(__file__).resolve().parents[1]/'layout'
def rows(name):
    with (here/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
anchors=rows('anchors.csv')
paths=rows('cameras.csv')
img=base64.b64encode((here/'Campus.jpg').read_bytes()).decode('ascii')
def xy(row):return 764+float(row['x'])*4,1062-float(row['y'])*4
ink='#18332f'; paper='#f6f4ed';accent='#b95532';pale='#d1d8cc';white='#ffffff'
for lang in ['zh-CN','en']:
    cn=lang=='zh-CN'
    def l(a,b):return a if cn else b
    parts=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1980" height="1410" viewBox="0 0 1980 1410">']
    add=parts.append
    def rect(x,y,w,h,fill):add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>')
    def label(x,y,word,size,color=ink,weight=400,anchor='start',mono=False):
        font='Consolas, monospace' if mono else 'Microsoft YaHei, Noto Sans CJK SC, Arial, sans-serif'
        add(f'<text x="{x}" y="{y}" font-family="{font}" font-weight="{weight}" text-anchor="{anchor}" font-size="{size}" fill="{color}">{escape(word)}</text>')
    def disc(x,y,n,focus,border=white):
        color=accent if focus else ink
        add(f'<circle cx="{x}" cy="{y}" r="16.7" fill="{color}" stroke="{border}" stroke-width="2.3"/>')
        label(x,y+6.7,n,19,white,700,'middle',True)
    rect(0,0,1980,1410,paper)
    label(44,49,'BNU    /    JINGSHI SQUARE       +       BLENDER    5.3',18,accent,700,mono=True)
    label(44,111,l('木铎金声     京师广场场景总平面','Muduo    /    Jingshi Square site plan'),45,ink,700)
    label(1930,53,l('北京师范大学  ·  海淀校园','BEIJING NORMAL UNIVERSITY   /   HAIDIAN'),19,ink,500,'end')
    label(1930,104,l('模型正交投影   ·   第 1 帧   ·   单位为米','Orthographic projection    /    Frame 1    /    Metres'),21,ink,400,'end')
    add(f'<image x="44" y="142" width="1440" height="1200" xlink:href="data:image/jpeg;base64,{img}"/>')
    for idx in range(1,10):
        pts=[xy(p) for p in paths if int(p['shot'])==idx]
        line=' '.join('%.2f,%.2f'%p for p in pts[::3]+[pts[-1]])
        for color,w in [(ink,5.7),('#ffcf73',3.2)]:add(f'<polyline points="{line}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>')
        x,y=pts[0];add(f'<circle cx="{x}" cy="{y}" r="4.3" fill="#ffcf73" stroke="{ink}" stroke-width="1.3"/>')
    label(1522,177,l('定位点','Landmarks'),28,ink,700)
    label(1918,176,'X       Y',20,ink,600,'end',True)
    for i,a in enumerate(anchors):
        x,y=xy(a);u=233+i*56
        disc(round(x,2),round(y,2),a['id'],i<6)
        disc(1538,u-5,a['id'],i<6,paper)
        label(1570,u+2,a['zh_CN'] if cn else a['en'],21,ink,500)
        for name,r in [('x',1835),('y',1922)]: label(r,u+2,('%g'%float(a[name])).replace('-','−'),19,ink,400,'end',True)
        rect(1522,u+21,404,1,pale)
    label(1522,1057,l('镜头与方向','Tracks and orientation'),23,ink,700)
    rect(1522,1099,69,6,ink);rect(1522,1100.5,69,3,'#ffcf73')
    label(1608,1109,l('九段轨迹，圆点为起点','9 tracks, dots mark starts'),19)
    label(1522,1164,l('X 向东，Y 向北，Z 向上。','X east, Y north, Z up.'),20)
    label(1522,1204,l('原点在广场地雕圆心。','Origin at the circular inlay.'),20)
    label(1522,1244,l('编号位置见 anchors.csv。','Coordinates in anchors.csv.'),20)
    label(1522,1303,l('明细见 objects.csv 与 cameras.csv。','See objects.csv and cameras.csv.'),18,accent,500)
    rect(67,1254,265,65,ink)
    rect(86,1274,200,6,white)
    for q in (0,100,200):rect(86+q,1269,2,14,white)
    for q,t in [(0,'0'),(100,'25'),(200,'50 m')]:label(86+q,1306,t,17,white,400,'middle',True)
    add(f'<circle cx="1434" cy="198" r="33" fill="{ink}"/><path d="M1434,180 L1444,202 L1434,197 L1424,202Z" fill="white"/>')
    label(1434,219,'N',16,white,700,'middle',True)
    label(44,1384,l('独立外景重建。主体按校园图与照片推估，周边楼群按视距简化。仅示模型布局，不作测绘或导航使用。','Independent reconstruction from campus maps and photographs. Background buildings are simplified. For scene layout only, not surveying or navigation.'),18)
    label(1930,1384,'360 × 300 m    /    01',18,accent,600,'end',True)
    add('</svg>')
    svg=''.join(parts)
    (here/('Plan.'+lang+'.svg')).write_text(svg,encoding='utf8')
    if '--png' in sys.argv:
        import resvg_py
        (here/('Plan.'+lang+'.png')).write_bytes(resvg_py.svg_to_bytes(svg_string=svg,zoom=1.25))
