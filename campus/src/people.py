"""Pedestrians for distant campus views. Unlinked collections face +Y.

For a character k, animate its instance in local Y by
SPEED[k] * (frame - origin_frame) / fps. All poses are baked into native
Blender shape keys with a looping evaluation curve, so nothing runs on load.
"""
import bpy
import math
from math import sin,cos,tau,pi,sqrt
from mathutils import Vector as V, Matrix as M


ASSETS, SPEED, SIZES, TRIS = {}, {}, {}, {}
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
FPS=float(globals().get('PEOPLE_FPS',24.))


def mx(angle): return M.Rotation(angle,3,'X')
def my(angle): return M.Rotation(angle,3,'Y')
def mz(angle): return M.Rotation(angle,3,'Z')


def fabric(name,color,rough=.76):
    m=bpy.data.materials.new("Students | "+name)
    m.use_nodes=True
    m.diffuse_color=(*color,1.)
    m.roughness=rough
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1.)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Specular IOR Level'].default_value=.29
    if rough>.71:
        p.inputs['Sheen Weight'].default_value=.09
    return m


NAVY=fabric('Navy cotton',(.025,.046,.087))
SAGE=fabric('Faded sage',(.139,.202,.156))
STONE=fabric('Ash melange',(.442,.443,.394))
CHINO=fabric('Canvas trousers',(.261,.244,.197))
DENIM=fabric('Washed indigo',(.053,.092,.142))
CHARCOAL=fabric('Charcoal twill',(.028,.027,.031))
BLACK=fabric('Webbing and zip',(.013,.014,.018),.58)
BAG=fabric('Dark Oxford cloth',(.019,.028,.038))
PACK=fabric('Sand Oxford cloth',(.335,.31,.243))
CORD=fabric('Wine Oxford cloth',(.112,.018,.027))
PIPING=fabric('Dark trim',(.058,.055,.052),.59)
WHITE=fabric('Washed white',(.722,.712,.641))
RUBBER=fabric('Shoe sole',(.572,.564,.537),.52)
TONES=[fabric('Warm skin %d'%i,c,.53) for i,c in enumerate([
    (.446,.227,.125),(.594,.334,.222),(.511,.258,.141)])]
HAIR=fabric('Dark hair',(.012,.009,.008),.64)
HAIR2=fabric('Dark brown hair',(.031,.019,.015),.63)
EYE=fabric('Brows and eyes',(.038,.015,.012),.54)
LIPS=fabric('Mouth',(.224,.067,.042),.57)
STEEL=fabric('Brushed buckle',(.24,.262,.28),.36)


def smooth(t):
    t=max(0.,min(t,1.))
    return t*t*(3-2*t)


def round_power(x,g):
    return math.copysign(abs(x)**g,x)


class Figure:
    def __init__(self,h,variant,phase,stride):
        self.coords=[]
        self.faces=[]
        self.mats=[]
        self.h=h
        self.s=h/1.73
        self.i=variant
        self.slim=(1.,.913,.97)[variant]
        self.shirt=(NAVY,SAGE,STONE)[variant]
        self.pants=(CHINO,CHARCOAL,DENIM)[variant]
        self.skin=TONES[variant]
        self.hair=(HAIR,HAIR2,HAIR)[variant]
        self.bag=(BAG,PACK,CORD)[variant]
        self.shoe=(WHITE,STONE,BLACK)[variant]
        self.p=phase
        self.swing=cos(tau*phase)
        self.stride=stride
        self.motion()
        self.torso()
        self.pack()
        self.head()
        for sign in (-1,1):
            self.leg(sign)
            self.arm(sign)

    def join(self,loops,mat,caps=True):
        n=len(loops[0])
        start=len(self.coords)
        for i,loop in enumerate(loops):
            self.coords.extend(loop)
            if i:
                for j in range(n):
                    a=start+n*(i-1)+j
                    b=start+n*(i-1)+(j+1)%n
                    self.faces.append((a,b,b+n,a+n))
                    self.mats.append(mat)
        if caps:
            k=len(self.coords)-n
            self.faces.extend([tuple(reversed(range(start,start+n))),tuple(range(k,k+n))])
            self.mats.extend((mat,mat))

    def profiles(self,make,rows,mat,n=12,power=1.,wrinkle=0.,caps=True):
        loops=[]
        for i,(z,w,d,y) in enumerate(rows):
            loop=[]
            for j in range(n):
                a=j*tau/n
                ripple=wrinkle*(.51*sin(3*a+2*i)+.53*cos(5*a-.91*i))
                loop.append(make((w*round_power(cos(a),power)*(1+ripple),
                                  y+d*round_power(sin(a),power)*(1+.82*ripple),
                                  z+.041*wrinkle*sin(2*a+1.9*i))))
            loops.append(loop)
        self.join(loops,mat,caps)

    def oval(self,pos,r,mat,rot=None,n=9,power=1.):
        rot=M.Identity(3) if rot is None else rot
        self.profiles(lambda v:pos+rot@V(v),
                      [(r[2]*round_power(t,power),r[0]*(1-t*t)**(.5*power),
                        r[1]*(1-t*t)**(.5*power),0) for t in (-.991,-.74,-.25,.25,.74,.991)],
                      mat,n,power)

    def cord(self,points,r,mat,n=5):
        loops=[]
        x=X
        for i,v in enumerate(points):
            t=(points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
            if abs(t.dot(x))>.997:
                x=Y if abs(t.y)<.98 else Z
            y=t.cross(x).normalized()
            x=y.cross(t).normalized()
            width=r if isinstance(r,(int,float)) else r[i]
            if isinstance(width,tuple):
                rx,ry=width
            else:
                rx=ry=width
            loops.append([v+x*(rx*cos(k*tau/n))+y*(ry*sin(k*tau/n)) for k in range(n)])
        self.join(loops,mat)

    def motion(self):
        a=tau*self.p
        self.hips=V((.024*sin(a+.09)*self.s, .009*self.s*sin(2*a-.3),
                     self.h*(.520+.0103*(1-cos(2*a-.61)))))
        self.rot=mz(.122*self.swing)@my(.044*sin(a))
        self.bodyrot=mz(-.124*cos(a+.21))@my(-.035*sin(a))@mx(-.072+.014*sin(2*a))
        self.neck=self.body((0,.012,.54))

    def body(self,p):
        v=V(p)
        v.x*=self.slim
        amount=smooth((p[2]-.018)/.33)
        delta=(self.rot@v).lerp(self.bodyrot@v,amount)
        return self.hips+delta*self.s

    def torso(self):
        b=self.body
        self.profiles(b,[(-.089,.112,.084,-.005),(-.071,.149,.103,-.014),
                         (-.019,.168,.115,-.009),(.047,.148,.091,-.006)],self.pants,14,.86,.033)
        fit=(1.,.98,1.016)[self.i]
        blouse=[(z,w*fit,d*fit,y) for z,w,d,y in
              [(-.046,.204,.154,.0),(-.038,.203,.152,0),(-.023,.198,.147,0),
               (.022,.194,.141,0),(.053,.181,.129,0),(.075,.184,.124,-.003),
               (.108,.172,.114,0),(.165,.173,.117,0),(.216,.169,.122,0),
               (.284,.179,.119,.006),(.342,.192,.124,.012),
               (.392,.204,.123,.008),(.45,.227,.102,.002),(.476,.207,.097,.002),
               (.49,.182,.091,.002),(.516,.096,.079,.013),(.527,.067,.067,.014)]]
        start=len(self.coords)
        self.profiles(b,blouse,self.shirt,20,.77,.045)
        placket=[self.coords[start+20*i+5]+Y*.001 for i in range(1,len(blouse)-1)]
        self.profiles(b,[(.469,.061,.068,.019),(.555,.061,.062,.021),
                         (.622,.057,.064,.024),(.64,.058,.065,.029)],self.skin,11)
        self.profiles(b,[(.505,.113,.09,.016),(.512,.094,.083,.014),
                         (.522,.074,.07,.014)],self.shirt,16)
        # A restrained embroidered chest detail.
        if self.i!=1:
            self.oval(b((-.096,.119,.379)),(.021,.004,.006),WHITE if not self.i else BLACK,self.bodyrot,7,.58)
        if self.i==2:
            self.cord(placket,.0017,PIPING)
            for knot in placket[3::3]:
                self.oval(knot,(.004,.003,.004),WHITE,self.bodyrot,7)

    def pack(self):
        b=self.body
        elevation=.0055*sin(4*pi*self.p-.74)
        def bp(p):
            return b((p[0],p[1],p[2]+elevation))
        self.profiles(bp,[(.049,.107,.051,-.196),(.065,.147,.084,-.181),
                          (.104,.158,.101,-.19),(.21,.158,.092,-.188),
                          (.328,.156,.089,-.183),(.426,.143,.081,-.162),
                          (.464,.119,.057,-.146),(.482,.057,.033,-.133)],
                      self.bag,14,.56,.024)
        self.profiles(bp,[(.076,.107,.032,-.274),(.104,.138,.042,-.271),
                          (.178,.14,.043,-.266),(.215,.135,.038,-.265),
                          (.233,.116,.027,-.264)],self.bag,12,.46)
        self.cord([bp((x,-.305,.192)) for x in (-.116,-.072,.062,.126)],.0038,BLACK)
        self.cord([bp((.098,-.307,.192)),bp((.091,-.318,.153))],.0038,STEEL)
        self.oval(bp((0,-.274,.337)),(.031,.006,.014),WHITE if self.i!=1 else PIPING,
                  self.bodyrot,8,.44)
        self.cord([bp((-.046,-.142,.464)),bp((-.03,-.147,.5)),
                   bp((.031,-.147,.5)),bp((.048,-.142,.46))],.007,BLACK)
        for side in (-1,1):
            points=[bp((side*x,y,z)) for x,y,z in
                    [(.129,-.221,.264),(.114,-.139,.449),(.125,-.071,.496),
                     (.138,.014,.503),(.142,.088,.472),(.143,.109,.394),
                     (.151,.101,.296),(.172,.062,.201),(.174,-.019,.155),(.149,-.164,.107)]]
            self.cord(points,[(.023,.009)]*7+[(.013,.007)]*3,BLACK,8)
            self.cord(points[1:6],[(.028,.011)]*5,self.bag,9)
            self.oval(bp((side*.151,.106,.292)),(.024,.008,.012),STEEL,self.bodyrot,7,.42)
            self.cord([bp((side*.151,-.213,z)) for z in (.095,.227,.347,.418)],.003,BLACK)
        if self.i==0:
            self.oval(bp((-.158,-.194,.205)),(.036,.035,.104),PIPING,self.bodyrot,8,.37)
            self.oval(bp((-.158,-.194,.312)),(.025,.024,.016),BLACK,self.bodyrot,8,.52)

    def head(self):
        a=tau*self.p
        turn=(.063,-.103,.048)[self.i]+.027*sin(a+.46)
        pose=mz(turn)@my(.022*sin(a))@mx(-.111-.018*sin(a*2))
        def head(p):
            q=V(p)
            q.x*=1.069
            q.y*=1.028
            return self.neck+pose@((q+V((0,.008,0)))*self.s)
        self.profiles(head,[(.031,.024,.036,.057),(.047,.053,.067,.036),
                     (.077,.069,.084,.023),(.113,.079,.095,.011),
                     (.154,.081,.097,.006),(.189,.076,.09,.004),
                     (.213,.064,.078,.001),(.231,.043,.053,.002),(.24,.013,.022,0)],
                     self.skin,14,.91)
        for side in (-1,1):
            self.oval(head((.078*side,.003,.106)),(.014,.016,.028),self.skin,pose,7)
            self.oval(head((.034*side,.098,.125)),(.012,.004,.0038),EYE,pose,7,.84)
            self.oval(head((.035*side,.097,.138)),(.017,.003,.0034),self.hair,pose,7,.8)
            if self.i==2:
                self.cord([head((.004*side,.107,.128)),head((.062*side,.1,.129)),
                           head((.082*side,.011,.119))],.0025,BLACK)
                self.cord([head((.013*side,.107,.127)),head((.018*side,.107,.11)),
                           head((.057*side,.103,.11)),head((.062*side,.1,.129))],.0018,BLACK)
        self.oval(head((0,.102,.109)),(.012,.014,.019),self.skin,pose@mx(.264),8)
        self.oval(head((0,.108,.078)),(.019,.003,.0033),LIPS,pose,8)
        # Variable hairline falls behind the ears and across the temples.
        loops=[]
        for k in range(9):
            ring=[]
            for j in range(28):
                t=j*tau/28
                edge=.105+.064*sin(t)+.012*cos(2*t+.5)+.004*sin(5*t+self.i)
                edge+=.016*max(0.,cos(2*t))**2
                if self.i==2:
                    edge-=.007*max(0,sin(t))
                if self.i==1:
                    edge+=.025*max(0,sin(t))
                z=edge+(.252-edge)*k/8
                r=sqrt(max(.006,1.-((z-.129)/.124)**2))*(1+.015*sin(5*t+k))
                r*=.861 if k==0 else (.933 if k==1 else .979)
                ring.append(head((cos(t)*r*.098,sin(t)*r*.122+.0035,z)))
            loops.append(ring)
        self.join(loops,self.hair)
        for j in (-1,1):
            self.cord([head((j*.075,.042,.169)),head((j*.083,.036,.125)),
                       head((j*.081,.029,.095))],[.015,.011,.005],self.hair,6)
        if self.i==1:
            self.oval(head((0,-.11,.142)),(.043,.04,.04),self.hair,pose)
            self.cord([head((.0,-.118,.147)),head((.0,-.159,.116)),
                       head((.016*sin(a),-.177,.042)),head((.039*sin(a),-.188+.01*cos(a),-.041))],
                      [.03,.044,.038,.021],self.hair,9)
        else:
            for j in range(6):
                k=.012*j
                self.cord([head((.039-k,.015,.23)),head((.018-k,.075,.211-.16*k)),
                           head((-.017-k*.69,.101-.42*k,.182-.25*k))],
                          [.014,.02,.003],self.hair,7)

    def foot(self,sign,p):
        s=self.s
        # The heel then the toe are the ground pivots. During flat stance
        # local velocity is exactly minus the global speed of the walker.
        takeoff=.61
        a=(.198*(1-smooth(p/.098))-.568*smooth((p-.424)/.186))
        anchor= -.071 if p<.165 else .188
        y=(.267-p)*self.stride
        lift=0.
        if p>takeoff:
            k=(p-takeoff)/(1-takeoff)
            y+=smooth(k)*self.stride
            a=-.568-.143*sin(pi*k)+.766*smooth((k-.13)/.69)
            anchor=.188 if a<0 else -.071
            lift=.082*sin(pi*k)**1.15
        x=sign*(.081+.021*max(0,sin((p-takeoff)/(1-takeoff)*pi))) if p>takeoff else sign*.081
        base=V((x*s,y+anchor*(1-cos(a))*s,(-anchor*sin(a)+lift)*s))
        footrot=mz(-.062*sign)@mx(a)
        def fp(v): return base+footrot@(V(v)*s)
        # Sole outsole profiles and the laced, sloped upper.
        sole=[(-.071,.024,.014,.016),(-.056,.039,.016,.016),(.022,.041,.017,.018),
              (.095,.048,.017,.018),(.156,.046,.016,.019),(.188,.024,.012,.023)]
        upper=[(-.067,.029,.021,.051),(-.05,.044,.037,.066),(-.011,.047,.039,.067),
               (.042,.048,.035,.063),(.077,.047,.026,.052),(.116,.046,.023,.047),
               (.162,.044,.016,.042),(.186,.023,.011,.035)]
        contact=min(fp((0,y,z-h*round_power(sin(tau*j/10),.71))).z
                    for y,w,h,z in sole for j in range(10))
        base.z+=lift*s-contact
        for profile,m in [(sole,RUBBER),(upper,self.shoe)]:
            self.profiles(lambda v:fp((v[0],v[2],-v[1])),[(y,w,h,-z) for y,w,h,z in profile],
                          m,10,.71)
        for k in range(3):
            self.cord([fp((x,.034+.02*k,.094-.009*k)) for x in (-.031,.031)],.0035,WHITE,5)
        self.cord([fp((.046*sign,.024,.057)),fp((.045*sign,.082,.046)),
                   fp((.04*sign,.122,.051))],.0043,BLACK if self.i!=2 else WHITE)
        return fp((0,0,.076))

    def leg(self,sign):
        p=(self.p+(.5 if sign==-1 else 0))%1.
        hip=self.hips+self.rot@(V((.089*sign*self.slim,0,0))*self.s)
        ankle=self.foot(sign,p)
        v=ankle-hip
        D=v.length
        d=v/D
        a=self.h*.254
        b=self.h*.249
        reach=(a*a-b*b+D*D)/(2*D)
        bend=sqrt(max(.00091,a*a-reach*reach))
        forward=Y+X*.048*sign
        knee=hip+d*reach+(forward-d*forward.dot(d)).normalized()*bend
        # One uninterrupted surface from the thigh through the flexing knee.
        path=[]
        widths=[]
        for k,(t,w,l) in enumerate([
            (-.034,.072,.075),(.084,.078,.086),(.189,.09,.102),(.25,.094,.107),
            (.47,.084,.095),(.67,.078,.089),(.778,.079,.084),
            (.83,.072,.076),(.91,.071,.072),(.989,.073,.076),
            (1.077,.067,.071),(1.14,.071,.069),(1.28,.072,.078),(1.49,.067,.069),
            (1.68,.064,.063),(1.79,.057,.06),(1.84,.066,.063),(1.87,.058,.058),
            (1.915,.064,.064),(1.95,.058,.056),
            (1.99 if self.i!=1 else 1.94,.056,.059)]):
            if self.i==1 and t>1.68:
                t=1.68+(t-1.68)*.827
                if k==20:
                    t=1.935
            v=hip+(knee-hip)*t if t<=1 else knee+(ankle-knee)*(t-1)
            path.append(v)
            widths.append((w*self.s*self.slim,l*self.s*(.909 if self.i==1 else 1.)))
        upper=len(self.coords)
        self.drape(path,widths,self.pants,14,.079)
        # In high flexion, compress the cloth immediately under the T-shirt.
        for k in range(upper,upper+14*4):
            local=(self.rot.transposed()@(self.coords[k]-self.hips))/self.s
            falloff=smooth((local.z+.105)/.051)
            radius=((abs(local.x)/(.181*self.slim))**2.5+(abs(local.y)/.132)**2.5)**.4
            if radius>1. and falloff:
                q=1.-falloff*(1.-1./radius)
                local.x*=q
                local.y*=q
                self.coords[k]=self.hips+self.rot@(local*self.s)
        self.cord([ankle,ankle.lerp(knee,.15)],.038*self.s,WHITE,8)

    def drape(self,centers,widths,mat,n,factor):
        loops=[]
        for i,p in enumerate(centers):
            t=(centers[min(i+1,len(centers)-1)]-centers[max(0,i-1)]).normalized()
            y=t.cross(X).normalized()
            x=y.cross(t)
            loop=[]
            for j in range(n):
                angle=tau*j/n
                shake=factor*(.53*sin(4*angle+2*i)+.81*cos(3*angle-1.27*i))
                radial=x*(widths[i][0]*cos(angle))+y*(widths[i][1]*sin(angle))
                loop.append(p+radial*(1+shake)+t*(shake*.058))
            loops.append(loop)
        self.join(loops,mat)

    def arm(self,sign):
        s=self.s
        shoulder=self.body((.195*sign,.007,.433))
        theta=-sign*(.337,.249,.319)[self.i]*cos(tau*self.p+.075)-.088
        flex=.243+.215*max(0,-sign*self.swing)+(.051 if self.i==1 else 0.)
        elbow=shoulder+mx(theta)@V((.056*sign,0,-.298))*s
        wrist=elbow+mx(theta+flex)@V((-.026*sign,0,-.249))*s
        sleeve=[(-.149,.031),(-.102,.052),(.044,.075),(.25,.074),(.438,.071),
                (.637,.074),(.686,.073),(.711,.073)]
        self.drape([shoulder+(elbow-shoulder)*t for t,width in sleeve],
                   [(width*s*self.slim,width*s) for t,width in sleeve],self.shirt,11,.054)
        self.cord([shoulder.lerp(elbow,.58),elbow,elbow.lerp(wrist,.31),
                   elbow.lerp(wrist,.67),wrist],[r*s*self.slim for r in [.049,.042,.043,.033,.026]],self.skin,9)
        if sign<0 and self.i!=1:
            self.cord([wrist.lerp(elbow,.064),wrist.lerp(elbow,.151)],.032*s,BLACK,9)
            self.oval(wrist.lerp(elbow,.11)-X*.032,(.008,.021,.019),PIPING,n=7,power=.52)
        handrot=mx(theta+.73*flex)@mz(.153*sign)
        def hand(v): return wrist+handrot@(V(v)*s)
        self.oval(hand((0,0,-.053)),(.024*s,.04*s,.068*s),self.skin,handrot,8,.78)
        self.oval(hand((-.012*sign,.032,-.047)),(.016*s,.016*s,.041*s),self.skin,
                  handrot@mx(.184),7)
        for i in range(4):
            self.oval(hand((-.007*sign,(i-1.5)*.016,-.111+.006*abs(i-1.5))),
                      (.013*s,.01*s,.036*s),self.skin,handrot@my(.345*sign),6)


def walker(name,variant,height,frames,speed,offset):
    col=bpy.data.collections.new("BNU • Walker • "+name)
    stride=speed*frames/FPS
    for j in range(frames+1):
        pose=Figure(height,variant,((j+offset)%frames)/frames,stride)
        if j==0:
            mesh=bpy.data.meshes.new("Footfall • "+name)
            mesh.from_pydata(pose.coords,[],pose.faces)
            slots=list(dict.fromkeys(pose.mats))
            for m in slots:
                mesh.materials.append(m)
            mesh.polygons.foreach_set('material_index',[slots.index(m) for m in pose.mats])
            mesh.polygons.foreach_set('use_smooth',[True]*len(pose.faces))
            mesh.update()
            ob=bpy.data.objects.new('BNU | Walker | '+name,mesh)
            col.objects.link(ob)
            ob.shape_key_add(name='Walk • 00',from_mix=False)
            keys=mesh.shape_keys
            keys.name='Footfall • '+name
            keys.use_relative=False
            ob['speed_m_s']=speed
            ob['stride_m']=stride
            ob['stride_frames']=frames
            TRIS[name]=sum(len(f)-2 for f in pose.faces)
        else:
            shape=ob.shape_key_add(name='Walk • %02d'%j,from_mix=False)
            shape.interpolation='KEY_LINEAR'
            shape.data.foreach_set("co",[v for p in pose.coords for v in p])
    for f,t in [(1,0.),(frames+1,shape.frame)]:
        keys.eval_time=t
        keys.keyframe_insert('eval_time',frame=f)
    action=keys.animation_data.action
    action.name='BNU | Gait | '+name
    for curve in action.layers[0].strips[0].channelbags[0].fcurves:
        for pt in curve.keyframe_points:
            pt.interpolation='LINEAR'
        curve.modifiers.new('CYCLES')
    keys.eval_time=0
    mesh.update()
    ASSETS[name]=col
    SPEED[name]=speed
    SIZES[name]=height


for k,i,h,cycle,speed,offset in [
        ('navy',0,1.784,25,1.344,0),('sage',1,1.646,26,1.159,7),
        ('stone',2,1.736,23,1.386,17)]:
    walker(k,i,h,round(cycle*FPS/24),speed,round(offset*FPS/24))
