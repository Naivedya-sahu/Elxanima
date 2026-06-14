# `templates/` — circuit template codes & notes

The library of circuit animations. Each scene `.py` is a **template** that
animates one circuit; [`notes/`](notes/) holds the matching Obsidian markdown
note per template. Scenes `import elxanima` (the engine lives in
[`../studio/elxanima`](../studio/README.md)) from the shared `.venv`.

## Contents

| Path | What it is |
|------|------------|
| `bjt/` | BJT bias scenes: `fixed_bias`, `emitter_bias`, `voltage_divider_bias`, `collector_feedback` |
| `diode/` | Diode networks: `diode_iv_models`, `half_wave_rectifier`, `bridge_rectifier`, `clipper`, `clamper`, `zener_regulator` |
| `engine/` | `divider_engine.py` — P1 flagship, every value from Lcapy |
| `component_gallery.py`, `semiconductor_gallery.py`, `voltage_divider.py` | Top-level gallery / demo scenes |
| `notes/` | One `tpl-*.md` note per template + `INDEX.md` (Obsidian-ready) |
| `manim.cfg` (one per scene folder) | Manim Sideview preview resolution — see below |

## Rendering

```sh
# CLI (any quality via -q flag)
uv run manim render -ql templates/diode/clipper.py BiasedClipper
uv run manim render -qh templates/bjt/fixed_bias.py FixedBias

# In VS Code: open a scene and save (runOnSave) or hit the Manim Sideview Run lens
```

Output lands in each scene folder's own `media/` (git-ignored, regenerable).

## Preview quality — the per-folder `manim.cfg`

Every scene folder (`bjt/`, `diode/`, `engine/`, and this top folder) carries a
`manim.cfg` that pins the resolution with explicit `pixel_width` / `pixel_height`
/ `frame_rate`.

**Why per-folder:** Manim Sideview runs each render from the scene file's own
folder and reads a `manim.cfg` *there* for **both** the render and the path it
predicts the video at — it ignores `-q` flags and never reads a repo-root config.
Pinning the resolution in these files keeps render and prediction in sync, so the
live preview never fails with "video not found".

**Change the resolution:** click the **`📹 Manim <res>`** status-bar item (from
[`../studio/manim-sideview-quality-patch`](../studio/manim-sideview-quality-patch/README.md))
and pick a preset — it rewrites all these configs at once. Or edit the three
numbers by hand.

**Rules baked into each config:**
- Use explicit `pixel_*`/`frame_rate`; the `quality = <preset>` key does **not**
  move the output folder here.
- Do **not** set `media_dir` to a parent (e.g. `../../media`) — Sideview's player
  can only load video from the scene's own folder, so output must stay in the
  default `./media`.

See the repo-root [README](../README.md) for setup and conventions.
