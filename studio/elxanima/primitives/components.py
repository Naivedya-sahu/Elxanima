"""Circuit component primitives - Manim mobjects with electrical terminals.

Every two-terminal component builds horizontally, centered at ORIGIN:
terminal `a` at the left end, terminal `b` at the right end.
Terminals are invisible marker dots that ride along with every transform,
so `comp.a` / `comp.b` always return current world coordinates for wiring.

Place components with `move_body_to()` (centers the symbol, not the
bounding box - labels would skew plain `move_to`). Use `orient_vertical()`
for vertical placement; it keeps label text upright.
"""

import numpy as np

from manim import (
    DOWN, LEFT, ORIGIN, PI, RIGHT, UP,
    Arc, Arrow, Circle, Dot, Line, Polygon, Text, VGroup, VMobject,
)

from ..core import style


class Terminal(Dot):
    """Invisible marker that rides along with the component."""

    def __init__(self, point):
        super().__init__(point=point, radius=0.001, fill_opacity=0, stroke_opacity=0)


class Component(VGroup):
    """Base two-terminal component: lead - body - lead, plus label/value text."""

    body_length = 0.9
    lead_length = 0.45
    # NB: named default_color because Mobject.__init__ overwrites self.color
    default_color = style.PASSIVE

    def __init__(self, label="", value="", color=None, **kwargs):
        super().__init__(**kwargs)
        c = color if color is not None else self.default_color
        self._inner_texts = []

        half = (self.body_length + 2 * self.lead_length) / 2
        bx = self.body_length / 2
        self.lead_a = Line([-half, 0, 0], [-bx, 0, 0], color=style.WIRE,
                           stroke_width=style.WIRE_WIDTH)
        self.lead_b = Line([bx, 0, 0], [half, 0, 0], color=style.WIRE,
                           stroke_width=style.WIRE_WIDTH)
        self.body = self._build_body(-bx, bx, c)
        self._term_a = Terminal([-half, 0, 0])
        self._term_b = Terminal([half, 0, 0])
        self.add(self.lead_a, self.body, self.lead_b, self._term_a, self._term_b)

        self.label_text = None
        self.value_text = None
        if label:
            self.label_text = Text(label, color=style.LABEL).scale(style.LABEL_SCALE)
            self.label_text.next_to(self.body, UP, buff=0.15)
            self.add(self.label_text)
        if value:
            self.value_text = Text(value, color=style.LABEL).scale(style.VALUE_SCALE)
            self.value_text.next_to(self.body, DOWN, buff=0.15)
            self.add(self.value_text)

    def _build_body(self, x0, x1, color):
        raise NotImplementedError

    @property
    def a(self):
        return self._term_a.get_center()

    @property
    def b(self):
        return self._term_b.get_center()

    def move_body_to(self, point):
        """Place the symbol center (not bounding-box center) at `point`."""
        self.shift(np.array(point, dtype=float) - self.body.get_center())
        return self

    def orient_vertical(self, label_side=RIGHT, up=True):
        """Rotate to vertical, keeping text upright.

        up=True:  a -> bottom, b -> top (rotate CCW).
        up=False: a -> top, b -> bottom (rotate CW).
        """
        angle = PI / 2 if up else -PI / 2
        self.rotate(angle)
        texts = [t for t in (self.label_text, self.value_text) if t]
        for t in texts + self._inner_texts:
            t.rotate(-angle)
        if self.label_text:
            self.label_text.next_to(self.body, label_side, buff=0.12)
            if self.value_text:
                self.value_text.next_to(self.label_text, DOWN, buff=0.06)
        elif self.value_text:
            self.value_text.next_to(self.body, label_side, buff=0.12)
        return self


class Resistor(Component):
    """IEEE zigzag, 6 segments."""

    def _build_body(self, x0, x1, color):
        n, amp = 6, 0.16
        dx = (x1 - x0) / n
        pts = [np.array([x0, 0, 0])]
        for i in range(n):
            x = x0 + (i + 0.5) * dx
            y = amp if i % 2 == 0 else -amp
            pts.append(np.array([x, y, 0]))
        pts.append(np.array([x1, 0, 0]))
        body = VMobject(color=color, stroke_width=style.BODY_WIDTH)
        body.set_points_as_corners(pts)
        return body


class Capacitor(Component):
    """Two parallel plates."""

    body_length = 0.28

    def _build_body(self, x0, x1, color):
        h = 0.28
        return VGroup(
            Line([x0, -h, 0], [x0, h, 0], color=color, stroke_width=style.BODY_WIDTH),
            Line([x1, -h, 0], [x1, h, 0], color=color, stroke_width=style.BODY_WIDTH),
        )


class Inductor(Component):
    """Four humps."""

    def _build_body(self, x0, x1, color):
        n = 4
        r = (x1 - x0) / (2 * n)
        return VGroup(*[
            Arc(radius=r, start_angle=PI, angle=-PI,
                arc_center=[x0 + (2 * i + 1) * r, 0, 0],
                color=color, stroke_width=style.BODY_WIDTH)
            for i in range(n)
        ])


class VoltageSource(Component):
    """DC source. `+` sits at the terminal-b side."""

    body_length = 0.7
    default_color = style.ELXANIMA_ACTIVE

    def _build_body(self, x0, x1, color):
        r = (x1 - x0) / 2
        cx = (x0 + x1) / 2
        circ = Circle(radius=r, color=color, stroke_width=style.BODY_WIDTH)
        circ.move_to([cx, 0, 0])
        plus = Text("+", color=color, weight="BOLD").scale(0.3)
        plus.move_to([cx + 0.45 * r, 0, 0])
        minus = Text("-", color=color, weight="BOLD").scale(0.3)
        minus.move_to([cx - 0.45 * r, 0, 0])
        self._inner_texts += [plus, minus]
        return VGroup(circ, plus, minus)


class CurrentSource(Component):
    """Current source. Arrow points toward terminal b."""

    body_length = 0.7
    default_color = style.ELXANIMA_ACTIVE

    def _build_body(self, x0, x1, color):
        r = (x1 - x0) / 2
        cx = (x0 + x1) / 2
        circ = Circle(radius=r, color=color, stroke_width=style.BODY_WIDTH)
        circ.move_to([cx, 0, 0])
        arrow = Arrow([cx - 0.55 * r, 0, 0], [cx + 0.55 * r, 0, 0], buff=0,
                      color=color, stroke_width=3,
                      max_tip_length_to_length_ratio=0.5)
        return VGroup(circ, arrow)


class Diode(Component):
    """Diode: anode = terminal a (left), cathode = terminal b (right).

    Conducts a -> b. Filled triangle + cathode bar.
    """

    body_length = 0.5

    def _build_body(self, x0, x1, color):
        h = 0.22
        tri = Polygon([x0, h, 0], [x0, -h, 0], [x1, 0, 0],
                      color=color, fill_color=color, fill_opacity=1.0,
                      stroke_width=style.BODY_WIDTH)
        bar = Line([x1, -h, 0], [x1, h, 0], color=color,
                   stroke_width=style.BODY_WIDTH)
        return VGroup(tri, bar)


class Zener(Diode):
    """Zener diode: cathode bar with bent wings (IEC z-bar)."""

    def _build_body(self, x0, x1, color):
        body = super()._build_body(x0, x1, color)
        h = 0.22
        wings = VGroup(
            Line([x1, h, 0], [x1 - 0.09, h + 0.09, 0], color=color,
                 stroke_width=style.BODY_WIDTH),
            Line([x1, -h, 0], [x1 + 0.09, -h - 0.09, 0], color=color,
                 stroke_width=style.BODY_WIDTH),
        )
        body.add(wings)
        return body


class ACSource(Component):
    """Sinusoidal source: circle with one sine period inside."""

    body_length = 0.7
    default_color = style.ELXANIMA_ACTIVE

    def _build_body(self, x0, x1, color):
        r = (x1 - x0) / 2
        cx = (x0 + x1) / 2
        circ = Circle(radius=r, color=color, stroke_width=style.BODY_WIDTH)
        circ.move_to([cx, 0, 0])
        xs = np.linspace(-0.55 * r, 0.55 * r, 24)
        squiggle = VMobject(color=color, stroke_width=2.5)
        squiggle.set_points_smoothly(
            [np.array([cx + x, 0.45 * r * np.sin(x / (0.55 * r) * PI), 0])
             for x in xs])
        return VGroup(circ, squiggle)


class BJT(VGroup):
    """Bipolar transistor. Terminals: b (left), c (top), e (bottom).

    Built around ORIGIN: base bar at x=0, base lead exits at (-0.5, 0),
    collector lead at (0.38, 0.7), emitter lead at (0.38, -0.7).
    Emitter arrow: out = NPN, in = PNP. `move_body_to` references the
    bar center, not the bounding box.
    """

    def __init__(self, label="", polarity="npn", color=None,
                 with_circle=True, **kwargs):
        super().__init__(**kwargs)
        c = color if color is not None else style.ACTIVE
        w = 4.0
        bar = Line([0, -0.3, 0], [0, 0.3, 0], color=c, stroke_width=5.5)
        base_lead = Line([-0.5, 0, 0], [0, 0, 0], color=c, stroke_width=w)
        coll = VMobject(color=c, stroke_width=w)
        coll.set_points_as_corners(
            [np.array(p) for p in
             ([0, 0.14, 0], [0.38, 0.42, 0], [0.38, 0.7, 0])])
        if polarity == "npn":
            emit_diag = Line([0, -0.14, 0], [0.38, -0.42, 0],
                             color=c, stroke_width=w)
            emit_diag.add_tip(tip_length=0.16, tip_width=0.13)
        else:
            emit_diag = Line([0.38, -0.42, 0], [0, -0.14, 0],
                             color=c, stroke_width=w)
            emit_diag.add_tip(tip_length=0.16, tip_width=0.13)
        emit_lead = Line([0.38, -0.42, 0], [0.38, -0.7, 0],
                         color=c, stroke_width=w)
        self.add(bar, base_lead, coll, emit_diag, emit_lead)
        if with_circle:
            self.add(Circle(radius=0.55, color=c, stroke_width=2.0)
                     .move_to([0.1, 0, 0]))

        self._term_b = Terminal([-0.5, 0, 0])
        self._term_c = Terminal([0.38, 0.7, 0])
        self._term_e = Terminal([0.38, -0.7, 0])
        self._ref = Terminal(ORIGIN)
        self.add(self._term_b, self._term_c, self._term_e, self._ref)

        self.label_text = None
        if label:
            self.label_text = Text(label, color=style.LABEL).scale(style.LABEL_SCALE)
            self.label_text.move_to([0.78, 0.5, 0], aligned_edge=LEFT)
            self.add(self.label_text)

    @property
    def b(self):
        return self._term_b.get_center()

    @property
    def c(self):
        return self._term_c.get_center()

    @property
    def e(self):
        return self._term_e.get_center()

    def move_body_to(self, point):
        self.shift(np.array(point, dtype=float) - self._ref.get_center())
        return self


class Ground(VGroup):
    """Ground symbol. Single terminal `a` at the top of the stem."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        c, w = style.GROUND_REF, style.WIRE_WIDTH
        stem = Line(ORIGIN, DOWN * 0.22, color=c, stroke_width=w)
        bars = VGroup(*[
            Line(LEFT * hw, RIGHT * hw, color=c, stroke_width=w).shift(
                DOWN * (0.22 + i * 0.09))
            for i, hw in enumerate((0.24, 0.15, 0.07))
        ])
        self._term_a = Terminal(ORIGIN)
        self.add(stem, bars, self._term_a)

    @property
    def a(self):
        return self._term_a.get_center()
