# /// script
# dependencies = ["pygame-ce"]
# ///
"""Entry point for desktop Pygame and Pygbag browser builds."""
import asyncio
from game import Game


async def main():
    await Game().run()


if __name__ == '__main__':
    asyncio.run(main())
