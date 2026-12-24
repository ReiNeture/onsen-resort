"""為重複擺放的模型做遠景減面版 <name>_lod.glb；減面後刪掉離原表面太遠的三角形（細枝合併成的大碎片）"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib'))
from onsen import *
import numpy as np
from mathutils.kdtree import KDTree
R=dict(lantern_a=.07,lantern_b=.06,lantern_c=.08,shrub_snow_1=.24,shrub_snow_2=.24,shrub_snow_3=.24,cedar_near_1=.14,cedar_near_2=.14,bare_tree_1=.42,bare_tree_2=.42,fence=.12,post_lamp=.12,hero_pine=.3)
PLANT=('bare_tree','shrub','cedar_near')
re_paper=lambda s: any(k in s for k in("washi","flame"))
force='--force' in sys.argv
for n,r in R.items():
    p=f'{ROOT}/public/models/{n}.glb'; q=f'{ROOT}/public/models/{n}_lod.glb'
    if not os.path.exists(p) or (not(force and n.startswith(PLANT)) and os.path.exists(q) and os.path.getmtime(q)>os.path.getmtime(p)): continue
    reset(); bpy.ops.import_scene.gltf(filepath=p); obs=[o for o in bpy.data.objects if o.type=='MESH']
    for o in obs:
        nm=o.data.materials[0].name if o.data.materials else ''; k=r if not re_paper(nm) else 1.
        if len(o.data.polygons)*k<60 or k==1: continue
        plant=n.startswith(PLANT)
        if plant and nm.startswith('leaf'): continue
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0004)
        if plant:
            pts=[v.co.copy() for v in bm.verts]+[f.calc_center_median() for f in bm.faces]; kd=KDTree(len(pts)); [kd.insert(c,i) for i,c in enumerate(pts)]; kd.balance(); med=float(np.median([e.calc_length() for e in bm.edges]))
        bm.to_mesh(o.data); bm.free(); m=o.modifiers.new('d','DECIMATE'); m.ratio=max(k,.42) if nm=='snow_twig' else k   # 枝上的小雪團減太多會整團消失
        bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='d')
        if plant:
            bm=bmesh.new(); bm.from_mesh(o.data); lim=max(.035,med*.9); bad=[]
            for f in bm.faces:
                a,b,c=[v.co for v in f.verts][:3]
                if max(kd.find(x)[2] for x in((a+b+c)/3,(a+b)/2,(b+c)/2,(c+a)/2))>lim: bad.append(f)
            print(n,nm,'面',len(bm.faces),'刪碎片',len(bad),'門檻 %.3f'%lim); bmesh.ops.delete(bm,geom=bad,context='FACES'); bm.to_mesh(o.data); bm.free()
    export(n+'_lod',obs)
