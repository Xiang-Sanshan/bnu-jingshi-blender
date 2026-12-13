from base import *
import lawn as west_lawn
MX,MY=-44.4,11.6
FY,HY=29.45,128
def weather_pavement(original):
    """Wear on the through paving only. All distances use world metres."""
    mat=original.copy()
    mat.name='广场 • 通铺花岗石与积尘'
    nt=mat.node_tree
    shader=nt.nodes.get('Principled BSDF')
    base=shader.inputs['Base Color'].links[0].from_socket
    pos=next(n for n in nt.nodes if n.bl_idname=='ShaderNodeNewGeometry').outputs['Position']
    brick=next(n for n in nt.nodes if n.bl_idname=='ShaderNodeTexBrick')
    seti(nt,brick,'Color1',(.643,.649,.655,1.))
    seti(nt,brick,'Color2',(1.055,1.028,.988,1.))
    def calc(op,a,b,x,y,clamp=False):
        m=node(nt,'ShaderNodeMath',x,y,operation=op,use_clamp=clamp)
        seti(nt,m,0,a)
        if b is not None:seti(nt,m,1,b)
        return m.outputs[0]
    def grain(freq,detail,x,y):
        t=node(nt,'ShaderNodeTexNoise',x,y)
        for k,v in [('Vector',pos),('Scale',freq),('Detail',detail),('Roughness',.66)]:
            seti(nt,t,k,v)
        return t.outputs['Fac']
    # A continuous apron of washed soil next to the actual rows of kerbs.
    sep=node(nt,'ShaderNodeSeparateXYZ',-2980,-1240)
    seti(nt,sep,0,pos)
    ax=calc('ABSOLUTE',sep.outputs[0],None,-2780,-950)
    dx=calc('SUBTRACT',ax,30.,-2570,-950)
    dx=calc('ABSOLUTE',dx,None,-2370,-950)
    dx=calc('SUBTRACT',dx,3.2,-2170,-950)
    rows=[]
    for i,cy in enumerate((-32.1,-23.5,*west_lawn.BEDS,79.3)):
        y=-1220-206*i
        d=calc('SUBTRACT',sep.outputs[1],cy,-2780,y)
        rows.append(calc('ABSOLUTE',d,None,-2570,y))
    x=-2370
    while len(rows)>1:
        rows=[calc('MINIMUM',rows[i],rows[i+1],x,-1220-i*206)
              if i+1<len(rows) else rows[i] for i in range(0,len(rows),2)]
        x+=188
    dy=calc('SUBTRACT',rows[0],3.05,-1590,-1220)
    edge=calc('MAXIMUM',dx,dy,-1400,-1220)
    edge=calc('MULTIPLY',edge,2.61,-1210,-1220)
    rain=grain(2.36,3.8,-1420,-1510)
    wash=calc('MULTIPLY',rain,2.13,-1200,-1520)
    soil=calc('SUBTRACT',wash,edge,-1000,-1220,True)
    stone=mix(nt,base,(.618,.553,.459,1.),soil,'MULTIPLY',145,592)
    # Worn stone catches a grazing reflection. Small damp spots interrupt
    # both the roughness and the diffuse tint without replacing the joints.
    marks=grain(5.71,4.2,-1010,-1490)
    stains=calc('SUBTRACT',.389,marks,-800,-1480)
    stains=calc('MULTIPLY',stains,6.4,-605,-1470,True)
    stone=mix(nt,stone,(.54,.484,.416,1.),stains,'MULTIPLY',344,592)
    polish=calc('SUBTRACT',rain,.294,-790,-1190)
    polish=calc('MULTIPLY',polish,2.25,-603,-1190,True)
    rough=calc('MULTIPLY',polish,.307,-420,-1190)
    rough=calc('SUBTRACT',.764,rough,-230,-1190)
    rough=calc('ADD',rough,calc('MULTIPLY',soil,.129,-418,-947),-30,-1190,True)
    shader.location=(585,278)
    nt.nodes.get('Material Output').location=(955,278)
    seti(nt,shader,'Base Color',stone)
    seti(nt,shader,'Roughness',rough)
    return mat

def plaza(lib):
    c=group('03 | 京师广场 • 轴线与地面')
    greenery=group('04 | 园林 • 种植分区')
    main=group('广场松柏 • 近景',greenery); perim=group('林带 • 路树',greenery)
    fl=group('宿根 • 草花',greenery)
    field=stone('芝麻白 • 斧剁面花岗石','c9bca9',.62,82,.36,.009,'stone.jpg',(.92,.47,0,.004),.32,5)
    rose=stone('暖褐 • 路缘带','a88775',.58,44,.32,.008,'stone.jpg',(.48,.48,0,.005),.32,4)
    quartz=stone('大阶 • 石英灰','b4aa9e',.56,62,.36,.006,'stone.jpg',(.92,.68,.5,.0045),.33,5)
    gray=stone('路缘 • 芝麻灰','aea69a',.65,55,.5)
    rim=stone('路缘 • 槽底','675a4d',.71,25,.42)
    tar=stone('沥青 • 细砾','514f4d',.82,80,.52,.005,'gravel.jpg',None,.4,2.8)
    g=Geo('广场 | 通铺与伸缩带',c)
    # The greater campus owns the continuous road surface.
    g.box(0,45,-.08,107.42,185,.16,weather_pavement(field))
    g.box(0,108,-.043,108.5,42,.09,quartz)
    g.box(0,45,-.042,112.7,6.0,.09,quartz)
    for sg in [-1,1]:
        g.box(sg*53.60,45,-.072,.34,185,.16,gray)
        for x in [24.18,35.55]:
            g.box(x*sg,21,.0006,.32,124,.003,rose)
        g.box(0,45+sg*3.12,.001,111,.24,.005,rose)
        g.box(sg*22.5,-33,.001,16,.22,.009,rose)
        for y in [-17.95,18.93,39.46,85.46]:
            g.box(sg*18.37,y,.0005,36.7,.15,.004,rose)
    g.get()
    g=Geo('同心圆 • 拼色地雕',c)
    wine=stone('紫红石英 • 镶嵌','854d44',.48,72,.34)
    black=stone('墨绿石 • 镶嵌','3d413b',.43,60,.42)
    straw=stone('金花米黄 • 镶嵌','dbb578',.54,60,.48)
    nickel=flat('地灯 • 铸铝边','a8a49b',.32,.79)
    g.rod((0,0,0),(0,0,.004),11.55,quartz,160)
    for r,w,m in [(.05,.8,wine),(.86,.085,straw),(1,.25,black),(1.31,1.88,rose),(3.2,.24,wine),(3.46,.06,black),(4.82,.11,wine),(5,.35,black),(5.47,.085,black),(7.73,.38,black),(8.2,.09,wine),(10.18,.09,rose),(11.05,.13,rose)]:
        g.ring(0,0,.007,r,w,m,160)
    xy=lambda r,t,z:(r*cos(t),r*sin(t),z)
    for j in range(24):
        a=j*pi/12
        g.poly([xy(r,a+b,.009) for r,b in [(1.3,0),(2.25,-.105),(3.1,0),(2.25,.105)]],wine if j%2 else straw)
        g.poly([xy(r,a+b,.009) for r,b in [(5.64,0),(6.18,-.038),(7.45,0),(6.18,.038)]],rose)
        g.ring(0,0,.009,3.62,1.1,rose if j%2 else field,8,a+.009,a+.247)
        for r in ([5.19,7.9,10.24] if j%2==0 else [7.9]):
            x,y,z=xy(r,a,.01)
            g.rod((x,y,z),(x,y,.021),.122,nickel,16)
            g.rod((x,y,.021),(x,y,.023),.09,black,12)
    g.get()
    turf=stone('草地 • 斑驳草茬','7da949',.77,94,.77,.022,'turf.jpg',None,.69,3.35)
    soil=stone('土壤 • 暗褐','594638',.82,14,.71,.023,'gravel.jpg')
    greens=[flat('植被 | 剪草 '+str(i),n,.8) for i,n in enumerate(('626f2d','788f3b','99a746','556725','869435'))]
    g=Geo('绿地 • 地被与植床',c);bed=Geo('分段路缘石 • 石缝',c)
    def lawn(pts,curb=True,m=turf,z=.042):
        if sum((q[0]-p[0])*(p[1]+q[1]) for p,q in zip(pts,pts[1:]+pts[:1]))>0:pts=pts[::-1]
        if m is not None:g.poly([(x,y,z) for x,y in pts],m)
        if not curb:return
        for (x,y),(w,v) in zip(pts,pts[1:]+pts[:1]):
            l=math.hypot(w-x,v-y);a=atan2(v-y,w-x)
            if l<.012:continue
            count=max(1,round(l/1.05))
            bed.box((x+w)/2,(y+v)/2,.012,l,.136,.073,rim,a)
            for j in range(count):
                f=(j+.5)/count
                bed.box(x+(w-x)*f,y+(v-y)*f,.014,l/count-.006,.14,.104,gray,a)
    def rect(x,y,w,h,m=turf):
        lawn([(x+i*w/2,y+j*h/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],m=m)
    rect(0,64.78,43.6,31.6)
    for s in (-1,1):
        for y in (-32.1,-23.5,*west_lawn.BEDS,79.3):
            rect(s*30,y,6.4,6.1,None if s<0 and y in west_lawn.BEDS else turf)
        rect(s*13.08,29.45,17.46,14.60)
        for d in (-1,1):
            rect_y=18.2 if d==1 else 16.75
            ang=math.asin(2.83/12.4)
            lawn([(s*2.83,d*rect_y),(s*21.88,d*rect_y),(s*21.88,d*2.83)]+[(s*12.4*cos(ang+(pi/2-2*ang)*i/29),d*12.4*sin(ang+(pi/2-2*ang)*i/29)) for i in range(30)])
        l=[(s*2.83,-21.1),(s*21.88,-21.1),(s*21.88,-35.28)]
        l+=[(s*x,-49+sqrt(26**2-x*x)) for x in (21.8-.59*i for i in range(33))]
        lawn(l)
        for v1,v2 in ((-35.1,3.5 if s<0 else 33.5),(20.,33.5) if s<0 else (34.,34.),(49.,84.)):
            if v1==v2:continue
            ar=[(s*52.5,v1),(s*52.5,v2)]
            ar+=[(s*(42.0-2.*cos(j*.47)+2.35*cos(j*.29)),v2-j*(v2-v1)/45) for j in range(46)]
            lawn(ar)
        rect(s*34,-41,36,2.2,soil)
    lawn([(-10.9,-35.55),(10.9,-35.55)]+[(x,-45.52+sqrt(15.15**2-x*x)) for x in [11-.55*i for i in range(41)]],m=soil)
    # small retaining walls on the curved southern approach
    for j in range(42):
        a=(j-20.5)*.042
        bed.box(23*sin(a),-49+23*cos(a),.185,.956,.34,.37,quartz,-a)
        bed.box(23*sin(a),-49+23*cos(a),.39,.96,.43,.055,gray,-a)
    for x in (-122,121):
        for y in (35,101,175):
            lawn([(x-55,y-8),(x+55,y-8),(x+55,y+9),(x-55,y+9)],False,turf,-.071)
    rect(MX,MY+9.45,8.2,3.45,soil)
    rect(MX,MY-9.0,7.5,2.5,soil)
    g.get();bed.get(.005,1)
    west_lawn.create(fl,turf,greens)
    def plant(k,x,y,h=None,ang=None,cl=main,z=.041):
        if k not in lib['ASSETS']:return
        w=(h or lib['SIZES'][k][0])/lib['SIZES'][k][0]
        obj=place(cl,k,lib['ASSETS'][k],x,y,z,(w*U(.89,1.1),w*U(.9,1.12),w),U(0,tau) if ang==None else ang)
        if k.startswith('cypress'):
            obj.scale.x*=.73;obj.scale.y*=.73
        if k=='sunflower':obj.rotation_euler.z=U(.48,1.94)
        return obj
    for s in (-1,1):
        for x,y,h,k in [(30.5,-31,10.6,'cypress'),(29,-23.,11.6,'cedar'),(20.2,-14.1,12.35,'cedar_near'),(16.8,-9.2,8.1,'pine'),(12.,-12.,7.35,'pine_near'),(29.5,6.6,10.1,'cypress'),(29.8,15.5,8.1,'pine_near'),(20,12.5,12.6,'cedar'),(17.9,5.8,7.35,'pine')]:
            if s<0 and x>29 and 5<y<19:
                y=5.35 if y<9 else 18.16
                x=30.05
            if k=='cedar' and x==20 and s>0 and 'cedar_fine' in lib['ASSETS']:k='cedar_fine'
            west_needle=s<0 and x==20 and y==12.5
            if west_needle:k='cedar_near'
            sapling=plant(k,s*x+U(-1,1),y+U(-.9,.9),h*U(.89,1.09))
            if west_needle:
                sapling.rotation_euler.z+=1.412
                sapling.scale.x*=.917
                sapling.scale.y*=1.12
        for i in range(14):
            y=-32.5+i*8.82
            if s<0 and -14<y<22:continue
            if 36<y<49:continue
            x=s*U(45,49.5)
            plant(rng.choice(['maple','broad','maple']),x,y,U(6,10))
            if i%2==0:plant('pine',x+s*3,y+1.7,U(6,9))
        for row,y in enumerate((21.3,35.6,51.6,62.2,72.5,80)):
            for side,x in enumerate((27.9,32.4)):
                species=rng.choice(('flower','shrub','salvia'))
                plant_obj=plant(species,s*x,y+.18,U(.69,1.2),cl=fl,z=.048)
                if s<0 and plant_obj:west_lawn.shape(plant_obj,row,side,species)
        for i in range(20):
            plant('shrub',s*(18+i*1.7),-40.8,U(.8,1.28),cl=fl)
        for i in range(16):
            plant('cosmos',s*(1+i*.56),-34.2+U(-.6,.5),U(.53,.82),cl=fl)
    for x,y,h,k in [(-66,4,11,'pine'),(-65,-2.3,10,'pine'),(-65.6,22.1,11.4,'broad'),(-68,30,13.8,'cedar'),(-65,28.5,10.1,'pine'),(-67,54,9.1,'broad'),(-49,73,11.,'cedar'),(47,61,9.6,'broad')]:
        plant(k,x,y,h,cl=perim,z=-.069 if x<-55 else .04)
    for i in range(8):
        y=-35.24+.57*i
        length=math.sqrt(max(0,15.15**2-(y+45.52)**2))
        for j in range(int(length*4.34)):
            x=j*.455-length+.24
            plant('flower' if (j+i)%4 else 'shrub',x+U(-.13,.13),y+U(-.12,.12),U(.45,.69),cl=fl)
    for x in (-20.6,20.6):
        for y in (48.1,81.4):plant('flower',x,y,.69,cl=fl,z=.015)
    # Grass blades kept in shared patches. No quads facing the camera.
    mat=bpy.data.collections.new('Bent grass | 2 m')
    gr=Geo('Mown grass | tuft',mat)
    for i in range(580):
        x=U(-.98,.98);y=U(-.98,.98)
        for j in range(3):
            a=U(0,tau);h=U(.028,.092);w=U(.004,.011)
            d=h*U(.15,1.05);r=cos(a);v=sin(a)
            gr.poly([(x-w*v,y+w*r,0),(x+w*v,y-w*r,0),(x+d*r,y+d*v,h)],rng.choice(greens))
    gr.get()
    for x,y,n,m in [(0,65,21,15),(-13,29.5,8,7),(13,29.5,8,7)]+[(s*30,v,3,3) for v in (7,16,25,33) for s in (-1,1)]:
        for i in range(n):
            for j in range(m):
                place(fl,'Bent grass',mat,x+2*i-n+1,y+2*j-m+1,.04,(1,1,U(.62,1.25)),rng.randrange(4)*pi/2)
    for s in (-1,1):
        for d in (-1,1):
            for i in range(9):
                for j in range(6):
                    x=4+2*i;y=4+2*j
                    if x*x+y*y>189: place(fl,'Bent grass',mat,x*s,y*d,.04,(1,1,U(.62,1.25)),rng.randrange(4)*pi/2)
    # Sun-bleached fallen leaves and seed pods on the walks.
    leaf=Geo('散落的叶片',greenery)
    colors=[flat('残叶 '+str(j),k,.77) for j,k in enumerate(['927241','c39c57','5c582f','9d803e'])]
    for i in range(3250):
        a=U(0,tau);x=U(-54,54);y=U(-38,90)
        if abs(x)<22 and y>22 and rng.random()<.85:continue
        if abs(x-MX)<6 and abs(y-MY)<7:continue
        size=U(.027,.078)
        leaf.poly([(x+size*(p*cos(a)-q*sin(a)),y+size*(p*sin(a)+q*cos(a)),.006+z*size) for p,q,z in [(-1,0,0),(-.35,-.26,.21),(.5,-.32,0),(1,0,.18),(.3,.31,.1),(-.38,.25,.12)]],rng.choice(colors))
    leaf.get()
