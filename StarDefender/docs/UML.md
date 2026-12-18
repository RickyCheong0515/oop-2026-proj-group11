# Star Defender 類別圖

涵蓋 39 個遊戲類別。第一張圖列出繼承與主要物件關係，分圖列出欄位和方法。外部基底只標名稱。空心三角指向父類別，實心菱形表示組合，空心菱形表示聚合，虛線代表使用。

由 scripts/generate_uml.py 讀取 Python 原始碼。物件關係人工維護，分圖只保留圖內連線。

## 全域關係

```mermaid
classDiagram
direction LR
Game *-- Keyboard
Game *-- "0..1" WebInput
Game *-- FixedStep
Game *-- Renderer
Game --> State
Game --> Difficulty
Game *-- Player
Game *-- "0..*" Bullet
Game *-- EnemyManager
Game *-- CollisionManager
Game *-- Drops
Game *-- Records
Game *-- Preferences
Game *-- SoundBank
Game *-- Effects
Game --> ScoreManager : active
Effects *-- "0..320" Spark
Effects ..> Impact
Player o-- Weapon
Standard ..> Bullet
TripleShot ..> Bullet
Laser ..> LaserPulse
EnemyManager *-- EnemyFactory
EnemyManager *-- "0..*" Enemy
EnemyManager *-- Barrage
EnemyManager --> Difficulty
EnemyFactory ..> Enemy : creates
Enemy ..> Barrage
Barrage *-- "0..160" Orb
Barrage ..> Player
CollisionManager ..> Impact : emits
CollisionManager --> Difficulty
CollisionManager ..> Bullet
CollisionManager ..> Enemy
CollisionManager ..> ScoreManager
Drops ..> Impact
Drops *-- "0..*" Pickup
Pickup ..> Player
Pickup ..> TripleShot
Pickup ..> Laser
Records *-- "3" ScoreManager
Records ..> Difficulty
ScoreManager --> "0..1" BrowserScores
Sprite <|-- Orb
Group <|-- Barrage
Sprite <|-- Bullet
Bullet <|-- LaserPulse
Enum <|-- Difficulty
Sprite <|-- Entity
ABC <|-- Entity
Entity <|-- Player
Entity <|-- Enemy
ABC <|-- Enemy
Enemy <|-- BasicEnemy
Enemy <|-- FastEnemy
Enemy <|-- Gunner
Gunner <|-- Corsair
Enemy <|-- Flagship
Flagship <|-- PhantomHunter
Flagship <|-- VoidDestroyer
Flagship <|-- StellarOverlord
NamedTuple <|-- Impact
Sprite <|-- Pickup
Enum <|-- State
ABC <|-- Weapon
Weapon <|-- Standard
Weapon <|-- TripleShot
Weapon <|-- Laser
```

## 主迴圈與輸入

[game.py](../game.py)、[controls.py](../controls.py)、[webinput.py](../webinput.py)、[timing.py](../timing.py)、[states.py](../states.py)、[difficulty.py](../difficulty.py)、[renderer.py](../renderer.py)

```mermaid
classDiagram
class Difficulty {
    +EASY
    +HARD
    +NORMAL
    +escape_damage
    +spawn_rate
    +speed
    +__init__(speed, spawn_rate, escape_damage)
    +interval(wave)
}
class FixedStep {
    +DT
    +HZ
    +MAX_STEPS
    +remainder
    +__init__()
    +reset()
    +consume(elapsed_ms)
}
class Game {
    +audio
    +auto
    +bullets
    +clock
    +collisions
    +difficulty
    +drops
    +effects
    +enemy_manager
    +fullscreen
    +keyboard
    +notice
    +notice_time
    +option
    +page
    +pending_fire
    +player
    +prefs
    +previous
    +records
    +renderer
    +running
    +score
    +screen
    +shake
    +state
    +stepper
    +touch
    +web
    +zh
    +__init__(score_path)
    +start()
    +toggle_display()
    +handle_event(event)
    +action(key)
    +update(dt, keys)
    +draw()
    +advance(elapsed_ms)
    +frame(elapsed_ms, events)
    +run()
}
class Keyboard {
    +SCANCODES
    +VALID
    +code
    +held
    +key
    +name
    +pointer
    +__init__()
    +__getitem__(key)
    +clear()
    +normalize(event)
    +handle(event)
}
class Renderer {
    +font_path
    +fonts
    +glow
    +screen
    +tc
    +zh
    +__init__(screen)
    +text(text, size, pos, color, center)
    +background(game)
    +hud(game)
    +difficulty_cards(game)
    +overlay(title, subtitle, hint, extra)
    +boss_hud(boss)
    +damage_feedback(game)
    +draw(game)
}
class State {
    +GAME_OVER
    +HELP
    +MENU
    +PAUSED
    +PLAYING
    +SETTINGS
    +toggle_pause()
}
class WebInput {
    +directions
    +held
    +last_stats
    +window
    +__init__(window)
    +stats(hp, wave, score)
    +poll(state, difficulty, flags)
}
Game *-- Keyboard
Game *-- "0..1" WebInput
Game *-- FixedStep
Game *-- Renderer
Game --> State
Game --> Difficulty
```

## 玩家與武器

[entities.py](../entities.py)、[weapons.py](../weapons.py)、[bullet.py](../bullet.py)

```mermaid
classDiagram
class BasicEnemy {
    +age
    +flash
    +__init__(position, wave)
    +update(dt, args)
}
class Bullet {
    +damage
    +direction
    +image
    +position
    +rect
    +speed
    +trail_length
    +__init__(position, angle)
    +targets(enemies)
    +accept(overlaps)
    +update(dt)
}
class Enemy {
    <<abstract>>
    +age
    +flash
    +highlight
    +motion_rate
    +persistent
    +points
    +position
    +speed
    +__init__(position, size, hp, speed, points)
    +take_damage(amount)
    +attack(field, target)
    +move(dx, dy)
    +draw(screen)
}
class Entity {
    <<abstract>>
    -_hp
    +image
    +max_hp
    +position
    +rect
    +__init__(position, size, hp)
    +hp()
    +alive_health()
    +take_damage(amount)
    +sync_rect()
    +draw(screen)
    +update(dt, args)
}
class FastEnemy {
    +age
    +flash
    +__init__(position, wave)
    +update(dt, args)
}
class Laser {
    +cooldown
    +cue
    +name
    +fire(origin)
}
class LaserPulse {
    +damage
    +image
    +rect
    +speed
    +struck
    +trail_length
    +__init__(position)
    +targets(enemies)
    +accept(overlaps)
}
class Player {
    -_hp
    +cooldown
    +invulnerable
    +position
    +shield
    +speed
    +weapon
    +weapon_time
    +__init__()
    +update(dt, keys)
    +protect()
    +repair()
    +take_damage(amount)
    +equip(weapon)
    +shoot()
    +draw(screen)
}
class Standard {
    +cooldown
    +name
    +fire(origin)
}
class TripleShot {
    +cooldown
    +name
    +fire(origin)
}
class Weapon {
    <<abstract>>
    +cooldown
    +cue
    +name
    +fire(origin)
}
Player o-- Weapon
Standard ..> Bullet
TripleShot ..> Bullet
Laser ..> LaserPulse
Bullet <|-- LaserPulse
Entity <|-- Player
Entity <|-- Enemy
Enemy <|-- BasicEnemy
Enemy <|-- FastEnemy
Weapon <|-- Standard
Weapon <|-- TripleShot
Weapon <|-- Laser
```

## 敵人與彈幕

[entities.py](../entities.py)、[fleet.py](../fleet.py)、[barrage.py](../barrage.py)

```mermaid
classDiagram
class Barrage {
    +LIMIT
    +emit(origin, velocities)
    +strike(player)
}
class BasicEnemy {
    +age
    +flash
    +__init__(position, wave)
    +update(dt, args)
}
class Corsair {
    +accent
    +interval
    +points
    +__init__(position, wave)
    +update(dt)
    +pattern(target)
}
class Enemy {
    <<abstract>>
    +age
    +flash
    +highlight
    +motion_rate
    +persistent
    +points
    +position
    +speed
    +__init__(position, size, hp, speed, points)
    +take_damage(amount)
    +attack(field, target)
    +move(dx, dy)
    +draw(screen)
}
class Entity {
    <<abstract>>
    -_hp
    +image
    +max_hp
    +position
    +rect
    +__init__(position, size, hp)
    +hp()
    +alive_health()
    +take_damage(amount)
    +sync_rect()
    +draw(screen)
    +update(dt, args)
}
class FastEnemy {
    +age
    +flash
    +__init__(position, wave)
    +update(dt, args)
}
class Flagship {
    +accent
    +age
    +cruise
    +flash
    +flight
    +name
    +persistent
    +reload
    +volley
    +__init__(wave)
    +paint()
    +phase()
    +update(dt)
    +pattern(target)
    +attack(field, target)
    +draw(screen)
}
class Gunner {
    +accent
    +age
    +flash
    +interval
    +reload
    +volley
    +__init__(position, wave)
    +update(dt)
    +pattern(target)
    +attack(field, target)
    +draw(screen)
}
class Orb {
    +image
    +pos
    +rect
    +velocity
    +__init__(origin, velocity)
    +update(dt)
}
class PhantomHunter {
    +accent
    +name
    +paint()
    +pattern(target)
}
class Player {
    -_hp
    +cooldown
    +invulnerable
    +position
    +shield
    +speed
    +weapon
    +weapon_time
    +__init__()
    +update(dt, keys)
    +protect()
    +repair()
    +take_damage(amount)
    +equip(weapon)
    +shoot()
    +draw(screen)
}
class StellarOverlord {
    +accent
    +name
    +paint()
    +pattern(target)
}
class VoidDestroyer {
    +accent
    +name
    +paint()
    +pattern(target)
}
Enemy ..> Barrage
Barrage *-- "0..160" Orb
Barrage ..> Player
Entity <|-- Player
Entity <|-- Enemy
Enemy <|-- BasicEnemy
Enemy <|-- FastEnemy
Enemy <|-- Gunner
Gunner <|-- Corsair
Enemy <|-- Flagship
Flagship <|-- PhantomHunter
Flagship <|-- VoidDestroyer
Flagship <|-- StellarOverlord
```

## 波次、碰撞與道具

[managers.py](../managers.py)、[pickups.py](../pickups.py)

```mermaid
classDiagram
class CollisionManager {
    +difficulty
    +mode
    +__init__(mode, difficulty)
    +resolve(player, bullets, enemies, score)
}
class Drops {
    +bag
    +items
    +rng
    +until_drop
    +__init__(rng)
    +spawn(hits)
    +collect(player, dt)
}
class EnemyFactory {
    +rng
    +__init__(rng)
    +create(wave, index)
}
class EnemyManager {
    +difficulty
    +enemies
    +factory
    +field
    +intermission
    +remaining
    +spawn_timer
    +spawned
    +wave
    +__init__(rng, difficulty)
    +boss()
    +update(dt, target)
}
class Impact {
    +kind
    +points
    +position
}
class Pickup {
    +image
    +kind
    +rect
    +y
    +__init__(kind, position)
    +update(dt)
    +apply(player)
}
EnemyManager *-- EnemyFactory
CollisionManager ..> Impact : emits
Drops ..> Impact
Drops *-- "0..*" Pickup
```

## 回饋與存檔

[effects.py](../effects.py)、[soundfx.py](../soundfx.py)、[scores.py](../scores.py)、[preferences.py](../preferences.py)

```mermaid
classDiagram
class BrowserScores {
    +scope
    +window
    +__init__(window, level)
    +read()
    +write(score)
}
class Effects {
    +age
    +bursts
    +damage
    +muzzle
    +particles
    +rng
    +stars
    +__init__()
    +scroll(dt)
    +reset()
    +update(hits, dt)
}
class Preferences {
    +defaults
    +failed
    +path
    +values
    +window
    +__init__(score_path, window)
    +save()
}
class Records {
    +legacy
    +levels
    +path
    +__init__(path, window)
}
class ScoreManager {
    +browser
    +highscore
    +path
    +save_error
    +score
    +web
    +__init__(path, browser)
    +load()
    +reset_round()
    +add(points)
    +save()
}
class SoundBank {
    +muted
    +sounds
    +window
    +__init__()
    +load()
    +play(name)
    +stop()
}
class Spark {
    +color
    +duration
    +life
    +pos
    +velocity
}
Effects *-- "0..320" Spark
Records *-- "3" ScoreManager
ScoreManager --> "0..1" BrowserScores
```
