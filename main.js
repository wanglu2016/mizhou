'use strict';
const $=id=>document.getElementById(id), film=document.querySelector('video');
const words=[[0,'江城子 · 密州出猎'],[6,'老夫聊发少年狂'],[9.54,'左牵黄'],[11.92,'右擎苍'],[14.8,'锦帽貂裘'],[17.1,'千骑卷平冈'],[21.28,'为报倾城随太守'],[27.13,'亲射虎，看孙郎'],[33.1,'酒酣胸胆尚开张'],[38.18,'鬓微霜，又何妨'],[44.08,'持节云中'],[46.74,'何日遣冯唐'],[51.01,'会挽雕弓如满月'],[54.93,'西北望，射天狼']];
for(let i=1;i<words.length;i++){
 const [s,phrase]=words[i],a=document.createElement('a');
 a.textContent=phrase+([3,5,7,9,11,13].includes(i)?'。':'，');a.href='#at='+(s+.85);
 $('verse').append(a);if([3,5,7,9,11].includes(i))$('verse').append(document.createElement('br'));
 if(i===7)$('verse').append(document.createElement('br'))
}
let scene=null,task=null,previous='',requested='',audioAllowed=false;
function js(url){return new Promise((res,rej)=>{let s=document.createElement('script');s.onload=res;s.onerror=()=>rej(Error('脚本读取失败'));s.src=url;document.head.append(s)})}
async function boot(lite,compat){
 if(!window.THREE)await js('three.min.js');
 if(!window.Mizhou)await js('world.js?v=2');
 return window.Mizhou(lite,compat)
}
async function route(){
 const here=location.hash;
 const world=/^#(world|lite|compat|meet|pass|at=|take=)/.test(here),cin=here==='#film';
 if(!cin)film.pause();
 if(!world&&scene)scene.stop();
 $('viewer').hidden=true;$('loading').hidden=true;$('cinema').hidden=!cin;
 document.body.style.overflow=cin||world?'hidden':'';
 if(cin){
  if(!film.getAttribute('src'))film.src='Mizhou-web.mp4';
  film.play().catch(()=>{if(!film.error)$('filmStatus').textContent='点播放键开始观看。'});
 }else if(world){
  requested=here;
  const compat=here==='#compat';
  const lite=compat||here==='#lite'||(!scene&&innerWidth<650&&here!=='#world');
  $('loading').hidden=false;$('retry').hidden=true;
  try{
   if(scene&&((compat&&!scene.cpu)||(here==='#lite'&&!scene.lite)||(here==='#world'&&scene.lite))){scene.destroy();scene=null;task=null}
   task??=boot(lite,compat);scene=await task;
   if(location.hash!==here)return;
   $('loading').hidden=true;$('viewer').hidden=false;
   scene.enter(here,audioAllowed);
  }catch(e){
   console.error(e);task=null;
   $('status').textContent=e.message.includes('WebGL')?'当前设备无法启动 WebGL 2':'场景未能加载';
   $('tip').textContent='可以重试，或直接观看短片。';$('retry').hidden=false;
  }
 }else{previous=here;if(!here||here==='#home')window.scrollTo(0,0)}
}
$('retry').onclick=route;
film.onplaying=()=>{$('filmStatus').textContent=''};
film.onerror=()=>{$('filmStatus').textContent='影片读取失败，请刷新重试或下载原片。'};
$('closeFilm').onclick=()=>location.hash=previous||'#home';
$('enterFrame').onclick=()=>{film.pause();location.hash='#take='+(Math.min(1439,Math.floor((film.currentTime+1e-6)*24))/24).toFixed(6)};
$('movie').onclick=()=>{previous='#take='+scene.time();const pos=scene.time();if(!film.getAttribute('src'))film.src='Mizhou-web.mp4';if(film.readyState>=1)film.currentTime=pos;else film.addEventListener('loadedmetadata',()=>{film.currentTime=pos},{once:true});location.hash='#film'};
$('back').onclick=()=>{location.hash='#home'};
window.addEventListener('pointerdown',()=>{audioAllowed=true},{once:true});
window.addEventListener('hashchange',route);
window.addEventListener('keydown',e=>{if(e.key==='Escape'){if(!$('cinema').hidden)$('closeFilm').click();else if(!$('guide').hidden)$('guide').hidden=true;else if(!$('viewer').hidden)location.hash='#home'}});
route();
