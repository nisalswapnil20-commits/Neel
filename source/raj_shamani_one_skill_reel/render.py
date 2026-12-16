import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=36.02; N=int(DUR*FPS)+1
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
 (0.0,2.4,[('तुम', 0.0, 0.14), ('एक', 0.14, 0.38), ('चीज़', 0.38, 0.56), ('पकड़ो', 0.56, 0.94), ('और', 0.94, 1.36), ('उसमें', 1.36, 1.56), ('सबसे', 1.56, 1.78), ('best', 1.78, 2.06), ('बन', 2.06, 2.2), ('लो,', 2.2, 2.4)],('ONE THING', 'BE THE BEST', 0.38)),
 (2.4,6.0,[('और', 2.5, 2.98), ('best', 2.98, 3.3), ('बनने', 3.3, 3.66), ('के', 3.66, 3.82), ('लिए', 3.82, 3.92), ('तुम्हें', 3.92, 4.72), ('कोई', 4.72, 4.82), ('सालों', 4.82, 5.28), ('नहीं', 5.28, 5.5), ('चाहिए,', 5.5, 5.9)],('NO YEARS', 'NEEDED', 4.82)),
 (6.0,9.9,[('best', 6.04, 7.3), ('बनने', 7.3, 7.66), ('के', 7.66, 7.82), ('लिए', 7.82, 7.88), ('तुम्हें', 7.88, 8.66), ('पहला', 8.66, 9.0), ('दिन', 9.0, 9.22), ('चाहिए,', 9.22, 9.7)],('FIRST', 'DAY', 8.66)),
 (9.9,10.7,[('एक', 10.08, 10.5), ('दिन।', 10.5, 10.7)],('ONE', 'DAY', 10.08)),
 (10.7,14.2,[('तुम', 10.78, 11.38), ('अगर', 11.38, 11.58), ('एक', 11.58, 12.06), ('दिन', 12.06, 12.54), ('भी', 12.54, 12.7), ('किसी', 12.7, 12.98), ('एक', 12.98, 13.42), ('field', 13.42, 13.6), ('के', 13.6, 13.9), ('बारे', 13.9, 14.02), ('में,', 14.02, 14.2)],('ONE', 'FIELD', 13.42)),
 (14.2,16.5,[('सुबह', 14.24, 14.98), ('से', 14.98, 15.22), ('लेकर', 15.22, 15.42), ('शाम', 15.42, 15.78), ('तक,', 15.78, 16.02), ('रात', 16.02, 16.38), ('तक,', 16.38, 16.5)],('MORNING', 'TO NIGHT', 14.24)),
 (16.5,19.3,[('दिल', 16.54, 16.76), ('लगाकर', 16.76, 17.46), ('24', 17.46, 17.58), ('घंटे', 17.58, 17.92), ('पढ़', 17.92, 18.26), ('लिया,', 18.26, 18.38), ('उसके', 18.38, 18.62), ('बारे', 18.62, 18.76), ('में', 18.76, 18.84), ('सीख', 18.84, 19.1), ('लिया,', 19.1, 19.3)],('24 HOURS', 'OF STUDY', 17.46)),
 (19.3,23.1,[('तो', 19.34, 20.5), ('तुम', 20.5, 20.72), ('जिन', 20.72, 21.0), ('लोगों', 21.0, 21.3), ('के', 21.3, 21.4), ('साथ', 21.4, 21.72), ('रहते', 21.72, 21.94), ('हो', 21.94, 22.02), ('ना,', 22.02, 22.12), ('उनसे', 22.12, 22.86), ('ज़्यादा', 22.86, 23.1)],('MORE THAN', 'YOUR PEOPLE', 22.86)),
 (23.1,25.0,[('तो', 23.16, 23.3), ('तुमको', 23.3, 23.62), ('उसकी', 23.62, 23.86), ('कुछ', 23.86, 24.12), ('चीज़ें', 24.12, 24.48), ('पता', 24.48, 24.72), ('लग', 24.72, 24.88), ('जाएँगी।', 24.88, 25.0)],("YOU'LL KNOW", 'MORE', 24.48)),
 (25.0,27.7,[('और', 25.08, 26.32), ('शुरुआत', 26.32, 26.8), ('अपने', 26.8, 27.14), ('लोगों', 27.14, 27.48), ('के', 27.48, 27.56), ('साथ।', 27.56, 27.7)],('START', 'WITH YOUR PEOPLE', 26.32)),
 (27.7,32.15,[('तुम', 27.72, 28.76), ('चार', 28.76, 29.14), ('लोगों', 29.14, 29.42), ('में', 29.42, 30.98), ('सबसे', 30.98, 31.3), ('ज़्यादा', 31.3, 31.42), ('knowledgeable', 31.42, 31.86), ('बनोगे,', 31.86, 32.1)],('MOST', 'KNOWLEDGEABLE', 31.42)),
 (32.15,33.75,[('फिर', 32.18, 32.74), ('40', 32.74, 32.94), ('के', 32.94, 33.2), ('सामने', 33.2, 33.44), ('बनोगे,', 33.44, 33.75)],('THEN', '40 PEOPLE', 32.74)),
 (33.75,DUR,[('फिर', 33.78, 33.96), ('400,', 33.96, 34.22), ('फिर', 34.22, 34.56), ('4', 34.56, 34.72), ('लाख,', 34.72, 34.98), ('फिर', 34.98, 35.14), ('4', 35.14, 35.24), ('करोड़।', 35.24, 35.8)],('4 CRORE', 'PEOPLE', 35.14)),
]
HL={"चीज़","best","सालों","पहला","दिन।","field","24","घंटे","ज़्यादा","शुरुआत","knowledgeable","40","400,","लाख,","करोड़।"}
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
SH=[(3, (0.5, 0.4), 0.85, 0.7), (7, (0.5, 0.36), 0.95, 0.8), (1, (0.46, 0.4), 0.9, 0.75), (6, (0.55, 0.4), 0.85, 0.7), (0, (0.56, 0.36), 0.9, 0.75), (5, (0.36, 0.38), 0.95, 0.8), (2, (0.5, 0.45), 0.58, 0.48), (4, (0.45, 0.4), 0.6, 0.48), (3, (0.5, 0.4), 0.7, 0.85), (7, (0.5, 0.36), 0.8, 0.95), (1, (0.46, 0.4), 0.75, 0.9), (6, (0.55, 0.4), 0.7, 0.85), (0, (0.56, 0.36), 0.75, 0.9)]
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
    txt="बस एक Skill पकड़ो"; tw=d.textlength(txt,font=fHiS)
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
