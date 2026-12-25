import sys,os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib'))
from onsen import *
from garden import *
JS=ROOT+'/public/data/lights_lanterns.json'
def setlight(k,p):
    d=json.load(open(JS)) if os.path.exists(JS) else {}
    d[k]=[round(float(x),4) for x in p]; json.dump(d,open(JS,'w'))
DIRS=[Vector((0,-1,0)),Vector((1,0,0)),Vector((0,1,0)),Vector((-1,0,0))]
Zu=Vector((0,0,1)); WARM=(1,.56,.24)
def lattice(mb,n,W,z0,z1,half,vx,hz,m='wood_mid',jit=.0014,sz=(.006,.005)):
    r=Zu.cross(n); R=mb.r
    for x in vx: 
        x+=R.uniform(-jit,jit); mb.beam(n*(W+.0032)+r*x+Zu*z0,n*(W+.0032)+r*(x+R.uniform(-jit,jit))+Zu*z1,sz[0],sz[1],m,.0009,n,.06,.0008)
    for z in hz:
        z+=R.uniform(-jit,jit); mb.beam(n*(W-.0008)-r*half+Zu*z,n*(W-.0008)+r*half+Zu*(z+R.uniform(-jit,jit)),sz[1],sz[0],m,.0009,Zu,.06,.0008)
def lantern_a():
    clear(); mb=MB(11); top=MB(12); W=.105; H=.436; t=.0142; R=mb.r
    for sx in(-1,1):
        for sy in(-1,1): mb.beam((sx*(W+.007),sy*(W+.007),0),(sx*W,sy*W,H),t,t,'wood_mid',.0017,(0,1,0),.05,.0012,.97,R.uniform(-.02,.02))
    for z,h in((.075,.015),(H-.017,.014)):
        for s in(-1,1):
            mb.beam((-W-.021,s*W,z+R.uniform(-.001,.001)),(W+.021,s*W,z+R.uniform(-.001,.001)),.0105,h,'wood_mid',.0015,Zu,.05,.0008)
            mb.beam((s*W,-W-.0105,z),(s*W,W+.0105,z),.0105,h*.93,'wood_mid',.0015,Zu,.05,.0008)
            for e in(-1,1): mb.box((e*(W+.0125),s*W,z),(.0032,.0145,.006),'wood_mid',.0008)   # 込栓/楔
    # 底座：兩根橫擋 + 四片板（有縫）
    for s in(-1,1): mb.beam((s*W*1.03,-W-.017,.036),(s*W*1.03,W+.017,.036),.011,.013,'wood_mid',.0015,Zu,.05)
    y=-.094
    for w in(.043,.051,.047,.044):
        mb.box((R.uniform(-.002,.002),y+w/2,.0485),(.243+R.uniform(-.004,.004),w-.0014,.0115),'wood_mid',.0016,R.uniform(-.004,.004),.05,.0008); y+=w+.0006
    for i,n in enumerate(DIRS):
        lattice(mb,n,W,.0815,H-.0235,.099,(-.0345,.0335),[.0815+(H-.105)*k for k in(.245,.495,.75)])
        paper(mb,n*(W-.0045)+Zu*.0795,n,.1972,H-.101,3,4,seed=i+1)
    fz=candle(mb,.0545,.062,.082)
    # 頂框：相欠き、出頭
    zt=H+.0045; B=.0275
    for s in(-1,1):
        top.beam((-W-.031,s*W,zt+.0012),(W+.030,s*W,zt),B,.0112,'wood_mid',.0022,Zu,.05,.0009,1.,R.uniform(-.02,.02))
        top.beam((s*W,-W-.026,zt-.0018),(s*W,W+.027,zt-.0014),B*.95,.0105,'wood_mid',.0022,Zu,.05,.0009)
    ot=top.build('at'); sn=snow2(ot,T=.019,R=.014,res=.0030,seed=5,nmin=.7,inflate=.0022,lump_size=.03,maxtris=16000)
    # 底座板四邊外露處的小雪
    objs=mb.build('a')+ot+[sn]; setlight('a',(0,0,fz)); return finish('lantern_a',objs)
def lantern_b():
    clear(); mb=MB(21); top=MB(22); hd=MB(23); R=mb.r; z0,z1=.034,.243; N=10; hz=z1-z0
    def prof(v): return .071+.026*max(0,1-abs(2*v-1)**3.4)**(1/2.4)
    mb.lathe((0,0,0),[(0,.013),(.074,.013),(.0772,.0145),(.079,.0175),(.079,.025),(.0772,.0285),(.0745,.030),(.0735,.0305),(.0735,.036),(.0715,.0372),(.069,.0372),(.0675,.036),(.0675,.030),(0,.030)],'wood_dark',72,wob=.006)
    for k in range(3):
        a=k*2.094+.4; mb.lathe((math.cos(a)*.057,math.sin(a)*.057,0),[(0,0),(.0095,0),(.011,.0015),(.012,.010),(.0115,.0135),(0,.0135)],'wood_dark',40,wob=.03)
    for q in range(4):
        def fn(u,v,q=q):
            th=(q+u)*math.pi/2+math.pi/4; p=Vector((math.cos(th)*20,math.sin(th)*20,v*40+q)); sag=.0021*abs(math.sin(math.pi*v*N))**.75
            wr=(1-abs(noise.noise(Vector((th*6,v*3,3.3)))))**5*.0010+noise.noise(p*.5)*.0004
            r=prof(v)-sag*(1+.35*noise.noise(p*.13))+wr*abs(math.sin(math.pi*v*N)); return (r*math.cos(th),r*math.sin(th),z0+hz*v)
        mb.grid(fn,26,70,'washi',(1,1),double=.0007)
        th=q*math.pi/2+math.pi/4; mb.tube([((prof(v)+.0012)*math.cos(th),(prof(v)+.0012)*math.sin(th),z0+hz*v) for v in np.linspace(0,1,26)],.0019,'bamboo_dry',10,noise_amp=.1)
    for k in range(1,N):
        v=k/N; r=prof(v)+.0002; ph=R.random()*9; tl=R.uniform(-.0012,.0012); pts=[(r*math.cos(a),r*math.sin(a),z0+hz*v+tl*math.cos(a+ph)) for a in np.linspace(0,2*math.pi,73)]
        mb.tube(pts,.00155,'bamboo_dry',8,caps=False)
    fz=candle(mb,.0305,.045,.036,.0115)
    top.lathe((0,0,0),[(.0715,z1-.003),(.0755,z1-.002),(.0775,z1+.001),(.0775,z1+.010),(.0755,z1+.0125),(.060,z1+.0125),(.0585,z1+.011),(.0585,z1),(.060,z1-.003),(.0715,z1-.003)],'wood_dark',72,wob=.006)
    # 提把：彎竹＋鐵環耳
    for s in(-1,1):
        mb.box((s*.0795,0,z1+.004),(.006,.017,.024),'wood_dark',.0015); mb.tube([(s*.076,0,z1+.010),(s*.089,0,z1+.010)],.0022,'iron',12)
    pts=[]
    for a in np.linspace(0,math.pi,41): pts.append((-.0855*math.cos(a)*(1+.02*math.sin(a*2)),.002*math.sin(a*3),z1+.006+.056*math.sin(a)**.82))
    hd.tube(pts,[.0040+.0007*(max(0,1-abs(((i+3)%9)-4.5)*2)) for i in range(41)],'bamboo_dry',16)
    ot=top.build('bt'); oh=hd.build('bh'); s1=snow2(ot,T=.013,R=.010,res=.0026,seed=2,nmin=.7,inflate=.0016,lump_size=.025,maxtris=12000); s2=snow2(oh,T=.0075,R=.0040,res=.0013,seed=3,nmin=.62,inflate=.0006,lump_size=.02,smooth=4,edge_noise=.35,maxtris=6000)
    setlight('b',(0,0,fz)); return finish('lantern_b',mb.build('b')+ot+oh+[s1,s2])
def lantern_c():
    clear(); mb=MB(31); rf=MB(32); R=mb.r; W=.086; t=.0185; H=.578; z0,z1=.288,.520
    for sx in(-1,1):
        for sy in(-1,1): mb.beam((sx*(W+.012),sy*(W+.012),0),(sx*W,sy*W,H),t,t,'wood_grey',.0022,(0,1,0),.06,.0015,.96,R.uniform(-.02,.02))
    for z,e,h in((.082,.034,.017),(z0-.010,.022,.016),(z1+.009,.020,.015)):
        k=W+.012*(1-z/H)
        for s in(-1,1):
            mb.beam((-k-e,s*k,z+R.uniform(-.001,.001)),(k+e,s*k,z),.011,h,'wood_dark',.0017,Zu,.05,.001); mb.beam((s*k,-k-e*.55,z-.0008),(s*k,k+e*.55,z),.011,h*.93,'wood_dark',.0017,Zu,.05,.001)
            for q in(-1,1): mb.box((q*(k+.0125),s*k,z),(.0036,.017,.0065),'wood_mid',.0009)
    for y,w in((-.058,.05),(-.004,.056),(.052,.052)): mb.box((0,y,z0-.0005),(.158,w-.0012,.009),'wood_mid',.0014,R.uniform(-.004,.004),.05)
    for i,n in enumerate(DIRS):
        lattice(mb,n,W,z0-.002,z1+.002,.078,(-.026,.0255),[z0+(z1-z0)*k for k in(.33,.67)],sz=(.0062,.0052))
        paper(mb,n*(W-.0048)+Zu*(z0-.002),n,.1545,z1-z0+.004,3,3,nu=26,nv=36,seed=i+11)
    fz=candle(mb,z0+.004,.052,.034)
    # 屋頂：棟沿 X。桁、垂木、三片羽重ね板、棟木、箱棟、破風板
    hs=.156; rise=.096; L=.166; ze=H-.004; sl=math.atan2(rise,hs); zr=ze+rise*.86
    mb.beam((-L+.02,0,zr-.004),(L-.02,0,zr-.004),.015,.017,'wood_dark',.002,Zu,.06)
    for s in(-1,1):
        mb.beam((-L+.014,s*W,H+.004),(L-.014,s*W,H+.004),.016,.016,'wood_dark',.002,Zu,.06)
        d=Vector((0,s*math.cos(sl),-math.sin(sl))); nr=Vector((0,s*math.sin(sl),math.cos(sl))); o=Vector((0,0,zr+.006)); full=hs/math.cos(sl)
        for x in(-.124,-.063,.001,.062,.123): mb.beam(o+Vector((x,0,0))+d*.004,o+Vector((x+R.uniform(-.002,.002),0,0))+d*(full-.008),.010,.011,'wood_dark',.0014,nr,.06)
        for x in(-L+.004,L-.004): mb.beam(o+Vector((x,0,.0))+d*(-.006),o+Vector((x,0,0))+d*(full+.004),.011,.026,'wood_dark',.002,nr,.05)
        pw=.068
        for k in range(3):
            q=full+.010-k*(pw-.013)-pw/2; c=o+d*q+nr*(.012+.0062*0+.0035*k); tl=nr*R.uniform(-.0008,.0008)
            xs=[-L-.012,R.uniform(-.05,.05),L+.012]
            for a,b in zip(xs[:-1],xs[1:]):
                nn=(nr-d*.075).normalized(); rf.beam(c+Vector((a+.0008,0,0))+tl,c+Vector((b-.0008+(R.uniform(-.004,.004) if b>.1 else 0),0,0))-tl,pw+R.uniform(-.002,.002),.0085,'wood_grey',.0018,nn,.05,.0015)
    for s in(-1,1): rf.beam((-L-.02,s*.0155,zr+.0245),(L+.02,s*.0155,zr+.0245),.036,.009,'wood_grey',.0018,Vector((0,s*.45,1)),.06,.001)
    rf.beam((-L-.026,0,zr+.036),(L+.026,0,zr+.0365),.022,.016,'wood_dark',.0028,Zu,.06,.0015)
    # 妻面小板
    for sx in(-1,1):
        for y in np.arange(-.072,.073,.024): 
            h=max(.012,(rise*.86)*(1-abs(y)/hs)-.012); mb.box((sx*(W+.004),y,H-.004+h/2),(.006,.0232,h+.012),'wood_mid',.001)
    ot=rf.build('cr'); sn=snow2(ot,T=.060,R=.055,res=.0060,seed=7,nmin=.35,jump=.05,inflate=.006,lump_size=.09,lump=.14,smooth=12,sink=-.003,edge_noise=.16,maxtris=16000)
    setlight('c',(0,0,fz)); return finish('lantern_c',mb.build('c')+ot+[sn])
def ishidoro():
    clear(); mb=MB(41); R=mb.r
    # 基礎石 + 上段（框座）+ 火袋 + 笠 + 寶珠
    b0=solid([((0,0,.105),(.45,.44,.23),.01)]); stone(b0,.0085,4,.0018,.0055,[((.245,-.235,.215),.055),((-.235,-.225,.07),.04),((-.02,-.245,.225),.035),((.24,.1,.23),.03),((-.24,.05,.225),.03)],seed=1)
    b1=solid([((0,0,.2475),(.385,.385,.055),-.012),((0,0,.279),(.335,.335,.022),-.012)]); stone(b1,.006,2,.0012,.003,[((-.2,-.2,.27),.028),((.19,-.06,.272),.018),((.2,.2,.26),.03)],seed=2)
    W=.146; pw=.064; zb,zt=.286,.622; bx=[((0,0,zb+.024),(2*W,2*W,.05),0),((0,0,zt-.026),(2*W,2*W,.056),0)]
    for sx in(-1,1):
        for sy in(-1,1): bx.append(((sx*(W-pw/2),sy*(W-pw/2),(zb+zt)/2),(pw,pw,zt-zb-.01),0))
    fb=solid(bx); stone(fb,.0056,2,.0011,.0024,[((-W-.004,-W-.004,.50),.02),((W+.004,-W-.002,.345),.022),((W+.006,-W-.006,.60),.018),((-W,-W-.01,.30),.02)],seed=3)
    K=.335
    def nrmz(u,v):
        x,y=u*2-1,v*2-1; x=math.copysign(abs(x)**.85,x); y=math.copysign(abs(y)**.85,y); return x,y,(abs(x)**9+abs(y)**9)**(1/9),abs(x*y)
    def ft(u,v):
        x,y,m,c=nrmz(u,v); k=max(0,1-m); return (x*K*.985,y*K*.985,.668+.018*c**3+.118*(k**1.22)+.012*k)
    def fbm(u,v):
        x,y,m,c=nrmz(u,v); return (x*K*.955,y*K*.955,.612+.016*c**3+.010*m**2)
    ks=solid((),[(ft,fbm,64,64)]); stone(ks,.0072,2,.0016,.004,[((K+.012,-K-.012,.672),.040),((-K-.006,-.09,.675),.030),((.10,-K-.012,.660),.026),((-K-.01,K+.01,.68),.045)],seed=4)
    hj=MB(42); hj.lathe((0,0,.770),[(0,0),(.078,0),(.084,.006),(.084,.016),(.074,.024),(.058,.030),(.060,.036),(.076,.052),(.084,.072),(.080,.094),(.064,.112),(.040,.126),(.016,.137),(0,.141)],'stone_cut',64,wob=.05); ho=hj.build('hj')[0]; displace(ho,.003,18,4)
    # 窗：木框、木格、和紙
    zo0,zo1=zb+.049,zt-.054; hw=W-pw; h=zo1-zo0
    for i,n in enumerate(DIRS):
        r=Zu.cross(n); c=n*(W-.036)
        for x in(-hw+.006,hw-.006): mb.beam(c+r*x+Zu*(zo0-.003),c+r*x+Zu*(zo1+.003),.014,.016,'wood_mid',.0018,n,.05,.0008)
        for z in(zo0+.006,zo1-.006): mb.beam(c-r*hw+Zu*z,c+r*hw+Zu*z,.016,.013,'wood_mid',.0018,Zu,.05,.0008)
        mb.beam(c+n*.001+r*R.uniform(-.002,.002)+Zu*zo0,c+n*.001+r*R.uniform(-.002,.002)+Zu*zo1,.0075,.0065,'wood_mid',.001,n,.05,.0008)
        for k in(.36,.70): mb.beam(c-n*.002-r*hw+Zu*(zo0+h*k),c-n*.002+r*hw+Zu*(zo0+h*k+R.uniform(-.001,.001)),.0065,.0075,'wood_mid',.001,Zu,.05,.0008)
        paper(mb,n*(W-.045)+Zu*(zo0-.002),n,hw*2+.004,h+.004,2,3,nu=26,nv=34,seed=i+21)
    fz=candle(mb,zb+.049,.055,.030,.015)
    # 苔：背光、近地與接縫處的短絨
    rng=np.random.default_rng(4); P=[];D=[]
    for o,thr in((b0,.10),(b1,.16),(fb,.30),(ks,.30)):
        me=o.data
        for i in rng.permutation(len(me.polygons))[:26000]:
            q=me.polygons[int(i)]; c=q.center; w=noise.noise(Vector((c.x*9+3,c.y*9,c.z*11)))+noise.noise(c*31)*.45
            if q.normal.z>.0 and o is ks and c.z>.665: continue
            if w>thr+.12 and q.normal.z>-.4 and abs(c.x)+abs(c.y)>.16:
                for _ in range(2): P.append((c+Vector(rng.normal(0,.002,3)))[:]); D.append((q.normal*1.+Vector(rng.normal(0,.55,3))+Vector((0,0,.3)))[:])
    print('moss',len(P)); pk=rng.permutation(len(P))[:9000]; moss=needles('moss',np.array(P)[pk],np.array(D)[pk],rng.uniform(.003,.0065,len(pk)),.0022,'leaf_green',rng) if P else None
    # 雪由上落下：笠頂中央厚、往簷邊變薄，迎風側（-x,-y）較薄並有幾處崩落的缺口；石座的雪靠牆角厚、往外成楔形
    gap=[(-.30,-.20,.085),(.12,-.335,.060),(.33,.10,.055),(-.10,.33,.07),(.335,-.27,.045)]; chip=lambda p,g: all((p.x-x)**2+(p.y-y)**2>(r*(1+.45*noise.noise(Vector((p.x*22,p.y*22,g)))))**2 for x,y,r in gap)
    s1=snow2([ks],T=.066,R=.10,res=.0085,seed=11,nmin=.45,jump=.05,lump=.16,lump_size=.10,smooth=5,inflate=.0025,edge_noise=.85,maxtris=26000,mask=lambda p,n:chip(p,1),prof=lambda x,y,a,b:(1.18-.92*(np.maximum(np.abs(x),np.abs(y))/K)**1.5)*(1+.55*a)*(1+.28*np.clip((x+y)/K,-1,1)))
    s2=snow2([ho],T=.034,R=.06,res=.006,seed=12,nmin=.52,jump=.04,lump=.25,lump_size=.045,smooth=4,inflate=.002,edge_noise=.95,maxtris=7000,mask=lambda p,n:p.x+p.y>-.062+.03*noise.noise(p*40),prof=lambda x,y,a,b:1+.6*a+4*(x+y))
    wd=lambda x,y:np.maximum(np.abs(x),np.abs(y))
    s3=snow2([b0,b1],T=.030,R=.022,res=.0065,seed=13,nmin=.8,jump=.02,lump=.35,lump_size=.06,edge_noise=1.0,smooth=3,inflate=.0015,maxtris=14000,mask=lambda p,n: max(abs(p.x),abs(p.y))>.150 and noise.noise(Vector((p.x*7+3,p.y*7,p.z*9)))>-.16,prof=lambda x,y,a,b:np.where(wd(x,y)<.1925,1.25-22*np.clip(wd(x,y)-.150,0,.04),1.15-26*np.clip(wd(x,y)-.1925,0,.04))*(1+.5*a+.3*b))
    for o,t in((b0,16000),(b1,14000),(fb,26000),(ks,30000)):
        if tris([o])>t: bake_mods(o,t)
    for o in(b0,b1,fb,ks,ho):      # 風化：雨水流痕、近地面吸濕發暗
        P=coords(o); n=vnoise(P*np.array([16,16,4]),1.,3)*.6+vnoise(P,9.,5)*.6; paint(o,(1-.38*sstep(.05,.6,n))*(1-.30*np.exp(-np.maximum(P[:,2],0)/.07)),.5*np.exp(-(np.maximum(P[:,2],0)/.05)**2),.2)
    setlight('ishi',(0,0,fz)); return finish('ishidoro',[b0,b1,fb,ks,ho,moss,s1,s2,s3]+mb.build('i'))
def sign():
    clear(); mb=MB(51); R=mb.r; Hh=1.66; a,b=.175,.045; rc=.006
    def seg(p,q,n): return [(p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n) for i in range(n)]
    per=seg((-a+rc,-b),(a-rc,-b),104)+seg((a-rc,-b),(a,-b+rc),2)+seg((a,-b+rc),(a,b-rc),12)+seg((a,b-rc),(a-rc,b),2)+seg((a-rc,b),(-a+rc,b),36)+seg((-a+rc,b),(-a,b-rc),2)+seg((-a,b-rc),(-a,-b+rc),12)+seg((-a,-b+rc),(-a+rc,-b),2); m=len(per); rows=170
    bites=[(Vector((-.178,-.05,1.665)),.05),(Vector((.18,-.045,1.60)),.026),(Vector((.183,-.05,.93)),.022),(Vector((-.184,-.048,.52)),.024),(Vector((.184,-.05,.28)),.030),(Vector((.06,-.055,1.672)),.028),(Vector((-.183,-.05,1.21)),.018),(Vector((.1,.05,1.67)),.04)]
    cracks=[(-.118,1.66,.42,.0017),(.083,1.66,.70,.0014),(.139,0,.55,.0016),(-.052,0,.24,.0013),(.022,1.66,1.42,.0012)]
    V=[];U=[];F=[]; cum=[0]
    for i in range(m): p,q=per[i],per[(i+1)%m]; cum.append(cum[-1]+math.hypot(q[0]-p[0],q[1]-p[1]))
    for j in range(rows+1):
        z=Hh*j/rows
        for i in range(m+1):
            x,y=per[i%m]; nx=1 if x>=a-1e-6 else -1 if x<=-a+1e-6 else 0; ny=-1 if y<=-b+1e-6 else 1 if y>=b-1e-6 else 0
            if not nx and not ny: nx,ny=math.copysign(.7,x),math.copysign(.7,y)
            g=noise.noise(Vector((x*60+y*20,y*60,z*1.6)))*.5+noise.noise(Vector((x*150,y*150,z*2.4)))*.5; dep=.0011*(.5-.5*g)+.0022*max(0,noise.noise(Vector((x*9,y*9+4,z*2.2)))-.25)
            if ny:
                for cx,z0,z1,w in cracks:
                    xx=cx+.006*noise.noise(Vector((cx*9,0,z*3)))+.004*noise.noise(Vector((cx*9,5,z*11)))
                    if min(z0,z1)<=z<=max(z0,z1): t=1-abs((z-z0)/(z1-z0)); dep+=.007*t**.6*max(0,1-abs(x-xx)/(w*(.8+1.5*t)))
            p=Vector((x-nx*dep,y-ny*dep,z+(.006*noise.noise(Vector((x*14,y*14,2)))-.005*(x/a) if j==rows else 0)))
            for c,r_ in bites:
                d=p-c; l=d.length; rr=r_*(1+.4*noise.noise(p*45))
                if l<rr: p=c+d*(rr/max(l,1e-5))
            V.append(p); U.append((z,cum[i]))
    w=m+1
    for j in range(rows):
        for i in range(m): q=j*w+i; F.append((q,q+1,q+w+1,q+w))
    base=rows*w; prev=base   # 頂面（年輪面）
    for k in range(1,5):
        f=1-k/4; st=len(V)
        for i in range(m+1): p=V[base+i]; V.append(Vector((p.x*f,p.y*f,p.z*f+Hh*(1-f)+.0015*noise.noise(Vector((p.x*40*f,p.y*40*f,k)))))); U.append((p.x*f,p.y*f+.3))
        for i in range(m): q=prev+i; F.append((q,q+1,st+i+1,st+i))
        prev=st
    bd=mesh_np('sign',[v[:] for v in V],F,'wood_sign',True,U)
    mb.text('宵雪の湯',(-.004,-b-.0002,.705),.272,'sign_text',vertical=True,depth=.0026)
    mb.text('露天',(.052,-b-.0002,1.475),.098,'sign_text',vertical=True,depth=.0026); mb.text('岩風呂',(-.060,-b-.0002,1.425),.098,'sign_text',vertical=True,depth=.0026)
    for s in(-1,1): mb.beam((-.27,s*(b+.032),.034),(.27,s*(b+.03),.036),.056,.07,'wood_grey',.006,Zu,.08,.004); mb.beam((s*.215,-.10,.022),(s*.215,.10,.022),.06,.044,'wood_grey',.006,Zu,.08,.003)
    for s in(-1,1): mb.box((s*.10,-b-.063,.036),(.022,.012,.022),'iron',.003)
    ob=mb.build('s'); s1=snow2([bd],T=.034,R=.034,res=.006,seed=3,nmin=.6,jump=.02,lump=.45,lump_size=.03,edge_noise=.7,smooth=4,inflate=.003,maxtris=7000,mask=lambda p,n:p.z>1.5)
    s2=snow2([o for o in ob if 'wood_grey' in o.name],T=.018,R=.026,res=.008,seed=4,nmin=.8,jump=.02,lump=.5,lump_size=.05,edge_noise=.45,smooth=4,inflate=.003,maxtris=9000,mask=lambda p,n:abs(p.y)>b+.004)
    return finish('sign',[bd,s1,s2]+ob)
ALL=dict(a=lantern_a,b=lantern_b,c=lantern_c,ishi=ishidoro,sign=sign)
if __name__=='__main__':
    NOSHOT='--noshot' in sys.argv; which=[a for a in sys.argv[1:] if a[0]!='-'] or list(ALL); reset()
    for k in which:
        if k not in ALL: continue
        obs=ALL[k](); washi_preview(); fz=json.load(open(JS)).get(k,[0,0,1])[2]; h={'a':.45,'b':.30,'c':.75,'ishi':.98,'sign':1.66}[k]; d=h*2.5+.25
        pt=[((0,0,h+.03),.25,WARM,.03)] if k in 'ab' else [((0,-.02,fz+.05),.3,WARM,.02)]
        pt.append(((-d*.55,-d*.75,h*.8),d*d*1.6,WARM,.05))
        if k=='sign': pt=[((-.9,-1.1,.35),14,WARM,.05)]; d=2.9
        if k=='ishi': d=2.0
        preview(f'shots/models/garden_lantern_{k}.jpg',(d*.52,-d*.86,h*1.05+.12),(0,0,h*.52),50,(800,800),40,'night',pt,ground=0)
        preview(f'shots/models/garden_lantern_{k}_close.jpg',(d*.18,-d*.45,h*1.05),(0.01,-.03,h*.66),50,(800,800),40,'night',pt,ground=0)
