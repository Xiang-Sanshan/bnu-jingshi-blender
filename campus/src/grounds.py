"""Continuous terrain, streets, squares, vegetation, furnishings and context beyond campus."""
from base import *
from districts import SHAPES,RESERVED,ROADS,blocked,street,out
from fabric import materials
R=random.Random(1036);rn=R.uniform
def roads():
    c=group('17 | 路网 • 校内与街道')
    tar=stone('旧路 • 青灰细砾','504e4c',.839,67,.64,.006,'gravel.jpg',None,.52,3.5)
    earth=stone('城区 • 街道铺地','8d8a7b',.86,.067,.79,.003,'gravel.jpg',None,.53,5)
    slab=stone('人行 • 烧面地砖','afa49a',.695,11,.54,.008,'stone.jpg',(.59,.395,.5,.006),.42,3.2)
    soil=stone('裸土 • 枯叶','74664e',.87,1.3,.72,.006,'gravel.jpg',None,.65,1.5)
    green=stone('草坪 • 春绿','819440',.794,8.9,.71,.0045,'turf.jpg',None,.8,3.17)
    yellow=flat('磨损黄线','d8b876',.73)
    white=flat('热熔旧标线','cec9b8',.74)
    edge=stone('路缘石 • 浅灰','a8a49a',.69,18,.42,.003)
    iron=flat('铸铁 • 路口','59554a',.42,.62)
    g=Geo('城区地表 | 连续街底',c)
    g.box(-250,260,-1.63,5450,5420,2.93,earth)
    g.box(-268,224,-.76,1050,1240,1.34,tar)
    g.box(-302,225,-.088,940,1234,.006,earth)
    # surface datum -0.09 m on roads to 0 on squares
    for x,y,w,d in [(-299,225,812,556),(-305,660,808,316),(136,223,70,551),(-488,-144,380,92),(-517,-214,325,55)]:
        g.box(x,y,-.065,w,d,.074,slab)
    # The lowered surface and the east and west gate forecourts meet the old sidewalks.
    g.box(0,-54.35,-.067,108.3,15.85,.143,slab)
    g.get()
    import highroads
    highroads.create(c,tar,slab,edge,yellow,white,iron)
    g=Geo('花岛、种植地块与入口平台',c)
    # Paved and planted islands with room for threshold paths and window wells.
    patches=[(-275,12,68,19),(-544,139,44,49),(-630,131,14,76),(-415,24,60,18),
        (-654,267,51,10),(-654,339,42,17),(-654,405,43,15),(-659,370,23,7),
        (-294,242,11,30),(-273,266,16,79),(-206,273,14,83),(-256,258,11,53),
        (-93,286,29,15),(-150,223,56,15),(105,125,45,55),(94,170,35,8),
        (30,440,15,31),(-88,401,22,7),(-45,411,16,28),(-129,440,78,16),
        (-283,582,32,46),(-234,562,49,18),(-151,589,46,18),(-165,571,28,17),
        (-99,735,33,6),(-330,725,28,7),(-435,738,56,13),(-485,671,45,10),
        (-556,554,86,11),(-434,549,93,12),(-542,639,45,14),(-240,696,21,21)]
    for y in (674,708,742,776):
        for x in (-138,-48,46):patches.append((x,y,64,10))
    for sx,sy in [(-274,706),(-250,741),(-227,764),(-448,33),(-564,41)]:patches.append((sx,sy,15,5))
    for x,y,w,d in patches:
        if blocked(x,y) or street(x,y):continue
        for _ in range(4):
            if not any(blocked(x+sx*w*.49,y+sy*d*.49,.51) or street(x+sx*w*.49,y+sy*d*.49,.5) for sx in (-1,0,1) for sy in (-1,0,1)):break
            w*=.82;d*=.84
        else:continue
        g.box(x,y,-.033,w,d,.098,green)
        for s in [-1,1]:
            g.box(x+s*w*.5,y,.058,.18,d+.17,.15,edge)
            g.box(x,y+s*d*.5,.058,w,.18,.15,edge)
    for x,y in [(-238,213),(-241,307),(-381,187),(-416,187),(-272,187),(-278,79)]:
        g.box(x,y,-.031,21,8,.068,slab)
    g.get()
    return c,soil,iron,edge,white

def vegetation(lib,stuff):
    c,soil,iron,edge,white=stuff
    trees=group('18 | 林荫道、老树与城市冠层')
    front=group('大院 • 近景阔叶',trees)
    near=group('中景 | 行道树与组植',trees)
    far=group('远景 | 林冠',trees)
    AS=lib['ASSETS'];size=lib['SIZES']
    lib['broadleaf']('court_maple',1,True)
    g=Geo('连续树箅 • 浅土与井盖',c)
    occupied={}
    def plant(k,x,y,h,grade=-.033,cl=near,well=False):
        if k not in AS:raise ValueError(k)
        obj=place(cl,k,AS[k],x,y,grade,(1.,1.,1.),rn(-pi,pi))
        s=h/size[k][0]
        obj.scale=(s*rn(.82,1.19),s*rn(.88,1.17),s)
        occupied.setdefault((int(x//5),int(y//5)),[]).append((x,y))
        if well:
            g.box(x,y,-.011,1.62,1.62,.047,soil)
            for sign in (-1,1):
                g.box(x+sign*.84,y,.026,.1,1.78,.142,edge)
                g.box(x,y+sign*.84,.026,1.62,.1,.142,edge)
        return obj
    def clear(x,y,d=4.4):
        u=int(x//5);v=int(y//5)
        return all((x-a)**2+(y-b)**2>d**2 for i in (-1,0,1) for j in (-1,0,1) for a,b in occupied.get((u+i,v+j),[]))
    for sign in (-1,1):
        for j,x in enumerate((17.5,28.5,38)):plant(['broad','maple','broad'][j],x*sign,228.2,rn(10.7,14.2),.014,front)
        for v in (11.8,18.9,25.3,32,39,44,52,59,68,82,93,101,118,133,149,162,187,199,215,237,249,261,275,289,302,316,329,342):
            if sign==-1 and v<33 or sign==1 and v<45:continue
            if v in (44,52):continue
            k=R.choice(('broad','maple','broad','broad_far'))
            plant(k,sign*rn(64.82,65.78),v+rn(-1,1),rn(9.3,14.8),-.03,near,True)
        # Fine crests frame the bronze while swaying in the same gust as the flag.
        for j,y in enumerate((1.2,18.7,31.8,55.4,68.5)):
            if sign==-1 and y==18.7:continue
            plant(lib['west_canopy']() if sign<0 and j==0 else ('broad' if j!=2 else 'broad_near'),sign*rn(50.,52.),y,rn(12,15),.034,front)
        for j in range(3):
            plant('broad_near' if j==0 else 'broad',-240+sign*(15.4+j*.97),220.7+5.39*j,rn(8.9,13.2),0.,front,True)
            # The left entry tree, growing from the edge of the stair,
            # is visible in the opposite panes of the deep vestibule.
            px=-240+sign*(10.4+j*1.61)
            py=219+rn(-.8,.8)
            crown=rn(3.4,6.)
            if sign<0 and j==0:
                plant('broad_near',-248.99,218.65,9.52,.031,front,True)
            else:plant('maple',px,py,crown,.006,front)
            plant('shrub',-240+sign*(10.65+j*1.27),220.42,rn(.81,1.34),0.,front)
        for t in (-1,1):
            for x,y,n in [(8.47,7.19,'pine'),(15.2,15,'broad'),(26.2,8.55,'broad'),(26,17.5,'cedar'),(10.4,16.85,'cypress'),(22.5,3.49,'maple')]:
                # Older broadleaf shade trees overhang the walk. Pines sit behind the near crowns.
                xx=x; yy=y
                if n=='pine':
                    n='broad_near' if sign>0 else 'maple'
                    xx=x+1.56*sign*t; yy=y-.94*sign
                if n=='maple' and x==8.47 and t>0:n='court_maple'
                if n=='cypress':
                    n='pine' if sign<0 else 'maple'
                    xx=x+3.4
                plant(n,-278+xx*sign,135+yy*t,rn(7.46,15.7),.08,front)
            for i in range(18):plant('hedge',-278+sign*(3.51+1.39*i),135+2.15*t,rn(.53,.88),.08,near)
            # Staggered beds of Chinese box and groundcover at different stages of pruning.
            # Preserve the avenue's RNG sequence when varying this patch.
            pr=random.Random(65181+7*sign+t)
            ux=pr.uniform
            for i in range(9):
                x=-278+sign*(3.62+rn(-.48,.83))
                y=135+t*(4.45+i*1.68+ux(-.6,.53))
                a=plant('shrub',x,y,rn(.5,1.44),.076,near)
                a.scale.x*=ux(.85,1.65)
                a.scale.z*=ux(.67,1.17)
                a.rotation_euler.x=ux(-.14,.19)
                for j in range(pr.randint(3,7)):
                    k='shrub'
                    r=ux(0,tau); radius=ux(.286,1.045)
                    xx=x+sign*radius*cos(r)
                    if abs(xx+278)<2.53:continue
                    s=ux(.191,.645)
                    place(near,'林下 • 小叶黄杨',AS[k],xx,y+radius*sin(r),.065,(s*ux(.96,1.58),s*ux(.95,1.33),s*ux(.46,.91)),r)
            for i in range(62):
                k=pr.choice(['shrub','shrub','hedge'])
                xx=ux(4.18,18.5);yy=ux(3.55,19.9)
                if xx<8 and i%2:continue
                s=ux(.22,.661)
                place(near,'地被 • 黄杨',AS[k],-278+sign*xx,135+t*yy,.073,(s*ux(1.,2.4),s*ux(1.,1.65),s*ux(.32,.92)),ux(-pi,pi))
            for j in range(3 if sign==1 else 0):
                plant('pine',-292+rn(42,49),375+t*(30+4*j),rn(6.,10.75),.022,near)
        for i in range(11):plant('broad_far',-416+sign*55.7,135+6.46*(i-5),rn(7,11),-.024,near,True)
        for i in range(7):plant('maple',-416+sign*(12.2+6.7*i),95,rn(7,10.2),-.024,near,True)
        for h in ((-42,-31) if sign<0 else (9,17,27,37,47)):plant('maple',-416+h,174,rn(6.,11.),-.01,near,True)
    for sign in (-1,1):
        for n in range(3):
            for k in range(9):
                plant('flower',sign*(28+n*1.66),74+k*.692,rn(.34,.61),.042,near)
    # Lower canopy on the east side of the quadrangle. The younger trees
    # stand between the mature crowns. Keep their stream local to this bed.
    for k,x,y,h,yaw in [('broad_near',-273.66,140.637,5.364,1.82),
                        ('maple',-270.845,150.132,4.712,.488),
                        ('broad',-267.801,128.03,6.206,-1.11)]:
        f=h/size[k][0]
        place(front,k,AS[k],x,y,.08,(1.093*f,.92*f,f),yaw)
    # Water tanks called out in the aerial illustration on the roof of Teaching Building Seven.
    tank=flat('冷却塔 | 蓝色玻璃钢','5387a3',.33,.21)
    for i in range(4):
        x=-126+i*11.97
        g.rod((x,252,15),(x,252,17.14),1.81,tank,20,1.49)
        g.rod((x,252,17.14),(x,252,17.53),1.41,iron,18,1.07)
    # Street lights, twin tapered arms, and continuous lines of street trees.
    lamp=Geo('沿路 | 弯管路灯',c)
    for i,(n,x,y,w,d) in enumerate(ROADS):
        a=0 if w>=d else pi/2
        l=max(w,d);b=min(w,d)*.5
        tr=Matrix.Translation((x,y,0))@Matrix.Rotation(a,4,'Z')
        for s in [-1,1]:
            for j in range(round(l/7.5)):
                if n in ('双场之间','体育场北侧','主楼与图书馆之间','教七南路','教工食堂东侧','大厦南侧车道','木铎路','金声路','大厦东侧车道','教八楼南侧','南二门外'):continue
                t=(j+.5)*7.5-l*.5
                pt=tr@Vector((t+rn(-.7,.7),s*(b+rn(1.1,1.8)),0))
                u,v,_=pt
                if i>=3 and out(u,v):continue
                if -352<u<-318 and -101<v<-52 or -219<u<-185 and 197<v<226:continue
                if -230<u<-189 and 216<v<315:continue
                if abs(u+192)<10.5 and 187<v<251:continue
                if i>=3 and min(w,d)<4.02:continue
                if (abs(u)<69 and -53<v<348) or (-504<u<-362 and 170<v<207 and abs(u+433)<15):continue
                if -251<u<-228 and 198<v<228:continue
                if blocked(u,v,2.2) or street(u,v,.65) or not clear(u,v,4.15):continue
                kind='broad_far' if R.random()<.74 else 'maple_far'
                plant(kind,u,v,rn(7.9,14.3),-.032 if i>2 else -.088,near,True)
                if j%4==0:
                    lamp.tf=tr@Matrix.Translation((t+1.63,s*(b+.33),0))
                    lamp.rod((0,0,0),(0,0,7.65),.105,iron,7,.045)
                    lamp.rod((0,0,7.62),(0,-1.26*s,8.14),.04,iron,6)
                    lamp.box(0,-1.42*s,8.13,.274,.68,.142,iron)
                    lamp.box(0,-1.42*s,8.056,.261,.632,.047,white)
    for j in range(8010):
        x=rn(-703,163);y=rn(-40,813)
        if out(x,y) or blocked(x,y,3.61) or street(x,y,2.2) or not clear(x,y,4.6):continue
        if -352<x<-318 and -101<y<-52 or -255<x<-183 and 198<y<322 or abs(x)<67 and y<353 or -259<x<-222 and y<230 and y>200:continue
        if x<-359 and 173<y<204 and abs(x+433)<13:continue
        if x>-27 and y<366 and y>342:continue
        k=R.choice(['broad_far','cedar_far','maple_far','broad_far','broad_far','pine_far'])
        plant(k,x,y,rn(5.7,15.82),-.029,far)
        if R.random()<.166:
            for i in range(3):plant('shrub',x+rn(-1.51,1.51),y+rn(-1.51,1.51),rn(.61,1.99),-.016,near)
    for j in range(77):
        x=rn(-681,-320);y=rn(-225,-100)
        if not blocked(x,y,3.1) and not out(x,y) and not street(x,y,.91):plant('broad_far',x,y,rn(7,15),-.045,far)
    # Xueyuan South Road, a sheltered slower lane behind each planted splitter.
    for side in (-1,1):
        for x0,x1 in [(-706,-421),(-404,-366),(-358,-202),(-183,121),(145,151)]:
            y=-76+side*8.48
            g.box((x0+x1)*.5,y,.025,x1-x0,1.84,.143,soil)
            for s in (-1,1):g.box((x0+x1)*.5,y+s*.939,.069,x1-x0,.167,.165,edge)
            for x in range(x0+3,x1-1,7):
                if -356<x<-316:continue
                plant(R.choice(['broad','broad_far','maple_far']),x+rn(-.31,.31),y+.05,rn(8.3,14.),.088,near)
    for side in (1,-1):
        for i in range(49):
            x=-192+side*5.91;y=51+i*7.06
            if 188<y<232 or 230<y<241 or 345<y<364 or (side<0 and 211<y<313):continue
            if clear(x,y,3.1) and not street(x,y,.87):plant('broad' if i%3 else 'maple',x,y,rn(9.2,14.3),.014,near,True)
    for i in range(13):
        y=218+7.18*i
        plant('broad' if i%3 else 'broad_near',-214.4,y,rn(9.6,14.8),.014,near,True)
        for j in range(5):plant(R.choice(['shrub','flower','salvia']),-211.69+rn(-.58,.58),y+j*1.27,rn(.42,.78),.011,near)
    # Additional clumps around the perimeter of the taller teaching blocks. Avoid
    # the front entrance, the sculpture court, playing fields and travel lanes.
    for area in [(-183,-71,95,166),(-183,-71,196,314),(72,164,96,164),(72,160,201,345),
                 (-346,-203,294,406),(-345,-204,469,513),(-673,-619,255,465),
                 (-675,-413,47,69),(-412,-205,46,72),(-172,-73,-39,39)]:
        xa,xb,ya,yb=area
        for j in range(410):
            x=rn(xa,xb);y=rn(ya,yb)
            if blocked(x,y,2.85) or street(x,y,1.45) or out(x,y) or not clear(x,y,3.98):continue
            if x<-186 and x>-241 and y<309:continue
            k=R.choice(['broad_far','broad_far','maple_far','broad_far','pine_far','maple_far'])
            plant(k,x,y,rn(8.52,15.59),-.03,far)
    lamp.get();g.get()
    print('PLANTING',sum(len(i.objects) for i in (front,near,far)),flush=True)
