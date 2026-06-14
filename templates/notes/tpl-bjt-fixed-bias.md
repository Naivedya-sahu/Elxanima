---
id: tpl-bjt-fixed-bias
type: circuit-template
domain: analog
topology_hash: pending
complexity: 2
tags: [analog, bjt, bias, dc-analysis, elxanima]
scene: scenes/bjt/fixed_bias.py · FixedBias
render: uv run manim render -qh scenes/bjt/fixed_bias.py FixedBias
verified: pending-ltspice
subset_of: [tpl-bjt-emitter-bias]
superset_of: []
appears_in: []
---

# BJT Fixed Bias

## Topology
VCC rail → RB → base. VCC rail → RC → collector. Emitter direct to ground.

## Key Equations
- Base loop: VCC − IB·RB − VBE = 0 → IB = (VCC − VBE)/RB
- IC = β·IB
- Collector loop: VCE = VCC − IC·RC
- Saturation check: IC < VCC/RC

## Behavior
- Simplest bias: one resistor sets IB, β multiplies it
- Q-point directly proportional to β → poor stability

## Cause-Effect
| Change | Effect |
|---|---|
| β↑ (temperature, device spread) | IC↑ proportionally, Q slides toward saturation |
| RB↑ | IB↓, IC↓, VCE↑ (toward cutoff) |
| RC↑ | load line steepens down, VCE↓ |

## Solve Sequence (recorded from scene)
1. Draw circuit, mark IB and IC
2. Base KVL builds term by term (component ↔ term glow sync)
3. Solve IB, multiply by β
4. Collector KVL → VCE
5. Load line + Q-point plotted
6. Punchline: Q rides on β — drifts

## Test Values
VCC = 12 V, RB = 470 kΩ, RC = 2.2 kΩ, β = 100
→ IB = 24 µA, IC = 2.4 mA, VCE = 6.7 V

## Related Templates
- [[tpl-bjt-emitter-bias]] — adds RE to fix the β problem
- [[tpl-bjt-voltage-divider-bias]] — the production answer
