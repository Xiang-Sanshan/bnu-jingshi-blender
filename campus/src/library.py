"""Main library and teaching/office tower, Haidian campus.

Place create() at (0, 268.50, 0). The north entrance faces +Y. The
intermediate wing and glazed link extend south to the front Main Hall.
"""
from base import *
import libscript


def _panel(name, code, sx=1.05, sz=.67, strength=.135, grain=69):
    """Registered stone panels on all four elevations, in object metres."""
    m=flat('馆石 / '+name,code,.48,.025)
    n=m.node_tree
    p=n.nodes.get('Principled BSDF')
    loc=node(n,'ShaderNodeTexCoord',-1690,520)
    xyz=node(n,'ShaderNodeSeparateXYZ',-1490,560)
    seti(n,xyz,0,loc.outputs['Object'])
    xy=node(n,'ShaderNodeMath',-1260,660,operation='ADD')
    seti(n,xy,0,xyz.outputs[0]);seti(n,xy,1,xyz.outputs[1])
    uv=node(n,'ShaderNodeCombineXYZ',-1050,665)
    seti(n,uv,0,xy.outputs[0]);seti(n,uv,1,xyz.outputs[2])
    norm=node(n,'ShaderNodeSeparateXYZ',-1480,915)
    seti(n,norm,0,loc.outputs['Normal'])
    top=node(n,'ShaderNodeMath',-1230,935,operation='ABSOLUTE')
    seti(n,top,0,norm.outputs[2])
    proj=mix(n,uv.outputs[0],loc.outputs['Object'],top.outputs[0],x=-835,y=780)
    b=node(n,'ShaderNodeTexBrick',-592,705)
    b.offset=0.
    c=srgb(code)
    for key,val in (('Vector',proj),('Scale',1.),('Mortar Size',.0065),
        ('Mortar Smooth',.46),('Brick Width',sx),('Row Height',sz),
        ('Color1',(*(q*(1-strength*.62) for q in c),1.)),
        ('Color2',(*(q*(1+strength*.58) for q in c),1.)),
        ('Mortar',(*(q*.31 for q in c),1.))):
        seti(n,b,key,val)
    st=node(n,'ShaderNodeVectorMath',-1460,-55,operation='MULTIPLY')
    seti(n,st,0,loc.outputs['Object']);seti(n,st,1,(2.71,2.71,.387))
    rain=node(n,'ShaderNodeTexNoise',-1220,-65)
    seti(n,rain,0,st.outputs[0]);seti(n,rain,'Scale',1.1);seti(n,rain,'Detail',3.)
    ramp=node(n,'ShaderNodeValToRGB',-988,45)
    seti(n,ramp,0,rain.outputs[0])
    ramp.color_ramp.elements[0].position=.25
    ramp.color_ramp.elements[0].color=(.39,.335,.265,1)
    ramp.color_ramp.elements[1].position=.60
    ramp.color_ramp.elements.new(.418).color=(.863,.836,.802,1)
    dust=node(n,'ShaderNodeTexNoise',-1210,-440)
    seti(n,dust,0,loc.outputs['Object']);seti(n,dust,'Scale',.32);seti(n,dust,'Detail',3.)
    flakes=node(n,'ShaderNodeTexNoise',-650,-410)
    seti(n,flakes,0,loc.outputs['Object']);seti(n,flakes,'Scale',grain);seti(n,flakes,'Detail',2.6)
    patina=mix(n,b.outputs[0],ramp.outputs[0],dust.outputs[0],'MULTIPLY',x=-335,y=430)
    albedo=mix(n,patina,flakes.outputs[0],.26,'MULTIPLY',x=-126,y=470)
    # Short runoff marks, broad variation in polish and splashback at the base.
    polish=node(n,'ShaderNodeMapRange',-512,-703)
    seti(n,polish,0,dust.outputs[0]);seti(n,polish,'To Min',.263);seti(n,polish,'To Max',.653)
    seti(n,p,'Roughness',polish.outputs[0])
    wet=node(n,'ShaderNodeMapRange',-679,-988)
    seti(n,wet,0,xyz.outputs[2]);seti(n,wet,'From Min',.105);seti(n,wet,'From Max',.83)
    seti(n,wet,'To Min',.54);seti(n,wet,'To Max',0.)
    seti(n,p,'Base Color',mix(n,albedo,rain.outputs[0],wet.outputs[0],'MULTIPLY',x=80,y=601))
    bump=node(n,'ShaderNodeBump',-150,-242)
    seti(n,bump,'Height',mix(n,b.outputs[0],flakes.outputs[0],.17,'MULTIPLY',x=-411,y=-150))
    seti(n,bump,'Distance',.013);seti(n,bump,'Strength',.48)
    seti(n,p,'Normal',bump.outputs['Normal'])
    return m



def _facing_stone():
    """Honed pale stone. Joints and arrises belong to the panel geometry."""
    m=flat('馆石 / 题名带 · 米色磨光石材','d1c5b3',.405)
    nt=m.node_tree
    p=nt.nodes.get('Principled BSDF')
    obj=node(nt,'ShaderNodeTexCoord',-1510,210).outputs['Object']
    tint=node(nt,'ShaderNodeAttribute',-1010,745,attribute_name='stone_lot')
    def noise(position,scale,detail,x,y):
        n=node(nt,'ShaderNodeTexNoise',x,y)
        seti(nt,n,'Vector',position)
        seti(nt,n,'Scale',scale)
        seti(nt,n,'Detail',detail)
        return n.outputs['Fac']
    flow=node(nt,'ShaderNodeVectorMath',-1280,512,operation='MULTIPLY')
    seti(nt,flow,0,obj)
    seti(nt,flow,1,(5.2,5.2,.49))
    stains=noise(flow.outputs[0],.61,3.5,-1035,437)
    cloud=noise(obj,.85,4.1,-1060,130)
    stone=noise(obj,62.,2.3,-1060,-150)
    quartz=noise(obj,284.,1.65,-1050,-429)
    exact=lambda c:(*srgb(c),1.)
    slabs=mix(nt,exact('bfb4a5'),exact('e3d6c1'),tint.outputs['Fac'],x=-746,y=725)
    dry=mix(nt,slabs,cloud,.097,'MULTIPLY',x=-506,y=665)
    wet=node(nt,'ShaderNodeValToRGB',-758,372)
    seti(nt,wet,0,stains)
    wet.color_ramp.elements[0].position=.19
    wet.color_ramp.elements[0].color=(.53,.49,.45,1.)
    wet.color_ramp.elements[1].position=.619
    wet.color_ramp.elements.new(.42).color=(.911,.902,.892,1.)
    # Faint interrupted mineral seams under the honed surface. A change of
    # slab moves the sample along the third axis so the veins stop at joints.
    shift=node(nt,'ShaderNodeCombineXYZ',-1450,-806)
    seti(nt,shift,1,tint.outputs['Fac'])
    coord=node(nt,'ShaderNodeVectorMath',-1260,-775,operation='ADD')
    seti(nt,coord,0,obj)
    seti(nt,coord,1,shift.outputs[0])
    seam=noise(coord.outputs[0],2.82,4.4,-1040,-780)
    calcite=node(nt,'ShaderNodeValToRGB',-748,-698)
    seti(nt,calcite,0,seam)
    for item in calcite.color_ramp.elements:
        item.color=(1.,1.,1.,1.)
    for t,c in ((.347,1.),(.371,.836),(.389,1.074),(.435,1.)):
        calcite.color_ramp.elements.new(t).color=(c,c,c,1.)
    mineral=mix(nt,dry,calcite.outputs[0],.48,'MULTIPLY',x=-303,y=861)
    runoff=mix(nt,mineral,wet.outputs[0],cloud,'MULTIPLY',x=-257,y=641)
    grain=mix(nt,stone,quartz,.42,x=-750,y=-165)
    flecks=node(nt,'ShaderNodeValToRGB',-522,-137)
    seti(nt,flecks,0,grain)
    flecks.color_ramp.elements[0].position=.27
    flecks.color_ramp.elements[0].color=(.32,.30,.27,1.)
    flecks.color_ramp.elements[1].position=.768
    flecks.color_ramp.elements[1].color=(1.32,1.31,1.28,1.)
    flecks.color_ramp.elements.new(.465).color=(.914,.922,.941,1.)
    col=mix(nt,runoff,flecks.outputs[0],.282,'MULTIPLY',x=-50,y=577)
    seti(nt,p,'Base Color',col)
    polish=node(nt,'ShaderNodeMapRange',-214,128)
    seti(nt,polish,0,cloud)
    seti(nt,polish,'To Min',.295)
    seti(nt,polish,'To Max',.506)
    seti(nt,p,'Roughness',polish.outputs[0])
    n=node(nt,'ShaderNodeBump',-250,-199)
    seti(nt,n,'Height',grain)
    seti(nt,n,'Strength',.275)
    seti(nt,n,'Distance',.00062)
    seti(nt,p,'Normal',n.outputs[0])
    return m


def _facing(geo,width,lo,hi,sign,mat):
    """Dry-jointed cut panels. Local Y=0 is the contact plane of all washers."""
    p=random.Random(9143+sign)
    def stations(a,b,step,offset):
        return [a]+[u for i in range(-25,26)
                    if a+.26<(u:=offset+i*step)<b-.26]+[b]
    xs=stations(-width/2,width/2,1.075,.074)
    zs=stations(lo,hi,.719,lo+(.399 if sign>0 else .337))
    face_values=[]
    for a,b in zip(xs,xs[1:]):
        for c,d in zip(zs,zs[1:]):
            half=p.uniform(.0034,.00435)
            chamfer=p.uniform(.00165,.00225)
            vertices=[]
            faces=[(3,2,1,0)]
            for j,(y,off) in enumerate(((.014,half),(.0022,half),
                                        (.0005,half+chamfer*.63),(0.,half+chamfer))):
                vertices.extend((x,y,z) for x,z in ((a+off,c+off),(b-off,c+off),
                                                    (b-off,d-off),(a+off,d-off)))
                if j:
                    i=4*j
                    faces.extend((i-4+k,i-4+(k+1)%4,i+(k+1)%4,i+k) for k in range(4))
            faces.append((12,13,14,15))
            geo.mesh(vertices,faces,mat)
            face_values.extend([p.triangular(.105,.942,.528)]*len(faces))
    slab=geo.get()
    attr=slab.data.attributes.new(name='stone_lot',type='FLOAT',domain='FACE')
    attr.data.foreach_set('value',face_values)
    slab.data.update()

def _lowe(name, code, rough, metal, transmission):
    # A parallel-sided thin sheet has negligible angular deflection.  Keep
    # the reflection on the dielectric coat, and a near-neutral through ray.
    # This also avoids a noisy stochastic switch between two full shaders.
    mirror=transmission<=.245
    density=(.71 if mirror else .89-1.02*transmission)
    tint=tuple(k**density for k in srgb(code))
    sheen=metal*.67 if mirror else metal*.246
    r=max(.026,rough*.43)
    m=flat('馆玻 / '+name,tint,r,sheen)
    n=m.node_tree
    p=n.nodes.get('Principled BSDF')
    seti(n,p,'IOR',1.003)
    seti(n,p,'Transmission Weight',.57 if mirror else .951)
    seti(n,p,'Coat Weight',.66);seti(n,p,'Coat Roughness',.035)
    seti(n,p,'Coat IOR',1.49)
    loc=node(n,'ShaderNodeTexCoord',-828,-130)
    flatness=node(n,'ShaderNodeTexNoise',-601,-125)
    seti(n,flatness,0,loc.outputs['Object']);seti(n,flatness,'Scale',.58);seti(n,flatness,'Detail',1.6)
    bump=node(n,'ShaderNodeBump',-349,-116)
    seti(n,bump,'Height',flatness.outputs[0]);seti(n,bump,'Distance',.048);seti(n,bump,'Strength',.18)
    seti(n,p,'Normal',bump.outputs['Normal']);seti(n,p,'Coat Normal',bump.outputs['Normal'])
    return m


def _emissive(name,code,amount):
    m=flat('馆内 / '+name,code,.68)
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Emission Color'].default_value=(*srgb(code),1.)
    p.inputs['Emission Strength'].default_value=amount
    return m


def _centres(a,b,n):
    return [a+(b-a)*(j+.5)/n for j in range(n)]


def _face(g,x=0,y=0,side=0):
    """Local +Y points through the facade. Local +X is right as seen outside."""
    g.tf=Matrix.Translation((x,y,0))@Matrix.Rotation(side*pi/2,4,'Z')
    return g


def _pane(g,x,y,z,w,h,m):
    g.poly([(x+u*w/2,y,z+v*h/2) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],m)


def _wall(g,m,l,r,lo,hi,depth=.5,y=0.):
    if hi>lo+.0001 and r>l+.0001:
        g.box((l+r)*.5,y+depth*.5,(lo+hi)*.5,r-l,depth,hi-lo,m)


def _sill(g,x,z,w,metal):
    """Sloped metal stool, folded drip and return under the outer nosing."""
    cross=((-0.151,-.008),(-.148,-.011),(-.141,-.011),(-.14,-.056),
           (-.146,-.062),(-.146,-.068),(-.132,-.070),(-.127,-.064),
           (-.125,-.043),(.071,-.030),(.075,-.025),(.075,.009),
           (.064,.012),(-.146,-.003))
    n=len(cross)
    ring=[(x+s*(w+.11)/2,y,z+v) for s in (-1,1) for y,v in cross]
    faces=[tuple(reversed(range(n))),tuple(range(n,n*2))]
    faces.extend((j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n))
    g.mesh(ring,faces,metal)


class Library:
    def __init__(self):
        self.r=random.Random(20110518)
        self.details=random.Random(20140507)
        self.root=group('12 | 图书馆 · 后主楼  /  Main library')
        self.tower=group('01  塔楼 · 教研区',self.root)
        self.podium=group('02  裙房 · 阅览区',self.root)
        self.north=group('03  北门 · 图书馆广场',self.root)
        self.south=group('04  南门 · 树下门廊',self.root)
        self.letters=group('05  不锈钢题字与校徽',self.root)
        self.plaza=group('06  北广场 · 台地花园',self.root)
        self.annex=group('07  主馆南区 · 弧形附楼',self.root)
        self.link=group('08  连廊 · 天井',self.root)
        self.wall=_panel('暖灰花岗岩','d3cbbe')
        self.ash=_panel('分层灰石','a19b92',.96,.49)
        self.trim=_panel('洞口压边','cfc2af',.9,.63)
        self.base=_panel('芝麻灰勒脚','8c8783',.84,.35)
        self.cap=_panel('檐口','cfc9c0',.78,.66)
        self.roof=_panel('屋面步道砖','a7a59d',.56,.56,.293)
        self.signature=_panel('题名带 · 侧壁','c7bca9',1.075,.719,.158,93)
        self.facing=_facing_stone()
        self.reveal=flat('馆石 / 凹缝','887e71',.77)
        self.name_finishes=libscript.finishes()
        self.frame=flat('馆 / 银灰铝窗','adb6b6',.31,.51)
        self.alloy=flat('馆 / 喷砂铝板','cacac3',.45,.28)
        self.silver=flat('馆 / 拉丝钢','c6c8bf',.235,.71)
        self.bright=flat('馆 / 抛光银字','edf0ed',.186,.675)
        self.bronze=flat('馆 / 茶古铜','79654d',.32,.61)
        self.trimblack=flat('馆 / 窄框深灰','303b3b',.33,.48)
        self.rubber=flat('馆 / 窗框内压条','272a2a',.641)
        self.charcoal=flat('馆 / 型材缝','292729',.72)
        self.black=flat('馆 / 暗槽','191d21',.68)
        self.lintel=flat('馆 / 玻璃背板','345151',.29,.25)
        self.hallglass=[_lowe('入口 %02d'%k,c,.046,.48,.47) for k,c in enumerate(('5b797f','516f75','47646b'))]
        self.oblique=[_lowe('幕墙 %02d'%k,c,.062,.58,.22) for k,c in enumerate(('536c79','526975','4f6670','5b737d'))]
        self.glass=[_lowe('外窗 %02d'%k,c,.065,.39,.40) for k,c in enumerate(('39566a','627989','304658','486679','344953'))]
        self.curtain=[_emissive('纱帘 %02d'%k,c,energy) for k,(c,energy) in
                   enumerate((('94897c',.07),('d3cabc',.25),('e2dac5',.36),('a4a598',.18),('748084',.06)))]
        self.room=[flat('馆 / 暗内室 %d'%k,c,.91) for k,c in enumerate(('272523','443e37','333738','4b423a','243033'))]
        self.plaster=flat('馆 / 室内卵石灰','858582',.84)
        self.olight=_emissive('节能灯','ffedcc',1.6)
        self.tube=_emissive('日光灯','faf7e9',1.05)
        self.cool=_emissive('阅览区冷白灯','e6eff2',.707)
        self.warm=_emissive('阅览区暖白灯','f4deb5',.91)
        self.books=[flat('馆藏 / 书脊 %d'%k,c,.74) for k,c in enumerate(('8b443e','715e4b','b3976b','235466','c7c1a7','8e7c53','304b48','884536'))]
        self.oak=flat('馆 / 木饰面','956e49',.57)
        self.paving=stone('图书馆 / 广场石材','c8bbb0',.64,80,.26,.006,'stone.jpg',(.98,.63,.0,.005),.36,4)
        self.slate=stone('图书馆 / 广场分带','786f65',.59,60,.28,.006,'stone.jpg',(.61,.50,.0,.006),.23,5)
        self.ground=stone('图书馆 / 道边石','ada396',.57,39,.26,.007)
        self.grass=stone('图书馆 / 坡地草坪','71923a',.88,38,.61,.019,'turf.jpg',None,.55,5.7)
        self.petal=[flat('图书馆 / 萱草 %d'%i,c,.59) for i,c in enumerate(('efb326','e79527','d76d16','e7bb35'))]
        self.leaf=[flat('图书馆 / 叶丛 %d'%i,c,.79) for i,c in enumerate(('46662b','658632','527227','6a863e','385927'))]

    def grid(self,g,x,y,z,w,h,cols,rows,steel=None,materials=None,t=.061,back=None):
        if steel is None: steel=self.trimblack
        if materials is None: materials=self.oblique
        if back is not None: _pane(g,x,y+.62,z,w,h,back)
        for j in range(rows):
            for i in range(cols):
                xx=x-w*.5+w*(i+.5)/cols
                zz=z-h*.5+h*(j+.5)/rows
                dx=self.details.uniform(-.007,.007)
                dz=self.details.uniform(-.006,.006)
                g.poly([(xx+u*w/(2*cols),y+.027+u*dx+v*dz,zz+v*h/(2*rows))
                        for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],self.r.choice(materials))
        detailed=materials is self.hallglass or (cols==3 and abs(w-5.74)<.001)
        for i in range(cols+1):
            u=x-w*.5+w*i/cols
            g.box(u,y+.032,z,t,.174,h,steel)
            if detailed:
                # Capture strip under the cap. Its two gasket lips clasp the glass.
                g.box(u,y+.014,z,t+.025,.055,h,self.rubber)
                g.box(u,y-.058,z,t-.014,.006,h,steel)
        for j in range(rows+1):
            v=z-h*.5+h*j/rows
            g.box(x,y+.022,v,w,.14,t,steel)
            if detailed:
                g.box(x,y+.016,v,w,.047,t+.026,self.rubber)
                for i in range(cols):
                    u=x-w*.5+w*(i+.5)/cols
                    g.box(u,y-.051,v,w/cols-t-.005,.006,t-.014,steel)

    def office(self,g,x,z,w=1.87,h=1.84,close=False,kind=0):
        p=self.r
        glass=p.choice(self.glass)
        q=self.details
        opened=kind==0 and q.random()<(.166 if close else .085)
        if opened:
            _pane(g,x+w*.25-.165,.174,z,w*.5+.33,h,glass)
            _pane(g,x-w*.25-.165,.174,z+h*.25+.16,w*.5-.33,h*.5-.32,glass)
        else:
            dx=q.uniform(-.009,.009)
            dz=q.uniform(-.008,.008)
            g.poly([(x+u*w*.5,.174+dx*u+dz*v,z+v*h*.5)
                    for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],glass)
        _pane(g,x,.78,z,w+.069,h+.08,p.choice(self.room))
        for s in (-1,1):
            g.box(x+s*(w-.062)*.5,.142,z,.064,.107,h,self.frame)
            g.box(x,.144,z+s*(h-.061)*.5,w,.107,.066,self.frame)
        g.box(x-(.33 if kind==0 else 0),.132,z,.059,.116,h,self.frame)
        if kind==0: g.box(x-w*.25-.175,.131,z+.32,w*.5-.34,.122,.059,self.frame)
        if kind==2:
            for s in (-1,1): g.box(x+s*w*.28,.136,z,.054,.119,h,self.frame)
        if close and q.random()<.22:
            height=h*q.uniform(.18,.81)
            _pane(g,x,.365,z+(h-height)*.5,w,height,q.choice(self.curtain))
            g.box(x,.365,z+h*.5-height,w,.03,.029,self.silver)
        elif p.random()<.74:
            curtain=p.choice(self.curtain)
            fill=p.choice((.20,.32,.51,.74,.94,.99))
            s=p.choice((-1,1))
            cx=x+w*s*(1-fill)*.5
            if close:
                count=math.ceil(12*w*fill)
                pts=[];quads=[]
                for k in range(count+1):
                    xx=cx+w*fill*(k/count-.5)
                    yy=.394+.05*(k%2)+q.uniform(-.011,.011)
                    pts.extend([(xx,yy,z-h/2),(xx,yy+.025,z+h/2)])
                    if k:quads.append((k*2-2,k*2,k*2+1,k*2-1))
                g.mesh(pts,quads,curtain)
            else:
                _pane(g,cx,.43,z,w*fill,h,curtain)
        g.box(x,.032,z+h*.5-.028,w,.14,.066,self.charcoal)
        if close:
            _sill(g,x,z-h*.5,w,self.frame)
            # Recessed jamb seal, glazing bead, and the narrow shadow at the
            # meeting stile. Keep all these on the fixed half of the frame.
            for s in (-1,1):
                g.box(x+s*(w/2-.007),.071,z,.014,.035,h-.051,self.rubber)
                g.box(x+s*(w/2-.069),.151,z,.012,.059,h-.122,self.rubber)
                g.box(x+s*(w/2-.054),.0855,z,.014,.006,h-.129,self.frame)
                g.box(x,.151,z+s*(h/2-.070),w-.15,.059,.013,self.rubber)
                g.box(x-(.33 if kind==0 else 0)+s*.035,.152,z,.011,.052,h-.158,self.rubber)
            g.box(x-(.33 if kind==0 else 0),.071,z,.031,.006,h-.132,self.silver)
        else:
            g.box(x,-.038,z-h*.5-.017,w+.11,.224,.058,self.frame)
        if close:
            if q.random()<.375:
                g.box(x+q.uniform(-.24,.24),.72,z+h*.344,.87,.082,.041,q.choice((self.cool,self.tube,self.warm)))
            if q.random()<.438:
                left=x+w*q.choice((-.38,.087))
                base=z-h*.5+.092
                g.box(left+.274,.284,base,.615,.183,.065,self.oak)
                for j in range(q.randint(3,7)):
                    high=q.uniform(.246,.402)
                    g.box(left+.075*j,.277,base+.032+high*.5,.067,.137,high,q.choice(self.books))
        if opened:
            a=x-w*.5+.045
            b=x-.349
            top=z+.297
            bot=z-h*.5+.09
            drop=top-bot
            theta=q.uniform(.125,.391)
            outer=.102-drop*sin(theta)
            bot=top-drop*cos(theta)
            flap=[(a,outer,bot),(b,outer,bot),(b,.102,top),(a,.102,top)]
            g.poly(flap,glass)
            for i in range(3):g.rod(flap[i],flap[i+1],.03,self.frame,4)

    def stripe(self,g,l,r,floor,level,n,*,w=1.87,h=1.84,close=False,kind=0,accent=False):
        lo=floor
        hi=floor+level
        z=floor+level*.53
        _wall(g,self.wall,l,r,lo,z-h*.5)
        _wall(g,self.wall,l,r,z+h*.5,hi)
        x0=l
        for x in _centres(l,r,n):
            _wall(g,self.wall,x0,x-w*.5,z-h*.5,z+h*.5)
            self.office(g,x,z,w,h,close,kind)
            if accent:g.box(x,-.038,z+h*.5+.081,w+.25,.225,.165,self.trim)
            x0=x+w*.5
        _wall(g,self.wall,x0,r,z-h*.5,z+h*.5)

    def tower_block(self):
        """The upper research floors have 4+4 central and 2+2 end windows."""
        base=35.17
        pitch=4.10
        top=base+12*pitch
        g=Geo('教研区 / 楼板、核心筒与出挑底板',self.tower)
        g.box(0,0,(base+top)/2,67.7,23.9,top-base,self.plaster)
        g.box(0,0,base-.27,72.24,26.89,.54,self.alloy)
        g.box(0,0,top+.06,72.44,27.29,.36,self.wall)
        for j in range(12):
            g.box(0,0,base+j*pitch,71.3,25.68,.22,self.plaster)
        g.get()
        for side,sign,tag in ((0,-1,'南'),(2,1,'北')):
            g=_face(Geo('教研区 / '+tag+'立面、腰线及窗扇',self.tower),0,sign*13.48,side)
            for j in range(12):
                z=base+j*pitch
                for s in (-1,1):
                    for a,b,n in ((2.76,18.32,4),(26.46,36.1,2)):
                        l,r=sorted((s*a,s*b))
                        self.stripe(g,l,r,z,pitch,n)
                        if j%2==0:g.box((l+r)/2,-.043,z+.14,r-l,.174,.31,self.ash)
                self.grid(g,0,.173,z+pitch*.52,5.52,2.95,3,2,
                          self.frame,t=.065,back=self.r.choice(self.room))
                _wall(g,self.wall,-2.76,2.76,z,z+.66)
                _wall(g,self.wall,-2.76,2.76,z+3.60,z+pitch)
                if j%2==0:g.box(0,-.047,z+.14,5.52,.178,.31,self.ash)
                if j%3==0:g.box(1.14,.146,z+2.29,.82,.025,.069,self.tube)
            for x in (-33.85,-11.72,-7.66,7.66,11.72,33.85):
                g.box(x,-.024,(base+top)/2,.041,.044,top-base,self.ash)
            g.get()
            g=_face(Geo('教研区 / '+tag+'双塔及竖向玻璃缝',self.tower),0,sign*16.25,side)
            for s in (-1,1):
                x=s*22.36
                for d in (-1,1):
                    g.box(x+2.88*d,1.72,63.65,3.07,3.57,57.25,self.wall)
                    g.box(x+2.88*d,1.74,94.52,3.07,3.46,4.62,self.wall)
                    g.box(x+2.88*d,-.029,93.46,3.09,.193,.31,self.charcoal)
                self.grid(g,x,.10,61.52,2.72,53.05,2,30,self.frame,t=.079,back=self.room[3])
                g.box(x,1.30,91.45,2.98,3.06,6.88,self.wall)
                g.box(x,2.94,95.58,9.06,6.6,4.44,self.cap)
                g.box(x,2.94,97.745,9.21,6.88,.11,self.ash)
                for level in (39.21,50.75,53.84,67.46,83.81):
                    g.box(x,-.063,level,2.91,.48,.14,self.frame)
                g.rod((x+s*3.86,.32,97.78),(x+s*3.86,.32,99.13),.052,self.silver,7,.019)
            g.get()
        for s in (-1,1):
            g=_face(Geo('教研区 / '+('东' if s>0 else '西')+'立面凹槽与窗楣',self.tower),36.1*s,0,s)
            for j in range(12):
                z=base+j*pitch
                for d in (-1,1):
                    a,b=sorted((d*3.37,d*13.48))
                    self.stripe(g,a,b,z,pitch,2,accent=True)
                    g.box(d*3.47,.77,z+.5*pitch,.29,1.57,pitch,self.wall)
                    if j%2==0:g.box((a+b)/2,-.042,z+.15,b-a,.183,.31,self.ash)
                self.grid(g,0,1.23,z+2.22,6.74,2.42,4,2,self.frame,back=self.room[2])
                g.box(0,1.52,z+.22,6.74,.59,1.63,self.trim)
            g.get()
        g=Geo('天际线 / 玻璃层、挑檐和天线',self.tower)
        g.box(0,0,87.08,64.5,22.8,5.68,self.plaster)
        for t,(x,y,w,n) in enumerate(((0,-12.9,66.8,9),(33.4,0,25.8,4),(0,12.9,66.8,9),(-33.4,0,25.8,4))):
            _face(g,x,y,t)
            self.grid(g,0,.10,87.22,w,5.70,4*n,3,self.frame,back=self.room[4])
            for j in range(n+1):g.box(-w/2+j*w/n,-.12,87.32,.44,.68,5.85,self.wall)
        g.tf=None
        g.box(0,0,90.06,77.68,33.52,.29,self.alloy)
        g.box(0,0,90.49,77.82,33.65,.66,self.ash)
        g.box(0,0,91.17,78.09,33.85,.91,self.cap)
        g.box(0,0,91.69,77.29,33.11,.16,self.roof)
        for s in (-1,1):
            g.box(s*38.78,0,91.85,.44,33.82,.37,self.trim)
            g.box(0,16.73*s,91.85,77.83,.35,.37,self.trim)
            for i in range(17):
                g.box(i*4.4-35.2,14.89*s,89.892,1.32,1.19,.064,self.ash)
                g.box(i*4.4-35.2,14.89*s,89.842,.54,.52,.06,self.alloy)
            g.box(22.35*s,0,93.23,8.93,24.94,3.01,self.trim)
            g.box(22.35*s,0,94.78,9.19,25.11,.23,self.roof)
            for j in range(10):
                g.box(22.35*s,-8.51,94.94+j*.118,8.27,.12,.053,self.frame)
            # Mount existing screen louvers to posts, link plant to the riser.
            for q in (-3.99,0,3.99):
                g.box(22.35*s+q,-8.421,95.46,.103,.113,1.199,self.trimblack)
            g.box(s*22.35,-8.48,96.083,8.43,.245,.137,self.alloy)
            for q in range(3):
                y=4.79+q*.364
                start=10.49-.41*q
                g.rod((s*start,y,92.22),(s*17.92,y,92.22),.117,self.frame,8)
                for x in (start,start+4.62):
                    g.rod((s*x,3.14,92.22),(s*x,y,92.22),.105,self.frame,8)
            for x in (10.,13.,16.):
                g.box(x*s,5.13,91.931,.162,1.292,.331,self.ash)
            for x in (30.46,34.77):
                y=(6.5 if s>0 else -2.37)+(x-30)*.348
                g.box(x*s,y,91.941,1.57,1.39,.359,self.trim)
                g.box(x*s,y,92.23,1.36,1.22,.376,self.trimblack)
                g.box(x*s,y,92.477,1.73,1.62,.179,self.alloy)
        g.box(0,8.52,91.79,35.81,1.13,.062,self.ash)
        for j in range(13):
            g.box(0,8.41-1.035*j,91.794,.955,.987,.054,self.trim)
        for s in (-1,1):
            for x in (10.,14.62):
                g.box(x*s,1.35,92.56,3.7,3.9,1.75,self.alloy)
                g.rod((x*s,1.35,93.43),(x*s,1.35,93.59),1.48,self.trimblack,20)
                for k in range(-7,8):
                    g.box(x*s+k*.18,1.35,93.624,.046,2*sqrt(1.48**2-(k*.18)**2),.04,self.frame)
            for k in range(8):
                x=(5.31+1.50*k)*s
                g.rod((x,-15.76,91.62),(x,-15.76,92.68),.084,self.frame,7)
        g.rod((0,-14.23,91.7),(0,-14.23,94.17),.28,self.trimblack,10)
        axis=Vector((.29,-.83,.50)).normalized()
        u=Vector((.83,.29,0)).normalized()
        v=axis.cross(u).normalized()
        origin=Vector((0,-14.23,93.93))
        verts=[tuple(origin)];faces=[]
        for j in range(1,6):
            r=j*.671
            for i in range(36):
                a=(j-1)*36+i+1
                b=(j-1)*36+(i+1)%36+1
                verts.append(tuple(origin+axis*(.077*r*r)+r*(u*cos(i*pi/18)+v*sin(i*pi/18))))
                faces.append((0,a,b) if j==1 else (a-36,a,b,b-36))
        g.mesh(verts,faces,self.alloy,True)
        for j in (0,12,24):g.rod(verts[145+j],origin+axis*2.46,.034,self.silver,6)
        g.rod(origin+axis*2.28,origin+axis*2.61,.137,self.ash,8)
        g.get()

    def podium_block(self):
        """The main reading rooms and the outer stair and lift towers."""
        g=Geo('借阅区 / 裙房板带与退台',self.podium)
        for s in (-1,1):
            g.box(s*25.26,.08,16.95,9.58,42.5,34.25,self.plaster)
            g.box(s*40.31,.5,12.96,12.44,40.31,26.41,self.plaster)
            g.box(s*40.05,.25,26.46,16.65,44.10,.45,self.wall)
            g.box(s*40.05,.25,26.76,16.17,43.71,.21,self.roof)
            g.box(s*48.16,.25,26.97,.36,44.13,.87,self.ash)
            for y in (-21.60,22.11):
                g.box(s*40.04,y,26.91,16.62,.30,.74,self.wall)
            for y in (-11.25,8.47):
                g.box(s*40.85,y,27.94,7.91,4.99,2.29,self.cap)
                g.box(s*40.85,y,29.14,8.09,5.14,.18,self.roof)
                for d in (-1,1):
                    g.box(s*40.85,y+2.52*d,28.02,6.74,.11,1.27,self.trimblack)
                    for k in range(7):g.box(s*40.85,y+2.63*d,27.48+k*.17,6.83,.12,.059,self.frame)
        for j in range(2,9):
            z=8.97+(j-2)*4.34
            g.box(0,0,z,64.76,42.25,.29,self.plaster)
        g.box(0,0,22.24,39.68,42.1,24.18,self.plaster)
        g.box(0,0,34.99,63.45,46.38,.38,self.roof)
        g.get()
        for sign,side,tag in ((1,2,'北'),(-1,0,'南')):
            g=_face(Geo('阅览区 / '+tag+'面石板与窗楣',self.podium),0,sign*22.20,side)
            for k in range(6):
                z=9.01+4.36*k
                for s in (-1,1):
                    a,b=sorted((2.87*s,21.39*s))
                    self.stripe(g,a,b,z,4.36,4,w=2.06,h=2.13,close=True)
                    if k%2==0:g.box((a+b)/2,-.062,z+.08,b-a,.189,.39,self.ash)
                self.grid(g,0,.15,z+2.19,5.74,3.19,3,2,self.frame,t=.066,back=self.room[1])
                g.box(0,.27,z+.018,5.74,.67,1.16,self.wall)
                if k%2==0:g.box(0,-.062,z+.08,5.74,.189,.39,self.ash)
                if k%2: g.box(.91,.215,z+2.73,.79,.063,.051,self.tube)
            g.box(0,.05,34.95,43.63,.38,.46,self.wall)
            for s in (-1,1):
                for x in (7.36,16.52):
                    g.box(x*s,-.049,23.13,.047,.083,23.62,self.ash)
                _wall(g,self.trim,s*20.91-.94,s*20.91+.94,0.,11.57)
                # Six-level projecting end bays.
                a,b=sorted((s*31.44,s*48.26))
                for k in range(6):
                    z=4.4*k
                    self.stripe(g,a,b,z,4.4,3,w=2.19,h=2.17 if k>1 else 2.87,close=k<4)
                    if k%2==0:g.box((a+b)/2,-.057,z+.14,b-a,.18,.42,self.ash)
                g.box(s*40.10,-.032,.29,16.28,.23,.56,self.base)
                g.box(s*46.08,-.27,13.16,3.84,.92,26.5,self.wall)
            g.get()
            g=_face(Geo('借阅区 / '+tag+'面竖井与竖向玻璃',self.podium),0,sign*(33.18 if sign>0 else 25.25),side)
            for s in (-1,1):
                x=25.21*s
                depth=12.25 if sign>0 else 5.08
                g.box(x,depth/2+.83,17.46,10.23,depth-1.42,35.14,self.plaster)
                for q in (-1,1):
                    g.box(x+q*3.49,depth*.5,17.59,3.26,depth,35.37,self.wall)
                    g.box(x+q*3.49,depth*.5,.32,3.32,depth+.14,.64,self.base)
                self.grid(g,x,.154,17.72,3.82,33.26,2,26,self.frame,t=.074,back=self.room[0])
                g.box(x,.231,.59,4.01,.62,1.09,self.base)
                g.box(x,.25,34.85,4.03,.59,1.17,self.wall)
                g.box(x,depth*.5,35.38,10.58,depth+.13,.24,self.ash)
                g.box(x,depth*.5,35.57,9.88,depth-.53,.18,self.roof)
                g.box(x,depth*.5,36.02,4.68,depth*.66,.75,self.alloy)
                for k in (0,1):
                    g.box(x,depth*.36+depth*.29*k,36.47,4.21,.89,.166,self.trimblack)
                if sign>0:
                    for k in range(3):
                        g.box(x,.056,3.35+k*.16,3.72,.29,.076,self.frame)
            g.get()
        for s in (-1,1):
            g=_face(Geo('侧面 / '+('东' if s>0 else '西')+'翼层间与遮阳板',self.podium),48.27*s,0,s)
            for k in range(6):
                z=k*4.4
                self.stripe(g,-22.2,22.2,z,4.4,10,w=2.22,h=2.11 if k>1 else 2.84,close=k<3)
                if k%2==0:g.box(0,-.059,z+.19,44.41,.22,.47,self.ash)
            g.box(0,-.07,.37,44.4,.16,.68,self.base)
            for end in (-1,1):
                x=19.26*end
                for dx in (-1,1):
                    g.box(x+dx*2.21,-.68,13.37,1.64,1.56,26.65,self.wall)
                self.grid(g,x,-1.36,13.21,2.94,24.21,2,16,back=self.room[0])
                g.box(x,-.68,25.82,2.92,1.57,1.58,self.wall)
                g.box(x,-.68,.55,3.12,1.60,1.10,self.base)
                for j in range(17):g.box(x,-1.64,1.10+j*1.515,3.39,.67,.19,self.trim)
            g.get()
            g=_face(Geo('侧面 / 上部退台与出屋面窗',self.podium),31.42*s,0,s)
            for j in range(2):
                self.stripe(g,-22.25,22.25,26.36+4.31*j,4.31,10,close=True)
            g.get()
            g=Geo('塔楼 / 上部托墙',self.podium)
            for d in (-1,1):
                g.box(33.67*s,18.21*d,30.86,4.73,7.31,8.49,self.wall)
                g.box(33.67*s,18.21*d,35.17,4.88,7.48,.22,self.ash)
            g.get()
        # The south portico projects from the main body on paired square columns.
        for s in (-1,1):
            g=Geo('南门 / 架空连廊与端柱',self.south)
            g.box(34.03*s,-26.6,8.21,28.65,8.84,.86,self.trim)
            g.box(34.03*s,-26.6,8.71,28.69,8.99,.21,self.ash)
            g.box(34.03*s,-26.6,9.01,28.67,8.85,.46,self.wall)
            g.box(34.12*s,-26.6,9.31,28.09,8.23,.17,self.roof)
            g.box(45.39*s,-31.80,8.45,5.06,5.50,1.44,self.wall)
            for x in (22.45,28.03,33.61,39.19,44.77):
                for y in (-29.55,-23.52):
                    g.box(s*x,y,3.95,.72,.72,7.84,self.wall)
                    g.box(s*x,y,.36,.79,.79,.71,self.base)
                    g.box(s*x,y,7.62,.96,.96,.36,self.trim)
            for q in (-1,1):
                g.box(45.39*s+q*1.69,-33.24,3.95,.73,.73,7.91,self.wall)
            g.get()

    def foyer(self,sign):
        name='北' if sign>0 else '南'
        c=self.north if sign>0 else self.south
        turn=2 if sign>0 else 0
        line=29.48 if sign>0 else 28.66
        transform=lambda part:_face(Geo(name+'门 / '+part,c),0,sign*line,turn)
        g=transform('挑空门楼与外框')
        width=40.46 if sign>0 else 38.91
        clear=35.47 if sign>0 else 34.40
        glass=31.22 if sign>0 else 32.35
        half=(width-clear)*.5
        top=15.34 if sign>0 else 17.61
        soffit=9.22 if sign>0 else 9.26
        for s in (-1,1):
            g.box((width-half)*.50*s,4.01,soffit*.5,half,8.02,soffit,self.signature)
            g.box((width-half)*.50*s,3.97,.321,half+.064,8.19,.622,self.base)
            g.box((glass+clear)*.25*s,4.84,soffit*.5,(clear-glass)*.5,2.43,soffit,self.trim)
        stone_lo=soffit if sign>0 else 13.97
        _facing(transform('题名带 / 花岗岩板 · 双倒角与通缝'),width,stone_lo,top,sign,self.facing)
        g.box(0,.020,(stone_lo+top)/2,width,.012,top-stone_lo,self.reveal)
        if sign>0:
            _wall(g,self.signature,-width/2,width/2,soffit,top,7.68-.026,.026)
        else:
            _wall(g,self.signature,-width/2,width/2,soffit,12.32,7.08)
            _wall(g,self.signature,-width/2,width/2,13.97,top,7.08-.026,.026)
            self.grid(g,0,.172,13.145,34.47,1.65,29,1,self.frame,self.glass,t=.068)
            for j in range(29):
                _pane(g,(j-14)*34.47/29,.47,13.145,34.47/29,1.65,self.r.choice(self.curtain))
            for s in (-1,1):g.box(s*18.33,3.54,13.145,2.21,7.08,1.65,self.signature)
        g.box(0,3.81,top+.098,width+.24,7.73,.196,self.ash)
        g.box(0,-.073,top+.022,width+.208,.041,.043,self.trimblack)
        g.box(0,-.075,top+.177,width+.238,.088,.042,self.alloy)
        for x in _centres(-width*.5,width*.5,19):
            g.box(x,-.079,top+.099,.012,.048,.111,self.charcoal)
        g.box(0,3.94,top+.26,width-.32,7.28,.132,self.roof)
        g.box(0,1.85,soffit+.021,clear,3.67,.12,self.alloy)
        for j in range(-8,9):
            g.box(j*2.08,1.87,soffit-.045,.013,3.64,.023,self.frame)
            g.rod((j*2.08,2.64,soffit-.08),(j*2.08,2.64,soffit-.028),.096,self.tube,8)
        g.box(0,8.6,.184,width,20.28,.357,self.ground)
        for j in range(3):
            g.box(0,-1.64-(2-j)*.39,(j+1)*.058+.012,clear+.48,.406,(j+1)*.116,self.trim)
            g.box(0,-1.765-(2-j)*.39,(j+1)*.116+.016,clear+.45,.038,.011,self.silver)
        if sign<0:
            for x in (-8.46,8.46):
                g.mesh([(x+d,y,z) for z,y in ((.026,-4.51),(.39,-1.37),(.018,-1.37))
                        for d in (-.94,.94)],[(0,1,3,2),(0,2,4),(1,5,3),(2,3,5,4)],self.ash)
        g.get()
        g=transform('全玻门与旋转门')
        depth=3.68
        for j in (-1,0,1):
            x=j*glass/3
            w=glass/3
            self.grid(g,x,depth,7.01,w-.13,4.34,5,2,self.trimblack,self.hallglass,t=.116)
            g.box(x,depth-.077,4.49,w,.39,1.05,self.lintel)
            g.box(x,depth-.25,4.93,w,.13,.102,self.silver)
            g.box(x,depth-.089,3.96,w,.32,.126,self.trimblack)
            self.grid(g,x,depth,3.61,w,.64,5,1,self.trimblack,self.hallglass,t=.09)
            for s in (-1,1):
                ext=(w-4.71)/2
                self.grid(g,x+s*(2.35+ext*.5),depth,1.84,ext,3.05,2,1,
                          self.trimblack,self.hallglass,t=.081)
            if j:
                self.grid(g,x,depth,1.86,4.7,2.99,4,1,self.silver,self.hallglass,t=.085)
                for offset in (-2.38,2.38):g.box(x+offset,depth-.13,1.867,.109,.21,3.07,self.silver)
                for off in (-1.34,-1.08,1.08,1.34):
                    g.rod((x+off,depth-.23,1.16),(x+off,depth-.23,2.07),.026,self.silver,6)
                g.box(x,depth-.10,3.31,4.95,.26,.217,self.bright)
                g.box(x,depth-.101,1.54,4.63,.032,.076,self.alloy)
        for i in (-1.5,-.5,.5,1.5):
            g.box(glass*i/3,depth+.038,4.81,.43,.58,8.83,self.wall if sign<0 else self.alloy)
            g.box(glass*i/3,depth-.025,.625,.47,.59,.56,self.base)
        g.rod((0,depth,.36),(0,depth,3.27),.096,self.silver,12)
        g.rod((0,depth,3.11),(0,depth,3.50),1.94,self.silver,54)
        g.rod((0,depth,3.059),(0,depth,3.12),1.90,self.trimblack,54)
        for j in range(36):
            a=tau*j/36
            if abs(cos(a))<.714:continue
            p=[(1.90*cos(t),depth+1.90*sin(t),z) for t,z in
             ((a,.37),(a+pi/18,.37),(a+pi/18,3.09),(a,3.09))]
            g.poly(p,self.hallglass[0])
            if j%3==0:g.rod(p[0],p[3],.036,self.silver,8)
            g.rod((p[0][0],p[0][1],1.55),(p[1][0],p[1][1],1.55),.043,self.alloy,6)
        for j in range(4):
            a=tau*j/4+.52
            x,y=1.89*cos(a),depth+1.89*sin(a)
            g.poly([(0,depth,.37),(x,y,.37),(x,y,3.13),(0,depth,3.13)],self.hallglass[1])
            g.rod((x,y,.37),(x,y,3.09),.035,self.silver,8)
            g.rod((0,depth,1.54),(x,y,1.54),.034,self.alloy,8)
        if sign>0:
            for x in (-6.18,6.18):
                for yy in (-1.18,-2.55):
                    for offset in (-2.82,0,2.82):
                        g.rod((x+offset,yy,.036),(x+offset,yy,1.36),.048,self.silver,7)
                    for zz in (.58,.955,1.357):
                        g.rod((x-2.82,yy,zz),(x+2.82,yy,zz),.038,self.silver,7)
                for side in (-1,1):g.rod((x+side*2.82,-1.18,1.36),(x+side*2.82,-2.55,1.36),.044,self.silver,7)
            g.box(16.61,2.57,5.18,3.39,.27,2.57,self.alloy)
            g.box(16.61,2.39,5.28,3.22,.146,2.17,self.charcoal)
        g.get()
        self.inside(transform)
        self.inscription(sign,line,12.46 if sign>0 else 15.71)

    def inside(self,transform):
        g=transform('阅览空间、接待与楼板')
        g.box(0,17.29,4.75,39.48,.38,9.34,self.plaster)
        for s in (-1,1):
            g.box(18.38*s,10.07,4.63,.26,14.08,9.15,self.plaster)
            for x in (6.12,13.85):
                for y in (8.73,15.24):
                    g.box(x*s,y,4.79,.57,.62,9.24,self.wall)
            g.box(10.28*s,13.53,1.01,8.95,1.14,1.34,self.oak)
            g.box(10.28*s,13.53,1.72,9.15,1.35,.105,self.wall)
        g.box(0,11.91,4.62,36.64,11.92,.51,self.plaster)
        for k in range(-16,17):
            g.box(k,5.986,5.51,.045,.039,1.27,self.silver)
        g.box(0,5.986,6.132,34.41,.058,.068,self.silver)
        for k in range(-3,4):
            g.box(k*1.22,9.43,.94,.25,1.41,1.16,self.trimblack)
            g.box(k*1.22,9.43,1.56,.295,1.45,.123,self.silver)
            g.box(k*1.22+.297,9.86,1.023,.38,.06,.914,self.hallglass[2])
        for j in range(3):
            for z in (4.33,8.81):
                for k in range(-7,8):
                    if (k+7)%3==0:
                        tube=self.details.choice((self.tube,self.cool,self.tube,self.warm,self.alloy))
                    x,y=2.20*k,7.25+j*4
                    g.box(x,y,z+.047,1.326,.391,.083,self.frame)
                    g.box(x,y,z-.003,1.213,.305,.055,tube)
        # Solid shelves with individually sized spines, stacked behind the glazing.
        for x in (-13.63,-8.08,-2.73,2.73,8.08,13.63):
            g.box(x,12.53,6.18,4.95,.12,2.69,self.oak)
            for d in (-1,1):
                g.box(x+2.46*d,12.32,6.18,.055,.43,2.72,self.oak)
            for k in range(7):
                z=4.876+k*.42
                g.box(x,12.265,z,4.87,.50,.047,self.oak)
                if k==6:break
                u=x-2.38
                while u<x+2.29:
                    w=self.r.uniform(.053,.136);h=self.r.uniform(.256,.384)
                    if self.details.random()<.047:
                        u+=self.details.uniform(.053,.27)
                        continue
                    g.box(u+w*.5,12.23+self.details.uniform(-.034,.032),z+.028+h/2,w-.004,.296,h,self.r.choice(self.books))
                    u+=w
        g.get()

    def inscription(self,sign,line,zz):
        tag=('北' if sign>0 else '南')+'门'
        side=2 if sign>0 else 0
        def batch(title):
            return _face(Geo(tag+' / '+title,self.letters),0,sign*line,side)
        libscript.install(batch,zz,self.name_finishes)

    def grounds(self):
        g=Geo('馆前广场 / 石板路及拼接带',self.plaza)
        g.box(0,-17.46,-.051,105,199.9,.126,self.paving)
        for y in (35.64,55.79,74.24,-34.79,-45.68,-114.42):
            g.box(0,y,.014,104.79,.39,.006,self.slate)
        for x in (-44.17,-35,-7.62,7.62,35.,44.17):
            g.box(x,57.59,.015,.35,48.03,.007,self.slate)
        for s in (-1,1):
            for x in (17.5,28.5,38.):
                g.box(s*x,-40.3,.04,3.,3.,.10,self.ground)
                g.box(s*x,-40.3,.098,2.69,2.69,.032,self.grass)
                for d in (-1,1):
                    g.box(s*x+1.46*d,-40.3,.132,.14,3.07,.121,self.ash)
                    g.box(s*x,-40.3+1.46*d,.132,2.89,.14,.122,self.ash)
        for x in (-19.82,19.82):
            for y in (46.41,64.95):
                g.box(x,y,.14,23.47,11.78,.26,self.ground)
                g.box(x,y,.286,23.12,11.40,.125,self.grass)
                for s in (-1,1):
                    g.box(x+s*11.66,y,.265,.28,11.86,.112,self.trim)
                    g.box(x,y+s*5.80,.266,23.14,.28,.114,self.trim)
        g.get()
        p=self.r
        g=Geo('北广场 / 萱草花带',self.plaza)
        for sign in (-1,1):
            for y in (46.41,64.95):
                for k in range(395):
                    x=(8.58+p.uniform(.02,1.63))*sign
                    yy=y+p.uniform(-5.43,5.43)
                    if k%3==0:
                        x=(8.68+p.uniform(0,21.89))*sign
                        yy=y+p.choice((-1,1))*(5.19+p.uniform(-.27,.31))
                    for j in range(5):
                        a=tau*(k*.618+j/5)+p.uniform(-.16,.16);h=p.uniform(.22,.54)
                        u,v=cos(a),sin(a)
                        d=.033
                        g.mesh([(x-v*d,yy+u*d,.32),(x+v*d,yy-u*d,.32),
                            (x+u*.14+v*d,yy+v*.14-u*d,.32+h*.76),
                            (x+u*.14-v*d,yy+v*.14+u*d,.32+h*.76),
                            (x+u*.35,yy+v*.35,.32+h*.58)],[(0,1,2,3),(2,4,3)],p.choice(self.leaf))
                    if k%3==0:
                        h=p.uniform(.83,1.12)
                        g.rod((x,yy,.32),(x+.04,yy,h),.007,self.leaf[0],4,.004)
                        m=p.choice(self.petal)
                        for j in range(6):
                            a=k*.30+j*pi/3
                            u,v=cos(a),sin(a)
                            g.poly([(x+.04,yy,h-.044),(x+.04+u*.044+v*.027,yy+v*.044-u*.027,h+.027),
                                    (x+.04+u*.095,yy+v*.095,h+.046),
                                    (x+.04+u*.044-v*.027,yy+v*.044+u*.027,h+.027)],m)
        g.get()
        g=Geo('北广场 / 双翼庭园灯',self.plaza)
        for s in (-1,1):
            for y in (35.62,54.56,73.82):
                x=8.69*s
                for d in (-1,1):
                    g.rod((x+d*.093,y,.021),(x+d*.093,y,4.05),.04,self.trimblack,7)
                    g.rod((x+d*.093,y,.021),(x+d*.093,y,.41),.065,self.silver,8)
                    pts=[]
                    for j in range(13):
                        t=j/12
                        w=.29*(1-t**2.17)
                        xx=x+d*.018+d*1.12*t
                        z=4.06+.29*sin(t*2.54)+.11*t
                        pts.extend(((xx,y-w,z),(xx,y,z-.068),(xx,y+w,z)))
                    faces=[]
                    for j in range(12):
                        i=j*3;faces.extend(((i,i+1,i+4,i+3),(i+1,i+2,i+5,i+4)))
                    g.mesh(pts,faces,self.alloy,True)
                g.rod((x-.23,y,3.86),(x+.23,y,3.86),.058,self.silver,8)
        g.get()


    def fan(self):
        """Two arc-shaped ranges, east/west returns and an open-air court on either side."""
        H=15.8
        def arc(cy,ro,ri,angle,count,s,tag):
            g=Geo(tag+' / 弧形窗带及双面立墙',self.annex)
            h=Geo(tag+' / 退进屋面与女儿墙',self.annex)
            for j in range(count):
                a=angle*(2*j/count-1);b=angle*(2*(j+1)/count-1)
                mid=(a+b)*.5
                points=lambda r,t:(r*sin(t),cy+s*r*cos(t))
                for radius,isouter in ((ro,True),(ri,False)):
                    th=pi-mid if s>0 else mid
                    if not isouter: th+=pi
                    width=2*radius*sin((b-a)/2)
                    x,y=points(radius*cos((b-a)*.5),mid)
                    g.tf=Matrix.Translation((x,y,0))@Matrix.Rotation(th,4,'Z')
                    h.tf=g.tf
                    for k in range(4):
                        z=k*3.95
                        if s>0 and isouter and abs(mid)<.102 and k<2:
                            self.grid(g,0,.20,z+1.943,width,3.86,3,2,self.frame,self.hallglass,t=.081)
                            g.box(0,.25,z+3.844,width+.10,.63,.25,self.ash)
                        elif k==0 and not isouter:
                            self.grid(g,0,.21,z+2.05,width,3.33,2,2,self.frame,back=self.room[3])
                            g.box(0,.21,.18,width,.56,.39,self.base)
                            g.box(0,.19,3.87,width,.54,.26,self.wall)
                        else:
                            self.stripe(g,-width/2,width/2,z,3.95,1,
                                        w=width*(.71 if k!=2 else .82),
                                        h=1.97 if k!=0 else 2.41,kind=2,close=isouter and k<3)
                        g.box(0,-.04,z+.15,width+.032,.18,.33,self.ash)
                    g.box(-width*.50,.09,8.03,.213,.53,16.20,self.trim)
                    h.box(0,-.13,H-.035,width+.25,.91,.44,self.cap)
                    h.box(0,-.097,H+.33,width+.28,.96,.243,self.ash)
                    h.box(0,.095,H+.69,width+.12,.36,.45,self.wall)
                    h.box(0,.076,H+.944,width+.146,.45,.085,self.ash)
                h.tf=None
                plan=[points(ri,a),points(ri,b),points(ro,b),points(ro,a)]
                if s<0:plan=plan[::-1]
                for level in (0,.25*H,.5*H,.75*H,H):
                    v=[(x,y,z) for z in (level-.24,level+.13) for x,y in plan]
                    h.mesh(v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],
                         self.roof if level==H else self.plaster)
                if j in (0,count-1):
                    t=a if j==0 else b
                    p0,p1=points(ri,t),points(ro,t)
                    h.poly([(*p0,.01),(*p1,.01),(*p1,H),(*p0,H)],self.wall)
            g.get();h.get()
        arc(-117.15,70.73,53.71,.601,20,1,'南区 / 北侧扇面')
        arc(-45.1,49.10,37.42,.737,16,-1,'南区 / 南弧书廊')
        g=Geo('南区 / 中央过厅与两端进深',self.annex)
        for s in (-1,1):
            g.box(33.19*s,-70.92,H/2,8.79,21.21,H,self.plaster)
            g.box(33.19*s,-70.74,H,10.34,23.10,.47,self.roof)
            g.box(33.19*s,-70.74,H+.48,10.48,.77,.68,self.ash)
            for q in (-1,1):
                g.box((33.19+q*4.98)*s,-70.74,H+.46,.34,23.23,.72,self.cap)
                g.box(33.19*s,-70.74+11.44*q,H+.46,10.46,.34,.72,self.cap)
            g.box(33.19*s,-80.43,7.88,10.21,3.82,H,self.wall)
            g.box(33.19*s,-60.53,7.88,10.19,4.18,H,self.wall)
            g.box(37.26*s,-71.11,8.26,10.46,3.99,16.56,self.wall)
            for j in range(3):g.box(37.26*s,-71.11,3.98+j*3.96,10.69,4.13,.41,self.ash)
            for j in range(3):
                y=-76.24+j*5.02
                g.box(32.94*s,y,16.93,5.40,3.29,1.98,self.cap)
                g.box(32.94*s,y,18.01,5.64,3.52,.23,self.roof)
                for x in (-1,1):
                    g.rod((32.94*s+x*1.22,y,18.08),(32.94*s+x*1.22,y,18.22),
                          1.00,self.trimblack,20)
            for sign in (-1,1):
                _face(g,s*(33.19+sign*5.05),-70.55,s*sign)
                for k in range(4):
                    self.stripe(g,-10.99,10.99,k*3.95,3.95,5,w=2.19,h=1.98,kind=0,close=False)
                    g.box(0,-.059,.15+k*3.95,22.07,.182,.33,self.ash)
            g.tf=None
        g.box(0,-72.3,8.1,13.19,21.42,16.33,self.plaster)
        g.box(0,-72.3,16.49,14.02,23.10,.63,self.roof)
        for s in (-1,1):
            _face(g,6.93*s,-72.31,s)
            self.grid(g,0,.12,8.32,21.27,15.73,10,8,self.frame)
            for j in range(5):g.box(0,-.023,.26+j*3.93,21.40,.29,.48,self.wall)
            g.box(0,.05,16.90,23.09,.31,.63,self.cap)
            g.tf=None
            g.box(17.55*s,-73.,.145,14.06,13.54,.27,self.ground)
            g.box(17.55*s,-73.,.321,13.61,13.13,.126,self.grass)
        g.box(0,-46.26,7.66,18.81,4.79,.68,self.trim)
        g.box(0,-46.26,8.04,18.99,4.82,.12,self.ash)
        for s in (-1,1):
            g.box(8.34*s,-44.64,3.84,.58,.59,7.63,self.wall)
            g.box(8.34*s,-44.64,.38,.67,.67,.76,self.base)
        for j in range(3):g.box(0,-45.47,.014+(3-j)*.061,21.02,5.21+.86*j,.122*(3-j),self.trim)
        g.get()
        # The north end of the glazed connector follows the curve of the annex.
        g=Geo('连廊 / 采光玻璃与密肋顶',self.link)
        y0=-117.78
        for side in (-1,1):
            _face(g,32.50*side,-99.88,side)
            self.grid(g,0,.08,8.03,35.86,14.74,19,8,self.frame,t=.12)
            for k in range(5):g.box(0,.13,.32+k*3.73,35.96,.74,.67,self.wall)
            for k in range(6):g.box(3.54*(2*k-5),-.12,7.71,.34,.65,15.23,self.trim)
            g.tf=None
        for j in range(5):
            g.box(0,-102.34,.12+j*3.74,64.84,30.79,.31,self.plaster)
        for j in range(30):
            x1=-32.5+j*65/30
            x2=x1+65/30
            top=lambda x:-45.10-sqrt(49.10**2-x*x)+.17
            g.poly([(x1,y0,15.13),(x2,y0,15.13),(x2,top(x2),15.13),(x1,top(x1),15.13)],self.roof)
        for i in range(12):
            x=-24+i*4
            for s in (0,1):
                u=x+2*s
                z=15.4+1.48*s
                zz=15.4+1.48*(1-s)
                for j in range(6):
                    y=y0+1.36+j*3.04
                    g.poly([(u,y,z),(u+2,y,zz),(u+2,y+3.04,zz),(u,y+3.04,z)],self.oblique[(i+j)%4])
                    g.rod((u,y,z),(u+2,y,zz),.062,self.silver,6)
                g.rod((u,y0+1.36,z),(u,y0+19.60,z),.093,self.frame,6)
            for y in (y0+1.36,y0+19.60):
                g.poly([(x,y,15.12),(x+4,y,15.12),(x+4,y,15.4),(x+2,y,16.88),(x,y,15.4)],self.oblique[2])
                g.rod((x,y,15.4),(x+2,y,16.88),.066,self.frame,7)
                g.rod((x+2,y,16.88),(x+4,y,15.4),.066,self.frame,7)
        for side in (-1,1):
            g.box(32.48*side,-99.42,15.32,.35,36.74,.44,self.cap)
            for j in range(24):
                x1=side*32.52*j/24;x2=side*32.52*(j+1)/24
                g.rod((x1,top(x1)-.73,15.34),(x2,top(x2)-.73,15.34),.157,self.cap,6)
        g.get()


def create():
    a=Library()
    a.tower_block()
    a.podium_block()
    a.foyer(1)
    a.foyer(-1)
    a.grounds()
    a.fan()
    print('LIBRARY',len(a.root.all_objects),'batches,',sum(len(o.data.polygons) for o in a.root.all_objects),'faces')
    return a.root
