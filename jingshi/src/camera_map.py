"""Read all 1440 animated poses from the saved Blender cameras, no scene changes.
Run after audit.py. Export as JS, so the review station also works offline on file://.
"""
import bpy, json, math
from mathutils import Quaternion, Vector
from pathlib import Path
root=Path(__file__).resolve().parent.parent
sc=bpy.context.scene
doc=json.loads((root/'review'/'scene.json').read_text(encoding='utf-8'))
def channels(block,name):
    a=block.animation_data
    bag=a.action.layers[0].strips[0].channelbag(a.action_slot)
    return sorted([c for c in bag.fcurves if c.data_path==name],key=lambda c:c.array_index)
def values(curves,k):
    return [c.evaluate(k) for c in curves]
shots=[]
for cut,record in zip(sorted(sc.timeline_markers,key=lambda m:m.frame),doc['cameras']):
    cam=cut.camera
    assert cam.name==record['title'] and cam.parent is None and not cam.constraints
    loc=channels(cam,'location')
    rot=channels(cam,'rotation_quaternion')
    foc=channels(cam.data,'dof.focus_distance')
    assert (len(loc),len(rot),len(foc))==(3,4,1)
    pts=[]
    i=record['start'];j=record['end']
    for k in range(i,j+1):
        x,y,z=values(loc,k)
        front=Quaternion(values(rot,k)).normalized() @ Vector((0,0,-1))
        yaw=math.degrees(math.atan2(front.x,front.y))
        elev=math.degrees(math.asin(front.z))
        focus=values(foc,k)[0]
        pts.append([round(v,4) for v in (x,y,z,yaw,elev,focus)])
    for u,v in zip((pts[0],pts[(j-i)//2],pts[-1]),record['xyz']):
        assert max(abs(a-b) for a,b in zip(u[:3],v))<.002,(cam.name,u,v)
    shots.append(dict(name=cam.name[4:].strip(),start=i,end=j,mm=record['lens'],f=record['f'],pts=pts))
g=next(o for o in sc.objects if o.name.startswith('绿地 • 地被与植床'))
lawns=[]
for face in g.data.polygons:
    xyz=[g.matrix_world @ g.data.vertices[t].co for t in face.vertices]
    if abs(face.center.x)>57 or face.center.z<0:continue
    lawns.append([[round(v.x,2),round(v.y,2)] for v in xyz])
assert len(shots)==9 and sum(len(s['pts']) for s in shots)==1440 and len(lawns)>10
data=dict(fps=24,shots=shots,lawns=lawns)
(root/'review'/'paths.js').write_text('const cameraMapData='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf8')
print('MAP export',len(shots),'cameras',sum(len(s['pts']) for s in shots),'frames',len(lawns),'landscape polygons')
