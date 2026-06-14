# ElxAnima

**Animated circuit solving on [Manim CE](https://www.manim.community/).**
ElxAnima is a circuit-knowledge system: a reusable animation **engine** for drawing
and *solving* electronic circuits step-by-step, a growing **template library** of
worked circuits (diodes, BJT bias networks, …), and an editor workflow with
**live preview** in VS Code, Jupyter, and the CLI.

![Python](https://img.shields.io/badge/python-3.11-blue)
![Manim CE](https://img.shields.io/badge/manim-0.20-orange)
![managed with uv](https://img.shields.io/badge/managed%20with-uv-purple)

> Spec v0.4 governs; the visual language is locked in
> [`studio/docs/STYLE.md`](studio/docs/STYLE.md). A full session/architecture
> writeup is in [`session-report.md`](session-report.md).

---

## Table of contents
- [What it is](#what-it-is)
- [Features](#features)
- [Repository layout](#repository-layout)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage — three ways to preview](#usage--three-ways-to-preview)
- [Changing preview quality](#changing-preview-quality)
- [Templates](#templates)
- [The `elxanima` engine](#the-elxanima-engine)
- [Style & conventions](#style--conventions)
- [Troubleshooting](#troubleshooting)
- [Project status & roadmap](#project-status--roadmap)
- [License](#license)

---

## What it is

Most circuit "animations" are hand-drawn frame by frame. ElxAnima instead builds
circuits from **typed primitives** (R, L, C, sources, GND, Diode, Zener, BJT…),
wires them with live coordinates, and animates the *derivation* — KVL/KCL builds,
Thevenin/Norton morphs, conduction paths, waveform sweeps — with values computed
by a real solver ([Lcapy](https://lcapy.readthedocs.io/)). The result is a
consistent visual language (one locked palette, a four-beat transformation
grammar) and a reusable library where each circuit is both a rendered scene and a
linked knowledge note.

## Features

- **Circuit primitives** — `components.py` (R, L, C, AC/DC sources, GND, Diode,
  Zener, ACSource, BJT), `wires.py` (Wire, Node, CurrentFlow), `annotations.py`.
  Components build horizontally with live `.a`/`.b` terminal coordinates; BJT
  exposes `.b/.c/.e`.
- **Circuit-state engine** — `lcapy_bridge.py` wraps Lcapy: node voltages/currents,
  Thevenin/Norton, symbolic node-voltage functions, and series/parallel/
  source-transform math, so on-screen numbers come from an actual solver.
- **Animation grammar** — `ops.py` verbs (`four_beat`, `sync_term`, `flow_pulse`,
  `indicate`, `result_flash`, `circumscribe_result`) implementing the four-beat
  transformation / four-act scene structure.
- **Waveform plotting** — tracker-driven `Sweep` and `signal_axes` for time-domain
  signals (rectifiers, clippers, clampers).
- **Template library** — 10 worked circuits (6 diode + 4 BJT) as scene scripts,
  each with a matching Obsidian-ready markdown note (topology, equations,
  cause→effect, solve sequence, test values).
- **Locked design system** — `style.py` single source of truth: semantic palette
  + typography with automatic font fallbacks.
- **Three preview workflows** — VS Code (Manim Sideview, in-editor), Jupyter
  (`%%manim` inline), and CLI — all sharing one environment.
- **Status-bar quality switcher** — a small, reversible patch for Manim Sideview
  that adds a `📹 Manim <res>` picker to change preview resolution from a menu
  (shipped in [`studio/manim-sideview-quality-patch/`](studio/manim-sideview-quality-patch/README.md)).

## Repository layout

Two top-level folders, each with its own README. Full annotated tree in
[`session-report.md` §2](session-report.md).

```
elxanima/
├── studio/        the manim workflow / env        → studio/README.md
│   ├── elxanima/  the importable framework package (core/ engine/ primitives/ plots/ grammar/)
│   ├── notebooks/ live_dev.ipynb  (%%manim inline previews)
│   ├── scratch.py throwaway sandbox scene
│   ├── docs/      STYLE.md (style law) · SPEC_v0.3.md (archive)
│   └── manim-sideview-quality-patch/   Sideview resolution-picker patch + installer
├── templates/     circuit template codes + notes  → templates/README.md
│   ├── bjt/ diode/ engine/   scene scripts (+ per-folder manim.cfg)
│   ├── *_gallery.py · voltage_divider.py
│   └── notes/     one markdown note per template + INDEX.md
├── README.md · session-report.md · pyproject.toml · uv.lock · manim.cfg
└── .vscode/ · .gitignore · .python-version
```

## Requirements

| Need | For |
|------|-----|
| **[uv](https://docs.astral.sh/uv/)** | Environment + dependency management (installs Python 3.11 itself) |
| **Python 3.11–3.12** | Provided by uv; pinned to 3.11 via `.python-version` |
| **LaTeX (MiKTeX / TeX Live)** | *Optional* — only the `divider_engine` scene uses `MathTex`. Everything else renders with fonts. Needs `latex` + `dvisvgm` on PATH. |
| **Node.js** | *Optional* — only to apply the Manim Sideview quality patch |
| **VS Code** | *Optional* — for the in-editor live preview workflow |

No system FFmpeg is required (PyAV is bundled with Manim).

## Installation

```bash
# 1. clone
git clone https://github.com/<your-username>/elxanima.git
cd elxanima

# 2. create the env + install everything (manim, lcapy, ipykernel, and the
#    editable elxanima package). uv downloads Python 3.11 if needed.
uv sync

# 3. verify
uv run manim checkhealth        # expect all checks PASSED
```

**Optional extras**

```bash
# LaTeX (only needed for the MathTex scene). On Windows:
winget install MiKTeX.MiKTeX
#   new shells may need MiKTeX on PATH:
#   $env:Path = "$env:LOCALAPPDATA\Programs\MiKTeX\miktex\bin\x64;$env:Path"

# Jupyter kernel (for the notebook workflow):
uv run python -m ipykernel install --user --name elxanima --display-name "ElxAnima (Manim)"

# VS Code: open the folder, accept the recommended extensions
# (Python, Jupyter, Manim Sideview), then apply the quality-switcher patch:
node studio/manim-sideview-quality-patch/patch.js
#   …then Command Palette → "Developer: Reload Window"
```

> **Fonts:** the spec fonts CMU Serif / JetBrains Mono are optional —
> `style.py` auto-falls back to **Cambria / Consolas** and picks the spec fonts
> up automatically if you install them later.

## Usage — three ways to preview

All three share the single uv-managed `.venv`, so scenes `import elxanima` with no
extra setup. Render output lands in each scene folder's git-ignored `media/`.

**1. CLI**
```bash
uv run manim render -ql templates/diode/clipper.py BiasedClipper
uv run manim render -qh templates/bjt/voltage_divider_bias.py VoltageDividerBias
```
`-ql` = 480p15 preview, `-qm` = 720p30, `-qh` = 1080p60, `--format=gif` for embeds.

**2. Jupyter notebook** — open `studio/notebooks/live_dev.ipynb`, select the
**ElxAnima (Manim)** kernel, and run `%%manim -ql` cells for inline previews.
Ideal for tight iterate-and-see loops.

**3. VS Code (Manim Sideview)** — open any scene under `templates/` (or
`studio/scratch.py`), then **save** (run-on-save) or hit the Sideview ▶ Run lens.
The scene renders into a side panel.

## Changing preview quality

Sideview reads a `manim.cfg` **next to each scene** for both the render and the
predicted output path. Quality is therefore pinned per scene folder, and changed
in one of two ways:

- **Status bar** — click the **`📹 Manim <res>`** item (from the patch) and pick a
  resolution; it rewrites every per-folder `manim.cfg` at once. The preset list is
  editable via the `manim-sideview.qualityPresets` setting.
- **By hand** — edit `pixel_width` / `pixel_height` / `frame_rate` in a folder's
  `manim.cfg`.

Two rules these configs enforce (see any `manim.cfg` header):
- Use explicit `pixel_*`/`frame_rate`; the `quality = <preset>` key does **not**
  move the output folder.
- Don't point `media_dir` at a parent folder — Sideview's player can only load
  video from the scene's own folder.

## Templates

Each template is a **scene `.py`** + a matching **`notes/tpl-*.md`** (topology,
key equations, cause→effect, solve sequence, test values). See
[`templates/README.md`](templates/README.md) and
[`templates/notes/INDEX.md`](templates/notes/INDEX.md).

**Diode networks** — `diode_iv_models` (I–V, 0.7 V knee, ON/OFF models),
`half_wave_rectifier`, `bridge_rectifier`, `clipper` (biased), `clamper`
(negative), `zener_regulator`.

**BJT bias networks** — `fixed_bias` (β-sensitive), `emitter_bias` ((β+1)·RE
dilution), `voltage_divider_bias` (Thevenin + β-independence, the standard),
`collector_feedback` (self-correcting loop).

**Other scenes** — `engine/divider_engine.py` (P1 flagship, values from Lcapy),
plus `component_gallery`, `semiconductor_gallery`, `voltage_divider`.

## The `elxanima` engine

The importable package (`studio/elxanima`, installed editable):

| Subpackage | Contents |
|---|---|
| `core/` | `style.py` (locked palette + fonts) · `base.py` (`ElxScene`) |
| `engine/` | `lcapy_bridge.py` — `SolvedCircuit` (node V/I, Thevenin, Norton, symbolic) |
| `primitives/` | `components.py` · `wires.py` · `annotations.py` |
| `plots/` | `waveform.py` (`signal_axes`, `Sweep`) |
| `grammar/` | `ops.py` (animation verbs) |

## Style & conventions

- **Style law:** [`studio/docs/STYLE.md`](studio/docs/STYLE.md) (v1.0). Use
  `Create()`/`Write()` for primary content (never `add`/`FadeIn`), four-beat
  replacements via `ops.four_beat`, equation terms synced with `ops.sync_term`,
  current via `ops.flow_pulse`, and the locked `ELXANIMA_*` palette from
  `elxanima.core.style` — never hardcode hex.
- Components build horizontally (terminal `a` left, `b` right); place with
  `move_body_to()`, rotate with `orient_vertical()`.
- v0.3 color names alias to the v0.4 palette; some pre-v0.4 scenes still use the
  old `FadeIn` choreography (retrofit backlog).

## Troubleshooting

| Symptom | Fix |
|---|---|
| `manim` runs the wrong/global one after activating the venv | Use `uv run manim …`, or recreate the env (`uv venv --clear && uv sync`) — the `activate.bat`/`activate` scripts hard-code the creation path and don't survive a move. |
| `ModuleNotFoundError: elxanima` | `uv sync --reinstall` (rebuilds the editable install cleanly). |
| Sideview: "video not found" | Remove any `-q` flag from `manim-sideview.commandLineArgs`; the per-folder `manim.cfg` is the single source of truth. |
| Sideview: renders but the **player is blank** | A `media_dir` is pointing outside the scene folder — remove it so output stays in `./media`. |
| `MathTex` fails | Install LaTeX (MiKTeX) and ensure `latex` + `dvisvgm` are on PATH. |

## Project status & roadmap

**Current:** P1 circuit-state engine live (Lcapy bridge) · 10 semiconductor
templates · style system v1.0 · three preview workflows.

**Backlog:** retrofit the 10 templates to four-beat / Create-only choreography +
`MathTex`; LTSpice verification layer (P6); delta diff engine; topology
fingerprinting (P3); AC / small-signal templates (CE amplifier, emitter
follower); Obsidian RAG ingestion.

## License

Not yet licensed — add a `LICENSE` file (e.g. MIT) before sharing for reuse.
