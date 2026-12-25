import numpy as np,soundfile as sf,json
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
SR=48000;T=json.load(open('vo/timing.json'));D=T['dur'];N=int(SR*D);L=[l['s'] for l in T['lines']]
v,sr=sf.read('vo/vo.wav');v=resample_poly(v,2,1)[:N];v=np.pad(v,(0,N-len(v)))
f=lambda m:440*2**((m-69)/12)
mus=np.zeros(N+SR*4);beat=60/84;bar=4*beat;fun=L[8]-.1;end=L[11]
def add(a,t,x):
    o=int(t*SR)
    if o<len(a):x=x[:len(a)-o];a[o:o+len(x)]+=x
def pad(m,d,g):
    t=np.arange(int(SR*(d+1.2)))/SR;e=np.minimum(1,t/.7)*np.clip((d+1.2-t)/1.2,0,1)
    return g*e*(np.sin(2*np.pi*f(m)*t)+np.sin(2*np.pi*f(m)*1.003*t)+.25*np.sin(4*np.pi*f(m)*t))
def ep(m,g,d=2.2):  # soft felt keys, slow attack so nothing knocks
    t=np.arange(int(SR*d))/SR;e=(1-np.exp(-t*55))*np.exp(-t*2.1)
    return g*e*(np.sin(2*np.pi*f(m)*t)+.35*np.sin(4*np.pi*f(m)*t)*np.exp(-t*3)+.08*np.sin(6*np.pi*f(m)*t)*np.exp(-t*5))
maj=[[50,57,66,69],[47,54,62,66],[43,55,62,67],[45,57,64,69]];mi=[[47,54,62,66],[43,55,59,66],[40,52,59,67],[42,54,61,66]]
mel=[[74,78,81,78],[74,71,78,74],[71,74,79,74],[76,73,81,76]];mm=[[71,None,78,None],[74,None,71,None],[67,None,74,None],[66,None,73,None]]
t=0;i=0
while t<D:
    dark=fun<=t+.3<end;c=(mi if dark else maj)[i%4]
    for m in c:add(mus,t,pad(m,bar,.05))
    for k,m in enumerate((mm if dark else mel)[i%4]):
        if m:add(mus,t+k*beat,ep(m,.11));
        if m and not dark and k%2==0:add(mus,t+(k+.5)*beat,ep(m-12,.05))
    t+=bar;i+=1
def bell(m,g,d,parts=((1,1),(2.0,.5),(2.76,.3),(5.4,.08))):
    t=np.arange(int(SR*d))/SR
    return g*(1-np.exp(-t*300))*sum(a*np.sin(2*np.pi*f(m)*p*t)*np.exp(-t*(2+p)*2.6/d) for p,a in parts)
fx=np.zeros(N+SR*8)
add(fx,.05,bell(86,.05,1.2));add(fx,1.1,bell(81,.07,1.4));add(fx,1.25,bell(86,.06,1.4))   # shop door bell
for k,m in enumerate((74,78,81,86)):add(fx,L[4]+k*.12,bell(m,.05,1.8))
add(fx,fun,bell(43,.30,5));add(fx,L[12],bell(43,.16,4))   # temple bell
rng=np.random.default_rng(1)
def paper(d,g):
    n=rng.normal(size=int(SR*d));n=sosfilt(butter(2,[1800,5200],'band',fs=SR,output='sos'),n);t=np.linspace(0,1,len(n));return g*n*np.sin(np.pi*t)**2
add(fx,L[11]+1.55,paper(.5,.05));add(fx,L[11]+2.45,paper(.45,.04))
ir=rng.normal(size=int(SR*1.6))*np.exp(-np.arange(int(SR*1.6))/SR*4.5);ir/=np.sqrt((ir**2).sum())
mus=mus+.25*fftconvolve(mus,ir)[:len(mus)];fx=fx+.2*fftconvolve(fx,ir)[:len(fx)]
mus=mus[:N];fx=fx[:N]
rms=lambda x:np.sqrt((x**2).mean())
mus*=rms(v)*10**(-17/20)/rms(mus)
env=np.sqrt(np.convolve(v**2,np.ones(9600)/9600,'same'));duck=1-.3*np.clip(env/env.max()*3,0,1);mus*=duck
fo=np.ones(N);fo[-int(.4*SR):]=np.linspace(1,0,int(.4*SR));mix=v+(mus+fx)*fo
sf.write('mix.wav',mix/np.abs(mix).max()*.8,SR)
