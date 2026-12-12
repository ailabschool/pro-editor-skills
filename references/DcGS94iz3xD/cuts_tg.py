import cv2, numpy as np, sys, glob
fs=sorted(glob.glob('frames/*.jpg'))
prev=None
for i,f in enumerate(fs):
    im=cv2.imread(f); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32)
    hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
    # red text mask: R high, G,B low
    b,gg,r=[im[...,c].astype(int) for c in range(3)]
    red=((r>150)&(gg<60)&(b<60)).mean()
    d= np.abs(g-prev).mean() if prev is not None else 0
    print(i, round(d,1), round(g.mean(),1), round(hsv[...,1].mean(),1), round(red,3), round(r.mean()-b.mean(),1))
    prev=g
