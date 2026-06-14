---
id: tpl-bjt-collector-feedback
type: circuit-template
domain: analog
topology_hash: pending
complexity: 2
tags: [analog, bjt, bias, feedback, elxanima]
scene: scenes/bjt/collector_feedback.py · CollectorFeedback
render: uv run manim render -qh scenes/bjt/collector_feedback.py CollectorFeedback
verified: pending-ltspice
subset_of: []
superset_of: [tpl-bjt-fixed-bias]
appears_in: []
---

# BJT Collector-Feedback Bias

## Topology
RB runs from the COLLECTOR node (not VCC) to the base. RC above the
collector, RE at the emitter. The feedback resistor closes a DC loop.

## Key Equations
- KVL (VCC → RC → RB → VBE → RE):
  VCC − IC'·RC − IB·RB − VBE − IE·RE = 0, IC' ≈ IC = β·IB
- IB = (VCC − VBE)/(RB + β·(RC + RE))
- VCE = VCC − IC·(RC + RE)

## Behavior
- Collector voltage drives the base current: IC↑ → VC↓ → IB↓ → corrected
- β·(RC+RE) term swamps RB → Q-point stabilized with ONE extra wire

## Cause-Effect
| Change | Effect |
|---|---|
| β↑ | denominator grows with β → IC nearly flat |
| RB↓ | heavier feedback, Q stiffer, input impedance drops (AC) |
| RC↑ | more feedback authority |

## Solve Sequence (recorded from scene)
1. Draw circuit, highlight feedback path RB: collector → base
2. KVL walk through VCC–RC–RB–VBE–RE, terms glow-synced
3. Approximate IC' ≈ IC, solve IB
4. IC, VCE
5. Feedback chain: IC↑ → VC↓ → IB↓ → corrected

## Test Values
VCC = 10 V, RB = 250 kΩ, RC = 4.7 kΩ, RE = 1.2 kΩ, β = 90
→ IB = 11.9 µA, IC ≈ 1.07 mA, VCE ≈ 3.7 V

## Related Templates
- [[tpl-bjt-fixed-bias]] — same parts, RB re-routed
- [[tpl-bjt-voltage-divider-bias]] — alternative stabilization
