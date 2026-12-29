import numpy as np
from scipy.signal import butter,sosfilt,resample,stft,istft
SR=24000
def trim(a,th):
    e=np.convolve(np.abs(a),np.ones(200)/200,'same'); i=np.where(e>th*e.max())[0]; return a[max(0,i[0]-60):i[-1]+60]
def stretch(a,n):
    """time-fit without pitch change (WSOLA)"""
    W=480; H=W//2; win=np.hanning(W); r=len(a)/n; o=np.zeros(n+W); g=np.zeros(n+W); A=np.pad(a,(0,2*W)); prev=None
    for i in range(0,n,H):
        p=int(i*r); 
        if prev is not None:
            best=0;bs=-1e9; tgt=A[prev+H:prev+H+W]
            for d in range(-120,121,4):
                q=p+d
                if q<0 or q+W>len(A) or len(tgt)<W: continue
                s=float(np.dot(A[q:q+W],tgt)); 
                if s>bs: bs=s;best=d
            p=max(0,p+best)
        o[i:i+W]+=A[p:p+W]*win; g[i:i+W]+=win; prev=p
    return (o/np.maximum(g,.3))[:n]
def huss(k,vo='am_fenrir',ph='hˈʌs',p=.88,dur=.31,drive=1.6,sub=.35,hiss=.35,seed=0,speed=1.1,breath=.0):
    a,_=k.create(ph,voice=vo,speed=speed,is_phonemes=True); a=trim(a,.05); a=resample(a,int(len(a)/p)); n=int(dur*SR); a=stretch(a,n); a/=np.abs(a).max()
    lo=sosfilt(butter(2,300,'low',fs=SR,output='sos'),a); s=sosfilt(butter(2,3000,'high',fs=SR,output='sos'),a)
    hb=np.random.default_rng(seed).normal(size=n); hb=sosfilt(butter(2,[900,3500],'band',fs=SR,output='sos'),hb); tb=np.arange(n)/SR; hb*=np.sin(np.pi*np.clip(tb/.07,0,1))
    a=a+breath*hb/np.abs(hb).max()
    y=np.tanh(drive*(a+sub*lo/np.abs(lo).max()))+hiss*s/np.abs(s).max(); t=np.arange(n)/SR; y*=np.clip(t/.004,0,1)*np.clip((dur-t)/.02,0,1); return y/np.abs(y).max()
