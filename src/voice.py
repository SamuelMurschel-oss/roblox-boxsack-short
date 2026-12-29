# Voice + HUSS + word timings -> audio/voice.wav, audio/huss.wav, audio/timeline.json
import numpy as np, soundfile as sf, json, re, sys
from scipy.signal import resample_poly, butter, sosfilt, resample
from kokoro_onnx import Kokoro
from pocketsphinx import Decoder
import os; T=os.environ.get('KOKORO_DIR',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','models'))+'/'
k=Kokoro(T+'kokoro-v1.0.onnx',T+'voices-v1.0.bin'); SR=24000
VOICE='am_puck'; SPD=1.09; PIT=1.05
L=[ # id, text, gap after   ('*' = HUSS x3)
('a1','In this town, we all live inside a giant punching bag.',.10),
('a2','And every time the giant comes to train,',.06),
('*1',None,.12),
('a3','we get an earthquake.',.16),
('b1','The rich live at the very top.',.08),
('b2','He never hits up there.',.08),
('b3','So they\'ve got pools, saunas, and sunshine all day.',.16),
('c1','The middle class lives at the bottom.',.08),
('c2','They only feel a little wobble.',.08),
('c3','So they just glue their plates to the table.',.18),
('d1','But the poor live right in the middle.',.06),
('*2',None,.12),
('d2','Exactly where he punches.',.10),
('d3','Everything is dark, everything is broken,',.05),
('d4','and nothing ever stops moving.',.20),
('e1','Hey, I\'m Sam.',.14),
('e2','And this is my house.',.06),
('*3',None,.30),
('e3','That was my house.',.22),
('f1','My bed hangs on ropes.',.10),
('f2','My neighbor lives in a washing machine.',.10),
('f3','And when Mom makes soup, we don\'t eat it.',.08),
('f4','We catch it.',.18),
('g1','Every night, we rebuild.',.08),
('g2','Every morning, he\'s back.',.20),
('h1','So one night, I climbed all the way up,',.05),
('h2','and knocked on the golden gate.',.12),
('h3','I asked, can we live up here too?',.12),
('h4','They laughed, and slammed it shut.',.22),
('i1','But then I saw the hook.',.10),
('i2','The one that holds our whole town.',.10),
('i3','It was cracked.',.16),
('i4','Nobody up there had noticed.',.08),
('i5','They never feel a thing.',.18),
('j1','So I called everyone from the middle.',.08),
('j2','Because if there\'s one thing we can do,',.05),
('j3','it\'s fix broken stuff.',.20),
('k1','Then, the giant came back.',.10),
('*4',None,.25),
('k2','And the hook held.',.22),
('l1','The golden gate opened.',.12),
('l2','Now we all live at the top,',.05),
('l3','because he never hits up there.',.28),
('m1','Until today.',.22),
('m2','Today, he learned how to kick.',.10),
('*5',None,.6),
]
def trim(a,th=.012):
    e=np.convolve(np.abs(a),np.ones(240)/240,'same'); i=np.where(e>th)[0]; return a[max(0,i[0]-120):i[-1]+500]
def fade(a,n=120):
    a=a.copy(); a[:n]*=np.linspace(0,1,n); a[-n:]*=np.linspace(1,0,n); return a
def pitch(a,p): return resample(a,int(len(a)/p))
def align(a,text):
    ws=re.findall(r"[a-z']+",text.lower()); P=.25
    d=Decoder(samprate=16000,loglevel='FATAL',beam=1e-80,wbeam=1e-60,pbeam=1e-80)
    a=np.concatenate([np.random.default_rng(0).normal(size=int(P*SR))*.0008,a,np.random.default_rng(1).normal(size=int(P*SR))*.0008])
    for w in ws:
        if d.lookup_word(w) is None: print('OOV',w)
    pcm=(np.clip(resample_poly(a,2,3),-1,1)*32000).astype(np.int16).tobytes()
    d.set_align_text(' '.join(ws)); d.start_utt(); d.process_raw(pcm,full_utt=True); d.end_utt()
    out=[]
    segs=d.seg()
    if segs is None:
        print('EVEN',text); W=[len(w)+1 for w in ws]; T0=len(a)/SR-2*P; c=np.cumsum([0]+W)/sum(W)*T0
        return [(w,c[i],c[i+1]) for i,w in enumerate(text.split())]
    for s in segs:
        w=re.sub(r'\(\d\)','',s.word)
        if w.startswith('<') or w.startswith('['): continue
        out.append((w,max(0,s.start_frame/100-P),(s.end_frame+1)/100-P))
    disp=[w for w in text.split()]
    if len(out)!=len(disp): print('ALIGN MISMATCH',text,out); 
    return [(disp[i],o[1],min(o[2],len(a)/SR-2*P)) for i,o in enumerate(out)]
# --- HUSS shout
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from huss import huss as hu
def huss(i): return hu(k,'am_michael','hˈʌs',(.97,1.0,.94)[i],drive=1.05,sub=.4)
HGAP=.34
H=[huss(i) for i in range(3)]
V=[];words=[];lines={};hits=[];huss_t=[]
t=.10
total=[]
for id,text,gap in L:
    if text is None:
        st=t; hs=[round(t+.04+HGAP*i,3) for i in range(3)]
        hits+=hs; huss_t.append(hs); t=hs[-1]+.36; lines[id]=[st,t]; t+=gap; continue
    a,_=k.create(text,voice=VOICE,speed=SPD); a=fade(trim(pitch(a,PIT)))
    al=align(a,text)
    V.append((t,a)); lines[id]=[round(t,3),round(t+len(a)/SR,3)]
    words+=[(w,round(t+s,3),round(t+e,3)) for w,s,e in al]; t+=len(a)/SR+gap
N=int((t+.3)*SR); v=np.zeros(N); h=np.zeros(N)
for s,a in V: i=int(s*SR); v[i:i+len(a)]+=a
for n,s in enumerate(hits): a=H[n%3]; i=int(s*SR); h[i:i+len(a)]+=a*(1,.95,1.05)[n%3]
sf.write('audio/voice.wav',v/np.abs(v).max()*.9,SR); sf.write('audio/huss.wav',h*.85,SR)
json.dump(dict(words=words,lines=lines,hits=hits,huss=huss_t,dur=t+.3),open('audio/timeline.json','w'),indent=0)
print('dur',t+.3,'words',len(words)); 
for i in lines: print(i,lines[i])
