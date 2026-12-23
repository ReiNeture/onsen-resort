"""間接光探針體積烘焙（Cycles）。輸出 public/data/gi_a.bin、gi_b.bin、gi.json、shots/bake/gi_slice.png。
用法：python tools/bake_gi.py [a] [b]    truth.py 會 import 這裡的 build_scene()。"""
import sys,os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib'))
from onsen import *
import struct,contextlib
D=ROOT+'/public/data/'; J=lambda n: json.load(open(D+n,encoding='utf8'))
EMI={'washi','shoji','glass','flame','ice','ember'}                    # 烘焙時不存在的面（燈在裡面）
C4=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))                  # three → Blender
t2b=lambda p: Vector((p[0],-p[2],p[1]))
CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}; CN={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def read_glb(name):
    """自製快速 GLB 讀取 → [(材質名, 頂點(Blender 軸), 法線, uv, 三角形)]"""
    b=open(f'{ROOT}/public/models/{name}.glb','rb').read(); n=struct.unpack_from('<I',b,12)[0]; j=json.loads(b[20:20+n]); B=memoryview(b)[28+n:]
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; dt=np.dtype(CT[a['componentType']]); c=CN[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride') or dt.itemsize*c
        if st==dt.itemsize*c: r=np.frombuffer(B,dt,a['count']*c,o).reshape(-1,c)
        else: r=np.lib.stride_tricks.as_strided(np.frombuffer(B,'u1',offset=o)[:st*(a['count']-1)+dt.itemsize*c],(a['count'],dt.itemsize*c),(st,1)).copy().view(dt).reshape(-1,c)
        return r.astype(np.float64)/np.iinfo(dt).max if a.get('normalized') else r
    out=[]
    def walk(i,M):
        nd=j['nodes'][i]
        if 'matrix' in nd: L=Matrix(np.array(nd['matrix']).reshape(4,4).T.tolist())
        else: q=nd.get('rotation',[0,0,0,1]); L=Matrix.LocRotScale(Vector(nd.get('translation',(0,0,0))),Quaternion((q[3],q[0],q[1],q[2])),Vector(nd.get('scale',(1,1,1))))
        M=M@L
        if 'mesh' in nd:
            A=np.array(C4@M); R=np.array((C4@M).to_3x3().inverted_safe().transposed())
            for p in j['meshes'][nd['mesh']]['primitives']:
                at=p['attributes']; v=acc(at['POSITION'])@A[:3,:3].T+A[:3,3]; no=acc(at['NORMAL'])@R.T if 'NORMAL' in at else None; uv=acc(at['TEXCOORD_0']).astype(np.float32) if 'TEXCOORD_0' in at else None
                f=acc(p['indices']).reshape(-1,3).astype(np.int32) if 'indices' in p else np.arange(len(v),dtype=np.int32).reshape(-1,3); m=j['materials'][p['material']]['name'] if 'material' in p else 'stone_dark'
                out.append((m.split('.')[0],v,no,uv,f))
        for c in nd.get('children',[]): walk(c,M)
    for r in j['scenes'][j.get('scene',0)]['nodes']: walk(r,Matrix())
    return out
def mesh(name,parts,matf,full=False):
    me=bpy.data.meshes.new(name); V=np.concatenate([p[1] for p in parts]); off=np.cumsum([0]+[len(p[1]) for p in parts]); F=np.concatenate([p[4]+o for p,o in zip(parts,off)]); mi=np.concatenate([np.full(len(p[4]),i,np.int32) for i,p in enumerate(parts)])
    me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype=np.int32))
    for p in parts: me.materials.append(matf(p[0]))
    me.polygons.foreach_set('material_index',mi); me.update(calc_edges=True)
    if full:
        me.polygons.foreach_set('use_smooth',np.ones(len(F),bool)); uv=me.uv_layers.new(name='UVMap'); U=np.concatenate([p[3] if p[3] is not None else np.zeros((len(p[1]),2),np.float32) for p in parts]); U=np.stack([U[:,0],1-U[:,1]],1); uv.data.foreach_set('uv',U[F.ravel()].astype(np.float32).ravel())
        if all(p[2] is not None for p in parts): N=np.concatenate([p[2] for p in parts]); N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); me.normals_split_custom_set_from_vertices(N.astype(np.float32).tolist())
    return me
def smat(n):
    """GI 用純漫射材質（材質契約的平均反照率）"""
    m=bpy.data.materials.get('gi_'+n)
    if m: return m
    m=bpy.data.materials.new('gi_'+n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); d=nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(*hexlin(MATS[n][2] if n in MATS else '#5a534b'),1); nt.links.new(d.outputs[0],o.inputs[0]); return m
def inst_mat(l):
    """[x,y,z,yaw,scale,高度比,rx,rz] three（Euler XYZ）→ Blender 矩陣"""
    l=list(l)+[None]*8; s=l[4] or 1; R=Matrix.Rotation(l[6] or 0,4,'X')@Matrix.Rotation(l[3] or 0,4,'Y')@Matrix.Rotation(l[7] or 0,4,'Z'); M=Matrix.Translation(l[:3])@R@Matrix.Diagonal((s,(l[5] or 1)*s,s,1)); return C4@M@C4.inverted()
def heights():
    T=J('terrain.json'); return T,np.fromfile(D+'core.f32','<f4').reshape(T['nz'],T['nx'])
def ground(x,z):
    T,H=heights(); fx=(x-T['x0'])/T['res']; fz=(z-T['z0'])/T['res']; i,k=int(fx),int(fz); a,b=fx-i,fz-k; return (H[k,i]*(1-a)+H[k,i+1]*a)*(1-b)+(H[k+1,i]*(1-a)+H[k+1,i+1]*a)*b
MODELS=['main','wing','interior','rocks_world','bridge','hinoki','terrace','ashiyu','gate']
def build_scene(full=False,lod=None,extra=(),skip=()):
    """共用場景。full=False：烘焙用（純漫射、去掉發光/透明面與燈具遮光框）；full=True：truth 用（完整材質）。"""
    t0=time.time(); reset(); sc=bpy.context.scene; L=LAYOUT; dump=J('scene_dump.json'); matf=mat if full else smat; objs=[]
    LP=np.array([t2b(l['p'])[:] for l in dump['lights'] if l['kind'] in('ceiling','andon','window','hanging','chochin')])
    def add(name,file,Ms):
        try: parts=read_glb(file)
        except FileNotFoundError: print('缺模型',file); return
        if not full:
            parts=[p for p in parts if p[0] not in EMI]
            if name in('main','wing','interior'):   # 引擎裡室內燈不被自己的燈框遮，拿掉燈具框板
                W=np.array(Ms[0]); q=[]
                for p in parts:
                    if p[0] in('wood_black','lacquer_black','iron'):
                        w=p[1]@W[:3,:3].T+W[:3,3]; near=np.zeros(len(w),bool)
                        for c in LP: near|=((w-c)**2).sum(1)<.33**2
                        keep=~near[p[4]].all(1); p=(*p[:4],p[4][keep])
                    q.append(p)
                parts=q
        parts=[p for p in parts if len(p[4])]
        if not parts: return
        me=mesh(name,parts,matf,full)
        for M in Ms: o=bpy.data.objects.new(name,me); o.matrix_world=M; sc.collection.objects.link(o); objs.append(o)
    for n in MODELS:
        if n not in skip: add(n,n,[Matrix() if n=='rocks_world' else frame_mat('main' if n=='interior' else n)])
    fm=lambda pos,yaw: Matrix.Translation(t2b(pos))@Matrix.Rotation(math.radians(yaw),4,'Z')
    add('sign','sign',[fm(L['sign']['pos'],L['sign']['yaw'])]); hp=L['hero_pine']['pos']; add('hero_pine','hero_pine',[fm((hp[0],ground(hp[0],hp[2])-.08,hp[2]),20)])
    for n,fr in extra: add(n,n,[fr])
    for n,l in J('inst.json').items():
        lo=os.path.exists(f'{ROOT}/public/models/{n}_lod.glb') and (n.startswith(('cedar','bare')) or not full); add(n,n+('_lod' if lo else ''),[inst_mat(i) for i in l])
    T,H=heights(); nx,nz=T['nx'],T['nz']; X,Zz=np.meshgrid(T['x0']+np.arange(nx)*T['res'],T['z0']+np.arange(nz)*T['res']); V=np.stack([X,-Zz,H],-1).reshape(-1,3); k=(np.arange(nz-1)[:,None]*nx+np.arange(nx-1)[None]).ravel(); F=np.concatenate([np.stack([k,k+nx,k+nx+1],1),np.stack([k,k+nx+1,k+1],1)]).astype(np.int32)
    gy,gx=np.gradient(H,T['res']); No=np.stack([-gx,gy,np.ones_like(gx)],-1).reshape(-1,3); me=mesh('terrain',[('snow',V,No,V[:,:2].astype(np.float32),F)],matf,full); o=bpy.data.objects.new('terrain',me); sc.collection.objects.link(o)
    for l in dump['lights']:
        d=bpy.data.lights.new('pt','POINT'); d.color=l['c']; d.energy=4*math.pi*l['I']; d.shadow_soft_size=.03; o=bpy.data.objects.new('pt',d); o.location=t2b(l['p']); sc.collection.objects.link(o)
    s=bpy.data.lights.new('moon','SUN'); s.energy=.85; s.color=(.50,.66,1); s.angle=.01; o=bpy.data.objects.new('moon',s); o.rotation_euler=t2b(dump['moonDir']).to_track_quat('Z','Y').to_euler(); sc.collection.objects.link(o)
    w=bpy.data.worlds.new('sky'); w.use_nodes=True; sc.world=w; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(.125,.165,.25,1); bg.inputs[1].default_value=1.45*.5
    if not bg.outputs[0].links: wo=w.node_tree.nodes.get('World Output') or w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(bg.outputs[0],wo.inputs[0])
    bpy.context.view_layer.update(); print('scene',round(time.time()-t0,1),'s',len(bpy.data.objects),'objs',sum(len(m.polygons) for m in bpy.data.meshes),'tris',flush=True); return dump
# ---------------------------------------------------------------- 探針
VOL={'a':dict(min=(-3.5,0.,-8.1),max=(10.,3.3,.1),n=(55,14,34),frame='main',spp=2048),'b':dict(min=(-28.,-.8,-40.),max=(20.,10.,4.),n=(81,19,74),frame='world',spp=512)}
DIRS=[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]     # three 軸；frame 不是 world 時是該 frame 的本地軸（引擎用本地法線取樣）
def probes(v):
    ax=[np.linspace(v['min'][i],v['max'][i],v['n'][i]) for i in range(3)]; zz,yy,xx=np.meshgrid(ax[2],ax[1],ax[0],indexing='ij'); P=np.stack([xx,-zz,yy],-1).reshape(-1,3)
    if v['frame']!='world': M=np.array(frame_mat(v['frame'])); P=P@M[:3,:3].T+M[:3,3]
    V=[]
    for d in DIRS:
        n=t2b(d) if v['frame']=='world' else frame_mat(v['frame']).to_3x3()@t2b(d); a=n.orthogonal().normalized(); b=n.cross(a); tri=np.array([(a*math.cos(t)+b*math.sin(t))[:] for t in(0,2.0944,4.1888)])*.0006; V.append((P[:,None]+tri[None]).reshape(-1,3))
    V=np.concatenate(V).astype(np.float32); n=len(V)//3; me=bpy.data.meshes.new('probe'); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(len(V)); me.loops.foreach_set('vertex_index',np.arange(len(V),dtype=np.int32)); me.polygons.add(n); me.polygons.foreach_set('loop_start',np.arange(0,len(V),3,dtype=np.int32)); me.update(calc_edges=True)
    c=me.color_attributes.new('gi','FLOAT_COLOR','CORNER'); me.color_attributes.active_color=c; m=bpy.data.materials.new('white'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o_=nt.nodes.new('ShaderNodeOutputMaterial'); df=nt.nodes.new('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value=(1,1,1,1); nt.links.new(df.outputs[0],o_.inputs[0]); me.materials.append(m)
    o=bpy.data.objects.new('probe',me); bpy.context.scene.collection.objects.link(o); o.visible_diffuse=o.visible_glossy=o.visible_transmission=o.visible_shadow=o.visible_volume_scatter=False; return o
def bake(o,spp,flt,cpu=False):
    sc=cycles(spp,(64,64)); cy=sc.cycles; cy.max_bounces=5; cy.diffuse_bounces=5; cy.sample_clamp_indirect=6.; cy.use_adaptive_sampling=False; cy.use_denoising=False; cy.caustics_reflective=cy.caustics_refractive=False; cy.seed=3
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; sc.render.bake.target='VERTEX_COLORS'
    if cpu: sc.cycles.device='CPU'      # 便宜的背面測試用 CPU，不佔 GPU 鎖
    with (contextlib.nullcontext() if cpu else GpuLock()): t=time.time(); bpy.ops.object.bake(type='DIFFUSE',pass_filter=flt,margin=0,use_clear=True,target='VERTEX_COLORS'); t=time.time()-t
    print('bake',spp,'spp',round(t,1),'s',time.strftime('%H:%M:%S'),flush=True); c=o.data.color_attributes['gi']; a=np.empty(len(c.data)*4,np.float32); c.data.foreach_get('color',a); time.sleep(0 if cpu else 5); return a.reshape(-1,3,4)[...,:3].mean(1)
def backface_mode(on,keep={}):
    """on：所有場景材質改成『背面發光』、關燈，用來量每個探針看到多少背面（=埋在實體內）"""
    sc=bpy.context.scene; bg=sc.world.node_tree.nodes['Background']
    for l in bpy.data.lights: 
        if on: keep[l.name]=l.energy; l.energy=0
        else: l.energy=keep[l.name]
    bg.inputs[1].default_value=0 if on else 1.45*.5
    for m in bpy.data.materials:
        if not m.name.startswith('gi_'): continue
        nt=m.node_tree; out=nt.nodes['Material Output']; e=nt.nodes.get('Emission')
        if on:
            if not e: e=nt.nodes.new('ShaderNodeEmission'); g=nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(g.outputs['Backfacing'],e.inputs[1])
            nt.links.new(e.outputs[0],out.inputs[0])
        else: nt.links.new(nt.nodes['Diffuse BSDF'].outputs[0],out.inputs[0])
def fill(A,bad):
    """A:(6,z,y,x,3) 無效點用鄰近有效值往外擴，再做輕微 3D 平滑"""
    from scipy import ndimage as nd
    ok=~bad; w=ok.astype(np.float32); A=np.where(ok[None,...,None],A,0)
    for it in range(60):
        if w.min()>0: break
        ww=nd.uniform_filter(w,3,mode='nearest'); new=(w==0)&(ww>1e-6)
        for d in range(6):
            for c in range(3): s=nd.uniform_filter(A[d,...,c]*w,3,mode='nearest'); A[d,...,c]=np.where(new,s/np.maximum(ww,1e-6),A[d,...,c])
        w=np.where(new,1,w)
    k=np.array([1,5,1])/7.; W=np.where(ok,1.,.35)
    for a in range(3): W=nd.convolve1d(W,k,axis=a,mode='nearest')
    B=A*np.where(ok,1.,.35)[None,...,None]
    for a in range(3): B=nd.convolve1d(B,k,axis=a+1,mode='nearest')
    return B/W[None,...,None]
def run(which):
    build_scene(False); out={}
    for k in which:
        v=VOL[k]; nx,ny,nz=v['n']; o=probes(v); backface_mode(True); Bf=bake(o,12,{'DIRECT','INDIRECT'},cpu=True).reshape(6,nz,ny,nx,3)[...,0]; backface_mode(False); A=bake(o,v['spp'],{'INDIRECT'}).reshape(6,nz,ny,nx,3); bpy.data.objects.remove(o)
        bad=(Bf.mean(0)>.30)|((Bf>.6).sum(0)>=3); raw=A.copy(); np.savez_compressed(f'{ROOT}/tools/raw/gi_{k}_raw.npz',A=A,Bf=Bf); A=np.maximum(fill(A,bad),0); L_=A.mean((0,-1)); print(f'vol {k}: 探針 {nx*ny*nz} 無效 {bad.mean():.1%} min {L_.min():.5f} median {np.median(L_):.5f} max {L_.max():.4f}  nan {np.isnan(A).sum()}',flush=True)
        R=np.ones((6,nz,ny,nx,4),np.float16); R[...,:3]=np.minimum(A,60).astype(np.float16); R.astype('<f2').tofile(f'{D}gi_{k}.bin'); out[k]=(A,bad)
        p=D+'gi.json'; g=json.load(open(p)) if os.path.exists(p) else {}; g={q:x for q,x in g.items() if q in('a','b')}; g[k]=dict(n=list(v['n']),min=list(v['min']),max=list(v['max']),frame=v['frame']); json.dump(g,open(p,'w'))
    slices()
def slices():
    from PIL import Image,ImageDraw
    os.makedirs(ROOT+'/shots/bake',exist_ok=True); g=J('gi.json'); ims=[]
    for k,hs in(('a',(1.5,)),('b',(1.6,2.8))):
        if k not in g: continue
        nx,ny,nz=g[k]['n']; A=np.fromfile(f'{D}gi_{k}.bin','<f2').reshape(6,nz,ny,nx,4)[...,:3].astype(np.float32).mean(0)
        for h in hs:
            y0,y1=g[k]['min'][1],g[k]['max'][1]; j=round((h-y0)/(y1-y0)*(ny-1)); a=A[:,j]; a=np.clip(a*(4. if k=='a' else 6.),0,None); a=a/(1+a); s=np.clip(np.where(a<.0031,a*12.92,1.055*a**(1/2.4)-.055),0,1); im=Image.fromarray((s*255).astype(np.uint8)).resize((nx*(12 if k=='a' else 8),nz*(12 if k=='a' else 8)),0); ImageDraw.Draw(im).text((6,6),f'{k} y={h}',fill=(255,255,255)); ims.append(im)
    W=max(i.width for i in ims); o=Image.new('RGB',(W,sum(i.height+6 for i in ims)),(40,40,40)); y=0
    for i in ims: o.paste(i,(0,y)); y+=i.height+6
    o.save(ROOT+'/shots/bake/gi_slice.png')
if __name__=='__main__': run([a for a in sys.argv[1:] if a in VOL] or ['a','b'])
