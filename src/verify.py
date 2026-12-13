"""Smoke test native project after relocating the file. Run with -Y."""
import bpy,os,math
s=bpy.context.scene
print('Readback',len(s.objects),len(s.timeline_markers),len(bpy.data.cameras),len(bpy.data.shape_keys),len(bpy.data.texts))
print('Sounds',[(a.name,a.packed_file.size if a.packed_file else None,a.filepath) for a in bpy.data.sounds])
print('Missing',[a for a in bpy.utils.blend_paths(absolute=True,packed=False) if not os.path.isfile(a)])
assert len(s.timeline_markers)==10 and len(bpy.data.cameras)==16
assert len(bpy.data.sounds) and all(a.packed_file for a in bpy.data.sounds)
hero=next(o for o in s.objects if o.name=='随骑 · 骝')
for i in (1,5,9,13,17,145,265,385,505,649,793,913,1057,1225,1440):
 s.frame_set(i)
 print(i,s.camera.name,round(hero.data.shape_keys.eval_time,2),tuple(round(a,3) for a in hero.location))
assert s.frame_end==1440 and s.render.fps==24
s.frame_set(554)
s.render.resolution_percentage=16;s.cycles.samples=2;s.cycles.max_bounces=2;s.render.use_motion_blur=False
s.render.image_settings.file_format='PNG';s.render.filepath=os.path.abspath('cycles.png')
bpy.ops.render.render(write_still=True)
