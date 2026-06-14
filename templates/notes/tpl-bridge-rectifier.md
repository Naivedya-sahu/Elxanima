---
id: tpl-bridge-rectifier
type: circuit-template
domain: analog
topology_hash: pending
complexity: 2
tags: [analog, diode, rectifier, power, elxanima]
scene: scenes/diode/bridge_rectifier.py · BridgeRectifier
render: uv run manim render -qh scenes/diode/bridge_rectifier.py BridgeRectifier
verified: pending-ltspice
subset_of: []
superset_of: [tpl-half-wave-rectifier, tpl-diode-iv-models]
appears_in: []
---

# Full-Wave Bridge Rectifier

## Topology
Four diodes in a diamond. AC across top/bottom vertices (A, C); DC out
across right/left vertices (B = +, D = −). All diodes steer toward B,
away from D.

## Key Equations
- vout = |vin| − 1.4 (two diode drops per path)
- Vdc = 2·(Vm − 1.4)/π ≈ 0.636·(Vm − 1.4)
- PIV per diode = Vm − 0.7 (half the center-tap requirement)

## Behavior
- Positive half: D1 + D4 conduct. Negative half: D2 + D3 conduct
- Load current flows the SAME direction both halves
- Ripple at 2× input frequency

## Cause-Effect
| Change | Effect |
|---|---|
| One diode opens | degrades to half-wave |
| Vm < 1.4 V | no output (dead zone) |
| vs center-tap | no special transformer, but 2 drops instead of 1 |

## Solve Sequence (recorded from scene)
1. Draw bridge diamond, source, load
2. Positive half: highlight D1+D4 path, current dots traverse
3. Negative half: highlight D2+D3 path — note load direction unchanged
4. Output |sin| builds in sync
5. Vdc + PIV takeaway

## Test Values
Vm = 10 V → Vdc ≈ 5.47 V

## Related Templates
- [[tpl-half-wave-rectifier]] — the simpler ancestor
- [[tpl-diode-iv-models]] — per-diode model
