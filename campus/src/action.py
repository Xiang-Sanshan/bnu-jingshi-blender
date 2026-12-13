"""Wind-driven, baked PBD cloth. See flag_bake.py for the optional CPU rebake."""
from base import *
from plaza import FY
import numpy as np

def satin():
    # The printed field uses the undeformed 30 x 20 drafting grid. Its
    # coordinates follow the weave, including the small stars' orientations.
    m=flat('旗面 • 朱红涤纶','cd1815',.614)
    w,h=2304,1536
    x=(np.arange(w,dtype='f')[None,:]+.5)*30/w
    y=(np.arange(h,dtype='f')[:,None]+.5)*20/h
    im=np.ones((h,w,4),'f');im[:,:,:3]=(.743,.0085,.0059)
    for a,b,r in [(5,15,3),(10,18,1),(12,16,1),(12,13,1),(10,11,1)]:
        phi=pi/2 if r==3 else atan2(15-b,5-a)
        th=np.abs((np.arctan2(y-b,x-a)-phi+pi/5)%(2*pi/5)-pi/5)
        keep=np.hypot(x-a,y-b)*np.cos(.4*pi-th)<=r*cos(.4*pi)
        im[keep,:3]=(1,.698,.027)
    # Folded double seam, long-stitch top thread and pucker shadows. These
    # are in flag space rather than screen space and stay attached in motion.
    d=np.minimum(y,np.minimum(20-y,30-x))
    collar=x<.173
    im[:,collar[0],:3]=(.778,.726,.632)
    tone=np.where(d<.178,.787,1.)*np.where((x>=.173)&(x<.244),.77,1.)
    for width in (.042,.141):
        line=np.abs(d-width)
        tone*=1.-.183*np.exp(-(line/.016)**2)
        tone+=.264*(line<.008)*(((x+y)*21.41)%1.<.596)
    im[:,:,:3]*=tone[:,:,None]
    tex=bpy.data.images.new('五星旗 • 织标与边缝',width=w,height=h,alpha=True,float_buffer=False)
    tex.colorspace_settings.name='Non-Color'
    tex.pixels.foreach_set(im.ravel());tex.update();tex.pack()
    nt=m.node_tree
    uv=node(nt,'ShaderNodeTexCoord',-1440,150).outputs['UV']
    pic=node(nt,'ShaderNodeTexImage',-791,503);pic.image=tex;pic.extension='EXTEND'
    seti(nt,pic,'Vector',uv)
    # Physically small weave relief at high magnification, with larger
    # irregularities from the finish of dyed filament.
    v=node(nt,'ShaderNodeVectorMath',-1150,-40,operation='MULTIPLY')
    seti(nt,v,0,uv);seti(nt,v,1,(2.88,1.92,1))
    fine=node(nt,'ShaderNodeTexNoise',-851,61)
    seti(nt,fine,'Vector',v.outputs[0]);seti(nt,fine,'Scale',158.)
    seti(nt,fine,'Detail',2.1);seti(nt,fine,'Roughness',.638)
    threads=[]
    for j,axis in enumerate(('X','Y')):
        q=node(nt,'ShaderNodeTexWave',-863,-331-371*j)
        q.bands_direction=axis
        seti(nt,q,'Vector',v.outputs[0]);seti(nt,q,'Scale',526.+168*j)
        seti(nt,q,'Distortion',.37);seti(nt,q,'Detail Scale',46.)
        threads.append(q.outputs['Fac'])
    warp=mix(nt,threads[0],threads[1],.46,'MULTIPLY',-556,-501)
    height=mix(nt,fine.outputs['Fac'],warp,.46,'MIX',-328,-421)
    bump=node(nt,'ShaderNodeBump',-107,-414)
    seti(nt,bump,'Height',height);seti(nt,bump,'Strength',.337);seti(nt,bump,'Distance',.000214)
    tint=mix(nt,pic.outputs[0],fine.outputs['Fac'],.106,'MULTIPLY',-421,390)
    p=nt.nodes.get('Principled BSDF');p.location=(216,311)
    seti(nt,p,'Base Color',tint);seti(nt,p,'Sheen Weight',.168)
    seti(nt,p,'Sheen Roughness',.582);seti(nt,p,'Specular IOR Level',.273)
    seti(nt,p,'Normal',bump.outputs[0])
    light=node(nt,'ShaderNodeBsdfTranslucent',217,-467)
    seti(nt,light,0,tint);seti(nt,light,'Normal',bump.outputs[0])
    blend=node(nt,'ShaderNodeMixShader',562,30)
    seti(nt,blend,0,.204);seti(nt,blend,1,p.outputs[0]);seti(nt,blend,2,light.outputs[0])
    out=nt.nodes.get('Material Output');out.location=(812,30);seti(nt,out,0,blend.outputs[0])
    return m

def flag(c,origin=(0,FY,0),scale=1.,label='京师广场'):
    main=scale==1.
    path=ROOT/'assets'/'flag_motion.npz'
    if not path.is_file():
        raise FileNotFoundError('Recreate flag_motion.npz using python -B src/flag_bake.py')
    with np.load(path,allow_pickle=False) as f:
        data=np.cumsum(f['main' if main else 'sports'],axis=2,dtype=np.int16)
    count,h,w,_=data.shape
    stride=1 if main else 2
    idx=np.arange(w*h).reshape(h,w)
    u,v=np.meshgrid(np.linspace(0,1,w),np.linspace(0,1,h))
    uv=np.column_stack((u.ravel(),v.ravel()))
    faces=[(i,i+1,i+1+w,i+w) for i in range(w*(h-1)) if i%w!=w-1]
    # The fly and both long edges turn back over the base fabric. Two
    # extra vertex rings give a rounded lip and a lifted return edge.
    outer=np.r_[idx[0],idx[1:,-1],idx[-1,-2::-1]]
    inner=np.r_[idx[1],idx[1:,-2],idx[-2,-2::-1]]
    inner[w-1]=idx[1,-2];inner[w+h-2]=idx[-2,-2]
    base=w*h;n=len(outer)
    back1=base+np.arange(n)
    back2=back1+n
    for edge,turn in ((outer,back1),(back1,back2)):
        faces.extend((int(edge[j]),int(edge[j+1]),int(turn[j+1]),int(turn[j])) for j in range(n-1))
    hem=.0152/(2.88/(w-1))
    uv=np.concatenate((uv,uv[outer],uv[outer]*(1-hem)+uv[inner]*hem))
    def pose(j):
        p=data[j].astype('f').reshape(-1,3)*.0001
        p[:,2]+=16.58
        q=p[outer];pull=p[inner]-q
        tangent=np.gradient(q,axis=0)
        normal=np.cross(tangent,pull)
        normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1.e-9)
        rim=q-pull*.032+.0013*normal
        edge=q+pull*hem+.0016*normal
        return np.concatenate((p,rim,edge))
    g=Geo(label+' | 旗绸 • 迎风',c)
    sm=bpy.data.materials.get('旗面 • 朱红涤纶') or satin()
    g.mesh(pose(0).tolist(),faces,sm,True)
    o=g.get();o.location=origin;o.scale=(scale,)*3
    layer=o.data.uv_layers.new(name='旗帜 • 未变形')
    for q in o.data.loops:layer.data[q.index].uv=uv[q.vertex_index]
    b=o.shape_key_add(name='Tension',from_mix=False)
    b.interpolation='KEY_CATMULL_ROM'
    keys=o.data.shape_keys;keys.use_relative=False
    for j in range(1,count):
        key=o.shape_key_add(name='Flow %04d'%j,from_mix=False)
        key.data.foreach_set('co',pose(j).ravel())
        key.interpolation='KEY_CATMULL_ROM'
    for j in (0,count-1):
        keys.eval_time=keys.key_blocks[j].frame
        keys.keyframe_insert('eval_time',frame=stride*j-2)
    for cv in keys.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for p in cv.keyframe_points:p.interpolation='LINEAR'
    o['Fabric']='96 Hz driven PBD • %d Hz geometry • warp/weft, shear, pressure and hem'%(24//stride)
    o['Rebake']='src/flag_bake.py + src/flag_dynamics.cpp + src/wind.py'
    return o

def stadium(x,y):
    c=group('16b | 东田径场 • 旗台')
    m=flat('跑道旗杆 • 钢','abb4b6',.26,.85);g=Geo('东场 • 天际线',c)
    g.rod((x,y,.36),(x,y,13.78),.109,m,24,.052)
    g.rod((x+.063,y,.36),(x+.063,y,13.66),.007,m,6)
    g.rod((x,y,13.78),(x,y,13.96),.084,m,12,.04)
    g.get()
    return flag(c,(x,y,.31),.752,'东操场')

def create():
    c=group('06a | 升旗台 • 行波与织物')
    stone1=stone('汉白玉 • 升旗台','ede5d9',.44,46,.23,.002)
    stone2=stone('汉白玉 • 踏步','dbd4c9',.5,14,.25,.003)
    steel=flat('旗杆 • 拉丝','bcc1bf',.26,.78)
    gold=flat('球顶 • 铜','dcac5c',.31,.72)
    g=Geo('汉白玉旗台 • 栏板与望柱',c)
    for j in range(6):
        g.box(0,FY,.076+j*.145,6.55-.58*j,6.53-.57*j,.149,stone2 if j%2 else stone1)
    for s in (-1,1):
        for x in (-2.16,2.16):
            for j in range(6):
                g.box(x*(1.18-.066*j),FY+s*(3.08-j*.312),.22+j*.073,.36,.34,.44+j*.146,stone1)
        for j in range(7):
            x=s*1.73;y=FY-1.75+j*.58
            g.box(x,y,1.325,.16,.159,1.04,stone1)
            g.box(x,y,1.77,.21,.21,.125,stone2)
            g.rod((x,y,1.78),(x,y,1.95),.128,stone1,12,.072)
            if j<6:
                g.box(x,y+.29,1.23,.125,.53,.51,stone2)
                g.box(x,y+.29,1.56,.15,.53,.11,stone1)
    g.box(0,FY,1.,.96,.96,.37,stone1)
    g.get(.013)
    g=Geo('国旗杆 | 拉索、旗绳',c)
    g.rod((0,FY,1.05),(0,FY,17.83),.128,steel,32,.067)
    for j in range(5):
        z=17.82+.16*j/5
        g.rod((0,FY,z),(0,FY,z+.032),.109*sin((j+.44)*pi/5),gold,24,.109*sin((j+.96)*pi/5))
    for s in (-1,1):
        g.rod((s*.15,FY,1.6),(s*.083,FY,17.72),.007,stone1,6)
        g.rod((0,FY,15.62 if s<0 else 17.54),(.15,FY,15.62 if s<0 else 17.54),.019,steel,8)
    g.get()
    flag(c)
