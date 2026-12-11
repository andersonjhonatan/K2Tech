"""Trilha corporativa sintetizada (100 BPM, piano + pad + batida leve). uso: score.py DUR SEED out.wav"""
import sys, numpy as np, wave
from scipy.signal import lfilter
END=float(sys.argv[1]); rng=np.random.default_rng(int(sys.argv[2])); OUT=sys.argv[3]
SR=48000; N=int(END*SR); out=np.zeros((N,2))
def lp(x,fc): a=np.exp(-2*np.pi*fc/SR); return lfilter([1-a],[1,-a],x)
def hp(x,fc): return x-lp(x,fc)
def add(s,at,g=1.,pan=0.):
    i=int(at*SR); j=min(N,i+len(s))
    if i>=N: return
    s=s[:j-i]*g; out[i:j,0]+=s*np.sqrt((1-pan)/2); out[i:j,1]+=s*np.sqrt((1+pan)/2)
hz=lambda m:440*2**((m-69)/12)
def tone(f,d,k):
    n=int(d*SR); x=np.arange(n)/SR
    if k=='piano': return (np.sin(2*np.pi*f*x)+.4*np.sin(4*np.pi*f*x)+.15*np.sin(6*np.pi*f*x))*np.exp(-x*3)*np.clip(x/.004,0,1)
    if k=='bass': return (np.sin(2*np.pi*f*x)+.2*np.sin(4*np.pi*f*x))*np.exp(-x*2.2)*np.clip(x/.006,0,1)
    if k=='pad': s=sum(np.sin(2*np.pi*(f+d_)*x+rng.random()*6) for d_ in (-.6,0,.6))/3; return lp(s,1600)*np.clip(x/.6,0,1)*np.clip((d-x)/.6,0,1)
def kick():
    n=int(.3*SR); x=np.arange(n)/SR; fr=50+90*np.exp(-x*30); return np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-x*10)
def snap():
    n=int(.15*SR); x=np.arange(n)/SR; return hp(rng.standard_normal(n),1800)*np.exp(-x*30)
def hat():
    n=int(.05*SR); return hp(rng.standard_normal(n),7000)*np.exp(-np.linspace(0,8,n))
prog=[(48,[60,64,67]),(43,[59,62,67]),(45,[57,60,64]),(41,[57,60,65])]
b=60/100; t=0; i=0
while t<END-2.5:
    r,ch=prog[i%4]; bar=4*b
    for m in ch: add(tone(hz(m),bar+.5,'pad'),t,.05)
    add(tone(hz(r-12),bar,'bass'),t,.22); add(tone(hz(r-12),b*1.5,'bass'),t+2.5*b,.14)
    arp=[ch[0]+12,ch[1]+12,ch[2]+12,ch[1]+12]*2
    for k,m in enumerate(arp): add(tone(hz(m),1.2,'piano'),t+k*b/2,.07,(-.3,.3)[k%2])
    if i>=1:
        for k in range(4):
            add(kick(),t+k*b,.32)
            if k%2: add(snap(),t+k*b,.10)
            add(hat(),t+k*b+b/2,.04)
    t+=bar; i+=1
for m in [48,55,60,64,67,72]: add(tone(hz(m),3.2,'pad'),END-3.2,.05)
for k,m in enumerate([72,76,79,84]): add(tone(hz(m),2,'piano'),END-3.2+k*.12,.07)
ir_n=int(1.4*SR); ir=rng.standard_normal(ir_n)*np.exp(-np.linspace(0,7,ir_n)); ir/=np.sqrt((ir**2).sum())
def conv(x):
    Ln=len(x)+ir_n-1; nf=1<<(Ln-1).bit_length(); return np.fft.irfft(np.fft.rfft(x,nf)*np.fft.rfft(ir,nf),nf)[:len(x)]
mix=out*.9+np.stack([conv(out[:,0]),conv(out[:,1])],1)*.3
f=np.ones(N); fi=int(.4*SR); fo=int(1.5*SR); f[:fi]=np.linspace(0,1,fi); f[-fo:]=np.linspace(1,0,fo); mix*=f[:,None]
mix=mix/np.abs(mix).max()*10**(-3/20)
with wave.open(OUT,'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix,-1,1)*32767).astype('<i2').tobytes())
print('ok',OUT)
