# Elxanima

Circuit knowledge system - animated circuit solving on Manim CE.
Spec v0.4 handoff governs; style reference v1.0 at [studio/docs/STYLE.md](studio/docs/STYLE.md)
(locked palette, four-beat grammar, four-act structure). v0.3 spec archived
at studio/docs/SPEC_v0.3.md.

**Current phase:** P1 Circuit State Engine started (Lcapy bridge live) +
10 semiconductor templates + style system v1.0.

## Setup

```
uv sync
```

Python 3.11 via uv. No system FFmpeg needed (PyAV bundled with Manim).
MiKTeX installed 2026-06-12 (auto-install of packages enabled) - `MathTex`
works. New shells may need MiKTeX on PATH:

```powershell
$env:Path = "$env:LOCALAPPDATA\Programs\MiKTeX\miktex\bin\x64;$env:Path"
```

Fonts: CMU Serif / JetBrains Mono not installed; style.py auto-falls-back
to Cambria / Consolas and picks up the spec fonts once installed.

## Render test scenes

```
uv run manim render -ql templates/component_gallery.py ComponentGallery
uv run manim render -ql templates/voltage_divider.py VoltageDividerOhm
```

`-ql` = 480p15 preview. Use `-qh` for 1080p60, `--format=gif` for Obsidian
embeds. Output lands in `media/` (git-ignored, never committed).

## Interactive workspace (VSCode)

Open the repo folder in VSCode and accept the recommended extensions
(`.vscode/extensions.json`): Python, Jupyter, and **Manim Sideview**.

- **Live preview (scene scripts):** open any file under `templates/`, hit the
  Manim Sideview "Run" lens (or just save — `runOnSave` is on) to render and
  preview the scene in a side panel. It uses the project `.venv` manim.
- **Notebook:** open `studio/notebooks/live_dev.ipynb`, pick the **ElxAnima
  (Manim)** kernel, and run `%%manim` cells for inline previews.

Everything shares the single uv-managed `.venv`, so `templates/` scenes
`import elxanima` without any extra setup.

## Layout

Two top-level folders, each with its own README. `studio/` is the manim workflow
(engine + live notebook + docs + tooling); `templates/` is the circuit template
codes. Both share the one `.venv`.

```
studio/                   the manim workflow / env        → studio/README.md
├── elxanima/             the importable framework package (`import elxanima`)
│   ├── core/        style.py (LOCKED v1.0 palette + fonts) · base.py (ElxScene)
│   ├── engine/      lcapy_bridge.py (SolvedCircuit: node V/I, thevenin, norton,
│   │                symbolic node_voltage_fn; series/parallel/source-transform)
│   ├── primitives/  components.py (R, L, C, sources, GND, Diode, Zener, BJT)
│   │                wires.py (Wire, Node, CurrentFlow) · annotations.py
│   ├── plots/       waveform.py (signal_axes, Sweep - tracker-driven draw)
│   └── grammar/     ops.py (four_beat, sync_term, flow_pulse, indicate, ...)
├── notebooks/   live_dev.ipynb (%%manim inline preview, ElxAnima kernel)
├── scratch.py   throwaway sandbox scene (Scratch) for quick Sideview previews
├── docs/        STYLE.md (style reference v1.0) · SPEC_v0.3.md (archive)
└── manim-sideview-quality-patch/   Sideview resolution-picker patch + installer

templates/                circuit template codes + notes   → templates/README.md
├── engine/      divider_engine.py - P1 flagship, all values from Lcapy
├── diode/       iv_models · half_wave · bridge · clipper · clamper · zener
├── bjt/         fixed_bias · emitter_bias · voltage_divider_bias · collector_feedback
├── component_gallery.py · semiconductor_gallery.py · voltage_divider.py
├── notes/       one markdown note per template (Obsidian-ready), INDEX.md
└── manim.cfg    (one per scene folder) - Sideview preview resolution
```

## Conventions

- Components build horizontally, terminal `a` left, `b` right.
  `comp.a` / `comp.b` give live world coordinates for wiring.
  BJT exposes `.b/.c/.e`. Place with `move_body_to()`, rotate with
  `orient_vertical()`.
- Style reference v1.0 ([studio/docs/STYLE.md](studio/docs/STYLE.md)) is law:
  Create()/Write() for primary content (never add/FadeIn), four-beat
  replacements via `ops.four_beat`, equation terms synced via
  `ops.sync_term`, current via `ops.flow_pulse`, locked palette from
  `elxanima.core.style` (ELXANIMA_* constants), four-act scene structure.
- v0.3 color names alias to the v0.4 palette; pre-v0.4 scenes follow the
  old choreography (FadeIn draws) - retrofit backlog, see memory.
