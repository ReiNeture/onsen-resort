"""枝葉卡片貼圖：從 Poly Haven 的樹木掃描圖集裁出小枝，轉成「基部在下、枝尖朝上」排進新圖集，並由枝葉輪廓長出同版面的積雪貼圖。
輸出 public/tex/leaf_{fir,pine,shrub}_d.png(RGBA)、_n.jpg、snow_{fir,pine,shrub}_d.png(RGBA)，以及 tools/leafcards.json（每張卡的 UV、比例、積雪高度格）。
python -I tools/pack_leaves.py"""
import os,json,math,glob
import numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RAW=ROOT+'/tools/raw/scan'; OUT=ROOT+'/public/tex'; rng=np.random.default_rng(5)
def load(k):
    f=lambda s:glob.glob(f'{RAW}/{k}/*{s}*')[0]; D=np.asarray(Image.open(f('_diff')).convert('RGB'),np.float32)/255; N=np.asarray(Image.open(f('_nor_gl')).convert('RGB').resize(D.shape[1::-1]),np.float32)/255*2-1; A=Image.open(f('_alpha')); a=np.asarray(A,np.float32); a=a[...,0] if a.ndim==3 else a; return D,N,a/a.max()
def bleed(rgb,a):
    """顏色往透明處外擴，縮小時邊緣才不會出現黑邊。"""
    i=nd.distance_transform_edt(a<.5,return_distances=False,return_indices=True); return rgb[i[0],i[1]]
def cut(src,box,ang=0,pad=10):
    """box=640 尺度的像素框；ang=逆時針旋轉度數（讓枝尖朝上）。只留框內最大的一塊，回傳 (rgb,normal,alpha)。"""
    D,N,A=src; s=D.shape[0]/640; x0,y0,x1,y1=[int(round(q*s)) for q in box]; a=A[y0:y1,x0:x1].copy(); l,n=nd.label(nd.binary_dilation(a>.35,iterations=6)); k=1+int(np.argmax(nd.sum(a,l,range(1,n+1)))); a*=l==k; d=bleed(D[y0:y1,x0:x1],a); m=bleed(N[y0:y1,x0:x1],a)
    if ang:
        R=lambda q:nd.rotate(q,ang,axes=(1,0),reshape=True,order=1,mode='nearest'); a=nd.rotate(a,ang,axes=(1,0),reshape=True,order=1,mode='constant'); d,m=R(d),R(m); t=math.radians(ang); m=np.stack([m[...,0]*math.cos(t)-m[...,1]*math.sin(t),m[...,0]*math.sin(t)+m[...,1]*math.cos(t),m[...,2]],-1)
    ys,xs=np.nonzero(a>.3); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1; P=lambda q:np.pad(q[y0:y1,x0:x1],((pad,pad),(pad,pad))+((0,0),)*(q.ndim-2),mode='edge' if q.ndim==3 else 'constant'); return P(d),P(m),P(a)
def spray(leafs,seed,W=560,H=960):
    """灌木小枝：細枝＋互生的掃描葉片，由下往上疊，上層葉在下層投淡影。"""
    r=np.random.default_rng(seed); d=np.zeros((H,W,3),np.float32); n=np.zeros((H,W,3),np.float32); n[...,2]=1; a=np.zeros((H,W),np.float32); yy,xx=np.mgrid[0:H,0:W]
    bend=r.uniform(-60,60); cx=lambda y:W/2+bend*np.sin((H-y)/H*2.2)+9*np.sin(y/71+seed); w=np.interp(yy[:,0],[0,H],[2.2,6.5])[:,None]; q=(xx-cx(yy))/w; t=np.abs(q)<1; t&=(yy>120)&(yy<H-8); d[t]=(np.array([.23,.16,.11])*(1-.35*np.abs(q[t]))[:,None]*(.85+.3*nd.gaussian_filter(r.standard_normal((H,W)),(7,1))[t][:,None]*3)); a[t]=1
    k=r.integers(17,21); ys=np.linspace(H*.88,H*.13,k)
    for i,y in enumerate(ys):
        ld,ln,la=leafs[int(r.integers(len(leafs)))]; sz=r.uniform(150,195)*(1-.22*i/k)/la.shape[0]; side=(1 if i%2 else -1); ang=(side*r.uniform(48,80) if i<k-1 else r.uniform(-12,12)); t=math.radians(ang)
        R=lambda q,m='nearest':nd.rotate(nd.zoom(q,(sz,sz*r_w)+(1,)*(q.ndim-2),order=1),-ang,axes=(1,0),reshape=True,order=1,mode=m); r_w=r.uniform(.40,.58); q=R(la,'constant'); c=R(ld)*r.uniform(.72,1.12); m=R(ln); m=np.stack([m[...,0]*math.cos(-t)-m[...,1]*math.sin(-t),m[...,0]*math.sin(-t)+m[...,1]*math.cos(-t),m[...,2]],-1); m[...,:2]+=r.normal(0,.22,2)
        h_,w_=q.shape; L=sz*la.shape[0]/2; X=int(cx(y)-w_/2+math.sin(t)*L); Y=int(y-h_/2-math.cos(t)*L); x0,y0,x1,y1=max(X,0),max(Y,0),min(X+w_,W),min(Y+h_,H); s_=(slice(y0,y1),slice(x0,x1)); u=(slice(y0-Y,y1-Y),slice(x0-X,x1-X)); q_=np.clip((q[u]-.35)/.3,0,1)
        sh=nd.gaussian_filter(q,9)[u]; d[s_]*=(1-.45*sh)[...,None]; d[s_]=d[s_]*(1-q_[...,None])+c[u]*q_[...,None]; n[s_]=n[s_]*(1-q_[...,None])+m[u]*q_[...,None]; a[s_]=np.maximum(a[s_],q_)
    return bleed(d,a),bleed(n,a),a
def snow(a,needle=1.):
    """枝葉輪廓 → 積雪：葉多處連成片、葉尖露出，邊緣用多尺度雜訊咬碎，外圍零星碎粒。回傳 (rgba, 高度)。"""
    H=a.shape[0]; N=lambda s:(lambda q:q/q.std())(nd.gaussian_filter(rng.standard_normal(a.shape),s,mode='wrap')); g=nd.gaussian_filter(a,H*.020); g2=nd.gaussian_filter(a,H*.045); f=g*.65+g2*.75; f=f/np.percentile(f[a>.5],85); b=f+.10*N(H*.012)+.085*N(H*.0045)+.07*N(1.6); m=np.clip((b-.56)/.08,0,1); m*=1-np.clip((.86-b)/.22,0,1)*np.clip((nd.gaussian_filter(a,.8)-.35)/.3,0,1)*needle; tip=np.linspace(1,0,H)[:,None]; m*=np.clip((1.0-tip)*14,0,1)
    h=np.clip(nd.gaussian_filter(m,H*.022)*1.25-.18,0,1)*(.8+.12*N(H*.03)); gy,gx=np.gradient(nd.gaussian_filter(h*H*.10+.35*N(1.8)+1.1*N(4.5)+2.2*N(H*.016),.7)); sh=np.clip(.86-.20*gy-.13*gx,.42,1.); sh=np.clip(sh,0,1)**(1/2.2); return np.dstack([sh*.98,sh*.99,sh,m]),np.clip(h,0,1)
def pack(name,cards,W,meta):
    """貨架式排列；同一版面輸出枝葉與積雪。"""
    o=sorted(range(len(cards)),key=lambda i:-cards[i][2].shape[0]); x=y=hh=0; pos={}
    for i in o:
        h,w=cards[i][2].shape
        if x+w>W: x=0; y+=hh+4; hh=0
        pos[i]=(x,y); x+=w+4; hh=max(hh,h)
    Ht=int(math.ceil((y+hh)/256)*256); d=np.zeros((Ht,W,3)); n=np.zeros((Ht,W,3)); n[...,2]=1; a=np.zeros((Ht,W)); sn=np.zeros((Ht,W,4)); sn[...,:3]=.9; out=[]
    for i,(D,N,A) in enumerate(cards):
        x,y=pos[i]; h,w=A.shape; s=(slice(y,y+h),slice(x,x+w)); d[s]=D; n[s]=N; a[s]=A; q,hg=snow(A,.35 if name=='shrub' else 1.); sn[s]=q; b=A[-max(8,h//14):]; bx=float((b.sum(0)*np.arange(w)).sum()/max(b.sum(),1e-6)/w); G=[[float(hg[min(h-1,int((1-v/4)*(h-1))),min(w-1,int(u/4*(w-1)))]) for u in range(5)] for v in range(5)]; out.append(dict(uv=[x/W,1-(y+h)/Ht,(x+w)/W,1-y/Ht],asp=w/h,base=bx,h=G,px=h))
    d=bleed(d,a); n=bleed(n,a); I=lambda q:(np.clip(q,0,1)*255+.5).astype(np.uint8); Image.fromarray(I(np.dstack([d,a]))).save(f'{OUT}/leaf_{name}_d.png'); Image.fromarray(I(n*.5+.5)).save(f'{OUT}/leaf_{name}_n.jpg',quality=90,subsampling=0); Image.fromarray(I(sn)).save(f'{OUT}/snow_{name}_d.png'); meta[name]=out
    P=lambda q:Image.alpha_composite(Image.new('RGBA',(W,Ht),(70,90,120,255)),Image.fromarray(I(q))); return [P(np.dstack([d,a])),P(sn)]
if __name__=='__main__':
    M={}; f=load('fir_tree_01'); fir=[cut(f,b) for b in((198,255,414,500),(405,286,612,534),(416,24,604,238),(118,28,270,202),(312,160,406,258),(340,58,380,148))]
    p=load('pine_tree_01'); q=p[0]; o=np.clip((q[...,0]-q[...,1]*1.02)*7,0,1)[...,None]*.8; q[:]=q*(1-o)+q.mean(-1,keepdims=True)*np.array([.72,.98,.55])*o   # 枯黃的針葉改回綠色
    pine=[cut(p,(16,22,142,286)),cut(p,(412,208,602,336),70)]
    l=load('searsia_lucida'); L=[cut(l,b,g,3) for b,g in(((30,44,124,138),-133+180),((140,44,215,110),-52+0),((176,86,286,156),-68),((322,16,378,130),-14),((18,130,112,250),-150+180),((114,146,208,256),-147+180),((232,144,322,244),-36))]
    im=pack('fir',fir,2048,M)+pack('pine',pine,1024,M)+pack('shrub',[spray(L,s) for s in range(1,5)],2304//2*2,M); json.dump(M,open(ROOT+'/tools/leafcards.json','w'))
    S=os.environ.get('SHEET')
    if S: H=700; im=[q.convert('RGB').resize((int(q.width*H/q.height),H)) for q in im]; W=Image.new('RGB',(max(im[i].width+im[i+1].width for i in(0,2,4))+6,3*H+12)); [W.paste(im[i],(0 if i%2==0 else im[i-1].width+6,i//2*(H+6))) for i in range(6)]; W.save(S)
    for k,v in M.items(): print(k,len(v),[(round(c['asp'],2),round(c['base'],2)) for c in v],Image.open(f'{OUT}/leaf_{k}_d.png').size)
