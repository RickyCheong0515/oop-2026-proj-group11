"""Game loop, game state, HUD and original procedural graphics."""
from enum import Enum, auto
import asyncio
import sys
import random
import pygame as pg
from controls import Keyboard
from entities import Player
from managers import CollisionManager, EnemyManager, ScoreManager
from settings import WIDTH, HEIGHT, FPS, PLAY_TOP, BG, CYAN, WHITE, MUTED, RED, ORANGE


class State(Enum):
    MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()


class Game:
    def __init__(self, score_path=None):
        pg.init()
        self.screen = pg.display.set_mode((WIDTH, HEIGHT))
        pg.display.set_caption('STAR DEFENDER | AOOP 1.2')
        self.web = sys.platform == 'emscripten'
        # This game does not accept typed text. Avoid invoking the OS IME.
        pg.key.stop_text_input()
        self.keyboard = Keyboard()
        self.clock = pg.time.Clock()
        self.fonts = {size: pg.font.Font(None, size) for size in (22, 24, 28, 34, 44, 72)}
        self.score = ScoreManager(score_path)
        self.state = State.MENU
        self.running = True
        self.rng = random.Random(41)
        self.stars = [[self.rng.randrange(WIDTH), self.rng.randrange(HEIGHT), self.rng.uniform(25, 120)] for _ in range(110)]
        self.particles = []
        self.player = Player()
        self.bullets = pg.sprite.Group()
        self.enemy_manager = EnemyManager()
        self.collisions = CollisionManager()

    def start(self):
        self.player = Player()
        self.bullets.empty()
        self.enemy_manager = EnemyManager()
        self.score.score = 0
        self.particles.clear()
        self.state = State.PLAYING

    def handle_event(self, event):
        if event.type == pg.QUIT:
            self.running = False
            return
        key = self.keyboard.handle(event)
        if event.type == pg.WINDOWFOCUSLOST and self.state == State.PLAYING:
            self.state = State.PAUSED
        if key == pg.K_ESCAPE:
            if self.state == State.PLAYING:
                self.state = State.PAUSED
            elif self.state == State.PAUSED:
                self.state = State.PLAYING
            elif self.state == State.GAME_OVER:
                self.state = State.MENU
            elif not self.web:
                self.running = False
        elif key == pg.K_RETURN and self.state in (State.MENU, State.GAME_OVER):
            self.start()
        elif key == pg.K_p:
            if self.state == State.PLAYING:
                self.state = State.PAUSED
            elif self.state == State.PAUSED:
                self.state = State.PLAYING
        elif key == pg.K_r and self.state != State.MENU:
            self.score.save()
            self.start()

    def update(self, dt, keys=None):
        if self.state != State.PAUSED:
            for star in self.stars:
                star[1] = (star[1] + star[2] * dt) % HEIGHT
        if self.state != State.PLAYING:
            return
        if keys is None:
            keys = self.keyboard
        self.player.update(dt, keys)
        if keys[pg.K_SPACE]:
            bullet = self.player.shoot()
            if bullet:
                self.bullets.add(bullet)
        self.bullets.update(dt)
        self.enemy_manager.update(dt)
        hits = self.collisions.resolve(self.player, self.bullets, self.enemy_manager.enemies, self.score)
        for x, y in hits:
            for _ in range(12):
                velocity = pg.Vector2(self.rng.uniform(-140, 140), self.rng.uniform(-140, 140))
                self.particles.append([pg.Vector2(x, y), velocity, 0.45])
        for particle in self.particles:
            particle[0] += particle[1] * dt
            particle[2] -= dt
        self.particles = [p for p in self.particles if p[2] > 0]
        if not self.player.alive_health:
            self.score.save()
            self.state = State.GAME_OVER

    def text(self, text, size, pos, color=WHITE, center=False):
        img = self.fonts[size].render(text, True, color)
        self.screen.blit(img, img.get_rect(center=pos) if center else pos)

    def background(self):
        self.screen.fill(BG)
        for star in self.stars:
            x, y, speed = star
            tone = int(65 + speed)
            pg.draw.circle(self.screen, (tone // 2, tone * 3 // 4, tone), (int(x), int(y)), 1 if speed < 85 else 2)
        for x in range(0, WIDTH, 80):
            pg.draw.line(self.screen, (12, 23, 42), (x, PLAY_TOP), (x, HEIGHT))
        for y in range(PLAY_TOP, HEIGHT, 80):
            pg.draw.line(self.screen, (12, 23, 42), (0, y), (WIDTH, y))

    def hud(self):
        pg.draw.rect(self.screen, (12, 24, 44), (0, 0, WIDTH, PLAY_TOP))
        pg.draw.line(self.screen, (35, 76, 105), (0, PLAY_TOP - 1), (WIDTH, PLAY_TOP - 1))
        self.text('HULL', 22, (24, 12), MUTED)
        pg.draw.rect(self.screen, (48, 57, 77), (24, 39, 175, 12), border_radius=6)
        if self.player.hp:
            pg.draw.rect(self.screen, CYAN if self.player.hp > 30 else RED, (24, 39, round(175 * self.player.hp / self.player.max_hp), 12), border_radius=6)
        self.text(f'{self.player.hp}%', 22, (24, 56))
        for label, value, x in [('SCORE', self.score.score, 265), ('WAVE', self.enemy_manager.wave, 475), ('BEST', self.score.highscore, 660)]:
            self.text(label, 22, (x, 13), MUTED)
            self.text(str(value).zfill(5) if label != 'WAVE' else str(value).zfill(2), 34, (x, 34), CYAN)
        self.text('P: Pause / R: Restart', 22, (770, 65), MUTED)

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
        self.text('WASD / Arrows  •  SPACE: Fire  •  P: Pause', 22, (WIDTH//2, 465), MUTED, True)

    def draw(self):
        self.background()
        if self.state == State.MENU:
            self.overlay('STAR DEFENDER', 'Survive the incoming fleet.', 'ENTER  /  START', f'Local best: {self.score.highscore}')
        else:
            self.bullets.draw(self.screen)
            for enemy in self.enemy_manager.enemies:
                enemy.draw(self.screen)
            self.player.draw(self.screen)
            for pos, _, life in self.particles:
                pg.draw.circle(self.screen, ORANGE, (int(pos.x), int(pos.y)), max(1, int(life * 9)))
            self.hud()
            if self.state == State.PLAYING and self.enemy_manager.remaining == 0 and not self.enemy_manager.enemies:
                self.text('WAVE CLEARED', 44, (WIDTH//2, HEIGHT//2), CYAN, True)
            elif self.state == State.PAUSED:
                self.overlay('PAUSED', 'Take a breath, pilot.', 'P / ESC  /  RESUME', 'R: Restart')
            elif self.state == State.GAME_OVER:
                self.overlay('GAME OVER', f'Score: {self.score.score}   |   Wave: {self.enemy_manager.wave}', 'ENTER  /  RETRY', f'Best: {self.score.highscore}' + (' (save failed)' if self.score.save_error else ''))
        pg.display.flip()

    async def run(self):
        try:
            while self.running:
                dt = min(self.clock.tick(0 if self.web else FPS) / 1000, 0.05)
                for event in pg.event.get():
                    self.handle_event(event)
                if self.running:
                    self.update(dt)
                    self.draw()
                await asyncio.sleep(0)  # Yield control to the browser each frame.
        finally:
            self.score.save()
            pg.quit()
