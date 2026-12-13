"""Pack Blender's geometry stream for instanced WebGL. Inspired by xishan/export.py."""
import numpy as np,struct,json,collections,gzip,hashlib
from pathlib import Path
f=open('plain.bin','rb')
def read(n,t='i'):return np.fromfile(f,dtype=t,count=n)
def num():return int(read(1)[0])
models=[];base={};motion={};phase={}
while True:
 n,m,k=map(int,read(3))
 if n==0:break
 i=len(models)
 if n<0:base[i]=m;models.append(None);continue
 base[i]=i
 p=read(n*3,'f').reshape(n,3);N=read(n*3,'f').reshape(n,3);c=read(n*3,'B').reshape(n,3);idx=read(m*3).reshape(-1,3)
 models.append((p,N,c,idx,k))
ns,na=map(int,read(2))
objects=collections.defaultdict(list)
for j in range(ns):
 i=num();objects[i].append((-1,i,read(12,'f')))
for j in range(na):
 i=num();objects[base[i]].append((j,i,read(1440*12,'f').reshape(-1,12)[np.r_[0:1440:6,1439]]))
for m in range(num()):
 i,ct=read(2);hz,ph=read(2,'f');phase[i]=ph
 if base[i]==i:
  n=len(models[i][0]);motion[i]=hz,read(n*3*ct,'f').reshape(ct,n,3)
assert not f.read(1)
f.close()
def encode(lite):
 dest=Path('field'+('-lite' if lite else '')+'.bin.gz')
 out=gzip.GzipFile(dest,'wb',compresslevel=6,mtime=0)
 def write(a,t='f'):out.write(np.array(a,dtype=t).tobytes())
 groups=0;nt=0
 write([1075,len(objects),1440,241],'I')
 write(np.fromfile('lens','f'))
 for i,items in objects.items():
  p,N,c,idx,k=models[i];std=np.arange(len(p))
  if k==0:
   # Decimate the original terrain with an explicit strip at the boundary.
   a=np.arange(len(p)).reshape(735,1472)
   step=4 if lite else 2
   rows=np.unique(np.r_[0:735:step,734]);cols=np.unique(np.r_[0:1472:step,1471])
   ids=a[rows,:][:,cols];w=len(cols);q=np.arange(ids.size).reshape(ids.shape)[:-1,:-1].ravel()
   idx=ids.ravel()[(q[:,None]+[0,1,w,w,1,w+1]).reshape(-1,3)]
  elif k==4:
   # whole leaves
   multiple=2 if len(idx)>20000 and len(idx)%2==0 else 1
   idx=idx.reshape(-1,multiple*3)[::(5 if lite else 2)].reshape(-1,3)
  elif k==5:idx=idx[::(3 if lite else 1)]
  if lite and k in [4,5,12,1] and len(items)>20:items=items[::(3 if k==5 else 2)]
  if lite and k==7 and i in motion and len(p)>4000:
   # Cluster small details in rest space. Keep all large moving parts.
   r=np.round(p/.024).astype('i')
   _,keep,rev=np.unique(r,axis=0,return_index=True,return_inverse=True)
   idx=keep[rev.flatten()[idx]];idx=idx[(idx[:,0]!=idx[:,1])&(idx[:,1]!=idx[:,2])&(idx[:,0]!=idx[:,2])]
  keep,idx=np.unique(idx.ravel(),return_inverse=True);idx=idx.flatten();p=p[keep];N=N[keep];c=c[keep]
  dynamic=int(items[0][0]>=0);rate=0;ct=0
  if i in motion:
   rate,frames=motion[i];frames=frames[::2 if lite else 1,keep];ct=len(frames)
  write([i,k,len(p),len(idx),len(items),dynamic,ct],'I')
  lo=p.min(0);span=np.maximum(p.max(0)-lo,.000001);write([rate,*lo,*span])
  if k==0:write(p)
  else:write(np.rint((p-lo)/span*65535),'H')
  write(np.rint(N*127),'b');write(c,'B')
  write(idx,'I' if len(p)>65535 else 'H')
  if ct:
   # Signed delta stream, one tenth of a millimetre per unit.
   delta=np.diff(frames,axis=0);assert np.max(np.abs(delta))<3.27
   write(np.rint(delta*10000).transpose(2,0,1),'h')
  for j,h,M in items:
   if dynamic:write([j,phase.get(h,0)])
   write(M)
  groups+=1;nt+=len(idx)//3*len(items)
 out.close();print(dest,groups,nt,dest.stat().st_size,hashlib.sha256(dest.read_bytes()).hexdigest(),flush=True)
encode(True);encode(False)
