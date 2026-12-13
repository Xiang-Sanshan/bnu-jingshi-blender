"""Detached collections of parked vehicles. Metres, origin at ground centre, +X forward."""
from base import Geo, Vector, bpy, flat, sin, cos, pi, tau, sqrt


def _net(g, rings, m, flip=False, close=False):
    """Loft sampled contours without breaking the normal at the longitudinal seam."""
    n=len(rings[0])
    faces=[]
    for k in range(len(rings)-1):
        for j in range(n if close else n-1):
            u,v=k*n+j,k*n+(j+1)%n
            f=(u,u+n,v+n,v)
            faces.append(f[::-1] if flip else f)
    g.mesh([p for ring in rings for p in ring],faces,m,True)


def _line(g, path, r, m, n=5):
    pp=[Vector(p) for p in path]
    rings=[]
    u=None
    for i,p in enumerate(pp):
        tangent=(pp[min(i+1,len(pp)-1)]-pp[max(i-1,0)]).normalized()
        u=(tangent.orthogonal() if u is None else u-tangent*tangent.dot(u)).normalized()
        v=tangent.cross(u)
        rings.append([tuple(p+u*(r*cos(tau*j/n))+v*(r*sin(tau*j/n))) for j in range(n)])
    _net(g,rings,m,True,True)


def _sample(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]


def _oval(g,x,y,z,a,b,c,m,exp=.7,lean=0,n=16):
    def s(v):return (1 if v>=0 else -1)*abs(v)**exp
    path=[]
    for t in _sample(-1.568,1.568,8):
        path.append([(x+lean*s(sin(t))+a*s(cos(t)*cos(tau*j/n)),
                      y+b*s(cos(t)*sin(tau*j/n)),z+c*s(sin(t))) for j in range(n)])
    _net(g,path,m,True,True)
    g.poly(path[0][::-1],m)
    g.poly(path[-1],m)


def _profile(nodes):
    # Shape-preserving Hermite slopes keep the nose and waist free of overshoot.
    slopes=[]
    for i,(x,v) in enumerate(nodes):
        if i==0 or i==len(nodes)-1:
            a,b=(nodes[0],nodes[1]) if i==0 else (nodes[-2],nodes[-1])
            slopes.append((b[1]-a[1])/(b[0]-a[0]))
        else:
            a=(v-nodes[i-1][1])/(x-nodes[i-1][0])
            b=(nodes[i+1][1]-v)/(nodes[i+1][0]-x)
            slopes.append(2*a*b/(a+b) if a*b>0 else 0.)
    def f(x):
        for i,(x1,b) in enumerate(nodes[1:]):
            if x<=x1:
                x0,a=nodes[i]
                t=max(0,(x-x0)/(x1-x0))
                return a+(b-a)*t*t*(3.-2*t)+(x1-x0)*t*(1-t)*(slopes[i]*(1-t)-slopes[i+1]*t)
        return nodes[-1][1]
    return f


def _finish(name,c,roughness,metal=0.,coat=0.,glass=0.):
    m=flat('Cars | '+name,c,roughness,metal,glass)
    shader=m.node_tree.nodes.get('Principled BSDF')
    if coat:
        shader.inputs['Coat Weight'].default_value=coat
        shader.inputs['Coat Roughness'].default_value=.042 if glass else .105
        shader.inputs['Coat IOR'].default_value=1.5
    if glass:
        # Thin glazing with an optical coating. No distortion from a one-sided solid.
        shader.inputs['IOR'].default_value=1.003
    return m


def _materials():
    return dict(
        rubber=_finish('Tyre wall','212222',.59),
        well=_finish('Felt liner','111315',.81),
        trim=_finish('Black EPDM','181b1d',.37),
        steel=_finish('Satin alloy','a5a7a8',.244,.81),
        chrome=_finish('Bright metal','dce0e4',.115,.96),
        rotor=_finish('Brake disc','565857',.47,.72),
        tint=_finish('Rear privacy glass','516771',.056,.04,.97,.88),
        glass=_finish('Solar glass','98b1b6',.042,.03,.98,.94),
        seat=_finish('Cloth','353333',.74),
        red=_finish('Tail lens','9e1014',.143,.41,.88),
        redline=_finish('Reflector','df3530',.18,.31,.92),
        lamp=_finish('Headlight reflector','c9d5db',.125,.55,.93),
        orange=_finish('Indicator','d66920',.18,.63,.85),
        plate=_finish('Registration enamel','1551a3',.34,.26,.48),
        white=_finish('Reflective paint','e5e7e4',.28,.12,.4))


def _vehicle(col,paint,suv,m):
    prefix='CUV' if suv else 'Saloon'
    metal=Geo(prefix+' | Shell, wheel houses and coachwork',col)
    glass=Geo(prefix+' | Glazing and trim',col)
    wheels=Geo(prefix+' | Tyres and machined rims',col)
    cab=Geo(prefix+' | Cabin',col)
    decor=Geo(prefix+' | Lamps and grilles',col)
    rubber,well,trim,steel,chrome=(m[k] for k in ('rubber','well','trim','steel','chrome'))
    L=2.202 if suv else 2.23
    track=.785 if suv else .778
    rim=.223 if suv else .211
    axle=1.326 if suv else 1.333
    r=.348 if suv else .321
    R=r+.046
    sill=.193 if suv else .152
    H=.093 if suv else 0.
    W=.917 if suv else .906
    width=_profile([(-L,.682),(-L+.045,.784),(-L+.14,.865),(-L+.39,W-.004),
                    (-1.30,W),(-.22,W-.016),(1.32,W),(L-.36,W-.005),
                    (L-.16,.867),(L-.045,.78),(L,.641)])
    deck=_profile([(-L,.864+H),(-L+.06,.922+H),(-1.86,.962+H),(-1.15,.971+H),
                   (.26,.921+H),(1.13,.894+H),(1.67,.848+H),(L-.19,.775+H),
                   (L-.045,.735+H),(L,.68+H)])

    def section(x):
        f=abs(abs(x)-axle)
        w,z=width(x),deck(x)
        a=r+sqrt(max(0.,R*R-f*f)) if f<R+1.e-7 else sill
        b=z-.076
        return [(.557,sill),(.584,a-.018),(.951*w,a-.018),(.988*w,a-.002),
                (.996*w,a+.013),(w,a+(b-a)*.21),(.994*w,a+(b-a)*.63),
                (.996*w,b-.011),(w,b),(.989*w,b+.016),
                (.928*w,z-.033),(.786*w,z-.014),(.45*w,z-.004),(0.,z)]

    def side(x,z):
        q=section(x)
        for (u,a),(v,b) in zip(q[3:],q[4:]):
            if z<=b and b>a:
                return u+(v-u)*max(0.,(z-a)/(b-a))
        return q[-1][0]

    xs=set(_sample(-L,L,57))
    arches={}
    for s in (-1,1):
        xs.update(s*(L-d) for d in (.012,.026,.045,.071,.094,.132,.185,.247))
        arches[s]=[s*axle+R*cos(i*pi/26) for i in range(27)]
        xs.update(arches[s])
        xs.update([s*axle+R+.004,s*axle-R-.004])
    xs=sorted(xs)
    rings=[]
    for x in xs:
        q=section(x)
        rings.append([(x,y,z) for y,z in q]+[(x,-y,z) for y,z in q[-2::-1]])
    _net(metal,rings,paint,True,True)
    metal.poly(rings[0][::-1],paint)
    metal.poly(rings[-1],paint)
    metal.box(0,0,sill-.012,2*L-.54,1.21,.029,well)
    for s in (-1,1):
        for k in (-1,1):
            groove=[]
            for t in _sample(0,pi,26):
                row=[]
                for a in (R-.003,R+.011,R+(.041 if suv else .017)):
                    x=k*axle+a*cos(t)
                    z=r+a*sin(t)
                    row.append((x,s*(width(x)+.003),z))
                groove.append(row)
            _net(metal,groove,trim if suv else paint,s<0)
            _net(wheels,[[(x,s*y,z-.014) for y,z in section(x)[1:4]]
                        for x in arches[k]],well,s<0)
        _line(metal,[(x,s*(width(x)*.995),sill+.054)
                     for x in _sample(-axle+R,axle-R,13)],.027 if suv else .012,trim if suv else paint)
        _line(metal,[(x,s*width(x),sill+.086) for x in _sample(-axle+R,axle-R,10)],.006,chrome)

    # Tinted roof glass and curved screen edges share their actual A/C pillar paths.
    xr,xc,xf,xb=(-2.073,-1.57,.379,1.14) if suv else (-1.705,-.914,.272,1.173)
    roof=1.604 if suv else 1.433
    def canopy(t,v):
        if t<1:
            a=t
            x=xr+(xc-xr)*a-.061*sin(pi*a)+(.128-.072*a)*v*v
            h=deck(xr)-.022+(roof-.071-deck(xr)+.022)*a+.052*sin(pi*a)
            w=.838-.151*a+.012*sin(pi*a)
        elif t<=2:
            a=t-1
            x=xc+(xf-xc)*a+(.056-.106*a)*v*v
            h=roof-.071+.018*a+.061*sin(pi*a)
            w=.687+.017*sin(pi*a)
        else:
            a=t-2
            x=xf+(xb-xf)*a-.05*sin(pi*a)-(.05+.104*a)*v*v
            h=roof-.053+(deck(xb)-.024-roof+.053)*a+.043*sin(pi*a)
            w=.687+.151*a+.009*sin(pi*a)
        return (x,w*v,h-.045*v*v-.012*v**6)
    for a,b,n,k in [(0.,.078,2,paint),(.078,.113,1,trim),(.113,.895,9,m['tint']),
                    (.895,.922,1,trim),(.922,1.,2,paint),(1.,2.,13,paint),
                    (2.,2.061,2,paint),(2.061,2.083,1,trim),(2.083,2.913,10,m['glass']),
                    (2.913,2.943,1,trim),(2.943,3.,2,paint)]:
        _net(metal if k==paint else glass,[[canopy(t,v) for v in _sample(-1,1,24)]
                                          for t in _sample(a,b,n)],k)

    def window(a,h,s):
        x0,y0,z0=canopy(h,s)
        x1,y1,z1=canopy(3.-h,s)
        t=sin(a*pi)
        return (x0+(x1-x0)*a,y0+(y1-y0)*a+s*(.017*h+.011*sin(h*pi))*t,
                z0+(z1-z0)*a+.061*t*h)
    for s in (-1,1):
        mid=.52 if suv else .446
        for a,b,n,k in [(0,.064,2,paint),(.064,.077,1,trim),(.077,.21,4,m['tint']),
                        (.21,.225,1,trim),(.225,mid-.03,5,m['tint']),
                        (mid-.03,mid+.031,3,trim),(mid+.031,.938,7,m['glass']),
                        (.938,.949,1,trim),(.949,1.,2,paint)]:
            _net(metal if k==paint else glass,[[window(t,h,s) for h in _sample(0.,1.,10)]
                                              for t in _sample(a,b,n)],k,s>0)
        for h in (.155,.961):
            path=[window(a,h,s) for a in _sample(.06,.95,27)]
            _line(glass,path,.015,trim)
            _line(glass,[(x,y+s*.011,z+.007) for x,y,z in path],.005,chrome)
        _line(metal,[canopy(t,s) for t in _sample(.04,2.96,45)],.018,paint)
        _line(glass,[canopy(t,s*.949) for t in _sample(.076,.921,12)],.012,trim)
        _line(glass,[canopy(t,s*.961) for t in _sample(2.06,2.962,12)],.012,trim)
        if suv:
            rail=[]
            for t in _sample(1.025,1.96,17):
                x,y,z=canopy(t,s*.855)
                rail.append((x,y,z+.02+.035*sin((t-1)*pi)))
            _line(metal,rail,.022,steel,8)
        for u,dx in ((.10,.22),(mid,0.),(.925,-.012)):
            x=window(u,.153,s)[0]
            p=[]
            for t in _sample(0,1,16):
                q=x+dx*(1.-t)**2
                z=sill+.091+(deck(q)-.043-sill-.091)*t
                if z>=section(q)[3][1]:
                    p.append((q,s*(side(q,z)+.002),z))
            _line(metal,p,.0033,trim,4)
        for x in (window(.212,.146,s)[0],window(mid+.086,.146,s)[0]):
            z=deck(x)-.135
            y=s*(side(x,z)+.009)
            _oval(metal,x,y,z,.094,.016,.022,trim,n=10)
            _oval(metal,x,y+s*.012,z+.007,.087,.018,.014,chrome,n=10)
        # Convex, body-coloured mirror with a separate silvered face and indicator.
        x,y,z=window(.888,.30,s)
        metal.rod((x,y,z-.028),(x-.036,s*.943,z+.049),.029,trim,9)
        _oval(metal,x-.038,s*.961,z+.061,.092,.106,.067,paint)
        _oval(decor,x-.117,s*.964,z+.06,.017,.094,.056,trim)
        _oval(decor,x-.131,s*.964,z+.062,.006,.085,.048,chrome)
        _oval(decor,x+.045,s*.967,z+.056,.011,.083,.009,m['lamp'],n=10)
        # Two articulated wipers follow the lower screen.
        points=[canopy(2.873-.05*t,s*(.044+.8*t)) for t in _sample(0,1,8)]
        _line(decor,[(x+.007,y,z+.007) for x,y,z in points],.007,trim)
        # Actual seat backs and head restraints stay visible through the windows.
        for x in (-.867,.058):
            _oval(cab,x,s*.39,.799+H,.104,.248,.285,m['seat'],.54,-.071,n=12)
            _oval(cab,x-.089,s*.39,1.145+H,.073,.146,.10,m['seat'],.54,-.019,n=12)
        _oval(cab,.809,s*.355,.851+H,.218,.371,.072,trim,.51,n=12)
    _line(cab,[(.554+.061*cos(t),.375+.171*sin(t),.942+H+.143*cos(t))
               for t in _sample(0,tau,18)],.017,trim)
    cab.box(-.143,0,.743+H,2.05,1.47,.223,well)
    x,_,z=canopy(1.09,0.)
    _oval(metal,x,0,z+.026,.104,.024,.051,paint,.74,-.046,n=12)

    # Turned tyre and alloy profiles with recessed tread, brake discs and split spokes.
    for k in (-1,1):
        for s in (-1,1):
            def wheelpoint(a,rho,d):
                return (k*axle+rho*cos(a),s*(track+d),r+rho*sin(a))
            def turn(profile,mat,n=36):
                _net(wheels,[[wheelpoint(t,rho,d) for t in _sample(0,tau,n)[:-1]]
                             for d,rho in profile],mat,s<0,True)
            turn([(-.102,rim-.006),(-.111,rim+.034),(-.107,r-.038),(-.097,r-.011),
                  (-.078,r),(-.038,r),(-.035,r-.006),(-.029,r-.006),(-.026,r),
                  (.028,r),(.031,r-.006),(.037,r-.006),(.040,r),(.078,r),
                  (.097,r-.011),(.107,r-.038),(.111,rim+.037),(.105,rim+.009),
                  (.107,rim+.002),(.099,rim-.004),(-.102,rim-.006)],rubber)
            turn([(.101,rim+.001),(.111,rim-.002),(.113,rim-.014),
                  (.105,rim-.018),(.077,rim-.023),(-.084,rim-.023)],steel)
            turn([(.112,rim-.003),(.114,rim-.007),(.114,rim-.011)],chrome)
            for d0,d1,rad,mat,n in [(-.088,.047,rim-.018,well,30),(.047,.058,rim*.81,m['rotor'],30),
                                     (.057,.113,.062,steel,18),(.111,.119,.031,chrome,15)]:
                wheels.rod(wheelpoint(0,0,d0),wheelpoint(0,0,d1),rad,mat,n)
            for a in _sample(.22,tau+.22,5)[:-1]:
                wheels.rod(wheelpoint(a,.043,.111),wheelpoint(a,.043,.117),.007,well,7)
                for off in (-1,1):
                    rib=[]
                    for rho,d,w,b in [(.052,.111,.293,.086),(.096,.102,.125,.099),
                                      (rim*.81,.106,.098,.188),(rim-.014,.104,.094,.248)]:
                        rib.append([wheelpoint(a+off*b+t*w,rho,d+h) for t,h in
                                    [(-1.,-.024),(-1.,-.003),(-.77,.003),(.77,.003),(1.,-.003),(1.,-.024)]])
                    _net(wheels,rib,steel,s>0)
    # Front and rear bumper inserts, each following the local end-cap curvature.
    def inset(k,z,hw,hh,taper,offset,mat,top=.0):
        # Quads from lower to upper edge with an eased corner at each end.
        rows=[]
        for t in _sample(-1.,1.,24):
            u=(1.-.995*abs(t)**8)**.42
            rows.append([(k*(L+offset+.012*(1-t*t)),(hw+taper*h)*t,
                          z+hh*u*h+top*t*t) for h in (-1,1)])
        _net(decor,rows,mat,k<0)
    inset(1,sill+.136,.527,.112,-.047,.003,trim,.014)
    inset(1,.547+H,.426,.108,.058,.005,chrome,.013)
    inset(1,.547+H,.413,.098,.057,.008,well,.013)
    for i in range(-2,3):
        a=.38+i*.021
        _line(decor,[(L+.016+.012*(1.-t*t),a*t,.547+H+i*.034+.013*t*t)
                     for t in _sample(-1.,1.,14)],.005,steel if i==0 else trim)
    for i in range(-2,3):
        a=.49-i*.016
        _line(decor,[(L+.012+.01*(1.-t*t),a*t,sill+.133+i*.034+.014*t*t)
                     for t in _sample(-1.,1.,14)],.006,m['rotor'])
    inset(-1,.598+H,.34,.125,.037,.004,m['rotor'])
    inset(-1,sill+.053,.615,.056,.016,.002,trim)
    _line(decor,[(-L-.019+.009*t*t,.642*t,.749+H+.036*t*t)
                 for t in _sample(-1.,1.,20)],.012,chrome)
    for k in (-1,1):
        z=(.407 if k==1 else .595)+H
        decor.box(k*(L+.034),0,z,.03,.472,.153,trim)
        decor.box(k*(L+.052),0,z,.009,.441,.14,m['plate'])
        for s in (-1,1):
            decor.box(k*(L+.057),0,z+s*.061,.003,.432,.0036,m['white'])
        # Non-identifying small reflective strokes on blue enamel.
        for i in range(7):
            y=k*(-.177+.054*i+(.018 if i>=2 else 0.))
            for j in range(2):
                a=.039 if (i+j)%3 else .056
                decor.box(k*(L+.057),y+j*.019,z+(.007 if j==1 else -.003),.004,.009,a,m['white'])
            decor.box(k*(L+.057),y+.009,z+(.023 if i%2 else -.012),.004,.028,.007,m['white'])
        _oval(decor,k*(L+.039),0,(.571 if k>0 else .793)+H,.015,.065,.036,chrome,.94,n=14)
        for s in (-1,1):
            # Lens sections continue over the corner onto the fender.
            base=(.581 if k==1 else .739)+H
            lens=[]
            for t in _sample(0,1.,9):
                lens.append((k*(L+.014),s*(.425+.197*t),base+.015*t,.033+.03*t))
            for t in _sample(0,1.,18)[1:]:
                x=k*(L-.397*t*t)
                z=base+.015+(.117 if k==1 else .069)*t
                lens.append((x,s*(side(x,z)+.011),z,.063-.047*t*t))
            def band(a,b,d,mat):
                path=[]
                for i,(x,y,z,h) in enumerate(lens):
                    if i<9:
                        path.append([(x+k*d,y,z+t*h) for t in (a,b)])
                    else:
                        path.append([(x,s*(side(x,z+t*h)+d+.011),z+t*h) for t in (a,b)])
                _net(decor,path,mat,s*k<0)
            band(-1.1,1.1,-.004,trim)
            band(-1.,1.,.001,m['lamp'] if k==1 else m['red'])
            band(.49,.84,.005,chrome if k==1 else m['redline'])
            band(-.69,-.44,.005,m['white'] if k==1 else m['lamp'])
            if k==1:
                for y in (.516,.599):
                    decor.rod((L+.014,s*y,base+.015),(L+.021,s*y,base+.015),.028,chrome,14)
                    decor.rod((L+.018,s*y,base+.015),(L+.023,s*y,base+.015),.019,steel,14)
                _oval(decor,L+.009,s*.595,sill+.139,.019,.044,.042,trim,n=10)
                _oval(decor,L+.024,s*.595,sill+.139,.007,.032,.029,m['lamp'],n=10)
                x,y,z,_=lens[-4]
                _oval(decor,x,y+s*.006,z,.038,.008,.013,m['orange'],n=10)
            else:
                _oval(decor,-L-.007,s*.568,sill+.125,.011,.084,.017,m['red'],n=10)
                if s==1:
                    decor.rod((-L+.12,.536,sill-.017),(-L+.006,.536,sill-.017),.043,steel,15)
                    decor.rod((-L+.008,.536,sill-.017),(-L+.002,.536,sill-.017),.036,well,15)
            # Flush panel gaps on the bonnet or luggage lid.
            p=[]
            for i in _sample(0,1.,16):
                x=k*(L-.104-i*(.941 if k==1 else (.116 if suv else .463)))
                y=width(x)*(.664+.115*i)
                p.append((x,s*y,deck(x)-.009-.003*i))
            _line(metal,p,.0033,trim,4)
    for g in (metal,glass,wheels,cab,decor):
        g.get()


def cars():
    """Seven local assets with two shared mesh sets, no scene links or random state."""
    mats=_materials()
    assets=[]
    masters={}
    for suv,label,color in [(False,'Pearl','e1e0da'),(False,'Black','242629'),
                            (False,'Silver','a9aeb1'),(False,'Blue','3a5269'),
                            (True,'Frost','d4d9d9'),(True,'Graphite','515457'),
                            (True,'Burgundy','7b333b')]:
        c=bpy.data.collections.new('Cars | '+('CUV' if suv else 'Saloon')+' | '+label)
        paint=_finish('Paint '+label,color,.254,.37,.92)
        if suv not in masters:
            _vehicle(c,paint,suv,mats)
            masters[suv]=(c,paint)
        else:
            source,original=masters[suv]
            for obj in source.objects:
                other=obj.copy()
                c.objects.link(other)
                for slot in other.material_slots:
                    if slot.material==original:
                        slot.link='OBJECT'
                        slot.material=paint
        assets.append(c)
    return assets
