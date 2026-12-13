start('05   道旁庄舍  /  hamlet')
def cottage(x,y,w,d,a,straw=False):
 M=tr((x,y,ground(x,y)+.08))@rot(a)
 b=B();h=2.56;wall=shade((173,139,93),rr(.82,1.13));b.box((0,0,-.33),(w+.76,d+.84,.64),shade(wall,.67))
 for s in (-1,1):
  b.box((s*w/2,0,1.24),(.19,d,2.59),wall)
  e=s*w/2
  b.add([(e,-d/2,h-.1),(e,d/2,h-.1),(e,0,h+1.23)],[(0,1,2)],wall)
  for i in [-1,0,1]:
   b.rod((e,d/2*i,-.1),(e,d/2*i,h),.129,wood,9)
  b.box((s*(w*.25+.32),-d*.5,1.26),(w*.5-.64,.15,2.52),wall)
  b.box((s*1.99,-d*.5-.11,1.43),(1.25,.09,1.28),dark)
  b.box((s*1.99,-d*.5-.166,1.43),(1.08,.03,1.1),shade(paper,.76))
  for i in range(10):b.box((s*1.99+.117*(i-4.5),-d*.5-.19,1.42),(.038,.045,1.16),wood)
  for i in range(3):b.box((s*1.99,-d*.5-.2,1.42+(i-1)*.42),(1.16,.043,.05),wood)
  b.rod((s*.686,-d/2,0),(s*.686,-d/2,h),.107,wood)
  for i in range(4):b.box((s*(.081+.149*i),-d/2+.04,1.11),(.143,.09,2.26),shade(wood,rr(.72,.97)))
  b.ell((s*.132,-d/2-.026,1.13),(.048,.034,.045),gold,9)
  b.rod((-w/2-.39,s*d/2,h-.11),(w/2+.39,s*d/2,h-.11),.151,wood,10)
  for j in [0,1]:
   b.box((0,s*d*.5,h-.21*j-.09),(w+.58,.186,.13),wood)
  # layered eaves, ridge and purlins
  c=(157,123,68) if straw else (81,82,77)
  for j in range(7):
   u=j/6
   def roof(u):return (s*(d/2+.79)*u,h+1.28*(1-u)**1.48-.32*u)
   y0,z0=roof(u);y1,z1=roof(u+1/6)
   b.rod((-w/2-.56,y0,z0-.12),(w/2+.56,y0,z0-.12),.08,wood,7)
   if j==6:continue
   b.box((0,(y0+y1)*.5,(z0+z1)*.5),(w+1.29,math.hypot(z1-z0,y1-y0)+.099,.124),c,0,atan2(z1-z0,y1-y0))
   for t in range(66 if straw else 39):
    xx=(w+1.18)*(t/(65 if straw else 38)-.5)
    b.rod((xx,y0,z0+.041),(xx+rr(-.012,.012),y1+s*.103,z1+.023),rr(.069,.092) if straw else .063,shade(c,rr(.72,1.22)),5)
 b.box((0,d/2,1.21),(w,.18,2.64),wall)
 b.rod((-w*.5-.71,0,h+1.36),(w*.5+.71,0,h+1.36),.143,shade(c,.69),9)
 b.end('草庐' if straw else '灰瓦屋 · 棂窗',3,M)
for j,(x,y,a) in enumerate([(-22,16,.2),(-10,18,-.14),(2,17,.12),(15,20,.17),(26,18,-.27),(-14,27,.1),(-1,27,.21),(10,29,.05),(-35,20,-.35)]):cottage(x,y,rr(6.3,8.9),rr(4,5.4),a,j%3!=2)
def fence(x,y,l,ang):
 b=B();D=V((cos(ang),sin(ang),0));p=V((x,y,0))
 for i in range(l):
  q=p+D*i;q.z=ground(q.x,q.y)
  b.rod(q-.12*Z,q+Z*rr(.88,1.24)+D*rr(-.07,.07),rr(.041,.065),shade(wood,rr(.6,1.15)),6)
  if i:
   for k in range(5):
    b.rod(q-D*1.14+Z*(.17*k+.18+old.z-q.z),q+D*.13+Z*(.17*k+.19),rr(.014,.032),shade(cedar,rr(.61,.98)),6)
  old=q.copy()
 b.end('柴扉',3)
for a in [(-26,9,16,-.06),(-6,9,6,.15),(8,10,21,.14),(-18,-13,10,.12),(13,-4,16,-.18),(-61,-24,14,-.66)]:fence(*a)
def jar(b,x,y,z,h,col):
 j=len(b.p)
 loft(b,[(0,0,.21,.21),(.08,0,.251,.251),(.48,0,.381,.381),(.67,0,.36,.36),(.82,0,.275,.275),(.88,0,.146,.146),(.956,0,.149,.149),(.979,0,.193,.193),(1,0,.198,.198),(.996,0,.142,.142),(.91,0,.132,.132,0,.18)],col,20)
 change(b,j,tr((x,y,z))@scale(h))
def cart(x,y,z,a):
 b=B();M=tr((x,y,z))@rot(a)
 for s in (-1,1):
  b.tube(circle((0,.814*s,.658),.61,2,36),[.057]*37,wood)
  b.tube(circle((0,.814*s,.658),.655,2,36),[.017]*37,ink,5)
  for q in range(12):
   t=q*tau/12;b.rod((0,.814*s,.658),(.595*cos(t),.814*s,.658+.595*sin(t)),.028,cedar,6)
  b.box((1.15,.535*s,.642),(4.63,.085,.117),wood)
  for i in [-1,0,1]:b.rod((i*1.06,s*.631,.73),(i*1.06,s*.681,1.32),.046,wood,7)
  for h in range(3):b.box((0,.69*s,h*.139+.92),(2.3,.072,.124),shade(cedar,rr(.76,1.05)))
 b.rod((0,-.98,.659),(0,.98,.659),.103,wood,11)
 for j in range(10):b.box((j*.22-.99,0,.768),(.212,1.38,.071),cedar)
 for j in range(7):b.ell((rr(-.75,.75),rr(-.34,.34),1+j*.066),(.374,.384,.242),shade((165,133,91),rr(.79,1.21)),12,a=rr(-1,1),k=.65,rough=.073)
 b.end('歇车 · 辐轮与麻袋',3,M)
for x,y,a in [(-6,5.87,.018),(17,10.6,.07),(-16,13,-.81)]:cart(x,y,ground(x,y),a)
# Bench, used cups, spilled liquid, bruised fruit
table=tr((3.75,5.84,ground(3.75,5.84)))@rot(.2);b=B()
for i in (-1,1):
 for j in (-1,1):b.box((i*.63,j*.29,.389),(.08,.08,.78),wood)
 b.box((i*.63,0,.23),(.064,.67,.074),wood)
for i in [-1,0,1]:b.box((0,.256*i,.766),(1.57,.252,.07),shade(cedar,1+i*.12))
b.end('路边 · 榆木案',3,table)
b=B()
jar(b,.369,-.11,.802,.455,(100,64,37));jar(b,.22,-.213,.802,.252,(139,130,85))
for i,(x,y) in enumerate([(-.11,.011),(-.34,-.15),(.034,.201)]):
 j=len(b.p);loft(b,[(0,0,.036,.036),(.017,0,.041,.041),(.024,0,.069,.069),(.052,0,.089,.089),(.088,0,.102,.102),(.089,0,.095,.095),(.039,0,.071,.071),(.027,0,.038,.038)],(156,179,147),36);change(b,j,tr((x,y,.804)))
 b.rod((x,y,(.839)),(x,y,.844),.074,(99,55,16),32)
 b.tube(circle((x-.053,y+.021,.801),.061),[.0017]*23,(97,65,36),6)
for i in range(8):b.ell((rr(-.67,-.42),rr(.04,.26),.856),(.045,.048,.056),shade((170,72,27),rr(.7,1.26)),13)
b.end('薄酒 · 青釉盏与陶壶',10,table)
for j in range(22):
 x=rr(-20,20);y=rr(11,14.8);b=B()
 for m in range(ri(1,4)):jar(b,m*.47,0,0,rr(.42,.654),pick([(105,65,34),(99,80,51),(77,77,54)]))
 b.end('瓮',10,tr((x,y,ground(x,y))))
start('06   观者  /  bystanders')
people=[]
for j in range(7):
 b=B();person(b,j,0,False,rr(-.49,.49));people.append(b.end('乡人 · %d'%j,7,prototype=True))
for i in range(42):
 x=rr(-23,23);s=pick([-1,1,1]);y=lane(x)+s*rr(4.38,6.62)
 if (s==1 and -8<x<7) or (s==-1 and -10<x<4):continue
 h=rr(.83,1.067);z=ground(x,y)+.878*h
 def watch(t,x=x,y=y,z=z,h=h,s=s):
  a=-s*1.57+s*(smooth(-11,27,lead(t)-x)*1.17-.59)
  return tr((x,y,z))@rot(a)@scale(h)
 place(pick(people),func=watch)
