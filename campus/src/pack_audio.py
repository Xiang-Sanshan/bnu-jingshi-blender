"""Make a self-contained delivery file with editable sound strips and in-file notes.
Invoke from a fresh background process opened on work/Cut.blend.
"""
import bpy,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
S=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
S.frame_set(1)
editor=S.sequence_editor_create()
assert not list(editor.strips)
for i,(label,name) in enumerate([
    ('01 | 电影混音 • 普通话 / Mix','Master'),('02 | 音乐和音效 / M&E','MusicFX'),
    ('03 | 旁白 / Voice','Narration'),('04 | 半步 / Score','HalfStep'),('05 | 环境与拟音 / Soundscape','Foley')]):
    f=name+'.wav'
    a=editor.strips.new_sound(label,str(ROOT/'audio'/f),i+1,1)
    a.mute=bool(i);a.sound.pack()
    a.sound.filepath='//audio/'+f
    print('AUDIO',a.name,a.frame_final_duration,a.mute,flush=True)
S.render.use_sequencer=False
S.render.filepath='//frames/Campus_'
S.render.image_settings.color_depth='16'
S.frame_set(1)
for name in ['Credits.txt','Rebuild.txt','Iterations.txt','ReadMe.txt','review/Acceptance.txt','src/reading.json','review/spotting.json','review/shots.json','review/districts.json','src/roads_jingshi.txt','src/roads_west.txt','src/roads_plaza.txt','src/hall_notes.txt','src/muduo_notes.txt','src/trees_notes.txt','src/library_notes.txt','src/garden_notes.txt','src/science_notes.txt','src/sports_notes.txt']:
    if (ROOT/name).exists():
        t=bpy.data.texts.new(Path(name).name)
        t.write((ROOT/name).read_text(encoding='utf-8-sig'));t.use_fake_user=True
D=bpy.data
for im in D.images:
    if im.type in ('RENDER_RESULT','COMPOSITING'):continue
    if not im.packed_file:im.pack()
    if im.packed_file:
        path=Path(im.filepath).name
        if path and (ROOT/'assets'/path).is_file():im.filepath='//assets/'+path
    print('PACK',im.name,im.filepath,im.packed_file.size,flush=True)
S['拍摄范围']='北京师范大学海淀校本部。北为 +Y，东为 +X，采用米。各区细节程度有别。'
S['音轨']='第 1 轨是中文终混，第 2 轨是无旁白版本。3 至 5 轨是分轨，默认静音，试听时请单独开启。'
S['渲染']='时间线标记切换 12 个镜头。F12 输出调色前的相机原画。AgX，Cycles 自适应 64 采样。'
S['摄影']='日照随切镜推进。旗面、树枝、细叶、幼苗和水珠由相同的风场驱动。'
S['制片']='非官方数字重建。人物、时刻和天气为艺术设计。旁白为本地语音合成。'
S['Camera']='12 camera markers. Master source is the 3D scene. Grading and titles in src/encode.py.'
S['Near and far']='Hero exteriors, representative urban context. Dimensions are estimates.'
for sc in bpy.data.screens:
    for a in sc.areas:
        if a.type=='VIEW_3D':
            v=a.spaces.active
            v.clip_end=5000;v.clip_start=.025;v.shading.color_type='MATERIAL'
            v.overlay.show_overlays=False
            v.region_3d.view_perspective='CAMERA'
S.name='风过木铎 | A Lesson Remembered'
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'BNU_Campus.blend'),compress=True,relative_remap=False)
