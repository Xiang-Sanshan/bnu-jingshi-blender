"""Optical-axis and cast-shadow checks on evaluated geometry. Read-only."""
import bpy,sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
S=bpy.context.scene
S.frame_set(1125)
dg=bpy.context.evaluated_depsgraph_get()
eye=S.camera
sun=next(o for o in S.objects if o.type=='LIGHT' and o.data.type=='SUN')
ray=(sun.matrix_world.to_quaternion() @ Vector((0,0,1))).normalized()
def probe(p,v,d=290.):
    ok,loc,normal,j,obj,m=S.ray_cast(dg,p,v,distance=d)
    return (obj.name if obj else 'open',tuple(round(v,3) for v in loc) if ok else None, round((p-loc).length,2) if ok else None)
def screen(p):
    x,y,z=world_to_camera_view(S,eye,p)
    return round(x*1536),round((1-y)*864),round(z,2)
for ob in S.objects:
    if not ob.name.startswith('Walk |'):continue
    p=ob.matrix_world.translation.copy()
    print(ob.name,tuple(round(q,3) for q in p),screen(p),screen(p+Vector((0,0,1.74))-ray*(1.74/ray.z)),probe(p+Vector((0,0,2.02)),ray),flush=True)
print('SUN',ray,flush=True)
tr,br,bl,tl=eye.data.view_frame(scene=S)
for x,y in [(120,612),(123,613),(134,622),(104,612),(142,620),(150,612),(155,613),(127,627),(134,614),(145,606),(137,609),(144,612)]:
    v=tl.lerp(tr,x/1536).lerp(bl.lerp(br,x/1536),y/864)
    print('PIXEL',x,y,probe(eye.location,eye.matrix_world.to_quaternion() @ v.normalized(),900.),flush=True)
