import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=45.84; N=int(DUR*FPS)+1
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
 (0.0,2.94,[('बहुत', 0.0, 0.44), ('लड़कियों', 0.44, 0.78), ('को', 0.78, 0.86), ('problem', 0.86, 1.12), ('होती', 1.12, 1.34), ('है', 1.34, 1.44), ('कि', 1.44, 1.54), ('लड़के', 1.54, 1.94), ('express', 1.94, 2.1), ('नहीं', 2.1, 2.48), ('करते', 2.48, 2.7), ('प्यार।', 2.7, 2.94)],('EXPRESS?', "BOYS DON'T?", 1.94)),
 (2.94,5.4,[('I', 2.94, 3.56), ('feel', 3.56, 3.92), ('wrong.', 3.92, 4.3)],('WRONG', 'I FEEL', 3.92)),
 (5.4,8.04,[('लड़के', 5.58, 6.06), ('बहुत', 6.06, 6.54), ('evidently', 6.54, 7.4), ('दिखा', 7.4, 7.72), ('देते', 7.72, 7.94), ('हैं,', 7.94, 8.04)],('EVIDENTLY', 'THEY SHOW IT', 6.54)),
 (8.04,9.16,[('उनके', 8.04, 8.22), ('दिखाने', 8.22, 8.52), ('का', 8.52, 8.64), ('तरीका', 8.64, 8.86), ('अलग', 8.86, 9.0), ('है।', 9.0, 9.16)],('DIFFERENT', 'WAY OF LOVE', 8.86)),
 (9.16,10.96,[('जब', 9.16, 9.48), ('तुम', 9.48, 9.66), ('अपने', 9.66, 9.92), ('लड़के', 9.92, 10.22), ('के', 10.22, 10.4), ('साथ', 10.4, 10.46), ('जाती', 10.46, 10.7), ('हो', 10.7, 10.82), ('ना,', 10.82, 10.96)],('WITH', 'YOUR BOY', 9.92)),
 (10.96,13.62,[('तो', 10.96, 11.36), ('जो', 11.36, 11.48), ('तुम्हें', 11.48, 11.72), ('एक', 11.72, 11.78), ('psychological', 11.78, 12.14), ('safety', 12.14, 12.78), ('मिलती', 12.78, 13.16), ('है', 13.16, 13.28), ('ना,', 13.28, 13.5)],('SAFETY', 'PSYCHOLOGICAL', 12.14)),
 (13.62,16.1,[('कि', 13.62, 13.72), ('ये', 13.72, 13.88), ('खड़ा', 13.88, 14.18), ('है', 14.18, 14.26), ('साथ', 14.26, 14.44), ('में,', 14.44, 14.58), ('तो', 14.58, 14.62), ('कुछ', 14.62, 14.82), ('नहीं', 14.82, 15.04), ('होगा।', 15.04, 15.3)],("HE'S THERE", 'NOTHING WILL HAPPEN', 13.88)),
 (16.1,17.5,[('वो', 16.28, 16.72), ('मेहनत', 16.72, 17.16), ('करके,', 17.16, 17.5)],('HARD WORK', 'IS HOW HE SHOWS', 16.72)),
 (17.5,19.88,[('वो', 17.5, 17.8), ('किसी', 17.8, 18.04), ('ना', 18.04, 18.2), ('किसी', 18.2, 18.34), ('तरह', 18.34, 18.44), ('subtly', 18.44, 18.78), ('दिखाने', 18.78, 19.16), ('की', 19.16, 19.3), ('कोशिश', 19.3, 19.5), ('करता', 19.5, 19.8), ('है।', 19.8, 19.88)],('SUBTLY', 'HE TRIES', 18.44)),
 (19.88,22.44,[('और', 19.88, 20.66), ('अगर', 20.66, 20.8), ('उसने', 20.8, 21.02), ('ये', 21.02, 21.18), ('तुमको', 21.18, 21.44), ('believe', 21.44, 21.72), ('करा', 21.72, 22.06), ('दिया', 22.06, 22.28), ('है', 22.28, 22.44)],('BELIEVE', 'HE MADE YOU', 21.44)),
 (22.44,23.72,[('कि', 22.44, 22.6), ('तुम', 22.6, 22.72), ('उसके', 22.72, 22.94), ('साथ', 22.94, 23.02), ('protected', 23.02, 23.26), ('हो,', 23.26, 23.6)],('PROTECTED', 'WITH HIM', 23.02)),
 (23.72,26.2,[('तुम', 23.72, 24.4), ('उसके', 24.4, 24.66), ('साथ', 24.66, 24.98), ('कुछ', 24.98, 25.38), ('भी', 25.38, 25.56), ('बोल', 25.56, 25.76), ('सकती', 25.76, 26.1), ('हो,', 26.1, 26.2)],('SAY', 'ANYTHING', 25.56)),
 (26.2,29.0,[('तुम', 26.28, 26.82), ('उसके', 26.82, 27.06), ('साथ', 27.06, 27.4), ('कुछ', 27.4, 27.9), ('भी', 27.9, 28.16), ('बेवकूफ़ियाँ', 28.16, 28.58), ('कर', 28.58, 28.76), ('सकती', 28.76, 28.9), ('हो,', 28.9, 29.0)],('FOOLISH?', "IT'S OKAY", 28.16)),
 (29.0,30.92,[('और', 29.02, 29.1), ('ये', 29.1, 29.18), ('संभाल', 29.18, 29.52), ('लेगा,', 29.52, 29.76), ('और', 29.76, 29.92), ('हर', 29.92, 30.06), ('चीज़', 30.06, 30.22), ('sort', 30.22, 30.48), ('कर', 30.48, 30.74), ('लेगा।', 30.74, 30.92)],("HE'LL", 'HANDLE IT', 29.18)),
 (30.92,32.14,[('और', 30.92, 31.04), ('जब', 31.04, 31.12), ('वो', 31.12, 31.24), ('sort', 31.24, 31.48), ('करता', 31.48, 31.78), ('है', 31.78, 31.88), ('चीज़ें', 31.88, 32.04), ('ना,', 32.04, 32.14)],('SORTS IT', 'OUT', 31.24)),
 (32.14,33.56,[('वो', 32.18, 32.7), ('उसकी', 32.7, 32.84), ('love', 32.84, 33.04), ('language', 33.04, 33.36), ('है।', 33.36, 33.56)],('LOVE', 'LANGUAGE', 32.84)),
 (33.56,35.24,[('ये', 33.56, 33.98), ('जो', 33.98, 34.1), ('psychological', 34.1, 34.44), ('safety,', 34.44, 35.0)],('SAFETY', 'IN HIS PRESENCE', 34.44)),
 (35.24,37.24,[('जो', 35.24, 35.6), ('तुम्हें', 35.6, 35.8), ('दूसरे', 35.8, 36.1), ('लड़कों', 36.1, 36.4), ('को', 36.4, 36.48), ('देखते', 36.48, 36.78), ('लगता', 36.78, 37.12), ('है', 37.12, 37.24)],('OTHER BOYS', 'FEEL UNSAFE', 35.8)),
 (37.24,38.74,[('कि', 37.24, 37.34), ('यार', 37.34, 37.5), ('ये', 37.5, 37.64), ('लोग', 37.64, 37.74), ('सब', 37.74, 37.94), ('मेरे', 37.94, 38.12), ('को', 38.12, 38.14), ('hurt', 38.14, 38.3), ('कर', 38.3, 38.48), ('देंगे,', 38.48, 38.74)],('HURT', 'ME?', 38.14)),
 (38.74,40.63,[('और', 38.74, 38.92), ('एक', 38.92, 39.14), ('नहीं…', 39.14, 39.33), ('ये', 39.33, 39.91), ('खड़ा', 39.91, 40.17), ('है', 40.17, 40.27), ('मेरे', 40.27, 40.49), ('लिए।', 40.49, 40.63)],('HE STANDS', 'FOR ME', 39.91)),
 (40.63,42.45,[('ये', 40.63, 40.93), ('जो', 40.93, 41.15), ('feeling', 41.15, 41.85), ('जगाई', 41.85, 42.27), ('है', 42.27, 42.39), ('ना,', 42.39, 42.45)],('THIS', 'FEELING', 41.15)),
 (42.45,43.85,[('वो', 42.45, 42.65), ('इतने', 42.65, 42.79), ('साल', 42.79, 43.05), ('से', 43.05, 43.23), ('उसने', 43.23, 43.35), ('काम', 43.35, 43.61), ('करके,', 43.61, 43.85)],('YEARS', 'OF WORK', 42.79)),
 (43.85,44.93,[('वो', 43.91, 44.03), ('उसका', 44.03, 44.13), ('expression', 44.13, 44.41), ('of', 44.41, 44.67), ('love', 44.67, 44.83), ('है।', 44.83, 44.93)],('EXPRESSION', 'OF LOVE', 44.13)),
 (44.93,DUR,[('तब', 44.93, 45.07), ('ही', 45.07, 45.19), ('तुमको', 45.19, 45.39), ('feeling', 45.39, 45.57), ('आई।', 45.57, 45.8)],("THAT'S WHEN", 'YOU FEEL IT', 45.39)),
]
HL={"problem","express","प्यार।","wrong.","evidently","अलग","psychological","safety","खड़ा","मेहनत","subtly","believe","protected","कुछ","sort","love","language","hurt","feeling","expression"}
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
SH=[(5, (0.5, 0.42), 0.8, 0.66), (1, (0.45, 0.42), 0.75, 0.62), (2, (0.5, 0.38), 0.9, 0.72), (3, (0.45, 0.4), 0.9, 0.75), (0, (0.5, 0.4), 0.95, 0.8), (7, (0.5, 0.42), 0.9, 0.75), (4, (0.52, 0.36), 0.75, 0.6), (8, (0.5, 0.42), 0.85, 0.7), (6, (0.5, 0.4), 0.9, 0.75), (5, (0.5, 0.42), 0.66, 0.8), (1, (0.45, 0.42), 0.62, 0.75), (2, (0.5, 0.38), 0.72, 0.9), (3, (0.45, 0.4), 0.75, 0.9), (0, (0.5, 0.4), 0.8, 0.95), (7, (0.5, 0.42), 0.75, 0.9), (4, (0.52, 0.36), 0.6, 0.75), (8, (0.5, 0.42), 0.7, 0.85), (6, (0.5, 0.4), 0.75, 0.9), (5, (0.5, 0.42), 0.8, 0.66), (1, (0.45, 0.42), 0.75, 0.62), (2, (0.5, 0.38), 0.9, 0.72), (3, (0.45, 0.4), 0.9, 0.75), (0, (0.5, 0.4), 0.95, 0.8), (7, (0.5, 0.42), 0.9, 0.75)]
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
    txt="लड़कों की Love Language"; tw=d.textlength(txt,font=fHiS)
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
