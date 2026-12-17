"""Short original PCM sweeps, generated once without external assets."""
from array import array
from functools import lru_cache
from io import BytesIO
from math import sin, tau
import random
import wave
import pygame as pg

# duration, start Hz, end Hz, noise mix, gain
CUES = {
    "boss": (.62, 92, 308, .1, .32),
    "rage": (.44, 595, 110, .19, .33),
    "victory": (.56, 294, 988, .04, .28),
    "pickup": (.23, 480, 1380, 0, .25),
    "laser": (.19, 1740, 100, .08, .21),
    "shot": (.085, 1050, 260, .04, .17),
    "hit": (.068, 540, 170, .32, .26),
    "kill": (.29, 165, 39, .69, .46),
    "damage": (.24, 275, 55, .24, .46),
    "wave": (.27, 392, 784, 0, .21),
    "over": (.58, 330, 65, .07, .32),
}


@lru_cache(maxsize=len(CUES))
def synth(name):
    duration, start, end, mix, gain = CUES[name]
    rate = 22050
    rng = random.Random(name)
    samples = array("h")
    phase = noise = 0.0
    for i in range(round(duration * rate)):
        u = i / (duration * rate)
        phase += tau * (start + (end - start) * u) / rate
        noise = .65 * noise + .35 * rng.uniform(-1, 1)
        envelope = min(1, i / 48) * (1 - u) ** 2
        sample = (1 - mix) * sin(phase) + mix * noise
        samples.append(round(32767 * gain * envelope * sample))
    buffer = BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setparams((1, 2, rate, 0, "NONE", ""))
        wav.writeframes(samples.tobytes())
    return buffer.getvalue()


class SoundBank:
    def __init__(self):
        self.sounds = {}
        self.muted = False

    def load(self):
        if self.sounds or not pg.mixer:
            return
        try:
            if not pg.mixer.get_init():
                pg.mixer.init()
            self.sounds = {k: pg.mixer.Sound(file=BytesIO(synth(k))) for k in CUES}
        except (pg.error, OSError, NotImplementedError):
            self.sounds.clear()

    def play(self, name):
        if not self.muted and name in self.sounds and pg.mixer.get_init():
            self.sounds[name].play()

    def stop(self):
        if self.sounds and pg.mixer.get_init():
            for sound in self.sounds.values():
                sound.stop()
