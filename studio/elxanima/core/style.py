"""Elxanima visual language v1.0 — LOCKED palette (handoff v0.4, Part 4).

Single source of truth. Import constants; never hardcode hex in scenes.
v0.3 alias names are kept so older scenes pick up the new palette
without edits — new code should use the ELXANIMA_* names.
"""

from manim import ManimColor

# ---- Semantic palette (locked, hue-verified) ----
ELXANIMA_SIGNAL    = ManimColor("#38B2F5")   # signal / wire / active node
ELXANIMA_PASSIVE   = ManimColor("#F5C542")   # R, L, C
ELXANIMA_ACTIVE    = ManimColor("#E05A8A")   # op-amp, FET, BJT, sources
ELXANIMA_RESULT    = ManimColor("#5EDB8A")   # solved / result / confirmed
ELXANIMA_SECONDARY = ManimColor("#C77DFF")   # secondary signal, link arrows
ELXANIMA_TEXT      = ManimColor("#EFEFEF")   # labels, equation text
ELXANIMA_CONSUMED  = ManimColor("#4A4A5A")   # consumed / replaced / dimmed
ELXANIMA_INDICATE  = ManimColor("#FFFFE0")   # transient indicate pulse only

# ---- Background layers ----
ELXANIMA_BG        = ManimColor("#0D0D12")   # scene bg — NOT pure black
ELXANIMA_BG_PANEL  = ManimColor("#1A1A2E")   # equation panel / inset
ELXANIMA_BG_GRID   = ManimColor("#2A2A3E")   # plot grid / axes

# ---- v0.3 compatibility aliases (older scenes auto-migrate) ----
BACKGROUND = ELXANIMA_BG
SIGNAL_A   = ELXANIMA_SIGNAL
SIGNAL_B   = ELXANIMA_SECONDARY
PASSIVE    = ELXANIMA_PASSIVE
ACTIVE     = ELXANIMA_ACTIVE
LABEL      = ELXANIMA_TEXT
DERIVED    = ELXANIMA_RESULT
GROUND_REF = ELXANIMA_CONSUMED
EMPHASIS   = ELXANIMA_INDICATE
WIRE       = ELXANIMA_SIGNAL                 # v0.4: wires are signal cyan

# ---- Strokes ----
WIRE_WIDTH = 3.0
BODY_WIDTH = 3.5
NODE_RADIUS = 0.06

# ---- Typography (spec fonts with auto-detected fallbacks) ----
try:
    import manimpango
    _FONTS = set(manimpango.list_fonts())
except Exception:                            # pragma: no cover
    _FONTS = set()

FONT_TITLE = "CMU Serif" if "CMU Serif" in _FONTS else (
    "Cambria" if "Cambria" in _FONTS else "")
FONT_MONO = "JetBrains Mono" if "JetBrains Mono" in _FONTS else (
    "Consolas" if "Consolas" in _FONTS else "")

FS_TITLE = 44      # scene title
FS_EQ = 36         # equations
FS_LABEL = 20      # component labels (R1, C1)
FS_VALUE = 18      # component values (10 kΩ)
FS_ANNOT = 16      # annotation text

# ---- v0.3 text scale aliases (Text.scale factors used by older scenes) ----
TITLE_SCALE = 0.6
LABEL_SCALE = 0.45
VALUE_SCALE = 0.38
EQ_SCALE = 0.5
