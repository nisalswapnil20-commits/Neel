import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=30.58; N=int(DUR*FPS)+1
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
 (0.0,2.74,[('The', 0.0, 0.3), ('most', 0.3, 0.58), ('uncomfortable', 0.58, 1.5), ('truth', 1.5, 2.28), ('is', 2.28, 2.6)],('THE HARSH', 'TRUTH', 0.58)),
 (2.74,6.1,[('जिससे', 2.76, 3.64), ('भी', 3.64, 3.88), ('तुम', 3.88, 4.1), ('advice', 4.1, 4.48), ('माँगने', 4.48, 5.0), ('की', 5.0, 5.24), ('कोशिश', 5.24, 5.7), ('कर', 5.7, 5.94), ('रहे', 5.94, 6.04), ('हो,', 6.04, 6.1)],('WHOEVER', 'YOU ASK', 4.1)),
 (6.1,7.96,[('या', 6.1, 6.24), ('जो', 6.24, 6.4), ('भी', 6.4, 6.58), ('तुम', 6.58, 6.76), ('देख', 6.76, 7.0), ('रहे', 7.0, 7.18), ('हो', 7.18, 7.24), ('ना,', 7.24, 7.32), ('तुमसे', 7.32, 7.56), ('आगे', 7.56, 7.78), ('है', 7.78, 7.96)],('AHEAD', 'OF YOU', 7.56)),
 (7.96,10.3,[('या', 7.98, 8.1), ('successful', 8.1, 8.38), ('है,', 8.38, 8.76), ('और', 8.76, 8.82), ('तुम्हें', 8.82, 8.94), ('जिसके', 8.94, 9.16), ('जैसा', 9.16, 9.34), ('बनना', 9.34, 9.64), ('है,', 9.64, 9.9)],('YOU WANT', 'TO BE LIKE', 9.16)),
 (10.3,12.0,[('उसे', 10.34, 10.82), ('भी', 10.82, 11.08), ('कुछ', 11.08, 11.32), ('नहीं', 11.32, 11.62), ('पता', 11.62, 11.78), ('है,', 11.78, 12.0)],('THEY KNOW', 'NOTHING', 11.08)),
 (12.0,14.08,[('वो', 12.0, 12.6), ('तुम्हारे', 12.6, 12.96), ('जितना', 12.96, 13.38), ('ही', 13.38, 13.52), ('clueless', 13.52, 13.88), ('है,', 13.88, 14.08)],('AS CLUELESS', 'AS YOU', 13.52)),
 (14.08,17.66,[('उसे', 14.1, 14.84), ('कुछ', 14.84, 15.24), ('idea', 15.24, 15.58), ('नहीं', 15.58, 15.98), ('है', 15.98, 16.16), ('कि', 16.16, 16.64), ('life', 16.64, 16.82), ('में', 16.82, 17.04), ('क्या', 17.04, 17.18), ('चल', 17.18, 17.44), ('रहा', 17.44, 17.58), ('है,', 17.58, 17.66)],('NO', 'IDEA', 15.24)),
 (17.66,20.5,[('वो', 17.68, 18.08), ('तुम्हें', 18.08, 18.36), ('ज्ञान', 18.36, 18.64), ('दे', 18.64, 18.86), ('रहा', 18.86, 18.96), ('है', 18.96, 19.02), ('सिर्फ', 19.02, 19.28), ('क्योंकि', 19.28, 19.76), ('उसे', 19.76, 19.88), ('देना', 19.88, 20.12), ('पड़', 20.12, 20.36), ('रहा', 20.36, 20.44), ('है।', 20.44, 20.5)],('JUST', 'GIVING GYAAN', 18.36)),
 (20.5,22.46,[('That', 20.52, 20.9), ('is', 20.9, 21.14), ('the', 21.14, 21.3), ('most', 21.3, 21.52), ('uncomfortable', 21.52, 21.96), ('truth.', 21.96, 22.46)],('MOST', 'UNCOMFORTABLE TRUTH', 21.52)),
 (22.46,24.14,[('तुम्हें', 22.48, 22.78), ('तुम्हारी', 22.78, 23.0), ('life', 23.0, 23.2), ('खुद', 23.2, 23.5), ('बनानी', 23.5, 23.84), ('पड़ेगी,', 23.84, 24.14)],('BUILD', 'YOUR OWN LIFE', 23.2)),
 (24.14,27.4,[('no', 24.16, 24.64), ('one', 24.64, 24.9), ('else', 24.9, 25.22), ('will', 25.22, 25.4), ('come', 25.4, 25.6), ('and', 25.6, 25.76), ('hand', 25.76, 26.02), ('it', 26.02, 26.14), ('to', 26.14, 26.32), ('you,', 26.32, 26.46), ('the', 26.46, 26.64), ('success', 26.64, 26.98), ('recipe.', 26.98, 27.4)],('NO SUCCESS', 'RECIPE', 26.64)),
 (27.4,DUR,[("That's", 27.44, 28.3), ('the', 28.3, 28.4), ('truth', 28.4, 28.64), ('that', 28.64, 28.8), ('you', 28.8, 28.9), ('should', 28.9, 29.08), ('know,', 29.08, 29.24), ('every', 29.24, 29.58), ('young', 29.58, 29.82), ('person.', 29.82, 30.3)],('EVERY YOUNG', 'PERSON', 29.24)),
]
HL={"uncomfortable","advice","आगे","successful","नहीं","clueless","idea","ज्ञान","truth.","खुद","success","recipe.","truth","young"}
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
SH=[(6, (0.55, 0.4), 0.85, 0.7), (3, (0.5, 0.4), 0.85, 0.7), (1, (0.46, 0.4), 0.9, 0.75), (7, (0.5, 0.36), 0.95, 0.8), (4, (0.45, 0.4), 0.6, 0.48), (0, (0.56, 0.36), 0.9, 0.75), (5, (0.36, 0.38), 0.95, 0.8), (2, (0.5, 0.45), 0.58, 0.48), (6, (0.55, 0.4), 0.7, 0.85), (3, (0.5, 0.4), 0.7, 0.85), (1, (0.46, 0.4), 0.75, 0.9), (7, (0.5, 0.36), 0.8, 0.95)]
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
    txt="Uncomfortable Truth"; tw=d.textlength(txt,font=fHiS)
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
