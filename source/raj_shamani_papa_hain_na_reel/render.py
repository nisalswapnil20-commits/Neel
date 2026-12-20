import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=34.54; N=int(DUR*FPS)+1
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
 (0.0,1.15,[('जब', 0.0, 0.22), ('तक', 0.22, 0.36), ('पापा', 0.36, 0.7), ('हैं', 0.7, 1.0), ('ना,', 1.0, 1.15)],('AS LONG AS', 'DAD IS AROUND', 0.36)),
 (1.15,4.95,[('एक', 1.18, 2.04), ('back', 2.04, 3.04), ('of', 3.04, 3.26), ('the', 3.26, 3.36), ('mind', 3.36, 3.58), ('है', 3.58, 3.76), ('कि', 3.76, 3.88), ('कुछ', 3.88, 4.3), ('भी', 4.3, 4.5), ('हो', 4.5, 4.6), ('जाएगा,', 4.6, 4.95)],('BACK OF', 'THE MIND', 3.36)),
 (4.95,6.95,[('वो', 4.96, 5.38), ('हैं,', 5.38, 5.62), ('तो', 5.62, 5.76), ('संभाल', 5.76, 6.06), ('लेंगे,', 6.06, 6.42), ('बिल्कुल', 6.42, 6.78), ('है,', 6.78, 6.95)],('HE WILL', 'HANDLE IT', 5.76)),
 (6.95,9.5,[('and', 6.98, 7.5), ('zero', 7.5, 8.76), ('relation', 8.76, 9.14), ('with', 9.14, 9.5)],('ZERO', 'RELATION', 7.5)),
 (9.5,12.05,[('कि', 9.54, 9.78), ('वो', 9.78, 9.9), ('कितने', 9.9, 10.22), ('पैसे', 10.22, 10.48), ('कमाते', 10.48, 10.88), ('हैं,', 10.88, 11.04), ('या', 11.04, 11.12), ('वो', 11.12, 11.22), ('कितने', 11.22, 11.46), ('powerful', 11.46, 11.74), ('हैं,', 11.74, 12.05)],('HOW MUCH', 'MONEY', 10.22)),
 (12.05,14.25,[('और', 12.08, 12.14), ('वो', 12.14, 12.34), ('कौन', 12.34, 12.62), ('हैं,', 12.62, 12.82), ('या', 12.82, 12.9), ('किसके', 12.9, 13.14), ('साथ', 13.14, 13.4), ('रहते', 13.4, 13.62), ('हैं,', 13.62, 13.72), ('nothing,', 13.72, 14.25)],('NOTHING', 'ELSE MATTERS', 13.72)),
 (14.25,17.3,[('पापा', 14.32, 14.56), ('हैं', 14.56, 14.66), ('ना,', 14.66, 14.72), ('देख', 14.72, 14.88), ('लेंगे,', 14.88, 15.2), ('कुछ', 15.2, 15.96), ('भी', 15.96, 16.16), ('होगा,', 16.16, 16.52), ('संभाल', 16.52, 17.1), ('लेंगे,', 17.1, 17.3)],('PAPA', 'WILL SEE', 14.32)),
 (17.3,20.0,[('लेकिन', 17.3, 17.62), ('ये', 17.62, 17.76), ('thought', 17.76, 18.12), ('and', 18.12, 18.52), ('ये', 18.52, 18.84), ('मुझे', 18.84, 19.12), ('shake', 19.12, 19.4), ('कर', 19.4, 19.58), ('देता', 19.58, 19.82), ('है', 19.82, 19.88), ('कि', 19.88, 20.0)],('THIS THOUGHT', 'SHAKES ME', 19.12)),
 (20.0,22.1,[('I', 20.08, 20.46), ('know,', 20.46, 20.66), ('मैं', 20.66, 21.16), ('कितना', 21.16, 21.54), ('भी', 21.54, 21.64), ('लड़', 21.64, 21.96), ('लूँ,', 21.96, 22.1)],('NO MATTER', 'HOW MUCH I FIGHT', 21.64)),
 (22.1,24.25,[('लेकिन', 22.12, 22.8), ('रात', 22.8, 23.04), ('को', 23.04, 23.24), ('अगर', 23.24, 23.4), ('मैं', 23.4, 23.48), ('उनको', 23.48, 23.62), ('फ़ोन', 23.62, 23.8), ('करूँगा,', 23.8, 24.25)],('CALL HIM', 'AT NIGHT', 22.8)),
 (24.25,26.18,[('अगर', 24.3, 24.82), ('सुबह', 24.82, 25.02), ('में', 25.02, 25.2), ('लड़', 25.2, 25.54), ('ली,', 25.54, 25.62), ('for', 25.62, 25.78), ('example,', 25.78, 26.18)],('FIGHT IN', 'THE MORNING', 24.82)),
 (26.18,28.3,[('and', 26.2, 26.78), ('रात', 26.78, 26.88), ('को', 26.88, 27.2), ('उनको', 27.2, 27.9), ('फ़ोन', 27.9, 28.04), ('करूँगा,', 28.04, 28.3)],('SAME', 'NIGHT', 26.78)),
 (28.3,30.24,[('ये', 28.32, 28.44), ('हो', 28.44, 28.62), ('गया,', 28.62, 28.78), ('वो', 28.78, 29.26), ('एक', 29.26, 29.54), ('सेकंड', 29.54, 29.84), ('में', 29.84, 29.92), ('खड़े', 29.92, 30.06), ('हुए,', 30.06, 30.24)],('ONE', 'SECOND', 29.26)),
 (30.24,32.95,[('कोई', 30.26, 30.7), ('ego,', 30.7, 31.12), ('कोई', 31.12, 31.5), ('problem,', 31.5, 32.02), ('हमारे', 32.02, 32.34), ('कोई', 32.34, 32.62), ('differences,', 32.62, 32.95)],('NO EGO', 'NO PROBLEM', 30.7)),
 (32.95,DUR,[('सब', 33.16, 33.3), ('खत्म', 33.3, 33.56), ('हो', 33.56, 33.66), ('जाएँगे', 33.66, 33.86), ('within', 33.86, 34.02), ('a', 34.02, 34.1), ('minute।', 34.1, 34.5)],('OVER IN', 'A MINUTE', 33.3)),
]
HL={"पापा","back","mind","संभाल","zero","पैसे","powerful","nothing,","shake","लड़","रात","सुबह","सेकंड","ego,","minute।"}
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
SH=[(6, (0.55, 0.4), 0.85, 0.7), (1, (0.46, 0.4), 0.9, 0.75), (4, (0.45, 0.4), 0.6, 0.48), (0, (0.56, 0.36), 0.9, 0.75), (7, (0.5, 0.36), 0.95, 0.8), (2, (0.5, 0.45), 0.58, 0.48), (5, (0.36, 0.38), 0.95, 0.8), (3, (0.5, 0.4), 0.85, 0.7), (6, (0.55, 0.4), 0.7, 0.85), (1, (0.46, 0.4), 0.75, 0.9), (4, (0.45, 0.4), 0.48, 0.6), (0, (0.56, 0.36), 0.75, 0.9), (7, (0.5, 0.36), 0.8, 0.95), (2, (0.5, 0.45), 0.48, 0.58), (5, (0.36, 0.38), 0.8, 0.95)]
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
    txt="पापा हैं ना"; tw=d.textlength(txt,font=fHiS)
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
