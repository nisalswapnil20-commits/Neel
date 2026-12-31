import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=37.49; N=int(DUR*FPS)+1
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
 (0.0,4.3,[('Social', 0.86, 1.16), ('media', 1.16, 1.46), ('की', 1.46, 1.54), ('दुनिया', 1.54, 1.8), ('में', 1.8, 1.96), ('लोग', 1.96, 2.72), ('distracted', 2.72, 3.3), ('रहते', 3.3, 3.56), ('हैं,', 3.56, 4.3)],('ALWAYS', 'DISTRACTED', 2.72)),
 (4.3,8.1,[('हज़ार', 4.96, 5.32), ('ideas', 5.32, 5.68), ('हैं,', 5.68, 5.86), ('हमको', 5.86, 5.96), ('लग', 5.96, 6.14), ('रहा', 6.14, 6.22), ('है', 6.22, 6.3), ('कि', 6.3, 6.38), ('हज़ार', 6.38, 6.56), ('तरीकों', 6.56, 6.96), ('से', 6.96, 7.04), ('पैसे', 7.04, 7.22), ('कमाए', 7.22, 7.54), ('जा', 7.54, 7.62), ('सकते', 7.62, 7.94), ('हैं,', 7.94, 8.1)],('1000', 'IDEAS', 5.32)),
 (8.1,9.88,[('हर', 8.16, 8.72), ('जगह', 8.72, 9.02), ('कुछ', 9.02, 9.24), ('ना', 9.24, 9.38), ('कुछ', 9.38, 9.5), ('दिख', 9.5, 9.68), ('रहा', 9.68, 9.82), ('है,', 9.82, 9.88)],('EVERYWHERE', 'SOMETHING NEW', 8.72)),
 (9.88,12.6,[('मैं', 9.9, 10.3), ('teacher', 10.3, 10.88), ('बन', 10.88, 11.0), ('जाता', 11.0, 11.18), ('हूँ,', 11.18, 11.84), ('बढ़िया', 11.84, 12.16), ('भाई', 12.16, 12.4), ('हूँ,', 12.4, 12.6)],('I BECOME', 'A TEACHER', 10.3)),
 (12.6,14.4,[('बढ़िया', 12.9, 13.46), ('podcaster', 13.46, 13.88), ('हूँ,', 13.88, 14.4)],('GOOD', 'PODCASTER', 13.46)),
 (14.4,16.7,[('कोई', 14.5, 15.06), ('देख', 15.06, 15.18), ('रहा', 15.18, 15.32), ('है,', 15.32, 15.38), ('कोई', 15.38, 15.52), ('trading', 15.52, 15.8), ('कर', 15.8, 15.9), ('रहा', 15.9, 15.98), ('है,', 15.98, 16.02), ('trader', 16.02, 16.24), ('बन', 16.24, 16.4), ('जाता', 16.4, 16.52), ('हूँ,', 16.52, 16.7)],('I BECOME', 'A TRADER', 16.02)),
 (16.7,19.2,[('रोज़', 17.16, 17.52), ('तुम्हें', 17.52, 17.72), ('लग', 17.72, 17.88), ('रहा', 17.88, 17.96), ('है', 17.96, 18.0), ('कि', 18.0, 18.1), ('सब', 18.1, 18.44), ('आसान', 18.44, 18.74), ('है,', 18.74, 19.2)],('EVERYTHING', 'LOOKS EASY', 18.1)),
 (19.2,21.15,[('और', 19.4, 19.84), ('बहुत', 19.84, 20.04), ('opportunities', 20.04, 20.54), ('हैं,', 20.54, 20.7), ('कुछ', 20.7, 20.86), ('ना', 20.86, 20.92), ('कुछ,', 20.92, 21.15)],('SO MANY', 'OPPORTUNITIES', 20.04)),
 (21.15,23.1,[('तो', 21.26, 21.44), ('distracted', 21.44, 21.98), ('हो,', 21.98, 22.2), ('कुछ', 22.2, 22.34), ('कर', 22.34, 22.5), ('नहीं', 22.5, 22.56), ('पा', 22.56, 22.7), ('रहे,', 22.7, 23.1)],("CAN'T DO", 'ANYTHING', 22.34)),
 (23.1,24.05,[('बहुत', 23.18, 23.42), ('सारे', 23.42, 23.62), ('रास्ते', 23.62, 23.86), ('हैं,', 23.86, 24.05)],('MANY', 'PATHS', 23.62)),
 (24.05,26.1,[('बहुत', 24.1, 24.38), ('सारे', 24.38, 24.52), ('रास्तों', 24.52, 24.72), ('के', 24.72, 24.8), ('साथ', 24.8, 24.92), ('कोई', 24.92, 25.08), ('भी', 25.08, 25.16), ('एक', 25.16, 25.26), ('काम', 25.26, 25.4), ('ढंग', 25.4, 25.58), ('से', 25.58, 25.66), ('नहीं', 25.66, 25.8), ('कर', 25.8, 25.86), ('रहे।', 25.86, 26.1)],('NOTHING', 'DONE RIGHT', 25.4)),
 (26.1,28.66,[('तो', 26.1, 26.8), ('जब', 26.8, 26.98), ('तुम', 26.98, 27.08), ('ये', 27.08, 27.22), ('रात', 27.22, 27.3), ('को', 27.3, 27.46), ('visualization', 27.46, 28.02), ('exercise', 28.02, 28.34), ('करते', 28.34, 28.5), ('हो', 28.5, 28.6), ('ना,', 28.6, 28.66)],('NIGHT', 'VISUALIZATION', 27.46)),
 (28.66,31.3,[('कि', 28.72, 29.3), ('तुम्हारी', 29.3, 29.46), ('ideal', 29.46, 29.92), ('image', 29.92, 30.22), ('क्या', 30.22, 30.44), ('है,', 30.44, 31.3)],('YOUR IDEAL', 'IMAGE', 29.46)),
 (31.3,32.46,[('automatically', 31.4, 31.76), ('clarity', 31.76, 32.12), ('मिलती', 32.12, 32.38), ('है', 32.38, 32.46)],('INSTANT', 'CLARITY', 31.76)),
 (32.46,34.48,[('कि', 32.46, 32.54), ('अच्छा,', 32.54, 32.8), ('इन', 32.8, 33.64), ('सारे', 33.64, 33.92), ('options', 33.92, 34.14), ('में', 34.14, 34.3), ('से', 34.3, 34.48)],('FROM ALL', 'THESE OPTIONS', 33.92)),
 (34.48,DUR,[('ये', 34.52, 34.7), ('वाला', 34.7, 34.88), ('option', 34.88, 35.12), ('है', 35.12, 35.3), ('जो', 35.3, 35.62), ('मेरी', 35.62, 35.86), ('image', 35.86, 36.06), ('को', 36.06, 36.2), ('suit', 36.2, 36.4), ('करता', 36.4, 36.6), ('है।', 36.6, 37.0)],('THE ONE', 'THAT SUITS ME', 34.88)),
]
HL={"distracted","ideas","पैसे","teacher","podcaster","trader","आसान","opportunities","distracted","रास्ते","ढंग","visualization","ideal","clarity","options","option","suit"}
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
SH=[(3, (0.5, 0.4), 0.85, 0.7), (6, (0.55, 0.4), 0.85, 0.7), (0, (0.56, 0.36), 0.9, 0.75), (4, (0.45, 0.4), 0.6, 0.48), (7, (0.5, 0.36), 0.95, 0.8), (1, (0.46, 0.4), 0.9, 0.75), (5, (0.36, 0.38), 0.95, 0.8), (2, (0.5, 0.45), 0.58, 0.48), (3, (0.5, 0.4), 0.7, 0.85), (6, (0.55, 0.4), 0.7, 0.85), (0, (0.56, 0.36), 0.75, 0.9), (4, (0.45, 0.4), 0.48, 0.6), (7, (0.5, 0.36), 0.8, 0.95), (1, (0.46, 0.4), 0.75, 0.9), (5, (0.36, 0.38), 0.8, 0.95), (2, (0.5, 0.45), 0.48, 0.58)]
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
    txt="Distraction vs Clarity"; tw=d.textlength(txt,font=fHiS)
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
