import subprocess,json
C="../clips/"
V={4.4: ('46513', 1, 0.5), 11.7: ('30251', 1, 0.75), 14.5: ('4132', 1, 0.5), 19.2: ('45977', 1, 0.5), 28.1: ('17426', 1, 0.5), 31.4: ('4661', 1, 0.5), 36.7: ('45730', 1, 0.5), 39.2: ('21791', 1, 0.5), 46.2: ('608', 1, 0.5), 50.4: ('47442', 1, 0.5), 56.7: ('18312', 1, 0.5), 67.4: ('25586', 1, 0.5), 70.6: ('50109', 1, 0.5), 76.1: ('6734', 1, 0.5), 85.9: ('30251', 5, 0.75), 90.9: ('6890', 1, 0.5), 101.2: ('26532', 1, 0.5), 106.4: ('41397', 1, 0.5), 117.3: ('22961', 1, 0.5), 121.7: ('47442', 6, 0.5), 131.0: ('17221', 1, 0.5), 142.4: ('46513', 6, 0.5), 154.1: ('17426', 8, 0.5), 158.5: ('42237', 1, 0.5), 162.4: ('4643', 1, 0.5), 169.2: ('4132', 8, 0.5)}
sc=json.load(open('meta.json'))['sc']
grade="eq=contrast=1.08:saturation=0.85:brightness=-0.03,curves=r='0/0 0.5/0.50 1/0.98':b='0/0.04 0.5/0.48 1/0.92',vignette=PI/4.5"
parts=[]
for k,s in enumerate(sc):
    a,b=s[0],s[1]; d=round(b-a,3); out=f"bg{k:02d}.mp4"; parts.append(out)
    if s[2]=='v':
        src,ss,xf=V[a]; f=C+src+".mp4"
        h=int(subprocess.check_output(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=height","-of","csv=p=0",f]))
        cw=int(h*9/16)//2*2
        vf=(f"fps=30,crop={cw}:{h}:(iw-{cw})*{xf}:0,scale=1080:1920:flags=lanczos,"
            f"scale=w='trunc(1080*(1.0+0.08*t/{d})/2)*2':h=-2:eval=frame,crop=1080:1920,{grade},format=yuv420p")
        if src=="46702": vf=vf.replace("brightness=-0.03","brightness=0.10:gamma=1.5")
        cmd=["ffmpeg","-v","error","-y","-ss",str(ss),"-i",f,"-t",str(d),"-vf",vf]
    else:
        f=s[3]+"_hi.jpg"
        vf=("scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40,"
            "eq=brightness=-0.18:saturation=0.8,vignette=PI/3.5,fps=30,format=yuv420p")
        cmd=["ffmpeg","-v","error","-y","-loop","1","-i",f,"-t",str(d),"-vf",vf]
    subprocess.run(cmd+["-an","-c:v","libx264","-crf","16","-preset","fast",out],check=True)
open("list.txt","w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","list.txt","-c","copy","bg.mp4"],check=True)
