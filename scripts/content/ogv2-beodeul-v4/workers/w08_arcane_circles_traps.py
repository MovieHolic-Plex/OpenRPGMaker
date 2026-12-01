#!/usr/bin/env python3
"""Worker W08 — Pack F: Arcane Portals, elven_journey Magic Circles/Barriers & Dungeon Traps.

Official `beodeul-ogv2-v4` Carbon Medium 1-Pass generator locked 100% to
`harness/object-gen-v2/palettes/fable-city.json` (`pv=0, av=0, #000000=0px`).

Assigned 7 multi-frame kits (12 frames each):
  1. `bd-v4-portal-rift`    (3x3 = 48x48px, 12f, rep_frame=2)
  2. `bd-v4-magic-circle-gold` (3x3 = 48x48px, 12f, rep_frame=2, passable floor spell)
  3. `bd-v4-barrier-hex`       (3x3 = 48x48px, 12f, rep_frame=2)
  4. `bd-v4-wraith-rune-trap`        (2x2 = 32x32px, 12f, rep_frame=2, passable floor trap)
  5. `bd-v4-trap-spikes`       (2x2 = 32x32px, 12f, rep_frame=5)
  6. `bd-v4-trap-flamethrower` (1x2 = 16x32px, 12f, rep_frame=5)
  7. `bd-v4-lightning-pillar`  (1x3 = 16x48px, 12f, rep_frame=2)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

WORKER_DIR = Path(__file__).resolve().parent
if str(WORKER_DIR) not in sys.path:
    sys.path.insert(0, str(WORKER_DIR))

from ogv2_craft import (  # noqa: E402
    TRANSPARENT,
    Canvas,
    Color,
    draw_ground_shadow,
    draw_sparkle,
    fill_ashlar,
    fill_stone_top,
    hash2d,
    rc,
    save_png_kit,
    scatter_moss,
)


# ==============================================================================
# 1. `bd-v4-portal-rift` (3x3 = 48x48px, 12 frames, rep_frame=2)
#    Twin weathered carved runic monoliths & curved megalith capstone arch
#    framing a 12-frame swirling indigo-sapphire-cyan dimensional vortex,
#    with a mossy step-onto stone threshold at bottom-center (1, 2).
# ==============================================================================


def _portal_in_aperture(x: int, y: int) -> bool:
    """Return True if pixel `(x, y)` lies inside the arched stone portal opening."""
    if x < 13 or x > 34 or y < 12 or y > 38:
        return False
    if y < 18:
        dx = (x - 23.5) / 11.2
        dy = (y - 18.0) / 6.3
        return (dx * dx + dy * dy) <= 1.0
    return True


def _sculpt_portal_static_stone() -> tuple[Canvas, Canvas]:
    """Return `(under_base, stone_frame)` so the swirling vortex nests cleanly inside the arch."""
    under = Canvas(48, 48)
    # Ground contact shadows under twin monoliths and front threshold step
    draw_ground_shadow(under, 9.0, 43.2, 7.6, 2.8, outer=rc("pavement", 1), inner=rc("ink", 0))
    draw_ground_shadow(under, 38.5, 43.2, 7.6, 2.8, outer=rc("pavement", 1), inner=rc("ink", 0))
    for x in range(13, 35):
        under.px_if_empty(x, 46, rc("ink", 0) if 15 <= x <= 32 else rc("pavement", 0))
        if 14 <= x <= 33:
            under.px_if_empty(x, 47, rc("pavement", 1) if (x % 2 == 0) else TRANSPARENT)

    frame = Canvas(48, 48)

    # --- Twin Standing Monolith Pillars (Left x=4..14, Right x=33..43, y=13..43) ---
    fill_ashlar(
        frame, 4, 13, 14, 42, ramp="ibushi", base=4, course_h=5, block_w=6, seed=31, contour=False
    )
    fill_ashlar(
        frame, 33, 13, 43, 42, ramp="ibushi", base=4, course_h=5, block_w=6, seed=47, contour=False
    )

    # Blend weathered kawara/stone blocks + directional 3/4 bevels on pillars
    for side, (xa, xb) in enumerate(((4, 14), (33, 43))):
        for y in range(13, 43):
            for x in range(xa, xb + 1):
                h = hash2d(x, y, 91 + side * 17)
                if side == 0:
                    # Left pillar: x=4 outer contour, x=5 sunlit chamfer, x=13..14 inner jamb reveal
                    if x == 4:
                        frame.px(x, y, rc("ibushi", 0))
                    elif x == 5:
                        frame.px(x, y, rc("stone", 5 if (y % 5 != 4) else 3))
                    elif x == 13:
                        frame.px(x, y, rc("kawara", 2 if (h & 3) else 1))
                    elif x == 14:
                        frame.px(x, y, rc("kawara", 0 if y < 19 else 1))
                    elif (h % 7) == 0:
                        frame.px(x, y, rc("kawara", 3 + (h % 2)))
                else:
                    # Right pillar: x=33..34 inner jamb catching light, x=35 sunlit front-left edge, x=42..43 dark side
                    if x == 33:
                        frame.px(x, y, rc("kawara", 1 if y < 19 else 2))
                    elif x == 34:
                        frame.px(x, y, rc("kawara", 3 if (y % 5 != 4) else 2))
                    elif x == 35:
                        frame.px(x, y, rc("stone", 4 if (y % 5 != 4) else 2))
                    elif x == 42:
                        frame.px(x, y, rc("ibushi", 1 + (1 if (h & 3) == 0 else 0)))
                    elif x == 43:
                        frame.px(x, y, rc("ibushi", 0))
                    elif (h % 7) == 0:
                        frame.px(x, y, rc("kawara", 3))

    # Flared monolith foot plinths (left x=3..15, right x=32..44, y=39..44)
    for xa, xb, seed in ((3, 15, 63), (32, 44, 79)):
        fill_stone_top(frame, xa, 39, xb, 40, ramp="stone", base=5, slab_w=5, slab_h=2, seed=seed)
        fill_ashlar(frame, xa, 41, xb, 43, ramp="ibushi", base=3, course_h=3, block_w=5, seed=seed + 3, contour=False)
        frame.hline(xa, xb, 44, rc("ibushi", 0))
        frame.vline(xa, 39, 44, rc("ibushi", 0))
        frame.vline(xb, 39, 44, rc("ibushi", 0))

    # Recessed dark rune channel grooves on pillar faces (x=8..9 and x=38..39, y=16..36)
    for cx_r in (8, 38):
        frame.rect(cx_r - 1, 16, cx_r + 1, 36, rc("kawara", 1))
        frame.vline(cx_r, 16, 36, rc("navy", 0))
        for ry_bar in (16, 22, 28, 36):
            frame.hline(cx_r - 1, cx_r + 1, ry_bar, rc("ibushi", 2))

    # --- Mossy Step-Onto Threshold Slab at Bottom Center (x=14..33, y=38..45) ---
    fill_stone_top(frame, 14, 38, 33, 42, ramp="flagstone", base=4, slab_w=6, slab_h=3, seed=105)
    # Subtle radial flagstone joints & recessed inner portal sill groove
    frame.vline(20, 39, 42, rc("flagstone", 2))
    frame.vline(27, 39, 42, rc("flagstone", 2))
    frame.hline(16, 31, 38, rc("kawara", 2))
    frame.hline(17, 30, 39, rc("tile", 3))
    frame.hline(15, 32, 42, rc("flagstone", 5))
    # Front vertical threshold riser (y=43..45)
    for x in range(14, 34):
        joint = x in (20, 27)
        frame.px(x, 43, rc("flagstone", 1 if joint else 3))
        frame.px(x, 44, rc("ibushi", 1 if joint else 2))
        frame.px(x, 45, rc("ibushi", 0))
    frame.vline(14, 38, 45, rc("ibushi", 1))
    frame.vline(33, 38, 45, rc("ibushi", 1))

    # --- Curved Megalith Capstone Arch (x=2..45, y=2..16) ---
    # 3/4 Horizontal Top Plane of Capstone (y=2..8, arched slightly)
    for y in range(2, 9):
        inset = 3 if y == 2 else (2 if y == 3 else (1 if y in (4, 8) else 0))
        xa, xb = 2 + inset, 45 - inset
        for x in range(xa, xb + 1):
            h = hash2d(x, y, 131)
            if y == 2 or x == xa or x == xb:
                frame.px(x, y, rc("ibushi", 1 if y == 2 else 0))
            elif y == 3:
                frame.px(x, y, rc("stone", 6 if x < 34 else 5))
            elif y == 8:
                frame.px(x, y, rc("stone", 6 if 6 <= x <= 38 else 4))
            else:
                idx = 5 + (1 if (h % 5 == 0 and x < 32) else 0) - (1 if (h % 9 == 0 or x > 38) else 0)
                if (x in (15, 31) and y in (4, 5, 6)) or (y == 5 and 16 <= x <= 29 and x % 7 == 0):
                    idx = 3
                frame.px(x, y, rc("stone", idx))

    # Sculpted Front Arch Face & Voussoirs (y=9..16)
    for y in range(9, 17):
        inset = 0 if y <= 12 else (1 if y == 13 else 2)
        xa, xb = 2 + inset, 45 - inset
        for x in range(xa, xb + 1):
            # Carve arched underside over central vortex (y >= 12)
            if y >= 12 and 14 <= x <= 33:
                dx = (x - 23.5) / 10.5
                arch_ceil = 11.8 + 4.4 * (dx * dx)
                if y > arch_ceil:
                    continue
                if y > arch_ceil - 1.15:
                    frame.px(x, y, rc("ibushi", 0))
                    continue
            if x == xa or x == xb or (y == 14 and (x <= 5 or x >= 42)):
                frame.px(x, y, rc("ibushi", 0))
                continue
            h = hash2d(x, y, 149)
            # Radial voussoir stone joints around arch
            is_joint = (x in (11, 16, 20, 27, 31, 36)) or (y == 11 and (x < 18 or x > 29))
            if is_joint:
                frame.px(x, y, rc("ibushi", 1 if x > 24 else 2))
            else:
                tone = 4 if y == 9 else (3 if x < 34 else 2)
                if (h & 7) == 0:
                    tone += 1
                frame.px(x, y, rc("ibushi" if (h & 3) else "kawara", tone))
    # Dark soffit overhang beneath lintel outer wings
    frame.hline(4, 14, 14, rc("ibushi", 1))
    frame.hline(33, 43, 14, rc("ibushi", 1))

    # Carved Central Keystone Diamond Bezel (cx=23.5, cy=9.5)
    for dy in range(-3, 4):
        span = 3 - abs(dy)
        for dx in range(-span, span + 1):
            kx, ky = 23 + dx, 9 + dy
            if abs(dx) + abs(dy) == 3:
                frame.px(kx, ky, rc("kawara", 1))
            else:
                frame.px(kx, ky, rc("navy", 1))

    # Lush 3/4 Moss Cushions & Hanging Tendrils on Capstone & Plinths
    moss_pads = [
        (9, 4, 5, 2),
        (21, 3, 4, 2),
        (36, 5, 5, 2),
        (6, 40, 3, 1),
        (41, 40, 3, 1),
    ]
    for mx, my, mrx, mry in moss_pads:
        for y in range(my - mry - 1, my + mry + 2):
            for x in range(mx - mrx - 1, mx + mrx + 2):
                d = ((x - mx) / max(1.0, mrx)) ** 2 + ((y - my) / max(1.0, mry)) ** 2
                if d <= 1.05:
                    h = hash2d(x, y, 173)
                    light = -(x - mx) * 0.4 - (y - my) * 0.8
                    m_idx = 4 if light > 0.5 else (3 if light > -0.4 else 1 + (h & 1))
                    if d > 0.78 and y >= my:
                        m_idx = 0
                    frame.px(x, y, rc("moss" if (h % 3) else "foliage", m_idx))
    # Hanging vine tendrils over lintel lip
    for vx, vlen in ((8, 3), (11, 2), (35, 3), (38, 2)):
        for dy in range(vlen):
            frame.px(vx, 8 + dy, rc("moss", 3 - min(2, dy)))
    scatter_moss(frame, 5, 28, 12, 42, density=9, seed=181)
    scatter_moss(frame, 35, 28, 42, 42, density=9, seed=193)
    scatter_moss(frame, 14, 39, 17, 43, density=7, seed=199)
    scatter_moss(frame, 30, 39, 33, 43, density=7, seed=211)

    return under, frame


def build_portal_witcher() -> None:
    n_frames = 12
    under_base, stone_frame = _sculpt_portal_static_stone()
    frames: list[Canvas] = []

    # Three stacked Elder-style angular pixel runes per monolith channel (3px wide x 4px tall)
    pillar_runes = [
        [(0, 0), (1, 0), (0, 1), (1, 2), (2, 2), (1, 3)],
        [(1, 0), (0, 1), (2, 1), (1, 2), (0, 3), (2, 3)],
        [(0, 0), (2, 0), (1, 1), (1, 2), (0, 3), (1, 3)],
    ]

    for f in range(n_frames):
        cv = under_base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # 1. Swirling Indigo-Sapphire-Cyan Dimensional Vortex inside Portal Aperture
        for y in range(12, 39):
            for x in range(13, 35):
                if not _portal_in_aperture(x, y):
                    continue
                dx = (x - 23.5) / 10.2
                dy = (y - 25.2) / 13.0
                r = math.hypot(dx, dy)
                theta = math.atan2(dy, dx)

                # Logarithmic 3-arm inward spiral + harmonic counter-ripple (100% 12f periodic)
                spiral = math.sin(3.0 * theta + 6.4 * (1.0 - r) - phase)
                ripple = math.cos(2.0 * theta - 7.5 * r + phase)
                val = 0.68 * spiral + 0.32 * ripple

                if r >= 0.92:
                    c = rc("ink", 0) if val < 0.25 else rc("navy", 1)
                elif r >= 0.76:
                    c = rc("navy", 0 if val < -0.3 else (2 if val < 0.35 else 4))
                elif r < 0.14:
                    # Bright pulsing dimensional singularity eye
                    eye_pulse = math.sin(phase)
                    c = rc("white", 6) if (r < 0.09 + 0.03 * eye_pulse) else rc("glass", 6)
                else:
                    # Smooth indigo -> sapphire -> cyan -> white spiral arms
                    band = val + (0.42 * (1.0 - r))
                    if band > 0.92:
                        c = rc("white", 6)
                    elif band > 0.68:
                        c = rc("glass", 6)
                    elif band > 0.42:
                        c = rc("glass", 5)
                    elif band > 0.16:
                        c = rc("glass", 4)
                    elif band > -0.08:
                        c = rc("blue", 4)
                    elif band > -0.32:
                        c = rc("blue", 3)
                    elif band > -0.56:
                        c = rc("navy", 3)
                    else:
                        c = rc("navy", 1 if r > 0.52 else 2)
                cv.px(x, y, c)

        # Reality-tear lightning filaments & inward-spiraling motes inside aperture
        for m_i in range(5):
            prog = ((f / n_frames) + m_i * 0.2) % 1.0
            mr = 0.82 * (1.0 - 0.72 * prog)
            ma = phase + m_i * (2.0 * math.pi / 5.0) - prog * 2.4
            mx = int(round(23.5 + math.cos(ma) * mr * 9.5))
            my = int(round(25.2 + math.sin(ma) * mr * 12.0))
            if _portal_in_aperture(mx, my):
                cv.px(mx, my, rc("white", 6) if prog > 0.45 else rc("glass", 6))
                if m_i == (f % 5) and 17 <= mx <= 30 and 17 <= my <= 34:
                    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        if _portal_in_aperture(mx + ox, my + oy):
                            cv.px(mx + ox, my + oy, rc("glass", 5))

        # 2. Composite Static Megalith Arch & Threshold Over Vortex Edges
        cv.blit(stone_frame)

        # 3. Animated Cyan Bounce Light on Inner Stone Jambs & Threshold Sill
        sill_glow = 0.5 + 0.5 * math.sin(phase)
        for y in range(18, 38):
            wave = math.sin(phase - y * 0.35)
            if wave > 0.15:
                cv.px(13, y, rc("tile", 4 if wave > 0.6 else 3))
                cv.px(34, y, rc("tile", 5 if wave > 0.6 else 4))
        for x in range(17, 31):
            w_x = math.sin(phase + (x - 23.5) * 0.45)
            cv.px(x, 38, rc("glass", 5 if w_x > 0.35 else 3))
            if w_x > 0.55:
                cv.px(x, 39, rc("glass", 5))
            elif sill_glow > 0.65 and x in (22, 23, 24, 25):
                cv.px(x, 39, rc("glass", 4))

        # 4. Pulsing Cyan Rune Channels on Both Monoliths + Keystone Gem
        for idx_g, gy0 in enumerate((17, 23, 30)):
            # Upward traveling mana surge across the 3 stacked glyphs
            surge = math.sin(phase - idx_g * 1.15)
            c_main = (
                rc("white", 6)
                if surge > 0.72
                else (rc("glass", 6) if surge > 0.25 else (rc("glass", 4) if surge > -0.3 else rc("blue", 3)))
            )
            c_dim = rc("glass", 4) if surge > 0.2 else rc("blue", 2)
            glyph = pillar_runes[idx_g]
            for lx_base in (7, 37):
                for gx, gy in glyph:
                    cv.px(lx_base + gx, gy0 + gy, c_main if (gx == 1) else c_dim)

        # Keystone diamond gem pulse at (23, 9)
        kp = math.sin(phase + 0.6)
        cv.px(23, 9, rc("white", 6) if kp > 0.0 else rc("glass", 6))
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cv.px(23 + ox, 9 + oy, rc("glass", 5 if kp > 0.2 else 4))
        for ox, oy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            cv.px(23 + ox, 9 + oy, rc("blue", 3))

        frames.append(cv)

    save_png_kit("bd-v4-portal-rift", frames, rep_frame=2)


# ==============================================================================
# 2. `bd-v4-magic-circle-gold` (3x3 = 48x48px, 12 frames, rep_frame=2)
#    elven_journey-style grand ancient spell array in foreshortened 3/4 perspective
#    (`rx=22, ry=19` centered at `(23.5, 24.5)`): concentric double golden rings,
#    rotating inscribed octagram & counter-rotating hexagram, 8 orbiting abstract
#    micro-rune sigils, and radial light pulses over transparent walkable ground!
# ==============================================================================


# 4 abstract non-Latin geometric pixel rune sigils (3x3 offsets around (0, 0)),
# repeated twice around the 8-slot track so a 2-slot rotation over 12 frames loops seamlessly!
_GOLD_MICRO_SIGILS: list[list[tuple[int, int]]] = [
    [(0, -1), (-1, 0), (0, 0), (1, 0), (0, 1)],          # Astral cross
    [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)],        # Saltire sparks
    [(0, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)], # Crown triad
    [(-1, -1), (0, -1), (1, -1), (0, 0), (0, 1)],        # T-spur balance
]


def _gold_tone(pulse_dist: float, base_bright: int = 3) -> Color:
    """Map distance to the expanding radial light pulse `[0..0.5]` onto locked gold shades."""
    if pulse_dist < 0.065:
        return rc("white", 6)
    if pulse_dist < 0.14:
        return rc("yellow", 5)
    if pulse_dist < 0.24:
        return rc("yellow", 4)
    return rc("yellow", base_bright) if base_bright >= 3 else rc("orange", 3)


def _draw_foreshortened_chord(
    cv: Canvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    pulse_r: float,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    base_idx: int = 3,
) -> None:
    """Rasterize a crisp 1px foreshortened golden spell chord with radial pulse brightening."""
    ix0, iy0 = int(round(x0)), int(round(y0))
    ix1, iy1 = int(round(x1)), int(round(y1))
    steps = max(abs(ix1 - ix0), abs(iy1 - iy0), 1)
    for s in range(steps + 1):
        t = s / steps
        px = int(round(ix0 + (ix1 - ix0) * t))
        py = int(round(iy0 + (iy1 - iy0) * t))
        r_norm = math.hypot((px - cx) / rx, (py - cy) / ry)
        p_dist = min(abs(r_norm - pulse_r), 1.0 - abs(r_norm - pulse_r))
        cv.px(px, py, _gold_tone(p_dist, base_idx))


def build_magic_circle_gold() -> None:
    n_frames = 12
    cx, cy = 23.5, 24.5
    rx, ry = 22.0, 19.0
    frames: list[Canvas] = []

    for f in range(n_frames):
        cv = Canvas(48, 48)
        t_norm = f / n_frames
        # Seamless radial pulse wave expanding from center (0.0 -> 1.0)
        pulse_r = (0.18 + t_norm) % 1.0

        # Seamless symmetry-locked rotations over 12 frames:
        # - 8-fold outer octagram & rune track rotate by +2 slots (+pi/2) across 12f
        # - 6-fold inner hexagram rotates by -1 slot (-pi/3) across 12f
        rot_outer = t_norm * (math.pi / 2.0)
        rot_inner = -t_norm * (math.pi / 3.0)

        # 1. Concentric Double Golden Rings + Crisp Inner Sanctum Ring
        #    (Keep wide transparent interior sectors so underlying stone/grass shows clearly!)
        ring_radii = (1.00, 0.77, 0.44)
        ring_pixels: list[tuple[int, int, float]] = []
        for y in range(3, 46):
            for x in range(1, 47):
                rn = math.hypot((x - cx) / rx, (y - cy) / ry)
                if rn > 1.04:
                    continue
                for idx_rr, rr in enumerate(ring_radii):
                    tol = 0.022 if idx_rr in (0, 1) else 0.026
                    if abs(rn - rr) <= tol:
                        ring_pixels.append((x, y, rn))
                        break

        # Subtle 1px ground-etching dark gold shadow at (x, y+1) so rings read on light stone
        for x, y, _ in ring_pixels:
            cv.px_if_empty(x, y + 1, rc("yellow", 1) if (x + y) % 2 == 0 else rc("orange", 1))

        # Paint crisp golden rings modulated by radial light pulse & angular shimmer
        for x, y, rn in ring_pixels:
            ang = math.atan2((y - cy) / ry, (x - cx) / rx)
            p_dist = min(abs(rn - pulse_r), 1.0 - abs(rn - pulse_r))
            shimmer = 4 if math.sin(4.0 * ang - 2.0 * math.pi * t_norm) > 0.25 else 3
            cv.px(x, y, _gold_tone(p_dist, shimmer))

        # 2. Rotating Inscribed Octagram (two 4-fold squares offset by pi/4 at r = 0.77)
        oct_pts = [
            (
                cx + rx * 0.77 * math.cos(rot_outer + k * (math.pi / 4.0)),
                cy + ry * 0.77 * math.sin(rot_outer + k * (math.pi / 4.0)),
            )
            for k in range(8)
        ]
        for sq_offset in (0, 1):
            for i in range(4):
                p0 = oct_pts[sq_offset + i * 2]
                p1 = oct_pts[sq_offset + ((i + 1) % 4) * 2]
                _draw_foreshortened_chord(cv, p0[0], p0[1], p1[0], p1[1], pulse_r, cx, cy, rx, ry, 3)

        # Short radial tick bridges linking outer double rings at the 8 octagram vertices
        for k in range(8):
            a_k = rot_outer + k * (math.pi / 4.0)
            x_in, y_in = cx + rx * 0.78 * math.cos(a_k), cy + ry * 0.78 * math.sin(a_k)
            x_out, y_out = cx + rx * 1.00 * math.cos(a_k), cy + ry * 1.00 * math.sin(a_k)
            _draw_foreshortened_chord(cv, x_in, y_in, x_out, y_out, pulse_r, cx, cy, rx, ry, 4)

        # 3. Counter-Rotating Inscribed Hexagram (two equilateral triangles at r = 0.44)
        hex_pts = [
            (
                cx + rx * 0.44 * math.cos(rot_inner + k * (math.pi / 3.0)),
                cy + ry * 0.44 * math.sin(rot_inner + k * (math.pi / 3.0)),
            )
            for k in range(6)
        ]
        for tri_offset in (0, 1):
            for i in range(3):
                p0 = hex_pts[tri_offset + i * 2]
                p1 = hex_pts[tri_offset + ((i + 1) % 3) * 2]
                _draw_foreshortened_chord(cv, p0[0], p0[1], p1[0], p1[1], pulse_r, cx, cy, rx, ry, 4)

        # 4. Eight Orbiting Micro-Rune Sigils in the Outer Band (r = 0.885, between 0.77 and 1.00)
        p_band = min(abs(0.885 - pulse_r), 1.0 - abs(0.885 - pulse_r))
        for k in range(8):
            sigil = _GOLD_MICRO_SIGILS[k % 4]
            a_sig = rot_outer + (k + 0.5) * (math.pi / 4.0)
            sx = int(round(cx + rx * 0.885 * math.cos(a_sig)))
            sy = int(round(cy + ry * 0.885 * math.sin(a_sig)))
            sig_active = ((k + f) % 4) == 0 or p_band < 0.13
            for ox, oy in sigil:
                px, py = sx + ox, sy + oy
                if ox == 0 and oy == 0:
                    cv.px(px, py, rc("white", 6) if sig_active else rc("yellow", 5))
                else:
                    cv.px(px, py, rc("yellow", 5 if sig_active else 3))
                cv.px_if_empty(px, py + 1, rc("yellow", 0))

        # 5. Open Astral Diamond Eyelet at Center (hollow center so floor shows right through!)
        center_hot = pulse_r < 0.22 or pulse_r > 0.90
        for ox, oy in ((0, -2), (-2, 0), (2, 0), (0, 2)):
            cv.px(24 + ox, 24 + oy, rc("white", 6) if center_hot else rc("yellow", 5))
        for ox, oy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            cv.px(24 + ox, 24 + oy, rc("yellow", 4))

        for k in range(8):
            vx, vy = int(round(oct_pts[k][0])), int(round(oct_pts[k][1]))
            cv.px(vx, vy, rc("white", 6))
            # Sequential star flash sweeping around outer perimeter nodes
            a_out = rot_outer + k * (math.pi / 4.0)
            ox = int(round(cx + rx * 1.00 * math.cos(a_out)))
            oy = int(round(cy + ry * 1.00 * math.sin(a_out)))
            if k in ((f * 2 // 3) % 8, ((f * 2 // 3) + 4) % 8):
                draw_sparkle(cv, ox, oy, 2, core=rc("white", 6), arm=rc("yellow", 5))
            else:
                cv.px(ox, oy, rc("yellow", 5))

        frames.append(cv)

    save_png_kit("bd-v4-magic-circle-gold", frames, rep_frame=2)


# ==============================================================================
# 3. `bd-v4-barrier-hex` (3x3 = 48x48px, 12 frames, rep_frame=2)
#    elven_journey & Fern's iconic defensive magic barrier (`arcane_volley` shield):
#    3/4 domed/curved wall of crisp interlocking hexagonal mana plates with
#    transparent interior hex windows & a 12-frame diagonal impact ripple wave!
# ==============================================================================


def _hex_cell_metrics(u: float, v: float, size: float) -> tuple[int, int, float, float, float]:
    """Pointy-top axial hex grid lookup returning `(q_id, r_id, edge_frac, dx, dy)`.
    `edge_frac == 0.0` at hex center and `1.0` along the 6 edges of the hexagon.
    """
    fq = (math.sqrt(3.0) / 3.0 * u - 1.0 / 3.0 * v) / size
    fr = (2.0 / 3.0 * v) / size
    fs = -fq - fr

    rq, rr, rs = round(fq), round(fr), round(fs)
    dq, dr, ds = abs(rq - fq), abs(rr - fr), abs(rs - fs)
    if dq > dr and dq > ds:
        rq = -rr - rs
    elif dr > ds:
        rr = -rq - rs

    cx_h = size * math.sqrt(3.0) * (rq + rr * 0.5)
    cy_h = size * 1.5 * rr
    dx = u - cx_h
    dy = v - cy_h

    # Exact pointy-top hex norm (distance to nearest of the 6 edges normalized to [0..1])
    inradius = size * math.sqrt(3.0) * 0.5
    ax, ay = abs(dx), abs(dy)
    h_dist = max(ax, 0.5 * ax + (math.sqrt(3.0) * 0.5) * ay)
    edge_frac = h_dist / max(0.01, inradius)
    return int(rq), int(rr), edge_frac, dx, dy


def _precompute_barrier_shell() -> list[tuple[int, int, int, int, float, float, float, bool, bool]]:
    """Precompute 3/4 domed shell pixel geometry for deterministic, crisp 12-frame rendering."""
    pts: list[tuple[int, int, int, int, float, float, float, bool, bool]] = []
    for y in range(4, 45):
        for x in range(3, 45):
            nx = (x - 23.5) / 20.5
            if abs(nx) > 1.0:
                continue
            # 3/4 domed silhouette: arched sky crown + curved forward-projecting ground rim
            y_top = 5.0 + 12.0 * (nx * nx)
            y_bot = 33.5 + 9.5 * math.sqrt(max(0.0, 1.0 - nx * nx))
            if y < y_top or y > y_bot:
                continue

            # 3/4 crown ridge separating sky-facing dome cap from vertical convex front wall
            y_ridge = 15.0 + 5.5 * (nx * nx)
            is_top_plane = y <= y_ridge
            is_outer_rim = (
                (y - y_top) < 1.55
                or (y_bot - y) < 1.45
                or abs(nx) > 0.935
            )

            # Spherical/cylindrical 3/4 surface parameterization so hexes foreshorten on dome curves
            u = math.asin(max(-0.97, min(0.97, nx))) * 19.2
            if y < y_ridge:
                # Stronger vertical foreshortening on the tilted 3/4 top dome cap
                v = (y - y_ridge) * 1.48
            else:
                v = (y - y_ridge) * 1.04

            hq, hr, edge_f, ldx, ldy = _hex_cell_metrics(u, v, 6.8)
            pts.append((x, y, hq, hr, edge_f, ldx, ldy, is_top_plane, is_outer_rim))
    return pts


def build_barrier_hex() -> None:
    n_frames = 12
    shell_pts = _precompute_barrier_shell()
    frames: list[Canvas] = []

    # Focal arcane_volley spell impact point on the upper-left-front dome facet
    imp_x, imp_y = 18.0, 19.0

    for f in range(n_frames):
        cv = Canvas(48, 48)
        t_norm = f / n_frames
        phase = 2.0 * math.pi * t_norm

        # Grounded luminous mana arc shadow along bottom front base of barrier
        for x in range(5, 43):
            nx = (x - 23.5) / 20.5
            yb = int(round(33.5 + 9.5 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            cv.px(x, yb + 1, rc("navy", 0) if (x % 2 == 0) else rc("pavement", 1))

        # Per-cell ripple intensity cache so each hex plate facets uniformly like a crystal tile
        cell_wave: dict[tuple[int, int], float] = {}

        for x, y, hq, hr, edge_f, ldx, ldy, is_top_plane, is_outer_rim in shell_pts:
            # Outer structural mana arch rim
            if is_outer_rim:
                nx = (x - 23.5) / 20.5
                y_top = 5.0 + 12.0 * (nx * nx)
                if (y - y_top) < 0.9:
                    cv.px(x, y, rc("navy", 1) if abs(nx) > 0.6 else rc("blue", 3))
                elif is_top_plane and x < 31:
                    cv.px(x, y, rc("white", 6) if abs(nx) < 0.35 else rc("glass", 6))
                else:
                    rim_pulse = math.sin(phase - (x + y) * 0.14)
                    cv.px(x, y, rc("glass", 5 if rim_pulse > 0.25 else 3))
                continue

            key = (hq, hr)
            if key not in cell_wave:
                cx_scr = x - ldx * 0.95
                cy_scr = y - ldy * 0.85
                dist_imp = math.hypot((cx_scr - imp_x) / 30.0, (cy_scr - imp_y) / 26.0)
                ring_d = (dist_imp - ((t_norm + 0.88) % 1.0)) % 1.0
                shock = max(0.0, 1.0 - min(ring_d, 1.0 - ring_d) * 5.0)
                diag = 0.5 + 0.5 * math.sin(phase - (hq * 0.75 + hr * 0.65))
                cell_wave[key] = max(shock, 0.38 * diag)

            w_val = cell_wave[key]
            bevel_light = -(ldx * 0.65 + ldy * 0.75)

            # 1. Crisp Straight-Edged 1px Hexagonal Structural Rib (edge_f >= 0.86)
            if edge_f >= 0.86:
                is_vertex = (abs(ldx) < 1.35 and abs(ldy) > 4.6) or (abs(ldx) > 4.4 and abs(ldy) > 2.0)
                if is_vertex:
                    cv.px(x, y, rc("white", 6))
                elif w_val > 0.62:
                    cv.px(x, y, rc("white", 6) if bevel_light > 0 else rc("glass", 6))
                elif is_top_plane:
                    cv.px(x, y, rc("glass", 5) if bevel_light > 0 else rc("blue", 2))
                else:
                    cv.px(x, y, rc("navy", 1) if w_val < 0.35 else rc("blue", 3))
                continue

            # 2. Sleek 1px Crystalline Inner Hex Bevel (0.68 <= edge_f < 0.86) -> Sharp Hex Silhouette!
            if edge_f >= 0.68:
                if w_val > 0.65:
                    c = rc("white", 6) if bevel_light > 0.8 else (rc("teal", 5) if bevel_light > -0.2 else rc("glass", 5))
                elif w_val > 0.34:
                    c = rc("glass", 6 if is_top_plane else 5) if bevel_light > 0.2 else rc("blue", 4)
                else:
                    if is_top_plane:
                        c = rc("teal", 4) if bevel_light > 0.3 else rc("glass", 4)
                    else:
                        c = rc("glass", 4) if bevel_light > 0.5 else rc("blue", 2 if bevel_light < -0.5 else 3)
                cv.px(x, y, c)
                continue

            # 3. Wide Hexagonal Interior Window (edge_f < 0.68):
            #    Calm hexes remain TRANSPARENT (sharp hexagonal crystalline forcefield windows!).
            #    Active arcane_volley ripple hexes light up with faceted cyan/teal mana sheen!
            if w_val > 0.72:
                cv.px(x, y, rc("white", 6) if (abs(ldx + ldy) < 1.3) else (rc("teal", 5) if bevel_light > 0 else rc("glass", 5)))
            elif w_val > 0.50:
                if abs(ldx + ldy + 0.4) < 1.25:
                    cv.px(x, y, rc("glass", 6 if is_top_plane else 5))
                elif is_top_plane and edge_f > 0.52:
                    cv.px(x, y, rc("teal", 4))

        # Focal arcane_volley deflection star glint on impact frames f1..f3 (peaks on rep_frame=2!)
        if f in (1, 2, 3):
            strength = 3 if f == 2 else 2
            draw_sparkle(cv, int(imp_x), int(imp_y), strength, core=rc("white", 6), arm=rc("teal", 5))
            if f == 2:
                for ox, oy in ((-2, -2), (2, -2), (-2, 2), (2, 2)):
                    cv.px(int(imp_x) + ox, int(imp_y) + oy, rc("glass", 6))

        frames.append(cv)

    save_png_kit("bd-v4-barrier-hex", frames, rep_frame=2)


# ==============================================================================
# 4. `bd-v4-wraith-rune-trap` (2x2 = 32x32px, 12 frames, rep_frame=2)
#    monster_hunter `wraith_glyph` wraith-binding circle: 6 foreshortened glowing violet-magenta
#    Sign glyphs arranged in an elliptical ring over transparent walkable ground,
#    with crackling purple-pink energy arcs & sequential rune flashes!
# ==============================================================================


# monster_hunter wraith_glyph angular hourglass/hooked Sign glyph pixel offsets (foreshortened 5x4)
_YRDEN_GLYPH_MAIN: list[tuple[int, int, bool]] = [
    (-2, -2, False), (-1, -2, True), (0, -2, True), (1, -2, False),
    (0, -1, True), (-1, 0, True), (0, 0, True), (1, 0, False),
    (-2, 1, False), (-1, 1, True), (1, 1, True), (2, 1, False),
]


def _draw_yrden_arc(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    seed: int,
    intense: bool = True,
) -> None:
    """Draw a crackling jagged violet-magenta arcane arc between two wraith_glyph Sign glyphs."""
    mx = (x0 + x1) // 2 + ((hash2d(x0, y1, seed) % 5) - 2)
    my = (y0 + y1) // 2 + ((hash2d(y0, x1, seed + 7) % 3) - 1)
    q1x = (x0 + mx) // 2 + ((hash2d(x0, mx, seed + 13) % 3) - 1)
    q1y = (y0 + my) // 2 + ((hash2d(y0, my, seed + 19) % 3) - 1)
    q2x = (mx + x1) // 2 + ((hash2d(mx, x1, seed + 23) % 3) - 1)
    q2y = (my + y1) // 2 + ((hash2d(my, y1, seed + 29) % 3) - 1)

    pts = [(x0, y0), (q1x, q1y), (mx, my), (q2x, q2y), (x1, y1)]
    for seg_i in range(len(pts) - 1):
        ax, ay = pts[seg_i]
        bx, by = pts[seg_i + 1]
        steps = max(abs(bx - ax), abs(by - ay), 1)
        for s in range(steps + 1):
            px = int(round(ax + (bx - ax) * (s / steps)))
            py = int(round(ay + (by - ay) * (s / steps)))
            if 1 <= px < cv.w - 1 and 1 <= py < cv.h - 1:
                if intense:
                    c = rc("white", 6) if (s == steps // 2 and seg_i in (1, 2)) else rc("pink", 4 if (s % 2 == 0) else 3)
                else:
                    c = rc("pink", 2 if (s % 2 == 0) else 1)
                cv.px(px, py, c)
                cv.px_if_empty(px, py + 1, rc("ink", 1))


def build_yrden_trap() -> None:
    n_frames = 12
    cx, cy = 15.5, 16.5
    rx, ry = 11.4, 9.2
    frames: list[Canvas] = []

    # 6 foreshortened Sign glyph centers around the 3/4 ground ellipse
    glyph_centers: list[tuple[int, int]] = []
    for k in range(6):
        ang = -math.pi / 2.0 + k * (math.pi / 3.0)
        gx = int(round(cx + rx * math.cos(ang)))
        gy = int(round(cy + ry * math.sin(ang)))
        glyph_centers.append((gx, gy))

    for f in range(n_frames):
        cv = Canvas(32, 32)
        lead = (f // 2) % 6
        sub = f % 2
        prev_g = (lead - 1) % 6
        next_g = (lead + 1) % 6
        opp_g = (lead + 3) % 6

        # 1. Sparse Arcane Ground Tether Ticks along Ellipse (leaving >80% floor transparent!)
        for step_i in range(36):
            if step_i % 3 != 0:
                continue
            ang = 2.0 * math.pi * (step_i / 36.0)
            tx = int(round(cx + rx * math.cos(ang)))
            ty = int(round(cy + ry * math.sin(ang)))
            cv.px_if_empty(tx, ty, rc("pink", 1) if ((step_i + f) % 6 == 0) else rc("ink", 2))

        # 2. Crackling Purple-Pink Energy Arcs Jumping Glyph-to-Glyph
        p_prev = glyph_centers[prev_g]
        p_lead = glyph_centers[lead]
        p_next = glyph_centers[next_g]
        p_opp = glyph_centers[opp_g]
        p_opp_next = glyph_centers[(opp_g + 1) % 6]

        _draw_yrden_arc(cv, p_prev[0], p_prev[1], p_lead[0], p_lead[1], seed=300 + f * 11, intense=(sub == 0))
        _draw_yrden_arc(cv, p_lead[0], p_lead[1], p_next[0], p_next[1], seed=400 + f * 13, intense=True)
        _draw_yrden_arc(cv, p_opp[0], p_opp[1], p_opp_next[0], p_opp_next[1], seed=500 + f * 17, intense=False)

        # Occasional snapping cross-ring arc discharge without cluttering walkable center
        if sub == 0:
            c_mid_x = int(round((p_lead[0] * 2 + p_opp[0]) / 3.0))
            c_mid_y = int(round((p_lead[1] * 2 + p_opp[1]) / 3.0))
            _draw_yrden_arc(cv, p_lead[0], p_lead[1], c_mid_x, c_mid_y, seed=600 + f * 19, intense=False)

        # 3. Six Foreshortened Glowing Violet-Magenta wraith_glyph Sign Glyphs
        for k, (gx, gy) in enumerate(glyph_centers):
            if k == lead:
                tier = 3  # Peak flash
            elif k in (prev_g, next_g) or (k == opp_g and sub == 0):
                tier = 2  # Active surge
            else:
                tier = 1  # Smoldering violet rune

            # Dark 1px violet scorch aura underneath glyph strokes for floor contrast
            for ox, oy, _ in _YRDEN_GLYPH_MAIN:
                mx = -ox if (k % 2 == 1) else ox
                for ax, ay in ((0, 1), (-1, 0), (1, 0)):
                    cv.px_if_empty(gx + mx + ax, gy + oy + ay, rc("ink", 1 if tier >= 2 else 0))

            # Crisp violet-magenta Sign strokes + white-pink core
            for ox, oy, is_core in _YRDEN_GLYPH_MAIN:
                mx = -ox if (k % 2 == 1) else ox
                px, py = gx + mx, gy + oy
                if tier == 3:
                    c = rc("white", 6) if (is_core and abs(ox) <= 1 and abs(oy) <= 1) else rc("pink", 5 if is_core else 4)
                elif tier == 2:
                    c = rc("pink", 5 if (ox == 0 and oy == 0) else (4 if is_core else 3))
                else:
                    c = rc("pink", 3 if is_core else 1)
                cv.px(px, py, c)

            # Rising wraith-binding violet sparks above active Sign glyphs
            if tier == 3:
                cv.px(gx, gy - 4 - sub, rc("pink", 5))
                cv.px(gx + (1 if sub == 0 else -1), gy - 6, rc("pink", 3))
            elif tier == 2:
                cv.px(gx + (1 if k < 3 else -1), gy - 4, rc("pink", 3 if sub == 0 else 2))

        frames.append(cv)

    save_png_kit("bd-v4-wraith-rune-trap", frames, rep_frame=2)


# ==============================================================================
# 5. `bd-v4-trap-spikes` (2x2 = 32x32px, 12 frames, rep_frame=5)
#    Heavy 3/4 beveled riveted iron floor plate (`steel[0..5]`, `kuro[1..4]`,
#    corner bolts, weathered rust `cha[2]`) pierced by a 3x3 grid of 9 dark
#    spike sockets (`kuro[0]`):
#      f0..f1 dormant, f2 metallic warning glint, f3 spike tips emerge,
#      f4..f7 razor-sharp 3-tone steel spikes thrust high upward (rep_frame=5!),
#      f8..f9 retracting half-way, f10..f11 recessed!
# ==============================================================================


def _sculpt_spike_plate_base() -> tuple[Canvas, list[tuple[int, int]]]:
    """Build deterministic 3/4 beveled riveted iron floor plate with 3x3 dark sockets."""
    base = Canvas(32, 32)

    # Ground contact shadow beneath front & right edge of iron slab
    base.hline(3, 29, 30, rc("kuro", 0))
    base.vline(30, 8, 29, rc("pavement", 0))

    # Front vertical cast-iron thickness riser (y=28..29, x=2..29)
    for x in range(2, 30):
        if x in (2, 29):
            base.px(x, 28, rc("steel", 0))
            base.px(x, 29, rc("kuro", 0))
        else:
            seam = x in (11, 20)
            rust = x in (6, 7, 23)
            base.px(x, 28, rc("cha", 1) if rust else rc("steel", 1 if seam else 2))
            base.px(x, 29, rc("kuro", 0) if not seam else rc("steel", 0))

    # Top horizontal 3/4 iron plate (x=2..29, y=6..27) -> 28x22px leaving y=0..5 headroom for top spikes!
    for y in range(6, 28):
        for x in range(2, 30):
            # Material-native dark iron outer contour
            if y == 6:
                base.px(x, y, rc("steel", 1 if 3 <= x <= 28 else 0))
                continue
            if x in (2, 29):
                base.px(x, y, rc("steel", 0))
                continue
            # Sunlit top & left chamfer bevels
            if y == 7:
                base.px(x, y, rc("steel", 5 if x < 24 else 4))
                continue
            if x == 3:
                base.px(x, y, rc("steel", 5 if y < 22 else 4))
                continue
            # Shaded right bevel & crisp front lip catchlight before riser drop
            if x == 28:
                base.px(x, y, rc("steel", 1))
                continue
            if y == 27:
                base.px(x, y, rc("steel", 4 if x < 22 else 3))
                continue

            # Brushed cast-iron interior + recessed 3x3 panel grooves + subtle rust
            h = hash2d(x, y, 701)
            in_groove = (x in (11, 20)) or (y in (14, 20))
            if in_groove:
                base.px(x, y, rc("kuro", 2))
            elif (h % 23) == 0:
                base.px(x, y, rc("cha", 2))
            elif (h % 19) == 1:
                base.px(x, y, rc("cha", 1))
            else:
                tone = 3 if (x + y < 34 and (h & 3) != 0) else 2
                if (h & 11) == 0:
                    tone += 1
                base.px(x, y, rc("steel" if (h & 1) else "kuro", tone + (1 if (h & 1) == 0 else 0)))

    # Four heavy beveled corner bolts/rivets
    for bx, by in ((4, 8), (25, 8), (4, 24), (25, 24)):
        base.px(bx, by, rc("steel", 5))
        base.px(bx + 1, by, rc("steel", 3))
        base.px(bx, by + 1, rc("steel", 2))
        base.px(bx + 1, by + 1, rc("kuro", 1))

    # 3x3 symmetrically spaced spike sockets: x_left in (6, 14, 22) (each 4px wide), y_mid in (10, 17, 24)
    sockets: list[tuple[int, int]] = []
    for sy in (10, 17, 24):
        for sx0 in (6, 14, 22):
            sockets.append((sx0, sy))
            # Recessed beveled iron socket collar + deep dark hole `kuro[0]`
            base.hline(sx0, sx0 + 3, sy - 2, rc("kuro", 1))
            base.hline(sx0, sx0 + 3, sy + 1, rc("steel", 4))
            base.vline(sx0 - 1, sy - 1, sy, rc("kuro", 2))
            base.vline(sx0 + 4, sy - 1, sy, rc("steel", 1))
            base.rect(sx0, sy - 1, sx0 + 3, sy, rc("kuro", 0))
            if (sx0 + sy) % 2 == 0:
                base.px(sx0 + 3, sy + 1, rc("cha", 2))

    return base, sockets


def _draw_steel_spike(cv: Canvas, sx0: int, sy: int, height: int, gleam: bool) -> None:
    """Sculpt a razor-sharp 3-tone conical steel spike rising `height` px from socket `(sx0..sx0+3, sy)`
    with crisp 4px -> 3px -> 2px -> 1px triangular taper so all 9 spikes read individually!
    """
    if height <= 0:
        return
    base_y = sy
    # Crisp dark collar shadow around socket base
    cv.hline(sx0, sx0 + 3, base_y + 1, rc("kuro", 1))

    for dy in range(height):
        y = base_y - dy
        if dy == height - 1:
            # 1px razor-sharp needle tip + dark side separation so front/back spikes never merge!
            cv.px(sx0 + 1, y, rc("white", 6) if (gleam or height >= 6) else rc("steel", 6))
            if y >= 6:
                cv.px(sx0 + 2, y, rc("kuro", 1))
        elif dy >= height - 3 and height >= 5:
            # Upper 2px blade taper (bright sunlit left edge + shaded right steel edge)
            cv.px(sx0 + 1, y, rc("white", 6) if (gleam and dy == height - 2) else rc("steel", 6))
            cv.px(sx0 + 2, y, rc("steel", 2))
            if y >= 6:
                cv.px(sx0, y, rc("kuro", 2))
                cv.px(sx0 + 3, y, rc("kuro", 1))
        elif dy >= 2:
            # Mid 3px pyramidal shaft (sunlit left, bright center ridge, dark right contour)
            cv.px(sx0, y, rc("steel", 5))
            cv.px(sx0 + 1, y, rc("steel", 6 if gleam else 5))
            cv.px(sx0 + 2, y, rc("steel", 3))
            cv.px(sx0 + 3, y, rc("steel", 0))
        else:
            # Broad 4px lower steel spike base seated inside the socket
            cv.px(sx0, y, rc("steel", 4))
            cv.px(sx0 + 1, y, rc("steel", 5))
            cv.px(sx0 + 2, y, rc("steel", 3))
            cv.px(sx0 + 3, y, rc("kuro", 0))


def build_trap_spikes() -> None:
    n_frames = 12
    plate_base, sockets = _sculpt_spike_plate_base()
    frames: list[Canvas] = []

    for f in range(n_frames):
        cv = plate_base.clone()

        for idx_s, (sx0, sy) in enumerate(sockets):
            if f == 0:
                continue
            elif f == 1:
                cv.px(sx0 + 1, sy, rc("steel", 1))
            elif f == 2:
                # Metallic warning glint flashing inside all 9 dark sockets!
                cv.px(sx0 + 1, sy - 1, rc("white", 6))
                cv.px(sx0 + 2, sy - 1, rc("steel", 5))
                cv.px(sx0 + 1, sy, rc("steel", 5))
                cv.px(sx0 + 2, sy, rc("steel", 3))
            elif f == 3:
                # Spike tips burst upward (4px)
                _draw_steel_spike(cv, sx0, sy, height=4, gleam=True)
            elif f in (4, 5, 6, 7):
                # Full extended razor-sharp 3-tone steel spikes (f4=7px thrust peak, f5..f7=6px locked; rep_frame=5!)
                # 6px height in 7px row spacing leaves a crisp 1px dark iron separation so all 9 spikes pop!
                h_ext = 7 if f == 4 else 6
                gleam = (
                    (f == 4 and idx_s % 2 == 0)
                    or (f == 5 and idx_s in (0, 2, 4, 6, 8))
                    or (f == 6 and idx_s in (1, 3, 5, 7))
                    or (f == 7 and idx_s in (0, 4, 8))
                )
                _draw_steel_spike(cv, sx0, sy, height=h_ext, gleam=gleam)
            elif f == 8:
                _draw_steel_spike(cv, sx0, sy, height=4, gleam=False)
            elif f == 9:
                _draw_steel_spike(cv, sx0, sy, height=2, gleam=False)
            elif f == 10:
                cv.px(sx0 + 1, sy, rc("steel", 3))
                cv.px(sx0 + 2, sy, rc("steel", 2))

        frames.append(cv)

    save_png_kit("bd-v4-trap-spikes", frames, rep_frame=5)


# ==============================================================================
# 6. `bd-v4-trap-flamethrower` (1x2 = 16x32px, 12 frames, rep_frame=5)
#    Carved stone dragon/gargoyle pillar (`fill_ashlar` in `stone`/`ibushi`,
#    horned dragon snout facing forward/down at `y=11..18`):
#      f0..f2 throat embers glow orange,
#      f3..f8 blasts a fierce billowing jet of fire down to `y=30` (rep_frame=5!),
#      f9..f11 puffing residual smoke & embers!
# ==============================================================================


def _sculpt_dragon_pillar_base() -> Canvas:
    """Sculpt static 16x32 3/4 horned stone dragon/gargoyle turret & ashlar pedestal."""
    cv = Canvas(16, 32)

    # Ground contact shadow
    cv.hline(2, 14, 30, rc("ink", 0))
    cv.px(1, 30, rc("pavement", 1))

    # Lower stepped plinth (x=1..14, y=25..29) + ashlar shaft (x=2..13, y=17..25)
    fill_ashlar(cv, 2, 17, 13, 25, ramp="ibushi", base=3, course_h=4, block_w=5, seed=811, contour=True)
    fill_stone_top(cv, 1, 25, 14, 26, ramp="stone", base=5, slab_w=5, slab_h=2, seed=823)
    fill_ashlar(cv, 1, 27, 14, 29, ramp="stone", base=3, course_h=3, block_w=5, seed=829, contour=False)
    cv.hline(1, 14, 29, rc("ibushi", 0))
    cv.vline(1, 25, 29, rc("ibushi", 0))
    cv.vline(14, 25, 29, rc("ibushi", 0))
    # Soot darkening down center front of pedestal from repeated fire blasts
    for y in range(19, 29):
        cv.px(7, y, rc("kuro", 1 if y < 25 else 2))
        cv.px(8, y, rc("kuro", 1 if y < 25 else 2))

    # Upper 3/4 Stone Capstone Cornice behind Dragon Crest (x=3..12, y=2..5)
    fill_stone_top(cv, 3, 2, 12, 5, ramp="stone", base=5, slab_w=4, slab_h=2, seed=839)
    scatter_moss(cv, 3, 2, 6, 4, density=3, seed=853)

    # Fierce Swept-Back Curved Dragon Horns (Left x=0..4, Right x=11..15, y=3..9)
    horn_l = [
        (1, 3), (2, 3),
        (0, 4), (1, 4), (2, 4),
        (1, 5), (2, 5), (3, 5),
        (2, 6), (3, 6), (4, 6),
        (3, 7), (4, 7),
    ]
    for hx, hy in horn_l:
        rx = 15 - hx
        is_edge = hx == 0 or hy == 3
        cv.px(hx, hy, rc("ibushi", 1) if is_edge else rc("stone", 6 if hy <= 5 else 4))
        cv.px(rx, hy, rc("ibushi", 0) if (rx == 15 or hy == 3) else rc("ibushi", 4 if hy <= 5 else 2))

    # Tapered 3/4 Carved Dragon Skull, Angled Cheekbones & Projecting Snout (y=6..18)
    row_spans = {
        6: (3, 12),
        7: (2, 13),
        8: (2, 13),
        9: (2, 13),
        10: (3, 12),
        11: (3, 12),
        12: (4, 11),
        13: (4, 11),
        14: (3, 12),
    }
    for y, (xa, xb) in row_spans.items():
        for x in range(xa, xb + 1):
            if x in (xa, xb):
                cv.px(x, y, rc("ibushi", 0))
            elif x in (7, 8):
                # Sculpted dorsal snout crest scales
                scale_ridge = (y % 2 == 0)
                cv.px(x, y, rc("stone", 6 if (x == 7 and scale_ridge) else (5 if x == 7 else 4)))
            elif x < 7:
                cv.px(x, y, rc("stone", 5 if y <= 11 else 4))
            else:
                cv.px(x, y, rc("ibushi", 4 if y <= 8 else (3 if y <= 11 else 2)))

    # Fierce Diagonal Slit Dragon Eyes & Heavy Brow Overhang (y=8..10)
    cv.hline(3, 6, 8, rc("stone", 6))
    cv.hline(9, 12, 8, rc("ibushi", 4))
    cv.px(4, 9, rc("kuro", 0))
    cv.px(5, 9, rc("ibushi", 1))
    cv.px(10, 9, rc("ibushi", 1))
    cv.px(11, 9, rc("kuro", 0))
    cv.px(5, 10, rc("red", 3))
    cv.px(6, 10, rc("kuro", 0))
    cv.px(9, 10, rc("kuro", 0))
    cv.px(10, 10, rc("red", 3))

    # Flared Dragon Nostrils (y=13) & Scalloped Upper Snout Lip (y=14)
    cv.px(5, 13, rc("kuro", 0))
    cv.px(10, 13, rc("kuro", 0))
    cv.hline(4, 11, 14, rc("stone", 4))
    cv.px(9, 14, rc("ibushi", 3))
    cv.px(10, 14, rc("ibushi", 2))
    cv.px(11, 14, rc("ibushi", 2))

    # Wide Recessed Fanged Maw & Carved Lower Jaw Collar (y=15..18)
    cv.rect(4, 15, 11, 17, rc("kuro", 0))
    cv.vline(3, 15, 17, rc("ibushi", 1))
    cv.vline(12, 15, 17, rc("ibushi", 0))
    cv.hline(4, 11, 18, rc("ibushi", 1))
    # Sharp stone fangs (outer long canines + inner incisors)
    cv.px(4, 15, rc("cream", 6))
    cv.px(4, 16, rc("cream", 4))
    cv.px(6, 15, rc("cream", 5))
    cv.px(9, 15, rc("cream", 5))
    cv.px(11, 15, rc("cream", 5))
    cv.px(11, 16, rc("cream", 3))

    return cv


def _draw_dragon_fire_jet(cv: Canvas, f: int) -> None:
    """Sculpt roaring billowing fire jet blasting out of dragon maw `(y=15)` down to `y=30`."""
    phase = 2.0 * math.pi * (f / 12.0)
    # Reach & width envelope across active blast frames f3..f8 (rep_frame=5 is peak!)
    end_y = 26 if f == 3 else (28 if f == 8 else 30)
    power = 0.82 if f in (3, 8) else 1.0

    # Warm orange fire bounce-light on dragon fangs, cheeks & eyebrows
    for fx in (4, 6, 9, 11):
        cv.px(fx, 15, rc("yellow", 5 if fx in (6, 9) else 4))
    cv.px(3, 14, rc("orange", 4))
    cv.px(12, 14, rc("orange", 3))
    cv.px(5, 10, rc("yellow", 5))
    cv.px(10, 10, rc("yellow", 5))

    for y in range(15, end_y + 1):
        t = (y - 15) / max(1.0, 30 - 15)  # 0.0 at throat nozzle -> 1.0 at ground splash y=30
        sway = math.sin(phase * 2.0 - t * 4.2) * (0.85 * t + 0.15)
        cx = 7.5 + sway

        # Narrow pressurized nozzle lance widening into churning ground-splash plume at y=24..30
        splash = 1.38 if y >= 26 else (1.15 if y >= 23 else 1.0)
        lobe = 0.35 * math.sin(phase * 3.0 + y * 0.85)
        half_w = (2.1 + 3.4 * (t ** 0.85)) * power * splash + lobe

        x0 = max(1, int(math.floor(cx - half_w - 0.5)))
        x1 = min(14, int(math.ceil(cx + half_w + 0.5)))
        for x in range(x0, x1 + 1):
            dist = abs(x - cx)
            if dist > half_w + 0.25:
                continue
            ratio = dist / max(0.6, half_w)
            if ratio < 0.28 and t < 0.62:
                c = rc("white", 6)
            elif ratio < 0.50 and t < 0.85:
                c = rc("yellow", 5)
            elif ratio < 0.72:
                c = rc("orange", 5 if t < 0.55 else 4)
            elif ratio < 0.90:
                c = rc("red", 4 if t < 0.7 else 3)
            else:
                c = rc("maple", 2 if (x + y + f) % 2 == 0 else 1)
            cv.px(x, y, c)

    # Flying hot sparks & embers ejected around the roaring fire plume
    spark_offsets = [
        (2, 22), (13, 21), (1, 27), (14, 26), (3, 29), (12, 29),
    ]
    for si, (sx, sy) in enumerate(spark_offsets):
        if (si + f) % 2 == 0 and sy <= end_y + 1:
            dx_j = ((f + si) % 2) * (-1 if sx < 8 else 1)
            px = max(0, min(15, sx + dx_j))
            cv.px(px, sy, rc("yellow", 5) if si < 2 else rc("orange", 4))


def build_trap_flamethrower() -> None:
    n_frames = 12
    pillar_base = _sculpt_dragon_pillar_base()
    frames: list[Canvas] = []

    for f in range(n_frames):
        cv = pillar_base.clone()

        if f == 0:
            # Dormant pilot coals deep inside dragon throat
            cv.px(7, 16, rc("red", 3))
            cv.px(8, 16, rc("red", 2))
            cv.px(7, 17, rc("orange", 2))
        elif f == 1:
            # Building orange throat glow + angry red-orange eyes
            cv.px(5, 10, rc("orange", 3))
            cv.px(10, 10, rc("orange", 3))
            cv.rect(6, 16, 9, 17, rc("red", 3))
            cv.px(7, 16, rc("orange", 4))
            cv.px(8, 16, rc("orange", 4))
        elif f == 2:
            # Imminent ignition: bright white-orange maw flash & first tongue of flame
            cv.px(5, 10, rc("orange", 5))
            cv.px(10, 10, rc("orange", 5))
            cv.rect(5, 15, 10, 17, rc("orange", 4))
            cv.px(7, 16, rc("white", 6))
            cv.px(8, 16, rc("yellow", 5))
            cv.hline(6, 9, 18, rc("red", 4))
            cv.px(7, 18, rc("orange", 5))
            cv.px(8, 19, rc("red", 3))
        elif 3 <= f <= 8:
            # Fierce billowing fire jet blasting down to y=30 (rep_frame=5!)
            _draw_dragon_fire_jet(cv, f)
        else:
            # f9..f11: Puffing residual smoke clouds & cooling throat embers
            step = f - 9  # 0, 1, 2
            cv.px(5, 10, rc("red", 3 - step))
            cv.px(10, 10, rc("red", 3 - step))
            # Cooling coals in throat
            cv.px(7, 16, rc("orange", 4 - step))
            cv.px(8, 16, rc("red", 4 - step))
            if step == 0:
                cv.px(6, 17, rc("red", 3))
                cv.px(9, 17, rc("red", 2))

            # Rising/drifting warm soot smoke puffs + residual floating ember dots
            puffs = [
                (6 - step, 18 - step * 3, 2),
                (9 + step, 17 - step * 3, 2),
                (7, 14 - step * 3, 1 + (1 if step == 1 else 0)),
            ]
            for px_c, py_c, pr in puffs:
                for dy in range(-pr, pr + 1):
                    for dx in range(-pr, pr + 1):
                        if dx * dx + dy * dy <= pr * pr + 1:
                            sx, sy = px_c + dx, py_c + dy
                            if 1 <= sx <= 14 and 1 <= sy <= 24:
                                shade = 5 if (dx + dy < 0 and step < 2) else (4 - step)
                                cv.px(sx, sy, rc("ibushi", max(2, shade)))
            # Residual cooling spark motes
            if step < 2:
                cv.px(5 - step, 20 - step * 2, rc("orange", 4 - step))
                cv.px(10 + step, 19 - step * 2, rc("red", 4 - step))

        frames.append(cv)

    save_png_kit("bd-v4-trap-flamethrower", frames, rep_frame=5)


# ==============================================================================
# 7. `bd-v4-lightning-pillar` (1x3 = 16x48px, 12 frames, rep_frame=2)
#    Stepped stone plinth & fluted stone/copper-coil arcane conductor spire
#    (100% static lower post `y=26..47`), crowned with a faceted sapphire
#    capacitor orb (`y=5..13`) discharging jagged branching lightning arcs
#    (`glass[5..6]`/`white[6]`/`blue[4]`) down around the upper shaft!
# ==============================================================================


def _draw_copper_coil(cv: Canvas, x0: int, x1: int, y_top: int) -> None:
    """Sculpt a 2px-tall burnished 3/4 copper inductor band around the stone column."""
    for dy in range(2):
        y = y_top + dy
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                cv.px(x, y, rc("cha", 0))
            elif x <= x0 + 2:
                cv.px(x, y, rc("yellow", 4) if (dy == 0 and x == x0 + 2) else rc("cha", 6))
            elif x <= (x0 + x1) // 2 + 1:
                cv.px(x, y, rc("cha", 5 if dy == 0 else 4))
            else:
                cv.px(x, y, rc("cha", 2 if dy == 0 else 1))


def _sculpt_lightning_pillar_base() -> Canvas:
    """Sculpt static 16x48 stepped stone plinth, fluted copper-wound shaft & prongs (`y=26..47` static)."""
    cv = Canvas(16, 48)

    # Ground contact shadow (y=46..47)
    cv.hline(2, 14, 46, rc("ink", 0))
    cv.hline(3, 13, 47, rc("pavement", 0))

    # Tier 1 Stepped Stone Plinth (x=1..14, y=41..45)
    fill_stone_top(cv, 1, 41, 14, 42, ramp="stone", base=5, slab_w=5, slab_h=2, seed=907)
    fill_ashlar(cv, 1, 43, 14, 45, ramp="stone", base=3, course_h=3, block_w=5, seed=911, contour=False)
    cv.hline(1, 14, 45, rc("ibushi", 0))
    cv.vline(1, 41, 45, rc("ibushi", 0))
    cv.vline(14, 41, 45, rc("ibushi", 0))

    # Tier 2 Stepped Stone Collar (x=2..13, y=36..40) with bronze grounding plaque
    fill_stone_top(cv, 2, 36, 13, 37, ramp="stone", base=5, slab_w=4, slab_h=2, seed=919)
    fill_ashlar(cv, 2, 38, 13, 40, ramp="ibushi", base=3, course_h=3, block_w=5, seed=929, contour=False)
    cv.vline(2, 36, 40, rc("ibushi", 0))
    cv.vline(13, 36, 40, rc("ibushi", 0))
    cv.hline(2, 13, 40, rc("ibushi", 1))
    # Recessed bronze grounding emblem + static sapphire pip at (7..8, 39)
    cv.rect(6, 38, 9, 39, rc("cha", 3))
    cv.px(6, 38, rc("cha", 5))
    cv.px(7, 39, rc("glass", 5))
    cv.px(8, 39, rc("blue", 3))

    # Fluted Stone Column Shaft (x=4..11, y=15..35)
    for y in range(15, 36):
        cv.px(4, y, rc("ibushi", 0))
        cv.px(5, y, rc("stone", 6 if (y % 6 != 0) else 4))
        cv.px(6, y, rc("stone", 5))
        cv.px(7, y, rc("ibushi", 2))
        cv.px(8, y, rc("stone", 4 if (y % 6 != 0) else 3))
        cv.px(9, y, rc("ibushi", 3))
        cv.px(10, y, rc("ibushi", 1))
        cv.px(11, y, rc("ibushi", 0))

    # Three Burnished Copper Inductor Coils (y=20..21 upper target, y=27..28 & y=32..33 static lower)
    _draw_copper_coil(cv, 3, 12, 20)
    _draw_copper_coil(cv, 3, 12, 27)
    _draw_copper_coil(cv, 3, 12, 32)

    # Flared Steel Capacitor Cradle (x=3..12, y=13..15) & Curved Conductor Prongs (y=7..13)
    for x in range(3, 13):
        cv.px(x, 14, rc("steel", 0 if x in (3, 12) else (5 if x < 7 else (3 if x < 10 else 1))))
        cv.px(x, 15, rc("steel", 1 if x in (3, 12) else (3 if x < 8 else 2)))
    # Left & right curved lightning prongs cradling the sapphire orb
    for py, lx in ((13, 3), (12, 2), (11, 2), (10, 2), (9, 2), (8, 3), (7, 3)):
        rx = 15 - lx
        cv.px(lx, py, rc("steel", 5 if py <= 10 else 4))
        cv.px(lx - 1, py, rc("steel", 1) if lx > 2 else TRANSPARENT)
        cv.px(rx, py, rc("steel", 3 if py <= 9 else 2))
        if rx < 14:
            cv.px(rx + 1, py, rc("steel", 0))

    # Bronze/Steel Lightning-Rod Crown Finial (x=7..8, y=2..4)
    cv.px(7, 2, rc("steel", 6))
    cv.px(7, 3, rc("cha", 6))
    cv.px(8, 3, rc("cha", 3))
    cv.px(7, 4, rc("steel", 5))
    cv.px(8, 4, rc("steel", 2))

    return cv


def _paint_sapphire_orb(cv: Canvas, pulse: float) -> None:
    """Sculpt faceted sapphire capacitor orb at `(x=4..11, y=5..13)` (`r=4.2` centered at `(7.5, 9.0)`)."""
    for y in range(5, 14):
        for x in range(4, 12):
            dx = (x - 7.5) / 3.9
            dy = (y - 9.0) / 4.3
            d = dx * dx + dy * dy
            if d > 1.05:
                continue
            if d > 0.74:
                # Material-native sapphire dark contour (brighter top-left, navy[0] bottom-right)
                cv.px(x, y, rc("blue", 2) if (dx + dy < -0.3) else rc("navy", 0 if dx + dy > 0.4 else 1))
                continue
            # Faceted crystalline interior
            facet = -(dx * 0.7 + dy * 0.7) + 0.25 * pulse
            if (x in (6, 7) and y in (7, 8)) or (d < 0.22 and pulse > 0.3):
                cv.px(x, y, rc("white", 6))
            elif facet > 0.35 or d < 0.28:
                cv.px(x, y, rc("glass", 6 if pulse > 0.0 else 5))
            elif facet > -0.05:
                cv.px(x, y, rc("blue", 4) if ((x + y) % 2 == 0) else rc("glass", 4))
            elif facet > -0.45:
                cv.px(x, y, rc("blue", 3))
            else:
                cv.px(x, y, rc("blue", 1))


def _draw_bolt_path(cv: Canvas, waypoints: list[tuple[int, int]], hot: bool = True) -> None:
    """Draw a crisp 1px jagged lightning bolt strictly confined to `y <= 25` (`y=26..47` stays static!)."""
    for i in range(len(waypoints) - 1):
        x0, y0 = waypoints[i]
        x1, y1 = waypoints[i + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            px = int(round(x0 + (x1 - x0) * (s / steps)))
            py = int(round(y0 + (y1 - y0) * (s / steps)))
            if 0 <= px < 16 and 1 <= py <= 25:
                if hot:
                    cv.px(px, py, rc("white", 6) if (s % 2 == 0 or i == 0) else rc("glass", 6))
                    # 1px ionized cyan/sapphire corona on empty neighbors (strictly y <= 25!)
                    if s == steps // 2:
                        for ox in (-1, 1):
                            if 0 <= px + ox < 16:
                                cv.px_if_empty(px + ox, py, rc("blue", 4) if ox > 0 else rc("glass", 5))
                else:
                    cv.px(px, py, rc("glass", 5) if (s % 2 == 0) else rc("blue", 4))


# 12 curated branching lightning bolt schedules (all strictly within y=1..25!)
# Frame 2 (rep_frame=2) features dramatic symmetric twin forked bolts grounding into the y=20..21 coil!
_PILLAR_ARCS: list[list[tuple[list[tuple[int, int]], bool]]] = [
    [([(6, 7), (2, 9), (4, 13), (1, 17), (4, 21)], True), ([(10, 8), (13, 11), (11, 15)], False)],
    [([(7, 3), (4, 5), (1, 10), (3, 15), (2, 19), (5, 21)], True), ([(11, 9), (14, 13), (12, 18)], True)],
    [  # f2 = rep_frame=2!
        ([(7, 3), (3, 6), (1, 11), (4, 15), (1, 19), (4, 21)], True),
        ([(10, 7), (14, 10), (12, 14), (15, 18), (11, 21)], True),
        ([(4, 15), (7, 17), (6, 20)], False),
    ],
    [([(10, 6), (14, 9), (11, 13), (14, 17), (11, 21)], True), ([(5, 9), (1, 12), (3, 16)], False)],
    [([(7, 2), (9, 1), (12, 5), (14, 11), (12, 16), (13, 21)], True), ([(5, 8), (2, 11), (4, 16), (3, 20)], True)],
    [([(5, 7), (1, 10), (3, 14), (0, 18), (4, 21)], True), ([(8, 12), (7, 16), (9, 20)], True)],
    [([(7, 2), (5, 1), (2, 6), (1, 12), (4, 17), (3, 21)], True), ([(10, 8), (14, 11), (12, 16), (11, 20)], False)],
    [([(10, 7), (15, 10), (12, 14), (14, 19), (11, 21)], True), ([(6, 11), (3, 15), (5, 20)], True)],
    [([(6, 6), (2, 8), (3, 13), (1, 17), (5, 21)], True), ([(9, 6), (13, 8), (14, 14), (11, 20)], True)],
    [([(7, 3), (11, 5), (14, 9), (12, 15), (14, 19), (10, 21)], True), ([(4, 9), (1, 13), (3, 18)], False)],
    [([(5, 8), (1, 11), (4, 15), (2, 19), (6, 21)], True), ([(10, 9), (13, 13), (11, 17), (12, 21)], True)],
    [([(7, 2), (8, 1), (4, 5), (2, 10), (4, 15)], True), ([(10, 7), (14, 10), (12, 15), (11, 20)], True)],
]


def build_lightning_pillar() -> None:
    n_frames = 12
    pillar_base = _sculpt_lightning_pillar_base()
    frames: list[Canvas] = []

    for f in range(n_frames):
        cv = pillar_base.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        pulse = math.sin(phase + 0.5)

        # 1. Animated Sapphire Capacitor Orb (y=5..13)
        _paint_sapphire_orb(cv, pulse)

        # 2. Crown finial ionization glow (y=1..2)
        if f % 2 == 0:
            cv.px(7, 1, rc("white", 6) if f in (2, 6, 10) else rc("glass", 6))
            cv.px(8, 2, rc("glass", 5))
        else:
            cv.px(7, 2, rc("white", 6))

        # 3. Jagged Branching Lightning Arcs Discharging to Prongs & Upper Copper Coil (y <= 25 ONLY!)
        for path, is_hot in _PILLAR_ARCS[f]:
            _draw_bolt_path(cv, path, hot=is_hot)
            # Crisp grounding spark where bolt strikes the upper copper coil (y=20..21)
            end_x, end_y = path[-1]
            if 19 <= end_y <= 22 and 3 <= end_x <= 12:
                cv.px(end_x, 20, rc("white", 6))
                cv.px(max(3, min(12, end_x + (1 if end_x < 8 else -1))), 21, rc("glass", 6))

        # Extra orbiting electric sparks in upper air gap (y=3..24)
        sx = 1 if (f % 2 == 0) else 14
        sy = 6 + ((f * 3) % 14)
        cv.px(sx, sy, rc("glass", 6) if (f % 3 == 0) else rc("blue", 4))

        frames.append(cv)

    save_png_kit("bd-v4-lightning-pillar", frames, rep_frame=2)


# ==============================================================================
# Entrypoint
# ==============================================================================


def build_all() -> None:
    build_portal_witcher()
    build_magic_circle_gold()
    build_barrier_hex()
    build_yrden_trap()
    build_trap_spikes()
    build_trap_flamethrower()
    build_lightning_pillar()


if __name__ == "__main__":
    build_all()
