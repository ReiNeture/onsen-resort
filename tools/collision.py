"""把所有模型+地形體素化成 public/data/occ.u8（0.2 m），給自由視角碰撞與導覽淨空檢查用。python tools/collision.py"""
import json,struct,os,math,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P=R+'/public/'; L=json.load(open(P+'data/layout.json',encoding='utf8')); T=json.load(open(P+'data/terrain.json',encoding='utf8'))
CT={5120:'i1',5121:'u1',5122:'i2',5123:'u2',5125:'u4',5126:'f4'}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
SKIP={'ice','flame','snow_dust'}
def glb(n):
    p=P+f'models/{n}.glb'
    if not os.path.exists(p): return []
    b=open(p,'rb').read(); l=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+l]); bn=b[28+l:]
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); c=NC[a['type']]; d=np.dtype('<'+CT[a['componentType']]); st=v.get('byteStride',0)
        if st and st!=d.itemsize*c: return np.lib.stride_tricks.as_strided(np.frombuffer(bn,d,offset=o),(a['count'],c),(st,d.itemsize)).copy()
        return np.frombuffer(bn,d,a['count']*c,o).reshape(-1,c)
    out=[]
    def walk(k,M):
        nd=j['nodes'][k]; m=np.eye(4)
        if 'matrix' in nd: m=np.array(nd['matrix']).reshape(4,4).T
        else:
            x,y,z,w=nd.get('rotation',[0,0,0,1]); m[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*np.array(nd.get('scale',[1,1,1])); m[:3,3]=nd.get('translation',[0,0,0])
        M=M@m
        if 'mesh' in nd:
            for p in j['meshes'][nd['mesh']]['primitives']:
                mat=j['materials'][p['material']]['name'].split('.')[0]
                if mat in SKIP: continue
                v=acc(p['attributes']['POSITION'])@M[:3,:3].T+M[:3,3]; out.append((mat,v[acc(p['indices']).ravel()].reshape(-1,3,3)))
        for c in nd.get('children',[]): walk(c,M)
    for k in j['scenes'][0]['nodes']: walk(k,np.eye(4))
    return out
def samples(t,d):
    """三角形表面取樣，間距約 d"""
    e=np.linalg.norm(t-np.roll(t,1,1),axis=2).max(1); n=np.clip(np.ceil(e/d).astype(int),1,80); o=[]
    for k in np.unique(n):
        q=t[n==k]; a,b=np.meshgrid(np.arange(k+1),np.arange(k+1)); m=(a+b)<=k; u=a[m]/k; v=b[m]/k; w=1-u-v
        for i in range(0,len(q),20000): s=q[i:i+20000]; o.append((s[:,None,0]*w[None,:,None]+s[:,None,1]*u[None,:,None]+s[:,None,2]*v[None,:,None]).reshape(-1,3))
    return np.concatenate(o)
res=.2; x0,y0,z0=-32,-1.,-45; nx,ny,nz=285,70,280; occ=np.zeros((nz,ny,nx),np.uint8); H=np.fromfile(P+'data/core.f32','<f4').reshape(T['nz'],T['nx'])
near=[]; pp=R+'/shots/dbg/path.json'; PATH=json.load(open(pp,encoding='utf8')) if os.path.exists(pp) else []
PV=np.array([q[1:4] for q in PATH]) if PATH else np.zeros((0,3)); mask=np.zeros((nz//3+2,ny//3+2,nx//3+2),bool)
for q in PV:
    i=((q-[x0,y0,z0])/.6).astype(int); mask[max(0,i[2]-1):i[2]+2,max(0,i[1]-1):i[1]+2,max(0,i[0]-1):i[0]+2]=1
NAME=''
def put(p,k=1):
    if len(PV):
        i=np.floor((p-[x0,y0,z0])/.6).astype(int); m=((i>=0)&(i<[mask.shape[2],mask.shape[1],mask.shape[0]])).all(1); q=p[m]; i=i[m]; h=mask[i[:,2],i[:,1],i[:,0]]; near.append((NAME,q[h]))
    i=np.floor((p-[x0,y0,z0])/res).astype(int); m=((i>=0)&(i<[nx,ny,nz])).all(1); i=i[m]; occ[i[:,2],i[:,1],i[:,0]]=k
def ry(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def ground(x,z): return float(H[int((z-T['z0'])/T['res']),int((x-T['x0'])/T['res'])])
D=math.pi/180
if __name__=='__main__':
    for n,f in [('main','main'),('wing','wing'),('interior','main'),('rocks_world',None),('bridge','bridge'),('hinoki','hinoki'),('terrace','terrace'),('ashiyu','ashiyu'),('gate','gate')]:
        fr=L['frames'][f] if f else {'pos':[0,0,0],'yaw':0}; g=glb(n); c=0
        for mat,t in g: NAME=n+':'+mat; s=samples(t,.1); put(s@ry(fr['yaw']*D).T+fr['pos']); c+=len(s)
        print(n,c)
    inst=json.load(open(P+'data/inst.json',encoding='utf8')) if os.path.exists(P+'data/inst.json') else {}
    for n,ls in inst.items():
        g=[(m,samples(t,.12)) for m,t in glb(n)]
        for l in ls:
            s=l[4] if len(l)>4 else 1
            for m,p in g: NAME=n+':'+m; put((p*s)@ry(l[3]).T+[l[0],l[1],l[2]])
        print(n,'x',len(ls))
    X=np.arange(nx)*res+x0+res/2; Z=np.arange(nz)*res+z0+res/2
    for k,z in enumerate(Z):
        for i,x in enumerate(X):
            a,b=(x-T['x0'])/T['res'],(z-T['z0'])/T['res']
            if 0<=a<T['nx'] and 0<=b<T['nz']: occ[k,:max(0,int((H[int(b),int(a)]-y0)/res)+1),i]|=2
    occ.tofile(P+'data/occ.u8'); json.dump(dict(res=res,x0=x0,y0=y0,z0=z0,nx=nx,ny=ny,nz=nz),open(P+'data/occ.json','w')); print('occ',occ.shape,(occ>0).mean())

    # 導覽淨空：每 0.25 秒離任何表面 >= 0.3 m
    if len(PV):
        bad=[]; mn=9
        for q in PATH:
            c=np.array(q[1:4]); best=(9,'')
            for n,p in near:
                if len(p)==0: continue
                d=np.sqrt(((p-c)**2).sum(1).min()); best=min(best,(float(d),n))
            g=c[1]-ground(c[0],c[2]); best=min(best,(g,'地面')); mn=min(mn,best[0])
            if best[0]<.3: bad.append((q[0],q[7],[round(float(v),2) for v in c],round(best[0],2),best[1]))
        print('導覽取樣',len(PATH),'點，最小淨空 %.2f m，不足 0.3 m：%d 點'%(mn,len(bad)))
        for b in bad: print(*b)
