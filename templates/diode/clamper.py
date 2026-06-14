"""Negative clamper - the capacitor charges to Vm − 0.7 on the first
positive peak, then rides in series with the input: the whole waveform
shifts down so positive peaks sit at +0.7 V.

Render:
    uv run manim render -ql scenes/diode/clamper.py NegativeClamper
"""

import numpy as np

from manim import (
    DOWN, LEFT, RIGHT, UP,
    Create, DashedLine, FadeIn, Text, ValueTracker, VGroup, Write,
    always_redraw, linear,
)

from elxanima import (
    ACSource, Capacitor, Diode, ElxScene, Ground, Node, Resistor, Sweep,
    Wire, signal_axes, style,
)

VM = 10.0
VK = 0.7
VC = VM - VK     # steady capacitor voltage


def vin_f(t):
    return VM * np.sin(2 * np.pi * t)


def vc_f(t):
    """Capacitor charges over the first quarter cycle, then holds."""
    return VC * np.sin(2 * np.pi * t) if t < 0.25 else VC


def vout_f(t):
    return vin_f(t) - vc_f(t)


class NegativeClamper(ElxScene):
    def construct(self):
        title = Text("Negative Clamper  (DC shifter)", color=style.LABEL)
        title.scale(style.TITLE_SCALE).to_edge(UP)
        self.play(Write(title))

        # ---- circuit -----------------------------------------------------------
        src = ACSource("vin", "10 V pk").orient_vertical(label_side=LEFT)
        src.move_body_to([-2.8, 1.5, 0])
        c1 = Capacitor("C").move_body_to([-1.5, 2.3, 0])
        d1 = Diode("D").orient_vertical(label_side=LEFT, up=False)
        d1.move_body_to([0.6, 1.6, 0])
        rl = Resistor("RL").orient_vertical(label_side=RIGHT)
        rl.move_body_to([2.2, 1.4, 0])
        gnd = Ground()
        gnd.shift(np.array([-1.2, 0.4, 0]) - gnd.a)

        w_in = Wire(src.b, c1.a)
        w_rail = Wire(c1.b, [0.0, 2.3, 0], [2.2, 2.3, 0], rl.b)
        w_d = Wire([0.6, 2.3, 0], d1.a)
        w_d_gnd = Wire(d1.b, [0.6, 0.4, 0])
        w_ret = Wire(rl.a, [2.2, 0.4, 0], [-2.8, 0.4, 0], src.a)
        nodes = VGroup(Node([0.6, 2.3, 0]), Node([0.6, 0.4, 0]))
        out_lab = Text("vout", color=style.DERIVED).scale(style.LABEL_SCALE)
        out_lab.next_to(rl.b, UP + RIGHT, buff=0.08)

        self.play(FadeIn(src), FadeIn(c1), FadeIn(d1), FadeIn(rl),
                  run_time=0.8)
        self.play(Create(w_in), Create(w_rail), Create(w_d), Create(w_d_gnd),
                  Create(w_ret), FadeIn(gnd), FadeIn(nodes), Write(out_lab),
                  run_time=1.0)

        # ---- axes + sweep --------------------------------------------------------
        ax_in = signal_axes(x_max=2.0, y_max=12, title="vin",
                            title_color=style.SIGNAL_A)
        ax_in.move_to([-4.7, -2.3, 0])
        ax_out = signal_axes(x_max=2.0, y_max=22, title="vout",
                             title_color=style.DERIVED)
        ax_out.move_to([4.7, -2.3, 0])
        zero_line = DashedLine(ax_out.axes.c2p(0, 0), ax_out.axes.c2p(2, 0),
                               color=style.GROUND_REF, stroke_width=1.5)
        self.play(FadeIn(ax_in), FadeIn(ax_out), Create(zero_line))

        tr = ValueTracker(0.0)
        sweep_in = Sweep(ax_in.axes, vin_f, tr, style.SIGNAL_A)
        sweep_out = Sweep(ax_out.axes, vout_f, tr, style.DERIVED)

        vc_label = always_redraw(lambda: Text(
            f"vC = {vc_f(tr.get_value()):.1f} V",
            color=style.SIGNAL_B).scale(0.38).next_to(c1.body, DOWN, buff=0.45))

        def tint(m):
            m.set_color(style.EMPHASIS if tr.get_value() < 0.25
                        else style.PASSIVE)

        d1.body.add_updater(tint)
        self.add(sweep_in, sweep_out, vc_label)

        charge_cap = Text("First quarter-cycle: diode ON, C charges",
                          color=style.EMPHASIS).scale(0.4)
        charge_cap.move_to([0.0, -1.2, 0])
        self.play(FadeIn(charge_cap))
        self.play(tr.animate.set_value(0.25), run_time=2.0, rate_func=linear)

        hold_cap = Text("C stays charged: vout = vin − 9.3 V",
                        color=style.DERIVED).scale(0.4)
        hold_cap.move_to([0.0, -1.2, 0])
        self.play(FadeIn(hold_cap), charge_cap.animate.set_opacity(0),
                  run_time=0.5)
        self.play(tr.animate.set_value(2.0), run_time=7.0, rate_func=linear)
        d1.body.clear_updaters()

        # ---- takeaway --------------------------------------------------------------
        peak_line = DashedLine(ax_out.axes.c2p(0, VK), ax_out.axes.c2p(2, VK),
                               color=style.EMPHASIS, stroke_width=2)
        notes = VGroup(
            Text("Same shape, shifted down", color=style.LABEL).scale(0.4),
            Text("Peaks clamped at +0.7 V", color=style.EMPHASIS).scale(0.4),
            Text("DC shift = −(Vm − 0.7)", color=style.DERIVED).scale(0.4),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        notes.move_to([0.0, -2.7, 0])
        self.play(Create(peak_line), Write(notes))
        self.wait(1.5)
