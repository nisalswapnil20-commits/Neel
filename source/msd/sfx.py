import numpy as np,wave,json
from scipy.signal import lfilter,butter
SR=48000;DUR=37.6;N=int(SR*DUR);rng=np.random.default_rng(3);out=np.zeros(N)
K=json.load(open('keys.json'))
def add(s,t,g=1):
    i=int(t*SR);e=min(N,i+len(s));out[i:e]+=s[:e-i]*g
bh,ah=butter(2,[1800/(SR/2),9000/(SR/2)],'band')
def click(v):
    n=int(.05*SR);t=np.arange(n)/SR
    s=lfilter(bh,ah,rng.standard_normal(n))*np.exp(-t*260)*1.2
    s+=np.sin(2*np.pi*(150+rng.uniform(-20,20))*t)*np.exp(-t*90)*0.35   # thunk
    return s*v
last=-1
for t in K['keys']:
    if t-last<0.045: continue
    add(click(rng.uniform(.55,1.0)),t); last=t
bl,al=butter(2,[300/(SR/2),5000/(SR/2)],'band')
for c in K['cuts']:
    n=int(.45*SR);t=np.arange(n)/SR
    env=np.sin(np.pi*np.clip(t/.45,0,1))**2
    s=lfilter(bl,al,rng.standard_normal(n))*env*0.25
    add(s,c-.25)
def ding(t0,g):
    n=int(1.6*SR);t=np.arange(n)/SR;s=sum(a*np.sin(2*np.pi*f*t) for f,a in ((2093,1),(4186,.3),(3136,.25)))*np.exp(-t*3.2)*.18
    add(s,t0,g)
ding(1.12,1.0); ding(36.85,.8)
out/=max(1e-9,abs(out).max())/0.9
w=wave.open('sfx.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype(np.int16).tobytes())
print(len(K['keys']),'keys')
