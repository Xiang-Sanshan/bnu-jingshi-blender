"""Space-time wind and mass-spring response. Time is in seconds from frame one."""
from math import sin, cos, pi, tau, exp, sqrt
import numpy as np

def gust(t,x=0.,y=0.,z=6.):
    # A coherent weather envelope, a shared front advected ENE and finer shear eddies.
    phase=t-(x+.17*y)/6.4
    broad=t-.015*x+.009*y
    puff=.49+.112*sin(1.104*broad-.8)+.077*sin(.591*broad+.2)+.129*sin(1.88*phase+.13*z)+.087*cos(3.05*phase+.062*y)+.052*sin(5.49*phase-.31*z+.17*y)
    # Three longer pulses crossing the square
    for u in (2.84,18.4,42.3,52.85):
        q=(t-u-.041*x-.007*y)*.85
        if abs(q)<3.:puff+=.225*exp(-q*q)
    return min(.985,max(.105,puff))
def direction(t,x=0.,y=0.):
    t=t-.052*x-.016*y
    return .165+.116*sin(1.39*t)+.062*cos(.7*t+1.93)+.046*sin(3.4*t-1.21)
def pressure(t,x=0.,y=0.,z=8.):
    return (0.32+gust(t,x,y,z))**2 * (max(0.2,z)/10.)**.32
def oscillator(x,y,z,hz,damping,frames=1440):
    # Integrate a forced, damped oscillator with pre-roll and four substeps per frame.
    k=tau*hz
    p=pressure(-3,x,y,z);v=0.
    q=np.zeros(frames+12)
    for j in range(-72,frames+8):
        forcing=pressure(j/24.,x,y,z)
        for i in range(4):
            v+=((forcing-p)*k*k-2*k*damping*v)/96.
            p+=v/96.
        if j>=-3:q[j+3]=p
    return q

def samples(owner,prop,frames,values,index=None):
    """Allocate one key, bulk-write the rest. Interpolated native Blender curves survive reload."""
    first=int(frames[0])
    kwargs={'frame':first}
    if index is not None:kwargs['index']=index
    owner.keyframe_insert(prop,**kwargs)
    action=owner.id_data.animation_data.action
    fcs=action.layers[0].strips[0].channelbags[0].fcurves
    fc=fcs.find(owner.path_from_id(prop),index=index or 0)
    fc.keyframe_points.add(len(frames)-1)
    fc.keyframe_points.foreach_set('co',np.column_stack((frames,values)).astype('f').ravel())
    fc.update()
    return action

def deform(obj,name,h,d,phi,seed):
    """Keep a common smooth displacement field on wood and foliage. Petioles are pivots."""
    if not obj.data.vertices or obj.data.shape_keys:return
    p=np.empty((len(obj.data.vertices),3),'f')
    obj.data.vertices.foreach_get('co',p.ravel())
    x,y,z=p.T
    tall=h>=3.
    bare=(.326 if name=="lotus" else (.12*h if tall else .012))
    root=np.clip((z-bare)/(h-bare),0,1.17)
    radial=np.minimum(1.1,np.sqrt(x*x+y*y)/(d*.5))
    flex=np.minimum(root*7,1.)*radial**1.9
    pitch=h*(.0115 if tall else (.036 if name in ('hedge','shrub') else .142))
    if name.startswith(('cedar','pine','cypress')):pitch*=.72
    obj.shape_key_add(name='Rest | 无风',from_mix=False)
    def pose(title,delta,fr,values):
        key=obj.shape_key_add(name=title,from_mix=False)
        key.slider_min=-1.25;key.slider_max=1.25
        key.data.foreach_set('co',(p+delta).astype('f').ravel())
        samples(key,'value',fr,values)
    # Tip response is quicker and greater than that of the trunk. Rotated instances
    # carry the broad displacement separately in world space (see sway()).
    loc=(x*1.78-y*1.12+z*.85)*(7./h)+phi
    fr=np.arange(-5,1449,3,dtype='f');t=(fr-1)/24
    envelope=np.array([.40+.77*gust(a,0,0,h) for a in t])
    for k in (0,1):
        amp=pitch*((.41*root**1.5+.83*flex) if k==0 else (.18*root+.46*flex))
        phase=loc*(.52+1.12*k)+phi*k
        delta=amp[:,None]*np.stack((np.sin(phase+1.2),np.cos(phase*.87),.57*np.cos(phase*.84+1.3)),axis=1)
        f=(.73+.087*sin(phi))*((1. if tall else 1.4)+1.29*k)
        a=tau*f*t+.42*np.sin(t*2.9+phi)+phi+k
        v=(.58*np.sin(a)+.31*np.sin(a*.81+2.3)+.11*np.cos(a*1.29+.7))*envelope
        pose(('枝梢 | bend','花序 | eddy')[k],delta,fr,v)
    if obj.get('petioles') is not None:
        # Each blade rotates about its own anchored base, with separate turbulence phases.
        fr=np.arange(-3,1447,2,dtype='f');t=(fr-1)/24
        env=np.array([.42+.88*gust(a,0,0,h) for a in t])
        delta=np.zeros_like(p)
        for k in range(2):
            delta.fill(0)
            for ofs,n,m in np.array(obj['petioles']).reshape(-1,3):
                pts=p[ofs:ofs+n*m].reshape(n,m,3)
                b=(pts[:,0] if m!=3 else (pts[:,0]+pts[:,-1])*.5)
                v=pts-b[:,None,:]
                f=np.sin(b@np.array([6.7+4.1*k,-3.2,4.5-5*k],dtype='f')+seed+np.arange(n)*(.55+k*2.16))
                # Rotation axis almost transverse to blade.
                direction=v[:,m//2,:]
                axis=np.column_stack((direction[:,1],-direction[:,0],direction[:,1]*.41+direction[:,0]*.47))
                axis/=np.maximum(.001,np.linalg.norm(axis,axis=1,keepdims=True))
                angle=(.36 if m!=3 else .21)*f
                rot=np.cross(axis[:,None,:],v)
                delta[ofs:ofs+n*m]=(rot*np.sin(angle)[:,None,None]).reshape(-1,3)
            q=(2.2+k*1.02+.16*cos(phi))*tau*t+phi+1.3*k+.56*np.sin(4.2*t+phi)
            pose('叶柄 | flutter '+str(k+1),delta,fr,env*(.74*np.sin(q)+.26*np.sin(.54*q-1.5)))
    obj.data.shape_keys.name='Breeze • '+obj.name
    obj.data.shape_keys.animation_data.action.name=obj.data.shape_keys.name
    obj.data.update()

def sway(lib):
    import bpy
    import random
    from mathutils import Euler
    cells={}
    alltrees={c:k for k,c in lib['ASSETS'].items()}
    for i,(name,col) in enumerate(lib['ASSETS'].items()):
        if not col.users:continue
        h,d=lib['SIZES'][name];phi=i*2.399
        for o in col.objects:deform(o,name,h,d,phi,i)
    count=0
    for o in bpy.context.scene.objects:
        if o.instance_collection not in alltrees:continue
        name=alltrees[o.instance_collection]
        h=lib['SIZES'][name][0]*o.scale.z
        if h<2:continue
        x,y,z=o.location
        # Keep a dense grid where the wind is seen against the flag, and coarser cells outside.
        cell=23 if name.endswith('_far') else 5
        ix=round(x/cell)*cell;iy=round(y/cell)*cell
        needle=name.startswith(('cedar','pine','cypress'))
        bank=(ix,iy,needle)
        o.rotation_mode='ZYX'
        count+=1
        if bank in cells:
            o.animation_data_create()
            o.animation_data.action=cells[bank]
            o.animation_data.action_slot=cells[bank].slots[0]
            continue
        a=cos(ix*.39-iy*.33)
        response=oscillator(ix,iy,10,.49+.089*a,.38+.07*a)
        fr=np.arange(-2,1448,5)
        theta=np.array([direction((j-1)/24-.19,ix,iy) for j in fr])
        # rotation order ZYX applies X and Y after each tree's own varied azimuth
        tilt=(.011 if needle else .021)*response[fr+2]
        samples(o,'rotation_euler',fr,-tilt*np.sin(theta),0)
        act=samples(o,'rotation_euler',fr,tilt*np.cos(theta),1)
        act.name='风场 %i,%i | '%(ix,iy)+('松柏' if needle else '阔叶')
        cells[bank]=act
    turf=bpy.data.collections.get('Bent grass | 2 m')
    if turf:
        for ob in turf.objects:deform(ob,'grass',.096,2.,.82,211)
    print('WIND',count,'trees',len(cells),'response curves',flush=True)
    bpy.context.scene['wind_field']='ENE / mean wind bearing 9.45° north of east, 6.4 m/s gust advection, damped spring response, petiole flutter'
