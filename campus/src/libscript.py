"""Fabricated channel letters and open-work roundel for both library entrances.

All contours are hand-drafted here. No font files, reference images or texture
atlases are required. The metalwork is an architectural interpretation, not an
official reproduction master. Profiles and mounting depths are estimates in m.
The history office's plate identifies the seal script and ornament:
https://www.bnu.edu.cn/bsgs/86908.htm
"""
from math import cos, sin, pi, hypot, ceil
import re

# The drawing plane has x to the right and y down. Each group is an exterior
# followed by its counters. The last group item gives stud positions, checked
# against the actual contours, including the otherwise separate dots and hooks.
# The calligraphy is deliberately asymmetric. Each stroke junction is a single
# sheet of metal, including the delicate turn at the foot of the outer box.
TU = (
    ("""M 38 42 Q 45 55 45 72 L 46 94
        Q 61 75 77 51 Q 95 23 96 21
        Q 82 23 54 34 Q 47 37 42 34 L 38 29
        Q 58 19 91 12 Q 128 6 155 3
        C 182 -1 194 2 204 15 Q 215 31 213 61
        Q 211 84 215 128 C 218 169 218 222 209 255
        Q 203 273 197 278 Q 185 288 171 278
        Q 148 258 124 251 C 98 248 73 257 42 250
        Q 36 249 32 252 Q 18 261 8 253
        C 0 231 -1 193 1 157 Q 0 94 13 69 Q 20 53 38 42
        M 123 19 Q 124 26 113 45 L 104 61
        Q 114 57 121 53 Q 132 48 143 52
        Q 152 55 147 65 C 142 76 135 88 126 106
        Q 154 108 182 124 Q 184 66 177 22
        Q 175 14 162 15 Q 145 15 123 19
        M 114 63 Q 106 65 97 73 L 78 108 L 87 107
        Q 102 92 114 63
        M 46 121 Q 48 129 44 149 Q 43 160 50 168
        Q 68 151 83 120 L 59 120 Q 51 121 46 121
        M 44 178 Q 49 184 59 179 Q 74 173 97 147
        Q 112 149 124 160 Q 136 171 142 163 Q 147 153 138 146
        Q 128 137 103 136 L 117 118 Q 145 119 182 137
        C 186 153 185 211 179 242 Q 174 229 161 228
        Q 140 225 121 229 C 101 230 71 237 45 238
        Q 39 209 44 178""",
      [(23,98),(22,166),(21,232),(77,244),(148,239),
       (190,254),(199,179),(198,93),(190,16),(99,53),(97,124)]),
    ("""M 89 174 Q 104 177 118 184 C 141 196 135 216 121 212
        Q 95 205 89 182 Q 87 178 89 174""",[(103,190),(119,201)]),
)
SHU = (
    ("""M 76 3 C 84 4 101 9 105 18 Q 109 26 105 54 L 104 70
        Q 113 65 122 64 Q 139 62 139 72
        Q 137 90 104 117 L 103 149 Q 132 137 150 139
        Q 180 141 187 156 Q 190 164 184 181
        C 174 208 160 231 139 244 Q 124 251 113 245
        Q 107 241 101 230 L 99 265 Q 98 279 90 285
        Q 81 289 76 279 C 70 265 72 211 74 181
        Q 59 186 44 199 L 24 218 Q 19 222 11 218
        Q 1 214 0 203 Q 0 197 11 186
        Q 34 165 57 130 Q 60 126 50 125
        C 36 123 22 107 20 99 Q 18 90 31 88
        L 75 79 Q 76 65 73 41 Q 70 14 76 3
        M 103 167 L 101 207 Q 102 215 110 214
        Q 135 210 146 167 L 146 163 Q 131 160 103 167""",
      [(89,28),(88,87),(89,158),(86,250),(41,102),
       (27,195),(157,157),(159,196),(125,230)]),
    ("""M 158 71 Q 172 64 190 69 C 208 74 218 85 224 95
        L 231 101 Q 223 100 218 104 L 207 111 Q 198 116 193 109
        L 173 83 Q 166 74 158 71""",[(191,85),(209,99)]),
)
GUAN = (
    ("""M 91 6 Q 100 6 107 14 C 117 25 107 44 103 54
        Q 130 47 141 63 Q 147 69 144 82
        Q 144 92 130 103 Q 118 115 92 123
        Q 106 108 115 84 Q 118 77 111 78
        L 92 83 Q 80 98 78 107 Q 86 112 90 124
        C 91 144 86 166 85 195 Q 104 156 135 129
        Q 141 123 144 123 Q 117 166 107 195
        Q 96 224 90 239 Q 85 248 75 249 L 64 247 Q 60 246 60 239
        L 61 190 Q 64 148 62 126 Q 32 166 11 164
        Q 3 163 1 159 Q 35 116 55 80 Q 72 49 77 26 Q 80 14 91 6""",
      [(91,35),(62,95),(27,145),(74,154),(75,228),(130,79)]),
    ("""M 159 3 Q 181 4 190 15 C 202 26 194 39 180 44
        Q 170 43 159 3""",[(175,17),(184,31)]),
    ("""M 161 35 Q 168 36 170 50 Q 190 46 212 42
        Q 238 37 253 47 Q 265 58 253 69 L 230 83
        Q 241 94 235 109 Q 227 127 207 144 L 198 144
        L 198 162 Q 226 148 246 151 Q 266 153 265 168
        C 264 187 246 211 229 213 Q 217 213 197 221
        L 195 252 Q 194 267 186 275 L 182 278 Q 176 277 173 271 L 171 263
        Q 168 212 172 162 L 172 95 Q 172 82 176 76
        Q 184 77 191 84 L 215 76 Q 227 66 228 57
        Q 209 56 170 68 Q 162 93 147 102
        Q 145 84 152 64 Q 157 42 161 35
        M 195 99 L 197 128 Q 210 121 215 91 Q 207 94 195 99
        M 197 177 Q 198 190 197 206 Q 222 197 231 166
        Q 216 167 197 177""",
      [(158,69),(201,53),(239,55),(185,120),(185,176),
       (183,247),(238,188),(221,114)]),
)


def _loops(drawing):
    """Closed contours from absolute line, quadratic and cubic control points."""
    rings = []
    tokens = iter(re.findall(r'[MLQC]|-?[0-9.]+', drawing))
    for op in tokens:
        end = (float(next(tokens)), float(next(tokens)))
        if op == 'M':
            path = [end]
            rings.append(path)
        elif op == 'L':
            path.append(end)
        else:
            p, a = path[-1], end
            b = (float(next(tokens)), float(next(tokens)))
            c = (float(next(tokens)), float(next(tokens))) if op == 'C' else b
            # Sample by length; remove redundant very short runs at corners.
            n = max(4, ceil((hypot(p[0]-a[0],p[1]-a[1])+hypot(a[0]-b[0],a[1]-b[1])
                             +hypot(c[0]-b[0],c[1]-b[1])) / 5.5))
            for j in range(1,n+1):
                t = j/n
                s = 1.-t
                if op == 'Q':
                    path.append(tuple(s*s*p[k]+2*s*t*a[k]+t*t*b[k] for k in (0,1)))
                else:
                    path.append(tuple(s**3*p[k]+3*s*s*t*a[k]+3*s*t*t*b[k]+t**3*c[k] for k in (0,1)))
    for loop in rings:
        if loop[0] == loop[-1]:
            loop.pop()
    return rings


def _area(r):
    return .5*sum(x*v-z*u for (x,z),(u,v) in zip(r,r[1:]+r[:1]))


def _cap(rings):
    """Triangulate the cut sheet including counters, in the x-z plane."""
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon, delaunay_2d_cdt
    pts = sum(rings,[])
    def positive(t):
        a,b,c = t
        x,z = pts[a]
        u,v = pts[b]
        s,w = pts[c]
        return (a,b,c) if (u-x)*(w-z)>(s-x)*(v-z) else (a,c,b)
    triangles = [positive(t) for t in tessellate_polygon(
        [[Vector((x,z,0.)) for x,z in r] for r in rings])]
    count = len(pts)+2*(len(rings)-1)-2
    area = sum(_area(r) for r in rings)
    if (len(triangles)==count and
        abs(sum(_area([pts[i] for i in t]) for t in triangles)-area) < area*1.e-6):
        return triangles
    # A scanline exactly through a serif can miss a boundary. Retain all
    # constraints in this case and use parity to remove the counters.
    edges = []
    i = 0
    for r in rings:
        edges.extend((i+j,i+(j+1)%len(r)) for j in range(len(r)))
        i += len(r)
    _,_,faces,orig,_,_ = delaunay_2d_cdt([Vector(v) for v in pts],edges,[],1,1.e-7)
    def inside(x,z):
        return sum(1 for r in rings for (a,b),(u,v) in zip(r,r[1:]+r[:1])
                   if (b>z)!=(v>z) and x<a+(u-a)*(z-b)/(v-b)) % 2
    result = []
    for f in faces:
        t = [orig[k][0] for k in f]
        if inside(*(sum(pts[k][j] for k in t)/3 for j in (0,1))):
            result.append(positive(t))
    return result


def _insets(r,extent):
    """Each ring keeps its topology. Limit the mitres at brush tips."""
    vec = []
    for i,(x,y) in enumerate(r):
        a,b = r[i-1]
        u,v = r[(i+1)%len(r)]
        l,h = hypot(x-a,y-b),hypot(u-x,v-y)
        ax,ay,bx,by = (x-a)/l,(y-b)/l,(u-x)/h,(v-y)/h
        k = 1/max(.002,1+ax*bx+ay*by)
        dx,dy = -(ay+by)*k,(ax+bx)*k
        factor = min(1.,min(1.85,.43*min(l,h)/extent)/max(.01,hypot(dx,dy)))
        vec.append((dx*factor,dy*factor))
    return vec


def _submit(g,pts,faces,materials,smooth):
    first = len(g.f)
    g.mesh(pts,faces,materials[0])
    for m in materials:
        if m not in g.m:
            g.m.append(m)
    g.idx[first:] = [g.m.index(m) for m in materials]
    g.sm[first:] = smooth


def _press(g,rings,profile):
    """One watertight blank. A profile contains (stand-off, inset, finish)
    triples. The local distance d points away from the stone, i.e. toward -Y.
    """
    loops,mitres,edges = [],[],[]
    n = 0
    extent = max(item[1] for item in profile)
    for i,ring in enumerate(rings):
        r = ring if (_area(ring)>0)==(i==0) else ring[::-1]
        loops.append(r)
        mitres.append(_insets(r,extent))
        edges.extend((n+j,n+(j+1)%len(r)) for j in range(len(r)))
        n += len(r)
    points,faces,materials,smooth = [],[],[],[]
    for row,(d,inset,m) in enumerate(profile):
        rowloops = [[(x+inset*dx,z+inset*dz) for (x,z),(dx,dz) in zip(r,uv)]
                    for r,uv in zip(loops,mitres)]
        points.extend((x,-d,z) for r in rowloops for x,z in r)
        k = row*n
        if row:
            faces.extend((k-n+a,k-n+b,k+b,k+a) for a,b in edges)
            materials.extend([m]*n)
            smooth.extend([True]*n)
        if not row or row==len(profile)-1:
            tri = _cap(rowloops)
            faces.extend((k+a,k+b,k+c) if row else (c,b,a) for a,b,c in tri)
            materials.extend([m]*len(tri))
            smooth.extend([False]*len(tri))
    _submit(g,points,faces,materials,smooth)


def _turn(g,x,z,profile,n=20,annulus=False):
    """Lathed solid mount or closed annular trim, with a stepped cross section."""
    directions = [(cos(2*pi*j/n),sin(2*pi*j/n)) for j in range(n)]
    points,faces,materials,smooth = [],[],[],[]
    for i,(r,d,m) in enumerate(profile):
        points.extend((x+r*c,-d,z+r*s) for c,s in directions)
        if i or annulus:
            a,b = (i-1)%len(profile)*n,i*n
            faces.extend((a+j,a+(j+1)%n,b+(j+1)%n,b+j) for j in range(n))
            materials.extend([m]*n)
            smooth.extend([profile[i-1][1] != d]*n)
    if not annulus:
        faces.extend((tuple(reversed(range(n))),tuple(range(len(points)-n,len(points)))))
        materials.extend((profile[0][2],profile[-1][2]))
        smooth.extend((False,False))
    _submit(g,points,faces,materials,smooth)


BACK = .036
FACE = .183


def _foot(g,x,z,metals,r=.036):
    # EPDM washer seated on the wall, sleeve, then a small bearing flange.
    _,_,side,base,seal = metals
    _turn(g,x,z,((r,0,seal),(r,.004,seal),(.94*r,.006,seal),
                 (.56*r,.006,base),(.56*r,.011,base),(.45*r,.012,side),
                 (.45*r,.029,side),(.79*r,.029,base),(.79*r,BACK,base)))


def _relief(back,front,r,metals):
    face,edge,side,base,_ = metals
    return ((back,r*.6,base),(back+r,0,side),(front-r,0,side),
            (front-.28*r,.28*r,edge),(front,r,face))


def _name(g,posts,zz,metals):
    face,edge,side,base,seal = metals
    # Rolled dark back seam, 120 mm brushed return and a small rolled bright
    # lip. The visible sheet turns in gradually over the last 8 mm.
    profile = ((BACK,.005,base),(.038,.0035,base),(.043,.0035,base),
               (.045,.0014,seal),(.048,.0002,side),(.168,.0002,side),
               (.1695,.0012,base),(.171,.0002,edge),(.176,0,edge),
               (.179,.0009,edge),(.181,.0026,edge),(.1825,.005,edge),
               (FACE,.008,face))
    for art,xmid,zmid,dx,dy,sx,sz in (
        (TU,-1.88,.0,108,142,.00794,.00899),
        (SHU,1.72,-.003,112,144,.00731,.00908),
        (GUAN,5.35,.035,133,140,.00811,.00922)):
        def position(x,y):
            return (xmid+(x-dx)*sx,zz+zmid+(dy-y)*sz)
        for drawing,feet in art:
            _press(g,[[position(*p) for p in path] for path in _loops(drawing)],profile)
            for p in feet:
                _foot(posts,*position(*p),metals)


# Raised ring lettering. The small alphabet is drafted for this single
# inscription, including the square terminals, open G, and narrower numerals.
TYPE = {
'B': """M 0 0 L 20 0 Q 31 0 31 9 Q 31 14 26 17
        Q 33 19 33 26 Q 33 36 21 36 L 0 36
        M 10 7 L 10 14 L 17 14 Q 21 14 21 10.5 Q 21 7 17 7
        M 10 21 L 10 29 L 18 29 Q 23 29 23 25 Q 23 21 18 21""",
'E': 'M 0 0 L 29 0 L 29 8 L 10 8 L 10 14 L 27 14 L 27 21 L 10 21 L 10 28 L 30 28 L 30 36 L 0 36',
'I': 'M 0 0 L 10 0 L 10 36 L 0 36',
'J': """M 18 0 L 28 0 L 28 22 Q 28 37 14 37 Q 0 37 0 24 L 10 23
        Q 10 29 14 29 Q 18 29 18 23""",
'N': 'M 0 0 L 10 0 L 23 19 L 23 0 L 33 0 L 33 36 L 23 36 L 10 17 L 10 36 L 0 36',
'G': """M 35 10 L 25 12 Q 23 7 18 7 Q 10 7 10 18 Q 10 29 19 29 Q 23 29 26 27
        L 26 23 L 18 23 L 18 16 L 35 16 L 35 31 Q 28 37 18 37
        Q 0 37 0 18 Q 0 -1 19 -1 Q 32 -1 35 10""",
'O': """M 0 18 Q 0 -1 18 -1 Q 36 -1 36 18 Q 36 37 18 37 Q 0 37 0 18
        M 10 18 Q 10 29 18 29 Q 26 29 26 18 Q 26 7 18 7 Q 10 7 10 18""",
'R': """M 0 0 L 21 0 Q 33 0 33 11 Q 33 19 24 21 Q 28 22 30 26 L 36 36 L 24 36
        L 18 25 Q 17 22 14 22 L 10 22 L 10 36 L 0 36
        M 10 7 L 10 15 L 17 15 Q 23 15 23 11 Q 23 7 17 7""",
'M': """M 0 0 L 14 0 L 20 22 L 26 0 L 40 0 L 40 36 L 31 36 L 31 12
        L 24 36 L 16 36 L 9 12 L 9 36 L 0 36""",
'A': """M 0 36 L 13 0 L 26 0 L 39 36 L 28 36 L 26 30 L 13 30 L 11 36
        M 15 22 L 24 22 L 19.5 9""",
'L': 'M 0 0 L 10 0 L 10 28 L 29 28 L 29 36 L 0 36',
'U': """M 0 0 L 10 0 L 10 22 Q 10 29 17 29 Q 24 29 24 22 L 24 0 L 34 0
        L 34 22 Q 34 37 17 37 Q 0 37 0 22""",
'V': 'M 0 0 L 11 0 L 19 25 L 27 0 L 38 0 L 25 36 L 13 36',
'S': """M 32 10 L 22 11 Q 22 6 16 6 Q 11 6 11 9 C 11 14 34 11 34 24
        Q 34 37 16 37 Q 1 37 0 25 L 10 24 Q 11 30 17 30 Q 23 30 23 26
        C 23 20 1 24 1 10 Q 1 -1 16 -1 Q 30 -1 32 10""",
'T': 'M 0 0 L 34 0 L 34 9 L 22 9 L 22 36 L 12 36 L 12 9 L 0 9',
'Y': 'M 0 0 L 12 0 L 20 13 L 28 0 L 40 0 L 25 22 L 25 36 L 15 36 L 15 22',
'1': 'M 0 8 Q 10 6 14 0 L 23 0 L 23 36 L 13 36 L 13 13 Q 7 17 0 17',
'9': """M 1 27 L 11 26 Q 11 30 16 30 Q 22 30 22 20 Q 19 24 13 24
        Q 0 24 0 12 Q 0 -1 15 -1 Q 32 -1 32 17 Q 32 37 16 37 Q 3 37 1 27
        M 10 12 Q 10 18 15 18 Q 21 18 21 12 Q 21 6 15 6 Q 10 6 10 12""",
'0': """M 0 18 Q 0 -1 16 -1 Q 32 -1 32 18 Q 32 37 16 37 Q 0 37 0 18
        M 10 18 Q 10 30 16 30 Q 22 30 22 18 Q 22 6 16 6 Q 10 6 10 18""",
'2': """M 0 36 Q 1 27 12 20 C 16 17 22 13 22 10 Q 22 6 17 6
        Q 12 6 11 13 L 1 12 Q 1 -1 17 -1 Q 32 -1 32 10 Q 32 16 26 21
        L 16 28 L 33 28 L 33 36""",
}


def _clearance(x,z):
    """Space to the closest masonry joint on either facade."""
    sx = abs((x-.074+.5375)%1.075-.5375)
    origin = 9.619 if z<14. else 14.307
    sz = abs((z-origin+.3595)%.719-.3595)
    return min(sx,sz)-.00665


def _fix(posts,rings,m,r,count):
    """Find seats inside narrow metal strokes, away from open stone joints.

    Horizontal chords are sampled in the actual cut shape, including holes.
    Start in the widest metal, then spread the remaining studs along the part.
    """
    outline = rings[0]
    bottom,top = min(y for x,y in outline),max(y for x,y in outline)
    steps = max(8,min(48,ceil((top-bottom)/r)))
    segments = [(x,y,u-x,v-y) for ring in rings
                for (x,y),(u,v) in zip(ring,ring[1:]+ring[:1])]
    candidates = []
    for i in range(steps):
        z = bottom+(i+.5)*(top-bottom)/steps
        hits = sorted(x+dx*(z-y)/dy for x,y,dx,dy in segments if (y<z)!=(y+dy<z))
        for a,b in zip(hits[::2],hits[1::2]):
            for frac in ((.5,) if b-a<2.5*r else (.5,.28,.72)):
                x = a+frac*(b-a)
                span = _clearance(x,z)
                if span<=.0018:
                    continue
                for u,v,dx,dy in segments:
                    t = max(0.,min(1.,((x-u)*dx+(z-v)*dy)/(dx*dx+dy*dy)))
                    span = min(span,hypot(x-u-t*dx,z-v-t*dy)-.0009)
                if span>.0018:
                    candidates.append((min(r,span),x,z))
    selected = []
    for j in range(count):
        def score(candidate):
            radius,u,v = candidate
            return radius*min((hypot(u-a,v-b) for a,b in selected),default=1.)
        radius,x,z = max(candidates,key=score)
        if any(hypot(x-u,z-v)<r*2 for u,v in selected):
            break
        _foot(posts,x,z,m,radius)
        selected.append((x,z))


def _rim(g,posts,x,z,m):
    face,edge,side,base,seal = m
    # Two independent hollow annuli. No disc, backing ribbon or coloured
    # band under the English letters. The real granite shows between them.
    for low,high,n in ((.954,1.007,12),(1.267,1.326,16)):
        profile = ((low+.004,BACK,base),(high-.004,BACK,base),
                   (high,.044,base),(high,.144,side),(high-.001,.147,edge),
                   (high-.004,.149,face),(low+.004,.149,face),
                   (low+.001,.147,edge),(low,.144,edge),(low,.044,side))
        _turn(g,x,z,profile,192,True)
        radius = .5*(low+high)
        for j in range(n):
            a = (j+.5)*2*pi/n
            def seat(k):
                return (x+radius*sin(a+k*.009),z+radius*cos(a+k*.009))
            k = next(i for i in (0,1,-1,2,-2,3,-3,4,-4,5,-5,6,-6,7,-7,8,-8)
                     if _clearance(*seat(i))>.014)
            _foot(posts,*seat(k),m,.014)
    raised = _relief(BACK,.156,.0018,m)
    outlines = {c:_loops(p) for c,p in TYPE.items()}
    widths = {c:max(x for x,_ in loops[0]) for c,loops in outlines.items()}
    # Optical spacing. The date reads left to right on the lower arc.
    for text,halfarc,scale,sgn in (('BEIJING NORMAL UNIVERSITY',2.204,.00485,1),
                                   ('1902',.344,.00492,-1)):
        advances = [widths.get(c,17)+10 for c in text]
        start = 0
        for c,w in zip(text,advances):
            theta = ((2*start+w)/sum(advances)-1)*halfarc
            start += w
            if c == ' ':
                continue
            def bend(u,v):
                radius = 1.136+sgn*(18-v)*scale
                a = theta+(u-widths[c]/2)*scale/1.136
                return (x+radius*sin(a),z+sgn*radius*cos(a))
            rings = [[bend(*p) for p in loop] for loop in outlines[c]]
            _press(g,rings,raised)
            _fix(posts,rings,m,.011,2)


# Pierced clapper with the handle, crown and four short prongs cut as one.
BELL = """M -100 148 L -81 -102 Q -65 -111 -33 -116
    C -30 -161 -18 -180 0 -180 C 18 -180 30 -161 33 -116
    Q 65 -111 81 -102 L 100 148 Q 0 103 -100 148
    M -27 -117 Q -22 -174 0 -174 Q 22 -174 27 -117 L 15 -118
    Q 13 -164 0 -164 Q -13 -164 -15 -118
    M -10 -119 L 10 -119 Q 8 -159 0 -159 Q -8 -159 -10 -119
    M -73 -100 Q 0 -74 73 -100 Q 51 -107 35 -109
    L 39 -99 L 34 -99 L 29 -110 L 17 -112 L 18 -98 L 13 -98 L 12 -112
    Q 0 -113 -12 -112 L -13 -98 L -18 -98 L -17 -112
    L -29 -110 L -34 -99 L -39 -99 L -35 -109 Q -51 -107 -73 -100
    M -76 -96 Q 0 -65 76 -96 L 94 139 Q 0 100 -94 139"""
SEAL = (
    # 北, 京. Each independent outboard stroke is fixed to its own sleeves.
    ("""M -153 -36 Q -142 -36 -137 -31 Q -132 -35 -119 -36 L -117 -30
        L -122 -29 Q -120 -7 -117 30 Q -118 34 -123 31 L -127 -29 L -134 -26
        L -133 31 Q -136 35 -139 31 L -140 -26 L -146 -29 L -149 31
        Q -153 35 -155 30 L -151 -30 L -154 -31""",
     [(-149,-21),(-152,22),(-136.6,22),(-136.7,-23),(-124,-21),(-120.5,22)]),
    ("""M 113 -29 Q 128 -31 132 -38 L 137 -38 Q 144 -31 156 -29
        Q 160 -26 156 -24 Q 144 -24 135 -31 Q 124 -24 113 -24 Q 110 -26 113 -29""",
     [(120,-27.6),(149,-27.6)]),
    ("""M 119 -14 Q 119 -21 135 -21 Q 151 -21 151 -14 Q 151 -5 138 -5 L 138 -1
        Q 150 1 152 31 Q 151 36 147 33 Q 144 6 138 5 L 138 32 Q 136 35 132 32 L 132 5
        Q 126 6 123 33 Q 119 36 118 31 Q 120 1 132 -1 L 132 -5 Q 119 -5 119 -14
        M 124 -13 Q 124 -10 135 -10 Q 146 -10 146 -13 Q 146 -16 135 -16 Q 124 -16 124 -13""",
     [(121.5,26),(135,21),(148.5,26),(122.5,-13),(147.5,-13)]),
)
MARKS = (
    # 師大 in the centre of the bell.
    """M -24 -58 L -19 -58 L -18 -54 Q -4 -55 -4 -47 Q -4 -40 -18 -41
       L -18 -38 Q -4 -39 -4 -30 Q -4 -23 -24 -24
       M -18 -49 L -18 -45 Q -9 -44 -9 -47 Q -9 -50 -18 -49
       M -18 -34 L -18 -29 Q -10 -28 -10 -31 Q -10 -35 -18 -34""",
    """M -2 -54 L 27 -54 L 27 -48 L 16 -48 L 16 -44 Q 27 -44 27 -38 L 27 -27
       L 22 -27 L 21 -38 L 16 -38 L 15 -23 L 9 -23 L 9 -38 L 4 -38 L 3 -27 L -2 -27
       L -2 -38 Q -2 -44 9 -44 L 9 -48 L -2 -48""",
    """M -4 -12 Q 0 -15 4 -12 L 5 -7 L 22 -7 Q 26 -7 27 -2 L 35 29 Q 33 33 28 31
       L 19 0 L 10 0 Q 12 15 17 28 Q 13 33 10 29 Q 6 25 2 0
       L -2 0 Q -6 25 -10 29 Q -13 33 -17 28 Q -12 15 -10 0
       L -19 0 L -28 31 Q -33 33 -35 29 L -27 -2 Q -26 -7 -22 -7 L -5 -7""",
)
# Paired volutes with a separate central knot at the skirt. Drawn as bands,
# not round tubes. Negative space remains visible between the turns.
CURLS = (
    """M 3 49 Q 18 67 34 63 C 45 49 57 57 56 65 Q 55 72 44 70
       Q 54 82 63 68 C 71 53 82 69 68 76 Q 64 78 65 82
       C 82 72 88 98 74 99 Q 67 100 66 93 Q 73 98 77 92 Q 80 82 69 84
       Q 58 87 73 111 L 86 127 Q 85 132 76 127
       C 57 111 56 92 38 96 Q 36 111 50 101 Q 53 99 54 107 Q 55 114 51 116
       Q 52 108 49 110 Q 33 117 32 98 Q 30 86 54 90
       Q 60 89 59 81 Q 45 82 33 69 Q 18 75 1 54
       L 3 49 M 40 64 Q 46 68 52 65 Q 48 58 40 64""",
    """M 1 77 C 20 61 40 87 20 92 Q 5 95 5 98 Q 21 104 17 116
       L 13 116 Q 16 109 1 102 L 1 94 Q 4 88 20 86 Q 26 77 3 82""",
)


def _clapper(g,posts,x,z,m):
    face,edge,side,base,seal = m
    unit = .00467
    def p(u,v):
        return (x+unit*u,z-unit*v)
    def press(shape,form,flip=1,stud=0.,count=2):
        rings = [[p(flip*a,b) for a,b in r] for r in _loops(shape)]
        _press(g,rings,form)
        if stud:
            _fix(posts,rings,m,stud,count)
    press(BELL,_relief(BACK,.159,.0012,m),stud=.0075,count=12)
    for shape,feet in SEAL:
        press(shape,_relief(BACK,.149,.0012,m))
        for u,v in feet:
            _foot(posts,*p(u,v),m,.0068)
    for shape in MARKS:
        press(shape,_relief(BACK,.161,.0012,m),stud=.007)
    # The rows of bosses follow the curved shoulders rather than a square grid.
    for s in (-1,1):
        for row,(h,l) in enumerate(((-61,36),(-11,37),(36,41))):
            for j in range(3):
                u = l+14*j
                px,pz = p(s*u,h-(u*.054)**2)
                # Seat each boss independently behind its own turned head.
                for offset in (0,.005,-.005,.010,-.010,.015,-.015):
                    if _clearance(px,pz+offset)>.007:
                        break
                _foot(posts,px,pz+offset,m,.0068)
                _turn(g,px,pz,((.020,BACK,base),(.020,.145,side),
                              (.018,.148,edge),(.013,.151,face),(.009,.149,face)),14)
        for h,l in ((-52,30),(-3,36)):
            for j in range(3):
                u = l+14*j
                h0 = h-(u*.054)**2
                def bend(a,b):
                    return p(s*(u+a+.07*b),h0+b-a*u*.0058)
                fret = [(0,0),(12,0),(12,6),(5,6),(5,4),(9,4),(9,2),
                        (2,2),(2,9),(12,9),(12,20),(0,20),(0,14),(7,14),
                        (7,16),(3,16),(3,18),(10,18),(10,11),(0,11)]
                rings = [[bend(a,b) for a,b in fret]]
                _press(g,rings,_relief(BACK,.135,.0007,m))
                _fix(posts,rings,m,.0032,2)
        press(CURLS[0],_relief(BACK,.151,.0009,m),s,.006,4)
        press(CURLS[1],_relief(BACK,.151,.0009,m),s,.006,2)


def finishes():
    """Slight sheet undulation plus much finer directional brushing.

    All sampling is in local metres. Light, occlusion and reflections come
    from the scene; the sign has no self-light or camera-dependent shading.
    """
    from base import flat,node,seti
    def steel(title,c,rough,m,roll):
        material = flat('馆铭 / '+title,c,rough,m)
        nt = material.node_tree
        bs = nt.nodes.get('Principled BSDF')
        loc = node(nt,'ShaderNodeTexCoord',-1170,160).outputs['Object']
        ripple = node(nt,'ShaderNodeTexNoise',-860,280)
        seti(nt,ripple,'Vector',loc)
        seti(nt,ripple,'Scale',1.87)
        seti(nt,ripple,'Detail',1.1)
        seti(nt,ripple,'Roughness',.38)
        stretch = node(nt,'ShaderNodeVectorMath',-888,-110,operation='MULTIPLY')
        seti(nt,stretch,0,loc)
        seti(nt,stretch,1,(23.,58.,945.))
        grain = node(nt,'ShaderNodeTexNoise',-680,-126)
        seti(nt,grain,'Vector',stretch.outputs[0])
        seti(nt,grain,'Scale',1.)
        seti(nt,grain,'Detail',.85)
        polish = node(nt,'ShaderNodeMapRange',-415,375)
        seti(nt,polish,0,grain.outputs[0])
        seti(nt,polish,'To Min',rough*.902)
        seti(nt,polish,'To Max',rough*1.098)
        seti(nt,bs,'Roughness',polish.outputs[0])
        broad = node(nt,'ShaderNodeBump',-416,38)
        seti(nt,broad,'Height',ripple.outputs[0])
        seti(nt,broad,'Strength',.42)
        seti(nt,broad,'Distance',roll)
        fine = node(nt,'ShaderNodeBump',-205,-102)
        seti(nt,fine,'Height',grain.outputs[0])
        seti(nt,fine,'Strength',.13)
        seti(nt,fine,'Distance',.000018)
        seti(nt,fine,'Normal',broad.outputs['Normal'])
        seti(nt,bs,'Normal',fine.outputs['Normal'])
        return material
    return (steel('冷轧钢 · 抛光面','d5d5d5',.167,.92,.0028),
            flat('馆铭 / 亮边 · 折弯','dbdbdb',.113,.96),
            steel('发丝钢 · 侧围','ababab',.274,.916,.0034),
            flat('馆铭 / 暗钢 · 背衬及套筒','858585',.368,.84),
            flat('馆铭 / 橡胶垫圈','292929',.75))


def install(create_geo,zz,metals):
    """Batches use exactly the same local outward axis for either entrance."""
    plates = create_geo('图书馆 · 卷边与字壳')
    posts = create_geo('贴墙垫片 · 连接套筒及承托压盘')
    rim = create_geo('校徽 · 双空环与校名年款')
    bell = create_geo('校徽 · 木铎金声与篆文')
    _name(plates,posts,zz,metals)
    _rim(rim,posts,-5.84,zz,metals)
    _clapper(bell,posts,-5.84,zz,metals)
    for geo in (plates,posts,rim,bell):
        # Protect flat cap normals from bevel interpolation. Auto-sharp may
        # rebuild face flags as well as edges, so reapply our per-face mask
        # after the angle pass. This also keeps annular flanges plane.
        smooth = tuple(geo.sm)
        obj = geo.get()
        if hasattr(obj.data,'set_sharp_from_angle'):
            obj.data.set_sharp_from_angle(angle=.74)
        obj.data.polygons.foreach_set('use_smooth',smooth)
        obj.data.update()


