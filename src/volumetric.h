// shadowed mist in the basin, integrated in camera frusta from a 3D sun visibility field
constexpr int NX=600,NY=180,NZ=54;
vector<unsigned char> lightVolume;
void grid(){
 if(!lightVolume.empty())return;
 lightVolume.resize(NX*NY*NZ);
 #pragma omp parallel for schedule(dynamic,4)
 for(int k=0;k<NZ;k++)for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){
  V o={i*.4f-123,j*.4f-36,k*.4f-1};
  lightVolume[(k*NY+j)*NX+i]=occluded(land.scene,o,sun,570)?0:1;
 }
}
inline float vis(V p){
 V a=(p+V{123,36,1})*2.5f;
 int i=int(a.x),j=int(a.y),k=int(a.z);
 if(i<0||j<0||k<0||i>=NX-1||j>=NY-1||k>=NZ-1)return .47f;
 float u=a.x-i,v=a.y-j,t=a.z-k;
 auto r=&lightVolume[(k*NY+j)*NX+i];int B=NX*NY;
 return mix(mix(mix(r[0],r[1],u),mix(r[NX],r[NX+1],u),v),mix(mix(r[B],r[B+1],u),mix(r[B+NX],r[B+NX+1],u),v),t);
}
constexpr int steps=50;
int ax,ay;
struct Track{float q[steps+1];};
vector<Track> fog;
bool fogOn;
void scatter(){
 fogOn=cam.pos.z<25 && fabs(cam.pos.y)<52;
 if(!fogOn)return;
 grid();ax=width/12+2;ay=height/12+2;fog.resize(ax*ay);
 #pragma omp parallel for
 for(int y=0;y<ay;y++)for(int x=0;x<ax;x++){
  V d=unit(cam.d*cam.f+cam.r*(x*12-width*.5f)+cam.u*(height*.5f-y*12));
  float sum=0;auto &k=fog[y*ax+x];
  k.q[0]=0;
  for(int j=1;j<=steps;j++){
   V p=cam.pos+d*((j-.5f)*.91f);
   float l=vis(p);
   float behind=3.72f*(seconds-21)-p.x;
   if(p.z<8 && fabs(p.y)<18 && behind>0 && behind<105){
    float h=p.z-3.2f-.86f*sinf(.043f*p.x-.2f)-1.36f*sinf(.021f*p.x);
    float y=p.y-5.4f*sinf(.029f*p.x)-2.7f*sinf(.052f*p.x+.11f);
    if(h<2.8f&&fabs(y)<5){
     float opacity=sm(0,11,behind)*sm(105,74,behind)*sm(2.38f,.0f,h)*sm(4.8f,1.f,fabs(y));
     float haze=tex.get((p.x-seconds*1.69f)*.042f,(y+.4f*p.x+h*1.6f-seconds*.55f)*.064f,3).x;
     sum+=opacity*sat(.44f+1.57f*haze)*(11+26*l);
    }
   }
   sum+=l*(.77f+.32f*sm(10.f,2.f,p.z))*0.91f;k.q[j]=sum;
  }
 }
}
inline float beam(int x,int y,float z){
 float a=x/12.f,b=y/12.f,t=min(steps-.001f,z/.91f);
 int i=int(a),j=int(b),k=int(t);float v=t-k;
 auto p=&fog[j*ax+i];auto at=[&](int n){return mix(p[n].q[k],p[n].q[k+1],v);};
 return mix(mix(at(0),at(1),a-i),mix(at(ax),at(ax+1),a-i),b-j);
}
// smooth fall-off around an advecting plume, integrated along the ray through the volume
inline float plume(V origin,V d,float distance,V center,float radius,float h){
 V p=origin-center;
 float dx=1.f/(.00001f+d.x*d.x+d.y*d.y),t=-(p.x*d.x+p.y*d.y)*dx;
 if(t<0||t>distance+radius*3)return 0;
 V q=p+d*t;float r=radius*(.81f+1.26f*sat(q.z/h));
 if(q.z<-.34f*h||q.z>1.2f*h||q.x*q.x+q.y*q.y>sq(r*3))return 0;
 float o=0,inv=1.f/radius;
 for(int i=-3;i<=3;i++){
  float wt=t+r*.54f*i;if(wt>distance)continue;
  V a=p+d*wt;float u=a.z/h;if(u<0||u>1)continue;
  V s=tex.get((a.x-a.y*.73f)*inv*.068f+u*.16f,(u-seconds*.39f)*.31f,2);
  float x=a.x/r-.65f*u-.57f*s.x-.28f*sinf(u*13-seconds*3.1f);
  float y=a.y/r-.29f*s.x+.23f*sinf(u*24-seconds*4);
  float n=sat(1.f-x*x-y*y);o+=n*n*sat(.49f+1.1f*s.x)*sm(0,.09,u)*sm(1,.28,u);
 }
 return o;
}
