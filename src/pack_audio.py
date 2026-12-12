"""Attach the two 48 kHz mixes as editable, packed sound strips.
Render > Post Processing > Sequencer is off to keep the master camera as the image source.
"""
import bpy,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
S=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
editor=S.sequence_editor_create()
assert not list(editor.strips)
for i,(n,f) in enumerate([('京师广场 | 钢琴与校园','Jingshi.wav'),('环境音 | 街道、风与鸟鸣','Ambience.wav')]):
    a=editor.strips.new_sound(n,str(ROOT/'audio'/f),i+1,1)
    a.mute=bool(i);a.sound.pack()
    a.sound.filepath='//audio/'+f
    print('AUDIO',a.name,a.frame_final_duration,a.mute,flush=True)
S.render.use_sequencer=False
S.render.filepath='//frames/Jingshi_'
S.frame_set(1)
for name in ('Credits.txt','src/hall_notes.txt','src/muduo_notes.txt','src/trees_notes.txt'):
    t=bpy.data.texts.new(Path(name).name)
    t.write((ROOT/name).read_text(encoding='utf-8'));t.use_fake_user=True
for im in bpy.data.images:
    if im.packed_file:
        if im.filepath and Path(im.filepath).name in ('sky48.hdr','stone.jpg','turf.jpg','gravel.jpg'):im.filepath='//assets/'+Path(im.filepath).name
S['拍摄范围']='京师广场、木铎、主楼外景及南门，场景坐标单位为米。三维空间朝北为 +Y。'
S['音轨']='时间线中有两条 48 kHz 音轨，第一轨启用。MP4 含配乐及纯环境音两种混音。'
S['渲染']='相机由时间线标记切换。工程默认 64 次自适应采样。成片按各镜头使用 12、14 或 16 次固定采样。'
S['资料']='项目内置 Credits.txt、主楼、木铎、植物三份记录。'
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'BNU_Jingshi.blend'),compress=True)
