"""Example: Rendering LaTeX math in Manim CE."""
from manim import *


class MathExample(Scene):
    def construct(self):
        title = Text("Euler's Identity", font_size=36).to_edge(UP)
        formula = MathTex(r"e^{i\pi} + 1 = 0", font_size=48)
        explanation = Text(
            "Connects five fundamental constants",
            font_size=24,
        ).next_to(formula, DOWN, buff=0.5)

        self.play(Write(title))
        self.play(Write(formula))
        self.wait(1)
        self.play(FadeIn(explanation))
        self.wait(2)
