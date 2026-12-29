import bpy, numpy as np, math, random, os
from mathutils import Matrix, Vector, Euler
from PIL import Image, ImageDraw, ImageFont
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TEX=R+'/refs/tex'; os.makedirs(TEX,exist_ok=True)
pi=math.pi
def hexc(h):
    if not isinstance(h,str): return tuple(h)[:3]
    h=h.lstrip('#'); h=''.join(x*2 for x in h) if len(h)==3 else h; c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
# ---------- primitives: (V, F, N)
_c={}
def rbox(sx,sy,sz,r=.12,k=1):
    key=(round(sx,3),round(sy,3),round(sz,3),round(r,3),k)
    if key in _c: return _c[key]
    r=min(r,sx/2*.98,sy/2*.98,sz/2*.98); h=np.array([sx,sy,sz])/2-r
    a=np.concatenate([np.linspace(-1,0,k+1),np.linspace(0,1,k+1)]); a=np.tan(a*pi/4); s=np.array([-1]*(k+1)+[1]*(k+1)); n=len(a)
    A,B=np.meshgrid(a,a,indexing='ij'); SA,SB=np.meshgrid(s,s,indexing='ij')
    Vs=[];Ns=[];Fs=[]; off=0
    for ax in range(3):
        for sg in (-1,1):
            u,v=(ax+1)%3,(ax+2)%3
            d=np.zeros((n,n,3)); d[...,ax]=sg; d[...,u]=A; d[...,v]=B; d/=np.linalg.norm(d,axis=-1,keepdims=True)
            c=np.zeros((n,n,3)); c[...,ax]=sg*h[ax]; c[...,u]=SA*h[u]; c[...,v]=SB*h[v]
            Vs.append((c+r*d).reshape(-1,3)); Ns.append(d.reshape(-1,3))
            i=np.arange(n*n).reshape(n,n); q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
            if sg<0: q=q[:,::-1]
            Fs.append(q+off); off+=n*n
    _c[key]=(np.concatenate(Vs),np.concatenate(Fs),np.concatenate(Ns)); return _c[key]
def box(sx,sy,sz):
    key=('b',sx,sy,sz)
    if key in _c: return _c[key]
    V=[];F=[];N=[]
    for ax in range(3):
        for sg in(-1,1):
            u,v=(ax+1)%3,(ax+2)%3; b=len(V)
            for a,c in ((-1,-1),(1,-1),(1,1),(-1,1)):
                p=[0,0,0];p[ax]=sg;p[u]=a;p[v]=c; V.append([p[0]*sx/2,p[1]*sy/2,p[2]*sz/2]); q=[0,0,0];q[ax]=sg;N.append(q)
            F.append([b,b+1,b+2,b+3] if sg>0 else [b+3,b+2,b+1,b])
    _c[key]=(np.array(V,float),np.array(F),np.array(N,float)); return _c[key]
def lathe(prof,n=24,a0=0,a1=2*pi,smooth=True):
    """prof: list of (r,z) bottom->top outside; revolve about z"""
    P=np.array(prof,float); full=abs(a1-a0-2*pi)<1e-6; A=np.linspace(a0,a1,n+1); V=[];F=[];N=[];o=0
    segs=range(len(P)-1)
    for i in segs:
        p,q=P[i],P[i+1]; d=q-p; l=np.hypot(*d)
        if l<1e-9: continue
        nr,nz=d[1]/l,-d[0]/l
        def nn(j):
            if not smooth: return nr,nz
            c=[]
            for m in (j-1,j):
                if 0<=m<len(P)-1:
                    e=P[m+1]-P[m]; L=np.hypot(*e)
                    if L>1e-9:c.append((e[1]/L,-e[0]/L))
            s=np.array([w for w in c if w[0]*nr+w[1]*nz>.6]).sum(0) if c else np.array([nr,nz]); return s/np.linalg.norm(s)
        n0,n1=nn(i),nn(i+1); ca,sa=np.cos(A),np.sin(A)
        for (r,z),(a,b) in ((p,n0),(q,n1)):
            V.append(np.stack([r*ca,r*sa,np.full(n+1,z)],-1)); N.append(np.stack([a*ca,a*sa,np.full(n+1,b)],-1))
        i0=np.arange(n)+o; F.append(np.stack([i0,i0+1,i0+n+2,i0+n+1],-1)); o+=2*(n+1)
    return np.concatenate(V),np.concatenate(F),np.concatenate(N)
def cyl(r,h,n=16,b=0,r2=None):
    r2=r if r2 is None else r2
    if b: return lathe([(0,-h/2),(r-b,-h/2),(r,-h/2+b),(r2,h/2-b),(r2-b,h/2),(0,h/2)],n)
    return lathe([(0,-h/2),(r,-h/2),(r2,h/2),(0,h/2)],n)
def sph(r,n=14,sz=1.):
    a=np.linspace(-pi/2,pi/2,n//2+2); return lathe([(r*math.cos(x),r*sz*math.sin(x)) for x in a],n)
def hemi(r,n=16,sz=1.):
    a=np.linspace(0,pi/2,6); return lathe([(0,0)]+[(r*math.cos(x),r*sz*math.sin(x)) for x in a],n)
def torus(R_,r,n=20,m=10):
    a=np.linspace(-pi,pi,m+1); return lathe([(R_+r*math.cos(x),r*math.sin(x)) for x in a],n)
def prism(w,d,h):
    """gable roof: ridge along y... width x, depth y"""
    a=np.array
    V=[];F=[];N=[]
    def poly(ps):
        b=len(V); ps=[a(p,float) for p in ps]; n=np.cross(ps[1]-ps[0],ps[2]-ps[0]); n=n/np.linalg.norm(n)
        if len(ps)==3: ps.append(ps[2])
        for p in ps: V.append(p);N.append(n)
        F.append([b,b+1,b+2,b+3])
    x,y=w/2,d/2
    poly([(-x,-y,0),(x,-y,0),(0,-y,h)]); poly([(x,y,0),(-x,y,0),(0,y,h)])
    poly([(x,-y,0),(x,y,0),(0,y,h),(0,-y,h)]); poly([(-x,y,0),(-x,-y,0),(0,-y,h),(0,y,h)]); poly([(-x,y,0),(x,y,0),(x,-y,0),(-x,-y,0)])
    return a(V),a(F),a(N)
def M(p=(0,0,0),r=(0,0,0),s=1.):
    s=(s,s,s) if np.isscalar(s) else s
    return np.array(Matrix.LocRotScale(Vector(p),Euler(r),Vector(s)))
# ---------- materials
def mat(name,**k):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name)
    if not m.node_tree: m.use_nodes=True
    nt=m.node_tree; b=nt.nodes.get('Principled BSDF'); L=nt.links; N=nt.nodes
    kind=name
    at=N.new('ShaderNodeAttribute'); at.attribute_name='Col'; col=at.outputs['Color']
    tc=N.new('ShaderNodeTexCoord').outputs['Object']
    def noise(scale,detail=2,vec=tc):
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; L.new(vec,n.inputs['Vector']); return n.outputs['Fac'] if 'Fac' in n.outputs else n.outputs[0]
    def mul(c,fac,lo,hi):
        r=N.new('ShaderNodeMapRange'); L.new(fac,r.inputs['Value']); r.inputs['From Min'].default_value=.3; r.inputs['From Max'].default_value=.7; r.inputs['To Min'].default_value=lo; r.inputs['To Max'].default_value=hi
        v=N.new('ShaderNodeVectorMath'); v.operation='SCALE'; L.new(c,v.inputs[0]); L.new(r.outputs[0],v.inputs['Scale']); return v.outputs[0]
    def bump(f,st,d=.1):
        u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=st; u.inputs['Distance'].default_value=d; L.new(f,u.inputs['Height']); L.new(u.outputs[0],b.inputs['Normal'])
    rough,met=.55,0
    if kind=='skin': rough=.42
    if kind=='gloss': rough=.15
    if kind=='metal': rough,met=.32,.9; col=mul(col,noise(1.2),.8,1.1)
    if kind=='rust': rough,met=.7,.3; col=mul(col,noise(.7,4),.45,1.15)
    if kind=='grime': rough=.8; col=mul(col,noise(.45,4),.5,1.15)
    if kind=='wood':
        mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.6,1.6,.35); L.new(tc,mp.inputs['Vector']); f=noise(1.7,4,mp.outputs[0]); col=mul(col,f,.6,1.2); rough=.65
    if kind=='leather':
        v=N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=.9; L.new(tc,v.inputs['Vector']); bump(v.outputs['Distance'],.18,.4); col=mul(col,noise(.06,3),.72,1.12); rough=.42
    if kind=='grass': col=mul(col,noise(.35,3),.72,1.2); rough=.9
    if kind=='marble': col=mul(col,noise(.12,5),.86,1.04); rough=.18
    if kind=='water':
        n=N.new('ShaderNodeTexNoise'); n.noise_dimensions='4D'; n.inputs['Scale'].default_value=.45; n.name='W'; L.new(tc,n.inputs['Vector']); f=n.outputs[0]; bump(f,.5,.5)
        v=N.new('ShaderNodeTexVoronoi'); v.voronoi_dimensions='4D'; v.feature='SMOOTH_F1'; v.name='V'; v.inputs['Scale'].default_value=.33; L.new(tc,v.inputs['Vector'])
        r=N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value=.45; r.inputs['From Max'].default_value=.95; r.inputs['To Min'].default_value=.0; r.inputs['To Max'].default_value=1; L.new(v.outputs['Distance'],r.inputs['Value'])
        mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(r.outputs[0],mx.inputs[0]); L.new(col,mx.inputs[6]); mx.inputs[7].default_value=(.55,.95,1,1); col=mx.outputs[2]; rough=.08
        L.new(col,b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.25
    if kind.startswith('emit'):
        L.new(col,b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=float(kind[4:] or 4)
    L.new(col,b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=met
    return m
def imgmat(name,path,emit=0):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m=bpy.data.materials.new(name)
    if not m.node_tree: m.use_nodes=True
    N=m.node_tree.nodes; L=m.node_tree.links; b=N.get('Principled BSDF'); t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(path); t.extension='EXTEND'
    L.new(t.outputs[0],b.inputs['Base Color']); L.new(t.outputs[1],b.inputs['Alpha']); b.inputs['Roughness'].default_value=.5
    if emit: L.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    return m
# ---------- builder
class B:
    def __init__(s): s.V=[];s.F=[];s.N=[];s.C=[];s.MI=[];s.m=[];s.o=0
    def add(s,g,mt='plain',c='#ffffff',p=(0,0,0),r=(0,0,0),sc=1.,mx=None):
        V,F,N=g; T=M(p,r,sc)
        if mx is not None: T=mx@T
        A=T[:3,:3]; v=V@A.T+T[:3,3]; n=N@np.linalg.inv(A); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12
        if np.linalg.det(A)<0: F=F[:,::-1]
        if mt not in s.m: s.m.append(mt)
        s.V.append(v);s.N.append(n);s.F.append(F+s.o);s.C.append(np.tile(np.array([*hexc(c),1.]),(len(v),1)));s.MI.append(np.full(len(F),s.m.index(mt)));s.o+=len(v); return s
    def b(s,x,y,z,sx,sy,sz,c,mt='plain',r=(0,0,0),bev=.12,mx=None):  # center x,y, BASE z
        return s.add(rbox(sx,sy,sz,bev) if bev else box(sx,sy,sz),mt,c,(x,y,z+sz/2),r,mx=mx)
    def obj(s,name,coll,parent=None,loc=(0,0,0)):
        V=np.concatenate(s.V);F=np.concatenate(s.F);N=np.concatenate(s.N);C=np.concatenate(s.C);I=np.concatenate(s.MI)
        me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel().astype('f'))
        me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel().astype('i')); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype='i'))
        me.polygons.foreach_set('material_index',I.astype('i')); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
        for m in s.m: me.materials.append(mat(m))
        a=me.attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',C.ravel().astype('f'))
        me.update(); me.normals_split_custom_set_from_vertices(N.astype('f'))
        o=bpy.data.objects.new(name,me); coll.objects.link(o); o.parent=parent; o.location=loc; return o
def coll(name):
    if name in bpy.data.collections: return bpy.data.collections[name]
    c=bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); return c
def empty(name,c,parent=None,loc=(0,0,0)):
    o=bpy.data.objects.new(name,None); c.objects.link(o); o.parent=parent; o.location=loc; return o
def plane(name,w,h,m,c,parent=None,loc=(0,0,0),rot=(0,0,0)):
    """upright plane facing -Y"""
    me=bpy.data.meshes.new(name); me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)])
    u=me.uv_layers.new(); 
    for i,x in enumerate(((0,0),(1,0),(1,1),(0,1))): u.data[i].uv=x
    me.materials.append(m); o=bpy.data.objects.new(name,me); c.objects.link(o); o.parent=parent; o.location=loc; o.rotation_euler=rot; return o
def light(c,p,e,col='#ffd9a0',r=.8,parent=None,kind='POINT',size=10,rot=(0,0,0),name='L'):
    l=bpy.data.lights.new(name,kind); l.energy=e; l.color=hexc(col)
    if kind=='AREA': l.size=size
    elif kind!='SUN': l.shadow_soft_size=r
    o=bpy.data.objects.new(name,l); c.objects.link(o); o.location=p; o.rotation_euler=rot; o.parent=parent; return o
# ---------- textures: faces and signs
FONT=R+'/fonts/luckiest.ttf'; FONT2=R+'/fonts/lilita.ttf'
def mkfonts():
    from fontTools.ttLib import TTFont
    import glob
    for k,o in (('luckiest-guy',FONT),('lilita-one',FONT2)):
        if not os.path.exists(o): f=TTFont(glob.glob(R+f'/fonts/*{k}*/package/files/*latin-400-normal.woff2')[0]); f.flavor=None; f.save(o)
mkfonts()
def sign(text,w,h,bg='#f4e3c0',fg='#2a1a10',c=None,parent=None,loc=(0,0,0),rot=(0,0,0),emit=0,font=FONT,border=None,sz=None):
    W=512; H=int(W*h/w); im=Image.new('RGBA',(W,H),bg if bg else (0,0,0,0)); d=ImageDraw.Draw(im); lines=text.split('\n')
    s=sz or 400
    while True:
        f=ImageFont.truetype(font,s); bb=[d.textbbox((0,0),l,font=f) for l in lines]
        if max(b[2]-b[0] for b in bb)<W*.88 and s*1.02*len(lines)<H*.92: break
        s-=6
    for i,l in enumerate(lines): d.text((W/2,H/2+(i-(len(lines)-1)/2)*s*1.0+s*.06),l,font=f,fill=fg,anchor='mm')
    if border: d.rectangle([4,4,W-5,H-5],outline=border,width=14)
    n='sg_%x'%(hash((text,w,h,bg,fg,emit))&0xffffffff); p=f'{TEX}/{n}.png'; im.save(p)
    return plane(n,w,h,imgmat(n,p,emit),c,parent,loc,rot)
def face_tex(kind):
    p=f'{TEX}/face_{kind}.png'; S=4; W=256*S
    im=Image.new('RGBA',(W,W),(0,0,0,0)); d=ImageDraw.Draw(im); K=(22,16,20,255)
    def e(x,y,rx,ry,c=K): d.ellipse([(x-rx)*S,(y-ry)*S,(x+rx)*S,(y+ry)*S],fill=c)
    def arc(x,y,rx,ry,a,b,w=7,c=K): d.arc([(x-rx)*S,(y-ry)*S,(x+rx)*S,(y+ry)*S],a,b,fill=c,width=int(w*S))
    def ln(pts,w=7,c=K):
        d.line([(x*S,y*S) for x,y in pts],fill=c,width=int(w*S),joint='curve')
        for x,y in (pts[0],pts[-1]): e(x,y,w/2,w/2,c)
    X=(78,178); Y=108
    base,_,talk=kind.partition('+')
    big=base in('shock','scared')
    for i,x in enumerate(X):
        sg=-1 if i==0 else 1
        if base in('happy','laugh'): arc(x,Y+10,19,22,190,350,8)
        elif base=='sleep': arc(x,Y-6,18,14,10,170,7)
        elif base=='cool': pass
        elif base=='dizzy': arc(x,Y,18,18,0,300,6); arc(x,Y,9,9,120,420,6)
        elif base=='dead': e(x,Y+2,13,17); d.rectangle([(x-20)*S,(Y-22)*S,(x+20)*S,(Y-3)*S],fill=(0,0,0,0)); ln([(x-17,Y-3),(x+17,Y-3)],7)
        else:
            e(x,Y,(24 if big else 14),(28 if big else 21),(255,255,255,255) if big else K)
            if big: e(x,Y,24,28,K); e(x,Y,20,24,(255,255,255,255)); e(x,Y+2,9,11,K)
            else: e(x-4,Y-8,5,6,(255,255,255,255))
        if base in('angry','det','grr'): ln([(x-sg*22,Y-22),(x+sg*22,Y-40)],9)
        if base in('sad','worry','scared'): ln([(x-sg*20,Y-44),(x+sg*20,Y-30)],7)
        if base=='smug': ln([(x-20,Y-34-(6 if i else 0)),(x+20,Y-34-(6 if i else 0))],8)
    mx,my=128,182; red=(196,48,60,255); tong=(255,128,140,255)
    def mouth(rx,ry,flat=True):
        d.pieslice([(mx-rx)*S,(my-ry-8)*S,(mx+rx)*S,(my+ry-8)*S],0,180,fill=K) if flat else e(mx,my,rx,ry)
        if flat: d.pieslice([(mx-rx+7)*S,(my-ry-1)*S,(mx+rx-7)*S,(my+ry-15)*S],0,180,fill=red)
        else: e(mx,my+2,rx-5,ry-5,red)
    if talk=='o': mouth(17,17,False)
    elif talk=='a': mouth(26,30)
    elif base in('happy','laugh'): mouth(38 if base=='laugh' else 32,42 if base=='laugh' else 34)
    elif base in('smile',): arc(mx,my-20,30,28,25,155,7)
    elif base=='cool': arc(mx,my-16,28,22,20,130,8)
    elif base=='smug': arc(mx+4,my-20,30,24,20,110,8)
    elif base in('shock','scared'): mouth(17,22,False)
    elif base in('angry','det','dead','neutral'): ln([(mx-20,my),(mx+20,my)],8)
    elif base=='grr':
        d.rounded_rectangle([(mx-34)*S,(my-14)*S,(mx+34)*S,(my+14)*S],8*S,fill=K); d.rounded_rectangle([(mx-28)*S,(my-8)*S,(mx+28)*S,(my+8)*S],4*S,fill=(255,255,255,255))
        for q in (-14,0,14): ln([(mx+q,my-8),(mx+q,my+8)],3)
    elif base in('sad','worry'): arc(mx,my+22,24,22,205,335,7)
    elif base=='dizzy': ln([(mx-26,my),(mx-13,my-8),(mx,my),(mx+13,my-8),(mx+26,my)],7)
    elif base=='sleep': mouth(10,10,False)
    if base=='cool':
        d.rounded_rectangle([34*S,82*S,122*S,132*S],16*S,fill=K); d.rounded_rectangle([134*S,82*S,222*S,132*S],16*S,fill=K); ln([(20,88),(236,88)],10)
        for q in(52,152): d.polygon([(q*S,88*S),((q+14)*S,88*S),((q+2)*S,124*S),((q-8)*S,124*S)],fill=(120,170,220,255))
    q=p+'.%d.png'%os.getpid(); im.resize((512,512),Image.LANCZOS).save(q); os.replace(q,p); return p
def face_mat(k):
    n='face_'+k
    return bpy.data.materials.get(n) or imgmat(n,face_tex(k))
# ---------- characters
SK=['#f2c9a0','#e3a878','#c98a5a','#8d5a3a','#6b4028','#ffd9b8','#f5d0b0']
HC=['#3a2318','#1c1512','#6e4322','#c98a30','#a8401c','#e8d9b0','#8a8a92','#4b2f5a']
class Char:
    n=0
    def __init__(s,c,parent=None,skin=None,shirt='#3a7bd5',pants='#2b3550',shoe='#222222',hair='spiky',hc='#3a2318',face='smile',hat=None,hatc='#d33',sleeve='long',text=None,textc='#fff',scale=1.,rng=random,belly=None,extra=None):
        Char.n+=1; nm='ch%d'%Char.n; s.scale=scale; s.c=c; skin=skin or rng.choice(SK)
        s.root=empty(nm,c,parent); s.body=empty(nm+'b',c,s.root); k=2
        t=B(); t.add(rbox(2,1,2,.16,k),'plain',shirt,(0,0,1)); t.add(rbox(1.96,.98,.42,.12,k),'plain',pants,(0,0,.14))
        if belly: t.add(rbox(1.3,.1,1.5,.05,k),'plain',belly,(0,-.5,1.1))
        if extra=='hood':
            t.add(torus(.62,.24,20,10),'plain',shirt,(0,.08,2.0),(0.15,0,0),(1.05,.85,.8))
            for q in(-.25,.25): t.add(cyl(.045,.3,8),'plain','#f5f0e6',(q,-.53,1.68)); t.add(sph(.07,8),'plain','#f5f0e6',(q,-.53,1.5))
            t.add(rbox(1.2,.12,.46,.05,k),'plain',shirt,(0,-.5,.46))
        if extra=='suit':
            t.add(rbox(.5,.06,1.1,.02),'plain','#ffffff',(0,-.5,1.5)); t.add(rbox(.16,.06,.95,.02),'plain','#c22',(0,-.53,1.45))
        if extra=='apron': t.add(rbox(1.4,.08,1.7,.04),'plain','#f3ead6',(0,-.5,.85))
        if extra=='tank':
            for q in(-1,1): t.add(rbox(.42,1.03,.5,.1),'skin',skin,(q*.82,0,1.78))
        if extra=='vest': t.add(rbox(2.06,1.06,1.5,.14),'plain','#ff7a1a',(0,0,1.2)); t.add(rbox(2.08,1.08,.18,.05),'emit1','#fff27a',(0,0,1.1))
        if extra=='bikini': t.add(rbox(2.02,1.02,1.2,.14),'skin',skin,(0,0,1.45))
        s.torso=t.obj(nm+'t',c,s.body,(0,0,2))
        h=B(); h.add(rbox(1.36,1.22,1.24,.36,3),'skin',skin,(0,0,.62)); s._hair(h,hair,hc,hat,hatc); s.head=h.obj(nm+'h',c,s.torso,(0,0,1.98))
        s.face=plane(nm+'f',1.12,1.12,face_mat(face),c,s.head,(0,-.622,.6)); s.fk=face
        s.arms=[];s.legs=[]
        for sg in(-1,1):
            a=B(); sl={'long':1.5,'short':.8,'none':0}[sleeve]
            a.add(rbox(.92,.92,1.98,.16,k),'skin',skin,(0,0,-.75))
            if sl: a.add(rbox(.97,.97,sl,.16,k),'plain',shirt,(0,0,.27-sl/2))
            s.arms.append(a.obj(nm+'a',c,s.torso,(sg*1.47,0,1.72)))
            l=B(); l.add(rbox(.95,.95,1.95,.13,k),'plain' ,pants,(0,0,-.98)); l.add(rbox(.99,1.12,.42,.12,k),'plain',shoe,(0,-.06,-1.8)); s.legs.append(l.obj(nm+'l',c,s.body,(sg*.5,0,2)))
        if text: s.txt=sign(text,1.5,.6,None,textc,c,s.torso,(0,-.515,1.02 if not extra=='hood' else 1.08))
        s.at(0,0,0); s.ph=rng.random()*10; s.sp=rng.uniform(.85,1.2)
    def _hair(s,h,k,hc,hat,hatc):
        P='plain'; rg=random.Random(hash((k,hc))&0xffff)
        cap=lambda:h.add(rbox(1.46,1.32,.52,.24,2),P,hc,(0,.03,1.14))
        back=lambda z,hh:h.add(rbox(1.46,.4,hh,.15,2),P,hc,(0,.52,z))
        if hat is None or hat in('band','phones'):
            if k=='spiky':
                cap(); back(.85,.7)
                for i in range(15): x=rg.uniform(-.6,.6);y=rg.uniform(-.55,.55); h.add(rbox(.34,.34,.62,.1),P,hc,(x,y,1.38),(-y*.9+rg.uniform(-.2,.2),x*.9+rg.uniform(-.2,.2),rg.random()))
                for x in(-.45,-.1,.3): h.add(rbox(.34,.2,.36,.08),P,hc,(x,-.6,1.08),(0,.3,0))
            elif k=='bowl': cap(); back(.7,.9); h.add(rbox(1.5,.3,.42,.12,2),P,hc,(0,-.53,1.1)); [h.add(rbox(.22,1.2,.75,.1,2),P,hc,(q*.68,.1,.85)) for q in(-1,1)]
            elif k=='bun': cap(); back(.8,.8); h.add(sph(.42,14),P,hc,(0,.15,1.68)); h.add(rbox(1.44,.22,.25,.1,2),P,hc,(0,-.58,1.2),(0,.1,0))
            elif k=='long': cap(); back(.2,1.9); [h.add(rbox(.24,.9,1.6,.1,2),P,hc,(q*.7,.25,.45)) for q in(-1,1)]; h.add(rbox(1.0,.22,.3,.1,2),P,hc,(-.2,-.58,1.17),(0,-.2,0))
            elif k=='pony': cap(); back(.85,.7); h.add(rbox(.42,.42,1.4,.18,2),P,hc,(0,.95,.75),(.35,0,0)); h.add(rbox(1.44,.22,.25,.1,2),P,hc,(0,-.58,1.2))
            elif k=='curly': [h.add(sph(rg.uniform(.27,.4),10),P,hc,(math.cos(a)*.56,math.sin(a)*.5+.05,1.1+rg.random()*.3)) for a in np.linspace(0,6.28,11)]; [h.add(sph(.4,10),P,hc,(x,y,1.42)) for x in(-.3,.3) for y in(-.25,.3)]
            elif k=='flat': h.add(rbox(1.42,1.3,.62,.12,2),P,hc,(0,.04,1.3)); back(.95,.5)
            elif k=='mohawk': [h.add(rbox(.3,.36,.7,.08),P,hc,(0,y,1.45),(-y*.7,0,0)) for y in np.linspace(-.5,.55,5)]
            elif k=='gran': cap(); back(.85,.7); h.add(sph(.45,14),P,hc,(0,.35,1.55)); [h.add(torus(.2,.035,16,6),'metal','#222222',(q*.27,-.66,.62),(pi/2,0,0)) for q in(-1,1)]
        if hat=='band': h.add(rbox(1.42,1.28,.24,.08,2),P,hatc,(0,0,.98))
        if hat=='cap': h.add(rbox(1.46,1.34,.5,.24,2),P,hatc,(0,.02,1.16)); h.add(rbox(1.1,.7,.1,.05),P,hatc,(0,-.85,1.0)); back(.75,.5) if k!='bald' else 0
        if hat=='beanie': h.add(rbox(1.5,1.38,.75,.36,3),P,hatc,(0,.02,1.22)); h.add(rbox(1.54,1.42,.28,.12,2),P,hatc,(0,.02,.98)); h.add(sph(.2,10),P,'#ffffff',(0,0,1.7))
        if hat=='hard': h.add(hemi(.8,18,.85),'gloss',hatc,(0,0,1.0)); h.add(cyl(.98,.1,20),'gloss',hatc,(0,-.08,1.02)); h.add(rbox(.2,1.4,.2,.08),'gloss',hatc,(0,0,1.62))
        if hat=='top': h.add(cyl(.98,.1,20),'plain',hatc,(0,0,1.22)); h.add(cyl(.66,1.1,20,.05),'plain',hatc,(0,0,1.8)); h.add(cyl(.68,.2,20),'plain','#c9a227',(0,0,1.4))
        if hat=='chef': h.add(cyl(.62,.5,16),P,'#ffffff',(0,0,1.4)); h.add(sph(.78,14,.6),P,'#ffffff',(0,0,1.85))
        if hat=='crown': h.add(cyl(.6,.3,16),'metal','#ffc93c',(0,0,1.45)); [h.add(cyl(.12,.35,8,0,.01),'metal','#ffc93c',(math.cos(a)*.55,math.sin(a)*.55,1.72)) for a in np.linspace(0,6.28,8)[:-1]]
        if hat=='towel': h.add(rbox(1.5,1.4,.5,.22,2),P,hatc,(0,0,1.2)); h.add(sph(.5,12,.8),P,hatc,(0,.1,1.65))
        if hat=='phones': h.add(torus(.78,.09,20,8),P,hatc,(0,0,.8),(pi/2,0,0)); [h.add(cyl(.32,.28,14,.05),P,hatc,(q*.78,0,.65),(0,pi/2,0)) for q in(-1,1)]
    def at(s,x,y,z,yaw=0,roll=0,pitch=0,sc=None):
        s.root.location=(x,y,z); s.root.rotation_euler=(0,0,yaw); q=sc or s.scale; s.root.scale=(q,q,q); s.body.location=(0,0,0); s.body.rotation_euler=(pitch,roll,0); s.pose(); return s
    def pose(s,la=0,ra=0,lo=.06,ro=.06,ll=0,rl=0,hx=0,hy=0,hz=0,tx=0,tz=0):
        """arm raise fwd (rad), arm outward, leg fwd, head pitch/roll/yaw"""
        s.arms[0].rotation_euler=(-la,lo,0); s.arms[1].rotation_euler=(-ra,-ro,0)
        s.legs[0].rotation_euler=(-ll,0,0); s.legs[1].rotation_euler=(-rl,0,0); s.head.rotation_euler=(hx,hy,hz); s.torso.rotation_euler=(tx,0,tz); return s
    def f(s,k):
        if k!=s.fk: s.fk=k; s.face.data.materials[0]=face_mat(k)
        return s
    vis=True; off=False
    def show(s,v=True):
        if s.vis==v: return
        s.vis=v
        for o in(s.torso,s.head,s.face,*s.arms,*s.legs): o.hide_render=not v
        if hasattr(s,'txt'): s.txt.hide_render=not v
    def lift(s,dz): s.body.location.z=dz; return s
def rnd_char(c,parent,rng,style='poor',scale=None,**k):
    pal={'poor':['#6b5a48','#5c6650','#7a5a4a','#4e5a66','#8a7a5a','#6d4a4a','#566a5e','#8a5a34'],'mid':['#e8785a','#4aa6c9','#f0b84a','#6bbf6b','#c97ab8','#5a7ad0','#e85a7a','#f2f0e6'],'rich':['#ffffff','#ff5a8a','#ffd23c','#3cd0c0','#7a5aff','#ff8a3c','#3c9aff','#f7f3e8']}[style]
    pn={'poor':['#3a3a40','#4a3f35','#2f3a44','#54483a'],'mid':['#2f4470','#5a4a3a','#44546a','#7a3a4a'],'rich':['#ffffff','#1f2a44','#ff6a9a','#2ac0b0','#ffb03c']}[style]
    kw=dict(shirt=rng.choice(pal),pants=rng.choice(pn),hair=rng.choice(['spiky','bowl','bun','long','pony','curly','flat','mohawk']),hc=rng.choice(HC),face=rng.choice({'poor':['worry','neutral','sad','smile'],'mid':['smile','happy','smile'],'rich':['cool','happy','smug','smile']}[style]),sleeve=rng.choice(['long','short']),shoe=rng.choice(['#222222','#5a3a22','#eeeeee']),scale=scale or rng.choice([1,1,1,.95,1.05,.72]),rng=rng)
    kw.update(k); return Char(c,parent,**kw)
sin,cos=math.sin,math.cos
def act(ch,kind,t):
    p=t*ch.sp+ch.ph; w=2*pi
    if kind=='idle': ch.pose(.08*sin(p*2),-.08*sin(p*2),.08+.04*sin(p*2.4),.08+.04*sin(p*2.4),hz=.35*sin(p*.8)); ch.lift(0)
    elif kind=='walk': q=sin(p*w*1.5); ch.pose(q*.8,-q*.8,ll=-q*.75,rl=q*.75,hy=.05*q); ch.lift(abs(cos(p*w*1.5))*.16)
    elif kind=='run': q=sin(p*w*2.4); ch.pose(q*1.4,-q*1.4,ll=-q*1.1,rl=q*1.1,tx=-.0,hy=.06*q); ch.lift(abs(cos(p*w*2.4))*.4)
    elif kind=='panic': q=sin(p*w*2.6); ch.pose(pi-.3+.3*q,pi-.3-.3*q,.25,.25,-q*1.0,q*1.0,hz=.3*sin(p*9)); ch.lift(abs(cos(p*w*2.6))*.45)
    elif kind=='hammer': q=(p*2.2)%1; a=2.6*(1-q**.5) if q<.35 else 2.6*((q-.35)/.65); ch.pose(.7,.5+a*.75,tx=.12,hx=.15); ch.lift(0)
    elif kind=='cheer': q=abs(sin(p*w*1.3)); ch.pose(pi-.25+.2*sin(p*14),pi-.25-.2*sin(p*14),.25,.25); ch.lift(q*.9)
    elif kind=='wave': ch.pose(.1,pi-.15,.1,.35+.35*sin(p*w*1.9),hy=.1*sin(p*6)); ch.lift(0)
    elif kind=='dance': q=sin(p*w*1.1); ch.pose(1.4+1.2*q,1.4-1.2*q,.4,.4,.35*q,-.35*q,hy=.18*q,tz=.35*q); ch.lift(abs(q)*.35)
    elif kind=='laugh': q=sin(p*w*3); ch.pose(.7+.1*q,.7+.1*q,-.2,-.2,hx=-.25+.12*q,tx=-.12+.06*q); ch.lift(.08*abs(q))
    elif kind=='sit2': ch.pose(.6,.6,-.1,-.1,1.5,1.5,hx=.1*sin(p*2)); ch.lift(-1.4)
    elif kind=='sit': ch.pose(.5,.5,.1,.1,pi/2-.05,pi/2+.05,hz=.3*sin(p*.7)); ch.lift(-1.5)
    elif kind=='point': ch.pose(.1,pi*.62+.08*sin(p*8),hx=-.3); ch.lift(0)
    elif kind=='lie': ch.pose(.2,.2,.5,.5); ch.lift(0)
    elif kind=='sweep': q=sin(p*w*.9); ch.pose(.9+.2*q,.9-.1*q,-.1,-.15,tz=.4*q,hx=.2); ch.lift(0)
    elif kind=='carry': q=sin(p*w*1.4); ch.pose(pi-.1,pi-.1,.05,.05,-q*.7,q*.7); ch.lift(abs(q)*.1)
    elif kind=='climb': q=sin(p*w*1.2); ch.pose(2.5+.5*q,2.5-.5*q,ll=.7+.5*q,rl=.7-.5*q,hx=-.35)
    elif kind=='hold': ch.pose(pi*.55,pi*.55,-.1,-.1); ch.lift(0)
    elif kind=='talk': ch.pose(.5+.3*sin(p*5),.6+.35*sin(p*4+1),.15,.2,hy=.06*sin(p*5)); ch.lift(0)
    return ch
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def eout(x): x=min(1,max(0,x)); return 1-(1-x)**3
def lerp(a,b,x): return a+(b-a)*x
def lv(a,b,x): return tuple(lerp(i,j,x) for i,j in zip(a,b))
