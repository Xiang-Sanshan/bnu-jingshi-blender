"""Aerial recce. Command arguments: directory, optionally shot indices."""
from pathlib import Path
import sys,bpy
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from base import *
from light import optix
def optics(seq):
    for idx,az,power,energy,exposure,mist in seq:yield (idx,az,power,energy,exposure,mist)
points=[
 ((213,-185,215),(-87,166,23),34),
 ((184,-154,139),(-59,173,36),38),
 ((112,-213,149),(-82,193,21),41),
 ((115,-164,108),(-92,164,36),36),
 ((132,-199,102),(-19,169,30),47),
 ((122,-162,124),(-3,136,36),41),
 ((275,-66,131),(-148,165,27),42),
 ((296,-84,198),(-126,181,30),32),
 ((-108,-121,104),(7,157,27),34),
 ((8,-185,133),(-69,188,36),37),
 ((-115,-268,167),(-28,174,35),39),
 ((-328,-231,208),(-113,177,26),35),
 ((189,-99,142),(-61,137,13),31),
 ((214,-144,135),(-114,211,44),38),
 ((265,41,162),(-179,204,9),39),
 ((212,-166,217),(-82,169,1),32)]
modes=[(3,163,3.15,1.62,.38,.91),(1,167,6.39,1.13,-.35,1.05),(1,177,6.19,1.18,-.31,.892),(3,166,4.7,1.28,.39,.74)]
def shoot():
    optix()
    args=sys.argv[sys.argv.index('--')+1:]
    D=ROOT/'review'/args[0];D.mkdir(exist_ok=True,parents=True)
    S.frame_set(1386)
    c=S.camera
    for m in list(S.timeline_markers):S.timeline_markers.remove(m)
    S.animation_data_clear();c.animation_data_clear();c.data.animation_data_clear()
    c.data.dof.use_dof=False
    S.render.resolution_percentage=24;S.cycles.samples=9;S.cycles.use_adaptive_sampling=False
    S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=96
    S.render.use_motion_blur=False;S.render.use_persistent_data=True
    source=next(o for o in S.objects if o.type=='LIGHT' and o.data.type=='SUN')
    source.animation_data_clear();source.data.animation_data_clear()
    t=S.compositing_node_group
    t.animation_data_clear()
    nt=S.world.node_tree
    nt.animation_data_clear()
    u=next(nd for nd in nt.nodes if nd.type=='MAPPING')
    b=next(nd for nd in nt.nodes if nd.type=='BACKGROUND')
    mm=[nd for nd in nt.nodes if nd.type=='MIX_RGB']
    scat=next(nd for nd in t.nodes if nd.type=='MATH' and nd.operation=='MULTIPLY' and not nd.inputs[1].is_linked)
    haze=next(nd for nd in t.nodes if nd.type=='MIX')
    for j in list(map(int,args[1:])) or range(1,len(points)+1):
        p,q,lens=points[(j-1)%16]
        idx,az,power,energy,exp,d=modes[(j-1)//16]
        al=[2.11,20.127,47.856,4.57][idx];a=radians(az);h=radians(al)
        source.rotation_euler=Vector((cos(a)*cos(h),sin(a)*cos(h),sin(h))).to_track_quat('Z','Y').to_euler()
        source.data.energy=power;source.data.color=(1.,.776,.513) if idx==1 else (1.,.515,.263)
        for i,e in enumerate(mm):e.inputs[0].default_value=float(idx==i+1)
        u.inputs['Rotation'].default_value[2]=radians((-36.035 if idx==1 else -40.254)-az)
        b.inputs[1].default_value=energy
        scat.inputs[1].default_value=d
        haze.inputs[7].default_value=(.68,.666,.709,1.) if idx==1 else (.861,.629,.53,1.)
        S.view_settings.exposure=exp
        c.location=p;c.rotation_mode='QUATERNION'
        c.rotation_quaternion=(Vector(q)-Vector(p)).to_track_quat('-Z','Y');c.data.lens=lens
        S.render.filepath=str(D/('%02d.jpg'%j))
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':shoot()
