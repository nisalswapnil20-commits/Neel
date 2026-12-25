from PIL import Image, ImageDraw, ImageFont, ImageFilter
U='/root/.claude/uploads/e915a7f8-00da-58f8-b6c2-83cc5a049c65/'
W,H=1080,1920; G=(255,200,61)
f=lambda n,s: ImageFont.truetype('fonts/'+n,s,layout_engine=ImageFont.Layout.RAQM)
im=Image.open(U+'78ab9db0-image.png').convert('RGB').crop((0,240,941,1181))
bg=im.resize((270,270)).filter(ImageFilter.GaussianBlur(5)).resize((H,H)).crop(((H-W)//2,0,(H-W)//2+W,H))
bg=Image.blend(bg,Image.new('RGB',(W,H),(8,10,18)),0.75)
ph=im.resize((980,980),Image.LANCZOS); m=Image.new('L',(980,980),0); ImageDraw.Draw(m).rounded_rectangle((0,0,979,979),50,fill=255)
g=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(g).rounded_rectangle((40,190,1040,1190),60,fill=(255,190,60,170)); g=g.filter(ImageFilter.GaussianBlur(25)); bg.paste(g,(0,0),g)
bg.paste(ph,(50,200),m); d=ImageDraw.Draw(bg); d.rounded_rectangle((50,200,1030,1180),50,outline=G,width=6)
fa=f('Anton.ttf',64); t='KHAN SIR'; d.text(((W-d.textlength(t,font=fa))/2,80),t,font=fa,fill=G)
d.rounded_rectangle((40,1230,1040,1720),44,fill=(8,10,20,230),outline=G,width=5)
for y,t,c,s in [(1268,'फिर आ गया',(255,255,255),120),(1418,'शादी-ब्याह का मौसम!',G,120),(1592,'देर से कामयाबी की कीमत चुकानी पड़ती है',(255,255,255),56)]:
    fn=f('Mukta-ExtraBold.ttf',s)
    while d.textlength(t,font=fn)>900: s-=2; fn=f('Mukta-ExtraBold.ttf',s)
    x=(W-d.textlength(t,font=fn))/2; d.text((x,y),t,font=fn,fill=c,stroke_width=4,stroke_fill=(0,0,0))
bg.save('/home/user/Neel/output/KhanSir_Shaadi_Mausam_Thumbnail.png')
