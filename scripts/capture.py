"""Record staged encounters with actual simulation frames and synthesized cues."""
import os
import sys
import tempfile
from array import array
from pathlib import Path
import subprocess

import imageio_ffmpeg as ffmpeg

os.environ.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
APP = Path(__file__).resolve().parents[1] / "StarDefender"
sys.path.insert(0, str(APP))
import pygame as pg
from game import Game
from soundfx import synth
from states import State
from weapons import Laser, TripleShot
from settings import VERSION


def record(output, folder):
    output.mkdir(parents=True, exist_ok=True)
    game = Game(folder / "demo.json")
    video = folder / "video.mp4"
    audio = folder / "audio.pcm"
    track = array("i", [0]) * (22050 * 30)

    def mix(name):
        for i, sample in enumerate(array("h", synth(name)[44:]), frame * 735):
            if i >= len(track):
                break
            track[i] += sample

    game.audio.play = mix
    writer = ffmpeg.write_frames(str(video), (960, 640), fps=30, codec="libx264", quality=8)
    writer.send(None)
    shots = {30: "menu", 120: "guide", 350: "gameplay", 570: "laser", 767: "boss"}
    try:
        for frame in range(900):
            if frame == 90:
                game.state = State.HELP
                game.page = 1
            if frame in (180, 420, 630):
                game.start()
                game.auto = True
                manager = game.enemy_manager
                manager.factory.rng.seed(11)
                game.drops.rng.seed(12)
                manager.wave = {180: 4, 420: 15, 630: 20}[frame]
                manager.remaining = 14 if frame == 180 else 1
                manager.spawn_timer = 0
                game.advance(10)
                game.player.equip(Laser() if frame == 420 else TripleShot())
                if manager.boss:
                    manager.boss.take_damage(manager.boss.max_hp // 2)
                    game.player.protect()
            if game.state == State.PLAYING:
                key = pg.K_LEFT if (frame // 40) % 2 else pg.K_RIGHT
                game.keyboard.held = {key} if frame % 40 < 23 else set()
            game.frame((33, 33, 34)[frame % 3], [])
            if frame in shots:
                pg.image.save(game.screen, output / (shots[frame] + ".png"))
            writer.send(pg.image.tobytes(game.screen, "RGB"))
    finally:
        writer.close()
        pg.quit()
    audio.write_bytes(array("h", (max(-32768, min(32767, x)) for x in track)).tobytes())
    subprocess.run([ffmpeg.get_ffmpeg_exe(), "-loglevel", "error", "-y", "-i", str(video),
                    "-f", "s16le", "-ar", "22050", "-ac", "1", "-i", str(audio),
                    "-c:v", "copy", "-c:a", "aac", "-movflags", "+faststart",
                    str(output / f"StarDefender-v{VERSION}-demo.mp4")], check=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        record(Path(sys.argv[1]), Path(temp))
