import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=48.24; N=int(DUR*FPS)+1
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
 (0.0,2.95,[('Gen Z', 0.0, 0.44), ('में', 0.44, 0.7), ('एक', 0.7, 0.8), ('चीज़', 0.8, 1.0), ('है', 1.0, 1.12), ('जो', 1.12, 1.24), ('दूसरी', 1.24, 1.46), ('किसी', 1.46, 1.62), ('generation', 1.62, 1.88), ('में', 1.88, 2.22), ('नहीं', 2.22, 2.36), ('है,', 2.36, 2.5)],('GEN Z', 'HAS SOMETHING', 0.1)),
 (2.95,4.35,[('वो', 2.95, 3.02), ('है —', 3.02, 3.12), ('दम।', 3.12, 3.6)],('GUTS', 'GEN Z KA DUM', 3.12)),
 (4.35,7.4,[('हममें', 4.42, 4.86), ('बहुत', 4.86, 5.28), ('दम', 5.28, 5.5), ('है,', 5.5, 5.64), ('हमें', 5.64, 5.8), ('डर', 5.8, 6.02), ('नहीं', 6.02, 6.16), ('लगता।', 6.16, 6.48)],('NO', 'FEAR', 5.8)),
 (7.4,12.9,[('हमें', 7.54, 7.98), ('नहीं', 7.98, 8.22), ('डर', 8.22, 8.44), ('लगता…', 8.44, 9.28), ('हमें', 9.28, 10.26), ('कुछ', 10.26, 10.52), ('लगता', 10.52, 10.92), ('ही', 10.92, 11.06), ('नहीं', 11.06, 11.14), ('है', 11.14, 11.2), ('कि', 11.2, 11.3), ('ये', 11.3, 11.4), ('goal', 11.4, 11.56), ('impossible', 11.56, 11.8), ('है।', 11.8, 12.1)],('IMPOSSIBLE?', 'NOT FOR US', 11.56)),
 (12.9,15.4,[('तभी', 13.0, 13.44), ('हम', 13.44, 13.62), ('सबके', 13.62, 13.98), ('बहुत', 13.98, 14.6), ('ही', 14.6, 14.88), ('बड़े', 14.88, 15.14), ('सपने', 15.14, 15.3), ('हैं।', 15.3, 15.4)],('BIG', 'DREAMS', 14.88)),
 (15.4,19.75,[('हमें', 15.46, 16.3), ('नहीं', 16.3, 16.48), ('लगता', 16.48, 16.72), ('कि', 16.72, 16.98), ('यार', 16.98, 17.28), ('ये', 17.28, 17.72), ('कोई', 17.72, 17.86), ('बड़ा', 17.86, 18.16), ('आदमी', 18.16, 18.3), ('ना,', 18.3, 18.5), ('गलत', 18.5, 18.74), ('कर', 18.74, 18.96), ('रहा', 18.96, 19.0), ('है', 19.0, 19.02), ('तो', 19.02, 19.12), ('इससे', 19.12, 19.2), ('डरना', 19.2, 19.5), ('चाहिए', 19.5, 19.75)],('WRONG', 'IS WRONG', 18.5)),
 (19.75,20.8,[('हम', 19.78, 20.08), ('तो', 20.08, 20.22), ('बोल', 20.22, 20.36), ('देंगे', 20.36, 20.5), ('मुँह पे।', 20.5, 20.78)],('SAY IT', 'TO THEIR FACE', 20.22)),
 (20.8,26.0,[('हमें', 20.8, 21.72), ('लगता', 21.72, 22.12), ('कि', 22.12, 22.32), ('अगर', 22.32, 22.54), ('मेरे', 22.54, 23.4), ('लिए,', 23.4, 23.58), ('मुझे', 23.58, 23.9), ('मेरी', 23.9, 24.32), ('health', 24.32, 24.96), ('की', 24.96, 25.2), ('care', 25.2, 25.46), ('करनी', 25.46, 25.82), ('है,', 25.82, 26.0)],('HEALTH', 'FIRST', 24.32)),
 (26.0,30.3,[('तो', 26.1, 26.86), ('मुझे', 26.86, 27.02), ('आपकी', 27.02, 27.34), ('सुनने', 27.34, 27.74), ('की', 27.74, 27.84), ('ज़रूरत', 27.84, 28.08), ('नहीं —', 28.08, 28.42), ('मुँह पे', 28.42, 28.54), ('बोल', 28.54, 28.7), ('देंगे।', 28.7, 29.0)],('MY HEALTH', 'MY RULES', 26.86)),
 (30.3,37.95,[('हम', 30.3, 30.8), ('लोगों', 30.8, 31.12), ('ने', 31.12, 31.46), ('almost', 31.46, 32.66), ('ये', 32.66, 33.2), ('personality', 33.2, 33.88), ('को', 33.88, 34.06), ('इतना', 34.06, 34.5), ('ज़्यादा', 34.5, 35.28), ('accept', 35.28, 35.98), ('कर', 35.98, 36.16), ('लिया', 36.16, 36.32), ('है,', 36.32, 36.84), ('कि', 36.84, 37.14), ('हम', 37.14, 37.2), ('किसी', 37.2, 37.3), ('से', 37.3, 37.38), ('डरेंगे', 37.38, 37.9), ('नहीं।', 37.9, 38.1)],('FEARLESS', 'PERSONALITY', 37.38)),
 (37.95,40.2,[('कि', 38.2, 38.54), ('sometimes', 38.54, 38.94), ('बहुत', 38.94, 39.22), ('गलत', 39.22, 39.44), ('हो', 39.44, 39.58), ('रहा', 39.58, 39.66), ('है', 39.66, 39.74), ('हमारे', 39.74, 39.88), ('साथ।', 39.88, 40.2)],('BUT…', "SOMETIMES IT'S WRONG", 39.22)),
 (40.2,44.95,[('Like', 40.24, 40.68), ('ये', 40.68, 40.84), ('backfire', 40.84, 41.58), ('हो रहा है,', 41.58, 41.92), ('क्योंकि', 41.92, 42.18), ('हम', 42.18, 42.88), ('realize', 42.88, 43.18), ('भी', 43.18, 43.3), ('नहीं करते', 43.3, 43.54), ('कि', 43.54, 43.72), ('हम', 43.72, 43.8), ('कभी-कभी', 43.8, 44.12), ('ज़्यादा', 44.12, 44.54), ('कर जाते हैं।', 44.54, 44.9)],('BACKFIRE', 'WE OVERDO IT', 40.84)),
 (44.95,DUR,[('तो', 44.98, 45.52), ('हमारी', 45.52, 45.68), ('advantage', 45.68, 46.3), ('ये', 46.3, 46.5), ('है', 46.5, 46.6), ('कि', 46.6, 46.74), ('हम', 46.74, 46.88), ('में', 46.88, 46.98), ('बहुत', 46.98, 47.22), ('दम', 47.22, 47.36), ('है।', 47.36, 47.6)],('GEN Z', 'HAS GUTS', 47.22)),
]
HL={"Gen Z","generation","दम।","दम","डर","impossible","बड़े","सपने","गलत","मुँह पे।","मुँह पे","health","care","personality","accept","डरेंगे","backfire","realize","ज़्यादा","advantage"}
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
P=[load(x) for x in ["088c7bc4f-image.png"[1:],"8d00d382-image.jpg","403dd71e-image.jpg","a9d26409-image.jpg","ffd182d9-image.jpg","e3b67a33-image.jpg","084fc966-image.png","4a11528e-image.jpg","bd6101de-image.jpg"]]
P=[ImageEnhance.Contrast(im).enhance(1.06) for im in P]
# shots: (photo, center(x,y frac), zoom0, zoom1) -- zoom = crop fraction of width
SH=[(5,(.5,.45),1.0,.85),(0,(.47,.42),1.0,.72),(1,(.5,.40),.92,.75),(2,(.5,.40),.95,.80),(4,(.48,.45),.85,.68),(3,(.55,.5),.62,.75),(0,(.44,.35),.60,.50),(2,(.5,.33),.68,.56),(5,(.5,.38),.72,.60),(1,(.52,.36),.70,.58),(4,(.45,.42),.65,.55),(3,(.5,.45),.80,.62),(0,(.5,.45),.80,1.0)]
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
    txt="Gen Z का असली दम"; tw=d.textlength(txt,font=fHiS)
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
