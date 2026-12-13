"""Mizhou. Stereo Foley and score. All waveforms synthesized. Filters derived from Xishan."""
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write
import numpy as np
R=np.random.default_rng(567755);un=R.uniform
fs=48000;n=fs*60;pi=np.pi
def norm(x):return x/(x.std()+1e-12)
def band(x,lo,hi):
 return norm(sosfilt(butter(2,(lo,hi),btype='bandpass',fs=fs,output='sos'),x))
def brown(n,f1,f2):return band(R.standard_normal(n),f1,f2)
def env(ps,t):return np.interp(t,*zip(*ps))
def smoothwave(t,period):
 return np.interp(t,np.arange(-period,62+period,period),R.uniform(.4,1,len(np.arange(-period,62+period,period))))
sound=np.zeros((n,2));t=np.arange(n)/fs
def add(ts,s,vol,pan,rev=0):
 i=int(ts*fs);pan=min(1,max(-1,pan));w0=vol*np.sqrt([(.5-pan*.45),(.5+pan*.45)])
 for k in [0,1]:
  b=i+int((1-2*k)*pan*.0003*fs)
  if b<0 or b>=n:continue
  l=min(n-b,len(s));sound[b:b+l,k]+=w0[k]*s[:l]
 if rev:
  for dt,a in [(.075,.26),(.167,.13),(.26,.086),(.45,.06)]:add(ts+dt*un(.95,1.05),s,a*rev*vol,-pan*un(.25,.96))
def unit(d):return np.arange(round(d*fs))/fs
def bell(start,hz,gain,p,d=1):
 u=unit(d*2.2)
 s=sum(w*np.sin(2*pi*hz*h*u+un(0,pi))*np.exp(-u/(d*life)) for h,w,life in [(1,.7,.54),(1.018,.18,.36),(1.44,.51,.357),(2.133,.42,.217),(2.74,.296,.191),(3.95,.18,.089),(5.13,.148,.125)])
 add(start,s*(1-np.exp(-u*394))*.73,gain,p,.64)
import json
from pathlib import Path
route=json.loads(Path('route.json').read_text())
lens=np.fromfile('lens','f').reshape(-1,7)
# Camera forward +Y in the local convention, listener right is forward cross up.
def ears(ts,x,y,z):
 c=lens[max(0,min(1439,round(ts*24)))];a,b=c[3:5]-c[:2]
 dx=x-c[0];dy=y-c[1];dz=z-c[2];dist=np.sqrt(dx*dx+dy*dy+dz*dz)+.01
 return dist,.92*(b*dx-a*dy)/(dist*np.hypot(a,b))
def lane(x):return 5.4*np.sin(.029*x)+2.7*np.sin(.052*x+.11)
def rz(x):return 3.2+.86*np.sin(.043*x-.2)+1.36*np.sin(.021*x)
# Wet edge of the pond and the open field
for side in range(2):
 sound[:,side]=(.011*brown(n,87,232)*smoothwave(t,1.35)+.009*brown(n,330,1370)*smoothwave(t,1.91)+.004*brown(n,2000,5740)*smoothwave(t,.27)*smoothwave(t,2.4))
 sound[:,side]+=(brown(n,488,2698)*.009+brown(n,163,711)*.01)*env([(0,.68),(3,1),(6.75,0)],t)*smoothwave(t,.155)
def hoof(i):
 u=unit(.146);k=un(.78,1.13)
 g=(1-np.exp(-u*1670))*np.exp(-u*32)
 dull=1.23*np.sin(2*pi*k*(79*u+.59*(1-np.exp(-u*105))))*g+.22*brown(len(u),61,282)*g
 clack=(.67*brown(len(u),680,2890)+.77*np.sin(2*pi*k*379*u))*np.exp(-u*124)
 grit=brown(len(u),3300,6980)*np.exp(-u*24)*.098
 return dull,clack+grit
bank=[hoof(j) for j in range(31)]
for j,(dx,y,phase,scale,k) in enumerate(route):
 for beat in range(-1,183):
  ts=(beat*.5-phase)/1.5
  if ts<0 or ts>=60:continue
  x=(ts-21)*3.72+dx;d,pan=ears(ts,x,lane(x)+y,rz(x))
  if d>74:continue
  amp=.125/(1+(d/4.6)**1.83)
  for delay in (0,un(.024,.049)):
   a,b=bank[R.integers(31)]
   add(ts+d/343+delay,a+b/(1+d*.091),amp*un(.53,1.13),pan)
  if beat%8==0 and d<15:bell(ts+.136,un(1350,2270),amp*.153,pan,.27)
# Audience stirs, voices are vowel-like resonances without speech.
for i in range(54):
 ts=un(18.2,32.5);x=un(-10,19);d,p=ears(ts,x,lane(x)+np.sign(un(-1,1))*5,4.88)
 u=unit(un(.25,1.22));hz=un(88,204)*(1+.146*np.sin(u*5.4)+.072*u)
 w=np.cumsum(2*pi*hz/fs);v=sum(np.sin(w*k+un(0,6))*(.29+.7*np.exp(-((k*hz-705)/146)**2))/k for k in range(1,14))
 add(ts,v*np.maximum(0,np.sin(pi*u/u[-1]))**2,.025/(1+d*.15),p,.36)
# Exhalation and a short whinny
for ts,idx in [(7.35,0),(22.1,2),(28.55,9),(40.29,1)]:
 x=(ts-21)*3.72+route[idx][0];d,p=ears(ts,x,lane(x)+route[idx][1],rz(x)+1.55)
 u=unit(1.15)
 add(ts,(.54*brown(len(u),132,691)+.21*brown(len(u),747,2750))*np.exp(-u*3.74)*(1-np.exp(-u*64))*(.72+.28*np.sin(u*93)),.18/(1+d*.146),p,.38)
u=unit(1.87);a=np.cumsum(2*pi*env([(0,402),(.14,673),(.44,599),(1.26,328),(1.87,231)],u)*(1+.043*np.sin(39*u))/fs)
add(24.61,(np.sin(a)+.35*np.sin(2*a)+.22*np.sin(3*a)+.15*brown(len(u),711,1591))*np.maximum(0,np.sin(pi*u/u[-1]))**1.2*(.54+.46*np.sin(43*u)**2),.047,.62,.63)
for ts in [1.8,2.31,4.02,11.83,14.7,36.16,53.3,54.22]:
 u=unit(un(.25,.56));freq=un(1530,2430)*(1+.47*np.sin(5*u+.2)+.019*np.sin(80*u))
 if 10<ts<15:freq*=.58
 a=np.cumsum(freq*2*pi/fs)
 add(ts,(np.sin(a)+.16*np.sin(2*a))*np.maximum(0,np.sin(pi*u/u[-1]))**2,.022,un(-1,1),.57)
for ts,note in [(33.27,1321),(33.45,1920),(35.69,1078)]:bell(ts,note,.043,-.22,.45)
# A phrase written for this scene. Breath, drum and palm accents.
def flute(ts,hz,duration,pan,amp):
 u=unit(duration);v=np.maximum(0,np.sin(pi*u/u[-1]))**.69
 freq=hz*(1+.0043*np.sin(33*u)-.032*np.exp(-u*19)-.024*(u/u[-1])**14)
 a=2*pi*np.cumsum(freq)/fs
 tone=(np.sin(a)+.39*np.sin(2*a)+.17*np.sin(3*a)+.082*np.sin(5*a))*(.98+.028*np.sin(38*u))
 breath=brown(len(u),830,4800)*(.043+.22*np.exp(-u*27))
 add(ts,(tone+breath)*v,amp,pan,.92)
for ts,note,d in [(1.16,293.66,3.22),(4.48,329.63,1.52),(5.85,392,2.42),(10.36,440,.69),(11,587.33,2.12),(13.13,493.88,1.38),(14.53,440,2.39),(16.84,392,1.63),(18.4,329.63,.63),(19.02,293.66,2.26),(27.54,196,4.3),(33.6,293.66,2.6),(36.17,329.63,1.02),(37.2,392,3.28),(40.88,440,1.95),(42.88,587.33,1.05),(43.85,659.25,2.08),(46,587.33,2.7),(48.74,440,1.6),(51.5,392,3.13),(54.72,329.63,1.27),(56.04,293.66,3.72)]:
 flute(ts,note,d,-.14,.064 if ts<52 else .046)
 if d>2:flute(ts+.045,note*.499,d,.23,.033)
def drum(ts,vol,pan):
 u=unit(1.42);a=2*pi*(56*u+.96*(1-np.exp(-u*56)))
 v=(np.sin(a)+.4*np.sin(1.47*a)+.27*np.sin(2.27*a)+.18*np.sin(3.71*a))*np.exp(-u*4.3)
 v+=.57*brown(len(u),105,1044)*np.exp(-u*66)
 add(ts,v*(1-np.exp(-u*572)),vol,pan,.57)
for j in range(69):
 ts=5.67+j*2/3
 if 32.83<ts<37.2:continue
 drum(ts,[.149,.057,.084,.055][j%4],.091)
 if 16<ts<32 or 38<ts<50:
  u=unit(.26);add(ts+.335,brown(len(u),740,3870)*np.exp(-38*u),.082,un(-.61,.65),.68)
  if j%4==3:drum(ts+.444,.073,-.21)
for ts in (51.33,54.03):drum(ts,.092,0)
sound*=env([(0,0),(.9,1),(58.0,1),(59.96,0)],t)[:,None]
out=np.tanh(sound*1.46)*1.94
assert np.isfinite(out).all()
print('peak',np.max(abs(out)),'rms',np.mean(out**2,axis=0)**.5)
write('Mizhou.wav',fs,(out*32767).astype('int16'))
