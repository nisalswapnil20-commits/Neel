import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=37.08; N=int(DUR*FPS)+1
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
 (0.0,3.9,[('अगर', 0.08, 0.28), ('ये', 0.28, 0.86), ('तीन', 0.86, 1.18), ('questions', 1.18, 1.66), ('के', 1.66, 1.92), ('answer', 1.92, 2.02), ('नहीं', 2.02, 2.34), ('पता', 2.34, 2.46), ('ना', 2.46, 2.6), ('तुम्हें,', 2.6, 2.78), ('as', 2.78, 2.88), ('a', 2.88, 2.92), ('इंसान,', 2.92, 3.3)],('3 QUESTIONS', 'AS A HUMAN', 0.86)),
 (3.9,5.24,[('तो', 3.95, 4.14), ('तुम', 4.14, 4.26), ('life', 4.26, 4.48), ('में', 4.48, 4.64), ('कुछ', 4.64, 4.82), ('भी', 4.82, 4.96), ('कर', 4.96, 5.1), ('लो,', 5.1, 5.24)],('NO MATTER', 'WHAT YOU DO', 4.64)),
 (5.24,7.3,[('तुम', 5.24, 5.36), ('ज़्यादा', 5.36, 5.62), ('successful', 5.62, 5.86), ('बन', 5.86, 6.1), ('ही', 6.1, 6.26), ('नहीं', 6.26, 6.44), ('पाओगे।', 6.44, 6.8)],('NOT', 'SUCCESSFUL', 5.62)),
 (7.3,10.5,[('सबसे', 7.44, 7.88), ('पहला,', 7.88, 8.18), ('कि', 8.18, 8.48), ('तुम्हें', 8.48, 8.7), ('चाहिए', 8.7, 9.18), ('क्या', 9.18, 9.42), ('life', 9.42, 9.62), ('में?', 9.62, 10.0)],('QUESTION 1', 'WHAT DO YOU WANT?', 7.88)),
 (10.5,12.68,[('क्योंकि', 10.64, 11.08), ('तुम्हें', 11.08, 11.34), ('अगर', 11.34, 11.38), ('ये', 11.38, 11.58), ('नहीं', 11.58, 11.78), ('पता', 11.78, 11.96), ('कि', 11.96, 12.08), ('तुम्हें', 12.08, 12.24), ('क्या', 12.24, 12.4), ('चाहिए,', 12.4, 12.68)],("DON'T KNOW?", 'WHAT YOU WANT', 11.58)),
 (12.68,14.86,[('तो', 12.68, 13.06), ('रोज़', 13.06, 13.58), ('सुबह', 13.58, 13.8), ('तो', 13.8, 13.88), ('उठोगे,', 13.88, 14.24), ('मेहनत', 14.24, 14.56), ('करोगे,', 14.56, 14.86)],('HARD WORK', 'EVERY MORNING', 14.24)),
 (14.86,16.6,[('दौड़-भाग', 14.86, 15.24), ('करते', 15.24, 15.58), ('रहोगे,', 15.58, 15.82), ('directionless,', 15.82, 16.5)],('NO', 'DIRECTION', 15.82)),
 (16.6,18.32,[('पता', 16.72, 16.86), ('ही', 16.86, 17.04), ('नहीं', 17.04, 17.2), ('क्या', 17.2, 17.36), ('चल', 17.36, 17.58), ('रहा', 17.58, 17.72), ('है,', 17.72, 17.8), ('क्या', 17.8, 17.86), ('नहीं', 17.86, 18.02), ('चल', 18.02, 18.18), ('रहा', 18.18, 18.3), ('है,', 18.3, 18.32)],('CONFUSED', 'ALL THE TIME', 17.2)),
 (18.32,20.5,[('और', 18.32, 18.42), ('unfulfilled', 18.42, 18.92), ('ही', 18.92, 19.06), ('रहोगे,', 19.06, 19.18), ('कुछ', 19.18, 19.42), ('भी', 19.42, 19.52), ('कर', 19.52, 19.62), ('लोगे।', 19.62, 20.0)],('UNFULFILLED', 'ALWAYS', 18.42)),
 (20.5,24.9,[('Second', 20.5, 21.2), ('is,', 21.2, 21.46), ('जो', 21.46, 22.42), ('मुझे', 22.42, 22.64), ('चाहिए,', 22.64, 23.06), ('उसको', 23.06, 23.6)],('QUESTION 2', 'HOW BADLY?', 20.5)),
 (24.9,27.3,[('कितनी', 24.98, 25.78), ('बुरी', 25.78, 26.16), ('तरह', 26.16, 26.38), ('से', 26.38, 26.52), ('मैं', 26.52, 26.64), ('पाना', 26.64, 26.78), ('चाहता', 26.78, 27.06), ('हूँ?', 27.06, 27.3)],('HOW BADLY', 'DO YOU WANT IT?', 25.78)),
 (27.3,28.88,[('And', 27.3, 27.6), ('third', 27.6, 27.96), ('and', 27.96, 28.18), ('the', 28.18, 28.26), ('most', 28.26, 28.54), ('important,', 28.54, 28.88)],('QUESTION 3', 'MOST IMPORTANT', 27.6)),
 (28.88,30.8,[('कि', 28.88, 29.72), ('ये', 29.72, 29.86), ('जो', 29.86, 29.94), ('चीज़', 29.94, 30.22), ('मुझे', 30.22, 30.46), ('चाहिए,', 30.46, 30.8)],('THIS THING', 'YOU WANT', 29.94)),
 (30.8,34.2,[('इसके', 30.8, 32.46), ('लिए', 32.46, 32.66), ('मैं', 32.66, 32.78), ('कितना', 32.78, 33.12), ('suffer', 33.12, 33.6), ('करने', 33.6, 33.82), ('के', 33.82, 34.04), ('लिए,', 34.04, 34.2)],('SUFFER', 'HOW MUCH?', 33.12)),
 (34.2,DUR,[('क्या-क्या', 34.2, 35.34), ('sacrifice', 35.34, 35.86), ('करने', 35.86, 36.12), ('के', 36.12, 36.28), ('लिए', 36.28, 36.5), ('तैयार', 36.5, 36.75), ('हूँ?', 36.75, 36.95)],('SACRIFICE', 'ARE YOU READY?', 35.34)),
]
HL={"तीन","questions","successful","पहला,","चाहिए","मेहनत","directionless,","unfulfilled","Second","बुरी","third","important,","suffer","sacrifice"}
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
SH=[(5, (0.5, 0.42), 0.8, 0.66), (1, (0.45, 0.42), 0.75, 0.62), (2, (0.5, 0.38), 0.9, 0.72), (3, (0.45, 0.4), 0.9, 0.75), (0, (0.5, 0.4), 0.95, 0.8), (7, (0.5, 0.42), 0.9, 0.75), (4, (0.52, 0.36), 0.75, 0.6), (8, (0.5, 0.42), 0.85, 0.7), (6, (0.5, 0.4), 0.9, 0.75), (5, (0.5, 0.42), 0.66, 0.8), (1, (0.45, 0.42), 0.62, 0.75), (2, (0.5, 0.38), 0.72, 0.9), (3, (0.45, 0.4), 0.75, 0.9), (0, (0.5, 0.4), 0.8, 0.95), (7, (0.5, 0.42), 0.75, 0.9)]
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
    txt="3 Questions for Success"; tw=d.textlength(txt,font=fHiS)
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
