"""Small planting beds along the west promenade. Coordinates in metres."""
from base import Geo, cos, flat, mix, node, random, seti, sin, tau
import wind

# Centre Y and mean number of grass tufts per metre of kerb.
BEDS={7.2:57,15.9:43,24.8:29,33.4:22,52.3:14,61.3:11,70.3:9}

def shape(obj,row,side,species):
    # The western conifers have been planted by this stage. Read their real
    # root positions, including the random offset applied during planting.
    if row==0 and side==0:_root_cover()
    # Keep the original plant stock and its animation. Stagger the crowns and
    # pull the southern pair away from the walkway between two tree squares.
    x,y,width,depth,height=(
        ((-28.43,23.23,1.28,.91,.76),(-31.25,24.61,1.05,.90,.89)),
        ((-29.63,34.51,.91,.81,1.01),(-31.28,34.05,1.15,1.02,.72)),
        ((-28.17,51.44,1.01,1.07,.88),(-31.16,53.02,1.23,.85,.70)),
        ((-29.66,62.48,.91,1.08,.78),(-31.41,62.06,1.09,.97,1.04)),
        ((-28.72,71.49,1.17,.89,.82),(-31.55,69.54,.93,.84,.97)),
        ((-28.29,78.16,1.09,.93,.93),(-31.09,79.44,1.21,1.01,.77)),
    )[row][side]
    obj.location=(x,y,.042)
    if species!='shrub':
        width*=.82
        depth*=.81
        height*=.77
    obj.scale=(obj.scale.x*width,obj.scale.y*depth,obj.scale.z*height)

def _material(source):
    # A dedicated copy keeps the other greens on their original shader.
    m=source.copy()
    m.name='西廊 • 修剪草甸'
    t=m.node_tree
    p=t.nodes['Principled BSDF']
    old=p.inputs['Base Color'].links[0].from_socket
    attr=node(t,'ShaderNodeAttribute',-355,648,attribute_name='GrassTint')
    tint=mix(t,old,attr.outputs['Color'],1.,'MULTIPLY',x=-56,y=482)
    seti(t,p,'Base Color',tint)
    return m

def _axis(half):
    # Extra samples in the first 20 cm where the mower turns.
    positive=[(half-.33)*j/10 for j in range(1,11)]+[half-.169,half-.097,half]
    return [-a for a in reversed(positive)]+[0.]+positive

def _spray(g,r,x,y,h,angle,mat,count):
    # The centre stands up while the longest leaves curl over the kerb.
    for j in range(count):
        a=angle+r.uniform(-1.54,1.54)
        vx,vy=cos(a),sin(a)
        w=r.uniform(.004,.011)
        bx=x+r.uniform(-.013,.013)
        by=y+r.uniform(-.013,.013)
        length=h*r.uniform(.63,1.19)
        reach=length*r.uniform(.36,1.23)
        kx,ky=bx+vx*reach*.31,by+vy*reach*.31
        wx,wy=-vy*w,vx*w
        g.mesh([(bx-wx,by-wy,0),(bx+wx,by+wy,0),
                (kx+wx*.78,ky+wy*.78,length*.79),
                (kx-wx*.78,ky-wy*.78,length*.79),
                (bx+vx*reach,by+vy*reach,length-.37*reach)],
               [(0,1,2,3),(3,2,4)],mat)

def _crumb(g,r,x,y,z,size,mat):
    a=r.random()*tau
    # Sink the lower rim into the uneven turf or the flush stone surface.
    bottom=.038 if z<.06 else z-.002
    ring=[(x+size*cos(a+i*tau/5),y+.69*size*sin(a+i*tau/5),bottom)
          for i in range(5)]
    g.mesh(ring+[(x+.15*size,y,z+size*r.uniform(.21,.46))],
           [(j,(j+1)%5,5) for j in range(5)],mat,True)

def _root_cover():
    from base import bpy
    trees=bpy.data.collections.get('广场松柏 • 近景')
    if not trees:return
    group=bpy.data.objects['西廊 • 草皮与修剪带'].users_collection[0]
    browns=[bpy.data.materials['西廊 • 土屑'],bpy.data.materials['西廊 • 暖色草尖']]
    leaves=[flat('西廊 • 林下 '+s,s,.85) for s in ('4e5b27','6a7735','849040','9a8e48')]
    r=random.Random(168442)
    litter=Geo('松柏 • 根际碎屑',group)
    for tree in list(trees.objects):
        x,y,z=tree.location
        if not (-32<x<-28 and 4<y<19 and tree.name.startswith(('pine_near','cypress'))):continue
        cy=min(BEDS,key=lambda b:abs(b-y))
        tufts=Geo('松柏 • 林下长草',group)
        for j in range(145):
            a=r.random()*tau
            dist=r.uniform(.23,.78+.13*sin(a*3))
            dx,dy=dist*cos(a),dist*sin(a)
            if abs(y+dy-cy)>2.94:continue
            if j<74:
                _spray(tufts,r,dx,dy,r.uniform(.10,.235),a,r.choice(leaves),7)
            elif dist<.71:
                _crumb(litter,r,x+dx,y+dy,.047,r.uniform(.025,.098),r.choice(browns))
        obj=tufts.get()
        if obj is None:continue
        obj.location=(x,y,.038)
        wind.deform(obj,'grass',.231,1.65,y,819)
    litter.get()

def create(collection,turf,greens):
    r=random.Random(116052)
    u=r.uniform
    m=_material(turf)
    straw=flat('西廊 • 暖色草尖','b39d5a',.86)
    fresh=flat('西廊 • 新茬','9eb654',.82)
    soil=flat('西廊 • 土屑','66533b',.89)
    dry=flat('西廊 • 干草','c0aa6e',.88)
    crumbs=Geo('西廊 • 石缝与碎土',collection)
    scatter=random.Random(62016)
    ground=Geo('西廊 • 草皮与修剪带',collection)
    colors=[]
    xs,ys=_axis(3.2),_axis(3.05)
    n=len(xs)
    faces=[(i,i+1,i+1+n,i+n) for j in range(len(ys)-1)
           for i in range(j*n,j*n+n-1)]
    for index,(cy,density) in enumerate(BEDS.items()):
        bed=[]
        phase=u(0,tau)
        for b in ys:
            for a in xs:
                x,y=a-30,b+cy
                gap=min(3.2-abs(a),3.05-abs(b))
                patch=.49*sin(2.5*a+b+phase)+.33*cos(4.3*b-a)+u(-.28,.28)
                wear=max(0.,1.-gap/(.36+.19*patch))
                cut=sin(4.84*a+.23*b+.13*sin(b*1.87)+phase)
                broad=sin(1.48*a-.87*b+phase)*cos(b*1.69+phase)
                light=1.12+.142*cut+.26*patch+.32*broad
                colors.append((max(.31,light+.33*patch+.56*wear),
                               max(.28,light-.32*wear),
                               max(.24,light-.27*patch-.36*wear),1.))
                bed.append((x,y,.046+.003*patch+.0015*cut-.002*wear))
        ground.mesh(bed,faces,m,True)
        blades=Geo('西廊 • 路缘草簇 %02d'%(index+1),collection)
        # Shallow scallops of clipped grass, with stray tips leaning across
        # the granite. Keep the blades in local space for the shared wind rig.
        for edge,(tx,ty,half,depth) in enumerate(((1,0,3.2,3.05),(0,1,3.05,3.2),
                                  (-1,0,3.2,3.05),(0,-1,3.05,3.2))):
            # Irregular high spots where the trimmer missed the corners.
            # The nearest beds have a few extra drifts against the path.
            if index<4:
                v=scatter.uniform
                count=(7,3,5,8)[edge] if index<2 else 3
                for j in range(count):
                    center=half-.24 if j==0 else v(-half+.36,half-.36)
                    h=v(.135,.265)
                    pale=scatter.random()<.26
                    for k in range(scatter.randint(4,9)):
                        s=center+v(-.137,.137)
                        d=depth-v(.096,.205)
                        mat=scatter.choice((straw,greens[1],dry) if pale else (fresh,*greens))
                        _spray(blades,scatter,tx*s+ty*d,ty*s-tx*d,
                               h*(1.-2.62*abs(s-center)),edge*tau/4-tau/4,mat,8)
                # Centre each little spill on an actual joint in the kerb.
                for j in range(1,6):
                    if scatter.random()<.5:continue
                    s0=half*(j/3-1)
                    for _ in range(scatter.randint(3,8)):
                        s=s0+v(-.086,.086)
                        d=depth-v(-.047,.056)
                        _crumb(crumbs,scatter,tx*s+ty*d-30,ty*s-tx*d+cy,
                               .066,v(.009,.032),scatter.choice((soil,soil,straw)))
            for _ in range(round(2*half*density)):
                s=u(-half+.106,half-.106)
                clump=.55+.23*sin(s*4.8+phase)+.21*cos(s*9.3+ty)
                if r.random()>.60+.48*clump:continue
                d=depth-.101-r.random()**2*(.16+.28*clump)
                x=tx*s+ty*d
                y=ty*s-tx*d
                h=u(.045,.112)*(.61+.84*clump)
                shade=r.choice(greens)
                for j in range(6):
                    bx=x+u(-.021,.021)
                    by=y+u(-.021,.021)
                    angle=2.4*j+u(-.54,.54)
                    dx,dy=cos(angle),sin(angle)
                    height=h*u(.63,1.27)
                    lean=height*u(.21,.89)
                    w=u(.0032,.007)
                    p=(bx-dy*w,by+dx*w,0.)
                    q=(bx+dy*w,by-dx*w,0.)
                    tip=(bx+lean*dx,by+lean*dy,height)
                    hue=r.random()
                    mat=straw if hue<.065 else fresh if hue<.23 else shade
                    if j:
                        blades.poly([p,q,tip],mat)
                    else:
                        k=(bx+.19*lean*dx,by+.19*lean*dy,height*.71)
                        blades.mesh([p,q,(k[0]+dy*w*.65,k[1]-dx*w*.65,k[2]),
                                     (k[0]-dy*w*.65,k[1]+dx*w*.65,k[2]),tip],
                                    [(0,1,2,3),(3,2,4)],mat)
        obj=blades.get()
        obj.location=(-30,cy,.039)
        wind.deform(obj,'grass',.198,8.,phase,index+311)
    crumbs.get()
    mesh=ground.get().data
    attr=mesh.color_attributes.new(name='GrassTint',type='FLOAT_COLOR',domain='POINT')
    attr.data.foreach_set('color',[value for col in colors for value in col])
    mesh.update()
