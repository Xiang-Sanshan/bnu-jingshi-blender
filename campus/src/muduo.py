"""Centenary sculpture of BNU.  Local +Y faces the square, Z is height in metres.
All meshes are built in place, including inscriptions on both sides.
Run after clearing a new scene.  Adds only the '01 | Muduo' hierarchy.
"""
import bpy
import bmesh
from mathutils import Vector
from math import sin, cos, sqrt, pi, asin, atan2, tau
from random import Random
from pathlib import Path

scene = bpy.context.scene
rng = Random(19020908)

def col(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or scene.collection).children.link(c)
    return c

root = col("01 | Muduo")
metal = col("01.1 | 紫铜雕塑",root)
stone = col("01.2 | 花岗石台座",root)
script = col("01.3 | 篆书与题刻",root)
rail = col("01.4 | 不锈钢护栏",root)

def substance(name, base, sheen, rough, kind=None):
    mat=bpy.data.materials.new('MD · '+name)
    mat.diffuse_color=(*base,1)
    mat.metallic=sheen
    mat.roughness=rough
    mat.use_nodes=True
    tree=mat.node_tree
    bs=tree.nodes.get("Principled BSDF")
    bs.inputs['Base Color'].default_value=(*base,1)
    bs.inputs['Metallic'].default_value=sheen
    bs.inputs['Roughness'].default_value=rough
    if not kind: return mat
    def node(t,x,y):
        n=tree.nodes.new('ShaderNode'+t)
        n.location=(x,y)
        return n
    def link(a,ai,b,bi):
        tree.links.new(a.outputs[ai], b.inputs[bi])
    coord=node('TexCoord',-1300,10)
    def noise(scale,det,y,stretch=None):
        n=node('TexNoise',-870,y)
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=det
        n.inputs['Roughness'].default_value=.67
        if stretch:
            v=node('VectorMath',-1090,y);v.operation='MULTIPLY'
            v.inputs[1].default_value=stretch
            link(coord,'Object',v,0);link(v,0,n,0)
        else: link(coord,'Object',n,0)
        return n
    def ramp(n,stops,x,y):
        r=node('ValToRGB',x,y)
        a=r.color_ramp.elements
        for i,(p,c) in enumerate(stops):
            e=a[i] if i<2 else a.new(p)
            e.position=p
            e.color=(*c,1)
        link(n,'Fac',r,'Fac')
        return r
    def mul(n,f):
        return tuple(e*f for e in n)
    def mix(a,b,amount,y,op='MULTIPLY'):
        m=node('MixRGB',-330,y)
        m.blend_type=op
        m.inputs[0].default_value=amount
        link(a,0,m,1);link(b,0,m,2)
        return m
    if kind in ('copper','rim','boss'):
        # Oxidised, worked sheet copper. The real surface is largely matte,
        # with cool dry oxide, worn high points and a few local wash marks.
        # All scales are in metres in the actual casting's local coordinates.
        rim=kind=='rim'
        large=noise(1.75,5,795)
        large.inputs['Distortion'].default_value=.22
        scale=ramp(large,[(.22,(.045,.042,.042)),(.36,(.055,.055,.057)),(.49,(.059,.064,.069)),
                    (.596,(.067,.075,.084)),(.711,(.065,.078,.083)),(.83,(.105,.114,.121))],-630,795)
        rain=noise(6.,4.6,414,(1.,1.,.72))
        rain.inputs['Distortion'].default_value=.21
        dapple=ramp(rain,[(.23,(.71,.75,.74)),(.38,(.86,.87,.89)),(.55,(1.,1.,1.)),
                  (.657,(1.14,1.13,1.13)),(.714,(1.58,1.6,1.56)),(.76,(2.52,2.56,2.58))],-625,445)
        body=mix(scale,dapple,.41,680)
        body.location.x=-370
        cloud=noise(36.8,4.3,65)
        spots=ramp(cloud,[(.2,(.76,.71,.66)),(.36,(.87,.84,.82)),(.58,(1.,1.,1.)),
                         (.68,(1.135,1.157,1.16)),(.745,(1.5,1.65,1.69)),(.795,(2.5,2.52,2.51))],-625,98)
        color=mix(body,spots,.53,590)
        color.location.x=-114
        if rim:
            # Gently exposed copper on the raised, weathered fillets only.
            hue=node('MixRGB',110,595);hue.blend_type='MIX'
            hue.inputs[0].default_value=.08
            hue.inputs[2].default_value=(.155,.142,.12,1)
            link(color,0,hue,1);color=hue
        # Variation in gloss follows the oxide film. No vertical brushed channels.
        gloss=ramp(large,[(.22,(.426,)*3),(.44,(.571,)*3),(.6,(.616,)*3),(.8,(.695,)*3)],-625,-247)
        oxidation=ramp(rain,[(.27,(.759,)*3),(.51,(.604,)*3),(.63,(.486,)*3),(.75,(.31,)*3)],-360,-218)
        pits=ramp(cloud,[(.22,(.414,)*3),(.41,(.544,)*3),(.59,(.616,)*3),(.78,(.79,)*3)],-615,-960)
        scatter=mix(gloss,pits,.43,-260,'MIX');scatter.location.x=-117
        if kind=='boss':
            # Shifts of gloss along the row of bosses, with local oxide
            # spotting. The two bands do not share a uniform sky highlight.
            wear=ramp(large,[(.23,(.285,)*3),(.424,(.394,)*3),(.59,(.641,)*3),(.733,(.72,)*3)],-310,-1240)
            scatter=mix(wear,pits,.31,-713,'MIX')
            scatter.location.x=103
            worn=ramp(rain,[(.29,(.43,.44,.43)),(.482,(.857,.889,.90)),(.65,(1.44,1.48,1.53)),
                       (.735,(2.71,2.8,2.59))],-302,-1526)
            color=mix(color,worn,.58,201)
            color.location.x=117
            # Each separately worked boss has a different exposure history.
            # Vary the oxide film on the object, keeping incident light shared.
            age=node('Attribute',-625,-1880);age.attribute_name='Oxide exposure'
            patina=node('ValToRGB',-349,-1850)
            ae=patina.color_ramp.elements
            ae[0].color=(.292,.292,.292,1);ae[1].color=(.742,.742,.742,1)
            link(age,'Fac',patina,'Fac')
            scatter=mix(scatter,patina,.62,-1012,'MIX')
            scatter.location.x=129
            pigment=node('ValToRGB',-348,-2110)
            ae=pigment.color_ramp.elements
            ae[0].color=(.75,.69,.64,1);ae[1].color=(1.53,1.59,1.59,1)
            link(age,'Fac',pigment,'Fac')
            color=mix(color,pigment,.77,-1410)
            color.location.x=136
        if kind in ('copper','boss'):
            # Recesses, drainage below the letters and the fillets at the rods.
            # Both attributes vanish on unworked parts sharing this material.
            tarnish=node('Attribute',-154,-2370);tarnish.attribute_name='Recess tarnish'
            polish=node('Attribute',-154,-2610);polish.attribute_name='Worked edge'
            def local_film(n,attr,rgb,xx,yy):
                layer=node('MixRGB',xx,yy)
                link(attr,'Fac',layer,0);link(n,0,layer,1)
                layer.inputs[2].default_value=(*rgb,1.)
                return layer
            color=local_film(color,tarnish,(.016,.024,.022),315,1094)
            color=local_film(color,polish,(.153,.155,.155),539,1094)
            scatter=local_film(scatter,tarnish,(.787,)*3,315,-785)
            scatter=local_film(scatter,polish,(.287,)*3,539,-785)
            oxidation=local_film(oxidation,tarnish,(.231,)*3,315,-1090)
        link(scatter,0,bs,'Roughness');link(oxidation,0,bs,'Metallic')
        # Very low amplitude forming ripples under fine granular oxide.
        fine=noise(478,2.7,-617)
        slow=node('Bump',-335,-585)
        slow.inputs['Strength'].default_value=.47
        slow.inputs['Distance'].default_value=.00192
        link(rain,'Fac',slow,'Height')
        micro=node('Bump',-101,-564)
        micro.inputs['Strength'].default_value=.44
        micro.inputs['Distance'].default_value=.00054
        link(cloud,'Fac',micro,'Height');link(slow,0,micro,'Normal')
        dist=.000197;strength=.416
        bs.location=(899,365)
        tree.nodes.get('Material Output').location=(1291,383)
    elif kind=='stone':
        large=noise(8,5,470)
        cl=ramp(large,[(.27,mul(base,.76)),(.7,mul(base,1.09))],-625,460)
        fine=noise(165,3,60)
        p=ramp(fine,[(.28,(.04,)*3),(.37,(.15,)*3),(.455,(.79,)*3),(.57,(1.18,)*3),(.637,(1.70,)*3),(.75,(1.93,)*3)],-640,140)
        color=mix(cl,p,.90,415)
        dist=.00068;strength=.28
    else:
        fine=noise(155,3,10)
        color=ramp(fine,[(.24,mul(base,.65)),(.73,mul(base,1.30))],-575,265)
        dist=.00027;strength=.2
    link(color,0,bs,'Base Color')
    bump=node('Bump',-275,-260)
    bump.inputs['Strength'].default_value=strength
    bump.inputs['Distance'].default_value=dist
    if kind in ('copper','rim','boss'):
        link(micro,0,bump,'Normal')
        bump.location=(137,-334)
    link(fine,'Fac',bump,'Height')
    link(bump,0,bs,'Normal')
    return mat

cu=substance("着色紫铜 · 氧化层",(.079,.073,.066),.75,.46,'copper')
edge=substance("磨光铜棱",(.086,.078,.072),.79,.4,'rim')
aged=substance("铎乳 · 灰化紫铜",(.069,.065,.062),.72,.55,'boss')
join=substance("焊缝",(.068,.061,.052),.41,.68)
gran=substance("芝麻灰 · 台面",(.353,.333,.323),.025,.48,'stone')
grana=substance("芝麻灰 · 侧板",(.285,.269,.253),.02,.52,'stone')
granb=substance("灰红花岗石 · 立面",(.224,.207,.208),.018,.47,'stone')
dark=substance("石材嵌缝",(.075,.064,.061),0,.79)
gold=substance("题字 · 金箔",(.79,.565,.194),.57,.41,'grain')
oldgold=substance("题字 · 背刻",(.59,.421,.17),.48,.53,'grain')
steel=substance("不锈钢 · 亚光",(.52,.515,.489),.83,.265)
glint=substance("不锈钢 · 抛光帽",(.69,.678,.646),.95,.157)
paint=substance("护栏印字",(.024,.024,.021),.03,.52)

class Batch:
    def __init__(self):
        self.v=[]; self.f=[]; self.s=[]
    def add(self,verts,faces,smooth=False):
        st=len(self.v)
        self.v.extend(verts)
        for p in faces:
            self.f.append(tuple(i+st for i in p))
            self.s.append(smooth)
    def loft(self,loops,smooth=False,cap=True,close=False):
        loops=list(loops)
        n=len(loops[0])
        f=[]
        for j in range(len(loops)-(0 if close else 1)):
            a=j*n;b=(j+1)%len(loops)*n
            f.extend((a+i,a+(i+1)%n,b+(i+1)%n,b+i) for i in range(n))
        if cap and not close:
            f.extend((tuple(reversed(range(n))),tuple(range(n*(len(loops)-1),n*len(loops)))))
        self.add([p for loop in loops for p in loop],f,smooth)
        if cap and not close:
            self.s[-2:]=[False,False]
    def block(self,x,y,z,w,d,h):
        self.loft([[(x+u*w/2,y+v*d/2,z+q*h/2) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]] for q in [-1,1]])
    def rod(self,p,q,r,n=14,r2=None):
        p,q=Vector(p),Vector(q)
        axis=(q-p).normalized()
        a=axis.orthogonal().normalized()
        b=axis.cross(a)
        self.loft([[tuple(c+(a*cos(tau*i/n)+b*sin(tau*i/n))*r0) for i in range(n)] for c,r0 in [(p,r),(q,r2 or r)]],True)
    def ball(self,p,r,n=28,m=18):
        x,y,z=p
        v=[(x+r*cos(tau*i/n)*sin(pi*j/m),y+r*sin(tau*i/n)*sin(pi*j/m),z-r*cos(pi*j/m)) for j in range(1,m) for i in range(n)]
        k=len(v)
        v.extend(((x,y,z-r),(x,y,z+r)))
        f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m-2) for i in range(n)]
        f.extend((k,(i+1)%n,i) for i in range(n))
        f.extend((k+1,k-n+i,k-n+(i+1)%n) for i in range(n))
        self.add(v,f,True)
    def make(self,name,m,c,bev=0,seg=2):
        if not self.v: return None
        dat=bpy.data.meshes.new("MD · "+name)
        dat.from_pydata(self.v,[],self.f)
        dat.materials.append(m)
        if any(self.s):
            dat.polygons.foreach_set("use_smooth",self.s)
        bm=bmesh.new()
        bm.from_mesh(dat)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(dat)
        bm.free()
        dat.update()
        o=bpy.data.objects.new(dat.name,dat)
        c.objects.link(o)
        if bev:
            md=o.modifiers.new('圆角','BEVEL')
            md.limit_method='ANGLE'
            md.angle_limit=.44
            md.width=bev;md.segments=seg
            md.harden_normals=True
            md.use_clamp_overlap=True
        return o

def lin(a,b,t): return a+(b-a)*t

# The lower arch sweeps a circular segment; the two side plates stay open
# around it instead of closing off the aperture with a solid bell profile.
arc=Batch()
for a,b in [(-1.118,-.55),(-.55,0),(0,.55),(.55,1.118)]:
    arc.loft([[(r*sin(t),y,.31+r*cos(t)) for r,y in [(2.982,-.337),(3.275,-.337),(3.275,.337),(2.982,.337)]] for t in [lin(a,b,k/32) for k in range(33)]])
arc.make("底部拱梁",cu,metal,.007,3)

bands=[(5.58,2.68,1.321,.595),(7.50,2.347,1.205,.448),(9.37,2.022,1.068,.446),(11.2,1.715,.946,.409)]
def rad(z):
    i=0 if z<=7.5 else (1 if z<=9.37 else 2)
    a,b=bands[i:i+2]
    return tuple(lin(a[j],b[j],(z-a[0])/(b[0]-a[0])) for j in (1,2))

def ellipse(z,t,d=0):
    a,b=rad(z)
    return ((a+d)*cos(t),(b+d)*sin(t),z)
for k,(z,a,b,h) in enumerate(bands):
    ring=Batch()
    ring.loft([[ellipse(z+off,t,d) for d,off in [(0,-h/2),(0,h/2),(-.132,h/2),(-.132,-h/2)]] for t in [tau*j/192 for j in range(192)]],close=True)
    ring.make(['下沿','回纹下环','回纹上环','上沿'][k],cu,metal,.009,3)
    if k not in (1,2): continue
    ornaments=Batch()
    for j in [-1,1]:
        ornaments.loft([[ellipse(z+j*(h/2-.018)+dz,t,d) for d,dz in [(-.006,-.009),(.014,-.009),(.014,.009),(-.006,.009)]] for t in [tau*i/184 for i in range(184)]],close=True)
    # Meander follows the actual arc of the band, not a planar decal.
    n=40 if k==1 else 36
    lengths=[0.]
    for i in range(1,1201):
        t=(i-.5)*tau/1200
        lengths.append(lengths[-1]+sqrt((a*sin(t))**2+(b*cos(t))**2)*tau/1200)
    from bisect import bisect_left
    def along(f):
        d=lengths[-1]*(f%1)
        i=max(1,bisect_left(lengths,d))
        return (i-1+(d-lengths[i-1])/(lengths[i]-lengths[i-1]))*tau/1200
    for idx in range(n):
        if abs(cos(along((idx+.5)/n)))<.34:
            continue
        # Tangent plane tracing, upper and lower coils turn into one
        # another at the centre, including the short internal return.
        # Work from the inboard tip outwards, then the mirrored lower coil.
        wid=lengths[-1]/n
        shift=.008*sin(idx*3.31)+.004*cos(idx*7.16)
        arm=[(.379+shift,.654),(.744,.654),(.744,.733),
             (.235,.733),(.235,.586),(.912,.586),
             (.912,.878),(.062,.878),(.062,.503)]
        cr=arm+[(1-u,1-v) for u,v in arm[::-1]]
        dims=[(u*wid,v*h) for u,v in cr]
        loops=[]
        for k0,(u,v) in enumerate(dims):
            bef=dims[max(0,k0-1)];aft=dims[min(len(dims)-1,k0+1)]
            def nv(a0,b0):
                dx=b0[0]-a0[0];dy=b0[1]-a0[1]
                span=sqrt(dx*dx+dy*dy)
                return (-dy/span,dx/span) if span>1e-8 else (0.,0.)
            nx,ny=nv(bef,(u,v));tx,ty=nv((u,v),aft)
            def ringsection(u,v,nx,ny,factor=1.):
                wear=.902+.09*cos(idx*3.62)+.085*sin(53.*u+19.*v)
                profile=[(-.0104,-.0038),(-.0099,0),(-.0086,.00078),(-.0067,.00257),(-.0051,.00323),
                        (0.,.00357),(.0051,.00323),(.0067,.00257),(.0086,.00078),(.0099,0),(.0104,-.0038)]
                # Roll the nib down to the ring, narrowing on the way.
                # A short width taper gives a continuous rounded silhouette.
                width=.42+.58*(factor*(2.-factor))**.5
                return [ellipse(z+v+ny*off*width-h*.5,along((idx+(u+nx*off*width)/wid)/n),
                              d if d<0 else (wear*factor)*(d+.00055)-.00055) for off,d in profile]
            # Keep a matched pair of vertical sections either side of the
            # transition so the end normal cannot reach into the long rail.
            if k0==0 or k0==len(dims)-1:
                outline=[(.000,0.),(.002,.09),(.005,.25),(.008,.46),(.011,.666),(.014,.84),(.017,.963),(.020,1.)]
                if k0==0:
                    for d0,factor in outline:
                        loops.append(ringsection(u-ty*d0,v+tx*d0,tx,ty,factor))
                else:
                    for d0,factor in reversed(outline):
                        loops.append(ringsection(u+ny*d0,v-nx*d0,nx,ny,factor))
            else:loops.append(ringsection(u,v,nx+tx,ny+ty))
            span=max(abs(aft[0]-u),abs(aft[1]-v))
            count=int(span/.031)
            if span>.073:
                for sub in range(1,count+1):
                    t0=sub/(count+1.)
                    loops.append(ringsection(lin(u,aft[0],t0),lin(v,aft[1],t0),tx,ty))
        firstface=len(ornaments.s)
        ornaments.loft(loops,True)
        for q in (0,len(loops)-2):
            for k2 in range(len(loops[0])):ornaments.s[firstface+q*len(loops[0])+k2]=False
    ornaments.make("环带回纹 "+str(k),edge,metal)

def side(z,t,s,thickness):
    a,b=rad(z)
    return (s*(a-.067-.114*t*t-thickness),t*(.585-.028*(z-1.8)),z)
for sign in [-1,1]:
    leg=Batch()
    leg.loft([[side(z,t,sign,d) for d,sg in [(0,1),(.313,-1)] for t in [sg*(k/16-1) for k in range(33)]] for z in [1.784,3.27,5.49,7.5,9.36,11.12]])
    leg.make("左翼侧梁" if sign>0 else "右翼侧梁",cu,metal,.009,3)

def face(x,z,s,d):
    a,b=rad(z)
    return (-s*x,s*(b*sqrt(max(.2,1-(x/a)**2))+.028+d),z)
for sign in [1,-1]:
    panel=Batch();lip=Batch()
    sections=[5.83,6.65,7.5,8.48,9.37,10.24,11.09]
    panel.loft([[face(rad(z)[0]*.345*t,z,sign,d) for d,sg in [(0,1),(-.119,-1)] for t in [sg*(j/24-1) for j in range(49)]] for z in sections])
    if sign<0:panel.make("背面题字承板",cu,metal,.008,3)
    for j in [-1,1]:
        lip.loft([[face(j*(rad(z)[0]*.345+x),z,sign,d) for x,d in [(-.022,-.004),(-.010,.011),(.002,.011),(.003,-.01)]] for z in sections])
    lip.make("承板压边",edge,metal,.002,2)

strings=Batch();beads=Batch()
for s in [-1,1]:
    for t in [-1,1]:
        for f in [.485,.670,.832]:
            def point(z):
                a,b=rad(z)
                return (s*(a-.06)*f,t*(b-.065)*sqrt(1-f*f),z)
            for j in range(3):
                z0=bands[j][0]+bands[j][3]*.5-.024
                z1=bands[j+1][0]-bands[j+1][3]*.5+.024
                strings.rod(point(z0),point(z1),.0151,28)
                mid=(z0+z1)*.5
                for end,sg in ((z0,1),(z1,-1),(mid-.146,-1),(mid+.146,1)):
                    strings.rod(point(end),point(end+sg*.023),.022,28,.0153)
                for pole in (-1,1):
                    # Blend the end of the rod into the boss. A small rolled
                    # fillet gives the joint a visible contact highlight.
                    rings=[]
                    for dz,rr in ((.153,.029),(.156,.031),(.1592,.0285),(.161,.023),(.165,.019),(.168,.016),(.167,.014)):
                        xj,yj,zj=point(mid+pole*dz)
                        rings.append([(xj+rr*cos(tau*k/32),yj+rr*sin(tau*k/32),zj+.00051*sin(5*tau*k/32+mid)) for k in range(32)])
                    strings.loft(rings,True)
                start=len(beads.v)
                beads.ball(point(mid),.158,52,36)
                origin=Vector(point(mid))
                phase=.671*j+3.15*t+f*51+s*.532
                for iv in range(start,len(beads.v)):
                    diff=Vector(beads.v[iv])-origin
                    x,y,z=diff.normalized()
                    # Small forming deviations on a life-size metal ball.
                    dr=.00131*sin(x*5.72+z*3.18+phase)*cos(y*3.81-z*1.96)
                    dr+=.00039*sin(y*13.65+phase*1.5)*sin(x*11.18-z*9.82)
                    beads.v[iv]=tuple(origin+diff*(1.+dr/.158))
rods=strings.make("贯杆 · 三乘三排列",cu,metal).data
rod_stain=rods.attributes.new('Recess tarnish','FLOAT','POINT')
for v in rods.vertices:
    g=v.co.z
    r=min(abs(abs(g-.5*(a[0]+b[0]+.5*(a[3]-b[3])))-.158) for a,b in zip(bands,bands[1:]))
    rod_stain.data[v.index].value=.8*max(1.-r/.049,0.)
bead_mesh=beads.make("铎乳 · 三十六枚",aged,metal).data
# Flood connected components after normal repair, avoiding any assumptions
# about vertex order during BMesh conversion.
oxide=bead_mesh.attributes.new('Oxide exposure','FLOAT','POINT')
exposed=Random(20230104)
islands=[]
seen=set()
adj=[[] for v in bead_mesh.vertices]
for ed in bead_mesh.edges:
    i,j=ed.vertices
    adj[i].append(j);adj[j].append(i)
for v in bead_mesh.vertices:
    if v.index in seen:continue
    stack=[v.index];group=[]
    while stack:
        i=stack.pop()
        if i in seen:continue
        seen.add(i);group.append(i);stack.extend(adj[i])
    islands.append(group)
assert len(islands)==36
seam=bead_mesh.attributes.new('Recess tarnish','FLOAT','POINT')
oxide=bead_mesh.attributes['Oxide exposure']
for group in islands:
    middle=sum((bead_mesh.vertices[j].co.z for j in group))/len(group)
    avg=exposed.uniform(.112,.859)
    for j in group:
        q=(bead_mesh.vertices[j].co.z-middle)/.158
        oxide.data[j].value=max(0.,min(1.,avg+.162*q-.12*q*q))
        seam.data[j].value=min(.94,max(0.,(abs(q)-.91)*10.))
del adj,seen,islands
cap=Batch()
for z0,z1,r0,r1 in [(10.46,11.12,.437,.42),(11.12,11.32,.422,.41),(11.32,11.51,.405,.391),(11.516,11.97,.386,.32),(11.97,12,.32,.3)]:
    cap.rod((0,0,z0),(0,0,z1),r0,72,r1)
cap.block(0,0,10.94,3.21,.303,.27)
cap.block(0,0,10.935,.31,1.77,.276)
cap.make("顶钮与横撑",cu,metal,.008,2)

# Two lower stone courses, eight shorter treads and two sloping inscriptions.
plinth=Batch();clad=Batch();reveals=Batch();coping=Batch();steps=Batch()
def row_of_slabs(batch,x0,x1,y0,y1,z0,z1,n=1,gap=.003):
    for i in range(n):
        l=lin(x0,x1,i/n); r=lin(x0,x1,(i+1)/n)
        batch.block((l+r)/2,(y0+y1)/2,(z0+z1)/2,(r-l)-gap,(y1-y0)-gap,z1-z0)

for j in [0,1]:
    x=6-j*.345;y=4.8-j*.345
    z0=j*.24
    plinth.block(0,0,z0+.11,x*2-.044,y*2-.044,.227)
    for s in [-1,1]:
        for a,b in [(x*s, (x-.028)*s)]:
            for i in range(8):
                clad.block((a+b)/2,lin(-y+.031,y-.031,(i+.5)/8),z0+.096,.028,(2*y-.062)/8-.003,.191)
        row_of_slabs(clad,-x,x,min(s*y,s*(y-.031)),max(s*y,s*(y-.031)),z0,z0+.193,10,.002)
    row_of_slabs(coping,-x-.021,x+.021,-y-.021,y+.021,z0+.192,z0+.24,12)

def slope(x,z,s,off=0):
    return (-s*x,s*(1.96+1.39*(1.8-z)/1.32+off),z)

for s in [1,-1]:
    n,m=(8,1) if s>0 else (16,2)
    for i in range(n):
        x0=lin(-3.965,3.965,i/n)+.0017
        x1=lin(-3.965,3.965,(i+1)/n)-.0017
        for j in range(m):
            z0=.48+1.32*j/m+.001
            z1=.48+1.32*(j+1)/m-.001
            coping.loft([[slope(x,z,s,d) for x,d in [(x0,0),(x1,0),(x1,-.105),(x0,-.105)]] for z in (z0,z1)])
    for d in [-1,1]:
        for j in range(8):
            xo=5.505-.052*j
            x0,x1=sorted((3.966*d,xo*d))
            y=4.26-.286*j
            y0,y1=sorted(((y-.313)*s,y*s))
            top=.48+.165*(j+1)
            steps.block((x0+x1)*.5,(y0+y1)*.5-.009*s,top-.109,x1-x0-.006,y1-y0-.018,.118)
            # Stepped granite nosing, a recessed undercut and a bedding joint.
            coping.block((x0+x1)*.5+d*.013,(y0+y1)*.5+.014*s,top-.019,x1-x0+.022,y1-y0+.004,.038)
            reveals.block((x0+x1)*.5,(y0+y1)*.5-.008*s,top-.044,x1-x0-.002,y1-y0-.012,.012)
            ya,yb=sorted((s*(y-.3005),s*(y-.015)))
            # Triangular granite cheek continues under each tread.  A
            # wedge keeps the exterior flush along the full stair run.
            clad.loft([[(d*xx,yy,z) for xx,yy in [(3.967,ya),(xo0,ya),(xo0,yb),(3.967,yb)]] for z,xo0 in [(.48,5.557),(top-.050,xo-.002)]])
        # Canted flank facia, matching the taper of the stair landings.
        for j in range(6):
            y0=lin(-1.972,1.972,j/6)+.0017;y1=lin(-1.972,1.972,(j+1)/6)-.0017
            if s>0:
                clad.loft([[(d*(x-dx),y,z) for dx,y in [(0,y0),(0,y1),(.49,y1),(.49,y0)]] for z,x in [(.48,5.557),(1.744,5.121)]])
plinth.loft([[(x,y,z) for x,y in [(-3.962,-dep),(3.962,-dep),(3.962,dep),(-3.962,dep)]] for z,dep in [(.48,3.334),(1.778,1.963)]])
plinth.block(0,0,1.112,10.183,3.869,1.261)
for s in [-1,1]:
    # Under the hand-cut stone panels.
    plinth.block(s*4.543,0,1.105,1.159,3.927,1.226)
for i in range(4):
    row_of_slabs(coping,-5.135,5.135,lin(-1.975,1.975,i/4),lin(-1.975,1.975,(i+1)/4),1.741,1.8,10,.0027)
reveals.make("踏步下滴水线与阴缝",dark,stone,.001,2)
plinth.make("台基内衬与暗缝",dark,stone)
clad.make("外侧饰板",grana,stone,.002,2)
coping.make("台面与刻字斜板",gran,stone,.00175,2)
steps.make("两翼八级踏步",granb,stone,.0025,2)

bar=Batch();finial=Batch();plate=Batch()
for sid in range(4):
    points=[(-6.8,-5.4),(6.8,-5.4),(6.8,5.4),(-6.8,5.4)]
    (x0,y0),(x1,y1)=points[sid],points[(sid+1)%4]
    n=8 if sid%2==0 else 6
    def rp(t,z): return (lin(x0,x1,t),lin(y0,y1,t),z)
    for z,r in [(.166,.0165),(.854,.0275)]:
        bar.rod(rp(0,z),rp(1,z),r,16)
    for j in range(n):
        f=j/n
        for h0,h1,r in [(-.002,.012,.049),(.012,.035,.038),(.035,.898,.0275),(.886,.906,.035),(.906,.928,.021),(.923,.941,.028)]:
            bar.rod(rp(f,h0),rp(f,h1),r,20)
        finial.ball(rp(f,.968),.041,20,12)
        for u in range(1,12):
            f0=(j+u/12)/n
            bar.rod(rp(f0,.167),rp(f0,.85),.013,12)
for s in [-1,1]:
    for x in [-4.83,4.83]:
        plate.block(x,s*5.42,.724,.458,.014,.176)
bar.make("护栏 · 立柱与横杆",steel,rail)
finial.make("护栏 · 球形端饰",glint,rail)
plate.make("护栏 · 安全提示牌",steel,rail,.004,2)

# Front seal script.  Construct smooth relief contours on the curved
# vertical plaque.  All paths here are hand laid out; no reference
# photographs or masks are embedded in the file.
def chased_copper(paths):
    """Continuous repoussé. Cut the seal *out of the panel's section*.
    Signed distance to the measured outlines controls a small rolled foot,
    a convex shoulder, and only then the crown. There is no front cap
    floating over a duplicated face. Negative X is to the viewer's right.
    """
    import numpy as np
    xx=np.linspace(-.345,.345,491)
    zz=np.unique(np.concatenate([np.linspace(5.83,6.93,22),np.linspace(6.93,8.21,353),
         np.linspace(8.21,8.92,11),np.linspace(8.92,9.91,285),np.linspace(9.91,11.09,23)]))
    ab=np.array([rad(t) for t in zz])
    # Smooth the tiny change of slope where a band crosses the face.
    for level in (7.50,9.37):
        mask=np.where(abs(zz-level)<.12)[0]
        for k in mask:
            t=zz[k]-level
            pa,pb,pc=[np.array(rad(level+s)) for s in (-.12,0,.12)]
            ab[k]=pb+t*(pc-pa)/.24+(pc+pa-2*pb)*(.25+.25*(t/.12)**2)
    x=ab[:,0,None]*xx
    z=np.broadcast_to(zz[:,None],x.shape)
    skin=ab[:,1,None]*np.sqrt(1.-xx**2)+.028
    field=np.zeros_like(x)
    for pts,high,depth,hole in paths:
        pts=np.array(pts,dtype='d')
        for _ in range(3):
            q=np.roll(pts,-1,axis=0)
            pts=np.stack((pts*.812+q*.188,pts*.188+q*.812),axis=1).reshape(-1,2)
        p=np.empty_like(pts)
        u,v=pts[:,0],pts[:,1]
        t=v-(211. if high else 538.)
        p[:,0]=(u-((323. if high else 335.)+.053*t))/((166. if high else 171.)+.025*t)
        p[:,1]=(9.37 if high else 7.52)-t/(172. if high else 181.)
        imin,imax=np.searchsorted(zz,(p[:,1].min()-.056,p[:,1].max()+.056))
        xs=x[imin:imax];zs=z[imin:imax]
        inside=np.zeros_like(xs,dtype=bool)
        d2=np.full(xs.shape,.06**2)
        for (x0,z0),(x1,z1) in zip(p,np.roll(p,-1,axis=0)):
            dz=z1-z0;dx=x1-x0
            if abs(dz)>1.e-10:
                a,b=np.searchsorted(zz[imin:imax],sorted((z0,z1)))
                if b>a:inside[a:b]^=xs[a:b]<(x0+dx*((zs[a:b]-z0)/dz))
            a,b=np.searchsorted(zz[imin:imax],[min(z0,z1)-.06,max(z0,z1)+.06])
            if a==b:continue
            # Restrict the distance test to nearby columns. The casting tapers.
            spread=ab[imin+a:imin+b,0]
            bounds=[(min(x0,x1)-.06)/s for s in (spread.min(),spread.max())]+[(max(x0,x1)+.06)/s for s in (spread.min(),spread.max())]
            c,d=np.searchsorted(xx,[min(bounds),max(bounds)])
            if d<=c:continue
            u=xs[a:b,c:d]-x0;v=zs[a:b,c:d]-z0
            t=np.clip((u*dx+v*dz)/(dx*dx+dz*dz+1e-16),0.,1.)
            dd=(u-t*dx)**2+(v-t*dz)**2
            np.minimum(d2[a:b,c:d],dd,out=d2[a:b,c:d])
        dist=np.sqrt(d2)*np.where(inside,1.,-1.)
        # A chased shoulder has tiny breaks in the turn of the tool.
        # Vary the radius along the contour, preserving the flat counters.
        # Sample a common field on the sheet. Sine bands become visible
        # in glancing light. Smooth scattered offsets also keep the small
        # breaks in slope from continuing straight across the letter.
        def scatter(scale,seed):
            rng=np.random.default_rng(seed)
            table=rng.uniform(-1.,1.,(160,160))
            gx=(xs+.73)/scale
            gy=(zs-6.)/scale
            u=np.floor(gx).astype(int)%159
            v=np.floor(gy).astype(int)%159
            a,b=gx%1.,gy%1.
            a=a*a*(3.-2.*a)
            b=b*b*(3.-2.*b)
            return ((1.-a)*table[v,u]+a*table[v,u+1])*(1.-b)+((1.-a)*table[v+1,u]+a*table[v+1,u+1])*b
        strike=.69*scatter(.125,1902)+.31*scatter(.0491,731)
        # The large outer turns spread gently. The folded inner counters
        # return faster. Broader changes follow the raised areas of the die.
        sweep=scatter(.257,601)
        dist=dist+.0024*strike+.0015*sweep
        if hole:dist=-dist
        run=.91+.207*sweep+.125*strike+.154*np.tanh((xs-.09)*4.8)
        if hole:run*=.86
        d=dist/np.clip(run,.66,1.21)
        t=np.clip((d+.003)/.027,0.,1.)
        dome=.98*(1.-(1.-np.clip((d+.010)/.059,0.,1.))**2)
        # The free edge dies down into a shallow valley, then into the sheet.
        channel=.00081*(1.+.48*strike)*np.exp(-((d+.007)/.0092)**2)
        blend=.192+.111*sweep
        mound=depth*(1.+.024*strike+.044*sweep)*(blend*(t*t*(3.-2.*t))+(1.-blend)*dome)-channel
        if hole:
            field[imin:imax]=np.minimum(field[imin:imax],mound)
        else:
            mask=dist>-.036
            patch=field[imin:imax]
            patch[mask]=np.where(patch[mask]==0,mound[mask],np.maximum(patch[mask],mound[mask]))
    # A minute, slow departure from the theoretical ellipse. No directional grooves.
    offset=.0022*(np.sin(x*16.+z*3.)*.49+np.sin(x*7.7-z*13.2)*.49+np.cos(x*13.+z*11.)*.23)
    # Local planishing dents, concentrated above the crown where the sheet
    # turns sharply into the die. Short, overlapping marks have varied axes.
    tool=Random(190241)
    for j in range(287):
        if j<36:
            cx=tool.gauss(-.039,.135);cz=tool.gauss(8.225,.077)
            reach=tool.uniform(.016,.099);width=tool.uniform(.012,.042)
            phi=tool.uniform(-2.1,1.88);depth=tool.uniform(-.00116,.000913)
            if j%3==0:reach=width*1.16;depth=-abs(depth)
        else:
            cx=tool.uniform(-.701,.701);cz=tool.uniform(6.99,9.85)
            reach=tool.uniform(.024,.134);width=tool.uniform(.013,.081)
            phi=tool.uniform(-pi,pi);depth=tool.uniform(-.00134,.0009)
        a,b=np.searchsorted(zz,[cz-2.8*reach-.12,cz+2.8*reach+.12])
        u=x[a:b]-cx;v=z[a:b]-cz
        dist=((cos(phi)*u+sin(phi)*v)/reach)**2+((cos(phi)*v-sin(phi)*u)/width)**2
        offset[a:b]+=depth*np.exp(-dist)
    # Gentle polish of the die along the blended contours.
    for _ in range(4):
        field[1:-1,1:-1]=.5*field[1:-1,1:-1]+.125*(field[:-2,1:-1]+field[2:,1:-1]+field[1:-1,:-2]+field[1:-1,2:])
    h,w=field.shape
    front=np.stack((-x,skin+field+offset,z),axis=2).reshape(-1,3)
    idx=np.arange(w*h).reshape(h,w)
    ids=idx[:-1,:-1].ravel()
    faces=np.stack((ids,ids+1,ids+1+w,ids+w),axis=1)
    # Form a lightweight solid back with the same perimeter. The edge ribs
    # cap the narrow returns. All faces belong to a single watertight sheet.
    edgeids=np.concatenate((idx[0,:-1],idx[:-1,-1],idx[-1,:0:-1],idx[:0:-1,0]))
    back=front[edgeids].copy()
    back[:,1]=skin.ravel()[edgeids]-.119
    rear=np.arange(len(back))+len(front)
    sidefaces=np.stack((edgeids,rear,np.roll(rear,-1),np.roll(edgeids,-1)),axis=1)
    # Back follows the tapered section with matching rows and no long planar cap.
    backward=np.full((h,w),-1,dtype=int)
    backward.ravel()[edgeids]=rear
    smallrows=np.unique(np.r_[0,np.arange(1,h-1,18),h-1])
    inside=(len(smallrows)-2)*(w-2)
    backward[smallrows[1:-1],1:-1]=np.arange(inside).reshape(len(smallrows)-2,w-2)+len(front)+len(back)
    centers=np.stack((-x,skin-.119,z),axis=2)[smallrows[1:-1],1:-1,:].reshape(-1,3)
    allvs=np.concatenate((front,back,centers))
    aux=[]
    for a,b in zip(smallrows,smallrows[1:]):
        for k in range(1,w-2):
            aux.append((backward[a,k],backward[b,k],backward[b,k+1],backward[a,k+1]))
        aux.append(tuple(backward[a:b+1,0])+(backward[b,1],backward[a,1]))
        aux.append((backward[a,-2],backward[b,-2])+tuple(backward[a:b+1,-1][::-1]))
    name="MD · 正面承板与锤揲篆书"
    data=bpy.data.meshes.new(name)
    data.from_pydata(allvs.tolist(),[],faces.tolist()+sidefaces.tolist()+aux)
    data.materials.append(cu)
    smooth=np.zeros(len(data.polygons),dtype=bool);smooth[:len(faces)]=True
    data.polygons.foreach_set('use_smooth',smooth)
    data.update()
    assert not data.validate(verbose=False)
    # Sheet coordinates. Oxide clings to the inner foot of each bend and
    # collects along the rolled lip. Run-off leaves a taper below ledges.
    # Subtract the sheet before measuring the local rise.
    dz,dx=np.gradient(field,zz,x[0])
    grade=np.hypot(dz,dx)
    turn=np.gradient(dz,zz,axis=0)+np.gradient(dx,x[0],axis=1)
    base=np.clip(turn/43.,0.,1.)*np.clip(1.-field/.016,0.,1.)
    lipmark=np.exp(-((ab[:,0,None]*.345-abs(x)-.022)/.009)**2)
    rust=base*.58+lipmark*.66
    g=np.random.default_rng(199911)
    drift=g.uniform(0.,1.,w)
    drift=np.convolve(drift,[.12,.19,.38,.19,.12],mode='same')
    drift=np.clip((drift-.43)*3.2,0.,1.)
    stream=np.zeros_like(field)
    for row in range(h-2,-1,-1):
        on_edge=base[row]*np.clip(-dz[row]*1.6,0.,1.)
        stream[row]=np.maximum(on_edge,stream[row+1]*np.exp(-(zz[row+1]-zz[row])/.085))
    rust+=stream*(.04+.41*drift)
    glints=np.clip(-turn/42.,0.,1.)*np.clip(grade*1.9,0.,1.)
    for name0,strength in [('Recess tarnish',rust),('Worked edge',glints*.29)]:
        channel=data.attributes.new(name0,'FLOAT','POINT')
        weight=np.zeros(len(allvs),np.float32)
        weight[:w*h]=np.clip(strength,0.,.84).ravel()
        channel.data.foreach_set('value',weight)
    ob=bpy.data.objects.new(name,data);metal.objects.link(ob)
    ob['Crown_m']=round(float(field.max()),5);ob['Gauge_m']=.119
    ob['Section']='The relief and apron share vertices. Approximate profile based on the low-angle photograph.'
    print("MD RELIEF",len(data.vertices),len(data.polygons),ob['Crown_m'],flush=True)
def letter_sections():
    # Upper seal: two open counters in the left-hand form. The right-hand
    # vertical, curved shoulders and downward hooks share one contour.
    left=[(217,157),(217,147),(223,142),(232,142),(238,145),(242,157),
          (289,153),(300,155),(302,162),(304,192),(302,199),(297,202),
          (247,203),(247,215),(291,213),(302,215),(305,223),(307,261),
          (304,271),(291,276),(233,279),(222,275),(218,265)]
    ctr1=[(247,168),(283,166),(287,169),(287,185),(284,188),(248,190)]
    ctr2=[(248,230),(283,228),(288,232),(289,249),(285,253),(248,254)]
    right=[(308,158),(310,151),(330,147),(363,147),(390,150),(418,154),
           (424,159),(426,170),(424,177),(410,177),(382,173),(382,199),
           (405,202),(422,209),(430,218),(434,261),(430,268),(422,267),
           (416,262),(413,245),(410,230),(403,225),(383,221),(386,260),
           (383,271),(374,275),(365,274),(359,267),(357,222),
           (335,219),(331,224),(331,244),(328,251),(318,252),(312,246),
           (310,218),(315,206),(324,201),(355,198),(357,171),(318,171),(309,169)]
    bottom=[(208,616),(213,573),(220,525),(227,481),(233,468),(244,462),
        (276,460),(302,461),(309,456),(315,445),(326,440),(344,440),(357,446),
        (365,456),(378,460),(415,463),(429,469),(440,479),(447,496),
        (453,541),(461,590),(468,619),(468,628),(457,626),(442,616),
        (434,602),(425,550),(419,516),(415,506),(406,499),(385,494),
        (392,531),(402,571),(412,601),(417,612),(412,620),(398,621),
        (385,613),(372,589),(363,555),(355,518),(345,499),(338,493),
        (330,495),(327,515),(320,548),(308,579),(294,606),(282,619),
        (267,618),(265,611),(270,601),(283,561),(291,517),(291,495),
        (279,485),(262,486),(258,501),(255,543),(246,586),(235,615),(219,625),(207,622)]
    return [(left,True,.0324,False),(ctr1,True,.0324,True),(ctr2,True,.0324,True),
            (right,True,.0338,False),(bottom,False,.0396,False)]
chased_copper(letter_sections())


# Narrow, widening and tapering brush strokes on the sloping front slab.
def stroke(batch,proj,pts,depth=.004,samples=4):
    def sample(p,q,a,b,t):
        return tuple(.5*((2*y)+(z-x)*t+(2*x-5*y+4*z-w)*t*t+(3*y-x-3*z+w)*t*t*t) for x,y,z,w in zip(p,q,a,b))
    knot=[pts[0],*pts,pts[-1]]
    run=[sample(*knot[j:j+4],i/samples) for j in range(len(pts)-1) for i in range(samples)]+[pts[-1]]
    loops=[]
    for j,(x,y,w) in enumerate(run):
        left,right=run[max(j-1,0)],run[min(j+1,len(run)-1)]
        dx=right[0]-left[0];dy=right[1]-left[1]
        r=max(.18,w)*.5/max(sqrt(dx*dx+dy*dy),.001)
        loops.append([proj(x+dy*r*k,y-dx*r*k,z) for k,z in [(-1,-.0015),(1,-.0015),(1,depth),(-1,depth)]])
    batch.loft(loops)

def handwriting(x,y,d):
    return slope((x-540)*7.93/(974+.51*(y-1150)),1.14-(y-1150)*.0077,1,d+.0018)
g=Batch()
paths=[
 # 木
 [(95,1143,3),(101,1141,6),(129,1138,6),(144,1137,8),(147,1140,2)],
 [(121,1116,3),(126,1120,9),(121,1140,7),(113,1172,8),(110,1194,5),(108,1189,2)],
 [(118,1143,5),(105,1159,8),(91,1171,6),(79,1177,1)],
 [(117,1146,5),(130,1163,8),(142,1171,7),(148,1175,1)],
 # 鐸
 [(236,1112,2),(237,1118,8),(225,1132,6),(207,1148,.6)],
 [(233,1124,3),(242,1129,6),(246,1133,1)],
 [(219,1142,3),(227,1139,5),(238,1137,4)],
 [(207,1154,4),(225,1149,5),(239,1146,3)],
 [(227,1139,4),(224,1156,6),(220,1171,4)],
 [(209,1157,2),(214,1164,6),(214,1168,2)],
 [(235,1153,5),(228,1163,1)],
 [(207,1174,4),(218,1171,7),(235,1164,2)],
 [(248,1126,1),(248,1136,5),(248,1140,2)],
 [(249,1127,4),(271,1121,6),(276,1124,6),(272,1137,4)],
 [(256,1125,3),(256,1136,3)],[(265,1123,3),(263,1136,3)],
 [(248,1139,3),(261,1136,4),(273,1135,4)],
 [(257,1136,5),(254,1154,5)],
 [(244,1147,3),(253,1145,5),(269,1142,3)],
 [(238,1155,4),(259,1151,5),(276,1149,4)],
 [(243,1158,4),(247,1163,4)],[(266,1152,5),(260,1160,2)],
 [(237,1166,3),(250,1163,4),(267,1160,3)],
 [(234,1176,2),(249,1172,5),(266,1171,4)],
 [(253,1163,5),(249,1180,5),(245,1196,1)],
 # 金
 [(352,1113,2),(353,1119,9),(337,1139,7),(317,1157,2)],
 [(351,1119,4),(369,1130,7),(390,1138,8),(395,1139,1)],
 [(337,1145,3),(352,1141,6),(365,1140,3)],
 [(331,1159,4),(352,1154,6),(372,1153,3)],
 [(351,1142,4),(350,1155,8),(347,1174,5)],
 [(333,1163,3),(338,1170,7),(339,1174,2)],
 [(367,1158,2),(366,1163,6),(356,1171,1)],
 [(322,1178,4),(343,1176,7),(361,1173,6),(377,1175,2)],
 # 聲
 [(465,1128,2),(477,1126,4),(495,1122,3)],[(485,1111,3),(485,1115,6),(481,1133,3)],
 [(468,1136,3),(487,1131,4)],[(462,1144,4),(483,1139,4),(487,1141,3),(481,1150,3)],
 [(464,1144,4),(459,1162,4),(449,1178,1)],[(465,1153,2),(483,1149,3)],
 [(474,1143,3),(473,1151,2)],[(491,1136,1),(495,1125,4),(503,1122,4),(502,1132,4),(513,1131,3)],
 [(489,1139,3),(505,1136,4),(499,1146,4),(484,1156,1)],
 [(490,1142,3),(503,1153,5),(516,1157,1)],
 [(469,1161,2),(488,1156,5),(502,1156,3)],[(474,1161,5),(471,1181,3)],
 [(471,1168,3),(487,1164,3)],[(470,1175,2),(485,1172,3)],[(462,1184,3),(482,1179,5),(500,1178,2)],
 [(488,1157,3),(487,1164,5),(483,1189,5),(480,1203,1)],
 # 一
 [(576,1146,3),(585,1145,7),(607,1144,9),(620,1146,3)],
 # 百
 [(690,1136,4),(700,1133,7),(731,1130,9),(743,1132,2)],
 [(717,1131,4),(712,1140,7),(705,1146,1)],[(710,1145,3),(709,1156,8),(710,1175,6)],
 [(710,1147,5),(728,1144,8),(731,1147,7),(727,1172,7),(724,1178,3)],
 [(710,1160,3),(723,1156,5)],[(710,1173,4),(727,1170,6)],
 # 年
 [(837,1105,3),(834,1113,9),(823,1126,3)],[(831,1123,3),(849,1119,8),(863,1118,3)],
 [(823,1137,3),(842,1133,7),(864,1131,5)],[(832,1136,6),(831,1149,6)],
 [(811,1154,2),(825,1149,7),(857,1145,9),(872,1145,8),(879,1148,1)],
 [(847,1121,4),(846,1134,8),(852,1170,9),(856,1194,2)]]
for path in paths:stroke(g,handwriting,path)
g.make("启功题字 · 木鐸金聲一百年",gold,script)

# Use local type outlines for the secondary, smaller inscriptions. Convert
# immediately to mesh, and remove the task's temporary type datablocks.
def chosen_font(options):
    for name in options:
        fn=Path('C:/Windows/Fonts')/name
        if fn.is_file(): return bpy.data.fonts.load(str(fn),check_existing=False)
    return None

kaiti=chosen_font(['simkai.ttf','STKAITI.TTF','simsun.ttc'])
hei=chosen_font(['simhei.ttf','simkai.ttf'])
font_cache={}
def glyph(batch,ch,font,x,y,w,h,mapper,depth=.002,quality=3):
    if not font:return
    key=(ch,font.name,quality)
    if key not in font_cache:
        data=bpy.data.curves.new('MD Temporary glyph','FONT')
        data.body=ch;data.font=font;data.extrude=.01 if depth else 0
        data.resolution_u=quality
        ob=bpy.data.objects.new('MD Temporary',data)
        script.objects.link(ob)
        ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh=bpy.data.meshes.new_from_object(ev)
        verts=[v.co.copy() for v in mesh.vertices]
        polys=[tuple(f.vertices) for f in mesh.polygons]
        if verts:
            left=min(v.x for v in verts); right=max(v.x for v in verts)
            top=max(v.y for v in verts); bottom=min(v.y for v in verts)
            coords=[((a-left)/(right-left)-.5,(b-bottom)/(top-bottom)-.5,c/.02+.5) for a,b,c in verts]
        else: coords=[]
        font_cache[key]=(coords,polys)
        bpy.data.meshes.remove(mesh)
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.curves.remove(data)
    v,f=font_cache[key]
    batch.add([mapper(x+u*w,y+p*h,(depth+.0015)*q-.0015 if depth else .002) for u,p,q in v],f)

relief=Batch()
for i,ch in enumerate('木鐸金聲一百年'):
    glyph(relief,ch,kaiti,0,[10.59,9.93,9.27,8.57,7.99,7.51,6.73][i],.435 if i<2 else .49,.075 if ch=='一' else .483,lambda x,z,d:face(x,z,-1,d),.041,5)
relief.make('铎背 · 木鐸金聲一百年',cu,script,.002,2)
signature=Batch()
for i,ch in enumerate('启功敬颂'):
    glyph(signature,ch,kaiti,3.39,1.451-i*.2,.151,.143,lambda x,z,d:slope(x,z,1,d),.004)
for x0,z0,w,h in [(-3.76,1.41,.105,.18),(3.753,1.1,.119,.135)]:
    for i in range(9):
        x=x0+(i-4)*w/8
        for j in range(5):
            z=z0+(j-2)*h/5
            if j in (0,4) or i in (0,8) or rng.random()>.48:
                signature.loft([[slope(x+dx,z+dz,1,off) for dx,dz in [(-.006,-h*.091),(.006,-h*.091),(.006,h*.091),(-.006,h*.091)]] for off in [-.001,.003]])
signature.make("题款与印章",gold,script)
warning=Batch()
for s in [-1,1]:
    for x in [-4.83,4.83]:
        for j,ch in enumerate("严禁翻越"):
            glyph(warning,ch,hei,x+(j-1.5)*.093,.724,.076,.081,lambda x,z,d:(-s*x,s*(5.427+d),z),.0018,2)
warning.make("严禁翻越",paint,rail)
# The reverse has lower contrast gilding. Follow the photographed vertical
# layout of the poem. Small body text below the heading on the far left
# is represented by weathered chisel marks rather than invented wording.
ins=Batch()
def back(x,z,d):
    return slope(x,z,-1,d)
def scratch(x,z,w,h,k):
    for i in range(k):
        dx=(rng.random()-.5)*w*.69
        dz=(rng.random()-.5)*h*.69
        sx=rng.uniform(.07,.32)*w
        sz=rng.uniform(.04,.17)*h
        if i%3==0:sx,sz=sz*.3,sx
        else:sz*=.44
        off=rng.uniform(-.35,.35)
        ins.add([back(x+dx+sx*a,z+dz+sz*b+a*off*sx,.002) for a,b in [(-1,-.65),(.86,-1.2),(1,.76),(-.82,1)]],[(0,1,2,3)])
# Upper couplets checked against the BNU History Office. The remaining
# columns and lettering positions follow the stone photographs.
columns=['新松千尺益','青葱旧校','仍留木铎','声四害蹄','亢徒践踏群','贤教泽倍','峥嵘励耘',
         '遗著今传','诵乐育高','堂久得名','从此更延','千百载中','华师范有','殊荣']
for i,content in enumerate(columns):
    x=3.652-i*.35
    n=len(content)
    for j,ch in enumerate(content):
        z=1.55-j*.85/(n-1) if n>2 else 1.537-j*.536
        glyph(ins,ch,kaiti,x,z,.154,.145,back,.002,2)
for i,content in enumerate(('北京师范大学','百年校庆','公元两千零二年','启功敬颂')):
    for j,ch in enumerate(content):
        glyph(ins,ch,kaiti,-1.185-i*.158,1.128+((len(content)-1)*.5-j)*.128,.10,.097,back,.002,2)
for i,ch in enumerate('北京师范大学百年纪念碑碑记'):
    glyph(ins,ch,kaiti,-2.85+(i-6)*.117,1.585,.084,.076,back,.002,1)
for row in range(11):
    for j in range(23 if row<10 else 7):
        scratch(-3.703+j*.075,1.437-.072*row,.059,.051,8)
for i,ch in enumerate('二〇〇二年九月八日'):
    glyph(ins,ch,kaiti,-2.55+i*.068,.60,.056,.043 if ch!='一' else .007,back,.002,1)
ins.make('碑记 · 可辨题诗与风化笔痕',oldgold,script)
for tmp_font in [kaiti,hei]:
    if tmp_font and not tmp_font.users: bpy.data.fonts.remove(tmp_font)
