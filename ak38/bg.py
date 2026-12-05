# Builds the 9:16 graded background (bg.mp4) from Mixkit clips in CLIPS dir.
import subprocess,sys,os
CL=sys.argv[1]; OUT=sys.argv[2]
# clip id, src start, x-crop fraction, duration, zoom from, zoom to, speed
S=[("35426",2.0,0.22,1.90,1.12,1.04,1.0),
   ("48047",3.0,0.42,1.30,1.04,1.14,1.0),
   ("4695", 2.0,0.50,1.85,1.18,1.06,1.0),
   ("609",  3.0,0.50,2.75,1.06,1.16,1.0),
   ("32809",3.6,0.50,1.75,1.00,1.10,1.0),
   ("43301",4.0,0.48,3.27,1.04,1.16,1.0),
   ("37018",0.0,0.28,2.20,1.16,1.04,1.0),
   ("48509",4.0,0.50,1.45,1.05,1.15,1.0),
   ("34041",1.0,0.50,3.86,1.22,1.04,1.0)]
grade=("eq=contrast=1.10:saturation=0.86:brightness=-0.03,"
       "curves=r='0/0.02 0.5/0.52 1/1':g='0/0.01 0.5/0.49 1/0.97':b='0/0.07 0.5/0.47 1/0.88',"
       "vignette=PI/4")
parts=[]
for k,(i,ss,xf,d,z0,z1,sp) in enumerate(S):
    src=f"{CL}/{i}.mp4"
    w,h=map(int,subprocess.check_output(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=width,height","-of","csv=p=0",src]).decode().split(","))
    cw=min(w,int(h*9/16))//2*2; ch=min(h,int(cw*16/9))//2*2
    # punch-in at the start of each shot (ease-out), then slow drift
    zexpr=f"({z1}+({z0}-{z1})*pow(1-t/{d},2)+0.06*exp(-t*9))"
    vf=(f"fps=30,crop={cw}:{ch}:(iw-{cw})*{xf}:(ih-{ch})/2,scale=1080:1920:flags=lanczos,"
        f"scale=w='trunc(1080*{zexpr}/2)*2':h=-2:eval=frame:flags=bicubic,"
        f"crop=1080:1920:(iw-1080)/2:(ih-1920)/2,unsharp=5:5:0.6,{grade},format=yuv420p")
    out=f"{OUT}/s{k}.mp4"; parts.append(out)
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(ss),"-i",src,"-t",str(d),"-vf",vf,"-an","-c:v","libx264","-crf","14","-preset","fast",out],check=True)
    print(out,flush=True)
open(f"{OUT}/list.txt","w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"{OUT}/list.txt","-c","copy",f"{OUT}/bg.mp4"],check=True)
