# original score, synthesised: 100 BPM, 1 beat = 0.6 s
import numpy as np, scipy.signal as ss, scipy.io.wavfile as w
SR=44100; B=.6; TOT=60*B+1.5; N=int(TOT*SR); rng=np.random.default_rng(3)
L=np.zeros(N);R=np.zeros(N);send=np.zeros(N)
hz=lambda m:440*2**((m-69)/12)
def put(x,t,g=1,pan=0,rv=.3):
    i=int(t*SR); x=x[:max(0,N-i)]*g; L[i:i+len(x)]+=x*(1-max(0,pan)); R[i:i+len(x)]+=x*(1+min(0,pan)); send[i:i+len(x)]+=x*rv
def tt(d): return np.arange(int(d*SR))/SR
def lp(x,f,o=2): return ss.sosfilt(ss.butter(o,f,fs=SR,output='sos'),x)
def hp(x,f): return ss.sosfilt(ss.butter(2,f,'high',fs=SR,output='sos'),x)
def pad(m,d,g,cut=900):
    t=tt(d); x=sum(ss.sawtooth(2*np.pi*hz(m)*(1+c)*t+rng.uniform(0,6)) for c in(-.004,-.0015,.002,.005))
    e=np.minimum(1,t/.5)*np.minimum(1,(d-t)/.6); return lp(x*e,cut)*g
def piano(m,d=2.2):
    t=tt(d); f=hz(m); return sum(np.sin(2*np.pi*f*k*(1+.0004*k*k)*t)*np.exp(-t*(1.6+.9*k))/k**1.3 for k in range(1,8))*np.minimum(1,t/.004)
def boom(d=2.5):
    t=tt(d); f=38+70*np.exp(-t*16); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*2.2); n=lp(rng.normal(size=len(t)),500)*np.exp(-t*9); return np.tanh(1.8*x+1.2*n)
def tom(d=.6,f0=75):
    t=tt(d); f=f0+60*np.exp(-t*30); return np.tanh(1.6*(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*8)+.5*lp(rng.normal(size=len(t)),1500)*np.exp(-t*35)))
def tick(): t=tt(.05); return hp(rng.normal(size=len(t)),3500)*np.exp(-t*130)+.6*np.sin(2*np.pi*2300*t)*np.exp(-t*160)
def shutter(): t=tt(.12); n=hp(rng.normal(size=len(t)),1800); return n*(np.exp(-t*200)+.6*np.exp(-np.maximum(0,t-.05)*160)*(t>.05))
def braam(m,d=2.4):
    t=tt(d); x=sum(ss.sawtooth(2*np.pi*hz(m+o)*(1+c)*t) for o in(0,12,7) for c in(-.003,.003)); return lp(np.tanh(x*.6),700)*np.minimum(1,t/.03)*np.exp(-t*1.3)
def riser(d):
    t=tt(d); n=rng.normal(size=len(t)); u=t/d; return hp(n,900)*u**3*.5+np.sin(2*np.pi*np.cumsum(120+700*u**2)/SR)*u**3*.3
# harmony per 4 beats: Dm Bb F C | ... 60 beats = 15 bars
bars=[(38,[62,65,69]),(38,[62,65,69]),(34,[62,65,70]),(41,[60,65,69]),(36,[60,64,67]),(38,[62,65,69]),(34,[62,65,70]),(31,[62,67,70]),(38,[62,65,69]),(34,[62,65,70]),(41,[60,65,69]),(36,[60,64,67]),(34,[62,65,70]),(36,[64,67,72]),(38,[62,66,69])]
for i,(b,ch) in enumerate(bars):
    t=i*4*B; I=[.5,.6,.7,.75,.85,.95,1,.5,.7,.75,.9,1.05,1.15,1.25,1.1][i]
    dark=8<=i<=10
    for m in ch: put(pad(m-12 if dark else m,4*B+.5,.035*I,700+900*I),t,1,rng.uniform(-.4,.4),.5)
    put(pad(b,4*B+.4,.07*I,320),t,1,0,.1)
    arp=[ch[0]+12,ch[1]+12,ch[2]+12,ch[1]+12] if i>=1 else [ch[2]+12]
    for k in range(4 if not dark else 2):
        if i==0 and k: continue
        put(piano(arp[k%len(arp)]),t+(k if not dark else k*2)*B,.13*(.7+.5*I),.3*(-1)**k,.6)
    if i>=11 and i<14:
        for k in range(16): put(piano(ch[k%3]+(12 if k%4<2 else 0),.5),t+k*B/4,.05*I,.5*(-1)**k,.4)
    if 2<=i<7 or 11<=i<14:
        for k in range(4): put(tom(),t+k*B,.35*I,0,.2)
        for k in (1.5,3.5,3.75): put(tom(.4,110),t+k*B,.2*I,.3,.3)
    if dark:
        put(tom(.9,45),t,.5,0,.4);put(tom(.9,45),t+.3*B,.32,0,.4);put(tom(.9,45),t+2*B,.5,0,.4);put(tom(.9,45),t+2.3*B,.32,0,.4)
import json
T=json.load(open('timeline.json'))
for s in T:
    t=s['b']*B
    if s.get('hit')=='boom': put(boom(),t,.62,0,.4)
    if s.get('hit')=='braam': put(boom(),t,.7,0,.4);put(braam(38),t,.3,0,.5)
    if s['b']>=8: put(shutter(),t,.10,.2,.15)
for k in range(8,24): 
    if k<20: put(tick(),k*B/1,.10,.3*(-1)**k,.3)
    if k<20: put(tick(),k*B+B/2,.05,-.3,.3)
for a,d in((0,8),(16,2),(28,4),(40,2),(50,6)):
    put(riser(d*B),a*B,.16,0,.3)
# train rumble under film
t=tt(4*B); put(lp(rng.normal(size=len(t)),260)*(.6+.4*ss.square(2*np.pi*5*t))*np.minimum(1,t)*np.minimum(1,(4*B-t)/.2),28*B,.3,0,.1)
ir=tt(2.8); 
def rev(s): n=rng.normal(size=len(ir))*np.exp(-ir*2.3); return ss.fftconvolve(s,lp(n,4500))[:N]*.012
sb=hp(send,150); L+=rev(sb);R+=rev(sb)
x=np.stack([L,R],1); fade=np.minimum(1,(TOT-np.arange(N)/SR)/2.0)[:,None]; x*=fade
x=np.tanh(x/np.percentile(abs(x),99.7)*.85)*.89
w.write('score.wav',SR,(x*32767).astype(np.int16)); print(TOT,np.sqrt((x**2).mean()))
