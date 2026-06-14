"""Biased positive clipper - output follows input until the diode turns
on at VB + 0.7, then the top of the waveform is cut off.

Render:
    uv run manim render -ql scenes/diode/clipper.py BiasedClipper
"""

import numpy as np

from manim import (
    DOWN, LEFT, RIGHT, UP,
    Create, DashedLine, Dot, FadeIn, Text, ValueTracker, VGroup, Write,
    linear,
)

from elxanima import (
    ACSource, Diode, ElxScene, Ground, Node, Resistor, Sweep, VoltageSource,
    Wire, signal_axes, style,
)

VM = 8.0
VB = 4.0
VK = 0.7
VCLIP = VB + VK


def vin_f(t):
    return VM * np.sin(2 * np.pi * t)


def vout_f(t):
    return min(vin_f(t), VCLIP)


class BiasedClipper(ElxScene):
    def construct(self):
        title = Text("Biased Clipper  (positive limiter)", color=style.LABEL)
        title.scale(style.TITLE_SCALE).to_edge(UP)
        self.play(Write(title))

        # ---- circuit ---------------------------------------------------------
        src = ACSource("vin", "8 V pk").orient_vertical(label_side=LEFT)
        src.move_body_to([-2.8, 1.5, 0])
        r1 = Resistor("R").move_body_to([-1.2, 2.3, 0])
        d1 = Diode("D").orient_vertical(label_side=RIGHT, up=False)
        d1.move_body_to([0.0, 1.6, 0])
        vb = VoltageSource("VB", "4 V").orient_vertical(label_side=RIGHT)
        vb.move_body_to([0.0, 0.0, 0])
        gnd = Ground()
        gnd.shift(np.array([-1.4, -1.0, 0]) - gnd.a)

        node = Node([0.0, 2.3, 0])
        out_dot = Dot([1.8, 2.3, 0], radius=0.05, color=style.DERIVED)
        out_lab = Text("vout", color=style.DERIVED).scale(style.LABEL_SCALE)
        out_lab.next_to(out_dot, UP + RIGHT, buff=0.08)

        w_in = Wire(src.b, r1.a)
        w_node = Wire(r1.b, [0.0, 2.3, 0], [1.8, 2.3, 0])
        w_d = Wire([0.0, 2.3, 0], d1.a)            # node down to diode anode
        w_dv = Wire(d1.b, vb.b)                    # diode cathode to battery +
        w_ret = Wire(vb.a, [0.0, -1.0, 0], [-2.8, -1.0, 0], src.a)

        self.play(FadeIn(src), FadeIn(r1), FadeIn(d1), FadeIn(vb),
                  run_time=0.8)
        self.play(Create(w_in), Create(w_node), Create(w_d), Create(w_dv),
                  Create(w_ret), FadeIn(gnd), FadeIn(node), FadeIn(out_dot),
                  Write(out_lab), run_time=1.0)

        # ---- axes + sweep ------------------------------------------------------
        ax_in = signal_axes(x_max=2.0, y_max=10, title="vin",
                            title_color=style.SIGNAL_A)
        ax_in.move_to([-4.7, -2.3, 0])
        ax_out = signal_axes(x_max=2.0, y_max=10, title="vout",
                             title_color=style.DERIVED)
        ax_out.move_to([4.7, -2.3, 0])
        clip_line = DashedLine(ax_out.axes.c2p(0, VCLIP),
                               ax_out.axes.c2p(2, VCLIP),
                               color=style.EMPHASIS, stroke_width=2)
        clip_lab = Text("VB + 0.7 = 4.7 V", color=style.EMPHASIS).scale(0.36)
        clip_lab.next_to(clip_line, UP, buff=0.08)
        self.play(FadeIn(ax_in), FadeIn(ax_out), Create(clip_line),
                  FadeIn(clip_lab))

        tr = ValueTracker(0.0)
        sweep_in = Sweep(ax_in.axes, vin_f, tr, style.SIGNAL_A)
        sweep_out = Sweep(ax_out.axes, vout_f, tr, style.DERIVED)

        def tint(m):
            on = vin_f(tr.get_value()) > VCLIP
            m.set_color(style.EMPHASIS if on else style.PASSIVE)

        d1.body.add_updater(tint)
        self.add(sweep_in, sweep_out)
        self.play(tr.animate.set_value(2.0), run_time=9.0, rate_func=linear)
        d1.body.clear_updaters()

        # ---- takeaway -----------------------------------------------------------
        notes = VGroup(
            Text("vin > 4.7 V → diode ON", color=style.EMPHASIS).scale(0.4),
            Text("vout held at VB + 0.7", color=style.DERIVED).scale(0.4),
            Text("else: vout = vin", color=style.LABEL).scale(0.4),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        notes.move_to([0.0, -2.4, 0])
        self.play(Write(notes))
        self.wait(1.5)
