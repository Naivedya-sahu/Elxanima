"""BJT fixed-bias configuration - full DC analysis.

Story: draw circuit -> base KVL loop highlighted, equation builds term by
term synced with component glow -> solve IB -> IC = β·IB -> collector KVL
-> VCE -> load line + Q-point.

Render:
    uv run manim render -ql scenes/bjt/fixed_bias.py FixedBias
"""

import numpy as np

from manim import (
    DOWN, LEFT, RIGHT, UP,
    Axes, Create, DashedLine, DashedVMobject, Dot, FadeIn, FadeOut,
    Indicate, RoundedRectangle, Text, VGroup, Write,
)

from elxanima import (
    BJT, ElxScene, Ground, Node, Resistor, Wire, current_arrow, node_label,
    style,
)
from elxanima.grammar.ops import glow

VCC, RB, RC, BETA = 12.0, 470.0, 2.2, 100.0   # V, kΩ, kΩ
IB = (VCC - 0.7) / RB * 1000.0                # µA  -> 24.04
IC = BETA * IB / 1000.0                       # mA  -> 2.40
VCE = VCC - IC * RC                           # V   -> 6.71
ISAT = VCC / RC                               # mA  -> 5.45


class FixedBias(ElxScene):
    def construct(self):
        title = Text("BJT Fixed Bias", color=style.LABEL)
        title.scale(style.TITLE_SCALE).to_edge(UP)
        self.play(Write(title))

        # ---- circuit, left half ------------------------------------------------
        q1 = BJT("Q1").move_body_to([-3.0, -0.6, 0])
        rb = Resistor("RB", "470 kΩ").orient_vertical(label_side=LEFT)
        rb.move_body_to([-5.0, 1.1, 0])
        rc = Resistor("RC", "2.2 kΩ").orient_vertical(label_side=RIGHT)
        rc.move_body_to([-2.62, 1.1, 0])
        gnd = Ground()
        gnd.shift(np.array([-2.62, -1.7, 0]) - gnd.a)

        rail = Wire([-5.0, 2.2, 0], [-2.62, 2.2, 0])
        vcc_lab = Text("VCC = +12 V", color=style.SIGNAL_A).scale(0.42)
        vcc_lab.next_to(rail, UP, buff=0.12)
        w_rb_top = Wire([-5.0, 2.2, 0], rb.b)
        w_rb_base = Wire(rb.a, [-5.0, -0.6, 0], q1.b)
        w_rc_top = Wire([-2.62, 2.2, 0], rc.b)
        w_rc_c = Wire(rc.a, q1.c)
        w_e = Wire(q1.e, [-2.62, -1.7, 0])
        nodes = VGroup(Node([-5.0, 2.2, 0]), Node([-2.62, 2.2, 0]))

        i_b = current_arrow([-4.5, -0.4, 0], [-3.9, -0.4, 0], "IB")
        i_c = current_arrow([-2.25, 0.7, 0], [-2.25, 0.1, 0], "IC",
                            label_dir=RIGHT)
        given = Text("β = 100,  VBE = 0.7 V", color=style.GROUND_REF).scale(0.4)
        given.move_to([-3.8, -2.6, 0])

        self.play(FadeIn(q1), FadeIn(rb), FadeIn(rc), run_time=0.8)
        self.play(Create(rail), Write(vcc_lab), Create(w_rb_top),
                  Create(w_rb_base), Create(w_rc_top), Create(w_rc_c),
                  Create(w_e), FadeIn(gnd), FadeIn(nodes), run_time=1.0)
        self.play(FadeIn(i_b), FadeIn(i_c), Write(given), run_time=0.6)

        # ---- base loop KVL, term by term ----------------------------------------
        loop1 = DashedVMobject(
            RoundedRectangle(corner_radius=0.25, width=1.7, height=2.9)
            .move_to([-4.0, 0.4, 0]).set_stroke(style.EMPHASIS, 2.5),
            num_dashes=40)
        kvl1_head = Text("KVL, base loop:", color=style.EMPHASIS).scale(0.42)

        t1 = Text("VCC", color=style.SIGNAL_A).scale(0.46)
        t2 = Text("− IB·RB", color=style.PASSIVE).scale(0.46)
        t3 = Text("− VBE", color=style.ACTIVE).scale(0.46)
        t4 = Text("= 0", color=style.LABEL).scale(0.46)
        kvl1 = VGroup(t1, t2, t3, t4).arrange(RIGHT, buff=0.15)

        eq_ib = Text("IB = (VCC − VBE) / RB", color=style.LABEL).scale(0.46)
        eq_ib_n = Text("IB = 11.3 V / 470 kΩ = 24 µA",
                       color=style.LABEL).scale(0.46)
        eq_ic = Text("IC = β·IB = 2.4 mA", color=style.DERIVED).scale(0.46)
        kvl2_head = Text("KVL, collector loop:", color=style.EMPHASIS).scale(0.42)
        eq_vce = Text("VCE = VCC − IC·RC", color=style.LABEL).scale(0.46)
        eq_vce_n = Text("VCE = 12 − 5.3 = 6.7 V", color=style.DERIVED).scale(0.46)

        col = VGroup(kvl1_head, kvl1, eq_ib, eq_ib_n, eq_ic,
                     kvl2_head, eq_vce, eq_vce_n)
        col.arrange(DOWN, aligned_edge=LEFT, buff=0.32)
        col.move_to([3.3, 0.0, 0])

        self.play(Create(loop1), Write(kvl1_head))
        self.play(FadeIn(t1), glow(vcc_lab))
        self.play(FadeIn(t2), glow(rb))
        self.play(FadeIn(t3), glow(q1))
        self.play(FadeIn(t4))
        self.play(Write(eq_ib))
        self.play(Write(eq_ib_n))
        self.play(FadeOut(loop1))
        self.play(Write(eq_ic), glow(i_c))

        # ---- collector loop ---------------------------------------------------------
        loop2 = DashedVMobject(
            RoundedRectangle(corner_radius=0.25, width=1.3, height=3.3)
            .move_to([-2.0, 0.25, 0]).set_stroke(style.EMPHASIS, 2.5),
            num_dashes=40)
        self.play(Create(loop2), Write(kvl2_head))
        self.play(Write(eq_vce), glow(rc, q1))
        self.play(Write(eq_vce_n))
        self.play(FadeOut(loop2))
        self.wait(0.8)

        # ---- load line + Q-point ------------------------------------------------------
        self.play(FadeOut(kvl1_head), FadeOut(kvl1), FadeOut(eq_ib),
                  FadeOut(eq_ib_n), FadeOut(kvl2_head), FadeOut(eq_vce),
                  eq_ic.animate.move_to([2.4, 2.4, 0], aligned_edge=LEFT),
                  eq_vce_n.animate.move_to([2.4, 1.9, 0], aligned_edge=LEFT))

        ax = Axes(x_range=[0, 13, 13], y_range=[0, 6, 6],
                  x_length=4.4, y_length=2.9, tips=False,
                  axis_config={"color": style.GROUND_REF, "stroke_width": 2,
                               "include_ticks": False})
        ax.move_to([3.6, -0.9, 0])
        x_lab = Text("VCE (V)", color=style.GROUND_REF).scale(0.32)
        x_lab.next_to(ax.x_axis.get_end(), DOWN, buff=0.1)
        y_lab = Text("IC (mA)", color=style.GROUND_REF).scale(0.32)
        y_lab.next_to(ax.y_axis.get_end(), UP, buff=0.1)

        load_line = Wire(ax.c2p(0, ISAT), ax.c2p(VCC, 0),
                         color=style.SIGNAL_A)
        q_dot = Dot(ax.c2p(VCE, IC), radius=0.07, color=style.DERIVED)
        q_lab = Text("Q (6.7 V, 2.4 mA)", color=style.DERIVED).scale(0.36)
        q_lab.next_to(q_dot, UP + RIGHT, buff=0.1)
        proj_v = DashedLine(ax.c2p(VCE, 0), ax.c2p(VCE, IC),
                            color=style.GROUND_REF, stroke_width=1.5)
        proj_i = DashedLine(ax.c2p(0, IC), ax.c2p(VCE, IC),
                            color=style.GROUND_REF, stroke_width=1.5)

        self.play(Create(ax), FadeIn(x_lab), FadeIn(y_lab))
        self.play(Create(load_line))
        self.play(Create(proj_v), Create(proj_i), FadeIn(q_dot),
                  Write(q_lab))
        self.play(Indicate(q_dot, color=style.EMPHASIS, scale_factor=1.6))

        warn = Text("Q depends directly on β → drifts with temperature",
                    color=style.SIGNAL_B).scale(0.4)
        warn.move_to([3.4, -2.9, 0])
        self.play(Write(warn))
        self.wait(1.5)
