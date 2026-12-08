import numpy as np, subprocess, sys, cv2
REF=sys.argv[1]; OUT=sys.argv[2]; PREVIEW=len(sys.argv)>3
SEG=[(0,0.9,0,1.9),(0.9,4.7,1.9,4.9),(4.7,6.2,59.9,61.9),(6.2,8.7,4.9,7.3),(8.7,11.5,7.3,10.6),(11.5,12.9,12.4,15.6),
(12.9,15.5,28.1,31.7),(15.5,18.1,31.7,35.9),(18.1,20.1,48.9,52.3),(20.1,23.7,61.9,66.5),(23.7,25.1,79.4,82.3),
(25.1,28.2,88.6,95.4),(28.2,30.6,96.9,101.8),(30.6,33.7,101.8,108.9),(33.7,36.5,112.6,116.7),(36.5,38.1,129.1,133.4),
(38.1,39.7,134.6,138.6),(39.7,46.2,138.6,147.5)]
MAXSP=1.5; W,H=720,1280; FPS=30; total=46.2
PUNCH=[(0.9,1.12),(4.7,1.1),(20.1,1.08),(25.1,1.12),(28.2,1.1),(36.5,1.08)]
def load(r0,dur):
    raw=subprocess.run(['ffmpeg','-v','error','-ss',f'{r0:.3f}','-i',REF,'-t',f'{dur+0.2:.3f}','-vf',f'fps={FPS}','-pix_fmt','bgr24','-f','rawvideo','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
Y0,Y1=630,785
kern=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))
kern5=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))
cache={}
def clean(fr,k):
    if k in cache: return cache[k]
    img=fr[k].copy(); band=img[Y0:Y1]
    hsv=cv2.cvtColor(band,cv2.COLOR_BGR2HSV)
    m=((hsv[...,2]>140)&(hsv[...,1]<95)).astype(np.uint8)*255
    nl,lab,st,_=cv2.connectedComponentsWithStats(m,8)
    keep=np.zeros_like(m)
    for i in range(1,nl):
        x,y,w,h,ar=st[i]
        if h<=56 and w<=80 and ar<=2600: keep[lab==i]=255
    # only rows that look like a subtitle line (many small blobs side by side)
    rows=keep.sum(1)/255
    if rows.max()<25: cache.clear(); cache[k]=img; return img
    keep=cv2.dilate(keep,kern5,iterations=2)
    inp=cv2.inpaint(band,keep,5,cv2.INPAINT_TELEA)
    soft=cv2.GaussianBlur(inp,(0,0),2.2)
    alpha=cv2.GaussianBlur((keep>0).astype(np.float32),(0,0),1.5)[...,None]
    band[:]=(inp*(1-alpha)+soft*alpha).astype(np.uint8)
    cache.clear(); cache[k]=img; return img
nout=int(total*FPS)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','fast','-crf','6','-pix_fmt','yuv444p',OUT],stdin=subprocess.PIPE)
want=None if not PREVIEW else {int(t*FPS) for t in (2,10,14,22,27,32,37)}
cur=None
for i in range(nout):
    if want is not None and i not in want: continue
    t=(i+0.5)/FPS
    seg=next(x for x in SEG if t<x[1] or x is SEG[-1]); a0,a1,r0,r1=seg
    sp=min((r1-r0)/(a1-a0),MAXSP)
    if cur is not seg:
        span=(max(a1,total) if seg is SEG[-1] else a1)-a0
        fr=load(r0,span*sp); cur=seg; cache.clear()
    n=len(fr)
    rt=(min(t,a1 if seg is not SEG[-1] else total)-a0)*sp
    k=min(n-1,max(0,int(round(rt*FPS-0.5))))
    img=clean(fr,('%s'%id(seg),k)[1] if False else k)
    z=1+0.035*((t-a0)/(a1-a0))
    for pt,pz in PUNCH:
        d=t-pt
        if 0<=d<1.2: z=max(z,1+(pz-1)*min(1,d/0.12)*(1-max(0,(d-0.4)/0.8)))
    if z>1.001:
        cw,ch=int(W/z),int(H/z); x0=(W-cw)//2; y0=(H-ch)//2
        img=cv2.resize(img[y0:y0+ch,x0:x0+cw],(W,H),interpolation=cv2.INTER_LANCZOS4)
    p.stdin.write(np.ascontiguousarray(img).tobytes())
p.stdin.close(); p.wait()
