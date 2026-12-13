"""The surrounding massing follows the campus plan. Context facades are typological."""
from base import *

def _exposed(name,code,vertical=False,contrast=.30):
    """Continuous weathering in construction metres, at facade and aerial scales."""
    m=flat('高区 / '+name,code,.69 if vertical else .779)
    nt=m.node_tree
    p=nt.nodes.get('Principled BSDF')
    pos=node(nt,'ShaderNodeNewGeometry',-1510,120).outputs['Position']
    def field(x,y,scale,detail,src=pos):
        n=node(nt,'ShaderNodeTexNoise',x,y)
        seti(nt,n,0,src)
        seti(nt,n,'Scale',scale)
        seti(nt,n,'Detail',detail)
        seti(nt,n,'Roughness',.63)
        return n.outputs[0]
    def mapped(v,x,y,low,high):
        n=node(nt,'ShaderNodeMapRange',x,y)
        seti(nt,n,0,v)
        seti(nt,n,'From Min',.262)
        seti(nt,n,'From Max',.716)
        seti(nt,n,'To Min',low)
        seti(nt,n,'To Max',high)
        return n.outputs[0]
    stretch=node(nt,'ShaderNodeVectorMath',-1250,-83,operation='MULTIPLY')
    seti(nt,stretch,0,pos)
    seti(nt,stretch,1,(1.48,1.48,.189) if vertical else (1.,1.,1.))
    exposure=field(-1185,472,.129 if vertical else .156,3.8)
    weather=field(-953,-123,1.14 if vertical else 1.86,3.1,stretch.outputs[0])
    grain=field(-903,-547,37.51 if vertical else 15.88,2.64)
    col=srgb(code)
    dark=tuple(k*(1.-contrast)*bias for k,bias in zip(col,(.98,.954,.939)))+(1.,)
    light=tuple(k*(1.+contrast*.93) for k in col)+(1.,)
    base=mix(nt,dark,light,mapped(exposure,-914,483,0.,1.),x=-642,y=471)
    patina=mix(nt,base,mapped(weather,-677,-26,.41,1.16),
               .307 if vertical else .42,'MULTIPLY',x=-332,y=256)
    seti(nt,p,'Base Color',mix(nt,patina,grain,.143,'MULTIPLY',x=-52,y=373))
    seti(nt,p,'Roughness',mapped(exposure,-490,-385,.467 if vertical else .528,.913))
    bump=node(nt,'ShaderNodeBump',-206,-345)
    seti(nt,bump,'Strength',.274)
    seti(nt,bump,'Distance',.013)
    seti(nt,bump,'Height',grain)
    seti(nt,p,'Normal',bump.outputs['Normal'])
    return m


class _Roofs:
    """Low relief built-up roofing, local deck gradients and leaded rainwater outlets."""
    def __init__(self):
        self.sheet=[_exposed('矿物覆面卷材 %02d'%i,c,contrast=.397) for i,c in
                    enumerate(('777570','827e76','6b6d6a','827f79','757875','8c877f'))]
        self.screed=[_exposed('水泥保护层 %02d'%i,c,contrast=.329) for i,c in
                     enumerate(('a29d93','96948b','928f88','99958d'))]
        self.patch=_exposed('重新涂覆的冷底油','575957',contrast=.283)
        self.channel=_exposed('内天沟','535552',contrast=.353)
        self.damp=_exposed('泛水积尘','666256',contrast=.382)
        self.shade=flat('高区 / 雨水篦子','343734',.64,.31)
        self.zinc=flat('高区 / 旧锌皮','8d8e89',.46,.54)
        self.lap=flat('高区 / 沥青搭接边','535450',.718)
        self.mortar=flat('高区 / 找坡抹角','898579',.713)
        self.rim=flat('高区 / 压边磨痕','aeaba1',.52,.34)

    def deck(self,g,name,w,d,z,*,small=False,light=False):
        # Local offsets deliberately distinguish the adjoining sections of Yingdong.
        p=random.Random(10073+sum((i+1)*ord(t) for i,t in enumerate(name)))
        u=p.uniform
        z+=.021+({'英东楼 | 北翼':.124,'英东楼 | 南翼':.117,
                  '英东楼 | 内院斜翼':.064,'英东楼 | 西连廊':.018}.get(name,0))
        xlim=w*.5-.298;ylim=d*.5-.298
        gutter=.274 if small else .536
        X=xlim-gutter;Y=ylim-gutter
        if min(X,Y)<.62:return
        grade=min(.155,Y*u(.010,.015))
        if small:grade=min(.048,grade)
        palette=self.screed if light else self.sheet
        default=p.choice(palette)
        # Two sloping fields meet at a high line. All patches follow the same fall.
        def height(y):return z+.032+grade*(1.-min(1.,abs(y)/Y))
        def surface(x1,x2,y1,y2,mt,offset=0.):
            if x2-x1<.008 or y2-y1<.008:return
            g.poly([(x,y,height(y)+offset) for x,y in ((x1,y1),(x2,y1),(x2,y2),(x1,y2))],mt)
        def strip(x1,x2,q1,q2,s,mt,lift):
            y1,y2=sorted((s*q1,s*q2))
            surface(x1,x2,y1,y2,mt,lift)

        # The pale reflected edge belongs inside the existing perimeter slab.
        # No second fascia is added outside of the original eaves.
        height_edge=.129 if small else (.236 if name.startswith('英东') else .319)
        for s in (-1,1):
            g.box(0,s*(ylim+.041),z+height_edge*.5-.064,2*xlim+.235,.161,
                  height_edge+.128,self.mortar)
            g.box(s*(xlim+.041),0,z+height_edge*.5-.064,.161,2*ylim,
                  height_edge+.128,self.mortar)
            g.box(0,s*(ylim+.043),z+height_edge+.019,2*xlim+.276,.202,.053,self.zinc)
            g.box(s*(xlim+.041),0,z+height_edge+.019,.202,2*ylim,.053,self.zinc)
            # Drainage courses remain open along the full length of the roof.
            g.box(0,s*(Y+gutter*.5),z-.013,2*xlim,gutter,.047,self.channel)
            g.box(s*(X+gutter*.5),0,z-.013,gutter,2*Y,.047,self.channel)
            g.box(0,s*(Y+.024),z+.016,2*X,.056,.039,self.zinc)
            g.box(s*(X+.009),0,z+.017,.031,Y*2,.039,self.zinc)
            # Vertical sheet returns close off the short triangular reveals.
            xx=s*X
            pts=[(xx,-Y,z-.008),(xx,Y,z-.008),(xx,Y,height(Y)),
                 (xx,0,height(0)),(xx,-Y,height(Y))]
            g.poly(pts if s>0 else pts[::-1],self.lap)
            g.box(0,s*Y,z+.009,X*2,.025,.048,self.lap)
            # Roll courses have a staggered end lap. Cement screeds use wider joints.
            pitch=u(2.18,3.18) if light else u(.942,1.17)
            rows=max(1,round(Y/pitch))
            pitch=Y/rows
            length=u(3.33,4.26) if light else u(7.62,10.34)
            drift=u(.08,.7)
            for row in range(rows):
                a=row*pitch;b=(row+1)*pitch
                left=-X
                start=(.265+((row*.417+drift)%1)*.729)*length
                course=p.choice(palette) if p.random()<.24 else default
                while left<X-.001:
                    right=min(X,left+(start if left==-X else length))
                    mt=course if p.random()<.81 else p.choice(palette)
                    strip(left,right,a,b,s,mt,0.)
                    if right<X-.01:
                        strip(max(left,right-.056),right,a,b,s,self.lap,.009)
                    left=right
                if row:
                    strip(-X,X,a,min(b,a+(.042 if light else .069)),s,self.lap,.012)
            # Narrow and broad repairs respect the direction of the original rolls.
            for k in range(max(1,round(w/22)) if not small else 1):
                l=u(.035,.174)*w
                left=u(-X+.16,X-l-.19)
                a=p.randrange(rows)*pitch
                b=min(Y,a+pitch*u(.46,1.55))
                mt=p.choice((self.patch,self.damp,p.choice(palette)))
                strip(left,left+l,a,b,s,mt,.02+k*.003)
            if small:continue
            # Deposits form uneven fans close to the actual low points, interrupted by
            # a metal grate. They are sloped geometry, visible from either end.
            count=max(1,round(w/u(15.6,21.3)))
            for k in range(count):
                x=-X+(k+u(.29,.71))*2*X/count
                span=min(u(.82,2.14),X-abs(x)-.09)
                if span<.27:continue
                verts=[]
                for q in range(13):
                    t=q*pi/12
                    y=s*(Y-.057-max(.0,sin(t))*u(.45,1.06))
                    verts.append((x+span*cos(t)*u(.68,.998),y,height(y)+.041))
                g.poly(verts if s<0 else verts[::-1],self.damp)
                g.box(x,s*(Y+.265),z+.009,.584,.412,.036,self.shade)
                for t in (-2,-1,0,1,2):
                    g.box(x+t*.107,s*(Y+.265),z+.038,.039,.406,.023,self.zinc)
            for k in range(max(1,int(w/4.36))):
                x=-X+2*X*(k+.5)/max(1,int(w/4.36))
                g.box(x,s*(ylim+.043),z+height_edge+.048,.047,.208,.018,self.lap)
        # A narrow, offset maintenance walk with short links to the access hatch.
        if not small and w>29 and name not in ('教三楼','英东楼 | 内院斜翼'):
            s=p.choice((-1,1))
            inner=min(Y-1.28,u(.24,.58)*Y)
            N=max(1,int((w-4.2)/1.073))
            for i in range(N):
                x=(i-.5*(N-1))*1.073
                strip(x-.514,x+.514,inner,inner+1.035,s,p.choice(self.screed),.056)
        # Roof access and skylight curbs have one small fall, without duplicating the cornice.
        if not small and name in ('教九楼','教三楼'):
            xx=w*(.274 if name=='教九楼' else -.34)
            yy=-.27*d if name=='教九楼' else .18*d
            zz=height(yy)
            g.box(xx,yy,zz+.128,2.31,1.53,.327,self.channel)
            g.box(xx,yy,zz+.32,2.49,1.71,.119,self.zinc)
            for v in (-.44,.44):
                g.box(xx,yy+v,zz+.403,2.26,.069,.057,self.rim)

def create():
    c=group('05 | Campus • 中远景建筑')
    wall1=stone('英东楼 • 浅灰面砖','aaa79f',.64,5.5,.24)
    wall2=stone('京师大厦 • 暖砂岩','be996a',.59,7,.31)
    ivory=stone('老教室 • 水刷石','b9b7a9',.72,14,.34)
    red=stone('老教室 • 砖','884b39',.71,16,.31)
    ecru=stone('浅米涂料','bbb2a4',.72,6,.28)
    charcoal=flat('深色框 • 铝','504c47',.38,.55)
    trim=flat('浅色压顶','c9c4b7',.54,.15)
    slab=stone('外墙 • 分格与阴影','746f68',.64,13,.25)
    flashing=flat('金属 • 窗套','898a89',.38,.38)
    glass=[flat('中空玻璃 '+str(i),co,.145,.51,.18) for i,co in enumerate(('363e45','405260','293740','233342','778188','4a5f6d'))]
    hvac=flat('机外板','c9c9bf',.5,.15)
    shade=flat('外机扇','464a4b',.72,.14)
    roof=flat('屋面 • 卷材','74726c',.86)
    decks=_Roofs()
    ageing={m:_exposed('风化 / '+m.name,k,True,.155) for m,k in
            ((wall1,'aaa79f'),(wall2,'be996a'),(ivory,'b9b7a9'),(ecru,'bbb2a4'))}
    wear=random.Random(20030329)
    # Separate transoms and open lights facing Peony Garden. The view across
    # the fountain catches the reflected avenue through the plane of the leaves.
    from library import _lowe
    view=[_lowe('园中窗 '+str(i),co,.095,.51,tr) for i,(co,tr) in enumerate(
        [('688381',.38),('678598',.24),('6a837a',.42),('475764',.36),('839992',.24)])]
    inside=[flat('教八窗内 '+co,co,.74) for co in ['212123','191c21','383431','24272a']]
    curtains=[flat('教八遮阳 '+co,co,.95) for co in ('ebe6cf','b7c6cc','938675','d4d1c7')]
    ray=random.Random(7213)
    high=[_lowe('上层外窗 '+str(i),co,.116,.473,tr) for i,(co,tr) in enumerate(
        [('526465',.352),('576d7b',.394),('55646d',.374),('4c6166',.332),('577078',.35)])]
    drape=[flat('旧教学楼 / 布帘 '+co,co,.86) for co in
           ('b3b3a1','9ea7a8','81796c','b4aa92','727773')]
    shadow=[flat('旧教学楼 / 室内 '+co,co,.897) for co in
            ('252a2e','494542','383736','353f43','2e3234')]
    def upper_light(g,x,z,w,h,style):
        # A shaded recess, curtains, then two slightly non-parallel panes.
        # The small slant changes the glint without a second transparent layer.
        def rect(xx,depth,zz,wide,high,m):
            g.poly([(xx+wide*a,depth,zz+high*b) for a,b in
                    ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],m)
        rect(x,-.079,z,w,h,wear.choice(shadow))
        phase=wear.random()
        if phase<.49:
            cover=wear.uniform(.182,.83)*h
            rect(x,-.097,z+(h-cover)*.5,w,cover,wear.choice(drape))
            rect(x,-.104,z+h*.5-cover,w,.033,charcoal)
        elif phase<.738:
            shadecloth=wear.choice(drape)
            for side in (-1,1):
                width=wear.uniform(.071,.474)*w
                rect(x+side*(w-width)*.5,-.098,z,width,h,shadecloth)
                rect(x+side*(w*.5-width),-.106,z,.051,h,shade)
        tone=wear.choice(high)
        for sign in (-1,1):
            xx=x+sign*w*.25
            yaw=wear.uniform(-.008,.008)
            tilt=wear.uniform(-.009,.009)
            opened=style==0 and wear.random()<.106
            split=z+h*.231 if opened else z+h*.5
            g.poly([(xx+u*w*.25,-.138+yaw*u+tilt*v,split if v==1 else z-h*.5)
                    for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],tone)
            if opened:
                y=-wear.uniform(.229,.447)
                top=z+h*.5
                g.poly([(xx-w*.25,y,split+.022),(xx+w*.25,y,split+.022),
                        (xx+w*.25,-.139,top),(xx-w*.25,-.139,top)],tone)
                g.box(xx,y,split+.034,w*.5,.038,.046,flashing)
                for side in (-1,1):
                    u=xx+w*.25*side
                    g.rod((u,-.139,top),(u,y,split+.022),.021,flashing,4)
        if style==0:
            g.box(x,-.201,z-h*.516,w+.154,.377,.068,flashing)
    def garden_side(g,x,z,w,h):
        g.box(x,-.013,z,w,.023,h,ray.choice(inside))
        left=x-w*.5
        g.box(x,-.063,z+h*.436,w,.094,.086,shade)
        if ray.random()<.81:
            cbl=ray.choice(curtains)
            if ray.random()<.38:
                l=ray.uniform(.3,1.7)
                g.box(x,-.062,z+h*.49-l*.5,w,.024,l,cbl)
                g.box(x,-.062,z+h*.5-l,w,.03,.024,shade)
            else:
                for k in (1,-1):
                    a=ray.uniform(.04,.47)*w
                    for kk in range(8):
                        g.box(x+k*(.495*w-(kk+.5)*a/8.),-.067+.013*cos(kk*3.14),z,a*.14,.019,h,cbl,.18*cos(kk*pi))
        for k in (0,1):
            x0=left+w*k*.5
            pane=ray.choice(view)
            for t,b in ((.49,.24),(.22,-.49)):
                c1=z+t*h;c2=z+b*h
                a=ray.uniform(-.022,.011)
                p=-.131
                drop=ray.uniform(.18,.49) if ray.random()<.22 and t>.4 else 0
                g.poly([(x0,p-drop,c2),(x0+w*.5,p+a-drop,c2),(x0+w*.5,p+a,c1),(x0,p,c1)],pane)
                if drop:
                    g.box(x0+w*.25,p+.5*a-drop,c2,w*.5,.044,.041,flashing)
                    for v in (0.,.5):
                        g.rod((x0+w*v,p+a*v*2,c1),(x0+w*v,p+a*v*2-drop,c2),.021,flashing,5)
        if ray.random()<.24:
            g.box(x-w*.27,-.21,z-h*.43,.23,.19,.22,slab)
            for i in range(10):
                g.rod((x-w*.27,-.21,z-h*.4),(x-w*.27+ray.uniform(-.16,.16),-.23,z-h*ray.uniform(.15,.3)),.037,shade,4,.004)
    def block(name,x,y,w,d,levels,mat,spacing=3.6,h=3.58,base=0,rot=0,style=0,close=True,facades=(0,1,2,3),cap=True):
        g=Geo(name,c)
        M=Matrix.Translation((x,y,base))@Matrix.Rotation(rot,4,'Z')
        g.tf=M
        tot=levels*h+.56
        tier=min(tot,(2.-.05)*h)
        if mat in ageing and levels>=4:
            g.box(0,0,(tier-.23)/2,w,d,tier+.23,mat)
            g.box(0,0,(tot+tier)*.5,w,d,tot-tier,ageing[mat])
        else:
            g.box(0,0,(tot-.23)/2,w,d,tot+.23,mat)
        g.box(0,0,tot+.056,w+.30,d+.30,.112,trim)
        g.box(0,0,tot+.121,w-.38,d-.38,.027,roof)
        if not name.startswith(('教十楼','教二楼')):
            decks.deck(g,name,w,d,tot+.1345,light=name.startswith('京师大厦'))
        if not close:
            # A broken cornice and spandrel bands give the distant skyline real depth.
            g.box(0,0,tot-.96,w+.24,d+.24,.26,slab)
            for sign in (-1,1):
                for l in range(1,levels):
                    g.box(0,sign*(d*.5+.072),l*h-.16,w+.12,.18,.24,trim if l%3 else slab)
                for k in range(max(1,int(w/12))):
                    g.box((k+.5)*w/max(1,int(w/12))-w/2,sign*(d/2+.25),tot*.48,1.05,.56,tot*.96,mat)
        if cap:
            # Keep the existing lift core. Cap it with aged roofing and a single
            # side intake in place of the conspicuously white roof slab.
            rx,ry=.22*w,.1*d
            rw,rd=.19*w,.39*d
            g.box(rx,ry,tot+1.64,rw,rd,3.16,ageing.get(mat,mat))
            g.box(rx,ry,tot+3.29,rw+.24,rd+.24,.19,decks.mortar)
            g.tf=M@Matrix.Translation((rx,ry,0))
            decks.deck(g,name+' / 屋面小间',rw+.24,rd+.24,tot+3.385,small=True)
            g.tf=M
            for s in (-1,1):
                length=rw*wear.uniform(.52,.727)
                offset=wear.uniform(-.077,.077)*rw
                g.box(rx+offset,ry+s*(rd*.5+.017),tot+1.899,length,.062,1.014,shade)
                for t in range(-3,4):
                    g.box(rx+offset,ry+s*(rd*.5+.073),tot+1.899+t*.141,length+.089,.102,.042,flashing)
            # Service conduit with a short vertical return at the mechanical room.
            if rw>8.6:
                f=ry-rd*.5
                g.box(rx-rw*.19,f-.584,tot+.507,rw*1.48,.441,.394,decks.zinc)
                g.box(rx+rw*.34,f-.252,tot+.871,.441,.55,1.14,decks.zinc)
            for i in range(5 if close else 1):
                u,v=U(-.40,.025)*w,U(-.35,.36)*d
                if i==0 or (name.startswith('英东楼') and i in (2,4)):
                    # Small existing ventilation positions become protected stacks.
                    rh=wear.uniform(.68,1.06)
                    g.rod((u,v,tot+.16),(u,v,tot+rh),.235,shade,9)
                    g.rod((u,v,tot+rh),(u,v,tot+rh+.142),.484,decks.zinc,10,.291)
                else:
                    g.box(u,v,tot+.483,1.39,1.73,.931,wear.choice((flashing,decks.mortar,decks.zinc)))
                    g.rod((u,v,tot+.941),(u,v,tot+.972),.527,shade,16)
                    for t in range(-4,5):
                        g.box(u+t*.115,v,tot+.984,.035,2*sqrt(.531**2-(t*.115)**2),.028,flashing)
            if close:
                for j in range(4):
                    u=w*U(-.43,.42)
                    g.rod((u,.28*d,tot),(u,.28*d,tot+U(2,6)),.033,charcoal,6)
        for side in facades:
            length,depth=(w,d) if side%2==0 else (d,w)
            g.tf=M@Matrix.Rotation(side*pi/2,4,'Z')@Matrix.Translation((0,-depth/2,0))
            n=max(1,int(length/spacing));pitch=(length-.58)/n
            g.box(0,-.11,tot-.12,length+.17,.22,.21,trim)
            if close:g.box(0,-.06,.34,length,.13,.76,slab)
            for j in range(levels):
                z=h*(j+.53)
                if style in (1,2):
                    g.box(0,-.03,z,length-.28,.075,h*.455,slab if style==2 else charcoal)
                elif close:
                    g.box(0,-.024,z+h*.42,length,.053,.082,trim)
                for i in range(n):
                    u=-length/2+.29+pitch*(i+.5)
                    r=pitch*(.57 if style==0 else .955)
                    wh=h*(.51 if style==0 else .41)
                    win=rng.choice(glass)
                    if (name=='教八楼' or name=='教九楼') and side==0:
                        garden_side(g,u,z,r,wh)
                    elif j>=2 and close:
                        upper_light(g,u,z,r,wh,style)
                    else:g.box(u,-.085,z,r,.088,wh,win)
                    if close:
                        for q in [-1,1]:
                            g.box(u+q*r*.5,-.136,z,.065,.15,wh+.12,flashing)
                            g.box(u,-.155,z+q*.5*wh,r+.22,.24,.08,trim if style!=1 else flashing)
                        g.box(u,-.14,z,.042,.08,wh,flashing)
                        g.box(u,-.14,z+wh*.238,r,.087,.049,flashing)
                        if style==1:
                            g.box(u-r*.36,-.58,z-wh*.35,.036,.93,.056,charcoal)
                            g.box(u+r*.36,-.58,z-wh*.35,.036,.93,.056,charcoal)
                            for k in range(5):g.box(u,-.31-.19*k,z-wh*.33,r,.13,.056,flashing)
                        if (style!=2 and rng.random()<(.62 if style==1 else .24)):
                            a=u+r*.23;f=z-wh*.72-.13
                            g.box(a,-.27,f,.88,.415,.56,hvac)
                            g.rod((a-.09,-.486,f),(a-.09,-.534,f),.204,shade,16)
                            for k in range(4):g.box(a-.09,-.537,f-.15+.10*k,.30,.026,.014,hvac)
                            g.box(a,-.31,f-.315,.94,.53,.05,flashing)
                            g.rod((a+.43,-.28,f),(a+.56,-.03,f+.43),.024,hvac,6)
                if close and style!=1:
                    g.box(-length*.48,-.16,z-.17,.123,.145,h,flashing)
        return g.get()
    # Yingdong, west of the bronze. The north bar joins the diagonal court.
    block('英东楼 | 北翼',-114,16,89,12.2,7,wall1,3.48,3.54,style=1,facades=(0,2,3))
    block('英东楼 | 南翼',-115,-29.8,90,12.,7,wall1,3.48,3.54,style=1,facades=(0,1,2,3))
    block('英东楼 | 内院斜翼',-96.2,-3.5,46,12,7,wall1,3.25,3.54,rot=radians(44),style=1,facades=(0,2))
    block('英东楼 | 西连廊',-126,-3.2,38,12,7,wall1,3.3,3.54,rot=radians(-44),style=1,facades=(0,2))
    block('英东楼 | 低厅',-84.1,-15,28.4,18,3,wall1,2.94,4.1,style=2,cap=False)
    g=Geo('英东楼 | 东山墙、天桥与瓷砖缝',c)
    g.box(-69.14,15.72,13,1.6,13.9,26.4,wall1)
    g.box(-69.14,15.72,26.45,1.6,13.9,.54,trim)
    g.box(-68.28,15.8,24.25,.23,12.2,2.16,slab)
    for i in range(14):
        g.box(-68.11,15.8,23.23+i*.154,.20,12.2,.085,flashing)
    for i in range(6):
        z=1.58+i*3.56
        g.box(-68.29,10.45,z,.19,1.67,2.05,glass[i])
        g.box(-68.12,10.45,z-1.05,.47,1.92,.096,flashing)
        g.box(-68.12,10.45,z,.15,.061,2.05,trim)
        g.box(-68.16,10.45,z+.50,.13,1.72,.067,trim)
        g.box(-68.09,10.45,z-1.45,.61,.92,.51,hvac)
        g.rod((-67.78,10.46,z-1.45),(-67.71,10.46,z-1.45),.19,shade,20)
    for j in range(33):g.box(-68.332,8.89+j*.425,11.5,.019,.009,23,slab)
    for j in range(61):g.box(-68.332,15.72,.075+j*.378,.019,13.87,.009,slab)
    g.box(-70.41,1.63,14.51,2.2,19.4,1.74,wall1)
    g.box(-70.41,-7.4,7.0,2.2,1.86,14.06,wall1)
    g.get()
    # Jingshi hotel tower with stepped top, tan cladding and lower conference hall.
    block('京师大厦 | 裙房',106,-4,67,75,3,wall2,4.6,4.27,style=0,cap=False,facades=(0,1))
    block('京师大厦 | 客房',99.2,11.9,51.5,34.6,12,wall2,3.36,3.49,12.92,rot=radians(-20),style=2,cap=False)
    block('京师大厦 | 西塔',87.65,13.5,23.3,31.65,13,wall2,3.88,3.56,12.9,style=0,cap=True,facades=(0,2,3))
    g=Geo('京师大厦 | 体块 • 西立面',c)
    g.box(99.4,13.1,56.1,36.8,20.8,4.7,wall2,radians(-20))
    g.box(99.4,13.1,58.6,37.3,21.4,.41,trim,radians(-20))
    g.tf=Matrix.Translation((99.4,13.1,0))@Matrix.Rotation(radians(-20),4,'Z')
    decks.deck(g,'京师大厦 | 顶层露台',37.3,21.4,58.805,light=True)
    g.tf=None
    for j in range(15):
        y=29.6-j*4.74
        g.box(72.37,y,6.2,.39,.85,12.73,wall2)
        if j not in (3,5,9,12):
            g.box(72.47,y-2.35,6.4,.19,3,9.75,glass[0])
            for k in range(13):g.box(72.24,y-2.35,1.6+k*.77,.32,3,.052,flashing)
            for k in range(5):g.box(72.25,y-.93-k*.71,6.32,.34,.068,9.71,flashing)
    for j in range(9):
        g.box(72.4,-4,12.57-j*1.49,.24,75,.034,slab)
    g.box(71.12,-4,13.23,3.6,76,.41,wall2)
    g.box(71.3,28,11.72,8,16.1,.77,wall2)
    for y in (22,34):g.box(68.41,y,5.81,1.21,1.21,11.6,wall2)
    g.get()
    label(c,'京师大厦',(75.95,13.3,61.),18.7,2.95,.071,red,-pi/2)
    # North side of transverse path: 1960s classroom bars.
    for s,y,txt in [(-1,71,'教十楼'),(1,78,'教二楼')]:
        block(txt+' | 主体',s*115,y,85,15.2,5,ivory,3.65,3.72,style=0,cap=False)
        for x in (76.5,151.):
            block(txt+' | 端部',x*s,y,11.8,24.7,5,ecru,3.38,3.76,style=0,cap=False,facades=(0,2,1 if (x>100)==(s>0) else 3))
        gg=Geo(txt+' | 双坡屋脊',c)
        for a in (-1,1):
            q=[(s*x,y+a*v,h) for x,v,h in [(69.4,0,23),(69.4,8.55,19.3),(160,8.55,19.3),(160,0,23)]]
            gg.poly(q if s*a<0 else q[::-1],slab)
            gg.box(s*115,y+a*8.17,19.17,89.5,.57,.44,trim)
        for x in (70,160):gg.poly([(s*x,y-8.,19.25),(s*x,y+8.,19.25),(s*x,y,23)],ecru)
        # Staggered rooftop vent stacks, roof seams and eaves.
        for k in range(54):
            x=s*(70.2+1.66*k)
            for d in (-1,1):
                gg.rod((x,y,23.038),(x,y+d*8.46,19.407),.027,flashing,5)
        gg.rod((s*69.3,y,23.1),(s*160.4,y,23.1),.114,flashing,8)
        for xx in (76.5,151.):
            x=s*xx
            for a in (-1,1):
                gg.box(x+a*5.86,y,19.775,.21,24.81,.44,slab)
                gg.box(x,y+a*12.33,19.775,11.8,.23,.44,slab)
            for k in range(5):
                gg.box(x+3.5,y-10.52+k*4.7,20.07,.93,.83,.76,slab)
                gg.box(x+3.5,y-10.52+k*4.7,20.52,1.02,1.1,.13,flashing)
            gg.rod((x-3.9,y-9.45,19.69),(x-3.9,y-9.45,23.76),.04,flashing,8)
        for x in (86,91,122,147):
            gg.box(s*x,y-2.23,22.23,1.95,1.61,2.08,ivory)
            gg.box(s*x,y-2.23,23.33,2.09,1.85,.19,slab)
            for k in range(3):gg.box(s*x,y-3.05,22.62+k*.21,1.83,.08,.079,flashing)
        gg.get()
    for s in (-1,1):
        block('教九楼' if s<0 else '教三楼',s*150,128,61,21,5,ivory,3.3,3.77,rot=pi/2,cap=False)
        block('教八楼' if s<0 else '教四楼',s*112,185,83,17,5,ivory,3.3,3.72)
