# Synthesises an original cinematic score + typewriter foley, entirely in code
# (no third-party music => no Content ID claims), then writes music.wav and sfx.wav.
import numpy as np, json, sys, wave
cfg=json.load(open(sys.argv[3]))['audio'] if len(sys.argv)>3 else {'dur':20.33,'lift':9.55,'booms':[0,9.55,18.16],'risers':[[7.55,2.0],[16.55,1.6]],'ding':19.98}
SR=48000; DUR=cfg['dur']+0.3; N=int(SR*DUR); t=np.arange(N)/SR
rng=np.random.default_rng(7)
keys=json.load(open(sys.argv[1])); out=sys.argv[2]

def env_adsr(n,a,r):
    e=np.ones(n); na=int(a*SR); e[:na]=np.linspace(0,1,na); e*=np.exp(-np.arange(n)/SR/r); return e
def mtof(m): return 440*2**((m-69)/12)
def lowpass(x,fc):
    a=np.exp(-2*np.pi*fc/SR); y=np.empty_like(x); s=0.0
    for i in range(len(x)): s=(1-a)*x[i]+a*s; y[i]=s
    return y
def lp_fast(x,fc,passes=2):
    # one-pole via cumulative filter using scipy-free trick: lfilter equivalent
    a=np.exp(-2*np.pi*fc/SR)
    for _ in range(passes):
        y=np.zeros_like(x);
        # vectorised block recursion
        blk=4096; s=0.0
        for b in range(0,len(x),blk):
            seg=x[b:b+blk]; k=np.arange(len(seg))
            pw=a**k
            y[b:b+blk]=(1-a)*np.convolve(seg,a**np.arange(len(seg)))[:len(seg)]+s*a*pw
            s=y[b+len(seg)-1]
        x=y
    return x

music=np.zeros((N,2))
def add(sig,start,pan=0.0,gain=1.0):
    i=int(start*SR); n=min(len(sig),N-i)
    if n<=0: return
    music[i:i+n,0]+=sig[:n]*gain*np.sqrt(0.5*(1-pan)); music[i:i+n,1]+=sig[:n]*gain*np.sqrt(0.5*(1+pan))

def piano(m,dur=3.5,vel=1.0):
    n=int(dur*SR); tt=np.arange(n)/SR; f=mtof(m); s=np.zeros(n)
    for h,amp,dec in [(1,1,1.6),(2,0.45,0.9),(3,0.22,0.6),(4,0.12,0.4),(5,0.06,0.3)]:
        s+=amp*np.sin(2*np.pi*f*h*tt*(1+0.0004*h))*np.exp(-tt/dec)
    s*=np.minimum(1,tt/0.004)*vel
    return s*0.18

def pad(ms,dur):
    n=int(dur*SR); tt=np.arange(n)/SR; s=np.zeros(n)
    for m in ms:
        for d in (-0.08,0.0,0.07):
            f=mtof(m+d*0.1)*(1+d*0.004)
            ph=2*np.pi*f*tt
            s+=np.sin(ph)+0.35*np.sin(2*ph)+0.15*np.sin(3*ph)
    e=np.minimum(1,tt/1.2)*np.minimum(1,(dur-tt)/1.0); s*=e
    return s/(len(ms)*3)*0.11

# chord progression (A minor, emotional): Am - F - C - G ; then lift F - G - Am - C
AM,F,CC,G=([57,60,64],45),([53,57,60],41),([55,60,64],48),([55,59,62],43)
LIFT=cfg['lift']; prog=[]; st=0.0; k=0
while st<LIFT-0.5: prog.append((st,)+[AM,F,CC,G][k%4]); st+=2.55; k+=1
st=LIFT; k=0
while st<DUR-2.0: prog.append((st,)+[F,G,AM,CC][k%4]); st+=2.4; k+=1
prog.append((st,[60,64,67],36))
for i,(st,ch,bass) in enumerate(prog):
    nxt=prog[i+1][0] if i+1<len(prog) else DUR
    add(pad(ch,nxt-st+1.0),st,0,1.0 if st<LIFT else 1.35)
    add(piano(bass-12+12,4,0.8),st,-0.2,0.9)
    # arpeggio
    arp=[ch[0]+12,ch[1]+12,ch[2]+12,ch[1]+12]
    step=(nxt-st)/4 if st<LIFT else (nxt-st)/6
    k=0; tt0=st
    while tt0<nxt-0.05:
        add(piano(arp[k%4]+(12 if (st>=LIFT and k%6==5) else 0),2.5,0.55+0.1*(k%2)),tt0,0.35*((-1)**k),1.0)
        tt0+=step; k+=1

# sub boom + riser on key moments
def boom(f0=55,dur=2.2):
    n=int(dur*SR); tt=np.arange(n)/SR; f=f0*(1+1.5*np.exp(-tt*18))
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*2.2)*0.55
def riser(dur):
    n=int(dur*SR); tt=np.arange(n)/SR; x=rng.standard_normal(n)
    x=lp_fast(x,3000,1)-lp_fast(x,600,1)
    return x*(tt/dur)**2.5*0.25
def whoosh(dur=0.5):
    n=int(dur*SR); tt=np.arange(n)/SR; x=rng.standard_normal(n)
    x=lp_fast(x,2500,1); e=np.sin(np.pi*np.minimum(1,tt/dur))**2
    return x*e*0.35
for bt in cfg['booms']: add(boom(),bt,0,1.0)
for rs,rd in cfg['risers']: add(riser(rd),rs,0,0.95)
for ct in json.load(open(sys.argv[3]))['cuts'] if len(sys.argv)>3 else []: add(whoosh(0.45),ct-0.25,0,0.55)

# gentle reverb (multi-tap feedback delay)
def reverb(x):
    y=x.copy()
    for d,g in [(0.031,0.35),(0.047,0.3),(0.071,0.25),(0.113,0.2),(0.173,0.16),(0.251,0.12),(0.367,0.09)]:
        k=int(d*SR); y[k:]+=x[:-k]*g
    return y
music[:,0]=reverb(music[:,0]); music[:,1]=reverb(np.roll(music[:,1],int(0.011*SR)))
fade=np.minimum(1,t/0.4)*np.clip((DUR-0.2-t)/1.2,0,1); music*=fade[:,None]

# typewriter foley
sfx=np.zeros((N,2))
def click(v=1.0):
    n=int(0.05*SR); tt=np.arange(n)/SR; x=rng.standard_normal(n)
    hp=x-lp_fast(x,1800,1)
    body=np.sin(2*np.pi*(1900+rng.uniform(-200,200))*tt)*np.exp(-tt*160)
    return (hp*np.exp(-tt*220)*0.6+body*0.35+np.sin(2*np.pi*180*tt)*np.exp(-tt*90)*0.4)*v*0.32
for c in keys['chars']:
    i=int(c*SR); s=click(rng.uniform(0.7,1.0)); n=min(len(s),N-i)
    p=rng.uniform(-0.3,0.3); sfx[i:i+n,0]+=s[:n]*(1-p); sfx[i:i+n,1]+=s[:n]*(1+p)
def ding():
    n=int(0.9*SR); tt=np.arange(n)/SR
    return (np.sin(2*np.pi*2093*tt)+0.4*np.sin(2*np.pi*4186*tt))*np.exp(-tt*5)*0.07
for lt in keys['lines']:
    i=int(lt*SR); n=int(0.06*SR); x=rng.standard_normal(n)*np.exp(-np.arange(n)/SR*60)*0.12
    sfx[i:i+n]+=x[:,None]
i=int(cfg['ding']*SR); d=ding()[:N-i]; sfx[i:i+len(d)]+=d[:,None]

def wr(fn,x):
    x=np.clip(x,-1,1); w=wave.open(fn,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
wr(out+'/music.wav',music/np.max(np.abs(music))*0.9); wr(out+'/sfx.wav',sfx/max(1e-9,np.max(np.abs(sfx)))*0.9)
print('ok')
