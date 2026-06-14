---
id: tpl-diode-iv-models
type: circuit-template
domain: analog
topology_hash: pending
complexity: 1
tags: [analog, diode, semiconductor, foundation, elxanima]
scene: scenes/diode/diode_iv_models.py · DiodeIVModels
render: uv run manim render -qh scenes/diode/diode_iv_models.py DiodeIVModels
verified: pending-ltspice
subset_of: []
superset_of: []
appears_in: [tpl-half-wave-rectifier, tpl-bridge-rectifier, tpl-clipper-biased, tpl-clamper-negative]
---

# Diode I-V Characteristic & Models

## Topology
Single diode, terminal pair. Foundation concept, not a network.

## Key Equations
- Shockley: iD = Is·(e^(vD/n·VT) − 1), VT ≈ 26 mV
- Practical model: OFF for vD < 0.7 V; vD ≈ 0.7 V when conducting

## Behavior
- One-way valve: conducts anode → cathode once vD ≥ 0.7 V (Si)
- Reverse: open circuit (until breakdown — see [[tpl-zener-regulator]])

## Cause-Effect
| Change | Effect |
|---|---|
| T↑ | knee voltage ↓ (~−2 mV/°C) |
| Ge instead of Si | knee 0.3 V instead of 0.7 V |
| vD < 0.7 | iD ≈ 0, branch open |

## Solve Sequence
1. Draw symbol, mark anode/cathode, conduction direction
2. Plot exponential I-V
3. Mark 0.7 V knee
4. Morph to piecewise model (open / 0.7 V battery)
5. Show both equivalent circuits

## Related Templates
- [[tpl-half-wave-rectifier]] — first application
- [[tpl-zener-regulator]] — reverse breakdown exploited
