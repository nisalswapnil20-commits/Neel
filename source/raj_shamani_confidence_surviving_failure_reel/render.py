import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=33.79; N=int(DUR*FPS)+1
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
 (0.0,1.6,[('I', 0.0, 0.08), ('was', 0.08, 0.14), ('reading,', 0.14, 0.48), ('confidence', 0.48, 0.68), ('कहाँ', 0.68, 1.08), ('से', 1.08, 1.2), ('आता', 1.2, 1.38), ('है?', 1.38, 1.6)],('CONFIDENCE', 'WHERE FROM?', 0.48)),
 (1.6,4.1,[('और', 1.62, 1.92), ('बहुत', 1.92, 2.4), ('सोच', 2.4, 2.72), ('रहा', 2.72, 2.82), ('था,', 2.82, 2.9), ('मैं', 2.9, 3.0), ('खुद', 3.0, 3.24), ('के', 3.24, 3.42), ('answers', 3.42, 3.52), ('लिख', 3.52, 3.8), ('रहा', 3.8, 3.96), ('था,', 3.96, 4.1)],('WRITING', 'MY ANSWERS', 3.42)),
 (4.1,7.05,[('कि', 4.1, 4.22), ('confidence', 4.22, 4.5), ('इससे', 4.5, 4.9), ('होता', 4.9, 5.14), ('है,', 5.14, 5.18), ('confidence', 5.18, 5.34), ('इससे', 5.34, 5.72), ('होता', 5.72, 5.92), ('है,', 5.92, 6.12), ('all', 6.12, 6.84), ('of', 6.84, 6.9), ('that,', 6.9, 7.05)],('THIS? THAT?', 'ALL OF THAT', 4.22)),
 (7.05,9.75,[('and', 7.05, 7.16), ('the', 7.16, 7.22), ('reality', 7.22, 7.52), ('is', 7.52, 7.76), ('कि', 7.76, 8.0), ('confidence', 8.0, 8.42), ('ना', 8.42, 8.78), ('success', 8.78, 9.08), ('से', 9.08, 9.44), ('नहीं', 9.44, 9.58), ('आता,', 9.58, 9.75)],('NOT FROM', 'SUCCESS', 8.78)),
 (9.75,12.75,[('confidence', 9.82, 10.54), ('surviving', 10.54, 11.64), ('failure', 11.64, 12.2), ('से', 12.2, 12.54), ('आता', 12.54, 12.66), ('है।', 12.66, 12.75)],('SURVIVING', 'FAILURE', 10.54)),
 (12.75,15.2,[('So', 12.8, 12.98), ('when', 12.98, 13.18), ('you', 13.18, 13.3), ('thought', 13.3, 13.72), ('कि', 13.72, 14.0), ('मैं', 14.0, 14.32), ('अब', 14.32, 14.46), ('खत्म', 14.46, 14.82), ('हो', 14.82, 14.98), ('जाऊँगा,', 14.98, 15.2)],("IT'S OVER", 'YOU THOUGHT', 14.46)),
 (15.2,18.35,[('जब', 15.22, 15.8), ('यहाँ', 15.8, 16.18), ('मैं', 16.18, 16.46), ('fail', 16.46, 16.72), ('हो', 16.72, 16.88), ('जाऊँगा,', 16.88, 17.08), ('almost', 17.08, 17.42), ('I', 17.42, 17.74), ('would', 17.74, 17.86), ('have', 17.86, 17.92), ('lost', 17.92, 18.16), ('it,', 18.16, 18.35)],('ALMOST', 'LOST IT', 17.08)),
 (18.35,20.3,[('and', 18.36, 18.78), ('अगर', 18.78, 18.94), ('तुम', 18.94, 19.1), ('वो', 19.1, 19.24), ('phase', 19.24, 19.42), ('survive', 19.42, 19.72), ('कर', 19.72, 20.0), ('लेते', 20.0, 20.24), ('हो,', 20.24, 20.3)],('SURVIVE', 'THAT PHASE', 19.42)),
 (20.3,21.75,[('वो', 20.34, 20.86), ('add', 20.86, 20.94), ('करता', 20.94, 21.24), ('है', 21.24, 21.34), ('as', 21.34, 21.4), ('a', 21.4, 21.44), ('proof,', 21.44, 21.75)],("IT'S", 'PROOF', 21.44)),
 (21.75,23.75,[('and', 21.9, 22.04), ('then', 22.04, 22.2), ('तुम', 22.2, 22.42), ('जब', 22.42, 22.66), ('next', 22.66, 22.82), ('time', 22.82, 23.04), ('life', 23.04, 23.22), ('में', 23.22, 23.38), ('वापस,', 23.38, 23.75)],('NEXT', 'TIME', 22.66)),
 (23.75,25.25,[('तुम्हें', 23.86, 24.06), ('लग', 24.06, 24.44), ('रहा', 24.44, 24.54), ('होता', 24.54, 24.62), ('है,', 24.62, 24.7), ('कुछ', 24.7, 24.88), ('नहीं', 24.88, 25.0), ('हो', 25.0, 25.08), ('पाएगा,', 25.08, 25.25)],("NOTHING'S", 'HAPPENING', 24.7)),
 (25.25,26.45,[('डर', 25.3, 25.44), ('लग', 25.44, 25.58), ('रहा', 25.58, 25.72), ('हो,', 25.72, 25.76), ('फट', 25.76, 25.98), ('रही', 25.98, 26.1), ('होती', 26.1, 26.18), ('है,', 26.18, 26.45)],('SCARED?', 'NERVOUS?', 25.3)),
 (26.45,29.4,[('तुम', 26.46, 26.5), ('सोचते', 26.5, 26.58), ('हो,', 26.58, 26.7), ('तब', 26.7, 27.54), ('कर', 27.54, 27.66), ('लिया', 27.66, 27.86), ('था,', 27.86, 27.96), ('फिर', 27.96, 28.68), ('हो', 28.68, 28.82), ('जाएगा', 28.82, 29.1), ('सब।', 29.1, 29.4)],('DID IT THEN', 'WILL DO AGAIN', 27.54)),
 (29.4,31.8,[('So', 29.45, 29.72), ('confidence', 29.72, 30.28), ("doesn't", 30.28, 30.54), ('come', 30.54, 30.64), ('from', 30.64, 30.94), ('success,', 30.94, 31.6)],('CONFIDENCE', 'NOT SUCCESS', 29.72)),
 (31.8,DUR,[('it', 31.88, 32.0), ('comes', 32.0, 32.18), ('from', 32.18, 32.26), ('surviving', 32.26, 32.7), ('failure.', 32.7, 33.2)],('SURVIVING', 'FAILURE', 32.26)),
]
HL={"confidence","answers","reality","success","surviving","failure","खत्म","fail","lost","survive","proof,","next","डर","सब।","success,","failure."}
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
SH=[(6, (0.55, 0.4), 0.85, 0.7), (3, (0.5, 0.4), 0.85, 0.7), (0, (0.56, 0.36), 0.9, 0.75), (7, (0.5, 0.36), 0.95, 0.8), (5, (0.36, 0.38), 0.95, 0.8), (1, (0.46, 0.4), 0.9, 0.75), (2, (0.5, 0.45), 0.58, 0.48), (4, (0.45, 0.4), 0.6, 0.48), (6, (0.55, 0.4), 0.7, 0.85), (3, (0.5, 0.4), 0.7, 0.85), (0, (0.56, 0.36), 0.75, 0.9), (7, (0.5, 0.36), 0.8, 0.95), (5, (0.36, 0.38), 0.8, 0.95), (1, (0.46, 0.4), 0.75, 0.9), (2, (0.5, 0.45), 0.48, 0.58)]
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
    txt="Confidence कहाँ से आता है?"; tw=d.textlength(txt,font=fHiS)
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
