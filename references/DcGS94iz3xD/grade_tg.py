import cv2, numpy as np
cap=cv2.VideoCapture('ref.mp4'); i=0
rows=[]
while True:
    ok,im=cap.read()
    if not ok: break
    b,g,r=[im[...,c].astype(int) for c in range(3)]
    m=~((r>170)&(g<70)&(b<70))
    px=im[m].astype(np.float32)
    lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB)[m].astype(np.float32)
    hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)[m].astype(np.float32)
    Y=0.114*px[:,0]+0.587*px[:,1]+0.299*px[:,2]
    p5,p50,p95=np.percentile(Y,[5,50,95])
    # vignette: center vs corners luma
    gy=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(np.float32); H,W=gy.shape
    c=gy[H//3:2*H//3,W//3:2*W//3].mean(); k=np.mean([gy[:H//6,:W//6].mean(),gy[:H//6,-W//6:].mean(),gy[-H//6:,:W//6].mean(),gy[-H//6:,-W//6:].mean()])
    print(i,'Y5=%d Y50=%d Y95=%d sat=%d a=%.0f b=%.0f RB=%d vig=%.2f'%(p5,p50,p95,hsv[:,1].mean(),lab[:,1].mean()-128,lab[:,2].mean()-128,px[:,2].mean()-px[:,0].mean(),k/(c+1)))
    i+=1
