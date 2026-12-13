def camera(t):
 x=lead(t);y=lane(x);z=rz(x);a=int(t*24)%4
 dx,dy,dz=[(1,-7.3,1.3),(6,-1,1.5),(-5,-3,1.2),(.1,-6,1.45)][a]
 return [x+dx,y+dy,z+dz,x+.1,y,z+1.18,51 if a!=3 else 48]
arr([camera(f/24) for f in range(1440)]).tofile('lens')
