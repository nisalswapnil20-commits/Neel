import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=47.18; N=int(DUR*FPS)+1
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
 (0.0,2.4,[('आज', 0.12, 0.3), ('के', 0.3, 0.5), ('ज़माने', 0.5, 0.8), ('में', 0.8, 1.0), ('अगर', 1.0, 1.12), ('तुम्हें', 1.12, 1.32), ('successful', 1.32, 1.9), ('बनना', 1.9, 2.22), ('है,', 2.22, 2.4)],('TO BE', 'SUCCESSFUL', 1.32)),
 (2.4,5.38,[('तो', 2.44, 3.06), ('तुम्हें', 3.06, 3.28), ('T-concept', 3.28, 4.1), ('में', 4.1, 4.28), ('अपना', 4.28, 4.4), ('knowledge', 4.4, 4.72), ('बढ़ाना', 4.72, 5.04), ('पड़ेगा।', 5.04, 5.38)],('T-SHAPED', 'KNOWLEDGE', 3.28)),
 (5.38,7.55,[('T-concept', 5.82, 6.64), ('मतलब', 6.64, 6.92), ('कि', 6.92, 7.18), ('तुम', 7.18, 7.55)],('WHAT IS', 'T-CONCEPT?', 5.82)),
 (7.55,11.6,[('किसी', 7.6, 7.86), ('एक', 7.86, 8.42), ('area', 8.42, 9.06), ('में', 9.06, 9.28), ('बहुत', 9.28, 9.76), ('depth', 9.76, 10.1), ('तक', 10.1, 10.28), ('जाओ,', 10.28, 10.52), ('एकदम', 10.52, 11.22), ('एक', 11.22, 11.6)],('ONE AREA', 'GO DEEP', 8.42)),
 (11.6,13.9,[('जैसे', 11.64, 12.2), ('पूरा', 12.2, 12.5), ('तुम', 12.5, 12.72), ('एकदम', 12.72, 13.0), ('तह', 13.0, 13.25), ('तक', 13.25, 13.5), ('चले', 13.5, 13.76), ('जाओ,', 13.76, 13.9)],('GO TO', 'THE BOTTOM', 13.0)),
 (13.9,16.34,[('उसके', 13.94, 14.6), ('बारे', 14.6, 14.78), ('में', 14.78, 14.94), ('तुम्हें', 14.94, 15.1), ('बहुत', 15.1, 15.28), ('पता', 15.28, 15.54), ('है,', 15.54, 15.62), ('तुम', 15.62, 15.76), ('expert', 15.76, 16.16), ('हो,', 16.16, 16.34)],('YOU ARE', 'AN EXPERT', 15.76)),
 (16.34,18.34,[('पर', 16.36, 17.02), ('तुम', 17.02, 17.36), ('बाकी', 17.36, 17.84), ('जो', 17.84, 18.02), ('ये', 18.02, 18.22), ('है,', 18.22, 18.34)],('BUT', 'THE REST', 17.36)),
 (18.34,21.6,[('कम', 18.36, 19.22), ('से', 19.22, 19.34), ('कम', 19.34, 19.48), ('सौ', 19.48, 19.88), ('दूसरे', 19.88, 20.18), ('topic', 20.18, 20.56), ('ऐसे', 20.56, 20.76), ('हों,', 20.76, 20.9), ('जिनके', 20.9, 21.3), ('बारे', 21.3, 21.52), ('में', 21.52, 21.6)],('100 OTHER', 'TOPICS', 19.48)),
 (21.6,23.58,[('तुम्हें', 21.62, 21.74), ('थोड़ा', 21.74, 22.0), ('थोड़ा', 22.0, 22.78), ('ज़रूर', 22.78, 23.0), ('पता', 23.0, 23.28), ('हो।', 23.28, 23.58)],('A LITTLE', 'OF EVERYTHING', 21.74)),
 (23.58,26.12,[('तो', 23.6, 24.28), ('T-concept', 24.28, 25.2), ('में', 25.2, 25.26), ('तुम्हारा', 25.26, 25.5), ('knowledge', 25.5, 25.86), ('होना', 25.86, 26.04), ('चाहिए', 26.04, 26.12)],('T-CONCEPT', 'KNOWLEDGE', 24.28)),
 (26.12,27.8,[('कि', 26.14, 26.24), ('तुम्हें', 26.24, 26.5), ('एक', 26.5, 26.68), ('के', 26.68, 26.9), ('बारे', 26.9, 27.04), ('में', 27.04, 27.18), ('depth', 27.18, 27.34), ('में', 27.34, 27.5), ('पता', 27.5, 27.66), ('है,', 27.66, 27.8)],('ONE THING', 'IN DEPTH', 27.18)),
 (27.8,30.52,[('पर', 27.82, 28.2), ('बाकी', 28.2, 28.6), ('सब', 28.6, 29.0), ('में', 29.0, 29.16), ('तुम्हें', 29.16, 29.3), ('थोड़ा', 29.3, 29.68), ('थोड़ा', 29.68, 29.92), ('तो', 29.92, 30.06), ('पता', 30.06, 30.34), ('ही', 30.34, 30.42), ('है,', 30.42, 30.52)],('THE REST', 'A LITTLE', 29.3)),
 (30.52,32.38,[('तभी', 30.56, 31.24), ('तुम', 31.24, 31.4), ('आगे', 31.4, 31.62), ('successful', 31.62, 32.18), ('बनोगे,', 32.18, 32.38)],('ONLY THEN', 'SUCCESS', 31.62)),
 (32.38,35.92,[('क्योंकि', 32.4, 32.88), ('life', 32.88, 33.4), ('में', 33.4, 33.6), ('इतनी', 33.6, 33.96), ('सारी', 33.96, 34.3), ('चीज़ें', 34.3, 34.56), ('इतनी', 34.56, 34.8), ('जल्दी', 34.8, 35.06), ('change', 35.06, 35.34), ('होती', 35.34, 35.5), ('जा', 35.5, 35.68), ('रही', 35.68, 35.82), ('हैं,', 35.82, 35.92)],('CHANGING', 'SO FAST', 35.06)),
 (35.92,38.32,[('कि', 35.94, 36.52), ('तुम्हें', 36.52, 36.74), ('अगर', 36.74, 36.9), ('बाकी', 36.9, 37.24), ('चीज़ों', 37.24, 37.58), ('के', 37.58, 37.68), ('बारे', 37.68, 37.78), ('में', 37.78, 37.88), ('नहीं', 37.88, 38.04), ('पता,', 38.04, 38.32)],('IF YOU', "DON'T KNOW", 37.88)),
 (38.32,39.6,[('तो', 38.34, 38.46), ('तुम', 38.46, 38.62), ('connect', 38.62, 38.88), ('नहीं', 38.88, 39.16), ('कर', 39.16, 39.26), ('पाओगे,', 39.26, 39.6)],("CAN'T", 'CONNECT', 38.62)),
 (39.6,41.56,[('तुम', 39.62, 39.82), ('interesting', 39.82, 40.32), ('इंसान', 40.32, 40.9), ('नहीं', 40.9, 41.1), ('बन', 41.1, 41.22), ('पाओगे,', 41.22, 41.56)],('NOT', 'INTERESTING', 39.82)),
 (41.56,43.86,[('तुम', 41.58, 41.76), ('एक', 41.76, 41.94), ('चीज़', 41.94, 42.32), ('जिसके', 42.32, 42.78), ('बारे', 42.78, 42.94), ('में', 42.94, 43.1), ('तुम्हें', 43.1, 43.26), ('depth', 43.26, 43.4), ('में', 43.4, 43.6), ('पता', 43.6, 43.72), ('है,', 43.72, 43.86)],('THAT', 'ONE THING', 41.94)),
 (43.86,45.5,[('शायद', 43.88, 44.1), ('वो', 44.1, 44.22), ('irrelevant', 44.22, 44.42), ('हो', 44.42, 44.76), ('जाएगी।', 44.76, 45.0)],('MAY BECOME', 'IRRELEVANT', 44.22)),
 (45.5,DUR,[('तो', 45.52, 45.76), ('तुम्हें', 45.76, 45.98), ('ये', 45.98, 46.16), ('करना', 46.16, 46.5), ('बहुत', 46.5, 46.78), ('ज़रूरी', 46.78, 46.86), ('है।', 46.86, 47.1)],('VERY', 'IMPORTANT', 46.5)),
]
HL={"successful","T-concept","knowledge","depth","तह","expert","सौ","topic","थोड़ा","change","connect","interesting","irrelevant","ज़रूरी"}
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
SH=[(7, (0.5, 0.36), 0.95, 0.8), (2, (0.5, 0.45), 0.58, 0.48), (0, (0.56, 0.36), 0.9, 0.75), (4, (0.45, 0.4), 0.6, 0.48), (6, (0.55, 0.4), 0.85, 0.7), (1, (0.46, 0.4), 0.9, 0.75), (3, (0.5, 0.4), 0.85, 0.7), (5, (0.36, 0.38), 0.95, 0.8), (7, (0.5, 0.36), 0.8, 0.95), (2, (0.5, 0.45), 0.48, 0.58), (0, (0.56, 0.36), 0.75, 0.9), (4, (0.45, 0.4), 0.48, 0.6), (6, (0.55, 0.4), 0.7, 0.85), (1, (0.46, 0.4), 0.75, 0.9), (3, (0.5, 0.4), 0.7, 0.85), (5, (0.36, 0.38), 0.8, 0.95), (7, (0.5, 0.36), 0.95, 0.8), (2, (0.5, 0.45), 0.58, 0.48), (0, (0.56, 0.36), 0.9, 0.75), (4, (0.45, 0.4), 0.6, 0.48)]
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
    txt="T-Shaped Knowledge"; tw=d.textlength(txt,font=fHiS)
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
