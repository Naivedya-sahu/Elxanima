"""Zener shunt regulator - sweep the input voltage and watch the output
pin to Vz once the zener enters breakdown. Vout-vs-Vin transfer curve
draws live alongside the circuit.

Render:
    uv run manim render -ql scenes/diode/zener_regulator.py ZenerRegulator
"""

import numpy as np

from manim import (
    DOWN, LEFT, RIGHT, UP,
    Axes, Create, DashedLine, FadeIn, Text, ValueTracker, VGroup, Write,
    always_redraw, linear,
)

from elxanima import (
    ElxScene, Ground, Node, Resistor, VoltageSource, Wire, Zener, style,
)

VZ = 10.0      # zener breakdown voltage
R = 1.0        # series resistor, kohm
RL = 3.0       # load, kohm
V_ON = VZ * (R + RL) / RL          # input where zener wakes up: 13.33 V


def vout_f(vin):
    return min(vin * RL / (R + RL), VZ)


class ZenerRegulator(ElxScene):
    def construct(self):
        title = Text("Zener Shunt Regulator", color=style.LABEL)
        title.scale(style.TITLE_SCALE).to_edge(UP)
        self.play(Write(title))

        # ---- circuit, left -----------------------------------------------------
        src = VoltageSource("Vin").orient_vertical(label_side=LEFT)
        src.move_body_to([-5.2, 1.5, 0])
        r1 = Resistor("R", "1 kΩ").move_body_to([-4.0, 2.3, 0])
        dz = Zener("DZ", "10 V").orient_vertical(label_side=LEFT)
        dz.move_body_to([-2.6, 1.6, 0])
        rl = Resistor("RL", "3 kΩ").orient_vertical(label_side=RIGHT)
        rl.move_body_to([-1.4, 1.4, 0])
        gnd = Ground()
        gnd.shift(np.array([-3.3, 0.4, 0]) - gnd.a)

        w_in = Wire(src.b, r1.a)
        w_rail = Wire(r1.b, [-2.6, 2.3, 0], [-1.4, 2.3, 0], rl.b)
        w_dz = Wire([-2.6, 2.3, 0], dz.b)
        w_ret = Wire(rl.a, [-1.4, 0.4, 0], [-5.2, 0.4, 0], src.a)
        w_dz_ret = Wire(dz.a, [-2.6, 0.4, 0])
        nodes = VGroup(Node([-2.6, 2.3, 0]), Node([-2.6, 0.4, 0]))

        self.play(FadeIn(src), FadeIn(r1), FadeIn(dz), FadeIn(rl),
                  run_time=0.8)
        self.play(Create(w_in), Create(w_rail), Create(w_dz), Create(w_ret),
                  Create(w_dz_ret), FadeIn(gnd), FadeIn(nodes), run_time=1.0)

        note = Text("Zener in reverse breakdown: holds Vz = 10 V",
                    color=style.LABEL).scale(0.4)
        note.move_to([-3.3, -0.6, 0])
        self.play(Write(note))

        # ---- transfer curve, right -----------------------------------------------
        ax = Axes(x_range=[0, 16, 16], y_range=[0, 12, 12],
                  x_length=4.6, y_length=3.0, tips=False,
                  axis_config={"color": style.GROUND_REF, "stroke_width": 2,
                               "include_ticks": False})
        ax.move_to([3.6, 0.9, 0])
        x_lab = Text("Vin (V)", color=style.GROUND_REF).scale(0.32)
        x_lab.next_to(ax.x_axis.get_end(), DOWN, buff=0.12)
        y_lab = Text("Vout (V)", color=style.GROUND_REF).scale(0.32)
        y_lab.next_to(ax.y_axis.get_end(), UP, buff=0.1)
        vz_line = DashedLine(ax.c2p(0, VZ), ax.c2p(16, VZ),
                             color=style.EMPHASIS, stroke_width=2)
        vz_lab = Text("Vz = 10 V", color=style.EMPHASIS).scale(0.34)
        vz_lab.next_to(vz_line, UP, buff=0.08)
        self.play(Create(ax), FadeIn(x_lab), FadeIn(y_lab), Create(vz_line),
                  FadeIn(vz_lab))

        # ---- live sweep -------------------------------------------------------------
        tr = ValueTracker(8.0)
        curve = always_redraw(lambda: ax.plot(
            vout_f, x_range=[8.0, max(tr.get_value(), 8.001), 0.05],
            color=style.DERIVED, stroke_width=3, use_smoothing=False))

        vin_read = always_redraw(lambda: Text(
            f"Vin = {tr.get_value():.1f} V",
            color=style.SIGNAL_A).scale(0.42).move_to([2.2, -1.4, 0],
                                                      aligned_edge=LEFT))
        vout_read = always_redraw(lambda: Text(
            f"Vout = {vout_f(tr.get_value()):.2f} V",
            color=style.DERIVED).scale(0.42).move_to([2.2, -1.95, 0],
                                                     aligned_edge=LEFT))
        state = always_redraw(lambda: Text(
            "ON - regulating" if tr.get_value() > V_ON else "OFF - divider",
            color=style.EMPHASIS if tr.get_value() > V_ON
            else style.GROUND_REF).scale(0.42).move_to([2.2, -2.5, 0],
                                                       aligned_edge=LEFT))

        def tint(m):
            m.set_color(style.EMPHASIS if tr.get_value() > V_ON
                        else style.PASSIVE)

        dz.body.add_updater(tint)
        self.add(curve, vin_read, vout_read, state)
        self.play(tr.animate.set_value(16.0), run_time=8.0, rate_func=linear)
        dz.body.clear_updaters()

        # ---- takeaway ------------------------------------------------------------------
        notes = VGroup(
            Text("Vin < 13.3 V: zener OFF → Vout = Vin·RL/(R+RL)",
                 color=style.LABEL).scale(0.38),
            Text("Vin > 13.3 V: zener ON → Vout = Vz = 10 V",
                 color=style.DERIVED).scale(0.38),
            Text("Excess current shunted: IZ = (Vin−Vz)/R − Vz/RL",
                 color=style.LABEL).scale(0.38),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        notes.move_to([-2.9, -2.2, 0])
        self.play(Write(notes))
        self.wait(1.5)
