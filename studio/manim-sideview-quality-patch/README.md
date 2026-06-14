# Manim Sideview — Quality Switcher patch

A tiny, **non-destructive** patch for the [Manim Sideview](https://marketplace.visualstudio.com/items?itemName=Rickaym.manim-sideview)
VSCode extension that adds a **status-bar resolution picker** for the live
preview, with an **editable preset list** — so you can switch 480p15 ⇄ 720p30 ⇄
1080p60 from a menu instead of editing `manim.cfg` by hand.

```
📹 Manim 480p15      ← click it → pick a resolution → previews re-render at that size
```

> **Location:** this kit ships inside the ElxAnima repo at
> `studio/manim-sideview-quality-patch/`. It's fully self-contained — copy it out
> and it works on any Manim Sideview install, no ElxAnima required.

## What it does (and why it's needed)

Manim Sideview runs the render from the **scene file's own folder** and reads a
`manim.cfg` **in that folder** for both the render *and* the path it predicts the
video at. It ignores `-ql/-qm/-qh` flags for that prediction and never reads a
repo-root `manim.cfg`. So the reliable way to change preview quality without
breaking the preview ("video not found") is to set the resolution in those
per-folder configs. This patch flips those numbers from a status-bar menu.

The patch is **additive**: it adds a wrapper entry point that runs the original,
untouched Sideview bundle and then registers the picker. Nothing in Sideview's
own code is changed, so it's fully revertible.

## Requirements

- VS Code with **Rickaym.manim-sideview** installed.
- **Node.js** on your PATH (used only by the installer — no `npm install`).
- A `manim.cfg` in each folder that holds scene `.py` files (see
  [`sample-scene-manim.cfg`](./sample-scene-manim.cfg)). The picker manages the
  resolution lines in those files.

## Files

| File | Purpose |
|------|---------|
| `elxanima-quality.js` | The patch (wrapper entry point + status-bar picker). |
| `patch.js` | Idempotent Node installer/uninstaller (copies the wrapper, edits Sideview's `package.json`). |
| `install.ps1` / `install.sh` | Thin runners that call `patch.js`. |
| `sample-scene-manim.cfg` | Template to drop into each scene folder. |
| `CHANGELOG.md` | Exact list of changes + rationale + known issues. |

## Install (automated)

From this folder:

```powershell
# Windows
.\install.ps1
```
```sh
# macOS / Linux
./install.sh
```
…or directly, anywhere Node is available:
```sh
node patch.js
```

Then **reload VS Code**: Command Palette → *Developer: Reload Window*. A
`📹 Manim <res>` item appears at the bottom-right.

> If VS Code warns that the extension was modified, allow it — the extension is
> unsigned locally, so editing it is expected.

## Install levels (global / local / workspace)

VS Code installs extensions per **extensions directory**. The patch applies to
whichever Sideview install you point it at.

```sh
# ── GLOBAL (default, per-user) ─────────────────────────────────────────────
# Sideview lives in ~/.vscode/extensions — patch.js auto-detects it:
node patch.js

# ── LOCAL / PORTABLE (a self-contained extensions dir) ─────────────────────
# Use a custom extensions dir, install Sideview into it, then patch THAT copy:
code --extensions-dir "./.vscode-exts" --install-extension Rickaym.manim-sideview
node patch.js --dir="./.vscode-exts/rickaym.manim-sideview-0.3.1"
# launch VS Code using that dir:
code --extensions-dir "./.vscode-exts" .

# ── WORKSPACE-scoped ───────────────────────────────────────────────────────
# VS Code has no native per-workspace install of arbitrary extensions. Two
# supported options:
#  (a) Recommend it per workspace via .vscode/extensions.json (suggestion only).
#  (b) Use a workspace-local extensions dir (same as LOCAL above), committing or
#      gitignoring ./.vscode-exts and always opening with
#      `code --extensions-dir ./.vscode-exts .`
```

## Manual clone → patch → install (snippet)

For someone who'd rather clone this kit, apply it, and install by hand:

```sh
# 1. get the kit (it ships inside the ElxAnima repo)
git clone https://github.com/<your-user>/elxanima.git
cd elxanima/studio/manim-sideview-quality-patch

# 2. make sure Sideview is installed (skip if you already have it)
code --install-extension Rickaym.manim-sideview

# 3. apply the patch (auto-detects the installed Sideview)
node patch.js
#   …or to a specific copy:  node patch.js --dir="<path>/rickaym.manim-sideview-<ver>"

# 4. reload VS Code (Developer: Reload Window)

# revert at any time:
node patch.js --uninstall
```

What `patch.js` does, concretely: backs up `package.json` →
`package.json.elxanima-backup`, copies `elxanima-quality.js` into the extension,
and sets `main` + adds the command, the `qualityPresets` setting, and the
startup activation event. Running it again is safe (idempotent).

## Usage

- Click the **`📹 Manim <res>`** status-bar item → pick a resolution. It rewrites
  `pixel_width/height/frame_rate` in every per-folder `manim.cfg`, then re-run
  Sideview (save the `.py`, or `Ctrl+' r`) to preview at the new size.
- Also available as **"Manim: Pick Preview Quality (Resolution)"** in the Command
  Palette.
- **Edit the preset list:** pick *⚙ Edit presets…*, or open Settings →
  `manim-sideview.qualityPresets`:

```jsonc
"manim-sideview.qualityPresets": [
  { "label": "360p15", "width": 640,  "height": 360,  "fps": 15 },
  { "label": "480p15", "width": 854,  "height": 480,  "fps": 15 },
  { "label": "720p30", "width": 1280, "height": 720,  "fps": 30 }
]
```

## Uninstall

```sh
node patch.js --uninstall      # restores the backup, removes the wrapper
```
Then reload VS Code. (Or remove/reinstall Sideview from the Extensions view.)

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| Status-bar item missing | Reload window; ensure the workspace has per-folder `manim.cfg` files (the picker hides otherwise). |
| "Video not found" on render | A `-q` flag in `manim-sideview.commandLineArgs` is overriding the cfg — remove it. The cfg is the single source of truth. |
| File renders but **player is blank** | `media_dir` points outside the scene folder. Remove it so output stays in `./media` beside the scene (player webview can only load from there). |
| Quality won't change via `quality=` | Manim ignores the cfg `quality` preset for the folder; use the explicit `pixel_*`/`frame_rate` keys (this patch does). |
| Patch gone after an update | Sideview update overwrote it — re-run `node patch.js`. |

## Caveat

A Sideview update replaces `elxanima-quality.js` and `package.json`. Re-run the
installer afterward. The original bundle (`dist/extension.js`) is never touched,
so reverting is always clean.
