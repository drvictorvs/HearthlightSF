import cv2,numpy as np,sys
L=[]
for k in sys.argv[2:]:
    a=cv2.imread(k,-1).astype(np.float32);al=a[...,3:]/255 if a.shape[2]==4 else 1;L.append(cv2.resize((a[...,:3]*al+np.array((60,70,74))*(1-al)).astype(np.uint8),(int(sys.argv[1]),int(sys.argv[1])*9//16),interpolation=cv2.INTER_AREA))
cv2.imwrite('/work/bench/t.png',np.vstack(L))
