import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=32.76; N=int(DUR*FPS)+1
U="/root/.claude/uploads/cb453c9f-ae83-5c8c-b882-f17b1329f722/"
F="/root/.fonts/"
ORANGE=(255,106,31); CREAM=(245,240,228)
fHi=ImageFont.truetype(F+"TiroDevanagariHindi-Regular.ttf",86)
fHiS=ImageFont.truetype(F+"Hind-SemiBold.ttf",38)
fAnton=ImageFont.truetype(F+"Anton-Regular.ttf",170)
fAntonM=ImageFont.truetype(F+"Anton-Regular.ttf",58)
fAntonS=ImageFont.truetype(F+"Anton-Regular.ttf",44)
fMono=ImageFont.truetype(F+"CourierPrime-Bold.ttf",30)
fCred=ImageFont.truetype(F+"CourierPrime-Bold.ttf",22)

def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
def back(x):
    x=min(max(x,0),1); c=1.9; return 1+(c+1)*(x-1)**3+c*(x-1)**2

# ---- segments: (start,end,[(word,s,e)], stat)
S=[
 (0.0,5.24,[('Topper', 3.08, 3.72), ('of', 3.72, 3.82), ('your', 3.82, 3.96), ('class', 3.96, 4.3), ("isn't", 4.3, 4.72), ('your', 4.72, 4.82), ('competition.', 4.82, 5.2)],('TOPPER?', 'NOT YOUR RIVAL', 3.08)),
 (5.24,8.18,[('Your', 5.24, 5.84), ('neighbor', 5.84, 6.16), ('who', 6.16, 6.36), ('bought', 6.36, 6.54), ('a', 6.54, 6.66), ('new', 6.66, 6.78), ('car', 6.78, 7.1), ("isn't", 7.1, 7.62), ('your', 7.62, 7.74), ('competition.', 7.74, 8.1)],('NEW CAR?', 'NOT YOUR RIVAL', 6.78)),
 (8.18,11.8,[('Sharma', 8.18, 8.9), ('जी', 8.9, 9.04), ('का', 9.04, 9.22), ('बेटा', 9.22, 9.48), ('who', 9.48, 9.66), ('got', 9.66, 9.82), ('into', 9.82, 10.06), ('IIT', 10.06, 10.52), ("isn't", 10.52, 11.24), ('your', 11.24, 11.38), ('competition.', 11.38, 11.75)],('IIT?', 'SHARMA JI KA BETA', 10.06)),
 (11.8,13.52,[('Your', 11.8, 12.16), ('friend', 12.16, 12.52), ('जिसकी', 12.52, 12.78), ('startup', 12.78, 13.08), ('को', 13.08, 13.26), ('funding', 13.26, 13.52)],('FUNDING?', 'FOR HIS STARTUP', 13.26)),
 (13.52,15.08,[('मिल', 13.52, 13.82), ('गई', 13.82, 14.04), ("isn't", 14.04, 14.58), ('your', 14.58, 14.7), ('competition.', 14.7, 15.05)],('STILL NOT', 'YOUR RIVAL', 14.04)),
 (15.08,18.14,[('Your', 15.08, 15.64), ('cousin', 15.64, 15.98), ('who', 15.98, 16.14), ('bought', 16.14, 16.34), ('a', 16.34, 16.46), ('new', 16.46, 16.58), ('house', 16.58, 16.96), ("isn't", 16.96, 17.66), ('your', 17.66, 17.78), ('competition.', 17.78, 18.1)],('NEW HOUSE?', 'NOT YOUR RIVAL', 16.58)),
 (18.14,20.74,[('Your', 18.14, 18.72), ('competition', 18.72, 19.22), ("isn't", 19.22, 19.96), ('other', 19.96, 20.28), ('people.', 20.28, 20.7)],('NOT', 'OTHER PEOPLE', 19.22)),
 (20.74,24.14,[('Your', 20.74, 21.52), ('competition', 21.52, 22.0), ('is', 22.0, 22.42), ('your', 22.42, 22.56), ('laziness,', 22.56, 23.34), ('your', 23.34, 23.62), ('ego,', 23.62, 24.0)],('LAZINESS', '& EGO', 22.56)),
 (24.14,25.46,[('the', 24.14, 24.24), ('unhealthy', 24.24, 24.56), ('food', 24.56, 24.94), ("you're", 24.94, 25.12), ('eating,', 25.12, 25.46)],('JUNK FOOD', "YOU'RE EATING", 24.24)),
 (25.46,26.54,[('the', 25.46, 25.54), ('knowledge', 25.54, 25.86), ("you're", 25.86, 26.1), ('not', 26.1, 26.16), ('consuming.', 26.16, 26.5)],('KNOWLEDGE', 'NOT CONSUMED', 25.54)),
 (26.54,28.22,[('You', 26.54, 27.22), ('are', 27.22, 27.56), ('your', 27.56, 27.76), ('competition.', 27.76, 28.2)],('YOU', 'ARE THE RIVAL', 27.22)),
 (28.22,30.8,[('You', 28.22, 28.86), ('have', 28.86, 29.0), ('to', 29.0, 29.08), ('compete', 29.08, 29.46), ('with', 29.46, 29.68), ('yourself', 29.68, 29.94), ('on', 29.94, 30.24), ('daily', 30.24, 30.46), ('basis', 30.46, 30.8)],('COMPETE', 'WITH YOURSELF', 29.08)),
 (30.8,DUR,[('to', 30.88, 31.14), ('become', 31.14, 31.36), ('a', 31.36, 31.5), ('better', 31.5, 31.74), ('version', 31.74, 31.98), ('of', 31.98, 32.16), ('yourself.', 32.16, 32.5)],('BETTER', 'VERSION OF YOU', 31.5)),
]
HL={"Topper","car","IIT","funding","house","competition.","other","people.","laziness,","ego,","unhealthy","knowledge","You","compete","yourself","better","yourself."}
def isnum(w): return w in HL

def clusters(w):
    out=[]
    for i,c in enumerate(w):
        if out and (unicodedata.category(c).startswith("M") or (i>0 and w[i-1]=="्") or c=="‍"):
            out[-1]+=c
        else: out.append(c)
    return out

# ---- photos
def load(p): return Image.open(p if p.startswith("/") else U+p).convert("RGB")
P=[load(x) for x in ["a5bc3029-image.jpg","1e1ec698-image.jpg","b1866777-image.jpg","833b02a9-image.jpg","8d00d382-image.jpg","88c7bc4f-image.png","403dd71e-image.jpg","e3b67a33-image.jpg","ffd182d9-image.jpg"]]
RONC={}
P=[ImageEnhance.Contrast(im).enhance(1.06) for im in P]
# shots: (photo, center(x,y frac), zoom0, zoom1) -- zoom = crop fraction of width
SH=[(0,(.5,.40),.95,.80),(1,(.45,.42),.75,.62),(5,(.5,.42),.80,.66),(2,(.5,.38),.90,.72),(3,(.45,.30),.70,.58),(3,(.45,.40),.90,.75),(7,(.5,.42),.90,.75),(4,(.52,.36),.75,.60),(8,(.5,.42),.85,.70),(0,(.5,.30),.70,.58),(6,(.5,.40),.90,.75),(2,(.5,.30),.70,.55),(1,(.55,.40),.65,.55)]
PH=1240  # photo area height
blurs=[]
for im in P:
    b=im.resize((W,H) if im.width/im.height<W/H else (int(H*im.width/im.height),H)).filter(ImageFilter.GaussianBlur(40))
    b=ImageEnhance.Brightness(b).enhance(.35); blurs.append(b.crop(((b.width-W)//2,0,(b.width-W)//2+W,H)))
def shot(i,t):
    pi,(cx,cy),z0,z1=SH[i]; s0,s1=S[i][0],S[i][1]
    p=min(max((t-s0)/(s1-s0+0.3),0),1); p=p*p*(3-2*p)
    im=P[pi]; z=z0+(z1-z0)*p
    ar=W/PH; cw=im.width*z; ch=cw/ar
    if ch>im.height: ch=im.height; cw=ch*ar
    x=cx*im.width-cw/2; y=cy*im.height-ch/2
    x=min(max(x,0),im.width-cw); y=min(max(y,0),im.height-ch)
    fr=im.resize((W,PH),Image.LANCZOS,box=(x,y,x+cw,y+ch))
    return fr, pi
# gradient mask for photo bottom fade
g=np.ones((PH,W),np.float32); ramp=np.linspace(1,0,420)**1.4; g[PH-420:]=ramp[:,None]
gmask=Image.fromarray((g*255).astype(np.uint8))
# vignette + grain
yy,xx=np.mgrid[0:H,0:W]; vig=1-0.55*np.clip(((xx-W/2)/(W*.75))**2+((yy-H*.4)/(H*.62))**2,0,1)
vig=vig[...,None].astype(np.float32)
rng=np.random.default_rng(1); grains=[rng.normal(0,7,(H//2,W//2,1)).astype(np.float32) for _ in range(6)]

def seg_at(t):
    for i,s in enumerate(S):
        if s[0]<=t<s[1]: return i
    return len(S)-1

def frame(n):
    t=n/FPS; i=seg_at(t)
    base=Image.new("RGB",(W,H),(10,10,12))
    fr,pi=shot(i,t)
    base.paste(blurs[pi],(0,0))
    # punch zoom at cut
    dt=t-S[i][0]
    if i>0 and dt<0.35:
        k=1+0.06*(1-ease(dt/0.35)); fr=fr.resize((int(W*k),int(PH*k))).crop((int((W*k-W)/2),int((PH*k-PH)/2),int((W*k-W)/2)+W,int((PH*k-PH)/2)+PH))
    # crossfade from previous
    if i>0 and dt<0.25:
        pf,ppi=shot(i-1,t); fr=Image.blend(pf,fr,ease(dt/0.25))
    base.paste(fr,(0,0),gmask)
    d=ImageDraw.Draw(base,"RGBA")
    # top gradient for header legibility
    for y in range(0,260,4): d.rectangle([0,y,W,y+4],fill=(0,0,0,int(150*(1-y/260))))
    # progress bar
    d.rectangle([0,0,W,8],fill=(255,255,255,40)); d.rectangle([0,0,int(W*t/DUR),8],fill=ORANGE)
    # header pill
    hp=ease(t/0.6)
    txt="असली Competition कौन?"; tw=d.textlength(txt,font=fHiS)
    x0=60; y0=70-int(30*(1-hp))
    d.rounded_rectangle([x0,y0,x0+tw+60,y0+70],35,fill=(0,0,0,int(140*hp)),outline=ORANGE+(int(255*hp),),width=3)
    d.text((x0+30,y0+8),txt,font=fHiS,fill=CREAM+(int(255*hp),))
    # REC dot + mono label
    if int(t*2)%2==0: d.ellipse([W-205,y0+26,W-187,y0+44],fill=(230,40,40,int(255*hp)))
    d.text((W-175,y0+18),"PODCAST",font=fMono,fill=(255,255,255,int(200*hp)))
    # speaker tag
    sp=ease((t-0.4)/0.7); sx=60-int(80*(1-sp))
    d.rectangle([sx,1150,sx+10,1250],fill=ORANGE+(int(255*sp),))
    nm,sb=("CRISTIANO RONALDO","FOOTBALLER  •  PORTUGAL") if pi in RONC else ("RAJ SHAMANI","PODCASTER  •  ENTREPRENEUR")
    d.text((sx+30,1140),nm,font=fAntonM,fill=(255,255,255,int(255*sp)))
    d.text((sx+32,1214),sb,font=fMono,fill=(255,200,170,int(230*sp)))
    if pi in RONC: d.text((W-40,152),RONC[pi],font=fCred,fill=(255,255,255,150),anchor="ra")
    # stat badge (top-right over photo)
    st=S[i][3]
    if st and t>=st[2]:
        lab,sub,ts=st; p=(t-ts)
        sc=back(p/0.45)
        L=Image.new("RGBA",(1000,330),(0,0,0,0)); ld=ImageDraw.Draw(L)
        lw=ld.textlength(lab,font=fAnton); sw=ld.textlength(sub,font=fAntonS)
        bw=max(lw,sw)+70
        ld.rounded_rectangle([0,0,bw,300],26,fill=(12,12,14,200),outline=ORANGE,width=4)
        ld.text((35,-5),lab,font=fAnton,fill=ORANGE)
        ld.rectangle([35,222,35+sw,226],fill=(255,255,255,90))
        ld.text((35,232),sub,font=fAntonS,fill=(255,255,255))
        L=L.crop((0,0,int(bw)+2,302))
        s2=max(sc,0.01); L=L.resize((max(1,int(L.width*s2)),max(1,int(L.height*s2))))
        a=min(1,p/0.15); 
        if a<1: L.putalpha(L.getchannel("A").point(lambda v:int(v*a)))
        bx=W-60-L.width; by=820+ (151-L.height//2)
        base.paste(L,(bx,by),L)
    # typewriter card
    words=S[i][2]
    cy0=1300; d.rounded_rectangle([50,cy0,W-50,1790],30,fill=(16,16,18,235),outline=(255,255,255,30),width=2)
    d.rectangle([90,cy0+34,98,cy0+62],fill=ORANGE); d.text((110,cy0+28),f"{i+1:02d} / {len(S):02d}",font=fMono,fill=ORANGE)
    # build typed tokens
    toks=[]; typing=False
    for w,s,e in words:
        if t<s: break
        cl=clusters(w); k=len(cl) if t>=e else max(1,int(len(cl)*(t-s)/max(e-s,0.05))+1); k=min(k,len(cl))
        toks.append(("".join(cl[:k]),isnum(w)));
        if k<len(cl): typing=True
    # layout lines
    x,y=90,cy0+90; lh=122; maxx=W-90
    lines=[[]]; cx=x
    for w,num in toks:
        full=w; ww=d.textlength(full,font=fHi)
        if cx+ww>maxx and lines[-1]: lines.append([]); cx=x
        lines[-1].append((w,num,cx)); cx+=ww+d.textlength(" ",font=fHi)
    endx,endy=x,y
    for li,ln in enumerate(lines):
        for w,num,px in ln:
            col=ORANGE if num else CREAM
            if num:
                bb=d.textbbox((px,y+li*lh),w,font=fHi); d.rectangle([bb[0]-8,bb[1]-6,bb[2]+8,bb[3]+10],fill=(255,106,31,40))
            d.text((px,y+li*lh),w,font=fHi,fill=col)
            endx=px+d.textlength(w,font=fHi); endy=y+li*lh
    if typing or int(t*2.5)%2==0:
        d.rectangle([endx+8,endy+22,endx+44,endy+116],fill=ORANGE)
    # flash on cut
    arr=np.asarray(base).astype(np.float32)
    if i>0 and dt<0.18: arr=arr+ (1-dt/0.18)*np.array([255,170,110],np.float32)*0.35
    gr=grains[n%6]; gr=np.repeat(np.repeat(gr,2,0),2,1)
    arr=arr*vig+gr
    return np.clip(arr,0,255).astype(np.uint8)

if __name__=="__main__":
    if len(sys.argv)>1:
        for tt in sys.argv[1:]:
            Image.fromarray(frame(int(float(tt)*FPS))).save(f"prev_{tt}.png")
        sys.exit()
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","video.mp4"],stdin=subprocess.PIPE)
    for n in range(N):
        p.stdin.write(frame(n).tobytes())
        if n%90==0: print(n,flush=True)
    p.stdin.close(); p.wait()
