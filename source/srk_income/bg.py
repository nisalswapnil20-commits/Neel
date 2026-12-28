import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
END=41.2
# (start, source, subject-center-x, src-offset, zoom0, zoom1)
T=[(0.0,"img4",0.49,0,1.0,1.1),(1.9,"14084",0.5,1.0,1.12,1.02),(3.0,"1440",0.5,1.0,1.02,1.12),
(5.1,"231",0.55,1.0,1.12,1.02),(8.0,"18304",0.75,1.0,1.02,1.14),(10.12,"img1",0.49,0,1.0,1.12),
(13.6,"14084",0.5,4.0,1.12,1.02),(15.5,"52099",0.5,1.0,1.02,1.12),(17.8,"12970",0.35,0.5,1.02,1.14),
(19.56,"img3",0.57,0,1.0,1.12),(21.6,"23072",0.4,1.0,1.12,1.02),(23.98,"img2",0.45,0,1.0,1.12),
(27.6,"23830",0.35,1.0,1.12,1.02),(30.86,"img5",0.5,0,1.0,1.12),(32.6,"18304",0.75,4.0,1.12,1.02),
(34.8,"12970",0.35,3.0,1.02,1.12),(36.34,"23719",0.5,1.0,1.12,1.02),(38.3,"img6",0.49,0,1.0,1.06)]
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
