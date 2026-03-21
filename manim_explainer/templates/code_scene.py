"""Example: Displaying and animating code in Manim Community Edition."""
from manim import *


class CodeExample(Scene):
    def construct(self):
        code = Code(
            code="""\
import asyncio

async def fetch(url):
    await asyncio.sleep(1)
    return f"Done: {url}"

async def main():
    results = await asyncio.gather(
        fetch("http://a.com"),
        fetch("http://b.com"),
    )
    print(results)
""",
            language="python",
            font_size=20,
            background="window",
        )
        self.play(Create(code))
        self.wait(2)

        # Highlight a specific line
        highlight = SurroundingRectangle(code.code[7], color=YELLOW)
        self.play(Create(highlight))
        self.wait(2)
        self.play(FadeOut(code), FadeOut(highlight))
