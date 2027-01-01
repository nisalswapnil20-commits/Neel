import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
END=25.2
# (start, source, subject-center-x, src-offset, zoom0, zoom1)
T=[(0.0,"img4",0.49,0,1.0,1.1),(0.94,"23719",0.5,1.0,1.12,1.02),(1.74,"img1",0.49,0,1.15,1.02),
(2.62,"28899",0.65,2.0,1.02,1.12),(4.9,"23830",0.35,1.0,1.12,1.02),(6.46,"img2",0.45,0,1.0,1.12),
(7.74,"52091",0.5,1.0,1.02,1.12),(9.4,"12970",0.35,0.5,1.02,1.14),(10.62,"30605",0.55,1.0,1.0,1.15),
(13.78,"20109",0.5,1.0,1.02,1.14),(14.72,"26816",0.5,1.0,1.12,1.02),(16.46,"14084",0.5,1.0,1.02,1.12),
(18.14,"img3",0.57,0,1.0,1.12),(20.88,"img5",0.5,0,1.15,1.0),(23.18,"33417",0.5,1.0,1.02,1.12),
(24.0,"img6",0.49,0,1.0,1.05)]
grade=("eq=contrast=1.10:saturation=0.85:brightness=-0.03,"
 "curves=r='0/0.02 0.5/0.52 1/1':g='0/0.02 0.5/0.49 1/0.97':b='0/0.07 0.5/0.47 1/0.9',vignette=PI/4.5")
def job(k):
    st,src,c,ss,z0,z1=T[k]; en=T[k+1][0] if k+1<len(T) else END; d=round(en-st,3)
    out=f"seg/{k:02d}.mp4"
    if src.startswith("img"):
        inp=["-loop","1","-framerate","30","-i",src+".png"]; W=1254;H=1254; ss=0
    else:
        inp=["-ss",str(ss),"-i","hd/"+src+".mp4"]
        W,H=map(int,subprocess.check_output(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=width,height","-of","csv=p=0","hd/"+src+".mp4"]).decode().split(","))
    cw=int(H*9/16)//2*2; x=max(0,min(W-cw,int(c*W-cw/2)))
    vf=(f"fps=30,crop={cw}:{H}:{x}:0,scale=1080:1920:flags=lanczos,"
        f"scale=w='trunc(1080*({z0}+({z1}-{z0})*t/{d})/2)*2':h=-2:eval=frame:flags=bicubic,"
        f"crop=1080:1920:(iw-1080)/2:(ih-1920)/2,{grade},noise=alls=7:allf=t,format=yuv420p")
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*inp,"-t",str(d),"-vf",vf,"-an","-c:v","libx264","-crf","16","-preset","fast","-r","30",out],check=True)
    return out
import os; os.makedirs("seg",exist_ok=True)
idx=[int(a) for a in sys.argv[1:]] or range(len(T))
with ThreadPoolExecutor(4) as ex: list(ex.map(job,idx))
parts=[f"seg/{k:02d}.mp4" for k in range(len(T))]
open("list.txt","w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-f","concat","-safe","0","-i","list.txt","-c","copy","bg.mp4"],check=True)
print("ok")
