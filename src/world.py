# Mizhou | Blender scene authoring; mesh utilities adapted from wanglu2016/xishan
import bpy, mathutils, sys,os,random,struct,time,math
from math import sin,cos,pi,sqrt,exp,atan2
import numpy as np
from mathutils import Vector,Matrix,Euler
from collections import defaultdict
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
R=random.Random(1075); rng=np.random.default_rng(1075); rr=R.uniform; ri=R.randint; pick=R.choice
V=Vector; tau=2*pi; I=Matrix.Identity(4); Z=V((0,0,1))
def rot(a):return Matrix.Rotation(a,4,'Z')
def tr(p):return Matrix.Translation(p)
def scale(x,y=None,z=None):return Matrix.Diagonal((x,x if y is None else y,x if z is None else z,1))
def clamp(a):return max(0,min(a,1))
def smooth(a,b,x):
 q=clamp((x-a)/(b-a));return q*q*(3-2*q)
def start(name):
 global coll
 coll=bpy.data.collections.new(name);sc.collection.children.link(coll);print(name,time.time(),flush=True)
def obj(name,data):
 o=bpy.data.objects.new(name,data);coll.objects.link(o);return o
def arr(x):return np.asarray(x,dtype='f')
def shade(c,k):return tuple(max(0,min(255,v*k)) for v in c)
def mix(a,b,u):return tuple(x*(1-u)+y*u for x,y in zip(a,b))
def matinit():
 global mats
 mats=[]
 for j,name in enumerate(['田垄 · 黄土','溪石 · 苔痕','山路 · 泥沙','栗木 · 旧材','林叶 · 透光','莎草 · 蒿','灰瓦 · 瓦楞','粗麻 · 布','秋塘 · 1.333','飞沫','陶 · 釉','杂色','松栎 · 皮','秋叶','灯火']):
  m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;new=nt.nodes.new;lk=nt.links.new;p=nt.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=.68
  a=new('ShaderNodeVertexColor');a.layer_name='Albedo';a.location=(-800,400)
  lk(a.outputs[0],p.inputs['Base Color'])
  if j in [0,1,2,3,6,7,8,9,12]:
   coord=new('ShaderNodeTexCoord');coord.location=(-1240,60)
   noise=new('ShaderNodeTexNoise');noise.location=(-800,30);noise.inputs['Scale'].default_value=[.46,6,14,11,18,1,31,120,4,.55,1,1,12][j];noise.inputs['Detail'].default_value=6.0;noise.inputs['Roughness'].default_value=.68
   mp=new('ShaderNodeVectorMath');mp.operation='MULTIPLY';mp.location=(-1020,40);mp.inputs[1].default_value={0:(1,1,.46),3:(.14,1,1),8:(.6,1.7,1),9:(1,1,.08),12:(1,1,.17)}.get(j,(1,1,1))
   lk(coord.outputs['Object'],mp.inputs[0]);lk(mp.outputs[0],noise.inputs[0])
   if j in [8,9]:
    noise.noise_dimensions='4D';d=noise.inputs['W'];d.default_value=0;d.keyframe_insert('default_value',frame=1);d.default_value=33 if j==8 else 95;d.keyframe_insert('default_value',frame=1440)
   bump=new('ShaderNodeBump');bump.location=(-260,-60);bump.inputs['Strength'].default_value=.44;bump.inputs['Distance'].default_value={0:1.1,1:.1,2:.038,3:.012,8:.037,9:.5,12:.075}.get(j,.008)
   lk(noise.outputs[0],bump.inputs['Height']);lk(bump.outputs[0],p.inputs['Normal'])
   ramp=new('ShaderNodeValToRGB');ramp.location=(-530,200);ramp.color_ramp.elements[0].position=.26;ramp.color_ramp.elements[0].color=(.19,.18,.16,1);ramp.color_ramp.elements[1].position=.7;ramp.color_ramp.elements[1].color=(1.34,1.34,1.33,1)
   lk(noise.outputs[0],ramp.inputs[0]);mul=new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1;mul.location=(-210,300);lk(ramp.outputs[0],mul.inputs[2]);lk(a.outputs[0],mul.inputs[1]);lk(mul.outputs[0],p.inputs['Base Color'])
  if j==8:
   p.inputs['IOR'].default_value=1.333;p.inputs['Transmission Weight'].default_value=.94;p.inputs['Roughness'].default_value=.055
  if j==10:p.inputs['Roughness'].default_value=.21
  if j in (4,5,9,14):
   lk(a.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value={4:.09,5:.04,9:.45,14:4}[j]
  mats.append(m)
matinit()
raw=open('plain.bin','wb')
models=[];stat=[];ani=[];waters=[]
def put(f,*fields):f.write(struct.pack('<'+'i'*len(fields),*fields))
def mesh(name,kind,pts,face,col,smooth=True):
 p=arr(pts).reshape(-1,3);f=np.array(face,dtype=np.int32).reshape(-1,3);c=arr(col)
 if c.ndim==1:c=np.broadcast_to(c,p.shape)
 c=np.clip(c,1,255).astype('uint8');n=len(p);nf=len(f)
 m=bpy.data.meshes.new(name);m.vertices.add(n);m.loops.add(nf*3);m.polygons.add(nf);m.vertices.foreach_set("co",p.ravel());m.loops.foreach_set("vertex_index",f.ravel());m.polygons.foreach_set('loop_start',np.arange(nf,dtype='i')*3);m.polygons.foreach_set('use_smooth',np.full(nf,smooth,dtype='?'));m.update(calc_edges=True)
 colors=m.color_attributes.new('Albedo','BYTE_COLOR','POINT');rgba=np.ones((n,4),'f');rgba[:,:3]=c/255.;colors.data.foreach_set('color_srgb',rgba.ravel());m.materials.append(mats[kind])
 idx=len(models);models.append(m)
 normals=np.empty((n,3),'f');m.vertex_normals.foreach_get("vector",normals.ravel())
 put(raw,n,nf,kind);p.tofile(raw);normals.tofile(raw);c.tofile(raw);f.tofile(raw)
 return idx
def place(idx,M=I,name=None,func=None):
 o=obj(name or models[idx].name,models[idx]);o.matrix_world=M
 if func is None:stat.append((idx,M.copy()))
 else:ani.append((idx,o,func))
 return o
def gr(n,m):
 ii=np.arange(n*m,dtype=np.int32).reshape(n,m)[:-1,:-1].ravel();return (ii[:,None]+np.array([0,1,m,m,1,m+1],dtype='i')).reshape(-1,3)
def surface(name,k,x,y,z,c,flip=False):
 f=gr(*z.shape);idx=mesh(name,k,np.stack(np.broadcast_arrays(x,y,z),axis=-1),f[:,::-1] if flip else f,arr(c).reshape(-1,3) if arr(c).ndim>1 else c);place(idx)
def noise(x,y,s=1,seed=0):
 x=x/s+seed*.824;y=y/s+seed*1.45;a=np.floor(x).astype('i');b=np.floor(y).astype('i');x=x-a;y=y-b;x=x*x*(3-2*x);y=y*y*(3-2*y)
 def h(a,b):
  t=a*31723+b*114533+seed*3911;t=(t^(t>>13))*142393;t=(t^(t>>12))*12737;return ((t^(t>>16))&65535)/32768.-1
 return (h(a,b)*(1-x)+h(a+1,b)*x)*(1-y)+(h(a,b+1)*(1-x)+h(a+1,b+1)*x)*y
def fb(x,y,s=1,n=6,a=.55,seed=0):
 v=0
 for i in range(n):
  v=v+noise(x,y,s,seed+i)*a**i;x,y=.8*x+.6*y,.8*y-.6*x;s*=.484
 return v
class B:
 def __init__(self):self.p=[];self.c=[];self.f=[]
 def add(self,ps,fs,c):
  l=len(self.p);self.p.extend(ps);self.c.extend([c]*len(ps));self.f.extend((i+l,j+l,k+l) for i,j,k in fs)
 def box(self,p,d,c,a=0,tilt=0):
  x,y,z=d;M=Euler((tilt,0,a)).to_matrix();ps=[tuple(V(p)+M@V((x*i/2,y*j/2,z*k/2))) for k in (-1,1) for j in (-1,1) for i in (-1,1)]
  for i,j,k,l in [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(1,3,7,5),(0,4,6,2)]:self.add([ps[i],ps[j],ps[k],ps[l]],[(0,1,2),(0,2,3)],c)
 def tube(self,points,radii,c,n=7,cap=True):
  ps=[V(v) for v in points];axis=None
  for i,(p,r) in enumerate(zip(ps,radii)):
   t=(ps[min(i+1,len(ps)-1)]-ps[max(i-1,0)]).normalized()
   if axis is None:axis=t.orthogonal().normalized()
   axis=(axis-t*axis.dot(t)).normalized();b=t.cross(axis);start=len(self.p)
   for j in range(n):
    a=j*tau/n;self.p.append(tuple(p+(axis*cos(a)+b*sin(a))*r));self.c.append(c)
    u=start+j;v=start+(j+1)%n
    if i:self.f.extend([(u-n,v-n,u),(u,v-n,v)])
   if cap and (i==0 or i==len(ps)-1):
    for j in range(1,n-1):self.f.append((start,start+j+1,start+j) if not i else (start,start+j,start+j+1))
 def rod(self,p,q,r,c,n=7,r2=None):self.tube([p,q],[r,r2 if r2!=None else r],c,n)
 def ring(self,p,rx,ry,rz,c,n=12,tilt=0,a=0,k=1,rough=0):
  M=Euler((0,tilt,a)).to_matrix();p=V(p);start=len(self.p)
  def powk(v):return math.copysign(abs(v)**k,v)
  for i in range(n//2+1):
   v=(i/(n//2)-.5)*pi;w=powk(cos(v));h=powk(sin(v))
   for j in range(n):
    u=tau*j/n;r=1+rr(-rough,rough) if rough else 1;self.p.append(tuple(p+M@V((rx*w*powk(cos(u))*r,ry*w*powk(sin(u))*r,rz*h*r))));self.c.append(c)
    if i:
     l=start+i*n+j;m=start+i*n+(j+1)%n
     if i>1:self.f.append((l-n,m-n,l))
     if i<n//2:self.f.append((l,m-n,m))
 def ell(self,p,d,c,*a,**kw):self.ring(p,*d,c,*a,**kw)
 def end(self,name,k,M=I,func=None,prototype=False):
  if not self.p:return
  idx=mesh(name,k,self.p,self.f,self.c)
  if not prototype:place(idx,M,func=func)
  return idx
def C(a,b,t):return arr(a)+np.clip(t,0,1)[...,None]*arr(np.subtract(b,a))
def ss(a,b,u):
 v=np.clip((u-a)/(b-a),0,1);return v*v*(3-2*v)
wood=(101,72,46);cedar=(127,91,53);rope=(179,148,92);dark=(58,43,32);tile=(70,75,75);red=(113,48,29);paper=(195,164,110)
def circle(o,r,axis=0,n=22):
 a,b=(V((1,0,0)),V((0,1,0))) if axis==0 else ((V((0,1,0)),Z) if axis==1 else (V((1,0,0)),Z))
 return [tuple(V(o)+(a*cos(j*tau/n)+b*sin(j*tau/n))*r) for j in range(n+1)]
def tie(b,o,r,n,axis=0):
 for i in range(n):
  v=V(o);v[[2,0,1][axis]]+=i*.022;b.tube(circle(v,r,axis,12),[.014]*13,shade(rope,rr(.62,1)),5)
def line(b,p,q,r,c,slack):
 ps=[V(p).lerp(V(q),i/12)-Z*slack*sin(i*pi/12) for i in range(13)];b.tube(ps,[r]*13,c,6)
import json
from pathlib import Path
quick='TEST' in os.environ
final='FINAL' in os.environ
morph={};mats[7].node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.48
def cycle(name,k,fn,rate,count=12):
 # Absolute shape keys, all specimens have stable vertex and face order.
 frames=[]
 for j in range(count):
  b=fn(j/count)
  if not j:
   idx=b.end(name,k,prototype=True);faces=b.f
  else:assert len(b.p)==len(frames[0]) and len(b.f)==len(faces)
  frames.append(arr(b.p))
 morph[idx]=(rate,0,frames)
 return idx
variants={}
def phase(idx,offset):
 if (idx,offset) in variants:return variants[idx,offset]
 if offset==0:return idx
 m=models[idx];j=len(models);models.append(m.copy())
 rate,_,frames=morph[idx];morph[j]=(rate,offset,frames)
 put(raw,-1,idx,0)
 variants[idx,offset]=j
 return j
def key_shapes():
 for idx,(rate,offset,fs) in morph.items():
  n=len(fs);o=next((o for j,o,f in ani if j==idx),None)
  if o is None:continue
  for i,p in enumerate(fs+[fs[0]]):
   block=o.shape_key_add(name='相位 %02d'%i,from_mix=False)
   block.data.foreach_set('co',p.ravel());block.interpolation='KEY_LINEAR'
  data=o.data.shape_keys;data.use_relative=False
  for t in (0,1):
   data.eval_time=t*n*10;data.keyframe_insert('eval_time',frame=1+24*(t-offset)/rate)
  fc=data.animation_data.action.fcurves[0];fc.modifiers.new('CYCLES')
  for p in fc.keyframe_points:p.interpolation='LINEAR'
def road(x):return 5.4*np.sin(x*.029)+2.7*np.sin(x*.052+.11)
def height(x):return 3.2+.86*np.sin(x*.043-.2)+1.36*np.sin(.021*x)
def lane(x):return 5.4*sin(x*.029)+2.7*sin(x*.052+.11)
def direction(x):return atan2(.1566*cos(.029*x)+.1404*cos(x*.052+.11),1)
def rz(x):return 3.2+.86*sin(x*.043-.2)+1.36*sin(.021*x)
def slope(x):return -atan2(rz(x+.5)-rz(x-.5),1)
def tilt(a):return Matrix.Rotation(a,4,'Y')
def bank(a):return Matrix.Rotation(a,4,'X')
def lead(t):return (t-21)*3.72
def onroad(x,y=0):return tr((x,lane(x)+y,rz(x)))@rot(direction(x))@tilt(slope(x))
def run(file):exec(compile(Path(file+'.py').read_text(),file+'.py','exec'),globals())
run('riders')
if not quick:
 run('land')
 run('village')
 run('wild')
else:
 start('试马场')
 X,Y=np.meshgrid(np.linspace(-240,240,480),np.linspace(-200,200,80));surface('平冈',2,X,Y,height(X),(166,128,81))
run('camera')
run('export')
if not quick:run('cues')
if final:run('finish')
