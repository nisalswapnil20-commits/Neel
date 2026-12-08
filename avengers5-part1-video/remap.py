import numpy as np, subprocess, sys, cv2
REF=sys.argv[1]; OUT=sys.argv[2]; PREVIEW=len(sys.argv)>3
SEG=[(0,2.8,167.5,169.6),(2.8,9.4,0,4.92),(9.4,18.3,4.92,10.8),(18.3,31.4,10.8,19.2),(31.4,37.7,19.2,22.92),
(37.7,47.0,22.92,29.5),(47.0,50.4,29.5,32.3),(50.4,53.5,32.3,34.6),(53.5,55.4,34.6,36.0),
(55.4,57.3,36.0,37.4),(57.3,59.9,37.4,39.0),(59.9,62.6,39.0,41.1),(62.6,64.3,41.1,42.4),(64.3,69.3,42.4,45.96),
(69.3,74.8,45.96,49.4),(74.8,77.7,49.4,51.96),(77.7,79.4,51.96,53.56),(79.4,83.5,53.56,56.8),(83.5,92.2,56.8,62.48),
(92.2,98.2,62.48,66.36),(98.2,106.0,66.36,72.4),(106.0,112.8,72.4,76.64),(112.8,117.5,76.64,81.48),(117.5,121.8,81.48,84.9),
(121.8,128.0,84.9,89.8),(128.0,130.1,89.8,92.2),(130.1,133.2,169.6,172.4)]
MAXSP=1.5; MINSP=0.6; W,H=720,1280; FPS=30; total=133.2
PUNCH=[(0.0,1.12),(2.8,1.08),(50.4,1.08),(62.6,1.08),(77.7,1.08),(106.0,1.1),(117.5,1.1),(128.0,1.08)]
def load(r0,dur):
    raw=subprocess.run(['ffmpeg','-v','error','-ss',f'{r0:.3f}','-i',REF,'-t',f'{dur+0.2:.3f}','-vf',f'fps={FPS}','-pix_fmt','bgr24','-f','rawvideo','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
Y0,Y1=612,800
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
want=None if not PREVIEW else {int(t*FPS) for t in (1,2.5,36,37)}
cur=None
for i in range(nout):
    if want is not None and i not in want: continue
    t=(i+0.5)/FPS
    seg=next(x for x in SEG if t<x[1] or x is SEG[-1]); a0,a1,r0,r1=seg
    sp=max(MINSP,min((r1-r0)/(a1-a0),MAXSP))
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
