"""雪地高度場。輸出 public/data/{core.f32,outer.f32,site.u8,terrain.json}；並提供 height(x,z) 給其他工具。"""
import json, math, os, numpy as np
from scipy import ndimage as nd
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); L=json.load(open(ROOT+'/public/data/layout.json'))
X0,X1,Z0,Z1,RES=-32,25,-45,11,0.125
def seg_dist(px,pz,poly,vals=None,closed=False):
    P=np.array(poly,float); best=np.full(px.shape,1e9); val=np.zeros(px.shape); n=len(P)
    for i in range(n if closed else n-1):
        a,b=P[i],P[(i+1)%n]; d=b-a; t=np.clip(((px-a[0])*d[0]+(pz-a[1])*d[1])/(d@d+1e-9),0,1); q=np.hypot(px-a[0]-t*d[0],pz-a[1]-t*d[1]); m=q<best; best=np.where(m,q,best)
        if vals is not None: val=np.where(m,vals[i]+(vals[(i+1)%n]-vals[i])*t,val)
    return (best,val) if vals is not None else best
def inside(px,pz,poly):
    P=poly; c=np.zeros(px.shape,bool); j=len(P)-1
    for i in range(len(P)):
        xi,zi=P[i]; xj,zj=P[j]; c^=((zi>pz)!=(zj>pz))&(px<(xj-xi)*(pz-zi)/(zj-zi+1e-12)+xi); j=i
    return c
def sdf(px,pz,poly): d=seg_dist(px,pz,poly,closed=True); return np.where(inside(px,pz,poly),-d,d)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
_G={}
def vnoise(x,z,scale,seed=0):
    g=_G.setdefault(seed,nd.gaussian_filter(np.random.default_rng(seed).standard_normal((512,512)),1.,mode='wrap')); g=g/g.std(); return nd.map_coordinates(g,[(z/scale*4)%512,(x/scale*4)%512],order=1,mode='grid-wrap')
def fbm(x,z,s,seed=0,o=4): return sum(vnoise(x,z,s/2**i,seed+i)/2**i for i in range(o))/2
def local(x,z,fr):
    f=L['frames'][fr]; a=math.radians(f['yaw']); dx,dz=x-f['pos'][0],z-f['pos'][2]; c,s=math.cos(a),math.sin(a); return dx*c-dz*s, -(dx*s+dz*c)   # (本地x, 本地d往內)
def rect(lx,ld,x0,x1,d0,d1): qx=np.maximum(x0-lx,lx-x1); qd=np.maximum(d0-ld,ld-d1); return np.where((qx<0)&(qd<0),np.maximum(qx,qd),np.hypot(np.maximum(qx,0),np.maximum(qd,0)))
river=L['river']['right']+L['river']['left'][::-1]
def build(x,z,detail=True):
    dr=sdf(x,z,river); right=seg_dist(x,z,L['river']['right'])<seg_dist(x,z,L['river']['left'])
    h=.62+.18*fbm(x,z,7,1); h=np.where(right,h+.25*ss(1.,4,dr),h)
    # 旅館平台
    mx,md=local(x,z,'main'); plat=rect(mx,md,-3.6,19,-2.1,9.5); wx,wd=local(x,z,'wing'); plat=np.minimum(plat,rect(wx,wd,-.6,7,-1.2,8)); h=np.where(right,h+(1.52-h)*ss(2.6,.2,plat),h)
    hk=rect(*local(x,z,'hinoki'),-3.4,3.4,-3.2,3); h=np.where(right,h+(1.5-h)*ss(2.5,.3,hk),h)
    # 山坡
    ax=np.degrees(np.arctan2(x,-z+1e-6)); R=np.hypot(x,z); back=-z
    D=np.maximum.reduce([x-19.5,-28-x,np.minimum(-z-43,60)*ss(-7,3,x),np.zeros_like(x)]); cx=np.interp(z,[-110,-75,-52,-36,-22],[-18.5,-16.5,-9.5,-7,-7]); D=np.maximum(D,(np.abs(x-cx)-(7+.12*np.maximum(0,-43-z)))*ss(-34,-62,z))
    D=np.where(z>6,np.maximum(D,0),D); nn=fbm(x,z,42,7,5); hill=.62*D*(1+.35*nn)+1.6*np.minimum(D,6)/6*np.maximum(0,.5+nn)
    cap=np.interp(ax,[-180,-60,-36,-29,-22,-16,-10,-5,2,7,14,30,60,180],[14,20,23.5,22.6,20,17.5,16.2,15.2,15.0,17,20,22,20,14]); ridge=np.tan(np.radians(cap+1.1*vnoise(x,z,26,31)))*np.minimum(R,150)+2
    k=6.; near=-k*np.logaddexp(-hill/k,-ridge/k)
    near=np.where(R>150,near-(R-150)*.35,near); far=np.tan(np.radians(np.interp(ax,[-180,-50,-38,-30,-24,-18,-12,-6,0,8,30,180],[10,22,24,25,24,21.5,18.5,16.5,16,17,19,10])+.8*vnoise(x,z,40,51)))*np.clip((R-190)/90,0,1)*280*np.where(R>280,np.maximum(0,1-(R-280)/240),1)
    h=h+np.maximum(np.maximum(near,far)-0,0)*ss(0,3,np.maximum(D,far))
    # 高台與後方小徑
    tr=np.where(1,rect(x,-z,-2.6,12.8,28.0,39.8),0); h=np.where(right,h+(np.maximum(5.55,h*0+5.55)-h)*ss(np.where(-z<28,1.2,4.),0.1,tr),h)
    hs=[1.52,1.55,2.0,3.2,4.7,5.55,5.55]; dp,hp=seg_dist(x,z,L['path3'],hs); h=h+(hp-h)*ss(4.2,1.3,dp)*np.where(plat<.3,0,1)*np.where(tr<.1,0,1)
    dp1=seg_dist(x,z,L['path']); h=h+(.60-h)*ss(3.4,.9,dp1)*(dr>.3); a1=rect(*local(x,z,'ashiyu'),-3.2,3.2,-1.8,1.8); h=h+(.6-h)*ss(2.6,.3,a1); g1=rect(*local(x,z,'gate'),-1.8,1.8,-1,1); h=h+(.68-h)*ss(3,.4,g1)
    dp2,hp2=seg_dist(x,z,L['path2'],[.52,.85,1.1,1.42,1.52]); h=h+(hp2-h)*ss(1.7,.6,dp2)
    path=np.minimum.reduce([dp1,dp2,dp])
    pu=sdf(x,z,L['pool_upper']['poly']); pl=sdf(x,z,L['pool_lower']['poly'])
    ps=np.minimum(pu,pl)
    if detail:
        lump=ss(.7,1.6,path)*ss(.0,1.,plat)*ss(.1,.5,a1)*ss(.2,1.2,hk)*ss(.35,.9,ps)*ss(-.1,1.,dr)*ss(.1,.6,tr); rng=np.random.default_rng(5); b=np.zeros_like(h)
        for _ in range(1500):
            q=rng.random(); 
            if q<.55: bx,bz=rng.uniform(-4.6,2.2),rng.uniform(-18,-1.5)
            else: bx,bz=rng.uniform(-26,22),rng.uniform(-40,8)
            r=rng.uniform(.28,.8); a=rng.uniform(.10,.34)*min(1,r/.5); i0,i1=np.searchsorted(z[:,0],[bz-r,bz+r]); j0,j1=np.searchsorted(x[0],[bx-r,bx+r])
            if i1<=i0 or j1<=j0: continue
            t=np.clip(1-((x[i0:i1,j0:j1]-bx)**2+(z[i0:i1,j0:j1]-bz)**2)/r**2,0,1); b[i0:i1,j0:j1]=np.maximum(b[i0:i1,j0:j1],a*np.sqrt(t)*1.0*(t>0)*np.minimum(1,t*3))
        h=h+nd.gaussian_filter(b,1.1)*lump+.035*fbm(x,z,1.3,11)*ss(.2,1.,path)+.012*fbm(x,z,.35,12)*ss(1.2,.3,path)
    # 河
    h=np.where(dr<1.5,-1.15+(h+1.15)*ss(-.9,1.35,dr+.35*vnoise(x,z,1.4,61)*(dr>-.6)),h)
    # 池：周圍壓低讓岩石露出來，池內挖空
    for p,d in((L['pool_upper'],pu),(L['pool_lower'],pl)): h=np.where(d<1.6,np.minimum(h,(p['y']-.02)+(np.maximum(h,p['y'])-p['y']+.02)*ss(.35,1.6,d)),h)
    h=np.where(pu<.12,.35,h); h=np.where(pl<.12,.15,h); h=np.where(rect(*local(x,z,'ashiyu'),-2.6,2.6,-.42,.42)<0,.2,h)
    ht=rect(*local(x,z,'hinoki'),-2.4,2.4,-2,2); h=np.where(ht<0,1.1,h)
    h=np.minimum(h,1.52+(h-1.52)*ss(-.1,1.2,plat)*1.0) if False else h; h=np.where(np.minimum(rect(mx,md,-3.4,10,-.1,8),rect(wx,wd,0,5.6,-.1,7))<.6,np.minimum(h,1.46+np.maximum(0,np.minimum(rect(mx,md,-3.4,10,-.1,8),rect(wx,wd,0,5.6,-.1,7)))*.12),h)
    for q in((.2,-30.6),(1.9,-29.7),(3.4,-30.9)): h=np.where(np.hypot(x-q[0],z-q[1])<.5,5.0,h)
    h=np.where(rect(x,-z,4.9,8.3,29.8,32.6)<0,4.8,h)
    return h,dict(dr=dr,path=path,pool=ps,plat=plat,D=D,right=right,hk=hk,a1=a1)
def main():
    nx,nz=int((X1-X0)/RES)+1,int((Z1-Z0)/RES)+1; x,z=np.meshgrid(np.linspace(X0,X1,nx),np.linspace(Z0,Z1,nz)); h,m=build(x,z); h.astype('<f4').tofile(ROOT+'/public/data/core.f32')
    NR,NA=170,360; r=18*(420/18)**(np.linspace(0,1,NR)); a=np.linspace(0,2*np.pi,NA+1); A,Rr=np.meshgrid(a,r); ox,oz=-3+Rr*np.sin(A),-16-Rr*np.cos(A); oh,_=build(ox,oz,False); ins=(ox>X0+.4)&(ox<X1-.4)&(oz>Z0+.4)&(oz<Z1-.4); oh=np.where(ins,oh-3.5,oh-.02); np.stack([ox,oh,oz],-1).astype('<f4').tofile(ROOT+'/public/data/outer.f32')
    N=1024; sx,sz=np.meshgrid(np.linspace(X0,X1,N),np.linspace(Z0,Z1,N)); sh,s=build(sx,sz); nn=.22*vnoise(sx,sz,.7,71)+.12*vnoise(sx,sz,.25,72)
    wet=ss(1.0,.25,s['pool']+nn); wet=np.maximum(wet,ss(.9,.1,rect(*local(sx,sz,'hinoki'),-2,2,-1.6,1.6)+nn)); wet=np.maximum(wet,ss(.5,.05,rect(*local(sx,sz,'ashiyu'),-2.5,2.5,-.5,.5)+nn)); mx,md=local(sx,sz,'main'); wet=np.maximum(wet,ss(.35,0,rect(mx,md,-3.2,3.4,-2.0,0)+nn))
    for q in((.2,-30.6),(1.9,-29.7),(3.4,-30.9)): wet=np.maximum(wet,ss(1.35,.75,np.hypot(sx-q[0],sz-q[1])+nn))
    wet=np.maximum(wet,ss(.8,.15,rect(sx,-sz,4.7,8.5,29.6,32.8)+nn)); trail=ss(.95,.35,s['path']+nn); bank=ss(.55,-.1,s['dr']+nn*1.2)
    np.stack([wet,trail,bank,ss(0,1,s['pool'])],-1).__mul__(255).clip(0,255).astype(np.uint8).tofile(ROOT+'/public/data/site.u8')
    # 杉林位置（impostor）
    rng=np.random.default_rng(9); T=[]; N_=44000; rr=22+ (rng.random(N_)**.72)*250; aa=rng.uniform(-np.pi,np.pi,N_); tx,tz=-3+rr*np.sin(aa),-16-rr*np.cos(aa); th,tm=build(tx.reshape(1,-1),tz.reshape(1,-1),False); th=th[0]; D=tm['D'][0]; dr=tm['dr'][0]; pth=tm['path'][0]; keep=((D>.8)|((dr>3)&(np.abs(tx+3)>26)))&(dr>2.2)&(pth>3.2)&(th>-.2); keep&=~((rr<60)&(rng.random(N_)<.25)); keep|=(tz>13.5)&(dr>3)&(pth>3.5)&(th>-.2)&(vnoise(tx,tz,14,78)>-.55)&(rng.random(N_)<.8)
    ax=np.arctan2(tx,-tz); front=(tz>25);  s_=np.where(rr<60,rng.uniform(9,15,N_),rng.uniform(11,19,N_)); T=np.stack([tx,th-.3,tz,s_,rng.integers(0,6,N_).astype(float),rng.random(N_)],-1)[keep]
    # 最小間距
    from scipy.spatial import cKDTree
    order=np.argsort(rng.random(len(T))); T=T[order]; tr=cKDTree(T[:,[0,2]]); kill=np.zeros(len(T),bool)
    R_=np.hypot(T[:,0]+3,T[:,2]+16); need=np.interp(R_,[22,60,120,270],[2.0,2.1,2.4,3.4]); P_=T[:,[0,2]]
    for i,j in sorted(tr.query_pairs(6.5)): 
        if not kill[i] and np.hypot(*(P_[i]-P_[j]))<need[j]: kill[j]=True
    T=T[~kill]; T.astype('<f4').tofile(ROOT+'/public/data/trees.f32')
    json.dump(dict(x0=X0,x1=X1,z0=Z0,z1=Z1,res=RES,nx=nx,nz=nz,nr=NR,na=NA+1,site=N,trees=len(T)),open(ROOT+'/public/data/terrain.json','w')); print('core',nx,nz,h.min(),h.max(),'trees',len(T),'outer max',oh.max())
if __name__=='__main__':
    main()
    from PIL import Image
    j=json.load(open(ROOT+'/public/data/terrain.json')); h=np.fromfile(ROOT+'/public/data/core.f32','<f4').reshape(j['nz'],j['nx']); gy,gx=np.gradient(h,RES); s=np.clip(.6-gx*.45+gy*.45,0,1); Image.fromarray((s*255).astype(np.uint8)).save(ROOT+'/shots/terrain_shade.png')
