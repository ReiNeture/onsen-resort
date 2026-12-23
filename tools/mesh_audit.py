"""檢查：植物模型的過大三角形、礎石底部與地形的落差。python tools/mesh_audit.py"""
import sys; sys.argv=[sys.argv[0]]; from collision import *
for n in ['bare_tree_1','bare_tree_1_lod','bare_tree_2','bare_tree_2_lod','shrub_snow_1','shrub_snow_1_lod','shrub_snow_2_lod','shrub_snow_3_lod','cedar_near_1','cedar_near_1_lod','cedar_near_2_lod','hero_pine','branch_frame']:
    for m,t in glb(n):
        e=np.linalg.norm(t-np.roll(t,1,1),axis=2).max(1); print(f'{n:20s}{m:12s} tris {len(t):7d} 邊長中位 {np.median(e):.3f} p99 {np.percentile(e,99):.3f} 最大 {e.max():.3f}  >0.18m: {(e>.18).sum()}')
def comps(t):
    q=np.round(t.reshape(-1,3),3); u,i=np.unique(q,axis=0,return_inverse=True); i=i.reshape(-1,3); from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
    a=np.r_[i[:,0],i[:,1]]; b=np.r_[i[:,1],i[:,2]]; k,l=cc(coo_matrix((np.ones(len(a)),(a,b)),(len(u),len(u)))); return [(u[l==j].min(0),u[l==j].max(0)) for j in range(k)]
out=[]
for n in ['main','wing','hinoki','terrace','ashiyu','gate']:
    f=L['frames'][n]; Rm=ry(f['yaw']*D)
    for m,t in glb(n):
        if m!='stone_cut' or n not in('main','wing','hinoki'): continue
        for a,b in comps(t):
            s=b-a
            if not(.12<s[0]<1.0 and .12<s[2]<1.0 and s[1]<1.2): continue
            c=(a+b)/2; w=Rm@np.array([c[0],a[1],c[2]])+f['pos']
            r=max(s[0],s[2])/2; g=min(ground(w[0]+dx*r,w[2]+dz*r) for dx,dz in((1,0),(-1,0),(0,1),(0,-1),(0,0)))
            if w[1]-g>.015: out.append([round(float(v),3) for v in(w[0],w[1],w[2],r,s[1],g)]); print(n,m,'底',w.round(2),'地面 %.2f 懸空 %.2f 半徑 %.2f 高 %.2f'%(g,w[1]-g,r,s[1]))
json.dump(out,open(P+'data/mounds.json','w')); print('懸空礎石',len(out))
