"""Haidian teaching gardens. Distances in metres. +X east, +Y north.

peony(lib) and create(lib) are independent local scenes. See garden_notes.txt.
No photos projected on geometry, drivers, live dependencies or destructive edits.
"""
from base import *
from wind import gust
from math import exp

LOTUS=(10.8,-1.)
DIAL=(7.,-26.)
PATHS=[((-12.5,36.8),LOTUS),((29.5,36.8),LOTUS),((-5.9,-22.2),LOTUS),
       ((-13.,-22.2),(-5.9,-22.2)),((21.,-14.),LOTUS),((21.,-14.),(30.,-36.7)),
       (DIAL,(7.,-36.7)),(DIAL,(-5.9,-22.2))]

def _p(x,y,r,a,z):
    return (x+r*cos(a),y+r*sin(a),z)

def _dist(p,a,b):
    x,y=p;u,v=a;s,t=b[0]-u,b[1]-v
    f=max(0,min(1,((x-u)*s+(y-v)*t)/(s*s+t*t)))
    return math.hypot(x-u-f*s,y-v-f*t)

def _section(g,x,y,profile,mat,n=48,a=0,b=tau,smooth=False):
    """Turn a section anticlockwise about Z, including start and end faces if cut."""
    k=len(profile)
    g.mesh([_p(x,y,r,a+(b-a)*j/n,h) for j in range(n+1) for r,h in profile],
           [(d+i,d+k+i,d+k+i+1,d+i+1) for d in range(0,n*k,k) for i in range(k-1)],mat,smooth)
    if b-a<tau-.000001:
        g.poly([_p(x,y,r,a,h) for r,h in profile[:-1]],mat)
        g.poly([_p(x,y,r,b,h) for r,h in reversed(profile[:-1])],mat)

def _leafmat(name,hexcode,rough=.49,trans=.19):
    m=flat('Paeonia | '+name,hexcode,rough)
    nt=m.node_tree
    p=nt.nodes.get('Principled BSDF')
    p.location=(-330,220)
    p.inputs['Specular IOR Level'].default_value=.31
    t=node(nt,'ShaderNodeBsdfTranslucent',-340,-225)
    t.inputs[0].default_value=(*srgb(hexcode),1.)
    s=node(nt,'ShaderNodeMixShader',-35,125)
    seti(nt,s,0,trans);seti(nt,s,1,p.outputs[0]);seti(nt,s,2,t.outputs[0])
    seti(nt,nt.nodes['Material Output'],0,s.outputs[0])
    return m

def _motion(obj,x,y,h,amp,seed,off=0,bio=False):
    # Spatially coherent branch flex, with a second faster leaf vibration.
    from array import array
    n=len(obj.data.vertices)
    xyz=array('f',[0.])*(3*n)
    obj.data.vertices.foreach_get('co',xyz)
    obj.shape_key_add(name='Rest',from_mix=False)
    phase=seed*1.31
    for mode in (0,1):
        key=obj.shape_key_add(name=('East gust','Leaf flutter')[mode],from_mix=False)
        key.slider_min=-1
        delta=array('f',xyz)
        for i in range(0,len(xyz),3):
            u,v,w=xyz[i:i+3]
            f=max(0,min(1.3,(w-off)/h))
            if not mode:
                d=amp*f**1.65
                delta[i]+=d
                delta[i+1]+=.17*d
                delta[i+2]-=d*(.09+.14*sin(u*3.1+v*2.15))
            else:
                d=amp*.20*f**2
                delta[i]+=d*sin(4*u+3*v+phase)
                delta[i+1]+=d*.8*cos(4*v-2*w+phase)
                delta[i+2]+=d*.9*sin(17*v-12*u+8*w)
        key.data.foreach_set('co',delta)
        for frame in range(1,1456,5 if mode else 9):
            t=(frame-1)/24
            pressure=gust(t,x=x-(567 if bio else 102),y=y+(710 if bio else 134),z=off+h*.87)
            key.value=(.32+.8*pressure)*sin(phase+t*(10.6+.16*seed)) if mode else pressure
            key.keyframe_insert('value',frame=frame)

def _water(name,foam=False):
    m=flat('Lotus | '+name,'f0f6f4' if foam else 'd7e9e6',.047 if foam else .035,0,.874 if foam else .981)
    nt=m.node_tree;p=nt.nodes['Principled BSDF']
    seti(nt,p,'IOR',1.333)
    t=node(nt,'ShaderNodeTexNoise',-630,100)
    t.noise_dimensions='4D'
    loc=node(nt,'ShaderNodeNewGeometry',-1050,140).outputs['Position']
    seti(nt,t,'Vector',loc);seti(nt,t,'Scale',32.7 if foam else 10.4)
    seti(nt,t,'Detail',2.3);seti(nt,t,'Roughness',.57)
    for f in range(1,1450,8):
        t.inputs['W'].default_value=(f-1)*(.11 if foam else .019)
        t.inputs['W'].keyframe_insert('default_value',frame=f)
    b=node(nt,'ShaderNodeBump',-302,124)
    seti(nt,b,'Height',t.outputs['Fac']);seti(nt,b,'Distance',.013 if foam else .0031)
    seti(nt,b,'Strength',.53 if foam else .71)
    seti(nt,p,'Normal',b.outputs[0])
    if foam:
        # The jet contains submillimetre gaps. Keep specular edges of the
        # water but transmit part of the background across the thin spray.
        alpha=node(nt,'ShaderNodeBsdfTransparent',70,-301)
        fres=node(nt,'ShaderNodeFresnel',-162,-496);seti(nt,fres,'IOR',1.333)
        ratio=node(nt,'ShaderNodeMath',88,-502,operation='ADD')
        seti(nt,ratio,0,fres.outputs[0]);seti(nt,ratio,1,.547 if 'spill' in name else .582)
        blend=node(nt,'ShaderNodeMixShader',372,108)
        seti(nt,blend,0,ratio.outputs[0]);seti(nt,blend,1,alpha.outputs[0]);seti(nt,blend,2,p.outputs[0])
        dst=nt.nodes['Material Output'];dst.location=(636,309);seti(nt,dst,'Surface',blend.outputs[0])
    return m

def _harmonics(o,field,period):
    # Static basis plus travelling quadrature waves, evaluated natively by Blender.
    from array import array
    v=array('f',[0.])*(len(o.data.vertices)*3)
    o.data.vertices.foreach_get('co',v)
    o.shape_key_add(name='Still',from_mix=False)
    for mode in (0,1):
        key=o.shape_key_add(name=('Ripples I','Ripples II')[mode],from_mix=False)
        key.slider_min=-1.
        vv=array('f',v)
        for j in range(0,len(v),3):
            dx,dy,dz=field(*v[j:j+3],mode*pi/2)
            vv[j]+=dx;vv[j+1]+=dy;vv[j+2]+=dz
        key.data.foreach_set('co',vv)
        for f in range(1,1441+period,period//8):
            key.value=cos((f-1)*tau/period-mode*pi/2)
            key.keyframe_insert('value',frame=f)

def _fall(c,x,y,jets,clear,bubble):
    """Break-up on the spillway. Distances in metres, flight under gravity.

    Phase samples represent independent points along the trajectories. The
    particle births are inside the sheet, and deaths below the waterline.
    """
    import numpy as np
    from wind import samples
    rnd=random.Random(761061)
    u=rnd.uniform
    for bank,period in enumerate((11,13,17,19,23,29)):
        family=bank%2
        g=Geo('牡丹园 | 莲瓣溅水 • '+('断流','水沫')[family],c)
        drops=[]
        for a,w,speed in jets[bank//2::3]:
            for i in range(round(1.62*period) if family==0 else 31):
                sz=u(.005,.014) if not family else u(.0035,.0101)
                j=len(g.v)
                _sphere(g,Vector(),Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)),
                        clear if i%3==0 else bubble,7,5)
                # Flight time from a horizontal lip, or parabola of the impact spray.
                side=u(-.68,.68)*w
                h=u(.034,.121)
                vy=u(-.068,.068)
                drops.append((j,len(g.v),a,speed*u(.791,1.246),side,sz,h,vy,u(0,1)))
        o=g.get()
        coords=np.asarray([v.co[:] for v in o.data.vertices],'f')
        def pose(phase):
            p=np.empty_like(coords)
            for j,k,a,d,side,r,h,vy,phi in drops:
                age=(phi+phase/period)%1.
                if family:
                    # Impact spray starts and lands just below the moving surface.
                    t=age*1.26-.131
                    z=.31+4*h*t*(1-t)
                    rad=.746+d+(.094+.073*sin(phi*30+5*a))*t+.062*sin(8*a+phi*56)
                    az=a+side+vy*t+.044*cos(24*phi+2*a)
                    hgt=r*1.38
                    if z<.284:r=hgt=.00004
                    pitch=atan2(4*h*(1-2*t),.132)
                else:
                    # At 24 fps, travel time from petal to pool is 7.16 frames.
                    t=age*period/(24*sqrt(.872/9.81))
                    z=max(.204,.749-.436*t*t)
                    rad=.741+(d+.039*sin(8*a+phi*29))*min(t,1.11)
                    az=a+side*(1.-.58*min(t,1.11))+vy*min(t,1.11)**2*.67+.026*t*sin(9*a+phi*46)
                    amount=min(1.,max(0.,(t-.24)*4),max(0.,(1.09-t)*19))
                    r=max(.00004,r*amount*(1.-.24*t))
                    hgt=r*(1.31+1.89*t)
                    pitch=atan2(-.872*t,d)
                ca=cos(az);sa=sin(az);sp=sin(pitch);cp=cos(pitch)
                mat=np.array([[-r*sa,r*ca,0],[-r*sp*ca,-r*sp*sa,r*cp],[hgt*cp*ca,hgt*cp*sa,hgt*sp]],'f')
                p[j:k]=coords[j:k]@mat+(x+ca*rad,y+sa*rad,z)
            return p
        # The zero-weight basis is phase zero. Smooth interpolation uses adjacent
        # samples only, including the last-to-first transition across the period.
        o.data.vertices.foreach_set('co',pose(0).ravel())
        o.shape_key_add(name='Breakup at lip',from_mix=False)
        for i in range(1,period):
            key=o.shape_key_add(name='Flight %02d'%i,from_mix=False)
            key.data.foreach_set('co',pose(i).ravel())
            centres=np.arange(1+i-period,1460,period)
            frames=(centres[:,None]+np.array([-1,0,1])).ravel()
            act=samples(key,'value',frames,np.tile([0.,1.,0.],len(centres)))
            fc=act.layers[0].strips[0].channelbags[0].fcurves[-1]
            for point in fc.keyframe_points:point.interpolation='LINEAR'
        o.data.update()

def _wet_stone(m,course):
    # Weather in world metres. Fine washed streaks, broader dampness at ground
    # contact and intermittent tide lines share the stone's colour and roughness.
    n=m.node_tree
    p=n.nodes['Principled BSDF']
    old=p.inputs['Base Color'].links[0].from_socket
    pt=node(n,'ShaderNodeNewGeometry',-1670,-1340).outputs['Position']
    def op(k,a,b,x,y):
        h=node(n,'ShaderNodeMath',x,y,operation=k)
        seti(n,h,0,a);seti(n,h,1,b)
        return h.outputs[0]
    loc=node(n,'ShaderNodeVectorMath',-1390,-989,operation='MULTIPLY')
    seti(n,loc,0,pt)
    seti(n,loc,1,(12.7,13.41,1.36) if course=='face' else (2.12,2.36,1.22))
    z=node(n,'ShaderNodeSeparateXYZ',-1390,-1724);seti(n,z,0,pt)
    streak=node(n,'ShaderNodeTexNoise',-1113,-957)
    for k,v in [('Vector',loc.outputs[0]),('Scale',1.),('Detail',5.7),('Roughness',.71),('Distortion',.156)]:seti(n,streak,k,v)
    spatter=node(n,'ShaderNodeTexNoise',-1100,-1421)
    seti(n,spatter,0,pt);seti(n,spatter,'Scale',5.55);seti(n,spatter,'Detail',6.63)
    damp=op('ADD',streak.outputs[0],op('MULTIPLY',spatter.outputs[0],.56,-845,-1336),-576,-1005)
    if course=='face':
        z0=op('SUBTRACT',.166,z.outputs[2],-1049,-1848)
        z1=op('MULTIPLY',z0,1.88,-849,-1761)
        z2=op('MAXIMUM',z1,0.,-582,-1460)
        damp=op('ADD',damp,z2,-350,-1311)
    elif course=='paving':
        dist=node(n,'ShaderNodeVectorMath',-1358,-1945,operation='DISTANCE')
        seti(n,dist,0,pt);seti(n,dist,1,(-91.2,133.,.06))
        rim=op('SUBTRACT',3.692,dist.outputs['Value'],-1021,-1724)
        damp=op('ADD',damp,op('MULTIPLY',op('MAXIMUM',rim,0,-826,-1755),.231,-582,-1455),-344,-1341)
    color=node(n,'ShaderNodeValToRGB',-109,-1215);seti(n,color,0,damp)
    y=color.color_ramp
    y.elements[0].position=.548;y.elements[0].color=(1.03,1.03,1.02,1)
    y.elements[1].position=.999;y.elements[1].color=(.248,.294,.225,1)
    y.elements.new(.769).color=(.931,.916,.891,1)
    y.elements.new(.925).color=(.61,.577,.503,1)
    fac=.92 if course=='face' else (.641 if course=='paving' else .815)
    col=mix(n,old,color.outputs[0],fac,'MULTIPLY',x=157,y=-716)
    p.location=(438,-221);n.nodes['Material Output'].location=(799,-228)
    seti(n,p,'Base Color',col)
    br=op('MULTIPLY',color.outputs[0],.391,147,-1157)
    seti(n,p,'Roughness',op('ADD',.288 if course=='paving' else .254,br,405,-1065))
    return m


def _aerator(c,x,y,transparent,foam):
    """Independent filament cores and ballistic droplets above the 74 cm rim.
    Pack short coprime periods as relative keys so the two-phase flow is editable.
    """
    import numpy as np
    from wind import samples
    u=random.Random(560439).uniform
    for b,period in enumerate((17,19,23)):
        g=Geo('牡丹园 | 泉眼 • 跃水 '+str(b+1),c)
        bodies=[]
        for i in range(3):
            a=(b+i*3)*tau/9+u(-.152,.152)
            origin=u(.007,.029)
            vh=u(.18,.47)
            vz=u(1.82,2.67) if i!=1 else u(2.38,2.73)
            size=u(.0058,.0094)
            offset=u(.0,tau)
            start=len(g.v)
            n=7
            tmax=u(.073,.123)
            # Open outlet narrower than the brass bore. A modest widening at the
            # top follows the reduction of vertical velocity before break-up.
            for j in range(17):
                for k in range(n):g.v.append((0.,0.,0.))
                if j==0:continue
                for k in range(n):
                    ii=start+(j-1)*n+k;nexti=start+(j-1)*n+(k+1)%n
                    g.f.append((ii,nexti,nexti+n,ii+n))
                    if transparent not in g.m:g.m.append(transparent)
                    g.idx.append(g.m.index(transparent))
                    g.sm.append(True)
            pieces=[]
            for k in range(58):
                lo=len(g.v)
                _sphere(g,Vector(),Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)),
                        foam if k%3 else transparent,6,4)
                # Two classes: coarse beads closely follow the stream, smaller
                # spray departs at different speeds and launch angles.
                thin=k>34
                pieces.append((lo,len(g.v),u(.0,1.),u(.0016,.0046) if thin else u(.0033,.0087),
                    u(.77,1.88) if thin else u(.91,1.13),u(.67,1.028) if thin else u(.96,1.027),
                    u(-.43,.43) if thin else u(-.1,.1),u(.78,1.02)))
            bodies.append((start,n,a,origin,vh,vz,size,offset,tmax,pieces))
        obj=g.get()
        rest=np.asarray([v.co[:] for v in obj.data.vertices],'f')
        def pose(index):
            points=np.empty_like(rest)
            for st,n,a,origin,vh,vz,size,offset,tmax,pieces in bodies:
                def pulse(t):
                    phase=tau*(index-t*24.)/period
                    angle=a+.18*sin(phase*4+offset)+.195*sin(phase*3-.52*offset)
                    speed=1+.069*sin(phase*2+1.21*offset)+.086*sin(3*phase+offset)
                    return phase,angle,speed
                for ii in range(17):
                    s=ii/16
                    t=s*tmax*(.935+.143*sin(tau*index/period*3+offset))
                    ph,az,p=pulse(t)
                    rr=origin+t*vh*p
                    Z=.739+vz*p*t-4.905*t*t
                    for jj in range(n):
                        ang=tau*jj/n
                        r=size*(1+.17*sin(3*ang+7*ph)+.24*sin(5*ph+offset+ang))*(1+.18*s)*(1.-.97*s**7)
                        points[st+n*ii+jj]=(x+rr*cos(az)+r*cos(ang),y+rr*sin(az)+r*sin(ang),Z)
                for lo,hi,frac,sz,q,vertical,yaw,t0 in pieces:
                    t=((frac+index/period)%1.)*period/24
                    ph,az,p=pulse(t)
                    az+=yaw
                    zt=vz*p*vertical
                    h=.742+zt*t-4.905*t*t
                    # Hide samples only inside the nozzle and below the top pool.
                    r=max(.000012,sz*min(1.,max(0.,(t-t0*tmax*.63)*35.),max(0.,(h-.719)*37.)))
                    t1=min(t,zt/4.905+.04)
                    radial=origin+vh*p*q*t1
                    ca=cos(az);sa=sin(az)
                    dx=radial*ca+.043*t1*t1;dy=radial*sa+.01*t1
                    speed=math.hypot(vh*p*q,zt-9.81*t)
                    orient=atan2(zt-9.81*t,vh*p*q)
                    cp=cos(orient);sp=sin(orient)
                    lon=r*min(3.02,1.15+.64*speed)
                    mat=np.asarray([[-r*sa,r*ca,0.],[-r*ca*sp,-r*sa*sp,r*cp],[lon*cp*ca,lon*cp*sa,lon*sp]],'f')
                    points[lo:hi]=rest[lo:hi]@mat+(x+dx,y+dy,max(.678,h))
            return points.ravel()
        obj.data.vertices.foreach_set('co',pose(0))
        obj.shape_key_add(name='Pressure • 00',from_mix=False)
        for j in range(1,period):
            key=obj.shape_key_add(name='Pressure • %02d'%j,from_mix=False)
            key.data.foreach_set('co',pose(j))
            centres=np.arange(1+j-period,1460,period)
            frames=(centres[:,None]+np.asarray([-1,0,1])).ravel()
            act=samples(key,'value',frames,np.tile([0.,1.,0.],len(centres)))
            for point in act.layers[0].strips[0].channelbags[0].fcurves[-1].keyframe_points:
                point.interpolation='LINEAR'
        obj.data.update()

def _fountain(c,R,gray,cream,dark,brass):
    x,y=LOTUS
    u=R.uniform
    pool=stone('Lotus | patinated pool tiles','82928b',.46,26,.4,.002,tiles=(.152,.152,0,.002))
    damp=stone('Lotus | tide mark','65736b',.51,22,.62,.004)
    coping=[stone('Lotus | washed facing '+a,a,.5,36,.35,.0016) for a in ('95948d','9b9991','9d9a94','94938d')]
    for mt in coping:_wet_stone(mt,'rim')
    wall=_wet_stone(stone('莲池 • 潮痕','a59f94',.62,40.13,.59,.0031,'stone.jpg',tint=.38,scale=1.12),'face')
    bowl=stone('Lotus | pale stone petals','d8d5c8',.38,29,.46,.00124,'stone.jpg',tint=.236,scale=.724)
    # Splash and run-off leave a thin, patchy film over pale crystalline
    # stone. The two height fields use metres and follow the carved surfaces.
    nt=bowl.node_tree;shader=nt.nodes['Principled BSDF']
    pt=node(nt,'ShaderNodeNewGeometry',-1570,-1140).outputs['Position']
    stretch=node(nt,'ShaderNodeVectorMath',-1330,-1200,operation='MULTIPLY')
    seti(nt,stretch,0,pt);seti(nt,stretch,1,(22.,21.,3.15))
    streaks=node(nt,'ShaderNodeTexNoise',-1070,-1200)
    seti(nt,streaks,'Vector',stretch.outputs[0]);seti(nt,streaks,'Scale',1.)
    seti(nt,streaks,'Detail',4.8);seti(nt,streaks,'Roughness',.662)
    beads=node(nt,'ShaderNodeTexNoise',-1060,-1636)
    seti(nt,beads,'Vector',pt);seti(nt,beads,'Scale',97.3)
    seti(nt,beads,'Roughness',.72);seti(nt,beads,'Detail',3.2)
    wet=mix(nt,streaks.outputs[0],beads.outputs[0],.327,x=-841,y=-1272)
    film=node(nt,'ShaderNodeValToRGB',-593,-1272)
    seti(nt,film,0,wet)
    film.color_ramp.elements[0].position=.318
    film.color_ramp.elements[0].color=(.16,.16,.16,1)
    film.color_ramp.elements[1].position=.491
    seti(nt,shader,'Coat Weight',film.outputs[0])
    seti(nt,shader,'Coat Roughness',.049)
    seti(nt,shader,'Coat IOR',1.333)
    rough=mix(nt,(.55,.55,.55,1),(.093,.093,.093,1),film.outputs[0],x=-300,y=-791)
    seti(nt,shader,'Roughness',rough)
    col=shader.inputs['Base Color'].links[0].from_socket
    shade=mix(nt,col,(.58,.598,.553,1),film.outputs[0],'MULTIPLY',x=-210,y=247)
    seti(nt,shader,'Base Color',shade)
    drop=node(nt,'ShaderNodeBump',-203,-1308)
    seti(nt,drop,'Height',beads.outputs[0]);seti(nt,drop,'Strength',.51)
    seti(nt,drop,'Distance',.00129)
    seti(nt,shader,'Coat Normal',drop.outputs[0])
    g=Geo('牡丹园 | 莲池底砖 • 溢水槽与洗石座',c)
    g.rod((x,y,.017),(x,y,.092),2.778,pool,144)
    rr=random.Random(51644)
    for i in range(30):
        az=tau*i/30
        span=tau/30
        _section(g,x,y,[(2.877,.04),(2.877,.418),(2.56,.418),(2.56,.042)],wall,8,az+.00046,az+span-.00046)
    _section(g,x,y,[(2.868,.04),(2.868,.418)],dark,240)
    chips=[flat('残英 • '+h,h,.76) for h in ('8a5947','b47e69','c7997e','743b2e','a78c45','777335','725439','dbc4bd')]
    for j in range(204):
        d=2.91+(3.07*rr.random()**2)
        az=rr.uniform(0,tau)
        aa=rr.uniform(-pi,pi)
        l=rr.uniform(.013,.045)
        pt0=Vector(_p(x,y,d,az,.0612))
        base0=Vector((cos(aa),sin(aa),0))*l
        w0=Vector((sin(aa),-cos(aa),0))*l*rr.uniform(.21,.58)
        g.mesh([pt0,pt0+base0*.5-w0,pt0+base0*.55+Vector((0,0,l*.154)),pt0+base0,pt0+base0*.5+w0],
               [(0,1,2),(2,1,3),(0,2,4),(2,3,4)],rr.choice(chips))
    _section(g,x,y,[(2.892,.041),(2.892,.076),(2.875,.107)],dark,192)
    _section(g,x,y,[(2.56,.36),(2.55,.34),(2.55,.092)],damp,192)
    _section(g,x,y,[(2.91,.40),(2.91,.426),(2.533,.426),(2.533,.396)],dark,192)
    for i in range(40):
        _section(g,x,y,[(2.949,.425),(2.949,.459),(2.943,.475),(2.933,.482),
                         (2.518,.482),(2.511,.473),(2.511,.425),(2.949,.425)],
                 R.choice(coping),6,tau*i/40+.00068,tau*(i+1)/40-.00068)
    g.rod((x,y,.09),(x,y,.42),.455,gray,64,.345)
    for z,r in ((.345,.36),(.385,.349),(.425,.347)):
        _section(g,x,y,[(r-.019,z-.022),(r+.022,z),(r+.009,z+.024),(r-.02,z+.029)],cream,72, smooth=True)
    # Carved lotus has a deep calyx and two separate courses of overlapping petals.
    _section(g,x,y,[(.316,.409),(.408,.54),(.644,.731),(.615,.73),(.17,.566)],bowl,120,smooth=True)
    g.rod((x,y,.45),(x,y,.728),.194,cream,48)
    g.rod((x,y,.65),(x,y,.749),.037,brass,20)
    for lv,(count,r0,r1,z0,z1) in enumerate(((14,.265,.446,.385,.554),(10,.305,.689,.47,.728),(10,.436,.817,.56,.80))):
        for j in range(count):
            a=tau*(j+.5*lv)/count
            pts=[];faces=[]
            for side in (0,1):
                for k in range(9):
                    t=k/8
                    for l in range(11):
                        q=l/5-1
                        radius=r0+(r1-r0)*(t-.09*t*q*q)
                        az=a+q*pi/count*(.84+.44*sin(pi*t)-.17*t**7)
                        z=z0+(z1-z0)*(t**1.72)-q*q*(.01+.055*t**3)+.017*sin(pi*t)*(1-q*q)
                        pts.append(_p(x,y,radius,az,z-side*(.02+.035*sin(pi*t))))
                        if l and k:
                            h=len(pts)-1
                            qd=(h-12,h-1,h,h-11)
                            faces.append(qd[::-1] if side else qd)
            for l in range(10):
                faces.extend([(l,l+1,l+100,l+99),(88+l,187+l,188+l,89+l)])
            for k in range(8):
                i=k*11
                faces.extend([(i,i+99,i+110,i+11),(i+10,i+21,i+120,i+109)])
            g.mesh(pts,faces,bowl,True)
    g.get()

    liquid=_water('water • IOR 1.333')
    foam=_water('aerated water',True)
    g=Geo('牡丹园 | 水面 • 水线与行波',c)
    n=384
    pts=[_p(x,y,.35+2.203*k/139,j*tau/n,.313+.0013*sin(j*tau*4/n+k/10)) for k in range(140) for j in range(n)]
    g.mesh(pts,[(k*n+j,k*n+n+j,k*n+n+(j+1)%n,k*n+(j+1)%n) for k in range(139) for j in range(n)],liquid,True)
    water_mesh=g.get()
    g=Geo('牡丹园 | 莲花涌泉 • 薄层水帘',c)
    spray=random.Random(717)
    jet=_water('fountain • filaments',True)
    seti(jet.node_tree,jet.node_tree.nodes['Principled BSDF'],'Transmission Weight',.975)
    _aerator(c,x,y,jet,foam)
    g.rod((x,y,.695),(x,y,.741),.62,liquid,96)
    jets=[]
    surface=_water('thin spill',True)
    seti(surface.node_tree,surface.node_tree.nodes['Principled BSDF'],'Transmission Weight',.965)
    for i in range(10):
        a=tau*(i+.5)/10
        v=[];f=[];n=12
        w=u(.022,.056);speed=u(.14,.29)

        # The lip is interrupted by stone seams. Each spout has a different
        # eccentricity, width, and throw from its neighbour.
        ph=spray.uniform(-.049,.057)
        a+=ph
        speed*= (.82,.986,1.28,.785,.936,1.11,.685,1.31,.927,.561)[i]
        w*= (.86,.24,1.1,.61,.98,1.21,.36,.55,1.03,.28)[i]
        if i not in (1,6):jets.append((a,w,speed))
        end=spray.uniform(.42,.76) if i!=6 else .21
        for j in range(27):
            t=(j/26)*end
            neck=(1.-(j/26)**5)**.62+.023
            for k in range(n):
                q=tau*k/n
                r=.739+speed*t+.017*t*cos(4*a+t*8)+.0058*neck*cos(q)*(1-.58*t)
                ang=a+w*neck*sin(q)*(1-.766*t**.5)+.009*sin(t*11+3*a)+ph*t**2
                z=.751-.438*t*t
                v.append(_p(x,y,r,ang,z))
                if j:
                    h=j*n+k;h2=j*n+(k+1)%n
                    f.append((h-n,h,h2,h2-n))
        if i not in (1,6):g.mesh(v,f,surface,True)
        # Consume the old placement samples to keep the plant layout stable.
        for _ in range(24):
            for k in range(5):u(0,1)
        if i in (1,6):
            # A small intermittent runnel clings to the ceramic edge.
            for k in range(3):
                q=a+.0051*k
                g.rod(_p(x,y,.723,q,.751),_p(x,y,.742,q,.683),.0036,surface,5,.0024)
    def spout(a,b,z,phase):
        d=math.hypot(a-x,b-y)
        if d<.692:return .0,.0,.0011*sin(26*d+phase)
        phi=atan2(b-y,a-x)
        t=sqrt(max(0.,(.751-z)/.438))
        h=.069*t*sin(phase-4.8*t+9*phi)+.032*t*cos(phase-1.36*t-7*phi)
        lateral=.029*t*cos(phase-5*t+13.2*phi)+.011*sin(phase+32*d)
        return (h*cos(phi)-lateral*sin(phi),h*sin(phi)+lateral*cos(phi),
                (.001+.041*t)*sin(phase-5.62*t+6.26*phi))
    _harmonics(g.get(),spout,32)
    # The spill strikes the pool after about 0.3 seconds. Propagate waves
    # outwards from actual lip impact positions. Include a local wake with
    # shorter capillary wavelengths near each cluster of falling droplets.
    shock=[(x+(.739+v)*cos(a),y+(.739+v)*sin(a),a,w) for a,w,v in jets]
    def surf(a,b,c,phase):
        r=math.hypot(a-x,b-y)
        z=.0022*sin(phase-25*r+cos(6*atan2(b-y,a-x)))*exp(-.8*(r-.92)**2)
        z+=.0016*sin(phase-11*a-4*b)+.0012*cos(phase-14*b+3*a)
        for ex,ey,theta,width in shock:
            radius=math.hypot(a-ex,b-ey)
            if radius>1.09:continue
            t=phase+.31*theta
            z+=(.007+width*.09)*exp(-3.71*radius)*sin(t-43*radius)
            z+=.0128*exp(-18.46*radius)*sin(t-86*radius+67*a+11*b)
        return .0,.0,z
    _harmonics(water_mesh,surf,16)
    _fall(c,x,y,jets,surface,foam)

def _monuments(c,gray,cream,dark,brass):
    base=stone('Sundial | salt and pepper granite','88837c',.62,95,.87,.0019)
    warm=stone('Sundial | old plaque','ded0ac',.5,5,.45,.001)
    chalk=stone('Sundial | veined marble','e6e3db',.42,10,.23,.0022)
    bronze=flat('Sundial | dark brass','60543b',.52,.34)
    x,y=DIAL
    g=Geo('牡丹园 | 天文日晷 • 三级须弥座',c)
    for w,d,z,h,m in [(1.43,1.31,.053,.183,gray),(1.14,1.08,.183,.38,base),
                      (1.02,.995,.38,.43,gray),(.9,.855,.43,.485,gray),(.76,.681,.485,.55,base),
                      (.64,.604,.55,1.642,base),(.729,.688,1.642,1.694,dark),
                      (.86,.796,1.694,1.788,base),(.92,.85,1.788,1.82,dark),(1.033,.91,1.82,2.107,base)]:
        g.box(x,y,(z+h)/2,w,d,h-z,m)
    for side in (-1,1):
        for d in (-1,1):
            g.rod((x+d*.34,y+side*.47,2.07),(x,y+side*.47,1.735),.069,base,4)
    for i,title in enumerate(('母校留念','母校留念')):
        z=1.313-.364*i
        g.box(x,y-.32,z,.478,.04,.302,warm if not i else chalk)
        label(c,title,(x,y-.341,z+.032),.269,.052,.001,bronze)
        text=('物理系一九五六年毕业班','天文系一九八三年毕业班')[i]
        label(c,text,(x,y-.341,z-.061),.375,.024,.0008,bronze)
    g.box(x,y+.321,1.116,.482,.042,.842,warm)
    label(c,'时 差 曲 线',(x,y+.343,1.466),.222,.035,.0009,bronze,pi)
    label(c,'北京师范大学物理系',(x,y+.343,.765),.355,.029,.001,bronze,pi)
    for i in range(18):
        g.box(x,y+.343,1.028+i*.023,.424,.001,.0014,bronze)
    for i in range(13):
        g.box(x-.21+.035*i,y+.343,1.224,.0013,.001,.393,bronze)
    for i in range(100):
        def point(j):
            k=tau*j/100
            return x+.21-.0042*j,y+.343,1.224+.058*sin(k-.3)+.081*sin(2*k+.15)
        g.rod(point(i),point(i+1),.002,bronze,5)
    g.box(x,y,2.136,.31,.23,.061,dark)
    g.get(.003,2)
    g=Geo('牡丹园 | 赤道式晷面 • 39°57′',c)
    o=Vector((x,y,2.371))
    el=radians(39.96)
    n=Vector((0,cos(el),sin(el)))
    e=Vector((1,0,0));v=n.cross(e)
    g.rod(o-n*.016,o+n*.016,.265,chalk,120)
    g.rod(o-n*.269,o+n*.267,.0058,dark,14)
    g.rod(o-n*.024,o+n*.024,.018,brass,28)
    for side in (-1,1):
        for i in range(144):
            a=i*tau/144
            p=e*cos(a)+v*sin(a)
            q=o+side*n*.0164
            r=.191 if i%6==0 else (.218 if i%3==0 else .235)
            g.rod(q+p*r,q+p*.249,.0016 if i%6==0 else .0007,bronze,5)
        for i in range(0,24,3):
            a=i*tau/24-pi/2
            p=o+n*.0168*side+.163*(e*cos(a)+v*sin(a))
            num=label(c,str(i),p,.033 if i>9 else .016,.026,.00054,dark)
            num.rotation_euler=(el-pi/2,0,0) if side==1 else (pi/2+el,0,0)
    g.get()
    terms='立春 雨水 惊蛰 春分 清明 谷雨 立夏 小满 芒种 夏至 小暑 大暑 立秋 处暑 白露 秋分 寒露 霜降 立冬 小雪 大雪 冬至 小寒 大寒'.split()
    g=Geo('牡丹园 | 二十四节气石鼓',c)
    for i,term in enumerate(terms):
        a=tau*(i+.5)/24
        px,py,_=_p(x,y,4.373,a,0)
        _section(g,px,py,[(.221,.045),(.229,.083),(.222,.109),(.194,.136),(.228,.192),
                            (.238,.259),(.222,.334),(.188,.385),(.226,.413),(.239,.452),
                            (.23,.485),(.211,.496)],base,32, smooth=True)
        g.rod((px,py,.48),(px,py,.496),.212,gray,32)
        t=label(c,term,(px,py,.497),.246,.096,.0005,bronze)
        t.rotation_euler=(0,0,a-pi/2)
    g.get()
    # Garden name stone and stepped plinth. The historic brushwork is approximated in Kai type.
    x,y=27.54,-35.4
    g=Geo('牡丹园 | 题名碑 • 浅浮雕缠枝花边',c)
    for i in range(3):
        g.box(x+(i-1)*.632,y,.242,.63,.604,.433,base)
    g.box(x,y,.491,1.9,.606,.064,cream)
    g.box(x,y,.989,1.662,.208,.932,cream)
    g.box(x,y-.103,1.,1.407,.025,.663,cream)
    for j,txt in enumerate(('牡','丹','園')):
        label(c,txt,(x-.477+j*.437,y-.116,1.019),.286,.337,.002,bronze)
    for j,txt in enumerate('启功题'):
        label(c,txt,(x+.601,y-.116,1.144-j*.075),.061,.063,.001,bronze)
    for sign in (-1,1):
        def vine(i):
            return x-.794+1.588*i/88,y-.107,.995+sign*(.386+.025*sin(i*tau/22))
        for j in range(88):
            g.rod(vine(j),vine(j+1),.011,cream,6)
            if j%4==0:
                px,py,pz=vine(j)
                g.rod((px,py,pz),(px+.046,py,pz+.04*(-1 if j%8==0 else 1)),.019,cream,7,.004)
        g.box(x+sign*.779,y-.108,.988,.013,.017,.794,cream)
    g.get(.0018,2)
    # Low bamboo edging on the south planting bed.
    g=Geo('牡丹园 | 竹篱与绑丝',c)
    for i in range(23):
        for j in (-1,1):
            g.rod((x-1.48+.126*i,y-.56,.024),(x-1.48+.126*i+.124*j,y-.56+.015*j,.308),.009,brass,7)
        g.rod((x-1.48+.126*i,y-.56,.28),(x-1.48+.126*i,y-.56,.309),.014,dark,7)
    g.rod((x-1.56,y-.56,.296),(x+1.56,y-.56,.296),.016,brass,10)
    g.get()

def _seat_finish(name,axis,edge0,pitch,half):
    """Varnished slats, longitudinal grain and worn edges in bench coordinates."""
    m=flat('Reading seat | '+name,'af793f',.49)
    nt=m.node_tree;p=nt.nodes['Principled BSDF']
    loc=node(nt,'ShaderNodeTexCoord',-1850,411).outputs['Object']
    pos=node(nt,'ShaderNodeNewGeometry',-1820,-312).outputs['Position']
    scale=node(nt,'ShaderNodeVectorMath',-1590,377,operation='MULTIPLY')
    seti(nt,scale,0,loc);seti(nt,scale,1,(45,3.69,45) if axis==0 else (3.69,45,45))
    def noise(v,f,y):
        n=node(nt,'ShaderNodeTexNoise',-1347,y)
        seti(nt,n,'Vector',v);seti(nt,n,'Scale',f);seti(nt,n,'Detail',3.1)
        seti(nt,n,'Distortion',.32)
        return n.outputs['Fac']
    grain=noise(scale.outputs[0],1.,417)
    age=noise(pos,2.73,-168)
    graincolor=node(nt,'ShaderNodeValToRGB',-1017,461)
    seti(nt,graincolor,0,grain)
    a,b=graincolor.color_ramp.elements
    a.position=.223;a.color=(*srgb('724024'),1.)
    b.position=.786;b.color=(*srgb('d7a35a'),1.)
    graincolor.color_ramp.elements.new(.486).color=(*srgb('ab7137'),1.)
    xyz=node(nt,'ShaderNodeSeparateXYZ',-1614,916)
    seti(nt,xyz,0,loc)
    def op(fn,a,b,x,y,c=None):
        z=node(nt,'ShaderNodeMath',x,y,operation=fn)
        seti(nt,z,0,a);seti(nt,z,1,b)
        if c is not None:seti(nt,z,2,c)
        return z.outputs[0]
    slat=op('SUBTRACT',xyz.outputs[axis],edge0,-1407,922)
    dist=op('PINGPONG',slat,.5*pitch,-1203,922)
    wear=op('MULTIPLY_ADD',grain,.023,-965,917,dist)
    wear=op('MULTIPLY_ADD',age,.034,-736,911,wear)
    edge=node(nt,'ShaderNodeMapRange',-510,896)
    seti(nt,edge,0,wear);seti(nt,edge,1,half+.008);seti(nt,edge,2,half+.031)
    seti(nt,edge,3,.022);seti(nt,edge,4,.887)
    patina=mix(nt,(*srgb('604934'),1.),(*srgb('bc9668'),1.),grain,x=-812,y=34)
    wood=mix(nt,graincolor.outputs[0],patina,age,x=-560,y=391)
    veneer=mix(nt,wood,(*srgb('ccb27e'),1.),edge.outputs[0],x=-263,y=613)
    seti(nt,p,'Base Color',veneer)
    seti(nt,p,'Roughness',op('MULTIPLY_ADD',edge.outputs[0],.314,-237,221,.396))
    bump=node(nt,'ShaderNodeBump',-283,-97)
    seti(nt,bump,'Height',grain);seti(nt,bump,'Distance',.00069);seti(nt,bump,'Strength',.44)
    seti(nt,p,'Normal',bump.outputs[0])
    return m

def _fixture(c,R,dark,brass,gray):
    arm=_seat_finish('armrests',0,-.682,1.364,.032)
    wood=_seat_finish('seat boards',1,-.198,.116,.054)
    rest=_seat_finish('back boards',2,.618,.113,.0515)
    cap=flat('Reading seat | worn steel bolts','a19782',.356,.68)
    washer=flat('Reading seat | oxidised fittings','5b4430',.573,.54)
    iron=stone('Reading seat | cast iron','3d3431',.491,37,.64,.00097)
    iron.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.4
    milk=flat('Walk | diffusing lantern','dedbc4',.32,.11,.18)
    red=stone('Walk | red braided rope','963b2f',.69,78,.69,.0014)
    post=stone('Walk | weathered timber','735339',.59,17,.43,.0015)
    seat=bpy.data.collections.new('Peony • reading bench')
    g=Geo('牡丹园 | 黄木园椅 • 铸铁脚',seat)
    pins=Geo('牡丹园 | 园椅 • 沉头螺栓与垫片',seat)
    for i in (-1,1):
        x=.682*i
        g.box(x,0,.435,.055,.496,.049,iron)
        for j in (-1,1):
            g.rod((x,j*.204,.033),(x,j*.178,.436),.032,iron,12)
            g.box(x,j*.204,.043,.096,.08,.028,iron)
            g.rod((x,j*.173,.426),(x,j*.183,.619),.021,iron,10)
        g.rod((x,.161,.425),(x,.31,.923),.027,iron,10)
        g.box(x,0,.639,.064,.461,.034,arm)
        for y in (-.179,.179):
            pins.rod((x,y,.655),(x,y,.658),.0092,washer,12)
            pins.rod((x,y,.657),(x,y,.661),.0061,cap,8)
        g.rod((x,-.122,.409),(x,.199,.152),.018,iron,8)
    for j in range(4):
        y=-.198+j*.116
        g.box(0,y,.481,1.663,.108,.044,wood)
        for i in (-1,1):
            pins.rod((.682*i,y,.501),(.682*i,y,.504),.014,washer,12)
            pins.rod((.682*i,y,.503),(.682*i,y,.507),.009,cap,8)
    for j in range(3):
        y=.177+j*.034
        z=.618+.113*j
        g.tf=pins.tf=Matrix.Translation((0,y,z))@Matrix.Rotation(-.296,4,'X')
        g.box(0,0,0,1.665,.037,.103,rest)
        for i in (-1,1):
            pins.rod((.682*i,-.017,0),(.682*i,-.020,0),.014,washer,12)
            pins.rod((.682*i,-.019,0),(.682*i,-.024,0),.009,cap,8)
        g.tf=pins.tf=None
    g.get(.0034,2)
    pins.get(.00041,2)
    lantern=bpy.data.collections.new('Peony • cast bronze lamp')
    g=Geo('牡丹园 | 双罩园灯',lantern)
    g.rod((0,0,0),(0,0,3.345),.067,iron,14,.041)
    for z,r,h in ((.029,.132,.106),(.126,.102,.08),(.199,.075,.122),(3.178,.062,.178),(3.34,.08,.037)):
        g.rod((0,0,z),(0,0,z+h),r,iron,18)
    g.rod((-.564,0,3.21),(.564,0,3.21),.031,iron,12)
    for i in (-1,1):
        x=i*.494
        g.rod((x,0,3.048),(x,0,3.211),.018,iron,12)
        _section(g,x,0,[(.004,3.101),(.074,3.083),(.089,3.028),(.117,3.01),(.239,2.855),(.247,2.83),(.241,2.817),(.218,2.817)],iron,40)
        g.rod((x,0,2.813),(x,0,2.828),.223,milk,32)
    g.get()
    g=Geo('牡丹园 | 园路木桩 • 松弛绳栏',c)
    vary=random.Random(76681).uniform
    for i,(a,b) in enumerate(PATHS[:6]):
        if i==3:continue
        d=Vector(b)-Vector(a);length=d.length;d.normalize()
        n=Vector((-d.y,d.x))
        angle=atan2(d.y,d.x)
        stop=length-6.15 if b==LOTUS else length-.73
        for side in (-1,1):
            v=n*side
            seats=[stop-3.55-(1-side)*1.575] if stop>10 else []
            if stop>23:seats.append(stop-17.-side)
            if i==5:seats=[8.]
            for j in seats:
                px,py=Vector(a)+(j+vary(-.064,.064))*d+v*vary(1.221,1.264)
                place(c,'阅读椅',seat,px,py,.005,1,angle+(pi if side<0 else 0)+vary(-.016,.016))
            if side==1:
                for k in ([stop-6.,stop-20.] if stop>22 else [stop-2.]):
                    px,py=Vector(a)+k*d+v*1.68
                    place(c,'双罩灯',lantern,px,py,0,1,angle)
            count=int((stop-2.)/1.65)
            prev=None
            for j in range(count+1):
                dist=1.28+(stop-1.28)*j/count
                if any(abs(dist-w)<1.05 for w in seats):
                    prev=None
                    continue
                p=Vector(a)+d*(dist+vary(-.044,.044))+v*vary(1.018,1.072)
                q=Vector((p.x+vary(-.016,.016),p.y+vary(-.016,.016),.494+R.uniform(-.023,.037)))
                g.rod((p.x,p.y,.032),q,.039,post,11,.034)
                knot=q-Vector((0,0,.045))
                turn=[Vector(_p(knot.x,knot.y,.039,angle+u*tau/18,knot.z-.002+u*.00083)) for u in range(38)]
                _tube(g,turn,[.0093]*38,red,7)
                if prev is not None:
                    drop=R.uniform(.164,.265)
                    sway=vary(-.029,.036)
                    pts=[prev.lerp(knot,u)+4*u*(1-u)*Vector((sway*v.x,sway*v.y,-drop))
                         for u in (k/18 for k in range(19))]
                    _tube(g,pts,[.0108]*19,red,8)
                prev=knot
    for y in (-31,-15,14,30):
        place(c,'双罩灯',lantern,-11.73,y,0,1,pi*.5)
        place(c,'阅读椅',seat,-12.92,y+2,0,1,-pi*.5)
    g.get()

def _paeonia(R):
    """Three planting distances. Individual compound leaves and nested folded petals."""
    u=R.uniform
    stem=flat('Paeonia | stem','6c6937',.71)
    leaves=[_leafmat('leaf '+a,a) for a in ('46602c','45602b','3a582f','658337','7e9342','5c732f')]
    flowers=[]
    for colors in [('fff6ef','f1e5cf','e9c6c4'),('fff2fa','f6a1bf','b84570'),
                   ('ec7b95','cb3c59','98153e'),('fbdde6','e889ac','c05478'),
                   ('c7476b','9c1440','732048'),('ffefcb','f8dcab','ee9b67')]:
        flowers.append([_leafmat('petal '+a,a,.54,.30) for a in colors])
    yellow=flat('Paeonia | pollen','efb345',.56)
    Z=Vector((0,0,1))
    def bush(j,level):
        c=bpy.data.collections.new('Paeonia • clump %02d'%j)
        g=Geo('Peony | Wind • compound leaves %02d'%j,c)
        a0=u(0,tau)
        hue=random.Random(7628+j)
        flowers_on=(0,3,2,4,2,3,1,0,4,2,3,1,0,3,2,4,1)[j]
        size=(8,12,15)[level]
        colors=flowers[(2,1,0,2,3,4,3,5,0,3,1,0,4,2,0,1,4)[j]]
        for k in range(size):
            a=k*2.399+a0
            r=.314*sqrt((k+.5)/size)
            tip=Vector((cos(a)*r,sin(a)*r,u(.722,.853)-r**1.8*1.36))
            root=Vector((tip.x*.18,tip.y*.18,0))
            g.rod(root,tip,.008 if level else .013,stem,4,.004)
            for row in range((3,4,5)[level]):
                t=.21+.67*row/(2+level)
                start=root.lerp(tip,t)
                angle=a+row*2.4+u(-.41,.41)
                d=Vector((cos(angle),sin(angle),u(.12,.68))).normalized()
                n=Z.cross(d).normalized()
                origin=start+d*.069
                if level:g.rod(start,origin,.0023,stem,3,.001)
                for l in ((-1,0,1) if level else (-1,1)):
                    vec=(d+n*(l*.84)+Z*u(-.45,.54)).normalized()*u(.121,.19)*(1 if level else 1.41)
                    edge=Z.cross(vec).normalized()*(u(.027,.042) if level else .054)
                    edge.z=u(-.014,.019)
                    b=origin if level else start
                    h=b+vec*.52
                    top=b+vec-Z*u(.003,.046)
                    m=R.choice(leaves[row//2:]) if row>=2 else R.choice(leaves[:4])
                    if level==2:
                        g.mesh([b,h-edge,h+edge,top,h+Z*.013,h-edge*.86+vec*.34,h+edge*.94+vec*.261],
                               [(0,1,4),(0,4,2),(1,5,4),(4,5,3),(2,4,6),(4,3,6)],m)
                    else:g.mesh([b,h-edge,top,h+edge],[(0,1,2),(0,2,3)],m)
            if k>=flowers_on:continue
            norm=(Z+Vector((u(-.62,.62),u(-.53,.53),0))*hue.uniform(.51,1.57)).normalized()
            lat=norm.orthogonal().normalized()
            other=norm.cross(lat)
            scale=u(.83,1.16)*hue.uniform(.75,1.19)
            opening=hue.uniform(.52,1.13)
            bloom=colors if k==0 or hue.random()<.76 else hue.choice(flowers)
            g.rod(tip,tip+norm*.032,.02,yellow,9,.018)
            n=(8,17,40)[level]
            for q in range(n):
                az=q*2.4
                d=lat*cos(az)+other*sin(az)
                side=norm.cross(d)
                depth=q/n
                radius=opening*scale*(.097-.076*depth)*u(.91,1.08)
                width=scale*(.031-.014*depth)*u(.85,1.14)
                height=scale*(.037+.035*depth+u(-.012,.019))*(1.69-.71*opening)
                m=bloom[min(2,int(depth*2.5+u(0,.43)))]
                if level!=2:
                    end=tip+norm*height+d*radius
                    left=tip+d*(radius*.64)+norm*(height*.78)
                    g.mesh([tip,left-side*width,end+side*width*.81,end-side*width*.83,left+side*width],
                           [(0,1,3),(0,3,2),(0,2,4)],m,True)
                    continue
                pts=[];faces=[]
                for s in range(4):
                    t=s/3
                    for l in range(5):
                        b=l/2-1
                        w=width*(.18+1.14*t-.55*t**5)
                        r=radius*(t**.79-.14*t*b*b)
                        z=height*(.51*t**.8+.49*t**1.8)-.007*t*b*b+t*t*u(-.004,.004)
                        pts.append(tip+d*r+side*w*b+norm*z)
                        if s and l:
                            h=len(pts)-1
                            faces.append((h-6,h-1,h,h-5))
                g.mesh(pts,faces,m,True)
            if level==2:
                for j1 in range(13):
                    at=tip+lat*u(-.01,.01)+other*u(-.01,.01)
                    g.rod(at,at+norm*u(.032,.051),.0014,yellow,4,.0019)
        # Give each cultivar a few different growth directions before baking
        # world-aligned wind, without consuming the planting layout RNG.
        variants=[]
        for i in range((1,2,3)[level]):
            import copy
            h=copy.copy(g)
            if i:
                h.c=bpy.data.collections.new(c.name+' · '+str(i))
                a=i*2.4+.38*sin(8*j+i)
                h.v=[(x*cos(a)-y*sin(a),y*cos(a)+x*sin(a),z*(.97+.11*sin(x*9+i+y*5))) for x,y,z in g.v]
            _motion(h.get(),(j*7+1)%34-6,(j*9+7)%44-22,.76,.078,j+.77*i)
            variants.append(h.c)
        return variants
    return [[bush(j,level) for j in r] for level,r in enumerate((range(5),range(5,11),range(11,17)))]

def _wisteria(c,R,dark,cream):
    # Western garden seating arbor, late spring trailing racemes.
    u=R.uniform
    g=Geo('牡丹园 | 西侧花架 • 木椽与石柱',c)
    post=stone('Arbor | aged masonry','d8d1be',.63,16,.42,.002)
    bark=stone('Arbor | vine','5f4936',.73,18,.57,.004)
    leaf=[_leafmat('Wisteria '+a,a) for a in ('74862f','86a243','4c702f','6f9533')]
    bloom=[_leafmat('Raceme '+a,a,.6,.31) for a in ('b49eca','dfcaeb','a999d3','ebdbef')]
    for x in (-10.54,-8.19):
        for y in (-11.3,-7.4,-3.5,.4):
            g.box(x,y,1.581,.28,.28,3.059,post)
            g.box(x,y,.173,.45,.45,.29,cream)
            g.box(x,y,2.99,.515,.48,.19,post)
            for z in (3.09,3.405):
                g.box(x,-5.45,z,.193,13.11,.153,post if z<3.2 else dark)
            def root(i):
                return x+.225*cos(i*.49),y+.225*sin(i*.49),.03+.14*i
            for j in range(24):g.rod(root(j),root(j+1),.046-.00094*j,bark,7)
    for i in range(29):
        g.box(-9.365,-12.05+i*.473,3.251,3.805,.135,.191,dark)
    g.get(.003,1)
    g=Geo('Peony | Wind • wisteria',c)
    for j in range(357):
        x=u(-11.15,-7.57);y=u(-11.96,.816)
        p=Vector((x,y,u(3.25,3.68)))
        for k in range(12):
            a=u(0,tau)
            base=p+Vector((u(-.12,.12),u(-.12,.12),u(-.11,.087)))
            d=Vector((cos(a),sin(a),u(-.6,.55)))*u(.135,.248)
            n=Vector((-d.y,d.x,u(-.08,.08)))*.28
            t=base+d*.58
            g.mesh([base,t-n,base+d,t+n],[(0,1,2),(0,2,3)],R.choice(leaf))
        if j%2==0:
            high=Vector((p.x,p.y,3.3))
            low=Vector((x+.047,y,u(2.744,3.142)))
            g.rod(high,low,.0026,leaf[0],4)
            for k in range(22):
                a=k*2.4
                d=Vector((cos(a),sin(a),-.574))*u(.042,.083)*(1.-.62*k/22)
                n=Vector((-d.y,d.x,.003))*.44
                t=high.lerp(low,k/22)
                g.mesh([t,t+d*.58-n,t+d,t+d*.58+n],[(0,1,2),(0,2,3)],R.choice(bloom))
    _motion(g.get(),-9,-6,1.1,.084,12,2.48)

def _acers(c,R):
    wood=flat('Acer | twigs','504034',.74)
    leaf=[_leafmat('Acer '+v,v,.55,.24) for v in ('84402b','87332b','894736','a65339','ba5738','ad443e')]
    bronze=[_leafmat('Acer | inner '+v,v,.575,.257) for v in
            ('654638','805040','59482c','784131','684436','6b5938')]
    detail=random.Random(6908)
    # Leader height, crown radius, fork height, windward lean, foliage depth,
    # and number of retained scaffolds. The north beds have light gaps between
    # higher, open forms and low spreading cultivars with pendant lateral limbs.
    habit=((2.61,1.13,.58, .34,.88,16),(3.12,.79,1.05,-.29,.69,13),
           (2.25,1.27,.33,-.23,1.12,17),(2.88,.93,.79,.38,.91,14),
           (1.97,1.02,.48,-.16,.92,14),(2.92,1.23,.41,.14,1.03,16),
           (2.54,.83,.93,-.41,1.28,12))
    maple=[]
    for j,(height,width,fork,lean,depth,keep) in enumerate(habit):
        # Retain the three original random streams for the rest of the garden.
        source=R if j<3 else random.Random(6457+141*j)
        u=source.uniform
        rv=detail.uniform
        az=rv(0,tau)
        along=Vector((cos(az),sin(az),0))
        side=Vector((-sin(az),cos(az),0))
        Z=Vector((0,0,1))
        col=bpy.data.collections.new('Acer palmatum %d'%j)
        g=Geo('Peony | Wind • Japanese maple %d'%j,col)
        crotch=along*(lean*.36)+Z*fork
        trunk=_bez([(0,0,-.027),side*.044+Z*fork*.25,
                    crotch-side*.061-Z*fork*.26,crotch],7)
        _tube(g,trunk,[.082-.041*(i/7)**.53 for i in range(8)],wood,11)
        leaders=[]
        for main in range((3,2,4,3,2,4,3)[j]):
            angle=az+2.401*main+rv(-.37,.39)
            d=Vector((cos(angle),sin(angle),0))
            base=trunk[7-main//2]
            radius=rv(.26,.59)*width
            h=fork+(height-fork)*rv(.43,.69)
            tip=Z*h+d*radius+along*lean
            leader=_bez((base,base+d*.135+Z*(h-fork)*.39,
                         tip-d*.18+side*rv(-.133,.13)-Z*.215,tip),7)
            _tube(g,leader,[.037-.024*i/7 for i in range(8)],wood,8)
            leaders.append((leader,d))
        for k in range(17):
            a=az+k*2.4+rv(-.413,.477)
            d=Vector((cos(a),sin(a),0))
            leader,orient=max(leaders,key=lambda pair:d.dot(pair[1]))
            r=u(.49,1.23)*width*(1+.188*cos(a-az)+.091*sin(3*a))
            start=leader[round(u(2.5,7.))]
            z=height+depth*(u(-.461,.38)-r*.43)+.239*cos(a-az+.77*j)
            z=max(start.z+.076,z)
            top=d*r+along*lean+Z*z
            mid=start.lerp(top,.519)+Vector((rv(-.147,.134),rv(-.115,.142),rv(-.073,.193)))
            shoulder=mid.lerp(top,rv(.213,.618))
            if k<keep:
                g.rod(start,mid,.017,wood,6,.011)
                g.rod(mid,top,.012,wood,6,.004)
            for l in range(5):
                rot=a+u(-1.275,1.275)
                out=Vector((cos(rot),sin(rot),u(-.49,.653)*depth))
                p=(top if l==0 else shoulder.lerp(top,rv(.279,.906)))+out*u(.256,.526)
                if k<keep:g.rod(top if not l else shoulder,p,.0073,wood,5,.0026)
                # Each group grows on five actual curving shoots. Distal
                # foliage is younger and not all shoot tips remain red.
                shoots=[]
                for m in range(30):
                    b=u(0,tau)
                    twig=Vector((cos(b)*u(.144,.407),sin(b)*u(.144,.407),u(-.241,.197)))
                    e=Vector((cos(b),sin(b),u(-.75,.55)))*u(.063,.122)
                    n=Vector((-e.y,e.x,u(-.061,.062)))
                    pigment=source.choice(leaf)
                    if k>=keep:continue
                    if m%5==0:
                        tip=p+twig
                        elbow=p.lerp(tip,.63)+Z*rv(.008,.091)
                        g.rod(p,elbow,.0031,wood,4,.0018)
                        g.rod(elbow,tip,.0018,wood,4,.00087)
                        shoots.append((elbow,tip))
                        end=tip
                    else:
                        elbow,tip=shoots[-1]
                        end=(p.lerp(elbow,rv(.623,1.)) if m%5<3 else elbow.lerp(tip,rv(.089,.947)))
                    if detail.random()<( .17,.36,.42,.295,.66,.32,.41)[j]:
                        pigment=detail.choice(bronze)
                    e.z-=.033*(depth-.7)
                    g.mesh([end,end+.086*e-.63*n,end+.27*e-.29*n,end+.63*e-.73*n,
                            end+.515*e-.173*n,end+e,end+.49*e+.161*n,end+.621*e+.692*n,
                            end+.224*e+.316*n,end+.086*e+.643*n],
                           [(0,1,2),(0,2,3,4),(0,4,5,6),(0,6,7,8),(0,8,9)],pigment)
        _motion(g.get(),2*j,18.+j,height,.124,j+9)
        maple.append(col)
    u=R.uniform
    planted=[]
    pockets=random.Random(76598)
    path=(Vector(PATHS[0][0])-Vector(LOTUS)).normalized()
    normal=Vector((-path.y,path.x))
    for i in range(24):
        for _ in range(35):
            x=u(-10.5,13.2);y=u(8.,34.3)
            if min(_dist((x,y),a,b) for a,b in PATHS)>2.15:
                cultivar=R.choice((0,1,2))
                size=u(.794,1.214);rot=u(-.343,.343)
                for attempt in range(23):
                    radius=.377+attempt*.337
                    pos=Vector((x+pockets.uniform(-radius,radius),y+pockets.uniform(-radius,radius)))
                    if not (-10.71<pos.x<13.84 and 7.6<pos.y<34.17):continue
                    if min(_dist(pos,a,b) for a,b in PATHS)<2.37:continue
                    delta=pos-Vector(LOTUS)
                    s=delta.dot(path);v=delta.dot(normal)
                    if (0<v<6.44 and 13.3<s<18.5) or (-6.1<v<0 and 19.1<s<25.2):continue
                    if any((pos-p).length<1.83+.246*size for p,j in planted):continue
                    blocked={j for p,j in planted if (pos-p).length<5.86}
                    choices=[k for k in range(len(maple)) if k not in blocked]
                    if not choices:continue
                    variant=choices[(cultivar+i+pockets.randrange(4))%len(choices)]
                    planted.append((pos,variant))
                    scale=(size*pockets.uniform(.844,1.16),size*pockets.uniform(.868,1.123),size)
                    place(c,'日本红枫',maple[variant],pos.x,pos.y,.033,scale,rot)
                    break
                break
    for x,y,size in [(17.82,-6.39,1.08),(14.21,-8.65,1.21),(20.66,-9.72,1.19),(19.84,-16.44,.84),(23.42,-14.21,.99),(16.52,-13.53,1.07)]:
        place(c,'日本红枫',R.choice(maple[:3]),x,y,.034,size,u(-.09,.09))

def _paths(c,R,gray,cream,dark):
    lawn=stone('Peony | lawn','717f43',.87,1.83,.882,.027,'turf.jpg',tint=.82,scale=1.86)
    slab=stone('Peony | sand-colored flags','d6caba',.67,22,.32,.0054,'stone.jpg',tiles=(.421,.421,0,.0041),tint=.32)
    _wet_stone(slab,'paving')
    road=stone('Peony | ash granite','c0b9ab',.66,18,.36,.005,'stone.jpg',tiles=(.347,.266,.5,.0028),tint=.31)
    rose=stone('Peony | eastern sidewalk','b6886f',.78,33,.32,.003,tiles=(.225,.113,.5,.003))
    g=Geo('牡丹园 | 草地 • 斜向园路和环形广场',c)
    g.box(0,0,.013,67.99,77.99,.042,lawn)
    for y in (-37.644,37.644):
        g.box(-1.2,y,.014,65.6,2.71,.068,road)
    g.box(-17.,0,.012,9.,77.984,.067,road)
    g.box(32.8,0,.022,2.4,77.997,.051,rose)
    for x,y,r,mat in [(-17.,-.5,9.34,road),(*LOTUS,6.1,slab),(*DIAL,4.96,slab)]:
        g.rod((x,y,.003),(x,y,.06),r,mat,96)
        g.ring(x,y,.061,r-.209,.21,gray)
        g.ring(x,y,.062,r-.338,.035,dark)
    g.rod((-17.,-.5,.042),(-17.,-.5,.135),5.67,lawn,80)
    g.ring(-17.,-.5,.137,5.67,.15,cream)
    _section(g,-17.,-.5,[(5.82,.045),(5.82,.137)],gray,88)
    for i,(a,b) in enumerate(PATHS):
        dx=b[0]-a[0];dy=b[1]-a[1]
        ang=atan2(dy,dx)
        length=math.hypot(dx,dy)
        g.box((b[0]+a[0])*.5,(b[1]+a[1])*.5,.021+.00031*i,length+.51,1.73,.063,slab,ang)
    g.get()
    g=Geo('牡丹园 | 园路边石 • 休息区铺砖',c)
    local=random.Random(71432)
    curbs=[stone('Peony | washed kerb '+v,v,.752,19,.561,.0028) for v in
           ('bab7aa','c6c0b1','bcb9ab','c7c5bb','b2b1a5')]
    for i,(a,b) in enumerate(PATHS):
        dx=b[0]-a[0];dy=b[1]-a[1]
        length=math.hypot(dx,dy)
        ang=atan2(dy,dx)
        first=5.1 if a==DIAL else 1.03
        last=length-(6.12 if b==LOTUS else .613)
        for j in range(int(first/.6),int(last/.6)):
            for side in (-1,1):
                x=a[0]+(.302+j*.6)*cos(ang)-side*.906*sin(ang)
                y=a[1]+(.302+j*.6)*sin(ang)+side*.906*cos(ang)
                if min([_dist((x,y),p,q) for p,q in PATHS if (p,q)!=(a,b)])<1.:continue
                g.box(x,y,.051+local.uniform(-.003,.002),local.uniform(.592,.598),
                      .092,.062,local.choice(curbs),ang+local.uniform(-.004,.004))
    for j in range(120):
        g.box(31.56,-38.655+j*.65,.064,.099,.647,.074,cream)
    for i in range(40):
        g.box(-9.37,-11.8+.312*i,.038,2.515,.306,.032,slab)
    for i in range(15):
        g.box(30.04,-34.+4.6*i,.037,2.76,.46,.036,slab)
    g.get(.0031,1)
    g=Geo('牡丹园 | 树下落叶',c)
    mats=[flat('Peony | leaf litter '+a,a,.79) for a in ('ae8540','926443','c2a450','766239','817135')]
    for _ in range(3140):
        x=R.uniform(-21.,31.8);y=R.uniform(-36.,36.)
        if (x-LOTUS[0])**2+(y-LOTUS[1])**2<9:continue
        dist=min(_dist((x,y),a,b) for a,b in PATHS)
        if dist<.62 and R.random()<.8:continue
        z=.055 if dist<.88 else (.047 if x<-12.5 else .035)
        a=R.uniform(0,tau);l=R.uniform(.028,.082)
        g.mesh([(x,y,z),_p(x,y,l*.61,a-.47,z+.002),_p(x,y,l,a,z+.006),_p(x,y,l*.61,a+.47,z+.002)],
               [(0,1,2),(0,2,3)],R.choice(mats))
    g.get()
    _bed_margin(c)

def _bed_margin(c):
    """Shed corollas accumulate in pockets against the kerb. Low rosettes
    grow among bent blades on the soil side of the same joints."""
    rng=random.Random(471249)
    u=rng.uniform
    flowers=[_leafmat('fallen petal '+s,s,.69,.218) for s in
             ('d7aeac','a75365','ddc7b7','b2606c','bca183','c09389')]
    leaves=[_leafmat('verge '+s,s,.67,.21) for s in
            ('78813f','566c38','8d9047','667438','797d3f','727032')]
    g=Geo('牡丹园 | 沿石积落的花瓣',c)
    h=Geo('Peony | Wind • 斜生草叶',c)
    zaxis=Vector((0,0,1))
    for j,(a,b) in enumerate(PATHS):
        if b!=LOTUS:continue
        d=Vector(b)-Vector(a)
        length=d.length
        d.normalize()
        n=Vector((-d.y,d.x))
        for side in (-1,1):
            pos=length-u(6.31,7.134)
            while pos>1.71:
                anchor=Vector(a)+d*pos
                if rng.random()<.647:
                    shade=rng.choice(flowers)
                    for _ in range(rng.randint(2,7)):
                        reach=.827-.344*rng.random()**3
                        v=anchor+d*u(-.246,.274)+n*(side*reach)
                        p=Vector((v.x,v.y,.05298+.00031*j))
                        angle=u(0,tau)
                        forward=Vector((cos(angle),sin(angle),0))
                        across=zaxis.cross(forward)
                        w=u(.007,.019)
                        height=u(.003,.011)
                        way=forward*u(.019,.049)
                        pts=[];faces=[]
                        for row in range(5):
                            t=row/4
                            breadth=w*(.21+.94*t-.381*t**6)
                            for i in range(5):
                                m=i*.5-1
                                point=p+way*(t-.5-.131*m*m*t*t)+across*breadth*m
                                point.z+=height*(.46*m*m+.681*t*t+.16*sin(9*t+m))+.001
                                px=point.xy-Vector(a)
                                overshoot=abs(px.dot(n))-.853
                                if overshoot>0:
                                    point.x-=n.x*side*overshoot
                                    point.y-=n.y*side*overshoot
                                    point.z+=.006*m*m
                                pts.append(point)
                                if i and row:
                                    k=len(pts)-1
                                    faces.append((k-6,k-1,k,k-5))
                        g.mesh(pts,faces,shade if rng.random()<.718 else rng.choice(flowers),True)
                for _ in range(rng.randint(1,3)):
                    base=anchor+d*u(-.439,.319)+n*side*u(.96,1.19)
                    p=Vector((base.x,base.y,.032))
                    flat_leaves=rng.random()<.347
                    for k in range(rng.randint(6,15)):
                        a1=u(0,tau)
                        outward=Vector((cos(a1),sin(a1),0))
                        across=zaxis.cross(outward)
                        size=u(.057,.158)
                        edge=across*(u(.009,.023) if flat_leaves else u(.002,.006))
                        tip=p+outward*size*u(.49,1.12)+zaxis*size*(u(.19,.71) if flat_leaves else u(.54,1.22))
                        arch=p.lerp(tip,.63)+zaxis*size*u(.19,.412)
                        h.mesh((p-edge*.12,p+edge*.12,arch+edge,arch-edge,tip),
                               ((0,1,2,3),(3,2,4)),rng.choice(leaves),True)
                pos-=u(1.022,3.661)
    g.get()
    _motion(h.get(),LOTUS[0],LOTUS[1],.166,.014,17,.031)

def _grove(c,R,lib):
    u=R.uniform
    trees=[]
    seats=[(o.location.xy.copy(), Vector((cos(o.rotation_euler.z),sin(o.rotation_euler.z))))
           for o in bpy.data.objects if o.name.startswith('阅读椅') and o.instance_collection]
    def avoid(px,py):
        for center,axis in seats:
            delta=Vector((px,py))-center
            if delta.length_squared>2.86:continue
            side=Vector((-axis.y,axis.x))
            lateral=delta.dot(side)
            if abs(delta.dot(axis))<1.307 and -.58<lateral<.898:
                return center+axis*delta.dot(axis)+side*(.978+.191*cos(5*px+3*py))
        return px,py
    def put(key,x,y,s=1,z=.028):
        return place(c,key,lib['ASSETS'][key],x,y,z,s,u(0,tau))
    for x,y,r in [(-17,-.5,1.24),(-31,-31,1.19),(-31,-23,1.33),(-31,-14,1.15),(-31,-6,1.24),
                  (-31,3,1.22),(-31,12,1.24),(-31,21,1.08),(-31,31,1.23)]:
        put('broad_far',x,y,r,.115 if x==-17 else .032)
    for i in range(13):
        put('shrub',-17+4.61*cos(tau*i/13),-.5+4.61*sin(tau*i/13),u(.86,1.33),.125)
    for i in range(26):
        y=-34.+2.61*i
        if abs(y)<9:continue
        put('hedge',-22.16,y,(1.31,2.71,1.24)).rotation_euler.z=0
    for x,y,s,key in [
        (4.3,2.4,1.12,'broad_near'),(18.4,-.7,1.19,'broad_near'),(9.7,7.3,1.06,'broad_peony'),
        (1.7,-6.2,1.21,'broad_near'),(5.6,-11.2,1.16,'broad_near'),(12.4,-10.7,1.05,'cedar_near'),
        (-3.31,4.3,1.16,'broad'),(21.7,5.4,1.14,'broad'),(25.1,-6,1.04,'cedar'),
        (-2.8,-13.8,1.01,'broad'),(-2.2,-28.,1.1,'cedar'),(1.43,-32.8,1.13,'broad'),
        (12.55,-19.4,1.01,'broad'),(14.62,-29.4,1.29,'broad'),
        (23.3,-32,1.21,'broad'),(21.5,-25,.9,'maple'),(21.2,-19,.85,'cedar'),
        (18.8,23.1,1.17,'broad'),(10.,27.4,1.13,'cedar'),(1.85,20.5,1.19,'broad'),
        (-7.2,13.7,1.13,'cedar'),(-8.51,24.61,1.34,'broad'),(-8.66,-31.,1.06,'broad')]:
        if min(_dist((x,y),a0,b) for a0,b in PATHS)<1.23:continue
        o=put(key,x,y,s)
        if key=='broad_peony':o.rotation_euler.z=pi-.176
        if key=='broad_near' and x==4.3:o.scale.x*=.896;o.scale.y*=.87
        trees.append((x,y))
    for i in range(10):
        x=u(28.25,30.6);y=-32.+7.14*i
        if min(_dist((x,y),a0,b) for a0,b in PATHS)<1.8:continue
        # The east border includes younger replacements and a double leader.
        # Heights, crown axes, clear stems and internode spacing all vary.
        key,ds,dy,lean={6:('maple',.93,.28,.51),
                        7:('cedar',.824,-.79,1.93),
                        8:('broad_peony',.951,-.42,-1.24),
                        9:('broad',1.017,.391,.29)}.get(i,('broad',1.,.0,.0))
        height=u(1.08,1.44)
        y+=dy
        o=put(key,x,y,(height*ds*(.91 if i%2 else 1.069),height*ds,height*ds*(1.08 if i%3 else .933)))
        o.rotation_euler.z+=lean
        trees.append((x,y))
    for x in (-3.,4.9,13.,21.2):
        put('broad',x,33.81,u(1.11,1.28))
        trees.append((x,33.81))
    for x,y,key,s in [(22,12,'maple',1.02),(14.13,16.8,'maple',1.3),(-1.4,10.5,'maple',.87),
                      (5.,14.,'maple',1.13),(18.,-13.,'maple',1.17),(3.,-18.3,'maple',1.02),
                      (-9.2,-17.2,'maple',1.31),(-8.,-27.,'maple',1.12)]:
        put(key,x,y,s)
        trees.append((x,y))
    clumps=_paeonia(R)
    def cultivar(lod,x,y):
        group=R.choice(clumps[lod])
        return group[int(abs(71*x+33*y))%len(group)]
    canopy=[o.location.xy.copy() for o in bpy.data.objects
            if o.name.startswith('日本红枫') and o.instance_collection]
    def growth(x,y):
        # Smaller plants in the shade, lush groups in breaks between crowns.
        if y<4.1:return .928+.136*sin(3.49*x+1.462*y)+.083*cos(2.181*x-.61*y)
        p=Vector((x,y))
        d2=min(((p-q).length_squared for q in canopy),default=100.)
        return max(.34,.935-.436*exp(-.234*d2)+.215*sin(.81*x-.76*y)+.153*sin(.276*x+.941*y)+.135*sin(1.9*x+2.51*y))
    count=[0,0,0]
    # Approximately 1.1 m rows, with breathing room between the beds.
    for j in range(61):
        for i in range(36):
            x=-10.89+i*1.156+u(-.23,.23)
            y=-34.66+j*1.146+u(-.24,.24)
            if -11.9<x<-7.15 and -13<y<2.:continue
            if y<-33.7 and x>24.:continue
            p=(x,y)
            ds=min(_dist(p,v,w) for v,w in PATHS)
            dl=math.dist(p,LOTUS)
            dd=math.dist(p,DIAL)
            if ds<1.75 or dl<6.5 or dd<5.26:continue
            if min(math.dist(p,t) for t in trees)<.73:continue
            void=sin(x*.54+y*.57)+.7*sin(y*.7-.18*x)+cos(.55*y-.54*x)
            if void<-1.18 and ds>3.4:continue
            if R.random()<.11:continue
            if ds<2.87 or dl<7.44 or dd<6.5:
                lod=2 if (dl<13.5 or dd<6.8 or ds<2.4 and y<-1) else 1
            elif dl<10:lod=1
            else:lod=0
            factor=u(.77,1.255)
            x,y=avoid(x,y)
            k=growth(x,y)
            place(c,'牡丹 • 芍药',cultivar(lod,x,y),x,y,.032,(factor*k,u(.83,1.17)*k,u(.70,1.24)*k),u(-pi,pi))
            count[lod]+=1
    # Additional pairs of plants with an informal edge along the four diagonals.
    for ii,(p,t) in enumerate(PATHS):
        if t!=LOTUS:continue
        d=(Vector(t)-Vector(p)).normalized()
        n=Vector((-d.y,d.x))
        length=math.dist(t,p)
        for sign in (-1,1):
            cur=6.58
            while cur<length-1.6:
                xx,yy=Vector(t)-d*cur+sign*n*u(1.336,1.567)
                k=2 if cur<17.8 else 1
                if xx<-11.9 or yy>35.51:break
                if not (-11.9<xx<-7.15 and -13<yy<2):
                    if 4.1<yy<35.1 and xx>-11.39:
                        s=.446*sin(.928*cur+ii+sign)+.219*cos(2.37*cur+sign)
                        spill=.112+.177*sin(cur*.917+ii)
                        xx,yy=Vector((xx,yy))+d*s+sign*n*spill
                    denom=u(.78,1.21)
                    xx,yy=avoid(xx,yy)
                    vigor=growth(xx,yy)
                    place(c,'园路牡丹 • 芍药',cultivar(k,xx,yy),xx,yy,.039,(denom*vigor,denom*vigor,u(.692,1.32)*vigor),u(-pi,pi))
                    count[k]+=1
                cur+=u(.796,1.044)
    c['Peony plants LOD 0,1,2']=count
    # Grass between kerbs and woody plants, separate ribbons fixed at the roots.
    grass=[_leafmat('Fescue '+v,v,.68,.24) for v in ('697e32','8a9e41','6d8d38','83964d','537127')]
    for i,(p,t) in enumerate(PATHS):
        if t!=LOTUS:continue
        d=(Vector(t)-Vector(p)).normalized();n=Vector((-d.y,d.x))
        g=Geo('Peony | Wind • fescue %d'%i,c)
        for sign in (-1,1):
            for _ in range(int((math.dist(t,p)-7.1)*26)):
                center=Vector(t)-d*u(6.22,math.dist(t,p)-1.)+sign*n*u(.978,2.44)
                if center.x<-11.9:continue
                for j in range(10):
                    x,y=center+Vector((u(-.11,.11),u(-.11,.11)))
                    a=u(0,tau)
                    w=u(.005,.015)
                    r=u(.028,.112)
                    h=u(.041,.151)
                    g.mesh([(x+w*cos(a),y+w*sin(a),.034),(x-w*cos(a),y-w*sin(a),.034),
                            (x+r*sin(a),y-r*cos(a),.034+h)],[(0,1,2)],R.choice(grass))
        _motion(g.get(),(p[0]+t[0])*.5,(p[1]+t[1])*.5,.137,.044,11+i,.03)
    for i in range(840):
        x=u(-11.3,31.2);y=u(-35.6,35.6)
        if -11.9<x<-7.15 and -13<y<2.:continue
        if math.dist((x,y),LOTUS)<6.15 or math.dist((x,y),DIAL)<5.11:continue
        ds=min(_dist((x,y),v,w) for v,w in PATHS)
        if ds<1.04:continue
        put('grass',x,y,u(.66,1.04),.033)


    # Raised patches of loam around the root crowns, dry leaf litter, and
    # tufted grass through the beds. Clip the clumps to path and pool edges.
    field=random.Random(613927)
    fur=field.uniform
    ground=Geo('牡丹园 | 根际、落叶与覆土',c)
    mulch=[stone('牡丹园 | 湿土 '+hex,hex,.84,9.32,.67,.0047,'gravel.jpg',None,.55,1.27)
           for hex in ('4e402f','615034','554731','605538','3e3929')]
    dry=[stone('牡丹园 | 草根 '+col,col,.74,26,.25,.0009) for col in ('a38e54','857044','baa574','67492f')]
    for item in list(c.objects):
        if not item.name.startswith(('牡丹 • 芍药','园路牡丹 • 芍药','日本红枫','broad','maple','cedar')):continue
        x,y,z=item.location
        if x<-11.7 or x>30.9:continue
        size=fur(.13,.36)*min(item.scale.z,1.22)
        if item.name.startswith(('broad','maple','cedar')):size+=.252
        h=fur(.042,.065)
        n=11;points=[(x,y,h)]
        for i in range(n):
            theta=i*tau/n
            r=size*fur(.77,1.27)
            points.append((x+r*cos(theta),y+r*sin(theta)*.784,.033+fur(-.004,.008)))
        ground.mesh(points,[(0,i+1,(i+1)%n+1) for i in range(n)],field.choice(mulch),True)
        for j in range(5):
            phi=fur(-pi,pi)
            vx=x+size*cos(phi)*1.2;vy=y+size*sin(phi)
            z=fur(.037,.053)
            angle=fur(-pi,pi)
            p=Vector((vx,vy,z))
            d=Vector((cos(angle),sin(angle),.13))*fur(.027,.092)
            side=Vector((-d.y,d.x,0))*fur(.13,.38)
            ground.mesh([p,p+.5*d+side,p+.54*d+Vector((0,0,.012)),p+.5*d-side,p+d],
                        [(0,1,2),(0,2,3),(1,4,2),(2,4,3)],field.choice(dry))
    ground.get()
    for cell,(x0,y0,dx,dy) in enumerate([(-4.,-15.,16.,16.),(12.,-15.,17.,16.),(-5.,1.,16.,18.),(11.,1.,19.,18.),(-6.,19.,16.,14.),(10.,19.,19.,14.)]):
        turf=Geo('牡丹园 | 林下草本 '+str(cell),c)
        for j in range(1950):
            x=x0+fur(0,dx);y=y0+fur(0,dy)
            if math.dist((x,y),LOTUS)<6.23 or math.dist((x,y),DIAL)<5.17:continue
            if min(_dist((x,y),p,q) for p,q in PATHS)<1.11:continue
            local=.94+.32*cos(x*1.733+y*.415)+.31*sin(y*3.21-x*2.03)
            for k in range(field.randrange(5,12)):
                theta=fur(-pi,pi)
                px=x+fur(-.123,.123);py=y+fur(-.123,.123)
                h=fur(.038,.148)*local
                r=fur(.027,.097)
                w=fur(.0038,.0117)
                tip=Vector((r*cos(theta),r*sin(theta),h))
                side=Vector((-w*sin(theta),w*cos(theta),0))
                base=Vector((px,py,.031))
                mid=base+tip*.47+Vector((0,0,h*.212))
                mat=field.choice(dry) if field.random()<.092 else field.choice(grass)
                turf.mesh([base-side,base+side,mid+side*.78,mid-side*.78,base+tip],
                          [(0,1,2,3),(3,2,4)],mat,True)
        ob=turf.get()
        if ob:_motion(ob,x0+dx*.5,y0+dy*.5,.188,.037,39+cell,.033)

def peony(lib):
    R=random.Random(19460428)
    c=group('牡丹园 | 教九花园 • 四月下旬')
    gray=stone('Peony | dressed granite','a7a59e',.61,36,.47,.002)
    cream=stone('Peony | warm pale stone','d7d1bf',.53,24,.34,.0021)
    dark=stone('Peony | basalt','54534b',.61,23,.42,.002)
    brass=flat('Peony | aged gold','a27e46',.44,.38)
    _paths(c,R,gray,cream,dark)
    _fountain(group('莲池 • 涌泉',c),R,gray,cream,dark,brass)
    _monuments(group('日晷 • 节气鼓 • 题碑',c),gray,cream,dark,brass)
    _fixture(group('阅读区 • 照明 • 绳栏',c),R,dark,brass,gray)
    _wisteria(c,R,dark,cream)
    _acers(c,R)
    _grove(group('古树 • 芍药 • 牡丹',c),R,lib)
    return c

def create(lib):
    """Biology garden. Northern research courtyards, central greenhouse and eastern beds."""
    R=random.Random(20250428)
    u=R.uniform
    c=group('生物园 | 实验温室 • 教学圃')
    a=lib['ASSETS']
    stucco=stone('Biology | lime wash','c2bfb6',.69,8,.33,.003)
    warm=stone('Biology | warm plaster','d1c8bc',.68,14,.24,.003)
    curb=stone('Biology | flamed curb','c3c1b8',.61,28,.31,.0027)
    roof=stone('Biology | gray clay roof','676663',.61,32,.52,.002)
    ridge=stone('Biology | gray coping','827f78',.62,12,.41,.0023)
    band=stone('Biology | concrete skirt','89857e',.68,22,.36,.002)
    metal=flat('Biology | graphite frame','393b3b',.38,.58)
    al=flat('Biology | silver extrusion','a4a5a1',.46,.54)
    rail=flat('Biology | oxidized steel','575b55',.52,.51)
    mesh=flat('Biology | glazing bar','e4e2dc',.54,.26)
    glazing=[flat('Biology | window '+a,a,.184,.39,.218) for a in ['4b5654','728382','445452','263430']]
    green=[flat('Biology | diffuse glass '+a,a,.197,.18,.463) for a in ['acbcaf','9eaba1','c1cbc5','bdc6bc']]
    pavement=stone('Biology | court pavers','c1bcb2',.67,14,.41,.004,'stone.jpg',tiles=(.385,.385,0,.0024))
    soil=stone('Biology | tilled soil','856249',.84,3,.59,.026,'gravel.jpg',tint=.59,scale=2.76)
    lawn=stone('Biology | ground cover','829657',.84,6,.55,.014,'turf.jpg',tint=.69,scale=3.66)
    path=stone('Biology | courtyard footway','afa597',.65,13,.33,.005,'stone.jpg',tiles=(.31,.166,.5,.0028))
    g=Geo('生物园 | 前坪 • 温室北院 • 苗床田埂',c)
    g.box(0,0,.011,191.99,69.995,.045,lawn)
    for x,y,w,d in ((-35.4,19.25,88.28,31.49),(-34.,-27.96,52.5,12.94),(7.25,0,6.7,69.99),
                    (42.79,21.0,64.4,26.8),(-33.,-4.95,74.5,3.05),(-32.,-14.3,2.4,17.4),
                    (44.,-2.3,67.1,3.4),(11.9,-18.42,3.3,32.1),(77.03,10.1,4.,31.8)):
        g.box(x,y,.025,w,d,.05+(x%3)*.001,pavement)
    # Small surface details separate the hard courtyards from research beds.
    for y in (-30,-22,-12,-3,6,14,23,31):
        g.rod((7.13,y,.04),(7.13,y,.06),.337,rail,18)
        g.ring(7.13,y,.062,.289,.024,band,24)
        for i in range(4):
            g.box(7.13,y-.115+.079*i,.062,.306,.022,.004,metal)
    for x,y in [(-70,14),(-61,14),(-51,14),(-42,14),(-31,14),(-23,14),(-12,14),(-3,14),
                (22.,15.),(32.,15.),(42.,15.),(52.,15.),(62.,15.)]:
        g.box(x,y,.048,3.2,3.3,.044,soil)
        for sign in (-1,1):
            g.box(x+1.61*sign,y,.061,.101,3.43,.068,curb)
            g.box(x,y+1.659*sign,.061,3.18,.095,.068,curb)
        place(c,'院树',a['broad_far'],x,y,.06,u(.75,1.26),u(0,tau))
    g.get()
    shell=Geo('生物园 | 教研平房 • 灰瓦双坡与院墙',c)
    detail=Geo('生物园 | 屋瓦 • 断桥铝窗 • 雨落管',c)
    def building(x,y,w,d,h,mat,tiles=True):
        v=shell
        v.box(x,y,h/2+.021,w,d,h,mat)
        v.box(x,y,.285,w+.049,d+.049,.48,band)
        v.box(x,y,h-.053,w+.291,d+.244,.176,curb)
        if tiles:
            rise=d*.151
            for j in (-1,1):
                e=y+j*(d*.5+.35)
                b=x-w/2-.245
                p=x+w/2+.245
                v.poly([(b,e,h),(p,e,h),(p,y,h+rise),(b,y,h+rise)][::(-j)],roof)
                v.box(x,e,h-.045,w+.604,.134,.12,ridge)
                v.box(x,e+.064*j,h-.082,w+.588,.073,.113,rail)
                for k in range(int((w+.498)/.191)+1):
                    a=b+k*.191
                    detail.rod((a,e,h+.004),(a,y,h+rise+.004),.049,ridge if k%9 else roof,5)
                for k in range(-1,2):
                    px=x+k*(w*.5-.398)
                    detail.rod((px,e-.25*j,.154),(px,e-.25*j,h-.07),.046,al,8)
                    detail.rod((px,e-.25*j,h-.13),(px,e,h-.1),.046,al,8)
            for sign in (-1,1):
                edge=x+sign*(w*.5+.013)
                v.poly([(edge,y-d*.5,h-.014),(edge,y+d*.5,h-.014),(edge,y,h+rise)],mat)
            detail.rod((x-w/2-.33,y,h+rise),(x+w/2+.33,y,h+rise),.133,ridge,8)
        else:
            v.box(x,y,h+.031,w+.36,d+.35,.183,ridge)
            v.box(x,y,h+.174,w+.213,d+.22,.144,curb)
            v.box(x,y,h+.229,w-.225,d-.238,.064,roof)
        count=max(1,int(w/3.14))
        for side in (-1,1):
            q=y+side*(d*.5+.028)
            for i in range(count):
                xx=x-w*.5+(i+.5)*w/count
                door=i%6==2 or i==0 and count<3
                width=1.64 if door else 1.87
                bottom=.144 if door else .923
                top=h-.474
                z=(bottom+top)*.5
                hei=top-bottom
                detail.box(xx,q,z,width,.104,hei,metal)
                detail.box(xx,q+.054*side,z,width-.126,.019,hei-.132,R.choice(glazing))
                detail.box(xx,q+.079*side,top-.44,width,.035,.055,metal)
                detail.box(xx,q+.08*side,z,.056,.038,hei,metal)
                if door:
                    for sign in (-1,1):
                        detail.box(xx+sign*.106,q+side*.141,1.176,.018,.033,.42,al)
                    detail.box(xx,q+side*.3,.087,width+.56,.691,.124,band)
                    detail.box(xx,q+side*.34,top+.095,width+.51,.869,.079,al)
                else:
                    detail.box(xx,q+.065*side,bottom,width+.164,.187,.092,curb)
                    if i%5==1:
                        detail.box(xx+1.259,q+.181*side,2.23,.678,.381,.55,mesh)
                        detail.rod((xx+1.224,q+.36*side,2.23),(xx+1.224,q+.382*side,2.23),.212,band,14)
                        for jj in range(7):
                            detail.box(xx+1.226,q+.391*side,2.078+jj*.05,.421,.018,.019,mesh)
    for args in [(-49.19,23.64,18.09,7.87,3.48,warm,True),(-21.84,23.64,17.76,7.87,3.48,warm,True),
                 (-35.44,23.52,9.44,12.85,4.52,stucco,False),
                 (-36.9,-27.69,44.95,8.39,3.51,stucco,True),(-58.,-22.34,4.55,5.88,3.32,warm,False),
                 (36.75,25.74,38.,10.8,3.73,stucco,False),(43.36,3.88,59.33,8.07,3.42,warm,True),
                 (-69.,3.84,8.25,12.69,3.27,warm,False),(-2.38,3.84,5.56,12.66,3.14,stucco,False)]:
        building(*args)
    shell.get(.009,1)
    detail.get()
    g=Geo('生物园 | 连栋温室 • 透光屋面及薄壁钢桁架',c)
    foliage=[flat('Bio | young leaf '+v,v,.61) for v in ['6e8839','7e9b53','789042','709249','71883c']]
    for row in (0,1):
        x0=-65.1;pitch=1.576;count=38
        x1=x0+count*pitch
        y=.78+6.07*row
        for x in (x0,x1):
            g.poly([(x,y-3.04,3.17),(x,y+3.04,3.17),(x,y,4.62)],green[2])
            g.rod((x,y,3.12),(x,y,4.62),.048,mesh,6)
            for sign in (-1,1):
                g.rod((x,y+sign*3.04,3.17),(x,y,4.62),.048,mesh,6)
        for side in (-1,1):
            edge=y+side*3.037
            g.rod((x0,edge,3.16),(x1,edge,3.16),.077,al,7)
            for i in range(count):
                x=x0+i*pitch
                g.poly([(x,edge,3.17),(x+pitch,edge,3.17),(x+pitch,y,4.62),(x,y,4.62)][::(-side)],R.choice(green))
                g.rod((x,edge,3.17),(x,y,4.62),.034,mesh,6)
                if (side==1 and row==1) or (side==-1 and row==0):
                    g.box(x,edge,1.595,.061,.086,3.162,al)
                    g.poly([(x,edge,.4),(x+pitch,edge,.4),(x+pitch,edge,3.17),(x,edge,3.17)][::(-side)],R.choice(green))
                    g.box(x+pitch*.5,edge,.253,pitch,.16,.442,band)
                    g.box(x+pitch*.5,edge,2.53,pitch,.088,.055,al)
            for j in (1,2):
                g.rod((x0,edge-side*1.012*j,3.17+.484*j),(x1,edge-side*1.012*j,3.17+.484*j),.032,al,5)
        g.rod((x0,y,4.62),(x1,y,4.62),.061,al,7)
        for i in range(0,count,3):
            x=x0+i*pitch
            g.rod((x,y-3.04,3.128),(x,y+3.04,3.128),.046,al,5)
            g.rod((x,y,3.128),(x,y,4.61),.034,al,5)
            g.rod((x,y+3.04,0),(x,y+3.04,3.128),.071,rail,6)
        for side in (-1,1):
            g.box((x0+x1)/2,y+side*1.34,.634,x1-x0-.5,1.66,.154,soil)
            for j in range(58):
                x=x0+1.+j
                yy=y+side*1.34
                g.rod((x,yy,.71),(x,yy,1.52),.019,foliage[0],5)
                for k in range(19):
                    z=u(.77,1.53)
                    az=u(0,tau)
                    g.mesh([(x,yy,z),_p(x,yy,.34,az-.37,z+.114),_p(x,yy,.531,az,z+.027),
                            _p(x,yy,.34,az+.37,z+.122)],[(0,1,2),(0,2,3)],R.choice(foliage))
    g.get()
    g=Geo('生物园 | 东圃田垄 • 苗床 • 防护网围栏',c)
    for i in range(11):
        shoots=Geo('Bio | Wind • 实验苗 %02d'%i,c)
        for j in range(3):
            x=16.66+i*5.53;y=-9.5-9.58*j
            g.box(x,y,.089,4.82,8.61,.11,soil)
            color=R.choice(foliage)
            for m in range(6):
                xx=x-1.976+m*.79
                g.box(xx,y,.136,.664,8.23,.128,soil)
                if (i*7+j)%5==0:continue
                for n in range(18):
                    x0=xx+u(-.05,.05);y0=y-3.91+n*.455
                    for b in range(4):
                        az=tau*b/4+u(-.4,.4)
                        shoots.mesh([(x0,y0,.194),_p(x0,y0,.16,az-.614,u(.29,.48)),
                                _p(x0,y0,.255,az,u(.26,.51)),_p(x0,y0,.163,az+.642,u(.285,.468))],
                                [(0,1,2),(0,2,3)],color)
            g.rod((x-2.11,y-3.96,.133),(x-2.11,y-3.96,.853),.014,rail,5)
            g.box(x-2.11,y-3.96,.792,.284,.018,.163,mesh)
        _motion(shoots.get(),x,-19.,.315,.053,i,.196,True)
    for x1,y1,x2,y2 in [(-94,-34,-94,34),(-94,-34,1,-34),(-94,34,1,34),
                        (13,-34,78,-34),(78,-34,78,-4),(13,34,73,34)]:
        n=int(math.hypot(x2-x1,y2-y1)/2.92)
        for j in range(n+1):
            x=x1+(x2-x1)*j/n;y=y1+(y2-y1)*j/n
            g.rod((x,y,.024),(x,y,1.758),.037,rail,6)
        for z in (.22,1.14,1.64):
            g.rod((x1,y1,z),(x2,y2,z),.028,rail,6)
    g.get()
    for j in range(10):
        place(c,'西侧乔木',a['broad_far'],-90+u(-2,2),-30+j*6.5,.029,u(1.03,1.31),u(0,tau))
        place(c,'西侧常绿',a['cedar_far'],-81+u(-2,2),-30+j*6.5,.029,u(.68,1.1),u(0,tau))
        if j<8:
            place(c,'南苑乔木',a['broad_far'],-72+9.61*j,-9+u(-2,2),.028,u(.83,1.35),u(0,tau))
            place(c,'南苑乔木',a['broad_far'],-73+9.61*j,-18+u(-2,2),.028,u(.87,1.25),u(0,tau))
    sprout(lib,c)
    return c

# Germination vignette. Millimetres inside a single instanced collection preserve
# leaf edges, water menisci and epidermal hairs independently of the campus origin.
SPROUT=(44.704,-9.5,.200)
SPROUT_A=radians(217.)
def sprout_point(p):
    return Vector(SPROUT)+Matrix.Rotation(SPROUT_A,3,'Z')@Vector(p)*.001

def _skin(name,c,rough,trans=0.,scale=1.,grain=.04,dev=.35):
    m=_leafmat('Bean • '+name,c,rough,trans) if trans else flat('Bean • '+name,c,rough)
    nt=m.node_tree;p=nt.nodes['Principled BSDF'];nx=p.location.x
    # Use the undeformed specimen as a reference. A position lookup alone
    # would make freckles appear to slide over the lamina as the leaf flexes.
    rest=node(nt,'ShaderNodeAttribute',nx-1170,-143,attribute_name='bean_rest')
    def noise(s,y):
        n=node(nt,'ShaderNodeTexNoise',nx-815,y)
        seti(nt,n,'Vector',rest.outputs['Vector']);seti(nt,n,'Scale',s)
        seti(nt,n,'Detail',3.4);seti(nt,n,'Roughness',.67)
        return n.outputs['Fac']
    light=noise(scale,240)
    fine=noise(scale*11,-139)
    shade=lambda a:(*(f*a for f in srgb(c)),1.)
    col=mix(nt,shade(1.-dev),shade(1.+dev),light,x=nx-481,y=236)
    if name.startswith(('soil ','grain ')):
        # Millimetre space. Dark pores and intermittent, slightly warped
        # contraction cracks share their relief with the pigment variation.
        is_sand=name.startswith('grain ')
        def math2(mode,a,b,x,y):
            n=node(nt,'ShaderNodeMath',nx+x,y,operation=mode)
            seti(nt,n,0,a);seti(nt,n,1,b)
            return n.outputs[0]
        def ramp(value,a,b,c1,c2,x,y):
            n=node(nt,'ShaderNodeMapRange',nx+x,y)
            for i,z in enumerate((value,a,b,c1,c2)):seti(nt,n,i,z)
            return n.outputs[0]
        warp=node(nt,'ShaderNodeTexNoise',nx-1760,-720)
        seti(nt,warp,'Vector',rest.outputs['Vector'])
        seti(nt,warp,'Scale',1.43);seti(nt,warp,'Detail',2.9)
        deform=node(nt,'ShaderNodeVectorMath',nx-1530,-765,operation='SCALE')
        seti(nt,deform,'Scale',.361);seti(nt,deform,0,warp.outputs['Color'])
        offset=node(nt,'ShaderNodeVectorMath',nx-1310,-758,operation='ADD')
        seti(nt,offset,0,deform.outputs[0]);seti(nt,offset,1,rest.outputs['Vector'])
        fissure=node(nt,'ShaderNodeTexVoronoi',nx-1110,-774,feature='DISTANCE_TO_EDGE')
        seti(nt,fissure,'Vector',offset.outputs[0]);seti(nt,fissure,'Scale',.691)
        slit=ramp(fissure.outputs['Distance'],.005,.038,.92,0.,-879,-706)
        porous=noise(3.86,-1127)
        pits=ramp(porous,.586,.704,.0,.939,-624,-1031)
        gaps=math2('MULTIPLY',slit,ramp(light,.352,.561,.882,.0,-591,-654),-349,-637)
        shadows=math2('MAXIMUM',gaps,pits,-98,-619)
        tint=ramp(warp.outputs['Fac'],.375,.72,.009,.412,-609,739)
        ochre=(*srgb('b29c79' if is_sand else '966641'),1.)
        substrate=mix(nt,col,ochre,tint,x=nx-330,y=618)
        col=mix(nt,substrate,shade(.139 if not is_sand else .468),shadows,x=nx-108,y=501)
        fine=math2('SUBTRACT',fine,math2('MULTIPLY',shadows,1.13,-32,-961),-172,-334)
        seti(nt,p,'Roughness',ramp(porous,.325,.659,.56 if is_sand else .707,.926,-111,931))
        seti(nt,p,'Specular IOR Level',.293 if is_sand else .201)
    if name.startswith('leaf ') or name=='cotyledon' or name=='cracked testa':
        islands=noise(1.93,-590)
        mask=node(nt,'ShaderNodeValToRGB',nx-614,-611)
        a,b=mask.color_ramp.elements
        a.position,b.position=(.566,.727) if name=='cracked testa' else (.604,.729)
        seti(nt,mask,0,islands)
        pale='c19357' if name=='cracked testa' else 'bfce58'
        col=mix(nt,col,(*srgb(pale),1.),mask.outputs[0],x=nx-286,y=445)
        if name=='cotyledon':
            # Patchy depletion of the storage tissue. The cuticle loses its
            # gloss unevenly as reserves are transferred to the first leaves.
            dry=node(nt,'ShaderNodeValToRGB',nx-735,663)
            a,b=dry.color_ramp.elements
            a.position=.448;b.position=.669
            a.color=(.01,.01,.01,1.);b.color=(.617,.617,.617,1.)
            seti(nt,dry,0,light)
            col=mix(nt,col,(*srgb('c1af5b'),1.),dry.outputs[0],x=nx-246,y=717)
            wax=node(nt,'ShaderNodeMapRange',nx-496,-907)
            seti(nt,wax,0,light);seti(nt,wax,1,.315);seti(nt,wax,2,.692)
            seti(nt,wax,3,.404);seti(nt,wax,4,.664)
            seti(nt,p,'Roughness',wax.outputs[0])
        if name.startswith('leaf '):
            network=node(nt,'ShaderNodeTexVoronoi',nx-888,725,feature='DISTANCE_TO_EDGE')
            seti(nt,network,'Vector',rest.outputs['Vector']);seti(nt,network,'Scale',2.61)
            gain=node(nt,'ShaderNodeMapRange',nx-633,731)
            seti(nt,gain,0,network.outputs['Distance'])
            seti(nt,gain,2,.093);seti(nt,gain,3,.232);seti(nt,gain,4,0.)
            col=mix(nt,col,(*srgb('c0cf69'),1.),gain.outputs[0],x=nx-190,y=722)
            coeff=node(nt,'ShaderNodeMapRange',nx-419,-721)
            seti(nt,coeff,0,islands);seti(nt,coeff,1,.27);seti(nt,coeff,2,.692)
            seti(nt,coeff,3,.361);seti(nt,coeff,4,.664)
            seti(nt,next(v for v in nt.nodes if v.type=='MIX_SHADER'),0,coeff.outputs[0])
    seti(nt,p,'Base Color',col)
    if trans:
        t=next(q for q in nt.nodes if q.type=='BSDF_TRANSLUCENT')
        seti(nt,t,0,col)
    bump=node(nt,'ShaderNodeBump',nx-250,-260)
    seti(nt,bump,'Height',fine)
    seti(nt,bump,'Strength',.631)
    seti(nt,bump,'Distance',grain*.001)
    seti(nt,p,'Normal',bump.outputs[0])
    return m

def _tube(g,p,r,m,n=11):
    """Continuous parallel transport frames, avoiding segment-end highlights."""
    pts=[];faces=[];axis=None
    for i,q in enumerate(p):
        d=(p[min(i+1,len(p)-1)]-p[max(i-1,0)]).normalized()
        if axis is None:axis=d.orthogonal().normalized()
        else:axis=(axis-d*axis.dot(d)).normalized()
        cross=d.cross(axis)
        for k in range(n):
            a=tau*k/n
            pts.append(q+r[i]*(axis*cos(a)+cross*sin(a)))
            if i:
                j=i*n+k;b=i*n+(k+1)%n
                faces.append((j-n,b-n,b,j))
    g.mesh(pts,faces,m,True)

def _bez(points,n):
    a,b,c,d=map(Vector,points)
    return [a*(1-t)**3+b*(3*t*(1-t)**2)+c*(3*t*t*(1-t))+d*t**3 for t in (i/n for i in range(n+1))]

def _sphere(g,p,x,y,z,m,n=20,k=13,shape=None):
    pts=[];faces=[]
    for j in range(k+1):
        t=pi*(j+.001)/(k+.002)-pi*.5
        for l in range(n):
            a=tau*l/n;u=cos(t)*cos(a);v=cos(t)*sin(a);w=sin(t)
            if shape:u,v,w=shape(u,v,w)
            pts.append(p+x*u+y*v+z*w)
            if j:
                index=j*n+l;b=j*n+(l+1)%n
                faces.append((index-n,b-n,b,index))
    faces.append(tuple(reversed(range(n))))
    faces.append(tuple(range(n*k,n*(k+1))))
    g.mesh(pts,faces,m,True)

def _rest(o):
    import numpy as np
    v=np.empty(len(o.data.vertices)*3,'f')
    o.data.vertices.foreach_get('co',v)
    o.data.attributes.new('bean_rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',v)

def _seedwind(o,seed=0.):
    from array import array
    _rest(o)
    n=len(o.data.vertices)
    a=array('f',[0.])*int(n*3)
    o.data.vertices.foreach_get('co',a)
    o.shape_key_add(name='Rest',from_mix=False)
    for mode in (0,1):
        key=o.shape_key_add(name=('柔茎 • 风压','叶端 • 颤动')[mode],from_mix=False)
        key.slider_min=-1
        delta=array('f',a)
        for j in range(0,len(a),3):
            x,y,z=a[j:j+3]
            h=max(0,min(1.25,(z-2)/33.))**1.832
            # Rotate world ENE into the local specimen axes.
            arc=h*(1.18+.017*x) if not mode else .221*h*sin(x*.076+y*.122+.04*z)
            delta[j]-=arc*.901
            delta[j+1]+=arc*.466
            delta[j+2]+=arc*((.26 if not mode else 1.04)*sin(.112*x+.095*y))
        key.data.foreach_set('co',delta)
        for f in range(1,1453,5):
            t=(f-1)/24
            p=gust(t,x=SPROUT[0]-567,y=SPROUT[1]+710,z=.227)
            key.value=p if not mode else (.24+.83*p)*sin(10.121*t+seed+.32*sin(3*t))
            key.keyframe_insert('value',frame=f)

def _leaf_response(o,regions,pendant=None):
    """Damped petiole bending and torsion. Leaf hairs, tissues and water
    share a root frame, with separate capillary motion at the free surface."""
    from wind import samples
    import numpy as np
    f=np.arange(-48,1446)
    t=(f-1)/24.
    env=np.array([gust(v,x=SPROUT[0]-567,y=SPROUT[1]+710,z=.227) for v in t])
    def spring(force,hz,damping):
        w=tau*hz
        state=0.;vel=0.;result=[]
        for drive in force:
            for _ in range(5):
                vel+=((drive-state)*w*w-2*damping*w*vel)/120
                state+=vel/120
            result.append(state)
        return np.array(result)
    def bake(label,xyz,sig):
        key=o.shape_key_add(name=label,from_mix=False)
        key.slider_min=-1.5;key.slider_max=1.5
        key.data.foreach_set('co',xyz.ravel())
        samples(key,'value',f[42:],sig[42:])
    verts=np.empty((len(o.data.vertices),3),'f')
    o.data.vertices.foreach_get('co',verts.ravel())
    for sign,(i,j) in regions.items():
        # Position in mm relative to the central node. The two blades have
        # unequal lengths; the pendant on the left adds mass and damping.
        u=verts[i:j]-np.array((.84,.129,25.68),'f')
        x,y,z=u.T
        load=env*(.32*np.sin((9.54+sign*1.65)*t+sign+.81*np.sin(t*2.72))
                  +.189*np.cos(14.92*t+sign*1.78)+.106*np.sin(t*24.22+sign))
        angle=spring(1.4*(env-.53)+load,1.86+.21*sign,.37-.07*sign)
        torsion=spring(.36*(env-.5)+load+.17*np.sin(t*18.24+sign),3.23+.32*sign,.342)
        fade=np.clip((sign*x-.08)/5.,0.,1.)[:,None]
        r=verts.copy()
        bend=.059 if sign>0 else .071
        r[i:j]+=fade*np.column_stack((-bend*z, .007*x, bend*x))
        bake('叶柄 • 弹性弯曲 %d'%sign,r,angle)
        r=verts.copy()
        r[i:j]+=fade*np.column_stack((.006*y,-.093*z,.093*y))
        bake('叶缘 • 扭转 %d'%sign,r,torsion)
        if sign<0 and pendant:
            (a,b),p=pendant
            # The contact area stays attached. The heavier lower part pivots
            # in response to the acceleration of the tip with a short delay.
            tip=angle*(-1.465)+torsion*(-.102)
            acc=np.gradient(np.gradient(tip))*24**2
            inertia=spring(.29*load-.017*acc,3.16,.44)
            m=verts[a:b]-np.array(tuple(p),'f')
            gain=np.clip(-m[:,2]/2.6,0.,1.)
            r=verts.copy()
            r[a:b,0]-=.424*gain
            r[a:b,1]+=.218*gain
            r[a:b,2]+=(.147*m[:,0]-.08*m[:,1])*gain
            bake('露珠 • 悬滴惯性',r,np.tanh(inertia*.58))
            r=verts.copy()
            r[a:b,:2]-=.077*m[:,:2]*gain[:,None]
            r[a:b,2]-=.217*gain
            stretch=spring(.009*acc+.24*torsion,4.29,.41)
            bake('露珠 • 毛细振荡',r,np.tanh(stretch))

def _seedplant(c,R):
    u=R.uniform
    X=Vector((1,0,0));Y=Vector((0,1,0));Z=Vector((0,0,1))
    stem=_skin('young stem','bbcf52',.449,.368,.57,.014,.66)
    stem2=_skin('hypocotyl','c2c562',.465,.326,.719,.022,.73)
    cot=_skin('cotyledon','a4b94b',.513,.319,.466,.041,.713)
    joint=_skin('leaf cushion','acc553',.54,.391,1.34,.016,.73)
    flake=_skin('stipule','b9c96a',.571,.52,1.73,.008,.69)
    sheath=_skin('vascular strands','ccd475',.552,.422,1.22,.011,.58)
    seedcoat=_skin('cracked testa','95633a',.592,.21,1.18,.061,.95)
    seedlining=_skin('papery inner seed coat','c6a265',.633,.32,3.16,.019,.64)
    leafm=[_skin('leaf '+a,a,.472,.47,.411,.012,.63) for a in ('70992e','86b038','b9d34b')]
    vein=_skin('water conducting tissue','a1c54d',.481,.415,1.41,.007,.62)
    vein2=_skin('bundle sheath','97bd46',.49,.48,2.91,.006,.72)
    fluff=_leafmat('Bean | light catching hairs','e2eca7',.52,.58)
    water=flat('Bean | irrigation droplet','f5fbff',.017,0,1.)
    water.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.333
    # A partial transparent shadow is a caustic approximation for the microscopic droplets.
    nt=water.node_tree
    lp=node(nt,'ShaderNodeLightPath',-421,268)
    see=node(nt,'ShaderNodeBsdfTransparent',-101,-552)
    seti(nt,see,'Color',(.82,.876,.833,1.))
    through=node(nt,'ShaderNodeMixShader',320,142)
    seti(nt,through,0,lp.outputs['Is Shadow Ray'])
    seti(nt,through,1,nt.nodes['Principled BSDF'].outputs[0]);seti(nt,through,2,see.outputs[0])
    nt.nodes['Material Output'].location=(554,141)
    seti(nt,nt.nodes['Material Output'],0,through.outputs[0])
    g=Geo('Bio | Wind • 菜豆 • 下胚轴与一对肥厚子叶',c)
    q=Geo('Bio | Wind • 菜豆 • 角质层与叶脉',c)
    w=Geo('Bio | Wind • 菜豆 • 水珠 1.333',c)
    hairs=Geo('Bio | Wind • 菜豆 • 茸毛',c)
    areas={v:{} for v in (q,w,hairs)}
    p=_bez([(0,0,-1),(-1.22,1.13,6.1),(-5.43,.87,14.44),(-.624,0,20.92)],29)
    _tube(g,p,[1.414-.346*i/29+.07*sin(i*.51) for i in range(30)],stem2,24)
    e=_bez([p[-1],(.514,-.36,22.8),(.24,.299,24.312),(.84,.129,25.68)],11)
    _tube(g,e,[1.14-.432*i/11+.066*cos(i*.713)+.095*exp(-((i-10)/1.21)**2) for i in range(12)],stem,20)
    # Cotyledonary node and the slightly asymmetric swollen node above it.
    # Restrained fluting continues up from the hypocotyl into the leaf bases.
    _sphere(g,p[-1]+Z*.098,X*1.237,Y*1.121,Z*.779,joint,28,17,
            lambda a,b,z:(a+.186*z,b*(1.+.068*a),z+.104*a*b))
    _sphere(g,e[-1]-Z*.071,X*.978,Y*.79,Z*.698,joint,32,22,
            lambda a,b,z:(a+.156*z,b*(1.+.088*a),z+.113*a-.211*b*b))
    hair=random.Random(29018)
    for sector in range(8):
        a=sector*tau/8+.27
        path=[]
        for i,s in enumerate(e):
            tangent=(e[min(11,i+1)]-e[max(0,i-1)]).normalized()
            side=tangent.cross(Y).normalized()
            d=a+.126*sin(.429*i+sector)
            ray=side*cos(d)+tangent.cross(side)*sin(d)
            radius=1.14-.432*i/11+.066*cos(i*.713)+.095*exp(-((i-10)/1.21)**2)
            path.append(s+ray*(radius-.024))
            for _ in range(2):
                root=s+ray*(radius-.016)
                hairs.rod(root,root+ray*hair.uniform(.068,.242)+tangent*hair.uniform(.081,.239),
                          hair.uniform(.005,.012),fluff,3,.001)
        _tube(g,path,[.023+.022*sin(pi*i/11) for i in range(12)],sheath,5)
    for i in range(450):
        t=u(.14,.995)
        k=int(29*t)
        d=(p[k+1]-p[k]).normalized()
        n=d.cross(Y).normalized()
        v=d.cross(n)
        angle=u(0,tau)
        out=n*cos(angle)+v*sin(angle)
        base=p[k].lerp(p[k+1],29*t-k)+out*(1.398-.346*t+.071*sin(t*14.79))
        hairs.rod(base,base+out*u(.061,.28)+d*u(.07,.32),u(.004,.013),fluff,3,.001)
    for sign in (-1,1):
        axis=Vector((sign*.72,.53*sign,.179 if sign==1 else -.462)).normalized()
        r=axis.cross(Z).normalized()
        n=r.cross(axis)
        center=p[-1]+axis*4.46-Z*.189
        def kidney(p0,p1,p2):
            # Elongated furrows and local collapse of parenchyma on the two
            # seed halves. Testa scraps use this same surface parametrisation.
            dry=.91 if sign<0 else 1.16
            ridge=p2-.183+.193*p0-.119*sin(3.67*p0+sign)
            crease=exp(-28*ridge*ridge-2.24*(p0+.123)**2)
            vein=p1-.219*sign-.237*p0+.091*sin(5*p0)
            hollow=exp(-22*vein*vein-1.73*(p0-.103)**2)
            dent=exp(-13*(p0-.385*sign)**2-7*(p1-.466*sign)**2)
            crease2=exp(-86*(p0+.467-.147*p1-.181*p2)**2)
            ripple=.034*sin(13*p0+2.71*p1+4*p2+sign)+.017*sin(27*p0-7*p2+4.3*p1)
            wrinkle=.016*sin(19*p1-4*p2+sign*3+2*p0)+.011*cos(18*p2+6*p1+sign)
            v=p1*(.769+.166*p0)*(1.-dry*(.131*crease+.115*dent+.049*crease2)+ripple)
            z=p2*(.832+.059*p0)*(1.-dry*(.162*hollow+.169*dent+.065*crease2)+ripple+wrinkle)
            v+=.116*p0*p0+.054*sign*sin(3.51*p0+.7*sign)
            z+=.251*(p0*p0-.45)-.111*sign*p1+.065*sin(5.4*p0+sign)-.183*p0**3
            return p0+.02*(1-p0*p0)*sin(5*p1+2*p2),v,z
        # The lateral axis points along axis × Z. Reverse the longitude winding
        # so outward normals are preserved in this left-handed local frame.
        _sphere(g,center,axis*5.58,r*3.64,n*2.182,cot,92,67,
                lambda a,b,h:kidney(a,-b,h))
        if sign<0:
            # Split testa. Each scrap is attached centrally, lifting off the
            # cotyledon along a torn edge with a paler, exposed inner surface.
            erode=random.Random(1673)
            for fragment,(a0,a1,b0,b1) in enumerate(((2.41,3.779,.693,1.54),
                       (3.831,5.01,.623,1.379),(2.6,3.288,.393,.498),(3.917,4.893,.394,.479))):
                pts=[];f=[];lip=[];edges=[]
                cols=32;rows=21
                for i in range(cols+1):
                    s=i/cols
                    low=b0+.111*sin(11*s+fragment)+.071*cos(16*s)+erode.uniform(-.073,.073)
                    for j in range(rows+1):
                        t=j/rows
                        a=a0+(a1-a0)*s+(.097*sin(t*13)+.051*cos(29*t))*(1.-t)
                        b=b1*t+min(low,b1-.04)*(1.-t)
                        if fragment>=2:b+=(b1-b0)*.43*sin(14*s)
                        l,v,z=kidney(sin(b),cos(b)*cos(a),cos(b)*sin(a))
                        normal=(axis*(l/5.58)+r*(v/3.64)+n*(z/2.182)).normalized()
                        peel=(1-t)**5*(.127+.174*sin(6*s+fragment)**2)
                        if fragment>=2:peel*=.39
                        point=center+axis*(l*5.58)+r*(v*3.64)+n*(z*2.182)
                        point+=normal*(.035+peel+.019*sin(11*s+14*t))
                        pts.append(point)
                        if not j:
                            lip.extend((point-normal*(.046+peel*.55),point))
                            if i:edges.append((2*i-2,2*i,2*i+1,2*i-1))
                        if i and j:
                            idx=len(pts)-1
                            f.append((idx-rows-1,idx,idx-1,idx-rows-2))
                g.mesh(pts,f,seedcoat,True)
                g.mesh(lip,edges,seedlining,True)
    # Unifoliolate leaves. Surface coordinates track midrib, soft folds and undulating edge.
    for sign in (-1,1):
        before={batch:len(batch.v) for batch in areas}
        start=e[-1]
        base=Vector((.84+sign*4.83,.451*sign,27.52+1.641*sign))
        pp=_bez([start,start+Vector((sign*.956,-.072,1.69)),base+Vector((-sign*1.831,-.191,-1.22)),base],22)
        # Pulvinus, followed by a narrower petiole and a small distal flare.
        # Both divisions share the same transported frame at their boundary.
        radii=[.516-.274*j/22+.117*exp(-((j-3.7)/2.11)**2)
               -.056*exp(-((j-7.4)/1.49)**2)+.053*exp(-((j-20.6)/1.37)**2) for j in range(23)]
        _tube(q,pp,radii,stem,19)
        tangent=(pp[7]-pp[1]).normalized()
        across=tangent.cross(Y).normalized()
        front=tangent.cross(across)
        _sphere(q,pp[4],tangent*.723,across*.596,front*.611,joint,34,21,
                lambda x,y,z:(x,y*(1-.085*x),z+.061*x*y))
        for a in (.32,1.88,3.017,4.153,5.212):
            thread=[]
            for j in range(2,19):
                d=(pp[j+1]-pp[j-1]).normalized()
                u1=d.cross(Y).normalized()
                ray=u1*cos(a+.027*j)+d.cross(u1)*sin(a+.027*j)
                start_p=pp[j]+ray*(radii[j]-.011)
                thread.append(start_p)
                if hair.random()<.66:
                    hairs.rod(start_p,start_p+ray*hair.uniform(.048,.18)+d*hair.uniform(.045,.23),
                              hair.uniform(.004,.012),fluff,3,.001)
            _tube(q,thread,[.009+.019*sin(pi*j/16) for j in range(17)],sheath,4)
        # Two tiny, unpaired-looking stipules with involute margins, emerging
        # beside the petiole rather than extending up the stem as a collar.
        for side in (-1,1):
            pos=start+Vector((.487*sign,.535*side,-.432))
            rise=Vector((sign*(.916+.188*side),.312*side,1.53+.296*sign-.154*side))
            pts=[];faces=[]
            for j in range(13):
                v=j/12
                p0=pos+rise*v+Vector((.146*sign,.205*side,.147))*sin(pi*v)
                span=.372*(.93+.43*sin(pi*v))*(1.-.987*v)
                for i in range(7):
                    b=i/3-1
                    pts.append(p0+span*Vector((b*sign,b*b*.61*side,-.553*b)))
                    if j and i:
                        h=len(pts)-1
                        faces.append((h-8,h-1,h,h-7))
            q.mesh(pts,faces,flake,True)
        length=18.21+1.624*sign
        width=6.45+.374*sign
        slope=.916 if sign<0 else 1.142
        def blade(t,b):
            t=max(0.,min(1.,t))
            wave=sin(t*4.92+2*sign)*.18
            angle=slope+.259*t+wave+sign*.157*b
            rim=(max(.00002,sin(pi*t))**.681)*(1.34-.693*t)
            rim*=1+.029*sin(12*pi*t+sign*b)+.008*sin(30*pi*t+4*b)
            wid=width*b*rim
            dx=sign*(length*t-.18*b*b*sin(t*pi)+.06*rim*b*sin(23*t))
            dy=sign*(t*1.31+2.32*sin(t*pi*1.283))+wid*cos(angle)
            dz=length*((.397+.103*sign)*t+.117*sin(t*pi*1.37)-.291*t*t)
            dz+=wid*sin(angle)-1.14*b*b*rim+.242*abs(b)*rim+.231*rim*b*sin(9.6*t+1.22*sign)
            dz+=.098*sin(40*t-7*abs(b)+1.14*sign)*rim*abs(b)
            dz+=.039*sin(79*t-13*abs(b)+2*sign)*rim*sin(pi*b)
            return base+Vector((dx,dy,dz))
        nx=99;ny=38
        pts=[];faces=[]
        for i in range(nx+1):
            for j in range(ny+1):
                pts.append(blade(i/nx,2*j/ny-1))
                if i and j:
                    k=len(pts)-1
                    faces.append((k-ny-2,k-1,k,k-ny-1)[::sign])
        q.mesh(pts,faces,leafm[0 if sign<0 else 1],True)
        _tube(q,[blade(i/nx,0) for i in range(nx+1)],[.164*(1.-i/nx)**1.41+.009 for i in range(nx+1)],vein,8)
        branch=random.Random(2026+sign)
        for side in (-1,1):
            roots=[.054+row*.117+(.031 if side>0 else 0)+branch.uniform(-.022,.022) for row in range(7)]
            ribs=[]
            for row in range(7):
                def ven(s,t0=roots[row],q0=branch.uniform(.231,.301),amp=branch.uniform(-.025,.025)):
                    t=t0+min(q0,.741*(1-t0))*(.511*s+.489*s*s)+amp*sin(pi*s)
                    b=side*(.876*s+.05*sin(pi*s)+.013*sin(9*s+t0*31)*sin(pi*s))
                    return t,b
                ribs.append(ven)
                bpts=[blade(*ven(i/26)) for i in range(27)]
                th=branch.uniform(.043,.063)*(1.-row*.064)
                _tube(q,bpts,[th*(1.-i/26)**1.24+.004 for i in range(27)],vein,6)
            for ven,adj in zip(ribs,ribs[1:]):
                # Arching minor veins connect neighbours and taper into forks.
                for k in range(6):
                    h=.082+.148*k+branch.uniform(-.032,.032)
                    t0,b0=ven(h)
                    t1,b1=adj(min(.996,h+branch.uniform(.045,.187)))
                    bend=branch.uniform(-.029,.064)
                    def link(t):
                        return t0+(t1-t0)*t+.006*sin(6*t)*sin(pi*t),b0+(b1-b0)*t+side*bend*sin(pi*t)
                    cur=[blade(*link(i/10)) for i in range(11)]
                    _tube(q,cur,[.016*(1.-i/10)**1.21+.006 for i in range(11)],vein2,5)
                    s,b=link(.47)
                    tip=branch.uniform(-.061,.066)
                    cur=[blade(s+tip*i/7,b+side*(.124*i/7+.008*sin(i))) for i in range(8)]
                    _tube(q,cur,[.012-.0014*i for i in range(8)],vein2,4)
            margin=[blade(i/87.,side) for i in range(88)]
            _tube(q,margin,[.0183]*len(margin),vein2,4)
            for j in range(140):
                t=u(.03,.963)
                b=blade(t,side)
                outward=(b-blade(t,.88*side)).normalized()
                hairs.rod(b,b+outward*u(.041,.23)+Z*u(.041,.129),u(.004,.011),fluff,3,.001)
        # Surface tension broadens the droplet at its contact line.
        for i in range(54):
            t=u(.11,.906);b=u(-.867,.763)
            radius=u(.06,.261)
            if i==0:
                t=.656 if sign<0 else .411
                b=-.278 if sign<0 else .371
                radius=.893 if sign<0 else .767
            elif i<4:radius=u(.318,.479)
            root=blade(t,b)
            ex=(blade(t+.001,b)-root).normalized()
            ez=ex.cross(blade(t,b+.001)-root).normalized()*sign
            ey=ez.cross(ex)
            center=root+ez*(radius*.283)
            _sphere(w,center,ex*radius,ey*radius,ez*radius*.966,water,22 if i<4 else 9,15 if i<4 else 6)
        # Pendant drop on the downward tilted left leaf.
        if sign<0:
            a=blade(.98,-.23)
            first=len(w.v)
            _sphere(w,a-Z*1.084,X*1.23,Y*1.141,Z*1.538,water,30,22,
                    lambda x,y,z:(x*(1-.239*z),y*(1-.22*z),z+.092*z*z))
            pendant=(first,len(w.v)),a
        for batch in areas:areas[batch][sign]=(before[batch],len(batch.v))
    # Young folded apical leaflet just breaking through.
    for side in (-1,1):
        root=e[-1]-Z*.416
        axis=Vector((.386+side*1.47,.472*side,4.11+.691*side))
        pts=[];faces=[];mid=[]
        for j in range(16):
            t=j/15
            b=root+axis*t+Vector((side*.2,-.419,.116))*sin(pi*t)
            mid.append(b)
            for i in range(9):
                f=i/4-1
                width=(.118+.811*sin(t*pi)**.85)*(1.-.318*t)
                v=Vector((.462*f+.324*f*f,.817*f*f+.237*f,.09*f))
                pts.append(b+v*width)
                if i and j:
                    k=len(pts)-1
                    faces.append((k-10,k-1,k,k-9))
        q.mesh(pts,faces,leafm[2],True)
        _tube(q,mid,[.083-.004*j for j in range(16)],vein,5)
    for k in (13,16,21,22,24):
        radius=.392 if k==16 else u(.065,.207)
        axis=Vector((u(-.82,.23),-1.,0.)).normalized()
        center=p[k]+axis*(1.412-.346*k/29+.066*sin(k*.51)+radius*.379)
        _sphere(w,center,X*radius,Y*radius,Z*radius*1.17,water,15,9)
    for batch in (g,q,w,hairs):
        o=batch.get()
        _seedwind(o)
        if batch in areas:_leaf_response(o,areas[batch],pendant if batch is w else None)
    return stem2,cot,seedcoat,leafm

def _seedbed(c,R,plant):
    from mathutils.noise import noise
    stem,cot,seedcoat,leafm=plant
    u=R.uniform
    X=Vector((1,0,0));Y=Vector((0,1,0));Z=Vector((0,0,1))
    soil=[_skin('soil '+a,a,.811,0,.819,.109,.948) for a in
          ('493025','3b2c23','644434','50382c','58422b','342820','7f6042')]
    stonebit=[_skin('grain '+a,a,.68,0,1.58,.071,.799) for a in ('907c61','986040','63452f','ad936c')]
    wood=_skin('dry twig','8f693e',.69,0,1.843,.082,.912)
    fiber=_skin('stubble','b39765',.61,0,1.71,.058,.863)
    g=Geo('生物园 • 土团与种床 • 豆苗',c)
    def H(x,y):
        edge=max(0.,min(1.,(169.-math.hypot(x,y))/52.))
        if not edge:return -1.
        a=noise((x*.049,y*.047,5.7))
        b=noise((x*.255,y*.235,3.4))
        granular=.226*noise((x*.964,y*.964,3.162))+.093*noise((x*1.73,y*1.73,1.63))
        return edge*(3.6+2.3*a+.823*b+1.38*exp(-.004*(x*x+y*y))+granular)-1.
    pts=[];faces=[]
    lx=115
    for j in range(lx):
        for i in range(lx):
            x=176*((2*i/(lx-1)-1)**3*.79+.21*(2*i/(lx-1)-1))+u(-.209,.209)
            y=176*((2*j/(lx-1)-1)**3*.79+.21*(2*j/(lx-1)-1))+u(-.209,.209)
            pts.append((x,y,H(x,y)))
            if i and j:
                k=len(pts)-1
                faces.extend([(k-lx-1,k-lx,k),(k-lx-1,k,k-1)])
    g.mesh(pts,faces,soil[0],True)
    _rest(g.get())
    g=Geo('生物园 • 团粒 • 石英砂 • 干草',c)
    texture=random.Random(28014)
    rv=texture.uniform
    def aggregate(pos,r,ru,rv0,az,m,small=False):
        # Gently tilted ellipsoids broken up into clay lumps. Two scales of
        # displacement, local collapse, pits and small grains stuck to the
        # surface remove the silhouette of a cut or uniformly convex stone.
        inner=abs(pos.x)<51 and -28<pos.y<35
        n=max(6,min(26,round(6+(6.01 if inner else 1.62)*r)))
        parallels=max(3,round(n*.596))
        mineral=m in stonebit
        h=r*rv(.483,.924)
        dx=Vector((cos(az),sin(az),rv(-.335,.335))).normalized()
        dy=Z.cross(dx).normalized()
        dz=dx.cross(dy)
        kernel=rv(.38,1.48)
        split=rv(-.33,.334)
        valley=rv(.034,.093)
        seed=rv(.1,17.)
        pores=[]
        for i in range(int(3.23*r*(1 if inner else .41))):
            ang=rv(0,tau)
            q=rv(.19,.91)
            pores.append((cos(ang)*q,sin(ang)*q,rv(.46,.92)))
        def point(x,y,z):
            d=dx*(x*ru)+dy*(y*rv0)+dz*(z*h)
            xx,yy,zz=pos+d
            lump=noise((2*x+seed,2*y+3,2*z+seed))
            fine=noise((xx*1.643,yy*1.643,zz*1.643+seed))
            seam=x+split-.131*y+.11*sin(3.8*y+seed)+.046*fine
            crush=exp(-seam*seam/(valley*valley))*(.078+.068*z)
            pits=0.
            if z>0:
                for px,py,w in pores:
                    dist=(x-px)**2+(y-py)**2
                    if dist<.042:pits+=.087*w*exp(-dist*123.)
            shell=1.+(.189 if mineral else .284)*lump+.131*fine+kernel*.091*sin(4*x+3*y+z+seed)
            return pos+d*(shell-crush-pits)
        pts=[point(0,0,-1.)];fs=[]
        for j in range(parallels):
            phase=rv(.09,.91)
            for i in range(n):
                a=tau*(i+phase+rv(-.13,.13))/n
                b=pi*((j+1+rv(-.179,.179))/(parallels+1)-.5)
                pts.append(point(cos(a)*cos(b),sin(a)*cos(b),sin(b)))
                k=1+j*n+i;l=1+j*n+(i+1)%n
                if j:fs.extend(((k-n,l-n,l),(k-n,l,k)))
                else:fs.append((0,l,k))
        cap=len(pts)
        pts.append(point(0,0,1.))
        for i in range(n):
            k=1+(parallels-1)*n
            fs.append((k+i,k+(i+1)%n,cap))
        g.mesh(pts,fs,m,True)
        if inner and not small and r>.694:
            for j in range(round(min(17,r*rv(3.1,5.76)))):
                root=texture.choice(pts[1+(parallels//2)*n:])
                sz=min(rv(.047,.239),r*.156)
                crumb=texture.choice(soil[:5]) if texture.random()<.406 else m
                aggregate(root,sz,sz*rv(.75,1.29),sz*rv(.643,1.27),rv(0,tau),crumb,True)
    # Small particles keep their sparse angular profile, while the larger
    # soil clumps get individual rims, irregular caps and mineral inclusions.
    def clod(pos,r,m):
        n=R.choice((5,5,6))
        a=u(0,tau);ru=r*u(.61,1.36);rv=r*u(.61,1.38)
        pts=[pos+Vector((.116*ru,-.21*rv,r*.834))]
        for i in range(n):
            b=a+tau*i/n
            s=u(.77,1.19)
            pts.append(pos+Vector((ru*s*cos(b),rv*s*sin(b),r*u(.06,.64))))
        for i in range(n):
            b=a+tau*i/n+.36
            s=u(.66,1.19)
            pts.append(pos+Vector((ru*s*cos(b),rv*s*sin(b),r*u(-.86,-.16))))
        fs=[]
        for i in range(n):
            k=1+i;l=(i+1)%n+1
            fs.extend(((0,k,l),(k,k+n,l+n,l)))
        fs.append(tuple(reversed(range(n+1,2*n+1))))
        if r>.284:aggregate(pos,r,ru,rv,a,m)
        else:g.mesh(pts,fs,m,True)
    for i in range(4450):
        if i<1340:
            x=u(-97,97);y=u(-79,121);r=u(.73,3.261)
        elif i<2400:
            x=u(-42,42);y=u(-32,41);r=u(.271,1.291)
        else:
            x=u(-42,42);y=u(-25,40);r=u(.064,.41)
        z=H(x,y)+r*u(-.38,.258)
        m=R.choice(stonebit) if R.random()<( .17 if r<.51 else .045) else R.choice(soil)
        clod(Vector((x,y,z)),r,m)
    dust=random.Random(6414)
    for i in range(3780):
        x=dust.uniform(-38,38);y=dust.uniform(-11,17)
        r=dust.uniform(.06,.59)
        z=H(x,y)+r*dust.uniform(-.28,.38)
        base=Vector((x,y,z))
        a=dust.uniform(.44,1.44)
        b=dust.uniform(.27,1.34)
        pts=[base+r*(X*xx+Y*yy+Z*zz) for xx,yy,zz in
             ((-a,0,0),(0,-b,0),(1.03,0,-.112),(0,.761,0),(.165,.195,b),(.12,-.23,-.832))]
        fs=[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(0,5,1),(1,5,2),(2,5,3),(3,5,0)]
        mat=dust.choice(soil)
        if r>.355:aggregate(base,r,r*a,r*max(b,.63),rv(0,tau),mat,True)
        else:g.mesh(pts,fs,mat,True)
    # Small curled bits of old leaves and detached fibres, darker on their
    # underside. Most are partially embedded in the top hundred microns.
    mulch=[_skin('mulch '+v,v,.805,0,2.32,.036,.818) for v in
           ('75583f','59392c','836348','624329','513b2d','75613a')]
    for i in range(231):
        x=rv(-46,46);y=rv(-17,26)
        if x*x+y*y<2.64:continue
        az=rv(0,tau)
        d=Vector((cos(az),sin(az),0));v=Z.cross(d)
        length=rv(.311,2.149)
        width=length*rv(.068,.228)
        bend=rv(-.138,.133)
        curl=rv(.059,.226)
        vs=[];faces=[];mid=[]
        for j in range(6):
            t=j/5
            p=Vector((x,y,0))+d*(length*t)+v*(bend*sin(pi*t))
            p.z=H(p.x,p.y)+.021+curl*t**3
            mid.append(p)
            for k in (-1,0,1):
                pt=p+v*k*width*(.373+.66*sin(pi*t))*rv(.59,1.211)
                pt.z+=k*k*.236*width+rv(-.031,.041)
                vs.append(pt)
                if j and k>-1:
                    b=len(vs)-1
                    faces.append((b-4,b-1,b,b-3))
        g.mesh(vs,faces,texture.choice(mulch),True)
        if length>1.57:
            _tube(g,mid,[.023-.003*k for k in range(6)],texture.choice(mulch),4)
    for i in range(97):
        x=u(-67.,67.);y=u(-63.,94.)
        rot=u(0,tau)
        r=u(2.,13.)
        pts=[]
        for k in range(7):
            a=x+cos(rot+.068*sin(k))*r*k/6.
            b=y+sin(rot+.067*cos(k))*r*k/6.
            pts.append(Vector((a,b,H(a,b)+u(.21,.58))))
        a=u(.048,.441)
        _tube(g,pts,[a*(1-.094*k) for k in range(7)],R.choice((wood,fiber)),5)
    for x,y in [(-17.7,-4.01),(20.78,11.87),(-32.,18.7)]:
        p=Vector((x,y,H(x,y)))
        e=p+Vector((6.3,.85,1.48))
        g.rod(p,e,.671,wood,8,.431)
        g.rod(e,e+Vector((2.31,1.291,.44)),.414,wood,7,.153)
        g.rod(e,e+Vector((3.11,-.645,.271)),.319,fiber,7,.184)
    _rest(g.get())
    g=Geo('Bio | Wind • 伴生草与土中出苗',c)
    for x,y,scale in [(-23.,11.7,.86),(32.,63.,1.121),(-49.,69.,1.91)]:
        def pt(dx,dy,dz):return Vector((x+dx*scale,y+dy*scale,dz*scale))
        stempts=_bez([pt(0,0,.8),pt(-3.7,-.1,14.2),pt(6.83,.8,11.8+.037*y),pt(4.41,1.51,8.451)],22)
        _tube(g,stempts,[scale*(1.328-.011*j) for j in range(23)],stem,15)
        for i in (-1,1):
            center=pt(4.61+i*1.49,1.31,5.89)
            _sphere(g,center,Vector((1.776*scale,0.,i*.49*scale)),Y*2.421*scale,Z*3.881*scale,
                    cot if i<0 else seedcoat,16,10)
    for i in range(76):
        x=u(-129,131);y=u(24,134)
        h=u(9.,47.)
        pt=Vector((x,y,H(x,y)-.545))
        for j in range(6):
            a=u(0,tau)
            d=Vector((cos(a),sin(a),0))
            v=Z.cross(d)*u(.296,1.79)
            h1=h*u(.38,1.23)
            center=pt+d*h1*.116+Z*h1*.673
            end=pt+d*h1*.427+Z*h1
            g.mesh([pt-v*.21,pt+v*.21,center+v,center-v,end],[(0,1,2,3),(3,2,4)],R.choice(leafm))
    _seedwind(g.get(),4.8)

def sprout(lib,c=None):
    c=c or group('生物园 | 破土')
    specimen=bpy.data.collections.get('Bio | Germination study')
    if specimen is None:
        specimen=bpy.data.collections.new('Bio | Germination study')
        plant=_seedplant(specimen,random.Random(4351))
        _seedbed(specimen,random.Random(6062),plant)
    obj=place(c,'破土 | 菜豆 • 东圃',specimen,*SPROUT,.001,SPROUT_A)
    obj['Unit']='millimetres in specimen collection'
    return obj
