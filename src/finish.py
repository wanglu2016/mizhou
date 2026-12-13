# Author the native scene and editorial timeline in Blender 4.3
import gc
gc.collect()
sc.name='江城子 · 密州出猎 | Mizhou   •   60 s'
sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1
sc.frame_start=1;sc.frame_end=1440;sc.render.fps=24;sc.render.fps_base=1
sc.render.resolution_x=3840;sc.render.resolution_y=2160;sc.render.resolution_percentage=100
sc.render.engine='CYCLES';sc.cycles.samples=160;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.018;sc.cycles.use_denoising=False
sc.cycles.max_bounces=7;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=3;sc.cycles.transmission_bounces=4;sc.cycles.volume_bounces=1
sc.cycles.sample_clamp_indirect=7;sc.cycles.volume_step_rate=2
sc.render.use_motion_blur=True;sc.render.motion_blur_shutter=.425
sc.view_settings.view_transform='AgX'
try:sc.view_settings.look='AgX - Medium High Contrast'
except:pass
sc.view_settings.exposure=.33
sc.render.image_settings.file_format='FFMPEG';sc.render.ffmpeg.format='MPEG4';sc.render.ffmpeg.codec='H264';sc.render.ffmpeg.constant_rate_factor='HIGH';sc.render.ffmpeg.audio_codec='AAC';sc.render.ffmpeg.audio_bitrate=256
sc.render.filepath='//render/Mizhou_'
start('11   光与雾   /   Atmosphere')
world=bpy.data.worlds.new('胶西天光');sc.world=world;world.use_nodes=True
nt=world.node_tree;new=nt.nodes.new;link=nt.links.new
bg=nt.nodes.get('Background');bg.inputs['Strength'].default_value=1.06
tc=new('ShaderNodeTexCoord');tc.location=(-1050,100)
xyz=new('ShaderNodeSeparateXYZ');xyz.location=(-800,170);link(tc.outputs['Normal'],xyz.inputs[0])
ramp=new('ShaderNodeValToRGB');ramp.location=(-530,270);ramp.color_ramp.elements[0].position=.01;ramp.color_ramp.elements[0].color=(1.25,1.35,1.44,1);ramp.color_ramp.elements[1].position=.84;ramp.color_ramp.elements[1].color=(.29,.54,.91,1);link(xyz.outputs['Z'],ramp.inputs[0])
noise=new('ShaderNodeTexNoise');noise.location=(-810,-50);noise.inputs['Scale'].default_value=4;noise.inputs['Detail'].default_value=6
link(tc.outputs['Normal'],noise.inputs['Vector'])
nr=new('ShaderNodeValToRGB');nr.location=(-550,-35);nr.color_ramp.elements[0].position=.41;nr.color_ramp.elements[1].position=.63;link(noise.outputs['Fac'],nr.inputs[0])
mx=new('ShaderNodeMixRGB');mx.location=(-230,190);mx.inputs[2].default_value=(1.78,1.73,1.58,1);link(nr.outputs[0],mx.inputs[0]);link(ramp.outputs[0],mx.inputs[1]);link(mx.outputs[0],bg.inputs[0])
sun=bpy.data.lights.new('日轮 · 斜照','SUN');sun.energy=10.35;sun.color=(1,.68,.367);sun.angle=.042
sobj=obj('秋日',sun);sobj.location=(-85,-49,29.4);sobj.rotation_euler=V((.85,.49,-.294)).to_track_quat('-Z','Y').to_euler()
def volume(name,center,sz,density,haze=False,taper=False):
 m=bpy.data.meshes.new(name)
 ps=[(i,j,k) for k in [-1,1] for j in [-1,1] for i in [-1,1]]
 m.from_pydata(ps,[],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(1,3,7,5),(0,4,6,2)])
 m.update();o=obj(name,m);o.location=center;o.scale=sz;o.display_type='WIRE';o.hide_select=True
 mtl=bpy.data.materials.new(name);m.materials.append(mtl);mtl.use_nodes=True;nt=mtl.node_tree;nt.nodes.clear();new=nt.nodes.new;link=nt.links.new
 v=new('ShaderNodeVolumeScatter');v.location=(250,100);v.inputs[0].default_value=(.8,.91,1,1) if not taper else (.98,.95,.89,1);v.inputs[1].default_value=density;v.inputs[2].default_value=.24
 out=new('ShaderNodeOutputMaterial');out.location=(490,130);link(v.outputs[0],out.inputs['Volume'])
 if haze:return
 tc=new('ShaderNodeTexCoord');tc.location=(-1300,0)
 noise=new('ShaderNodeTexNoise');noise.noise_dimensions='4D';noise.inputs['Scale'].default_value=3.35 if taper else 5.5;noise.inputs['Detail'].default_value=4.2;noise.location=(-815,40)
 w=noise.inputs['W'];w.default_value=0;w.keyframe_insert('default_value',frame=1);w.default_value=34 if taper else 1.6;w.keyframe_insert('default_value',frame=1440)
 link(tc.outputs['Generated'],noise.inputs['Vector'])
 dist=new('ShaderNodeVectorMath');dist.operation='DISTANCE';dist.location=(-985,-336);dist.inputs[1].default_value=(.5,.5,.5);link(tc.outputs['Generated'],dist.inputs[0])
 edge=new('ShaderNodeMapRange');edge.location=(-685,-342);edge.inputs[1].default_value=.069 if taper else .23;edge.inputs[2].default_value=.491;edge.inputs[3].default_value=1.;edge.inputs[4].default_value=0;link(dist.outputs[1],edge.inputs[0])
 factor=new('ShaderNodeMapRange');factor.location=(-508,105);factor.inputs[1].default_value=.325 if taper else .413;factor.inputs[2].default_value=.68;factor.inputs[4].default_value=density;link(noise.outputs['Fac'],factor.inputs[0])
 mul=new('ShaderNodeMath');mul.operation='MULTIPLY';mul.location=(-169,22);link(factor.outputs[0],mul.inputs[0]);link(edge.outputs[0],mul.inputs[1]);link(mul.outputs[0],v.inputs[1])
volume('秋岚',(0,0,148),(1500,1500,231),.00124,True)
for j in range(9):
 volume('蹄烟 · %d'%j,(0,0,0),(8.5,4.5,1.61),.084,False,True)
 dust=list(coll.objects)[-1]
 for frame in range(1,1447,12):
  x=lead((frame-1)/24)-5-j*10
  dust.location=(x,lane(x),rz(x)+.58)
  dust.keyframe_insert('location',frame=frame)
# Editable cameras, indexed at all sampling instants
start('00   分镜   /   Cut cameras')
def create_camera(title,lens):
 data=bpy.data.cameras.new(title);o=obj(title,data);data.lens=lens;data.sensor_fit='HORIZONTAL';data.sensor_width=36;data.clip_start=.03;data.clip_end=3100;data.display_size=.6;o.rotation_mode='QUATERNION';return o
def pose(o,p,a):
 o.location=p;o.rotation_quaternion=(V(a)-V(p)).to_track_quat('-Z','Y')
cc=[]
for i,shot in enumerate(shots):
 t,title,mm=shot[:3];o=create_camera(title,mm);cc.append(o);stop=shots[i+1][0] if i<9 else 60
 mark=sc.timeline_markers.new(title,frame=t*24+1);mark.camera=o
 if i==6:o.data.dof.use_dof=True;o.data.dof.aperture_fstop=3.6;o.data.dof.aperture_blades=9
 for f in range(t*24,stop*24):
  data=camera(f/24);pose(o,data[:3],data[3:6]);o.keyframe_insert('location',frame=f+1);o.keyframe_insert('rotation_quaternion',frame=f+1)
  if i==6:o.data.dof.focus_distance=1.671-.23*(f-792)/120;o.data.dof.keyframe_insert('focus_distance',frame=f+1)
for act in bpy.data.actions:
 for fc in act.fcurves:
  for key in fc.keyframe_points:key.interpolation='LINEAR'
start('12   勘景   /   Other viewpoints')
other=[('看客 · 路旁',(6,7.35,4.97),(-2,0,4.2),32),('坡上 · 田埂',(-15,-54,33),(-19,0,3),29),('逆光 · 长路',(29,9,6.4),(9,0,4.8),45),('酒盏 · 回望',(2.61,7,4.63),(3.77,5.84,4.12),54),('秋塘 · 枝影',(-33,-38,4),(-51,-11,3.53),43),('车旁 · 村舍',(-1,3.6,4.8),(-5,17,5),28)]
for label,p,a,lens0 in other:pose(create_camera(label,lens0),p,a)
sc.camera=cc[0];sc.frame_set(1)
for k,m in enumerate(mats):
 m['film_class']=k
 if k in [4,5,9] and hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
for m in bpy.data.materials:
 if 'film_class' not in m:m['volume_proxy']=True
sc['原作']='苏轼《江城子·密州出猎》｜熙宁八年'
sc['单位']='一单位一米，Z 向上，北为 +Y。各镜头共用全部几何。'
sc['渲染']='使用 Cycles 可直接重拍。随片专用 CPU 光线追踪程序和工程生成代码在文本编辑器中。'
seq=sc.sequence_editor_create()
s=seq.sequences.new_sound('密州 · 双声道拟音',os.path.abspath('Mizhou.wav'),1,1);s.sound.pack();s.sound.filepath='//Mizhou.wav'
sc.render.use_sequencer=False
sc.sync_mode='FRAME_DROP'
sc.render.use_file_extension=True
sc.render.film_transparent=False
sc.camera=cc[0]
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active;space.clip_end=3500;space.clip_start=.05;space.overlay.show_overlays=False
  space.shading.light='STUDIO';space.shading.color_type='VERTEX';space.shading.show_cavity=True
  space.region_3d.view_distance=28;space.region_3d.view_location=(-5,0,4);space.region_3d.view_perspective='CAMERA'
def embed(name):
 if not os.path.isfile(name):return
 t=bpy.data.texts.new(name);t.write(open(name).read());t.use_fake_user=True;t.current_line_index=0;t.current_character=0
for name in ['00_读我.md','film.cpp','volumetric.h','record.sh','compile','world.py','land.py','riders.py','wild.py','village.py','export.py','camera.py','finish.py','soundscape.py','deliver.sh','webpack.py','parts.py','poem.ass','cues.py']:embed(name)
print('Total objects:',len(sc.objects),flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Mizhou.blend'),compress=True)
