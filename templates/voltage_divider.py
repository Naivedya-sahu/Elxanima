"""Voltage divider walkthrough - first full grammar test.

Story: draw circuit -> current flows -> Ohm's law builds term by term,
synchronized with component glow -> series_combine merges R1 + R2 into Req.

Layout follows spec section 6.3: circuit on the left half, equations on
the right half.

Render:
    uv run manim render -ql scenes/voltage_divider.py VoltageDividerOhm
"""

import numpy as np

from manim import (
    DOWN, LEFT, RIGHT, UP,
    Create, FadeIn, FadeOut, Indicate, ReplacementTransform, Text, VGroup,
    Write,
)

from elxanima import (
    CurrentFlow, ElxScene, Ground, Node, Resistor, VoltageSource, Wire, style,
)
from elxanima.grammar.ops import glow


class VoltageDividerOhm(ElxScene):
    def construct(self):
        title = Text("Voltage Divider - Ohm's Law",
                     color=style.LABEL).scale(style.TITLE_SCALE).to_edge(UP)
        self.play(Write(title))

        # ---- circuit, left half ------------------------------------------
        TL = np.array([-5.0, 1.6, 0.0])
        TR = np.array([-1.0, 1.6, 0.0])
        BR = np.array([-1.0, -1.6, 0.0])
        BL = np.array([-5.0, -1.6, 0.0])

        vs = VoltageSource("Vs", "9 V").orient_vertical(label_side=LEFT)
        vs.move_body_to([-5.0, 0.0, 0.0])
        r1 = Resistor("R1", "6 kΩ").move_body_to([-3.4, 1.6, 0.0])
        r2 = Resistor("R2", "3 kΩ").orient_vertical(label_side=RIGHT)
        r2.move_body_to([-1.0, 0.0, 0.0])
        gnd = Ground()
        gnd.shift((BL + BR) / 2 - gnd.a)

        w_top_left = Wire(vs.b, TL, r1.a)
        w_top_right = Wire(r1.b, TR, r2.b)
        w_bottom = Wire(r2.a, BR, BL, vs.a)
        vout_dot = Node(TR)
        vout_label = Text("Vout", color=style.SIGNAL_B).scale(style.LABEL_SCALE)
        vout_label.next_to(TR, UP + RIGHT, buff=0.08)

        self.play(FadeIn(vs), FadeIn(r1), FadeIn(r2), run_time=0.8)
        self.play(Create(w_top_left), Create(w_top_right), Create(w_bottom),
                  FadeIn(gnd), run_time=0.9)
        self.play(FadeIn(vout_dot), Write(vout_label), run_time=0.5)

        # ---- current starts flowing --------------------------------------
        loop = Wire(vs.b, TL, TR, BR, BL, vs.a, vs.b)
        loop.set_stroke(opacity=0)
        flow = CurrentFlow(loop, n_dots=10, period=4.0)
        self.play(FadeIn(flow), run_time=0.6)

        # ---- equations, right half, synced to component glow -------------
        eq_law = Text("Ohm's Law:  V = I · R", color=style.LABEL)
        eq_i = Text("I = Vs / (R1 + R2)", color=style.LABEL,
                    t2c={"Vs": style.SIGNAL_A,
                         "R1": style.PASSIVE, "R2": style.PASSIVE})
        eq_in = Text("I = 9 V / 9 kΩ = 1 mA", color=style.LABEL,
                     t2c={"1 mA": style.SIGNAL_A})
        eq_vout = Text("Vout = I · R2 = 3 V", color=style.LABEL,
                       t2c={"Vout": style.SIGNAL_B, "R2": style.PASSIVE,
                            "3 V": style.DERIVED})
        eqs = VGroup(eq_law, eq_i, eq_in, eq_vout)
        for eq in eqs:
            eq.scale(style.EQ_SCALE)
        eqs.arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        eqs.move_to([3.0, 0.8, 0.0])

        self.play(Write(eq_law))
        self.wait(0.4)
        self.play(FadeIn(eq_i, shift=UP * 0.2), glow(r1, r2))
        self.play(FadeIn(eq_in, shift=UP * 0.2), glow(vs))
        self.play(FadeIn(eq_vout, shift=UP * 0.2), glow(r2))
        self.wait(1.2)

        # ---- grammar op: series_combine(R1, R2) --------------------------
        step = Text("series_combine(R1, R2)",
                    color=style.EMPHASIS).scale(0.42)
        step.next_to(eqs, DOWN, buff=0.7, aligned_edge=LEFT)
        flow.clear_updaters()
        self.play(FadeOut(flow), FadeIn(step), run_time=0.7)

        req = Resistor("Req", "9 kΩ").orient_vertical(label_side=RIGHT)
        req.move_body_to([-1.0, 0.0, 0.0])
        req.value_text.set_color(style.DERIVED)
        w_top_new = Wire(vs.b, TL, TR, req.b)

        self.play(glow(r1, r2))
        self.play(
            ReplacementTransform(VGroup(r1, r2), req),
            ReplacementTransform(VGroup(w_top_left, w_top_right), w_top_new),
            FadeOut(vout_dot), FadeOut(vout_label),
            run_time=1.2,
        )

        eq_req = Text("Req = R1 + R2 = 9 kΩ", color=style.LABEL,
                      t2c={"9 kΩ": style.DERIVED}).scale(style.EQ_SCALE)
        eq_req.next_to(step, DOWN, buff=0.35, aligned_edge=LEFT)
        self.play(Write(eq_req), Indicate(req, color=style.DERIVED))
        self.wait(1.5)
