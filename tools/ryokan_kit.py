"""旅館專用零件庫（build_ryokan / build_interior 共用）：牆面座標框 Fr、障子、格子戶、板牆、欄杆、屋面 Slope（椽木/瓦/雪/冰柱）。"""
import sys,os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib'))
from onsen import *
import contextlib,logging
class quiet:
    """匯出時擋掉 C 層與 python 的 INFO 訊息"""
    def __enter__(s):
        logging.disable(logging.INFO); sys.stdout.flush(); s.o=os.dup(1); s.n=os.open(os.devnull,os.O_WRONLY); os.dup2(s.n,1); return s
    def __exit__(s,*a): sys.stdout.flush(); os.dup2(s.o,1); os.close(s.n); os.close(s.o)
def export_q(name,objs):
    with quiet(): export(name,objs)
    t=0
    for o in objs: o.data.calc_loop_triangles(); t+=len(o.data.loop_triangles)
    print(f'EXPORTED {name} tris={t} KB={os.path.getsize(ROOT+"/public/models/"+name+".glb")//1024} {time.strftime("%H:%M:%S")}',flush=True); return t
def ns(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def nz(*p): return noise.noise(Vector((p+(0,0,0))[:3]))
class Fr:
    """牆面座標框：u 沿牆、n 朝外、z 上。p(u,z,off)"""
    def __init__(s,o,a,n): s.o,s.a,s.n=Vector(o),Vector(a).normalized(),Vector(n).normalized()
    def p(s,u,z,off=0): return s.o+s.a*u+s.n*off+Vector((0,0,z))
FRONT=Fr((0,0,0),(1,0,0),(0,-1,0))
Z=Vector((0,0,1))
class K(MB):
    def tube(s,pts,rad,m,seg=14,caps=True,noise_amp=0.,uvscale=1.,smooth=True):
        """少點折線自動用 Catmull-Rom 圓滑化，避免看得到折角"""
        n=len(pts)
        if smooth and 3<=n<=9:
            P=[Vector(p) for p in pts]; R_=list(rad) if hasattr(rad,'__len__') else [rad]*n; q=[];r=[]; k=5
            for i in range(n-1):
                a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,n-1)]
                for j in range(k): t=j/k; q.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)); r.append(R_[i]+(R_[i+1]-R_[i])*t)
            pts=q+[P[-1]]; rad=r+[R_[-1]]
        MB.tube(s,pts,rad,m,seg,caps,noise_amp,uvscale)
    def bv(s,F,u,z0,z1,w,d,off,m,bevel=.004,seg=.4,warp=0.):   # 直料
        s.beam(F.p(u,z0,off),F.p(u,z1,off),w,d,m,bevel,F.n,seg,warp)
    def bh(s,F,u0,u1,z,h,d,off,m,bevel=.004,seg=.4,warp=0.):   # 橫料
        s.beam(F.p(u0,z,off),F.p(u1,z,off),d,h,m,bevel,(0,0,1),seg,warp)
    def panel(s,F,u0,u1,z0,z1,off,m,openings=(),cell=.38,flip=False,ztop=None,th=0):
        """大平面切成 ≤cell 的格，openings=[(u0,u1,z0,z1)] 挖洞。法線朝 +n（flip 朝 -n）。"""
        cu={u0,u1}; cz={z0,z1}
        for a,b,c,d in openings: cu|={max(u0,min(u1,a)),max(u0,min(u1,b))}; cz|={max(z0,min(z1,c)),max(z0,min(z1,d))}
        def fill(c):
            c=sorted(c); o=[c[0]]
            for a,b in zip(c,c[1:]):
                if b-a<1e-4: continue
                k=max(1,math.ceil((b-a)/cell)); o+=[a+(b-a)*i/k for i in range(1,k+1)]
            return o
        U=fill(cu); W=fill(cz); n=-F.n if flip else F.n; V=[];N=[];T=[];Fc=[]; ou,ov=s.r.random()*5,s.r.random()*5; flipw=(F.a.cross(Z).dot(n)<0)
        for a,b in zip(U,U[1:]):
            for c,d in zip(W,W[1:]):
                mu,mz=(a+b)/2,(c+d)/2
                if any(q[0]<mu<q[1] and q[2]<mz<q[3] for q in openings): continue
                pts=[(a,c),(b,c),(b,d),(a,d)]
                if ztop:
                    if min(ztop(a),ztop(b))<=c:
                        if max(ztop(a),ztop(b))<=c: continue
                    pts=[(x,min(y,max(c,ztop(x)))) for x,y in pts]
                k=len(V); V+=[F.p(x,y,off) for x,y in pts]; N+=[n]*4; T+=[(ou+x,ov+y) for x,y in pts]; f=(k,k+1,k+2,k+3); Fc.append(f[::-1] if flipw else f)
        if V: s.raw(m,V,N,T,Fc)
    def boards(s,F,u0,u1,z0,z1,off,m='wood_dark',openings=(),w=.17,t=.02,gap=.005,ztop=None,horiz=False,batten=None,lap=False):
        """一片片板牆（直板或橫板），避開開口。"""
        if horiz:
            z=z0
            while z<z1-.02:
                h=min(w*s.r.uniform(.94,1.06),z1-z); cuts=[(u0,u1)]
                for a,b,c,d in openings:
                    if c<z+h*.6 and d>z+h*.4: cuts=[q for x,y in cuts for q in((x,min(y,a)),(max(x,b),y)) if q[1]-q[0]>.03]
                for x,y in cuts:
                    n=max(1,round((y-x)/3.2));
                    for i in range(n): s.bh(F,x+(y-x)*i/n+.002,x+(y-x)*(i+1)/n-.002,z+h/2,h-(0 if lap else gap),t,off+t/2+s.r.uniform(-.0015,.0015),m,.004)
                z+=h
            return
        u=u0
        while u<u1-.02:
            ww=min(w*s.r.uniform(.86,1.14),u1-u);
            if u1-u-ww<.05: ww=u1-u
            c=u+ww/2; top=min(z1,ztop(c)) if ztop else z1; spans=[(z0,top)]
            for a,b,cc,d in openings:
                if a<c<b: spans=[q for x,y in spans for q in((x,min(y,cc)),(max(x,d),y)) if q[1]-q[0]>.03]
            mv=m if m!='wood_dark' or w<.1 else s.r.choices(('wood_dark','wood_black','wood_grey'),(.80,.14,.06))[0]   # 個別板子老化程度不同
            for x,y in spans: s.bv(F,c,x,y,ww-gap,t,off+t/2+s.r.uniform(-.002,.002),mv,.004,.4,.002)
            u+=ww
        for z in (batten or []):
            cuts=[(u0,u1)]
            for a,b,c,d in openings:
                if c-.03<z<d+.03: cuts=[q for x,y in cuts for q in((x,min(y,a)),(max(x,b),y)) if q[1]-q[0]>.03]
            for x,y in cuts: s.bh(F,x,y,z,.045,.02,off+t+.01,m,.005,.4,.002)
    def paper(s,F,u0,u1,z0,z1,off,m='shoji',cell=.25):
        nu=max(1,math.ceil((u1-u0)/cell)); nv=max(1,math.ceil((z1-z0)/cell)); s.grid(lambda a,b:F.p(u0+(u1-u0)*a,z0+(z1-z0)*b,off),nu,nv,m,(u1-u0,z1-z0),flip=F.a.cross(Z).dot(F.n)<0,double=.0016)
    def shoji(s,F,u0,u1,z0,z1,off=0,nx=4,nzz=6,koshi=0.,m='wood_light',ext=True,ext_m='wood_dark',paper_m='shoji',st=.034):
        """障子一片：框+立體組子(室內側)+紙(室外側)；ext=紙外側再加防護格子。off=框中心的 n 位置。"""
        j=s.r.uniform(-.001,.001); d=.03
        for u in(u0+st/2,u1-st/2): s.bv(F,u,z0,z1,st,d,off+j,m,.003)
        a,b=u0+st,u1-st; zb=z0+.05; zt=z1-.04
        s.bh(F,a-.004,b+.004,z0+.025,.05,d*.94,off+j,m,.003); s.bh(F,a-.004,b+.004,z1-.02,.04,d*.94,off+j,m,.003)
        if koshi:
            s.bh(F,a-.003,b+.003,z0+koshi,.032,d*.9,off+j,m,.003); s.boards(F,a-.002,b+.002,z0+.045,z0+koshi-.01,off-.004,m,w=.2,t=.008,gap=.001); zb=z0+koshi+.016
        for i in range(1,nx): s.bv(F,a+(b-a)*i/nx,zb,zt,.0075,.015,off-.004,m,.0012,0)
        for i in range(1,nzz): s.bh(F,a,b,zb+(zt-zb)*i/nzz,.0075,.013,off-.004,m,.0012,0)
        s.paper(F,a-.004,b+.004,zb-.004,zt+.004,off+.0065,paper_m)
        if ext:
            for i in range(1,nx): s.bv(F,a+(b-a)*i/nx,zb,zt,.011,.012,off+.018,ext_m,.002,0)
            for i in range(1,nzz): s.bh(F,a,b,zb+(zt-zb)*i/nzz,.011,.012,off+.016,ext_m,.002,0)
    def gdoor(s,F,u0,u1,z0,z1,off=0,nx=2,nzz=4,koshi=.45,m='wood_dark',st=.05,bars=0,glass=True):
        """木框玻璃格子戶。bars>0 → 密直格子。"""
        d=.034
        for u in(u0+st/2,u1-st/2): s.bv(F,u,z0,z1,st,d,off,m,.004)
        a,b=u0+st,u1-st; s.bh(F,a-.004,b+.004,z0+.04,.08,d*.94,off,m,.004); s.bh(F,a-.004,b+.004,z1-.03,.06,d*.94,off,m,.004); zb=z0+.08; zt=z1-.06
        if koshi: s.bh(F,a-.003,b+.003,z0+koshi,.045,d*.92,off,m,.004); s.boards(F,a-.002,b+.002,z0+.07,z0+koshi-.02,off-.006,m,w=.13,t=.012,gap=.003); zb=z0+koshi+.022
        for i in range(1,nx): s.bv(F,a+(b-a)*i/nx,zb,zt,.016,.022,off,m,.002,0)
        for i in range(1,nzz): s.bh(F,a,b,zb+(zt-zb)*i/nzz,.016,.02,off,m,.002,0)
        for i in range(1,bars): s.bv(F,a+(b-a)*i/bars,zb,zt,.014,.018,off+.014,m,.002,0)
        if glass: s.paper(F,a-.004,b+.004,zb-.004,zt+.004,off-.002,'glass',.6)
    def frame(s,F,u0,u1,z0,z1,off=0,w=.07,d=.1,m='wood_black',sill=True):
        for u in(u0-w/2,u1+w/2): s.bv(F,u,z0-(w if sill else 0),z1,w,d,off,m,.006)
        s.bh(F,u0-w-.05,u1+w+.05,z1+w/2,w,d*1.12,off,m,.006)
        if sill: s.bh(F,u0-w-.04,u1+w+.04,z0-w/2,w*.9,d*1.35,off+.01,m,.006)
    def post(s,F,u,z0,z1,w=.2,off=0,m='wood_black',base=True,warp=.006):
        s.bv(F,u,z0+(.0 if not base else .0),z1,w*s.r.uniform(.95,1.05),w*s.r.uniform(.95,1.05),off,m,.012,.4,warp)
    def tenon(s,F,u,z,off,m='wood_black'):   # 出頭榫 + 楔
        s.box(F.p(u,z,off+.03),(.055,.1,.12) if abs(F.n.y)>.5 else (.1,.055,.12),m,.008);
        s.bv(F,u,z-.085,z+.085,.018,.024,off+.045,'wood_mid',.003,0)
    def railing(s,F,u0,u1,z,h=.85,step=.9,off=0,m='wood_black',ends=(.14,.14)):
        n=max(1,round((u1-u0)/step)); us=[u0+(u1-u0)*i/n for i in range(n+1)]
        for i,u in enumerate(us):
            big=i%2==0; s.bv(F,u,z,z+h-(.02 if big else .16),.075 if big else .055,.075 if big else .055,off,m,.007,.4,.003)
        e0,e1=u0-ends[0],u1+ends[1]
        def rail(zr,hh,dd,rnd=.01):
            k=max(1,round((e1-e0)/3.6));
            for i in range(k): s.bh(F,e0+(e1-e0)*i/k,e0+(e1-e0)*(i+1)/k-.003,zr+s.r.uniform(-.003,.003),hh,dd,off,m,rnd,.4,.005)
        rail(z+h,.07,.095,.022); rail(z+h-.17,.05,.055,.012); rail(z+h-.42,.045,.05); rail(z+.12,.06,.07)
        for a,b in zip(us,us[1:]):   # 斗束：上兩橫桿之間短柱、下段細直桿
            for k in(.33,.66): u=a+(b-a)*k; s.bv(F,u,z+h-.16,z+h-.03,.04,.045,off,m,.006,0)
            for k in(.5,): u=a+(b-a)*k; s.bv(F,u,z+.14,z+h-.18,.035,.035,off,m,.005,0)
    def lathe_at(s,c,prof,m,seg=32,**k): s.lathe(c,prof,m,seg,**k)
class Slope:
    """單一屋面：eave 角點 o、沿簷 a、往內 b；s=距簷口水平距離。ul(s)->(u起,u迄)。top z=ze+f(s)。"""
    def __init__(q,o,a,b,ze,tan,S,ul,sori=.05,seed=1,ridge=True,Sr=None):
        q.Sr=Sr or S; q.sag=.10 if q.Sr>4 else 0
        q.o=Vector((o[0],o[1],0)); q.a=Vector(a); q.b=Vector(b); q.ze,q.tan,q.S,q.ul,q.seed,q.ridge,q.sori=ze,tan,S,ul,seed,ridge,sori
    def zf(q,s): return q.ze+q.tan*s+q.sori*math.exp(-max(s,-.3)/.7)-q.sag*math.sin(min(1,max(0,s/q.Sr))*math.pi)
    def P(q,u,s,h=0): p=q.o+q.a*u+q.b*s; return Vector((p.x,p.y,q.zf(s)+h))
    def smax(q,u):
        lo=q.S
        if q.ul(0)[0]<=u<=q.ul(0)[1]:
            k=q.S/40
            for i in range(41):
                a,b=q.ul(k*i)
                if not(a-1e-6<=u<=b+1e-6): return k*max(0,i-1)
        return lo
    def frame_under(q,mb,wall_s,rafter=.3,rs=(.062,.085),deck_to=None,m='wood_black',m2='wood_dark',back=.12):
        """垂木、化粧裏板、廣小舞、瓦座、鼻先。由下往上看得到的全部。"""
        ua,ub=q.ul(0); n=round((ub-ua-.12)/rafter); h=rs[1]; dk=.075+.0
        for i in range(n+1):
            u=ua+.06+(ub-ua-.12)*i/n+mb.r.uniform(-.006,.006); sm=min(q.smax(u),wall_s+back)
            if sm<.25: continue
            k=max(1,round(sm/1.1)); P=[q.P(u,.05+(sm-.05)*j/k,-dk-.022-h/2) for j in range(k+1)]
            for a,b in zip(P,P[1:]): mb.beam(a,b,rs[0],h,m,.006,seg=.45)
        # 裏板
        s=.02; w=.16
        while s<wall_s+back:
            a,b=q.ul(s); a+=.01; b-=.01
            if b-a>.1:
                k=max(1,round((b-a)/2.9));
                for i in range(k): mb.beam(q.P(a+(b-a)*i/k,s+w/2,-dk-.011),q.P(a+(b-a)*(i+1)/k-.003,s+w/2,-dk-.011),w-.004,.018,m2,.003,up=(q.b.x*-q.tan,q.b.y*-q.tan,1),seg=.4)
            s+=w
        k=max(1,round((ub-ua)/3.4));
        for i in range(k):
            a,b=ua+(ub-ua)*i/k,ua+(ub-ua)*(i+1)/k-.003
            mb.beam(q.P(a,.035,-.052),q.P(b,.035,-.052),.11,.034,m,.006,seg=.4,warp=.004)      # 廣小舞
            mb.beam(q.P(a,.03,-.108),q.P(b,.03,-.108),.03,.075,m,.006,seg=.4,warp=.003)      # 鼻隱
            mb.beam(q.P(a,.05,-.024),q.P(b,.05,-.024),.05,.024,m,.004,seg=.4)                # 瓦座
    def tiles(q,mb,rows=4,w=.272,d=.235,base=True,seed=0):
        r=random.Random(q.seed+seed); N=9; prof=[]
        for i in range(N+1):
            t=i/N; z=.044*math.exp(-((t-.13)/.115)**2)-.016*math.sin(math.pi*max(0,(t-.27)/.73)) + (.012 if t>.95 else 0); prof.append((t*w*1.03,z))
        up=(Z-q.b*0).normalized(); outv=-q.b; V=[];Nn=[];T=[];F=[]
        for j in range(rows):
            s0=j*d-.045; ua,ub=q.ul(max(0,s0)); n=int((ub-ua)/w)
            for i in range(n+1):
                u0=ua+i*w;
                if u0+w*.6>ub: continue
                dz=.03+r.uniform(-.004,.004); tilt=r.uniform(-.004,.004); jx=r.uniform(-.003,.003); L=d*1.25; o=len(V); s1=s0+L
                A=[q.P(u0+x+jx,s0+tilt,z+dz+.006) for x,z in prof]; B=[q.P(u0+x+jx,s1,z+.006) for x,z in prof]; C=[p-Vector((0,0,.075 if j==0 else .024)) for p in A]
                if j==0:
                    for k,(x,z) in enumerate(prof): C[k].z=q.zf(s0)+.012-.05*(.6+.4*math.sin(math.pi*x/w))
                nn=[]
                for k in range(N+1):
                    a,b=prof[max(0,k-1)],prof[min(N,k+1)]; g=(b[1]-a[1])/(b[0]-a[0]); nn.append((up-q.a*g-q.b*q.tan).normalized())
                V+=A+B+A+C; Nn+=nn+nn+[outv]*(2*N+2); T+=[(x,0) for x,_ in prof]+[(x,L) for x,_ in prof]+[(x,0) for x,_ in prof]+[(x,.05) for x,_ in prof]; w_=N+1; sg=q.a.cross(q.b).z>0
                for k in range(N):
                    f=(o+k,o+k+1,o+w_+k+1,o+w_+k); g=(o+2*w_+k+1,o+2*w_+k,o+3*w_+k,o+3*w_+k+1); F+=[f,g] if sg else [f[::-1],g[::-1]]
                if j==0:
                    c=q.P(u0+.13*w+jx,s0-.004,.022+dz); mb.lathe(c,[(0,.018),(.022,.018),(.03,.012),(.036,.018),(.043,.014),(.045,0),(.043,-.02)],'kawara',12,axis=outv)
        mb.raw('kawara',V,Nn,T,F)
        if base:
            n1=24; n2=max(3,int(q.S/.35)); fl=q.a.cross(q.b).z<0
            def fn(a,b): s=.1+(q.S-.1)*b; ua,ub=q.ul(s); return q.P(ua+(ub-ua)*a,s,.004)
            mb.grid(fn,n1,n2,'kawara',(ub-ua,q.S),flip=fl)
    def snow(q,mb,T=.3,over=.10,du=.075,ds=.10,notches=3,endR=lambda s:(.28,.28),lock=(False,False),ridge_h=.16,smax=None,R=None,nd=(.25,.6),tf=None):
        """厚雪：圓鼻簷口、外垂、起伏、滑落缺口。lock=該端為隅棟（與相鄰屋面接合，不圓、不缺）。"""
        r=random.Random(q.seed*7+3); ua,ub=q.ul(0); L=ub-ua; S=smax or q.S; R=R or T*.8
        nt=[(ua+L*(.08+.84*r.random()),r.uniform(.18,.6),r.uniform(*nd)) for _ in range(notches)]
        def e(u):
            k=1.
            if lock[0]: k=min(k,ns((u-ua)/1.2))
            if lock[1]: k=min(k,ns((ub-u)/1.2))
            v=over+k*(.055*nz(u*.7,q.seed)+.03*nz(u*2.3,q.seed+4)); c=0
            for a,w,d in nt: w2=w*(1+.3*nz(u*3,a)); c=max(c,d*ns((w2*1.25-abs(u-a))/(.8*w2)))
            return v-c*k*(1+.25*nz(u*4,7.7))
        tt=[0,.012,.035,.075,.13,.2,.28]; mid=max(2,int((L-.56)/du)); us=[x/L for x in tt]+[(.28+(L-.56)*i/mid)/L for i in range(1,mid)]+[1-x/L for x in tt[::-1]]
        ph=[-90,-68,-45,-22,0,20,38,55,72]; ms=max(3,int((S-R)/ds)); nr=len(ph)+ms+1; G=np.zeros((nr,len(us),3)); hip=np.full((nr,len(us),2),9.)
        for i,t in enumerate(us):
            u_=ua+L*t; ee=e(u_)
            for j in range(nr):
                sc=-ee+R
                if j<len(ph): ang=math.radians(ph[j]); s=sc-R*math.cos(ang); zz=(.45+.55*math.sin(ang)) if ang>0 else .45*(1+math.sin(ang)); dr=.085*math.cos(ang)*(1 if ee>0 else .2)
                else: k=(j-len(ph))/ms; s=sc+(S-sc)*k; zz=1.; dr=0
                a,b=q.ul(s); u=a+(b-a)*t; Ra,Rb=endR(s); da,db=u-a,b-u; k=1.
                if Ra>.01: x=min(1,da/Ra); k*=math.sqrt(max(0,1-(1-x)**2))
                if Rb>.01: x=min(1,db/Rb); k*=math.sqrt(max(0,1-(1-x)**2))
                p=q.P(u,s); th=T*(1+.26*nz(p.x*.55,p.y*.55,3.3)+.12*nz(p.x*1.6,p.y*1.6,9.1)+.05*nz(p.x*4.5,p.y*4.5,2.2)+.12*math.exp(-max(0,s)/.6))
                if tf: th*=tf(p)
                if q.ridge: th+=ridge_h*math.exp(-((q.S-s)/.33)**2)-(.10*math.exp(-((q.S-s)/.12)**2))
                dl=da if lock[0] and Ra<.01 else 9.; dr_=db if lock[1] and Rb<.01 else 9.; hip[j,i]=(dl,dr_)
                th-=T*.34*(math.exp(-dl/.20)+math.exp(-dr_/.20))     # 隅棟處積雪磨圓
                G[j,i]=(p.x,p.y,p.z+.03+th*zz*k-dr*k)
        dj=np.gradient(G,axis=0); di=np.gradient(G,axis=1); Nn=np.cross(di,dj); Nn/=np.maximum(np.linalg.norm(Nn,axis=2,keepdims=True),1e-9); fl=Nn[-3,len(us)//2,2]<0
        if fl: Nn=-Nn
        for c_,qv in((0,(q.a-q.b).normalized()),(1,(q.a+q.b).normalized())):   # 隅棟兩側法線接順
            w_=np.exp(-(hip[:,:,c_]/.17)**2)[:,:,None]; qv=np.array(qv[:]); Nn=Nn-w_*(Nn@qv)[:,:,None]*qv; Nn/=np.maximum(np.linalg.norm(Nn,axis=2,keepdims=True),1e-9)
        ar=np.concatenate([np.zeros((1,len(us))),np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=2),0)],0); w=len(us)
        F=[]
        for j in range(nr-1):
            for i in range(w-1): k=j*w+i; f=(k,k+1,k+w+1,k+w); F.append(f[::-1] if fl else f)
        mb.raw('snow',G.reshape(-1,3).tolist(),Nn.reshape(-1,3).tolist(),[(L*us[i],ar[j,i]) for j in range(nr) for i in range(w)],F); q.e=e
    def icicles(q,mb,per_m=5,Lm=.42,z=-.10,off=.02):
        r=random.Random(q.seed+99); ua,ub=q.ul(0); n=int((ub-ua)*per_m)
        for _ in range(n):
            u=ua+.1+(ub-ua-.2)*r.random(); g=.5+.5*nz(u*1.1,q.seed+20)
            if r.random()>g*1.5: continue
            l=Lm*(.12+.88*r.random()**2)*(.35+g); ro=min(.02,.007+.022*l)*r.uniform(.8,1.25); c=q.P(u,-max(.0,q.e(u))*.55 if q.e(u)>.05 else -off,z if q.e(u)>.05 else -.045); dx,dy=r.uniform(-.02,.02),r.uniform(-.02,.02)
            pts=[c+Vector((dx*k*k+.002*math.sin(k*9),dy*k*k,.05*(1-min(1,k*6))-l*k)) for k in(0,.08,.2,.4,.62,.82,1)]
            rr=[ro*1.7,ro*1.2,ro,ro*.78*r.uniform(.9,1.1),ro*.5,ro*.28,ro*.04]; mb.tube(pts,rr,'ice',7,caps=False,smooth=False)
def rail_snow(mb,p0,p1,w,T=.05,seed=0,gap=.25):
    """欄杆頂/窗台薄雪：沿線一條一條圓頂雪，厚薄不均、偶有斷缺。"""
    p0,p1=Vector(p0),Vector(p1); L=(p1-p0).length; ax=(p1-p0)/L; sd=ax.cross(Z).normalized(); r=random.Random(seed); x=0
    while x<L-.05:
        l=min(L-x,r.uniform(.5,2.2)); n=max(4,int(l/.07)); prof=[(-1,-.25),(-1.08,.15),(-.92,.55),(-.55,.88),(0,1),(.55,.88),(.92,.55),(1.08,.15),(1,-.25)]; V=[]
        for i in range(n+1):
            t=i/n; e=math.sqrt(max(0,1-(1-min(1,min(t,1-t)*l/.09))**2)); h=T*(1+.55*nz((x+t*l)*2.1,seed,p0.z)+.2*nz((x+t*l)*7,seed+3))*max(e,.03); ww=w/2*(.75+.3*e+.12*nz((x+t*l)*3.1,seed+8))
            V.append([p0+ax*(x+t*l)+sd*(a*ww)+Z*(b*h) for a,b in prof])
        G=np.array([[v[:] for v in row] for row in V]); di=np.gradient(G,axis=0); dj=np.gradient(G,axis=1); N=np.cross(dj,di); N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-9); fl=N[n//2,4,2]<0
        if fl: N=-N
        k=len(prof); F=[]
        for i in range(n):
            for j in range(k-1): q=i*k+j; f=(q,q+k,q+k+1,q+1); F.append(f)
        nn=(np.cross(G[n//2,5]-G[n//2,4],G[n//2+1,4]-G[n//2,4]))[2]
        if nn>0: F=[f[::-1] for f in F]
        mb.raw('snow',G.reshape(-1,3).tolist(),N.reshape(-1,3).tolist(),[(x+l*i/n,j*.02) for i in range(n+1) for j in range(k)],F); x+=l+(r.uniform(.05,gap) if r.random()<.6 else .01)
def stones(mb,x0,x1,y0,y1,ztop,seed=0,size=(.55,.8),th=.14,m='stone_floor',joint=.012):
    """切石鋪面：錯縫排列、每塊微傾、圓角。"""
    r=random.Random(seed); y=y0; row=0
    while y<y1-.05:
        d=min(r.uniform(*size)*.8,y1-y); d=y1-y if y1-y-d<.25 else d; x=x0-(r.random()*.4 if row%2 else 0)
        while x<x1-.02:
            w=r.uniform(size[0],size[1]*1.25); a,b=max(x,x0),min(x+w,x1); b=x1 if x1-b<.2 else b
            if b-a>.06:
                c=((a+b)/2,(y+y+d)/2); lx,ly=b-a-joint,d-joint; n1=max(2,int(lx/.12)); n2=max(2,int(ly/.12)); tz=r.uniform(-.004,.003); tx,ty=r.uniform(-.004,.004),r.uniform(-.004,.004); bv=.014; sd=r.random()*50
                xs=[-lx/2,-lx/2+bv*.35,-lx/2+bv]+[-lx/2+bv+(lx-2*bv)*i/n1 for i in range(1,n1)]+[lx/2-bv,lx/2-bv*.35,lx/2]; ys=[-ly/2,-ly/2+bv*.35,-ly/2+bv]+[-ly/2+bv+(ly-2*bv)*i/n2 for i in range(1,n2)]+[ly/2-bv,ly/2-bv*.35,ly/2]
                V=[];N=[];T=[];F=[]; nx,ny=len(xs),len(ys)
                def zz(px,py): dd=min(lx/2-abs(px),ly/2-abs(py)); q=min(1,max(0,dd/bv)); return ztop+tz+tx*px+ty*py-bv*(1-math.sqrt(1-(1-q)**2))+.004*nz(px*5+sd,py*5)+.0015*nz(px*19+sd,py*19)
                for py in ys:
                    for px in xs:
                        gx=(zz(px+.004,py)-zz(px-.004,py))/.008; gy=(zz(px,py+.004)-zz(px,py-.004))/.008; V.append((c[0]+px,c[1]+py,zz(px,py))); N.append(Vector((-gx,-gy,1)).normalized()); T.append((sd+px,sd+py))
                F=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)]; mb.raw(m,V,N,T,F)
                for (ax,ay,bx,by,no) in((-lx/2,-ly/2,lx/2,-ly/2,(0,-1,0)),(lx/2,-ly/2,lx/2,ly/2,(1,0,0)),(lx/2,ly/2,-lx/2,ly/2,(0,1,0)),(-lx/2,ly/2,-lx/2,-ly/2,(-1,0,0))):
                    k=max(1,round(max(abs(bx-ax),abs(by-ay))/.3))
                    for i in range(k):
                        p=[(ax+(bx-ax)*t,ay+(by-ay)*t) for t in(i/k,(i+1)/k)]; q=[(c[0]+p[0][0],c[1]+p[0][1],ztop-th),(c[0]+p[1][0],c[1]+p[1][1],ztop-th),(c[0]+p[1][0],c[1]+p[1][1],zz(*p[1])),(c[0]+p[0][0],c[1]+p[0][1],zz(*p[0]))]
                        mb.raw(m,q,[no]*4,[(p[0][0]+p[0][1]+sd,0),(p[1][0]+p[1][1]+sd,0),(p[1][0]+p[1][1]+sd,th),(p[0][0]+p[0][1]+sd,th)],[(0,1,2,3)])
            x+=w
        y+=d; row+=1
def lantern_box(mb,c,w,h,hang=None,m='wood_black',roof=False):
    """方形木框紙燈：四柱、上下框、細格、washi 四面。c=中心。"""
    x,y,z=c; a=w/2; fr=.022
    for sx in(-1,1):
        for sy in(-1,1): mb.beam((x+sx*a,y+sy*a,z-h/2-.012),(x+sx*a,y+sy*a,z+h/2+.02),fr,fr,m,.004,seg=0)
    for zz,t in((-h/2,.024),(h/2,.024)):
        for sx in(-1,1): mb.beam((x+sx*a,y-a,z+zz),(x+sx*a,y+a,z+zz),fr*.9,t,m,.004,seg=0); mb.beam((x-a,y+sx*a,z+zz),(x+a,y+sx*a,z+zz),fr*.9,t,m,.004,seg=0)
    for sx in(-1,1):
        for F in(Fr((x,y+sx*a,z),(1,0,0),(0,sx,0)),Fr((x+sx*a,y,z),(0,1,0),(sx,0,0))):
            mb.paper(F,-a+.008,a-.008,-h/2+.01,h/2-.01,-.004,'washi',.06)
            mb.bv(F,0,-h/2,h/2,.008,.008,.004,m,.0015,0)
            for k in(-.18,.18): mb.bh(F,-a,a,h*k,.008,.008,.004,m,.0015,0)
    mb.box((x,y,z+h/2+.022),(w*1.02,w*1.02,.012),m,.003); 
    if hang:   # 吊燈：紙底加細木格，光可以往下
        mb.grid(lambda u,v:(x+(u-.5)*(w-.012),y+(v-.5)*(w-.012),z-h/2+.002),4,4,'washi',(w,w),flip=True,double=.0016)
        for k in(-1/6,1/6): mb.beam((x+w*k,y-a,z-h/2-.004),(x+w*k,y+a,z-h/2-.004),.007,.008,m,.0015,seg=0); mb.beam((x-a,y+w*k,z-h/2-.0045),(x+a,y+w*k,z-h/2-.0045),.007,.007,m,.0015,seg=0)
    else: mb.box((x,y,z-h/2-.006),(w*.98,w*.98,.01),m,.003)
    if roof: mb.box((x,y,z+h/2+.04),(w*1.35,w*1.35,.024),m,.008)
    if hang:
        mb.tube([(x,y,z+h/2+.02),(x,y,z+h/2+.05),(x,y,hang)],.006,'iron',8); mb.lathe((x,y,z+h/2+.03),[(.0,.03),(.018,.028),(.022,.012),(.022,0)],'iron',12)
def chochin(mb,c,R=.25,H=.85,hang=None,text=None,face=(0,-1,0),nrib=17):
    """圓筒大提燈：竹圈一節節鼓起、上下黑木蓋、墨字貼曲面。"""
    c=Vector(c); prof=[]; n=nrib*6; hb=H-.12
    def rad(t): return R*(.80+.20*min(1,math.sin(math.pi*t)**.42 if 0<t<1 else 0))
    for i in range(n+1):
        t=i/n; k=(t*nrib)%1.; prof.append((rad(t)-.0095*(1-math.sin(math.pi*k)**.7 if 0<k<1 else 1),-hb/2+hb*t))
    mb.lathe(c,prof,'washi',64,wob=.012)
    for i in range(nrib+1): t=i/nrib; mb.lathe(c+Vector((0,0,-hb/2+hb*t)),[(rad(t)-.0075,-.0022),(rad(t)-.0035,-.0012),(rad(t)-.0035,.0012),(rad(t)-.0075,.0022)],'bamboo_dry',48)
    for sg in(1,-1):
        z=sg*hb/2; r0=R*.82; pr=[(0,z-.004),(r0-.03,z-.004),(r0,z),(r0+.006,z+.006),(r0+.006,z+.05),(r0,z+.056),(r0-.02,z+.056),(r0-.024,z+.05),(r0-.024,z+.02),(0,z+.02)] if sg>0 else [(0,z-.05),(r0-.03,z-.05),(r0-.004,z-.05),(r0+.006,z-.044),(r0+.006,z-.004),(r0,z+.002),(r0-.03,z+.004),(0,z+.004)]
        mb.lathe(c,pr,'lacquer_black',48)
    if hang:
        z=hb/2+.05; mb.tube([c+Vector((-R*.7,0,z)),c+Vector((-R*.62,0,z+.10)),c+Vector((-R*.2,0,z+.17)),c+Vector((R*.2,0,z+.17)),c+Vector((R*.62,0,z+.10)),c+Vector((R*.7,0,z))],.007,'iron',8); mb.tube([c+Vector((0,0,z+.17)),(c.x,c.y,hang)],.008,'iron',8)
    if text:
        f=Vector(face).normalized(); rt=Z.cross(f).normalized(); size=hb*.80/len(text)
        def mp(x,z): a=x/R; tt=min(.999,max(.001,z/hb+.5)); d=f*math.cos(a)+rt*math.sin(a); return c+d*(rad(tt)+.003)+Vector((0,0,z)),d
        wrap_text(mb,text,size,mp,'sign_text',True)
def wrap_text(mb,txt,size,mp,m,vertical=False,maxe=.03):
    """把真字型文字細分後貼到曲面 mp(x,z)->(點,法線)。只留正面。"""
    t=MB(1); t.text(txt,(0,0,0),size,m,(0,-1,0),vertical=vertical,depth=.0004); b=t.d[m]; V=[];N=[];F=[]; st=[]
    for f in b['f']:
        if b['n'][f[0]][1]<-.5: st.append([(b['v'][i][0],b['v'][i][2]) for i in f])
    while st:
        q=st.pop(); L=[math.dist(q[i],q[(i+1)%3]) for i in range(3)]; k=max(range(3),key=lambda i:L[i])
        if L[k]>maxe: a,b_,c_=q[k],q[(k+1)%3],q[(k+2)%3]; h=((a[0]+b_[0])/2,(a[1]+b_[1])/2); st+=[[a,h,c_],[h,b_,c_]]; continue
        o=len(V)
        for x,z in q: P,n=mp(x,z); V.append(P); N.append(n)
        F.append((o,o+1,o+2) if (V[o+1]-V[o]).cross(V[o+2]-V[o]).dot(N[o])>0 else (o,o+2,o+1))
    mb.raw(m,V,N,[(0,0)]*len(V),F)

def smooth_prof(prof,step=12.,crisp=False):
    """旋轉體側影：平順段用曲線補點，折角 >50° 保留（crisp=重複該點，讓口緣法線分開）；依轉角決定補幾點"""
    P=[Vector((r,z)) for r,z in prof]; q=[P[0]]
    for a,b in zip(P,P[1:]):
        if (b-a).length>1e-7: q.append(b)
    P=q; n=len(P)
    if n<4: return prof
    D=[(P[i+1]-P[i]) for i in range(n-1)]; L=[d.length for d in D]; ang=lambda a,b: math.degrees(abs(math.atan2(a.x*b.y-a.y*b.x,a.dot(b)))); T0,T1=[],[]
    for i in range(n):
        if i in(0,n-1) or ang(D[i-1],D[i])>50: T1.append(D[min(i,n-2)].normalized()); T0.append(D[max(i-1,0)].normalized())
        else: w=(D[i-1]/L[i-1]*L[i]+D[i]/L[i]*L[i-1]).normalized(); T0.append(w); T1.append(w)
    out=[]
    for i in range(n-1):
        if crisp and i and ang(D[i-1],D[i])>50: out.append(tuple(P[i]))
        a,b,l=P[i],P[i+1],L[i]; m0,m1=T1[i]*l,T0[i+1]*l; k=max(1,min(6,math.ceil((ang(m0,D[i])+ang(D[i],m1))/step)))
        for j in range(k): t=j/k; v=a*(2*t**3-3*t*t+1)+m0*(t**3-2*t*t+t)+b*(3*t*t-2*t**3)+m1*(t**3-t*t); out.append((max(0.,v.x),v.y))
    out.append(tuple(P[-1])); return out
def rsweep(mb,pts,w,h,r,m,up=(0,0,1),uvk=(1.,1.)):
    """圓角方料（倒角 2 段、含兩端），沿 pts 掃掠。w=側向、h=up 向。給桌面、椅背這類近看的家具"""
    P=[Vector(p) for p in pts]; n=len(P); r=min(r,w*.42,h*.42); u0,v0=mb.r.random()*7,mb.r.random()*7; ring=[]
    for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for f in(0,45,90): a=math.radians(a0+f); ring.append((sx*(w/2-r),sy*(h/2-r),math.cos(a),math.sin(a)))
    ring.append(ring[0]); per=[0.]
    for a,b in zip(ring,ring[1:]): per.append(per[-1]+math.hypot(b[0]+r*b[2]-a[0]-r*a[2],b[1]+r*b[3]-a[1]-r*a[3]))
    S=[]; L=0.
    for i,p in enumerate(P):
        t=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized(); sd=t.cross(Vector(up)).normalized(); u=sd.cross(t); L+=(p-P[i-1]).length if i else 0
        if i==0: S+=[(p+t*(r-r*math.sin(q)),t,sd,u,math.cos(q),-math.sin(q),0.) for q in(math.pi/2,math.pi/4)]+[(p+t*r,t,sd,u,1.,0.,r)]
        elif i==n-1: S+=[(p-t*r,t,sd,u,1.,0.,L-r)]+[(p-t*(r-r*math.sin(q)),t,sd,u,math.cos(q),math.sin(q),L) for q in(math.pi/4,math.pi/2)]
        else: S.append((p,t,sd,u,1.,0.,L))
    V,N,U,F=[],[],[],[]
    for c,t,sd,u,k,ax,l in S:
        for (x,y,cx,cy),q in zip(ring,per): V.append(c+sd*(x+r*k*cx)+u*(y+r*k*cy)); N.append((sd*cx+u*cy)*k+t*ax); U.append(((u0+l)*uvk[0],(v0+q)*uvk[1]))
    for j in range(len(S)-1):
        for i in range(12): q=j*13+i; F.append((q,q+13,q+14,q+1))
    e=(len(S)-1)*13; F+=[(0,3,6,9),(e+9,e+6,e+3,e)]
    c,x=V[13],V[26]; f=F[12*2]; nn=(V[f[1]]-V[f[0]]).cross(V[f[2]]-V[f[0]])
    if nn.dot(N[f[0]])<0: F=[f[::-1] for f in F]
    # 端面 UV 用側向投影，避免整面同一點
    for g,st in((range(0,13),S[0]),(range(e,e+13),S[-1])):
        for i in g: d=V[i]-st[0]; U[i]=((u0+d.dot(st[2]))*uvk[0],(v0+d.dot(st[3]))*uvk[1])
    mb.raw(m,V,N,U,F)
def woodpile(b,wx0,wx1,yc,z0,z1,seed=5,rack=True,face=-1):
    """柴堆：粗細不一的圓木與劈柴，木口朝 face*Y。24 邊不規則輪廓、樹皮外緣、年輪面（木紋沿圓周）"""
    r_=random.Random(seed); Y=Vector((0,1,0)); NS=24
    if rack: b.box(((wx0+wx1)/2,yc,z0+.03),(wx1-wx0+.06,.46,.05),'wood_dark',.01); [b.beam((x,yc,z0+.03),(x,yc,z1+.11),.05,.05,'wood_dark',.008) for x in(wx0-.01,wx1+.01)]
    base=z0+.055; xa,xb=wx0+.018,wx1-.018; C=[]
    def drop(r):   # 最低可放的位置：貼地/貼牆/夾在兩根之間
        T=C[-46:]; cand=[(xa+r,base+r),(xb-r,base+r)]+[(x,base+r) for x in(c[0]+s*2*math.sqrt(r*c[2]) for c in T if c[1]<base+c[2]+.004 for s in(-1,1))]
        for i,(x,z,q) in enumerate(T):
            for wx in(xa+r,xb-r):
                d=(q+r)**2-(wx-x)**2
                if d>0: cand.append((wx,z+math.sqrt(d)))
            for X_,Z_,Q in T[:i]:
                dx,dz=X_-x,Z_-z; D=math.hypot(dx,dz); a_,b_=q+r,Q+r
                if D>=a_+b_ or D<1e-6: continue
                t=(a_*a_-b_*b_+D*D)/(2*D); h2=a_*a_-t*t
                if h2>0: h=math.sqrt(h2); cand+=[(x+dx*t/D-s*dz*h/D,z+dz*t/D+s*dx*h/D) for s in(-1,1)]
        for x,z in sorted(cand,key=lambda c:c[1]):
            if x>=xa+r-1e-4 and x<=xb-r+1e-4 and z>=base+r-1e-4 and all((x-c[0])**2+(z-c[1])**2>(r+c[2])**2*.985 for c in C): return x,z
    miss=0
    while miss<5 and len(C)<170:
        r=r_.choice((r_.uniform(.024,.034),r_.uniform(.034,.050),r_.uniform(.034,.050),r_.uniform(.050,.066))); p=drop(r)
        if not p or p[1]+r>z1+.03: miss+=1; continue
        C.append((*p,r))
    for x,z,R0 in C:
        L=r_.uniform(.36,.44); y=yc+r_.uniform(-.022,.022); kind=r_.random(); flats=[] if kind<.45 else [(r_.random()*6.283,r_.uniform(.30,.58))]
        if kind>.75: flats.append((flats[0][0]+r_.uniform(1.4,1.9),r_.uniform(.18,.45))); R0*=1.06
        if flats: R0*=1.05
        ph=[r_.random()*6.283 for _ in range(3)]; tl=r_.uniform(-.015,.015); tw=r_.uniform(-.05,.05); prof=[]
        for i in range(NS):
            t=6.283185*i/NS; q=R0*1.03*(1+.035*math.sin(2*t+ph[0])+.025*math.sin(3*t+ph[1])+.018*math.sin(7*t+ph[2])); fl=False
            for a,d in flats:
                c=math.cos(t-a)
                if c>.02 and R0*d/c<q: q=R0*d/c*(1+.012*math.sin(9*t+ph[1])); fl=True
            prof.append((t,q,fl))
        y0_,y1_=(y-L/2,y+L/2) if face<0 else (y+L/2,y-L/2); lean=Vector((r_.uniform(-.10,.10),0,r_.uniform(-.10,.10)))
        cx=sum(math.cos(t)*q for t,q,_ in prof)/NS*.6; cz=sum(math.sin(t)*q for t,q,_ in prof)/NS*.6      # 髓心
        pt=lambda i,k,yy,tt=0.: Vector((x+cx*(1-k)+math.cos(prof[i%NS][0]+tt)*prof[i%NS][1]*k+tl*(yy-y),yy,z+cz*(1-k)+math.sin(prof[i%NS][0]+tt)*prof[i%NS][1]*k))
        ys=[y0_,y1_]; rows=[[pt(i,1,yy,tw*j) for i in range(NS+1)] for j,yy in enumerate(ys)]; o=Y*face*.0
        for i in range(NS+1): rows[0][i].y+=(lean.x*(rows[0][i].x-x)+lean.z*(rows[0][i].z-z))
        per=0.
        for i in range(NS):
            A,B_=rows[0][i],rows[0][i+1]; fl=prof[i][2] and prof[(i+1)%NS][2]; mm='wood_light' if fl else 'bark'; w_=(B_-A).length; no=Vector((B_.z-A.z,0,A.x-B_.x)); mid=(A+B_)/2; no=no.normalized() if no.length>1e-9 else Vector((0,0,1))
            if no.dot(Vector((mid.x-x-cx,0,mid.z-z-cz)))<0: no=-no
            ni=(A-Vector((x,A.y,z))).normalized() if not fl else no; nj=(B_-Vector((x,B_.y,z))).normalized() if not fl else no
            for j in range(1):
                q=[rows[j][i],rows[j][i+1],rows[j+1][i+1],rows[j+1][i]]; f=(0,1,2,3) if (q[1]-q[0]).cross(q[2]-q[0]).dot(no)>0 else (3,2,1,0); l0,l1=0,L; b.raw(mm,q,[ni,nj,nj,ni],[(l0+R0*9,per),(l0+R0*9,per+w_),(l1+R0*9,per+w_),(l1+R0*9,per)],[f])
            per+=w_
        rim=max(.80,1-.0055/R0); ks=[1.,rim,rim-.02,.66,.44,.22,0.]; dep=[.0,.0,-.0012,.0,-.0008,.0,.0]; fn=(Y*face-Vector((lean.x,0,lean.z))*face*face).normalized() if face<0 else Y; fn=Vector((lean.x,-1,lean.z)).normalized() if face<0 else Vector((-lean.x,1,-lean.z)).normalized()
        E=[]
        for k,d in zip(ks,dep):
            row=[pt(i,k,y0_) for i in range(NS+1)]
            for v in row: v.y+=lean.x*(v.x-x)+lean.z*(v.z-z)-d*(-1 if face<0 else 1)*-1
            E.append(row)
        for j in range(len(ks)-1):
            for i in range(NS):
                fl=prof[i][2] and prof[(i+1)%NS][2]; mm='bark' if j==0 and not fl else 'wood_light'; q=[E[j][i],E[j][i+1],E[j+1][i+1],E[j+1][i]]; tilt=.16*(1 if j%2 else -1); ns_=[(fn+Vector((math.cos(prof[a%NS][0]),0,math.sin(prof[a%NS][0])))*tilt).normalized() for a in(i,i+1,i+1,i)]; f=(0,1,2,3) if (q[1]-q[0]).cross(q[2]-q[0]).dot(fn)>0 else (3,2,1,0)
                if ks[j+1]==0: q,ns_,f=q[:3],ns_[:3],((0,1,2) if (q[1]-q[0]).cross(q[2]-q[0]).dot(fn)>0 else (2,1,0))
                uv=lambda a,k: ((prof[a%NS][0]+(6.283185 if a==NS else 0))*R0*.55+R0*31,k*R0*3.2+R0*47); b.raw(mm,q,ns_,[uv(i,ks[j]),uv(i+1,ks[j]),uv(i+1,ks[j+1]),uv(i,ks[j+1])][:len(q)],[f])
def footing(b,x,y,r=.17,z0=-.6,z1=.0): b.lathe((x,y,0),[(r*1.12,z0),(r*1.1,(z0+z1)/2),(r*1.02,z1-.03),(r*.98,z1),(0,z1)],'stone_cut',18,wob=.07)
