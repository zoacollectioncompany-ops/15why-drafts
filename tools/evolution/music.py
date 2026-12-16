import numpy as np, wave, sys
import os
SR=44100; BPM=float(os.environ.get('BPM',120)); B=60/BPM; DUR=float(sys.argv[2]) if len(sys.argv)>2 else 24.0
N=int(SR*DUR); L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7)
def add(sig,t,g=1.0,pan=0.0):
    i=int(t*SR); j=min(N,i+len(sig))
    if i>=N: return
    s=sig[:j-i]*g; L[i:j]+=s*(1-pan)/1; R[i:j]+=s*(1+pan)/1
def env(n,a=0.005,d=0.2):
    t=np.arange(n)/SR; e=np.minimum(1,t/a)*np.exp(-t/d); return e
def kick():
    n=int(.45*SR); t=np.arange(n)/SR; f=45+110*np.exp(-t*28); ph=2*np.pi*np.cumsum(f)/SR
    return np.tanh(2.2*np.sin(ph)*np.exp(-t*6.5))
def clap():
    n=int(.3*SR); x=rng.standard_normal(n); e=np.zeros(n)
    for k in (0,.011,.022): i=int(k*SR); e[i:]+=np.exp(-np.arange(n-i)/SR/.06)
    x=np.diff(np.concatenate([[0],x])); return x*e*.35
def hat(op=False):
    n=int((.18 if op else .05)*SR); x=np.diff(np.concatenate([[0],rng.standard_normal(n)]))
    return x*env(n,.001,.06 if op else .015)*.25
def note(f,n,shape='saw',d=.3):
    t=np.arange(n)/SR
    if shape=='saw':
        s=sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,9))*.5
        s+=sum(np.sin(2*np.pi*f*1.006*k*t)/k for k in range(1,9))*.5
    else: s=np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t)
    return s*env(n,.004,d)
def hz(m): return 440*2**((m-69)/12)
prog=[(57,[57,60,64]),(53,[53,57,60]),(48,[48,52,55]),(55,[55,59,62])]  # Am F C G
DROP=float(os.environ.get('DROP',4.0)); END=float(sys.argv[3]) if len(sys.argv)>3 else DUR-2*B
bars=int(np.ceil(DUR/(4*B)))
for b in range(bars):
    t0=b*4*B; root,ch=prog[b%4]
    # pad (whole song, quieter in intro)
    n=int(4*B*SR); t=np.arange(n)/SR
    pad=sum(np.sin(2*np.pi*hz(m)*t+np.sin(2*np.pi*.3*t)) for m in ch)*.05
    pad*=np.minimum(1,t/.4)*np.minimum(1,(4*B-t)/.3)
    add(pad,t0,1.0 if t0<DROP else .7)
    for k in range(4):
        tb=t0+k*B
        if tb<DROP:
            add(hat(),tb+B/2,.6)
            continue
        if tb>=END: break
        add(kick(),tb,.9)
        if k in(1,3): add(clap(),tb,1.0)
        add(hat(),tb+B/2,1.0,.3); add(hat(),tb+B/4,.4,-.3); add(hat(),tb+3*B/4,.4,-.3)
        # bass off-beat pumping
        for e in (0,.5):
            add(note(hz(root-24),int(B/2*SR),'saw',.12)*.22,tb+e*B)
        # pluck arpeggio 16ths
        for s in range(4):
            m=ch[(k*4+s)%3]+12+(12 if s==3 else 0)
            add(note(hz(m),int(B/4*SR*1.5),'sine',.09)*.13,tb+s*B/4,1,(-.4 if s%2 else .4))
# intro riser + snare roll into drop
n=int(DROP*SR); t=np.arange(n)/SR
riser=rng.standard_normal(n); riser=np.convolve(riser,np.ones(6)/6,'same')*(t/DROP)**3*.35
add(riser,0)
for k in range(16):
    tt=DROP-B*2+k*B/8; add(clap(),tt,.25+.6*k/16)
add(kick(),DROP,1.1)
# final hit
add(kick(),END,1.2); add(clap(),END,1.0); add(note(hz(45),int(3*SR),'saw',1.4)*.25,END)
for m in (57,60,64,69): add(note(hz(m),int(3.5*SR),'saw',1.8)*.06,END)
# simple reverb-ish (feedback delays) on a copy
def verb(x):
    y=x.copy()
    for d,g in ((.031,.35),(.047,.3),(.071,.25),(.113,.2),(.167,.15)):
        k=int(d*SR); y[k:]+=x[:-k]*g
    return y
L=verb(L); R=verb(R)
# sidechain-ish pump after drop
pump=np.ones(N); 
for b in np.arange(DROP,DUR-2*B,B):
    i=int(b*SR); k=int(.25*SR); pump[i:i+k]=np.minimum(pump[i:i+k],.55+.45*(np.arange(min(k,N-i))/k))
out=np.stack([L,R],1); out[:,:]*=1
pk=np.max(np.abs(out)); out=np.tanh(out/pk*1.3)*.89
fade=int(.4*SR); out[-fade:]*=np.linspace(1,0,fade)[:,None]
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out*32767).astype('<i2').tobytes()); w.close()
