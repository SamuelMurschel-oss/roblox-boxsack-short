# contact.py dir t0 t1 step out
import sys,cv2,numpy as np,os
d,a,b,s,o=sys.argv[1],*map(float,sys.argv[2:5]),sys.argv[5]; c=[]; t=a
while t<b:
    i=int(round(t*24)); i=next((j for j in(i,i+1,i-1) if os.path.exists(f'{d}/{j:05d}.png')),None)
    if i is not None: im=cv2.resize(cv2.imread(f'{d}/{i:05d}.png'),(162,288)); cv2.putText(im,f'{i/24:.2f}',(3,14),0,.45,(0,255,0),1); c.append(im)
    t+=s
W=12
while len(c)%W: c.append(np.zeros_like(c[0]))
cv2.imwrite(o,np.vstack([np.hstack(c[i:i+W]) for i in range(0,len(c),W)]),[1,85])
