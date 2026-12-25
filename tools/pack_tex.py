"""把 tools/raw/scan（fetch_polyhaven.mjs 下載的 2K 掃描貼圖）整理成 public/tex/<名稱>_{d,n,a}.jpg。
a = ARM（R=AO、G=粗糙度、B=0）；沒有 AO 的素材補白。python tools/pack_tex.py [名稱…]"""
import os,sys,glob,zipfile
import numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RAW=ROOT+'/tools/raw/scan'; OUT=ROOT+'/public/tex'
ROCKS=['boulder_01','namaqualand_boulder_03','namaqualand_boulder_04','namaqualand_boulder_05','namaqualand_boulder_06','rock_07','rock_09','rock_moss_set_01','rock_moss_set_02','stone_01','namaqualand_stones_01']
SETS={('scan_'+k):k for k in ROCKS if 'moss' not in k}      # 岩石：與模型自己的 UV 對應，不可裁切或旋轉
SETS.update(rock_a='Rock030',rock_b='Rock032',granite_cut='Granite002B',wood_beam='Wood077',wood_post='Wood076',wood_wall='Wood051',wood_floor='Wood049',wood_table='Wood066',wood_old='Wood059',wood_pale='Wood095',cer_clay='Clay007',cer_ash='Clay005',cer_blue='GlazedTerracotta002',cer_white='GlazedTerracotta003')
def find(d,*keys):
    for k in keys:
        g=[p for p in glob.glob(f'{RAW}/{d}/*') if k in os.path.basename(p)]
        if g: return sorted(g)[0]
def unzip():
    for z in glob.glob(RAW+'/*/*.zip'):
        d=os.path.dirname(z)
        if glob.glob(d+'/*.jpg'): continue
        with zipfile.ZipFile(z) as q:
            for n in q.namelist():
                if n.endswith('.jpg') and os.path.basename(n)==n: open(f'{d}/{n}','wb').write(q.read(n))
def pack(item):
    n,src=item; d=find(src,'_diff_','_Color'); nm=find(src,'_nor_gl_','_NormalGL'); arm=find(src,'_arm_'); ro=find(src,'_rough_','_Roughness'); ao=find(src,'_AmbientOcclusion','_ao_')
    assert d and nm and (arm or ro),(n,src)
    D=Image.open(d).convert('RGB'); D.save(f'{OUT}/{n}_d.jpg',quality=90,subsampling=0); Image.open(nm).convert('RGB').save(f'{OUT}/{n}_n.jpg',quality=90,subsampling=0)
    if arm: A=Image.open(arm).convert('RGB')
    else:
        r=Image.open(ro).convert('L'); A=Image.merge('RGB',(Image.open(ao).convert('L') if ao else Image.new('L',r.size,255),r,Image.new('L',r.size,0)))
    A.save(f'{OUT}/{n}_a.jpg',quality=88); return n,D.size
def moss():
    """苔石組：4K 共用貼圖（3×3 格）裁成每顆一張。格子位置由 rocklib5.npz 的 UV 決定。"""
    z=np.load(ROOT+'/tools/raw/rocklib5.npz')
    for i,n in enumerate(z['names']):
        a,o=str(n).split('|')
        if 'moss' not in a: continue
        c,r=np.floor(z[f'{i}_0_u'].reshape(-1,2).mean(0)*3).astype(int); u=z[f'{i}_0_u'].reshape(-1,2)*3-(c,r); w=4096//3; g=w-w%4; box=(round(c*4096/3),round((2-r)*4096/3))
        for s,k in(('d','_diff_4k'),('n','_nor_gl_4k'),('a','_rough_4k')):
            m=Image.open(find(a,k)).convert('L' if s=='a' else 'RGB').crop((*box,box[0]+w,box[1]+w)).resize((g,g),Image.LANCZOS)
            if s=='a': m=Image.merge('RGB',(Image.new('L',m.size,255),m,Image.new('L',m.size,0)))
            m.save(f'{OUT}/scan_{o}_{s}.jpg',quality=91,subsampling=0)
        print('scan_'+o,'格',c,r,'UV 範圍',u.min().round(3),u.max().round(3))
if __name__=='__main__':
    unzip()
    if not sys.argv[1:] or 'moss' in sys.argv[1:]: moss()
    it=[(k,v) for k,v in SETS.items() if not sys.argv[1:] or k in sys.argv[1:]]
    for r in ThreadPoolExecutor(6).map(pack,it): print(*r)
