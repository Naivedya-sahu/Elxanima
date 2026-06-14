---
id: tpl-zener-regulator
type: circuit-template
domain: analog
topology_hash: pending
complexity: 1
tags: [analog, zener, regulator, power, elxanima]
scene: scenes/diode/zener_regulator.py · ZenerRegulator
render: uv run manim render -qh scenes/diode/zener_regulator.py ZenerRegulator
verified: pending-ltspice
subset_of: []
superset_of: [tpl-diode-iv-models, tpl-voltage-divider]
appears_in: []
---

# Zener Shunt Regulator

## Topology
Vin → series R → output node. Zener (cathode up, reverse-biased) and RL
both shunt from node to ground.

## Key Equations
- Zener OFF (Vin·RL/(R+RL) < Vz): Vout = Vin·RL/(R+RL) — plain divider
- Zener ON: Vout = Vz, IZ = (Vin − Vz)/R − Vz/RL
- Turn-on input: Vin > Vz·(R+RL)/RL

## Behavior
- Below breakdown: passive divider, output tracks input
- Above: zener absorbs all excess current, output pinned at Vz
- Line regulation: ΔVout ≈ 0 for ΔVin (ideal)

## Cause-Effect
| Change | Effect |
|---|---|
| Vin↑ (zener ON) | IZ↑, Vout unchanged |
| RL↓ (heavier load) | needs more current; zener may drop out |
| R↑ | less wasted current, narrower regulation range |
| IZ > IZmax | thermal failure — check power rating |

## Solve Sequence (recorded from scene)
1. Draw circuit, note reverse-biased zener
2. Sweep Vin 8 → 16 V with live readouts
3. Transfer curve draws: divider slope, then flat at Vz
4. State flips OFF→ON at 13.3 V

## Test Values
Vz = 10 V, R = 1 kΩ, RL = 3 kΩ → regulates above Vin = 13.3 V

## Related Templates
- [[tpl-diode-iv-models]] — breakdown region exploited
- [[tpl-voltage-divider]] — the OFF-state circuit
