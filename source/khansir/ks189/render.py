import json, math, subprocess, unicodedata, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
U='/root/.claude/uploads/e915a7f8-00da-58f8-b6c2-83cc5a049c65/'
W,H,FPS=1080,1920,30; DUR=131.0; AUDIO_END=130.8
F='fonts/'
def font(n,s): return ImageFont.truetype(F+n,s,layout_engine=ImageFont.Layout.RAQM)
GOLD=(255,200,61); WHITE=(255,255,255); RED=(235,60,60)
words=json.load(open('ks189/words_final.json'))
T=[(a,b) for a,b,_ in words]; TXT=[w for _,_,w in words]
KEY={'हिरन','शेर','आँखें','शिकार','फोकस','स्टैमिना','घात','झपट्टा','शाकाहारी','एंगल','प्रिसिज़न','कॉन्फिडेंस','पकड़ा','फिजिक्स','Physics','subject','कहानी','पढ़ेंगे','मांसाहारी'}
PAGE_START=['लड़कों','अक्सर','फिर','और','लड़की','ये','फिर','उस']
# page starts found in order
starts=[min(range(len(T)),key=lambda i:abs(T[i][0]-x)) for x in json.load(open('ks189/pages.json'))]
starts.append(len(TXT))
pages=[(a,b-1) for a,b in zip(starts,starts[1:])]
def wtext(i): return TXT[i]
def clusters(s):
    out=[]
    for ch in s:
        c=unicodedata.category(ch)
        if out and (c in('Mn','Mc') or ch in '\u200d\u200c' or out[-1].endswith('\u094d')): out[-1]+=ch
        else: out.append(ch)
    return out
PS=880; PX=(W-PS)//2; PY=250
# top-slot timeline: (start, kind, arg)
G=(120,230,140)
SEG=[(0.0,'photo',2),
(1.28,'emo',dict(label='हिरन शेर से तेज़ दौड़ता है',items=[dict(e='🦌',p=(-150,0),q=(250,0),s=260,a='run',flip=True),dict(e='🦁',p=(-380,40),q=(-60,40),s=230,a='run',t=0.3)])),
(4.26,'photo',0),
(9.7,'emo',dict(label='मांसाहारी: आँखें सामने',fov=[(0,-40,270,50,380,(255,200,61,90))],items=[dict(e='🦁',p=(0,80),s=330,pulse=True),dict(e='👀',p=(0,-260),s=130,t=0.4)])),
(12.56,'emo',dict(label='शिकार पर फोकस',items=[dict(e='🦁',p=(-230,60),s=240),dict(e='🎯',p=(220,40),s=220,pulse=True,t=0.3)],texts=[('→',0,40,160,GOLD,0.2,'Anton.ttf')])),
(15.62,'emo',dict(label='स्टैमिना कम होता है',items=[dict(e='🦁',p=(-170,40),s=250),dict(e='🪫',p=(200,40),s=200,a='shake',t=0.3)])),
(19.0,'photo',4),
(23.44,'emo',dict(label=[(0,'शिकार के पास आता है'),(2.56,'घात लगाता है')],items=[dict(e='🌿',p=(-250,140),s=200),dict(e='🌿',p=(250,140),s=200),dict(e='🦁',p=(-330,120),q=(-20,120),s=220,md=4.5),dict(e='🌿',p=(0,190),s=230),dict(e='🦌',p=(280,-150),s=150,a='bob',flip=True)])),
(28.74,'emo',dict(label='जंगल का राजा… चोर की तरह!',items=[dict(e='🦁',p=(0,70),s=300),dict(e='👑',p=(0,-170),s=170,a='bob'),dict(e='🤫',p=(220,-60),s=130,t=1.0)])),
(30.86,'photo',1),
(33.98,'emo',dict(label='अचानक झपट्टा!',items=[dict(e='🦁',p=(-300,80),q=(80,20),s=260,md=1.3,flip=True),dict(e='🦌',p=(250,40),s=200,flip=True,a='shake'),dict(e='💥',p=(170,-40),s=200,t=1.2,pulse=True)])),
(36.34,'emo',dict(label='एक-आध छूट के भाग जाता है',items=[dict(e='🦌',p=(0,40),q=(330,0),s=230,a='run',flip=True),dict(e='💨',p=(-160,60),s=150,t=0.3)])),
(38.8,'emo',dict(label='शाकाहारी: आँखें साइड में',fov=[(0,-30,180,110,380,(120,230,140,70)),(0,-30,0,110,380,(120,230,140,70))],items=[dict(e='🦌',p=(0,40),s=320,pulse=True)])),
(42.76,'emo',dict(label='ज़्यादा एंगल कवर करें',fov=[(0,0,90,300,400,(120,230,140,60))],items=[dict(e='👁️',p=(0,0),s=220)],texts=[('300°',0,-280,110,G,0.4,'Anton.ttf')])),
(45.42,'photo',3),
(48.88,'emo',dict(label='छलाँग भी बहुत लगाता है',items=[dict(e='🦌',p=(-250,140),q=(250,140),s=240,a='jump',flip=True,ease=False)])),
(53.6,'emo',dict(label='…पर कॉन्फिडेंस नहीं',items=[dict(e='🦌',p=(-60,60),s=280),dict(e='😰',p=(190,-150),s=150,a='bob',t=0.5)])),
(56.2,'emo',dict(label='कहीं शेर पीछे तो नहीं?',items=[dict(e='🦌',p=(150,40),s=250),dict(e='🦁',p=(-260,80),s=200,a='bob',t=1.6)],texts=[('?',-60,-170,150,GOLD,0.5,'Anton.ttf')])),
(59.66,'emo',dict(label='पीछे देखा… स्पीड कम!',items=[dict(e='🦌',p=(60,60),s=250,a='bob'),dict(e='🐢',p=(-230,150),s=140,t=1.2)],texts=[('SLOW',0,-240,110,RED,1.0,'Anton.ttf')])),
(63.72,'emo',dict(label='वहीं पकड़ा जाता है',items=[dict(e='🦁',p=(-120,40),s=270,flip=True),dict(e='🦌',p=(150,40),s=200,flip=True,a='shake'),dict(e='💥',p=(30,-60),s=190,pulse=True,t=0.2)])),
(65.4,'photo',5),
(68.82,'emo',dict(label='हिरन: 20 मिनट तक दौड़ेगा',items=[dict(e='🦌',p=(-180,60),s=240,a='run',flip=True),dict(e='⏱️',p=(200,30),s=200)],texts=[('20 MIN',200,-200,100,G,0.3,'Anton.ttf')])),
(73.9,'emo',dict(label='शेर: सिर्फ 5 मिनट',items=[dict(e='🦁',p=(-180,60),s=240),dict(e='⏱️',p=(200,30),s=200)],texts=[('5 MIN',200,-200,100,RED,0.3,'Anton.ttf')])),
(77.0,'photo',2),
(81.76,'emo',dict(label='अगले साल देखा जाएगा',items=[dict(e='🦌',p=(-100,80),q=(350,80),s=200,a='run',flip=True),dict(e='📅',p=(-160,-130),s=200,pulse=True)])),
(86.14,'photo',0),
(89.04,'video',('study','बच्चे = हिरन',3.0)),
(91.54,'emo',dict(label='"मेरा फिजिक्स कमज़ोर है"',items=[dict(e='📚',p=(-170,80),s=230),dict(e='😰',p=(180,60),s=200,a='shake')])),
(95.56,'photo',4),
(98.4,'emo',dict(label=[(0,'Physics is a subject'),(1.8,'Zoology is a subject'),(4.42,'Botany is a subject')],items=[dict(e='⚛️',p=(-260,-40),s=180),dict(e='🐸',p=(0,-40),s=180,t=1.8),dict(e='🌿',p=(260,-40),s=180,t=4.42)],texts=[('PHYSICS',-260,130,52,WHITE,0,'Anton.ttf'),('ZOOLOGY',0,130,52,WHITE,1.8,'Anton.ttf'),('BOTANY',260,130,52,WHITE,4.42,'Anton.ttf')])),
(105.18,'photo',1),
(109.16,'emo',dict(label='प्रिसिज़न चाहिए',items=[dict(e='🎯',p=(0,20),s=300,pulse=True)])),
(112.36,'video',('study','आज पढ़ेंगे तो पढ़ेंगे!',6.0)),
(115.46,'emo',dict(label='फोन, भूख… सब बाद में!',items=[dict(e='📱',p=(-190,20),s=210),dict(e='🍔',p=(190,20),s=210,t=1.5)],cross=[(-190,20,130,0.5),(190,20,130,2.0)])),
(119.42,'photo',3),
(123.22,'emo',dict(label=[(0,'बस कॉन्फिडेंस चाहिए'),(1.72,'फिजिक्स? केमिस्ट्री? बस सब्जेक्ट!')],items=[dict(e='💪',p=(0,20),s=300,pulse=True)])),
(128.26,'video',('mountain','भाई तुम टफ हो! 💪' if False else 'भाई, तुम टफ हो!',4.0)),
(99,'end',None)]
srcs=[('0d92641f-image.png',(0,30,1122,1152)),('f3ebe196-image.png',(0,0,1254,1254)),('26d20b6e-image.png',(0,0,1254,1254)),('e63d772f-image.png',(0,240,941,1181)),('78629856-image.png',(0,0,1254,1254)),('00b1f5cb-image.png',(330,0,1271,941))]
photos=[];bgs=[]
for f,box in srcs:
    im=Image.open(U+f).convert('RGB').crop(box)
    photos.append(im.resize((int(PS*1.25),int(PS*1.25)),Image.LANCZOS))
    b=im.resize((W//4,W//4)).filter(ImageFilter.GaussianBlur(6)).resize((H,H),Image.BILINEAR).crop(((H-W)//2,0,(H-W)//2+W,H))
    b=Image.blend(b,Image.new('RGB',(W,H),(8,10,18)),0.72); bgs.append(b)
icon_bg_idx=1

EF=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109)
_ec={}
def emoji(ch,size,flip=False):
    k=(ch,size,flip)
    if k not in _ec:
        im=Image.new('RGBA',(160,160),(0,0,0,0)); ImageDraw.Draw(im).text((10,10),ch,font=EF,embedded_color=True)
        im=im.crop(im.getbbox()); r=size/max(im.size); im=im.resize((max(1,int(im.width*r)),max(1,int(im.height*r))),Image.LANCZOS)
        if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
        _ec[k]=im
    return _ec[k]
def emo(spec,lt,dur):
    card=CARD.copy().convert('RGBA'); cd=ImageDraw.Draw(card); C=PS/2
    for it in spec.get('fov',[]):
        x,y,a,w,r,col=it; q=min(1,lt/0.6)
        cd.pieslice((C+x-r*q,C+y-r*q,C+x+r*q,C+y+r*q),a-w/2,a+w/2,fill=col)
    for it in spec.get('items',[]):
        t0=it.get('t',0)
        if lt<t0: continue
        l=lt-t0; md=it.get('md',dur-t0)
        q=min(1,l/max(md,0.01)); q=1-(1-q)**2 if it.get('ease',True) else q
        x0,y0=it['p']; x1,y1=it.get('q',it['p']); x=x0+(x1-x0)*q; y=y0+(y1-y0)*q
        an=it.get('a')
        if an=='bob': y+=10*math.sin(l*5)
        if an=='jump': y-=abs(math.sin(l*4.5))*110
        if an=='shake': x+=10*math.sin(l*40)
        if an=='run': y-=abs(math.sin(l*9))*22
        sc=min(1,l/0.25)*it.get('s',220)*1.3
        if it.get('pulse'): sc*=1+0.08*math.sin(l*6)
        im=emoji(it['e'],int(max(8,sc)),it.get('flip',False))
        card.alpha_composite(im,(int(C+x-im.width/2),int(C+y-im.height/2)))
    for it in spec.get('texts',[]):
        tx,x,y,sz,col=it[:5]; t0=it[5] if len(it)>5 else 0
        if lt<t0: continue
        f=font(it[6] if len(it)>6 else 'Mukta-ExtraBold.ttf',sz)
        cd.text((C+x,C+y),tx,font=f,fill=col,anchor='mm',stroke_width=4,stroke_fill=(0,0,0))
    for it in spec.get('cross',[]):
        x,y,r,t0=it
        if lt>t0:
            q=min(1,(lt-t0)/0.25); cd.line((C+x-r,C+y-r,C+x-r+2*r*q,C+y-r+2*r*q),fill=RED,width=22)
            if q>=1: cd.line((C+x+r,C+y-r,C+x-r,C+y+r),fill=RED,width=22)
    label=spec['label']
    if isinstance(label,list):
        label=[l for t_,l in label if lt>=t_][-1]
    lf=font('Mukta-ExtraBold.ttf',70)
    while cd.textlength(label,font=lf)>PS-140: lf=font('Mukta-ExtraBold.ttf',lf.size-2)
    tw=cd.textlength(label,font=lf); a=min(1,max(0,(lt-0.15)/0.25))
    y0=PS-150+int(30*(1-a))
    cd.rounded_rectangle(((PS-tw)/2-36,y0-4,(PS+tw)/2+36,y0+100),52,fill=(255,200,61,int(255*a)))
    cd.text((PS/2,y0+46),label,font=lf,fill=(15,15,20,int(255*a)),anchor='mm')
    return card.convert('RGB')

B='broll159/'
class VR:
    def __init__(s,name,t0): 
        s.p=subprocess.Popen(['ffmpeg','-loglevel','error','-ss',str(t0),'-i',B+name+'.mp4','-vf',f'scale={PS}:{PS}:force_original_aspect_ratio=increase,crop={PS}:{PS},fps={FPS}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
        s.last=None
    def get(s):
        b=s.p.stdout.read(PS*PS*3)
        if len(b)==PS*PS*3: s.last=Image.frombytes('RGB',(PS,PS),b)
        return s.last
readers={}
def vslot(k,name,label,off,lt):
    if k not in readers: readers[k]=VR(name,off+lt)
    im=readers[k].get().convert('RGBA')
    gr=Image.new('L',(1,PS)); gr.putdata([int(max(0,(y-PS*0.6)/(PS*0.4))*170) for y in range(PS)]); gr=gr.resize((PS,PS))
    im.paste((0,0,0),(0,0),gr)
    cd=ImageDraw.Draw(im)
    lf=font('Mukta-ExtraBold.ttf',70)
    tw=cd.textlength(label,font=lf); a=min(1,max(0,(lt-0.15)/0.25))
    y0=PS-150+int(30*(1-a))
    cd.rounded_rectangle(((PS-tw)/2-36,y0-4,(PS+tw)/2+36,y0+100),52,fill=(255,200,61,int(255*a)))
    cd.text((PS/2,y0+46),label,font=lf,fill=(15,15,20,int(255*a)),anchor='mm')
    return im.convert('RGB')
yy,xx=np.mgrid[0:H,0:W]; d=np.sqrt(((xx-W/2)/(W*0.75))**2+((yy-H/2)/(H*0.7))**2)
vig=Image.fromarray((np.clip(1-d**2*0.9,0.25,1)*255).astype(np.uint8))
mask=Image.new('L',(PS,PS),0); ImageDraw.Draw(mask).rounded_rectangle((0,0,PS-1,PS-1),46,fill=255)
# icon card background (radial navy gradient + soft gold rays)
cy,cx=np.mgrid[0:PS,0:PS]; rr=np.sqrt((cx-PS/2)**2+(cy-PS*0.45)**2)/(PS*0.75)
g=np.clip(1-rr,0,1)[...,None]
CARD=Image.fromarray((np.array([10,12,26])*(1-g)+np.array([46,40,70])*g).astype(np.uint8))
# ---------- icon drawing (supersampled 2x) ----------
S=2
def pop(lt): # scale-in bounce
    x=min(1,lt/0.35); return 1+0.15*math.sin(x*math.pi)*(1-x)+ (x-1)*0.0 if x<1 else 1.0
def icon(kind,label,lt,dur):
    im=Image.new('RGBA',(PS*S,PS*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    C=PS*S/2; CY=PS*S*0.42; sc=min(1,lt/0.3)*(1+0.12*math.sin(min(1,lt/0.3)*math.pi))
    def P(x,y): return (C+x*S*sc, CY+y*S*sc)
    def circ(x,y,r,**k): d.ellipse((*P(x-r,y-r),*P(x+r,y+r)),**k)
    def rect(x0,y0,x1,y1,**k): d.rounded_rectangle((*P(x0,y0),*P(x1,y1)),**k)
    def poly(pts,**k): d.polygon([P(x,y) for x,y in pts],**k)
    def line(pts,w,**k): d.line([P(x,y) for x,y in pts],width=int(w*S*sc) or 1,**k)
    def text(x,y,s,f,fill,anchor='mm',stroke=0): d.text(P(x,y),s,font=font(f[0],int(f[1]*S*max(sc,0.05))),fill=fill,anchor=anchor,stroke_width=int(stroke*S),stroke_fill=(0,0,0))
    if kind in ('clock','clock10','clockT'):
        circ(0,0,250,fill=(250,248,240),outline=GOLD,width=int(22*S))
        for i in range(12):
            a=i*math.pi/6; r0,r1=(200,232) if i%3 else (180,232)
            line([(r0*math.sin(a),-r0*math.cos(a)),(r1*math.sin(a),-r1*math.cos(a))],10 if i%3==0 else 5,fill=(30,30,40))
        am=lt*2*math.pi*0.9; ah=lt*2*math.pi*0.075+math.radians(240)
        line([(0,0),(120*math.sin(ah),-120*math.cos(ah))],18,fill=(30,30,40))
        line([(0,0),(190*math.sin(am),-190*math.cos(am))],10,fill=RED)
        circ(0,0,18,fill=(30,30,40))
        text(0,95,{'clock10':'10 PM','clockT':'TIME'}.get(kind,'8 HRS'),('Anton.ttf',64),(30,30,40))
    elif kind in ('mansion','mansion2','kalah'):
        rect(-300,-40,300,200,radius=8,fill=(245,235,210),outline=GOLD,width=int(8*S))
        poly([(-340,-40),(0,-250),(340,-40)],fill=(200,150,40))
        rect(-70,-160,70,-40,radius=4,fill=(245,235,210))
        for x in (-230,-120,90,200):
            rect(x-35,10,x+35,90,radius=4,fill=(255,215,90))
        rect(-45,80,45,200,radius=6,fill=(120,70,30))
        for k in range(7):
            ph=lt*3+k*1.7; x=-330+k*110; y=-230+60*math.sin(k*2.1)
            s_=18+12*abs(math.sin(ph))
            poly([(x,y-s_),(x+s_*0.3,y-s_*0.3),(x+s_,y),(x+s_*0.3,y+s_*0.3),(x,y+s_),(x-s_*0.3,y+s_*0.3),(x-s_,y),(x-s_*0.3,y-s_*0.3)],fill=(255,240,160))
        if kind=='kalah':
            for k,(x,y) in enumerate([(-200,-190),(220,-170)]):
                if int(lt*5+k)%3!=0: poly([(x,y-70),(x+40,y-10),(x+10,y-10),(x+40,y+60),(x-30,y-20),(x,y-20)],fill=(255,230,80))
            text(-270,-250,'!!',('Anton.ttf',110),RED)
        if lt>2.6 and kind=='mansion':
            q=min(1,(lt-2.6)/0.3)
            line([(-260,-220),(-260+520*q,-220+460*q)],34,fill=RED)
            if q>=1: line([(260,-220),(260-520*min(1,(lt-2.9)/0.3),-220+460*min(1,(lt-2.9)/0.3))],34,fill=RED)
            label='8 घंटे में कभी नहीं!'
    elif kind=='hours':
        n=int(8+min(8,max(0,(lt-0.15)*10)))
        circ(230,-210,70,fill=(250,240,200)); circ(265,-235,62,fill=(30,32,58))
        for k,(x,y) in enumerate([(-260,-230),(-180,-150),(-300,-110),(160,-60),(300,-80)]):
            r=5+3*math.sin(lt*4+k); circ(x,y,r,fill=(255,255,230))
        text(0,10,str(n),('Anton.ttf',330),GOLD,stroke=0)
        text(0,200,'घंटे रोज़',('Mukta-ExtraBold.ttf',80),WHITE)
    elif kind=='bed':
        rect(-320,40,320,120,radius=14,fill=(110,80,160))
        rect(-340,-60,-300,190,radius=10,fill=(150,110,60)); rect(300,20,340,190,radius=10,fill=(150,110,60))
        rect(-290,0,-150,50,radius=24,fill=(245,245,250))
        circ(-190,-20,48,fill=(240,200,160))
        rect(-150,10,300,70,radius=26,fill=(90,150,230))
        for k in range(3):
            ph=(lt*0.9+k*0.33)%1
            text(-60+k*90+ph*60,-90-k*60-ph*120,'Z',('Anton.ttf',70+k*25),(200,220,255,int(255*(1-ph))))
    elif kind=='father':
        beat=1+0.08*abs(math.sin(lt*math.pi*1.6))
        r=150*beat
        circ(-r*0.52,-60,r*0.62,fill=(220,50,70)); circ(r*0.52,-60,r*0.62,fill=(220,50,70))
        poly([(-r*1.08,-30),(r*1.08,-30),(0,r*1.25)],fill=(220,50,70))
        text(0,0,'माँ-बाप',('Mukta-ExtraBold.ttf',96),WHITE)
    elif kind=='tag':
        sw=math.radians(8*math.sin(lt*3))
        def rot(x,y): return (x*math.cos(sw)-y*math.sin(sw), x*math.sin(sw)+y*math.cos(sw)-60)
        pts=[(-230,-130),(170,-130),(280,0),(170,130),(-230,130)]
        poly([rot(x,y) for x,y in pts],fill=(255,200,61))
        hx,hy=rot(150,0); circ(hx,hy,26,fill=(10,12,26))
        x,y=rot(-40,0); text(x,y,'₹ ???',('Mukta-ExtraBold.ttf',130),(20,20,30))
        line([rot(150,0),(150,-300)],6,fill=(230,230,230))
    elif kind=='bag':
        rect(-200,-80,200,230,radius=26,fill=(200,40,70))
        line([(-100,-80),(-100,-150),(100,-150),(100,-80)],20,fill=(240,200,90))
        rect(-200,-20,200,20,radius=0,fill=(255,200,61))
        text(0,110,'पैक!',('Mukta-ExtraBold.ttf',110),WHITE)
        for k in range(6):
            a=k*math.pi/3+lt; rr_=300+20*math.sin(lt*5+k)
            circ(rr_*math.cos(a),40+rr_*0.7*math.sin(a),10,fill=GOLD)
    elif kind=='thermo':
        lvl=min(1,lt/1.6)
        rect(-50,-300,50,140,radius=50,fill=(240,240,245))
        circ(0,170,95,fill=RED)
        rect(-26,-260+300*(1-lvl)+0,26,150,radius=26,fill=RED)
        for k in range(6): line([(60,-240+k*60),(100,-240+k*60)],6,fill=(230,230,230))
        text(250,-120,f'{int(98+6*lvl)}°',('Anton.ttf',150),GOLD)
    elif kind=='rings':
        sh=8*math.sin(lt*3)
        circ(-90,30+sh,150,outline=GOLD,width=int(34*S)); circ(90,30-sh,150,outline=(225,228,240),width=int(34*S))
        poly([(60,-150-sh),(120,-150-sh),(150,-115-sh),(90,-60-sh),(30,-115-sh)],fill=(170,220,255))
        beat=1+0.1*abs(math.sin(lt*4))
        for k,(x,y) in enumerate([(-270,-200),(260,-230),(-300,180),(290,170)]):
            r=26*beat; circ(x-r*0.5,y,r*0.6,fill=(235,70,100)); circ(x+r*0.5,y,r*0.6,fill=(235,70,100)); poly([(x-r*1.05,y+6),(x+r*1.05,y+6),(x,y+r*1.2)],fill=(235,70,100))
    elif kind=='trophy':
        rise=max(0,1-lt/0.5)*80
        poly([(-170,-200+rise),(170,-200+rise),(130,0+rise),(-130,0+rise)],fill=GOLD)
        circ(0,-200+rise,170,fill=None) if False else None
        rect(-170,-230+rise,170,-190+rise,radius=10,fill=(255,215,90))
        circ(-200,-130+rise,55,outline=GOLD,width=int(22*S)); circ(200,-130+rise,55,outline=GOLD,width=int(22*S))
        rect(-30,0+rise,30,90+rise,radius=6,fill=(230,170,40)); rect(-130,90+rise,130,150+rise,radius=12,fill=(150,100,40))
        text(0,-110+rise,'1',('Anton.ttf',150),(150,100,40))
        text(0,230,'SUCCESS',('Anton.ttf',100),WHITE)
        for k in range(8):
            a=k*math.pi/4+lt*1.5; rr_=290+15*math.sin(lt*6+k)
            x,y=rr_*math.cos(a),-80+rr_*0.8*math.sin(a); s_=16
            poly([(x,y-s_),(x+s_*0.3,y-s_*0.3),(x+s_,y),(x+s_*0.3,y+s_*0.3),(x,y+s_),(x-s_*0.3,y+s_*0.3),(x-s_,y),(x-s_*0.3,y-s_*0.3)],fill=(255,240,160))
    elif kind=='mcq':
        rect(-340,-300,340,240,radius=26,fill=(248,248,252))
        text(0,-235,'Which one is correct?',('Anton.ttf',58),(30,30,50))
        opts=['(A)  Option 1','(B)  Option 2','(C)  Option 3','(D)  All of these']
        for k,o in enumerate(opts):
            y=-140+k*95; vis=lt>0.25+k*0.25
            if not vis: continue
            sel=(k==3 and lt>1.6)
            rect(-300,y-38,300,y+38,radius=18,fill=(255,200,61) if sel else (232,234,245))
            text(-270,y,o,('Anton.ttf',50),(30,30,50),anchor='lm')
            if sel: text(250,y,'✔' if False else 'सही',('Mukta-ExtraBold.ttf',46),(30,120,60))
    elif kind=='calendar':
        n=1+min(5,int(lt/0.28))
        rect(-230,-250,230,200,radius=30,fill=(248,248,252))
        rect(-230,-250,230,-140,radius=30,fill=RED); rect(-230,-170,230,-140,fill=RED)
        for x in (-130,130): rect(x-14,-290,x+14,-210,radius=12,fill=(200,205,220))
        text(0,-195,'महीना',('Mukta-ExtraBold.ttf',60),WHITE)
        flip=(lt%0.28)/0.28 if n<6 else 1
        text(0,40,str(n),('Anton.ttf',int(230*(0.85+0.15*min(1,flip*3)))),(30,30,50))
        if n>=6 and lt>1.9: label='दाना खत्म हो जाएगा!'
    elif kind=='angry':
        sh=8*math.sin(lt*30)*max(0,1-lt/1.5)
        circ(-90+sh,0,190,fill=(225,70,60))
        for sx in (-1,1):
            line([(-90+sh+sx*40,-80),(-90+sh+sx*120,-40)],18,fill=(40,20,20))
            circ(-90+sh+sx*75,-10,22,fill=(40,20,20))
        line([(-160+sh,100),(-90+sh,70),(-20+sh,100)],16,fill=(40,20,20))
        for k in range(3):
            ph=(lt*1.2+k*0.33)%1; r_=20+40*ph
            circ(-210+k*120,-230-ph*80,r_,fill=(230,230,240))
        bob=6*math.sin(lt*4)
        rect(80,-260+bob,320,-110+bob,radius=30,fill=(255,255,255))
        poly([(120,-120+bob),(160,-120+bob),(100,-60+bob)],fill=(255,255,255))
        text(200,-185+bob,'#@!%',('Anton.ttf',80),(200,40,40))
        if lt>2.4: label='ध्यान मत दीजिए!'
    elif kind=='scale':
        ang=0.25*math.sin(lt*2.2)*max(0.25,1-lt/3)
        line([(0,-200),(0,180)],22,fill=(200,205,220)); rect(-140,170,140,220,radius=14,fill=(200,205,220))
        circ(0,-200,26,fill=GOLD)
        L_=(-280*math.cos(ang),-200-280*math.sin(ang)); R_=(280*math.cos(ang),-200+280*math.sin(ang))
        line([L_,R_],18,fill=GOLD)
        for (px,py),kind2 in [(L_,'money'),(R_,'smile')]:
            line([(px,py),(px-90,py+150)],5,fill=(200,205,220)); line([(px,py),(px+90,py+150)],5,fill=(200,205,220))
            poly([(px-120,py+150),(px+120,py+150),(px+80,py+190),(px-80,py+190)],fill=(220,170,50))
            if kind2=='money':
                circ(px,py+90,62,fill=(80,170,90)); text(px,py+92,'₹',('Mukta-ExtraBold.ttf',90),WHITE)
            else:
                circ(px,py+90,62,fill=(255,210,70))
                circ(px-22,py+75,8,fill=(40,30,20)); circ(px+22,py+75,8,fill=(40,30,20))
                line([(px-28,py+105),(px,py+122),(px+28,py+105)],7,fill=(40,30,20))
        text(0,-300,'NOT EQUAL',('Anton.ttf',64),RED)
    elif kind=='hourglass':
        q=min(1,lt/2.6); rot=0
        rect(-200,-290,200,-250,radius=14,fill=(150,100,40)); rect(-200,250,200,290,radius=14,fill=(150,100,40))
        poly([(-160,-250),(160,-250),(14,0),(-14,0)],fill=(220,230,245)); poly([(-160,250),(160,250),(14,0),(-14,0)],fill=(220,230,245))
        h=230*(1-q)
        if h>6: poly([(-14-146*h/250,-h),(14+146*h/250,-h),(14,-4),(-14,-4)],fill=GOLD)
        hb=200*q
        if hb>4: poly([(-160+146*(1-hb/250)*0,250),(160,250),(14+146*(250-hb)/250,250-hb),(-14-146*(250-hb)/250,250-hb)],fill=GOLD)
        if q<1:
            for k in range(6): circ(0,(lt*600+k*45)%250,5,fill=(255,230,120))
        for x in (-230,230): line([(x,-250),(x,250)],12,fill=(150,100,40))
    elif kind=='gear':
        def gear(cx,cy,r,teeth,ang,col):
            pts=[]
            for k in range(teeth*2):
                a=ang+k*math.pi/teeth; rr_=r if k%2==0 else r*0.8
                a2=a+math.pi/teeth
                pts+=[(cx+rr_*math.cos(a),cy+rr_*math.sin(a)),(cx+rr_*math.cos(a2-0.0001),cy+rr_*math.sin(a2-0.0001))]
            poly(pts,fill=col); circ(cx,cy,r*0.35,fill=(30,32,58))
        gear(-110,-20,190,12,lt*2.2,GOLD); gear(170,-170,120,8,-lt*2.2*190/120+0.2,(210,215,230))
        # gear stick
        rect(150,40,190,230,radius=18,fill=(70,70,90)); circ(170,30,55,fill=(230,60,60))
        text(170,30,str(1+min(4,int(lt*2.5))),('Anton.ttf',60),WHITE)
    elif kind=='crown':
        bob=10*math.sin(lt*3)
        poly([(-260,120+bob),(-280,-120+bob),(-140,10+bob),(0,-200+bob),(140,10+bob),(280,-120+bob),(260,120+bob)],fill=GOLD)
        rect(-270,110+bob,270,180+bob,radius=12,fill=(230,170,40))
        for x,c in [(-140,(220,50,70)),(0,(60,140,240)),(140,(60,200,120))]: circ(x,145+bob,22,fill=c)
        for x,y in [(-280,-120),(0,-200),(280,-120)]: circ(x,y+bob,26,fill=(255,240,200))
        for k in range(6):
            ph=lt*3+k*1.3; x=-330+k*130; y=-270+40*math.sin(k*1.9); s_=14+10*abs(math.sin(ph))
            poly([(x,y-s_),(x+s_*0.3,y-s_*0.3),(x+s_,y),(x+s_*0.3,y+s_*0.3),(x,y+s_),(x-s_*0.3,y+s_*0.3),(x-s_,y),(x-s_*0.3,y-s_*0.3)],fill=(255,240,160))
    elif kind=='key':
        opened=lt>1.6
        # lock
        sh=-60 if opened else 0
        line([(70,-60+sh),(70,-170+sh),(250,-170+sh),(250,-60 if not opened else -110)],34,fill=(200,205,220))
        rect(30,-60,290,170,radius=24,fill=GOLD)
        circ(160,40,26,fill=(30,32,58)); rect(150,40,170,110,radius=6,fill=(30,32,58))
        # key ring with several keys, last one highlighted moving into lock
        circ(-200,-190,55,outline=(200,205,220),width=int(12*S))
        for k,a in enumerate([1.75,2.15,2.55]):
            x2,y2=-200+170*math.cos(a),-190+170*math.sin(a)
            line([(-200+55*math.cos(a),-190+55*math.sin(a)),(x2,y2)],18,fill=(150,155,175))
            circ(x2,y2,16,fill=(150,155,175))
        q=min(1,lt/1.4); kx=-200+330*q; ky=40
        circ(kx-140,ky,48,fill=(255,215,90)); circ(kx-140,ky,18,fill=(30,32,58))
        line([(kx-95,ky),(kx,ky)],24,fill=(255,215,90)); line([(kx-30,ky),(kx-30,ky+34)],14,fill=(255,215,90)); line([(kx-60,ky),(kx-60,ky+28)],14,fill=(255,215,90))
        if opened: text(0,-320,'खुल गया!',('Mukta-ExtraBold.ttf',90),(120,230,140))
    elif kind=='plane':
        # hospital badge
        circ(-210,120,110,fill=(250,250,252)); rect(-235,45,-185,195,radius=6,fill=RED); rect(-285,95,-135,145,radius=6,fill=RED)
        q=min(1,lt/2.8); px,py=-330+660*q,90-320*q
        for k in range(14):
            f_=k/14
            if f_<q: circ(-330+660*f_,90-320*f_,6,fill=(255,255,255))
        ang=math.atan2(-320,660)
        def R(x,y): return (px+x*math.cos(ang)-y*math.sin(ang), py+x*math.sin(ang)+y*math.cos(ang))
        poly([R(-120,-18),R(110,-18),R(150,0),R(110,18),R(-120,18)],fill=(235,240,250))
        poly([R(-10,0),R(40,0),R(-40,-130),R(-70,-130)],fill=(200,210,230))
        poly([R(-10,0),R(40,0),R(-40,130),R(-70,130)],fill=(200,210,230))
        poly([R(-120,0),R(-95,0),R(-125,-60),R(-140,-60)],fill=(200,210,230))
        text(170,-250,'USA',('Anton.ttf',90),GOLD)
    im=im.resize((PS,PS),Image.LANCZOS)
    card=CARD.copy().convert('RGBA'); card.alpha_composite(im)
    cd=ImageDraw.Draw(card)
    if label:
        lf=font('Mukta-ExtraBold.ttf',70)
        tw=cd.textlength(label,font=lf); a=min(1,max(0,(lt-0.15)/0.25))
        y0=PS-150+int(30*(1-a))
        cd.rounded_rectangle(((PS-tw)/2-36,y0-4,(PS+tw)/2+36,y0+100),52,fill=(255,200,61,int(255*a)))
        cd.text((PS/2,y0+46),label,font=lf,fill=(15,15,20,int(255*a)),anchor='mm')
    return card.convert('RGB')
# ---------- header / text box ----------
hdr=Image.new('RGBA',(W,H),(0,0,0,0)); hd=ImageDraw.Draw(hdr)
f1=font('Anton.ttf',46); tx='KHAN SIR  •  MOTIVATION'
tw=hd.textlength(tx,font=f1); hd.text(((W-tw)/2,60),tx,font=f1,fill=GOLD)
hd.line((80,92,(W-tw)/2-24,92),fill=GOLD,width=3); hd.line(((W+tw)/2+24,92,W-80,92),fill=GOLD,width=3)
f2=font('Mukta-ExtraBold.ttf',62); tx='हिरन तेज़ है, फिर भी क्यों पकड़ा जाता है?'
while hd.textlength(tx,font=f2)>960: f2=font('Mukta-ExtraBold.ttf',f2.size-2)
tw=hd.textlength(tx,font=f2); hd.text(((W-tw)/2,128),tx,font=f2,fill=WHITE,stroke_width=3,stroke_fill=(0,0,0))
BX0,BY0,BX1,BY1=60,PY+PS+40,W-60,1640
box=Image.new('RGBA',(W,H),(0,0,0,0)); bd=ImageDraw.Draw(box)
bd.rounded_rectangle((BX0,BY0,BX1,BY1),40,fill=(8,10,20,215),outline=GOLD,width=4)
bd.rounded_rectangle((BX0+60,BY0-26,BX0+330,BY0+26),26,fill=GOLD)
bd.text((BX0+92,BY0-22),'KHAN SIR',font=font('Anton.ttf',34),fill=(15,15,20))
bd.ellipse((BX0+70,BY0-8,BX0+84,BY0+6),fill=(220,30,30))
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
# typewriter click times (one per revealed cluster), for a soft click track
clicks=[]
for i,(a,b) in enumerate(T):
    n=len(clusters(TXT[i])); ty=min(max(b-a,0.12),0.4)
    clicks+= [a+ty*k/n for k in range(n)]
json.dump(clicks,open('ks189/clicks.json','w'))
if len(sys.argv)>1 and sys.argv[1]=='--clicks-only': sys.exit()
CUTS=[s for s,_,_ in SEG[1:-1]]
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
  '-i',U+'08bf4595-KS_189.mp3','-i','ks189/music.wav','-i','ks189/whoosh.wav','-i','ks189/clicks.wav',
  '-filter_complex','[1:a]aresample=48000,volume=1.15,asplit=2[v][vs];[2:a]volume=0.22[m];[m][vs]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=400[md];[v][md][3:a][4:a]amix=inputs=4:normalize=0,alimiter=limit=0.95[a]',
  '-map','0:v','-map','[a]','-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',str(DUR),'-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
rng=np.random.default_rng(1); parts=[(rng.uniform(0,W),rng.uniform(0,H),rng.uniform(2,6),rng.uniform(20,60),rng.uniform(0,6.28)) for _ in range(45)]
N=int(DUR*FPS) if len(sys.argv)<3 else int(sys.argv[2])
for fi in range(N):
    t=fi/FPS if len(sys.argv)<4 else float(sys.argv[3])
    k=max(j for j in range(len(SEG)-1) if SEG[j][0]<=t); st,kind,arg=SEG[k]; lt=t-st; dur=SEG[k+1][0]-st if SEG[k+1][0]<99 else DUR-st
    pk=arg if kind=='photo' else icon_bg_idx
    fr=bgs[pk].copy()
    pl=Image.new('RGBA',(W,H),(0,0,0,0)); pd=ImageDraw.Draw(pl)
    for x,y,r,sp,ph in parts:
        yy_=(y-sp*t)%H; a=int(90+70*math.sin(t*1.5+ph)); pd.ellipse((x-r,yy_-r,x+r,yy_+r),fill=(255,210,110,a))
    fr.paste(pl,(0,0),pl)
    fr=Image.composite(fr,Image.new('RGB',(W,H),(0,0,0)),vig)
    if kind=='photo':
        big=photos[arg]
        z=1.0+0.18*(lt/max(dur,1)) + 0.12*(1-ease(lt/0.45))
        cs=int(big.width/z*0.8)
        ox=(big.width-cs)/2+(12 if k%2 else -12)*lt; oy=(big.height-cs)/2-8*lt
        ox=max(0,min(big.width-cs,ox)); oy=max(0,min(big.height-cs,oy))
        slot=big.crop((int(ox),int(oy),int(ox)+cs,int(oy)+cs)).resize((PS,PS),Image.BICUBIC)
    else:
        slot=vslot(k,arg[0],arg[1],arg[2],lt) if kind=='video' else emo(arg,lt,dur) if kind=='emo' else icon(kind,arg,lt,dur)
    gl=Image.new('RGBA',(W,H),(0,0,0,0)); gd=ImageDraw.Draw(gl)
    gd.rounded_rectangle((PX-10,PY-10,PX+PS+10,PY+PS+10),56,fill=(255,190,60,150))
    gl=gl.filter(ImageFilter.GaussianBlur(22)); fr.paste(gl,(0,0),gl)
    fr.paste(slot,(PX,PY),mask)
    if lt<0.9:
        sw=Image.new('L',(PS,PS),0); sd=ImageDraw.Draw(sw); cx=-300+(PS+600)*ease(lt/0.9)
        sd.polygon([(cx,0),(cx+120,0),(cx-80,PS),(cx-200,PS)],fill=90); sw=sw.filter(ImageFilter.GaussianBlur(18))
        sw=ImageChops.multiply(sw,mask); fr.paste((255,240,210),(PX,PY),sw)
    if lt<0.12 and k>0:
        fr=Image.blend(fr,Image.new('RGB',(W,H),(255,255,255)),0.45*(1-lt/0.12))
    d=ImageDraw.Draw(fr)
    d.rounded_rectangle((PX,PY,PX+PS,PY+PS),46,outline=GOLD,width=5)
    d.rounded_rectangle((PX+30,PY+PS-26,PX+PS-30,PY+PS-18),4,fill=(255,255,255,90))
    d.rounded_rectangle((PX+30,PY+PS-26,PX+30+(PS-60)*min(1,t/AUDIO_END),PY+PS-18),4,fill=GOLD)
    fr.paste(hdr,(0,0),hdr); fr.paste(box,(0,0),box)
    pi=max(j for j in range(len(pages)) if T[pages[j][0]][0]-0.05<=t or j==0)
    fn,pos,size=L[pi]; d=ImageDraw.Draw(fr)
    nxt=T[pages[pi+1][0]][0]-0.05 if pi+1<len(pages) else 99
    alpha=1-ease((t-(nxt-0.15))/0.15) if t>nxt-0.15 else 1
    lastxy=None
    for w,i,x,y in pos:
        a,b=T[i]; ty=min(max(b-a,0.12),0.4)
        cl=clusters(w); n=len(cl) if t>=a+ty else int(len(cl)*max(0,(t-a))/ty)
        if t<a: n=0
        if n<=0: continue
        s=''.join(cl[:n]); base=w.rstrip(',.?!।…—! ')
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
    if fi%150==0: print(fi,flush=True)
p.stdin.close(); p.wait()
