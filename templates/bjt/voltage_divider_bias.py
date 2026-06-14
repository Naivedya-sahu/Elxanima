"""BJT voltage-divider bias - the standard. R1/R2 collapse into their
Thevenin equivalent on screen (spec op: thevenin_reduce), then the loop
solves and the β-independence punchline lands with the load line.

Render:
    uv run manim render -ql scenes/bjt/voltage_divider_bias.py VoltageDividerBias
"""

import numpy as np

from manim import (
    DOWN, LEFT, RIGHT, UP,
    Axes, Create, DashedLine, Dot, FadeIn, FadeOut, Indicate,
    ReplacementTransform, Text, VGroup, Write,
)

from elxanima import (
    BJT, ElxScene, Ground, Node, Resistor, VoltageSource, Wire, style,
)
from elxanima.grammar.ops import glow

VCC, R1, R2, RC, RE, BETA = 22.0, 39.0, 3.9, 10.0, 1.5, 100.0   # V, kΩ
VTH = VCC * R2 / (R1 + R2)                    # 2.0 V
RTH = R1 * R2 / (R1 + R2)                     # 3.55 kΩ
IB = (VTH - 0.7) / (RTH + (BETA + 1) * RE)    # mA -> 0.00837
IC = BETA * IB                                # mA -> 0.84
VCE = VCC - IC * (RC + RE)                    # V  -> 12.4
ISAT = VCC / (RC + RE)                        # mA -> 1.91


class VoltageDividerBias(ElxScene):
    def construct(self):
        title = Text("BJT Voltage-Divider Bias", color=style.LABEL)
        title.scale(style.TITLE_SCALE).to_edge(UP)
        self.play(Write(title))

        # ---- circuit ---------------------------------------------------------------
        q1 = BJT("Q1").move_body_to([-2.8, -0.4, 0])
        r1 = Resistor("R1", "39 kΩ").orient_vertical(label_side=LEFT)
        r1.move_body_to([-4.6, 1.0, 0])
        r2 = Resistor("R2", "3.9 kΩ").orient_vertical(label_side=LEFT)
        r2.move_body_to([-4.6, -1.4, 0])
        rc = Resistor("RC", "10 kΩ").orient_vertical(label_side=RIGHT)
        rc.move_body_to([-2.42, 1.2, 0])
        re = Resistor("RE", "1.5 kΩ").orient_vertical(label_side=RIGHT)
        re.move_body_to([-2.42, -2.0, 0])
        gnd_e = Ground()
        gnd_e.shift(np.array([-2.42, -3.1, 0]) - gnd_e.a)
        gnd_2 = Ground()
        gnd_2.shift(np.array([-4.6, -2.5, 0]) - gnd_2.a)

        rail = Wire([-4.6, 2.1, 0], [-2.42, 2.1, 0])
        vcc_lab = Text("VCC = +22 V", color=style.SIGNAL_A).scale(0.42)
        vcc_lab.next_to(rail, UP, buff=0.12)
        w_r1 = Wire([-4.6, 2.1, 0], r1.b)
        w_base = Wire([-4.6, -0.4, 0], q1.b)
        w_r1_n = Wire(r1.a, [-4.6, -0.4, 0])
        w_r2_n = Wire([-4.6, -0.4, 0], r2.b)
        w_r2_g = Wire(r2.a, [-4.6, -2.5, 0])
        w_rc = Wire([-2.42, 2.1, 0], rc.b)
        w_e = Wire(q1.e, re.b)
        w_re_g = Wire(re.a, [-2.42, -3.1, 0])
        n_base = Node([-4.6, -0.4, 0])
        n_rail = Node([-2.42, 2.1, 0])

        self.play(FadeIn(q1), FadeIn(r1), FadeIn(r2), FadeIn(rc),
                  FadeIn(re), run_time=0.8)
        self.play(Create(rail), Write(vcc_lab), Create(w_r1), Create(w_r1_n),
                  Create(w_base), Create(w_r2_n), Create(w_r2_g),
                  Create(w_rc), Create(w_e), Create(w_re_g),
                  FadeIn(gnd_e), FadeIn(gnd_2), FadeIn(n_base),
                  FadeIn(n_rail), run_time=1.2)

        given = Text("β = 100,  VBE = 0.7 V", color=style.GROUND_REF).scale(0.4)
        given.move_to([-4.4, -3.5, 0])
        self.play(Write(given))

        # ---- thevenin_reduce(R1, R2) -------------------------------------------------
        step = Text("thevenin_reduce(R1, R2)", color=style.EMPHASIS).scale(0.42)
        step.move_to([3.2, 2.4, 0])
        eq_vth = Text("VTH = VCC·R2/(R1+R2) = 2.0 V",
                      color=style.LABEL).scale(0.44)
        eq_rth = Text("RTH = R1‖R2 = 3.55 kΩ", color=style.LABEL).scale(0.44)
        th_col = VGroup(eq_vth, eq_rth).arrange(DOWN, aligned_edge=LEFT,
                                                buff=0.28)
        th_col.move_to([3.2, 1.5, 0])

        self.play(Write(step), glow(r1, r2))
        self.play(Write(eq_vth))
        self.play(Write(eq_rth))

        vth = VoltageSource("VTH", "2 V").orient_vertical(label_side=LEFT)
        vth.move_body_to([-5.6, -1.3, 0])
        rth = Resistor("RTH", "3.55 kΩ").move_body_to([-4.5, -0.4, 0])
        gnd_th = Ground()
        gnd_th.shift(np.array([-5.6, -2.4, 0]) - gnd_th.a)
        w_vth = Wire(vth.b, [-5.6, -0.4, 0], rth.a)
        w_vth_g = Wire(vth.a, [-5.6, -2.4, 0])
        new_left = VGroup(vth, rth, gnd_th, w_vth, w_vth_g)

        old_left = VGroup(r1, r2, w_r1, w_r1_n, w_r2_n, w_r2_g, gnd_2)
        rail_short = Wire([-3.4, 2.1, 0], [-2.42, 2.1, 0])
        self.play(
            ReplacementTransform(old_left, new_left),
            ReplacementTransform(rail, rail_short),
            vcc_lab.animate.next_to(rail_short, UP, buff=0.12),
            run_time=1.4,
        )
        self.wait(0.5)

        # ---- solve the loop ------------------------------------------------------------
        eq_ib = Text("IB = (VTH − VBE) / (RTH + (β+1)·RE)",
                     color=style.LABEL).scale(0.44)
        eq_ib_n = Text("IB = 1.3 / 155k = 8.4 µA", color=style.LABEL).scale(0.44)
        eq_ic = Text("IC = β·IB ≈ 0.84 mA", color=style.DERIVED).scale(0.44)
        eq_vce = Text("VCE = VCC − IC·(RC+RE) ≈ 12.4 V",
                      color=style.DERIVED).scale(0.44)
        solve_col = VGroup(eq_ib, eq_ib_n, eq_ic, eq_vce)
        solve_col.arrange(DOWN, aligned_edge=LEFT, buff=0.28)
        solve_col.move_to([3.2, -0.1, 0])

        self.play(Write(eq_ib), glow(vth, rth, re))
        self.play(Write(eq_ib_n))
        self.play(Write(eq_ic))
        self.play(Write(eq_vce))

        punch = Text("β·RE ≫ RTH  →  Q-point nearly β-independent",
                     color=style.DERIVED).scale(0.42)
        punch.move_to([3.2, -1.6, 0])
        self.play(Write(punch))
        self.wait(0.8)

        # ---- load line: clear the derivation, keep the results --------------------------
        self.play(
            FadeOut(step), FadeOut(th_col), FadeOut(eq_ib), FadeOut(eq_ib_n),
            eq_ic.animate.move_to([1.2, 2.4, 0], aligned_edge=LEFT),
            eq_vce.animate.move_to([1.2, 1.95, 0], aligned_edge=LEFT),
            punch.animate.move_to([1.2, 1.5, 0], aligned_edge=LEFT),
        )
        ax = Axes(x_range=[0, 24, 24], y_range=[0, 2.2, 2.2],
                  x_length=4.4, y_length=2.6, tips=False,
                  axis_config={"color": style.GROUND_REF, "stroke_width": 2,
                               "include_ticks": False})
        ax.move_to([3.4, -1.0, 0])
        x_lab = Text("VCE", color=style.GROUND_REF).scale(0.3)
        x_lab.next_to(ax.x_axis.get_end(), DOWN, buff=0.08)
        y_lab = Text("IC", color=style.GROUND_REF).scale(0.3)
        y_lab.next_to(ax.y_axis.get_end(), UP, buff=0.08)
        load_line = Wire(ax.c2p(0, ISAT), ax.c2p(VCC, 0),
                         color=style.SIGNAL_A)
        q_dot = Dot(ax.c2p(VCE, IC), radius=0.06, color=style.DERIVED)
        q_lab = Text("Q", color=style.DERIVED).scale(0.38)
        q_lab.next_to(q_dot, UP, buff=0.08)

        self.play(Create(ax), FadeIn(x_lab), FadeIn(y_lab),
                  Create(load_line))
        self.play(FadeIn(q_dot), Write(q_lab),
                  Indicate(q_dot, color=style.EMPHASIS, scale_factor=1.6))
        self.wait(1.5)
