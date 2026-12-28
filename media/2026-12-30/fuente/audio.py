# voz (cortes de tl.json) + efectos sinteticos (info.json) + musica -> mix.wav
import json,subprocess,numpy as np,wave
SR=48000; rng=np.random.default_rng(3)
def load(f,af=''):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f]+(['-af',af] if af else [])+['-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy()
def save(f,x):
    w=wave.open(f,'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes());w.close()
tl=json.load(open('tl.json'));I=json.load(open('info.json'));N=int(I['END']*SR)
v=load('voz.mp3');parts=[];f=int(.006*SR)
for a,b in tl['segs']:
    p=v[int(a*SR):int(b*SR)].copy();r=np.linspace(0,1,f);p[:f]*=r;p[-f:]*=r[::-1];parts.append(p)
save('v0.wav',np.concatenate(parts))
v=load('v0.wav',f"atempo={tl['tempo']},highpass=f=75,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120")
v=np.pad(v,(0,max(0,N-len(v))))[:N]; v*=.62/np.abs(v).max()
T=lambda d:np.arange(int(d*SR))/SR
nrm=lambda x:x/np.abs(x).max()
def noise(d,lo,hi):
    n=int(d*SR);X=np.fft.rfft(rng.standard_normal(n));fr=np.fft.rfftfreq(n,1/SR);X[(fr<lo)|(fr>hi)]=0;return np.fft.irfft(X,n)
def whoosh(d): t=np.linspace(0,1,int(d*SR));return nrm((noise(d,250,1400)*(1-t)+noise(d,700,3800)*t)*np.sin(np.pi*t)**2)
def pop(): t=T(.1);return nrm(np.sin(2*np.pi*np.cumsum(280+650*np.exp(-t/.013))/SR)*np.exp(-t/.026))
def tic(): t=T(.035);return nrm(np.sin(2*np.pi*2500*t)*np.exp(-t/.006))
def ding(): t=T(.9);return nrm(sum(a*np.sin(2*np.pi*h*t)*np.exp(-t/d) for h,a,d in[(1318,1,.4),(2637,.4,.22),(1976,.35,.3)]))
def hit(): t=T(.4);return nrm(np.sin(2*np.pi*np.cumsum(52+90*np.exp(-t/.04))/SR)*np.exp(-t/.11))
def click(): t=T(.05);return nrm(np.sin(2*np.pi*1800*t)*np.exp(-t/.004))
S=dict(whoosh=whoosh(.55),whoosh_s=whoosh(.34),pop=pop(),tic=tic(),ding=ding(),hit=hit(),click=click())
G=dict(whoosh=.20,whoosh_s=.15,pop=.17,tic=.09,ding=.12,hit=.30,click=.18)
fx=np.zeros(N+SR*2)
for n,t,g in I['cues']: i=max(0,int(t*SR));fx[i:i+len(S[n])]+=S[n]*G[n]*g
m=load('musica.mp3');m=np.resize(m,N) if len(m)<N else m[:N]
m=m/np.sqrt(np.mean(m**2))*.034
env=np.convolve(np.abs(v[::480]),np.ones(30)/30,'same');duck=np.interp(np.arange(N),np.arange(len(env))*480,np.clip(1.5-env*12,1,1.5))
m*=duck;m[-int(1.1*SR):]*=np.linspace(1,0,int(1.1*SR))
save('pre.wav',np.clip(v+fx[:N]+m,-1,1))
subprocess.run(['ffmpeg','-v','error','-y','-i','pre.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9','-ar','48000','mix.wav'],check=True)
print(subprocess.run('ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E "I:|Peak:"',shell=True,capture_output=True,text=True).stdout)
