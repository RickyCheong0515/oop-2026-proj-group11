"""Shared geometry for keyboard, pointer and touch menus."""
import pygame as pg
from states import State

START = pg.Rect(288, 368, 384, 56)
HOME_ACTIONS = [(pg.Rect(170+i*212, 452, 196, 52), key)
                for i, key in enumerate((pg.K_h, pg.K_o, pg.K_l))]
OPTIONS = [(pg.Rect(208, 168+i*74, 544, 60), key)
           for i, key in enumerate((pg.K_l, pg.K_m, pg.K_v, pg.K_b))]
BACK = pg.Rect(380, 516, 200, 54)
PREV = pg.Rect(160, 516, 190, 54)
NEXT = pg.Rect(610, 516, 190, 54)
PAUSE_ACTIONS = [(pg.Rect(170+i*212, 518, 196, 52), key)
                 for i, key in enumerate((pg.K_h, pg.K_o, pg.K_q))]


def buttons(state):
    if state == State.HELP:
        return [(PREV, pg.K_LEFT), (NEXT, pg.K_RIGHT), (BACK, pg.K_ESCAPE)]
    if state == State.SETTINGS:
        return OPTIONS + [(BACK, pg.K_ESCAPE)]
    if state == State.PAUSED:
        return PAUSE_ACTIONS + [(START, pg.K_p)]
    if state == State.GAME_OVER:
        return [(START, pg.K_RETURN), (BACK, pg.K_ESCAPE)]
    if state == State.MENU:
        return HOME_ACTIONS + [(START, pg.K_RETURN)]
    return []
