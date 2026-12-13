"""Surface meshes, joints, drains and street furniture. The walkable edges come from the union
of all streets. No kerb continues through the middle of a junction."""
from base import *
from avenues import STREETS
import json
rnd=random.Random(642);rr=rnd.uniform

def traffic_skin(material,weight=1.,paint=False):
    # Metre-scale roller bands, sparse coarse aggregate and binder. All
    # variation remains located on the road as the camera moves.
    nt=material.node_tree
    p=nt.nodes.get('Principled BSDF')
    xy=node(nt,'ShaderNodeNewGeometry',-1740,-1070).outputs['Position']
    col=p.inputs['Base Color']
    colour=col.links[0].from_socket if col.links else tuple(col.default_value)
    def fbm(freq,y,detail,rough):
        n=node(nt,'ShaderNodeTexNoise',-1470,y)
        for k,a in [('Vector',xy),('Scale',freq),('Detail',detail),('Roughness',rough)]:
            seti(nt,n,k,a)
        return n.outputs[0]
    def ramp(f,values,x,y):
        q=node(nt,'ShaderNodeValToRGB',x,y);t=q.color_ramp
        t.interpolation='EASE'
        for i,(a,b) in enumerate(values):
            e=t.elements[i] if i<2 else t.elements.new(a)
            e.position=a;e.color=(b,b*.994,b*.985,1.)
        seti(nt,q,0,f)
        return q.outputs[0]
    broad=fbm(.295,-1030,5.8,.728)
    grit=fbm(62,-1460,3.5,.613)
    state=fbm(4.69,-1900,4.1,.629)
    if not paint:
        block=ramp(broad,[(.311,.43),(.692,1.64),(.468,.89),(.512,1.12)],-975,-1030)
        colour=mix(nt,colour,block,.841*weight,'MULTIPLY',-519,-1030)
        speck=ramp(grit,[(.266,.113),(.738,2.6),(.50,.96)],-962,-1490)
        colour=mix(nt,colour,speck,.68*weight,'MULTIPLY',-180,-973)
        binder=ramp(state,[(.297,.46),(.64,1.25),(.475,.96)],-955,-1850)
        colour=mix(nt,colour,binder,.692*weight,'MULTIPLY',91,-632)
        seti(nt,p,'Roughness',ramp(broad,[(.326,.564),(.679,.91)],-679,-1980))
    else:
        # Small holes in the road paint expose the aggregate below.
        scratch=mix(nt,state,grit,.48,'MIX',-979,-1878)
        damage=ramp(scratch,[(.369,.04),(.497,1.),(.449,.784)],-646,-1650)
        colour=mix(nt,colour,damage,.952,'MULTIPLY',-260,-727)
    seti(nt,p,'Base Color',colour)

def repairs(c):
    rr=random.Random(87482)
    u=rr.uniform
    g=Geo('路面 | 沥青修补与接缝',c)
    join=stone('道路 | 灌缝胶','343332',.531,18,.51,.003)
    dusty=stone('道路 | 裂缝积灰','6a6660',.736,11,.45,.0026)
    slate=stone('道路 | 补口','444444',.84,15,.5,.0043,'gravel.jpg',None,.52,1.27)
    traffic_skin(slate)
    def seam(x,y,angle,length,r,mt):
        pos=Vector((x,y,-.01456))
        direction=angle
        s=0.
        while s<length:
            d=min(length-s,u(.079,.376));s+=d
            direction=.623*direction+.377*angle+u(-.287,.287)
            q=pos+Vector((d*cos(direction),d*sin(direction),0))
            side=Vector((-sin(direction),cos(direction),0))
            a=side*r*u(.457,1.08);b=side*r*u(.456,1.24)
            g.poly([pos-a,q-b,q+b,pos+a],mt)
            if d>.21 and r>.008 and rr.random()<.126:
                seam(q.x,q.y,direction+rr.choice([-1,1])*u(.4,1.),u(.12,.76),r*.386,join)
            pos=q
    for name,x,y,w,d,kind,sw,line in STREETS:
        if kind not in ['tar','city','new']:continue
        l,b=max(w,d),min(w,d)
        g.tf=Matrix.Translation((x,y,0))@Matrix.Rotation(0 if w>d else pi/2,4,'Z')
        for i in range(int(l/(54. if kind=='new' else 12.2))):
            t=u(-l*.5+3,l*.5-3);across=u(-.275*b,.275*b)
            if abs(across)<.3:across=.5
            seam(t,across,u(-.271,.275),u(.5,3.21),u(.004,.017),join if rr.random()<.717 else dusty)
        if kind=='new':continue
        for i in range(int(l/71.)):
            r0=u(-l*.5+7,l*.5-7); b0=u(.37,b*.24)
            width=u(.487,1.03)
            if b0+width>b*.5-.22:continue
            ln=u(.824,4.48); side=rr.choice([-1,1])
            v0=b0*side;v1=(b0+width)*side
            g.box(r0,(v0+v1)*.5,-.0163,ln,width,.0022,slate,u(-.036,.036))
            seam(r0-.5*ln,v0,.0,ln,.008,join)
    g.get()

def create(c,tar,slab,edge,yellow,white,iron):
    c=group('道路 | 航测图与实景对照修订',c)
    data=json.loads((ROOT/'src'/'roadmesh.json').read_text(encoding='utf8'))
    m={'tar':tar,'city':stone('机动车道 | 热拌沥青','595957',.812,194,.62,.0027,'gravel.jpg',None,.42,1.49),
       'new':stone('新铺沥青 | 学五、乐育','353737',.811,136,.66,.0026,'gravel.jpg',None,.43,.94),
       'granite':slab,'parking':stone('植草车位 | 灰砖','989280',.87,53,.62,.004,'stone.jpg',(.212,.102,0,.0041),.59,1.6),
       'brick':stone('渗水砖 | 学三、学四','a99281',.78,53,.59,.0023,'stone.jpg',(.202,.103,.5,.0042),.45,1.55),
       'side':stone('透水砖 | 淡砖红','b59d8e',.78,43,.48,.0036,'stone.jpg',(.215,.105,.5,.0041),.42,1.37),
       'foot':stone('旧院 | 抄手游径','baad97',.72,32,.43,.004,'stone.jpg',(.504,.25,.5,.006),.47,1.53),
       'red':stone('校医院 | 水磨砖','9e7363',.78,46,.63,.005,'stone.jpg',(.507,.501,.0,.007),.38,2.3)}
    for k,value in [('city',.89),('tar',1.),('new',.65)]:traffic_skin(m[k],value)
    repairs(c)
    g=Geo('人行与机动车道 | 转角及衔接',c)
    for typ,faces in data['surfaces'].items():
        level=.035 if typ=='side' else (.009 if typ in ('foot','brick','granite','red') else -.016)
        for tri in faces:g.poly([(x,y,level) for x,y in tri],m[typ])
    g.get()
    paint=stone('路缘 | 磨损橙漆','e79b39',.68,28,.54,.003,'stone.jpg',None,.19,1.1)
    drain=flat('雨水篦 • 槽口','292729',.55)
    g=Geo('弧形路缘 | 防碰黄漆与勾缝',c)
    h=Geo('雨水口 | 箅子',c)
    # Follow the real section through a turn. The paint is assigned directly
    # to the return and crown, so it cannot cast a second floating shadow.
    wear=random.Random(202641)
    def kerbstone(x,y,dx,dy,d,ht,marked):
        z=ht-.052+wear.uniform(-.0009,.0009)
        radius=wear.uniform(.009,.014)
        section=[(-.082,-.052),(.082,-.052),(.082,z-radius)]
        for ang in (pi/6,pi/3,pi/2):
            section.append((.082-radius+radius*cos(ang),z-radius+radius*sin(ang)))
        section.extend([(.012,z),(-.076,z-.0014),(-.082,z-.0075)])
        n=len(section)
        verts=[(x+dx*t-dy*u,y+dy*t+dx*u,h) for t in [-.5*d,.5*d] for u,h in section]
        first=len(g.idx)
        g.mesh(verts,[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
            +[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))],edge)
        if marked and wear.random()>.022:
            if paint not in g.m:g.m.append(paint)
            col=g.m.index(paint)
            for j in range(1,6):
                if j!=5 or wear.random()>.06:g.idx[first+j]=col
    for idx,loop in enumerate(data['curbs']):
        gauge=rnd.randint(0,17)
        for (x,y),(u,v) in zip(loop,loop[1:]):
            length=math.hypot(x-u,y-v)
            if length<.008:continue
            span=max(1,round(length/1.22))
            dx=(u-x)/length;dy=(v-y)/length
            az=atan2(dy,dx)
            for j in range(span):
                k=(j+.5)*length/span
                a=x+dx*k+.079*dy;b=y+dy*k-.079*dx
                d=length/span-.003
                if (abs(a)<56 and 40<b<50) or (-59<a<-53 and -8.81<b<38.22) or (54<a<60 and -1<b<35):continue
                lowered=(abs(b-210.52)<2.9 and abs(a+192)<8) or (abs(a+199)<2.3 and abs(b-206)<5.8)
                ht=.073 if lowered else .114
                marked=(-700<a<-59 and abs(b-79)<4.5 or abs(a+192)<9 and 0<b<512 or -678<a<-197 and abs(b-206)<6.5 or -620<a<-610 and 79<b<206)
                kerbstone(a,b,dx,dy,d,ht,marked)
                if (j+gauge)%19==4 and d>.83:
                    aa=a-.263*dy;bb=b+.263*dx
                    h.box(aa,bb,-.017,.605,.302,.011,drain,az)
                    for n in range(-5,6):
                        t=n*.053
                        h.box(aa+t*dx,bb+t*dy,-.011,.025,.296,.013,iron,az)
                    for s in (-1,1):h.box(aa+.155*dy*s,bb-.155*dx*s,-.011,.61,.034,.012,iron,az)
    g.get();h.get()
    g=Geo('路面磨痕 | 划线、减速带和井圈',c)
    old=stone('磨白标线 • 粒料','ddd9ca',.7,37,.51,.002,'gravel.jpg',None,.22,1.3)
    traffic_skin(old,paint=True)
    oldtar=stone('路面 | 维修接面','4e4d4d',.811,124,.63,.004,'gravel.jpg',None,.43,1.52)
    yellow2=flat('双实线 | 暖黄','dbc067',.69)
    tire=flat('再生橡胶 | 减速带','262626',.813)
    def manhole(x,y,detail=False):
        g.rod((x,y,-.025),(x,y,-.013),.411,drain,32)
        g.rod((x,y,-.013),(x,y,-.01),.357,iron,32)
        g.ring(x,y,-.008,.315,.01,edge,32)
        if detail:
            for rad in (.07,.17,.27):g.ring(x,y,-.007,rad,.008,drain,28)
            for i in range(15):
                t=tau*i/15
                g.box(x+.219*cos(t),y+.219*sin(t),-.007,.126,.011,.008,drain,t+.16)
    for name,sty,(x,y),(u,v) in data['paint']:
        az=atan2(v-y,u-x);l=math.hypot(v-y,u-x)
        g.tf=Matrix.Translation((x,y,0))@Matrix.Rotation(az,4,'Z')
        if sty=='city':
            for s in (-1,1):
                g.box(l*.5,.113*s,-.014,l,.113,.005,yellow2)
                for step in (3.68,7.28,10.95):
                    if name=='杏坛路' and step>4 or name=='学院南路' and step>8:continue
                    if name=='学院南路' and step>7:
                        g.box(l*.5,step*s,-.014,l,.118,.006,white)
                        continue
                    for k in range(int(l/9)):
                        g.box(4.23+9*k,step*s,-.014,3.43,.131,.006,white)
        if sty=='solid':g.box(l*.5,0,-.014,l,.134,.005,old)
        if sty=='ends':
            if l>21:g.box(l*.5,0,-.014,l-16,.116,.005,old)
            for u in [2.3,l-2.3,6.07,l-6.07]:g.box(u,0,-.014,2.38,.115,.005,old)
        if sty=='dash':
            for k in range(int(l/6.6)):g.box(3.3+6.6*k,0,-.014,3.14,.121,.005,old)
        for k in range(int(l/33)):manhole(15+33*k,rr(.57,1.53),abs(x+192)<5 or abs(y-206)<9)
    g.tf=None
    manhole(-192.83,206.7,True);manhole(-197.32,205.18,True)
    # A street patch over the renewed water main. The centre line is unpainted here in the reference.
    g.box(-417.3,79,-.011,8.41,6.54,.006,oldtar)
    for s in (-1,1):manhole(-417.6+s*.66,79+s*1.19,True)
    for x,y,axis,w,len1 in [(-192,212.2,pi/2,8.6,2.98),(-199.37,206,0,7.21,3.14),
              (-192,242.7,pi/2,8.6,2.96),(-192,85.1,pi/2,8.6,2.9),(-192,362,pi/2,8.6,3.1),
              (-362,-76,0,27,4.21),(159,-76,0,27,3.92),(193,356,pi/2,32,4.23),(-728,536,pi/2,20,4.11)]:
        g.tf=Matrix.Translation((x,y,0))@Matrix.Rotation(axis,4,'Z')
        n=round(w/.914)
        for k in range(n):g.box(0,(k+.5)*w/n-w/2,-.013,len1,.398,.009,old)
    g.tf=None
    for j in range(14):
        y=202.77+j*.495
        mat=tire if j%2 else paint
        g.box(-201.57,y,-.003,.349,.487,.039,mat)
        g.box(-201.57,y,.025,.219,.487,.03,mat)
        for a in (-1,1):
            g.rod((-201.62,y+a*.134,.024),(-201.62,y+a*.134,.042),.021,iron,8)
    for x,y,num,sign in [(-58.87,-6.66,16,1),(58.88,1.49,12,-1),(-208.5,218,33,1)]:
        p=2.555
        g.box(x,y+p*num*.5,-.009,.107,p*num,.011,old)
        for i in range(num+1):
            yy=y+i*p
            g.box(x+sign*2.46,yy,-.01,4.93,.095,.01,old)
            if i<num and x<-130:
                for msign in [-1,1]:
                    g.box(x+sign*4.32,yy+p*.5+msign*.61,.047,.174,.45,.13,tire)
    for y in (263.,329.):
        for s in (-1,1):g.box(-652,y+1.73*s,.01,50,.093,.005,white)
    g.get()
    furnishing(c,edge,iron,white,old,drain)
def furnishing(c,edge,iron,white,old,dark):
    g=Geo('路口 | 斜支架灯与导向牌',c)
    light=flat('街灯 • 浅灰搪瓷','c3c5c2',.392,.32)
    lens=flat('街灯 • 磨砂镜','d4d4c8',.23,.11)
    navy=flat('导向牌 • 海蓝','214769',.38,.22)
    mapcol=flat('导向牌 • 浅青','a4c3be',.56)
    for x,y,a in [(-201.31,210.51,-pi/2),(-197.22,214.4,0),(-186.44,201.64,pi),(-186.46,241.05,pi),(-187.01,277.22,pi)]:
        g.tf=Matrix.Translation((x,y,0))@Matrix.Rotation(a,4,'Z')
        g.rod((0,0,0),(0,0,7.42),.103,light,10,.061)
        g.rod((0,0,0),(0,0,.49),.178,edge,10,.13)
        g.rod((0,0,7.39),(0,0,7.54),.082,navy,8)
        g.rod((0,0,7.1),(2.28,0,7.46),.044,light,8)
        g.rod((0,0,6.51),(1.86,0,7.39),.039,light,7)
        g.rod((2.09,0,7.41),(2.61,0,7.48),.092,iron,10,.195)
        g.rod((2.61,0,7.48),(2.94,0,7.53),.195,iron,10,.058)
        g.box(2.63,0,7.34,.51,.247,.064,lens)
    g.tf=Matrix.Translation((-198.97,211.29,0))@Matrix.Rotation(.59,4,'Z')
    for s in (-1,1):
        g.rod((s*1.16,0,.016),(s*1.16,0,2.51),.061,light,10)
        g.rod((s*1.16,0,.04),(s*1.16,0,.16),.144,navy,9)
    g.box(0,0,1.642,2.12,.151,1.55,navy)
    g.box(0,-.079,1.483,2.05,.019,1.106,mapcol)
    for i in range(7):
        g.box(.49,-.094,1.45+(i-3)*.123,.816,.009,.013,navy)
        g.box(.49+(i-3)*.125,-.094,1.45,.016,.009,.807,navy)
    for i in range(5):g.box(.292+(i%2)*.415,-.103,1.14+i*.13,.139,.006,.061,white)
    for i,s in enumerate(['晨 曦 路','Chenxi Road','← 运动场','← 体育馆','← 西区学生公寓','← 四合院']):
        q=(0,-.098,2.272) if i==0 else ((0,-.098,2.114) if i==1 else (-.51,-.096,1.872-(i-2)*.235))
        label(c,s,g.tf@Vector(q),.672 if i<2 else len(s)*.119,.146 if i==0 else (.066 if i==1 else .113),.004,white if i<2 else navy,.59,'simhei.ttf')
    g.tf=None
    for x,y,a in [(-54.04,34.22,pi/2),(54.4,-.24,-pi/2),(-208.37,218.46,0)]:
        g.rod((x,y,0),(x,y,2.65),.044,iron,8)
        g.box(x,y,2.372,.552,.087,.644,navy,a)
        label(c,'P',(x+.051*sin(a),y-.051*cos(a),2.36),.295,.414,.012,white,a,'arialbd.ttf')
    g.get()
