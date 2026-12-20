import json, math, subprocess, unicodedata, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
U='/root/.claude/uploads/e915a7f8-00da-58f8-b6c2-83cc5a049c65/'
W,H,FPS=1080,1920,30; DUR=35.0
F='fonts/'
def font(n,s): return ImageFont.truetype(F+n,s,layout_engine=ImageFont.Layout.RAQM)
GOLD=(255,200,61); WHITE=(255,255,255)
words=json.load(open('ks131/words_final.json'))
T=[(a,b) for a,b,_ in words]
# corrected text per word index (ASR fixes), pages = (first,last,[(text,idx,key)])
fix={}
old={3:'घोड़े',12:'घोड़े',21:'घुड़',34:'घोड़े',59:'जिताना',66:'भगवान',82:'घबराइए',87:'जिताना',96:'जाइएगा',103:'जिताना',10:'रेस',11:'में',7:'देखेंगे',29:'इतनी',51:'देखिएगा'}
KEY={'तकलीफ','मालिक','भगवान','जिताना','गरीबी','घबराइए','घोड़े','रेस','reality','सवार','जिताना'}
KEY={'ऊपरवाला','जिम्मेदारी','टेस्ट','भगवान','मुसीबत','खुशी','थैंक्यू','घबराना','कठिनाई','सही','सफलता','गलत','कठिन'}
punct={}
old2={8:',',14:'...',22:',',40:'',47:'?',52:',',67:'!',73:',',78:',',83:'!',89:'!',99:'?',105:'!'}
pages=[(0, 11), (12, 22), (23, 29), (30, 37), (38, 50), (51, 64), (65, 72), (73, 80), (81, 98), (99, 112), (113, 120)]
def wtext(i):
    w=fix.get(i,words[i][2].strip())
    return w+punct.get(i,'')
def clusters(s):
    out=[]
    for ch in s:
        c=unicodedata.category(ch)
        if out and (c in('Mn','Mc') or ch in '\u200d\u200c' or out[-1].endswith('\u094d')): out[-1]+=ch
        else: out.append(ch)
    return out
# photos: (file, crop box) and cut times
cuts=[0,5.5,10.0,14.9,18.16,23.5,28.46,99]
order=[0,1,2,3,4,5,1]
srcs=[('c0add98e-image.png',(0,240,941,1181)),('cc7b4689-image.png',(0,0,1254,1254)),('49e43d60-image.png',(360,0,1301,941)),
      ('3557bbe8-image.png',(0,0,1254,1254)),('125cb7dc-image.png',(0,30,1122,1152)),('39052f06-image.png',(0,0,1254,1254))]
PS=880; PX=(W-PS)//2; PY=250
photos=[];bgs=[]
for f,box in srcs:
    im=Image.open(U+f).convert('RGB').crop(box)
    photos.append(im.resize((int(PS*1.25),int(PS*1.25)),Image.LANCZOS))
    b=im.resize((W//4,W//4)).filter(ImageFilter.GaussianBlur(6)).resize((H,H),Image.BILINEAR).crop(((H-W)//2,0,(H-W)//2+W,H))
    b=Image.blend(b,Image.new('RGB',(W,H),(8,10,18)),0.72); bgs.append(b)
# vignette
yy,xx=np.mgrid[0:H,0:W]; d=np.sqrt(((xx-W/2)/(W*0.75))**2+((yy-H/2)/(H*0.7))**2)
vig=Image.fromarray((np.clip(1-d**2*0.9,0.25,1)*255).astype(np.uint8))
mask=Image.new('L',(PS,PS),0); ImageDraw.Draw(mask).rounded_rectangle((0,0,PS-1,PS-1),46,fill=255)
# static header
hdr=Image.new('RGBA',(W,H),(0,0,0,0)); hd=ImageDraw.Draw(hdr)
f1=font('Anton.ttf',46); tx='KHAN SIR  •  MOTIVATION'
tw=hd.textlength(tx,font=f1); hd.text(((W-tw)/2,60),tx,font=f1,fill=GOLD)
hd.line((80,92,(W-tw)/2-24,92),fill=GOLD,width=3); hd.line(((W+tw)/2+24,92,W-80,92),fill=GOLD,width=3)
f2=font('Mukta-ExtraBold.ttf',62); tx='कठिनाई आ रही है? आप सही रास्ते पर हैं!'
while hd.textlength(tx,font=f2)>960: f2=font('Mukta-ExtraBold.ttf',f2.size-2)
tw=hd.textlength(tx,font=f2); hd.text(((W-tw)/2,128),tx,font=f2,fill=WHITE,stroke_width=3,stroke_fill=(0,0,0))
# text box
BX0,BY0,BX1,BY1=60,PY+PS+40,W-60,1640
box=Image.new('RGBA',(W,H),(0,0,0,0)); bd=ImageDraw.Draw(box)
bd.rounded_rectangle((BX0,BY0,BX1,BY1),40,fill=(8,10,20,215),outline=GOLD,width=4)
bd.rounded_rectangle((BX0+60,BY0-26,BX0+330,BY0+26),26,fill=GOLD)
f3=font('Anton.ttf',34); bd.text((BX0+80,BY0-22),'✦ KHAN SIR',font=f3,fill=(15,15,20)) if False else bd.text((BX0+92,BY0-22),'KHAN SIR',font=f3,fill=(15,15,20))
bd.ellipse((BX0+70,BY0-8,BX0+84,BY0+6),fill=(220,30,30))
# page layouts
IX0,IX1,IY0,IY1=BX0+60,BX1-90,BY0+60,BY1-50
def layout(pg):
    a,b=pg; ws=[(wtext(i),i) for i in range(a,b+1)]
    for size in range(92,40,-2):
        fn=font('Mukta-ExtraBold.ttf',size); sp=fn.getlength(' '); lh=size*1.42
        lines=[[]]; x=0
        for w,i in ws:
            wl=fn.getlength(w)
            if x+wl>IX1-IX0 and lines[-1]: lines.append([]); x=0
            lines[-1].append((w,i,wl)); x+=wl+sp
        if len(lines)*lh<=IY1-IY0: break
    th=len(lines)*lh; y0=IY0+(IY1-IY0-th)/2; pos=[]
    for li,l in enumerate(lines):
        x=IX0
        for w,i,wl in l: pos.append((w,i,x,y0+li*lh)); x+=wl+sp
    return fn,pos,size
L=[layout(p) for p in pages]
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
  '-i',U+'63577828-KS_131.mp3','-i','ks131/music.wav','-i','ks131/whoosh.wav',
  '-filter_complex','[1:a]aresample=48000,volume=1.15,asplit=2[v][vs];[2:a]volume=0.22[m];[m][vs]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=400[md];[v][md][3:a]amix=inputs=3:normalize=0,alimiter=limit=0.95[a]',
  '-map','0:v','-map','[a]','-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
rng=np.random.default_rng(1); parts=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(2,6),rng.uniform(20,60),rng.uniform(0,6.28)) for _ in range(45)]
N=int(DUR*FPS) if len(sys.argv)<3 else int(sys.argv[2])
for fi in range(N):
    t=fi/FPS if len(sys.argv)<4 else float(sys.argv[3])
    k=max(j for j in range(len(cuts)-1) if cuts[j]<=t); lt=t-cuts[k]; pk=order[k]
    fr=bgs[pk].copy()
    # particles
    pl=Image.new('RGBA',(W,H),(0,0,0,0)); pd=ImageDraw.Draw(pl)
    for x,y,r,sp,ph in parts:
        yy_=(y-sp*t)%H; a=int(90+70*math.sin(t*1.5+ph)); pd.ellipse((x-r,yy_-r,x+r,yy_+r),fill=(255,210,110,a))
    fr.paste(pl,(0,0),pl)
    fr=Image.composite(fr,Image.new('RGB',(W,H),(0,0,0)),vig)
    # photo w/ ken burns + punch-in transition
    big=photos[pk]; dur=cuts[k+1]-cuts[k] if k<len(cuts)-2 else DUR-cuts[k]
    z=1.0+0.18*(lt/max(dur,1)) + 0.12*(1-ease(lt/0.45))
    cs=int(big.width/z*0.8)
    ox=(big.width-cs)/2+ (12 if k%2 else -12)*lt; oy=(big.height-cs)/2-8*lt
    ox=max(0,min(big.width-cs,ox)); oy=max(0,min(big.height-cs,oy))
    ph_=big.crop((int(ox),int(oy),int(ox)+cs,int(oy)+cs)).resize((PS,PS),Image.BICUBIC)
    # glow & border
    gl=Image.new('RGBA',(W,H),(0,0,0,0)); gd=ImageDraw.Draw(gl)
    gd.rounded_rectangle((PX-10,PY-10,PX+PS+10,PY+PS+10),56,fill=(255,190,60,150))
    gl=gl.filter(ImageFilter.GaussianBlur(22)); fr.paste(gl,(0,0),gl)
    fr.paste(ph_,(PX,PY),mask)
    # light sweep after cut
    if lt<0.9:
        sw=Image.new('L',(PS,PS),0); sd=ImageDraw.Draw(sw); cx=-300+ (PS+600)*ease(lt/0.9)
        sd.polygon([(cx,0),(cx+120,0),(cx-80,PS),(cx-200,PS)],fill=110); sw=sw.filter(ImageFilter.GaussianBlur(18))
        sw=ImageChops.multiply(sw,mask); fr.paste((255,240,210),(PX,PY),sw)
    if lt<0.12 and k>0:
        fr=Image.blend(fr,Image.new('RGB',(W,H),(255,255,255)),0.55*(1-lt/0.12))
    d=ImageDraw.Draw(fr)
    d.rounded_rectangle((PX,PY,PX+PS,PY+PS),46,outline=GOLD,width=5)
    # progress bar under photo
    d.rounded_rectangle((PX+30,PY+PS-26,PX+PS-30,PY+PS-18),4,fill=(255,255,255,90))
    d.rounded_rectangle((PX+30,PY+PS-26,PX+30+(PS-60)*min(1,t/34.1),PY+PS-18),4,fill=GOLD)
    fr.paste(hdr,(0,0),hdr); fr.paste(box,(0,0),box)
    # typewriter text
    pi=max(j for j in range(len(pages)) if T[pages[j][0]][0]-0.05<=t or j==0)
    fn,pos,size=L[pi]; d=ImageDraw.Draw(fr)
    nxt=T[pages[pi+1][0]][0]-0.05 if pi+1<len(pages) else 99
    alpha=1-ease((t-(nxt-0.15))/0.15) if t>nxt-0.15 else 1
    lastxy=None; cur=None
    for w,i,x,y in pos:
        a,b=T[i]; ty=min(max(b-a,0.12),0.4)
        cl=clusters(w); n=len(cl) if t>=a+ty else int(len(cl)*max(0,(t-a))/ty)
        if t<a: n=0
        if n<=0: continue
        s=''.join(cl[:n]); base=w.rstrip(',.?!।…-')
        col=GOLD if base in KEY else WHITE
        col=tuple(int(c*alpha+20*(1-alpha)) for c in col)
        d.text((x+3,y+5),s,font=fn,fill=(0,0,0))
        d.text((x,y),s,font=fn,fill=col,stroke_width=2,stroke_fill=(0,0,0))
        lastxy=(x+fn.getlength(s),y)
        if a<=t<b+0.1 and base in KEY:
            d.rounded_rectangle((x,y+size*1.2,x+fn.getlength(s),y+size*1.2+6),3,fill=GOLD)
    if lastxy and int(t*2.5)%2==0 and alpha>0.5:
        x,y=lastxy; d.rectangle((x+6,y+size*0.28,x+12,y+size*1.18),fill=GOLD)
    p.stdin.write(fr.tobytes())
    if fi%60==0: print(fi,flush=True)
p.stdin.close(); p.wait()
