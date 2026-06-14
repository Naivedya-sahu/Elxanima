#!/usr/bin/env node
/*
 * Manim Sideview — ElxAnima Quality Switcher: installer / patcher.
 *
 * Copies elxanima-quality.js into the installed Rickaym.manim-sideview
 * extension and patches its package.json so VSCode loads the wrapper (which
 * delegates to the original bundle and adds a status-bar resolution picker).
 *
 * Usage:
 *   node patch.js                  auto-detect Sideview in the user ext dir, install
 *   node patch.js --dir=<extDir>   patch the extension folder at <extDir>
 *   node patch.js --uninstall      revert (restores backup if present)
 *
 * Idempotent — safe to run repeatedly (e.g. after a Sideview update).
 * Requires Node.js (any recent version). No npm install needed.
 */
"use strict";
const fs = require("fs");
const os = require("os");
const path = require("path");

const HERE = __dirname;
const WRAPPER = "elxanima-quality.js";
const WRAPPER_MAIN = "./elxanima-quality.js";
const ORIGINAL_MAIN = "./dist/extension.js";
const CMD = "manim-sideview.pickQuality";

const args = process.argv.slice(2);
const UNINSTALL = args.includes("--uninstall");
const dirArg = (args.find((a) => a.startsWith("--dir=")) || "").slice(6);

const log = (m) => process.stdout.write(m + "\n");
const fail = (m) => {
  process.stderr.write("ERROR: " + m + "\n");
  process.exit(1);
};

function userExtDirs() {
  const home = os.homedir();
  return [".vscode", ".vscode-insiders", ".vscode-oss", ".vscode-server"].map(
    (d) => path.join(home, d, "extensions")
  );
}

function findSideview() {
  if (dirArg) {
    if (fs.existsSync(path.join(dirArg, "package.json"))) return dirArg;
    fail("--dir does not contain a package.json: " + dirArg);
  }
  for (const extDir of userExtDirs()) {
    let names = [];
    try {
      names = fs.readdirSync(extDir);
    } catch (e) {
      continue;
    }
    const found = names
      .filter((n) => /^rickaym\.manim-sideview-/i.test(n))
      .map((n) => path.join(extDir, n))
      .filter((p) => {
        try {
          return fs.statSync(p).isDirectory();
        } catch (e) {
          return false;
        }
      })
      .sort();
    if (found.length) return found[found.length - 1];
  }
  return null;
}

const QUALITY_PRESETS_SCHEMA = {
  type: "array",
  description:
    "Editable resolution presets for the Manim status-bar quality picker. Each item: { label, width, height, fps }.",
  default: [
    { label: "480p15", width: 854, height: 480, fps: 15 },
    { label: "720p30", width: 1280, height: 720, fps: 30 },
    { label: "1080p60", width: 1920, height: 1080, fps: 60 },
    { label: "1440p60", width: 2560, height: 1440, fps: 60 },
  ],
  items: {
    type: "object",
    properties: {
      label: { type: "string" },
      width: { type: "number" },
      height: { type: "number" },
      fps: { type: "number" },
    },
  },
};

const readPkg = (p) => JSON.parse(fs.readFileSync(p, "utf8"));
const writePkg = (p, pkg) =>
  fs.writeFileSync(p, JSON.stringify(pkg, null, "\t") + "\n");

function install(target) {
  const pkgPath = path.join(target, "package.json");
  const pkg = readPkg(pkgPath);
  if (pkg.name !== "manim-sideview")
    fail("Folder is not Manim Sideview (package.json name = " + pkg.name + ")");

  const backup = pkgPath + ".elxanima-backup";
  if (!fs.existsSync(backup)) fs.copyFileSync(pkgPath, backup);

  const src = path.join(HERE, WRAPPER);
  if (!fs.existsSync(src)) fail("wrapper not found beside installer: " + src);
  fs.copyFileSync(src, path.join(target, WRAPPER));

  pkg.main = WRAPPER_MAIN;
  pkg.activationEvents = pkg.activationEvents || [];
  for (const ev of ["onCommand:" + CMD, "onStartupFinished"])
    if (!pkg.activationEvents.includes(ev)) pkg.activationEvents.unshift(ev);

  pkg.contributes = pkg.contributes || {};
  pkg.contributes.commands = pkg.contributes.commands || [];
  if (!pkg.contributes.commands.some((c) => c && c.command === CMD))
    pkg.contributes.commands.unshift({
      command: CMD,
      title: "Manim: Pick Preview Quality (Resolution)",
    });

  pkg.contributes.configuration = pkg.contributes.configuration || {};
  pkg.contributes.configuration.properties =
    pkg.contributes.configuration.properties || {};
  if (!pkg.contributes.configuration.properties["manim-sideview.qualityPresets"])
    pkg.contributes.configuration.properties["manim-sideview.qualityPresets"] =
      QUALITY_PRESETS_SCHEMA;

  writePkg(pkgPath, pkg);
  log("✓ Patched Manim Sideview at:\n    " + target);
  log("    main -> " + WRAPPER_MAIN);
  log("    + command " + CMD + ", + setting manim-sideview.qualityPresets");
  log("    backup: " + path.basename(backup));
  log("\nNext: reload VSCode (Command Palette -> Developer: Reload Window).");
  log('A "Manim <res>" item appears bottom-right; click it to switch quality.');
}

function uninstall(target) {
  const pkgPath = path.join(target, "package.json");
  const backup = pkgPath + ".elxanima-backup";
  if (fs.existsSync(backup)) {
    fs.copyFileSync(backup, pkgPath);
    fs.unlinkSync(backup);
    log("✓ Restored original package.json from backup");
  } else {
    const pkg = readPkg(pkgPath);
    pkg.main = ORIGINAL_MAIN;
    if (Array.isArray(pkg.activationEvents))
      pkg.activationEvents = pkg.activationEvents.filter(
        (e) => e !== "onStartupFinished" && e !== "onCommand:" + CMD
      );
    if (pkg.contributes && Array.isArray(pkg.contributes.commands))
      pkg.contributes.commands = pkg.contributes.commands.filter(
        (c) => !c || c.command !== CMD
      );
    if (
      pkg.contributes &&
      pkg.contributes.configuration &&
      pkg.contributes.configuration.properties
    )
      delete pkg.contributes.configuration.properties[
        "manim-sideview.qualityPresets"
      ];
    writePkg(pkgPath, pkg);
    log("✓ Reverted package.json (no backup found; targeted revert)");
  }
  const wrapper = path.join(target, WRAPPER);
  if (fs.existsSync(wrapper)) {
    fs.unlinkSync(wrapper);
    log("✓ Removed " + WRAPPER);
  }
  log("\nReload VSCode to finish reverting.");
}

const target = findSideview();
if (!target)
  fail(
    "Could not find an installed 'rickaym.manim-sideview-*' extension.\n" +
      "Install it in VSCode first (Rickaym.manim-sideview), or pass --dir=<extension-folder>."
  );

if (UNINSTALL) uninstall(target);
else install(target);
