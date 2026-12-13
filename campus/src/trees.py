"""Jingshi Square | summer canopy and planted beds, modelled in metres.

runpy.run_path returns ASSETS (unlinked, instanceable collections) and SIZES
(nominal mature height and crown spread). No import/export, operator or
active-scene dependencies. The foliage is actual geometry, no camera-facing
surfaces. Far crowns use broader leaf groups on reduced branch systems.
"""
import math
import random
from math import tau, sin, cos, pi, sqrt

import bpy
import numpy as np
from mathutils import Vector as V


ASSETS, SIZES, TRIS = {}, {}, {}
_rng = random.Random(193109)
u, rr, pick, chance = _rng.uniform, _rng.randint, _rng.choice, _rng.random
Z, X = V((0, 0, 1)), V((1, 0, 0))
MATERIALS = {}

def _veins():
    """Paint the anatomy of a blade into three scalar channels. The UV follows
    every individual leaflet, including the deformed, backlit ones."""
    im=bpy.data.images.get('Botany • Venation')
    if im is not None:return im
    n=256
    x,y=np.meshgrid((np.arange(n)+.5)/n,(np.arange(n)+.5)/n)
    b=(y-.5)*2
    w=np.abs(b)
    mid=np.exp(-(w/(.032-.018*x))**2)
    path=x-.125*w-.067*w*w+.008*np.sin(x*35+b*6)+np.sign(b)*.021
    vein=np.exp(-((np.mod(path*6.8+.5,1.)-.5)/.046)**2)*(1.-w*.52)
    net=np.exp(-((np.mod(path*21.+.5+b*5.4,1.)-.5)/.075)**2)
    fleck=np.sin(x*75+np.sin(b*31)*3)*np.cos(y*41+x*16)
    ridge=.56*mid+.25*vein+.061*net
    pixels=np.stack([.39+.125*x+.161*w+.047*fleck+.51*ridge,
                     .222+.101*w+.033*fleck+.055*x-.191*ridge,
                     .162+ridge+.084*fleck+.045*np.sin(x*37-b*7),np.ones_like(x)],axis=-1)
    im=bpy.data.images.new('Botany • Venation',n,n,alpha=True)
    im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(np.clip(pixels,0,1).astype('f').ravel())
    im.update();im.pack()
    return im


def radial(a, h=0):
    return V((cos(a), sin(a), h))


def jitter(a, b=None):
    b = a if b is None else b
    return V((u(-a, a), u(-a, a), u(-b, b)))


def sample(path, t):
    v = min(.99999999, max(0., t)) * (len(path) - 1)
    return path[int(v)].lerp(path[int(v) + 1], v - int(v))


def bent(a, b, offset, steps=4, shake=.01):
    p = [a]
    for i in range(1, steps):
        t = i / steps
        p.append(a.lerp(b, t) + offset * (4*t*(1-t)) + jitter(shake))
    return p + [b]


def material(label, rgb, trans=0., rough=.63, bark=False):
    if label in MATERIALS:
        return MATERIALS[label]
    blade=label.startswith(('Pin oak','Maple','Box and spindle'))
    if blade:rgb=(rgb[0]*1.028,rgb[1]*.93,rgb[2]*1.205)
    m = bpy.data.materials.new("BNU | Botany | " + label)
    m.use_nodes = True
    m.diffuse_color = (*rgb, 1.)
    m.roughness = rough
    tree = m.node_tree
    wire = tree.links.new
    def node(t, x, y):
        n = tree.nodes.new('ShaderNode' + t)
        n.location = x, y
        return n
    p = tree.nodes.get("Principled BSDF")
    p.location = (-100, 120)
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Specular IOR Level"].default_value = .28 if trans else .4
    out = tree.nodes.get("Material Output")
    out.location = (500, 120)
    if trans:
        bs = node('BsdfTranslucent', -100, -310)
        bs.inputs[0].default_value = (*(min(1, f * k) for f,k in zip(rgb, (1.42,1.23,.95))), 1)
        mix = node('MixShader', 235, 120)
        mix.inputs[0].default_value = trans
        wire(p.outputs[0], mix.inputs[1])
        wire(bs.outputs[0], mix.inputs[2])
        wire(mix.outputs[0], out.inputs[0])
        m['leaf_transmission'] = trans
        if blade:
            tex=node('TexImage',-1160,170)
            tex.image=_veins();tex.extension='EXTEND'
            ch=node('SeparateColor',-898,170)
            wire(tex.outputs['Color'],ch.inputs[0])
            variation=node('MixRGB',-586,208)
            variation.inputs[1].default_value=(rgb[0]*.47,rgb[1]*.6,rgb[2]*.62,1.)
            variation.inputs[2].default_value=(rgb[0]*1.63,rgb[1]*1.41,rgb[2]*1.39,1.)
            wire(ch.outputs[0],variation.inputs[0])
            wire(variation.outputs[0],p.inputs['Base Color'])
            wire(ch.outputs[1],mix.inputs[0])
            scatter=node('MixRGB',-567,-271)
            scatter.inputs[1].default_value=(rgb[0]*.74,rgb[1]*.78,rgb[2]*.81,1.)
            scatter.inputs[2].default_value=(rgb[0]*2.41,rgb[1]*1.85,rgb[2]*1.28,1.)
            wire(ch.outputs[0],scatter.inputs[0]);wire(scatter.outputs[0],bs.inputs[0])
            ribs=node('Bump',-345,-44)
            ribs.inputs['Strength'].default_value=.51
            ribs.inputs['Distance'].default_value=.00032
            wire(ch.outputs[2],ribs.inputs['Height'])
            wire(ribs.outputs['Normal'],p.inputs['Normal'])
            wire(ribs.outputs['Normal'],bs.inputs['Normal'])
            p.inputs['Roughness'].default_value=.483
            p.inputs['Sheen Weight'].default_value=.047
        elif not label.startswith('Border petals'):
            # Cool shadow on a waxy conifer needle, warm low-intensity backlight.
            p.inputs['Roughness'].default_value=.513
            p.inputs['Sheen Weight'].default_value=.064
            mix.inputs[0].default_value=trans+.033
    if bark:
        tex = node("TexCoord", -1200, 140)
        scale = node("VectorMath", -980, 140)
        scale.operation = "MULTIPLY"
        scale.inputs[1].default_value = (1.65, 1.65, .29)
        wire(tex.outputs["Object"], scale.inputs[0])
        grain = node('TexNoise', -785, 140)
        grain.inputs['Scale'].default_value = 12
        grain.inputs['Detail'].default_value = 4.6
        grain.inputs['Roughness'].default_value = .71
        wire(scale.outputs[0], grain.inputs[0])
        ramp = node('ValToRGB', -557, 180)
        a,b = ramp.color_ramp.elements
        lime=label.startswith('Lime')
        a.position, b.position = .311, .723
        a.color = (.059,.042,.023,1.) if lime else (*(v*.163 for v in rgb),1.)
        b.color = (.673,.665,.608,1.) if lime else (*(min(1.,v*1.78) for v in rgb), 1.)
        mid=ramp.color_ramp.elements.new(.445 if lime else .459)
        mid.color=(.361,.348,.304,1.) if lime else (*(v*.704 for v in rgb),1.)
        wire(grain.outputs[0], ramp.inputs[0])
        # Break the straight wash line and darken the rain-stained lower bole.
        blot=node('TexNoise',-817,542)
        blot.inputs['Scale'].default_value=3.1;blot.inputs['Detail'].default_value=3.4
        wire(tex.outputs['Object'],blot.inputs[0])
        patches=node('MixRGB',-336,362)
        patches.blend_type='MULTIPLY'
        patches.inputs[0].default_value=.59
        wire(ramp.outputs[0],patches.inputs[1]);wire(blot.outputs['Fac'],patches.inputs[2])
        if lime:
            z=node('SeparateXYZ',-847,863)
            wire(tex.outputs['Object'],z.inputs[0])
            wet=node('MapRange',-622,865)
            wet.inputs[1].default_value=.005;wet.inputs[2].default_value=.367
            wet.inputs[3].default_value=.39;wet.inputs[4].default_value=1.
            wire(z.outputs[2],wet.inputs[0])
            base=node('MixRGB',-121,583)
            base.blend_type='MULTIPLY';base.inputs[0].default_value=1.
            wire(patches.outputs[0],base.inputs[1]);wire(wet.outputs[0],base.inputs[2])
            # An eroded, irregular wash line. Broad variation follows the
            # planting location, with finer brush wear locked to the bark.
            world=node('NewGeometry',-1601,1230)
            weather=node('TexNoise',-1390,1220)
            wire(world.outputs['Position'],weather.inputs[0])
            weather.inputs['Scale'].default_value=.39
            weather.inputs['Detail'].default_value=1.8
            threshold=node('MapRange',-1139,1290)
            threshold.inputs[1].default_value=.29;threshold.inputs[2].default_value=.707
            threshold.inputs[3].default_value=.663;threshold.inputs[4].default_value=.981
            wire(weather.outputs['Fac'],threshold.inputs[0])
            diff=node('Math',-877,1290);diff.operation='SUBTRACT'
            wire(threshold.outputs[0],diff.inputs[0]);wire(z.outputs[2],diff.inputs[1])
            stroke=node('Math',-663,1281);stroke.operation='MULTIPLY_ADD'
            wire(grain.outputs[0],stroke.inputs[0]);stroke.inputs[1].default_value=.428
            wire(diff.outputs[0],stroke.inputs[2])
            amount=node('MapRange',-454,1198)
            amount.inputs[1].default_value=.185;amount.inputs[2].default_value=.283
            amount.inputs[3].default_value=.02;amount.inputs[4].default_value=.86
            wire(stroke.outputs[0],amount.inputs[0])
            exposed=node('MixRGB',-151,984)
            wire(blot.outputs[0],exposed.inputs[0])
            exposed.inputs[1].default_value=(.025,.018,.01,1.)
            exposed.inputs[2].default_value=(.104,.071,.041,1.)
            limecoat=node('MixRGB',171,671)
            wire(amount.outputs[0],limecoat.inputs[0])
            wire(exposed.outputs[0],limecoat.inputs[1]);wire(base.outputs[0],limecoat.inputs[2])
            wire(limecoat.outputs[0],p.inputs['Base Color'])
        else:wire(patches.outputs[0],p.inputs['Base Color'])
        bump = node("Bump", -439, -159)
        bump.inputs["Strength"].default_value = .68
        bump.inputs["Distance"].default_value = .014
        wire(grain.outputs[0], bump.inputs["Height"])
        stipple=node('TexNoise',-707,-323)
        stipple.inputs['Scale'].default_value=84.
        stipple.inputs['Detail'].default_value=2.1
        wire(tex.outputs['Object'],stipple.inputs[0])
        fine=node('Bump',-256,-471)
        fine.inputs['Strength'].default_value=.53;fine.inputs['Distance'].default_value=.0031
        wire(stipple.outputs[0],fine.inputs['Height']);wire(bump.outputs[0],fine.inputs['Normal'])
        wire(fine.outputs[0], p.inputs["Normal"])
    MATERIALS[label] = m
    return m


def leaves(label, values, trans=.23):
    return [material(label + ' %02d' % (i+1), c, trans) for i,c in enumerate(values)]


WOOD = material('Rough umber bark', (.127,.094,.068), rough=.85, bark=True)
WHITE = material('Limewashed trunk', (.387,.374,.34), rough=.91, bark=True)
BOUGH = material('Second growth', (.096,.077,.043), rough=.81,bark=True)
STEM = material('Green stems', (.094,.17,.027))
OAK = leaves('Pin oak and scholar tree', [
    (.024,.072,.009),(.042,.122,.014),(.061,.171,.021),
    (.078,.204,.023),(.112,.251,.033),(.152,.277,.037)])
MAPLE = leaves('Maple and ash', [
    (.038,.078,.009),(.069,.145,.012),(.103,.191,.021),
    (.126,.222,.025),(.174,.263,.029),(.234,.302,.034)])
CEDAR = leaves('Deodar', [
    (.014,.042,.017),(.025,.066,.026),(.038,.097,.032),
    (.062,.129,.041),(.087,.164,.048),(.143,.215,.066)],.155)
PINE = leaves('Chinese red pine', [
    (.021,.048,.015),(.031,.075,.018),(.056,.115,.025),
    (.077,.153,.033),(.108,.188,.039),(.167,.248,.054)], .17)
JUNIPER = leaves('Chinese juniper', [
    (.016,.035,.013),(.027,.061,.017),(.041,.088,.022),
    (.056,.13,.027),(.083,.168,.033),(.131,.213,.039)],.16)
BOX = leaves('Box and spindle', [
    (.02,.057,.006),(.039,.084,.009),(.052,.129,.017),
    (.086,.163,.022),(.131,.207,.024),(.215,.302,.039)])


class Batch:
    """A compact triangle mesh. Keep branch and leaf materials independent."""
    def __init__(self, mats):
        self.mats = list(mats)
        self.pts, self.faces, self.slots = [], [], []
        self.plumes = []

    def add(self, verts, faces, mat=0):
        idx = len(self.pts)
        self.pts.extend(verts)
        for face in faces:
            for j in range(1,len(face)-1):
                self.faces.append((idx+face[0],idx+face[j],idx+face[j+1]))
                self.slots.append(mat)

    def stick(self, path, radius, n=5, end=.08, mat=0, stripped=False):
        """Sweep a tapered irregular section, retaining a transported frame."""
        profile = [(cos(i*tau/n),sin(i*tau/n)) for i in range(n)]
        x = None
        for j, point in enumerate(path):
            t = j/(len(path)-1)
            d = path[min(j+1,len(path)-1)] - path[max(0,j-1)]
            d.normalize()
            if x is None:
                x = X if abs(d.x) < .94 else Z
            y = d.cross(x).normalized()
            x = y.cross(d).normalized()
            r = radius[j] if isinstance(radius,list) else radius*(end+(1-end)*(1-t)**.85)
            k = len(self.pts)
            if stripped:
                # Flutes carry continuously up the trunk. Root swell follows
                # individual buttresses instead of a perfectly circular cone.
                base=math.exp(-max(0,point.z)*3.75)
                for i,(a,b) in enumerate(profile):
                    az=tau*i/n
                    rings=.062*sin(3*az+1.23+.126*j)+.037*cos(7*az-.073*j)+.03*sin(11*az+.265*j)
                    flare=base*(.095+.221*max(0,cos(5*az-.34))**3)
                    edge=.038*sin(3*az+.31)+.023*sin(11*az+1.31) if abs(point.z-stripped)<.001 else 0.
                    if getattr(self,'peony_tree',False) and abs(point.z-stripped)<.001:
                        edge=.121*sin(az-.347)+.019*sin(5*az+.447)+.008*cos(19*az)
                    self.pts.append(point+(x*a+y*b)*(r*(1+rings+flare))+Z*edge)
            else:
                self.pts.extend(point+(x*a+y*b)*r*(1 + .035*cos(i*5+j*.63)) for i,(a,b) in enumerate(profile))
            if j:
                idx = 1 if stripped and point.z < stripped+.001 else mat
                for i in range(n):
                    a,b = k+i, k+(i+1)%n
                    self.faces.extend(((a-n,b-n,a),(b-n,b,a)))
                self.slots.extend([idx]*(2*n))
        for i in range(1,n-1):
            self.faces.append((k,k+i,k+i+1))
            self.slots.append(mat)

    def sprig(self, root, vec, width, mat, shape=1, fold=.07):
        self.plumes.append((*root,*vec,width,mat,shape,fold,u(-.89,.89)))

    def commit(self, collection, label, seed):
        V0 = [np.asarray(self.pts,dtype=np.float32).reshape(-1,3)]
        F0 = [np.asarray(self.faces,dtype=np.int32).reshape(-1,3)]
        M0 = [np.asarray(self.slots,dtype=np.int32)]
        ofs = len(V0[0])
        uvcoords=[np.full((ofs,2),.5,dtype='f')]
        blade=bool(self.plumes and self.mats[0].name.startswith(('BNU | Botany | Pin oak','BNU | Botany | Maple','BNU | Botany | Box and spindle')))
        needle=bool(self.plumes and self.mats[0].name.startswith(('BNU | Botany | Chinese red pine','BNU | Botany | Chinese juniper')))
        leaf_ranges=[]
        if self.plumes:
            P = np.asarray(self.plumes, dtype=np.float32)
            for form in range(4):
                L = P[P[:,8] == form]
                if not len(L):
                    continue
                origin,axis = L[:,:3], L[:,3:6]
                side = np.stack([-axis[:,1],axis[:,0],axis[:,2]*0],axis=1)
                side /= np.maximum(1e-8,np.linalg.norm(side,axis=1,keepdims=True))
                elev = np.cross(axis,side)
                elev /= np.maximum(1e-8,np.linalg.norm(elev,axis=1,keepdims=True))
                twist = L[:,10:11]
                across = (side*np.cos(twist)+elev*np.sin(twist)) * L[:,6:7] * .5
                down = (elev*np.cos(twist)-side*np.sin(twist))* L[:,6:7] * L[:,9:10]
                uv=None
                if blade and label.endswith('broad_west'):
                    # Short petiole, uneven shoulders and two unequal lobes.
                    # Keep the first vertex at the stem and the sixth at the
                    # tip for the common wind solver. Nothing faces a lens.
                    outline=[(0.,0.),(.106,-.071),(.246,-.77),(.417,-.59),
                             (.537,-1.),(.754,-.627),(1.,0.),(.762,.54),
                             (.61,.963),(.492,.721),(.304,.863),(.106,.071)]
                    uid=np.arange(len(L),dtype='f')[:,None]
                    asym=np.sin(uid*2.11+twist)
                    loss=np.cos(uid*1.98+twist*2.12)
                    curl=np.sin(uid*.935+3.86*twist)
                    axis=axis*(.79+.102*loss)
                    across=across*(.912+.147*asym)
                    verts=[];uv=[]
                    for k,(s,v) in enumerate(outline):
                        nib=np.sin(uid*.77+k*4.682+curl)
                        dx=s+.029*asym*v+.023*nib*abs(v)
                        dy=v*(1.+.18*nib)+s*s*.256*asym
                        if k in (3,9):dy*=.864+.202*loss
                        if k in (4,8):dy*=np.where(nib<-.85,.68,1.)
                        dz=(1.45*curl+.24)*sin(pi*s)-abs(v)*(1.2+.65*loss)+s*v*twist*2.5
                        verts.append(origin+axis*dx+across*dy+down*dz)
                        uv.append((.01+.98*s,.50+.46*v))
                    verts.append(origin+axis*.449+down*(1.55*curl+.81))
                    uv.append((.45,.5))
                    tris=[(i,(i+1)%12,12) for i in range(12)]
                elif blade and form==3 and label.endswith('court_maple'):
                    # Five-lobed palmate blade folding along the main rib.
                    half=[(.0,.0),(.077,.365),(.101,.727),(.236,.562),
                          (.281,.806),(.447,1.015),(.481,.888),(.563,.91),(.602,.564),
                          (.574,.37),(.736,.349),(.767,.233),(.89,.187)]
                    outline=half+[(1.,0.)]+[(t,-v) for t,v in reversed(half[1:])]
                    verts=[];uv=[]
                    # Each blade varies in lobe depth and width, dry tip
                    # loss and wind curl. Keep the first vertex at the petiole.
                    uid=np.arange(len(axis),dtype='f').reshape(-1,1)
                    a0=np.sin(uid*1.857+.059*uid*uid)
                    b0=np.cos(uid*3.765+twist)
                    c0=np.sin(uid*4.21+1.77*twist)
                    for k,(s,v) in enumerate(outline):
                        tooth=np.sin(k*3.627+c0*3.78+uid*.514)
                        cut=np.where((tooth<-.918)&(np.abs(v)>.41),.807,1.)
                        dx=(s+.039*abs(v)*tooth+.044*b0*v)*(.842+.193*a0)
                        dy=(1.3+.33*twist+.149*c0)*v*(1.+tooth*.098)*cut
                        if abs(v)>.5:
                            dy*=np.where(b0<-.455,.71,1.)
                        verts.append(origin+axis*dx+across*dy+
                            down*((.72+1.69*c0)*sin(pi*s)-abs(v)*(1.165+.55*b0)+1.16*s*twist+.291*abs(v)*tooth))
                        uv.append((.012+.975*s,.50+.455*v))
                    verts.append(origin+axis*.281*(.842+.193*a0)+down*(.632+.816*c0))
                    uv.append((.32,.5))
                    nn=len(outline)
                    tris=[(i,(i+1)%nn,nn) for i in range(nn)]
                elif blade and form<3:
                    # Crease and asymmetry remain consistent across the LODs.
                    # The midrib is a geometric ridge, so glancing sun breaks
                    # up even at a distance where the fine venation is lost.
                    axis=axis*(.887 if form==0 else .945)
                    across=across*(.846 if form==0 else .902)
                    curl=down*(.98+.65*twist)
                    off=across*(.088*twist)
                    if form==0:
                        verts=[origin,origin+axis*.219-across*.828-curl,
                               origin+axis*.617-across*.858-down,
                               origin+axis+off,origin+axis*.616+across*.967-curl,
                               origin+axis*.232+across*.862-down]
                        tris=[(0,1,2),(0,2,3),(0,3,4),(0,4,5)]
                        uv=[(.01,.5),(.22,.085),(.617,.07),(.99,.5),(.616,.982),(.232,.93)]
                    else:
                        verts=[origin,origin+axis*.169-across*.681-curl,
                               origin+axis*.423-across-down*1.34,
                               origin+axis*.762-across*.584-curl,
                               origin+axis+off+down*.74,
                               origin+axis*.739+across*.663-curl,
                               origin+axis*.47+across*.96-down*1.08,
                               origin+axis*.166+across*.581-curl*.839,
                               origin+axis*.47+off*.45+down*.499]
                        tris=[(i,(i+1)%8,8) for i in range(8)]
                        uv=[(.01,.5),(.169,.163),(.423,.012),(.762,.212),(.99,.5),
                            (.739,.832),(.47,.98),(.166,.797),(.47,.5)]
                elif needle and form==0:
                    # A narrow inclined terminal needle, separate from the stem.
                    verts=[origin-across*.585,origin+axis,origin+across*.585]
                    tris=[(0,1,2)]
                elif needle and form==1:
                    # Forked woody spur with staggered tips in different planes.
                    verts=[origin,origin+axis*.27-across*.53-down,origin+axis*.79-across*.97+down,
                           origin+axis*.53-across*.24,origin+axis,origin+axis*.57+across*.24,
                           origin+axis*.86+across*.938-down,origin+axis*.36+across*.55+down]
                    tris=[(0,1,3),(1,2,3),(0,3,5),(3,4,5),(5,6,7),(0,5,7)]
                elif form == 0:  # fine terminal scale / needle fan
                    verts = [origin-across,origin+axis,origin+across]
                    tris = [(0,1,2)]
                elif form == 1:  # tapered lozenge with a shallow central bend
                    verts = [origin,origin+axis*.42-across-down,origin+axis,origin+axis*.55+across-down]
                    tris = [(0,1,2),(0,2,3)]
                elif form == 2:
                    verts = [origin,origin+axis*.24-across*.77-down,origin+axis*.6-across-down,
                             origin+axis,origin+axis*.62+across-down,origin+axis*.21+across*.8-down]
                    tris = [(0,1,2),(0,2,3),(0,3,4),(0,4,5)]
                else:  # frond blade
                    verts = [origin, origin+axis*.16-across*.67, origin+axis*.55-across+down,
                             origin+axis*.8-across*.82+down*.89,origin+axis,origin+axis*.78+across*.79+down*.84,
                             origin+axis*.53+across+down,origin+axis*.14+across*.63]
                    tris = [(0,1,2),(0,2,4),(2,3,4),(0,4,6),(4,5,6),(0,6,7)]
                v = np.stack(verts,axis=1).reshape(-1,3)
                if blade:
                    uvcoords.append(np.tile(np.asarray(uv,dtype='f'),(len(L),1)) if uv is not None else np.full((len(v),2),.5,dtype='f'))
                f = np.array(tris,dtype=np.int32)[None,:,:] + np.arange(len(L),dtype=np.int32)[:,None,None]*len(verts) + ofs
                V0.append(v)
                F0.append(f.reshape(-1,3))
                M0.append(np.repeat(L[:,7].astype(np.int32),len(tris)))
                leaf_ranges.extend((ofs,len(L),len(verts)))
                ofs += len(v)
        if not ofs:
            return 0
        pts, faces, slots = np.concatenate(V0), np.concatenate(F0), np.concatenate(M0)
        mesh = bpy.data.meshes.new(label)
        for m in self.mats:
            mesh.materials.append(m)
        mesh.vertices.add(len(pts))
        mesh.vertices.foreach_set('co',pts.reshape(-1))
        mesh.loops.add(len(faces)*3)
        mesh.loops.foreach_set('vertex_index',faces.reshape(-1))
        mesh.polygons.add(len(faces))
        mesh.polygons.foreach_set('loop_start',np.arange(0,len(faces)*3,3,dtype=np.int32))
        mesh.polygons.foreach_set('material_index',slots)
        smooth = np.zeros(len(faces),dtype=np.bool_)
        smooth[:len(F0[0])] = True
        if blade:smooth[:]=True
        mesh.polygons.foreach_set('use_smooth',smooth)
        mesh.update(calc_edges=True)
        if blade and uvcoords:
            uv=mesh.uv_layers.new(name='Blade | tissue')
            uv.data.foreach_set('uv',np.concatenate(uvcoords)[faces.ravel()].ravel())
        elif label.endswith('Leaves | grass'):
            uv=mesh.uv_layers.new(name='Blade | grass')
            L=np.tile(np.array([(.02,.04),(.02,.96),(.58,.91),(.58,.09),(.991,.5)],dtype='f'),(len(pts)//5,1))
            uv.data.foreach_set('uv',L[faces.ravel()].ravel())
        ob = bpy.data.objects.new(label,mesh)
        ob['seed'] = seed
        if leaf_ranges: ob['petioles'] = leaf_ranges
        collection.objects.link(ob)
        return len(faces)


class Plant:
    def __init__(self, key, height, spread, palette, seed):
        self.key, self.height, self.spread, self.seed = key, height, spread, seed
        _rng.seed(seed)
        self.coll = bpy.data.collections.new("BNU • " + key)
        self.wood = Batch([WOOD,WHITE,BOUGH,STEM])
        self.foliage = Batch(palette)

    def finish(self):
        k = self.key
        a = self.wood.commit(self.coll, 'BNU | Wood | '+k, self.seed)
        b = self.foliage.commit(self.coll, 'BNU | Leaves | '+k, self.seed)
        ASSETS[k] = self.coll
        SIZES[k] = (self.height,self.spread)
        TRIS[k] = a+b
        self.coll['triangles'] = a+b
        self.coll['mature_height_m'] = self.height
        self.coll['spread_m'] = self.spread

    def leader(self, girth, h, lean, lod, lean_top=0.):
        """Root buttresses meet an uneven strip of pale limewash."""
        lift = min(.97, .134*self.height)
        wash = lift*u(.96,1.08)
        self.wood.peony_tree=self.key=='broad_peony'
        if self.wood.peony_tree:wash=.747
        angles = u(0,tau),u(0,tau)
        n = (7,14,21)[lod]
        p, radius = [],[]
        for z in [-.085,.045,.16,.34,.55,wash]+[wash+(h-wash)*(j+1)/n for j in range(n)]:
            t = min(1.,max(0.,z/h))
            wind = radial(angles[0]+2.4*t)*lean*t
            v = V((.063*sin(z*1.37), .054*sin(z*1.05),z))
            tip = radial(angles[1])*(max(0.,(t-.897)*9.7)**1.74 * lean_top)
            if self.wood.peony_tree:v+=V((-.123*z+.058*sin(1.13*z),.041*z,0))
            p.append(v + wind + tip)
            radius.append(girth*(1-t)**.78*(1+.68*math.exp(-max(0,z)*8))+.007)
        segments=(7,10,15)[lod] if self.key.startswith('cedar') else (15,20,24)[lod]
        self.wood.stick(p,radius,segments,stripped=wash)
        if lod:
            for j in range((6,9,12)[lod]):
                a = j*2.39996
                end = radial(a)*girth*u(2.,3.4)-Z*.044
                self.wood.stick([p[3]+radial(a)*girth*.65,p[1]+radial(a)*girth*1.4,end],girth*u(.17,.45),5,.07,1)
        return p[5:]


def shade(mean, spread=.77):
    return max(0,min(5,round(mean+u(-spread,spread)+u(-spread,spread))))


def court_sweep(path,radius,seed=0):
    # Centripetal tangent lengths keep the uneven scaffold smooth. Young
    # branches curve to light and bend at a succession of leaf nodes.
    rng=random.Random(seed+int(abs(sum((j+1)*p.x+2.321*p.y-3.769*p.z for j,p in enumerate(path)))*70957.))
    run=[];radii=[];segs=len(path)-1
    steps=12 if radius>.028 else (7 if radius>.005 else 4)
    theta=rng.uniform(.0,2*pi)
    pinch=rng.uniform(1.7,3.2)
    for i,(v1,v2) in enumerate(zip(path,path[1:])):
        vec=v2-v1
        length=max(.00001,vec.length)
        d=vec.normalized()
        u=d.orthogonal().normalized()
        w=d.cross(u)
        def tangent(a,b,c):
            d1=(b-a).normalized();d2=(c-b).normalized()
            return (d1+d2).normalized()*length
        t1=tangent(path[i-1],v1,v2) if i else vec
        t2=tangent(v1,v2,path[i+2]) if i+1<segs else vec
        v0=(w*cos(theta+i*2.097)+u*sin(theta+2.097*i))
        sway=rng.uniform(.011,.054) if radius>.029 else rng.uniform(.056,.148)
        for k in range(steps):
            q=k/steps
            en=sin(q*pi)
            loc=v1+(vec*(3*q*q-2*q*q*q)+t1*q*(1-q)**2-t2*q*q*(1-q))
            loc+=v0*(length*sway*en**2)
            loc+=u*(length*.019*en*sin(q*tau+theta))
            t=(i+q)/segs
            # The branch collar is thickest where it leaves the parent.
            rough=1.+.035*cos(21*t+theta)+.026*sin(37*t+theta*.41)+rng.uniform(-.019,.022)
            swell=.395*math.exp(-t*22)+.122*max(0.,cos(tau*pinch*t+theta))**8
            r0=radius*(.138+.862*(1.-t)**.823)*(rough+swell)
            run.append(loc);radii.append(r0)
    return run+[path[-1]],radii+[radius*.139]


def broadleaf(name,lod,maple=False,aged=False):
    h,d = (7,5.1) if maple else (11,9)
    plant = Plant(name,h,d,MAPLE if maple else OAK,435+lod+101*maple+257*aged)
    if aged:
        plant.wood.mats[1]=material('Peony | flecked and faded lime',(.248,.228,.194),rough=.86,bark=True)
    w,f = plant.wood,plant.foliage
    trunk = plant.leader(.106 if maple else (.25 if aged else .184),h*.895,.31 if maple else (.917 if aged else .52),lod,lean_top=1. if aged else 0.)
    count = (14,19,22)[lod]
    angle = u(0,tau)
    for j in range(count):
        t = j/count
        a = angle+j*2.39996+u(-.39,.39)
        parent = sample(trunk, .168+.792*t)
        cp = radial(a)
        lateral = radial(a+pi/2)
        reach = d*.385*u(.72,1.04)*(1-t**3.2)**.71
        height = h*u(-.06,.05) + h*(.49+.44*t)
        tip = cp*reach + Z*height
        branch = bent(parent,tip,jitter(.22,.31)+Z*u(-.19,.31),5,.073)
        girth=(.071 if maple else .1)*(1-.69*t)*u(.71,1.07)
        close=name=='court_maple' and j<8
        if close:
            branch,rs=court_sweep(branch,girth*1.139,j)
            w.stick(branch,rs,11,.1)
        else:w.stick(branch,girth,(4,5,7)[lod],.1)
        ns = (4,6,7)[lod]
        for k in range(ns):
            s = .32+.67*(k+u(0,.93))/ns
            base = sample(branch,s)
            direction = radial(a+(-1 if k%2 else 1)*u(.55,1.69))
            lift = u(-.51,1.18)*(1.03-t)
            to = base + direction*d*u(.087,.157) + Z*(lift + u(.15,.48))
            tw = bent(base,to,cp*u(-.25,.18)+Z*u(-.16,.2),3,.045)
            young=.021*(h/10)*u(.72,1.21)
            if close:
                tw,rs=court_sweep(tw,young*(.76 if k%2 else 1.07),j*16+k)
                w.stick(tw,rs,7,.13,2)
            else:w.stick(tw,young,(3,4,5)[lod],.13,2)
            nl = (3,5,6)[lod]
            hue = u(1.25,3.15) + t*.88 + .42*s
            for l in range(nl):
                p = sample(tw, .26+.74*(l+1)/nl)
                meridian = a + (l*2.4)+u(-.38,.38)
                q = p + radial(meridian,u(-.74,.99))*u(.36,.81)*(h/10)
                if close:
                    terminal,rs=court_sweep([p,q],.0066)
                    w.stick(terminal,rs,5,.16,2)
                elif lod:
                    w.stick([p,q],.006,3,.17,2)
                shoots = (4,6,7)[lod]
                for m in range(shoots):
                    axis = radial(meridian + 2.39996*m, u(-.75,1.23)).normalized()
                    tleaf=u(.12,1)
                    root=sample(terminal,tleaf) if close else p.lerp(q,tleaf)
                    end = root + axis*u(.18,.39)*(h/10)
                    if close:
                        stalk,rs=court_sweep([root,end],.00335)
                        rs=[max(.00165,val) for val in rs]
                        w.stick(stalk,rs,4,.14,2)
                    elif name=='broad_west':
                        # LOD 1 normally omits this last length of wood.
                        # Nodes at the leaf pairs follow the common bend field.
                        w.stick([root,root.lerp(end,1/3),root.lerp(end,2/3),end],
                                [.00571,.00474,.00335,.00254],4,.14,2)
                    elif lod==2 or name=='court_maple':
                        w.stick([root,end],.0034 if name=='court_maple' else .0025,3,.14,2)
                    amount = (7,6,8)[lod]
                    for j2 in range(amount):
                        r = sample(stalk,(j2+1)/amount) if close else root.lerp(end,(j2+1)/amount)
                        v = (radial(m+2.39996*j2+u(-.44,.44),u(-.91,.52)) + axis*.48).normalized()
                        scale = (.372,.222,.159)[lod]*u(.71,1.26)*(.78 if maple else 1.)
                        if name=='court_maple':scale*=.68
                        if name=='broad_west':scale*=.89+.047*sin(m*2.15+j2*.8)
                        f.sprig(r,v*scale,scale*u(.49,.83),shade(hue),3 if close else (2 if name=='court_maple' else lod))
    plant.finish()


def west_canopy():
    """A unique tree at the west edge of the plaza. Register last to
    preserve all preceding species' enumeration and animation phases."""
    import wind
    key='broad_west'
    if key in ASSETS:return key
    state=_rng.getstate()
    previous=tuple(ASSETS)
    try:
        broadleaf(key,1)
    finally:
        _rng.setstate(state)
    assert tuple(ASSETS)==previous+(key,)
    leaf=next(o for o in ASSETS[key].objects if o.name.startswith('BNU | Leaves'))
    # Apply the usual petiole flutter once. sway() recognises existing
    # keys and supplies wood bending plus the instance's world-space tilt.
    i=len(previous)
    wind.deform(leaf,key,11,9,i*2.399,i)
    ofs,n,m=tuple(leaf['petioles'])
    assert ofs==0 and m==13
    p=np.empty((n,m,3),dtype='f')
    leaf.data.vertices.foreach_get('co',p.ravel())
    b=p[:,0]
    axis=p[:,6]-b
    axis/=np.maximum(.0001,np.linalg.norm(axis,axis=1,keepdims=True))
    tangents=np.cross(axis[:,None,:],p-b[:,None,:])
    # Quadrature basis for torsion about the midrib. The two keys have
    # distinct per-leaf weights. The leaf root never moves relative to
    # the stem on this channel. Sample the same gust as the flag.
    phase=b@np.array([2.87,-3.63,2.01],dtype='f')+np.arange(n,dtype='f')*1.344
    fr=np.arange(-2,1445,2,dtype='f')
    t=(fr-1)/24.
    envelope=np.array([.32+.79*wind.gust(sec,-50.26,1.2,9.5) for sec in t])
    swing=tau*2.69*t+.57*np.sin(4.72*t)
    for k,trig in enumerate((np.sin,np.cos)):
        sk=leaf.shape_key_add(name='叶面扭转 | torsion '+str(k+1),from_mix=False)
        sk.slider_min=-1.25;sk.slider_max=1.25
        d=tangents*(trig(phase)*.32)[:,None,None]
        sk.data.foreach_set('co',(p+d).astype('f').ravel())
        wind.samples(sk,'value',fr,trig(swing)*envelope)
    leaf.data.update()
    return key

def deodar(name,lod):
    plant = Plant(name,12.,7.9,CEDAR,6710+lod*6)
    w,f = plant.wood,plant.foliage
    trunk = plant.leader(.176,11.81,.36,lod,lean_top=.75)
    levels = (8,11,12)[lod]
    for layer in range(levels):
        t = layer/(levels-1)
        angle = u(0,tau)
        branches = (4,4,4)[lod] + pick((-1,0,0,0,1))
        if t>.8:
            branches = max(2,branches-1)
        for j in range(branches):
            a = angle+j*tau/branches+u(-.36,.36)
            front = radial(a)
            side = radial(a+pi*.5)
            z = 1.94+t*9.67+u(-.28,.28)
            # Interpolate by elevation to keep distinct, uneven tiers.
            m = next((i for i,p in enumerate(trunk) if p.z>=z),len(trunk)-1)
            b = trunk[m-1].lerp(trunk[m],(z-trunk[m-1].z)/(trunk[m].z-trunk[m-1].z))
            extent = u(.84,1.21)*(3.68-1.69*t**1.77)
            if chance()<.11:
                extent *= u(.32,.69)
            end = b+front*extent + Z*u(-.51,.44)
            br = bent(b,end,side*u(-.26,.24)+Z*u(.15,.49),6,.037)
            radius = u(.042,.071)*(1.01-.6*t)
            w.stick(br,radius,(4,6,8)[lod],.062)
            # The fine sprays start a little way out from the open trunk.
            ns = max(6,round(extent*(3.2,5.1,6.2)[lod]))
            for k in range(ns):
                s = .15+.85*(k+u(.15,.99))/ns
                start = sample(br,s)
                fv = radial(a+(-1 if k%2 else 1)*u(.53,1.55))
                secondary = (.59+.535*(1-s))*u(.65,1.24)*(.72+.12*extent)
                top = start + fv*secondary + Z*u(-.32,.102)
                tw = bent(start,top,Z*u(.084,.21),3,.018)
                if lod:
                    w.stick(tw,.0087,(3,3,4)[lod],.15,2)
                n = (4,6,9)[lod]
                basecol = u(1.0,2.86)+s*.77+.41*t
                for k2 in range(n):
                    e = .11+.89*(k2+1)/n
                    root = sample(tw,e)
                    out = (fv*.74 + radial(a+2.39996*k2)*.83).normalized()
                    span = u(.138,.418)
                    depth = u(.114,.431)*(.42+e*.84)
                    if chance()<.12:
                        depth *= 1.57
                    pend = root + out*span - Z*depth
                    aft = root.lerp(pend,.49)+Z*depth*.35
                    if lod==2:
                        w.stick([root,aft,pend],.0032,3,.15,2)
                    width = (.192,.128,.082)[lod]
                    tone = shade(basecol)
                    f.sprig(root,aft-root,width,tone,1)
                    f.sprig(aft,pend-aft,width*.78,tone,1)
                    q = (6,11,13)[lod]
                    for i in range(q):
                        st = (i+1)/q
                        pt = root.lerp(aft,st*2) if st<.5 else aft.lerp(pend,st*2-1)
                        v = (radial(2.39996*i+a,u(-.87,.49)-st) + out*.57).normalized()
                        size = u(.73,1.4)*(.249,.185,.135)[lod]*(1.12-.42*st)
                        f.sprig(pt,v*size,width*u(.36,.74),shade(basecol+.48),0)
                        if lod==2:
                            f.sprig(pt,(v+radial(i*.761,.16)*.36)*size*.89,width*.245,shade(basecol+.18),0)
    plant.finish()


def pinus(name,lod,juniper=False):
    h,d = (5.5,2.6) if juniper else (8.,7.)
    plant = Plant(name,h,d,JUNIPER if juniper else PINE,5019+lod+1122*juniper)
    w,f = plant.wood, plant.foliage
    trunk = plant.leader(.112 if juniper else .171,h*.923,.115 if juniper else .39,lod)
    n = (47,78,90)[lod] if juniper else (21,28,33)[lod]
    for j in range(n):
        t = j/n
        a = j*2.39996 + u(-.29,.29)
        out,side = radial(a),radial(a+pi/2)
        base = sample(trunk,(.044+.946*t) if juniper else (.098+.886*t))
        reach = u(.68,1.08)*d*(.39 if juniper else .435)*(1-t**(1.43 if juniper else 2.9))**.75
        lift = (u(.23,.67) if juniper else u(-.13,.96))*(1.-.79*t**3)
        tip = base + out*reach+Z*lift
        br = bent(base,tip,side*u(-.15,.15)-Z*lift*u(.06,.54),4,.04)
        w.stick(br,(.026 if juniper else .059)*(1-.73*t),(3,4,6)[lod],.09)
        branches = (4,5,6)[lod] if juniper else (5,7,8)[lod]
        for k in range(branches):
            s = .26+.74*(k+1)/branches
            axis = radial(a+(-1 if k%2 else 1)*u(.49,1.61))
            p = sample(br,s)
            q = p + axis * u(.07,.14)*d*(1-.6*t**3) + Z*u(.06,.63)*(.37 if juniper else 1.)
            if lod or not juniper:
                w.stick([p,p.lerp(q,.6)-Z*.06,q],.013 if not juniper else .006,3,.22,2)
            shoots = (3,5,5)[lod] if juniper else (6,9,11)[lod]
            hue = u(1.11,2.73)+.41*t+.51*s
            for j2 in range(shoots):
                foot = p.lerp(q, u(.44,1))
                vec = radial(2.4*j2+a,u(.41,2.44) if juniper else u(-.69,1.56)).normalized()
                to = foot + (vec+Z*(.61 if juniper else .23))*u(.172,.477)*(.48 if juniper else 1)
                nch = (3,4,5)[lod] if juniper else (4,5,6)[lod]
                if lod==2:
                    w.stick([foot,to],.004,3,.08,2)
                for k2 in range(nch):
                    src = foot.lerp(to, (k2+1)/nch)
                    az = radial(k2*2.39996+j2,.89)
                    axis = (az*(.92 if juniper else 1.49)+vec).normalized()
                    ln = u(.69,1.18)*(.33,.249,.201)[lod]*(.61 if juniper else 1.)
                    thick = ln*u(.34,.55)
                    f.sprig(src,axis*ln,thick,shade(hue),1)
                    nt = (3,7,10)[lod]
                    for it in range(nt):
                        sp = src+axis*ln*chance()
                        vec2 = (axis*.93+radial(it*2.39996+a,u(-.35,1.25))).normalized()
                        f.sprig(sp,vec2*ln*u(.47,1.04),thick*(.75,.52,.29)[lod],shade(hue+.48),0)
    plant.finish()


for level, suffix in enumerate(('_far','','_near')):
    broadleaf('broad'+suffix, level)
    if level<2:
        broadleaf('maple'+suffix,level,True)
    deodar('cedar'+suffix,level)
    pinus('pine'+suffix,level)
    pinus('cypress'+suffix,level,True)


def topiary(name, square):
    h,d = (.71,1.) if square else (1.1,1.45)
    bush=Plant(name,h,d,BOX,214+square)
    w,f=bush.wood,bush.foliage
    n = 164 if square else 202
    for j in range(n):
        a = j*2.39996+u(-.21,.21)
        y = u(-.78,1.)
        if square:
            vec = radial(a,y*1.43)
            vec /= max(abs(v) for v in vec)
        else:
            vec = radial(a)*sqrt(1-y*y)+Z*y
        q = V((vec.x*d*.424,vec.y*d*.424,h*(.55+.341*vec.z)))
        p = jitter(.112,.005)
        b = p.lerp(q,.57)-Z*.075
        w.stick([p,b,q],.008 if square else .011,3,.19,2)
        hue = 1.96+vec.z+u(-.71,.72)
        for k in range(8):
            z = q.lerp(b,u(0,.34))
            end = z + jitter(.066,.06) + vec*.044
            for l in range(7):
                base = z.lerp(end, (l+1)/7.)
                direction = (vec*.67 + radial(l*2.4+k,u(-.26,.69))).normalized()
                ll=u(.062,.109)
                f.sprig(base, direction*ll, ll*u(.42,.71), shade(hue+l*.12),1)
    bush.finish()


def grass_patch():
    p = Plant('grass',.18,.45,BOX,31314)
    for i in range(26):
        root = radial(2.4*i)*sqrt(chance())*.166 - Z*.009
        width = u(.006,.014)
        height = u(.087,.174)
        for k in range(8):
            d = radial(k*2.4+i)
            a = root+jitter(.019,0)
            b = a+Z*height*u(.46,.78)+d*u(.003,.027)
            c = b+Z*height*u(.13,.45)+d*u(.03,.088)
            side = d.cross(Z)*width*.5
            p.foliage.add([a-side,a+side,b+side*.76,b-side*.76,c],[(0,1,2,3),(3,2,4)],shade(2.46))
    p.finish()


PETALS = leaves('Border petals',[
    (.962,.488,.015),(.925,.252,.012),(.871,.166,.003),(.764,.114,.262),(.821,.408,.526),
    (.943,.841,.78),(.541,.008,.014),(.695,.018,.009),(.09,.035,.008),(.41,.142,.014)],.26)


def blossom(f, point, normal, radius, palette, number=8, lift=.18, disk=.21):
    a = normal.cross(X).normalized()
    b = normal.cross(a).normalized()
    color = pick(palette)
    c = point
    for j in range(number):
        t = tau*j/number + u(-.044,.044)
        d = a*cos(t)+b*sin(t)
        side = a*sin(t)-b*cos(t)
        r = u(.86,1.12)*radius
        side *= r*pi/number*1.09
        base = c+d*(disk*.54*r)
        outer = c+(d+normal*u(lift-.09,lift+.08))*r
        mid = c.lerp(outer,.63) - normal*(.13*r)
        if number>13:
            verts = [base,mid-side,outer,mid+side]
            faces = [(0,1,2),(0,2,3)]
        else:
            verts = [base,mid-side,outer-side*.73,outer-normal*(.067*r),outer+side*.73,mid+side]
            faces = [(0,1,2,3),(0,3,4,5)]
        f.add(verts,faces,6+(color if chance()<.86 else pick(palette)))
    round_ = [c+(a*cos(t*tau/12)+b*sin(t*tau/12))*radius*disk for t in range(12)]
    cap = c + normal*(radius*.153)
    f.add([cap]+round_,[(0,i+1,(i+1)%12+1) for i in range(12)],6+(8 if disk>.29 else 0))
    if disk>.29:
        for i in range(64):
            off = sqrt((i+.4)/64)
            st = c+(a*cos(i*2.39996)+b*sin(i*2.39996))*radius*disk*off
            st += normal*radius*.153*(1-off)
            f.sprig(st,normal*.005+jitter(.002),.004, 6+pick([8,8,9]),1)


def annual(name):
    h, diam = {'salvia':(.35,.5),'flower':(.35,.5),'cosmos':(.60,.65),'sunflower':(.85,.45)}[name]
    plant = Plant(name,h,diam,BOX+PETALS,31140+len(name))
    f,w = plant.foliage, plant.wood
    if name=='sunflower':
        tip=V((.043,-.022,.775))
        line=bent(V((0,0,0)),tip,V((.027,.009,0)),8,.004)
        w.stick(line,.012,8,.53,3)
        for i in range(16):
            a=2.39996*i
            p=sample(line,.094+.81*i/16.)
            q=p+radial(a,u(.21,.69))*u(.044,.085)
            w.stick([p,q],.003,4,.54,3)
            f.sprig(q,radial(a,u(-.78,.12))*u(.105,.164),u(.076,.133),shade(2.56),3,.32)
        blossom(f,tip,V((.08,-.876,.477)).normalized(),.101,[0,0,1],29,.14,.437)
        blossom(f,tip+V((.001,-.001,.001)),V((.08,-.876,.477)).normalized(),.079,[0,1],25,.17,.46)
    else:
        count = 17 if name=='cosmos' else 11
        for j in range(count):
            a = j*2.39996
            root = radial(a)*u(.02,.079)
            tip = radial(a)*(diam*.414*sqrt(j/count))+Z*h*u(.65,1.04)
            path = bent(root,tip,jitter(.029,.045),4,.005)
            w.stick(path,.00272,3,.36,3)
            for k in range(8):
                b = sample(path,.18+k*.089)
                l = radial(2.4*k+a,u(.12,.84))*u(.056,.098)
                if name=='salvia':
                    f.sprig(b,l,.033,shade(2.8),2)
                else:
                    for v in range(7):
                        d = radial(2.4*k+a+(-1 if v%2 else 1)*.78,u(.08,.83))
                        f.sprig(b+l*(v/7),d*u(.042,.069),u(.006,.013),shade(2.7),1)
            if name=='salvia':
                for k in range(14):
                    b = sample(path,.68+k*.32/14)
                    f.sprig(b,radial(2.4*k+a,1.58)*u(.008,.014),.012,6+pick((6,7)),2)
            elif j<7:
                blossom(f,tip,(Z+jitter(.87,0)).normalized(),.031, (3,3,4,5) if name=='cosmos' else (0,1,2))
    plant.finish()


def lotus_tub():
    pot=material('Stoneware glaze',(.027,.059,.067),0.,.28)
    ring=material('Celadon rim',(.126,.24,.226),0.,.232)
    water=material('Shallow pond',(.024,.047,.026),0.,.12)
    plant=Plant('lotus',.95,1.1,BOX+PETALS,7238)
    w,f=plant.wood,plant.foliage
    w.mats.extend([pot,ring,water])
    section=[(.219,.001),(.225,.017),(.212,.033),(.27,.129),(.299,.252),(.302,.278),
             (.321,.28),(.321,.31),(.309,.322),(.281,.318),(.278,.267),(.0001,.267)]
    n=40
    verts=[]
    for j,(r,z) in enumerate(section):
        verts.extend([radial(k*tau/n)*r+Z*z for k in range(n)])
        if j:
            faces=[(k,(k+1)%n,(k+1)%n+n,k+n) for k in range(n)]
            w.add(verts[-2*n:],faces,6 if j==len(section)-1 else (5 if j in (1,5,8) else 4))
    for i in range(16):
        a=i*2.39996
        p=radial(a)*u(.066,.204)+Z*.268
        q=radial(a)*u(.104,.412)+Z*u(.49,.856)
        w.stick(bent(p,q,jitter(.029),4,.004),.004,5,.81,3)
        slope=radial(a,u(.77,1.44)).normalized()
        xx=slope.cross(Z).normalized()
        yy=slope.cross(xx)
        verts=[q]
        r=u(.094,.168)
        tone=shade(2.75)
        for k in range(2):
            for j in range(28):
                b=tau*j/28
                axis=xx*cos(b)+yy*sin(b)
                verts.append(q+axis*r*(.59+.41*k)+slope*r*(.18+.088*k+sin(8*b)*.038+u(-.023,.023)))
        f.add(verts,[(0,1+j,1+(j+1)%28) for j in range(28)]+
              [(1+j,29+j,29+(j+1)%28,1+(j+1)%28) for j in range(28)],tone)
    for i in range(2):
        q=radial(2.4*i)*.255+Z*u(.796,.919)
        w.stick(bent(Z*.269,q,jitter(.04),5,.004),.006,5,.65,3)
        for t in range(3):
            a=Z+V((.13,.02,0))
            blossom(f,q+Z*(t*.008),a.normalized(),.098-.021*t,(3,4,5),9,.48+.33*t)
    plant.finish()


topiary('shrub',False)
topiary('hedge',True)
grass_patch()
for annual_species in ['salvia','flower','cosmos','sunflower']:
    annual(annual_species)
lotus_tub()
# Mature, wind-leaning tree on the northern verge of the fountain.
broadleaf('broad_peony',1,aged=True)
