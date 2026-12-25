"""從松、杉掃描圖集描出單根針葉，拉直排成 needle_d.jpg（32 欄；0–15 松、16–31 冷杉；下=基部、上=針尖），給真實幾何針葉貼色。
python -I tools/pack_needles.py"""
import os,numpy as np
from PIL import Image
from scipy import ndimage as nd
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S=R+'/tools/raw/scan/'
def src(k): return np.asarray(Image.open(f'{S}{k}/{k}_twig_diff_2k.jpg').convert('RGB'),np.float32)
def center(im,x,y,hw):
    """描線只是大概位置：逐段往亮的（有針葉的）一側修正到針葉正中央。"""
    m=nd.gaussian_filter((im.max(-1)>34).astype(np.float32),.6)
    for w in(hw*2.2,hw*1.6,hw*1.3):
        u=np.linspace(-w,w,31); v=nd.map_coordinates(m,[np.repeat(y[:,None],31,1),x[:,None]+u],order=1)*np.exp(-(u/w)**2*1.5); x=nd.gaussian_filter1d(x+(v*u).sum(1)/(v.sum(1)+1e-3),9,mode='nearest')
    return x,y
def strip(im,pts,hw,W=32,H=512,tipfirst=False):
    p=np.array(pts,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; t=np.linspace(.03,.97,H)*d[-1]; x,y=np.interp(t,d,p[:,0]),np.interp(t,d,p[:,1]); x,y=center(im,x,y,hw); tx,ty=np.gradient(x),np.gradient(y); l=np.hypot(tx,ty); nx,ny=-ty/l,tx/l; u=np.linspace(-hw,hw,W)
    o=np.stack([nd.map_coordinates(im[...,c],[y[:,None]+ny[:,None]*u,x[:,None]+nx[:,None]*u],order=1) for c in range(3)],-1); l=o.max(-1); b=l<38; i=nd.distance_transform_edt(b,return_distances=False,return_indices=True); o=o[i[0],i[1]]; return o if tipfirst else o[::-1]   # 殘留的黑底用最近的針葉色補
p=src('pine_tree_01'); O=np.array([920,1080]); C=[[(782,80),(780,200),(768,300),(765,480)],[(851,75),(860,200),(860,350),(868,490)],[(959,75),(970,250),(972,330),(985,490)],[(441,575),(448,700),(446,850)],[(563,570),(554,680),(558,890)],[(643,550),(646,700),(640,840)],[(706,565),(709,700),(708,850)],[(779,565),(779,700),(782,830),(795,875)],[(866,570),(865,700),(863,880)],[(978,570),(981,700),(978,885)]]
P=[strip(p,np.array(c)+O,2.1) for c in C]; P=[P[i] for i in(1,2,3,4,5,6,7,8,9,1,3,4,6,8,0,9)]      # 枯黃的只佔 1/16
f=src('fir_tree_01'); s=1/2.207; O=np.array([270,1600]); C=[([(162,262),(158,480),(172,650),(178,840)],15),([(311,262),(312,500),(305,820)],12),([(430,195),(428,500),(430,850)],13),([(573,160),(567,500),(570,850)],15)]
F=[strip(f,np.array(c)*s+O,w*s,tipfirst=True) for c,w in C]; F=[F[i%4]*(1+.10*((i*7)%5-2)/2) for i in range(16)]
im=np.concatenate(P+F,1).clip(0,255).astype(np.uint8); Image.fromarray(im).save(R+'/public/tex/needle_d.jpg',quality=94,subsampling=0); print(im.shape,im[:,:512].reshape(-1,3).mean(0),im[:,512:].reshape(-1,3).mean(0))
