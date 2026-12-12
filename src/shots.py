"""Nine real lenses in a continuous surveyable set, 24 fps. Time is in seconds."""
from base import *
from plaza import MX,MY,FY
# duration, label, horizontal lens mm, T-stop, position spline, target spline, focus correction, shift
SHOTS=[
 (7,'南门 • 见山',24,5.6,
   [(.0,-52.4,1.42),(.0,-45.55,2.91),(.0,-34.8,5.47)],
   [(0,84,13.95),(0,90,15.4)], 0,.023),
 (8,'广场西侧 • 金声',20.8,3.5,
   [(-26.72,8.03,1.49),(-27.39,10.87,1.13),(-29.12,14.44,1.03)],
   [(MX,MY+.52,6.09),(MX,MY-.2,5.8)],-1.45,.013),
 (6,'铎身 • 篆文与回纹',43.5,2.4,
   [(-36.4,8.72,6.04),(-36.6,10.64,6.42),(-36.96,13.51,7.91)],
   [(MX+1.83,MY-.05,7.48),(MX+1.62,MY+.05,9.06)],0,0),
 (7,'掠影 • 檐与铎',22.5,4.,
   [(-38.81,-10.26,1.66),(-40.98,-10.71,2.54),(-43.16,-10.99,4.16)],
   [(MX+5.6,MY+5.16,6.22),(MX+6.82,MY+4.85,6.92)],-3.5,.03),
 (6,'题铭 • 北望',27.3,3.45,
   [(-55.28,2.69,7.18),(-57.21,8.82,8.85),(-56.45,14.59,9.12)],
   [(MX-1.67,MY,8.31),(MX-1.47,MY,8.45)],0,.0),
 (5,'东风 • 旗影',67,3.8,
   [(-3.27,12.81,11.1),(-.4,13.93,12.91),(2.67,15.02,14.7)],
   [(1.34,FY,16.22),(1.25,FY,16.42)],0,0),
 (7,'前主楼 • 广厦',22.25,6.3,
   [(-18.85,43.31,2.11),(-10.36,46.83,2.79),(-2.1,50.34,4.05)],
   [(0,114,16.82),(0,113,17.88)],0,.052),
 (6,'采光顶 • 悬庭',20,5.6,
   [(-21.1,85.03,3.14),(-16.24,92.1,3.96),(-9.93,101.4,5.23)],
   [(-3.3,112,20.1),(4.94,114.22,26.57)],0,0),
 (8,'京师广场 • 归轴',19.4,6.3,
   [(18.6,-24.5,19.35),(9.15,-35.24,30.3),(0.21,-47.41,39.95)],
   [(-8.15,53,14.41),(-5.17,58,15.1),(0,64,18.44)],0,.03)
]
def curve(arr,t):
    vec=[Vector(v) for v in arr]
    while len(vec)>1:
        vec=[v+(w-v)*t for v,w in zip(vec,vec[1:])]
    return vec[0]
def pose(j,t):
    sec,txt,lens,f,xyz,aim,offset,shift=SHOTS[j]
    u=.59*t+.41*(3*t*t-2*t*t*t)
    p=curve(xyz,u);v=curve(aim,u)
    p+=Vector((.006*sin(t*4.9+j),.003*sin(t*6.1),.006*cos(5.2*t+j)))
    q=(v-p).to_track_quat('-Z','Y')
    return p,q,(v-p).length+offset
def create():
    c=group('09 | 摄影 • 九机位')
    begin=1;first=None
    for j,(sec,txt,lens,f,xyz,aim,offset,shift) in enumerate(SHOTS):
        tag='%02d  %s'%(j+1,txt)
        d=bpy.data.cameras.new(tag);d.lens=lens;d.sensor_width=36
        d.shift_y=shift;d.clip_start=.09;d.clip_end=1550
        d.dof.use_dof=True;d.dof.aperture_fstop=f;d.dof.aperture_blades=9
        cam=add(tag,d,c);cam.rotation_mode='QUATERNION'
        cam['in']=begin;cam['out']=begin+24*sec-1
        marker=S.timeline_markers.new(tag,frame=begin);marker.camera=cam
        if not first:first=cam
        prev=None
        for k in range(-2,sec*24+2):
            t=k/(sec*24-1)
            p,q,focus=pose(j,t)
            if prev is not None and prev.dot(q)<0:q.negate()
            prev=q
            cam.location=p;cam.rotation_quaternion=q
            d.dof.focus_distance=focus
            cam.keyframe_insert('location',frame=begin+k)
            cam.keyframe_insert('rotation_quaternion',frame=begin+k)
            d.dof.keyframe_insert('focus_distance',frame=begin+k)
        begin+=sec*24
    S.camera=first
    assert begin==1441
