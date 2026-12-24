import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=49.63; N=int(DUR*FPS)+1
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
 (0.0,3.3,[('Nobody', 0.0, 0.18), ('claps', 0.18, 0.68), ('until', 0.68, 1.16), ('everybody', 1.16, 1.54), ('claps', 1.54, 2.2)],('NOBODY', 'CLAPS', 0.18)),
 (3.3,4.74,[('and', 3.38, 3.82), ("it's", 3.82, 4.02), ('a', 4.02, 4.08), ('brilliant', 4.08, 4.48), ('quote,', 4.48, 4.74)],('BRILLIANT', 'QUOTE', 4.08)),
 (4.74,6.72,[('कि', 4.76, 4.96), ('तुम्हारे', 4.96, 5.72), ('लिए', 5.72, 5.84), ('कोई', 5.84, 6.06), ('ताली', 6.06, 6.32), ('नहीं', 6.32, 6.48), ('बजाएगा,', 6.48, 6.72)],('NO ONE', 'WILL CLAP', 6.06)),
 (6.72,7.64,[('कोई', 6.74, 6.94), ('cheer', 6.94, 7.16), ('नहीं', 7.16, 7.38), ('कर', 7.38, 7.54), ('रहा,', 7.54, 7.64)],('NO', 'CHEERS', 6.94)),
 (7.64,9.66,[('तुम', 7.66, 7.86), ('ढूँढोगे', 7.86, 8.5), ('आसपास', 8.5, 8.74), ('कोई', 8.74, 8.94), ('मेरी', 8.94, 9.12), ('help', 9.12, 9.36), ('कर', 9.36, 9.58), ('दे,', 9.58, 9.66)],('SOMEONE', 'TO HELP', 9.12)),
 (9.66,11.18,[('support', 9.68, 9.88), ('कर', 9.88, 10.22), ('दे,', 10.22, 10.34), ('थोड़ा', 10.34, 10.52), ('motivate', 10.52, 10.82), ('कर', 10.82, 11.12), ('दे,', 11.12, 11.18)],('SUPPORT', 'MOTIVATE', 9.68)),
 (11.18,12.9,[('कोई', 11.2, 11.42), ('नहीं', 11.42, 11.58), ('कर', 11.58, 11.7), ('रहा', 11.7, 11.84), ('तुमको।', 11.84, 12.3)],('NO ONE', 'IS THERE', 11.2)),
 (12.9,15.62,[('और', 13.0, 13.44), ('तुमको', 13.44, 13.88), ('हमेशा', 13.88, 14.58), ('लोगों', 14.58, 14.9), ('के', 14.9, 15.0), ('against', 15.0, 15.22), ('जाके', 15.22, 15.62)],('AGAINST', 'PEOPLE', 15.0)),
 (15.62,17.1,[('कुछ', 15.64, 15.9), ('ना', 15.9, 16.08), ('कुछ', 16.08, 16.26), ('करना', 16.26, 16.64), ('ही', 16.64, 16.8), ('पड़ेगा,', 16.8, 17.1)],('YOU HAVE', 'TO DO IT', 16.26)),
 (17.1,19.92,[('तो', 17.12, 17.82), ('तुम्हें', 17.82, 17.94), ('ताने', 17.94, 18.24), ('सुनने', 18.24, 18.6), ('पड़ेंगे,', 18.6, 18.98), ('रोज़', 18.98, 19.18), ('खुद', 19.18, 19.42), ('की', 19.42, 19.58), ('नज़रों', 19.58, 19.82), ('में', 19.82, 19.92)],('TAUNTS', 'EVERY DAY', 17.94)),
 (19.92,21.15,[('तुम', 19.94, 20.04), ('गिरोगे,', 20.04, 20.38), ('कि', 20.38, 20.54), ('मैं', 20.54, 20.68), ('सही', 20.68, 20.86), ('कर', 20.86, 21.02), ('रहा', 21.02, 21.1), ('हूँ?', 21.1, 21.15)],('FALL IN', 'YOUR OWN EYES', 20.04)),
 (21.15,22.5,[('तो', 21.16, 21.5), ('दस', 21.5, 21.72), ('बार', 21.72, 21.84), ('question', 21.84, 22.06), ('पूछोगे,', 22.06, 22.5)],('10 TIMES', 'QUESTIONS', 21.5)),
 (22.5,24.58,[('भाई', 22.5, 23.44), ('ये', 23.44, 23.62), ('सही', 23.62, 23.92), ('है,', 23.92, 24.1), ('नहीं', 24.1, 24.4), ('है,', 24.4, 24.58)],('RIGHT', 'OR WRONG?', 23.62)),
 (24.58,26.7,[('मैं', 24.6, 24.86), ('भी', 24.86, 25.1), ('कुछ', 25.1, 25.24), ('और', 25.24, 25.42), ('कर', 25.42, 25.68), ('लूँ,', 25.68, 26.0)],('MAYBE', 'SOMETHING ELSE', 25.1)),
 (26.7,28.3,[('या', 26.76, 26.96), ('दूसरे', 26.96, 27.34), ('लोग', 27.34, 27.5), ('सही', 27.5, 27.78), ('बोल', 27.78, 27.94), ('रहे', 27.94, 28.16), ('हैं,', 28.16, 28.3)],('OTHERS', 'ARE RIGHT?', 27.34)),
 (28.3,29.58,[('यार', 28.3, 28.42), ('मैं', 28.42, 28.6), ('तो', 28.6, 28.7), ('बेवकूफ़', 28.7, 29.14), ('दिख', 29.14, 29.32), ('रहा', 29.32, 29.48), ('हूँ,', 29.48, 29.58)],('LOOKING', 'LIKE A FOOL', 28.7)),
 (29.58,31.62,[('मैं', 29.6, 29.66), ('दिखता', 29.66, 29.94), ('कैसा', 29.94, 30.18), ('हूँ,', 30.18, 30.32), ('बोलता', 30.32, 30.58), ('कैसा', 30.58, 30.86), ('हूँ,', 30.86, 31.06), ('क्या', 31.06, 31.14), ('कर', 31.14, 31.36), ('रहा', 31.36, 31.54), ('हूँ,', 31.54, 31.62)],('HOW DO', 'I LOOK?', 29.66)),
 (31.62,33.1,[('मेरे', 31.66, 32.26), ('से', 32.26, 32.38), ('हो', 32.38, 32.48), ('पाएगा,', 32.48, 32.76), ('नहीं', 32.76, 32.92), ('हो', 32.92, 32.96), ('पाएगा,', 32.96, 33.1)],('CAN I', 'DO IT?', 32.38)),
 (33.1,34.6,[('तुम', 33.12, 33.28), ('हज़ार', 33.28, 33.74), ('doubt', 33.74, 34.08), ('डालोगे,', 34.08, 34.6)],('1000', 'DOUBTS', 33.28)),
 (34.6,36.62,[('और', 34.64, 35.46), ('तुम', 35.46, 35.64), ('रोज़', 35.64, 35.94), ('उस', 35.94, 36.02), ('doubt', 36.02, 36.34), ('में', 36.34, 36.5), ('होगे,', 36.5, 36.62)],('DOUBT', 'EVERY DAY', 36.02)),
 (36.62,38.4,[('छोड़', 36.66, 36.96), ('दूँ,', 36.96, 37.16), ('नहीं', 37.16, 37.3), ('छोड़', 37.3, 37.54), ('दूँ,', 37.54, 38.0)],('QUIT', 'OR NOT?', 36.66)),
 (38.4,40.12,[('तुम्हें', 38.54, 39.02), ('सिर्फ', 39.02, 39.16), ('खुद', 39.16, 39.4), ('के', 39.4, 39.52), ('लिए', 39.52, 39.58), ('ताली', 39.58, 39.76), ('बजानी', 39.76, 40.04), ('है,', 40.04, 40.12)],('CLAP FOR', 'YOURSELF', 39.58)),
 (40.12,43.2,[('और', 40.14, 40.92), ('तब', 40.92, 41.14), ('तक', 41.14, 41.28), ('बजानी', 41.28, 41.58), ('है', 41.58, 41.72), ('जब', 41.72, 42.34), ('तक', 42.34, 42.52), ('everybody', 42.52, 42.82), ('starts,', 42.82, 43.2)],('UNTIL', 'EVERYBODY CLAPS', 42.52)),
 (43.2,45.75,[('क्योंकि', 43.24, 43.66), ('एक', 43.66, 43.8), ('point', 43.8, 44.06), ('आएगा', 44.06, 44.36), ('जहाँ', 44.36, 44.64), ('पर', 44.64, 44.8), ('एकदम', 44.8, 45.7), ('से', 45.7, 45.75)],('A POINT', 'WILL COME', 43.8)),
 (45.75,DUR,[('तुम्हें', 45.8, 46.02), ('लगेगा,', 46.02, 46.2), ('ओ', 46.2, 46.36), ('अब', 46.36, 47.8), ('तो', 47.8, 47.96), ('पूरी', 47.96, 48.18), ('दुनिया', 48.18, 48.46), ('ताली', 48.46, 48.7), ('बजा', 48.7, 48.94), ('रही', 48.94, 49.12), ('है।', 49.12, 49.5)],('WHOLE WORLD', 'IS CLAPPING', 48.18)),
]
HL={"claps","brilliant","ताली","cheer","help","support","motivate","against","ताने","गिरोगे,","दस","बेवकूफ़","हज़ार","doubt","छोड़","खुद","everybody","point","दुनिया"}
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
SH=[(1, (0.46, 0.4), 0.9, 0.75), (6, (0.55, 0.4), 0.85, 0.7), (3, (0.5, 0.4), 0.85, 0.7), (7, (0.5, 0.36), 0.95, 0.8), (0, (0.56, 0.36), 0.9, 0.75), (5, (0.36, 0.38), 0.95, 0.8), (2, (0.5, 0.45), 0.58, 0.48), (4, (0.45, 0.4), 0.6, 0.48), (1, (0.46, 0.4), 0.75, 0.9), (6, (0.55, 0.4), 0.7, 0.85), (3, (0.5, 0.4), 0.7, 0.85), (7, (0.5, 0.36), 0.8, 0.95), (0, (0.56, 0.36), 0.75, 0.9), (5, (0.36, 0.38), 0.8, 0.95), (2, (0.5, 0.45), 0.48, 0.58), (4, (0.45, 0.4), 0.48, 0.6), (1, (0.46, 0.4), 0.9, 0.75), (6, (0.55, 0.4), 0.85, 0.7), (3, (0.5, 0.4), 0.85, 0.7), (7, (0.5, 0.36), 0.95, 0.8), (0, (0.56, 0.36), 0.9, 0.75), (5, (0.36, 0.38), 0.95, 0.8), (2, (0.5, 0.45), 0.58, 0.48), (4, (0.45, 0.4), 0.6, 0.48), (1, (0.46, 0.4), 0.75, 0.9)]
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
    txt="Clap For Yourself"; tw=d.textlength(txt,font=fHiS)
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
