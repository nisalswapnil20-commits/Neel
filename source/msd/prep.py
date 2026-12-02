import cv2,numpy as np,sys
U='/root/.claude/uploads/1bcdaac2-3fbb-560a-8fd3-69962b41f5de/'
def clean(src,out,crop=None,marks=(),scale=2.0):
    im=cv2.imread(src)
    if marks:
        m=np.zeros(im.shape[:2],np.uint8)
        for x,y,w,h in marks: m[y:y+h,x:x+w]=255
        im=cv2.inpaint(im,m,5,cv2.INPAINT_TELEA)
    if crop: x,y,w,h=crop; im=im[y:y+h,x:x+w]
    if scale!=1:
        im=cv2.resize(im,None,fx=scale,fy=scale,interpolation=cv2.INTER_LANCZOS4)
        im=cv2.bilateralFilter(im,5,25,5)
        bl=cv2.GaussianBlur(im,(0,0),2.0); im=cv2.addWeighted(im,1.45,bl,-0.45,0)
    cv2.imwrite(out,im,[cv2.IMWRITE_JPEG_QUALITY,96]); print(out,im.shape)
# U1: remove caption bar (crop), logo top-left, fan-page watermarks (inpaint)
clean(U+'33445fe0-image.jpg','img/u1.jpg',crop=(40,0,461,530),marks=[(318,430,175,16),(290,316,72,22),(0,0,60,58)],scale=2.4)
clean(U+'5682bb1e-image.jpg','img/u2.jpg',marks=[(330,676,84,22)],scale=2.4)
clean(U+'7da826fd-image.jpg','img/u3.jpg',scale=2.6)
clean(U+'3c37b016-image.jpg','img/u4.jpg',scale=2.4)
clean(U+'3d18d420-image.jpg','img/u5.jpg',scale=2.4)
clean(U+'4840e980-image.jpg','img/u6.jpg',scale=1.4)
clean('wm/MS_Dhoni_2016.jpg','img/w1.jpg',scale=1)
clean('wm/Mahendra_Singh_Dhoni_batting.JPG','img/w2.jpg',scale=1.8)
clean('wm/Mahendra_Singh_Dhoni_receiving_Padma_Bhushan.jpg','img/w3.jpg',scale=2.0)
