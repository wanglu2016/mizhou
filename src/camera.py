shots=[(0,'壹 · 风先到',47),(6,'贰 · 牵黄',36),(11,'叁 · 擎苍',43),(16,'肆 · 平冈',55),(21,'伍 · 倾城',32),(27,'陆 · 入围',38),(33,'柒 · 醉意',54),(38,'捌 · 旧游',42),(44,'玖 · 云中',47),(51,'拾 · 西北',38)]
def camera(t):
 i=max(j for j,s in enumerate(shots) if t>=s[0]);ts,title,mm=shots[i];u=(t-ts)/((shots[i+1][0] if i<9 else 60)-ts)
 x=lead(t);y=lane(x);z=rz(x)
 def at(dx,dy,dz):return (x+dx,lane(x+dx)+dy,rz(x+dx)+dz)
 if i==0:p=(-32-4*u,-38+u,3.86+u*2.6);q=(-56+5*u,-11,3.45)
 if i==1:p=at(7.9+u*1.6,-3.14,1.08+.31*u);q=at(1.6,.97,1.15)
 if i==2:p=at(11+2*u,-6,4.5-u*.6);q=at(3.1,-.82,2.81+.46*sin(.78*t))
 if i==3:p=at(-9-u*13,-29-30*u,6+16*u);q=at(-14,0,1.4)
 if i==4:p=(4.25+u,8.11+.5*u,5.09+.33*u);q=(.1+5*u,.5+1.7*u,4.77)
 if i==5:p=at(-15.9,-.83,2.52+.032*sin(t*6*pi));q=at(-7,1,1.81)
 if i==6:p=(2.55+u*.53,6.97,4.51+.22*u);q=(3.75,5.84,4.26)
 if i==7:p=at(-6+6*u,-8.1,1.43+.93*u);q=at(-3,0,1.23)
 if i==8:p=at(-57,-35+5*u,18+21*u);q=at(-37,1,2)
 if i==9:p=at(-11+4*u,-11,5+20*u);q=at(-41-5*u,1+31*u,1+24*u)
 return [*p,*q,mm]
arr([camera(f/24) for f in range(1440)]).tofile('lens')
Path('shots.json').write_text(json.dumps(shots,ensure_ascii=False))
