"""The south entrance to Jingshi Academy. Drawing units are 1/400 of the plate height.

Hand-drawn brush outlines and a foundry profile. No text objects, font files or
photographic materials are used. For photographic comparisons only:
https://iso.bnu.edu.cn/uploads/201512/17/FC17225309271157.jpg
https://ggwy.bnu.edu.cn/images/content/2016-09/20160926170105524322.jpg
https://news.bnu.edu.cn/images/2025-04/97e10ab9179349a7afea0e42b687805d.jpg
https://phil.bnu.edu.cn/images/2024-08/unpub_b690c0f78b0b43de9c1cdae06482966a.jpg

The compact triangle cache can be regenerated with Python and Shapely 2.2
by running this file directly. Building the scene uses only Blender's Python.
"""
import json
from pathlib import Path
from math import cos, sin, pi, tau, hypot, radians

CACHE=Path(__file__).with_name('academy_letters.json')
# Each line starts a new brush path. Touching strokes are welded at casting.
# L, Q and C are absolute line, quadratic and cubic commands. Closure is implicit.
DRAWINGS={
'京':"""
242 106 C245 96 250 91 255 91 C262 91 276 99 279 105 C281 109 273 114 268 128 L258 129 C252 125 252 114 249 109 Q247 106 242 108
174 141 C179 138 185 140 198 137 C232 131 286 121 307 119 Q317 117 323 115 C336 112 351 122 353 133 C355 140 351 146 344 143 C332 138 326 129 309 129 C276 131 217 145 193 153 Q185 156 181 155 C174 153 171 146 174 141
205 169 Q214 155 229 169 C234 178 233 204 234 229 Q229 240 223 235 C219 222 222 213 218 194 Q216 177 211 175 L205 171
215 167 C240 165 282 155 299 151 Q307 148 311 150 C319 154 327 161 325 167 Q321 171 319 178 Q313 201 303 218 C299 226 295 229 287 225 L280 220 L286 209 Q296 185 301 166 Q302 160 295 161 C278 162 247 173 225 178
227 196 Q240 195 264 184 Q276 178 282 184 C285 187 280 192 275 194 C259 200 243 207 236 204 L227 201
216 233 C215 228 218 225 226 223 Q259 217 285 209 L296 213 L293 223 C276 222 245 230 225 237 Q218 239 216 233
244 228 Q266 218 277 232 C282 240 279 252 281 268 C283 288 279 307 268 310 C261 312 255 307 252 301 Q248 292 243 287 Q256 287 257 279 C258 263 258 237 248 232
214 247 C220 247 220 261 217 271 C214 282 203 294 196 294 C190 294 192 281 193 276 C196 267 208 260 214 247
305 243 C310 235 341 246 346 262 C350 274 343 287 335 286 C326 285 321 272 316 261 Q312 250 305 243
""",
'師':"""
505 131 C516 128 537 119 549 115 Q555 106 565 110 C575 112 578 117 574 123 C568 131 564 141 561 153 L549 158 L545 153 Q549 126 545 126 Q533 128 517 135
506 131 Q521 125 524 139 C525 144 523 157 524 174 L524 222 C524 242 531 256 524 265 Q519 271 514 260 C511 251 514 225 513 207 C512 175 516 143 506 131
519 160 C530 159 539 155 547 151 C556 146 566 149 564 156 Q563 161 555 162 Q534 168 521 168
520 198 Q542 193 564 180 C572 177 574 176 581 181 C590 187 583 192 581 199 L571 226 L553 232 Q558 209 560 200 Q560 197 555 199 C545 202 532 209 525 204 L520 202
518 240 C542 234 554 225 576 220 Q584 218 586 226 Q586 232 571 233 C558 234 538 247 533 247 Q524 247 518 244
588 134 C596 128 609 129 632 119 C647 114 658 106 670 111 C677 113 684 120 683 125 Q682 132 668 128 C647 124 623 138 600 140 Q589 142 588 134
610 134 C618 130 634 132 642 138 L638 157 C638 190 647 252 643 276 C641 290 638 306 636 317 C633 310 632 294 630 277 C626 247 625 207 624 178 C622 151 621 139 610 134
590 170 C593 166 604 164 610 169 L605 180 C605 201 612 220 604 242 Q601 253 595 247 C591 243 597 234 596 217 Q595 181 592 178 L589 174
597 170 L612 169 C623 166 648 153 660 154 Q672 155 680 165 C689 174 683 183 686 211 C689 236 682 249 673 253 Q668 255 665 250 C657 238 654 233 647 227 C657 227 666 225 665 216 C663 190 665 169 654 168 C643 167 626 176 615 179 L602 176
""",
'學':"""
861 112 C868 110 875 114 875 122 Q874 158 878 181 L879 193 L872 196 C866 175 873 135 865 121 L860 115
869 118 Q884 113 884 106 C886 101 894 104 896 109 C894 115 880 120 873 124
872 142 Q885 138 891 133 C895 130 903 132 902 136 C899 141 885 145 873 149
872 166 Q887 158 896 158 Q905 158 903 163 C901 168 884 166 873 174
924 90 C924 82 932 81 938 85 Q943 88 940 94 C932 106 919 127 903 138 C908 129 926 105 924 90
902 111 C906 107 922 107 931 112 Q943 116 937 122 Q935 124 930 121 L904 114
905 135 Q920 141 933 154 C940 160 940 172 932 166 Q916 147 905 140
902 165 Q923 145 930 133 C933 129 941 131 940 136 Q924 156 902 165
951 107 C956 101 975 94 979 95 Q986 96 991 105 C992 109 986 111 984 122 Q976 151 971 174 C969 180 961 183 961 173 Q971 129 974 107 Q974 104 970 105 C964 107 956 114 951 107
946 133 Q960 122 973 124 L974 131 Q963 130 952 136 Q949 137 946 133
947 155 C950 151 960 149 968 147 L970 155 C963 157 951 161 947 155
847 193 C855 194 859 202 857 213 C853 230 840 245 836 239 C831 232 836 224 839 219 C845 211 848 202 847 193
856 197 C874 187 921 173 957 170 Q982 168 994 163 C1003 160 1017 170 1018 185 Q1019 195 1008 191 Q994 186 984 190 C988 183 992 174 987 174 C949 174 893 189 866 200 Q860 202 856 197
890 214 Q892 209 900 209 C912 209 933 196 945 190 Q952 183 957 189 L966 198 C955 201 938 213 929 228 L925 227 Q932 212 941 201 C923 207 909 218 899 220 Q893 222 890 214
925 227 C936 223 950 229 954 241 C955 262 963 295 942 311 C936 316 930 320 927 316 L914 299 Q935 298 940 282 C944 268 942 238 934 234 L925 229
871 260 Q876 257 887 255 L945 238 C964 235 979 226 990 239 C994 243 994 252 986 251 Q963 244 949 247 C923 250 892 264 879 268 Q872 270 871 260
""",
'堂':"""
1185 133 Q1188 124 1196 129 Q1203 134 1211 125 C1206 138 1208 146 1211 156 L1202 161 Q1184 141 1185 133
1227 100 Q1242 93 1249 102 C1253 109 1248 123 1249 143 Q1249 164 1243 169 Q1238 174 1233 165 Q1231 161 1233 145 Q1235 119 1227 100
1252 153 C1266 139 1284 108 1279 95 C1290 95 1306 107 1306 121 Q1306 126 1297 128 Q1273 136 1252 153
1171 163 C1182 164 1184 179 1182 193 C1181 212 1176 226 1166 219 C1157 213 1166 203 1168 195 Q1173 179 1171 163
1180 168 C1214 152 1271 144 1303 141 Q1316 140 1322 134 C1330 134 1353 156 1340 165 C1327 173 1302 170 1285 168 C1299 161 1305 156 1310 149 Q1266 149 1241 157 Q1209 162 1188 171 Q1184 173 1180 168
1207 188 Q1216 181 1221 190 Q1228 207 1229 223 L1222 227 Q1215 197 1207 192
1229 189 Q1244 183 1269 172 C1276 169 1283 173 1287 181 C1288 187 1279 199 1272 214 L1254 217 L1264 191 Q1265 188 1260 189 Q1231 199 1229 189
1218 228 C1223 221 1254 214 1267 212 Q1279 209 1276 218 Q1275 222 1265 222 Q1245 224 1226 231 Q1218 234 1218 228
1242 241 C1241 233 1251 232 1256 237 Q1260 242 1259 255 Q1256 278 1255 293 L1242 295 Q1246 276 1245 259 Q1245 250 1242 241
1212 260 C1231 258 1259 250 1272 245 Q1284 241 1287 251 Q1288 255 1280 256 Q1254 258 1225 268 Q1212 269 1212 260
1191 300 C1199 295 1249 290 1272 282 L1292 276 C1300 274 1314 283 1308 295 Q1305 300 1299 298 C1275 285 1232 301 1208 305 Q1195 308 1191 300
""",
'如意胎':"""
40 1 C34 10 12 8 13 28 C-7 39 -1 87 34 80 Q40 83 46 80 C81 87 87 39 67 28 C68 8 46 10 40 1
""",
'如意纹':"""
40 0 C31 8 16 8 14 22 C10 41 32 46 32 29 C32 19 18 22 22 30 C23 33 27 32 26 29 Q25 26 28 28 C31 36 18 40 18 27 C18 16 35 17 41 9
40 0 C49 8 64 8 66 22 C70 41 48 46 48 29 C48 19 62 22 58 30 C57 33 53 32 54 29 Q55 26 52 28 C49 36 62 40 62 27 C62 16 45 17 39 9
14 27 C-5 35 -4 78 19 80 C36 83 41 57 29 54 C16 50 15 69 24 67 C30 66 27 60 24 63 C24 57 35 60 29 68 C22 78 -4 59 16 34
66 27 C85 35 84 78 61 80 C44 83 39 57 51 54 C64 50 65 69 56 67 C50 66 53 60 56 63 C56 57 45 60 51 68 C58 78 84 59 64 34
40 19 C34 25 36 39 38 46 Q31 36 32 45 Q38 55 39 66 L33 79 Q40 85 47 79 L41 66 Q42 55 48 45 Q49 36 42 46 C44 39 46 25 40 19
"""
}

def _brush(line):
    """Sample each curve adaptively in the plane of the plaque."""
    import re
    tokens=iter(re.findall(r'[LQC]|[0-9.]+',line))
    def xy():
        return float(next(tokens)),float(next(tokens))
    def flatten(points,out):
        first,last=points[0],points[-1]
        ux,uy=last[0]-first[0],last[1]-first[1]
        err=max(abs(ux*(y-first[1])-uy*(x-first[0])) for x,y in points)
        if err<.095*max(.01,hypot(ux,uy)):
            out.append(last)
            return
        left=[first]
        right=[last]
        while len(points)>1:
            points=[((x+u)*.5,(y+v)*.5) for (x,y),(u,v) in zip(points,points[1:])]
            left.append(points[0])
            right.insert(0,points[-1])
        flatten(left,out)
        flatten(right,out)
    out=[xy()]
    for cmd in tokens:
        flatten([out[-1]]+[xy() for _ in range({'L':1,'Q':2,'C':3}[cmd])],out)
    return out

def _blocks(data):
    import shapely as sh
    parts=[sh.Polygon(_brush(p)).buffer(0) for p in data.strip().splitlines()]
    # Ease tight re-entrant corners where independent brush marks touch.
    area=sh.union_all(parts).buffer(.74,quad_segs=3).buffer(-1.25,quad_segs=3).buffer(.51,quad_segs=3)
    return sh.set_precision(area.simplify(.135),.01)

# Distance along the face inward from the outline, height above the stock.
# Rolled arris into a lightly crowned top, in contrast to the darker tall flank.
CAST=((0,5.52),(.16,6.10),(.49,6.50),(1.04,6.735),(1.64,6.82),
      (3.47,6.889),(5.9,6.932),(9,6.96))

def _cache(area):
    import shapely as sh
    nodes={}
    points=[]
    faces=[]
    back=[]
    def vid(p,level):
        key=round(p[0]*100),round(p[1]*100)
        if key not in nodes:
            nodes[key]=len(points)
            points.append((*key,level))
        return nodes[key]
    def triangles(poly,level,out):
        for tri in sh.constrained_delaunay_triangles(poly).geoms:
            a,b,c=map(lambda p:vid(p,level),list(tri.exterior.coords)[:3])
            if sh.is_ccw(tri.exterior):
                b,c=c,b
            out.append((a,b,c))
    triangles(area,0,back)
    boundary=len(points)
    previous=area
    for index,(inset,_) in enumerate(CAST[1:],1):
        inner=area.buffer(-inset,quad_segs=3).simplify(min(.2,.065+inset*.055))
        inner=sh.set_precision(inner,.01)
        if not previous.contains(inner):
            inner=inner.intersection(previous.buffer(-.05))
        triangles(previous.difference(inner),index,faces)
        previous=inner
    triangles(previous,len(CAST)-1,faces)
    return [boundary,points,faces,back]

def bake():
    # Offline step for edits to the pen paths. No Shapely import at runtime.
    pieces={glyph:_blocks(paths) for glyph,paths in DRAWINGS.items()}
    pieces['如意胎']=pieces['如意胎'].union(pieces['如意纹'].buffer(.58,quad_segs=3))
    baked={glyph:_cache(area) for glyph,area in pieces.items()}
    CACHE.write_text(json.dumps(baked,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')

if __name__=='__main__':
    bake()

PITCH=radians(16)
PY,PZ=-38.96,6.291
UNIT=.0032
W,H=1520*UNIT,400*UNIT
STOCK=.088
UPPER,LOWER=-38.724,-38.65

def _alloy(name,dark,light,metal,roughness,bump,scale=7.5):
    """Oxide blooms, fine hammering and irregular burnishing in world space."""
    from base import flat,node,seti,mix,srgb
    m=flat('堂额 | '+name,light,roughness,metal)
    nt=m.node_tree
    bs=nt.nodes.get('Principled BSDF')
    xyz=node(nt,'ShaderNodeNewGeometry',-1550,190).outputs['Position']
    def grain(freq,y,detail):
        n=node(nt,'ShaderNodeTexNoise',-1300,y)
        for key,v in [('Vector',xyz),('Scale',freq),('Detail',detail),('Roughness',.66)]:
            seti(nt,n,key,v)
        return n.outputs['Fac']
    bloom=grain(scale,550,3.7)
    fine=grain(117,110,2.3)
    waviness=grain(53,-345,2.9)
    tones=node(nt,'ShaderNodeValToRGB',-840,565)
    a,b=tones.color_ramp.elements
    a.position=.255
    a.color=(*srgb(dark),1.)
    b.position=.745
    b.color=(*srgb(light),1.)
    seti(nt,tones,0,bloom)
    wear=mix(nt,(.54,.55,.56,1),(1.46,1.45,1.44,1),fine,x=-860,y=170)
    col=mix(nt,tones.outputs[0],wear,.7,'MULTIPLY',x=-515,y=350)
    seti(nt,bs,'Base Color',col)
    satin=node(nt,'ShaderNodeMapRange',-555,-20)
    for key,value in [('Value',waviness),('From Min',.22),('From Max',.78),
                      ('To Min',roughness-.052),('To Max',roughness+.061)]:
        seti(nt,satin,key,value)
    seti(nt,bs,'Roughness',satin.outputs[0])
    relief=mix(nt,waviness,fine,.265,x=-845,y=-338)
    bumpmap=node(nt,'ShaderNodeBump',-292,-245)
    seti(nt,bumpmap,'Height',relief)
    seti(nt,bumpmap,'Distance',bump)
    seti(nt,bumpmap,'Strength',.52)
    seti(nt,bs,'Normal',bumpmap.outputs[0])
    return m

def _returns(g,material):
    # Only the exposed flats are burnished. The returns of both the meander
    # and its backing retain their cooler, dark oxide, even in raking light.
    if material not in g.m:
        g.m.append(material)
    slot=g.m.index(material)
    for j,face in enumerate(g.f):
        if any(abs(g.v[i][1]-g.v[face[0]][1])>1e-8 for i in face[1:]):
            g.idx[j]=slot

def _cast(g,baked,face,flank,unit=UNIT,cx=760,cy=200,root=0,height=UNIT,flat=False):
    # Drawing Y goes down. The lettering is cast towards local -Y, exactly
    # from the front plane of its support, including all enclosed counters.
    n,points,front,back=baked
    verts=[((x*.01-cx)*unit,root-(height if flat else CAST[k][1]*height),
            (cy-y*.01)*unit) for x,y,k in points]
    offset=len(verts)
    verts.extend((x,root,z) for x,y,z in verts[:n])
    rim=set()
    for a,b,c in back:
        for i,j in [(a,b),(b,c),(c,a)]:
            if (j,i) in rim:
                rim.remove((j,i))
            else:
                rim.add((i,j))
    assert len(rim)==n
    walls=[(b,a,offset+a,offset+b) for a,b in sorted(rim)]
    backs=[(offset+c,offset+b,offset+a) for a,b,c in back]
    assert len(g.v)==0
    g.mesh(verts,front+walls+backs,face,True)
    if flank!=face:
        g.m.append(flank)
        g.idx[len(front):]=[1]*(len(walls)+len(backs))
    # Keep the back flat. Sharing vertices on the shoulder makes the rolled
    # edge reflect continuously into the sides even in a grazing view.
    g.sm[-len(backs):]=[False]*len(backs)

def _profile(g,points,offset,thickness,material):
    """A closed drawn profile, extruded towards the observer."""
    p=[((x-760)*UNIT,(200-y)*UNIT) for x,y in points]
    n=len(p)
    if sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(n))<0:
        p.reverse()
    v=[(x,d,z) for d in (offset-thickness,offset) for x,z in p]
    f=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
    f.extend((i,(i-1)%n,(i-1)%n+n,i+n) for i in range(n))
    g.mesh(v,f,material)

def _key(g,pts,material):
    """Bent meander in one continuous piece with mitred turns and closed ends."""
    normal=[]
    for (x,y),(u,v) in zip(pts,pts[1:]):
        l=hypot(u-x,v-y)
        normal.append(((y-v)/l,(u-x)/l))
    def edge(side):
        out=[]
        for i,(x,y) in enumerate(pts):
            a,b=normal[max(0,i-1)]
            c,d=normal[min(i,len(normal)-1)]
            u=side*3.42/(1+a*c+b*d)
            out.append((x+(a+c)*u,y+(b+d)*u))
        return out
    _profile(g,edge(1)+edge(-1)[::-1],0,.010,material)

def _frame(g,material):
    # Closed raised rectangular fillets. No overlapping bars at the corners.
    for rim,width,depth in ((.6,10.3,.012),(61.,10.3,.012)):
        v=[]
        for d,t in ((0,rim),(-depth,rim),(-depth,rim+width),(0,rim+width)):
            v.extend((s*(W*.5-t*UNIT),d,u*(H*.5-t*UNIT)) for s,u in
                     ((-1,-1),(1,-1),(1,1),(-1,1)))
        f=[]
        for k in range(4):
            for j in range(4):
                i=(j+1)%4
                l=(k+1)%4
                f.append((k*4+j,k*4+i,l*4+i,l*4+j))
        g.mesh(v,f,material)
    # Alternate outward and inward hooks. The short ends return around the
    # corners, separated by the narrow diagonal shown in the campus photos.
    for side in (-1,1):
        def along(u,v):
            return (u,200+side*(200-v))
        def across(u,v):
            return (760+side*(760-v),u)
        for point,count,span in [(along,16,1520),(across,3,400)]:
            pitch=(span-121)/count
            for i in range(count):
                cx=60.5+(i+.5)*pitch
                path=[(-18,32),(-18,24),(-35,24),(-35,50),(0,50),
                      (0,24),(35,24),(35,50),(18,50),(18,42)]
                _key(g,[point(cx+u*pitch/87,v) for u,v in path],material)
            for sign in (-1,1):
                corner=[(24,19.4),(56.6,19.4),(56.6,52),
                        (39.7,35.1),(44.5,30.3),(49.5,35.3),(49.5,26.6),
                        (31.2,26.6)]
                _profile(g,[point(u if sign<0 else span-u,v) for u,v in corner],
                         0,.010,material)

def _support(g,anchor,x,wall,low,high,bronze):
    # Cut the standoff at both ends. Its wall end lands on the anchor pad,
    # its raked end butts against the back of the plaque over the full height.
    def wall_y(z):
        return (wall-.014-PY+z*sin(PITCH))/cos(PITCH)
    def wall_z(z):
        return PZ+wall_y(z)*sin(PITCH)+z*cos(PITCH)
    section=[(STOCK,low),(wall_y(low),low),(wall_y(high),high),(STOCK,high)]
    pts=[(x+dx,y,z) for dx in (-.042,.042) for y,z in section]
    g.mesh(pts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],bronze)
    z=(wall_z(low)+wall_z(high))*.5
    anchor.box(x,wall-.007,z,.194,.014,.103,bronze)
    for dx in (-.071,.071):
        anchor.rod((x+dx,wall-.014,z),(x+dx,wall-.02,z),.014,bronze,16)
        anchor.rod((x+dx,wall-.02,z),(x+dx,wall-.029,z),.0095,bronze,6)

def _lintel(c,corn,lining):
    from base import Geo
    # Lower fascia and its return enclose the edge of the recessed soffit.
    # The stone extends behind the pendant ornament on each bronze shoe.
    stonework=Geo('京师学堂 | 石梁挂板及凹缝',c)
    edges=(-3.685,-1.785,0,1.785,3.685)
    course=[(LOWER,5.494),(-38.095,5.494),(-38.095,5.685),
            (-38.5,5.685),(-38.5,6.275),(LOWER,6.275)]
    for x0,x1 in zip(edges,edges[1:]):
        stonework.box((x0+x1)*.5,(UPPER-38.5)*.5,6.623,x1-x0-.006,
                      -38.5-UPPER,.648,corn)
        pts=[(x,y,z) for x in (x0+.003,x1-.003) for y,z in course]
        caps=[tuple(range(5,-1,-1)),tuple(range(6,12))]
        shell=[(i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6)]
        stonework.mesh(pts,caps+shell,corn)
    stonework.box(0,-38.559,6.287,7.364,.118,.024,lining)
    stonework.get(.0026,3)
    # Recessed backing at the panel cuts, including the underside return.
    # The centre expansion joint otherwise sees daylight behind the soffit.
    joint=Geo('京师学堂 | 缝内密封及折返',c)
    for x in edges[1:-1]:
        joint.box(x,LOWER+.016,5.885,.006,.018,.78,lining)
        joint.box(x,UPPER+.016,6.623,.006,.018,.648,lining)
        joint.box(x,-38.36,5.514,.006,.53,.017,lining)
    joint.get()

def _jamb(g,x,y,z,u,v,profile,mat):
    # Twelve mitres in a single swept section, including the inward returns.
    # s = width from centre, t = shoulder position, r = top, q = step height.
    s,t=u,u-.305
    r,q=v,v-.171
    verts=[]
    for a,d in profile:
        p=[(-t-a,-r-a),(t+a,-r-a),(t+a,-q-a),(s+a,-q-a),
           (s+a,q+a),(t+a,q+a),(t+a,r+a),(-t-a,r+a),
           (-t-a,q+a),(-s-a,q+a),(-s-a,-q-a),(-t-a,-q-a)]
        verts.extend((x+xx,y-d,z+zz) for xx,zz in p)
    faces=[]
    for k in range(len(profile)):
        for j in range(12):
            a,b=k*12,((k+1)%len(profile))*12
            i=(j+1)%12
            faces.append((a+j,a+i,b+i,b+j))
    g.mesh(verts,faces,mat)

def window(g,x,y,z,step,stone,mat):
    """Blue-grey folded metal against the buff spandrel above the south door."""
    section=((.031,0),(.031,.014),(.028,.018),(.024,.019),(-.024,.019),
             (-.028,.018),(-.031,.014),(-.031,0))
    _jamb(g,x,y,z,step*.5-.568,.483,section,mat)
    g.box(x,y-.037,z+.616,step-.962,.074,.098,stone)

def pilaster(g,x,stone,inside):
    """Recess the slot in the head of the portal pier, with a real reveal."""
    u,v=.53,.945
    # One front slab with an open rectangular recess and a bevelled rim.
    p=[]
    for a,b,depth in ((u,v,.635),(u,v,.773),(u-.009,v-.009,.782),
                      (.133,.345,.782),(.124,.336,.773),(.124,.336,.674)):
        p.extend((x+dx,-38-depth,5.998+dz) for dx,dz in [(-a,-b),(a,-b),(a,b),(-a,b)])
    f=[]
    for k in range(5):
        for j in range(4):
            a=k*4
            i=(j+1)%4
            f.append((a+j,a+i,a+4+i,a+4+j))
    f.extend([(3,2,1,0),(20,21,22,23)])
    g.mesh(p,f,stone)
    g.box(x,-38.708,3.282,.881,.146,3.451,stone)
    g.box(x,-38.787,3.282,.28,.012,3.44,inside)

def build(c,corn,lining):
    from base import Geo,Matrix
    _lintel(c,corn,lining)
    patina=_alloy('乌铜底板','303035','504746',.43,.575,.00059,27.5)
    edges=_alloy('背板折边 • 深色氧化层','25272b','41424b',.62,.514,.00043,31)
    flanks=_alloy('暗铜字侧','323236','63605e',.64,.478,.00032,35)
    burnished=_alloy('阳文 • 磨铜','c58863','efbc95',.565,.366,.00030,29)
    trim=_alloy('缠回纹 • 红铜','ab704f','e2a888',.57,.404,.00036,28)
    iron=_alloy('背架 • 黑褐包浆','25221e','564335',.59,.51,.00078)
    brass=_alloy('东墙 • 黄铜字','c19556','f4cf88',.65,.333,.0005)
    data=json.loads(CACHE.read_text(encoding='utf-8'))
    tf=Matrix.Translation((0,PY,PZ))@Matrix.Rotation(PITCH,4,'X')
    def mount(g,bevel=0,segments=2):
        obj=g.get(bevel,segments)
        obj.matrix_world=tf
        return obj
    plate=Geo('堂额 | 斜挂铜胎 • 正面 Y=0',c)
    plate.box(0,STOCK*.5,0,W,STOCK,H,patina)
    _returns(plate,edges)
    board=mount(plate,.0032,4)
    board['Estimated pitch (deg)']=16.
    board['Estimated thickness (m)']=STOCK
    board['Reference']='Visual estimates from campus photographs. Hidden supports reconstructed.'
    details=Geo('堂额 | 四隅斜接 • 双钩连回纹',c)
    _frame(details,trim)
    _returns(details,flanks)
    mount(details,.00145,3)
    frame=Geo('堂额 | 背面承托 • 斜截榫肩',c)
    anchor=Geo('堂额 | 墙面锚板',c)
    for side in (-1,1):
        x=side*W/4
        _support(frame,anchor,x,UPPER,.478,.551,iron)
        _support(frame,anchor,x,LOWER,-H/2,-H/2+.077,iron)
        # Seat under the lower edge and the stem of the ornamental shoe.
        frame.box(x,.046,-H/2-.008,.084,.116,.016,iron)
        for part,face,depth,root in [('如意胎',flanks,.012,-.012),
                                     ('如意纹',burnished,.00134,-.024)]:
            g=Geo('堂额 | '+part+(' • 东' if side==1 else ' • 西'),c)
            _cast(g,data[part],face,flanks,UNIT,40-x/UNIT,200-370,root,depth,part=='如意胎')
            mount(g)
    mount(frame,.0018,3)
    anchor.get(.0011,2)
    for i,ch in enumerate('京師學堂'):
        g=Geo('堂额 | 阳文 • '+ch,c)
        _cast(g,data[ch],burnished,flanks)
        obj=mount(g)
        obj['Cast from local Y (m)']=0.
        obj['Estimated relief (m)']=UNIT*CAST[-1][1]
        # The same four inscriptions run vertically up the east brick pier.
        # This is a separate, larger brass casting on the return wall.
        _,pts,_,_=data[ch]
        xs,ys=zip(*[(x,y) for x,y,k in pts])
        g=Geo('京师学堂 | 东墙 • '+ch,c)
        _cast(g,data[ch],brass,flanks,.00593,(min(xs)+max(xs))*.005,
              (min(ys)+max(ys))*.005,0,.0083)
        east=g.get()
        east.matrix_world=Matrix.Translation((13.8,-32.84,15.58-i*1.755))@Matrix.Rotation(pi/2,4,'Z')
