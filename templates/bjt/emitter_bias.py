"""BJT emitter-stabilized bias - RE introduces negative feedback that
de-sensitizes the Q-point to β.

Render:
    uv run manim render -ql scenes/bjt/emitter_bias.py EmitterBias
"""

import numpy as np

from manim import (
    DOWN, LEFT, RIGHT, UP,
    Create, DashedVMobject, FadeIn, FadeOut, RoundedRectangle, Text, VGroup,
    Write,
)

from elxanima import (
    BJT, ElxScene, Ground, Node, Resistor, Wire, current_arrow, style,
)
from elxanima.grammar.ops import glow

VCC, RB, RC, RE, BETA = 20.0, 430.0, 2.0, 1.0, 50.0   # V, kΩ
IB = (VCC - 0.7) / (RB + (BETA + 1) * RE) * 1000.0    # µA -> 40.1
IC = BETA * IB / 1000.0                               # mA -> 2.0
VCE = VCC - IC * (RC + RE)                            # V  -> 14.0


class EmitterBias(ElxScene):
    def construct(self):
        title = Text("BJT Emitter-Stabilized Bias", color=style.LABEL)
        title.scale(style.TITLE_SCALE).to_edge(UP)
        self.play(Write(title))

        # ---- circuit ------------------------------------------------------------
        q1 = BJT("Q1").move_body_to([-3.0, -0.2, 0])
        rb = Resistor("RB", "430 kΩ").orient_vertical(label_side=LEFT)
        rb.move_body_to([-5.0, 1.4, 0])
        rc = Resistor("RC", "2 kΩ").orient_vertical(label_side=RIGHT)
        rc.move_body_to([-2.62, 1.4, 0])
        re = Resistor("RE", "1 kΩ").orient_vertical(label_side=RIGHT)
        re.move_body_to([-2.62, -1.8, 0])
        gnd = Ground()
        gnd.shift(np.array([-2.62, -2.9, 0]) - gnd.a)

        rail = Wire([-5.0, 2.4, 0], [-2.62, 2.4, 0])
        vcc_lab = Text("VCC = +20 V", color=style.SIGNAL_A).scale(0.42)
        vcc_lab.next_to(rail, UP, buff=0.12)
        w_rb_top = Wire([-5.0, 2.4, 0], rb.b)
        w_rb_base = Wire(rb.a, [-5.0, -0.2, 0], q1.b)
        w_rc = Wire([-2.62, 2.4, 0], rc.b, rc.a, q1.c)
        w_e = Wire(q1.e, re.b)
        w_gnd = Wire(re.a, [-2.62, -2.9, 0])
        nodes = VGroup(Node([-5.0, 2.4, 0]), Node([-2.62, 2.4, 0]))

        i_b = current_arrow([-4.5, 0.0, 0], [-3.9, 0.0, 0], "IB")
        i_e = current_arrow([-2.25, -0.75, 0], [-2.25, -1.25, 0], "IE",
                            label_dir=RIGHT)
        given = Text("β = 50,  VBE = 0.7 V", color=style.GROUND_REF).scale(0.4)
        given.move_to([-4.4, -3.3, 0])

        self.play(FadeIn(q1), FadeIn(rb), FadeIn(rc), FadeIn(re),
                  run_time=0.8)
        self.play(Create(rail), Write(vcc_lab), Create(w_rb_top),
                  Create(w_rb_base), Create(w_rc), Create(w_e),
                  Create(w_gnd), FadeIn(gnd), FadeIn(nodes), run_time=1.0)
        self.play(FadeIn(i_b), FadeIn(i_e), Write(given), run_time=0.6)

        # ---- KVL with RE in the loop ----------------------------------------------
        loop1 = DashedVMobject(
            RoundedRectangle(corner_radius=0.25, width=1.7, height=4.6)
            .move_to([-4.0, 0.0, 0]).set_stroke(style.EMPHASIS, 2.5),
            num_dashes=50)
        head = Text("KVL, base loop  (now contains RE):",
                    color=style.EMPHASIS).scale(0.42)

        t1 = Text("VCC", color=style.SIGNAL_A).scale(0.44)
        t2 = Text("− IB·RB", color=style.PASSIVE).scale(0.44)
        t3 = Text("− VBE", color=style.ACTIVE).scale(0.44)
        t4 = Text("− IE·RE", color=style.SIGNAL_B).scale(0.44)
        t5 = Text("= 0", color=style.LABEL).scale(0.44)
        kvl = VGroup(t1, t2, t3, t4, t5).arrange(RIGHT, buff=0.13)

        sub = Text("IE = (β + 1)·IB", color=style.LABEL).scale(0.44)
        eq_ib = Text("IB = (VCC − VBE) / (RB + (β+1)·RE)",
                     color=style.LABEL).scale(0.44)
        eq_ib_n = Text("IB = 19.3 / 481k = 40.1 µA",
                       color=style.LABEL).scale(0.44)
        eq_ic = Text("IC = β·IB = 2.0 mA", color=style.DERIVED).scale(0.44)
        eq_vce = Text("VCE = VCC − IC·(RC + RE) ≈ 14.0 V",
                      color=style.DERIVED).scale(0.44)

        col = VGroup(head, kvl, sub, eq_ib, eq_ib_n, eq_ic, eq_vce)
        col.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        col.move_to([3.2, 0.6, 0])

        self.play(Create(loop1), Write(head))
        self.play(FadeIn(t1), glow(vcc_lab))
        self.play(FadeIn(t2), glow(rb))
        self.play(FadeIn(t3), glow(q1))
        self.play(FadeIn(t4), glow(re))
        self.play(FadeIn(t5))
        self.play(Write(sub))
        self.play(Write(eq_ib))
        self.play(Write(eq_ib_n))
        self.play(Write(eq_ic))
        self.play(Write(eq_vce))
        self.play(FadeOut(loop1))
        self.wait(0.5)

        # ---- the feedback story -------------------------------------------------------
        story_head = Text("Why RE stabilizes:", color=style.EMPHASIS).scale(0.42)
        story = Text("β↑ → IE↑ → VE↑ → VBE↓ → IB↓  (self-correcting)",
                     color=style.LABEL).scale(0.42)
        punch = Text("(β+1)·RE term dilutes β sensitivity",
                     color=style.DERIVED).scale(0.42)
        story_col = VGroup(story_head, story, punch)
        story_col.arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        story_col.move_to([2.9, -2.5, 0])
        self.play(Write(story_head))
        self.play(Write(story), glow(re, q1))
        self.play(Write(punch))
        self.wait(1.5)
