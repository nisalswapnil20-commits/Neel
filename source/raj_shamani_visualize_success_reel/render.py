import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=58.73; N=int(DUR*FPS)+1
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
 (0.0,1.9,[('Every', 0.0, 0.74), ('night', 0.74, 1.0), ('before', 1.0, 1.18), ('you', 1.18, 1.4), ('go', 1.4, 1.48), ('to', 1.48, 1.62), ('bed,', 1.62, 1.9)],('EVERY', 'NIGHT', 0.0)),
 (1.9,4.5,[('आप', 1.92, 2.44), ('सोने', 2.44, 2.74), ('से', 2.74, 2.88), ('पहले', 2.88, 3.12), ('ना,', 3.12, 3.28), ('एक', 3.28, 4.02), ('time', 4.02, 4.28), ('बस', 4.28, 4.5)],('BEFORE', 'SLEEP', 2.44)),
 (4.5,7.4,[('सोचो', 5.36, 5.74), ('कि', 5.74, 6.0), ('एक', 6.0, 6.5), ('image', 6.5, 7.14), ('सोच,', 7.14, 7.4)],('IMAGINE', 'ONE IMAGE', 6.5)),
 (7.4,10.3,[('कि', 7.46, 8.56), ('तू', 8.56, 8.68), ('ultra', 8.68, 9.2), ('successful', 9.2, 9.92), ('हो', 9.92, 10.14), ('गया,', 10.14, 10.3)],('ULTRA', 'SUCCESSFUL', 8.68)),
 (10.3,11.95,[('और', 10.32, 10.54), ('दुनिया', 10.54, 10.88), ('में', 10.88, 11.04), ('सब', 11.04, 11.24), ('मिल', 11.24, 11.46), ('गया', 11.46, 11.74), ('तुझे,', 11.74, 11.95)],('GOT', 'EVERYTHING', 11.04)),
 (11.95,15.3,[('वो', 11.98, 12.72), ('image', 12.72, 13.0), ('क्या', 13.0, 13.28), ('आ', 13.28, 13.46), ('रही', 13.46, 13.54), ('है?', 13.54, 14.1), ('क्या', 14.1, 14.3), ('है', 14.3, 14.46), ('वो', 14.46, 14.6), ('एक', 14.6, 14.76), ('image?', 14.76, 15.3)],("WHAT'S", 'THAT IMAGE?', 12.72)),
 (15.3,17.9,[('क्या', 15.36, 15.7), ('है', 15.7, 15.8), ('कि', 15.8, 15.98), ('तेरे', 15.98, 16.2), ('लिए', 16.2, 16.34), ('ultra', 16.34, 16.58), ('successful', 16.58, 17.1), ('image', 17.1, 17.32), ('क्या', 17.32, 17.6), ('है?', 17.6, 17.9)],('YOUR IMAGE', 'OF SUCCESS', 16.34)),
 (17.9,19.85,[('कि', 18.14, 18.26), ('हज़ारों', 18.26, 18.66), ('करोड़ों', 18.66, 19.1), ('तेरे', 19.1, 19.32), ('पास', 19.32, 19.4), ('पैसे', 19.4, 19.78), ('हैं,', 19.78, 19.85)],('CRORES', 'OF MONEY', 18.66)),
 (19.85,21.7,[('और', 19.9, 20.0), ('तू', 20.0, 20.14), ('कुछ', 20.14, 20.3), ('बोलता', 20.3, 20.62), ('है', 20.62, 20.7), ('तो', 20.7, 20.8), ('stock', 20.8, 21.02), ('market', 21.02, 21.36), ('change,', 21.36, 21.7)],('STOCK', 'MARKET MOVES', 20.8)),
 (21.7,23.1,[('like,', 21.74, 21.92), ('what', 21.92, 22.12), ('is', 22.12, 22.42), ('that', 22.42, 22.6), ('image?', 22.6, 23.0)],("WHAT'S", 'THAT IMAGE?', 22.6)),
 (23.1,26.25,[('It', 23.14, 23.64), ('can', 23.64, 23.84), ('be', 23.84, 24.06), ('कि', 24.06, 24.36), ('तू', 24.36, 24.5), ('बस', 24.5, 24.78), ('अपने', 24.78, 25.06), ('चार', 25.06, 25.44), ('दोस्तों', 25.44, 26.06), ('के', 26.06, 26.2), ('साथ,', 26.2, 26.25)],('4', 'FRIENDS', 25.06)),
 (26.25,27.2,[('family', 26.26, 26.56), ('साथ', 26.56, 26.68), ('हँस', 26.68, 26.82), ('रहा', 26.82, 27.0), ('है,', 27.0, 27.2)],('FAMILY', 'LAUGHING', 26.26)),
 (27.2,28.85,[('It', 27.22, 27.4), ('can', 27.4, 27.55), ('be', 27.55, 27.7), ('बहुत', 27.7, 28.06), ('सारा', 28.06, 28.46), ('पैसा,', 28.46, 28.85)],('LOTS OF', 'MONEY', 28.06)),
 (28.85,31.0,[('it', 28.88, 29.4), ('can', 29.4, 29.58), ('be', 29.58, 29.76), ('कि', 29.76, 29.94), ('तेरा', 29.94, 30.1), ('impact', 30.1, 30.28), ('बहुत', 30.28, 30.68), ('strong,', 30.68, 31.0)],('STRONG', 'IMPACT', 30.1)),
 (31.0,32.15,[('it', 31.02, 31.1), ('can', 31.1, 31.22), ('be', 31.22, 31.34), ('teaching,', 31.34, 31.82), ('whatever.', 31.82, 32.1)],('TEACHING', 'WHATEVER', 31.34)),
 (32.15,34.3,[('Just', 32.42, 32.76), ('think', 32.76, 33.02), ('about', 33.02, 33.3), ('that', 33.3, 33.46), ('image.', 33.46, 33.9)],('THINK', 'ABOUT THAT IMAGE', 32.76)),
 (34.3,38.1,[('And', 34.44, 34.84), ('रोज़', 34.84, 35.5), ('बस', 35.5, 35.64), ('वो', 35.64, 35.92), ('सोच', 35.92, 36.48), ('के,', 36.48, 36.66), ('visualize', 36.66, 36.84), ('करके', 36.84, 37.58), ('ही', 37.58, 37.92), ('सो,', 37.92, 38.1)],('VISUALIZE', 'EVERY NIGHT', 36.66)),
 (38.1,41.5,[('and', 38.16, 38.6), ('see', 38.6, 39.56), ('where', 39.56, 39.82), ('it', 39.82, 39.96), ('guides', 39.96, 40.2), ('you.', 40.2, 40.6)],('SEE WHERE', 'IT GUIDES YOU', 39.96)),
 (41.5,44.25,[('And', 41.62, 42.18), ('that', 42.18, 42.54), ('is', 42.54, 42.82), ('the', 42.82, 43.0), ('most', 43.0, 43.32), ('powerful', 43.32, 43.78), ('exercise', 43.78, 44.2)],('POWERFUL', 'EXERCISE', 43.32)),
 (44.25,45.9,[('जो', 44.26, 44.92), ('आप', 44.92, 45.12), ('use', 45.12, 45.26), ('कर', 45.26, 45.48), ('सकते', 45.48, 45.78), ('हो,', 45.78, 45.9)],('YOU CAN', 'USE IT', 45.12)),
 (45.9,48.1,[('वो', 45.9, 46.04), ('visualization,', 46.04, 46.9), ('मुझे', 46.9, 47.12), ('लगता', 47.12, 47.32), ('है,', 47.32, 47.42), ('सबसे', 47.42, 47.62), ('best', 47.62, 47.94), ('है,', 47.94, 48.1)],('VISUALIZATION', 'IS THE BEST', 46.04)),
 (48.1,50.45,[('क्योंकि', 48.1, 48.4), ('automatically', 48.4, 49.22), ('सपने', 49.22, 49.86), ('आएँगे,', 49.86, 50.4)],('DREAMS', 'AUTOMATICALLY', 49.22)),
 (50.45,54.75,[('और', 50.5, 51.44), ('अगले', 51.44, 52.8), ('दिन', 52.8, 53.0), ('सुबह,', 53.0, 53.3), ('पता', 53.3, 53.7), ('नहीं', 53.7, 53.84), ('कि', 53.84, 53.98), ('आपका', 53.98, 54.26), ('ऐसा', 54.26, 54.38), ('idea', 54.38, 54.68), ('है', 54.68, 54.75)],('NEXT', 'MORNING', 51.44)),
 (54.75,DUR,[('कि', 54.76, 54.86), ('उसी', 54.86, 55.14), ('direction', 55.14, 55.7), ('में,', 55.7, 56.04), ('knowingly', 56.04, 56.56), ('unknowingly,', 56.56, 56.96), ('वो', 56.96, 57.72), ('decision', 57.72, 58.18), ('होगा।', 58.18, 58.6)],('SAME', 'DIRECTION', 55.14)),
]
HL={"night","सोने","image","ultra","successful","सब","image?","करोड़ों","stock","market","चार","family","पैसा,","impact","teaching,","visualize","guides","powerful","exercise","visualization,","best","सपने","सुबह,","direction","decision"}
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
SH=[(7, (0.5, 0.36), 0.95, 0.8), (1, (0.46, 0.4), 0.9, 0.75), (6, (0.55, 0.4), 0.85, 0.7), (3, (0.5, 0.4), 0.85, 0.7), (0, (0.56, 0.36), 0.9, 0.75), (2, (0.5, 0.45), 0.58, 0.48), (5, (0.36, 0.38), 0.95, 0.8), (4, (0.45, 0.4), 0.6, 0.48), (7, (0.5, 0.36), 0.8, 0.95), (1, (0.46, 0.4), 0.75, 0.9), (6, (0.55, 0.4), 0.7, 0.85), (3, (0.5, 0.4), 0.7, 0.85), (0, (0.56, 0.36), 0.75, 0.9), (2, (0.5, 0.45), 0.48, 0.58), (5, (0.36, 0.38), 0.8, 0.95), (4, (0.45, 0.4), 0.48, 0.6), (7, (0.5, 0.36), 0.95, 0.8), (1, (0.46, 0.4), 0.9, 0.75), (6, (0.55, 0.4), 0.85, 0.7), (3, (0.5, 0.4), 0.85, 0.7), (0, (0.56, 0.36), 0.9, 0.75), (2, (0.5, 0.45), 0.58, 0.48), (5, (0.36, 0.38), 0.95, 0.8), (4, (0.45, 0.4), 0.6, 0.48)]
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
    txt="Visualize Your Success"; tw=d.textlength(txt,font=fHiS)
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
