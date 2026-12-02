import numpy as np, unicodedata, subprocess, math, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,30
DUR=26.92; N=int(DUR*FPS)+1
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
 (0.0,3.6,[('दुनिया', 0.7, 1.18), ('doubt', 1.18, 1.46), ('कर', 1.46, 1.6), ('रही', 1.6, 1.72), ('है —', 1.72, 1.84), ('सर', 1.84, 2.78), ('नीचे', 2.78, 2.98), ('रखो,', 2.98, 3.18), ('काम', 3.18, 3.4), ('करो।', 3.4, 3.6)],('DOUBT?', 'HEAD DOWN', 1.18)),
 (3.6,6.55,[('दुनिया', 3.7, 4.36), ('गाली', 4.36, 4.62), ('दे', 4.62, 4.8), ('रही', 4.8, 4.9), ('है —', 4.9, 4.98), ('सर', 4.98, 5.32), ('नीचे', 5.32, 5.54), ('रखो,', 5.54, 5.76), ('काम', 5.76, 6.22), ('करो।', 6.22, 6.5)],('HATE?', 'HEAD DOWN', 4.36)),
 (6.55,9.45,[('तुम', 6.6, 7.3), ('जीत', 7.3, 7.68), ('रहे', 7.68, 7.8), ('हो —', 7.8, 7.9), ('सर', 7.9, 8.5), ('नीचे', 8.5, 8.72), ('रखो,', 8.72, 8.96), ('काम', 8.96, 9.18), ('करो।', 9.18, 9.4)],('WINNING?', 'KEEP WORKING', 7.3)),
 (9.45,11.9,[('तुम', 9.54, 10.14), ('हार', 10.14, 10.48), ('रहे', 10.48, 10.6), ('हो —', 10.6, 10.7), ('सर', 10.7, 10.96), ('नीचे', 10.96, 11.14), ('रखो,', 11.14, 11.36), ('काम', 11.36, 11.66), ('करो।', 11.66, 11.9)],('LOSING?', 'KEEP WORKING', 10.14)),
 (11.9,15.55,[('तुम', 11.94, 12.52), ('सिर्फ', 12.52, 12.92), ('सर', 12.92, 13.12), ('नीचे', 13.12, 13.34), ('रखके', 13.34, 13.54), ('काम', 13.54, 13.78), ('करते जाओ,', 13.78, 14.3), ('करते जाओ,', 14.3, 14.68), ('करते जाओ,', 14.68, 15.06), ('करते जाओ।', 15.06, 15.5)],('WORK.', 'WORK. WORK.', 13.54)),
 (15.55,19.7,[('एक', 15.78, 16.26), ('दिन —', 16.26, 16.5), ('6 महीने,', 16.5, 17.24), ('साल,', 17.24, 17.58), ('2 साल,', 17.58, 18.08), ('5 साल,', 18.08, 18.48), ('10 साल —', 18.48, 18.92), ('फटेगा,', 18.92, 19.5)],('ONE DAY', 'IT WILL EXPLODE', 18.92)),
 (19.7, 20.66, [('एक', 19.74, 20.04), ('दिन', 20.04, 20.14), ('फटेगा,', 20.14, 20.6)], ('BOOM.', 'ONE DAY', 20.14)),
 (20.66, 23.9, [('all of a sudden', 20.68, 21.62), ('people', 21.62, 21.84), ('will call you', 21.84, 22.26), ('overnight', 22.26, 22.5), ('success.', 22.5, 23.0)], ('OVERNIGHT', 'SUCCESS', 22.26)),
 (23.9,DUR,[('Overnight', 24.18, 24.66), ('success.', 24.66, 25.2)],('10 YEARS', '= OVERNIGHT SUCCESS', 24.18)),
]
HL={"doubt","गाली","जीत","हार","सर","नीचे","काम","करो।","करते जाओ,","करते जाओ।","फटेगा,","overnight","success.","Overnight","10 साल —"}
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
SH=[(5,(.5,.45),1.0,.85),(0,(.47,.42),1.0,.72),(1,(.5,.40),.92,.75),(4,(.48,.45),.85,.68),(5,(.5,.38),.72,.60),(2,(.5,.40),.95,.78),(3,(.55,.5),.62,.75),(4,(.45,.42),.65,.55),(0,(.5,.45),.80,1.0)]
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
    txt="सर नीचे, काम चालू"; tw=d.textlength(txt,font=fHiS)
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
