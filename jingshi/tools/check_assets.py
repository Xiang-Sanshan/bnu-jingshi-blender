# SPDX-License-Identifier: GPL-3.0-or-later
"""Open delivered files in background, then append all reusable collections in a blank scene."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector
assert '--' in sys.argv
base=Path(sys.argv[sys.argv.index('--')+1]).resolve()
report={}
for name in ['BNU_Jingshi','BNU_Muduo','BNU_MainHall','BNU_Outdoor']:
    file=base/(name+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
    d=bpy.data;sc=bpy.context.scene
    assets=[c for c in d.collections if c.asset_data]
    images=[im for im in d.images if im.type not in ('RENDER_RESULT','COMPOSITING')]
    paths=list(bpy.utils.blend_paths(absolute=False,packed=True))
    assert not d.libraries and not d.fonts and all(p.startswith('//') and '..' not in p for p in paths),paths
    assert all(i.packed_file and min(i.size)>0 for i in images)
    assert all(s.packed_file for s in d.sounds)
    assert all(k in d.texts for k in ['LICENSE.txt','NOTICE.txt','Initial.zh-CN.txt','Initial.en.txt'])
    assert sc.camera and sc.unit_settings.system=='METRIC'
    if name=='BNU_Jingshi':
        assert (len(d.objects),len(sc.objects),len(images),len(d.sounds),len(d.cameras))==(2519,2465,5,2,9)
        assert len(sc.timeline_markers)==9 and not sc.render.use_sequencer
        assert sc.frame_end==1440 and sc.render.fps==24
        for marker in sc.timeline_markers:
            sc.frame_set(marker.frame)
            assert sc.camera==marker.camera
        assert len(sc.sequence_editor.strips)==2 and all(s.frame_final_duration==1440 for s in sc.sequence_editor.strips)
        assert len([o for o in d.objects if o.instance_type=='COLLECTION'])==2012
    else:
        assert len(d.sounds)==0
        assert len(assets)==(22 if name=='BNU_Outdoor' else 1)
        assert all(c.preview and c.preview.image_size[0]>=128 and max(c.preview.image_pixels_float[:])>0 for c in assets)
        if name=='BNU_Outdoor':
            assert len(d.shape_keys)>=25 and len(d.actions)>=25
        if name=='BNU_Muduo':
            assert len(assets[0].all_objects)==29
            assert max(v.matrix_world.translation.length for v in assets[0].all_objects)<.02
        if name=='BNU_MainHall':assert len(assets[0].all_objects)==284
    report[name]=dict(asset_collections=[c.name for c in assets],objects=len(d.objects),scene_objects=len(sc.objects),
                      images=len(images),sounds=len(d.sounds),cameras=len(d.cameras),key_blocks=len(d.shape_keys),
                      relative_paths=True,external_libraries=len(d.libraries))
    print('CHECKED',name,len(assets),'collections',len(d.objects),'objects',len(images),'images',flush=True)
# Verify that the 24 asset collections really append, without the studio rigs.
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
for name in ['BNU_Muduo','BNU_MainHall','BNU_Outdoor']:
    with bpy.data.libraries.load(str(base/(name+'.blend')),link=False) as (src,dst):
        dst.collections=list(report[name]['asset_collections'])
    assert all(c and len(c.all_objects) for c in dst.collections)
    for c in dst.collections:
        sc.collection.children.link(c)
sc.frame_set(12)
# Append can retain weak source references for duplicate detection in this process.
# Check actual ID ownership, then optionally exercise a fresh save and reopen.
assert len(sc.collection.children)==24
assert not [x for x in bpy.data.user_map() if x.library]
if '--save-check' in sys.argv:
    mesh_names={item.name for c in sc.collection.children for item in c.all_objects}
    assert len(mesh_names)==365
    target=base/'AppendCheck.blend'
    if target.exists():raise FileExistsError(target)
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(target),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    assert len(sc.collection.children)==24 and not bpy.data.libraries
    assert {o.name for o in sc.objects}==mesh_names
    print('LOCAL REOPEN PASS',len(sc.objects),len(bpy.data.libraries),flush=True)
assert all(o.type not in ('LIGHT','CAMERA') for o in sc.objects)
report['append_test']={'collections':24,'studio_rigs_imported':0}
print('APPEND PASS',len(sc.collection.children),len(sc.objects))
root=Path(__file__).resolve().parents[1]
(root/'review').mkdir(exist_ok=True)
(root/'review'/'assets.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
