"""Offline plan, shot list and time-linked camera positions. Python standard library only."""
from pathlib import Path
from html import escape
import csv,json,math
ROOT=Path(__file__).resolve().parent.parent
review=ROOT/'review'
def source(name):return json.loads((review/(name+'.json')).read_text(encoding='utf-8'))
s=source('districts')
shots=source('shots')
centres=[(-44.4,11.6),(-240,248),(-278,157),(0,283),(-95,135),(-567,710),(-427,334),(-560,356),(0,29.45),(0,131),(-11,7),(-298,365)]
names=[
 ('木铎','The Muduo'),('京师学堂','Jingshi Academy'),('四合院','The quadrangle'),('图书馆','The library'),
 ('牡丹园','Peony Garden'),('生物园','Biology Garden'),('东操场','East track'),('东西操场','The twin tracks'),
 ('金声路 · 国旗','Flag by Jinsheng Road'),('主楼','Main Building'),('京师广场','Jingshi Square'),('海淀校本部','Haidian campus')]
def xy(x,y):
    return round(x+814,2),round(855-y,2)
def rect(x,y,w,h,fill,line='',r=0):
    a,b=xy(x-w*.5,y+h*.5)
    out.append(f'<rect x="{a}" y="{b}" width="{w}" height="{h}" fill="{fill}" rx="{r}" {line}/>')
def words(x,y,text,size=13,co='#435951',rot=0,stroke='#ebebdf',wide=2):
    a,b=xy(x,y)
    out.append(f'<text transform="translate({a} {b}) rotate({rot})" fill="{co}" style="paint-order:stroke" stroke="{stroke}" stroke-width="{wide}" font-size="{size}" text-anchor="middle">{escape(text)}</text>')
def svg(lang=0):
    global out
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="2320" height="2320" viewBox="0 0 1160 1160" font-family="Microsoft YaHei, PingFang SC, Noto Sans CJK SC, Arial, sans-serif">']
    rect(-234,275,1160,1160,'#ebe9e0')
    rect(-270,372,879,895,'#dfe6da',r=6)
    rect(-518,-182,336,166,'#dedfd5',r=5)
    for j,lab in enumerate([(-127,433,364,153),(-598,698,220,66),(1,12,107,155),(-87,131,85,71),(-289,138,96,71)]):
        rect(*lab,'#c3d2bf')
    mesh=json.loads((ROOT/'src/roadmesh.json').read_text(encoding='utf8'))
    # Actual triangulation from the same road network used by Blender.
    for k,polys in mesh['surfaces'].items():
        color={'side':'#ede6d4','city':'#fdfdf8','tar':'#fffef9','new':'#fffcf6','brick':'#dbbaa5','red':'#cbab97','parking':'#d0d0c9'}.get(k,'#f5efe5')
        lines=[]
        for ps in polys:
            line=' '.join('%g,%g'%xy(*q) for q in ps)
            lines.append('M'+line+'Z')
        out.append('<path d="'+''.join(lines)+f'" fill="{color}" stroke="{color}" stroke-width=".59"/>')
    for name,x,y,w,h,n,kind,roof in s['wings']:
        col={'B':'#b9917b','U':'#93a3a1','L':'#b2b5a8','S':'#8b9993','P':'#b89a86'}.get(kind,'#aba79b')
        a,b=xy(x-w/2,y+h/2)
        out.append(f'<g><title>{escape(name)}  ·  {n}F</title>')
        rect(x-1.42,y+1.8,w,h,'#849588')
        rect(x,y,w,h,col,'stroke="#6f7970" stroke-width=".59"')
        out.append('</g>')
    for j,(name,x,y,w,h) in enumerate(s['landmarks']):
        out.append(f'<g><title>{escape(name)}</title>')
        if j in (1,2,5):rect(x,y,w,h,'#adbfaa')
        elif j==0:
            for q in [-1,1]:
                rect(q*42,137,21,84,'#607971')
                rect(q*45,277,15,40,'#607971')
            rect(0,171,84,23,'#607971')
            rect(0,244,55,46,'#697975')
            rect(0,269,90,26,'#607971')
            rect(0,291,63,12,'#607971')
            rect(0,129,108,82,'none','stroke="#748a83" stroke-width="1.7"')
        elif j in (13,15,23):
            rect(x,y,w,h,'#bb8065',r=w*.48)
            rect(x,y,w*.817,h-w*.21,'#98b59a',r=w*.404)
            rect(x,y,w*.637,h*.59,'none','stroke="#fff9eb" stroke-width="1"')
        elif j==20:
            for q in (-1,1):
                rect(x,y+q*39,76,19,'#718782');rect(x+46*q,y,19,49,'#758780')
        elif j in (16,17,18):
            rect(x,y,w,h,'#b39075')
            for a in (-1,1):rect(x+a*w*.224,y,w*.41,h*.87,'none','stroke="#fff9eb" stroke-width=".97"')
        else:
            rect(x-1.65,y+1.94,w,h,'#7c897e')
            rect(x,y,w,h,'#86938d' if j>5 else '#73877f','stroke="#55655f" stroke-width=".7"')
        out.append('</g>')
    rect(0,26,104,117,'#efe9db')
    rect(0,65,43.6,31.6,'#94b287')
    for a in [-1,1]:
        for j in range(2):rect(a*13,j*21+9,17,13,'#99b890')
    for x,y,r in [(0,0,12.4),(-44.4,11.6,3.8),(-91.2,133,3.1)]:
        a,b=xy(x,y);out.append(f'<circle cx="{a}" cy="{b}" r="{r}" stroke="#ba805b" stroke-width="1.8" fill="none"/>')
    for x,y,n,e,rot in [
        (-192,393,'京 师 路','JINGSHI RD',-90),(-525,203,'晨 曦 路','CHENXI RD',0),(-504,76,'立 身 路','LISHEN RD',0),
        (-497,534,'辅 仁 路','FUREN RD',0),(-80,353,'乐 育 路','LEYU RD',0),
        (-64,249,'木 铎 路','MUDUO RD',-90),(60,235,'金 声 路','JINSHENG RD',-90),
        (-255,-79,'学 院 南 路','XUEYUAN SOUTH RD',0),(-725,321,'杏 坛 路','XINGTAN RD',-90),
        (196,375,'新 街 口 外 大 街','XINJIEKOU OUTER ST',-90)]:
        words(x,y,e if lang else n,10 if lang else 11,'#67726c',rot,'#fcfbf6',3)
    for x,y,n,e in [(-564,711,'生物园','Biology Garden'),(-439,676,'北部生活区','North campus'),
        (-77,725,'丽泽公寓','Lize residences'),(-301,376,'科技楼','Science'),(-98,315,'电子楼','Electronics'),
        (-557,366,'西操场','West'),(-428,366,'东操场','East'),(-418,133,'体育馆','Gymnasium'),
        (-276,135,'四合院','Quadrangle'),(-242,264,'京师学堂','Academy'),
        (-101,132,'牡丹园','Peonies'),(0,268,'图书馆','Library'),(0,144,'主楼','Main Building'),
        (4,46,'京师广场','Jingshi Sq.'),(-107,-13,'英东楼','Yingdong'),(107,-8,'京师大厦','Jingshi Hotel'),
        (-548,-187,'南院科技园','Science Park'),(-337,-164,'京师科技大厦','Science Plaza')]:
        words(x,y,e if lang else n,12.25 if lang else 14,'#203c34',0,'#f7f3e7',3.8)
    words(0,-21,'Muduo' if lang else '木铎',11,'#8e4724',0,'#f7f3e7',3.3)
    out+=['<path d="M767,845l42,24" stroke="#8e4724" fill="none" stroke-width="1.31"/>',
          '<path d="M1092,74l10,-37 10,37 -10,-6z" fill="#363f36"/><text x="1102" y="96" fill="#363f36" font-size="16" text-anchor="middle">N</text>',
          '<path d="M986 1107v8h100v-8 M1036 1115v-8" fill="none" stroke="#274238" stroke-width="2"/>',
          '<text x="1036" y="1097" text-anchor="middle" fill="#274238" font-size="15">100 m</text>']
    out+=['<text x="42" y="1104" font-size="22" fill="#223e34">'+('BNU  /  Haidian campus' if lang else '北京师范大学  /  海淀校本部')+'</text>',
          '<text x="42" y="1132" font-size="13" fill="#58675e">'+('Model layout · Estimated footprints · For production use only' if lang else '三维场景总平面  ·  地块和建筑轮廓为估计值  ·  仅供创作参考')+'</text>','</svg>']
    return ''.join(out)
def make():
    for v,name in enumerate(('zh-Hans','en')):
        (review/('Site.'+name+'.svg')).write_text(svg(v),encoding='utf8')
    with (review/'cameras.csv').open(encoding='utf-8-sig') as f:
        info=list(csv.DictReader(f))
    poses=[];directions=[]
    for r in info:
        w,x,y,z=[float(r['q'+a]) for a in 'wxyz']
        dx,dy=-2*(x*z+w*y),-2*(y*z-w*x)
        reach=float(r['focus_m'])
        directions.append([round(dx*reach,2),round(-dy*reach,2)])
        X,Y=xy(float(r['x']),float(r['y']))
        poses.append([X,Y,round(float(r['z']),3),round(math.degrees(math.atan2(dx,dy)),2),round(float(r['focus_m']),4)])
    assert len(poses)==1440
    shotdata=[dict(number=i+1,label=list(n),target=xy(*c),start=s['first']-1,end=s['last'],lens=s['lens'],aperture=s['aperture']) for i,(s,n,c) in enumerate(zip(shots,names,centres))]
    from titles import EN
    payload=dict(poses=poses,vectors=directions,eng=[a.replace('\n',' ') for a in EN],shots=shotdata,words=source('spotting'))
    tpl=ROOT/'src'/'review.html'
    if tpl.exists():(ROOT/'Index.html').write_text(tpl.read_text(encoding='utf8').replace('__SHOT_DATA__',json.dumps(payload,ensure_ascii=False,separators=(',',':'))),encoding='utf8')
    print('MAP',len(s['roads']),'corridors,',len(poses),'camera samples')
if __name__=='__main__':make()
