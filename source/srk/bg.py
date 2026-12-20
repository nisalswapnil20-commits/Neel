import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
END=65.1
# (start, source, subject-center-x, src-offset, zoom0, zoom1)
T=[(0.0,"img4",0.49,0,1.0,1.1),(1.6,"img1",0.49,0,1.12,1.02),(3.12,"4500",0.42,2.0,1.05,1.15),(4.58,"14956",0.35,1.0,1.12,1.02),
(6.44,"4519",0.6,2.0,1.02,1.12),(7.76,"28321",0.35,3.0,1.12,1.02),(8.48,"22961",0.42,5.0,1.02,1.12),
(9.74,"25585",0.55,2.0,1.12,1.02),(10.44,"40593",0.5,2.0,1.02,1.12),(11.46,"36046",0.45,2.0,1.12,1.02),
(12.9,"26229",0.3,3.0,1.02,1.12),(14.66,"34268",0.65,1.0,1.08,1.18),(16.3,"23938",0.35,4.0,1.15,1.03),
(17.86,"img1",0.49,0,1.00,1.10),(20.32,"img2",0.45,0,1.10,1.00),(22.46,"img3",0.57,0,1.00,1.12),
(25.32,"35889",0.6,1.0,1.02,1.14),(27.96,"img4",0.49,0,1.12,1.00),(29.96,"40676",0.4,1.0,1.02,1.12),
(31.6,"25478",0.6,2.0,1.15,1.03),(32.9,"28421",0.45,3.0,1.02,1.12),(33.9,"33312",0.5,1.0,1.12,1.02),
(35.88,"43397",0.5,2.0,1.02,1.1),(36.66,"25589",0.5,3.0,1.12,1.04),(37.3,"42253",0.45,3.0,1.04,1.12),
(37.94,"4511",0.6,1.0,1.12,1.04),(38.84,"2860",0.5,1.0,1.0,1.15),(41.22,"img5",0.5,0,1.0,1.12),
(44.58,"img2",0.45,0,1.25,1.15),(46.0,"35346",0.8,2.0,1.02,1.12),(47.4,"23736",0.4,2.0,1.12,1.02),
(48.82,"28418",0.6,3.0,1.0,1.1),(49.9,"1086",0.6,2.0,1.02,1.15),(51.6,"img3",0.57,0,1.2,1.05),
(54.92,"12970",0.35,0.5,1.02,1.14),(58.6,"img5",0.5,0,1.15,1.0),(60.58,"38948",0.38,2.0,1.02,1.12),
(62.0,"25478",0.6,5.0,1.0,1.1),(63.0,"img6",0.49,0,1.0,1.1)]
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
