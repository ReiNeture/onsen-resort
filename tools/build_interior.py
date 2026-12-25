"""旅館室內：interior.glb（main 的本地座標；Z 上、Y 往室內）。用法：python tools/build_interior.py [--shots] [+:鏡頭]"""
import sys,os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from onsen import *
from ryokan_kit import *
import build_ryokan as BR
class K(K):
    """室內用：近看的圓形器物側影補點、圓周至少 48 段；粗圓管至少 28 段"""
    def lathe(s,c,prof,m,seg=48,*a,**k):
        r=max(p[0] for p in prof)
        if r>=.028 and m not in('ember','charcoal'): prof=smooth_prof(prof,11. if r>.09 else 20.,r>.07); seg=max(seg,64 if r>.12 else 48)
        elif r>=.012 and m not in('ember','charcoal'): seg=max(seg,20)
        MB.lathe(s,c,prof,m,seg,*a,**k)
    def tube(s,pts,rad,m,seg=14,*a,**k):
        r=max(rad) if hasattr(rad,'__len__') else rad; super().tube(pts,rad,m,seg if m in('charcoal','ember') else max(seg,36 if r>.05 else 28 if r>.022 else 0),*a,**k)
LI=[]
def light(name,p,kind,size): LI.append(dict(name=name,frame='main',p=[round(float(x),3) for x in p],kind=kind,size=size))
FZ=.45; b=K(77); R=random.Random(4)
X=Vector((1,0,0)); Y=Vector((0,1,0))
# ------------------------------------------------ 殼
RF=random.Random(20)
def floor(x0,x1,y0,y1,along='x',w=.18,hole=None,m='wood_floor'):
    """一片片地板：板長錯落、2 mm 縫、3 mm 倒角、每片 UV 起點與方向不同；木紋放大到一片只有兩三道深紋，板與板才分得開"""
    a0,a1,c0,c1=(x0,x1,y0,y1) if along=='x' else (y0,y1,x0,x1); n=max(1,round((c1-c0)/w)); ww=(c1-c0)/n; prev=[]; h=None
    if hole: h=hole if along=='x' else (hole[2],hole[3],hole[0],hole[1])
    for i in range(n):
        c=c0+ww*(i+.5); old=[a0]; a=a0+R.uniform(1.2,3.2)      # 舊版的亂數用量照樣消耗，後面小物的位置才不會變
        while a<a1-.6: old.append(a); a+=R.uniform(2.,3.6)
        old.append(a1)
        for p,q in zip(old,old[1:]):
            for _ in ([s for s in((p,min(q,h[0])),(max(p,h[1]),q)) if s[1]-s[0]>.02] if h and h[2]<c<h[3] else [0]): R.uniform(0,1)
        cuts=[a0]; a=a0+RF.uniform(.5,2.3)
        while a<a1-.45:
            if all(abs(a-q)>.28 for q in prev): cuts.append(a); a+=RF.uniform(1.0,2.5)
            else: a+=.11
        cuts.append(a1); prev=cuts[1:-1]
        for p,q in zip(cuts,cuts[1:]):
            segs=[(p,q)]
            if h and h[2]<c<h[3]: segs=[s for s in((p,min(q,h[0])),(max(p,h[1]),q)) if s[1]-s[0]>.02]
            for s0,s1 in segs:
                z=FZ-.014+RF.uniform(-.0007,.0007); P=lambda t:(t,c,z) if along=='x' else (c,t,z); e0,e1=P(s0+.001),P(s1-.001); o=len(b._b(m)['uv'])
                if RF.random()<.5: e0,e1=e1,e0
                b.beam(e0,e1,ww-.002,.028,m,.003,seg=0,roll=RF.uniform(-.0045,.0045)); U=b.d[m]['uv']; ku,kv,du,dv=RF.uniform(.5,.7),RF.uniform(.36,.5),RF.random()*5,RF.random()*5; U[o:]=[(u*ku+du,v*kv+dv) for u,v in U[o:]]
    # 縫底：深色襯板，避免從縫看到地形
    for p0,p1,q0,q1 in([(a0,a1,c0,c1)] if not h else [(a0,h[0],c0,c1),(h[1],a1,c0,c1),(h[0],h[1],c0,h[2]),(h[0],h[1],h[3],c1)]):
        if p1-p0>.01 and q1-q0>.01: b.grid((lambda u,v:(p0+(p1-p0)*u,q0+(q1-q0)*v,FZ-.021)) if along=='x' else (lambda u,v:(q0+(q1-q0)*u,p0+(p1-p0)*v,FZ-.021)),1,1,'wood_black',(1,1))
def ceil(x0,x1,y0,y1,z,batten='y',m='wood_light',bm='wood_mid',sp=.455,bw=.03,w=.303):
    if batten=='y': n=round((y1-y0)/w); [b.beam((x0,y0+(y1-y0)*(i+.5)/n,z+.012+R.uniform(0,.002)),(x1,y0+(y1-y0)*(i+.5)/n,z+.012),(y1-y0)/n-.002,.012,m,.002,seg=.4) for i in range(n)]
    else: n=round((x1-x0)/w); [b.beam((x0+(x1-x0)*(i+.5)/n,y0,z+.012+R.uniform(0,.002)),(x0+(x1-x0)*(i+.5)/n,y1,z+.012),(x1-x0)/n-.002,.012,m,.002,seg=.4) for i in range(n)]
    if batten=='y': k=round((x1-x0)/sp); [b.beam((x0+(x1-x0)*i/k,y0,z-.012),(x0+(x1-x0)*i/k,y1,z-.012),bw,.034,bm,.005,seg=.4,warp=.001) for i in range(1,k)]
    else: k=round((y1-y0)/sp); [b.beam((x0,y0+(y1-y0)*i/k,z-.012),(x1,y0+(y1-y0)*i/k,z-.012),bw,.034,bm,.005,seg=.4,warp=.001) for i in range(1,k)]
    for p,q in(((x0,y0+.02),(x1,y0+.02)),((x0,y1-.02),(x1,y1-.02)),((x0+.02,y0),(x0+.02,y1)),((x1-.02,y0),(x1-.02,y1))): b.beam((*p,z-.02),(*q,z-.02),.045,.06,bm,.006,seg=.4)
def iw(F,u0,u1,op=(),z0=FZ,z1=2.97,m='plaster',posts=(),nag=2.32,pm='wood_mid',pw=.12,hab=True):
    b.panel(F,u0,u1,z0,z1,0,m,op,cell=.35)
    for u in posts: b.bv(F,u,z0,z1,pw,.05,.012,pm,.007,.4,.001)
    def cut(z):
        c=[(u0,u1)]
        for a,q,zz0,zz1 in op:
            if zz0<z<zz1: c=[r for x,y in c for r in((x,min(y,a)),(max(x,q),y)) if r[1]-r[0]>.03]
        return c
    if nag: [b.bh(F,x,y,nag,.105,.024,.03,pm,.005) for x,y in cut(nag)]
    if hab: [b.bh(F,x,y,z0+.035,.07,.014,.006,pm,.003) for x,y in cut(z0+.03)]
# 土間
stones(b,-1.8,1.8,.33,2.0,.05,seed=5,size=(.5,.85),th=.2,joint=.01)
b.beam((-1.86,2.16,.36),(1.86,2.16,.36),.13,.19,'wood_dark',.014,seg=.4)                       # 上框
b.beam((-1.5,1.86,.215),(1.5,1.86,.215),.36,.05,'wood_dark',.012,seg=.4); [b.box((x,1.9,.12),(.09,.3,.15),'wood_dark',.01) for x in(-1.35,0,1.35)]   # 式台
b.boards(Fr((0,2.10,0),X,-Y),-1.8,1.8,.05,.28,-.01,'wood_dark',w=.3,t=.015)
for sx in(-1,1):
    b.beam((sx*1.845,.12,.40),(sx*1.845,2.2,.40),.09,.11,'wood_dark',.012,seg=.4); b.boards(Fr((sx*1.81,0,0),Y,-X*sx),.12,2.1,.05,.36,0,'wood_dark',w=.24,t=.015)
floor(-3.33,-1.88,.12,3.97); floor(1.88,3.56,.12,2.2); floor(-1.88,3.56,2.21,3.97); floor(-3.33,1.56,3.97,7.93,'y',hole=(-1.52,-.28,5.38,6.62)); floor(3.58,9.95,.12,1.47)
WL=Fr((-3.33,0,0),Y,X); WB=Fr((0,7.93,0),X,-Y)
iw(WL,.1,3.95,posts=(1.55,3.0),m='plaster'); iw(WL,4.02,7.93,[(5.14,6.66,1.09,2.31)],posts=(4.1,7.85),pm='wood_black',pw=.16,nag=2.42); iw(WB,-3.33,1.57,[(-2.46,-.34,1.09,2.31)],posts=(-3.25,0,1.5),pm='wood_black',pw=.16,nag=2.42)
W1a=Fr((0,3.93,0),X,-Y); W1b=Fr((0,4.05,0),X,Y); op1=[(-.95,1.45,.4,2.36)]
iw(W1a,-3.33,3.56,op1,posts=(-3.2,-1.05,1.55,3.48)); iw(W1b,-3.33,1.57,op1,posts=(),pm='wood_black',nag=None)
for x in(-1.0,1.5): b.beam((x,3.99,FZ),(x,3.99,2.97),.15,.19,'wood_black',.012,warp=.004)
b.beam((-1.2,3.99,2.44),(1.7,3.99,2.44),.17,.20,'wood_black',.014,seg=.4,warp=.008); b.beam((-1.,3.99,FZ-.01),(1.5,3.99,FZ-.01),.17,.03,'wood_dark',.006)
iw(Fr((1.57,0,0),Y,-X),4.05,7.93,posts=(4.1,6.0,7.85),pm='wood_black',pw=.16,nag=2.42)
# x=3.6 隔牆（襖口 d2.4~4.0）
op4=[(2.4,3.96,.4,2.25)]; iw(Fr((3.55,0,0),Y,-X),.1,3.95,op4,posts=(.2,1.5,2.33)); iw(Fr((3.65,0,0),Y,X),1.55,5.14,op4,posts=(1.6,2.33,4.03,5.08)); iw(Fr((3.65,0,0),Y,X),.1,1.45,posts=(.2,))
for y in(2.35,4.01): b.beam((3.6,y,FZ),(3.6,y,2.32),.11,.12,'wood_mid',.008)
b.beam((3.6,2.3,2.285),(3.6,4.06,2.285),.12,.065,'wood_mid',.006); b.beam((3.6,2.4,FZ-.006),(3.6,3.96,FZ-.006),.12,.02,'wood_mid',.004)
# 和室後牆 y=5.14
WT=Fr((0,5.09,0),X,-Y); iw(WT,3.65,8.15,[(3.75,8.05,.4,2.25),(3.75,8.05,2.42,2.80)],posts=(3.7,8.1)); b.bh(WT,3.65,8.15,2.28,.06,.1,-.03,'wood_mid',.005); b.panel(WT,3.7,8.1,.44,2.85,-.14,'wood_dark')
# 廣緣/和室之間 d=1.5
for x in(3.68,8.12): b.beam((x,1.5,FZ),(x,1.5,2.97),.12,.12,'wood_mid',.008)
b.beam((3.6,1.5,2.285),(8.2,1.5,2.285),.13,.065,'wood_mid',.006,seg=.4); b.beam((3.6,1.5,FZ-.012),(8.2,1.5,FZ-.012),.13,.026,'wood_mid',.005,seg=.4)
for sgn in(-1,1): b.beam((3.6,1.5+sgn*.072,2.36),(8.2,1.5+sgn*.072,2.36),.024,.10,'wood_mid',.005,seg=.4)
b.beam((3.6,1.5,2.84),(8.2,1.5,2.84),.12,.05,'wood_mid',.005,seg=.4)
for n in(-1,1): b.panel(Fr((0,1.5+n*.03,0),X,Y*n),3.65,8.15,2.865,2.97,0,'plaster')
SH=Fr((0,1.5,0),X,-Y)
# 外溝 d=1.475：固定障子左右各一片；內溝 d=1.505~1.545（4 cm）留空給 shoji_slide.glb
for x in(3.745,7.18): b.shoji(SH,x,x+.88,FZ+.005,2.25,.025,4,7,.36,ext=False)
b.beam((3.74,1.4975,.4515),(8.06,1.4975,.4515),.007,.004,'wood_mid',.001,seg=.4)
def slide_leaf():
    """自動障子單片：寬1.42、高1.798、厚3cm；原點=底邊中心，紙在 -Y、木格在 +Y"""
    t=K(5); H=1.798; t.shoji(FRONT,-.71,.71,0,H,0,7,7,.36,ext=False)
    for sx in(-1,1):
        for sy in(-1,1):   # 引手：竪框兩面的凹槽（深色底 + 木緣）
            u=sx*.693; o=sy*.0148; t.beam((u,o,.80),(u,o,.90),.016,.0012,'lacquer_black',.0003,(0,1,0),0); [t.beam((u+q*.0095,o+sy*.0006,.795),(u+q*.0095,o+sy*.0006,.905),.003,.002,'wood_mid',.0006,(0,1,0),0) for q in(-1,1)]; [t.beam((u-.011,o+sy*.0006,z),(u+.011,o+sy*.0006,z),.002,.003,'wood_mid',.0006,(0,0,1),0) for z in(.7965,.9035)]
    return t
for i in range(3):   # 欄間：筬格子
    a=3.78+i*1.45; c=a+1.4; b.frame(SH,a+.03,c-.03,2.455,2.79,0,.03,.03,'wood_mid')
    for k in range(1,34): b.bv(SH,a+.03+(c-a-.06)*k/34,2.455,2.79,.006,.012,0,'wood_light',.001,0)
    for z in(2.54,2.62,2.70): b.bh(SH,a+.03,c-.03,z,.007,.014,0,'wood_light',.001,0)
# 廣緣右段後牆、端牆、和室右側
iw(Fr((0,1.45,0),X,-Y),8.18,9.95,posts=(8.25,9.88)); iw(Fr((9.93,0,0),Y,-X),.0,1.5,[(.06,1.44,.4,2.36)],posts=(),nag=None)
# 天井
ceil(-3.33,3.56,.05,3.95,2.95,'x',m='wood_mid',bm='wood_dark',sp=.6,bw=.045); ceil(3.6,8.2,1.5,5.14,2.95,'y'); ceil(3.6,9.95,.05,1.5,2.9,'y',m='wood_light',sp=.45); ceil(-3.33,1.57,4.02,7.93,3.02,'y',m='wood_dark',bm='wood_black',sp=.7,bw=.06)
# ------------------------------------------------ 榻榻米（祝儀敷：自動求無四角相接）
def solve():
    W_,H_=5,4; g=[[-1]*W_ for _ in range(H_)]; out=[]
    def ok():
        for j in range(H_-1):
            for i in range(W_-1):
                q={g[j][i],g[j][i+1],g[j+1][i],g[j+1][i+1]}
                if -1 not in q and len(q)==4: return False
        return True
    def go(k,ms):
        if not ok(): return
        for j in range(H_):
            for i in range(W_):
                if g[j][i]<0:
                    for dx,dy in((1,0),(0,1)):
                        if i+dx<W_ and j+dy<H_ and g[j+dy][i+dx]<0: g[j][i]=g[j+dy][i+dx]=k; go(k+1,ms+[(i,j,dx)]); g[j][i]=g[j+dy][i+dx]=-1
                    return
        out.append(ms)
    go(0,[]); return sorted(out,key=lambda ms:-sum(1 for i,j,dx in ms if i==4 and dx==0))[0]
MATS_T=solve(); print('tatami',MATS_T)
def tatami(x0,y0,x1,y1,z=FZ,alongx=True,seed=0):
    """一張：疊床厚 5.5cm、微鼓表面、兩長邊布緣。alongx=長邊沿 X"""
    g=.0022; x0+=g;y0+=g;x1-=g;y1-=g; L,W=(x1-x0,y1-y0) if alongx else (y1-y0,x1-x0); r=random.Random(seed); tz=r.uniform(-.0015,.0015); he=.031
    P=lambda l,w,h:Vector((x0+l,y0+w,z+h)) if alongx else Vector((x1-w,y0+l,z+h))
    hf=lambda l,w:tz+.0022*math.sin(math.pi*w/W)**.5*math.sin(math.pi*min(max(l/L,0),1))**.4+.0009*nz(l*3+seed,w*3)
    b.grid(lambda u,v:P(L*u,he+(W-2*he)*v,hf(L*u,he+(W-2*he)*v)),12,7,'tatami',(L,W-2*he))
    k=b.d['tatami']; n=13*8; 
    for q in range(len(k['uv'])-n,len(k['uv'])): u,v=k['uv'][q]; k['uv'][q]=(v+seed*.37,u+seed*.71)   # U 沿草（短邊）
    for sd in(0,1):
        w0=0 if sd==0 else W-he
        b.grid(lambda u,v:P(L*u,w0+he*v,hf(L*u,w0+he*v)+.0016*math.sin(math.pi*min(1,max(0,v)))**.4),14,4,'tatami_edge',(L,he))
        w=0 if sd==0 else W; no=(P(0,1 if sd else -1,0)-P(0,0,0)).normalized(); q=[P(0,w,-.055),P(L,w,-.055),P(L,w,tz),P(0,w,tz)]; fl=(q[1]-q[0]).cross(q[2]-q[0]).dot(no)<0; b.raw('tatami_edge',q,[no]*4,[(0,0),(L,0),(L,.055),(0,.055)],[(3,2,1,0) if fl else (0,1,2,3)])
    for l,s in((0,-1),(L,1)): no=(P(s,0,0)-P(0,0,0)).normalized(); q=[P(l,0,-.055),P(l,W,-.055),P(l,W,tz),P(l,0,tz)]; fl=(q[1]-q[0]).cross(q[2]-q[0]).dot(no)<0; b.raw('tatami',q,[no]*4,[(0,0),(W,0),(W,.055),(0,.055)],[(3,2,1,0) if fl else (0,1,2,3)])
U=.91; TX,TY=3.62,1.545; sx_=(8.17-TX)/5; sy_=(5.11-TY)/4
for n,(i,j,dx) in enumerate(MATS_T): tatami(TX+i*sx_,TY+j*sy_,TX+(i+1+dx)*sx_,TY+(j+1+(1-dx))*sy_,FZ,bool(dx),n)
b.panel(Fr((0,1.4,.39),X,Z),3.5,8.3,.0,3.9,0,'wood_dark') if False else b.grid(lambda u,v:(3.5+4.7*u,1.4+3.8*v,.39),8,8,'wood_dark',(4.7,3.8))
# ------------------------------------------------ 小物零件
def cushion(c,sx,sy,h,m,rot=0,tuft=True,seed=0,lean=None,tassel=True,puff=False):
    """座布團：四邊鼓、中央下凹、滾邊＋縫線、中央綴じ糸、四角流蘇"""
    c=Vector(c); Rm=Matrix.Rotation(rot,3,'Z'); r_=random.Random(int(seed*97)+5); zs=h*.40; tm='fabric_white' if m!='fabric_white' else 'fabric_navy'
    def f(u,v,top):
        a,d=2*u-1,2*v-1; e=max(0,1-abs(a)**2.7)**.5*max(0,1-abs(d)**2.7)**.5; x=a*sx/2*(1-.055*(1-d*d)*abs(a)**3); y=d*sy/2*(1-.055*(1-a*a)*abs(d)**3); rr=a*a+d*d; th=math.atan2(d,a)
        if puff:   # 棉花填得飽滿：四邊像枕頭鼓起、縫線在半高、中央只在綴じ糸附近凹；布被線扯出放射皺，四邊有縫縮的小皺，並有坐過的不對稱
            m_=max(abs(a),abs(d)); ph=(th+.22*nz(a*2.2,d*2.2,seed+5))*1.0; e1=(max(0,1-abs(a)**3.2)*max(0,1-abs(d)**3.2))**.42
            if not top: z=zs-(zs-.002)*min(1,e1*1.25)
            else:
                tk=.30*math.exp(-rr/.075)+.34*math.exp(-rr/.008); rad=math.sin(ph*9+seed*1.7)*.5+math.sin(ph*15+seed)*.3; per=(d if abs(a)>abs(d) else a); puck=math.sin(per*23+seed*2+2*nz(a*3,d*3,seed+2))*math.exp(-((1-m_)/.10)**2)
                z=zs+(h-zs)*e1*(1-tk+.075*rad*math.exp(-((rr**.5-.24)/.17)**2)+.13*nz(a*1.1+seed*3,d*1.1)+.045*nz(a*3.4,d*3.4,seed)+.022*nz(a*9,d*9,seed))+.0045*puck*min(1,e1*2.2)
        elif not top: z=zs*(1-e)+.001
        else:
            dent=(.66 if tuft else .25)*math.exp(-rr/.24)+(.30*math.exp(-rr/.010) if tuft else 0); fold=(.10*math.sin(th*8+seed+1.5*nz(a*3,d*3,seed))*math.exp(-((rr**.5-.30)/.20)**2) if tuft else 0)+.05*math.sin((a-d if a*d>0 else a+d)*13+seed)*max(0,abs(a*d)-.35)
            z=zs+(h-zs)*1.25*e**.9*(1-dent+fold+.06*nz(a*2+seed,d*2)+.03*nz(a*6,d*6,seed))
        return c+(lean or Matrix.Identity(3))@(Rm@Vector((x,y,z)))
    n_=64 if puff else 26; b.grid(lambda u,v:f(u,v,1),n_,n_,m,(sx,sy)); b.grid(lambda u,v:f(u,v,0),24 if puff else 8,24 if puff else 8,m,(sx,sy),flip=True)
    def edge(t,k=0.): q=(t*4)%1; i=int(t*4)%4; k_=k; u,v=[(q,0),(1,q),(1-q,1),(0,1-q)][i]; return f(k_+(1-2*k_)*u,k_+(1-2*k_)*v,1)
    b.tube([edge(i/72) for i in range(73)],.0052,m,8,caps=False)
    n=round((sx+sy)*2/.025)
    for i in range(n): p,q=edge((i+.2)/n,.019),edge((i+.8)/n,.019); b.tube([p+Z*.0004,q+Z*.0004],.0008,'fabric_beige' if m!='fabric_beige' else 'straw',3,caps=False)      # 縫線
    if tuft:
        [R.random() for _ in range(24)]      # 同上：保持亂數用量
        t=f(.5,.5,1); [b.tube([t,t+Vector((r_.uniform(-.02,.02),r_.uniform(-.02,.02),.009)),t+Vector((r_.uniform(-.05,.05),r_.uniform(-.05,.05),.003))],.0014,tm,5) for _ in range(7)]
    if tassel:
        for su in(0,1):
            for sv in(0,1):
                p=f(su,sv,1); o=Rm@Vector((su*2-1,sv*2-1,0)).normalized(); sd=o.cross(Z); gz=c.z+.003-p.z; k0=p+o*.009; b.lathe(k0,[(0,-.0075),(.0055,-.005),(.0075,0),(.0055,.005),(0,.0075)],tm,12)
                for i in range(13):
                    q=(i/12-.5)*2; w_=q*.017+r_.uniform(-.002,.002); l=r_.uniform(.040,.050); b.tube([k0+o*.004+sd*q*.004,k0+o*(.016)+sd*w_*.5+Z*(gz*.35+.003*r_.random()),k0+o*(l*.65)+sd*w_*.9+Z*gz*.85,k0+o*l+sd*w_*1.15+Z*gz],[.0015,.0014,.0014,.0011],tm,3,caps=False,smooth=False)
def zaisu(x,y,face,m='wood_table',cm='fabric_navy'):
    """和室椅：face=面向角度(0=+Y)。座板+彎曲背板+座墊"""
    M=Matrix.Translation((x,y,FZ))@Matrix.Rotation(face,4,'Z'); t=K(R.randrange(999)); rsweep(t,[(-.22,0,.035),(.22,0,.035)],.42,.018,.005,m)
    for s in(-1,1): rsweep(t,[(s*.17,-.2,.013),(s*.17,.19,.013)],.035,.026,.005,m)
    n=7
    for i in range(n):
        a=(i-(n-1)/2)*.062; rsweep(t,[(a*(1+.02*q),-.205-.012*math.cos(a*6)-(.10+.008*math.cos(a*6))*q-.010*math.sin(q*math.pi),.03+.44*q) for q in(0,.25,.5,.75,1)],.05 if i%2==0 else .044,.0125,.0042,m,(0,1,0))
    for z,yy in((.44,-.302),(.27,-.262)): rsweep(t,[((u/12-.5)*.44,yy-.004-.03*math.cos((u/12-.5)*2.4)+.012,z) for u in range(13)],.016,.06,.005,m)
    b.merge(t,M); cushion(M@Vector((0,.01,.045)),.42,.42,.055,cm,face,True,x*3,tassel=False)
def cup(c,r,h,m,seg=28,tea=True):
    b.lathe(c,[(0,.004),(r*.5,.004),(r*.52,0),(r*.58,0),(r*.6,.005),(r*.78,h*.18),(r*.97,h*.55),(r,h*.96),(r*.985,h),(r*.95,h*.985),(r*.92,h*.6),(r*.7,h*.24),(0,h*.16)],m,seg,wob=.02)
    if tea: b.lathe(Vector(c)+Z*h*.7,[(r*.925,0),(0,.0)],'ceramic_green',seg)
def kyusu(c,r,m='ceramic_brown',ang=0):
    c=Vector(c); d=Vector((math.cos(ang),math.sin(ang),0)); e=Vector((-d.y,d.x,0)); b.lathe(c,[(0,0),(r*.6,0),(r*.63,.004),(r*.93,r*.35),(r,r*.7),(r*.9,r*1.05),(r*.6,r*1.28),(r*.52,r*1.3),(r*.52,r*1.34),(r*.5,r*1.36),(r*.3,r*1.46),(r*.1,r*1.5),(r*.08,r*1.54),(r*.14,r*1.64),(r*.1,r*1.72),(0,r*1.74)],m,36,wob=.012)
    b.tube([c+d*r*.85+Z*r*.6,c+d*r*1.2+Z*r*.8,c+d*r*1.45+Z*r*1.15,c+d*r*1.6+Z*r*1.3],[r*.24,r*.17,r*.11,r*.10],m,14); b.tube([c+e*r*.8+Z*r*.85,c+e*r*1.3+Z*r*1.1,c+e*r*2.+Z*r*1.4],[r*.14,r*.13,r*.17],m,14)
def tetsubin(c,r=.105):
    c=Vector(c); b.lathe(c,[(0,0),(r*.55,0),(r*.62,.006),(r*.95,r*.45),(r*1.02,r*.75),(r*.98,r*1.0),(r*.8,r*1.28),(r*.5,r*1.42),(r*.46,r*1.44),(r*.46,r*1.5),(r*.44,r*1.52),(r*.2,r*1.58),(r*.07,r*1.6),(r*.07,r*1.68),(r*.12,r*1.76),(r*.08,r*1.85),(0,r*1.87)],'iron',44,wob=.01)
    for j in range(3):
        for i in range(30): a=(i+.5*(j%2))/30*6.283; zz=r*(.72+j*.13); rr=r*(1.02,.995,.95)[j]; b.lathe(c+Vector((math.cos(a)*rr,math.sin(a)*rr,zz)),[(.005,-.001),(.0035,.003),(0,.0045)],'iron',6,axis=(math.cos(a),math.sin(a),0))
    b.tube([c+Vector((r*.85,0,r*.9)),c+Vector((r*1.25,0,r*1.1)),c+Vector((r*1.5,0,r*1.45)),c+Vector((r*1.62,0,r*1.5))],[r*.2,r*.14,r*.10,r*.09],'iron',14)
    n=14; b.tube([c+Vector((-math.cos(i/n*math.pi)*r*.78,0,r*1.25+math.sin(i/n*math.pi)*r*1.35)) for i in range(n+1)],.006,'iron',10)
def vase(c,h,r,m,prof=None): b.lathe(c,[(x*r,z*h) for x,z in (prof or [(0,0),(.55,0),(.6,.01),(.85,.25),(1,.5),(.9,.72),(.5,.88),(.42,.94),(.52,1),(.47,.995),(.36,.93),(.4,.8),(0,.7)])],m,36,wob=.02)
def ikebana(c,h=.5,seed=0,red=True):
    c=Vector(c); r=random.Random(seed)
    for k,(ln,tx,ty) in enumerate(((1,.25,.1),(.72,-.45,.05),(.5,.55,-.25),(.62,.05,.35))):
        pts=[c]; d=Vector((tx*.4,ty*.4,1)).normalized(); 
        for i in range(8): d=(d+Vector((tx*.09+r.uniform(-.08,.08),ty*.09+r.uniform(-.08,.08),-.03))).normalized(); pts.append(pts[-1]+d*h*ln/8)
        b.tube(pts,[.0055*(1-.75*i/8) for i in range(9)],'bark',8,noise_amp=.25)
        for i in range(2,9):
            for q in range(3):
                dd=Vector((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.1,.9))).normalized(); p=pts[i]; l=r.uniform(.025,.075)*h/.5
                if k in(0,2) and red: e=p+dd*l; b.tube([p,p+dd*l*.5+Z*.004,e],[.0018,.0014,.001],'bark',5); s=r.uniform(.009,.015); [b.lathe(e,[(s*(.4+.2*j),s*(.1+.3*j)),(s*(.9-.15*j),s*(.55+.4*j)),(s*(.5-.1*j),s*(1.05+.2*j))],'flower_red',7,axis=dd) for j in range(2)]
                else:
                    e=p+dd*l*1.5; sd=dd.cross(Z).normalized() if abs(dd.z)<.95 else X; up=sd.cross(dd); b.grid(lambda u,v:p+dd*l*1.5*u+sd*((v-.5)*.022*math.sin(math.pi*min(1,u*1.02+.02))**.8)+up*(.01*math.sin(u*3)-abs(v-.5)*.008),6,2,'leaf_dark',(.06,.02),double=.0008)
def andon(c,w=.24,h=.5,name=None,kind='andon'):
    x,y,z=c; b.box((x,y,z+.012),(w*1.25,w*1.25,.024),'lacquer_black',.006)
    for sx in(-1,1):
        for sy in(-1,1): b.beam((x+sx*w/2,y+sy*w/2,z+.02),(x+sx*w/2,y+sy*w/2,z+.12),.02,.02,'wood_black',.004,seg=0)
    p=Vector((x,y,z+.11+h/2)); lantern_box(b,p,w,h); n=8; b.tube([p+Vector((-math.cos(i/n*math.pi)*w*.42,0,h/2+.03+math.sin(i/n*math.pi)*.05)) for i in range(n+1)],.005,'iron',8)
    light(name or f'andon_{len(LI)}',p,kind,round(w*.5,2))
def pendant(p,w,h,top,name): lantern_box(b,Vector(p),w,h,top); light(name,p,'ceiling',round(w/2,2))
def tray(c,w,d,rot=0,m='lacquer_black',rim=.018):
    M=Matrix.Translation(c)@Matrix.Rotation(rot,4,'Z'); t=K(3); t.box((0,0,.005),(w,d,.01),m,.003); [t.beam((s*w/2,-d/2,.012),(s*w/2,d/2,.012),.01,rim,m,.003,seg=0) or t.beam((-w/2,s*d/2,.012),(w/2,s*d/2,.012),.01,rim,m,.003,seg=0) for s in(-1,1)]; b.merge(t,M)
def folded(c,w,d,n,ms,rot=0,seed=0):
    """疊好的布：每層圓邊、微錯位"""
    r=random.Random(seed); z=c[2]
    for i in range(n):
        h=r.uniform(.022,.032); M=Matrix.Translation((c[0]+r.uniform(-.008,.008),c[1]+r.uniform(-.008,.008),z))@Matrix.Rotation(rot+r.uniform(-.04,.04),4,'Z'); t=K(i); m=ms[i%len(ms)]
        def f(u,v): a=v*2*math.pi; y=math.copysign(abs(math.cos(a))**.35,math.cos(a))*d/2; zz=h/2+math.copysign(abs(math.sin(a))**.7,math.sin(a))*h/2; e=1-.03*abs(2*u-1)**8; return Vector(((u-.5)*w,y*e,zz*(1+.12*nz(u*3,y*8,i))))
        t.grid(f,14,24,m,(w,d*2.1),flip=False)
        for s,u in((-1,0.),(1,1.)): ps=[f(u,k/24) for k in range(24)]; q=sum(ps,Vector())/24; F_=[(0,1+k,1+(k+1)%24) for k in range(24)]; no=X*s; ok=(ps[0]-q).cross(ps[1]-q).dot(no)>0; t.raw(m,[q]+ps,[no]*25,[(p.y,p.z) for p in [q]+ps],F_ if ok else [g[::-1] for g in F_])
        g=t.d[m]; b.merge(t,M); z+=h*.93
    return z
def geta(x,y,z,rot,strap='fabric_red'):
    M=Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z'); t=K(R.randrange(99))
    for s in(-1,1):
        ox=s*.062+R.uniform(-.006,.006); oy=R.uniform(-.012,.012); t.beam((ox,oy-.118,.052),(ox,oy+.118,.052),.098,.017,'wood_light',.007,seg=.06); [t.beam((ox-.046,oy+q,.021),(ox+.046,oy+q,.021),.02,.044,'wood_light',.004,seg=0) for q in(-.055,.05)]
        for e in(-1,1): t.tube([(ox,oy+.075,.058),(ox+e*.015,oy+.05,.083),(ox+e*.036,oy+.0,.088),(ox+e*.044,oy-.05,.06)],[.004,.0065,.0075,.006],strap,10)
    b.merge(t,M)
def wagasa(p0,p1,m='fabric_red'):
    p0,p1=Vector(p0),Vector(p1); ax=(p1-p0); L=ax.length; b.tube([p0,p0+ax*.1],.006,'wood_black',10); b.lathe(p0,[(.006,L*.05),(.012,L*.055),(.030,L*.10),(.036,L*.35),(.033,L*.55),(.024,L*.63),(.012,L*.64)],m,40,wob=.06,axis=ax); n=20
    for i in range(n):
        a=i/n*6.283; e=ax.normalized().orthogonal().normalized(); e.rotate(Quaternion(ax.normalized(),a)); b.tube([p0+ax*.06+e*.013,p0+ax*.10+e*.031,p0+ax*.35+e*.0375,p0+ax*.55+e*.0345,p0+ax*.64+e*.02],.0022,'bamboo_dry',5)
    b.tube([p0+ax*.6,p1],.0085,'bamboo_dry',10); b.lathe(p0,[(.01,L*.86),(.0125,L*.87),(.0125,L*.99),(.004,L*1.0)],'straw',12,axis=ax)
def label(txt,c,size,m,n,vertical=False): b.text(txt,c,size,m,n,(0,0,1),vertical,depth=.0015)
# ================================================ 玄關・帳場
# 鞋櫃（右側、面向 -X 的土間側牆）
bx,y0,y1=1.60,.45,1.75; b.box((bx+.0,(y0+y1)/2,.98),(.40,y1-y0+.06,.035),'wood_table',.008); b.box((bx,(y0+y1)/2,.10),(.36,y1-y0,.06),'wood_table',.006)
for y in(y0,y0+.433,y0+.866,y1): b.box((bx,y,.54),(.36,.022,.86),'wood_table',.004)
for z in(.13,.34,.55,.76): b.box((bx,(y0+y1)/2,z),(.35,y1-y0,.016),'wood_table',.003)
b.boards(Fr((1.78,0,0),Y,-X),y0,y1,.12,.97,0,'wood_table',w=.2,t=.01)
for i,(yy,z) in enumerate([(y0+.21,.138),(y0+.64,.138),(y0+1.08,.348),(y0+.2,.558),(y0+.65,.558),(y0+1.07,.768)]): geta(bx-.02,yy,z,math.pi/2,('fabric_navy','fabric_red','fabric_green')[i%3])
vase((bx,1.42,.998),.26,.085,'ceramic_ash'); ikebana((bx,1.42,1.22),.55,3); b.box((bx-.02,.78,1.003),(.26,.34,.012),'fabric_beige',.004); vase((bx,.74,1.01),.09,.05,'ceramic_blue')
for i,(x,y,rt) in enumerate([(-.62,1.38,.05),(-.33,1.40,-.04),(.38,1.36,.03),(.72,1.33,.12)]): geta(x,y,.052,math.pi+rt,('fabric_red','fabric_navy','fabric_navy','fabric_green')[i])
# 傘立 + 和傘
b.lathe((-1.55,.62,.052),[(0,0),(.12,0),(.125,.01),(.145,.2),(.15,.42),(.155,.44),(.145,.445),(.138,.42),(.13,.2),(.11,.03),(0,.03)],'ceramic_brown',36,wob=.03)
for i,(dx,dy,tx,ty) in enumerate(((-.05,0,-.09,.03),(.045,.03,.10,.06),(0,-.05,.02,-.08))): wagasa((-1.55+dx,.62+dy,.10),(-1.55+tx,.62+ty,.92),('fabric_red','fabric_navy','fabric_green')[i])
# 帳場櫃台（面向 +X）
cx=-2.02; b.box((cx,2.45,FZ+.80),(.46,1.95,.05),'wood_table',.012); b.boards(Fr((cx+.19,0,0),Y,X),1.55,3.35,FZ+.06,FZ+.77,0,'wood_table',w=.2,t=.02); b.bh(Fr((cx+.2,0,0),Y,X),1.5,3.4,FZ+.05,.09,.03,.01,'wood_table',.006); b.bh(Fr((cx+.2,0,0),Y,X),1.5,3.4,FZ+.735,.05,.03,.015,'wood_table',.006)
for y in(1.53,3.37): b.boards(Fr((0,y,0),X,Y*(1 if y>2 else -1)),cx-.2,cx+.19,FZ,FZ+.775,-.02,'wood_table',w=.2,t=.02); b.beam((cx+.2,y,FZ),(cx+.2,y,FZ+.78),.06,.06,'wood_table',.008)
for i in range(4): b.bv(Fr((cx+.21,0,0),Y,X),1.95+i*.34,FZ+.1,FZ+.72,.03,.02,.01,'wood_table',.004)
zt=FZ+.826
b.box((cx+.02,2.3,zt+.012),(.21,.30,.022),'fabric_navy',.004,.1); b.box((cx+.02,2.3,zt+.028),(.20,.285,.010),'plaster_white',.002,.1); b.text('宿帳',(cx+.02,2.3,zt+.0345),.07,'sign_text',(0,0,1),(-1,0,0))
b.box((cx+.03,2.62,zt+.014),(.13,.09,.026),'charcoal',.006,.05); b.tube([(cx-.05,2.72,zt+.02),(cx+.14,2.74,zt+.02)],[.004,.005],'bamboo_dry',8); b.lathe((cx+.08,1.88,zt),[(0,.0),(.045,0),(.048,.006),(.042,.016),(.03,.035),(.01,.044),(.006,.05),(.009,.056),(0,.06)],'brass',28)
andon((cx-.02,3.18,zt),.17,.30,'andon_counter'); vase((cx,1.68,zt),.16,.045,'ceramic_green'); ikebana((cx,1.68,zt+.14),.30,8)
tray((cx+.02,2.92,zt),.24,.17,.08,'lacquer_red'); [b.box((cx+.02+dx,2.92+dy,zt+.02),(.06,.045,.018),'food',.005,R.random()) for dx,dy in((-.05,.03),(.03,.02),(-.01,-.04))]
# 鑰匙牌
KF=Fr((-3.32,0,0),Y,X); b.box(KF.p(2.275,FZ+1.45,.018),(.03,1.16,.72),'wood_mid',.008); b.frame(KF,1.72,2.83,FZ+1.11,FZ+1.79,.03,.03,.04,'wood_dark')
names='松竹梅桜藤菊萩楓蘭桐'; 
for i,ch in enumerate(names):
    r_,c_=divmod(i,5); u=1.83+c_*.223; z=FZ+1.64-r_*.33; b.tube([KF.p(u,z+.05,.034),KF.p(u,z+.052,.056),KF.p(u,z+.064,.06)],.003,'brass',8)
    if i in(3,): continue
    tl=R.uniform(-.05,.05); b.tube([KF.p(u-.008,z+.02,.05),KF.p(u,z+.055,.058),KF.p(u+.008,z+.02,.05)],.0017,'fabric_red',6); b.beam(KF.p(u+tl*.12,z-.13,.05),KF.p(u,z+.022,.05),.062,.011,'wood_light',.003,X,0); label(ch,KF.p(u+tl*.06,z-.05,.0565),.05,'sign_text',X); b.tube([KF.p(u+.02,z-.13,.052),KF.p(u+.022,z-.18,.052)],.003,'brass',8)
# 帳場後棚：疊好的浴衣、手拭籃
b.box((-3.12,3.55,FZ+.42),(.36,.70,.03),'wood_table',.006); b.box((-3.12,3.55,FZ+.82),(.36,.70,.03),'wood_table',.006); [b.box((-3.12,y,FZ+.42),(.36,.03,.84),'wood_table',.006) for y in(3.21,3.89)]
folded((-3.12,3.39,FZ+.435),.27,.24,6,['fabric_navy','fabric_white'],.02,1); folded((-3.12,3.71,FZ+.435),.27,.24,5,['fabric_white','fabric_beige'],-.03,2); folded((-3.12,3.4,FZ+.835),.24,.20,4,['fabric_red','fabric_navy'],0,3); vase((-3.12,3.72,FZ+.835),.22,.07,'ceramic_brown'); folded((-3.12,3.55,FZ+.0),.28,.5,5,['fabric_white'],0,7)
cushion((-2.6,2.35,FZ),.55,.55,.09,'fabric_green',.1,seed=9)
pendant((0,1.15,2.5),.34,.30,2.95,'genkan_ceiling'); pendant((-2.45,2.1,2.45),.28,.26,2.95,'counter_ceiling'); pendant((1.9,3.2,2.52),.34,.30,2.95,'hall_ceiling')
# 大廳右側：花台 + 大壺、掛畫、長凳
b.box((2.75,3.72,FZ+.40),(.95,.36,.045),'wood_table',.012); [b.beam((2.75+s*.40,3.72+t*.12,FZ),(2.75+s*.38,3.72+t*.11,FZ+.38),.05,.05,'wood_table',.008) for s in(-1,1) for t in(-1,1)]; b.beam((2.4,3.72,FZ+.16),(3.1,3.72,FZ+.16),.03,.05,'wood_table',.006)
vase((2.55,3.72,FZ+.425),.38,.13,'ceramic_ash'); ikebana((2.55,3.72,FZ+.76),.52,21); vase((3.02,3.72,FZ+.425),.14,.07,'ceramic_blue',[(0,0),(.6,0),(1,.4),(1,.8),(.75,1),(.7,.97),(.9,.75),(0,.3)])
def kakejiku(F,u,ztop,w,h,txt,size):
    """掛軸：布表裝、紙本、上下軸、風帶"""
    fold=lambda t:.006+.004*math.sin(t*5)+.006*t; b.grid(lambda a,c:F.p(u+(a-.5)*w,ztop-h*c,fold(c)),8,20,'fabric_beige',(w,h),flip=True,double=.0016); iw_=w*.76; z0,z1=.17,.80
    b.grid(lambda a,c:F.p(u+(a-.5)*w*.9,ztop-h*(z0-.05+(z1-z0+.10)*c),fold(z0-.05+(z1-z0+.10)*c)+.0013),6,14,'fabric_green',(w,h),flip=True); b.grid(lambda a,c:F.p(u+(a-.5)*iw_,ztop-h*(z0+(z1-z0)*c),fold(z0+(z1-z0)*c)+.0022),6,14,'plaster_white',(iw_,h*.6),flip=True)
    n=F.n; mp=lambda x,z:(F.p(u+x*(1 if F.a.cross(Z).dot(n)>0 else -1),ztop-h*(z0+z1)/2+z,fold(.5)+.006),n); wrap_text(b,txt,size,mp,'sign_text',True,.06)
    for z,r_,e in((ztop,.008,.0),(ztop-h,.014,.03)): b.tube([F.p(u-w/2-e,z,.012),F.p(u+w/2+e,z,.012)],r_,'wood_dark',12)
    if 1: [b.tube([F.p(u+s*(w/2+.03),ztop-h,.012),F.p(u+s*(w/2+.045),ztop-h,.012)],.017,'lacquer_black',14) for s in(-1,1)]; [b.grid(lambda a,c,s=s:F.p(u+s*w*.22+(a-.5)*.022,ztop-h*.16*c,.012+.008*c),2,6,'fabric_white',(.02,.2),flip=True,double=.001) for s in(-1,1)]
    b.tube([F.p(u-w*.3,ztop,.012),F.p(u,ztop+.09,.008),F.p(u+w*.3,ztop,.012)],.002,'fabric_beige',6); b.tube([F.p(u,ztop+.09,0),F.p(u,ztop+.09,.02)],.004,'brass',8)
kakejiku(W1a,2.75,FZ+1.62,.34,.80,'一碗',.17)
# 被爐角（x1.88~3.55, d.12~2.2）
kx,ky=2.74,1.14
def futon(u,v):
    a,d=2*u-1,2*v-1; m=max(abs(a),abs(d)); x,y=a*.80,d*.80; r=(abs(a)**6+abs(d)**6)**(1/6); s=.80*r; ang=math.atan2(d,a); t=ns((s-.40)/.25); fo=nz(math.cos(ang)*3.2,math.sin(ang)*3.2,1.)*.5+nz(math.cos(ang)*7,math.sin(ang)*7,3.)*.3
    h=.355*(1-t)**1.0+.045*(1-ns((s-.72)/.10))+.012; h=max(.012,h*(1+.06*fo*t)); k=1+.11*fo*t; pull=1-.10*math.sin(t*math.pi); return Vector((kx+x*k*pull,ky+y*k*pull,FZ+h+.010*nz(x*7,y*7)*t))
b.grid(futon,56,56,'fabric_red',(1.6,1.6),double=.02); rsweep(b,[(kx-.4,ky,FZ+.405),(kx+.4,ky,FZ+.405)],.80,.035,.006,'wood_table'); b.box((kx,ky,FZ+.382),(.74,.74,.014),'fabric_beige',.004)
b.lathe((kx-.02,ky+.05,FZ+.4225),[(0,.004),(.07,.004),(.075,0),(.08,0),(.13,.035),(.155,.055),(.15,.058),(.12,.036),(.07,.014),(0,.012)],'wood_table',36); 
for dx,dy,dz in((-.05,.0,.012),(.05,.03,.012),(.0,-.06,.012),(.02,.02,.058),(-.045,.07,.014)): b.lathe((kx-.02+dx,ky+.05+dy,FZ+.4225+dz),[(0,.003),(.018,.002),(.032,.014),(.036,.027),(.030,.042),(.014,.05),(.004,.047),(0,.046)],'flower_red' if 0 else 'food',18,wob=.05)
cup((kx+.25,ky-.2,FZ+.4225),.036,.07,'ceramic_green'); cup((kx-.26,ky+.24,FZ+.4225),.036,.07,'ceramic_ash'); [cushion((kx+dx,ky+dy,FZ+.012),.52,.52,.07,m,rt,seed=k+30) for k,(dx,dy,rt,m) in enumerate(((0,-.80,.05,'fabric_navy'),(0,.86,-.06,'fabric_navy')))]
andon((3.30,.42,FZ),.24,.52,'andon_kotatsu')
# ================================================ 囲炉裏間
hx,hy=-.9,6.0
for (p,q) in(((-1.52,-.61),(.62,-.61)),((-1.52+0,.61),(.62,.61))): pass
for s in(-1,1): b.beam((hx-.62,hy+s*.56,FZ-.02),(hx+.62,hy+s*.56,FZ-.02),.12,.10,'wood_table',.014,seg=.3); b.beam((hx+s*.56,hy-.50,FZ-.02),(hx+s*.56,hy+.50,FZ-.02),.12,.10,'wood_table',.014,seg=.3)
for F_ in(Fr((hx,hy-.5,0),X,Y),Fr((hx,hy+.5,0),X,-Y),Fr((hx-.5,hy,0),Y,X),Fr((hx+.5,hy,0),Y,-X)): b.panel(F_,-.5,.5,.16,FZ-.05,0,'stone_cut',cell=.25)
def ash(u,v):   # 灰：中央堆高托住炭，外圈用灰均し沿四邊耙出平行溝（溝距約 2.7 cm、深約 3 mm，四角斜接），溝有深淺、斷續和掉落的灰粒
    x,y=(u-.5),(v-.5); r=math.hypot(x,y); m=max(abs(x),abs(y)); base=.29+.030*math.exp(-((r-.20)/.085)**2)+.012*math.exp(-(r/.16)**2)+.008*nz(x*7,y*7)
    k=ns((m-.215)/.045)*ns((.492-m)/.02); w=(m+.0075*nz(x*4.5,y*4.5,2)+.0022*nz(x*17,y*17,4))/(.0265+.0025*math.sin(m*31+2))*math.pi; dep=.0039*(.72+.75*nz(x*6,y*6,7)); g=dep*(abs(math.sin(w))**.8-.55)
    return (hx+x,hy+y,base+k*g+.0024*nz(x*38,y*38)+.0011*nz(x*85,y*85,3)+.006*max(0,nz(x*30+9,y*30,5)-.42)*(1-.6*k))
b.grid(ash,240,240,'ash',(1,1)); ashz=lambda dx,dy:ash(dx+.5,dy+.5)[2]
r_=random.Random(12)
for i in range(44):
    a=r_.random()*6.28; d=.19*r_.random()**.7; l=r_.uniform(.065,.14); rr=r_.uniform(.011,.021); z=.300+.050*max(0,1-d/.17)+r_.uniform(0,.016); q=a+r_.uniform(-1.,1.); p=Vector((hx+math.cos(a)*d,hy+math.sin(a)*d,z)); v=Vector((math.cos(q),math.sin(q),r_.uniform(-.25,.5)))*l; k=6
    P=[p+v*(t/k-.5) for t in range(k+1)]; W=[rr*(.93 if t in(0,k) else 1)*r_.uniform(.93,1.06) for t in range(k+1)]; b.tube(P,W,'charcoal',12,noise_amp=.30,smooth=False)
    if d<.13 and r_.random()<.75:   # 燒紅的一端：只露 1~2 節，表面不規則
        e=r_.choice((0,1)); n_=r_.choice((2,3)); P2=P[:n_] if e==0 else P[-n_:]; W2=W[:n_] if e==0 else W[-n_:]; b.tube(P2,[w*r_.uniform(.97,1.06) for w in W2],'ember',12,noise_amp=.45,smooth=False)
for i in range(26): a=r_.random()*6.28; d=r_.uniform(0,.12); s=r_.uniform(.004,.010); b.lathe((hx+math.cos(a)*d,hy+math.sin(a)*d,.318+.03*(1-d/.12)),[(s,-s*.6),(s*1.05,0),(s*.8,s*.6),(0,s*.9)],'ember' if r_.random()<.55 else 'charcoal',8,wob=.7)
light('irori_fire',(hx,hy,.42),'irori',.18)
# 自在鉤 + 鐵壺
_nd=(1.42,1.595,1.80,2.035,2.29,2.62)   # 自在鉤的竹筒：燻黑的煤竹，節距不等、節間微彎微收、節下有一圈白粉凹線
for q0,q1 in zip(_nd,_nd[1:]): b.tube([(hx+.0035*math.sin((q0+(q1-q0)*t)*5.1),hy+.0025*math.sin((q0+(q1-q0)*t)*3.7+1),q0+(q1-q0)*t) for t in(0,.04,.12,.3,.5,.7,.88,.96,1)],[.0268,.0262,.0252,.0246,.0245,.0247,.0253,.0262,.0268],'bamboo_susu',22)
for q in _nd[1:-1]: b.lathe((hx+.0035*math.sin(q*5.1),hy+.0025*math.sin(q*3.7+1),q),[(.0262,-.0075),(.0256,-.005),(.0290,-.0015),(.0296,.0012),(.0268,.004),(.0264,.0075)],'bamboo_susu',22)
b.lathe((hx+.0035*math.sin(1.42*5.1),hy+.0025*math.sin(1.42*3.7+1),1.42),[(.0268,.001),(.0255,-.001),(.018,-.0005),(.016,.02)],'bamboo_susu',22); b.tube([(hx+.012,hy,1.9),(hx+.004,hy,1.25),(hx,hy,1.06)],.0065,'iron',10)
b.lathe((hx-.02,hy,1.36),[(0,-.17),(.012,-.165),(.03,-.12),(.043,-.05),(.045,.02),(.034,.09),(.018,.13),(.035,.165),(.05,.20),(.02,.185),(0,.18)],'wood_mid',20,axis=(1,0,.12),sy=.55); b.tube([(hx+.12,hy,1.39),(hx+.16,hy,1.6),(hx+.03,hy,1.74)],.004,'straw',8)
b.tube([(hx+.0,hy,1.08),(hx+.012,hy,1.05),(hx+.03,hy,1.0),(hx+.015,hy,.965),(hx-.02,hy,.972),(hx-.03,hy,.99)],.006,'iron',10); tetsubin((hx,hy,.70),.115)
# 五德、火箸、灰均
[b.tube([(hx+.30+dx,hy-.30,.30),(hx+.33+dx*1.5,hy-.36,.62)],.0035,'iron',8) for dx in(0,.02)]; az=ashz(-.33,-.33)+.007; b.box((hx-.33,hy-.33,az),(.12,.05,.004),'iron',.001,.6); b.tube([(hx-.33,hy-.33,az+.002),(hx-.36,hy-.365,az+.025),(hx-.482,hy-.482,.462)],.0045,'wood_mid',10)
for k,(dx,dy,rt,m) in enumerate(((1.02,.05,.08,'fabric_zabu_navy'),(-1.02,-.04,-.05,'fabric_zabu_navy'),(.05,1.03,.04,'fabric_zabu_red'),(-.08,-1.03,.1,'fabric_zabu_red'))): cushion((hx+dx,hy+dy,FZ),.58,.58,.125,m,rt,seed=k,puff=True)
tray((hx+.84,hy+.66,FZ+.0005),.30,.22,.0,'lacquer_red'); cup((hx+.78,hy+.65,FZ+.0105),.036,.07,'ceramic_brown'); cup((hx+.90,hy+.69,FZ+.0105),.036,.07,'ceramic_ash'); 
# 彎樑（丸太）
def log(p0,p1,r,sag,seed,m='wood_black'):
    p0,p1=Vector(p0),Vector(p1); n=22; s=random.Random(seed); ph=s.random()*6; pts=[]; rad=[]
    for i in range(n+1): t=i/n; pts.append(p0.lerp(p1,t)+Vector((0,0,sag*math.sin(t*math.pi)+.03*math.sin(t*7+ph)))+(p1-p0).cross(Z).normalized()*(.05*math.sin(t*4+ph))); rad.append(r*(1.08-.22*t)*(1+.05*math.sin(t*11+ph)))
    b.tube(pts,rad,m,22,noise_amp=.10)
log((-3.4,5.0,2.67),(1.65,5.05,2.71),.135,.13,1); log((-3.4,7.0,2.69),(1.65,6.95,2.66),.13,.12,2); log((-.95,4.0,2.76),(-.88,7.95,2.74),.12,.06,3); b.beam((-3.35,6.0,2.86),(1.6,6.0,2.86),.12,.14,'wood_black',.014,seg=.4,warp=.01)
for x in(-2.6,-1.75,.0,.8): b.tube([(x,4.05,2.93),(x+.01,6,2.95),(x-.01,7.9,2.93)],.035,'bamboo_dry',12)
b.tube([(hx-.03,hy,2.62),(hx-.05,hy+.0,2.72)],.03,'straw',10); b.lathe((hx,hy,2.62),[(.03,-.03),(.038,0),(.03,.03)],'straw',14)
# 右牆：菅笠、竹笊、掛鉤橫木
WR=Fr((1.57,0,0),Y,-X); b.bh(WR,4.75,5.95,1.98,.07,.025,.014,'wood_dark',.006)
for u in(4.95,5.35,5.75): b.tube([WR.p(u,1.98,.02),WR.p(u,1.975,.07),WR.p(u,2.0,.085)],.008,'wood_mid',10)
def disk(u,z,r,dep,rings,m):   # 編織圓盤：同心圈+放射
    c=WR.p(u,z,.03); a=WR.a; n=WR.n; S_=lambda t,th:c+(a*math.cos(th)+Z*math.sin(th))*r*t+n*(dep*(1-t))
    b.grid(lambda x,y:S_(max(.01,y),x*6.28318),48,8,m,(r*6.28,r),double=.006,flip=True)
    for i in range(1,rings): t=i/rings; b.tube([S_(t,k/40*6.28318)+n*.0045 for k in range(41)],.0028,m,5,caps=False)
    for k in range(28): b.tube([S_(t,k/28*6.28318)+n*.003 for t in(.03,.35,.7,1.)],.0022,m,5,caps=False,smooth=False)
    b.tube([S_(1.,k/48*6.28318) for k in range(49)],.007,m,8,caps=False)
disk(4.95,1.70,.25,.13,9,'straw'); disk(5.36,1.76,.19,.035,7,'bamboo_dry'); disk(5.75,1.72,.23,.12,9,'straw')
# 茶櫃（左牆 y6.75~7.85）
TF=Fr((-3.32,0,0),Y,X); u0,u1=6.78,7.84; D=.42; H=1.72
for u in(u0,(u0+u1)/2,u1): b.box(TF.p(u,FZ+H/2,D/2),(D,.028,H),'wood_table',.005)
for z in(.03,.50,.86,1.20,H): b.box(TF.p((u0+u1)/2,FZ+z,D/2),(D+(.05 if z==H else 0),u1-u0+(.08 if z==H else 0),.03),'wood_table',.006)
b.boards(TF,u0,u1,FZ,FZ+H,.0,'wood_table',w=.18,t=.012)
for k in range(2):
    a=u0+.02+k*(u1-u0)/2; c=a+(u1-u0)/2-.03; b.bh(TF,a,c,FZ+.265,.41,.018,D-.005,'wood_table',.004); b.frame(TF,a+.03,c-.03,FZ+.10,FZ+.43,D+.006,.03,.012,'wood_table'); b.lathe(TF.p(c-.05 if k==0 else a+.05,FZ+.27,D+.01),[(.014,0),(.016,.006),(.008,.014),(0,.015)],'iron',14,axis=X)
for z,items in((.515,3),(.875,5),(1.215,4)):
    for k in range(items):
        u=u0+.10+(u1-u0-.2)*k/(items-1); c=TF.p(u,FZ+z,D*R.uniform(.4,.65)); m=('ceramic_ash','ceramic_brown','ceramic_green','ceramic_blue','ceramic_white')[(k+int(z*10))%5]
        if items==3: vase(c,R.uniform(.2,.28),R.uniform(.075,.10),m)
        elif items==5: cup(c,.052,.07,m,tea=False); cup(c+Z*.034,.052,.07,m,tea=False) if k%2 else None
        else: kyusu(c,.058,m,R.random()*2-1) if k%2 else b.lathe(c,[(0,0),(.05,0),(.052,.005),(.052,.12),(.05,.125),(.05,.128),(.053,.13),(.053,.17),(.05,.175),(0,.176)],'copper' if k else 'lacquer_red',28)
andon((-2.95,4.42,FZ),.26,.55,'andon_irori'); vase((-3.05,FZ and 5.05,FZ),.42,.15,'ceramic_brown')
# 柴堆（右後角）
woodpile(b,.28,1.48,7.62,FZ,FZ+.84,5)
# 窗（對應外觀的洞）：窗框內側收邊
b.frame(WB,-2.40,-.40,1.15,2.25,.01,.07,.10,'wood_black'); b.frame(WL,5.2,6.6,1.15,2.25,.01,.07,.10,'wood_black')
pendant((.95,6.75,2.36),.32,.28,2.72,'irori_ceiling')
# ================================================ 和室
def fusuma(F,u0,u1,z0,z1,off,hand,mount=None):
    b.bh(F,u0+.012,u1-.012,(z0+z1)/2,z1-z0-.03,.016,off-.004,'plaster_white',.002) if False else b.panel(Fr(F.p(0,0,off+.006),F.a,F.n),u0+.015,u1-.015,z0+.018,z1-.018,0,'plaster_white',cell=.3)
    b.panel(Fr(F.p(0,0,off-.010),F.a,F.n),u0+.015,u1-.015,z0+.018,z1-.018,0,'plaster_white',cell=.3,flip=True)
    for u in(u0+.009,u1-.009): b.bv(F,u,z0,z1,.018,.026,off-.002,'lacquer_black',.004,0)
    for z in(z0+.009,z1-.009): b.bh(F,u0+.01,u1-.01,z,.018,.026,off-.002,'lacquer_black',.004,0)
    b.lathe(F.p(hand,z0+.86,off+.0065),[(.012,.001),(.026,.0012),(.030,.004),(.033,.003),(.034,0)][::-1],'brass',24,axis=F.n)
    if mount:   # 襖絵：淡墨遠山
        for lay,(m,h0,am,of) in enumerate((('screen_art',.62,.30,.0068),('plaster',.40,.22,.0074))):
            g=lambda u:z0+h0+am*(nz(u*.8+lay*5,1.3)+.45*nz(u*2.1+lay*3,4.)+.2*nz(u*5,8.+lay)); b.grid(lambda a,c:F.p(u0+.019+(u1-u0-.038)*a,z0+.02+(g(u0+(u1-u0)*a)-z0)*c,off+of),24,5,m,(u1-u0,.7),flip=F.a.cross(Z).dot(F.n)<0)
for i in range(4): w=4.30/4; fusuma(WT,3.75+i*w,3.75+(i+1)*w+(.02 if i<3 else 0),FZ+.003,2.25,-.02-(.028 if i in(0,3) else 0),3.75+i*w+(w-.07 if i%2==0 else .07),True)
LF=Fr((3.6,0,0),Y,X); fusuma(LF,2.42,3.2-.55,FZ+.003,2.25,.012,2.6) if False else None
fusuma(LF,1.60,2.40,FZ+.003,2.25,.012,2.33) if False else None
# 通大廳的襖（拉開、收在牆前）
for y0_,y1_,hd,o in((1.60,2.385,2.32,.108),(3.975,4.76,4.04,.108)): fusuma(LF,y0_,y1_,FZ+.012,2.245,o,hd,True); b.bh(LF,y0_-.02,y1_+.03,2.262,.035,.05,o,'wood_mid',.004); b.bh(LF,y0_-.02,y1_+.03,FZ+.005,.012,.045,o,'wood_mid',.002)
# 廣緣右側：往檜風呂的木札
WH=Fr((0,1.45,0),X,-Y); b.beam(WH.p(9.12,1.62,.018),WH.p(9.12,2.14,.018),.17,.024,'wood_light',.007,-Y,.3); label('檜風呂',WH.p(9.12,1.88,.0315),.14,'sign_text',(0,-1,0),True); b.tube([WH.p(9.08,2.12,.018),WH.p(9.12,2.19,.012),WH.p(9.16,2.12,.018)],.003,'straw',6)
# 欄間（後牆）：彫り風の組子
for i in range(2):
    a=3.78+i*2.16; c=a+2.10; b.frame(WT,a+.03,c-.03,2.455,2.77,-.02,.03,.04,'wood_mid'); b.panel(WT,a,c,2.43,2.8,-.05,'plaster_white')
    for k in range(-3,24): 
        x0=a+.03+k*.095
        for sg in(1,-1):
            p=(x0,2.455) if sg>0 else (x0,2.77); q=(x0+.315,2.77) if sg>0 else (x0+.315,2.455); lo,hi=a+.03,c-.03
            if q[0]<=lo or p[0]>=hi: continue
            t0=max(0,(lo-p[0])/.315); t1=min(1,(hi-p[0])/.315); P_=lambda t:WT.p(p[0]+.315*t,p[1]+(q[1]-p[1])*t,-.02+sg*.003); b.beam(P_(t0),P_(t1),.010,.006,'wood_light',.0015,-Y,0)
# 床之間
TR=Fr((9.03,0,0),Y,-X); b.panel(TR,1.55,3.5,.55,2.97,0,'plaster',cell=.3); b.panel(TR,3.5,5.12,.45,2.97,0,'plaster',cell=.3)
for y,n in((1.56,Y),(3.44,-Y),(3.56,Y),(5.10,-Y)): b.panel(Fr((0,y,0),X,n),8.2,9.04,.45,2.97,0,'plaster',cell=.3)
b.box((8.62,3.5,1.7),(.80,.10,2.5),'plaster',.004) if False else None
b.beam((8.21,1.55,.505),(8.21,3.46,.505),.09,.13,'lacquer_black',.010,seg=.4); 
for i in range(4): b.beam((8.255+.195*(i+.5),1.56,.548),(8.255+.195*(i+.5),3.44,.548),.193,.03,'wood_table',.002,seg=.4)
pts=[(8.20,3.50,FZ+2.53*i/9) for i in range(10)]; b.tube([Vector(p)+Vector((.012*math.sin(i*1.1),.012*math.cos(i*1.7),0)) for i,p in enumerate(pts)],[.066,.064,.063,.061,.062,.06,.059,.058,.057,.056],'wood_light',22,noise_amp=.10)      # 床柱（磨丸太）
b.beam((8.2,1.55,2.40),(8.2,3.46,2.40),.09,.11,'wood_mid',.007,seg=.4); b.panel(Fr((8.18,0,0),Y,-X),1.55,3.46,2.45,2.97,0,'plaster'); b.panel(Fr((8.22,0,0),Y,X),1.55,3.46,2.45,2.97,0,'plaster')
b.beam((8.2,3.55,2.52),(8.2,5.1,2.52),.09,.10,'wood_mid',.007,seg=.4); b.panel(Fr((8.18,0,0),Y,-X),3.54,5.12,2.56,2.97,0,'plaster')
for y in(1.56,5.08): b.beam((8.2,y,FZ),(8.2,y,2.97),.11,.10,'wood_mid',.008)
kakejiku(TR,2.45,2.28,.46,1.36,'雪月花',.24)
vase((8.72,3.02,.565),.24,.075,'ceramic_ash',[(0,0),(.7,0),(.74,.02),(.6,.3),(.45,.55),(.42,.8),(.6,1),(.54,.99),(.36,.8),(.38,.5),(0,.3)]); b.box((8.72,3.02,.567),(.24,.24,.014),'lacquer_black',.004); ikebana((8.72,3.02,.78),.62,5)
# 香爐
c=Vector((8.66,1.98,.565)); b.box(c+Z*.007,(.17,.17,.012),'wood_dark',.003); b.lathe(c+Z*.014,[(0,.012),(.025,.012),(.03,.016),(.044,.03),(.048,.05),(.044,.066),(.05,.072),(.046,.074),(.03,.088),(.01,.096),(.012,.106),(0,.114)],'ceramic_green',30); [b.lathe(c+Vector((math.cos(a)*.028,math.sin(a)*.028,.014)),[(.004,0),(.007,.006),(.008,.016)],'ceramic_green',10) for a in(0,2.1,4.2)]
# 違棚
for (y0_,y1_,z) in((3.56,4.45,1.42),(4.25,5.10,1.66)): b.beam((8.84,y0_,z),(8.84,y1_,z),.36,.026,'wood_table',.004,seg=.3)
for y in(4.28,4.42): b.beam((8.70,y,1.43),(8.70,y,1.65),.018,.018,'wood_table',.003,seg=0); b.beam((8.98,y,1.43),(8.98,y,1.65),.018,.018,'wood_table',.003,seg=0)
b.beam((8.67,3.56,1.455),(8.67,3.585,1.455),.02,.05,'wood_mid',.004,seg=0); b.beam((8.67,5.075,1.695),(8.67,5.10,1.695),.02,.05,'wood_mid',.004,seg=0)
for z0_,z1_,n in((.48,1.02,4),(2.02,2.42,4)):   # 地袋・天袋
    b.beam((8.78,3.56,z1_+.015),(8.78,5.10,z1_+.015),.52,.032,'wood_table',.005,seg=.4); b.beam((8.78,3.56,z0_-.01),(8.78,5.10,z0_-.01),.52,.03,'wood_table',.005,seg=.4); Fd=Fr((8.55,0,0),Y,-X)
    for i in range(n): w=1.53/n; fusuma(Fd,3.565+i*w,3.565+(i+1)*w,z0_+.006,z1_-.002,0 if i%2 else .02,3.565+i*w+(w-.05 if i%2==0 else .05)) if False else (b.panel(Fr(Fd.p(0,0,.0 if i%2 else .02),Fd.a,Fd.n),3.575+i*w,3.555+(i+1)*w,z0_+.02,z1_-.01,0,'screen_art'),[b.bv(Fd,u,z0_+.006,z1_,.016,.02,.0 if i%2 else .02,'lacquer_black',.003,0) for u in(3.573+i*w,3.557+(i+1)*w)],[b.bh(Fd,3.57+i*w,3.56+(i+1)*w,z,.014,.02,.0 if i%2 else .02,'lacquer_black',.003,0) for z in(z0_+.013,z1_-.007)],b.lathe(Fd.p(3.565+i*w+(w-.06 if i%2==0 else .06),(z0_+z1_)/2,(.0 if i%2 else .02)+.001),[(.016,0),(.015,.003),(.010,.001),(0,.0008)],'brass',18,axis=-X))
cup((8.84,3.82,1.434),.058,.078,'ceramic_brown',tea=False); b.box((8.84,4.10,1.475),(.16,.24,.08),'lacquer_black',.008); b.box((8.84,4.10,1.526),(.165,.245,.022),'lacquer_black',.008); vase((8.86,4.82,1.674),.20,.055,'ceramic_blue'); [b.lathe((8.82,4.55,1.674+k*.018),[(0,0),(.04,0),(.07,.012),(.075,.018),(.07,.017),(.04,.006),(0,.005)],'lacquer_red',26) for k in range(4)]; folded((8.80,4.0,1.055),.26,.34,3,['fabric_navy','fabric_white'],math.pi/2,4); vase((8.82,4.8,1.055),.15,.10,'ceramic_ash',[(0,0),(.5,0),(.9,.3),(1,.6),(.8,.9),(.6,1),(.55,.97),(0,.6)])
# 座卓 + 和室椅 + 茶具
tx,ty=6.85,3.25; T_=FZ+.345
rsweep(b,[(tx-.675,ty,T_-.017),(tx+.675,ty,T_-.017)],.85,.034,.006,'wood_table',uvk=(.8,.6)); b.box((tx,ty,T_-.055),(1.16,.66,.045),'wood_table',.006)
for s in(-1,1):
    for q in(-1,1): rsweep(b,[(tx+s*.56,ty+q*.33,FZ),(tx+s*.545,ty+q*.32,T_-.034)],.075,.075,.006,'wood_table',(0,1,0))
    b.beam((tx+s*.55,ty-.31,FZ+.10),(tx+s*.55,ty+.31,FZ+.10),.03,.05,'wood_table',.006)
for x,y,f,m in((6.52,2.55,.06,'fabric_navy'),(7.20,2.52,-.05,'fabric_navy'),(6.50,3.98,math.pi+.05,'fabric_navy'),(7.22,4.0,math.pi-.10,'fabric_navy')): zaisu(x,y,f,cm=m)
tray((tx-.02,ty+.02,T_),.40,.28,.06,'lacquer_red'); kyusu((tx-.10,ty+.04,T_+.012),.058,'ceramic_brown',-.6); cup((tx+.07,ty-.05,T_+.012),.034,.062,'ceramic_blue'); cup((tx+.13,ty+.05,T_+.012),.034,.062,'ceramic_blue'); b.lathe((tx+.03,ty+.09,T_+.012),[(0,0),(.034,0),(.036,.004),(.036,.075),(.033,.08),(.033,.082),(.037,.084),(.037,.105),(.034,.108),(0,.109)],'copper',28)
for x,y in((6.45,3.05),(7.25,3.46)): b.lathe((x,y,T_),[(0,.003),(.03,0),(.052,.006),(.055,.009),(.05,.010),(.03,.006),(0,.006)],'wood_table',28); cup((x,y,T_+.007),.036,.066,'ceramic_ash')
b.lathe((tx+.38,ty-.08,T_),[(0,.004),(.045,.004),(.05,0),(.055,0),(.09,.018),(.095,.026),(.09,.026),(.055,.012),(0,.010)],'ceramic_white',32)
for dx,dy,m in((-.03,.01,'food'),(.03,.02,'flower_red'),(.0,-.035,'fabric_white')): b.lathe((tx+.38+dx,ty-.08+dy,T_+.011),[(0,0),(.018,.0),(.024,.008),(.023,.02),(.014,.028),(0,.030)],m if m!='fabric_white' else 'plaster_white',18,wob=.08)
b.box((tx-.42,ty+.12,T_+.004),(.15,.21,.006),'plaster_white',.001,.15); b.text('ゆ',(tx-.42,ty+.12,T_+.0085),.07,'sign_text',(0,0,1),(0,-1,0))
pendant((6.0,3.45,2.56),.46,.22,2.95,'washitsu_ceiling'); andon((7.82,1.92,FZ),.25,.58,'andon_washitsu'); andon((3.98,4.78,FZ),.24,.52,'andon_washitsu2')
folded((4.02,4.35,FZ+.03),.34,.28,4,['fabric_navy','fabric_white'],.1,11); tray((4.02,4.35,FZ),.46,.36,.1,'wood_table',.05); b.tube([(3.88,4.35,FZ+.15),(4.0,4.34,FZ+.158),(4.16,4.37,FZ+.15)],.008,'fabric_red',8)
# ================================================ 廣緣：籐椅、圓桌
def rattan(x,y,f):
    M=Matrix.Translation((x,y,FZ))@Matrix.Rotation(f,4,'Z'); t=K(5); m='straw'; n=26
    ring=lambda r,z,a0=0,a1=6.2832,k=n:[(math.cos(a0+(a1-a0)*i/k)*r,math.sin(a0+(a1-a0)*i/k)*r*.96,z) for i in range(k+1)]
    t.tube(ring(.275,.36),.014,m,10,caps=False); t.tube(ring(.262,.335),.010,m,8,caps=False); t.tube(ring(.225,.10),.010,m,8,caps=False)
    for a in(.75,2.39,3.9,5.52): t.tube([(math.cos(a)*.24,math.sin(a)*.23,0),(math.cos(a)*.235,math.sin(a)*.225,.18),(math.cos(a)*.27,math.sin(a)*.26,.36)],.015,m,10)
    top=lambda a:.36+.30+.16*max(0,-math.sin(a))**1.2 if math.sin(a)<.35 else .36+.30*max(0,1-(math.sin(a)-.35)/.5)
    A0,A1=math.pi-.95,2*math.pi+.95; k=44; arc=[]
    for i in range(k+1): a=A0+(A1-A0)*i/k; h=.62+.18*max(0,-math.sin(a))**1.3; r=.315+.03*max(0,-math.sin(a)); arc.append(Vector((math.cos(a)*r,math.sin(a)*r,h)))
    t.tube([(arc[0].x*.86,arc[0].y*1.05,.36)]+arc+[(arc[-1].x*.86,arc[-1].y*1.05,.36)],.015,m,10)
    for i in range(1,k,1):
        a=A0+(A1-A0)*i/k; q=Vector((math.cos(a)*.272,math.sin(a)*.262,.36)); t.tube([q,q.lerp(arc[i],.5)+Vector((math.cos(a),math.sin(a),0))*.012,arc[i]],.0045,m,5,caps=False)
    for w in(.3,.36,.42,.72,.78):
        t.tube([Vector((math.cos(A0+(A1-A0)*i/k)*.272,math.sin(A0+(A1-A0)*i/k)*.262,.36)).lerp(arc[i],w)+Vector((math.cos(A0+(A1-A0)*i/k),math.sin(A0+(A1-A0)*i/k),0))*(.012+(.004 if i%2 else -.004)) for i in range(k+1)],.0036,m,5,caps=False)
    for i in range(-12,13): u=i*.0205; l=math.sqrt(max(0,.265**2-u*u)); t.beam((u,-l,.362+(.002 if i%2 else 0)),(u,l,.362),.017,.003,m,.001,seg=.08); t.beam((-l,u,.364),(l,u,.364+(.002 if i%2 else 0)),.017,.003,m,.001,seg=.08)
    b.merge(t,M); cushion(M@Vector((0,0,.37)),.44,.44,.06,'fabric_beige',f+.1,seed=x,tassel=False)
rattan(4.08,.82,-math.pi/2+.35); rattan(5.22,.80,math.pi/2-.25)
b.lathe((4.66,.72,FZ+.50),[(0,-.012),(.25,-.012),(.262,-.004),(.265,.006),(.258,.014),(0,.014)],'wood_table',48); [b.tube([(4.66+math.cos(a)*.19,.72+math.sin(a)*.19,FZ),(4.66+math.cos(a)*.13,.72+math.sin(a)*.13,FZ+.25),(4.66+math.cos(a)*.18,.72+math.sin(a)*.18,FZ+.49)],.013,'wood_table',12) for a in(.5,2.07,3.64,5.21)]; b.lathe((4.66,.72,FZ+.24),[(.12,-.008),(.13,0),(.12,.008),(.11,0),(.12,-.008)],'wood_table',30)
kyusu((4.62,.80,FZ+.514),.05,'ceramic_ash',2.5); cup((4.76,.66,FZ+.514),.034,.06,'ceramic_white'); cup((4.56,.62,FZ+.514),.034,.06,'ceramic_white')
andon((9.50,1.29,FZ),.22,.48,'andon_hiroen'); vase((8.55,1.29,FZ),.36,.11,'ceramic_blue'); ikebana((8.55,1.29,FZ+.33),.42,33)
pendant((8.6,.75,2.5),.28,.22,2.9,'hiroen_ceiling')
VIEWS=[('close_irori',(-.05,4.78,1.12),(-1.05,6.35,.52),30),('close_wood',(.35,6.35,1.15),(.9,7.5,.80),36),('close_vase',(-2.0,5.9,1.0),(-3.0,5.0,.66),40),('close_cushion',(-1.95,4.30,.98),(-.95,5.0,.47),40),('close_pendant',(.55,6.0,1.25),(.95,6.75,2.36),40),('close_washitsu',(5.55,1.95,1.18),(6.75,3.05,.72),34),('washitsu',(6.6,4.75,1.60),(5.2,-3,.9),20),('irori',(.75,4.55,1.75),(-1.2,6.5,1.0),24),('genkan',(.3,.75,1.65),(-1.2,3.4,1.25),20),('hall',(.6,3.2,1.75),(3.6,2.6,1.1),20),('toko',(5.4,3.9,1.35),(8.9,3.2,1.25),26),('hiroen',(7.6,.95,1.6),(4.2,1.3,.9),24),('irori2',(-.2,5.05,1.0),(-.95,6.1,.6),36),('kotatsu',(1.2,2.9,1.6),(2.8,1.1,.6),26),('getabako',(-.7,1.9,1.5),(1.6,1.1,.75),24),('counter',(-.7,2.1,1.65),(-3.3,2.5,1.3),24),('chadansu',(-1.9,6.1,1.4),(-3.3,7.3,1.15),26),('fusuma',(7.4,3.0,1.6),(3.6,3.4,1.2),24),('hats',(-.6,4.9,1.5),(1.55,5.6,1.5),28),('zaisu',(5.3,4.5,1.3),(6.7,2.9,.7),30)]
if __name__=='__main__':
    args=sys.argv[1:]; sel=[a[2:] for a in args if a.startswith('+:')]; print('interior geo',time.strftime('%H:%M:%S'),{k:len(v['f']) for k,v in b.d.items()},flush=True)
    reset(); export_q('shoji_slide',slide_leaf().build('shoji_slide')); reset(); objs=b.build('interior'); export_q('interior',objs); BR.save_lights('interior',LI)
    if '--shots' in args:
        BR.main_exterior().build('main'); W=(0,)*3; [setattr(o,'location',(x,1.525,.452)) for x in((5.19,6.61) if '--closed' in args else (4.46,8.95)) for o in slide_leaf().build('leaf')]; bpy.context.view_layer.update(); W=(1,.60,.28); ls=[(tuple(l['p']),{'andon':22,'ceiling':45,'irori':30,'hanging':25,'chochin':30}.get(l['kind'],20)*1.0,W if l['kind']!='irori' else (1,.3,.06),.09) for l in LI]
        for n,c,t,L in VIEWS:
            if sel and n not in sel: continue
            with quiet(): preview(f'shots/models/ryokan_{n}.jpg',c,t,L,(1000,760),40,'night',ls,exposure=1.5 if n.startswith(('close_w','close_c')) else .4,ground=-.45)
            print('shot',n,time.strftime('%H:%M:%S'),flush=True)
