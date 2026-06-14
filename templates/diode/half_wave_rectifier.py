"""Half-wave rectifier - input and output waveforms draw simultaneously
while the diode switches ON/OFF and current flows only on positive
half-cycles.

Render:
    uv run manim render -ql scenes/diode/half_wave_rectifier.py HalfWaveRectifier
"""

import numpy as np

from manim import (
    DOWN, LEFT, RIGHT, UP,
    Create, DashedLine, FadeIn, Text, ValueTracker, VGroup, Write,
    always_redraw, linear,
)

from elxanima import (
    ACSource, CurrentFlow, Diode, ElxScene, Ground, Node, Resistor, Sweep,
    Wire, signal_axes, style,
)

VM = 10.0          # peak input, volts
VK = 0.7           # diode drop


def vin_f(t):
    return VM * np.sin(2 * np.pi * t)


def vout_f(t):
    return max(0.0, vin_f(t) - VK)


class HalfWaveRectifier(ElxScene):
    def construct(self):
        title = Text("Half-Wave Rectifier", color=style.LABEL)
        title.scale(style.TITLE_SCALE).to_edge(UP)
        self.play(Write(title))

        # ---- circuit, top center -----------------------------------------
        src = ACSource("vin", "10 V pk").orient_vertical(label_side=LEFT)
        src.move_body_to([-2.4, 1.5, 0])
        d1 = Diode("D1").move_body_to([-0.7, 2.3, 0])
        rl = Resistor("RL", "1 kΩ").orient_vertical(label_side=RIGHT)
        rl.move_body_to([1.6, 1.4, 0])
        gnd = Ground()
        gnd.shift(np.array([-0.4, 0.4, 0]) - gnd.a)

        w_top = Wire(src.b, d1.a)
        w_mid = Wire(d1.b, [1.6, 2.3, 0], rl.b)
        w_bot = Wire(rl.a, [1.6, 0.4, 0], [-2.4, 0.4, 0], src.a)
        vout_dot = Node([1.6, 2.3, 0])
        vout_lab = Text("vout", color=style.DERIVED).scale(style.LABEL_SCALE)
        vout_lab.next_to([1.6, 2.3, 0], UP + RIGHT, buff=0.08)

        self.play(FadeIn(src), FadeIn(d1), FadeIn(rl), run_time=0.8)
        self.play(Create(w_top), Create(w_mid), Create(w_bot), FadeIn(gnd),
                  FadeIn(vout_dot), Write(vout_lab), run_time=0.9)

        # ---- waveform axes, bottom ----------------------------------------
        ax_in = signal_axes(x_max=2.0, y_max=12, title="vin",
                            title_color=style.SIGNAL_A)
        ax_in.move_to([-4.7, -2.3, 0])
        ax_out = signal_axes(x_max=2.0, y_max=12, title="vout",
                             title_color=style.DERIVED)
        ax_out.move_to([4.7, -2.3, 0])
        self.play(FadeIn(ax_in), FadeIn(ax_out))

        # ---- synchronized sweep -------------------------------------------
        tr = ValueTracker(0.0)
        sweep_in = Sweep(ax_in.axes, vin_f, tr, style.SIGNAL_A)
        sweep_out = Sweep(ax_out.axes, vout_f, tr, style.DERIVED)

        def tint(m):
            on = vin_f(tr.get_value()) > VK
            m.set_color(style.EMPHASIS if on else style.GROUND_REF)

        d1.body.add_updater(tint)
        state = always_redraw(lambda: Text(
            "ON" if vin_f(tr.get_value()) > VK else "OFF",
            color=style.EMPHASIS if vin_f(tr.get_value()) > VK
            else style.GROUND_REF).scale(0.38).next_to(d1.body, DOWN, buff=0.15))

        loop = Wire(src.b, d1.a, d1.b, [1.6, 2.3, 0], rl.b, rl.a,
                    [1.6, 0.4, 0], [-2.4, 0.4, 0], src.a, src.b)
        loop.set_stroke(opacity=0)
        flow = CurrentFlow(loop, n_dots=10, period=4.0)
        flow.add_updater(
            lambda m: m.set_opacity(1.0 if vin_f(tr.get_value()) > VK else 0.0))

        self.add(sweep_in, sweep_out, state, flow)
        self.play(tr.animate.set_value(2.0), run_time=9.0, rate_func=linear)
        d1.body.clear_updaters()
        flow.clear_updaters()
        flow.set_opacity(0)

        # ---- takeaway ------------------------------------------------------
        vdc = (VM - VK) / np.pi
        dc_line = DashedLine(ax_out.axes.c2p(0, vdc), ax_out.axes.c2p(2, vdc),
                             color=style.DERIVED, stroke_width=2)
        dc_lab = Text(f"Vdc = (Vm − 0.7)/π", color=style.DERIVED).scale(0.4)
        dc_val = Text(f"≈ {vdc:.2f} V", color=style.DERIVED).scale(0.4)
        piv = Text("PIV = Vm = 10 V", color=style.LABEL).scale(0.4)
        notes = VGroup(dc_lab, dc_val, piv)
        notes.arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        notes.move_to([0.0, -2.4, 0])
        self.play(Create(dc_line), Write(dc_lab))
        self.play(Write(piv))
        self.wait(1.5)
