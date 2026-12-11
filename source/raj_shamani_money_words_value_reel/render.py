import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=31.44; N=int(DUR*FPS)+1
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
 (0.0,2.74,[('दो', 0.92, 1.1), ('बहुत', 1.1, 1.28), ('important', 1.28, 1.8), ('lessons', 1.8, 2.28), ('मैंने', 2.28, 2.48), ('सीखे', 2.48, 2.74)],('2 LESSONS', 'I LEARNED', 1.28)),
 (2.74,3.94,[('कि', 2.74, 2.9), ('जब', 2.9, 3.0), ('पैसा', 3.0, 3.22), ('नहीं', 3.22, 3.42), ('होता,', 3.42, 3.64), ('क्या', 3.64, 3.7), ('होता', 3.7, 3.86), ('है…', 3.86, 3.94)],('NO MONEY', 'WHAT HAPPENS?', 3.0)),
 (3.94,6.9,[('सबसे', 3.94, 4.38), ('पहले,', 4.38, 4.62), ('आपकी', 4.62, 4.96), ('बात', 4.96, 5.18), ('की', 5.18, 5.4), ('ज़्यादा', 5.4, 5.56), ('value', 5.56, 5.82), ('नहीं', 5.82, 6.0), ('होती', 6.0, 6.1), ('है।', 6.1, 6.4)],('NO VALUE', 'FOR YOUR WORDS', 5.56)),
 (6.9,8.78,[('And', 7.12, 7.64), ('that', 7.64, 7.8), ('was', 7.8, 7.96), ('one', 7.96, 8.06), ('of', 8.06, 8.12), ('the', 8.12, 8.18), ('biggest', 8.18, 8.36), ('learnings,', 8.36, 8.78)],('BIGGEST', 'LEARNING', 8.18)),
 (8.78,12.9,[('that', 8.78, 8.84), ('the', 8.84, 9.44), ('power…', 9.44, 10.74), ('which', 10.74, 11.06), ('you', 11.06, 11.5), ('were', 11.5, 11.62), ('saying.', 11.62, 12.0)],('POWER', 'OF MONEY', 9.44)),
 (12.9,18.0,[('जब', 13.04, 13.56), ('लोगों', 13.56, 14.08), ('को', 14.08, 14.28), ('ये', 14.28, 14.5), ('लगता', 14.5, 15.32), ('है', 15.32, 15.56), ('कि', 15.56, 16.4), ('आपके', 16.4, 16.8), ('पास', 16.8, 17.12), ('बहुत', 17.12, 17.44), ('पैसा', 17.44, 17.84), ('है,', 17.84, 18.0)],('THEY THINK', "YOU'RE RICH", 16.4)),
 (18.0,20.78,[('तब', 18.1, 19.02), ('आपकी', 19.02, 19.3), ('बातों', 19.3, 19.74), ('की', 19.74, 19.88), ('बहुत', 19.88, 20.02), ('value', 20.02, 20.32), ('होती', 20.32, 20.6), ('है।', 20.6, 20.78)],('VALUE', 'SUDDENLY', 20.02)),
 (20.78,23.22,[('अब', 20.78, 21.04), ('basic', 21.04, 21.4), ('से', 21.4, 21.66), ('basic', 21.66, 21.84), ('चीज़ें', 21.84, 22.18), ('बोलो,', 22.18, 22.36), ('लोग', 22.36, 22.64), ('बोल', 22.64, 22.86), ('रहे', 22.86, 23.08), ('हैं…', 23.08, 23.22)],('BASIC', 'THINGS', 21.04)),
 (23.22,26.4,[('"वज़न', 23.22, 24.1), ('है', 24.1, 24.3), ('भाई,', 24.3, 24.42), ('बहुत', 24.42, 24.88), ('बड़ी', 24.88, 25.08), ('बात', 25.08, 25.34), ('बोल', 25.34, 25.56), ('रहा', 25.56, 25.78), ('है!"', 25.78, 26.0)],('WOW!', 'SO DEEP, BHAI', 24.1)),
 (26.4,28.18,[('और', 26.52, 26.94), ('नहीं', 26.94, 27.14), ('है', 27.14, 27.28), ('ना', 27.28, 27.4), ('पैसा', 27.4, 27.62), ('आपकी', 27.62, 27.84), ('जेब', 27.84, 28.1), ('में,', 28.1, 28.18)],('EMPTY', 'POCKET', 27.84)),
 (28.18,DUR,[('आप', 28.18, 28.5), ('बहुत', 28.5, 28.72), ('intelligent', 28.72, 28.96), ('बातें', 28.96, 29.58), ('बोलो,', 29.58, 29.68), ('तो', 29.68, 29.86), ('भी', 29.86, 30.04), ('किसी', 30.04, 30.18), ('को', 30.18, 30.26), ('फ़र्क', 30.26, 30.48), ('नहीं', 30.48, 30.58), ('पड़ता।', 30.58, 30.9)],('NOBODY', 'CARES', 30.04)),
]
HL={"important","lessons","पैसा","value","biggest","power…","बहुत","basic","\"वज़न","जेब","intelligent","फ़र्क"}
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
SH=[(5, (0.5, 0.42), 0.8, 0.66), (1, (0.45, 0.42), 0.75, 0.62), (2, (0.5, 0.38), 0.9, 0.72), (3, (0.45, 0.4), 0.9, 0.75), (0, (0.5, 0.4), 0.95, 0.8), (7, (0.5, 0.42), 0.9, 0.75), (4, (0.52, 0.36), 0.75, 0.6), (8, (0.5, 0.42), 0.85, 0.7), (6, (0.5, 0.4), 0.9, 0.75), (5, (0.5, 0.42), 0.66, 0.8), (1, (0.45, 0.42), 0.62, 0.75)]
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
    txt="पैसा और आपकी बात"; tw=d.textlength(txt,font=fHiS)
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
