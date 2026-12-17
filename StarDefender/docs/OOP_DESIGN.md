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
