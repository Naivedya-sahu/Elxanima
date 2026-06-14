"""P1 flagship: voltage divider solved BY the Circuit State Engine.

Every number on screen comes from Lcapy at scene-build time — nothing is
hardcoded. Choreography follows style reference v1.0: four acts, four-beat
transformation, synchronized MathTex terms, locked palette.

Render (MiKTeX must be on PATH for MathTex):
    uv run manim render -ql scenes/engine/divider_engine.py DividerEngine
"""

import numpy as np

from manim import (
    DOWN, LEFT, RIGHT, UP,
    Create, FadeIn, FadeOut, Flash, MathTex, Rectangle, Text, ValueTracker,
    VGroup, Write, always_redraw, linear, there_and_back,
)

from elxanima import ElxScene, Ground, Node, Resistor, VoltageSource, Wire, style
from elxanima.engine import SolvedCircuit, series
from elxanima.grammar.ops import (
    circumscribe_result, flow_pulse, four_beat, sync_term,
)

# ---- the engine solves the circuit before a single frame is drawn --------
NETLIST = """V1 1 0 9
R1 1 2 6000
R2 2 0 3000"""

sc = SolvedCircuit(NETLIST)
VS = sc.component_value("V1")          # 9 V
R1V = sc.component_value("R1")         # 6000
R2V = sc.component_value("R2")         # 3000
VOUT = sc.node_voltage(2)              # 3.0 V
I = sc.branch_current("R2")            # 1 mA
REQ = series(R1V, R2V)                 # 9000

# symbolic law for ACT 4 (R2 left blank -> symbolic)
_vout_fn, _ = SolvedCircuit("V1 1 0 9\nR1 1 2 6000\nR2 2 0").node_voltage_fn(2)


def fmt_k(ohms):
    return f"{ohms / 1000:g}\\,\\text{{k}}\\Omega"


class DividerEngine(ElxScene):
    def construct(self):
        # ================= ACT 1 - ESTABLISH ==========================
        title = Text("The Voltage Divider", font=style.FONT_TITLE,
                     font_size=style.FS_TITLE, color=style.ELXANIMA_TEXT)
        self.play(Write(title))
        self.wait(2.0)
        self.play(title.animate.scale(0.55).to_corner(UP + LEFT), run_time=0.6)

        TL, TR = np.array([-5.4, 1.5, 0]), np.array([-1.8, 1.5, 0])
        BL, BR = np.array([-5.4, -1.5, 0]), np.array([-1.8, -1.5, 0])

        src = VoltageSource().orient_vertical()
        src.move_body_to([-5.4, 0, 0])
        r1 = Resistor().move_body_to([-3.6, 1.5, 0])
        r2 = Resistor().orient_vertical()
        r2.move_body_to([-1.8, 0, 0])
        gnd = Ground()
        gnd.shift((BL + BR) / 2 - gnd.a)

        w_bot = Wire(src.a, BL, BR, r2.a)
        w_left = Wire(src.b, TL, r1.a)
        w_right = Wire(r1.b, TR, r2.b)
        vout_node = Node(TR)

        # spec drawing order: GND -> wire -> components -> labels -> values
        self.play(FadeIn(gnd, run_time=0.3))
        self.play(Flash(gnd.a, color=style.ELXANIMA_SIGNAL, flash_radius=0.3))
        self.play(Create(w_bot), run_time=1.2)
        self.play(Create(src), run_time=0.8)
        self.play(Create(w_left), run_time=0.8)
        self.play(Create(r1), run_time=0.8)
        self.play(Create(w_right), run_time=0.8)
        self.play(Create(r2), run_time=0.8)
        self.play(Create(vout_node), run_time=0.3)

        lab_vs = Text("Vs", font=style.FONT_MONO, font_size=style.FS_LABEL,
                      color=style.ELXANIMA_TEXT).next_to(src.body, LEFT, buff=0.18)
        val_vs = MathTex(rf"{VS:g}\,\text{{V}}", font_size=style.FS_VALUE,
                         color=style.ELXANIMA_TEXT).next_to(lab_vs, DOWN, buff=0.12)
        lab_r1 = Text("R1", font=style.FONT_MONO, font_size=style.FS_LABEL,
                      color=style.ELXANIMA_TEXT).next_to(r1.body, UP, buff=0.18)
        val_r1 = MathTex(fmt_k(R1V), font_size=style.FS_VALUE,
                         color=style.ELXANIMA_TEXT).next_to(r1.body, DOWN, buff=0.18)
        lab_r2 = Text("R2", font=style.FONT_MONO, font_size=style.FS_LABEL,
                      color=style.ELXANIMA_TEXT).next_to(r2.body, RIGHT, buff=0.18)
        val_r2 = MathTex(fmt_k(R2V), font_size=style.FS_VALUE,
                         color=style.ELXANIMA_TEXT).next_to(lab_r2, DOWN, buff=0.12)
        lab_vo = Text("vout", font=style.FONT_MONO, font_size=style.FS_LABEL,
                      color=style.ELXANIMA_SIGNAL).next_to(TR, UP + RIGHT, buff=0.1)

        for lab, val in ((lab_vs, val_vs), (lab_r1, val_r1), (lab_r2, val_r2)):
            self.play(Write(lab), run_time=0.4)
            self.play(Write(val), run_time=0.4)
        self.play(Write(lab_vo), run_time=0.4)
        self.wait(1.5)

        # ================= ACT 2 - ANALYZE ============================
        panel = Rectangle(width=6.6, height=5.4, fill_color=style.ELXANIMA_BG_PANEL,
                          fill_opacity=1.0, stroke_width=0)
        panel.move_to([3.4, -0.2, 0])
        self.play(FadeIn(panel), run_time=0.6)   # background element

        t_lhs = MathTex(r"V_{out}", "=", font_size=style.FS_EQ,
                        color=style.ELXANIMA_TEXT)
        t_vs = MathTex(r"V_s", font_size=style.FS_EQ,
                       color=style.ELXANIMA_ACTIVE)
        t_frac = MathTex(r"\cdot\frac{R_2}{R_1 + R_2}", font_size=style.FS_EQ,
                         color=style.ELXANIMA_PASSIVE)
        eq1 = VGroup(t_lhs, t_vs, t_frac).arrange(RIGHT, buff=0.15)
        eq1.move_to([3.4, 1.6, 0])

        self.play(Write(t_lhs), Flash(vout_node, color=style.ELXANIMA_SIGNAL,
                                      flash_radius=0.3))
        self.wait(0.5)
        sync_term(self, src, t_vs)
        sync_term(self, VGroup(r1, r2), t_frac)

        eq2 = MathTex(
            rf"V_{{out}} = {VS:g}\,\text{{V}}\cdot"
            rf"\frac{{{fmt_k(R2V)}}}{{{fmt_k(REQ)}}}"
            rf" = {VOUT:g}\,\text{{V}}",
            font_size=style.FS_EQ, color=style.ELXANIMA_TEXT)
        eq2.move_to([3.4, 0.4, 0])
        self.play(Write(eq2), run_time=1.0)
        self.wait(1.5)

        eq3 = MathTex(
            rf"I = \frac{{V_s}}{{R_1 + R_2}} = {I * 1000:g}\,\text{{mA}}",
            font_size=style.FS_EQ, color=style.ELXANIMA_TEXT)
        eq3.move_to([3.4, -0.9, 0])
        self.play(Write(eq3), flow_pulse(Wire(src.b, TL, TR, BR, BL, src.a)))
        self.wait(1.5)

        # four-beat: series_combine(R1, R2) -> Req  (value from engine)
        req = Resistor().orient_vertical()
        req.move_body_to([-1.8, 0, 0])
        labels_gone = VGroup(lab_r1, val_r1, lab_r2, val_r2, lab_vo, vout_node)
        self.play(labels_gone.animate.set_opacity(0.25), run_time=0.4)
        four_beat(self, [r1, r2], req, role_color=style.ELXANIMA_PASSIVE,
                  extra_fade=(w_right, labels_gone))
        w_new = Wire(src.b, TL, TR, req.b)
        self.play(Create(w_new), run_time=0.6)

        lab_req = Text("Req", font=style.FONT_MONO, font_size=style.FS_LABEL,
                       color=style.ELXANIMA_TEXT).next_to(req.body, RIGHT, buff=0.18)
        val_req = MathTex(fmt_k(REQ), font_size=style.FS_VALUE,
                          color=style.ELXANIMA_RESULT).next_to(lab_req, DOWN, buff=0.12)
        self.play(Write(lab_req), run_time=0.4)
        self.play(Write(val_req), run_time=0.4)
        self.wait(1.0)

        # ================= ACT 3 - RESULT =============================
        self.play(circumscribe_result(eq2))
        self.wait(2.0)

        # ================= ACT 4 - CAUSE-EFFECT =======================
        self.play(FadeOut(eq3), run_time=0.4)
        sweep_head = Text("cause-effect: sweep R2", font=style.FONT_MONO,
                          font_size=style.FS_ANNOT,
                          color=style.ELXANIMA_SECONDARY)
        sweep_head.move_to([3.4, -0.7, 0])

        r2t = ValueTracker(R2V)
        read_r2 = always_redraw(lambda: Text(
            f"R2 = {r2t.get_value() / 1000:.1f} kΩ", font=style.FONT_MONO,
            font_size=style.FS_LABEL, color=style.ELXANIMA_PASSIVE,
        ).move_to([3.4, -1.4, 0]))
        read_vo = always_redraw(lambda: Text(
            f"vout = {_vout_fn(r2t.get_value()):.2f} V", font=style.FONT_MONO,
            font_size=style.FS_LABEL, color=style.ELXANIMA_RESULT,
        ).move_to([3.4, -2.0, 0]))

        self.play(Write(sweep_head), run_time=0.5)
        self.add(read_r2, read_vo)
        self.play(r2t.animate.set_value(9000), run_time=3.0,
                  rate_func=there_and_back)
        self.play(r2t.animate.set_value(1000), run_time=3.0,
                  rate_func=there_and_back)
        self.wait(2.0)
