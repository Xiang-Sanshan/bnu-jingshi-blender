# SPDX-License-Identifier: GPL-3.0-or-later
"""Create independent, packed .blend editions. Never overwrite an existing package.
Run inside Blender 5.3 with BNU_Jingshi.blend open. Supply -- OUTPUT_DIRECTORY.
"""
from pathlib import Path
from mathutils import Vector
import math,sys,bpy,os
root=Path(__file__).resolve().parents[1]
if '--' not in sys.argv: raise SystemExit('Expected -- OUTPUT_DIRECTORY')
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
out.mkdir(parents=True,exist_ok=True)
master=bpy.data.filepath
if not master or not Path(master).exists(): raise ValueError('Load BNU_Jingshi.blend first')
names=('BNU_Jingshi','BNU_Muduo','BNU_MainHall','BNU_Outdoor')
for n in names:
    if (out/(n+'.blend')).exists(): raise FileExistsError(n)
def annotate(sc,key):
    sc['Project']='木铎金声 · 京师广场 / Muduo · Jingshi Square'
    sc['Credit']='Project name + canonical repository URL where supplied. CC BY 4.0 for original asset contributions. See NOTICE.txt.'
    sc['Edition']=key
    for name in ('LICENSE.txt','NOTICE.txt','prompts/Initial.zh-CN.txt','prompts/Initial.en.txt'):
        p=root/name
        t=bpy.data.texts.get(p.name) or bpy.data.texts.new(p.name)
        t.clear(); t.write(p.read_text(encoding='utf8')); t.use_fake_user=True
def save(sc,key):
    bpy.context.preferences.filepaths.save_version=0
    # The default Shading screen stores the workstation Documents folder.
    # Replace the entire old field, including its unused trailing bytes.
    for screen in bpy.data.screens:
        for area in screen.areas:
            for sp in area.spaces:
                if sp.type=='FILE_BROWSER' and sp.params:
                    sp.params.directory=b'//'+b'_'*300
                    sp.params.directory=b'//'
    sc.render.filepath='//'+('_'*440)
    annotate(sc,key)
    def leaf(path):
        base=path.replace(chr(92),'/').split('/')[-1]
        if not base:raise ValueError(path)
        return base
    for im in bpy.data.images:
        if im.type in ('RENDER_RESULT','COMPOSITING'): continue
        if not im.packed_file: raise ValueError('Unpacked texture '+im.name)
        if im.filepath:
            im.filepath='//assets/'+leaf(im.filepath)
            for pf in im.packed_files: pf.filepath=im.filepath
    for snd in bpy.data.sounds:
        assert snd.packed_file
        snd.filepath='//audio/'+leaf(snd.filepath)
    assert all(p.startswith('//') for p in bpy.utils.blend_paths(absolute=False,packed=True))
    sc.render.filepath='//frames/'+key+'_'
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(key+'.blend')),compress=True,relative_remap=False)
    print('RELEASE',key,len(bpy.data.objects),'objects',len(bpy.data.images),'images',flush=True)
def mark(col,title,kind):
    col.asset_mark()
    info=col.asset_data
    info.author='Muduo · Jingshi Square'
    info.description=title
    if hasattr(info,'license'):info.license='CC BY 4.0 · original contributions only · see NOTICE.txt'
    for tag in ('Jingshi',kind,'Metric'):info.tags.new(tag)
def preview(col,path):
    im=bpy.data.images.load(str(path),check_existing=False)
    try:
        im.colorspace_settings.name='Non-Color'
        if im.size[0]!=256: im.scale(256,256)
        prev=col.preview_ensure()
        prev.image_size=(256,256)
        prev.image_pixels_float=im.pixels[:]
        assert prev.image_size[0]>0
    finally:
        bpy.data.images.remove(im)
def points(col):
    return [o.matrix_world @ Vector(p) for o in col.all_objects if o.type=='MESH' for p in o.bound_box]
def bounds(vs):
    return [Vector([op(v[i] for v in vs) for i in range(3)]) for op in (min,max)]
def studio(sc):
    s=bpy.data.collections.new('Studio | 预览灯光与相机')
    sc.collection.children.link(s)
    def item(data):
        o=bpy.data.objects.new(data.name,data);s.objects.link(o);return o
    cam=item(bpy.data.cameras.new('Preview | 预览'))
    sc.camera=cam
    cam.data.type='ORTHO'
    cam.data.clip_end=1000;cam.data.clip_start=.02
    sun=item(bpy.data.lights.new('Key | 侧光','SUN'))
    sun.data.energy=3.8;sun.data.angle=.13
    sun.rotation_euler=Vector((.62,-.62,1.03)).to_track_quat('Z','Y').to_euler()
    sun.data.color=(1,.92,.81)
    sc.world=bpy.data.worlds.new('Studio sky')
    sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value=(.75,.8,.87,1)
    bg.inputs['Strength'].default_value=1.04
    sc.unit_settings.system='METRIC'
    sc.render.fps=24
    sc.render.engine='CYCLES'
    sc.cycles.samples=8;sc.cycles.use_adaptive_sampling=False
    sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE'
    try:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='OPTIX';prefs.get_devices()
        if any(d.type=='OPTIX' for d in prefs.devices):
            for d in prefs.devices:d.use=d.type=='OPTIX'
            sc.cycles.device='GPU'
    except Exception:pass
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.quality=96
    return cam
def shoot(sc,cam,pts,axis,path,small=False):
    cam.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler()
    m=cam.rotation_euler.to_matrix()
    lo,hi=bounds([m.transposed()@x for x in pts])
    center=(hi+lo)*.5
    cam.location=m@(center+Vector((0,0,hi.z-lo.z+100)))
    cam.data.ortho_scale=max((hi-lo).x,(hi-lo).y)*1.12
    sc.render.resolution_x=sc.render.resolution_y=256 if small else 960
    sc.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    return m@center
def overview(sc,cam,pos):
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=='VIEW_3D':
                v=a.spaces.active;v.clip_end=2000;v.clip_start=.02
                v.overlay.show_overlays=False
                v.shading.color_type='MATERIAL';v.shading.show_cavity=True
                v.region_3d.view_location=pos
                v.region_3d.view_distance=cam.data.ortho_scale*1.04
                v.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
                v.region_3d.view_perspective='ORTHO'
    sc.render.resolution_x=sc.render.resolution_y=2048
    sc.cycles.samples=48
    sc.cycles.device='CPU'
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA';sc.render.film_transparent=True
# Convert sound cache entries as well as visible file properties.
bpy.ops.file.make_paths_relative()
save(bpy.context.scene,'BNU_Jingshi')
for key,group,delta,axis in [
    ('BNU_Muduo','01 | Muduo',(44.4,-11.6,-.001),(1,-.38,.29)),
    ('BNU_MainHall','02 | Main Hall',(0,-128,-.004),(.46,-1,.45)),
    ('BNU_Outdoor',None,None,(.38,-1,.94))]:
    bpy.ops.wm.open_mainfile(filepath=master,load_ui=False,use_scripts=False)
    saved=bpy.context.scene
    sc=bpy.data.scenes.new(key)
    bpy.context.window.scene=sc
    sc.frame_end=1440;sc.frame_set(1)
    cols=[bpy.data.collections[group]] if group else sorted((c for c in bpy.data.collections if c.name.startswith('BNU • ')),key=lambda c:c.name)
    def isolate():
        bpy.data.scenes.remove(saved,do_unlink=True)
        for txt in list(bpy.data.texts):bpy.data.texts.remove(txt)
        bpy.data.orphans_purge(do_recursive=True)
        bpy.context.view_layer.update()
    assert all(c is not None for c in cols)
    cam=studio(sc)
    display=out/(key+'.jpg')
    if group:
        c=cols[0]
        sc.collection.children.link(c)
        isolate()
        for obj in c.all_objects:
            if obj.parent is None:obj.location+=Vector(delta)
        bpy.context.view_layer.update()
        mark(c,'木铎 | Centennial Muduo, plinth at origin, faces +X' if key=='BNU_Muduo' else '主楼 | Main Hall, south entry at origin, faces -Y','Landmark')
        pos=shoot(sc,cam,points(c),axis,display)
        preview(c,display)
    else:
        assert len(cols)==22
        board=bpy.data.collections.new('Display | 预览陈列')
        sc.collection.children.link(board)
        inst=[]
        for c in cols:
            o=bpy.data.objects.new('Instance | '+c.name,None)
            board.objects.link(o);o.instance_type='COLLECTION';o.instance_collection=c
            o.empty_display_size=.08;inst.append(o)
        isolate()
        bpy.context.view_layer.update()
        geom=[points(c) for c in cols]
        # Shortest plants first, with rows staggered by actual crown bounds.
        order=sorted(range(len(cols)),key=lambda i:bounds(geom[i])[1].z)
        rowY=0.; cloud=[]
        for a in range(0,len(order),5):
            row=order[a:a+5]
            sizes=[bounds(geom[i]) for i in row]
            spans=[max(2.0,(hi-lo).x)+1.3 for lo,hi in sizes]
            x=-.5*sum(spans)
            length=max((hi-lo).y for lo,hi in sizes)+1.6
            for (lo,hi),i,w in zip(sizes,row,spans):
                inst[i].location=(x+.5*w-.5*(lo.x+hi.x),rowY+.5*length-.5*(lo.y+hi.y),0)
                cloud+=[v+inst[i].location for v in geom[i]]
                x+=w
            rowY+=length
        mid=Vector((0,rowY/2,0))
        for o in inst:o.location-=mid
        for p in cloud:p-=mid
        for i,(c,o,verts) in enumerate(zip(cols,inst,geom)):
            tag='Bicycle' if 'Bicycle' in c.name else ('Walker' if 'Walker' in c.name else 'Plant')
            mark(c,c.name+' | '+tag+' | Append or drag this collection',tag)
            for other in inst: other.hide_render=other!=o
            thumb=out/('thumb-%02d.jpg'%i)
            shoot(sc,cam,[v+o.location for v in verts],(.32,-1,.26),thumb,True)
            preview(c,thumb)
        for other in inst:other.hide_render=False
        pos=shoot(sc,cam,cloud,axis,display)
    overview(sc,cam,pos)
    save(sc,key)
