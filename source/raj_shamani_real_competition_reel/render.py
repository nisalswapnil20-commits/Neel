import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=30.01; N=int(DUR*FPS)+1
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
 (0.0,2.49,[('Topper', 0.33, 0.97), ('of', 0.97, 1.07), ('your', 1.07, 1.21), ('class', 1.21, 1.55), ("isn't", 1.55, 1.97), ('your', 1.97, 2.07), ('competition.', 2.07, 2.45)],('TOPPER?', 'NOT YOUR RIVAL', 0.33)),
 (2.49,5.43,[('Your', 2.49, 3.09), ('neighbor', 3.09, 3.41), ('who', 3.41, 3.61), ('bought', 3.61, 3.79), ('a', 3.79, 3.91), ('new', 3.91, 4.03), ('car', 4.03, 4.35), ("isn't", 4.35, 4.87), ('your', 4.87, 4.99), ('competition.', 4.99, 5.35)],('NEW CAR?', 'NOT YOUR RIVAL', 4.03)),
 (5.43,9.05,[('Sharma', 5.43, 6.15), ('जी', 6.15, 6.29), ('का', 6.29, 6.47), ('बेटा', 6.47, 6.73), ('who', 6.73, 6.91), ('got', 6.91, 7.07), ('into', 7.07, 7.31), ('IIT', 7.31, 7.77), ("isn't", 7.77, 8.49), ('your', 8.49, 8.63), ('competition.', 8.63, 9.0)],('IIT?', 'SHARMA JI KA BETA', 7.31)),
 (9.05,10.77,[('Your', 9.05, 9.41), ('friend', 9.41, 9.77), ('जिसकी', 9.77, 10.03), ('startup', 10.03, 10.33), ('को', 10.33, 10.51), ('funding', 10.51, 10.77)],('FUNDING?', 'FOR HIS STARTUP', 10.51)),
 (10.77,12.33,[('मिल', 10.77, 11.07), ('गई', 11.07, 11.29), ("isn't", 11.29, 11.83), ('your', 11.83, 11.95), ('competition.', 11.95, 12.3)],('STILL NOT', 'YOUR RIVAL', 11.29)),
 (12.33,15.39,[('Your', 12.33, 12.89), ('cousin', 12.89, 13.23), ('who', 13.23, 13.39), ('bought', 13.39, 13.59), ('a', 13.59, 13.71), ('new', 13.71, 13.83), ('house', 13.83, 14.21), ("isn't", 14.21, 14.91), ('your', 14.91, 15.03), ('competition.', 15.03, 15.35)],('NEW HOUSE?', 'NOT YOUR RIVAL', 13.83)),
 (15.39,17.99,[('Your', 15.39, 15.97), ('competition', 15.97, 16.47), ("isn't", 16.47, 17.21), ('other', 17.21, 17.53), ('people.', 17.53, 17.95)],('NOT', 'OTHER PEOPLE', 16.47)),
 (17.99,21.39,[('Your', 17.99, 18.77), ('competition', 18.77, 19.25), ('is', 19.25, 19.67), ('your', 19.67, 19.81), ('laziness,', 19.81, 20.59), ('your', 20.59, 20.87), ('ego,', 20.87, 21.25)],('LAZINESS', '& EGO', 19.81)),
 (21.39,22.71,[('the', 21.39, 21.49), ('unhealthy', 21.49, 21.81), ('food', 21.81, 22.19), ("you're", 22.19, 22.37), ('eating,', 22.37, 22.71)],('JUNK FOOD', "YOU'RE EATING", 21.49)),
 (22.71,23.79,[('the', 22.71, 22.79), ('knowledge', 22.79, 23.11), ("you're", 23.11, 23.35), ('not', 23.35, 23.41), ('consuming.', 23.41, 23.75)],('KNOWLEDGE', 'NOT CONSUMED', 22.79)),
 (23.79,25.47,[('You', 23.79, 24.47), ('are', 24.47, 24.81), ('your', 24.81, 25.01), ('competition.', 25.01, 25.45)],('YOU', 'ARE THE RIVAL', 24.47)),
 (25.47,28.05,[('You', 25.47, 26.11), ('have', 26.11, 26.25), ('to', 26.25, 26.33), ('compete', 26.33, 26.71), ('with', 26.71, 26.93), ('yourself', 26.93, 27.19), ('on', 27.19, 27.49), ('daily', 27.49, 27.71), ('basis', 27.71, 28.05)],('COMPETE', 'WITH YOURSELF', 26.33)),
 (28.05,DUR,[('to', 28.13, 28.39), ('become', 28.39, 28.61), ('a', 28.61, 28.75), ('better', 28.75, 28.99), ('version', 28.99, 29.23), ('of', 29.23, 29.41), ('yourself.', 29.41, 29.75)],('BETTER', 'VERSION OF YOU', 28.75)),
]
HL={"Topper","car","IIT","funding","house","competition.","other","people.","laziness,","ego,","unhealthy","knowledge","You","compete","yourself","better","yourself."}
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
SH=[(0,(.5,.40),.95,.80),(1,(.45,.42),.75,.62),(5,(.5,.42),.80,.66),(2,(.5,.38),.90,.72),(3,(.45,.30),.70,.58),(3,(.45,.40),.90,.75),(7,(.5,.42),.90,.75),(4,(.52,.36),.75,.60),(8,(.5,.42),.85,.70),(0,(.5,.30),.70,.58),(6,(.5,.40),.90,.75),(2,(.5,.30),.70,.55),(1,(.55,.40),.65,.55)]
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
    txt="असली Competition कौन?"; tw=d.textlength(txt,font=fHiS)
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
