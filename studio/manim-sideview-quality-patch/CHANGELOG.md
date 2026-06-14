# Changelog — Manim Sideview Quality Switcher patch

All notable changes to this patch are documented here.
Format loosely follows [Keep a Changelog](https://keepachangelog.com/).

## [1.0.0] — 2026-06-14

First release. Targets **Rickaym.manim-sideview 0.3.1** (loads via a wrapper, so
it is resilient to minor Sideview revisions).

### Added
- **Status-bar resolution picker.** A `📹 Manim <res>` item (bottom-right) opens
  a QuickPick of resolution presets. Selecting one rewrites every per-folder
  `manim.cfg` in the workspace so the next Sideview render uses that resolution.
- **Command** `manim-sideview.pickQuality` — "Manim: Pick Preview Quality
  (Resolution)" (Command Palette + the status-bar click).
- **Editable presets setting** `manim-sideview.qualityPresets` — an array of
  `{ label, width, height, fps }`. Defaults: 480p15, 720p30, 1080p60, 1440p60.
  A "⚙ Edit presets…" entry in the picker jumps straight to it.
- **Live status refresh** via a `**/manim.cfg` file watcher and a settings
  watcher, so the label tracks manual edits too.

### Changed (to the Sideview manifest, `package.json`)
- `main`: `./dist/extension.js` → `./elxanima-quality.js` (the wrapper).
- `activationEvents`: added `onStartupFinished` (so the status bar appears
  without first invoking a command) and `onCommand:manim-sideview.pickQuality`.
- `contributes.commands`: added the `pickQuality` command.
- `contributes.configuration.properties`: added `manim-sideview.qualityPresets`.

### How it works / rationale
- Sideview spawns manim with `cwd = the scene file's folder` and reads a
  `manim.cfg` **in that same folder** for both the render and the predicted
  output path. It does **not** parse `-ql/-qm/-qh` for the prediction, and it
  never reads a repo-root `manim.cfg`. Pinning the resolution in those
  per-folder files keeps render and prediction in lockstep — this picker just
  flips those numbers from a menu instead of hand-editing files.
- The wrapper `require()`s and runs the **original, untouched** Sideview bundle,
  then adds the status bar. No Sideview source is modified, so it is fully
  revertible.

### Known issues / notes
- **Keep media local.** Do not set `media_dir` to a parent folder in the
  per-folder `manim.cfg`. Sideview's player webview `localResourceRoots` is the
  scene's own folder, so a centralized video renders but the player stays blank.
  Leave output in the default `./media` beside the scene.
- **Quality preset key is ignored.** Manim's `quality = <preset>` cfg key does
  **not** change the output folder; only explicit `pixel_width/height/frame_rate`
  (or a `-q` CLI flag) do. This patch uses the explicit keys.
- **Do not add a `-q` flag** to `manim-sideview.commandLineArgs` — a flag
  overrides the cfg resolution for the render but not for Sideview's prediction,
  re-breaking the match.
- **Sideview updates overwrite the patch.** After updating the extension, re-run
  the installer (`node patch.js`).

### Install / revert
- Install: `node patch.js`  (or `install.ps1` / `install.sh`)
- Revert:  `node patch.js --uninstall`
