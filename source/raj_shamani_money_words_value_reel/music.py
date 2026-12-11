import numpy as np, wave, unicodedata, importlib.util
SR=48000; D=31.44; n=int(SR*D); t=np.arange(n)/SR
rng=np.random.default_rng(3)
def note(f): return 440*2**((f-69)/12)
mus=np.zeros((n,2))
# NEW: soft piano-style arpeggios, Dm9 - Bbmaj7 - Fmaj7 - Cadd9 @ 76bpm
bpm=76; beat=60/bpm; bar=beat*4
chords=[[50,53,57,60,64],[46,50,53,57,62],[41,48,53,57,60],[48,52,55,62,67]]
def pluck(f,L,amp):
    tt=np.arange(L)/SR
    w=sum(np.sin(2*np.pi*f*h*tt)*np.exp(-tt*(2.2+1.6*h))/h**1.3 for h in range(1,6))
    return w*np.minimum(1,tt/0.004)*amp
for k in range(int(D/bar)+1):
    c=chords[k%4]; s0=k*bar
    if s0>=D: break
    # warm low pad (sine, slow swell)
    s=int(s0*SR); e=min(n,int((s0+bar)*SR)+SR//2); tt=np.arange(e-s)/SR
    env=np.minimum(1,tt/1.2)*np.exp(-np.maximum(0,tt-bar)*3)
    for m in c[:3]:
        w=np.sin(2*np.pi*note(m)*tt)*env*0.035
        mus[s:e,0]+=w; mus[s:e,1]+=w
    mus[s:e]+=(np.sin(2*np.pi*note(c[0]-12)*tt)*env*0.10)[:,None]
    # arpeggio in 8ths, up-down pattern, alternating pan
    pat=[0,2,4,3,1,3,4,2]
    for j,pi in enumerate(pat):
        st=s0+j*beat/2
        if st>=D: break
        p=int(st*SR); L=min(int(1.6*SR),n-p)
        x=pluck(note(c[pi]+12),L,0.09*(1.0 if j%4==0 else 0.75))
        pan=0.35 if j%2 else 0.65
        mus[p:p+L,0]+=x*(1-pan); mus[p:p+L,1]+=x*pan
# gentle heartbeat-style kick on beat 1 and soft shaker on offbeats
for b in np.arange(0,D,beat):
    i=round(b/beat)
    if i%4 in (0,):
        s=int(b*SR); L=min(int(0.3*SR),n-s); tt=np.arange(L)/SR
        mus[s:s+L]+=(np.sin(2*np.pi*(45+60*np.exp(-tt*25))*tt)*np.exp(-tt*10)*0.26)[:,None]
    s2=int((b+beat/2)*SR); L2=min(int(0.07*SR),n-s2)
    if L2>0: mus[s2:s2+L2]+=(rng.normal(0,1,L2)*np.exp(-np.arange(L2)/SR*60)*0.012)[:,None]
# riser + impact on stat moments
spec=importlib.util.spec_from_file_location("r","render.py")
# fade in/out
fade=np.minimum(1,t/1.5)*np.minimum(1,(D-t)/1.5); mus*=fade[:,None]
# typing clicks
import json
src=open("render.py").read(); S=eval(src[src.index("S=["):src.index("]\nHL=")+1][2:].replace("DUR","10.80"))
clk=np.zeros(n)
for s,e,words,st in S:
    for w,ws,we in words:
        cl=[c for c in w if not unicodedata.category(c).startswith("M") and c!="्"]
        for j in range(len(cl)):
            p=int((ws+(we-ws)*j/max(len(cl),1))*SR); L=min(int(0.03*SR),n-p)
            if L<=0: continue
            x=rng.normal(0,1,L)*np.exp(-np.arange(L)/SR*260); x=np.diff(np.r_[0,x])
            clk[p:p+L]+=x*0.10*rng.uniform(.6,1)
    if st:  # whoosh impact at stat
        p=int(st[2]*SR); L=min(int(0.5*SR),n-p); tt=np.arange(L)/SR
        mus[p:p+L]+=(np.sin(2*np.pi*(60*np.exp(-tt*6)+40)*tt)*np.exp(-tt*7)*0.35)[:,None]
    p=int(s*SR); L=min(int(0.4*SR),n-p)
    if s>0:
        x=np.cumsum(rng.normal(0,1,L)); x-=np.linspace(x[0],x[-1],L); x/=np.abs(x).max()+1e-9
        env=np.sin(np.pi*np.arange(L)/L); mus[p:p+L]+=(x*env*0.06)[:,None]
mus[:,0]+=clk; mus[:,1]+=clk
mus/=np.abs(mus).max(); mus*=0.9
with wave.open("music.wav","wb") as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mus*32767).astype(np.int16).tobytes())
