import math
from pathlib import Path
import panels
import pygame as pg
from states import State
from difficulty import Difficulty
from pickups import COLORS
from settings import WIDTH, HEIGHT, PLAY_TOP, BG, CYAN, WHITE, MUTED, RED, ORANGE


LEVEL_COLORS = {Difficulty.EASY: (103, 238, 179), Difficulty.NORMAL: CYAN, Difficulty.HARD: ORANGE}


def level_rect(index):
    return pg.Rect(149 + index*225, 201, 212, 143)


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.tc = {}
        self.font_path = str(Path(__file__).with_name("ui.ttf"))
        self.glow = pg.Surface((96, 96), pg.SRCALPHA)
        for radius in range(48, 0, -1):
            intensity = (1 - radius / 48) ** 2
            pg.draw.circle(self.glow, (255, 123, 37, round(240 * intensity)), (48, 48), radius)
        self.fonts = {size: pg.font.Font(None, size) for size in (22, 24, 28, 34, 44, 72)}

    def text(self, text, size, pos, color=WHITE, center=False):
        if self.zh:
            text = panels.NAMES.get(text, text)
        if not text:
            return
        font = self.fonts[size]
        if not text.isascii():
            if size not in self.tc:
                self.tc[size] = pg.font.Font(self.font_path, round(size * .77))
            font = self.tc[size]
        img = font.render(text, True, color)
        self.screen.blit(img, img.get_rect(center=pos) if center else pos)

    def background(self, game):
        self.screen.fill(BG)
        for star in game.effects.stars:
            x, y, speed = star
            tone = int(65 + speed)
            pg.draw.circle(self.screen, (tone // 2, tone * 3 // 4, tone), (int(x), int(y)), 1 if speed < 85 else 2)
        for x in range(0, WIDTH, 80):
            pg.draw.line(self.screen, (12, 23, 42), (x, PLAY_TOP), (x, HEIGHT))
        for y in range(PLAY_TOP, HEIGHT, 80):
            pg.draw.line(self.screen, (12, 23, 42), (0, y), (WIDTH, y))

    def hud(self, game):
        audio = "OFF" if game.audio.muted else ("ON" if game.audio.sounds else "N/A")
        pg.draw.rect(self.screen, (12, 24, 44), (0, 0, WIDTH, PLAY_TOP))
        pg.draw.line(self.screen, (35, 76, 105), (0, PLAY_TOP - 1), (WIDTH, PLAY_TOP - 1))
        if game.score.web and game.score.save_error:
            self.text("Session only", 22, (100, 56), ORANGE)
        self.text('HULL', 22, (24, 12), MUTED)
        level = game.enemy_manager.difficulty
        self.text(level.name, 22, (110, 12), LEVEL_COLORS[level])
        pg.draw.rect(self.screen, (48, 57, 77), (24, 39, 175, 12), border_radius=6)
        if game.player.hp:
            pg.draw.rect(self.screen, CYAN if game.player.hp > 30 else RED, (24, 39, round(175 * game.player.hp / game.player.max_hp), 12), border_radius=6)
        self.text(f'{game.player.hp}%', 22, (24, 56))
        boss = game.enemy_manager.boss
        if boss:
            self.boss_hud(boss)
        else:
            for label, value, x in [('SCORE', game.score.score, 265), ('WAVE', game.enemy_manager.wave, 475), ('BEST', game.score.highscore, 660)]:
                self.text(label, 22, (x, 13), MUTED)
                self.text(str(value).zfill(5) if label != 'WAVE' else str(value).zfill(2), 34, (x, 34), CYAN)
        self.text("V: Shake " + ("ON" if game.shake else "OFF"), 22, (770, 10), MUTED)
        ship = game.player
        name = ship.weapon.name
        weapon = panels.NAMES[name] if self.zh else name
        label = weapon + (f"  {math.ceil(ship.weapon_time)}s" if ship.weapon_time else "")
        self.text(label, 22, (265, 61), COLORS.get(name, MUTED))
        if ship.shield:
            self.text(("護盾" if self.zh else "SHIELD") + f"  {math.ceil(ship.shield)}s", 22, (475, 61), COLORS["SHIELD"])
        if boss:
            self.text(f"W{game.enemy_manager.wave}  {game.score.score:05}", 22, (619, 61), WHITE)
        self.text(f"M: Sound {audio}", 22, (770, 28), CYAN)
        self.text('P: Pause / R: Restart', 22, (770, 58), MUTED)

    def difficulty_cards(self, game):
        for i, level in enumerate(Difficulty):
            box = level_rect(i)
            selected = level is game.difficulty
            color = LEVEL_COLORS[level] if selected else MUTED
            panels.button(self, box, "", selected)
            loss = level.escape_damage
            lines = ((panels.NAMES[level.name], f"移速 {level.speed:.2f}x", f"出怪 {level.spawn_rate:.2f}x",
                      f"漏怪扣 {loss} HP" if loss else "漏怪不扣血", "最高分")
                     if game.zh else (level.name, f"Speed {level.speed:.2f}x", f"Spawn {level.spawn_rate:.2f}x",
                                      f"Escape -{loss} HP" if loss else "Safe escape", "Best"))
            for j, label in enumerate(lines):
                if j == 4:
                    label += f"  {game.records.levels[level].highscore}"
                self.text(label, 24 if not j else 22, (box.centerx, box.y+22+j*25),
                          color if j in (0, 4) else WHITE, True)

    def overlay(self, title, subtitle, hint, extra=''):
        shade = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
        shade.fill((3, 8, 20, 190))
        self.screen.blit(shade, (0, 0))
        box = pg.Rect(145, 135, 670, 370)
        pg.draw.rect(self.screen, (15, 27, 49), box, border_radius=16)
        pg.draw.rect(self.screen, (54, 107, 139), box, 2, border_radius=16)
        pg.draw.line(self.screen, CYAN, (WIDTH//2-70, 168), (WIDTH//2+70, 168), 3)
        self.text(title, 72, (WIDTH//2, 225), CYAN, True)
        self.text(subtitle, 28, (WIDTH//2, 290), WHITE, True)
        if extra:
            self.text(extra, 24, (WIDTH//2, 326), MUTED, True)
        button = pg.Rect(280, 365, 400, 58)
        pg.draw.rect(self.screen, (22, 70, 97), button, border_radius=8)
        pg.draw.rect(self.screen, CYAN, button, 1, border_radius=8)
        self.text(hint, 28, button.center, WHITE, True)
        self.text('WASD / Arrows   |   SPACE: Fire   |   F: Fullscreen   |   M: Sound', 22, (WIDTH//2, 465), MUTED, True)

    def boss_hud(self, boss):
        color = boss.accent if boss.phase == 1 else RED
        pg.draw.rect(self.screen, (11, 18, 39), (208, 8, 544, 43), border_radius=8)
        self.text(boss.name, 22, (222, 13), color)
        self.text((f"階段 {boss.phase}" if self.zh else f"PHASE {boss.phase}"), 22, (495, 13), WHITE)
        self.text(f"{boss.hp} / {boss.max_hp}", 22, (650, 13), WHITE)
        pg.draw.rect(self.screen, (53, 54, 80), (222, 36, 516, 7))
        pg.draw.rect(self.screen, color, (222, 36, round(516*boss.hp/boss.max_hp), 7))

    def damage_feedback(self, game):
        strength = game.effects.damage / .24
        if strength <= 0:
            return
        if game.shake and game.state == State.PLAYING:
            angle = game.effects.age * 99
            dx = round(5 * strength * math.sin(angle))
            dy = round(4 * strength * math.cos(angle * 1.3))
            self.screen.scroll(dx, dy)
            if dx:
                self.screen.fill(BG, (0 if dx > 0 else WIDTH+dx, 0, abs(dx), HEIGHT))
            if dy:
                self.screen.fill(BG, (0, 0 if dy > 0 else HEIGHT+dy, WIDTH, abs(dy)))
        pg.draw.rect(self.screen, RED, (0, PLAY_TOP, WIDTH, HEIGHT-PLAY_TOP),
                     1 + int(5 * strength))

    def draw(self, game):
        self.zh = game.zh
        self.background(game)
        if game.state == State.MENU:
            panels.home(self, game)
        elif game.state == State.HELP:
            panels.tutorial(self, game)
        elif game.state == State.SETTINGS:
            panels.settings(self, game)
        else:
            for item in game.drops.items:
                radius = 21 + round(2 * math.sin(game.effects.age * 6))
                pg.draw.circle(self.screen, COLORS[item.kind], item.rect.center, radius, 1)
            game.drops.items.draw(self.screen)
            for bullet in game.bullets:
                if not bullet.trail_length:
                    continue
                tail = bullet.position - bullet.direction * 10
                pg.draw.line(self.screen, (25, 92, 152), tail, tail - bullet.direction * bullet.trail_length, 2)
                pg.draw.line(self.screen, CYAN, tail, tail - bullet.direction * 10, 3)
            game.bullets.draw(self.screen)
            for enemy in game.enemy_manager.enemies:
                enemy.draw(self.screen)
            ship = game.player
            x, y = ship.rect.midbottom
            if ship.invulnerable <= 0 or int(ship.invulnerable * 16) % 2 == 0:
                length = 12 + int(5 * math.sin(game.effects.age * 44))
                pg.draw.polygon(self.screen, (42, 152, 250),
                                [(x-7, y-12), (x+7, y-12), (x, y+length)])
                pg.draw.polygon(self.screen, CYAN, [(x-4, y-6), (x+4, y-6), (x, y+length//2)])
            ship.draw(self.screen)
            if ship.shield:
                color = COLORS["SHIELD"]
                pg.draw.circle(self.screen, (38, 77, 123), ship.rect.center, 36, 1)
                angle = math.tau * ship.shield / 6
                ring = pg.Rect(0, 0, 72, 72)
                ring.center = ship.rect.center
                pg.draw.arc(self.screen, color, ring, math.pi/2, math.pi/2 + angle, 3)
            if game.effects.muzzle:
                y = ship.rect.top
                radius = int(175 * game.effects.muzzle)
                pg.draw.line(self.screen, CYAN, (x-radius, y), (x+radius, y), 3)
                pg.draw.circle(self.screen, WHITE, (x, y), radius//2)
            for pos, age, _ in game.effects.bursts:
                if age < .3:
                    self.glow.set_alpha(round(255 * (1 - age / .3)))
                    self.screen.blit(self.glow, self.glow.get_rect(center=pos))
            for spark in game.effects.particles:
                ratio = spark.life / spark.duration
                color = tuple(int(c * ratio) for c in spark.color)
                tail = spark.pos - spark.velocity * .055
                pg.draw.line(self.screen, color, spark.pos, tail, 1 + int(ratio * 2))
            for (x, y), age, points in game.effects.bursts:
                if age < .22:
                    t = age / .22
                    color = tuple(int(c * (1 - t)) for c in ORANGE)
                    pg.draw.circle(self.screen, color, (int(x), int(y)),
                                   int(6 + 46 * (2*t - t*t)), max(1, int(5 - 5*t)))
                if points:
                    tint = tuple(int(c * min(1, (.6-age)*5)) for c in WHITE)
                    self.text(f"+{points}", 22, (int(x), int(y-12-age*62)), tint, True)
            if game.notice_time:
                notice = game.notice
                if self.zh:
                    for word in ("TRIPLE", "LASER", "SHIELD", "HULL FULL"):
                        notice = notice.replace(word, panels.NAMES[word])
                self.text(notice, 24, (WIDTH//2, PLAY_TOP + 22), WHITE, True)
            game.enemy_manager.field.draw(self.screen)
            self.damage_feedback(game)
            self.hud(game)
            if game.state == State.PLAYING and game.enemy_manager.remaining == 0 and not game.enemy_manager.enemies:
                progress = min(1, game.enemy_manager.intermission / .32)
                lift = round(32 * (1-progress)**3)
                self.text("BOSS DEFEATED" if game.enemy_manager.wave % 5 == 0 else "WAVE CLEARED", 44, (WIDTH//2, HEIGHT//2+lift), CYAN, True)
                reach = int(120 * progress)
                pg.draw.line(self.screen, CYAN, (WIDTH//2-reach, HEIGHT//2+32),
                             (WIDTH//2+reach, HEIGHT//2+32), 2)
            elif game.state == State.PAUSED:
                self.overlay('PAUSED', 'Take a breath, pilot.', 'P / ESC  /  RESUME', 'R: Restart   |   M: Sound   |   V: Shake')
                labels = ("教學  H", "設定  O", "回主選單  Q") if self.zh else ("Guide  H", "Settings  O", "Menu  Q")
                for (box, _), label in zip(panels.PAUSE_ACTIONS, labels):
                    panels.button(self, box, label)
            elif game.state == State.GAME_OVER:
                result = (f"分數 {game.score.score}    波次 {game.enemy_manager.wave}" if self.zh else
                          f"Score {game.score.score}    Wave {game.enemy_manager.wave}")
                best = ("最高分 " if self.zh else "Best ") + str(game.score.highscore)
                if game.score.save_error:
                    best += "（儲存失敗）" if self.zh else " (save failed)"
                self.overlay("GAME OVER", result, "ENTER  /  RETRY", best)
                panels.button(self, panels.BACK, "主選單  Esc" if self.zh else "Menu  Esc")
                level = game.difficulty.name
                next_text = ("下局難度 " + panels.NAMES[level] if self.zh else "Next: " + level)
                self.text(next_text + "   /   1  2  3", 22, (480, 594), CYAN, True)
        pg.display.flip()
