# Cleans and upscales a photo 4x with Real-ESRGAN (ONNX), tiled, then gentle finishing.
import sys, numpy as np, onnxruntime as ort
from PIL import Image, ImageFilter, ImageEnhance
src,dst,model=sys.argv[1:4]; box=tuple(map(int,sys.argv[4].split(','))) if len(sys.argv)>4 else None
im=Image.open(src).convert('RGB')
if box: im=im.crop(box)
x=np.asarray(im).astype(np.float32)/255.
s=ort.InferenceSession(model,providers=['CPUExecutionProvider'])
T,P=128,12; H,W,_=x.shape; out=np.zeros((H*4,W*4,3),np.float32)
for y0 in range(0,H,T):
    for x0 in range(0,W,T):
        ya,xa=max(0,y0-P),max(0,x0-P); yb,xb=min(H,y0+T+P),min(W,x0+T+P)
        tile=x[ya:yb,xa:xb].transpose(2,0,1)[None]
        r=s.run(None,{'input':tile})[0][0].transpose(1,2,0)
        oy,ox=(y0-ya)*4,(x0-xa)*4; h,w=min(T,H-y0)*4,min(T,W-x0)*4
        out[y0*4:y0*4+h,x0*4:x0*4+w]=r[oy:oy+h,ox:ox+w]
lz=np.asarray(im.resize((W*4,H*4),Image.LANCZOS)).astype(np.float32)/255.
out=0.72*out+0.28*lz  # keep some natural skin texture
o=Image.fromarray((np.clip(out,0,1)*255).round().astype(np.uint8))
o=o.filter(ImageFilter.UnsharpMask(radius=1.6,percent=40,threshold=2))
o=ImageEnhance.Contrast(o).enhance(1.04)
o.save(dst,quality=95); print(dst,o.size)
