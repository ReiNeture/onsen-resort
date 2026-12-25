"""岩風呂圍石、池底池壁、河岸石、溪中石、雪帽 → public/models/rocks_world.glb（Blender 世界座標 = three (x,-z,y)）
程式內部規劃一律用 three 的 (x,z) 與高度 y，最後才轉成 Blender。python tools/build_onsen.py [preview]"""
import sys,os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib'))
from onsen import *
from scipy import ndimage as nd
T0=time.time(); R=random.Random(20)
def log(*a): print(f'[{time.time()-T0:5.1f}]',*a,flush=True)
# ---------------------------------------------------------------- 掃描岩石庫（多層細節，快取）
ASSETS=['boulder_01','namaqualand_boulder_03','namaqualand_boulder_04','namaqualand_boulder_05','namaqualand_boulder_06','rock_07','rock_09','rock_moss_set_01','rock_moss_set_02','stone_01','namaqualand_stones_01']
LODS=(7500,2600,800,260)
def library():
    """→ [[(v,f,uv)×4 級]…],名稱。uv=(面,3,2) 是掃描模型自己的 UV（每角一組），配 public/tex/scan_<素材>_*.jpg。"""
    c=ROOT+'/tools/raw/rocklib5.npz'
    if os.path.exists(c):
        z=np.load(c); return [[(z[f'{i}_{l}_v'],z[f'{i}_{l}_f'],z[f'{i}_{l}_u']) for l in range(4)] for i in range(int(z['n']))],[str(s) for s in z['names']]
    out={};names=[];k=0
    for a in ASSETS:
        for o in import_ph(a,1.,None):
            bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.triangulate(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
            for l,n in enumerate(LODS):
                m=o.copy(); m.data=o.data.copy(); bpy.context.scene.collection.objects.link(m)
                if len(m.data.polygons)>n: d=m.modifiers.new('d','DECIMATE'); d.ratio=n/len(m.data.polygons)
                dg=bpy.context.evaluated_depsgraph_get(); me=m.evaluated_get(dg).to_mesh(); me.calc_loop_triangles()
                v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); f=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',f); f=f.reshape(-1,3)
                li=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('loops',li); u=np.empty(len(me.loops)*2,np.float32); me.uv_layers.active.data.foreach_get('uv',u); u=u.reshape(-1,2)[li].reshape(-1,3,2)
                if l==0: lo,hi=v.min(0),v.max(0); cen=(lo+hi)/2; gm=float(np.prod(hi-lo)**(1/3))
                out[f'{k}_{l}_v']=(v-cen)/gm; out[f'{k}_{l}_f']=f; out[f'{k}_{l}_u']=u; bpy.data.objects.remove(m)
            names.append(a+'|'+o.name); k+=1; bpy.data.objects.remove(o)
    out['n']=k; out['names']=np.array(names); np.savez(c,**out); return library()
reset(); LIB,NAMES=library(); log('library',len(LIB))
RMAT=[scan_uv(n,LIB[i][0][2])[0] for i,n in enumerate(NAMES)]; LIB=[[(v,f,scan_uv(NAMES[i],u)[1]) for v,f,u in q] for i,q in enumerate(LIB)]; NAMES=[n.split('|')[1] for n in NAMES]; RC=random.Random(77)   # RC 只決定每顆石頭的深淺
BIG=[i for i,n in enumerate(NAMES) if not n.startswith(('boulder_01','namaqualand_stones','stone_01','rock_09','rock_07'))]; ALL=list(range(len(LIB)))
_recent=[]
def pick(pool):
    c=[i for i in pool if i not in _recent[-min(9,len(pool)-2):]]; i=R.choice(c); _recent.append(i); return i
# ---------------------------------------------------------------- 累積器
class Acc:
    def __init__(s): s.d={}
    def add(s,m,v,f,uv=None,k=1.): s.d.setdefault(m,[]).append((v.astype(np.float32),f.astype(np.int32),uv if uv is None else uv.astype(np.float32),k))
    def build(s,name):
        for m,L in s.d.items():
            o=0; V=[];F=[];U=[];K=[]
            for v,f,uv,k in L: V.append(v); F.append(f+o); U.append(uv if uv is not None else boxuv(v,f)); o+=len(v); K.append(np.full(len(v),k))
            V=np.concatenate(V); F=np.concatenate(F); ob=mk(f'{name}__{m}',V,F,np.concatenate(U),m)
            if m!='snow' and m!='pebbles':
                k=np.concatenate(K)[np.unique(F)]; P=coords(ob); assert len(k)==len(P); w=wetness(P); al=np.exp(-((P[:,2]-waterline(P)-.012)/.03)**2)   # 水線那一圈有水垢與藻，顏色最深
                paint(ob,k*(1-.22*al),w); detail_uv(ob); log(m,'濕面積比 %.2f'%float((w>.5).mean()))
def boxuv(v,f,off=(0,0)):
    """每面投影軸用「平滑後」的法線決定，接縫少又大塊；窄台階若因此被拉伸成條紋，改用自己的法線。"""
    fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); raw=np.abs(fn)/(np.linalg.norm(fn,axis=1,keepdims=True)+1e-12)
    for _ in range(3):
        vn=np.stack([np.bincount(f.ravel(),np.repeat(fn[:,c],3),len(v)) for c in range(3)],1); fn=vn[f].sum(1); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12
    k=np.abs(fn).argmax(1); k=np.where(raw[np.arange(len(f)),k]<.42,raw.argmax(1),k); p=v[f]; A=np.array([(1,2),(0,2),(0,1)])[k]; o=np.array(off,np.float32)
    return np.stack([np.take_along_axis(p,A[:,None,j:j+1].repeat(3,1),2)[...,0] for j in(0,1)],-1)+o
def waterline(P):
    """每個點最近的水面高度（離水太遠給 -9）。"""
    q=np.stack([P[:,0],-P[:,1]],1); y=np.full(len(P),-9.); du,dl,dr=sdist(q,PU),sdist(q,PL),sdist(q,RIV); y=np.where(dr<.45,-.6,y); y=np.where((dl<.55)&(dl<dr),YL,y); return np.where((du<.55)&((du<dl)|(P[:,2]>YU-.12)),YU,y)
def wetness(P):
    """0~1：水線以下全濕；水線上幾公分是吸水帶（高度不齊）；瀑布口、竹管落水處周圍有濺濕的斑點。其餘是乾的。"""
    n=vnoise(P,3.1,1)*.6+vnoise(P,9.,2)*.4; h=P[:,2]-waterline(P); line=.045+.045*n; w=1-sstep(line-.012,line+.03,h); w=np.where(h>5,0,w); q=np.stack([P[:,0],-P[:,1]],1); sp=vnoise(P,13.,3)*.5+vnoise(P,31.,4)*.5
    for c,r,y0,y1 in(((SPILL[0]-.33,SPILL[1]+.30),.80,YL,YU+.02),(SPILL,.42,YL,YU+.10),((SPOUT[0]-.85,SPOUT[1]+.49),.75,YU,YU+.34)):
        d=np.hypot(q[:,0]-c[0],q[:,1]-c[1])/r; k=np.clip(1.25-d,0,1)*(1-sstep(y1-.10,y1+.10,P[:,2]+.06*n)); w=np.maximum(w,sstep(.42,.62,k+.30*sp))
    return np.clip(w,0,1)
def mk(name,v,f,uv,m):
    u_,inv=np.unique(f,return_inverse=True); v=v[u_]; f=inv.reshape(f.shape)
    me=bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.astype(np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,f.shape[1],dtype=np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(f),bool)); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',uv.astype(np.float32).ravel()); me.update(calc_edges=True); me.validate(); me.materials.append(mat(m)); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
SEED=(117,217,7,41,55,63,71); YU,YL=LAYOUT['pool_upper']['y'],LAYOUT['pool_lower']['y']; ACC=Acc(); ROCKS=[]   # ROCKS: 供積雪用 (v,f,cx,cy,r,snow)
# ---------------------------------------------------------------- 切面岩體：平面切割＋層理＋裂隙＋碎切面（硬稜線）
def split_sharp(v,f,ang=30):
    """夾角大於 ang 的稜線拆開頂點，平滑著色下仍保有銳利稜面。回傳新 v,f（面順序不變）。"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; F=len(f); a=f.ravel(); b=f[:,[1,2,0]].ravel(); ca=np.arange(3*F); cb=(np.arange(F)[:,None]*3+np.array([1,2,0])).ravel(); lo=np.minimum(a,b).astype(np.int64); hi=np.maximum(a,b); key=lo*len(v)+hi; o=np.argsort(key,kind='stable'); k=key[o]; same=np.nonzero(k[1:]==k[:-1])[0]; e,g=o[same],o[same+1]; ok=(n[e//3]*n[g//3]).sum(1)>math.cos(math.radians(ang)); e,g=e[ok],g[ok]
    sw=a[e]==a[g]; i=np.r_[ca[e],cb[e]]; j=np.r_[np.where(sw,ca[g],cb[g]),np.where(sw,cb[g],ca[g])]; m,l=connected_components(coo_matrix((np.ones(len(i)),(i,j)),(3*F,3*F)),directed=False); nv=np.zeros((m,3),np.float32); nv[l]=v[a]; return nv,l.reshape(-1,3)
def nz3(p,s,o): q=p*s+np.array(o); return np.array([noise.noise(Vector(x)) for x in q.tolist()])
_ico={}
def crag(seed,box,top,z0,tris,planes=None,hollow=None):
    """box=(x0,x1,y0,y1)：水面以上外廓（Blender 座標），top=最高點，z0=底。"""
    from scipy.spatial import cKDTree
    r=random.Random(seed); g=np.random.default_rng(seed); sub=7 if tris>9000 else 6
    if sub not in _ico:
        bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1.); bm.verts.ensure_lookup_table(); _ico[sub]=(np.array([x.co[:] for x in bm.verts]),np.array([[x.index for x in q.verts] for q in bm.faces])); bm.free()
    D,f=_ico[sub]; A=np.array([(box[1]-box[0])/2,(box[3]-box[2])/2,(top-z0)/2]); C=np.array([(box[0]+box[1])/2,(box[2]+box[3])/2,(top+z0)/2])
    if planes is None:
        t0=r.uniform(0,6.28); m=r.choice([5,6]); planes=[((r.uniform(-.2,.2),r.uniform(-.2,.2),1),.93)]+[((math.cos(t0+(i+r.uniform(-.28,.28))*6.283/m),math.sin(t0+(i+r.uniform(-.28,.28))*6.283/m),r.uniform(.05,.42)),r.uniform(.74,.95)) for i in range(m)]+[((math.cos(q),math.sin(q),r.uniform(.8,1.3)),r.uniform(.86,1.)) for q in [t0+i*2.1+r.uniform(-.5,.5) for i in range(3)]]+[((0,0,-1),1.)]
    N=np.array([q[0] for q in planes],float); N/=np.linalg.norm(N,axis=1,keepdims=True); d=np.array([q[1] for q in planes]); c=D@N.T; R_=np.where(c>.02,d/np.maximum(c,.02),50); rad=-np.log(np.exp(-70*(R_-R_.min(1,keepdims=True))).sum(1))/70+R_.min(1); u=D*rad[:,None]; ni=N[R_.argmin(1)]/A; ni/=np.linalg.norm(ni,axis=1,keepdims=True); p=u*A; L=float(A[0]*2); Rs=np.sort(R_,1); em=np.exp(-((Rs[:,1]-Rs[:,0])/.07)**2); o=[r.uniform(0,40) for _ in range(3)]
    # 碎切面：Voronoi 小塊各自傾斜、進退（剝落面）
    for size,off,tl,big in((.34*L,.013*L,.055,1),(.10*L,.007*L,.075,0)):
        cen=p[g.integers(0,len(p),int(max(20,14*(A[0]*A[1]+A[0]*A[2]+A[1]*A[2])/size**2)))]; k=cKDTree(cen).query(p)[1]; T=g.normal(0,tl,(len(cen),3)); O=g.uniform(-1.6,.6,len(cen))*off; p=p+ni*(np.clip(O[k]+((p-cen[k])*T[k]).sum(1),-.05*L,.012*L)*(.55 if big else 1)*(1 if big else em))[:,None]
    # 層理：略傾斜的岩層各自凹凸，層間有細溝
    sd=np.array([r.uniform(-.3,.3),r.uniform(-.25,.05),1.]); sd/=np.linalg.norm(sd); w1=nz3(p,3./L,o); w2=nz3(p,9./L,o[::-1]); h=p@sd+.022*L*w1+.006*L*w2; B=[h.min()]
    while B[-1]<h.max(): B.append(B[-1]+r.choice([.05,.08,.12,.17,.22])*L)
    B=np.array(B); k=np.searchsorted(B,h)-1; k=np.clip(k,0,len(B)-1); amp=g.uniform(-.034,.006,len(B)+1)*L; side=np.clip(1.25-np.abs(ni@sd)*1.45,0,1); mk_=np.clip(.55+1.3*w1,0,1); near=np.abs(h[:,None]-B[None]).min(1); p=p+ni*((amp[k]*mk_-.015*L*np.exp(-(near/(.007*L))**2)*np.clip(.45+1.3*w2+.8*w1,0,1))*side)[:,None]
    # 裂隙：主裂一道貫穿、次裂兩三道；一側略退，形成階差
    for i in range(4 if tris>9000 else 3):
        a=r.uniform(0,3.14); cn=np.array([math.cos(a),math.sin(a),r.uniform(-.35,.35)]); cn/=np.linalg.norm(cn); x=p@cn-r.uniform(-.5,.5)*A[0]+.075*L*w1+.030*L*w2+.010*L*nz3(p,24./L,(i*3,1,o[2])); ext=1. if i==0 else np.clip(.5+2.2*nz3(p,1.7/L,(i*7,3,o[1])),0,1); p=p+ni*((-.036*L*np.exp(-(x/(.0075*L))**2)-.013*L*(x>0)*np.exp(-np.maximum(x,0)/(.35*L)))*ext)[:,None]
    p=p+ni*(.005*L*nz3(p,7./L,o)+.0022*L*nz3(p,26./L,o)+.0011*L*nz3(p,70./L,o))[:,None]
    if hollow: hx,hy,hr,hd=hollow; q=np.hypot(p[:,0]-hx*A[0],(p[:,1]-hy*A[1])*1.25)*(1+.35*w1); p[:,2]-=np.where(p[:,2]>0,hd*np.exp(-(q/hr)**4),0)
    me=bpy.data.meshes.new('c'); me.from_pydata(p.tolist(),[],f.tolist()); ob=bpy.data.objects.new('c',me); bpy.context.scene.collection.objects.link(ob); m=ob.modifiers.new('d','DECIMATE'); m.ratio=tris/len(f); dg=bpy.context.evaluated_depsgraph_get(); e=ob.evaluated_get(dg).to_mesh(); e.calc_loop_triangles(); v=np.empty(len(e.vertices)*3,np.float32); e.vertices.foreach_get('co',v); v=v.reshape(-1,3); f2=np.empty(len(e.loop_triangles)*3,np.int32); e.loop_triangles.foreach_get('vertices',f2); f2=f2.reshape(-1,3); bpy.data.objects.remove(ob)
    # 對齊原石外廓與頂高
    v[:,2]+=top-(v[:,2].max()); return v,f2,C,A
# 要改成切面岩體的石頭：(three x,z):(種子,三角形數,平面,凹窪)。位置、寬度、高度沿用原石
MAIN_SNOW=False
MAINP=[((-.10,-.17,1),.90),((-.46,-.86,.30),.74),((.70,-.66,.24),.74),((.66,.70,.2),.88),((-.96,.12,.22),.86),((-.1,.96,.25),.86),((.74,-.06,.66),.74),((-.60,.15,.78),.90),((-.10,-.72,.70),.98),((0,0,-1),1.)]
CRAG={(.86,-6.42):(3,16500,MAINP,(-.24,.05,.16,.05)),(.496,-7.007):(11,7500,None,None),(.291,-7.729):(12,5600,None,None),(.319,-8.395):(13,5000,None,None),(1.642,-5.65):(14,3400,None,None)}
def crag_from(key,v0,top,wl):
    sd,tris,pl,hol=CRAG[key]; k=v0[:,2]>=wl; q=v0[k] if k.sum()>30 else v0; box=(q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max()); z0=min(float(v0[:,2].min()),wl-.55); v,f,C,A=crag(sd,box,top,z0,tris,pl,hol)
    k=v[:,2]>=wl; q=v[k]; lo,hi=q[:,:2].min(0),q[:,:2].max(0); t0=np.array([box[0],box[2]]); t1=np.array([box[1],box[3]]); v[:,:2]=(v[:,:2]-(lo+hi)/2)*((t1-t0)/(hi-lo))+(t0+t1)/2
    v=v.astype(np.float32); return v,f
def snow_patch(v,f,cx,cy,*_):
    """主石頂的小雪堆：約 45×30 cm，邊緣只有 2～3 個寬緩的波，中央厚 5 cm、邊緣收到 0，貼合平滑後的石面。"""
    bvh=BVHTree.FromPolygons(v.tolist(),f.tolist()); top=float(v[:,2].max()); g=.01; n=36; hz=np.full((2*n+1,2*n+1),np.nan)
    for b in range(2*n+1):
        for a in range(2*n+1):
            h=bvh.ray_cast(Vector((cx+(a-n)*g,cy+(b-n)*g,top+.3)),Vector((0,0,-1)))
            if h[0] is not None: hz[b,a]=h[0].z
    ok=~np.isnan(hz); raw=np.where(ok,hz,top-.4); sm=nd.gaussian_filter(raw,2.2); nr,na=22,96; th=np.arange(na)*2*math.pi/na; rr=1+.09*np.cos(2*th+.7)+.07*np.cos(3*th+2.1); k=np.linspace(0,1,nr+1)[:,None]; ca,sa=math.cos(.35),math.sin(.35); px=.215*rr*np.cos(th)*k; py=.142*rr*np.sin(th)*k; X=cx+px*ca-py*sa; Y=cy+px*sa+py*ca
    at=lambda F:nd.map_coordinates(F,[(Y-cy)/g+n,(X-cx)/g+n],order=1,mode='nearest'); t=(1-k**2)**.8; Z=at(sm)*(1-k**6)+at(raw)*k**6+.05*t-.006*k**10; lim=top-.004; Z=np.where(Z>lim-.02,lim-.02*np.exp(-(Z-lim+.02)/.02),Z); V=np.stack([X,Y,Z],-1).reshape(-1,3); I=lambda a,b:a*na+b%na; F=[]
    for a in range(nr):
        for b in range(na):
            F.append((I(a,b),I(a+1,b),I(a+1,b+1)))
            if a: F.append((I(a,b),I(a+1,b+1),I(a,b+1)))
    F=np.array(F); log('主石雪 尺寸',np.ptp(V,axis=0).round(3),'頂 %.3f 石頂 %.3f'%(V[:,2].max(),top),'露石比例 %.2f'%float((Z[:-1]<at(raw)[:-1]-.002).mean())); ACC.add('snow',V,F,boxuv(V,F,(0,0)))
def rock_at(x,z,w,d,top,bottom,yaw=None,m='stone_dark',lod=1,ids=None,tilt=9,snow=1.,idx=None,keep=False,gl=None,wet=None,dome=0.,flat=None):
    """掃描石：寬 w(沿 yaw 方向) 深 d，頂部 y=top；gl=地面/水面高，以下向外張開(像埋著的大石露頭)。
    高度依石頭自然比例，不硬拉成柱。材質與 UV 都是該顆掃描石自己的（m 只留作說明）。"""
    dc=math.hypot(x,z); lod=max(lod,3 if dc>23 or (dc>14 and w<.45) else 2 if dc>14 else 1 if dc>8.2 or w<.7 else 0); i=pick(ids or BIG) if idx is None else idx; v,f,uv=LIB[i][lod]; v=v.copy(); a=np.ptp(LIB[i][3][0],0)
    if R.random()<.5: v[:,0]*=-1; f=f[:,::-1]; uv=uv[:,::-1]
    if R.random()<.3 and not keep: v[:,2]*=-1; f=f[:,::-1]; uv=uv[:,::-1]
    if a[1]>a[0]: v=v[:,[1,0,2]]; f=f[:,::-1]; uv=uv[:,::-1]; a=a[[1,0,2]]
    if R.random()<.5: v[:,:2]*=-1
    h=min(max(.05,top-bottom),max(w,d)*1.02); s=np.array([w,d,h])/a; g=np.prod(s)**(1/3); s=np.clip(s,g*.68,g*1.5); v*=s
    E=Matrix.Rotation(yaw if yaw is not None else R.uniform(0,6.28),3,'Z')@Matrix.Rotation(math.radians(R.uniform(-tilt,tilt)),3,'X')@Matrix.Rotation(math.radians(R.uniform(-tilt,tilt)),3,'Y'); v=v@np.array(E).T
    lo,hi=v[:,2].min(),v[:,2].max(); H=hi-lo                       # 尖頂壓鈍：頂端投影面積太小的部分壓縮
    zs=np.linspace(hi,lo+H*.45,14); ar=[np.ptp(v[v[:,2]>=q][:,0])*np.ptp(v[v[:,2]>=q][:,1]) if (v[:,2]>=q).sum()>3 else 0 for q in zs]; full=np.ptp(v[:,0])*np.ptp(v[:,1]); k=next((j for j,q in enumerate(ar) if q>.34*full),0); zc=zs[k]; up=v[:,2]>zc; Lz=max(1e-4,(hi-zc)*(.55 if not keep else 1.6)); v[up,2]=zc+Lz*(1-np.exp(-(v[up,2]-zc)/Lz))
    v[:,2]+=top-v[:,2].max(); g0=(top-.35*h) if gl is None else gl; dn=np.clip((g0-v[:,2])/max(h,.2),0,1); v[:,:2]*=(1+.55*dn)[:,None]
    if dome: e=np.clip((v[:,2]-g0)/max(.05,top-g0),0,1); v[:,:2]*=(1-dome*e**2)[:,None]
    if flat is not None: v[:,2]=np.minimum(v[:,2],flat+.006*np.sin(v[:,0]*23+v[:,1]*17)+.004*np.sin(v[:,1]*41))
    v[:,0]+=x; v[:,1]+=-z; v=v.astype(np.float32); f=f.copy(); uvo=(R.random()*5,R.random()*5); key=next((c for c in CRAG if math.hypot(c[0]-x,c[1]-z)<.006 and w>.36),None); vs=None
    if key: v,f=crag_from(key,v,top,YU if z<-5.9 or key[0]>1.5 else YL)
    mt=RMAT[i]; tone=RC.uniform(.74,1.)
    if key:      # 大岩：往內刻出真的裂縫與崩角，不只靠貼圖
        w=v+np.array([x,0,0]); fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); vn=np.stack([np.bincount(f.ravel(),np.repeat(fn[:,c],3),len(v)) for c in range(3)],1); vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12; q=w*np.array([1.,1.,.62])
        cr=.030*np.exp(-(vnoise(q,1.7,21)/.045)**2)*sstep(-.25,.25,vnoise(w,1.1,22))+.016*np.exp(-(vnoise(q,4.3,23)/.07)**2)*sstep(-.1,.4,vnoise(w,1.9,24)); top_=sstep(.30,.12,v[:,2].max()-v[:,2])      # 尖頂很薄，刻下去會變成毛刺
        v=(v+vn*((-cr+.006*vnoise(w,6.,25))*(1-top_))[:,None]).astype(v.dtype); uv=boxuv(v,f,uvo); mt='stone_dark'; vs,f=split_sharp(v,f); v=vs      # 切面岩體沒有掃描 UV → 可平鋪的掃描岩石
    if MAIN_SNOW and key and CRAG[key][3]: hx,hy,hr,hd=CRAG[key][3]; q=v[v[:,2]>=YU]; snow_patch(v,f,(q[:,0].min()+q[:,0].max())/2+hx*np.ptp(q[:,0])/2,(q[:,1].min()+q[:,1].max())/2+hy*np.ptp(q[:,1])/2,hr*1.02,.017,3)
    if wet is not None: R.random()      # 乾濕改由 wetness() 依水線算進頂點色；這裡只維持原本的亂數序列
    ACC.add(mt,v,f,uv,tone)
    if snow: ROCKS.append((v,f,x,-z,float(np.hypot(v[:,0]-x,v[:,1]+z).max()),snow))
    return v,f
# ---------------------------------------------------------------- 距離場
PU=np.array(LAYOUT['pool_upper']['poly'],float); PL=np.array(LAYOUT['pool_lower']['poly'],float); YU,YL=LAYOUT['pool_upper']['y'],LAYOUT['pool_lower']['y']
RR=np.array(LAYOUT['river']['right'],float); RL=np.array(LAYOUT['river']['left'],float); RIV=np.concatenate([RR,RL[::-1]])
KEEP=[(1.73,-3.75,.36),(2.42,-4.0,.26),(-.17,-9.1,.34),(.4,-12.4,.35)]+[(l['p'][0],l['p'][1],.2) for l in LAYOUT['lanterns']]
def free(x,z,r): return all(math.hypot(x-a,z-b)>c+r*.8 for a,b,c in KEEP)
def walk(poly,step=.02):
    P=[];n=len(poly)
    for i in range(n):
        a,b=poly[i],poly[(i+1)%n]; L=np.hypot(*(b-a)); k=int(L/step)+1; P+=[a+(b-a)*j/k for j in range(k)]
    P=np.array(P); 
    for _ in range(6): P=(np.roll(P,3,0)+P+np.roll(P,-3,0))/3
    t=np.roll(P,-4,0)-np.roll(P,4,0); t/=np.linalg.norm(t,axis=1,keepdims=True); ar=np.sum(poly[:,0]*np.roll(poly[:,1],-1)-np.roll(poly[:,0],-1)*poly[:,1]); nrm=np.stack([t[:,1],-t[:,0]],1)*(1 if ar>0 else -1); s=np.r_[0,np.cumsum(np.hypot(*(P[1:]-P[:-1]).T))]; return P,nrm,s
SPILL=(1.25,-5.95); BIGB=(.86,-6.42); SPOUT=(3.9,-7.6)
dS=lambda x,z:math.hypot(x-SPILL[0],z-SPILL[1]); dB=lambda x,z:math.hypot(x-BIGB[0],z-BIGB[1])
def region_u(x,z):
    if z<-9.75 or (x>1.4 and z<-6.0-.0*(x)) and (x-1.9)*1.4/0.8>(z+9.7)*.45 and x>2.2: return 'far'
    if x>4.35 and z<-4.45: return 'far'
    if x>2.45 and z>-5.1: return 'near'
    if x>.98: return 'sep'
    return 'left'
def ring_upper():
    P,N,s=walk(PU); L=s[-1]; t=.1
    while t<L-.2:
        i=int(np.searchsorted(s,t)); x,z=P[i]; g=region_u(x,z)
        w,d,h={'far':((.5,1.0),(.45,.62),(.1,.3)),'near':((.6,1.15),(.5,.7),(.08,.22)),'sep':((.42,.75),(.34,.44),(.03,.13)),'left':((.7,1.25),(.55,.85),(.1,.22) if z>-8.7 else (.1,.26))}[g]
        w,d,h=R.uniform(*w),R.uniform(*d),R.uniform(*h); j=min(len(P)-1,int(np.searchsorted(s,t+w*.42))); p,n=P[j],N[j]; off=d/2-R.uniform(.1,.2) if g!='sep' else .15; q=p+n*off
        if dS(*q)<.36+w*.34 or dB(*q)<.62: t+=.12; continue
        if not free(q[0],q[1],d/2): d*=.7; q=p+n*(d/2-.16)
        rock_at(q[0],q[1],w,d,YU+h,YU-.55 if g!='sep' else YL-.4,yaw=math.atan2(-n[1],n[0])+math.pi/2+R.uniform(-.25,.25),m='stone_wet',lod=0,snow=.8 if g!='sep' else 0,gl=YU-.1 if g!='sep' else YL,wet=(YU+R.uniform(.03,.07)) if g=='sep' else None if R.random()<.2 else YU+R.uniform(.03,.13)); t+=w*R.uniform(.72,.86)
def ring_lower():
    P,N,s=walk(PL); L=s[-1]; t=.05
    while t<L-.15:
        i=int(np.searchsorted(s,t)); x,z=P[i]
        if sdist([(x,z)],PU)[0]<.42: t+=.1; continue
        w,d,h=R.uniform(.6,1.15),R.uniform(.5,.78),R.uniform(.12,.3)
        if z>-4.6: h=R.uniform(.09,.22)
        j=min(len(P)-1,int(np.searchsorted(s,t+w*.42))); p,n=P[j],N[j]; q=p+n*(d/2-R.uniform(.1,.18))
        if not free(q[0],q[1],d/2): d*=.62; q=p+n*(d/2-.16); w*=.85
        if dB(*q)<.6: t+=.12; continue
        rock_at(q[0],q[1],w,d,YL+h,min(YL-.55,.25),yaw=math.atan2(-n[1],n[0])+math.pi/2+R.uniform(-.25,.25),m='stone_wet',lod=0,snow=.8,gl=YL-.15,wet=None if R.random()<.2 else YL+R.uniform(.04,.13)); t+=w*R.uniform(.72,.86)
def fillers():
    for poly,y,other in((PU,YU,PL),(PL,YL,PU)):
        P,N,s=walk(poly); L=s[-1]
        for step,wr,hr,off,lod,ids in((.34,(.26,.5),(.0,.2),(-.02,.5),1,BIG),(.13,(.1,.24),(-.06,.1),(-.08,.62),2,ALL)):
            t=R.random()*step
            while t<L:
                j=min(len(P)-1,int(np.searchsorted(s,t))); p,n=P[j],N[j]; q=p+n*R.uniform(*off); w=R.uniform(*wr); t+=step*R.uniform(.6,1.4)
                do=sdist([q],other)[0]
                if dS(*q)<.42 or do<-.12 or not free(q[0],q[1],w/2): continue
                far=region_u(*p)=='far' and poly is PU; dd=sdist([q],poly)[0]
                if far and dd>.42: continue
                b=y-.35 if dd<.15 else y-.5; tp=y+R.uniform(*hr)-(0 if dd<.35 else R.uniform(0,.12)); 
                if do<.1 and poly is PU: tp=min(tp,y+.08)
                rock_at(q[0],q[1],w,w*R.uniform(.7,1),tp,max(b,tp-w*1.1),m='stone_wet',lod=3 if w<.165 else lod,ids=ids,tilt=20,snow=.6 if w>.2 and dd>.3 else 0)
    # 外圍第二、三排：半埋雪裡的石頭
    for poly,y in((PU,YU),(PL,YL)):
        P,N,s=walk(poly); t=0
        while t<s[-1]:
            j=min(len(P)-1,int(np.searchsorted(s,t))); p,n=P[j],N[j]; q=p+n*R.uniform(.62,1.15); w=R.uniform(.35,.95); t+=R.uniform(.45,.8)
            if min(sdist([q],PU)[0],sdist([q],PL)[0])<.5 or (region_u(*p)=='far' and poly is PU) or not free(q[0],q[1],w*.45): continue
            if sdist([q],RIV)[0]<1.: continue
            rock_at(q[0],q[1],w,w*R.uniform(.65,.95),(.93 if poly is PL else 1.24)+R.uniform(-.05,.1),.2 if poly is PL else .5,m=R.choice(['stone_dark','stone_dark','stone_wet']),lod=0 if w>.55 else 1,snow=1. if min(sdist([q],PU)[0],sdist([q],PL)[0])>.85 else 0)
def specials():
    # 主角圓鈍巨石：高出上池水面 0.55
    R.seed(2); rock_at(*BIGB,1.14,.9,YU+.42,YL-.05,yaw=.12,m='stone_wet',lod=0,idx=2,tilt=2,snow=0,keep=True,gl=YU+.22,wet=YU+.03,dome=.26); R.seed(SEED[2])
    rock_at(.36,-6.98,.74,.6,YU+.07,YL-.3,yaw=.3,m='stone_wet',lod=0,snow=0)
    rock_at(.66,-5.98,.62,.46,YL+.2,YL-.4,yaw=.5,m='stone_wet',lod=1,snow=0); rock_at(.36,-6.3,.42,.36,YL+.12,YL-.35,m='stone_wet',lod=1,snow=0)
    # 溢流唇：扁平濕石，頂面微低於上池水面，外挑向下池
    d=np.array([-.73,.68]); v,f=rock_at(SPILL[0],SPILL[1],.66,.56,YU+.07,YU-.2,flat=YU-.012,yaw=math.atan2(-d[1],d[0]),m='stone_wet',lod=0,gl=YU-.6,idx=NAMES.index('rock_moss_set_02_rock10'),tilt=0,snow=0,keep=True)
    for sg in(-1,1):   # 唇兩側的夾石
        q=np.array(SPILL)+np.array([.68,.73])*sg*.36+np.array([.03,0]); rock_at(q[0],q[1],.34,.3,YU+(.1 if sg>0 else .14),YL-.35,m='stone_wet',lod=1,snow=0)
    # 注水口石組（後方壓一顆石頭夾住竹管尾端）
    rock_at(SPOUT[0]+.2,SPOUT[1]-.1,.5,.4,2.13,1.8,yaw=.9,m='stone_wet',lod=1,snow=.9)
    o=np.array([-.866,.5]); tn=np.array([.5,.866])
    for a,b,w,dd,top,ix in((.0,.03,.95,.66,2.02,1),(-.02,-.62,.78,.55,1.72,8),(.0,.62,.7,.52,1.66,15),(-.36,.3,.56,.44,1.6,9),(-.34,-.34,.52,.44,1.54,12),(-.3,0.,.7,.5,1.74,2),(.3,-.3,.42,.36,1.46,3),(.34,.28,.38,.32,1.43,14),(.26,.0,.5,.36,1.5,16)):
        q=np.array(SPOUT)+o*a+tn*b; rock_at(q[0],q[1],w,dd,top,.7,yaw=math.atan2(-tn[1],tn[0])+R.uniform(-.2,.2),m='stone_wet' if a>-.1 else 'stone_dark',lod=0 if w>.75 else 1,snow=.9 if a<.1 else 0,idx=ix,keep=True,gl=1.45,tilt=5)
def bamboo_spout():
    from build_baths import bamboo
    mb=MB(5); a=np.array(SPOUT); o=np.array([-.866,.5]); B=lambda q,y:(q[0],-q[1],y); m0=a-o*.2; m1=a+o*.98; y0,y1=2.0,1.80
    pts=[B(m0+(m1-m0)*k,y0+(y1-y0)*k-.006*math.sin(k*3.1)) for k in np.linspace(0,1,9)]; bamboo(mb,pts,.041,'bamboo_green',.31,ph=.2)
    p=a+o*.42; side=np.array([.5,.866])   # 叉架：兩根細竹交叉托住，麻繩綁
    for sg in(-1,1): q0=p+side*sg*.17; q1=p-side*sg*.05; mb.tube([B(q0,1.2),B(q0+(q1-q0)*.5+side*.004,1.56),B(q1,1.98)],[.015,.0145,.013],'bamboo_dry',seg=24)
    c=Vector(B(p,1.905))
    for k in range(5): 
        s0=Vector((side[0],-side[1],0)); mb.tube([c+Vector((o[0],-o[1],0))*(k-2)*.009+s0*math.cos(t)*.052+Vector((0,0,1))*math.sin(t)*.05 for t in np.linspace(0,6.283,25)],.0045,'straw',seg=8,caps=False)
    mb.build('spout'); return pts[-1]
def basins():
    for poly,y,dep in((PU,YU,.75),(PL,YL,.5)):
        lo,hi=poly.min(0)-.4,poly.max(0)+.4; st=.06; xs=np.arange(lo[0],hi[0],st); zs=np.arange(lo[1],hi[1],st); X,Z=np.meshgrid(xs,zs); D=sdist(np.stack([X,Z],-1).reshape(-1,2),poly).reshape(X.shape)
        nz=nd.gaussian_filter(np.random.default_rng(3).standard_normal(X.shape),5); nz/=np.abs(nz).max(); nf=nd.gaussian_filter(np.random.default_rng(4).standard_normal(X.shape),1.2); nf/=np.abs(nf).max(); H=y-dep+nz*.07+nf*.018+np.clip(1+D/.55,0,1)**2*.24
        ok=D<.12; idx=-np.ones(X.shape,int); idx[ok]=np.arange(ok.sum()); v=np.stack([X[ok],-Z[ok],H[ok]],1); q=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4); q=q[(q>=0).all(1)]; f=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
        fn=np.cross(v[f[0,1]]-v[f[0,0]],v[f[0,2]]-v[f[0,0]])
        if fn[2]<0: f=f[:,::-1]
        ACC.add('pebbles',v,f,v[f][:,:,:2])
        # 池壁＋石緣：不漏縫的底襯
        P,N,s=walk(poly,.05); prof=[(-.3,-dep-.03),(-.17,-dep*.75),(-.09,-dep*.4),(-.03,-.1),(.03,.0),(.1,.045),(.2,.05),(.3,.03),(.38,-.12),(.42,-.4),(.44,-.8)]; V=[]
        oth=sdist(P,PL if poly is PU else PU)
        for i,(p,n) in enumerate(zip(P,N)):
            k=1. if oth[i]>.75 else .42; ds=dS(*p)
            for o_,h in prof:
                o2=o_*k if o_>0 else o_; q=p+n*o2; h2=h-(max(0,1-ds/.55)*.2 if h>-.05 else 0); w=Vector((q[0]*3,q[1]*3,(y+h2)*3)); a=noise.fractal(w,1.,2.,4)*.05; V.append((q[0]+n[0]*a,-(q[1]+n[1]*a),y+h2+noise.fractal(w*1.7+Vector((5,1,9)),1.,2.,3)*(.025 if h<.02 else .02)))
        V=np.array(V); m=len(prof); n_=len(P); I=np.arange(n_)[:,None]*m+np.arange(m-1); J=((np.arange(n_)+1)%n_)[:,None]*m+np.arange(m-1); q=np.stack([I,J,J+1,I+1],-1).reshape(-1,4); f=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); k=(m*0)+5; t=f[5]; c=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]])
        if c[np.isin(f[:,0]%m,(5,6)),2].sum()<0: f=f[:,::-1]
        ACC.add('stone_wet',V,f)
        # 池底散石
        for _ in range(90 if poly is PU else 45):
            for _t in range(20):
                q=lo+(hi-lo)*np.array([R.random(),R.random()]); dd=sdist([q],poly)[0]
                if dd<-.12: break
            else: continue
            w=R.choice([R.uniform(.07,.16),R.uniform(.12,.34)]); g=y-dep+np.clip(1+dd/.55,0,1)**2*.24; rock_at(q[0],q[1],w,w*.8,min(g+w*R.uniform(.2,.5),y-.08),g-w*.5,m='stone_wet',lod=3,ids=ALL,tilt=25,snow=0)
def lerp_line(P,z):
    k=np.argsort(P[:,1]); return float(np.interp(z,P[k,1],P[k,0]))
def river():
    wy=-.6
    for side,P,sg in(('r',RR,1),('l',RL,-1)):     # sg: 離河方向
        z=1.2
        while z>-34:
            near=z>-12; x=lerp_line(P,z); w=R.uniform(.45,1.25) if near else R.uniform(.5,1.5); br=-18.2<z<-14.8
            lod=0 if z>-8 and w>.6 else (1 if z>-16 else 2)
            # 岸線石：濕、半浸在水
            xx=x+sg*(R.uniform(.0,.3)+w*.12); top=wy+R.uniform(.18,.5)*(1 if not br else .7)
            if free(xx,z,w/2): rock_at(xx,z,w,w*R.uniform(.65,.9),top,wy-.45,m='stone_wet',lod=lod,snow=.9 if top>wy+.24 else 0,gl=wy,wet=wy+R.uniform(.1,.2))
            # 第二層：岸坡石，半埋雪中
            if R.random()<.8 and not br:
                w2=R.uniform(.7,1.5); xx=x+sg*R.uniform(.45,.95); zz=z+R.uniform(-.4,.4); top=R.uniform(.0,.5)
                if free(xx,zz,w2*.5): rock_at(xx,zz,w2,w2*R.uniform(.65,.95),top,-1.1,m='stone_dark',lod=0 if z>-8 and w2>.7 else (1 if z>-16 else 2),snow=1.25)
            for _ in range(1):     # 填縫小石
                w3=R.uniform(.14,.36); rock_at(x+sg*R.uniform(-.2,.4),z+R.uniform(-.5,.5),w3,w3*.8,wy+R.uniform(.02,.2),wy-.3,m='stone_wet',lod=2,tilt=18,snow=0)
            z-=w*R.uniform(.7,1.15) if near else w*R.uniform(.7,1.25)
    # 溪中石
    n=0
    for z,u,w,top,sn in ((-2.6,.3,.5,.2,1),(-4.9,.56,.38,.13,0),(-6.4,.3,.62,.25,1),(-8.0,.66,1.05,.36,1),(-9.6,.36,.4,.14,1),(-11.6,.58,.55,.2,1),(-13.2,.34,1.25,.44,1),(-14.6,.7,.42,.14,1),(-5.7,.72,.3,.11,1),(-9.0,.2,.34,.12,1),(-10.4,.78,.36,.13,1),(-12.4,.8,.3,.1,1)):
        a,b=lerp_line(RL,z),lerp_line(RR,z); alt={-13.2:dict(w=1.55,d=.85,top=-.33,ix=14,yaw=.35,tilt=3,snow=(1.0,-.8,.6,.12)),-8.0:dict(w=.86,d=.74,top=-.13,ix=10,yaw=2.2,tilt=16,snow=(.75,.85,-.5,-.04))}.get(z)
        if alt:      # 評審指出的兩顆：原呼叫照跑（維持隨機序列）後丟棄，換成不同石種與雪形
            keepA={m:len(L) for m,L in ACC.d.items()}; nr=len(ROCKS); rock_at(a+(b-a)*u,z,w,w*R.uniform(.7,.95),-.6+top,-1.25,m='stone_wet',lod=0 if w>.5 else 1,snow=1.35,tilt=6,gl=-.6,wet=-.6+R.uniform(.06,.12)); st,rc=R.getstate(),list(_recent)
            for m in ACC.d: del ACC.d[m][keepA.get(m,0):]
            del ROCKS[nr:]; R.seed(int(-z*10)); rock_at(a+(b-a)*u,z,alt['w'],alt['d'],alt['top'],-1.25,yaw=alt['yaw'],m='stone_wet',lod=0,idx=alt['ix'],keep=True,snow=alt['snow'],tilt=alt['tilt'],gl=-.62,wet=-.5); R.setstate(st); _recent[:]=rc
        else: rock_at(a+(b-a)*u,z,w,w*R.uniform(.7,.95),-.6+top,-1.25,m='stone_wet',lod=0 if w>.5 else 1,snow=1.35 if sn else 0,tilt=6,gl=-.6,wet=-.6+R.uniform(.06,.12)); n+=1
        if w>.6: w3=w*R.uniform(.28,.42); rock_at(a+(b-a)*u+R.choice([-1,1])*w*.62,z+R.uniform(-.3,.3),w3,w3*.8,-.6+R.uniform(.03,.14),-1.05,m='stone_wet',lod=1,snow=0)
    for _ in range(15):
        z=-R.uniform(15,34); a,b=lerp_line(RL,z),lerp_line(RR,z); w=R.uniform(.4,1.3); br=-18.<z<-15.; rock_at(a+(b-a)*R.uniform(.12,.88),z,w,w*R.uniform(.65,.95),-.6+R.uniform(.12,.42)*(.6 if br else 1),-1.3,m='stone_wet',lod=1 if z>-22 else 2,snow=1.4 if R.random()<.75 else 0,tilt=6,gl=-.6)
def bank():
    """中央雪岸：成群、被雪半埋的石頭。"""
    n=0
    for _ in range(400):
        if n>=26: break
        z=-R.uniform(2.2,13.5); x=lerp_line(RR,z)+R.uniform(.9,2.6); w=R.choice([R.uniform(.3,.55),R.uniform(.5,1.0)])
        if min(sdist([(x,z)],PU)[0],sdist([(x,z)],PL)[0])<1.0+w*.4 or not free(x,z,w*.6) or any(math.hypot(x-r[2],-z-r[3])<(w*.5+r[4])*.62 for r in ROCKS): continue
        if 1.7>x>-3 and z<-10.8 and abs(z+11.9-(x-.3)*0)<.0: continue
        rock_at(x,z,w,w*R.uniform(.65,.95),.86+R.uniform(0,.16)+w*.12,-.1,m='stone_dark',lod=0 if w>.6 else 1,snow=1.5); n+=1
# ---------------------------------------------------------------- 積雪（高度場，厚度依離溫泉距離變化）
def snow_cluster(rs,res,seed):
    V=[];F=[];o=0
    for v,f,*_ in rs: V.append(v); F.append(f+o); o+=len(v)
    V=np.concatenate(V); F=np.concatenate(F); bvh=BVHTree.FromPolygons(V.tolist(),F.tolist()); lo,hi=V.min(0),V.max(0); pad=res*3; xs=np.arange(lo[0]-pad,hi[0]+pad,res); ys=np.arange(lo[1]-pad,hi[1]+pad,res); H=np.full((len(ys),len(xs)),np.nan); S=np.zeros(H.shape); dn=Vector((0,0,-1)); zt=hi[2]+1
    for v,f,cx,cy,r,s in rs:
        i0,i1=np.searchsorted(xs,(v[:,0].min(),v[:,0].max())); j0,j1=np.searchsorted(ys,(v[:,1].min(),v[:,1].max()))
        for j in range(j0,min(j1+1,len(ys))):
            for i in range(i0,min(i1+1,len(xs))):
                if S[j,i]==0:
                    h=bvh.ray_cast(Vector((xs[i],ys[j],zt)),dn)
                    if h[0] is not None: H[j,i]=h[0].z
                S[j,i]=max(S[j,i],s if not isinstance(s,tuple) else (s[0] if (xs[i]-cx)*s[1]+(ys[j]-cy)*s[2]<s[3]+.07*math.sin(xs[i]*9+ys[j]*13) else 0))
    hit=~np.isnan(H); 
    if not hit.any(): return
    X,Y=np.meshgrid(xs,ys); p=np.stack([X,-Y],-1).reshape(-1,2); D=np.minimum(sdist(p,PU),sdist(p,PL)).reshape(X.shape); rng=np.random.default_rng(seed); 
    def ns(sig): q=nd.gaussian_filter(rng.standard_normal(H.shape),sig/res); return q/max(1e-9,np.abs(q).max())
    n1,n2=ns(.18),ns(.06); wt=hit.astype(float); Hz=np.where(hit,np.nan_to_num(H),0); G=lambda a,s:nd.gaussian_filter(a*wt,s)/np.maximum(nd.gaussian_filter(wt,s),1e-6); Hs=G(Hz,.03/res); gy,gx=np.gradient(np.where(hit,Hs,Hs)); slope=np.hypot(gx,gy)/res
    melt=np.clip((D-.5-n1*.16)/.7,0,1)*~((X>-.7)&(X<1.2)&(Y>6.9)&(Y<8.6)); ok=hit&(S>0)&(slope<1.55+n2*.35)&(melt>0)&(H>-.6+.07); ok=nd.binary_closing(ok,iterations=2)&hit&(S>0)&(melt>0)&(slope<2.6); J=max(res*2.6,.09); Hf=np.where(ok,Hz,-1e3); ok&=~(nd.maximum_filter(Hf,3)-Hf>J); k_=max(2,int(round(.075/res))); gy_,gx_=np.ogrid[-k_:k_+1,-k_:k_+1]; ok=nd.binary_opening(ok,structure=gx_**2+gy_**2<=k_**2+.5); lab,k=nd.label(ok)
    if k:
        sz=nd.sum(ok,lab,range(1,k+1)); bad=np.r_[False,np.array(sz)<.02/res**2]; ok&=~bad[lab]
    if not ok.any(): return
    T=.125*np.maximum(S,.5)*(.35+.65*melt)*np.clip(1.4-.55*nd.gaussian_filter(slope*hit,.04/res),.3,1); Rr=np.clip(T*2.1,.06,.3); d=nd.distance_transform_edt(ok)*res; t=np.clip((d-res*.4)/Rr,0,1); th=T*np.sqrt(1-(1-t)**2)*(1+.45*n1+.1*n2); w=ok.astype(float); G2=lambda a,s:nd.gaussian_filter(a*w,s)/np.maximum(nd.gaussian_filter(w,s),1e-6); Zs=G2(Hz,.07/res); top=np.where(ok,np.maximum(Zs*t+Hz*(1-t),Hz)+th,0); top=np.where(ok,np.maximum(G2(top,.03/res),Hz+.004),0)
    gy,gx=np.gradient(nd.gaussian_filter(d,1.2)); g=np.hypot(gx,gy)+1e-9; e=np.clip(1-d/Rr,0,1); ov=.05*Rr*e*e; js,is_=np.nonzero(ok); idx=-np.ones(ok.shape,int); idx[js,is_]=np.arange(len(js)); PX=X-gx/g*ov; PY=Y-gy/g*ov; v=np.stack([PX[ok],PY[ok],top[ok]],1); q=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4); q=q[(q>=0).all(1)]; q=q[np.ptp(v[q][:,:,2],axis=1)<J*2+.12]
    # 邊界：平滑後往內往下收，做成圓唇
    e_=np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,3]],q[:,[3,0]]]); key=np.sort(e_,1); u,inv,cnt=np.unique(key[:,0]*len(v)+key[:,1],return_inverse=True,return_counts=True); bd=e_[cnt[inv.ravel()]==1]
    if not len(bd): return
    bv=np.unique(bd); 
    for _ in range(4):
        a=np.zeros_like(v); c=np.zeros(len(v)); np.add.at(a,bd[:,0],v[bd[:,1]]); np.add.at(a,bd[:,1],v[bd[:,0]]); np.add.at(c,bd[:,0],1); np.add.at(c,bd[:,1],1); v[bv]=v[bv]*.5+a[bv]/c[bv][:,None]*.5
    ii=np.stack([js,is_],1); inn=np.stack([gx[ok]/g[ok],gy[ok]/g[ok]],1); base=len(v); rows=[v]; prev=bv; F4=[q]; mp=-np.ones(len(v),int); mp[bv]=np.arange(len(bv)); Tb=T[ok][bv]
    for r,(a,b) in enumerate(((.02,-.16),(.22,-.42),(.7,-.75))):
        nv=v[bv].copy(); nv[:,:2]+=inn[bv]*(Tb*a)[:,None]; nv[:,2]+=Tb*b; o0=(lambda e:e) if r==0 else (lambda e,b0=base+(r-1)*len(bv):b0+mp[e]); o1=base+r*len(bv); F4.append(np.stack([o0(bd[:,1]),o0(bd[:,0]),o1+mp[bd[:,0]],o1+mp[bd[:,1]]],1)); rows.append(nv)
    v=np.concatenate(rows); q=np.concatenate(F4); used=np.unique(q); rm=-np.ones(len(v),int); rm[used]=np.arange(len(used)); v=v[used]; q=rm[q]; f=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); ACC.add('snow',v,f,boxuv(v,f,(0,0)) if np.hypot(v[:,0]+.35,v[:,1]-5.5).min()<4 else v[f][:,:,:2]*1.)
def snow():
    rs=[r for r in ROCKS]; n=len(rs); par=list(range(n))
    def fnd(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for i in range(n):
        for j in range(i): 
            if math.hypot(rs[i][2]-rs[j][2],rs[i][3]-rs[j][3])<(rs[i][4]+rs[j][4])*.8 and (math.hypot(*rs[i][2:4])>14)==(math.hypot(*rs[j][2:4])>14): par[fnd(i)]=fnd(j)
    C={}
    for i in range(n): C.setdefault(fnd(i),[]).append(rs[i])
    for k,(a,c) in enumerate(C.items()): snow_cluster(c,.075 if min(math.hypot(r[2],r[3]) for r in c)>14 else (.03 if min(r[3] for r in c)<9 else .042),k)
    log('snow clusters',len(C))
def spouts(world):
    p=ROOT+'/public/data/spouts.json'; old=[s for s in(json.load(open(p)) if os.path.exists(p) else []) if s['frame']!='world']; json.dump(world+old,open(p,'w'),indent=1)
def shoot(which=None):
    warm=(1,.55,.22); lights=[(( 2.9,10.2,2.6),260,warm,.15),((1.73,3.75,1.45),22,warm,.05),((-.17,9.1,1.5),30,warm,.05),((-.62,5.5,1.2),9,warm,.05),((4.6,7.5,3.2),160,warm,.2),((.1,4.35,1.15),8,warm,.05),((-.55,7.3,1.2),10,warm,.05),((-2.9,15.2,1.4),40,warm,.05),((-9.9,17.9,1.4),60,warm,.05)]
    tmp=[]
    for poly,y in((PU,YU),(PL,YL),(RIV,-.6)):   # 預覽用水面
        me=bpy.data.meshes.new('w'); me.from_pydata([(a,-b,y) for a,b in poly],[],[tuple(range(len(poly)))]); o=bpy.data.objects.new('w',me); bpy.context.scene.collection.objects.link(o); m=bpy.data.materials.get('_w') or bpy.data.materials.new('_w'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.02,.018,.014,1); b.inputs['Roughness'].default_value=.06; b.inputs['Alpha'].default_value=.75; me.materials.append(m); tmp.append(o)
    # 預覽用雪地
    xs=np.linspace(-14,12,200); ys=np.linspace(-3,36,300); X,Y=np.meshgrid(xs,ys); p=np.stack([X,-Y],-1).reshape(-1,2); dr=sdist(p,RIV); dp=np.minimum(sdist(p,PU),sdist(p,PL)); H=np.where(dr<0,-1.3,-.35+np.clip(dr/1.2,0,1)*1.15); H=H+np.clip(1-sdist(p,PU)/1.6,0,1)*.42*(dr>1.2)*np.clip(sdist(p,PL)/.8,0,1); H=np.where(dp<.35,-.5,H); v=np.c_[X.ravel(),Y.ravel(),H]; idx=np.arange(X.size).reshape(X.shape); q=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1).reshape(-1,4); tmp.append(mk('pvsnow',v,q,v[q][:,:,:2],'snow'))
    S=dict(hero=((0,0,3),(1.6,7,.9),32),wide=((0,0,3),(0,20,2.074),26.7),lip=((1.2,2.6,2.3),(1.05,6.1,1.15),40),left=((-1.4,3.2,2.0),(-3.4,8.5,-.3),32),far=((4.9,9.6,3.1),(1.8,6.5,1.1),28),spout=((1.6,5.6,2.4),(3.6,7.4,1.6),50),tour=((-.35,5.5,2.32),(4.1,9.1,1.42),18.3))
    for k,(c,t,l) in S.items():
        if which and k not in which: continue
        preview(f'shots/models/onsen_{k}.jpg',c,t,lens=l,res=(1000,800),samples=32,style='night',lights=lights,exposure=1.2)
    for o in tmp: bpy.data.objects.remove(o)
if __name__=='__main__':
    for k,fn in enumerate((ring_upper,ring_lower,specials,fillers,river,bank,basins)): R.seed(SEED[k]); _recent.clear(); fn()   # 每段固定種子，改一段不影響其他段
    log('rocks',len(ROCKS))
    snow(); ACC.build('rocks'); mouth=bamboo_spout(); log('built',{m:sum(len(x[1]) for x in L) for m,L in ACC.d.items()})
    lip=(SPILL[0]-.73*.27,-(SPILL[1]+.68*.27))
    spouts([dict(name='iwa_spout',frame='world',**{'from':[round(c,3) for c in mouth]},to_z=YU,dir=[-.866,-.5],width=.066),dict(name='iwa_spill',frame='world',**{'from':[round(lip[0],3),round(lip[1],3),YU-.02]},to_z=YL,dir=[-.73,-.68],width=.4)])
    export('rocks_world'); log('TRIS',sum(len(x[1]) for L in ACC.d.values() for x in L))
    if len(sys.argv)>1: shoot(None if sys.argv[1]=='all' else sys.argv[1].split(','))
