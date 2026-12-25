"""The short "How it works" clip on the home page, drawn with Manim."""
from manim import *

PEN, EDGE, LINE, INK, DIM, CARD = "#0066d6", "#0a84ff", "#c9ccd6", "#1d1d1f", "#b4b7c2", "#ffffff"
config.background_color = "#f5f5f7"
FONT = "Segoe UI"


def label(text, size=26, color=INK):
    return Text(text, font=FONT, font_size=size, color=color)


class HowItWorks(Scene):
    def construct(self):
        # 1. A topic is typed
        box = RoundedRectangle(width=6.4, height=1.1, corner_radius=.18, color=EDGE, stroke_width=3)
        topic = label("Binary search", 38)
        topic.move_to(box).align_to(box, LEFT).shift(RIGHT * .4)
        self.play(Create(box), run_time=.5)
        self.play(AddTextLetterByLetter(topic, time_per_char=.05))
        typed = VGroup(box, topic)
        self.play(typed.animate.scale(.6).to_edge(LEFT, buff=.5), run_time=.6)

        # 2. Pages are found and read
        pages = VGroup()
        for _ in range(3):
            sheet = RoundedRectangle(width=1.9, height=1.75, corner_radius=.1, color=LINE, fill_color=CARD, fill_opacity=1)
            lines = VGroup(*[Line(ORIGIN, RIGHT * w, color=DIM, stroke_width=4) for w in (1.3, 1.45, .9, 1.2)])
            lines.arrange(DOWN, buff=.25, aligned_edge=LEFT).move_to(sheet)
            pages.add(VGroup(sheet, lines))
        pages.arrange(DOWN, buff=.3).move_to(LEFT * .1)
        wires = VGroup(*[CubicBezier(box.get_right(), box.get_right() + RIGHT * .7, p.get_left() + LEFT * .7, p.get_left(),
                                     color=LINE, stroke_width=3) for p in pages])
        self.play(LaggedStart(*[Create(w) for w in wires], lag_ratio=.15),
                  LaggedStart(*[FadeIn(p, shift=RIGHT * .4) for p in pages], lag_ratio=.15), run_time=.9)
        facts = [pages[0][1][1], pages[1][1][0], pages[2][1][3]]
        self.play(LaggedStart(*[f.animate.set_color(PEN) for f in facts], lag_ratio=.25), run_time=.8)

        # 3. Facts become a question
        card = RoundedRectangle(width=4.5, height=4.9, corner_radius=.15, color=EDGE, stroke_width=2,
                                fill_color=CARD, fill_opacity=1).to_edge(RIGHT, buff=.5)
        ask = VGroup(label("Binary search needs", 25), label("a list that is", 25)).arrange(DOWN, aligned_edge=LEFT, buff=.12)
        ask.move_to(card.get_top() + DOWN * .85).align_to(card, LEFT).shift(RIGHT * .4)
        rows = VGroup(*[VGroup(Circle(.17, color=EDGE, stroke_width=3), label(t, 25)).arrange(RIGHT, buff=.25)
                        for t in ("empty", "sorted", "linked", "circular")])
        rows.arrange(DOWN, buff=.36, aligned_edge=LEFT).next_to(ask, DOWN, buff=.5, aligned_edge=LEFT)
        self.play(FadeIn(card), run_time=.3)
        self.play(*[FadeTransform(f.copy(), a) for f, a in zip(facts, (ask[0], ask[1], rows[0]))], run_time=.8)
        self.play(LaggedStart(*[FadeIn(r, shift=UP * .15) for r in rows[1:]], lag_ratio=.15), run_time=.5)

        # 4. You mark the right bubble
        dot = Dot(rows[1][0].get_center(), radius=.13, color=PEN)
        self.play(GrowFromCenter(dot), rows[1][1].animate.set_color(PEN), Flash(dot, color=PEN, line_length=.15, flash_radius=.3), run_time=.6)
        self.wait(1.8)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=.5)
