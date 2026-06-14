# ElxAnima — Project Specification
**Version:** 0.3  
**Status:** Pre-triage · Pending feature triage session  
**Author:** Naivedya Sahu  
**Date:** 2026-06-09  
---
## 1. Vision
ElecManim is a **circuit knowledge system** with three layers:
1. **Animation engine** — transforms circuits step-by-step with meaningful visual deltas, synchronized with equations
2. **Template library** — stores solved topologies with behavior records, composable via subset/superset relationships
3. **RAG knowledge base** — Obsidian vault is the retrieval corpus; every solved circuit grows the library
**One-line goal:** Describe or draw a circuit → get a complete animated solution embedded in your Obsidian note, with symbolic proof and LTSpice-verified numerical confirmation.
---
## 2. What This System Is Not
- Not a static circuit renderer
- Not a Manim tutorial wrapper
- Not a SPICE GUI replacement
- Not an isolated animation tool
It is a **living circuit knowledge base where every piece of knowledge has an animated proof and a numerical verification attached.**
---
## 3. Core Design Principles
| Principle | Implementation |
|---|---|
| Circuit = live graph | Nodes + branches as data structure, not image |
| Animation = delta only | Minimum change per operation; non-involved elements do not move |
| Equation + circuit are synchronized | Component highlight ↔ equation term highlight, spatially linked |
| Templates are knowledge units | Topology + behavior + parameters + solve sequence + cause-effect + relationships |
| Every template is verifiable | LTSpice numerical check runs against every stored template |
| Vault grows with use | Every novel solved circuit becomes a candidate template |
| LLM is optional and pluggable | System fully functional without LLM; LLM accelerates, not enables |
| Offline-first | All core functions work without internet |
---
## 4. Technology Stack
### 4.1 Confirmed Components
| Component | Version | Role |
|---|---|---|
| **Manim Community** | v0.20.1 | Animation engine. Cairo renderer (CPU) primary; OpenGL optional. PyAV bundled — no system FFmpeg needed. |
| **Lcapy** | latest | Symbolic circuit solver. Wraps SymPy + NetworkX. Provides: DC/AC/transient/noise analysis, MNA, mesh, state-space, CircuiTikZ output. **Replaces custom solver.** |
| **CircuiTikZ** | 1.8.6 | Circuit description language (input) + static figure format (output). Built on TikZ/PGF. Bipoles, tripoles, logic gates, amplifiers — full component set. |
| **NetworkX** | — | Circuit graph (pulled in via Lcapy). Topology fingerprinting and loop detection. |
| **SymPy** | ≥1.12 | Symbolic math (pulled in via Lcapy). Transfer functions, equation display. |
| **LTSpice** | 26.0.1 | Numerical SPICE verification layer. Windows/macOS freeware. Final ground truth for circuit templates. |
| **PyLTSpice / spicelib** | latest | Python bridge to LTSpice. Netlist editing, batch simulation, `.raw` file parsing, system report generation. |
| **Obsidian** | current | Primary output destination + RAG corpus. |
| **GraphRAG / ObsidianRAG** | current | Wikilink-aware vector retrieval. Follows `[[links]]` = traverses subset/superset template graph. Hybrid Vector + BM25 search. |
| **Ollama** | installed | Local LLM backend. Already on both machines (RTX 3060 + RTX 5060). |
| **FastAPI + uvicorn** | latest | Local HTTP server for Obsidian plugin ↔ Python bridge. *(Pending OD-1 confirm.)* |
| **scipy** | ≥1.12 | Numerical Bode, filter analysis. |
| **click** | ≥8.0 | CLI interface. |
| **pyyaml + jsonschema** | latest | YAML config parsing and validation. |
| **jinja2** | ≥3.1 | TikZ template rendering. |
### 4.2 Architecture Decision: Lcapy as Engine Core
Lcapy natively provides:
- Symbolic circuit solving (SymPy-backed)
- Circuit graph via NetworkX (`CircuitGraph` class)
- CircuiTikZ schematic output
- All standard analysis types
**The Circuit State Engine is a Lcapy orchestration layer, not a ground-up solver.** Lcapy handles the math. ElecManim handles the animation delta, the visual language, and the Obsidian integration.
---
## 5. System Architecture
```
┌───────────────────────────────────────────────────────────────┐
│                        ACCESS LAYER                            │
│                                                                │
│   [Obsidian Plugin]      [YAML / CLI]        [Python API]     │
│   Command palette        elecmanim render     import elecmanim │
│   Wizard UI              config.yaml          custom scenes    │
└──────────────────────────────┬────────────────────────────────┘
                               │
┌──────────────────────────────▼────────────────────────────────┐
│                     TRANSLATION LAYER                          │
│                    (LLM — pluggable slot)                      │
│                                                                │
│   Natural language ──► structured YAML descriptor             │
│   Handwritten sketch ──► circuit graph JSON                    │
│   Handwritten equation ──► operation list                      │
│                                                                │
│   Backends: Ollama (local) │ Claude API (cloud) │ None        │
└──────────────────────────────┬────────────────────────────────┘
                               │
┌──────────────────────────────▼────────────────────────────────┐
│                   CIRCUIT STATE ENGINE                         │
│                                                                │
│   Circuit graph (nodes + branches)                             │
│   ┌─────────────────────────────────────────────┐             │
│   │               LCAPY CORE                     │             │
│   │  Symbolic solver │ NetworkX graph            │             │
│   │  CircuiTikZ out  │ SymPy expressions         │             │
│   └─────────────────────────────────────────────┘             │
│                                                                │
│   Operation queue → delta diff → Manim animation emit         │
│                                                                │
│   Transformation ops:                                          │
│   series_combine │ parallel_combine │ thevenin_reduce          │
│   norton_convert │ source_transform │ impedance_substitute      │
│   replace_with_equivalent │ label_node_voltage                 │
│   annotate_current │ apply_kvl │ apply_kcl                     │
└─────────────────────┬────────────────────┬────────────────────┘
                      │                    │
        ┌─────────────▼───────┐  ┌─────────▼──────────────┐
        │    DRAW MODE         │  │    SIMULATE MODE        │
        │                      │  │                         │
        │ Animate circuit      │  │ After reduction:        │
        │ transformation       │  │ BodePlot, PhasorDiagram │
        │ step by step         │  │ SignalTrace, StepResp   │
        │                      │  │ PoleZero, Nyquist       │
        │ Circuit + equation   │  │                         │
        │ synchronized view    │  │ Triggered from final    │
        └──────────┬───────────┘  │ or intermediate state   │
                   │              └──────────┬──────────────┘
                   └──────────┬─────────────┘
                              │
        ┌─────────────────────▼──────────────────────────────┐
        │                RENDER PIPELINE                      │
        │                                                     │
        │  Manim CE → .gif / .mp4                             │
        │  Lcapy → CircuiTikZ .tex                            │
        └─────────────────────┬───────────────────────────────┘
                              │
        ┌─────────────────────▼──────────────────────────────┐
        │               VERIFICATION LAYER                    │
        │                                                     │
        │  PyLTSpice → generate netlist → run LTSpice        │
        │  Parse .raw → extract node voltages, currents       │
        │  Compare vs Lcapy symbolic results                  │
        │  Generate system report (PASS / FAIL / DELTA)       │
        └─────────────────────┬───────────────────────────────┘
                              │
        ┌─────────────────────▼──────────────────────────────┐
        │              OUTPUT PIPELINE                        │
        │                                                     │
        │  Priority 1: Obsidian embed (.gif / .mp4)          │
        │  Priority 2: Standalone video                       │
        │  Priority 3: TikZ static figure (.tex)             │
        │  Priority 4: Interactive web (future)              │
        │                                                     │
        │  + Template entry created in Obsidian vault         │
        │  + LTSpice report attached to template note         │
        └─────────────────────────────────────────────────────┘
```
---
## 6. Circuit State Engine — Detail
### 6.1 Circuit as Graph
```python
Circuit:
  nodes: [N1, N2, N3, GND]
  branches: [
    Branch(N1→N2, component=Resistor(10kΩ, id="R1")),
    Branch(N2→N3, component=Capacitor(100nF, id="C1")),
    Branch(N1→GND, component=VoltageSource(5V, id="Vs")),
    Branch(N3→GND, component=Wire()),
  ]
  manim_registry: { "R1": VGroup, "C1": VGroup, ... }
```
Ground truth is the graph. Manim objects are rendered view of the graph. Lcapy operates on the graph.
### 6.2 Transformation Operations
Each operation has defined before/after state and a minimum-delta animation:
| Operation | Visual behavior |
|---|---|
| `series_combine(R1, R2)` | R1+R2 glow → compress together → R_eq appears → label shows R1+R2 value → wire reconnects |
| `parallel_combine(R1, R2)` | Both highlight → collapse to single R_eq → label shows R1‖R2 formula |
| `thevenin_reduce(port)` | Left-of-port fades → V_th source + Z_th appear at port |
| `norton_convert(thevenin)` | V_th + series Z animates swap → I_N + parallel Z |
| `source_transform(branch)` | Voltage + series R → current source + parallel R, in-place swap |
| `impedance_substitute(C, ω)` | Capacitor symbol morphs → `1/jωC` label (or numerical value) |
| `replace_with_equivalent(subckt, model)` | Subcircuit fades → small-signal model appears (e.g. BJT → rπ + gm·vbe) |
| `label_node_voltage(node)` | Node gets voltage annotation derived from current state |
| `annotate_current(branch)` | Current arrow + value appears on branch |
| `apply_kvl(mesh)` | Mesh loop highlights → equation builds term by term beside circuit |
| `apply_kcl(node)` | Node highlights → current arrows appear → equation builds |
### 6.3 Synchronized View
Circuit and equation occupy split screen. Every operation updates both simultaneously:
```
LEFT (circuit)                    RIGHT (equation)
─────────────────────────         ─────────────────────────
R1 glows yellow          ←───→    -R1·I term appears
R2 glows yellow          ←───→    -R2·I term appears
Vs glows                 ←───→    +Vs term appears
                                  = 0 closes
```
Spatial arrows link component to its equation term during animation. Arrows fade after equation complete.
### 6.4 Topology Fingerprinting
```python
topology_hash(circuit_graph):
  # Normalize: sort nodes, canonicalize branch directions
  # Hash: component TYPES + connectivity ONLY
  # Ignore: labels, values, positions, orientations
  # Result: RC lowpass hash identical regardless of R value, label, or drawing orientation
```
Enables template matching: present any RC lowpass → system recognizes it → retrieves stored solve sequence.
---
## 7. Template Library
### 7.1 Template Data Structure
```
Template: <Name>
─────────────────────────────────────────────────────
IDENTITY
  id: tpl-rc-lowpass
  type: circuit-template
  domain: analog
  topology_hash: a3f9c2b1
  complexity: 1  (1=primitive, 2=compound, 3=complex)
TOPOLOGY
  Circuit graph (nodes + branches + component types)
BEHAVIOR
  Role: [description]
  Pass/stop/operating conditions
  Key characteristics
PARAMETERS
  Symbolic expressions (SymPy)
  Key equations
SOLVE SEQUENCE
  Ordered list of transformation operations
  Recorded from initial solve; replayable
CAUSE-EFFECT RECORDS
  Parameter changes → observable behavioral changes
  e.g.: R↑ → fc↓ → passband narrows
SUBSET OF
  [[parent-template-ids]]
SUPERSET OF (contains as sub-circuits)
  [[child-template-ids]]
APPEARS IN
  [[circuit-ids where this topology is a subcircuit]]
VERIFICATION
  LTSpice report: PASS/FAIL + delta percentage
  Last verified: date
  Verification conditions: component values used
```
### 7.2 Seed Template Priority (v1)
| Priority | Template | Domain | Complexity |
|---|---|---|---|
| P0 | Voltage Divider | Circuit | 1 |
| P0 | RC Low-Pass Filter | Analog | 1 |
| P0 | RC High-Pass Filter | Analog | 1 |
| P0 | RL Circuit | Circuit | 1 |
| P0 | Thevenin Equivalent | Circuit | 1 |
| P0 | Norton Equivalent | Circuit | 1 |
| P1 | RLC Series Resonance | Analog | 2 |
| P1 | Op-Amp Inverting Amp | Analog | 2 |
| P1 | Op-Amp Non-Inverting | Analog | 2 |
| P1 | Op-Amp Integrator | Analog | 2 |
| P1 | 2nd Order Low-Pass | Analog | 2 |
| P1 | KVL Mesh (2-mesh) | Circuit | 2 |
| P2 | Sallen-Key Filter | Analog | 3 |
| P2 | Common-Source Amp | Analog | 3 |
| P2 | BJT Small-Signal | Analog | 3 |
| P2 | PID Controller | Control | 2 |
| P2 | Phase-Lead Compensator | Control | 2 |
### 7.3 Obsidian Note Schema (per template)
```markdown
---
id: tpl-rc-lowpass
type: circuit-template
domain: analog
topology_hash: a3f9c2b1
complexity: 1
tags: [analog, filter, passive, first-order, elecmanim]
animation: "[[RC_LowPass_solve_20260609.gif]]"
tikz: "[[rc_lowpass_schematic.tex]]"
ltspice_report: "[[RC_LowPass_LTSpice_Report_20260609.md]]"
verified: 2026-06-09
subset_of: [tpl-rlc-series, tpl-sallen-key]
superset_of: []
appears_in: [tpl-anti-alias, tpl-phase-shift-osc]
---
# RC Low-Pass Filter
![[RC_LowPass_solve_20260609.gif]]
## Topology
[CircuiTikZ static render or description]
## Key Equations
$$H(j\omega) = \frac{1}{1 + j\omega RC}$$
$$f_c = \frac{1}{2\pi RC}$$
## Behavior
- Role: frequency-selective voltage divider
- Pass band: DC to f_c (0 dB)
- At f_c: −3 dB, −45° phase
- Above f_c: −20 dB/decade rolloff
## Cause-Effect
| Change | Effect |
|---|---|
| R↑ | f_c↓, passband narrows |
| C↑ | f_c↓, passband narrows |
| ω→0 | \|H\|→1, full pass |
| ω→∞ | \|H\|→0, blocked |
## Solve Sequence
1. Draw circuit
2. Substitute C → 1/jωC
3. Identify as voltage divider
4. Write H(jω)
5. Compute |H|, ∠H
6. Animate Bode
## LTSpice Verification
Status: PASS  
[[RC_LowPass_LTSpice_Report_20260609.md]]
## Related Templates
- [[tpl-rc-highpass]] — same topology, C and R positions swapped
- [[tpl-rlc-series]] — this template + inductor added
- [[tpl-sallen-key]] — this topology + op-amp feedback
- [[tpl-voltage-divider]] — parent primitive
```
---
## 8. LTSpice Verification Layer
### 8.1 Purpose
Every template in the library carries a LTSpice-generated verification report. System automatically:
1. Converts ElecManim circuit graph → SPICE netlist via PyLTSpice
2. Runs transient + AC analysis
3. Parses `.raw` output
4. Compares key metrics (node voltages, transfer function, fc, gain) against Lcapy symbolic results
5. Generates structured report
### 8.2 System Report Format
```markdown
# LTSpice Verification Report
**Template:** RC Low-Pass Filter (tpl-rc-lowpass)  
**Date:** 2026-06-09  
**Status:** PASS  
## Test Conditions
- R1 = 15.9 kΩ
- C1 = 10 nF
- Expected fc = 1.00 kHz
## Results
| Metric | Lcapy Symbolic | LTSpice Numerical | Delta | Status |
|---|---|---|---|---|
| fc (−3dB) | 1000.0 Hz | 998.7 Hz | 0.13% | PASS |
| DC gain | 1.000 | 0.9998 | 0.02% | PASS |
| Phase at fc | −45.0° | −44.87° | 0.29% | PASS |
| Rolloff slope | −20 dB/dec | −19.94 dB/dec | 0.30% | PASS |
## Simulation Files
- Netlist: `ltspice/tpl-rc-lowpass.net`
- Raw output: `ltspice/tpl-rc-lowpass.raw`
## Pass Threshold
All metrics within ±2% of symbolic result.
```
### 8.3 Automation API
```python
from elecmanim.verification import LTSpiceVerifier
verifier = LTSpiceVerifier(
    circuit=rc_lowpass_graph,
    lcapy_results=symbolic_results,
    sim_types=["AC", "TRAN"],
    test_values={"R1": "15.9k", "C1": "10n"},
    pass_threshold=0.02  # 2% tolerance
)
report = verifier.run()
report.save_to_obsidian(vault_path, template_id="tpl-rc-lowpass")
```
---
## 9. Obsidian RAG Integration
### 9.1 GraphRAG — Why It Fits
Obsidian's `[[wikilink]]` graph maps directly to circuit subset/superset relationships:
```
[[tpl-rc-lowpass]] ──subset_of──► [[tpl-rlc-series]]
                   ──appears_in──► [[tpl-sallen-key]]
                   ──appears_in──► [[tpl-anti-alias]]
```
GraphRAG traverses these links when querying. Query for a complex filter → retrieves all constituent sub-template notes → LLM has full context of how the topology decomposes.
### 9.2 Query Flow
```
New circuit presented
        ↓
Topology fingerprint computed
        ↓
Vector search against vault (ObsidianRAG)
        ↓
Graph traversal via wikilinks (GraphRAG)
        ↓
Retrieved: matching templates + their parents + their children
        ↓
LLM composes operation sequence from retrieved solve sequences
        ↓
Circuit State Engine executes
        ↓
New animation + new template entry added to vault
        ↓
Vault graph grows
```
### 9.3 Vault Path Conventions
```
vault/
├── 09_Media/animations/          ← .gif and .mp4 outputs
│   └── {TemplateName}_{YYYYMMDD}.gif
├── 04_Electronics/
│   ├── Templates/                ← one note per circuit template
│   │   ├── tpl-rc-lowpass.md
│   │   ├── tpl-rlc-series.md
│   │   └── ...
│   └── Solutions/                ← solved problem instances
│       └── {ProblemName}_{YYYYMMDD}.md
└── ltspice/                      ← verification files
    ├── {template_id}.net
    └── {template_id}.raw
```
---
## 10. User Access Tiers
### Tier 1 — Non-coder (Obsidian Plugin)
Command palette entries:
- `ElecManim: Animate concept` — domain → topic → parameters → render
- `ElecManim: Animate problem` — guided GIVEN/FIND/SOLVE flow
- `ElecManim: Render from config` — points to `.yaml` in vault
- `ElecManim: Insert last render` — re-embeds most recent output
- `ElecManim: Open settings`
Wizard flow: select domain → select topic (from template library) → fill parameters (smart defaults) → select format → render → embed at cursor.
### Tier 2 — Config User (YAML/CLI)
```yaml
elecmanim:
  version: "1"
  mode: concept
  domain: analog
  topic: rc_lowpass_filter
  parameters:
    title: "RC Low-Pass Filter"
    components:
      - type: resistor
        label: R1
        value: "15.9kΩ"
      - type: capacitor
        label: C1
        value: "10nF"
    show_bode: true
    annotate_corner_frequency: true
    run_ltspice_verify: true
  output:
    format: gif
    quality: medium
    embed_note: "04_Electronics/Analog/RC_Filter.md"
```
CLI: `elecmanim render config.yaml`
### Tier 3 — Developer (Python API)
```python
from elecmanim import ElecScene, Circuit
from elecmanim.ops import series_combine, impedance_substitute, apply_kvl
from elecmanim.plots import BodePlot
class RCLowPassSolve(ElecScene):
    def construct(self):
        ckt = Circuit.from_netlist("Vs N1 0 5; R1 N1 N2 10k; C1 N2 0 10n")
        self.draw_circuit(ckt)
        self.wait(1)
        self.apply(impedance_substitute(ckt["C1"], domain="jw"))
        self.wait(0.5)
        self.apply(thevenin_reduce(ckt, port=("N2", "0")))
        ...
```
---
## 11. Domain Coverage — v1
All 6 domains confirmed. Two animation types each: concept explanation + problem walkthrough.
| Domain | Concept Animations | Problem Animations |
|---|---|---|
| **Circuit Theory** | KVL/KCL, Thevenin, Norton, mesh current flow | 2-mesh solve, nodal analysis, source transform chain |
| **Analog** | RC/RL/RLC filters, op-amp topologies, Bode construction | Filter design from spec, op-amp gain solve, corner freq calc |
| **Signals & Systems** | Fourier build-up, Laplace pairs, convolution | Find H(s), stability check, pole-zero from TF |
| **Control Systems** | Block diagram reduction, root locus, PID response | Find gain K for spec, compensator design |
| **Digital** | Timing diagram (SPI/I2C), FSM, gate propagation | Logic minimization, FF timing analysis |
| **EM / TL** | E/B field vectors, standing waves, reflections | Matching network, stub design |
---
## 12. Visual Language
### Color System
| Role | Hex | Usage |
|---|---|---|
| Background | `#0D0D0D` | Scene background |
| Signal A | `#58C4DD` | Primary signal, active highlight |
| Signal B | `#FF6B6B` | Secondary signal, derived quantity alert |
| Passive component | `#FFD166` | R, L, C default color |
| Active component | `#A8DADC` | Op-amp, transistor |
| Label / annotation | `#E8E8E8` | Text, equation terms |
| Derived quantity | `#95E06C` | Computed values, results |
| Ground / reference | `#888888` | GND, reference node |
| Emphasis | `#F4A261` | Highlight ring, transition state |
### Animation Timing
| Scene type | Duration |
|---|---|
| Concept scene | 30–90 seconds |
| Problem scene | 60–180 seconds |
| GIF output | Loops seamlessly |
| MP4 output | No loop |
---
## 13. Build Phases
| Phase | Deliverable | Key dependencies | Est. effort |
|---|---|---|---|
| **P1** | Circuit State Engine: Lcapy wrapper + 5 core ops + delta animation | None blocking | 3–4 days |
| **P2** | Template data structure + 10 seed templates (P0 set) | P1 | 2 days |
| **P3** | Topology fingerprinting + subset graph | P2 | 1–2 days |
| **P4** | Obsidian output pipeline + note schema | P1 | 1 day |
| **P5** | Simulate mode: BodePlot, PhasorDiagram, SignalTrace | P1 | 2–3 days |
| **P6** | LTSpice verification layer + report generation | P2 | 2 days |
| **P7** | YAML config + CLI | P1, P5 | 1 day |
| **P8** | FastAPI local server | P7, OD-1 resolved | 1 day |
| **P9** | Obsidian plugin (TypeScript) | P8 | 3 days |
| **P10** | LLM translation layer (Ollama + Claude API) | P7, OD-2 resolved | 2 days |
| **P11** | Domain snippet library (all 6 domains, 2 scenes each) | P5 | 3 days |
| **P12** | TikZ static figure export (via Lcapy native output) | P1 | 0.5 day |
**Critical path:** P1 → P2 → P3 → P4/P5 → P6 → P7 → P8 → P9
**Note:** P12 (TikZ export) is near-free — Lcapy already outputs CircuiTikZ natively.
---
## 14. Open Decisions (Blocking)
| ID | Decision | Options | Recommendation | Status |
|---|---|---|---|---|
| OD-1 | Plugin ↔ Python bridge | A: FastAPI server · B: Shell exec | FastAPI (progress streaming required for non-coder UX) | **Pending confirm** |
| OD-2 | LLM role scope | Narrow: NL→YAML only · Wide: also writes Python scenes | Narrow — keeps system deterministic and offline-viable | **Pending explicit lock** |
| OD-4 | User scope | Personal only · Public eventually | Personal-first, no hardcoding — zero extra effort cost | **Pending confirm** |
---
## 15. Feature Triage Status
Features discussed in session but **not yet triaged**:
- Additional transformation operations beyond 11 listed
- Full LLM translation pipeline detail (Penflow reMarkable → sketch → circuit)
- Interactive web output (Priority 4)
- Obsidian plugin wizard UI detail
- Template search interface within Obsidian
- Batch template verification (run LTSpice against full library)
- Multi-circuit comparison animation
- Parameter sweep animation (vary R/C, watch Bode change)
- Annotation style system (IEEE vs European component styles)
- Export formats beyond gif/mp4/tex
- Version control for template library
**All above items deferred to triage session.**
---
## 16. Repository Structure (Proposed)
```
elecmanim/                        ← Python package
├── core/
│   ├── style.py                  ← color palette, stroke widths, fonts
│   ├── base.py                   ← ElecScene base class
│   └── utils.py                  ← helpers
├── engine/
│   ├── circuit.py                ← Circuit graph data structure
│   ├── lcapy_bridge.py           ← Lcapy wrapper + symbolic solve
│   ├── operations.py             ← transformation op implementations
│   ├── delta.py                  ← diff engine: old graph → new graph → Manim anim
│   └── fingerprint.py            ← topology hash
├── primitives/
│   ├── components.py             ← R, L, C, op-amp, MOSFET, sources, GND
│   ├── wires.py                  ← Wire, Node, Junction
│   └── annotations.py           ← ValueLabel, UnitBrace, ArrowAnnotation
├── plots/
│   ├── bode.py
│   ├── phasor.py
│   ├── waveform.py
│   ├── polezero.py
│   └── nyquist.py
├── templates/
│   ├── concept_intro.py
│   ├── derivation.py
│   ├── circuit_demo.py           ← circuit left, plot right, synchronized
│   ├── problem_solve.py          ← GIVEN / FIND / SOLVE
│   └── comparison.py
├── library/
│   ├── schema.py                 ← Template dataclass
│   ├── store.py                  ← Template CRUD + fingerprint lookup
│   └── seeds/                   ← P0+P1 seed templates
├── verification/
│   ├── ltspice.py                ← PyLTSpice bridge + report generator
│   └── report.py                 ← report schema + Obsidian writer
├── bridges/
│   ├── obsidian.py               ← render → vault copy → embed + note stub
│   ├── tikz_export.py            ← Lcapy CircuiTikZ output wrapper
│   └── llm_backend.py            ← Ollama / Claude API / None
├── server/
│   └── app.py                    ← FastAPI render server
├── config/
│   ├── schema.yaml
│   └── defaults.yaml
└── cli/
    └── main.py                   ← click CLI
obsidian-plugin/                  ← TypeScript plugin
├── src/
│   ├── main.ts
│   ├── wizard.ts
│   └── settings.ts
├── manifest.json
└── package.json
tests/
docs/
pyproject.toml
README.md
```
---
*End of spec — v0.3*  
*Awaiting triage session for feature prioritization and OD-1/OD-2/OD-4 resolution.*
