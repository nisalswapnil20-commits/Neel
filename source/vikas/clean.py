import cv2,numpy as np
U="/root/.claude/uploads/2b289cfd-4274-55c5-882b-e18943bfc23b/"
def ld(n): return cv2.imread(U+n)
out={}
# p1 lit fest
out['p1']=ld('bd57fa36-image.jpg')
# p2 podcast white shirt: drop black bars, inpaint logo top-right
im=ld('aed0e37a-image.jpg')[78:528]
m=np.zeros(im.shape[:2],np.uint8); m[0:100,262:335]=255
out['p2']=cv2.inpaint(im,m,7,cv2.INPAINT_TELEA)
# p3 chin-rest: inside frame, under title, above banner
im=ld('34b6f98b-image.jpg'); m=np.zeros(im.shape[:2],np.uint8); m[284:306,160:222]=255; im=cv2.inpaint(im,m,5,cv2.INPAINT_TELEA); out['p3']=im[100:432,22:313]
# p4 split: bottom (Vikas) only
im=ld('d5e91e3c-image.jpg'); out['p4']=im[335:597]
# p6 smiling
out['p6']=ld('801f112e-image.jpg')
# p7 KYONKI: mask red box + text
im=ld('94b885d4-image.jpg'); hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
m=np.zeros(im.shape[:2],np.uint8)
roi=(slice(470,525),slice(80,260))
r=hsv[roi]; red=(((r[...,0]<10)|(r[...,0]>170))&(r[...,1]>120)&(r[...,2]>90)).astype(np.uint8)*255
ys,xs=np.where(red>0); print('kyonki box',xs.min()+80,xs.max()+80,ys.min()+470,ys.max()+470)
m[451:502,98:236]=255
out['p7']=cv2.inpaint(im,m,9,cv2.INPAINT_TELEA)
for k,v in out.items(): cv2.imwrite(f'ph/{k}.png',v); print(k,v.shape)
