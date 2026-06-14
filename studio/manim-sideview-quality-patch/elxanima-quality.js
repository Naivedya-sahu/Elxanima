// ─────────────────────────────────────────────────────────────────────────
// ElxAnima additive layer for Manim Sideview  (patch wrapper / entry point)
//
// package.json "main" points here. It loads the ORIGINAL, untouched Sideview
// bundle (./dist/extension.js), runs its activate()/deactivate() so every
// Sideview feature is preserved, then ADDS a status-bar resolution picker.
//
// Why a picker that edits manim.cfg: Sideview renders a scene from the scene
// file's own folder and reads a manim.cfg THERE for both the render and the
// predicted output path. Rewriting the pixel_*/frame_rate in those per-folder
// manim.cfg files is the reliable way to change preview quality while keeping
// the render and the prediction in sync (Sideview ignores -q flags).
//
// Presets are editable via the setting `manim-sideview.qualityPresets`.
//
// NOTE: a Sideview update overwrites this file + package.json; re-run the
// installer (patch.js) to re-apply.
// ─────────────────────────────────────────────────────────────────────────
const vscode = require("vscode");
const fs = require("fs");
const path = require("path");

let original = {};
try {
  original = require("./dist/extension.js");
} catch (e) {
  console.error("[manim-sideview] could not load original bundle:", e);
}

const DEFAULT_PRESETS = [
  { label: "480p15", width: 854, height: 480, fps: 15 },
  { label: "720p30", width: 1280, height: 720, fps: 30 },
  { label: "1080p60", width: 1920, height: 1080, fps: 60 },
  { label: "1440p60", width: 2560, height: 1440, fps: 60 },
];

let statusItem;

function getPresets() {
  try {
    const p = vscode.workspace
      .getConfiguration("manim-sideview")
      .get("qualityPresets");
    if (Array.isArray(p) && p.length) {
      const ok = p.filter((x) => x && x.label && x.width && x.height && x.fps);
      if (ok.length) return ok;
    }
  } catch (e) {}
  return DEFAULT_PRESETS;
}

function workspaceRoots() {
  return (vscode.workspace.workspaceFolders || []).map((f) =>
    path.normalize(f.uri.fsPath)
  );
}

// All per-folder manim.cfg files (excludes the repo-root one, which Sideview
// never reads — it is for CLI renders only).
async function findSceneCfgs() {
  let uris = [];
  try {
    uris = await vscode.workspace.findFiles("**/manim.cfg");
  } catch (e) {}
  const roots = workspaceRoots();
  return uris
    .map((u) => u.fsPath)
    .filter((p) => !roots.includes(path.normalize(path.dirname(p))));
}

function readCurrentLabel(file, presets) {
  try {
    const t = fs.readFileSync(file, "utf8");
    const h = t.match(/^[ \t]*pixel_height[ \t]*=[ \t]*(\d+)/m);
    const f = t.match(/^[ \t]*frame_rate[ \t]*=[ \t]*(\d+)/m);
    if (h && f) {
      const m = presets.find(
        (p) => String(p.height) === h[1] && String(p.fps) === f[1]
      );
      return m ? m.label : `${h[1]}p${f[1]}`;
    }
  } catch (e) {}
  return null;
}

function applyToCfg(file, preset) {
  let t = fs.readFileSync(file, "utf8");
  if (!/\[CLI\]/.test(t)) t = t.replace(/\s*$/, "") + "\n\n[CLI]\n";
  const set = (key, val) => {
    const re = new RegExp(`^([ \\t]*${key}[ \\t]*=[ \\t]*)\\d+`, "m");
    if (re.test(t)) t = t.replace(re, `$1${val}`);
    else t = t.replace(/(\[CLI\][^\n]*\n)/, `$1${key} = ${val}\n`);
  };
  set("pixel_width", preset.width);
  set("pixel_height", preset.height);
  set("frame_rate", preset.fps);
  fs.writeFileSync(file, t, "utf8");
}

async function updateStatus() {
  if (!statusItem) return;
  const cfgs = await findSceneCfgs();
  if (!cfgs.length) {
    statusItem.hide();
    return;
  }
  const cur = readCurrentLabel(cfgs[0], getPresets()) || "?";
  statusItem.text = `$(device-camera-video) Manim ${cur}`;
  statusItem.tooltip = `Manim Sideview preview resolution (${cfgs.length} folder configs) — click to change`;
  statusItem.show();
}

async function pickQuality() {
  const cfgs = await findSceneCfgs();
  if (!cfgs.length) {
    vscode.window.showWarningMessage(
      "Manim Quality: no per-folder manim.cfg found in this workspace."
    );
    return;
  }
  const presets = getPresets();
  const items = presets.map((p) => ({
    label: p.label,
    description: `${p.width}x${p.height} @ ${p.fps}fps`,
    preset: p,
  }));
  items.push({
    label: "$(gear) Edit presets…",
    description: "manim-sideview.qualityPresets",
    edit: true,
  });
  const choice = await vscode.window.showQuickPick(items, {
    placeHolder: "Select Manim Sideview preview resolution",
  });
  if (!choice) return;
  if (choice.edit) {
    vscode.commands.executeCommand(
      "workbench.action.openSettings",
      "manim-sideview.qualityPresets"
    );
    return;
  }
  let n = 0;
  for (const f of cfgs) {
    try {
      applyToCfg(f, choice.preset);
      n++;
    } catch (e) {}
  }
  await updateStatus();
  vscode.window.showInformationMessage(
    `Manim preview → ${choice.preset.label} (updated ${n} manim.cfg). Re-run Sideview to apply.`
  );
}

function activate(context) {
  let api;
  try {
    if (typeof original.activate === "function") api = original.activate(context);
  } catch (e) {
    console.error("[manim-sideview] original activate() failed:", e);
  }

  try {
    statusItem = vscode.window.createStatusBarItem(
      vscode.StatusBarAlignment.Right,
      100
    );
    statusItem.command = "manim-sideview.pickQuality";
    context.subscriptions.push(
      statusItem,
      vscode.commands.registerCommand("manim-sideview.pickQuality", pickQuality)
    );
    const watcher = vscode.workspace.createFileSystemWatcher("**/manim.cfg");
    watcher.onDidChange(updateStatus);
    watcher.onDidCreate(updateStatus);
    watcher.onDidDelete(updateStatus);
    context.subscriptions.push(
      watcher,
      vscode.workspace.onDidChangeConfiguration((e) => {
        if (e.affectsConfiguration("manim-sideview.qualityPresets")) updateStatus();
      })
    );
    updateStatus();
  } catch (e) {
    console.error("[manim-sideview] quality switcher failed:", e);
  }

  return api;
}

function deactivate() {
  try {
    if (typeof original.deactivate === "function") return original.deactivate();
  } catch (e) {}
}

module.exports = { activate, deactivate };
