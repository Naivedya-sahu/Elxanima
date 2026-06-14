"""Smoke test: semiconductor primitives.

Render:
    uv run manim render -ql scenes/semiconductor_gallery.py SemiconductorGallery
"""

from manim import DOWN, UP, FadeIn, Text, VGroup, Write

from elxanima import ACSource, BJT, Diode, ElxScene, Zener, style


class SemiconductorGallery(ElxScene):
    def construct(self):
        title = Text("ElxAnima - semiconductor primitives",
                     color=style.LABEL).scale(style.TITLE_SCALE).to_edge(UP)

        items = [
            Diode("D1", "1N4148"),
            Zener("DZ", "10 V"),
            ACSource("vin", "10 V pk"),
            BJT("Q1  (NPN)"),
            BJT("Q2  (PNP)", polarity="pnp"),
        ]
        grid = VGroup(*items).arrange_in_grid(rows=2, cols=3, buff=1.5)
        grid.shift(DOWN * 0.4)

        self.play(Write(title))
        for item in items:
            self.play(FadeIn(item), run_time=0.4)
        self.wait(1)
