---
id: tpl-bjt-voltage-divider-bias
type: circuit-template
domain: analog
topology_hash: pending
complexity: 2
tags: [analog, bjt, bias, thevenin, elxanima]
scene: scenes/bjt/voltage_divider_bias.py · VoltageDividerBias
render: uv run manim render -qh scenes/bjt/voltage_divider_bias.py VoltageDividerBias
verified: pending-ltspice
subset_of: []
superset_of: [tpl-bjt-emitter-bias, tpl-voltage-divider, tpl-thevenin]
appears_in: []
---

# BJT Voltage-Divider Bias

## Topology
R1/R2 divider from VCC holds the base. RC at collector, RE at emitter.
The industry-standard bias network.

## Key Equations
- Thevenin reduce the divider: VTH = VCC·R2/(R1+R2), RTH = R1‖R2
- IB = (VTH − VBE)/(RTH + (β+1)·RE)
- IC ≈ β·IB, VCE = VCC − IC·(RC + RE)
- Design rule: β·RE ≫ RTH (≈10×) → IC ≈ (VTH − VBE)/RE, β drops out

## Behavior
- Stiff divider pins the base voltage; RE feedback pins the emitter current
- Q-point essentially β-independent — survives device swaps and temperature

## Cause-Effect
| Change | Effect |
|---|---|
| β: 100 → 200 | IC moves only a few percent |
| R2↓ | VTH↓ → IC↓ |
| RE↑ | stability↑, gain↓ (unless bypassed) |
| Divider too stiff (R1,R2 tiny) | wasted supply current |

## Solve Sequence (recorded from scene)
1. Draw full network
2. thevenin_reduce(R1, R2): divider morphs into VTH + RTH on screen
3. Solve base loop with (β+1)·RE
4. IC, VCE
5. Punchline: β·RE ≫ RTH → β-independent
6. Load line + Q

## Test Values
VCC = 22 V, R1 = 39 kΩ, R2 = 3.9 kΩ, RC = 10 kΩ, RE = 1.5 kΩ, β = 100
→ VTH = 2.0 V, RTH = 3.55 kΩ, IB = 8.4 µA, IC = 0.84 mA, VCE ≈ 12.4 V

## Related Templates
- [[tpl-thevenin]] — the reduction move (P0 seed, pending)
- [[tpl-voltage-divider]] — the base network alone
- [[tpl-bjt-emitter-bias]] — same emitter-side trick
