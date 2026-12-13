print('Counts',len(models),len(stat),len(ani),sum(len(models[i].vertices) for i,m in stat),sum(len(models[i].polygons) for i,m in stat),flush=True)
put(raw,0,0,0)
def matwrite(M):arr(M)[:3].tofile(raw)
put(raw,len(stat),len(ani))
for idx,M in stat:put(raw,idx);matwrite(M)
for idx,o,func in ani:
 put(raw,idx);o.rotation_mode='QUATERNION';old=None
 for f in range(1440):
  m=func(f/24);matwrite(m)
  if final and (f%4==0 or f==1439):
   location,q,s=m.decompose()
   if old and q.dot(old)<0:q.negate()
   old=q;o.location=location;o.rotation_quaternion=q;o.scale=s
   for key in ['location','rotation_quaternion','scale']:o.keyframe_insert(data_path=key,frame=f+1)
put(raw,len(morph))
for idx,(rate,offset,frames) in morph.items():
 put(raw,idx,len(frames));arr([rate,offset]).tofile(raw)
 if offset==0:arr(frames).tofile(raw)
raw.close()
if final:key_shapes()
