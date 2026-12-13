"""学院南路 | Haidian campus footbridge, pedestrian opening 20 November 2026.
World coordinates. Geometry derived from the three BNU opening photographs.
Model dimensions are visual estimates. See roads_west.txt for references.
"""
from base import *

# Pavement limits and north wall constrain landing positions. Offset from
# the roadway centreline to fit the indicative 43 m length of the proposal.
CX,CY=-342.,-77.28
HEAD=19.585
JOINT=HEAD-1.683
GRADE=.032
DECK=5.765
RADIUS=HEAD-1.34
V=Vector
Z=V((0,0,1))

def _local(c,name):
    g=Geo(name,c)
    g.tf=Matrix.Translation((CX,CY,0))
    return g

def _profile(g,points,w,h,m):
    """Beam whose lateral normal follows the XY projection of the axis."""
    row=[]
    for i,p in enumerate(points):
        n=V(points[min(i+1,len(points)-1)])-V(points[max(0,i-1)])
        side=n.cross(Z).normalized()*w*.5
        row.extend(V(p)+side*s+Z*(t*h*.5) for s,t in ((1,-1),(-1,-1),(-1,1),(1,1)))
    faces=[(4*i+j,4*(i+1)+j,4*(i+1)+(j+1)%4,4*i+(j+1)%4)
           for i in range(len(points)-1) for j in range(4)]
    end=len(row)-4
    faces.extend([(0,1,2,3),(end+3,end+2,end+1,end)])
    g.mesh(row,[tuple(reversed(f)) for f in faces],m)

def _rail(g,path,silver,base):
    # Stainless top rail, a lower return for children and close verticals.
    p=[V(q) for q in path]
    _profile(g,[q+.094*Z for q in p],.118,.154,base)
    for i,(a,b) in enumerate(zip(p,p[1:])):
        spacing=max(1,round((a-b).length/.139))
        for z,r in ((1.215,.041),(.83,.027)):
            g.rod(a+z*Z,b+z*Z,r,silver,9)
        for j in range(spacing+(1 if i==len(p)-2 else 0)):
            q=a.lerp(b,j/spacing)
            wide=j%9==0 or j==spacing
            g.rod(q+Z*.163,q+Z*1.217,.034 if wide else .0156,silver,6)
            if wide:g.rod(q+Z*.142,q+Z*.202,.052,base,7)

def _height_limit(c,g,x,y,side,materials):
    edge,white,red,black=materials
    b=V((x,y,DECK-.465))
    axis=V((side,0,0))
    for i,(r,m) in enumerate(((.407,edge),(.386,red),(.314,white))):
        g.rod(b+axis*i*.012,b+axis*(i+.99)*.012,r,m,40)
    for s in [-1,1]:
        h=DECK-.465+s*.276
        g.poly([(x+side*.039,y+off,z) for off,z in
                [(-.074,h),(.074,h),(0,h-.085*s)]],black)
    label(c,'4.5',(CX+x+side*.043,CY+y-side*.048,DECK-.465),.33,.213,.004,
          black,side*pi/2,'arialbd.ttf')
    label(c,'m',(CX+x+side*.043,CY+y+side*.198,DECK-.507),.111,.089,.004,
          black,side*pi/2,'arialbd.ttf')

def _elevator(g,s,m):
    # Both lift towers are west of their stair. The mouths face east.
    steel,alloy,silver,black,teal,door,indicator,canopy=m
    x=-4.041;y=s*HEAD
    g.box(x,y,.14,3.54,3.714,.37,alloy)
    g.box(x,y,4.622,2.868,3.139,8.89,black)
    for u in [-1,1]:
        for v in [-1,1]:g.box(x+1.602*u,y+1.68*v,4.57,.103,.111,8.785,steel)
    for j in range(8):
        z=.324+j*1.083
        for direction in [-1,1]:
            for i in [-1,1]:
                g.box(x+.814*i,y+direction*1.726,z+.539,1.584,.057,1.059,teal)
                if direction==-1 or j==2 or j==3 or j==4 or j==7:
                    g.box(x+direction*1.656,y+.853*i,z+.537,.057,1.672,1.058,teal)
            g.box(x,y+direction*1.737,z,3.297,.035,.036,black)
            if direction<0:g.box(x-1.67,y,z,.037,3.42,.033,black)
    g.box(x,y,9.398,3.505,3.626,.928,alloy)
    g.box(x,y,9.931,3.61,3.732,.156,steel)
    g.box(x,y,10.017,3.46,3.581,.062,alloy)
    for u in [-1,1]:
        g.box(x+u*.955,y,10.057,.017,3.581,.023,steel)
        g.box(x,y+u*1.826,9.374,1.979,.056,.49,black)
        for j in range(7):g.box(x,y+u*1.864,9.181+.064*j,1.937,.07,.041,silver)
    for z in [GRADE,DECK]:
        g.box(x+1.675,y,z+1.342,.121,3.465,2.686,steel)
        g.box(x+1.756,y,z+1.154,.065,1.779,2.309,black)
        for d in [-1,1]:
            g.box(x+1.807,y+d*.422,z+1.133,.052,.826,2.266,door)
            g.box(x+1.839,y+d*.894,z+1.167,.075,.118,2.332,silver)
        g.box(x+1.839,y,z+2.322,.07,1.887,.113,silver)
        g.box(x+1.86,y+.997,z+1.241,.047,.124,.46,black)
        for h in [1.156,1.257]:
            g.rod((x+1.873,y+.997,z+h),(x+1.893,y+.997,z+h),.029,silver,10)
        g.box(x+1.85,y,z+2.527,.046,.497,.151,black)
        g.box(x+1.877,y,z+2.528,.009,.053,.073,indicator)
        g.box(x+2.42,y,z+2.673,1.591,2.756,.058,canopy)
        for k in [-1,1]:
            g.box(x+2.42,y+k*1.39,z+2.65,1.604,.061,.071,silver)
            g.rod((x+1.774,y+k*1.353,z+2.988),
                  (x+3.131,y+k*1.353,z+2.677),.018,silver,6)

def _stair(g,s,m):
    alloy,steel,silver,slab,grip,tactile,iron=m
    y=s*HEAD
    # Two 18-riser flights with a horizontal rest and a separate bicycle runnel.
    run=.325;dh=(DECK-GRADE)/36;length=18*run
    x0=3.192;x1=x0+length;rest=1.946;x2=x1+rest;x3=x2+length
    mid=(DECK+GRADE)*.5
    path=[(x0,y,DECK),(x1,y,mid),(x2,y,mid),(x3,y,GRADE)]
    _profile(g,[(x,q,z-.411) for x,q,z in path],3.11,.567,steel)
    for side in [-1,1]:
        _profile(g,[(x,q+side*1.549,z-.317) for x,q,z in path],.17,.715,alloy)
        _profile(g,[(x,q+side*1.537,z+.051) for x,q,z in path],.189,.097,silver)
        _rail(g,[(x,q+side*1.533,z+.087) for x,q,z in path],silver,alloy)
        for j in range(2):
            x=x0 if not j else x2;z=DECK if not j else mid
            for i in range(5):
                u=(i+.471)/5
                g.box(x+u*length,y+side*1.634,z-u*18*dh-.325,.014,.006,.621,iron)
    for x,z in [(x0,DECK),(x2,mid)]:
        for i in range(18):
            h=z-dh*(i+1);u=x+i*run
            g.box(u+.5*run,y,h-.109,run+.001,2.822,.219,slab)
            g.box(u+run-.028,y,h+.001,.034,2.812,.003,grip)
            g.box(u+run-.004,y,h-.035,.014,2.813,.049,alloy)
        _profile(g,[(x,y+1.275*s,z+.004),(x+length,y+1.275*s,z-18*dh+.004)],.266,.053,alloy)
        for j in [-1,1]:
            _profile(g,[(x,y+1.275*s+j*.124,z+.046),(x+length,y+1.275*s+j*.124,z-18*dh+.046)],.023,.041,silver)
    g.box(x1+rest/2,y,mid-.1,rest+.013,2.896,.2,slab)
    for x,z in [(x0-.39,DECK),(x1+.33,mid),(x2-.33,mid),(x3+.418,GRADE)]:
        g.box(x,y,z+.004,.309,2.747,.011,tactile)
        for j in range(6):
            g.box(x+(j-2.5)*.047,y,z+.011,.018,2.706,.005,tactile)
    foot=x1+rest*.5
    for a in [-1,1]:
        yy=y+a*1.038
        g.rod((foot,yy,-.021),(foot,yy,mid-.57),.26,steel,10)
        g.rod((foot,yy,mid-.912),(foot,yy,mid-.574),.255,steel,10,.389)
        g.box(foot,yy,.171,.733,.716,.323,alloy)

def _activity(c):
    # Use existing collections only. A short pass over the bridge at the
    # closing aerial, with arrivals out of shot before the empty-bookend frames.
    for key,v,x,y,d in [('sage',1.159,.969,-7.,1),
                        ('stone',1.386,.224,-6.18,1),('navy',1.344,-.67,6.,-1)]:
        asset=bpy.data.collections.get('BNU • Walker • '+key)
        if not asset:continue
        ob=place(c,'过桥 • '+key,asset,CX+x,CY+y,DECK+.003,1,0 if d>0 else pi)
        for f in [1263,1444]:
            ob.location.y=CY+y+(f-1384)*v*d/24
            ob.keyframe_insert('location',frame=f)
        for f,hidden in [(1,True),(1263,False)]:
            ob.hide_render=hidden;ob.keyframe_insert('hide_render',frame=f)
            ob.hide_viewport=hidden;ob.keyframe_insert('hide_viewport',frame=f)
        for fc in ob.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            if fc.data_path=='location':
                for pt in fc.keyframe_points:pt.interpolation='LINEAR'
    for i,k in enumerate(['row_a','row_b','row_a']):
        col=bpy.data.collections.get('BNU • Bicycle bay • '+k)
        if col:place(c,'过街天桥 • 非机动车',col,CX+1.17+5.811*i,CY-HEAD-3.011,GRADE+.003,.896,0)

def create():
    c=group('15b | 学院南路 • 南院人行天桥')
    steel=flat('天桥 | 银灰氟碳漆','8b99ab',.391,.38)
    alloy=flat('天桥 | 细缝铝板','b0b7c2',.417,.317)
    silver=flat('天桥 | 不锈钢','bdc4c5',.231,.779)
    door=flat('天桥 | 电梯拉丝面板','9ca5a7',.315,.631)
    grille=flat('天桥 | 背衬','202931',.607)
    iron=flat('天桥 | 联缝','3c4651',.583)
    bright=flat('天桥 | 反光白膜','f0f2e7',.369,.111)
    red=flat('天桥 | 红色反光膜','b51c26',.344)
    black=flat('天桥 | 标牌字','1e2328',.66)
    teal=flat('天桥 | 青碧色电梯玻璃','1e5a5a',.09,.31,.39)
    canopy=flat('天桥 | 雨篷夹胶','80b3be',.072,.18,.53)
    tactile=stone('天桥 | 防滑提示带','da883c',.683,33,.31,.002)
    grip=flat('天桥 | 防滑嵌条','777b83',.677)
    paving=stone('天桥 | 灰蓝环氧面','9294a7',.733,74,.29,.003)
    slab=stone('天桥 | 细面台阶','a8aab1',.697,51,.37,.003)
    ground=stone('天桥 | 路侧步道','a59f96',.797,38,.47,.005,'stone.jpg',(.586,.309,.5,.007),.46,4.5)
    steelma=[steel,alloy,silver,grille,teal,door,red,canopy]
    g=_local(c,'人行桥 • 双拱与桥面')
    g.box(0,0,DECK-.487,4.15,2*JOINT,.939,steel)
    g.box(0,0,DECK-.041,3.926,2*JOINT-.061,.082,paving)
    g.box(0,0,DECK-.967,4.136,2*JOINT,.029,iron)
    g.box(0,0,DECK-.99,3.928,2*JOINT,.018,steel)
    def top(y):return DECK+.17+3.965*(1-(y/RADIUS)**2)
    for side in [-1,1]:
        x=1.927*side
        # True curved box-section ribs, fixed-end boots and vertical hangers.
        samples=[-RADIUS+2*RADIUS*i/88 for i in range(89)]
        _profile(g,[(x,y,top(y)) for y in samples],.462,.564,steel)
        for j in range(-6,7):
            y=j*2.602
            h=top(y)
            g.rod((x,y,DECK+.244),(x,y,h-.218),.048,silver,9)
            g.rod((x,y,h-.43),(x,y,h-.207),.093,steel,10)
            g.box(x,y,h+.312,.246,.282,.161,alloy)
            g.rod((x,y,h+.348),(x,y,h+.521),.079,steel,9)
            g.box(x,y,DECK+.114,.348,.388,.225,steel)
            g.rod((x,y,DECK+.209),(x,y,DECK+.384),.111,alloy,9)
        _rail(g,[(side*1.643,-JOINT,DECK),(side*1.643,JOINT,DECK)],silver,alloy)
        g.box(2.078*side,0,DECK-.48,.019,2*JOINT,.926,iron)
        for j in range(28):
            g.box(2.098*side,(j-13.5)*JOINT/14,DECK-.48,.063,JOINT/14-.024,.906,alloy)
        _height_limit(c,g,side*2.14,side*4.435+1.28,side,(iron,bright,red,black))
    for j in range(-2,3):
        y=j*3.417
        g.rod((-1.845,y,top(y)),(1.845,y,top(y)),.153,steel,18)
    g.get()
    for side in [-1,1]:
        tag='北 • 学十四楼' if side>0 else '南 • 京师科技大厦'
        g=_local(c,'桥头 • '+tag)
        # On both sides: a west lift portal, eastbound flight and level deck.
        y=HEAD*side
        g.box(.447,y,DECK-.464,5.476,3.446,.858,steel)
        g.box(.447,y,DECK-.034,5.476,3.417,.068,paving)
        g.box(.447,y+side*1.742,DECK-.478,5.471,.072,.923,alloy)
        for k in range(4):
            g.box(-1.518+k*1.271,y+side*1.781,DECK-.479,.014,.009,.839,iron)
        _rail(g,[(-2.176,y+side*1.622,DECK),(3.193,y+side*1.622,DECK)],silver,alloy)
        _rail(g,[(1.643,side*JOINT,DECK),(3.193,side*JOINT,DECK)],silver,alloy)
        _rail(g,[(-2.18,side*JOINT,DECK),(-1.642,side*JOINT,DECK)],silver,alloy)
        g.box(0,side*(JOINT-.026),DECK+.001,3.276,.061,.005,silver)
        for k in [-1,1]:
            u=1.096*k
            g.rod((u,y,-.042),(u,y,DECK-1.021),.42,alloy,16)
            g.rod((u,y,DECK-1.565),(u,y,DECK-.889),.411,steel,16,.653)
            g.box(u,y,.132,1.106,1.113,.255,alloy)
        g.box(.012,y,DECK-1.046,4.636,1.81,.391,steel)
        g.box(-1.779,y,DECK+.006,.277,1.827,.012,tactile)
        g.box(-1.627,y,GRADE+.006,.305,1.828,.011,tactile)
        _elevator(g,side,steelma)
        _stair(g,side,(alloy,steel,silver,slab,grip,tactile,iron))
        y0,y1=(-62.301,-55.285) if side>0 else (-101.,-89.699)
        g.box(5.145,(y0+y1)*.5-CY,GRADE-.064,28.831,y1-y0,.128,ground)
        g.get()
    _activity(c)
    return c
