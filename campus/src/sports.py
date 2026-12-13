"""BNU Haidian athletic precinct. Local origins at plan centres, Z=0 grade.
The two fields use the same survey axes. The only grandstand belongs to
the East field. Geometry remains independent of viewpoint and time."""
from base import *
import ast
from mathutils.geometry import tessellate_polygon

def _tf(x,y,a=0):
    return Matrix.Translation((x,y,0)) @ Matrix.Rotation(a,4,'Z')

def _inscription(c,g,text,x,y,z,w,h,m,a=0,font="simkai.ttf",d=.035):
    p=g.tf @ Vector((x,y,z)) if g.tf else (x,y,z)
    return label(c,text,p,w,h,d,m,(atan2(g.tf[1][0],g.tf[0][0]) if g.tf else 0)+a,font)

def _logotype(g,c,x,y,z,w,h,m):
    # Share the six handwritten contours already surveyed at South Gate.
    # Read only literal coordinate lists, without executing its geometry.
    src=ROOT/'src'/'south.py'
    if not src.exists():
        _inscription(c,g,'北京师范大学',x,y,z,w,h,m)
        return
    data=ast.parse(src.read_text(encoding='utf8'))
    for expr in data.body:
        if not isinstance(expr,ast.Expr) or not isinstance(expr.value,ast.Call) or getattr(expr.value.func,'id','')!='word':
            continue
        for j,shape in enumerate(ast.literal_eval(expr.value.args[1])):
            pairs=[]
            for i,(u,v) in enumerate(shape):
                u1,v1=shape[(i+1)%len(shape)]
                for f in [.16,.84]:
                    pairs.append((x+(u*(1-f)+u1*f-968)*w/1220,z-(v*(1-f)+v1*f-805)*h/179))
            n=len(pairs)
            pts=[(u,yy,v) for yy in [y+.021,y-.033-.0003*j] for u,v in pairs]
            faces=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
            for p in tessellate_polygon([[Vector((u,v,0)) for u,v in pairs]]):
                faces.extend((tuple(p),tuple(i+n for i in reversed(p))))
            g.mesh(pts,faces,m)

def _rail(g,path,m,high=1.03,rows=4,span=1.52,r=.038):
    for p,q in zip(path,path[1:]):
        p=Vector(p);q=Vector(q)
        k=max(1,math.ceil((p-q).length/span))
        for j in range(k+1):
            if j==k and tuple(q)!=tuple(Vector(path[-1])):continue
            v=p.lerp(q,j/k)
            g.rod(v,v+Vector((0,0,high)),r*.78,m,7)
        for j in range(1,rows+1):
            a=Vector((0,0,high*j/rows))
            g.rod(p+a,q+a,r if j==rows else .011,m,9 if j==rows else 5)

def _stringer(g,p,q,w,h,m):
    x,y,z=p;u,v,t=q
    a=atan2(v-y,u-x)
    d=w*sin(a)/2;e=w*cos(a)/2
    g.mesh([(i+f*d,j-f*e,k+o) for o in (-h*.5,h*.5) for i,j,k,f in [(x,y,z,1),(u,v,t,1),(u,v,t,-1),(x,y,z,-1)]],
           [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)

def _netwire(g,p,q,m,r=.006):
    axis=(Vector(q)-Vector(p)).normalized()
    a=axis.orthogonal().normalized()*r
    b=axis.cross(a)*.866
    g.mesh([Vector(loc)+u for loc in (p,q) for u in (a,-.5*a+b,-.5*a-b)],
           [(0,1,4,3),(1,2,5,4),(2,0,3,5)],m,True)

def _roof_training_deck(g,steel,silver,slab,trim):
    # The 2026 school maintenance photograph shows an open-net roof, long
    # purlins over transverse beams and shallow bowstring trusses.
    g.box(38.45,-6.7,14.006,18.86,51.29,.352,slab)
    for j in range(7):
        y=-32.38+j*8.56
        g.box(38.45,y,23.265,19.08,.336,.556,steel)
        path=[]
        for i in range(13):
            t=(i-6)/6
            q=(38.45+t*9.41,y,23.585+.616*(1-t*t))
            path.append(q)
            if 0<i<12:
                g.box(q[0],y,(23.411+q[2])*.5,.074,.077,q[2]-23.411,trim)
        for p,q in zip(path,path[1:]):_stringer(g,p,q,.096,.095,trim)
    for i in range(13):
        x=29.15+i*1.55
        g.box(x,-6.7,23.634,.19,51.3,.276,steel)
    # Diamond netting at a coarse display pitch so it survives the aerial cut.
    for bs in [-1,1]:
        for i in range(207):
            c=-44+i*.36
            t0=max(-9.266,-32.148-c);t1=min(9.266,18.718-c)
            if t0>=t1:continue
            _netwire(g,(38.45+t0*bs,c+t0,24.232),(38.45+t1*bs,c+t1,24.232),silver)
    paint=flat('体育馆 | 训练区绿线','407963',.77)
    for s in [-1,1]:
        g.box(38.45+s*5.485,-6.76,14.188,.072,23.78,.008,paint)
        g.box(38.45+s*4.115,-6.76,14.188,.064,23.78,.008,paint)
        g.box(38.45,-6.76+s*11.885,14.188,11.056,.078,.008,paint)
        g.box(38.45,-6.76+s*6.401,14.188,8.27,.074,.008,paint)
    g.box(38.45,-6.76,14.188,.072,12.803,.008,paint)
    # Stair access and service louvres at the north end.
    g.box(35.211,15.833,15.655,11.747,5.835,3.014,steel)
    g.box(35.211,15.833,17.22,11.888,5.97,.153,slab)
    for i in range(13):g.box(37.265,12.878,15.241+i*.11,4.73,.145,.053,silver)
    for s in [-1,1]:g.box(32.145+s*.462,12.881,15.356,.913,.102,2.326,trim)

def gym():
    c=group('体 01 | 邱季端体育馆')
    rnd=random.Random(2008)
    steel=flat('体育馆 | 深蓝灰氟碳铝板','516575',.326,.44)
    trim=flat('体育馆 | 折边型材','304452',.28,.57)
    joint=flat('体育馆 | 幕墙耐候胶','141e25',.62)
    silver=flat('体育馆 | 拉丝不锈钢','bcc2c5',.262,.79)
    sign=flat('体育馆 | 拉丝题名','f2eadd',.245,.5)
    white=flat('体育馆 | 灯盘','e8dfc9',.47)
    spandrel=flat('体育馆 | 背衬玻璃','b6c3ca',.226,.42)
    backing=flat('体育馆 | 室内阴影','17232c',.88)
    floor=stone('体育馆 | 白麻花岗石','b6ada1',.59,27,.36,.004)
    step=stone('体育馆 | 磨面台阶','a9a69f',.68,41,.54,.003)
    deck=stone('体育馆 | 机刨铺地','bcb5a7',.68,64,.58,.004,'stone.jpg',(.92,.46,0,.004),.32,6)
    roof=stone('体育馆 | 防水屋面','bdbbb1',.72,2,.46,.008)
    glass=[flat('体育馆 | 低辐射幕墙 '+str(i),h,.053+i*.009,.33,.21) for i,h in enumerate(['8eafbd','9dbcc6','97afbb','95b9c8','87a7b5'])]
    dark=flat('体育馆 | 门厅深玻璃','728b91',.085,.34,.32)
    curtains=[flat('体育馆 | 内窗帘 '+str(i),q,.81) for i,q in enumerate(('9e9f9a','858e95','bab2a4'))]
    for mat in [dark,*glass]:
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['IOR'].default_value=1.515
        bs.inputs['Coat Weight'].default_value=.59
        bs.inputs['Coat Roughness'].default_value=.046

    # Two independent volumes, joined by a roof lattice over an open cut.
    g=Geo('邱季端 • 主副馆内层及屋面',c)
    g.box(0,0,-.045,118,91.8,.104,deck)
    for cx,cy,w,d in [(-16.5,0,63,65),(38.45,-6.7,19.1,51.6)]:
        h=23.68 if cx<0 else 13.93
        g.box(cx,cy,h/2,w-4.12,d-4.12,h,backing)
        for ht in [.12,4.115,13.62,19.15,23.635]:
            if ht>h:continue
            g.box(cx,cy,ht,w-.37,d-.37,.221,trim if ht!=23.635 else roof)
        if cx>0:
            _roof_training_deck(g,steel,silver,roof,trim)
            continue
        g.box(cx,cy,23.748,w-.62,d-.62,.086,roof)
        for k in range(1,int(w/2.5)):
            g.box(cx-w/2+k*2.5,cy,23.804,.032,d-.6,.033,spandrel)
        for s in [-1,1]:
            g.box(cx+s*(w/2-.18),cy,23.78,.39,d,.44,steel)
            g.box(cx,cy+s*(d/2-.18),23.78,w,.39,.44,steel)
            for k in range(6):
                for x,y in [(cx+s*(w/2-3.5),cy+(k-2.5)*(d-10)/6),(cx+(k-2.5)*(w-10)/6,cy+s*(d/2-3.5))]:
                    g.box(x,y,23.963,.66,.65,.345,spandrel)
                    g.box(x,y,24.168,.788,.757,.095,steel)
                    g.box(x,y,24.237,.64,.63,.064,spandrel)
    for k in range(8):
        x=-31.5+k*4.26
        g.box(x,0,23.99,.16,19.18,.398,steel)
        if k<7:
            g.box(x+2.13,0,24.063,4.13,18.93,.21,glass[1])
            for y in range(-9,10,3):
                g.box(x+2.13,y,24.195,4.2,.115,.07,silver)
    # The cover between the two halls is open to the air.
    for j in range(13):g.box(21.98,-32.34+j*4.262,23.705,14.12,.245,.53,steel)
    for i in range(3):g.box(16.3+5.8*i,-6.73,23.43,.27,51.58,.46,steel)
    for i in [-13.46,5.72]:
        g.box(21.914,i,4.05,14.0,6.82,.37,steel)
        g.box(21.914,i,7.51,14,6.85,.24,trim)
        for side in [-1,1]:
            g.box(21.914,i+3.3*side,5.81,13.99,.088,3.2,glass[2])
            for j in range(14):g.box(15.45+j,i+side*3.31,5.825,.061,.148,3.25,steel)
    g.get()

    def wall(name,x,y,a,n,pitch,entry=None,vertical=False):
        # A wall has its own local frame. Outside is local negative Y.
        g=Geo('幕墙 • '+name,c);g.tf=_tf(x,y,a)
        span=n*pitch
        annex=name.startswith('附馆')
        for k in range(n+1):
            col=(k-n*.5)*pitch
            g.box(col,.0,11.935,.716,.472,23.87,steel)
            for side in [-1,1]:
                g.box(col+side*.335,-.249,11.94,.024,.021,23.87,trim)
            for z in [4.0,7.62,12.2,15.07,19.35]:
                g.box(col,-.241,z,.667,.012,.022,joint)
        for z,h,d in [( .21,.37,.27),(4.19,.24,.19),(7.51,.09,.081),(12.12,.214,.25),(13.1,.21,.27),(14.12,.22,.25),(19.34,.21,.2),(23.5,.39,.27)]:
            g.box(0,-.054,z,span,d,h,steel)
        for j in range(n):
            u=(j-(n-1)/2)*pitch
            inner=pitch-.701
            divisions=10
            p=inner/divisions
            skip=entry and abs(j-n//2)<=1
            styles=[.35,4.15,7.53,8.52,12.12,13.11,14.12,15.52,18.59,19.37,23.49]
            for row,(z0,z1) in enumerate(zip(styles,styles[1:])):
                if skip and row==1:continue
                if annex and row>=6:continue
                strips=divisions if entry and row not in (4,5) else 2
                for section in range(strips):
                    gl=rnd.choice(glass) if row not in (4,5,8) else (spandrel if row!=8 else glass[2])
                    g.box(u+(section-(strips-1)*.5)*inner/strips,.075,(z0+z1)*.5,inner/strips-.004,.046,z1-z0-.024,gl,rnd.uniform(-.006,.006))
                if row not in (0,1,4,5,6,9):
                    g.box(u,.016,z0,inner,.099,.042,trim)
            for i in range(1,divisions):
                xx=u-inner*.5+i*p
                if skip:
                    g.box(xx,.027,2.22,.039,.103,3.81,trim)
                    g.box(xx,.027,15.53,.044,.108,15.91,trim)
                else:g.box(xx,.027,11.91,.039,.109,23.24,trim)
                if annex:continue
                if i in (2,5,8):
                    # Occasional outward-tilted operable transoms.
                    if rnd.random()<.37:
                        base=xx-.05; far=xx+p-.077
                        g.poly([(base,-.286,16.87),(far,-.286,16.87),(far,-.033,18.53),(base,-.033,18.53)],glass[4])
                        for pi0 in [base,far]:
                            _stringer(g,(pi0,-.286,16.87),(pi0,-.033,18.53),.051,.057,trim)
                        g.box((base+far)/2,-.297,16.867,far-base,.064,.061,trim)
                    else:
                        g.box(xx+p*.5,-.022,16.828,p-.037,.091,.052,trim)
            if annex:
                for i in range(28):
                    z=14.227+i*.331
                    _netwire(g,(u-inner/2,.073,z),(u+inner/2,.073,z),trim,.008)
                for i in range(25):
                    x1=u-inner/2+(i+.5)*inner/25
                    _netwire(g,(x1,.072,14.185),(x1,.072,23.546),trim,.008)
                g.box(u,.193,14.811,inner,.283,.135,steel)
                g.box(u,.115,17.274,inner,.206,.153,steel)
            elif rnd.random()>.13:
                # Visible curtain folds and gallery balustrades behind the outer glass.
                for i in range(13):
                    g.box(u-inner/2+inner*(i+.5)/13,.74+(i%2)*.13,16.47,inner/13+.027,.07,4.23,rnd.choice(curtains),(-1)**i*.18)
                g.box(u,.411,15.52,inner,.058,.049,silver)
            for k in range(2):
                x0=u+(k-.5)*inner*.59
                g.box(x0,1.1,12.51,1.1,.57,.08,white)
            if skip:
                for sign_dir in [-1,1]:
                    g.box(u+sign_dir*3.31,-.857,5.98,.383,1.82,3.79,steel)
                    g.box(u+sign_dir*3.096,-.85,5.97,.049,1.81,3.69,trim)
                g.box(u,-.865,7.708,7.018,1.84,.402,steel)
                g.box(u,-.861,7.498,6.409,1.789,.056,trim)
                for offset in [-1.83,0,1.83]:
                    g.rod((u+offset,-.969,7.458),(u+offset,-.969,7.498),.163,silver,18)
                    g.rod((u+offset,-.969,7.451),(u+offset,-.969,7.458),.136,white,18)
                for i in range(7):
                    q=u-3.06+i*1.02
                    g.box(q,-.025,5.866,.068,.18,3.29,trim)
                    if i<6:
                        g.box(q+.51,.04,5.88,1.012,.056,3.224,dark)
                        g.box(q+.51,-.056,6.97,1.02,.12,.084,trim)
                        g.box(q+.51,-.056,4.36,1.02,.134,.125,trim)
                        q1=q+(.883 if i%2==0 else .137)
                        g.rod((q1,-.259,4.9),(q1,-.259,6.08),.023,silver,9)
                        for z in [4.973,5.992]:g.rod((q1,-.267,z),(q1,-.02,z),.019,silver,8)
        if entry=='N':
            _logotype(g,c,0,-.144,11.239,4.72,1.261,sign)
            _inscription(c,g,'邱季端体育馆',0,-.136,9.744,5.78,1.205,sign)
        if vertical:
            u=span/2-.26
            g.box(u,-.237,16.148,1.273,.333,15.598,steel)
            for i,ch in enumerate('北京师范大学邱季端体育馆'):
                _inscription(c,g,ch,u,-.449,21.89-i*1.116,.846,.921,sign)
            g.rod((u,-.44,23.14),(u,-.493,23.14),.422,sign,36)
            g.rod((u,-.493,23.14),(u,-.509,23.14),.377,steel,36)
            _inscription(c,g,'师大',u,-.514,23.14,.56,.293,sign,d=.012)
        g.get()
    wall('北 • 晨曦路',-16.5,32.5,pi,7,9,'N')
    wall('南 • 立身路',-16.5,-32.5,0,7,9,'S')
    wall('西 • 主馆',-48,0,-pi/2,7,65/7)
    wall('东 • 内院',15,0,pi/2,7,65/7,vertical=True)
    wall('附馆 • 北',38.45,19.1,pi,2,9.55)
    wall('附馆 • 南',38.45,-32.5,0,2,9.55)
    wall('附馆 • 东',48,-6.7,pi/2,6,8.6)
    wall('附馆 • 院侧',28.9,-6.7,-pi/2,6,8.6)

    # Main steps and the two transverse return stairs at the south entrance.
    g=Geo('北入口 • 花岗岩三跑台阶及扶手',c)
    g.tf=_tf(-16.5,32.5,pi)
    g.box(0,-1.953,2.105,28.21,4.155,4.21,floor)
    def flight(x,w):
        for k in range(27):
            dy=1.05 if k==13 else .31
            hi=(4.209/26)*(k if k>13 else k+1)
            if k==13:hi=4.209/2
            y=-13.078+min(k,13)*.31+max(k-14,0)*.31+(1.05 if k>13 else 0)
            g.box(x,y+dy/2,hi/2,w,dy+.002,hi-.009,step)
            g.box(x,y+dy/2-.011,hi-.019,w-.009,dy+.028,.045,floor)
            g.box(x,y+.039,hi+.005,w-.055,.026,.003,trim)
            for j in range(7):
                xj=x+(j-3+(k%2)*.42)*w/7.83
                g.box(xj,y+dy/2-.011,hi-.018,.005,dy+.029,.046,joint)
        for s in [-1,1]:
            x0=x+s*(w/2-.116)
            _rail(g,[(x0,-13.074,.084),(x0,-9.048,2.125),(x0,-7.994,2.125),(x0,-3.965,4.253),(x0,-2.418,4.253)],silver,.909,4,1.53,.044)
    for i in (-1,0,1):flight(i*9.43,9.185 if i==0 else 8.96)
    leaves=[flat('体育馆 | 扶手绿篱 '+str(i),col,.77) for i,col in enumerate(('3b632b','6e8d39','75963c','3d7135','4f782b','9bb756'))]
    ivy=flat('体育馆 | 藤枝','506335',.78)
    for sign_dir in [-1,1]:
        for x0 in (4.753,14.08):
            x0*=sign_dir
            for k in range(26):
                yy=-13.078+k*.31+(1.05 if k>=13 else 0)
                hh=(k+1)*.1619+.092
                g.box(x0,yy+.155,hh/2,.401,.31,hh,step)
            g.box(x0,-8.524,1.09,.398,1.057,2.18,step)
            path=[(x0,-13.092,.214),(x0,-9.048,2.303),(x0,-7.997,2.303),(x0,-3.966,4.41)]
            for a,b in zip(path,path[1:]):
                _stringer(g,a,b,.411,.212,floor)
                if abs(x0)>9:continue
                # Assisted by the inner handrail wires, short twining branches
                # form narrow, tapered runs up both flights.
                for j in range(round((b[1]-a[1])*13)):
                    p=Vector(a).lerp(Vector(b),rnd.random())
                    p.x+=rnd.uniform(-.13,.13);p.z+=.079
                    q=p+Vector((rnd.uniform(-.11,.11),rnd.uniform(-.04,.16),rnd.uniform(.12,.55)))
                    g.rod(p,q,.006,ivy,4,.003)
                    for i in range(13):
                        stem=p.lerp(q,rnd.random())
                        ang=rnd.random()*tau
                        length=rnd.uniform(.055,.129)
                        ray=Vector((cos(ang),sin(ang),rnd.uniform(-.62,.54)))*length
                        perp=Vector((-ray.y,ray.x,.01))*.39
                        mid=stem+ray*.47
                        tip=stem+ray-Vector((0,0,.027))
                        g.mesh([stem,mid+perp,tip,mid-perp,mid+Vector((0,0,.019))],
                               [(0,4,1),(1,4,2),(2,4,3),(3,4,0)],rnd.choice(leaves),True)
        g.box(sign_dir*14.08,-2.01,2.133,.402,4.015,4.266,step)
        _rail(g,[(sign_dir*14.075,-3.96,4.291),(sign_dir*14.075,-.166,4.291)],silver,1.037,4)
    g.get()
    g=Geo('南入口 • 桥廊、侧阶及馆名',c)
    g.tf=_tf(-16.5,-32.5)
    g.box(0,-2.477,3.946,26.85,5.069,.525,step)
    g.box(0,-4.766,3.547,26.85,.52,1.323,floor)
    for k in range(26):
        g.box(k-12.5,-5.034,3.553,.011,.017,1.294,trim)
    g.box(0,-5.048,3.567,26.8,.014,.012,trim)
    _logotype(g,c,-4.847,-5.117,3.574,8.47,1.013,steel)
    _inscription(c,g,'邱 季 端 体 育 馆',4.421,-5.093,3.563,8.773,.942,steel)
    _rail(g,[(-13.37,-4.97,4.213),(13.37,-4.97,4.213)],silver,1.113,5)
    for x in (-11.6,-6.2,6.2,11.6):
        g.box(x,-3.97,1.724,.59,.59,3.448,steel)
    for s in [-1,1]:
        for i in range(26):
            xx=s*(13.425+(i+.5)*.35)
            z=(26-i)*4.21/26
            g.box(xx,-2.535,z-.118,.356,4.862,.235,step)
            g.box(xx,-2.535,z-.015,.379,4.871,.035,floor)
        for y in [-4.978,-.186]:
            _stringer(g,(s*13.425,y,3.781),(s*22.52,y,-.197),.221,.831,floor)
            _rail(g,[(s*13.425,y,4.205),(s*22.52,y,.166)],silver,1.064,5)
    g.get()
    return c


# East track grandstand, visible from both fields. U runs north along the
# façade, V runs west from the trackside edge toward the service lane.
def _grandstand(c):
    frame=_tf(-49.9,0,pi/2)
    plaster=stone('看台 • 淡黄砂浆','efe1bc',.69,6,.34,.0035)
    bare=stone('看台 • 水泥灰','b8b4ac',.63,26,.52,.003)
    red=flat('看台 • 砖红压顶','803830',.57)
    metal=flat('看台 • 银灰栏杆','c3c4bf',.31,.6)
    rail=flat('看台 • 栏板','d4d9d7',.43,.12)
    dark=flat('看台 • 背衬','253234',.56)
    glazing=flat('看台 • 窗扇','647d82',.092,.46,.25)
    glazing2=flat('看台 • 反光窗扇','718486',.118,.53,.29)
    seal=flat('看台 • 框胶条','243636',.646)
    drain=flat('看台 • 雨水管','bab8ac',.421,.26)
    sill=stone('看台 • 磨灰踢脚','b2ae9f',.738,15,.39,.002)
    chairs=[flat('看台 • 排椅 '+str(i),v,.539) for i,v in enumerate(['a74339','e0d8bc','3a78a2','ad5042','cbc9ae','4282aa'])]
    truss=flat('看台 • 网架漆','c8c9c4',.494,.27)
    blue=flat('看台 • 彩钢屋面','587d9f',.378,.24)
    roof=flat('看台 • 热镀锌底板','9a9fa0',.388,.55)
    g=Geo('主席台 • 附属健身房及梁柱',c);g.tf=frame
    g.box(0,8.46,1.53,127.8,15.64,3.06,plaster)
    g.box(0,8.4,3.011,128.28,16.31,.274,red)
    g.box(0,8.4,3.164,128.14,16.19,.086,bare)
    g.box(0,8.429,.249,127.873,15.742,.405,sill)
    g.box(0,8.431,.451,127.883,15.769,.052,bare)
    for s in [-1,1]:
        v=.61 if s<0 else 16.308
        for i in range(22):
            x=(i-10.5)*5.73
            g.box(x,v,2.129,4.675,.082,.774,seal)
            for k in range(8):
                xx=x+(k-3.5)*.587
                g.box(xx,v+s*.05,2.128,.532,.046,.73,glazing2 if (i+2*k)%7<3 else glazing)
                if (7*i+3*k)%13==2:
                    _stringer(g,(xx,v+s*.081,2.464),(xx,v+s*.273,1.793),.515,.038,glazing2)
                    g.box(xx,v+s*.273,1.793,.527,.042,.041,metal)
            for k in range(9):
                g.box(x+(k-4)*.587,v+s*.068,2.125,.052,.087,.784,rail)
            for z in [1.73,2.529]:g.box(x,v+s*.055,z,4.739,.128,.058,rail)
            g.box(x,v+s*.111,1.683,4.821,.232,.069,sill)
            g.box(x,v+s*.126,2.587,4.871,.25,.053,plaster)
        for k in range(23):
            x=(k-11)*5.73
            g.box(x,v+s*.116,1.428,.51,.305,2.856,plaster)
            g.box(x,v+s*.122,.264,.518,.326,.443,sill)
            if k%3==1:
                pipe=v+s*.372
                g.rod((x,pipe,.267),(x,pipe,2.885),.068,drain,10)
                g.rod((x,pipe,.267),(x,pipe+s*.166,.183),.068,drain,10)
                for h in [.484,1.525,2.379]:
                    g.rod((x,pipe,h-.028),(x,pipe,h+.028),.074,metal,9)
                    g.box(x,v+s*.292,h,.169,.126,.036,metal)
        for x in [-60.14,-37.244,-20.055,20.055,37.244,60.14]:
            g.box(x,v+s*.205,1.247,1.884,.238,2.422,dark)
            g.box(x,v+s*.394,.077,2.027,.49,.11,bare)
            for a in [-1,1]:
                g.box(x+a*.424,v+s*.333,1.224,.797,.055,2.168,glazing)
                g.box(x+a*.421,v+s*.374,.384,.804,.042,.499,bare)
                for z in [.156,.631,2.291]:
                    g.box(x+a*.424,v+s*.384,z,.833,.053,.056,metal)
                for k in [-1,1]:
                    g.box(x+a*.424+k*.41,v+s*.375,1.228,.039,.046,2.185,metal)
                g.rod((x+a*.112,v+s*.479,.918),(x+a*.112,v+s*.479,1.426),.023,metal,8)
                for z in [.957,1.389]:
                    g.rod((x+a*.112,v+s*.479,z),(x+a*.112,v+s*.365,z),.019,metal,7)
            g.box(x,v+s*.377,2.477,2.161,.901,.108,red)
            g.box(x+1.143,v+s*.116,1.514,.337,.088,.203,dark)
            g.box(x+1.143,v+s*.164,1.512,.308,.024,.166,metal)
            g.box(x+1.143,v+s*.179,1.559,.261,.017,.027,red)
    # The back face sits beside the narrow passage leading to the West track.
    for s in [-1,1]:
        g.box(41.1*s,12.59,4.943,45.44,7.33,3.76,plaster)
        g.box(41.1*s,12.59,6.945,45.6,7.40,.289,red)
        for k in range(8):
            x=s*(21.08+k*5.69)
            g.box(x,16.287,5.02,3.832,.121,1.529,glazing)
            for j in range(5):g.box(x+(j-2)*.934,16.369,5.02,.068,.091,1.55,rail)
            g.box(x,16.363,5.36,3.841,.117,.061,rail)
    g.box(0,11.71,6.52,34.6,9.236,6.78,plaster)
    for s in [-1,1]:
        v=7.09 if s<0 else 16.34
        for i in range(3):
            x=(i-1)*8.09
            g.box(x,v,8.538,7.62,.116,1.253,glazing)
            for j in range(10):g.box(x+(j-4.5)*.846,v+s*.063,8.539,.082,.085,1.32,rail)
            for z in [7.905,9.176]:g.box(x,v+s*.068,z,7.708,.091,.091,rail)
        g.box(0,v,9.876,34.86,.31,.237,red)
    for i in range(6):
        for v in [6.7,15.74]:
            g.box((i-2.5)*6.555,v,7.29,.69,.718,8.404,plaster)
            g.box((i-2.5)*6.555,v,11.465,.822,.885,.175,metal)
    for i in range(4):
        g.box(0,1.68+i*1.412,3.214+i*.118,31.29,1.42,.167+i*.225,bare)
    for i in range(38):
        u=(i-18.5)*.922
        g.box(u,.294,3.737,.921,.046,.897,rail)
        g.rod((u-.451,.265,3.084),(u-.451,.265,4.56),.033,metal,7)
    _rail(g,[(-17.55,.234,3.154),(17.55,.234,3.154)],metal,1.37,1,3)
    g.get()
    g=Geo('阶梯 • 双色椅与通道',c);g.tf=frame
    rr=random.Random(2018)
    for side in [-1,1]:
        for j in range(13):
            h=3.368+j*.344
            v=2.11+j*.813
            g.box(side*41.27,v,(h+3.19)/2,45.41,.838,h-3.19,bare)
            for block in range(3):
                hue=(block if side>0 else 2-block)
                for i in range(26):
                    u=side*(19.845+block*14.92+i*.514)
                    # Folded seat, turned-up back and a curved front lip.
                    color=chairs[hue+(3 if rr.random()>.87 else 0)]
                    profile=[(-.239,.034),(-.235,.123),(.012,.101),(.184,.131),(.234,.345),(.266,.351)]
                    g.mesh([(u+s*.247,v+y,h+a) for y,a in profile for s in [-1,1]],
                           [(j0,j0+1,j0+3,j0+2) for j0 in range(0,10,2)]+[(0,2,4,6,8,10),(11,9,7,5,3,1)],color)
            for i in range(4):
                u=side*(18.912+i*14.92)
                g.box(u,v+.23,h+.046,1.471,.399,.137,plaster)
        for i in range(4):
            u=side*(18.912+i*14.92)
            _rail(g,[(u,1.6,3.35),(u,12.73,7.802)],metal,.879,2,2.13)
        _rail(g,[(side*18.33,.488,3.24),(side*63.95,.488,3.24)],metal,1.038,4,2.362)
        _rail(g,[(side*18.35,13.291,7.613),(side*63.69,13.291,7.613)],metal,1.211,4,2.12)
        g.box(side*41.27,13.87,7.408,45.4,3.71,.45,bare)
        for i in range(20):
            h=3.208*(1-i/20)
            g.box(side*(64.213+i*.33),2.12,h/2,.342,3.21,h,bare)
        for v in [.598,3.637]:
            _rail(g,[(side*64.024,v,3.215),(side*70.802,v,.113)],metal,.946,3)
        for i in range(6):
            g.box(side*64.161,2.913+i*1.813,3.951+i*.353,.458,1.84,1.88+i*.77,plaster)
    # Timing cabin and south clock, oriented toward the pitch.
    g.box(-42,14.32,8.401,4.42,3.806,2.774,plaster)
    g.box(-42,14.32,9.935,4.718,4.107,.228,red)
    g.box(-42,14.32,11.287,4.17,3.79,2.554,glazing)
    g.box(-42,14.32,12.72,4.69,4.171,.226,red)
    g.box(-42,12.355,11.282,2.418,.16,2.34,rail)
    for j in range(12):
        a=tau*j/12
        g.box(-42+.982*sin(a),12.237,11.28+.982*cos(a),.076,.075,.081,dark)
    g.rod((-42,12.197,11.28),(-41.37,12.197,11.745),.039,dark,8)
    g.rod((-42,12.194,11.28),(-42.49,12.194,11.63),.055,dark,8)
    g.get()
    g=Geo('主席台 • 双层空间桁架及彩钢屋面',c);g.tf=frame
    g.box(0,7.678,13.213,37.52,19.004,.158,roof)
    g.box(0,7.678,13.33,37.63,19.16,.129,blue)
    for i in range(88):
        g.box((i-43.5)*.424,7.678,13.422,.064,19.144,.081,blue)
    for v in [-1.82,17.176]:g.box(0,v,13.165,37.713,.183,.398,blue)
    for u in [-18.709,18.709]:g.box(u,7.678,13.127,.221,19.195,.39,blue)
    for i in range(19):
        u=(i-9)*2.066
        g.rod((u,-1.706,13.084),(u,16.99,13.084),.055,truss,7)
        if i<18:g.rod((u+1.033,-.667,11.562),(u+1.033,15.97,11.562),.061,truss,7)
    for j in range(10):
        v=-1.702+j*2.075
        g.rod((-18.608,v,13.079),(18.608,v,13.079),.059,truss,7)
        if j<9:g.rod((-17.565,v+1.037,11.562),(17.565,v+1.037,11.562),.064,truss,7)
        if j==9:continue
        for i in range(18):
            u=(i-8.5)*2.066
            for sx in [-1,1]:
                for sy in [-1,1]:
                    g.rod((u,v+1.037,11.562),(u+sx*1.033,v+1.037+sy*1.037,13.085),.035,truss,6)
    for u in [-15.85,-10.8,-5.28,0,5.28,10.8,15.85]:
        for v in [2.404,7.669]:
            g.rod((u,v,11.587),(u,v,11.1),.039,metal,6)
            g.box(u,v,10.984,.618,.434,.252,dark)
            g.box(u,v-.062,10.843,.577,.301,.066,rail)
    g.get()

def _field_lines(g,t,white,yellow,lane):
    # Arc centres 84.39 m apart. The running line in lane one is at 36.8 m.
    half=42.195
    z=.0665
    start=-half
    for index in range(9):
        r=36.50+index*1.22
        for s in [-1,1]:
            g.ring(0,s*half,z,r-.025,.05,white,144,0 if s>0 else pi,pi if s>0 else tau)
            if s>0:g.box(r,0,z-.001,.052,2*half,.002,white)
            else:g.box(-r,4.05,z-.001,.052,135.4,.002,white)
    for i in range(8):
        r=36.5+(i+.5)*1.22
        # The outer lanes start progressively farther around the southern turn.
        phi=tau*max(0,i*1.22-.1)/(r-.41)
        cx=-r*cos(phi);cy=-half-r*sin(phi)
        g.box(cx,cy,z+.001,1.214,.063,.002,white,phi)
        for s in [-1,1]:
            for j in range(7):
                yy=52.0-j*9.14
                g.box(s*r+.372,yy,z,.372,.05,.003,lane)
                if j%2==0:g.box(s*r-.399,yy-1.22,z,.339,.041,.003,yellow)
        for dx in [-1,1]:
            for a in [pi*.352,pi*.589,pi*.821]:
                q=a+(.071*i)+((pi if dx<0 else 0))
                v=Vector((cos(q),sin(q),0)); f=Vector((sin(q),-cos(q),0))
                p=v*r+Vector((0,dx*half,z+.0009))
                g.poly([p+v*.21,p+f*.408,p-v*.21],yellow if a<1.35 else lane)
        for yt in [56.994,-39.735]:
            # Lane numbers lie flush on the rubber in genuine 3D.
            o=label(t,str(i+1),(-r,yt,z+.0015),.622,1.387,.0013,white,0,'arialbd.ttf')
            o.rotation_euler=(0,0,pi)
    for yy in [-42.195,57.805,67.805]:
        g.box(-41.38,yy,z,.05+1.22*8,.073,.003,white)
    for i in range(8):
        for j in [0,1]:
            r=36.5+(i+.5)*1.22
            w=.103 if not j else .052
            h=-42.38+j*.14
            for k in range(4):
                g.box(-r-.46+.307*k,h,z+.0004,.136,w,.001,white)

def _pitch(g,white):
    h=52.5;w=34;z=.079
    for sign in (-1,1):
        g.box(sign*w,0,z,.118,h*2,.004,white)
        g.box(0,sign*h,z,w*2,.112,.004,white)
        for x0,d in [(20.16,16.50),(9.16,5.50)]:
            g.box(0,sign*(h-d),z,2*x0,.114,.005,white)
            for s in [-1,1]:
                g.box(s*x0,sign*(h-d/2),z,.114,d,.004,white)
        g.ring(0,sign*(h-11),z,.001,.142,white,20)
        a=math.asin(5.5/9.15)
        g.ring(0,sign*(h-11),z,9.09,.12,white,42,a+(pi if sign>0 else 0),pi-a+(pi if sign>0 else 0))
        for side in [-1,1]:
            ai=atan2(-sign,-side)-pi/4
            g.ring(side*w,sign*h,z,.946,.113,white,16,ai,ai+pi/2)
    g.box(0,0,z,68,.114,.004,white)
    g.ring(0,0,z,9.09,.12,white,96)
    g.ring(0,0,z,.001,.135,white,16)

def _goals(g,frame,net):
    for s in [-1,1]:
        y=s*52.50
        for sign in [-1,1]:
            x=sign*3.72
            g.rod((x,y,.073),(x,y,2.58),.06,frame,12)
            g.rod((x,y,2.505),(x,y+s*1.047,2.473),.031,frame,8)
            g.rod((x,y+s*1.047,2.473),(x,y+s*2.34,.096),.027,frame,8)
            g.rod((x,y+s*2.34,.096),(x,y,.096),.032,frame,8)
            for i in range(1,17):
                t=i/17
                z=.087+t*2.396
                g.rod((x,y,z),(x,y+s*(2.34-1.293*t),z),.0063,net,4)
            for i in range(1,14):
                v=i/14
                g.rod((x,y+s*2.34*v,.096),(x,y+s*1.045*v,2.47),.006,net,4)
        g.rod((-3.78,y,2.579),(3.78,y,2.579),.06,frame,12)
        g.rod((-3.73,y+s*2.34,.096),(3.73,y+s*2.34,.096),.027,frame,8)
        g.rod((-3.73,y+s*1.046,2.476),(3.73,y+s*1.046,2.476),.021,frame,8)
        for k in range(48):
            x=(k-23.5)*.1519
            dr=1-(x/3.72)**2
            first=(x,y,2.527);p=(x,y+s*1.041,2.472-.115*dr)
            q=(x,y+s*(1.693+.104*dr),1.28-.048*dr)
            r=(x,y+s*2.34,.118)
            for a,b in [(first,p),(p,q),(q,r)]:g.rod(a,b,.0062,net,4)
        for j in range(22):
            t=j/17
            if j<18:
                dy=2.34-1.294*t
                z=.114+2.36*t
                sag=.115*t;bulge=.211*min(t,1-t)
            else:
                dy=(j-17)*.219
                z=2.53-.05*dy;sag=.11*dy;bulge=0
            pts=[]
            for k in range(9):
                f=(k-4)/4
                pts.append((3.72*f,y+s*(dy+bulge*(1-f*f)),z-sag*(1-f*f)))
            for p,q in zip(pts,pts[1:]):g.rod(p,q,.0062,net,4)

def _edge_fences(g,west,weld,brick,metal):
    # Freestanding posts and open strand mesh allow shots through the
    # actual fence from either side. Leave the four access points clear.
    def side(a,b,h,pitch=.24):
        a=Vector((*a,0));b=Vector((*b,0))
        d=(b-a).length
        angle=atan2(b.y-a.y,b.x-a.x);c=(a+b)*.5
        g.box(c.x,c.y,.167,d,.235,.327,brick,angle)
        count=math.ceil(d/3.75)
        for i in range(count+1):
            p=a.lerp(b,i/count)
            g.rod((p.x,p.y,.31),(p.x,p.y,h+.079),.048,weld,7)
        for z,rad in [(.372,.033),(h*.52,.025),(h,.046)]:
            g.rod((a.x,a.y,z),(b.x,b.y,z),rad,weld,7)
        # Rectangular steel mesh, simplified pitch to limit sub-pixel aliasing.
        nw=math.ceil(d/pitch);nh=math.ceil((h-.3)/pitch)
        for i in range(1,nw):
            p=a.lerp(b,i/nw)
            g.rod((p.x,p.y,.359),(p.x,p.y,h),.0054,weld,3)
        for j in range(1,nh):
            z=.359+(h-.359)*j/nh
            g.rod((a.x,a.y,z),(b.x,b.y,z),.0054,weld,3)
    for s in [-1,1]:
        side((-55.7,95.89*s),(-39,95.89*s),3.416)
        side((-34,95.89*s),(6,95.89*s),4.267)
        side((11,95.89*s),(55.7,95.89*s),4.267)
        x=55.7*s
        if not west and s==-1:
            for k in [-1,1]:side((x,k*95.89),(x,k*70.81),2.839)
        else:
            side((x,-95.89),(x,-81),3.73)
            side((x,-76),(x,77),3.73)
            side((x,83),(x,95.89),3.73)
    # Modest campus-scale floodlighting along the long sides.
    offwhite=flat('操场 • 球场照明','ddd9bd',.303)
    for sx in [-1,1]:
        for y in [-79.7,-35,35,79.7]:
            if not west and sx<0 and abs(y)<60:continue
            x=53.4*sx
            g.rod((x,y,.07),(x,y,13.32),.156,metal,10,.074)
            g.box(x,y,.336,.529,.529,.661,brick)
            for k in [12.327,13.238]:
                g.box(x,y,k,.108,1.881,.115,metal)
                for j in [-1,1]:
                    g.box(x-.12*sx,y+j*.665,k+.144,.277,.739,.383,weld)
                    g.box(x-.261*sx,y+j*.665,k+.136,.033,.677,.341,offwhite)

def _west_equipment(g,steel,green):
    orange=flat('西操场 • 橙色单双杠','da671f',.415,.3)
    turf=stone('西操场 • 练习区地垫','327653',.778,74,.54,.006)
    for sign in [-1,1]:
        for n in range(6):
            x=sign*(20+n*2.43);y=-91.787
            h=1.857+.203*(n%3)
            for dx in [-1,1]:
                x1=x+dx*1.117
                g.rod((x1,y,.053),(x1,y,h+.054),.068,orange,9)
                g.rod((x1,y,.053),(x1,y,.173),.082,steel,8)
            g.rod((x-1.142,y,h),(x+1.142,y,h),.026,steel,8)
        for n in range(4):
            x=-49+n*2.54
            y=sign*84
            for j in [-1,1]:
                for k in [-1,1]:
                    g.rod((x+j*.313,y+k*.876,.054),(x+j*.313,y+k*.876,1.262),.056,orange,7)
                g.rod((x+j*.313,y-1.401,1.276),(x+j*.313,y+1.401,1.276),.036,steel,8)
    # Net cage at the current southeast corner, adapted from the 2023 plan.
    g.box(48.45,-83.81,.086,11.47,16.30,.06,turf)
    for i in range(5):
        y=-91.99+i*4.076
        for x in (42.73,54.17):
            g.rod((x,y,.095),(x,y,4.264),.055,green,7)
        g.rod((42.73,y,4.26),(54.17,y,4.26),.053,green,7)
    for i in range(50):
        x=42.73+i*11.44/49
        g.rod((x,-92,4.24),(x,-75.65,4.24),.009,green,3)
        g.rod((x,-92,4.24),(x,-92,.114),.009,green,3)
    for i in range(71):
        y=-92+i*16.34/70
        g.rod((42.73,y,4.236),(54.17,y,4.236),.009,green,3)
        for x in [42.73,48.45,54.17]:g.rod((x,y,4.236),(x,y,.11),.009,green,3)
    for i in range(20):
        z=.124+i*.216
        g.rod((42.73,-92,z),(54.17,-92,z),.009,green,3)
        for x in [42.73,48.45,54.17]:g.rod((x,-92,z),(x,-75.65,z),.009,green,3)

class _Wear:
    """Coherent wear in metres. Texture placement is independent of the camera."""
    def __init__(self,m):
        self.m=m; self.nt=m.node_tree
        self.p=self.nt.nodes.get('Principled BSDF')
        self.rows={}
        self.world=self.n('NewGeometry',0).outputs['Position']
        self.local=self.n('TexCoord',0).outputs['Object']
        src=self.p.inputs['Base Color']
        self.col=src.links[0].from_socket if src.is_linked else tuple(m.diffuse_color)
        self.p.location=(1580,280)
        self.nt.nodes.get('Material Output').location=(1900,280)

    def n(self,key,stage,**props):
        i=self.rows.get(stage,0);self.rows[stage]=i+1
        return node(self.nt,'ShaderNode'+key,-2240+stage*233,1250-i*390,**props)

    def math(self,key,a,b=0,j=5):
        q=self.n('Math',j,operation=key)
        seti(self.nt,q,0,a);seti(self.nt,q,1,b)
        return q.outputs[0]

    def vec(self,key,a,b=(0,0,0),j=2):
        q=self.n('VectorMath',j,operation=key)
        seti(self.nt,q,0,a);seti(self.nt,q,1,b)
        return q.outputs['Value' if key=='LENGTH' else 'Vector']

    def noise(self,scale,detail=2.5,v=None,j=3):
        q=self.n('TexNoise',j)
        seti(self.nt,q,'Vector',self.world if v is None else v)
        seti(self.nt,q,'Scale',scale);seti(self.nt,q,'Detail',detail)
        seti(self.nt,q,'Roughness',.645)
        return q.outputs['Fac']

    def remap(self,val,lo,hi,a,b,j=6):
        q=self.n('MapRange',j)
        q.clamp=True
        for i,v in enumerate((val,lo,hi,a,b)):seti(self.nt,q,i,v)
        return q.outputs[0]

    def layer(self,color,weight,j,op='MIX'):
        if isinstance(color,str):color=(*srgb(color),1.)
        q=self.n('MixRGB',j,blend_type=op)
        for i,v in enumerate((weight,self.col,color)):seti(self.nt,q,i,v)
        self.col=q.outputs[0]

    def finish(self,rough,grain=None):
        seti(self.nt,self.p,'Base Color',self.col)
        seti(self.nt,self.p,'Roughness',rough)
        if grain is not None:
            q=self.n('Bump',15)
            seti(self.nt,q,'Strength',.42);seti(self.nt,q,'Distance',.00148)
            seti(self.nt,q,'Height',grain)
            seti(self.nt,self.p,'Normal',q.outputs[0])
        return self.m

    def oval_wear(self):
        # Distance to the 84.39 m straight segment gives the exact running
        # radius everywhere, including the transition into each semicircle.
        folded=self.vec('ABSOLUTE',self.local,j=1)
        ends=self.vec('SUBTRACT',folded,(0,42.195,0),2)
        radius=self.vec('LENGTH',self.vec('MAXIMUM',ends,(0,0,0),3),j=4)
        flutter=self.remap(self.noise(2.13),.22,.78,-.119,.119,5)
        raw=self.math('ADD',radius,flutter,6)
        u=self.remap(raw,36.5,46.26,0.,1.,7)
        q=self.n('ValToRGB',8);seti(self.nt,q,0,u)
        ramp=q.color_ramp
        ramp.interpolation='EASE'
        # The most frequented inner lanes exhibit duller, compressed rubber.
        ramp.elements[0].color=(.06,.06,.06,1)
        ramp.elements[1].color=(.05,.05,.05,1)
        for k,w in enumerate((.97,.86,.67,.48,.36,.32,.3,.45)):
            ramp.elements.new((k+.5)/8).color=(w,w,w,1)
            if k<7:ramp.elements.new((k+1.)/8).color=(.05,.05,.05,1)
        return q.outputs[0]

def court_surface(name,code,lanes=False):
    # EPDM and pigmented acrylic. Broad UV bleaching, weather runoff,
    # shoe abrasion, pockmarks and the embedded crumb use different scales.
    a=_Wear(flat(name,code,.798))
    sun=a.noise(.133,3.45)
    water=a.noise(.62,3.5)
    rubber=a.noise(5.63,2.7)
    grit=a.noise(136.,1.54)
    a.layer((.55,.52,.49,1),a.remap(sun,.28,.73,.51,.025),9,'MULTIPLY')
    a.layer('b79c86',a.remap(water,.49,.74,0.,.154 if lanes else .117),10)
    a.layer((.22,.17,.14,1),a.remap(rubber,.235,.685,.355,0.),11,'MULTIPLY')
    if lanes:
        use=a.oval_wear()
        # Scuffs are longer in the direction of the straight than across it.
        pull=a.vec('MULTIPLY',a.world,(1.,.342,1.))
        shoe=a.noise(4.19,3.13,pull)
        strength=a.math('MULTIPLY',use,a.remap(shoe,.243,.71,.62,.119),9)
        a.layer('572b26',strength,12)
        rough=a.math('SUBTRACT',a.remap(rubber,.23,.75,.762,.911),
                     a.math('MULTIPLY',strength,.209,10),11)
    else:
        rough=a.remap(rubber,.23,.77,.709,.901)
    a.layer((.123,.108,.091,1),a.remap(grit,.19,.72,.471,0.),13,'MULTIPLY')
    a.layer('bca18a',a.remap(grit,.649,.86,0.,.173),14)
    return a.finish(rough,grit)

def field_paint(name,code,under):
    # Aged paint shows a little substrate in high traffic areas. Keep line
    # widths, lettering and all supporting meshes exactly as surveyed.
    a=_Wear(flat(name,code,.756))
    chalk=a.noise(.725,2.71)
    wear=a.noise(9.46,2.32)
    chip=a.noise(43.94,1.6)
    a.layer(under,a.remap(chalk,.235,.633,.289,.018),9)
    a.layer(under,a.remap(wear,.222,.481,.502,0.),10)
    a.layer(under,a.remap(chip,.17,.372,.843,0.),11)
    return a.finish(a.remap(wear,.26,.743,.821,.692),chip)

def field_turf(name,code,full=True):
    # Retain the existing close turf texture. The infill is most exposed
    # below the two goal mouths and at the penalty marks.
    a=_Wear(stone(name,code,.846,58,.36,.0031,'turf.jpg',None,.52,5.71))
    mottling=a.noise(.419,3.3)
    wear=a.noise(2.38,2.15)
    a.layer('947e46',a.remap(mottling,.51,.755,0.,.257),9)
    a.layer((.36,.39,.31,1),a.remap(wear,.247,.614,.328,0.),10,'MULTIPLY')
    if full:
        folded=a.vec('ABSOLUTE',a.local,j=1)
        def zone(y,rx,ry):
            pos=a.vec('SUBTRACT',folded,(0,y,0),2)
            return a.vec('LENGTH',a.vec('MULTIPLY',pos,(1/rx,1/ry,0),3),j=4)
        d=a.math('MINIMUM',zone(50.68,8.615,4.12),zone(41.5,2.05,2.56),5)
        d=a.math('MINIMUM',d,zone(0,3.17,4.12),6)
        d=a.math('ADD',d,a.remap(mottling,.26,.73,-.369,.454),7)
        d=a.math('ADD',d,a.remap(wear,.26,.73,-.218,.27),8)
        a.layer('98754b',a.remap(d,.12,1.12,.613,0.,9),12)
    return a.finish(a.remap(wear,.258,.729,.778,.919))

def track(west=False):
    c=group('体 03 | 西操场' if west else '体 02 | 东操场')
    tag='西田径场' if west else '东田径场'
    court=court_surface(tag+' • 塑胶缓冲区','3b8881' if west else '789783')
    red=court_surface(tag+' • EPDM跑道','ac4b39' if west else 'a14838',True)
    dull=court_surface(tag+' • 弧顶训练区','a04d40' if west else 'a65443')
    grass=field_turf(tag+' • 场地草皮','668c48' if west else '708948')
    second=field_turf(tag+' • 植草纹向','5b8245' if west else '698344')
    white=field_paint(tag+' • 跑道标线','e7e3d7','813f35')
    chalk=field_paint(tag+' • 球场标线','e9e7d9','596839')
    goal=flat(tag+' • 球门烤漆','eae9dd',.596)
    thin=flat(tag+' • 球网','d6d5c5',.725)
    yellow=field_paint(tag+' • 黄色标记','d9ae54','864138')
    lane=field_paint(tag+' • 蓝色标记','6589a1','844239')
    grate=flat(tag+' • 排水箅','595d57',.586,.31)
    weld=flat(tag+' • 墨绿喷塑','1a5647',.452,.244)
    brick=stone(tag+' • 红砖矮墙','894c3d',.57,14,.46,.004)
    steel=flat(tag+' • 镀锌钢','a9b3b7',.315,.635)
    g=Geo(tag+' • 面层与盲沟',c)
    g.box(0,0,-.087,112.2,192.5,.261,court)
    for s in [-1,1]:
        a=0 if s>0 else pi
        g.ring(0,s*42.195,.059,.001,36.463,dull,180,a,a+pi)
        g.ring(0,s*42.195,.061,36.239,10.867,red,180,a,a+pi)
        g.ring(0,s*42.195,.062,36.11,.219,grate,180,a,a+pi)
        g.ring(0,s*42.195,.065,36.32,.075,white,180,a,a+pi)
        g.box(s*41.676,0,.053,10.858,84.39,.016,red)
        g.box(s*36.218,0,.058,.214,84.39,.015,grate)
        g.box(s*36.353,0,.059,.069,84.39,.018,white)
        for j in range(143):
            g.box(s*36.221,(j-71)*.588,.067,.181,.016,.0025,thin)
        for k in range(9):
            yy=s*(42.195+1.26+k*2.57)
            for x in [-1,1]:
                g.box(x*36.366,yy,.072,.136,.073,.058,steel)
    # Tapered sprint extensions on the outside of the west straight.
    for d in [-1,1]:
        y1=42.195*d;y2=(71.769 if d==1 else 65.652)*d
        g.poly([(-47.102,y1,.063),(-47.102,y2,.063),(-35.621,y2,.063),(-35.621,y1,.063)],red)
    for i in range(14):
        g.box(0,(i-6.5)*7.5,.065,69.56,7.5,.018,grass if i%2==0 else second)
    for s in [-1,1]:
        g.box(s*35.461,0,.056,1.383,84.39,.017,grass)
        g.box(0,s*53.05,.064,68.171,1.18,.018,grass)
    # Paired shot sectors at the south curve. The north practice semicircle
    # is uninterrupted. The throwing circles and landing arcs are geometry.
    circle=stone(tag+' • 投掷圈','aaa697',.741,17,.49,.004)
    for k in [-1,1]:
        x=k*23.7;y=-56.49;angle=-pi/2-k*.982
        g.ring(x,y,.068,1.2,19.45,circle if west else grass,34,angle-.304,angle+.304)
        g.ring(x,y,.069,.002,1.061,circle,32)
        g.ring(x,y,.071,1.056,.055,white,32)
        g.ring(x,y,.097,1.085,.117,white,9,angle-.572,angle+.572)
        for a in [angle-.304,angle+.304]:
            g.box(x+10.925*cos(a),y+10.925*sin(a),.071,19.45,.057,.004,white,a)
        for radius in [10,15,20]:
            g.ring(x,y,.071,radius,.041,white,30,angle-.304,angle+.304)
    for k in [-1,1]:
        y=64.81*k
        x=29.4*k
        g.box(x,y,.071,.55,1.728,.043,circle)
        g.box(x,y,.094,.465,1.598,.021,grate)
        for j in range(9):g.box(x,y+(j-4)*.189,.108,.443,.057,.011,steel)
    g.get()
    g=Geo(tag+' • 比赛标线和分道',c)
    _field_lines(g,c,white,yellow,lane)
    _pitch(g,chalk)
    g.get()
    g=Geo(tag+' • 球门、球网、照明与围网',c)
    _goals(g,goal,thin)
    _edge_fences(g,west,weld,brick,steel)
    if west:_west_equipment(g,steel,weld)
    else:
        granite=stone('东田径场 • 旗台花岗石','d8cfc1',.619,26,.42,.003)
        for i in range(3):
            g.box(0,-94.1,.093+i*.109,4.25-.53*i,2.793-.414*i,.118,granite)
        _grandstand(c)
    g.get()
    return c
