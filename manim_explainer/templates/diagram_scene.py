"""Example: Drawing diagrams with boxes and arrows in Manim CE."""
from manim import *


class DiagramExample(Scene):
    def construct(self):
        box1 = Rectangle(width=3, height=1, color=BLUE).shift(LEFT * 3)
        label1 = Text("Input", font_size=24).move_to(box1)

        box2 = Rectangle(width=3, height=1, color=GREEN).shift(RIGHT * 3)
        label2 = Text("Output", font_size=24).move_to(box2)

        arrow = Arrow(box1.get_right(), box2.get_left(), color=WHITE)
        arrow_label = Text("process", font_size=18).next_to(arrow, UP, buff=0.2)

        self.play(Create(box1), Write(label1))
        self.play(GrowArrow(arrow), Write(arrow_label))
        self.play(Create(box2), Write(label2))
        self.wait(2)
