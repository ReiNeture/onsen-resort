"""庭園/燈籠/植物專用小工具（建立在 onsen.py 之上）"""
from onsen import *
def join_mats(objs):
    """同材質合併成一個物件，減少 draw call。"""
    by={}
    for o in objs:
        if o is None: continue
        by.setdefault(o.data.materials[0].name,[]).append(o)
    out=[]
    for m,l in by.items():
        level_col(l)
        if len(l)>1:
            bpy.ops.object.select_all(action='DESELECT')
            for o in l: o.select_set(True); (o.data.uv_layers.active or o.data.uv_layers.new(name='UVMap')).name='UVMap'
            bpy.context.view_layer.objects.active=l[0]; bpy.ops.object.join()
        out.append(l[0])
    return out
def tris(objs): return sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in objs)
def finish(name,objs):
    objs=join_mats(objs); print('TRIS',name,tris(objs)); export(name,objs); return objs
def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for me in list(bpy.data.meshes): bpy.data.meshes.remove(me)
def paper(mb,c,n,w,h,cu=3,cv=4,sag=.0018,wr=.0006,nu=30,nv=40,seed=0,dbl=.0008):
    """一片和紙：c=下緣中心，n=朝外法線。格子之間微微內凹，加細皺褶。UV 0~1（u 橫 v 上）。"""
    c=Vector(c); n=Vector(n).normalized(); up=Vector((0,0,1)); r=up.cross(n).normalized(); off=Vector((seed*7.3+1,seed*3.1,seed*1.7))
    def fn(u,v):
        a=abs(math.sin(math.pi*u*cu))**.6*abs(math.sin(math.pi*v*cv))**.6
        q=Vector((u*w*14,v*h*14,0))+off; k=(1-abs(noise.noise(q*1.3)))**6*wr*2.2+noise.noise(q*3)*wr*.5
        return c+r*((u-.5)*w)+up*(v*h)+n*(-sag*a*(1+.5*noise.noise(q*.4))+k*a)
    mb.grid(fn,nu,nv,'washi',(1,1),double=dbl)
def candle(mb,z,h=.06,stand=.07,r=.0125):
    """鐵燭台+蠟燭+火焰；z=台面。回傳火焰中心高度。"""
    mb.lathe((0,0,z),[(0,.0),(.034,.0),(.036,.002),(.036,.007),(.034,.0075),(.032,.004),(.006,.004),(.004,.008),(.0035,stand-.006),(.006,stand-.004),(.019,stand-.002),(.021,stand+.003),(.0195,stand+.003),(.018,stand),(0,stand)],'iron',48)
    b=z+stand; mb.lathe((0,0,b),[(r*1.05,0),(r*1.04,h*.3),(r,h*.8),(r*1.03,h*.95),(r*.96,h),(r*.72,h-.0012),(r*.4,h-.0035),(0,h-.004)],'plaster_white',44,wob=.05)
    for k in range(3):
        a=mb.r.random()*6.28; l=h*mb.r.uniform(.25,.6); mb.tube([(math.cos(a)*r,math.sin(a)*r,b+h*.97-l*t) for t in(0,.3,.7,1)],[.0012,.0016,.002,.0012],'plaster_white',8)
    f=b+h; mb.tube([(0,0,f-.005),(.0004,0,f+.002),(.0012,0,f+.006)],.0008,'charcoal',8)
    mb.lathe((.0006,0,f+.0015),[(0,0),(.0022,.0015),(.0042,.006),(.0046,.010),(.0036,.017),(.0019,.024),(.0006,.030),(0,.032)],'flame',40)
    return f+.013
def snowcap(objs,T,R,res,sink=.0015,tuck=1.2,**k):
    """snow_on + 把雪緣往內收並接到承雪面，雪不會浮在空中。"""
    sn=snow_on(objs,T=T,R=R,res=res,**k)
    if sn is None: return None
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); V=[];F=[]
    for o in objs:
        me=o.evaluated_get(dg).to_mesh(); b=len(V); V+=[o.matrix_world@v.co for v in me.vertices]; F+=[tuple(i+b for i in p.vertices) for p in me.polygons]
    bvh=BVHTree.FromPolygons(V,F); me=sn.data; bm=bmesh.new(); bm.from_mesh(me)
    bd=[e for e in bm.edges if e.is_boundary]; bv={v for e in bd for v in e.verts}; inn={}
    for v in bv:
        # 往內方向：離開邊界兩步的平均
        s1=[e.other_vert(v) for e in v.link_edges if not e.is_boundary]; s2=[e.other_vert(w) for w in s1 for e in w.link_edges if e.other_vert(w) not in bv]
        s2=[w for w in s2 if w is not v] or s1; d=(sum((w.co for w in s2),Vector())/len(s2)-v.co) if s2 else Vector(); d.z=0; inn[v]=d.normalized() if d.length>0 else d
    r=bmesh.ops.extrude_edge_only(bm,edges=bd); nv=[g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)]
    for v in nv:
        src=[e.other_vert(v) for e in v.link_edges if e.other_vert(v) in inn]; d=inn[src[0]] if src else Vector(); z=v.co.z; ok=False
        for m in(tuck,tuck*2,tuck*3.5):
            p=v.co+d*res*m; h=bvh.ray_cast(Vector((p.x,p.y,z+T*1.5)),Vector((0,0,-1)))
            if h[0] is not None and abs(h[0].z-z)<T*1.6: v.co=Vector((p.x,p.y,h[0].z-sink)); ok=True; break
        if not ok: v.co+=d*res*2; v.co.z-=T*.35
    bm.normal_update(); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); return sn
def washi_preview(st=1.6):
    """預覽用：和紙中心亮邊緣暗。"""
    m=mat('washi'); nt=m.node_tree; N=nt.nodes; L=nt.links.new; b=N.get('Principled BSDF'); uv=N.new('ShaderNodeUVMap'); s=N.new('ShaderNodeSeparateXYZ'); L(uv.outputs[0],s.inputs[0])
    d=N.new('ShaderNodeVectorMath'); d.operation='DISTANCE'; d.inputs[1].default_value=(.5,.47,0); L(uv.outputs[0],d.inputs[0]); mr=N.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs[1].default_value=0; mr.inputs[2].default_value=.72; mr.inputs[3].default_value=st; mr.inputs[4].default_value=st*.16; L(d.outputs['Value'],mr.inputs[0]); L(mr.outputs[0],b.inputs['Emission Strength'])
    b.inputs['Emission Color'].default_value=(1,.42,.12,1)
# --- 面的繞向與法線一致（beam 的繞向與法線相反會變黑/被剔除）
_old_build=MB.build
def _build(s,name):
    fl=0;tot=0
    for m,b in s.d.items():
        V=np.asarray(b['v'],float); N=np.asarray(b['n'],float); F=b['f']; tot+=len(F)
        a=np.array([f[0] for f in F]); c=np.array([f[1] for f in F]); d=np.array([f[2] for f in F]); e=np.array([f[-1] for f in F])
        g=np.cross(V[d]-V[a],V[e]-V[c]) ; tri=np.array([len(f)==3 for f in F]); g[tri]=np.cross(V[c]-V[a],V[d]-V[a])[tri]
        nn=N[a]+N[c]+N[d]+N[e]; bad=(g*nn).sum(1)<0; fl+=int(bad.sum()); b['f']=[f[::-1] if q else f for f,q in zip(F,bad)]
    s.flips=(fl,tot); return _old_build(s,name)
MB.build=_build
def snow2(objs,T=.05,R=.05,res=.01,nmin=.4,jump=None,seed=0,vox=None,smooth=6,inflate=None,lump=.3,lump_size=None,edge_noise=.22,maxtris=None,sink=None,zmax=None,bounds=None,mask=None,prof=None):
    """封閉式積雪：承雪高度場 → 實心雪塊 → voxel 融合 → 平滑 → 外脹（自然外垂、圓潤、與承雪面密合）。"""
    from scipy import ndimage as nd
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); V=[];F=[]
    for o in objs:
        me=o.evaluated_get(dg).to_mesh(); b=len(V); V+=[o.matrix_world@v.co for v in me.vertices]; F+=[tuple(i+b for i in p.vertices) for p in me.polygons]
    bvh=BVHTree.FromPolygons(V,F); a=np.array([v[:] for v in V]); lo,hi=a.min(0),a.max(0)
    if bounds: lo[:2]=np.maximum(lo[:2],bounds[0]); hi[:2]=np.minimum(hi[:2],bounds[1])
    xs=np.arange(lo[0]-res*4,hi[0]+res*4,res); ys=np.arange(lo[1]-res*4,hi[1]+res*4,res); H=np.full((len(ys),len(xs)),np.nan); dn=Vector((0,0,-1)); zt=(zmax if zmax is not None else hi[2]+1)
    for j,y in enumerate(ys):
        for i,x in enumerate(xs):
            h=bvh.ray_cast(Vector((x,y,zt)),dn)
            if h[0] is not None and abs(h[1].z)>nmin and (mask is None or mask(h[0],h[1])): H[j,i]=h[0].z
    Hm=nd.median_filter(np.where(np.isnan(H),-1e3,H),3); fx=(Hm>-900)&(np.isnan(H)|(H<Hm-max(res,.012))); H=np.where(fx,Hm,H)   # 補板縫打穿的細洞
    ok=~np.isnan(H); rng=np.random.default_rng(seed); J=jump or max(res*2.5,T*1.1)
    Hf=np.where(ok,H,-1e3); ok&=(nd.maximum_filter(Hf,3)-Hf)<=J
    ls=(lump_size or R*1.6)/res; nz=nd.gaussian_filter(rng.standard_normal(H.shape),max(1.2,ls)); nz/=max(1e-9,np.abs(nz).max()); n2=nd.gaussian_filter(rng.standard_normal(H.shape),max(1,ls*.35)); n2/=max(1e-9,np.abs(n2).max())
    ok&=(nd.gaussian_filter(ok.astype(float),1.1)+edge_noise*(nz*.6+n2*.6)*.8)>.36
    lab,k=nd.label(ok)
    if k:
        sz=nd.sum(ok,lab,range(1,k+1))
        for i,q in enumerate(sz):
            if q<10: ok[lab==i+1]=False
    if not ok.any(): return None
    d=nd.distance_transform_edt(ok)*res; t=np.clip(d/R,0,1); th=T*np.sqrt(np.maximum(0,1-(1-t)**2))*(1+lump*nz+lump*.35*n2)
    w=ok.astype(float); Z=np.where(ok,np.nan_to_num(H),0); sg=max(1.,min(T*.6,R*.6)/res); Zs=nd.gaussian_filter(Z*w,sg)/np.maximum(nd.gaussian_filter(w,sg),1e-6)
    if prof is not None: X_,Y_=np.meshgrid(xs,ys); th=th*np.clip(prof(X_,Y_,nz,n2),.12,None)      # 厚薄分佈
    top=np.maximum(Z+th*.55,Zs*t+Z*(1-t)+th); bot=Z-(sink if sink is not None else res*.6); idx=-np.ones(H.shape,int); verts=[]; js,is_=np.nonzero(ok)
    n=len(js); idx[js,is_]=np.arange(n); verts=[(xs[i],ys[j],top[j,i]) for j,i in zip(js,is_)]+[(xs[i],ys[j],bot[j,i]) for j,i in zip(js,is_)]
    faces=[]; ed={}
    for j,i in zip(js,is_):
        q=(idx[j,i],idx[j,i+1],idx[j+1,i+1],idx[j+1,i])
        if min(q)<0: continue
        faces.append(q); faces.append(tuple(k+n for k in q[::-1]))
        for k in range(4): ed[(q[k],q[(k+1)%4])]=1
    for (p,q) in list(ed):
        if (q,p) not in ed: faces.append((q,p,p+n,q+n))
    me=bpy.data.meshes.new('snow'); me.from_pydata(verts,[],faces); me.materials.append(mat('snow')); o=bpy.data.objects.new('snow',me); bpy.context.scene.collection.objects.link(o)
    m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox or res*.9; m.use_smooth_shade=True; s=o.modifiers.new('s','SMOOTH'); s.factor=.5; s.iterations=smooth
    if (inflate if inflate is not None else res*.8): q=o.modifiers.new('d','DISPLACE'); q.strength=inflate if inflate is not None else res*.8; q.mid_level=0
    return bake_mods(o,maxtris)
def bake_mods(o,maxtris=None):
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me; t=sum(len(p.vertices)-2 for p in me.polygons)
    if maxtris and t>maxtris:
        d=o.modifiers.new('d','DECIMATE'); d.ratio=maxtris/t; dg=bpy.context.evaluated_depsgraph_get(); dg.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); box_uv(o); return o
# --- 石材：多個方塊/實體 → voxel 融合 → 鑿痕、缺角
def solid(boxes=(),grids=(),name='s'):
    """boxes=[(center,size,rotz)]；grids=[(fn_top,fn_bot,nu,nv)] 參數實體。回傳單一物件（未融合）。"""
    bm=bmesh.new()
    for c,s,rz in boxes:
        M=Matrix.Translation(c)@Matrix.Rotation(rz,4,'Z')@Matrix.Diagonal((*s,1)); bmesh.ops.create_cube(bm,size=1,matrix=M)
    for ft,fb,nu,nv in grids:
        A=[[bm.verts.new(ft(i/nu,j/nv)) for i in range(nu+1)] for j in range(nv+1)]; B=[[bm.verts.new(fb(i/nu,j/nv)) for i in range(nu+1)] for j in range(nv+1)]
        for j in range(nv):
            for i in range(nu): bm.faces.new((A[j][i],A[j][i+1],A[j+1][i+1],A[j+1][i])); bm.faces.new((B[j][i],B[j+1][i],B[j+1][i+1],B[j][i+1]))
        for i in range(nu): bm.faces.new((A[0][i+1],A[0][i],B[0][i],B[0][i+1])); bm.faces.new((A[nv][i],A[nv][i+1],B[nv][i+1],B[nv][i]))
        for j in range(nv): bm.faces.new((A[j][0],A[j+1][0],B[j+1][0],B[j][0])); bm.faces.new((A[j+1][nu],A[j][nu],B[j][nu],B[j+1][nu]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def stone(o,vox=.006,smooth=2,chisel=.0011,big=.0028,bites=(),m='stone_cut',seed=0,maxtris=None,pits=.0018):
    """融合+平滑+缺角(bites=[(center,radius)])+大起伏+鑿痕+氣孔。"""
    r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=vox; s=o.modifiers.new('s','SMOOTH'); s.factor=.5; s.iterations=smooth; bake_mods(o)
    me=o.data; off=Vector((seed*5.1,seed*2.3,seed*7.7)); B=[(Vector(c),r_) for c,r_ in bites]
    for v in me.vertices:
        p=v.co; n=v.normal.copy(); q=p+off
        for c,r_ in B:
            d=p-c; l=d.length; rr=r_*(1+.35*noise.noise(q*23))
            if l<rr: p=c+d*(rr/max(l,1e-5)); 
        ch=noise.noise(Vector((q.x*70+q.z*30,q.y*70,q.z*46))); pt=max(0,noise.noise(q*95)-.28)
        v.co=p+n*(noise.noise(q*7)*big+noise.noise(q*19)*big*.5+(abs(ch)-.3)*chisel*1.6-pt*pits*2.2)
    me.update(); me.materials.clear(); me.materials.append(mat(m)); return bake_mods(o,maxtris) if maxtris else (box_uv(o) or me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)) or o)
def mesh_np(name,V,F,m,smooth=True,UV=None):
    V=np.asarray(V,np.float32); F=np.asarray(F,np.int32); me=bpy.data.meshes.new(name); k=F.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype=np.int32)); me.update(calc_edges=True)
    me.polygons.foreach_set('use_smooth',[smooth]*len(F)); uv=me.uv_layers.new(name='UVMap')
    if UV is not None: uv.data.foreach_set('uv',np.asarray(UV,np.float32)[F.ravel()].ravel())
    me.materials.append(mat(m)); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def needles(name,P,D,L,W,m='leaf_dark',rng=None,bend=.0):
    """P=起點 D=方向 L=長 W=寬：三稜細針（4 頂點 3 面），從任何方向都看得到。"""
    rng=rng or np.random.default_rng(1); P=np.asarray(P,float); D=np.asarray(D,float); D=D/(np.linalg.norm(D,axis=1,keepdims=True)+1e-9); n=len(P); a=rng.standard_normal((n,3)); a-=D*(a*D).sum(1,keepdims=True); a/=np.linalg.norm(a,axis=1,keepdims=True)+1e-9; b=np.cross(D,a); L=np.broadcast_to(L,(n,)); W=np.broadcast_to(W,(n,))
    V=np.empty((n,4,3))
    for k in range(3): th=2*math.pi*k/3; V[:,k]=P+(a*math.cos(th)+b*math.sin(th))*W[:,None]*.5
    V[:,3]=P+D*L[:,None]-np.array([0,0,1.])*(bend*L)[:,None]; o=np.arange(n)[:,None]*4
    F=np.concatenate([o+np.array([[k,(k+1)%3,3]]) for k in range(3)]); uv=np.tile(np.array([[0,0],[.3,0],[.6,0],[.3,1]]),(n,1)); return mesh_np(name,V.reshape(-1,3),F,m,True,uv)
_cards=None
def cards(sp,P,D,N,L,K,droop=.12,fold=.18,tone=None,rows=2,cols=2,out=None,snow=None,T=.05,sg=4):
    """枝葉卡片（貼圖見 pack_leaves.py）。P=枝條基部 D=枝向 N=卡片朝上的面 L=長 K=第幾張小枝圖；fold=兩側下折、droop=末端下垂（皆為長度比例）。
    out=樹冠中心，給了就把法線往外撐開，整叢受光才像一團枝葉而不是一片片紙。snow=要積雪的卡片（布林）：同一張小枝的積雪輪廓，依高度格微微隆起，T=最大厚度/長。回傳 [葉, 雪]。"""
    global _cards
    if _cards is None: _cards=json.load(open(ROOT+'/tools/leafcards.json'))
    C=_cards[sp]; P,D,N=[np.asarray(q,float).reshape(-1,3) for q in(P,D,N)]; n=len(P); L=np.broadcast_to(L,(n,)).astype(float); K=np.asarray(K,int); D=D/(np.linalg.norm(D,axis=1,keepdims=True)+1e-9); X=np.cross(D,N); X/=np.linalg.norm(X,axis=1,keepdims=True)+1e-9; N=np.cross(X,D)
    asp,base,R,G=[np.array([c[k] for c in C])[K] for k in('asp','base','uv','h')]; tone=np.ones(n) if tone is None else np.asarray(tone,float); res=[]
    def build(ix,nu,nv,name,lift):
        u,v=[q.ravel() for q in np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1))]; i=np.asarray(ix); l=L[i][:,None]; x=(u[None]-base[i][:,None])*asp[i][:,None]*l; y=v[None]*l; dz=-droop*l*v[None]**2; h=np.zeros_like(x)
        if lift:
            g=G[i]; a,b=u*4,v*4; a0,b0=np.minimum(a.astype(int),3),np.minimum(b.astype(int),3); fa,fb=a-a0,b-b0; h=(g[:,b0,a0]*(1-fa)+g[:,b0,a0+1]*fa)*(1-fb)+(g[:,b0+1,a0]*(1-fa)+g[:,b0+1,a0+1]*fa)*fb; h=.006*l**.5+h*T*l
        V=P[i][:,None]+X[i][:,None]*x[...,None]+D[i][:,None]*y[...,None]+N[i][:,None]*(h-fold*np.abs(x))[...,None]; V[...,2]+=dz; m=(nu+1)*(nv+1); q=(np.arange(nv)[:,None]*(nu+1)+np.arange(nu)[None]).ravel(); F=np.stack([q,q+1,q+nu+2,q+nu+1],1); F=(F[None]+(np.arange(len(i))*m)[:,None,None]).reshape(-1,4)
        r=R[i]; U=np.stack([r[:,None,0]+(r[:,None,2]-r[:,None,0])*u[None],r[:,None,1]+(r[:,None,3]-r[:,None,1])*v[None]],-1); o=mesh_np(name,V.reshape(-1,3),F,name,True,U.reshape(-1,2)); return o,V.reshape(-1,3),i
    o,V,i=build(np.arange(n),cols,rows,'leaf_'+sp,0); m=(cols+1)*(rows+1); setcol(o.data,np.concatenate([np.repeat(np.repeat(np.clip(tone,0,1),m)[:,None],3,1),np.ones((n*m,1))],1))
    nn=np.repeat(N*np.sign(N[:,2:]+1e-6),m,0)
    if out is not None: q=V-np.repeat(np.asarray(out,float).reshape(-1,3) if np.ndim(out)>1 else np.tile(out,(n,1)),m,0); q/=np.linalg.norm(q,axis=1,keepdims=True)+1e-9; nn=nn*.45+q*.75+np.array([0,0,.25])
    nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9; o.data.normals_split_custom_set_from_vertices(nn.astype(np.float32)); res.append(o)
    if snow is not None and np.any(snow): res.append(build(np.nonzero(snow)[0],sg,sg,'snow_'+sp,1)[0])
    return res
_ico={}
def ico(sub):
    if sub not in _ico:
        bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1); bm.verts.ensure_lookup_table(); _ico[sub]=(np.array([v.co[:] for v in bm.verts]),np.array([[v.index for v in f.verts] for f in bm.faces])); bm.free()
    return _ico[sub]
def lumps(C,R,vox=.022,smooth=3,A=None,amp=.012,freq=9.,sub=2,maxtris=None,seed=0,m='snow'):
    """一堆橢球雪塊 C(n,3) R(n,3)、A(n,3)=長軸方向(可省) → 融合成一體的積雪。"""
    C=np.asarray(C,float); R=np.asarray(R,float); v,f=ico(sub); n=len(C)
    if A is None: X=np.tile([1.,0,0],(n,1))
    else: X=np.asarray(A,float); X=X/(np.linalg.norm(X,axis=1,keepdims=True)+1e-9)
    Y=np.cross(np.tile([0,0,1.],(n,1)),X); Y/=np.linalg.norm(Y,axis=1,keepdims=True)+1e-9; Z=np.cross(X,Y)
    V=C[:,None]+(v[None,:,0:1]*R[:,None,0:1])*X[:,None]+(v[None,:,1:2]*R[:,None,1:2])*Y[:,None]+(v[None,:,2:3]*R[:,None,2:3])*Z[:,None]
    F=(f[None]+(np.arange(n)*len(v))[:,None,None]).reshape(-1,3); o=mesh_np('snow',V.reshape(-1,3),F,m)
    r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=vox; s=o.modifiers.new('s','SMOOTH'); s.factor=.5; s.iterations=smooth; bake_mods(o)
    if amp:
        me=o.data; off=Vector((seed*3.3,seed*1.9,seed*5.1))
        for w in me.vertices: q=w.co*freq+off; w.co+=w.normal*(noise.noise(q)*amp+noise.noise(q*2.7)*amp*.45)
        me.update()
    return bake_mods(o,maxtris)
# --- 快速雪團：橢球密度場（平滑聯集）→ surface nets。取代很慢的 voxel remesh。
_nz=None
def npnoise(P):
    """平滑雜訊，P(n,3)，單位頻率約 1，值約 -1~1。"""
    global _nz
    from scipy import ndimage as nd
    if _nz is None: a=nd.gaussian_filter(np.random.default_rng(5).standard_normal((48,48,48)),.75,mode='wrap'); _nz=(a/a.std()*.45).astype(np.float32)
    return nd.map_coordinates(_nz,(np.asarray(P).T*1.35)%48,order=1,mode='grid-wrap')
def surfnets(f,iso,org,h):
    f=f-iso; s=f>0; nx,ny,nz=f.shape; c=np.zeros((nx-1,ny-1,nz-1),np.int8)
    for a in(0,1):
        for b in(0,1):
            for d in(0,1): c+=s[a:nx-1+a,b:ny-1+b,d:nz-1+d]
    act=(c>0)&(c<8); I=np.argwhere(act); idx=-np.ones(act.shape,np.int64); idx[act]=np.arange(len(I)); S=np.zeros((len(I),3)); W=np.zeros(len(I)); cs=[(a,b,d) for a in(0,1) for b in(0,1) for d in(0,1)]
    val={k:f[I[:,0]+k[0],I[:,1]+k[1],I[:,2]+k[2]] for k in cs}
    for k in cs:
        for ax in range(3):
            if k[ax]: continue
            k2=list(k); k2[ax]=1; k2=tuple(k2); a,b=val[k],val[k2]; m=(a>0)!=(b>0); t=np.where(m,a/np.where(m,a-b,1),0); p=np.array(k,float)[None]+0; p=np.repeat(p,len(I),0); p[:,ax]+=t; S+=p*m[:,None]; W+=m
    V=(I+S/W[:,None])*h+np.asarray(org); Fs=[]
    for ax in range(3):
        o=[i for i in range(3) if i!=ax]; sl0=[slice(None)]*3; sl1=[slice(None)]*3; sl0[ax]=slice(0,-1); sl1[ax]=slice(1,None); a,b=s[tuple(sl0)],s[tuple(sl1)]; E=np.argwhere(a!=b); ok=np.ones(len(E),bool)
        for q in o: ok&=(E[:,q]>0)&(E[:,q]<f.shape[q]-1)
        E=E[ok]; pos=a[tuple(E.T)]
        def cell(d1,d2): e=E.copy(); e[:,o[0]]-=d1; e[:,o[1]]-=d2; return idx[tuple(e.T)]
        q=np.stack([cell(1,1),cell(0,1),cell(0,0),cell(1,0)],1); fl=pos if ax!=1 else ~pos; q[~fl]=q[~fl][:,::-1]; Fs.append(q)
    return V,np.concatenate(Fs)
def lumps(C,R,vox=.022,smooth=3,A=None,amp=.012,freq=9.,sub=2,maxtris=None,seed=0,m='snow',k=5.,low=1.):   # low<1：下半部壓扁，雪像平貼在枝條上
    C=np.asarray(C,float); R=np.asarray(R,float); n=len(C); X=np.tile([1.,0,0],(n,1)) if A is None else np.asarray(A,float); X=X/(np.linalg.norm(X,axis=1,keepdims=True)+1e-9); Y=np.cross(np.tile([0,0,1.],(n,1)),X); Y/=np.linalg.norm(Y,axis=1,keepdims=True)+1e-9; Z=np.cross(X,Y)
    ext=np.sqrt((X*R[:,:1])**2+(Y*R[:,1:2])**2+(Z*R[:,2:])**2)*1.75; lo=(C-ext).min(0)-vox*2; hi=(C+ext).max(0)+vox*2; sh=np.ceil((hi-lo)/vox).astype(int)+1; f=np.zeros(sh,np.float32)
    a0=np.maximum(0,np.floor((C-ext-lo)/vox).astype(int)); a1=np.minimum(sh,np.ceil((C+ext-lo)/vox).astype(int)+1); ax=[np.arange(q)*vox+l for q,l in zip(sh,lo)]
    for i in range(n):
        s_=tuple(slice(a0[i][q],a1[i][q]) for q in range(3)); x=(ax[0][s_[0]]-C[i][0])[:,None,None]; y=(ax[1][s_[1]]-C[i][1])[None,:,None]; z=(ax[2][s_[2]]-C[i][2])[None,None,:]; d=0
        for e,r in zip((X[i],Y[i]),R[i]): d=d+((x*e[0]+y*e[1]+z*e[2])/r)**2
        zc=x*Z[i][0]+y*Z[i][1]+z*Z[i][2]; d=d+(zc/np.where(zc<0,R[i][2]*low,R[i][2]))**2
        f[s_]+=np.exp(-k*(np.sqrt(d)-1),dtype=np.float32)*(d<3.06)
    V,F=surfnets(np.log(f+1e-6),0.,lo,vox); o=mesh_np('snow',V,F,m)
    if smooth: s=o.modifiers.new('s','SMOOTH'); s.factor=.5; s.iterations=smooth
    bake_mods(o); me=o.data
    if sum(p.normal.z*p.area for p in list(me.polygons)[:0])<0: me.flip_normals()
    if amp:
        v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); nn=np.empty(len(me.vertices)*3,np.float32); me.vertex_normals.foreach_get('vector',nn); nn=nn.reshape(-1,3); q=v*freq+seed*3.3; v=v+nn*(npnoise(q)*amp+npnoise(q*2.7+9)*amp*.45)[:,None]; me.vertices.foreach_set('co',v.astype(np.float32).ravel()); me.update()
    return bake_mods(o,maxtris)
def bake_mods(o,maxtris=None):
    if o.modifiers: dg=bpy.context.evaluated_depsgraph_get(); dg.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    me=o.data; me.validate(); t=sum(len(p.vertices)-2 for p in me.polygons)
    if maxtris and t>maxtris:
        d=o.modifiers.new('d','DECIMATE'); d.ratio=maxtris/t; dg=bpy.context.evaluated_depsgraph_get(); dg.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); box_uv(o); return o
def box_uv(o,scale=1.):
    me=o.data; uv=me.uv_layers.active or me.uv_layers.new(name='UVMap'); nl=len(me.loops); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); li=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',li); n=np.empty(len(me.polygons)*3,np.float32); me.polygon_normals.foreach_get('vector',n); lt=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('loop_total',lt)
    k=np.repeat(np.abs(n.reshape(-1,3)).argmax(1),lt); q=v[li]*scale; r=np.arange(nl); uv.data.foreach_set('uv',np.stack([q[r,np.array([1,0,0])[k]],q[r,np.array([2,2,1])[k]]],1).astype(np.float32).ravel())

def blades(name,P,D,L,W,m,rng,tone=None,out=None,bend=.10,mid=.5,lean=None,wmid=1.):
    """真實幾何針葉：每根 5 頂點 3 面的彎曲窄葉（基部兩點、中段兩點、針尖），貼 needle_d.jpg 的單根掃描針葉。
    P=基部 D=方向 L=長 W=寬；tone=明暗；out=樹冠中心（給了就把法線往外撐，整叢受光有體積）；lean=葉面朝向的參考軸（冷杉類扁葉朝上）。"""
    P=np.asarray(P,float); D=np.asarray(D,float); D=D/(np.linalg.norm(D,axis=1,keepdims=True)+1e-9); n=len(P); L=np.broadcast_to(L,(n,)).astype(float); W=np.broadcast_to(W,(n,)).astype(float); r=rng.standard_normal((n,3)) if lean is None else np.asarray(lean,float)+rng.normal(0,.35,(n,3))
    X=np.cross(D,r); X/=np.linalg.norm(X,axis=1,keepdims=True)+1e-9; N=np.cross(X,D); up=np.array([0,0,1.]); C1=P+D*(L*mid)[:,None]-up*(bend*L*mid**2)[:,None]; C2=P+D*L[:,None]-up*(bend*L)[:,None]; w=(W*.5)[:,None]
    V=np.stack([P-X*w*.55,P+X*w*.55,C1-X*w*wmid,C1+X*w*wmid,C2],1).reshape(-1,3); o=np.arange(n)[:,None]*5; F=np.concatenate([o+np.array([[0,1,3]]),o+np.array([[0,3,2]]),o+np.array([[2,3,4]])])
    k=(rng.integers(0,16,n)+(16 if m=='needle_fir' else 0))/32; e=.12/32; f=.88/32; UV=np.stack([np.stack([k+e,k+f,k+e,k+f,k+.5/32],1),np.tile([0.,0.,mid,mid,1.],(n,1))],-1).reshape(-1,2); ob=mesh_np(name,V,F,m,True,UV)
    t=np.ones(n) if tone is None else np.clip(tone,0,1); t=np.repeat(t[:,None],5,1)*np.array([.72,.72,.92,.92,1.]); setcol(ob.data,np.concatenate([np.repeat(t.reshape(-1,1),3,1),np.ones((n*5,1))],1))
    nn=np.repeat(N*np.sign(N[:,2:]+1e-6),5,0)
    if out is not None: q=V-np.repeat(np.broadcast_to(np.asarray(out,float),(n,3)),5,0); q/=np.linalg.norm(q,axis=1,keepdims=True)+1e-9; nn=nn*.62+q*.60+np.array([0,0,.12])
    nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9; ob.data.normals_split_custom_set_from_vertices(nn.astype(np.float32)); return ob
