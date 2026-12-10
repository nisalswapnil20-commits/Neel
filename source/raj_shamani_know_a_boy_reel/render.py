import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=54.12; N=int(DUR*FPS)+1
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
 (0.0,2.2,[('तुम', 0.0, 0.08), ('एक', 0.08, 0.24), ('लड़के', 0.24, 0.5), ('को', 0.5, 0.72), ('तब', 0.72, 1.04), ('तक', 1.04, 1.22), ('पूरी', 1.22, 1.4), ('तरह', 1.4, 1.55), ('से', 1.55, 1.68), ('नहीं', 1.68, 1.82), ('जानते,', 1.82, 2.2)],("YOU DON'T", 'KNOW HIM', 1.68)),
 (2.2,4.5,[('जब', 2.22, 2.62), ('तक', 2.62, 2.88), ('तुम', 2.88, 3.0), ('उसके', 3.0, 3.22), ('साथ', 3.22, 3.32), ('travel', 3.32, 3.8), ('नहीं', 3.8, 3.98), ('कर', 3.98, 4.08), ('लिया,', 4.08, 4.5)],('TRAVEL', 'WITH HIM', 3.32)),
 (4.5,7.2,[('जब', 4.56, 4.94), ('तक', 4.94, 5.2), ('तुमने', 5.2, 5.4), ('उसे', 5.4, 5.66), ('बिना', 5.66, 5.96), ('पैसे', 5.96, 6.38), ('के', 6.38, 6.54), ('नहीं', 6.54, 6.66), ('देख', 6.66, 6.82), ('लिया,', 6.82, 7.2)],('NO MONEY', 'SEEN HIM LIKE THAT?', 5.96)),
 (7.2,10.7,[('जब', 7.32, 8.02), ('तक', 8.02, 8.28), ('तुमने', 8.28, 8.56), ('उसे', 8.56, 8.72), ('drunk', 8.72, 9.18), ('नहीं', 9.18, 9.32), ('देख', 9.32, 9.5), ('लिया,', 9.5, 9.74), ('high', 9.74, 9.96), ('नहीं', 9.96, 10.16), ('देख', 10.16, 10.34), ('लिया,', 10.34, 10.7)],('DRUNK', 'OR HIGH', 8.72)),
 (10.7,13.2,[('उसे', 10.74, 11.0), ('ये', 11.0, 11.22), ('नहीं', 11.22, 11.34), ('देखा', 11.34, 11.62), ('कि', 11.62, 11.72), ('वो', 11.72, 11.82), ('अपने', 11.82, 11.94), ('माँ-बाप', 11.94, 12.2), ('को', 12.2, 12.38), ('कैसे', 12.38, 12.62), ('treat', 12.62, 12.92), ('करता', 12.92, 13.12), ('है,', 13.12, 13.2)],('PARENTS', 'HOW HE TREATS', 11.94)),
 (13.2,14.26,[('दोस्तों', 13.2, 13.4), ('को', 13.4, 13.5), ('कैसे', 13.5, 13.68), ('treat', 13.68, 13.94), ('करता', 13.94, 14.16), ('है,', 14.16, 14.26)],('FRIENDS', 'HOW HE TREATS', 13.2)),
 (14.26,16.1,[('वो', 14.26, 14.32), ('गुस्से', 14.32, 14.56), ('में', 14.56, 14.76), ('कैसा', 14.76, 14.92), ('treat', 14.92, 15.18), ('करता', 15.18, 15.42), ('है', 15.42, 15.48), ('दूसरे', 15.48, 15.66), ('लोगों', 15.66, 15.94), ('को,', 15.94, 16.1)],('ANGER', 'WITH OTHERS', 14.32)),
 (16.1,18.38,[('खुद', 16.1, 16.66), ('को', 16.66, 16.86), ('कैसा', 16.86, 16.98), ('treat', 16.98, 17.3), ('करता', 17.3, 17.5), ('है', 17.5, 17.58), ('जब', 17.58, 17.68), ('गुस्से', 17.68, 18.0), ('में', 18.0, 18.16), ('होता', 18.16, 18.3), ('है,', 18.3, 18.38)],('HIMSELF', 'WHEN ANGRY', 16.1)),
 (18.38,20.2,[('जब', 18.38, 18.48), ('उसके', 18.48, 18.64), ('पैसे', 18.64, 18.94), ('नहीं', 18.94, 19.22), ('होते,', 19.22, 19.6), ('वो', 19.6, 19.68), ('क्या', 19.68, 19.8), ('करता', 19.8, 20.06), ('है?', 20.06, 20.2)],('NO MONEY', 'WHAT DOES HE DO?', 18.64)),
 (20.2,23.08,[('जब', 20.2, 20.64), ('वो', 20.64, 20.78), ('broke', 20.78, 21.16), ('होता', 21.16, 21.3), ('है,', 21.3, 21.44), ('desperate', 21.44, 21.94), ('होता', 21.94, 22.1), ('है,', 22.1, 22.18), ('कुछ', 22.18, 22.5), ('काम', 22.5, 22.76), ('नहीं', 22.76, 22.9), ('होता', 22.9, 23.02), ('है,', 23.02, 23.08)],('BROKE', '& DESPERATE', 20.78)),
 (23.08,24.46,[('तब', 23.08, 23.34), ('तुम', 23.34, 23.46), ('उसके', 23.46, 23.72), ('साथ', 23.72, 23.84), ('कैसे', 23.84, 24.04), ('रहते', 24.04, 24.32), ('हो?', 24.32, 24.46)],('LIVING', 'WITH HIM', 23.84)),
 (24.46,27.5,[('उसके', 24.46, 25.12), ('बाद,', 25.12, 25.62), ('जब', 25.62, 26.38), ('तुमने', 26.38, 26.58), ('उसको', 26.58, 26.8), ('no', 26.8, 26.98), ('बोल', 26.98, 27.2), ('दिया,', 27.2, 27.5)],('YOU SAID', 'NO', 26.8)),
 (27.5,29.5,[('तब', 27.5, 28.24), ('वो', 28.24, 28.36), ('कैसे', 28.36, 28.52), ('behave', 28.52, 28.76), ('करता', 28.76, 28.96), ('है?', 28.96, 29.3)],('BEHAVIOUR', 'AFTER A NO', 28.52)),
 (29.5,31.9,[('जब', 29.6, 29.98), ('उसे', 29.98, 30.24), ('हर', 30.24, 30.66), ('time', 30.66, 30.9), ('तुम्हें', 30.9, 31.3), ('touch', 31.3, 31.48), ('करने', 31.48, 31.82), ('का', 31.82, 31.9)],('EVERY TIME?', 'HE WANTS', 30.66)),
 (31.9,34.0,[('या', 31.96, 32.08), ('तुम्हारे', 32.08, 32.3), ('साथ', 32.3, 32.42), ('सोने', 32.42, 32.64), ('के', 32.64, 32.86), ('लिए', 32.86, 32.94), ('opportunity', 32.94, 33.16), ('नहीं', 33.16, 33.76), ('मिलती,', 33.76, 34.0)],('NO', 'OPPORTUNITY', 33.16)),
 (34.0,37.3,[('जब', 34.02, 34.3), ('चाहे,', 34.3, 34.46), ('जब', 34.46, 34.7), ('मन', 34.7, 34.92), ('हो,', 34.92, 35.02), ('तब', 35.02, 36.28), ('वो', 36.28, 36.5), ('कैसे', 36.5, 36.68), ('react', 36.68, 36.9), ('करता', 36.9, 37.22), ('है?', 37.22, 37.3)],('HOW DOES', 'HE REACT?', 36.68)),
 (37.3,42.2,[('And', 37.38, 38.0), ('इन', 38.0, 38.74), ('सब', 38.74, 39.2), ('के', 39.2, 39.4), ('बाद,', 39.4, 39.9), ('जब', 39.9, 40.64), ('उसे', 40.64, 40.74), ('rejections', 40.74, 41.1), ('मिलते', 41.1, 41.72), ('हैं', 41.72, 41.82), ('life', 41.82, 41.92), ('में,', 41.92, 42.2)],('REJECTIONS', 'IN LIFE', 40.74)),
 (42.2,43.44,[('या', 42.22, 42.38), ('जो', 42.38, 42.54), ('भी', 42.54, 42.68), ('तुमने', 42.68, 42.84), ('no', 42.84, 43.02), ('बोला,', 43.02, 43.44)],('YOUR NO', 'REJECTION', 42.84)),
 (43.44,44.72,[('या', 43.44, 43.6), ('तुमसे', 43.6, 43.82), ('जब', 43.82, 43.94), ('वो', 43.94, 44.04), ('दूर', 44.04, 44.3), ('रहता', 44.3, 44.58), ('है,', 44.58, 44.72)],('AWAY', 'FROM YOU', 44.04)),
 (44.72,48.64,[('उस', 44.72, 45.28), ('low', 45.28, 45.58), ('phase', 45.58, 45.96), ('में,', 45.96, 46.16), ('negative', 46.16, 46.42), ('time', 46.42, 46.84), ('में', 46.84, 47.04), ('वो', 47.04, 47.18), ('कैसे', 47.18, 47.52), ('behave', 47.52, 47.92), ('करता', 47.92, 48.48), ('है,', 48.48, 48.64)],('LOW PHASE', 'HOW HE BEHAVES', 45.28)),
 (48.64,51.18,[('ये', 48.64, 49.66), ('सब', 49.66, 49.9), ('चीज़ें', 49.9, 50.16), ('जब', 50.16, 50.3), ('तक', 50.3, 50.42), ('तुमने', 50.42, 50.66), ('नहीं', 50.66, 50.82), ('देखीं', 50.82, 50.94), ('ना,', 50.94, 51.18)],('ALL THIS', 'SEEN IT?', 49.66)),
 (51.18,DUR,[('तब', 51.18, 52.06), ('तक', 52.06, 52.22), ('तो', 52.22, 52.32), ('मैं', 52.32, 52.48), ('एक', 52.48, 52.54), ('लड़के', 52.54, 52.8), ('को', 52.8, 52.96), ('ढंग', 52.96, 53.14), ('से', 53.14, 53.26), ('जानता', 53.26, 53.68), ('ही', 53.68, 53.78), ('नहीं।', 53.78, 54.0)],('ONLY THEN', 'YOU KNOW HIM', 53.26)),
]
HL={"पूरी","travel","पैसे","drunk","high","माँ-बाप","दोस्तों","गुस्से","खुद","broke","desperate","no","behave","react","rejections","दूर","low","negative","सब","ढंग"}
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
SH=[(5, (0.5, 0.42), 0.8, 0.66), (1, (0.45, 0.42), 0.75, 0.62), (2, (0.5, 0.38), 0.9, 0.72), (3, (0.45, 0.4), 0.9, 0.75), (0, (0.5, 0.4), 0.95, 0.8), (7, (0.5, 0.42), 0.9, 0.75), (4, (0.52, 0.36), 0.75, 0.6), (8, (0.5, 0.42), 0.85, 0.7), (6, (0.5, 0.4), 0.9, 0.75), (5, (0.5, 0.42), 0.66, 0.8), (1, (0.45, 0.42), 0.62, 0.75), (2, (0.5, 0.38), 0.72, 0.9), (3, (0.45, 0.4), 0.75, 0.9), (0, (0.5, 0.4), 0.8, 0.95), (7, (0.5, 0.42), 0.75, 0.9), (4, (0.52, 0.36), 0.6, 0.75), (8, (0.5, 0.42), 0.7, 0.85), (6, (0.5, 0.4), 0.75, 0.9), (5, (0.5, 0.42), 0.8, 0.66), (1, (0.45, 0.42), 0.75, 0.62), (2, (0.5, 0.38), 0.9, 0.72), (3, (0.45, 0.4), 0.9, 0.75)]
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
    txt="लड़के को कब जानोगे?"; tw=d.textlength(txt,font=fHiS)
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
