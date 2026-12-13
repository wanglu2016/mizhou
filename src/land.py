start('01   常山道  /  loess & fields')
xs=np.unique(np.r_[np.linspace(-2200,-310,96),np.linspace(-309,-182,63),np.linspace(-181,179,1153),np.linspace(180,310,64),np.linspace(311,2200,96)])
ys=np.unique(np.r_[np.linspace(-2200,-181,106),np.linspace(-179,-41,81),np.linspace(-40,40,361),np.linspace(41,179,81),np.linspace(181,2200,106)])
x,y=np.meshgrid(xs,ys)
r=np.hypot(.89*x,y);d=np.abs(y-road(x))
w=fb(x,y,27,6,.51,44);u=fb(x,y,5,4,.55,23);v=noise(x,y,.56,8)
swell=ss(5,41,d)*(1.8*w+.34*u+3.3)+ss(42,168,d)*(6+5*w+6*np.sin(.034*x+.029*y))
mt=ss(192,1120,r)*(134+91*fb(x,y,260,7,.53,2)+70*np.sin(.0051*x+.009*y)**2+49*np.cos(x*.013+y*.002)**2)
mt*=.54
mt+=.53*ss(233,700,r)*(44+28*fb(x,y,100,5,.49,7))
farmland=ss(12,24,d)*ss(187,117,r)
patch=ss(31,17,np.maximum(abs(x+3)*.68,abs(y-19)*1.47))*ss(4.4,11,d)
ditch=np.sqrt(((x+42)*.71)**2+(y+29)**2)+w*1.77
Zland=height(x)+swell+mt+.049*v*ss(3,5,d)+.145*u*ss(3,8,d)+.048*farmland*np.sin(2.86*y-.76*x)
Zland=Zland*(1-patch)+patch*(3.3+.02*v+.052*u)
Zland=Zland*(1-ss(16,8,ditch))+(-1.21+u*.21)*ss(16,8,ditch)
wheel=ss(.18,.018,np.abs(d-.807+.046*u))
Zland-=wheel*.029
strip=noise(np.floor((x+y*.21+.59*u)/33),np.floor((y-x*.24)/16),1,94)
c=C((123,103,57),(185,151,86),.47+.55*w+.31*u+.13*v)
crop=C((101,83,49),(173,129,71),strip*.7+.44+.15*w+.1*np.sin(2.86*y-.76*x))
c+=((crop-c)*farmland[...,None])
c+=((C((68,78,60),(98,98,67),.45+.35*w+.24*u)-c)*ss(108,274,r)[...,None])
dirt=C((142,104,70),(209,171,122),.53+.23*u+.18*v+.22*w-.37*wheel)
c+=(dirt-c)*np.maximum(ss(4.34,2.86,d+.39*u+.18*v),patch*.78)[...,None]
surface('田野 · 中央精细网格',0,x,y,Zland,c)
def ground(x,y):
 i=max(0,min(len(xs)-2,int(np.searchsorted(xs,x))-1));j=max(0,min(len(ys)-2,int(np.searchsorted(ys,y))-1))
 a=(x-xs[i])/(xs[i+1]-xs[i]);b=(y-ys[j])/(ys[j+1]-ys[j]);p=Zland[j,i];q=Zland[j,i+1];r=Zland[j+1,i];s=Zland[j+1,i+1]
 return float(p+(q-p)*a+(r-p)*b+max(0,a+b-1)*(p+s-q-r))
surface('残塘 · 水面',8,*np.meshgrid([-63,-21],[-45,-13]),np.zeros((2,2)),(95,136,126))
del x,y,c,crop,dirt,w,u,v,swell,mt,r,d
start('02   风过疏木  /  trees')
def branch(a,h):return V((cos(a),sin(a),h))
def tree(pine,lod,hue):
 bark=B();leaf=B();wood=pick([(75,62,47),(85,72,53),(64,57,45),(70,60,48)])
 trunk=rr(.012,.024) if pine else rr(.024,.044)
 lean=branch(rr(0,tau),0)*rr(.015,.158);s0=rr(.8,4);tr=[V((0,0,-.13))]
 def axis(t):return lean*t+V((.019*sin(t*6+s0),.027*cos(t*9+s0),t))
 for i in range(10):tr.append(axis(i/9))
 bark.tube(tr,[trunk*1.39]+[trunk*(1.06-i*.107) for i in range(10)],wood,[4,6,10][lod])
 if lod==2:
  for j in range(8):
   v=branch(j*2.4,0)
   bark.tube([axis(.14),axis(.03)+v*.033,axis(-.005)+v*.068,axis(-.05)+v*.14],[.015,.021,.013,.001],wood,6)
 def tuft(p,d,c,size):
  # Branch-tip foliage sprays, separate leaves near the paths.
  dx,dy,dz=d
  for j in range(size):
   a=rr(0,tau);r=rr(.05,1)**.43;u=cos(a);v=sin(a);w=rr(-1,1)*sqrt(1-r*r)
   pt=p+V((u*r*dx,v*r*dy,w*dz));q=rr(0,tau);length=rr(.55,1.52)
   ev=branch(q,rr(-.95,.8))*dx*length*([.32,.186,.117][lod]);right=branch(q+pi*.5,rr(-.82,.82))*dx*length*([.36,.21,.079][lod])
   co=shade(c,rr(.66,1.31)*(.96+.24*w))
   if lod==2:
    leaf.add([tuple(pt-ev),tuple(pt-right),tuple(pt+ev),tuple(pt+right+Z*dz*.08)],[(0,1,2),(0,2,3)],co)
   else:leaf.add([tuple(pt-ev-right),tuple(pt+ev),tuple(pt+right)],[(0,2,1)],co)
 if pine:
  for i in range([16,35,49][lod]):
   t=rr(.19,1);a=i*2.39996+s0;w=(1.1-t)**.64*rr(.12,.3);v=branch(a,0);o=axis(t);h=o+v*w*.54+Z*w*rr(-.36,.12);p=h+v*w*.46+Z*w*.18
   if lod:bark.tube([o,h,p],[trunk*(1.1-t)*.57,.003,.0003],wood,4)
   if t<.28 and rr(0,1)<.6:continue
   col=shade(hue,rr(.7,1.16)*(.73+.41*t))
   for j in range([1,3,6][lod]):
    r=w*[.41,.37,.271][lod]+.009;u=h.lerp(p,rr(-.4,1.24))+branch(a+pi*.5,0)*rr(-w*.32,w*.32)
    tuft(u,(r,r,r*rr(.39,.74)),col,[14,27,42][lod])
  tuft(axis(.988),(.03,.03,.06),hue,15)
 else:
  for j in range([8,12,15][lod]):
   a=j*2.399+s0;t=rr(.3,.89);b=axis(t);v=branch(a,0);r=rr(.21,.448)*(1.23-t)**.48;h=b+v*r*.39+Z*rr(.06,.214);p=h+v*r*.58+Z*rr(.053,.15)
   bark.tube([b,h,p],[trunk*.6,trunk*.37,.002],wood,[3,5,7][lod]);col=shade(hue,rr(.63,1.22))
   for k in range([1,4,7][lod]):
    j1=rr(-1.32,1.32);end=h.lerp(p,rr(.32,1))+branch(a+j1,rr(.16,1.05))*rr(.067,.163)
    if lod:bark.tube([h.lerp(p,.37),end],[.0068,.001],wood,4)
    if lod==2:
     for v1 in range(4):
      v2=end+branch(rr(0,tau),rr(-.6,.81))*rr(.034,.101);bark.rod(end,v2,.0016,wood,3,.0004);tuft(v2,(.057,.059,.055),shade(col,rr(.75,1.25)),35)
    else:
     size=[.136,.101][lod];tuft(end,(size,size,size*.9),col,[39,59][lod])
 return (bark.end('山松 · 干' if pine else '栎 · 干',12,prototype=True),leaf.end('山松 · 针叶' if pine else '栎 · 叶',4,prototype=True))
pinecols=[(54,76,51),(71,87,56),(58,76,52),(52,72,48),(77,90,58)]
oakcols=[(162,62,26),(213,129,36),(163,117,40),(114,115,53),(190,92,31)]
trees={(p,l):[tree(p,l,h) for h in (pinecols if p else oakcols)[:(2 if p else 5)]] for p in [0,1] for l in [0,1,2]}
def plant(a,b,h,l=1,p=0,k=None):
 idx=pick(trees[p,l]) if k==None else trees[p,l][k];M=tr((a,b,ground(a,b)))@rot(rr(-pi,pi))@scale(h*rr(.69,1.17),h*rr(.78,1.12),h)
 for i in idx:place(i,M)
for j in range(78):
 a=rr(-355,355);b=rr(-313,313)
 for _ in range(ri(8,23)):
  x=a+rr(-21,21);y=b+rr(-12,12)
  if abs(y-lane(x))<33 or (abs(x)<45 and 0<y<38):continue
  plant(x,y,rr(3.1,11.2),int(abs(y)<58 and abs(x)<136),ri(0,1))
for i in range(149):
 x=rr(-161,160);y=lane(x)+pick([-1,1])*rr(15,47)
 if (-75<x<40 and y<0) or (-43<x<49 and y>0) or (52<x<111 and y<0):continue
 plant(x,y,rr(3,10),int(i%3==0),int(i%4==0))
for x,y,h,k in [(-9,7,8,0),(10,11,10,1),(16,13,7,4),(-29,10,9,1),(-50,-18,7,3),(-53,-20,5,0),(-4,-7.8,8.4,4),(25,-8,7,2),(44,13,9,4),(87,5,7,0),(-87,1,8,1)]:
 plant(x,y,h,2,0,k)
for j in range(59):
 x=rr(-41,38);y=rr(27,44);plant(x,y,rr(5,12),1,ri(0,1))
# Dormant trees with many fine, forked boughs
bare=[]
for k in range(5):
 b=B()
 def twig(p,d,h,r,depth):
  q=p+d*h;v=p.lerp(q,.56)+branch(rr(0,tau),.02)*(.095*h)
  b.tube([p,v,q],[r,r*.81,r*.48],shade(wood,.71),5 if depth>2 else 3)
  if depth:
   for j in range(3 if depth>1 else 2):
    a=rr(0,tau);w=(d+branch(a,rr(-.46,.87))*rr(.35,1.05)).normalized()
    twig(q if j else v,w,h*rr(.51,.81),r*.53,depth-1)
 twig(V((0,0,-.08)),branch(rr(0,tau),5).normalized(),.374,.033,5)
 bare.append(b.end('疏枝',12,prototype=True))
for i in range(133):
 x=rr(-152,151);y=lane(x)+pick([-1,1])*rr(10,64)
 if -68<x<38 and -46<y<32:continue
 place(pick(bare),tr((x,y,ground(x,y)))@scale(rr(4.2,11.6)))
start('03   黄茅与辙  /  wind in grass')
tufts=[]
for k in range(8):
 b=B()
 for j in range(31):
  a=rr(0,tau);root=branch(a,0)*rr(.01,.35)-.068*Z;v=branch(a,0)*rr(.058,.32);q=branch(a+1.571,0)*rr(.008,.023)
  h=rr(.19,.62);m=root+Z*(h*.66)+v*.27;tip=root+Z*h+v+V((.073,0,0))
  c=shade(pick([(192,143,63),(184,151,83),(154,117,46),(125,118,63),(225,179,98)]),rr(.74,1.19))
  b.add([root-q,root+q,m-q*.77,m+q*.77,tip],[(0,1,2),(2,1,3),(2,3,4)],c)
  b.c[-5:]=[shade(c,t) for t in (.26,.43,.85,1.,1.3)]
  if j<5:
   p=tip+Z*.151+v*.17;b.add([tip-q*.3,tip+q*.3,p,tip+q+Z*.064,tip-q+Z*.064],[(0,1,2),(0,3,2),(0,2,4)],shade(c,1.29))
 tufts.append(b.end('茅 · 穗',5,prototype=True))
for i in range(13700):
 a=rr(-165,165);b=lane(a)+pick([1,-1])*rr(3.25,16.1)
 if -36<a<30 and b>6:continue
 if -67<a<-22 and b<-15:continue
 h=rr(.39,1.39)*(.93+.32*sin(.53*a+b*.6))*(.4+.6*smooth(3.3,5,abs(b-lane(a))))
 place(pick(tufts),tr((a,b,ground(a,b)))@rot(rr(-1.3,1.3))@scale(rr(.92,2.6),rr(.9,2.3),h))
chips=[]
for j in range(8):
 b=B();b.ell((0,0,.08),(1,.72,.49),shade((130,108,85),rr(.62,1.28)),7,rough=.29);chips.append(b.end('土砾',1,prototype=True))
for i in range(3208):
 a=rr(-110,132);b=lane(a)+rr(-5.5,5.5)
 place(pick(chips),tr((a,b,ground(a,b)))@rot(rr(0,6.28))@scale(rr(.009,.043)*(2 if abs(b-lane(a))>3.4 else 1)))
# scattered leaves and horseshoe impressions
b=B()
for j in range(3280):
 x=pick([-9,-4,26,12,87,45])+rr(-8,9);y=lane(x)+rr(-6.6,6.9)
 p=V((x,y,ground(x,y)+.008));a=rr(0,tau);v=branch(a,.08)*rr(.041,.126);q=branch(a+1.57,0)*.026
 b.add([p,p+q+v*.5,p+v,p-q+v*.54,p+.5*v+.012*Z],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],shade(pick(oakcols),rr(.78,1.25)))
for i in range(583):
 x=rr(-92,121);y=lane(x)+rr(-2.5,2.6);z=ground(x,y)+.002
 ps=[(x+.077*cos(a),y+.059*sin(a),z) for a in np.linspace(-2.03,2.03,8)];b.tube(ps,[.009]*8,(112,80,53),4)
b.end('落叶 · 蹄痕',13)
