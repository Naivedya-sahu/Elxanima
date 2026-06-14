# ElxAnima Template Library — Index

Copy these notes into the Obsidian vault (`04_Electronics/Templates/`)
once the KB ingestion pipeline is live. `topology_hash` fields fill in
when the fingerprint engine (spec P3) lands.

## Diode networks
- [[tpl-diode-iv-models]] — I-V curve, 0.7 V knee, ON/OFF equivalents (foundation)
- [[tpl-half-wave-rectifier]] — series diode, Vdc = (Vm−0.7)/π
- [[tpl-bridge-rectifier]] — 4-diode diamond, alternating D1+D4 / D2+D3 paths
- [[tpl-clipper-biased]] — flat-tops the waveform above VB + 0.7
- [[tpl-clamper-negative]] — C + diode shift the whole waveform down
- [[tpl-zener-regulator]] — shunt regulator, output pinned at Vz

## BJT bias networks
- [[tpl-bjt-fixed-bias]] — one RB, β-sensitive (the cautionary tale)
- [[tpl-bjt-emitter-bias]] — RE feedback, (β+1)·RE dilution
- [[tpl-bjt-voltage-divider-bias]] — Thevenin reduce + β-independence (the standard)
- [[tpl-bjt-collector-feedback]] — RB from collector, self-correcting loop

## Pending (next sessions)
- tpl-voltage-divider, tpl-thevenin, tpl-norton — P0 seeds referenced above
- BJT small-signal (re model), CE amplifier, emitter follower — needs AC
  analysis machinery
- Full-wave center-tap rectifier, voltage doubler
