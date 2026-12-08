import numpy as np, subprocess, sys, cv2
REF=sys.argv[1]; OUT=sys.argv[2]; PREVIEW=len(sys.argv)>3
SEG=[(0,2.9,167.5,169.6),(2.9,5.0,169.6,171.0),(5.0,7.4,89.8,92.2),(7.4,9.0,92.2,93.84),(9.0,12.4,93.84,95.76),
(12.4,18.0,95.76,99.4),(18.0,21.2,99.4,101.16),(21.2,27.7,101.16,105.9),(27.7,32.7,105.9,108.4),(32.7,34.9,108.4,110.04),
(34.9,40.9,110.04,113.68),(40.9,47.6,113.68,118.0),(47.6,50.5,118.0,120.08),(50.5,55.5,120.08,122.6),(55.5,61.3,122.6,125.92),
(61.3,69.6,125.92,133.16),(69.6,76.0,133.16,136.4),(76.0,86.2,136.4,144.8),(86.2,90.2,144.8,148.0),(90.2,93.3,147.4,149.44),
(93.3,98.4,149.44,151.84),(98.4,101.2,151.84,153.0),(101.2,103.8,105.9,107.4),(103.8,106.1,156.08,157.32),(106.1,109.9,157.32,159.24),
(109.9,115.3,159.24,165.8),(115.3,117.2,165.8,167.5),(117.2,121.1,167.5,169.6),(121.1,126.0,169.6,172.4)]
MAXSP=1.5; MINSP=0.5; W,H=720,1280; FPS=30; total=126.0
PUNCH=[(0.0,1.12),(7.4,1.08),(21.2,1.08),(27.7,1.08),(34.9,1.08),(50.5,1.08),(61.3,1.08),(69.6,1.08),(76.0,1.1),(86.2,1.08),(98.4,1.1),(117.2,1.1)]#(0.0,1.12),(2.8,1.08),(50.4,1.08),(62.6,1.08),(77.7,1.08),(106.0,1.1),(117.5,1.1),(128.0,1.08)]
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
want=None if not PREVIEW else {int(t*FPS) for t in (10,11.5)}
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
    if seg[2]==93.84:
        img=img.copy(); R=img[590:690,170:530].copy()
        mk=np.zeros(R.shape[:2],np.uint8); mk[26:70,25:335]=255
        inp=cv2.GaussianBlur(cv2.inpaint(R,mk,9,cv2.INPAINT_TELEA),(0,0),3)
        al=cv2.GaussianBlur(mk.astype(np.float32)/255,(0,0),4)[...,None]
        img[590:690,170:530]=(inp*al+R*(1-al)).astype(np.uint8)
    z=1+0.035*((t-a0)/(a1-a0))
    for pt,pz in PUNCH:
        d=t-pt
        if 0<=d<1.2: z=max(z,1+(pz-1)*min(1,d/0.12)*(1-max(0,(d-0.4)/0.8)))
    if z>1.001:
        cw,ch=int(W/z),int(H/z); x0=(W-cw)//2; y0=(H-ch)//2
        img=cv2.resize(img[y0:y0+ch,x0:x0+cw],(W,H),interpolation=cv2.INTER_LANCZOS4)
    p.stdin.write(np.ascontiguousarray(img).tobytes())
p.stdin.close(); p.wait()
