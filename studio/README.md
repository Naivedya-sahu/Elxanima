# `studio/` — the Manim workflow & environment

`studio/` is where animations are **built and previewed**: the framework engine,
the live notebook, the style docs, and editor tooling. The sibling
[`../templates/`](../templates/README.md) holds the circuit scene library. Both
share the project's single uv-managed `.venv`, so anything here can
`import elxanima` with no extra setup.

## Contents

| Path | What it is |
|------|------------|
| [`elxanima/`](elxanima/) | The importable framework package (`import elxanima`). See the table below. |
| `notebooks/live_dev.ipynb` | Scratchpad with `%%manim` **inline** previews. Kernel: **ElxAnima (Manim)**. |
| `scratch.py` | Throwaway single-scene sandbox (scene `Scratch`) for quick ideas. |
| `manim.cfg` | Sideview preview resolution for `scratch.py` (managed by the status-bar picker). |
| `docs/` | `STYLE.md` (locked style reference v1.0) · `SPEC_v0.3.md` (archived spec). |
| [`manim-sideview-quality-patch/`](manim-sideview-quality-patch/README.md) | Self-contained patch + installer that adds a resolution picker to Manim Sideview. |

## The `elxanima` package

| Subpackage | Module(s) |
|---|---|
| `core/` | `style.py` (LOCKED v1.0 palette + fonts) · `base.py` (`ElxScene`) |
| `engine/` | `lcapy_bridge.py` — `SolvedCircuit`: node V/I, thevenin, norton, symbolic node voltages; series/parallel/source-transform math |
| `primitives/` | `components.py` (R, L, C, sources, GND, Diode, Zener, ACSource, BJT) · `wires.py` (Wire, Node, CurrentFlow) · `annotations.py` |
| `plots/` | `waveform.py` — `signal_axes`, tracker-driven `Sweep` |
| `grammar/` | `ops.py` — v1 verbs: `four_beat`, `sync_term`, `flow_pulse`, `indicate`, `result_flash`, `circumscribe_result` |

The package is installed editable (pyproject `packages = ["studio/elxanima"]`),
so edits are picked up live by scenes, the notebook, and Sideview renders.

## Previewing

- **Notebook** — run `%%manim -ql` / `-qm` cells in `live_dev.ipynb`; the video
  embeds inline. Quality is set per cell, independent of the configs below.
- **`scratch.py` via Manim Sideview** — open it and save (or the Run lens). Its
  resolution comes from `studio/manim.cfg`. Change it from the **`📹 Manim <res>`**
  status-bar item (added by `manim-sideview-quality-patch/`).
- **CLI** — `uv run manim render -ql studio/scratch.py Scratch`.

> Sideview writes preview output into each scene folder's own `media/`
> (git-ignored). Do **not** point `media_dir` at a parent — the player can only
> load video from the scene's folder.

See the repo-root [README](../README.md) for setup, and
[`docs/STYLE.md`](docs/STYLE.md) for the animation style law.
