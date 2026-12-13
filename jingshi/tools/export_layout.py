# SPDX-License-Identifier: GPL-3.0-or-later
"""Export actual set positions, shot tracks and orthographic plans in metres."""
import bpy,csv,sys,json,math
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent.parent
dst=root/'layout'
dst.mkdir(parents=True,exist_ok=True)
sys.dont_write_bytecode=True
sys.path.insert(0,str(root/'src'))
from light import optix
sc=bpy.context.scene
sc.frame_set(1)
bpy.context.view_layer.update()
collection={}
for col in sc.collection.children:
    for ob in col.all_objects:collection.setdefault(ob.name,col.name.split(' | ')[0])
def rnd(v):return [round(float(x),6) for x in v]
def corners(o):
    if o.type=='EMPTY' and o.instance_collection:
        offset=o.instance_collection.instance_offset
        return [o.matrix_world@(child.matrix_world@Vector(p)-offset) for child in o.instance_collection.all_objects if child.type=='MESH' for p in child.bound_box]
    if o.type in {'MESH','CURVE'}:return [o.matrix_world@Vector(v) for v in o.bound_box]
    return [o.matrix_world.translation]
def extent(cloud):
    return [rnd([f(v[j] for v in cloud) for j in range(3)]) for f in (min,max)]
rows=[]
for o in sorted(sc.objects,key=lambda v:v.name):
    world=o.matrix_world.copy()
    left,right=extent(corners(o))
    grp=collection.get(o.name,'')
    rows.append(dict(name=o.name,layer=grp,collections=[c.name for c in o.users_collection],
        type=o.type,instance=o.instance_collection.name if o.instance_collection else '',
        origin=rnd(world.translation),center=rnd([(a+b)/2 for a,b in zip(left,right)]),
        low=left,high=right,matrix=[rnd(row) for row in world]))
assert len(rows)==2465
doc=dict(frame=1,units='m',axes=['east','north','up'],objects=rows)
(dst/'objects.json').write_text(json.dumps(doc,ensure_ascii=False,separators=(',',':')),encoding='utf8')
with (dst/'objects.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['layer','name','collection','type','instance']+[prefix+'_'+a for prefix in ['origin','bounds_center','min','max'] for a in 'xyz'])
    for r in rows:w.writerow([r['layer'],r['name'],' / '.join(r['collections']),r['type'],r['instance']]+r['origin']+r['center']+r['low']+r['high'])
cameras=[]
for mark in sorted(sc.timeline_markers,key=lambda m:m.frame):
    ob=mark.camera; name=mark.name
    def channels(owner,path):
        a=owner.animation_data
        bag=a.action.layers[0].strips[0].channelbag(a.action_slot)
        return sorted((c for c in bag.fcurves if c.data_path==path),key=lambda c:c.array_index)
    from mathutils import Quaternion
    fs=channels(ob,'location');qs=channels(ob,'rotation_quaternion');focus=channels(ob.data,'dof.focus_distance')[0]
    for k in range(ob['in'],ob['out']+1):
        xyz=rnd([v.evaluate(k) for v in fs]);q=Quaternion([v.evaluate(k) for v in qs]).normalized()
        view=q@Vector((0,0,-1))
        cameras.append([k,round((k-1)/24,6),name[:2],name]+xyz+rnd(q)+rnd([math.degrees(math.atan2(view.x,view.y)),math.degrees(math.asin(view.z)),ob.data.lens,ob.data.dof.aperture_fstop,ob.data.shift_y,focus.evaluate(k)]))
assert [r[0] for r in cameras]==list(range(1,1441))
with (dst/'cameras.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow('frame seconds shot name x y z qw qx qy qz heading_deg pitch_deg lens_mm f_stop shift_y focus_m'.split());w.writerows(cameras)
anchors=[
('01','木铎','Muduo',-44.4,11.6,.001,'pivot'),
('02','地雕圆心','Inlay',0,0,0,'pivot'),
('03','升旗台','Flag platform',0,29.45,0,'plan'),
('04','南门题名屏','Gate screen',0,-44.15,.008,'pivot'),
('05','前主楼','Front hall',0,128,.004,'pivot'),
('06','后主楼','Rear tower',0,200.5,0,'plan'),
('07','英东楼','Yingdong',-114,16,0,'north wing'),
('08','京师大厦','Jingshi Hotel',106,-4,0,'podium'),
('09','教十楼','Building 10',-115,71,0,'main volume'),
('10','教二楼','Building 2',115,78,0,'main volume'),
('11','教九楼','Building 9',-144,125,0,'main volume'),
('12','教三楼','Building 3',144,125,0,'main volume'),
('13','教八楼','Building 8',-112,174,0,'main volume'),
('14','教四楼','Building 4',112,174,0,'main volume')]
with (dst/'anchors.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['id','zh_CN','en','x','y','z','point']);w.writerows(anchors)
print('SET',len(rows),'objects',len(cameras),'camera poses',len(anchors),'anchors',flush=True)
if '--data-only' not in sys.argv:
    optix()
    sc.timeline_markers.clear()
    o=bpy.data.objects.new('Plan',bpy.data.cameras.new('Plan'))
    sc.collection.objects.link(o);sc.camera=o
    o.data.type='ORTHO';o.data.sensor_fit='HORIZONTAL';o.data.clip_end=2500
    o.rotation_euler=(0,0,0)
    sc.render.use_compositing=False
    sc.render.use_motion_blur=False
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.quality=95
    sc.render.resolution_percentage=100
    sc.cycles.samples=16;sc.cycles.use_adaptive_sampling=False
    sc.render.film_transparent=False
    for name,w,h,size,y in [('Campus',2880,2400,360,80),('Set',2160,2160,1140,0)]:
        sc.render.resolution_x=w;sc.render.resolution_y=h
        o.location=(0,y,800);o.data.ortho_scale=size
        sc.render.filepath=str(dst/(name+'.jpg'))
        bpy.ops.render.render(write_still=True)
