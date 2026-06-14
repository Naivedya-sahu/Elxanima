"""Smoke test: every component primitive rendered in a grid.

Render:
    uv run manim render -ql scenes/component_gallery.py ComponentGallery
"""

from manim import DOWN, UP, FadeIn, Text, VGroup, Write

from elxanima import (
    Capacitor, CurrentSource, ElxScene, Ground, Inductor, Resistor,
    VoltageSource, style,
)


class ComponentGallery(ElxScene):
    def construct(self):
        title = Text("ElxAnima - component primitives v0",
                     color=style.LABEL).scale(style.TITLE_SCALE).to_edge(UP)

        items = [
            Resistor("R1", "10 kΩ"),
            Capacitor("C1", "100 nF"),
            Inductor("L1", "1 mH"),
            VoltageSource("Vs", "5 V"),
            CurrentSource("Is", "1 mA"),
            Ground(),
        ]
        grid = VGroup(*items).arrange_in_grid(rows=2, cols=3, buff=1.4)
        grid.shift(DOWN * 0.4)

        self.play(Write(title))
        for item in items:
            self.play(FadeIn(item), run_time=0.45)
        self.wait(1.5)
