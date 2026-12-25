import sys,os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib'))
from onsen import *
from garden import *
from build_lanterns import setlight,lattice,DIRS
Zu=Vector((0,0,1)); WARM=(1,.56,.24)
def roof_boards(rf,mb,L,hs,zr,sl,rows,pw,th=.022,m='wood_grey',lap=.35,R=None,cols=4):
    """板葺：沿 X 的板一層層羽重ね，下緣出頭、長短不一。"""
    full=hs/math.cos(sl)
    for s in(-1,1):
        d=Vector((0,s*math.cos(sl),-math.sin(sl))); nr=Vector((0,s*math.sin(sl),math.cos(sl))); o=Vector((0,0,zr))
        for k in range(rows):
            q=full+.03-pw/2-k*(full+.03-pw)/(rows-1); xs=[-L]+sorted(R.uniform(-L*.8,L*.8) for _ in range(cols-1))+[L]
            for a,b in zip(xs[:-1],xs[1:]):
                if b-a<.05: continue
                rf.beam(o+d*q+nr*(.012+R.uniform(0,.004))+Vector((a+.0015,0,0)),o+d*q+nr*(.012+R.uniform(0,.004))+Vector((b-.0015,0,0)),pw+R.uniform(-.006,.004),th,m,.004,(nr-d*(th/pw*.9)).normalized(),.12,.003)
def chochin(mb,c,h,r,seed=0,N=11):
    """小提灯：竹圈+和紙+上下木口。c=中心。回傳燈芯座標。"""
    c=Vector(c); prof=lambda v: r*(.60+.40*max(0,1-abs(2*v-1)**2.6)**.5)
    for q in range(4):
        def fn(u,v,q=q):
            th=(q+u)*math.pi/2+.3; sag=r*.035*abs(math.sin(math.pi*v*N))**.7; rr=prof(v)-sag*(1+.3*noise.noise(Vector((th*4,v*20,seed)))); return c+Vector((rr*math.cos(th),rr*math.sin(th),(v-.5)*h))
        mb.grid(fn,16,55,'washi',(1,1),double=.0008)
    for k in range(1,N): v=k/N; rr=prof(v); mb.tube([c+Vector((rr*math.cos(a),rr*math.sin(a),(v-.5)*h)) for a in np.linspace(0,2*math.pi,49)],.0016,'bamboo_dry',6,caps=False)
    for s in(-1,1): z=s*h/2; e=r*.62; mb.lathe(c+Vector((0,0,z)),[(e*.62,-.012),(e*1.04,-.012),(e*1.08,-.008),(e*1.08,.010),(e*1.04,.014),(e*.62,.014),(e*.60,.010),(e*.60,-.008),(e*.62,-.012)],'wood_black',48)
    return c
def gate():
    clear(); mb=MB(91); rf=MB(92); R=mb.r; X=1.45; P=.19
    for s in(-1,1):   # 本柱（礎石、根巻き）
        k=rock(500+s,(.46,.44,.26),4,.55,10,'stone_cut'); k.location=(s*X,0,.02); bpy.context.view_layer.update(); mb.add_obj(k,'stone_cut'); bpy.data.objects.remove(k)
        mb.beam((s*X,0,.09),(s*(X-.004),.0,3.02),P,P,'wood_black',.012,(0,1,0),.15,.006,.97); mb.box((s*X,0,.21),(P+.012,P+.012,.18),'copper',.004)
        mb.beam((s*X,1.0,.0),(s*X,.98,2.0),.12,.12,'wood_black',.009,(0,1,0),.15,.006); k=rock(510+s,(.32,.30,.18),4,.55,10,'stone_cut'); k.location=(s*X,1.,0); bpy.context.view_layer.update(); mb.add_obj(k,'stone_cut'); bpy.data.objects.remove(k)   # 控柱
        for z in(.62,1.72): mb.beam((s*X,-.16,z),(s*X,1.12,z),.055,.12,'wood_black',.006,Zu,.15,.003); mb.box((s*X,-.125,z),(.085,.022,.035),'wood_dark',.004); mb.box((s*X,1.09,z),(.07,.02,.032),'wood_dark',.004)
        # 腕木與方杖
        mb.beam((s*X,-.72,2.80),(s*X,.72,2.80),.11,.14,'wood_black',.01,Zu,.12,.003); mb.beam((s*X,-.08,2.38),(s*X,-.55,2.74),.07,.08,'wood_black',.007,Zu,.1); mb.beam((s*X,.08,2.38),(s*X,.55,2.74),.07,.08,'wood_black',.007,Zu,.1)
    mb.beam((-X-.42,0,2.52),(X+.42,.0,2.525),.15,.21,'wood_black',.012,Zu,.15,.006)  # 冠木
    for s in(-1,1): mb.box((s*(X+.15),0,2.52),(.045,.20,.05),'wood_dark',.005)
    mb.beam((-X+.09,0,.055),(X-.09,0,.055),.13,.10,'wood_grey',.01,Zu,.15,.004) if False else None
    # 桁、棟木、垂木
    hs=.98; zr=3.36; sl=math.atan2(.50,hs); L=1.92
    mb.beam((-L+.08,0,zr-.07),(L-.08,0,zr-.07),.12,.13,'wood_black',.01,Zu,.15,.005)
    for s in(-1,1): mb.beam((-L+.08,s*.62,2.93),(L-.08,s*.62,2.93),.10,.11,'wood_black',.009,Zu,.15,.005)
    for s in(-1,1): mb.beam((s*X,0,2.86),(s*X,0,3.26),.10,.12,'wood_black',.008,(0,1,0),.12)
    full=hs/math.cos(sl)
    for s in(-1,1):
        d=Vector((0,s*math.cos(sl),-math.sin(sl))); nr=Vector((0,s*math.sin(sl),math.cos(sl))); o=Vector((0,0,zr-.005))
        n=17
        for i in range(n): x=-L+.12+(2*L-.24)*i/(n-1)+R.uniform(-.006,.006); mb.beam(o+Vector((x,0,-.012))+d*.02,o+Vector((x,0,-.012))+d*(full-.03),.042,.048,'wood_dark',.004,nr,.15,.002)
        for k in range(8): q=.06+k*(full-.02)/7.6; mb.beam(o+d*q+nr*.018+Vector((-L+.03,0,0)),o+d*q+nr*.018+Vector((L-.03,0,0)),(full/7.6)-.003,.010,'wood_mid',.002,nr,.3,.001)  # 野地板
        for x in(-L+.01,L-.01): mb.beam(o+Vector((x,0,-.01))+d*(-.01),o+Vector((x,0,-.02))+d*(full+.02),.036,.13,'wood_dark',.006,nr,.12)   # 破風
    roof_boards(rf,mb,L+.04,hs,zr+.022,sl,9,.20,.020,R=R)
    for s in(-1,1): rf.beam((-L-.06,s*.055,zr+.085),(L+.06,s*.055,zr+.085),.13,.024,'wood_grey',.005,Vector((0,s*.5,1)),.2,.003)
    rf.beam((-L-.09,0,zr+.125),(L+.09,0,zr+.125),.09,.065,'wood_dark',.009,Zu,.2,.004)
    # 門扉（往內開）：框+豎板+橫棧
    for s in(-1,1):
        a=math.radians(97 if s<0 else 94); hx=s*(X-.10); w=1.14; di=Vector((-s*math.cos(math.pi-a) if False else s*math.cos(a),math.sin(a),0)); di=Vector((-s*math.cos(a),math.sin(a),0)); nn=Zu.cross(di); o=Vector((hx,.10,0)); Hd=2.28
        for t in(.03,w-.03): mb.beam(o+di*t+Zu*.10,o+di*t+Zu*(.10+Hd),.062,.045,'wood_grey',.005,nn,.15,.002)
        for z in(.14,.78,1.42,2.34): mb.beam(o+Zu*z,o+di*w+Zu*z,.040,.075,'wood_grey',.005,Zu,.15,.002)
        nb=9
        for i in range(nb): t=.06+(w-.12)*(i+.5)/nb; mb.beam(o+di*t+nn*.012+Zu*.12,o+di*t+nn*.012+Zu*2.34,(w-.12)/nb-.004,.014,'wood_grey',.003,nn,.2,.002)
        for z in(.30,2.12): mb.beam(o+di*(-.03)+nn*(-.028)+Zu*z,o+di*.34+nn*(-.028)+Zu*z,.006,.045,'iron',.002,Zu,.1); mb.tube([o+di*(-.035)+Zu*(z-.05),o+di*(-.035)+Zu*(z+.05)],.014,'iron',16)
        c=o+di*(w-.10)-nn*.034+Zu*1.10; mb.tube([c+Vector((0,0,.045*math.cos(q)))+di*(.045*math.sin(q)) for q in np.linspace(0,2*math.pi,41)],.006,'iron',10,caps=False)
    # 匾額
    mb.box((0,-.115,2.555),(1.02,.030,.34),'wood_mid',.008,0,.2,.002)
    for z in(2.375,2.735): mb.beam((-.55,-.125,z),(.55,-.125,z),.052,.040,'wood_black',.007,Zu,.2)
    for x in(-.53,.53): mb.beam((x,-.125,2.36),(x,-.125,2.75),.040,.050,'wood_black',.007,(0,1,0),.2)
    mb.text('宵雪庵',(0,-.1312,2.555),.255,'sign_text',depth=.004)
    # 提灯：由腕木垂下
    for s in(-1,1):
        x=s*(X-.0); y=-.60; mb.tube([(x,y,2.73),(x+.002,y,2.60),(x,y,2.475)],.0035,'iron',8); mb.tube([(x+.022*math.cos(q),y,2.735+.0+.0*math.sin(q)) for q in(0,1,2)],.004,'iron',8); c=chochin(mb,(x,y,2.27),.36,.125,seed=s+3); setlight('gate_l' if s<0 else 'gate_r',c)
    ot=rf.build('gr'); sn=snow2(ot,T=.21,R=.20,res=.030,seed=21,nmin=.35,jump=.16,lump=.16,lump_size=.32,smooth=7,inflate=.024,sink=-.022,edge_noise=.30,maxtris=36000)
    ob=mb.build('g'); s2=snow2(ob,T=.05,R=.05,res=.014,seed=22,nmin=.8,jump=.03,lump=.3,lump_size=.10,edge_noise=.35,inflate=.008,maxtris=7000,zmax=2.70,bounds=((-1.95,-.09),(1.95,.09)),mask=lambda p,n:2.6<p.z<2.66 and abs(p.x)>X+.12)
    s3=snow2(ob,T=.05,R=.05,res=.014,seed=23,nmin=.8,jump=.03,lump=.3,lump_size=.10,edge_noise=.3,inflate=.008,maxtris=9000,zmax=2.2,bounds=((-1.7,-.2),(1.7,1.2)),mask=lambda p,n:(1.70<p.z<2.1 and p.y>.10))
    return finish('gate',ob+ot+[sn,s2,s3])
def fence():
    """四つ目＋建仁寺風の低い竹垣：L=1.8 H=1.1"""
    clear(); mb=MB(95); tp=MB(96); R=mb.r; L=.9
    def bamboo(m,p0,p1,r,mt='bamboo_dry',cut=True):
        p0,p1=Vector(p0),Vector(p1); l=(p1-p0).length; n=max(2,int(l/.045)); nd_=R.uniform(.17,.26); ph=R.random()*nd_; pts=[];rr=[]; bw=Vector((R.uniform(-1,1),R.uniform(-1,1),R.uniform(-.3,.3)))*.006
        for i in range(n+1):
            t=l*i/n; k=((t+ph)%nd_)/nd_; pts.append(p0+(p1-p0)*(i/n)+bw*math.sin(math.pi*i/n)); rr.append(r*(1-.05*i/n)+r*.13*math.exp(-min(k,1-k)**2*900*nd_))
        m.tube(pts,rr,mt,14)
        if cut: d=(p1-p0).normalized(); m.lathe(p1-d*.0005,[(r*.93,.0),(r*.93,.0012),(r*.70,.0012),(r*.66,-.0)],'bamboo_dry',14,axis=d)
    for x in(-L+.04,L-.04): mb.tube([(x,0,-.08),(x+.004,.003,.5),(x+.002,0,1.08)],[.047,.045,.043],'wood_grey',20,noise_amp=.12)
    for z in(.24,.60,.94):
        for y in(-.030,.030): bamboo(mb if z<.9 else tp,(-L-.0,y,z+R.uniform(-.006,.006)),(L+.0,y,z+R.uniform(-.006,.006)),.0165,'bamboo_dry')
    x=-L+.115; i=0
    while x<L-.10:
        r=R.uniform(.0125,.0165); h=1.01+R.uniform(-.018,.022); bamboo(mb,(x,R.uniform(-.004,.004),.03+R.uniform(-.01,.01)),(x+R.uniform(-.008,.008),R.uniform(-.004,.004),h),r,'bamboo_dry' if R.random()<.78 else 'bamboo_green'); x+=.0385+R.uniform(-.004,.006); i+=1
    # 棕櫚繩結
    for z in(.24,.60,.94):
        for x in(-L+.04,-L*.5,-.02,L*.46,L-.04):
            for k in range(4):
                a=[(x+(k-1.5)*.007+.012*math.sin(q)*(1 if k%2 else -1),.052*math.cos(q),z+.026*math.sin(q)) for q in np.linspace(0,2*math.pi,25)]; mb.tube(a,.0034,'charcoal',7,caps=False)
            mb.tube([(x,-.055,z+.01),(x+.01,-.062,z-.02),(x+.016,-.058,z-.075)],[.004,.0036,.0028],'charcoal',7); mb.tube([(x,-.055,z+.01),(x-.012,-.062,z-.018),(x-.012,-.058,z-.060)],[.004,.0036,.0028],'charcoal',7)
    for y in(-.018,.018): bamboo(tp,(-L,y,1.035),(L,y,1.037),.021)   # 笠竹
    bamboo(tp,(-L,0,1.066),(L,0,1.068),.024)
    ot=tp.build('ft'); ob=mb.build('f'); s1=snow2(ot,T=.085,R=.045,res=.0088,seed=31,nmin=.25,jump=.035,lump=.32,lump_size=.10,smooth=5,inflate=.006,edge_noise=.25,maxtris=16000,mask=lambda p,n:p.z>1.03)
    s2=snow2(ot+ob,T=.022,R=.02,res=.007,seed=32,nmin=.3,jump=.03,lump=.6,lump_size=.05,smooth=4,inflate=.003,edge_noise=.75,maxtris=10000,zmax=.98,mask=lambda p,n:.93<p.z<.98 and abs(p.y)>.017)
    return finish('fence',ob+ot+[s1,s2])
def steps():
    """飛石 5 種，間距 1 m 沿 X（x=-2..2）。z=0 是雪面：石面 z≈+0.010，雪緣內高 ≤0.025、往外平緩貼到 0，有 1~2 處融雪缺口。"""
    clear(); out=[]
    for k in range(5):
        r=np.random.default_rng(700+k); w,d=[(.56,.44),(.48,.46),(.60,.42),(.50,.40),(.54,.50)][k]; ph=r.random(16)*6.283; n=96; cx=k-2.; TOP=.0095
        rad=lambda a: 1+.085*math.sin(2*a+ph[0])+.055*math.sin(3*a+ph[1])+.028*math.sin(5*a+ph[2])+.016*math.sin(8*a+ph[3])
        prof=[(i/14,TOP) for i in range(1,12)]+[(.84,TOP-.0002),(.90,TOP-.0015),(.945,TOP-.006),(.975,TOP-.014),(.995,TOP-.028),(1.,TOP-.045),(1.,-.055),(.985,-.075),(.95,-.095)]
        V=[(cx,0,TOP)]
        for q,z in prof:
            for i in range(n):
                a=2*math.pi*i/n; R0=rad(a); x=math.cos(a)*q*R0*w/2; y=math.sin(a)*q*R0*d/2; P=Vector((x+k*3,y,0)); t=noise.noise(P*6)*.0030+noise.noise(P*17)*.0018+noise.noise(P*48)*.0009-.0030*max(0,noise.noise(P*11+Vector((0,0,5)))-.25)*3; V.append((cx+x,y,z+(t if z>-.01 else 0)))
        T=[(0,1+i,1+(i+1)%n) for i in range(n)]
        for j_ in range(len(prof)-1):
            for i in range(n): a=1+j_*n+i; b=1+j_*n+(i+1)%n; T+=[(a,a+n,b+n),(a,b+n,b)]
        o=mesh_np('st',V,T,'stone_dark'); box_uv(o); out.append(o)
        # 雪緣：輪廓全用平滑正弦，不會有折角
        gaps=[(ph[10],.34)]+([(ph[10]+2.1+.8*math.sin(ph[11]),.24)] if k%2==0 else []); nr=26; m=n*2; V=[];F=[]
        for j_ in range(nr+1):
            u=j_/nr
            for i in range(m):
                a=2*math.pi*i/m; R0=rad(a); g=max(math.exp(-((math.atan2(math.sin(a-c),math.cos(a-c)))/s_)**2) for c,s_ in gaps)
                inn=.90+.050*math.sin(3*a+ph[4])+.040*math.sin(5*a+ph[5])+.022*math.sin(9*a+ph[6])+.014*math.sin(14*a+ph[7]); inn=inn*(1-g)+1.05*g; oo=1.43+.075*math.sin(2*a+ph[8])+.050*math.sin(3*a+ph[9])+.028*math.sin(5*a+ph[12])
                q=inn+(oo-inn)*u; x=math.cos(a)*q*R0*w/2; y=math.sin(a)*q*R0*d/2; hp=(.0205+.0035*math.sin(4*a+ph[13]))*(1-.88*g); up=sm_(u/.20); fall=1-sm_((u-.14)/.86); low=.0035 if g<.5 else -.002
                z=(low+(hp-low)*up)*fall if u>=.14 else low+(hp-low)*up; z+=.0022*npn(x*7+k*3,y*7)*math.sin(math.pi*min(1.,max(0.,u)))*(1-g); z=min(z,.025)-(.004 if j_==nr else 0)-(.010 if j_==0 else 0); V.append((cx+x,y,z))
        for j_ in range(nr):
            for i in range(m): a=j_*m+i; b=j_*m+(i+1)%m; F+=[(a,a+m,b+m),(a,b+m,b)]
        s=mesh_np('sr',V,F,'snow'); box_uv(s); print('rim',k,'max',round(max(v[2] for v in V),4),'outer',round(max(v[2] for v in V[-m:]),4)); out.append(s)
    return finish('steps',out)
def npn(x,y): return float(npnoise(np.array([[x,y,.5]]))[0])
def sm_(t): t=max(0.,min(1.,t)); return t*t*(3-2*t)
def post_lamp():
    clear(); mb=MB(97); rf=MB(98); R=mb.r; H=1.9
    k=rock(530,(.34,.32,.20),4,.55,10,'stone_cut'); mb.add_obj(k,'stone_cut'); bpy.data.objects.remove(k)
    mb.beam((0,0,.02),(.006,0,1.40),.088,.088,'wood_grey',.010,(0,1,0),.10,.006,.94); W=.118; z0,z1=1.445,1.705
    for a in(0,1):
        for s in(-1,1): d=Vector((s,0,0)) if a==0 else Vector((0,s,0)); mb.beam(d*.035+Zu*1.24,d*.105+Zu*1.40,.026,.030,'wood_grey',.003,Zu,.06)
    mb.beam((-.15,0,1.395),(.15,0,1.395),.050,.036,'wood_grey',.005,Zu,.1); mb.beam((0,-.15,1.392),(0,.15,1.392),.050,.034,'wood_grey',.005,Zu,.1)
    mb.box((0,0,1.424),(.285,.285,.022),'wood_dark',.005,0,.1); mb.box((0,0,1.440),(.262,.262,.012),'wood_dark',.003,0,.1)
    for sx in(-1,1):
        for sy in(-1,1): mb.beam((sx*(W-.012),sy*(W-.012),1.44),(sx*(W+.006),sy*(W+.006),1.735),.020,.020,'wood_dark',.0025,(0,1,0),.06,.001)
    for s in(-1,1):
        for z,w in((z0+.004,W-.010),(z1+.006,W+.004)): mb.beam((-w-.012,s*w,z),(w+.012,s*w,z),.014,.018,'wood_dark',.002,Zu,.06); mb.beam((s*w,-w-.006,z),(s*w,w+.006,z),.014,.018,'wood_dark',.002,Zu,.06)
    for i,n in enumerate(DIRS): lattice(mb,n,W-.004,z0+.006,z1,W-.016,(-.036,.035),[z0+(z1-z0)*k for k in(.34,.68)],m='wood_dark',sz=(.008,.007)); paper(mb,n*(W-.0125)+Zu*(z0),n,2*W-.044,z1-z0+.004,3,3,nu=26,nv=34,seed=i+31)
    fz=candle(mb,1.446,.06,.045)
    # 方錐小屋頂：四坡板
    zr=1.900; hs=.245; ze=1.735
    for i,n in enumerate(DIRS):
        r=Zu.cross(n)
        for k in range(4):
            f0,f1=k/4,(k+1)/4+.05; w0,w1=hs*(1-f0)+.004,hs*(1-min(f1,.985)); za=ze+(zr-ze)*f0**1.12; zb=ze+(zr-ze)*min(1,f1)**1.12; up=.004*0
            a,b,c,d=n*w0-r*w0+Zu*za,n*w0+r*w0+Zu*za,n*w1+r*w1+Zu*zb,n*w1-r*w1+Zu*zb; nn=(b-a).cross(d-a).normalized(); th=.011; vs=[a,b,c,d]; lo=[v-nn*th for v in vs]; ns=[]
            fs=[((0,1,2,3),nn,vs),]
            rf.raw('wood_grey',vs,[nn]*4,[((v-a).dot(r),(v-a).dot((d-a).normalized())) for v in vs],[(0,1,2,3)]); rf.raw('wood_grey',lo,[-nn]*4,[((v-a).dot(r),(v-a).dot((d-a).normalized())) for v in lo],[(3,2,1,0)]); e=(n-Zu*.2).normalized(); rf.raw('wood_grey',[a,b,lo[1],lo[0]],[e]*4,[(0,0),(2*w0,0),(2*w0,th),(0,th)],[(3,2,1,0)])
        rf.beam(n*(hs+.012)-r*(hs+.012)+Zu*(ze+.006),n*.012-r*.012+Zu*(zr+.012),.020,.016,'wood_dark',.003,Zu,.08); mb.beam(n*(hs-.012)-r*(hs-.008)+Zu*(ze-.014),n*(hs-.012)+r*(hs-.008)+Zu*(ze-.014),.018,.024,'wood_dark',.003,Zu,.08); mb.beam(n*(W+.008)-r*(hs-.02)+Zu*1.722,n*(W+.008)+r*(hs-.02)+Zu*1.722,.018,.022,'wood_dark',.003,Zu,.08)
    rf.lathe((0,0,zr-.005),[(.030,0),(.034,.004),(.034,.016),(.024,.022),(.022,.028),(.030,.040),(.030,.052),(.018,.066),(0,.071)],'wood_dark',40,wob=.03)
    ot=rf.build('pr'); sn=snow2(ot,T=.085,R=.085,res=.0085,seed=41,nmin=.3,jump=.06,lump=.24,lump_size=.10,smooth=6,inflate=.007,edge_noise=.3,maxtris=16000)
    setlight('post',(0,0,fz)); return finish('post_lamp',mb.build('p')+ot+[sn])
def stave_tub(mb,c,r0,r1,h,n=18,m='hinoki',hoops=(.22,.74),t=.013,floor=.03,rz=0.,handle=None):
    """桶：一片片側板 + 銅/竹箍 + 底板。handle='arch' 手桶提把；'ears' 兩片高耳。"""
    c=Vector(c); R=mb.r
    for i in range(n):
        a0,a1=2*math.pi*i/n+rz+.006,2*math.pi*(i+1)/n+rz-.006; hh=h+R.uniform(-.0008,.0008); 
        if handle and i in(0,n//2): hh=h*1.62
        k=5; V=[];N=[];U=[];F=[]; u0=R.random()*3; vb=hboard(mb.rc,.05); tn=mb.tone(m)
        prof=[(0,-t),(0,0),(.0015,.0012),(hh-.003,.0012),(hh,-.001),(hh,-t+.001),(hh-.003,-t-.0004),(.004,-t)]
        for j,(z,o) in enumerate(prof):
            f=z/h; rr=r0+(r1-r0)*f+o
            for q in range(k): a=a0+(a1-a0)*q/(k-1); e=(.0008 if q in(0,k-1) and o>-.002 else 0); V.append(c+Vector((math.cos(a)*(rr-e),math.sin(a)*(rr-e),z))); s_=1 if o>-.002 else -1; nz_=1 if j in(4,5) else 0; N.append(Vector((math.cos(a)*s_,math.sin(a)*s_,nz_*1.5)).normalized()); U.append((u0+z+(0 if o>-.002 else .3),vb+rr*(a-a0)))
        for j in range(len(prof)-1):
            for q in range(k-1): b=j*k+q; F.append((b,b+1,b+k+1,b+k))
        mb.raw(m,V,N,U,F,tn,True)
        for q in(0,k-1):  # 側面
            idx=[j*k+q for j in range(len(prof))]; nn=Vector((-math.sin(a0 if q==0 else a1),math.cos(a0 if q==0 else a1),0))*(-1 if q==0 else 1); mb.raw(m,[V[x] for x in idx],[nn]*len(idx),[U[x] for x in idx],[tuple(range(len(idx)))],tn,True)
    for f in hoops: rr=r0+(r1-r0)*f+.0022; mb.lathe(c+Vector((0,0,h*f)),[(rr-.002,-.007),(rr+.0004,-.0068),(rr+.0010,-.005),(rr+.0012+(r1-r0)/h*.01,.005),(rr+.0006,.0068),(rr-.002,.007)],'copper',72)
    rf_=r0+(r1-r0)*(floor/h)-t+.001; mb.lathe(c+Vector((0,0,floor)),[(0,-.012),(rf_,-.012),(rf_,0),(0,0)],m,56)
    if handle: 
        d=Vector((math.cos(rz+math.pi/n),math.sin(rz+math.pi/n),0)); f=1.45; rr=r0+(r1-r0)*f; mb.beam(c-d*(rr+.022)+Zu*(h*f),c+d*(rr+.022)+Zu*(h*f),.021,.024,m,.004,Zu,.05,.0008)
def props():
    clear(); mb=MB(99); R=mb.r
    st=rock(541,(1.34,1.06,.32),6,.36,16,'stone_dark'); zt=max(v.co.z for v in st.data.vertices); zs=np.array([v.co.z for v in st.data.vertices]); 
    top=np.percentile(zs,96)
    for v in st.data.vertices: 
        if v.co.z>top-.03: v.co.z=top-.03+(v.co.z-top+.03)*.18
    sh=top-.03+.004; st.location.z=-sh+.10; bpy.context.view_layer.update(); bvh=BVHTree.FromObject(st,bpy.context.evaluated_depsgraph_get())
    def zat(x,y):
        h=[bvh.ray_cast(Vector((x+dx,y+dy,1)),Vector((0,0,-1)))[0] for dx in(-.02,0,.02) for dy in(-.02,0,.02)]; h=[q.z for q in h if q is not None]; return (max(h) if h else .1)-st.location.z*0
    st.data.transform(Matrix.Translation(st.location)); st.location=(0,0,0); bpy.context.view_layer.update(); bvh=BVHTree.FromObject(st,bpy.context.evaluated_depsgraph_get())
    # 湯桶、手桶
    z=zat(-.27,.10); stave_tub(mb,(-.27,.10,z),.105,.118,.115,20,'hinoki',rz=.3)
    z=zat(-.03,.17); stave_tub(mb,(-.03,.17,z),.085,.100,.165,18,'hinoki',(.18,.80),handle='arch',rz=.5)
    # 疊好的毛巾：三層對折
    def towel(cx,cy,z,w,d,h,m,rz,seed):
        M=Matrix.Translation((cx,cy,z))@Matrix.Rotation(rz,4,'Z'); t=MB(seed)
        for k in range(3):
            hh=h/3; zz=k*hh
            def fn(u,v,zz=zz,hh=hh,k=k):
                a=(u-.0)*2*math.pi; ex=(abs(math.cos(a))**.42)*math.copysign(1,math.cos(a)); ez=(abs(math.sin(a))**.80)*math.copysign(1,math.sin(a)); y=(v-.5)*d*(1-.05*abs(math.sin(a))**3*0); f=1+.018*noise.noise(Vector((y*22,k*3.1,seed))); return Vector((ex*w/2*f,y+.0025*noise.noise(Vector((ex*9,k,seed*2.))),zz+hh/2+ez*hh*.49+.0040*noise.noise(Vector((ex*w*14,y*14,k*.4+seed)))-.0035*max(0,abs(2*v-1)-.86)/.14*(1 if ez>0 else -1)))
            t.grid(fn,48,26,m,(w*2+.03,d))
            for v in(0,1): P=[fn(i/48,v) for i in range(48)]; c=sum(P,Vector())/48; t.raw(m,P+[c],[Vector((0,-1 if v==0 else 1,0))]*49,[(p.x,p.z) for p in P]+[(c.x,c.z)],[(i,(i+1)%48,48) for i in range(48)])
        mb.merge(t,M)
    z=zat(.20,.17); towel(.205,.17,z+.001,.21,.15,.046,'fabric_white',.12,3); towel(.200,.172,z+.047,.20,.142,.040,'fabric_navy',.05,4); towel(.207,.168,z+.087,.19,.135,.036,'fabric_white',.17,5)
    # 托盤、德利、豬口
    c=Vector((.21,-.115,0)); c.z=zat(.21,-.115); w,d=.30,.20
    def tray(u,v):
        x,y=u*2-1,v*2-1; m=max(abs(x),abs(y)); return Vector((x*w/2,y*d/2,.006+(.016*max(0,(m-.90)/.10)**1.3 if m>.90 else 0)))
    t=MB(7); t.grid(tray,60,48,'lacquer_red',(w,d),double=.0045); mb.merge(t,Matrix.Translation(c)@Matrix.Rotation(-.10,4,'Z'))
    for s in(-1,1): mb.box(c+Vector((s*.10,0,.002)),(.014,.15,.007),'lacquer_black',.002)
    b=c+Vector((-.055,.02,.0085)); mb.lathe(b,[(0,0),(.024,0),(.0255,.0015),(.0265,.004),(.034,.018),(.0385,.036),(.0390,.052),(.035,.072),(.025,.090),(.0155,.103),(.0125,.113),(.0128,.124),(.0165,.134),(.0205,.1385),(.0208,.1400),(.0190,.1398),(.0140,.133),(.0102,.122),(.0095,.105)],'ceramic_white',72,wob=.012); mb.lathe(b,[(.0392,.046),(.0397,.047),(.0396,.0535),(.0386,.056)],'ceramic_blue',72)
    for x,y in((.045,.035),(.075,-.040)): q=c+Vector((x,y,.0085)); mb.lathe(q,[(0,.002),(.013,.002),(.0135,0),(.0155,0),(.0158,.004),(.0215,.014),(.0262,.027),(.0278,.0385),(.0272,.0392),(.0262,.0382),(.0245,.027),(.0195,.0145),(.012,.0088),(0,.0082)],'ceramic_white',64,wob=.012); mb.lathe(q,[(.0268,.0288),(.0274,.0295),(.0281,.0345),(.0282,.036)],'ceramic_blue',64); mb.lathe(q,[(0,.0268),(.0244,.0268)],'glass',48)
    # 木屐一雙
    def geta(cx,cy,rz):
        z=zat(cx,cy); t=MB(int(cx*100)+50); L,W=.225,.092
        def outline(a): x=math.cos(a); y=math.sin(a); return Vector((abs(x)**.62*math.copysign(1,x)*W/2,abs(y)**.55*math.copysign(1,y)*L/2,0))
        n=72; pts=[outline(2*math.pi*i/n) for i in range(n)]; z0,z1=.036,.056; pr=[(.0,z0,-1),(.955,z0,-1),(1.,z0+.003,0),(1.,z1-.003,0),(.965,z1,1),(.5,z1+.0004,1),(0,z1,1)]; V=[];N=[];U=[];F=[]
        for f,zz,nz_ in pr:
            for i in range(n): p=pts[i]*f; V.append(p+Zu*(zz-.0035*(p.y/L*2)**2*0)); out_=pts[i].normalized(); N.append((out_*(1 if nz_==0 else .001)+Zu*nz_).normalized()); U.append((p.y,p.x+zz))
        for j in range(len(pr)-1):
            for i in range(n): a,b=j*n+i,j*n+(i+1)%n; F.append((a,b,b+n,a+n))
        t.raw('wood_light',V,N,U,F)
        for y in(.048,-.052): t.beam((-W/2+.002,y,.018),(W/2-.002,y,.018),.020,.036,'wood_light',.0025,Zu,.05)
        for s in(-1,1): P=[Vector((0,.070,z1-.004)),Vector((s*.005,.066,z1+.016)),Vector((s*.022,.036,z1+.030)),Vector((s*.036,-.006,z1+.026)),Vector((s*.040,-.040,z1+.010)),Vector((s*.040,-.052,z1-.006))]; Q=[tuple(p) for p in bez_(P,22)]; t.tube(Q,[.0048+.0022*math.sin(math.pi*i/21) for i in range(22)],'fabric_navy',16,noise_amp=.06)
        t.tube([(0,.072,z1-.006),(0,.070,z1+.010),(0,.064,z1+.020)],.0040,'fabric_navy',14); mb.merge(t,Matrix.Translation((cx,cy,z))@Matrix.Rotation(rz,4,'Z'))
    geta(-.245,-.165,.10); geta(-.125,-.175,-.05)
    s=snow2([st],T=.030,R=.05,res=.011,seed=51,nmin=.55,jump=.05,lump=.5,lump_size=.09,smooth=5,inflate=.005,edge_noise=.5,maxtris=12000,mask=lambda p,n:(p.x/.56)**2+(p.y/.40)**2>1.0)
    bake_mods(st,26000); return finish('props_onsen',mb.build('po')+[st,s])
def bez_(P,n):
    """Catmull-Rom"""
    P=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; out=[]; m=len(P)-3
    for i in range(n): t=i/(n-1)*m; k=min(int(t),m-1); u=t-k; a,b,c,d=P[k:k+4]; out.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return out
ALL=dict(gate=gate,fence=fence,steps=steps,post=post_lamp,props=props)
if __name__=='__main__':
    NOSHOT='--noshot' in sys.argv; which=[a for a in sys.argv[1:] if a[0]!='-'] or list(ALL); reset()
    for k in which:
        t=time.time(); ALL[k](); print('B',k,round(time.time()-t,1),flush=True)
        if NOSHOT: continue
        washi_preview(); N='shots/models/garden_'
        W=lambda x,y,z,p:((x,y,z),p,WARM,.04)
        if k=='gate': L=[W(-1.45,-.6,2.0,10),W(1.45,-.6,2.0,10),W(-1.2,-2.4,.4,26),W(1.5,-2.2,.4,26)]; preview(N+'gate.jpg',(1.3,-7.2,1.75),(0,0,1.75),40,(1000,850),40,'night',L,ground=0,exposure=.5); preview(N+'gate_close.jpg',(-.6,-3.1,1.9),(-.75,0,2.55),40,(1000,800),40,'night',L,ground=0,exposure=.5)
        if k=='fence': L=[W(-.7,-1.1,.35,8),W(1.2,-1.3,.35,8)]; preview(N+'fence.jpg',(.5,-3.0,1.25),(0,0,.58),45,(1000,700),40,'night',L,ground=0,exposure=.5); preview(N+'fence_close.jpg',(-.2,-1.0,1.25),(-.45,0,.92),45,(1000,700),40,'night',L,ground=0,exposure=.5)
        if k=='steps': L=[W(-1.6,-.9,.35,8),W(1.2,-.9,.35,8)]; preview(N+'steps.jpg',(0,-4.2,2.2),(0,0,0),45,(1000,480),40,'night',L,ground=0,exposure=.5); preview(N+'steps_close.jpg',(-.9,-1.5,.9),(-.6,0,.02),45,(1000,700),40,'night',L,ground=0,exposure=.5)
        if k=='post': L=[W(-.7,-1.1,.35,8),W(.8,-1.2,1.2,6)]; preview(N+'post_lamp.jpg',(.9,-3.6,1.5),(0,0,1.02),45,(700,1000),40,'night',L,ground=0,exposure=.5); preview(N+'post_lamp_close.jpg',(.35,-1.05,1.75),(0,0,1.66),45,(800,800),40,'night',L,ground=0,exposure=.5)
        if k=='props': L=[W(-.6,-.7,.55,6),W(.8,-.5,.4,5)]; preview(N+'props.jpg',(.25,-1.55,1.05),(0,0,.12),45,(1000,750),48,'night',L,ground=0,exposure=.6); preview(N+'props_close.jpg',(.33,-.85,.48),(.08,.0,.14),45,(1000,750),48,'night',L,ground=0,exposure=.6)
        print('T',k,round(time.time()-t,1))
