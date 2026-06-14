"""Annotation helpers: current arrows, node labels (spec section 6.2:
annotate_current, label_node_voltage)."""

import numpy as np

from manim import RIGHT, UP, Arrow, Text, VGroup

from ..core import style


def current_arrow(start, end, label="", color=None, label_dir=UP):
    """Small arrow on a branch showing assumed current direction."""
    c = color if color is not None else style.SIGNAL_B
    arr = Arrow(np.array(start, dtype=float), np.array(end, dtype=float),
                buff=0, color=c, stroke_width=3.0,
                max_tip_length_to_length_ratio=0.35)
    grp = VGroup(arr)
    if label:
        t = Text(label, color=c).scale(0.38)
        t.next_to(arr, label_dir, buff=0.08)
        grp.add(t)
    return grp


def node_label(point, text, direction=UP + RIGHT, color=None, buff=0.1):
    """Voltage/name annotation at a node."""
    c = color if color is not None else style.LABEL
    t = Text(text, color=c).scale(style.LABEL_SCALE)
    t.next_to(np.array(point, dtype=float), direction, buff=buff)
    return t
