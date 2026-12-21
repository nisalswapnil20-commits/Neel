import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=59.95; N=int(DUR*FPS)+1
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
 (0.0,3.4,[('Three', 0.0, 0.1), ('daily', 0.1, 0.46), ('habits', 0.46, 0.94), ('to', 0.94, 1.16), ('follow', 1.16, 1.5), ('to', 1.5, 1.66), ('become', 1.66, 1.84), ('mentally', 1.84, 2.28), ('strong', 2.28, 3.3)],('3 DAILY', 'HABITS', 0.1)),
 (3.4,6.18,[('Become', 3.82, 4.3), ('bulletproof', 4.3, 4.78), ('to', 4.78, 5.04), ('opinions', 5.04, 5.5), ('and', 5.5, 5.84), ('gossip', 5.84, 6.18)],('#1', 'BULLETPROOF', 4.3)),
 (6.18,8.36,[('ये', 6.18, 7.08), ('मान', 7.08, 7.34), ('के', 7.34, 7.52), ('चलो', 7.52, 7.72), ('कि', 7.72, 7.88), ('तुम', 7.88, 8.04), ('जब', 8.04, 8.22), ('भी', 8.22, 8.36)],('ACCEPT', 'THIS', 7.08)),
 (8.36,10.04,[('दुनिया', 8.38, 8.6), ('में', 8.6, 8.72), ('बाहर', 8.72, 8.94), ('निकलोगे', 8.94, 9.34), ('और', 9.34, 9.44), ('लोगों', 9.44, 9.66), ('से', 9.66, 9.74), ('मिलोगे,', 9.74, 10.04)],('MEET', 'PEOPLE', 9.44)),
 (10.04,11.54,[('तो', 10.06, 10.18), ('लोग', 10.18, 10.3), ('तुम्हारे', 10.3, 10.62), ('बारे', 10.62, 10.8), ('में', 10.8, 10.84), ('gossip', 10.84, 11.04), ('करेंगे,', 11.04, 11.54)],('PEOPLE WILL', 'GOSSIP', 10.84)),
 (11.54,13.9,[('तुम्हारे', 11.56, 12.12), ('पीठ', 12.12, 12.38), ('पीछे', 12.38, 12.52), ('तुम्हारे', 12.52, 12.84), ('बारे', 12.84, 12.98), ('में', 12.98, 13.14), ('दस', 13.14, 13.32), ('बातें', 13.32, 13.6), ('करेंगे।', 13.6, 13.9)],('BEHIND', 'YOUR BACK', 12.12)),
 (13.9,15.94,[('Start', 13.96, 14.42), ('becoming', 14.42, 14.76), ('bulletproof', 14.76, 15.54), ('to', 15.54, 15.76), ('that.', 15.76, 15.94)],('BE', 'BULLETPROOF', 14.76)),
 (15.94,18.9,[('Every', 15.94, 16.42), ('day', 16.42, 16.76), ('just', 16.76, 16.94), ('think', 16.94, 17.36), ('कि', 17.36, 17.88), ('लोगों', 17.88, 18.22), ('को', 18.22, 18.3), ('बात', 18.3, 18.48), ('करनी', 18.48, 18.78), ('है,', 18.78, 18.9)],('EVERY', 'DAY', 15.94)),
 (18.9,20.7,[('करने', 18.92, 19.36), ('दो,', 19.36, 19.56), ('मैं', 19.56, 19.96), ('अपना', 19.96, 20.14), ('काम', 20.14, 20.38), ('करूँगा,', 20.38, 20.7)],('LET THEM', 'TALK', 18.92)),
 (20.7,22.95,[('क्योंकि', 20.72, 20.96), ('मैं', 20.96, 21.08), ('जो', 21.08, 21.26), ('भी', 21.26, 21.4), ('करूँगा,', 21.4, 21.78), ('लोग', 21.78, 22.1), ('उसके', 22.1, 22.32), ('बारे', 22.32, 22.38), ('में', 22.38, 22.48), ('बात', 22.48, 22.62), ('करेंगे।', 22.62, 22.95)],('THEY WILL', 'TALK ANYWAY', 21.78)),
 (22.95,24.5,[('Seek', 23.02, 23.58), ('discomfort.', 23.58, 24.3)],('#2', 'SEEK DISCOMFORT', 23.02)),
 (24.5,26.7,[('हम', 24.6, 25.08), ('life', 25.08, 25.34), ('में', 25.34, 25.48), ('बहुत', 25.48, 25.58), ('comfortable', 25.58, 25.94), ('होना', 25.94, 26.3), ('चाहते', 26.3, 26.6), ('हैं,', 26.6, 26.7)],('WE WANT', 'COMFORT', 25.58)),
 (26.7,30.3,[('But', 26.74, 27.1), ('the', 27.1, 27.24), ('day', 27.24, 27.54), ('we', 27.54, 27.68), ('become', 27.68, 27.92), ('comfortable', 27.92, 28.36), ('is', 28.36, 29.16), ('the', 29.16, 29.3), ('day', 29.3, 29.54), ('we', 29.54, 29.66), ('stop', 29.66, 29.86), ('growing.', 29.86, 30.3)],('STOP', 'GROWING', 29.66)),
 (30.3,34.02,[('तुम', 30.32, 30.96), ('रोज़', 30.96, 31.16), ('एक', 31.16, 31.32), ('ऐसी', 31.32, 31.62), ('चीज़', 31.62, 31.84), ('करो,', 31.84, 32.18), ('जिससे', 32.18, 32.54), ('तुम्हें', 32.54, 32.8), ('uncomfortable', 32.8, 33.14), ('feel', 33.14, 33.68), ('होता', 33.68, 33.92), ('है,', 33.92, 34.02)],('EVERY DAY', 'DO ONE THING', 30.96)),
 (34.02,37.7,[('and', 34.04, 34.26), ('that', 34.26, 34.48), ('will', 34.48, 34.7), ('make', 34.7, 34.98), ('your', 34.98, 35.14), ('brain', 35.14, 35.5), ('grow', 35.5, 35.9), ('faster', 35.9, 36.5), ('and', 36.5, 37.02), ('make', 37.02, 37.18), ('you', 37.18, 37.32), ('stronger.', 37.32, 37.7)],('BRAIN GROWS', 'FASTER', 35.14)),
 (37.7,40.4,[('I', 37.76, 38.16), ('control', 38.16, 38.48), ('the', 38.48, 38.78), ('pleasures,', 38.78, 39.24), ('pleasures', 39.24, 39.6), ("don't", 39.6, 39.94), ('control', 39.94, 40.16), ('me.', 40.16, 40.4)],('#3', 'CONTROL PLEASURE', 38.16)),
 (40.4,42.88,[('Keep', 40.56, 41.02), ('training', 41.02, 41.4), ('your', 41.4, 41.62), ('brain', 41.62, 41.94), ('on', 41.94, 42.22), ('this', 42.22, 42.42), ('one', 42.42, 42.6), ('thing', 42.6, 42.88)],('TRAIN', 'YOUR BRAIN', 41.02)),
 (42.88,45.62,[('कि', 42.9, 43.7), ('मेरी', 43.7, 43.92), ('life', 43.92, 44.16), ('में', 44.16, 44.48), ('जो', 44.48, 44.66), ('चीज़ें', 44.66, 44.84), ('pleasure', 44.84, 44.96), ('देती', 44.96, 45.46), ('हैं,', 45.46, 45.62)],('WHAT GIVES', 'PLEASURE', 44.84)),
 (45.62,47.38,[('वो', 45.66, 46.28), ('मैं', 46.28, 46.54), ('control', 46.54, 46.82), ('करता', 46.82, 47.18), ('हूँ।', 47.18, 47.38)],('I', 'CONTROL IT', 46.54)),
 (47.38,50.55,[('Instagram', 47.4, 47.86), ('पे', 47.86, 48.22), ('कितनी', 48.22, 48.46), ('देर', 48.46, 48.6), ('time', 48.6, 48.78), ('waste', 48.78, 49.04), ('करना', 49.04, 49.3), ('है,', 49.3, 49.44), ('वो', 49.44, 49.66), ('मैं', 49.66, 49.84), ('decide', 49.84, 50.04), ('करता', 50.04, 50.4), ('हूँ।', 50.4, 50.55)],('INSTAGRAM', 'I DECIDE', 47.4)),
 (50.55,52.92,[('मुझे', 50.58, 50.84), ('Netflix', 50.84, 51.1), ('कितनी', 51.1, 51.52), ('देर', 51.52, 51.66), ('देखना', 51.66, 51.92), ('है,', 51.92, 52.04), ('मैं', 52.04, 52.34), ('decide', 52.34, 52.5), ('करता', 52.5, 52.86), ('हूँ।', 52.86, 52.92)],('NETFLIX', 'I DECIDE', 50.84)),
 (52.92,54.98,[('मुझे', 52.94, 53.02), ('party', 53.02, 53.24), ('कितनी', 53.24, 53.58), ('देर', 53.58, 53.68), ('करनी', 53.68, 53.88), ('है,', 53.88, 54.04), ('मैं', 54.04, 54.38), ('decide', 54.38, 54.54), ('करता', 54.54, 54.88), ('हूँ।', 54.88, 54.98)],('PARTY', 'I DECIDE', 53.02)),
 (54.98,56.2,[('Not', 55.0, 55.46), ('the', 55.46, 55.58), ('other', 55.58, 55.82), ('way', 55.82, 56.0), ('round.', 56.0, 56.2)],('NOT THE', 'OTHER WAY', 55.0)),
 (56.2,DUR,[('Start', 56.22, 56.5), ('controlling', 56.5, 57.16), ('your', 57.16, 57.4), ('pleasures.', 57.4, 57.9)],('CONTROL', 'YOUR PLEASURES', 56.5)),
]
HL={"mentally","strong","bulletproof","gossip","पीठ","discomfort.","comfortable","growing.","uncomfortable","brain","pleasures,","control","Instagram","Netflix","party","pleasures."}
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
SH=[(3, (0.5, 0.4), 0.85, 0.7), (5, (0.36, 0.38), 0.95, 0.8), (0, (0.56, 0.36), 0.9, 0.75), (6, (0.55, 0.4), 0.85, 0.7), (2, (0.5, 0.45), 0.58, 0.48), (7, (0.5, 0.36), 0.95, 0.8), (1, (0.46, 0.4), 0.9, 0.75), (4, (0.45, 0.4), 0.6, 0.48), (3, (0.5, 0.4), 0.7, 0.85), (5, (0.36, 0.38), 0.8, 0.95), (0, (0.56, 0.36), 0.75, 0.9), (6, (0.55, 0.4), 0.7, 0.85), (2, (0.5, 0.45), 0.48, 0.58), (7, (0.5, 0.36), 0.8, 0.95), (1, (0.46, 0.4), 0.75, 0.9), (4, (0.45, 0.4), 0.48, 0.6), (3, (0.5, 0.4), 0.85, 0.7), (5, (0.36, 0.38), 0.95, 0.8), (0, (0.56, 0.36), 0.9, 0.75), (6, (0.55, 0.4), 0.85, 0.7), (2, (0.5, 0.45), 0.58, 0.48), (7, (0.5, 0.36), 0.95, 0.8), (1, (0.46, 0.4), 0.9, 0.75), (4, (0.45, 0.4), 0.6, 0.48)]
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
    txt="Mentally Strong बनो"; tw=d.textlength(txt,font=fHiS)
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
