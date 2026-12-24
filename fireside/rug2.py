# the rug's colours, shifted so that they read as crimson and navy under firelight: rug.png -> rug2.png
import cv2,numpy as np
a=cv2.imread('rug.png').astype('f4')/255;h=cv2.cvtColor(a,cv2.COLOR_BGR2HSV);H,S,V=h[...,0],h[...,1],h[...,2]
red=(((H<25)|(H>335))&(S>.45)).astype('f4');blue=(((H>170)&(H<280))|(V<.13)).astype('f4')*(1-red);red,blue=[cv2.GaussianBlur(x,(0,0),1.6) for x in(red,blue)];oth=np.clip(1-red-blue,0,1)
l=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);k=red[...,None]*np.array([.62,.36,.95])+blue[...,None]*np.array([1.7,.16,.06])+oth[...,None]*np.array([1.0,.62,.50])
l=np.clip(l*k,0,1);o=np.where(l<=.0031308,l*12.92,1.055*l**(1/2.4)-.055);cv2.imwrite('rug2.png',(o*255+.5).astype('u1'))
