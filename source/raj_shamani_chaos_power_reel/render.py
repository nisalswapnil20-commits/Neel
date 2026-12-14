import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=52.51; N=int(DUR*FPS)+1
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
 (0.0,1.6,[('या', 0.0, 0.08), ('तुमको', 0.08, 0.28), ('life', 0.28, 0.42), ('में', 0.42, 0.52), ('कुछ', 0.52, 0.8), ('भी', 0.8, 1.04), ('बड़ा', 1.04, 1.26), ('बनना', 1.26, 1.52), ('है,', 1.52, 1.6)],('BIG', 'IN LIFE', 1.04)),
 (1.6,4.1,[('as', 1.64, 1.8), ('an', 1.8, 1.9), ('artist', 1.9, 2.14), ('बड़ा', 2.14, 2.46), ('बनना', 2.46, 2.8), ('है,', 2.8, 2.94), ('as', 2.94, 3.08), ('a', 3.08, 3.18), ('musician', 3.18, 3.36), ('बड़ा', 3.36, 3.72), ('बनना', 3.72, 4.02), ('है,', 4.02, 4.1)],('ARTIST?', 'MUSICIAN?', 1.9)),
 (4.1,6.4,[('as', 4.12, 4.2), ('a', 4.2, 4.26), ('podcaster', 4.26, 4.72), ('बड़ा', 4.72, 4.94), ('बनना', 4.94, 5.2), ('है,', 5.2, 5.32), ('as', 5.32, 5.4), ('a', 5.4, 5.42), ('creator,', 5.42, 5.8), ('as', 5.8, 5.9), ('an', 5.9, 5.98), ('entrepreneur,', 5.98, 6.4)],('CREATOR?', 'ENTREPRENEUR?', 5.42)),
 (6.4,9.6,[('सिर्फ', 6.5, 7.1), ('job', 7.1, 7.48), ('में', 7.48, 7.64), ('तुम्हें', 7.64, 7.74), ('फोड़ना', 7.74, 8.16), ('है,', 8.16, 8.26), ('कहीं', 8.26, 8.66), ('भी,', 8.66, 9.0)],('EXPLODE', 'IN YOUR JOB', 7.74)),
 (9.6,11.9,[('तुम्हारा', 9.7, 10.18), ('chaos', 10.18, 10.52), ('power', 10.52, 10.98), ('बहुत', 10.98, 11.24), ('strong', 11.24, 11.52), ('होना', 11.52, 11.68), ('चाहिए,', 11.68, 11.9)],('CHAOS POWER', 'MUST BE STRONG', 10.18)),
 (11.9,13.3,[('and', 11.98, 12.32), ('what', 12.32, 12.44), ('is', 12.44, 12.56), ('chaos', 12.56, 12.8), ('power?', 12.8, 13.2)],('WHAT IS', 'CHAOS POWER?', 12.56)),
 (13.3,16.1,[('जब', 13.44, 14.72), ('life', 14.72, 14.98), ('के', 14.98, 15.18), ('लगे', 15.18, 15.6), ('पड़े', 15.6, 15.86), ('हों', 15.86, 15.96), ('ना,', 15.96, 16.1)],('STUCK', 'IN LIFE', 15.18)),
 (16.1,19.3,[('जब', 16.12, 17.22), ('सब', 17.22, 17.62), ('chaotic', 17.62, 18.04), ('है,', 18.04, 18.12), ('कुछ', 18.12, 18.3), ('answer', 18.3, 18.86), ('ही', 18.86, 19.06), ('नहीं', 19.06, 19.2), ('है,', 19.2, 19.3)],('NO ANSWER', 'ALL CHAOS', 18.3)),
 (19.3,23.1,[('जब', 19.32, 20.88), ('you', 20.88, 21.48), ('are', 21.48, 21.6), ('going', 21.6, 21.68), ('through', 21.68, 21.84), ('worst,', 21.84, 22.42), ('you', 22.42, 22.54), ('are', 22.54, 22.62), ('tired,', 22.62, 23.0)],('WORST TIME', 'GOING THROUGH', 21.84)),
 (23.1,25.5,[('you', 23.18, 23.32), ('are', 23.32, 23.34), ('sick,', 23.34, 23.94), ('you', 23.94, 24.08), ('are', 24.08, 24.16), ('exhausted,', 24.16, 24.86), ('you', 24.86, 24.98), ('are', 24.98, 25.02), ('burnt', 25.02, 25.3), ('out', 25.3, 25.5)],('EXHAUSTED', 'BURNT OUT', 24.16)),
 (25.5,27.1,[('तो', 25.54, 25.74), ('खत्म', 25.74, 26.32), ('होने', 26.32, 26.5), ('वाला', 26.5, 26.62), ('है', 26.62, 26.66), ('तुम्हारे', 26.66, 26.84), ('लिए', 26.84, 26.9), ('तब।', 26.9, 27.1)],("IT'S OVER?", 'FOR YOU', 25.74)),
 (27.1,30.05,[('उस', 27.18, 28.24), ('chaos', 28.24, 28.68), ('में,', 28.68, 28.94), ('जब', 28.94, 29.08), ('तुम्हारे', 29.08, 29.34), ('पास', 29.34, 29.42), ('कोई', 29.42, 29.66), ('answer', 29.66, 29.8), ('नहीं', 29.8, 29.92), ('है,', 29.92, 30.05)],('IN THAT', 'CHAOS', 28.24)),
 (30.05,32.6,[('तुम्हें', 30.06, 30.24), ('नहीं', 30.24, 30.36), ('पता', 30.36, 30.5), ('अगला', 30.5, 30.8), ('step', 30.8, 30.96), ('कहां', 30.96, 31.26), ('डालना', 31.26, 31.52), ('है।', 31.52, 31.9)],('NEXT STEP?', "DON'T KNOW", 30.8)),
 (32.6,35.5,[('उस', 32.68, 32.92), ('time', 32.92, 33.24), ('पे,', 33.24, 33.46), ('उस', 33.46, 33.6), ('chaotic', 33.6, 33.94), ('time', 33.94, 34.28), ('पे,', 34.28, 34.52), ('तुम', 34.52, 34.66), ('कैसे', 34.66, 35.04), ('उठते', 35.04, 35.4), ('हो', 35.4, 35.5)],('HOW DO YOU', 'WAKE UP?', 34.66)),
 (35.5,37.0,[('and', 35.52, 36.22), ('you', 36.22, 36.42), ('walk', 36.42, 36.72), ('in', 36.72, 37.0)],('YOU', 'WALK IN', 36.42)),
 (37.0,39.2,[('and', 36.96, 37.16), ('you', 37.16, 37.3), ('work', 37.3, 37.54), ('with', 37.54, 37.66), ('the', 37.66, 37.78), ('same', 37.78, 37.96), ('intensity', 37.96, 38.36), ('as', 38.36, 38.64), ('if', 38.64, 38.76), ('nothing', 38.76, 38.9), ('happened.', 38.9, 39.2)],('SAME', 'INTENSITY', 37.96)),
 (39.2,41.3,[('तुम्हारे', 39.26, 40.08), ('चेहरे', 40.08, 40.32), ('पर', 40.32, 40.45), ('एक', 40.45, 40.5), ('शिकन', 40.5, 40.92), ('भी', 40.92, 41.1), ('नहीं', 41.1, 41.24), ('आती,', 41.24, 41.3)],('NOT EVEN', 'A WRINKLE', 40.5)),
 (41.3,43.1,[('एक', 41.34, 42.34), ('smirk', 42.34, 42.76), ('भी', 42.76, 42.88), ('नहीं', 42.88, 43.04), ('आता।', 43.04, 43.1)],('NOT EVEN', 'A SMIRK', 42.34)),
 (43.1,44.8,[("That's", 43.14, 43.34), ('what', 43.34, 43.8), ('chaos', 43.8, 44.3), ('power', 44.3, 44.68), ('है।', 44.68, 44.8)],("THAT'S", 'CHAOS POWER', 43.8)),
 (44.8,47.9,[('तो', 44.8, 45.58), ('जिसका', 45.58, 45.9), ('chaos', 45.9, 46.24), ('power', 46.24, 46.74), ('बहुत', 46.74, 47.18), ('strong', 47.18, 47.44), ('होता', 47.44, 47.7), ('है', 47.7, 47.78), ('ना,', 47.78, 47.9)],('STRONG', 'CHAOS POWER', 47.18)),
 (47.9,DUR,[('they', 47.94, 48.58), ('end', 48.58, 48.78), ('up', 48.78, 49.0), ('getting', 49.0, 49.36), ('large', 49.36, 49.94), ('outcomes,', 49.94, 50.66), ('like', 50.66, 51.2), ('large', 51.2, 51.84), ('outcomes.', 51.84, 52.3)],('LARGE', 'OUTCOMES', 49.36)),
]
HL={"बड़ा","फोड़ना","chaos","power","power?","chaotic","worst,","exhausted,","खत्म","answer","step","intensity","शिकन","smirk","strong","large"}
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
SH=[(5, (0.5, 0.42), 0.8, 0.66), (1, (0.45, 0.42), 0.75, 0.62), (2, (0.5, 0.38), 0.9, 0.72), (3, (0.45, 0.4), 0.9, 0.75), (0, (0.5, 0.4), 0.95, 0.8), (7, (0.5, 0.42), 0.9, 0.75), (4, (0.52, 0.36), 0.75, 0.6), (8, (0.5, 0.42), 0.85, 0.7), (6, (0.5, 0.4), 0.9, 0.75), (5, (0.5, 0.42), 0.66, 0.8), (1, (0.45, 0.42), 0.62, 0.75), (2, (0.5, 0.38), 0.72, 0.9), (3, (0.45, 0.4), 0.75, 0.9), (0, (0.5, 0.4), 0.8, 0.95), (7, (0.5, 0.42), 0.75, 0.9), (4, (0.52, 0.36), 0.6, 0.75), (8, (0.5, 0.42), 0.7, 0.85), (6, (0.5, 0.4), 0.75, 0.9), (5, (0.5, 0.42), 0.8, 0.66), (1, (0.45, 0.42), 0.75, 0.62), (2, (0.5, 0.38), 0.9, 0.72)]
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
    txt="Chaos Power क्या है?"; tw=d.textlength(txt,font=fHiS)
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
