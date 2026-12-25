"""共用建模函式庫（Blender 5.0 / bpy）。所有模型腳本： from onsen import *
Blender 座標：X 右、Y 往內/遠、Z 上（公尺）。匯出 GLB 時自動轉成 three 的 (X, Z, -Y)。
UV 一律以公尺為單位，U 沿木紋方向。材質只能用 MATS 裡的名字。"""
import bpy, bmesh, math, os, sys, json, random, time
import numpy as np
from mathutils import Vector, Matrix, Quaternion, noise
from mathutils.bvhtree import BVHTree
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAYOUT=json.load(open(ROOT+'/public/data/layout.json'))
# name:(貼圖前綴, 貼圖一格幾公尺, 平均反照率 sRGB, 對比, (粗糙度低,高), 法線強度)
MATS={
 'wood_black':('dark_wood',1.6,'#3a2a1e',.8,(.4,.75),.8),   # 外部老柱、樑、欄杆
 'wood_dark':('dark_wood',1.4,'#523824',.8,(.38,.7),.7),    # 外牆板、格柵
 'wood_mid':('dark_wood',1.3,'#6e4a2c',.7,(.35,.65),.5),    # 室內木作、地板
 'wood_light':('dark_wood',1.2,'#a07646',.55,(.4,.65),.5),  # 障子框、較新的杉木
 'wood_grey':('dark_wood',1.5,'#5d5148',.9,(.6,.9),1.),     # 風化木：橋、門
 'hinoki':('bamboo',1.1,'#c79a62',1.6,(.35,.6),.8),         # 檜木（乾）
 'hinoki_wet':('bamboo',1.1,'#8d6233',1.7,(.08,.3),.7),     # 檜木（濕）
 'bamboo_green':('bamboo',.8,'#6f7040',1.2,(.3,.5),.4),
 'bamboo_dry':('bamboo',.8,'#a58a55',1.3,(.52,.80),.7),
 'bark':('cedar_bark',1.2,'#3b2c22',1.,(.7,1.),1.2),
 'bark_twig':('cedar_bark',.5,'#41382f',.7,(.7,1.),.6),      # 落葉灌木的細枝：灰褐，不可黑
 'bark_pine':('pine_bark',1.2,'#4a372b',1.,(.7,1.),1.3),
 'stone_dark':('rockface',1.1,'#5a534b',1.1,(.45,.9),1.2),    # 天然巨岩（乾）
 'stone_wet':('rockface',1.1,'#4b4139',1.1,(.05,.35),1.2),     # 濕岩
 'stone_rust':('rockface',1.1,'#4b4139',1.1,(.05,.35),1.2),   # 被鐵鏽水染色的石頭
 'stone_cut':('rock',.7,'#6d6860',1.,(.6,.95),1.),          # 石燈籠、切石
 'stone_floor':('rock',.9,'#4d4740',1.,(.12,.5),.8),        # 玄關濕石板
 'mineral':('rockface',.45,'#73452f',.8,(.2,.7),2.1),         # 赤湯礦物沉積
 'mineral_bed':('rockface',.8,'#73452f',.8,(.2,.7),1.),   # 赤湯水下淺灘
 'pebbles':('pebbles',1.2,'#6a645a',1.,(.2,.6),1.),
 'snow':('snow',1.6,'#dfe4ec',.35,(.55,.8),.6),
 'snow_twig':('snow',1.6,'#dfe4ec',.35,(.55,.8),.6),   # 灌木枝葉上的積雪（前端另加碎粒）
 'ice':(None,1,'#c8d6e0',0,(.04,.12),0),
 'kawara':('rock',.5,'#33353a',.6,(.3,.6),.4),              # 瓦
 'plaster':('clay',1.6,'#c9b48e',.8,(.8,1.),.5),            # 聚樂壁（室內土牆）
 'plaster_white':('plaster',1.6,'#d2cbbb',.35,(.8,1.),.5),
 'tatami':(None,1,'#a3967a',1,(.55,.8),1.),                 # 程式藺草：U 沿草方向
 'tatami_edge':('linen',.25,'#27302b',.8,(.7,.95),.6),
 'washi':(None,1,'#e8d9b8',1,(.8,.95),.3),                  # 透光紙（燈籠）→ 發光
 'shoji':(None,1,'#e6d8bc',1,(.8,.95),.2),                  # 障子紙 → 發光
 'bamboo_susu':('bamboo',.8,'#6a4526',1.3,(.35,.6),.5),
 'fabric_zabu_navy':('linen',.3,'#1c2333',1.,(.8,1.),.8), 'fabric_zabu_red':('linen',.3,'#5a2620',1.,(.8,1.),.8),
 'fabric_navy':('linen',.3,'#1c2333',1.,(.8,1.),.8),
 'fabric_red':('linen',.3,'#5a2620',1.,(.8,1.),.8),
 'fabric_beige':('hessian',.3,'#a08c68',.9,(.8,1.),.8),
 'fabric_white':('linen',.3,'#cfc8ba',.7,(.8,1.),.8),
 'fabric_green':('linen',.3,'#3d4a38',1.,(.8,1.),.8),
 'iron':('rock',.4,'#17161a',.6,(.35,.65),.8),
 'brass':(None,1,'#a37b3c',0,(.25,.45),0),
 'copper':('rock',.4,'#5b3a26',.8,(.3,.6),.5),
 'ceramic_white':(None,1,'#cfcabd',0,(.08,.2),0),
 'ceramic_blue':(None,1,'#23405c',0,(.08,.22),0),
 'ceramic_brown':('rock',.5,'#4a2c1c',.7,(.1,.35),.3),
 'ceramic_green':('rock',.5,'#3c5a4c',.7,(.08,.3),.3),
 'ceramic_ash':('rock',.5,'#7c7566',.8,(.2,.6),.4),
 'lacquer_red':(None,1,'#5a120e',0,(.06,.15),0),
 'lacquer_black':(None,1,'#0e0b0a',0,(.05,.14),0),
 'charcoal':('rockface',.3,'#1a1614',.9,(.8,1.),1.),
 'ember':(None,1,'#ff5a14',0,(.9,1.),0),                    # 紅炭 → 發光
 'flame':(None,1,'#ffb050',0,(.9,1.),0),                    # 燭火/燈芯 → 發光
 'ash':('snow',.6,'#77706a',.6,(.9,1.),1.),
 'glass':(None,1,'#ffffff',0,(.03,.08),0),
 'straw':('bamboo',.5,'#a88a4e',1.8,(.7,.95),1.),           # 稻草、注連、草編
 'leaf_dark':(None,1,'#27331f',0,(.4,.7),0),                # 針葉、常綠葉
 'leaf_green':(None,1,'#46562c',0,(.4,.7),0),
 'flower_red':(None,1,'#8f1c1e',0,(.5,.7),0),
 'sign_text':(None,1,'#15100c',0,(.6,.8),0),                # 墨字
 'text_white':(None,1,'#d8d0c0',0,(.8,.9),0),               # 暖簾白字
 'screen_art':(None,1,'#b8a37a',0,(.7,.9),0),               # 掛軸/襖繪（有自訂貼圖）
 'food':(None,1,'#c9a36a',0,(.4,.6),0),
 'soil':('rock',1.,'#2c2620',1.,(.6,1.),1.),
}
# 掃描材質（保留掃描原色）：name:(貼圖前綴, (U,V) 一格幾公尺, 色調乘數, 粗糙度(加,乘), 法線強度)。顏色 = 貼圖 × 色調 × 頂點色。
# 名稱同時留在 MATS 的（wood_*、stone_* …）以這張表為準；scan_* 是掃描岩石，UV 用模型自己的，不換算公尺。
ROCKS={'boulder_01':(.92,.98,1.08),'namaqualand_boulder_03':(.80,.92,1.18),'namaqualand_boulder_04':(.78,.92,1.18),'namaqualand_boulder_05':(.50,.53,.60),'namaqualand_boulder_06':(.80,.94,1.20),
 'rock_07':(.84,.90,1.0),'rock_09':(1.25,1.38,1.60),'rock_moss_set_01':(1.05,1.08,1.25),'rock_moss_set_02':(1.12,1.08,1.12),'stone_01':(.62,.74,.86),'namaqualand_stones_01':(.66,.68,.72)}
SCAN={
 'wood_black':('wood_beam',(1.1,1.1),(1.,.96,.92),(0,1.),1.),      # 梁柱：深色老木
 'wood_dark':('wood_wall',(1.3,1.3),(1.25,1.10,.95),(0,1.),1.),    # 外牆板、格柵
 'wood_mid':('wood_post',(1.,1.),(1.55,1.40,1.25),(0,1.),.9),      # 室內柱、長押、門框
 'wood_floor':('wood_floor',(.66,.40),(.74,.55,.42),(.20,.42),.10),  # 室內地板、樓梯：細木紋、幾乎沒有凹凸，長年踩踏磨光
 'wood_sign':('wood_post',(1.,1.),(3.3,2.75,1.75),(0,1.),.8),      # 直立木招牌：同一種掃描木紋，較亮的木色
 'wood_table':('wood_table',(1.,1.),(.92,1.20,1.75),(.08,1.),.7),   # 桌面與家具
 'wood_light':('wood_pale',(1.6,.8),(.66,.60,.55),(0,1.),.8),      # 障子框、較新的杉木
 'wood_grey':('wood_old',(1.1,1.1),(.52,.53,.54),(.05,1.),1.1),    # 戶外風化木：橋、門、籬
 'hinoki':('hinoki',(1.89,1.89),(1.02,1.02,1.04),(0,1.),1.),       # 檜木；貼圖有板縫，V 一律落在單一片木板內（見 hboard）
 'stone_dark':('rock_a',(1.5,1.5),(1.5,1.45,1.42),(0,1.),1.1),     # 沒有掃描 UV 的岩體
 'stone_wet':('rock_b',(1.3,1.3),(.85,.83,.80),(0,1.),1.1),        # 池壁襯底
 'stone_face':('rockface',(1.2,1.2),(.42,.42,.42),(0,1.),1.),      # 襯背、橋台
 'stone_cut':('granite_cut',(.36,.36),(.52,.515,.50),(.08,1.),1.),  # 石燈籠、石座：花崗岩
 'stone_floor':('rock_b',(1.6,1.6),(.95,.93,.90),(-.12,1.),.8),    # 玄關石板
}
# 陶瓷：手拉坏的橫紋陶土、灰釉、藍釉、白釉。粗糙度整體墊高，不再像塑膠或鏡面
SCAN.update(ceramic_brown=('cer_clay',(.32,.32),(.36,.255,.195),(.02,.95),.9),ceramic_ash=('cer_ash',(.35,.35),(.72,.86,1.),(.08,1.),1.),ceramic_blue=('cer_blue',(.30,.30),(.95,.80,.82),(.20,1.2),1.),ceramic_green=('cer_white',(.30,.30),(.115,.20,.145),(.22,1.4),1.1),ceramic_white=('cer_white',(.35,.35),(.66,.62,.54),(.22,1.2),1.))
MOSS={'rock_moss_set_01':range(1,7),'rock_moss_set_02':range(7,14)}      # 一組多顆共用一張圖 → 每顆裁成自己的一張，解析度才夠近看
for _k,_t in ROCKS.items():
    for _n in([f'{_k}_rock{_i:02d}' for _i in MOSS[_k]] if _k in MOSS else [_k]): SCAN['scan_'+_n]=('scan_'+_n,(1,1),_t,(0,1.),1.)
LEAF=dict(leaf_fir=('leaf_fir',(.62,.72,.80),.78,1.),leaf_pine=('leaf_pine',(.92,1.0,.88),.74,1.),leaf_shrub=('leaf_shrub',(.46,.56,.42),.46,1.),snow_fir=('snow_fir',(1,1,1),.92,0),snow_pine=('snow_pine',(1,1,1),.92,0),snow_shrub=('snow_shrub',(1,1,1),.92,0))   # 透明卡片：<tex>_d.png（RGBA）
NEEDLE=dict(needle_pine=((.80,.86,.84),.62,.62,.34),needle_fir=((.62,.70,.72),.52,.62,.30))   # 真實幾何針葉：(色調, 飽和度, 粗糙度, 透光)。共用 needle_d.jpg（掃描針葉逐根拉直）
def scan_uv(name,uv):
    """name='素材|物件' → (材質名, UV)。苔石組是 3×3 格的共用貼圖，換算成單格。"""
    a,o=name.split('|')
    if a not in MOSS: return 'scan_'+a,uv
    return 'scan_'+o,uv*3-np.floor(uv.reshape(-1,2).mean(0)*3)
def hexlin(h):
    v=[int(h[i:i+2],16)/255 for i in(1,3,5)]; return tuple(c/12.92 if c<=.04045 else((c+.055)/1.055)**2.4 for c in v)
_avg={}
def tex_avg(prefix):
    if prefix not in _avg:
        from PIL import Image
        a=np.asarray(Image.open(f'{ROOT}/public/tex/{prefix}_d.jpg').convert('RGB').resize((64,64)),dtype=float)/255
        a=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); _avg[prefix]=tuple(np.maximum(a.reshape(-1,3).mean(0),.004))
    return _avg[prefix]
def dump_materials():
    out={k:dict(tex=v[0],size=v[1],color=hexlin(v[2]),contrast=v[3],rough=v[4],nrm=v[5],avg=tex_avg(v[0]) if v[0] else None) for k,v in MATS.items() if k not in SCAN}
    out.update({k:dict(leaf=1 if k[0]=='l' else 2,tex=v[0],tint=v[1],rough=v[2],nrm=v[3],sat=.36 if k=='leaf_fir' else 1.) for k,v in LEAF.items()})
    out.update({k:dict(leaf=3,tex='needle',tint=v[0],sat=v[1],rough=v[2],trans=v[3]) for k,v in NEEDLE.items()})
    out.update({k:dict(scan=1,tex=v[0],size=v[1],tint=v[2],rough=v[3],nrm=v[4],**({'soft':.55} if k=='wood_floor' else {})) for k,v in SCAN.items()})
    json.dump(out,open(ROOT+'/public/data/materials.json','w'),indent=0)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(name):
    m=bpy.data.materials.get(name)
    if m: return m
    if name in NEEDLE: m=bpy.data.materials.new(name); m.use_nodes=True; m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.05,.065,.04,1); return m
    if name in LEAF:
        m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; b=N.get('Principled BSDF'); t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{ROOT}/public/tex/{LEAF[name][0]}_d.png',check_existing=True); mu=N.new('ShaderNodeVectorMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=LEAF[name][1]; m.node_tree.links.new(t.outputs[0],mu.inputs[0]); m.node_tree.links.new(mu.outputs[0],b.inputs['Base Color']); m.node_tree.links.new(t.outputs[1],b.inputs['Alpha']); b.inputs['Roughness'].default_value=LEAF[name][2]; return m
    if name in SCAN:
        pre,size,tint,(ra,rb),ns=SCAN[name]; m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; Lk=nt.links.new; b=N.get('Principled BSDF'); uv=N.new('ShaderNodeUVMap'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/size[0],1/size[1],1); Lk(uv.outputs[0],mp.inputs[0])
        def im(s,data): t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{ROOT}/public/tex/{pre}_{s}.jpg',check_existing=True); t.image.colorspace_settings.name='Non-Color' if data else 'sRGB'; Lk(mp.outputs[0],t.inputs[0]); return t
        mu=N.new('ShaderNodeVectorMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=tint; Lk(im('d',False).outputs[0],mu.inputs[0]); Lk(mu.outputs[0],b.inputs['Base Color']); sp=N.new('ShaderNodeSeparateColor'); Lk(im('a',True).outputs[0],sp.inputs[0]); Lk(sp.outputs[1],b.inputs['Roughness']); nm=N.new('ShaderNodeNormalMap'); nm.inputs[0].default_value=ns; Lk(im('n',True).outputs[0],nm.inputs[1]); Lk(nm.outputs[0],b.inputs['Normal']); return m
    assert name in MATS, f'材質 {name} 不在 MATS'
    pre,size,col,con,(r0,r1),ns=MATS[name]; m=bpy.data.materials.new(name); m.use_nodes=True
    nt=m.node_tree; N=nt.nodes; Lk=nt.links.new; b=N.get('Principled BSDF'); c=hexlin(col)
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=(r0+r1)/2
    if name in('brass','copper','iron'): b.inputs['Metallic'].default_value=1. if name!='iron' else .6
    if name in('washi','shoji','ember','flame'):
        b.inputs['Emission Color'].default_value=(1,.55,.2,1) if name!='ember' else (1,.22,.03,1); b.inputs['Emission Strength'].default_value={'washi':3.,'shoji':1.2,'ember':8.,'flame':40.}[name]
    if name in('glass','ice'): b.inputs['Transmission Weight'].default_value=1.
    if name=='snow': b.inputs['Subsurface Weight'].default_value=.3; b.inputs['Subsurface Radius'].default_value=(.03,.04,.05)
    if pre:
        uv=N.new('ShaderNodeUVMap'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/size,)*3; Lk(uv.outputs[0],mp.inputs[0])
        def img(s,data):
            t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{ROOT}/public/tex/{pre}_{s}.jpg',check_existing=True)
            if data: t.image.colorspace_settings.name='Non-Color'
            Lk(mp.outputs[0],t.inputs[0]); return t
        d=img('d',False); a=tex_avg(pre)
        dv=N.new('ShaderNodeVectorMath'); dv.operation='DIVIDE'; dv.inputs[1].default_value=a; Lk(d.outputs[0],dv.inputs[0])
        g=N.new('ShaderNodeGamma'); g.inputs[1].default_value=con; Lk(dv.outputs[0],g.inputs[0])
        mu=N.new('ShaderNodeVectorMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=c; Lk(g.outputs[0],mu.inputs[0]); Lk(mu.outputs[0],b.inputs['Base Color'])
        s=N.new('ShaderNodeSeparateColor'); Lk(img('a',True).outputs[0],s.inputs[0]); mr=N.new('ShaderNodeMapRange'); mr.inputs[3].default_value=r0; mr.inputs[4].default_value=r1; Lk(s.outputs[1],mr.inputs[0]); Lk(mr.outputs[0],b.inputs['Roughness'])
        nm=N.new('ShaderNodeNormalMap'); nm.inputs[0].default_value=ns; Lk(img('n',True).outputs[0],nm.inputs[1]); Lk(nm.outputs[0],b.inputs['Normal'])
    return m
# ---------------------------------------------------------------- 頂點色 Col（匯出成 COLOR_0）：rgb=顏色乘數（≤1）、a=乾燥度（1 乾、0 濕亮）
def vnoise(P,f=1.,seed=0):
    """平滑雜訊，P(n,3)，約 -1~1。"""
    from scipy import ndimage as nd
    if 'vn' not in _avg: a=nd.gaussian_filter(np.random.default_rng(5).standard_normal((48,48,48)),.8,mode='wrap'); _avg['vn']=(a/a.std()*.45).astype(np.float32)
    return nd.map_coordinates(_avg['vn'],(np.asarray(P,float)*f+seed*7.31).T%48,order=1,mode='grid-wrap')
def sstep(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def getcol(me):
    c=np.ones((len(me.vertices),4),np.float32); a=me.color_attributes.get('Col')
    if a: q=np.empty(len(me.vertices)*4,np.float32); a.data.foreach_get('color',q); c=q.reshape(-1,4)
    return c
def setcol(me,c):
    a=me.color_attributes.get('Col') or me.color_attributes.new(name='Col',type='FLOAT_COLOR',domain='POINT'); a.data.foreach_set('color',np.clip(c,0,1).astype(np.float32).ravel()); me.color_attributes.active_color=a; me.color_attributes.render_color_index=0
def coords(o):
    v=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); M=np.array(o.matrix_world); return v@M[:3,:3].T+M[:3,3]
def paint(o,mul=None,wet=None,dark=.42):
    """mul(n,3) 或 (n,) 乘到顏色；wet(n,) 0~1：變暗並降低粗糙度。"""
    c=getcol(o.data)
    if mul is not None: c[:,:3]*=np.asarray(mul,np.float32).reshape(len(c),-1)
    if wet is not None: w=np.clip(wet,0,1); c[:,:3]*=(1-dark*w)[:,None]; c[:,3]=np.minimum(c[:,3],1-w)
    setcol(o.data,c)
def detail_uv(o):
    """第二組 UV：方塊投影、單位公尺，給岩石的細節貼圖用（Unity 對應 Detail Map 的 UV1）。掃描石被不等比縮放後第一組 UV 會拉長，細節層不受影響。"""
    me=o.data; n=len(me.polygons); no=np.empty(n*3,np.float32); me.polygons.foreach_get('normal',no); k=np.abs(no.reshape(-1,3)).argmax(1); lt=np.empty(n,np.int32); me.polygons.foreach_get('loop_total',lt); vi=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',vi); A=np.array([(1,2),(0,2),(0,1)])[np.repeat(k,lt)]; p=coords(o)[vi]; uv=np.take_along_axis(p,A,1)
    a=me.uv_layers.active; l=me.uv_layers.get('Detail') or me.uv_layers.new(name='Detail'); l.data.foreach_set('uv',uv.astype(np.float32).ravel()); me.uv_layers.active=a or me.uv_layers[0]
def level_col(objs):
    """合併前：只要同組有一個帶頂點色，其他都補白，否則 join 會填成黑色。"""
    if any(o.data.color_attributes.get('Col') for o in objs):
        for o in objs:
            if not o.data.color_attributes.get('Col'): setcol(o.data,getcol(o.data))
def sdist(p,poly):
    """p (N,2) 到多邊形的帶號距離，外部為正。"""
    p=np.asarray(p,float).reshape(-1,2); poly=np.asarray(poly,float); b=np.roll(poly,-1,0); D=np.full(len(p),1e9); ins=np.zeros(len(p),bool)
    for q0,q1 in zip(poly,b):
        e=q1-q0; w=p-q0; t=np.clip((w@e)/(e@e+1e-12),0,1); D=np.minimum(D,np.hypot(*(w-t[:,None]*e).T)); c=((q0[1]>p[:,1])!=(q1[1]>p[:,1]))&(p[:,0]<(q1[0]-q0[0])*(p[:,1]-q0[1])/(q1[1]-q0[1]+1e-12)+q0[0]); ins^=c
    return np.where(ins,-D,D)
def rocklib():
    """build_onsen.library() 產生的掃描岩石庫：回傳 fn(i,lod)->(v,f,uv(面,3,2),材質名)"""
    z=np.load(ROOT+'/tools/raw/rocklib5.npz'); nm=[str(q) for q in z['names']]
    def get(i,l): mt,u=scan_uv(nm[i],z[f'{i}_{l}_u']); return z[f'{i}_{l}_v'].copy(),z[f'{i}_{l}_f'].copy(),u,mt
    return get
# 檜木貼圖（hinoki_planks，1.89 m 內 13 片板）：把 V 限制在單一片板內，貼圖的板縫不會出現在模型的木板上
HB=1.89/13; HIN=HB-.016
def hboard(r,w=0.):
    """隨機挑一片貼圖木板，回傳寬 w 的起始 V。"""
    return r.randrange(13)*HB+.008+r.random()*max(0.,HIN-w)
# ---------------------------------------------------------------- 幾何累積器：大量小零件全部塞進每材質一個 mesh
class MB:
    """mb=MB(seed); mb.beam(...); objs=mb.build('name')"""
    def __init__(s,seed=1): s.d={}; s.r=random.Random(seed); s.rc=random.Random(seed*31+7)   # rc 只給顏色/貼圖錯位用，不影響造形的亂數序列
    def _b(s,m): return s.d.setdefault(m,dict(v=[],n=[],uv=[],f=[],c=[]))
    def tone(s,m):
        """每根木料一個色調：同一批木頭也有深有淺。"""
        k={'wood_dark':(.62,1.),'hinoki':(.84,1.),'wood_grey':(.70,1.)}.get(m,(.76,1.)); k=s.rc.uniform(*k); w=s.rc.uniform(-.045,.045); return (min(1,k*(1+w)),k,min(1,k*(1-w)),1.)
    def raw(s,m,verts,normals,uvs,faces,c=None,fit=False):
        """c=單一頂點色或每點一色。檜木的 UV 若沒有先對準木板（fit），在這裡折返到單一片木板內。"""
        if m=='hinoki' and not fit: v0=hboard(s.rc,HIN); uvs=[(p[0],v0+HIN-abs((p[1]%(2*HIN))-HIN)) for p in uvs]
        if c is None and m[:4] in('wood','hino'): c=s.tone(m)
        verts=list(verts); b=s._b(m); o=len(b['v']); b['c']+=c if isinstance(c,list) else [c or (1.,1.,1.,1.)]*len(verts); b['v']+=[tuple(p) for p in verts]; b['n']+=[tuple(p) for p in normals]; b['uv']+=[tuple(p) for p in uvs]; b['f']+=[tuple(i+o for i in f) for f in faces]
    def beam(s,p0,p1,w,h,m,bevel=.006,up=(0,0,1),seg=.4,warp=0.,taper=1.,roll=0.):
        """p0->p1 的方料：w=寬(側向) h=高(up 向)。倒角、端面、沿長度分段、微彎(warp 公尺)。"""
        p0,p1=Vector(p0),Vector(p1); ax=p1-p0; L=ax.length
        if L<1e-5: return
        ax/=L; up=Vector(up)
        if abs(ax.dot(up))>.98: up=Vector((0,1,0)) if abs(ax.y)<.9 else Vector((1,0,0))
        sd=ax.cross(up).normalized(); up=sd.cross(ax).normalized()
        if roll: q=Quaternion(ax,roll); sd=q@sd; up=q@up
        bv=min(bevel,w*.3,h*.3,L*.3); a,b=w/2,h/2
        ring=[(a,-b+bv,1,0),(a,b-bv,1,0),(a-bv,b,0,1),(-a+bv,b,0,1),(-a,b-bv,-1,0),(-a,-b+bv,-1,0),(-a+bv,-b,0,-1),(a-bv,-b,0,-1),(a,-b+bv,1,0)]
        n=max(1,int(math.ceil((L-2*bv)/seg))) if seg else 1; ts=[bv+(L-2*bv)*i/n for i in range(n+1)]
        u0,v0=s.r.random()*7,s.r.random()*7; ph=s.r.random()*6.28; wx,wy=(s.r.uniform(-1,1)*warp,s.r.uniform(-1,1)*warp)
        V,N,U,F=[],[],[],[]
        per=[0]
        for i in range(8): per.append(per[-1]+math.hypot(ring[i+1][0]-ring[i][0],ring[i+1][1]-ring[i][1]))
        for t in ts:
            k=t/L; c=p0+ax*t; bow=math.sin(k*math.pi); c=c+sd*(wx*bow)+up*(wy*bow); tp=1+(taper-1)*k
            for i,(x,y,nx,ny) in enumerate(ring): V.append(c+sd*(x*tp)+up*(y*tp)); N.append(sd*nx+up*ny); U.append((u0+t,v0+per[i]))
        for j in range(n):
            for i in range(8): q=j*9+i; F.append((q,q+1,q+10,q+9))
        for end,t,sg in((0,0,-1),(1,L,1)):
            o=len(V); c=p0+ax*t; tp=taper if end else 1; base=0 if end==0 else n*9
            for i in range(8): x,y=ring[i][0],ring[i][1]; V.append(c+sd*(x*(1-2*bv/w)*tp)+up*(y*(1-2*bv/h)*tp)); N.append(ax*sg); U.append((u0+x,v0+y))
            for i in range(8):
                i2=(i+1)%8; f=(base+i,o+i,o+i2,base+i+1); F.append(f if end==0 else f[::-1])
            f=tuple(o+i for i in range(8)); F.append(f[::-1] if end==0 else f)
        if m[:4]=='wood':    # 端面：U 壓縮，看起來是年輪的平行弧線而不是拉長的木紋
            for i in range(len(V)-16,len(V)): U[i]=(u0+(U[i][0]-u0)*.08,U[i][1])
        if m!='hinoki': s.raw(m,V,N,U,[f[::-1] for f in F]); return
        # 檜木：四個面各自對到貼圖裡一片木板的內側；比貼圖木板寬的料等比放大木紋
        k=max(1.,(max(w,h)+.002)/HIN); V2=[];N2=[];U2=[];F2=[]; ub=s.rc.random()*1.89; bd=s.rc.randrange(13)*HB+.008
        for q in range(4):
            wd=per[2*q+2]-per[2*q]; vo=bd+s.rc.random()*max(0.,HIN-wd/k); o=len(V2); uo=ub+(q%2)*s.rc.random()
            for j,t in enumerate(ts):
                for i in range(3): e=j*9+2*q+i; V2.append(V[e]); N2.append(N[e]); U2.append((uo+t/k,vo+(per[2*q+i]-per[2*q])/k))
            for j in range(n):
                for i in range(2): e=o+j*3+i; F2.append((e+3,e+4,e+1,e))
        o9=9*len(ts); o=len(V2); V2+=V[o9:]; N2+=N[o9:]; U2+=[(ub+(x[0]-u0)*.08,bd+HIN/2+(x[1]-v0)/k) for x in U[o9:]]
        for e,(j,) in enumerate(((0,),(n,))):      # 端面與倒角
            c0=o+8*e; rg=[]
            for i in range(9): q=min(i//2,3); rg.append(q*(len(ts)*3)+j*3+(i-2*q))
            o3=len(V2); V2+=[V2[g] for g in rg]; N2+=[N2[g] for g in rg]; U2+=[(ub+.01,bd+HIN/2+(V[o9+8*e+(i%8)]-(p0 if e==0 else p1)).dot(up)/k) for i in range(9)]
            for i in range(8): f=(o3+i,c0+i,c0+(i+1)%8,o3+i+1); F2.append(f[::-1] if e==0 else f)
            f=tuple(c0+i for i in range(8)); F2.append(f if e==0 else f[::-1])
        s.raw(m,V2,N2,U2,F2,None,True)
    def box(s,c,size,m,bevel=.006,rotz=0.,seg=.4,warp=0.):
        """中心 c，size=(x,y,z)；木紋自動沿最長邊。"""
        x,y,z=size; c=Vector(c); R=Matrix.Rotation(rotz,3,'Z'); k=max(range(3),key=lambda i:size[i])
        d=R@Vector([(1,0,0),(0,1,0),(0,0,1)][k]); up=Vector((0,0,1)) if k!=2 else R@Vector((0,1,0))
        w,h=[(y,z),(x,z),(x,y)][k]; s.beam(c-d*size[k]/2,c+d*size[k]/2,w,h,m,bevel,up,seg,warp)
    def tube(s,pts,rad,m,seg=14,caps=True,noise_amp=0.,uvscale=1.):
        """沿折線的圓管。rad 可為數字或每點一值。"""
        pts=[Vector(p) for p in pts]; n=len(pts); rad=[rad]*n if not hasattr(rad,'__len__') else rad; V,N,U,F=[],[],[],[]
        t0=(pts[1]-pts[0]).normalized(); a=t0.orthogonal().normalized(); u=s.r.random()*5; L=0; prev=t0
        for j,p in enumerate(pts):
            t=(pts[min(j+1,n-1)]-pts[max(j-1,0)]).normalized(); a=(prev.rotation_difference(t)@a); a=(a-t*a.dot(t)).normalized(); b=t.cross(a); prev=t
            if j: L+=(p-pts[j-1]).length
            for i in range(seg+1):
                th=2*math.pi*i/seg; dr=a*math.cos(th)+b*math.sin(th); r=rad[j]
                if noise_amp and i<seg: r*=1+noise_amp*noise.noise(p*9+dr*2)
                elif noise_amp: r*=1+noise_amp*noise.noise(p*9+(a)*2)
                V.append(p+dr*r); N.append(dr); U.append((u+L*uvscale,max(rad)*th))
        w=seg+1
        for j in range(n-1):
            for i in range(seg): q=j*w+i; F.append((q,q+1,q+w+1,q+w))
        if caps:
            for j,sg in((0,-1),(n-1,1)):
                t=(pts[1]-pts[0] if j==0 else pts[-1]-pts[-2]).normalized()*sg; o=len(V); V.append(pts[j]); N.append(t); U.append((u,0))
                for i in range(seg+1): V.append(V[j*w+i]); N.append(t); U.append((u+.02*math.cos(i),.02*math.sin(i)))
                for i in range(seg): F.append((o,o+2+i,o+1+i) if sg<0 else (o,o+1+i,o+2+i))
        s.raw(m,V,N,U,F)
    def lathe(s,c,prof,m,seg=48,wob=0.,axis=None,sx=1.,sy=1.):
        """旋轉體：prof=[(半徑,高)...] 由下往上（外側），可折回做內壁。尖角處重複點即可。"""
        c=Vector(c); n=len(prof); V,N,U,F=[],[],[],[]; Q=Vector((0,0,1)).rotation_difference(Vector(axis)) if axis else None; ph=s.r.random()*9; L=0
        for j,(r,z) in enumerate(prof):
            a=prof[max(j-1,0)]; b=prof[min(j+1,n-1)]; dr,dz=b[0]-a[0],b[1]-a[1]; l=math.hypot(dr,dz) or 1; nr,nz=dz/l,-dr/l
            if j: L+=math.hypot(r-prof[j-1][0],z-prof[j-1][1])
            for i in range(seg+1):
                th=2*math.pi*(i%seg)/seg; q=1+wob*noise.noise(Vector((math.cos(th)*1.3+ph,math.sin(th)*1.3,z*3))); p=Vector((r*q*math.cos(th)*sx,r*q*math.sin(th)*sy,z)); nn=Vector((nr*math.cos(th),nr*math.sin(th),nz))
                if Q: p=Q@p; nn=Q@nn
                V.append(c+p); N.append(nn); U.append((2*math.pi*max(.02,max(x[0] for x in prof))*i/seg,L))
        w=seg+1
        for j in range(n-1):
            for i in range(seg): q=j*w+i; F.append((q,q+1,q+w+1,q+w))
        s.raw(m,V,N,U,F)
    def grid(s,fn,nu,nv,m,uvs=(1,1),flip=False,double=0.):
        """參數曲面 fn(u,v)->(x,y,z)，u,v∈[0,1]；布、紙、雪面。double>0 時加厚成雙面（公尺）。"""
        P=[[Vector(fn(i/nu,j/nv)) for i in range(nu+1)] for j in range(nv+1)]
        def nrm(i,j):
            a=P[j][min(i+1,nu)]-P[j][max(i-1,0)]; b=P[min(j+1,nv)][i]-P[max(j-1,0)][i]; n=a.cross(b); n=n.normalized() if n.length>0 else Vector((0,0,1)); return -n if flip else n
        NN=[[nrm(i,j) for i in range(nu+1)] for j in range(nv+1)]; w=nu+1
        def put(off,sg):
            V=[P[j][i]+NN[j][i]*off for j in range(nv+1) for i in range(w)]; N=[NN[j][i]*sg for j in range(nv+1) for i in range(w)]; U=[(uvs[0]*i/nu,uvs[1]*j/nv) for j in range(nv+1) for i in range(w)]
            F=[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i) for j in range(nv) for i in range(nu)]
            if (sg<0)!=flip: F=[f[::-1] for f in F]
            s.raw(m,V,N,U,F)
        if double: 
            put(double/2,1); put(-double/2,-1)
            idx=[(i,0) for i in range(nu)]+[(nu,j) for j in range(nv)]+[(i,nv) for i in range(nu,0,-1)]+[(0,j) for j in range(nv,0,-1)]
            for k in range(len(idx)):
                (i,j),(i2,j2)=idx[k],idx[(k+1)%len(idx)]; a,b=P[j][i],P[j2][i2]; na,nb=NN[j][i],NN[j2][i2]; q=[a+na*double/2,a-na*double/2,b-nb*double/2,b+nb*double/2]; fn_=(q[1]-q[0]).cross(q[3]-q[0]); fn_=fn_.normalized() if fn_.length>0 else Vector((0,0,1)); f=(0,1,2,3)
                if flip: fn_=-fn_; f=f[::-1]
                s.raw(m,q,[fn_]*4,[(0,0),(0,.01),(.01,.01),(.01,0)],[f])
        else: put(0,1)
    def text(s,txt,c,size,m,normal=(0,-1,0),up=(0,0,1),vertical=False,font='YujiBoku-Regular.ttf',depth=.002):
        """真字型文字（SIL OFL Yuji Boku）。c=中心；法線=字面朝向。vertical=直書。"""
        f=bpy.data.fonts.load(f'{ROOT}/public/fonts/{font}',check_existing=True); n=Vector(normal).normalized(); up=Vector(up); r=up.cross(n).normalized(); up=n.cross(r); chars=list(txt) if vertical else [txt]; H=len(chars)
        for k,ch in enumerate(chars):
            cu=bpy.data.curves.new('t','FONT'); cu.body=ch; cu.font=f; cu.size=size; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=depth/2; cu.resolution_u=4; o=bpy.data.objects.new('t',cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
            me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); off=Vector(c)+(up*((H-1)/2-k)*size*1.02 if vertical else Vector((0,0,0)))
            bb=[v.co.copy() for v in me.vertices]
            if vertical and bb: cx=(min(v.x for v in bb)+max(v.x for v in bb))/2; cy=(min(v.y for v in bb)+max(v.y for v in bb))/2
            else: cx=cy=0
            M=Matrix((r,up,n)).transposed(); me.calc_loop_triangles()
            for t in me.loop_triangles:
                tn=M@t.normal; s.raw(m,[off+M@(Vector((bb[i].x-cx,bb[i].y-cy,bb[i].z))) for i in t.vertices],[tn]*3,[(0,0)]*3,[(0,1,2)])
            bpy.data.objects.remove(o)
    def add_obj(s,o,m=None):
        """把一般 Blender 物件（會套用 modifier）併進來；沒有 UV 時自動用箱型投影。"""
        dg=bpy.context.evaluated_depsgraph_get(); dg.update(); e=o.evaluated_get(dg); me=e.to_mesh(); M=o.matrix_world; NM=M.to_3x3().inverted_safe().transposed(); me.calc_loop_triangles(); uvl=me.uv_layers.active; cn=me.corner_normals; col=getcol(me)
        for t in me.loop_triangles:
            mm=m or (me.materials[t.material_index].name if me.materials and me.materials[t.material_index] else 'stone_dark'); b=s._b(mm); o_=len(b['v'])
            for vi,li in zip(t.vertices,t.loops):
                p=M@me.vertices[vi].co; n=(NM@cn[li].vector).normalized(); b['v'].append(tuple(p)); b['n'].append(tuple(n)); b['c'].append(tuple(map(float,col[vi]))); fnn=t.normal
                if uvl: u=uvl.data[li].uv; b['uv'].append((u[0],u[1]))
                else:
                    a=[abs(x) for x in fnn]; k=a.index(max(a)); q=me.vertices[vi].co; b['uv'].append([(q.y,q.z),(q.x,q.z),(q.x,q.y)][k])
            b['f'].append((o_,o_+1,o_+2))
        e.to_mesh_clear()
    def merge(s,other,M=None):
        """把另一個 MB 以 4x4 矩陣 M 複製進來（同一零件多次擺放）。"""
        M=M or Matrix(); R=M.to_3x3().inverted_safe().transposed()
        for m,b in other.d.items(): s.raw(m,[M@Vector(v) for v in b['v']],[(R@Vector(n)).normalized() for n in b['n']],b['uv'],b['f'],list(b['c']),True)
    def build(s,name):
        out=[]
        for m,b in s.d.items():
            me=bpy.data.meshes.new(f'{name}__{m}'); me.from_pydata(b['v'],[],b['f']); uv=me.uv_layers.new(name='UVMap'); idx=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',idx); uv.data.foreach_set('uv',np.asarray(b['uv'],dtype=np.float32)[idx].ravel())
            me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.normals_split_custom_set_from_vertices(b['n']); me.materials.append(mat(m)); o=bpy.data.objects.new(f'{name}__{m}',me); bpy.context.scene.collection.objects.link(o); out.append(o); cc=np.asarray(b['c'],np.float32)
            if len(cc) and cc.min()<.999: setcol(me,cc)
        return out
# ---------------------------------------------------------------- 有機形狀
def rock(seed,size=(1,.8,.6),detail=5,flat_top=0.,chips=15,mat_name='stone_dark',strata=.0):
    """天然巨岩：二十面體 → 多個隨機平面削切(稜角) → 多尺度位移。回傳 Blender 物件(原點在底部中央附近)。"""
    r=random.Random(seed); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=detail,radius=1.)
    planes=[(Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,.7))).normalized(),r.uniform(.5,.84)) for _ in range(chips)]
    if flat_top: planes.append((Vector((r.uniform(-.12,.12),r.uniform(-.12,.12),1)).normalized(),flat_top))
    off=Vector((r.random()*50,r.random()*50,r.random()*50))
    for v in bm.verts:
        p=v.co.copy()
        for n,d in planes:
            k=p.dot(n)-d
            if k>0: p-=n*k*.94
        q=p*1.0+off; rid=1-abs(noise.noise(q*1.7)); p+=p.normalized()*(noise.noise(q*.9)*.12+(rid-.6)*.10+noise.fractal(q*4,1.,2.1,4)*.035)
        crack=abs(noise.noise(q*2.3+Vector((7,1,3)))); p-=p.normalized()*max(0,.05-crack)*1.1
        if strata: p.z+=strata*math.sin(p.z*14+noise.noise(q)*4)*.03
        v.co=Vector((p.x*size[0]/2,p.y*size[1]/2,p.z*size[2]/2))
    bm.normal_update(); me=bpy.data.meshes.new('rock'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(mat(mat_name)); o=bpy.data.objects.new('rock',me); bpy.context.scene.collection.objects.link(o); box_uv(o); return o
def box_uv(o,scale=1.):
    me=o.data; uv=me.uv_layers.active or me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        a=[abs(x) for x in p.normal]; k=a.index(max(a))
        for li in p.loop_indices: q=me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv=[(q.y*scale,q.z*scale),(q.x*scale,q.z*scale),(q.x*scale,q.y*scale)][k]
def import_ph(asset,decimate=1.,mat_name='stone_dark'):
    """匯入 Poly Haven 掃描模型（tools/raw/<asset>），回傳物件列表。幾何是掃描的，改用我們的材質；UV 換成公尺箱型。"""
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{ROOT}/tools/raw/{asset}/{asset}.gltf'); new=[o for o in bpy.data.objects if o not in before]; out=[]
    for o in new:
        if o.type!='MESH': continue
        M=o.matrix_world.copy(); o.parent=None; o.data.transform(M); o.matrix_world=Matrix()
        if decimate<1: d=o.modifiers.new('d','DECIMATE'); d.ratio=decimate; bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.modifier_apply(modifier='d')
        if mat_name: o.data.materials.clear(); o.data.materials.append(mat(mat_name)); [setattr(p,'material_index',0) for p in o.data.polygons]; box_uv(o)
        out.append(o)
    for o in new:
        if o.type!='MESH': bpy.data.objects.remove(o)
    return out
def snow_on(objs,T=.08,R=.12,res=.03,nmin=.45,bounds=None,seed=0,smooth=1.5,over=.35,jump=None,zmax=None):
    """在 objs 上面長出有厚度、圓潤、微微外垂的積雪（高度場+圓邊+外懸）。回傳 mesh 物件(材質 snow)。
    T=厚度 R=圓邊半徑 res=格距。小物 res .008~.015，岩石 .03，屋頂 .06。"""
    from scipy import ndimage as nd
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); V=[];F=[]
    for o in objs:
        me=o.evaluated_get(dg).to_mesh(); M=o.matrix_world; b=len(V); V+=[M@v.co for v in me.vertices]; F+=[tuple(i+b for i in p.vertices) for p in me.polygons]
    bvh=BVHTree.FromPolygons(V,F); a=np.array([v[:] for v in V]); lo,hi=a.min(0),a.max(0)
    if bounds: lo[:2]=np.maximum(lo[:2],bounds[0]); hi[:2]=np.minimum(hi[:2],bounds[1])
    pad=res*3; xs=np.arange(lo[0]-pad,hi[0]+pad,res); ys=np.arange(lo[1]-pad,hi[1]+pad,res); H=np.full((len(ys),len(xs)),np.nan); dn=Vector((0,0,-1)); zt=(zmax if zmax is not None else hi[2])+1
    for j,y in enumerate(ys):
        for i,x in enumerate(xs):
            h=bvh.ray_cast(Vector((x,y,zt)),dn)
            if h[0] is not None and abs(h[1].z)>nmin: H[j,i]=h[0].z
    ok=~np.isnan(H); J=jump or max(res*2.2,T*.9); Hf=np.where(ok,H,-1e3); mx=nd.maximum_filter(Hf,3); edge=ok&(mx-Hf>J); ok&=~edge; ok=nd.binary_opening(ok,iterations=1)
    lab,k=nd.label(ok)
    if k: 
        sz=nd.sum(ok,lab,range(1,k+1)); 
        for i,q in enumerate(sz):
            if q<12: ok[lab==i+1]=False
    if not ok.any(): return None
    d=nd.distance_transform_edt(ok)*res; rng=np.random.default_rng(seed); nz=nd.gaussian_filter(rng.standard_normal(H.shape),max(1,.18/res)); nz/=max(1e-9,np.abs(nz).max()); t=np.clip((d-res*.5)/R,0,1); th=T*np.sqrt(1-(1-t)**2)*(1+.35*nz)
    Z=np.where(ok,np.nan_to_num(H),0)+0; w=ok.astype(float); sg=smooth; Zs=nd.gaussian_filter(Z*w,sg)/np.maximum(nd.gaussian_filter(w,sg),1e-6); top=np.where(ok,np.maximum(Zs*t+Z*(1-t),Z)+th,0)
    top=np.where(ok,nd.gaussian_filter(top*w,.8)/np.maximum(nd.gaussian_filter(w,.8),1e-6),0); idx=-np.ones(H.shape,int); verts=[]; js,is_=np.nonzero(ok); gy,gx=np.gradient(nd.gaussian_filter(d,1.2))
    for j,i in zip(js,is_):
        e=max(0,1-d[j,i]/(R*1.0)); g=math.hypot(gx[j,i],gy[j,i])+1e-9; o_=over*R*e*e*1.; idx[j,i]=len(verts); verts.append((xs[i]-gx[j,i]/g*o_,ys[j]-gy[j,i]/g*o_,top[j,i]))
    faces=[]
    for j,i in zip(js,is_):
        if j+1<ok.shape[0] and i+1<ok.shape[1]:
            q=(idx[j,i],idx[j,i+1],idx[j+1,i+1],idx[j+1,i])
            if min(q)>=0 and max(verts[k][2] for k in q)-min(verts[k][2] for k in q)<J*2+T: faces.append(q)
    me=bpy.data.meshes.new('snow'); me.from_pydata(verts,[],faces); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bd=[e for e in bm.edges if e.is_boundary]; bv={v for e in bd for v in e.verts}
    for _ in range(3):
        np_={v:sum((e.other_vert(v).co for e in v.link_edges if e.is_boundary),Vector())/max(1,sum(e.is_boundary for e in v.link_edges)) for v in bv}
        for v,p in np_.items(): v.co=v.co.lerp(p,.5)
    r_=bmesh.ops.extrude_edge_only(bm,edges=bd); nv=[g for g in r_['geom'] if isinstance(g,bmesh.types.BMVert)]
    for v in nv:
        inn=Vector((0,0,0))
        for e in v.link_edges:
            o2=e.other_vert(v)
            if o2 in bv:
                c=[x.other_vert(o2).co for x in o2.link_edges if x.other_vert(o2) not in nv and x.other_vert(o2) not in bv]
                if c: inn=(sum(c,Vector())/len(c)-o2.co)
        inn.z=0; v.co+=inn.normalized()*res*.8 if inn.length>0 else inn; v.co.z-=min(T*.5,res*1.2)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    if sum(p.normal.z*p.area for p in me.polygons)<0: me.flip_normals()
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(mat('snow')); o=bpy.data.objects.new('snow',me); bpy.context.scene.collection.objects.link(o); box_uv(o); return o
def voxel(o,size=.04,smooth=4):
    """voxel remesh + 平滑：把疊在一起的雪塊/布團融成一體。"""
    m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=size; m.use_smooth_shade=True; s=o.modifiers.new('s','SMOOTH'); s.factor=.6; s.iterations=smooth; return o
def displace(o,amp=.02,scale=3.,seed=0):
    off=Vector((seed*3.1,seed*1.7,seed*.9))
    for v in o.data.vertices: v.co+=v.normal*noise.fractal(v.co*scale+off,1.,2.,3)*amp
    o.data.update()
# ---------------------------------------------------------------- 匯出 / 預覽
def export(name,objs=None):
    """寫 public/models/<name>.glb（每材質一個 mesh）。"""
    objs=[o for o in(objs or bpy.context.scene.objects) if o.type=='MESH']; bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    os.makedirs(ROOT+'/public/models',exist_ok=True); p=f'{ROOT}/public/models/{name}.glb'
    bpy.ops.export_scene.gltf(filepath=p,export_format='GLB',use_selection=True,export_materials='PLACEHOLDER' if False else 'EXPORT',export_image_format='NONE',export_apply=True,export_yup=True,export_animations=False,export_vertex_color='ACTIVE')
    print('EXPORT',name,sum(len(o.data.polygons) for o in objs),'faces',os.path.getsize(p)//1024,'KB')
class GpuLock:
    """全專案共用：同一時間只有一個程式能用 GPU 算圖。"""
    P=ROOT+'/.gpu.lock'
    def __enter__(s):
        t=time.time()
        while True:
            try: os.mkdir(s.P); return s
            except FileExistsError:
                try:
                    if time.time()-os.path.getmtime(s.P)>240: os.rmdir(s.P)
                except OSError: pass
                time.sleep(.5)
                if time.time()-t>600: raise RuntimeError('GPU lock timeout')
    def __exit__(s,*a):
        try: os.rmdir(s.P)
        except OSError: pass
def cycles(samples=48,res=(900,700)):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices(); [setattr(d,'use',d.type=='OPTIX') for d in pr.devices]
    sc.cycles.device='GPU'; sc.cycles.samples=samples; sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'; sc.render.resolution_x,sc.render.resolution_y=res; sc.render.resolution_percentage=100; sc.view_settings.view_transform='AgX'; return sc
def preview(out,cam,target,lens=45,res=(900,700),samples=40,style='night',lights=(),exposure=0.,ground=None):
    """Cycles 預覽 → 絕對或相對 ROOT 的 png/jpg。style: 'studio' 中性棚燈 / 'night' 冷月光+暖燈。lights=[(pos,watt,(r,g,b),radius)]。ground=高度則鋪雪地。"""
    sc=cycles(samples,res); tmp=[]
    def L(kind,loc,e,col,size,tgt=None):
        l=bpy.data.lights.new('pv',kind); l.energy=e; l.color=col
        if kind=='AREA': l.size=size
        elif kind=='SUN': l.angle=size
        else: l.shadow_soft_size=size
        o=bpy.data.objects.new('pv',l); o.location=loc; sc.collection.objects.link(o); tmp.append(o)
        if tgt is not None: o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    w=bpy.data.worlds.new('pv'); w.use_nodes=True; sc.world=w; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); t=Vector(target); c=Vector(cam); D=(c-t).length
    if style=='studio': bg.inputs[0].default_value=(.5,.55,.6,1); bg.inputs[1].default_value=.35; L('AREA',t+Vector((-D,-D*.6,D*1.1)),60*D*D,(1,.93,.85),D*.6,t); L('AREA',t+Vector((D*1.1,D*.6,D*.7)),40*D*D,(.75,.85,1),D*.4,t)
    else: bg.inputs[0].default_value=(.1,.16,.3,1); bg.inputs[1].default_value=.25; L('SUN',t+Vector((3,10,6)),.8,(.6,.75,1),.01,t)
    for l in lights: L('POINT',l[0],l[1],l[2],l[3] if len(l)>3 else .03)
    if ground is not None:
        me=bpy.data.meshes.new('g'); s=40; me.from_pydata([(-s,-s,ground),(s,-s,ground),(s,s,ground),(-s,s,ground)],[],[(0,1,2,3)]); me.materials.append(mat('snow')); g=bpy.data.objects.new('g',me); sc.collection.objects.link(g); tmp.append(g)
    cd=bpy.data.cameras.new('pv'); cd.lens=lens; cd.clip_start=.02; co=bpy.data.objects.new('pv',cd); co.location=c; co.rotation_euler=(t-c).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(co); sc.camera=co; tmp.append(co)
    sc.view_settings.exposure=exposure; p=out if os.path.isabs(out) else f'{ROOT}/{out}'; os.makedirs(os.path.dirname(p),exist_ok=True); sc.render.filepath=p; sc.render.image_settings.file_format='JPEG' if p.endswith('jpg') else 'PNG'
    with GpuLock(): bpy.ops.render.render(write_still=True)
    for o in tmp: bpy.data.objects.remove(o)
    print('PREVIEW',p)
def frame_mat(name):
    """layout frame → Blender 世界矩陣（三維座標 (x,y,z)three → (x,-z,y)）。"""
    f=LAYOUT['frames'][name]; x,y,z=f['pos']; return Matrix.Translation((x,-z,y))@Matrix.Rotation(math.radians(f['yaw']),4,'Z')
if __name__=='__main__': dump_materials(); print('materials.json ok',len(MATS))
