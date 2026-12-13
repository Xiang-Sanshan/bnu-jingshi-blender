"""A finer upper crown for the eastern Himalayan cedar.

Read the existing deodar's bent axes and reconstruct its hanging sprays. The
same woody armature and material palette are preserved. Each new terminal
shoot carries a wind pivot, independent of camera, azimuth and render engine.
"""
import bpy
import numpy as np

KEY='cedar_fine'

def _unit(v):
    return v / np.maximum(1.e-9,np.linalg.norm(v,axis=-1,keepdims=True))

def _frame(v,angle):
    a=_unit(v)
    x=_unit(np.stack((-a[:,1],a[:,0],np.zeros(len(v))),axis=1))
    y=np.cross(a,x)
    c=np.cos(angle[:,None]);s=np.sin(angle[:,None])
    return a,x*c+y*s,y*c-x*s

def _splay(source,limit):
    # trees.Batch.commit records ranges of individual sprays, including the
    # two joined, bent sections that carry each fan of eleven terminal shoots.
    me=source.data
    data=np.empty((len(me.vertices),3),'f')
    me.vertices.foreach_get('co',data.ravel())
    slot=np.empty(len(me.polygons),'i')
    me.polygons.foreach_get('material_index',slot)
    ranges=np.asarray(source['petioles']).reshape(-1,3)
    of0,n0,_=next(a for a in ranges if a[2]==3)
    of1,n1,_=next(a for a in ranges if a[2]==4)
    twig=data[of1:of1+4*n1].reshape(-1,2,4,3)
    root,elbow,end=twig[:,0,0],twig[:,0,2],twig[:,1,2]
    n=len(root);k=n0//n
    fans=data[of0:of0+3*n0].reshape(n,k,3,3)
    leafaxis=fans[:,:,1]-.5*(fans[:,:,0]+fans[:,:,2])
    tone=slot[n0:].reshape(n,4)[:,0]
    fan_tone=slot[:n0].reshape(n,k)
    rnd=np.random.default_rng(190246)
    u=rnd.uniform
    # Variable resolution follows the open crown. All directions receive the
    # same level of detail at a given height, including the reverse side.
    levels=np.clip((root[:,2]-9.42)/.83,0.,1.)
    finesse=levels*levels*(3-2*levels)
    crown=20
    primary=16
    budget=(limit-primary*n)//crown
    ids=np.arange(n)
    # Progressive, well-spaced attachments along the old sprays. A branch
    # receives its first few terminal forks before its neighbours fill out.
    order=np.argsort((np.arange(k)*.61803398875+.36)%1)
    rank=np.empty(k,dtype='i')
    rank[order]=np.arange(k)
    jitter=u(-.21,.21,(n,k))
    score=(finesse[:,None]+.012)/(rank[None,:]+.61+jitter)
    chosen=np.argpartition(-score.ravel(),budget)[:budget]
    row,col=np.unravel_index(chosen,score.shape)
    # The backbone has six points, including the exact root, elbow and tip.
    # Adjacent radial clusters interleave to form a broken, drooping outline.
    v0=np.empty((n,primary,3),'f')
    v0[:,0]=root
    v0[:,1]=root+.49*(elbow-root)
    v0[:,2]=elbow
    v0[:,3]=elbow+.328*(end-elbow)
    v0[:,4]=elbow+.682*(end-elbow)
    v0[:,5]=end
    direction,cross,up=_frame(end-root,u(-1.51,1.51,n))
    axis_len=np.linalg.norm(end-root,axis=1)
    spread=(.083-.061*finesse)*u(.801,1.106,n)
    p_faces=[];p_slots=[]
    for j in range(5):
        a=.72*j+u(-.275,.275,n)
        d=cross*np.cos(a[:,None])+up*np.sin(a[:,None])
        for side in (-1,1):
            index=6+2*j+int(side>0)
            # Narrow the high branchlets into the carrier stem of the finer twigs.
            offset=side*spread*(1.-.074*j)*u(.69,1.24,n)
            reach=axis_len*(.142-.014*j)*u(.51,1.32,n)
            v0[:,index]=v0[:,j+1]+d*offset[:,None]+direction*reach[:,None]
            p_faces.append((j,index,j+1) if side<0 else (j,j+1,index))
            p_slots.append(np.clip(tone+rnd.integers(-1,2,n),0,5))
    f0=np.asarray(p_faces,'i')[None,:,:]+ids[:,None,None].astype('i')*primary
    # Give every new shoot a central taper and paired, offset needle bundles.
    # No large triangular fan from the original foliage survives.
    m=len(row)
    base=(fans[row,col,0]+fans[row,col,2])*.5
    vec=leafaxis[row,col]
    fwd,lat,normal=_frame(vec,u(-1.48,1.48,m))
    radius=u(.0042,.0093,m)
    size=np.linalg.norm(vec,axis=1)
    brush_tone=fan_tone[row,col]
    v1=np.empty((m,crown,3),'f')
    v1[:,0]=base
    v1[:,10]=base+vec
    shoot_faces=[];shoot_slots=[]
    def face(v,shade):
        shoot_faces.append(v)
        shoot_slots.append(np.clip(brush_tone+shade,0,5))
    for j in range(4):
        t=(.132,.364,.594,.805)[j]
        rail=base+vec*t+normal*(size*(.081*np.sin(np.pi*t)))[:,None]
        spin=u(-.33,.33,m)+j*.63
        d=lat*np.cos(spin[:,None])+normal*np.sin(spin[:,None])
        b=normal*np.cos(spin[:,None])-lat*np.sin(spin[:,None])
        l=1+2*j;r=l+1
        w=radius*(1.056-.57*t)
        v1[:,l]=rail-w[:,None]*d
        v1[:,r]=rail+w[:,None]*d
        if j==0:face((0,r,l),-1)
        else:
            face((l-2,l-1,l),-1)
            face((l-1,r,l),0)
        for side in (-1,1):
            i=11+j*2+int(side>0)
            reach=u(.032,.073,m)*(1.-.193*t)
            outward=u(.026,.056,m)*(1.-.28*t)
            v1[:,i]=rail+fwd*reach[:,None]+side*b*outward[:,None]+d*u(-.019,.019,(m,1))
            face((l,r,i) if side==1 else (r,l,i),rnd.integers(-1,2,m))
    # Two different lengths on the terminal spur avoid a regular sawtooth edge.
    v1[:,9]=base+vec*.975+lat*u(.014,.036,(m,1))
    v1[:,19]=base+vec*1.047-lat*u(.018,.036,(m,1))
    face((7,8,10),0)
    face((7,8,9),1)
    face((8,7,19),rnd.integers(0,2,m))
    f1=np.asarray(shoot_faces,'i')[None,:,:]+np.arange(m,dtype='i')[:,None,None]*crown+primary*n
    points=np.concatenate((v0.reshape(-1,3),v1.reshape(-1,3)))
    triangles=np.concatenate((f0.reshape(-1,3),f1.reshape(-1,3)))
    shades=np.concatenate((np.asarray(p_slots,'i').T.ravel(),np.asarray(shoot_slots,'i').T.ravel()))
    return points,triangles,shades,[primary*n,m,crown]

def create(lib):
    assets=lib['ASSETS']
    if KEY in assets:return assets[KEY]
    template=assets['cedar']
    wood=next(o for o in template.objects if 'petioles' not in o)
    leaves=next(o for o in template.objects if 'petioles' in o)
    pts,faces,slots,pivots=_splay(leaves,150000-len(wood.data.vertices))
    c=bpy.data.collections.new('BNU • '+KEY)
    hull=wood.copy();hull.data=wood.data.copy()
    hull.name='BNU | Wood | '+KEY
    hull.data.name=hull.name
    c.objects.link(hull)
    mesh=bpy.data.meshes.new('BNU | Leaves | '+KEY)
    for material in leaves.data.materials:mesh.materials.append(material)
    mesh.vertices.add(len(pts));mesh.vertices.foreach_set('co',pts.ravel())
    mesh.loops.add(faces.size);mesh.loops.foreach_set('vertex_index',faces.ravel())
    mesh.polygons.add(len(faces))
    mesh.polygons.foreach_set('loop_start',np.arange(0,faces.size,3,dtype='i'))
    mesh.polygons.foreach_set('material_index',slots)
    mesh.update(calc_edges=True)
    o=bpy.data.objects.new(mesh.name,mesh)
    o['petioles']=pivots
    o['seed']=190246
    c.objects.link(o)
    lib['SIZES'][KEY]=lib['SIZES']['cedar']
    h,d=lib['SIZES'][KEY]
    c['mature_height_m']=h;c['spread_m']=d
    c['triangles']=len(hull.data.polygons)+len(faces)
    c['vertices']=len(hull.data.vertices)+len(pts)
    c['terminal_shoots']=pivots[1]
    lib.setdefault('TRIS',{})[KEY]=c['triangles']
    assets[KEY]=c
    return c
