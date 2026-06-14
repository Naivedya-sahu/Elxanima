"""BJT collector-feedback bias - RB taps the collector instead of VCC,
closing a negative feedback loop that holds the Q-point steady.

Render:
    uv run manim render -ql scenes/bjt/collector_feedback.py CollectorFeedback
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

VCC, RB, RC, RE, BETA = 10.0, 250.0, 4.7, 1.2, 90.0   # V, kΩ
IB = (VCC - 0.7) / (RB + BETA * (RC + RE)) * 1000.0   # µA -> 11.9
IC = BETA * IB / 1000.0                               # mA -> 1.07
VCE = VCC - IC * (RC + RE)                            # V  -> 3.7


class CollectorFeedback(ElxScene):
    def construct(self):
        title = Text("BJT Collector-Feedback Bias", color=style.LABEL)
        title.scale(style.TITLE_SCALE).to_edge(UP)
        self.play(Write(title))

        # ---- circuit ---------------------------------------------------------------
        q1 = BJT("Q1").move_body_to([-2.8, -0.8, 0])
        rc = Resistor("RC", "4.7 kΩ").orient_vertical(label_side=RIGHT)
        rc.move_body_to([-2.42, 1.5, 0])
        rb = Resistor("RB", "250 kΩ").move_body_to([-4.1, -0.8, 0])
        re = Resistor("RE", "1.2 kΩ").orient_vertical(label_side=RIGHT)
        re.move_body_to([-2.42, -2.4, 0])
        gnd = Ground()
        gnd.shift(np.array([-2.42, -3.5, 0]) - gnd.a)

        rail = Wire([-3.4, 2.4, 0], [-2.42, 2.4, 0])
        vcc_lab = Text("VCC = +10 V", color=style.SIGNAL_A).scale(0.42)
        vcc_lab.next_to(rail, UP, buff=0.12)
        f_node = np.array([-2.42, 0.3, 0])
        w_rc = Wire([-2.42, 2.4, 0], rc.b)
        w_rc_c = Wire(rc.a, q1.c)
        w_fb = Wire(f_node, [-5.0, 0.3, 0], [-5.0, -0.8, 0], rb.a)
        w_rb_b = Wire(rb.b, q1.b)
        w_e = Wire(q1.e, re.b)
        w_gnd = Wire(re.a, [-2.42, -3.5, 0])
        n_f = Node(f_node)

        i_b = current_arrow([-4.85, -0.45, 0], [-4.85, -0.7, 0], "IB",
                            label_dir=LEFT)
        fb_lab = Text("feedback path", color=style.SIGNAL_B).scale(0.36)
        fb_lab.move_to([-4.15, 0.55, 0])
        given = Text("β = 90,  VBE = 0.7 V", color=style.GROUND_REF).scale(0.4)
        given.move_to([-4.4, -3.8, 0])

        self.play(FadeIn(q1), FadeIn(rc), FadeIn(rb), FadeIn(re),
                  run_time=0.8)
        self.play(Create(rail), Write(vcc_lab), Create(w_rc), Create(w_rc_c),
                  Create(w_fb), Create(w_rb_b), Create(w_e), Create(w_gnd),
                  FadeIn(gnd), FadeIn(n_f), run_time=1.2)
        self.play(FadeIn(i_b), Write(fb_lab), glow(rb), Write(given),
                  run_time=0.8)

        note = Text("RB returns to the collector, not VCC",
                    color=style.EMPHASIS).scale(0.42)
        note.move_to([3.2, 2.4, 0])
        self.play(Write(note))

        # ---- KVL through the feedback path ----------------------------------------------
        loop = DashedVMobject(
            RoundedRectangle(corner_radius=0.25, width=2.6, height=4.4)
            .move_to([-3.9, -0.7, 0]).set_stroke(style.EMPHASIS, 2.5),
            num_dashes=55)
        head = Text("KVL: VCC → RC → RB → VBE → RE:",
                    color=style.EMPHASIS).scale(0.42)

        t1 = Text("VCC", color=style.SIGNAL_A).scale(0.44)
        t2 = Text("− IC'·RC", color=style.PASSIVE).scale(0.44)
        t3 = Text("− IB·RB", color=style.PASSIVE).scale(0.44)
        t4 = Text("− VBE", color=style.ACTIVE).scale(0.44)
        t5 = Text("− IE·RE = 0", color=style.SIGNAL_B).scale(0.44)
        kvl = VGroup(t1, t2, t3, t4, t5).arrange(RIGHT, buff=0.12)

        approx = Text("IC' = IC + IB ≈ IC = β·IB", color=style.LABEL).scale(0.44)
        eq_ib = Text("IB = (VCC − VBE) / (RB + β(RC + RE))",
                     color=style.LABEL).scale(0.44)
        eq_ib_n = Text("IB = 9.3 / 781k = 11.9 µA",
                       color=style.LABEL).scale(0.44)
        eq_ic = Text("IC ≈ 1.07 mA", color=style.DERIVED).scale(0.44)
        eq_vce = Text("VCE = VCC − IC·(RC+RE) ≈ 3.7 V",
                      color=style.DERIVED).scale(0.44)

        col = VGroup(head, kvl, approx, eq_ib, eq_ib_n, eq_ic, eq_vce)
        col.arrange(DOWN, aligned_edge=LEFT, buff=0.28)
        col.move_to([3.2, 0.2, 0])

        self.play(Create(loop), Write(head))
        self.play(FadeIn(t1), glow(vcc_lab))
        self.play(FadeIn(t2), glow(rc))
        self.play(FadeIn(t3), glow(rb))
        self.play(FadeIn(t4), glow(q1))
        self.play(FadeIn(t5), glow(re))
        self.play(Write(approx))
        self.play(Write(eq_ib))
        self.play(Write(eq_ib_n))
        self.play(Write(eq_ic))
        self.play(Write(eq_vce))
        self.play(FadeOut(loop))
        self.wait(0.5)

        # ---- feedback story ----------------------------------------------------------------
        story = Text("IC↑ → VC↓ → less voltage across RB → IB↓ → IC corrected",
                     color=style.LABEL).scale(0.4)
        punch = Text("β(RC+RE) term swamps RB → stable Q",
                     color=style.DERIVED).scale(0.42)
        story_col = VGroup(story, punch).arrange(DOWN, aligned_edge=LEFT,
                                                 buff=0.25)
        story_col.move_to([2.9, -2.6, 0])
        self.play(Write(story), glow(rb, rc))
        self.play(Write(punch))
        self.wait(1.5)
