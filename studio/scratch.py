"""Scratch sandbox - the "simple Python file" workflow.

A throwaway single-file playground for trying ideas with live preview.
Not part of the template library (that's `templates/`).

Live preview:
  - Manim Sideview: open this file, click the Run code-lens above a Scene
    class, or just save (runOnSave is on). Edit construct(), save, repeat.
  - CLI:  uv run manim render -ql studio/scratch.py Scratch
"""
from manim import *
from elxanima import *


class Scratch(ElxScene):
    def construct(self):
        vs = VoltageSource("Vs", "5 V").orient_vertical(label_side=LEFT)
        vs.move_body_to([-2.0, 0, 0])
        r = Resistor("R1", "1 kΩ")
        r.move_body_to([0.5, 1.2, 0])
        gnd = Ground()
        gnd.shift(vs.a - gnd.a)

        top = Wire(vs.b, [-2.0, 1.2, 0], r.a)
        bot = Wire(r.b, [2.0, 1.2, 0], [2.0, -1.2, 0], vs.a)

        self.play(Create(vs), Create(r), Create(gnd))
        self.play(Create(top), Create(bot))
        self.wait(0.5)
