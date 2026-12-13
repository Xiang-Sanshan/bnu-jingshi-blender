"""Haidian perimeter in world coordinates. Keep the existing south gate.

校门方位来自总务部导览图，曲线及高度由公开照片估算。东门的门楣、圆角柱、
题字来自不同时期实拍，西二门采用修缮后形态。北侧两个社区门、南一门和南
二门仅示意。沿街各段墙基、栅栏及岗亭按远景处理，非精测。东门南侧十层
立面是按校方轴测图补充的外景楼体，和 districts.py 内的低层裙房一起使用。
https://zwb.bnu.edu.cn/xwzx/xwdt/6928c7bc214a460890f6139f90189912.htm
https://zwb.bnu.edu.cn/images/2024-08/d951d17f-e123-4455-b6cc-8888421087a5.jpeg
https://iso.bnu.edu.cn/cn/facilities?cid=155&pid=24
https://iso.bnu.edu.cn/uploads/201512/16/FC16496174490328.jpg
https://commons.wikimedia.org/wiki/File:East_gate_of_Beijing_Normal_University_(20200921153346).jpg
https://commons.wikimedia.org/wiki/File:北京师范大学东门.jpg
https://www.walsnet.org/2018/Home/Menu/110.html
https://img.redocn.com/sheying/20190808/beijingshifandaxuedaximen_10507809.jpg.400.jpg
https://web.bnude.cn/files/Content/考试须知附件1.JPG
https://www.bnu.edu.cn/map/images/map21.jpg
"""
from base import *
import ast
from mathutils.geometry import tessellate_polygon
from library import _panel, _lowe, _face, _centres, _pane


def _outline():
    """Read the original hand-surveyed contours without running the South Gate."""
    path=ROOT/'src'/'south.py'
    data=ast.parse(path.read_text(encoding='utf-8'))
    out=[]
    for q in data.body:
        call=q.value if isinstance(q,ast.Expr) else None
        if not isinstance(call,ast.Call) or getattr(call.func,'id','')!='word':
            continue
        paths=ast.literal_eval(call.args[1])
        pts=[p for path in paths for p in path]
        x,y=zip(*pts)
        cx,cy=(min(x)+max(x))/2,(min(y)+max(y))/2
        out.append([[(u-cx,cy-v) for u,v in path] for path in paths])
    return out


def _name(g,letters,m,x,y,z,h,spacing,vertical=True,depth=.037):
    """Each character translated independently, retaining the calligraphic strokes."""
    for k,paths in enumerate(letters):
        for j,path in enumerate(paths):
            q=[]
            for (u,v),(a,b) in zip(path,path[1:]+path[:1]):
                for f in (.16,.84):
                    l=x+(u*(1-f)+a*f)*h/162
                    t=z+(v*(1-f)+b*f)*h/162
                    if vertical:t+=(2.5-k)*spacing
                    else:l+=(k-2.5)*spacing
                    q.append((l,t))
            n=len(q)
            pts=[(u,yy,v) for yy in (y+.009,y-depth-j*.00021) for u,v in q]
            faces=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
            for tri in tessellate_polygon([[Vector((u,v,0)) for u,v in q]]):
                faces.extend((tuple(tri),tuple(i+n for i in reversed(tri))))
            g.mesh(pts,faces,m)


class CampusEdge:
    def __init__(self):
        self.root=group('15 | 校门与边界  /  University gates')
        self.east=group('新街口外大街 · 东门',self.root)
        self.other=group('次入口与社区门',self.root)
        self.walls=group('临街围栏和矮墙',self.root)
        self.letters=_outline()
        self.r=random.Random(20100827)
        self.iron=flat('校墙 · 黑漆铁艺','302f2d',.43,.27)
        self.dark=flat('东门 · 深色分格','242324',.25,.28)
        self.grey=flat('东门 · 石材勾缝','535355',.53)
        self.silver=flat('东门 · 阳极氧化铝','adaea9',.26,.71)
        self.name=flat('东门 · 校名镀钛','e9d9ad',.26,.72)
        self.grit=stone('校墙 · 水刷砂浆','afa595',.77,4.7,.32,.007)
        self.cap=stone('校墙 · 预制压顶','d7d0c4',.67,31,.27,.002)
        self.burgundy=stone('西门 · 砖赭色抹灰','a2574e',.71,5.2,.31,.004)
        self.rose=_panel('西门 · 红花岗岩','995e4d',1.02,.61,.14)
        self.blue=flat('东门 · 牌面','273b55',.38,.28)
        self.ochre=flat('东门 · 门牌','c8934e',.39,.31)
        self.bronze=flat('西门 · 旧铜','4d4034',.36,.67)
        self.cladding=_panel('门房 · 灰石','918b7f',1.2,.65,.08)
        self.window=_lowe('校门 · 玻璃','466071',.095,.58,.24)
        self.stone=stone('东门 · 磨光芝麻灰花岗岩','616161',.208,131,.466,.0017)
        p=self.stone.node_tree.nodes.get('Principled BSDF')
        p.inputs['Coat Weight'].default_value=.31
        p.inputs['Coat Roughness'].default_value=.093

    def boundary(self):
        g=Geo('灰浆矮墙与喷漆立挺',self.walls)
        def run(x,y,x1,y1,red=False,thick=False):
            w=math.hypot(x1-x,y1-y)
            g.tf=Matrix.Translation((x,y,0))@Matrix.Rotation(atan2(y1-y,x1-x),4,'Z')
            n=max(1,round(w/4.37))
            g.box(w/2,0,.186,w,.408,.606,self.grit)
            g.box(w/2,0,.495,w,.441,.09,self.cap)
            if thick:
                # A pierced masonry screen in the faculty housing section.
                for z in (.615,.932,1.249,1.566,1.883,2.201):
                    g.box(w/2,0,z,w,.232,.112,self.cap)
                for a in _centres(0,w,round(w/.401)):
                    g.box(a,0,1.379,.106,.211,1.728,self.cap)
            else:
                for z in (.706,2.042):
                    g.box(w/2,0,z,w,.07,.061,self.iron)
            for i in range(n+1):
                a=w*i/n
                g.box(a,0,1.104,.375,.437,2.367,self.burgundy if red else self.grit)
                g.box(a,0,2.302,.523,.594,.114,self.cap)
                if i==n or thick:continue
                # Three-sided stiles stay visible from every azimuth at low cost.
                for l in _centres(a+.164,a+w/n-.164,12):
                    p=[(l+u,v,t) for t in (.53,2.207) for u,v in
                       ((-.024,-.027),(.024,-.027),(.0,.036))]
                    g.mesh(p,((0,1,4,3),(1,2,5,4),(2,0,3,5),(3,4,5)),self.iron)
        # The south gate's last cast iron span ends at 61.45, y=-44.15.
        run(-707,-55,-199.2,-55,True)
        run(-184.8,-55,-66.55,-55)
        run(-66.55,-55,-61.447,-44.15)
        run(61.447,-44.15,62.78,-55)
        # Jingshi Hotel's south drive meets the street at X=132.7.
        # https://www.openstreetmap.org/way/499432545
        run(62.78,-55,65.16,-55)
        run(69.24,-55,127.73,-55)
        run(137.67,-55,175,-55)
        g.get()
        g=Geo('新街口外大街 · 围栏',self.walls)
        for a,b in ((-55,41.77),(52.23,342.53),(367.61,396.4),(405.6,505)):
            run(175,a,175,b)
        run(175,505,101,505,True)
        run(101,505,101,637.37,True)
        run(101,646.63,101,822,True)
        g.get()
        g=Geo('杏坛路 · 透空墙与铁艺',self.walls)
        for a,b,pierced in ((-55,74.48,True),(83.52,200.94,True),(211.06,528.2,False),(543.8,822,False)):
            run(-707,a,-707,b,True,pierced)
        g.get()
        g=Geo('北界 · 生活区围栏',self.walls)
        for a,b in ((-707,-529.63),(-520.37,-197.8),(-186.2,-4.63),(4.63,101)):
            run(a,822,b,822,True)
        g.get()

    def crest(self,g,x,z,y,r):
        """Concentric bands and the wooden clapper motif are separate metal profiles."""
        def p(u,v,d):return (x+r*u,y-d*r,z+r*v)
        def line(a,b,c,d,w=.023):
            g.rod(p(a,b,.158),p(c,d,.158),w*r,self.name,7)
        for rad,h,t,m in ((1,.003,.055,self.silver),(.941,.055,.081,self.dark),
                          (.761,.083,.117,self.silver),(.72,.117,.134,self.blue)):
            g.rod(p(0,0,h),p(0,0,t),rad*r,m,48)
        for side in (-1,1):
            line(.251*side,.33,.403*side,-.382,.02)
            for i in range(4):
                line((.451+.049*i)*side,-.061,(.451+.049*i)*side,.031+i*.039,.012)
                line(.14*side,.231-.139*i,.268*side,.231-.139*i,.014)
            for i in range(7):
                a,b=i*pi/14,(i+1)*pi/14
                line(.124*side*cos(a),.33+.234*sin(a),.124*side*cos(b),.33+.234*sin(b),.019)
        line(-.25,.33,.25,.33)
        line(-.4,-.37,.4,-.37)
        line(0,.223,0,.04)
        line(-.118,.076,.118,.076)
        line(-.029,-.013,-.153,-.262)
        line(.029,-.013,.153,-.262)
        for i in range(4):
            u=(i-1.5)*.129
            line(u,-.883,u,-.772,.026)
        for i in range(24):
            a=(i/23-.5)*4.78
            if i in (7,14):continue
            for k in (-.026,.026):
                b=a+k
                line(.79*sin(b),.79*cos(b),.901*sin(b),.901*cos(b),.012)

    def planting(self,g):
        edge=stone('东门 · 花池路缘石','bfb6a8',.63,28,.17,.002)
        soil=stone('东门 · 花土','4a3724',.86,18,.44,.011)
        green=[flat('东门 · 草叶',m) for m in ('46552c','303c18','576826','5d7135')]
        yellow=[flat('东门 · 万寿菊',m) for m in ('f1b32e','de9225','ffc634','df781b')]
        # A shallow half-elliptical bed, along the public face of the gate.
        x,y=9.03,-.015
        for j in range(28):
            a,b=pi*j/28,pi*(j+1)/28
            ax,ay=x+2.61*cos(a),y-1.74*sin(a)
            bx,by=x+2.61*cos(b),y-1.74*sin(b)
            g.box((ax+bx)/2,(ay+by)/2,.056,math.hypot(bx-ax,by-ay)-.002,.134,.23,edge,atan2(by-ay,bx-ax))
            g.poly([(x,y,.147),(bx,by,.147),(ax,ay,.147)],soil)
        for j in range(267):
            a=self.r.uniform(0,pi);d=sqrt(self.r.random())
            u=x+2.44*cos(a)*d;v=y-1.58*sin(a)*d
            z=self.r.uniform(.325,.471)
            g.rod((u,v,.119),(u,v,z),.08,self.r.choice(green),5,.131)
            for t in range(2):
                xx=u+self.r.uniform(-.091,.091)
                yy=v+self.r.uniform(-.091,.091)
                g.rod((xx,yy,z-.027),(xx,yy,z+.049),.044,self.r.choice(yellow),5,.062)

    def east_portal(self):
        # Front is at X=174.74, local +X north. Clear opening follows Leyu Road.
        x0,y0=174.74,356
        g=_face(Geo('东门 · 圆角磨光石材及黑色腰线',self.east),x0,y0,1)
        # Five full dark courses plus the continuous top coping.
        cuts=[1.069,2.63,4.191,5.752,7.313,8.874,10.435]
        radius=3.44
        def pier(z0,z1,m):
            arc=[(8.638-radius*cos(i*pi/48),radius-radius*sin(i*pi/48)) for i in range(25)]
            q=arc+[(11.648,0),(11.648,4.031),(5.198,4.031)]
            n=len(q)
            g.mesh([(x,y,z) for z in (z0,z1) for x,y in q],[
               tuple(range(n))[::-1],tuple(range(n,2*n))]+[
               (i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m)
        for z0,z1 in zip([-.145]+[z+.085 for z in cuts[:-1]],[z-.085 for z in cuts]):
            z=(z0+z1)/2
            if z<7.32:
                pier(z0,z1,self.stone)
                pier(z1,z1+.17,self.dark)
                for yy in (1.42,9.09):
                    g.box(-5.814,yy,z,.833,.866,z1-z0,self.stone)
                    g.box(-5.814,yy,z1+.085,.834,.867,.17,self.dark)
                g.box(10.936,7.291,z,1.416,6.52,z1-z0,self.stone)
                g.box(10.936,7.291,z1+.085,1.417,6.523,.17,self.dark)
            else:
                g.box(-.91,5.28,z,25.122,10.56,z1-z0,self.stone)
                g.box(-.91,5.28,z1+.085,25.123,10.561,.17,self.dark)
            # Flush grey grout joints in the milled face, below the metal lettering.
            if z>7.31:
                for u in _centres(-13.471,11.651,23):
                    g.box(u,-.002,z,.015,.008,z1-z0,self.grey)
                g.box(-.91,-.002,z,25.122,.008,.015,self.grey)
            else:
                for u in (8.68,9.773,10.865):
                    g.box(u,-.002,z,.013,.006,z1-z0,self.grey)
                g.box(10.14,-.002,z,3.011,.006,.014,self.grey)
                for j in range(24):
                    a,b=pi*j/48,pi*(j+1)/48
                    ax,ay=8.638-(radius+.004)*cos(a),radius-(radius+.004)*sin(a)
                    bx,by=8.638-(radius+.004)*cos(b),radius-(radius+.004)*sin(b)
                    g.box((ax+bx)/2,(ay+by)/2,z,math.hypot(bx-ax,by-ay),.005,.014,self.grey,atan2(by-ay,bx-ax))
        g.box(-.91,5.285,7.353,25.118,10.56,.117,self.dark)
        g.box(-.91,5.29,10.521,24.82,10.25,.046,self.grit)
        for s in (-1,1):
            g.box(-.91,5.28+s*5.208,10.58,25.125,.157,.193,self.dark)
        g.get()
        g=_face(Geo('东门 · 门厅与吊顶',self.east),x0,y0,1)
        for i in range(17):
            for j in range(9):
                g.box(-9.292+i*1.156,.592+1.169*j,7.265,1.147,1.159,.067,self.cladding)
                if i%2==0 and j%2==1:
                    g.rod((-9.292+i*1.156,.592+1.169*j,7.196),(-9.292+i*1.156,.592+1.169*j,7.237),.118,self.dark,12)
                    g.rod((-9.292+i*1.156,.592+1.169*j,7.19),(-9.292+i*1.156,.592+1.169*j,7.198),.073,self.cap,10)
        # Inside of the rounded north guardroom. Windows face the tree-lined avenue.
        g.box(8.214,7.306,3.59,5.954,6.492,7.32,self.dark)
        for z in (2.02,5.592):
            for j in range(5):
                g.box(5.221,4.73+j*1.277,z,.062,1.21,2.284,self.window)
                g.box(5.187,4.73+j*1.277,z+.512,.092,1.26,.043,self.iron)
            for j in range(4):
                g.box(5.916+j*1.438,10.574,z,1.351,.079,2.031,self.window)
        for z in (.414,3.645,6.872):
            g.box(5.625,7.29,z,.941,6.551,.846,self.stone)
            g.box(8.407,10.412,z,6.471,.327,.847,self.stone)
        g.box(-11.745,5.63,3.575,3.462,9.86,7.426,self.stone)
        for j in range(3):
            g.box(-12.73+j*1.07,.682,5.513,.929,.103,2.84,self.dark)
            g.box(-12.73+j*1.07,.634,5.513,.751,.072,2.65,self.window)
            g.box(-12.73+j*1.07,.719,1.831,.957,.128,2.956,self.window)
        g.box(-11.737,.381,3.23,3.535,.674,.672,self.dark)
        g.box(-5.814,.972,2.265,.711,.047,.457,self.ochre)
        g.get()
        label(self.east,'19',(x0-.926,y0-5.814,2.261),.304,.294,.023,self.iron,pi/2,'arialbd.ttf')
        g=_face(Geo('东门 · 竖题校名和木铎校徽',self.east),x0,y0,1)
        _name(g,self.letters,self.name,9.86,-.048,4.706,.937,1.18)
        self.crest(g,9.86,8.945,-.009,.626)
        g.get()
        g=_face(Geo('东门 · 半圆花池和万寿菊',self.east),x0,y0,1)
        self.planting(g)
        g.get()

    def adjoining(self):
        """Blue-glazed upper block on the existing four-storey podium."""
        g=Geo('东门南侧 · 临街教学楼',self.east)
        m=_panel('东门 · 外墙石材','d5d0c7',1.054,.684,.133)
        blue=[_lowe('临街立窗 '+str(i),t,.124,.60,.24) for i,t in enumerate(('648593','7399ac','78949e'))]
        off=flat('东门 · 窗后阴影','343c3f',.57)
        g.box(158.52,308.056,23.15,11.6,73.56,18.546,m)
        g.box(162.69,304.52,6.972,3.21,66.47,14.19,m)
        g.box(158.52,339.614,6.92,11.57,10.432,14.088,m)
        _face(g,164.329,308.056,1)
        for j in range(9):
            z=2.017+j*3.55
            for i,u in enumerate(_centres(-36.4,36.4,36)):
                if i in (20,21,22,23):
                    g.box(u,-.056,z,1.988,.146,3.56,self.dark)
                    pane=self.window
                elif j<3:
                    pane=self.window
                else:
                    pane=self.r.choice(blue)
                g.box(u,-.144,z,1.85,.103,2.647 if j<8 else 1.62,off)
                _pane(g,u,-.212,z,1.72,2.54 if j<8 else 1.54,pane)
                g.box(u,-.241,z+.406,1.745,.061,.052,self.silver)
            g.box(0,-.078,z-1.575,73.58,.272,.129,self.cap)
        for i in range(37):
            u=-36.4+72.8*i/36
            g.box(u,-.173,18.07,.134,.335,21.748,self.cap if i%2==0 else self.silver)
        for u in (-24.1,5.98,11.99,33.22):
            g.box(u,-.217,17.897,.463,.526,27.966,self.cladding)
        g.box(2.427,-.364,6.982,68.21,.834,.549,self.cladding)
        for i in range(8):
            g.box(-28.414+i*7.993,-.657,3.303,.689,1.269,6.844,self.cladding)
        for u in (-17.27,7.36):
            g.box(u,-1.43,3.528,8.95,3.047,.301,self.grey)
        g.tf=None
        for x in (152.794,164.108):
            g.box(x,308.063,32.656,.245,73.514,.449,self.cap)
        for y in (271.453,344.652):
            g.box(158.41,y,32.663,11.675,.319,.485,self.cap)
        for side,yy in ((0,271.235),(2,344.867)):
            _face(g,158.52,yy,side)
            for u in (-3.526,0,3.526):
                g.box(u,-.072,22.03,2.571,.183,19.694,self.cladding)
                for j in range(6):
                    z=12.657+j*3.55
                    g.box(u,-.218,z,2.13,.142,2.559,self.r.choice(blue))
                    g.box(u,-.321,z,.081,.11,2.62,self.silver)
        _face(g,152.704,308.056,3)
        for i in range(19):
            for j in range(5):
                g.box(-34.27+i*3.827,-.056,16.352+j*3.55,2.648,.126,2.281,self.window)
        g.tf=None
        g.box(157.97,321.64,33.711,8.16,11.864,2.684,self.cladding)
        g.box(157.97,321.64,35.148,8.521,12.27,.273,self.cap)
        for i in range(6):
            g.box(158.52,280.57+i*5.451,33.016,3.547,2.422,1.286,self.cladding)
            for s in (-1,1):
                x=158.52+s*.84
                g.rod((x,280.57+i*5.451,33.634),(x,280.57+i*5.451,33.769),.73,self.dark,14)
        g.rod((158.67,331.77,32.321),(158.67,331.77,34.291),2.964,self.silver,28)
        g.rod((158.67,331.77,34.291),(158.67,331.77,35.126),2.967,self.cap,28,1.382)
        g.get()

    def lodge(self,g,y=-.27):
        g.box(0,y+1.684,1.468,3.379,3.462,2.945,self.cladding)
        g.box(0,y+1.707,3.022,3.847,3.96,.284,self.cap)
        g.box(0,y+1.687,.126,3.565,3.672,.361,self.rose)
        for s in (-1,1):
            for j in (-1,0,1):
                g.box(j*.81,y+1.684+s*1.742,1.723,.756,.054,1.556,self.window)
                g.box(s*1.698,j*.82+y+1.683,1.724,.756,.069,1.54,self.window,pi/2)
            g.box(s*1.716,y+1.683,2.05,2.442,.093,.057,self.silver,pi/2)
        g.box(0,y+3.436,1.225,.996,.098,2.189,self.dark)
        g.box(0,y+3.507,1.437,.866,.054,1.703,self.window)

    def rails(self,g,x,y,h=1.01,n=3):
        for j in range(n):
            a=x+j*1.233
            g.box(a,y,.521,.194,1.331,1.055,self.silver)
            g.box(a,y,1.063,.215,1.42,.081,self.iron)
            for t in (-.563,.563):
                g.rod((a,y+t,.036),(a,y+t,1.081),.104,self.silver,8)
            g.box(a,y-.312,1.13,.133,.117,.169,self.dark)
            if j:
                g.box(a-.594,y,.65,1.021,.072,.472,self.window)

    def small(self,x,y,side,half,title,style='minor'):
        g=_face(Geo(title,self.other),x,y,side)
        tf=g.tf
        for s in (-1,1):
            g.box(half*s,0,1.32,.662,.711,2.79,self.burgundy if side==3 else self.cladding)
            g.box(half*s,0,2.798,.799,.812,.168,self.cap)
            # Open gate leaves, stacked back next to the two piers.
            if style not in ('west','east'):
                for z in (.239,2.19):
                    g.box((half-.42)*s,1.54,z,.129,3.1,.101,self.iron)
                for j in range(17):
                    g.box((half-.421)*s,.103+j*.188,1.23,.043,.043,2.021,self.iron)
        if style=='west':
            # Left-hand rust-red plaque wall and short projecting white guardroom roof.
            g.box(-9.07,-.109,1.179,3.31,.728,2.569,self.rose)
            _name(g,self.letters,self.bronze,-9.069,-.471,1.583,.382,.465,False,.021)
            g.box(-7.973,-.488,2.114,.84,.056,.577,self.ochre)
            label(self.other,'19',tuple(tf @ Vector((-7.973,-.537,2.083))),.314,.283,.012,self.iron,-pi/2,'arialbd.ttf')
            label(self.other,'BEIJING NORMAL UNIVERSITY',tuple(tf @ Vector((-9.066,-.511,1.134))),2.767,.158,.018,self.bronze,-pi/2,'timesbd.ttf')
            g.tf=tf@Matrix.Translation((8.961,1.101,0))
            self.lodge(g)
            g.box(-.512,.111,3.246,5.049,3.59,.293,self.cap)
            g.tf=tf
            self.rails(g,4.583,1.529,n=3)
            for s in (-1,1):
                g.box(s*3.931,2.04,.466,.331,.429,.996,self.cap)
                g.box(s*3.931,2.04,.983,.345,.442,.169,self.dark)
        elif style=='east':
            g.box(-5.37,-.391,.337,1.33,1.112,.853,self.dark)
            g.box(-5.37,-.391,3.283,.853,.634,5.374,self.stone)
            _name(g,self.letters,self.name,-5.37,-.729,3.04,.552,.679)
            self.crest(g,-5.37,5.521,-.712,.268)
            self.rails(g,2.327,1.624,n=3)
            for s in (-1,1):
                g.box((half-.413)*s,0,.663,.132,.627,1.247,self.silver)
                for i in range(7):
                    a=(half-.496-.102*i)*s
                    g.box(a,0,.682,.037,.473,1.16,self.silver)
                    g.rod((a,0,.082),(a-.097*s,0,1.24),.019,self.silver,5)
        elif style=='lanhui':
            g.tf=tf@Matrix.Translation((-half-1.963,.707,0))
            self.lodge(g)
            g.tf=tf
            self.rails(g,-half+1.06,1.611,n=3)
            g.box(-half-1.951,-.187,.083,3.467,1.257,.282,self.rose)
        elif style=='minor':
            g.tf=tf@Matrix.Translation((half+1.954,.73,0))
            self.lodge(g)
            g.tf=tf
            self.rails(g,half-3.41,1.58,n=3)
        elif style=='community':
            self.rails(g,-half+1.18,1.581,n=2)
        g.get()


def create():
    site=CampusEdge()
    site.boundary()
    site.east_portal()
    site.adjoining()
    site.small(-707,536,3,7.8,'西门 · 杏坛路','west')
    site.small(-707,206,3,5.06,'西一门')
    site.small(-707,79,3,4.52,'西二门 · 兰蕙','lanhui')
    site.small(175,47,1,5.23,'东二门 · 小东门','east')
    site.small(-192,-55,0,7.2,'南一门')
    site.small(67.2,-55,0,2.04,'京师大厦西南门','community')
    site.small(132.7,-55,0,4.97,'南二门','community')
    site.small(-192,822,2,5.8,'京师路北端','road')
    for x,y,d,k in ((-525,822,2,'北一'),(0,822,2,'北二'),(101,642,1,'东一'),(175,401,1,'东二')):
        site.small(x,y,d,4.63,'社区'+k+'门','community')
    return site.root
