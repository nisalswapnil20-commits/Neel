import subprocess,json,numpy as np,random
SR=48000
def load(f):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
voice=load("voice_n.wav"); voice=np.pad(voice,((0,max(0,int(137.8*SR)-len(voice))),(0,0)))
L=int(137.8*SR); out=np.zeros((L,2),np.float32)
clicks=[]
for i in ["1119","1381","1380","1371"]:
    a=load(f"sfx/{i}.mp3"); m=np.abs(a).max(1); s=max(0,int(np.argmax(m>m.max()*0.3))-int(0.003*SR))
    c=a[s:s+int(0.11*SR)]; c=c*np.linspace(1,0,len(c))[:,None]**2; clicks.append(c/np.abs(c).max())
random.seed(3); last=-1
for t in json.load(open("sched.json")):
    if t-last<0.055: continue
    last=t; c=random.choice(clicks)*random.uniform(0.025,0.04); i=int(t*SR); n=min(len(c),L-i)
    if n>0: out[i:i+n]+=c[:n]
sfx=out.copy()
m0=load("mus/682.mp3")[:int(110*SR)]; xf=int(3*SR); r=np.linspace(0,1,xf)[:,None]
mus=np.concatenate([m0[:-xf], m0[-xf:]*(1-r)+m0[:xf]*r, m0[xf:]])[:L]
env=np.ones(len(mus)); fi=int(1.5*SR); env[:fi]=np.linspace(0,1,fi); fo=int(3.0*SR); env[-fo:]=np.linspace(1,0,fo)
# duck music under voice
v=np.abs(voice[:L]).mean(1); win=int(0.3*SR); vs=np.convolve(v,np.ones(win)/win,'same')
duck=np.where(vs>0.01,0.4,1.0); duck=np.convolve(duck,np.ones(int(0.4*SR))/int(0.4*SR),'same')
mus=mus*(env*duck[:len(mus)]*0.14)[:,None]
mix=np.zeros((L,2),np.float32); mix[:len(voice[:L])]+=voice[:L]*1.0; mix[:len(mus)]+=mus; mix+=sfx
mix/=max(1.0,np.abs(mix).max()/0.97)
mix.astype(np.float32).tofile("mix.f32")
