import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=33.67; N=int(DUR*FPS)+1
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
 (0.0,2.74,[('पहले,', 0.0, 0.34), ('जब', 0.34, 0.58), ('तक', 0.58, 0.74), ('तुम्हें', 0.74, 0.96), ('लगता', 0.96, 1.3), ('है', 1.3, 1.38), ('कि', 1.38, 1.6), ('तुम्हारे', 1.6, 1.85), ('पास', 1.85, 2.0), ('पैसे', 2.0, 2.34), ('नहीं', 2.34, 2.62), ('हैं,', 2.62, 2.74)],('NO', 'MONEY', 2.0)),
 (2.74,5.28,[('अब', 2.74, 3.0), ('पैसा', 3.0, 3.26), ('कितना', 3.26, 3.66), ('होना', 3.66, 3.84), ('चाहिए,', 3.84, 3.96), ('क्या', 3.96, 4.08), ('होना', 4.08, 4.22), ('चाहिए,', 4.22, 4.34), ('सबका', 4.34, 4.8), ('अपना', 4.8, 4.96), ('अपना', 4.96, 5.16), ('है,', 5.16, 5.28)],('HOW MUCH', 'IS ENOUGH?', 3.26)),
 (5.28,7.14,[('पर', 5.28, 5.46), ('जब', 5.46, 5.62), ('तक', 5.62, 5.82), ('तुम्हें', 5.82, 6.02), ('लगता', 6.02, 6.24), ('है', 6.24, 6.28), ('कि', 6.28, 6.4), ('पैसा', 6.4, 6.66), ('नहीं', 6.66, 6.98), ('है,', 6.98, 7.14)],('UNTIL', 'THEN', 5.62)),
 (7.14,9.22,[('तब', 7.14, 7.4), ('तक', 7.4, 7.86), ('कुछ', 7.86, 8.02), ('और', 8.02, 8.15), ('मत', 8.15, 8.2), ('सोचो,', 8.2, 8.68), ('सिर्फ', 8.68, 8.78), ('पैसे', 8.78, 8.94), ('कमाओ।', 8.94, 9.22)],('JUST', 'EARN MONEY', 8.68)),
 (9.22,10.64,[('Like,', 9.22, 9.48), ('everybody', 9.48, 10.02), ('will', 10.02, 10.28), ('tell', 10.28, 10.46), ('you', 10.46, 10.64)],('EVERYBODY', 'WILL TELL YOU', 9.48)),
 (10.64,13.7,[('passion', 10.64, 11.44), ('होना', 11.44, 11.74), ('चाहिए,', 11.74, 12.28), ('purpose', 12.28, 12.64), ('होना', 12.64, 13.1), ('चाहिए,', 13.1, 13.7)],('PASSION', 'PURPOSE', 10.64)),
 (13.7,15.98,[('तुम्हें', 13.76, 14.44), ('ये', 14.44, 14.66), ('करना', 14.66, 14.94), ('चाहिए,', 14.94, 15.08), ('कुछ', 15.08, 15.5), ('नहीं', 15.5, 15.72), ('करना,', 15.72, 15.98)],('FORGET', 'ALL THAT', 15.08)),
 (15.98,18.44,[('सिर्फ', 16.04, 16.5), ('पैसे', 16.5, 16.84), ('कमाओ,', 16.84, 17.16), ('क्योंकि', 17.16, 17.36), ('पैसे', 17.36, 17.62), ('कमाओगे', 17.62, 17.92), ('तो', 17.92, 18.44)],('EARN', 'MONEY', 16.5)),
 (18.44,20.48,[('actually', 18.48, 18.84), ('तुम्हारे', 18.84, 19.24), ('अंदर', 19.24, 19.48), ('भी', 19.48, 19.62), ('confidence', 19.62, 19.86), ('आने', 19.86, 20.26), ('लगेगा,', 20.26, 20.48)],('INNER', 'CONFIDENCE', 19.62)),
 (20.48,21.46,[('और', 20.52, 20.58), ('तुम्हारी', 20.58, 20.8), ('इज़्ज़त', 20.8, 20.98), ('होगी', 20.98, 21.22), ('बाहर।', 21.22, 21.46)],('RESPECT', 'OUTSIDE', 20.8)),
 (21.46,22.9,[('अगर', 21.5, 21.72), ('तुम्हारी', 21.72, 21.98), ('इज़्ज़त', 21.98, 22.16), ('होगी', 22.16, 22.52), ('भी', 22.52, 22.6), ('ना', 22.6, 22.68), ('बाहर,', 22.68, 22.9)],('EVEN WITH', 'RESPECT', 21.98)),
 (22.9,23.88,[('तुम्हें', 22.94, 23.14), ('नहीं', 23.14, 23.28), ('लगेगा', 23.28, 23.52), ('कि', 23.52, 23.58), ('हो', 23.58, 23.74), ('रही', 23.74, 23.84), ('है,', 23.84, 23.88)],("YOU WON'T", 'FEEL IT', 23.28)),
 (23.88,26.1,[('तुम्हारे', 23.9, 24.24), ('अंदर', 24.24, 24.44), ('यही', 24.44, 24.58), ('लगेगा', 24.58, 24.86), ('कि', 24.86, 24.98), ("you'll", 24.98, 25.2), ('always', 25.2, 25.6), ('be', 25.6, 25.76), ('inferior.', 25.76, 26.1)],('ALWAYS', 'INFERIOR', 25.76)),
 (26.1,28.2,[('It', 26.2, 26.38), ('can', 26.38, 26.58), ('be', 26.58, 26.86), ('10,000', 26.86, 27.6), ('rupees', 27.6, 27.76), ('a', 27.76, 27.98), ('month,', 27.98, 28.2)],('₹10,000', 'A MONTH', 26.86)),
 (28.2,29.76,[('it', 28.32, 28.52), ('can', 28.52, 28.7), ('be', 28.7, 28.88), ('1', 28.88, 28.96), ('lakh', 28.96, 29.2), ('rupees', 29.2, 29.36), ('a', 29.36, 29.56), ('month,', 29.56, 29.76)],('₹1 LAKH', 'A MONTH', 28.88)),
 (29.76,32.0,[('it', 29.8, 29.84), ('can', 29.84, 30.0), ('be', 30.0, 30.16), ('10', 30.16, 30.32), ('crores', 30.32, 30.68), ('a', 30.68, 30.74), ('month,', 30.74, 30.9), ('it', 30.9, 31.0), ('can', 31.0, 31.06), ('be', 31.06, 31.18), ('100', 31.18, 31.36), ('crores', 31.36, 31.72), ('a', 31.72, 31.76), ('month,', 31.76, 32.0)],('100 CRORES', 'A MONTH', 31.18)),
 (32.0,DUR,[('whatever', 32.04, 32.44), ('that', 32.44, 32.7), ('amount', 32.7, 32.94), ('is', 32.94, 33.18), ('for', 33.18, 33.32), ('you.', 33.32, 33.6)],('YOUR', 'AMOUNT', 32.7)),
]
HL={"पैसे","पैसा","कमाओ।","everybody","passion","purpose","कमाओ,","confidence","इज़्ज़त","inferior.","10,000","lakh","crores","amount"}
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
SH=[(7, (0.5, 0.36), 0.95, 0.8), (2, (0.5, 0.45), 0.58, 0.48), (5, (0.36, 0.38), 0.95, 0.8), (0, (0.56, 0.36), 0.9, 0.75), (6, (0.55, 0.4), 0.85, 0.7), (3, (0.5, 0.4), 0.85, 0.7), (1, (0.46, 0.4), 0.9, 0.75), (4, (0.45, 0.4), 0.6, 0.48), (7, (0.5, 0.36), 0.8, 0.95), (2, (0.5, 0.45), 0.48, 0.58), (5, (0.36, 0.38), 0.8, 0.95), (0, (0.56, 0.36), 0.75, 0.9), (6, (0.55, 0.4), 0.7, 0.85), (3, (0.5, 0.4), 0.7, 0.85), (1, (0.46, 0.4), 0.75, 0.9), (4, (0.45, 0.4), 0.48, 0.6), (7, (0.5, 0.36), 0.95, 0.8)]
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
    txt="पहले पैसा कमाओ"; tw=d.textlength(txt,font=fHiS)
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
