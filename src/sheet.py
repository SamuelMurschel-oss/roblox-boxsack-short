import sys,glob,os
from PIL import Image,ImageDraw
fs=sorted(glob.glob('out/sheet/*.png')); k=int(sys.argv[1]); n=int(sys.argv[2]); fs=fs[k:k+n]
W=8; H=-(-len(fs)//W); im=Image.new('RGB',(W*244,H*434))
for i,f in enumerate(fs):
    a=Image.open(f).convert('RGB').resize((244,434)); ImageDraw.Draw(a).text((4,4),os.path.basename(f)[:-4],fill='#0f0'); im.paste(a,(i%W*244,i//W*434))
im.save(sys.argv[3],quality=85)
