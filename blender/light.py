import bpy, math, json, os
from mathutils import Vector
R=os.path.abspath('.')
#        hdri, fuerza cielo, sol(energía, color, elev, azim), luces interiores
SETS={'day':('kloofendal_48d_partly_cloudy_puresky',1.35,(4.2,(1,.94,.86),48,-38),.3),
      'dusk':('belfast_sunset_puresky',.5,(1.1,(1,.55,.28),9,-62),1),
      'night':('qwantani_night_puresky',.35,(.05,(.6,.72,1),50,-40),1)}
def setup(name):
    h,st,(e,c,el,az),li=SETS[name]; S=bpy.context.scene
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; n=w.node_tree.nodes; bg=next(x for x in n if x.type=='BACKGROUND')
    t=n.new('ShaderNodeTexEnvironment'); t.image=bpy.data.images.load(f'{R}/assets/h/{h}.hdr'); w.node_tree.links.new(t.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=st
    if name=='day': # quita el disco solar del HDRI (el sol es una luz aparte)
        m=n.new('ShaderNodeVectorMath'); m.operation='MINIMUM'; m.inputs[1].default_value=(3,3,3); w.node_tree.links.new(t.outputs[0],m.inputs[0]); w.node_tree.links.new(m.outputs[0],bg.inputs[0])
    def add(d,loc,rot=(0,0,0)):
        o=bpy.data.objects.new('light',d); o.location=loc; o.rotation_euler=rot; S.collection.objects.link(o); return o
    s=bpy.data.lights.new('sun','SUN'); s.energy=e; s.color=c; s.angle=.012 if name=='day' else .06
    az,el=math.radians(az),math.radians(el); d=Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)))
    add(s,(0,0,30)).rotation_euler=d.to_track_quat('Z','Y').to_euler()
    W=(1,.74,.47)
    def spot(p,e,a=1.9):
        l=bpy.data.lights.new('s','SPOT'); l.energy=e*li; l.spot_size=a; l.spot_blend=.7; l.color=W; l.shadow_soft_size=.05; add(l,(p[0],p[1],p[2]-.02))
    for p in json.load(open(f'{R}/blender/scene.json'))['spots']: spot(p,42)
    def area(x,y,z,sx,sy,e,rot=(0,0,0),c=W):
        l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=e*li; l.color=c; add(l,(x,y,z),rot)
    area(12.4,9.6,1.53,2.8,.04,14); area(10.55,-1.55,6.07,6.6,.04,22); area(11.3,7.05,5.0,.04,1.7,14,(0,-1.2,0))
    def pt(x,y,z,e,r=.1,c=W):
        l=bpy.data.lights.new('p','POINT'); l.energy=e*li; l.color=c; l.shadow_soft_size=r; add(l,(x,y,z))
    for y in(6.35,7.55): pt(7.9,y,1.75,16)
    for x in(11,12): pt(x,7.4,1.9,12,.08)
    pt(8.75,.7,1.82,16); pt(9,7.5,4.8,16)
    for y in(1,4): pt(13.68,y,4.3,9)
    if li>.5:
        for x in(7.5,9.5,11.5): pt(x,15.7,-1.1,26,.25,(.45,.9,1))
        for y in(-4.6,-2.4,-.4): pt(5.55,y,.12,2.5,.04); pt(7.45,y,.12,2.5,.04)
        for x,y in((-1.6,-3.2),(15.4,-3.0),(15.1,3.9),(3.2,15.4),(-1.5,12),(15.2,14)): pt(x,y,.1,14,.06)
        for x in(-8,20): pt(x,-6.6,5.5,260,.15,(1,.8,.58))
    for k in('GLASS1','GLASS2','GLASSS'):
        bpy.data.objects[k].hide_render=True
def cycles(samples):
    S=bpy.context.scene; S.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
    for d in p.devices:d.use=d.type=='METAL'
    S.cycles.device='GPU'; S.cycles.samples=samples; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.03; S.cycles.max_bounces=6; S.cycles.diffuse_bounces=5; S.cycles.sample_clamp_indirect=6; S.cycles.caustics_reflective=False; S.cycles.caustics_refractive=False
