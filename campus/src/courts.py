"""Outlying courts in world coordinates, from the BNU plan and school photos."""
from base import *
from sports import court_surface,field_paint,field_turf

def _wire(g,p,q,r,mat):
    # Three-sided open strand. The ends terminate inside rails and posts.
    a,b=Vector(p),Vector(q)
    d=(b-a).normalized();e=d.orthogonal().normalized()*r
    t=d.cross(e)*.866
    g.mesh([p+i for p in (a,b) for i in (e,-e*.5+t,-e*.5-t)],
           [(0,1,4,3),(1,2,5,4),(2,0,3,5)],mat,True)

def _fence(g,w,d,h,m,metal):
    def run(p,q):
        a=Vector((*p,0));b=Vector((*q,0))
        length=(b-a).length;z=Vector((0,0,1))
        n=math.ceil(length/4)
        for i in range(n+1):
            loc=a.lerp(b,i/n)
            g.rod(loc,loc+z*(h+.037),.054,m,6)
        for height,r in [(.134,.026),(h*.55,.024),(h,.037)]:_wire(g,a+z*height,b+z*height,r,m)
        n=math.ceil(length/.38)
        for i in range(1,n):
            p1=a.lerp(b,i/n)
            _wire(g,p1+z*.135,p1+z*h,.009,m)
        for i in range(1,math.ceil((h-.135)/.36)):
            z1=z*(.135+i*.36)
            _wire(g,a+z1,b+z1,.009,m)
    for s in [-1,1]:
        run((-w/2,s*d/2),(-1.3,s*d/2));run((1.3,s*d/2),(w/2,s*d/2))
        run((s*w/2,-d/2),(s*w/2,d/2))
        for j in range(3):
            y=(j-1)*d*.393;x=s*(w/2-.544)
            g.rod((x,y,.039),(x,y,8.291),.091,metal,7,.068)
            g.rod((x,y,.039),(x,y,1.816),.134,m,7)
            g.box(x,y,8.164,.1,1.456,.095,metal)
            for k in [-1,1]:
                g.box(x,y+k*.487,8.242,.399,.549,.315,m)
                g.box(x-s*.203,y+k*.487,8.238,.033,.473,.25,metal)

def _ballnet(g,x,y,width,h,net,white,post):
    for s in [-1,1]:
        x1=x+s*(width*.5+.011)
        g.rod((x1,y,.047),(x1,y,h+.177),.05,post,7)
        g.box(x1,y,.086,.242,.231,.125,post)
    base=max(.117,h-1.0)
    for j in range(2):
        p=x+(j-1)*width*.5;q=p+width*.5
        z0,z1=(h,h-.124) if not j else (h-.124,h)
        for i in range(7):
            a=i/7
            _wire(g,(p,y,base+(z0-base)*a),(q,y,base+(z1-base)*a),.008,net)
        g.rod((p,y,z0),(q,y,z1),.025,white,5)
        n=math.ceil(width/.28)
        for i in range(n):
            xx=p+(q-p)*i/n
            _wire(g,(xx,y,base),(xx,y,z0+(z1-z0)*i/n),.007,net)

def _paintbox(g,x,y,w,d,white,z=.074):
    for s in [-1,1]:
        g.box(x+w*s/2,y,z,.061,d,.003,white)
        g.box(x,y+s*d/2,z,w,.061,.003,white)

def _hoops(g,x,plate,white,green,glazing,orange):
    g.box(x,0,.061,15,28,.01,plate)
    _paintbox(g,x,0,15,28,white)
    g.box(x,0,.076,15,.065,.003,white)
    g.ring(x,0,.067,.002,1.787,orange,32)
    g.ring(x,0,.074,1.76,.07,white,32)
    for s in [-1,1]:
        g.box(x,s*11.102,.067,4.899,5.774,.002,orange)
        _paintbox(g,x,s*11.102,4.899,5.774,white,.071)
        g.ring(x,8.214*s,.073,1.77,.066,white,32)
        g.ring(x,12.425*s,.075,6.718,.071,white,48,-pi+.193 if s==1 else .193,
               -.193 if s==1 else pi-.193)
        for t in [-1,1]:g.box(x+t*6.621,s*12.569,.076,.061,2.862,.002,white)
        # Green outdoor backstop, angled compression struts, painted board
        # and a hanging basket which can be viewed through its mesh.
        pole=15.365*s;board=12.806*s
        g.rod((x,pole,.06),(x,pole,4.016),.137,green,9,.118)
        g.rod((x,pole,.059),(x,pole,1.925),.187,green,9)
        g.box(x,pole,.106,.549,.603,.086,green)
        for t in [-1,1]:
            m=x+t*.19
            _wire(g,(x,pole,3.944),(m,13.622*s,3.306),.061,green)
            _wire(g,(x,pole,3.267),(m,board,3.267),.072,green)
            _wire(g,(m,14.14*s,3.27),(x+t*.651,board,3.904),.032,white)
            _wire(g,(m,14.14*s,3.27),(x+t*.56,board,3.051),.031,green)
        g.box(x,board,3.541,1.796,.041,1.037,glazing)
        for t in [-1,1]:
            g.box(x+t*.878,board,3.54,.062,.083,1.064,white)
            g.box(x,board,3.541+t*.501,1.818,.082,.057,white)
            g.box(x+t*.281,board-s*.031,3.354,.041,.041,.421,white)
            g.box(x,board-s*.031,3.354+t*.203,.598,.041,.049,white)
        y0=12.425*s
        g.box(x,s*12.663,3.111,.145,.251,.072,orange)
        for j in range(12):
            a=tau*j/12;b=a+tau/12
            t=(x+.232*cos(a),y0+.232*sin(a),3.111)
            _wire(g,t,(x+.232*cos(b),y0+.232*sin(b),3.111),.021,orange)
            _wire(g,t,(x+.149*cos(b),y0+.149*sin(b),2.703),.011,white)

def _pitch(g,x,y,w,d,turf,white):
    g.box(x,y,.061,w+1,d+1,.012,turf)
    _paintbox(g,x,y,w,d,white)
    g.box(x,y,.075,w,.084,.003,white)
    g.ring(x,y,.074,2.978,.08,white,30)
    for s in [-1,1]:
        z=2.091;gy=y+s*d/2
        g.ring(x,gy,.073,5.93,.079,white,28,pi if s>0 else 0,tau if s>0 else pi)
        for u in [x-1.5,x+1.5]:
            g.rod((u,gy,.072),(u,gy,z),.052,white,6)
            _wire(g,(u,gy,z),(u,gy+s*.84,.074),.033,white)
        g.rod((x-1.5,gy,z),(x+1.5,gy,z),.054,white,7)
        for j in range(1,19):
            u=x+(j-9.5)*.16
            _wire(g,(u,gy,z),(u,gy+s*.835,.074),.008,white)
        for j in range(1,10):
            t=j/10;h=z*(1-t)+.073*t
            _wire(g,(x-1.5,gy+s*t*.84,h),(x+1.5,gy+s*t*.84,h),.009,white)

def _sweep(g,sections,m,n=8):
    rings=[]
    for i,(center,r,d) in enumerate(sections):
        axis=(sections[min(len(sections)-1,i+1)][0]-sections[max(i-1,0)][0]).normalized()
        a=axis.cross(Vector((1,0,0)) if abs(axis.x)<.91 else Vector((0,1,0))).normalized()
        b=a.cross(axis)
        rings.extend([center+b*(cos(tau*j/n)*r)+a*(sin(tau*j/n)*d) for j in range(n)])
    faces=[(n*i+j,n*i+(j+1)%n,n*(i+1)+(j+1)%n,n*(i+1)+j)
           for i in range(len(sections)-1) for j in range(n)]
    faces.extend([tuple(reversed(range(n))),tuple(range(len(rings)-n,len(rings)))])
    g.mesh(rings,faces,m,True)

def _oval(g,c,w,d,h,mat,n=8,steps=5):
    _sweep(g,[(c+Vector((0,0,h*sin(a))),w*cos(a),d*cos(a))
              for a in [-1.48+i*2.96/steps for i in range(steps+1)]],mat,n)

def _take(phase):
    """Hands retract at the catch, then extend for the next throw."""
    def ease(v):
        v=max(0,min(1,v))
        return v*v*(3-2*v)
    if phase>=60:
        return .5+.5*cos(tau*(phase-60)/12)
    return 1-ease(phase/10)+ease((phase-48)/12)

def _reach(q):
    return .357+.334*q,1.164+.418*q

def _player(g,phase,kit,guard):
    shirt,shorts,skin,hair,white=kit
    V=lambda x,y,z:Vector((x,y,z))
    q=_take(phase)
    wave=sin(tau*phase/72)
    hip=V((.151 if guard else .043)*wave,-.046+.081*q,
          (.806+.042*wave if guard else .817+.084*q))
    throat=hip+V(.036*wave,.097,.558)
    _sweep(g,[(hip+V(0,0,h),w,d) for h,w,d in
              [(-.107,.127,.084),(-.04,.171,.118),(.079,.157,.109)]],shorts,9)
    _sweep(g,[(hip+V(.033*wave*h,.093*h,h*.545),w,d) for h,w,d in
              [(.015,.18,.125),(.34,.159,.116),(.73,.186,.134),(.94,.196,.115),(1,.078,.072)]],shirt,10)
    # Light shoulder piping and a narrow crew neck.
    g.rod(throat-V(0,0,.026),throat+V(0,0,.101),.058,skin,8)
    g.rod(throat-V(0,0,.021),throat+V(0,0,.002),.082,white,9)
    head=throat+V(0,.036,.161)
    _oval(g,head,.081,.097,.117,skin)
    _oval(g,head+V(0,-.016,.047),.087,.099,.089,hair)
    if guard:_oval(g,head+V(0,-.09,.075),.056,.057,.046,hair)
    for s in (-1,1):
        ank=V(s*(.343 if guard else .199),s*.118,.094)
        h=hip+V(.086*s,0,0)
        angle=(ank-h).normalized()
        forward=V(s*.144,1,0)
        pole=(forward-angle*forward.dot(angle)).normalized()
        knee=(ank+h)*.5+pole*sqrt(max(.0009,.44**2-(ank-h).length_squared*.25))
        _sweep(g,[(ank,.031,.034),(ank.lerp(knee,.49),.053,.061),(knee,.051,.059),
                  (knee.lerp(h,.29),.065,.075),(knee.lerp(h,.65),.079,.088)],skin)
        _sweep(g,[(knee.lerp(h,.256),.093,.105),(knee.lerp(h,.59),.098,.113),
                  (h,.091,.107)],shorts)
        _sweep(g,[(knee.lerp(h,.251),.094,.107),(knee.lerp(h,.292),.094,.108)],white)
        _oval(g,V(ank.x,ank.y+.063,.049),.058,.141,.049,white)
        g.rod(ank-V(0,0,.032),ank.lerp(knee,.213),.041,white,7)
        sh=throat+V(.179*s,-.011,-.045)
        if guard:
            target=sh+V(s*(.378+.065*wave),.199,.209+s*.214*wave)
        else:
            y,z=_reach(q)
            target=V(.158*s,y,z)
        wrist=target-V(.008*s,.054,.019)
        line=wrist-sh;normal=line.normalized()
        pole=V(s*.67,-.22,-1);pole=(pole-normal*normal.dot(pole)).normalized()
        elbow=(sh+wrist)*.5+pole*sqrt(max(.0003,.32**2-line.length_squared*.25))
        _sweep(g,[(sh,.056,.053),(sh.lerp(elbow,.65),.052,.049),
                  (elbow,.038,.039),(elbow.lerp(wrist,.56),.035,.037),(wrist,.027,.029)],skin)
        _sweep(g,[(sh+V(-.038*s,0,.045),.046,.058),(sh,.069,.071),
                  (sh.lerp(elbow,.418),.066,.069)],shirt)
        _oval(g,target,.037,.062,.047,skin,7,4)

def _loop(action):
    for bag in action.layers[0].strips[0].channelbags:
        for fc in bag.fcurves:
            for point in fc.keyframe_points:point.interpolation='LINEAR'
            fc.modifiers.new('CYCLES')

def _practice(c,white):
    """Three separate passing drills. Feet stay planted on the acrylic."""
    colors=[flat('晨练 | 球衣 '+str(i),code,.765) for i,code in enumerate(
            ('ede6d5','2247a4','ea5929','183269','f4b32c','a61f1a','f8f1e1','266b9e'))]
    dark=flat('晨练 | 运动短裤','152030',.743)
    hair=flat('晨练 | 发色','191714',.56)
    skin=[flat('晨练 | 肤色 '+str(i),q,.606) for i,q in enumerate(('bb7956','dca07f','cf906a'))]
    leather=flat('晨练 | 篮球','dc6422',.611)
    V=Vector
    # Team origins and training distances lie strictly within one court.
    drills=[((-475.26,234.4),(-470.85,241.97),(-470.55,237.02),72,838),
            ((-438.33,247.9),(-433.12,243.62),None,68,851),
            ((-400.86,231.41),(-395.64,236.37),(-400.48,235.89),78,863)]
    person=0
    for i,(a,b,block,period,start) in enumerate(drills):
        A=V((*a,.066));B=V((*b,.066));F=(B-A).normalized();Z=V((0,0,1))
        roles=[(A,F,0),(B,-F,36)]
        if block is not None:
            p=V((*block,.066));roles.append((p,((A+B)*.5-p).normalized(),13))
        for j,(origin,forward,lag) in enumerate(roles):
            kit=(colors[person],dark,skin[person%3],hair,white)
            person+=1
            for f in range(0,73,3):
                g=Geo('晨练 • '+str(person),c)
                _player(g,(f+lag)%72,kit,j==2)
                if not f:
                    ob=g.get()
                    ob.location=origin;ob.rotation_euler.z=atan2(-forward.x,forward.y)
                    ob.shape_key_add(name='接球准备',from_mix=False)
                    keys=ob.data.shape_keys;keys.use_relative=False
                else:
                    shape=ob.shape_key_add(name='传球 %02d'%f,from_mix=False)
                    shape.interpolation='KEY_LINEAR'
                    shape.data.foreach_set('co',[a for p in g.v for a in p])
            for frame,t in [(start,0.),(start+period,shape.frame)]:
                keys.eval_time=t;keys.keyframe_insert('eval_time',frame=frame)
            _loop(keys.animation_data.action)
        g=Geo('传球 • '+str(i+1),c)
        _oval(g,V((0,0,0)),.121,.121,.121,leather,14,10)
        for axis in [F,V((-F.y,F.x,0))]:
            for j in range(16):
                def pt(k):return (cos(tau*k/16)*axis+sin(tau*k/16)*Z)*.122
                _wire(g,pt(j),pt(j+1),.005,hair)
        ob=g.get()
        reach,height=_reach(1.)
        out=A+F*reach+Z*height
        back=B-F*reach+Z*height
        for phase in range(73):
            f=phase*period/72;u=phase%36
            if u<24:
                t=u/24
                p=(out.lerp(back,t) if phase%72<36 else back.lerp(out,t))
                p+=Z*(4.905*(period/72)**2*t*(1-t))
            else:
                # The catch follows exactly the same interpolation as the
                # corresponding absolute keys of the two hands.
                a=36+3*(u//3);q=(u%3)/3
                r,z=_reach((1-q)*_take(a)+q*_take(a+3))
                p=(B-r*F if phase<36 else A+r*F)+Z*z
            ob.location=p
            ob.rotation_euler.y=tau*(phase//36+min(1,u/24))
            ob.keyframe_insert('location',frame=start+f)
            ob.keyframe_insert('rotation_euler',frame=start+f)
        _loop(ob.animation_data.action)

def create():
    c=group('体 05 | 晨曦路球场和附小操场')
    white=field_paint('球场 | 丙烯酸划线','e8e4d6','616d65')
    trim=flat('球场 | 球网包边','e6e3d6',.674)
    metal=flat('球场 | 灯杆','c9d0c5',.315,.55)
    posts=flat('球场 | 喷塑立柱','157049',.485,.31)
    wire=flat('球场 | 护围','125641',.515,.214)
    net=flat('球场 | 编织网','242d25',.723)
    glass=flat('球场 | 透明篮板','7a9e97',.132,.236,.725)
    red=court_surface('球场 | 弹性面材','a34c41')
    terracotta=court_surface('球场 | 罚球区','ab503e')
    blue=court_surface('球场 | 网球底色','566f8c')
    sage=court_surface('球场 | 网球面材','577c70')
    green=court_surface('球场 | 篮球面材','317e62')
    slate=court_surface('球场 | 排球面材','467773')
    turf=field_turf('球场 | 五人草皮','4c7042',False)
    def start(tag,x,y,w,d,h,color):
        g=Geo(tag,c)
        g.tf=Matrix.Translation((x,y,0))
        g.box(0,0,.003,w,d,.104,color)
        _fence(g,w-.39,d-.39,h,wire,metal)
        return g
    g=start('东场南 • 六片篮球场',-427,239,113.7,45.6,4.44,red)
    for x in [-45.9,-28.23,-8.84,8.84,28.23,45.9]:
        _hoops(g,x,green,white,posts,glass,terracotta)
    for x in [-18.54,18.54]:
        for y in [-16,0,16]:
            g.rod((x,y,.06),(x,y,3.985),.061,wire,6)
        for k in range(22):
            z=.31+k*.173
            _wire(g,(x,-16,z),(x,16,z),.008,wire)
        for k in range(128):
            y=-16+k*.25
            _wire(g,(x,y,.31),(x,y,3.91),.008,wire)
    g.get()
    g=start('西场南 • 五片网球场',-557,239,107.3,45.3,4.36,blue)
    for i in range(5):
        x=(i-2)*19.975
        g.box(x,0,.061,10.97,23.77,.01,sage)
        _paintbox(g,x,0,10.97,23.77,white)
        for s in [-1,1]:
            g.box(x+s*4.115,0,.075,.059,23.77,.003,white)
            g.box(x,s*6.4,.076,8.233,.063,.002,white)
        g.box(x,0,.074,.057,12.81,.003,white)
        _ballnet(g,x,0,12.791,1.146,net,trim,wire)
    for i in range(4):
        x=(i-1.5)*19.975
        g.rod((x,0,.06),(x,0,8.291),.106,metal,8,.068)
        g.rod((x,0,.059),(x,0,1.813),.143,posts,7)
        for s in [-1,1]:g.box(x,s*.3,8.115,.367,.572,.295,metal)
    g.get()
    g=start('东场东南 • 排球及五人制足球',-317,266,54.2,98.4,4.029,red)
    for y in [1.3,28.52]:
        for x in [-15.4,0,15.4]:
            g.box(x,y,.061,9,18,.01,slate)
            _paintbox(g,x,y,9,18,white)
            for dy in [-3,0,3]:g.box(x,y+dy,.075,9,.067,.003,white)
            _ballnet(g,x,y,9.97,2.495,net,trim,posts)
    g.tf=g.tf@Matrix.Rotation(pi/2,4,'Z')
    _pitch(g,-31.37,0,21.946,40.23,turf,white)
    g.get()
    g=start('实验小学 • 小操场',68,557,38.45,94.27,3.07,green)
    _pitch(g,0,0,29.1,53.3,turf,white)
    for s in [-1,1]:
        for i in range(5):
            r=15.03+i*.84
            g.ring(0,s*26.88,.076,r,.055,white,44,0 if s>0 else pi,pi if s>0 else tau)
            g.box(s*r,0,.076,.054,53.8,.003,white)
    g.get()
    _practice(c,trim)
    return c
