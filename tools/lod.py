"""為重複擺放的模型做遠景減面版 <name>_lod.glb；減面後刪掉離原表面太遠的三角形（細枝合併成的大碎片）"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib'))
from onsen import *
from garden import mesh_np
import numpy as np
from mathutils.kdtree import KDTree
# 灌木的遠景版由 build_plants.py 直接產生（針葉抽稀、加寬），不在這裡減面
R=dict(lantern_a=.07,lantern_b=.06,lantern_c=.08,cedar_near_1=.14,cedar_near_2=.14,bare_tree_1=.42,bare_tree_2=.42,fence=.12,post_lamp=.12)
PLANT=('bare_tree','shrub','cedar_near')
re_paper=lambda s: any(k in s for k in("washi","flame"))
force='--force' in sys.argv
def far_cards(o,nm):
    """遠景卡片：抽稀（杉葉留 65%，其餘留 75%），只留網格的外框與中線節點（葉 2×1 格、雪 2×2 格），貼圖座標、法線、深淺照原節點。"""
    me=o.data; g=(2,2) if nm in('leaf_fir','leaf_shrub') else (1,1) if nm=='leaf_pine' else (3,3); k=g[0]*g[1]*2; T=len(me.polygons); assert T%k==0 and all(len(p.vertices)==3 for p in me.polygons),(nm,T,k)
    L=len(me.loops); vi=np.empty(L,np.int32); me.loops.foreach_get('vertex_index',vi); P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3)[vi].reshape(T//k,k*3,3); U=np.empty(L*2,np.float32); me.uv_layers.active.data.foreach_get('uv',U); U=U.reshape(T//k,k*3,2); N=np.empty(L*3,np.float32); me.corner_normals.foreach_get('vector',N); N=N.reshape(T//k,k*3,3)
    ca=me.color_attributes[0] if len(me.color_attributes) else None; C=np.ones((L,4),np.float32)
    if ca: q=np.empty(len(ca.data)*4,np.float32); ca.data.foreach_get('color',q); q=q.reshape(-1,4); C=q if ca.domain=='CORNER' else q[vi]
    C=C.reshape(T//k,k*3,4); s=np.random.default_rng(3).random(T//k)<(.65 if nm=='leaf_fir' else .75); P,U,N,C=P[s],U[s],N[s],C[s]; n=len(P); lo,hi=U.min(1,keepdims=True),U.max(1,keepdims=True); w=(U-lo)/(hi-lo)
    us=(0,1) if nm[0]=='l' else (0,1/3,1); vs=(0,.5,1) if g==(2,2) else (0,1) if g==(1,1) else (0,2/3,1); nd=[(a,b) for b in vs for a in us]; ix=np.stack([np.abs(w-np.array(q)).sum(2).argmin(1) for q in nd],1); r=np.arange(n)[:,None]; W=len(us); F=[(j*W+i,j*W+i+1,(j+1)*W+i+1,(j+1)*W+i) for j in range(len(vs)-1) for i in range(W-1)]
    m=len(nd); F=(np.array(F)[None]+(np.arange(n)*m)[:,None,None]).reshape(-1,4); q=mesh_np(nm,P[r,ix].reshape(-1,3),F,nm,True,U[r,ix].reshape(-1,2)); q.data.normals_split_custom_set_from_vertices(N[r,ix].reshape(-1,3).astype(np.float32))
    if ca: setcol(q.data,C[r,ix].reshape(-1,4))
    q.matrix_world=o.matrix_world; obs[obs.index(o)]=q; bpy.data.objects.remove(o)
for n,r in R.items():
    p=f'{ROOT}/public/models/{n}.glb'; q=f'{ROOT}/public/models/{n}_lod.glb'
    if not os.path.exists(p) or (not(force and n.startswith(PLANT)) and os.path.exists(q) and os.path.getmtime(q)>os.path.getmtime(p)): continue
    reset(); bpy.ops.import_scene.gltf(filepath=p); obs=[o for o in bpy.data.objects if o.type=='MESH']
    for o in list(obs):
        nm=o.data.materials[0].name if o.data.materials else ''; k=r if not re_paper(nm) else 1.
        if len(o.data.polygons)*k<60 or k==1: continue
        plant=n.startswith(PLANT)
        if nm in('leaf_fir','leaf_pine','leaf_shrub','snow_fir','snow_pine','snow_shrub'):      # 透明卡片減面會拆破 → 整張抽掉，每 4 張抽 1 張
            far_cards(o,nm); continue
        if plant and nm.startswith('leaf'): continue
        bm=bmesh.new(); bm.from_mesh(o.data); fine=n.startswith('cedar_near') and nm=='snow_twig'; bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.024 if fine else .0004)   # 杉樹的雪由許多小雪塊組成，減面器減不下去：先把 2.4 cm 內的頂點併起來（15 m 外約 1.5 像素）
        if plant:
            pts=[v.co.copy() for v in bm.verts]+[f.calc_center_median() for f in bm.faces]; kd=KDTree(len(pts)); [kd.insert(c,i) for i,c in enumerate(pts)]; kd.balance(); med=float(np.median([e.calc_length() for e in bm.edges]))
        bm.to_mesh(o.data); bm.free(); m=o.modifiers.new('d','DECIMATE'); m.ratio=(.62 if fine else max(k,.30)) if nm=='snow_twig' else k   # 枝上的小雪團減太多會整團消失
        bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='d')
        if plant:
            bm=bmesh.new(); bm.from_mesh(o.data); lim=max(.035,med*.9); bad=[]
            for f in bm.faces:
                a,b,c=[v.co for v in f.verts][:3]
                if max(kd.find(x)[2] for x in((a+b+c)/3,(a+b)/2,(b+c)/2,(c+a)/2))>lim: bad.append(f)
            print(n,nm,'面',len(bm.faces),'刪碎片',len(bad),'門檻 %.3f'%lim); bmesh.ops.delete(bm,geom=bad,context='FACES'); bm.to_mesh(o.data); bm.free()
    export(n+'_lod',obs)
