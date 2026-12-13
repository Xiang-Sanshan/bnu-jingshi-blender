"""Jingshi Xuetang and the old campus quadrangle. All lettering is converted to editable geometry."""
from base import *
from fabric import panel,roof_tiles,materials
from library import _lowe
R=random.Random(5103)
def runoff(mat,contrast=.47):
    nt=mat.node_tree
    p=nt.nodes.get('Principled BSDF')
    loc=node(nt,'ShaderNodeNewGeometry',-1550,-1050).outputs['Position']
    stretch=node(nt,'ShaderNodeVectorMath',-1290,-1050,operation='MULTIPLY')
    seti(nt,stretch,0,loc);seti(nt,stretch,1,(6.1,7.6,.66))
    streak=node(nt,'ShaderNodeTexNoise',-1000,-1050)
    for key,val in [('Vector',stretch.outputs[0]),('Scale',.68),('Detail',5.),('Roughness',.73)]:seti(nt,streak,key,val)
    lim=node(nt,'ShaderNodeValToRGB',-751,-1030)
    seti(nt,lim,0,streak.outputs[0])
    low,high=lim.color_ramp.elements
    low.position=.245;low.color=(.14,.1,.087,1);high.position=.48;high.color=(1.04,1.04,1.04,1)
    a=p.inputs['Base Color']
    old=a.links[0].from_socket if a.links else a.default_value[:]
    r=mix(nt,old,lim.outputs[0],contrast,'MULTIPLY',x=-283,y=-940)
    seti(nt,p,'Base Color',r)
    return mat
def bricks(col,g,wall):
    # Head and stretcher bonds on the front piers in low raking light.
    shades=[stone('烧结砖 • 第%d色'%i,s,.77,28,.32,.0019) for i,s in enumerate(('898785','858281','929191','807c78','8b8986','8a8a89'))]
    for u,v in [(-13.8,-7.04),(7.04,13.8)]:
        for k in range(126):
            z=7.85+k*.084
            start=u+.31*(k%2)*.5-.31
            while start<v:
                x0=max(u,start);x1=min(start+.31,v)
                if x1-x0>.018:
                    g.box((x0+x1)*.5,-35.097+R.uniform(-.006,.0012),z,x1-x0-.008,.023,.078,R.choice(shades))
                start+=.31
def create():
    import acadscript
    c=group('14 | 京师学堂 • 书院')
    walls,roof,metal,tile,slate,trim,edge,base,ac,black,glass=materials()
    brick=stone('学堂 | 灰砖','888887',.71,4.,.51,.008)
    stonebase=stone('学堂 | 深灰荔枝面','62605f',.6,38,.34,.003)
    frame=flat('学堂 | 深氟碳钢框','394446',.32,.54)
    bronze=flat('学堂 | 氧化包铜','757360',.38,.68)
    corn=stone('学堂 | 浅金砂岩','cdb490',.56,34,.46,.0018)
    under=stone('学堂 | 浅暖檐底','ccbfa6',.69,9,.27)
    warm=stone('学堂 | 砂色线脚','bba784',.63,37,.27)
    inlay=flat('学堂 | 窗下青灰折边','8b908e',.439,.38)
    for ma in [corn,under,warm,stonebase,brick]:runoff(ma,.398)
    marble=stone('学堂 | 白麻石','c9c6bf',.61,43,.45,.005,'stone.jpg',(.97,.59,.5,.008),.28,3.9)
    glazing=flat('学堂 | 墨青双玻','66828a',.085,.26,.58)
    glp=glazing.node_tree.nodes.get('Principled BSDF')
    glp.inputs['IOR'].default_value=1.47
    g=Geo('京师学堂 | 北厅 • 内外承重结构',c)
    # Leave a full-depth recess in the south wall behind all fifteen
    # clerestories. Maintain the outer envelope and the other elevations.
    g.box(0,1.61,8.83,25.8,65.38,17.86,brick)
    for side in (-1,1):
        g.box(side*10.18,-32.69,8.83,5.44,3.22,17.86,brick)
    g.box(0,-32.69,3.83,14.92,3.22,7.86,brick)
    g.box(.8,35.6,7.3,23.6,7.3,14.69,brick)
    g.box(-14.5,18.2,7.13,10.9,22.,14.42,brick)
    g.box(-15,18.2,14.58,11.6,22.74,.62,under)
    g.box(-15,18.2,14.91,10.6,21.74,.25,roof)
    g.box(-15,18.2,4.31,11.21,22.11,.35,corn)
    g.box(.8,36,14.74,25,7.92,.45,warm)
    g.box(0,0,17.96,28.7,70.84,.44,corn)
    g.box(0,0,18.37,30.6,72.7,.41,under)
    g.box(0,0,18.62,30.9,72.9,.123,trim)
    g.box(0,0,18.72,29.6,71.6,.17,roof)
    for s in (-1,1):
        g.box(0,35.63*s,19.04,29.61,.19,.61,trim)
        g.box(14.74*s,0,19.04,.19,71.4,.61,trim)
        for i in range(4):
            g.box(s*8.1,16*i-25,19.34,3.1,5.2,1.35,ac)
            for j in range(2):g.rod((s*8.1,16*i-26.2+j*2.4,20.),(s*8.1,16*i-26.2+j*2.4,20.16),.91,edge,18)
    # upper clerestory and a shallow ridge
    g.tf=Matrix.Rotation(pi/2,4,'Z')
    g.box(0,0,19.84,59,8,2.1,brick)
    roof_tiles(g,59,8,20.85,bronze,tile,under,.22,1.91,True)
    g.tf=None
    # lower entrance transverse portico. Glass is recessed behind the stone piers.
    piers=Geo('京师学堂 | 门柱 • 凹槽石帽',c)
    for s in (-1,1):
        g.box(s*10.85,-35.1,3.85,7.35,6.6,7.72,stonebase)
        g.box(s*10.86,-38.5,3.37,7.32,.26,4.45,stonebase)
        g.box(s*10.86,-38.67,3.36,6.28,.16,3.36,edge)
        g.box(s*10.86,-38.77,3.36,6.07,.085,3.16,stonebase)
        for i in range(-7,8):
            for mult in (-1,1):
                x=s*10.86+.49*i
                p=max(-1.5,min(1.5,(-2.951-x+s*10.86)/.87))
                q=max(-1.5,min(1.5,(2.951-x+s*10.86)/.87))
                if q-p>.02:g.rod((x+p*.87,-38.814,3.36+p*mult),(x+q*.87,-38.814,3.36+q*mult),.013,bronze,6)
        for x in (4.24,7.63):
            g.box(s*x,-37.33,3.62,1.11,2.61,7.19,stonebase)
            acadscript.pilaster(piers,s*x,stonebase,base)
            g.box(s*x,-37.36,1.36,1.27,2.79,.31,edge)
        g.box(s*5.92,-37.72,3.51,2.37,.11,4.9,glazing)
        for i in range(5):
            for j in range(9):
                xx=s*(4.92+.491*i);zz=1.45+.49*j
                g.box(xx,-38.16,zz,.056,.12,.49,bronze)
                g.box(xx+.118*s,-38.16,zz-.21,.273,.12,.043,bronze)
                if i<4:g.box(xx+.244*s,-38.115,zz+.097,.487,.09,.046,bronze)
                if j%2 and i<4:g.box(xx+.242*s,-38.17,zz+.211,.047,.12,.215,bronze)
    piers.get(.0022,3)
    g.box(0,-36.09,7.49,29.53,6.77,.72,corn)
    g.box(0,-36.91,7.88,30.19,7.01,.26,under)
    g.box(0,-36.55,8.08,29.09,6.96,.19,trim)
    g.box(0,-36.09,7.04,29.564,6.797,.18,warm)
    g.box(0,-37.26,6.355,15.5,2.48,1.19,corn)
    g.box(0,-37.26,5.7225,14.71,2.48,.075,warm)
    # The entrance is a transparent wind lobby. Its upper panes return
    # reflected trees and buildings, as well as the actual inner doors.
    transom=[_lowe('学堂门厅 '+str(i),h,.034,1.,.374) for i,h in enumerate(('bac4c3','bec6c5','c0c7c7','b3c0bf'))]
    for mat in transom:
        p=mat.node_tree.nodes.get('Principled BSDF')
        p.inputs['Coat Weight'].default_value=.98
        p.inputs['Coat IOR'].default_value=1.72
        p.inputs['Metallic'].default_value=.345
        p.inputs['Coat Roughness'].default_value=.018
        p.inputs['Roughness'].default_value=.015
    ribs=flat('学堂 | 拉丝框','807c75',.24,.66)
    lamp=flat('学堂 | 进厅顶光','eeeacd',.46)
    bs=lamp.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Emission Color'].default_value=(1.,.83,.67,1)
    bs.inputs['Emission Strength'].default_value=.27
    lining=stone('玄关 | 吊顶','8c8780',.69,4.,.22)
    plaster=stone('玄关 | 石膏板饰面','d8d5c9',.69,4.,.22)
    stone_trim=stone('进厅 | 墙石','c8b899',.62,88,.26)
    # Double-height vestibule behind the real south-facing plate glass.
    g.box(0,-34.52,3.6,7.86,.14,4.84,stone_trim)
    g.box(0,-35.398,5.63,7.94,1.689,.11,plaster)
    lobby=Geo('京师学堂 | 玄关 • 亮窗、吊顶与内门',c)
    # Stepped ceiling and unlit daylight opal bowls in the reference.
    # The high rim is sunk into the plaster, with a rolled lip below.
    for j,(px,power) in enumerate(((-2.19,.116),(.02,.172),(2.18,.083))):
        opal=flat('玄关 | 乳白罩 '+str(j),'d4d0bb',.28)
        p=opal.node_tree.nodes.get('Principled BSDF')
        p.inputs['Emission Color'].default_value=(1.,.89,.715,1.)
        p.inputs['Emission Strength'].default_value=power
        yy=-35.574+.019*sin(j*7)
        for r0,r1,z0,z1,material in [(.255,.255,5.542,5.58,ribs),(.246,.248,5.528,5.542,plaster),
                   (.193,.229,5.495,5.528,opal),(.107,.193,5.472,5.495,opal),(.024,.107,5.466,5.472,opal)]:
            lobby.rod((px,yy,z0),(px,yy,z1),r0,material,32,r1)
    for yy in (-35.956,-35.129):
        lobby.box(0,yy,5.532,7.29,.076,.09,plaster)
        lobby.box(0,yy-.041,5.547,7.29,.009,.013,bronze)
    lobby.box(0,-35.066,5.423,7.26,.16,.139,plaster)
    lobby.box(0,-35.026,5.299,7.26,.081,.109,stone_trim)
    # Back jambs and dressed stone on the returns are visible through
    # the transoms. A warm reflected strip runs above the inner doors.
    strip=flat('玄关 | 间接灯槽','f3daae',.51)
    p=strip.node_tree.nodes.get('Principled BSDF')
    p.inputs['Emission Color'].default_value=(1.,.776,.493,1.)
    p.inputs['Emission Strength'].default_value=.085
    # Concealed light, above the brow. Only bounced light should read.
    lobby.box(0,-34.954,5.207,5.38,.069,.016,strip)
    lobby.box(0,-35.012,5.217,5.51,.028,.047,stone_trim)
    source=bpy.data.lights.new('玄关 • 灯槽散射','AREA')
    source.shape='RECTANGLE';source.size=3.52;source.size_y=.074
    source.energy=9.3;source.color=(1.,.90,.727)
    wash=add('玄关 • 迎光面',source,c)
    wash.location=(.27,-35.191,5.485)
    lobby.box(0,-34.924,5.159,5.58,.149,.102,frame)
    lobby.box(0,-35.003,5.177,5.58,.01,.016,ribs)
    lobby.box(0,-34.939,4.315,5.58,.111,.077,bronze)
    lobby.box(0,-34.958,4.376,5.58,.065,.041,plaster)
    lobby.box(0,-34.937,3.43,5.58,.121,.083,frame)
    for s in (-1,1):
        for i in range(7):
            z=1.531+.607*i
            for k in range(2):
                lobby.box(s*3.605,-35.8+k*.616,z,.078,.61,.603,stone_trim)
            lobby.box(s*3.165,-35.037,z,.802,.138,.603,stone_trim)
        # Narrow louvers cut into the exposed face of each pier.
        lobby.box(s*3.68,-37.224,4.638,.032,1.01,1.216,frame)
        for j in range(19):
            lobby.box(s*3.649,-37.224,4.08+j*.062,.04,.971,.021,bronze)
        g.box(s*2.09,-34.67,3.35,3.016,.16,3.93,frame)
        g.box(s*2.09,-34.791,3.32,2.804,.09,3.72,glass[1])
        for k in range(3):
            g.box(s*(.46+k*1.15),-34.89,3.1,.046,.16,3.42,ribs)
            lobby.box(s*(.527+k*1.102),-34.938,4.728,.067,.108,.754,frame)
        for k in range(2):
            g.box(s*(1.6+k*.236),-35.2,4.47,.073,.16,2.29,bronze)
        for k in range(4):
            g.box(s*2.75,-34.918,1.79+.57*k,.863,.051,.411,corn)
    # Adjacent rows break bond, like the actual heavy staggered rails.
    levels=(1.21,3.123,3.888,4.789,5.693)
    for j,(b,t) in enumerate(zip(levels,levels[1:])):
        cuts=((-3.63,-2.42,-1.21,0,1.21,2.42,3.63) if j==0 else
              (-3.63,-2.42,0,2.42,3.63) if j%2 else (-3.63,-1.21,1.21,3.63))
        for i,(a,d) in enumerate(zip(cuts,cuts[1:])):
            y=-36.193+.00091*cos(i*4+j*2.16)
            tilt=.0032*sin(i*5.32+j*2.19)
            lobby.poly([(u,y+tilt*(u-(a+d)*.5),z) for u,z in [(a+.024,b+.024),(d-.024,b+.024),
                        (d-.024,t-.024),(a+.024,t-.024)]],transom[(i+j)%4])
        for xx in cuts:
            lobby.box(xx,-36.236,(b+t)*.5,.076,.137,t-b-.058,frame)
            lobby.box(xx-.022,-36.308,(b+t)*.5,.011,.014,t-b-.064,ribs)
    for z in levels:
        lobby.box(0,-36.224,z,7.339,.161,.071,frame)
        lobby.box(0,-36.307,z+.018,7.332,.009,.011,ribs)
    lobby.get(.00135,2)
    for j in (-1,0,1):
        g.rod((j*1.93,-37.46,5.67),(j*1.93,-37.46,5.699),.102,lamp,12)
    for k in range(16):g.box((k-7.5)*.456,-37.286,5.696,.013,2.04,.018,lining)
    g.box(0,-36.12,1.12,7.74,.47,.12,metal)
    for i in range(-3,4):
        if i:
            x=i*1.21-.08
            g.rod((x,-36.29,2.08),(x,-36.29,2.84),.026,bronze,10)
    g.box(0,-36.85,.52,14.84,6.3,1.17,marble)
    for j in range(8):
        g.box(0,-43.62+.472*j,.069*(j+1),14.2,.493,.138*(j+1),marble)
        g.box(0,-43.856+.472*j,.138*(j+1)-.011,14.22,.043,.022,base)
        for i in range(-4,5):g.box(i*1.47,-43.62+.472*j,.138*(j+1)+.002,.008,.46,.005,base)
    for s in (-1,1):
        for x in (7.42,8.01):
            a=s*x
            g.box(a,-41.68,.52,.622,4.17,1.26,trim)
            g.mesh([(a+dx,-41.68+dy,z) for dx in (-.31,.31) for dy,z in [(-2.15,1.1),(2.15,1.1),(2.15,2.3),(-2.15,1.25)]],[(0,1,2,3),(7,6,5,4),(1,0,4,5),(3,2,6,7)],marble)
        for i in range(5):g.box(s*(10+i*.68),-38.15,6.1,.028,.05,1.24,base)
    g.box(0,-34.94,.031,37.4,23,.1,marble)
    g.get(.011,2)
    acadscript.build(c,corn,lining)
    g=Geo('京师学堂 | 层间石板、深窗、帘幕',c)
    # The return above the plaque has pairs of high lights over
    # three lower sashes. Visible lining, shade and furniture depths
    # are inferred from the external views, not surveyed interiors.
    upper=Geo('京师学堂 | 南向高窗、帘轨与上层室内',c)
    clear=[_lowe('学堂高窗 '+str(i),h,.04,k,.56) for i,(h,k) in enumerate(
           [('bfcbd3',.61),('adbabe',.44),('c8d1d0',.81),('b7c5cd',.71)])]
    for m in clear:
        p=m.node_tree.nodes.get('Principled BSDF')
        p.inputs['Coat Weight'].default_value=.91
        p.inputs['Coat Roughness'].default_value=.015
        p.inputs['Roughness'].default_value=.014
    cloth=[stone('南窗 | 帘布 '+str(i),h,.844,94,.22,.00043)
           for i,h in enumerate(('dad2c1','b5b2a8','b5aa98','e6dfd3'))]
    blind=flat('南窗 | 米色百叶','b9b7a8',.54,.21)
    bead=flat('南窗 | 铝合金压条','848b91',.27,.51)
    shadow=flat('南窗 | 玻璃压边胶','242b2c',.66)
    def high_window(x,y,z,width,step,ix,k):
        pr=random.Random(91351+ix+47*k)
        h=z+2.815
        # Interior ends at the structural wall, almost four metres
        # behind each pane. The header carries a stepped ceiling.
        upper.box(x,y+2,z-.015,step,3.98,.207,stone_trim)
        upper.box(x,y+2,h+.136,step,3.98,.128,plaster)
        upper.box(x,y+.46,h+.017,width+.09,.49,.111,plaster)
        upper.box(x,y+3.908,z+1.45,step,.088,2.82,lining)
        upper.box(x,y+3.8,z+1.42,1.71,.13,2.46,bronze)
        upper.box(x,y+3.709,z+1.42,1.63,.052,2.39,frame)
        for s in (-1,1):
            upper.box(x+s*(step/2-.066),y+2.23,z+1.464,.13,3.5,2.801,plaster)
            upper.box(x+s*(width/2+.024),y+.583,z+1.729,.059,.575,2.154,lining)
        upper.box(x,y+.42,z+.367,width+.067,.585,.568,stone_trim)
        upper.box(x,y+.41,z+.655,width+.063,.588,.018,inlay)
        upper.box(x,y+1.46,h+.041,1.115,.18,.065,lining)
        upper.box(x,y+1.46,h+.004,1.08,.143,.018,lamp if (ix+2*k)%4==1 else ribs)
        # Pleats are a continuous sheet suspended from a track. Leave
        # different openings between them, including a partly drawn west bay.
        upper.box(x,y+.355,h-.065,width,.034,.038,ribs)
        cover=[(.51,.064),(.068,.056),(.061,.238),(.043,.048),(.275,.095)][ix-2]
        for side in (-1,1):
            broad=width*(cover[side>0] if k==2 else pr.uniform(.042,.32))
            folds=max(2,int(broad/.081))
            pts=[];faces=[]
            for u in range(8*folds+1):
                f=u/(8*folds);q=2*pi*f*folds
                px=x+side*(width*.497-broad*f)
                py=y+.367+.044*cos(q)+.008*sin(q*1.7)
                pts.extend([(px,py,h-.069),(px-side*.039*f,py+.008*sin(q),z+.733+.018*cos(q))])
                if u:faces.append((2*u-2,2*u-1,2*u+1,2*u))
            upper.mesh(pts,faces,pr.choice(cloth),True)
        if ix==(k+1)%5+2 or (ix==3 and k==2):
            count=pr.randint(5,24)
            for i in range(count):
                zw=h-.115-i*.036
                upper.poly([(x+a,y+.295+b,zw+.51*b) for a,b in
                           [(-.455*width,-.024),(.455*width,-.024),(.455*width,.024),(-.455*width,.024)]],blind)
            for s in (-1,1):upper.box(x+s*.283*width,y+.295,h-.089-count*.018,.006,.006,count*.036+.036,lining)
        for zz in (z+.691,h-.583,h-.034):
            upper.box(x,y+.147,zz,width,.098,.067,frame)
            upper.box(x,y+.094,zz-.017,width,.01,.009,bead)
        for j,(cuts,b,t) in enumerate([((-.49,-.266,.266,.49),z+.70,h-.59),((-.49,0,.49),h-.575,h-.038)]):
            for a in cuts:
                upper.box(x+a*width,y+.143,(b+t)*.5,.053,.093,t-b,frame)
                upper.box(x+a*width+.016,y+.092,(b+t)*.5,.008,.012,t-b,bead)
            for l,(a,d) in enumerate(zip(cuts,cuts[1:])):
                low=y+.165+pr.uniform(-.004,.004)
                top=low+pr.uniform(-.004,.004)
                # A single top-hung vent cracked open, with its own
                # moving frame. This changes which part of the sky it sees.
                if j and ix==3 and l==1 and k==2:low-=.108
                left=x+a*width+.022;right=x+d*width-.022
                vertices=[(left,low,b+.022),(right,low,b+.022),(right,top,t-.022),(left,top,t-.022)]
                upper.poly(vertices,pr.choice(clear))
                for v,w in zip(vertices,vertices[1:]+vertices[:1]):
                    upper.rod(v,w,.013 if abs(top-low)>.05 else .007,shadow,6)
    for a,w,d,n in [(0,27.6,70.16,9),(pi/2,69.9,27.5,19),(pi,27.6,70.16,9),(-pi/2,69.9,27.5,19)]:
        g.tf=Matrix.Rotation(a,4,'Z')
        y=-d*.5
        for ix in range(n):
            step=(w-.8)/n;xx=(ix-(n-1)/2)*step
            solid=(not a and abs(ix-4)>2) or (a and (ix in (0,n-1)))
            if solid:
                g.box(xx,y+.35,8.9,step,.7,17.8,brick)
                continue
            for s in [-1,1]:
                g.box(xx+s*(step*.5-.224),y+.24,8.92,.448,.48,17.84,brick)
            for k in range(5):
                z=.81+k*3.54
                if not a and k<2:continue
                g.box(xx,y+.24,z,step-.85,.45,1.33,corn)
                if k:
                    acadscript.window(g,xx,y+.015,z,step,warm,inlay)
                width=step-.96
                if not a:
                    # Retain the random stream used by the remaining facades.
                    R.choice(glass)
                    for s in (-1,1):
                        if R.random()<.69:R.uniform(.07,.27)
                    high_window(xx,y,z,width,step,ix,k)
                    continue
                g.box(xx,y+.193,z+1.738,width,.038,2.16,glazing)
                panel(g,xx,y+.438,z+1.738,width,2.16,R.choice(glass))
                for s in (-1,1):
                    g.box(xx+s*width*.475,y+.124,z+1.738,.074,.14,2.145,frame)
                    g.box(xx+s*width*.18,y+.125,z+1.738,.052,.13,2.14,frame)
                    if R.random()<.69:g.box(xx+s*width*.397,y+.345,z+1.733,width*R.uniform(.07,.27),.026,2.07,trim)
                g.box(xx,y+.095,z+2.16,width,.131,.064,frame)
                if a:g.box(xx,y+.046,z+.663,width+.13,.397,.086,edge)
        for s in (-1,1):g.box(s*(w*.5-.27),y+.137,8.9,.61,.33,17.8,brick)
    g.tf=None
    bricks(c,g,brick)
    upper.get()
    g.get()

def quad():
    """Four detached residential bars and enclosed garden, hip roofs with attic dormers."""
    c=group('15 | 四合院 • 老校园')
    walls,roof,metal,tile,slate,trim,edge,base,ac,black,glass=materials()
    gray=stone('青瓦 • 阴纹','485055',.64,28,.51,.004)
    plaster=stone('水刷墙面 • 灰黄','b0a693',.76,8,.48,.007)
    corn=stone('院落 • 褪色粉灰','bfb9ab',.78,19,.38)
    glaze=flat('院中廊窗 • 旧玻璃','415053',.118,.50)
    iron=flat('落水管 • 绿锈','51594f',.44,.55)
    wood=stone('旧红漆','6a342b',.41,23,.43,.002)
    plinth=stone('青石基','696860',.71,12,.55,.004)
    path=stone('磨损石砖','aba18e',.65,19,.47,.004,'stone.jpg',(.63,.424,.5,.008),.27,3)
    turf=stone('老院 • 草坪','7a8535',.8,14,.62,.004,'turf.jpg',None,.71,2.52)
    runoff(plaster,.62);runoff(corn,.6)
    amber=flat('中庭 | 阳光下的麻帘','bea886',.65,.0)
    shadow=flat('中庭 | 开启处','1d2123',.59,.0)
    cool=flat('旧窗 | 玻璃深影','475861',.053,.62)
    osc=random.Random(8701)
    panes=[_lowe('四合院 %d'%i,color,.05,.59,.23 if i%2 else .36) for i,color in enumerate(('50606c','485e6d','637781','61737d','6c8787'))]
    drapes=[stone('老院 | 纱帘'+str(i),color,.9,5.21,.337) for i,color in enumerate(('c5b89d','aba694','c8c5b9','837962','8f979e'))]
    # Local dressing of the inner north elevation. Keep the existing courtyard
    # sequence independent of the handles, paint marks and paper layouts.
    hand=random.Random(49170917)
    brass=stone('老院 | 老黄铜','a57c47',.31,44,.3,.00032)
    brass.metallic=.77
    brass.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.77
    rubbed=flat('老院 | 常触铜面','d5ab69',.186,.83)
    zinc=flat('老院 | 旧锌板','7b807c',.348,.59)
    screw=flat('老院 | 螺钉亮边','a3a696',.247,.79)
    enamel=runoff(stone('老院 | 铁件绿漆','37443e',.449,37,.37,.00067),.31)
    patina=stone('老院 | 红漆旧茬','9a5b42',.583,31,.43,.00053)
    redwood=runoff(stone('老院 | 木门朱漆','824137',.386,13,.456,.0013),.281)
    redwood.node_tree.nodes.get('Principled BSDF').inputs['Coat Weight'].default_value=.31
    redwood.node_tree.nodes.get('Principled BSDF').inputs['Coat Roughness'].default_value=.277
    inset=runoff(stone('老院 | 门芯暗漆','68352b',.452,31,.302,.00072),.247)
    darkseal=flat('老院 | 批灰暗边','342724',.694)
    # Uneven, brushed alkyd paint and long exposed grain. Surface roughness
    # follows the same erosion as the colour and changes the glancing sheen.
    for coat0 in (redwood,wood,inset):
        nt=coat0.node_tree
        p=nt.nodes['Principled BSDF']
        loc=node(nt,'ShaderNodeNewGeometry',-1700,-1521).outputs['Position']
        axis=node(nt,'ShaderNodeVectorMath',-1487,-1523,operation='MULTIPLY')
        seti(nt,axis,0,loc);seti(nt,axis,1,(13.,17.,3.26))
        flake=node(nt,'ShaderNodeTexNoise',-1272,-1531)
        seti(nt,flake,'Vector',axis.outputs[0]);seti(nt,flake,'Scale',1.063)
        seti(nt,flake,'Roughness',.697);seti(nt,flake,'Detail',4.36)
        veil=node(nt,'ShaderNodeValToRGB',-1003,-1523)
        seti(nt,veil,0,flake.outputs[0])
        a1,b1=veil.color_ramp.elements
        a1.position=.378;a1.color=(.531,.391,.267,1.)
        b1.position=.648;b1.color=(1.607,1.58,1.471,1.)
        old=p.inputs['Base Color'].links[0].from_socket
        weathered=mix(nt,old,veil.outputs[0],.66,'MULTIPLY',-339,-1435)
        seti(nt,p,'Base Color',weathered)
        seti(nt,p,'Roughness',flake.outputs[0])
        seti(nt,p,'Coat Weight',.287)
        seti(nt,p,'Coat Roughness',.18)
    hingeplate=[runoff(stone('门扇 | 铰页'+str(j),h,.364+j*.117,58,.617,.00057),.41)
             for j,h in enumerate(('74745d','958970','706857'))]
    oxide=stone('门扇 | 铰页铜锈','5f563a',.752,71,.762,.0011)
    for plate in hingeplate:plate.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.584
    doorlights=[_lowe('四合院门玻 %d'%i,co,.048,.365,.545) for i,co in
                enumerate(('bbcac6','a7bbb4','acc2bc','a1b3af'))]
    for jj,pane in enumerate(doorlights):
        coat=pane.node_tree.nodes['Principled BSDF']
        coat.inputs['Coat IOR'].default_value=1.91
        coat.inputs['Coat Roughness'].default_value=.012
        coat.inputs['Coat Weight'].default_value=1.
        nt=pane.node_tree
        # Outer specular lobe of the storm pane. Use world ray tracing for
        # the opposite canopy, a separate body transmission for the room.
        film=node(nt,'ShaderNodeBsdfPrincipled',-301,-605)
        seti(nt,film,'Base Color',(.882,.939,.895,1.))
        seti(nt,film,'Metallic',1.);seti(nt,film,'Roughness',.008+jj*.002)
        seti(nt,film,'Normal',coat.inputs['Coat Normal'].links[0].from_socket)
        stack=node(nt,'ShaderNodeMixShader',246,-72)
        seti(nt,stack,0,.31+jj*.047)
        seti(nt,stack,1,coat.outputs[0]);seti(nt,stack,2,film.outputs[0])
        target=nt.nodes['Material Output']
        target.location=(518,-26);seti(nt,target,'Surface',stack.outputs[0])
    chalk=stone('老院 | 砂岩抹口','a69c89',.75,21,.56,.003)
    coping=runoff(stone('老院 | 廊柱剁斧面','b8ae98',.74,39,.431,.0025),.396)
    interior=flat('老院 | 门后背光','252827',.81)
    tread=stone('老院 | 石阶磨边','8d8576',.477,23,.49,.003)

    runoff(tread,.76)
    runoff(base,.433)
    def portal(tf):
        # The raised landing is at 0.83 m. All jambs, threshold and handles are
        # referenced to that surface. Front of the elevation faces local -Y.
        b=Geo('北楼门厅 | 门扇、门芯与抹口',c);b.tf=tf
        a=Geo('北楼门厅 | 压条、铜件、玻璃与踏步',c);a.tf=tf
        # Glazed entrance opens into a modelled through vestibule. The southern
        # and northern doors have separate fanlights and intermediate joinery.
        inner=runoff(stone('门厅 | 吸音墙','baaf98',.77,6,.62,.001),.54)
        brown=flat('门厅 | 护墙板','775344',.412,.104)
        glass=flat('门厅 | 后楼梯高窗','bdc9ba',.43)
        shader=glass.node_tree.nodes.get('Principled BSDF')
        shader.inputs['Emission Color'].default_value=(.67,.806,.927,1.)
        shader.inputs['Emission Strength'].default_value=.183
        fluorescent=flat('门厅 | 暖白灯管','fff5dc',.42)
        led=fluorescent.node_tree.nodes.get('Principled BSDF')
        led.inputs['Emission Color'].default_value=(1,.83,.63,1)
        led.inputs['Emission Strength'].default_value=.572
        high=stone('过厅 | 侧室夹丝玻璃','658079',.299,32,.417,.0015)
        screen=high.node_tree.nodes.get('Principled BSDF')
        screen.inputs['Metallic'].default_value=.136
        screen.inputs['Emission Color'].default_value=(.618,.74,.779,1.)
        screen.inputs['Emission Strength'].default_value=.113
        slats=stone('过厅 | 横帘','b0a485',.686,38,.423,.0012)
        for sign in (-1,1):
            b.box(1.92*sign,-.207,2.436,.654,.601,4.59,coping)
            # The outer pier otherwise stops at z=1.225 on the room side.
            # Bridge it to the floor, turn the timber trim around the corner
            # and wrap a stone skirting and reveal back into the corridor.
            b.box(1.851*sign,.184,2.493,.584,.55,3.344,inner)
            b.box(1.57*sign,-.042,2.421,.096,1.009,3.186,brown)
            b.box(1.529*sign,.433,2.429,.103,.107,3.193,redwood)
            b.box(1.874*sign,.468,2.413,.645,.043,3.16,inner)
            a.box(1.53*sign,-.036,1.012,.097,1.085,.337,plinth)
            a.box(1.873*sign,.507,.952,.651,.054,.205,darkseal)
            a.box(1.521*sign,-.038,1.19,.104,1.084,.036,tread)
            a.box(1.529*sign,-.037,2.15,.063,.943,.04,wood)
            # Lined edge of the masonry return, with a continuous plaster
            # field and a narrow timber strike plate.
            b.box(1.519*sign,-.052,2.569,.068,.914,2.745,inner)
            a.box(1.483*sign,-.445,2.568,.023,.088,2.743,redwood)
            a.box(1.481*sign,.337,2.561,.027,.061,2.741,wood)
            a.box(1.483*sign,-.052,1.323,.034,.816,.271,wood)
            b.box(2.32*sign,2.962,2.463,.225,6.2,3.3,inner)
            b.box(2.159*sign,2.91,1.464,.103,6.11,1.285,brown)
            b.box(2.101*sign,2.89,2.119,.054,6.054,.055,zinc)
            for k1 in range(2):
                yy=1.263+2.56*k1+.254*sign
                b.box(sign*2.19,yy,2.434,.055,1.19,3.06,wood)
                b.box(sign*2.144,yy,3.015,.058,.985,1.391,high)
                # A glazed sidelight with partially drawn slats. Hinge and
                # narrow wood rails give a return through the deep jamb.
                for row in range(16 if k1==0 else 8):
                    a.box(sign*2.105,yy,3.671-row*.052,.032,.958,.014,slats)
                for dy in (-.492,-.161,.492):
                    b.box(sign*2.091,yy+dy,3.023,.063,.055,1.418,wood)
                for z in (2.323,3.343,3.711):
                    b.box(sign*2.087,yy,z,.062,.997,.058,redwood)
                for z in (2.418,3.049):
                    a.rod((sign*2.057,yy+.47,z),(sign*2.057,yy+.47,z+.121),.022,brass,9)
                a.box(sign*2.056,yy,2.293,.116,1.143,.057,tread)
                for dy in (-.434,-.12,.208,.437):
                    a.box(sign*2.103,yy+dy,1.484,.018,.022,1.085,wood)
                for side in (-1,1):
                    a.box(sign*2.104,yy+side*.63,2.468,.11,.068,2.994,brown)
        b.box(0,-.211,4.3,3.208,.601,.648,coping)
        b.box(0,-.211,.439,3.21,.601,.791,coping)
        b.box(0,2.879,4.143,4.563,6.3,.11,inner)
        b.box(0,3.05,.742,4.66,6.45,.202,tread)
        # Return flight at the north end of the vestibule. Treads and the
        # intermediate landing are built to the same finished floor datum.
        limestone=stone('楼梯间 | 黄灰水磨石','aca796',.596,71,.645,.00219)
        bronze=runoff(stone('楼梯间 | 氧化扶手','653a28',.351,27,.609,.00086),.416)
        bronze.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.187
        baluster=runoff(stone('楼梯间 | 栏杆油漆','3b4540',.527,83,.83,.00064),.321)
        rose=flat('楼梯间 | 红色墙裙','995642',.511)
        back=stone('楼梯间 | 石灰墙','b3a990',.762,24,.355,.00115)
        smoke=flat('楼梯间 | 磨砂玻璃','6c7f86',.328)
        pane=smoke.node_tree.nodes['Principled BSDF']
        pane.inputs['Emission Color'].default_value=(.661,.726,.786,1.)
        pane.inputs['Emission Strength'].default_value=.065
        b.box(0,6.08,2.5,4.704,.14,3.36,back)
        b.box(0,5.979,2.236,3.99,.071,1.19,rose)
        b.box(0,5.91,2.842,4.031,.146,.052,wood)
        for k in range(5):
            x0=(k-2)*.632
            b.box(x0,5.948,3.391,.64,.099,1.017,wood)
            b.box(x0,5.881,3.391,.54,.027,.898,glass if k in (0,1,3) else smoke)
            for ix in range(8 if k in (0,2) else 4 if k==3 else 1):
                a.box(x0,5.813,3.819-.048*ix,.57,.033,.026,back)
            b.box(x0,5.837,3.522,.563,.068,.047,wood)
        b.box(0,5.827,2.889,3.277,.217,.047,tread)
        for sx in (-.887,1.049):
            b.box(sx,5.763,2.966,.32,.364,.161,coping)
            # Ceramic lip, saucer and glaze on the window seat.
            finish=patina if sx<0 else coping
            for zz1,zz2,r1,r2,gl in [(3.045,3.057,.148,.152,patina),
                        (3.057,3.076,.152,.159,finish),(3.076,3.107,.098,.112,finish),
                        (3.106,3.203,.112,.147,finish),(3.203,3.258,.147,.14,finish),
                        (3.258,3.291,.139,.126,finish),(3.291,3.31,.135,.135,wood)]:
                b.rod((sx,5.688,zz1),(sx,5.688,zz2),r1,gl,28,r2)
            flora=random.Random(510+round(sx))
            for k in range(39):
                az=2.399*k
                l=flora.uniform(.031,.354)
                rad=flora.uniform(.099,.346)
                end=(sx+rad*cos(az),5.644+.193*sin(az),3.304+l)
                a.rod((sx,5.62,3.301),end,.007,iron,6,.003)
                xg,yg,zg=end
                pt=Vector(end)
                ds=Vector((cos(az),sin(az),flora.uniform(-.36,.838)))*flora.uniform(.063,.157)
                cr=Vector((sin(az),-cos(az),.22))*flora.uniform(.017,.046)
                leaves=[pt+ds*q/5+sin(pi*q/5)*(.042*Vector((0,0,1))+dv*cr)
                        for q in range(6) for dv in (-1,0,1)]
                a.mesh(leaves,[(p,p+1,p+4,p+3) for p in range(15) if p%3!=2],flora.choice((iron,foliage[0],foliage[1])),True)
        start=2.696;pitch=.293;rise=.157;floor=.847
        stair_detail=random.Random(88116);un=stair_detail.uniform
        stain1=runoff(stone('楼梯间 | 磨润榉木','81513b',.393,48,.73,.0013),.46)
        brass1=flat('楼梯间 | 紧固铜帽','c4985d',.284,.718)
        runoff(limestone,.37)
        for k in range(8):
            cy=start+(k+.5)*pitch
            level=floor+(k+1)*rise
            b.box(.018,cy,(level+floor-.018)*.5,2.699,pitch+.006,level-floor-.018,limestone if k%3 else tread)
            for seg in range(3):
                xc=.018+(seg-1)*.904
                top=level+un(-.0018,.0021)
                b.box(xc,cy-.009,top-.012,.902,pitch+.029,.034,stair_detail.choice([coping,coping,limestone]))
                for ych in (-.132,-.111):
                    a.box(xc,cy+ych,top+.00545,.898,.009,.003,edge)
                for off in range(stair_detail.randint(2,8)):
                    px=xc+un(-.413,.42);ww=un(.006,.022)
                    a.poly([(px,cy-.14756,level-.128),(px+ww,cy-.14777,level-.128),
                         (px+.008,cy-.14765,level-un(.046,.099))],stair_detail.choice((coping,tread,limestone)))
            a.rod((-1.339,cy-.168,level-.019),(1.368,cy-.168,level-.019),.0074,zinc,9)
        b.box(.039,5.542,1.466,4.224,1.014,1.276,limestone)
        for sign in (-1,1):
            x=sign*1.164+.018
            for k in range(8):
                y=start+k*pitch+.047
                z=floor+(k+1)*rise
                a.rod((x,y,z),(x,y,z+.879),.017,baluster,10)
                a.rod((x,y,z),(x,y,z+.061),.042,iron,9,.029)
                for zz in (.356,.817):
                    a.rod((x,y,z+zz-.025),(x,y,z+zz+.022),.027,baluster,14)
                    a.rod((x+.019*sign,y,z+zz),(x+.031*sign,y,z+zz),.011,brass1,9)
                if k%2:
                    a.rod((x,y,z+.087),(x,y,z+.137),.023,bronze,12,.016)
            for z,radius,mat in [(.355,.016,baluster),(.821,.018,baluster),(.877,.043,bronze)]:
                a.rod((x,start+.047,floor+rise+z),(x,start+pitch*7+.047,floor+8*rise+z),radius,mat,14)
                a.rod((x,start+pitch*7+.047,floor+8*rise+z),(x,5.757,floor+8*rise+z),radius,mat,14)
            for sc in range(81):
                t0=un(.004,.984)
                y0=start+pitch*7*t0+.047
                z0=floor+rise*(1+7*t0)+.877
                a0=un(-1.3,1.7)
                x0=x+.0434*cos(a0);y1=y0-.0206*sin(a0);z1=z0+.0385*sin(a0)
                ll=un(.004,.042)
                a.poly([(x0,y1,z1),(x0,y1+ll,z1+.535*ll),(x0+.004,y1+ll*.51,z1+.26*ll+.002)],stain1)
            railend=start+.041
            for row,(z1,z2,r1,r2) in enumerate([(1.006,1.099,.083,.081),(1.099,1.116,.081,.056),
                    (1.116,1.301,.056,.056),(1.301,1.361,.057,.074),(1.361,1.386,.074,.056),
                    (1.386,1.693,.046,.039),(1.693,1.731,.039,.067),(1.731,1.754,.067,.069),
                    (1.754,1.912,.054,.054),(1.912,1.931,.061,.062),(1.931,1.948,.063,.035)]):
                b.rod((x,railend,z1),(x,railend,z2),r1,stain1 if row not in (1,7) else brass1,18,r2)
            for k in range(8):
                t1=-1.29+k*2.799/8;t2=t1+2.799/8
                a.rod((x,railend,2.006+.066*sin(t1)),(x,railend,2.006+.066*sin(t2)),.066*cos(t1),stain1,19,.066*cos(t2))
            # Smooth elbow into the level rail at the landing.
            y0=start+pitch*7+.047
            for k in range(6):
                yy=y0-.289+k*.095
                zz=floor+8*rise+.877+min(.0,(yy-y0)*rise/pitch)
                a.rod((x,yy,zz),(x,yy+.09,zz+(.048 if k<3 else .0)),.0449,stain1,18)
        # Low kick from the landing window. Retain the dark foreground stiles.
        light=bpy.data.lights.new('过厅 | 高窗间接光','AREA')
        light.shape='RECTANGLE';light.size=2.169;light.size_y=.756
        light.energy=12.64;light.color=(.816,.89,1.)
        landing=add('过厅 | 高窗漫反射',light,c)
        landing.location=tf@Vector((.0,5.694,3.369))
        landing.rotation_euler=Vector((.0,-3.3,-1.38)).to_track_quat('-Z','Y').to_euler()
        landing.visible_transmission=False;landing.visible_glossy=False
        for k in range(3):
            yy=1.09+1.96*k
            b.box(.14,yy,4.039,1.165,.318,.11,trim)
            a.box(.14,yy,3.981,1.104,.263,.017,edge)
            for s1 in (-1,1):a.box(.14,yy+.061*s1,3.965,1.061,.078,.019,fluorescent)
            for jj in range(8):
                a.box(-.36+.144*jj,yy,3.957,.011,.265,.043,zinc)
        # Light from the stairwell and the two entrance luminaires.
        for x1,y1,z1,width,power,col in [(-.6,4.21,3.87,2.06,28,(1.,.86,.71)),(.18,1.66,3.91,1.66,16,(1.,.833,.654))]:
            aLight=bpy.data.lights.new('北楼 • 门廊漫射','AREA')
            aLight.shape='RECTANGLE';aLight.size=width*.59;aLight.size_y=.131
            aLight.energy=power*2.137;aLight.color=col
            aLight.specular_factor=.05
            source=add('楼梯间 • 顶灯',aLight,c)
            source.location=tf@Vector((.14,3.05 if y1>2 else 1.09,3.914))
            source.visible_transmission=False;source.visible_glossy=False
        # A daylit stair hall. The glazed right leaf stands open on the hinge,
        # revealing the floor, wall rail and noticeboard in the return.
        ceramic=stone('过厅 | 踢脚背墙','a7aa97',.459,16,.46,.0014)
        lino=stone('过厅 | 老水磨石','97947f',.332,109,.597,.0021,'stone.jpg',(.509,.509,.5,.006),.318,1.24)
        a.box(0,2.97,.834,4.325,6.038,.026,lino)
        a.box(0,-.401,.853,3.038,.819,.013,lino)
        a.box(0,.396,.873,2.86,.752,.023,enamel)
        for h in range(12):a.box(0,.057+.061*h,.887,2.819,.012,.006,shadow)
        for side in (-1,1):
            a.box(2.088*side,2.866,.925,.059,6.03,.153,darkseal)
            a.rod((2.067*side,.468,1.807),(2.067*side,5.821,1.807),.033,rubbed,10)
            for yy in (.647,1.13,2.05,3.008,3.82,4.957,5.7):
                a.rod((2.065*side,yy,1.79),(2.158*side,yy,1.722),.015,zinc,7)
        # Leaf returns and two panels of a transfer grille below the side lights.
        for z in (1.118,1.527):
            a.box(2.087,1.314,z,.039,.393,.229,redwood)
            for j in range(6):a.box(2.058,1.314,z-.082+.032*j,.024,.329,.018,darkseal)
        # One framed bulletin inside the stairwell, two taped reading notices
        # on the back of the fixed door. Keep surfaces slightly off the glass.
        a.box(2.089,2.815,2.628,.089,1.707,1.212,redwood)
        a.box(2.036,2.815,2.628,.021,1.645,1.137,enamel)
        paper1=stone('院务 | 旧纸','dedcc4',.865,45,.235,.00061)
        paper2=stone('院务 | 灰纸','b7c9c0',.748,24,.462,.00028)
        canary=stone('院务 | 讲座海报','c99a50',.823,37,.344,.00072)
        bluepaper=stone('院务 | 蓝复写纸','688b96',.83,26,.314,.0008)
        pins=random.Random(446)
        # Paper shapes attached to the side board. Curl, rotation, ink blocks
        # and the pin locations belong to each sheet individually.
        for j,(yy,zz,w,h,angle,defl,mat) in enumerate([
          (2.309,2.684,.432,.616,.058,.042,canary),(2.796,2.885,.297,.206,-.101,.023,paper1),
          (3.175,2.734,.315,.458,-.029,.012,paper2),(3.044,2.298,.489,.224,.081,.035,bluepaper),
          (2.651,2.439,.264,.361,-.132,.057,paper1)]):
            def here(u,v,extra=0.):
                d=defl*max(0.,.54-v/h)**3*(.466+.91*u/w)
                return (2.0245-.002*j-d-extra,yy+cos(angle)*u-sin(angle)*v,
                        zz+sin(angle)*u+cos(angle)*v)
            def patch0(u,v,wd,hd,ink):
                a.poly([here(u+ds*wd*.5,v+dt*hd*.5,.0016) for ds,dt in
                        [(-1,-1),(-1,1),(1,1),(1,-1)]],ink)
            a.mesh([here((m/7-.5)*w,(n/8-.5)*h) for n in range(9) for m in range(8)],
                  [(idx,idx+8,idx+9,idx+1) for idx in range(64) if idx%8!=7],mat,True)
            if j==0:
                patch0(0,.123,.37,.199,bluepaper)
                patch0(0,.248,.296,.036,redwood)
                for k in range(5):patch0(-.031,-.053-k*.025,pins.uniform(.142,.297),.009,wood)
            elif j==3:
                for k in range(3):
                    patch0(.134-.137*k,.017,.119,.123,calico[k])
            else:
                patch0(0,h*.312,w*.592,.024,redwood if j==2 else enamel)
                for k in range(3+j):
                    patch0(w*.03,h*.153-k*.022,w*pins.uniform(.49,.881),.004,zinc)
            for sg in (-1,1) if j in (0,3) else (0,):
                p0=here(sg*.41*w,.437*h,.0017)
                a.rod(p0,(p0[0]-.012,p0[1],p0[2]),.009,brass,7)
        # A pair of paper strips held with aged adhesive on the room side.
        for xx,zz,w,h in [(-.512,2.563,.268,.364),(-.916,2.426,.175,.25)]:
            a.box(xx,-.664,zz,w,.003,h,paper1 if xx>-.75 else paper2)
            # Actual typeset leaflets on the inside of the glazing.
            entries=[('读书会',.038,.126),('从一粒种子开始',.021,.046),
                     ('周四下午　院内阅览室',.012,-.014),('欢迎带一本喜欢的书来',.012,-.049),
                     ('木铎读书小组',.010,-.126)] if xx>-.75 else [
                     ('温馨提示',.025,.075),('轻声慢行',.019,.009),('随手关门',.019,-.036)]
            for k,(text,up,baseline) in enumerate(entries):
                pos=tf@Vector((xx,-.6668,zz+baseline))
                label(c,text,pos,min(w*.88,len(text)*up*.971),up,.00031,
                      redwood if k==0 else darkseal,font='simhei.ttf' if k==0 else 'simkai.ttf')
            a.box(xx,-.667,zz+h*.24,w*.83,.001,.0028,redwood)
            for side in (-1.,1.):
                a.box(xx+side*.346*w,-.671,zz+.448*h,.037,.003,.039,coping)
        # Establish the worn reed mat and door stop at the hinge.
        a.box(1.532,-1.784,.867,.071,.096,.089,brass)

        b.box(0,-.614,4.033,3.291,.254,.172,wood)
        b.box(0,-.743,4.073,3.328,.042,.074,redwood)
        b.box(0,-.697,.841,3.18,.35,.047,tread)
        a.box(0,-.834,.869,3.01,.079,.016,zinc)
        b.box(-.021,-.669,2.423,.051,.084,3.088,darkseal)
        for s in (-1,1):
            cx=.738*s
            b.box(s*1.559,-.619,2.435,.169,.246,3.164,wood)
            b.box(s*1.617,-.75,2.432,.064,.046,3.136,redwood)
            a.box(s*1.479,-.728,2.415,.028,.031,3.087,darkseal)
            if s==1:
                hinge=Vector((1.477,-.769,0.))
                leaf=tf@Matrix.Translation(hinge)@Matrix.Rotation(radians(92.8),4,'Z')@Matrix.Translation(-hinge)
                a.tf=leaf;b.tf=leaf
            for dx in (-.657,.657):
                b.box(cx+dx,-.653,2.417,.143,.139,3.093,redwood)
            for zz,h in ((1.004,.261),(2.036,.205),(3.872,.182)):
                b.box(cx,-.652,zz,1.18,.133,h,redwood)
            # Stiles and rails surround a stepped, recessed timber field.
            b.box(cx,-.634,1.537,1.188,.089,.834,inset)
            b.box(cx,-.679,1.535,1.031,.033,.672,wood)
            # Quarter-round raised beading, old nail heads and rubbed corners.
            for sg in (-1,1):
                x1=cx+sg*.513
                a.rod((x1,-.7,1.204),(x1,-.7,1.871),.0148,inset,9)
                a.rod((cx-.518,-.7,1.536+sg*.334),(cx+.518,-.7,1.536+sg*.334),.0148,inset,9)
                for zz in (1.219,1.86,1.543):
                    a.rod((x1,-.715,zz),(x1,-.718,zz),.0079,rubbed,7)
            nicks=random.Random(9529+int(cx*10))
            un=nicks.uniform
            for _ in range(75):
                h0=un(1.211,1.847)
                x0=cx+nicks.choice((-1,1))*(.481+un(-.086,.051))
                ww=un(.002,.021);hh=un(.002,.031)
                a.poly([(x0,-.698,h0),(x0+ww*.354,-.699,h0+hh),(x0+ww,-.699,h0+hh*.45),
                        (x0+.5*ww,-.698,h0-.009)],nicks.choice((patina,wood,darkseal)))
            for t in (-1,1):
                b.box(cx+t*.548,-.705,1.531,.061,.042,.802,redwood)
                b.box(cx,-.705,1.531+t*.366,1.046,.042,.054,redwood)
                a.box(cx+t*.576,-.732,2.956,.038,.041,1.669,wood)
                a.box(cx,-.732,2.956+t*.813,1.123,.041,.042,wood)
            # Separate glazing rebates. Differing minute pane angles pick up the
            # canopy of the trees across the court, rather than a painted sky.
            for j in (-1,1):
                for k in (-1,1):
                    xx=cx+j*.284;zz=2.956+k*.404
                    warp=hand.uniform(-.013,.019)
                    yaw=hand.uniform(-.005,.005)
                    a.poly([(xx+i*.283,-.705+warp*v+yaw*i,zz+v*.401)
                            for i,v in ((-1,-1),(1,-1),(1,1),(-1,1))],hand.choice(doorlights))
            b.box(cx,-.722,2.956,.053,.065,1.635,redwood)
            b.box(cx,-.722,2.956,1.157,.065,.055,redwood)
            a.box(cx,-.729,.979,1.292,.015,.137,zinc)
            for dx in (-.612,-.272,.273,.612):
                for zz in (.934,1.024):a.rod((cx+dx,-.735,zz),(cx+dx,-.743,zz),.007,screw,8)
            # Darkened butt hinges with projecting knuckles, leaves and set screws.
            for hinge_num,z in enumerate((1.188,2.434,3.679)):
                worn=random.Random(7304+hinge_num+10*s)
                for q in (-1,1):
                    x=s*(1.477+q*.054)
                    a.box(x,-.754,z,.079,.015,.174,hingeplate[hinge_num])
                    for dz in (-.057,.057):
                        a.rod((x,-.761,z+dz),(x,-.769,z+dz),.0084,screw,7)
                        a.box(x,-.7696,z+dz,.012,.001,.002,darkseal)
                    for k in range((26,7,16)[hinge_num]):
                        dx=worn.uniform(-.035,.035);dz=worn.uniform(-.083,.083)
                        rad=worn.uniform(.001,.007)
                        a.poly([(x+dx+rad*cos(az),-.76182-k*.00001,z+dz+rad*sin(az)*worn.uniform(.6,1.17)) for az in (0,1.147,2.395,3.62,4.9)],worn.choice((screw,oxide,brass)))
                for k in range(3):
                    z0=z-.097+k*.065
                    a.rod((s*1.477,-.769,z0),(s*1.477,-.769,z0+.062),.023,
                          brass if k==1 else zinc,11)
                a.rod((s*1.477,-.769,z+.099),(s*1.477,-.769,z+.111),.026,screw,11)
            x=s*.088
            b.box(x,-.738,1.914,.088,.018,.549,brass)
            b.box(x,-.578,1.914,.088,.018,.549,brass)
            for zz in (1.755,2.068):
                a.rod((x,-.578,zz),(x,-.555,zz),.043,brass,16)
                a.rod((x,-.557,zz),(x,-.469,zz),.017,brass,12)
            a.rod((x,-.469,1.751),(x,-.469,2.071),.019,rubbed,14)
            for zz in (1.666,2.158):
                a.rod((x,-.745,zz),(x,-.754,zz),.009,screw,8)
            for zz in (1.755,2.068):
                a.rod((x,-.743,zz),(x,-.762,zz),.043,brass,16)
                a.rod((x,-.751,zz),(x,-.839,zz),.017,brass,12)
                a.rod((x,-.839,zz),(x,-.858,zz),.022,rubbed,12)
            a.rod((x,-.837,1.75),(x,-.837,2.073),.0185,rubbed,14)
            if s==1:
                a.rod((x,-.726,1.537),(x,-.751,1.537),.046,brass,18)
                a.rod((x,-.751,1.537),(x,-.761,1.537),.027,rubbed,14)
                a.box(x,-.764,1.537,.007,.009,.037,shadow)
            # Small flakes below the grips, at closing edges and by the kick plate.
            for j in range(34):
                if j<12:
                    xx=s*hand.uniform(.018,.139);zz=hand.uniform(1.681,2.16)
                    if .042<abs(xx)<.136:continue
                elif j<27:
                    xx=cx+hand.uniform(-.522,.522);zz=hand.uniform(1.056,1.119)
                else:
                    xx=s*hand.uniform(1.336,1.46);zz=hand.uniform(.989,1.781)
                width=hand.uniform(.007,.044);hh=hand.uniform(.003,.012)
                y=-.72 if j in range(12,27) else -.7235
                a.poly([(xx,y,zz),(xx+width*.67,y,zz-hh*.39),(xx+width,y,zz+hh*.71),
                        (xx+width*.14,y,zz+hh)],patina)
            # A fine abrasion line along the metal kick guard and wear on the closing stile.
            for _ in range(81):
                h0=un(1.044,1.104)
                x0=cx+un(-.612,.612)
                ww=un(.002,.066);hh=un(.002,.021)
                a.poly([(x0,-.722,h0),(x0+ww*.354,-.723,h0+hh),(x0+ww,-.723,h0+hh*.45)],
                    nicks.choice((patina,wood,darkseal,chalk)))
            a.tf=tf;b.tf=tf
            # Dressed jamb stones, recessed bed joints and an inset plinth course.
            b.box(s*1.872,-.47,2.758,.46,.636,3.356,chalk)
            b.box(s*1.872,-.483,.735,.65,.67,.749,plinth)
            b.box(s*1.872,-.495,1.133,.558,.682,.071,tread)
            for j in range(7):
                b.box(s*1.872,-.779,1.168+(j+.5)*.448,.447,.063,.441,coping)
            b.box(s*1.872,-.481,4.352,.618,.735,.109,corn)
            b.box(s*1.872,-.482,4.259,.537,.716,.079,chalk)
        # Weathered coping over the door, rain lip, down-facing bulkhead light.
        b.box(0,-.85,4.54,5.17,2.1,.23,plinth)
        b.box(0,-.852,4.683,5.246,2.128,.071,tread)
        # Overlapping sheet-metal aprons, an irregular folded edge and
        # local efflorescence on the downstands, concentrated at joints.
        flashing=[runoff(stone('门廊 | 铅灰泛水'+str(j),co,.51,42,.471,.00068),.611)
                  for j,co in enumerate(('857f73','78766d','8c8676','78786f'))]
        stainline=runoff(stone('门廊 | 雨渍','514b40',.756,22,.632,.00193),.77)
        palechip=stone('门廊 | 旧石骨料','a39b8c',.843,51,.52,.00265)
        caps=random.Random(195113);nu=caps.uniform
        limit=[-2.632,-1.831,-.777,.401,1.557,2.632]
        for k,(begin,end) in enumerate(zip(limit,limit[1:])):
            verts=[];faces=[]
            height=nu(.0,.0046)
            for j in range(61):
                t=j/60
                x=begin+(end-begin)*t
                waves=.0032*sin(1.32+43*t+k)+.007*sin(pi*t*2.3+k)
                z=4.719+height+nu(-.001,.00085)
                y=-1.932+.005*sin(pi*t*2.)-.008*(k%2)
                verts.extend([(x,y+.166,z),(x,y,z+.002),(x,y-.005+waves,z-.008),
                              (x,y-.006+waves,z-.093+waves),(x,y-.014,z-.102+waves),
                              (x,y-.023,z-.094+waves)])
                if j:
                    q=6*j
                    faces.extend([(q+i-6,q+i-5,q+i+1,q+i) for i in range(5)])
            a.mesh(verts,faces,flashing[k%4])
            b.box(begin,-1.902,4.536,.009,.012,.165,shadow)
            a.box(begin,-1.946,4.672,.022,.019,.109,zinc)
            for i in range(4):
                x=begin+.058+(end-begin-.119)*i/3.
                a.rod((x,-1.931,4.655),(x,-1.962,4.655),.009,screw,8)
            for _ in range(caps.randint(5,17)):
                x=begin+nu(.0,.09);l=nu(.022,.188);w=nu(.002,.012)
                a.poly([(x,-1.9019,4.641),(x+w,-1.9028,4.65),(x+.37*w,-1.9021,4.659-l)],
                      caps.choice((stainline,edge,plinth)))
        for k in range(31):
            x=nu(-2.57,2.57);w=nu(.012,.119)
            for _ in range(caps.randint(1,11)):
                xx=x+nu(.0,w);zz=nu(4.424,4.44);rr=nu(.002,.014)
                a.poly([(xx+rr*cos(u0)*nu(.56,1.42),-1.90214-k*.000014,zz+rr*sin(u0))
                        for u0 in (.0,.97,2.12,3.15,4.37,5.29)],caps.choice([palechip,stainline,tread,plinth]))
        a.box(0,-1.826,4.418,5.095,.039,.025,shadow)
        a.rod((0,-1.285,4.362),(0,-1.285,4.428),.234,enamel,24)
        a.rod((0,-1.285,4.303),(0,-1.285,4.367),.147,trim,24,.185)
        b.box(0,-1.029,.393,4.411,1.706,.871,corn)
        b.box(0,-.342,.223,4.435,.682,.56,plinth)
        for sg in (-1,1):
            b.box(2.25*sg,-.443,.491,.197,1.022,1.108,plinth)
            b.box(2.231*sg,-.312,1.152,.235,.771,.228,tread)
            b.box(2.322*sg,-1.413,.412,.242,.941,.948,plinth)
            b.box(2.322*sg,-1.403,.916,.281,.946,.088,tread)
            b.box(2.251*sg,-.336,1.217,.289,.893,.067,corn)
            for i in range(6):
                b.box(2.246*sg,-.404,1.507+.468*i,.236,.282,.463,coping)
        chip=stone('北楼 | 阶面旧痕','5d5b55',.73,16,.65,.0023)
        # A heavier stone below each projecting nosing. Traffic through
        # the open leaf rounds off that side more than the other one.
        pitting=random.Random(651);U=pitting.uniform
        oldriser=[runoff(stone('老院 | 阶面岩纹 '+str(j),co,.678,11,.74,.0041,
                            'stone.jpg',None,.64,1.61),.78) for j,co in enumerate(
                            ('96948a','878277','999184','aea394','736f67'))]
        polished=[runoff(stone('老院 | 踏面 '+str(j),co,.463,17,.736,.0032,
                     'stone.jpg',None,.361,1.548),.64) for j,co in enumerate(
                     ('ac9e89','a19887','c2b497','908e83'))]
        stain=stone('老院 | 阶侧暗痕','514c43',.862,12,.718,.0024)
        calc=stone('老院 | 石灰干迹','b2ab97',.729,26,.63,.00086)
        for q in range(5):
            yy=-3.6+q*.384
            h=(q+1)*.162
            b.box(0,yy+.015,h*.5-.022,4.504,.396,h-.044,stain)
            bounds=[-2.27]+[x+U(-.043,.055)+.456*(q%2) for x in [-1.443,-.372,.657,1.581]]+[2.27]
            for k,(left,right) in enumerate(zip(bounds,bounds[1:])):
                left+=.004;right-=.004
                length=right-left;center=(right+left)*.5
                z=h+U(-.0031,.0021)
                face=yy-.195+U(-.003,.0015)
                b.box(center,face+.017,z-.102,length,.035,.131,
                      pitting.choice(oldriser[:4] if abs(center)<1.53 else oldriser[1:]))
                joint=pitting.choice(polished[:3] if abs(center)<1.13 else polished[1:])
                dents=[(U(left,right),U(.013,.083),U(.004,.026)) for j in range(pitting.randint(1,5))]
                strip=[];fac=[];n=max(12,round(length*58))
                for t in range(n+1):
                    x=left+length*t/n
                    wear=.014*2.71828**(-((x-.694)/.559)**2)+.008*2.71828**(-((x+.453)/.41)**2)
                    edgechip=max(.0,max(amp*(1.-abs(x-xx)/rad) for xx,rad,amp in dents))
                    nib=edgechip*.41+wear*.42+U(.0,.0048)
                    edge0=yy-.214+nib
                    y1=z-wear
                    strip.extend([(x,yy+.177,z+.002),(x,yy-.061,z-wear*.19),
                             (x,yy-.161,y1+.001),(x,edge0+.012,y1-.003),
                             (x,edge0,y1-.011-nib*.41),(x,edge0,z-.046+edgechip*.344),
                             (x,edge0+.006,z-.053),(x,yy+.177,z-.053)])
                    if t:
                        kk=t*8
                        for j in range(8):
                            jj=(j+1)%8
                            fac.append((kk+j,kk-8+j,kk-8+jj,kk+jj))
                fac.extend([tuple(reversed(range(8))),tuple(range(kk,kk+8))])
                a.mesh(strip,fac,joint)
                for xc,rad,amp in dents:
                    for j in range(12):
                        x=xc+U(-.7,.7)*rad
                        if x<left or x>right:continue
                        w0=U(.003,.012);z1=z-.052-U(.0,.055)
                        a.poly([(x+w0*cos(r)*U(.74,1.32),face-.00094-j*.00014,z1+w0*sin(r)*U(.64,1.2))
                                 for r in (0,1.2,2.33,3.22,4.966)],pitting.choice((chip,stain,chip,tread,calc)))
                for sign in (-1,1):
                    x0=left if sign<0 else right
                    for off in range(pitting.choice([0,1,0,2,0,3,5])):
                        x=x0-sign*U(.0,.073)
                        l=U(.011,.062)
                        a.poly([(x,face-.00091,z-.16),(x-sign*U(.004,.036),face-.00092,z-.16),
                               (x-sign*.019,face-.00102,z-.16+l)],pitting.choice([stain,chip,chip,tread,chip,calc]))
        # Splayed stone coping on the cheek walls.
        for side in (-1,1):
            xx=side*2.361
            for k in range(5):
                h=(k+1)*.162+.137
                b.mesh([(xx+u,-3.593+k*.384+v,0. if lev==0 else h+v*.421+.005)
                        for lev in range(2) for u,v in ((-.094,-.191),(.094,-.191),(.094,.191),(-.094,.191))],
                       [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],oldriser[(k+2)%5])
                a.tf=tf@Matrix.Translation((xx,-3.593+k*.384,h+.046))@Matrix.Rotation(.399,4,'X')
                a.box(0,0,0,.244,.411,.082,polished[(k+1)%4])
                for _ in range(pitting.randrange(2,18)):
                    rw=U(.004,.022);edgeY=U(-.199,.167);edgeX=side*U(.082,.112)
                    a.poly([(edgeX+rw*cos(az)*U(.48,1.41),edgeY+rw*sin(az)*U(.78,1.17),.0414)
                            for az in (0.,1.04,2.26,3.19,4.1,5.23)],pitting.choice((chip,tread,limestone)))
            a.tf=tf
        aged=random.Random(192007)
        leafm=[flat('北楼 | 树叶 '+color,color,.69) for color in ['9c8770','b88c53','7e6d3a','a79446','c3b67c']]
        for j in range(324):
            q=aged.randint(-2,4)
            if q<0:
                h=.019
                yy=aged.uniform(-5.08,-3.87)
            else:
                h=(q+1)*.162+.006
                yy=-3.6+q*.384+aged.uniform(-.141,.124)
            xx=aged.uniform(-2.23,2.23)
            if abs(xx)<1.35 and aged.random()<.8:continue
            l=aged.uniform(.021,.085)
            az=aged.uniform(0,tau)
            p=Vector((xx,yy,h))
            d=Vector((cos(az),sin(az),0))*l
            w=Vector((-sin(az),cos(az),.025))*l*.294
            a.mesh([p,p+d*.57-w,p+d*.54+Vector((0,0,l*.155)),p+d,p+d*.57+w],
                   [(0,1,2),(2,1,3),(2,3,4),(0,2,4)],aged.choice(leafm))
        # Aged jamb edges. Paint is rubbed near the lower corners and
        # around the threshold. Flakes follow the direction of the grain.
        chipside=random.Random(194571)
        ru=chipside.uniform
        # Irregular flaking at the sill, corners and the hinge end, varying
        # from rubbed stone to a few exposed aggregate grains. No scatter
        # of uniformly oriented scratches up the sides of the opening.
        for sg,cx,z0,radius in [(-1,1.795,1.274,.077),(-1,1.693,1.671,.024),
                                (1,1.706,1.226,.042),(1,1.823,1.376,.054),
                                (1,1.697,3.612,.017)]:
            for k in range(chipside.randint(6,16)):
                az=ru(0,tau)
                rr=ru(0,radius)
                x0=sg*(cx+rr*cos(az));zz=z0+rr*sin(az)
                if zz<1.179:continue
                r0=ru(.002,.011)
                pts=[]
                for t in range(7):
                    r1=r0*ru(.25,1.58)
                    pts.append((x0+r1*cos(tau*t/7),-.8124-.00012*k,zz+r1*sin(tau*t/7)))
                a.poly(pts, chipside.choice([calc,chip,calc,chalk,chip]))
        b.get(.0068,3);a.get()
    condensers=Geo('北楼 | 冷凝器、支座与保温管',c)
    coil=flat('北楼 | 翅片','303638',.483,.33)
    abscoat=runoff(stone('北楼 | 老化机壳','c0bfb0',.45,39,.38,.001),.28)
    wrap=stone('北楼 | 缠包保温层','b0ab95',.643,48,.44,.001)
    # The north bar has true window recesses. Its back wall is 0.65 m behind the
    # sash; the old reflective dark backing and fixed pane behind open lights are gone.
    vint=random.Random(19310617)
    joinery=Geo('北楼 | 窗口、老木框和披水',c)
    lights=Geo('北楼 | 独立窗扇、油灰及拉手',c)
    rooms=Geo('北楼 | 纱帘与生活细节',c)
    putty=stone('北楼 | 油灰旧边','807b6e',.72,57,.403,.0018)
    linings=[runoff(stone('北楼 | 旧木框 '+str(i),co,.581,38,.39,.0016),.421)
             for i,co in enumerate(('d2cdbb','b4ae9e','bebeb2','c5c2b3','b7b5a6'))]
    def indirect(name,co,power):
        m=stone('北楼 | '+name,co,.843,34,.362,.00054)
        p=m.node_tree.nodes.get('Principled BSDF')
        p.inputs['Emission Color'].default_value=(*srgb(co),1.)
        p.inputs['Emission Strength'].default_value=power
        return m
    calico=[indirect('棉麻帘'+str(i),c0,p0) for i,(c0,p0) in enumerate(
            (('cabda2',.13),('c8cbc2',.17),('c0b5a4',.085),('a8b6b8',.121),
             ('d2cebb',.216),('a9a08e',.071),('abaca5',.102)))]
    backwall=[indirect('室内墙'+str(i),c0,p0) for i,(c0,p0) in enumerate(
              (('837965',.041),('787c75',.076),('74695b',.091),
               ('777c7c',.051),('736555',.043),('868783',.093)))]
    archive=[indirect('书脊'+str(i),c0,.152) for i,c0 in enumerate(
             ('6e4439','61737b','bcab85','80735d','adaba0','3e5653'))]
    bindings=[indirect('藏书'+str(i),c0,.238) for i,c0 in enumerate(
        ('793121','456b83','d6cd9e','95764f','adb8bf','2d5358','eae5d3','3c434e','773825','66645c','bab892','566751','3b3330','903822','49434c','745c35'))]
    foliage=[indirect('花叶'+str(i),c0,.132) for i,c0 in enumerate(('4e642b','58713a','87904a'))]
    dayglass=[]
    for i,co in enumerate(('96b1b1','8ea6aa','a1b2ad','879da3','9aafae')):
        m=_lowe('老院薄玻 %02d'%i,co,.042+.014*(i%3),.59+.088*(i%4),.426+.045*(i%5))
        ps=m.node_tree.nodes.get('Principled BSDF')
        ps.inputs['Coat Weight'].default_value=.61
        ps.inputs['Coat IOR'].default_value=1.725
        ps.inputs['Coat Roughness'].default_value=.011+.0028*i
        ps.inputs['Metallic'].default_value=.036+.011*i
        ps.inputs['Transmission Weight'].default_value=.931
        # Reflect the opposite trees and roof through the two coatings of
        # the neutral storm glazing. In-plane ripples vary across a sheet.
        nt=m.node_tree
        coord=node(nt,'ShaderNodeNewGeometry',-1390,-185).outputs['Position']
        wobble=node(nt,'ShaderNodeTexNoise',-1140,-310)
        seti(nt,wobble,'Vector',coord);seti(nt,wobble,'Scale',.703)
        seti(nt,wobble,'Roughness',.361);seti(nt,wobble,'Detail',2.1)
        warp=node(nt,'ShaderNodeBump',-879,-168)
        seti(nt,warp,'Height',wobble.outputs['Fac'])
        seti(nt,warp,'Distance',.0114);seti(nt,warp,'Strength',.64)
        fresnel=node(nt,'ShaderNodeFresnel',-592,-349)
        seti(nt,fresnel,'IOR',1.51);seti(nt,fresnel,'Normal',warp.outputs[0])
        rate=node(nt,'ShaderNodeMath',-295,-360,operation='ADD')
        seti(nt,rate,0,fresnel.outputs[0]);seti(nt,rate,1,(.039,.093,.139,.262,.425)[i])
        rate.use_clamp=True
        mirror=node(nt,'ShaderNodeBsdfPrincipled',-367,-716)
        seti(nt,mirror,'Base Color',(.728,.821,.867,1))
        seti(nt,mirror,'Metallic',1.);seti(nt,mirror,'Roughness',.009+.0039*i)
        seti(nt,mirror,'Normal',warp.outputs[0])
        both=node(nt,'ShaderNodeMixShader',231,-10)
        seti(nt,both,0,rate.outputs[0]);seti(nt,both,1,ps.outputs[0]);seti(nt,both,2,mirror.outputs[0])
        target=nt.nodes.get('Material Output')
        target.location=(506,101);seti(nt,target,'Surface',both.outputs[0])
        dayglass.append(m)
    slat=[indirect('遮阳百叶'+str(ix),co,pw) for ix,(co,pw) in enumerate(
          (('d6c7a2',.437),('a1b1a6',.316),('bdb8ac',.183)))]
    webbing=indirect('帘带','b7a48f',.23)
    chalky=runoff(stone('老院 | 返碱处','ab9d8a',.87,26,.53,.0033),.62)
    cast=runoff(stone('老院 | 窗口水泥','a69b88',.889,35,.494,.0042),.73)
    chips=stone('老院 | 披水边脱落','74695a',.804,52,.498,.0034)
    ware=[indirect('窗台陶器'+str(j),co,.189) for j,co in enumerate(('954831','ccc5b3','566561','936a48'))]
    loam=stone('微景 | 养花土','49372f',.94,84,.83,.0035)
    lobes=[indirect('盆栽叶'+str(j),co,.225) for j,co in enumerate(('506836','576e2e','3b6423','788f3d','9d9932','a9bd68'))]
    def indoor_rack(i,f,step):
        # A personal arrangement of each south-facing sill. No plant on
        # either side of the same pane, and no plant against a low blind.
        arrangements={(8,0):(-.358,'vine',.107,2),(10,1):(-.562,'strap',.139,0),
                      (12,0):(.425,'rosette',.089,1),(5,2):(.156,'vine',.083,3),
                      (16,0):(-.23,'rosette',.093,0),(1,1):(-.5,'vine',.086,1),
                      (17,1):(.39,'strap',.134,2),(13,2):(-.18,'vine',.119,0),
                      (3,0):(.23,'strap',.127,1)}
        if (i,f) not in arrangements:return
        xx,kind,sz,id=arrangements[(i,f)]
        arr=random.Random(5140*f+3712*i);ru=arr.uniform
        cy=.009;r=rooms
        a0=Vector((xx,cy,-.977))
        shape={'vine':1.18,'strap':1.31,'rosette':.691}[kind]
        top=sz*shape
        pot=ware[id];up=Vector((0,0,1.))
        r.rod(a0,a0+up*.016,sz*.956,pot,23,sz*1.064)
        r.rod(a0+up*.016,a0+up*top,sz*.681,pot,23,sz*.945)
        r.rod(a0+up*(top-.024),a0+up*top,sz*.96,pot,23,sz)
        r.rod(a0+up*top,a0+up*(top+.004),sz*.89,loam,23)
        root=a0+up*top
        # Curved ribbed leaves, variable crown spreading in the narrow reveal.
        def blade(pt,az,length,spread,width,sag,index,curve=0.):
            ray=Vector((cos(az),sin(az)*.373,.0))
            cross=Vector((-sin(az),cos(az),.134))
            vertices=[];faces=[]
            for t in range(10):
                s=t/9
                p=pt+ray*(spread*(.27*s+.73*s*s))+up*(s*length-s*s*s*s*sag)
                p+=cross*curve*sin(pi*s)
                p.y=min(.109,max(-.149,p.y))
                d=width*(.007+sin(pi*s)**(.684 if kind!='strap' else .503))
                vertices.extend((p-d*cross,p+.267*d*up,p+d*cross))
                if t:
                    k=t*3
                    faces.extend([(k-3,k,k+1,k-2),(k-2,k+1,k+2,k-1)])
            r.mesh(vertices,faces,lobes[index],True)
        if kind=='vine':
            for i1 in range(4):
                p=root+Vector((ru(-.034,.015),ru(-.037,.007),.0))
                az=(pi if i1==1 else 0)+ru(-1.69,1.69)
                walk=ru(.038,.077)
                for k in range(arr.randint(3,7)):
                    q=p+Vector((walk*cos(az),walk*.387*sin(az),ru(.03,.071)-k*.016))
                    q.y=min(.082,max(-.136,q.y))
                    r.rod(p,q,ru(.002,.006),foliage[0],5)
                    blade(q,az+(-1)**k*ru(.76,1.47),ru(.057,.136),ru(.043,.083),ru(.015,.042),ru(.036,.114),arr.randrange(4),.013)
                    az+=ru(-.712,.56);p=q
        else:
            for k in range(26 if kind=='strap' else 17):
                az=2.39*k+ru(-.117,.117)
                l=ru(.247,.637) if kind=='strap' else ru(.059,.163)
                blade(root+Vector((.042*cos(az),.042*sin(az),.001)),az,l,
                        ru(.086,.261) if kind=='strap' else ru(.054,.085),
                        ru(.009,.021) if kind=='strap' else ru(.018,.047),
                        l*ru(.122,.82),arr.randrange(6),ru(-.026,.019))
    def north_sash(tf,i,f,w):
        a=joinery;b=lights;r=rooms
        a.tf=b.tf=r.tf=tf
        u=vint.uniform
        paint=vint.choice(linings)
        step=w/3.
        # The backing catches the light coming through this window. Small warm
        # differences account for daylight from other openings beyond the reveal.
        wall=vint.choice(backwall)
        full=(i==9 and f==0)
        east=(i==11 and f==0)
        if full:
            # Window on an actual 4.6 m deep study, with books, a desk and a cool rear light.
            r.box(0,4.59,-.563,2.592,.125,3.362,wall)
            r.box(0,2.51,1.064,2.459,4.11,.138,trim)
            r.box(0,2.493,-2.184,2.307,4.087,.116,wood)
            for sign in (-1,1):r.box(1.231*sign,2.486,-.584,.082,4.335,3.251,wall)
            r.box(.324,1.279,-1.213,1.568,.681,.066,wood)
            r.box(-.114,1.27,-.911,.538,.091,.329,darkseal)
            r.box(-.114,1.28,-1.096,.158,.074,.186,zinc)
            ledge=random.Random(6198194)
            for shelf in range(7):
                h=-1.552+.341*shelf
                r.box(.81,2.216,h,.432,1.316,.041,wood)
                spine=ledge.uniform(1.596,1.72)
                if shelf in [2,5]:
                    z=h+.021
                    for j in range(4+shelf%2):
                        ht=ledge.uniform(.022,.052)
                        r.box(ledge.uniform(.734,.81),1.781,z+ht*.5,.211,.289,ht,ledge.choice(bindings),ledge.uniform(-.099,.083))
                        z+=ht
                    spine=2.08
                if shelf==3:spine+=.082
                while spine<2.765:
                    hh=ledge.uniform(.137,.309);th=ledge.uniform(.009,.046)
                    width=ledge.uniform(.132,.227)
                    a0=ledge.uniform(.752,.797)
                    m=ledge.choice(bindings)
                    r.box(a0,spine+th*.5,h+.02+hh*.5,width-.004,th-.004,hh-.003,trim)
                    r.box(a0-width*.5,spine+th*.5,h+.019+hh*.5,.006,th-.001,hh,m)
                    for sg in [-1,1]:
                        r.box(a0,spine+th*.5+sg*(th*.5-.0013),h+.02+hh*.5,width,.002,hh,m)
                    if th>.022:
                        for j in range(ledge.randint(3,6)):
                            r.box(a0-width*.5-.0037,spine+th*.5,h+.019+hh*.83-.012*j,.0016,th*.396,.006,trim)
                        r.box(a0-width*.5-.0038,spine+th*.5,h+.048,.00178,th-.002,.017,calico[3])
                    if ledge.random()<.46:
                        r.box(a0-width*.5-.0012,spine+th*.5,h+.037+.615*hh,.003,th*.526,.006,trim)
                    spine+=th+ledge.choice([.0,.002,.0,.0,.007,.029])
            r.box(.308,4.313,.443,1.175,.091,.599,linings[0])
            r.box(.308,4.254,.443,1.107,.038,.531,backwall[1])
            for xx in (-.131,.21,.584):
                r.box(xx,4.22,.444,.035,.042,.531,wood)
            light=bpy.data.lights.new('南窗 • 书桌上方','AREA')
            light.shape='RECTANGLE';light.size=.892;light.size_y=.21
            light.energy=14.6;light.color=(.84,.925,1.)
            ob=add('阅览灯 | 窗内',light,c);ob.location=tf@Vector((-.216,2.294,.818))
        elif east:
            # A second room to the east of the entrance. Leave an open
            # sightline all the way past the desk to a cupboard at 3.5 m.
            oak=stone('北楼 | 文件柜蜡木','905633',.573,19,.42,.003)
            pale=stone('北楼 | 旧天花','cfccc4',.89,6,.19,.001)
            wall2=indirect('东室旧墙','ada393',.031)
            r.box(0,4.136,-.406,2.421,.091,2.985,wall2)
            r.box(0,2.178,1.056,2.427,3.962,.091,pale)
            r.box(0,2.172,-1.823,2.484,3.951,.057,oak)
            for sign in (-1,1):r.box(1.185*sign,2.144,-.41,.072,4.08,2.974,wall2)
            # Tall cabinet, sliding doors, shadow gaps and hanging key.
            r.box(-.651,3.708,-.701,.912,.486,2.146,oak)
            r.box(-.655,3.449,-.503,.863,.056,1.236,wood)
            for dx in (-.843,-.438):
                r.box(dx,3.415,-.457,.361,.027,1.058,backwall[3])
                for h0 in (-.686,-.31):r.box(dx,3.391,h0,.356,.029,.018,oak)
                r.rod((dx-.136,3.379,-.615),(dx-.136,3.368,-.471),.011,brass,6)
            # A fluorescent fitting, framed print, and three bundles of paper.
            r.box(.638,4.074,.047,.617,.051,.662,wood)
            r.box(.638,4.04,.047,.573,.022,.613,calico[0])
            r.box(.633,4.026,.107,.384,.017,.342,backwall[1])
            r.box(.081,2.12,.843,1.085,.246,.081,pale)
            r.box(.081,2.12,.791,.998,.187,.034,calico[4])
            for sign in (-1,1):
                r.rod((.081+sign*.392,2.12,.886),(.081+sign*.392,2.12,1.044),.007,brass,5)
            r.box(.149,1.038,-.955,1.671,.808,.061,oak)
            for side0 in (-1,1):
                for k in (-1,1):
                    r.box(.149+side0*.717,1.037+.311*k,-1.388,.058,.061,.851,oak)
            files=random.Random(19251004)
            cursor=.113
            for row in range(9):
                ht=files.uniform(.122,.291);th=files.uniform(.013,.037)
                y1=files.uniform(.982,1.043)
                r.box(cursor,y1,-.924+ht*.5,th-.002,.164,ht-.004,webbing)
                hue=files.choice(bindings)
                r.box(cursor,y1-.083,-.924+ht*.5,th,.007,ht,hue)
                for sg in (-1,1):
                    r.box(cursor+sg*(th-.0012)*.5,y1,-.924+ht*.5,.0012,.173,ht,hue)
                if row%3:
                    r.box(cursor,y1-.087,-.88,th,.002,.018,pale)
                    for m in range(5):
                        r.box(cursor,y1-.087,-.941+ht-m*.012,th*.44,.002,.007,pale)
                cursor+=th+.002
            for k in range(3):
                r.box(.589,1.027,-.913+.022*k,.292,.22,.022,files.choice((calico[0],oak,calico[3])),files.uniform(-.11,.11))
            # Articulated green enamel lamp with a rolled rim, stepped base,
            # pivot handle, double spring arm, power lead and toggle switch.
            china=stone('北楼 | 搪瓷绿台灯','18504a',.179,79,.36,.00047)
            chrome=flat('北楼 | 灯罩金属包边','ae9576',.206,.71)
            for z1,z2,s1,s2,mat in [(-.928,-.911,.134,.134,darkseal),
                (-.911,-.898,.132,.132,china),(-.898,-.872,.132,.09,china),
                (-.872,-.865,.091,.08,chrome),(-.865,-.818,.038,.037,china)]:
                r.rod((-.303,1.157,z1),(-.303,1.157,z2),s1,mat,28,s2)
            for j in range(13):
                p=lambda idx:(-.303-idx*.051,1.184+.024*sin(idx*.54),-.92)
                r.rod(p(j),p(j+1),.003,darkseal,6)
            r.rod((-.357,1.128,-.878),(-.371,1.109,-.849),.009,darkseal,7)
            for k in (0,1):
                dx=.021*k
                r.rod((-.303+dx,1.157,-.853),(-.415+dx,1.157,-.532),.008,chrome,9)
                r.rod((-.415+dx,1.157,-.532),(-.159+dx,1.069,-.371),.009,china,9)
            r.rod((-.408,1.182,-.532),(-.408,1.124,-.532),.027,china,12)
            r.rod((-.408,1.124,-.532),(-.408,1.108,-.532),.013,chrome,8)
            r.rod((-.406,1.15,-.582),(-.307,1.131,-.469),.007,darkseal,6)
            origin=Vector((-.158,1.069,-.367))
            normal=Vector((.319,-.286,-.903)).normalized()
            for q,t,s1,s2,mat in [(-.026,.034,.026,.044,chrome),(.034,.074,.046,.051,china),
                    (.074,.105,.05,.079,china),(.105,.144,.079,.114,china),
                    (.144,.193,.114,.143,china),(.193,.205,.147,.147,chrome),
                    (.205,.211,.141,.141,pale),(.211,.226,.059,.032,calico[4])]:
                r.rod(origin+normal*q,origin+normal*t,s1,mat,27,s2)
            light=bpy.data.lights.new('东室 | 天花灯','AREA')
            light.shape='RECTANGLE';light.size=1.006;light.size_y=.194
            light.energy=6.04;light.color=(1.,.863,.693)
            ob=add('东室 • 顶灯',light,c);ob.location=tf@Vector((.081,2.12,.753))
            light=bpy.data.lights.new('东室 | 西墙反光','AREA')
            light.shape='RECTANGLE';light.size=.637;light.size_y=1.121
            light.energy=2.91;light.color=(.82,.97,1.)
            ob=add('东室 • 窗光',light,c);ob.location=tf@Vector((-1.032,1.375,.266))
            ob.rotation_euler=Vector((1.,.5,-.442)).to_track_quat('-Z','Y').to_euler()
            ob.visible_glossy=ob.visible_transmission=False
        else:
            r.box(0,.453,0,w+.096,.052,2.181,wall)
        r.box(0,.218,.937,w,.448,.147,wall)
        if full:
            r.box(-.477,.164,.801,w*.431,.012,.241,calico[1])
            r.rod((-.162,.131,.786),(-.139,.131,-.509),.0034,calico[4],5)
        r.box(0,.174,-1.019,w+.022,.521,.084,wood)
        if vint.random()<.56 and not full:
            x0=u(-.34,.34)*w
            vert=vint.choice(archive);horiz=vint.choice(archive)
            if not east:
                r.box(x0,.401,-.115,.046,.041,1.801,vert)
                r.box(x0,.398,.346,w*.172,.056,.048,horiz)
        # Preserve the other elevations' random sequence while varying cloth folds locally.
        has_cloth=osc.random()<.78
        if has_cloth:
            osc.choice(drapes)
            cloth=vint.choice(calico)
            for s in (-1,1):
                width=w*osc.uniform(.036,.41)
                drop=osc.uniform(1.29,2.077)
                width=max(.108,width*(.22 if full else 1.))
                top=u(.74,.998)
                drop=min(1.901,drop+u(-.161,.173))
                draw=u(-.105,.243)
                count=max(12,round(width*37.))
                pts=[];faces=[]
                for k in range(count+1):
                    t=k/count
                    theta=t*width*39.27+f*.76+i*.37
                    fold=.039*cos(theta)+.006*sin(theta*2.43)
                    for j in range(4):
                        q=j/3.
                        x=s*(w*.509-width*t+t*draw*sin(pi*q)*.49)
                        y=u(-.004,.004)+.169+fold*(.64+q*.472)+.036*t*q
                        zz=top-drop*q+.026*t*q+.018*sin(t*pi*2.41)*q
                        pts.append((x,y,zz))
                        if k and j:
                            h=k*4+j
                            face=(h-5,h-1,h,h-4)
                            faces.append(face if s>0 else face[::-1])
                if not east:r.mesh(pts,faces,cloth,True)
                for kk in (1,count//2,count-1):
                    px,py,pz=pts[kk*4]
                    if not east:r.rod((px,py,pz-.018),(px,.145,1.012),.007,cloth,4)
            r.rod((-w*.502,.145,1.002),(w*.502,.145,1.002),.018,zinc,8)
        if not has_cloth or (f!=2 and i%5==0):
            drop=u(.39,1.42) if not has_cloth else u(.23,.61)
            drmat=vint.choice(calico)
            if not east:
                r.box(0,.306,.985-drop*.5,w*.993,.024,drop,drmat)
                r.box(0,.286,.985-drop,w,.029,.037,zinc)
        # Two actual sets of slats, one partially raised. Both sets are in the
        # gap behind the moving sash, ahead of the curtains. Each has a blind
        # cord and a tilted, slightly sprung lower rail.
        details=random.Random(25481+i*317+f)
        dv=details.uniform
        blinds={(8,1):(.857,.063,.984,0),(11,0):(1.429,.058,.668,1),(6,1):(.463,.046,.51,2),(14,2):(1.08,.05,.93,0)}
        if (i,f)==(11,0):
            # Individual venetian blinds on three operable lights, with separate
            # beads and ladders. The short one catches more of the morning sky.
            for u0,(centre,dn,angle,finish) in enumerate([(-step,19,.882,1),(0,6,.506,1),(step,12,1.074,2)]):
                span=step*.447
                r.box(centre,-.103,.939,2*span,.076,.047,paint)
                incline=(-.021,.004,.009)[u0]
                for k in range(dn):
                    z=.891-k*.0567;phi=angle+dv(-.039,.041)
                    prof=[(-.043,-.008),(-.037,-.003),(.008,.003),(.043,.001)]
                    r.mesh([(centre+sg*span,-.089+y*cos(phi)-h*sin(phi),z+y*sin(phi)+h*cos(phi)+sg*incline*(k+1)/dn)
                        for sg in (-1,1) for y,h in prof],
                        [(q,q+4,q+5,q+1) for q in range(3)],slat[finish],True)
                for sg in (-1,1):
                    dx=centre+sg*span*.68
                    r.rod((dx,-.136,.9),(dx,-.136,z+incline*sg),.0047,webbing,5)
                r.rod((centre-span,-.092,z-.03-incline),(centre+span,-.092,z-.03+incline),.017,paint,6)
                r.rod((centre+span-.019,-.112,.948),(centre+span-.044,-.113,-.724),.0032,webbing,5)
                r.rod((centre+span-.044,-.113,-.724),(centre+span-.044,-.113,-.759),.009,wood,5)
        elif (i,f) in blinds:
            drop,gap,tilt,finish=blinds[i,f]
            num=int(drop/gap)
            r.box(0,-.093,.937,w-.036,.076,.068,paint)
            slant=dv(-.026,.021)
            for k in range(num+1):
                z=.889-k*gap
                a0=tilt+dv(-.044,.041)
                # The profile is curved across the blade, with a folded front lip.
                profile=[(-.046,-.016),(-.046,-.01),(-.036,-.002),(.014,.003),(.043,.002)]
                pts=[((w*.5-.032)*sign,-.091+y*cos(a0)-h*sin(a0),
                        z+y*sin(a0)+h*cos(a0)+slant*sign*(k+1)/(num+1))
                        for sign in (-1,1) for y,h in profile]
                r.mesh(pts,[(kk,kk+5,kk+6,kk+1) for kk in range(4)],slat[finish],True)
            for sg in (-1,1):
                dx=sg*w*.354
                r.rod((dx,-.134,.916),(dx,-.134,z-.015+sg*slant),.006,webbing,6)
            r.rod((w*.5-.069,-.119,.909),(w*.5-.101,-.104,-.749),.0037,webbing,6)
            r.rod((w*.5-.101,-.104,-.749),(w*.5-.087,-.111,-.796),.012,wood,6)
            r.rod((-w*.5+.036,-.091,z-.02-slant),(w*.5-.036,-.091,z-.02+slant),.023,paint,6)
        # Lintel returns, weathered drip moulding and chips at the most exposed edge.
        for s in (-1,1):
            a.box(s*(w/2+.077),-.117,0,.164,.221,2.42,corn)
            a.box(0,-.118,s*1.132,w,.214,.149,corn)
            a.box(s*(w*.5-.022),-.178,0,.046,.143,2.135,paint)
            a.box(0,-.179,s*1.028,w,.147,.063,paint)
            a.box(s*step*.5,-.184,0,.064,.161,2.063,paint)
        a.box(0,-.203,.467,w,.131,.071,paint)
        # Break the cast stone nose into uneven cross sections, using the same
        # mesh for the walking and distant viewpoints. Runoff is concentrated
        # below joints and at the two ends.
        nosing=details.choice((chalky,corn,corn,cast))
        pts=[];faces=[];cnt=71
        eroded=[(dv(-.563,.563)*w,dv(.018,.118),dv(.003,.018)) for _ in range(details.choice([0,1,1,2,2,3,4]))]
        for dx in range(cnt+1):
            x=(dx/cnt-.5)*(w+.49)
            abrasion=max([.0]+[max(.0,1.-abs(x-x0)/radius)*amp for x0,radius,amp in eroded])
            wear=abrasion+dv(.002,.0061)+.0065*(.5+.5*sin(12*x+f*7+i*3.81))
            pts.extend((x,y,z) for y,z in [(.002,-1.07),(-.354,-1.076),
                (-.39+wear,-1.083-.6*wear),(-.393+dv(-.0015,.0015),-1.196+wear),
                (-.377+wear,-1.219),(.002,-1.219)])
            if dx:
                j=dx*6
                for q in range(6):
                    qq=(q+1)%6
                    faces.append((j+q,j-6+q,j-6+qq,j+qq))
        faces.extend([(5,4,3,2,1,0),tuple(range(j,j+6))])
        a.mesh(pts,faces,nosing)
        for x0,radius,amp in eroded:
            for _ in range(details.randint(0,6)):
                x=x0+dv(-.51,.51)*radius
                z=dv(-1.156,-1.103);ww=dv(.002,.016)
                b.poly([(x,-.3951,z),(x+ww,-.3956,z+.28*ww),
                        (x+.437*ww,-.3957,z+ww*dv(.29,1.23))],details.choice((cast,chips,putty)))
        for sign in (-1,1):
            sx=sign*dv(.33,.558)*w
            for j in range(details.choice([0,0,0,1,3,5,9])):
                x=sx+dv(-.039,.046);l=dv(.009,.043)
                b.poly([(x,-.3964,-1.111),(x+dv(.001,.026),-.3963,-1.112),
                        (x+.003,-.396,-1.111-l)],details.choice((cast,chalky,putty)))
        # Three distinct returns for the nosing, including exposed corners.
        b.box(0,-.37,-1.208,w+.36,.044,.023,putty)
        for sg in (-1,1):
            for j in range(details.randint(4,18)):
                px=sg*(w*.5+.241-dv(.007,.138));pz=dv(-1.192,-1.127);height=dv(.002,.018)
                b.poly([(px+height*cos(u0)*dv(.61,1.32),-.39506-.00014*j,pz+height*sin(u0))
                        for u0 in (.0,.83,2.24,3.78,4.66,5.26)],details.choice([putty,chalky,nosing,cast]))
        b.box(0,-.267,-1.057,w+.029,.151,.019,zinc)
        for s in (-1,1):
            for j in range(vint.randint(3,8)):
                b.box(s*(w*.5+u(.016,.143)),-.229,u(-1.039,1.012),
                      u(.004,.021),.003,u(.014,.074),vint.choice((chalk,putty,coping)))
        # Old putty pulls away at a few bottom corners. Vary location,
        # area and angle between casements, particularly under the transoms.
        for j in range(details.randint(3,14)):
            end=details.choice((-1,1))
            x1=end*(w*.5-.025);z1=dv(-1.026,-.674)
            rr=dv(.003,.013)
            a.poly([(x1+rr*cos(q)*dv(.45,1.15),-.2518-.0001*j,
                     z1+rr*sin(q)*dv(.75,1.9)) for q in (0,.85,2.1,3.2,4.7,5.5)],
                   details.choice((chips,putty,chalky)))
        # Each bay has three upper lights and three separate lower casements.
        regs=[]
        for s in (-1,0,1):
            yaw=osc.uniform(-.014,.014)
            osc.choice(panes);osc.choice(panes)
            regs.append(yaw)
            if osc.random()<.33:
                # Advance the established joinery streams separately so a
                # change to botanical dressing never moves the windows.
                u(-.054,.054);vint.choice((patina,tread,wood))
                for k in range(5):
                    osc.uniform(-.13,.13);osc.uniform(-.816,-.59)
                    osc.choice([iron,shadow])
                    u(-.056,.053);u(.038,.182)
                    vint.choice(foliage);vint.choice(foliage)
            elif s and vint.random()<.441 and f<2:
                left=step*s-.184
                for j in range(vint.randint(2,5)):
                    h=u(.182,.347)
                    r.box(left+j*.071,.032,-.974+h*.5,.066,.147,h,vint.choice(archive))
                    r.box(left+j*.071,-.043,-.965+h*.67,.06,.005,.016,trim)
        indoor_rack(i,f,step)
        side=0
        if i%3!=0 and osc.random()<.5:
            s=osc.choice([-1,1])
            if osc.random()<.42:
                side=s;angle=osc.uniform(.239,.553)
            else:
                low=osc.uniform(-.97,.17)
                osc.choice(drapes)
                r.box(s*step,.274,(low+.426)*.5,step-.039,.021,.426-low,vint.choice(calico))
        if not side and f<2 and (i+f)%4==3:
            side=vint.choice((-1,1));angle=u(.109,.267)
        vent=vint.choice((-1,0,1)) if vint.random()<(.21 if f<2 else .122) else 5
        if full:side=1;angle=.332;vent=-1
        if (i,f)==(11,1):side=-1;angle=.704
        if (i,f)==(10,1):side=1;angle=.41
        if (i,f)==(8,0):side=-1;angle=.352
        if (i,f) in blinds:side=0
        if east:side=1;angle=.734;vent=0
        for s,yaw in zip((-1,0,1),regs):
            xx=step*s
            for top,lo,hi in ((False,-.991,.431),(True,.507,.992)):
                z=(lo+hi)*.5
                size=step-.054
                height=hi-lo
                open_leaf=(not top and side!=0 and side==s)
                if open_leaf:
                    pivot=xx+s*size*.5
                    b.tf=tf@Matrix.Translation((pivot,-.254,0))@Matrix.Rotation(angle*s,4,'Z')@Matrix.Translation((-pivot,0,0))
                elif top and vent==s:
                    b.tf=tf@Matrix.Translation((0,-.24,hi))@Matrix.Rotation(-u(.065,.242) if (i+3*f)%3 else -u(.446,.636),4,'X')@Matrix.Translation((0,0,-hi))
                else:b.tf=tf@Matrix.Translation((0,-.193,0))
                pitch=u(-.017,.018) if top else u(-.013,.015)
                tone=vint.choice(dayglass)
                if (i,f) in blinds:tone=dayglass[details.choice((1,2,3,3))]
                if (i,f)==(11,0):
                    tone=dayglass[4 if not top else 3]
                    pitch=.014*cos(s+.8) if top else .011*sin(s+1.96)
                if ((i,f) in [(10,1),(12,0)] or full) and s!=side:tone=dayglass[4]
                if east and open_leaf:tone=dayglass[4]
                if full and open_leaf:
                    # Pick up the sunlit crowns across the court. Weathering
                    # around the glazing putty is independent of the moving leaf.
                    tone=dayglass[4]
                    pitch=.0172
                    for e in (-1,1):
                        for end in (lo+.049,hi-.049):
                            b.box(xx+e*(size*.5-.018),-.038,end,.029,.0048,.094,zinc)
                            b.box(xx+e*(size*.5-.061),-.038,end+(.031 if end>0 else -.031),.094,.005,.026,zinc)
                            for dz in (-.018,.018):
                                x1=xx+e*(size*.5-.018)
                                b.rod((x1,-.041,end+dz),(x1,-.045,end+dz),.006,brass,7)
                    b.box(xx,-.036,lo+.016,size-.02,.024,.027,putty)
                    for j in range(59):
                        x1=details.uniform(-.454,.452)*size+xx
                        v1=details.uniform(.006,.031)
                        y1=-.023+details.uniform(-.00091,.00091)
                        b.poly([(x1,y1,lo+.021),(x1+.015,y1,lo+.022),(x1+.003,y1,lo+.023+v1)],chalky)
                    # Face and return of the drip cap catch a separate highlight.
                    b.rod((xx-.499*size,-.058,lo+.006),(xx+.499*size,-.058,lo+.006),.009,zinc,7)
                b.poly([(xx+k*size*.5,yaw*k*.471+pitch*v*height*.5,z+v*height*.5)
                        for k,v in ((-1,-1),(1,-1),(1,1),(-1,1))],tone)
                for k in (-1,1):
                    b.box(xx+k*(size-.026)*.5,-.012,z,.027,.049,height,paint)
                    b.box(xx,-.013,z+k*(height-.027)*.5,size-.051,.049,.028,paint)
                    b.box(xx+k*(size*.5-.031),-.027,z,.009,.009,height-.049,putty)
                if not top and s:
                    x1=xx-s*(size*.5-.036)
                    b.box(x1,-.047,-.424,.022,.024,.123,brass)
                    b.rod((x1,-.049,-.399),(x1-.071*s,-.082,-.427),.013,zinc,6)
                if open_leaf:
                    for zz in (-.786,.257):
                        b.rod((pivot,-.052,zz),(pivot,-.052,zz+.093),.018,brass,8)
        b.tf=tf
    def condenser(tf):
        a=condensers;a.tf=tf
        a.box(0,-.284,0,.764,.436,.568,abscoat)
        a.box(.274,-.504,0,.005,.012,.534,edge)
        a.box(.261,-.514,.163,.147,.016,.054,iron)
        a.box(.267,-.514,-.154,.113,.014,.077,trim)
        a.box(.265,-.521,-.149,.077,.005,.009,zinc)
        a.box(.265,-.521,-.171,.055,.005,.006,zinc)
        for z in (-.226,.226):
            for x in (-.339,.335):a.rod((x,-.498,z),(x,-.516,z),.011,zinc,8)
        x=-.087
        a.rod((x,-.496,0),(x,-.509,0),.231,coil,36)
        a.rod((x,-.511,0),(x,-.526,0),.046,edge,16)
        for j in range(3):
            t=j*tau/3
            a.poly([(x+rho*cos(t+u),-.519,rho*sin(t+u))
                    for rho,u in ((.042,.21),(.183,-.18),(.212,-.016),
                    (.214,.36),(.162,.57),(.067,.672),(.041,.484))],edge)
        # Concentric wire grille in the actual X-Z plane, over the recessed impeller.
        for j in range(15):
            r=.051+j*.0132
            thick=.0051 if j in (0,14) else .00235
            count=56
            a.mesh([(x+d*cos(i*tau/count),-.536,d*sin(i*tau/count))
                    for i in range(count) for d in (r-thick,r+thick)],
                   [(2*i,2*i+1,2*((i+1)%count)+1,2*((i+1)%count)) for i in range(count)],abscoat)
        for j in range(12):
            a.rod((x,-.541,0),(x+.238*cos(j*pi/6),-.541,.238*sin(j*pi/6)),.004,abscoat,5)
        a.rod((x,-.538,0),(x,-.556,0),.043,abscoat,24)
        a.rod((x,-.556,0),(x,-.557,0),.031,edge,24)
        for j in range(5):
            a.box(.264,-.517,.088-j*.011,.124-(j%3)*.028,.001,.0034,zinc)
        for j in range(13):
            a.box(.221+j*.006,-.515,-.155,.0017,.001,.021,edge)
        for j in range(12):
            a.box(-.385,-.445+.029*j,.012,.014,.016,.351,coil)
        for q in (-1,1):
            xx=.257*q
            a.box(xx,-.257,-.323,.076,.484,.061,zinc)
            a.box(xx,-.076,-.519,.071,.06,.511,edge)
            a.rod((xx,-.448,-.35),(xx,-.084,-.723),.023,zinc,6)
            for zz in (-.402,-.706):
                a.rod((xx,-.112,zz),(xx,-.13,zz),.016,screw,6)
        # The insulated pair returns to a wall sleeve beside the unit.
        path1=[(.36,-.211,-.074),(.435,-.222,-.087),(.49,-.204,-.049),
               (.512,-.19,.075),(.509,-.177,.372),(.475,-.147,.429),(.437,-.039,.435)]
        for j in range(2):
            q=[(x+j*.049,y+j*.012,z-j*.026) for x,y,z in path1]
            for v,w in zip(q,q[1:]):a.rod(v,w,.032 if j==0 else .016,wrap if j==0 else zinc,8)
        a.rod((.437,-.095,.424),(.437,-.033,.424),.077,edge,10)
        for zz in (.09,.269):a.box(.533,-.197,zz,.104,.049,.021,zinc)
        for j in range(3):
            a.rod((.526,-.182,.115+j*.039),(.526,-.182,.12+j*.039),.047,wrap,7)
    for n,v,(x,y,a,w,d) in zip(('北','东','南','西'),range(4),[(0,39,0,76,19),(46,0,-pi/2,49,19),(0,-39,pi,76,19),(-46,0,pi/2,49,19)]):
        g=Geo(n+'楼 | 天窗、烟道与雨槽',c)
        root=Matrix.Translation((x,y,0))@Matrix.Rotation(a,4,'Z')
        g.tf=root
        # The four elevations can be photographed from inside and outside the court.
        if n=='北':
            g.box(0,3.49,5.97,w-1,d-7.98,12.17,plaster)
            g.box(0,-5.51,8.139,w-1,6.98,7.834,plaster)
            # The first bay west of the door is a real side room. Its inner
            # face is flush with the plaster return of the stair hall.
            for si,inside in [(-1,5.04),(1,5.04)]:
                g.box(si*(w*.5-.5+inside)*.5,-5.51,2.038,w*.5-.5-inside,6.98,4.337,plaster)
            # The continuous foundation and string course stop either side
            # of the doorway and resume behind the vestibule.
            for zz,ww,dd,hh,mat in ((.54,w+.22,d+.22,1.13,plinth),(1.149,w+.34,d+.34,.24,corn)):
                for si in (-1,1):
                    g.box(si*(ww*.5+2.18)*.5,0,zz,ww*.5-2.18,dd,hh,mat)
                g.box(0,3.52,zz,4.36,dd-7.04,hh,mat)
        else:
            g.box(0,0,5.97,w-1,d-1,12.17,plaster)
            g.box(0,0,.54,w+.22,d+.22,1.13,plinth)
            g.box(0,0,1.149,w+.34,d+.34,.24,corn)
        g.box(0,0,11.72,w+.5,d+.5,.46,corn)
        roof_tiles(g,w,d,12.09,gray,slate,corn,.217,4.86,True)
        for j in range(6 if w>50 else 4):
            xx=10.5*(j-(2.5 if w>50 else 1.5))
            for sign in [-1,1]:
                yy=sign*6.9
                g.box(xx,yy,13.42,2.27,2.46,1.24,plaster)
                panel(g,xx,yy-1.239,13.54,1.4,.74,edge)
                panel(g,xx,yy+1.239,13.54,1.4,.74,edge)
                for s in [-1,1]:
                    g.box(xx,yy+1.26*s,13.512,1.712,.085,.824,corn)
                    g.box(xx,yy+1.316*s,13.52,1.54,.058,.709,shadow)
                    g.box(xx,yy+1.35*s,13.103,1.92,.223,.078,edge)
                    for k in range(9):g.box(xx,yy+(1.37+k*.0019)*s,13.191+k*.078,1.526,.078,.034,iron)
                    g.box(xx,yy+1.426*s,13.508,.045,.142,.83,trim)
                    p=[(xx,yy-1.5,14.98),(xx+1.51*s,yy-1.5,13.97),(xx+1.51*s,yy+1.7,13.97),(xx,yy+1.7,14.98)]
                    g.poly(p if s==1 else p[::-1],gray)
                    g.poly([(xx,yy+s*1.23,14.94),(xx+1.21,yy+s*1.23,14.),(xx-1.21,yy+s*1.23,14.)],plaster)
                    for k in (-1,1):g.rod((xx,yy+1.46*k,14.98),(xx+1.46*s,yy+1.46*k,14.),.074,gray,6)
            if j%2==1:
                g.box(xx-2.,2,16.3,1.01,.71,2.91,plaster)
                g.box(xx-2.,2,17.81,1.18,.86,.24,gray)
        for s in (-1,1):
            g.rod((-w*.5,s*(d*.5+.485),12.16),(w*.5,s*(d*.5+.485),12.16),.112,iron,9)
        g.get()
        g=Geo(n+'楼 | 窗套与院门',c)
        for j,(length,depth) in enumerate(((w,d),(d,w),(w,d),(d,w))):
            g.tf=root@Matrix.Rotation(j*.5*pi,4,'Z')
            y0=-depth*.5
            bays=round(length/3.46)
            if bays%2==0:bays-=1
            step=(length-1.44)/bays
            if n=='北' and j==0:
                # Full-depth piers, spandrels and reveals, with a solid door surround.
                z0=1.225
                for level in range(3):
                    zz=3.08+level*3.52
                    if level==0:
                        for half in (-1,1):
                            g.box(half*(length*.5+1.587)*.5,y0+.18,(z0+zz-1.066)*.5,length*.5-1.587,.45,zz-1.066-z0,plaster)
                    else:
                        g.box(0,y0+.18,(z0+zz-1.066)*.5,length,.45,zz-1.066-z0,plaster)
                    left=-length*.5
                    for slot in range(bays):
                        if level==0 and slot==bays//2:
                            g.box((left-1.587)*.5,y0+.18,zz,-1.587-left,.45,2.132,plaster)
                            left=1.587
                            continue
                        center=step*(slot-(bays-1)*.5)
                        end=center-step*.2675
                        g.box((left+end)*.5,y0+.18,zz,end-left,.45,2.132,plaster)
                        left=center+step*.2675
                    g.box((left+length*.5)*.5,y0+.18,zz,length*.5-left,.45,2.132,plaster)
                    z0=zz+1.066
                g.box(0,y0+.18,(z0+11.635)*.5,length,.45,11.635-z0,plaster)
            else:g.box(0,y0+.18,6.43,length,.45,10.41,plaster)
            for line in (4.87,8.42):
                g.box(0,y0-.034,line,length+.08,.25,.11,corn)
            for side in (-1,1):
                g.box(side*(length*.5-.53),y0-.081,6.43,1.07,.267,10.4,corn)
                for h in range(27):g.box(side*(length*.5-.53),y0-.228,1.46+h*.383,1.02,.085,.332,plaster)
            for i in range(bays):
                xx=step*(i-(bays-1)*.5)
                if i%6==1:
                    px=xx-step*.48
                    g.rod((px,y0-.24,.4),(px,y0-.24,11.63),.081,iron,9)
                    g.rod((px,y0-.24,.43),(px,y0-.412,.26),.081,iron,9)
                    for z in (1.7,4.4,7.7,11.4):g.rod((px,y0-.24,z),(px,y0-.24,z+.07),.097,edge,8)
                for f in range(3):
                    z=3.08+f*3.52
                    if i==bays//2 and j%2==0 and f==0:
                        if n=='北' and j==0:
                            portal(g.tf@Matrix.Translation((xx,y0,0)))
                            continue
                        g.box(xx,y0-.21,2.43,4.51,.61,4.6,corn)
                        g.box(xx,y0-.582,2.26,2.95,.23,3.43,wood)
                        for s in (-1,1):
                            g.box(xx+s*.698,y0-.709,2.94,1.189,.065,1.64,glaze)
                            g.box(xx+s*.698,y0-.75,3.04,.056,.054,1.58,wood)
                            g.box(xx+s*.698,y0-.75,2.95,1.164,.054,.062,wood)
                            g.box(xx+s*1.872,y0-.47,2.25,.46,.65,4.02,corn)
                            g.box(xx+s*1.872,y0-.483,.74,.65,.67,.73,plinth)
                        g.box(xx,y0-.85,4.54,5.17,2.1,.23,plinth)
                        g.box(xx,y0-1.14,.41,4.41,1.47,.84,corn)
                        for q in range(5):g.box(xx,y0-3.6+q*.384,.081*(q+1),4.54,.398,.162*(q+1),base)
                        continue
                    ww=step*.535
                    if n=='北' and j==0:
                        R.choice(glass[:8])
                        north_sash(g.tf@Matrix.Translation((xx,y0,z)),i,f,ww)
                        R.random()
                        if R.random()<.13:
                            if abs(xx)<16.:condenser(g.tf@Matrix.Translation((xx+.41*step,y0,z-.67)))
                            else:
                                g.box(xx+.41*step,y0-.248,z-.67,.743,.48,.553,ac)
                                panel(g,xx+.41*step-.05,y0-.497,z-.67,.46,.413,edge)
                        continue
                    # Individual timber reveals. The back wall sits inside the window, then curtain, glazing and sash.
                    for sign in (-1,1):
                        g.box(xx+sign*(ww/2+.077),y0-.117,z,.164,.221,2.42,corn)
                        g.box(xx,y0-.118,z+sign*1.132,ww,.214,.149,corn)
                    g.box(xx,y0-.058,z,ww,.013,2.12,R.choice(glass[:8]))
                    g.box(xx,y0-.081,z+.956,ww,.044,.079,iron)
                    if osc.random()<.78:
                        dr=osc.choice(drapes)
                        for side in (-1,1):
                            strip=ww*osc.uniform(.036,.41)
                            height=osc.uniform(1.29,2.077)
                            for a1 in range(9):
                                g.box(xx+side*(ww*.49-strip*(a1+.5)/9),y0-.138-.019*cos(a1*3.1),z+1.032-height*.5,strip*.12,.022,height,dr,.14*cos(a1*pi))
                    for si in (-1,0,1):
                        xc=xx+si*ww*.3333;rot=osc.uniform(-.014,.014)
                        for bottom,top in [(-1.052,.46),(.48,1.047)]:
                            g.poly([(xc+u,y0-.195+rot*u,z+v) for u,v in [(-ww/6,bottom),(ww/6,bottom),(ww/6,top),(-ww/6,top)]],osc.choice(panes))
                        if osc.random()<.33:
                            g.box(xc,y0-.144,z-.965,.218,.072,.168,wood)
                            for k in range(5):g.rod((xc,y0-.142,z-.887),(xc+osc.uniform(-.13,.13),y0-.15,z+osc.uniform(-.816,-.59)),.021,osc.choice([iron,shadow]),6,.005)

                    g.box(xx,y0-.196,z-1.147,ww+.49,.394,.152,corn)
                    for s in (-1,1):g.box(xx+s*ww*.169,y0-.233,z,.053,.065,2.113,trim)
                    g.box(xx,y0-.235,z+.47,ww,.063,.052,trim)
                    if i%3!=0 and osc.random()<.5:
                        side=osc.choice([-1,1])
                        xs=xx+.331*ww*side
                        def piece(z1,z2,yy,ma,extra=0):
                            g.box(xs+extra,y0+yy,z+(z1+z2)*.5,ww*.294,.011,z2-z1,ma)
                        if osc.random()<.42:
                            piece(-1.03,.422,-.234,shadow)
                            ang=osc.uniform(-.65,-.315)*side
                            q=ww*.303;xx1=xs+side*(q*.5)*(1.-cos(ang));yy1=y0-.255+side*q*.5*sin(ang)
                            g.box(xx1,yy1,z-.305,q,.032,1.44,cool,ang)
                            for ss in (-1,1):
                                g.box(xx1+ss*q*.5*cos(ang),yy1+ss*q*.5*sin(ang),z-.305,.041,.054,1.48,trim,ang)
                                g.box(xx1,yy1,z-.305+ss*.72,q,.046,.05,trim,ang)
                        else:
                            piece(osc.uniform(-.97,.17),.429,-.154,osc.choice(drapes))
                    R.random()
                    if R.random()<.13:
                        g.box(xx+.41*step,y0-.248,z-.67,.743,.48,.553,ac)
                        panel(g,xx+.41*step-.05,y0-.497,z-.67,.46,.413,edge)
        g.get(.006,2)
    condensers.get()
    joinery.get(.0054,3)
    lights.get(.00177,3)
    rooms.get()
    # Chinese enamel door plate, notice-frame, individual steps with a worn nosing.
    plaque=stone('四合院 | 蓝搪瓷','233953',.271,126,.286,.0004)
    enamelbsdf=plaque.node_tree.nodes['Principled BSDF']
    enamelbsdf.inputs['Coat Weight'].default_value=.559
    enamelbsdf.inputs['Coat Roughness'].default_value=.212
    enamelbsdf.inputs['Metallic'].default_value=.19
    paper=flat('布告栏 | 宣纸','d3c7af',.68)
    leaves=[paper]+[stone('老院 | 布告纸'+str(i),co,.823,54,.19,.00023) for i,co in
                    enumerate(('e5decb','d2d7cb','ceb590','d6d0c0','c4ced0'))]
    ink=flat('老院 | 油墨','4a4940',.798)
    cinnabar=flat('老院 | 印泥','94402d',.695)
    blueink=flat('老院 | 蓝墨','405668',.671)
    cork=stone('老院 | 告示背板','714132',.772,34,.49,.001)
    tape=stone('老院 | 牛皮纸胶','b4a476',.735,57,.245,.0006)
    display=_lowe('公告柜玻璃','c7d0c7',.083,.32,.49)
    g=Geo('旧院 | 门牌和布告栏',c)
    # The sill front ends at z=1.857. Anchor all four corners into the
    # masonry spandrel between the drip course and the sill, clear of the sash.
    cx=-3.546;cz=1.563
    rim=stone('搪瓷 | 靛青封边','29354a',.345,34,.74,.00047)
    g.box(cx,29.433,cz,1.146,.062,.367,rim)
    g.box(cx,29.402,cz,1.117,.019,.349,plaque)
    for s in (-1,1):
        g.box(cx,29.392,cz+s*.144,1.073,.006,.009,trim)
        g.box(cx+s*.536,29.392,cz,.009,.006,.296,trim)
    label(c,'四合院',(cx,29.387,cz+.001),.755,.203,.0043,trim,font='simhei.ttf')
    for sx in (-1,1):
        for sz in (-1,1):
            x=cx+sx*.502;z=cz+sz*.113
            g.rod((x,29.415,z),(x,29.517,z),.018,zinc,12)
            g.rod((x,29.384,z),(x,29.403,z),.0125,zinc,12)
            g.rod((x,29.38,z),(x,29.387,z),.0084,screw,7)
            g.box(x,29.379,z,.011,.0023,.002,shadow)
    # A worn register and two well-used ceramic pots recessed within the reveal.
    greenware=stone('窗台 | 旧陶盆','99583e',.689,16,.6,.0008)
    offwhite=stone('窗台 | 白釉','e8e1d2',.264,36,.29,.00028)
    shade=stone('窗台 | 腐殖土','3f3728',.809,120,.59,.0019)
    leaves2=[flat('窗台 | 绿萝 '+col,col,.469) for col in ('4c6c30','6d8b3f','9fbc5d','445f33')]
    rngpot=random.Random(8976)
    for i,(px,py,z) in enumerate(((-4.12,29.546,2.127),)):
        sz=.159 if i==0 else .112
        mat=greenware if i==0 else offwhite
        g.rod((px,py,z-.024),(px,py,z+sz),sz*.49,mat,22,sz*.712)
        g.rod((px,py,z+.87*sz),(px,py,z+sz*1.041),sz*.78,mat,22)
        g.rod((px,py,z+sz*1.041),(px,py,z+sz*1.051),sz*.69,shade,22)
        for j in range(19-i*7):
            a=j*2.4
            h=rngpot.uniform(.67,2.1)*sz
            start=Vector((px,py,z+sz))
            tip=start+Vector((cos(a),sin(a),.0))*rngpot.uniform(.25,1.62)*sz+Vector((0,0,h))
            tip.y=max(29.401,min(29.59,tip.y))
            side=Vector((sin(a),-cos(a),.13))*rngpot.uniform(.017,.046)
            g.rod(start,tip,.0025,leaves2[0],5,.0015)
            b=tip+Vector((cos(a)*.064,sin(a)*.064,rngpot.uniform(.004,.055)))
            c2=(tip+b)*.5+Vector((0,0,.036))
            g.mesh([tip,c2-side,c2+Vector((0,0,.014)),c2+side,b],
                   [(0,1,2),(0,2,3),(1,4,2),(2,4,3)],rngpot.choice(leaves2))
    def sheet(x,z,w,h,rot,index,header):
        # Mesh points lie on a common, slightly curled paper surface. Headlines are
        # generic; typesetting below them is broken into short paragraphs, not a
        # claim about any particular campus event, date or staff member.
        co,si=cos(rot),sin(rot)
        def point(u,v,front=0):
            lifted=max(0.,abs(u/w)*2-.55)*max(0.,-.45-v/h*1.66)
            return (x+co*u-si*v,27.236-lifted*.088-front,z+si*u+co*v)
        def patch(u,v,ww,hh,m,f=.003):
            g.poly([point(u+i*ww,v+j*hh,f) for i,j in
                    ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],m)
        cols=(-.5,-.275,.0,.275,.5)
        rows=(-.5,-.39,-.271,.27,.5)
        g.mesh([point(u*w,v*h) for v in rows for u in cols],
               [(j*5+i,j*5+i+1,j*5+i+6,j*5+i+5) for j in range(4) for i in range(4)],
               leaves[index%len(leaves)])
        accent=(cinnabar,ink,blueink,cinnabar,ink)[index%5]
        if header:
            cap=min(.071,h*.12,w*.725/len(header))
            title=label(c,header,point(0,h*.341,.006),cap*len(header)*1.09,cap,.0006,
                        accent,font='simhei.ttf')
            title.rotation_euler=(pi/2,-rot,0.)
            if index%2==0:patch(0,h*.236,w*.847,.008,accent)
        else:
            patch(-w*.144,h*.341,w*.514,.016,accent)
            patch(-w*.036,h*.268,w*.735,.006,accent)
        def paragraph(left,right,top,bottom,leading):
            n=max(1,round((top-bottom)/leading))
            for k in range(n):
                start=left+.029 if k==0 else left
                span=(right-start)*(hand.uniform(.38,.7) if k==n-1 else hand.uniform(.82,1.))
                v=top-(top-bottom)*k/n
                gap=hand.uniform(.005,.013)
                a=span*hand.uniform(.3,.77)
                patch(start+a*.5,v,a,.0068,ink,.004)
                if span>a+gap:patch(start+.5*(a+span+gap),v,span-a-gap,.0068,ink,.004)
        if index in (2,7):
            patch(-w*.226,.061*h,.337*w,.237*h,blueink)
            patch(-w*.184,.077*h,.223*w,.035*h,leaves[1],.005)
            paragraph(-w*.022,w*.409,.17*h,-.081*h,.022)
            paragraph(-w*.394,w*.411,-.112*h,-.31*h,.023)
        elif index in (1,6):
            paragraph(-w*.38,w*.398,.164*h,.015*h,.021)
            for j in range(5):
                patch(0,-h*(.009+j*.063),.791*w,.0044,blueink)
            for t in (-.389,-.205,.178,.389):
                patch(t*w,-h*.135,.004,.252*h,blueink)
            for j in range(4):
                for t in (-.256,.043,.273):
                    patch(t*w,-h*(.041+j*.063),w*hand.uniform(.052,.118),.007,ink)
        else:
            paragraph(-w*.383,w*.389,.173*h,-.003*h,.023)
            paragraph(-w*.383,w*.386,-.044*h,-.274*h,.022)
        if h>.46:
            patch(w*.247,-h*.349,w*.204,.007,ink)
            patch(w*.237,-h*.384,w*.243,.006,ink)
            if index in (0,6,8):
                q=point(w*.211,-h*.321,.006)
                g.mesh([(q[0]+r*cos(j*pi/11),q[1],q[2]+r*sin(j*pi/11)) for j in range(22)
                       for r in (.029,.035)],
                       [(2*j,2*j+1,2*((j+1)%22)+1,2*((j+1)%22)) for j in range(22)],cinnabar)
        for s in (-1,1):
            if index in (3,4,8):
                patch(s*w*.32,h*.48,.063,.037,tape,.005)
            else:
                t=point(s*w*.389,h*.441,.005)
                g.rod(t,(t[0],t[1]-.013,t[2]),.0095,cinnabar if index%2 else brass,9)

    posts=[
        [(-.993,1.641,.437,.625,.022,'通知'),(-.373,1.689,.606,.837,-.009,'公示'),
         (.251,1.785,.482,.627,.012,'活动预告'),(.925,1.518,.612,.435,-.025,''),
         (.208,1.219,.364,.233,-.052,'')],
        [(-1.036,1.585,.393,.572,-.026,''),(-.43,1.713,.631,.854,.013,'公告'),
         (.297,1.744,.538,.749,.016,'邻里园地'),(.932,1.785,.451,.602,-.025,''),
         (.856,1.232,.571,.261,.024,'')]]
    for i in range(2):
        x=6.674+3.18*i
        for s in (-1,1):
            g.rod((x+1.22*s,27.41,0),(x+1.22*s,27.41,2.63),.058,iron,8)
            g.rod((x+1.22*s,27.41,.008),(x+1.22*s,27.41,.333),.088,enamel,9)
            g.box(x+1.432*s,27.207,1.62,.094,.156,1.457,enamel)
            g.box(x,27.207,1.62+s*.703,2.94,.156,.061,enamel)
            g.box(x+s*1.388,27.127,1.62,.014,.015,1.386,zinc)
            g.box(x,27.127,1.62+s*.668,2.762,.015,.014,zinc)
            g.box(x+1.42*s,27.099,1.598,.064,.054,.126,brass)
            g.rod((x+1.42*s,27.058,1.587),(x+1.42*s,27.107,1.587),.016,shadow,10)
        g.box(x,27.41,1.62,2.96,.22,1.45,iron)
        g.box(x,27.279,1.62,2.811,.054,1.369,cork)
        g.box(x,27.34,2.46,3.11,.76,.16,gray)
        g.box(x,26.956,2.503,3.156,.043,.092,enamel)
        g.box(x,26.943,2.543,3.156,.029,.021,zinc)
        g.box(x,27.209,2.358,2.914,.073,.084,iron)
        for k in (-1,0,1):
            g.rod((x+k*.985-.061,27.113,2.319),(x+k*.985+.061,27.113,2.319),.022,zinc,9)
        for j,(u,z,w,h,rot,header) in enumerate(posts[i]):
            R.uniform(-.21,.24) # Keep the old stream for downstream scenery.
            sheet(x+u,z,w,h,rot,j+i*5,header)
        panel(g,x,27.163,1.62,2.792,1.368,display)
        for j in range(13):
            x1=x+hand.uniform(-1.391,1.391)
            g.box(x1,27.124,2.331,hand.uniform(.014,.061),.009,.008,patina)
    g.get()
    g=Geo('四合院 | 中庭和石板路',c)
    g.box(0,0,-.061,119,108,.153,path)
    for s in (-1,1):
        for k in (-1,1):
            g.box(s*16.15,k*11.4,.038,28.41,19.51,.081,turf)
            for t in (-1,1):
                g.box(s*16.15,k*11.4+t*9.81,.094,28.57,.135,.164,plinth)
                g.box(s*16.15+t*14.25,k*11.4,.094,.135,19.64,.164,plinth)
    g.rod((0,0,.081),(0,0,.107),4.89,path,64)
    g.ring(0,0,.11,4.35,.29,plinth)
    opal=stone('院灯 | 蒙尘乳白罩','c8c7b5',.39,39,.198,.00069)
    bulb=opal.node_tree.nodes.get('Principled BSDF')
    bulb.inputs['Coat Weight'].default_value=.55
    bulb.inputs['Coat Roughness'].default_value=.096
    bulb.inputs['Transmission Weight'].default_value=.214
    def garden_lantern(x,y):
        def turn(z0,z1,r,m=iron,r2=None,n=18):
            g.rod((x,y,z0),(x,y,z1),r,m,n,r2)
        turn(.008,.112,.224,plinth)
        turn(.11,.147,.188,enamel)
        for dx in (-1,1):
            for dy in (-1,1):
                g.rod((x+dx*.101,y+dy*.101,.137),(x+dx*.101,y+dy*.101,.194),.017,zinc,6)
        turn(.132,.638,.144,enamel,.092)
        turn(.607,.677,.107,iron)
        turn(.653,3.894,.074,enamel,.044,24)
        for z in (.69,1.205,3.741,3.84):
            turn(z,z+.029,.084 if z<2 else .063,zinc)
        turn(3.848,3.927,.068,enamel,.115)
        turn(3.927,3.979,.125,enamel)
        turn(3.974,4.028,.191,enamel,.20,8)
        turn(4.026,4.641,.186,opal,.327,8)
        # Thin octagonal astragals, rolled lower collar and a pressed cap.
        for k in range(8):
            t=k*pi/4
            g.rod((x+.191*cos(t),y+.191*sin(t),4.017),
                  (x+.333*cos(t),y+.333*sin(t),4.643),.011,enamel,6)
        turn(4.616,4.669,.343,enamel,.368,8)
        turn(4.665,4.706,.394,iron,.397,8)
        turn(4.705,4.882,.406,enamel,.071,8)
        turn(4.88,4.939,.069,zinc,.055,12)
        turn(4.936,4.991,.048,enamel,.013,10)
        for k in range(8):
            t=k*pi/4
            g.rod((x+.408*cos(t),y+.408*sin(t),4.706),
                  (x+.074*cos(t),y+.074*sin(t),4.885),.0087,zinc,6)
    # Painted cast iron, rounded slats, cross-braces and recessed hardware.
    seat=Geo('中庭 | 老式花园长椅 • 曲面木条',c)
    casting=Geo('中庭 | 铁花椅脚与铆钉',c)
    coat=stone('园椅 | 深绿烤漆','263935',.48,34,.45,.00047)
    coat.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.441
    ironwear=stone('园椅 | 磨亮的扶手','555648',.29,54,.42,.00028)
    ironwear.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.719
    timber=[]
    for ii,hue in enumerate(['a45e37','8f482b','925335','aa6640','81442a','965837']):
        mat=stone('园椅 | 桐油木条 '+str(ii),hue,.41,41,.326,.00048)
        nt=mat.node_tree;shader=nt.nodes['Principled BSDF']
        loc=node(nt,'ShaderNodeNewGeometry',-1714,-683).outputs['Position']
        axis=node(nt,'ShaderNodeVectorMath',-1490,-855,operation='MULTIPLY')
        seti(nt,axis,0,loc);seti(nt,axis,1,(2.95,96.3,87.91))
        noise=node(nt,'ShaderNodeTexNoise',-1144,-866)
        seti(nt,noise,'Vector',axis.outputs[0]);seti(nt,noise,'Scale',1.)
        seti(nt,noise,'Detail',3.2);seti(nt,noise,'Roughness',.62)
        strips=node(nt,'ShaderNodeValToRGB',-740,-910);seti(nt,strips,0,noise.outputs[0])
        ramp=strips.color_ramp
        ramp.elements[0].position=.29;ramp.elements[0].color=(.284,.198,.117,1)
        ramp.elements[1].position=.72;ramp.elements[1].color=(1.46,1.29,1.12,1)
        ramp.elements.new(.434).color=(.67,.553,.491,1)
        ramp.elements.new(.528).color=(1.071,1.023,.968,1)
        shade=mix(nt,shader.inputs['Base Color'].links[0].from_socket,strips.outputs[0],.854,
                  'MULTIPLY',-301,-60)
        # Oxidation follows the wood, revealing a paler layer as varnish wears.
        weather=node(nt,'ShaderNodeVectorMath',-1590,-1180,operation='MULTIPLY')
        seti(nt,weather,0,loc);seti(nt,weather,1,(2.34,16.3,27.3))
        rubbed=node(nt,'ShaderNodeTexNoise',-1256,-1340)
        seti(nt,rubbed,'Vector',weather.outputs[0]);seti(nt,rubbed,'Detail',3.2)
        seti(nt,rubbed,'Roughness',.694);seti(nt,rubbed,'Scale',1.)
        fade=node(nt,'ShaderNodeValToRGB',-936,-1311)
        seti(nt,fade,0,rubbed.outputs['Fac'])
        low,high=fade.color_ramp.elements
        low.position=.523+.0091*ii;low.color=(0,0,0,1)
        high.position=.69;high.color=(.628,.628,.628,1)
        grain=mix(nt,shade,(*srgb('c0976d'),1.),fade.outputs[0],x=48,y=-840)
        seti(nt,shader,'Base Color',grain)
        seti(nt,shader,'Coat Weight',.18);seti(nt,shader,'Coat Roughness',.207+.029*ii)
        timber.append(mat)
    leaf_colors=[flat('地被 | '+k,k,.864) for k in ('9f8648','b38c4c','7a6539','847648','6c6732')]
    bench_rand=random.Random(19161933)
    uu=bench_rand.uniform
    def bench(x,y,s):
        def pt(u,v,h):return Vector((x+u,y+s*v,h))
        def bar(points,r,mat=coat):
            for start,end in zip(points,points[1:]):casting.rod(start,end,r,mat,10)
        # Curved cheek castings, flaring feet, bolts, hoop arms and a back stay.
        for side in [-1,1]:
            a=.762*side
            for j in [-1,1]:
                centre=pt(a,j*.229,.036)
                casting.box(*centre,.119,.133,.037,coat)
                casting.rod(centre,pt(a,j*.216,.118),.059,coat,14,.037)
                bar([pt(a,j*(.221-.107*sin(k*.33)),.086+.048*k) for k in range(8)],.029)
                for t in [-1,1]:
                    p=pt(a+.042*t,j*.228,.053)
                    casting.rod(p,p+Vector((0,0,.012)),.0115,ironwear,6)
            bar([pt(a,-.257,.425),pt(a,-.081,.394),pt(a,.13,.397),pt(a,.227,.418),
                 pt(a,.253,.509),pt(a,.312,.747),pt(a,.346,.946)],.032)
            band=[pt(a,-.209+.466*k/21,.435+.223*sin(pi*k/21)**.49) for k in range(22)]
            bar(band,.021)
            bar([pt(a,-.108+.277*k/14,.631+.024*sin(pi*k/14)) for k in range(15)],.0245,ironwear)
            bar([pt(a,.002,.409),pt(a,.00,.249),pt(a,.142,.167)],.018)
            for z0,rad in [(.309,.059),(.559,.046)]:
                bar([pt(a,rad*cos(tau*k/15),z0+rad*sin(tau*k/15)) for k in range(16)],.009)
            casting.rod(pt(a,.347,.934),pt(a,.35,.968),.038,ironwear,16,.016)
        casting.rod(pt(-.77,.02,.325),pt(.77,.02,.325),.023,coat,14)
        casting.rod(pt(-.77,-.094,.384),pt(.77,-.094,.384),.019,coat,12)
        for j in range(6):
            v=(j-2.5)*.087
            h=.453+.023*(v/.22)**2+uu(-.002,.002)
            seat.box(x,y+v*s,h,2.081,.077,.042,bench_rand.choice(timber))
            for t in (-1,1):
                casting.rod(pt(t*.762,v,h+.0195),pt(t*.762,v,h+.024),.011,zinc,10)
        for j in range(5):
            v=.193+.019*j
            z=.544+j*.0915+uu(-.0016,.0014)
            seat.tf=Matrix.Translation(pt(.0,v,z))@Matrix.Rotation(-s*.189,4,'X')
            seat.box(0,0,0,2.076+uu(-.009,.01),.038,.079,bench_rand.choice(timber))
            seat.tf=None
            for t in (-1,1):
                casting.rod(pt(t*.762,v-.024,z),pt(t*.762,v+.079,z),.014,zinc,11)
                casting.rod(pt(t*.762,v-.026,z),pt(t*.762,v-.023,z),.0176,ironwear,12)
            for _ in range(13):
                u=uu(-1.,1.);wid=uu(.002,.014);lng=uu(.015,.086)
                h0=min(.038,uu(.028,.045))-wid*.31
                def scratch(u,t):return pt(u,v-.01964+t*.19,z+t)
                casting.poly([scratch(u,h0),scratch(u+lng*.816,h0-wid*.24),
                              scratch(u+lng,h0),scratch(u+lng*.44,h0+wid*.29)],patina)
            scratcher=random.Random(1001+j*63+round(x))
            r0=scratcher.uniform
            for _ in range(19):
                u=r0(-1.02,.88)
                lng=min(1.029-u,r0(.018,.226));wid=r0(.0034,.014)
                h0=r0(-.033,.032)
                def scrape(l,t):
                    return pt(u+lng*l,v-.0204+.191*(h0+t*wid),z+h0+t*wid)
                casting.poly([scrape(0,.0),scrape(.358,-.45),scrape(.428,-.186),
                              scrape(.86,-.52),scrape(1.,-.17),scrape(.568,.49),scrape(.195,.21)],
                             scratcher.choice([patina,chalk,wood,timber[3]]))
        for j in range(83):
            u=uu(-2.3,2.3);v=uu(-.626,1.534)
            angle=uu(0,tau);sz=uu(.021,.078)
            base=pt(u,v,.0174+uu(0,.0041))
            d=Vector((sz*cos(angle),sz*sin(angle),.001))
            w=Vector((-d.y,d.x,.0))*uu(.14,.45)
            casting.mesh([base,base+d*.54-w,base+d*.55+Vector((0,0,.008)),base+d,base+d*.54+w],
                         [(0,1,2),(0,2,4),(1,3,2),(2,3,4)],bench_rand.choice(leaf_colors))
    # Pairs of weathered seats facing the plantings.
    for s in (-1,1):
        for x in (-21,-7,7,21):
            y=21.95*s
            bench(x,y,s)
            if s==1 and x in (-7,7):
                garden_lantern(x+(-2.33 if x==-7 else 3.),y)
            else:
                g.rod((x+3.,y,0),(x+3.,y,4.1),.071,iron,9,.043)
                g.rod((x+3.,y,3.97),(x+3.,y,4.66),.194,trim,8,.342)
                g.rod((x+3.,y,4.66),(x+3.,y,4.88),.41,iron,8,.045)
    g.get()
    seat.get(.0067,3);casting.get()
