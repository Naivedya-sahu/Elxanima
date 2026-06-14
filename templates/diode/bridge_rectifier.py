"""Full-wave bridge rectifier - the conduction path alternates each
half-cycle: D1+D4 on positive halves, D2+D3 on negative halves, while
input and output waveforms draw in sync.

Bridge orientation: AC drives top (A) and bottom (C) vertices; load hangs
across right (B = +) and left (D = −) vertices. All diodes steer current
toward B and away from D.

Render:
    uv run manim render -ql scenes/diode/bridge_rectifier.py BridgeRectifier
"""

import numpy as np

from manim import (
    DOWN, LEFT, PI, RIGHT, UP,
    Create, DashedLine, FadeIn, FadeOut, Text, ValueTracker, VGroup, Write,
    linear,
)

from elxanima import (
    ACSource, CurrentFlow, Diode, ElxScene, Ground, Node, Resistor, Sweep,
    Wire, signal_axes, style,
)

VM = 10.0
VK = 0.7


def vin_f(t):
    return VM * np.sin(2 * np.pi * t)


def vout_f(t):
    return max(0.0, abs(vin_f(t)) - 2 * VK)


class BridgeRectifier(ElxScene):
    def construct(self):
        title = Text("Full-Wave Bridge Rectifier", color=style.LABEL)
        title.scale(style.TITLE_SCALE).to_edge(UP)
        self.play(Write(title))

        # ---- bridge diamond ------------------------------------------------
        A = np.array([0.0, 2.5, 0.0])    # AC top
        B = np.array([1.0, 1.5, 0.0])    # DC +
        C = np.array([0.0, 0.5, 0.0])    # AC bottom
        D = np.array([-1.0, 1.5, 0.0])   # DC −

        d1 = Diode().rotate(-PI / 4).move_body_to((A + B) / 2)   # A -> B
        d2 = Diode().rotate(PI / 4).move_body_to((C + B) / 2)    # C -> B
        d3 = Diode().rotate(PI / 4).move_body_to((D + A) / 2)    # D -> A
        d4 = Diode().rotate(-PI / 4).move_body_to((D + C) / 2)   # D -> C
        d_labs = VGroup(
            Text("D1", color=style.LABEL).scale(0.35).move_to([1.0, 2.45, 0]),
            Text("D2", color=style.LABEL).scale(0.35).move_to([1.0, 0.55, 0]),
            Text("D3", color=style.LABEL).scale(0.35).move_to([-1.0, 2.45, 0]),
            Text("D4", color=style.LABEL).scale(0.35).move_to([-1.0, 0.55, 0]),
        )

        src = ACSource("vin", "10 V pk").orient_vertical(label_side=LEFT)
        src.move_body_to([-3.4, 1.5, 0])
        rl = Resistor("RL").orient_vertical(label_side=RIGHT)
        rl.move_body_to([3.0, 1.5, 0])
        gnd = Ground()
        gnd.shift(np.array([2.0, 0.1, 0]) - gnd.a)

        w_src_top = Wire(src.b, [-3.4, 2.5, 0], A)
        w_src_bot = Wire(src.a, [-3.4, 0.5, 0], C)
        w_out_p = Wire(B, [1.5, 1.5, 0], [1.5, 2.7, 0], [3.0, 2.7, 0], rl.b)
        w_out_n = Wire(D, [-1.0, 0.1, 0], [3.0, 0.1, 0], rl.a)
        nodes = VGroup(Node(A), Node(B), Node(C), Node(D))
        plus = Text("+", color=style.DERIVED).scale(0.5)
        plus.next_to(rl.b, RIGHT, buff=0.15)
        minus = Text("−", color=style.DERIVED).scale(0.5)
        minus.next_to(rl.a, RIGHT, buff=0.15)

        self.play(FadeIn(src), FadeIn(rl), run_time=0.6)
        self.play(FadeIn(d1), FadeIn(d2), FadeIn(d3), FadeIn(d4),
                  FadeIn(d_labs), run_time=0.8)
        self.play(Create(w_src_top), Create(w_src_bot), Create(w_out_p),
                  Create(w_out_n), FadeIn(nodes), FadeIn(gnd),
                  FadeIn(plus), FadeIn(minus), run_time=1.0)

        # ---- waveform axes --------------------------------------------------
        ax_in = signal_axes(x_max=2.0, y_max=12, title="vin",
                            title_color=style.SIGNAL_A)
        ax_in.move_to([-4.7, -2.3, 0])
        ax_out = signal_axes(x_max=2.0, y_max=12, title="vout",
                             title_color=style.DERIVED)
        ax_out.move_to([4.7, -2.3, 0])
        self.play(FadeIn(ax_in), FadeIn(ax_out))

        tr = ValueTracker(0.0)
        sweep_in = Sweep(ax_in.axes, vin_f, tr, style.SIGNAL_A)
        sweep_out = Sweep(ax_out.axes, vout_f, tr, style.DERIVED)
        self.add(sweep_in, sweep_out)

        # conduction loops (closed, for CurrentFlow)
        loop_pos = Wire(src.b, [-3.4, 2.5, 0], A, B, [1.5, 1.5, 0],
                        [1.5, 2.7, 0], [3.0, 2.7, 0], rl.b, rl.a,
                        [3.0, 0.1, 0], [-1.0, 0.1, 0], D, C,
                        [-3.4, 0.5, 0], src.a, src.b)
        loop_neg = Wire(src.a, [-3.4, 0.5, 0], C, B, [1.5, 1.5, 0],
                        [1.5, 2.7, 0], [3.0, 2.7, 0], rl.b, rl.a,
                        [3.0, 0.1, 0], [-1.0, 0.1, 0], D, A,
                        [-3.4, 2.5, 0], src.b, src.a)
        for lp in (loop_pos, loop_neg):
            lp.set_stroke(opacity=0)

        on_c, off_c = style.EMPHASIS, style.GROUND_REF
        halves = [
            ("Positive half:  D1 + D4 conduct", loop_pos, (d1, d4), (d2, d3)),
            ("Negative half:  D2 + D3 conduct", loop_neg, (d2, d3), (d1, d4)),
        ]
        caption = None
        for k in range(4):
            label, loop, on_pair, off_pair = halves[k % 2]
            new_caption = Text(label, color=style.EMPHASIS).scale(0.42)
            new_caption.move_to([0.0, -1.1, 0])
            flow = CurrentFlow(loop, n_dots=12, period=4.0)
            anims = [
                on_pair[0].body.animate.set_color(on_c),
                on_pair[1].body.animate.set_color(on_c),
                off_pair[0].body.animate.set_color(off_c),
                off_pair[1].body.animate.set_color(off_c),
                FadeIn(flow),
            ]
            if caption is None:
                anims.append(FadeIn(new_caption))
            else:
                anims.append(FadeOut(caption))
                anims.append(FadeIn(new_caption))
            caption = new_caption
            self.play(*anims, run_time=0.5)
            self.play(tr.animate.set_value(0.5 * (k + 1)), run_time=2.2,
                      rate_func=linear)
            flow.clear_updaters()
            self.remove(flow)

        self.play(FadeOut(caption),
                  d1.body.animate.set_color(style.PASSIVE),
                  d2.body.animate.set_color(style.PASSIVE),
                  d3.body.animate.set_color(style.PASSIVE),
                  d4.body.animate.set_color(style.PASSIVE))

        # ---- takeaway --------------------------------------------------------
        vdc = 2 * (VM - 2 * VK) / np.pi
        dc_line = DashedLine(ax_out.axes.c2p(0, vdc), ax_out.axes.c2p(2, vdc),
                             color=style.DERIVED, stroke_width=2)
        notes = VGroup(
            Text("Both halves used:", color=style.LABEL).scale(0.4),
            Text("Vdc = 2(Vm − 1.4)/π", color=style.DERIVED).scale(0.4),
            Text(f"≈ {vdc:.2f} V", color=style.DERIVED).scale(0.4),
            Text("PIV = Vm − 0.7", color=style.LABEL).scale(0.4),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        notes.move_to([0.0, -2.5, 0])
        self.play(Create(dc_line), Write(notes))
        self.wait(1.5)
