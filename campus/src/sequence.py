"""Twelve photographed spaces and one day condensed to sixty seconds. Blender, 24 fps."""
from pathlib import Path
import bpy,sys,json,csv
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from base import *
import light,garden,runners
def curve(seq,t):
    vec=[Vector(v) for v in seq]
    while len(vec)>1:vec=[v+(w-v)*t for v,w in zip(vec,vec[1:])]
    return vec[0]

# Number of frames, lens, aperture, perspective shift, lens centre, point of interest, lighting cue.
# Sky index, source azimuth from east, direct irradiance, sky exposure multiplier, EV, aerial veil.
CUTS=[
(132,'金声 • 夫子',49.5,2.18,0,[(-35.76,10.98,4.01),(-35.74,12.12,4.34),(-36.11,13.50,4.82)],[(-43.12,10.27,8.24),(-42.96,10.35,8.33)],(2,-30.4,5.58,1.49,.065,.88)),
(144,'京师 • 初心',44,2.63,.006,[(-232.96,217.56,4.22),(-233.45,216.04,4.07),(-234.86,214.06,3.94)],[(-240.16,225.45,6.41),(-239.87,225.48,6.56)],(1,-25,5.27,1.24,-.09,1.02)),
(120,'四合院 • 檐下',114,1.87,.008,[(-285.546,130.086,1.831),(-284.133,130.188,1.994),(-282.056,130.386,2.193)],[(-278.907,164.126,2.846),(-278.362,164.144,3.137)],(1,-51.96,6.06,1.454,.111,1.14)),
(120,'图书馆 • 一问',48,2.65,.0,[(-20.02,333,2.56),(-17.3,330.21,2.74),(-14.9,328.37,3.06)],[(0,296.39,12.34),(-.7,297.5,12.38)],(2,-57,4.8,1.55,.39,.98)),
(120,'牡丹园 • 低眉',86,2.17,.0,[(-101.928,152.96,1.688),(-101.77,151.74,1.46),(-101.06,150.12,1.282)],[(-90.581,133.481,.991),(-90.712,133.349,.883)],(2,-66,5.59,1.54,.382,.71)),
(96,'生物园 • 初生',87,10.3,0,[(-20,-188,33),(-6,-182,33),(5,-179,36)],[(0,0,20),(0,0,22.5)],(2,-84,4.62,1.48,.22,1.1)),
(108,'东操场 • 慢半步',47,5.6,0,[(4.9,2.1,21.2),(6,3.2,24.),(7.96,4.6,26.5)],[(.1,0,-.63),(.021,-.18,-.66)],(1,-104.9,6.23,1.58,.017,1.0)),
(108,'双场 • 并肩',34,5.6,0,[(-396,423,117),(-405,408,123),(-410,393,132)],[(-491,328,3),(-499,316,4)],(1,-117.7,5.62,1.38,.015,.85)),
(120,'金声路 • 同一阵风',85,4.27,0,[(21.68,4.22,9.92),(21.4,4.2,9.985),(21.14,4.06,10.14)],[(1.53,29.72,16.13),(1.83,29.65,16.16)],(2,-134,5.22,1.6,-.235,.72)),
(120,'主楼 • 回声',29.24,4.63,.008,[(-43.6,7.85,14.95),(-40.68,10.84,17.45),(-36.66,14.39,20.52)],[(-1.92,116,20.16),(-1.7,116,20.92)],(1,-135.2,6.69,1.186,-.17,.941)),
(144,'京师广场 • 风骨',24.65,3.36,.012,[(-36.91,-14.78,1.73),(-37.05,-13.1,3.63),(-38.05,-10.04,6.27)],[(-36.12,17.63,6.45),(-37.23,18.66,7.69)],(1,-143.7,5.6,1.38,.131,.984)),
(108,'海淀 • 归望',36,7.1,0,[(237.8,27.7,164),(258.4,19.59,181),(281.1,7.05,200.6)],[(-156.6,197.8,5.26),(-149.5,189.7,4.2)],(1,165.4,6.67,1.21,-.332,.891))
]
def ranges():
    start=1;seq=[]
    for i,(N,name,lens,f,sh,xyz,aim,sun) in enumerate(CUTS):
        seq.append(dict(first=start,last=start+N-1,index=i,title=name,lens=lens,aperture=f,shift=sh,move=xyz,aim=aim,light=sun))
        start+=N
    assert start==1441,start
    return seq

def pose(shot,frame):
    t=(frame-shot['first'])/(shot['last']-shot['first'])
    u=.62*t+.38*(3*t*t-2*t*t*t)
    p=curve(shot['move'],u);v=curve(shot['aim'],u)
    j=shot['index']
    if j==5:
        p=garden.sprout_point(p);v=garden.sprout_point(v)
        origin=Vector((-567,710,0))
        p+=origin;v+=origin
        delta=v-p
    elif j==6:
        center=runners.center(frame)
        p+=center;v+=center
        p+=Vector((0,0,.009*sin(t*13.4)))
        delta=v-p
    else:
        if j not in (7,11):p+=Vector((.006*sin(5.9*t),.005*cos(4.1*t),.003*sin(6.9*t)))
        delta=v-p
    q=delta.to_track_quat('-Z','Y')
    # Residual rig movement is specified in arc-minutes and decays on the macro rail.
    gain=(.00089,.00063,.00082,.00085,.00079,.000062,.00032,.00041,.00082,.00063,.00051,.00033)[j]
    t=(frame-1)/24
    from mathutils import Euler
    jitter=Euler((gain*(.61*sin(1.7*t)+.46*sin(4.1*t+.3)+.091*sin(12.1*t)),
                   gain*(.43*cos(2.329*t)+.55*sin(3.41*t+.92)+.053*cos(11.4*t)),
                   gain*(.78*sin(.99*t+.61)+.26*cos(4.86*t))))
    q=q@jitter.to_quaternion()
    focus=delta.length+(-.068 if j==0 else (-.44 if j==3 else 0))
    if j==2:
        # Map the handwheel throw in reciprocal metres. The near plane
        # follows the moving maple spray before passing to the threshold.
        a0=max(.0,min(1.,(frame-305.)/43.))
        wt=a0*a0*(3.-2.*a0)
        focus=1./((1.-wt)/(12.874-(frame-277.)*.009)+wt/(delta.length-.441))
    return p,q,focus

def attach():
    seq=ranges()
    first=None
    cameras=group('09 | 风过木铎 • 十二镜')
    light.lighting(seq)
    with (ROOT/'review'/'cameras.csv').open('w',encoding='utf-8-sig',newline='') as csvf:
        writer=csv.writer(csvf)
        writer.writerow(['frame','shot','name','x','y','z','qw','qx','qy','qz','focus_m','lens_mm','aperture'])
        for shot in seq:
            j=shot['index']
            tag='%02d  %s'%(j+1,shot['title'])
            d=bpy.data.cameras.new(tag);d.lens=shot['lens'];d.sensor_width=36
            d.shift_y=shot['shift'];d.clip_start=.004 if j==5 else .06;d.clip_end=3950
            d.dof.use_dof=True;d.dof.aperture_fstop=shot['aperture'];d.dof.aperture_blades=9
            cam=add(tag,d,cameras);cam.rotation_mode='QUATERNION'
            cam['in']=shot['first'];cam['out']=shot['last']
            marker=S.timeline_markers.new(tag,frame=shot['first']);marker.camera=cam
            if first is None:first=cam
            prev=None
            for frame in range(shot['first']-2,shot['last']+3):
                p,q,foc=pose(shot,frame)
                if prev and q.dot(prev)<0:q.negate()
                prev=q
                cam.location=p;cam.rotation_quaternion=q
                d.dof.focus_distance=foc
                cam.keyframe_insert('location',frame=frame)
                cam.keyframe_insert('rotation_quaternion',frame=frame)
                d.dof.keyframe_insert('focus_distance',frame=frame)
                if shot['first']<=frame<=shot['last']:
                    writer.writerow([frame,j+1,shot['title'],*p,*q,foc,d.lens,d.dof.aperture_fstop])
    S.camera=first;S.frame_set(1);S.render.use_sequencer=False
    (ROOT/'review'/'shots.json').write_text(json.dumps(seq,indent=1,ensure_ascii=False),encoding='utf-8')
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=='VIEW_3D':
                v=a.spaces.active;v.overlay.show_overlays=False;v.clip_end=5000
                v.region_3d.view_perspective='CAMERA'
if __name__=='__main__':
    bpy.context.preferences.filepaths.save_version=0
    attach()
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'work'/'Cut.blend'),compress=True)
