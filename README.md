# Star Defender | Python + Pygame + GitHub Pages

AOOP 單人期末專題。此版本可用一般 Python 在電腦執行，也可用 Pygbag 產生網頁版本。
原有 OOP 遊戲架構保留，主迴圈改用 asyncio 以支援瀏覽器。

## 本機執行（一般桌面版）

```powershell
cd StarDefender
python -m pip install -r requirements.txt
python main.py
```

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

主選單按 1、2、3 或左右方向鍵切換，再按 Enter 開局。桌面版可用滑鼠點選卡片及開始鍵。網頁版可點選上方難度與 Start。遊戲結束時可重新選擇，遊戲中及暫停時鎖定難度。按 R 沿用當前難度重玩。重新啟動預設 Easy，各難度獨立計分。

| 難度 | 敵機與 Boss 移動 | 同波出怪頻率 | 最短出怪間隔 | 越界傷害 |
|---|---:|---:|---:|---:|
| 1 Easy | 1.00× | 1.00× | 0.42 秒 | 0 HP |
| 2 Normal | 1.15× | 1.20× | 0.35 秒 | 5 HP |
| 3 Hard | 1.30× | 1.40× | 0.30 秒 | 10 HP |

Easy 延續 v1.9.1 的節奏。敵機完全飛出底線才算越界。護盾和受傷後 0.8 秒無敵可阻擋傷害，同一步多架越界只計一次。機身碰撞優先。漏怪不計分也不掉道具。難度不改變玩家速度、敵方子彈速度、波次敵機總數或首領出現波次。

## v1.9.1　降低追擊壓力

Easy 難度下，敵機完全飛過底線不再扣血，也不會加分、觸發掉落或給予無敵時間。普通波次可以靠閃避通過，首領仍須擊毀。敵機直接撞到玩家扣 20 HP，紅色敵彈命中扣 10 HP。保留 960 × 640 畫面比例與玩家速度。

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
- 網頁最高分保存在目前瀏覽器同源的 localStorage，鍵名為 star-defender.best.v2.<difficulty>。清除網站資料會清除紀錄。若儲存不可用，會顯示 Session only。桌面版沿用 JSON。存檔範圍限最高分，不含當前關卡、裝備或跨裝置同步。
- 安裝 Chrome 與 Playwright 後，執行 python scripts/check_browser.py 測試 docs 內的建置成品。

## v1.7　新敵機與首領戰

第 2 波起，橘色 Gunner 會朝開火時的玩家位置射擊。第 3 波起，紫色 Corsair 會左右移動，向下發射三路扇形彈。看到炮口亮起時準備移動。紅色敵彈命中機身中央扣 10 HP，護盾可擋彈。敵機碰撞仍使用原本的船體判定。

| 首次登場 | Boss | 攻擊方式 |
|---|---|---|
| 第 5 波 | Iron Guardian | 正面扇形彈幕，從 7 路增加到 11 路 |
| 第 10 波 | Phantom Hunter | 瞄準扇形彈，從 3 路增加到 5 路 |
| 第 15 波 | Void Destroyer | 每輪轉動 11 度的環形彈幕，從 16 發增加到 24 發 |
| 第 20 波 | Stellar Overlord | 旋轉環形彈加上瞄準射擊 |

每 5 波單獨迎戰一艘首領。第 25 波起依序循環，生命值上限為 100。首領半血時進入第二階段，移動加快，射擊間隔從 1.55 秒縮短至 1.15 秒。撞擊無法直接消滅首領。擊破後清除敵彈，約 2 秒後進入下一波。


## v1.6　武器升級與道具

按住空白鍵連續射擊，駕駛飛船接觸道具即可拾取。擊毀第 2 架敵機時首次掉落，之後每擊毀 3 架再掉一件。每組四件的順序隨機，每種各一件。撞毀和漏掉的敵機不計入掉落進度。

| 道具 | 外觀 | 效果 |
|---|---|---|
| TRIPLE | 金色三叉 | 12 秒內每輪同時向左 15°、正前方、右 15° 射擊 |
| LASER | 粉紅光束 | 12 秒內發射貫穿脈衝，每束對同一敵人只造成一次 2 點傷害 |
| SHIELD | 藍色盾牌 | 6 秒內抵擋碰撞及敵彈命中造成的傷害 |
| REPAIR | 綠色十字 | 立即回復最多 30 HP。滿血時拾取仍會消耗道具 |

新武器會取代現有武器，重複拾取會刷新時間。護盾可與任一武器並用。暫停會凍結所有倒數，重玩會清除升級與掉落物。按 P 查看道具效果時間。

[武器策略設計](StarDefender/docs/OOP_DESIGN.md)


## v1.5

[Combat effects and audio](CHANGELOG.md) | M: sound on/off | V: screen shake on/off

## v1.4

[120 Hz simulation, architecture and stability tests](CHANGELOG.md)

## v1.3 自適應網頁顯示

- 遊戲內部維持 960×640（3:2）的邏輯座標與碰撞判定。
- Canvas 依瀏覽器可用長寬等比例縮放、置中，不拉伸圖像、不裁切。
- 顯示比例 s = min(視窗寬度 / 960, 視窗高度 / 640)。
- 顯示速度 = 原始邏輯速度 × s，例如 s=2 時，玩家 330 邏輯像素/秒會顯示為 660 CSS 像素/秒；移動相同畫面比例的時間不變。
- 使用 CSS 自動響應視窗大小、全螢幕與旋轉，不重新啟動遊戲。長寬比不同時保留背景留白，保持原有難度。
- 桌面版與原本的遊戲規則不變。

## 測試與網頁建置

在專案根目錄執行下列命令。網頁執行時需要連線至 Pygbag CDN。

```powershell
python -m pip install -r StarDefender/requirements.txt -r requirements-web.txt
Push-Location StarDefender
python -m unittest discover -s tests
Pop-Location
python -m unittest discover -s scripts
python scripts/build_web.py
python -m http.server 8000 --directory StarDefender/build/web
```

開啟 http://localhost:8000/ 。按 Enter 開始、WASD 或方向鍵移動、空白鍵射擊、P 或 Esc 暫停、R 重玩。

在 Settings → Pages 選擇 GitHub Actions 可從 main 自動部署。若改用分支部署，請從乾淨的工作副本執行 `python scripts/build_web.py --publish-docs` 並提交 docs，避免封裝本機分數。

[逐檔版本紀錄](CHANGELOG.md) · [遊戲說明](StarDefender/README.md) · [物件導向設計](StarDefender/docs/OOP_DESIGN.md)
