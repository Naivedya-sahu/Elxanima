---
id: tpl-bjt-emitter-bias
type: circuit-template
domain: analog
topology_hash: pending
complexity: 2
tags: [analog, bjt, bias, feedback, elxanima]
scene: scenes/bjt/emitter_bias.py · EmitterBias
render: uv run manim render -qh scenes/bjt/emitter_bias.py EmitterBias
verified: pending-ltspice
subset_of: [tpl-bjt-voltage-divider-bias]
superset_of: [tpl-bjt-fixed-bias]
appears_in: []
---

# BJT Emitter-Stabilized Bias

## Topology
Fixed bias + RE between emitter and ground. RE is inside the base loop
(reflected as (β+1)·RE).

## Key Equations
- Base loop: VCC − IB·RB − VBE − IE·RE = 0, with IE = (β+1)·IB
- IB = (VCC − VBE)/(RB + (β+1)·RE)
- VCE = VCC − IC·(RC + RE)

## Behavior
- RE adds DC negative feedback: any rise in IE raises VE, squeezes VBE,
  pulls IB back down
- (β+1)·RE in the denominator dilutes β sensitivity

## Cause-Effect
| Change | Effect |
|---|---|
| β↑ | IE↑ → VE↑ → VBE↓ → IB↓ — self-correcting |
| RE↑ | more stability, less headroom (VCE shrinks) |
| RE bypassed with cap | DC stability kept, AC gain restored |

## Solve Sequence (recorded from scene)
1. Draw circuit (fixed bias + RE)
2. Base KVL with the new IE·RE term highlighted
3. Substitute IE = (β+1)·IB, solve IB
4. IC, VCE
5. Feedback chain story: β↑ → ... → IB↓

## Test Values
VCC = 20 V, RB = 430 kΩ, RC = 2 kΩ, RE = 1 kΩ, β = 50
→ IB = 40.1 µA, IC = 2.0 mA, VCE ≈ 14.0 V

## Related Templates
- [[tpl-bjt-fixed-bias]] — what RE fixes
- [[tpl-bjt-voltage-divider-bias]] — stiffens the base side too
