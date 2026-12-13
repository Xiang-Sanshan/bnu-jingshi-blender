"""Alternative physical lenses for a compact rephotography session. Never modifies the input."""
import sys,bpy
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from base import *
from light import optix
def options():
    tests=[]
    def shot(fr,origin,aim,mm,stop=4.,ev=0.,focus=0.,shift=0):
        tests.append((fr,origin,aim,mm,stop,ev,focus,shift))
    # 1 to 4: bronze detail, identify highlights.
    shot(65,(-37.46,6.2,6.09),(-43.53,11.38,7.),61,2.8,.41)
    shot(65,(-38.41,8.04,8.42),(-43.54,11.62,8.22),50,1.96,.63)
    shot(65,(-36.66,18.7,7.05),(-43.11,11.13,8.19),53,2.23,.18)
    shot(65,(-37.5,4.7,3.24),(-44.19,11.61,9.11),43,2.62,.31)
    # 5 to 8: at the foot of Xuetang.
    shot(204,(-239,217.6,1.68),(-240,226.32,6.34),28,4,.15)
    shot(204,(-236.58,218,2.95),(-240,226.34,6.31),33,4,.14)
    shot(204,(-240,215.2,2.8),(-240,226.3,6.39),35,5,.14)
    shot(204,(-246.19,216.33,4),(-240,226.33,6.58),48,3.5,.03)
    # 9 to 12: quadrangle entrance / street / arcade.
    shot(335,(-281,119,1.78),(-277,164,7),38,4,.11)
    shot(335,(-304,130,5.17),(-274,162,7),34,4,.16)
    shot(335,(-256,108,24),(-298,151,4.51),32,4,0.)
    shot(335,(-279,96,26),(-273,144,2),27,6.3,0.)
    # 13–16: main library entrance.
    shot(457,(-14.2,336.1,1.58),(0,295,11.51),26,5.6,.31)
    shot(457,(8.9,344.52,1.65),(0,295,20.3),22,5.6,.19)
    shot(457,(-1.3,232,4.7),(0,241,14.35),22,4,.17)
    shot(457,(-13.94,317.3,3.35),(0,297.5,12.33),43,3.5,.21)
    # 17 to 20: athletics and the parallel tracks.
    shot(894,(-383.5,374,76),(-508,285,7),28,5.6,.03)
    shot(894,(-342,432,125),(-492,351,2),27,5.6,.01)
    shot(894,(-446,409,83),(-480,249,4),32,5.6,.01)
    shot(894,(-361,209,102),(-512,361,7),34,5.6,.02)
    # 21 to 30: a physical branch and the flag in the same focal volume.
    for pt in [(-17,6,9.7),(-13.8,7.1,8.61),(-18,9.8,7.1),(-19.1,2.2,10.62),(-15,2,8.66),(-18.54,-5.6,10.15),(17.35,4.3,10.27),(15.5,6,8.22),(17,8,7.8),(19.52,5.32,10.46)]:
        shot(1008,pt,(.86,29.74,16.1),59,6.3,.076)
    # 31 to 34: imperial-scale clear span and renewed steps.
    shot(1128,(-17,79,2.2),(-3,117,15.6),21,5.6,.14)
    shot(1128,(3,91,3.2),(-8,113,21.3),19,5.6,.26)
    shot(1128,(13,45,3.6),(0,116,17.35),22,5.6,.1,0,.032)
    shot(1128,(-26.79,54,2.25),(0,117,15.78),21,5.6,.1,0,.04)
    # 35 to 38: western light across the monument.
    shot(1260,(-31.4,1.36,2.19),(-43.8,12.7,6.71),27,4,.07)
    shot(1260,(-39.4,-7.9,3.64),(-39,15.1,6.3),26,4,.13)
    shot(1260,(-31.88,13.68,1.48),(-44.2,11.7,6.5),20,4,.24)
    shot(1260,(-42.4,-16.72,10.36),(-27.8,52,13.9),26,5.6,.14)
    # 39–54 branch, flag and open sky.
    for pt in [(20.9,4,10.15),(21.5,4,9.91),(22,4,9.91),(22.81,4,9.79),(23.3,4,9.77),(24,4,9.7),(24,3.9,8.9),(26,3.5,9.14),(26.9,2.19,8.83),(23.3,7.9,7.97),(20.5,6.38,8.82),(24.4,5.48,7.93),(-26.8,2.8,8.35),(-24.6,4.9,9.1),(-27,3,7.1),(-22.8,4.21,7.77)]:
        shot(1008,pt,(.685,29.74,16.1),77,10,.1)
    return tests
def shoot():
    optix()
    args=sys.argv[sys.argv.index('--')+1:]
    path=ROOT/'review'/args[0]
    path.mkdir(parents=True,exist_ok=True)
    views=options()
    if args[0]=='Angles47':
        # Wider changes of position for the revised two-character close-up.
        def test(x,y,z,tx,ty,tz,lens,stop=2.1):
            return (65,(x,y,z),(tx,ty,tz),lens,stop,0.,-.1,0.)
        views=[test(-35.33,14.34,4.23,-42.79,10.4,8.32,53),
               test(-35.32,11.1,3.81,-43.14,10.8,8.33,58),
               test(-35.81,8.22,5.36,-43.36,10.72,8.37,52),
               test(-35.18,6.5,4.54,-43.79,10.49,8.19,62),
               test(-36.7,4.82,7.01,-43.93,10.47,8.48,58),
               test(-36.1,8.12,8.13,-43.62,10.74,8.46,43),
               test(-36.62,14.36,8.67,-42.81,10.68,8.46,39),
               test(-34.3,16.96,6.02,-42.63,10.41,8.30,63),
               test(-39.1,8.87,4.8,-43.64,10.84,8.1,39),
               test(-39.1,10.76,4.46,-43.28,11.08,8.31,45),
               test(-36.4,15.52,4.36,-42.52,10.55,8.18,52),
               test(-36.8,17.76,5.06,-42.29,10.67,8.38,57)]
    cam=add('Scout',bpy.data.cameras.new('Scout'),S.collection)
    cam.data.clip_end=4400;cam.data.dof.use_dof=True
    S.render.resolution_percentage=38 if args[0]=='Street' else 16;S.cycles.samples=14 if args[0]=='Street' else 5;S.cycles.use_adaptive_sampling=False
    S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=96
    S.render.use_motion_blur=False;S.render.use_persistent_data=True
    for mk in list(S.timeline_markers):S.timeline_markers.remove(mk)
    S.camera=cam
    for j in [int(i) for i in args[1:]] or range(1,len(views)+1):
        fr,p,v,mm,f,ev,offset,shift=views[j-1]
        S.frame_set(fr);S.camera=cam
        cam.location=p;cam.rotation_euler=(Vector(v)-Vector(p)).to_track_quat('-Z','Y').to_euler()
        cam.data.dof.focus_distance=(Vector(v)-Vector(p)).length+offset
        cam.data.dof.aperture_fstop=f;cam.data.shift_y=shift;cam.data.lens=mm
        S.view_settings.exposure+=ev
        S.render.filepath=str(path/('%02d.jpg'%j))
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':shoot()
