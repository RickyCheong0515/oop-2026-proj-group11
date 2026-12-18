"""Shared game settings; change these to tune the difficulty."""
WIDTH, HEIGHT = 960, 640
FPS = 60
PLAY_TOP = 86
BG = (7, 12, 28)
CYAN = (83, 231, 255)
WHITE = (226, 239, 252)
MUTED = (135, 159, 190)
ORANGE = (255, 171, 71)
RED = (255, 87, 121)

# Descent speed in logical pixels per second. Keep fast ships visible for 3s.
def basic_speed(wave):
    return min(80 + 6 * wave, 156)


def scout_speed(wave):
    return min(112 + 7 * wave, 198)

# Scale movement and firing together so slower attackers cannot fire extra salvos.
ARMED_PACE = .85

VERSION = "2.0.0"
