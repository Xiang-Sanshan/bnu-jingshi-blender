"""Surrounding city volumes from all directions, no panorama cards. Approximate beyond campus."""
from base import *
from fabric import materials,panel,services,roof_palette
R=random.Random(392)
rr=R.uniform
SIZES=[(65,16,6),(52,18,8),(28,22,15),(32,27,20),(48,27,5),(58,24,11)]
def model(i,mod):
    wall,roof,metal,tile,slate,trim,edge,plinth,ac,dark,glass=materials()
    col=bpy.data.collections.new('北城组团 | %02d'%i)
    g=Geo('小区 %02d'%i,col)
    typ=i%6
    w,d,n=SIZES[typ]
    h=n*3.23+.42
    m=R.choice(list(wall.values()))
    g.box(0,0,h*.5-.22,w,d,h+.32,m)
    g.box(0,0,h,w+.48,d+.48,.56,trim)
    g.box(0,0,h+.344,w-.65,d-.65,.26,roof_palette()[(i//6+typ)%4])
    for s in (-1,1):
        g.box(0,d*.49*s,h+.61,w,.37,.75,trim)
        g.box(w*.495*s,0,h+.61,.37,d,.75,trim)
    for j,(a,b) in enumerate(((w,d),(d,w),(w,d),(d,w))):
        g.tf=Matrix.Rotation(pi*.5*j,4,'Z')
        count=round(a/(5.9 if j%2 else 3.65))
        step=(a-1.2)/count
        for u in range(count):
            x=(u-.5*(count-1))*step
            rib=not j%2 and (u+mod)%5==1
            y=-b*.5-(1.012 if rib else .021)
            if rib:g.box(x,-b*.5-.49,h*.493,step*.91,1,h*.98,trim)
            for k in range(n):
                panel(g,x,y,1.95+k*3.23,step*(.78 if rib else .55),1.819,R.choice(glass[:9]))
                if (k+u)%7==0:panel(g,x+step*.32,y-.018,1.25+k*3.23,.59,.56,ac)
            if u%3==0 and j%2==0:g.box(x+.46*step,y,h*.5,.323,.34,h,trim)
    g.get()
    return col,w,d

def south_neighbour():
    """One actual instance in the south row, seen past the Muduo.
    Keep type 9's footprint, floor datums, rib rhythm and separate roof.
    The windows and recessed rooms are estimates at street-block scale.
    """
    r=random.Random(12901815)
    w,d,n=SIZES[3]
    h=n*3.23+.42
    col=bpy.data.collections.new('学院南路南侧 • 北面转角')
    g=Geo('南街 • 楼层与窗洞',col)
    wall,roof,metal,_,_,trim,edge,_,ac,dark,_=materials()
    render=[wall['U'],stone('南街 • 浅灰抹面','b1b3af',.71,2.27,.38),
            stone('南街 • 补过的面层','9ea5a4',.75,1.14,.47)]
    backdrop=flat('南街 • 内墙','56524b',.89)
    ceiling=flat('南街 • 天棚','aca89d',.87)
    frame=flat('南街 • 阳极氧化铝','494a48',.361,.46)
    shades=[flat('南街 • 织物 '+str(i),rgb,.84) for i,rgb in enumerate(
            ['cfc7ad','8f9593','d7d1c3','726756','8e8074'])]
    glass=[flat('南街 • 窗玻璃 '+str(i),rgb,rough,met,trans)
           for i,(rgb,rough,met,trans) in enumerate([
               ('9ab1b6',.068,.20,.76),('7e949a',.119,.12,.66),
               ('6e8992',.084,.15,.71),('a7b3b0',.132,.28,.62)])]
    # Deep core and horizontal slabs behind the window reveals.
    g.box(0,0,h*.5-.12,w-6.4,d-6.4,h+.18,backdrop)
    for k in range(n+1):
        g.box(0,0,k*3.23+.17,w-.56,d-.56,.23,ceiling)
    g.box(0,0,h,w+.48,d+.48,.56,trim)
    g.box(0,0,h+.344,w-.65,d-.65,.26,roof_palette()[0])
    for s in [-1,1]:
        g.box(0,d*.49*s,h+.61,w,.37,.75,trim)
        g.box(w*.495*s,0,h+.61,.37,d,.75,trim)
    for j,(a,b) in enumerate(((w,d),(d,w),(w,d),(d,w))):
        g.tf=Matrix.Rotation(pi*.5*j,4,'Z')
        count=round(a/(5.9 if j%2 else 3.65))
        step=(a-1.2)/count
        y0=-b*.5
        for s in (-1,1):
            g.box(s*(a*.5-.3),y0+.14,h*.5-.22,.6,.28,h+.32,render[0])
        for u in range(count):
            x=(u-.5*(count-1))*step
            rib=not j%2 and u%5==1
            y=y0-(1. if rib else 0.)
            span=step*(.78 if rib else .56)
            pier=(step-span)*.5
            m=r.choice([0,0,0,0,1,2])
            for s in (-1,1):
                g.box(x+s*(step-pier)*.5,y+.14,h*.5-.22,pier,.28,h+.32,render[m])
                if rib:g.box(x+s*(step-.18)*.5,y+.64,h*.5-.22,.18,.72,h+.32,trim)
            if u%3==0 and not j%2:
                g.box(x+.46*step,y,h*.5,.21,.248,h,trim)
            # Return walls at bays, alternating curtain depths and glazing.
            g.box(x-step*.5+.072,y0+1.78,h*.5,.135,3.,h,backdrop)
            if rib:
                g.box(x,y+.615,h-.17,step-.04,.87,.14,metal)
            for k in range(n):
                z=1.95+k*3.23
                vh=1.92
                sill=z-vh*.5
                low=(z-3.23+vh*.5) if k else -.38
                stonework=render[m if r.random()<.68 else r.choice((0,0,1,2))]
                g.box(x,y+.14,(low+sill)*.5,span,.28,sill-low,stonework)
                if k==n-1:
                    cap=z+vh*.5
                    g.box(x,y+.14,(cap+h)*.5,span,.28,h-cap,stonework)
                g.box(x,y+.073,sill-.016,span+.13,.33,.075,metal)
                # Reflections from the actual environment. A small yaw
                # places the outer edges safely behind the masonry.
                pitch=r.uniform(-.016,.016)
                pane=r.choice(glass)
                g.box(x,y+.202,z,span-.054,.014,vh-.072,pane,pitch)
                for s in (-1,1):
                    g.box(x+s*(span*.5-.041),y+.178,z,.082,.132,vh,frame)
                    g.box(x,y+.178,z+s*(vh*.5-.037),span-.164,.125,.074,frame)
                g.box(x+span*(-.153 if u%2 else .153),y+.148,z,.052,.071,vh-.15,frame)
                if rib:g.box(x,y+.126,z+.458,span-.16,.071,.047,frame)
                if r.random()<.63:
                    drop=r.uniform(.32,1.95)
                    width=(span-.08)*r.uniform(.54,1.)
                    xc=x+r.choice((-1,1))*(span-width-.08)*.5
                    g.box(xc,y+r.uniform(.35,.65),z+(vh-drop)*.5,width,.045,drop,r.choice(shades))
                if (k+u)%7==0:
                    g.box(x+step*.326,y-.169,sill-.34,.685,.344,.494,ac)
                    g.box(x+step*.326,y-.345,sill-.34,.526,.024,.318,dark)
    g.get()
    return col

class Estates:
    """Lightweight off-campus gardens and services, sized from actual gaps in the layout."""
    def __init__(self,c,tm):
        self.p=p=random.Random(8392182)
        self.c=c
        self.streets=Geo('组团 / 巷道、内院、车场',c)
        self.parking=Geo('组团 / 停车与车棚',c)
        self.grass=[stone('城市绿带 / '+str(i),col,.84,.43,.71,.003) for i,col in
                    enumerate(('546036','636940','555e3a','656444','596338'))]
        self.lane=[stone('组团道路 / '+str(i),col,.81,.46,.48,.003) for i,col in
                   enumerate(('605d59','555659','686662','74726a'))]
        self.slab=[stone('院落铺地 / '+str(i),col,.76,.19,.66,.0027) for i,col in
                   enumerate(('8d887d','918e84','817e74','7b7a73'))]
        self.shelter=[flat('停车棚 / '+str(i),s,.58,.22) for i,s in
                      enumerate(('597786','7e817f','85877d','894f40','456271'))]
        self.paint=[flat('城市车辆 / '+str(i),s,.28,.32) for i,s in
                    enumerate(('a9aea9','d0d0c8','313536','24272a','4b5156','9e9f9c','b99473','424b5a'))]
        self.steel=flat('内院 / 钢管','73776f',.47,.34)
        self.glass=flat('城市车辆 / 车窗','263237',.128,.39)
        self.line=flat('车位线','bbb6a1',.69)
        self.treebark=flat('街坊 / 树皮','574737',.85)
        self.canopy=[stone('远林 / '+str(i),s,.74,1.14,.86,.009) for i,s in
                     enumerate(('354729','476032','495736','405127','596134','45552e','41522b','5b653d'))]
        self.groves=[self.copse(i) for i in range(12)]
        self.toppers={}
        self.dims={}
        self.placed=[]
        for k,(w,d,n) in enumerate(SIZES):
            key=(w,d)
            self.toppers[key]=[]
            for j in range(9):
                roof=bpy.data.collections.new('住宅屋面 / %d-%d'%(k,j))
                g=Geo('楼梯间、披水与排风',roof)
                services(g,w,d,n*3.23+.894,3401+71*k+j,p.choice(roof_palette()[:4]))
                g.get()
                self.toppers[key].append(roof)
        for ob,w,d in tm:self.dims[ob.name]=(w,d)

    def building(self,coll,name,ob,x,y,z,scale,a):
        # Set back only the external masses that encroached on the three major
        # streets. Keep public pavement and existing campus buildings clear.
        w,d=self.dims[ob.name]
        ca,sa=abs(cos(a)),abs(sin(a))
        sx=ca*w*scale[0]*.5+sa*d*scale[1]*.5+1.
        sy=sa*w*scale[0]*.5+ca*d*scale[1]*.5+1.
        top=self.p.choice(self.toppers[(w,d)])
        rotation=a+self.p.choice((0.,pi))
        def fit(u,v):
            if -1220-sx<u<763+sx and abs(v+76)<sy+19.1:
                v=-76-(sy+20.) if y<=-61. else -76+sy+20.
            for road,lo,hi,pad in ((-728,-422,1147,14.45),(193,-461,1186,22.65)):
                if lo-sy<v<hi+sy and abs(u-road)<sx+pad:
                    u=road+(sx+pad+.4)*(1 if x>road else -1)
            if -709-sx<u<175+sx and -54-sy<v<822+sy and (u<102+sx or v<503+sy):return None
            if -686-sx<u<-279+sx and -277-sy<v<-100+sy:return None
            if any(abs(u-px)<sx+dx+.42 and abs(v-py)<sy+dy+.42 for px,py,dx,dy in self.placed):return None
            return u,v
        for dx,dy in ((0,0),(-6,0),(6,0),(0,-8),(0,8),(-13,0),(13,0),
                      (0,-18),(0,18),(0,-35),(0,35),(-27,0),(27,0),(0,-61),(0,61),
                      (0,-87),(12,-87),(-12,-87),(0,87)):
            pos=fit(x+dx,y+dy)
            if pos is not None:break
        if pos is None:
            # A constrained corner parcel may already be full. Search nearby
            # residential courts on the same side of the arterial before omitting it.
            for radius in (48.,63.,84.,109.,136.):
                for i in range(24):
                    xx=x+radius*cos(i*pi/12);yy=y+radius*sin(i*pi/12)
                    if (x-193)*(xx-193)<0 or (x+728)*(xx+728)<0 or (y+76)*(yy+76)<0:continue
                    pos=fit(xx,yy)
                    if pos is not None:break
                if pos is not None:break
        if pos is None:return
        x,y=pos
        self.placed.append((x,y,sx,sy))
        if name=='学院南路南侧' and x==-109 and y==-130 and (w,d)==(32,27):
            ob=south_neighbour()
        place(coll,name,ob,x,y,z,scale,a)
        place(coll,'屋面 / '+name,top,x,y,z,scale,rotation)

    def copse(self,i):
        # Each irregular crown is a group of overlapping three-dimensional lobes.
        # A short grove can be drawn as one instance even at the far edge of town.
        col=bpy.data.collections.new('远林 / 连片乔木 %02d'%i)
        g=Geo('干、枝与分层林冠',col)
        p=self.p;u=p.uniform
        count=(1,3,5)[i//4]
        for k in range(count):
            x=(k-.5*(count-1))*6.94+u(-.53,.53)
            y=u(-1.41,1.41)
            h=u(7.1,13.1)
            r=h*u(.293,.416)
            g.rod((x,y,-.24),(x,y,h*.68),.228,self.treebark,6,.093)
            tone=p.choice(self.canopy)
            for j in range(12):
                a=j*2.39996+i
                extent=r*u(.43,.865)*(1-j/14)**.56
                cx=x+cos(a)*extent;cy=y+sin(a)*extent
                cz=h*(.456+.038*j)+u(-.43,.46)
                if j%3==0:g.rod((x,y,cz-1.94),(cx,cy,cz),.086,self.treebark,4,.04)
                rx=u(.38,.72)*r
                ry=u(.38,.72)*r
                rz=u(.36,.64)*r
                pts=[(cx,cy,cz-rz)];faces=[]
                for level in range(3):
                    for s in range(8):
                        t=s*pi/4+a+level*.32
                        radius=u(.77,1.25)*(1. if level==1 else .708)
                        pts.append((cx+rx*cos(t)*radius,cy+ry*sin(t)*radius,cz+rz*((level-1)*.623+u(-.17,.17))))
                pts.append((cx,cy,cz+rz))
                for s in range(8):
                    a0=s+1;a1=(s+1)%8+1
                    faces.extend([(0,a1,a0),(a0,a1,a1+8,a0+8),
                                  (a0+8,a1+8,a1+16,a0+16),(25,a0+16,a1+16)])
                g.mesh(pts,faces,p.choice(self.canopy) if j%3==0 else tone,True)
        g.get()
        return col

    def frame(self,x,y,a):
        self.T=Matrix.Translation((x,y,0))@Matrix.Rotation(a,4,'Z')
        self.streets.tf=self.parking.tf=self.T
        self.a=a

    def public_way(self,x,y,w,d):
        # Test transformed extents, not just the centre of a long planted strip.
        u,v,_=self.T@Vector((x,y,0))
        dx=(abs(self.T[0][0])*w+abs(self.T[0][1])*d)*.5
        dy=(abs(self.T[1][0])*w+abs(self.T[1][1])*d)*.5
        return ((-1220-dx<u<763+dx and abs(v+76)<18.26+dy)
            or (-461-dy<v<1186+dy and abs(u-193)<21.04+dx)
            or (-422-dy<v<1147+dy and abs(u+728)<13.31+dx))

    def green(self,x,y,length,depth,density=1):
        if length<4.4 or depth<2.7 or self.public_way(x,y,length,depth):return
        p=self.p;u=p.uniform
        self.flat(x,y,length,depth,-.014,p.choice(self.grass))
        lanes=2 if depth>15. and density else 1
        for j in range(lanes):
            count=max(1,round(length/(35 if density else 51)))
            seg=length/count
            for k in range(count):
                xx=x+seg*(k-.5*(count-1))+u(-.068,.068)*seg
                yy=y+(j-.5*(lanes-1))*.427*depth+u(-.09,.09)*depth
                t=self.T@Vector((xx,yy,-.019))
                if -741<t.x<215 and -101<t.y<826 and not (109<t.x<171 and t.y>512):continue
                if any(abs(t.x-px)<dx+.9 and abs(t.y-py)<dy+.9 for px,py,dx,dy in self.placed):continue
                model=8 if seg>29 else 4 if seg>14 else 0
                scale=min(1.39,seg/(35 if model==8 else 21 if model==4 else 7))
                breadth=min(1.29,max(.59,depth*.134))
                place(self.c,'居住院落 / 林荫',self.groves[model+p.randrange(4)],*t,
                      (scale*u(.81,1.103),breadth*u(.85,1.11),u(.66,1.31)),
                      self.a+p.choice((0,pi))+u(-.068,.068))

    def flat(self,x,y,w,d,z,m):
        if w<=0 or d<=0 or self.public_way(x,y,w,d):return
        self.streets.poly([(x+i*w,y+j*d,z) for i,j in
                           ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],m)

    def bay(self,x,y,span,allow_shed=True):
        if span<7.8:return
        p=self.p;g=self.parking
        count=min(10,int(span/2.69))
        if self.public_way(x,y,count*2.69,5.32):return
        tx,ty,_=self.T@Vector((x,y,0))
        bw,bd=(count*1.345,2.66) if abs(cos(self.a))>.5 else (2.66,count*1.345)
        if any(abs(tx-px)<dx+bw and abs(ty-py)<dy+bd for px,py,dx,dy in self.placed):return
        self.flat(x,y,count*2.69,5.32,-.024,p.choice(self.slab))
        if allow_shed and p.random()<.284:
            half=count*1.294
            g.box(x,y,2.577,2*half,4.63,.21,p.choice(self.shelter))
            for i in (-1,0,1):
                for j in (-1,1):g.box(x+i*(half-.38),y+j*1.89,1.21,.105,.107,2.58,self.steel)
            for i in range(-count+1,count,2):
                g.box(x+1.274*i,y,2.702,.086,4.69,.076,self.steel)
            return
        for k in range(count+1):
            self.flat(x+(k-count*.5)*2.69,y,.083,5.01,-.003,self.line)
        for k in range(count):
            if p.random()<.226:continue
            xx=x+(k+.5-count*.5)*2.69+p.uniform(-.09,.09)
            yy=y+p.uniform(-.27,.27)
            c=p.choice(self.paint)
            # Eight-section compact body, opaque silhouette only at long distance.
            body=[];faces=[]
            for l,b,h in [(-2.19,.701,.59),(-1.99,.906,.82),(-1.56,.92,.91),
                           (-.84,.729,1.48),(.47,.724,1.48),(1.25,.908,.856),
                           (1.978,.872,.744),(2.18,.681,.546)]:
                body.extend(((xx-.842,yy+l,.127),(xx-b,yy+l,h),(xx+b,yy+l,h),(xx+.842,yy+l,.127)))
            for j in range(7):
                for i in range(3):
                    a=4*j+i
                    faces.append((a,a+4,a+5,a+1))
            faces.extend([(0,1,2,3),(31,30,29,28)])
            g.mesh(body,[f[::-1] for f in faces],c,True)
            g.box(xx,yy,.121,1.68,3.71,.296,self.glass)
            g.poly([(xx-.701,yy-.914,1.447),(xx-.866,yy-1.479,.981),
                    (xx+.866,yy-1.479,.981),(xx+.701,yy-.914,1.447)],self.glass)
            g.poly([(xx-.691,yy+.535,1.45),(xx+.691,yy+.535,1.45),
                    (xx+.841,yy+1.217,.899),(xx-.841,yy+1.217,.899)],self.glass)

    def block(self,x,y,a,w,d,rows,low):
        # Row-specific setbacks leave the street on the open side of every block.
        if -877<x<366 and -126<y<887:return
        if -745<x<-245 and -303<y<=-126:return
        self.frame(x,y,a)
        p=self.p
        u=p.uniform
        soft=p.choice(self.lane)
        left,right=-w*.5+1.04,w*.5-1.04
        bottom,top=-d*.5+1.32,d*.5-1.32
        # Keep the municipal arterials clear where the nominal lot crosses one.
        if -430<y<1199:
            if x<-743:right=min(right,-744-x-3.)
            if x>217:left=max(left,217-x+3.)
        if -1230<x<775 and y<-100:top=min(top,-97-y-4.)
        if right-left<14. or top-bottom<14.:return
        valid=[sorted(row) for row in rows if row]
        if not valid:
            # An interrupted block is an enclosed garden rather than bare concrete.
            mx=(left+right)*.5
            self.flat(mx,0,4.64,top-bottom,-.034,soft)
            for l,r in ((left+3,mx-3),(mx+3,right-3)):
                for j in range(4):
                    self.green((l+r)*.5,bottom+(j+.5)*(top-bottom)/4,r-l,(top-bottom)/4-4.,not low)
            return
        # Streets occupy the corridors between real extents, even when a whole row is missing.
        for j in range(len(valid)+1):
            lo=max((v+dy/2+1.62 for _,v,dx,dy in valid[j-1]),default=bottom) if j else bottom
            hi=min((v-dy/2-1.43 for _,v,dx,dy in valid[j]),default=top) if j<len(valid) else top
            lo=max(lo,bottom);hi=min(hi,top)
            gap=hi-lo
            if gap<3.24:continue
            width=min(u(3.78,5.83),gap-.4)
            y0=hi-width*.5-.21
            self.flat((left+right)*.5,y0,right-left,width,-.042,soft)
            if gap<8.42:continue
            dy=gap-width-.82
            n=p.choice((2,3,4))
            stride=(right-left-6.)/n
            for k in range(n):
                center=left+3.+(k+.5)*stride
                span=stride-u(2.26,5.27)
                self.flat(center+stride*.5,lo+dy*.5,1.72,dy+.61,-.037,p.choice(self.slab))
                if low and (k+j)%2:continue
                if not low and dy>6.61 and p.random()<.223:
                    self.bay(center,lo+dy-2.76,span)
                    dy2=dy-5.91
                    if dy2>4.33:self.green(center,lo+dy2*.5,span,dy2)
                else:self.green(center,lo+dy*.5,span,dy,not low)
        for row in valid:
            for j in range(len(row)+1):
                l=row[j-1][0]+row[j-1][2]*.5+1.29 if j else left
                r=row[j][0]-row[j][2]*.5-1.29 if j<len(row) else right
                if r-l<3.84:continue
                cy=sum(q[1] for q in row)/len(row)
                sy=max(q[3] for q in row)
                self.flat(l+1.86,cy,3.71,sy+4.31,-.045,soft)
                if not low and r-l>11.:
                    self.green((l+r)*.5+1.83,cy,r-l-4.52,sy)

    def adjoining(self):
        # Small-scale edges immediately outside the campus. Block boundaries follow the
        # local coordinates of the already modelled main roads and pavements.
        p=self.p
        for x,y_lo,y_hi,offset in [(-787,-46,827,5.27),(271,-46,827,7.94),
                                   (332,-46,835,6.42),(144,516,818,2.57)]:
            self.frame(x,y_lo,pi*.5)
            length=y_hi-y_lo
            self.flat(length*.5,0,length,3.54 if x==144 else 5.38,-.031,p.choice(self.lane))
            if x==144:continue
            for s in (-1,1):
                n=round(length/38)
                pitch=length/n
                for j in range(n):
                    u=(j+.5)*pitch
                    if p.random()<.205 and x>0:
                        self.bay(u,s*offset,23.15,True)
                    else:
                        self.green(u,s*offset,pitch-p.uniform(3.6,10.1),3.59 if x<0 else 6.94)
        for x in (-746.,-830.,221.77,109.9):
            bottom=511 if x==109.9 else -48
            self.frame(x,bottom,pi*.5)
            for start in range(20,818-bottom,32):
                self.green(start,p.uniform(-.53,.53),p.uniform(20.55,29.26),p.uniform(4.81,6.35))
        self.frame(0,0,0)
        for x in (-651,-513,-375,-237,-99,39):
            self.flat(x,829.85,136.18,5.9,-.029,p.choice(self.lane))
            for j in range(4):
                xx=x+34*(j-1.5)
                if p.random()<.27:self.bay(xx,837.41,28)
                else:self.green(xx,837.41,28,7.86)
        for x in range(-681,181,39):
            self.green(x,880.,32.4,8.36)
        for x in (-240,-181,-122,-63,-4,55,114,252,311,370,429,488):
            for y in (-105.,-152.,-208.,-264.):
                w=p.uniform(35.6,49.4)
                self.flat(x,y-5.39,58.78,3.87,-.032,p.choice(self.lane))
                if p.random()<.23:self.bay(x,y,w)
                else:self.green(x,y,w,6.06)
        self.streets.get()
        self.parking.get()

def create():
    c=group('19 | 学院南路之外 • 街区')
    mid=group('周边居民区 • 近区',c);far=group('北京天际线 • 远区',c)
    # Unlinked prototypes share the BLAS across hundreds of city blocks.
    tm=[model(i,i%3) for i in range(24)]
    town=Estates(group('外部住区 / 屋面与林荫院落',c),tm)
    aged=stone('城市 • 混凝土','8c8a82',.815,.178,.63,.006)
    tar=stone('城市 • 沥青','515254',.86,.22,.38,.003)
    base=Geo('外围路网 | 海淀街道',c)
    base.box(-220,250,-.19,4400,4150,.06,tar)
    proto=[bpy.data.collections.get('BNU • '+k) for k in ['broad_far','maple_far','cedar_far']]
    # Buildings are regularly grouped inside each block. Setbacks, heights and groupings vary.
    zones=0
    for i in range(-10,10):
        for j in range(-10,11):
            x=-260+181*i;y=368+174*j
            if abs(x+230)>1650 or abs(y-335)>1650:continue
            if -717<x<209 and -132<y<844:continue
            if -765<x<-248 and -353<y<-110:continue
            if i==2 and j in (0,1,2):continue
            if -309<y<-149 and -245<x<242:continue
            if j==3 and i==2:continue
            low=max(abs(x+260),abs(y-310))>1140
            zones+=1
            w=rr(146,168);d=rr(147,157)
            a=rr(-.043,.043);C=cos(a);S=sin(a)
            def P(u,v):return x+u*C-v*S,y+v*C+u*S
            base.box(x,y,-.117,w,d,.114,town.p.choice(town.slab),a)
            side=R.choice((0,0,1,2,4)) if not low else R.randrange(6)
            if R.random()<.235:side=R.choice((2,3,5))
            if R.random()<.067:
                town.block(x,y,a,w,d,[],low)
                continue
            rows=[]
            for b in range(R.choice([3,4])):
                row=[];rows.append(row)
                ci=R.randrange(4)*6+side
                ob,sx,sy=tm[ci]
                line=d*(b/4.-.35)
                along=2 if sx>45 else 3
                scale=rr(.87,1.12)
                h=rr(.81,1.17)
                for t in range(along):
                    if R.random()<.168:continue
                    u=w*((t+.5)/along-.5)+rr(-2,2);v=line+rr(-2,2)
                    p,q=P(u,v)
                    if (-849<p<332 and -99<q<895) or (-686<p<-264 and -285<q<0):continue
                    row.append((u,v,sx if low else sx*scale,sy if low else sy*scale))
                    if low:
                        base.box(p,q,16*h-1,sx,sy,32*h,aged,a)
                        base.box(p,q,32*h-1,sx+.4,sy+.3,.65,town.p.choice(roof_palette()[:4]),a)
                        if town.p.random()<.72:
                            xx,yy=P(u+town.p.uniform(-.31,.31)*sx,v+town.p.uniform(-.19,.19)*sy)
                            base.box(xx,yy,32*h+.09,town.p.uniform(3.44,8.69),town.p.uniform(3.21,6.29),
                                     town.p.uniform(1.75,2.33),town.p.choice(roof_palette()),a)
                    else:town.building(mid if abs(i)<5 and abs(j)<5 else far,'城市 • 组团',ob,p,q,-.09,(scale,scale,h),a)
                    if abs(i)<6 and abs(j)<6:
                        for l in range(3):
                            u0,v0=P(u+(l-1)*sx*.317,v+sy*.5+rr(4,6))
                            if proto[0]:
                                tree,ts,turn=R.choice(proto),rr(.71,1.816),rr(-pi,pi)
                                if abs(v0+76)>19.6 and abs(u0+728)>15 and abs(u0-193)>22:
                                    place(mid,'城市行道树',tree,u0,v0,-.05,ts,turn)
            town.block(x,y,a,w,d,rows,low)
    # Close the broken boundary against the campus, leaving the Xueyuan and Xinjiekou carriageways clear.
    for s,y in enumerate((-130,-180,-235)):
        for j in range(12):
            x=-239+65*j
            if x<-190 and y<-192:continue
            k=R.choice((0,1,2,4,5,6,7,9,10,12,14,16,19,23))
            ob,w,d=tm[k]
            town.building(mid,'学院南路南侧',ob,x,y,-.089,(.86,1.,rr(.57,.98)),.03)
    for x in (-765,-809,244,302):
        for y in range(-72,826,79):
            ob,w,d=R.choice(tm)
            town.building(mid,'海淀 | 近街',ob,x,y,-.14,(rr(.78,1.06),1.,rr(.51,1.21)),pi*.5)
    for i,x in enumerate(range(-702,189,64)):
        town.building(mid,'社区北侧',R.choice(tm)[0],x,857,-.11,(.88,1.,rr(.54,1.)),0.)
    for x in (127,161):
        for y in range(530,824,64):
            town.building(mid,'社区东北',R.choice(tm)[0],x,y,-.12,(.79,.82,.68),pi*.5)
    town.adjoining()
    print('BEYOND',zones,len(mid.objects),len(far.objects),flush=True)
    base.get()
