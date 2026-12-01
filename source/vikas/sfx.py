import numpy as np,json,wave
sr=48000; T=61; out=np.zeros(int(sr*T))
m=json.load(open('meta.json')); rng=np.random.default_rng(3)
def click(seed):
    r=np.random.default_rng(seed); n=int(0.045*sr); t=np.arange(n)/sr
    x=r.standard_normal(n)*np.exp(-t*190)
    x=np.convolve(x,np.ones(3)/3,'same')            # soften
    body=np.sin(2*np.pi*(1800+r.random()*500)*t)*np.exp(-t*260)*0.6
    thud=np.sin(2*np.pi*140*t)*np.exp(-t*70)*0.5
    return (x*0.7+body+thud)*(0.75+0.25*r.random())
for i,c in enumerate(m['c']):
    s=int(c*sr); k=click(i); out[s:s+len(k)]+=k[:len(out)-s]*0.5
def whoosh(at):
    n=int(0.5*sr); t=np.arange(n)/sr; x=rng.standard_normal(n)
    # simple moving lowpass sweep via cumulative smoothing
    env=np.sin(np.pi*np.clip(t/0.5,0,1))**2
    y=np.convolve(x,np.ones(24)/24,'same')*env
    s=int((at-0.25)*sr); s=max(s,0); out[s:s+n]+=y[:len(out)-s]*1.2
for s in m['sc'][1:]: whoosh(s[0])
out=out/np.max(np.abs(out))*0.9
w=wave.open('sfx.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((out*32767).astype(np.int16).tobytes());w.close()
