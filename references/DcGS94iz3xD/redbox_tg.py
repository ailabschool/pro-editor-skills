import cv2, numpy as np, subprocess
cap=cv2.VideoCapture('ref.mp4'); i=0
allpix=[]
while True:
    ok,im=cap.read()
    if not ok: break
    H,W=im.shape[:2]
    b,g,r=[im[...,c].astype(int) for c in range(3)]
    m=((r>170)&(g<70)&(b<70)).astype(np.uint8)
    if m.mean()>0.08 and 75<=i<=200:
        m2=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
        ys,xs=np.nonzero(m2)
        # robust bbox via column/row profiles
        col=m2.sum(0); row=m2.sum(1)
        cx=np.nonzero(col>H*0.03)[0]; ry=np.nonzero(row>W*0.01)[0]
        sel=im[m2>0]; allpix.append(np.median(sel,0))
        print(i, 'x0=%.3f x1=%.3f y0=%.3f y1=%.3f cov=%.3f'%(cx[0]/W,cx[-1]/W,ry[0]/H,ry[-1]/H,m.mean()), 'BGRmed',np.median(sel,0))
    i+=1
a=np.array(allpix); print('overall BGR median', np.median(a,0))
