from sets import *
import time
ALL=['shell','mid','poor','sam','gags','rich','gate','hook','scaf','ropes','fix','hookcrew','gym','giant','hero']
def init(w=720,h=1280,samples=14):
    reset(); s=bpy.context.scene; build_all()
    for n in ALL: coll(n)
    r=s.render; r.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=samples; c.use_adaptive_sampling=False; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_quality='FAST'
    c.max_bounces=3; c.diffuse_bounces=2; c.glossy_bounces=2; c.transparent_max_bounces=24; c.transmission_bounces=0; c.use_fast_gi=True; c.ao_bounces_render=1; c.sample_clamp_indirect=3; c.sample_clamp_direct=12; c.caustics_reflective=False; c.caustics_refractive=False
    r.use_persistent_data=True; r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=100; r.image_settings.file_format='PNG'; r.image_settings.compression=10; r.film_transparent=False
    s.view_settings.view_transform='Khronos PBR Neutral'
    wd=bpy.data.worlds.new('w'); s.world=wd
    if not wd.node_tree: wd.use_nodes=True
    N=wd.node_tree.nodes; L=wd.node_tree.links; bg=N['Background']; tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'],sp.inputs[0]); cr=N.new('ShaderNodeValToRGB'); L.new(sp.outputs['Z'],cr.inputs[0]); L.new(cr.outputs[0],bg.inputs[0]); W.sky=cr; W.bg=bg; cr.color_ramp.elements.new(.45)
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera=cam; cam.data.sensor_fit='VERTICAL'; cam.data.sensor_height=36; cam.data.clip_end=6000; cam.data.clip_start=.3; W.cam=cam
    W.sun=light(s.collection,(0,0,500),0,'#fff0d0',kind='SUN'); W.sun.data.angle=.05
    W.vis=None; W.keyE=0; W.rimE=0; W.focus=None; W.near=7.5
    W.key=light(s.collection,(0,0,0),0,'#ffe9d0',1.2); W.rim=light(s.collection,(0,0,0),0,'#86a8ff',1.0)
def sky(lo,mid,hi,st,ao=22,aof=1.):
    for e,c in zip(W.sky.color_ramp.elements,(lo,mid,hi)): e.color=(*hexc(c),1)
    W.bg.inputs[1].default_value=st; W.scene=bpy.context.scene; ls=bpy.context.scene.world.light_settings; ls.distance=ao; ls.ao_factor=aof
def vis(*names):
    k=tuple(sorted(names))
    if k==W.vis: return
    W.vis=k
    for lc in bpy.context.view_layer.layer_collection.children: lc.exclude=(lc.name not in names)
def look(p,t,fov=45,roll=0):
    p,t=Vector(p),Vector(t); q=(t-p).to_track_quat('-Z','Y'); W.cam.location=p; W.cam.rotation_mode='QUATERNION'; W.cam.rotation_quaternion=q@Euler((0,0,roll)).to_quaternion(); W.cam.data.lens=18/math.tan(math.radians(fov)/2); lights(t); clear(); hidemotes()
def clear():
    c=W.cam.location; f=Vector(W.focus) if W.focus else None
    for e in W.act:
        ch=e['ch']; q=Vector(ch.root.location)+Vector((0,0,3)); hide=(q-c).length<W.near
        if f is not None and not hide:
            d=f-c; u=(q-c).dot(d)/d.dot(d)
            if 0<u<1.0 and (c+d*u-q).length<W.fr: hide=True
        ch.show(not hide and not ch.off)
def hidemotes():
    c=W.cam.location
    for m in W.motes: m[0].hide_render=(Vector(m[0].location)-c).length<22
def lights(t):
    c=W.cam.location; t=Vector(t); d=t-c; L=d.length; r=d.cross(Vector((0,0,1))).normalized()
    W.key.location=c-r*L*.35+Vector((0,0,L*.32)); W.key.data.energy=W.keyE*L*L*1.3; W.key.data.shadow_soft_size=L*.05
    W.rim.location=t+d.normalized()*L*.35+r*L*.35+Vector((0,0,L*.45)); W.rim.data.energy=W.rimE*L*L*.5
def render(path): bpy.context.scene.render.filepath=path; bpy.ops.render.render(write_still=True)
