from base import *
import runpy
def create():
    c=group('06c | 校园 • 远景行人')
    lib=runpy.run_path(str(ROOT/'src'/'people.py'))
    # Separate pedestrian paths stay within the paved walks.
    def student(key,x,y,angle,scale=1,z=.008):
        o=place(c,'Walk | '+key,lib['ASSETS'][key],x,y,z,scale,angle)
        dist=scale*lib['SPEED'][key]/24
        for k in (-2,1443):
            o.location=(x-dist*(k-1)*sin(angle),y+dist*(k-1)*cos(angle),z)
            o.keyframe_insert('location',frame=k)
        for cv in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for p in cv.keyframe_points:p.interpolation='LINEAR'
    student('sage',-32.88,87.68,-pi/2,.97)
    student('navy',-38.71,88.44,-pi/2,.951)
    student('stone',46.45,90.32,pi/2,1.024)
    student('stone',-25.48,27.88,0,.98)
    student('navy',25.56,112,pi,.966)
    student('sage',24.89,105,pi,1.02)
    student('navy',-46.82,44.86,-pi/2,.96)
    student('sage',48,43.36,pi/2,1.025)
    student('stone',-35.25,102.5,-pi/2,.983)
    student('navy',34.7,106,pi/2,.966)
    student('stone',34.5,-17.08,0,1.021)
    student('sage',-35.25,21,0,.957)
