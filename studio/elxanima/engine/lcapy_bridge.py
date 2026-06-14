"""Lcapy bridge - the symbolic core of the Circuit State Engine (spec P1).

Lcapy does the math; Elxanima does the animation. This module is the only
place that touches the lcapy API, so version quirks stay contained.

Verified against lcapy 1.26:
    quantities expose .dc (DC steady state), .expr (sympy), .fval (float)
    Circuit.thevenin(n1, n2) returns a source with .V and .Z
"""

from lcapy import Circuit as _LcapyCircuit


class SolvedCircuit:
    """Wraps an lcapy Circuit built from a netlist string.

    Netlist format (SPICE-like, one element per line):
        V1 1 0 9
        R1 1 2 6000
        R2 2 0 3000
    """

    def __init__(self, netlist: str):
        self.netlist = netlist.strip()
        self.cct = _LcapyCircuit(self.netlist)

    # ---- node / branch queries -----------------------------------------
    def node_voltage(self, node) -> float:
        """DC voltage at a node (volts)."""
        return self.cct[node].V.dc.fval

    def node_voltage_expr(self, node):
        """Symbolic node voltage (sympy expression)."""
        return self.cct[node].V.dc.expr

    def branch_current(self, name: str) -> float:
        """DC current through a named element (amps)."""
        return self.cct[name].I.dc.fval

    def branch_voltage(self, name: str) -> float:
        """DC voltage across a named element (volts)."""
        return self.cct[name].V.dc.fval

    def component_value(self, name: str) -> float:
        """Element value as given in the netlist."""
        return float(self.cct[name].cpt.args[0])

    def node_voltage_fn(self, node):
        """Node voltage as a callable of the symbolic elements.

        Leave element values blank in the netlist (e.g. `R2 2 0`) to make
        them symbolic; returns (callable, [symbol names sorted]).
        """
        import sympy
        expr = self.cct[node].V.dc.expr
        syms = sorted(expr.free_symbols, key=str)
        return sympy.lambdify(syms, expr), [str(s) for s in syms]

    # ---- reductions ------------------------------------------------------
    def thevenin(self, n1, n2):
        """Thevenin equivalent looking into port (n1, n2) -> (Vth, Rth)."""
        th = self.cct.thevenin(n1, n2)
        return th.Voc.dc.fval, float(th.Z.expr)

    def norton(self, n1, n2):
        """Norton equivalent -> (In, Rn)."""
        no = self.cct.norton(n1, n2)
        return no.Isc.dc.fval, float(no.Z.expr)


# ---- pure value math for transformation ops (no lcapy needed) ------------
def series(*values: float) -> float:
    return sum(values)


def parallel(*values: float) -> float:
    inv = sum(1.0 / v for v in values)
    return 1.0 / inv


def source_transform_v_to_i(v: float, r: float):
    """Voltage source + series R -> current source + parallel R."""
    return v / r, r


def source_transform_i_to_v(i: float, r: float):
    """Current source + parallel R -> voltage source + series R."""
    return i * r, r
