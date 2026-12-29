from lib import *
RB=46; ZM=6; ZP=82; ZR=164; ZT=232; HK=(0,0,322); GF=-95; OPEN=math.radians(64)
A0,A1=-pi/2+OPEN,1.5*pi-OPEN
rng=random.Random(7)
P=lambda a,r,z=0:(r*cos(math.radians(a)),r*sin(math.radians(a)),z)
class World: pass
W=World(); W.act=[]   # (set,char,kind,pos,yaw,path)
def person(st,c,kind,pos,yaw=0,path=None,**k):
    sty={'mid':'mid','poor':'poor','rich':'rich'}[st]; ch=rnd_char(c,W.bag,rng,sty,**k); a=dict(set=st,ch=ch,kind=kind,pos=pos,yaw=yaw,path=path,face=ch.fk,v=rng.uniform(9,17),r=rng.uniform(-.5,.5)); W.act.append(a); return a
def chain(b,p,q,r=2.2,t=.55,mt='metal',c='#9aa3ad'):
    p,q=Vector(p),Vector(q); d=q-p; n=max(1,int(d.length/(r*1.55))); rot=d.to_track_quat('Z','Y')
    for i in range(n):
        m=Matrix.LocRotScale(p+d*((i+.5)/n),rot,Vector((1,1,1)))@Matrix.Rotation(i%2*pi/2,4,'Z')@Matrix.Rotation(pi/2,4,'X')@Matrix.Scale(.72,4,(1,0,0))
        b.add(torus(r,t,14,8),mt,c,mx=np.array(m))
def beam(b,p,q,w,c,mt='plain',n=6):
    p,q=Vector(p),Vector(q); d=q-p; m=Matrix.LocRotScale((p+q)/2,d.to_track_quat('Z','Y'),Vector((1,1,1))); b.add(cyl(w,d.length,n),mt,c,mx=np.array(m))
def tree(b,x,y,z,s=1,c='#4fae4a'):
    b.add(cyl(.45*s,4*s,8),'wood','#7a4f2c',(x,y,z+2*s))
    for i,(dx,dy,dz,r) in enumerate([(0,0,5.6,2.4),(1.3,.4,4.8,1.6),(-1.3,-.3,4.9,1.7),(.2,-.9,6.9,1.5)]): b.add(sph(r*s,10),'grass',c,(x+dx*s,y+dy*s,z+dz*s))
def palm(b,x,y,z,h=11):
    px,pz=x,z
    for i in range(7): b.add(cyl(.55-.03*i,h/7+.15,8,0,.5-.03*i),'wood','#a87f4e',(x+.08*i*i*.6,y,z+h/7*(i+.5)))
    tx=x+.08*36*.6
    for i in range(8):
        a=i*pi/4+.2
        for j in range(5):
            r=.8+j*1.05; b.add(rbox(1.25,.85-.1*j,.12,.05),'grass','#3fa64f' if i%2 else '#56bd5c',(tx+cos(a)*r,y+sin(a)*r,z+h+.6-.09*j*j*1.1),(0,.12+.2*j,a))
    for q in(0,2,4): b.add(sph(.4,8),'wood','#6b4526',(tx+.5*cos(q),y+.5*sin(q),z+h-.2))
def house(b,x,y,z,yaw,w,d,h,col,roof,lit=True,mt='plain'):
    mx=M((x,y,z),(0,0,yaw)); a=lambda *q,**k:b.b(*q,mx=mx,**k)
    a(0,0,0,w,d,h,col,mt=mt); a(0,0,0,w+.4,d+.4,.7,'#9a9aa0'); b.add(prism(w+1.8,d+1.6,w*.42),'plain',roof,(0,0,h-.05),mx=mx)
    b.add(prism(w*.86,d+1.66,w*.33),'plain',col,(0,0,h),mx=mx); f=-d/2
    a(0,f-.12,.6,1.9,.3,3.9,'#ffffff'); a(0,f-.2,.6,1.5,.3,3.6,'#b5472f'); b.add(sph(.13,8),'metal','#ffd75a',(.5,f-.4,2.3),mx=mx); a(0,f-1,0,2.8,1.8,.45,'#c9c4ba')
    g='#ffe39a' if lit else '#a9dcf5'
    for sx in(-1,1):
        X=sx*w*.31; a(X,f-.1,2,2.2,.3,2.3,'#ffffff'); a(X,f-.16,2.2,1.8,.3,1.9,g,mt='emit1',bev=0); a(X,f-.3,2.2,.14,.2,1.9,'#ffffff',bev=0); a(X,f-.3,3.05,1.8,.2,.14,'#ffffff',bev=0); a(X,f-.45,1.6,2.1,.6,.5,'#8a5a33'); 
        for q in(-.7,0,.7): b.add(sph(.33,8),'grass',rng.choice(['#ff6b8a','#ffd23c','#ff914d','#4fae4a']),(X+q,f-.45,2.2),mx=mx)
    if h>7:
        for sx in(-1,0,1): a(sx*w*.31,f-.1,h-3,1.8,.3,2,'#ffffff'); a(sx*w*.31,f-.16,h-2.8,1.4,.3,1.6,g,mt='emit1',bev=0)
    b.add(cyl(.75,.3,14),'emit1',g,(0,f-.75,h+w*.12),(pi/2,0,0),mx=mx)
    a(w*.28,d*.15,h+w*.1,1.2,1.2,3,'#a5523c')
def lamp(b,c,x,y,z,e=350,col='#ffd9a0',h=7):
    b.add(cyl(.18,h,8),'metal','#30343c',(x,y,z+h/2)); b.add(sph(.55,10),'emit6',col,(x,y,z+h+.3)); b.add(cyl(.75,.18,10),'metal','#30343c',(x,y,z+h+.85))
    if e: light(c,(x,y-.3,z+h-.6),e,col,.6,W.bag)
def shack(b,x,y,z,yaw,w,d,h,rs):
    mx=M((x,y,z),(rs.uniform(-.05,.05),rs.uniform(-.07,.07),yaw)); cs=['#7a5a3c','#5f4a36','#8a6a48','#6a5a4c','#4f5a5e','#7d4a38','#5a6a5c']
    n=int(w/1.1); base=rs.choice(cs); b.add(box(w-.3,d-.3,h-.2),'grime','#2c2420',(0,0,h/2),mx=mx)
    for i in range(n):  # planks front
        X=-w/2+w*(i+.5)/n; hh=h*rs.uniform(.86,1.08)
        if abs(X)<1.0: b.add(box(w/n*.9,.18,h-4),'wood',base,(X,-d/2,h-(h-4)/2),mx=mx)
        else: b.add(box(w/n*.92,.2,hh),'wood',rs.choice([base,base,rs.choice(cs)]),(X,-d/2,hh/2),(0,rs.uniform(-.05,.05),0),mx=mx)
    for sx in(-1,1): b.add(box(.2,d,h),'wood',rs.choice(cs),(sx*w/2,0,h/2),mx=mx)
    b.add(box(1.9,.2,3.7),'wood',rs.choice(['#4a6a70','#7a3a2c','#5a4a30']),(.1,-d/2-.15,1.85),(0,rs.uniform(-.08,.05),0),mx=mx)
    for i in range(int(w/1.2)+1): b.add(cyl(.62,d+2,8),'rust',rs.choice(['#7c6a5c','#8a4f34','#6a7076']),(-w/2+i*1.2,-.3,h+.15+rs.uniform(-.08,.1)),(pi/2+.12,0,0),(1,.35,1),mx=mx)
    X=w*.3*rs.choice([-1,1])
    if w>5:
        lit=rs.random()<.6; b.add(box(1.7,.25,1.6),'emit3' if lit else 'plain','#ff9a3c' if lit else '#15181c',(X,-d/2-.05,2.8),(0,rs.uniform(-.12,.12),0),mx=mx)
        for q in(.3,-.35): b.add(box(2.4,.15,.32),'wood',rs.choice(cs),(X,-d/2-.25,2.8+q*1.2),(0,q+rs.uniform(-.2,.2),0),mx=mx)
    if rs.random()<.6: b.add(cyl(.28,2.4,8),'rust','#6a6a6a',(-X,.5,h+1.2),(rs.uniform(-.2,.2),rs.uniform(-.25,.25),0),mx=mx)
    if rs.random()<.5: b.add(box(1.8,.12,1.4),'grime',rs.choice(['#4a6a8a','#8a3a3a','#7a7a4a']),(-X*.9,-d/2-.2,h*.62),(0,.2,0),mx=mx)
def crate(b,x,y,z,s,yaw=0,c='#9a7044'):
    mx=M((x,y,z+s/2),(0,0,yaw)); b.add(box(s*.94,s*.94,s*.94),'wood',c,mx=mx)
    for a in(-1,1):
        for q in(-1,1): b.add(box(s,s*.14,s*.14),'wood','#6e4d2c',(0,a*s*.45,q*s*.45),mx=mx); b.add(box(s*.14,s*.14,s),'wood','#6e4d2c',(a*s*.45,q*s*.45,0),mx=mx); b.add(box(s*.14,s,s*.14),'wood','#6e4d2c',(a*s*.45,0,q*s*.45),mx=mx)
def barrel(b,x,y,z,c='#5a6a70',fire=False):
    b.add(cyl(1,2.6,14,.08),'rust',c,(x,y,z+1.3)); [b.add(torus(1.02,.08,14,6),'rust','#444444',(x,y,z+q)) for q in(.8,1.8)]
    if fire: [b.add(cyl(.32,1.3,6,0,.02),'emit6',['#ff7a1a','#ffb52e','#ff4a12'][i%3],(x+.4*cos(i*2.1),y+.4*sin(i*2.1),z+2.9+.2*(i%2)),(.2*cos(i),.2*sin(i),0)) for i in range(5)]
def tire(b,x,y,z,r=1.3,rot=(0,0,0)): b.add(torus(r,.5,16,8),'plain','#1c1c1e',(x,y,z),rot)
def lounger(b,x,y,z,yaw,c):
    mx=M((x,y,z),(0,0,yaw)); a=lambda *q,**k:b.b(*q,mx=mx,**k); a(0,-1,.8,2.4,4.4,.35,'#ffffff'); a(0,1.9,.9,2.4,2.6,.35,'#ffffff',r=(.75,0,0)); a(0,-1,1.1,2.1,4.2,.35,c); a(0,1.8,1.25,2.1,2.4,.35,c,r=(.75,0,0))
    for q in(-1,1):
        for w in(-2.8,1): a(q,w,0,.2,.2,.9,'#d9b04a')
def umbrella(b,x,y,z,c1,c2,h=7,r=4):
    b.add(cyl(.12,h,8),'metal','#ffffff',(x,y,z+h/2))
    for i in range(12):
        g=lathe([(r,0),(0,1.7)],2,i*pi/6,(i+1)*pi/6); b.add(g,'plain',c1 if i%2 else c2,(x,y,z+h-1)); b.add((g[0],g[1][:,::-1],-g[2]),'plain',c1 if i%2 else c2,(x,y,z+h-1.05))
    b.add(sph(.2,8),'metal','#ffcf4a',(x,y,z+h+.8))
def floatie(c,parent,col='#ff5fa2',col2='#ffffff',r=1.7):
    b=B()
    for i in range(8): b.add(lathe([(r+.6*cos(x),.6*sin(x)) for x in np.linspace(-pi,pi,11)],3,i*pi/4,(i+1)*pi/4),'gloss',col if i%2 else col2)
    return b.obj('float',c,parent)
def villa(b,x,y,z,yaw,w,d,h):
    mx=M((x,y,z),(0,0,yaw)); a=lambda *q,**k:b.b(*q,mx=mx,**k)
    a(0,0,0,w,d,h,'#fbf7ee',mt='marble'); a(-.5,-1,h,w*1.12,d*1.2,.7,'#ffffff',mt='marble'); a(-.5,-1,h+.7,w*1.13,d*1.21,.25,'#e2b13c',mt='metal')
    a(w*.12,.6,h+.9,w*.6,d*.75,h*.8,'#fbf7ee',mt='marble'); a(w*.12,.2,h*1.8+.9,w*.7,d*.95,.6,'#ffffff',mt='marble'); a(w*.12,.2,h*1.8+1.5,w*.71,d*.96,.2,'#e2b13c',mt='metal')
    a(-w*.12,-d/2,.5,w*.62,.3,h-1.2,'#fff0c0',mt='emit1',bev=0); a(w*.12,-d*.375+.6,h+1.5,w*.48,.3,h*.55,'#fff0c0',mt='emit1',bev=0)
    for i in range(5): a(-w*.43+i*w*.155,-d/2-.15,.5,.22,.3,h-1.2,'#e2b13c',mt='metal',bev=0)
    for sx in(-1,1): b.add(cyl(.55,h,14),'marble','#ffffff',(sx*w*.52-.5,-d*.66,h/2),mx=mx); b.add(cyl(.8,.4,14),'metal','#e2b13c',(sx*w*.52-.5,-d*.66,.2),mx=mx)
    for i in range(7): a(w*.12-w*.32+i*w*.107,-d*.66,h+.95,.12,.12,1.4,'#e2b13c',mt='metal',bev=0)
    a(w*.12,-d*.66,h+2.3,w*.68,.16,.16,'#e2b13c',mt='metal',bev=0)
# ================================================================ SHELL
def build_shell():
    c=coll('shell'); W.pivot=empty('pivot',c,None,HK); W.bag=empty('BAG',c,W.pivot,(0,0,-HK[2]))
    b=B(); red='#c22a22'
    b.add(lathe([(RB+1.5,-6),(RB+3,0),(RB+3,ZT)],60,A0,A1),'leather',red)
    for z in(-4,ZP-6,ZR-6,ZT-3): b.add(lathe([(RB+3.2,z),(RB+4,z+.6),(RB+4,z+6),(RB+3.2,z+6.6)],60,A0,A1),'leather','#26201f')
    for a in(A0,A1):  # rolled cut edges with stitches
        x,y=(RB+1.5)*cos(a),(RB+1.5)*sin(a); b.add(cyl(2.3,ZT+4,10),'leather','#e6483a',(x,y,ZT/2-1))
        for i in range(48): b.add(rbox(3.4,1.2,.9,.3),'plain','#fff1cf',(x*1.0,y-2.0,i*4.8+3),(0,.5,0))
    b.add(lathe([(0,-10),(RB-6,-9),(RB+3.5,-5),(RB+3.5,-1),(0,-1)],48),'leather','#26201f')
    for z,cc in((ZP,'#4a3a30'),(ZR,'#8f6d3a')):
        b.add(lathe([(0,z-7),(RB+1,z-7),(RB+1,z-1.6),(0,z-1.6)],60),'grime',cc)
        for i in range(26): b.add(rbox(2.2,1,2.2,.3),'plain','#fff1cf',(*P(-90-62+i*4.96,RB+1.2),z-4.2)[0:2]+(z-4.2,),(0,0,math.radians(-62+i*4.96)))
    b.obj('shell',c,W.bag)
    b=B(); b.add(torus(9,1.5,24,10),'metal','#c4ccd4',(0,0,HK[2]-9),(pi/2,0,0))
    for a in(35,145,215,325): chain(b,P(a,RB+1,ZT+3),(0,0,HK[2]-17),2.6,.7); b.add(torus(3.4,1,16,8),'metal','#d9b04a',P(a,RB+1,ZT+1),(pi/2,0,math.radians(a+90)))
    b.obj('chains',c,W.bag)
# ================================================================ MID
def build_mid():
    c=coll('mid'); bag=W.bag; b=B(); z=ZM
    g=lathe([(RB+.5,0),(RB+.5,ZP-7)],60,A0,A1); b.add((g[0],g[1][:,::-1],-g[2]),'plain','#8fd3f4')
    for a,h,s in((60,50,1.2),(85,58,1.5),(110,48,1.1),(130,60,1.3),(38,60,1.2),(150,46,1)):
        for q in range(4): b.add(sph(3*s*(1-.15*abs(q-1.5)),12,.7),'plain','#ffffff',P(a+(q-1.5)*4*s,RB-1.5,h+(q%2)))
    b.add(lathe([(0,-2),(RB,-2),(RB,0),(0,0)],60),'grass','#63b84e',(0,0,z)); 
    b.add(lathe([(26.5,-.5),(38,-.5),(38,9),(26.5,9)],40,math.radians(5),math.radians(175)),'grass','#56a845',(0,0,z))  # terrace
    b.add(lathe([(26.2,0),(26.9,0),(26.9,9.3),(26.2,9.3)],40,math.radians(5),math.radians(175)),'plain','#d8c9a8',(0,0,z)); g=lathe([(26.3,0),(26.3,9.3)],40,math.radians(5),math.radians(175))
    b.add(lathe([(14.5,0),(24.5,0),(24.5,.12),(14.5,.12)],50,math.radians(-180),math.radians(180)),'plain','#4a4e57',(0,-8,z))
    for i in range(26): b.b(*P(i*360/26,19.5)[0:1],P(i*360/26,19.5)[1]-8,z+.12,.45,2.2,.05,'#ffffff',r=(0,0,math.radians(i*360/26)),bev=0)
    b.add(lathe([(24.5,0),(26.2,0),(26.2,.35),(24.5,.35)],50,0,2*pi),'plain','#d6d2c6',(0,-8,z))
    cols=['#ffd36b','#ff9d8a','#9ad0ff','#b7e3a1','#e3b6ff','#fff0cf','#ffb86b']; rf=['#b5482f','#5a6a8a','#7a4a2a','#3f7a6a','#8a3f5a']
    for i,a in enumerate((28,52,76,104,128,152)):  # upper street on terrace
        x,y,_=P(a,33.5); house(b,x,y,z+9,math.radians(a-90),8.6,7,6.2+(i%2)*2.6,cols[i],rf[i%5])
    for i,(x,y,yw) in enumerate(((-30,2,.9),(30,2,-.9),(-33,-13,1.35),(33,-13,-1.35))): house(b,x,y,z,yw,9.5,7.5,6.5+(i%2)*2.4,cols[(i+3)%7],rf[(i+2)%5])
    for a in(40,64,90,116,140): x,y,_=P(a,29); tree(b,x,y,z+9,.8)
    for x,y in((-9,-8),(12,-10),(23,-31),(-24,-30)): tree(b,x,y,z,1.05,rng.choice(['#4fae4a','#6cc04a','#3f9a55']))
    for i in range(22): a=8+i*7.5; x,y,_=P(a,27); b.b(x,y,z+9,.5,.2,2.3,'#ffffff',r=(0,0,math.radians(a-90)),bev=.05); 
    for a in(90,): [b.b(0,13.2+i*1.35,z+i*1.0,5,1.6,1.05*1,'#cfc6b2') for i in range(9)]
    for x,y in((-13,6.5),(13,6.5),(-27,-22),(27,-22)): lamp(b,c,x,y,z,0,h=6.5)
    # park: picnic table, swing, fountain
    for x in(-5.5,-10.5): beam(b,(x,-3,z),(x,-3,z+6),.2,'#e85a4a'); 
    beam(b,(-5.5,-3,z+6),(-10.5,-3,z+6),.2,'#e85a4a')
    b.add(cyl(3,.9,20,.2),'marble','#e8e2d4',(6,-3,z+.45)); b.add(cyl(2.6,.2,20),'water','#2aa7d8',(6,-3,z+.9)); b.add(cyl(.5,3,10),'marble','#e8e2d4',(6,-3,z+1.8)); b.add(cyl(1.4,.35,16,.1),'marble','#e8e2d4',(6,-3,z+3))
    b.obj('mid',c,bag)
    # cars
    W.cars=[]
    for i,cc in enumerate(('#e8453c','#3c7ae8','#ffc53c')):
        k=B(); k.b(0,0,.6,3.4,7,1.6,cc,'gloss',bev=.4); k.b(0,.3,2.1,3,3.8,1.4,'#bfe6ff','gloss',bev=.4); k.b(0,.3,3.4,2.8,3.2,.25,cc,'gloss'); [k.add(cyl(.8,.5,14,.1),'plain','#1b1b1e',(sx*1.6,sy*2.2,.8),(0,pi/2,0)) for sx in(-1,1) for sy in(-1,1)]; [k.b(sx,-3.5,1.1,.7,.15,.45,'#fff3c0','emit3',bev=0) for sx in(-1,1)]
        W.cars.append(k.obj('car',c,bag))
    # mower
    k=B(); k.b(0,0,.3,1.8,2.2,.9,'#e8453c','gloss'); beam(k,(0,1,1),(0,2.8,2.9),.1,'#333333'); W.mower=k.obj('mower',c,bag)
    # dining table (separate, for the glue gag), front lawn
    k=B(); k.add(cyl(3.6,.35,24,.1),'wood','#b9814c',(0,0,2.7)); k.add(cyl(.4,2.6,10),'wood','#8a5a33',(0,0,1.35)); 
    for a in range(5): x,y,_=P(a*72+18,2.4); k.add(cyl(.85,.14,18,.05),'gloss','#ffffff',(x,y,2.95)); k.add(torus(.88,.13,18,6),'gloss','#d9f7b0',(x,y,2.92)); k.add(sph(.4,8,.7),'plain',['#ff6b4a','#ffcf4a','#7ac74f','#c97a3c','#ff9aa8'][a],(x,y,3.15))
    k.add(cyl(.45,1.4,12,.1),'plain','#ffffff',(0,0,3.6)); k.add(cyl(.3,.5,10,0,.08),'plain','#ff5a1a',(0,0,4.5)); W.table=k.obj('table',c,bag,(0,-22,z)); sign('GLUE',.9,.5,None,'#1c4fd8',c,W.table,(0,-.47,3.6))
    # people
    for i in range(9): a=i*40; person('mid',c,'walk',(0,-8,z+.35),0,('ring',25.4,a,(1 if i%2 else -1)*7))
    W.mow=person('mid',c,'hold',(-2,-13,z),0,None,scale=1,hair='flat',shirt='#6bbf6b')
    for i,a in enumerate((40,64,90,116,140)): x,y,_=P(a+8,28.6); person('mid',c,['wave','idle','talk','sweep','idle'][i],(x,y,z+9),math.radians(a-90)*.6)
    W.swing=person('mid',c,'sit',(-8,-3,z+1.2),0,scale=.72)
    for x,y,k_ in((4,-7.5,'talk'),(8.6,-6.5,'idle'),(-14,-12,'dance'),(14,-14,'idle'),(17,-13,'talk')): person('mid',c,k_,(x,y,z),rng.uniform(-.6,.6))
    W.fam=[person('mid',c,'talk',(0,0,0),0,scale=s,shirt=sh,hair=h) for s,sh,h in((1,'#4aa6c9','flat'),(1,'#e85a7a','long'),(.72,'#ffcf4a','pony'),(.66,'#6bbf6b','spiky'))]
    W.fam[0]['ch'].kind=1
    light(c,(0,-14,ZP-14),16000,'#fff1d6',7,bag); light(c,(0,14,ZP-16),7000,'#fff4e0',5,bag)
# ================================================================ POOR
def dentgrid(c):
    a0,a1=A0,A1; na,nz=110,42; z0,z1=ZP-2,ZR-7; A=np.linspace(a0,a1,na); Z=np.linspace(z0,z1,nz); AA,ZZ=np.meshgrid(A,Z); V=np.stack([(RB+.4)*np.cos(AA),(RB+.4)*np.sin(AA),ZZ],-1).reshape(-1,3)
    i=np.arange(na*nz).reshape(nz,na); F=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
    me=bpy.data.meshes.new('pw'); me.from_pydata(V.tolist(),[],F.tolist()); me.shade_smooth(); me.materials.append(mat('leather')); at=me.attributes.new('Col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.tile(np.array([*hexc('#64302f'),1]),(len(V),1)).ravel().astype('f'))
    o=bpy.data.objects.new('poorwall',me); c.objects.link(o); o.parent=W.bag; o.shape_key_add(name='B')
    W.dents=[]
    for ang,zc,dp in((122,ZP+46,21),(96,ZP+37,20),(74,ZP+50,20)):
        t=math.radians(ang); s=(AA.ravel()-t)*RB; h=ZZ.ravel()-zc; q=(np.abs(s)/11)**2.6+(np.abs(h)/10)**2.6; d=dp*np.exp(-q*.75)+4*np.exp(-(s*s+h*h)/900)
        k=o.shape_key_add(name='d'); n=V.copy(); n[:,0]-=np.cos(AA.ravel())*d; n[:,1]-=np.sin(AA.ravel())*d; k.data.foreach_set('co',n.ravel().astype('f')); k.value=0; W.dents.append(k)
def build_poor():
    c=coll('poor'); bag=W.bag; dentgrid(c); b=B(); z=ZP; rs=random.Random(11)
    b.add(lathe([(0,-1.6),(RB,-1.6),(RB,0),(0,0)],60),'grime','#5a4636',(0,0,z))
    for i in range(60):  # random deck boards on ground
        a=rs.uniform(0,360);r=rs.uniform(2,42); b.add(box(rs.uniform(3,8),rs.uniform(.8,1.4),.25),'wood',rs.choice(['#6a4d33','#7a5a3c','#54402e']),P(a,r,z+.1+rs.random()*.1),(0,rs.uniform(-.03,.03),rs.uniform(0,3)))
    # wall seams, patches, rips
    for a in range(0,181,22): x,y,_=P(a,RB-.2); [b.add(rbox(1.5,.5,.5,.15),'plain','#b89a72',(x,y,z+j*3+1),(0,.5,math.radians(a-90))) for j in range(24)]
    tiers=[(0,33,[14,33,52,71,90,109,128,147,166]),(17,37,[10,28,46,134,152,170]),(33,38.5,[8,26,42,152,170]),(50,39,[16,34,146,164])]
    for ti,(h,r,As) in enumerate(tiers):
        if ti:
            for a in As: x,y,_=P(a,r-1.5); b.add(box(13,12,.6),'wood','#5f4630',(x,y,z+h-.3),(rs.uniform(-.03,.03),rs.uniform(-.04,.04),math.radians(a-90))); x2,y2,_=P(a,r-6.5); [beam(b,(x2+q*cos(math.radians(a-90)),y2+q*sin(math.radians(a-90)),z),(x2+q*cos(math.radians(a-90)),y2+q*sin(math.radians(a-90)),z+h),.35,'#4a3626','wood') for q in(-5,5)]
            for a in As: # rail
                x2,y2,_=P(a,r-7); t=math.radians(a-90); p0=(x2-6*cos(t),y2-6*sin(t),z+h+2.2); p1=(x2+6*cos(t),y2+6*sin(t),z+h+2+rs.uniform(-.5,.5)); beam(b,p0,p1,.14,'#8a6a48','wood')
        for a in As:
            if a==71 or a==109 and ti==0: pass
            x,y,_=P(a+rs.uniform(-2,2),r); shack(b,x,y,z+h,math.radians(a-90)+rs.uniform(-.12,.12),rs.uniform(7.5,10.5),rs.uniform(6,7.5),rs.uniform(6.5,9),rs)
            if rs.random()<.6: shack(b,x*.99,y*.99,z+h+8.5,math.radians(a-90)+rs.uniform(-.25,.25),rs.uniform(5,7),5,rs.uniform(5,6),rs)
    # rope bridges between left and right upper tiers
    for (a1,h1),(a2,h2) in(((128,17),(52,17)),((146,33),(48,33))):
        p,q=Vector(P(a1,31,z+h1)),Vector(P(a2,31,z+h2)); n=26
        for i in range(n+1): f=i/n; v=p.lerp(q,f); v.z-=4.5*4*f*(1-f)*.6; b.add(box((q-p).length/n*.8,3,.25),'wood',rs.choice(['#7a5a3c','#5f4630']),tuple(v),(0,(.5-f)*-.35,rs.uniform(-.08,.08))) if rs.random()>.12 else 0
        for s in(-1.5,1.5):
            pr=None
            for i in range(n+1):
                f=i/n; v=p.lerp(q,f); v.z-=4.5*4*f*(1-f)*.6; v.y+=s; v.z+=2.2
                if pr: beam(b,pr,v,.09,'#c9ab78')
                pr=v
    for x0,x1,y,zz in((-30,-6,20,z+13),(4,32,14,z+15),(-26,2,5,z+27),(-2,28,24,z+30)):   # laundry lines
        n=8; pr=None
        for i in range(n+1):
            f=i/n; v=Vector((lerp(x0,x1,f),y,zz-3*4*f*(1-f)*.7))
            if pr: beam(b,pr,v,.06,'#ddccaa')
            if 0<i<n: b.add(box(rs.uniform(1.4,2.2),.08,rs.uniform(1.6,2.8)),'plain',rs.choice(['#9a4a3c','#4a6a7a','#b0a080','#5a7a5a','#8a6a9a']),(v.x,v.y,v.z-1.2),(rs.uniform(-.15,.15),rs.uniform(-.1,.1),0))
            pr=v
    for i in range(24): a=rs.uniform(-160,-20) if i%3==0 else rs.uniform(10,170); r=rs.uniform(20,27) if a>0 else rs.uniform(26,40); crate(b,*P(a,r,z),rs.uniform(1.6,2.8),rs.uniform(0,2),rs.choice(['#9a7044','#7a5a3c','#8a7a5a']))
    for a,r,f in((160,20,1),(25,19,1),(-150,30,1),(-32,32,0),(110,24,0),(60,24,0)): barrel(b,*P(a,r,z),rs.choice(['#5a6a70','#7a4a34','#4a5a4a']),f); 
    for a,r in((150,24),(148,23),(40,23),(-140,34),(-45,36),(80,25)): tire(b,*P(a,r,z+.5)); tire(b,*P(a+1,r,z+1.5)) if rs.random()<.6 else 0
    for i in range(38): a=rs.uniform(-180,180); r=rs.uniform(6,42); b.add(rbox(rs.uniform(.5,1.6),rs.uniform(.4,1.2),rs.uniform(.3,.8),.1),'grime',rs.choice(['#8a7a68','#6a6258','#a08a6a','#c9b89a']),P(a,r,z+.3),(rs.random(),rs.random(),rs.random()*3))
    for i in range(16): a=rs.uniform(0,180); b.add(sph(rs.uniform(.8,1.8),8,.7),'grime','#cfc4ae',P(a,rs.uniform(24,42),z+.4))   # stuffing
    for a,zz in((118,z+63),(60,z+60),(150,z+50),(30,z+52)):  # burst pipes
        p=P(a,RB-3,zz); beam(b,p,(p[0]*.75,p[1]*.75,zz-1),1,'#6a5a50','rust',10)
    b.obj('poor',c,bag)
    sign('DAYS WITHOUT\nA PUNCH:  0',8.4,4.6,'#e9d9b4','#8a1a12',c,bag,(-11.8,20.2,z+9.5),(0,.06,.12),border='#5a3a22')
    sign('NO HITTING\nPLEASE',5.2,3,'#d8c8a0','#2a1a10',c,bag,(14.5,21,z+8.6),(0,-.12,-.15),font=FONT2)
    sign('HOME\nSWEET\nHOLE',4,4,'#c9b083','#3a2418',c,bag,(26.5,17,z+10),(0,.1,-.6))
    for a in(160,25,-150): light(c,P(a,abs({160:20,25:19,-150:30}[a]),z+5),2600,'#ff8a3a',.8,bag,name='fire')
    # hanging bulbs
    W.bulbs=[]
    for x,y,l in((-20,12,34),(0,10,24),(18,14,32),(-8,-8,26),(12,-10,34),(-32,16,20),(32,14,22),(0,28,40),(-22,-14,38),(24,-16,40)):
        e=empty('bulb',c,bag,(x,y,ZR-8)); k=B(); k.add(cyl(.09,l,6),'plain','#111111',(0,0,-l/2)); k.add(cyl(.35,.8,8),'metal','#444444',(0,0,-l)); k.add(sph(.62,10),'emit10','#ffc47a',(0,0,-l-.8)); o=k.obj('bulb',c,e); L=light(c,(0,0,-l-1.8),5200,'#ffc890',.7,e); W.bulbs.append((e,L,rs.random()*9,o))
    light(c,(0,-36,z+46),15000,'#7890d8',10,bag); light(c,(0,20,z+66),7000,'#6070c0',8,bag)
    # people
    for i in range(10): r=rs.uniform(8,24); person('poor',c,'walk' if i%3 else 'carry',(0,0,z+.2),0,('ring',r,rs.uniform(0,360),rs.choice([-1,1])*rs.uniform(9,18)))
    for a,r,h,k in((150,28,17.2,'hammer'),(135,29,17.2,'idle'),(30,29,17.2,'sweep'),(47,29.5,17.2,'talk'),(12,30,17.2,'hammer'),(152,30.5,33.2,'idle'),(168,31,33.2,'hammer'),(27,31,33.2,'idle'),(42,31,33.2,'wave'),(165,17,0,'idle'),(158,16.4,0,'talk'),(20,16,0,'idle'),(31,16,0,'talk'),(100,25,0,'hammer'),(82,25,0,'hammer'),(122,24.5,0,'sweep'),(58,20,0,'hammer'),(-120,20,0,'idle'),(-60,22,0,'talk'),(-75,20,0,'idle')):
        x,y,_=P(a,r); person('poor',c,k,(x,y,z+h+.1),math.radians(a-90)*.7+rs.uniform(-.5,.5),hat='hard' if k=='hammer' and rs.random()<.5 else None,hatc='#d9a520')
    for f in(.3,.55,.78): person('poor',c,'walk',(0,0,0),0,('bridge',f))
    # debris pool
    W.debris=[]
    prot=[]
    for q in range(6):
        k=B(); [k.add(box(1.4,.25,.4),'wood','#8a6a48'),k.add(rbox(.6,.5,.4,.1),'grime','#9a8a78'),k.add(sph(.45,8),'grime','#d9cfba'),k.add(box(.9,.1,.9),'rust','#8a4f34'),k.add(cyl(.3,.5,8),'metal','#99a0a8'),k.add(rbox(.35,.35,.35,.06),'grime','#5a4a3c')][q]; prot.append(k.obj('deb',c,bag)); prot[-1].hide_render=True
    for i in range(110):
        o=bpy.data.objects.new('deb',prot[i%6].data); c.objects.link(o); o.parent=bag; o.hide_render=True; W.debris.append((o,rs.uniform(-34,34),rs.uniform(-18,30),rs.uniform(6,20),rs.random()*6,rs.randrange(3),rs.random()<.5))
    W.motes=[]
    k=B(); k.add(sph(.09,6),'emit1','#ffcf8a'); m=k.obj('mote',c,bag)
    for i in range(70): o=bpy.data.objects.new('mote',m.data); c.objects.link(o); o.parent=bag; W.motes.append((o,rs.uniform(-34,34),rs.uniform(-36,24),rs.random()*40,rs.uniform(.6,1.6)))
# ---- Sam's house (falls apart in 3 hits) at front centre of poor level
def build_samhouse():
    c=coll('sam'); W.sh=empty('sh',c,W.bag,(2,2,ZP+.2)); cs=['#8a6a48','#7a5a3c','#9a7a54','#6a5a4c']; rs=random.Random(5); W.shp=[]
    def piece(fn,loc,rot,grp,fall):  # fall: (dx,dy,dz final, rot)
        k=B(); fn(k); o=k.obj('shp',c,W.sh,loc); o.rotation_euler=rot; W.shp.append(dict(o=o,loc=Vector(loc),rot=rot,g=grp,fall=fall)); return o
    planks=lambda w,h,n:(lambda k:[k.add(box(w/n*.94,.3,h*rs.uniform(.94,1.04)),'wood',rs.choice(cs),(-w/2+w*(i+.5)/n,0,h/2)) for i in range(n)])
    piece(planks(3.6,7,4),(-3.6,0,0),(0,0,0),1,((-3,-2.4,.2),(1.45,0,.3))); piece(planks(3.6,7,4),(3.6,0,0),(0,0,0),1,((2.5,-3,.2),(1.5,0,-.35))); piece(planks(3.4,2.4,3),(0,0,4.7),(0,0,0),1,((0,-5,-4.4),(1.5,0,.8)))
    piece(planks(8,7,8),(-5.3,4,0),(0,0,pi/2),2,((-4,0,.2),(0,1.5,pi/2))); piece(planks(8,7,8),(5.3,4,0),(0,0,pi/2),2,((4,.5,.2),(0,-1.5,pi/2)))
    def roof(k):
        for i in range(10): k.add(cyl(.62,9.6,8),'rust',rs.choice(['#8a4f34','#7c6a5c','#6a7076']),(-5.4+i*1.2,0,0),(pi/2,0,0),(1,.4,1))
    piece(roof,(0,3.6,7.4),(.1,0,0),0,((1,-1.5,-6.4),(.05,.12,.5)))
    def door(k): k.add(box(2.2,.3,4.4),'wood','#3f7a86',(1.1,0,2.2)); k.add(sph(.18,8),'metal','#ffd75a',(1.8,-.3,2.2)); k.add(box(2.7,.35,.35),'wood','#5a3a22',(1.1,0,4.6)); [k.add(box(.3,.4,4.7),'wood','#5a3a22',(q,0,2.35)) for q in(-.15,2.35)]
    W.door=piece(door,(-1.1,-.1,0),(0,0,0),9,None); sign("SAM'S\nHOUSE",2.6,1.3,'#e9d9b4','#7a2a14',c,W.shp[2]['o'],(0,-.2,1.2),(0,.06,0))
    def chim(k): k.add(cyl(.5,3,8),'rust','#777777',(0,0,1.5)); k.add(cyl(.8,.3,8),'rust','#555555',(0,0,3))
    piece(chim,(3,4,7.4),(0,.15,0),0,((3,-6,-7),(1.5,.4,0)))
    L=light(c,(0,3,4),500,'#ffb35e',.6,W.sh); W.shl=L
def build_ropes():
    c=coll('ropes'); b=B()
    for x in(-15,-7.5,0,7.5,15):
        beam(b,(x,-12.6 if x else -15.6,ZP),(x,-12.6 if x else -15.6,ZR-7),.22,'#d9bb84'); [b.add(sph(.42,8),'plain','#c9a86a',(x,-12.6 if x else -15.6,ZP+4+i*6)) for i in range(12)]
    b.obj('ropes',c,W.bag)
# ---- small poor gag props
def build_gags():
    c=coll('gags'); bag=W.bag; z=ZP
    # hanging bed
    W.bed=empty('bed',c,bag,(0,-6,z+26)); k=B(); k.b(0,0,-14,4.4,7.4,.7,'#7a5a3c','wood'); k.b(0,0,-13.4,4,7,.8,'#d8cdb8'); k.b(0,-1.2,-12.8,4.1,4.6,.5,'#4a7a9a'); k.b(.6,-2,-12.35,1.2,1.2,.1,'#c9704a'); k.b(-.9,-.4,-12.35,1,1,.1,'#d9b04a'); k.b(0,2.7,-12.7,3,1.3,.7,'#f3ead8'); 
    for x in(-2,2):
        for y in(-3.4,3.4): beam(k,(x,y,-13.6),(x*.5,y*.5,0),.13,'#d9bb84'); 
    k.obj('bed',c,W.bed)
    # washing machine
    W.wm=empty('wm',c,bag,(0,-6,z+.2)); k=B(); k.b(0,1.8,0,7.4,5.6,8.4,'#dfe3e6',bev=.4); k.b(0,-1.05,6.9,6.8,.3,1.2,'#b9c2c9'); [k.add(cyl(.38,.4,12,.05),'metal','#8a939c',(x,-1.3,7.5),(pi/2,0,0)) for x in(-2.6,-1.6)]; k.b(1.4,-1.25,7.1,2.6,.2,.8,'#16302a'); k.b(1.4,-1.36,7.3,1.6,.06,.35,'#5affa0','emit3',bev=0)
    k.add(torus(2.5,.42,32,10),'metal','#c8ced4',(0,-1.1,3.6),(pi/2,0,0)); k.add(cyl(2.5,.2,28),'plain','#11151a',(0,-.92,3.6),(pi/2,0,0)); k.b(-4.4,1,0,.6,.6,4,'#6a5a4c','rust'); [k.add(rbox(1.7,.12,1.2,.05),'rust','#a8643c',(q,-1.1,.9),(0,.2*q,0)) for q in(-2.6,2.7)]
    k.obj('wm',c,W.wm); sign('OCCUPIED',2.6,.7,'#ffd23c','#1a1a1a',c,W.wm,(-2.2,-1.4,6.1),(0,-.1,0))
    W.wmc=empty('wmc',c,W.wm,(0,-1.5,3.6)); W.nb=Char(c,W.wmc,skin='#c98a5a',shirt='#7a4ac9',hair='curly',hc='#1c1512',face='dizzy'); W.nb.at(0,-.1,-2.9*.9,sc=.8)
    W.clo=[]
    for i,cc in enumerate(('#e85a5a','#5ac9e8','#ffd23c','#7adf7a','#ffffff')): k=B(); k.add(rbox(.9,.2,.7,.09),'plain',cc); W.clo.append(k.obj('clo',c,W.wmc))
    # soup
    W.pot=empty('pot',c,bag,(0,-4,z)); k=B(); k.add(cyl(1.7,2,20,.15),'metal','#8d959c',(0,0,1)); k.add(cyl(1.5,.1,20),'gloss','#f08a24',(0,0,1.95)); [k.add(torus(.4,.12,12,6),'metal','#555555',(q*1.9,0,1.5),(0,0,0)) for q in(-1,1)]; k.obj('pot',c,W.pot)
    k=B(); [k.add(box(.5,2.2,.5),'wood','#6a4a2c',(.5*cos(a),.5*sin(a),.25),(0,0,a)) for a in(0,1,2)]; k.add(cyl(.5,1.2,6,0,.05),'emit6','#ff8a1a',(0,0,.9)); [k.add(box(.3,.3,2.6),'rust','#555555',(q,0,1.3)) for q in(-1.8,1.8)]; k.add(box(4.2,1,.2),'rust','#555555',(0,0,2.6)); W.stove=k.obj('stove',c,bag,(0,-4,z))
    W.stl=light(c,(0,-6.5,z+3),260,'#ff9a4a',.5,bag)
    W.soup=[]
    k=B(); k.add(sph(.55,10),'gloss','#f58a1f'); s=k.obj('soup',c,bag); k=B(); k.add(rbox(.5,.5,.5,.12),'plain','#e8502a'); s2=k.obj('soup',c,bag); k=B(); k.add(cyl(.28,.5,8),'plain','#5fae3a'); s3=k.obj('soup',c,bag); W.sproto=(s,s2,s3)
    rs=random.Random(4)
    for i in range(34): o=bpy.data.objects.new('soup',(s,s,s2,s3)[i%4].data); c.objects.link(o); o.parent=bag; W.soup.append((o,rs.uniform(-1,1),rs.uniform(-.7,.7),rs.uniform(.6,1.1),rs.uniform(.5,1.1)))
    W.bowls=[]
    for i in range(6): k=B(); k.add(hemi(1,16,.7),'gloss',['#4a8ac9','#c94a5a','#e8c34a','#5aae6a','#9a6ac9','#e88a4a'][i],(0,0,.7),(pi,0,0)); k.add(torus(.98,.09,16,6),'gloss','#ffffff',(0,0,.7)); W.bowls.append(k.obj('bowl',c,bag))
    # speech crate for Sam
    k=B(); crate(k,0,0,0,3.4,.2); crate(k,2.8,.6,0,2.4,-.3); W.crate=k.obj('crate',c,bag,(0,-2,z))
# ================================================================ RICH
def build_rich():
    c=coll('rich'); bag=W.bag; b=B(); z=ZR; H=ZT-ZR
    g=lathe([(RB+.5,-2),(RB+.5,30)],60,A0,A1); b.add((g[0],g[1][:,::-1],-g[2]),'plain','#fff2cf',(0,0,z))
    for i in range(23): a=math.degrees(A0)+i*(math.degrees(A1-A0))/22; b.add(cyl(.7,30,10),'metal','#e2b13c',P(a,RB-.2,z+15)); 
    for q in(0,28): b.add(lathe([(RB-1,0),(RB-1,1.6),(RB+.4,1.6)],60,A0,A1),'metal','#e2b13c',(0,0,z+q)); g=lathe([(RB-1,0),(RB-1,1.6)],60,A0,A1); b.add((g[0],g[1][:,::-1],-g[2]),'metal','#e2b13c',(0,0,z+q))
    b.add(lathe([(0,-1.6),(RB,-1.6),(RB,0),(0,0)],60),'marble','#f7f1e4',(0,0,z))
    for r in(24,34): b.add(lathe([(r,0),(r+.5,0),(r+.5,.05),(r,.05)],60),'metal','#e2b13c',(0,0,z))
    # pool (raised rim)
    def pool(x,y,rx,ry,col='#12a9dc'):
        b.add(lathe([(1,0),(1.12,0),(1.12,.9),(1.0,.9),(1,.0)],44),'marble','#ffffff',(x,y,z),(0,0,0),(rx,ry,1)); b.add(lathe([(1.0,.9),(1.12,.9)],44) if 0 else cyl(1.0,.7,44),'water',col,(x,y,z+.35),(0,0,0),(rx,ry,1)); b.add(lathe([(1.12,.88),(1.0,.88)],44),'marble','#ffffff',(x,y,z+.04),sc=(rx,ry,1))
    pool(0,-8,17,11.5); pool(-31,-8,5,5,'#1fc3c9'); W.poolz=z+.75
    # diving board, slide
    b.b(14.5,3.5,0+z,1.6,1.6,6,'#ffffff'); b.b(12.3,2.4,z+6,2.2,7,.35,'#ff5a8a',r=(0,0,-.95)); [b.b(15.4,4.2,z+i,1.8,.3,.2,'#e2b13c','metal') for i in range(1,6)]
    for i in range(14):
        a=i*.24; x,y=-14-2.2*sin(a*1.2),4-i*.62; b.add(rbox(2.6,1.0,.3,.1),'gloss','#ff8a2a',(x,y,z+8.4-i*.56),(.6,0,.15)); [b.add(rbox(.3,1.05,.9,.1),'gloss','#ffb04a',(x+q*1.3,y,z+8.7-i*.56),(.6,0,.15)) for q in(-1,1)]
    b.b(-14,6,z,3,2.4,8.2,'#ffffff')
    villa(b,0,32,z,0,17,9,8.5); villa(b,-26,23,z,.72,13,8,7.5); villa(b,26,23,z,-.72,13,8,7.5)
    # sauna
    mx=M((33,-3,z),(0,0,-1.0)); W.saunamx=mx
    b.add(cyl(5,9,20),'wood','#c98a4e',(0,0,4.6),(pi/2,0,0),mx=mx); [b.add(torus(5.05,.2,24,6),'metal','#8a5a2a',(0,q,4.6),(pi/2,0,0),mx=mx) for q in(-4,0,4)]; b.add(cyl(4.4,.2,20),'emit1','#ff9a3c',(0,-4.5,4.6),(pi/2,0,0),mx=mx); b.b(0,-4.7,.6,2.4,.3,5,'#8a5229','wood',mx=mx); b.b(0,-4.9,2.6,1.5,.2,2,'#ffd08a','emit3',mx=mx); [b.b(q,q2,0,1,1.2,1,'#6a4526','wood',mx=mx) for q in(-3.4,3.4) for q2 in(-3,3)]
    for x,y,yw,cc in((-20,-24,.5,'#ff5a8a'),(-13,-27,.2,'#ffd23c'),(-5,-28.5,0,'#3cd0c0'),(5,-28.5,0,'#ff8a3c'),(13,-27,-.2,'#7a5aff')): lounger(b,x,y,z,yw+pi,cc)
    for x,y,a,q in((-16.5,-24,'#ff5a8a','#ffffff'),(-9.6,-30,'#ffd23c','#ffffff'),(16.8,-24,'#3c9aff','#ffffff'),(-22,6,'#ff8a3c','#ffffff'),(21,8,'#3cd0c0','#ffffff')): umbrella(b,x,y,z,a,q)
    for x,y in((-20,14),(20,14),(-9,24),(9,24),(-37,4),(39,8),(25,-25),(-28,-24)): palm(b,x,y,z,rng.uniform(9,12.5))
    # fountain + champagne table
    b.add(cyl(3.6,1,24,.2),'marble','#ffffff',(0,13,z+.5)); b.add(cyl(3.1,.2,24),'water','#2ab7e8',(0,13,z+1)); b.add(cyl(.5,4,12),'metal','#e2b13c',(0,13,z+2.5)); b.add(cyl(1.7,.4,20,.1),'metal','#e2b13c',(0,13,z+4)); b.add(sph(.6,12),'metal','#ffd75a',(0,13,z+5))
    b.b(25,-22,z,5,2.4,2.8,'#ffffff'); 
    for l in range(4):
        for i in range(4-l): b.add(cyl(.12,.7,8,0,.32),'gloss','#ffe08a',(25-(3-l)*.45+i*.9,-22,z+3.2+l*.75))
    # balustrade front with golden gate (centre)
    for a in range(-150,-29,4):
        if abs(a+90)<9: continue
        b.add(cyl(.3,2.4,8,0,.22),'marble','#ffffff',P(a,43.5,z+1.2)); b.add(rbox(3.4,.7,.4,.1),'metal','#e2b13c',P(a,43.5,z+2.6),(0,0,math.radians(a+90)))
    b.obj('rich',c,bag)
    W.divert=[]
    # golden gate (own collection, on its own spot near stairs)
    for i,(k,x,y,yw) in enumerate((('sit',-13,-27.6,.2),('sit',5,-29.2,0),('sit',13,-27.6,-.2))):
        person('rich',c,'lie_s',(x,y,z+1.55),yw,face='cool',scale=1,hair=('long','flat','bun')[i],extra='bikini' if i!=1 else None,shirt=('#ff5a8a','#3c9aff','#ffd23c')[i])
    W.vip=W.act[-2]
    W.floats=[]
    for i,(x,y) in enumerate(((-8,-12),(3,-13),(9,-6),(-4,-4),(-11,-5))): f=floatie(c,bag,['#ff5fa2','#ffcf3a','#3ad0ff','#ff7a3a','#8aff6a'][i]); a=person('rich',c,'float',(x,y,W.poolz),rng.uniform(-1,1),scale=.95,face=['happy','cool','smile','laugh','cool'][i]); a['fl']=f; W.floats.append(a)
    for i,(x,y) in enumerate(((-31,-8),(-29.4,-6.5),(-32.5,-6.6))): person('rich',c,'soak',(x,y,W.poolz-3.1),rng.uniform(-.6,.6),scale=1,extra='bikini',face='happy')
    for x,y,k,hat in((-18,2,'dance',None),(18,-2,'dance','phones'),(-6,18,'talk','top'),(6,17,'laugh','crown'),(21.5,-20,'talk',None),(28.5,-19.5,'laugh','top'),(-22,-13,'wave',None),(27,-15,'idle',None),(-9,8,'dance',None),(9,7,'dance',None),(27.2,-9.2,'idle','towel'),(24.6,-5.0,'wave','towel'),(25.4,-7.4,'sit2','towel')): person('rich',c,k,(x,y,z+.05),rng.uniform(-.5,.5),hat=hat,hatc={'top':'#1f1f28','crown':'#ffcf3a','towel':'#ffffff','phones':'#ff3a6a',None:'#fff'}[hat],extra='suit' if hat=='top' else None,scale=1)
    for i in range(5): person('rich',c,'walk',(0,0,z+.05),0,('ring',rng.uniform(36,41),20+i*32,(1 if i%2 else -1)*4),extra='suit' if i%2 else None)
    W.diver=person('rich',c,'dive',(11,1.5,z+6.4),-2.2,scale=1,face='laugh',shirt='#ff3a3a',hat='band',hatc='#ffcf3a')
    k=B(); [k.add(sph(.32,8),'water','#8fe3ff',(0,0,0)) for _ in(1,)]; o0=k.obj('drop',c,bag); W.drops=[]; rs=random.Random(9)
    for i in range(60): o=bpy.data.objects.new('drop',o0.data); c.objects.link(o); o.parent=bag; o.hide_render=True; W.drops.append((o,rs.uniform(0,6.28),rs.uniform(1.5,7),rs.uniform(10,22),rs.uniform(.5,1.5)))
    o0.hide_render=True
    k=B(); k.add(sph(1,10),'plain','#ffffff'); s0=k.obj('steam',c,bag); W.steam=[]
    m=mat('steam'); b_=m.node_tree.nodes['Principled BSDF']; lw=m.node_tree.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; mr=m.node_tree.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=0; mr.inputs['From Max'].default_value=.75; mr.inputs['To Min'].default_value=.3; mr.inputs['To Max'].default_value=0; m.node_tree.links.new(lw.outputs['Facing'],mr.inputs[0]); m.node_tree.links.new(mr.outputs[0],b_.inputs['Alpha']); [m.node_tree.links.remove(l) for l in list(b_.inputs['Base Color'].links)]; b_.inputs['Base Color'].default_value=(1,1,1,1); s0.data.materials[0]=m; s0.hide_render=True
    sign('SAUNA',5,1.5,'#7a4522','#ffe0a0',c,bag,tuple((mx@np.array([0,-5.1,10.6,1]))[:3]),(0,0,-1.0))
    for i in range(30): o=bpy.data.objects.new('steam',s0.data); c.objects.link(o); o.parent=bag; W.steam.append((o,rs.uniform(-3,3),rs.random()*4,rs.uniform(1.0,2.2)))
    light(c,(0,-20,z+38),9000,'#fff0cc',7,bag); 
def build_gate():
    c=coll('gate'); W.gate=empty('gate',c,W.bag,(0,-30,ZR+.1)); b=B()
    for q in(-1,1): b.b(q*6.6,0,0,2.4,2.4,11,'#fffaf0','marble'); b.b(q*6.6,0,11,3,3,.7,'#e2b13c','metal'); b.add(sph(1.1,14),'metal','#ffcf4a',(q*6.6,0,12.8)); b.b(q*11.5,0,0,7.5,1.4,7,'#fffaf0','marble'); b.b(q*11.5,0,7,7.7,1.8,.5,'#e2b13c','metal'); b.b(q*18.5,0,0,7,1.4,7,'#fffaf0','marble'); b.b(q*18.5,0,7,7.2,1.8,.5,'#e2b13c','metal')
    b.obj('gatew',c,W.gate); sign('RICH PEOPLE ONLY',10.4,1.9,'#7a1220','#ffd75a',c,W.gate,(0,-1.0,11.4),border='#ffcf4a')
    W.gd=[]
    for q in(-1,1):
        k=B(); 
        for i in range(6): x=-q*(.5+i*.95); k.add(cyl(.17,8.6,8),'metal','#ffc93c',(x,0,4.5)); k.add(cyl(.28,.9,8,0,.02),'metal','#ffdf7a',(x,0,9.2))
        for h in(1,5,8.2): k.add(rbox(5.5,.3,.4,.08),'metal','#ffc93c',(-q*2.85,0,h))
        k.add(torus(1.1,.16,20,8),'metal','#ffdf7a',(-q*2.85,-.1,6.6),(pi/2,0,0)); W.gd.append(k.obj('gd',c,W.gate,(q*5.6,0,0)))
    light(c,(0,-10,9),700,'#ffe2a0',1,W.gate)
    W.guard=Char(c,W.gate,skin='#e3a878',shirt='#1f1f28',pants='#1f1f28',hair='flat',hc='#1c1512',hat='top',hatc='#1f1f28',face='smug',extra='suit'); W.snobs=[]
    for i in range(9): h=[None,'crown','top',None,'towel',None,'phones','crown',None][i]; W.snobs.append(rnd_char(c,W.gate,rng,'rich',1,hat=h,hatc={'top':'#2a1f3a','crown':'#ffcf3a','towel':'#ffffff','phones':'#ff3a6a',None:'#fff'}[h],face='smug'))
# ================================================================ HOOK (does not swing)
def build_hook():
    c=coll('hook'); b=B(); X,Y,Z=HK
    b.b(0,0,Z+44,260,16,5,'#c9962a','rust'); b.b(0,0,Z+58,260,16,5,'#c9962a','rust'); b.b(0,0,Z+44,260,5,18,'#a87a20','rust'); [b.add(sph(1.4,8),'metal','#6a5a3a',(x,-8.2,Z+46.5)) for x in range(-120,121,12)]
    b.add(cyl(5,30,16),'metal','#8f98a3',(0,0,Z+32)); b.add(cyl(8,6,6,.8),'metal','#6d7580',(0,0,Z+41)); b.add(cyl(6.5,3,16,.5),'metal','#6d7580',(0,0,Z+19))
    A=np.linspace(-pi*1.12,pi*.5,34)   # hook arc in XZ plane, centre (0,0,Z+2) radius 14
    ring=np.linspace(0,2*pi,15); V=[];N=[]
    for i,a in enumerate(A):
        tp=min(1,(i+.6)/9); r=4.4*(.12+.88*tp); d=np.array([cos(a),0,sin(a)]); ctr=np.array([0,0,Z+3])+14*d
        for q in ring: n=d*cos(q)+np.array([0,1,0])*sin(q); V.append(ctr+n*r); N.append(n)
    F=[[i*15+j,i*15+j+1,(i+1)*15+j+1,(i+1)*15+j] for i in range(33) for j in range(14)]; g=(np.array(V),np.array(F),np.array(N)); W.hookg=g; b.add(g,'metal','#aab4bf')
    b.obj('hook',c)
    # crack: jagged dark wedge + glow, on right side of arc (a~-20deg)
    W.crack=[]
    pts=[(9.2,-2.6),(11.4,-1.0),(12.2,-3.4),(14.2,-1.2),(15.2,-3.2),(17,-1.4),(18.6,-2.4)]
    for i in range(len(pts)-1):
        (x0,z0),(x1,z1)=pts[i],pts[i+1]; k=B(); L=math.hypot(x1-x0,z1-z0); f=-4.45*math.sqrt(max(.05,1-((x0+x1)/2-13.6)**2/22)); k.add(box(L+.3,.5,.75),'emit3','#ff5a14'); k.add(box(L+.5,.62,.42),'plain','#050505'); o=k.obj('crk',c,None,(X+(x0+x1)/2,f,Z+(z0+z1)/2)); o.rotation_euler=(0,-math.atan2(z1-z0,x1-x0),0); W.crack.append(o)
    # scaffold
    c2=coll('scaf'); b=B()
    for x in(-20,20): b.b(x*1.45,-4,Z-9,16,11,.6,'#a87f4e','wood'); [beam(b,(x*1.45+q,-4+q2,Z-9),(x*1.45+q*.8,-4+q2,Z+44),.35,'#d9bb84') for q in(-7,7) for q2 in(-5,5)]; b.b(x*1.45,-4,Z+6,16,11,.6,'#8a6a48','wood')
    b.b(0,-12.5,Z-9,60,4.5,.6,'#a87f4e','wood'); b.b(0,-12.5,Z+6,58,3.6,.6,'#8a6a48','wood')
    for x in range(-28,29,8): beam(b,(x,-14.4,Z-8.6),(x,-14.4,Z-6.4),.15,'#7a5a3c')
    beam(b,(-29,-14.4,Z-6.3),(29,-14.4,Z-6.3),.18,'#7a5a3c'); b.obj('scaf',c2)
    # repair bandage: planks, ropes, steel plates around crack
    c3=coll('fix'); b=B()
    for i in range(6): b.add(torus(5.0,.42,18,8),'plain',['#d9bb84','#c9a86a'][i%2],(13.8+.15*i,0,Z-5.2+i*1.15),(0,-.25,0))
    for i,(x,zz,r,cc) in enumerate(((11.2,-2,.2,'#8a6a48'),(16.2,-1.5,-.15,'#9a7a54'),(13.7,-2.2,.0,'#7a5a3c'))): b.add(box(1.9,.5,10),'wood',cc,(x,-5.2,Z+zz),(0,r,0)); [b.add(sph(.28,8),'metal','#cccccc',(x+r*q,-5.6,Z+zz+q)) for q in(-4,4)]
    b.add(rbox(6,.4,3.4,.1),'rust','#6a7a88',(13.8,-5.7,Z-2),(0,.12,0)); [b.add(sph(.32,8),'metal','#e8e8e8',(13.8+q*2.4,-6,Z-2+q2*1.2)) for q in(-1,1) for q2 in(-1,1)]
    b.add(rbox(4.5,.2,1.3,.05),'plain','#ffb0a0',(13.8,-6.0,Z+2.4),(0,-.5,0)); b.add(rbox(4.5,.2,1.3,.05),'plain','#ffb0a0',(13.8,-6.05,Z+2.4),(0,.5,0)); b.obj('fix',c3)
    c4=coll('hookcrew'); W.crew=[]
    rs=random.Random(21)
    spots=[(-34,-6,-8.4),(-28,-3,-8.4),(-23,-7,-8.4),(22,-7,-8.4),(28,-3,-8.4),(34,-6,-8.4),(-18,-12.5,-8.4),(-12,-12.8,-8.4),(-6,-12.5,-8.4),(0,-12.8,-8.4),(6,-12.5,-8.4),(12,-12.8,-8.4),(18,-12.5,-8.4),(-32,-4,6.6),(-24,-4,6.6),(24,-5,6.6),(31,-3,6.6),(-14,-12.5,6.6),(-6,-12.5,6.6),(7,-12.5,6.6),(14,-12.5,6.6),(20,-12.5,6.6)]
    for i,(x,y,dz) in enumerate(spots): ch=rnd_char(c4,None,rs,'poor',rs.choice([1,1,1,.8]),hat='hard' if i%2 else None,hatc=rs.choice(['#d9a520','#e8e8e8','#ff7a1a']),face='det',extra='vest' if i%5==2 else None); W.crew.append((ch,(x,y,Z+dz),['hammer','hammer','hold','hammer'][i%4]))
    W.sparks=[]; k=B(); k.add(box(.16,.16,.8),'emit20','#ffd27a'); s0=k.obj('spk',c4); s0.hide_render=True
    for i in range(50): o=bpy.data.objects.new('spk',s0.data); c4.objects.link(o); W.sparks.append((o,rs.uniform(0,6.28),rs.uniform(4,15),rs.random(),rs.uniform(-.4,1)))
    W.weld=light(c4,(13.8,-8,Z-2),0,'#cfe4ff',.5)
# ================================================================ GYM + GIANT
def build_gym():
    c=coll('gym'); b=B(); g=GF
    b.add(box(1700,1300,4),'wood','#a8713f',(0,150,g-2)); [b.add(box(1700,1.2,.4),'plain','#5a3a1e',(0,-480+i*46,g+.2)) for i in range(27)]
    b.add(box(1700,8,900),'plain','#3e5a78',(0,520,g+450)); b.add(box(1700,9,120),'plain','#26384e',(0,518,g+60)); b.add(box(1700,10,8),'plain','#e8c34a',(0,516,g+124)); b.add(box(8,1300,900),'plain','#35506c',(-760,150,g+450)); b.add(box(8,1300,900),'plain','#35506c',(760,150,g+450))
    for x in(-430,-145,145,430): b.add(box(190,12,270),'plain','#e6e1d2',(x,514,g+520)); b.add(box(172,13,252),'emit3','#cfeaff',(x,513,g+520)); b.add(box(8,16,252),'plain','#e6e1d2',(x,511,g+520)); b.add(box(172,16,8),'plain','#e6e1d2',(x,511,g+520))
    # ring
    b.add(box(330,240,40),'plain','#2b4a9a',(330,330,g+20)); b.add(box(320,230,3),'plain','#e8e4da',(330,330,g+42))
    for x in(175,485):
        for y in(222,438): b.add(cyl(7,130,10),'plain','#e8453c',(x,y,g+100))
    for h in(75,105,135): beam(b,(175,222,g+h+15),(485,222,g+h+15),2.4,['#e8453c','#ffffff','#3c7ae8'][(h-75)//30]); beam(b,(175,438,g+h+15),(485,438,g+h+15),2.4,'#ffffff'); beam(b,(175,222,g+h+15),(175,438,g+h+15),2.4,'#ffffff')
    # dumbbell rack
    for r in range(3):
        b.add(box(360,40,6),'metal','#4a525c',(-430,440,g+35+r*48))
        for i in range(6): x=-590+i*62; cc=['#e8453c','#3c7ae8','#ffc53c','#4fae4a','#9a5ac9','#ff8a3c'][(i+r)%6]; [b.add(cyl(15,16,12,2),'plain',cc,(x+q*17,430,g+54+r*48),(0,pi/2,0)) for q in(-1,1)]; b.add(cyl(5,30,8),'metal','#c0c6cc',(x,430,g+54+r*48),(0,pi/2,0))
    b.add(cyl(26,90,16,4),'plain','#3c9ae8',(150,60,g+45)); b.add(cyl(14,14,12,2),'plain','#ffffff',(150,60,g+96)); b.add(rbox(120,50,30,6),'leather','#26201f',(-330,300,g+45)); [b.add(cyl(4,34,8),'metal','#888888',(-330+q*50,300,g+16)) for q in(-1,1)]
    b.obj('gym',c); sign('NO PAIN\nNO GAIN',150,110,'#e8453c','#ffffff',c,None,(0,508,g+250),border='#ffffff'); sign('GYM RULES:\nHIT THE BAG',120,80,'#ffd23c','#1a1a1a',c,None,(-240,508,g+215))
    sun=light(c,(0,0,900),2.6,'#ffe9c4',kind='SUN',rot=(.55,-.35,0)); sun.data.angle=.03; W.gsun=sun
    light(c,(-260,-420,330),5.5e6,'#fff0d8',60); light(c,(260,-300,260),2.6e6,'#a8c8ff',60)
    c=coll('giant'); G=Char(c,None,skin='#e3a878',shirt='#30343f',pants='#c22a4a',hair='flat',hc='#2a1a12',hat='band',hatc='#3cd06a',face='det',sleeve='none',shoe='#f2f2f2',scale=62,rng=random.Random(2),extra='tank'); W.G=G
    sign('BIG BOB',1.6,.55,None,'#ffd23c',c,G.torso,(0,-.52,1.0)); W.gl=[]
    for i,a in enumerate(G.arms): k=B(); k.add(rbox(1.35,1.5,1.35,.45,3),'gloss','#e02a22',(0,-.05,-1.65)); k.add(rbox(.5,.55,.8,.22,2),'gloss','#e02a22',((.62 if i==0 else -.62),-.45,-1.5)); k.add(cyl(.62,.5,16,.08),'plain','#ffffff',(0,0,-.92)); k.add(cyl(.64,.14,16),'plain','#1f1f28',(0,0,-.92)); W.gl.append(k.obj('glove',c,a))
def build_all():
    build_shell(); build_mid(); build_poor(); build_samhouse(); build_gags(); build_ropes(); build_rich(); build_gate(); build_hook(); build_gym()
    c=coll('hero'); W.sam=Char(c,W.bag,skin='#f2c9a0',shirt='#f2a71b',pants='#3f4a5c',shoe='#7a3a22',hair='spiky',hc='#4a2a18',extra='hood',text='SAM',textc='#3a2208',face='smile',rng=random.Random(1))
    k=B(); k.add(rbox(.42,.05,.17,.02),'plain','#f0b48a',(.42,-.63,.38),(0,-.5,0)); k.add(rbox(.13,.06,.13,.02),'plain','#ffe6cf',(.42,-.64,.38),(0,-.5,0)); W.sam.band=k.obj('ba',c,W.sam.head)
    k=B(); k.b(.2,-.53,.5,.5,.1,.5,'#8a5ac9',bev=.03); k.obj('patch',c,W.sam.torso,(-.86,-.02,-.36)).scale=(1,1,1)
    W.mom=Char(c,W.bag,skin='#f2c9a0',shirt='#b0506a',pants='#4a3f5a',hair='bun',hc='#6e3a1c',extra='apron',face='smile',rng=random.Random(4)); W.fam2=[]
    for sh,h,s,hc in(('#5c7a8a','flat',1.05,'#3a2318'),('#7aa05a','pony',.72,'#c9702a'),('#a86a4a','gran',.95,'#c8c8cc'),('#6a5a9a','spiky',.6,'#4a2a18')): W.fam2.append(Char(c,W.bag,skin='#f2c9a0',shirt=sh,hair=h,hc=hc,scale=s,face='happy',rng=random.Random(8)))
    k=B(); k.add(cyl(.09,2.6,8),'wood','#8a5a33',(0,0,0)); k.add(sph(.3,8,.7),'wood','#8a5a33',(0,0,-1.3)); W.ladle=k.obj('ladle',c,W.mom.arms[1],(0,-.6,-1.5)); W.ladle.rotation_euler=(1.2,0,0)
    k=B(); [k.add(rbox(.62,.1,.42,.12,2),'gloss','#111118',(q*.36,-.68,.68)) for q in(-1,1)]; k.add(rbox(1.42,.08,.1,.03),'gloss','#111118',(0,-.66,.8)); W.shades=k.obj('shades',c,W.sam.head)
    W.samfl=floatie(c,W.bag,'#ffcf3a','#ff5a4a',1.75)
    k=B(); k.add(cyl(.42,1.1,14,0,.5),'gloss','#ff9a2a',(0,0,0)); k.add(cyl(.05,1.6,6),'plain','#ffffff',(.15,0,.6),(0,.2,0)); k.add(cyl(.4,.08,14),'plain','#7ad03a',(.45,0,.55),(0,pi/2,0)); W.drink=k.obj('drink',c,W.sam.arms[1],(0,-.55,-1.5)); W.drink.rotation_euler=(1.2,0,0)
    W.knob=None
