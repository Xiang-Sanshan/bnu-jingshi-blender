"""The surrounding massing follows the campus plan. Context facades are typological."""
from base import *
def create():
    c=group('05 | Campus • 中远景建筑')
    wall1=stone('英东楼 • 浅灰面砖','aaa79f',.64,5.5,.24)
    wall2=stone('京师大厦 • 暖砂岩','be996a',.59,7,.31)
    ivory=stone('老教室 • 水刷石','b9b7a9',.72,14,.34)
    red=stone('老教室 • 砖','884b39',.71,16,.31)
    ecru=stone('浅米涂料','bbb2a4',.72,6,.28)
    charcoal=flat('深色框 • 铝','504c47',.38,.55)
    trim=flat('浅色压顶','c9c4b7',.54,.15)
    slab=stone('外墙 • 分格与阴影','746f68',.64,13,.25)
    flashing=flat('金属 • 窗套','898a89',.38,.38)
    glass=[flat('中空玻璃 '+str(i),co,.145,.51,.18) for i,co in enumerate(('363e45','405260','293740','233342','778188','4a5f6d'))]
    hvac=flat('机外板','c9c9bf',.5,.15)
    shade=flat('外机扇','464a4b',.72,.14)
    roof=flat('屋面 • 卷材','74726c',.86)
    def block(name,x,y,w,d,levels,mat,spacing=3.6,h=3.58,base=0,rot=0,style=0,close=True,facades=(0,1,2,3),cap=True):
        g=Geo(name,c)
        M=Matrix.Translation((x,y,base))@Matrix.Rotation(rot,4,'Z')
        g.tf=M
        tot=levels*h+.56
        g.box(0,0,(tot-.23)/2,w,d,tot+.23,mat)
        g.box(0,0,tot+.056,w+.30,d+.30,.112,trim)
        g.box(0,0,tot+.121,w-.38,d-.38,.027,roof)
        if not close:
            # A broken cornice and spandrel bands give the distant skyline real depth.
            g.box(0,0,tot-.96,w+.24,d+.24,.26,slab)
            for sign in (-1,1):
                for l in range(1,levels):
                    g.box(0,sign*(d*.5+.072),l*h-.16,w+.12,.18,.24,trim if l%3 else slab)
                for k in range(max(1,int(w/12))):
                    g.box((k+.5)*w/max(1,int(w/12))-w/2,sign*(d/2+.25),tot*.48,1.05,.56,tot*.96,mat)
        if cap:
            g.box(w*.22,.1*d,tot+1.64,w*.19,d*.39,3.16,mat)
            g.box(w*.22,.1*d,tot+3.29,w*.19+.24,d*.39+.24,.19,trim)
            for i in range(5 if close else 1):
                u,v=U(-.40,.025)*w,U(-.35,.36)*d
                g.box(u,v,tot+.48,1.4,1.8,.94,flashing)
                g.rod((u,v,tot+.94),(u,v,tot+.99),.55,shade,16)
            if close:
                for j in range(4):
                    u=w*U(-.43,.42)
                    g.rod((u,.28*d,tot),(u,.28*d,tot+U(2,6)),.033,charcoal,6)
        for side in facades:
            length,depth=(w,d) if side%2==0 else (d,w)
            g.tf=M@Matrix.Rotation(side*pi/2,4,'Z')@Matrix.Translation((0,-depth/2,0))
            n=max(1,int(length/spacing));pitch=(length-.58)/n
            g.box(0,-.11,tot-.12,length+.17,.22,.21,trim)
            if close:g.box(0,-.06,.34,length,.13,.76,slab)
            for j in range(levels):
                z=h*(j+.53)
                if style in (1,2):
                    g.box(0,-.03,z,length-.28,.075,h*.455,slab if style==2 else charcoal)
                elif close:
                    g.box(0,-.024,z+h*.42,length,.053,.082,trim)
                for i in range(n):
                    u=-length/2+.29+pitch*(i+.5)
                    r=pitch*(.57 if style==0 else .955)
                    wh=h*(.51 if style==0 else .41)
                    g.box(u,-.085,z,r,.088,wh,rng.choice(glass))
                    if close:
                        for q in [-1,1]:
                            g.box(u+q*r*.5,-.136,z,.065,.15,wh+.12,flashing)
                            g.box(u,-.155,z+q*.5*wh,r+.22,.24,.08,trim if style!=1 else flashing)
                        g.box(u,-.14,z,.042,.08,wh,flashing)
                        g.box(u,-.14,z+wh*.238,r,.087,.049,flashing)
                        if style==1:
                            g.box(u-r*.36,-.58,z-wh*.35,.036,.93,.056,charcoal)
                            g.box(u+r*.36,-.58,z-wh*.35,.036,.93,.056,charcoal)
                            for k in range(5):g.box(u,-.31-.19*k,z-wh*.33,r,.13,.056,flashing)
                        if (style!=2 and rng.random()<(.62 if style==1 else .24)):
                            a=u+r*.23;f=z-wh*.72-.13
                            g.box(a,-.27,f,.88,.415,.56,hvac)
                            g.rod((a-.09,-.486,f),(a-.09,-.534,f),.204,shade,16)
                            for k in range(4):g.box(a-.09,-.537,f-.15+.10*k,.30,.026,.014,hvac)
                            g.box(a,-.31,f-.315,.94,.53,.05,flashing)
                            g.rod((a+.43,-.28,f),(a+.56,-.03,f+.43),.024,hvac,6)
                if close and style!=1:
                    g.box(-length*.48,-.16,z-.17,.123,.145,h,flashing)
        return g.get()
    # Yingdong, west of the bronze. The north bar joins the diagonal court.
    block('英东楼 | 北翼',-114,16,89,12.2,7,wall1,3.48,3.54,style=1,facades=(0,2,3))
    block('英东楼 | 南翼',-115,-29.8,90,12.,7,wall1,3.48,3.54,style=1,facades=(0,1,2,3))
    block('英东楼 | 内院斜翼',-96.2,-3.5,46,12,7,wall1,3.25,3.54,rot=radians(44),style=1,facades=(0,2))
    block('英东楼 | 西连廊',-126,-3.2,38,12,7,wall1,3.3,3.54,rot=radians(-44),style=1,facades=(0,2))
    block('英东楼 | 低厅',-84.1,-15,28.4,18,3,wall1,2.94,4.1,style=2,cap=False)
    g=Geo('英东楼 | 东山墙、天桥与瓷砖缝',c)
    g.box(-69.14,15.72,13,1.6,13.9,26.4,wall1)
    g.box(-69.14,15.72,26.45,1.6,13.9,.54,trim)
    g.box(-68.28,15.8,24.25,.23,12.2,2.16,slab)
    for i in range(14):
        g.box(-68.11,15.8,23.23+i*.154,.20,12.2,.085,flashing)
    for i in range(6):
        z=1.58+i*3.56
        g.box(-68.29,10.45,z,.19,1.67,2.05,glass[i])
        g.box(-68.12,10.45,z-1.05,.47,1.92,.096,flashing)
        g.box(-68.12,10.45,z,.15,.061,2.05,trim)
        g.box(-68.16,10.45,z+.50,.13,1.72,.067,trim)
        g.box(-68.09,10.45,z-1.45,.61,.92,.51,hvac)
        g.rod((-67.78,10.46,z-1.45),(-67.71,10.46,z-1.45),.19,shade,20)
    for j in range(33):g.box(-68.332,8.89+j*.425,11.5,.019,.009,23,slab)
    for j in range(61):g.box(-68.332,15.72,.075+j*.378,.019,13.87,.009,slab)
    g.box(-70.41,1.63,14.51,2.2,19.4,1.74,wall1)
    g.box(-70.41,-7.4,7.0,2.2,1.86,14.06,wall1)
    g.get()
    # Jingshi hotel tower with stepped top, tan cladding and lower conference hall.
    block('京师大厦 | 裙房',106,-4,67,75,3,wall2,4.6,4.27,style=0,cap=False,facades=(0,1))
    block('京师大厦 | 客房',99.2,11.9,51.5,34.6,12,wall2,3.36,3.49,12.92,rot=radians(-20),style=2,cap=False)
    block('京师大厦 | 西塔',87.65,13.5,23.3,31.65,13,wall2,3.88,3.56,12.9,style=0,cap=True,facades=(0,2,3))
    g=Geo('京师大厦 | 体块 • 西立面',c)
    g.box(99.4,13.1,56.1,36.8,20.8,4.7,wall2,radians(-20))
    g.box(99.4,13.1,58.6,37.3,21.4,.41,trim,radians(-20))
    for j in range(15):
        y=29.6-j*4.74
        g.box(72.37,y,6.2,.39,.85,12.73,wall2)
        if j not in (3,5,9,12):
            g.box(72.47,y-2.35,6.4,.19,3,9.75,glass[0])
            for k in range(13):g.box(72.24,y-2.35,1.6+k*.77,.32,3,.052,flashing)
            for k in range(5):g.box(72.25,y-.93-k*.71,6.32,.34,.068,9.71,flashing)
    for j in range(9):
        g.box(72.4,-4,12.57-j*1.49,.24,75,.034,slab)
    g.box(71.12,-4,13.23,3.6,76,.41,wall2)
    g.box(71.3,28,11.72,8,16.1,.77,wall2)
    for y in (22,34):g.box(68.41,y,5.81,1.21,1.21,11.6,wall2)
    g.get()
    label(c,'京师大厦',(75.95,13.3,61.),18.7,2.95,.071,red,-pi/2)
    # North side of transverse path: 1960s classroom bars.
    for s,y,txt in [(-1,71,'教十楼'),(1,78,'教二楼')]:
        block(txt+' | 主体',s*115,y,85,15.2,5,ivory,3.65,3.72,style=0,cap=False)
        for x in (76.5,151.):
            block(txt+' | 端部',x*s,y,11.8,24.7,5,ecru,3.38,3.76,style=0,cap=False,facades=(0,2,1 if (x>100)==(s>0) else 3))
        gg=Geo(txt+' | 双坡屋脊',c)
        for a in (-1,1):
            q=[(s*x,y+a*v,h) for x,v,h in [(69.4,0,23),(69.4,8.55,19.3),(160,8.55,19.3),(160,0,23)]]
            gg.poly(q if s*a<0 else q[::-1],slab)
            gg.box(s*115,y+a*8.17,19.17,89.5,.57,.44,trim)
        for x in (70,160):gg.poly([(s*x,y-8.,19.25),(s*x,y+8.,19.25),(s*x,y,23)],ecru)
        # Staggered rooftop vent stacks, roof seams and eaves.
        for k in range(54):
            x=s*(70.2+1.66*k)
            for d in (-1,1):
                gg.rod((x,y,23.038),(x,y+d*8.46,19.407),.027,flashing,5)
        gg.rod((s*69.3,y,23.1),(s*160.4,y,23.1),.114,flashing,8)
        for xx in (76.5,151.):
            x=s*xx
            for a in (-1,1):
                gg.box(x+a*5.86,y,19.775,.21,24.81,.44,slab)
                gg.box(x,y+a*12.33,19.775,11.8,.23,.44,slab)
            for k in range(5):
                gg.box(x+3.5,y-10.52+k*4.7,20.07,.93,.83,.76,slab)
                gg.box(x+3.5,y-10.52+k*4.7,20.52,1.02,1.1,.13,flashing)
            gg.rod((x-3.9,y-9.45,19.69),(x-3.9,y-9.45,23.76),.04,flashing,8)
        for x in (86,91,122,147):
            gg.box(s*x,y-2.23,22.23,1.95,1.61,2.08,ivory)
            gg.box(s*x,y-2.23,23.33,2.09,1.85,.19,slab)
            for k in range(3):gg.box(s*x,y-3.05,22.62+k*.21,1.83,.08,.079,flashing)
        gg.get()
    for s in (-1,1):
        block('教九楼' if s<0 else '教三楼',s*144,125,61,21,5,ivory,3.3,3.77,rot=pi/2,cap=False)
        block('教八楼' if s<0 else '教四楼',s*112,174,83,17,5,ivory,3.3,3.72)
        block('校园 • 林荫道',s*113,207,74,28,6,red,3.34,3.58,close=False)
    # Low to middle-distance surroundings. Massing, windows and rooftops, not a panorama.
    palette=[ivory,ecru,red,wall1,wall2]
    for s in (-1,1):
        for y in (-138,-84,-22,49,126,188,250,327):
            block('街区 | 西侧与东侧',s*U(196,243),y,U(26,53),U(20,44),rng.randint(5,13),rng.choice(palette),4.6,3.35,close=False)
        for x in (28,94,158):
            for y in (-105,263):
                block('街区 | 南侧与北侧',x*s,y+U(-7,9),U(39,62),U(18,35),rng.randint(5,12),rng.choice(palette),4.6,3.38,close=False)
    for i in range(16):
        # Roof plant and the irregular residential skyline beyond the teaching district.
        x=-292+i*37.1
        y=302+17*cos(21*i)
        h=18+21*(.5+.5*sin(i*15.59))+15*(i%3==0)
        w=23+5*cos(i*2.97)
        g=Geo('地平线 | 住宅与机房',c)
        g.tf=Matrix.Translation((x,y,-.19))@Matrix.Rotation(.13*sin(i*1.37),4,'Z')
        m=palette[(3*i+1)%5]
        g.box(0,0,h/2,w,17,h,m)
        for j in range(int(h/3.3)):
            for l in range(6):
                g.box(w*((l+.5)/6-.5),-8.53,1.85+j*3.25,w*.11,.11,1.81,glass[(i+l*3+j*2)%6])
                if l in (1,4):g.box(w*((l+.5)/6-.5),-8.86,1.02+j*3.25,w*.164,.81,.44,trim)
        g.box(0,0,h+.24,w+.81,17.7,.56,trim)
        g.box(3.1,1.85,h+1.92,w*.47,6.2,3.41,m)
        g.rod((-3,2,h),(-3,2,h+6+3*i%5),.094,flashing,6)
        g.get()
    for i in range(34):
        a=tau*i/34+U(-.06,.06);r=U(330,506)
        m=rng.choice(palette)
        z=U(20,52) if i%4 else U(52,82);w=U(24,48);d=U(18,34)
        g=Geo('远景 | 北京城市天际线',c)
        g.tf=Matrix.Translation((r*cos(a),r*sin(a)+52,-.15))
        g.box(0,0,z/2,w,d,z,m)
        g.box(w*.18,1,z+1.22,w*.48,d*.53,2.44,m)
        for j in range(int(z/3.49)):
            g.box(0,0,j*3.49+1.75,w+.07,d+.07,1.45,rng.choice(glass))
        for j in range(10):
            g.box(w*(j*.103-.46),0,z*.49,1.02,d+.16,z*.98,m)
            g.box(0,d*(j*.103-.46),z*.49,w+.16,.98,z*.98,m)
        g.box(0,0,z+.18,w+.7,d+.7,.48,trim)
        for j in (1,2):
            g.box(-w*.27,d*(.23*j-.36),z+1.48,2.2,2.2,2.59,slab)
            g.rod((-w*.28,d*.13,z+1),(-w*.28,d*.13,z+8),.07,flashing,6)
        g.get()
