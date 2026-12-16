import numpy as np, json, wave, subprocess, sys
d=sys.argv[1]; SR=48000; T=33.6; N=int(SR*T); rng=np.random.default_rng(7)
t=np.arange(N)/SR
def note(f,dur,amp=1,dec=2.2):
    n=int(dur*SR); tt=np.arange(n)/SR
    s=sum((0.6**(h-1))*np.sin(2*np.pi*f*h*tt+h) for h in range(1,6))
    env=np.minimum(1,tt/0.008)*np.exp(-tt*dec)
    return amp*s*env
def add(buf,x,at):
    i=int(at*SR); j=min(len(buf),i+len(x)); 
    if i<len(buf): buf[i:j]+=x[:j-i]
mid=lambda m:440*2**((m-69)/12)
mus=np.zeros(N)
bpm=96; beat=60/bpm; bar=4*beat
chords=[[48,52,55],[55,59,62],[57,60,64],[53,57,60]]*2+[[48,52,55]]
for k,ch in enumerate(chords):
    t0=k*bar
    add(mus,note(mid(ch[0]-24),bar*1.2,0.5,0.9),t0)          # bass
    for m in ch: add(mus,note(mid(m),bar*1.1,0.16,0.7),t0)   # block chord
    arp=[ch[0]+12,ch[1]+12,ch[2]+12,ch[1]+12]*2
    for e,m in enumerate(arp): add(mus,note(mid(m),1.6,0.13,2.6),t0+e*beat/2+0.002*e)
    # pad
    n=int(bar*SR*1.05);tt=np.arange(n)/SR
    pad=sum(np.sin(2*np.pi*mid(m)*tt*(1+0.002*np.sin(tt*3)))+np.sin(2*np.pi*mid(m)*1.003*tt) for m in ch)
    add(mus,0.05*pad*np.sin(np.pi*np.minimum(1,tt/(bar*1.05))),t0)
# drums
rngd=np.random.default_rng(3)
def kick():
    n=int(0.35*SR);tt=np.arange(n)/SR
    return np.sin(2*np.pi*(45+90*np.exp(-tt*28))*tt)*np.exp(-tt*9)
def clap():
    n=int(0.25*SR);tt=np.arange(n)/SR;x=rngd.standard_normal(n)
    return np.convolve(x,[1,-0.95],'same')*np.exp(-tt*18)*0.35
def hat():
    n=int(0.06*SR);tt=np.arange(n)/SR;x=rngd.standard_normal(n)
    return np.convolve(x,[1,-1],'same')*np.exp(-tt*70)*0.12
drum=np.zeros(N);b0=bar
nb=int((T-1.5-b0)/beat)
for b in range(nb):
    tb=b0+b*beat
    add(drum,kick()*0.9,tb)
    if b%2==1: add(drum,clap(),tb)
    add(drum,hat(),tb); add(drum,hat()*0.6,tb+beat/2)
# reverb
ir_n=int(2.4*SR); ir=rng.standard_normal(ir_n)*np.exp(-np.arange(ir_n)/SR*2.6); ir[0]=4
from numpy.fft import rfft,irfft
L=1<<int(np.ceil(np.log2(N+ir_n)))
wet=irfft(rfft(mus,L)*rfft(ir,L),L)[:N]
mus=mus+0.35*wet/np.abs(wet).max()*np.abs(mus).max()
mus*=np.minimum(1,t/1.0)*np.clip((T-t)/1.2,0,1)
mus/=np.abs(mus).max()
drum*=np.clip((T-1.2-t)/1.0,0,1)
mus=0.75*mus+0.45*drum/np.abs(drum).max()
# voice envelope for ducking
v=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',d+'/voice.wav','-ac','1','-ar',str(SR),'-f','s16le','-']),np.int16).astype(float)/32768
v=np.pad(v,(0,max(0,N-len(v))))[:N]
w=int(0.25*SR); env=np.sqrt(np.convolve(v*v,np.ones(w)/w,'same'))
duck=1-0.45*np.clip(env/0.05,0,1)
mus*=duck
sfx=np.zeros(N)
# typewriter keys
keys=json.load(open(d+'/keys.json'))+[33.6-1.6+0.04*i for i in range(23)]
for k,kt in enumerate(keys):
    n=int(0.035*SR); tt=np.arange(n)/SR
    click=rng.standard_normal(n)*np.exp(-tt*260)
    click=np.convolve(click,[1,-0.9],'same')       # brighten
    thock=np.sin(2*np.pi*(180+40*rng.random())*tt)*np.exp(-tt*120)
    add(sfx,(0.05*click+0.045*thock)*(0.7+0.5*rng.random()),kt+0.004*rng.random())
# whooshes on cuts
for ct in [4.84,9.38,12.38,16.16,19.98,22.82,27.08,29.92]:
    n=int(0.5*SR); tt=np.arange(n)/SR; x=rng.standard_normal(n)
    x=np.convolve(x,np.ones(40)/40,'same'); e=np.sin(np.pi*tt/0.5)**2
    add(sfx,0.55*x*e,ct-0.3)
# impacts
for it in [11.38,31.20]:
    n=int(1.6*SR); tt=np.arange(n)/SR
    boom=np.sin(2*np.pi*(55*np.exp(-tt*3)+38)*tt)*np.exp(-tt*2.5)
    hit=rng.standard_normal(n)*np.exp(-tt*30)*0.3
    add(sfx,0.9*boom+hit,it)
    n=int(0.8*SR); tt=np.arange(n)/SR; r=rng.standard_normal(n); r=np.convolve(r,np.ones(25)/25,'same')
    add(sfx,0.5*r*(tt/0.8)**3,it-0.8)
# bell ding
for bt in [33.6-0.75]:
    n=int(2.0*SR); tt=np.arange(n)/SR
    add(sfx,0.25*(np.sin(2*np.pi*2093*tt)+0.5*np.sin(2*np.pi*4186*tt*1.01))*np.exp(-tt*3),bt)
out=0.22*mus+0.35*sfx
w_=wave.open(d+'/bed.wav','w');w_.setnchannels(1);w_.setsampwidth(2);w_.setframerate(SR)
w_.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes());w_.close()
print('peak',np.abs(out).max())
