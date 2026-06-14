# Manim Sideview quality-switcher patch — Windows installer.
# Usage:
#   .\install.ps1                 # auto-detect & patch
#   .\install.ps1 --uninstall     # revert
#   .\install.ps1 --dir=C:\path\to\rickaym.manim-sideview-0.3.1
$ErrorActionPreference = "Stop"
if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
    Write-Error "Node.js was not found on PATH. Install Node.js, then re-run (or run: node patch.js)."
    exit 1
}
node "$PSScriptRoot\patch.js" @args
