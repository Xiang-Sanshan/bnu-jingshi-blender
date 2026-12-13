"""BNU streets | small bicycle bays built entirely out of metre-scale parts.

ASSETS['row_a'] and ASSETS['row_b'] are detached collections. Vehicles face
local +Y. Their shadows, spokes, basket openings and wheel profiles are 3D.
"""
import bpy
import math
import random
from math import sin, cos, tau, pi
from mathutils import Matrix, Vector as V


ASSETS, SIZES, TRIS = {}, {}, {}
R = random.Random(1902)
u = R.uniform
X, Y, Z = V((1,0,0)), V((0,1,0)), V((0,0,1))


def finish(name,rgb,metal=0.,rough=.39):
    mat=bpy.data.materials.new('Cycles • '+name)
    mat.use_nodes=True
    mat.diffuse_color=(*rgb,1)
    mat.metallic=metal
    mat.roughness=rough
    node=mat.node_tree.nodes.get('Principled BSDF')
    node.inputs['Base Color'].default_value=(*rgb,1)
    node.inputs['Metallic'].default_value=metal
    node.inputs['Roughness'].default_value=rough
    if metal==.32:
        node.inputs['Coat Weight'].default_value=.29
    return mat


IRON=finish('Black enamel',(.017,.019,.022),.45,.37)
RAW=finish('Spun aluminium',(.48,.49,.50),.83,.26)
CHROME=finish('Plated steel',(.51,.57,.61),.94,.18)
STEEL=finish('Hub grey',(.134,.143,.146),.76,.39)
TYRE=finish('Road rubber',(.013,.012,.011),0.,.81)
SADDLE=finish('Vinyl',(.027,.026,.025),0.,.48)
GRIP=finish('Handle rubber',(.017,.018,.02),0.,.65)
CARAMEL=finish('Saddle leather',(.17,.054,.018),0.,.57)
IVORY=finish('Porcelain',(.71,.68,.607),.32,.26)
SILVER=finish('Pearl silver',(.42,.44,.458),.56,.29)
RED=finish('Scarlet reflector',(.73,.011,.003),.08,.19)
AMBER=finish('Amber reflector',(.94,.321,.005),.07,.16)
LENS=finish('Prismatic lens',(.687,.736,.715),.22,.11)
LEMON=finish('Sunflower',(.93,.54,.012),.32,.31)
CYAN=finish('Turquoise',(.006,.478,.42),.32,.282)
BLUE=finish('Sky blue',(.009,.271,.771),.32,.28)
INDIGO=finish('Petrol',(.021,.063,.094),.32,.23)
RUBY=finish('Wine red',(.282,.019,.027),.32,.23)
OLIVE=finish('Dried sage',(.155,.202,.137),.32,.336)
ORANGE=finish('Tangerine',(.845,.164,.011),.32,.32)


class Bike:
    def __init__(self,name,paint,kind):
        self.name,self.paint,self.kind=name,paint,kind
        self.pts,self.faces,self.styles,self.smooth=[],[],[],[]
        self.steering=None
        self.lean=u(-.093,-.045)
        self.drift=u(-.082,.082)
        self.az=u(-.17,.14)
        self.shared=kind=='hire'
        self.el=kind=='electric'

    def point(self,p):
        v=V(p)
        if self.steering:
            pivot,rot=self.steering
            return pivot+rot@(v-pivot)
        return v

    def mesh(self,verts,faces,m,smooth=False):
        k=len(self.pts)
        self.pts.extend(self.point(v) for v in verts)
        self.faces.extend(tuple(k+j for j in face) for face in faces)
        self.styles.extend([m]*len(faces))
        self.smooth.extend([smooth]*len(faces))

    def pipe(self,path,r,m=IRON,n=6,caps=True):
        path=[V(p) for p in path]
        verts,faces=[],[]
        x=None
        for i,p in enumerate(path):
            axis=(path[min(len(path)-1,i+1)]-path[max(0,i-1)]).normalized()
            if x is None:
                x=X if abs(axis.x)<.94 else Z
            y=axis.cross(x).normalized()
            x=y.cross(axis).normalized()
            radius=r[i] if isinstance(r,list) else r
            verts.extend(p+(x*cos(j*tau/n)+y*sin(j*tau/n))*radius for j in range(n))
            if i:
                for j in range(n):
                    a,b=n*(i-1)+j,n*(i-1)+(j+1)%n
                    faces.append((a,b,b+n,a+n))
        self.mesh(verts,faces,m,True)
        if caps:
            start=[verts[i] for i in reversed(range(n))]
            end=verts[-n:]
            self.mesh(start+end,[tuple(range(n)),tuple(range(n,2*n))],m)

    def ray(self,a,b,r,m=IRON,n=5):
        self.pipe([a,b],r,m,n)

    def box(self,center,dx,dy,dz,mat,ang=0.):
        pts=[V(center)+Matrix.Rotation(ang,3,'X')@V((i*dx*.5,j*dy*.5,k*dz*.5))
             for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        self.mesh(pts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)

    def bead(self,center,size,mat,n=10,squish=.71,tilt=0.):
        def p(x):
            return math.copysign(abs(x)**squish,x)
        v,f=[],[]
        rot=Matrix.Rotation(tilt,3,'X')
        for k,h in enumerate([-.98,-.61,.0,.61,.98]):
            w=(1.-h*h)**(squish*.5)
            for j in range(n):
                a=tau*j/n
                v.append(V(center)+rot@V((p(cos(a))*w*size[0],p(sin(a))*w*size[1],p(h)*size[2])))
                if k:
                    a1=(k-1)*n+j
                    a2=(k-1)*n+(j+1)%n
                    f.append((a1,a2,a2+n,a1+n))
        f.extend([tuple(reversed(range(n))),tuple(range(4*n,5*n))])
        self.mesh(v,f,mat,True)

    def saddle(self,top,mat):
        # The seat narrows forward. A separate black underside takes the rails.
        stations=[(-.146,.022,.013),(-.13,.069,.026),(-.088,.089,.031),
                  (-.033,.092,.027),(.022,.059,.021),(.041,.037,.018),
                  (.119,.029,.016),(.137,.016,.009),(.141,.006,.006)]
        for layer in range(2):
            p,f=[],[]
            for i,(y,w,h) in enumerate(stations):
                for j in range(10):
                    a=tau*j/10
                    z=.028+(.013 if i<2 else .0)
                    if layer:
                        z-=.019
                        w*=.971
                        h*=.538
                    p.append(top+V((w*cos(a),y,z-h*sin(a))))
                    if i:
                        k=(i-1)*10
                        a,b=k+j,k+(j+1)%10
                        f.append((a,b,b+10,a+10))
            f.extend([tuple(reversed(range(10))),tuple(range(len(p)-10,len(p)))])
            self.mesh(p,f,IRON if layer else mat,True)
        for sign in (-1,1):
            self.pipe([top+V((.03*sign,-.094,.012)),top+V((.012*sign,-.037,-.023)),
                       top+V((.011*sign,.067,-.012)),top+V((.013*sign,.091,.016))],.004,RAW,5)

    def skirt_panel(self,back):
        # Thin lateral wheel guards keep the rotating wheel clear of clothing.
        for s in (-1,1):
            pts,faces=[],[]
            for i in range(19):
                a=.78+1.88*i/18
                lo=.058+.031*(abs(i-9)/9)**4
                for x,r in ((.032,lo),(.042,lo+.012),(.046,.216),(.041,.252),(.033,.262)):
                    pts.append(back+X*s*x+(Y*cos(a)+Z*sin(a))*r)
                if i:
                    k=i*5-5
                    faces.extend((k+j,k+j+5,k+j+6,k+j+1) for j in range(4))
            self.mesh(pts,faces,self.paint,True)
            self.pipe([back+X*s*.044+(Y*cos(a)+Z*sin(a))*.248 for a in
                       [1.13+.088*i for i in range(15)]],.004,IVORY,5)
            self.box(back+V((s*.045,-.026,.158)),.006,.131,.052,IVORY)
            for j in range(3):
                self.box(back+V((s*.049,-.055+j*.025,.158)),.003,.014,.033,self.paint,-.27)
            for y,z in [(-.17,.123),(.093,.135)]:
                self.ray(back+V((s*.04,y,z)),back+V((s*.048,y,z)),.005,RAW,6)

    def rim(self,center,r,width,depth,mat,start=0.,extent=tau,n=36,sides=7):
        # Sweep around local X. A partial revolution forms a metal mudguard.
        full=extent==tau
        pts,faces=[],[]
        for i in range(n if full else n+1):
            a=start+extent*i/n
            out=Y*cos(a)+Z*sin(a)
            for j in range(sides):
                b=j*tau/sides
                pts.append(center+out*(r+depth*cos(b))+X*(width*sin(b)))
                k=((i+1)%n if full else i+1)*sides
                q=(j+1)%sides
                faces.append((i*sides+j,k+j,k+q,i*sides+q))
        self.mesh(pts,faces,mat,True)

    def wheel(self,center,r,front):
        t=.039 if self.el else (.022 if self.shared else .018)
        self.rim(center,r-t,t,t,TYRE,n=44,sides=8)
        self.rim(center,r-2*t-.006,.015 if not self.el else .028,.012,
                 self.paint if self.shared else RAW,n=38,sides=5)
        if self.shared and self.paint in (BLUE,CYAN):
            self.rim(center,r-1.54*t,t*.84,.005,self.paint,n=38,sides=4)
        self.ray(center-X*.064,center+X*.064,.022 if not self.el else .031,STEEL,9)
        for s in (-1,1):
            self.ray(center+X*.062*s,center+X*.074*s,.011,CHROME,6)
        if self.el:
            self.ray(center-X*.04,center+X*.04,.054 if front else .092,IRON,17)
            for s in (-1,1):
                self.ray(center+X*.038*s,center+X*.048*s,.038 if front else .071,STEEL,14)
                self.ray(center+X*.045*s,center+X*.058*s,.019,CHROME,9)
            for i in range(7):
                a=i*tau/7
                self.ray(center,center+(Y*cos(a)+Z*sin(a))*(r-2*t),.015,STEEL,5)
        else:
            for i in range(28):
                a=i*tau/28
                b=a+(-.49 if i%4 in (0,3) else .49)
                foot=center+X*(.027 if i%2 else -.027)+(Y*cos(b)+Z*sin(b))*.016
                tip=center+(Y*cos(a)+Z*sin(a))*(r-2*t-.007)
                self.pipe([foot,tip],.00163,RAW,3,False)
            a=u(0,tau)
            self.box(center+(Y*cos(a)+Z*sin(a))*(r*.708),.009,.018,.064,AMBER,a)
        if self.kind!='road' or not front:
            m=self.paint if self.shared or self.el else IRON
            self.rim(center,r+.021,.045 if self.el else .03,.006,m,
                     start=.64 if front else 1.14,extent=2.31 if front else 1.99,n=18,sides=6)
            for s in (-1,1):
                v=center+X*(s*.048)
                self.ray(v,v-Y*(r*.96)+Z*(r*.263),.0037,STEEL,4)
            if not front:
                self.box(center-Y*(r+.011)+Z*.091,.053,.022,.044,RED,.21)

    def basket(self,y,z):
        meshmat=IRON if self.paint!=CYAN else INDIGO
        # Front basket has an open inner volume, bottom grid and rim.
        def hoop(t):
            w,l=.143+.043*t,.099+.03*t
            points=[(-w+.026,-l),(w-.026,-l),(w,-l+.026),(w,l-.026),(w-.026,l),
                    (-w+.026,l),(-w,l-.026),(-w,-l+.026)]
            return [V((a,y+b+.023*t,z+.212*t)) for a,b in points]
        for t in (0,.38,.78,1.):
            p=hoop(t)
            self.pipe(p+[p[0]],.006 if t==1 else .0038,meshmat,5,False)
        a,b=hoop(0.),hoop(1.)
        for i in range(8):
            for j in range((7,1,5,1)[i%4]):
                x=j/((7,1,5,1)[i%4])
                self.pipe([a[i].lerp(a[(i+1)%8],x),b[i].lerp(b[(i+1)%8],x)],.0028,meshmat,4,False)
        for k in range(-3,4):
            self.pipe([(k*.037,y-.098,z),(k*.037,y+.098,z)],.0033,meshmat,4,False)
        if self.shared:
            self.box((0,y+.145,z+.116),.151,.009,.061,self.paint,-.243)
            self.box((0,y+.151,z+.116),.061,.003,.027,IVORY,-.243)

    def cockpit(self,fy,handle,hub):
        p, m=self.paint, self.paint if self.shared else CHROME
        z=handle
        top=V((0,fy-.091,z))
        self.ray((0,fy-.072,z-.17),top,.018,STEEL,8)
        self.ray(top-X*.081,top+X*.081,.014,m,7)
        self.box(top+Z*.022,.067,.057,.023,IRON)
        if self.shared or self.el:
            self.box(top+Z*.034,.045,.039,.002,IVORY)
            self.box(top+Z*.036,.028,.026,.001,STEEL)
        for sign in (-1,1):
            base=top+X*sign*.071
            pt=base+X*sign*.11-Y*.033+Z*.058
            tail=pt+X*sign*.106-Y*.051
            self.pipe([base,base+X*.049*sign+Z*.015,pt,tail],.012,m,7)
            self.ray(pt,tail,.019,GRIP,8)
            self.ray(pt+Y*.019,pt+X*sign*.089+Y*.023-Z*.027,.006,RAW)
            self.ray(pt-X*.015*sign,pt+Y*.018,.013,IRON)
            self.pipe([pt,pt+Y*.068+Z*.011,top+X*.093*sign+Y*.082-Z*.042,
                       top+Y*.078-Z*.157,top+Y*.03-Z*.211],.003,IRON,4,False)
            if self.el:
                mirror=pt+X*.123*sign+Z*.173
                self.pipe([pt,pt+Z*.102,mirror],.0063,CHROME)
                self.bead(mirror,(.052,.017,.033),IRON,8)
                self.bead(mirror-Y*.014,(.045,.006,.026),CHROME,8)
        if self.el:
            self.bead(top-Y*.006-Z*.03,(.132,.094,.086),p,12)
            self.bead(top+Y*.071-Z*.031,(.098,.034,.061),IRON,12)
            self.bead(top+Y*.079-Z*.03,(.092,.031,.055),CHROME,12)
            self.bead(top+Y*.084-Z*.03,(.087,.03,.051),LENS,12)
            self.bead(top-Y*.044+Z*.036,(.09,.052,.032),IRON,12)
            self.bead(top-Y*.051+Z*.052,(.067,.041,.018),STEEL,12)
            for s in (-1,1):
                self.bead(top+V((s*.113,.051,-.041)),(.021,.021,.012),AMBER,8)
        elif self.kind!='road':
            self.basket(fy+.097,z-.255)
            for sign in (-1,1):
                self.ray(hub+X*.055*sign,(.074*sign,fy+.11,z-.257),.0047,STEEL)
            self.box((0,fy+.138,z-.272),.064,.045,.028,LENS)

    def running_gear(self,back,crank,seat):
        p=self.paint
        self.ray(crank-X*.083,crank+X*.083,.028,STEEL,8)
        self.rim(crank+X*.069,.079,.011,.011,IRON,n=21,sides=5)
        for i in range(5):
            a=i*tau/5
            self.ray(crank+X*.069,crank+X*.069+(Y*cos(a)+Z*sin(a))*.078,.008,IRON,4)
        pedal=u(0,tau)
        for s in (-1,1):
            e=crank+X*.084*s+(Y*cos(pedal)+Z*sin(pedal))*.158*s
            self.ray(crank+X*.082*s,e,.012,RAW,5)
            self.box(e+X*.047*s,.101,.067,.021,GRIP)
            self.box(e+X*.047*s-Y*.035,.058,.003,.011,AMBER)
            self.ray(back+X*.039+Z*.031*s,crank+X*.069+Z*.079*s,.006,IRON,4)
            self.ray(back+X*.057*s,crank+X*.026*s,.011,p)
            self.ray(back+X*.057*s,seat,.009,p)
        if self.kind!='road':
            center=back.lerp(crank,.49)+X*.066
            self.bead(center,(.014,.244,.043),IRON,18,.39,-.095)
            self.bead(center+X*.008,(.011,.233,.033),STEEL if self.shared else IRON,16,.36,-.095)
            self.box(center+X*.019,.006,.211,.005,RAW,-.095)
            self.ray(crank+X*.059,crank+X*.081,.075,IRON,21)
            self.ray(crank+X*.081,crank+X*.084,.057,STEEL,18)
            self.ray(crank+X*.082,crank+X*.088,.017,RAW,10)
        if self.shared:
            self.skirt_panel(back)
            self.bead(back+Z*.315,(.053,.081,.043),IRON,9,.38)
            self.box(back+Z*.36,.058,.052,.009,IVORY)
            self.box(back+Z*.365,.032,.029,.002,STEEL)
        elif self.kind!='road':
            q=back+Z*.376
            for sign in (-1,1):
                self.pipe([back+X*.078*sign,q+X*.073*sign-Y*.162,q+X*.073*sign+Y*.19],.006,RAW,5)
            for k in (-.16,-.07,.014,.11,.185):
                self.ray(q+V((-.074,k,0)),q+V((.074,k,0)),.0058,RAW,5)
            self.ray(q+Y*.19,seat,.008,STEEL)

    def build(self):
        paint=self.paint
        radius= .216 if self.el else (.318 if self.shared else .337)
        half= .553 if self.el else (.521 if self.shared else .542)
        front=V((0,half,radius))
        back=V((0,-half,radius))
        crank=V((0,-.113,.283))
        seat=V((0,-.231,.696))
        head=V((0,half-.026,.716))
        handle=.995 if self.el else (.98 if self.shared else u(.91,1.016))
        self.wheel(back,radius,False)
        if self.el:
            self.bead((0,-.312,.422),(.188,.347,.172),paint,12,.46)
            self.bead((0,-.319,.534),(.188,.341,.044),IRON,14,.43)
            self.bead((0,-.342,.383),(.189,.293,.032),IRON,14,.57)
            for sign in (-1,1):
                self.bead((sign*.183,-.34,.422),(.009,.177,.012),CHROME,9,.56,-.145)
                self.bead((sign*.174,-.52,.49),(.015,.063,.026),AMBER,8)
                self.ray((.082*sign,-.523,.16),(.089*sign,-.53,.447),.025,IRON,8)
                self.ray((.091*sign,-.536,.179),(.093*sign,-.54,.275),.028,RAW,8)
                self.bead((sign*.124,.386,.591),(.023,.088,.162),IRON,10,.52,-.187)
                self.bead((sign*.138,.383,.606),(.012,.066,.122),paint,10,.52,-.187)
                self.bead((sign*.081,.508,.654),(.033,.019,.031),AMBER,9)
            self.bead((0,-.183,.364),(.143,.117,.194),IRON,10,.36)
            self.bead((0,-.278,.595),(.179,.306,.071),CARAMEL if paint==IVORY else SADDLE,12,.44)
            self.bead((0,-.588,.617),(.154,.142,.057),SADDLE,10,.47)
            self.bead((0,-.628,.549),(.132,.051,.056),RED,10)
            self.box((0,-.684,.42),.211,.023,.105,IVORY,-.17)
            self.box((0,-.701,.418),.106,.008,.035,INDIGO,-.17)
            self.bead((0,.126,.209),(.183,.281,.055),paint,12,.38)
            self.bead((0,.126,.252),(.16,.249,.019),GRIP,10,.38)
            for j in range(6):
                self.ray((-.145,-.041+j*.042,.27),(.145,-.041+j*.042,.27),.004,IRON,5)
            self.bead((0,.393,.501),(.146,.107,.318),paint,12,.47,-.205)
            self.bead((0,.32,.518),(.112,.059,.226),IRON,10,.59,-.205)
            self.bead((0,.494,.587),(.108,.027,.144),IRON,10,.55,-.205)
            self.bead((0,.506,.596),(.089,.021,.13),paint,10,.52,-.205)
            self.bead((0,.531,.653),(.024,.011,.018),CHROME,8)
            for s in (-1,1):
                self.ray(back+X*.069*s,(s*.11,-.268,.35),.027,STEEL)
                self.pipe([(s*.156,-.373,.597),(s*.167,-.57,.697),(s*.166,-.691,.686)],.014,CHROME,6)
            self.ray((-.17,-.695,.685),(.17,-.695,.685),.014,CHROME,6)
            if paint==IVORY:
                self.bead((0,-.675,.828),(.204,.164,.141),IVORY,12,.48)
                self.bead((0,-.675,.827),(.207,.166,.017),IRON,12,.39)
                self.bead((0,-.829,.845),(.148,.023,.038),RED,10,.47)
        else:
            self.running_gear(back,crank,seat)
            self.ray(crank,seat,.024,paint,9)
            self.ray(head-Z*.036,head+Z*.155-Y*.035,.027,paint,8)
            self.pipe([crank,crank+Y*.143+Z*.032,head+Z*.037],.034 if self.shared else .023,paint,9)
            if self.shared:
                a,b=crank+Y*.143+Z*.032,head+Z*.037
                for k,length,finish_mat in ((.638,.048,IVORY),(.715,.016,IVORY),(.759,.023,IRON)):
                    self.ray(a.lerp(b,k),a.lerp(b,k+length),.0345,finish_mat,10)
            if self.kind=='road':
                self.ray(seat,head+Z*.098,.019,paint,8)
            elif not self.shared or paint==LEMON:
                self.pipe([seat-Z*.186,seat-Z*.211+Y*.197,head+Z*.111],.012,paint,7)
            ht=u(.109,.203)
            top=seat+Z*ht-Y*.043
            self.ray(seat,top,.015,CHROME,7)
            self.ray(seat,seat+Z*.031-Y*.009,.029,IRON,8)
            saddle= CARAMEL if self.paint in (IVORY,OLIVE) else SADDLE
            self.saddle(top,saddle)
            self.box(top-Y*.119,.057,.022,.03,RED)
        self.pipe([back+Y*.142-X*.051,back+Y*.176-X*.113-Z*.038,
                   V((-.24,-.406,.001))],.009,STEEL,5)
        self.box((-.24,-.406,.001),.033,.046,.009,IRON)
        self.steering= (head,Matrix.Rotation(self.az,3,'Z'))
        self.wheel(front,radius,True)
        for sign in (-1,1):
            self.pipe([front+X*.052*sign,front+X*.054*sign+Z*.141,
                       head+X*.039*sign-Z*.09,head],.021 if self.el else .013,paint,7)
        self.cockpit(half,handle,front)
        self.steering=None

    def attach(self,col,x,y):
        self.build()
        rot=Matrix.Rotation(self.drift,3,'Z')@Matrix.Rotation(self.lean,3,'Y')
        points=[rot@p for p in self.pts]
        height=min(v.z for v in points)
        # Kickstand ends on the same surface as the two tyre contact patches.
        for v in points:
            if v.x < -.184 and v.z<.055:
                v.z=max(0.,v.z-height)
            if v.z<.001:
                v.z=0.
        mesh=bpy.data.meshes.new(self.name)
        mesh.from_pydata(points,[],self.faces)
        slots=list(dict.fromkeys(self.styles))
        for m in slots:
            mesh.materials.append(m)
        mesh.polygons.foreach_set('material_index',[slots.index(m) for m in self.styles])
        mesh.polygons.foreach_set('use_smooth',self.smooth)
        mesh.update()
        obj=bpy.data.objects.new(self.name,mesh)
        col.objects.link(obj)
        obj.location=x,y,0.
        obj['vehicle']=self.kind
        return sum(len(f)-2 for f in self.faces)


for key,rows in [
    ('row_a',[(CYAN,'hire'),(LEMON,'hire'),(INDIGO,'road'),(BLUE,'hire'),(LEMON,'hire'),
              (IVORY,'town'),(CYAN,'hire'),(ORANGE,'hire')]),
    ('row_b',[(BLUE,'hire'),(RUBY,'electric'),(OLIVE,'town'),(CYAN,'hire'),(LEMON,'hire'),
              (IVORY,'electric'),(INDIGO,'road')])]:
    col=bpy.data.collections.new('BNU • Bicycle bay • '+key)
    ASSETS[key]=col
    tris=0
    gap=.698 if key=='row_a' else .758
    for i,(color,kind) in enumerate(rows):
        bike=Bike('Parked • '+key+' • %02d '%(i+1)+kind,color,kind)
        tris+=bike.attach(col,(i-(len(rows)-1)*.5)*gap+u(-.034,.034),u(-.119,.117))
    bounds=[v.co+o.location for o in col.objects for v in o.data.vertices]
    lo=V([min(p[k] for p in bounds) for k in range(3)])
    hi=V([max(p[k] for p in bounds) for k in range(3)])
    for o in col.objects:
        o.location.x-=(lo.x+hi.x)*.5
        o.location.y-=(lo.y+hi.y)*.5
    SIZES[key]=tuple(hi-lo)
    TRIS[key]=tris
    col['triangles']=tris
