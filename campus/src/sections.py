"""Second-pass dimensional checks for the three revised hero objects.
Run in Blender on the full scene. No geometry or lighting edits are saved.
-- TAG [1 2 ...] renders extra angles. -- TAG 0 does the measurements only.
"""
import sys,math,bpy,json
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from base import S,ROOT,add
from light import optix
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['Profiles']
directory=ROOT/'review'/args[0]
directory.mkdir(parents=True,exist_ok=True)
samples={}
def world(ob):
    xyz=np.empty(3*len(ob.data.vertices),'f')
    ob.data.vertices.foreach_get('co',xyz)
    m=np.array(ob.matrix_world)
    return xyz.reshape((-1,3))@m[:3,:3].T+m[:3,3]
def enclosed(ob):
    ids=np.empty(len(ob.data.loops),np.int32)
    ob.data.loops.foreach_get('edge_index',ids)
    used=np.bincount(ids,minlength=len(ob.data.edges))
    return int((used!=2).sum())
def check():
    S.frame_set(66)
    md=bpy.data.objects['MD · 正面承板与锤揲篆书']
    faults=enclosed(md)
    samples['repousse']=dict(name=md.name,vertices=len(md.data.vertices),max_relief_m=md['Crown_m'],edges_not_two_sided=faults)
    assert faults==0,samples
    # Section through the horizontal of the seal. Record actual surface height
    # relative to the ideal curved panel, including submillimetre waviness.
    xyz=np.empty(3*len(md.data.vertices),'f')
    md.data.vertices.foreach_get('co',xyz)
    xyz=xyz.reshape((-1,3))
    target=7.265
    z0=float(xyz[np.argmin(abs(xyz[:,2]-target)),2])
    sel=xyz[(abs(xyz[:,2]-z0)<.00001)&(xyz[:,1]>1.05)]
    sel=sel[np.argsort(-sel[:,0])]
    rad=2.68+(2.347-2.68)*(z0-5.58)/1.92
    b=1.321+(1.205-1.321)*(z0-5.58)/1.92
    relief=sel[:,1]-(b*np.sqrt(1.-(sel[:,0]/rad)**2)+.028)
    use=relief>-.01
    section=np.stack((-sel[use,0],relief[use]),axis=1)
    assert len(section)>400
    np.savetxt(directory/'Muduo.csv',section,fmt='%.7f',delimiter=',',header='across_m,relief_m',comments='')
    samples['repousse'].update(cross_height=float(z0),peak=float(section[:,1].max()),profile_points=len(section))
    # Dot products are taken along the actual tilted inscription normal.
    academy={}
    for ob in S.objects:
        if not ob.name.startswith('堂额 | 阳文'):continue
        vs=world(ob)
        d=(vs-np.array([-240.,265.-38.96,6.291]))@np.array([0.,-math.cos(math.radians(16)),-math.sin(math.radians(16))])
        entry=dict(min_m=round(float(d.min()),6),max_m=round(float(d.max()),6),edges_not_two_sided=enclosed(ob))
        academy[ob.name]=entry
        assert abs(entry['min_m'])<.0001 and .016<entry['max_m']<.032 and entry['edges_not_two_sided']==0,entry
    assert len(academy)==4,academy
    samples['academy']=academy
    # Check the contact planes on the un-bevelled stock. The central parts
    # of these faces are untouched by the narrow edge radii.
    def byprefix(key):return next(o for o in S.objects if o.name.startswith(key))
    brace=byprefix('堂额 | 背面承托')
    fix=byprefix('堂额 | 墙面锚板')
    plank=byprefix('堂额 | 斜挂铜胎')
    stone=byprefix('京师学堂 | 石梁挂板')
    fr=world(brace);fa=world(fix);pl=world(plank);rock=world(stone)
    pv=np.array([0,math.cos(math.radians(16)),math.sin(math.radians(16))])
    back=max(pl@pv)
    limits=[]
    for side in (-1,1):
        for upper in (True,False):
            def group(points):
                xs=points[:,0]+240
                base=points[(xs*side>1.08)&(xs*side<1.35)]
                return base[base[:,2]>6.45] if upper else base[base[:,2]<6.1]
            # A lower shoe shares the arm's bottom plane and overlaps
            # its projection. Select the connected component, not a z band.
            raw=np.asarray([list(v.co) for v in brace.data.vertices])
            valid=(raw[:,0]*side>1.) & ((raw[:,2]>.4) if upper else (raw[:,2]<-.5))
            avail=set(np.flatnonzero(valid))
            bodies=[]
            while avail:
                found={avail.pop()}
                while True:
                    extra=set()
                    for e in brace.data.edges:
                        i,j=e.vertices
                        if i in found:extra.add(j)
                        if j in found:extra.add(i)
                    extra-=found
                    if not extra:break
                    found.update(extra)
                avail-=found
                bodies.append(sorted(found))
            arms=[ids for ids in bodies if np.ptp(raw[ids,2])>.06]
            assert len(arms)==1 and len(arms[0])==8,arms
            b=fr[arms[0]]
            a=group(fa)
            wall=rock[rock[:,2]>6.45] if upper else rock[rock[:,2]<6.1]
            # Six-sided bolt and washer faces are outside the pad's centre.
            bearing=a[abs(abs(a[:,0]+240)-1.216)>.090]
            diffs=[min(b@pv)-back, min(bearing[:,1])-max(b[:,1]),min(wall[:,1])-max(bearing[:,1])]
            if not upper:
                shoes=[ids for ids in bodies if np.ptp(raw[ids,2])<.02]
                assert len(shoes)==1
                shoe=raw[shoes[0]]
                diffs.append(min(raw[arms[0],2])-max(shoe[:,2]))
            limits.append(dict(side=side,upper=upper,gaps_mm=[round(float(x*1000),5) for x in diffs]))
    print('BRACKET',limits,flush=True)
    samples['contact_planes']=limits
    assert max(abs(g) for item in limits for g in item['gaps_mm'])<.10,limits
    S.frame_set(456)
    lib=bpy.data.collections['12 | 图书馆 · 后主楼  /  Main library']
    graph=bpy.context.evaluated_depsgraph_get()
    trees=[];heights={}
    # Camera-facing rays begin 32 cm outside the stone plane. Ray hits on
    # the backing masonry must be distinguishable from reliefs and pins.
    center=Vector((5.84,297.98,12.46))
    for ob in lib.all_objects:
        if ob.type!='MESH' or ob.hide_render:continue
        bb=[ob.matrix_world@Vector(p) for p in ob.bound_box]
        bounds=np.array(bb)
        if '北门 / ' in ob.name and any(key in ob.name for key in ('校徽','卷边与字壳','贴墙垫片')):
            ys=world(ob)[:,1]-center[1]
            heights[ob.name]=[round(float(ys.min()),5),round(float(ys.max()),5)]
        if np.any(bounds.max(axis=0)<np.array(center)-[1.38,.12,1.38]) or np.any(bounds.min(axis=0)>np.array(center)+[1.38,.32,1.38]):continue
        inv=ob.matrix_world.inverted()
        trees.append((BVHTree.FromObject(ob,graph),inv,inv.to_3x3()@Vector((0,-1,0)),ob.name))
    print('WALL',len(trees),heights,flush=True)
    assert len(trees)<100
    seen={};openings=0;visible=0;missed=0
    grid=np.linspace(-1.325,1.325,111)
    for xx in grid:
        for zz in grid:
            if xx**2+zz**2>1.325**2:continue
            origin=center+Vector((xx,.32,zz))
            near=.48;hit=''
            for bvh,mat,dr,n in trees:
                p,normal,idx,dist=bvh.ray_cast(mat@origin,dr,.49)
                if p is not None and dist<near:near=dist;hit=n
            seen[hit]=seen.get(hit,0)+1
            if near>.306:openings+=1
            if not hit:missed+=1
            elif near>.306:visible+=1
    samples['library']=dict(centroid=list(center),component_extents_m=heights,visible_wall_rays=visible,no_hit=missed,
        sampled_open_fraction=round(openings/sum(seen.values()),5),total_rays=sum(seen.values()),hits=seen)
    print('BADGE',samples['library'],flush=True)
    (directory/'profiles.json').write_text(json.dumps(samples,indent=2,ensure_ascii=False),encoding='utf8')
    assert .53<samples['library']['sampled_open_fraction']<.84 and visible>5000 and missed<300
    assert len(heights)==4,heights
    print('SECTIONS PASS',flush=True)
# Front, raking and reverse angles. The actual lens, sun and occluders are retained.
views=[
 (65,(-37.35,11.6,7.97),(-43.17,11.6,8.35),33,10),
 (65,(-41.25,14.11,7.85),(-43.15,11.72,7.62),67,13),
 (65,(-41.82,8.63,8.12),(-43.27,10.29,7.54),61,10),
 (205,(-240.,217.21,5.58),(-240.,226.04,6.29),54,10),
 (205,(-236.37,224.80,5.97),(-238.41,226.,6.28),56,13),
 (205,(-235.52,224.24,5.28),(-238.47,226.05,6.22),45,10),
 (456,(5.84,303.19,12.46),(5.84,298.05,12.46),35,10),
 (456,(2.6,300.9,12.05),(5.84,298.05,12.46),29,10),
 (456,(-.25,299.99,11.89),(2.19,298.065,12.43),38,13),
 (456,(-.14,298.79,11.58),(1.12,298.05,11.66),65,15),
 (456,(0.,319.02,11.96),(0.,298.1,12.46),47,10),
 (1128,(-6,105.3,1.0),(0,116.0,1.6),38,10),
 (205,(-237.505,226.038,6.78),(-238.714,226.181,6.842),90,13),
 (205,(-237.32,226.325,5.683),(-238.723,226.32,5.74),172,15),
 (65,(-38.27,12.5,6.1),(-43.50,11.51,9.27),58,11),
 (456,(-6.38,313.,8.65),(.3,298.1,12.44),31,8),
]
def photograph():
    optix()
    cam=add('Section camera',bpy.data.cameras.new('Section camera'),S.collection)
    cam.data.clip_end=4800;cam.data.clip_start=.014;cam.data.dof.use_dof=True
    S.render.resolution_percentage=50
    S.cycles.samples=22;S.cycles.use_adaptive_sampling=False
    S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=98
    S.render.use_motion_blur=False;S.render.use_persistent_data=True
    for mk in list(S.timeline_markers):S.timeline_markers.remove(mk)
    S.camera=cam
    for j in [int(i) for i in args[1:]] or range(1,len(views)+1):
        fr,p,v,mm,f=views[j-1]
        S.frame_set(fr);S.camera=cam
        cam.location=p;cam.rotation_euler=(Vector(v)-Vector(p)).to_track_quat('-Z','Y').to_euler()
        cam.data.dof.focus_distance=(Vector(v)-Vector(p)).length
        cam.data.dof.aperture_fstop=f;cam.data.lens=mm
        S.render.filepath=str(directory/('%02d.jpg'%j))
        # A small in-gap inspection light, solely for build checks 13–14.
        # Never present in the film, the stored scene or the other cameras.
        light=None
        if j in (13,14):
            cam.data.dof.use_dof=False
            light=add('Inspection only',bpy.data.lights.new('Bracket inspection','AREA'),S.collection)
            light.location=cam.location.lerp(Vector(v),.69)
            light.rotation_euler=cam.rotation_euler
            light.data.shape='DISK'
            light.data.size=.051 if j==13 else .027
            light.data.energy=8.5 if j==13 else 5.1
        bpy.ops.render.render(write_still=True)
        if light is not None:
            bpy.data.objects.remove(light,do_unlink=True)
            cam.data.dof.use_dof=True
    (directory/'angles.json').write_text(json.dumps(views,indent=1),encoding='utf8')
check()
if args[1:]!=['0']:photograph()
