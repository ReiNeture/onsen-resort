import sys,os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib'))
from onsen import *
from garden import *
V3=lambda *a: np.array(a,float)
WARM=(1,.56,.24)
def unit(v): v=np.asarray(v,float); return v/(np.linalg.norm(v)+1e-9)
def bez(p0,p1,p2,p3,n):
    t=np.linspace(0,1,n)[:,None]; return (1-t)**3*p0+3*(1-t)**2*t*p1+3*(1-t)*t*t*p2+t**3*p3
def wiggle(pts,amp,freq,seed):
    out=np.array(pts,float); n=len(out)
    for i in range(n):
        q=Vector(out[i]*freq)+Vector((seed*3.7,seed*1.3,seed*2.1)); k=max(0.,math.sin(math.pi*i/(n-1)))**.5 if n>1 else 0; out[i]+=np.array(noise.noise_vector(q)[:])*amp*k
    return out
def tuft_needles(P,D,rng,per,L,spread,up=.25):
    """每個枝端 per 根針：圍繞枝向的錐形、沿枝端一小段長出。"""
    n=len(P); P=np.repeat(P,per,0); D=np.repeat(D,per,0); r=rng.standard_normal((n*per,3)); r-=D*(r*D).sum(1,keepdims=True); r/=np.linalg.norm(r,axis=1,keepdims=True)+1e-9
    a=np.abs(rng.normal(spread,.28,n*per)); N=D*np.cos(a)[:,None]+r*np.sin(a)[:,None]; N[:,2]+=up*rng.random(n*per); s=rng.uniform(-.05,.012,n*per)*L/.07
    return P+D*s[:,None],N,rng.uniform(.72,1.15,n*per)*L
def hero_pine():
    clear(); rng=np.random.default_rng(8); mb=MB(81); H=5.4
    # 幹：微彎 S 形
    zs=np.linspace(0,1,64); trunk=np.stack([.16*np.sin(zs*5.2+.3)*zs**.8+.02*np.sin(zs*17)-.05*zs, .12*np.sin(zs*4.1+1.8)*zs**.7-.11*zs*0, zs*5.02],1); trunk-=trunk[0]
    trad=.092*(1-zs)**.8+.016; trad[:6]*=np.linspace(1.42,1.05,6); mb.tube([(0,0,-.12)]+[tuple(p) for p in trunk],[trad[0]*1.12]+list(trad),'bark_pine',28,noise_amp=.22)
    for k in range(6):  # 根張り
        a=k*1.047+rng.uniform(-.3,.3); c,s=math.cos(a),math.sin(a); l=rng.uniform(.26,.42); mb.tube([(c*.05,s*.05,.24),(c*.13,s*.13,.10),(c*l*.8,s*l*.8,.015),(c*l*1.15,s*l*1.15,-.05)],[.055,.06,.04,.018],'bark_pine',14,noise_amp=.2)
    def tp(z): i=np.clip(z/5.02*63,0,63); k=int(min(i,62)); f=i-k; return trunk[k]*(1-f)+trunk[k+1]*f, trad[k]*(1-f)+trad[k+1]*f
    pads=[(.10,.0,5.14,.44),(-.34,-.1,4.72,.43),(.46,-.12,4.56,.33),(-.46,-.15,4.12,.50),(.60,-.05,4.18,.33),(.66,-.2,3.68,.33),(-.70,-.12,3.46,.56),(.70,.1,3.28,.42),(-1.02,-.15,2.72,.60),(-.12,-.55,2.74,.45),(.64,-.35,2.80,.36),
          (-1.18,-.05,1.98,.52),(.82,-.10,2.08,.55),(.22,-.62,1.60,.48),(-.92,-.25,1.10,.44),(.95,.15,1.30,.42),(-.25,.55,3.95,.46),(.42,.66,3.05,.50),(-.55,.80,2.25,.52),(.35,.80,1.72,.46),(-.2,.42,4.55,.32),(-.15,-.45,3.55,.30),(-.45,-.62,1.95,.36),(.5,-.5,1.05,.32),(.12,-.36,4.32,.30),(-.10,-.42,3.12,.34),(.34,-.45,2.30,.34),(.98,-.05,2.62,.34),(-.78,.25,3.05,.38),(-.62,-.45,1.50,.32),(.28,.1,4.86,.30)]
    r3=np.random.default_rng(44); NP=[];ND=[];NL=[];NO=[];NT=[];TW=[];SA=[];SP=[];SC=[];SR=[];bsC=[];bsR=[];bsA=[]
    for pi,(x,y,z,r) in enumerate(pads):
        c=V3(x,y,z); zb=z-.10-.34*math.hypot(x,y)*rng.uniform(.5,1.); zb=max(.45,min(zb,4.9)); p0,tr=tp(zb); d=unit(c-p0); hd=unit(V3(c[0]-p0[0],c[1]-p0[1],0))
        if pi==0: p0,tr=trunk[-1],trad[-1]
        dist=np.linalg.norm(c-p0); side=np.cross(hd,V3(0,0,1)); mid=p0+hd*dist*.35+V3(0,0,-.05*dist+.04)+side*rng.uniform(-.1,.1)*dist; m2=c-hd*dist*.25+V3(0,0,-.13)
        br=wiggle(bez(p0,mid,m2,c+V3(0,0,-.05*r),14),.045,3.,pi); r0=min(tr*.62,.018+.034*dist); rb=np.linspace(r0,.010,14); mb.tube([tuple(p) for p in br],list(rb),'bark_pine',14,noise_amp=.22)
        for i in range(2,12):  # 主枝上的薄雪線（斷續）
            if rng.random()<.80: bsC.append((br[i]+br[i+1])/2+V3(0,0,rb[i]*.9)); bsR.append((np.linalg.norm(br[i+1]-br[i])*.95,rb[i]*.80+.004,rb[i]*.42+.007)); bsA.append(br[i+1]-br[i])
        # 雲片：不規則橢圓盤，數個葉團
        asp=rng.uniform(.72,.95); ph=math.atan2(hd[1],hd[0]) if dist>.2 else rng.random()*3; n=max(7,int(r*r*54)); L=[]; t=0
        while len(L)<n and t<900:
            t+=1; a=rng.random()*6.283; q=math.sqrt(rng.random())*r*(.86+.14*math.sin(a*3+pi)); lx,ly=q*math.cos(a),q*math.sin(a)*asp
            if all((lx-m[0])**2+(ly-m[1])**2>(r*.27)**2 for m in L): L.append((lx,ly))
        ca,sa=math.cos(ph),math.sin(ph); up=.34*r
        for lx,ly in L:
            q=math.hypot(lx,ly)/r; lc=c+V3(lx*ca-ly*sa,lx*sa+ly*ca,up*(1-q*q*1.5)+rng.uniform(-.035,.035)); rl=rng.uniform(.27,.42)*(r**.5)*.62*(1.12-.32*q)
            j=int(rng.integers(8,14)) ; st=br[min(j,13)]; tw=wiggle(bez(st,st+(lc-st)*.35+V3(0,0,-.03),lc-(lc-st)*.25+V3(0,0,-.05),lc+V3(0,0,-.03),8),.03,6.,lx*9+pi); mb.tube([tuple(p) for p in tw],list(np.linspace(.0105,.0045,8)),'bark_pine',8,noise_amp=.2)
            outw=unit(lc-c+V3(0,0,1e-4)); k=int(96*(rl/.2)**2); az=rng.random(k)*6.283; rr=np.sqrt(rng.random(k)*.86+.14); el=rng.uniform(-.62,.62,k); T=np.stack([np.cos(az)*rr*rl*1.06,np.sin(az)*rr*rl*1.06,el*rl*(1.05-.55*rr)-.10*rl],1)
            dirs=np.stack([np.cos(az)*rr,np.sin(az)*rr,rng.uniform(-.10,.75,k)],1)+outw*.40; dirs/=np.linalg.norm(dirs,axis=1,keepdims=True); P_,N_,LN=tuft_needles(lc+T,dirs,rng,9,.084,.62); NP.append(P_);ND.append(N_);NL.append(LN); NO.append(np.tile(c-V3(0,0,.12),(len(P_),1))); ti=np.clip(.40+.52*np.linalg.norm(T,axis=1)/rl+.30*T[:,2]/rl,.30,1); NT.append(np.repeat(ti,9))
            for q_ in range(0,k,2): tp_=lc+T[q_]; tb=tp_-dirs[q_]*.085; TW.append([tb*.45+(lc+V3(0,0,-.03))*.55,tb,tp_-dirs[q_]*.04,tp_+dirs[q_]*.012])   # 針葉都長在真的小枝上
            for q_ in range(5):  # 葉團內的小枝
                i=int(rng.integers(0,k)); e=lc+T[i]; mb.tube([tuple(lc+V3(0,0,-.03)),tuple((lc+e)/2+V3(0,0,-.035)),tuple(e)],[.0042,.0034,.0022],'bark_pine',6)
            # 積雪：中央一小團，往外沿每根朝上的枝梢分成指狀，針尖從雪緣穿出
            SC.append(lc+V3(0,0,.40*rl)); SR.append((rl*.50,rl*.46,rl*.24)); SA.append(V3(1,0,0)); SP.append(pi); rng.random(11*4)
            for _ in range(12): a=r3.random()*6.283; e=(r3.random()**.6)*.80*rl; s=r3.uniform(.16,.33)*rl; SC.append(lc+V3(math.cos(a)*e,math.sin(a)*e,r3.uniform(.34,.58)*rl-.32*e*e/rl)); SR.append((s*1.15,s,s*r3.uniform(.55,.85))); SA.append(V3(math.cos(a),math.sin(a),0)); SP.append(pi)
            for q_ in range(k):
                hz=math.hypot(T[q_][0],T[q_][1])/rl; e=T[q_][2]/rl+.10-.10*hz
                if e<-.04 or r3.random()>.93: continue
                f=r3.uniform(.55,1.25)*(1.15-.45*hz); d_=dirs[q_]*V3(1,1,.35); d_/=np.linalg.norm(d_); SC.append(lc+T[q_]+d_*r3.uniform(.000,.028)+V3(0,0,.014+.010*r3.random())); SR.append((r3.uniform(.028,.050)*f,r3.uniform(.015,.026)*f,r3.uniform(.011,.021)*f)); SA.append(d_); SP.append(pi)
                if r3.random()<.35: c_=r3.uniform(.004,.009); SC.append(lc+T[q_]+d_*r3.uniform(.03,.07)+r3.normal(0,.010,3)+V3(0,0,.016)); SR.append((c_*1.3,c_,c_)); SA.append(d_); SP.append(pi)
    NP,ND,NL,NO,NT=[np.concatenate(q) for q in(NP,ND,NL,NO,NT)]; n=len(NP); r2=np.random.default_rng(18); nd=blades('needles',NP,ND,NL,r2.uniform(.0028,.0042,n),'needle_pine',r2,NT*r2.uniform(.74,1.,n),NO,.13)
    SC,SR,SA,SP=[np.array(q) for q in(SC,SR,SA,SP)]; sn=[lumps(SC[SP==q],SR[SP==q],.0085,1,A=SA[SP==q],amp=.0055,freq=44.,sub=1,seed=3+q,m='snow_twig',k=6.,maxtris=27000) for q in range(len(pads))]; bs=lumps(bsC,bsR,.012,2,A=bsA,amp=.004,freq=24,sub=2,maxtris=12000,m='snow_twig')
    print('針葉',n,'雪塊',len(SC)); return finish('hero_pine',mb.build('pine')+[nd,tubes('tw',TW,np.tile([.0030,.0026,.0022,.0016],(len(TW),1)),4,'bark_pine')]+sn+[bs])
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def tubes(name,paths,rads,seg,m,flat=1.,lift=0.):
    """大量細枝一次建出：paths=[(k,3)] 同長度 k 的折線。flat/lift 用來做枝上的雪線。"""
    P=np.asarray(paths,float); R=np.asarray(rads,float); n,k,_=P.shape; T=np.gradient(P,axis=1); T/=np.linalg.norm(T,axis=2,keepdims=True)+1e-9
    up=np.zeros_like(T); up[...,2]=1; st=np.abs(T[...,2])>.97; up[st]=(1,0,0); S=np.cross(T,up); S/=np.linalg.norm(S,axis=2,keepdims=True)+1e-9; U=np.cross(S,T)
    th=np.arange(seg)*2*math.pi/seg; V=P[:,:,None]+(S[:,:,None]*np.cos(th)[None,None,:,None]+U[:,:,None]*(np.sin(th)[None,None,:,None]*flat+lift))*R[:,:,None,None]
    L=np.concatenate([np.zeros((n,1)),np.cumsum(np.linalg.norm(np.diff(P,axis=1),axis=2),1)],1); UV=np.stack([np.repeat(L[:,:,None],seg,2),np.broadcast_to(np.arange(seg)*.02,(n,k,seg))],-1)
    b=(np.arange(n)*k*seg)[:,None,None]; j=np.arange(k-1)[None,:,None]*seg; i=np.arange(seg)[None,None,:]; i2=(i+1)%seg; F=np.stack([b+j+i,b+j+i2,b+j+seg+i2,b+j+seg+i],-1).reshape(-1,4); return mesh_np(name,V.reshape(-1,3),F,m,True,UV.reshape(-1,2))
def cedar(seed,H=9.,nb=112,fr=29,vox=.036,snowk=1.,mt_snow=90000,fl=.165,fw=.026,seg=6,namp=.42,ngap=5,wide=1.,card=False):
    """積雪杉：直幹、層層下垂的枝、側枝叢與雪團；輪廓由雜訊與缺口決定，不是圓錐。"""
    clear(); rng=np.random.default_rng(seed); nz=lambda a,b,c=0: noise.noise(Vector((a+seed*7.13,b+seed*3.77,c+seed)))
    lean=rng.uniform(-.018,.018,2)*H; zs=np.linspace(0,1,30); tr=np.stack([lean[0]*zs**1.5+.012*H*np.array([nz(z*2.3,0) for z in zs])*zs,lean[1]*zs**1.5+.012*H*np.array([nz(z*2.3,9) for z in zs])*zs,zs*H*.985],1)
    trr=(.0165*H)*(1-zs)**.85+.012; trr[0]*=1.35; trr[1]*=1.08; mb=MB(seed)
    if card:      # 近看得到樹根：根部外擴、往下埋進雪裡，縱向有粗樹皮的稜
        zz=np.concatenate([[-.35,-.12,0,.06,.14,.25,.40,.60],zs[2:]*H*.985]); fl_=np.interp(zz,[-.35,0,.10,.25,.60],[1.50,1.36,1.16,1.05,1.]); mb.tube([(float(np.interp(z,tr[:,2],tr[:,0])),float(np.interp(z,tr[:,2],tr[:,1])),float(z)) for z in zz],list(np.interp(zz,tr[:,2],(.0165*H)*(1-zs)**.85+.012)*fl_),'bark',44,noise_amp=.26)
        rr_=np.random.default_rng(seed+70)      # 獨立亂數，不影響枝形
        for q in range(7): a=q*.9+rr_.uniform(-.25,.25); c_,s_=math.cos(a),math.sin(a); r_=.0165*H; l=r_*rr_.uniform(1.6,2.7); mb.tube([(c_*r_*.72,s_*r_*.72,.36),(c_*r_*1.05,s_*r_*1.05,.15),(c_*l*.8,s_*l*.8,.02),(c_*l*1.25,s_*l*1.25,-.12)],[r_*.22,r_*.36,r_*.27,r_*.12],'bark',14,noise_amp=.24)
    else: mb.tube([tuple(p) for p in tr],list(trr),'bark',18,noise_amp=.16)
    Rm=rng.uniform(.185,.228)*H*wide; t0=rng.uniform(.05,.12); pw=rng.uniform(.55,.80); az=rng.random()*6.28; gaps=[(rng.uniform(.2,.85),rng.random()*6.28,rng.uniform(.025,.055)) for _ in range(ngap)]
    SB=[];BP=[];BR=[];SP=[];SR_=[];FP=[];FD=[];LC=[];LR=[];LA=[]; k=0
    ts=np.sort(t0+(.985-t0)*rng.random(nb)**.92)
    for t in ts:
        k+=1; az+=2.399+rng.normal(0,.55); a=az%6.283; cut=1.
        for gt,ga,gw in gaps:
            if abs(t-gt)<gw and math.cos(a-ga)>.25: cut=rng.uniform(.25,.55)
        prof=(1-t)**pw*float(sm(t0-.05,t0+.16,t))+.022; ln=Rm*prof*(1+namp*nz(t*9,math.cos(a)*1.6,math.sin(a)*1.6)+rng.normal(0,.13))*cut; ln=max(ln,.018*H)
        i=t*29; i0=int(min(i,28)); p0=tr[i0]*(1-(i-i0))+tr[i0+1]*(i-i0); d=V3(math.cos(a),math.sin(a),0); dr=rng.uniform(.26,.55)*(1-.45*t); rise=rng.uniform(.02,.22)+.45*max(0,t-.82)/.18
        s=np.linspace(0,1,9)[:,None]; side=V3(-d[1],d[0],0); path=p0+d*ln*s+V3(0,0,1)*ln*(rise*s-(dr+rise)*s**2.1+.10*s**6)+side*ln*.10*rng.normal()*s**2; BP.append(path); br=.0042*H*(.35+.65*(ln/Rm))*(1-s[:,0]*.86)*.55; BR.append(br)
        ns=max(5,int(5+13*ln/Rm)); lay=rng.random()<.93
        for q in range(ns+1):
            u=1. if q==ns else rng.uniform(.18,1.)**.85; f=u*8; f0=int(min(f,7)); c=path[f0]*(1-(f-f0))+path[f0+1]*(f-f0); tan=unit(path[f0+1]-path[f0]); sg=1 if q%2 else -1; sl=ln*(.44*(1.08-u)+.10)*rng.uniform(.7,1.25)+.012*H; sd=unit(tan*rng.uniform(.5,1.0)+side*sg*(0 if q==ns else rng.uniform(.6,1.1))+V3(0,0,rng.uniform(-.25,.12)))
            w=np.linspace(0,1,4)[:,None]; sp=c+sd*sl*w+V3(0,0,-1)*sl*rng.uniform(.18,.5)*w**2; SP.append(sp); SR_.append(np.linspace(.0010*H,.0004*H,4))
            SB.append((sp,sl,lay,tr[i0],t,q==ns))
            m=max(8,int(fr*sl/(.05*H)*.62)); x=rng.random(m)**.8; g=x*3; g0=np.minimum(g.astype(int),2); fp=sp[g0]*(1-(g-g0))[:,None]+sp[g0+1]*(g-g0)[:,None]; st=unit(sp[3]-sp[0]); sv=unit(np.cross(st,V3(0,0,1))); ss=rng.choice([-1.,1.],m); y=rng.random(m)**.8; wl=(.40*sl*(1.05-.65*x)+.004*H)*y   # 三級小枝：往兩側下垂的羽狀簇
            fp=fp+sv*(ss*wl)[:,None]+st*(wl*.55)[:,None]+V3(0,0,-1)*(wl*(.25+.55*y))[:,None]; dv=rng.standard_normal((m,3)); dv/=np.linalg.norm(dv,axis=1,keepdims=True)+1e-9; fd=st*rng.uniform(.5,.9,m)[:,None]+sv*(ss*rng.uniform(.2,.8,m))[:,None]+dv*.48; fd[:,2]-=rng.uniform(.1,.6,m); FP.append(fp); FD.append(fd)
            if lay and rng.random()<.62*snowk:
                wd=rng.uniform(.0060,.0105)*H*(.7+.3*min(1,sl/(.05*H)))
                for g in(.3,.78): LC.append(c+(sp[3]-c)*g+V3(0,0,wd*.55-sl*.04)); LR.append((sl*.34,wd*rng.uniform(.8,1.25),wd*rng.uniform(.42,.62))); LA.append(sp[3]-c)
        if lay and ln>.05*H:
            for q in range(3,8):
                if rng.random()<.8*snowk: wd=rng.uniform(.006,.0095)*H; LC.append((path[q]+path[q+1])/2+V3(0,0,wd*.6)); LR.append((ln/8*.85,wd,wd*.65)); LA.append(path[q+1]-path[q])
    top=tr[-1]; 
    for _ in range(26): FP.append(top[None]+V3(0,0,-rng.uniform(0,.05)*H)); FD.append(unit(V3(rng.normal(0,.5),rng.normal(0,.5),1.))[None])
    LC.append(top+V3(0,0,-.012*H)); LR.append((.006*H,.006*H,.011*H)); LA.append(V3(1,0,0))
    if card: return mb.build('c')+[tubes('br',BP,BR,seg,'bark'),tubes('sh',SP,SR_,3,'bark')]+cedar_cards(SB,BP,BR,top,H,seed,snowk)
    FP=np.concatenate(FP);FD=np.concatenate(FD); n=len(FP); L=rng.uniform(.6,1.2,n)*fl*H/9; nd=needles('fol',FP,FD,L,rng.uniform(.7,1.2,n)*fw*H/9,'leaf_dark',rng,.12)
    sn=lumps(LC,LR,vox*H/9,2,A=LA,amp=.012*H/9,freq=9*9/H,sub=1,seed=seed,maxtris=mt_snow)
    return mb.build('c')+[tubes('br',BP,BR,seg,'bark'),tubes('sh',SP,SR_,4,'bark'),nd,sn]
def cedar_cards(SB,BP,BR,top,H,seed,snowk):
    """掃描枝葉卡片縮到接近實物大小（約 30 cm 一枝），同一處兩張互相斜插、各自彎折，看不出平面；雪是一團團壓在枝上的實體。"""
    r=np.random.default_rng(seed+900); r2=np.random.default_rng(seed+901); P=[];D=[];N=[];L=[];K=[];O=[];T=[];S=[]; C=[];R=[];A=[]; ld=lambda p:noise.noise(Vector((p*1.15).tolist()))*1.0+noise.noise(Vector((p*3.1).tolist()))*.55
    def card(p,d,n,l,k,o,t,s=False):
        s=bool(s and unit(n)[2]>.55); S.append(s)
        if s:      # 雪從枝心往葉尖漸薄、分岔成指狀，和葉面上的雪連在一起
            u_=unit(d); w_=unit(np.cross(u_,V3(0,0,1))+1e-6)
            for f_,w0 in((.14,.034),(.34,.027),(.54,.020),(.74,.014)):
                if r2.random()<.80: g0_=r2.uniform(.70,1.3); C.append(p+u_*l*f_+w_*r2.normal(0,.10+.16*f_)*l*.5+V3(0,0,.006-.03*f_*f_)); R.append((w0*1.9*g0_,w0*.95*g0_,w0*.50*g0_)); A.append(u_+w_*r2.normal(0,.5))
        P.append(p);D.append(d);N.append(n);L.append(l);K.append(k);O.append(o);T.append(t)
    for sp,sl,lay,ax,t,last in SB:
        d=unit(sp[3]-sp[0]); sv=np.cross(d,V3(0,0,1)); sv=unit(sv) if np.linalg.norm(sv)>.1 else V3(1,0,0); k=max(2,int(math.ceil(sl/.15))); c0=V3(ax[0],ax[1],sp[0][2]-.35)
        for j in range(k):
            g=3*(j/k); g0=min(int(g),2); p=sp[g0]*(1-(g-g0))+sp[g0+1]*(g-g0); e=unit(sp[min(3,g0+1)]-sp[g0]); nu=np.cross(sv,e); nu=nu*np.sign(nu[2]+1e-6); l=r.uniform(.26,.38); rad=np.hypot(*(p-ax)[:2]); tn=float(np.clip(.34+.36*rad+.25*(j/k),.30,1.)*r.uniform(.75,1.)); ro=r.normal(0,.35)
            q=p+(sp[3]-sp[0])*.5/k; g_=(ld(q)+.47*snowk) if lay else 0.; wet=g_>.22 and abs(e[2])<.88
            for w in(ro-.42,ro+.42): card(p-e*.03,e+sv*r.normal(0,.16)+V3(0,0,-.12),nu*math.cos(w)+sv*math.sin(w),l*r.uniform(.85,1.1),r.choice([0,1,1,2]),c0,tn*r.uniform(.85,1.),wet and r.random()<.50)
            for sg_ in(-1,1):
                if r.random()<.85: w=r.uniform(.1,.8)*sg_; q=p+(sp[3]-sp[0])*r.uniform(.0,1.)/k; card(q,e*r.uniform(.5,.9)+sv*sg_*r.uniform(.5,1.)+V3(0,0,-r.uniform(.15,.60)),nu*math.cos(w)+sv*math.sin(w),l*r.uniform(.60,.95),r.choice([0,2,3,3,4]),c0,tn*r.uniform(.74,.98),wet and r.random()<.6)
            # 一團團的雪：受力大的枝整段壓滿，別處幾乎沒有
            if lay and g_>.12 and abs(e[2])<.88:
                g_=min(g_,1.); m=int(2+3*g_)
                for _ in range(m): f=r.uniform(.60,1.3)*(.55+.60*g_)*(1.1-.35*j/k); C.append(q+e*r.uniform(-.09,.12)+sv*r.normal(0,.060)+V3(0,0,.016+.016*g_)); R.append((r.uniform(.034,.070)*f,r.uniform(.022,.044)*f,r.uniform(.013,.027)*f)); A.append(e*V3(1,1,.8)+sv*r.normal(0,.45))
                if r.random()<.5: f=r.uniform(.008,.016); C.append(q+r.normal(0,.06,3)+V3(0,0,.03)); R.append((f*1.3,f,f)); A.append(e)
    for q in range(34): a=q*2.4; e=V3(math.cos(a)*.6,math.sin(a)*.6,r.uniform(.2,1.4)); card(top+V3(0,0,-.022*q),e,V3(-math.sin(a),math.cos(a),.2),.20+.006*q,r.choice([2,3]),top-V3(0,0,1),.95)
    out=cards('fir',P,D,N,L,K,.20,.30,T,2,2,out=np.array(O),snow=np.array(S),T=.10,sg=3)
    for path,br in zip(BP,BR):      # 主枝上連續的雪
        ln=np.linalg.norm(path[-1]-path[0])
        for q in range(1,8):
            if ln>.05*H and ld(path[q])>-.35 and r.random()<.85*snowk: [(C.append(path[q]*(1-f_)+path[q+1]*f_+V3(r.normal(0,.014),r.normal(0,.014),br[q]*.8+.008)),R.append((r.uniform(.035,.075),r.uniform(.018,.044),r.uniform(.012,.030))),A.append(path[q+1]-path[q]+r.normal(0,.05,3)*ln)) for f_ in np.arange(r2.uniform(0,.3),1.,.085/max(ln/8,.03)) if r2.random()<.78]
    C.append(top+V3(0,0,-.03)); R.append((.05,.05,.07)); A.append(V3(1,0,0)); sn=lumps(C,R,.0135,1,A=A,amp=.0095,freq=30,sub=1,seed=seed,maxtris=620000,k=9.,m='snow_twig',low=.55)
    print('杉葉卡片',len(P),'雪塊',len(C)); return out+[sn]
def cedar_near(i):
    o=cedar([0,31,58][i],9.+.4*(i-1),nb=128,fr=44,vox=.040,mt_snow=58000,seg=5,fl=.115,fw=.016,namp=.34,ngap=2,wide=1.12,snowk=1.15,card=True); return finish(f'cedar_near_{i}',o)
def impostors():
    from PIL import Image
    from scipy import ndimage as nd
    W,Hh=512,1024; C=np.zeros((Hh,W*6,4),np.uint8); N=C.copy(); S=os.environ.get('TEMP','.')
    par=[(31,150,30),(47,120,34),(58,175,26),(63,105,36),(79,140,30),(92,165,28)]
    for k,(sd,nb,fr) in enumerate(par):
        H=9.; objs=cedar(sd,H,nb=nb,fr=int(fr*3.6),vox=.034,snowk=[1,.9,1.05,.8,.95,.85][k],mt_snow=None,fl=.085,fw=.0125); a=[]
        for o in objs: v=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',v); a.append(v.reshape(-1,3))
        al=np.concatenate(a); mx=np.abs(al[:,0]).max(); zt=al[:,2].max(); sc=cycles(56,(W,Hh)); sc.render.film_transparent=True; ort=zt/.96; sx=min(1.,ort*.5*.49/ (mx/1.)) if mx>ort*.25*.98 else 1.; sx=min(1.,ort*.25*.98/mx)
        for o in objs: o.scale=(sx,1,1)
        cd=bpy.data.cameras.new('o'); cd.type='ORTHO'; cd.ortho_scale=ort; cd.clip_end=100; co=bpy.data.objects.new('o',cd); co.location=(0,-30,ort/2); co.rotation_euler=(math.pi/2,0,0); sc.collection.objects.link(co); sc.camera=co
        w=bpy.data.worlds.new('w'); w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(1,1,1,1); bg.inputs[1].default_value=1.; sc.world=w; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.view_settings.exposure=0
        def rend(fn):
            sc.render.filepath=fn
            with GpuLock(): bpy.ops.render.render(write_still=True)
            return np.asarray(Image.open(fn).convert('RGBA'))
        sc.view_settings.view_transform='Standard'; c=rend(S+f'/tree_c{k}.png')
        for o in objs:
            leaf='leaf' in o.data.materials[0].name; nm='nm_leaf' if leaf else 'nm_plain'; m=bpy.data.materials.get(nm)
            if not m:
                m=bpy.data.materials.new(nm); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); A=nt.nodes.new; Lk=nt.links.new; g=A('ShaderNodeNewGeometry'); out=A('ShaderNodeOutputMaterial'); em=A('ShaderNodeEmission'); src=g.outputs['Normal']
                if leaf:
                    f=A('ShaderNodeVectorMath'); f.operation='MULTIPLY'; f.inputs[1].default_value=(1,1,0); Lk(g.outputs['Position'],f.inputs[0]); q=A('ShaderNodeVectorMath'); q.operation='NORMALIZE'; Lk(f.outputs[0],q.inputs[0]); ad=A('ShaderNodeVectorMath'); ad.operation='ADD'; Lk(q.outputs[0],ad.inputs[0]); Lk(src,ad.inputs[1]); q2=A('ShaderNodeVectorMath'); q2.operation='NORMALIZE'; Lk(ad.outputs[0],q2.inputs[0]); src=q2.outputs[0]
                sp=A('ShaderNodeSeparateXYZ'); Lk(src,sp.inputs[0]); cm=A('ShaderNodeCombineXYZ'); Lk(sp.outputs[0],cm.inputs[0]); Lk(sp.outputs[2],cm.inputs[1]); mi=A('ShaderNodeMath'); mi.operation='MULTIPLY'; mi.inputs[1].default_value=-1; Lk(sp.outputs[1],mi.inputs[0]); Lk(mi.outputs[0],cm.inputs[2])
                ma=A('ShaderNodeVectorMath'); ma.operation='MULTIPLY_ADD'; ma.inputs[1].default_value=(.5,.5,.5); ma.inputs[2].default_value=(.5,.5,.5); Lk(cm.outputs[0],ma.inputs[0]); Lk(ma.outputs[0],em.inputs[0]); Lk(em.outputs[0],out.inputs[0])
            o.data.materials[0]=m
        bg.inputs[1].default_value=0; sc.view_settings.view_transform='Raw'; sc.cycles.samples=24; sc.cycles.use_denoising=False; n=rend(S+f'/tree_n{k}.png')
        for dst,im in((C,c),(N,n)):
            im=im.copy(); al_=c[...,3]; idx=nd.distance_transform_edt(al_<90,return_distances=False,return_indices=True); im[...,:3]=im[...,:3][idx[0],idx[1]]; im[...,3]=al_; dst[:,k*W:(k+1)*W]=im
        vis=c[c[...,3]>128][:,:3].astype(float).mean(1); print('TREE',k,'tris',tris(objs),'sx',round(sx,2),'snow%',round(float((vis>110).mean()),2),'cover',round(float((c[...,3]>128).mean()),2),flush=True)
        sc.render.film_transparent=False; sc.render.image_settings.color_mode='RGB'
        Image.fromarray(C).save(ROOT+'/public/tex/trees_color.png'); Image.fromarray(N).save(ROOT+'/public/tex/trees_normal.png')
    bg_=Image.new('RGBA',(W*6,Hh),(58,72,96,255)); bg_.alpha_composite(Image.fromarray(C)); bg_.convert('RGB').resize((1536,512)).save(ROOT+'/shots/models/garden_trees_color.jpg',quality=92); Image.fromarray(N).convert('RGB').resize((1536,512)).save(ROOT+'/shots/models/garden_trees_normal.jpg',quality=90); return []
def leaves(name,P,D,L,W,rng,m='leaf_dark'):
    """常綠小葉：菱形、沿中脈微折、正反兩面都有。"""
    P=np.asarray(P,float); D=np.asarray(D,float); D=D/(np.linalg.norm(D,axis=1,keepdims=True)+1e-9); n=len(P); a=rng.standard_normal((n,3))+np.array([0,0,1.2]); S=np.cross(D,a); S/=np.linalg.norm(S,axis=1,keepdims=True)+1e-9; U=np.cross(S,D); L=np.broadcast_to(L,(n,))[:,None]; W=np.broadcast_to(W,(n,))[:,None]
    V=np.stack([P,P+D*L*.42+S*W*.5+U*W*.20,P+D*L-U*W*.35,P+D*L*.42-S*W*.5+U*W*.20],1); o=np.arange(n)[:,None]*4; f=np.array([[0,1,2],[0,2,3]]); F=np.concatenate([(o[:,None]+f[None]).reshape(-1,3)]); F2=np.concatenate([F,F[:,::-1]+n*4]); return mesh_np(name,np.concatenate([V.reshape(-1,3)]*2),F2,m,True,np.tile(np.array([[0,0],[.5,.1],[1,0],[.5,-.1]]),(n*2,1)))
def pinnate(rng,base,d,ln,rad,n,drp,flat=.9):
    """一根大枝：主軸往外伸、被雪壓得末端下垂，兩側羽狀分出小枝（冷杉、伽羅木的長法）。回傳 [(路徑, 半徑)]，第 0 根是主軸。"""
    d=unit(d); up=V3(0,0,1); s=np.linspace(0,1,8)[:,None]; sv=unit(np.cross(d,up)+1e-6); ax=base+d*ln*s-up*ln*drp*s**2.2+sv*ln*rng.normal(0,.07)*s**2; ax=wiggle(ax,.05*ln,3.5/ln,rng.random()*50); out=[(ax,rad)]
    for q in range(n):
        u=.16+.80*(q+rng.uniform(0,.7))/n; f=u*7; f0=int(min(f,6)); c=ax[f0]*(1-(f-f0))+ax[f0+1]*(f-f0); t=unit(ax[f0+1]-ax[f0]); sg=1 if q%2 else -1; side=unit(np.cross(t,up)); nu=np.cross(side,t); an=rng.uniform(.65,1.05); e=t*math.cos(an)+side*sg*math.sin(an)*flat+nu*rng.normal(.10,.24); l=ln*(.52*(1.08-u)+.09)*rng.uniform(.75,1.25); w=np.linspace(0,1,5)[:,None]; out.append((c+unit(e)*l*w+t*l*.16*w**2-up*l*rng.uniform(.06,.26)*w**2,rad*.42))
    return out
def on(path,u):
    f=np.asarray(u)*(len(path)-1); i=np.minimum(f.astype(int),len(path)-2); w=(f-i)[:,None]; return path[i]*(1-w)+path[i+1]*w, path[i+1]-path[i]
def shrub(i):
    """1、2：被雪壓低的常綠針葉灌木；3：落葉後的細枝叢。"""
    return shrub_bare(i) if i==3 else shrub_green(i)
def shrub_green(i):
    clear(); rng=np.random.default_rng(1300+i); Hs=[.60,.84][i-1]; Rx,Ry=[(.56,.50),(.70,.57)][i-1]; nb=[128,172][i-1]
    lobe=lambda a,e: 1+.26*noise.noise(Vector((math.cos(a)*1.3+i*3,math.sin(a)*1.3,e*1.1+i)))+.10*noise.noise(Vector((math.cos(a)*3.6+i,math.sin(a)*3.6,e*3)))
    TW=[];TR=[];ST=[];SR=[]; SH=[]     # SH: (小枝路徑, 大枝編號, 高度比)
    for b in range(nb):
        g=(b+.5)/nb; a=b*2.39996+rng.normal(0,.35); e=math.asin(np.clip((1-g)**.95*1.0,0,1)); f=(.45+.55*lobe(a,e))*(rng.uniform(.88,1.04) if b%3 else rng.uniform(.62,.84) if b%2 else rng.uniform(.40,.62)); tip=V3(math.cos(a)*math.cos(e)*Rx,math.sin(a)*math.cos(e)*Ry,Hs*(.10+.90*math.sin(e)))*f
        r_=.02+.10*rng.random(); root=V3(math.cos(a)*r_,math.sin(a)*r_,-.05); ln=rng.uniform(.26,.36)*(Rx/.6); hd=unit(V3(math.cos(a),math.sin(a),0)); d=unit(hd*(1.05-.80*math.sin(e)**2)+V3(rng.normal(0,.20),rng.normal(0,.20),.06+.50*math.sin(e)**2)); drp=rng.uniform(.16,.40)*(1-.35*math.sin(e)); base=tip-d*ln+V3(0,0,drp*ln); base[2]=max(base[2],.02)
        ST.append(bez(root,root+V3(0,0,.30*Hs)+hd*.04,base-d*.10*Rx-V3(0,0,.05),base,8)); SR.append(np.linspace(.0062,.0034,8))
        for q,(p,r) in enumerate(pinnate(rng,base,d,ln,.0034,int(rng.integers(11,16)),drp)): SH.append((p,b,math.sin(e))); (TW if len(p)==5 else ST).append(p); (TR if len(p)==5 else SR).append(np.linspace(r,r*.45,len(p)))
    # 每根小枝兩側排扁平短針葉，略往上翹；內側的比較暗
    P=[];D=[];U=[];N1=[];T1=[];O=[]; bnd=np.array([Rx,Ry,Hs]); C0=V3(0,0,Hs*.22)
    for p,b,h in SH:
        l=np.linalg.norm(np.diff(p,axis=0),axis=1).sum(); n=max(10,int(l/.0021)); u=np.linspace(.06,1.,n); c,t=on(p,u); t=t/np.linalg.norm(t,axis=1,keepdims=True); sd=np.cross(t,[0,0,1.]); sd/=np.linalg.norm(sd,axis=1,keepdims=True)+1e-9; nu=np.cross(sd,t); sg=np.where(np.arange(n)%2,1.,-1.); an=rng.uniform(.75,1.15,n)*(1-.50*np.clip((u-.86)/.14,0,1)); ph=rng.normal(.30,.42,n); dd=t*np.cos(an)[:,None]+(sd*(sg*np.cos(ph))[:,None]+nu*np.sin(ph)[:,None])*np.sin(an)[:,None]
        P.append(c);D.append(dd);U.append(nu);N1.append(rng.uniform(.017,.027,n)*(1-.25*np.clip((u-.8)/.2,0,1))); T1.append(np.clip(.36+.70*np.linalg.norm((c-C0)/bnd,axis=1)**1.2,.25,1)*rng.uniform(.78,1.,n)*(.86+.14*u)); O.append(np.tile(C0,(n,1)))
    P,D,U,N1,T1,O=[np.concatenate(q) for q in(P,D,U,N1,T1,O)]; n=len(P); mk=lambda s_,wk,lk:blades('needles',P[s_],D[s_],N1[s_]*lk,rng.uniform(.0021,.0029,len(P[s_]))*wk,'needle_fir',rng,T1[s_],O[s_],.10,.5,U[s_])
    C,R_,A=press_snow(rng,[(p,h) for p,b,h in SH],bnd,.052 if i==1 else .058)
    for q in range(0,len(ST),2): p=ST[q]; [ (C.append((p[j]+p[j+1])/2+V3(0,0,.006)),R_.append((np.linalg.norm(p[j+1]-p[j])*.6,.007,.006)),A.append(p[j+1]-p[j])) for j in range(3,7) if abs(unit(p[j+1]-p[j])[2])<.7 and rng.random()<.6 ]
    snow=lambda vox,mt:lumps(C,R_,vox,1,A=A,amp=.0042,freq=52,sub=1,seed=i,maxtris=mt,k=6.,m='snow_twig',low=.55); st=[tubes('st',ST,SR,6,'bark'),tubes('tw',TW,TR,3,'bark')]
    print('灌木',i,'針葉',n,'雪塊',len(C)); hi=finish(f'shrub_snow_{i}',[mk(slice(None),1.,1.)]+st+[snow(.0075,None)]); clear()
    s_=rng.random(n)<.27; finish(f'shrub_snow_{i}_lod',[mk(s_,1.9,1.08),tubes('st',ST,SR,3,'bark'),snow(.0095,46000)]); clear()
    s_=rng.random(n)<.09; finish(f'shrub_snow_{i}_far',[mk(s_,3.4,1.12),tubes('st',ST[::2],SR[::2],3,'bark'),snow(.017,8000)]); clear(); return []
def press_snow(rng,SH,bnd,sz):
    """雪只落在上方沒被擋住的枝條，一團團壓著：同一大枝的雪連在一起，邊緣順著小枝伸出指狀。"""
    X=[];T=[];Wt=[]
    for p,h in SH:
        k=max(2,int(np.linalg.norm(p[-1]-p[0])/.022)); u=np.linspace(.10,.88,k); c,t=on(p,u); X.append(c);T.append(t);Wt.append(u)
    X,T,Wt=[np.concatenate(q) for q in(X,T,Wt)]; T/=np.linalg.norm(T,axis=1,keepdims=True); from scipy.spatial import cKDTree
    kd=cKDTree(X[:,:2]); ex=np.array([math.exp(-.045*np.sum(X[j,2]>X[q,2]+.045)) for q,j in enumerate(kd.query_ball_point(X[:,:2],.034))]); hh=np.clip(X[:,2]/bnd[2],0,1)*np.clip(1.15-.55*np.hypot(X[:,0]/bnd[0],X[:,1]/bnd[1])**2,0,1); cl=np.array([noise.noise(Vector((x*7.5).tolist()))*.9+noise.noise(Vector((x*17).tolist()))*.45 for x in X]); w=ex*(1-np.clip((np.abs(T[:,2])-.62)/.3,0,1))*np.clip(.86+1.55*cl*(1.15-.75*hh)+.62*(hh-.42),0,1.7); C=[];R=[];A=[]
    for x,t,g,u in zip(X,T,w,Wt):
        if g<.42: continue
        g=min(g,1.35); f=rng.uniform(.60,1.35)*(1.15-.62*u); C.append(x+V3(rng.normal(0,.004),rng.normal(0,.004),.006+sz*.16*g)); R.append((sz*.52*f*g**.6,sz*.46*f*g**.6,sz*.25*f*g)); A.append(t*V3(1,1,.7))
        if rng.random()<.12: c=rng.uniform(.003,.006); C.append(x+rng.normal(0,.014,3)+V3(0,0,.012)); R.append((c*1.3,c,c)); A.append(t)
    return C,R,A
def shrub_bare(i):
    clear(); rng=np.random.default_rng(1310+i); out=[]; H=1.12
    for k in range(17): a=k*2.4+rng.normal(0,.3); r_=.05+.07*rng.random(); e=rng.uniform(.10,.62); branchy(rng,V3(math.cos(a)*r_,math.sin(a)*r_,-.05),V3(math.cos(a)*e,math.sin(a)*e,1),.46*rng.uniform(.75,1.15),.0060*rng.uniform(.75,1.2),0,4,out,8,.012,.62,(3,4),.17,.055,(.50,.80))
    z=np.percentile(np.concatenate([p[:,2] for p,_,_ in out]),99.6); f=H/z; out=[(p*f*np.array([.92,.88,1]),r*f**.5,l) for p,r,l in out]; o=limbs('bare',out,'bark_twig',i,rmin=.0008,sk=(1.0,.0026))
    C=[];R=[];A=[]      # 枝杈處與較平的枝條上，雪堆成小團
    for P,r,l in out:
        for j in range(len(P)-1):
            d=P[j+1]-P[j]; L_=np.linalg.norm(d); fl=1-abs(d[2])/L_; 
            if P[j][2]<.10 or rng.random()>((.50 if j==0 else .09)*fl**1.2): continue
            w=rng.uniform(.0034,.0070)*(.6+.7*fl)*(1.35 if j==0 else 1); C.append(P[j]+d*rng.uniform(.2,.8)+V3(0,0,r[j]+w*.35)); R.append((L_*rng.uniform(.55,1.15),w,w*rng.uniform(.7,1.05))); A.append(d)
    print('細枝',len(out),'雪團',len(C)); mk=lambda v,mt:lumps(C,R,v,1,A=A,amp=.0022,freq=60,sub=1,seed=i,maxtris=mt,k=6.,m='snow_twig',low=.7); finish(f'shrub_snow_{i}',o+[mk(.0052,None)]); clear()
    finish(f'shrub_snow_{i}_lod',limbs('bare',[(P[::2] if len(P)>6 else P,np.maximum((r[::2] if len(P)>6 else r)*1.2,.0018),l) for P,r,l in out if l<4 or rng.random()<.45],'bark_twig',i,rmin=.0018,seg=(4,3,3,3,3),sk=(1.0,.0030))+[mk(.011,6000)]); clear()
    pick=lambda P:P[[0,len(P)//2,-1]]; finish(f'shrub_snow_{i}_far',limbs('bare',[(pick(P),np.maximum(pick(r)*1.4,.0028),l) for P,r,l in out if l<3 or rng.random()<.38],'bark_twig',i,rmin=.0028,seg=(3,3,3,3,3),sk=(1.0,.0036))); clear(); return []
def branchy(rng,p,d,l,r,lv,mx,out,k=6,droop=0.,spread=.55,nk=(3,5),wob=.13,up=.05,shr=(.55,.80)):
    path=[p]; q=np.array(p,float); dd=unit(d); 
    for _ in range(k): dd=unit(dd+rng.normal(0,wob,3)+V3(0,0,up-droop*lv)); q=q+dd*l/k; path.append(q)
    r1=r*(.60 if lv<mx else .35); out.append((np.array(path),np.linspace(r,r1,k+1),lv))
    if lv>=mx: return
    n=int(rng.integers(nk[0],nk[1]+1)); sgn=1
    for c in range(n):
        last=c==n-1; j=k if last else int(rng.integers(max(1,k//3),k+1)); base=path[j]; t=unit(path[j]-path[j-1]); a=rng.standard_normal(3); a-=t*(a@t); a=unit(a); an=rng.uniform(.15,.35) if last else rng.uniform(spread*.7,spread*1.45); nd_=t*math.cos(an)+a*math.sin(an)
        rr=np.linspace(r,r1,k+1)[j]; branchy(rng,base,nd_,l*rng.uniform(*shr),rr*(.92 if last else rng.uniform(.45,.66)),lv+1,mx,out,k if lv<2 else max(3,k-1-lv//2),droop,spread,nk,wob,up,shr)
def limbs(name,out,m,seed,rmin=.0016,snow=True,seg=None,sk=(.80,.0072)):
    objs=[]; rng=np.random.default_rng(seed); g={}
    for P,R,lv in out: g.setdefault((len(P),lv),[]).append((P,np.maximum(R,rmin)))
    for (k,lv),L in g.items():
        n_=seg[min(lv,4)] if seg else {0:20,1:12,2:8,3:6}.get(lv,4); objs.append(tubes('b',[x[0] for x in L],[x[1] for x in L],n_,m))
        if not snow: continue
        S=[];SR=[]
        for P,R in L:
            P=np.array(P); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; h=np.clip(1.18-np.abs(T[:,2])*1.25,0,1)**.7; q=(np.minimum(R*sk[0],.026)+sk[1])*h*np.array([.72+.55*noise.noise(Vector(p*7)) if 1 else 1 for p in P]); 
            if h.max()<.15 or rng.random()<.05: continue
            q=np.maximum(q,.0004); S.append(P+np.array([0,0,1.])*(R*.62+.002)[:,None]); SR.append(q)
        if S: objs.append(tubes('s',S,SR,(6 if lv<2 else 5 if lv<4 else 4) if not seg else 3,'snow',.95,.42))
    return objs
def bare(i):
    clear(); rng=np.random.default_rng([0,415,427][i]); H=[0,4.4,5.8][i]; out=[]
    if i==1:   # 株立（多幹）
        for a in(.3,2.2,4.1,5.4): branchy(rng,V3(math.cos(a)*.07,math.sin(a)*.07,-.08),V3(math.cos(a)*.34,math.sin(a)*.34,1),1.55*rng.uniform(.8,1.1),.040,0,4,out,9,.010,.68,(3,5),.115,.050,(.50,.78))
    else: branchy(rng,V3(0,0,-.1),V3(.05,0,1),1.9,.100,0,5,out,10,.012,.74,(4,4),.105,.06,(.54,.82))
    z=max(p[:,2].max() for p,_,_ in out); f=H/z; out=[(p*f,r*f**.5,l) for p,r,l in out]; return finish(f'bare_tree_{i}',limbs('bare',out,'bark',i))
def frame_branch():
    """根端在原點、往 +X 伸 3 m、微微下垂。"""
    clear(); rng=np.random.default_rng(77); out=[]
    branchy(rng,V3(0,0,.0),V3(1,.05,.10),1.75,.030,0,4,out,14,.010,.55,(3,5),.065,-.010,(.40,.66)); branchy(rng,V3(-.05,.05,.12),V3(1,-.1,-.32),1.45,.019,0,4,out,13,.012,.55,(3,5),.07,-.008,(.40,.66))
    x=np.percentile(np.concatenate([p[:,0] for p,_,_ in out]),99.7); f=3./x; out=[(p*f,r*f**.5,l) for p,r,l in out]; return finish('branch_frame',limbs('bf',out,'bark',7))
ALL=dict(hero=hero_pine,imp=impostors,ced1=lambda:cedar_near(1),ced2=lambda:cedar_near(2),shr1=lambda:shrub(1),shr2=lambda:shrub(2),shr3=lambda:shrub(3),bare1=lambda:bare(1),bare2=lambda:bare(2),frame=frame_branch)
def shot(name,H,cx=0,zoom=1.):
    d=H*1.75*zoom; L=[((-H*.55,-H*.7,.45),H*H*4.5,WARM,.08),((H*.5,-H*.6,.5),H*H*2.6,WARM,.08)]
    preview(f'shots/models/garden_{name}.jpg',(d*.12,-d,H*.55),(cx,0,H*.5),45,(800,1000),40,'night',L,ground=0,exposure=.6)
    preview(f'shots/models/garden_{name}_close.jpg',(-H*.12,-H*.52,H*.60),(-H*.09,0,H*.55),45,(1000,800),40,'night',L,ground=0,exposure=.6)
if __name__=='__main__':
    NOSHOT='--noshot' in sys.argv; which=[a for a in sys.argv[1:] if a[0]!='-'] or list(ALL); reset()
    for k in which:
        t=time.time(); obs=ALL[k](); print('B',k,round(time.time()-t,1),flush=True)
        if NOSHOT: continue
        if k=='hero': shot('hero_pine',5.4)
        if k[:3]=='ced': shot('cedar_near_'+k[3],9.)
        if k[:3]=='shr': shot('shrub_'+k[3],[.62,.85,1.08][int(k[3])-1],zoom=1.6)
        if k[:4]=='bare': shot('bare_'+k[4],[4.4,5.8][int(k[4])-1])
        if k=='frame': preview('shots/models/garden_branch_frame.jpg',(1.5,-4.2,-.3),(1.5,0,-.1),45,(1000,700),40,'night',[((.5,-1.5,-1.5),30,WARM,.1)],exposure=.8)
        print('T',k,round(time.time()-t,1))
