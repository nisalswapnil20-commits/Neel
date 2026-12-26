import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=43.05; N=int(DUR*FPS)+1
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
 (0.0,2.4,[('तुम', 0.0, 0.74), ('आज', 0.74, 1.26), ('जिस', 1.26, 1.64), ('भी', 1.64, 1.82), ('जगह', 1.82, 2.04), ('पे', 2.04, 2.26), ('हो,', 2.26, 2.4)],('WHEREVER', 'YOU ARE', 0.74)),
 (2.4,4.4,[('क्या', 2.4, 3.4), ('तुम', 3.4, 3.6), ('happy', 3.6, 4.16), ('हो?', 4.16, 4.4)],('ARE YOU', 'HAPPY?', 3.6)),
 (4.4,7.02,[('अगर', 4.46, 5.32), ('तुम', 5.32, 5.54), ('happy', 5.54, 5.9), ('हो,', 5.9, 6.26), ('तुम्हें', 6.26, 6.56), ('लगता', 6.56, 6.84), ('है', 6.84, 6.92), ('कि', 6.92, 7.02)],("IF YOU'RE", 'HAPPY', 5.54)),
 (7.02,9.68,[('यही', 7.04, 7.28), ('वो', 7.28, 7.38), ('जगह', 7.38, 7.5), ('है', 7.5, 7.56), ('जहाँ', 7.56, 7.76), ('मैं', 7.76, 7.9), ('deserve', 7.9, 8.18), ('करता', 8.18, 8.54), ('हूँ,', 8.54, 8.64), ('मुझे', 8.64, 8.8), ('इतना', 8.8, 9.04), ('ही', 9.04, 9.24), ('पहुँचना', 9.24, 9.6), ('है,', 9.6, 9.68)],('I DESERVE', 'THIS PLACE', 7.9)),
 (9.68,11.15,[('तो', 9.7, 10.3), ('ये', 10.3, 10.4), ('point', 10.4, 10.58), ('skip', 10.58, 10.8), ('कर', 10.8, 11.04), ('दो।', 11.04, 11.15)],('SKIP', 'THIS POINT', 10.58)),
 (11.15,13.05,[('पर', 11.18, 12.08), ('तुम्हें', 12.08, 12.32), ('लगता', 12.32, 12.6), ('है', 12.6, 12.76), ('कि', 12.76, 12.94), ('यार', 12.94, 13.05)],('BUT IF', 'YOU THINK', 12.08)),
 (13.05,14.92,[('वो', 13.08, 13.34), ('ये', 13.34, 13.48), ('जगह', 13.48, 13.76), ('नहीं', 13.76, 14.06), ('है', 14.06, 14.18), ('जहाँ', 14.18, 14.32), ('तुम्हें', 14.32, 14.54), ('पहुँचना', 14.54, 14.8), ('है,', 14.8, 14.92)],('NOT', 'THIS PLACE', 13.76)),
 (14.92,16.55,[('तुम', 14.94, 15.14), ('इससे', 15.14, 15.38), ('बहुत', 15.38, 15.8), ('आगे', 15.8, 16.0), ('जा', 16.0, 16.16), ('सकते', 16.16, 16.46), ('हो,', 16.46, 16.55)],('YOU CAN', 'GO FURTHER', 15.8)),
 (16.55,18.6,[('तो', 16.6, 17.4), ('ये', 17.4, 17.54), ('point', 17.54, 17.92), ('तुम्हारे', 17.92, 18.22), ('लिए', 18.22, 18.4), ('है।', 18.4, 18.6)],('THIS POINT', 'IS FOR YOU', 17.54)),
 (18.6,21.65,[('तो', 19.08, 19.74), ('जहाँ', 19.74, 19.96), ('तुम्हें', 19.96, 20.16), ('पहुँचना', 20.16, 20.6), ('है,', 20.6, 21.0)],('WHERE YOU', 'WANT TO BE', 19.74)),
 (21.65,23.1,[('आज', 21.72, 22.14), ('तुम', 22.14, 22.36), ('नहीं', 22.36, 22.62), ('पहुँच', 22.62, 22.86), ('पाए,', 22.86, 23.1)],("COULDN'T", 'REACH TODAY', 22.36)),
 (23.1,25.9,[('तो', 23.14, 23.94), ('आज', 23.94, 24.14), ('रात', 24.14, 24.3), ('को', 24.3, 24.56), ('बैठो', 24.56, 25.22), ('और', 25.22, 25.6)],('SIT DOWN', 'TONIGHT', 24.14)),
 (25.9,27.4,[('एक', 26.04, 26.2), ('question', 26.2, 26.46), ('पूछो:', 26.46, 27.0)],('ASK ONE', 'QUESTION', 26.2)),
 (27.4,31.2,[('where', 27.46, 28.1), ('do', 28.1, 28.5), ('I', 28.5, 28.68), ('need', 28.68, 28.98), ('to', 28.98, 29.2), ('reach?', 29.2, 29.5), ('मुझे', 29.5, 30.08), ('कहाँ', 30.08, 30.52), ('पहुँचना', 30.52, 31.06), ('है?', 31.06, 31.2)],('WHERE', 'DO I NEED TO REACH?', 28.1)),
 (31.2,33.6,[('क्या', 31.28, 32.0), ('ऐसा', 32.0, 32.26), ('है', 32.26, 32.38), ('जो', 32.38, 32.46), ('मुझे', 32.46, 32.6), ('achieve', 32.6, 32.96), ('करना', 32.96, 33.54), ('है,', 33.54, 33.6)],('WHAT TO', 'ACHIEVE?', 32.6)),
 (33.6,37.25,[('and', 33.64, 34.5), ('उसके', 34.5, 35.24), ('लिए', 35.24, 35.48), ('मुझे', 35.48, 36.12), ('क्या', 36.12, 36.38), ('करना', 36.38, 36.92), ('होगा', 36.92, 37.25)],('WHAT MUST', 'I DO?', 36.12)),
 (37.25,38.7,[('जो', 37.32, 37.66), ('आज', 37.66, 37.88), ('मैंने', 37.88, 38.16), ('नहीं', 38.16, 38.52), ('किया?', 38.52, 38.7)],('NOT DONE', 'TODAY', 38.16)),
 (38.7,40.85,[('मैं', 38.76, 39.4), ('ये', 39.4, 39.5), ('खुद', 39.5, 39.7), ('से', 39.7, 39.84), ('रोज़', 39.84, 40.16), ('पूछता', 40.16, 40.56), ('हूँ,', 40.56, 40.85)],('I ASK', 'EVERY DAY', 39.84)),
 (40.85,DUR,[('और', 40.9, 41.32), ('तुम', 41.32, 41.46), ('भी', 41.46, 41.6), ('खुद', 41.6, 41.76), ('से', 41.76, 41.88), ('रोज़', 41.88, 42.08), ('पूछना', 42.08, 42.36), ('start', 42.36, 42.68), ('करो।', 42.68, 42.95)],('START', 'ASKING', 42.36)),
]
HL={"happy","deserve","skip","नहीं","आगे","point","रात","question","reach?","achieve","क्या","रोज़","start"}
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
SH=[(4, (0.45, 0.4), 0.6, 0.48), (0, (0.56, 0.36), 0.9, 0.75), (6, (0.55, 0.4), 0.85, 0.7), (2, (0.5, 0.45), 0.58, 0.48), (5, (0.36, 0.38), 0.95, 0.8), (7, (0.5, 0.36), 0.95, 0.8), (3, (0.5, 0.4), 0.85, 0.7), (1, (0.46, 0.4), 0.9, 0.75), (4, (0.45, 0.4), 0.48, 0.6), (0, (0.56, 0.36), 0.75, 0.9), (6, (0.55, 0.4), 0.7, 0.85), (2, (0.5, 0.45), 0.48, 0.58), (5, (0.36, 0.38), 0.8, 0.95), (7, (0.5, 0.36), 0.8, 0.95), (3, (0.5, 0.4), 0.7, 0.85), (1, (0.46, 0.4), 0.75, 0.9), (4, (0.45, 0.4), 0.6, 0.48), (0, (0.56, 0.36), 0.9, 0.75), (6, (0.55, 0.4), 0.85, 0.7)]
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
    txt="रोज़ ये सवाल पूछो"; tw=d.textlength(txt,font=fHiS)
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
