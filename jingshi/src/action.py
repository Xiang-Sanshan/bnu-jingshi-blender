"""Flag with inextensible horizontal ribbons, UV stars and baked cloth poses."""
from base import *
from plaza import FY
import numpy as np
def satin():
    # exact constellation in the flag's own undeformed 30 x 20 drafting grid
    m=flat('旗面 • 朱红涤纶','c31410',.666)
    w=1536;h=1024
    x,y=np.meshgrid((np.arange(w)+.5)*30/w,(np.arange(h)+.5)*20/h)
    im=np.ones((h,w,4),'f');im[:,:,:3]=(.79,.009,.006)
    for a,b,r in [(5,15,3),(10,18,1),(12,16,1),(12,13,1),(10,11,1)]:
        phi=pi/2 if r==3 else atan2(15-b,5-a)
        theta=np.abs((np.arctan2(y-b,x-a)-phi+pi/5)%(2*pi/5)-pi/5)
        keep=np.hypot(x-a,y-b)*np.cos(3*pi/10+pi/10-theta)<=r*cos(pi*.4)
        im[keep,:3]=(1,.696,.032)
    im[x<.24,:3]=(.85,.80,.73)
    im[(x>29.77)|(y<.13)|(y>19.87),:3]*=.81
    tex=bpy.data.images.new('五星旗 • 色织',width=w,height=h,alpha=True,float_buffer=False)
    tex.colorspace_settings.name='Non-Color'
    tex.pixels.foreach_set(im.ravel());tex.update();tex.pack()
    nt=m.node_tree
    pic=node(nt,'ShaderNodeTexImage',-500,140);pic.image=tex;pic.extension='EXTEND'
    p=nt.nodes.get('Principled BSDF')
    seti(nt,p,'Base Color',pic.outputs[0]);seti(nt,p,'Sheen Weight',.125)
    seti(nt,p,'Specular IOR Level',.23)
    light=node(nt,'ShaderNodeBsdfTranslucent',30,-430)
    seti(nt,light,0,pic.outputs[0])
    mix=node(nt,'ShaderNodeMixShader',366,30)
    seti(nt,mix,0,.17);seti(nt,mix,1,p.outputs[0]);seti(nt,mix,2,light.outputs[0])
    out=nt.nodes.get('Material Output');out.location=(580,30);seti(nt,out,0,mix.outputs[0])
    return m
def flag(c):
    w=81;h=55
    u,v=np.meshgrid(np.linspace(0,1,w),np.linspace(0,1,h))
    def solve(t):
        phase=2*pi*t
        travel=u*8.4-phase*5
        a=.26+.075*np.sin(phase*2)+.12*np.sin(phase-2*u)
        flutter=1-.34*np.cos(phase*3)
        yaw=a+(.38+.16*u)*np.sin(travel+.71*v+.21*np.sin(phase))+.145*flutter*np.sin(2*travel+v*3.+np.sin(phase*2))+.075*np.cos(17*u+8*v-9*phase)
        pitch=-.126-.056*np.cos(phase*2)+(.15+.08*u)*np.cos(travel+v*2)-.067*np.sin(travel*2+.66*(1-v))
        def integrate(ang):
            p=np.cumsum(ang,axis=1)
            return 2.88/(w-1)*(p-p[:,0,None])
        x=.093+integrate(np.cos(yaw)*np.cos(pitch))
        y=FY+integrate(np.sin(yaw)*np.cos(pitch))+.045*u*np.cos(v*14-4*phase)
        # Diagonal wrinkles propagate outwards from the halyard. The free hem lags the main fold.
        crease=travel+v*2.14+.34*np.cos(phase*2.0+u*1.4)
        y+=.048*np.sin(pi*u)*np.sin(3*crease+v*8)+.026*u*np.sin(4*crease+4*v)
        y+=.085*u**3*np.cos(2*travel+v*6+.92*np.sin(phase*2+v))
        x-=.068*u**6*(1+np.cos(phase*5-v*6))
        z=15.62+1.92*v+integrate(np.sin(pitch))+.046*u*np.sin(travel*1.3+phase*.5+v*6)-.14*u**2+.058*u**3*np.sin(2*travel+v*4)
        return np.stack([x,y,z],axis=2).reshape((-1,3)).astype('f')
    g=Geo('国旗 | 风的行波',c)
    g.mesh(solve(0).tolist(),[(i,i+1,i+1+w,i+w) for i in range(w*(h-1)) if i%w!=w-1],satin(),True)
    o=g.get();uv=o.data.uv_layers.new(name='旗帜 • 未变形')
    for q in o.data.loops:
        i=q.vertex_index
        uv.data[q.index].uv=(i%w/(w-1),i//w/(h-1))
    o.shape_key_add(name='Tension')
    # Eighty slices around a five-second gust, cyclic with seamless endpoints.
    for k in range(60):
        key=o.shape_key_add(name='Wind %02d'%k)
        key.data.foreach_set('co',solve(k/60).ravel())
        for fr in range(1+2*k-120,1444,120):
            if fr<-2:continue
            for dt,val in ((-2,0),(0,1),(2,0)):
                key.value=val;key.keyframe_insert('value',frame=fr+dt)
    ac=o.data.shape_keys.animation_data.action
    for la in ac.layers:
        for st in la.strips:
            for chan in st.channelbags:
                for curve in chan.fcurves:
                    for p in curve.keyframe_points:p.interpolation='LINEAR'
    o['Fabric']='2.88 x 1.92 m • travel / gravity / edge flutter'
def create():
    c=group('06a | 升旗台 • 行波与织物')
    stone1=stone('汉白玉 • 升旗台','ede5d9',.44,46,.23,.002)
    stone2=stone('汉白玉 • 踏步','dbd4c9',.5,14,.25,.003)
    steel=flat('旗杆 • 拉丝','bcc1bf',.26,.78)
    gold=flat('球顶 • 铜','dcac5c',.31,.72)
    g=Geo('汉白玉旗台 • 栏板与望柱',c)
    for j in range(6):
        g.box(0,FY,.076+j*.145,6.55-.58*j,6.53-.57*j,.149,stone2 if j%2 else stone1)
    for s in (-1,1):
        for x in (-2.16,2.16):
            for j in range(6):
                g.box(x*(1.18-.066*j),FY+s*(3.08-j*.312),.22+j*.073,.36,.34,.44+j*.146,stone1)
        for j in range(7):
            x=s*1.73;y=FY-1.75+j*.58
            g.box(x,y,1.325,.16,.159,1.04,stone1)
            g.box(x,y,1.77,.21,.21,.125,stone2)
            g.rod((x,y,1.78),(x,y,1.95),.128,stone1,12,.072)
            if j<6:
                g.box(x,y+.29,1.23,.125,.53,.51,stone2)
                g.box(x,y+.29,1.56,.15,.53,.11,stone1)
    g.box(0,FY,1.,.96,.96,.37,stone1)
    g.get(.013)
    g=Geo('国旗杆 | 拉索、旗绳',c)
    g.rod((0,FY,1.05),(0,FY,17.83),.128,steel,32,.067)
    for j in range(5):
        z=17.82+.16*j/5
        g.rod((0,FY,z),(0,FY,z+.032),.109*sin((j+.44)*pi/5),gold,24,.109*sin((j+.96)*pi/5))
    for s in (-1,1):
        g.rod((s*.15,FY,1.6),(s*.083,FY,17.72),.007,stone1,6)
        g.rod((0,FY,15.62 if s<0 else 17.54),(.15,FY,15.62 if s<0 else 17.54),.019,steel,8)
    g.get()
    flag(c)
