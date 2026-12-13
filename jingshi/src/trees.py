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
    if bark:
        tex = node("TexCoord", -1200, 140)
        scale = node("VectorMath", -980, 140)
        scale.operation = "MULTIPLY"
        scale.inputs[1].default_value = (1.55, 1.55, .41)
        wire(tex.outputs["Object"], scale.inputs[0])
        grain = node('TexNoise', -785, 140)
        grain.inputs['Scale'].default_value = 15
        grain.inputs['Detail'].default_value = 4
        grain.inputs['Roughness'].default_value = .71
        wire(scale.outputs[0], grain.inputs[0])
        ramp = node('ValToRGB', -557, 180)
        a,b = ramp.color_ramp.elements
        a.position, b.position = .34, .67
        a.color = (*(v*.24 for v in rgb), 1.)
        b.color = (*(min(1.,v*1.8) for v in rgb), 1.)
        wire(grain.outputs[0], ramp.inputs[0])
        wire(ramp.outputs[0], p.inputs["Base Color"])
        bump = node("Bump", -389, -125)
        bump.inputs["Strength"].default_value = .63
        bump.inputs["Distance"].default_value = .021
        wire(grain.outputs[0], bump.inputs["Height"])
        wire(bump.outputs[0], p.inputs["Normal"])
    MATERIALS[label] = m
    return m


def leaves(label, values, trans=.23):
    return [material(label + ' %02d' % (i+1), c, trans) for i,c in enumerate(values)]


WOOD = material('Rough umber bark', (.105,.067,.042), rough=.85, bark=True)
WHITE = material('Limewashed trunk', (.53,.51,.448), rough=.91, bark=True)
BOUGH = material('Second growth', (.096,.077,.043), rough=.81)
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
                if form == 0:  # fine terminal scale / needle fan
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
                f = np.array(tris,dtype=np.int32)[None,:,:] + np.arange(len(L),dtype=np.int32)[:,None,None]*len(verts) + ofs
                V0.append(v)
                F0.append(f.reshape(-1,3))
                M0.append(np.repeat(L[:,7].astype(np.int32),len(tris)))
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
        mesh.polygons.foreach_set('use_smooth',smooth)
        mesh.update(calc_edges=True)
        ob = bpy.data.objects.new(label,mesh)
        ob['seed'] = seed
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
        angles = u(0,tau),u(0,tau)
        n = (7,14,21)[lod]
        p, radius = [],[]
        for z in [-.085,.045,.16,.34,.55,wash]+[wash+(h-wash)*(j+1)/n for j in range(n)]:
            t = min(1.,max(0.,z/h))
            wind = radial(angles[0]+2.4*t)*lean*t
            v = V((.063*sin(z*1.37), .054*sin(z*1.05),z))
            tip = radial(angles[1])*(max(0.,(t-.897)*9.7)**1.74 * lean_top)
            p.append(v + wind + tip)
            radius.append(girth*(1-t)**.78*(1+.68*math.exp(-max(0,z)*8))+.007)
        self.wood.stick(p,radius,(7,10,15)[lod],stripped=wash)
        if lod:
            for j in range((6,9,12)[lod]):
                a = j*2.39996
                end = radial(a)*girth*u(2.,3.4)-Z*.044
                self.wood.stick([p[3]+radial(a)*girth*.65,p[1]+radial(a)*girth*1.4,end],girth*u(.17,.45),5,.07,1)
        return p[5:]


def shade(mean, spread=.77):
    return max(0,min(5,round(mean+u(-spread,spread)+u(-spread,spread))))


def broadleaf(name,lod,maple=False):
    h,d = (7,5.1) if maple else (11,9)
    plant = Plant(name,h,d,MAPLE if maple else OAK,435+lod+101*maple)
    w,f = plant.wood,plant.foliage
    trunk = plant.leader(.106 if maple else .184,h*.895,.31 if maple else .52,lod)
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
        w.stick(branch,(.071 if maple else .1)*(1-.69*t)*u(.71,1.07),(4,5,7)[lod],.1)
        ns = (4,6,7)[lod]
        for k in range(ns):
            s = .32+.67*(k+u(0,.93))/ns
            base = sample(branch,s)
            direction = radial(a+(-1 if k%2 else 1)*u(.55,1.69))
            lift = u(-.51,1.18)*(1.03-t)
            to = base + direction*d*u(.087,.157) + Z*(lift + u(.15,.48))
            tw = bent(base,to,cp*u(-.25,.18)+Z*u(-.16,.2),3,.045)
            w.stick(tw,.021*(h/10)*u(.72,1.21),(3,4,5)[lod],.13,2)
            nl = (3,5,6)[lod]
            hue = u(1.25,3.15) + t*.88 + .42*s
            for l in range(nl):
                p = sample(tw, .26+.74*(l+1)/nl)
                meridian = a + (l*2.4)+u(-.38,.38)
                q = p + radial(meridian,u(-.74,.99))*u(.36,.81)*(h/10)
                if lod:
                    w.stick([p,q],.006,3,.17,2)
                shoots = (4,6,7)[lod]
                for m in range(shoots):
                    axis = radial(meridian + 2.39996*m, u(-.75,1.23)).normalized()
                    root = p.lerp(q,u(.12,1))
                    end = root + axis*u(.18,.39)*(h/10)
                    if lod==2:
                        w.stick([root,end],.0025,3,.14,2)
                    amount = (7,6,8)[lod]
                    for j2 in range(amount):
                        r = root.lerp(end,(j2+1)/amount)
                        v = (radial(m+2.39996*j2+u(-.44,.44),u(-.91,.52)) + axis*.48).normalized()
                        scale = (.372,.222,.159)[lod]*u(.71,1.26)*(.78 if maple else 1.)
                        f.sprig(r,v*scale,scale*u(.49,.83),shade(hue),lod)
    plant.finish()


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


def breeze(fps=24, frames=1440, strength=1., only=None):
    """Bake a gentle breeze into Blender shape-key F-curves, without handlers.

    Call once after building or placing the plants. Optional only is an iterable
    of asset keys for selective animation. The two fields are shared by bark
    and blade vertices in the same plant, keeping stems and leaf roots together.
    No per-instance mesh copies, no drivers. Distant proxies remain static.
    """
    if not strength:
        return 0
    count = 0
    for index, (name, col) in enumerate(ASSETS.items()):
        if name.endswith('_far') or (only is not None and name not in only):
            continue
        h, d = SIZES[name]
        tree = h >= 3.
        hard = name in ('shrub','hedge')
        pivot = .322 if name == 'lotus' else (min(1.,.12*h) if tree else .006)
        travel = strength * (h*.0077 if tree else h*(.009 if hard else .048))
        if name == 'grass':
            travel *= 1.67
        rng = random.Random(4003+133*index)
        phi = rng.random()*tau
        theta = rng.uniform(-.48,.48)
        periods = (rng.uniform(9.5,18.7),rng.uniform(5.1,8.25))
        knots = max(2,round(fps*.42))
        t_samples = [(j,j/max(1.,fps)) for j in range(1-knots, frames+knots*2,knots)]
        for obj in col.objects:
            if obj.data.shape_keys or not obj.data.vertices:
                continue
            original = np.empty((len(obj.data.vertices),3),dtype=np.float32)
            obj.data.vertices.foreach_get('co',original.ravel())
            x,y,z = original.T
            vertical = np.clip((z-pivot)/(h-pivot),0.,1.06)
            radius = np.clip(np.sqrt(x*x+y*y)*2/d,0.,1.16)
            loose = np.minimum(vertical*6.,1.) * radius**1.67
            local = ((x*1.47-y*.94+z*.87)*(7./h) + phi).astype(np.float32)
            obj.shape_key_add(name='Basis',from_mix=False)
            for mode,period in enumerate(periods):
                key = obj.shape_key_add(name=('Canopy bend','Twig sway')[mode],from_mix=False)
                key.slider_min = -1.
                key.slider_max = 1.
                displaced = original.copy()
                if mode==0:
                    amp = travel*(vertical**1.67+.42*loose)
                    displaced[:,0] += amp*cos(theta)
                    displaced[:,1] += amp*sin(theta)
                    displaced[:,2] -= amp*x*(.86/h)
                else:
                    amp = travel*(.32*vertical**1.26+.42*loose)
                    displaced[:,0] += amp*np.sin(local+.2)
                    displaced[:,1] += amp*np.cos(local*.7+theta)
                    displaced[:,2] += amp*.51*np.cos(local+.19)
                key.data.foreach_set("co",displaced.ravel())
                for j,sec in t_samples:
                    phase = sec*tau/period+phi+mode*1.62
                    # Dissimilar low-frequency gusts, smoothly interpolated.
                    key.value = .66*sin(phase)+.23*sin(phase*1.87+1.11)+.11*sin(phase*2.74+phi)
                    key.keyframe_insert('value',frame=j)
                count += 1
            obj.data.shape_keys.name = 'BNU wind | '+obj.name.split(' | ',1)[1]
            obj.data.shape_keys.animation_data.action.name = obj.data.shape_keys.name
            obj.data.update()
    return count
