# 素材與授權

只列成品實際用到的外部素材。`public/tex/` 裡另有 cedar_planks、dark_wood、fine_wood、granite、slate、snow_b、weathered、wooden_wall 幾組沒有用到的貼圖，同樣來自 Poly Haven（CC0）。

依據：貼圖比對自 `public/models/*.glb` 的材質名稱、`public/data/materials.json` 和 `src/`；模型比對自 `tools/build_onsen.py`、`tools/build_baths.py`；Poly Haven 的名稱與作者取自其官方 API 的資料。

## 貼圖：Poly Haven（CC0）

授權說明：https://polyhaven.com/license

檔案在 `public/tex/`，檔名為「本地名稱_a / _n / _d.jpg」。

| 本地名稱 | 素材 | 作者 | 來源 |
|---|---|---|---|
| bamboo | Bamboo Veneer | Jenelle van Heerden | https://polyhaven.com/a/bamboo_veneer |
| cedar_bark | Japanese Cedar Bark | Charlotte Baglioni | https://polyhaven.com/a/japanese_cedar_bark |
| clay | Clay Plaster | Amal Kumar | https://polyhaven.com/a/clay_plaster |
| hessian | Hessian 230 | colormass, Rico Cilliers | https://polyhaven.com/a/hessian_230 |
| hinoki | Hinoki Planks | Charlotte Baglioni | https://polyhaven.com/a/hinoki_planks |
| linen | Rough Linen | colormass, Rico Cilliers | https://polyhaven.com/a/rough_linen |
| pebbles | Ganges River Pebbles | Amal Kumar | https://polyhaven.com/a/ganges_river_pebbles |
| pine_bark | Pine Bark | Dimitrios Savva | https://polyhaven.com/a/pine_bark |
| plaster | White Plaster Rough 01 | Rob Tuytel | https://polyhaven.com/a/white_plaster_rough_01 |
| rock | Rock Surface | Amal Kumar | https://polyhaven.com/a/rock_surface |
| rockface | Rock Boulder Dry | Dimitrios Savva, Rico Cilliers | https://polyhaven.com/a/rock_boulder_dry |
| snow | Snow 02 | Rob Tuytel | https://polyhaven.com/a/snow_02 |

## 貼圖：ambientCG（CC0）

授權說明：https://docs.ambientcg.com/license/ 。作者：Lennart Demes（ambientCG）。由 `tools/pack_tex.py` 整理成 `public/tex/<本地名稱>_{d,n,a}.jpg`。

| 本地名稱 | 素材 | 用途 | 來源 |
|---|---|---|---|
| wood_beam | Wood077 | 梁柱、外部老柱、欄杆 | https://ambientcg.com/a/Wood077 |
| wood_post | Wood076 | 室內柱、長押、門框、招牌 | https://ambientcg.com/a/Wood076 |
| wood_wall | Wood051 | 外牆板、格柵 | https://ambientcg.com/a/Wood051 |
| wood_floor | Wood049 | 木地板 | https://ambientcg.com/a/Wood049 |
| wood_table | Wood066 | 桌面、櫃、椅、棚 | https://ambientcg.com/a/Wood066 |
| wood_old | Wood059 | 戶外風化木：橋、門 | https://ambientcg.com/a/Wood059 |
| wood_pale | Wood095 | 障子框、較新的杉木 | https://ambientcg.com/a/Wood095 |
| rock_a | Rock030 | 沒有掃描 UV 的大岩 | https://ambientcg.com/a/Rock030 |
| rock_b | Rock032 | 池壁、岩石細節層 | https://ambientcg.com/a/Rock032 |
| granite_cut | Granite002B | 石燈籠、石座、切石 | https://ambientcg.com/a/Granite002B |
| cer_clay | Clay007 | 陶甕、茶壺 | https://ambientcg.com/a/Clay007 |
| cer_ash | Clay005 | 灰釉陶器 | https://ambientcg.com/a/Clay005 |
| cer_blue | GlazedTerracotta002 | 藍釉 | https://ambientcg.com/a/GlazedTerracotta002 |
| cer_white | GlazedTerracotta003 | 白釉、綠釉 | https://ambientcg.com/a/GlazedTerracotta003 |

## 枝葉貼圖：Poly Haven（CC0）

只使用樹木模型附的枝葉貼圖。`tools/pack_leaves.py` 裁出小枝、重新排版成 `leaf_*`，再由枝葉輪廓產生同版面的積雪 `snow_{fir,pine,shrub}_d.png`。

| 本地名稱 | 素材 | 作者 | 來源 |
|---|---|---|---|
| leaf_fir | Fir Tree 01 | Rob Tuytel, Rico Cilliers | https://polyhaven.com/a/fir_tree_01 |
| leaf_pine | Pine Tree 01 | Rob Tuytel, Rico Cilliers | https://polyhaven.com/a/pine_tree_01 |
| leaf_shrub | Searsia Lucida | James Ray Cock, Jenelle van Heerden | https://polyhaven.com/a/searsia_lucida |

## 岩石掃描模型：Poly Haven（CC0）

外形經過減面、縮放和變形，保留原本的 UV，並使用素材自己的顏色、法線、粗糙度貼圖（`public/tex/scan_*`，只做小幅色調調整）。Rock Moss Set 01／02 原本多顆共用一張 4K 貼圖，已裁成每顆一張。成品在 `public/models/` 的岩石與浴池模型裡。

| 素材 | 作者 | 來源 |
|---|---|---|
| Boulder 01 | Rico Cilliers | https://polyhaven.com/a/boulder_01 |
| Namaqualand Boulder 03 | Jenelle van Heerden, Dario Barresi | https://polyhaven.com/a/namaqualand_boulder_03 |
| Namaqualand Boulder 04 | Jenelle van Heerden | https://polyhaven.com/a/namaqualand_boulder_04 |
| Namaqualand Boulder 05 | Jenelle van Heerden, Dario Barresi | https://polyhaven.com/a/namaqualand_boulder_05 |
| Namaqualand Boulder 06 | Greg Zaal, Jenelle van Heerden | https://polyhaven.com/a/namaqualand_boulder_06 |
| Namaqualand Stones 01 | Greg Zaal, Jenelle van Heerden | https://polyhaven.com/a/namaqualand_stones_01 |
| Rock 07 | Jenelle van Heerden | https://polyhaven.com/a/rock_07 |
| Rock 09 | Jenelle van Heerden | https://polyhaven.com/a/rock_09 |
| Rock Moss Set 01 | Kless Gyzen | https://polyhaven.com/a/rock_moss_set_01 |
| Rock Moss Set 02 | Kless Gyzen | https://polyhaven.com/a/rock_moss_set_02 |
| Stone 01 | Dario Barresi, Rico Cilliers | https://polyhaven.com/a/stone_01 |

## 字型：SIL Open Font License 1.1

Copyright 2021 The Yuji Project Authors。授權全文在 `public/fonts/OFL.txt`。

| 字型 | 用途 | 來源 |
|---|---|---|
| Yuji Syuku | 網頁介面 | https://github.com/Kinutafontfactory/Yuji |
| Yuji Boku | 場景裡的招牌、掛軸、木牌文字 | https://github.com/Kinutafontfactory/Yuji |

## 程式庫：MIT

| 名稱 | 版本 | 來源 | 授權檔 |
|---|---|---|---|
| three.js | 0.188.0 | https://github.com/mrdoob/three.js | `vendor/three/LICENSE` |

## 自製

旅館、內裝、浴池結構、橋、燈籠、樹木與灌木、庭園小物、地形，都由 `tools/` 裡的腳本產生。`public/tex/trees_color.png` 和 `trees_normal.png` 由 `tools/build_plants.py` 產生。

