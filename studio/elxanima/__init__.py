"""ElxAnima - circuit knowledge system: animated circuit solving on Manim."""

from .core import style
from .core.base import ElxScene
from .primitives.annotations import current_arrow, node_label
from .primitives.components import (
    ACSource, BJT, Capacitor, CurrentSource, Diode, Ground, Inductor,
    Resistor, VoltageSource, Zener,
)
from .primitives.wires import CurrentFlow, Node, Wire
from .plots.waveform import Sweep, signal_axes

__version__ = "0.1.0"
