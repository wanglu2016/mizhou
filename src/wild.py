start('07   黄犬、苍鹰、野兔  /  animals')
def runner(f,rabbit=False):
 a=f*tau;b=B();c=(195,125,53) if not rabbit else (143,119,90);light=shade(c,1.33)
 b.ell((0,0,.432),(.323,.119,.137),c,18,-.106+.125*cos(a))
 b.ell((.167,0,.423),(.173,.131,.178),light,14,.18)
 b.ell((.232,0,.559),(.132,.112,.179),c,13,-.39)
 b.ell((.331,0,.667),(.129,.104,.117),c,14,.17)
 b.ell((.432,0,.623),(.122,.071,.063),light,12,.15)
 b.ell((.528,0,.62),(.036,.065,.033),ink,9)
 b.rod((.184,0,.492),(.204,0,.529),.132,red,14)
 for s in (-1,1):
  b.ell((.394,s*.084,.689),(.019,.013,.015),ink,8)
  b.ell((.258,.063*s,.764),(.046,.044,.224 if rabbit else .093),shade(c,.71),10,-.617+.192*sin(a))
  b.rod((.398,.057*s,.607),(.502,.05*s,.589),.007,ink,6)
 if not rabbit:
  b.tube([(-.24,0,.464),(-.401,0,.54),(-.527,.077*sin(a),.667),(-.592,.114*sin(a),.702),(-.639,.14*sin(a),.651+.053*sin(a))],[.047,.041,.039,.03,.004],c,9)
 else:b.ell((-.314,0,.456),(.087,.074,.072),ivory)
 dz=.048*cos(2*a);change(b,0,tr((0,0,dz)))
 for s in [-1,1]:
  for fr in [1,-1]:
   x,z,v=step(f+.13*s+.5*(fr>0),1.425,.247)
   ax=fr*.201;ay=.084*s;hz=.045+.156*z
   b.tube([(ax,ay,.456+dz),(ax-fr*.038+x*.32,ay,.325+dz),(ax+fr*.052+x*.51,ay,.234+z*.089),(ax+x-.028,ay,hz+.049),(ax+x,ay,hz)],[.083,.065,.041,.023,.022],c,8)
   b.ell((ax+x+.021,ay,hz),(.062,.035,.04),light,8)
 return b
dog=cycle('黄犬 · 逐风',7,runner,2.61,14)
def dogrun(t):
 x=lead(t)+2.81+.77*sin(t*.93)
 return onroad(x,1.34+.67*sin(t*.82))@rot(.134*cos(t*.82))
place(dog,func=dogrun)
place(phase(dog,.5),func=lambda t:onroad(lead(t)-3.89,-2.966+.21*cos(t*1.26))@scale(.88))
rabbit=cycle('草兔',7,lambda f:runner(f,True),4.5,12)
place(rabbit,func=lambda t:onroad(lead(t)+9.3,2.98+.55*sin(.92*t))@scale(.422))
def hawk(f):
 b=B();a=f*tau;dark=(59,45,33);light=(156,128,88)
 b.ell((0,0,0),(.27,.101,.092),dark,17)
 b.ell((.189,0,.012),(.11,.082,.087),light,15)
 b.tube([(.274,0,.024),(.334,0,.017),(.341,0,-.029)],[.044,.028,.002],gold,8)
 for j in range(-5,6):
  c=shade((108,91,71),.82+.13*cos(j))
  b.ell((-.306,j*.018,0),(.203,.028,.012),c,10,.068,-j*.04)
 for s in (-1,1):
  b.ell((.238,s*.065,.048),(.015,.012,.014),ink,8)
  j=len(b.p)
  b.ell((.021,.206*s,0),(.151,.281,.051),dark,14)
  for i in range(14):
   u=i/13;v=(.076+.398*u)*s
   b.ell((-.104+u*.084,v,-.014),(.223,.04,.014),shade(light,.51+.19*cos(i*2.6)),10,.003,s*(.244-.64*u))
  m=len(b.p)
  b.ell((.039,.497*s,0),(.119,.19,.037),dark,13)
  for k in range(10):
   q=k/9;pt=(.116-q*.271,(.826-.269*q)*s,.005)
   b.tube([(.105-.16*q,.405*s,0),pt,(pt[0]-.031,pt[1]+.114*s,.036)],[.034,.025,.003],shade(dark,.8+.19*cos(k*8)),7)
  change(b,m,tr((0,s*.417,0))@bank(.46*s*sin(a-1.37))@tr((0,-s*.417,0)))
  change(b,j,bank(s*(.41*sin(a)+.056)))
 return b
eagle=cycle('苍鹰 · 掠野',7,hawk,1.64,16)
def flight(t):
 x=lead(t)+4.84+1.49*sin(.67*t)
 return onroad(x,-1.61+.72*sin(.83*t))@bank(.19*sin(.79*t))@tr((0,0,3.89+.92*sin(.78*t)))
place(eagle,func=flight)
for j in range(9):
 def bird(t,j=j):
  x=-88+j*1.37+4.23*t;y=13+6*sin(.53*j+.17*t)
  return tr((x,y,17+j*.84+2.9*sin(.37*t+j*.3)))@scale(.416)
 place(phase(eagle,(j%4)*.25),func=bird)
start('08   归衣  /  windborne leaves')
b=B();b.add([(-.069,0,0),(0,.04,-.009),(.07,0,0),(0,-.04,-.009),(0,0,.02)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],(190,59,19))
leafidx=b.end('风叶',13,prototype=True)
for j in range(84):
 x,y=pick([(-9,7),(-4,-7.8),(10,11),(25,-8),(44,13),(87,5)])
 def drift(t,x=x,y=y,j=j):
  u=t*.136+j*1.618;v=u%1
  # continuous swirl, no teleport on wrap
  a=u*tau;px=x+3.9*sin(a)+2.7;py=y+3.6*cos(a+.15*j)
  return tr((px,py,ground(px,py)+.34+3.1*(1+cos(a+.63))+.17*sin(a*6)))@rot(a*3)@tilt(7*a+j)@scale(1.09)
 place(leafidx,func=drift)
