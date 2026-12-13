"""Reconstructed Haidian exterior parcels. Dimensions/positions from rectified campus plan, in metres.
The neighbourhood is organized into connected road-bounded open blocks and paired campus streets.
"""
from base import *
import json
# cx cy w d floors wall type • B brick, W plaster, S dark brick, L warm grey, P pink, U cool grey.
# Multiple pieces of a building are independent wings and share roof and wall vocabulary.
SHAPES=[]
def plan():
    SHAPES.clear()
    def b(a,x,y,w,d,f,k='W',roof='plain'):
        SHAPES.append((a,x,y,w,d,f,k,roof))
    # South dormitory belt from Xingtan Road, four sections separated by cross-courts.
    for i,x in enumerate((-644,-569,-489,-419,-336,-248)):
        b('学%d楼'%(10+i),x,-34,65 if i!=5 else 83,14.4,6,'B' if 1<i<5 else 'L','red' if i in (2,3,4) else 'plain')
    for i,x in enumerate((-529,-453,-377,-303)):
        b('宿舍楼梯间%02d'%i,x,-34,13.5,19.3,6,'B','red')
    b('学16楼 • 南楼',-274,9,136,17,12,'U')
    for i,x in enumerate((-332,-216)):
        b('学16楼 • 翼 '+str(i),x,36,20,38,12,'U')
    b('学16楼 • 北庭',-273,24,63,14,2,'L')
    for i,y in enumerate((46,1)):
        b('学%d楼'%(8+i),-416,y,80,15,6,'B','red')
        for x in (-454,-378):b('学%d楼 • 端部'%(8+i),x,y,15.5,32,6,'B','red')
    for x,n in [(-587,18),(-511,17)]:b('学%d楼'%n,x,138,18,97,6,'B','red')
    for y,n in [(180,6),(99,7)]: b('学%d楼'%n,-549,y,57,14,5,'B','red')
    b('学5楼 • 长廊',-675,139,18,91,6,'B','red')
    for y in (101,178):b('学5楼 • 翼部',-649,y,38,18,6,'B','red')
    b('兰蕙公寓',-674,22,24,71,9,'P')
    b('学五学八食堂',-549,23,57,68,3,'L')
    b('学子超市',-504,50,25,23,2,'U')
    b('澡堂',-504,9,24,41,2,'L')
    b('新乐群食堂',-621,5,60,26,3,'W')
    b('锅炉房南站',-609,45,16,26,2,'L')
    # West campus gateway and students' apartments beside the two running tracks.
    for j,y in enumerate((243,310,376,442)):
        b('学%d楼'%(4-j),-663,y,65,18,17,'P')
        b('学%d楼 • 西段'%(4-j),-689,y-15,15,23,17,'P')
        b('学%d楼 • 东段'%(4-j),-638,y-9,17,14,16,'P')
    b('田家炳艺术楼',-660,483,66,31,12,'P')
    b('田家炳艺术楼 • 东塔',-641,474,25,19,14,'P')
    b('学生发展中心',-508,499,80,31,3,'S','slate')
    b('保卫处',-572,496,38,20,3,'L')
    b('后勤办公楼',-443,497,31,23,3,'W')
    b('环境学院 • 南楼',-391,507,52,13,6,'L')
    b('环境学院 • 东翼',-370,489,11,25,6,'L')
    b('绿园学生活动楼',-319,486,47,40,2,'W')
    b('五号院',-311,449,42,20,3,'U')
    for n,y in enumerate((512,482,451)):
        b(str(n+1)+'号院',-246,y,65,12,3,'B','red')
        b(str(n+1)+'号院 • 西',-273,y-11,11,11,3,'B','red')
        b(str(n+1)+'号院 • 东',-219,y-11,11,11,3,'B','red')
    # North of the library and the classroom quadrants.
    b('教七楼',-107,253,62,17,4,'L','slate')
    b('敬文讲堂',-160,257,29,26,2,'L')
    b('新松公寓',103,215,61,13,6,'P')
    b('校长培训学院',112,245,67,18,9,'U')
    b('留学生公寓 • 东楼',143,294,19,80,9,'W')
    b('留学生公寓 • 北楼',114,334,69,12,6,'W')
    b('专家公寓 • 西楼',83,299,16,50,11,'U')
    b('留学生食堂',112,275,32,24,3,'L')
    b('励耘学苑',157,286,8,97,4,'L')
    b('文印楼',76,146,13,19,2,'L')
    for i,(x,y,w,d) in enumerate(((83,381,94,13),(109,466,58,14),(37,430,14,71),(-10,385,53,13),(-6,463,47,13),(-106,382,88,14),(-106,461,96,15),(-170,420,14,96))):
        b('乐育%d楼'%(i+2),x,y,w,d,6 if i!=2 else 8,'L' if i in (0,3,4,5) else 'P')
    b('物美超市',-94,417,59,16,2,'U')
    b('师大实验小学 • 西楼',-26,552,22,64,4,'P')
    b('师大实验小学 • 南翼',16,524,64,13,4,'L')
    b('师大实验小学 • 北楼',-5,613,74,14,4,'W')
    b('师大实验小学 • 教学楼',19,591,54,14,3,'P')
    b('二公寓',-82,607,38,14,5,'L')
    b('校医院',-143,613,65,21,4,'W')
    b('三食堂',-83,573,42,30,3,'L')
    b('职工食堂',-145,535,55,26,2,'L','red')
    b('实习餐厅',-90,535,42,25,2,'P','red')
    # North scientific corridor and staff housing including biology garden.
    b('化学楼',-576,584,102,24,12,'S')
    for x in (-617,-535):b('化学楼 • 实验翼',x,607,19,26,10,'S')
    b('生地楼',-397,570,137,21,6,'W')
    for x,w in [(-450,34),(-397,20),(-336,15)]: b('生地楼 • 教研翼',x,598,w,40,6,'L')
    b('生地楼 • 北翼',-354,609,38,17,6,'L')
    b('基建楼',-454,649,97,11,3,'L')
    b('档案馆',-593,653,71,24,5,'S','slate')
    b('理科实验附楼',-389,651,32,14,3,'U')
    b('锅炉房',-343,694,42,33,4,'S')
    b('维修院',-418,712,81,16,2,'U')
    b('教工活动室',-425,680,55,16,2,'W')
    b('实验幼儿园',-256,605,55,25,3,'P','red')
    b('实验幼儿园 • 北侧',-254,633,66,16,2,'P')
    b('实验幼儿园 • 东侧',-220,577,15,57,3,'W')
    for j in range(7):
        b('励耘%d楼'%([10,13,9,12,8,11,7][j]),-687,558+j*40,27,22,18 if j<5 else 15,'U')
    for j,y in enumerate((771,801)):
        for i,(x,w) in enumerate(((-580,101),(-452,133),(-318,98))):
            b('励耘%d楼'%(5-2*i+j),x,y,w,15,6,'L')
    for row in range(4):
        for i in range(2):
            b('励耘红楼%d'%(row*2+1+i),-277+i*57,662+row*29,29,13,2,'B','red')
    for n in range(14):
        if n==10:continue
        row=n//3;j=n%3
        if n>=12:j=13-n
        x=(44,-47,-136)[j] if n<12 else (-53,-136)[j]
        w=(84,76,93)[j]
        if n==9:x+=1.25
        b('丽泽%d楼'%([1,2,3,4,5,6,7,10,8,9,0,11,14,13][n]),x,657+row*34,w,14.4,7 if row<2 else 6,'L' if row%2 else 'U')
    b('丽泽12楼',52,793,76,14.4,6,'L')
    # The independent science park, across Xueyuan South Road.
    for i,(x,y,w,d,f) in enumerate([(-632,-127,54,19,3),(-563,-121,68,12,4),(-475,-124,70,16,5),(-407,-126,47,15,4),(-596,-152,84,16,5),(-503,-153,74,18,6),(-423,-163,66,21,8),(-594,-188,101,24,6),(-458,-194,71,23,6),(-581,-222,46,16,3),(-486,-227,108,16,4),(-430,-252,41,14,5)]):
        b('南院科技园 • '+chr(65+i),x,y,w,d,f,'L' if i%3 else 'B')
    for i,(x,y,w,d) in enumerate(((-357,-133,29,53),(-323,-143,28,72),(-351,-177,46,22))):
        b('京师科技大厦 '+str(i+1),x,y,w,d,19 if i<2 else 4,'U')
    return SHAPES
# Reserved footprints for custom-built landmarks and architectural sets. 
RESERVED=[
 ('主楼与图书馆',0,222,111,259),('牡丹园',-102,134,69,79),('生物园',-567,710,192,72),
 ('英东楼',-114,-6,95,61),('京师大厦',106,-2,75,84),('京师广场',0,18,112,139),
 ('教十楼',-115,71,94,23),('教二楼',115,78,92,22),('教八楼',-112,185,87,18),('教四楼',112,185,87,18),
 ('教九楼',-150,128,24,64),('教三楼',150,128,24,64),
 ('体育馆',-416,135,119,88),('东田径场',-428,365,116,198),('两场看台',-493,365,13.5,195),
 ('西田径场',-558,365,116,198),('篮球场',-427,239,114,46),('西侧网球场',-557,239,108,46),('排球与五人制足球场',-317,266,55,99),
 ('京师学堂',-240,265,45,96),('四合院',-278,135,119,104),('科技楼',-292,375,124,112),
 ('演播楼与电子楼',-124,312,113,66),('附小小操场',68,557,39,95)]
def blocked(x,y,pad=0):
    return any(abs(x-u)<w*.5+pad and abs(y-v)<d*.5+pad for _,u,v,w,d,*_ in SHAPES+RESERVED)
from avenues import ROADS,STREETS,APRON
def out(x,y):
    if -710<x<169 and -54<y<822 and (x<99 or y<501):return False
    if -693<x<-290 and -270<y<-99 and y>-.63*(x+720)-86:return False
    return True
def street(x,y,pad=0):
    return any(abs(x-u)<w*.5+pad and abs(y-v)<d*.5+pad for _,u,v,w,d in ROADS) or any(abs(x-u)<w*.5+pad and abs(y-v)<d*.5+pad for u,v,w,d,_ in APRON)
def ledger():
    path=ROOT/'review'/'districts.json'
    path.write_text(json.dumps(dict(units='m',axes=['east','north','up'],origin='Jingshi plaza pavement centre',building_columns=['name','x','y','width','depth','storeys','material family','roof'],wings=SHAPES,landmarks=RESERVED,road_columns=["name","x","y","width","depth","surface","sidewalk","line"],roads=STREETS,aprons=APRON),ensure_ascii=False,indent=1),encoding='utf-8')
