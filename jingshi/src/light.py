from base import *
def optix():
    p=bpy.context.preferences.addons['cycles'].preferences
    try:
        p.compute_device_type='OPTIX'
        p.get_devices()
        for d in p.devices:d.use=(d.type=='OPTIX')
        if any(d.use for d in p.devices):S.cycles.device='GPU'
    except Exception as e: print(e)
def lighting():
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
    S.render.filepath='//frames/Jingshi_'
    S.render.use_motion_blur=True; S.render.motion_blur_shutter=.43
    S.view_settings.view_transform='AgX'
    S.view_settings.look='AgX - Medium High Contrast'
    S.view_settings.exposure=-.28
    world=bpy.data.worlds.new('早秋 • 薄云 | Kloofendal / 48°')
    S.world=world;world.use_nodes=True
    nt=world.node_tree; bg=nt.nodes.get('Background')
    env=node(nt,'ShaderNodeTexEnvironment',-655,300)
    env.image=bpy.data.images.load(str(ROOT/'assets'/'sky48.hdr'),check_existing=True)
    remap=node(nt,'ShaderNodeMapping',-893,300)
    pos=node(nt,'ShaderNodeTexCoord',-1110,300)
    az=radians(-47);el=radians(47.82)
    seti(nt,remap,'Rotation',(0,0,(-.09497*tau)-az))
    seti(nt,remap,'Vector',pos.outputs['Generated'])
    seti(nt,env,'Vector',remap.outputs[0])
    # Isolate the hot solar disc and replace direct illumination with a finite sun.
    lim=node(nt,'ShaderNodeVectorMath',-360,370,operation='MINIMUM')
    seti(nt,lim,0,env.outputs[0]);seti(nt,lim,1,(2.6,2.6,2.6))
    trace=node(nt,'ShaderNodeLightPath',-320,90)
    envcol=mix(nt,lim.outputs[0],env.outputs[0],trace.outputs['Is Camera Ray'],x=-80,y=325)
    bg.location=(160,340);nt.nodes.get('World Output').location=(395,345)
    seti(nt,bg,0,envcol);seti(nt,bg,1,1.52)
    world.cycles.sampling_method='MANUAL';world.cycles.sample_map_resolution=512
    sun=bpy.data.lights.new('日光 • 东南偏南','SUN')
    sun.energy=4.3;sun.color=(1.,.895,.76);sun.angle=radians(.75)
    sky=group('07 | Daylight')
    o=add('Sun • 47.82°',sun,sky);o.location=(90,-105,115)
    o.rotation_euler=Vector((cos(az)*cos(el),sin(az)*cos(el),sin(el))).to_track_quat('Z','Y').to_euler()
    def reflector(name,pt,target,w,h,power,rgb):
        a=bpy.data.lights.new(name,'AREA')
        a.shape='RECTANGLE';a.size=w;a.size_y=h;a.energy=power;a.color=rgb
        o=add(name,a,sky)
        o.location=pt
        o.rotation_euler=(Vector(target)-Vector(pt)).to_track_quat('-Z','Y').to_euler()
    reflector('英东楼 • 暖反射',(-54.8,3.05,14.6),(-44.4,11.6,8.4),6,8,1900,(1,.92,.84))
    reflector('天井 • 玻璃漫射',(0,108,29.12),(0,119,11),49,19,2050,(.864,.935,1))
    # Depth-dependent single-scattering veil, independent of camera direction.
    S.view_layers[0].use_pass_mist=True
    S.view_layers[0].pass_alpha_threshold=.01
    world.mist_settings.start=5;world.mist_settings.depth=620;world.mist_settings.falloff='LINEAR'
    S.render.use_compositing=True;S.render.compositor_device='GPU'
    t=bpy.data.node_groups.new('北京 • 九月空气透视','CompositorNodeTree')
    S.compositing_node_group=t
    t.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    src=node(t,'CompositorNodeRLayers',-640,150);src.scene=S
    out=node(t,'NodeGroupOutput',245,150)
    amt=node(t,'ShaderNodeMath',-385,-80,operation='MULTIPLY')
    seti(t,amt,0,src.outputs['Mist']);seti(t,amt,1,.34)
    hit=node(t,'ShaderNodeMath',-390,-330,operation='LESS_THAN')
    seti(t,hit,0,src.outputs['Mist']);seti(t,hit,1,.99995)
    wt=node(t,'ShaderNodeMath',-160,-100,operation='MULTIPLY')
    seti(t,wt,0,amt.outputs[0]);seti(t,wt,1,hit.outputs[0])
    veil=node(t,'CompositorNodeBlur',35,-170)
    seti(t,veil,'Image',wt.outputs[0]);seti(t,veil,'Size',(3.45,3.45))
    mx=node(t,'ShaderNodeMix',275,150,data_type='RGBA')
    out.location=(534,150)
    seti(t,mx,0,veil.outputs[0]);seti(t,mx,6,src.outputs['Image']);seti(t,mx,7,(.54,.66,.81,1))
    seti(t,out,0,mx.outputs[2])
