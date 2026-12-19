import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=34.80; N=int(DUR*FPS)+1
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
 (0.0,3.95,[('जिस', 0.0, 0.38), ('दिन', 0.38, 0.7), ('तुम्हारे', 0.7, 1.26), ('खर्चे,', 1.26, 1.92), ('as', 1.92, 2.48), ('an', 2.48, 2.62), ('individual,', 2.62, 3.26), ('as', 3.26, 3.54), ('a', 3.54, 3.66), ('kid,', 3.66, 3.95)],('YOUR', 'EXPENSES', 1.26)),
 (3.95,5.3,[('तुम', 3.98, 4.38), ('खुद', 4.38, 4.66), ('करने', 4.66, 4.96), ('लग', 4.96, 5.06), ('जाते', 5.06, 5.2), ('हो,', 5.2, 5.3)],('YOU PAY', 'YOURSELF', 4.38)),
 (5.3,7.5,[('घरवाले', 5.32, 5.62), ('automatically', 5.62, 5.82), ('इज़्ज़त', 5.82, 6.36), ('करने', 6.36, 6.62), ('लग', 6.62, 6.7), ('जाते', 6.7, 6.94), ('हैं।', 6.94, 7.3)],('RESPECT', 'AUTOMATICALLY', 5.82)),
 (7.5,9.6,[('Now,', 7.58, 8.04), ('अगर', 8.04, 8.16), ('तुम्हारे', 8.16, 8.5), ('खर्चे', 8.5, 8.76), ('10,000', 8.76, 9.12), ('रुपए', 9.12, 9.24), ('महीना', 9.24, 9.46), ('है,', 9.46, 9.6)],('10,000', 'A MONTH', 8.76)),
 (9.6,10.45,[('तो', 9.6, 9.68), ('तब', 9.68, 9.82), ('भी', 9.82, 9.96), ('इज़्ज़त', 9.96, 10.08), ('करेंगे,', 10.08, 10.45)],('STILL', 'RESPECT', 9.96)),
 (10.45,11.88,[('10', 10.5, 10.7), ('करोड़', 10.7, 11.02), ('महीना,', 11.02, 11.2), ('तब', 11.2, 11.44), ('भी', 11.44, 11.52), ('इज़्ज़त', 11.52, 11.64), ('करेंगे।', 11.64, 11.85)],('10 CRORE', 'SAME RESPECT', 10.5)),
 (11.88,13.25,[('पापा', 11.88, 12.36), ('को', 12.36, 12.48), ('सिर्फ', 12.48, 12.66), ('ये', 12.66, 12.78), ('देखना', 12.78, 13.02), ('है', 13.02, 13.1), ('कि', 13.1, 13.25)],('PAPA', 'WANTS TO SEE', 11.88)),
 (13.25,15.0,[('क्या', 13.25, 13.32), ('मेरा', 13.32, 13.58), ('बेटा', 13.58, 13.8), ('मेरे', 13.8, 14.04), ('बिना', 14.04, 14.28), ('कमा', 14.28, 14.52), ('सकता', 14.52, 14.86), ('है।', 14.86, 15.0)],('CAN HE EARN', 'WITHOUT ME?', 14.28)),
 (15.0,17.4,[('कि', 15.02, 15.2), ('जिस', 15.2, 16.26), ('दिन', 16.26, 16.42), ('उनको', 16.42, 16.6), ('ये', 16.6, 16.72), ('भरोसा', 16.72, 17.02), ('हो', 17.02, 17.16), ('गया', 17.16, 17.26), ('ना,', 17.26, 17.4)],('THE DAY', 'HE TRUSTS', 16.72)),
 (17.4,19.7,[('वो', 17.44, 17.96), ('सब', 17.96, 18.28), ('बोलना', 18.28, 18.56), ('बंद', 18.56, 18.7), ('कर', 18.7, 18.8), ('देते', 18.8, 18.92), ('हैं।', 18.92, 19.3)],('NO MORE', 'LECTURES', 18.28)),
 (19.7,22.1,[('जब', 19.74, 20.06), ('तक', 20.06, 20.28), ('उन्हें', 20.28, 20.48), ('लगता', 20.48, 20.7), ('है', 20.7, 20.8), ('ना', 20.8, 20.94), ('कि', 20.94, 21.0), ('मेरे', 21.0, 21.28), ('बिना', 21.28, 21.52), ('इसका', 21.52, 21.66), ('क्या', 21.66, 21.84), ('होगा,', 21.84, 22.1)],('WITHOUT ME', 'WHAT HAPPENS?', 21.28)),
 (22.1,25.4,[('तब', 22.16, 22.86), ('वो', 22.86, 22.98), ('हर', 22.98, 23.24), ('चीज़', 23.24, 23.72), ('में', 23.72, 24.16), ('control', 24.16, 24.66), ('करने', 24.66, 24.75), ('की', 24.75, 24.8), ('कोशिश', 24.8, 25.04), ('करते', 25.04, 25.3), ('हैं,', 25.3, 25.4)],('CONTROL', 'EVERYTHING', 24.16)),
 (25.4,27.2,[('कि', 25.4, 25.42), ('नहीं,', 25.42, 25.56), ('तू', 25.56, 25.72), ('ये', 25.72, 25.86), ('गलत', 25.86, 26.08), ('कर', 26.08, 26.24), ('रहा', 26.24, 26.3), ('है,', 26.3, 26.34), ('नहीं,', 26.34, 26.5), ('तू', 26.5, 26.58), ('ये', 26.58, 26.68), ('गलत', 26.68, 26.86), ('कर', 26.86, 26.98), ('रहा', 26.98, 27.08), ('है,', 27.08, 27.2)],("YOU'RE", 'WRONG', 25.86)),
 (27.2,30.2,[('because', 27.2, 27.88), ("it's", 27.88, 28.7), ('not', 28.7, 28.94), ('कि', 28.94, 29.16), ('वो', 29.16, 29.48), ('कुछ', 29.48, 29.78), ('चाहते', 29.78, 30.06), ('हैं,', 30.06, 30.2)],('NOT ABOUT', 'WHAT HE WANTS', 28.7)),
 (30.2,31.3,[('उनके', 30.22, 30.4), ('तरीके', 30.4, 30.72), ('से', 30.72, 30.86), ('कुछ', 30.86, 30.98), ('हो,', 30.98, 31.3)],('HIS', 'WAY?', 30.4)),
 (31.3,32.8,[('वो', 31.3, 31.94), ('बस', 31.94, 32.12), ('ये', 32.12, 32.28), ('चाहते', 32.28, 32.6), ('हैं', 32.6, 32.72), ('कि', 32.72, 32.8)],('HE JUST', 'WORRIES', 32.12)),
 (32.8,DUR,[('यार,', 32.82, 32.98), ('मैं', 32.98, 33.32), ('नहीं', 33.32, 33.54), ('रहा', 33.54, 33.76), ('तो', 33.76, 33.92), ('ये', 33.92, 34.06), ('कैसे', 34.06, 34.26), ('करेगा?', 34.26, 34.7)],("IF I'M", 'NOT THERE?', 33.32)),
]
HL={"खर्चे,","खर्चे","खुद","इज़्ज़त","10,000","करोड़","बिना","कमा","भरोसा","बंद","control","कोशिश","गलत","तरीके","नहीं"}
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
SH=[(1, (0.46, 0.4), 0.9, 0.75), (5, (0.36, 0.38), 0.95, 0.8), (3, (0.5, 0.4), 0.85, 0.7), (7, (0.5, 0.36), 0.95, 0.8), (0, (0.56, 0.36), 0.9, 0.75), (6, (0.55, 0.4), 0.85, 0.7), (4, (0.45, 0.4), 0.6, 0.48), (2, (0.5, 0.45), 0.58, 0.48), (1, (0.46, 0.4), 0.75, 0.9), (5, (0.36, 0.38), 0.8, 0.95), (3, (0.5, 0.4), 0.7, 0.85), (7, (0.5, 0.36), 0.8, 0.95), (0, (0.56, 0.36), 0.75, 0.9), (6, (0.55, 0.4), 0.7, 0.85), (4, (0.45, 0.4), 0.48, 0.6), (2, (0.5, 0.45), 0.48, 0.58), (1, (0.46, 0.4), 0.9, 0.75)]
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
    txt="घरवालों की इज़्ज़त"; tw=d.textlength(txt,font=fHiS)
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
