"""Waveform axes + tracker-driven sweep animation.

The 3b1b move: a ValueTracker drives time; input and output curves draw
themselves simultaneously while the circuit reacts. Scenes create one
tracker and any number of Sweeps bound to it.
"""

import numpy as np

from manim import (
    DOWN, LEFT, UP, Axes, Dot, Text, VGroup, always_redraw,
)

from ..core import style


def signal_axes(x_max=2.0, y_max=12.0, x_len=3.4, y_len=2.2,
                title="", title_color=None):
    """Minimal dark-style axes for a time-domain signal."""
    ax = Axes(
        x_range=[0, x_max, x_max],
        y_range=[-y_max, y_max, y_max],
        x_length=x_len,
        y_length=y_len,
        tips=False,
        axis_config={
            "color": style.GROUND_REF,
            "stroke_width": 2,
            "include_ticks": False,
        },
    )
    group = VGroup(ax)
    if title:
        t = Text(title, color=title_color or style.LABEL).scale(0.4)
        t.next_to(ax, UP, buff=0.12)
        group.add(t)
    group.axes = ax
    return group


class Sweep(VGroup):
    """Curve + leading dot that draw as `tracker` advances.

    Add to scene once; then play tracker.animate.set_value(...) with
    rate_func=linear and the trace draws itself.
    """

    def __init__(self, axes, func, tracker, color, stroke_width=3.0,
                 dot_radius=0.05, step=0.005):
        super().__init__()
        eps = 1e-3
        self.curve = always_redraw(lambda: axes.plot(
            func, x_range=[0, max(tracker.get_value(), eps), step],
            color=color, stroke_width=stroke_width, use_smoothing=False))
        self.dot = always_redraw(lambda: Dot(
            axes.c2p(tracker.get_value(), func(tracker.get_value())),
            radius=dot_radius, color=color))
        self.add(self.curve, self.dot)
