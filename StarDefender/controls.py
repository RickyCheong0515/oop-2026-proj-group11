"""Normalize keyboard events, including physical keys under non-English IMEs."""
import pygame as pg


class Keyboard:
    # SDL2 physical scancodes. Prefer Pygame constants when provided.
    SCANCODES = {
        getattr(pg, 'KSCAN_' + name, code): key
        for name, code, key in (
            ("1", 30, pg.K_1), ("2", 31, pg.K_2), ("3", 32, pg.K_3),
            ("L", 15, pg.K_l), ("B", 5, pg.K_b), ("H", 11, pg.K_h),
            ("O", 18, pg.K_o), ("Q", 20, pg.K_q),
            ("M", 16, pg.K_m), ("V", 25, pg.K_v),
            ('A', 4, pg.K_a), ('D', 7, pg.K_d), ('P', 19, pg.K_p),
            ('R', 21, pg.K_r), ('S', 22, pg.K_s), ('W', 26, pg.K_w),
            ('RETURN', 40, pg.K_RETURN), ('ESCAPE', 41, pg.K_ESCAPE),
            ('SPACE', 44, pg.K_SPACE), ('RIGHT', 79, pg.K_RIGHT),
            ('LEFT', 80, pg.K_LEFT), ('DOWN', 81, pg.K_DOWN),
            ('UP', 82, pg.K_UP), ('KP_ENTER', 88, pg.K_RETURN),
        )
    }
    VALID = frozenset(SCANCODES.values())

    def __init__(self):
        self.held = set()
        self.pointer = set()

    def __getitem__(self, key):
        return key in self.held or key in self.pointer

    def clear(self):
        self.held.clear()
        self.pointer.clear()

    def normalize(self, event):
        # A physical scancode still works when the logical key is UNKNOWN.
        key = self.SCANCODES.get(getattr(event, 'scancode', None))
        if key is not None:
            return key
        key = getattr(event, 'key', None)
        if key == pg.K_KP_ENTER:
            return pg.K_RETURN
        if key in self.VALID:
            return key
        letter = getattr(event, 'unicode', '').lower()
        return {ch: ord(ch) for ch in 'wasdprmv'}.get(letter)

    def handle(self, event):
        """Update held state; return the key only on its first press."""
        if event.type == pg.WINDOWFOCUSLOST:
            self.clear()
        elif event.type in (pg.KEYDOWN, pg.KEYUP):
            key = self.normalize(event)
            if key is None:
                return None
            if event.type == pg.KEYUP:
                self.held.discard(key)
            elif key not in self.held:
                self.held.add(key)
                return key
        return None
