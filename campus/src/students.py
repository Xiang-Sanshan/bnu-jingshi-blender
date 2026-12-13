from base import *
import runpy
def create():
    c=group('06c | 校园 • 远景行人')
    lib=runpy.run_path(str(ROOT/'src'/'people.py'))
    # Separate pedestrian paths stay within the paved walks.
    count=0
    fabrics=[
        ('667459','c4b6a4','404045'),('36466b','3a3231','91866f'),
        ('ece6dc','693c3e','485871'),('8a5143','253342','2c2726'),
        ('7196b5','776256','282e39'),('50605a','a89878','9e8c76'),
        ('baaa91','342e25','3d4a60'),('504050','394442','746a62'),
        ('a58971','293a52','4d4740'),('39394d','752c38','847668'),
        ('819594','343e3e','464032'),('e9d79f','573c30','3e4b52')]
    def student(key,x,y,angle,scale=1,z=.002):
        nonlocal count
        # Object-linked wardrobe overrides keep the animated geometry instanced.
        clothed=bpy.data.collections.new('Campus • 衣着 %02d'%count)
        shirt,pack,trousers=fabrics[count]
        for raw in lib['ASSETS'][key].objects:
            m=raw.copy()
            clothed.objects.link(m)
            for a in m.material_slots:
                target=a.material
                if target in (lib['NAVY'],lib['STONE'],lib['SAGE']):swatch=shirt
                elif target in (lib['BAG'],lib['PACK'],lib['CORD']):swatch=pack
                elif target in (lib['CHINO'],lib['DENIM'],lib['CHARCOAL']):swatch=trousers
                else:continue
                a.link='OBJECT'
                a.material=lib['fabric']('常服 / '+swatch,srgb(swatch))
        count+=1
        o=place(c,'Walk | '+key,clothed,x,y,z,scale,angle)
        dist=scale*lib['SPEED'][key]/24
        for k in (-2,1443):
            o.location=(x-dist*(k-1)*sin(angle),y+dist*(k-1)*cos(angle),z)
            o.keyframe_insert('location',frame=k)
        for cv in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for p in cv.keyframe_points:p.interpolation='LINEAR'
    student('sage',-32.88,87.68,-pi/2,.97)
    student('navy',-38.71,88.44,-pi/2,.951)
    student('stone',46.45,90.32,pi/2,1.024,.004)
    student('stone',-25.48,27.88,0,.98)
    student('navy',23.92,105.58,pi,.966)
    student('stone',-24.64,15.18,0,.945)
    student('navy',-47.85,45.07,-pi/2,.96)
    student('sage',-43.7,94.14,-pi/2,1.025,.003)
    student('stone',-35.25,102.5,-pi/2,.983)
    student('navy',34.7,106,pi/2,.966)
    student('stone',35.61,-17.08,0,1.021)
    student('sage',-35.25,21,0,.957)
