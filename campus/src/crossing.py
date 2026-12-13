"""Walking students, moving vehicles and bicycle bays. Placements are fixed in world space."""
from base import *
R=random.Random(1952);rr=R.uniform
def glide(o,velocity,origin,loop=False):
    start=o.location.copy()
    for t in (-2,1443):
        o.location=start+velocity*((t-origin)/24)
        o.keyframe_insert('location',frame=t)
    for f in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for p in f.keyframe_points:p.interpolation='LINEAR'
def walkers(c):
    people={k:(bpy.data.collections['BNU • Walker • '+k],v) for k,v in [('navy',1.344),('stone',1.386),('sage',1.159)]}
    def person(x,y,a,key=None,ref=721,z=-.015,scale=1):
        key=key or R.choice(list(people.keys()))
        col,v=people[key];o=place(c,'同学 • '+key,col,x,y,z,scale,a)
        glide(o,Vector((-sin(a),cos(a),0))*(v*scale),ref)
    # Cross-campus movement follows the actual central paths, with no actors hidden at cuts.
    for x,y,l,turn in [(-191.2,275,339,0),(-61.46,240,118,0),(61.08,226,100,0),(-350.41,118,101,0),(-425,206,186,pi/2),(-416,80,193,pi/2),(-107,357,183,pi/2),(-571,537,127,pi/2),(-622,350,104,0),(-498.45,339,157,0),(-410,787,121,pi/2),(-244,206,35,pi/2),(-125,236,26,pi/2)]:
        for i in range(max(2,round(l/16))):
            dy=rr(-l/2,l/2);dx=rr(-1.9,1.9)
            if x==-191.2:dx=(-3.862 if dx<0 else 2.283)+.164*dx
            a=turn+pi*(dx>0);ox=x+dx*cos(turn)-dy*sin(turn);oy=y+dy*cos(turn)+dx*sin(turn)
            person(ox,oy,a,scale=rr(.932,1.065))
            if R.random()<.3:
                person(ox+.796*cos(a)-.24*sin(a),oy+.796*sin(a)+.24*cos(a),a,scale=rr(.93,1.))
    # A pair crossing the transverse quadrangle at the third cue.
    def court(x,y,key,s,ref):
        col,v=people[key]
        o=place(c,'旧院过道 | '+key,col,x,y,.078,s,-pi/2)
        # The centre stone disk sits 7cm proud of the perimeter. Enter through the passage between wings.
        # Stay in the east-west passage, turn north before the east facade and leave at the alley.
        end=x+v*s*(1440-ref)/24
        def path(a):
            x=a
            if x<-310:return -310, y-(-310-x),0.
            if x>=-248.4:
                return -248.4,y-x-248.4,pi
            return x,y,-pi/2
        for f in list(range(1,1440,4))+[1440]:
            px,py,a=path(x+v*s*(f-ref)/24)
            o.location=(px,py,.107 if abs(px+278)<4.9 and abs(py-135)<4.6 else .016)
            o.rotation_euler.z=a
            o.keyframe_insert('location',frame=f)
            o.keyframe_insert('rotation_euler',frame=f)
        for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for p in fc.keyframe_points:p.interpolation='LINEAR'
    court(-291.4,159.86,'navy',.968,645);court(-292.5,158.78,'sage',.943,645)
    # Cross the library forecourt on the path just outside the entrance.
    for x,y,k,s in [(-6.4,312.1,'navy',.98),(-7.58,312.76,'stone',1.018),(15.32,312.06,'sage',.948)]:
        person(x,y,-pi*.5 if x<0 else pi*.5,k,456,.017,s)
    for s in (-1,1):
        for y in (191,267,313):
            for j in range(2):
                key='row_a' if j else 'row_b'
                col=bpy.data.collections.get('BNU • Bicycle bay • '+key)
                if col:place(c,'车棚 • '+key,col,s*(55.07 if y>150 else 54.34),y+j*5,-.014 if y>150 else 0,.945,pi*.5*s)
    for x,y,a in [(-292,73,.0),(-263,190,0.),(-229,190,0.),(-398,179,0),(-352,225,pi/2),(-217,300,pi/2),(-216.26,249,pi/2),(-202,442,pi/2),(-343,353,pi/2),(-365,395,pi/2),(-627,305,pi/2),(-529,87,0.),(-511,212,0.),(-408,212,0.)]:
        for j in range(3):
            col=bpy.data.collections.get('BNU • Bicycle bay • '+('row_a' if j%2 else 'row_b'))
            if col:place(c,'自行车 | 成组停放',col,x+(j-1)*6.83*cos(a),y+(j-1)*6.83*sin(a),-.014,.95,a)
def traffic(c):
    from motorcar import cars as buildcars
    cars=buildcars()
    for x,y,k,indices,angle in [(-56.34,-6.66,16,[1,2,5,9,14],0),(56.38,1.49,12,[1,4,7,9],pi),
                  (-205.98,218,33,[0,2,3,4,5,6,9,10,11,14,20,24,25,26,28,30],pi)]:
        for i in indices:
            a=angle+rr(-.037,.037)+(pi if R.random()<.31 else 0)
            place(c,'路边停放',R.choice(cars),x+rr(-.16,.16),y+(i+.5)*2.555+rr(-.096,.096),-.016,rr(.962,1.019),a)
    for x,y in [(-5,446),(-8,446),(-17,446),(-20,446),(-27,446),(-30,446),(60,392.86),(63,392.86),(69,392.86)]:
        place(c,'乐育里巷',R.choice(cars),x,y,-.014,rr(.94,1.032),pi*.5+rr(-.043,.043))
    for i,(x,y,a,l) in enumerate(((-280,-76,0,1420),(193,379,pi/2,1170),(-728,345,pi/2,915))):
        for s in (-1,1):
            for j in range(2):
                speed=s*(7.41+j*2.36)
                for k in range(15):
                    u=rr(-14,14)+(k-7)*l/15
                    offset=s*(2.2+3.66*j)
                    p=x+u*cos(a)+offset*sin(a);q=y+u*sin(a)-offset*cos(a)
                    ob=place(c,'外街通行',R.choice(cars),p,q,-.016,rr(.905,1.08),a+(pi if s<0 else 0))
                    glide(ob,Vector((cos(a),sin(a),0))*speed,721)
def create():
    c=group('20 | 校园人流和街道交通')
    walkers(c);traffic(c)
