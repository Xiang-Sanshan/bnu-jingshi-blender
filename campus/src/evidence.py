"""Index the separate, dated stages of a review. No rendering or retiming of the film.
Run before removing the working directory. Runs against the archive alone as well.
"""
import json,shutil,re,hashlib
from pathlib import Path
from camera_map import names,shots
from PIL import Image, ImageDraw, ImageFont
root=Path(__file__).resolve().parents[1]
review=root/'review'
out=review/'Iterations'
out.mkdir(exist_ok=True)
# Preserve the original H.264 bitstreams that were available to the reviewers.
for src in (root/'work/screen').glob('R[0-9][0-9]/[0-9][0-9].mp4'):
    dest=out/src.parent.name/src.name
    dest.parent.mkdir(exist_ok=True)
    if dest.exists():
        if dest.read_bytes()!=src.read_bytes():raise ValueError('A test reel with this ID is already archived. Use a new ID.')
    else:
        shutil.copyfile(src,dest)
# Contact prints are a separate, lower-resolution index of the actual pre-production views.
def contact(n):
    d=review/n
    files=sorted(d.glob('*.jpg'),key=lambda f:int(f.stem))
    if not files:return
    cols=3 if len(files)<=36 else 6
    if len(files)==8:cols=2
    if n in ("Detail","Extra","Lens","Eye"):cols=4
    w=2592//cols;h=9*w//16;gap=9
    sheet=Image.new('RGB',((w+gap)*cols+gap,((len(files)+cols-1)//cols)*(h+gap+33)+gap+55),'#142422')
    txt=ImageDraw.Draw(sheet)
    label=ImageFont.load_default(size=19)
    txt.text((gap+5,17),'BNU   /   '+n+'     ·     '+str(len(files))+'   CAMERA TESTS',font=ImageFont.load_default(size=25),fill='#e9d1a3')
    for j,f in enumerate(files):
        x=gap+(w+gap)*(j%cols);y=gap+55+(h+gap+33)*(j//cols)
        with Image.open(f) as img:
            img.thumbnail((w,h),Image.Resampling.LANCZOS)
            sheet.paste(img,(x+(w-img.width)//2,y+(h-img.height)//2))
        txt.text((x+6,y+h+5),f.stem,font=label,fill='#f1eee7')
    sheet.save(out/(n+'.jpg'),quality=92,subsampling=0)
for n in ['R01','R02','R03','R03full','R04','R05full','View','Courtyard','Detail','Extra','Lens','Eye','Edgesfull','Angles47']:contact(n)
notes=[
    ['看“师大”的笔画从弧面落进紫铜板的过程，对比早期直壁、雨痕与晚期起伏的铎乳和回纹。','Follow the rolled shoulders of the seal back into the copper. Compare the earlier straight walls and streaks with the later bosses and shaped frets.'],
    ['中途重新写了四个字。注意铜字的侧刃、笔锋、匾后退距以及檐下的如意托。','Later passes redraw all four characters. Look for the thin copper returns, brush tips, clearance behind the plaque and cloud-shaped brackets.'],
    ['从早期的行人看到后来的院门。观察玻璃上的树影怎样掠过书架，阳光如何落到旧台阶上。','Follow the shift from passers-by to the doorway. Watch the reflection of trees slide over the bookshelf and sunlight fall across the worn steps.'],
    ['比较原先的实底和镂空校徽。观察墙缝能否从双环中透出，并留意图书馆三字的转折和侧影。','Check the wall joints through the open rings and the relief around each metal letter. Compare the earlier solid background.'],
    ['看水柱透出的背景、水线的色差、花床的疏密，以及两侧树干的分枝和涂白。','Watch for the background through the jets, mineral stains, variations in planting, and the two branching trunks.'],
    ['豆苗的子叶、叶脉和水珠起初尺寸失真。注意叶片受风后水滴与叶尖的相对运动。','The early seed leaves, veins and droplets were out of scale. Compare the movement of each drop to its leaf tip.'],
    ['跟随前后两人的脚步、手臂和长影，检查脚掌着地与影子的关系。','Follow the runners’ feet, arms and long shadows. Check the shadows at each footfall.'],
    ['两块场地和中间看台是同一场景。检查跑道磨损、围网和远处空气的层次。','Both tracks and the shared stands occupy one scene. Compare worn lanes, fences and the softening of distance.'],
    ['第一版的旗面有规律波纹。新版沿旗杆固定，卷边拖后。注意右侧枝梢受同一阵风的影响。','The earlier cloth had regular waves. The sheet is now pinned at the hoist with a lagging free edge. Check the moving branches on the right.'],
    ['注意前景的步态、书包、鞋底和影子。主光改向后，影子更容易与地面对应。','Watch the gait, bags and shoe shadows. A change in the sun angle makes contact with the ground easier to read.'],
    ['木铎、主楼、停车带和两旁树冠的视差来自摄影机升起。庭院与广场的受光面不同。','Look for parallax between the Muduo, Main Building, trees and parking as the camera rises. The courtyard and square face different light.'],
    ['比较空白屋顶与后期的设备、路边车辆、远景层次。最远的城市建筑仍然简化。','Compare bare roofs with service equipment, parked cars and layers of distant haze. The distant city remains simplified.']
]
table=[]
for k,(pair,shot,note) in enumerate(zip(names,shots,notes),1):
    clips=[]
    for path in sorted(out.glob('R[0-9][0-9]/%02d.mp4'%k)):
        clips.append(dict(id=path.parent.name,url=path.relative_to(root).as_posix(),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    assert clips and clips[0]['id']=='R06'
    centre={7:784,9:1032}.get(k,(shot['first']+shot['last'])//2)
    table.append(dict(n=k,title=pair,notes=note,first=centre-12,last=centre+11,clips=clips))
(out/'manifest.json').write_text(json.dumps(table,ensure_ascii=False,indent=2),encoding='utf8')
tpl=(root/'src/screening.html').read_text(encoding='utf8')
(root/'Review.html').write_text(tpl.replace('__TAKES__',json.dumps(table,ensure_ascii=False,separators=(',',':'))),encoding='utf8')
print('Indexed',len(table),'shots,',sum(len(t['clips']) for t in table),'tests')
