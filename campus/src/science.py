"""Science Building and the Electronics/Studio group facing it across Jingshi Rd.
Positive X points east, positive Y north. Each entry point has its own origin.
"""
from base import *
from library import _panel, _lowe, _wall, _centres, _pane, _face


def _prism(g,xy,z1,z2,m):
    """Prism with CCW top. Negative scaling of a wing is handled here."""
    if sum(u*b-a*v for (u,v),(a,b) in zip(xy,xy[1:]+xy[:1]))<0:
        xy=xy[::-1]
    n=len(xy)
    g.mesh([(x,y,z) for z in (z1,z2) for x,y in xy],
           [tuple(range(n))[::-1],tuple(range(n,2*n))]+[
              (i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)


def _span(g,p,q):
    """Local +X along the edge, +Y into a counter-clockwise footprint."""
    dx,dy=q[0]-p[0],q[1]-p[1]
    g.tf=Matrix.Translation(((p[0]+q[0])/2,(p[1]+q[1])/2,0)) @ Matrix.Rotation(atan2(dy,dx),4,'Z')
    return sqrt(dx*dx+dy*dy)


class Blocks:
    def __init__(self,media=False):
        self.r=random.Random(199809 if not media else 2004)
        self.media=media
        self.col=group('14 | 电子楼与演播楼  /  Electronics and studios' if media else
                       '13 | 科技楼  /  Science Building')
        sector='电子' if media else '科技'
        self.wall=_panel(sector+' · 釉面砖','ad7462' if media else 'dfdcd3',.43,.23,.19)
        self.belt=_panel(sector+' · 腰线','b9a89d' if media else '9ea9a3',.5,.3,.19)
        self.roof=stone(sector+' · 屋面砂浆','b6ada0',.78,1.1,.34,.006)
        self.paver=stone(sector+' · 花岗石','b8ab97',.67,12,.29,.008)
        self.dark=flat(sector+' · 密封条','242828',.49,.17)
        self.al=flat(sector+' · 氧化铝','989893',.32,.65)
        self.grey=flat(sector+' · 管井','575650',.51,.24)
        self.coil=flat(sector+' · 风道机壳','d2cfc3',.43,.16)
        self.blue=flat(sector+' · 冷却水塔','3e7ca2',.39,.14)
        self.copper=flat(sector+' · 雨落管','ac9276',.52,.32)
        self.clear=_lowe(sector+' · 窗玻','48585d',.168,.48,.49)
        self.mirror=[_lowe(sector+' · 蓝膜 '+str(i),col,.085,.82,.115)
                         for i,col in enumerate(('7496a7','668797','698b9e'))]
        self.room=[flat(sector+' · 窗后 '+str(i),c) for i,c in enumerate(
                   ('4b4b45','4b4541','5e5c56','312f2c','938a79','777873'))]
        self.blind=[flat(sector+' · 帘片 '+str(i),c) for i,c in enumerate(
                    ('c8c0a6','b7b09d','b6b7b1','b0b6b7'))]

    def ac(self,g,x,z):
        """Wall-mounted condensers, fan grille, paired brackets and drainage."""
        g.box(x,-.25,z,.82,.39,.59,self.r.choice((self.coil,self.coil,self.al)))
        g.rod((x-.087,-.441,z),(x-.087,-.454,z),.229,self.grey,12)
        for h in (-.14,-.07,0,.07,.14):
            g.box(x-.087,-.458,z+h,2*sqrt(.051-h*h),.012,.015,self.al)
        for k in (-.292,.292):
            g.box(x+k,-.23,z-.315,.064,.49,.054,self.grey)
        g.box(x+.273,-.448,z+.146,.098,.011,.047,self.blue)
        g.rod((x+.409,-.115,z),(x+.6,-.01,z+.32),.029,self.coil,5)

    def row(self,g,w,n,floors=11,dz=3.59,ww=1.84,ac=.21,panes=2):
        # The recessed rooms are individually backed, leaving light at the reveals.
        m=self.wall
        H=floors*dz
        self.room_depth=1.14
        _wall(g,self.belt,-w/2,w/2,-.1,.32,.39,-.06)
        for j in range(floors):
            z=j*dz
            base=z+.93; top=z+dz-.59
            _wall(g,m,-w/2,w/2,z,base,.36)
            _wall(g,m,-w/2,w/2,top,z+dz,.36)
            if self.media or j in (2,5,8):
                g.box(0,-.017,base-.29,w,.055,.149,self.belt)
            prev=-w/2
            for k,x in enumerate(_centres(-w/2+.14,w/2-.14,n)):
                l,r=x-ww/2,x+ww/2
                _wall(g,m,prev,l,base,top,.36)
                prev=r
                zc=(base+top)/2
                _pane(g,x,1.12,zc,ww+.72,top-base+.47,self.r.choice(self.room))
                for a in (l,r):
                    g.box(a,.685,zc,.09,.86,top-base,self.room[1])
                if self.r.random()<.37:
                    fraction=self.r.choice((.84,.45,.45,.26,.68))
                    _pane(g,x,.44,top-(top-base)*fraction/2,ww,(top-base)*fraction,self.r.choice(self.blind))
                _pane(g,x,.142,zc,ww,top-base,self.clear)
                for a in range(panes+1):
                    g.box(l+a*ww/panes,.122,zc,.064,.093,top-base,self.dark)
                g.box(x,.119,top-.48,ww,.091,.05,self.dark)
                g.box(x,.095,base-.012,ww+.14,.334,.08,self.belt)
                if self.r.random()<ac and j>0 and self.r.random()>.13:
                    self.ac(g,x+.12,base-.427)
            _wall(g,m,prev,w/2,base,top,.36)
        _wall(g,self.belt,-w/2,w/2,H,H+.82,.28)
        g.box(0,.09,H+.86,w+.05,.41,.076,self.al)
        if w>17:
            for x in _centres(-w/2,w/2,max(2,int(w/12))):
                g.rod((x,-.088,.17),(x,-.088,H+.23),.072,self.copper,7)
                for j in range(floors):
                    g.box(x,-.062,j*dz+.53,.17,.195,.065,self.grey)

    def vents(self,g,x,y,z,large=False):
        g.box(x,y,z+.115,3.76,3.16,.23,self.grey)
        if large:
            g.rod((x,y,z+.24),(x,y,z+1.64),1.31,self.blue,32,1.55)
            g.rod((x,y,z+1.64),(x,y,z+2.01),1.56,self.blue,32,1.11)
            g.rod((x,y,z+2),(x,y,z+2.16),1.09,self.al,32)
            g.rod((x,y,z+2.16),(x,y,z+2.21),.96,self.dark,32)
            for t in range(12):
                a=t*pi/6
                g.rod((x+1.31*cos(a),y+1.31*sin(a),z+.24),
                      (x+1.56*cos(a),y+1.56*sin(a),z+1.64),.027,self.al,6)
                g.rod((x,y,z+2.22),(x+cos(a),y+sin(a),z+2.22),.024,self.al,5)
            g.rod((x,y,z+2.2),(x,y,z+2.32),.25,self.al,16)
            return
        for i in (-.85,.85):
            g.box(x+i,y,z+.69,1.48,2.58,1.04,self.coil)
            for j in (-.67,.67):
                g.rod((x+i,y+j,z+1.2),(x+i,y+j,z+1.24),.51,self.grey,12)
                for k in range(-3,4):
                    g.box(x+i+k*.13,y+j,z+1.25,.036,.95-.043*k*k,.022,self.al)
            for j in (-1,1):
                for k in range(6):
                    g.box(x+i,y+j*1.295,z+.36+k*.129,1.28,.024,.048,self.grey)

    def tower(self,s):
        c=group('11F · 北翼' if s==1 else '11F · 南翼',self.col)
        g=Geo('教研室 · 内凹外窗及空调',c)
        H=3.59*11
        y=s*25.2
        for side in (0,2):
            self.row(_face(g,-23.52,y+(7.24 if side==2 else -7.24),side),53.2,15,ac=.31)
        self.row(_face(g,-50.12,y,3),14.48,4,ac=.145)
        g.get()
        g=Geo('电梯塔 · 瓷砖山墙和蓝镜玻璃竖井',c)
        g.box(-23.52,y,H-.126,53.15,14.42,.23,self.roof)
        for j in range(11):
            g.box(-23.5,y,j*3.59+.032,52.91,14.29,.16,self.room[1])
        g.box(8.71,y,H/2+.99,11.45,13.19,H+2.12,self.wall)
        for sign in (-1,1):
            g.box(9.25,y+sign*6.296,H/2+.97,10.53,.65,H+2.1,self.belt)
            g.box(3.66,y+sign*6.928,H/2+.312,1.72,1.27,H+.76,self.wall)
            g.box(3.65,y+sign*7.089,H+.86,1.77,1.01,.8,self.belt)
            for zz in (8,11):
                g.box(3.662,y+sign*7.092,zz*3.59-2.96,1.74,1.009,.21,self.belt)
            g.box(3.86,y+sign*7.12,H+2.38,.27,.37,2.64,self.belt)
            g.box(3.86,y+sign*6.41,H+3.67,.27,1.79,.25,self.belt)
        _face(g,14.447,y,1)
        g.box(0,.14,H+1.28,13.21,.395,1.49,self.belt)
        for k in range(4,44):
            g.box(0,-.003,k+.09,12.31,.013,.013,self.belt)
        g.box(0,-.36,25.24,2.05,.754,36.29,self.dark)
        for i in range(35):
            z=7.055+(i+.5)*1.037
            _pane(g,0,-.749,z,2.025,1.016,self.r.choice(self.mirror))
            if i in (12,22,29):
                g.box(0,-.759,z,.025,.033,1.016,self.dark)
            if i in (11,28):
                g.poly([(-1,-.949,z-.28),(-.01,-.949,z-.28),(-.01,-.757,z+.473),(-1,-.757,z+.473)],self.mirror[0])
                g.box(-.5,-.932,z-.29,1,.06,.048,self.dark)
        g.tf=None
        g.box(11.6,y,H+2.63,4.86,6.02,1.43,self.belt)
        for yy in (-5.9,5.9):
            g.box(13.632,y+yy,H+2.58,.44,.57,1.14,self.belt)
        g.box(13.63,y,H+3.22,.44,12.33,.48,self.belt)
        g.rod((12.1,y,H+3.07),(12.1,y,H+6.48),.044,self.al,7,.013)
        g.get()
        g=Geo('屋顶 · 换热器和给回水管线',c)
        for j in range(9):
            g.box(-47.41+5.81*j,y,H-.001,.08,13.76,.023,self.grey)
        self.vents(g,-8.16,y+1.55,H,True)
        self.vents(g,-43.6,y-2,H)
        self.vents(g,-37.94,y-2,H)
        for j in (-.41,.41):
            g.box(-24.7,y+j,H+.274,41.53,.32,.34,self.al)
            g.rod((-7.4,y+j,H+.24),(-7.4,y+1.3,H+.24),.14,self.grey,8)
        for j in range(8):
            x=self.r.uniform(-32,-12)
            g.box(x,y-3.12,H+.26,.87,.92,.52,self.coil)
            g.box(x,y-3.12,H+.54,.97,1.02,.067,self.al)
        for j in (-1,1):
            g.rod((4.21,y+5.2*j,H+1.99),(4.21,y+5.2*j,H+4.1),.036,self.grey)
            g.box(4.21,y+5.2*j,H+3.8,.22,.18,1.23,self.coil)
            for i in range(9):
                g.box(-48.75+i*5.82,y+5.81*j,H+.166,1.04,.56,.34,self.grey)
        g.get()

    def wings(self,s):
        g=Geo('三层裙房 · 折线翼楼',self.col)
        poly=[(2.5,15.46),(16.06,15.46),(16.06,30.39),(25.06,39.39),
              (15.48,48.97),(2.5,35.99)]
        if s<0:poly=[(x,-y) for x,y in reversed(poly)]
        for p,q in zip(poly,poly[1:]+poly[:1]):
            w=_span(g,p,q)
            self.row(g,w,4 if w<16 else 6,3,3.57,2.13,.19,3)
        g.tf=None
        for j in range(4):
            _prism(g,poly,j*3.57-.18,j*3.57-.008,self.roof)
        g.box(15.01,22.77*s,12.04,2.05,14.66,1.5,self.dark)
        for j in range(11):
            g.box(16.05,s*(16.1+1.355*j),12.04,.03,1.299,1.37,self.mirror[1])
        g.box(15.,s*22.77,12.84,2.55,14.92,.15,self.coil)
        g.get()

    def drum(self):
        g=Geo('切角玻璃门厅 · 悬窗与分层挑檐',self.col)
        plan=[(-3.8,-7.8),(4.6,-16.1),(23.6,-16.1),(32,-7.77),
              (32,7.77),(23.6,16.1),(4.6,16.1),(-3.8,7.8)]
        for z in (.04,3.77,7.37,10.76,14.03):
            _prism(g,plan,z-.19,z,self.roof)
        for x in (3.9,12,20,28):
            for y in (-6,6):
                g.rod((x,y,0),(x,y,14.02),.43,self.belt,18)
        g.box(8,0,6.96,12,13.3,13.9,self.room[1])
        for i,(p,q) in enumerate(zip(plan,plan[1:]+plan[:1])):
            w=_span(g,p,q)
            n=16 if i in (3,7) else round(w)
            for a in _centres(-w/2,w/2,n):
                for z1,z2 in ((0,1.5),(1.5,3.75),(3.75,6.3),(6.3,7.54),(7.54,8.57),
                              (8.85,9.75),(9.75,10.73),(10.73,12.18),(12.18,13.11),(13.38,14.34)):
                    col=self.clear if z2<6.4 else self.r.choice(self.mirror)
                    _pane(g,a,-.021,(z1+z2)/2,w/n-.013,z2-z1-.016,col)
                    if z1 in (1.5,3.75,7.54,10.73):
                        g.box(a,-.035,z1,w/n,.077,.048,self.dark)
                g.box(a-.5*w/n,-.005,7.2,.026,.074,14.4,self.dark)
            for zz in (8.71,13.25):
                g.box(0,-.019,zz,w+.062,.17,.302,self.belt)
                for sign in (-1,1):
                    g.box(0,-.028,zz+sign*.151,w+.1,.25,.052,self.dark)
            g.box(0,.05,14.37,w+.15,.32,.109,self.dark)
            _wall(g,self.belt,-w/2,w/2,13.89,14.34,.206,.08)
            if i==3:
                for x0 in (-5.34,-2.42,.49,2.43,5.34):
                    g.box(x0,-.046,11.07,.956,.089,.021,self.dark)
                g.poly([(-5.806,-.237,11.07),(-4.87,-.237,11.07),
                        (-4.87,-.058,12.14),(-5.806,-.058,12.14)],self.mirror[0])
                g.box(-5.34,-.226,11.07,.949,.035,.054,self.dark)
                for x in (-5.835,-3.89,-1.945,1.945,3.89,5.835):
                    for k in (-.4,.4):
                        g.rod((x+k,-.129,4.62),(x+k,-.129,5.7),.026,self.al,8)
        g.tf=None
        for i in range(7):
            g.box(1.3+4.32*i,0,14.037,.063,22.17,.014,self.al)
        for i in range(5):
            g.box(14,-13.34+i*6.67,14.04,19.32,.058,.021,self.al)
        for s in (-1,1):
            g.box(5.92,s*10.68,14.243,1.56,.94,.32,self.belt)
        g.get()
        gold=flat('科技 · 门楣金属字','dba94c',.32,.63)
        for i,k in enumerate('科技楼'):
            label(self.col,k,(32.129,(i-1)*3.88,11.49),1.17,1.19,.047,gold,pi/2,'STXINGKA.TTF')
        for i,k in enumerate('启功'):
            label(self.col,k,(32.123,6.896,11.85-i*.339),.32,.29,.025,gold,pi/2,'STXINGKA.TTF')
        g=Geo('题款小印',self.col)
        for z in (10.97,11.18):
            g.box(32.117,6.89,z,.048,.24,.024,gold)
        for y in (6.78,6.84,6.94,7):
            g.box(32.117,y,11.08,.047,.021,.22,gold)
        g.get()

    def portico(self):
        g=Geo('玻璃雨棚 · 不锈钢空间网架',self.col)
        # Two pairs of columns, a mirrored fascia, and a tetrahedral steel web.
        for x in (33.16,37.46):
            for y in (-7.26,7.26):
                g.rod((x,y,3.75),(x,y,7.36),.474,self.paver,28)
                g.rod((x,y,7.21),(x,y,7.35),.506,self.coil,24)
                g.rod((x,y,3.74),(x,y,3.96),.502,self.grey,24)
        g.box(35.7,0,7.82,7.68,20.31,1.356,self.grey)
        g.box(35.7,0,8.53,7.82,20.42,.117,self.al)
        g.box(35.7,0,7.13,7.76,20.42,.071,self.dark)
        for side,x,y,w,n in ((1,39.559,0,20.31,20),(0,35.706,-10.16,7.68,8),(2,35.706,10.16,7.68,8)):
            _face(g,x,y,side)
            for u in _centres(-w/2,w/2,n):
                _pane(g,u,-.02,7.827,w/n-.017,1.326,self.mirror[1])
        g.tf=None
        for ix in range(5):
            x=32+1.47*ix
            g.box(x,0,8.612,.062,19.9,.048,self.coil)
            for j in range(12):
                y=-9.9+1.65*j
                p=(x+.735,y+.825,6.617)
                for xx in (x,x+1.47):
                    for yy in (y,y+1.65):
                        g.rod(p,(xx,yy,7.12),.025,self.coil,6)
                if ix:
                    g.rod(p,(x-.735,y+.825,6.617),.029,self.al,6)
                if j:
                    g.rod(p,(x+.735,y-.825,6.617),.029,self.al,6)
        g.get()
        g=Geo('门厅 · 显示屏及台基',self.col)
        for j in range(3):
            g.box(36.08,0,3.868+j*.104,.981-j*.052,4.23-j*.083,.108,self.grey)
        g.box(36.08,0,5.606,.32,3.97,3.28,self.al)
        g.box(36.25,0,5.537,.047,3.58,2.722,self.dark)
        g.box(36.08,0,7.112,.546,4.061,.19,self.al)
        g.get(.018,2)

    def stairs(self):
        g=Geo('花岗石入口 · 休息平台和扶手',self.col)
        g.box(34.4,0,1.862,4.83,19.42,3.757,self.belt)
        g.box(34.39,0,3.727,4.862,19.44,.097,self.paver)
        mats=[self.paver,stone('科技 · 石阶浅色','c5b9a9',.58,11,.3,.004),
              stone('科技 · 石阶深色','ad9b88',.58,11,.3,.004)]
        x0=36.79
        t=.328
        for j in range(24):
            x=x0+t*j+(.92 if j>=12 else 0)
            d=.926+t if j==11 else t
            z=3.774-.15725*j
            g.box(x+d/2,0,z/2-.051,d,15.55,z+.1,self.paver)
            for k,y in enumerate(_centres(-7.764,7.764,12)):
                g.box(x+d/2+.008,y,z-.003,d+.012,1.289,.045,self.r.choice(mats))
        for s in (-1,1):
            p=[(x0,7.92*s,3.78),(x0+12*t,7.92*s,1.893),(x0+12*t+.92,7.92*s,1.893),
               (x0+24*t+.92,7.92*s,.009)]
            for a,b in zip(p,p[1:]):
                def step_box(y,width,lo,hi,m):
                    pts=[(x,y+i*width,z+j) for j in (lo,hi) for x,z,i in
                         ((a[0],a[2],-.5),(b[0],b[2],-.5),(b[0],b[2],.5),(a[0],a[2],.5))]
                    g.mesh(pts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
                step_box(9.07*s,2.653,-.43,.211,self.paver)
                step_box(7.93*s,.342,.21,.301,self.belt)
                g.rod((a[0],a[1],a[2]+.96),(b[0],b[1],b[2]+.96),.048,self.al,10)
                for j in range(5):
                    x=a[0]+(b[0]-a[0])*j/5;z=a[2]+(b[2]-a[2])*j/5
                    g.rod((x,a[1],z+.25),(x,a[1],z+.96),.03,self.al,8)
                for j in range(5):
                    x=a[0]+(b[0]-a[0])*(j+.5)/5
                    z=a[2]+(b[2]-a[2])*(j+.5)/5
                    g.box(x,9.03*s,z*.5-.086,(b[0]-a[0])/5,2.615,z+.161,self.belt)
            g.rod(p[-1],(p[-1][0],p[-1][1],.967),.038,self.al,9)
            g.box(29.78,12.41*s,1.868,6.3,7.92,3.772,self.wall)
            g.box(34.19,11.29*s,1.858,4.76,3.28,3.79,self.wall)
            g.box(31.43,16.26*s,4.063,3.22,.272,.691,self.belt)
            g.box(31.43,16.26*s,4.427,3.24,.341,.072,self.paver)
            g.box(32.82,14.52*s,4.063,.318,3.57,.684,self.belt)
            g.box(32.82,14.52*s,4.427,.408,3.62,.071,self.paver)
            g.box(34.19,12.89*s,4.063,4.81,.412,.697,self.belt)
            g.box(34.19,12.89*s,4.42,4.89,.47,.073,self.paver)
            g.box(36.62,11.29*s,4.063,.39,3.17,.697,self.belt)
            g.box(36.62,11.29*s,4.42,.45,3.27,.073,self.paver)
        g.get()

    def ramp(self,s):
        # 3-D sloping ring, with kerbs and parapets following its true helical grade.
        g=Geo('环形坡道 · 北' if s==1 else '环形坡道 · 南',self.col)
        N=56
        def p(j,r,h):
            a=pi*j/N
            return (38.185+r*cos(a),s*(16.3+r*sin(a)),3.769*j/N+h)
        def strip(l,r,lo,hi,m,under=False):
            pts=[p(i,v,h) if not under or h==hi else (*p(i,v,h)[:2],-.04)
                 for i in range(N+1) for v,h in ((l,lo),(r,lo),(r,hi),(l,hi))]
            faces=[(0,1,2,3),(4*N+3,4*N+2,4*N+1,4*N)]
            for j in range(N):
                for i in range(4):
                    a,b=4*j+i,4*j+(i+1)%4
                    faces.append((a,a+4,b+4,b))
            if s<0:faces=[f[::-1] for f in faces]
            g.mesh(pts,faces,m)
        strip(8.218,12.07,-.12,-.081,self.belt,True)
        strip(8.15,12.14,-.083,0,self.paver)
        for d in (8.27,12.06):
            strip(d-.151,d+.151,-.009,.272,self.belt)
            strip(d-.2,d+.2,.272,.347,self.paver)
            for i in range(N):
                g.rod(p(i,d,.993),p(i+1,d,.993),.046,self.al,7)
                if i%2==0:g.rod(p(i,d,.326),p(i,d,.995),.03,self.al,6)
        for j in range(4):
            strip(8.194,12.087,-.746-j*.636,-.667-j*.636,self.roof)
        # Finish the southern and northern ends next to the glass lobby.
        g.box(28.06,15.36*s,3.791,4.11,2,.052,self.paver)
        g.box(28.11,15.36*s,1.88,4.16,2,3.74,self.belt)
        # Two shallow raised beds fit inside the two curved approaches.
        earth=stone('科技 · 表土','584636',.83,9,.36,.013)
        center=(39.69,17.63*s)
        g.rod((*center,-.065),(*center,.181),4.85,self.paver,42)
        g.rod((*center,.181),(*center,.22),4.55,earth,42)
        foliage=[flat('科技 · 花坛',t) for t in ('375222','608039','764632','465c32','8a3750','832c2c','a54858')]
        for i in range(141):
            a=self.r.uniform(0,tau);r=4.03*sqrt(self.r.random())
            x=center[0]+r*cos(a);y=center[1]+r*sin(a)
            h=self.r.uniform(.492,.764) if r>2.35 else self.r.uniform(.846,1.39)
            m=self.r.choice(foliage[:2]+foliage[3:4] if r>1.88 else foliage[2:])
            g.rod((x,y,.198),(x,y,.7*h),.323,m,6,.474)
            g.rod((x,y,.7*h),(x,y,.896*h),.474,m,6,.134)
            for j in range(22):
                a=self.r.uniform(0,tau)
                rr=self.r.uniform(.08,.56)
                px=x+rr*cos(a);py=y+rr*sin(a)
                pz=h-.37*rr+self.r.uniform(-.07,.11)
                m=self.r.choice(foliage[:2]+foliage[3:4] if r>2.12 else foliage[2:])
                g.poly([(px-.22*cos(a),py-.22*sin(a),pz-.108),
                        (px+.11*sin(a),py-.11*cos(a),pz),
                        (px+.119*cos(a),py+.119*sin(a),pz+self.r.uniform(-.013,.131)),
                        (px-.11*sin(a),py+.11*cos(a),pz)],m)
        g.get()

    def labs(self):
        g=Geo('电子楼 · 教研翼',self.col)
        # The two bars differ in length, colour and eaves and share a recessed link.
        plaster=_panel('电子 · 浅灰镶边','b7a899',.69,.41,.14)
        bay=_panel('电子 · 赭红砖垛','915545',.325,.125,.23)
        for cx,cy,w,d,F in ((-33.56,19,32.9,14.84,4),(19.58,18.77,60.68,15.55,5)):
            H=F*3.54
            for side,y in ((0,cy-d/2),(2,cy+d/2)):
                self.row(_face(g,cx,y,side),w,round(w/3.39),F,3.54,2.34,.156,3)
                n=round(w/3.39)
                for j in range(n+1):
                    x=(w-.3)*(j/n-.5)
                    g.box(x,-.107,H/2+.309,.411,.219,H+.628,bay)
                for j in range(F):
                    g.box(0,-.054,3.54*j+.593,w,.128,.166,plaster)
            for side,x in ((1,cx+w/2),(3,cx-w/2)):
                self.row(_face(g,x,cy,side),d,4,F,3.54,1.731,.1)
                for sign in (-1,1):
                    g.box(sign*(d/2-.46),-.137,H/2+.177,.92,.287,H+.458,bay)
                    g.box(sign*(d/2-1.38),-.074,H/2+.188,.857,.142,H+.377,plaster)
            g.tf=None
            g.box(cx,cy,H-.114,w-.364,d-.376,.239,self.roof)
            for j in range(F):
                g.box(cx,cy,3.54*j,w-.24,d-.24,.183,self.grey)
            for i in _centres(cx-w/2+.89,cx+w/2-.89,round(w/5)):
                g.box(i,cy,H+.018,.048,d-.64,.037,self.al)
            self.vents(g,cx-w/2+6.31,cy+3,H)
            self.vents(g,cx+w/2-7.13,cy-3,H)
            g.box(cx+1.35,cy,H+.36,w-10,.478,.663,self.al)
            g.box(cx,cy,H+1.61,5.27,6.17,3.17,bay)
            g.box(cx,cy,H+3.26,5.69,6.593,.166,self.coil)
            for i in range(8):
                g.box(cx,cy-3.11,H+1.27+i*.125,3.42,.058,.073,self.grey)
            y=cy-d/2
            x=cx+1
            g.box(x,y-.262,1.631,5.44,.53,3.29,self.dark)
            for i in (-2,-1,0,1,2):
                g.box(x+i,y-.538,1.511,.94,.038,2.49,self.mirror[1])
            g.box(x,y-1,3.17,6.29,2.461,.299,plaster)
            for j in range(3):
                g.box(x,y-1.26-.328*j,.12*(2-j),6.83-.44*(2-j),2.52+.658*j,.16,self.paver)
        g.get()
        g=Geo('电子楼 · 门廊与连廊',self.col)
        self.row(_face(g,-9.03,10.79,0),17.26,5,3,3.56,2.17,.04)
        self.row(_face(g,-13.95,24.63,2),7.72,2,3,3.56,2.17,.04)
        g.tf=None
        g.box(-13.44,17.96,10.56,8.422,13.72,.216,self.roof)
        g.box(-9.29,16.84,5.09,16.54,7.645,10.28,self.room[1])
        g.box(-8.51,6.039,5.191,17.02,10.382,10.393,plaster)
        g.box(-8.51,6.039,10.51,17.39,10.717,.252,self.roof)
        for side,x in ((1,.08),(3,-17.09)):
            _face(g,x,6.03,side)
            for j in range(3):
                for k in (-3.48,-1.17,1.17,3.48):
                    g.box(k,-.023,1.82+j*3.32,2.18,.098,2.22,self.mirror[2])
                    g.box(k,-.089,1.82+j*3.32,.068,.053,2.32,self.dark)
                g.box(0,-.091,3.237+j*3.32,10.35,.29,.19,self.belt)
        g.get()

    def studio(self):
        g=Geo('演播楼 · 摄影棚与技术间',self.col)
        stucco=_panel('演播 · 陶土面砖','c69c8b',.36,.18,.2)
        foyer=_panel('演播 · 灰砂石','cec5b4',.79,.46,.159)
        rear=stone('演播 · 深灰金属','524745',.49,9,.27,.0014)
        x,y=-27.42,-12.47
        g.box(x,y,7.261,45.06,27.81,14.63,stucco)
        g.box(x,y,14.64,45.19,28,.241,self.roof)
        for a in (-1,1):
            g.box(x+22.51*a,y,14.85,.342,28.24,.81,foyer)
            g.box(x,y+13.9*a,14.85,45.151,.33,.81,foyer)
        for i in range(21):
            g.box(x-20.5+2.05*i,y,14.79,.062,27.32,.073,self.al)
        for side,xx,yy,w,n in ((1,-4.84,y,27.74,6),(3,-50.006,y,27.74,6),
                               (0,x,-26.431,45.003,10),(2,x,1.498,45.003,10)):
            _face(g,xx,yy,side)
            g.box(0,-.127,.29,w,.357,.622,self.belt)
            for k in range(n+1):
                u=(w-.73)*(k/n-.5)
                g.box(u,-.231,6.56,.519,.464,13.21,foyer)
            g.box(0,-.138,12.927,w+.21,.45,.701,foyer)
            g.box(0,-.084,13.6,w+.23,.287,.521,rear)
            for j in _centres(-w/2+.42,w/2-.42,n):
                if abs(j)<4.01 and side in (1,3):continue
                g.box(j,-.138,7.16,w/n-.89,.271,10.04,rear)
                for i in range(10):
                    g.box(j+(i-4.5)*.339,-.292,7.22,.102,.183,9.41,self.grey)
                if side in (1,3):
                    for i in range(3):
                        g.box(j,-.362,2.17+i*3.62,3.57,.09,2.32,self.mirror[1])
                        g.box(j,-.429,2.17+i*3.62,.076,.087,2.31,self.al)
                else:
                    g.box(j,-.25,1.42,3.47,.143,1.239,self.mirror[2])
                    for s in (-1,1):g.box(j+s*.51,-.326,1.42,.061,.06,1.244,self.al)
            if side in (1,3):
                g.box(0,-.454,4.711,8.021,1.17,9.512,foyer)
                g.box(0,-1.02,2.231,6.161,.133,4.467,rear)
                for u in _centres(-2.85,2.85,6):
                    g.box(u,-1.11,2.263,.88,.058,3.972,self.mirror[1])
                    g.box(u,-1.15,3.033,.902,.058,.061,self.al)
                g.box(0,-1.631,4.284,8.569,3.61,.341,foyer)
                g.box(0,-1.471,.016,8.59,3.437,.197,self.paver)
        g.tf=None
        for xx in (x-14.4,x+12.43):
            self.vents(g,xx,y-4.36,14.891)
            g.box(xx,y-.143,15.16,1.118,5.792,.794,self.al)
        g.box(x-.861,y+3.327,15.119,28.07,.926,.753,self.al)
        self.vents(g,x-3,y+8.1,14.888)
        g.get()


def create():
    sc=Blocks()
    for side in (-1,1):
        sc.tower(side)
        sc.wings(side)
        sc.ramp(side)
    sc.drum()
    sc.portico()
    sc.stairs()
    return sc.col


def electronic():
    media=Blocks(True)
    media.labs()
    media.studio()
    return media.col
