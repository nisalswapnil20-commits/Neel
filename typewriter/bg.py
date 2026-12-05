# Builds the graded 9:16 background (bg.mp4) from a scene list (configs/<name>.json).
# Scene: {"src": "<mixkit id>" | "photo:<file>", "ss": start, "xf": x-crop 0..1, "yf": y-crop 0..1,
#         "d": duration, "z0": zoom from, "z1": zoom to}
import subprocess, sys, os, json
cfg, CL, PH, OUT = sys.argv[1:5]
S = json.load(open(cfg))["scenes"]
grade = ("eq=contrast=1.10:saturation=0.86:brightness=-0.03,"
         "curves=r='0/0.02 0.5/0.52 1/1':g='0/0.01 0.5/0.49 1/0.97':b='0/0.07 0.5/0.47 1/0.88',"
         "vignette=PI/4")
os.makedirs(OUT, exist_ok=True); parts = []
for k, s in enumerate(S):
    photo = s["src"].startswith("photo:")
    src = f"{PH}/{s['src'][6:]}" if photo else f"{CL}/{s['src']}.mp4"
    w, h = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                                             "stream=width,height", "-of", "csv=p=0", src]).decode().split(",")[:2])
    cw = min(w, int(h * 9 / 16)) // 2 * 2; ch = min(h, int(cw * 16 / 9)) // 2 * 2
    d, z0, z1, xf, yf = s["d"], s.get("z0", 1.05), s.get("z1", 1.15), s.get("xf", 0.5), s.get("yf", 0.5)
    zexpr = f"({z1}+({z0}-{z1})*pow(1-t/{d},2)+0.06*exp(-t*9))"
    pre = "" if not photo else "loop=-1:1:0,setpts=N/30/TB,"
    vf = (f"{pre}fps=30,crop={cw}:{ch}:(iw-{cw})*{xf}:(ih-{ch})*{yf},scale=1080:1920:flags=lanczos,"
          f"scale=w='trunc(1080*{zexpr}/2)*2':h=-2:eval=frame:flags=bicubic,"
          f"crop=1080:1920:(iw-1080)/2:(ih-1920)/2,unsharp=5:5:{0.3 if photo else 0.6},{grade},format=yuv420p")
    out = f"{OUT}/s{k}.mp4"; parts.append(out)
    inp = ["-i", src] if photo else ["-ss", str(s.get("ss", 0)), "-i", src]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-t", str(d), "-vf", vf, "-an", "-c:v", "libx264",
                    "-crf", "14", "-preset", "fast", out], check=True)
    print(out, flush=True)
open(f"{OUT}/list.txt", "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt", "-c", "copy",
                f"{OUT}/bg.mp4"], check=True)
