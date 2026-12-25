"""旅館外觀：main.glb、wing.glb（本地座標；正面 Y=0、外側 -Y）。用法：python tools/build_ryokan.py [main|wing] [--shots] [+:鏡頭]"""
import sys,os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from onsen import *
from ryokan_kit import *
LIGHTS=[]
def light(name,frame,p,kind,size): LIGHTS.append(dict(name=name,frame=frame,p=[round(float(x),3) for x in p],kind=kind,size=size))
def room2f(b,F,u0,u1,z0,z1,depth,seed,frame,lampoff=1.15,kind=0):
    """二樓窗內：地板、三面牆、竿緣天井、燈、家具剪影"""
    r=random.Random(seed); I=lambda u,z,d:F.p(u,z,-d)
    b.panel(Fr(F.p(0,0,-depth),F.a,F.n),u0,u1,z0,z1,0,'plaster')
    for u,s in((u0,1),(u1,-1)): b.panel(Fr(F.p(u,0,0),-F.n,F.a*s),.08,depth,z0,z1,.0,'plaster')
    for i in range(int(depth/.2)): b.beam(I(u0,z0-.012,.1+i*.2),I(u1,z0-.012,.1+i*.2),.196,.02,'wood_floor',.003,seg=.8)
    for i in range(int(depth/.24)+1): b.beam(I(u0,z1+.01,.08+i*.24),I(u1,z1+.01,.08+i*.24),.236,.012,'wood_light',.003,seg=.8)
    n=int((u1-u0)/.45)
    for i in range(1,n): u=u0+(u1-u0)*i/n; b.beam(I(u,z1-.012,.06),I(u,z1-.012,depth),.028,.026,'wood_mid',.004,seg=.8)
    b.bh(F,u0,u1,z0+1.78,.09,.03,-depth+.015,'wood_mid',.005); b.bh(F,u0,u1,z0+.05,.08,.02,-depth+.01,'wood_mid',.004)
    for k in(.0,.34,.68,1.): b.bv(F,u0+.05+(u1-u0-.1)*k,z0,z1,.09,.09,-depth+.03,'wood_mid',.006)
    a=u0+(u1-u0)*.36; w=(u1-u0)*.3
    for k in range(2): x=a+w*k*.5+.02; b.bh(F,x,x+w*.5-.01,z0+.9,1.72,.02,-depth+.03,'plaster_white',.004); b.frame(F,x+.012,x+w*.5-.022,z0+.06,z0+1.74,-depth+.045,.022,.02,'wood_black'); b.lathe(I(x+(.06 if k else w*.5-.08),z0+.86,depth-.055),[(0,0),(.022,0),(.026,.004),(.02,.006),(0,.004)],'brass',14,axis=F.n)
    c=u0+(u1-u0)*r.uniform(.36,.64)
    if kind%2==0:
        p=I(c,z1-.62,lampoff); lantern_box(b,p,.34,.30,z1); light(f'2f_{frame}_{seed}',frame,p,'window',.2)
    else:
        p=I(c,z0+.42,lampoff-.1); lantern_box(b,p,.26,.52); [b.beam(p+Vector((sx*.12,sy*.12,-.42)),p+Vector((sx*.12,sy*.12,-.26)),.02,.02,'wood_black',.003,seg=0) for sx in(-1,1) for sy in(-1,1)]; light(f'2f_{frame}_{seed}',frame,p,'window',.2)
        p2=I(c+.1,z1-.5,lampoff+.2); lantern_box(b,p2,.3,.2,z1); light(f'2f_{frame}_{seed}b',frame,p2,'window',.16)
    q=u0+.5 if r.random()<.5 else u1-.6; h=r.uniform(.75,1.15); b.box(I(q,z0+h/2,depth-.24),(.8,.4,h),'wood_table',.01)
    for k in range(3): b.bh(F,q-.37,q+.37,z0+h*(k+.5)/3,h/3-.03,.012,-depth+.45,'wood_table',.004)
    b.lathe(I(q+.15,z0+h,depth-.24),[(0,0),(.05,0),(.085,.07),(.09,.13),(.05,.2),(.028,.24),(.036,.27),(.03,.27),(.022,.24)],'ceramic_blue' if seed%2 else 'ceramic_ash',20)
    for k in range(5): a_=r.uniform(-.25,.25); b.tube([I(q+.15,z0+h+.24,depth-.24),I(q+.15+a_*.5,z0+h+.42,depth-.26),I(q+.15+a_,z0+h+.55+r.random()*.12,depth-.3)],[.004,.003,.0015],'bark',6)
    t=u0+(u1-u0)*.7; b.box(I(t,z0+.32,.95),(.9,.6,.035),'wood_table',.01); [b.beam(I(t+x*.38,z0,.95+y*.24),I(t+x*.38,z0+.31,.95+y*.24),.05,.05,'wood_table',.006,seg=0) for x in(-1,1) for y in(-1,1)]
    b.lathe(I(t+.1,z0+.34,.9),[(0,0),(.04,0),(.06,.03),(.058,.06),(.03,.085),(.01,.09),(0,.1)],'ceramic_brown',16)
def window2f(b,F,u0,u1,z0,z1,mode,off=.0,nx=4,nzz=6):
    """兩片障子：c 全關、l/r 拉開半邊、a 部分開"""
    b.frame(F,u0,u1,z0,z1,off+.01,.055,.11); w=(u1-u0)/2+.017; L=(u0,u0+w); R=(u1-w,u1)
    if mode=='l': A,B=(R[0]-.09,R[1]-.09),R
    elif mode=='r': A,B=L,(L[0]+.07,L[1]+.07)
    elif mode=='a': A,B=(L[0]+.2,L[1]+.2),R
    else: A,B=L,R
    b.shoji(F,*A,z0,z1,off+.01,nx,nzz); b.shoji(F,*B,z0,z1,off-.035,nx,nzz)
def gable_overhang(b,q,u0,u1,s0,purl=(.9,2.2,3.5)):
    """山牆出簷底面：板、垂木、桁鼻、破風板。u0(牆)→u1(屋端)"""
    s=s0; lo,hi=min(u0,u1),max(u0,u1)
    while s<q.S-.02: b.beam(q.P(lo,s+.08,-.086),q.P(hi,s+.08,-.086),.156,.018,'wood_dark',.003,up=(q.b.x*-q.tan,q.b.y*-q.tan,1),seg=.4); s+=.16
    for k in(.35,.72):
        u=u0+(u1-u0)*k; n=6
        for i in range(n): b.beam(q.P(u,s0+(q.S-s0)*i/n,-.14),q.P(u,s0+(q.S-s0)*(i+1)/n,-.14),.06,.085,'wood_black',.006)
    n=9; e=u1; sb=-.02 if s0>1.65 else s0
    for i in range(n):
        a,c=q.P(e,sb+(q.S-sb)*i/n,-.17),q.P(e,sb+(q.S-sb)*(i+1)/n+.004,-.17); b.beam(a,c,.05,.30-.05*math.sin(math.pi*(i+.5)/n),'wood_black',.01,seg=.4); b.beam(a+Z*.13,c+Z*.13,.085,.045,'wood_dark',.008,seg=.4)
        b.beam(a+Z*.19,c+Z*.19,.13,.05,'kawara',.018,seg=.4)
    for s in purl:
        if s0-.9<s<q.S+.01: b.beam(q.P(u0-(u1-u0)*.05,s,-.29),q.P(u1-(u1-u0)*.10,s,-.29),.15,.19,'wood_black',.012)
def gegyo(b,c,n,w=.5,h=.62,m='wood_black'):
    """懸魚：曲線輪廓厚板 + 六葉"""
    c=Vector(c); n=Vector(n); a=Z.cross(n).normalized(); pts=[]; N=40
    for i in range(N+1):
        t=i/N*math.pi; x=math.sin(t); z=math.cos(t); r=1+.16*math.cos(5*t)-.10*math.cos(2*t); pts.append((x*r*w/2,z*r*h/2))
    P=pts+[(-x,z) for x,z in pts[-2:0:-1]]; k=len(P); th=.035
    for sg in(1,-1):
        V=[c+n*th*sg]+[c+a*(x*.93)+Z*(z*.93)+n*th*sg for x,z in P]; F=[(0,1+i,1+(i+1)%k) for i in range(k)]; ok=(V[1]-V[0]).cross(V[2]-V[0]).dot(n*sg)>0; b.raw(m,V,[n*sg]*len(V),[(p.dot(a),p.z) for p in V],F if ok else [f[::-1] for f in F])
    for (s1,o1),(s2,o2) in(((.93,-th),(1,-th*.6)),((1,-th*.6),(1,th*.6)),((1,th*.6),(.93,th))):
        for i in range(k):
            x,z=P[i]; x2,z2=P[(i+1)%k]; q=[c+a*x*s1+Z*z*s1+n*o1,c+a*x2*s1+Z*z2*s1+n*o1,c+a*x2*s2+Z*z2*s2+n*o2,c+a*x*s2+Z*z*s2+n*o2]; nn=(a*(x+x2)/w+Z*(z+z2)/h).normalized(); g=(q[1]-q[0]).cross(q[2]-q[0]); f=(0,1,2,3) if g.dot(nn)>0 else (3,2,1,0); b.raw(m,q,[nn]*4,[(i*.03,0),(i*.03+.03,0),(i*.03+.03,.05),(i*.03,.05)],[f])
    b.lathe(c+n*th+Z*h*.12,[(.08,0),(.075,.01),(.05,.022),(.02,.05),(0,.05)],m,6,axis=n)
def noren(b,F,uc,W,ztop,H,off,npan=5,text='宵雪庵',tsize=.50):
    pw=W/npan; r=random.Random(5); ph=[r.random()*6 for _ in range(npan)]
    def surf(x,t):
        i=min(npan-1,max(0,int((x+W/2)/pw))); lx=(x+W/2-i*pw)/pw; am=(.10+.9*t**.8); f=.034*math.sin(lx*math.pi*2*1.6+ph[i])*am+.015*math.sin(lx*math.pi*2*3.3+ph[i]*2)*am+.03*math.sin(ph[i]*3)*t*t+.012*math.sin(t*5+ph[i])*t
        z=ztop-H*t*(1+.012*math.sin(lx*6+ph[i]))+(.012*math.cos(lx*2*math.pi)*(1-t)**6); x2=x+(lx-.5)*-.018*t+.006*math.sin(t*4+ph[i]); return F.p(uc+x2,z,off+f)
    fl=True   # v 往下 → 需翻面讓法線朝外
    for i in range(npan):
        x0=-W/2+i*pw+.004; x1=x0+pw-.008
        b.grid(lambda a,c:surf(x0+(x1-x0)*a,c),34,20,'fabric_navy',(pw,H),flip=fl,double=.0045)
        b.grid(lambda a,c:surf(x0+(x1-x0)*a,.945+.056*c)+F.n*.0015,34,2,'fabric_navy',(pw,.06),flip=fl,double=.0085)
        for xx in(x0+.012,x1-.012): b.grid(lambda a,c,xx=xx:surf(min(x1,max(x0,xx+(a-.5)*.022)),c)+F.n*.001,2,20,'fabric_navy',(.02,H),flip=fl,double=.0075)
        for k in range(5):
            x=x0+.05+(pw-.108)*k/4; b.tube([F.p(uc+x,ztop-.02,off+.012),F.p(uc+x,ztop+.02,off+.026),F.p(uc+x,ztop+.047,off+.0),F.p(uc+x,ztop+.02,off-.026),F.p(uc+x,ztop-.02,off-.012)],[.017]*5,'fabric_navy',8)
        for k in range(16): x=x0+(x1-x0)*(k+.5)/16; b.beam(surf(x,.94)+F.n*.006,surf(x+.018,.94)+F.n*.006,.0022,.0022,'text_white',.0005,seg=0)
    b.tube([F.p(uc-W/2-.16+(W+.32)*i/12,ztop+.018-.006*math.sin(i/12*math.pi),off) for i in range(13)],.019,'bamboo_dry',14)
    def mp(x,z):
        t=min(.99,max(.01,.50-z/H)); e=.004; p=surf(x,t); n=(surf(x+e,t)-surf(x-e,t)).cross(surf(x,min(1,t+e))-surf(x,max(0,t-e))).normalized(); n=n if n.dot(F.n)>0 else -n; return p+n*.0055,n
    for i,ch in enumerate(text):   # 一字一幅，避開開縫
        xc=-W/2+(npan/2-len(text)/2+i+.5)*pw; wrap_text(b,ch,tsize,lambda x,z,xc=xc:mp(x+xc,z),'text_white',False,.022)
def base_stones(b,F,u0,u1,z0=-.5,z1=.10,d=.34,seed=0,off=-.02,skip=()):
    r=random.Random(seed); u=u0
    while u<u1-.05:
        w=min(r.uniform(.7,1.3),u1-u); w=u1-u if u1-u-w<.3 else w
        if not any(a<u+w/2<c for a,c in skip): b.bh(F,u+.004,u+w-.004,(z0+z1)/2+r.uniform(-.006,.006),z1-z0,d+r.uniform(-.02,.02),off,'stone_cut',.022,.3,.006)
        u+=w
def deck(b,F,u0,u1,z,o0,o1,m='wood_dark',w=.125):
    n=max(1,round((o1-o0)/w))
    for i in range(n):
        o=o0+(o1-o0)*(i+.5)/n; k=max(1,round((u1-u0)/3.3)); sh=(i%3)*.5
        cuts=[u0]+[u0+(u1-u0)*(j+sh/2)/k for j in range(1,k)]+[u1]
        for a,c in zip(cuts,cuts[1:]): b.bh(F,a+.002,c-.002,z-.014+b.r.uniform(-.0015,.0015),.028,(o1-o0)/n-.006,o,m,.005,.4,.002)
def grow(ops): return [(o[0]-.06,o[1]+.06,o[2]-.06,o[3]+.06) for o in ops]
def backwin(b,W,o,sd,nx=4,nzz=6):
    """側面/背面的窗：框、障子、小庇+雪、窗後一片受光牆"""
    window2f(b,W,*o,'c',0,nx,nzz); b.bh(W,o[0]-.12,o[1]+.12,o[3]+.12,.025,.26,.12,'wood_dark',.006)
    for u in(o[0]+.1,o[1]-.1): b.beam(W.p(u,o[3]+.02,.05),W.p(u,o[3]+.10,.22),.035,.04,'wood_black',.006,seg=0)
    rail_snow(b,W.p(o[0]-.1,o[3]+.13,.13),W.p(o[1]+.1,o[3]+.13,.13),.24,.09,sd)
# ================================================================ 本館
def main_exterior():
    b=K(11); F=FRONT; Lf=Fr((-3.4,0,0),(0,1,0),(-1,0,0)); Rt=Fr((10,0,0),(0,1,0),(1,0,0)); Bk=Fr((0,8,0),(1,0,0),(0,1,0)); X0,X1=-3.4,10.
    base_stones(b,F,X0-.1,X1+.1,seed=1,skip=[(-1.75,1.75)]); base_stones(b,Lf,0,8,seed=2); base_stones(b,Rt,0,8,seed=3); base_stones(b,Bk,X0-.1,X1+.1,seed=4)
    stones(b,-2.75,3.05,-2.2,-.0,0.,seed=3,size=(.6,.95),th=.45); stones(b,-1.9,2.2,-2.68,-2.21,-.16,seed=8,size=(.8,1.3),th=.32); stones(b,-1.8,1.8,.0,.32,.03,seed=9,size=(.8,1.2),th=.2)
    P1=[-3.3,-1.92,1.92,3.6,4.5,7.5,8.72,9.9]
    for u in P1: b.post(F,u,.08,3.2,.215,-.02); b.tenon(F,u,2.42,.08); b.tenon(F,u,2.99,.08)
    b.bh(F,X0-.12,X1+.12,2.42,.12,.12,.015,'wood_black',.01,.4,.004); b.bh(F,X0-.18,X1+.18,3.06,.20,.17,.0,'wood_black',.012,.4,.004)
    z0,z1=.46,2.36
    for i,(a,c) in enumerate(zip(P1,P1[1:])):
        a+=.108; c-=.108; n=max(1,round((c-a)/.95))
        for k in range(n): x,y=a+(c-a)*k/n,a+(c-a)*(k+1)/n; b.shoji(F,x,y,2.49,2.94,-.015,nx=max(3,round((y-x)/.14)),nzz=3)
        if i==1: continue
        if i!=4: b.bh(F,a,c,.40,.13,.16,-.0,'wood_black',.01); b.boards(F,a,c,.10,.34,-.03,'wood_dark',w=.15)
        if i in(0,2):
            for k in range(2): x=a+(c-a)*k/2; b.gdoor(F,x-(.02 if k else 0),x+(c-a)/2+(0 if k else .02),z0,z1,.02-.045*k,nx=2,nzz=5,koshi=.42)
        elif i==4: b.bh(F,a-.02,c+.02,.42,.09,.20,-.01,'wood_black',.01)
        else:
            n=2 if c-a>.9 else 1
            for k in range(n): x=a+(c-a)*k/n; b.gdoor(F,x,x+(c-a)/n+(.02 if n>1 and k==0 else 0),z0,z1,.03-.04*k,nx=2,nzz=5,koshi=.42); b.shoji(F,x,x+(c-a)/n,z0,z1,-.075,nx=3,nzz=7,koshi=.42,ext=False)
            if i==3: b.gdoor(F,a+.02,c,z0,z1,-.018,koshi=.42,nzz=5)
            if i==5: b.gdoor(F,a,a+.72,z0,z1,-.05,koshi=.42,nzz=5)
    for sg in(-1,1):   # 玄關格子戶
        x0,x1=(-1.81,-.93) if sg<0 else (.93,1.81); b.gdoor(F,x0,x1,.055,2.36,-.03,nx=1,nzz=3,koshi=.5,bars=9); b.gdoor(F,x0-sg*.05,x1-sg*.05,.055,2.36,-.075,nx=1,nzz=3,koshi=.5,bars=9)
    b.bh(F,-1.81,1.81,.035,.05,.16,-.05,'wood_black',.01)
    for sg in(-1,1): b.box((sg*1.885,.02,-.13),(.30,.38,.44),'stone_cut',.02)
    # ---- 下屋
    G=Slope((-4.0,-1.5),(1,0,0),(0,1,0),2.85,.29,1.5,lambda s:(0,14.6),sori=.035,seed=2,ridge=False)
    G.frame_under(b,1.42,.32,(.06,.08),back=.06); G.tiles(b,5); G.snow(b,T=.27,over=.14,notches=3,endR=lambda s:(.22,.22),du=.055,ds=.07,nd=(.12,.30),tf=lambda p:1-.64*ns((p.y+1.22)/.26)); G.icicles(b,per_m=7,Lm=.34)
    for ue in(0,14.6):
        for i in range(3): p,q=G.P(ue,1.5*i/3,-.13),G.P(ue,1.5*(i+1)/3+.004,-.13); b.beam(p,q,.045,.19,'wood_black',.01); b.beam(p+Z*.14,q+Z*.14,.11,.05,'kawara',.018)
    for u in[-3.3,-2.55,2.55,4.5,7.5,9.9]:
        b.lathe(F.p(u,-.02,1.2),[(0,0),(.20,0),(.205,.02),(.19,.09),(.165,.125),(.15,.135),(0,.135)],'stone_cut',28,wob=.05); footing(b,u,-1.2,.19); b.post(F,u,.11,2.66,.20,1.2)
        b.beam(F.p(u,2.80,1.42),F.p(u,2.90,-.05),.12,.15,'wood_black',.012)
        for sg in(-1,1): b.beam(F.p(u+sg*.09,2.38,1.2),F.p(u+sg*.36,2.63,1.2),.07,.08,'wood_black',.01)
    b.bh(F,-3.95,10.55,2.71,.15,.13,1.2,'wood_black',.012,.4,.005); b.bh(F,-2.75,2.75,2.50,.10,.06,1.2,'wood_black',.01,.4,.003)
    for u in(-3.3,-2.55,2.55,4.5): b.tenon(F,u,2.5,1.28)
    noren(b,F,0,3.4,2.70,.735,1.345)
    p=F.p(2.13,2.03,1.42); chochin(b,p,.25,.85,2.80,'宵雪',(.35,-1,0)); light('genkan_chochin','main',p,'chochin',.25)
    p=F.p(-2.10,2.10,1.38); lantern_box(b,p,.30,.46,2.80,roof=True); light('genkan_box','main',p,'hanging',.18)
    # ---- 濡縁
    deck(b,F,3.72,9.98,.42,.12,.86); b.bh(F,3.68,10.02,.345,.12,.07,.80,'wood_black',.01,.4,.003)
    for u in[3.8+i*.88 for i in range(8)]: b.bv(F,u,.03,.38,.09,.09,.76,'wood_black',.008); b.lathe(F.p(u,-.04,.76),[(0,0),(.14,0),(.135,.05),(.10,.075),(0,.08)],'stone_cut',16,wob=.1); footing(b,u,-.76,.13); b.beam(F.p(u,.36,0),F.p(u,.36,.8),.07,.08,'wood_black',.008)
    st=rock(41,(1.25,.62,.34),4,flat_top=.55,chips=10,mat_name='stone_cut'); st.location=(6.0,-1.28,.05); bpy.context.view_layer.update(); b.add_obj(st); bpy.data.objects.remove(st)
    rail_snow(b,F.p(3.75,.421,.80),F.p(9.95,.421,.80),.16,.035,70,1.1)
    for (xa,ya,xb,yb,ww,tt) in((-2.60,-2.05,-1.75,-2.06,.30,.055),(-2.62,-2.1,-2.60,-1.55,.26,.05),(2.25,-2.04,2.95,-2.06,.30,.055),(2.92,-2.1,2.90,-1.45,.28,.055),(-1.8,-2.55,-1.2,-2.56,.2,.04),(1.55,-2.55,2.1,-2.56,.2,.045)): z_=.0 if ya>-2.3 else -.16; rail_snow(b,(xa,ya,z_),(xb,yb,z_),ww,tt,int(abs(xa*ya)*10),.1)
    # 小物：木札、柴堆、竹箒、雪かき
    b.beam(F.p(-1.92,1.42,.112),F.p(-1.915,2.10,.112),.19,.028,'wood_light',.008,F.n,.3); b.text('宵雪庵',F.p(-1.918,1.76,.1275),.175,'sign_text',(0,-1,0),vertical=True)
    woodpile(b,-3.12,-2.28,-.42,.0,.62,9)
    b.tube([F.p(-2.10,.05,.62),F.p(-2.06,.9,.40),F.p(-2.03,1.55,.17)],.013,'bamboo_dry',12)
    for k in range(70): a=b.r.random()*6.28; q=b.r.random()**.5; b.tube([F.p(-2.075+math.cos(a)*.015,.55,.49+math.sin(a)*.015),F.p(-2.09+math.cos(a)*.05*q,.28,.56+math.sin(a)*.04*q),F.p(-2.10+math.cos(a)*.11*q+b.r.uniform(-.01,.01),.02+b.r.uniform(0,.05),.63+math.sin(a)*.07*q)],[.0022,.0016,.0008],'straw',4,caps=False,smooth=False)
    b.tube([F.p(-2.075,.5,.50),F.p(-2.076,.53,.49)],.022,'straw',12)
    b.tube([F.p(3.22,.42,.40),F.p(3.18,1.0,.29),F.p(3.14,1.52,.16)],.015,'wood_grey',12); b.grid(lambda a,c:F.p(3.23+(a-.5)*.34,.02+.42*c,.50-.10*c-.05*math.cos((a-.5)*3.1)),14,8,'wood_grey',(.34,.42),double=.012); b.tube([F.p(3.06,1.52,.16),F.p(3.22,1.52,.16)],.014,'wood_grey',10,smooth=False)
    # ---- 二樓：地板、迴廊、窗
    for i in range(16): u=-3.35+i*.89; b.beam(F.p(u,3.19,-.3),F.p(u,3.19,1.07),.10,.13,'wood_black',.01)
    deck(b,F,X0-.12,X1+.12,3.3,.05,.98); b.bh(F,X0-.2,X1+.2,3.235,.13,.09,.97,'wood_black',.012,.4,.004); b.bh(F,X0-.1,X1+.1,3.20,.20,.16,.0,'wood_black',.01)
    b.railing(F,X0-.02,X1+.02,3.3,.86,.89,.93)
    rail_snow(b,F.p(X0-.1,4.193,.93),F.p(X1+.1,4.193,.93),.095,.055,1); rail_snow(b,F.p(X0-.1,3.45,.94),F.p(X1+.1,3.45,.94),.07,.035,2,.7)
    P2=[-3.3,-1.65,0,1.65,3.3,4.95,6.6,8.25,9.9]
    for u in P2: b.post(F,u,3.3,6.0,.19,-.02); b.tenon(F,u,5.36,.07)
    for i in range(0,9,2): b.post(F,P2[i],3.28,5.3,.15,.90); b.beam(F.p(P2[i],5.24,1.2),F.p(P2[i],5.24,-.05),.10,.13,'wood_black',.01); [b.beam(F.p(P2[i]+s*.07,5.0,.9),F.p(P2[i]+s*.32,5.26,.9),.06,.07,'wood_black',.008) for s in(-1,1)]
    b.bh(F,X0-.62,X1+.62,5.355,.14,.13,.90,'wood_black',.012,.4,.006)
    b.bh(F,X0-.15,X1+.15,5.36,.12,.12,.015,'wood_black',.01,.4,.004); b.bh(F,X0-.15,X1+.15,3.74,.10,.11,.015,'wood_black',.01,.4,.003); b.bh(F,X0-.3,X1+.3,5.93,.20,.17,-.0,'wood_black',.012)
    modes=['c','l','c','a','r','c','l','c']
    for i,(a,c) in enumerate(zip(P2,P2[1:])):
        a+=.095; c-=.095; w0=a+(.0 if i%2 else .19); w1=c-(.19 if i%2 else 0)
        b.boards(F,a,c,3.3,3.70,-.02,'wood_dark',w=.15)
        if w0>a+.05: b.boards(F,a,w0-.05,3.78,5.31,-.02,'wood_dark',w=.09)
        if w1<c-.05: b.boards(F,w1+.05,c,3.78,5.31,-.02,'wood_dark',w=.09)
        window2f(b,F,w0+.05,w1-.05,3.86,5.24,modes[i],-.02,nx=4,nzz=6); b.boards(F,a,c,5.42,5.85,-.03,'wood_dark',horiz=True,w=.145)
        rail_snow(b,F.p(w0,3.862,.065),F.p(w1,3.862,.065),.06,.022,i+20)
    for k,(a,c) in enumerate([(-3.3,0),(0,3.3),(3.3,6.6),(6.6,9.9)]): room2f(b,F,a+.02,c-.02,3.34,5.66,2.05,k+1,'main',kind=k)
    # ---- 大屋頂
    A=Slope((-4.1,-1.8),(1,0,0),(0,1,0),5.2,2.8/5.8,5.8,lambda s:(0,14.8),seed=1); B=Slope((-4.1,9.8),(1,0,0),(0,-1,0),5.2,2.8/5.8,5.8,lambda s:(0,14.8),seed=5)
    for q in(A,B):
        q.frame_under(b,1.8,.30); q.tiles(b,5); q.snow(b,T=.38,over=.20,notches=3,du=.06,ds=.08); q.icicles(b,per_m=7,Lm=.5)
        gable_overhang(b,q,.7,0,1.7,(.9,2.3,3.6,4.9)); gable_overhang(b,q,14.1,14.8,1.7,(.9,2.3,3.6,4.9))
    b.beam((-4.0,4,7.62),(10.6,4,7.62),.18,.22,'wood_black',.014); b.beam((-4.05,4,8.0),(10.65,4,8.0),.24,.18,'kawara',.03)
    for x,n in((-4.14,(-1,0,0)),(10.74,(1,0,0))): gegyo(b,(x,4,7.42),n,.46,.6)
    # ---- 山牆與背面
    zt=lambda y:5.2+(min(y,8-y)+1.8)*2.8/5.8-.22
    op_r=[(.1,1.4,.45,2.36),(5.9,7.3,1.15,2.25),(.45,1.75,3.95,5.15),(3.2,4.8,3.95,5.15),(5.7,7.1,3.95,5.15)]
    for W,ops,sd in((Rt,op_r,1),(Lf,[(5.2,6.6,1.15,2.25),(5.0,6.4,3.95,5.15)],2)):
        for z0_,z1_ in((.10,2.99),(3.13,7.8)): b.boards(W,.02,7.98,z0_,z1_,-.03,'wood_dark',grow(ops),w=.17,ztop=zt if z0_>3 else None,batten=[1.0] if z0_<1 else [])
        for u in(.0,1.55,3.0,4.95,6.4,8.0):
            if sd==2 and u==6.4: u=6.8
            b.post(W,u if sd==2 or u!=6.4 else 7.45,.08,3.15,.20,-.02); b.post(W,{1.55:2.0,4.95:5.35,6.4:7.3}.get(u,u),3.15,min(zt(u)+.05,7.6),.18,-.02); b.tenon(W,u,3.07,.08)
        for z in(3.07,5.36,2.47): b.bh(W,-.2,8.2,z,.2 if z>3 and z<4 else .12,.15,.0,'wood_black',.012)
        for u in(2.5,4,5.5): b.post(W,u,5.4,zt(u)+.05,.16,.0)
        b.bh(W,1.0,7.0,6.35,.18,.16,.02,'wood_black',.012); b.bh(W,2.6,5.4,7.05,.15,.15,.02,'wood_black',.012)
        for u in[3.2+.1*i for i in range(17)]: b.bv(W,u,6.46,6.94,.03,.035,.04,'wood_black',.004,0)
        for o in ops:
            if o[2]<.5: b.frame(W,o[0],o[1],o[2],o[3],.0,.08,.13); b.gdoor(W,o[1],o[1]+.72,.46,2.34,.06,koshi=.42,nzz=5); b.bh(W,1.35,2.2,2.44,.05,.08,.07,'wood_black',.006); continue
            backwin(b,W,o,int(o[0]*10)+sd); 
            if not(o[2]>3 and o[0]<2) and not(sd==2 and o[2]<3): b.panel(Fr(W.p(0,0,-.5),W.a,W.n),o[0]-.3,o[1]+.3,o[2]-.3,o[3]+.3,0,'plaster')
    ob=[(-2.4,-.4,1.15,2.25),(1.9,3.2,1.15,2.25),(5.05,6.45,1.15,2.25),(8.5,9.6,1.4,2.2),(-2.9,-1.9,3.95,5.15),(.2,1.45,3.95,5.15),(3.5,4.75,3.95,5.15),(6.8,8.05,3.95,5.15)]
    b.boards(Bk,X0,X1,.10,2.99,-.03,'wood_dark',grow(ob),w=.18,batten=[.95]); b.boards(Bk,X0,X1,3.13,5.95,-.03,'wood_dark',grow(ob),w=.18,batten=[3.8])
    for u in P2:
        if u!=-1.65: b.post(Bk,u if u!=8.25 else 8.27,.08,3.15,.20,-.02)
        b.post(Bk,u,3.1,6.0,.19,-.02); b.tenon(Bk,u,3.07,.08)
    for z,h in((2.45,.12),(3.07,.2),(5.36,.12),(5.93,.2)): b.bh(Bk,X0-.2,X1+.2,z,h,.15,.0,'wood_black',.012)
    for o in ob:
        backwin(b,Bk,o,int(o[0]*10)+90)
        if o[2]>3: b.panel(Fr(Bk.p(0,0,-.5),Bk.a,Bk.n),o[0]-.3,o[1]+.3,o[2]-.3,o[3]+.3,0,'plaster')
    for i in range(0,9,2): b.beam(Bk.p(P2[i],5.24,1.2),Bk.p(P2[i],5.24,-.05),.10,.13,'wood_black',.01); b.beam(Bk.p(P2[i],4.75,.06),Bk.p(P2[i],5.2,.75),.09,.1,'wood_black',.01)
    b.bh(Bk,X0-.62,X1+.62,5.355,.14,.13,.90,'wood_black',.012,.4,.006)
    return b
# ================================================================ 別館
def wing_exterior():
    b=K(23); F=FRONT; Lf=Fr((0,0,0),(0,1,0),(-1,0,0)); L2=Fr((.9,0,0),(0,1,0),(-1,0,0)); Bk=Fr((0,7,0),(1,0,0),(0,1,0)); XB=9.7
    base_stones(b,F,-.1,5.8,seed=11); base_stones(b,Lf,0,7,seed=12); base_stones(b,Bk,-.1,XB,seed=13)
    P1=[.1,1.45,2.85,4.25,5.6]
    for u in P1: b.post(F,u,.08,3.05,.19,-.02); b.tenon(F,u,2.42,.07)
    b.bh(F,-.25,5.8,2.42,.11,.12,.015,'wood_black',.01); b.bh(F,-.3,5.8,2.98,.18,.16,.0,'wood_black',.012)
    for i,(a,c) in enumerate(zip(P1,P1[1:])):
        a+=.095; c-=.095; b.bh(F,a,c,.40,.13,.16,0,'wood_black',.01); b.boards(F,a,c,.10,.34,-.03,'wood_dark',w=.15)
        for k in range(2): x=a+(c-a)*k/2; b.gdoor(F,x-(.02 if k else 0),x+(c-a)/2+(0 if k else .02),.46,2.36,.02-.045*k,nx=2,nzz=5,koshi=.42)
        for k in range(2): b.shoji(F,a+(c-a)*k/2,a+(c-a)*(k+1)/2,2.48,2.88,-.015,4,3)
    room2f(b,F,.12,2.83,.46,2.92,2.0,31,'wing',kind=1); room2f(b,F,2.87,5.55,.46,2.92,2.0,32,'wing',kind=0)
    PL=[.0,1.75,3.5,5.25,7.]; opl=[(.35,1.45,1.05,2.3),(2.1,3.2,1.05,2.3),(3.9,4.9,1.05,2.3)]
    b.boards(Lf,.02,6.98,.10,2.95,-.03,'wood_dark',grow(opl),w=.17,batten=[.9])
    for u in PL: b.post(Lf,u,.08,3.2,.19,-.02); b.tenon(Lf,u,2.98,.07)
    b.bh(Lf,-.25,7.2,2.98,.18,.16,0,'wood_black',.012); b.bh(Lf,-.2,7.2,2.42,.11,.13,0,'wood_black',.01)
    for o in opl: backwin(b,Lf,o,int(o[0]*10)); b.panel(Fr(Lf.p(0,0,-.09),Lf.a,Lf.n),o[0]-.05,o[1]+.05,o[2]-.05,o[3]+.05,0,'plaster')
    G1=Slope((-1.4,-1.4),(1,0,0),(0,1,0),2.7,.3,1.4,lambda s:(max(s,-.3),7.35),sori=.04,seed=21,ridge=False); G2=Slope((-1.4,-1.4),(0,1,0),(1,0,0),2.7,.3,2.3,lambda s:(min(max(s,-.3),1.4),8.9),sori=.04,seed=22,ridge=False)
    TW=lambda p:1-.64*ns(min(p.x+.28,p.y+1.16)/.26)
    G1.frame_under(b,1.36,.32,(.055,.075),back=.04); G2.frame_under(b,1.36,.32,(.055,.075),back=.9)
    G1.tiles(b,4); G2.tiles(b,5); G1.snow(b,T=.26,over=.13,notches=2,endR=lambda s:(0,.2),lock=(True,False),nd=(.1,.3),tf=TW); G2.snow(b,T=.26,over=.13,notches=3,endR=lambda s:(0,.22),lock=(True,False),nd=(.1,.4),tf=TW); G1.icicles(b,6,.32); G2.icicles(b,6,.32)
    b.beam((-1.36,-1.36,2.6),(0.05,.05,3.0),.12,.15,'wood_black',.012)
    for u in(-.95,1.45,4.25): b.lathe((u,-1.1,-.02),[(0,0),(.18,0),(.18,.03),(.15,.11),(0,.12)],'stone_cut',24,wob=.05); footing(b,u,-1.1); b.post(F,u,.09,2.56,.17,1.1); b.beam(F.p(u,2.66,1.3),F.p(u,2.78,-.05),.11,.13,'wood_black',.01)
    for u in(1.75,3.5,5.25,6.9): b.lathe((-.95,u,-.02),[(0,0),(.18,0),(.18,.03),(.15,.11),(0,.12)],'stone_cut',24,wob=.05); footing(b,-.95,u); b.post(Lf,u,.09,2.56,.17,.95); b.beam(Lf.p(u,2.66,1.2),Lf.p(u,2.78,-.05),.11,.13,'wood_black',.01)
    b.bh(F,-1.3,5.85,2.61,.14,.12,1.1,'wood_black',.012,.4,.005); b.bh(Lf,-1.3,7.4,2.61,.14,.12,.95,'wood_black',.012,.4,.005)
    deck(b,F,.0,5.75,3.3,.05,.9); deck(b,L2,-.9,7.0,3.3,.05,.9); b.bh(F,-.06,5.75,3.235,.13,.09,.89,'wood_black',.012); b.bh(L2,-.95,7.05,3.235,.13,.09,.89,'wood_black',.012)
    for i in range(7): b.beam(F.p(.2+i*.88,3.17,-.2),F.p(.2+i*.88,3.17,.99),.09,.11,'wood_black',.01)
    for i in range(8): b.beam(L2.p(.1+i*.95,3.17,-.2),L2.p(.1+i*.95,3.17,.99),.09,.11,'wood_black',.01)
    b.railing(F,.05,5.7,3.3,.86,.9,.85,ends=(.16,.02)); b.railing(L2,-.85,6.95,3.3,.86,.9,.85,ends=(.16,.1))
    rail_snow(b,F.p(-.1,4.193,.85),F.p(5.7,4.193,.85),.095,.055,31); rail_snow(b,L2.p(-.95,4.193,.85),L2.p(7.0,4.193,.85),.095,.055,32)
    P2=[1.0,2.15,3.3,4.45,5.6]
    for u in P2: b.post(F,u,3.3,6.95,.18,-.02); b.tenon(F,u,5.6,.07)
    for u in(.06,2.15,4.45): b.post(F,u,3.28,6.25,.14,.82); b.beam(F.p(u,6.2,1.1),F.p(u,6.2,-.05),.1,.12,'wood_black',.01)
    b.bh(F,-.1,5.9,6.27,.13,.12,.82,'wood_black',.012,.4,.005); b.bh(L2,-.9,8.2,6.27,.13,.12,.82,'wood_black',.012,.4,.005)
    for z,h in((3.74,.1),(5.6,.12),(6.75,.2)): b.bh(F,.75,5.8,z,h,.14,.0,'wood_black',.01); b.bh(L2,-.15,7.15,z,h,.14,.0,'wood_black',.01)
    for i,(a,c) in enumerate(zip(P2,P2[1:])):
        a+=.09; c-=.09; b.boards(F,a,c,3.3,3.7,-.02,'wood_dark',w=.14); window2f(b,F,a+.055,c-.055,3.86,5.48,['c','r','c','l'][i],-.02,nx=3,nzz=7); b.boards(F,a,c,5.66,6.7,-.03,'wood_dark',horiz=True,w=.15)
    room2f(b,F,1.0,3.28,3.34,5.75,2.0,41,'wing',kind=0); room2f(b,F,3.32,5.6,3.34,5.75,2.0,42,'wing',kind=1)
    PL2=[.0,1.4,2.8,4.2,5.6,7.0]
    for u in PL2: b.post(L2,u,3.3,7.0,.18,-.02); b.tenon(L2,u,5.6,.07)
    for u in(2.8,5.6): b.post(L2,u,3.28,6.25,.14,.82); b.beam(L2.p(u,6.2,1.05),L2.p(u,6.2,-.05),.1,.12,'wood_black',.01)
    for i,(a,c) in enumerate(zip(PL2,PL2[1:])):
        a+=.09; c-=.09; b.boards(L2,a,c,3.3,3.7,-.02,'wood_dark',w=.14); b.boards(L2,a,c,5.66,7.0,-.03,'wood_dark',horiz=True,w=.15)
        if i in(1,3): b.boards(L2,a,c,3.78,5.55,-.02,'wood_dark',w=.15)
        else: window2f(b,L2,a+.055,c-.055,3.86,5.48,'c',-.02,nx=4,nzz=7); b.panel(Fr(L2.p(0,0,-.09),L2.a,L2.n),a-.05,c+.05,3.7,5.6,0,'plaster')
    ob=[(.6,2.0,1.1,2.2),(3.45,5.0,1.1,2.2),(6.,7.3,1.1,2.2),(1.4,2.95,3.95,5.3),(3.55,5.1,3.95,5.3),(5.8,7.3,3.95,5.3)]
    b.boards(Bk,.0,XB,.10,3.2,-.03,'wood_dark',grow(ob),w=.18,batten=[.9]); b.boards(Bk,.9,XB,3.2,6.9,-.03,'wood_dark',grow(ob),w=.18,batten=[3.8,5.8])
    for u in(.05,3.2,5.45,7.6,9.65): b.post(Bk,u,.08,3.2,.2,-.02)
    for u in(1.0,3.25,5.45,7.6,9.65): b.post(Bk,u,3.1,7.0,.19,-.02); b.tenon(Bk,u,3.07,.08)
    for z,h in((2.45,.12),(3.07,.2),(5.6,.12),(6.75,.2)): b.bh(Bk,-.2 if z<3.5 else .7,XB+.15,z,h,.15,0,'wood_black',.012)
    for o in ob: backwin(b,Bk,o,int(o[0]*10)+60); b.panel(Fr(Bk.p(0,0,-.5),Bk.a,Bk.n),o[0]-.3,o[1]+.3,o[2]-.3,o[3]+.3,0,'plaster')
    # ---- 入母屋屋頂
    T=3.5/5.8; c1=lambda s:min(max(s,-.4),1.6)
    fr=Slope((-.2,-1.5),(1,0,0),(0,1,0),6.1,T,2.3,lambda s:(max(s,-.4),11.6-max(s,-.4)),seed=31,ridge=False,Sr=5.8); bk=Slope((-.2,8.5),(1,0,0),(0,-1,0),6.1,T,2.3,lambda s:(max(s,-.4),11.6-max(s,-.4)),seed=32,ridge=False,Sr=5.8)
    le=Slope((-.2,-1.5),(0,1,0),(1,0,0),6.1,T,5.8,lambda s:(c1(s),10-c1(s)),seed=33); ri=Slope((11.4,-1.5),(0,1,0),(-1,0,0),6.1,T,5.8,lambda s:(c1(s),10-c1(s)),seed=34)
    for q in(fr,bk): q.frame_under(b,1.45,.3,back=.1); q.tiles(b,5); q.snow(b,T=.38,over=.19,notches=3,endR=lambda s:(0,0),lock=(True,True),du=.075); q.icicles(b,6,.5)
    for q in(le,ri):
        q.frame_under(b,1.1 if q is le else 1.5,.3,back=.1); q.tiles(b,5); q.snow(b,T=.38,over=.19,notches=3,endR=lambda s:(.3*ns((s-1.6)/.35),)*2,lock=(True,True),du=.075); q.icicles(b,6,.5)
    for (x,y,dx,dy) in((-.2,-1.5,1,1),(-.2,8.5,1,-1),(11.4,-1.5,-1,1),(11.4,8.5,-1,-1)):
        b.beam((x+dx*.06,y+dy*.06,le.zf(.06)-.17),(x+dx*1.7,y+dy*1.7,le.zf(1.7)-.17),.12,.16,'wood_black',.012); b.beam((x-dx*.02,y-dy*.02,le.zf(0)-.03),(x+dx*1.6,y+dy*1.6,le.zf(1.6)+.02),.16,.12,'kawara',.03)
    zg=lambda x:9.6-abs(x-5.6)*T-.2
    for y0,yw,n in((.1,.85,-1),(6.9,6.15,1)):
        W=Fr((0,yw,0),(1,0,0),(0,n,0))
        b.panel(W,1.7,9.5,7.2,9.5,-.03,'plaster_white',ztop=zg)
        b.boards(W,1.9,9.3,7.15,7.62,-.01,'wood_dark',ztop=zg,w=.16)
        for z,h,x0 in((7.66,.2,2.5),(8.42,.17,3.75)): b.bh(W,x0,11.2-x0,z,h,.16,.03,'wood_black',.014)
        for u in(5.6,4.5,6.7,3.4,7.8): b.bv(W,u,7.6,zg(u)-.02,.16,.13,.02,'wood_black',.012)
        for i in range(-11,12):
            if i%11: b.bv(W,5.6+i*.1,7.76,8.34,.032,.04,.05,'wood_black',.004,0)
        for z in(7.9,8.05,8.2): b.bh(W,4.5,6.7,z,.03,.03,.045,'wood_black',.004)
        for q in(le,ri): gable_overhang(b,q,yw+1.5,y0+1.5,1.62,(2.6,4.1))
        gegyo(b,(5.6,y0+n*.05,8.98),(0,n,0),.62,.8); b.beam((5.6,yw,9.28),(5.6,y0-n*.02,9.28),.18,.22,'wood_black',.014)
    b.beam((5.6,.02,9.6),(5.6,6.98,9.6),.26,.2,'kawara',.03)
    return b
VIEWS={'main':[('hero',(8.78,-9.2,1.45),(-2.0,-1.9,2.75),31),('left',(-9,-9,1.5),(1,0,3.2),30),('eave',(2.8,-5.2,1.5),(-.2,-.6,3.6),30),('genkan',(3.6,-6.2,1.5),(.0,-.6,1.75),36),('noren',(1.1,-4.2,1.6),(.7,-1.2,2.15),32),('props',(-1.2,-3.0,1.2),(-2.7,-.2,.9),32),('roof',(5.5,-6.5,5.9),(3.8,-1.6,5.3),40),('back',(14,16,6),(4,6,3.5),36),('right',(17,-3,2.2),(9.5,3.5,3.4),34)],
 'wing':[('hero',(11.76,-14.6,1.45),(2.6,0,5.2),40),('gable',(3.,-9,4.5),(5.2,0,7.8),40),('back',(-6,17,7),(4,6,4),38),('near',(2.,-7.5,1.6),(2.2,0,3.6),30)]}
def shots(w,sel,suffix=''):
    W=(1,.62,.3); li=[(tuple(l['p']),45 if l['kind']!='window' else 60,W,.1) for l in LIGHTS]+([((0,2.5,2.2),160,W,.2),((6,.8,2.3),90,W,.2),((-2.6,1.,2.),60,W,.2),((2.7,1.,2.),60,W,.2)] if w=='main' else [])
    for n,c,t,L in VIEWS[w]:
        if sel and n not in sel: continue
        with quiet(): preview(f'shots/models/ryokan_{w}_{n}{suffix}.jpg',c,t,L,(1000,760),32,'night',li,exposure=.6,ground=-.45)
        print('shot',w,n,time.strftime('%H:%M:%S'),flush=True)
def save_lights(tag,L):
    pth=ROOT+'/public/data/lights_ryokan.json'; old=json.load(open(pth,encoding='utf8')) if os.path.exists(pth) else []
    json.dump([l for l in old if l.get('src')!=tag]+[dict(l,src=tag) for l in L],open(pth,'w',encoding='utf8'),ensure_ascii=False,indent=0)
if __name__=='__main__':
    args=sys.argv[1:]; which=[a for a in args if a in('main','wing')] or ['main','wing']; sel=[a[2:] for a in args if a.startswith('+:')]
    for w in which:
        t0=time.time(); reset(); LIGHTS.clear(); b=main_exterior() if w=='main' else wing_exterior(); print(w,'geo',round(time.time()-t0,1),{k:len(v['f']) for k,v in b.d.items()},flush=True)
        export_q(w,b.build(w)); save_lights(w,LIGHTS)
        if '--shots' in args: shots(w,sel)
