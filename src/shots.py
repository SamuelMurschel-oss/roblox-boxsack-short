from scene import *
import json
TL=json.load(open(R+'/audio/timeline.json')); LN=TL['lines']; HITS=TL['hits']; HS=TL['huss']; DUR=TL['dur']; FPS=24
def st(i): return LN[i][0]
def en(i): return LN[i][1]
def word(line,n):  # start of nth word in line
    ws=[w for w in TL['words'] if LN[line][0]-.03<=w[1]<=LN[line][1]+.001]; return ws[n][1]
SH=[]
def shot(t0):
    def d(f): SH.append((t0-.04,f)); return f
    return d
rad=math.radians
# ---------- dynamics
def since(T,hits=HITS):
    h=[x for x in hits if x<=T]; return (T-h[-1],h[-1]) if h else (99,-99)
def jolt(T,k=6.5): return sum(math.exp(-k*(T-h)) for h in HITS if h<=T<h+1.5)
def shake(T,a=1.):
    j=jolt(T); return Vector((sin(T*61)*j,sin(T*47+1)*j*.4,cos(T*71)*j))*a+Vector((sin(T*1.7),0,cos(T*1.3)))*.06
def swing(T,A=.05): return -sum(A*math.exp(-1.7*(T-h))*sin(3.6*(T-h)) for h in HITS if h<=T<h+4)
def hop(T,seed,g=52):
    z=0;roll=0
    for h in HITS:
        dt=T-h
        if 0<=dt<1:
            v=9+((seed*37)%9); q=v*dt-g*dt*dt/2
            if q>z: z=q; roll=(((seed*53)%7)/7-.5)*1.5*sin(min(1,dt*g/2/v)*pi)
    return z,roll
def tnt(i,T): return HITS[i]
def dents(T,every=True):
    for i,k in enumerate(W.dents):
        v=0
        for j,h in enumerate(HITS):
            if j%3==i:
                x=T-h
                if -.05<x<0: v=max(v,(x+.05)/.05)
                elif 0<=x<.10: v=1
                elif .10<=x<.6: v=math.exp(-(x-.1)*9)*cos((x-.1)*20)
        k.value=v
        k.slider_min=-1
def debris(T,on=True):
    for (o,x,y,vx,ph,g,ceil) in W.debris:
        o.hide_render=True
        if not on: continue
        for s in HS:
            h=s[g]; dt=T-h
            if 0<=dt<1.6:
                if ceil: p=(x,y,ZP+62-6*dt-34*dt*dt)
                else: a=rad((122,96,74)[g]+x*.35); r=40-vx*2.6*dt; p=(r*cos(a),r*sin(a),ZP+42+y*.35+16*dt-32*dt*dt)
                if p[2]>ZP: o.hide_render=False; o.location=p; o.rotation_euler=(ph+dt*7,ph*2+dt*5,dt*4)
def motes(T):
    for o,x,y,p,v in W.motes: o.location=(x+1.5*sin(T*.7+p),y+16,ZP+3+(p*1.3+T*v*1.6)%46)
def crowd(sets,T,wob=0.,quake=True,cheer=None,scare=True):
    for i,e in enumerate(W.act):
        if e['set'] not in sets: continue
        ch=e['ch']; k=e['kind']; p=e['pos']; yaw=e['yaw']; pit=0; path=e['path']
        if path:
            if path[0]=='ring':
                _,r,a,v=path; a=rad(a+v*T); p=(p[0]+r*cos(a),p[1]+r*sin(a),p[2]); yaw=a+(pi if v>0 else 0)
            else:
                f=(path[1]+T*.035)%1; q0,q1=Vector(P(128,31,ZP+17)),Vector(P(52,31,ZP+17)); v=q0.lerp(q1,f); v.z-=4.5*4*f*(1-f)*.6-.2; p=tuple(v); yaw=pi/2
        z=0; roll=0
        if e['set']=='poor' and quake:
            z,roll=hop(T,i+1); dt,_=since(T)
            if dt<.75 and scare: k='panic'; ch.f('shock')
            else: ch.f(e['face'])
        if cheer and e['set'] in cheer: k='cheer' if i%3 else 'dance'; ch.f('laugh' if i%2 else 'happy')
        if wob: roll+=wob*sin(T*9+i); 
        x,y,zz=p
        if k=='lie_s': ch.at(x,y,zz,yaw,pitch=-.95); ch.pose(.3,.2,.35,.5,1.0,.95,hx=.35); ch.lift(-1.4); ch.body.location.y=.6
        elif k=='float':
            b=.18*sin(T*2+i); ch.at(x+.8*sin(T*.35+i),y+.5*cos(T*.3+i),zz-2.15+b,yaw+.35*sin(T*.4+i)); ch.pose(.9,.9,.7,.7,1.15,1.15,hz=.3*sin(T+i)); e['fl'].location=(ch.root.location.x,ch.root.location.y,zz+.25+b)
        elif k=='soak': ch.at(x,y,zz+.12*sin(T*2+i),yaw); ch.pose(.2,.2,.9,.9)
        elif k=='dive': dive(T,99)
        else: act(ch.at(x,y,zz+z,yaw,roll=roll),k,T); ch.body.location.z+=0
def dive(T,t):
    ch=W.diver['ch']; x0,y0,z0=9.2,1.0,ZR+6.4
    if t>5: act(ch.at(12,2.4,z0,-1.0),'cheer',T); [setattr(o[0],'hide_render',True) for o in W.drops]; return
    q=min(1,max(0,(t-.0)/.62)); ch.at(lerp(x0,2,q),lerp(y0,-8,q),z0+7*4*q*(1-q)*.55-(z0-W.poolz+1.6)*q*q,-.6,pitch=q*1.0); ch.pose(.5,.5,.2,.2,1.9,1.9); ch.f('laugh')
    s=t-.62
    for (o,a,v,vz,sc) in W.drops:
        o.hide_render=not(0<s<1.1); zz=W.poolz+vz*s-18*s*s
        if zz<W.poolz-.5: o.hide_render=True
        o.location=(2+cos(a)*v*(.4+s*1.6),-8+sin(a)*v*(.4+s*1.6),zz); o.scale=(sc,)*3
def bulbs(T,flick=0):
    for e,L,ph,o in W.bulbs:
        j=jolt(T,2.5); e.rotation_euler=(.05*sin(T*1.9+ph)+.35*j*sin(T*8+ph),.06*sin(T*1.6+ph*2)+.4*j*sin(T*7+ph*3),0); f=1-.75*(j>.35 and sin(T*70+ph*9)>.0)-.12*(sin(T*23+ph)>.9); L.data.energy=5200*f
def water(T):
    n=mat('water').node_tree.nodes; n['W'].inputs['W'].default_value=T*.9; n['V'].inputs['W'].default_value=T*1.1
def steam(T,mx):
    for o,x,p,s in W.steam:
        q=((T*.45+p)%4)/4; o.hide_render=False; o.location=mx@Vector((x*(.6+q),-5.5-1.5*sin(p*3)*q,1+q*13)); v=s*(.5+1.8*q)*(1-q)**.4; o.scale=(v,)*3
# ---------- giant
GX=-206
def giant(T,x=GX,face='det',guard=1.,yaw=pi/2,bounce=1):
    G=W.G; lean=0; pl=[0,0]
    for i,h in enumerate(HITS):
        d=T-h; a=i%2
        if -.17<d<0: pl[a]=max(pl[a],((d+.17)/.17)**2)
        elif 0<=d<.05: pl[a]=1
        elif .05<=d<.24: pl[a]=max(pl[a],1-(d-.05)/.19)
    m=max(pl); G.at(x+14*m+3*sin(T*5)*bounce,0,GF+4*abs(sin(T*5))*bounce,yaw); tw=(pl[0]-pl[1])*.30
    g=1.15*guard; G.pose(lerp(g,pi/2+.02,pl[0]),lerp(g,pi/2+.02,pl[1]),.0,.0,.12,-.22,tz=tw*1.0,tx=.10*m,hz=-tw*.6)
    G.arms[0].rotation_euler.z=lerp(.25,.50,pl[0])-.0; G.arms[1].rotation_euler.z=-lerp(.25,.50,pl[1])
    for a,sg,p in((G.arms[0],-1,pl[0]),(G.arms[1],1,pl[1])): a.location.y=lerp(.35,-.35,p)*guard
    G.f('grr' if m>.25 else face); return G
# ---------- environments
def off():
    for o,*_ in W.soup+W.drops+W.steam+W.debris+W.sparks: o.hide_render=True
    for o in(W.shades,W.drink,W.samfl,W.ladle,W.crate): o.hide_render=True
    W.mom.show(False); W.mom.torso.hide_render=True; [f.show(False) for f in W.fam2]; W.sam.show(True); W.sam.band.hide_render=False; [setattr(b,'hide_render',True) for b in W.bowls]
    W.pivot.rotation_euler=(0,0,0); W.sun.data.energy=0; W.pot.location.z=ZP-50; W.stove.hide_render=True; W.stl.data.energy=0; W.bed.location=(0,0,-600); W.wm.location=(0,0,-600); W.table.location=(0,-22,ZM); W.weld.data.energy=0
    for e in W.act: e['ch'].off=False
    for i,(o,x,y) in enumerate(zip(W.cars,(0,0,0),(0,0,0))): pass
    W.sam.scale=1; W.keyE=0; W.rimE=0; W.focus=None; W.near=7.5; W.fr=2.6; W.stove.scale=(1,1,.55); W.gsun.data.energy=2.6
def E_mid(T,wob=0,*x):
    vis('shell','mid',*x); sky('#8fd3f4','#cfeeff','#ffffff',.75,22); W.sun.data.energy=2.6; W.sun.rotation_euler=(.9,.2,.3); water(T)
    for i,o in enumerate(W.cars): a=rad(-60+i*120+T*(26)); o.location=(22*cos(a),-8+22*sin(a)*1.0,ZM+.12); o.rotation_euler=(0,wob*sin(T*9+i),a+pi)
    crowd(('mid',),T,wob); mx=-2+3*sin(T*.9); act(W.mow['ch'].at(mx,-13.5,ZM,-pi/2*(1 if cos(T*.9)>0 else -1)*-1),'walk',T*.6); W.mow['ch'].pose(1.1,1.1); d=1 if cos(T*.9)>0 else -1; W.mow['ch'].root.rotation_euler.z=d*pi/2; W.mower.location=(mx+d*3.4,-13.5,ZM); W.mower.rotation_euler=(0,0,d*pi/2)
    sw=.6*sin(T*2.4); c=W.swing['ch']; c.at(-8,-3+3.8*sin(sw),ZM+6-3.8*cos(sw)-.6,0,pitch=sw); c.pose(2.6,2.6,ll=1.4+sw*.4,rl=1.4+sw*.4); c.lift(-2)
    for i,e in enumerate(W.fam): a=rad((200,340,250,295)[i]) ; q=e['ch']; act(q.at(4.6*cos(a+pi*(i<2)*1)*1.0,-22+4.0*abs(sin(a))*(1),ZM,0),'talk',T)
def E_poor(T,*x,cr=True,amb=.55,sam=False,key=16,rim=8,**k):
    W.keyE=key; W.rimE=rim; vis('shell','poor',*x); sky('#262a40','#343c5c','#46507a',amb*1.3,26); dents(T); debris(T); motes(T); bulbs(T)
    if cr: crowd(('poor',),T,**k)
def E_rich(T,*x,**k):
    vis('shell','rich',*x); sky('#bfe9ff','#7fd0ff','#3a9cf0',.95,24); W.sun.data.energy=3.6; W.sun.rotation_euler=(.8,.35,.2); water(T); crowd(('rich',),T,**k)
def E_gym(T,*x,ao=120,inner=True):
    vis('shell','gym','giant','hook',*(('mid','poor','sam','rich') if inner else ()),*x); sky('#8a9ab0','#a8b8d0','#c8d8f0',.62,ao)
    if inner: water(T); dents(T); bulbs(T); debris(T); motes(T); crowd(('mid','poor','rich'),T); house_state(T,99)
def E_hook(T,*x): vis('shell','gym','hook','scaf','rich',*x); sky('#8a9ab0','#a8b8d0','#c8d8f0',.7,60); water(T); crowd(('rich',),T)
def crack(n):
    for i,o in enumerate(W.crack): o.hide_render=i>=n
def cam(p,t,fov=45,T=0,sh=.7,roll=0): s=shake(T,sh); look(Vector(p)+s,Vector(t)+s*.4,fov,roll+.012*jolt(T)*sin(T*50)*sh)
def house_state(T,t0=None):
    """t0=list of three hit times; None/99 -> intact"""
    for p in W.shp:
        g=p['g']; o=p['o']; o.location=p['loc']; o.rotation_euler=p['rot']
        if p['fall'] is None: 
            if isinstance(t0,list): z,r=hop(T,3); o.rotation_euler=(0,0,0)
            continue
        if isinstance(t0,list):
            q=(T-t0[g])/.34
            if q>0:
                f,fr=p['fall']; e=min(1,q)**2; o.location=p['loc']+Vector((f[0]*min(1,q),f[1]*min(1,q),f[2]*e)); o.rotation_euler=tuple(lerp(a,b,e) for a,b in zip(p['rot'],fr))
                if q>1: b=math.exp(-(q-1)*4)*abs(sin((q-1)*5))*.6; o.location.z+=b
            else:
                j=jolt(T); o.rotation_euler=(p['rot'][0]+.04*j*sin(T*50),p['rot'][1]+.05*j*sin(T*43),p['rot'][2])
    W.shl.data.energy=1500 if not isinstance(t0,list) or T<t0[0] else 0
S=lambda:W.sam
# =============================================================== SHOTS
@shot(0.04)
def s01(t,u,T):   # pull back from the slice to the giant
    q=ease(t/2.0)*.86+.14*min(1,t/2.9); E_gym(T); giant(T-50 if 0 else T,guard=.8); look(lv((10,-150,128),(120,-900,150),q)+Vector((0,0,0)) if 0 else Vector(lv((4,-128,124),(95,-800,150),q)),lv((0,0,122),(-86,0,128),q),44,lerp(-.04,0,q)); W.sam.show(False)
@shot(st('a2'))
def s02(t,u,T): # giant comes in, seen low
    E_gym(T,inner=False); G=giant(T,GX-60*(1-ease(t/1.3)),face='angry'); vis('shell','gym','giant','hook'); q=sin(T*7.5); G.legs[0].rotation_euler=(-.35*q,0,0); G.legs[1].rotation_euler=(.35*q,0,0)
    c=max(0,sin((t-.2)*9)); G.arms[0].rotation_euler=(-.95,0,.35+.42*c); G.arms[1].rotation_euler=(-.95,0,-.35-.42*c)
    look(lv((190,-300,10),(140,-240,40),ease(u)),lv((-170,0,130),(-175,0,150),u),58,.05)
@shot(st('*1'))
def s03(t,u,T):
    E_gym(T); giant(T); W.pivot.rotation_euler=(0,swing(T),0); n=sum(h<=T for h in HITS[:3]); z=[0,.0,.12,.24][n]
    cam(lv((230,-640,120),(130,-560,135),z*4),lv((-74,0,130),(-88,0,136),z*4),42,T,5)
@shot(st('a3'))
def s04(t,u,T):
    E_poor(T,'sam'); house_state(T,99); W.sam.show(False)
    for i,e in enumerate(W.act):
        if e['set']=='poor': z=max(0,(13+i%6)*(t+.05)-21*(t+.05)**2); act(e['ch'],'panic',T); e['ch'].f('shock'); e['ch'].body.location.z+=z; e['ch'].body.rotation_euler=(sin(i)*.7*min(1,z),cos(i*2)*.8*min(1,z),0)
    look((lerp(-3,3,u)+.5*sin(T*50)*(1-u),-40,ZP+11+.5*cos(T*44)*(1-u)),(0,10,ZP+14),58,.05*sin(T*17)*(1-u))
@shot(st('b1'))
def s05(t,u,T): E_rich(T); q=ease(u); look(lv((-10,-40,ZR+5),(8,-62,ZR+30),q),lv((0,0,ZR+9),(0,6,ZR+8),q),52)
@shot(st('b2'))
def s06(t,u,T):
    E_rich(T); W.focus=(5,-23,ZR+3); W.near=4; W.fr=0; v=W.vip['ch']; x,y,z=W.vip['pos']; v.pose(.3,1.5+.45*sin(t*3),.35,.15,1.0,.95,hx=.3); look(lv((12.5,-37,ZR+8),(3.5,-35.5,ZR+5.5),ease(u)),(5,-27.5,ZR+3.8),44)
_b3=st('b3')
@shot(word('b3',3))
def s07(t,u,T): E_rich(T); dive(T,t+.12); look(lv((-6,-27,ZR+5.4),(-3,-25,ZR+4.6),u),lv((5,-4,ZR+8.5),(2,-7,ZR+4),ease(u)),54)
@shot(word('b3',5)-.05 if False else word('b3',4)-.02)
def s08(t,u,T):
    E_rich(T); m=Matrix(W.saunamx.tolist()); steam(T,m); [setattr(e['ch'].root,'rotation_euler',(0,0,-1.1)) for e in W.act if e['set']=='rich' and 24<e['pos'][0]<28 and -10<e['pos'][1]<-4]; 
    for i,e in enumerate([a for a in W.act if a['set']=='rich' and a['pos'][0]>23 and a['kind'] in('idle','wave')][:2]): pass
    look(lv((10,-19,ZR+7),(13,-16.6,ZR+6.4),u),(28,-6.0,ZR+5.6),50)
@shot(word('b3',5)+.05)
def s09(t,u,T): E_rich(T); look(lv((-30,-34,ZR+8),(6,-50,ZR+22),ease(u)),lv((6,0,ZR+9),(0,0,ZR+7),u),56)
@shot(st('c1'))
def s10(t,u,T): E_mid(T); q=ease(u); look(lv((6,-34,ZM+44),(2,-60,ZM+20),q),lv((0,18,ZM+18),(0,8,ZM+11),q),54)
@shot(st('c2'))
def s11(t,u,T): E_mid(T,.07); [setattr(e['ch'],'off',True) for e in W.fam]; W.focus=(0,-12,ZM+3); W.fr=3; W.table.location=(0,0,-300); look((lerp(-7,-4,u)+.15*sin(T*20),-34,ZM+6.4+.15*cos(T*23)),(-1,-11,ZM+4.6),44,.04*sin(T*9))
@shot(st('c3'))
def s12(t,u,T):
    E_mid(T,.03); a=lerp(.15,.3,u); b=ease((t-.75)/.35); w=.05*sin(T*26)*b; W.table.location=(0,-24,ZM+1.1*b*abs(sin((t-.7)*7))); W.table.rotation_euler=(w,.10*b*sin(t*13),0)
    ps=[(-4.3,-20.6,-.7),(4.3,-20.6,.7),(-1.7,-18.6,-.1),(1.9,-18.6,.1)]; W.focus=(0,-22,ZM+4); W.fr=0
    for e,(x,y,yw),f in zip(W.fam,ps,('smile','happy','shock','laugh')): ch=e['ch']; ch.at(x,y,ZM+(1.2 if ch.scale<.9 else .1),-yw); ch.pose(1.1+.15*sin(t*11+x),1.1+.15*sin(t*12+x),-.15,-.15,hx=.15); ch.f(f)
    look(lv((-4,-41,ZM+9.5),(3,-37,ZM+8),ease(u)),(0,-21.5,ZM+5.4),46)
@shot(st('d1'))
def s13(t,u,T): E_poor(T,'sam'); house_state(T,99); W.sam.show(False); q=ease(u); look(lv((0,-72,ZP+48),(0,-46,ZP+15),q),lv((0,0,ZP+32),(0,8,ZP+14),q),54)
@shot(st('*2'))
def s14(t,u,T): E_poor(T,'sam'); house_state(T,99); W.sam.show(False); n=sum(h<=T for h in HITS[3:6]); cam(lv((4,-42,ZP+10),(0,-34,ZP+12),n/3),(-3,20,ZP+24),64,T,1.5)
@shot(st('d2'))
def s15(t,u,T):   # exterior: glove resting on poor level
    E_gym(T,ao=60); G=giant(T,bounce=0); G.pose(1.15,pi/2+.02,tz=-.3,hx=.2); G.arms[1].rotation_euler.z=-.5; G.arms[1].location.y=-.35; G.root.location.x=GX+14; G.f('smug'); look(lv((70,-290,150),(0,-190,122),ease(u)),(-30,0,122),44)
@shot(st('d3'))
def s16(t,u,T):
    E_poor(T,'sam',amb=.35); house_state(T,99); W.sam.show(False)
    for i,(e,L,ph,o) in enumerate(W.bulbs): L.data.energy*=(.15 if sin(T*31+ph)>.2 else 1)
    look(lv((-5,-13,ZP+6),(-8,-10,ZP+5.5),u),(-17.5,6.5,ZP+5.2),50)
@shot(word('d3',3))
def s17(t,u,T):
    E_poor(T,'sam',cr=False); crowd(('poor',),T); house_state(T,99); W.sam.show(False)
    for i,e in enumerate([a for a in W.act if a['set']=='poor'][:9]): a=rad(-62+i*13); act(e['ch'].at(2+13*sin(a)+8,-2+13*cos(a)-3*(i%2),ZP+.2,pi*0-.6),('hammer','carry','panic','hammer','sweep')[i%5],T); e['ch'].f(('det','worry','scared')[i%3])
    look(lv((-12,-16,ZP+17),(-4,-15,ZP+10),ease(u)),lv((26,18,ZP+17),(24,18,ZP+8),ease(u)),56,.03)
@shot(st('d4'))
def s18(t,u,T):
    E_poor(T,quake=False); W.sam.show(False)
    for i,e in enumerate(W.act):
        if e['set']=='poor': e['ch'].body.rotation_euler.y+=.28*sin(T*8+i); e['ch'].body.location.z+=abs(sin(T*8+i))*.5
    look((lerp(-16,14,u),-27,ZP+7+.6*sin(T*8)),(lerp(-8,8,u),12,ZP+12),54,.13*sin(T*4.2))
SX=(-1.2,-18,ZP+.2)
@shot(st('e1'))
def s19(t,u,T): E_poor(T,'hero','sam'); W.focus=(0,-20,ZP+4); W.fr=4; house_state(T,99); s=act(W.sam.at(0,-20,ZP+.2,0),'wave',T); s.pose(.1,2.75,.12,-.30-.28*sin(t*13),hz=.06*sin(t*6)); s.f(['smile+a','smile','smile+o'][int(t*7)%3] if t<.6 else 'happy'); look(lv((.2,-34,ZP+5.2),(0,-29.5,ZP+5),ease(t/.5)),(0,-20,ZP+4.4),40)
@shot(st('e2'))
def s20(t,u,T): E_poor(T,'hero','sam'); W.focus=(-2,-8,ZP+4); W.fr=5; house_state(T,99); s=W.sam.at(-4.0,-8,ZP+.2,.2); s.pose(1.5+.2*sin(t*8),.2,-.9,.1,hz=.1); s.f('happy' if t>.3 else 'smile+a'); look(lv((-1.5,-33,ZP+7),(-1,-30,ZP+6.4),ease(u)),(-.2,0,ZP+5.6),48)
@shot(st('*3'))
def s21(t,u,T):
    E_poor(T,'hero','sam'); hs=HS[2]; house_state(T,hs); z,r=hop(T,5); s=W.sam.at(-4.4,-8.5,ZP+.2+z,.35+(-.5 if T>hs[0] else 0),roll=r*.4); act(s,'panic',T) if since(T)[0]<.3 else s.pose(.2,.2); s.lift(z); s.f('shock'); cam((-1,-31,ZP+6.6),(0,0,ZP+5.6),48,T,1.0)
@shot(st('e3'))
def s22(t,u,T):
    E_poor(T,'hero','sam'); house_state(T,[x-3 for x in HS[2]]); W.focus=(-1,-6,ZP+4); W.fr=5; s=W.sam.at(-2.7,-6.5,ZP+.2,.05); s.pose(.05,.05,hz=.0); s.f('dead'); look(lv((-.6,-23,ZP+5.8),(-1,-20.5,ZP+5.4),u),(-1.5,-2,ZP+4.4),46)
@shot(st('f1'))
def s23(t,u,T):
    E_poor(T,'hero','gags',amb=.6); W.bed.location=(0,-8,ZP+34); a=.35*sin(T*3.1); W.bed.rotation_euler=(.12*sin(T*2.3),a,0); m=W.bed.matrix_basis@Vector((0,2.0,-12.35)); s=W.sam.at(m.x,m.y,m.z,0,roll=a); s.body.rotation_euler=(-pi/2+.25,0,0); s.root.rotation_euler=(.12*sin(T*2.3),a,0); s.pose(.9+.2*sin(T*9),.9,.6,.6,.2,.2,hx=.55); s.lift(-4); s.body.location=(0,-3.4,.5); s.f('scared'); look((lerp(7,4.5,u),-28,ZP+30),(0,-8,ZP+22.8),44)
@shot(st('f2'))
def s24(t,u,T):
    E_poor(T,'gags',amb=.6); W.focus=(0,-8,ZP+4); W.fr=5.5; W.wm.location=(0,-8,ZP+.2+.12*abs(sin(T*31))); W.wm.rotation_euler=(0,.02*sin(T*37),0); W.wmc.rotation_euler=(0,T*5.5,0); W.nb.f('dizzy'); W.nb.pose(.6,2.6,.3,.7,1.6,1.6)
    for i,o in enumerate(W.clo): a=i*1.26+T*1.5; o.location=(1.7*cos(a),-.05,1.7*sin(a)); o.rotation_euler=(0,a*2,0)
    look(lv((3.5,-29,ZP+5.5),(1,-24.5,ZP+4.7),ease(u)),(0,-8,ZP+4.5),43)
@shot(st('f3'))
def s25(t,u,T):
    E_poor(T,'hero','gags',amb=.6,quake=False); W.sam.show(False); W.pot.location=(0,-10,ZP+1.6); W.stove.location.y=-10; W.stove.hide_render=False; W.stl.data.energy=900; W.stl.location.y=-13; m=W.mom; m.show(True); m.at(-.9,-6.9,ZP+.7,.1); m.torso.hide_render=False; m.pose(.5,1.25+.12*sin(t*9),-.1,-.35+.3*sin(t*7),hx=.18); m.f('smile'); W.ladle.hide_render=False
    look(lv((4.5,-25,ZP+9.5),(2.5,-22,ZP+8.8),u),(-.3,-8,ZP+4.8),42)
def soup(t,x0,y0,z0,v=1.):
    for (o,vx,vy,vz,s) in W.soup:
        p=(x0+vx*7*t,y0+vy*5*t,z0+vz*20*v*t-19*t*t); o.hide_render=p[2]<ZP+.3 or t<0; o.location=p; o.scale=(s,s,s*(1+.4*abs(vz-19*t*.05))); o.rotation_euler=(t*6*vx,t*5,0)
@shot(st('f4')-.22)
def s26(t,u,T):
    E_poor(T,'hero','gags',amb=.6,quake=False); W.pot.location=(0,-10,ZP+1.6+.8*max(0,sin(min(1,t*3)*pi))); W.stove.location.y=-10; W.stove.hide_render=False; W.stl.data.energy=900; soup(t+.12,0,-10,ZP+3.6)
    for i,(ch,(x,y)) in enumerate(zip([W.sam,W.mom]+W.fam2,((-3.6,-12.5),(0,-5.0),(3.8,-11.6),(-5.8,-7),(6,-6.5),(3.2,-2.5)))):
        ch.show(True); ch.torso.hide_render=False; x+=1.0*sin(T*7+i*2); ch.at(x,y,ZP+.2+abs(sin(T*9+i))*.7,-x*.06); ch.pose(2.55,2.55,-.28,-.28,hx=-.35,ll=.4*sin(T*14+i),rl=-.4*sin(T*14+i)); ch.f('laugh' if i%2 else 'happy+a'); b=W.bowls[i]; b.hide_render=False; q=ch.scale; b.location=(x,y-1.25*q,ch.root.location.z+6.0*q)
    look(lv((1,-34,ZP+10),(0,-31,ZP+9),u),(0,-9,ZP+6.6),50)
@shot(st('g1'))
def s27(t,u,T):
    E_poor(T,'hero','sam',amb=.5,quake=False); q=1-ease(t/(en('g1')-st('g1')))
    house_state(T,[T-.34*q]*3)
    s=act(W.sam.at(-2.4,-9.5,ZP+.2,.5),'hammer',T); s.f('det')
    for i,e in enumerate([a for a in W.act if a['set']=='poor'][:12]): a=rad(200+i*28); act(e['ch'].at(2+11*cos(a),2+8.5*sin(a),ZP+.2,a-pi/2+pi),'hammer',T*1.2+i); e['ch'].f('det')
    W.focus=(-2,-9,ZP+4); look(lv((-11,-31,ZP+14),(4,-34,ZP+11),ease(u)),(.3,0,ZP+5),46)
@shot(st('g2'))
def s28(t,u,T):   # giant eye looks in
    E_poor(T,'hero','giant','gym',quake=False,amb=.6,key=9,rim=0); W.gsun.data.energy=1.2; G=W.G; q=ease(t/.55); G.at(lerp(75,8,q),lerp(-215,-180,q),GF-28,pi+0); G.pose(.3,.3,hx=.12); G.f('grr' if t>.55 else 'angry')
    s=W.sam.at(1.0,-19,ZP+.2,pi+.2); s.pose(.1,.1,hx=-.4)
    if t>.35: act(s,'panic',T)
    look((3,-2,ZP+5.5),(3,-60,ZP+27+3*q),64)
@shot(st('h1'))
def s29(t,u,T):
    E_poor(T,'hero','ropes',quake=False); z=ZP+20+t*17; b=W.sam; act(b.at(0,-16.7,z,pi-.35),'climb',T*1.2); b.f('det')
    look((lerp(12,-9,u),-33,z-3+3*u),(0,-10,z+4),52,.05)
@shot(st('h2'))
def s30(t,u,T):
    E_rich(T,'gate','hero'); gate(T,0); s=W.sam.at(0,-36,ZR+.1,pi-.25); k=max(0,sin(t*22))*(t>.25); s.pose(.1,1.5+.35*k,.05,-.1,hx=-.2); s.f('worry'); look(lv((-9,-57,ZR+5),(-4,-54,ZR+6.5),ease(u)),(0,-33,ZR+6.6),50)
def gate(T,op,snob='smug',lau=False):
    W.focus=(0,-28,ZR+5); W.fr=9
    for q,o in zip((-1,1),W.gd): o.rotation_euler=(0,0,q*op*1.75*-1 if 0 else -q*op*1.75)
    for i,ch in enumerate(W.snobs):
        x=(-4.4,-2.2,0,2.3,4.5,-3.4,-1.1,1.3,3.5)[i]; ch.at(x,3.4+(i>4)*2.6,(i>4)*1.3,-x*.05)
        act(ch,'laugh' if lau else 'idle',T); ch.f('laugh' if lau else snob); ch.lift(ch.body.location.z)
    act(W.guard.at(8.6,-2.6,0,.0),'laugh' if lau else 'idle',T); W.guard.f('laugh' if lau else 'smug')
@shot(st('h3'))
def s31(t,u,T): E_rich(T,'gate','hero'); gate(T,0); s=W.sam.at(0,-36,ZR+.1,-.0); s.at(0,-32.2,ZR+.1,0); act(s,'talk',T); s.pose(.9,.9,-.15,-.15,hx=-.08); s.f(['worry+a','worry','worry+o'][int(t*8)%3]); look(lv((1.5,-45,ZR+6),(.8,-42,ZR+5.6),u),(0,-32,ZR+4.8),42)
@shot(st('h4'))
def s32(t,u,T):
    ts=word('h4',3)-st('h4'); op=.75*(1-min(1,max(0,(t-ts+.05)/.16))); E_rich(T,'gate','hero'); gate(T,op,lau=True); k=math.exp(-6*max(0,t-ts-.1))*(t>ts+.1); s=W.sam.at(-1.8,-36.5-1.4*ease((t-ts)*4),ZR+.1,pi-.2); s.pose(.05,.05,hx=.1 if t>ts else -.2); s.f('sad')
    look((2.5+k*.5*sin(T*60),-52,ZR+7+k*.5*cos(T*55)),(0,-30,ZR+6),46)
@shot(st('i1'))
def s33(t,u,T): E_rich(T,'gate','hero','hook','gym'); W.gsun.data.energy=0; gate(T,0); crack(6); s=W.sam.at(0,-38,ZR+.1,.25); s.pose(.05,.05,hx=-.5*ease(t*3)); s.f('shock' if t>.35 else 'sad'); look(lv((3,-47,ZR+2.2),(2.5,-46.4,ZR+1.8),u),lv((0,-38,ZR+5),(0,-36,ZR+8.5),ease(t*1.8)),52)
@shot(word('i1',4)-.02)
def s33b(t,u,T): E_hook(T); W.sam.show(False); crack(6); look(lv((0,-75,ZR+40),(6,-88,HK[2]-34),ease(u*1.1)),lv((0,0,HK[2]-30),(0,0,HK[2]-2),ease(u*1.2)),56)
@shot(st('i2'))
def s34(t,u,T): vis('shell','rich','gym','hook','giant'); sky('#8a9ab0','#a8b8d0','#c8d8f0',.7,60); water(T); crowd(('rich',),T); crack(6); giant(T,GX-120,bounce=0); look(lv((46,-66,HK[2]+46),(20,-34,HK[2]+6),ease(u)),(0,-6,ZR+18),58,lerp(.18,-.06,u))
@shot(st('i3'))
def s35(t,u,T): E_hook(T); crack(1+int(min(5,t*12))); k=math.exp(-5*t); look(lv((20,-34,HK[2]+1),(17,-24,HK[2]),ease(t*2))+(0,) if 0 else Vector(lv((20,-34,HK[2]+1),(17,-23,HK[2]),ease(t*2)))+Vector((sin(T*60)*k*.5,0,cos(T*50)*k*.5)),(13.5,0,HK[2]-2),44)
@shot(st('i4'))
def s36(t,u,T): E_rich(T); dive(T,t); look(lv((7,-35,ZR+7),(1,-39,ZR+8),u),(-1,2,ZR+7),54)
@shot(st('i5'))
def s37(t,u,T):
    E_rich(T); W.near=4; v=W.vip['ch']; v.pose(.3,.4,.35,.9,1.0,.95,hx=.3,hy=.12*sin(t*5)); v.f('smug'); look(lv((3,-37,ZR+5),(3.6,-35.5,ZR+5),u),(5,-27.8,ZR+3.4),38,-.05)
@shot(st('j1'))
def s38(t,u,T):
    E_poor(T,'hero','gags',quake=False); W.crate.hide_render=False; s=W.sam.at(0,-2,ZP+3.7,0); s.pose(.5+.2*sin(t*9),2.7+.2*sin(t*13),.2,.25); s.f(['det+a','det+o','det'][int(t*8)%3])
    P_=[a for a in W.act if a['set']=='poor']
    for i,e in enumerate(P_): r=8+(i%4)*4.2; a=rad(-168+(i*47)%156); act(e['ch'].at(r*cos(a),-2+r*sin(a),ZP+.2,pi+(a+pi/2)*1.0),'cheer' if (i%2 and t>.5) else 'idle',T); e['ch'].f('happy')
    W.focus=(0,-2,ZP+6); W.fr=3.4; look(lv((-6,-36,ZP+15),(-2,-25,ZP+12),ease(u)),(0,-2,ZP+6.6),50)
@shot(st('j2'))
def s39(t,u,T):  # march up ropes and across bridge
    E_poor(T,'hero','ropes',quake=False); P_=[a for a in W.act if a['set']=='poor']
    act(W.sam.at(0,-16.7,ZP+31+t*7,pi-.3),'climb',T*1.1); W.sam.f('det')
    for i,e in enumerate(P_[:26]): col=(-15,-7.5,7.5,15,0)[i%5]; act(e['ch'].at(col,-13.7 if col else -16.7,ZP+4+(i//5)*7.4+(i%3)*2+t*7-(12 if col==0 else 0),pi-.3+.2*(i%3)),'climb',T*1.1+i); e['ch'].f('det')
    look(lv((-8,-52,ZP+16),(6,-48,ZP+36),ease(u)),lv((0,-10,ZP+28),(0,-10,ZP+36),u),56)
def crewanim(T,cheer=False,hold=False):
    for i,(ch,p,k) in enumerate(W.crew):
        z,r=hop(T,i+2,60); act(ch.at(p[0],p[1],p[2]+z*.5,-p[0]*.02,roll=r*.5),'cheer' if cheer else ('hold' if hold else k),T); ch.f('laugh' if cheer else ('scared' if hold else 'det'))
def sparks(T,on=1):
    for o,a,v,p,vz in W.sparks:
        d=((T*2.6+p)%1)*.6; o.hide_render=not on; o.location=(13.8+cos(a)*v*d,-7-abs(sin(a))*v*d*.8,HK[2]-2+vz*v*d-20*d*d); o.rotation_euler=(a,a+d*3,0)
    W.weld.data.energy=9000*on*(.4+.6*(sin(T*90)>0))
@shot(st('j3'))
def s40(t,u,T): E_hook(T,'hookcrew','fix','hero'); crack(0); crewanim(T); sparks(T); s=W.sam.at(8.6,-12.8,HK[2]-8.4,pi/2+.5); act(s,'hammer',T*1.4); s.f('det'); look(lv((-16,-62,HK[2]+10),(12,-52,HK[2]+4),ease(u)),lv((0,0,HK[2]+1),(8,0,HK[2]-1),u),50)
@shot(st('k1'))
def s41(t,u,T):
    E_gym(T,inner=False); vis('shell','gym','giant','hook'); G=giant(T,GX-25*(1-u),face='angry',bounce=0); c=ease(t*3); G.arms[0].rotation_euler=(-.9,0,.35+.4*c); G.arms[1].rotation_euler=(-.9,0,-.35-.4*c); G.f('grr' if t>.4 else 'angry'); look(lv((130,-190,120),(20,-120,165),ease(u)),(-190,0,178),54,-.06)
@shot(st('*4'))
def s42(t,u,T):
    E_hook(T,'hookcrew','fix','hero'); crack(0); W.pivot.rotation_euler=(0,swing(T,.09),0); crewanim(T,hold=True); W.sam.show(True); s=W.sam.at(10.4,-9.2,HK[2]-8.4,pi-.6); s.pose(1.9,1.9,-.2,-.2,hx=-.1); sparks(T,since(T)[0]<.18); s.f('scared'); s.root.rotation_euler.z=.5; s.pose(1.4,1.4,-.1,-.1); cam((-4,-58,HK[2]+3),(3,0,HK[2]-1),50,T,1.8)
@shot(st('k2')-.12)
def s43(t,u,T): E_hook(T,'hookcrew','fix','hero'); crack(0); crewanim(T,cheer=True); W.pivot.rotation_euler=(0,swing(T,.05),0); s=act(W.sam.at(3,-13,HK[2]-8.4,0),'cheer',T); s.f('laugh'); look(lv((8,-40,HK[2]),(0,-60,HK[2]+6),ease(u)),(2,-4,HK[2]-1),50)
@shot(st('l1'))
def s44(t,u,T):
    E_rich(T,'gate','hero','poor'); vis('shell','rich','gate','hero'); op=ease(t/.55); gate(T,op,snob='happy'); 
    for i,ch in enumerate(W.snobs): x=(-9,-7.6,-6,6,7.6,-8.4,-6.8,6.8,9)[i]; act(ch.at(x*.62,4+(i%3)*1.6,0,0),'cheer' if i%2 else 'wave',T); ch.f('happy')
    s=W.sam.at(0,-38+2.5*u,ZR+.1,pi); act(s,'walk',T*.8); look(lv((0,-62,ZR+7),(0,-52,ZR+7.5),ease(u)),(0,-28,ZR+6),50)
def party(T,panic=False,hz=0):
    E_rich(T,'hero','poor') ; vis('shell','rich','hero','poor'); 
    for o,*_ in W.debris: o.hide_render=True
    P_=[a for a in W.act if a['set']=='poor']
    rs=random.Random(3)
    for i,e in enumerate(P_):
        a=rs.uniform(-pi,pi); inp=i%3==0; r=rs.uniform(.25,.8) if inp else rs.uniform(1.2,1.7); x,y=r*17*cos(a),-8+r*11.5*sin(a); 
        if i%7==1: x,y=rs.uniform(-20,20),rs.uniform(6,16)
        ch=e['ch']; act(ch.at(x,y,(W.poolz-2.6*ch.scale if inp else ZR+.05),rs.uniform(-.9,.9)),('panic' if panic else ('cheer' if inp or i%2 else 'dance')),T); ch.f('shock' if panic else ('laugh' if i%2 else 'happy'))
        if inp: ch.body.location.z*=.4
@shot(st('l2'))
def s45(t,u,T): party(T); W.sam.show(False); dive(T,t); q=ease(u); look(lv((-12,-42,ZR+9),(10,-52,ZR+22),q),lv((0,-6,ZR+5),(0,-2,ZR+6),q),56)
FX,FY=(1,-15)
def samfloat(T,face='cool',up=0):
    W.focus=(FX,FY,ZR+3.5); W.fr=5.2
    b=.15*sin(T*2); W.samfl.hide_render=False; W.samfl.location=(FX,FY,W.poolz+.3+b); s=W.sam.at(FX,FY,W.poolz-2.0+b,.05*sin(T)); s.pose(.7,1.35,.55,.0,1.5,1.5,hx=-.05); s.f(face); W.drink.hide_render=False; W.shades.hide_render=False; W.shades.location=(0,0,0); W.shades.rotation_euler=(0,0,0); return s
@shot(st('l3'))
def s46(t,u,T): party(T); s=samfloat(T,'smile'); s.pose(.7,1.35+.5*ease(sin(t*3)),.55,-.1,1.5,1.5,hy=.08*sin(t*5)); look(lv((2.5,-29.5,ZR+5.2),(1.5,-26.5,ZR+4.6),ease(u)),(FX,FY,ZR+3.7),42)
@shot(st('m1')-.10)
def s47(t,u,T):
    party(T); s=samfloat(T,'smile'); q=ease((t-.3)/.3); W.shades.location=(0,-.04*q,-.30*q); s.f('worry' if q>.3 else 'smile'); s.pose(.7,1.2,.55,.0,1.5,1.5,hx=-.12*q); k=.15*ease(u); W.sun.data.energy=lerp(3.6,.9,ease((t-.2)/.5)); look(lv((1.4,-25,ZR+4.6),(1.1,-22,ZR+4.7),ease(u)),(FX,FY,ZR+4.1),38)
def kick(T,amt): 
    G=W.G; G.at(GX+30+58*max(0,amt-.45)/.55,0,GF+88*max(0,amt-.45)/.55,pi/2); G.pose(-.75,-1.0,.35,.35,0,lerp(-.5,2.45,amt),tx=-.38*amt,hx=.35*amt); G.legs[1].rotation_euler.z=-.10; G.body.rotation_euler=(0,0,0); G.f('grr' if amt>.6 else 'smug'); return G
@shot(st('m2'))
def s48(t,u,T): E_gym(T); q=.38*ease(t/.4)*(1)+.0; kick(T,max(0,q+.10*sin(t*8)*(t>.4))); W.sam.show(False); look(lv((70,-860,60),(40,-760,120),ease(u)),(-90,0,122),44)
@shot(st('*5'))
def s49(t,u,T):
    hs=HS[4]; n=sum(h<=T for h in hs)
    if T<hs[2]-.12:
        E_gym(T); a=max([0]+[1-abs(T-h)/.17 for h in hs if abs(T-h)<.17]); kick(T,.45+.55*ease(a)); W.pivot.rotation_euler=(0,swing(T,.05),0); W.sam.show(False); cam(lv((60,-600,200),(20,-430,200),n/3),(-70,0,175),42,T,5)
    else:
        party(T,panic=T>hs[2]); s=samfloat(T,'shock'); dt=max(0,T-hs[2]); vis('shell','rich','hero','poor','giant'); G=W.G; G.at(-150+22*0,46,GF+20,pi/2); G.pose(0,0,rl=0,ll=0); G.legs[1].rotation_euler=(-1.6,0,-.35); G.body.location=(0,0,.55)
        for i,e in enumerate(W.act):
            if e['set'] in('poor','rich'): z=max(0,(16+i%9*2)*dt-14*dt*dt); e['ch'].body.location.z+=z; e['ch'].body.rotation_euler=(sin(i)*2*dt,cos(i*2)*2.4*dt,0); e['ch'].f('shock')
        for (o,a,v,vz,sc) in W.drops: o.hide_render=False; o.scale=(sc*1.3,)*3; o.location=(FX+cos(a)*v*(1+dt*5)*1.4,FY+3+sin(a)*v*(1+dt*3),W.poolz+vz*dt*1.4-12*dt*dt)
        z=22*dt-10*dt*dt; s.root.location.z+=z; s.root.rotation_euler=(.3*dt*3,.5*dt,.3); s.f('scared'); act(s,'panic',T); s.lift(0); W.samfl.location.z+=z*.8; W.samfl.rotation_euler=(dt*2,dt,0); cam((1,-38,ZR+9),(FX,FY+4,ZR+7+z*.35),56,T,1.6)
@shot(HS[4][2]+.62)
def s50(t,u,T): s49(t,u,T)
SH.sort(key=lambda x:x[0])
def at(T):
    i=max([0]+[k for k,(s,f) in enumerate(SH) if s<=T]); s,f=SH[i]; e=SH[i+1][0] if i+1<len(SH) else DUR; off(); f(T-s,(T-s)/(e-s),T); return f.__name__
