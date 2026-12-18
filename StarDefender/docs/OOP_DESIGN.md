# 從一次射擊看 Star Defender 的架構

[完整類別圖](UML.md) · [建置與驗收](BUILD.md) · [碰撞實測](../benchmarks/PERFORMANCE.md)

## 一幀如何執行

```mermaid
sequenceDiagram
    participant G as Game
    participant T as FixedStep
    participant P as Player
    participant W as Weapon
    participant C as CollisionManager
    participant S as ScoreManager
    G->>T: consume(elapsed_ms)
    T-->>G: 0 至 24 個步驟
    loop 每步 1/120 秒
        G->>P: update(dt, keys)
        opt 觸發射擊且冷卻結束
            G->>P: shoot()
            P->>W: fire(origin)
            W-->>P: 彈體序列
            P-->>G: 加入 bullets
        end
        G->>C: resolve(player, bullets, enemies, score)
        opt 敵機被擊毀
            C->>S: add(points)
        end
        C-->>G: Impact 事件
    end
    G->>G: draw()
```

[Game.frame](../game.py) 合併鍵盤與 WebInput。按鍵有持續狀態與單次事件，短按射擊會保留到更新步驟。切換回合時清除殘留輸入和累積時間。暫停開啟教學或設定後，Esc 會回到暫停。渲染器依 State 選擇面板。桌面目標為 60 FPS，網頁由 asyncio 逐幀讓出控制權。

[FixedStep](../timing.py) 將毫秒乘 120，累計滿 1000 執行一步，保留餘數。16 ms 和 17 ms 依序產生 1 步和 2 步，餘 960 單位。單幀超過 24 步的整步時間會捨棄，代價是長時間卡頓時遊戲時間落後牆鐘。

## 改動應放在哪裡

| 需求 | 負責類別 | 必須維持的行為 |
|---|---|---|
| 新槍種 | [Weapon](../weapons.py) 的子類別 | fire 回傳彈體 tuple，Player 管理冷卻和裝備期限。另補 Pickup、圖示、翻譯和字型 |
| 新敵機 | [Enemy](../entities.py) 與 [EnemyFactory](../managers.py) | 實作 update，使用 attack 發射敵彈。生成條件由工廠決定 |
| 新首領 | [Flagship](../fleet.py) 與 BOSSES | 每五波依序輪替，半血切換 phase，Barrage 上限 160 |
| 新命中特效 | [Effects](../effects.py) 與 SoundBank | 消費 Impact，粒子佇列最多 320，不在繪圖時重複計分 |
| 新設定 | [Preferences](../preferences.py) | 僅讀取支援的布林值，無效內容回退預設，寫入失敗仍能遊玩 |

## 碰撞順序為何重要

[collision.py](../collision.py) 將玩家彈體和敵機做軸對齊矩形判定。任一側少於三個物件時使用 Pygame 批量掃描。其餘情況先檢查是否有原生模組且配對數達 10,000，再檢查是否達 62,500 以使用 Python 網格。其餘沿用批量掃描。

格寬為 64 像素，右邊與底邊採半開區間。跨格物件會重複出現，候選索引必須去重並依原群組順序排列。每次套用傷害前再次排除已死亡的目標，避免同幀重複給分。[Bullet.accept](../bullet.py) 決定命中哪些目標，C++ 只回傳重疊索引。敵彈則由 Barrage.strike 判定玩家核心。

v1.9 的 500 × 500 測試中，單次 resolve 中位數由 5.4051 ms 降到 2.6880 ms。2,500 × 2,500 時自動模式仍需 15.6676 ms，超過 120 Hz 每步約 8.33 ms 的預算。這些數字只描述碰撞，無法推算整體 FPS。
