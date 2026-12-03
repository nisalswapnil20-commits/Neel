import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=37.97; N=int(DUR*FPS)+1
U="/root/.claude/uploads/cb453c9f-ae83-5c8c-b882-f17b1329f722/"
F="/root/.fonts/"
ORANGE=(255,106,31); CREAM=(245,240,228)
fHi=ImageFont.truetype(F+"TiroDevanagariHindi-Regular.ttf",86)
fHiS=ImageFont.truetype(F+"Hind-SemiBold.ttf",38)
fAnton=ImageFont.truetype(F+"Anton-Regular.ttf",170)
fAntonM=ImageFont.truetype(F+"Anton-Regular.ttf",58)
fAntonS=ImageFont.truetype(F+"Anton-Regular.ttf",44)
fMono=ImageFont.truetype(F+"CourierPrime-Bold.ttf",30)

def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
def back(x):
    x=min(max(x,0),1); c=1.9; return 1+(c+1)*(x-1)**3+c*(x-1)**2

# ---- segments: (start,end,[(word,s,e)], stat)
S=[
 (0.0,3.2,[('लायन', 0.0, 0.4), ('देखा', 0.4, 0.62), ('है?', 0.62, 0.92), ('वो', 0.92, 2.1), ('दिन', 2.1, 2.3), ('भर', 2.3, 2.5), ('सोता', 2.5, 2.82), ('रहता', 2.82, 3.1), ('है', 3.1, 3.2)],('LION', 'SLEEPS ALL DAY', 2.3)),
 (3.2,6.46,[('वो', 3.2, 4.54), ('सिर्फ', 4.54, 4.7), ('उसी', 4.7, 5.0), ('टाइम', 5.0, 5.26), ('उठता', 5.26, 5.62), ('है', 5.62, 5.64), ('जब', 5.64, 5.72), ('वो', 5.72, 5.86), ('भूखा', 5.86, 6.12), ('होता', 6.12, 6.34), ('है', 6.34, 6.46)],('HUNGRY?', 'THEN IT WAKES', 5.86)),
 (6.46,9.12,[('और', 6.46, 7.24), ('फिर', 7.24, 7.36), ('वो', 7.36, 7.48), ('उठता', 7.48, 7.84), ('है', 7.84, 7.92), ('और', 7.92, 8.0), ('वो', 8.0, 8.14), ('ऐसे', 8.14, 8.54), ('हंट', 8.54, 8.74), ('करता', 8.74, 9.04), ('है', 9.04, 9.12)],('HUNT', 'LIKE THIS', 8.54)),
 (9.12,11.2,[('और', 9.12, 9.2), ('जब', 9.2, 9.38), ('तक', 9.38, 9.68), ('हंट', 9.68, 9.84), ('नहीं', 9.84, 10.02), ('करता', 10.02, 10.28), ('है,', 10.28, 10.36), ('काट', 10.36, 10.56), ('के', 10.56, 10.78), ('लेके', 10.78, 11.0), ('नहीं', 11.0, 11.12), ('करता…', 11.12, 11.2)],('UNTIL', 'THE KILL', 10.36)),
 (11.2,12.7,[('तब', 11.2, 11.28), ('तक', 11.28, 11.36), ('वो', 11.36, 11.46), ('rest', 11.46, 11.86), ('नहीं', 11.86, 11.98), ('करता', 11.98, 12.22), ('है', 12.22, 12.5)],('NO REST', 'TILL THEN', 11.46)),
 (12.7,16.45,[('So', 12.8, 13.24), ('I', 13.24, 13.36), ('like', 13.36, 13.64), ('that', 13.64, 13.92), ('philosophy', 13.92, 14.84), ('and', 14.84, 15.36), ('mentality', 15.36, 15.9)],('PHILOSOPHY', '& MENTALITY', 13.92)),
 (16.45,20.35,[('कि', 16.58, 17.02), ('you', 17.02, 17.1), ('rest', 17.1, 17.42), ('the', 17.42, 17.7), ('whole', 17.7, 17.92), ('day,', 17.92, 18.2), ('chill,', 18.2, 18.9), ('सोते', 18.9, 19.52), ('रहो,', 19.52, 19.82), ('आलसी', 19.82, 20.18), ('रहो,', 20.18, 20.35)],('CHILL', 'REST ALL DAY', 18.2)),
 (20.35,21.86,[('let', 20.46, 20.68), ('the', 20.68, 20.84), ('world', 20.84, 21.06), ('think', 21.06, 21.22), ('that', 21.22, 21.38), ("you're", 21.38, 21.5), ('like', 21.5, 21.66), ('this', 21.66, 21.86)],('LET THEM', 'THINK', 20.84)),
 (21.86,25.14,[('But', 21.86, 22.46), ('then', 22.46, 22.7), ('the', 22.7, 22.82), ('moment', 22.82, 23.16), ('you', 23.16, 23.32), ('see', 23.32, 23.64), ('something', 23.64, 24.06), ('that', 24.06, 24.3), ('you', 24.3, 24.44), ('can', 24.44, 24.58), ('kill', 24.58, 24.94), ('it', 24.94, 25.14)],('THE MOMENT', 'YOU SEE IT', 22.82)),
 (25.14,27.78,[('Then', 25.14, 25.84), ('you', 25.84, 25.98), ('go', 25.98, 26.2), ('for', 26.2, 26.42), ('a', 26.42, 26.54), ('hunt', 26.54, 26.76), ('और', 26.76, 26.98), ('तुम', 26.98, 27.16), ('खतम', 27.16, 27.5), ('करके', 27.5, 27.72), ('हो', 27.72, 27.78)],('GO HUNT', 'FINISH IT', 26.54)),
 (27.78,31.98,[('फिर', 27.78, 27.94), ('भले', 27.94, 28.24), ('हज़ार', 28.24, 29.22), ('hyenas', 29.22, 29.72), ('हो', 29.72, 29.96), ('या', 29.96, 30.54), ('सौ', 30.54, 30.9), ('deers', 30.9, 31.6), ('हो', 31.6, 31.98)],('1000 HYENAS?', "DOESN'T MATTER", 29.22)),
 (31.98,33.34,[('या', 31.98, 32.3), ('कोई', 32.3, 32.6), ('भी', 32.6, 32.78), ('हो', 32.78, 32.88), ('बीच', 32.88, 33.12), ('में', 33.12, 33.34)],('WHOEVER', 'IN BETWEEN', 32.3)),
 (33.34,35.5,[('You', 33.34, 33.5), ('will', 33.5, 33.72), ('go', 33.72, 34.0), ('and', 34.0, 34.18), ('get', 34.18, 34.86), ('your', 34.86, 35.2), ('hunt', 35.2, 35.5)],('GET YOUR', 'HUNT', 35.2)),
 (35.5,DUR,[('and', 35.5, 35.66), ('you', 35.66, 35.76), ("won't", 35.76, 36.02), ('come', 36.02, 36.14), ('back', 36.14, 36.38), ('home', 36.38, 36.6), ('until', 36.6, 36.9), ('you', 36.9, 37.08), ('have', 37.08, 37.3), ('one.', 37.3, 37.7)],('NOT WITHOUT', 'ONE', 36.6)),
]
HL={"लायन","सोता","भूखा","हंट","rest","philosophy","mentality","chill,","आलसी","moment","kill","hunt","खतम","हज़ार","hyenas","one."}
def isnum(w): return w in HL

def clusters(w):
    out=[]
    for i,c in enumerate(w):
        if out and (unicodedata.category(c).startswith("M") or (i>0 and w[i-1]=="्") or c=="‍"):
            out[-1]+=c
        else: out.append(c)
    return out

# ---- photos
def load(p): return Image.open(U+p).convert("RGB")
P=[load(x) for x in ["a5bc3029-image.jpg","1e1ec698-image.jpg","b1866777-image.jpg","833b02a9-image.jpg","8d00d382-image.jpg","88c7bc4f-image.png","403dd71e-image.jpg","e3b67a33-image.jpg","ffd182d9-image.jpg"]]
P=[ImageEnhance.Contrast(im).enhance(1.06) for im in P]
# shots: (photo, center(x,y frac), zoom0, zoom1) -- zoom = crop fraction of width
SH=[(5,(.5,.42),.80,.66),(1,(.45,.42),.75,.62),(2,(.5,.38),.90,.72),(3,(.45,.40),.90,.75),(0,(.5,.40),.95,.80),(7,(.5,.42),.90,.75),(4,(.52,.36),.75,.60),(8,(.5,.42),.85,.70),(6,(.5,.40),.90,.75),(2,(.5,.30),.70,.55),(1,(.55,.40),.65,.55),(3,(.45,.30),.70,.58),(0,(.5,.30),.70,.58),(5,(.5,.40),.65,.55)]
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
    txt="शेर वाली Mentality"; tw=d.textlength(txt,font=fHiS)
    x0=60; y0=70-int(30*(1-hp))
    d.rounded_rectangle([x0,y0,x0+tw+60,y0+70],35,fill=(0,0,0,int(140*hp)),outline=ORANGE+(int(255*hp),),width=3)
    d.text((x0+30,y0+8),txt,font=fHiS,fill=CREAM+(int(255*hp),))
    # REC dot + mono label
    if int(t*2)%2==0: d.ellipse([W-205,y0+26,W-187,y0+44],fill=(230,40,40,int(255*hp)))
    d.text((W-175,y0+18),"PODCAST",font=fMono,fill=(255,255,255,int(200*hp)))
    # speaker tag
    sp=ease((t-0.4)/0.7); sx=60-int(80*(1-sp))
    d.rectangle([sx,1150,sx+10,1250],fill=ORANGE+(int(255*sp),))
    d.text((sx+30,1140),"RAJ SHAMANI",font=fAntonM,fill=(255,255,255,int(255*sp)))
    d.text((sx+32,1214),"PODCASTER  •  ENTREPRENEUR",font=fMono,fill=(255,200,170,int(230*sp)))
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
