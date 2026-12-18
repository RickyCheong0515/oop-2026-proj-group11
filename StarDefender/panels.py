"""Bilingual panels drawn at the game logical resolution."""
import pygame as pg
from navigation import START, HOME_ACTIONS, OPTIONS, BACK, PREV, NEXT, PAUSE_ACTIONS
from settings import VERSION, WHITE, MUTED, CYAN, ORANGE
from states import State

NAMES = {"Session only":"本局有效", "BOSS DEFEATED":"擊敗首領", "WAVE CLEARED":"波次完成",
         "P: Pause / R: Restart":"P 暫停 / R 重玩", "PAUSED":"已暫停", "GAME OVER":"遊戲結束",
         "Take a breath, pilot.":"休息一下，準備再出發。",
         "P / ESC  /  RESUME":"繼續遊戲   P / Esc", "ENTER  /  RETRY":"重新挑戰   Enter",
         "R: Restart   |   M: Sound   |   V: Shake":"R 重玩   |   M 音效   |   V 震動",
         "WASD / Arrows   |   SPACE: Fire   |   F: Fullscreen   |   M: Sound":"WASD  移動    空白鍵  射擊    F  全螢幕",
         "V: Shake ON":"V  震動 開", "V: Shake OFF":"V  震動 關",
         "M: Sound ON":"M  音效 開", "M: Sound OFF":"M  音效 關", "M: Sound N/A":"音效無法使用","EASY":"簡單", "NORMAL":"普通", "HARD":"困難",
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
    view.text(f"STAR DEFENDER   /   {VERSION}", 22, (480, 78), CYAN, True)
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
        button(view, box, "", i == game.option)
        view.text(f"[{chr(key).upper()}]   {label}", 24, (box.left+116, box.centery), WHITE, True)
        value = (("開啟" if enabled else "關閉") if zh else ("ON" if enabled else "OFF"))
        if not i:
            value = "繁體中文 / English"
        view.text(value, 24, (box.right-110, box.centery), CYAN if enabled else MUTED, True)
    if game.prefs.failed:
        note = "設定僅在本次遊戲有效" if zh else "Settings are session only"
    else:
        note = "上下鍵選擇，Enter 切換，變更自動保存" if zh else "Up / Down to select, Enter to toggle. Changes saved."
    view.text(note, 22, (480, 484), MUTED, True)
    button(view, BACK, "返回  Esc" if zh else "Back  Esc")


LESSONS = [
    (("移動與生存", "WASD 或方向鍵移動，按住空白鍵射擊。",
      "觸控時拖曳左側搖桿，按住右側射擊鍵或開啟自動射擊。",
      "碰撞扣 20 HP，紅色敵彈扣 10 HP。受傷後無敵 0.8 秒。",
      "漏怪扣血依序為簡單 0、普通 5、困難 10 HP。"),
     ("Flight and survival", "Move with WASD or arrows. Hold Space to shoot.",
      "Touch: steer with the left pad. Hold FIRE or enable Auto.",
      "Ramming costs 20 HP, red orbs 10. Hits grant 0.8s immunity.",
      "Escapes cost 0 / 5 / 10 HP on Easy / Normal / Hard.")),
    (("武器與補給", "三連發：向三個方向射擊，持續 12 秒。",
      "雷射：貫穿多架敵機，每架受 2 點傷害，持續 12 秒。",
      "護盾：抵擋所有傷害 6 秒，可與武器同時使用。",
      "修復：恢復最多 30 HP。飛船碰到道具就會拾取。"),
     ("Weapons and supplies", "Triple: fire three shots in a fan for 12 seconds.",
      "Laser: pierce targets for 2 damage each for 12 seconds.",
      "Shield: block damage for 6 seconds alongside any weapon.",
      "Repair: restore up to 30 HP. Fly into items to collect them.")),
    (("波次與首領", "橘色敵機會瞄準你，紫色敵機會發射扇形彈幕。",
      "每 5 波迎戰首領，必須擊毀才能前進。",
      "首領半血後會加速。穿過紅色彈幕之間的空隙。",
      "按 P 暫停，R 重玩。暫停時可查閱教學或修改設定。"),
     ("Waves and bosses", "Orange ships aim at you. Purple ships fire a spread.",
      "Defeat a boss every fifth wave to advance.",
      "Bosses speed up at half health. Slip between the red orbs.",
      "P pauses, R retries. Help and settings work while paused."))
]


def tutorial(view, game):
    from pickups import Pickup, COLORS
    zh = game.zh
    title, *rows = LESSONS[game.page][0 if zh else 1]
    panel(view, f"{game.page + 1} / 3    {title}")
    for i, line in enumerate(rows):
        y = 207 + 76*i
        pg.draw.line(view.screen, (32, 59, 83), (163, y+37), (797, y+37))
        if game.page == 1:
            icon = Pickup(tuple(COLORS)[i], (190, y))
            view.screen.blit(icon.image, icon.rect)
        else:
            view.text(f"0{i+1}", 24, (190, y), CYAN, True)
        view.text(line, 24, (516, y), WHITE, True)
    button(view, PREV, "上一頁" if zh else "Previous")
    button(view, NEXT, "下一頁" if zh else "Next", True)
    button(view, BACK, "返回  Esc" if zh else "Back  Esc")
