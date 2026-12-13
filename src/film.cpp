// Adapted from the renderer for wanglu2016/xishan.
#include<cstdio>
#include<omp.h>
#include<cmath>
#include<vector>
#include<cstdlib>
#include<cstdint>
using namespace std;
using H=void*;
using U=unsigned;
extern "C"{
H rtcNewDevice(const char*); H rtcNewScene(H);H rtcNewGeometry(H,unsigned); void rtcSetSharedGeometryBuffer(H,U,U,U,const void*,size_t,size_t,size_t);void rtcCommitGeometry(H);U rtcAttachGeometry(H,H);void rtcCommitScene(H);void rtcIntersect1(H,void*,void*);void rtcOccluded1(H,void*,void*);int rtcGetDeviceError(H);
}
struct V{float x,y,z;};
struct alignas(16) Ray{V p;float tnear;V d; float time,tfar;U mask,id,flags; V ng;float u,v;U prim,geom,inst[16];};
#include<algorithm>
#include<cstring>
#include<array>
#include<cassert>
#include<string>
#include<fstream>
#include<limits>
#include<random>
extern "C" {void rtcReleaseScene(H);void rtcReleaseGeometry(H); void rtcSetSceneBuildQuality(H,U);void rtcSetGeometryBuildQuality(H,U);}
using byte_t=unsigned char;
constexpr V up={0,0,1},one={1,1,1};
inline V operator+(V a,V b){return {a.x+b.x,a.y+b.y,a.z+b.z};}
inline V operator-(V a,V b){return {a.x-b.x,a.y-b.y,a.z-b.z};}
inline V operator*(V a,V b){return {a.x*b.x,a.y*b.y,a.z*b.z};}
inline V operator*(V a,float b){return {a.x*b,a.y*b,a.z*b};}
inline V operator/(V a,float b){return a*(1.f/b);}
inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline V cross(V a,V b){return {a.y*b.z-b.y*a.z,a.z*b.x-b.z*a.x,a.x*b.y-b.x*a.y};}
inline float len(V a){return sqrtf(dot(a,a));}
inline V unit(V a){return a/sqrtf(1.e-18f+dot(a,a));}
inline float sat(float a){return max(0.f,min(1.f,a));}
inline V clampv(V a){return {sat(a.x),sat(a.y),sat(a.z)};}
inline float sm(float a,float b,float x){float t=sat((x-a)/(b-a));return t*t*(3-2*t);}
inline float sq(float x){return x*x;}inline V sq(V a){return a*a;}
inline V mix(V a,V b,float t){return a+(b-a)*t;}
inline float mix(float a,float b,float t){return a+(b-a)*t;}
inline float lum(V a){return dot(a,{.26f,.61f,.13f});}
inline U hash1(U v){v ^= v>>16; v*=0x7feb352d; v^=v>>15; v*=0x846ca68b; v^=v>>16;return v;}
inline float rnd(U i){return (hash1(i)&0xffffff)*5.96046448e-8f;}
struct M{V row[3];};
struct Transform{float a[3][4];V mul(V x,float w)const{return {a[0][0]*x.x+a[0][1]*x.y+a[0][2]*x.z+a[0][3]*w,a[1][0]*x.x+a[1][1]*x.y+a[1][2]*x.z+a[1][3]*w,a[2][0]*x.x+a[2][1]*x.y+a[2][2]*x.z+a[2][3]*w};}};
struct Col{byte_t r,g,b;};
struct Tri{U a,b,c;};
struct Source {int alias=-1;float rate=0,phase=0;vector<vector<V>> frames,norms;int k;vector<V> p,n;vector<Col> c;vector<Tri> f;};
struct Inst {int i;Transform tr;};
struct Moving {int i;array<Transform,1440> tr;};
struct SceneData {vector<V> p;vector<Tri> f;struct Attr{V n;float ao;V col;int k;};vector<Attr> attrs;H scene=nullptr;};
H device;SceneData land,movegeo;vector<Source> src;vector<Moving> moving;
V sun=unit({-.85f,-.49f,.294f});
double t0;
void logt(const char*s){fprintf(stderr,"%s   %.3f s\n",s,omp_get_wtime()-t0);}
template<class T>void readv(FILE* f,vector<T>&v,size_t n){v.resize(n);if(fread(v.data(),sizeof(T),n,f)!=n)abort();}
float cliptime;
void push(SceneData& scene,int index,const Transform &m){
 auto&base=src[index];auto&g=src[base.alias<0?index:base.alias];if(g.k==8)return;
 float phase=base.rate*cliptime+base.phase;phase=(phase-floorf(phase))*g.frames.size();
 int f=phase,f1=(f+1)%max(1,int(g.frames.size()));phase-=f;bool flex=g.frames.size();
 U off=scene.p.size();
 V i=m.mul({1,0,0},0),j=m.mul({0,1,0},0),k=m.mul({0,0,1},0);
 i=i/dot(i,i);j=j/dot(j,j);k=k/dot(k,k);
 for(U a=0;a<g.p.size();a++){
  V p=m.mul(flex?mix(g.frames[f][a],g.frames[f1][a],phase):g.p[a],1);scene.p.push_back(p);
  auto n=flex?mix(g.norms[f][a],g.norms[f1][a],phase):g.n[a];auto c=g.c[a];V col=sq(V{float(c.r),float(c.g),float(c.b)}/255.f);
  scene.attrs.push_back({unit(i*n.x+j*n.y+k*n.z),.75f,col,g.k});
 }
 for(auto f:g.f)scene.f.push_back({off+f.a,off+f.b,off+f.c});
}
void commit(SceneData&s,bool fast=false){
 s.scene=rtcNewScene(device);auto g=rtcNewGeometry(device,0);
 if(fast){rtcSetSceneBuildQuality(s.scene,0);rtcSetGeometryBuildQuality(g,0);}
 rtcSetSharedGeometryBuffer(g,1,0,0x9003,s.p.data(),0,12,s.p.size());rtcSetSharedGeometryBuffer(g,0,0,0x5003,s.f.data(),0,12,s.f.size());
 rtcCommitGeometry(g);rtcAttachGeometry(s.scene,g);rtcReleaseGeometry(g);rtcCommitScene(s.scene);if(rtcGetDeviceError(device))abort();
}
inline bool hit(H s,V o,V d,float far,Ray& r){
 r.p=o;r.d=d;r.tnear=.002f;r.tfar=far;r.time=0;r.mask=~0u;r.id=0;r.flags=0;r.geom=~0u;rtcIntersect1(s,&r,nullptr);return r.geom!=~0u;
}
inline bool occluded(H s,V o,V d,float far){
 Ray r;r.p=o;r.d=d;r.tnear=.002f;r.tfar=far;r.time=0;r.mask=~0u;r.id=0;r.flags=0;rtcOccluded1(s,&r,nullptr);return r.tfar<0;
}
void loadScene(){
 FILE*f=fopen("plain.bin","rb");device=rtcNewDevice(nullptr);int n,m,k;
 while(1){
  if(fread(&n,4,1,f)!=1)abort();fread(&m,4,1,f);fread(&k,4,1,f);if(!n)break;
  src.emplace_back();auto& s=src.back();s.k=k;if(n<0){s.alias=m;continue;}readv(f,s.p,n);readv(f,s.n,n);readv(f,s.c,n);readv(f,s.f,m);
 }
 fread(&n,4,1,f);fread(&m,4,1,f);vector<Inst> items;readv(f,items,n);readv(f,moving,m);
 int nm;fread(&nm,4,1,f);
 for(int i=0;i<nm;i++){
 int idx,ct;fread(&idx,4,1,f);fread(&ct,4,1,f);auto& a=src[idx];fread(&a.rate,4,1,f);fread(&a.phase,4,1,f);
 if(a.alias>=0)continue;
 a.frames.resize(ct);a.norms.resize(ct);
 for(int j=0;j<ct;j++){
 auto& pos=a.frames[j];readv(f,pos,a.p.size());auto& ns=a.norms[j];ns.resize(pos.size());
 for(auto t:a.f){V n=unit(cross(pos[t.b]-pos[t.a],pos[t.c]-pos[t.a]));for(auto v:{t.a,t.b,t.c})ns[v]=ns[v]+n;}
 for(auto& n:ns)n=unit(n);
 }}
 fclose(f);
 size_t nv=0,nf=0;for(auto &s:items){nv+=src[s.i].p.size();nf+=src[s.i].f.size();}
 land.p.reserve(nv+4);land.attrs.reserve(nv+4);land.f.reserve(nf+4);
 for(auto&s:items)push(land,s.i,s.tr);
 logt("Mesh");commit(land);logt("BVH");
}
void update(int f){cliptime=f/24.f;
 if(moving.empty())return;
 auto &s=movegeo;if(s.scene)rtcReleaseScene(s.scene);s.p.clear();s.attrs.clear();s.f.clear();
 for(auto &a:moving)push(s,a.i,a.tr[f]);commit(s,true);
}
void bake(int quality){
 if(!quality)return;
 vector<byte_t> ao(land.p.size());
 string cache="lighting"+to_string(ao.size())+"-"+to_string(quality);
 FILE*fp=fopen(cache.c_str(),"rb");
 if(fp){if(fread(ao.data(),1,ao.size(),fp)!=ao.size())abort();fclose(fp);}
 else{
 #pragma omp parallel for schedule(dynamic,2048)
 for(U i=0;i<ao.size();i++){
  V p=land.p[i],n=land.attrs[i].n;int k=land.attrs[i].k;
  bool leaves=k==4||k==5;
  if(leaves)n=unit(n*(n.z>0?.39f:-.39f)+up);
  bool far= fabs(p.y)>46||fabs(p.x)>123;
  int count=quality*(far?2:(leaves?3:6));V axis=unit(cross(n,fabs(n.x)<.8f?V{1,0,0}:up)),b=cross(n,axis);
  float ph=rnd(i)*6.2832f;V orig=p+n*(k==0?.18f:leaves?.028f:.011f);
  int lit=0;
  for(int j=0;j<count;j++){
   float t=(j+.5f)/count;V d=n*sqrtf(1-t)+(axis*cosf(ph)+b*sinf(ph))*sqrtf(t);ph+=2.39996f;
   lit+=!occluded(land.scene,orig,d,(k==0?6.f:(leaves?4.4f:9.f))*(.28f+.72f*rnd(i+j)));
  }
  ao[i]=byte_t(255.f*lit/count+.1f);
 }
 fp=fopen(cache.c_str(),"wb");fwrite(ao.data(),1,ao.size(),fp);fclose(fp);
 }
 for(U i=0;i<ao.size();i++)land.attrs[i].ao=ao[i]/255.f;
 logt("Sky visibility");
}
// Band-limited world-space fractal textures. Each sample stores height and two partials.
float value(float x,float y,int mask){
 int i=floorf(x),j=floorf(y);float u=x-i,v=y-j;u*=u*(3-2*u);v*=v*(3-2*v);
 auto f=[mask](int a,int b){return rnd((a&mask)*217391u+(b&mask)*7331u+mask);};
 return mix(mix(f(i,j),f(i+1,j),u),mix(f(i,j+1),f(i+1,j+1),u),v)-.5f;
}
struct Tex{
 vector<V> z[10];
 void init(){
 for(int l=0;l<10;l++){
 int sz=2048>>l,m=sz-1;z[l].resize(sz*sz);auto& r=z[l];
 #pragma omp parallel for
 for(int i=0;i<sz;i++)for(int j=0;j<sz;j++){
  float h=0,A=1;
  if(!l){for(int q=8;q<=1024;q*=2){float v=value(float(j*q)/sz,float(i*q)/sz,q-1);h+=A*(.6f*v+.89f*(.193f-fabs(v)));A*=.73f;}}
  else{auto& w=z[l-1];int x=4*i*sz+j*2;h=.25f*(w[x].x+w[x+1].x+w[x+sz*2].x+w[x+sz*2+1].x);}
  r[i*sz+j].x=h;
 }
 for(int i=0;i<sz;i++)for(int j=0;j<sz;j++){
  V&v=r[i*sz+j];v.y=(r[i*sz+((j+1)&m)].x-r[i*sz+((j-1)&m)].x);v.z=(r[((i+1)&m)*sz+j].x-r[((i-1)&m)*sz+j].x);
 }
 }
 }
 inline V get(float x,float y,int l=0)const{
 int bits=11-l,sz=1<<bits,m=sz-1;
 x*=sz;y*=sz;int i=floorf(x),j=floorf(y);float u=x-i,v=y-j;int p=(j&m)<<bits,q=((j+1)&m)<<bits;
 const V *r=z[l].data();return mix(mix(r[p+(i&m)],r[p+((i+1)&m)],u),mix(r[q+(i&m)],r[q+((i+1)&m)],u),v);
 }
} tex;
float seconds,pix;int width,height;int frame;
struct Lens{V pos,target;float focal;};struct Cam{
 V pos,d,r,u;float f;
 void init(Lens p){pos=p.pos;d=unit(p.target-pos);r=unit(cross(d,up));u=cross(r,d);f=width*(p.focal/36.f);}
};
Cam cam,prevCam;
#include "volumetric.h"
V sky(V d){
 float z=max(.002f,d.z),h=sm(.0,.57,z);
 float k=.161f/(z+.082f),u=d.x*k+.00036f*seconds,v=d.y*k;
 float cloud=sm(-.05f,.41f,tex.get(u,v*1.61f,1).x+.83f*tex.get(u*.44f,v*.7f,2).x);
 float a=sat(dot(sun,d)),glow=sq(sq(sq(a)));
 V hz=mix({1.03f,.974f,.82f},{2.28f,1.38f,.65f},glow);
 V c=mix(hz,{.132f,.298f,.465f},sqrtf(h));
 return mix(c,V{1.25f,1.11f,.975f}*(.71f+.36f*cloud),cloud*.72f)+V{1.67f,1.03f,.48f}*(.48f*glow+2.17f*sq(sq(sq(glow)))+14*powf(a,740)+75*sm(.999947f,.999962f,a));
}
V air(V c,V p,V d,float dist){
 float a=dist*.00171f;
 if(dist>18){
  float m=tex.get((p.x+.23f*p.y+seconds*.8f)*.0026f,p.z*.0059f+p.y*.00052f,2).x;
  a=a*(1-.52f*sm(28,165,p.z)) + sm(18,199,dist)*.36f*sm(54,3,p.z)*max(.08f,.9f+m*.9f);
 }
 float warm=sat(dot(sun,d)*.66f+.29f);
 return mix(c,mix({.46f,.56f,.634f},{1.48f,1.01f,.55f},sq(warm)),1-expf(-max(0.f,a)));
}
inline int lod(float v){return max(0,min(8,int((*(U*)&v)>>23)-127));}
bool actors;
V secondary(V,V,bool);
V shade(const SceneData&s,Ray&ray,V pos,V d,float dist,bool dynamic,bool bounce){
 Tri tri=s.f[ray.prim];auto&a=s.attrs[tri.a];auto&b=s.attrs[tri.b];auto&c=s.attrs[tri.c];float u=ray.u,v=ray.v,w=1-u-v;
 V norm=unit(a.n*w+b.n*u+c.n*v);if(dot(norm,d)>0)norm=norm*-1;V N=norm;
 V al=a.col*w+b.col*u+c.col*v;float ao=a.ao*w+b.ao*u+c.ao*v;int k=a.k;
 float footprint=dist*pix,rough=.13f;
 bool veg=k==4||k==5||k==13;
 if(!veg && k!=9){
  float freq=k==0?.081f:k==1?.29f:k==2?.53f:k==12?.59f:k==3?1.25f:k==7?4.f:.88f;
  float x=pos.x,y=pos.y,z=pos.z;
  float A=(x+.57f*y-.22f*z)*freq,B=(y*.76f+z*.71f-x*.24f)*freq;
  if(k==12||k==0){B=(y*.65f+z*.24f-x*.117f)*freq;A=(x+.48f*y+.08f*z)*freq;}
  if(k==3){A=(x*.13f+y*.26f+z*.37f)*freq;B=(y*1.8f+z*1.29f+x*.072f)*freq;}
  if(k==10){A=(x*.57f+y*.37f)*5.2f;B=(y-.32f*x+z*.88f)*5.2f;}
  int l=lod(footprint*freq*1550+.1f);
  V t=tex.get(A,B,l),g=tex.get((y-.51f*x)*freq*.21f,(z-.43f*x+y*.13f)*freq*.21f,max(0,l-2));
  float st=k==0||k==1||k==2||k==12?1.f:.54f;
  if(k==10)st=.074f;
  if(k==7){
   st=.22f;
   float bx=x-(dynamic?(seconds-21)*3.72f:0);
   float by=y-5.4f*sinf(.029f*x)-2.7f*sinf(.052f*x+.11f);
   t=tex.get((bx-.32f*by)*1.39f,(z+.71f*by)*3.1f,l);
   g=tex.get((by-.6f*bx)*.57f,(z+.23f*bx)*.51f,max(l-2,0));
   al=al*(.955f+.08f*sat(t.x*3));
  }
  if(k==0||k==1||k==2||k==12||k==3){
    float f=k==0?.109f:k==3?3.12f:2.46f;
    V r=tex.get((x-.68f*y+z*.071f)*f,(z*.79f+y*.81f+x*.074f)*f,lod(footprint*f*1450+.2f));
    float fissure=sm(.038f,.001f,fabs(g.x+t.x*.23f+r.x*.062f));
    float grains=(k==0||k==1)?1.f:.69f;
    al=al*((1.f+grains*(r.x*.98f-.41f*fissure))*max(.65f,1+g.z*.89f));
    t.y+=r.y*.67f;t.z+=r.z*.74f;
    if(k==3){
     float vein=sinf((y*8.2f+x*.22f+.48f*t.x+.15f*g.x+z*1.9f)*31.4f);
     al=al*(1-.15f*sq(sat(vein))-.09f*sat(g.x*3));
    }
  }
  al=al*max(.21f,1+st*(t.x*1.05f+g.x*.83f));V dn={t.y+.48f*g.y,t.z+.44f*g.z,t.y*.38f-t.z*.89f};
  norm=unit(norm+dn*(st*1.32f));
  if(k==1){
   float moss=sm(.3f,.81f,g.x*1.04f+.42f*t.x+.34f*N.z);
   al=mix(al,al*V{.53f,.72f,.31f},moss);
   if(pos.z<.55f&&k==1){float wet=sm(.52,.035,pos.z);al=al*(1-.51f*wet);rough+=wet*.87f;}
  }
  if(k==2)rough=.055f;
 }
 if(k==10)rough=.99f;if(k==7)rough=.155f;
 V pt=pos+N*(k==0?.011f:k==2?.017f:.0045f);
 float l=dot(norm,sun);bool lit=(l>-.04f||veg||k==9)&&!occluded(land.scene,pt,sun,780);
 if(lit &&actors && pos.z<28 && fabs(pos.y)<38)lit=!occluded(movegeo.scene,pt,sun,32);
 float skyLight=.18f+.82f*sat(.5f+.5f*N.z);
 if(veg){skyLight=.74f+.15f*fabs(N.z);l=.29f+.74f*fabs(l);}
 if(dynamic){ao=.62f+.33f*sat(norm.z);if(k==13)ao=1;
 if(k==7){
  float light=0;
  for(V v:{V{.64,.17,.74},V{-.31,-.71,.64},V{-.56,.51,.63}}){
   V r=v+norm*.83f;
   light+=!occluded(movegeo.scene,pos+norm*.007f,r,.33f);
  }
  ao*=.37f+.216f*light;
 }}
 V amb=V{.395f,.516f,.677f}*(skyLight*(.06f+.94f*ao)) + V{.043,.036,.026}*(1.2f-.6f*N.z);
 float light=lit?max(0.f,l):0;
 float g=dot(norm,unit(sun-d));g=sq(sq(sq(sat(g))));float spec=rough*g*g*(.19f+rough*sq(g*g));
 V out=al*amb;
 if(lit)out=out+(al*V{3.89f,2.46f,1.22f}+V{1.18f,1.02f,.8f}*spec)*light;
 if(k==9){
  float x=pos.x*.043f+pos.y*.026f,z=-sqrtf(max(.01f,255.f-pos.z))*.05f+seconds*.096f;
  float f=tex.get(x,z,2).x+.7f*tex.get(x*.39f,z*.46f,2).x;
  out=V{.8f,.93f,1.02f}*max(.13f,.64f+1.08f*f+.51f*light+.12f*tex.get(x*4.f,z*3.8f,1).x);
 }
 if(k==10&&!bounce){
  V refl=d+norm*(-2.f*dot(norm,d));V light=secondary(pos+norm*.003f,refl,true);
  out=mix(out,light,.067f+sq(sq(1.f-sat(-dot(d,norm))))*.55f);
 }
 if(k==14)out=al*4.5f;
 if(lit&&k==7){float rim=sq(sq(1-sat(-dot(norm,d))));out=out+V{.48f,.32f,.16f}*(rim*(.07f+.5f*light));}
 return out;
}
V secondary(V p,V d,bool refract){
 Ray r;bool okay=hit(land.scene,p,d,refract?11.f:1400.f,r);bool dyn=false;
 if(actors&&d.z>0){
  Ray a;if(hit(movegeo.scene,p,d,okay?r.tfar:43.f,a)){r=a;okay=true;dyn=true;}
 }
 if(!okay)return refract?V{.043,.084,.079}:sky(d);
 float t=r.tfar;V q=p+d*t;
 V c=shade(dyn?movegeo:land,r,q,d,t+len(cam.pos-p),dyn,true);
 if(refract)return mix(c*V{.64,.87,.81},V{.025,.092,.081},1-expf(-t*1.2f));
 return air(c,q,d,t);
}
V stream(V p,V d,float t){
 float x=p.x,y=p.y,s=seconds;float q=y+s*.42f;
 int m=lod(t*pix*1050+.3f);
 V a=tex.get(.061f*x,.19f*q,m),b=tex.get(.13f*x+s*.011f,.43f*q-.036f*s,m),c=tex.get(.46f*x,.83f*q+s*.045f,min(m+1,8));
 V n=unit(V{a.y*.21f+b.y*.17f+c.y*.14f,a.z*.45f+b.z*.21f+c.z*.18f,1});
 float co=sat(-dot(n,d)),F=.0204f+.9796f*sq(sq(1-co))*(1-co);
 V ref=d+n*(2*co);ref.z=max(.01f,ref.z);
 V tr=d*.75018f+n*(.75018f*co-sqrtf(.4372f+.5628f*co*co));
 V r=secondary(p,ref,false),q1=secondary(p,tr,true);
 float gl=sat(dot(sun,ref)); if(gl>.96f)r=r+V{15,13,8}*powf(gl,680);
 return mix(q1,r,min(1.f,F*1.14f+.033f));
}
struct Sample{V c;float z;};vector<Sample> pass,hist;vector<Col> rgb;
inline V trace(V d,float&depth){
 Ray ray;float water=cam.pos.z>0&&d.z<-.0001f?-cam.pos.z/d.z:3000.f;
 if(water>1250)water=3000;
 bool ok=hit(land.scene,cam.pos,d,water,ray);bool dyn=false;
 if(actors){
  Ray r;if(hit(movegeo.scene,cam.pos,d,ok?ray.tfar:water,r)){dyn=ok=true;ray=r;}
 }
 float t=ok?ray.tfar:water;depth=dyn?-t:t;V p=cam.pos+d*t;
 if(!ok&&water>2000)return sky(d);
 if(!ok){depth=-t;return air(stream(p,d,t),p,d,t);}
 return air(shade(dyn?movegeo:land,ray,p,d,t,dyn,false),p,d,t);
}
V grade(V c,float vig){
 c=c*(.94f*vig);c=mix(one*lum(c),c,.855f);
 auto s=[](float x){x=max(0.f,x);return sqrtf(sat((x*(1.87f*x+.14f))/(x*(1.89f*x+.94f)+.19f)));};
 V p={s(c.x),s(c.y),s(c.z)};
 p=mix(p,V{.035f,.067f,.085f},.17f*sq(1-lum(p)))+V{.016f,.009f,-.012f}*lum(p);
 return clampv(p);
}
void render(int f,Lens lens,bool first){
 frame=f;seconds=f/24.f;prevCam=cam;cam.init(lens);pix=1.f/cam.f;scatter();update(f);actors=!moving.empty();
 const float jx=first?0.f:rnd(f)-.5f,jy=first?0.f:rnd(f+133)-.5f;
 #pragma omp parallel for schedule(dynamic,2)
 for(int y=0;y<height;y++)for(int x=0;x<width;x++){
  int i=y*width+x;
  float xx=x+.5f-width*.5f,yy=height*.5f-y-.5f;
  V d=unit(cam.d*cam.f+cam.r*(xx+jx)+cam.u*(yy+jy));float z;V col=trace(d,z);
  if(fogOn){
   float sz=fabs(z);float fogDensity=beam(x,y,sz)*.00141f;
   col=col+V{1.28f,.91f,.55f}*(fogDensity*(.47f+1.58f*max(0.f,dot(d,sun))));
  }
  if(!first&&z>0){
   V v=cam.pos-prevCam.pos+d*z;float s=prevCam.f/dot(v,prevCam.d);
   float u=width*.5f-.5f+s*dot(v,prevCam.r),t=height*.5f-.5f-s*dot(v,prevCam.u);int k=int(u),l=int(t);
   if(k>=0&&l>=0&&k<width-1&&l<height-1){
    auto r=&hist[l*width+k];V c=mix(mix(r[0].c,r[1].c,u-k),mix(r[width].c,r[width+1].c,u-k),t-l);
    float a=fabs(r[(u-k>.5f)+(t-l>.5f)*width].z-len(v));float w=.65f*sm(z*.03f+.16f,z*.002f+.04f,a);
    col=mix(col,c,w);
   }
  }
  pass[i]={col,z};
 }
 #pragma omp parallel for schedule(static)
 for(int y=0;y<height;y++)for(int x=0;x<width;x++){
  int i=y*width+x;
  V v=pass[i].c;
  if(x&&y&&x<width-1&&y<height-1){
   V u=(pass[i-1].c+pass[i+1].c+pass[i+width].c+pass[i-width].c)*.25f;
   v=mix(v,u,pass[i].z<0?.37f:.145f);
  }
  if(frame>=792&&frame<912){
   float focus=len(cam.d)*(1.671f-.23f*((frame-792)/120.f));float z=fabs(pass[i].z);
   float r=min(1.f,2.1f*fabs(1/focus-1/max(.01f,z)))*width*.0071f;
   if(r>1.f){
    V sum=v;float count=1;
    for(int k=0;k<19;k++){
     float a=k*2.399963f;int xx=x+int(r*sqrtf((k+.5f)/19.f)*cosf(a)),yy=y+int(r*sqrtf((k+.5f)/19.f)*sinf(a));
     if(xx<0||xx>=width||yy<0||yy>=height)continue;
     Sample &q=pass[yy*width+xx];
     if(z<2.6f||fabs(q.z)>2.3f){sum=sum+q.c;count+=1;}
    }
    v=sum/count;
   }
  }
  float vig=1.f-.81f*(sq((x-width*.5f)/width)+sq((y-height*.5f)/width));
  v=grade(v,vig);
  float grain=(rnd(i+frame*43991)-.5f)*.013f;
  v=clampv(v+V{grain,grain,grain});
  rgb[i]={(byte_t)(v.x*255+.5f),(byte_t)(v.y*255+.5f),(byte_t)(v.z*255+.5f)};
 }
 hist.swap(pass);
}
int main(int argc,char**argv){
 t0=omp_get_wtime();width=atoi(argv[1]);height=width*9/16;loadScene();tex.init();logt("Texture");bake(atoi(argv[2]));
 pass.resize(width*height);hist=pass;rgb.resize(pass.size());Lens lens[1440];FILE*file=fopen("lens","rb");fread(lens,sizeof(Lens),1440,file);fclose(file);
 bool raw=atoi(argv[3])>=0;int start=raw?atoi(argv[3]):0,end=raw?atoi(argv[4]):argc-4;
 for(int i=start;i<end;i++){
  int f=raw?i:atoi(argv[4+i]);double st=omp_get_wtime();render(f,lens[f],!raw||i==start);
  FILE* out=stdout;
  if(!raw){string p="p"+to_string(f)+".ppm";out=fopen(p.c_str(),"wb");fprintf(out,"P6\n%d %d\n255\n",width,height);}
  fwrite(rgb.data(),3,rgb.size(),out);if(!raw)fclose(out);
  if(i%12==0||!raw||i<start+3)fprintf(stderr,"%d frame %.3fs   total %.2f\n",f,omp_get_wtime()-st,omp_get_wtime()-t0);
 }
}
