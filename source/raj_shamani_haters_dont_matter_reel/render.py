import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=27.86; N=int(DUR*FPS)+1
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
 (0.0,3.55,[('मुझे', 0.0, 0.28), ('genuinely', 0.28, 0.74), ('किसी', 0.74, 1.6), ('चीज़', 1.6, 1.88), ('से,', 1.88, 2.16), ('किसी', 2.16, 2.52), ('के', 2.52, 2.72), ('negative', 2.72, 2.92), ('comment', 2.92, 3.42), ('से,', 3.42, 3.55)],('NEGATIVE', 'COMMENTS', 2.72)),
 (3.55,5.1,[('किसी', 3.64, 3.82), ('की', 3.82, 3.98), ('गाली', 3.98, 4.18), ('से', 4.18, 4.34), ('कभी', 4.34, 4.46), ('फ़र्क', 4.46, 4.8), ('नहीं', 4.8, 4.98), ('पड़ा,', 4.98, 5.1)],('NEVER', 'AFFECTED ME', 4.46)),
 (5.1,6.02,[('कभी', 5.14, 5.64), ('नहीं', 5.64, 5.8), ('पड़ा।', 5.8, 6.02)],('NEVER', 'EVER', 5.14)),
 (6.02,8.76,[('शायद', 6.04, 6.66), ('इसलिए', 6.66, 7.24), ('क्योंकि', 7.24, 7.46), ('बचपन', 7.46, 7.76), ('से', 7.76, 7.96), ('मेरी', 7.96, 8.1), ('मम्मी', 8.1, 8.38), ('बोलती', 8.38, 8.68), ('थी', 8.68, 8.76)],('MY MOM', 'USED TO SAY', 8.1)),
 (8.76,10.5,[('मेरा', 8.78, 8.96), ('बेटा', 8.96, 9.18), ('तो', 9.18, 9.34), ('राजा', 9.34, 9.52), ('बेटा', 9.52, 9.76), ('है,', 9.76, 9.88), ('सबसे', 9.88, 10.12), ('best', 10.12, 10.35), ('है।', 10.35, 10.5)],('MY SON', 'IS THE KING', 9.34)),
 (10.5,12.92,[('तो', 10.52, 10.96), ('मैंने', 10.96, 11.12), ('वो', 11.12, 11.22), ('बात', 11.22, 11.4), ('मान', 11.4, 11.62), ('ली', 11.62, 11.78), ('और', 11.78, 11.9), ('मुझे', 11.9, 12.0), ('लगता', 12.0, 12.28), ('है', 12.28, 12.4), ('कि', 12.4, 12.46), ('वो', 12.46, 12.54), ('सही', 12.54, 12.8), ('है।', 12.8, 12.92)],('SHE IS', 'RIGHT', 12.54)),
 (12.92,15.38,[('मैं', 12.94, 13.46), ('दूसरों', 13.46, 14.02), ('की', 14.02, 14.18), ('बात', 14.18, 14.46), ('को', 14.46, 14.68), ('value', 14.68, 15.02), ('नहीं', 15.02, 15.18), ('करता,', 15.18, 15.38)],("I DON'T", 'VALUE IT', 14.68)),
 (15.38,17.78,[('वो', 15.4, 15.74), ('उसकी', 15.74, 16.04), ('life', 16.04, 16.32), ('में', 16.32, 16.48), ('कुछ', 16.48, 16.58), ('खराब', 16.58, 16.9), ('चल', 16.9, 17.02), ('रहा', 17.02, 17.12), ('है', 17.12, 17.18), ('इसलिए', 17.18, 17.46), ('बोल', 17.46, 17.62), ('रहा', 17.62, 17.72), ('है,', 17.72, 17.8)],('HIS LIFE', 'IS GOING WRONG', 16.04)),
 (17.78,19.48,[('मैं', 17.8, 17.92), ('important', 17.92, 18.4), ('हूँ', 18.4, 18.48), ('ही', 18.48, 18.64), ('नहीं', 18.64, 18.78), ('उस', 18.78, 18.9), ('इंसान', 18.9, 19.16), ('के', 19.16, 19.36), ('लिए,', 19.36, 19.48)],('NOT', 'IMPORTANT', 17.92)),
 (19.48,21.42,[('वो', 19.5, 19.56), ('मेरी', 19.56, 19.74), ('जगह', 19.74, 19.96), ('कोई', 19.96, 20.24), ('भी', 20.24, 20.44), ('होता,', 20.44, 20.68), ('उसे', 20.68, 20.78), ('भी', 20.78, 20.9), ('गाली', 20.9, 21.04), ('दे', 21.04, 21.22), ('रहा', 21.22, 21.34), ('होता,', 21.34, 21.42)],('ANYONE', 'IN MY PLACE', 19.96)),
 (21.42,22.76,[('तो', 21.44, 21.64), ('मैं', 21.64, 21.76), ('उसकी', 21.76, 21.98), ('बात', 21.98, 22.18), ('क्यों', 22.18, 22.42), ('सुनूँ', 22.42, 22.62), ('यार?', 22.62, 22.76)],('WHY', 'LISTEN?', 22.18)),
 (22.76,24.04,[('बेचारे', 22.78, 23.1), ('का', 23.1, 23.26), ('दिन', 23.26, 23.4), ('खराब', 23.4, 23.72), ('चल', 23.72, 23.88), ('रहा', 23.88, 24.0), ('है,', 24.0, 24.04)],('HIS DAY', 'IS BAD', 23.4)),
 (24.04,25.64,[('उसकी', 24.06, 24.22), ('life', 24.22, 24.44), ('इतनी', 24.44, 24.66), ('struggle', 24.66, 25.0), ('भरी', 25.0, 25.2), ('चल', 25.2, 25.44), ('रही', 25.44, 25.58), ('है,', 25.58, 25.64)],('FULL OF', 'STRUGGLE', 24.66)),
 (25.64,DUR,[('उसके', 25.66, 25.86), ('struggle', 25.86, 26.26), ('मेरे', 26.26, 26.48), ('सर', 26.48, 26.7), ('पर', 26.7, 26.84), ('लेने', 26.84, 26.89), ('का', 26.89, 26.96), ('क्या', 26.96, 27.14), ('मतलब', 27.14, 27.54), ('है?', 27.54, 27.8)],('NOT MY', 'STRUGGLE', 25.86)),
]
HL={"negative","comment","गाली","फ़र्क","कभी","मम्मी","राजा","सही","value","खराब","important","क्यों","struggle","सर"}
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
SH=[(5, (0.36, 0.38), 0.95, 0.8), (1, (0.46, 0.4), 0.9, 0.75), (7, (0.5, 0.36), 0.95, 0.8), (3, (0.5, 0.4), 0.85, 0.7), (0, (0.56, 0.36), 0.9, 0.75), (4, (0.45, 0.4), 0.6, 0.48), (6, (0.55, 0.4), 0.85, 0.7), (2, (0.5, 0.45), 0.58, 0.48), (5, (0.36, 0.38), 0.8, 0.95), (1, (0.46, 0.4), 0.75, 0.9), (7, (0.5, 0.36), 0.8, 0.95), (3, (0.5, 0.4), 0.7, 0.85), (0, (0.56, 0.36), 0.75, 0.9), (4, (0.45, 0.4), 0.48, 0.6)]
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
    txt="Haters की परवाह नहीं"; tw=d.textlength(txt,font=fHiS)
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
