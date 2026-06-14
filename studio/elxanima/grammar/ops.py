"""Animation grammar v1 - verbs implementing the locked style reference
(handoff v0.4, Part 4).

Rules these verbs enforce:
  - Replacements use the four-beat structure, never a raw swap.
  - Equation terms appear simultaneously with their circuit highlight.
  - Link arrows are transient (fade within 0.8 s).
  - Current is shown with ShowPassingFlash on a wire copy.

v0 verbs (glow, series_combine) kept for older scenes.
"""

import numpy as np

from manim import (
    AnimationGroup, Circumscribe, Create, CurvedArrow, FadeOut, Flash,
    Indicate, ReplacementTransform, ShowPassingFlash, VGroup, Write, linear,
)

from ..core import style


# ---------------------------------------------------------------- attention
def indicate(*mobjects, run_time=0.5):
    """'Look at this' - transient pulse in INDICATE color."""
    return AnimationGroup(*(
        Indicate(m, color=style.ELXANIMA_INDICATE, run_time=run_time)
        for m in mobjects))


def result_flash(mobject):
    """'This is the result.'"""
    return Flash(mobject, color=style.ELXANIMA_RESULT, flash_radius=0.4)


def circumscribe_result(mobject):
    """'This group is the answer.'"""
    return Circumscribe(mobject, color=style.ELXANIMA_RESULT)


def flow_pulse(wire, run_time=1.5):
    """'Current flows here' - passing flash along a copy of the wire."""
    pulse = wire.copy().set_stroke(style.ELXANIMA_SIGNAL, width=5)
    return ShowPassingFlash(pulse, time_width=0.4, run_time=run_time,
                            rate_func=linear)


# ----------------------------------------------------------- four-beat core
def four_beat(scene, targets, result, role_color=None, midpoint=None,
              extra_fade=()):
    """The transformation grammar (spec 4.6). Replaces `targets` with
    `result` in four beats:

      1 INDICATE (0.4s)  targets pulse
      2 COMPRESS (0.5s)  targets shrink toward centroid, color -> CONSUMED
      3 EMERGE   (0.6s)  result grows from centroid in RESULT green
      4 SETTLE   (0.3s)  result settles to its role color, wait(1.0)

    `targets` is a sequence of mobjects; `result` is pre-positioned at its
    final location. `extra_fade` (wires, labels) dims out during beat 2.
    """
    role_color = role_color or style.ELXANIMA_PASSIVE
    group = VGroup(*targets)
    mid = (np.array(midpoint, dtype=float) if midpoint is not None
           else group.get_center())

    # Beat 1 - INDICATE
    scene.play(indicate(*targets, run_time=0.4))
    # Beat 2 - COMPRESS
    anims = [t.animate.scale(0.1).move_to(mid)
             .set_color(style.ELXANIMA_CONSUMED) for t in targets]
    anims += [m.animate.set_color(style.ELXANIMA_CONSUMED).set_opacity(0.3)
              for m in extra_fade]
    scene.play(*anims, run_time=0.5)
    # Beat 3 - EMERGE
    final_pos = result.get_center()
    result.scale(0.01).move_to(mid).set_color(style.ELXANIMA_RESULT)
    scene.play(FadeOut(group), *(FadeOut(m) for m in extra_fade),
               result.animate.scale(100).move_to(final_pos), run_time=0.6)
    # Beat 4 - SETTLE
    scene.play(result.animate.set_color(role_color), run_time=0.3)
    scene.wait(1.0)
    return result


# ------------------------------------------------------ synchronized terms
def sync_term(scene, component, term, link=True, write_run_time=0.6):
    """Equation term appears WITH its component highlight (rule 2), then a
    transient CurvedArrow links circuit -> term (fades within 0.8 s)."""
    scene.play(
        Indicate(component, color=style.ELXANIMA_INDICATE),
        Write(term, run_time=write_run_time),
    )
    if link:
        arrow = CurvedArrow(
            component.get_right() + np.array([0.1, 0, 0]),
            term.get_left() + np.array([-0.1, 0, 0]),
            color=style.ELXANIMA_SECONDARY, stroke_width=2.5,
            tip_length=0.15)
        scene.play(Create(arrow), run_time=0.4)
        scene.wait(0.3)
        scene.play(FadeOut(arrow), run_time=0.4)
    scene.wait(0.5)


# ------------------------------------------------------------- v0 verbs
def glow(*mobjects, color=style.ELXANIMA_INDICATE, scale=1.12):
    """v0 alias - components announce involvement in the next operation."""
    return AnimationGroup(*(
        Indicate(m, color=color, scale_factor=scale) for m in mobjects))


def series_combine(scene, comp1, comp2, equivalent, run_time=1.2):
    """v0 form kept for old scenes. New scenes: use four_beat directly."""
    scene.play(glow(comp1, comp2))
    return ReplacementTransform(VGroup(comp1, comp2), equivalent)
