---
id: tpl-clipper-biased
type: circuit-template
domain: analog
topology_hash: pending
complexity: 1
tags: [analog, diode, waveshaping, limiter, elxanima]
scene: scenes/diode/clipper.py · BiasedClipper
render: uv run manim render -qh scenes/diode/clipper.py BiasedClipper
verified: pending-ltspice
subset_of: []
superset_of: [tpl-diode-iv-models]
appears_in: []
---

# Biased Clipper (positive limiter)

## Topology
Source → series R → output node. Shunt branch at output: diode (anode at
node) in series with bias battery VB to ground.

## Key Equations
- Diode ON when vin > VB + 0.7
- ON: vout = VB + 0.7 (clamped)
- OFF: vout = vin (R carries no current, open output)

## Behavior
- Transfers input unchanged below the threshold; flat-tops everything above
- Clip level set by VB — tunable

## Cause-Effect
| Change | Effect |
|---|---|
| VB↑ | clip level rises |
| Diode reversed + VB reversed | negative limiter |
| Two opposed branches | double clipper (slicer) |

## Solve Sequence (recorded from scene)
1. Draw circuit, mark clip branch
2. Sweep input; diode tint flips at threshold
3. Output follows then flattens at VB + 0.7
4. Threshold line marked on output axes

## Test Values
Vm = 8 V, VB = 4 V → clip at 4.7 V

## Related Templates
- [[tpl-clamper-negative]] — shifts instead of cuts
- [[tpl-diode-iv-models]] — switch model in action
