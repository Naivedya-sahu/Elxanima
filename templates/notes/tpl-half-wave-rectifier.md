---
id: tpl-half-wave-rectifier
type: circuit-template
domain: analog
topology_hash: pending
complexity: 1
tags: [analog, diode, rectifier, power, elxanima]
scene: scenes/diode/half_wave_rectifier.py · HalfWaveRectifier
render: uv run manim render -qh scenes/diode/half_wave_rectifier.py HalfWaveRectifier
verified: pending-ltspice
subset_of: [tpl-bridge-rectifier]
superset_of: [tpl-diode-iv-models]
appears_in: []
---

# Half-Wave Rectifier

## Topology
AC source → series diode → load resistor → return. One node pair, one diode.

## Key Equations
- vout = vin − 0.7 for vin > 0.7, else 0
- Vdc = (Vm − 0.7)/π ≈ 0.318·(Vm − 0.7)
- PIV = Vm (diode sees full peak in reverse)

## Behavior
- Passes positive half-cycles minus one diode drop; blocks negative halves
- Output: pulsating DC at input frequency

## Cause-Effect
| Change | Effect |
|---|---|
| Vm↑ | Vdc↑ proportionally, PIV↑ |
| Diode reversed | negative halves pass instead |
| f↑ | ripple frequency ↑ (filtering easier) |

## Solve Sequence (recorded from scene)
1. Draw circuit: source, diode, RL
2. Sweep input sine; diode ON/OFF state tracked live
3. Output draws in sync: vin − 0.7 or 0
4. Mark Vdc level, state PIV

## Test Values
Vm = 10 V, RL = 1 kΩ → Vdc ≈ 2.96 V

## Related Templates
- [[tpl-bridge-rectifier]] — both halves used
- [[tpl-clamper-negative]] — same parts, C added, different job
