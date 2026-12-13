"""Generate constrained triangles once in ordinary CPython. No Shapely is needed in Blender."""
from pathlib import Path
import sys, json, math
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'work'/'pydeps'))
from avenues import STREETS,APRON
import shapely as sh
from shapely import box,LineString,union_all as join
def rect(x,y,w,d):
    return box(x-w/2,y-d/2,x+w/2,y+d/2)
def soften(x,rad):
    return x.buffer(rad,quad_segs=6).buffer(-rad,quad_segs=6).simplify(.011)
kinds={};walk=[]
for name,x,y,w,h,ty,d,paint in STREETS:
    a=rect(x,y,w,h)
    kinds.setdefault(ty,[]).append(a)
    walk.append(a.buffer(d,quad_segs=4))
for x,y,w,h,m in APRON:
    a=rect(x,y,w,h)
    kinds.setdefault(m,[]).append(a)
    walk.append(a.buffer(.69))
for points,r in [([(-201,198),(-213,188),(-229,171),(-235,162),(-245,158),(-259,156)],1.6),
                 ([(-194,85),(-213,95),(-228,104),(-243,109),(-251,114)],1.51),
                 ([(-199,133),(-214,133),(-218,134),(-220,154),(-232,161)],1.2),
                 ([(-278,193),(-266,199),(-240,200),(-240,207)],1.3),
                 ([(-185,200),(-170,200),(-166,172),(-164,92),(-167,54),(-163,20)],1.36)]:
    kinds.setdefault('foot',[]).append(LineString(points).buffer(r,quad_segs=4))
# Include each complete wing, not the larger landmark reservation zone.
import ast
m=ast.parse((P/'districts.py').read_text(encoding='utf8'))
scope={'SHAPES':[]}
exec(compile(ast.Module(body=[n for n in m.body if isinstance(n,ast.FunctionDef) and n.name=='plan'],type_ignores=[]),'ledger','exec'),scope)
wings=scope['plan']()
foundations=join([rect(x,y,w,h) for _,x,y,w,h,*_ in wings])
d={key:join(v) for key,v in kinds.items()}
network=soften(join(list(d.values())),2.38)
assert network.intersection(foundations).area<.01,'Road or parking intrudes into a building'
side=soften(join(walk),1.63).difference(network).difference(foundations)
def parts(m):
    if m.geom_type=='Polygon':yield m
    elif hasattr(m,'geoms'):
        for a in m.geoms:yield from parts(a)
def points(poly):
    return [[round(x,4),round(y,4)] for x,y in poly.coords]
def tris(m):
    out=[]
    for q in parts(m):
        if q.area<.002:continue
        for a in sh.constrained_delaunay_triangles(sh.set_precision(q,.001)).geoms:
            if a.area>.00001:out.append(points(sh.orient_polygons(a).exterior)[:-1])
    return out
layers={}
free=network
for key in ['city','new','red','granite','brick','foot','parking']:
    layers[key]=tris(d[key].intersection(free))
    free=free.difference(d[key])
layers['tar']=tris(free)
layers['side']=tris(side)
curbs=[]
for poly in parts(soften(join([v for k,v in d.items() if k not in ('foot','granite','brick')]),2.38)):
    q=sh.orient_polygons(poly)
    for ring in [q.exterior,*q.interiors]:
        curbs.append(points(ring))
def spans(c):
    if c.geom_type=='LineString':
        if c.length>.23:yield points(c)
    elif hasattr(c,'geoms'):
        for s in c.geoms:yield from spans(s)
mark=[]
# Cut lane paint before crossing streets. Crosswalks are placed individually in highroads.py.
for name,x,y,w,h,k,s,p in STREETS:
    if not p:continue
    EW=w>h
    cuts=join([rect(a,b,l+4.62,c+4.62) for n,a,b,l,c,t,_,_ in STREETS if (l>c)!=EW and t not in ('granite','brick')])
    line=LineString([(x-w/2,y),(x+w/2,y)] if EW else [(x,y-h/2),(x,y+h/2)])
    for q in spans(line.difference(cuts)):
        mark.append([name,p,q[0],q[-1]])
# Test the triangulated geometry used in Blender after coordinate quantisation.
def check_net(names):
    return sh.union_all([sh.Polygon(p) for k in names for p in layers[k]],grid_size=.001)
road=check_net([k for k in layers if k!='side'])
paved=check_net(['side'])
assert road.is_valid and paved.is_valid and len(list(parts(road)))==1
report={'units':'m','corridors':len(STREETS),'aprons':len(APRON),'connected_components_excluding_sidewalks':len(list(parts(road))),
        'tested_wings':len(wings),'triangles':{k:len(v) for k,v in layers.items()},
        'overlap_wings_road_incl_parking_m2':round(road.intersection(foundations).area,6),
        'overlap_wings_sidewalk_m2':round(paved.intersection(foundations).area,6),
        'area_road_inc_parking_m2':round(road.area,3),'area_sidewalk_m2':round(paved.area,3),
        'test_scope':'Ordinary building footprints against generated pavement triangles. Excludes landmarks, landscape, entrances and the urban backdrop.'}
print('OVERLAP m2',report['overlap_wings_road_incl_parking_m2'],report['overlap_wings_sidewalk_m2'])
assert report['overlap_wings_road_incl_parking_m2']<.01 and report['overlap_wings_sidewalk_m2']<.01
(P.parent/'review').mkdir(exist_ok=True)
(P.parent/'review'/'roads.json').write_text(json.dumps(report,indent=2),encoding='utf8')
out={'surfaces':layers,'curbs':curbs,'paint':mark}
(P/'roadmesh.json').write_text(json.dumps(out,separators=(',',':'),ensure_ascii=False),encoding='utf8')
print('REBUILT:',len(STREETS),'corridors',len(list(parts(network))),'connected component(s)',{k:len(v) for k,v in layers.items()},len(mark),'paint spans')
for q in parts(network):
    if q.area<5000:print('Independent strip:',round(q.area),[round(x,2) for x in q.bounds])
