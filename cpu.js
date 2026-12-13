// Software 3D rasterizer for browsers with WebGL disabled. Same animated meshes,
// instance transforms and camera matrices as the other view. No baked pictures.
window.MizhouCPU=function(canvas){
 const ctx=canvas.getContext('2d',{alpha:false}),T=THREE;
 if(!ctx)throw Error('无法开启画布');
 const local=new T.Matrix4(),view=new T.Matrix4(),sunX=-.832,sunY=-.48,sunZ=.288;
 const S=640,depthSun=new Float32Array(S*S),light=new T.Matrix4(),tmp=new T.Matrix4();
 let ratio=1,x0,y0,W,H,shadow,ground,depth,pixels,buffer,cache={},sx,sy,sz,cc;
 const data=new WeakMap(),min=Math.min,max=Math.max;
 function reserve(n){
  if(sx&&n<=sx.length)return;
  sx=new Float32Array(n);sy=new Float32Array(n);sz=new Float32Array(n);cc=new Uint32Array(n)
 }
 function triangle(i,j,k){
  let x=sx[i],y=sy[i],u=sx[j],v=sy[j],s=sx[k],t=sy[k];
  let xl=max(0,Math.ceil(min(x,u,s))),xh=min(W-1,Math.floor(max(x,u,s)));
  if(xl>xh)return;
  let yl=max(0,Math.ceil(min(y,v,t))),yh=min(H-1,Math.floor(max(y,v,t)));
  if(yl>yh)return;
  const r=(u-x)*(t-y)-(v-y)*(s-x);
  if(r===0)return;
  const a=(t-y)/r,b=(x-s)/r,c=(y-v)/r,d=(u-x)/r;
  const z=sz[i],za=sz[j]-z,zb=sz[k]-z;
  const color=cc[i];
  const red=color&255,green=color>>8&255,blue=color>>16&255;
  const dr=(cc[j]&255)-red,dg=(cc[j]>>8&255)-green,db=(cc[j]>>16&255)-blue;
  const er=(cc[k]&255)-red,eg=(cc[k]>>8&255)-green,eb=(cc[k]>>16&255)-blue;
  for(let l=yl;l<=yh;l++){
   let f=(xl-x)*a+(l-y)*b,g=(xl-x)*c+(l-y)*d;
   for(let p=l*W+xl,end=l*W+xh;p<=end;p++,f+=a,g+=c){
    if(f<0||g<0||f+g>1.000001)continue;
    const D=z+f*za+g*zb;
    if(D>depth[p]){
     depth[p]=D;
     if(!shadow){
      if(ground){
       const dither=((Math.imul(p,0x9e3779b1)>>>28)-7)*.58;
       pixels[p]=255<<24|max(0,blue+db*f+eb*g+dither)<<16|max(0,green+dg*f+eg*g+dither)<<8|max(0,red+dr*f+er*g+dither);
      }else pixels[p]=color
     }
    }
   }
  }
 }
 // Precompute reduced topology for distant riders. Retain phase-specific vertex motion.
 function coarse(pos,idx){
  const key=new Map(),replace=new Int32Array(pos.length/3),a=[];
  for(let i=0,j=0;i<pos.length;i+=3,j++){
   const grid=Math.round(pos[i]*15)+512*Math.round(pos[i+1]*15)+262144*Math.round(pos[i+2]*15);
   if(!key.has(grid))key.set(grid,j);
   replace[j]=key.get(grid)
  }
  for(let i=0;i<idx.length;i+=3){
   const x=replace[idx[i]],y=replace[idx[i+1]],z=replace[idx[i+2]];
   if(x!==y&&y!==z&&x!==z)a.push(x,y,z)
  }
  const used=Array.from(new Set(a));return [new Uint32Array(a),new Uint32Array(used)]
 }
 function object(mesh,cam){
  const geo=mesh.geometry,uni=mesh.material.uniforms,kind=uni.kind.value;
  if(kind===1||shadow&&(kind===5||kind===4||kind===12||kind===10))return;
  const pos=geo.attributes.position.array,nor=geo.attributes.normal.array,rgb=geo.attributes.tint.array,size=pos.length/3;
  const phase=geo.attributes.shift.array,hz=uni.hz.value,period=uni.period.value,clock=uni.tm.value;
  const keys=uni.motion.value?.image.data,idx=geo.index.array;
  ground=kind===0;
  const leaves=kind===4||kind===5||kind===13;
  const m=cam.projectionMatrix.elements;
  const hx=W/2,hy=H/2,fx=m[0]*hx,fy=m[5]*hy;
  let lod=data.get(geo);
  if(!lod&&kind===7&&size>1800){lod=coarse(pos,idx);data.set(geo,lod)}
  reserve(size);
  for(let o=0;o<mesh.count;o++){
   local.fromArray(mesh.instanceMatrix.array,o*16);
   const e=view.multiplyMatrices(cam.matrixWorldInverse,local).elements,l=local.elements;
   if(!shadow&&kind!==0&&kind!==8&&kind!==13){
    const rad=geo.boundingSphere.radius*max(Math.abs(l[0])+Math.abs(l[1]),Math.abs(l[10]))*2+2;
    if(e[14]>rad||Math.abs(e[12])>(-e[14]+rad)/m[0]+rad||Math.abs(e[13])>(-e[14]+rad)/m[5]+rad)continue
   }
   const low=lod&&(shadow||e[14]<-18);
   let ids=low?lod[0]:idx,list=low?lod[1]:null,len=list?list.length:size;
   const tick=(clock*hz+phase[o])%1*period,first=Math.floor(tick),alpha=tick-first;
   const p0=first*size*4,p1=period?((first+1)%period)*size*4:0;
   const weight=1/(127*max(.0001,Math.sqrt(l[0]*l[0]+l[1]*l[1]+l[2]*l[2])));
   const lx=(sunX*l[0]+sunY*l[1]+sunZ*l[2])*weight,ly=(sunX*l[4]+sunY*l[5]+sunZ*l[6])*weight,lz=(sunX*l[8]+sunY*l[9]+sunZ*l[10])*weight;
   for(let ii=0;ii<len;ii++){
    const i=list?list[ii]:ii,k=i*3;
    let x=pos[k],y=pos[k+1],z=pos[k+2];
    if(period){
     const a=p0+4*i,b=p1+4*i;
     x=keys[a]+(keys[b]-keys[a])*alpha;
     y=keys[a+1]+(keys[b+1]-keys[a+1])*alpha;
     z=keys[a+2]+(keys[b+2]-keys[a+2])*alpha
    }else if(kind===5)x+=.09*z*Math.sin(3*clock+l[12]+l[13]);
    const dist=-(e[2]*x+e[6]*y+e[10]*z+e[14]),inv=shadow?1:1/max(.049,dist);
    sx[i]=hx+fx*inv*(e[0]*x+e[4]*y+e[8]*z+e[12]);
    sy[i]=hy-fy*inv*(e[1]*x+e[5]*y+e[9]*z+e[13]);
    sz[i]=shadow?-dist:dist>.049?inv:0;
    if(shadow||dist<.049)continue;
    const ndl=nor[k]*lx+nor[k+1]*ly+nor[k+2]*lz;
    let sun=leaves?.37+.39*min(1,Math.abs(ndl)):min(1,max(0,ndl));
    if(kind===5||kind===4){const t=k+6<size*3?k+6:k;if(rgb[t]>rgb[k]*1.6)sun+=.21}
    if(kind===0)sun=.32+.55*sun;
    const air=1-1/(1+dist*.0046),base=leaves?.82:.64;
    const r=rgb[k]*(base+1.08*sun)+7,g=rgb[k+1]*(base+.83*sun)+6,b=rgb[k+2]*(base+.18+.46*sun)+5;
    cc[i]=255<<24|min(255,b+(201-b)*air)<<16|min(255,g+(211-g)*air)<<8|min(255,r+(222-r)*air)
   }
   for(let i=0;i<ids.length;i+=3){
    const a=ids[i],b=ids[i+1],c=ids[i+2];
    if(shadow||sz[a]&&sz[b]&&sz[c])triangle(a,b,c)
   }
  }
 }
 function shade(cam){
  const e=tmp.multiplyMatrices(light,cam.matrixWorld).elements,m=cam.projectionMatrix.elements;
  for(let y=0,i=0;y<H;y++){
   const ty=(1-y*2/H)/m[5];
   for(let x=0;x<W;x++,i++){
    if(!depth[i])continue;
    const tx=(x*2/W-1)/m[0],d=1/depth[i];
    if(d>135)continue;
    let u=((tx*e[0]+ty*e[4]-e[8])*d+e[12])*S/88+S/2;
    let v=S/2-((tx*e[1]+ty*e[5]-e[9])*d+e[13])*S/88;
    if(u<1||u>=S-1||v<1||v>=S-1)continue;
    const z=(tx*e[2]+ty*e[6]-e[10])*d+e[14]+.16,p=Math.floor(v)*S+Math.floor(u);
    const fx=u-Math.floor(u),fy=v-Math.floor(v);
    let a=4*((1-fy)*((1-fx)*Number(depthSun[p]>z)+fx*Number(depthSun[p+1]>z))+fy*((1-fx)*Number(depthSun[p+S]>z)+fx*Number(depthSun[p+S+1]>z)));
    if(!a)continue;
    const q=pixels[i];pixels[i]=255<<24|((q>>16&255)*(1-.062*a))<<16|((q>>8&255)*(1-.092*a))<<8|(q&255)*(1-.102*a)
   }
  }
 }
 function render(scene,cam){
  shadow=!!cam.isOrthographicCamera;
  if(shadow){
   light.copy(cam.matrixWorldInverse);depth=depthSun;depth.fill(-1e6);W=S;H=S
  }else{
   const id=W+'x'+H;
   if(!cache[id])cache[id]={image:ctx.createImageData(W,H),z:new Float32Array(W*H)};
   buffer=cache[id];pixels=new Uint32Array(buffer.image.data.buffer);depth=buffer.z;depth.fill(0);
   const elev=-cam.matrixWorld.elements[10];
   for(let y=0;y<H;y++){
    const h=min(1,max(0,(elev+(1-y*2/H)*cam.matrixWorld.elements[6]/cam.projectionMatrix.elements[5])*1.8));
    pixels.fill((255<<24)|((201+4*h)<<16)|((219-50*h)<<8)|(237-113*h),y*W,(y+1)*W)
   }
  }
  for(const mesh of scene.children)if(mesh.visible&&mesh.isInstancedMesh)object(mesh,cam);
  if(!shadow){shade(cam);ctx.putImageData(buffer.image,x0,y0)}
 }
 return {debug:{},setPixelRatio(x){ratio=x},setSize(w,h){canvas.width=Math.round(w*ratio);canvas.height=Math.round(h*ratio);cache={}},
  setViewport(x,y,w,h){x0=Math.round(x*ratio);y0=Math.round((innerHeight-y-h)*ratio);W=max(1,Math.round((x+w)*ratio)-x0);H=max(1,Math.round((innerHeight-y)*ratio)-y0)},
  setRenderTarget(){},setScissor(){},setScissorTest(){},render,dispose(){cache={}}}
}
