# Elxanima Animation Style Reference — v1.0 (from Handoff v0.4)

This is THE reference. No 3b1b electronics video exists; this document
defines the visual language. Full handoff package: see SPEC_v0.4_handoff
section in project chat archive; spec v0.3 at SPEC_v0.3.md.

## Color System — LOCKED (import from elxanima.core.style, never hardcode)

| Role | Hex | Constant |
|---|---|---|
| Signal / Wire / Active node | `#38B2F5` | ELXANIMA_SIGNAL |
| Passive component (R/L/C) | `#F5C542` | ELXANIMA_PASSIVE |
| Active component (OpAmp/FET/Source) | `#E05A8A` | ELXANIMA_ACTIVE |
| Solved / Result / Confirmed | `#5EDB8A` | ELXANIMA_RESULT |
| Secondary signal / annotation arrows | `#C77DFF` | ELXANIMA_SECONDARY |
| Labels / equation text | `#EFEFEF` | ELXANIMA_TEXT |
| Consumed / replaced / dimmed | `#4A4A5A` | ELXANIMA_CONSUMED |
| Indicate pulse (transient only) | `#FFFFE0` | ELXANIMA_INDICATE |
| Background primary | `#0D0D12` | ELXANIMA_BG |
| Panel / inset | `#1A1A2E` | ELXANIMA_BG_PANEL |
| Grid / axes | `#2A2A3E` | ELXANIMA_BG_GRID |

### Color behavior during transformations
- At rest: role color. Under analysis: Indicate pulse (INDICATE), returns.
- Selected for transform: shifts to SIGNAL cyan.
- Being consumed: role color → CONSUMED grey → shrinks → FadeOut.
- New component: grows from scale 0 in RESULT green → settles to role color.

## Typography
| Use | Spec | Fallback (auto-detected in style.py) |
|---|---|---|
| Scene title | Text, CMU Serif, 44 | Cambria |
| Equations | MathTex, 36 | Text until MiKTeX ready |
| Component labels | Text, JetBrains Mono, 20 | Consolas |
| Component values | MathTex, 18 | Text |
| Annotations | Text, JetBrains Mono, 16 | Consolas |

## Three Non-Negotiable Rules
1. Nothing appears — everything Create()d or transformed. No self.add(),
   no FadeIn() for primary content.
2. Every equation term synchronized with circuit highlight (simultaneous
   Indicate). No term before its component.
3. Color is a contract. Role colors never change meaning mid-scene.

## Four-Beat Transformation (every replacement op)
```
Beat 1 INDICATE (0.4s)  Indicate(targets, INDICATE)
Beat 2 COMPRESS (0.5s)  targets scale→0.1 toward centroid, color→CONSUMED
Beat 3 EMERGE   (0.6s)  new mobject grows from centroid, RESULT green
Beat 4 SETTLE   (0.3s)  new mobject → role color, then wait(1.0)
```
Implemented: `elxanima.grammar.ops.four_beat`.

## Circuit Drawing Order
GND dot (Flash) → wire (Create, run_time ∝ length) → component (Create)
→ label (Write, lag 0.3) → value (Write, lag 0.2) → junction dots →
source last (ACTIVE). Total 3–6 s.

## Equation Building
Term appears WITH Indicate on its component; CurvedArrow (SECONDARY)
links circuit→term, fades ≤0.8 s; after full equation: Circumscribe
(RESULT), wait(1.5). Implemented: `ops.sync_term`.

## Attention Toolkit
| Situation | Tool |
|---|---|
| Look at this | Indicate(mob, INDICATE), 0.5s |
| This is the result | Flash(mob, RESULT, flash_radius=0.4) |
| This group | Circumscribe(mob, RESULT) |
| Current flowing | ShowPassingFlash(wire.copy(), time_width=0.4, run_time=1.5, linear) |
| These are linked | CurvedArrow(SECONDARY) → FadeOut 0.8s |
| Parameter change | ValueTracker + always_redraw |

## Timing Standards
wait: 2.0 title/insight · 1.5 equation step · 1.0 transform · 0.8 between
derivation steps · 0.5 label · 0.3 link arrow.
run_time: wire length/3 · component 0.8 · eq term 0.6 · label 0.4 ·
transform 0.8 · indicate 0.5.

## Four-Act Scene Structure
ACT1 ESTABLISH (10–15%): title → circuit draws → hold. No equations.
ACT2 ANALYZE (50–60%): panel fades in right; equation builds synced;
four-beat transforms; transient link arrows.
ACT3 RESULT (20–25%): final form, Circumscribe, key annotation Flash,
plot from solved state.
ACT4 CAUSE-EFFECT (10–15%): ValueTracker sweep, always_redraw, return
to nominal.

## Failure Modes (reject output that does these)
self.add/FadeIn primary content · teleporting replacements · unsynced
equations · off-palette colors · wait(0.1) spam · camera movement ·
persistent annotations · simultaneous transforms · #000000 background.
