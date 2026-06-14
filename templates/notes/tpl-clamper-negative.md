---
id: tpl-clamper-negative
type: circuit-template
domain: analog
topology_hash: pending
complexity: 1
tags: [analog, diode, waveshaping, dc-restore, elxanima]
scene: scenes/diode/clamper.py · NegativeClamper
render: uv run manim render -qh scenes/diode/clamper.py NegativeClamper
verified: pending-ltspice
subset_of: []
superset_of: [tpl-diode-iv-models]
appears_in: []
---

# Negative Clamper (DC shifter)

## Topology
Source → series C → output node. Shunt diode at node (anode at node,
cathode to ground). Load RL across output.

## Key Equations
- First positive peak: C charges to Vm − 0.7 (diode ON)
- Steady state: vout = vin − (Vm − 0.7)
- Positive peaks clamped at +0.7 V; swing preserved (2·Vm)

## Behavior
- Waveform shape untouched — entire signal shifted down by Vm − 0.7
- C acts as a battery in series once charged
- Requires RL·C ≫ T so C does not discharge between peaks

## Cause-Effect
| Change | Effect |
|---|---|
| Diode reversed | positive clamper (shifts up) |
| Bias battery added under diode | clamp level moves by VB |
| RL·C too small | output sags toward unclamped shape |

## Solve Sequence (recorded from scene)
1. Draw circuit
2. First quarter-cycle: diode ON, animate C charging to 9.3 V
3. After charge: output sweeps shifted down
4. Mark zero line, +0.7 clamp level, DC shift

## Test Values
Vm = 10 V → vC = 9.3 V, vout ∈ [−19.3, +0.7] V

## Related Templates
- [[tpl-clipper-biased]] — cuts instead of shifts
- [[tpl-half-wave-rectifier]] — same parts minus C
