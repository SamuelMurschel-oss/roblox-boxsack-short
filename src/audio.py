import numpy as np, soundfile as sf, json, sys, subprocess
from scipy.signal import butter,sosfilt,fftconvolve,resample
sys.stdout.reconfigure(line_buffering=True)
T=json.load(open('audio/timeline.json')); L=T['lines']; HITS=T['hits']; HS=T['huss']; SR=48000; N=int(T['dur']*SR)+SR//2
rng=np.random.default_rng(3); st=lambda i:L[i][0]; en=lambda i:L[i][1]
def word(line,n): return [w for w in T['words'] if L[line][0]-.03<=w[1]<=L[line][1]+.001][n][1]
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a,o=2): return sosfilt(butter(o,a,'low',fs=SR,output='sos'),x)
def hp(x,a,o=2): return sosfilt(butter(o,a,'high',fs=SR,output='sos'),x)
tt=lambda d:np.arange(int(d*SR))/SR
def nz(d): return rng.normal(size=int(d*SR))
def put(buf,x,t,g=1.,pan=0.):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,buf.shape[0]-i)]
    if len(x)==0: return
    buf[i:i+len(x),0]+=x*g*min(1,1-pan); buf[i:i+len(x),1]+=x*g*min(1,1+pan)
def norm(x): return x/(np.abs(x).max()+1e-9)
# ---------------- instruments
mf=lambda m:440*2**((m-69)/12)
_c={}
def pluck(m,d=.5):
    k=('p',m,d)
    if k not in _c:
        t=tt(d); f=mf(m); x=sum(np.sin(2*np.pi*f*h*t)*np.exp(-t*(5+3.2*h))/h**1.1 for h in range(1,7)); x+=bp(nz(d),1500,5000)*np.exp(-t*160)*.25; _c[k]=x*np.clip((d-t)/.03,0,1)*.5
    return _c[k]
def bell(m,d=1.2):
    k=('b',m,d)
    if k not in _c: t=tt(d); f=mf(m); _c[k]=(np.sin(2*np.pi*f*t+1.2*np.exp(-t*6)*np.sin(2*np.pi*f*3.5*t))*np.exp(-t*3.4))*.4*np.clip((d-t)/.05,0,1)
    return _c[k]
def bass(m,d=.4):
    t=tt(d); f=mf(m); return np.tanh(1.6*(np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)))*np.exp(-t*3)*np.clip((d-t)/.03,0,1)*np.clip(t/.005,0,1)*.6
def pad(ms,d,cut=900):
    t=tt(d); x=0
    for m in ms:
        for det in(-.06,.05): f=mf(m+det); x=x+((f*t)%1-.5)
    return lp(x,cut)*np.clip(t/.25,0,1)*np.clip((d-t)/.25,0,1)*.12
def kick(): t=tt(.28); return np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*28))))*np.exp(-t*13)
def snare(): t=tt(.18); return bp(nz(.18),900,6000)*np.exp(-t*26)*.6+np.sin(2*np.pi*190*t)*np.exp(-t*32)*.4
def hat(o=0): d=.05+.12*o; t=tt(d); return hp(nz(d),7500)*np.exp(-t*(70-45*o))*.25
def shaker(): t=tt(.07); return bp(nz(.07),4500,10000)*np.sin(np.pi*t/.07)*.2
mus=np.zeros((N,2))
BPM=118; Q=60/BPM; E8=Q/2
SEC=[ # start,end,style,progression (root midi, chord intervals)
(0,st('b1'),'play'),(st('b1'),st('c1'),'rich'),(st('c1'),st('d1'),'mid'),(st('d1'),st('e1'),'poor'),(st('e1'),st('h1'),'sam'),(st('h1'),st('i1'),'climb'),(st('i1'),st('j1'),'sus'),(st('j1'),st('k1'),'work'),(st('k1'),st('k2'),'dread'),(st('k2'),st('m1')-.12,'win'),(st('m2'),HS[4][0],'dread')]
PR={'play':[(57,(0,3,7,12)),(53,(0,4,7,12)),(48,(0,4,7,12)),(55,(0,4,7,10))],'rich':[(48,(0,4,7,11,14)),(57,(0,3,7,10,14))],'mid':[(53,(0,4,7,12)),(48,(0,4,7,12)),(55,(0,4,7,12)),(48,(0,4,7,12))],'poor':[(50,(0,3,7,12)),(46,(0,4,7,12))],'sam':[(57,(0,3,7,12)),(53,(0,4,7,12)),(48,(0,4,7,12)),(55,(0,4,7,12))],'climb':[(53,(0,4,7,12)),(55,(0,4,7,12)),(57,(0,3,7,12)),(59,(0,3,6,12))],'sus':[(50,(0,3,7,8)),(49,(0,3,6,9))],'work':[(57,(0,3,7,12)),(55,(0,4,7,12)),(53,(0,4,7,12)),(52,(0,4,7,10))],'dread':[(45,(0,1,7)),(45,(0,1,6))],'win':[(48,(0,4,7,12)),(55,(0,4,7,12)),(57,(0,3,7,12)),(53,(0,4,7,12))]}
AR=[0,2,1,3,2,1,3,2]
K,S_,H0,H1,SH=kick(),snare(),hat(),hat(1),shaker()
for s,e,sty in SEC:
    n8=int(np.ceil(s/E8-1e-6)); 
    while n8*E8<e-.02:
        t=n8*E8; b=n8%8; bar=n8//8; r,iv=PR[sty][(bar if sty not in('climb','win') else n8//4)%len(PR[sty])]; h=.012*rng.normal()
        nt=r+12+iv[AR[b]%len(iv)]; first=(b==0 or t-E8<s)
        if sty=='play': put(mus,pluck(nt),t,.55,.25*(-1)**b); b in(0,3,6) and put(mus,bass(r-12),t,.6); b in(0,4) and put(mus,K,t,.55); b in(2,6) and put(mus,S_,t,.32); put(mus,H0,t,.35)
        if sty=='rich': put(mus,bell(r+24+iv[(b*3)%len(iv)]),t,.5,.4*(-1)**b); b%4==0 and put(mus,bass(r-12,.7),t,.45); b in(2,6) and put(mus,SH,t,.8); first and put(mus,pad([r+i for i in iv],8*E8,1500),t,1.); b in(3,6) and put(mus,pluck(r+12+iv[2]),t,.35)
        if sty=='mid': [put(mus,pluck(r+12+i,.25),t+j*.012,.28) for j,i in enumerate(iv)] if b%2==1 else put(mus,bass(r-12 if b%4==0 else r-5,.3),t,.5); b%2 and put(mus,SH,t,.8); b in(0,3,4) and put(mus,bell(r+24+iv[(b+1)%4],.6),t,.22)
        if sty=='poor': first and put(mus,pad([r-12+i for i in iv],8*E8,520),t,2.0); b in(0,5) and put(mus,bass(r-24,.8),t,.6); b in(3,) and put(mus,pluck(nt,.7),t,.35); b in(0,) and put(mus,K,t,.5)
        if sty=='sam': put(mus,pluck(nt if b%2==0 else nt-12,.6),t+h,.45,.2*(-1)**b); b in(0,5) and put(mus,bass(r-12,.6),t,.5); first and put(mus,pad([r+i for i in iv],8*E8,700),t,.9); b in(2,6) and put(mus,SH,t,.7); b in(0,) and put(mus,K,t,.4)
        if sty=='climb': put(mus,pluck(nt+(12 if (n8//4)%2 else 0),.3),t,.5); put(mus,bass(r-12,.2),t,.4); b%2==0 and put(mus,K,t,.4); put(mus,H0,t,.4)
        if sty=='sus': first and put(mus,pad([r+i for i in iv],8*E8,800),t,1.4); b%2==0 and put(mus,bell(r+24+iv[(b//2)%4],.5),t,.2); b%4==0 and put(mus,bass(r-24,.5),t,.5)
        if sty=='work': put(mus,pluck(nt,.3),t,.5,.25*(-1)**b); b%2==0 and put(mus,bass(r-12,.25),t,.6); b%2==0 and put(mus,K,t,.6); b in(2,6) and put(mus,S_,t,.5); put(mus,H1 if b%2 else H0,t,.45); put(mus,H0,t+E8/2,.25)
        if sty=='dread': first and put(mus,pad([r-12+i for i in iv],8*E8,420),t,2.4); b%2==0 and put(mus,K,t,.75); b%2==0 and put(mus,bass(r-12,.3),t,.7)
        if sty=='win': put(mus,bell(nt+12,.7),t,.32,.3*(-1)**b); [put(mus,pluck(r+12+i,.3),t,.22) for i in iv] if b%2 else 0; b%2==0 and put(mus,bass(r-12,.3),t,.6); b in(0,3,4) and put(mus,K,t,.6); b in(2,6) and put(mus,S_,t,.5); put(mus,H1 if b%2 else H0,t,.4); first and put(mus,pad([r+i for i in iv],8*E8,1300),t,.8)
        n8+=1
# reverb
ir=np.stack([nz(.7),nz(.7)],1)*np.exp(-tt(.7)*7)[:,None]; ir=np.stack([lp(ir[:,0],4500),lp(ir[:,1],4500)],1); wet=np.stack([fftconvolve(mus[:,i],ir[:,i])[:N] for i in(0,1)],1); mus=mus+wet*.035
# duck music under HUSS + stop at m1
g=np.ones(N); tm=np.arange(N)/SR
for h in HITS: g=np.minimum(g,1-.75*np.exp(-np.clip(tm-h,0,9)*5)*(tm>h-.03))
g*=1-((tm>st('m1')-.12)&(tm<st('m2')-.05)); mus*=lp(g,60,1)[:,None]
# ---------------- effects
fx=np.zeros((N,2)); pun=np.zeros((N,2))
def thud(v):
    t=tt(.75); b=np.sin(2*np.pi*(38*t+ (62+6*v)/20*(1-np.exp(-t*20))))*np.exp(-t*6.5); s=bp(nz(.75),250,2600)*np.exp(-t*38); c=hp(nz(.75),2200)*np.exp(-t*110); return np.tanh(2.2*(b+.75*s+.5*c))
for i,h in enumerate(HITS): put(pun,thud(i%3),h,.95); put(pun,bp(nz(.16),400,2500)*np.sin(np.pi*tt(.16)/.16)**2,h-.15,.10)
def rattle(t0,d,n,f0=600,f1=4000,g=.2):
    for i in range(n): a=t0+rng.random()**1.6*d; q=rng.uniform(.03,.12); t=tt(q); f=np.exp(rng.uniform(np.log(f0),np.log(f1))); put(fx,(np.sin(2*np.pi*f*t)*.6+bp(nz(q),f*.6,min(f*1.8,20000))*.5)*np.exp(-t*rng.uniform(25,70)),a,g*rng.uniform(.3,1),rng.uniform(-.7,.7))
def chains(t0,g=.12): [put(fx,sum(np.sin(2*np.pi*f*tt(.35)) for f in rng.uniform(1800,6200,4))*np.exp(-tt(.35)*18)*.25,t0+rng.random()*.5,g*rng.uniform(.4,1),rng.uniform(-.5,.5)) for _ in range(10)]
def wood(t0,d=.5,n=16,g=.35):
    for i in range(n): q=.12; t=tt(q); f=rng.uniform(140,520); put(fx,(np.sin(2*np.pi*f*t)+.7*bp(nz(q),f,f*5))*np.exp(-t*34),t0+rng.random()*d,g*rng.uniform(.3,1),rng.uniform(-.6,.6))
def whoosh(t0,d=.35,g=.18,a=300,b=3000):
    t=tt(d); x=nz(d); k=8; y=np.zeros_like(x); e=np.sin(np.pi*t/d)**2
    for i in range(k): c=a*(b/a)**(i/(k-1)); y+=bp(x,c*.75,c*1.3)*np.exp(-((t/d-(i/(k-1)))**2)*18)
    put(fx,y*e,t0,g*2)
def crowdy(t0,d,g=.2,f=1.,kind='cheer'):
    t=tt(d); y=0
    for i in range(26):
        f0=rng.uniform(170,420)*f; vib=1+.06*np.sin(2*np.pi*rng.uniform(3,7)*t+rng.random()*6)+(.35*t/d if kind=='scream' else .12*np.sin(np.pi*t/d)); ph=np.cumsum(f0*vib)/SR; x=((ph%1)-.5); a=rng.uniform(600,1000); x=bp(x,a,a*1.5)+.7*bp(x,2200,3000); e=np.clip(t/rng.uniform(.03,.2),0,1)*np.clip((d-t)/rng.uniform(.15,.4),0,1)
        if kind=='laugh': e=e*(np.sin(2*np.pi*rng.uniform(4.5,6.5)*t+rng.random()*6)>-.1)
        y=y+x*e
    put(fx,norm(lp(y,5000)),t0,g)
def splash(t0,g=.3): d=.9; t=tt(d); put(fx,(bp(nz(d),500,7000)*np.exp(-t*6)*np.clip(t/.02,0,1)+.6*lp(nz(d),500)*np.exp(-t*10)),t0,g); [put(fx,np.sin(2*np.pi*(rng.uniform(500,1500)*tt(.06)+4000*tt(.06)**2))*np.exp(-tt(.06)*50),t0+.1+rng.random()*.6,g*.3) for _ in range(12)]
def ding(t0,m=88,g=.2): put(fx,bell(m,1.2),t0,g)
def clang(t0,g=.4): t=tt(1.2); put(fx,sum(np.sin(2*np.pi*f*t)*np.exp(-t*(3+i*1.4)) for i,f in enumerate((212,347,561,903,1480,2310)))*.3+bp(nz(1.2),800,6000)*np.exp(-t*45),t0,g)
def creak(t0,d=.5,g=.25): t=tt(d); f=90+60*np.sin(np.pi*t/d)+rng.normal(size=len(t)).cumsum()*.02; x=((np.cumsum(f)/SR)%1)**6; put(fx,bp(x,500,3200)*np.sin(np.pi*t/d),t0,g*3)
def hammer(t0,g=.16,m=1.): t=tt(.12); put(fx,(np.sin(2*np.pi*820*m*t)*.5+np.sin(2*np.pi*2150*m*t)*.4+bp(nz(.12),300,3000)*.7)*np.exp(-t*42),t0,g,rng.uniform(-.5,.5))
for k,s in enumerate(HS):
    if k in(0,3,4): [chains(h,.16) for h in s]
    if k in(1,2): [rattle(h,.5,14,g=.22) for h in s]; [wood(h,.3,8,.25) for h in s]
wood(HS[2][0]+.1,.5,26,.5); wood(HS[2][2]+.1,.6,30,.55); 
whoosh(.0,1.5,.10,200,1400); [put(fx,lp(thud(0),160),st('a2')+x,.45) for x in(.05,.62,1.2)]
rattle(st('a3'),.7,40,g=.22); crowdy(st('a3'),.75,.11,1.2,'scream')
ding(st('b1')-.04,84,.25); ding(st('b1')+.08,91,.2); ding(st('b2')+.5,96,.12); splash(word('b3',3)+.5,.30); put(fx,hp(nz(.8),3500)*np.sin(np.pi*tt(.8)/.8)*.3,word('b3',4),.12); 
[put(fx,bell(100+rng.integers(0,8),.12)*(1-.0),st('c1')+rng.random()*3,.05,rng.uniform(-.6,.6)) for _ in range(16)]   # birds
t=tt(1.0); put(fx,lp(((62*t)%1)-.5,900)*np.sin(np.pi*t),st('c2'),.16); rattle(st('c2')+.1,.9,14,1500,5000,.10); rattle(st('c3')+.7,.7,18,1800,5200,.16)
creak(st('d1')+.2,.7,.2); creak(st('d4'),.8,.25); wood(st('d4'),1.1,14,.25); [put(fx,hp(nz(.05),3000)*np.exp(-tt(.05)*60),st('d3')+x,.14) for x in(.1,.17,.32,.5,.56,.8)]
ding(st('e1')-.02,79,.18); creak(st('f1'),.45,.3); creak(st('f1')+.5,.45,.3); t=tt(1.4); put(fx,(lp(nz(1.4),240)*1.6+bp(nz(1.4),500,1800)*.35)*(.6+.4*np.sin(2*np.pi*5.2*t))*np.sin(np.pi*np.clip(t/1.4,0,1))**.4,st('f2'),.22)
put(fx,bp(nz(1.0),300,900)*(rng.random(SR)>.6)*np.sin(np.pi*tt(1.0)),st('f3'),.25); splash(st('f4')-.12,.28); [ding(st('f4')+.18+.1*i,86+i*2,.12) for i in range(4)]
[hammer(st('g1')+.05+i*.115,.13,rng.uniform(.8,1.3)) for i in range(9)]; put(fx,lp(thud(0),200),st('g2')+.1,.7); t=tt(.9); put(fx,lp(((46*t)%1)-.5,300)*np.sin(np.pi*t/.9),st('g2')+.1,.5)
creak(st('h1')+.2,.4,.15); creak(st('h1')+.9,.4,.15); kt=word('h2',1)
[put(fx,(np.sin(2*np.pi*310*tt(.18))+.6*np.sin(2*np.pi*930*tt(.18)))*np.exp(-tt(.18)*24),kt+.12+i*.19,.26) for i in range(3)]
crowdy(st('h4')-.02,.95,.17,1.25,'laugh'); clang(word('h4',3)+.05,.42); whoosh(st('i1')+.25,.7,.16); clang(st('i2')-.05,.10); creak(st('i3')-.05,.6,.5); rattle(st('i3'),.3,14,1500,6000,.2); splash(st('i4')+.55,.2)
crowdy(st('j1')+.5,1.0,.13); [creak(st('j2')+.2+i*.45,.3,.12) for i in range(3)]; [hammer(st('j3')-.2+i*.14,.15,rng.uniform(.7,1.4)) for i in range(9)]; put(fx,hp(nz(1.),4000)*(rng.random(SR)>.4)*np.sin(np.pi*tt(1.)),st('j3'),.10); put(fx,lp(thud(0),180),st('k1')+.05,.6); put(fx,lp(thud(0),180),st('k1')+.6,.6)
[creak(h+.08,.3,.4) for h in HS[3]]; crowdy(st('k2')-.1,1.05,.24); ding(st('l1'),84,.22); ding(st('l1')+.1,88,.2); ding(st('l1')+.2,91,.2); creak(st('l1'),.6,.12); splash(st('l2')+.55,.26); crowdy(st('l2'),1.2,.11)
d=.45; t=tt(d); put(fx,np.sin(2*np.pi*np.cumsum(620*np.exp(-t*5.5))/SR)*np.clip((d-t)/.1,0,1),st('m1')-.14,.30)   # tape stop
put(fx,bell(60,1.),st('m1')+.45,.3); whoosh(st('m2')+.1,.7,.2,150,900); [whoosh(h-.2,.22,.3,200,2500) for h in HS[4]]
splash(HS[4][2]+.02,.6); crowdy(HS[4][2]+.05,1.0,.26,1.35,'scream'); rattle(HS[4][2],.9,40,g=.3)
# ---------------- mix
v,_=sf.read('audio/voice.wav'); h,_=sf.read('audio/huss.wav')
def up(x): y=resample(x,len(x)*2); return np.pad(y,(0,max(0,N-len(y))))[:N]
v=up(v); h=up(h); v=hp(v,85); v=v+.28*hp(v,3200,1)
e=np.sqrt(lp(v**2,14,1).clip(0)); v=v*np.where(e>.09,(e/.09+1e-9)**-.35,1); v=norm(v)*.82
h=np.tanh(1.7*norm(h+.35*lp(h,350)))*.9; hs=np.stack([h,h],1); ro=np.stack([fftconvolve(h,ir[:,i])[:N] for i in(0,1)],1); hs+=ro*.02
rms=lambda x:np.sqrt(np.mean(x[np.abs(x)>1e-3]**2))
mg=rms(v)*10**(-15.5/20)/rms(mus); mix=np.stack([v,v],1)+mus*mg+fx*.55+pun*.62+hs*.78
for nme,x in(('music',mus*mg),('fx',fx*.55+pun*.62)): sf.write(f'audio/{nme}.wav',np.clip(x,-1,1),SR)
mix=np.tanh(mix*.95)/np.tanh(.95)*.9; mix[-int(.15*SR):]*=np.linspace(1,0,int(.15*SR))[:,None]; sf.write('audio/pre.wav',mix*.7,SR)
subprocess.run('ffmpeg -v error -y -i audio/pre.wav -af loudnorm=I=-13:TP=-1.2:LRA=9,aresample=48000 audio/mix.wav',shell=True,check=True)
print(subprocess.run("ffmpeg -i audio/mix.wav -af ebur128=peak=true -f null - 2>&1 | grep -E 'I:|Peak:|LRA:' | tail -4",shell=True,capture_output=True,text=True).stdout)
