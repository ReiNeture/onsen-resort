# 宵雪庵：雪夜溫泉

在瀏覽器裡即時瀏覽的 3D 雪夜溫泉旅館。按一個按鈕，鏡頭會自動帶你走完全區，約 2 分鐘。

## 需要什麼

- Windows 10 或 11
- 新版的 Microsoft Edge 或 Google Chrome
- 獨立顯示卡（在 RTX 4060 Ti 8GB 上製作和測試）

不需要安裝其他東西，也不需要網路。

## 怎麼開啟

1. 雙擊資料夾裡的「**啟動.bat**」。
2. 會出現一個黑色視窗，瀏覽器接著自動打開。黑色視窗先不要關。
3. 畫面顯示「正在點燈」時是在載入。約 20～30 秒，電腦較慢會更久。

如果瀏覽器沒有自動打開，把黑色視窗裡「宵雪庵已啟動」後面的網址複製到 Edge 或 Chrome。

## 怎麼關閉

關掉瀏覽器分頁，再關掉黑色視窗。

## 怎麼操作

**導覽**

| 想做的事 | 操作 |
|---|---|
| 開始 | 按畫面下方的「開始導覽」 |
| 暫停、繼續 | 按「暫停」或「繼續」，也可以按空白鍵 |
| 結束 | 按「結束」或鍵盤的 Esc |
| 跳到某一段 | 點進度條；點進度條上的小點會跳到那一站 |

**自己逛**（沒有在導覽時）

| 想做的事 | 操作 |
|---|---|
| 環顧四周 | 點一下畫面，游標會隱藏，直接移動滑鼠（觸控螢幕：手指拖曳） |
| 叫回游標 | 按 Esc，就能按按鈕、調音量；再點畫面繼續環顧 |
| 拉近、拉遠 | 滑鼠滾輪 |
| 移動 | W 前、S 後、A 左、D 右 |
| 上升、下降 | E、Q |
| 走快一點 | 按住左邊的 Shift |

滑鼠幾秒不動，按鈕會自動淡出；動一下滑鼠就會回來。

**聲音**

第一次點擊畫面後開始播放。右下角可以靜音和調音量，下次開啟會記住。建議戴耳機，聽得出左右與遠近。

## 打不開時

| 看到什麼 | 怎麼辦 |
|---|---|
| 「找不到可用的連接埠」 | 關掉之前開過的黑色視窗，再雙擊一次「啟動.bat」 |
| 「這個瀏覽器沒有 WebGPU」 | 把 Edge 或 Chrome 更新到最新版，並更新顯示卡驅動程式 |
| 「載入失敗」 | 按 F5 重新整理。還是不行，就確認資料夾有完整複製 |
| 直接開 index.html，一直停在「正在點燈」 | 不能直接開 index.html，要從「啟動.bat」開 |
| 網頁突然連不上 | 黑色視窗被關掉了，重新雙擊「啟動.bat」 |
| 畫面很卡 | 關掉其他吃顯示卡的程式。或在網址最後加上 `?dpr=0.7` 再按 Enter，畫面會變模糊，但比較順 |

資料夾如果放在 OneDrive 裡，請先在資料夾上按右鍵，選「永遠保留在此裝置上」，等檔案下載完再開。

## 搬到別台電腦

把整個資料夾複製過去就能用。

如果裝過開發工具，`node_modules`、`tools/pyenv`、`tools/raw` 可以不用複製，不影響觀看。

---

## 給開發者

`npm start`（`node server.mjs`）會在 http://localhost:5178 開啟，可用環境變數 `PORT` 改埠號。

### 網址參數（`src/main.js`）

| 參數 | 作用 |
|---|---|
| `view` | 固定視角：`hero`、`washitsu`、`hinoki`、`irori`、`terrace`、`path` |
| `tour` | 導覽時間點（秒），停在那一刻，例如 `?tour=45` |
| `cam` | 自訂鏡頭：`x,y,z,看向x,看向y,看向z[,視角]` |
| `time` | 動畫起始時間（秒），預設 20 |
| `seed` | 亂數種子，預設 1 |
| `freeze=1` | 動畫靜止，讓截圖可以重現 |
| `ui=0` | 隱藏介面 |
| `dpr` | 解析度倍率上限，預設 1 |
| `audio=0` | 完全不載入聲音 |
| `pick` | 暫時換用其他音效候選，例如 `?pick=stream:st_high,owl:ow_malv` |

例：`http://localhost:5178/?view=hero&seed=1&time=20&freeze=1&ui=0`

### 環境音效

- 所有設定在 `public/data/audio.json`（座標、音量、衰減距離、間隔、房間遮蔽、採用的候選），改完重新整理就生效。開頭的 `_說明` 解釋每個欄位。
- 試聽與挑選：開著 `npm start`，打開 http://localhost:5178/audio_preview.html 。選好後按「下載 audio.json」，覆蓋 `public/data/audio.json`。
- 換或加錄音：在 `tools/audio_sources.json` 加一筆，原始檔放 `tools/raw/audio/<id>/src.wav`，執行 `python tools/build_audio.py <id>`。會產生 `audio_master/`（母帶 WAV，不進版本庫）和 `public/audio/`（網頁用 Opus），並更新 `audio.json` 的候選清單。
- 原始錄音不在專案裡：`python tools/fetch_audio.py` 重新下載（約 0.8 GB）。需要的套件：numpy、scipy、soundfile、soxr、av。
- 檢查：`node tools/audio_check.mjs 5178 files`（解碼、峰值、接縫）、`play`（播放控制與輸出峰值）、`events`（隨機間隔，約 7 分鐘），`node tools/audio_levels.mjs`（沿導覽計算各種聲音的響度）。

### 重建模型的順序

Python 腳本一律用 `tools/pyenv/Scripts/python <腳本>` 執行（Python 3.11、bpy 5.0.1），在專案根目錄下指令。

1. `node tools/fetch_polyhaven.mjs`：下載素材（Poly Haven、ambientCG），再執行 `tools/pack_tex.py` 和 `tools/pack_leaves.py`、`tools/pack_needles.py` 整理成 `public/tex`（這三支讀下載檔，加 `-I` 執行）
2. `tools/layout.py`：產生 `layout.json`
3. `tools/lib/onsen.py`：產生 `materials.json`
4. `tools/build_ryokan.py`，再 `tools/build_interior.py`
5. `tools/build_onsen.py`
6. `tools/build_baths.py bridge hinoki terrace ashiyu`（要在第 5 步之後；不加參數只會建橋）
7. `tools/build_lanterns.py`、`tools/build_plants.py`、`tools/build_garden.py`
8. `tools/lod.py`：產生遠景用的簡化模型（灌木的 `_lod`、`_far` 由 `tools/build_plants.py` 直接產生）
9. `tools/terrain.py`：地形
10. `node tools/tour_path.mjs`：需要先開著 `npm start`
11. `tools/collision.py`：碰撞資料，並檢查導覽路徑的淨空
12. `tools/bake_gi.py a b`：烘焙室內與全區的間接光

檢查工具：`node tools/tour_run.mjs` 從頭播完導覽並測所有按鈕（加 `--q=audio=0` 可比較關掉聲音的 fps），`node tools/check_launch.mjs <資料夾>` 測啟動檔，`tools/mesh_audit.py` 找減面碎片和懸空礎石，`sh tools/views9n.sh <資料夾>` 拍六個主視角與三個植栽近景，`node tools/tri_report.mjs [對照資料夾]` 列出各模型面數。

準備工具：`npm install` 安裝 `node_modules`；在 `tools/pyenv` 建 Python 3.11 虛擬環境，安裝 bpy 5.0.1、numpy 1.26.4、scipy 1.17.1、pillow 13.0.0；第 1 步會把素材下載到 `tools/raw`。

更新 three.js 後，執行 `node tools/vendor.mjs` 把需要的檔案複製到 `vendor/three`。

素材來源與授權見 [CREDITS.md](CREDITS.md)。
