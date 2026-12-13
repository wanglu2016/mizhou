// Coordinates are Blender's world metres, +Z up and +Y north. See src/webpack.py.
// Reuses the instancing, camera conventions and streaming approach of wanglu2016/xishan.
window.Mizhou=async function(lite,forceCPU=false){
const T=THREE,V=T.Vector3,M=T.Matrix4,up=new V(0,0,1),pi=Math.PI,TAU=2*pi,{sin,cos,atan2,hypot}=Math,
 clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),v=(...a)=>new V(...a),stage=$('stage');
const status=(s,progress)=>{$('status').textContent=s;$('progress').value=progress};
const canvas=document.createElement('canvas'),context=forceCPU?null:canvas.getContext('webgl2',{alpha:false,antialias:!lite,powerPreference:'high-performance'});
const cpu=!context;
if(cpu){lite=true;if(!window.MizhouCPU)await js('cpu.js')}
const gl=cpu?window.MizhouCPU(canvas):new T.WebGLRenderer({canvas,context,alpha:false,antialias:!lite});
const root=lite?'lite/':'field/';
async function load(){
 status('正在展开密州',.01);
 const res=await fetch(root+'manifest.json');if(!res.ok)throw Error(res.status);
 const data=await res.json(),parts=[];let bytes=0;
 for(const part of data.parts){
  const res=await fetch(root+part.name);if(!res.ok)throw Error(part.name);
  const b=await res.arrayBuffer();
  if(b.byteLength!==part.size)throw Error('分段长度不符');
  if(window.crypto?.subtle){
   let h=await crypto.subtle.digest('SHA-256',b);
   if(Array.from(new Uint8Array(h),q=>q.toString(16).padStart(2,'0')).join('')!==part.sha256)throw Error('校验失败');
  }
  parts.push(b);bytes+=part.size;status('展开田野 · '+Math.floor(bytes*100/data.size)+'%',.72*bytes/data.size)
 }
 const packed=new Blob(parts);
 if(bytes!==data.size)throw Error('资源总长异常');
 if(window.crypto?.subtle){
  const h=await crypto.subtle.digest('SHA-256',await packed.arrayBuffer());
  if(Array.from(new Uint8Array(h),q=>q.toString(16).padStart(2,'0')).join('')!==data.sha256)throw Error('合并校验失败');
 }
 const stream=packed.stream().pipeThrough(new DecompressionStream('gzip'));
 return new Response(stream).arrayBuffer()
}
gl.debug.onShaderError=(ctx,p,vs,fs)=>{console.error(ctx.getShaderInfoLog(vs),ctx.getShaderInfoLog(fs));$('info').textContent='绘制错误，请尝试轻量版'};
const C=new T.PerspectiveCamera(53,1,.045,3400),other=C.clone(),world=new T.Scene(),sun=v(-.85,-.49,.294).normalize();
C.up.copy(up);other.up.copy(up);
const texsize=lite?1024:2048, lightCam=new T.OrthographicCamera(-44,44,44,-44,1,260);
lightCam.up.copy(up);
const target=new T.WebGLRenderTarget(texsize,texsize,{depthTexture:new T.DepthTexture(texsize,texsize,T.UnsignedIntType),minFilter:T.NearestFilter,magFilter:T.NearestFilter});
let uni={tm:{value:0},solar:{value:sun},dep:{value:null},pass:{value:0},shadowVP:{value:new M()},sz:{value:1/texsize}};
const groups=[],actor=[],dynamics=[];
const common=`
uniform float tm;
uniform vec3 solar;
float sat(float x){return clamp(x,0.,1.);}
float hash(vec2 p){vec3 q=fract(p.xyx*vec3(.1031,.103,.0973));q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float noise(vec2 p){vec2 i=floor(p),u=fract(p);u=u*u*(3.-2.*u);return mix(mix(hash(i),hash(i+vec2(1,0)),u.x),mix(hash(i+vec2(0,1)),hash(i+1.),u.x),u.y);}
float fbm(vec2 p){mat2 m=mat2(1.6,-1.32,1.32,1.6);return .51*noise(p)+.28*noise(m*p)+.15*noise(m*m*p)+.06*noise(m*m*m*p);}
vec3 finish(vec3 c){
 c=max(vec3(.0),mix(vec3(dot(c,vec3(.26,.61,.13))),c,.88));
 vec3 p=sqrt(clamp(c*(1.87*c+.14)/(c*(1.89*c+.94)+.19),0.,1.));
 return p+vec3(.012,.016,.013);
}
vec3 sky(vec3 d){
 float h=smoothstep(.0,.62,max(0.,d.z)),k=.95/(max(0.,d.z)+.11);
 float a=sat(dot(solar,d)),g=pow(a,8.);
 vec3 c=mix(mix(vec3(1.04,1.,.82),vec3(2.27,1.48,.74),g),vec3(.124,.265,.45),sqrt(h));
 float m=smoothstep(.37,.79,fbm(d.xy*vec2(1.,1.7)*k+vec2(tm*.003,0.)));
 return mix(c,vec3(1.42,1.3,1.1)*(.7+.31*m),m*.84)+vec3(1.68,1.03,.48)*(.49*g+1.86*pow(a,57.)+11.*pow(a,712.)+80.*smoothstep(.9999,.99997,a));
}
`;
const dome=new T.Mesh(new T.SphereGeometry(2840,42,22),new T.ShaderMaterial({uniforms:uni,side:T.BackSide,depthWrite:false,
 vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);}',
 fragmentShader:common+'varying vec3 d;void main(){gl_FragColor=vec4(finish(sky(normalize(d))),1.);}'}));
dome.frustumCulled=false;dome.renderOrder=99;world.add(dome);
const vert=`
uniform float tm,hz;
uniform int kind,period,nv;
uniform highp sampler2D motion;
attribute float shift;
attribute vec3 tint;
varying vec3 P,N,albedo;
vec4 readKey(int j){
 int p=j*nv+gl_VertexID;
 return texelFetch(motion,ivec2(p%1024,p/1024),0);
}
vec3 normalOf(float f){return vec3(mod(f,256.),mod(floor(f/256.),256.),floor(f/65536.))/127.-1.;}
void main(){
 vec3 p=position,n=normal;
 if(period>0){
  float f=fract(tm*hz+shift)*float(period);
  int k=int(f)%max(1,period);
  vec4 a=readKey(k),b=readKey((k+1)%period);
  p=mix(a.xyz,b.xyz,fract(f));n=mix(normalOf(a.w),normalOf(b.w),fract(f));
 }
 P=(instanceMatrix*vec4(p,1.)).xyz;
 N=normalize(mat3(instanceMatrix)*n);
 if(kind==5||kind==4){
  float wind=sin(P.x*.71+P.y*.31-tm*2.98)+.45*cos(P.y*1.61+tm*1.51+P.x*.7);
  P.x+=wind*(kind==5?.103*max(0.,p.z):.047);
 }
 albedo=tint*tint;
 gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);
}`;
const frag=common+`
varying vec3 P,N,albedo;
uniform mat4 shadowVP;
uniform highp sampler2D dep;
uniform int kind,pass;
uniform float sz;
float shadow(vec3 p,vec3 n){
 vec3 q=(shadowVP*vec4(p+.042*n,1.)).xyz*.5+.5;
 float e=max(abs(q.x-.5),abs(q.y-.5));
 if(e>=.5)return .82;
 float b=sz*.44+.00016*(1.-max(0.,dot(n,solar)));
 vec2 uv=q.xy/sz,center=floor(uv)+.5;
 float a=0.,wt=0.;
 for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
   vec2 st=center+vec2(float(i),float(j)),g=1.5-abs(st-uv);
   float f=g.x*g.y;
   a+=f*step(q.z-b,texture2D(dep,st*sz).r);wt+=f;
 }
 return mix(a/wt,.82,smoothstep(.39,.5,e));
}
void main(){
 if(pass==1){gl_FragColor=vec4(1.);return;}
 vec3 d=normalize(P-cameraPosition),n=normalize(N);
 if(dot(n,d)>0.)n=-n;
 float dist=distance(P,cameraPosition);
 bool foliage=kind==4||kind==5||kind==13;
 vec3 a=albedo;
 if(kind==0||kind==1||kind==3||kind==12||kind==7){
  vec2 uv=vec2(P.x+.41*P.y,P.y-.23*P.x+P.z*.67);
  if(kind==7)uv=vec2(P.x-3.72*tm+P.y*.24,P.z-.17*P.y);
  if(kind==3||kind==12)uv=vec2(uv.x*.68,P.z*14.+.23*uv.x+uv.y);
  float g=fbm(uv*1.8)-.46,r=noise(uv*46.);
  a*=max(.3,1.+(g*1.06+(r-.5)*.36)*(kind==7?.31:1.));
  n=normalize(n+vec3(g,.51-r,g*.5)*(kind==7?.126:.33));
 }
 float L=dot(n,solar),s=shadow(P,n);
 float ambient=.22+.62*(.5+.5*n.z);
 if(foliage){ambient=.53;L=.24+.74*abs(L);}
 vec3 col=a*(vec3(.38,.51,.66)*ambient+vec3(.068,.049,.03));
 float h=sat(dot(n,normalize(solar-d)));
 col+=(a*vec3(3.82,2.48,1.24)+vec3(1.1,.87,.64)*pow(h,29.)*(kind==10?.84:foliage?.0:.052))*s*max(0.,L);
 if(kind==7)col+=vec3(.37,.23,.11)*s*pow(1.-sat(dot(-d,n)),4.)*.37;
 if(kind==8){
  float x=P.x,y=P.y+tm*.25;
  n=normalize(vec3(.033*sin(7.*x+3.*sin(16.*y)),.062*cos(26.*y+.49*sin(8.*x)),1.));
  col=mix(vec3(.065,.12,.127),sky(reflect(d,n))*.7,.08+.69*pow(1.-sat(dot(-d,n)),3.));
 }
 float haze=.00227*dist*(1.-.38*smoothstep(36.,221.,P.z));
 float behind=3.72*(tm-21.)-P.x;
 float y=P.y-5.4*sin(P.x*.029)-2.7*sin(P.x*.052+.11);
 float z=P.z-3.2-.86*sin(.043*P.x-.2)-1.36*sin(.021*P.x);
 float dust=(1.-smoothstep(0.,3.6,abs(z)))*(1.-smoothstep(1.,5.,abs(y)))*smoothstep(0.,10.,behind)*(1.-smoothstep(76.,104.,behind));
 haze+=min(1.,dist*.076)*dust*.32*fbm(vec2(.26*P.x-.39*tm,z+.39*y));
 float w=sat(dot(solar,d)*.66+.29);
 col=mix(col,mix(vec3(.46,.56,.634),vec3(1.48,1.01,.55),w*w),1.-exp(-haze));
 gl_FragColor=vec4(finish(col),1.);
}`;
// The texture stores all local vertex positions and packed normals, indexed by gait phase.
function morphTex(N,idx,ct,pos,delta){
 const data=new Float32Array(Math.ceil(N*ct/1024)*4096),p=pos.slice(),ns=new Float32Array(N*3);
 for(let f=0;f<ct;f++){
  ns.fill(0);
  if(f)for(let k=0;k<3;k++)for(let i=0;i<N;i++)p[i*3+k]+=delta[(k*(ct-1)+f-1)*N+i]*.0001;
  for(let i=0;i<idx.length;i+=3){
   const a=idx[i]*3,b=idx[i+1]*3,c=idx[i+2]*3;
   const u=p[b]-p[a],v=p[b+1]-p[a+1],w=p[b+2]-p[a+2],x=p[c]-p[a],y=p[c+1]-p[a+1],z=p[c+2]-p[a+2];
   let nx=v*z-w*y,ny=w*x-u*z,nz=u*y-v*x,q=1/Math.sqrt(nx*nx+ny*ny+nz*nz+1e-24);
   nx*=q;ny*=q;nz*=q;
   ns[a]+=nx;ns[a+1]+=ny;ns[a+2]+=nz;ns[b]+=nx;ns[b+1]+=ny;ns[b+2]+=nz;ns[c]+=nx;ns[c+1]+=ny;ns[c+2]+=nz
  }
  for(let i=0;i<N;i++){
   let j=(f*N+i)*4,k=i*3;
   data[j]=p[k];data[j+1]=p[k+1];data[j+2]=p[k+2];
   const r=127/Math.sqrt(ns[k]**2+ns[k+1]**2+ns[k+2]**2+1e-28);
   data[j+3]=Math.round(127+r*ns[k])+256*Math.round(127+r*ns[k+1])+65536*Math.round(127+r*ns[k+2]);
  }
 }
 const tex=new T.DataTexture(data,1024,data.length/4096,T.RGBAFormat,T.FloatType);
 tex.needsUpdate=true;return tex;
}
function unpack(buf){
 let off=0;
 const take=(type,n)=>{const a=off;off+=type.BYTES_PER_ELEMENT*n;return a%type.BYTES_PER_ELEMENT?new type(buf.slice(a,off)):new type(buf,a,n)};
 const F=n=>take(Float32Array,n),U=n=>take(Uint32Array,n);
 const [version,ng,nf,nk]=U(4);
 if(version!==1075)throw Error('需要重新下载');
 const lens=F(nf*7).slice();
 for(let gi=0;gi<ng;gi++){
  const [id,k,N,num,count,moving,ct]=U(7),[hz,...box]=F(7);
  const pos=new Float32Array(3*N);
  if(k===0)pos.set(F(3*N));else{
   const q=take(Uint16Array,3*N);for(let j=0;j<pos.length;j++)pos[j]=box[j%3]+q[j]*box[3+j%3]/65535;
  }
  const geo=new T.BufferGeometry(),attr=(key,a,n=false)=>geo.setAttribute(key,new T.BufferAttribute(a,3,n));
  attr('position',pos);attr('normal',take(Int8Array,N*3).slice(),true);attr('tint',take(Uint8Array,N*3).slice(),true);
  const idx=take(N>65535?Uint32Array:Uint16Array,num).slice();geo.setIndex(new T.BufferAttribute(idx,1));
  const motion=ct?morphTex(N,idx,ct,pos,take(Int16Array,3*N*(ct-1))):null;
  const mat=new T.ShaderMaterial({uniforms:{...uni,hz:{value:hz},nv:{value:N},period:{value:ct},kind:{value:k},motion:{value:motion}},vertexShader:vert,fragmentShader:frag,side:T.DoubleSide});
  const mesh=new T.InstancedMesh(geo,mat,count);
  const shifts=new T.InstancedBufferAttribute(new Float32Array(count),1);
  geo.setAttribute('shift',shifts);
  const items=[];
  for(let j=0;j<count;j++){
   const [serial,shift]=moving?F(2):[-1,0],matrices=F(moving?nk*12:12).slice();
   const item={serial,shift,matrices,mat:new M(),x:matrices[3],y:matrices[7],z:matrices[11]};
   if(moving){dynamics.push(item);actor[serial]=item}
   else readMatrix(item,0);
   items.push(item)
  }
  geo.computeBoundingSphere();const {radius,center}=geo.boundingSphere;
  for(const it of items){
   let e=it.mat.elements;
   it.bound=new T.Sphere(moving?v(it.x,it.y,it.z+1):center.clone().applyMatrix4(it.mat),moving?Math.max(3.6,radius*1.45):radius*Math.max(hypot(...e.slice(0,3)),hypot(...e.slice(4,7)),hypot(...e.slice(8,11)))+.23)
  }
  mesh.frustumCulled=false;mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);
  groups.push({mesh,items,k,shifts,moving,id});world.add(mesh)
 }
 if(off!==buf.byteLength)throw Error('数据长度异常');
 return lens;
}
function readMatrix(it,t){
 let a=it.matrices,i=Math.min(239,Math.floor(t*4)),u=t*4-i;
 if(i===239)u=Math.min(1,u*1.2);
 let b=12*i;const q=j=>a[b+j]+(u?(a[b+j+12]-a[b+j])*u:0);
 it.x=q(3);it.y=q(7);it.z=q(11);
 it.mat.set(q(0),q(1),q(2),it.x,q(4),q(5),q(6),it.y,q(8),q(9),q(10),it.z,0,0,0,1);
}
let lens;
try{
 let buf=await load();status('安放人马与树木',.8);
 await new Promise(r=>requestAnimationFrame(r));lens=unpack(buf);
 status('校准光与影',.96)
}catch(e){gl.dispose();throw e}
stage.replaceChildren(canvas);
const cues=await (await fetch('cues.json')).json();
const eagle=cues.birds[0],observer=cues.watcher;
const maxT=cues.duration-1/cues.fps;
let active=false,dirty=true,t=22,paused=false,mode=0,live=false,twin=false,drag=null,keys={},last=0,raf=0,yaw=0,pitch=0,offYaw=0,offPitch=0,hidden=false,prevT=-1,experiment=false,voices=null;
const controls=new AbortController();
function on(el,type,fn,opts={}){el.addEventListener(type,fn,{...opts,signal:controls.signal})}
function size(){
 const cap=cpu?224000:lite?560000:1540000;
 gl.setPixelRatio(Math.min(1.65,devicePixelRatio,Math.sqrt(cap/(innerWidth*innerHeight))));
 gl.setSize(innerWidth,innerHeight,false);dirty=true;
}
on(window,'resize',size);size();
const viewNames=['道旁','前骑眼中','随骑眼中','鹰后','高冈','酒案','塘边','电影机位','追随','自由','乡人眼中','相望'];
const dir=v(),side=v(),targetPos=v();
function track(index,dx,dy,dz){
 const it=actor[index],a=it.mat.elements;
 const f=atan2(a[1],a[0]);return v(it.x+dx*cos(f)-dy*sin(f),it.y+dx*sin(f)+dy*cos(f),it.z+dz)
}
// One rider, one stationary villager. Positions near the faces, slightly ahead of the mesh.
function eyeLine(){
 const b=actor[1],f=TAU*(1.5*t+b.shift),r=track(1,.225,-.138,2.085-.034*cos(2*(f-1.1)));
 const w=track(observer,.24,0,.673);
 return [w,r,66]
}
function preset(m){
 const h=actor[0];
 switch(m){
 case 0:return [v(3.1,6.96,4.86),v(-3.4,-.43,4.44),63];
 case 1:case 2:{
  const n=m===1?0:4,it=actor[n],a=it.mat.elements,scale=hypot(a[8],a[9],a[10]);
  const f=TAU*(t*1.5+it.shift);
  return [track(n,.24,0,scale*(2.215-.035*cos(2*(f-1.10)))),track(n,9,.08,1.44+9*a[2]),74]
 }
 case 3:return [track(eagle,-2.73,-.21,1.37),track(eagle,2,.12,-1.58),69];
 case 4:return [v(h.x-32,h.y-46,h.z+25),v(h.x-25,h.y,h.z),62];
 case 5:return [v(2.54,7.23,4.76),v(3.78,5.89,4.24),51];
 case 6:return [v(-34,-38,4.15),v(-51,-11,3.88),53];
 case 7:{
  const j=clamp(Math.round(24*t),0,1439)*7;
  return [v(...lens.subarray(j,j+3)),v(...lens.subarray(j+3,j+6)),360/pi*Math.atan(18/lens[j+6])]
 }
 case 11:return eyeLine();
 case 10:return [track(observer,.21,0,.68),track(observer,9,.01,.39),69];
 case 8:return [track(0,6.3,-6.79,1.48),track(0,-.44,.27,1.45),46];
 }
}
function updateView(){
 if(mode!==9){
  const [p,q,hfov]=preset(mode),d=q.sub(p);C.position.copy(p);
  yaw=atan2(d.x,d.y)+offYaw;
  pitch=clamp(atan2(d.z,hypot(d.x,d.y))+offPitch,-1.54,1.54);
  C.userData.hfov=hfov;
 }
 dir.set(sin(yaw)*cos(pitch),cos(yaw)*cos(pitch),sin(pitch));
 side.crossVectors(dir,up).normalize();
 C.lookAt(targetPos.copy(C.position).add(dir));
}
function tag(){
 $('splitTag').textContent=mode===11?(innerWidth>innerHeight?'马背望乡人':'马背望乡人　·　同一时刻'):'冈上 · 同一时刻'
}
function meet(){
 experiment=false;travel(22.40);choose(11);pause(true);split(true);$('guide').hidden=true
}
function mark(){tag();Array.from($('views').children).forEach((b,i)=>b.classList.toggle('on',mode===i))}
function free(){if(mode!==9){mode=9;mark()}dirty=true}
function choose(i){
 if(i===9){free();return}
 mode=i;offYaw=0;offPitch=0;dirty=true;mark()
}
function pause(p){paused=p;$('pause').textContent=p?'继续':'暂停';dirty=true;if(p)voices?.mute()}
function split(q){twin=q;$('splitTag').hidden=!q||hidden;$('twin').classList.toggle('on',q);dirty=true}
function toggleUI(q){
 dirty=true;
 hidden=q;for(let el of [document.querySelector('header'),$('deck'),$('info')])el.hidden=q;
 $('reveal').hidden=!q;$('guide').hidden=true;$('splitTag').hidden=q||!twin;
}
function travel(time){
 t=clamp(time,0,maxT);dirty=true;prevT=-1;
 for(let it of dynamics)readMatrix(it,t);
}
function experimentStart(){experiment=true;travel(20.9);choose(0);pause(false);$('guide').hidden=true}
function reset(){drag=null;keys={};last=0}
$('views').replaceChildren();viewNames.forEach((name,i)=>{let b=document.createElement('button');b.textContent=name;b.title=i<9?'快捷键 '+(i+1):'从这里接管镜头';b.onclick=i===11?meet:()=>choose(i);$('views').append(b)});
let exp=document.createElement('button');exp.textContent='等队尾';exp.onclick=experimentStart;$('views').append(exp);
$('pause').onclick=()=>pause(!paused);
$('twin').onclick=()=>split(!twin);
$('help').onclick=()=>{$('guide').hidden=!$('guide').hidden};
$('closeGuide').onclick=()=>$('guide').hidden=true;
$('experiment').onclick=experimentStart;
$('hide').onclick=()=>toggleUI(true);$('reveal').onclick=()=>toggleUI(false);
$('scrub').oninput=()=>{travel(+$('scrub').value);pause(true)};
$('rate').onchange=()=>dirty=true;
$('count').onchange=()=>{dirty=true;experiment=true};
on(window,'keydown',e=>{
 if(!active||e.metaKey||e.ctrlKey||e.altKey||(e.target.tagName==='SELECT'&&!/^Key[WASDQEH]$/.test(e.code)))return;
 if(e.code==='Space'){e.preventDefault();if(!e.repeat)pause(!paused);return}
 if(e.code==='KeyH'&&!e.repeat)toggleUI(!hidden);
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();pause(true);travel(t+(e.key==='ArrowLeft'?-1:1)/24)}
 if(+e.key>0&&+e.key<=9)choose(+e.key-1);
 keys[e.code]=true;
});
on(window,'keyup',e=>{delete keys[e.code]});on(window,'blur',reset);
on(document,'visibilitychange',()=>{reset();if(document.hidden)voices?.mute()});
on(canvas,'pointerdown',e=>{canvas.setPointerCapture(e.pointerId);drag=e});
on(canvas,'pointermove',e=>{
 if(!drag||drag.pointerId!==e.pointerId)return;
 let dx=(drag.clientX-e.clientX)*.0044,dy=(e.clientY-drag.clientY)*.0044;
 if(mode===9){yaw+=dx;pitch=clamp(pitch+dy,-1.54,1.54)}
 else{offYaw+=dx;offPitch=clamp(offPitch+dy,-1.56,1.56)}
 drag=e;dirty=true
});
on(canvas,'lostpointercapture',()=>{drag=null});
on(canvas,'wheel',e=>{e.preventDefault();free();C.position.addScaledVector(dir,-Math.sign(e.deltaY)*$('speed').value*.17)},{passive:false});
$('pad').replaceChildren();
for(let [key,label] of Object.entries({A:'←',W:'前',S:'后',D:'→',Q:'降',E:'升'})){
 let b=document.createElement('button');b.textContent=label;$('pad').append(b);
 b.onpointerdown=e=>{b.setPointerCapture(e.pointerId);keys['Key'+key]=true};
 b.onlostpointercapture=()=>delete keys['Key'+key]
}
class Foley{
 constructor(){
  const ac=new AudioContext(),bus=ac.createGain();this.ac=ac;this.bus=bus;
  bus.gain.value=0;const comp=ac.createDynamicsCompressor();bus.connect(comp);comp.connect(ac.destination);
  this.hooves=[];this.nodes=[];
  const make=(duration,fn)=>{const a=ac.createBuffer(1,Math.round(ac.sampleRate*duration),ac.sampleRate),buf=a.getChannelData(0);for(let i=0;i<buf.length;i++)buf[i]=fn(i/ac.sampleRate);return a};
  const noise=()=>Math.random()*2-1;
  for(let j=0;j<6;j++){
   let f=72+j*4;this.hooves.push(make(.154,u=>(1-Math.exp(-u*2360))*((sin(TAU*(f*u+.72*(1-Math.exp(-96*u))))+.21*noise())*Math.exp(-u*31)+(noise()*.79+.43*sin(2430*u))*Math.exp(-u*120))))
  }
  this.bird=make(.47,u=>(sin(9600*u+330*sin(7*u))+.13*sin(19100*u))*sin(pi*u/.47)**2);
  this.last=-1;
  for(let j=0;j<3;j++){
   const a=ac.createBufferSource(),filter=ac.createBiquadFilter(),g=ac.createGain(),pan=ac.createStereoPanner();
   a.buffer=make(3.7,noise);a.loop=true;filter.type='bandpass';filter.frequency.value=[330,1620,850][j];filter.Q.value=.75;
   a.connect(filter);filter.connect(g);g.connect(pan);pan.connect(bus);a.start();this.nodes.push({g,pan});
  }
 }
 mute(){this.bus.gain.setTargetAtTime(0,this.ac.currentTime,.025);this.last=-1}
 play(buf,p,g,delay=0,rate=1){
  const ac=this.ac,a=ac.createBufferSource(),pan=ac.createStereoPanner(),gain=ac.createGain();
  a.buffer=buf;a.playbackRate.value=rate;pan.pan.value=clamp(p,-1,1);gain.gain.value=g;
  a.connect(gain);gain.connect(pan);pan.connect(this.bus);a.start(ac.currentTime+delay)
 }
 tick(t,cam,right,total){
  const now=this.ac.currentTime;this.bus.gain.setTargetAtTime(.85,now,.048);
  const dt=t-this.last,where=it=>{const x=it.x-cam.x,y=it.y-cam.y,d=hypot(x,y,it.z-cam.z)+.05;return [d,clamp((x*right.x+y*right.y)/d,-1,1)]};
  if(this.last>0&&dt>0&&dt<.28){
   for(let j=0;j<total;j++){
    const it=actor[j],[d,p]=where(it);
    if(d>48||Math.floor((t*1.5+it.shift)*2)===Math.floor((this.last*1.5+it.shift)*2))continue;
    let gain=.198/(1+(d/5.3)**2);
    const rate=.75+.25*(+$('rate').value);
    this.play(this.hooves[j%6],p,gain,d/343,rate);
    this.play(this.hooves[(j+3)%6],p,gain*.76,d/343+.036,rate)
   }
   let [d,p]=where(actor[eagle]);
   if(Math.floor((t+1)/7)>Math.floor((this.last+1)/7))this.play(this.bird,p,.07/(1+d*.08),d/343)
  }
  this.last=t;
  const [pond,pp]=where({x:-42,y:-29,z:0});
  this.nodes.forEach(({g,pan},j)=>{
   g.gain.setTargetAtTime(j===2?.141/(1+(pond/15)**2):(.092+.032*sin(t*1.41+j))*(j?.29:1),now,.08);
   pan.pan.setTargetAtTime(j===2?pp:(j?1:-1)*.58*cos(t*.28),now,.08)
  })
 }
}
async function audioToggle(on){
 if(on)try{voices??=new Foley();await voices.ac.resume();live=voices.ac.state==='running'}catch{live=false}
 else{live=false;voices?.mute()}
 $('sound').textContent=live?'声音开':'声音关'
}
$('sound').onclick=()=>audioToggle(!live);
const mainFrustum=new T.Frustum(),secondFrustum=new T.Frustum(),sunFrustum=new T.Frustum(),PV=new M();
function frustum(cam,f,w,h){
 cam.aspect=w/h;
 cam.fov=360/pi*Math.atan(Math.tan(cam.userData.hfov*pi/360)/Math.max(.88,cam.aspect));
 cam.updateProjectionMatrix();cam.updateMatrixWorld();f.setFromProjectionMatrix(PV.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse))
}
function prepare(shadow){
 const pos=C.position,num=+$('count').value;
 for(const {items,k,mesh,shifts,moving} of groups){
  let n=0;
  if(cpu&&shadow&&(k===5||k===4||k===12||k===10)){mesh.visible=false;continue}
  if(shadow&&(k===0||k===8||k===13||k===1||(lite&&k===5))){mesh.visible=false;continue}
  for(let it of items){
   const {x,y,z,serial}=it;
   if((serial>=num&&serial<54)||(mode===10&&serial===observer))continue;
   if(moving)it.bound.center.set(x,y,z+1);
   if(shadow?!sunFrustum.intersectsSphere(it.bound):!mainFrustum.intersectsSphere(it.bound)&&(!twin||!secondFrustum.intersectsSphere(it.bound)))continue;
   if(k===4||k===12||k===1||k===5||k===13){
    let radius=cpu?(k===5?21:k===13?140:92):(k===5?lite?36:61:k===1?40:k===13?300:lite?124:230);
    if((x-pos.x)**2+(y-pos.y)**2>radius*radius&&(!twin||(x-other.position.x)**2+(y-other.position.y)**2>radius*radius))continue;
   }
   mesh.setMatrixAt(n,it.mat);if(moving)shifts.setX(n,it.shift);n++
  }
  mesh.count=n;mesh.visible=n>0;
  mesh.instanceMatrix.needsUpdate=true;if(moving)shifts.needsUpdate=true;
 }
}
function drawCamera(cam,x,y,w,h){
 cam.aspect=w/h;cam.fov=360/pi*Math.atan(Math.tan(cam.userData.hfov*pi/360)/Math.max(.88,cam.aspect));
 cam.updateProjectionMatrix();gl.setViewport(x,y,w,h);gl.setScissor(x,y,w,h);gl.render(world,cam)
}
function draw(now){
 if(!active)return;raf=requestAnimationFrame(draw);
 const dt=last?Math.min(.18,(now-last)/1000):0;last=now;
 if(document.hidden||paused&&!dirty&&!Object.keys(keys).length)return;
 if(!paused&&dt>0){t+=dt*(+$('rate').value);if(t>maxT){t=0;experiment=false}}
 if(prevT!==t)for(let it of dynamics)readMatrix(it,t);
 prevT=t;uni.tm.value=t;
 updateView();
 const d=dt*Number($('speed').value)*(keys.ShiftLeft||keys.ShiftRight?4:1),key=x=>keys['Key'+x]?d:0;
 if(key('W')||key('S')||key('D')||key('A')||key('Q')||key('E')){
  free();C.position.addScaledVector(dir,key('W')-key('S')).addScaledVector(side,key('D')-key('A')).addScaledVector(up,key('E')-key('Q'));
 }
 if(twin&&mode===11){
  const [a,b]=eyeLine();other.position.copy(b);
  if(innerHeight>innerWidth&&!hidden)a.z-=a.distanceTo(b)*.35;
  other.lookAt(a);other.userData.hfov=68;
 }else if(twin){
  const n=+$('count').value,h=actor[0],dist=(h.x-actor[n-1].x)/2;
  other.position.set(h.x-dist-10,h.y-28-dist*.72,h.z+24+dist*.66);
  other.lookAt(h.x-dist,h.y*.4,4);other.userData.hfov=78;
 }
 const ww=innerWidth,hh=innerHeight,cw=twin&&ww>hh?ww/2:ww,ch=twin&&ww<=hh?hh/2:hh;
 frustum(C,mainFrustum,cw,ch);if(twin)frustum(other,secondFrustum,cw,ch);
 const center=C.position.clone().addScaledVector(dir,Math.min(32,11+Math.max(C.position.z-6,0)));
 center.z=3.4;center.x=Math.round(center.x*8)/8;center.y=Math.round(center.y*8)/8;
 lightCam.position.copy(center).addScaledVector(sun,132);lightCam.lookAt(center);lightCam.updateMatrixWorld();
 uni.shadowVP.value.multiplyMatrices(lightCam.projectionMatrix,lightCam.matrixWorldInverse);
 gl.setScissorTest(false);gl.setRenderTarget(target);uni.dep.value=null;uni.pass.value=1;dome.visible=false;
 sunFrustum.setFromProjectionMatrix(uni.shadowVP.value);prepare(true);gl.render(world,lightCam);prepare(false);
 gl.setRenderTarget(null);uni.dep.value=target.depthTexture;uni.pass.value=0;dome.visible=true;
 const w=innerWidth,h=innerHeight;gl.setScissorTest(true);
 if(!twin)drawCamera(C,0,0,w,h);
 else if(w>h){drawCamera(C,0,0,w/2,h);drawCamera(other,w/2,0,w/2,h)}
 else{drawCamera(C,0,h/2,w,h/2);drawCamera(other,0,0,w,h/2)}
 $('scrub').value=t;$('time').textContent=t.toFixed(2);
 $('line').textContent=words.filter(w=>w[0]<=t).at(-1)[1];
 let num=+$('count').value;
 if(experiment){
  const passed=actor.slice(0,num).filter(a=>a.x>=0).length,end=t-actor[num-1].x/3.72;
  $('info').textContent='过村口 '+passed+' / '+num+' 骑　·　首尾相隔 '+(end-21).toFixed(1)+' 秒　·　模拟';
 }else $('info').textContent=mode===11?'乡人望随骑　·　'+(paused?'按继续，目送他离开':'两台相机始终朝向对方'):paused?'时间已停　·　仍可移动、换位或逐帧查看':mode===9?'自由飞行　·　点任一机位复位':(matchMedia('(pointer:coarse)').matches?'单指环顾　·　长按方向键移动':'拖动环顾　·　W A S D 移动　·　Q E 升降　·　空格暂停');
 if(cpu)$('line').textContent+='　·　兼容';
 if(live&&!paused)voices.tick(t,C.position,side,num);
 dirty=false;
}
function stop(){active=false;cancelAnimationFrame(raf);reset();voices?.mute()}
function enter(hash,playSound){
 stop();size();active=true;toggleUI(false);experiment=false;split(false);
 const exact=hash.includes('=');
 travel(exact?Number(hash.split('=')[1])||0:22.35);
 choose(exact?7:0);pause(exact);
 if(hash.startsWith('#take=')){$('count').value='54';updateView();free()}
 if(hash==='#meet')meet();
 if(hash==='#pass')experimentStart();
 if(mode===11)$('views').scrollLeft=$('views').scrollWidth;else $('views').scrollLeft=0;
 audioToggle(playSound);raf=requestAnimationFrame(draw)
}
function destroy(){
 stop();controls.abort();for(const g of groups){g.mesh.material.uniforms.motion.value?.dispose();g.mesh.material.dispose();g.mesh.geometry.dispose();g.mesh.dispose()}
 target.dispose();gl.dispose();voices?.ac.close();canvas.remove()
}
return {enter,stop,destroy,lite,cpu,time:()=>t}
};
