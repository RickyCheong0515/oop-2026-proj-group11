# OOP 設計與展示說明

## 類別圖

```mermaid
classDiagram
    class Entity {
        <<abstract>>
        +position
        +rect
        -_hp
        +hp
        +update(dt)
        +draw(screen)
        +take_damage(amount)
    }
    class Player {
        +speed
        +cooldown
        +invulnerable
        +update(dt, keys)
        +shoot()
    }
    class Enemy {
        <<abstract>>
        +speed
        +points
        +move(dx, dy)
    }
    class BasicEnemy {
        +update(dt)
    }
    class FastEnemy {
        +update(dt)
    }
    class Bullet {
        +damage
        +update(dt)
    }
    class Game {
        +state
        +start()
        +handle_event(event)
        +update(dt)
        +draw()
        +run()
    }
    class EnemyManager {
        +enemies
        +wave
        +update(dt)
    }
    class CollisionManager {
        +resolve(player, bullets, enemies, score)
    }
    class ScoreManager {
        +score
        +highscore
        +load()
        +add(points)
        +save()
    }
    Entity <|-- Player
    Entity <|-- Enemy
    Enemy <|-- BasicEnemy
    Enemy <|-- FastEnemy
    Game *-- Player
    Game *-- EnemyManager
    Game *-- CollisionManager
    Game *-- ScoreManager
    Game o-- Bullet
    EnemyManager o-- Enemy
    Player ..> Bullet : creates
    CollisionManager ..> Entity
```

Entity 和 Bullet 均繼承 pygame.sprite.Sprite。Entity 額外繼承 ABC，並將 update() 設計為抽象方法。

## 物件導向四大概念

- **封裝（Encapsulation）**：Entity 的生命值使用 `_hp` 表示內部屬性，並透過唯讀 property `hp` 查詢。扣血時呼叫 `take_damage()`，集中處理負值與無敵時間。Python 的單底線是慣例，並不是強制的私有存取權限。
- **繼承（Inheritance）**：Player、Enemy 共同繼承抽象 Entity，重用位置、矩形碰撞範圍、生命值和 draw() 等程式碼；兩種敵人再繼承 Enemy。
- **多型（Polymorphism）**：BasicEnemy.update() 負責直線移動，FastEnemy.update() 負責左右擺動。EnemyManager 呼叫 Sprite Group 的 update(dt)，即可自動執行各敵人物件自己的 update()。新增敵人種類不用改寫碰撞管理流程。
- **抽象（Abstraction）**：Entity 使用 ABC 與 abstractmethod 規範 update()。各類別自行實作行為，主迴圈只需呼叫一致的介面。

## 主迴圈

1. 讀取 Pygame 事件（例如按鍵）。
2. 依照目前 State 決定是否更新遊戲。
3. 更新玩家、子彈、敵人與波次。
4. CollisionManager 處理命中、扣血、消除敵人與計分。
5. 更新特效與畫面；生命值歸零時切換至 GAME_OVER。

dt 是每幀所花的秒數。移動位移 = 速度 × dt，避免直接以幀數作為移動距離。
Pygame Rect 負責矩形碰撞判斷，Vector2 保存浮點座標。

## 建議 Demo 順序

1. 展示開始畫面及操作方式。
2. 開始遊戲，展示兩種敵人不同移動行為。
3. 展示射擊、碰撞、扣血、分數與波次。
4. 按 P 暫停並繼續。
5. 遊戲結束後重玩、退出再開確認最高分。
6. 打開 entities.py 和 managers.py，講解繼承、多型、封裝，以及主迴圈如何使用物件。
7. 執行測試指令，展示自動測試結果。

本版不使用 pybind11，所有機制皆以 Python 實作。若把它當成日後擴充方向，應清楚區分已實作與未實作功能。

## v1.6　武器策略模式（Strategy Pattern）

Player 持有一個 Weapon 物件。按下射擊鍵後，Player.shoot 檢查冷卻時間並呼叫 weapon.fire(origin)，Game 將傳回的所有彈體加入同一個群組。拾取道具時，Player.equip 更換策略，飛船本身和場上的子彈都會保留。

~~~mermaid
classDiagram
    Player o-- Weapon
    Weapon <|-- Standard
    Weapon <|-- TripleShot
    Weapon <|-- Laser
    Standard ..> Bullet
    TripleShot ..> Bullet
    Laser ..> LaserPulse
    Bullet <|-- LaserPulse
    Pickup ..> Player
    class Weapon {
        <<abstract>>
        +name
        +cooldown
        +cue
        +fire(origin)
    }
~~~

- Standard 每輪發射一顆，冷卻 0.17 秒。TripleShot 每輪三顆，冷卻 0.22 秒。Laser 每輪一束，冷卻 0.32 秒。冷卻由玩家統一管理，切換武器無法跳過剩餘冷卻。
- Bullet.targets 命中一個目標便移除彈體。LaserPulse.targets 保存已命中的目標，防止 120 Hz 更新期間重複扣血。CollisionManager 負責套用傷害與計分。
- Drops 只消費 kill 事件。掉落順序與敵機生成使用不同的亂數產生器。護盾和回血直接修改防禦狀態，與武器策略互相獨立。
- 新增武器時實作 Weapon.fire，設定名稱、冷卻和音效，再加入拾取規則與圖示。可用 tests/test_upgrades.py 驗證替換、碰撞與狀態重設。

## v1.7　敵機多型與彈幕生命週期

EnemyManager 依波次及生成序號呼叫 EnemyFactory.create。每輪固定更新先移動既有敵彈與敵機，再透過 Enemy.attack 發動攻擊。BasicEnemy 與 FastEnemy 保留空實作。Gunner 和 Flagship 負責各自的發射時機，子類別透過 pattern 回傳不同的速度向量，無須修改 Game 的射擊流程。

~~~mermaid
classDiagram
    Enemy <|-- Gunner
    Gunner <|-- Corsair
    Enemy <|-- Flagship
    Flagship <|-- PhantomHunter
    Flagship <|-- VoidDestroyer
    Flagship <|-- StellarOverlord
    EnemyManager *-- Barrage
    Barrage *-- Orb
    EnemyManager --> EnemyFactory
~~~

barrage.py 將瞄準、扇形與環形彈道計算分開。Barrage 最多保留 160 發敵彈，移出遊戲區即回收。玩家子彈和敵彈分組處理。Game 優先結算擊毀，清場時移除所有敵彈，否則由 Barrage.strike 呼叫 Player.take_damage 沿用護盾與受傷後的無敵時間。重玩會建立全新的 EnemyManager。

測試位於 tests/test_barrage.py，涵蓋速度與對稱性、同時命中、首領循環、階段切換、碰撞、雷射計分、暫停和重玩。
