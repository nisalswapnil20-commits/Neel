import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=56.90; N=int(DUR*FPS)+1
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
 (0.0,2.3,[('A', 0.0, 0.16), ('harsh', 0.16, 0.46), ('truth', 0.46, 0.86), ('you', 0.86, 1.12), ('need', 1.12, 1.5), ('to', 1.5, 1.72), ('hear', 1.72, 1.98), ('is', 1.98, 2.3)],('HARSH', 'TRUTH', 0.16)),
 (2.3,5.85,[('that', 2.32, 2.52), ('you', 2.52, 2.76), ('will', 2.76, 2.98), ('never', 2.98, 3.4), ('outgrow', 3.4, 4.06), ('the', 4.06, 4.22), ('room', 4.22, 4.54), ('you', 4.54, 4.9), ('refuse', 4.9, 5.12), ('to', 5.12, 5.52), ('leave.', 5.52, 5.85)],('OUTGROW', 'THE ROOM', 3.4)),
 (5.85,8.9,[('You', 5.88, 6.06), ('can', 6.06, 6.2), ('have', 6.2, 6.46), ('the', 6.46, 6.58), ('best', 6.58, 6.92), ('goals,', 6.92, 7.32), ('the', 7.32, 7.42), ('best', 7.42, 7.66), ('plans,', 7.66, 8.12), ('the', 8.12, 8.22), ('biggest', 8.22, 8.52), ('dreams,', 8.52, 8.9)],('BIG', 'DREAMS', 8.22)),
 (8.9,12.3,[('but', 8.94, 9.08), ('if', 9.08, 9.24), ('every', 9.24, 9.62), ('person', 9.62, 10.1), ('around', 10.1, 10.36), ('you', 10.36, 10.58), ('is', 10.58, 10.72), ('average,', 10.72, 11.36), ('you', 11.36, 11.5), ('will', 11.5, 11.64), ('become', 11.64, 11.86), ('average.', 11.86, 12.3)],('AVERAGE', 'CIRCLE', 10.72)),
 (12.3,14.6,[("It's", 12.38, 12.66), ('just', 12.66, 12.86), ('how', 12.86, 13.08), ('your', 13.08, 13.26), ('brain', 13.26, 13.76), ('is', 13.76, 14.04), ('designed.', 14.04, 14.5)],('YOUR', 'BRAIN', 13.26)),
 (14.6,17.75,[('It', 14.72, 14.9), ('adjusts', 14.9, 15.68), ('to', 15.68, 15.84), ('whatever', 15.84, 16.22), ('it', 16.22, 16.56), ('sees', 16.56, 16.8), ('every', 16.8, 17.32), ('day.', 17.32, 17.7)],('IT', 'ADJUSTS', 14.9)),
 (17.75,19.7,[('If', 17.82, 18.02), ('every', 18.02, 18.32), ('conversation', 18.32, 18.9), ('around', 18.9, 19.28), ('you', 19.28, 19.46), ('is', 19.46, 19.56), ('about', 19.56, 19.7)],('EVERY', 'CONVERSATION', 18.32)),
 (19.7,21.5,[('gossip,', 19.74, 20.34), ('about', 20.34, 20.52), ('other', 20.52, 20.88), ("people's", 20.88, 21.24), ('life,', 21.24, 21.5)],('GOSSIP', "OTHERS' LIVES", 19.74)),
 (21.5,24.9,[('about', 21.6, 21.76), ('what', 21.76, 22.26), ('happened', 22.26, 22.92), ('on', 22.92, 23.12), ('the', 23.12, 23.2), ('weekend,', 23.2, 23.76), ('that', 23.76, 23.96), ('becomes', 23.96, 24.28), ('your', 24.28, 24.46), ('standard.', 24.46, 24.9)],('YOUR', 'STANDARD', 24.46)),
 (24.9,26.7,[('Your', 25.0, 25.12), ('brain', 25.12, 25.4), ('stops', 25.4, 25.64), ('thinking', 25.64, 26.2), ('bigger', 26.2, 26.7)],('STOPS', 'THINKING BIG', 25.4)),
 (26.7,29.25,[('because', 26.74, 27.12), ('nothing', 27.12, 27.52), ('around', 27.52, 28.1), ('it', 28.1, 28.4), ('demands', 28.4, 28.84), ('bigger.', 28.84, 29.2)],('NOTHING', 'DEMANDS BIGGER', 27.12)),
 (29.25,30.7,[("You're", 29.32, 29.6), ('the', 29.6, 29.7), ('most', 29.7, 29.9), ('ambitious', 29.9, 30.32), ('person', 30.32, 30.7)],('MOST', 'AMBITIOUS', 29.9)),
 (30.7,32.5,[('in', 30.76, 30.94), ('a', 30.94, 31.0), ('room', 31.0, 31.22), ('where', 31.22, 31.44), ("nobody's", 31.44, 31.9), ('building', 31.9, 32.08), ('anything.', 32.08, 32.5)],("NOBODY'S", 'BUILDING', 31.44)),
 (32.5,34.85,[('And', 32.58, 32.74), ('that', 32.74, 33.0), ('feels', 33.0, 33.34), ('good,', 33.34, 33.88), ('but', 33.88, 34.08), ("it's", 34.08, 34.3), ('a', 34.3, 34.32), ('trap.', 34.32, 34.8)],("IT'S A", 'TRAP', 34.32)),
 (34.85,37.85,[('Because', 34.9, 35.12), ('the', 35.12, 35.28), ('moment', 35.28, 35.72), ("you're", 35.72, 36.16), ('the', 36.16, 36.24), ('most', 36.24, 36.6), ('driven', 36.6, 36.94), ('person', 36.94, 37.38), ('in', 37.38, 37.56), ('the', 37.56, 37.66), ('room,', 37.66, 37.85)],('MOST', 'DRIVEN', 36.6)),
 (37.85,38.7,[("you'll", 37.98, 38.12), ('stop', 38.12, 38.38), ('growing.', 38.38, 38.7)],('STOP', 'GROWING', 38.12)),
 (38.7,40.85,[("There's", 38.82, 39.0), ('nobody', 39.0, 39.44), ('to', 39.44, 40.08), ('pull', 40.08, 40.38), ('you', 40.38, 40.54), ('up.', 40.54, 40.85)],('NOBODY TO', 'PULL YOU UP', 40.08)),
 (40.85,43.6,[('Nobody', 40.88, 41.28), ('to', 41.28, 41.58), ('make', 41.58, 41.82), ('you', 41.82, 41.94), ('feel', 41.94, 42.24), ('like', 42.24, 42.42), ("you're", 42.42, 42.56), ('not', 42.56, 42.74), ('doing', 42.74, 42.94), ('enough.', 42.94, 43.4)],('NOT', 'ENOUGH', 42.94)),
 (43.6,47.15,[('Nobody', 43.74, 44.18), ('whose', 44.18, 44.5), ('life', 44.5, 44.8), ('makes', 44.8, 45.3), ('you', 45.3, 45.5), ('think,', 45.5, 45.86), ('I', 45.86, 46.1), ('need', 46.1, 46.28), ('to', 46.28, 46.42), ('move', 46.42, 46.54), ('faster.', 46.54, 47.0)],('MOVE', 'FASTER', 46.42)),
 (47.15,48.05,[('Change', 47.22, 47.66), ('the', 47.66, 47.84), ('room.', 47.84, 48.05)],('CHANGE', 'THE ROOM', 47.22)),
 (48.05,50.0,[('It', 48.1, 48.3), ('will', 48.3, 48.4), ('be', 48.4, 48.56), ('hard', 48.56, 48.92), ('because', 48.92, 49.44), ('the', 49.44, 49.6), ('room', 49.6, 49.9), ('is', 49.9, 50.0)],('IT WILL BE', 'HARD', 48.56)),
 (50.0,52.0,[('your', 50.06, 50.22), ('friends,', 50.22, 50.66), ('your', 50.66, 50.8), ('circle,', 50.8, 51.28), ('your', 51.28, 51.38), ('comfort.', 51.38, 51.9)],('FRIENDS', 'CIRCLE, COMFORT', 50.22)),
 (52.0,54.35,[('But', 52.1, 52.26), ('your', 52.26, 52.38), ('future', 52.38, 52.82), ("doesn't", 52.82, 53.24), ('live', 53.24, 53.5), ('where', 53.5, 53.64), ("you're", 53.64, 53.76), ('comfortable.', 53.76, 54.3)],('YOUR', 'FUTURE', 52.38)),
 (54.35,DUR,[('It', 54.46, 54.66), ('lives', 54.66, 55.1), ('where', 55.1, 55.62), ("you're", 55.62, 55.78), ('challenged.', 55.78, 56.4)],('BE', 'CHALLENGED', 55.78)),
]
HL={"harsh","truth","outgrow","room","dreams,","average,","average.","brain","gossip,","standard.","bigger.","ambitious","trap.","growing.","up.","enough.","faster.","Change","room.","hard","future","comfortable.","challenged."}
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
SH=[(1, (0.46, 0.4), 0.9, 0.75), (0, (0.56, 0.36), 0.9, 0.75), (3, (0.5, 0.4), 0.85, 0.7), (7, (0.5, 0.36), 0.95, 0.8), (2, (0.5, 0.45), 0.58, 0.48), (6, (0.55, 0.4), 0.85, 0.7), (5, (0.36, 0.38), 0.95, 0.8), (4, (0.45, 0.4), 0.6, 0.48), (1, (0.46, 0.4), 0.75, 0.9), (0, (0.56, 0.36), 0.75, 0.9), (3, (0.5, 0.4), 0.7, 0.85), (7, (0.5, 0.36), 0.8, 0.95), (2, (0.5, 0.45), 0.48, 0.58), (6, (0.55, 0.4), 0.7, 0.85), (5, (0.36, 0.38), 0.8, 0.95), (4, (0.45, 0.4), 0.48, 0.6), (1, (0.46, 0.4), 0.9, 0.75), (0, (0.56, 0.36), 0.9, 0.75), (3, (0.5, 0.4), 0.85, 0.7), (7, (0.5, 0.36), 0.95, 0.8), (2, (0.5, 0.45), 0.58, 0.48), (6, (0.55, 0.4), 0.85, 0.7), (5, (0.36, 0.38), 0.95, 0.8), (4, (0.45, 0.4), 0.6, 0.48)]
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
    txt="Change The Room"; tw=d.textlength(txt,font=fHiS)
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
