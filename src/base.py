"""Geometry batching and materials. Coordinates in metres. North +Y, east +X."""
import bpy, math, random, os, sys
from math import sin, cos, pi, atan2, radians, sqrt, tau
from mathutils import Vector, Matrix
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
S=bpy.context.scene
rng=random.Random(1902)
U=rng.uniform
def group(name,parent=None):
    c=bpy.data.collections.new(name)
    (parent or S.collection).children.link(c)
    return c
def add(name,data,c):
    o=bpy.data.objects.new(name,data)
    c.objects.link(o)
    return o
def srgb(code):
    if isinstance(code,str):
        code=tuple(int(code[i:i+2],16)/255 for i in (0,2,4))
        return tuple(((f+.055)/1.055)**2.4 if f>.04045 else f/12.92 for f in code)
    return tuple(code)
def node(nt,ty,x=0,y=0,**v):
    a=nt.nodes.new(ty)
    a.location=(x,y)
    for k,z in v.items(): setattr(a,k,z)
    return a
def seti(nt,dst,idx,value):
    if isinstance(value,bpy.types.NodeSocket): nt.links.new(value,dst.inputs[idx])
    else: dst.inputs[idx].default_value=value
def mix(nt,a,b,f,mode='MIX',x=-500,y=0):
    m=node(nt,'ShaderNodeMixRGB',x,y,blend_type=mode)
    for i,d in enumerate([f,a,b]): seti(nt,m,i,d)
    return m.outputs[0]
def flat(name,c,r=.64,metal=0,glass=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    col=(*srgb(c),1)
    m.diffuse_color=col;m.roughness=r;m.metallic=metal
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=col
    p.inputs['Roughness'].default_value=r
    p.inputs['Metallic'].default_value=metal
    if glass: p.inputs['Transmission Weight'].default_value=glass
    return m
def stone(name,c,r=.63,freq=9,dev=.26,bump=.003,photo=None,tiles=None,tint=.28,scale=4):
    m=flat(name,c,r)
    nt=m.node_tree
    p=nt.nodes.get('Principled BSDF')
    loc=node(nt,'ShaderNodeNewGeometry',-1580,300).outputs['Position']
    def noise(freq,y):
        n=node(nt,'ShaderNodeTexNoise',-1310,y)
        seti(nt,n,'Vector',loc);seti(nt,n,'Scale',freq);seti(nt,n,'Detail',3.5)
        seti(nt,n,'Roughness',.67)
        return n.outputs['Fac']
    fn=noise(freq,-180)
    base=srgb(c)
    shade=lambda a:(*(v*a for v in base),1.)
    col=mix(nt,shade(1.-dev),shade(1.+dev),fn,x=-925,y=380)
    ht=fn
    if photo:
        v=node(nt,'ShaderNodeVectorMath',-1320,610,operation='SCALE')
        seti(nt,v,0,loc);seti(nt,v,'Scale',1/scale)
        t=node(nt,'ShaderNodeTexImage',-1070,730)
        t.image=bpy.data.images.load(str(ROOT/'assets'/photo),check_existing=True)
        seti(nt,t,0,v.outputs[0])
        tex=t.outputs[0]
        col=mix(nt,col,tex,tint,'MULTIPLY',x=-650,y=280)
        ht=mix(nt,fn,tex,.78,x=-660,y=-330)
        if photo=='turf.jpg':
            n=noise(.174,-560)
            d=mix(nt,(.24,.18,.17,1),(1.95,1.92,1.53,1),n,x=-680,y=30)
            col=mix(nt,col,d,.86,'MULTIPLY',x=-370,y=300)
    if tiles:
        b=node(nt,'ShaderNodeTexBrick',-970,-40)
        b.offset=tiles[2]; b.offset_frequency=2
        seti(nt,b,'Vector',loc)
        for k,z in [('Scale',1.),('Brick Width',tiles[0]),('Row Height',tiles[1]),('Mortar Size',tiles[3]),('Mortar Smooth',.73),('Color1',(.72,.707,.69,1)),('Color2',(1,1,1,1)),('Mortar',(.27,.24,.22,1))]:
            seti(nt,b,k,z)
        dust=noise(.42,-595)
        ramp=node(nt,'ShaderNodeValToRGB',-659,-626).color_ramp
        ramp.elements[0].position=.25;ramp.elements[0].color=(.38,.357,.31,1.)
        ramp.elements[1].position=.49;ramp.elements[1].color=(1.,1.,1.,1.)
        ramp_node=next(i for i in nt.nodes if i.type=='VALTORGB')
        seti(nt,ramp_node,0,dust)
        col=mix(nt,col,ramp_node.outputs[0],.325,'MULTIPLY',x=-444,y=517)
        col=mix(nt,col,b.outputs[0],1.,'MULTIPLY',x=-300,y=250)
        ht=mix(nt,ht,b.outputs[0],.69,x=-365,y=-180)
    seti(nt,p,'Base Color',col)
    a=node(nt,'ShaderNodeBump',-80,-220)
    seti(nt,a,'Height',ht);seti(nt,a,'Distance',bump);seti(nt,a,'Strength',.67)
    seti(nt,p,'Normal',a.outputs[0])
    return m
class Geo:
    def __init__(self,name,c):
        self.name=name;self.c=c;self.v=[];self.f=[];self.m=[];self.idx=[];self.sm=[];self.tf=None
    def mesh(self,pts,faces,m,smooth=False):
        if m not in self.m:self.m.append(m)
        i=self.m.index(m);k=len(self.v)
        self.v.extend(pts if self.tf is None else [tuple(self.tf @ Vector(p)) for p in pts])
        for f in faces:
            self.f.append(tuple(k+j for j in f));self.idx.append(i);self.sm.append(smooth)
    def poly(self,pts,m):
        self.mesh(pts,[range(len(pts))],m)
    def box(self,x,y,z,w,d,h,m,a=0):
        u,v=w*.5,d*.5;cs=cos(a);sn=sin(a)
        q=[(x+cs*i-sn*j,y+sn*i+cs*j,z+l) for l in (-h*.5,h*.5) for i,j in ((-u,-v),(u,-v),(u,v),(-u,v))]
        self.mesh(q,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def rod(self,a,b,r,m,n=10,r2=None):
        a=Vector(a);b=Vector(b);d=(b-a).normalized()
        s=d.orthogonal().normalized();t=d.cross(s)
        vec=[s*cos(tau*j/n)+t*sin(tau*j/n) for j in range(n)]
        q=[tuple(a+r*o) for o in vec]+[tuple(b+(r if r2==None else r2)*o) for o in vec]
        self.mesh(q,[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)],m,True)
        self.poly(q[:n][::-1],m);self.poly(q[n:],m)
    def ring(self,x,y,z,r,w,m,n=96,start=0,end=tau):
        self.mesh([(x+e*cos(start+(end-start)*j/n),y+e*sin(start+(end-start)*j/n),z) for j in range(n+1) for e in (r,r+w)],[(2*j,2*j+1,2*j+3,2*j+2) for j in range(n)],m)
    def get(self,bev=0,seg=2):
        if not self.f:return
        d=bpy.data.meshes.new(self.name)
        d.from_pydata(self.v,[],self.f)
        for m in self.m:d.materials.append(m)
        d.polygons.foreach_set('material_index',self.idx)
        d.polygons.foreach_set('use_smooth',self.sm)
        d.update()
        o=add(self.name,d,self.c)
        if bev:
            b=o.modifiers.new('Arris / radius','BEVEL');b.segments=seg;b.width=bev
            b.limit_method='ANGLE';b.harden_normals=True;b.use_clamp_overlap=False
        self.v=[];self.f=[];self.idx=[];self.sm=[]
        return o
def place(col,name,asset,x,y,z=0,scale=1,a=0):
    o=add(name,None,col);o.instance_type='COLLECTION';o.instance_collection=asset
    o.location=(x,y,z);o.scale=(scale,)*3 if isinstance(scale,(float,int)) else scale
    o.rotation_euler.z=a;o.empty_display_size=.1
    return o
def label(c,text,pt,wide,high,depth,mat,a=0,font='simkai.ttf'):
    d=bpy.data.curves.new(text,'FONT');d.body=text
    fp='C:/Windows/Fonts/'+font
    if os.path.isfile(fp): d.font=bpy.data.fonts.load(fp,check_existing=True)
    d.align_x='CENTER'; d.align_y='CENTER';d.extrude=depth
    d.resolution_u=5;d.materials.append(mat)
    o=add(text,d,c);o.location=pt
    bpy.context.view_layer.update()
    o.scale.x=wide/max(.01,o.dimensions.x);o.scale.y=high/max(.01,o.dimensions.y)
    o.rotation_euler=(pi/2,0,a)
    # Curves to geometry keeps the scene independent of the workstation font.
    mesh=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    obj=add('Sign | '+text,mesh,c);obj.location=pt;obj.rotation_euler=o.rotation_euler;obj.scale=o.scale
    bpy.data.objects.remove(o,do_unlink=True); bpy.data.curves.remove(d)
    return obj
