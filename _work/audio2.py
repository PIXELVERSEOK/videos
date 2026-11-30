# -*- coding: utf-8 -*-
"""Score original 128 BPM + diseño sonoro de montaje + la única pista de juego real (01_parte_006)."""
import json, numpy as np, wave
SR=48000
TL=json.load(open("/home/user/videos/_work/tmp/timeline.json"))
TOTAL=TL["total"]; BEAT=60/128.0
N=int(TOTAL*SR)+SR
rng=np.random.default_rng(1234)
def add(buf,sig,t,gain=1.0):
    i=int(t*SR)
    if i>=len(buf) or i<0: return
    j=min(len(buf),i+len(sig)); buf[i:j]+=sig[:j-i]*gain
def kick(dur=0.34,f0=148,f1=47,decay=9.0):
    n=int(dur*SR); t=np.arange(n)/SR
    ph=np.cumsum(2*np.pi*np.linspace(f0,f1,n)/SR)
    body=np.sin(ph)*np.exp(-t*decay); click=rng.normal(0,1,n)*np.exp(-t*260)*0.25
    return np.tanh((body+click)*1.4)*0.9
def sub(dur,f):
    n=int(dur*SR); t=np.arange(n)/SR
    return np.sin(2*np.pi*f*t)*np.minimum(1,t*90)*np.exp(-t*2.2)
def snare(dur=0.26):
    n=int(dur*SR); t=np.arange(n)/SR
    noise=np.convolve(rng.normal(0,1,n),np.ones(2)/2,"same")
    return np.tanh((noise*np.exp(-t*19)*0.75+np.sin(2*np.pi*196*t)*np.exp(-t*30)*0.45)*1.3)*0.5
def clap(dur=0.20):
    n=int(dur*SR); t=np.arange(n)/SR
    env=np.exp(-t*30)
    for d in (0.0,0.011,0.022): env+=np.exp(-np.maximum(0,t-d)*70)*0.6
    return rng.normal(0,1,n)*env*0.34
def hat(dur=0.05,open_=False):
    n=int(dur*SR); t=np.arange(n)/SR
    x=np.diff(np.concatenate([[0],rng.normal(0,1,n)]))
    return x*np.exp(-t*(28 if open_ else 90))*0.16
def pluck(f,dur,bright=0.6):
    n=int(dur*SR); t=np.arange(n)/SR; x=np.zeros(n)
    for h,a in enumerate([1.0,0.45,0.22,0.12,0.06],start=1):
        if f*h<12000: x+=a*np.sin(2*np.pi*f*h*t)
    return np.tanh(x*0.5)*np.exp(-t*(3.2+6*(1-bright)))*0.22
def pad(freqs,dur,cutoff=1500):
    n=int(dur*SR); t=np.arange(n)/SR
    x=sum(np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*1.003*t) for f in freqs)/len(freqs)
    a=np.exp(-2*np.pi*cutoff/SR); y=np.zeros(n); acc=0.0
    for i in range(n):
        acc=a*acc+(1-a)*x[i]; y[i]=acc
    return y*np.minimum(1,t/0.6)*np.minimum(1,(dur-t)/0.8)*0.16
def riser(dur,f0=220,f1=2600):
    n=int(dur*SR); t=np.arange(n)/SR
    ph=np.cumsum(2*np.pi*np.linspace(f0,f1,n)/SR)
    return (np.sin(ph)*0.5+np.sin(ph*1.5)*0.2+rng.normal(0,1,n)*0.35)*(t/dur)**2.2*0.30
def impact(dur=0.9):
    n=int(dur*SR); t=np.arange(n)/SR
    ph=np.cumsum(2*np.pi*np.linspace(110,34,n)/SR)
    return np.tanh((np.sin(ph)*np.exp(-t*5.5)+rng.normal(0,1,n)*np.exp(-t*38)*0.30)*1.2)*0.85
def whoosh(dur=0.42):
    n=int(dur*SR); t=np.arange(n)/SR; noise=rng.normal(0,1,n); out=np.zeros(n); acc=0.0
    for i in range(n):
        cut=0.02+0.45*(i/n)**2; acc=acc*(1-cut)+noise[i]*cut; out[i]=acc
    return out*np.sin(np.pi*t/dur)**2.4*1.5
CH=[(55.00,[220.00,261.63,329.63]),(43.65,[174.61,220.00,261.63]),
    (65.41,[196.00,261.63,329.63]),(49.00,[196.00,246.94,293.66])]
BARS=int(np.ceil(TOTAL/(BEAT*4)))+2
mix=np.zeros(N)
for b in range(BARS):
    t0=b*BEAT*4
    if t0>TOTAL: break
    add(mix,pad([n/2 for n in CH[(b//2)%4][1]],BEAT*4*1.05),t0,0.9)
for b in range(BARS):
    t0=b*BEAT*4
    for k in range(4):
        tt=t0+k*BEAT
        if tt<TOTAL-0.1: add(mix,kick(),tt,0.55 if tt>2.0 else 0.42)
for b in range(BARS):
    t0=b*BEAT*4
    for k in (1,3):
        tt=t0+k*BEAT
        if 1.0<tt<TOTAL-0.1: add(mix,snare(),tt,0.30); add(mix,clap(),tt,0.26)
for b in range(BARS):
    t0=b*BEAT*4
    for h in range(16):
        tt=t0+h*BEAT/4+(0.012 if h%2 else 0)
        if 0.8<tt<TOTAL-0.05: add(mix,hat(open_=(h%8==6)),tt,0.55 if h%2==0 else 0.34)
for b in range(BARS):
    t0=b*BEAT*4; root=CH[(b//2)%4][0]
    for k in range(8):
        tt=t0+k*BEAT/2
        s=sub(BEAT*0.48,root); n=len(s); g=np.ones(n); d=int(0.10*SR)
        g[:d]=np.linspace(0.25,1,d)
        if tt<TOTAL: add(mix,s*(0.5 if k%2 else 1.0)*g,tt,0.34)
pat=[0,2,1,3,2,1,1,2]
for b in range(BARS):
    t0=b*BEAT*4
    if t0<8.0: continue
    notes=CH[(b//2)%4][1]
    for k in range(16):
        tt=t0+k*BEAT/4
        note=notes[pat[k%len(pat)]%len(notes)]*(2 if k%8>=4 else 1)
        add(mix,pluck(note,BEAT*0.7,0.5 if k%4 else 0.75),tt,0.30)
MEL=[659.25,587.33,523.25,587.33,659.25,783.99,659.25,523.25]
for b in range(BARS):
    t0=b*BEAT*4
    if t0<22.0: continue
    for k in range(4):
        add(mix,pluck(MEL[(b*4+k)%len(MEL)],BEAT*1.6,0.8),t0+k*BEAT,0.26)
for b in range(7,BARS,8):
    t0=b*BEAT*4+BEAT*2
    for f in range(6): add(mix,snare(0.12),t0+f*BEAT*0.25,0.22)
seq=TL["seq"]; xfs=TL["xfs"]
for k in range(1,len(seq)):
    kind,path,dur,start=seq[k]; trans,tx=xfs[k-1]; tk=start+tx*0.5
    if trans=="fadeblack":
        add(mix,impact(1.0),max(0,tk-0.25),0.9); add(mix,riser(0.9),max(0,tk-0.95),0.55)
    elif trans=="fadegrays": add(mix,whoosh(0.34),tk-0.24,0.55)
    elif trans=="smoothup": add(mix,whoosh(0.30),tk-0.18,0.42); add(mix,impact(0.5),tk-0.10,0.32)
    elif trans=="hblur": add(mix,whoosh(0.34),tk-0.22,0.50)
    elif trans=="fade": add(mix,whoosh(0.26),tk-0.16,0.34)
    elif trans in ("smoothleft","smoothright"): add(mix,whoosh(0.26),tk-0.16,0.30)
game=np.zeros(N)
with wave.open("/home/user/videos/_work/tmp/src7.wav") as w:
    g=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    g=g.reshape(-1,2).mean(axis=1) if w.getnchannels()==2 else g
g=g/(np.sqrt((g**2).mean())+1e-9)*0.055
fi=int(0.25*SR); g[:fi]*=np.linspace(0,1,fi); g[-fi:]*=np.linspace(1,0,fi)
c7=[s for s in seq if s[1].endswith("c06.mp4")][0]
add(game,g[:int(c7[2]*SR)],c7[3],1.0)
music=mix[:int(TOTAL*SR)]; duck=np.ones(len(music))
a,b=int(c7[3]*SR),int(min(len(music),(c7[3]+c7[2])*SR)); ramp=int(0.4*SR)
duck[a:b]=0.55
if a-ramp>0: duck[a-ramp:a]=np.linspace(1,0.55,ramp)
if b+ramp<len(duck): duck[b:b+ramp]=np.linspace(0.55,1,ramp)
music*=duck
master=music*0.62+game[:len(music)]
master=np.tanh(master*1.08); master=master/max(1e-9,np.max(np.abs(master)))*0.84
f=int(0.85*SR); master[-f:]*=np.linspace(1,0,f)
master[:int(0.15*SR)]*=np.linspace(0,1,int(0.15*SR))
with wave.open("/home/user/videos/_work/tmp/master.wav","wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((master*32767).astype(np.int16).tobytes())
print("audio %.2f s · pico %.2f dBFS" % (TOTAL,20*np.log10(np.max(np.abs(master)))))
