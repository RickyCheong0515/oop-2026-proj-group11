# Star Defender 版本演進

依四份 ZIP 的實際內容重建，提交時間代表整理時間。v1.0 沿用 main 的 55d5d62。兩份 Pages 封裝比對時先移除外層 StarDefender_GitHub/。未標版號的 Pages 版由 game.py 視窗標題 AOOP 1.2 確認。

## v2.0.0　正式發布

- Windows x64 安裝版及免安裝版內含 Pygame、繁中字型和 C++ 碰撞模組。兩版共用目前使用者的存檔目錄。
- 繁中與英文介面、三種難度、分級最高分、教學、武器、護盾和四種首領沿用既有玩法。
- 新增 39 個類別的 UML、射擊循序圖、建置手冊和自動檢查。網頁版和桌面版共用版本號。
- 期末素材包含 30 秒有聲情境錄影、離線互動展示頁、五分鐘講稿與答辯題庫。
- 從原始碼版升級時不會自動搬移紀錄。請先備份，再依[玩家手冊](StarDefender/README.md)遷移。

## v1.9.3　繁體中文、分級紀錄、教學和設定

首次啟動預設繁體中文。主選單可點選難度，按 Enter 開始。每張卡片顯示該難度的最高分。舊版紀錄沒有難度標記，會另外顯示為「歷史最佳」，不會覆寫或計入任何一級。

| 操作 | 快捷鍵 |
|---|---|
| 開啟教學，左右鍵翻頁 | H |
| 開啟設定，上下鍵選擇、Enter 切換 | O |
| 切換繁體中文與英文 | L |
| 音效、畫面震動、自動射擊 | M、V、B |
| 返回上一頁 | Esc |
| 暫停後結束當局並回主選單 | P 再按 Q |

可用滑鼠或網頁觸控按鈕操作。暫停時開啟教學或設定不會推進遊戲。教學分為「移動與生存」、「武器與補給」和「波次與首領」。四項設定自動保存在本機，不包含遊戲進度。

桌面版在 data 目錄使用 highscore-easy.json、highscore-normal.json、highscore-hard.json 及 highscore-preferences.json。網頁版使用 localStorage 的 star-defender.best.v2.EASY、NORMAL、HARD 三個後綴及 star-defender.settings.v1。若無法寫入，只保留目前工作階段的變更。

遊戲隨附 [Noto Sans TC](https://github.com/google/fonts/tree/main/ofl/notosanstc) 字型子集，授權見 StarDefender/OFL.txt。新增中文字後，可安裝 fonttools 並在專案根目錄執行 python scripts/subset_font.py "NotoSansTC[wght].ttf"，再重新建置網頁。

## v1.9.2　難度選擇

主選單按 1、2、3 或左右方向鍵切換，再按 Enter 開局。桌面版可用滑鼠點選卡片及開始鍵。網頁版可點選上方難度與 Start。遊戲結束時可重新選擇，遊戲中及暫停時鎖定難度。按 R 沿用當前難度重玩。重新啟動預設 Easy，三種難度共用原有最高分。

| 難度 | 敵機與 Boss 移動 | 同波出怪頻率 | 最短出怪間隔 | 越界傷害 |
|---|---:|---:|---:|---:|
| 1 Easy | 1.00× | 1.00× | 0.42 秒 | 0 HP |
| 2 Normal | 1.15× | 1.20× | 0.35 秒 | 5 HP |
| 3 Hard | 1.30× | 1.40× | 0.30 秒 | 10 HP |

Easy 延續 v1.9.1 的節奏。敵機完全飛出底線才算越界。護盾和受傷後 0.8 秒無敵可阻擋傷害，同一步多架越界只計一次。機身碰撞優先。漏怪不計分也不掉道具。難度不改變玩家速度、敵方子彈速度、波次敵機總數或首領出現波次。

## v1.9.1　降低追擊壓力

敵機完全飛過底線不再扣血，也不會加分、觸發掉落或給予無敵時間。普通波次可以靠閃避通過，首領仍須擊毀。敵機直接撞到玩家扣 20 HP，紅色敵彈命中扣 10 HP。保留 960 × 640 畫面比例與玩家速度。

| 敵機 | 第 1 波可見時間 | 第 14 波可見時間 |
|---|---:|---:|
| 普通型 | 5.42 → 6.87 秒 | 2.68 → 3.78 秒 |
| 快速型 | 3.57 → 5.00 秒 | 1.93 → 3.01 秒 |
| Gunner、Corsair | 尚未登場 | 4.82 → 5.67 秒 |

以每秒 120 步模擬，從敵機首次露出上方資訊列下緣起，計至完全離場。假設途中沒有被擊毀或撞上玩家。

- 普通型與快速型下降速度上限分別調為每秒 156、198 像素。快速型在一般隨機選擇中的機率上限由 65% 降至 45%。
- 同一波內的最短出怪間隔由 0.23 秒延長至 0.42 秒，降低同時追擊的壓力。
- 射擊型敵機移動與開火時鐘同步放慢 15%。首領橫移減速，兩階段射擊間隔改為 1.55 秒與 1.15 秒。

## v1.9　碰撞加速與效能分析

遊戲會按場景規模選擇 Pygame 批量矩形判定或 64 像素空間雜湊網格。安裝選用的 C++17／pybind11 擴充後，大型場景可使用原生後端。未安裝擴充及 GitHub Pages 瀏覽器版仍能正常執行。一般桌面安裝流程不變。

[效能分析、安裝及重現步驟](StarDefender/benchmarks/PERFORMANCE.md) · [量測 CSV](StarDefender/benchmarks/results.csv) · [C++ 核心](StarDefender/native/collision.cpp)

## v1.8　觸控操作、全螢幕與最高分保存

- 網頁版按 Start 開始。左側搖桿支援八方向移動，右側按住 FIRE 連射，Auto 切換自動射擊。Pause 暫停，Resume 繼續，暫停時可按 Retry 重玩。SFX 切換聲音，Shake 切換震動。切換分頁會暫停遊戲。
- 直向長螢幕加大顯示血量、波次與分數。橫向時控制區留在遊戲畫面兩側。鍵盤仍可搭配觸控使用。
- 網頁按 Full 或 F 切換全螢幕，瀏覽器不支援時隱藏 Full。桌面版按 F 切換。網頁需連線下載 Pygbag 執行環境。
- 網頁最高分保存在目前瀏覽器同源的 localStorage，鍵名為 star-defender.best.v1。清除網站資料會清除紀錄。若儲存不可用，會顯示 Session only。桌面版沿用 JSON。存檔範圍限最高分，不含當前關卡、裝備或跨裝置同步。
- 安裝 Chrome 與 Playwright 後，執行 python scripts/check_browser.py 測試 docs 內的建置成品。

## v1.7　新敵機與首領戰

第 2 波起，橘色 Gunner 會朝開火時的玩家位置射擊。第 3 波起，紫色 Corsair 會左右移動，向下發射三路扇形彈。看到炮口亮起時準備移動。紅色敵彈命中機身中央扣 10 HP，護盾可擋彈。敵機碰撞仍使用原本的船體判定。

| 首次登場 | Boss | 攻擊方式 |
|---|---|---|
| 第 5 波 | Iron Guardian | 正面扇形彈幕，從 7 路增加到 11 路 |
| 第 10 波 | Phantom Hunter | 瞄準扇形彈，從 3 路增加到 5 路 |
| 第 15 波 | Void Destroyer | 每輪轉動 11 度的環形彈幕，從 16 發增加到 24 發 |
| 第 20 波 | Stellar Overlord | 旋轉環形彈加上瞄準射擊 |

每 5 波單獨迎戰一艘首領。第 25 波起依序循環，生命值上限為 100。首領半血時進入第二階段，移動加快，射擊間隔從 1.35 秒縮短至 0.92 秒。撞擊無法直接消滅首領。擊破後清除敵彈，約 2 秒後進入下一波。


## v1.6　武器升級與道具

按住空白鍵連續射擊，駕駛飛船接觸道具即可拾取。擊毀第 2 架敵機時首次掉落，之後每擊毀 3 架再掉一件。每組四件的順序隨機，每種各一件。撞毀和漏掉的敵機不計入掉落進度。

| 道具 | 外觀 | 效果 |
|---|---|---|
| TRIPLE | 金色三叉 | 12 秒內每輪同時向左 15°、正前方、右 15° 射擊 |
| LASER | 粉紅光束 | 12 秒內發射貫穿脈衝，每束對同一敵人只造成一次 2 點傷害 |
| SHIELD | 藍色盾牌 | 6 秒內抵擋碰撞及敵人越界造成的傷害 |
| REPAIR | 綠色十字 | 立即回復最多 30 HP。滿血時拾取仍會消耗道具 |

新武器會取代現有武器，重複拾取會刷新時間。護盾可與任一武器並用。暫停會凍結所有倒數，重玩會清除升級與掉落物。按 P 查看道具效果時間。

[武器策略設計](StarDefender/docs/OOP_DESIGN.md)


## v1.5　音效、動畫與命中回饋

- 按 **M** 切換音效，按 **V** 切換畫面震動。設定在同一次遊戲重玩時保留。介面顯示 N/A 代表音訊裝置不可用，遊戲可繼續進行。
- soundfx.py 在第一次開始時合成並快取六種短音效。射擊、裝甲命中、擊毀、受傷、波次開始和遊戲結束各有不同聲音。暫停會停止音效。
- managers.py 用 Impact 傳遞碰撞結果。擊中裝甲時出現藍色火花與短暫亮白，擊毀時出現暖色爆炸、光暈、擴散環和實得分數。撞毀敵機不會顯示加分。
- effects.py 限制同時存在的火花為 320 個、爆炸為 24 組。renderer.py 繪製引擎尾焰、彈道、槍口閃光和波次動畫。受傷時紅框持續 0.24 秒，震動只影響遊戲區，碰撞座標和介面保持固定。
- tests/test_feedback.py 涵蓋音效解碼、無裝置、靜音、特效上限、碰撞、無敵時間、暫停和重玩。音訊測試使用 SDL 虛擬裝置。


## v1.4　固定時間步長與架構重構

遊戲每秒模擬 120 次。以 10 FPS 顯示時，每幀處理 12 次模擬。以 240 FPS 顯示時，平均每兩幀處理一次模擬。若單幀超過 200 毫秒，最多補算 24 次，超出的完整步數會捨棄，避免長時間卡頓後突然快轉。

- 遊戲迴圈在 game.py。frame 處理事件，advance 分配步數，update 每次推進 1/120 秒。暫停、恢復及重玩會清除舊時間。兩次更新之間短按空白鍵會保留一次射擊請求，仍受武器冷卻限制。
- timing.py 的 FixedStep 以整數累加毫秒，保留不足一步的餘數。states.py 統一 P 與 Esc 的暫停切換。
- renderer.py 負責畫面、字型與介面。effects.py 管理星空和粒子。scores.py 管理最高分與每局分數。managers.py 的 EnemyFactory 選擇敵人類型及位置，EnemyManager 控制出現時間與波次。
- scripts/build_web.py 從暫存目錄封裝遊戲根目錄的 Python 模組，排除測試與本機紀錄。將來若新增素材或子套件，須同步更新封裝清單。
- tests/test_timing.py 和 tests/test_frames.py 涵蓋 10、15、30、60、120、144、240 FPS 的模擬、瞬間停頓、切換視窗、重玩、短按射擊與碰撞計分。


## v1.0　桌面射擊遊戲

Python 與 Pygame 實作移動、射擊、敵人波次、碰撞、計分、暫停與重玩。玩家最高分保存在本機。原版有 8 項測試。

## v1.1　修復字母鍵無反應

實測回報 Enter 和空白鍵可用，WASD、R、P 沒反應。新增 controls.py，優先辨識 SDL 實體鍵掃描碼，再以鍵值與字元補足。game.py 改用按下與放開事件追蹤移動和射擊，避免長按重複觸發暫停，失焦時清空按鍵。tests/test_game.py 新增三項測試，涵蓋實體鍵、暫停與重玩、方向鍵與失焦。桌面 README 補充操作與排錯。

## v1.2　讓玩家從網頁開啟遊戲

main.py 以 asyncio 啟動，game.py 每幀交還控制權，瀏覽器才能處理畫面與輸入。managers.py 在瀏覽器只保留當次最高分，重新整理即重設。桌面版仍寫入 JSON。根目錄新增建置依賴、忽略規則、部署說明與 Pages 工作流程。docs 提供入口、圖示、遊戲封裝及停用 Jekyll 的標記。

## v1.3　縮放時維持相同難度

scripts/build_web.py 將畫布置中並維持 3:2。縮放率取視窗寬除以 960 和高除以 640 的較小值。視窗為 1920×1280 時，畫面位移與移動距離都變兩倍，穿越畫面的時間不變。碰撞座標仍為 960×640。game.py 只更新版號。scripts/test_responsive.py 驗證原尺寸、兩倍速度、寬螢幕、直式視窗與 CSS。工作流程加入測試和自適應建置，並更新網頁封裝及說明。

## 整理時另外做的調整

停止追蹤本機最高分與 Python 快取。PR 會執行測試和建置，部署限 main。根目錄 README 依現有專案調整。下表比較原始 ZIP，包含二進位檔。

| 檔案 | v1.0 | v1.1 | v1.2 | v1.3 |
|---|---|---|---|---|
| `.github/workflows/pages.yml` | — | — | 新增 | 修改 |
| `.gitignore` | — | — | 新增 | 相同 |
| `README.md` | — | — | 新增 | 修改 |
| `StarDefender/.gitignore` | 新增 | 相同 | 相同 | 相同 |
| `StarDefender/README.md` | 新增 | 修改 | 相同 | 相同 |
| `StarDefender/bullet.py` | 新增 | 相同 | 相同 | 相同 |
| `StarDefender/controls.py` | — | 新增 | 相同 | 相同 |
| `StarDefender/docs/OOP_DESIGN.md` | 新增 | 相同 | 相同 | 相同 |
| `StarDefender/docs/gameplay.png` | 新增 | 相同 | 相同 | 相同 |
| `StarDefender/docs/menu.png` | 新增 | 相同 | 相同 | 相同 |
| `StarDefender/entities.py` | 新增 | 相同 | 相同 | 相同 |
| `StarDefender/game.py` | 新增 | 修改 | 修改 | 修改 |
| `StarDefender/main.py` | 新增 | 相同 | 修改 | 相同 |
| `StarDefender/managers.py` | 新增 | 相同 | 修改 | 相同 |
| `StarDefender/requirements.txt` | 新增 | 相同 | 相同 | 相同 |
| `StarDefender/settings.py` | 新增 | 相同 | 相同 | 相同 |
| `StarDefender/start_windows.bat` | 新增 | 相同 | 相同 | 相同 |
| `StarDefender/tests/test_game.py` | 新增 | 修改 | 相同 | 相同 |
| `docs/.nojekyll` | — | — | 新增 | 相同 |
| `docs/favicon.png` | — | — | 新增 | 相同 |
| `docs/index.html` | — | — | 新增 | 修改 |
| `docs/stardefender.apk` | — | — | 新增 | 修改 |
| `docs/stardefender.tar.gz` | — | — | — | 新增 |
| `requirements-web.txt` | — | — | 新增 | 相同 |
| `scripts/build_web.py` | — | — | — | 新增 |
| `scripts/test_responsive.py` | — | — | — | 新增 |
