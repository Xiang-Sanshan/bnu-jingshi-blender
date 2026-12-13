from base import *
def optix():
    p=bpy.context.preferences.addons['cycles'].preferences
    try:
        p.compute_device_type='OPTIX'
        p.get_devices()
        for d in p.devices:d.use=(d.type=='OPTIX')
        if any(d.use for d in p.devices):S.cycles.device='GPU'
    except Exception as e: print(e)
def lighting(shots):
    S.render.engine='CYCLES'
    optix()
    cy=S.cycles
    cy.samples=64;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.denoising_use_gpu=True
    cy.denoising_prefilter='ACCURATE';cy.denoising_input_passes='RGB_ALBEDO_NORMAL'
    cy.use_adaptive_sampling=True;cy.adaptive_threshold=.026
    cy.max_bounces=5;cy.diffuse_bounces=2;cy.glossy_bounces=3;cy.transmission_bounces=4
    cy.transparent_max_bounces=6;cy.sample_clamp_indirect=3.
    cy.use_animated_seed=False
    S.render.resolution_x=3840;S.render.resolution_y=2160;S.render.resolution_percentage=100
    S.render.fps=24;S.render.fps_base=1;S.frame_start=1;S.frame_end=1440
    S.render.use_persistent_data=True
    S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGB'
    S.render.filepath='//frames/Wind_'
    S.render.use_motion_blur=True; S.render.motion_blur_shutter=.43
    S.view_settings.view_transform='AgX'
    S.view_settings.look='AgX - Medium High Contrast'
    S.view_settings.exposure=-.28
    world=bpy.data.worlds.new('薄暮与晨辉 | 日照时刻表')
    S.world=world;world.use_nodes=True
    nt=world.node_tree;bg=nt.nodes.get('Background')
    sun=bpy.data.lights.new('日光 • 时刻表','SUN')
    sky=group('07 | 天光 • 东升西落')
    source=add('日照 • 北京',sun,sky)
    source.location=(331,-192,116)
    pos=node(nt,'ShaderNodeTexCoord',-1550,200)
    remap=node(nt,'ShaderNodeMapping',-1290,200)
    seti(nt,remap,'Vector',pos.outputs['Generated'])
    names=['dawn','amber','sky48','dusk']
    alts=[2.11,20.127,47.856,4.57]
    azs=[-36.035,-36.035,-34.277,-40.254]
    skies=[];selectors=[]
    for i,name in enumerate(names):
        e=node(nt,'ShaderNodeTexEnvironment',-1060,640-280*i)
        e.image=bpy.data.images.load(str(ROOT/'assets'/(name+'.hdr')),check_existing=True)
        seti(nt,e,'Vector',remap.outputs[0])
        skies.append(e.outputs[0])
    hue=skies[0]
    for i in range(1,len(names)):
        hue=mix(nt,hue,skies[i],0.,x=-870+i*191,y=600-196*i)
        selectors.append(hue.node.inputs[0])
    lim=node(nt,'ShaderNodeVectorMath',-110,260,operation='MINIMUM')
    seti(nt,lim,0,hue);seti(nt,lim,1,(2.83,2.91,3.15))
    trace=node(nt,'ShaderNodeLightPath',-180,-92)
    envcol=mix(nt,lim.outputs[0],hue,trace.outputs['Is Camera Ray'],x=155,y=320)
    bg.location=(380,340);nt.nodes.get('World Output').location=(624,358)
    seti(nt,bg,0,envcol)
    world.cycles.sampling_method='MANUAL';world.cycles.sample_map_resolution=512
    def bounce(name,pt,target,w,h,power,rgb):
        a=bpy.data.lights.new(name,'AREA')
        a.shape='RECTANGLE';a.size=w;a.size_y=h;a.energy=power;a.color=rgb
        o=add(name,a,sky)
        o.visible_glossy=False;o.visible_transmission=False
        o.location=pt
        o.rotation_euler=(Vector(target)-Vector(pt)).to_track_quat('-Z','Y').to_euler()
        return o
    bounce('前楼 • 天井漫射',(0,109,29.12),(0,119,11),49,19,2300,(.864,.935,1))
    bounce('暖石反光 • 铜面',(-54.8,3.05,14.6),(-44.4,11.6,8.4),6,8,1460,(1,.89,.73))
    bounce('铜面 • 石壁反射',(-39.6,6.26,9.1),(-43.2,11.62,7.5),4.,6.,514,(1.,.82,.56))
    bounce('牡丹园 • 阴影透光',(-86.32,126.22,5.63),(-86.32,126.22,.15),8,8,510,(1,.911,.78))
    bounce('牡丹园 • 莲瓣石面漫反射',(-93.76,135.2,1.927),(-91.2,133,.6),3.06,1.64,66,(1,.91,.811))
    kicker=bounce('牡丹园 • 水雾逆光',(-89.825,131.313,3.447),(-91.2,133,.94),1.36,.437,80,(1,.945,.85))
    kicker.visible_glossy=True
    bounce('匾额 • 南院石阶漫反射',(-239,217,3.67),(-240,226,6.3),12,6,490,(1,.9,.76))
    # Reconstitute atmospheric perspective from Cycles' physical camera distance.
    S.view_layers[0].use_pass_mist=True
    S.view_layers[0].pass_alpha_threshold=.01
    world.mist_settings.start=5;world.mist_settings.depth=2940;world.mist_settings.falloff='LINEAR'
    S.render.use_compositing=True;S.render.compositor_device='GPU'
    t=bpy.data.node_groups.new('北京 • 长空的透射率','CompositorNodeTree')
    S.compositing_node_group=t
    t.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    src=node(t,'CompositorNodeRLayers',-630,180);src.scene=S
    out=node(t,'NodeGroupOutput',555,117)
    amt=node(t,'ShaderNodeMath',-385,-65,operation='MULTIPLY')
    seti(t,amt,0,src.outputs['Mist'])
    hit=node(t,'ShaderNodeMath',-380,-362,operation='LESS_THAN')
    seti(t,hit,0,src.outputs['Mist']);seti(t,hit,1,.99995)
    wt=node(t,'ShaderNodeMath',-137,-120,operation='MULTIPLY')
    seti(t,wt,0,amt.outputs[0]);seti(t,wt,1,hit.outputs[0]);wt.use_clamp=True
    veil=node(t,'CompositorNodeBlur',45,-175)
    seti(t,veil,'Image',wt.outputs[0]);seti(t,veil,'Size',(2.7,2.7))
    mx=node(t,'ShaderNodeMix',277,150,data_type='RGBA')
    seti(t,mx,0,veil.outputs[0]);seti(t,mx,6,src.outputs['Image'])
    seti(t,out,0,mx.outputs[2])
    # The day advances only at cuts. Sun and sky rotate as one, leaving static shadows stable.
    for info in shots:
        idx,az,power,energy,exposure,mist=info['light']
        el=alts[idx]
        colour=[(1.,.52,.244),(1.,.776,.513),(1.,.904,.765),(1.,.515,.263)][idx]
        air=[(.94,.696,.534),(.68,.666,.709),(.545,.666,.78),(.861,.629,.53)][idx]
        if info["index"]==11:air=(.802,.697,.608)
        for f in (info['first']-.46,info['last']+.46):
            source.rotation_euler=Vector((cos(radians(az))*cos(radians(el)),sin(radians(az))*cos(radians(el)),sin(radians(el)))).to_track_quat('Z','Y').to_euler()
            source.keyframe_insert('rotation_euler',frame=f)
            sun.energy=power;sun.color=colour;sun.angle=radians(.544 if info["index"]==9 else (.635 if idx==2 else .794))
            for key in ('energy','color','angle'):sun.keyframe_insert(key,frame=f)
            S.view_settings.exposure=exposure;S.view_settings.keyframe_insert('exposure',frame=f)
            for socket,val in [(remap.inputs['Rotation'],(0,0,radians(azs[idx]-az))),(bg.inputs[1],energy),(amt.inputs[1],mist),(hit.inputs[1],.9994 if info["index"]==11 else (.215 if info["index"]==7 else (.184 if info["index"]==9 else .059))),(mx.inputs[7],(*air,1.))]+[(n,float(j+1==idx)) for j,n in enumerate(selectors)]:
                socket.default_value=val;socket.keyframe_insert('default_value',frame=f)
    for obj in (source,sun,S,nt,t):
        if obj.animation_data and obj.animation_data.action:
            for cv in obj.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
                for kp in cv.keyframe_points:kp.interpolation='CONSTANT'
    S.frame_set(1)
