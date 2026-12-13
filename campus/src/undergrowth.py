"""Small botanical scale cues below the existing mature trees. Call once after planting."""
from base import *

def _turf():
    for name in ('草地 • 斑驳草茬','老院 • 草坪'):
        m=bpy.data.materials.get(name)
        if not m or m.get('meadow_variation'):continue
        t=m.node_tree
        p=t.nodes.get('Principled BSDF')
        old=p.inputs['Base Color'].links[0].from_socket
        p.location=(642,100)
        t.nodes['Material Output'].location=(941,100)
        world=node(t,'ShaderNodeNewGeometry',-932,-1050).outputs['Position']
        n=node(t,'ShaderNodeTexNoise',-670,-947)
        for i,v in [('Vector',world),('Scale',.61),('Detail',5.4),('Roughness',.77),('Distortion',.284)]:seti(t,n,i,v)
        c=node(t,'ShaderNodeValToRGB',-234,-859)
        seti(t,c,0,n.outputs[0])
        ramp=c.color_ramp
        ramp.elements[0].position=.249;ramp.elements[0].color=(.49,.65,.702,1.)
        ramp.elements[1].position=.75;ramp.elements[1].color=(1.76,1.43,1.11,1.)
        ramp.elements.new(.471).color=(.906,.965,1.022,1.)
        ramp.elements.new(.628).color=(1.225,1.097,1.163,1.)
        col=mix(t,old,c.outputs[0],.86,'MULTIPLY',x=261,y=134)
        seti(t,p,'Base Color',col)
        m['meadow_variation']=True

def create():
    if bpy.data.collections.get('19 | 树下与草坪细部'):return
    _turf()
    R=random.Random(1860615);u=R.uniform
    c=group('19 | 树下与草坪细部')
    grass=bpy.data.collections.get('BNU • grass')
    mats=[flat('枯叶 • '+a,a,.79) for a in ('65503b','876847','927342','845843','957449','ab8a4a','6a6b33','79823f','6b6b35')]
    twig=flat('地被 • 枯枝','574632',.83)
    greens=[flat('地被 • 草尖 '+s,s,.77) for s in ('748549','6a773e','536933','92974b','72843f')]
    def bit(g,x,y,z,s=1.):
        a=u(0,tau)
        l=u(.038,.128)*s;w=l*u(.156,.316)
        mid=Vector((x,y,z))
        d=Vector((cos(a),sin(a),0))*l
        n=Vector((-sin(a),cos(a),0))*w
        b=mid+d*.43
        z1=Vector((0,0,u(.002,.013)*s))
        g.mesh([mid,b-n,b+z1,mid+d+z1*1.31,b+n],
               [(0,1,2),(1,3,2),(0,2,4),(2,3,4)],R.choice(mats))
    def clump(g,x,y,z,r):
        for j in range(10):
            ang=j*2.4+u(-.37,.299)
            H=r*u(.45,1.214)
            b=Vector((x+u(-.038,.038),y+u(-.031,.031),z-.004))
            n=Vector((cos(ang),sin(ang),0))*u(.002,.006)
            d=Vector((-sin(ang),cos(ang),0))*H
            k=b+d*.125+Vector((0,0,H*.683))
            end=b+d*u(.413,.95)+Vector((0,0,H))
            g.mesh([b-n,b+n,k+n*.71,k-n*.71,end],[(0,1,2,3),(3,2,4)],R.choice(greens))
    variants=[]
    for j in range(5):
        b=bpy.data.collections.new('树池 • 草茎和落叶 %02d'%j)
        g=Geo('稀疏草茎、翘边叶片与碎枝',b)
        for _ in range(115):
            a=u(0,tau);r=u(.18,.749)
            x=r*cos(a);y=r*sin(a)
            bit(g,x,y,.001)
        for _ in range(16):
            a=u(0,tau);r=u(.339,.685)
            x=r*cos(a);y=r*sin(a)
            clump(g,x,y,0.,u(.052,.137))
        for _ in range(6):
            a=u(0,tau);r=u(.331,.631)
            p=Vector((r*cos(a),r*sin(a),.002))
            q=p+Vector((u(-.149,.15),u(-.146,.13),u(.001,.01)))
            g.rod(p,q,.0038,twig,4,.0018)
            g.rod(p.lerp(q,.63),q+Vector((.053,-.037,.002)),.0019,twig,4,.0006)
        g.get()
        variants.append(b)
    # Existing wells and kerbs define the exact height of the scattered material.
    for o in list(S.objects):
        ref=o.instance_collection
        if ref is None or not ref.name.startswith(('BNU • broad','BNU • maple','BNU • cedar','BNU • pine','BNU • cypress')):continue
        x,y,z=o.location
        well=(abs(abs(x+192.)-5.91)<.086 or abs(x+214.4)<.086) and 58<y<391
        court=abs(x+278.)<29 and abs(y-135)<20.
        plaza=abs(x)<52.9 and -34<y<81 and z>.005
        if not (well or court or plaza):continue
        floor=.0126 if well else (.07874 if court else .0422)
        place(c,'树下 • 林地碎屑',R.choice(variants),x,y,floor,.977 if well else u(1.06,1.33),u(0,tau))
        if grass:
            for j in range(3 if well else 6):
                a=u(0,tau)
                r=u(.269,.574) if well else u(.349,1.15)
                s=u(.352,.646) if well else u(.427,.886)
                place(c,'树下 • 草丛',grass,x+r*cos(a),y+r*sin(a),floor,s,u(-pi,pi))
    g=Geo('老院 • 灌木下层与草屑',c)
    for j in range(1060):
        x=u(2.14,29.94)*R.choice((-1,1));y=u(1.907,20.875)*R.choice((-1,1))
        if x*x+y*y<26:continue
        if j<384:clump(g,-278+x,135+y,.07861,u(.036,.092))
        bit(g,-278+x,135+y,.0791)
    # Patches of rough grass and fallen material are concentrated by the walkway.
    for j in range(2024):
        x=u(2.036,7.98)*R.choice((-1,1));y=u(2.074,20.835)*R.choice((-1,1))
        if x*x+y*y<25.:continue
        clump(g,x-278,y+135,.0789,u(.042,.163))
        if j%3==0:bit(g,x-278,y+135,.0797,u(.7,2.03))
        if j%4==0 and grass:place(c,'院地 • 茅草',grass,x-278,135+y,.07862,u(.41,.684),u(0,tau))
    # A continuous stand of grass follows the shape of the four lawns. Reuse the
    # wind-driven turf, scaled and rotated, leaving room for the round centre walk.
    stand=bpy.data.collections.get('Bent grass | 2 m')
    if stand:
        pr=random.Random(202703)
        for sx in (-1,1):
            for sy in (-1,1):
                for i in range(14):
                    for j in range(10):
                        x=3+i*1.996; y=2.682+j*1.934
                        if x*x+y*y<37.55:continue
                        t=pr.uniform(.62,1.73)*(.83+.18*sin(.33*x+sy*y*.934))
                        place(c,'庭院 • 草皮',stand,-278+sx*x,135+sy*y,.0775,(1.011,.988,t),pr.randrange(4)*pi/2)
                        if i>5:continue
                        for k in range(13):
                            x1=x+pr.uniform(-.884,.884);y1=y+pr.uniform(-.935,.932)
                            place(c,'墙脚 • 麦冬',grass,-278+sx*x1,135+sy*y1,.0792,pr.uniform(.25,.725),pr.uniform(0,tau))
    for j in range(780):
        x=u(-32.89,-27.16);y=R.choice((-32.1,-23.5,7.2,15.9,24.8,33.4))+u(-2.83,2.84)
        if j%4==0:clump(g,x,y,.04221,u(.036,.072))
        bit(g,x,y,.0429)
    g.get()
    return c
