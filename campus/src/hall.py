"""BNU Beijing, front Main Building and teaching/office tower.

Standalone scene addition. Native units are metres. The recessed front entrance
is set back from the facade line Y=0 and the square extends toward -Y.
No external assets or scene-level operators are required.
"""
import bpy
from math import sin, cos, pi, radians, ceil
from mathutils import Vector
from random import Random
from collections import defaultdict

rand = Random(20020906)
wear = Random(19520908)

def collection(name, parent):
    child = bpy.data.collections.new(name)
    parent.children.link(child)
    return child

HALL = collection('02 | Main Hall', bpy.context.scene.collection)
SC = {k: collection('H' + k, HALL) for k in (
    '1  前主楼 · 中座', '2  西翼', '3  东翼', '4  入口 · 挑空门厅',
    '5  大挑檐 · 屋面', '6  采光顶 · 网架', '7  后主楼 · 裙房',
    '8  后主楼 · 塔楼', '9  后主楼 · 冠部', '0  设置与小品')}
C = list(SC.values())

def color(rgb, mul=1.0):
    return tuple((x/255.0)**2.2 * mul for x in rgb) + (1.0,)

def mat(name, rgb, rough=.5, metal=0, *, tile=None, transparent=0, glow=0):
    m = bpy.data.materials.new('H · ' + name)
    m.use_nodes = True
    m.diffuse_color = color(rgb)
    m.roughness, m.metallic = rough, metal
    nt = m.node_tree
    p = nt.nodes.get('Principled BSDF')
    p.location = (300,100)
    p.inputs['Base Color'].default_value = color(rgb)
    p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = rough
    out = nt.nodes.get('Material Output')
    out.location = (940, 130)
    def new(t, x, y):
        nn = nt.nodes.new('ShaderNode'+t)
        nn.location = (x,y)
        return nn
    def wire(a,b):
        nt.links.new(a,b)
    if tile:
        # Architectural panel grid uses object metres, so relocating the group
        # leaves the panels registered across the facade. Swap X for Y at returns.
        sx, sz = tile
        loc = new('TexCoord',-1410,320)
        xyz = new('SeparateXYZ',-1220,350)
        wire(loc.outputs['Object'],xyz.inputs[0])
        total = new('Math', -1020,350)
        total.operation = 'ADD'
        wire(xyz.outputs['X'],total.inputs[0])
        wire(xyz.outputs['Y'],total.inputs[1])
        uv = new('CombineXYZ',-820,380)
        # Use a separate planar mapping on soffits, coping and horizontal returns.
        normal = new('SeparateXYZ',-1190,890)
        wire(loc.outputs['Normal'],normal.inputs[0])
        top = new('Math',-1010,890)
        top.operation = 'ABSOLUTE'
        wire(normal.outputs['Z'],top.inputs[0])
        for i,channels in enumerate(((total.outputs[0],xyz.outputs['X']),
                                     (xyz.outputs['Z'],xyz.outputs['Y']))):
            sw = new('MixRGB',-830,900+i*205)
            wire(top.outputs[0],sw.inputs[0])
            for channel,source in enumerate(channels): wire(source,sw.inputs[channel+1])
            wire(sw.outputs[0],uv.inputs[i])
        b = new('TexBrick',-610,450)
        b.offset=0.0
        wire(uv.outputs[0],b.inputs[0])
        spread=.19 if name.startswith('屋面') else .108
        for s,v in {'Scale':1.0, 'Color1':color(rgb,1-spread), 'Color2':color(rgb,1+spread),
          'Mortar':color(rgb,.29), 'Mortar Size':.0067,
          'Mortar Smooth':.65,'Brick Width':sx,'Row Height':sz}.items():
            b.inputs[s].default_value=v
        speck = new('TexNoise',-730,-130)
        speck.inputs['Scale'].default_value = 85
        speck.inputs['Detail'].default_value = 2.5
        wire(loc.outputs['Object'],speck.inputs[0])
        shade = new('MixRGB',-180,300)
        shade.blend_type='MULTIPLY'
        shade.inputs[0].default_value=.23
        wire(b.outputs['Color'],shade.inputs[1])
        wire(speck.outputs[0],shade.inputs[2])
        # Rain-washed strips and irregular weathering over several panels.
        # Streaks are narrow along X/Y and continuous along the vertical.
        stretch = new('VectorMath',-1190,-395)
        stretch.operation='MULTIPLY'
        stretch.inputs[1].default_value = (2.28,2.28,.236)
        wire(loc.outputs['Object'],stretch.inputs[0])
        stripes = new('TexNoise',-980,-385)
        stripes.inputs['Scale'].default_value = 1.0
        stripes.inputs['Roughness'].default_value = .58
        stripes.inputs['Detail'].default_value = 3.0
        wire(stretch.outputs[0],stripes.inputs[0])
        stain = new('ValToRGB',-742,-462)
        st=stain.color_ramp
        st.elements[0].position=.26
        st.elements[0].color=(.39,.33,.26,1)
        st.elements[1].position=.60
        st.elements[1].color=(1,1,1,1)
        st.elements.new(.41).color=(.836,.81,.77,1)
        wire(stripes.outputs[0],stain.inputs[0])
        patches = new('TexNoise',-1190,-795)
        patches.inputs['Scale'].default_value = .23
        patches.inputs['Detail'].default_value = 4.0
        patches.inputs['Roughness'].default_value = .58
        wire(loc.outputs['Object'],patches.inputs[0])
        rain = new('MixRGB',-392,715)
        rain.blend_type='MULTIPLY'
        wire(patches.outputs[0],rain.inputs[0])
        wire(shade.outputs[0],rain.inputs[1])
        wire(stain.outputs[0],rain.inputs[2])
        weather = new('MixRGB',-155,714)
        weather.blend_type='MULTIPLY'
        weather.inputs[0].default_value=.223
        wire(rain.outputs[0],weather.inputs[1])
        wire(patches.outputs[0],weather.inputs[2])
        # Vary surface finish across slabs, and darken the irregular splash zone.
        roughmap = new('MapRange',-190,-675)
        roughmap.inputs['To Min'].default_value=max(.2,rough-.213)
        roughmap.inputs['To Max'].default_value=rough+.167
        wire(patches.outputs[0],roughmap.inputs[0])
        wire(roughmap.outputs[0],p.inputs['Roughness'])
        wet = new('MapRange',-360,-930)
        wet.inputs['From Min'].default_value=.077
        wet.inputs['From Max'].default_value=.71
        wet.inputs['To Min'].default_value=.53
        wet.inputs['To Max'].default_value=0.
        wire(xyz.outputs['Z'],wet.inputs[0])
        splash=new('MixRGB',83,645)
        splash.blend_type='MULTIPLY'
        wire(wet.outputs[0],splash.inputs[0])
        wire(weather.outputs[0],splash.inputs[1])
        wire(stripes.outputs[0],splash.inputs[2])
        wire(splash.outputs[0],p.inputs['Base Color'])
        bump = new('Bump',-100,-80)
        bump.invert=True
        bump.inputs['Strength'].default_value=.25
        bump.inputs['Distance'].default_value=.028
        wire(b.outputs['Fac'],bump.inputs['Height'])
        wire(bump.outputs['Normal'],p.inputs['Normal'])
    if transparent:
        # A coated sheet with paired, parallel air/glass boundaries. Use
        # a single transmission lobe to avoid flickering stochastic alpha.
        skylight=rough>.3
        mirror=transparent<.25 and not skylight
        density=.655 if mirror else (.66 if skylight else .772-.575*transparent)
        tint=tuple(v**density for v in color(rgb))
        sheen=metal*(.415 if mirror else .242)
        r=rough*.78 if skylight else max(.026,rough*.43)
        m.diffuse_color=tint
        m.roughness,m.metallic=r,sheen
        p.inputs['Base Color'].default_value=tint
        p.inputs['Roughness'].default_value=r
        p.inputs['Metallic'].default_value=sheen
        p.inputs['IOR'].default_value=1.003
        p.inputs['Transmission Weight'].default_value=.41 if skylight else (.717 if mirror else .936)
        p.inputs['Coat Weight'].default_value=.237 if skylight else .51
        p.inputs['Coat IOR'].default_value=1.49
        p.inputs['Coat Roughness'].default_value=.035
        noise = new('TexNoise',-450,-100)
        loc = new('TexCoord',-680,-100)
        noise.inputs['Scale'].default_value=.48
        noise.inputs['Detail'].default_value=1.8
        wire(loc.outputs['Object'], noise.inputs[0])
        bump = new('Bump',-110,-100)
        bump.inputs['Strength'].default_value=.17
        bump.inputs['Distance'].default_value=.045
        wire(noise.outputs[0],bump.inputs['Height'])
        wire(bump.outputs['Normal'],p.inputs['Normal'])
        wire(bump.outputs['Normal'],p.inputs['Coat Normal'])
    if glow:
        p.inputs['Emission Color'].default_value=color(rgb)
        p.inputs['Emission Strength'].default_value=glow
    return m

cream = mat('花岗岩 · 浅暖灰',(197,190,180),.47,tile=(.98,.615))
white = mat('后楼 · 浅花岗岩',(211,202,189),.53,tile=(1.0,.65))
band = mat('水平腰线 · 芝麻灰',(166,162,154),.46,tile=(.98,.485))
basalt = mat('台基 · 火烧石',(135,132,126),.66,tile=(.98,.40))
fascia = mat('檐头 · 暖灰',(203,194,174),.48,tile=(.705,.689))
joint = mat('密封条',(61,57,53),.65)
roofTile = mat('屋面 · 水泥砖',(172,174,169),.67,tile=(.92,.92))
soffit = mat('铝板 · 象牙白',(208,204,192),.36,.19)
coffer = mat('檐下镂纹',(146,140,127),.51,.11)
spine = mat('采光天井 · 钢管',(77,76,68),.38,.62)
node = mat('钢球节点',(53,53,51),.41,.49)
chrome = mat('拉丝钢',(178,179,170),.28,.78)
silver = mat('银灰窗框',(189,192,185),.37,.40)
graphite = mat('金属压条',(56,65,67),.28,.67)
black = mat('暗槽',(22,25,26),.87)
doorMetal = mat('古铜门框',(126,110,87),.31,.67)
vinyl = mat('防撞标条',(187,198,191),.45,.26)
lamp = mat('筒灯',(249,242,216),.22,.13,glow=1.6)
office = [mat('中空玻璃 %d'%i,rgb,.045+rand.random()*.05,.22+rand.random()*.35,
      transparent=.43+rand.random()*.18) for i,rgb in enumerate(
      [(45,57,62),(104,123,129),(86,106,115),(35,44,47),(58,78,82),(92,112,121)])]
lowe = [mat('幕墙玻璃 %d'%i,rgb,.043,.69,transparent=.15+rand.random()*.08) for i,rgb in enumerate(
        [(87,103,105),(73,98,101),(85,112,111),(74,100,102)])]
skylight = mat('半透磨砂采光顶',(135,140,134),.42,.08,transparent=.14)
sheers = [mat('亚麻帘 %d'%i,rgb,.92,glow=light) for i,(rgb,light) in enumerate(
        [((152,149,132),.045),((216,209,191),.155),((197,200,193),.092),
         ((128,140,141),.028),((225,224,212),.242)])]
plaster = mat('内墙',(146,139,128),.91)
shadow = [mat('窗后 %d'%i,rgb,.72) for i,rgb in enumerate(
        [(37,32,28),(48,53,53),(52,45,36),(28,33,37),(56,54,49)])]
carpet = mat('地垫 · 暗绛',(113,28,34),.92)
binders=[mat('卷宗 %d'%i,c,.78) for i,c in enumerate(((68,85,108),(173,159,132),(113,62,48),(76,91,81)))]
daylamp=mat('办公室灯管',(229,236,222),.41,glow=.68)
wood=mat('阅览桌沿',(135,102,78),.62)
pots=mat('陶盆',(135,72,47),.73)
leaf=mat('室内绿植',(62,86,45),.57)

# Geometry is batched by construction trade rather than by window.
cubeIndices = ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
counts = [0,0,0]
class Batch:
    def __init__(self, collection, prefix):
        self.collection = collection
        self.prefix = prefix
        self.groups = defaultdict(lambda: ([],[],[],{}))
    def primitive(self, label, material, verts, faces):
        v,f,mi,slots = self.groups[label]
        n = len(v)
        v.extend(verts)
        slot = slots.setdefault(material,len(slots))
        f.extend(tuple(i+n for i in face) for face in faces)
        mi.extend([slot]*len(faces))
    def box(self, label, m, x, y, z, a,b,c):
        if min(a,b,c)<.0002: return
        l,r=x-a/2,x+a/2
        s,n=y-b/2,y+b/2
        u,v=z-c/2,z+c/2
        self.primitive(label,m,((l,s,u),(r,s,u),(r,n,u),(l,n,u),
                                (l,s,v),(r,s,v),(r,n,v),(l,n,v)),cubeIndices)
    def plane(self, label, m, verts):
        self.primitive(label,m,verts,[(0,1,2,3)])
    def sweep(self,label,m,sections,closed=False):
        # Each station is a counterclockwise section in local (inward, up).
        # A closed path shares its mitres, avoiding coincident corner end caps.
        n=len(sections[0])
        vertices=[p for station in sections for p in station]
        faces=[]
        for k in range(len(sections) if closed else len(sections)-1):
            a,b=k*n,((k+1)%len(sections))*n
            for i in range(n):
                j=(i+1)%n
                faces.append((a+i,a+j,b+j,b+i))
        if not closed:
            faces.extend((tuple(reversed(range(n))),tuple(range(len(vertices)-n,len(vertices)))))
        self.primitive(label,m,vertices,faces)
    def beam(self,label,m,start,end,r,n=7,r2=None):
        u = Vector(start)
        v = Vector(end)
        axis = (v-u).normalized()
        i = axis.orthogonal().normalized()
        j = axis.cross(i)
        arc = [i*cos(2*pi*k/n)+j*sin(2*pi*k/n) for k in range(n)]
        verts = [tuple(u+r*t) for t in arc] + [tuple(v+(r if r2 is None else r2)*t) for t in arc]
        faces = [(k,(k+1)%n,(k+1)%n+n,k+n) for k in range(n)]
        faces += [tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
        self.primitive(label,m,verts,faces)
    def finish(self):
        for lab,(v,f,mi,slots) in self.groups.items():
            name = self.prefix + ' / ' + lab
            me = bpy.data.meshes.new(name)
            me.from_pydata(v,[],f)
            for m in slots: me.materials.append(m)
            if len(slots)>1: me.polygons.foreach_set('material_index',mi)
            me.update()
            obj = bpy.data.objects.new(name,me)
            self.collection.objects.link(obj)
            counts[0]+=1
            counts[1]+=len(v)
            counts[2]+=sum(len(t)-2 for t in f)
        self.groups.clear()

class Face:
    '''Local X along the facade, +Y inward. All strip methods accept physical metres.'''
    def __init__(self,b,x=0,y=0,turn=0):
        self.b=b
        self.x,self.y=x,y
        self.dx,self.dy=((1,0),(0,1),(-1,0),(0,-1))[turn%4]
    def point(self,x,y,z):
        return self.x+self.dx*x-self.dy*y,self.y+self.dy*x+self.dx*y,z
    def block(self,lab,m,x,y,z,w,d,h):
        if not self.dx: w,d=d,w
        self.b.box(lab,m,*self.point(x,y,z),w,d,h)
    def section(self,lab,m,x,y,z,w,profile):
        self.b.sweep(lab,m,[[self.point(u,y+depth,z+height) for depth,height in profile]
                           for u in (x-w*.5,x+w*.5)])
    def rect(self,lab,m,x,y,z,w,h):
        self.b.plane(lab,m,[self.point(x+t*w*.5,y,z+s*h*.5) for t,s in
          ((-1,-1),(1,-1),(1,1),(-1,1))])
    def wall(self,m,x1,x2,z1,z2,d=.52,front=0,lab='墙身'):
        if x2>x1 and z2>z1:
            self.block(lab,m,(x1+x2)*.5,front+d*.5,(z1+z2)*.5,x2-x1,d,z2-z1)
    def curtain(self,x,z,w,h,off=.40):
        if rand.random()<.24: return
        m = rand.choice(sheers)
        fill = rand.choice((.995,.985,.96,.98,.84,.75,.52,.32,.18))
        split = rand.uniform(.29,.68)
        for sign,sw in ((-1,split),(1,1-split)):
            ww=w*fill*sw
            left=x-w*.5 if sign<0 else x+w*.5-ww
            k=max(5,ceil(ww/.078))
            verts=[]
            quads=[]
            for i in range(k+1):
                xx=left+ww*i/k
                yy=off+.043*(i%2)+rand.uniform(-.009,.009)
                verts.extend((self.point(xx,yy,z-h/2),self.point(xx,yy+.017,z+h/2)))
                if i: quads.append((i*2-2,i*2,i*2+1,i*2-1))
            self.b.primitive('窗帘',m,verts,quads)
    def window(self,x,z,w,h,cols=2,rows=1,*,close=True,steel=silver,glass=None,off=.14,cloth=True):
        # pane and frame sit behind the stone face, with real reveals around them
        frame=.055 if close else .075
        lab='窗框'
        pane=glass or rand.choice(office)
        sx=wear.choice((-1,1)) if close and rows==1 and cols==2 and wear.random()<.154 else 0
        for i in range(cols):
            if sx and ((sx<0 and i==0) or (sx>0 and i==1)):continue
            xx=x-w*.5+(i+.5)*w/cols
            lean=wear.uniform(-.006,.006)
            tilt=wear.uniform(-.006,.006)
            self.b.plane('玻璃',pane,[self.point(xx+t*w*.497/cols,off+.038+t*lean+q*tilt,z+q*h*.497)
                         for t,q in ((-1,-1),(1,-1),(1,1),(-1,1))])
        for sign in (-1,1):
            self.block(lab,steel,x+sign*(w-frame)*.5,off,z,frame,.093,h)
            self.block(lab,steel,x,off,z+sign*(h-frame)*.5,w-.01,.093,frame)
        for i in range(1,cols):
            self.block(lab,steel,x-w/2+i*w/cols,off-.01,z,frame*1.08,.095,h-.01)
        for j in range(1,rows):
            self.block(lab,steel,x,off-.012,z-h/2+j*h/rows,w-.01,.096,frame)
        if close:
            # Aluminium flashing falls away from the frame, folding down at the nose.
            self.section('披水',silver,x,0,z-h*.5,w+.07,
                         ((-.097,-.029),(.153,-.018),(.153,.013),(-.085,-.002),(-.097,-.012)))
            self.block('上口暗缝',joint,x,.012,z+h*.5-.019,w,.145,.038)
            if cloth and wear.random()<.202:
                level=wear.uniform(.16,.77)*h
                self.rect('半落卷帘',wear.choice(sheers),x,off+.224,z+(h-level)*.5,w,level)
                self.block('卷帘压边',graphite,x,off+.222,z+h*.5-level,w,.032,.023)
            elif cloth:self.curtain(x,z,w,h,off+.24)
            if sx:
                # One leaf on its actual hinge arc without a second closed pane.
                side=x+sx*(w/2-.055)
                theta=wear.uniform(.15,.525)
                inn=side-sx*(w*.5-.09)*cos(theta)
                depth=off-.03-(w*.5-.09)*sin(theta)
                v=[self.point(xx,yy,zz) for xx,yy,zz in (
                    (side,off-.03,z-h/2+.04),(inn,depth,z-h/2+.04),
                    (inn,depth,z+h/2-.04),(side,off-.03,z+h/2-.04))]
                self.b.plane('侧开扇',pane,v if sx<0 else v[::-1])
                for i in range(4): self.b.beam('侧开扇',silver,v[i],v[(i+1)%4],.025,4)
            if cloth and w>1.3:
                if wear.random()<.31:
                    self.block('办公室灯',wear.choice((daylamp,daylamp,lamp)),x+wear.uniform(-.21,.21),
                               off+.55,z+.34*h,.72,.084,.037)
                if wear.random()<.39:
                    xx=x+wear.choice((-.23,.23))*w
                    base=z-h*.5+.085
                    self.block('窗内陈设',wood,xx,off+.156,base,.52,.184,.044)
                    if wear.random()<.42:
                        self.b.beam('窗内陈设',pots,self.point(xx,off+.15,base+.02),
                                    self.point(xx,off+.15,base+.19),.068,8,.095)
                        for j in range(6):
                            self.b.beam('窗内陈设',leaf,self.point(xx,off+.15,base+.16),
                                        self.point(xx+wear.uniform(-.163,.163),off+wear.uniform(.061,.22),
                                        base+wear.uniform(.28,.48)),.031,4,.005)
                    else:
                        for j in range(wear.randint(3,6)):
                            height=wear.uniform(.221,.345)
                            self.block('窗内陈设',wear.choice(binders),xx-.194+.073*j,
                                       off+.15,base+.022+height*.5,.064,.141,height)
        elif cloth and rand.random()<.74:
            fraction = rand.choice((.985,.995,.76,.81,.51,.39))
            self.rect('遮阳帘',rand.choice(sheers),x+rand.choice((-1,1))*(1-fraction)*w/2,
                off+.26,z,w*fraction,h)
        self.rect('窗内',rand.choice(shadow),x,off+.66,z,w+.12,h+.14)
        if close:
            for s in (-1,1):
                self.block('窗套里口',plaster,x+s*(w+.036)/2,off+.461,z,.038,.42,h+.132)
    def row(self,x1,x2,z1,z2,cz,w,h,centers,cols=2,rows=1,*,m=cream,close=True,trim=False,cloth=True):
        self.wall(m,x1,x2,z1,cz-h/2)
        self.wall(m,x1,x2,cz+h/2,z2)
        prev=x1
        for x in centers:
            self.wall(m,prev,x-w/2,cz-h/2,cz+h/2)
            self.window(x,cz,w,h,cols,rows,close=close,cloth=cloth)
            if trim:
                self.block('窗楣',m,x,-.094,cz+h/2+.064,w+.22,.20,.135)
            prev=x+w/2
        self.wall(m,prev,x2,cz-h/2,cz+h/2)

def centers(a,b,n):
    return [a+(i+.5)*(b-a)/n for i in range(n)]

def facade(f,a,b,n,close=True,drive=None,edge=False):
    p=centers(a,b,n)
    wall=f.wall
    # Ground facade with two-storey stone blades, sill blocks and glazed offices.
    for i,x in enumerate(p):
        w=(b-a)/n
        aa,bb=x-w/2,x+w/2
        if drive and i in drive:
            wall(cream,aa,bb,4.05,4.5)
            if i==drive[0]:
                f.block('车廊石柱',cream,aa,.04,2.03,.81,.94,4.06)
            if i in (drive[-1],drive[-1]-1):
                f.block('车廊石柱',cream,bb,.04,2.03,.81,.94,4.06)
        elif edge:
            wall(basalt,aa,bb,-.15,.9)
            f.row(aa,bb,.9,4.5,2.44,1.81,1.88,[x],close=close)
        else:
            wall(basalt,aa,bb,-.15,.48)
            f.row(aa,bb,.48,4.5,2.31,w-.91,3.19,[x],3,1,close=close)
            for z in (1.31,3.23): f.block('窗框',silver,x,.127,z,w-.91,.117,.06)
        f.row(aa,bb,4.5,8.55,6.62,1.82 if edge else w-.91,1.82,[x],2 if edge else 3,close=close)
        if not edge:
            blade=aa+.185 if i==0 else aa
            width=.37 if i==0 else .74
            f.block('底层竖梃',cream,blade,-.036,6.21,width,.152,3.74)
            if not drive or i not in drive:
                f.block('底层竖梃',cream,blade,-.036,2.34,width,.152,3.71)
                f.block('底层竖梃',basalt,blade,-.045,.24,width+.01,.171,.48)
            f.block('窗间石板',band,x,-.011,4.82,w-.77,.056,.54)
            f.block('窗间石板',cream,x,-.038,4.65,.92,.071,.4)
    for i in range(5):
        floor=8.55+i*3.675
        f.row(a,b,floor,floor+3.675,floor+1.89,1.82,1.79,p,close=close)
        f.block('灰腰线',band,(a+b)/2,-.019,floor,b-a,.066,.486)
    f.row(a,b,26.925,30.17,28.32,(b-a)/n-.91,1.88,p,3,2,close=close,cloth=False)
    f.block('檐下横线',band,(a+b)/2,-.035,26.86,b-a,.119,.51)
    f.block('檐下横线',cream,(a+b)/2,-.124,27.23,b-a,.305,.19)

def glazed_grid(f,x,y,z,w,h,cols,rows,*,frame=.059,material=graphite,glass=lowe,deep=False):
    for j in range(rows):
        for i in range(cols):
            u=x-w/2+(i+.5)*w/cols
            v=z-h/2+(j+.5)*h/rows
            f.rect('幕墙分格',rand.choice(glass),u,y,v,w/cols,h/rows)
    for i in range(cols+1):
        f.block('幕墙竖梃',material,x-w/2+i*w/cols,y+.035,z,frame,.185,h)
    for j in range(rows+1):
        f.block('幕墙横梃',material,x,y+.016,z-h/2+j*h/rows,w,.148,frame)
    if deep:
        for i in range(1,cols):
            f.block('玻璃肋',lowe[0],x-w/2+i*w/cols,y+.34,z,.06,.48,h)

def front_main():
    b=Batch(C[0],'前主楼 · 南')
    f=Face(b)
    for s in (-1,1):
        a,e=sorted((s*11.10,s*31.35))
        facade(f,a,e,5)
        # Middle bay nearest the entrance is solid on the actual facade.
        x=s*9.075
        f.block('门侧实墙',cream,x,.24,15.07,4.05,.48,30.20)
        f.block('门侧实墙',basalt,x,.061,.27,4.075,.199,.56)
        for k in range(6):
            f.block('门侧实墙',band,x,-.019,8.55+3.675*k,4.05,.066,.486)
        f.block('檐下横线',cream,x,-.124,27.23,4.05,.305,.19)
    f.row(-7.05,7.05,22.03,26.925,25.14,1.79,1.8,centers(-7.05,7.05,4))
    f.row(-7.05,7.05,26.925,30.17,28.32,2.87,1.82,centers(-7.05,7.05,4),3,2,cloth=False)
    for z in (23.25,26.86):
        f.block('中跨腰线',band,0,-.019,z,14.1,.066,.486)
    f.block('檐下横线',cream,0,-.124,27.23,14.19,.305,.19)
    # Recessed rooms and floor slabs surround the atrium.
    for s in (-1,1):
        b.box('内隔墙',plaster,s*25.8,11,15.15,36.9,19.4,30.3)
    for i in range(8):
        z=(.08,4.38,8.5,12.17,15.84,19.515,23.19,26.865)[i]
        if z>22:
            b.box('楼板',plaster,0,11.6,z,88,22.4,.21)
    b.finish()
    b=Batch(C[0],'前主楼 · 北')
    f=Face(b,0,22.8,2)
    for s in (-1,1):
        a,e=sorted((s*8.65,s*44.5))
        facade(f,a,e,9,False)
    glazed_grid(f,0,0,15.08,17.3,30.16,10,16,material=silver)
    for z in (4.35,8.50,12.18,15.85,19.53,23.2,26.88): f.block('楼板',band,0,.6,z,17.26,.68,.45)
    b.finish()
    for s,title in ((-1,'西'),(1,'东')):
        c=C[1 if s<0 else 2]
        b=Batch(c,title+'翼 · 院内')
        # Strip orientation is reversed at east, so drive-throughs remain aligned.
        f=Face(b,31.35*s,-15.96,-s)
        drive=[2,3,4] if s<0 else [3,4,5]
        facade(f,-15.96,15.96,8,drive=drive)
        b.finish()
        b=Batch(c,title+'翼 · 外缘')
        f=Face(b,44.5*s,-4.56,s)
        drive=[2,3,4] if s>0 else [9,10,11]
        facade(f,-27.36,27.36,14,False,drive=drive)
        b.box('内芯',plaster,37.92*s,-15.96,17.05,10.62,29.82,25.88)
        for y,dy in ((-27.21,6.46),(-6.0,11.94)):
            b.box('内芯',plaster,37.92*s,y,1.96,10.56,dy,4.03)
        b.box('过街廊顶',soffit,37.92*s,-17.96,4.08,13.16,12.45,.19)
        for y in (-23.96,-11.97):
            b.box('过街廊墙',cream,s*37.92,y,2.01,13.16,.39,4.04)
            b.box('过街廊墙',basalt,s*37.92,y,.34,13.17,.42,.69)
        for x in (34.45,37.92,41.37):
            b.box('过街廊柱',cream,s*x,-15.96,2.01,.84,.83,4.04)
            b.box('过街廊柱',basalt,s*x,-15.96,.34,.88,.88,.69)
            for y in (-20,-14): b.box('过街廊灯',lamp,s*x,y,3.96,.66,.32,.02)
        b.finish()
        b=Batch(c,title+'翼 · 南端')
        f=Face(b,0,-31.92,0)
        a,e=sorted((31.35*s,37.65*s))
        facade(f,a,e,1,edge=True)
        a,e=sorted((37.65*s,44.5*s))
        f.wall(cream,a,e,0,30.18)
        f=Face(b,40.5*s,-33.68,0)
        for l,r in ((-2.47,-1.36),(1.36,2.47)):
            f.wall(cream,l,r,-.13,29.2,2.14)
            f.wall(basalt,l,r,-.13,.48,2.20,-.03)
            for j in range(6):
                f.block('灰腰线',band,(l+r)/2,-.019,8.55+j*3.675,r-l,.065,.486)
        f.wall(cream,-1.36,1.36,-.12,1.95,2.05)
        f.wall(cream,-1.36,1.36,27.08,29.2,2.05)
        glazed_grid(f,0,.18,14.51,2.72,25.16,2,13,material=graphite)
        for j in range(14):
            # The top course is a deeper lintel over the narrower stair lights.
            top=.255 if j==13 else .113
            f.section('楼梯间遮阳板',cream,0,0,1.95+25.16*j/13,3.14,
                      ((-.287,-.113),(.25,-.113),(.25,top),(-.298,top-.022),
                       (-.33,top-.049),(-.33,-.079)))
        f.block('柱帽',fascia,0,-.20,29.36,5.27,5.49,.38)
        f.block('柱帽',coffer,0,-.22,29.63,5.36,5.53,.12)
        f.block('柱帽',fascia,0,-.22,29.91,5.54,5.76,.54)
        b.finish()

def entrance():
    b=Batch(C[3],'门厅')
    recess=7.8
    for s in (-1,1):
        f=Face(b,s*7.05,3.9,-s)
        for k,z in enumerate((2.53,6.62,10.44,14.115,17.79,21.465)):
            lo=(-.04,4.5,8.55,12.225,15.9,19.575)[k]
            hi=(4.5,8.55,12.225,15.9,19.575,22.04)[k]
            f.row(-3.9,3.9,lo,hi,z if k<5 else 20.9,.87,1.8 if k<5 else 1.35,
                  [-1.87,-.41,1.04],cols=1)
            if k in (2,3,4,5): f.block('门内腰线',band,0,-.015,lo,7.8,.063,.486)
        f.wall(basalt,-3.9,3.9,0,.51,.069,-.08)
    f=Face(b,0,recess)
    b.box('门楣',cream,0,3.86,22.24,14.32,8.17,.53)
    b.box('门楣',joint,0,3.86,21.96,14.06,7.93,.095)
    b.box('挑檐',soffit,0,4,21.86,12.36,6.77,.27)
    for x in range(-5,6):
        for y in (1.22,6.04): b.beam('筒灯',lamp,(x,y,21.69),(x,y,21.75),.086,10)
    glazed_grid(f,0,0,11.24,14.1,15.28,6,10,frame=.048,deep=True)
    glazed_grid(f,0,0,20.88,14.1,1.85,8,2)
    f.block('楼板',band,0,.42,19.41,14.1,1.15,1.10)
    for s in (-1,1):
        glazed_grid(f,s*4.83,0,1.98,4.44,3.25,4,1,frame=.086,material=chrome)
        f.block('横梁',chrome,4.83*s,-.013,3.57,4.44,.28,.23)
        for i in range(4):
            f.block('防撞条',vinyl,s*(2.61+(i+.5)*1.11),-.0015,1.46,1.02,.003,.089)
        for x in (3.59,3.85,5.81,6.07):
            b.beam('门拉手',chrome,(s*x,7.66,1.11),(s*x,7.66,1.89),.028,8)
            for z in (1.18,1.82):
                b.beam('门拉手',chrome,(s*x,7.66,z),(s*x,recess,z),.022,8)
    for z in (3.14,3.58):
        for x in [k*.862-6.9 for k in range(17)]:
            b.beam('玻璃爪',silver,(x,7.84,z),(x,7.53,z),.033,6)
        b.beam('门廊横杆',silver,(-7,7.53,z),(7,7.53,z),.047,8)
    for j in range(16):
        x=j*.862-6.9
        b.beam('门架',chrome,(x,7.53,3.14),(x+.862,7.53,3.58),.031,6)
        b.beam('门架',chrome,(x,7.53,3.58),(x+.862,7.53,3.14),.031,6)
    b.beam('旋转门',chrome,(0,7.78,3.08),(0,7.78,3.56),2.63,56)
    b.beam('旋转门',graphite,(0,7.78,3.04),(0,7.78,3.12),2.62,56)
    b.beam('旋转门',chrome,(0,7.78,.34),(0,7.78,3.12),.116,14)
    for j in range(40):
        a=2*pi*j/40
        if -.75 < cos(a)<.75: continue
        v=[(2.53*cos(t),7.78+2.53*sin(t),z) for t,z in
             ((a,.33),(a+pi/20,.33),(a+pi/20,3.08),(a,3.08))]
        b.plane('旋转门玻璃',lowe[1],v)
        if j%2==0: b.beam('旋转门',chrome,v[0],v[3],.035,6)
    for j in range(4):
        a=.54+j*pi/2
        x,y=2.51*cos(a),7.78+2.51*sin(a)
        b.plane('旋转门玻璃',lowe[0],[(0,7.78,.34),(x,y,.34),(x,y,3.08),(0,7.78,3.08)])
        b.beam('旋转门',chrome,(x,y,.34),(x,y,3.08),.037,8)
        b.beam('旋转门',chrome,(0,7.78,1.36),(x,y,1.36),.027,8)
    # Keep the landing clear of the lower treads. The three risers share a
    # continuous profile with eased leading edges and a small undercut.
    floor=Face(b)
    start,run,rise=-2.03,.33,.11
    landing=start+3*run
    b.box('门厅地面',basalt,0,(landing+22.49)/2,.165,14.16,22.49-landing,.33)
    steps=[(start+.015,-.04),(landing,-.04),(landing,3*rise)]
    for i in (2,1,0):
        y,z=start+i*run,(i+1)*rise
        steps.extend(((y+.012,z),(y+.003,z-.004),(y,z-.012),
                      (y,z-.035),(y+.015,z-.043)))
        if i: steps.append((y+.015,i*rise))
        floor.section('止滑面',silver,0,y,z,14.30,
                      ((.04,-.003),(.084,-.003),(.078,.004),(.046,.004)))
    floor.section('台阶',basalt,0,0,0,14.36,steps)
    # End the mat before the sweep of the revolving glass leaves.
    floor.section('地垫',carpet,0,0,.33,4.9,
                  ((-.905,-.002),(5.19,-.002),(5.16,.016),(-.875,.016)))
    for x in (-5.9,5.9):
        b.box('门厅柱',cream,x,13.57,11,.92,.92,22.0)
        b.box('门厅柱',cream,x,18.78,11,.92,.92,22.0)
    for i in range(1,6):
        z=i*3.75+.44
        b.box('回廊',band,0,19.3,z,14.67,5.42,.54)
        b.box('回廊',plaster,0,21.72,z+1.72,14.67,.42,3.54)
        for x in range(-6,7): b.box('栏杆',chrome,x,16.75,z+.81,.048,.048,1.19)
        b.box('栏杆',chrome,0,16.75,z+1.42,14.14,.072,.064)
        for x in (-4,0,4):
            b.box('顶灯',wear.choice((daylamp,lamp,soffit)),x,18.44,z-.28,1.22,.39,.043)
            b.box('回廊门套',wood,x,21.451,z+1.47,1.18,.124,2.49)
            b.box('回廊玻璃',shadow[(i+int(x))%len(shadow)],x,21.361,z+1.71,.966,.07,1.39)
    b.finish()

def canopy():
    b=Batch(C[4],'总檐')
    # Stone-faced composite roof, with a real 55 x 25 m opening for the truss.
    for x,y,w,d in ((0,-32.7,102,12.6),(0,11.6,102,26.8),
                    (-39.30,-14.10,23.4,24.6),(39.30,-14.10,23.4,24.6)):
        b.box('底板',soffit,x,y,30.57,w-.015,d-.015,.84)
        b.box('主体',fascia,x,y,31.92,w,d,1.87)
        b.box('屋顶',roofTile,x,y,32.89,w-.015,d-.015,.17)
    # Four continuous mitred returns around the main roof. Offsets are measured
    # inward from the 102 x 64 m slab edge, heights from the forecourt.
    def perimeter(label,material,profile):
        b.sweep(label,material,[[(sx*(51-y),-7+sy*(32-y),z) for y,z in profile]
                                for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))],closed=True)
    perimeter('檐唇',fascia,((-.507,31.385),(.10,31.385),(.10,32.915),
                          (-.523,32.915),(-.56,32.878),(-.56,31.433)))
    perimeter('阴缝',joint,((-.473,32.90),(.077,32.90),(.077,32.965),(-.473,32.965)))
    perimeter('阴缝',joint,((-.418,31.24),(.072,31.24),(.072,31.40),(-.418,31.40)))
    perimeter('滴水',cream,((-.437,31.0935),(.112,31.0935),(.112,31.247),
                          (-.441,31.247),(-.468,31.223),(-.468,31.117)))
    # A narrow granite return conceals the aluminium soffit's raw vertical edge.
    perimeter('檐下收边',cream,((-.034,30.14),(.021,30.14),(.021,31.11),
                              (-.074,31.11),(-.074,30.178)))
    perimeter('女儿墙',fascia,((.485,32.87),(1.035,32.87),(1.035,33.51),(.485,33.51)))
    perimeter('压顶',band,((.435,33.494),(1.105,33.494),(1.105,33.571),
                         (1.084,33.591),(.454,33.606),(.435,33.587)))
    for side,(x,y,length) in enumerate(((0,-39,102),(51,-7,64),(0,25,102),(-51,-7,64))):
        f=Face(b,x,y,side)
        # Zinc cap joints and round lightning conductor with intermittent saddles.
        b.beam('避雷带',silver,f.point(-length/2+.77,.77,33.79),
               f.point(length/2-.77,.77,33.79),.022,6)
        for u in centers(-length/2+.16,length/2-.16,round(length/2.1)):
            f.block('压顶分缝',joint,u,.769,33.552,.017,.679,.119)
            f.block('支架',graphite,u,.77,33.681,.036,.062,.189)
        for u in centers(-length/2,length/2,round(length/.72)):
            f.block('分缝',coffer,u,-.564,32.155,.016,.012,1.445)
    # Square fret motifs under the eaves.
    for i,x in enumerate(centers(-51,51,29)):
        for j,y in enumerate(centers(-39,25,18)):
            if abs(x)<31 and -27.4<y<20.9: continue
            if abs(x)<44 and -32<y<23: continue
            if (abs(abs(x)-40.5)<2.96 and y<-31.8): continue
            for ax in (-1,1):
                for ay in (-1,1):
                    dx=x+ax*.371
                    dy=y+ay*.371
                    for sign in (-1,1):
                        b.box('方胜纹',coffer,dx+sign*.307,dy,30.14,.053,.663,.034)
                        b.box('方胜纹',coffer,dx,dy+sign*.307,30.14,.663,.053,.034)
                    b.box('方胜纹',coffer,dx,dy+.064,30.14,.23,.066,.034)
                    b.box('方胜纹',coffer,dx+.10,dy-.019,30.14,.066,.17,.034)
    for s in (-1,1):
        x=s*39.6
        b.box('楼梯间',fascia,x,-29.28,35.89,4.68,11.74,6.03)
        b.box('楼梯间凸肋',fascia,x,-35.16,36.08,2.43,.72,6.41)
        b.box('楼梯间压顶',coffer,x,-29.28,38.91,4.81,11.86,.14)
        for z in (35.29,37.73):
            b.box('竖井水平肋',band,x,-29.29,z,4.85,11.88,.23)
        for i in range(16):
            b.box('竖井百叶',joint,x,-23.35,34.63+i*.121,3.54,.114,.085)
        b.box('后机房',fascia,x,19.53,34.55,12.87,6.45,3.31)
        b.box('机房收边',band,x,19.53,36.25,13.06,6.63,.173)
        b.box('机房卷材',roofTile,x,19.53,36.341,12.65,6.26,.043)
        for j in range(2 if s<0 else 3):
            xx=x+s*(1.9*j-2.317)
            b.beam('风帽',graphite,(xx,20.19,36.31),(xx,20.19,36.86),.211,10)
            b.beam('风帽',silver,(xx,20.19,36.84),(xx,20.19,36.959),.348,10,.18)
        for j in (-1,1):
            b.box('百叶',graphite,x,19.53+j*3.25,34.5,10.21,.13,1.98)
            for i in range(12):
                b.box('百叶',coffer,x,19.53+j*3.38,33.61+i*.16,10.24,.136,.04)
    for x in (-20,0,20):
        b.box('机房',band,x,14,34.3,9.1,7.8,2.87)
        for s in (-1,1):
            b.box('机房百叶',graphite,x,14+3.936*s,34.32,7.68,.081,1.74)
            for j in range(13): b.box('机房百叶',coffer,x,14+4.026*s,33.51+j*.136,7.72,.125,.051)
        for sign in (-1,1):
            b.box('风机',wear.choice((soffit,silver,coffer)),x+sign*2.16,14,36.15,2.83,2.65,.86)
            b.box('风机接线箱',graphite,x+sign*1.23,12.604,36.097,.354,.199,.472)
            b.beam('风口',graphite,(x+sign*2.16,14,36.58),(x+sign*2.16,14,36.66),1.02,16)
            for j in range(-6,7):
                length=2*(1.02**2-(.15*j)**2)**.5
                b.box('风机格栅',silver,x+sign*2.16+j*.15,14,36.663,.027,length,.03)
        b.box('管井',chrome,x,18.66,33.48,2.34,1.85,.85)
    for i in range(24):
        b.box('管架',band,-29.9+i*2.6,20.38,33.16,.21,1.65,.37)
    for j in range(3):
        b.beam('水平管廊',chrome,(-30.44,19.9+j*.45,33.52),(30.44,19.9+j*.45,33.52),.142,8)
    for s in (-1,1):
        b.box('屋面检修道',band,30.36*s,-7.88,33.02,.97,54.96,.09)
        b.box('机房检修道',band,34.29*s,-24.75,33.02,7.39,.97,.09)
        for j in range(5):
            b.box('排水格',joint,s*49.48,-32+j*13.47,32.996,.44,.62,.042)
    b.box('屋面检修道',band,0,6.77,33.015,61.56,.97,.08)
    for j in range(4):
        b.box('采光顶压边',band,0,-26.40+8.2*j,33.07,55.82,.18,.27)
    b.finish()
    b=Batch(C[5],'采光顶')
    def lattice(i,j,upper):
        return (-27.60+(i+.5*upper)*2.76,-26.40+(j+.5*upper)*2.7333333,
               30.37+upper*1.94)
    for up in (0,1):
        for i in range(21-up):
            for j in range(10-up):
                p=lattice(i,j,up)
                b.beam('钢球',node,(p[0],p[1],p[2]-.12),(p[0],p[1],p[2]+.12),.147,8)
                if i<20-up: b.beam('横弦',spine,p,lattice(i+1,j,up),.057)
                if j<9-up: b.beam('纵弦',spine,p,lattice(i,j+1,up),.057)
                if up:
                    for u,v in ((0,0),(1,0),(1,1),(0,1)):
                        b.beam('腹杆',spine,p,lattice(i+u,j+v,0),.044)
                    x,y,z=p
                    b.plane('磨砂夹胶',skylight,[(x+sx*1.38,y+sy*1.366667,32.85)
                         for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))])
    for i in range(21): b.box('明框',silver,-27.6+i*2.76,-14.1,32.77,.11,24.6,.36)
    for j in range(10): b.box('明框',silver,0,-26.4+j*2.7333333,32.77,55.2,.11,.36)
    b.finish()

def rear():
    # Beijing Municipal Commission of Housing and Urban-Rural Development:
    # 23 above-ground storeys, total height 97.80 m. Podium and two risers.
    b=Batch(C[6],'后主楼 · 裙房')
    b.box('内芯',plaster,0,59.45,8.11,78.2,21.2,16.51)
    for side in (-1,1):
        f=Face(b,0,47.3)
        a,e=sorted((side*12.5,side*40.33))
        for j in range(4):
            f.row(a,e,j*4.1,j*4.1+4.1,j*4.1+2.28,2.36,2.06,centers(a,e,7),m=white,close=False)
        g=Face(b,side*40.33,59.72,side)
        for j in range(4):
            g.row(-12.42,12.42,j*4.1,j*4.1+4.1,j*4.1+2.28,2.18,2.06,centers(-12.42,12.42,6),m=white,close=False)
        b.box('电梯间',white,side*36.42,47.41,9.17,5.5,2.31,18.61)
        g=Face(b,side*36.42,46.23)
        glazed_grid(g,0,0,8.62,3.55,15.22,3,10)
        for j in range(10): g.block('遮阳板',white,0,-.15,1.01+j*1.52,3.85,.52,.21)
    glazed_grid(f,0,0,8.3,25.0,16.6,14,8,material=silver)
    b.box('女儿墙',white,0,59.72,16.62,81.56,25.14,.74)
    b.box('入口挑檐',white,0,45.72,5.12,25.33,4.62,.61)
    b.box('入口台阶',basalt,0,47,.24,23.8,3.19,.48)
    # Recessed north elevation. The podium returns beneath the two risers.
    f=Face(b,0,86.58,2)
    for side in (-1,1):
        g=Face(b,36.05*side,79.36,side)
        h=Face(b,38.19*side,72.14,2)
        for j in range(4):
            z=j*4.2325
            for x1,x2,n in ((8.09,17.65,2),(26.52,36.05,2)):
                a,e=sorted((side*x1,side*x2))
                f.row(a,e,z,z+4.2325,z+2.34,2.03,2.11,centers(a,e,n),m=white,close=False)
            g.row(-7.22,7.22,z,z+4.2325,z+2.34,2.03,2.11,centers(-7.22,7.22,3),
                  m=white,close=False)
            h.row(-2.14,2.14,z,z+4.2325,z+2.34,1.82,2.11,[0],m=white,close=False)
            if j>0:
                f.block('腰线',band,21.67*side,-.013,z,28.02,.121,.43)
                g.block('腰线',band,0,-.013,z,14.44,.121,.43)
                h.block('腰线',band,0,-.013,z,4.28,.121,.43)
        for offset in (-2.92,2.92):
            f.block('北侧竖井',white,22.1*side+offset,-.85,7.57,3.36,3.23,15.22)
        glazed_grid(f,22.1*side,-2.32,8.56,3.05,17.05,2,9,material=silver)
        f.block('北侧竖井',basalt,22.1*side,-2.41,.30,9.22,.41,.68)
    glazed_grid(f,0,0,8.47,16.18,16.93,8,9,material=graphite)
    f.block('北门雨篷',white,0,-1.8,4.51,17.44,4.22,.48)
    f.block('雨篷檐边',band,0,-3.85,4.72,17.59,.17,.27)
    for s in (-1,1):
        f.block('北门柱',white,7.37*s,-3,2.1,.62,.62,4.33)
        glazed_grid(f,3.21*s,-.60,1.74,6.41,3.52,6,1,material=chrome)
    for j in range(4): f.block('台阶',basalt,0,-2.38,.045*(4-j),17.63,4.84+.66*j,.09*(4-j))
    b.box('连廊底层',plaster,0,70.94,8.39,78.24,.18,16.85)
    # Low glass-roofed link across the back of the front block.
    b.box('连廊',band,0,33.4,1.89,63.6,20.44,3.88)
    for s in (-1,1):
        g=Face(b,s*31.88,33.4,s)
        glazed_grid(g,0,0,6.82,20.36,6.22,12,4,material=silver)
        b.box('连廊边梁',white,31.88*s,33.4,10.11,.73,20.44,.58)
    b.box('连廊屋顶',lowe[0],0,33.4,10.08,63.6,20.44,.29)
    for i in range(22):
        b.box('连廊钢架',silver,-31.5+i*3,33.4,10.28,.155,20.44,.25)
    for i in range(8): b.box('连廊钢架',silver,0,23.44+i*2.85,10.28,63.6,.155,.25)
    b.finish()
    z0=16.93
    story=3.78
    crown=z0+18*story
    b=Batch(C[7],'后主楼 · 塔身')
    b.box('芯筒',plaster,0,72.5,42.3,68.3,25.67,84.63)
    for flip,y in ((0,58.42),(2,86.58)):
        f=Face(b,0,y,flip)
        for k in range(18):
            floor=z0+story*k
            for s in (-1,1):
                for start,end,n in ((2.70,17.68,4),(26.4,36.05,2)):
                    a,e=sorted((s*start,s*end))
                    f.row(a,e,floor,floor+story,floor+1.94,1.79,1.77,
                          centers(a,e,n),2,2 if k%4==1 else 1,
                          m=white,close=False,trim=True)
            if k%2==1:
                f.block('腰线',band,0,-.057,floor,72.11,.17,.33)
            glazed_grid(f,0,.12,floor+story/2,5.4,story-.67,3,2,material=silver)
            f.block('窗间墙',white,0,.17,floor+.02,5.4,.36,.86)
        for s in (-1,1):
            x=s*22.1
            for off in (-2.92,2.92):
                f.block('双竖井',white,x+off,-.85,55.87,3.36,3.23,81.55)
            glazed_grid(f,x,-2.32,52.77,3.05,71.38,2,38,material=silver)
            f.block('顶部竖井',white,x,-.62,93.17,9.20,3.16,8.07)
            f.block('顶部竖井',fascia,x,-.94,95.64,9.26,3.39,4.32)
            f.block('顶部竖井',white,x,-2.46,92.96,2.42,.45,2.95)
            for off in (-2.89,2.89):
                f.block('竖井阴缝',joint,x+off,-2.52,93.49,3.35,.15,.21)
        b.finish()
    for side in (-1,1):
        f=Face(b,36.05*side,72.50,side)
        for k in range(18):
            level=z0+k*story
            for s in (-1,1):
                a,e=sorted((3.83*s,14.08*s))
                f.row(a,e,level,level+story,level+1.92,1.90,1.82,
                      centers(a,e,2),2,1,m=white,close=False,trim=True)
                if k%2==1: f.block('腰线',band,(a+e)/2,-.047,level,e-a,.18,.33)
                f.block('转角',white,3.92*s,1.45,level+1.89,.34,2.91,story)
            glazed_grid(f,0,1.42,level+1.98,7.62,2.86,4,2,material=silver)
            f.block('窗间墙',white,0,1.54,level,7.62,.48,1.29)
        b.finish()
    b=Batch(C[8],'后主楼 · 屋顶')
    b.box('顶层压边',white,0,72.5,crown-.09,72.54,28.5,.56)
    b.box('内芯',plaster,0,72.50,crown+2.59,63.73,23.2,5.21)
    for t,(x,y,w,count) in enumerate(((0,59.8,65.2,9),(32.6,72.5,25.4,4),
                                       (0,85.2,65.2,9),(-32.6,72.5,25.4,4))):
        f=Face(b,x,y,t)
        glazed_grid(f,0,.08,crown+2.62,w,5.24,count*4,3,frame=.069,material=silver)
        for i in range(count+1): f.block('顶层分柱',white,-w/2+w*i/count,-.055,crown+2.65,.39,.54,5.44)
    b.box('悬挑檐底',soffit,0,72.50,90.42,77.4,32,.90)
    b.box('檐缘',fascia,0,72.50,91.13,77.62,32.26,.91)
    b.box('屋面',roofTile,0,72.50,91.62,77.23,31.94,.12)
    for s in (-1,1):
        for y in (60.24,84.61):
            b.box('竖井背墙',white,22.1*s,y,94.69,9.08,5.6,6.06)
        b.box('机房',white,13.1*s,74,93.13,11.71,8.6,3.02)
        for i in range(6):
            x=(5.4+2.31*i)*s
            b.beam('透气管',chrome,(x,56.91,91.67),(x,56.91,92.59),.093)
        b.beam('避雷针',chrome,(s*25.84,55.99,97.79),(s*25.84,55.99,99.05),.058,6,.023)
    # Concave reflector and feed supports. The dish breaks the roofline on axis.
    b.beam('卫星天线',graphite,(0,58.46,91.59),(0,58.46,94.14),.30,10)
    axis=Vector((.29,-.83,.50)).normalized()
    u=Vector((.83,.29,0)).normalized()
    v=axis.cross(u).normalized()
    base=Vector((0,58.46,93.98))
    verts=[tuple(base)]
    faces=[]
    for i in range(1,6):
        dist=i*.651
        for j in range(36):
            theta=j*pi/18
            verts.append(tuple(base+axis*.077*dist**2+dist*(cos(theta)*u+sin(theta)*v)))
            a=(i-1)*36+1+j
            c=(i-1)*36+1+(j+1)%36
            faces.append((0,a,c) if i==1 else (a-36,a,c,c-36))
    b.primitive('抛物面',soffit,verts,faces)
    for j in (0,12,24):
        b.beam('馈源',chrome,verts[145+j],base+axis*2.46,.034)
    b.beam('馈源',band,base+axis*2.28,base+axis*2.61,.141)
    b.finish()

def courtyard():
    # Door-side broad-leaved tubs on the 2020 front photograph. The pots are
    # entirely outside the entry steps and both drive-throughs.
    b=Batch(C[9],'前庭')
    glaze=mat('陶盆 · 墨青釉',(43,58,50),.31,.11)
    rim=mat('陶盆 · 釉边',(88,94,78),.29,.25)
    loam=mat('盆土',(56,45,33),.94)
    stem=mat('芭蕉 · 叶柄',(71,95,44),.58)
    sheath=mat('芭蕉 · 枯鞘',(117,96,62),.73)
    greens=[mat('芭蕉 · 叶面 %d'%i,col,.49) for i,col in enumerate(
        [(39,76,35),(52,89,40),(63,99,55),(49,85,48),(89,117,56),(31,69,36)])]
    r=Random(20200921)
    for s in (-1,1):
        for j,(xx,size) in enumerate(((9.18,1.11),(15.44,.92),(19.78,.84),(23.92,.96),(28.13,.80))):
            p=Vector((s*xx,-1.35+r.uniform(-.11,.11),.008))
            size*=r.uniform(.91,1.03)
            up=Vector((0,0,1))
            for z1,z2,r1,r2,m in ((0,.075,.202,.227,glaze),(.075,.49,.219,.299,glaze),
                    (.478,.525,.308,.306,rim),(.524,.544,.278,.276,loam)):
                b.beam('釉盆',m,p+up*z1,p+up*z2,r1,24,r2)
            start=p+up*.535
            top=start+Vector((r.uniform(-.12,.12),r.uniform(-.11,.11),1.10*size))
            b.beam('叶鞘',stem,start,top,.087,9,.053)
            for k in range(7):
                a=k*2.4
                v=Vector((.054*cos(a),.054*sin(a),0))
                b.beam('叶鞘',sheath,start+v,start.lerp(top,r.uniform(.29,.72))+v,.043,5,.026)
            spiral=r.random()*pi*2
            for k in range(15):
                a=k*2.40+spiral+r.uniform(-.25,.25)
                along=Vector((cos(a),sin(a),0))
                across=Vector((-sin(a),cos(a),0))
                old=k/14
                height=(1.36-1.14*old)*r.uniform(.80,1.26)*size
                drop=(1.72*old)*r.uniform(.68,.93)*size
                length=r.uniform(.74,1.35)*(.46+.78*old)*size
                w=r.uniform(.18,.266)*size
                root=top+up*r.uniform(-.15,.07)
                base=root+along*(.16*length)+up*height*.25
                b.beam('叶柄',stem,root,base,.021,5,.012)
                leaf=r.choice(greens)
                points=[]
                quads=[]
                axis=[]
                for n in range(11):
                    t=n/10
                    c=base+along*length*(1.41*t-.41*t*t)+up*(height*t*(1.45-.62*t)-drop*t*t)
                    axis.append(c)
                    half=w*(sin(pi*(.02+.97*t))**.56)
                    points.extend((tuple(c-across*half-up*(half*r.uniform(.23,.67))),
                                   tuple(c+up*.023),tuple(c+across*half-up*half*r.uniform(.16,.56))))
                    if n:
                        i=n*3
                        quads.extend(((i-3,i,i+1,i-2),(i-2,i+1,i+2,i-1)))
                        if n%2==0: b.beam('叶脉',stem,axis[n-2]+up*.029,c+up*.029,.008,4,.005)
                b.primitive('芭蕉',leaf,points,quads)
    # Waste bins in the deep corners and retractable belts by the entrance.
    for s in (-1,1):
        for x in (29.20,29.69):
            b.box('分类桶',graphite,s*x,-1.04,.47,.477,.42,.88)
            b.box('分类桶',chrome,s*x,-1.04,.974,.488,.446,.145)
            b.box('分类桶',black,s*x,-1.257,.87,.374,.035,.109)
            b.box('分类桶',glaze,s*x,-1.248,.41,.398,.039,.61)
            b.box('分类桶',silver,s*x,-1.28,.622,.189,.018,.042)
        for x in (3.48,4.64):
            b.beam('门厅立柱',chrome,(s*x,4.52,.332),(s*x,4.52,.378),.212,16)
            b.beam('门厅立柱',chrome,(s*x,4.52,.372),(s*x,4.52,1.21),.039,8)
            b.beam('门厅立柱',chrome,(s*x,4.52,1.20),(s*x,4.52,1.31),.059,8)
        b.box('织带',carpet,s*4.06,4.52,1.25,1.15,.012,.055)
    b.finish()

front_main()
entrance()
canopy()
# The full campus scene supplies the north link, fan-shaped annex and
# teaching/office tower with the Library in library.create().
courtyard()
print('HALL : %d mesh objects | %d vertices | %d triangles'%tuple(counts))
