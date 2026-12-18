"""Bilingual panels drawn at the game logical resolution."""
import pygame as pg
from navigation import START, HOME_ACTIONS, OPTIONS, BACK, PREV, NEXT, PAUSE_ACTIONS
from settings import WHITE, MUTED, CYAN, ORANGE
from states import State

NAMES = {"EASY":"簡單", "NORMAL":"普通", "HARD":"困難",
         "HULL":"機體", "SCORE":"分數", "WAVE":"波次", "BEST":"最高分",
         "TRIPLE":"三連發", "LASER":"雷射", "SHIELD":"護盾",
         "REPAIR":"修復", "STANDARD":"普通砲", "HULL FULL":"生命已滿",
         "IRON GUARDIAN":"鋼鐵守衛", "PHANTOM HUNTER":"幻影獵手",
         "VOID DESTROYER":"虛空破壞者", "STELLAR OVERLORD":"星際霸主"}


def button(view, box, label, active=False):
    pg.draw.rect(view.screen, (20, 75, 96) if active else (20, 37, 61), box, border_radius=10)
    pg.draw.rect(view.screen, CYAN if active else (63, 91, 128), box, 2, border_radius=10)
    view.text(label, 24, box.center, WHITE, True)


def panel(view, title):
    frame = pg.Rect(105, 42, 750, 556)
    pg.draw.rect(view.screen, (11, 22, 42), frame, border_radius=22)
    pg.draw.rect(view.screen, (48, 87, 125), frame, 2, border_radius=22)
    view.text("STAR DEFENDER   /   1.9.3", 22, (480, 78), CYAN, True)
    view.text(title, 44, (480, 121), WHITE, True)


def home(view, game):
    zh = game.zh
    panel(view, "星際守衛" if zh else "Star Defender")
    view.text("選擇難度   /   1、2、3 或方向鍵" if zh else "Choose difficulty   /   1, 2, 3 or arrows",
              24, (480, 171), MUTED, True)
    view.difficulty_cards(game)
    button(view, START, "開始遊戲   Enter" if zh else "Start game   Enter", True)
    labels = ("遊戲教學  H", "設定  O", "English  L") if zh else ("Tutorial  H", "Settings  O", "繁體中文  L")
    for (box, _), label in zip(HOME_ACTIONS, labels):
        button(view, box, label)
    if any(record.save_error for record in game.records.levels.values()):
        note = "無法保存，僅保留本次紀錄" if zh else "Storage unavailable - session records only"
    elif game.records.legacy:
        note = ("歷史最佳（舊版）  " if zh else "Legacy best  ") + str(game.records.legacy)
    else:
        note = "三種難度的最高分分開記錄" if zh else "Each difficulty keeps a separate best score"
    view.text(note, 22, (480, 546), MUTED, True)


def settings(view, game):
    zh = game.zh
    panel(view, "遊戲設定" if zh else "Settings")
    labels = ("介面語言", "遊戲音效", "畫面震動", "自動射擊") if zh else (
        "Language", "Sound effects", "Screen shake", "Auto fire")
    values = (zh, not game.audio.muted, game.shake, game.auto)
    for i, ((box, key), label, enabled) in enumerate(zip(OPTIONS, labels, values)):
        button(view, box, "")
        view.text(f"[{chr(key).upper()}]   {label}", 24, (box.left+116, box.centery), WHITE, True)
        value = (("開啟" if enabled else "關閉") if zh else ("ON" if enabled else "OFF"))
        if not i:
            value = "繁體中文 / English"
        view.text(value, 24, (box.right-110, box.centery), CYAN if enabled else MUTED, True)
    if game.prefs.failed:
        note = "設定僅在本次遊戲有效" if zh else "Settings are session only"
    else:
        note = "變更會自動保存" if zh else "Changes are saved automatically"
    view.text(note, 22, (480, 484), MUTED, True)
    button(view, BACK, "返回  Esc" if zh else "Back  Esc")
