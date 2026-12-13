"""BNU south entrance, glass screen and suspended calligraphy.
Origin at centre of plinth in plan, local -Y faces out of the campus.
No raster cards. The handwritten name is six editable relief meshes.
"""
import bpy, bmesh
from math import pi, tau, sin, cos
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

gate=bpy.data.collections.new("08 | South Gate")
bpy.context.scene.collection.children.link(gate)
letters=bpy.data.collections.new("南门 · 题名")
gate.children.link(letters)
def create_material(name,rgb,met,rough):
    mat=bpy.data.materials.new('SG • '+name)
    mat.use_nodes=True
    p=mat.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*rgb,1)
    p.inputs["Metallic"].default_value=met
    p.inputs["Roughness"].default_value=rough
    mat.diffuse_color=(*rgb,1)
    mat.metallic=met;mat.roughness=rough
    return mat
clear=create_material('夹胶玻璃',(.768,.896,.924),0,.028)
clear.diffuse_color=(.59,.79,.84,.13)
kt=clear.node_tree
bs=kt.nodes.get("Principled BSDF")
bs.inputs['IOR'].default_value=1.486
bs.inputs['Transmission Weight'].default_value=1
ray=kt.nodes.new('ShaderNodeLightPath');ray.location=(15,-440)
shadow=kt.nodes.new('ShaderNodeBsdfTransparent');shadow.location=(15,-285)
shadow.inputs['Color'].default_value=(.90,.944,.949,1)
blend=kt.nodes.new('ShaderNodeMixShader');blend.location=(360,0)
out=kt.nodes.get('Material Output');out.location=(575,0)
kt.links.new(ray.outputs['Is Shadow Ray'],blend.inputs[0])
kt.links.new(bs.outputs[0],blend.inputs[1])
kt.links.new(shadow.outputs[0],blend.inputs[2])
kt.links.new(blend.outputs[0],out.inputs[0])
brushed=create_material('拉丝不锈钢',(.453,.471,.493),.80,.235)
satin=create_material('不锈钢机座',(.442,.406,.389),.64,.377)
trim=create_material('镀铬驳接件',(.646,.663,.689),.97,.135)
rubber=create_material('驳接爪垫片',(.018,.019,.021),.01,.54)
frost=create_material('磨砂银色题字',(.791,.777,.79),.21,.417)
foot=create_material('底部阴缝',(.078,.069,.063),.3,.406)

class Form:
    def __init__(self):
        self.v=[];self.f=[];self.s=[]
    def extend(self,v,f,smooth=False):
        start=len(self.v)
        self.v.extend(v)
        for face in f:
            self.f.append([k+start for k in face]);self.s.append(smooth)
    def loft(self,frames,sm=False):
        n=len(frames[0]);v=[p for row in frames for p in row]
        f=[(j*n+i,j*n+(i+1)%n,j*n+n+(i+1)%n,j*n+n+i) for j in range(len(frames)-1) for i in range(n)]
        self.extend(v,f+[list(range(n)),list(range(len(v)-n,len(v)))],sm)
        self.s[-1]=self.s[-2]=False
    def box(self,p,w,d,h):
        x,y,z=p
        self.loft([[(x+a*w/2,y+b*d/2,z+c*h/2) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]] for c in [-1,1]])
    def rod(self,p,q,r,n=18,r2=None):
        p,q=Vector(p),Vector(q)
        u=(q-p).normalized();v=u.orthogonal().normalized();w=u.cross(v)
        self.loft([[tuple(c+radius*(v*cos(tau*i/n)+w*sin(tau*i/n))) for i in range(n)] for c,radius in [(p,r),(q,r2 or r)]],True)
    def emit(self,title,material,bevel=0,segments=2,collection=gate):
        data=bpy.data.meshes.new('SG • '+title)
        data.from_pydata(self.v,[],self.f)
        data.polygons.foreach_set('use_smooth',self.s)
        data.materials.append(material)
        bm=bmesh.new();bm.from_mesh(data)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(data);bm.free()
        data.update()
        ob=bpy.data.objects.new(data.name,data)
        collection.objects.link(ob)
        if bevel:
            b=ob.modifiers.new('倒角','BEVEL')
            b.width=bevel;b.segments=segments
            b.limit_method='ANGLE';b.angle_limit=.49;b.harden_normals=True
        return ob

base=Form(); rim=Form();shoe=Form()
shoe.box((0,0,.054),9.575,.33,.111)
for k in range(8):
    base.box(((k-3.5)*1.2,0,.071),1.198,.349,.127)
for i in range(4):
    rim.box(((i-1.5)*2.4,0,.135),2.399,.35,.012)
shoe.emit("地脚阴缝",foot,.001)
base.emit("活动门基座",satin,.002)
rim.emit("金属包边",brushed,.002)
def px(x):return (x-987)*.005237
def pz(y):return (949-y)*.005193
post=[195,335,546,756,966,1183,1400,1628,1780]
pane=[144,324,534,746,956,1173,1390,1618,1841]
screen=Form();bars=Form();clips=Form();wash=Form()
for a,b in zip(pane,pane[1:]):
    screen.box((px((a+b)/2),-.085,.715),px(b)-px(a)-.004,.014,1.13)
top=1.231
bars.rod((px(195)+.055,.04,top),(px(1780)-.055,.04,top),.042,28)
for j,k in enumerate(post):
    x=px(k)
    bars.rod((x,.04,.134),(x,.04,top-(.055 if j in (0,8) else 0)),.040,28)
    bars.rod((x,.04,.138),(x,.04,.151),.056,24)
    bars.rod((x,.04,.151),(x,.04,.168),.046,24)
    if j in [0,8]:
        s=1 if j==0 else -1
        joint=[]
        for i in range(13):
            t=i*pi/24
            joint.append([(x+s*(.055-(.055+.042*cos(v))*cos(t)),.04+.042*sin(v),top-.055+(.055+.042*cos(v))*sin(t)) for v in [tau*m/28 for m in range(28)]])
        bars.loft(joint,True)
    for h,u in [(1.139,1),(.336,-1)]:
        clips.rod((x,.05,h),(x,-.041,h),.023,20)
        clips.rod((x,-.028,h),(x,-.055,h),.033,20,.024)
        for sign in [-1,1]:
            if (j==0 and sign==1) or (j==8 and sign==-1):continue
            a=x+sign*.081;z=h+u*.083
            clips.rod((x,-.044,h),(a,-.049,z),.0105,12,.008)
            clips.rod((a,-.043,z),(a,-.106,z),.015,18)
            clips.rod((a,-.102,z),(a,-.114,z),.022,20,.017)
            clips.rod((a,-.113,z),(a,-.118,z),.008,6)
            wash.rod((a,-.071,z),(a,-.075,z),.0218,20)
            wash.rod((a,-.093,z),(a,-.097,z),.0218,20)
screen.emit("八片夹胶玻璃",clear,.001,2)
bars.emit("不锈钢圆管",brushed,.0009,2)
clips.emit("双臂点驳爪与螺栓",trim,.0006,1)
wash.emit("橡胶缓冲垫",rubber)

# Contours drawn by hand against the straight-on view of the south gate.
# The engraved name is modelled in millimetres as solid inlays, never
# attached to the camera. The tiny offset between strokes prevents z-fights.
def word(name,paths):
    b=Form()
    for j,coords in enumerate(paths):
        for _ in range(2):
            out=[]
            for i,(x0,y0) in enumerate(coords):
                x1,y1=coords[(i+1)%len(coords)]
                for f in [.205,.795]:out.append((x0+(x1-x0)*f,y0+(y1-y0)*f))
            coords=out
        n=len(coords)
        verts=[(px(x),d,pz(y)) for d in (-.09205,-.094-j*.000027) for x,y in coords]
        faces=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
        for f in tessellate_polygon([[Vector((a,b,0)) for a,b in coords]]):
            faces.append(tuple(f));faces.append(tuple(n+k for k in reversed(f)))
        b.extend(verts,faces)
    b.emit(name,frost,.00023,1,letters)
word('北',[
 [(406,717),(417,718),(428,724),(430,737),(420,779),(417,817),(419,857),(415,869),(406,875),(400,869),(401,840),(405,781),(413,734),(411,724)],
 [(369,809),(383,809),(397,816),(400,822),(397,831),(389,834),(376,845),(365,861),(375,853),(401,842),(398,854),(389,870),(382,882),(366,894),(358,892),(353,884),(355,874),(364,868),(372,850),(378,829),(375,820),(367,813)],
 [(421,820),(455,802),(471,791),(478,781),(475,767),(459,741),(466,747),(485,771),(489,792),(479,802),(444,815)],
 [(458,731),(464,732),(459,753),(462,779),(460,808),(457,848),(466,845),(480,837),(491,835),(496,841),(491,851),(465,865),(456,859),(443,858),(438,852),(444,791),(447,755),(452,738)]])
word('京',[
 [(639,731),(650,730),(662,737),(664,747),(655,751),(641,754),(648,748),(646,741)],
 [(592,786),(597,778),(602,777),(605,785),(654,761),(680,751),(689,754),(689,760),(674,764),(620,785),(606,797),(599,801),(592,798)],
 [(624,793),(629,789),(633,798),(639,807),(632,813),(625,811),(622,807)],
 [(628,795),(649,782),(661,777),(668,780),(666,786),(648,800),(659,799),(653,805),(631,810),(635,806),(654,786)],
 [(636,816),(640,819),(639,844),(641,862),(636,872),(631,870),(623,861),(612,857),(628,857),(634,833)],
 [(599,853),(607,851),(632,832),(621,845),(608,864),(601,863),(597,857)],
 [(642,825),(651,826),(662,836),(667,846),(659,851),(649,850),(645,841)]])
word('师',[
 [(841,726),(851,730),(860,738),(855,746),(838,754),(817,776),(796,790),(809,776),(824,763),(843,744),(846,736)],
 [(811,789),(836,771),(848,768),(850,777),(839,789),(830,793),(824,790)],
 [(806,800),(813,802),(815,811),(818,824),(812,837),(806,835),(802,829),(802,820)],
 [(832,802),(842,809),(837,822),(848,820),(839,832),(812,847),(825,830)],
 [(866,763),(887,751),(899,746),(905,751),(898,758),(877,771),(869,779),(873,766),(855,769)],
 [(850,809),(871,780),(885,775),(902,773),(900,782),(891,801),(876,813),(874,807),(885,799),(891,782),(878,784),(854,813)],
 [(867,783),(874,782),(877,794),(873,827),(871,860),(866,876),(860,867),(862,842),(864,805)]])
word('范',[
 [(1034,734),(1036,744),(1029,764),(1023,775),(1018,768),(1018,755),(1024,746)],
 [(1047,751),(1056,745),(1067,744),(1090,735),(1072,748),(1076,756),(1069,766),(1063,764),(1058,755)],
 [(1070,748),(1094,737),(1104,728),(1116,732),(1116,741),(1103,746),(1080,756),(1095,739)],
 [(1053,765),(1055,771),(1049,781),(1047,820),(1044,841),(1047,865),(1041,880),(1030,873),(1028,863),(1037,828),(1042,789)],
 [(1018,787),(1036,772),(1025,789),(1040,789),(1054,783),(1066,782),(1064,792),(1043,805),(1022,813),(1017,808),(1022,797)],
 [(1028,826),(1054,811),(1062,816),(1059,827),(1046,835),(1019,850),(1011,854),(1006,849),(1009,840)],
 [(1083,801),(1102,782),(1122,773),(1127,777),(1121,785),(1104,796),(1099,805),(1108,815),(1096,815),(1089,807),(1092,798)],
 [(1079,801),(1084,805),(1080,839),(1085,846),(1119,842),(1127,839),(1125,812),(1120,801),(1129,810),(1136,833),(1139,848),(1135,854),(1101,855),(1078,856),(1069,849),(1069,834)]])
word('大',[
 [(1295,731),(1307,738),(1317,750),(1315,766),(1305,803),(1298,830),(1281,862),(1261,875),(1243,876),(1234,864),(1247,868),(1259,867),(1274,855),(1289,827),(1296,797),(1301,763),(1301,748)],
 [(1236,824),(1247,829),(1287,816),(1318,809),(1328,805),(1321,796),(1334,798),(1343,803),(1336,812),(1308,817),(1287,830),(1250,841),(1240,839)],
 [(1296,826),(1314,839),(1336,856),(1350,859),(1363,856),(1355,867),(1336,880),(1324,874),(1311,851)]])
word('学',[
 [(1480,765),(1492,765),(1495,778),(1514,762),(1493,794),(1483,797),(1481,783),(1475,770)],
 [(1486,726),(1505,734),(1512,743),(1534,734),(1507,754),(1497,748)],
 [(1523,714),(1539,719),(1543,727),(1522,751),(1504,777),(1508,760),(1528,728)],
 [(1496,752),(1530,740),(1558,718),(1574,715),(1570,732),(1559,766),(1548,783),(1550,763),(1564,721),(1534,744)],
 [(1531,745),(1543,745),(1547,757),(1544,775),(1536,795),(1516,811),(1530,791),(1539,758),(1534,750),(1526,764),(1505,786)],
 [(1497,793),(1524,774),(1536,774),(1527,782),(1505,792),(1486,814),(1471,833),(1507,809),(1537,786),(1568,773),(1582,774),(1580,784),(1567,795),(1537,811),(1536,817),(1526,818),(1521,812),(1565,786),(1570,779),(1555,782),(1535,792),(1501,823),(1478,844),(1466,843),(1464,831),(1482,807)],
 [(1532,813),(1543,819),(1540,844),(1543,866),(1549,891),(1545,900),(1533,896),(1501,882),(1480,869),(1519,882),(1539,886),(1535,866)],
 [(1477,860),(1497,847),(1531,834),(1555,825),(1565,826),(1573,836),(1568,844),(1540,844),(1510,856),(1487,869),(1478,868)]])
