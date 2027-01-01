# Original synthesized background music (royalty-free, made here) + whooshes
import numpy as np, wave
SR=48000; DUR=62.9
t=np.arange(int(SR*DUR))/SR
out=np.zeros_like(t)
def n2f(n): return 440*2**((n-69)/12)
bpm=84; beat=60/bpm; bar=4*beat
prog=[[45,57,60,64],[41,53,57,60],[48,55,60,64],[43,55,59,62]]  # Am F C G
rng=np.random.default_rng(3)
# pads
for i in range(int(DUR/bar)+1):
    ch=prog[i%4]; s=int(i*bar*SR); e=min(len(t),int((i+1)*bar*SR+SR*0.8))
    tt=np.arange(e-s)/SR
    env=np.minimum(tt/0.9,1)*np.exp(-np.maximum(tt-bar,0)*4)
    for k,n in enumerate(ch):
        f=n2f(n); amp=0.07 if k==0 else 0.045
        sig=sum(np.sin(2*np.pi*f*d*tt+ph) for d,ph in [(1,0),(1.003,1),(0.997,2)])/3
        sig+=0.25*np.sin(2*np.pi*2*f*tt)
        out[s:e]+=amp*env*sig
    # sub bass
    f=n2f(ch[0]-12); out[s:e]+=0.10*env*np.sin(2*np.pi*f*tt)
# piano-ish arpeggio (8th notes) starting bar 1
for i in range(int(DUR/(beat/2))):
    st=i*beat/2
    if st<bar*0.5: continue
    ch=prog[int(st/bar)%4]; pat=[0,1,2,3,2,1,3,2]
    n=ch[1:][pat[i%8]%3]+12
    s=int(st*SR); e=min(len(t),s+int(SR*1.6)); tt=np.arange(e-s)/SR
    f=n2f(n); env=np.exp(-tt*3.2)*np.minimum(tt/0.005,1)
    sig=np.sin(2*np.pi*f*tt)+0.35*np.sin(2*np.pi*2*f*tt)*np.exp(-tt*6)+0.12*np.sin(2*np.pi*3*f*tt)*np.exp(-tt*9)
    out[s:e]+=0.05*env*sig
# soft kick on beats from bar 2 (build)
for i in range(int(DUR/beat)):
    st=i*beat
    if st<bar*2: continue
    s=int(st*SR); e=min(len(t),s+int(SR*0.35)); tt=np.arange(e-s)/SR
    f=50+60*np.exp(-tt*30); out[s:e]+=0.16*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*9)
# simple reverb (feedback delays)
rev=out.copy()
for d,g in [(0.113,0.35),(0.171,0.3),(0.237,0.25),(0.331,0.2)]:
    k=int(d*SR); r=np.zeros_like(out); r[k:]=out[:-k]*g; rev+=r
out=rev
# fade in/out
out*=np.minimum(t/1.0,1)*np.clip((DUR-t)/1.5,0,1)
out/=np.abs(out).max(); out*=0.9
# whooshes at cuts
wh=np.zeros_like(t)
for c in [2.12,4.36,5.86,10.36,14.66,16.36,17.12,19.94,22.08,25.22,27.14,29.06,31.42,36.38,39.94,43.2,45.2,47.2,49.04,50.48,52.26,56.96,59.2]:
    s=int((c-0.35)*SR); L=int(0.6*SR); tt=np.arange(L)/SR
    noise=rng.standard_normal(L)
    # crude band sweep: moving average of varying length
    env=np.sin(np.pi*tt/0.6)**2
    sm=np.convolve(noise,np.ones(6)/6,'same')
    wh[s:s+L]+=0.12*env*sm
st=np.stack([out,out],1)

def w(name,a):
    a=np.clip(a,-1,1); x=wave.open(name,'wb'); x.setnchannels(2); x.setsampwidth(2); x.setframerate(SR); x.writeframes((a*32767).astype('<i2').tobytes()); x.close()
w('ks200/music.wav',st); w('ks200/whoosh.wav',np.stack([wh,wh],1))
