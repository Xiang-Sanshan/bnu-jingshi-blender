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
    if kind=='copper':
        # Brown, rubbed high points in the areas between old rain streaks.
        large=noise(2.8,5,500,(1.65,1.65,.55))
        scale=ramp(large,[(.25,(.059,.062,.058)),(.38,(.063,.061,.056)),(.5,base),(.61,(.072,.067,.060)),(.73,(.067,.071,.065))],-610,500)
        streak=noise(21,4,160,(1.9,1.9,.22))
        tint=ramp(streak,[(.2,(.59,.54,.50)),(.41,(.80,.75,.72)),(.57,(.97,.98,.99)),(.68,(1.3,1.4,1.4)),(.721,(2.1,2.1,2.02)),(.77,(8.4,8.5,7.2))],-610,160)
        color=mix(scale,tint,.41,470)
        fine=noise(265,3,-205)
        dist=.00092;strength=.35
        gloss=ramp(streak,[(.26,(.43,)*3),(.76,(.625,)*3)],-600,-110)
        link(gloss,0,bs,'Roughness')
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
    link(fine,'Fac',bump,'Height')
    link(bump,0,bs,'Normal')
    return mat

cu=substance("着色紫铜 · 氧化层",(.064,.059,.052),.53,.53,'copper')
edge=substance("磨光铜棱",(.09,.084,.074),.61,.47,'grain')
join=substance("焊缝",(.068,.061,.052),.41,.68)
gran=substance("芝麻灰 · 台面",(.353,.333,.323),.025,.48,'stone')
grana=substance("芝麻灰 · 侧板",(.309,.287,.284),.02,.45,'stone')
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
    n=44 if k==1 else 40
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
        # Two interlocking squared spirals on each repeat.
        for flip in [-1,1]:
            for x0,y0,x1,y1 in [(.04,.885,.947,.885),(.947,.885,.947,.558),(.947,.558,.225,.558),(.225,.558,.225,.72),(.225,.72,.736,.72)]:
                if flip<0: x0,y0,x1,y1=1-x0,1-y0,1-x1,1-y1
                ua,ub=sorted((x0,x1));va,vb=sorted((y0,y1))
                ornaments.loft([[ellipse(z+(p-.5)*h,t,d) for p,d in [(va-.023,-.002),(va-.023,.012),(vb+.023,.012),(vb+.023,-.002)]] for t in [along((idx+lin(ua-.034,ub+.034,q/3))/n) for q in range(4)]])
    ornaments.make("环带回纹 "+str(k),edge,metal,.0017,1)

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
    panel.make("正面篆字承板" if sign>0 else "背面题字承板",cu,metal,.008,3)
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
                strings.rod(point(z0),point(z1),.0218,16)
                beads.ball(point((z0+z1)*.5),.158,36,22)
strings.make("贯杆 · 三乘三排列",cu,metal)
beads.make("铎乳 · 三十六枚",cu,metal)
cap=Batch()
for z0,z1,r0,r1 in [(10.46,11.12,.437,.42),(11.12,11.32,.422,.41),(11.32,11.51,.405,.391),(11.516,11.97,.386,.32),(11.97,12,.32,.3)]:
    cap.rod((0,0,z0),(0,0,z1),r0,72,r1)
cap.block(0,0,10.94,3.21,.303,.27)
cap.block(0,0,10.935,.31,1.77,.276)
cap.make("顶钮与横撑",cu,metal,.008,2)

# Two lower stone courses, eight shorter treads and two sloping inscriptions.
plinth=Batch();clad=Batch();coping=Batch();steps=Batch()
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
            steps.block((x0+x1)*.5,(y0+y1)*.5,top-.106,x1-x0-.006,y1-y0-.014,.169)
            coping.block((x0+x1)*.5,(y0+y1)*.5-.005*s,top-.023,x1-x0-.003,y1-y0+.01,.046)
            ya,yb=sorted((s*(y-.3005),s*(y-.015)))
            # Triangular granite cheek continues under each tread.  A
            # wedge keeps the exterior flush along the full stair run.
            clad.loft([[(d*xx,yy,z) for xx,yy in [(3.967,ya),(xo0,ya),(xo0,yb),(3.967,yb)]] for z,xo0 in [(.48,5.557),(top-.047,xo+.009)]])
        # Canted flank facia, matching the taper of the stair landings.
        for j in range(6):
            y0=lin(-1.972,1.972,j/6)+.0017;y1=lin(-1.972,1.972,(j+1)/6)-.0017
            if s>0:
                clad.loft([[(d*(x-dx),y,z) for dx,y in [(0,y0),(0,y1),(.49,y1),(.49,y0)]] for z,x in [(.48,5.557),(1.786,5.133)]])
plinth.loft([[(x,y,z) for x,y in [(-3.962,-dep),(3.962,-dep),(3.962,dep),(-3.962,dep)]] for z,dep in [(.48,3.334),(1.778,1.963)]])
plinth.block(0,0,1.112,10.183,3.869,1.261)
for s in [-1,1]:
    # Under the hand-cut stone panels.
    plinth.block(s*4.543,0,1.105,1.159,3.927,1.226)
for i in range(4):
    row_of_slabs(coping,-5.135,5.135,lin(-1.975,1.975,i/4),lin(-1.975,1.975,(i+1)/4),1.741,1.8,10,.0027)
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
def outline(batch,coords,proj,depth=.046,smooth=2):
    from mathutils.geometry import tessellate_polygon
    for it in range(smooth):
        w=[]
        for i,p in enumerate(coords):
            q=coords[(i+1)%len(coords)]
            for f in (.19,.81):w.append((lin(p[0],q[0],f),lin(p[1],q[1],f)))
        coords=w
    n=len(coords)
    verts=[(x,y,h) for h in (-.003,depth) for x,y in coords]
    faces=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    for tri in tessellate_polygon([[Vector((x,y,0)) for x,y in coords]]):
        faces.append(tuple(tri))
        faces.append(tuple(j+n for j in reversed(tri)))
    # A large, flat triangulation would cut through the convex bronze
    # panel. Split the surface into narrow strips before wrapping it.
    mesh=bmesh.new()
    vert=[mesh.verts.new(v) for v in verts]
    for f in faces:mesh.faces.new([vert[i] for i in f])
    for i in range(481,614,6):
        bmesh.ops.bisect_plane(mesh,geom=list(mesh.faces)+list(mesh.edges)+list(mesh.verts),plane_co=(i,0,0),plane_no=(1,0,0),dist=.00001)
    mesh.verts.index_update()
    batch.add([proj(*v.co) for v in mesh.verts],[[v.index for v in f.verts] for f in mesh.faces])
    mesh.free()

seal=Batch()
def upper(x,y,d):return face((x-547)/87,9.37-(y-397)/75,1,d)
def lower(x,y,d):return face((x-544)/94,7.52-(y-530)/84,1,d)
for path in [
 [(504,387),(506,381),(532,378),(534,383),(533,395),(532,396),(513,399),(511,396),(514,392),(525,391),(525,386),(511,388),(508,390)],
 [(503,406),(507,402),(530,400),(531,402),(529,414),(525,416),(501,419),(498,417),(501,413),(520,411),(521,406),(507,409)],
 [(537,381),(540,377),(553,379),(559,382),(557,385),(547,384),(541,383)],
 [(537,392),(541,390),(556,392),(560,396),(561,412),(558,414),(555,413),(552,400),(547,397),(544,397),(544,407),(540,411),(536,408)],
 [(569,383),(573,380),(588,382),(592,386),(591,390),(572,388),(569,389)],
 [(565,394),(571,392),(589,395),(594,399),(595,415),(592,418),(588,416),(586,403),(577,401),(573,409),(571,418),(566,420),(563,416),(566,404)]
]:
    outline(seal,path,upper,.042)
outline(seal,[
 (478,555),(485,540),(492,516),(495,498),(502,492),(526,489),(536,482),(545,481),
 (554,485),(563,488),(589,491),(596,496),(602,518),(608,542),(614,551),(612,556),
 (605,555),(596,543),(588,519),(584,508),(575,503),(566,504),(564,511),(569,528),
 (578,548),(576,554),(569,554),(559,543),(548,517),(545,510),(541,506),(537,511),
 (533,529),(524,549),(516,556),(509,554),(510,548),(520,525),(523,510),(520,504),
 (511,504),(506,509),(500,531),(491,551),(485,557)],lower,.045)
seal.make("篆书 · 师大",cu,script,.006,3)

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
