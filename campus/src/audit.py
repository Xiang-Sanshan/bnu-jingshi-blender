"""Open the delivered project in a new Blender process with --disable-autoexec."""
import bpy,sys,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
S=bpy.context.scene;D=bpy.data
assert (S.frame_start,S.frame_end,S.frame_step,S.render.fps_base)==(1,1440,1,1.0)
assert (S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage,S.render.fps)==(3840,2160,100,24)
assert len(S.timeline_markers)==12 and len(D.cameras)==12
assert not S.render.use_sequencer
samples={}
for im in D.images:
    if im.type in ('RENDER_RESULT','COMPOSITING'):continue
    print('img',im.name, im.filepath,tuple(im.size),bool(im.packed_file))
    assert im.packed_file and im.packed_file.size and min(im.size)>0,im.name
    samples[im.name]=[im.packed_file.size,*im.size]
abc=[(s.name,s.frame_final_duration,s.mute,s.sound.packed_file.size) for s in S.sequence_editor.strips]
assert len(abc)==5 and all(v[1]==1440 and v[3]>1e7 for v in abc)
assert sum(1 for a in abc if not a[2])==1
cuts=sorted(S.timeline_markers,key=lambda m:m.frame)
shotlist=json.loads((ROOT/'review'/'shots.json').read_text(encoding='utf8'))
assert [m.frame for m in cuts]==[p['first'] for p in shotlist]
audio_hashes={}
for i,(clip,base) in enumerate(zip(sorted(S.sequence_editor.strips,key=lambda a:a.channel),
                        ['Master','MusicFX','Narration','HalfStep','Foley'])):
    assert clip.frame_final_start==1 and clip.channel==i+1 and bool(clip.mute)==bool(i)
    data=hashlib.sha256(clip.sound.packed_file.data).hexdigest()
    expected=hashlib.sha256((ROOT/'audio'/(base+'.wav')).read_bytes()).hexdigest()
    assert data==expected,base
    audio_hashes[base]=data
def serial(v):return [round(x,4) for x in v]
cams=[]
for i,m in enumerate(cuts):
    sta=m.frame;end=cuts[i+1].frame-1 if i<11 else 1440
    assert end==shotlist[i]['last']
    assert abs(m.camera.data.lens-shotlist[i]['lens'])<.001
    assert abs(m.camera.data.dof.aperture_fstop-shotlist[i]['aperture'])<.001
    p=[]
    for j in [sta,(sta+end)//2,end]:
        S.frame_set(j)
        assert m.camera==S.camera,(j,m.name,S.camera.name)
        p.append(serial(S.camera.location))
    assert p[0]!=p[2]
    cams.append(dict(title=m.name,start=sta,end=end,xyz=p,lens=round(m.camera.data.lens,2),f=round(m.camera.data.dof.aperture_fstop,2)))
assert D.collections['01 | Muduo'].all_objects and D.collections['02 | Main Hall'].all_objects
assert not D.libraries
assert not [f.name for f in D.fonts if f.name!='Bfont' and not f.packed_file]
def selected(o):
    return o.name in ('BNU | Leaves | broad','BNU | Leaves | pine','BNU | Leaves | cedar_fine','BNU | Leaves | maple','BNU | Leaves | court_maple','BNU | Leaves | broad_west') or '旗绸' in o.name
watch={}
import numpy as np
keys=[o for o in D.objects if selected(o) and o.type=='MESH']
for f in (1,54,66,77,132,277,303,336,361,396,955,997,1022,1027,1034,1041,1064,1189,1248,1260,1271,1332):
    S.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    for ob in keys:
        ao=ob.evaluated_get(dg)
        v=ao.data.vertices
        pts=np.empty(len(v)*3,'f');v.foreach_get('co',pts)
        p=pts.reshape(-1,3)
        info=watch.setdefault(ob.name,dict(n=len(p),poses={},first=p.copy()))
        assert np.isfinite(pts).all()
        lengths=np.linalg.norm(p-info['first'],axis=1)
        # Cancel whole-crown displacement. Measure tip motion relative
        # to the stalk to catch a rigid, swaying cluster with no flutter.
        if ob.name.endswith('broad_west') and ob.get('petioles') is not None:
            offset,n,m=tuple(ob['petioles'])
            assert n>10000 and m==13 and offset==0
            d=(p-info['first']).reshape(n,m,3)
            rel=np.linalg.norm(d[:,6]-d[:,0],axis=1)
            info.setdefault('tip_rel_stem_p50_p95_mm',{})[f]=[round(float(z)*1000,3) for z in np.percentile(rel,[50,95])]
        info['poses'][f]=[round(float(np.mean(lengths)),7),round(float(np.max(lengths)),7)]
for n,k in watch.items():
    k.pop('first')
    k['peak_change_m']=max(d[1] for d in k['poses'].values())
    print('MOTION',n,k['n'],k['peak_change_m'],flush=True)
assert sum('旗绸' in n and k['peak_change_m']>.02 for n,k in watch.items())==2
assert sum('Leaves' in n and k['peak_change_m']>.0001 for n,k in watch.items())>=2
assert max(d[1] for d in watch['BNU | Leaves | broad_west']['tip_rel_stem_p50_p95_mm'].values())>1.0
assert S.render.use_motion_blur
S.frame_set(1)
stats=dict(frame_step=S.frame_step,fps_base=S.render.fps_base,packed_audio_sha256=audio_hashes,wind_local_mesh_delta_m=watch,blender=bpy.app.version_string,frames=1440,fps=24,x=3840,y=2160,engine=S.render.engine,objects=len(D.objects),meshes=len(D.meshes),unique_triangles=sum(len(m.loops)-2*len(m.polygons) for m in D.meshes),material_count=len(D.materials),collection_instances=sum(o.instance_type=='COLLECTION' for o in D.objects),cameras=cams,images=samples,sounds=abc)
path=ROOT/'review'/'scene.json'
path.write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')
print('AUDIT PASS',stats['objects'],stats['meshes'],stats['unique_triangles'],len(cams),abc)
