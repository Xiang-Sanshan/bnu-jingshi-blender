"""Spatial details of Jingshi Square, added once after plaza.plaza().

The metric paving module and the parterre have been rectified against the
four corners of the Main Hall lawn in 2022 and 2025 photographs.  The
nearly flush stone courses sit above the original ground at z=0.
https://english.bnu.edu.cn/images/2022-09/062a4aa56128407894a1323047dbe0ff.jpeg
https://news.bnu.edu.cn/images/2025-09/14b1deb2bbe2447b870515b5ff9e7edb.jpg
https://120th.bnu.edu.cn/images/fw.png
"""
from base import *


def paving(c):
    # The grid begins beneath the great overhang. It ends at the reveals
    # of the two wings, not at the edges of the campus carriageways.
    g=Geo('前主楼 · 檐下铺装与青灰分格',c)
    border=stone('前庭 · 深灰花岗岩带','605f5c',.54,30,.39,.004,'stone.jpg',None,.29,4.15)
    base=stone('前庭 · 浅灰石材','c2b9aa',.62,58,.33,.006,'stone.jpg',(.918,.507,.5,.005),.38,4.38)
    pale=stone('广场横道 · 暖粉花岗石','c7ac94',.69,47,.32,.005,'stone.jpg',(.83,.441,.5,.004),.34,4.71)
    inset=stone('横道 · 虾红花岗石','ab8b79',.62,67,.31,.004,'stone.jpg',(.47,.49,.5,.004),.32,3.64)
    iron=flat('前庭 · 铸铁落水篦','554f45',.61,.23)
    black=flat('前庭 · 石材企口','342f2c',.74)
    w=62.54
    x_pitch=w/23
    y_pitch=3.023
    y0=92.72
    y1=y0+11*y_pitch
    g.box(0,(y0+y1)/2,.00265,w+.17,y1-y0+.17,.0047,base)
    # Dark inlaid stone at z=6mm. Separate non-overlapping course edges.
    for i in range(12):
        y=y0+y_pitch*i
        g.box(0,y,.0053,w+.203,.188,.0022,border)
        for j in range(23):
            x=x_pitch*(j-11)
            g.box(x,y,.00652,.008,.188,.0004,iron)
    for j in range(24):
        x=-w/2+j*x_pitch
        for i in range(11):
            g.box(x,y0+(i+.5)*y_pitch,.0053,.198,y_pitch-.188,.0022,border)
    # Thresholds frame the seating edges and do not continue through doors.
    for s in (-1,1):
        g.box(31.046*s,109.35,.00529,.042,33.43,.0022,border)
        g.box(23.21*s,91.96,.004,16.24,.074,.0027,inset)
        for ix in (-1,1):
            x=30.67*s
            y=108.71+ix*12.276
            g.box(x,y,.0075,.438,.952,.0067,iron)
            for k in range(15):
                g.box(x,y+.059*(k-7),.011,.378,.027,.003,black)
    g.get()
    # The east-west walk between the flag lawns and the north lawn is
    # an uninterrupted paved plaza, with no asphalt lane down its axis.
    g=Geo('京师广场 · 横向花岗石步行带',c)
    g.box(0,42.86,.00264,110.96,12.01,.00627,pale)
    for s in (-1,1):
        y=42.86+s*5.76
        g.box(0,y,.00598,110.953,.194,.00131,inset)
        for x in (-40.42,-23.961,23.961,40.42):
            g.box(x,42.86+s*5.486,.0063,.376,.337,.0013,inset)
        # Flush drainage at the two ends facing the road.
        for j in range(6):
            x=54.71*s;y=38.087+j*1.909
            g.box(x,y,.0062,.169,1.902,.0026,border)
            g.box(x,y,.0077,.041,1.901,.0013,black)
            for i in range(8):
                g.box(x,y-.815+.233*i,.0088,.068,.012,.0014,iron)
    g.get()


def parterre(c,rng):
    """A low bed of clipped red-leaved plants and golden annuals.
    The ground cover and individual upper leaves both follow its profile.
    """
    g=Geo('中心草坪 · 五瓣花池与金叶镶边',c)
    red=[flat('花坛 · 绛红叶 '+str(i),col,.67) for i,col in enumerate(
        ('843937','a04b44','923d39','763437','672c33','8e3d36'))]
    yellow=[flat('花坛 · 金叶 '+str(i),col,.68) for i,col in enumerate(
        ('d5ab46','dfb852','f1cc64','bea044','d9af54'))]
    side=[flat('花坛 · 侧叶 '+str(i),col,.74) for i,col in enumerate(('605328','704f28','444630'))]
    xc,yc=0.,64.26
    def radius(a):
        d=(a-pi/2+pi/5)%(tau/5)-pi/5
        return 4.58*cos(d)+sqrt(2.779**2-(4.58*sin(d))**2)+.047*sin(44*a)+.071*cos(26*a)+.042*sin(53*a+.73)
    def point(a,r,z):
        return xc+r*cos(a),yc+r*sin(a),z
    def height(a,r):
        return .211+.034*(1-r/7.5)+.011*sin(a*19+r*6)+.008*sin(a*23-r*3)
    N=160
    # The edge has a visible 15 cm drop into the grass.  No decal or card.
    for i in range(N):
        a=tau*i/N;b=tau*(i+1)/N
        ra=radius(a);rb=radius(b)
        d0,d1=ra-.432,rb-.432
        f=lambda t,r:point(t,r,height(t,r))
        g.poly([point(a,ra,.031),point(b,rb,.031),f(b,rb),f(a,ra)],rng.choice(side))
        g.poly([f(a,d0),f(a,ra),f(b,rb),f(b,d1)],rng.choice(yellow[:2]))
        g.poly([(xc,yc,.239),f(a,d0),f(b,d1)],red[4])
    for i in range(5):
        a=pi/2+i*tau/5
        x,y,z=point(a,.982,.226)
        g.rod((x,y,z-.029),(x,y,z+.058),.337,yellow[0],16,.302)
    # Hexagonal spacing with jitter, independent rosettes and local shadows.
    for j in range(-46,47):
        y=j*.16
        for i in range(-43,44):
            x=i*.173+(j%2)*.088+rng.uniform(-.044,.044)
            yy=y+rng.uniform(-.039,.039)
            r=math.hypot(x,yy)
            a=atan2(yy,x)
            bound=radius(a)
            if r>bound-.043:continue
            h=height(a,r)+rng.uniform(-.016,.043)+.009*cos(2*x-y)
            petal=(a-pi/2+pi/5)%(tau/5)-pi/5
            dot=(r*cos(petal)-.982)**2+(r*sin(petal))**2<.34**2
            palette=yellow if dot or r>bound-.465 else red
            if dot:h+=.059
            phase=rng.random()*tau
            pts=[(xc+x,yc+yy,h+.045)]
            for k in range(5):
                theta=phase+k*tau/5
                d=rng.uniform(.077,.143)
                pts.append((xc+x+d*cos(theta),yc+yy+d*sin(theta),h+rng.uniform(-.033,.043)))
            g.mesh(pts,[(0,k+1,(k+1)%5+1) for k in range(5)],rng.choice(palette),True)
    g.get()


def furniture(c,rng):
    g=Geo('主楼前 · 朱褐木花箱与路边灯具',c)
    wood=stone('前庭 · 木色花箱','86503a',.72,9,.357,.004)
    timber=flat('前庭 · 花箱棱边','634034',.59)
    steel=flat('前庭 · 不锈钢','b3b9b6',.245,.712)
    soil=flat('前庭 · 腐殖质','382d22',.93)
    paint=flat('前庭 · 乳白喷漆','dbd7ca',.50,.11)
    trim=flat('前庭 · 箱箍','4b463b',.5,.26)
    flowers=[flat('前庭 · 盆栽 '+str(i),col,.68) for i,col in enumerate(
        ('485921','5a713a','37482b','607237','a74b33','d69f40'))]
    # Against the short ends of the north lawn. Keep pedestrian paths free.
    for y in (48.53,81.023):
        for x in (-21.47,0,21.47):
            g.box(x,y,.237,1.13,.687,.424,wood)
            g.box(x,y,.452,1.03,.594,.032,soil)
            for s in (-1,1):
                g.box(x+.544*s,y,.448,.083,.755,.078,timber)
                g.box(x,y+.333*s,.448,1.073,.087,.078,timber)
                g.box(x+.42*s,y,.063,.093,.681,.119,timber)
                for i in range(7):
                    g.box(x+.142*(i-3),y+.345*s,.227,.012,.017,.358,timber)
                for h in (.128,.369):
                    g.box(x,y+.354*s,h,1.132,.017,.023,trim)
            for j in range(68):
                cx=x+rng.uniform(-.484,.484)
                cy=y+rng.uniform(-.255,.255)
                zz=rng.uniform(.517,.69)-.17*((cx-x)**2+1.9*(cy-y)**2)
                for k in range(4):
                    a=rng.random()*tau
                    g.poly([(cx,cy,.459),(cx+.044*sin(a),cy-.044*cos(a),zz-.037),
                            (cx+.135*cos(a),cy+.135*sin(a),zz),
                            (cx-.044*sin(a),cy+.044*cos(a),zz-.023)],rng.choice(flowers[:4]))
                if j%3==1:g.rod((cx,cy,zz-.045),(cx,cy,zz+.023),.022,rng.choice(flowers[4:]),5,.044)
    g.get()
    # Low curved seating and horizontal stainless steel rails at the north
    # edge of the circular pavement. The central route stays open.
    g=Geo('圆形铺地 · 弧形坐凳及背栏',c)
    granite=stone('圆场 · 灰麻石凳','aca598',.544,68,.29,.003)
    for s in (-1,1):
        def pt(i,r,z):
            a=.192+1.015*i/32
            return (s*r*sin(a),r*cos(a),z)
        for i in range(32):
            q=pt(i+.5,11.83,.382)
            g.box(*q,.371,.439,.103,granite,-s*(.192+1.015*(i+.5)/32))
            for z in (.532,.739,.95):
                g.rod(pt(i,12.04,z),pt(i+1,12.04,z),.032,steel,7)
        for i in range(0,33,4):
            g.rod(pt(i,12.04,.024),pt(i,12.04,.968),.044,steel,9)
            g.rod(pt(i,11.79,.014),pt(i,11.79,.349),.083,paint,7)
            g.rod(pt(i,11.79,.006),pt(i,11.79,.072),.127,steel,8)
    g.get()


def create():
    c=group('03a | 主楼前庭 · 石材分格与中心花坛')
    rng=random.Random(20250919)
    paving(c)
    parterre(c,rng)
    furniture(c,rng)
    return c
