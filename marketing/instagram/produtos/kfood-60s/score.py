"""Trilha instrumental sintetizada (120 BPM, comercial animada) -> score.wav (60 s)"""
import numpy as np, wave
from scipy.signal import lfilter
SR=48000; END=60.0; N=int(END*SR); out=np.zeros((N,2)); rng=np.random.default_rng(7)
def lp(x,fc): a=np.exp(-2*np.pi*fc/SR); return lfilter([1-a],[1,-a],x)
def hp(x,fc): return x-lp(x,fc)
def add(s,at,g=1.,pan=0.):
    i=int(at*SR); j=min(N,i+len(s))
    if i>=N: return
    s=s[:j-i]*g; out[i:j,0]+=s*np.sqrt((1-pan)/2); out[i:j,1]+=s*np.sqrt((1+pan)/2)
hz=lambda m:440*2**((m-69)/12)
def tone(f,d,kind):
    n=int(d*SR); x=np.arange(n)/SR
    if kind=='pluck': return (np.sin(2*np.pi*f*x)+.35*np.sin(4*np.pi*f*x)+.15*np.sign(np.sin(2*np.pi*f*x)))*np.exp(-x*8)*np.clip(x/.002,0,1)
    if kind=='bass': return (np.sin(2*np.pi*f*x)+.25*np.sin(4*np.pi*f*x))*np.exp(-x*3)*np.clip(x/.005,0,1)
    if kind=='pad': s=sum(np.sin(2*np.pi*(f+d_)*x+rng.random()*6) for d_ in (-.8,0,.8))/3; return lp(s,2200)*np.clip(x/.3,0,1)*np.clip((d-x)/.3,0,1)
    if kind=='stab': return (np.sign(np.sin(2*np.pi*f*x))*.5+np.sin(2*np.pi*f*x))*np.exp(-x*10)
def kick():
    n=int(.3*SR); x=np.arange(n)/SR; fr=48+110*np.exp(-x*35); return np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-x*10)
def clap():
    n=int(.18*SR); x=np.arange(n)/SR; return hp(rng.standard_normal(n),1400)*np.exp(-x*24)
def hat(o=False):
    n=int((.2 if o else .05)*SR); return hp(rng.standard_normal(n),7000)*np.exp(-np.linspace(0,5 if o else 8,n))
def ping(d=.18):
    n=int(d*SR); x=np.arange(n)/SR; return (np.sin(2*np.pi*1568*x)+np.sin(2*np.pi*2093*x)*.6)*np.exp(-x*18)
bpm=120; b=60/bpm
# 0-5: notificações + pulso tenso
for k in range(14): add(ping(),0.2+k*0.33+rng.random()*.08,.10,rng.uniform(-.7,.7))
t=0
while t<5:
    add(tone(hz(33),b*.9,'bass'),t,.35); add(hat(),t+b/2,.06); t+=b
# 5-15: batida menor (Am F C E)
prog=[(45,[57,60,64]),(41,[53,57,60]),(48,[55,60,64]),(40,[56,59,64])]
t=5.0; i=0
while t<15-0.01:
    r,ch=prog[i%4]; bar=4*b
    add(tone(hz(r),bar,'pad'),t,.0)
    for m in ch: add(tone(hz(m),bar,'pad'),t,.05)
    for k in range(4):
        add(kick(),t+k*b,.45); add(tone(hz(r-12+12),b*.8,'bass'),t+k*b+b/2,.22)
        if k%2: add(clap(),t+k*b,.15)
        add(hat(),t+k*b+b/2,.05)
    t+=bar; i+=1
# riser 13.5-15
n=int(1.5*SR); x=np.linspace(0,1,n); nz=rng.standard_normal(n); r_=np.zeros(n); seg=2400
for k in range(0,n,seg): r_[k:k+seg]=hp(nz[k:k+seg],300+6000*x[k]**2)
add(r_*x**2,13.5,.18)
# 15-55: maior animado (C G Am F)
prog=[(48,[60,64,67]),(43,[59,62,67]),(45,[57,60,64]),(41,[57,60,65])]
t=15.0; i=0
while t<55-0.01:
    r,ch=prog[i%4]; bar=4*b
    for m in ch: add(tone(hz(m),bar,'pad'),t,.045)
    for k in range(4):
        add(kick(),t+k*b,.5)
        if k%2: add(clap(),t+k*b,.17)
        add(hat(),t+k*b+b/2,.06); add(hat(),t+k*b+b/4*3,.03)
        add(tone(hz(r-12),b*.45,'bass'),t+k*b+b/2,.30); add(tone(hz(r-12),b*.45,'bass'),t+k*b,.22)
    mel=[ch[2]+12,ch[1]+12,ch[0]+12,ch[1]+12,ch[2]+12,ch[0]+24,ch[2]+12,ch[1]+12]
    if i%8>=2:
        for k,m in enumerate(mel): add(tone(hz(m),.25,'pluck'),t+k*b/2,.09,(-.3,.3)[k%2])
    add(tone(hz(ch[0]+12),.3,'stab'),t,.05)
    t+=bar; i+=1
# 55-60: final
def boom(d=3.):
    n=int(d*SR); x=np.arange(n)/SR; fr=60*np.exp(-x*3)+30; return np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-x*1.8)
add(boom(),55.0,.7)
for m in [48,55,60,64,67,72]: add(tone(hz(m),4.8,'pad'),55.05,.06)
for k,m in enumerate([72,76,79,84]): add(tone(hz(m),.8,'pluck'),55.1+k*.1,.08)
t=55.0
while t<59: add(kick(),t,.25); add(hat(),t+b/2,.04); t+=b
ir_n=int(1.2*SR); ir=rng.standard_normal(ir_n)*np.exp(-np.linspace(0,8,ir_n)); ir/=np.sqrt((ir**2).sum())
def conv(x):
    Ln=len(x)+ir_n-1; nf=1<<(Ln-1).bit_length(); return np.fft.irfft(np.fft.rfft(x,nf)*np.fft.rfft(ir,nf),nf)[:len(x)]
mix=out*.9+np.stack([conv(out[:,0]),conv(out[:,1])],1)*.22
f=np.ones(N); fo=int(1.2*SR); f[-fo:]=np.linspace(1,0,fo); mix*=f[:,None]
mix=mix/np.abs(mix).max()*10**(-3/20)
with wave.open('score.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix,-1,1)*32767).astype('<i2').tobytes())
print('ok')
