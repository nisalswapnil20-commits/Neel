import numpy as np, subprocess, sys, json
REF=sys.argv[1]; OUT=sys.argv[2]
SEG=[(0,4.4,0,3.2),(4.4,9.0,3.2,8.6),(9.0,10.3,8.6,9.4),(10.3,12.1,9.4,12.9),(12.1,14.5,12.9,16.3),(14.5,15.8,16.3,18.0),
(15.8,18.7,20.9,25.0),(18.7,20.5,25.0,27.6),(20.5,22.3,27.6,29.0),(22.3,24.1,29.0,31.4),(24.1,26.9,31.4,34.1),(26.9,28.7,34.1,36.2),
(28.7,29.7,36.2,37.7),(29.7,32.5,37.7,41.0),(32.5,33.9,41.0,43.6),(33.9,35.4,45.0,47.7),(35.4,37.3,47.7,50.5),(37.3,39.7,50.5,52.2),
(39.7,41.4,52.2,53.2),(41.4,43.1,53.2,56.4),(43.1,46.0,56.4,59.5),(46.0,49.9,59.5,62.6),(49.9,52.4,62.6,65.4),(52.4,59.0,21.9,25.0)]
MAXSP=1.5
PUNCH=[(37.3,1.18),(10.3,1.08),(22.3,1.08),(41.4,1.1),(46.0,1.12)]  # (time, zoom) quick punch-in
W,H=960,596; FPS=30
raw=subprocess.run(['ffmpeg','-v','error','-i',REF,'-vf',f'fps={FPS},crop={W}:{H}:0:0','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3); n=len(fr)
total=59.0; nout=int(total*FPS)
cuts=[]; prev=None
for a0,a1,r0,r1 in SEG:
    if prev is not None and abs(prev-r0)>0.3: cuts.append(a0)
    prev=r1
json.dump(cuts,open(OUT+'.cuts.json','w'))
from PIL import Image
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','fast','-crf','10','-pix_fmt','yuv444p',OUT],stdin=subprocess.PIPE)
for i in range(nout):
    t=(i+0.5)/FPS
    s=next(x for x in SEG if t<x[1] or x is SEG[-1]); a0,a1,r0,r1=s
    sp=min((r1-r0)/(a1-a0),MAXSP)
    rt=r0+(min(t,a1)-a0)*sp
    k=min(n-1,max(0,int(round(rt*FPS-0.5)))); img=fr[k]
    z=1.0
    for pt,pz in PUNCH:
        d=t-pt
        if 0<=d<1.2: z=max(z,1+(pz-1)*(min(1,d/0.12))*(1-max(0,(d-0.4)/0.8)))
    z*=1+0.03*((t-a0)/(a1-a0))  # gentle push-in within each shot
    if z>1.001:
        cw,ch=int(W/z),int(H/z); x0=(W-cw)//2; y0=(H-ch)//2
        img=np.asarray(Image.fromarray(img[y0:y0+ch,x0:x0+cw]).resize((W,H),Image.BILINEAR))
    p.stdin.write(np.ascontiguousarray(img).tobytes())
p.stdin.close(); p.wait(); print('cuts',cuts)
