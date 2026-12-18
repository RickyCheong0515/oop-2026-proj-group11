"""Map browser pointer state to the same actions as the keyboard."""
import pygame as pg


class WebInput:
    directions = (pg.K_LEFT, pg.K_RIGHT, pg.K_UP, pg.K_DOWN, pg.K_SPACE)

    def __init__(self, window):
        self.window = window
        self.held = set()
        self.last_stats = None

    def stats(self, hp, wave, score):
        values = (hp, wave, score)
        if values != self.last_stats:
            self.window.sdStats(*values)
            self.last_stats = values

    def poll(self, state, difficulty="EASY", flags=0):
        bits = int(self.window.sdRead(state.name, difficulty, flags))
        self.held = {key for i, key in enumerate(self.directions) if bits & (1 << i)}
        commands = []
        selection = (bits >> 11) & 3
        if selection:
            commands.append(pg.K_1 + selection - 1)
        if bits & 32:
            commands.append(pg.K_RETURN if state.name in ("MENU", "GAME_OVER") else pg.K_p)
        for bit, key in ((64, pg.K_r), (128, pg.K_m), (256, pg.K_v)):
            if bits & bit:
                commands.append(key)
        for shift, key in enumerate((pg.K_h, pg.K_o, pg.K_l, pg.K_b, pg.K_ESCAPE,
                                     pg.K_LEFT, pg.K_RIGHT, pg.K_q), 13):
            if bits & (1 << shift):
                commands.append(key)
        return commands, bool(bits & 512), bool(bits & 1024)
