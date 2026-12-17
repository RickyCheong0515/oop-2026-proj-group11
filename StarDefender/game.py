"""Game loop, game state, HUD and original procedural graphics."""
from states import State
import asyncio
import sys
import random
import pygame as pg
from controls import Keyboard
from entities import Player
from managers import CollisionManager, EnemyManager, ScoreManager
from renderer import Renderer
from settings import WIDTH, HEIGHT, FPS


class Game:
    def __init__(self, score_path=None):
        pg.init()
        self.screen = pg.display.set_mode((WIDTH, HEIGHT))
        pg.display.set_caption('STAR DEFENDER | AOOP 1.3')
        self.web = sys.platform == 'emscripten'
        # This game does not accept typed text. Avoid invoking the OS IME.
        pg.key.stop_text_input()
        self.keyboard = Keyboard()
        self.clock = pg.time.Clock()
        self.renderer = Renderer(self.screen)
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
        if key in (pg.K_ESCAPE, pg.K_p):
            if key == pg.K_ESCAPE and self.state == State.GAME_OVER:
                self.state = State.MENU
            elif key == pg.K_ESCAPE and self.state == State.MENU and not self.web:
                self.running = False
            else:
                self.state = self.state.toggle_pause()
        elif key == pg.K_RETURN and self.state in (State.MENU, State.GAME_OVER):
            self.start()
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

    def draw(self):
        self.renderer.draw(self)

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
