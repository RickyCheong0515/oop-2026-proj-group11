# Star Defender 星際守衛

AOOP 單人期末專題：使用 Python 3 + Pygame 製作的 2D 太空射擊生存遊戲。
遊戲畫面由 Pygame 繪圖函式直接繪製，不需要下載外部美術素材。
專題的必要功能全部由 Python 實作；pybind11 不在本版本範圍內。

![遊戲主畫面](docs/menu.png)
![遊戲畫面示意](docs/gameplay.png)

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

## 1. 執行方法

建議使用 Python 3.11 或 3.12（本專案以 Python 3.12、Pygame 2.6.1 測試）。

1. 將 ZIP 解壓縮到資料夾。
2. Windows 可直接雙擊 `start_windows.bat`（需已安裝 Python 及首次安裝套件時可連線）。
3. 或開啟 PowerShell／終端機，切換到包含 `main.py` 的 StarDefender 資料夾：

```bash
python -m pip install -r requirements.txt
python main.py
```

Windows 若找不到 `python`，可以改用 `py -m pip install -r requirements.txt` 和 `py main.py`。
macOS/Linux 若命令為 `python3`，請相應改用 `python3`。
若使用 VS Code，可直接開啟 StarDefender 資料夾，選擇已安裝 Pygame 的 Python interpreter，再執行 main.py。

## 2. 操作方式與遊戲規則

| 操作 | 按鍵 |
|---|---|
| 開始／死亡後重玩 | Enter |
| 移動 | WASD 或方向鍵 |
| 射擊 | 按住 Space |
| 暫停／繼續 | P 或 Esc |
| 遊戲中、暫停或結束時重新開始 | R |
| 結束畫面返回主選單 | Esc |
| 主選單離開 | Esc 或關閉視窗 |

- 初始生命值 100；玩家撞到敵人會扣 20 點生命，敵彈命中扣 10 點，敵機越界依 Easy / Normal / Hard 扣 0 / 5 / 10 HP。
- 受到傷害後有 0.8 秒無敵時間，避免在單一畫面連續扣血。
- 普通敵人需要兩次命中，擊破得 100 分；快速敵人需要一次命中，擊破得 150 分。
- 敵人由不同類別產生，具備不同速度和飛行路徑。
- 清除一波全部敵人（包含離開畫面者）後，兩秒後進入下一波，敵人數量和速度逐漸增加。
- 生命值歸零時顯示遊戲結束畫面。最高分在結束、重新開始或離開遊戲時保存。
- 本遊戲沒有固定通關關數，目標是挑戰最高分及存活波數。

### v1.1 鍵盤相容修正

改用 KEYDOWN/KEYUP 記錄按鍵，優先使用 SDL 實體 scancode，並關閉文字輸入模式；R 可在遊戲中立即重新開始。切換視窗時會自動暫停及清除按鍵狀態。若系統輸入法仍攔截鍵盤事件，請切換至英文輸入模式，點擊遊戲視窗後再操作。

## 3. 檔案分工

| 檔案 | 職責 |
|---|---|
| main.py | 程式入口 |
| settings.py | 全域尺寸、幀率、色彩設定 |
| controls.py | Keyboard；實體按鍵辨識、按下／放開狀態、輸入法相容處理 |
| game.py | Game、State；主迴圈、事件處理、畫面、狀態切換 |
| entities.py | Entity、Player、Enemy、BasicEnemy、FastEnemy |
| bullet.py | Bullet；子彈移動、超出畫面時消除 |
| managers.py | EnemyManager、CollisionManager、ScoreManager |
| requirements.txt | 依賴套件版本 |
| start_windows.bat | Windows 快速啟動 |
| tests/test_game.py | 十一項自動化測試 |
| docs/OOP_DESIGN.md | 類別關係與報告講解重點 |
| docs/menu.png、gameplay.png | 實際程式渲染的畫面示意 |
| data/highscore.json | 自動產生的本機最高分檔案，不需手動建立 |

建議閱讀順序：main.py → game.py → entities.py → bullet.py → managers.py。

## 4. 測試

在專題資料夾執行：

```bash
python -m unittest discover -s tests -v
```

測試包含玩家生命與無敵時間、射擊冷卻、敵人行為、波次切換、碰撞及計分、最高分存取、暫停／結束／重玩與畫面渲染、超出畫面物件清理。
測試會使用 SDL dummy driver，不需開啟遊戲視窗，也不會覆寫真實最高分。

## 5. 進階擴充

可以新增第三種 Enemy 子類別、道具、音效等。如果未來要使用 pybind11，可將大量物件的碰撞數學放在 C++ 函式並透過 Python 呼叫，但目前遊戲不需要 C++ 編譯環境。若要比較效能，應先量測純 Python 的執行時間。
