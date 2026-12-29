import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=29.23; N=int(DUR*FPS)+1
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
 (0.0,1.1,[('अगर', 0.0, 0.3), ('आप', 0.3, 0.46), ('dreamer', 0.46, 0.84), ('हो,', 0.84, 1.1)],("IF YOU'RE", 'A DREAMER', 0.46)),
 (1.1,2.82,[('अगर', 1.2, 1.54), ('आपको', 1.54, 1.94), ('फोड़ना', 1.94, 2.34), ('है', 2.34, 2.5), ('life', 2.5, 2.66), ('में,', 2.66, 2.82)],('BREAK', 'IN LIFE', 1.94)),
 (2.82,4.45,[('आपको', 2.86, 3.1), ('चाहिए', 3.1, 3.3), ('कि', 3.3, 3.46), ('कल', 3.46, 3.7), ('मेरा', 3.7, 3.92), ('better', 3.92, 4.2), ('हो,', 4.2, 4.45)],('BETTER', 'TOMORROW', 3.92)),
 (4.45,5.9,[('दो', 4.5, 5.1), ('moments', 5.1, 5.46), ('आएँगे,', 5.46, 5.9)],('TWO', 'MOMENTS', 5.1)),
 (5.9,9.12,[('एक,', 5.92, 6.84), ('कि', 6.84, 7.74), ('एक', 7.74, 8.0), ('दिन', 8.0, 8.22), ('तो', 8.22, 8.32), ('मैं', 8.32, 8.44), ('फोड़', 8.44, 8.82), ('दूँगा,', 8.82, 9.12)],('ONE DAY', "I'LL BREAK", 8.44)),
 (9.12,11.95,[('और', 9.16, 10.18), ('दूसरा,', 10.18, 10.64), ('आज', 10.64, 11.08), ('कुछ', 11.08, 11.32), ('नहीं', 11.32, 11.5), ('हो', 11.5, 11.6), ('पाया,', 11.6, 11.95)],('NOTHING', 'TODAY', 11.08)),
 (11.95,14.6,[('और', 11.98, 13.64), ('ये', 13.64, 13.8), ('daily', 13.8, 14.16), ('होगा।', 14.16, 14.6)],('THIS HAPPENS', 'DAILY', 13.8)),
 (14.6,17.9,[('But', 14.66, 15.14), ('मुझे', 15.14, 15.32), ('वो', 15.32, 15.52), ('believe', 15.52, 16.04), ('था', 16.04, 16.22), ('बहुत', 16.22, 16.52), ('ज़्यादा', 16.52, 16.74), ('कि', 16.74, 17.2)],('I HAD', 'BELIEF', 15.52)),
 (17.9,19.42,[('मेरा', 17.96, 18.44), ('बस', 18.44, 18.68), ('time', 18.68, 18.96), ('आने', 18.96, 19.18), ('वाला', 19.18, 19.3), ('है,', 19.3, 19.42)],('MY TIME', 'WILL COME', 18.68)),
 (19.42,23.05,[('like', 19.44, 19.64), ('वो', 19.64, 19.9), ('अंदर', 19.9, 21.02), ('से', 21.02, 21.26), ('एक', 21.26, 21.4), ('self-belief', 21.4, 22.16), ('और', 22.16, 22.28), ('self-delusion', 22.28, 22.9), ('की', 22.9, 23.05)],('SELF', 'BELIEF', 21.4)),
 (23.05,24.98,[('मैं', 23.08, 23.26), ('तो', 23.26, 23.38), ('फोड़ने', 23.38, 23.64), ('वाला', 23.64, 23.76), ('हूँ,', 23.76, 23.86), ('मुझे', 23.86, 24.06), ('पता', 24.06, 24.24), ('है', 24.24, 24.36), ('कि', 24.36, 24.98)],("I'M GOING", 'TO BREAK', 23.38)),
 (24.98,25.94,[('आज', 25.0, 25.42), ('नहीं', 25.42, 25.58), ('हो', 25.58, 25.66), ('पा', 25.66, 25.74), ('रहा', 25.74, 25.82), ('है,', 25.82, 25.94)],('NOT', 'TODAY', 25.42)),
 (25.94,DUR,[('but', 25.96, 26.48), ('कल', 26.48, 26.74), ('हो', 26.74, 26.84), ('जाएगा,', 26.84, 27.14), ('परसों', 27.14, 27.7), ('हो', 27.7, 27.88), ('जाएगा,', 27.88, 28.12), ('कभी', 28.12, 28.48), ('तो', 28.48, 28.64), ('हो', 28.64, 28.82), ('जाएगा।', 28.82, 29.1)],('IT WILL', 'HAPPEN', 28.12)),
]
HL={"dreamer","फोड़ना","better","moments","फोड़","नहीं","daily","believe","time","self-belief","self-delusion","फोड़ने","कल","परसों","कभी"}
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
P=[load(x) for x in ['376e7e7c-image.png', 'e6f9c7bd-image.png', 'ee0449ba-image.png', '0cfc81da-image.png', '7da75c6b-image.png', '25625331-image.png', '240e3aa7-image.png', '257ce3ae-image.png']]
RONC={}
P=[ImageEnhance.Contrast(im).enhance(1.06) for im in P]
# shots: (photo, center(x,y frac), zoom0, zoom1) -- zoom = crop fraction of width
SH=[(0, (0.56, 0.36), 0.9, 0.75), (5, (0.36, 0.38), 0.95, 0.8), (3, (0.5, 0.4), 0.85, 0.7), (7, (0.5, 0.36), 0.95, 0.8), (2, (0.5, 0.45), 0.58, 0.48), (6, (0.55, 0.4), 0.85, 0.7), (4, (0.45, 0.4), 0.6, 0.48), (1, (0.46, 0.4), 0.9, 0.75), (0, (0.56, 0.36), 0.75, 0.9), (5, (0.36, 0.38), 0.8, 0.95), (3, (0.5, 0.4), 0.7, 0.85), (7, (0.5, 0.36), 0.8, 0.95), (2, (0.5, 0.45), 0.48, 0.58)]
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
    txt="Self Belief"; tw=d.textlength(txt,font=fHiS)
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
