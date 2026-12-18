"""Coordinate input, simulation and presentation."""
from states import State
from navigation import buttons, OPTIONS
from timing import FixedStep
import asyncio
import sys
from effects import Effects
from pickups import Drops
from soundfx import SoundBank
import pygame as pg
from controls import Keyboard
from difficulty import Difficulty
from entities import Player
from managers import CollisionManager, EnemyManager, Impact
from scores import Records
from preferences import Preferences
from renderer import Renderer, level_rect
from settings import VERSION, WIDTH, HEIGHT, FPS


class Game:
    def __init__(self, score_path=None):
        pg.init()
        self.screen = pg.display.set_mode((WIDTH, HEIGHT))
        pg.display.set_caption(f'STAR DEFENDER | AOOP {VERSION}')
        self.fullscreen = False
        self.web = sys.platform == 'emscripten'
        # This game does not accept typed text. Avoid invoking the OS IME.
        pg.key.stop_text_input()
        self.keyboard = Keyboard()
        self.touch = None
        if self.web:
            import platform
            from webinput import WebInput
            self.touch = WebInput(platform.window)
        self.pending_fire = False
        self.clock = pg.time.Clock()
        self.stepper = FixedStep()
        self.renderer = Renderer(self.screen)
        self.records = Records(score_path)
        self.score = self.records.levels[Difficulty.EASY]
        self.state = State.MENU
        self.difficulty = Difficulty.EASY
        self.previous = State.MENU
        self.page = 0
        self.option = 0
        self.running = True
        self.effects = Effects()
        self.audio = SoundBank()
        self.prefs = Preferences(self.records.path, self.touch.window if self.touch else None)
        self.zh = self.prefs.values["zh"]
        self.shake = self.prefs.values["shake"]
        self.auto = self.prefs.values["auto"]
        self.audio.muted = not self.prefs.values["sound"]
        self.player = Player()
        self.drops = Drops()
        self.notice = ""
        self.notice_time = 0
        self.bullets = pg.sprite.Group()
        self.enemy_manager = EnemyManager()
        self.collisions = CollisionManager()

    def start(self):
        self.audio.stop()
        self.audio.load()
        self.stepper.reset()
        self.pending_fire = False
        self.player = Player()
        self.drops = Drops()
        self.notice = ""
        self.notice_time = 0
        self.bullets.empty()
        self.enemy_manager = EnemyManager(difficulty=self.difficulty)
        self.collisions = CollisionManager(difficulty=self.difficulty)
        self.score = self.records.levels[self.difficulty]
        self.score.reset_round()
        self.effects.reset()
        self.state = State.PLAYING
        self.audio.play("wave")

    def toggle_display(self):
        flags = 0 if self.fullscreen else pg.FULLSCREEN | pg.SCALED
        try:
            self.screen = pg.display.set_mode((WIDTH, HEIGHT), flags)
            self.fullscreen = not self.fullscreen
        except pg.error:
            self.screen = pg.display.set_mode((WIDTH, HEIGHT))
            self.fullscreen = False
        self.renderer.screen = self.screen
        self.keyboard.clear()
        self.stepper.reset()

    def handle_event(self, event):
        if event.type == pg.QUIT:
            self.running = False
            return
        if (not self.web and event.type == pg.KEYDOWN and event.key == pg.K_f
                and not getattr(event, "repeat", False)):
            self.toggle_display()
            return
        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            if self.state == State.MENU:
                for index, level in enumerate(Difficulty):
                    if level_rect(index).collidepoint(event.pos):
                        self.difficulty = level
                        return
            for rect, action in buttons(self.state):
                if rect.collidepoint(event.pos):
                    self.action(action)
                    return
        key = self.keyboard.handle(event)
        if event.type == pg.WINDOWFOCUSLOST and self.state == State.PLAYING:
            self.state = State.PAUSED
        self.action(key)

    def action(self, key):
        if self.state in (State.MENU, State.PAUSED) and key in (pg.K_h, pg.K_o):
            self.previous = self.state
            self.state = State.HELP if key == pg.K_h else State.SETTINGS
            self.page = 0
            return
        if self.state in (State.HELP, State.SETTINGS):
            if self.state == State.SETTINGS:
                if key in (pg.K_UP, pg.K_DOWN):
                    delta = 1 if key == pg.K_DOWN else -1
                    self.option = (self.option + delta) % len(OPTIONS)
                    return
                if key == pg.K_RETURN:
                    key = OPTIONS[self.option][1]
                elif key != pg.K_ESCAPE and key not in (pg.K_l, pg.K_m, pg.K_v, pg.K_b):
                    return
                for index, (_, shortcut) in enumerate(OPTIONS):
                    if key == shortcut:
                        self.option = index
            if key in (pg.K_ESCAPE, pg.K_RETURN):
                self.state = self.previous
                return
            if self.state == State.HELP:
                if key in (pg.K_LEFT, pg.K_RIGHT):
                    self.page = (self.page + (1 if key == pg.K_RIGHT else -1)) % 3
                return
        if self.state == State.PAUSED and key == pg.K_q:
            self.score.save()
            self.state = State.MENU
            return
        if self.state in (State.MENU, State.GAME_OVER):
            levels = tuple(Difficulty)
            if key in (pg.K_1, pg.K_2, pg.K_3):
                self.difficulty = levels[key - pg.K_1]
            elif key in (pg.K_LEFT, pg.K_RIGHT):
                step = 1 if key == pg.K_RIGHT else -1
                self.difficulty = levels[(levels.index(self.difficulty) + step) % len(levels)]
        if key == pg.K_l:
            self.zh = not self.zh
        if key == pg.K_b:
            self.auto = not self.auto
        if key == pg.K_v:
            self.shake = not self.shake
        if key == pg.K_m:
            self.audio.muted = not self.audio.muted
            if self.audio.muted:
                self.audio.stop()
            else:
                self.audio.load()
                self.audio.play("wave")
        if key in (pg.K_b, pg.K_l, pg.K_m, pg.K_v):
            self.prefs.save(zh=self.zh, sound=not self.audio.muted, shake=self.shake, auto=self.auto)
        if key == pg.K_SPACE and self.state == State.PLAYING:
            self.pending_fire = True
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

        if self.state == State.PAUSED:
            self.audio.stop()

    def update(self, dt, keys=None):
        if self.state not in (State.PAUSED, State.HELP, State.SETTINGS):
            self.effects.scroll(dt)
        if self.state == State.GAME_OVER:
            self.effects.update([], dt)
        if self.state != State.PLAYING:
            return
        if keys is None:
            keys = self.keyboard
        self.player.update(dt, keys)
        self.notice_time = max(0, self.notice_time - dt)
        collected = self.drops.collect(self.player, dt)
        if collected:
            self.notice = "  /  ".join(collected)
            self.notice_time = 1.1
            self.audio.play("pickup")
        if self.auto or self.pending_fire or keys[pg.K_SPACE]:
            self.pending_fire = False
            volley = self.player.shoot()
            if volley:
                self.bullets.add(*volley)
                self.audio.play(self.player.weapon.cue)
                self.effects.muzzle = .065
        self.bullets.update(dt)
        wave = self.enemy_manager.wave
        previous_boss = self.enemy_manager.boss
        self.enemy_manager.update(dt, self.player.position)
        boss = self.enemy_manager.boss
        if boss and not previous_boss:
            self.audio.play("boss")
        phase = boss.phase if boss else None
        if self.enemy_manager.wave != wave:
            if self.enemy_manager.wave % 5:
                self.audio.play("wave")
        hits = self.collisions.resolve(self.player, self.bullets, self.enemy_manager.enemies, self.score)
        if not self.enemy_manager.remaining and not self.enemy_manager.enemies:
            self.enemy_manager.field.empty()
        elif self.enemy_manager.field.strike(self.player):
            hits.append(Impact("damage", self.player.rect.center))
        if boss and not boss.alive_health:
            self.audio.play("victory")
        elif boss and phase != boss.phase:
            self.audio.play("rage")
        self.drops.spawn(hits)
        self.effects.update(hits, dt)
        for cue in dict.fromkeys("kill" if h.kind == "crash" else h.kind for h in hits):
            self.audio.play(cue)
        if not self.player.alive_health:
            self.score.save()
            self.state = State.GAME_OVER
            self.audio.play("over")

    def draw(self):
        if self.touch:
            self.touch.stats(self.player.hp, self.enemy_manager.wave, self.score.score)
        self.renderer.draw(self)

    def advance(self, elapsed_ms):
        for _ in range(self.stepper.consume(elapsed_ms)):
            self.update(self.stepper.DT)

    def frame(self, elapsed_ms, events):
        if self.touch:
            flags = self.zh | (self.auto << 1) | (self.shake << 2) | ((not self.audio.muted) << 3)
            actions, fire, blur = self.touch.poll(self.state, self.difficulty.name, flags)
            self.keyboard.pointer = self.touch.held
            if blur:
                self.keyboard.clear()
                self.pending_fire = False
                self.stepper.reset()
                elapsed_ms = 0
                actions = []
                if self.state == State.PLAYING:
                    self.action(pg.K_p)
            if fire and not blur and self.state == State.PLAYING:
                self.pending_fire = True
            for action in actions:
                self.action(action)
                if action in (pg.K_RETURN, pg.K_p, pg.K_r):
                    self.stepper.reset()
                    self.pending_fire = False
                    elapsed_ms = 0
        for event in events:
            previous = self.state
            player = self.player
            self.handle_event(event)
            if not self.running:
                return
            if previous != self.state or player is not self.player:
                self.pending_fire = False
                # Elapsed time belongs to the previous state or round.
                self.stepper.reset()
                elapsed_ms = 0
        if self.state != State.PAUSED:
            self.advance(elapsed_ms)
        self.draw()

    async def run(self):
        try:
            while self.running:
                elapsed_ms = self.clock.tick(0 if self.web else FPS)
                self.frame(elapsed_ms, pg.event.get())
                await asyncio.sleep(0)  # Yield control to the browser each frame.
        finally:
            self.score.save()
            pg.quit()
