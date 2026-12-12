"""Open the delivered project in a new Blender process with --disable-autoexec."""
import bpy,sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
S=bpy.context.scene;D=bpy.data
assert (S.frame_start,S.frame_end)==(1,1440)
assert (S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage,S.render.fps)==(3840,2160,100,24)
assert len(S.timeline_markers)==9 and len(D.cameras)==9
assert not S.render.use_sequencer
samples={}
for im in D.images:
    if im.type in ('RENDER_RESULT','COMPOSITING'):continue
    print('img',im.name, im.filepath,tuple(im.size),bool(im.packed_file))
    assert im.packed_file and im.packed_file.size and min(im.size)>0,im.name
    samples[im.name]=[im.packed_file.size,*im.size]
abc=[(s.name,s.frame_final_duration,s.mute,s.sound.packed_file.size) for s in S.sequence_editor.strips]
assert len(abc)==2 and all(v[1]==1440 and v[3]>1e7 for v in abc)
assert sum(1 for a in abc if not a[2])==1
cuts=sorted(S.timeline_markers,key=lambda m:m.frame)
def serial(v):return [round(x,4) for x in v]
cams=[]
for i,m in enumerate(cuts):
    sta=m.frame;end=cuts[i+1].frame-1 if i<8 else 1440
    p=[]
    for j in [sta,(sta+end)//2,end]:
        S.frame_set(j)
        assert m.camera==S.camera,(j,m.name,S.camera.name)
        p.append(serial(S.camera.location))
    assert p[0]!=p[2]
    cams.append(dict(title=m.name,start=sta,end=end,xyz=p,lens=round(m.camera.data.lens,2),f=round(m.camera.data.dof.aperture_fstop,2)))
assert D.collections['01 | Muduo'].all_objects and D.collections['02 | Main Hall'].all_objects
stats=dict(blender=bpy.app.version_string,frames=1440,fps=24,x=3840,y=2160,engine=S.render.engine,objects=len(D.objects),meshes=len(D.meshes),unique_triangles=sum(sum(len(f.vertices)-2 for f in m.polygons) for m in D.meshes),material_count=len(D.materials),collection_instances=sum(o.instance_type=='COLLECTION' for o in D.objects),cameras=cams,images=samples,sounds=abc)
path=ROOT/'review'/'scene.json'
path.write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')
print('AUDIT PASS',stats['objects'],stats['meshes'],stats['unique_triangles'],len(cams),abc)
