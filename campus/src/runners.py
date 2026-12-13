"""Two runners on the home straight, a self-contained animated mesh per athlete.

The local Y axis points backwards, +X to the athlete's left. Absolute shape
keys store a full left/right stride. Their clock is driven by distance along
the track, including the deceleration to wait for the second runner.
"""
from base import *

V=Vector
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
F=-Y
def rx(a): return Matrix.Rotation(a,3,'X')
def rz(a): return Matrix.Rotation(a,3,'Z')
def v(x=0,f=0,z=0):return V((x,-f,z))
def smooth(u):
    u=max(0,min(1,u))
    return u*u*(3-2*u)

SURFACE=.061
H=(1.80,1.656)
STRIDE=(2.219,2.081)
OFFSET=(.043,.418)
SAMPLES=50
FPS=24

def position(frame,k=0):
    """World space root for the near pacer (0) or the learner (1)."""
    t=(frame-721.)/FPS
    lead=1.18-1.068*smooth((t-.58)/4.54)
    if k==0:
        return V((-467.55-.095*smooth(t/5.2)+.019*sin(1.37*t),389-3*t-lead+.052*sin(1.64*t),SURFACE))
    return V((-468.77+.042*sin(.83*t-.24),389-3*t+.064*sin(1.39*t-.43),SURFACE))

def center(frame):
    return (position(frame,0)+position(frame,1))*.5+.917*Z

def _materials(index):
    def mat(name,color,r=.76,m=0,sheen=0):
        b=flat('东操场 | '+name,color,r,m)
        p=b.node_tree.nodes.get('Principled BSDF')
        p.inputs['Sheen Weight'].default_value=sheen
        p.inputs['Specular IOR Level'].default_value=.296
        return b
    return dict(skin=mat('日晒肤色',('c48b6e','dfa883')[index],.58),
                flush=mat('耳、唇',('a26350','bf765f')[index],.60),
                hair=mat('乌发',('171617','231c1c')[index],.5,0,.072),
                glint=mat('发束','332825',.54,0,.068),
                shirt=mat('透气针织',('145594','db5027')[index],.735,0,.087),
                stripe=mat('拼色速干面料',('102e56','af301b')[index],.77,0,.049),
                edge=mat('嵌条',('81beda','ffc971')[index],.66,0,.058),
                shorts=mat('梭织短裤',('151f2d','1f2832')[index],.704,0,.036),
                tight=mat('弹力里衬','16171e',.728),
                sock=mat('毛圈袜','eee9d8',.867,0,.08),
                upper=mat('鞋面网眼',('eae8df','f0eae0')[index],.642),
                midsole=mat('发泡中底','fff9e6',.745),
                shoe=mat('鞋跟环抱支撑',('ce5634','287775')[index],.49),
                rubber=mat('外底橡胶','302d2b',.704),
                black=mat('硅胶表带','171e25',.516),
                watch=mat('表镜','3a5861',.171,.51))

def _smoothcurve(keys,u):
    """Cubic interpolation with periodic endpoint tangents."""
    for i in range(len(keys)-1):
        if u<=keys[i+1][0]:break
    a,b=keys[i],keys[i+1]
    p=keys[i-1] if i>0 else (keys[-2][0]-1,*keys[-2][1:])
    n=keys[i+2] if i+2<len(keys) else (keys[1][0]+1,*keys[1][1:])
    d=b[0]-a[0];t=(u-a[0])/d
    return [a[j]+(b[j]-a[j])*smooth(t)+d*t*(1-t)*(
             (1-t)*(b[j]-p[j])/(b[0]-p[0])-t*(n[j]-a[j])/(n[0]-a[0]))
            for j in range(1,len(a))]

# (offset along foot, plantar offset, half-width, height of the upper)
SOLE=[(-.082,-.072,.015,.061),(-.071,-.089,.034,.077),(-.042,-.092,.043,.084),
      (.006,-.092,.043,.094),(.069,-.088,.043,.081),(.126,-.089,.055,.051),
      (.156,-.088,.057,.042),(.187,-.083,.051,.035),(.207,-.074,.035,.029),
      (.217,-.063,.014,.022)]

class _Pose:
    """Ring lofts with shared joint cross-sections and shaped cloth seams."""
    def __init__(self,phase,k,mats,first):
        self.p=phase%1.;self.k=k;self.m=mats;self.g=Geo('stride',None)
        self.first=first
        self.slim=(1.,.91)[k]
        self.swing=cos(tau*(phase+.052));self.turn=.106*self.swing
        self.bob=cos(2*tau*(phase-.171))
        self.hip=v(.016*sin(tau*(phase+.078)),.006*sin(2*tau*phase),.905-.036*self.bob)
        self.leg(-1);self.leg(1)
        self.torso();self.arm(-1);self.arm(1);self.head()

    def mesh(self,q,faces,m):
        if self.first:
            self.g.mesh(q,faces,self.m[m],True)
        else:self.g.v.extend(q)

    def join(self,rings,m,caps=True):
        n=len(rings[0]);l=len(rings)
        faces=[]
        if self.first:
            faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)
                   for i in range(l-1) for j in range(n)]
            if caps:faces.extend([tuple(reversed(range(n))),tuple(range(n*(l-1),n*l))])
        self.mesh([p for section in rings for p in section],faces,m)

    def loft(self,sections,m,n=14,ruffle=0,caps=True):
        """A sweep with its +X reference projected into each normal plane."""
        rings=[]
        for j,(c,w,d,*opt) in enumerate(sections):
            axial=(opt[0] if opt else (sections[min(j+1,len(sections)-1)][0]-
                                    sections[max(0,j-1)][0])).normalized()
            a=axial.cross(X if abs(axial.x)<.9 else Y).normalized()
            b=a.cross(axial)
            ring=[]
            for i in range(n):
                t=tau*i/n
                r=1+ruffle*(.024*sin(6*t+j*.67)+.018*sin(4*t-j*.3+tau*self.p))
                ring.append(c+r*(b*(w*cos(t))+a*(d*sin(t))))
            rings.append(ring)
        self.join(rings,m,caps)

    def ball(self,c,shape,m,R=None,n=12,l=7):
        R=R or Matrix.Identity(3)
        a,b,d=[R@axis*r for axis,r in zip((X,Y,Z),shape)]
        self.join([[c+sin(u)*d+cos(u)*(cos(tau*j/n)*a+sin(tau*j/n)*b)
                    for j in range(n)] for u in [-1.493+2.986*i/l for i in range(l+1)]],m)

    def cord(self,points,r,m,n=6):
        self.loft([(pt,r,r) for pt in points],m,n)

    @staticmethod
    def joint(a,b,c,w,d):
        """Continuous outside contour even at maximum flexion."""
        seq=[]
        for i in range(7):
            t=i/6
            q=a.lerp(b,t).lerp(b.lerp(c,t),t)
            axis=(b-a).lerp(c-b,t)
            seq.append((q,w,d,axis))
        return seq

    def shoe(self,ankle,rot,s):
        def pt(x,f,z):return ankle+rot@v(x,f,z)
        # Section axis goes heel to toe. In its plane X cross Z is forward.
        for low,high,tint,dilate in [(0,.006,'rubber',.95),(.005,.033,'midsole',1.03),
                                    (.031,.042,'shoe',1.01)]:
            self.join([[pt(w*dilate*xx,f,z+low+(high-low)*zz) for xx,zz in
                        [(-.94,0),(.94,0),(1,.23),(.98,.88),(.89,1),(-.89,1),(-1,.87),(-1,.21)]]
                        for f,z,w,h in SOLE],tint)
        # A varying last, heel cup, quarter and mesh vamps.
        self.join([[pt(.962*w*cos(t),f,z+.033+h*max(-.04,sin(t))) for t in
                    [tau*i/18 for i in range(18)]] for f,z,w,h in SOLE],'upper')
        self.loft([(pt(0,-.01,-.026),.044,.057,rot@Z),
                   (pt(0,-.011,.021),.041,.046,rot@Z),
                   (pt(0,-.014,.038),.038,.041,rot@Z)],'shoe',14)
        for side in (-1,1):
            for j in range(2):
                self.cord([pt(side*.043,.012+j*.026,-.038),
                           pt(side*.046,.058+j*.026,-.016),
                           pt(side*.045,.079+j*.026,.004)],.0048,'shoe',5)
        for j in range(5):
            f=.046+j*.014
            self.cord([pt(-.016,f-.003,.036-(f-.046)*.57),
                       pt(0,f+.006,.042-(f-.046)*.57),
                       pt(.016,f+.003,.036-(f-.046)*.57)],.0027,'sock',5)
        for f,z,w,h in SOLE[2:8]:
            self.cord([pt(-.58*w,f-.006,z+.002),pt(.01,f+.006,z+.002),pt(.7*w,f-.006,z+.002)],.003,'rubber',5)

    def leg(self,s):
        u=(self.p+(0 if s==1 else .5))%1
        sn=self.slim
        stride=STRIDE[self.k]/(H[self.k]/1.77)
        # Forward travel of the ankle in body coordinates during stance.
        start=.151*stride;heel=start-.34*stride
        f,lift,pitch=_smoothcurve([
            (0,start-.012,0,8),(.055,start-.055*stride,0,1),(.14,start-.14*stride,0,0),
            (.226,start-.226*stride,0,-2),(.29,start-.29*stride,0,-16),
            (.34,heel+.08,0,-35),(.409,heel-.063,.084,-55),(.51,-.532,.286,-63),
            (.6,-.328,.330 ,-57),(.702,-.013,.259,-38),(.806,.269,.163,-17),
            (.883,.391,.078,1),(.946,start+.079,.024,10),(1,start-.012,0,8)],u)
        if u<.34:
            # Rotate about the planted heel or ball of the foot.
            pivot=.156 if pitch<0 else -.042
            f=start-u*stride+pivot*(1-cos(radians(pitch)))-.088*sin(radians(pitch))
            lift=0
        footrot=rz(s*.052)@rx(-radians(pitch))
        sole_level=min((footrot@v(0,fo,zo)).z for fo,zo,w,h in SOLE)
        ankle=v(s*(.065+.026*sin(pi*max(0,u-.34)/.66)),f,max(0,lift)-sole_level+.0005)
        hip=self.hip+v(s*.088,s*.029*self.swing,0)
        # Analytic two-bone leg with a patella biased towards the outside.
        line=ankle-hip
        pole=v(.068*s,1,0)
        axis=line.normalized();bend=(pole-pole.dot(axis)*axis).normalized()
        knee=(ankle+hip)*.5+sqrt(max(.00006,.461**2-line.length_squared*.25))*bend
        tibia=(knee-ankle).normalized();femur=(hip-knee).normalized()
        def shin(a):return ankle.lerp(knee,a)
        def thigh(a):return knee.lerp(hip,a)
        low=.519 if not self.k else .631
        self.loft([(p,x*sn,d*sn,ax) for p,x,d,ax in [
            (shin(.01),.033,.036,tibia),(shin(.16),.032,.037,tibia),
            (shin(.32)-F*.004,.038,.045,tibia),(shin(.49)-F*.012,.049,.059,tibia),
            (shin(.614)-F*.014,.056,.065,tibia),(shin(.704)-F*.011,.056,.065,tibia),
            (shin(.782)-F*.004,.052,.059,tibia),
            *self.joint(shin(.84),knee+F*.008,thigh(.16),.053,.058),
            (thigh(.241),.062,.069,femur),(thigh(.326)+F*.005,.068,.078,femur),
            (thigh(low-.069)+F*.005,.075,.089,femur),(thigh(low+.013),.069,.08,femur),
            (thigh(low+.061),.045,.06,femur)]],'skin',16)
        shoes=len(self.g.v)
        self.shoe(ankle,footrot,s)
        pad=max(0,lift)+.00034-min(q.z for q in self.g.v[shoes:])
        for q in self.g.v[shoes:]: q.z+=pad
        sock=.26 if self.k==0 else .184
        self.loft([(shin(a),r,r*1.17,tibia) for a,r in
                   [(-.025,.036),(.08,.036),(.15,.034),(sock,.039),(sock+.027,.038)]],'sock',16,.47)
        for a in [sock-.017,sock-.054]:
            self.loft([(shin(a+t),.0396,.046,tibia) for t in [0,.013]],'stripe',16,0,False)
        # Compression layer under a wider fluttering short hem.
        self.loft([(thigh(a),r*sn,r*1.2*sn,femur) for a,r in
                  [(low-.061,.081),(low+.018,.083),(low+.071,.067)]],'tight',16)
        radii=[(low,.096,.111),(low+.038,.098,.113),(.74 if self.k else .676,.096,.119),
               (.86,.093,.123),(.968,.09,.119),(1.053,.081,.107)]
        def pt(a):
            return thigh(a).lerp(self.hip+v(.064*s,0,.022),smooth((a-.781)/.285))
        self.loft([(pt(a),w*sn,d*sn,femur.lerp(Z,smooth((a-.75)/.249)))
                    for a,w,d in radii],'shorts',20,1.4)
        self.loft([(pt(a),.097*sn,.112*sn,femur) for a in [low-.002,low+.021]],'edge',20,.95,False)
        self.cord([pt(a)+s*X*(w*sn+.001)+Y*.006 for a,w,d in radii[:-1]],.005,'edge')

    def torso(self):
        k=self.k;sn=self.slim
        self.pelvis=rz(-self.turn*1.37)
        self.chest=rz(self.turn*1.74)
        self.lean=.149+.021*sin(2*tau*self.p)
        self.C=lambda h:self.hip+v(-h*.037*sin(tau*(self.p-.19)),self.lean*h,h)
        self.loft([(self.C(h)+Y*.011,w*sn,d*sn,Z) for h,w,d in
                   [(-.124,.089,.064),(-.081,.149,.11),(-.022,.169,.132),(.025,.159,.124),
                    (.064,.134,.096),(.089,.121,.08)]],'shorts',22,.73)
        out=[]
        # Structured surface folds with a phase delay from shoulders to hem.
        profile=[(.006,.192,.155),(.017,.19,.153),(.061,.181,.138),(.106,.168,.123),
                 (.134,.161,.12),(.165,.16,.119),(.194,.16,.117),(.223,.158,.118),
                 (.255,.16,.119),(.282,.163,.12),(.316,.17,.122),(.348,.175,.127),
                 (.379,.181,.132),(.415,.185,.133),(.449,.191,.126),(.478,.194,.115),
                 (.505,.189,.105),(.532,.154,.093),(.558,.093,.076),(.566,.079,.071)]
        for h,w,d in profile:
            rot=rz((-1.18+2.92*smooth(h/.51))*self.turn)
            row=[]
            for i in range(36):
                t=tau*i/36
                wind=(1-smooth(h/.52))
                amp=.36+.64*wind
                ripple=(.0052*sin(9*t+h*7+.52*cos(tau*self.p))+
                        .0049*sin(5*t-h*16+1.9)+.0061*sin(65*h+3*t+.3*sin(2*tau*self.p)))*amp
                up=.003*sin(t*3+h*21)+.013*wind*sin(2*tau*self.p-3*h+t)
                back=.011*wind*(1+.36*sin(2*tau*self.p-3*h))
                row.append(self.C(h)+rot@V(((w*sn+ripple)*cos(t),(d*sn+ripple)*sin(t)+back,up)))
            out.append(row)
        self.join(out,'shirt')
        for i in [0,18]:
            self.cord([r[i] for r in out[:16]],.0045,'stripe')
            self.cord([r[i+1] for r in out[:16]],.002,'edge',5)
        for row in [0,-1]:
            self.cord(out[row]+[out[row][0]],.004,'stripe')
        # Reflective ticks curving over the upper back without a texture.
        for a,b in [(5,8),(9,10),(11,14)]:
            self.cord([p+Y*.002 for p in out[15][a:b+1]],.005,'edge')
        self.loft([(self.C(h),w*sn,d*sn,Z) for h,w,d in
                   [(.515,.077,.076),(.574,.064,.062),(.621,.057,.061),(.691,.065,.065)]],'skin',18)

    def arm(self,s):
        k=self.k;sn=self.slim
        a=tau*(self.p+(.03 if k else .047))
        swing=cos(a)*s
        theta=radians(-15.3-32*swing)
        fore=radians(16.5-36.5*swing+3*sin(a)*s)
        shoulder=self.C(.479)+self.chest@v(s*.183*sn,0,.008*s*sin(a))
        elbow=shoulder+self.chest@v(s*.051,.296*sin(theta),-.296*cos(theta))
        wrist=elbow+self.chest@v(-s*(.039-.049*swing),.25*cos(fore),.25*sin(fore))
        def arm(x):return shoulder.lerp(elbow,x)
        def lower(x):return elbow.lerp(wrist,x)
        upper=(elbow-shoulder).normalized()
        direction=(wrist-elbow).normalized()
        self.loft([(p,w*sn,d*sn,n) for p,w,d,n in
                   [(arm(.25),.054,.055,upper),(arm(.49),.05,.056,upper),(arm(.62),.047,.054,upper),
                    (arm(.76),.04,.046,upper),
                    *self.joint(arm(.821),elbow,lower(.213),.036,.039),
                    (lower(.274),.039,.045,direction),(lower(.395),.038,.042,direction),
                    (lower(.559),.034,.037,direction),(lower(.78),.029,.03,direction),
                    (wrist,.026,.029,direction),(lower(1.08),.025,.028,direction)]],'skin',14)
        self.loft([(p,w*sn,d*sn,n) for p,w,d,n in [
                    (arm(-.133)-X*s*.028,.046,.054,upper),(arm(-.068)-X*s*.011,.065,.067,upper),
                    (arm(.05),.072,.075,upper),(arm(.219),.069,.077,upper),
                    (arm(.377),.063,.074,upper),(arm(.515),.064,.073,upper)]],'shirt',18,.9)
        self.loft([(arm(a),.065*sn,.074*sn,upper) for a in [.474,.521]],'stripe',18,.91,False)
        self.loft([(arm(a),.066*sn,.075*sn,upper) for a in [.475,.492]],'edge',18,.5,False)
        if s==1 and not k:
            self.loft([(lower(a),.031,.033,direction) for a in [.831,.933]],'black',14)
            self.ball(lower(.88)+X*.031,(.007,.021,.021),'watch',n=12)
        R=self.chest@rx(-fore)@rz(-s*.19)
        def hand(x,f,z):return wrist+R@v(s*x*sn,f*sn,z*sn)
        self.ball(hand(.004,.048,0),(.033*sn,.067*sn,.043*sn),'skin',R)
        for j in range(4):
            h=.031-.02*j
            self.ball(hand(-.008,.103-.005*j,h),(.032*sn,.028*sn,.012*sn),'skin',R,8,5)
        self.ball(hand(-.023,.069,.033),(.018*sn,.043*sn,.017*sn),'skin',R@rz(-s*.27),9)

    def head(self):
        k=self.k
        rot=rz(.038*sin(tau*self.p)+(.072 if k==0 else -.023))@rx(.004+.028*self.bob)
        origin=self.C(.714)+v(0,.029,.001)
        def pt(x,f,z):return origin+rot@v(x,f,z)
        # Jaw, cheekbones, temples and crown.
        self.join([[pt(w*cos(tau*i/20),f-d*sin(tau*i/20),z) for i in range(20)] for z,f,w,d in [
                 (-.113,.052,.024,.032),(-.096,.035,.048,.061),(-.072,.019,.064,.076),
                 (-.041,.009,.074,.088),(-.013,.004,.078,.091),(.016,0,.078,.096),
                 (.054,-.004,.077,.095),(.084,-.005,.069,.085),(.109,-.008,.046,.056)]],'skin')
        self.ball(pt(0,.092,-.036),(.014,.018,.024),'skin',rot@rx(-.21),10)
        self.cord([pt(-.018,.091,-.065),pt(0,.094,-.066),pt(.018,.091,-.065)],.002,'flush')
        for s in [-1,1]:
            self.ball(pt(s*.074,-.01,-.024),(.012,.018,.029),'skin',rot,9)
            self.ball(pt(s*.081,-.008,-.022),(.005,.011,.02),'flush',rot,8)
            self.cord([pt(s*.018,.092,-.014),pt(s*.033,.087,-.012),pt(s*.048,.078,-.014)],.0024,'hair')
            self.cord([pt(s*.017,.093,.003),pt(s*.038,.087,.009),pt(s*.056,.074,.004)],.004,'hair')
        # Scalp spans the back of the skull down to the nape.
        cap=[]
        for i in range(10):
            row=[]
            for j in range(28):
                t=tau*j/28
                angle0=-.36-.72*sin(t)+.07*sin(11*t)
                theta=angle0+(1.496-angle0)*i/9
                rough=1+.027*sin(9*t+i*.58)+.014*cos(6*t-i*1.15)
                row.append(pt(.088*rough*cos(theta)*cos(t),-.01-.107*rough*cos(theta)*sin(t),
                              .016+.121*sin(theta)*rough))
            cap.append(row)
        self.join(cap,'hair')
        for j in [0,3,5,8,12,14,19]:
            self.cord([r[j] for r in cap[1:9]],.0023,'glint',4)
        if not k:
            # Mesh-panel visor with an adjustable rear band.
            crown=[]
            for i in range(8):
                theta=i*1.492/7
                crown.append([pt(.096*cos(t)*cos(theta),-.006-.12*sin(t)*cos(theta),
                                 .032+.124*sin(theta)-.013*sin(t)*cos(theta))
                              for t in [j*tau/32 for j in range(32)]])
            self.join(crown,'upper')
            self.cord(crown[0]+[crown[0][0]],.0045,'stripe')
            for i in range(0,32,4):self.cord([q[i] for q in crown],.0018,'sock',5)
            self.ball(pt(0,-.007,.155),(.01,.01,.006),'stripe')
            brim=[]
            for j in range(5):
                row=[]
                for i in range(19):
                    x=(i-9)/9
                    row.append(pt(.084*x,.048+(.064+.017*j)*sqrt(1-.81*x*x),
                                  .043-.028*x*x-.009*j/4))
                brim.append(row)
            self.mesh([q for row in brim for q in row],
                      [(19*j+i,19*j+i+19,19*j+i+20,19*j+i+1) for j in range(4) for i in range(18)],'upper')
            self.cord(brim[-1],.0039,'stripe')
            self.cord([pt(x,-.126+.008*(x/.036)**2,.026) for x in [-.036,0,.036]],.006,'stripe')
        else:
            B=pt(0,-.102,.055)
            self.ball(B,(.041,.035,.038),'hair')
            self.ball(B+Y*.029,(.03,.018,.03),'stripe')
            for i in range(9):
                t=tau*i/9
                curve=[]
                for j in range(8):
                    a=j/7
                    lateral=.055*a*a*sin(tau*(self.p-.27*a))+.019*a*sin(4*a+t)
                    drop=(.226+.024*cos(t))*a**1.42+.048*a*sin(2*tau*(self.p-.163*a)+.077*i)
                    B1=B+V((.022*cos(t)+lateral,.02+.126*a+.015*sin(t)+.022*a*sin(2*tau*self.p),-drop))
                    curve.append((B1,.022-.021*a,.02-.019*a))
                self.loft(curve,'hair' if i!=3 else 'glint',8,.8)

def _linear(action):
    for bag in action.layers[0].strips[0].channelbags:
        for f in bag.fcurves:
            if f.data_path.startswith('hide'):continue
            for pt in f.keyframe_points:pt.interpolation='LINEAR'

def create():
    c=group('体 04 | 再跑一圈')
    for k,name in enumerate(['陪跑 • 藏蓝','跟跑 • 橘红']):
        mats=_materials(k)
        for i in range(SAMPLES+1):
            p=_Pose(i/SAMPLES,k,mats,i==0)
            if i==0:
                p.g.name=name;p.g.c=c;ob=p.g.get()
                ob.scale=(H[k]/1.77,)*3
                ob.shape_key_add(name='支撑 • 00',from_mix=False)
                keys=ob.data.shape_keys
                keys.use_relative=False
                keys.name='步态 • '+name
                ob['stride_m']=STRIDE[k]
            else:
                shape=ob.shape_key_add(name='步态 • %02d'%i,from_mix=False)
                shape.interpolation='KEY_LINEAR'
                shape.data.foreach_set('co',[f for point in p.g.v for f in point])
        # Match the root path at every frame. Use a held endpoint before the
        # phase resets so subframe motion-blur samples cannot jump backwards.
        prev=None;frames={};cuts=[]
        for frame in range(648,1062):
            pt=position(frame,k)
            phase=(389-pt.y)/STRIDE[k]+OFFSET[k]
            if prev is not None and math.floor(phase)>math.floor(prev):
                split=frame-1+(math.floor(phase)-prev)/(phase-prev)
                cuts.append(split)
            prev=phase
            ob.location=pt;ob.keyframe_insert('location',frame=frame)
            frames[frame]=(phase%1)*shape.frame
        for split in cuts:
            if abs(round(split)-split)<.04: frames.pop(round(split),None)
            frames[split-.009]=shape.frame
            frames[split+.009]=0.
        for f,t in sorted(frames.items()):
            keys.eval_time=t;keys.keyframe_insert('eval_time',frame=f)
        for frame,hide in [(644,True),(648,False),(1061,False),(1066,True)]:
            ob.hide_render=hide;ob.keyframe_insert('hide_render',frame=frame)
            ob.hide_viewport=hide;ob.keyframe_insert('hide_viewport',frame=frame)
        _linear(keys.animation_data.action)
        _linear(ob.animation_data.action)
        curve=next(fc for bag in keys.animation_data.action.layers[0].strips[0].channelbags
                   for fc in bag.fcurves if fc.data_path=='eval_time')
        for pt in curve.keyframe_points:
            if pt.co.y>=shape.frame-.0001:pt.interpolation='CONSTANT'
        ob.data.update()
    return c
