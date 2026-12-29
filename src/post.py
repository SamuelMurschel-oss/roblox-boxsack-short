# post.py <framesdir> <out.mp4> [W H] : grade, bloom, vignette, one-word captions, HUSS!, encode with audio/mix.wav
import sys,json,os,subprocess,glob,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
D,O=sys.argv[1:3]; W,H=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (1080,1920); FPS=24
T=json.load(open('audio/timeline.json')); words=T['words']; HITS=T['hits']; k=W/1080
F=os.environ.get('CAPFONT') or sorted(glob.glob('fonts/*uckiest*.ttf'))[0]
def text(s,size,fill,stroke,sw,rot=0,shadow=True):
    f=ImageFont.truetype(F,int(size)); b=f.getbbox(s,stroke_width=int(sw)); w,h=b[2]-b[0],b[3]-b[1]; p=int(size*.35)
    im=Image.new('RGBA',(w+2*p,h+2*p),(0,0,0,0)); d=ImageDraw.Draw(im)
    if shadow: d.text((p-b[0],p-b[1]+size*.07),s,font=f,fill=(0,0,0,255),stroke_width=int(sw),stroke_fill=(0,0,0,255))
    d.text((p-b[0],p-b[1]),s,font=f,fill=fill,stroke_width=int(sw),stroke_fill=stroke); return im.rotate(rot,resample=Image.BICUBIC,expand=True) if rot else im
def comp(fr,im,cx,cy,sc=1.):
    if sc!=1: im=im.resize((max(1,int(im.width*sc)),max(1,int(im.height*sc))),Image.LANCZOS)
    a=np.asarray(im).astype(np.float32); x0,y0=int(cx-im.width/2),int(cy-im.height/2); X0,Y0=max(0,x0),max(0,y0); X1,Y1=min(W,x0+im.width),min(H,y0+im.height)
    a=a[Y0-y0:Y1-y0,X0-x0:X1-x0]; al=a[...,3:]/255; fr[Y0:Y1,X0:X1]=fr[Y0:Y1,X0:X1]*(1-al)+a[...,2::-1]*al
cache={}
def cap(s):
    s=s.upper().strip('.,?!'); key=s
    if key not in cache:
        sz=165*k; im=text(s,sz,'#ffffff','#000000',16*k)
        while im.width>W*.94: sz*=.92; im=text(s,sz,'#ffffff','#000000',16*k)
        cache[key]=im
    return cache[key]
HU=[text('HUSS!',s*k,c,'#1a0508',22*k,r) for s,c,r in((210,'#ffe14a',7),(240,'#ffb02e',-6),(280,'#ff4b36',4))]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vg=1-.26*np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2*1.5)*2-.25,0,1)[...,None]
fs=sorted(glob.glob(D+'/*.png')); N=int(T['dur']*FPS); have={int(os.path.basename(f)[:-4]):f for f in fs}
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','audio/mix.wav','-c:v','libx264','-preset',os.environ.get('PRESET','medium'),'-crf',os.environ.get('CRF','19'),'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-af','volume=-1dB,alimiter=limit=0.76:level=0:attack=2:release=60','-c:a','aac','-b:a','256k','-ar','48000','-t',str(N/FPS),'-movflags','+faststart',O],stdin=subprocess.PIPE)
last=None
for i in range(N):
    if i in have: last=cv2.imread(have[i])
    a=cv2.resize(last,(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32); t=i/FPS
    if W>=1080: a+= .35*(a-cv2.GaussianBlur(a,(0,0),1.6))
    s=cv2.resize(np.clip(a,0,255),(W//8,H//8),interpolation=cv2.INTER_AREA); b=np.clip(s-178,0,80); b=cv2.GaussianBlur(b,(0,0),5)*1.0+cv2.GaussianBlur(b,(0,0),14)*.7; a+=cv2.resize(b,(W,H),interpolation=cv2.INTER_CUBIC)*.42
    a=np.clip(a,0,255); ml=a.mean(); gm=np.interp(ml,(35,85),(.80,1.)); a=255*(a/255)**gm; g=a.mean(2,keepdims=True); a=g+(a-g)*1.08; a=np.clip(a*vg,0,255)
    for j,h in enumerate(HITS):
        d=t-h
        if -.02<=d<.07: a=a*.84+255*.16*(1-max(0,d)/.09)
    hu=[(j,h) for j,h in enumerate(HITS) if h-.02<=t<h+(.32 if j%3<2 else .62)]
    if hu:
        j,h=hu[-1]; d=max(0,t-h); sc=1+.45*np.exp(-d*26)-.04*np.sin(min(1,d*8)*np.pi); comp(a,HU[j%3],W/2+(-60,60,0)[j%3]*k,H*(.27,.31,.285)[j%3],sc)
    else:
        c=[w for w in words if w[1]-.04<=t]
        if c:
            w=c[-1]; nx=[q[1] for q in words if q[1]>w[1]]; end=min(w[2]+.28,(nx[0]-.04) if nx else 1e9)
            if t<end: d=t-w[1]+.04; comp(a,cap(w[0]),W/2,H*(.27 if 55.3<w[1]<57.6 else .625),1+.16*np.exp(-d*24))
    p.stdin.write(np.clip(a,0,255).astype(np.uint8).tobytes())
p.stdin.close(); print('rc',p.wait(),'frames',len(have),'/',N)
