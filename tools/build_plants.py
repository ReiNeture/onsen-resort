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
    CP=[];CD=[];CO=[];CT=[];QP=[];QD=[];QL=[]; NP=[];ND=[];NL=[];SC=[];SR=[];bsC=[];bsR=[];bsA=[]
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
            dirs=np.stack([np.cos(az)*rr,np.sin(az)*rr,rng.uniform(-.10,.75,k)],1)+outw*.40; dirs/=np.linalg.norm(dirs,axis=1,keepdims=True); tuft_needles(lc+T,dirs,rng,9,.084,.62); T[:,2]=np.minimum(T[:,2],.24*rl); dc=dirs*V3(1,1,.55); ks=rng.permutation(k)[:max(6,int(k*.62))]; CP.append((lc+T-dc*.05)[ks]); CD.append(dc[ks]); CO.append(np.tile(c-V3(0,0,.10),(len(ks),1))); CT.append(np.clip(.52+.55*np.linalg.norm(T[ks],axis=1)/rl+.25*T[ks][:,2]/rl,.35,1))
            for q_ in range(5):  # 葉團內的小枝
                i=int(rng.integers(0,k)); e=lc+T[i]; mb.tube([tuple(lc+V3(0,0,-.03)),tuple((lc+e)/2+V3(0,0,-.035)),tuple(e)],[.0042,.0034,.0022],'bark_pine',6)
            # 雪墊：主塊 + 不規則小塊，邊緣留出針葉
            SC.append(lc+V3(0,0,.50*rl)); SR.append((rl*.56,rl*.50,rl*.19)); az0=rng.random()*6.28
            for q_ in range(9): a=az0+q_*.698+rng.normal(0,.18); e=V3(math.cos(a),math.sin(a),0); QP.append(lc+e*rl*rng.uniform(-.10,.18)+V3(0,0,rng.uniform(.52,.62)*rl)); QD.append(e+V3(0,0,rng.uniform(-.34,-.08))); QL.append(rl*rng.uniform(1.0,1.35))
            for _ in range(7):
                a=rng.random()*6.283; e=(rng.random()**.6)*.72*rl; s=rng.uniform(.10,.24)*rl; SC.append(lc+V3(math.cos(a)*e,math.sin(a)*e,rng.uniform(.46,.58)*rl-.30*e*e/rl)); SR.append((s*1.25,s,s*rng.uniform(.40,.62)))
    r2=np.random.default_rng(18); CP=np.concatenate(CP);CD=np.concatenate(CD);CO=np.concatenate(CO);CT=np.concatenate(CT); n=len(CP); W_=r2.standard_normal((n,3)); W2=np.cross(CD,W_); K=(r2.random(n)<.62).astype(int); L_=r2.uniform(.105,.150,n)*np.where(K==0,1.18,1.); CT=CT*r2.uniform(.78,1.,n)
    lf=cards('pine',np.concatenate([CP,CP]),np.concatenate([CD,CD]),np.concatenate([W_,W2]),np.concatenate([L_,L_]),np.concatenate([K,1-K]),.10,.0,np.concatenate([CT,CT]),1,1,out=np.concatenate([CO,CO]))
    q=len(QP); qs=cards('pine',QP,QD,np.tile([0,0,1.],(q,1)),QL,(r2.random(q)<.6).astype(int),.22,.10,None,1,1,snow=np.ones(q,bool),T=.16,sg=3); bpy.data.objects.remove(qs[0])
    sn=lumps(SC,SR,.017,2,amp=.010,freq=26.,sub=1,seed=3,maxtris=30000,m='snow_twig'); bs=lumps(bsC,bsR,.012,2,A=bsA,amp=.004,freq=24,sub=2,maxtris=12000,m='snow_twig')
    print('松葉卡片',2*n,'雪卡',q); return finish('hero_pine',mb.build('pine')+lf+[qs[1],sn,bs])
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
    trr=(.0165*H)*(1-zs)**.85+.012; trr[0]*=1.35; trr[1]*=1.08; mb=MB(seed); mb.tube([tuple(p) for p in tr],list(trr),'bark',18,noise_amp=.16)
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
    """每根側枝：沿枝排主卡（攤平、可積雪），兩側補下垂的小枝卡；雪貼著枝葉輪廓，只放在朝上的主卡。"""
    r=np.random.default_rng(seed+900); P=[];D=[];N=[];L=[];K=[];O=[];T=[];S=[]
    for sp,sl,lay,ax,t,last in SB:
        d=unit(sp[3]-sp[0]); sv=np.cross(d,V3(0,0,1)); sv=unit(sv) if np.linalg.norm(sv)>.1 else V3(1,0,0); k=max(1,int(math.ceil(sl/.40))); c0=V3(ax[0],ax[1],sp[0][2]-.35)
        for j in range(k):
            g=3*(j/k); g0=min(int(g),2); p=sp[g0]*(1-(g-g0))+sp[g0+1]*(g-g0); e=unit(sp[min(3,g0+1)]-sp[g0]); ro=r.normal(0,.30); n_=np.cross(sv,e); n_=n_*np.sign(n_[2]+1e-6)*math.cos(ro)+sv*math.sin(ro); l=min(.62,sl/k*1.35+.10)*r.uniform(.9,1.15); rad=np.hypot(*(p-ax)[:2]); tn=float(np.clip(.42+.34*rad+.25*(j/k),.38,1.)*r.uniform(.78,1.))
            P.append(p-e*.03);D.append(e+V3(0,0,-.10));N.append(n_);L.append(l);K.append(r.choice([0,1,1,2]));O.append(c0);T.append(tn);S.append(lay and n_[2]>.62 and abs(e[2])<.80 and r.random()<.92*snowk)
            for sg_ in(-1,1):
                if r.random()<.78: w=r.uniform(.5,1.1)*sg_; q=p+(sp[3]-sp[0])*r.uniform(.05,.6)/k; P.append(q);D.append(e*r.uniform(.4,.8)+sv*sg_*r.uniform(.4,.9)+V3(0,0,-r.uniform(.25,.85)));N.append(n_*math.cos(w)+sv*math.sin(w));L.append(l*r.uniform(.55,.80));K.append(r.choice([2,3,3,4]));O.append(c0);T.append(tn*r.uniform(.72,.95)); nz_=n_[2]*math.cos(w)+sv[2]*math.sin(w); S.append(lay and nz_>.70 and r.random()<.75)
    for q in range(16): a=q*2.4; e=V3(math.cos(a)*.5,math.sin(a)*.5,r.uniform(.5,1.6)); P.append(top+V3(0,0,-.03*q));D.append(e);N.append(V3(-math.sin(a),math.cos(a),.2));L.append(.24+.012*q);K.append(r.choice([2,3]));O.append(top-V3(0,0,1));T.append(.95);S.append(False)
    out=cards('fir',P,D,N,L,K,.24,.14,T,2,2,out=np.array(O),snow=np.array(S),T=.12,sg=3)
    C=[];R=[];A=[]      # 主枝上斷續的薄雪；攤平的枝葉中央再堆出有厚度的小雪團
    for p_,d_,n_,l_,s_ in zip(P,D,N,L,S):
        if not s_ or r.random()<.35: continue
        d_=unit(d_); sv=unit(np.cross(d_,n_))
        for q in range(int(r.integers(1,4))): f=r.uniform(.22,.72); w=r.uniform(.016,.034)*(1.15-.5*f); C.append(p_+d_*l_*f+sv*r.normal(0,.07)*l_+V3(0,0,-.24*l_*f*f+w*.45)); R.append((w*r.uniform(1.2,2.4),w,w*r.uniform(.55,.85))); A.append(d_)
    for path,br in zip(BP,BR):
        ln=np.linalg.norm(path[-1]-path[0])
        if ln<.05*H: continue
        for q in range(1,8):
            if r.random()<.62*snowk: C.append((path[q]+path[q+1])/2+V3(0,0,br[q]*.8+.006)); R.append((ln/8*r.uniform(.45,.75),r.uniform(.016,.034),r.uniform(.010,.020))); A.append(path[q+1]-path[q])
    print('杉葉卡片',len(P),'積雪',int(np.sum(S)),'主枝雪',len(C)); return out+[lumps(C,R,.016,1,A=A,amp=.006,freq=34,sub=1,seed=seed,maxtris=26000,m='snow_twig')]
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
def shrub(i):
    clear(); rng=np.random.default_rng(300+i); Hs=[.62,.85,1.08][i-1]; Rx,Ry=[(.55,.48),(.72,.55),(.62,.60)][i-1]
    # 主枝：由地面數點散出，往外上方分岔
    A=[];AR=[];tip=[];tdir=[]; ns=[9,12,13][i-1]
    def grow(p,d,l,r,lv):
        k=4; path=[p]; q=p.copy(); dd=d.copy()
        for _ in range(k): dd=unit(dd+rng.normal(0,.16,3)+V3(0,0,.05-.035*lv)); q=q+dd*l/k; path.append(q)
        A.append(path); AR.append(np.linspace(r,r*.55,k+1))
        if lv>=3: tip.append(q); tdir.append(dd); return
        for _ in range(int(rng.integers(2,4)) if lv else 3):
            j=int(rng.integers(2,k+1)); nd_=unit(dd+rng.normal(0,.62,3)+V3(0,0,.10)); grow(path[j].copy(),nd_,l*rng.uniform(.55,.8),r*.55,lv+1)
        if lv==2: tip.append(q); tdir.append(dd)
    for _ in range(ns):
        a=rng.random()*6.283; b=rng.random()**.6*.16; e=rng.uniform(.25,1.05); grow(V3(math.cos(a)*b,math.sin(a)*b,-.04),unit(V3(math.cos(a)*e*Rx/.6,math.sin(a)*e*Ry/.6,rng.uniform(.6,1.1))),Hs*rng.uniform(.34,.48),.0085,0)
    tip=np.array(tip);tdir=np.array(tdir); pts=np.concatenate([np.array(x) for x in A])
    sc=np.array([Rx*1.06/np.percentile(np.abs(pts[:,0]),99),Ry*1.06/np.percentile(np.abs(pts[:,1]),99),Hs*1.10/np.percentile(pts[:,2],99.5)]); A=[np.array(x)*sc for x in A]; tip=tip*sc
    # 帶葉小枝：由內往外伸到樹冠表面。樹冠分成幾個高低不同的葉叢，輪廓才不是一個圓頂
    P=[];D=[];SPR=[]; lobe=lambda a,e: 1+.30*noise.noise(Vector((math.cos(a)*math.cos(e)*1.5+i*3,math.sin(a)*math.cos(e)*1.5,math.sin(e)*1.5+i)))+.13*noise.noise(Vector((math.cos(a)*3.6+i,math.sin(a)*3.6,e*3)))
    for _ in range([250,320,350][i-1]):
        a=rng.random()*6.283; e=math.asin(rng.random()**.85); f=rng.uniform(.70,1.04)*lobe(a,e); o_=V3(math.cos(a)*math.cos(e)*Rx,math.sin(a)*math.cos(e)*Ry,Hs*(.10+.80*math.sin(e))); p1=o_*f; bow=rng.uniform(.10,.62); dr=unit(unit(o_)*V3(1,1,bow)+V3(rng.normal(0,.42),rng.normal(0,.42),0)); ln=rng.uniform(.15,.26)*(Rx/.6)**.5; p0=p1-dr*ln; pm=(p0+p1)/2+rng.normal(0,.012,3)+V3(0,0,rng.uniform(.012,.034)); p1=p1+V3(0,0,-.045)*rng.random();   # 被雪壓彎：小枝往外攤平、末端下垂
        d=unit(p1-p0); SPR.append(np.array([p0,pm,p1])); sw=unit(np.cross(d,V3(0,0,1)+rng.normal(0,.3,3)))
        for q in range(8): t=.30+.70*q/7; bz=p0*(1-t)+p1*t+(pm-(p0+p1)/2)*(1-abs(2*t-1)); P.append(bz); D.append(d*(.7 if q<7 else 1.5)+sw*(1 if q%2 else -1)*(.8 if q<7 else .1)+rng.normal(0,.22,3)+V3(0,0,-.16))
    ns_=len(SPR)
    for _ in range([20,26,30][i-1]):  # 高出樹冠的細枝，太細積不住雪
        a=rng.random()*6.283; e=math.asin(rng.uniform(.30,1.)); o_=V3(math.cos(a)*math.cos(e)*Rx,math.sin(a)*math.cos(e)*Ry,Hs*(.10+.80*math.sin(e)))*lobe(a,e); d=unit(o_*V3(1,1,1.5)+rng.normal(0,.12,3)); p0=o_*.72; p1=o_*1.0+d*rng.uniform(.07,.16); pm=(p0+p1)/2+rng.normal(0,.014,3); SPR.append(np.array([p0,pm,p1])); sw=unit(np.cross(d,rng.normal(0,1,3)))
        for q in range(6): t=.62+.38*q/5; P.append(pm*(2-2*t)+p1*(2*t-1)); D.append(d*(.8 if q<5 else 1.5)+sw*(1 if q%2 else -1)*(.8 if q<5 else .1)+rng.normal(0,.2,3))
    # 落雪：雪由上往下落，只積在真的有枝葉、上方又沒被擋住的地方；厚度由遮擋程度決定，貼著枝條走
    U_=np.linspace(.34,1.0,8); X=np.array([[q[0]*(1-t)+q[2]*t+(q[1]-(q[0]+q[2])/2)*(1-abs(2*t-1)) for t in U_] for q in SPR[:ns_]]); T_=np.array([unit(q[2]-q[0]) for q in SPR[:ns_]]); X_=X.reshape(-1,3)
    dh=np.hypot(X_[:,None,0]-X_[None,:,0],X_[:,None,1]-X_[None,:,1]); up=X_[None,:,2]-X_[:,None,2]; ex=np.exp(-.15*((dh<.040)&(up>.035)).sum(1)).reshape(ns_,-1)
    C=[];R_=[];AX=[]; load=np.array([.62+.75*noise.noise(Vector((q[2][0]*5+i,q[2][1]*5,q[2][2]*5)))+rng.normal(0,.14) for q in SPR[:ns_]]).clip(.12,1.25)*np.clip((.86-np.abs(T_[:,2]))/.40,0,1)   # 太陡的枝條積不住雪
    for m in range(ns_):
        for q in range(8):
            e=ex[m,q]*load[m]*(.55+.60*math.sin(math.pi*min(1,.18+.80*q/7)))
            if e<.20 or rng.random()<.38: continue
            oc=1.22-.50*min(1.,math.hypot(X[m,q][0]/Rx,X[m,q][1]/Ry)); w=(.010+.019*e)*rng.uniform(.6,1.5)*oc; h=(.008+.019*e)*rng.uniform(.7,1.35)*oc; C.append(X[m,q]+V3(rng.normal(0,.006),rng.normal(0,.006),h*.35+.002)); g_=rng.uniform(.6,1.35); R_.append((max(w*.95,.012)*g_,w*g_*rng.uniform(.8,1.25),h*.80*g_)); AX.append(T_[m]*V3(1,1,.55))
            if rng.random()<.7: k=rng.uniform(.006,.012); C.append(X[m,q]+V3(rng.normal(0,w*.8),rng.normal(0,w*.8),h*rng.uniform(.2,1.2))); R_.append((k*1.2,k,k)); AX.append(V3(1,0,0))
    print('SNOW',len(C)); sn=lumps(C,R_,.0088,2,A=AX,amp=.0065,freq=52,sub=2,seed=i,maxtris=[7500,9000,9500][i-1],k=6.,m='snow_twig',low=.70)
    ti=rng.random(len(tip))<.5
    for p,d in zip(tip[ti],tdir[ti]):
        for _ in range(3): P.append(p-d*rng.uniform(0,.05)); D.append(unit(d+rng.normal(0,.6,3)))
    r2=np.random.default_rng(700+i); CP=[];CD=[];CN=[];CL=[];CK=[];CT=[];CS=[]; ld=ex.mean(1)*load
    for m,q in enumerate(SPR):
        d=unit(q[2]-q[0]); ln=np.linalg.norm(q[2]-q[0]); sv=np.cross(d,V3(0,0,1)); sv=unit(sv) if np.linalg.norm(sv)>.1 else V3(1,0,0); nu_=np.cross(sv,d); nu_=nu_*np.sign(nu_[2]+1e-6); dp=np.clip(np.linalg.norm(q[2]/np.array([Rx,Ry,Hs])),.3,1.05); base=q[0]+(q[2]-q[0])*(.02 if m<ns_ else .45)
        for w in((r2.normal(-.25,.15),r2.normal(.75,.2)) if m<ns_ else (r2.normal(0,.6),)): f=len(CP)==0 or w<.35; CP.append(base);CD.append(d);CN.append(nu_*math.cos(w)+sv*math.sin(w));CL.append((ln*1.12 if m<ns_ else ln*.75)*r2.uniform(.9,1.1));CK.append(r2.integers(0,4));CT.append((.40+.60*dp)*r2.uniform(.72,1.));CS.append(bool(m<ns_ and ld[m]>(.11 if f else .24) and nu_[2]*math.cos(w)>.42))
    for p,d in zip(tip[ti],tdir[ti]): CP.append(p-d*.04);CD.append(unit(d+rng.normal(0,.3,3)));CN.append(r2.normal(0,1,3));CL.append(r2.uniform(.09,.14));CK.append(r2.integers(0,4));CT.append(r2.uniform(.5,.9));CS.append(False)
    lf=cards('shrub',CP,CD,CN,CL,CK,.14,.16,CT,2,2,out=V3(0,0,Hs*.15),snow=np.array(CS),T=.17,sg=3); print('灌木卡片',len(CP),'積雪',sum(CS))
    tw=tubes('tw',A,AR,3,'bark'); sl=[k for k in range(len(A)) if A[k][-1][2]>.5*Hs and rng.random()<.35 and min(float(unit(A[k][q_+1]-A[k][q_])@unit(A[k][q_+2]-A[k][q_+1])) for q_ in range(len(A[k])-2))>.72 and np.linalg.norm(A[k][-1]/np.array([Rx,Ry,Hs]))<1.12 and max(abs(float(unit(A[k][q_+1]-A[k][q_])[2])) for q_ in range(len(A[k])-1))<.80]   # 折得太急、伸出樹冠太遠或接近垂直的不要，近看像髮夾或白棒
    ts=tubes('ts',[A[k] for k in sl],[AR[k]*.8+.0006 for k in sl],4,'snow',.8,.75); tw2=tubes('tw2',SPR,np.tile([.0026,.0019,.0010],(len(SPR),1)),3,'bark')
    return finish(f'shrub_snow_{i}',[sn]+lf+[tw,ts,tw2])
def branchy(rng,p,d,l,r,lv,mx,out,k=6,droop=0.,spread=.55,nk=(3,5),wob=.13,up=.05,shr=(.55,.80)):
    path=[p]; q=np.array(p,float); dd=unit(d); 
    for _ in range(k): dd=unit(dd+rng.normal(0,wob,3)+V3(0,0,up-droop*lv)); q=q+dd*l/k; path.append(q)
    r1=r*(.60 if lv<mx else .35); out.append((np.array(path),np.linspace(r,r1,k+1),lv))
    if lv>=mx: return
    n=int(rng.integers(nk[0],nk[1]+1)); sgn=1
    for c in range(n):
        last=c==n-1; j=k if last else int(rng.integers(max(1,k//3),k+1)); base=path[j]; t=unit(path[j]-path[j-1]); a=rng.standard_normal(3); a-=t*(a@t); a=unit(a); an=rng.uniform(.15,.35) if last else rng.uniform(spread*.7,spread*1.45); nd_=t*math.cos(an)+a*math.sin(an)
        rr=np.linspace(r,r1,k+1)[j]; branchy(rng,base,nd_,l*rng.uniform(*shr),rr*(.92 if last else rng.uniform(.45,.66)),lv+1,mx,out,k if lv<2 else max(3,k-1-lv//2),droop,spread,nk,wob,up,shr)
def limbs(name,out,m,seed,rmin=.0016,snow=True):
    objs=[]; rng=np.random.default_rng(seed); g={}
    for P,R,lv in out: g.setdefault((len(P),lv),[]).append((P,np.maximum(R,rmin)))
    for (k,lv),L in g.items():
        seg={0:20,1:12,2:8,3:6}.get(lv,4); objs.append(tubes('b',[x[0] for x in L],[x[1] for x in L],seg,m))
        if not snow: continue
        S=[];SR=[]
        for P,R in L:
            P=np.array(P); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; h=np.clip(1.18-np.abs(T[:,2])*1.25,0,1)**.7; q=(np.minimum(R*.80,.026)+.0072)*h*np.array([.72+.55*noise.noise(Vector(p*7)) if 1 else 1 for p in P]); 
            if h.max()<.15 or rng.random()<.05: continue
            q=np.maximum(q,.0004); S.append(P+np.array([0,0,1.])*(R*.62+.002)[:,None]); SR.append(q)
        if S: objs.append(tubes('s',S,SR,6 if lv<2 else 5 if lv<4 else 4,'snow',.95,.42))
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
