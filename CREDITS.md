# 素材與授權

只列成品實際用到的外部素材。`public/tex/` 裡另有 cedar_planks、dark_wood、fine_wood、granite、slate、snow_b、weathered、wooden_wall 幾組沒有用到的貼圖，同樣來自 Poly Haven（CC0）；leaf_pine、snow_pine（Pine Tree 01，https://polyhaven.com/a/pine_tree_01 ）與 leaf_shrub、snow_shrub（Searsia Lucida，James Ray Cock、Jenelle van Heerden，https://polyhaven.com/a/searsia_lucida ，CC0）改版後場景也不再使用。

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
| wood_post | Wood076 | 室內柱、長押、門框、直立招牌（較亮的色調） | https://ambientcg.com/a/Wood076 |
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

只使用樹木模型附的枝葉貼圖，沒有使用樹木模型本身。

- `leaf_fir`：`tools/pack_leaves.py` 裁出小枝、重新排版；同版面的積雪 `snow_fir_d.png` 由枝葉輪廓產生。用於近處杉樹。
- `needle_d`：`tools/pack_needles.py` 從同樣兩組掃描逐根裁出、拉直針葉（左半松、右半冷杉）。用於玄關松樹與常綠灌木的立體針葉。

| 本地名稱 | 素材 | 作者 | 來源 |
|---|---|---|---|
| leaf_fir、needle_d（右半） | Fir Tree 01 | Rob Tuytel, Rico Cilliers | https://polyhaven.com/a/fir_tree_01 |
| needle_d（左半） | Pine Tree 01 | Rob Tuytel, Rico Cilliers | https://polyhaven.com/a/pine_tree_01 |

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

## 環境音效：真實錄音（公有領域與 CC0）

檔案在 `public/audio/`，檔名為「音效__候選_變化.ogg」；由 `tools/build_audio.py` 從原始錄音剪輯（選段、單聲道或立體聲、去低頻、接循環、統一響度）。**粗體**是目前採用的候選，其餘是試聽頁裡的備選。原始檔網址與剪輯秒數在 `tools/audio_sources.json`。

- National Park Service：黃石與洛磯山國家公園的聲音庫頁面載明錄音屬公有領域，並希望註明出處。
- 公有領域標章（Public Domain Mark 1.0）：Internet Archive 上 radio aporee 等各錄音頁標示。
- CC0 1.0：Internet Archive 上 USC Cinema／Sunset Editorial 音效集各頁，以及 Wikimedia Commons 各檔案頁標示。

| 音效 | 候選 | 錄音 | 作者 | 授權 | 來源 |
|---|---|---|---|---|---|
| 溪流 | **st_romo** | romo-StreamAmbientROMO52516BlackCanyonTrailFinal1 | National Park Service | 公有領域 | https://www.nps.gov/romo/learn/photosmultimedia/soundlibrary.htm |
| 溪流 | st_high | Stream on the Slopes of Tromsdalstinden / Sálašoaivi  in North Norway / Sápmi - First mountain stream | anguscarlyle | Public Domain Mark 1.0 | https://archive.org/details/aporee_65128_75222 |
| 溪流 | st_acham | Simmerath, Deutschland - Bachplätschern / brook rippling | Matthes | Public Domain Mark 1.0 | https://archive.org/details/aporee_21935_25485 |
| 岩風呂 竹管出水 | **fo_toul** | Fountain in toulouse.ogg | aldor | 公有領域 | https://commons.wikimedia.org/wiki/File:Fountain_in_toulouse.ogg |
| 岩風呂 竹管出水 | st_bach | 2024-07-26 Molln (Oberösterreich) Bachlauf plätschert (Krumme Steyerling bei Piesslingerstraße).wav | DrTrumpet | CC0 1.0 | https://commons.wikimedia.org/wiki/File:2024-07-26_Molln_(Ober%C3%B6sterreich)_Bachlauf_pl%C3%A4tschert_(Krumme_Steyerling_bei_Piesslingerstra%C3%9Fe).wav |
| 岩風呂 上池落到下池 | **fa_britna** | 5222 Selce, Slovenija - Small waterfall from Britna stream | Bojan Marusic | Public Domain Mark 1.0 | https://archive.org/details/aporee_47314_53761 |
| 岩風呂 上池落到下池 | fa_monte | Sospirolo, Venetien, Italien - Monte Gena Small Waterfall | t.fille | Public Domain Mark 1.0 | https://archive.org/details/aporee_73066_85299 |
| 岩風呂 上池落到下池 | fa_swin | Swindale - Waterfall (two close mics) | Justin Bennett | Public Domain Mark 1.0 | https://archive.org/details/aporee_64815_74846 |
| 檜風呂 注水 | **sp_tub** | Red Library: Water 2 — R27-10-Water Pours into Tub.wav | USC Cinema / Sunset Editorial | CC0 1.0 | https://archive.org/details/Red_Library_Water_2 |
| 檜風呂 注水 | sp_pour | Water flowing pouring trickling.ogg | stephan | 公有領域 | https://commons.wikimedia.org/wiki/File:Water_flowing_pouring_trickling.ogg |
| 檜風呂 槽緣溢流 | **tr_rinn** | 2024-07-26 Molln (Oberösterreich) Rinnsal plätschert bei der Wiese im Wasserschutzgebiet Bräugrabenstraße.wav | DrTrumpet | CC0 1.0 | https://commons.wikimedia.org/wiki/File:2024-07-26_Molln_(Ober%C3%B6sterreich)_Rinnsal_pl%C3%A4tschert_bei_der_Wiese_im_Wasserschutzgebiet_Br%C3%A4ugrabenstra%C3%9Fe.wav |
| 檜風呂 槽緣溢流 | fa_petite | The Municipal District of Bandon-Kinsale, Irlande - Petite cascade sous le pont vers Kilmacsimon Quay | Aymeric Ducrocq | Public Domain Mark 1.0 | https://archive.org/details/aporee_69697_81164 |
| 壺湯 細水 | **tr_burn** | 363120 fractalstudios water-trickle.wav | FractalStudios | CC0 1.0 | https://commons.wikimedia.org/wiki/File:363120_fractalstudios_water-trickle.wav |
| 壺湯 細水 | sp_g17 | GOLD TAPE: 53 54 Water — G53-17-Water Trickle.wav | USC Cinema / Sunset Editorial | CC0 1.0 | https://archive.org/details/GOLD_TAPE_53_54_Water |
| 壺湯 細水 | tr_swale | Swale.ogg | Ksd5 | CC0 1.0 | https://commons.wikimedia.org/wiki/File:Swale.ogg |
| 赤湯 階梯落水 | **fa_chabot** | Cascade trail creek , Oakland, Ca, lake Chabot - Cascade trail creek | sidorjak | Public Domain Mark 1.0 | https://archive.org/details/aporee_15459_18003 |
| 赤湯 階梯落水 | fa_creek | Holy Transfiguration Monastic Park, Eagle Harbor Township, Michigan, United States - Creek Trail Falls | Pierrot Desperes | Public Domain Mark 1.0 | https://archive.org/details/aporee_73437_85824 |
| 赤湯 階梯落水 | st_fs1 | 7C45+2P Hollersbach im Pinzgau, Austria - Forest Stream 1 | htuggle | Public Domain Mark 1.0 | https://archive.org/details/aporee_65012_75095 |
| 足湯 注水 | **st_fs3** | 6CX6+H6 Hollersbach im Pinzgau, Austria - Forest Stream 3 | htuggle | Public Domain Mark 1.0 | https://archive.org/details/aporee_65014_75097 |
| 足湯 注水 | tr_bommie | 64 Daventry Rd, Bristol BS4 1DQ, UK - Bommie Trickle from Stream Pool | Richard Bentley | Public Domain Mark 1.0 | https://archive.org/details/aporee_66544_76944 |
| 源泉櫓 蒸氣 | **stm_fum** | yell-NorrisPorcelainBasinFumerole | National Park Service | 公有領域 | https://www.nps.gov/yell/learn/photosmultimedia/soundlibrary.htm |
| 源泉櫓 蒸氣 | stm_growl | yell-050301NorrisGeyserBasinBlackGrowlerSteamVentBinaural0101 | National Park Service | 公有領域 | https://www.nps.gov/yell/learn/photosmultimedia/soundlibrary.htm |
| 源泉櫓 冒泡 | **stm_small** | yell-NorrisPorcelainBasinFumarolesSmall | National Park Service | 公有領域 | https://www.nps.gov/yell/learn/photosmultimedia/soundlibrary.htm |
| 源泉櫓 冒泡 | bu_artist | yell-YELLArtistPaintPots141124 | National Park Service | 公有領域 | https://www.nps.gov/yell/learn/photosmultimedia/soundlibrary.htm |
| 源泉櫓 冒泡 | bu_beryl | yell-YELLBerylSpring20150315T45ms013 | National Park Service | 公有領域 | https://www.nps.gov/yell/learn/photosmultimedia/soundlibrary.htm |
| 囲炉裏 炭火 | **ir_peale** | yell-YELLPealeCabinWoodstove20160914T15ms | National Park Service | 公有領域 | https://www.nps.gov/yell/learn/photosmultimedia/soundlibrary.htm |
| 囲炉裏 炭火 | ir_dart | Dartington, Devon, UK - soundcamp2015dartington crackling fire | TonyW | Public Domain Mark 1.0 | https://archive.org/details/aporee_27776_32009 |
| 囲炉裏 炭火 | ir_wood | Firewood Crackling 4-14-2020 | USC Cinema / Sunset Editorial | Public Domain Mark 1.0 | https://archive.org/details/2020-04-14-20-53-37 |
| 鐵壺 沸騰 | **ke_daft** | Goss - Grove, Boulder, CO, USA - Boiling water | daytondaft | Public Domain Mark 1.0 | https://archive.org/details/aporee_16770_19512 |
| 鐵壺 沸騰 | ke_tin | Poznan, Kochanowskiego street - kettle warm up/cool down | maciej janasik | Public Domain Mark 1.0 | https://archive.org/details/aporee_40341_46074 |
| 雪夜微風與樹林風聲 | **wi_trnovo** | Trnovo, Slovenia - Wind in Trnovo forest | Bojan Marusic | Public Domain Mark 1.0 | https://archive.org/details/aporee_59135_67863 |
| 雪夜微風與樹林風聲 | wi_lgb | yell-040201LowerGeyserBasinWindInTreesBinaural01011 | National Park Service | 公有領域 | https://www.nps.gov/yell/learn/photosmultimedia/soundlibrary.htm |
| 雪夜微風與樹林風聲 | wi_gem | romo-WindAmbientGemLakeROMO52516Final1 | National Park Service | 公有領域 | https://www.nps.gov/romo/learn/photosmultimedia/soundlibrary.htm |
| 室內底噪 | **in_hotel** | Hotel room serviced. Aldeburgh, UK - Room tone with high gain and outside noises | David Pitt | Public Domain Mark 1.0 | https://archive.org/details/aporee_73747_86193 |
| 室內底噪 | in_cabin | yell-YELLCabinSoundsWind20160912T032 | National Park Service | 公有領域 | https://www.nps.gov/yell/learn/photosmultimedia/soundlibrary.htm |
| 樹枝或屋頂落雪 | **sn_body** | SSE Library: SNOW — SNOWImpt_Body falls in hard snow_CS_USC.wav | USC Cinema / Sunset Editorial | CC0 1.0 | https://archive.org/details/SSE_Library_SNOW |
| 樹枝或屋頂落雪 | sn_spruce | Hastings County Rd 62, Maynooth ON K0L 2S0 Canada - Snow Melt from Red Spruce | Elizabeth Chitty | Public Domain Mark 1.0 | https://archive.org/details/aporee_59756_68600 |
| 樹枝或屋頂落雪 | sn_sumava | Červená 43, 341 92 Kašperské Hory, Czechia - Sumava_snow falling from trees | Virgilio Oliveira | Public Domain Mark 1.0 | https://archive.org/details/aporee_47454_53926 |
| 屋簷滴水 | **dr_sill** | M. Valančiaus g. 24, Kaunas, Lithuania - Melting ice dripping | Marius Paulikas | Public Domain Mark 1.0 | https://archive.org/details/aporee_53004_60572 |
| 屋簷滴水 | dr_deck | Alytus, Alytus County, Lithuania - Melting snow droplets | Martynas Baranauskas | Public Domain Mark 1.0 | https://archive.org/details/aporee_71244_83103 |
| 屋簷滴水 | dr_g16 | GOLD TAPE: 53 54 Water — G53-16-Water Drip.wav | USC Cinema / Sunset Editorial | CC0 1.0 | https://archive.org/details/GOLD_TAPE_53_54_Water |
| 木造房屋吱嘎 | **cr_r29** | Red Library: Creaks — R29-31-Slow Wood Floor Creaks.wav | USC Cinema / Sunset Editorial | CC0 1.0 | https://archive.org/details/Red_Library_Creaks |
| 木造房屋吱嘎 | cr_wc | Šlavantai, Lithuania - Outdoor toilet cabin creaking in the wind | paulikasmarius | Public Domain Mark 1.0 | https://archive.org/details/aporee_49557_56510 |
| 木造房屋吱嘎 | cr_r23 | Red Library: Creaks — R23-02-Creaky Wooden Floor 2.wav | USC Cinema / Sunset Editorial | CC0 1.0 | https://archive.org/details/Red_Library_Creaks |
| 暖簾擺動 | **no_heavy** | Red Library: Foley Props 3 — R26-10-Shaking Heavy Cloth.wav | USC Cinema / Sunset Editorial | CC0 1.0 | https://archive.org/details/Red_Library_Foley_Props_3 |
| 暖簾擺動 | no_flap | Akti Miaouli, Chania 731 32, Greece - flaping in the wind | maciej janasik | Public Domain Mark 1.0 | https://archive.org/details/aporee_38243_43735 |
| 很遠的貓頭鷹 | **ow_colom** | Unnamed Road, 42220 Colombier, France - tawny owl singing | jeff42 | Public Domain Mark 1.0 | https://archive.org/details/aporee_43984_50047 |
| 很遠的貓頭鷹 | ow_malv | Female Tawny Owl - Malvern Wells Worcestershire, UK | david.j.pitt | Public Domain Mark 1.0 | https://archive.org/details/aporee_52802_60322 |
| 很遠的貓頭鷹 | ow_rcarl | Wind & Tide Playground - Owl | rcarlberg | Public Domain Mark 1.0 | https://archive.org/details/aporee_50785_58253 |
| 腳步 雪地 | fs_r45 | Red Library: Footsteps 2 — R10-45-Footsteps in Snow or Outdoor Terrain.wav | USC Cinema / Sunset Editorial | CC0 1.0 | https://archive.org/details/Red_Library_Footsteps_2 |
| 腳步 雪地 | fs_r35 | Red Library: Footsteps 2 — R10-35-Footsteps in Deep Snow.wav | USC Cinema / Sunset Editorial | CC0 1.0 | https://archive.org/details/Red_Library_Footsteps_2 |
| 腳步 石板 | ft_r50 | Red Library: Footsteps 2 — R10-50-Footsteps On Hard Stone.wav | USC Cinema / Sunset Editorial | CC0 1.0 | https://archive.org/details/Red_Library_Footsteps_2 |
| 腳步 石板 | ft_r05 | Red Library: Footsteps 1 — R10-05-Footsteps on Hard Tile Floor.wav | USC Cinema / Sunset Editorial | CC0 1.0 | https://archive.org/details/Red_Library_Footsteps_1 |
| 腳步 木橋 | fb_r43 | Red Library: Footsteps 2 — R10-43-Footsteps on Hard Hollow Floor.wav | USC Cinema / Sunset Editorial | CC0 1.0 | https://archive.org/details/Red_Library_Footsteps_2 |
| 腳步 木橋 | fb_r09 | Red Library: Footsteps 1 — R10-09-Heavy Boots on Wooden Floor.wav | USC Cinema / Sunset Editorial | CC0 1.0 | https://archive.org/details/Red_Library_Footsteps_1 |
| 腳步 木地板 | fw_r25 | Red Library: Footsteps 1 — R10-25-Steady Light Steps.wav | USC Cinema / Sunset Editorial | CC0 1.0 | https://archive.org/details/Red_Library_Footsteps_1 |
| 腳步 木地板 | fw_r24 | Red Library: Footsteps 1 — R10-24-Footsteps on Wooden Floor.wav | USC Cinema / Sunset Editorial | CC0 1.0 | https://archive.org/details/Red_Library_Footsteps_1 |
| 腳步 木地板 | fw_r07 | Red Library: Footsteps 4 — R19-07-Footsteps on wood with Leather.wav | USC Cinema / Sunset Editorial | CC0 1.0 | https://archive.org/details/Red_Library_Footsteps_4 |
| 障子拉門 開 | sh_r05 | Red Library: Doors — R09-05-Sliding Door.wav | USC Cinema / Sunset Editorial | CC0 1.0 | https://archive.org/details/Red_Library_Doors |
| 障子拉門 開 | sh_g33 | GOLD TAPE: 31 Doors — G31-33-Sliding Door.wav | USC Cinema / Sunset Editorial | CC0 1.0 | https://archive.org/details/GOLD_TAPE_31_Doors |
| 障子拉門 開 | sh_veranda | Sliding door of veranda opening.ogg | ezwa | 公有領域 | https://commons.wikimedia.org/wiki/File:Sliding_door_of_veranda_opening.ogg |
| 障子拉門 關 | sh_r06 | Red Library: Doors — R09-06-Sliding Door.wav | USC Cinema / Sunset Editorial | CC0 1.0 | https://archive.org/details/Red_Library_Doors |
| 障子拉門 關 | sh_sselock | SSE Library: DOORS — DOORSlid_Sliding wooden door; open close & lock_CS_USC.wav | USC Cinema / Sunset Editorial | CC0 1.0 | https://archive.org/details/SSE_Library_DOORS |
| 障子拉門 關 | sh_sse | SSE Library: DOORS — DOORSlid_Sliding wooden door_CHS_USC.wav | USC Cinema / Sunset Editorial | CC0 1.0 | https://archive.org/details/SSE_Library_DOORS |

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

