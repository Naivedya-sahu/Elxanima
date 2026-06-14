"""Diode I-V characteristic and circuit models.

Story: symbol + conduction direction -> exponential I-V curve draws ->
knee at 0.7 V marked -> curve morphs into the piecewise practical model ->
ON/OFF equivalent circuits appear.

Render:
    uv run manim render -ql scenes/diode/diode_iv_models.py DiodeIVModels
"""

import numpy as np

from manim import (
    DOWN, LEFT, RIGHT, UP,
    Axes, Create, DashedLine, FadeIn, FadeOut, ReplacementTransform, Text,
    VGroup, VMobject, Write,
)

from elxanima import Diode, ElxScene, VoltageSource, Wire, style
from elxanima.primitives.annotations import current_arrow


def iv_current(v):
    """Shockley-ish display curve: ~8 mA at 0.75 V, n*VT = 52 mV."""
    return 4.36e-6 * (np.exp(v / 0.052) - 1.0)


class DiodeIVModels(ElxScene):
    def construct(self):
        title = Text("The Diode - I-V Characteristic & Models",
                     color=style.LABEL).scale(style.TITLE_SCALE).to_edge(UP)
        self.play(Write(title))

        # ---- symbol + conduction direction ------------------------------
        d = Diode("D").move_body_to([-4.6, 1.9, 0])
        anode = Text("anode", color=style.GROUND_REF).scale(0.35)
        anode.next_to(d.a, DOWN, buff=0.15)
        cathode = Text("cathode", color=style.GROUND_REF).scale(0.35)
        cathode.next_to(d.b, DOWN, buff=0.15)
        conduct = current_arrow([-5.2, 2.55, 0], [-4.0, 2.55, 0], "iD")
        self.play(FadeIn(d), FadeIn(anode), FadeIn(cathode))
        self.play(FadeIn(conduct))

        rule = Text("Conducts only when vD ≥ 0.7 V (silicon)",
                    color=style.LABEL).scale(0.42)
        rule.next_to(d, DOWN, buff=0.9).shift(LEFT * 0.2)
        self.play(Write(rule))
        self.wait(0.5)

        # ---- I-V axes -----------------------------------------------------
        ax = Axes(x_range=[-2.0, 1.0, 1.0], y_range=[-2.0, 8.0, 2.0],
                  x_length=5.2, y_length=4.0, tips=False,
                  axis_config={"color": style.GROUND_REF, "stroke_width": 2,
                               "include_ticks": False})
        ax.move_to([2.8, 0.6, 0])
        x_lab = Text("vD (V)", color=style.GROUND_REF).scale(0.35)
        x_lab.next_to(ax.x_axis.get_end(), RIGHT, buff=0.12)
        y_lab = Text("iD (mA)", color=style.GROUND_REF).scale(0.35)
        y_lab.next_to(ax.y_axis.get_end(), UP, buff=0.12)
        self.play(Create(ax), FadeIn(x_lab), FadeIn(y_lab))

        exp_curve = ax.plot(iv_current, x_range=[-2.0, 0.755],
                            color=style.SIGNAL_A, stroke_width=3.5,
                            use_smoothing=False)
        self.play(Create(exp_curve), run_time=2.0)

        knee = DashedLine(ax.c2p(0.7, 0), ax.c2p(0.7, 8),
                          color=style.EMPHASIS, stroke_width=2)
        knee_lab = Text("≈ 0.7 V", color=style.EMPHASIS).scale(0.4)
        knee_lab.next_to(ax.c2p(0.7, 0), DOWN, buff=0.15)
        self.play(Create(knee), FadeIn(knee_lab))
        self.wait(0.8)

        # ---- morph to piecewise practical model --------------------------
        model_lab = Text("Practical model: OFF below 0.7 V, then vertical",
                         color=style.LABEL).scale(0.4)
        model_lab.next_to(ax, DOWN, buff=0.4)
        piecewise = VMobject(color=style.SIGNAL_B, stroke_width=3.5)
        piecewise.set_points_as_corners([
            ax.c2p(-2.0, 0), ax.c2p(0.7, 0), ax.c2p(0.7, 8)])
        off_lab = Text("OFF", color=style.GROUND_REF).scale(0.4)
        off_lab.move_to(ax.c2p(-0.8, 0.9))
        on_lab = Text("ON", color=style.DERIVED).scale(0.4)
        on_lab.move_to(ax.c2p(0.95, 5.0))
        self.play(ReplacementTransform(exp_curve.copy(), piecewise),
                  Write(model_lab))
        self.play(FadeIn(off_lab), FadeIn(on_lab))
        self.wait(0.8)

        # ---- equivalent circuits -----------------------------------------
        self.play(FadeOut(rule))
        fwd_head = Text("vD ≥ 0.7 V:", color=style.DERIVED).scale(0.4)
        fwd_d = Diode().scale(0.8)
        fwd_arrow = Text("→", color=style.LABEL).scale(0.5)
        fwd_model = VoltageSource(value="0.7 V").scale(0.8)
        fwd = VGroup(fwd_head, fwd_d, fwd_arrow, fwd_model)
        fwd.arrange(RIGHT, buff=0.3).move_to([-3.4, -0.6, 0])

        rev_head = Text("vD < 0.7 V:", color=style.GROUND_REF).scale(0.4)
        rev_d = Diode().scale(0.8)
        rev_arrow = Text("→", color=style.LABEL).scale(0.5)
        gap = VGroup(Wire([0, 0, 0], [0.45, 0, 0]),
                     Wire([0.75, 0, 0], [1.2, 0, 0]))
        gap_lab = Text("open", color=style.GROUND_REF).scale(0.35)
        gap_lab.next_to(gap, DOWN, buff=0.12)
        rev = VGroup(rev_head, rev_d, rev_arrow, VGroup(gap, gap_lab))
        rev.arrange(RIGHT, buff=0.3).move_to([-3.4, -2.0, 0])

        self.play(FadeIn(fwd))
        self.play(FadeIn(rev))
        self.wait(1.5)
