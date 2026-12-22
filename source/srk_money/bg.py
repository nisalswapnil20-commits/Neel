import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
END=64.65
# (start, source, subject-center-x, src-offset, zoom0, zoom1)
T=[(0.0,"img4",0.49,0,1.0,1.1),(2.6,"img1",0.49,0,1.12,1.02),
(4.6,"18304",0.75,1.0,1.02,1.14),(7.0,"33417",0.5,1.0,1.12,1.02),(9.9,"18797",0.5,1.0,1.0,1.12),
(12.28,"46268",0.5,1.0,1.12,1.02),(14.66,"img2",0.45,0,1.0,1.12),(18.0,"18296",0.4,1.0,1.02,1.14),
(20.9,"30005",0.5,1.0,1.12,1.02),(22.0,"1440",0.5,1.0,1.02,1.12),(23.5,"22705",0.25,1.0,1.12,1.02),
(26.0,"23249",0.45,1.0,1.02,1.12),(27.84,"18299",0.5,1.0,1.12,1.02),(31.0,"24063",0.4,2.0,1.02,1.14),
(34.96,"16139",0.4,1.0,1.12,1.02),(36.0,"22855",0.4,1.0,1.02,1.12),(36.8,"42837",0.45,2.0,1.12,1.02),
(37.7,"43444",0.6,1.0,1.02,1.12),(38.6,"36820",0.55,1.0,1.12,1.02),(39.5,"231",0.55,1.0,1.02,1.12),
(40.58,"img3",0.57,0,1.0,1.12),(44.0,"21447",0.63,4.0,1.12,1.02),(46.0,"33784",0.45,1.0,1.02,1.12),
(48.6,"10468",0.5,1.0,1.12,1.02),(49.84,"2875",0.5,1.0,1.02,1.14),(52.16,"37008",0.5,1.0,1.12,1.02),
(54.6,"23072",0.4,1.0,1.02,1.12),(55.86,"24344",0.45,2.0,1.12,1.02),(59.6,"img5",0.5,0,1.0,1.12),
(63.15,"img6",0.49,0,1.0,1.08)]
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
