"""Frozen entry point with an isolated launch diagnostic."""
import os
import sys


def smoke_test():
    import tempfile
    from pathlib import Path
    os.environ.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    import pygame as pg
    from game import Game
    from collision import native
    from states import State
    with tempfile.TemporaryDirectory() as folder:
        game = Game(Path(folder) / "test.json")
        game.draw()
        game.start()
        game.auto = True
        for _ in range(60):
            game.frame(17, [])
        if game.state != State.PLAYING or not game.bullets or not game.enemy_manager.enemies:
            raise RuntimeError("Simulation failed")
        if "--native" in sys.argv:
            rect = pg.Rect(0, 0, 8, 8)
            if native is None or native([rect], [rect]) != [[0]]:
                raise RuntimeError("Native collision unavailable")
        pg.quit()


if __name__ == "__main__":
    if "--smoke-test" in sys.argv:
        smoke_test()
    else:
        import asyncio
        from game import Game
        asyncio.run(Game().run())
