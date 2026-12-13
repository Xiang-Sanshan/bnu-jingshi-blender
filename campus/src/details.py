from base import *
from plaza import MX,MY
import runpy
def create():
    c=group('06b | 场地小品与交通')
    metal=flat('灯杆 • 亚光不锈钢','989b97',.32,.73)
    white=flat('灯罩 • 搪瓷','efe7d4',.47,.23)
    black=flat('铸铁 • 深灰','3f403d',.59,.63)
    concrete=stone('灯脚 • 灰石','95928d',.63,35,.45)
    glass=flat('透光板','dfded1',.19,.39,.33)
    ground=flat('地灯 • 黑玻璃','242a2f',.17,.55,.15)
    # Four narrow stems, branch arms and compound-curved butterfly reflectors
    lamp=bpy.data.collections.new('京师广场 | 双翼路灯')
    b=Geo('双翼 • 灯具与钢管',lamp)
    b.box(0,0,.083,.38,.366,.166,concrete)
    for s in (-1,1):
        for t in (-1,1):
            b.rod((s*.103,t*.065,.15),(s*.103,t*.065,3.69),.026,metal,10)
            b.rod((s*.103,t*.065,3.64),(s*.57,t*.065,4.04),.031,metal,10)
            b.rod((s*.126,t*.126,.14),(s*.126,t*.126,.208),.024,black,6)
        pts=[]
        for j in range(25):
            u=j/24
            z=3.78+.515*(.5-.5*cos(pi*min(1,u*1.32)))-.14*max(0,(u-.63)/.37)**1.35
            w=.12+.17*sin(pi*u)
            for side in [-1,1]:
                pts.extend([(s*(.022+u*1.14),side*w,z+.02),(s*(.022+u*1.14),side*w,z-.025)])
        b.mesh(pts,[(i*4+j,i*4+j+4,i*4+k+4,i*4+k) for i in range(24) for j,k in ((0,2),(2,3),(3,1),(1,0))],white,True)
        b.box(s*.75,0,4.21,.52,.27,.062,glass)
    for z in (.3,1.12,3.18,3.61):
        b.box(0,0,z,.245,.159,.047,metal)
    b.box(0,0,3.52,.133,.081,.56,metal)
    b.rod((0,0,3.62),(0,0,4.43),.012,metal)
    b.get()
    for s in (-1,1):
        for x,y,a in [(23,-18,0),(22.8,1,pi/2),(23,19.9,0),(23.5,39,0),(23.3,65,pi/2),(23.,84.1,0),(38,-15,pi/2),(37,30,pi/2),(39,56,pi/2),(37.5,79,pi/2),(10.5,-37.7,0)]:
            place(c,'Butterfly',lamp,x*s,y,.0,1.,a)
        place(c,'Butterfly • 方碑',lamp,MX+4.14,MY+s*7.55,0,1.,pi*.5)
    b=Geo('草坪 • 线缆桩、投光灯',c)
    for s in (-1,1):
        for y in (49.42,80.16):
            for j in range(8):
                x=s*(.35+j*3.)
                b.box(x,y,.225,.128,.128,.43,white)
                b.box(x,y,.446,.158,.158,.037,metal)
                if j<7:
                    for k in range(8):b.rod((x+s*k*3/8,y,.37-.09*sin(pi*k/8)),(x+s*(k+1)*3/8,y,.37-.09*sin(pi*(k+1)/8)),.009,metal,5)
        for y in (49.42,64.7,80.18,23.4,34.95,16.7,-14.2):
            for x in (8.35,18.5):
                b.box(s*x,y,.124,.34,.27,.17,concrete)
                b.box(s*x,y,.271,.081,.076,.19,black)
                b.tf=Matrix.Translation((s*x,y,.376))@Matrix.Rotation(radians(27),4,'X')
                b.box(0,0,0,.417,.125,.241,black)
                b.box(0,-.064,.0,.38,.022,.205,ground)
                b.tf=None
    b.get()
    sewer=stone('铸铁 • 氧化','4d4038',.7,57,.59)
    b=Geo('排水 • 铸铁井盖、篦子与缝隙',c)
    for x,y in [(-27,11.63),(-22.2,-4.38),(-34,31.21),(-4,-39),(3.6,20.16),(22.8,11.31),(39.1,21.1),(25.25,55.1),(-18,43),(-43,40),(13.2,87)]:
        b.rod((x,y,0),(x,y,.008),.346,sewer,32)
        for rad in (.14,.265,.319):b.ring(x,y,.011,rad,.009,black,48)
        for j in range(42):
            a=tau*j/42
            b.box(x+.22*cos(a),y+.22*sin(a),.012,.11,.011,.006,black,a+.33)
        for j in range(4):b.box(x-.084+.056*j,y,.012,.022,.12,.008,black)
    for x in (-54.7,54.7,-25.5,25.5):
        for i in range(12):
            y=-30+i*11
            b.box(x,y,.002,.35,.68,.01,black)
            for j in range(16):b.box(x,y-.31+j*.041,.008,.348,.023,.009,sewer)
    b.get()
    rust=flat('长凳 • 喷漆','693e25',.6)
    b=Geo('长凳与分类垃圾箱',c)
    for s in (-1,1):
        for y in [-26,-17,32,58,72]:
            x=38*s
            for u in (-.72,.72):
                b.box(x,y+u,.213,.51,.072,.43,black)
                b.box(x+s*.21,y+u,.634,.061,.073,.50,black)
            for j in range(6):
                b.box(x+s*(j*.085-.22),y,.466,.076,1.94,.052,rust)
                if j<4:b.box(x+s*.204,y,.59+j*.09,.052,1.94,.077,rust)
            b.box(x,y+2.06,.43,.47,.865,.86,black)
            b.box(x,y+2.06,.83,.59,.97,.084,metal)
            for d in (-1,1):
                b.box(x,y+2.06+d*.21,.97,.49,.37,.22,black)
                b.box(x-s*.24,y+2.06+d*.21,.47,.034,.38,.64,metal)
            b.box(x,y+2.06,1.12,.56,.94,.061,metal)
    b.get(.009,2)
    if (ROOT/'src'/'bikes.py').exists():
        lib=runpy.run_path(str(ROOT/'src'/'bikes.py'))['ASSETS']
        for s in (-1,1):
            for i,y in enumerate([-28,-21,-14,22,29,54,61,75,83,90,101,108]):
                x=s*(55.66 if y>35 else (54.31 if y<0 else 52.98))
                place(c,'停车区',lib['row_a' if i%2 else 'row_b'],x,y,.039 if y>35 else .013,U(.951,1.02),s*pi/2+U(-.1,.1))
        for i,x in enumerate([-84,-76,-68,65,73,81,89,97]):
            place(c,'自行车 • 教学楼',lib['row_a' if i%2 else 'row_b'],x,52.2,.034,1.,.05)
    if (ROOT/'src'/'south.py').exists():
        import build
        build.wing('south.py',(0,-44.15,.008),0)
    b=Geo('南门 • 不锈钢伸缩轨与围墙',c)
    for s in (-1,1):
        for i in range(24):
            x=s*(4.9+i*.396)
            for a in (-.13,.13):
                b.rod((x,-44.15+a,.11),(x,-44.15+a,1.23),.024,metal,8)
                for p,q in ((1.14,.19),(.19,1.14)):
                    b.rod((x,-44.15+a,p),(x+s*.393,-44.15+a,q),.022,metal,8)
            b.rod((x,-44.28,1.23),(x,-44.02,1.23),.022,metal,8)
            b.rod((x,-44.31,.091),(x,-44.,.091),.094,black,12)
        for i in range(15):
            x=s*(14.65+i*3.12)
            b.box(x,-44.15,1.19,.56,.57,2.43,concrete)
            b.box(x,-44.15,2.39,.78,.79,.143,white)
            b.box(x+s*1.56,-44.15,.26,3.15,.48,.54,concrete)
            for j in range(18):
                b.box(x+s*(.26+j*.15),-44.15,1.38,.025,.052,1.87,black)
            for z in (.72,2.09):b.box(x+s*1.56,-44.15,z,3.11,.058,.061,black)
    b.get()
