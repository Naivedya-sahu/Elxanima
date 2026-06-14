"""Wires, nodes, and current-flow animation primitives."""

import numpy as np

from manim import Dot, VGroup, VMobject

from ..core import style


class Wire(VMobject):
    """Polyline wire through the given points."""

    def __init__(self, *points, color=None, **kwargs):
        super().__init__(
            color=color if color is not None else style.WIRE,
            stroke_width=style.WIRE_WIDTH, **kwargs)
        self.set_points_as_corners([np.array(p, dtype=float) for p in points])


class Node(Dot):
    """Filled junction dot."""

    def __init__(self, point, **kwargs):
        super().__init__(point=point, radius=style.NODE_RADIUS,
                         color=style.WIRE, **kwargs)


class CurrentFlow(VGroup):
    """Dots streaming along a path - the visual grammar for current.

    `path` is any VMobject (typically an invisible Wire tracing the loop).
    Dots advance whenever the scene plays or waits; call `clear_updaters()`
    before fading out.
    """

    def __init__(self, path, n_dots=8, period=4.0, color=style.SIGNAL_A,
                 radius=0.045):
        super().__init__()
        self.path = path
        self.period = period
        self._t = 0.0
        for i in range(n_dots):
            d = Dot(radius=radius, color=color)
            d.offset = i / n_dots
            self.add(d)
        self.add_updater(self._advance)
        self._advance(self, 0.0)

    def _advance(self, _mob, dt):
        self._t += dt
        for d in self.submobjects:
            alpha = (self._t / self.period + d.offset) % 1.0
            d.move_to(self.path.point_from_proportion(alpha))
