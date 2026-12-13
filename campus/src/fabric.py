"""Every elevation is built. No facades from photographs. Roofs include directional details."""
from base import *
from districts import SHAPES
from functools import lru_cache
R=random.Random(4197)
rr=R.uniform
@lru_cache(None)
def materials():
    walls={k:stone('时代分层 | '+k,h,.72,3.2,.57,.008) for k,h in dict(B='995845',W='d2cbb7',S='88898a',L='bdb09c',U='aaaeb1',P='b47a6a').items()}
    roof=stone('沥青防水层 • 补丁','807e76',.8,1.7,.48,.007)
    metal=flat('泛水 • 氧化锌','adb0ac',.39,.61)
    tile=stone('筒瓦 • 砖红','955342',.72,9,.52,.005)
    slate=stone('筒瓦 • 青灰','50575a',.69,9.4,.51,.005)
    trim=stone('水泥线脚','d6d0be',.68,21,.38)
    edge=flat('窗框','636363',.42,.44)
    base=stone('墙裙','787068',.78,23,.38)
    ac=flat('空调外机','b7b7aa',.4,.26)
    black=flat('通风孔','3b3c3e',.75,.05)
    glass=[flat('窗后阴影 %02d'%i,q,.105+i*.021,.39+.03*(i%4)) for i,q in enumerate(['303e44','2b3438','4c575e','253438','33474f','455963','283438','46505a','778489','766d5b'])]
    return walls,roof,metal,tile,slate,trim,edge,base,ac,black,glass
def panel(g,x,y,z,w,h,m):
    g.poly([(x-w*.5,y,z-h*.5),(x+w*.5,y,z-h*.5),(x+w*.5,y,z+h*.5),(x-w*.5,y,z+h*.5)],m)

@lru_cache(None)
def roof_palette():
    # New felt, older mineral membranes, cement screed and oxidised metal.
    return [stone('平屋面 / '+str(i),h,.73 if i<4 else .55,
                  .59 if i<4 else 4.37,.44,.004) for i,h in
            enumerate(('726f68','85857b','666966','9e988b','71787a','777066','aaaba0'))]

def services(g,w,d,z,seed,wall,stock=None):
    """Independent, metre-scale roof construction. Existing footprints are unchanged."""
    p=random.Random(865993+seed*311)
    u=p.uniform
    _,_,metal,_,_,trim,edge,base,ac,dark,_=materials()
    finishes=roof_palette()
    urban=stock is None
    typ=p.randrange(7)
    sub=finishes[p.randrange(4)]
    # Local patches and laps, confined to the area inside parapet flashings.
    def mat_patch(cx,cy,wide,deep,level,mt):
        g.poly([(cx+i*wide,cy+j*deep,level) for i,j in
                ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],mt)
    pad=.98
    for i in range(p.randrange(3,7)):
        dx=u(.061,.261)*w; dy=u(.102,.314)*d
        cx=u(-1,1)*max(0.,(w-dx)*.5-pad)
        cy=u(-1,1)*max(0.,(d-dy)*.5-pad)
        mat_patch(cx,cy,dx,dy,z+.009+.007*i,p.choice(finishes[:4]))
    if typ in (1,2,5,6):
        yy=p.choice((-1,1))*.271*d
        mat_patch(0,yy,w-2.13,1.23,z+.061,p.choice((ac,finishes[3],base)))
        for i in range(int((w-2.1)/3.91)):
            mat_patch(-w*.5+2.78+i*3.91,yy,.052,1.23,z+.069,edge)
    if typ in (0,2,4):
        # The long lap lines follow the direction of the stock rolls.
        for i in range(1,int(d/1.35)):
            y=i*1.35-d*.5
            mat_patch(0,y,w-1.29,.08,z+.052,edge)
    n=max(1,round(w/p.choice((24.,31.,41.,48.))))
    if typ==0 and w<62:n=1
    if urban and w<=33:n=1
    if w<13 or d<9:n=1
    side=p.choice((-1,1))
    for j in range(n):
        x=(j+.5-n*.5)*w/n
        if urban:
            sx,e,count,mast=u(4.24,7.22),u(1.56,2.58),p.randint(1,4),u(1.4,3.82)
        else:
            sx,e,count,mast=stock[j%len(stock)]
            e=max(1.37,e-.21)
        sx=min(w/n*.54,sx*(1.49 if typ in (0,5) else 1.))
        sy=min(d*.327,u(3.16,6.23))
        x+=u(-.47,.47)*(w/n-sx-2.8)*.82
        y=d*side*u(.025,.17)
        cap=p.choice((finishes[0],finishes[3],finishes[4],finishes[6],sub))
        if typ==4 and j==0:
            e*=.54
        if typ==3 and j%2==0:
            e*=.67
        g.box(x,y,z+e*.5,sx,sy,e,p.choice((wall,base,sub)))
        g.box(x,y,z+e+.084,sx+.273,sy+.31,.207,cap)
        g.box(x,y-sy*.5-.034,z+.47*e,.66*sx,.094,min(.78,.48*e),edge)
        if not urban:
            for k in range(3):
                g.box(x,y-sy*.5-.103,z+.47*e+.143*(k-1),.68*sx,.11,.034,metal)
        if mast and p.random()<.39:
            g.rod((x,y,z+e+.14),(x,y,z+e+.21+mast),.078,metal,5)
        if typ in (1,3,6):
            # Short paired extract ducts, horizontal duct run and capped risers.
            for k in range(2):
                a=x+sx*(k-.5)*.48
                g.box(a,y,z+e+.45,.68,.69,.57,edge)
                g.box(a,y,z+e+.76,.81,.86,.153,metal)
        yy=-side*min(d*.29,d*.5-1.29)
        if typ in (1,4,5):
            for k in range(count):
                xx=x+(k-(count-1)*.5)*1.57
                if abs(xx)>w*.5-1.11:continue
                g.box(xx,yy,z+.44,1.25,1.28,.87,ac)
                g.rod((xx,yy,z+.868),(xx,yy,z+.936),.453,dark,8)
            g.box(x,(y+yy)*.5,z+.206,.57,abs(y-yy),.393,metal)
        elif typ==6:
            # A tilted bank of dark collector glazing with a silver top rail.
            units=max(1,min(5,int((w/n-4.)/2.31)))
            for k in range(units):
                xx=x+2.31*(k-(units-1)*.5)
                if abs(xx)>w*.5-1.82:continue
                g.box(xx,yy+.59,z+.46,2.16,.17,.901,edge)
                g.poly([(xx-1.085,yy-.828,z+.115),(xx+1.085,yy-.828,z+.115),
                        (xx+1.085,yy+.63,z+.966),(xx-1.085,yy+.63,z+.966)],dark)
                g.box(xx,yy+.67,z+1.015,2.19,.269,.238,metal)
        elif typ==0:
            g.box(x,yy,z+.29,sx,.93,.566,edge)
            g.box(x,yy,z+.64,sx+.22,1.11,.163,cap)
    # The sewer vents and outlets belong to shafts, not a regular marker grid.
    for j in range(p.randrange(2,5)):
        x=u(-.426,.426)*w
        y=p.choice((-1,1))*(d*.5-1.31)
        h=u(.43,1.17)
        g.box(x,y,z+h*.5,.46,.49,h,p.choice((metal,sub,edge)))
        g.box(x,y,z+h+.046,.62,.65,.115,base)

def roof_tiles(g,w,d,h,cap,tile,trim,step=.53,rise=None,hero=False):
    # Hipped grey/red roofs. Tile seams are genuine ribs running from ridge to gutter.
    if rise is None:rise=min(4.3,.23*d)
    lo=h+.16
    top=lo+rise
    u=w*.5+.47;v=d*.5+.47
    q=max(.6,u-v*.84)
    g.box(0,0,h,w+1,d+1,.34,trim)
    g.box(0,0,h-.29,w+.55,d+.55,.16,trim)
    g.box(0,0,top,.15+q*2,.28,.29,cap)
    for side in [-1,1]:
        p=[(-u,side*v,lo),(u,side*v,lo),(q,0,top),(-q,0,top)]
        g.poly(p if side<0 else p[::-1],tile)
        end=[(side*u,-v,lo),(side*u,v,lo),(side*q,0,top)]
        g.poly(end if side>0 else end[::-1],tile)
        for k in (-1,1):
            g.rod((side*q,0,top+.065),(side*u,k*v,lo+.072),.115,cap,7)
        count=round(2*u/step)
        for j in range(count):
            x=(j+.5)*2*u/count-u;t=min(1.,(u-abs(x))/(u-q))
            a=(x,side*v,lo+.03);b=(x,side*v*(1-t),lo+t*rise+.03)
            if hero:g.rod(a,b,.052,cap,6)
            else:g.poly([(x-.021,a[1],a[2]),(x+.021,a[1],a[2]),(x+.021,b[1],b[2]),(x-.021,b[1],b[2])],cap)
        if hero:
            for j in range(int(2*v/step)):
                y=-v+step*(.5+j)
                t=1-abs(y/v)
                g.rod((u*side,y,lo+.02),((u-t*(u-q))*side,y,lo+t*rise+.02),.045,cap,5)
def block(c,row,index):
    name,x,y,width,depth,f,k,style=row
    walls,roof,metal,tile,slate,trim,edge,base,ac,black,glass=materials()
    mat=walls[k]
    g=Geo(name,c)
    orient=0 if width>=depth else pi/2
    w,d=max(width,depth),min(width,depth)
    root=Matrix.Translation((x,y,0))@Matrix.Rotation(orient,4,'Z')
    g.tf=root
    floor_h=(3.18 if f>7 or '学' in name and '楼' in name else 3.49)+.025*cos(index*11)
    h=f*floor_h+.55
    g.box(0,0,h*.5-.08,w,d,h+.14,mat)
    g.box(0,0,.46,w+.18,d+.18,1.01,base)
    g.box(0,0,0,w+3.7,d+3.7,.041,base)
    # Plinth, material transitions and balconies.
    g.box(0,0,3.7,w+.29,d+.29,.241,trim)
    if k in ('B','P','U') and f>3:
        g.box(0,0,h-3.58,w+.24,d+.24,.19,trim)
        g.box(0,0,h-.58,w+.34,d+.34,.20,trim)
    bldg=f>=5 and w>22
    for side,(a,b) in enumerate([(w,d),(d,w),(w,d),(d,w)]):
        g.tf=root@Matrix.Rotation(side*pi*.5,4,'Z')
        step=3.55 if k!='U' else 3.26
        n=max(1,round((a-2.)/step));step=(a-2.)/n
        y0=-b*.5
        var=R.randrange(2)
        if side%2 and d<22 and index%4!=1:n=2;step=d*.24
        for j in range(n):
            xx=(j-.5*(n-1))*step
            balcony=k in 'ULP' and f>=6 and not side%2 and (j+var)%4==0
            if balcony:g.box(xx,y0-.19,h*.5,step*.92,.44,h-.84,trim if k=='P' else base)
            yy=y0-(.42 if balcony else .017)
            if j%5==3 and side%2==0:
                g.box(xx+step*.5,y0-.062,h*.48,.102,.14,h*.96,metal)
            for i in range(f):
                z=1.99+i*floor_h
                bw=min(step*.64,2.87);bh=floor_h*(.53 if not balcony else .61)
                if i==0 and j==n//2 and not side%2:
                    g.box(xx,yy-.19,1.55,bw+.33,.81,3.1,black)
                    g.box(xx,yy-.715,1.04,bw+.85,1.42,.141,trim)
                    g.box(xx,yy-1.,.14,bw+1.44,2.04,.22,base)
                    g.box(xx,yy-.84,3.26,step+1.04,2.56,.232,trim)
                    panel(g,xx,yy-.609,1.53,bw,2.84,glass[1])
                    continue
                # Clear pane, curtain panel, mullion, sill and true projection where occupied.
                panel(g,xx,yy,z,bw,bh,R.choice(glass))
                panel(g,xx,yy-.035,z,.066 if not balcony else .093,bh,edge if j%4 else trim)
                if balcony or k=='B' or (i%3==0 and bldg):
                    panel(g,xx,yy-.046,z+bh*.215,bw,.063,trim)
                    g.poly([(xx-bw*.55,yy,z-bh*.51),(xx-bw*.55,yy-.32,z-bh*.51),(xx+bw*.55,yy-.32,z-bh*.51),(xx+bw*.55,yy,z-bh*.51)],trim)
                if not side%2 and bldg and not balcony and R.random()<.227:
                    ax=xx+step*.37
                    g.box(ax,yy-.282,z-bh*.49,.76,.48,.52,ac)
                    panel(g,ax-.07,yy-.532,z-bh*.49,.44,.374,edge)
                if balcony:
                    g.box(xx,yy-.079,z-bh*.54,bw+.6,.361,.23,trim)
        if bldg and k in ('P','B','U') and not side%2:
            for j in (-1,1):
                g.box(j*(a*.5-.58),y0-.043,h*.51,.56,.17,h*.96,trim)
    g.tf=root
    if style=='plain':
        g.box(0,0,h,w+.49,d+.49,.32,trim)
        g.box(0,0,h+.173,w-.32,d-.32,.135,roof_palette()[(index*7+index//3+3*f)%4])
        for side in (-1,1):
            g.box(0,side*(d*.5-.036),h+.37,w,.232,.62,mat)
            g.box(side*(w*.5-.036),0,h+.37,.232,d,.62,mat)
        stock=[(min(w*.42,rr(3.9,7.1)),rr(1.9,3.1),R.randint(1,4),
                rr(1.8,7.4) if f>7 else 0.) for _ in range(max(1,round(w/32)))]
        services(g,w,d,h+.241,index,mat,stock)
    else:roof_tiles(g,w,d,h,base,tile if style=='red' else slate,trim,.62)
    obj=g.get()
    obj['floors_estimate']=f;obj['fabric']='context | field-approximate exterior'
    obj['center_xy']=[x,y]
def create():
    groups=[group('10 | 学生公寓 • 食堂与学园'),group('11 | 北区 • 教研与生活'),group('12 | 家属区 • 励耘丽泽乐育'),group('13 | 南院 • 科技园')]
    for i,row in enumerate(SHAPES):
        n,x,y,*_=row
        j=3 if y<-91 else 2 if n[:2] in ('励耘','乐育','丽泽') else 0 if n.startswith('学') or (x<-352 and y<415) else 1
        block(groups[j],row,i)
