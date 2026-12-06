# Original lo-fi / warm piano bed, generated from scratch (no samples) -> royalty-free
import numpy as np, wave
SR=48000; DUR=22.0; N=int(SR*DUR); rng=np.random.default_rng(7)
L=np.zeros(N); R=np.zeros(N)
bpm=84; beat=60/bpm; bar=4*beat
def f(n): return 440*2**((n-69)/12)
def ep(freq,t0,dur,vel=0.3,pan=0.0):
    i0=int(t0*SR)
    if i0>=N: return
    n=int((dur+1.5)*SR); t=np.arange(n)/SR
    env=np.exp(-t*2.2)*np.minimum(1,t*200)
    rel=np.clip(1-(t-dur)/1.2,0,1); env*=np.where(t>dur,rel,1)
    trem=1+0.12*np.sin(2*np.pi*4.5*t)
    s=(np.sin(2*np.pi*freq*t)+0.35*np.sin(2*np.pi*2*freq*t)*np.exp(-t*4)+0.12*np.sin(2*np.pi*3*freq*t)*np.exp(-t*7))
    s*=env*trem*vel; e=min(N,i0+n); s=s[:e-i0]
    L[i0:e]+=s*(1-pan)/1.0; R[i0:e]+=s*(1+pan)/1.0
# Fmaj9 - Em7 - Dm9 - G13sus  (warm, playful)
prog=[[53,57,60,64,67],[52,55,59,62,67],[50,53,57,60,64],[43,53,57,59,64]]
bass=[41,40,38,43]
nb=int(DUR/bar)+1
for b in range(nb):
    t0=b*bar; ch=prog[b%4]
    for k,n in enumerate(ch[1:]):
        ep(f(n),t0+k*0.03,bar*0.9,0.11,pan=(k-2)*0.25)
    ep(f(n:=ch[1]+12),t0+2*beat,beat,0.05,0.3)
    # bass
    for bt in (0,2.5):
        i0=min(N-1,int((t0+bt*beat)*SR)); n=int(beat*1.4*SR); t=np.arange(n)/SR
        s=np.sin(2*np.pi*f(bass[b%4])*t)*np.exp(-t*2.5)*np.minimum(1,t*80)*0.33
        e=min(N,i0+n); L[i0:e]+=s[:e-i0]; R[i0:e]+=s[:e-i0]
    # simple melody (pentatonic bells) on 2nd half
    if b>=2:
        mel=[72,74,76,79,76,74,72,69]
        for j in range(0,8,2 if b%2 else 3):
            ep(f(mel[(j+b)%8]),t0+j*beat/2+beat/2,beat*0.4,0.045,pan=0.4*np.sin(j))
# drums from bar 1
def hit(t0,kind):
    i0=int(t0*SR)
    if i0>=N: return
    if kind=='k':
        n=int(0.35*SR);t=np.arange(n)/SR;fr=55+90*np.exp(-t*40)
        s=np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t*9)*0.42
    elif kind=='s':
        n=int(0.25*SR);t=np.arange(n)/SR
        s=(rng.standard_normal(n)*0.5+np.sin(2*np.pi*190*t))*np.exp(-t*22)*0.09
    else:
        n=int(0.06*SR);t=np.arange(n)/SR;s=rng.standard_normal(n)*np.exp(-t*90)*0.035
        s=np.diff(np.concatenate([[0],s]))*3
    e=min(N,i0+n); L[i0:e]+=s[:e-i0]; R[i0:e]+=s[:e-i0]*0.9
for b in range(1,nb):
    t0=b*bar
    for bt in (0,1.75,2.5): hit(t0+bt*beat,'k')
    for bt in (1,3): hit(t0+bt*beat,'s')
    for h in range(8): hit(t0+h*beat/2+(0.03 if h%2 else 0),'h')
# vinyl crackle + hiss
cr=np.zeros(N); idx=rng.integers(0,N,int(DUR*25)); cr[idx]=rng.uniform(-0.25,0.25,len(idx))
hiss=np.convolve(rng.standard_normal(N)*0.006,np.ones(8)/8,'same')
L+=cr+hiss; R+=cr*0.8+hiss
# simple reverb (feedback delays)
for d,g in ((0.031,0.35),(0.047,0.3),(0.071,0.25),(0.113,0.2)):
    k=int(d*SR); L[k:]+=g*R[:-k]*0.5; R[k:]+=g*L[:-k]*0.5
# lowpass warmth
def lp(x,a=0.35):
    y=np.empty_like(x); acc=0
    from scipy.signal import lfilter
    return lfilter([a],[1,a-1],x)
L=lp(L);R=lp(R)
t=np.arange(N)/SR; fade=np.clip(t/1.5,0,1)*np.clip((DUR-0.6-t)/2.0,0,1)
L*=fade;R*=fade; m=max(abs(L).max(),abs(R).max()); L/=m/0.8; R/=m/0.8
out=(np.stack([L,R],1)*32767).astype(np.int16)
w=wave.open('music.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(out.tobytes())
print('ok')
