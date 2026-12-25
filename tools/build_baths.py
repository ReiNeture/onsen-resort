"""拱橋、檜風呂、高台（壺湯・赤湯・源泉櫓）、足湯。各自本地座標（X 沿正面、-Y 朝外、Z 上）。
python tools/build_baths.py bridge hinoki terrace ashiyu [--shot]"""
import sys,os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib'))
from onsen import *
R=random.Random(7); BATHS={};SPOUTS=[];LIGHTS=[]
def V3(*a): return Vector(a)
def check(V,N,F,tag='sweep'):
    bad=0
    for f in F:
        a,b,c=(Vector(V[i]) for i in f[:3]); n=(b-a).cross(c-a); bad+=n.length>1e-9 and n.dot(sum((Vector(N[i]) for i in f),Vector()))<0
    if bad: print('!! 反向面',tag,bad,'/',len(F))
def checkmb(mb,tag):
    for m,b in mb.d.items(): check(b['v'],b['n'],b['f'],f'{tag}:{m}')
def polyline_beam(mb,pts,w,h,m,**k):
    for a,b in zip(pts,pts[1:]): mb.beam(a,b,w,h,m,**k)
def sweep(mb,pts,w,h,m,bv=.012,sag=0):
    """沿曲線的整根方料（無接縫，倒角連續）。pts 需夠密。"""
    a,b=w/2,h/2; ring=[(a,-b+bv,1,0),(a,b-bv,1,0),(a-bv,b,0,1),(-a+bv,b,0,1),(-a,b-bv,-1,0),(-a,-b+bv,-1,0),(-a+bv,-b,0,-1),(a-bv,-b,0,-1),(a,-b+bv,1,0)]
    P=[Vector(p) for p in pts]; n=len(P); V,N,U,F=[],[],[],[]; L=0; u0=mb.r.random()*5; per=[0]
    for i in range(8): per.append(per[-1]+math.hypot(ring[i+1][0]-ring[i][0],ring[i+1][1]-ring[i][1]))
    for j,p in enumerate(P):
        t=(P[min(j+1,n-1)]-P[max(j-1,0)]).normalized(); sd=t.cross(Vector((0,0,1))).normalized(); up=sd.cross(t)
        if j: L+=(p-P[j-1]).length
        for i,(x,y,nx,ny) in enumerate(ring): V.append(p+sd*x+up*y); N.append(sd*nx+up*ny); U.append((u0+L,per[i]))
    for j in range(n-1):
        for i in range(8): q=j*9+i; F.append((q,q+9,q+10,q+1))
    for e,j in((0,0),(1,n-1)):
        t=((P[1]-P[0]) if e==0 else (P[-1]-P[-2])).normalized()*(1 if e else -1); o=len(V)
        for i in range(8): V.append(V[j*9+i]); N.append(t); U.append((u0+ring[i][0],ring[i][1]))
        f=tuple(range(o,o+8)); F.append(f[::-1] if e else f)
    mb.raw(m,V,N,U,F); check(V,N,F)
def snowstrip(objs,**k):
    o=snow_on(objs,**k)
    if o: o.name='snow'
    return o
def melt(o,fn):
    """刪掉 fn(x,y,z)=True 的雪面，再把新邊往下壓成圓邊。"""
    if not o: return
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if fn(*f.calc_center_median())],context='FACES'); bm.to_mesh(o.data); bm.free()
_lib=None; RC=random.Random(3)
def scan(i,size,loc,yaw=0.,m='stone_dark',lod=1,tilt=0.,flip=False,seed=0,cull=None):
    """掃描石（build_onsen 產生的快取庫）擺一顆，中心底部在 loc。材質與 UV 用該顆石頭自己的；m 只決定頂點色：stone_wet=濕、stone_rust=鐵鏽水染色。"""
    global _lib
    if _lib is None: _lib=rocklib()
    v,f,uv,mt=_lib(i,lod); a=np.ptp(v,0)
    if a[1]>a[0]: v=v[:,[1,0,2]]; f=f[:,::-1]; uv=uv[:,::-1]; a=a[[1,0,2]]
    if flip: v[:,0]*=-1; f=f[:,::-1]; uv=uv[:,::-1]
    v=v*np.array(size)/a; v[:,2]-=v[:,2].min(); E=Matrix.Rotation(yaw,3,'Z')@Matrix.Rotation(tilt,3,'X'); v=v@np.array(E).T+np.array(loc)
    if cull is not None:      # 剔除埋在牆裡、永遠看不到的面
        n,d=np.array(cull[0]),cull[1]; k=(v[f].mean(1)@n)>d; f=f[k]; uv=uv[k]; u,inv=np.unique(f,return_inverse=True); v=v[u]; f=inv.reshape(f.shape)
    me=bpy.data.meshes.new('scan'); me.from_pydata(v.tolist(),[],f.tolist()); me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(mat(mt)); o=bpy.data.objects.new('scan',me); bpy.context.scene.collection.objects.link(o)
    mul=np.full((len(v),3),RC.uniform(.76,1.),np.float32); wet=None
    if m=='stone_rust':       # 鐵鏽水：由上往下的流痕，凹處較深
        st=vnoise(v*np.array([9,9,1.4]),1.,2)*.6+vnoise(v,3.4,3)*.6; k=(.30+.70*sstep(-.35,.45,st))[:,None]; mul=mul*(1-k*np.array([.02,.44,.68]))
    if m=='stone_wet': wet=.55+.45*sstep(-.3,.3,vnoise(v,6.,5))
    paint(o,mul,wet); detail_uv(o); return o
def icicle(mb,p,L,r=.012):
    n=8; mb.tube([(p[0]+mb.r.uniform(-.002,.002),p[1]+mb.r.uniform(-.002,.002),p[2]-L*i/n) for i in range(n+1)],[max(.0006,r*(1-(i/n)**.8)*(1+.18*math.sin(i*2.6+p[0]*9))) for i in range(n+1)],'ice',seg=8)
def join_all(name):
    """同材質合併，減少 draw call。"""
    D={}
    for o in [o for o in bpy.context.scene.objects if o.type=='MESH']: D.setdefault(o.data.materials[0].name,[]).append(o)
    for m,L in D.items():
        level_col(L); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active=L[0]
        if len(L)>1: bpy.ops.object.join()
        L[0].name=f'{name}__{m}'
def finish(name,wet=None):
    """wet(材質名, 座標(n,3)) → 濕度(n,) 或 None，寫進頂點色。"""
    join_all(name); t=0
    for o in bpy.context.scene.objects:
        if wet and o.type=='MESH': w=wet(o.data.materials[0].name,coords(o)); w is not None and paint(o,None,w)
    for o in bpy.context.scene.objects:
        if o.type=='MESH': o.data.calc_loop_triangles(); t+=len(o.data.loop_triangles)
    export(name); print('TRIS',name,t,{o.name.split('__')[1]:len(o.data.loop_triangles) for o in bpy.context.scene.objects if o.type=='MESH'})
# ================================================================ 拱橋
def bridge():
    reset(); mb=MB(11); r=mb.r; HL=3.3; HW=.95; arch=lambda x:.38*(1-(x/HL)**2); slope=lambda x:math.atan(-2*.38*x/HL**2)
    # 主樑 3 根（弧形整料）＋樑端
    for y in(-.78,0,.78): sweep(mb,[(x,y,arch(x)-.075-.15) for x in np.linspace(-HL-.12,HL+.12,49)],.17,.27,'wood_black',.014)
    for y in(-.895,.895): sweep(mb,[(x,y,arch(x)-.085) for x in np.linspace(-HL-.05,HL+.05,49)],.045,.17,'wood_grey',.008)   # 側面封板
    for x in np.linspace(-2.9,2.9,8): mb.beam((x,-1.0,arch(x)-.145),(x,1.0,arch(x)-.145),.1,.1,'wood_black',.01)               # 橫托木，出頭
    # 橋面板
    x=-HL; k=0
    while x<HL-.05:
        w=r.uniform(.135,.185); c=x+w/2; e=r.uniform(-.018,.018); dz=r.uniform(-.004,.004); a=slope(c); up=(-math.sin(a),0,math.cos(a)); sk=r.uniform(-.006,.006)
        mb.beam((c-sk,-HW+e,arch(c)-.028+dz),(c+sk,HW+e+r.uniform(-.01,.01),arch(c)-.028+dz+r.uniform(-.004,.004)),w-r.uniform(.006,.013),.052,'wood_grey',.007,up=up,seg=.32,warp=.004)
        for y in(-.78,.78):
            for s in(-.035,.035): mb.lathe((c+s,y+r.uniform(-.008,.008),arch(c)-.004+dz),[(.0065,0),(.006,.003),(0,.0042)],'iron',seg=10)
        x+=w; k+=1
    # 地覆（欄杆底木）、欄杆
    deck=mb; mb=MB(12); r=mb.r; ry=.86; newel=[-3.16,-1.6,0,1.6,3.16]
    for sg in(-1,1):
        y=sg*ry; sweep(mb,[(x,y,arch(x)+.055) for x in np.linspace(-HL+.02,HL-.02,49)],.105,.1,'wood_black',.012)
        for x in newel:
            z=arch(x); end=abs(x)>3; w=.135 if end else .115; H=.93 if end else .86; lx=r.uniform(-.006,.006); mb.beam((x,y,z-.22),(x+lx,y+r.uniform(-.005,.005),z+H),w,w,'wood_black',.012,up=(0,1,0),seg=.3,warp=.003)
            mb.box((x+lx,y,z+H+.012),(w+.05,w+.05,.026),'wood_black',.006)       # 柱頭：座板＋四坡小蓋
            q=w/2+.034; h0=z+H+.025; B=[(-q,-q),(q,-q),(q,q),(-q,q)]; ap=.045
            lay=[(1.,0),(1.,.022),(.93,.032),(.45,ap+.014),(.2,ap+.022)]
            for (s0,z0),(s1,z1) in zip(lay,lay[1:]):
                for i in range(4):
                    a,b=B[i],B[(i+1)%4]; p=[V3(x+lx+a[0]*s0,y+a[1]*s0,h0+z0),V3(x+lx+b[0]*s0,y+b[1]*s0,h0+z0),V3(x+lx+b[0]*s1,y+b[1]*s1,h0+z1),V3(x+lx+a[0]*s1,y+a[1]*s1,h0+z1)]; n=(p[1]-p[0]).cross(p[3]-p[0]).normalized(); mb.raw('wood_black',p,[n]*4,[(0,0),(.2,0),(.2,.05),(0,.05)],[(0,1,2,3)])
            p=[V3(x+lx+a[0]*.2,y+a[1]*.2,h0+ap+.022) for a in B]; mb.raw('wood_black',p,[(0,0,1)]*4,[(0,0),(.05,0),(.05,.05),(0,.05)],[(0,1,2,3)])
            for s in(-1,1): mb.lathe((x+lx+0,y+s*w*.5,z+.3),[(.013,0),(.012,.005),(0,.008)],'iron',seg=14,axis=(0,s,0))
        for a,b in zip(newel,newel[1:]):
            for i in(1,2): 
                x=a+(b-a)*i/3+r.uniform(-.012,.012); z=arch(x); mb.beam((x,y,z+.09),(x+r.uniform(-.008,.008),y,z+.70),.062,.062,'wood_black',.007,up=(0,1,0),seg=.3)
        sweep(mb,[(x,y,arch(x)+.74) for x in np.linspace(-HL-.13,HL+.13,57)],.092,.075,'wood_grey',.014)      # 扶手，兩端出頭
        sweep(mb,[(x,y,arch(x)+.43) for x in np.linspace(-HL-.07,HL+.07,57)],.045,.075,'wood_grey',.008)
    rail=mb; mb=deck; r=mb.r
    # 橋下：兩座排架（柱＋貫＋斜撐）
    for x in(-1.95,1.95):
        zt=arch(x)-.36; mb.beam((x,-1.08,zt-.1),(x,1.08,zt-.1),.19,.2,'wood_black',.016)
        for y in(-.72,.72): mb.tube([(x+r.uniform(-.01,.01),y*(1+.16*k),zt-.2-1.55*k) for k in np.linspace(0,1,10)],[.095+.012*k for k in np.linspace(0,1,10)],'wood_black',seg=48,noise_amp=.05)
        mb.beam((x,-1.0,zt-.62),(x,1.0,zt-.62),.07,.14,'wood_black',.01); mb.beam((x+.05,-.74,zt-.3),(x+.05,.8,zt-1.2),.05,.1,'wood_black',.008); mb.beam((x-.05,.74,zt-.3),(x-.05,-.8,zt-1.2),.05,.1,'wood_black',.008)
        for y in(-.78,0,.78): 
            for s in(-1,1): mb.beam((x+s*.05,y,zt-.18),(x+s*.62,y,arch(x+s*.62)-.35),.09,.09,'wood_black',.01)       # 方杖
    checkmb(mb,'deck'); checkmb(rail,'rail'); mb.build('deck'); snow_on(rail.build('rail'),T=.06,R=.05,res=.014,seed=3)
    # 橋面積雪：兩側靠欄杆堆高、中間踩實（兩行腳印，局部露出木板），一整片連續
    def deck_snow(u,v):
        x=(u-.5)*6.62; y=(v-.5)*1.62; p=Vector((x*1.6,y*2.4,3)); c=.05*math.sin(x*1.9); e=max(0,min(1,(abs(y-c)-.26)/.36)); e=e*e*(3-2*e)
        h=.085*e*(1+.35*noise.noise(p*1.3))+.012+.012*noise.fractal(p*3.2,1.,2.,3)*(1-e*.6)
        for sg in(-1,1):      # 腳印：左右交錯
            q=(x+sg*.17)/.62; k=(q-round(q))*.62; h-=.034*math.exp(-((k/.115)**4))*math.exp(-(((y-c-sg*.105)/.05)**4))
        k=min(1,(3.31-abs(x))/.10); w=min(1,(.81-abs(y))/.03); h=h*math.sqrt(max(0,k))*(.35+.65*math.sqrt(max(0,w)))-(1-max(0,k))*.02
        return (x,y,arch(x)-.002+h)
    tr=MB(2); tr.grid(deck_snow,420,110,'snow',uvs=(6.6,1.62)); tr.build('tr')
    # 橋墩石：兩岸石砌橋台＋排架腳下石
    rr=random.Random(5)
    for sg in(-1,1):
        for lvl,(n,z) in enumerate(((5,-1.55),(4,-1.12),(4,-.72))):
            for i in range(n): scan(rr.choice([1,2,8,9,12,14,16]),(rr.uniform(.5,.72),rr.uniform(.45,.6),.5),(sg*(3.36+.05*lvl+rr.uniform(-.05,.05)),(i-(n-1)/2)*2.25/n+rr.uniform(-.05,.05),z),yaw=math.pi/2+rr.uniform(-.25,.25),m='stone_dark',lod=1,flip=rr.random()<.5)
        for y in(-1.3,1.3): scan(rr.choice([1,2,8]),(.8,.6,.75),(sg*3.55,y,-.62),yaw=rr.uniform(0,3),m='stone_dark',lod=0)
        for y in(-.85,.85): scan(rr.choice([13,14,16]),(.62,.55,.5),(sg*1.95,y,-1.85),yaw=rr.uniform(0,3),m='stone_dark',lod=1)
    st=[o for o in bpy.context.scene.objects if o.name.startswith('scan')]; snow_on([o for o in st if abs(o.data.vertices[0].co.y)>1.0 and o.data.vertices[0].co.z>-.7],T=.11,R=.11,res=.03,seed=2)
    ic=MB(4)
    for sg in(-1,1):
        x=-3.
        while x<3.: x+=ic.r.uniform(.08,.5); icicle(ic,(x,sg*(.9),arch(x)-.165),ic.r.uniform(.04,.17),ic.r.uniform(.006,.011))
    ic.build('ic'); wl=-.6-LAYOUT['frames']['bridge']['pos'][1]; finish('bridge',lambda m,P:sstep(.11,.04,P[:,2]-wl-.05*vnoise(P,5.,1)) if m.startswith('scan_') else None)
# ================================================================ 共用零件
def rev(mb,c,prof,m,seg=96,rad=None,sx=1.,sy=1.,uvr=None,stave=0):
    """旋轉體，rad(th,z)→半徑倍率；法線由幾何求得。prof 由下外側往上，可折回內壁。"""
    c=Vector(c); n=len(prof); P=[]
    for r,z in prof: P.append([Vector((r*(rad(2*math.pi*i/seg,z) if rad else 1)*math.cos(2*math.pi*i/seg)*sx,r*(rad(2*math.pi*i/seg,z) if rad else 1)*math.sin(2*math.pi*i/seg)*sy,z)) for i in range(seg)])
    V,N,U=[],[],[]; L=0; w=seg+1; ur=uvr or max(p[0] for p in prof)
    for j in range(n):
        if j: L+=math.hypot(prof[j][0]-prof[j-1][0],prof[j][1]-prof[j-1][1])
        for i in range(w):
            a=P[j][(i+1)%seg]-P[j][(i-1)%seg]; b=P[min(j+1,n-1)][i%seg]-P[max(j-1,0)][i%seg]; q=a.cross(b); q=q.normalized() if q.length>1e-12 else Vector((0,0,1 if prof[j][1]>prof[0][1] else -1)); V.append(c+P[j][i%seg]); N.append(q); U.append((2*math.pi*ur*i/seg,L))
    if stave:       # 一片片側板各自取樣：U 沿側板高度、V 在貼圖的單一片木板內
        for k0 in range(0,seg,stave):
            v0=hboard(mb.rc,2*math.pi*ur*stave/seg); u0=mb.rc.random()*1.8; I=[j*w+i for j in range(n) for i in range(k0,k0+stave+1)]; q=stave+1
            mb.raw(m,[V[i] for i in I],[N[i] for i in I],[(u0+U[i][1],v0+U[i][0]-2*math.pi*ur*k0/seg) for i in I],[(j*q+i,j*q+i+1,(j+1)*q+i+1,(j+1)*q+i) for j in range(n-1) for i in range(stave)],None,True)
        return
    mb.raw(m,V,N,U,[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i) for j in range(n-1) for i in range(seg)])
def soft(mb,c,size,m,rotz=0.,p=(5,3),n=12,amp=.0,rx=0.,seed=0):
    """超橢球方塊：毛巾、座墊、木屐底等圓角軟物。p=(平面指數,側面指數)。"""
    c=Vector(c); R_=Matrix.Rotation(rotz,3,'Z')@Matrix.Rotation(rx,3,'X'); a,b,h=(s/2 for s in size)
    for ax in range(3):
        for sg in(-1,1):
            V,N,U=[],[],[]
            for j in range(n+1):
                for i in range(n+1):
                    s=math.tan((i/n*2-1)*.7854); t=math.tan((j/n*2-1)*.7854); q=[0,0,0]; q[ax]=sg; q[(ax+1)%3]=s; q[(ax+2)%3]=t; x,y,z=q
                    rxy=(abs(x)**p[0]+abs(y)**p[0])**(1/p[0]); r=(rxy**p[1]+abs(z)**p[1])**(1/p[1]); x,y,z=x/r,y/r,z/r
                    g=max(1e-9,(abs(x)**p[0]+abs(y)**p[0]))**(p[1]/p[0]-1); nn=Vector((g*abs(x)**(p[0]-1)*(1 if x>0 else -1)/a,g*abs(y)**(p[0]-1)*(1 if y>0 else -1)/b,abs(z)**(p[1]-1)*(1 if z>0 else -1)/h)); nn=nn.normalized() if nn.length else Vector((0,0,1)); P=Vector((x*a,y*b,z*h))
                    if amp: P+=nn*amp*noise.noise(P*9+Vector((seed*3.3,1,2)))
                    V.append(c+R_@P); N.append(R_@nn); U.append((P.x,P.y) if ax==2 else ((P.x,P.z) if ax==1 else (P.y,P.z)))
            F=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]; mb.raw(m,V,N,U,F if sg>0 else [f[::-1] for f in F])
def staved(k,depth=.02): return lambda th,z:1-depth*math.exp(-(((th*k/6.28318+.5)%1-.5)/.035)**2)
def bucket(mb,c,r=.125,h=.19,m='hinoki',handle=None,rot=0.,hoop='copper'):
    x,y,z=c; k=17; t=.013; f=staved(k,.018); rev(mb,c,[(0,.022),(r*.86-t,.022)][::-1] if False else [(r*.86,0),(r*.87,.003),(r*.94,h*.5),(r-.003,h-.006),(r-.006,h),(r-t,h),(r-t-.002,h-.004),(r*.94-t,h*.5),(r*.87-t,.024),(0,.024)],m,seg=k*8,rad=f,stave=8)
    for q in(.2,.72): rr=r*(.86+.14*q); rev(mb,(x,y,z+h*q),[(rr-.001,-.008),(rr+.0035,-.007),(rr+.004,0),(rr+.0035,.007),(rr-.001,.008)],hoop,seg=96)
    if handle:
        d=Vector((math.cos(rot),math.sin(rot),0))
        for s in(-1,1): p=Vector(c)+d*s*(r-.004); mb.beam(p+Vector((0,0,h*.6)),p+Vector((0,0,h+.13)),.034,.014,m,.004,up=d,seg=0)
        mb.tube([Vector(c)+d*s*(r+.022)+Vector((0,0,h+.108)) for s in np.linspace(-1,1,5)],.0105,m,seg=24)
def stool(mb,c,rot=0.,m='hinoki',s=1.):
    M=Matrix.Translation(c)@Matrix.Rotation(rot,4,'Z'); t=MB(mb.r.randrange(999)); t.box((0,0,.235*s),(.34*s,.2*s,.028),m,.008,seg=.1)
    for q in(-1,1): t.box((q*.115*s,0,.112*s),(.026,.175*s,.222*s),m,.006,seg=.1)
    t.box((0,0,.09*s),(.215*s,.03,.045),m,.005,seg=.1); mb.merge(t,M)
def towels(mb,c,rot=0.,n=3,cols=('fabric_white','fabric_white','fabric_beige','fabric_navy')):
    x,y,z=c
    for i in range(n):
        w,d,h=.31+mb.r.uniform(-.012,.012),.21+mb.r.uniform(-.01,.01),.036; a=rot+mb.r.uniform(-.06,.06); m=cols[(i*2+int(x*7))%len(cols)]
        for q in(0,1): soft(mb,(x+mb.r.uniform(-.004,.004),y+mb.r.uniform(-.004,.004),z+h*(i+.25+.5*q)),(w-.004*q,d,h*.54),m,a,(9,3.2),7,.0035,seed=i*3+q)
        soft(mb,(x-math.sin(a)*-d*.46,y+math.cos(a)*-d*.46,z+h*(i+.5)),(w,.026,h*.98),m,a,(9,2.4),6,.002,seed=i)      # 摺邊
def sake(mb,c,rot=0.):
    M=Matrix.Translation(c)@Matrix.Rotation(rot,4,'Z'); t=MB(3); t.box((0,0,.007),(.36,.24,.012),'lacquer_black',.004,seg=.1)
    for s in(-1,1): t.box((0,s*.117,.016),(.36,.012,.03),'lacquer_red',.004,seg=.1); t.box((s*.177,0,.016),(.012,.222,.03),'lacquer_red',.004,seg=.1)
    w=lambda th,z:1+.012*math.sin(th*2+z*30); rev(t,(-.07,.03,.013),[(.0,.0),(.032,0),(.036,.004),(.046,.035),(.047,.06),(.036,.095),(.017,.125),(.0145,.14),(.019,.158),(.021,.163),(.018,.164),(.012,.15),(0,.14)],'ceramic_blue',seg=64,rad=w)
    for x,y,m in((.05,-.04,'ceramic_white'),(.11,.05,'ceramic_ash')): rev(t,(x,y,.013),[(0,0),(.013,0),(.014,.006),(.022,.018),(.027,.036),(.0265,.038),(.0245,.037),(.019,.018),(0,.01)],m,seg=56,rad=w)
    mb.merge(t,M)
def geta(mb,c,rot=0.,m='wood_mid',strap='fabric_red'):
    for s in(-1,1):
        t=MB(mb.r.randrange(999)); soft(t,(0,0,.05),(.098,.235,.02),m,0,(3.2,8),11)
        for y in(-.045,.06): t.box((0,y,.021),(.09,.02,.042),m,.003,seg=.05)
        for q in(-1,1): t.tube([(0,.07,.058),(q*.006,.062,.074),(q*.022,.03,.083),(q*.036,-.012,.079),(q*.041,-.045,.06)],[.0045,.0055,.0062,.006,.005],strap,seg=14)
        mb.merge(t,Matrix.Translation(c)@Matrix.Rotation(rot,4,'Z')@Matrix.Translation((s*.062,s*mb.r.uniform(-.012,.012),0))@Matrix.Rotation(mb.r.uniform(-.1,.1),4,'Z'))
def lantern_box(mb,c,w=.24,h=.36,hang=None,legs=0.,m='wood_dark'):
    """木框紙燈：c=燈身底部中心。四面紙＋細格，hang=吊點高。"""
    x,y,z=c; a=w/2; p=.02
    for sx in(-1,1):
        for sy in(-1,1): mb.box((x+sx*(a-p/2),y+sy*(a-p/2),z+h/2-legs/2),(p,p,h+legs),m,.003,seg=0)
    for zz in(z+.012,z+h-.012):
        for s in(-1,1): mb.box((x,y+s*(a-p/2),zz),(w-2*p,.017,.024),m,.003,seg=0); mb.box((x+s*(a-p/2),y,zz),(.017,w-2*p,.024),m,.003,seg=0)
    for s in(-1,1):
        for k in(1,2): 
            zz=z+h*k/3; mb.box((x,y+s*(a-.007),zz),(w-2*p,.007,.008),m,.0015,seg=0); mb.box((x+s*(a-.007),y,zz),(.007,w-2*p,.008),m,.0015,seg=0)
        mb.box((x,y+s*(a-.007),z+h/2),(.008,.007,h-.04),m,.0015,seg=0); mb.box((x+s*(a-.007),y,z+h/2),(.007,.008,h-.04),m,.0015,seg=0)
        mb.box((x,y+s*(a-.014),z+h/2),(w-2*p+.004,.002,h-.03),'washi',.0005,seg=0); mb.box((x+s*(a-.014),y,z+h/2),(.002,w-2*p+.004,h-.03),'washi',.0005,seg=0)
    mb.lathe((x,y,z+.02),[(0,0),(.028,0),(.03,.006),(.026,.05),(.022,.056),(0,.055)],'fabric_white',seg=32); mb.lathe((x,y,z+.078),[(0,0),(.006,.006),(.0075,.014),(.004,.028),(0,.04)],'flame',seg=16)
    mb.box((x,y,z+.012),(w-.03,w-.03,.01),m,.002,seg=0)
    if hang:
        mb.box((x,y,z+h+.012),(w+.07,w+.07,.02),m,.005,seg=0); mb.box((x,y,z+h+.032),(w-.02,w-.02,.022),m,.006,seg=0); mb.tube([(x,y,z+h+.04),(x+.001,y,(z+h+hang)/2),(x,y,hang)],.0045,'iron',seg=16)
        mb.tube([(x+.016*math.cos(t),y,z+h+.062+.016*math.sin(t)) for t in np.linspace(0,6.283,25)],.0032,'iron',seg=10,caps=False)
def bamboo(mb,pts,r=.032,m='bamboo_green',node=.27,open_end=True,ph=.1):
    """竹管：竹節、微收，端口看得到管壁厚度。"""
    P=[Vector(p) for p in pts]; D=[0]
    for a,b in zip(P,P[1:]): D.append(D[-1]+(b-a).length)
    L=D[-1]; ds=sorted(set(list(np.linspace(0,L,max(3,int(L/.06))))+[ph+node*k+e for k in range(int(L/node)+1) for e in(-.02,-.006,0,.006,.02) if 0<ph+node*k+e<L])); Q=[];rr=[]
    for d in ds:
        k=min(range(len(D)-1),key=lambda i:0 if D[i]<=d<=D[i+1] else 1+abs(D[i]-d)); Q.append(P[k].lerp(P[k+1],(d-D[k])/max(1e-9,D[k+1]-D[k]))); e=min(abs((d-ph)%node),node-abs((d-ph)%node)); rr.append(r*(1+.13*math.exp(-(e/.007)**2)-.03*math.exp(-((e-.018)/.006)**2)))
    mb.tube(Q,rr,m,seg=48,caps=False)
    for e,q in((Q[-1],Q[-2]),(Q[0],Q[1])):
        t=(e-q).normalized(); up=t.orthogonal().normalized(); sd=t.cross(up); ri=r*.78; V=[];N=[];U=[];F=[]
        for i in range(49):
            th=2*math.pi*i/48; d=up*math.cos(th)+sd*math.sin(th)
            for rad,off,nn in((r,0,t),(ri,0,t),(ri,0,-d),(ri*.98,-min(.12,L*.4),-d)): V.append(e+d*rad+t*off); N.append(nn); U.append((rad*math.cos(th),off+rad*math.sin(th)))
        for i in range(48): a=i*4; b=a+4; F+=[(a,b,b+1,a+1),(a+2,b+2,b+3,a+3)]
        mb.raw('bamboo_dry',V,N,U,F); o=len(V)
        d0=e-t*min(.11,L*.4); mb.raw('charcoal',[d0]+[d0+(up*math.cos(2*math.pi*i/48)+sd*math.sin(2*math.pi*i/48))*ri for i in range(49)],[t]*50,[(0,0)]*50,[(0,i+1,i+2) for i in range(48)])
def lash(mb,c,ax,r=.04,n=5,m='straw'):
    c=Vector(c); ax=Vector(ax).normalized(); u=ax.orthogonal().normalized(); v=ax.cross(u)
    for k in range(n): mb.tube([c+ax*(k-(n-1)/2)*.0085+(u*math.cos(t)+v*math.sin(t))*r for t in np.linspace(0,6.283,25)],.0043,m,seg=8,caps=False)
def fence(mb,x0,x1,y,z0,h,sd=1):
    """竹籬（建仁寺垣風）：直立半竹＋橫押縁＋麻繩。"""
    x=x0
    while x<x1: r=mb.r.uniform(.017,.024); bow=mb.r.uniform(-.004,.004); H=h+mb.r.uniform(-.015,.015); mb.tube([(x+r,y,z0),(x+r+bow,y+mb.r.uniform(-.003,.003),z0+H*.5),(x+r,y,z0+H)],[r,r*1.0,r*.96],mb.r.choice(['bamboo_dry','bamboo_dry','bamboo_green']),seg=16); x+=2*r+mb.r.uniform(0,.003)
    for k in(.12,.5,.9):
        for s in(-1,1): bamboo(mb,[(x0-.03,y+s*.032,z0+h*k),(x1+.03,y+s*.032,z0+h*k+mb.r.uniform(-.006,.006))],.017,'bamboo_dry',.3)
        xx=x0+.2
        while xx<x1: lash(mb,(xx,y,z0+h*k),(1,0,0),.055,4); xx+=.42
    bamboo(mb,[(x0-.05,y,z0+h+.02),(x1+.05,y,z0+h+.02)],.036,'bamboo_dry',.33)
def posts_beams(mb,xs,hy,ze,zf,pw=.13,m='wood_black',ridge=None,stone=True,skip=()):
    for x in xs:
        for y in(-hy,hy):
            if (x,y) in skip: continue
            mb.beam((x,y,zf),(x+mb.r.uniform(-.006,.006),y+mb.r.uniform(-.006,.006),ze-.16),pw,pw,m,.012,up=(0,1,0),seg=.35,warp=.004)
            if stone: soft(mb,(x,y,zf-.03),(.34,.33,.16),'stone_cut',mb.r.uniform(-.2,.2),(4,3),12,.008,seed=x+y)
            for s in(-1,1):
                if xs[0]-.01<=x+s*.4<=xs[-1]+.01: mb.beam((x+s*.05,y,ze-.62),(x+s*.44,y,ze-.2),.05,.085,m,.008,seg=0)      # 方杖
        mb.beam((x,-hy-.24,ze-.24),(x,hy+.24,ze-.24),.12,.17,m,.014,warp=.006)                                                    # 樑，出頭
        if ridge: mb.beam((x,0,ze-.16),(x,0,ridge),.1,.1,m,.01,up=(0,1,0),seg=0)
    for y in(-hy,hy): mb.beam((xs[0]-.42,y,ze-.075),(xs[-1]+.42,y,ze-.075),.13,.16,m,.014,warp=.006)                            # 桁
def gable(mb,hx,hy,ph,ze,sl,T=.25,cover='bark',ice=True,seed=1,step=.36):
    """兩坡小屋頂：棟木、椽木、野地板、杉皮/瓦、破風板、厚雪、冰柱。ze=桁頂高(y=±ph 處) hx,hy=屋頂半長/半深。"""
    r=mb.r; zr=lambda y:ze+(ph-abs(y))*sl; zt=zr(0); c=math.sqrt(1+sl*sl); mb.beam((-hx+.06,0,zt-.075),(hx-.06,0,zt-.075),.11,.15,'wood_black',.012,warp=.005)
    n=max(2,round(2*(hx-.08)/step)); xs=[-hx+.08+2*(hx-.08)*i/n for i in range(n+1)]
    for x in xs:
        for s in(-1,1): mb.beam((x+r.uniform(-.008,.008),s*.0,zt+.032),(x+r.uniform(-.008,.008),s*(hy-.03),zr(hy-.03)+.032),.05,.066,'wood_dark',.006,seg=.5,warp=.003)
    for s in(-1,1):      # 野地板
        y=.0
        while y<hy: w=r.uniform(.15,.2); w=hy-y if hy-y-w<.05 else w; ym=y+w/2; mb.beam((-hx,s*ym,zr(ym)+.078),(hx,s*ym,zr(ym)+.078),(w-.005)*c,.018,'wood_light',.003,up=(0,s*sl,1),seg=.6,warp=.002); y+=w
        mb.beam((-hx-.01,s*(hy+.012),zr(hy)+.052),(hx+.01,s*(hy+.012),zr(hy)+.052),.03,.095,'wood_black',.006,seg=.6)        # 廣小舞／鼻隱
        k=0; y=hy+.05
        while y>0:       # 覆材：由下往上搭接
            x=-hx-.03; L=.3
            if cover=='bark':
                while x<hx: w=r.uniform(.28,.42); w=min(w,hx+.03-x); y1=max(0,y-L-.08); e=r.uniform(-.018,.018); mb.beam((x+w/2,s*(y+e),zr(y+e)+.112),(x+w/2,s*y1,zr(y1)+.1),w-.004,.017,'bark',.004,up=(0,s*sl,1),seg=.2,warp=.004); x+=w
            else:
                while x<hx+.02:
                    w=.21; y1=max(0,y-.25)
                    def f(u,v,x=x,y=y,y1=y1): yy=y+(y1-y)*v; q=u*w; return (x+q,s*yy,zr(yy)+.108+.028*(1-v)+.026*math.sin(u*6.283)*(1 if u<.5 else .55))
                    mb.grid(f,14,3,'kawara',(.21,.26),flip=s>0,double=.014); x+=.2
            y-=.27 if cover=='bark' else .215; k+=1
    for x in(-hx,hx):
        for s in(-1,1): mb.beam((x,0,zt+.045),(x,s*(hy+.04),zr(hy+.04)+.045),.034,.15,'wood_black',.008,seg=.4,warp=.003)    # 破風板
        mb.beam((x+(.02 if x>0 else -.02),0,zt-.10),(x+(.02 if x>0 else -.02),0,zt+.11),.12,.02,'wood_black',.006,up=(1,0,0),seg=0)   # 懸魚
    for s in(-1,1): mb.beam((-hx-.04,s*.05,zt+.14),(hx+.04,s*.05,zt+.14),.13,.03,cover if cover!='bark' else 'bark',.006,up=(0,s*sl,1),seg=.5)
    bamboo(mb,[(-hx-.05,0,zt+.17),(hx+.05,0,zt+.17)],.032,'bamboo_dry',.35)
    # 厚雪：整片被子，圓邊外鼓、簷口往下垂
    off=Vector((seed*7.7,3,1)); n1=22; E=.24
    def edge(t):  # t∈[0,1] → (向內距離比例, 高度比例, 外鼓)
        return (t, math.sin(t*math.pi/2)**.85, math.sin(min(1,t*1.15)*math.pi)**1.0)
    def par(u,half):
        a=n1/ (2*n1+NN); 
        if u<a: t=u/a; q=edge(t); return -half+q[0]*E-q[2]*.075,q[1],1-t
        if u>1-a: t=(1-u)/a; q=edge(t); return half-q[0]*E+q[2]*.075,q[1],1-t
        return -half+E+(2*half-2*E)*(u-a)/(1-2*a),1.,0.
    def fn(u,v):
        x,h1,e1=par(u,hx+.03); y,h2,e2=par(v,hy+.07); p=Vector((x*.9,y*.9,0))+off; t=T*(1+.24*noise.noise(p)+.08*noise.noise(p*3.1)); droop=.055*(e2**1.5)*(1+.9*noise.noise(Vector((x*1.7,seed,y)))); ry=math.sqrt(y*y+.05*.05*4); return (x,y+math.copysign(e2*.03*noise.noise(Vector((x*2.3,5,seed))),y),ze+(ph-ry)*sl+.118+t*h1*h2-droop-.02*(1-h2))
    NN=int(2*hx/.06); nu=2*n1+NN; NN_=NN; nv_=int(2*hy/.06); 
    mb.grid(fn,nu,nu if False else 2*n1+nv_,'snow',(2*hx,2*hy))
    if ice:
        for s in(-1,1):
            x=-hx+.05
            while x<hx-.05:
                if noise.noise(Vector((x*1.3,s*4,seed)))>-.35: icicle(mb,(x,s*(hy+.055),zr(hy)+.05),r.uniform(.05,.2)+(r.uniform(.1,.3) if r.random()<.25 else 0),r.uniform(.006,.014))
                x+=r.uniform(.035,.16)
def planks(mb,x0,x1,y0,y1,z,w=.12,t=.028,m='hinoki',cut=None,gap=.005,wet=None,warp=.002,L=(1.2,2.4),seg_=.5):
    """沿 X 的地板/踏板，cut(y0,y1)->[(xa,xb)] 要挖掉的區間。wet(xm,ym)->bool 換濕材。"""
    y=y0
    while y<y1-.02:
        ww=min(w*mb.r.uniform(.93,1.07),y1-y); seg=[(x0,x1)]
        for a,b in (cut(y,y+ww) if cut else []):
            seg=[q for s,e in seg for q in((s,min(e,a)),(max(s,b),e)) if q[1]-q[0]>.03]
        for s,e in seg:
            x=s
            while x<e-.01:
                l=mb.r.uniform(*L); xe=e if e-x-l<.4 else x+l; mb.beam((x+.0015,y+ww/2,z-t/2+mb.r.uniform(-.0015,.0015)),(xe-.0015,y+ww/2,z-t/2+mb.r.uniform(-.0015,.0015)),ww-gap,t,m,.004,seg=seg_,warp=warp); x=xe
        y+=ww
def scans(rr,L,m='stone_dark',lod=1):
    for x,y,z,w,d,h in L: scan(rr.choice([1,2,3,8,9,10,12,13,14,15,16]),(w,d,h),(x,y,z),yaw=rr.uniform(0,6.28),m=m if isinstance(m,str) else rr.choice(m),lod=lod,tilt=rr.uniform(-.12,.12),flip=rr.random()<.5)
def save_data():
    d=ROOT+'/public/data/'
    def load(n,e): return json.load(open(d+n)) if os.path.exists(d+n) else e
    mine={b['frame'] for b in BATHS.values()}|{s['frame'] for s in SPOUTS}|{l['frame'] for l in LIGHTS}
    b={k:v for k,v in load('baths.json',{}).items() if v['frame'] not in mine}; b.update(BATHS); json.dump(b,open(d+'baths.json','w'),indent=1)
    s=[q for q in load('spouts.json',[]) if q['frame'] not in mine]+SPOUTS; json.dump(s,open(d+'spouts.json','w'),indent=1)
    l=[q for q in load('lights_baths.json',[]) if q['frame'] not in mine]+LIGHTS; json.dump(l,open(d+'lights_baths.json','w'),indent=1)
def rnd(p): return [round(float(c),3) for c in p]
def spout(name,frame,p,to_z,d,w): SPOUTS.append(dict(name=name,frame=frame,**{'from':rnd(p)},to_z=round(to_z,3),dir=rnd(d),width=w))
# ================================================================ 檜風呂
def hinoki():
    reset(); mb=MB(21); r=mb.r; FR='hinoki'; ZF=.33; ZR=ZF+.45; ZB=ZR-.75; tx0,tx1,ty0,ty1=-1.15,1.85,-.95,1.25; W=.055
    # 地板：土台、根太、板，槽四周留排水溝
    g=.075; cut=lambda a,b:[(tx0-g,tx1+g)]
    for ya,yb in((-2.1,ty0-g),(ty0-g,ty1+g),(ty1+g,2.1)): planks(mb,-2.6,2.6,ya,yb,ZF,.125,.03,'hinoki',cut if ya==ty0-g else None,L=(1.6,2.9),seg_=.13)
    for x in np.linspace(-2.45,2.45,9): 
        for a,b in((-2.05,ty0-g-.02),(ty1+g+.02,2.05)): mb.box((x,(a+b)/2,ZF-.075),(.07,b-a,.09),'wood_dark',.006)
    for y in(-2.04,2.04): mb.box((0,y,ZF-.10),(5.16,.09,.14),'wood_dark',.01); 
    for x in(-2.56,2.56): mb.box((x,0,ZF-.10),(.09,4.0,.14),'wood_dark',.01)
    for x in(-2.5,-1.25,0,1.25,2.5):
        for y in(-2.02,2.02): soft(mb,(x,y,.05),(.3,.28,.3),'stone_cut',x*.1,(7,6),8,.014,seed=x)
    for (x0,x1,y0,y1) in((tx0-g,tx1+g,ty0-g,ty0),(tx0-g,tx1+g,ty1,ty1+g),(tx0-g,tx0,ty0,ty1),(tx1,tx1+g,ty0,ty1)): mb.box(((x0+x1)/2,(y0+y1)/2,ZF-.08),(x1-x0+.02,y1-y0+.02,.03),'stone_floor',.003)
    x=tx0-g+.02
    while x<tx1+g: [mb.box((x,y,ZF-.012),(.014,g-.006,.02),'hinoki',.002,seg=0) for y in(ty0-g/2,ty1+g/2)]; x+=.034
    y=ty0
    while y<ty1: [mb.box((x,y,ZF-.012),(g-.006,.014,.02),'hinoki',.002,seg=0) for x in(tx0-g/2,tx1+g/2)]; y+=.034
    # 槽：三段厚板，隅角交錯組接（出頭 12mm）
    H=(ZR-.04-ZB+.05)/3
    for k in range(3):
        zc=ZB-.05+H*(k+.5); lx=.012 if k%2==0 else -W; ly=.012 if k%2 else -W
        for s,y in((-1,ty0),(1,ty1)):
            mb.beam((tx0-lx,y-s*.0175,zc),(tx1+lx,y-s*.0175,zc),.035,H-.0015,'hinoki',.004,seg=.15,warp=.001); mb.beam((tx0+W-.002,y-s*.045,zc),(tx1-W+.002,y-s*.045,zc),.02,H-.0015,'hinoki',.003,seg=.4)
        for s,x in((-1,tx0),(1,tx1)):
            mb.beam((x-s*.0175,ty0-ly,zc),(x-s*.0175,ty1+ly,zc),.035,H-.0015,'hinoki',.004,seg=.15,warp=.001); mb.beam((x-s*.045,ty0+W-.002,zc),(x-s*.045,ty1-W+.002,zc),.02,H-.0015,'hinoki',.003,seg=.4)
    for x in np.linspace(tx0+.35,tx1-.35,4): [mb.box((x,y,(ZF+ZR)/2-.03),(.07,.028,ZR-ZF-.02),'hinoki',.006) for y in(ty0-.014,ty1+.014)]    # 立框
    for y in np.linspace(ty0+.35,ty1-.35,3): [mb.box((x,y,(ZF+ZR)/2-.03),(.028,.07,ZR-ZF-.02),'hinoki',.006) for x in(tx0-.014,tx1+.014)]
    E=.125    # 槽緣：寬厚木，長邊蓋短邊並出頭，隅角木栓
    for s,y in((-1,ty0),(1,ty1)): mb.beam((tx0-.11,y-s*.03,ZR-.0225),(tx1+.11,y-s*.03,ZR-.0225),E,.045,'hinoki',.012,seg=.08,warp=.001)
    for s,x in((-1,tx0),(1,tx1)): mb.beam((x-s*.03,ty0+.093,ZR-.0235),(x-s*.03,ty1-.093,ZR-.0235),E,.045,'hinoki',.012,seg=.08,warp=.001)
    for x in(tx0+.03,tx1-.03):
        for y in(ty0+.03,ty1-.03): 
            for q in(-.03,.03): mb.box((x+q,y,ZR+.001),(.018,.018,.006),'wood_mid',.002,seg=0)
    planks(mb,tx0+W,tx1-W,ty0+W,ty1-W,ZB,.18,.035,'hinoki',gap=.004,L=(5,6))      # 槽底板
    planks(mb,tx0+W,tx1-W,ty1-W-.36,ty1-W,ZB+.33,.118,.032,'hinoki',gap=.006,L=(5,6)); 
    for x in np.linspace(tx0+.2,tx1-.2,4): mb.box((x,ty1-W-.18,ZB+.15),(.05,.3,.3),'hinoki',.005)
    ZW=ZR-.015; ix0,ix1,iy0,iy1=tx0+W+.0375,tx1-W-.0375,ty0+W+.0375,ty1-W-.0375
    BATHS['hinoki']=dict(frame=FR,type='rect',z=round(ZW,4),shape=dict(x0=round(ix0,4),x1=round(ix1,4),y0=round(iy0,4),y1=round(iy1,4)),rim=dict(x0=tx0-.0325,x1=tx1+.0325,y0=ty0-.0325,y1=ty1+.0325),floor=ZB,overflow=True)
    # 屋架
    posts_beams(mb,[-2.2,0,2.2],1.72,2.62,ZF-.02,.135,ridge=2.62+1.72*.38-.12,skip=((0,-1.72),(0,1.72))); 
    for k in list(range(1)): pass
    gable(mb,2.62,2.15,1.72,2.62,.38,.25,'bark',seed=3)
    # 中柱擋視線：中間那對柱在槽前，去除→以前後桁跨越（見 posts_beams 的 xs）
    # 背面竹籬、右後木格屏風
    fence(mb,-2.1,2.1,1.93,ZF,1.55)
    x=2.36
    for y in(-.1,.85,1.8): mb.box((x,y,ZF+.88),(.07,.07,1.76),'wood_dark',.008)
    for z in(ZF+.12,ZF+.95,ZF+1.72): mb.box((x,.85,z),(.05,1.9,.07),'wood_dark',.006)
    y=-.03
    while y<1.76: mb.box((x+.004,y,ZF+.92),(.022,.026,1.54),'wood_dark',.004,seg=.5,warp=.002); y+=.058
    # 注水口：木箱湯口＋竹管
    mb.box((.35,1.62,ZF+.47),(.3,.3,.94),'wood_dark',.012); mb.box((.35,1.62,ZF+.955),(.38,.38,.035),'wood_black',.01); mouth=(.35,.93,ZR+.27); bamboo(mb,[(.35,1.66,ZR+.40),(.35,1.3,ZR+.335),mouth],.036,'bamboo_green',.24,ph=.12); lash(mb,(.35,1.42,ZR+.355),(0,1,.18),.043,5); spout('hinoki_spout',FR,(mouth[0],mouth[1],mouth[2]-.028),ZW,(0,-1),.05)
    # 小物
    bucket(mb,(-1.55,-1.3,ZF)); bucket(mb,(-1.22,-1.52,ZF),.118,.12); bucket(mb,(2.05,-1.35,ZF),.12,.18,handle=True,rot=.6); bucket(mb,(-.2,ty0+.03,ZR),.085,.075,hoop='copper'); stool(mb,(-1.9,-1.62,ZF),.35); stool(mb,(1.55,-1.6,ZF),-.2,'hinoki',.92)
    towels(mb,(-1.9,-1.62,ZF+.249),.35,2); towels(mb,(-2.05,.35,ZF),.1+1.57,4); sake(mb,(1.45,ty0+.03,ZR+.001),.04); geta(mb,(-2.35,-.6,ZF),1.7); geta(mb,(-2.33,-.25,ZF),1.45,'wood_dark','fabric_navy')
    lantern_box(mb,(0,-1.3,1.72),.25,.36,hang=2.3); LIGHTS.append(dict(name='hinoki_hang',frame=FR,p=[0,-1.3,1.88],kind='hanging',size=.25))
    lantern_box(mb,(-2.1,1.45,ZF+.10),.25,.44,legs=.1); LIGHTS.append(dict(name='hinoki_andon',frame=FR,p=[-2.1,1.45,round(ZF+.3,3)],kind='andon',size=.25))
    checkmb(mb,'hinoki'); mb.build('hinoki')
    # 踏石（左側入口）與四周石、雪
    rr=random.Random(4); scan(14,(1.05,.62,.32),(-3.02,-.4,-.13),1.57,'stone_dark',0); scans(rr,[(-2.95,-1.7,-.2,.6,.5,.45),(-2.9,1.3,-.2,.8,.55,.6),(2.95,-1.4,-.25,.9,.6,.62),(3.0,.5,-.2,.6,.5,.5),(-1.6,-2.5,-.22,.7,.5,.48),(-.8,-2.62,-.2,.45,.4,.36),(1.3,-2.55,-.25,.95,.6,.6),(2.3,-2.5,-.2,.55,.45,.42)],lod=1)
    st=[o for o in bpy.context.scene.objects if o.name.startswith('scan')]; snow_on(st[1:],T=.13,R=.13,res=.026,seed=5)
    def wet(m,P):      # 槽內與水線、槽緣溢水、排水溝一圈、沖洗處：其餘地板是乾的
        if m not in('hinoki','stone_floor'): return None
        x,y,z=P.T; n=vnoise(P,2.3,1)*.6+vnoise(P,6.5,2)*.4; d=np.maximum(np.maximum(tx0-x,x-tx1),np.maximum(ty0-y,y-ty1)); w=np.zeros(len(P))
        fl=z<ZF+.01; w=np.where(fl,sstep(.62,.16,d+.30*n),w)
        for cx,cy,rr_ in((-1.45,-1.42,.42),(1.75,-1.5,.36)): w=np.where(fl,np.maximum(w,sstep(rr_*1.25,rr_*.7,np.hypot(x-cx,y-cy)+.16*n)),w)
        rim=(z>ZR-.055)&(d<.10)&(z<ZR+.004); w=np.where(rim,np.clip(.62+.75*n,.12,1),w); out=(z<=ZR-.055)&(d>-.05)&(d<.03)&(z>ZF+.01); w=np.where(out,.75*sstep(.15,.45,n+.30-1.6*(ZR-z)),w)
        return np.where((d<=-.05)&(z<ZW+.02+.02*n),1.,w)
    finish('hinoki',wet)
# ================================================================ 足湯
def ashiyu():
    reset(); mb=MB(31); r=mb.r; FR='ashiyu'; ZD=.2; ZW=.41; ZR=.45; ZB=.06; hx,hy=2.5,.35
    # 池底（卵石）＋池壁石板＋石框
    mb.grid(lambda u,v:((u-.5)*2*(hx+.02),(v-.5)*2*(hy+.02),ZB+.018*noise.fractal(Vector((u*30,v*5,1)),1.,2.,3)),160,26,'pebbles',(5.04,.74)); W=.2
    for s in(-1,1):
        x=-hx-W
        while x<hx+W-.01:
            l=r.uniform(.55,1.0); xe=hx+W if hx+W-x-l<.35 else x+l; mb.beam((x+.003,s*(hy+W/2+r.uniform(-.004,.004)),(ZR+0)/2+r.uniform(-.004,.004)),(xe-.003,s*(hy+W/2),(ZR)/2+r.uniform(-.004,.004)),W,ZR,'stone_cut',.016,seg=.12,warp=.002); x=xe
        mb.beam((s*(hx+W/2),-hy+.002,ZR/2),(s*(hx+W/2),hy-.002,ZR/2),W,ZR+.006,'stone_cut',.016,seg=.12)
        mb.box((0,s*(hy-.004),(ZB+ZR-.06)/2),(2*hx,.012,ZR-ZB-.06),'stone_wet',.002); mb.box((s*(hx-.004),0,(ZB+ZR-.06)/2),(.012,2*hy,ZR-ZB-.06),'stone_wet',.002)
    BATHS['ashiyu']=dict(frame=FR,type='rect',z=ZW,shape=dict(x0=-hx,x1=hx,y0=-hy,y1=hy),floor=ZB,overflow=False)
    # 長椅：緊貼石框外側
    for s in(-1,1):
        for x in(-2.35,-1.2,0,1.2,2.35):
            for y in(.62,.95): mb.box((x,s*y,(ZD+.60)/2),(.075,.075,.60-ZD),'wood_dark',.008)
            mb.box((x,s*.785,.575),(.07,.46,.07),'wood_dark',.008)
        for k in range(4): mb.beam((-2.62,s*(.625+k*.108),.628+r.uniform(-.002,.002)),(2.62,s*(.625+k*.108),.628+r.uniform(-.002,.002)),.1,.036,'hinoki',.008,seg=.5,warp=.003)
        mb.box((0,s*.95,ZD+.14),(4.7,.035,.06),'wood_dark',.006)
        for i,x in enumerate((-1.95,-1.2,-.4,.45,1.2,1.95)):
            if (i==3 and s>0) or (i==1 and s<0): continue
            c=r.choice(['fabric_navy','fabric_red','fabric_beige','fabric_green']); a=r.uniform(-.06,.06); soft(mb,(x+r.uniform(-.05,.05),s*.79,.672),(.44,.4,.075),c,a,(6,2.2),16,.008,seed=i*s); soft(mb,(x,s*.79,.709),(.02,.02,.012),'fabric_beige',a,(2,2),6)
    # 外側踏板
    for s in(-1,1): planks(mb,-2.95,2.95,*(sorted((s*1.03,s*1.48))),ZD,.14,.032,'wood_grey',gap=.008,warp=.003); [mb.box((x,s*1.25,ZD-.09),(.08,.44,.12),'wood_dark',.008) for x in np.linspace(-2.8,2.8,7)]
    posts_beams(mb,[-2.7,0,2.7],1.3,2.5,.02,.125,ridge=2.5+1.3*.42-.12); gable(mb,3.05,1.62,1.3,2.5,.42,.25,'kawara',seed=8)
    # 注水：左端石上的木湯口＋竹管
    mb.box((-2.98,0,.44),(.26,.26,.9),'wood_dark',.014); mb.box((-2.98,0,.905),(.34,.34,.035),'wood_black',.01); m=(-2.2,0,.66); bamboo(mb,[(-2.9,0,.78),(-2.55,0,.72),m],.032,'bamboo_green',.23); lash(mb,(-2.72,0,.75),(1,0,-.17),.039,5); spout('ashiyu_spout',FR,(m[0],m[1],m[2]-.026),ZW,(1,0),.045)
    # 小物：毛巾籃、木屐、托盤、手桶
    def basket(c,R0=.2,h=.17):
        rev(mb,c,[(R0*.82,0),(R0*.9,h*.4),(R0,h-.004),(R0-.004,h),(R0-.014,h-.002),(R0*.9-.012,h*.4),(R0*.8-.012,.014),(0,.014)],'straw',seg=144,rad=lambda th,z:1+.02*math.sin(th*36+(math.pi if int(z*70)%2 else 0)))
        for q in range(7): zz=c[2]+.012+h*q/7; rr=R0*(.83+.17*q/7)+.003; mb.tube([(c[0]+(rr+.004*math.sin(t*18+q*3.14))*math.cos(t),c[1]+(rr+.004*math.sin(t*18+q*3.14))*math.sin(t),zz) for t in np.linspace(0,6.2832,109)],.0065,'straw',seg=8,caps=False)
        mb.tube([(c[0]+(R0-.006)*math.cos(t),c[1]+(R0-.006)*math.sin(t),c[2]+h) for t in np.linspace(0,6.2832,73)],.011,'straw',seg=12,caps=False)
    basket((.42,.8,.647)); 
    for i in range(5): a=i*1.256; mb.tube([(.42+.09*math.cos(a)+dx,.8+.09*math.sin(a),.72) for dx in(-.06,0,.06)],.034,['fabric_white','fabric_beige','fabric_white','fabric_navy','fabric_white'][i],seg=28,noise_amp=.05)
    towels(mb,(-1.2,-.8,.647),.05,3); geta(mb,(-.45,-1.25,ZD),.15); geta(mb,(1.25,-1.2,ZD),-.2,'wood_dark','fabric_navy'); geta(mb,(1.9,1.25,ZD),3.0); sake(mb,(.85,-.8,.647),.12); bucket(mb,(2.62,-1.24,ZD),.12,.18,handle=True,rot=.4)
    lantern_box(mb,(.0,0,1.62),.26,.36,hang=2.18); LIGHTS.append(dict(name='ashiyu_hang',frame=FR,p=[0,0,1.78],kind='hanging',size=.26))
    checkmb(mb,'ashiyu'); mb.build('ashiyu'); rr=random.Random(8)
    scans(rr,[(-3.0,-.35,-.1,.5,.4,.5),(-3.1,.4,-.1,.55,.45,.46),(-3.4,-1.0,-.15,.7,.5,.5),(3.35,-.9,-.15,.8,.55,.55),(3.3,.8,-.15,.6,.5,.45),(-1.7,-1.95,-.15,.7,.5,.4),(1.0,2.0,-.15,.8,.5,.42),(2.2,-2.0,-.15,.55,.45,.36)]); scan(14,(.85,.5,.24),(.2,-1.78,-.1),.1,'stone_dark',0)
    st=[o for o in bpy.context.scene.objects if o.name.startswith('scan')]; snow_on(st[2:-1],T=.13,R=.13,res=.026,seed=6)
    # 池底散石
    for i in range(60): w=rr.uniform(.04,.1); scan(rr.choice([20,21,22,23,24,25,14,3]),(w,w*.75,w*.6),(rr.uniform(-2.4,2.4),rr.uniform(-.3,.3),ZB-.01),rr.uniform(0,6),'pebbles' if i%3 else 'stone_wet',3)
    finish('ashiyu')
# ================================================================ 高台
def terrace():
    reset(); mb=MB(41); r=mb.r; FR='terrace'; rr=random.Random(12)
    JAR=[(-1.8,-1.4,'ceramic_brown','ceramic_ash'),(-.1,-2.3,'ceramic_green','ceramic_brown'),(1.4,-1.1,'ceramic_ash','ceramic_green')]; ZR=.44; ZW=.375
    for k,(x,y,m1,m2) in enumerate(JAR):
        ph=k*5.3; ax=1+.025*math.sin(k*2+1); wob=lambda th,z,ph=ph:1+.016*math.cos(2*th+ph)+.012*math.sin(3*th+ph*2+z*2)+.004*math.sin(z*62+math.sin(th)*1.2+ph)+.008*noise.noise(Vector((math.cos(th)*1.5+ph,math.sin(th)*1.5,z*3)))
        prof=[(.36,-.36),(.44,-.25),(.545,-.10),(.60,.03),(.622,.12),(.615,.21),(.585,.29),(.565,.335),(.567,.365),(.59,.388),(.60,.405),(.597,.425),(.583,.438),(.565,.44),(.55,.432),(.541,.415),(.54,.39),(.548,.34),(.565,.25),(.57,.12),(.55,0),(.49,-.13),(.36,-.27),(.18,-.31),(0,-.315)]
        # 平滑加密
        q=[]; 
        for a,b,c,d in zip([prof[0]]+prof,prof,prof[1:],prof[2:]+[prof[-1]]):
            for t in(0,.5): q.append(tuple(.5*((2*b[i])+(-a[i]+c[i])*t+(2*a[i]-5*b[i]+4*c[i]-d[i])*t*t+(-a[i]+3*b[i]-3*c[i]+d[i])*t**3) for i in(0,1)))
        q.append(prof[-1]); q=[(max(0,a),b) for a,b in q]; rev(mb,(x,y,ZR-.44),q,m1,seg=80,rad=wob)
        # 釉垂流：從口沿往下的第二層釉，下緣一道道垂滴、收邊鼓起
        def rad_at(z):
            for (r0,z0),(r1,z1) in zip(q,q[1:]):
                if z0<=z<=z1 and z1>z0: return r0+(r1-r0)*(z-z0)/(z1-z0)
            return .597
        def drip(u,v,ph=ph,x=x,y=y):
            th=-u*2*math.pi; n=.5+.5*noise.noise(Vector((math.cos(th)*2.2+ph,math.sin(th)*2.2,ph))); d=max(0,noise.noise(Vector((math.cos(th)*7+ph,math.sin(th)*7,3))))**1.0; zl=.27-.10*n-.34*d; z=.424+(zl-.424)*v; t=.0035+.005*math.exp(-((1-v)/.07)**2) if v<.985 else -.004; R0=(rad_at(z)+t)*wob(-u*2*math.pi,z); return (x+R0*math.cos(th),y+R0*math.sin(th),z)
        mb.grid(drip,240,16,m2,(3.7,.35),flip=True)
        BATHS[f'tsubo{k+1}']=dict(frame=FR,type='circle',z=ZW,shape=dict(c=[x,y],r=.545),floor=ZR-.75)
    # 木格踏板（挖出甕口）
    def cut(a,b):
        o=[]
        for x,y,*_ in JAR:
            dy=0 if a<y<b else min(abs(a-y),abs(b-y)); R0=.872
            if dy<R0: h=math.sqrt(R0*R0-dy*dy); o.append((x-h,x+h))
        return o
    planks(mb,-3.05,2.42,-3.36,-.05,.15,.088,.034,'hinoki',cut,gap=.018,L=(2.2,3.6),warp=.002,seg_=.16)
    for x in np.linspace(-2.95,2.25,8):
        for y0 in np.arange(-3.3,-.1,.46):
            if min(math.hypot(x-j[0],y0+.23-j[1]) for j in JAR)>.95: mb.box((x,y0+.235,.08),(.06,.46,.07),'wood_dark',.006)
    for y in(-3.38,-.03): mb.box((-.315,y,.085),(5.54,.045,.15),'wood_dark',.008)
    for x in(-3.07,2.44): mb.box((x,-1.7,.085),(.045,3.31,.15),'wood_dark',.008)
    for x,y,*_ in JAR:      # 圓木框（弧形枠木拼接）與卵石圈
        rev(mb,(x,y,0),[(.888,.0),(.89,.02),(.89,.155),(.884,.163),(.876,.167),(.812,.167),(.804,.163),(.798,.155),(.798,.0)],'hinoki',seg=160,rad=lambda th,z:1-(.006*math.exp(-(((th*10/6.28318+.5)%1-.5)/.012)**2) if .1<z<.16 else 0))
        mb.grid(lambda u,v,x=x,y=y:(x+(.55+.26*v)*math.cos(-u*6.28318),y+(.55+.26*v)*math.sin(-u*6.28318),.085+.022*noise.noise(Vector((u*60,v*5,x)))),96,6,'pebbles',(4.4,.26))
    # 主水槽（木樋）：櫓 → 三甕
    TY=1.25; z0,z1=1.30,1.02; X0,X1=6.5,-2.2; tz=lambda x:z0+(z1-z0)*(X0-x)/(X0-X1)
    for a,b in((6.55,3.6),(3.6,.6),(.6,-2.25)):
        A,B=(a,TY,tz(a)),(b,TY,tz(b)); mb.beam(A,B,.2,.026,'hinoki',.004,warp=.003)
        for s in(-1,1): mb.beam((a+.02,TY+s*.1,tz(a)+.06),(b-.02,TY+s*.1,tz(b)+.06),.024,.15,'wood_grey',.005,warp=.004)
    for x in(6.2,4.9,3.55,2.2,.6,-.8,-2.1):
        for s in(-1,1): mb.beam((x+r.uniform(-.02,.02),TY+s*.22,-.35),(x,TY+s*.125,tz(x)+.17),.06,.06,'wood_dark',.008,up=(1,0,0),warp=.004)
        mb.box((x,TY,tz(x)-.05),(.07,.46,.06),'wood_dark',.008); mb.box((x,TY,tz(x)+.15),(.05,.34,.035),'wood_dark',.006); mb.box((x,TY,.35),(.04,.4,.05),'wood_dark',.006)
    for k,(x,y,*_) in enumerate(JAR):
        a=Vector((x+.05,TY-.08,tz(x)+.03)); m=Vector((x+.03,y+.36,.64)); mid=a.lerp(m,.5); bamboo(mb,[a,mid,m],.029,'bamboo_green' if k!=1 else 'bamboo_dry',.25,ph=.07*k+.05); spout(f'tsubo{k+1}_spout',FR,(m.x,m.y,m.z-.024),ZW,(0,-1),.04)
        s=a.lerp(m,.62)
        for q in(-1,1): mb.tube([(s.x+q*.13,s.y,-.05),(s.x+q*.02,s.y+.004,s.z*.55),(s.x-q*.055,s.y,s.z+.07)],[.014,.0135,.012],'bamboo_dry',seg=20)
        lash(mb,(s.x,s.y,s.z-.028),(0,1,.2),.036,5)
    # 赤湯：三層階梯池
    C=(4.6,-.8); TI=[dict(c=(4.75,.18),a=.86,b=.52,z=1.02,f=.80,ph=1.),dict(c=(4.55,-.42),a=1.32,b=.82,z=.76,f=.50,ph=2.6),dict(c=(4.6,-.98),a=1.8,b=1.32,z=.50,f=.05,ph=4.1)]
    def rim(t,th): p=t['ph']; return 1+.05*math.cos(3*th+p)+.035*math.sin(5*th+p*2)+.06*noise.noise(Vector((math.cos(th)*1.7+p,math.sin(th)*1.7,p)))
    def pt(t,th,o=0.):
        c,s=math.cos(th),math.sin(th); e=.8; k=rim(t,th); x=math.copysign(abs(c)**e,c)*t['a']*k; y=math.copysign(abs(s)**e,s)*t['b']*k; l=math.hypot(x,y); return t['c'][0]+x*(1+o/l),t['c'][1]+y*(1+o/l)
    for n,t in enumerate(TI):
        low=(TI[n+1]['f'] if n<2 else -.1); zz=t['z']; H=zz-low
        dp=zz-t['f']; prof=[(-.34,t['f']-.02),(-.23,zz-dp*.72),(-.14,zz-min(.10,dp*.45)),(-.07,zz-.045),(-.03,zz-.018),(.0,zz+.008),(.045,zz+.022),(.10,zz+.018),(.135,zz-.012)]; q=[]   # 池底由岸邊緩緩變深，水才有深淺
        for i in range(1,25): h=i/24; q.append((.135+.10*h+.03*math.floor(h*3)/3,zz-.012-h*(H+.0)))
        prof+=q; Np=len(prof); lip=-math.pi/2+(.25 if n==0 else -.2)
        def f(u,v,t=t,prof=prof,Np=Np,zz=zz,lip=lip,n=n):
            i=v*(Np-1); j=min(Np-2,int(i)); w=i-j; o=prof[j][0]*(1-w)+prof[j+1][0]*w; z=prof[j][1]*(1-w)+prof[j+1][1]*w; th=-u*2*math.pi; x,y=pt(t,th); ou=max(0,(zz-z)/.3) if j>7 else 0
            fl=noise.noise(Vector((math.cos(th)*11*t['a']+t['ph'],math.sin(th)*11*t['a'],z*1.1)))+.45*noise.noise(Vector((math.cos(th)*26*t['a'],math.sin(th)*26*t['a'],z*2+n))); wv=noise.noise(Vector((math.cos(th)*4,math.sin(th)*4,n)))*.09; ww=max(.55,min(2.7,1.15+1.9*noise.noise(Vector((math.cos(th)*2.1+t['ph'],math.sin(th)*2.1,n*3.1+5)))+.7*noise.noise(Vector((math.cos(th)*5.3,math.sin(th)*5.3+t['ph'],n*1.7))))); si=max(.55,1.05+.9*noise.noise(Vector((math.cos(th)*2.7,math.sin(th)*2.7+9,t['ph']))))   # 池緣與淺灘寬窄不一
            la=(1-abs(noise.noise(Vector((math.cos(th)*2.5,math.sin(th)*2.5+t['ph'],(z+wv)*15))))*2.6)*(.55+.45*noise.noise(Vector((math.cos(th)*5,math.sin(th)*5,z*5+7))))       # 直向流痕＋橫向層
            o=(o*si if o<0 else min(o,.135)*ww+max(0,o-.135)); o+=min(1,ou+.12)*(.05*fl+.026*la); g=((th-lip+math.pi)%(2*math.pi)-math.pi)*t['a']; dz=-.032*math.exp(-(g/.24)**4)*(1 if 4<=j<=9 else (.4 if j==3 else 0))*(n<2); z+=dz+(.011*noise.noise(Vector((x*7,y*7,n)))+.007*noise.noise(Vector((x*19,y*19,n)))+(.050*max(0,noise.noise(Vector((x*3.6,y*3.6,n+4)))) if j>4 else 0) if 2<j<9 else 0); x,y=pt(t,th,o); q_=Vector((x*1.,y*1.,z*1.)); po=.0055*noise.noise(q_*34)+.0035*noise.noise(q_*71)+.013*noise.noise(Vector((x*17,y*17,z*2.2+n))) if j>4 else 0; x,y=pt(t,th,o+po); return (x,y,z+po*.7)   # 多孔、一層層的結垢
        va=5/(Np-1); PU=2*math.pi*(t['a']+t['b'])/2; mb.grid(lambda u,v,f=f,va=va:f(u,v*va),240,10,'mineral_bed',(PU,.3),flip=True); mb.grid(lambda u,v,f=f,va=va:f(u,va+v*(1-va)),int(150*(t['a']+t['b'])),58,'mineral',(PU,H+.26),flip=True)   # 水下淺灘與池緣分開上色
        fl=lambda u,v,t=t:(lambda th,k:(t['c'][0]+(pt(t,th,-.15)[0]-t['c'][0])*k,t['c'][1]+(pt(t,th,-.15)[1]-t['c'][1])*k,t['f']+.02*noise.fractal(Vector((k*math.cos(th)*5,k*math.sin(th)*5,t['ph'])),1.,2.,3)))(u*2*math.pi,max(.002,v))
        mb.grid(fl,96,16,'mineral_bed' if n<2 else 'pebbles',(5,1.),flip=True)
        poly=[rnd(pt(t,2*math.pi*i/48,-.012)) for i in range(48)]; BATHS[f'akayu{n+1}']=dict(frame=FR,type='poly',z=round(zz-.004,3),shape=poly,floor=t['f'])
        if n<2: x,y=pt(t,lip,.12); spout(f'akayu_fall{n+1}',FR,(x,y,zz-.012),TI[n+1]['z']-.004,(math.cos(lip),math.sin(lip)),.42 if n==0 else .5)
    a=Vector((4.95,TY-.08,tz(4.95)+.05)); m=Vector((4.9,.52,1.24)); 
    mb.beam((4.9,TY-.05,tz(4.9)+.02),(4.9,.5,1.225),.15,.022,'hinoki',.004); [mb.beam((4.9+s*.075,TY-.05,tz(4.9)+.06),(4.9+s*.075,.48,1.262),.02,.1,'wood_grey',.004) for s in(-1,1)]; spout('akayu_spout',FR,(4.9,.49,1.236),1.016,(0,-1),.12)
    # 源泉櫓
    yx,yy=7.2,3.6; HT=3.6; leg=lambda z:1.12-.30*z/HT
    for sx in(-1,1):
        for sy in(-1,1): mb.beam((yx+sx*leg(-.45),yy+sy*leg(-.45),-.45),(yx+sx*leg(2.95),yy+sy*leg(2.95),2.95),.15,.15,'wood_black',.014,up=(0,1,0),warp=.006); soft(mb,(yx+sx*leg(0),yy+sy*leg(0),-.105),(.42,.4,.51),'stone_cut',sx*.12,(7,7),12,.016,seed=sx+2*sy)
    for z,w in((.55,.05),(1.62,.05),(2.72,.06)):
        L=leg(z)
        for s in(-1,1): mb.box((yx,yy+s*L,z),(2*L+.42,w,.13),'wood_black',.01); mb.box((yx+s*L,yy,z+.10),(w,2*L+.42,.13),'wood_black',.01)
    for s in(-1,1):
        for (za,zb) in((.62,1.56),(1.7,2.66)):
            la,lb=leg(za),leg(zb)
            for q in(-1,1): mb.beam((yx-q*la,yy+s*(la+q*.028),za),(yx+q*lb,yy+s*(lb+q*.028),zb),.036,.095,'wood_dark',.007,up=(0,0,1)); mb.beam((yx+s*(la+q*.028),yy-q*la,za+.1),(yx+s*(lb+q*.028),yy+q*lb,zb+.1),.036,.095,'wood_dark',.007)
    planks(mb,yx-1.12,yx+1.12,yy-1.12,yy+1.12,1.80,.15,.035,'wood_grey',gap=.01,L=(5,6))
    vw=.62; vz0,vz1=1.82,2.42       # 源泉木槽
    for k in range(4):
        zc=vz0+(vz1-vz0)*(k+.5)/4; h=(vz1-vz0)/4-.002
        for s in(-1,1): mb.box((yx,yy+s*vw,zc),(2*vw+(.14 if k%2 else .0),.055,h),'wood_grey',.006); mb.box((yx+s*vw,yy,zc),(.055,2*vw+(0 if k%2 else .14),h),'wood_grey',.006)
    mb.box((yx,yy,vz0+.03),(2*vw,2*vw,.05),'wood_dark',.005); BATHS['yagura']=dict(frame=FR,type='rect',z=vz1-.09,shape=dict(x0=yx-vw+.03,x1=yx+vw-.03,y0=yy-vw+.03,y1=yy+vw-.03),floor=vz0+.06)
    for q in(.18,.82): zz=vz0+(vz1-vz0)*q; [mb.box((yx,yy+s*(vw+.034),zz),(2*vw+.1,.012,.05),'iron',.002) for s in(-1,1)]; [mb.box((yx+s*(vw+.034),yy,zz),(.012,2*vw+.1,.05),'iron',.002) for s in(-1,1)]
    t=MB(77); gable(t,1.28,1.25,.85,3.02,.55,.24,'bark',seed=12,step=.34); mb.merge(t,Matrix.Translation((yx,yy,0)))
    for s in(-1,1): mb.box((yx,yy+s*.85,2.95),(2.3,.12,.14),'wood_black',.012)
    m=(yx-.42,TY+.02,tz(6.5)+.2); bamboo(mb,[(yx-.42,yy-vw+.05,vz0+.14),(yx-.42,2.2,1.72),m],.05,'bamboo_green',.3); spout('yagura_pipe',FR,(m[0],m[1],m[2]-.04),tz(6.6)+.03,(0,-1),.075); mb.beam((yx-.42-.3,TY,tz(6.6)-.0),(yx-.42+.45,TY,tz(6.6)),.26,.03,'hinoki',.004); [mb.box((yx-.36,TY+s*.13,tz(6.6)+.09),(.82,.026,.2),'wood_grey',.005) for s in(-1,1)]; mb.box((yx+.05,TY,tz(6.6)+.09),(.026,.26,.2),'wood_grey',.005)
    for s in(-1,1): mb.beam((yx+1.35+.0,yy-.4+s*.2,-.05),(yx+1.0,yy-.4+s*.2,2.45),.05,.075,'wood_grey',.008,up=(1,0,0))      # 梯子
    for k in range(8): q=(k+.6)/8; mb.beam((yx+1.35-.35*q,yy-.64,-.05+2.5*q),(yx+1.35-.35*q,yy-.16,-.05+2.5*q),.045,.035,'wood_grey',.006)
    lantern_box(mb,(yx-.95,yy-1.3,1.25),.22,.32,hang=1.7); mb.box((yx-.95,yy-1.15,1.72),(.05,.5,.05),'wood_black',.006); LIGHTS.append(dict(name='yagura_hang',frame=FR,p=[yx-.95,yy-1.3,1.4],kind='hanging',size=.22))
    # 前緣欄杆與木階梯
    YF=-3.95; XL,XR,XS=-5.0,7.4,(5.6,6.9); rail=MB(43)
    def run(x0,x1,y0,y1):
        L=math.hypot(x1-x0,y1-y0); n=max(1,round(L/1.45)); P=[(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n) for i in range(n+1)]
        for x,y in P: rail.beam((x,y,-.3),(x+r.uniform(-.008,.008),y+r.uniform(-.008,.008),.98),.105,.105,'wood_black',.012,up=(0,1,0),warp=.004); rail.box((x,y,.995),(.15,.15,.03),'wood_black',.008)
        for z,w,h in((.86,.075,.085),(.52,.045,.07),(.2,.045,.07)): rail.beam((x0,y0,z),(x1,y1,z),w,h,'wood_grey',.01,warp=.008,seg=.5)
    run(XL,XS[0]-.1,YF,YF); run(XS[1]+.1,XR,YF,YF); run(XL,XL,YF,3.0)
    N=19; ri=.187; tr=.285
    for i in range(N): z=-ri*(i+1)+.02; y=YF-.12-tr*(i+.5); mb.beam((XS[0]-.02,y,z),(XS[1]+.02,y,z+r.uniform(-.004,.004)),tr+.03,.05,'wood_grey',.01,warp=.004); mb.box(((XS[0]+XS[1])/2,y+tr*.42,z-.105),(XS[1]-XS[0]-.02,.022,ri-.05),'wood_dark',.004)
    for x in(XS[0]-.03,XS[1]+.03):
        A=Vector((x,YF+.05,-.12)); B=Vector((x,YF-.12-tr*N,-.12-ri*N)); mb.beam(A,B,.07,.3,'wood_black',.012,warp=.004); 
        for i in range(6): q=i/5; p=A.lerp(B,q); rail.beam((p.x,p.y,p.z-.25),(p.x,p.y,p.z+1.0),.09,.09,'wood_black',.01,up=(0,1,0),warp=.003)
        for o,w,h in((.92,.07,.08),(.55,.045,.065)): rail.beam(A+Vector((0,.05,o)),B+Vector((0,-.1,o)),w,h,'wood_grey',.01,warp=.006)
        for i in(1,3): p=A.lerp(B,i/5+.1); mb.beam((x,p.y,p.z-3.),(x,p.y,p.z),.11,.11,'wood_black',.01,up=(0,1,0))
    # 小物
    z=.152; bucket(mb,(-.95,-.75,z)); bucket(mb,(.62,-.6,z),.12,.18,handle=True,rot=1.); stool(mb,(.55,-2.85,z),.5); towels(mb,(.55,-2.85,z+.25),.5,2); geta(mb,(-2.7,-2.75,z),.3); geta(mb,(-2.35,-2.8,z),.1,'wood_dark','fabric_navy'); sake(mb,(-1.0,-2.75,z),.3); towels(mb,(2.0,-2.4,z),1.5,3); bucket(mb,(2.05,-2.95,z),.118,.12)
    stool(mb,(3.05,-2.62,.05),.2); bucket(mb,(2.75,-2.35,.05)); geta(mb,(3.5,-2.78,.05),.1); towels(mb,(3.05,-2.62,.30),.2,2)
    lantern_box(mb,(-2.75,-.55,z+.1),.24,.42,legs=.1); LIGHTS.append(dict(name='tsubo_andon',frame=FR,p=[-2.75,-.55,round(z+.29,3)],kind='andon',size=.24))
    checkmb(mb,'terrace'); checkmb(rail,'trail'); mb.build('terrace'); snow_on(rail.build('rail'),T=.055,R=.045,res=.028,seed=4)
    # 階梯與水槽橫木上的雪
    sm=MB(6)
    for i in range(N):
        z=-ri*(i+1)+.046; y=YF-.12-tr*(i+.5)
        def f(u,v,z=z,y=y,i=i): x=XS[0]+.03+(XS[1]-XS[0]-.06)*u; e=abs(u-.5)*2; h=(.012+.055*max(0,(e-.45)/.55)**.8)*min(1,(1-abs(v-.5)*2)/.25)**.5*min(1,(1-e)/.04+.15)+.008*noise.noise(Vector((x*6,v*3,i))); return (x,y+(v-.5)*(tr-.03),z-.004+h-(.012 if noise.noise(Vector((x*4,v*2,i*3)))>.18 and e<.5 else 0))
        sm.grid(f,30,6,'snow',(1.3,.28))
    sm.build('stepsnow')
    # 石垣：掃描石分層砌，向內倒（反り），後有襯背
    bk=MB(8)
    for (xa,ya),(xb,yb),n_ in(((XL-.1,YF-.0),(XR,YF),(0,-1)),((XL-.1,YF),(XL-.1,3.4),(-1,0))):
        L=math.hypot(xb-xa,yb-ya); d=((xb-xa)/L,(yb-ya)/L); front=n_[1]!=0; bat=lambda z:.42*(-z/3.8)**1.35
        bk.grid(lambda u,v:(xa+d[0]*u*L+n_[0]*(bat(-3.9*v)-.02),ya+d[1]*u*L+n_[1]*(bat(-3.9*v)-.02),-.02-3.9*v),40,20,'stone_face',(L,3.9),flip=not front)
        z=-3.95; row=0
        while z<-.1:
            h=rr.uniform(.4,.56)*(1.12 if row<2 else .95); h=min(h,.02-z+.03) if z+h>-.12 else h; s=rr.uniform(-.3,0)
            while s<L:
                w=rr.uniform(.45,.95) if front else rr.uniform(.6,1.1); zc=min(-.02,z+h/2); o=bat(zc); p=(xa+d[0]*(s+w/2)+n_[0]*(o-.08),ya+d[1]*(s+w/2)+n_[1]*(o-.08))
                scan(rr.choice([1,2,3,8,9,10,11,12,13,14,15,16,17]),(w*1.12,rr.uniform(.42,.6),h*1.2),(p[0],p[1],z-.03+rr.uniform(-.03,.03)),(0 if front else math.pi/2)+rr.choice([0,math.pi])+rr.uniform(-.08,.08),'stone_dark',2 if front and z>-1.0 else 3,flip=rr.random()<.5,cull=((*n_,0),n_[0]*p[0]+n_[1]*p[1]+.0)); s+=w
            z+=h*.93; row+=1
    # 天端石
    s=0
    while s<XR-XL: w=rr.uniform(.45,.9); scan(rr.choice([8,9,13,14,15,16]),(w*1.1,.5,.3),(XL+s+w/2,YF-.02,-.22),rr.uniform(-.1,.1),'stone_dark',2,flip=rr.random()<.5) if not(XS[0]-.2<XL+s+w/2<XS[1]+.2) else None; s+=w
    bk.build('bk')
    # 甕周圍的石、赤湯外圍石
    n0=set(bpy.context.scene.objects)
    for x,y,*_ in JAR:
        for i in range(28):
            a=rr.uniform(0,6.283); w=rr.choice([rr.uniform(.04,.08),rr.uniform(.07,.14)]); q=rr.uniform(.645,.775-w*.3); scan(rr.choice([3,13,14,16,20,21,22,23,24,25]),(w,w*.78,w*.62),(x+math.cos(a)*q,y+math.sin(a)*q,.07+rr.uniform(0,.02)),rr.uniform(0,6),rr.choice(['stone_wet','stone_wet','stone_dark']),3,flip=rr.random()<.5)
    t=TI[2]
    def arc(tt,off):
        A=np.linspace(0,2*math.pi,721); P=np.array([pt(tt,q,off) for q in A]); return A,P,np.r_[0,np.cumsum(np.hypot(*(P[1:]-P[:-1]).T))]
    def masonry(rr,off,skip,scan):   # 上兩層的石砌：沿弧長一顆接一顆，沉積從縫隙與口緣流下來
        for n,tt in enumerate(TI[:2]):      # 上兩層的石砌：沿弧長一顆接一顆，沉積從縫隙與口緣流下來
            low=TI[n+1]['f']; H=tt['z']-low; A,P,L=arc(tt,off); C0=np.array(tt['c']); lipxy=np.array(pt(tt,-math.pi/2+(.25 if n==0 else -.2),.2)); rows=2
            for row in range(rows):
                q=rr.uniform(0,.15)
                while q<L[-1]-.1:
                    w=rr.uniform(.27,.46); j=min(720,int(np.searchsorted(L,q+w/2))); c=P[j]; q+=w*.9; t_=P[min(j+3,720)]-P[max(j-3,0)]; nn=np.array([t_[1],-t_[0]]); nn/=np.linalg.norm(nn); h=H/rows*rr.uniform(1.0,1.16)
                    if skip and c[1]>tt['c'][1]+tt['b']*.55: continue
                    if row==1 and np.hypot(*(c-lipxy))<.36: continue
                    g=c-nn*(.035*row+rr.uniform(0,.03)); scan(rr.choice([1,2,8,9,12,14,15,16,3]),(w*1.12,.30,h),(g[0],g[1],low-.02+row*H/rows*.92),math.atan2(t_[1],t_[0])+rr.choice([0,math.pi])+rr.uniform(-.1,.1),rr.choice(['stone_rust','stone_rust','stone_dark','stone_rust','stone_dark']),2,flip=rr.random()<.5,cull=((nn[0],nn[1],0),float(nn@g)-.02))
    masonry(rr,.20,True,lambda *a,**k:None)   # 只推進亂數，讓高台其他石頭維持原樣
    r3=random.Random(77); masonry(r3,.235,False,scan)   # 四面都砌石
    for n,tt in enumerate(TI):      # 壓在池緣上的石頭：把池緣打斷，不是一整圈同樣的管子
        lp=-math.pi/2+(.25 if n==0 else -.2); a=r3.uniform(0,.5); per=(tt['a']+tt['b'])/2
        while a<6.1:
            da=abs((a-lp+math.pi)%(2*math.pi)-math.pi)*per
            if n==2 or da>.42:
                for k in range(r3.choice([1,2,3]) if r3.random()<.62 else 0):   # 小石頭只跟著大石頭出現，不零散擺放
                    w=(r3.uniform(.32,.50) if n<2 else r3.uniform(.20,.30)) if k==0 else r3.uniform(.08,.17); aa=a+(k*.21+(.08 if k else 0))/per; x,y=pt(tt,aa,r3.uniform(.10,.17)); x2,y2=pt(tt,aa+.05,.13); x1,y1=pt(tt,aa-.05,.13)
                    if n==2 and min(math.hypot(x-5.8,y+2.7),math.hypot(x-2.4,y-1.6))<.80: continue   # 不要擋住池邊兩盞燈籠
                    scan(r3.choice([1,2,8,9,12,14,15,16,3]),(w*1.15,w*r3.uniform(.7,.9),w*r3.uniform(.5,.75)),(x,y,tt['z']-w*.30+(.018 if w<.18 else 0)),math.atan2(y2-y1,x2-x1)+r3.uniform(-.35,.35),r3.choice(['stone_dark','stone_rust','stone_rust','stone_rust']),2,flip=r3.random()<.5)
            a+=r3.uniform(.75,1.7)/per
    for a in np.arange(.1,6.28,.20): w=r3.uniform(.26,.44); x,y=pt(t,a,.215+r3.uniform(-.02,.03)); scan(r3.choice([1,2,8,9,12,14,15,16]),(w*1.1,.30,r3.uniform(.22,.30)),(x,y,.155+r3.uniform(-.03,.03)),math.atan2(y-t['c'][1],x-t['c'][0])+math.pi/2+r3.uniform(-.1,.1),r3.choice(['stone_dark','stone_rust','stone_rust']),2,flip=r3.random()<.5,cull=((math.cos(a),math.sin(a),0),math.cos(a)*x+math.sin(a)*y-.03))   # 最下層池壁的上排石
    for a in np.arange(0,6.28,.235): w=rr.uniform(.34,.66); x,y=pt(t,a,.27+rr.uniform(-.03,.06)); scan(rr.choice([1,2,8,9,12,13,14,15,16]),(w,w*.66,rr.uniform(.42,.6)),(x,y,-.12),math.atan2(y-t['c'][1],x-t['c'][0])+math.pi/2,rr.choice(['stone_dark','stone_rust']),2,flip=rr.random()<.5,cull=((math.cos(a),math.sin(a),0),math.cos(a)*x+math.sin(a)*y-.12))
    scan(14,(.9,.55,.3),(3.7,-2.72,-.07),0.2,'stone_dark',0); scan(16,(.75,.5,.28),(4.7,-2.8,-.08),-.1,'stone_dark',0)
    out=[(-3.6,-1.0,.8),(-3.7,-2.4,.55),(-3.5,.6,.95),(2.75,.3,.6),(6.9,-1.6,.8),(7.0,-.4,.55),(3.0,2.4,1.0),(.2,2.6,.8),(-1.2,2.2,.6),(5.2,4.6,1.1),(8.9,2.4,.8),(8.7,4.6,.95),(-2.3,3.4,1.1),(-4.2,1.6,.6)]
    n1=set(bpy.context.scene.objects); scans(rr,[(x,y,-.22*w-.30,w,w*.75,w*.72+.25) for x,y,w in out],['stone_dark'],2); snow_on([o for o in bpy.context.scene.objects if o not in n1],T=.14,R=.14,res=.03,seed=9)
    falls=[q for q in SPOUTS if q['name'].startswith('akayu')]
    def wet(m,P):
        x,y,z=P.T; n=vnoise(P,2.6,1)*.6+vnoise(P,8.,2)*.4
        if m=='hinoki':
            d=np.min([np.hypot(x-j[0],y-j[1]) for j in JAR],0); w=np.where((z<.2)&(d<2.6),sstep(1.28,.98,d+.30*n),0.); return np.where((z>.8)&(np.abs(y-TY)<.2),.85,w)
        if not m.startswith(('scan_','stone_')): return None
        w=np.zeros(len(P))
        for q in(1,2,3): b=BATHS[f'akayu{q}']; d=sdist(P[:,:2],b['shape']); w=np.maximum(w,sstep(.30,.10,d)*sstep(.065+.04*n,.0+.04*n,z-b['z'])*(z>b['z']-.16))   # 只有池緣那一圈
        for q in falls: d=np.hypot(x-q['from'][0]-q['dir'][0]*.18,y-q['from'][1]-q['dir'][1]*.18); w=np.maximum(w,sstep(.55,.25,d+.18*n)*(z<q['from'][2]+.05))
        return w
    finish('terrace',wet)

def shots(name):
    W=(1,.58,.26); S={
     'bridge':[('bridge',(-3.6,-5.2,1.9),(.2,0,.2),40,[((-3.8,-1.6,1.3),60,W,.06),((3.7,-1.5,1.3),60,W,.06),((0,-3,2.5),30,W,.2)]),('bridge_close',(-1.7,-2.5,1.25),(.1,.1,.4),42,[((-2.4,-1.6,1.4),25,W,.06),((2,-2,1.5),30,W,.06)])],
     'hinoki':[('hinoki',(-4.6,-4.3,2.3),(.1,.1,1.15),30,[((0,-1.3,1.88),22,W,.1),((-2.1,1.45,.66),10,W,.08),((-6,-3,3),60,W,.4)]),('hinoki_close',(-2.0,-1.75,1.55),(.5,.4,.62),30,[((0,-1.3,1.88),22,W,.1),((-2.1,1.45,.66),10,W,.08),((-4,-3,2.4),30,W,.3)])],
     'ashiyu':[('ashiyu',(-3.6,-4.4,2.0),(0,0,1.15),30,[((0,0,1.78),25,W,.1),((-5,-3,2.5),70,W,.4)]),('ashiyu_close',(-1.9,-1.5,1.5),(.3,.2,.6),32,[((0,0,1.78),25,W,.1),((-3,-3,2),30,W,.3)])],
     'terrace':[('terrace',(1.2,-9.5,4.2),(2.2,-.5,.5),28,[((-2.75,-.55,.44),14,W,.08),((-.7,-3.4,1),20,W,.08),((3.0,-3.2,1.2),40,W,.1),((6.2,2.2,1.4),40,W,.1),((5.8,-2.9,1.4),40,W,.1),((1,-9,1),150,W,.5)]),('tsubo_close',(-2.6,-4.0,1.65),(-.4,-1.5,.35),36,[((-2.75,-.55,.44),14,W,.08),((-.7,-3.4,1),20,W,.08),((1.3,-3,1.2),16,W,.1)]),('akayu_close',(3.0,-3.9,1.9),(4.7,-.5,.6),34,[((3.0,-3.2,1.2),20,W,.1),((5.8,-2.9,1.4),25,W,.1),((6.2,2.2,1.4),30,W,.1)]),('yagura',(3.2,-1.6,2.2),(7.1,3.4,1.7),34,[((6.25,2.3,1.4),25,W,.1),((5.8,-2.9,1.4),60,W,.1),((4,1,3),40,W,.3)])],
    }
    tmp=[]
    for b in BATHS.values():      # 預覽水面
        q=b['shape']; P=[(q['x0'],q['y0']),(q['x1'],q['y0']),(q['x1'],q['y1']),(q['x0'],q['y1'])] if b['type']=='rect' else ([(q['c'][0]+q['r']*math.cos(t),q['c'][1]+q['r']*math.sin(t)) for t in np.linspace(0,6.283,64)[:-1]] if b['type']=='circle' else q)
        me=bpy.data.meshes.new('w'); me.from_pydata([(*p[:2],b['z']) for p in P],[],[tuple(range(len(P)))]); m=bpy.data.materials.new('_w'); m.use_nodes=True; n=m.node_tree.nodes['Principled BSDF']; k={'circle':((.62,.72,.76,1),.97),'poly':((.32,.09,.035,1),.72),'rect':((.05,.06,.05,1),.18)}[b['type']]; n.inputs['Base Color'].default_value=k[0]; n.inputs['Alpha'].default_value=k[1]; n.inputs['Roughness'].default_value=.05; me.materials.append(m); o=bpy.data.objects.new('w',me); bpy.context.scene.collection.objects.link(o); tmp.append(o)
    for n,c,t,l,li in S.get(name,[]): preview(f'shots/models/onsen_{n}.jpg',c,t,lens=l,res=(1000,720),samples=32,lights=li,exposure=1.,ground=None if name=='bridge' else (0. if name!='terrace' else -3.6))
    for o in tmp: bpy.data.objects.remove(o)
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if not x.startswith('-')] or ['bridge']
    for n in a:
        t=time.time(); BATHS.clear(); SPOUTS.clear(); LIGHTS.clear(); globals()[n](); save_data() if n!='bridge' else None; print(n,round(time.time()-t,1),'s')
        if '--shot' in sys.argv: shots(n)
