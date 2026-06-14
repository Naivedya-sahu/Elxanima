# ElxAnima — Session Report

**Date:** 2026-06-14
**Scope:** Repo cleanup & restructure, environment repair, interactive VSCode
workflow (3 preview methods), Manim Sideview live-preview fixes + status-bar
quality switcher, patch packaging, and documentation. Plus a template inventory
and a note on LaTeX usage.

---

## 1. What this session did (chronological)

| Phase | Outcome |
|---|---|
| **Audit + cleanup** | Confirmed (via the Manim docs) that the `uv` local setup is canonical. Deleted all regenerable cache/media. Files **1406 → 51**, depth 7 → 3. Removed a phantom `[tool.uv.workspace] members=["manimations"]`. |
| **Env repair** | Fixed the `uv run manim` trampoline (broke when the project moved `D:\Hermes` → `D:\Vault`). Re-registered the broken Jupyter kernel; verified `%%manim`. |
| **Restructure** | Collapsed to **2 top-level folders**: `studio/` (engine + notebook + docs + tooling) and `templates/` (scene library). Repointed `pyproject` to `packages=["studio/elxanima"]`; re-synced editable. |
| **3 preview workflows** | Added `studio/scratch.py` sandbox so there are three ways to preview: simple file, templates, notebook — all verified rendering. |
| **cmd venv bug** | A shell showed `(elxanima)` but kept resolving a stale `VIRTUAL_ENV=D:\Hermes…`. Root cause: `activate.bat`/`activate` hard-code the creation path (not relocatable). Fixed by recreating the venv (`uv venv --clear` + `uv sync`). |
| **Python audit** | Two Pythons: uv-managed **3.11** (project) and a python.org-manager **3.14** global with a broken `manim_automata` plugin (`import curses`). Uninstalled the global manim stack so it stops shadowing/crashing bare `manim`. |
| **Sideview live preview** | Removed a bad `${workspaceFolder}` path (Sideview doesn't expand it → auto-detect). Diagnosed the **render↔prediction quality mismatch** (renders 480p15, predicts 1080p60). Fixed the **blank player** (Sideview's webview can only load video from the scene's own folder, so `media_dir` must stay local). |
| **Status-bar quality switcher** | Patched into Sideview itself — a wrapper that delegates to the untouched bundle and adds a `📹 Manim <res>` picker with an **editable `manim-sideview.qualityPresets`** setting. |
| **Patch kit** | Packaged at `studio/manim-sideview-quality-patch/` with an idempotent installer, changelog, and guide. Added READMEs for `studio/`, `templates/`, the kit, and root. Suggested GitHub repo name: **`elxanima`**. |

---

## 2. Repository structure

- **Stack:** uv-managed Python **3.11.15**, `manim` 0.20.1, `lcapy` 1.26.
  `elxanima` installed editable from `studio/elxanima`.
- **Two visible top-level folders** (`studio/`, `templates/`); everything else is
  a root config file or a hidden dir.
- **Three ways to preview:** Manim Sideview (in-editor; per-folder `manim.cfg`
  quality, switchable from the status bar), the notebook (`%%manim -ql/-qm`
  inline), and CLI (`uv run manim render`).
- Per-folder `media/` (git-ignored) holds Sideview/CLI preview output, kept local
  to each scene folder so the Sideview player can load it.

```
elxanima/                          repo root  (suggested GitHub name: elxanima)
├── README.md                      overview · setup · layout · conventions
├── session-report.md              this report
├── pyproject.toml                 project + deps; packages = ["studio/elxanima"]
├── uv.lock                        locked dependency graph
├── manim.cfg                      CLI render defaults (root; NOT read by Sideview)
├── .python-version                3.11
├── .gitignore                     ignores .venv/, media/, __pycache__/, *.pyc …
├── .vscode/
│   ├── settings.json              interpreter = .venv; Sideview + Jupyter config
│   └── extensions.json            recommends Python, Jupyter, Manim Sideview
├── .venv/                         uv-managed environment (git-ignored)
│
├── studio/                        THE MANIM WORKFLOW / ENV   → studio/README.md
│   ├── README.md
│   ├── elxanima/                  importable framework package (`import elxanima`)
│   │   ├── __init__.py
│   │   ├── core/        style.py (LOCKED palette + fonts) · base.py (ElxScene)
│   │   ├── engine/      lcapy_bridge.py (SolvedCircuit: node V/I, thevenin, norton,
│   │   │                symbolic node voltages; series/parallel/source-transform)
│   │   ├── primitives/  components.py (R,L,C,sources,GND,Diode,Zener,ACSource,BJT)
│   │   │                wires.py (Wire,Node,CurrentFlow) · annotations.py
│   │   ├── plots/       waveform.py (signal_axes, tracker-driven Sweep)
│   │   └── grammar/     ops.py (four_beat, sync_term, flow_pulse, indicate, …)
│   ├── notebooks/
│   │   └── live_dev.ipynb         %%manim inline previews (kernel: ElxAnima (Manim))
│   ├── scratch.py                 throwaway sandbox scene (class Scratch)
│   ├── manim.cfg                  Sideview preview resolution for scratch.py
│   ├── docs/
│   │   ├── STYLE.md               style reference v1.0 (the law)
│   │   └── SPEC_v0.3.md           archived spec
│   └── manim-sideview-quality-patch/   Sideview resolution-picker patch + installer
│       ├── README.md · CHANGELOG.md
│       ├── elxanima-quality.js    the patch (wrapper entry + status-bar picker)
│       ├── patch.js               idempotent Node installer/uninstaller
│       ├── install.ps1 · install.sh
│       └── sample-scene-manim.cfg template for a scene-folder config
│
└── templates/                     CIRCUIT TEMPLATE CODES + NOTES  → templates/README.md
    ├── README.md
    ├── manim.cfg                  Sideview resolution for the gallery scenes here
    ├── bjt/                       BJT bias scenes (+ its own manim.cfg)
    │   ├── fixed_bias.py                 → FixedBias
    │   ├── emitter_bias.py               → EmitterBias
    │   ├── voltage_divider_bias.py       → VoltageDividerBias
    │   └── collector_feedback.py         → CollectorFeedback
    ├── diode/                     diode network scenes (+ its own manim.cfg)
    │   ├── diode_iv_models.py            → DiodeIVModels
    │   ├── half_wave_rectifier.py        → HalfWaveRectifier
    │   ├── bridge_rectifier.py           → BridgeRectifier
    │   ├── clipper.py                    → BiasedClipper
    │   ├── clamper.py                    → NegativeClamper
    │   └── zener_regulator.py            → ZenerRegulator
    ├── engine/                    (+ its own manim.cfg)
    │   └── divider_engine.py             → DividerEngine  (P1 flagship; uses MathTex)
    ├── component_gallery.py              → ComponentGallery
    ├── semiconductor_gallery.py          → SemiconductorGallery
    ├── voltage_divider.py                → VoltageDividerOhm
    └── notes/                     one markdown note per template + INDEX.md
        ├── INDEX.md
        ├── tpl-bjt-fixed-bias.md
        ├── tpl-bjt-emitter-bias.md
        ├── tpl-bjt-voltage-divider-bias.md
        ├── tpl-bjt-collector-feedback.md
        ├── tpl-diode-iv-models.md
        ├── tpl-half-wave-rectifier.md
        ├── tpl-bridge-rectifier.md
        ├── tpl-clipper-biased.md
        ├── tpl-clamper-negative.md
        └── tpl-zener-regulator.md
```

Notes on the structure:
- `studio/elxanima` is the **only** importable package; `templates/` scenes
  `import elxanima` from it via the editable install.
- Each scene folder (`templates/bjt`, `templates/diode`, `templates/engine`,
  `templates/`, and `studio/`) carries its own `manim.cfg` pinning the Sideview
  preview resolution; the repo-root `manim.cfg` is only for CLI renders.
- The Sideview patch lives entirely under `studio/manim-sideview-quality-patch/`
  and is self-contained (it patches the installed extension in
  `~/.vscode/extensions`, not the repo).

---

## 3. Templates — full list & what each offers

Each template = a **scene `.py`** (the animation) + a matching **`notes/tpl-*.md`**
(topology, key equations, cause→effect table, solve sequence, test values). Ten
templates today. Exact file paths and scene class names are in the structure tree
in §2; the tables below summarize what each one demonstrates.

### Diode networks (`templates/diode/`)
| Template | Offers |
|---|---|
| `diode_iv_models` | I–V curve, 0.7 V knee, ON/OFF equivalent models — the foundation |
| `half_wave_rectifier` | Series diode; `Vdc = (Vm−0.7)/π` |
| `bridge_rectifier` | 4-diode diamond; alternating D1+D4 / D2+D3 conduction paths |
| `clipper` (biased) | Flat-tops the waveform above `VB + 0.7` |
| `clamper` (negative) | C + diode shift the whole waveform down |
| `zener_regulator` | Shunt regulator; output pinned at `Vz` |

### BJT bias networks (`templates/bjt/`)
| Template | Offers |
|---|---|
| `fixed_bias` | One `RB`; β-sensitive — the cautionary tale |
| `emitter_bias` | `RE` feedback; `(β+1)·RE` dilution |
| `voltage_divider_bias` | Thevenin-reduce the divider + β-independence — the industry standard |
| `collector_feedback` | `RB` from the collector; self-correcting loop |

### Also in `templates/` (demo/gallery scenes, no template note)
- `engine/divider_engine.py` — the **P1 flagship**, every value computed by Lcapy.
- `component_gallery.py`, `semiconductor_gallery.py`, `voltage_divider.py`.

### Pending (per `notes/INDEX.md`)
`tpl-voltage-divider`, `tpl-thevenin`, `tpl-norton` (P0 seeds); BJT small-signal
(re model), CE amplifier, emitter follower (need AC machinery); full-wave
center-tap rectifier; voltage doubler.

### Note structure
Each `tpl-*.md` follows: **Topology → Key Equations → Behavior → Cause/Effect
table → Solve Sequence → Test Values → Related templates**, with metadata
(`complexity`, `tags`, `subset_of`/`superset_of`, and a `topology_hash` reserved
for the future fingerprint engine, spec P3).

---

## 4. How LaTeX is used in the animations

Short version: **almost not at all — by design.** Verified in code.

- **Labels, values, and most equations use Pango `Text()`, not LaTeX.** The whole
  `elxanima` engine (`components.py`, `wires.py`, `annotations.py`,
  `waveform.py`) renders with `Text(...)`. Unicode handles `Ω`, `µ`, etc. No
  LaTeX in the framework at all. Fonts (from `style.py`):
  **CMU Serif → Cambria** fallback for titles/equations, **JetBrains Mono →
  Consolas** for mono.
- **`MathTex` (real LaTeX) is used in exactly one scene:**
  `templates/engine/divider_engine.py`, the v0.4 flagship. It typesets the
  symbolic derivation — `V_{out} = V_s \cdot \frac{R_2}{R_1+R_2}`, subscripts,
  fractions, values like `10\,\text{V}`. Its header notes *"MiKTeX must be on
  PATH for MathTex."*
- **The 10 library templates don't use LaTeX yet.** They're pre-v0.4 and draw
  equations with `Text()`. Retrofitting them to `MathTex` is on the backlog
  (alongside the four-beat / Create-only choreography).
- **Toolchain:** MiKTeX is installed for this project; `MathTex` needs `latex` +
  `dvisvgm`, both confirmed present by `uv run manim checkhealth`. No custom
  `tex_template` — Manim's default LaTeX template is used. Drop the one `MathTex`
  scene and the rest renders with zero LaTeX dependency.

**Summary:** font-rendered text everywhere; LaTeX only where true math typesetting
is needed (the divider-engine derivation), with the rest of the library queued to
move that way.

---

## 5. Open items / backlog

- Retrofit the 10 templates' equations from `Text` → `MathTex` (consistent math
  typography) — optional, on request.
- Pre-upload tidy: consider git-ignoring `.claude/settings.local.json` (machine
  paths) before pushing.
- After any Manim Sideview update, re-apply the patch:
  `node studio/manim-sideview-quality-patch/patch.js`.
- Spec backlog (pre-existing): LTSpice verification layer (P6), delta diff engine
  (`engine/delta.py`), topology fingerprint (P3), AC/small-signal templates.
