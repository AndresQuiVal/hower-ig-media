import json,subprocess,numpy as np,sys
SR=48000;P=json.load(open('plan.json'));D=P['dur'];N=int(D*SR);R=P['R'];rng=np.random.default_rng(3)
def dec(f,af=None,ss=None,to=None):
    c=['ffmpeg','-v','error']+(['-ss',str(ss),'-to',str(to)] if ss is not None else [])+['-i',f]+(['-af',af] if af else [])+['-ac','1','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,np.float32).copy()
voz=np.zeros(N,np.float32)
for s in P['segs']:
    x=dec('voz.mp3',f'atempo={R}',s['a'],s['b']);f=int(.012*SR);x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f)
    i=int(s['t']*SR);x=x[:N-i];voz[i:i+len(x)]+=x
def env(n,a,d):
    t=np.arange(n)/SR;return np.minimum(1,t/a)*np.exp(-np.maximum(0,t-a)/d)
nz=lambda x:x/(np.abs(x).max()+1e-9)
def pop(f0=300):
    n=int(.1*SR);t=np.arange(n)/SR;f=f0+650*np.exp(-t/.013);return nz(np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,.002,.028))
def tic():
    n=int(.03*SR);t=np.arange(n)/SR;return nz(np.sin(2*np.pi*2300*t)*env(n,.0005,.005)+.4*rng.standard_normal(n)*env(n,.0003,.002))
def filt(x,lo,hi):
    F=np.fft.rfft(x);q=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(F*((q>lo)&(q<hi)),len(x))
def whoosh(d=.5):
    n=int(d*SR);u=np.linspace(0,1,n);x=filt(rng.standard_normal(n),250,1400)*np.sin(np.pi*u)**2+.5*filt(rng.standard_normal(n),1400,4200)*np.sin(np.pi*u)**5;return nz(x)
def ding(b=1320):
    n=int(.9*SR);t=np.arange(n)/SR;return nz(sum(a*np.sin(2*np.pi*b*k*t)*env(n,.002,d) for k,a,d in((1,1,.32),(2,.35,.18),(1.5,.4,.25))))
def hit():
    n=int(.45*SR);t=np.arange(n)/SR;return nz(np.sin(2*np.pi*np.cumsum(52+90*np.exp(-t/.04))/SR)*env(n,.002,.13))
def beep(fs,d=.09):
    o=[]
    for f in fs:
        n=int(d*SR);t=np.arange(n)/SR;o.append(np.sign(np.sin(2*np.pi*f*t))*.5*env(n,.004,.05)+np.sin(2*np.pi*f*t)*env(n,.004,.06))
    return nz(filt(np.concatenate(o),100,5000))
def shutter():
    x=np.zeros(int(.2*SR));a=nz(filt(rng.standard_normal(int(.045*SR)),900,7000))*env(int(.045*SR),.001,.012);x[:len(a)]+=a;k=int(.085*SR);x[k:k+len(a)]+=a*.8;return nz(x)
def fail():
    n=int(.55*SR);t=np.arange(n)/SR;f=np.where(t<.2,294,220);return nz(filt(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)),100,1500)*np.minimum(1,t/.01)*np.exp(-t/.28))
fx=np.zeros(N,np.float32)
def put(x,t,g):
    i=int(t*SR)
    if i<0 or i>=N:return
    x=x[:N-i];fx[i:i+len(x)]+=x*g
T=[s['t'] for s in P['segs']];E=[s['e'] for s in P['segs']]
def typ(a,b,g=.05):
    t=a
    while t<b: put(tic(),t,g*rng.uniform(.6,1));t+=rng.uniform(.055,.1)
put(whoosh(),0,.20);put(pop(),.55,.22);typ(.85,3.8);put(beep([620,620,480]),.15,.10);put(pop(240),T[1]+1.9,.26)
for k in(2,5,6,10,17,21): put(whoosh(),T[k]-.2,.17)
put(whoosh(.6),T[25]-.3,.2);put(whoosh(.6),T[27]-.55,.2)
put(pop(),T[2]+.55,.22);typ(T[2]+.8,E[3]-.1);put(pop(),T[4]+.05,.2);put(pop(240),T[4]+1.15,.2);put(fail(),E[4]-1.15,.13)
for i in range(3): put(pop(300+60*i),T[5]+.75+i*.3,.24)
for i in range(3): put(whoosh(.3),T[8]+.05+i*.55,.10);put(pop(320+50*i),T[8]+.4+i*.55,.2)
typ(T[9],E[9]);put(beep([660,880]),T[9]+.5,.08)
for i in range(3): put(pop(330+50*i),T[11]+.3+i*.2,.18)
put(ding(1175),T[13]+.45,.10);put(pop(),T[14]+.1,.22);put(shutter(),T[15]+.92,.3);put(whoosh(.45),T[15]+1.0,.13)
for i in range(3): put(pop(340+50*i),T[16]+.35+i*.6,.18)
put(beep([660,880,990]),T[16]+.9,.08)
for i,t in enumerate((T[19]+.35,T[20]+.35,T[20]+1.5)): put(ding(1047*1.122**(2*i)),t,.13)
put(pop(),T[22]-.1,.22);typ(T[22],E[24]);put(pop(420),E[24]+.1,.18);put(ding(1319),T[25]+.55,.15)
put(hit(),T[27]-.02,.3);put(pop(),T[27]-.02,.25);put(whoosh(.4),T[28]+.1,.13);put(ding(1568),E[29],.12)
rms=lambda x:np.sqrt((x[np.abs(x)>.01]**2).mean())
mus=dec('musica.mp3');mus=np.tile(mus,int(np.ceil(N/len(mus))))[:N]
mus*=.10/ .16*rms(voz)*.9/ (np.sqrt((mus**2).mean())+1e-9)*1.0
w=int(.25*SR);e=np.convolve(np.abs(voz),np.ones(w)/w,'same');du=1-.35*np.clip(e/(e.max()*.35),0,1)
fo=np.ones(N);k=int(1.2*SR);fo[-k:]=np.linspace(1,0,k)**1.5;fi=np.minimum(1,np.arange(N)/(.3*SR))
mus*=(du*1.6)*fo*fi;mus*=10**(-14/20)*rms(voz)/np.sqrt((mus**2).mean())
out=voz+mus+fx*.9*fo
print('voz rms',rms(voz),'mus rms',np.sqrt((mus**2).mean()),'dB rel',20*np.log10(np.sqrt((mus**2).mean())/rms(voz)))
out.astype(np.float32).tofile('mix.f32')
subprocess.run(f'ffmpeg -v error -y -f f32le -ar {SR} -ac 1 -i mix.f32 -af loudnorm=I=-13.5:TP=-1.2:LRA=9,volume=1.1dB -ar {SR} -ac 2 mix.wav',shell=True,check=True)
