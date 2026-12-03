#!/usr/bin/env python3
"""Worker W11 — `beodeul-ogv2-v4` Pack G (elven_journey Ruins, Ambush & Café Props).

Sprites:
1. `bd-v4-golem-remnant`          (2x2 = 32x32px, 12f, land)
2. `bd-v4-dragon-horn-skull`      (3x2 = 48x32px,  1f, land)
3. `bd-v4-carriage-wreck`         (3x2 = 48x32px,  1f, land)
4. `bd-v4-sweet-tea-table`        (2x2 = 32x32px,  8f, land)
5. `bd-v4-exam-birdcage-pedestal` (2x2 = 32x32px, 12f, land)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

WORKERS_DIR = Path(__file__).resolve().parent
if str(WORKERS_DIR) not in sys.path:
    sys.path.insert(0, str(WORKERS_DIR))

from ogv2_craft import (  # noqa: E402
    TRANSPARENT,
    Canvas,
    draw_foliage_cluster,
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
# 1. bd-v4-golem-remnant (2x2 = 32x32px, 12 frames, land)
# ==============================================================================


def _sculpt_stone_poly(
    cv: Canvas,
    pts: list[tuple[float, float]],
    *,
    ramp: str = "stone",
    top_y: int = 10,
    left_x: int = 12,
    seed: int = 19,
) -> None:
    """Fill a 3/4 faceted stone block polygon with directional sunlit top/left planes."""
    tmp = Canvas(cv.w, cv.h)
    tmp.poly(pts, rc(ramp, 3))
    for y in range(cv.h):
        for x in range(cv.w):
            if tmp.get(x, y)[3] == 0:
                continue
            is_edge = any(
                tmp.get(x + dx, y + dy)[3] == 0
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge:
                # Sunlit upper-left edges get softer darkstone; under/right edges get deepest stone[0]
                if y <= top_y and x <= left_x + 4:
                    cv.px(x, y, rc(ramp, 1))
                else:
                    cv.px(x, y, rc(ramp, 0))
                continue
            h = hash2d(x, y, seed)
            if y <= top_y:
                idx = 5 + (1 if (h % 3 == 0 and x <= left_x + 5) else 0)
                if y == top_y:
                    idx = 6
            elif x <= left_x:
                idx = 4 + (1 if (h % 5 == 0) else 0) - (1 if (h % 7 == 0) else 0)
            else:
                idx = 2 + (1 if (h % 4 == 0) else 0) - (1 if (x > left_x + 6 and h % 3 == 0) else 0)
            cv.px(x, y, rc(ramp, idx))


def build_golem_remnant() -> None:
    """Half-sunken ancient stone golem bust with moss/vines & 12f flickering cyan mana core."""
    w, h, n_frames = 32, 32, 12
    base = Canvas(w, h)

    # 1. Grounded contact shadow & half-buried forest earth/rubble mound
    draw_ground_shadow(base, 15.5, 26.5, 14.2, 4.8, outer=rc("pavement", 1), inner=rc("ink", 0))
    for y in range(22, 30):
        for x in range(3, 29):
            d = ((x - 15.0) / 13.0) ** 2 + ((y - 26.2) / 4.2) ** 2
            if d <= 1.0:
                hh = hash2d(x, y, 301)
                if d > 0.80:
                    base.px(x, y, rc("soil", 0 if y >= 27 else 1))
                else:
                    s_idx = 2 + (hh % 3) - (1 if x > 18 else 0)
                    base.px(x, y, rc("soil", s_idx))

    # Small buried rubble stones around torso base
    for rx0, ry0, rw, rh, r_ramp in (
        (4, 24, 5, 3, "flagstone"),
        (9, 25, 6, 3, "stone"),
        (23, 22, 5, 3, "ibushi"),
    ):
        for yy in range(ry0, ry0 + rh):
            for xx in range(rx0, rx0 + rw):
                if xx in (rx0, rx0 + rw - 1) or yy == ry0 + rh - 1:
                    base.px(xx, yy, rc(r_ramp, 0))
                elif yy == ry0:
                    base.px(xx, yy, rc(r_ramp, 4))
                else:
                    base.px(xx, yy, rc(r_ramp, 2 + (hash2d(xx, yy, 11) % 2)))

    # 2. Broad sunken golem chest & torso armor block (x=8..23, y=11..26)
    _sculpt_stone_poly(
        base,
        [(9, 11), (22, 11), (24, 15), (23, 26), (8, 26), (7, 15)],
        ramp="stone",
        top_y=13,
        left_x=14,
        seed=41,
    )
    # Recessed lower sternum & carved ancient geometric seam lines on chest
    for x in range(10, 22):
        base.px(x, 14, rc("stone", 5 if x < 16 else 4))
        base.px(x, 21, rc("stone", 1))
        base.px(x, 22, rc("stone", 4 if x < 15 else 3))
    # Angular chest armor seam channels radiating from central cavity
    for dx, dy in (
        (11, 15), (12, 16), (13, 16),
        (20, 15), (19, 16), (18, 16),
        (12, 20), (13, 19),
        (19, 20), (18, 19),
        (15, 22), (16, 22), (15, 23), (16, 24),
    ):
        base.px(dx, dy, rc("ibushi", 1))

    # 3. Massive 3/4 shoulder pauldrons (left higher & moss-draped, right slightly slumped)
    # Left pauldron (x=2..11, y=8..22)
    _sculpt_stone_poly(
        base,
        [(4, 8), (11, 8), (12, 13), (10, 22), (3, 21), (2, 12)],
        ramp="flagstone",
        top_y=11,
        left_x=6,
        seed=53,
    )
    # Carved geometric trim & ridge on left pauldron
    base.hline(4, 10, 12, rc("flagstone", 5))
    base.hline(4, 10, 13, rc("flagstone", 1))
    base.vline(5, 13, 19, rc("flagstone", 1))
    base.vline(6, 14, 19, rc("flagstone", 4))

    # Right pauldron (x=20..29, y=10..23) — weathered ibushi/stone plate with chipped corner
    _sculpt_stone_poly(
        base,
        [(20, 10), (27, 10), (29, 14), (28, 22), (21, 23), (19, 15)],
        ramp="ibushi",
        top_y=13,
        left_x=23,
        seed=67,
    )
    base.hline(21, 27, 13, rc("ibushi", 6))
    base.hline(21, 27, 14, rc("ibushi", 1))
    base.vline(25, 14, 20, rc("ibushi", 1))
    base.vline(24, 15, 20, rc("ibushi", 4))
    # Battle crack on right pauldron
    base.line(26, 11, 23, 17, rc("ibushi", 0))
    base.px(24, 12, rc("ibushi", 6))

    # 4. Tilted monolithic cracked visor head (x=10..21, y=2..12, canted slightly right)
    _sculpt_stone_poly(
        base,
        [(12, 2), (19, 3), (21, 6), (20, 12), (11, 12), (10, 5)],
        ramp="stone",
        top_y=5,
        left_x=15,
        seed=79,
    )
    # Bright 3/4 crown bevel & forehead crest
    base.hline(12, 18, 3, rc("stone", 6))
    base.hline(11, 19, 4, rc("stone", 5))
    base.px(15, 4, rc("ibushi", 6))
    base.px(16, 4, rc("ibushi", 6))
    # Deep recessed T-visor slit (y=7..8, tilted 1px right)
    base.hline(12, 16, 7, rc("ink", 0))
    base.hline(15, 19, 8, rc("ink", 0))
    base.hline(12, 15, 6, rc("stone", 2))
    base.hline(16, 19, 7, rc("stone", 2))
    base.hline(12, 15, 8, rc("stone", 5))  # lower visor cheek catchlight
    base.vline(15, 8, 10, rc("stone", 1))  # vertical nose-guard seam
    # Diagonal fracture across left brow down to visor
    base.px(13, 2, rc("stone", 0))
    base.px(13, 3, rc("stone", 1))
    base.px(14, 5, rc("stone", 1))
    base.px(14, 6, rc("ink", 0))
    # Neck shadow under chin
    base.hline(12, 19, 12, rc("stone", 0))

    # 5. Detached ancient stone forearm & gauntlet hand on foreground right (x=16..30, y=23..29)
    _sculpt_stone_poly(
        base,
        [(18, 24), (27, 23), (30, 25), (29, 29), (17, 29), (16, 26)],
        ramp="stone",
        top_y=25,
        left_x=22,
        seed=97,
    )
    # Forearm cuff seam & 3 blocky articulated stone fingers on left end (x=16..21)
    base.vline(23, 24, 28, rc("stone", 1))
    base.vline(24, 24, 28, rc("stone", 5))
    base.hline(17, 21, 25, rc("stone", 5))
    base.hline(17, 21, 26, rc("stone", 1))
    base.hline(17, 21, 27, rc("stone", 4))
    base.hline(17, 21, 28, rc("stone", 1))
    base.hline(17, 29, 29, rc("stone", 0))
    # Carved rune band on forearm
    base.px(26, 25, rc("ibushi", 5))
    base.px(27, 26, rc("ibushi", 2))

    # 6. Lush creeping moss & forest foliage vines over left shoulder & base
    draw_foliage_cluster(base, 6, 9, 3, ramp="foliage", seed=113)
    draw_foliage_cluster(base, 10, 11, 2, ramp="moss", seed=127)
    scatter_moss(base, 3, 8, 14, 25, density=4, seed=131, ramp="moss")
    scatter_moss(base, 17, 23, 29, 29, density=5, seed=139, ramp="moss")
    # Hanging forest vines draping down left pauldron & chest
    vine_pixels = [
        (5, 13, 2), (5, 14, 3), (6, 15, 4), (6, 16, 2), (6, 17, 3), (5, 18, 1), (5, 19, 2),
        (8, 13, 3), (9, 14, 4), (9, 15, 2), (10, 16, 3), (10, 17, 1), (9, 18, 2),
        (11, 3, 4), (12, 3, 5), (11, 4, 3),  # tiny moss cap on head crown
        (4, 25, 3), (5, 26, 4), (6, 26, 2), (14, 26, 3), (15, 27, 4),
    ]
    for vx, vy, v_idx in vine_pixels:
        base.px(vx, vy, rc("foliage", v_idx))
    # Tiny white-blue elven_journey forest wildflower on shoulder moss
    base.px(5, 8, rc("white", 6))
    base.px(6, 8, rc("glass", 5))

    # 7. Hollow chest cavity socket (x=14..18, y=15..19)
    # Outer beveled stone rim + deep dark inner socket
    base.rect(13, 14, 19, 20, rc("stone", 1))
    base.hline(14, 18, 14, rc("stone", 0))
    base.hline(14, 18, 20, rc("stone", 5))  # lower socket lip catching core/sky light
    base.rect(14, 15, 18, 19, rc("ink", 0))
    base.px(14, 15, rc("stone", 0))
    base.px(18, 15, rc("stone", 0))
    base.px(14, 19, rc("stone", 1))
    base.px(18, 19, rc("stone", 1))

    # 8. 12-frame breathing & flickering cyan-teal mana core revival
    # Intensity profile across 12 frames (f2 is crisp mid-bright representative frame):
    # smooth breathing swell + characteristic ancient-relic double-flicker!
    pulse_levels = [2, 4, 5, 6, 4, 6, 5, 3, 1, 2, 1, 3]
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        lv = pulse_levels[f]

        # Faceted mana core inside (x=14..18, y=15..19), center at (16, 17)
        if lv <= 1:
            # Dormant ember state
            cv.rect(15, 16, 17, 18, rc("teal", 1))
            cv.px(16, 16, rc("teal", 3))
            cv.px(16, 17, rc("glass", 4))
            cv.px(15, 17, rc("teal", 2))
        elif lv == 2:
            cv.rect(15, 16, 17, 18, rc("teal", 2))
            cv.px(16, 15, rc("teal", 1))
            cv.px(16, 19, rc("teal", 1))
            cv.px(14, 17, rc("teal", 1))
            cv.px(18, 17, rc("teal", 1))
            cv.px(15, 16, rc("glass", 4))
            cv.px(16, 17, rc("glass", 5))
        elif lv == 3:
            cv.rect(15, 16, 17, 18, rc("teal", 3))
            for dx, dy in ((0, -2), (0, 2), (-2, 0), (2, 0)):
                cv.px(16 + dx, 17 + dy, rc("teal", 2))
            cv.px(15, 16, rc("glass", 5))
            cv.px(16, 16, rc("glass", 5))
            cv.px(16, 17, rc("glass", 6))
        elif lv == 4:
            cv.rect(15, 16, 17, 18, rc("glass", 4))
            for dx, dy in ((0, -2), (0, 2), (-2, 0), (2, 0)):
                cv.px(16 + dx, 17 + dy, rc("teal", 3))
            cv.px(15, 16, rc("glass", 6))
            cv.px(16, 17, rc("white", 6))
            cv.px(17, 18, rc("teal", 3))
            # Faint visor eye echo
            cv.px(15, 7, rc("teal", 2))
        elif lv == 5:
            # Bright breathing core (includes rep_frame=2)
            cv.rect(14, 16, 18, 18, rc("teal", 3))
            cv.rect(15, 15, 17, 19, rc("teal", 3))
            cv.rect(15, 16, 17, 18, rc("glass", 5))
            cv.px(15, 16, rc("glass", 6))
            cv.px(16, 16, rc("glass", 6))
            cv.px(15, 17, rc("glass", 6))
            cv.px(16, 17, rc("white", 6))
            # Rim bounce light on stone cavity & chest rune channels
            cv.hline(15, 17, 20, rc("glass", 4))
            cv.px(13, 16, rc("teal", 3))
            cv.px(18, 16, rc("teal", 3))
            cv.px(15, 7, rc("teal", 4))
            cv.px(16, 8, rc("teal", 3))
        else:
            # Peak arcane surge (lv == 6)
            cv.rect(14, 15, 18, 19, rc("teal", 4))
            cv.rect(15, 16, 17, 18, rc("glass", 6))
            cv.px(16, 17, rc("white", 6))
            cv.px(16, 16, rc("white", 6))
            cv.px(15, 17, rc("white", 6))
            # Glowing seam lines across chest & visor awakening
            for rx, ry in ((12, 16), (13, 16), (19, 16), (13, 19), (18, 19), (15, 22)):
                cv.px(rx, ry, rc("teal", 4))
            cv.hline(14, 18, 20, rc("glass", 5))
            cv.px(14, 7, rc("teal", 4))
            cv.px(15, 7, rc("glass", 6))
            cv.px(16, 8, rc("teal", 4))
            if f == 3:
                draw_sparkle(cv, 16, 16, 2, core=rc("white", 6), arm=rc("glass", 6))

        # Subtle floating mana mote rising from chest cavity on frames 1..7
        if 1 <= f <= 7:
            my = 15 - (f - 1) // 2
            mx = 16 + ((f % 3) - 1)
            cv.px(mx, my, rc("glass", 6 if f in (2, 3, 5) else 4))

        frames.append(cv)

    save_png_kit("bd-v4-golem-remnant", frames, rep_frame=2)


# ==============================================================================
# 2. bd-v4-dragon-horn-skull (3x2 = 48x32px, 1 frame static, land)
# ==============================================================================


def build_dragon_horn_skull() -> None:
    """Colossal half-buried weathered dragon skull with sweeping obsidian Shadow-Dragon horn."""
    w, h = 48, 32
    cv = Canvas(w, h)

    # 1. Grounded contact shadow & disturbed earth / moss bed (x=2..45, y=20..30)
    draw_ground_shadow(cv, 23.5, 26.2, 21.5, 4.8, outer=rc("pavement", 1), inner=rc("ink", 0))
    for y in range(21, 30):
        for x in range(3, 45):
            d = ((x - 23.0) / 21.0) ** 2 + ((y - 25.8) / 4.3) ** 2
            if d <= 1.0:
                hh = hash2d(x, y, 211)
                if d > 0.82:
                    cv.px(x, y, rc("soil", 0 if y >= 27 else 1))
                else:
                    cv.px(x, y, rc("soil", 2 + (hh % 3) - (1 if y >= 27 else 0)))

    # Half-buried weathered dragon vertebra / rib shard on lower-right ground (x=33..44, y=22..28)
    bone_shard = [(34, 24), (39, 21), (43, 23), (42, 27), (35, 28)]
    cv.poly(bone_shard, rc("cream", 3))
    for y in range(21, 29):
        for x in range(33, 44):
            if cv.get(x, y) == rc("cream", 3):
                is_edge = any(
                    cv.get(x + dx, y + dy) != rc("cream", 3)
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if is_edge:
                    cv.px(x, y, rc("stone", 0 if y >= 26 else 2))
                elif y <= 23:
                    cv.px(x, y, rc("cream", 5))
                else:
                    cv.px(x, y, rc("stone", 4 if (x + y) % 2 == 0 else 3))
    # Curved rib spur rising from earth at x=30..35
    cv.line(30, 26, 33, 22, rc("cream", 5))
    cv.line(31, 26, 34, 23, rc("stone", 3))
    cv.line(31, 27, 34, 24, rc("stone", 0))

    # 2. Far-side secondary obsidian horn (back-left perspective pair, x=18..28, y=2..9)
    far_horn = [(19, 8), (22, 4), (27, 2), (28, 3), (25, 6), (23, 9)]
    cv.poly(far_horn, rc("kuro", 2))
    cv.line(20, 7, 26, 2, rc("kawara", 4))
    cv.line(19, 8, 22, 4, rc("kuro", 0))
    cv.line(27, 2, 24, 8, rc("kuro", 0))
    for rx, ry in ((22, 5), (24, 4), (26, 3)):
        cv.px(rx, ry, rc("kuro", 5))

    # 3. Colossal 3/4 Dragon Skull — Cranium, Cheek Flange, Snout & Upper Maxilla (x=3..33, y=7..27)
    skull_pts = [
        (15, 7),   # upper cranium dome
        (27, 7),   # rear parietal crest
        (32, 11),  # rear squamosal bone spur
        (31, 17),  # rear jaw hinge
        (26, 22),  # jugal cheek flange
        (19, 25),  # posterior maxilla
        (6, 26),   # snout fang line
        (3, 21),   # premaxilla snout tip
        (5, 16),   # anterior nasal bridge
        (11, 12),  # prefrontal ridge
    ]
    tmp_skull = Canvas(w, h)
    tmp_skull.poly(skull_pts, rc("cream", 4))

    for y in range(6, 28):
        for x in range(2, 34):
            if tmp_skull.get(x, y)[3] == 0:
                continue
            is_edge = any(
                tmp_skull.get(x + dx, y + dy)[3] == 0
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge:
                # Material-native bone contour: sunlit upper-left ridge uses warm cream[1]/stone[1], under-jaw uses stone[0]
                if y <= 13 and x <= 24:
                    cv.px(x, y, rc("cream", 1))
                elif y >= 23:
                    cv.px(x, y, rc("stone", 0))
                else:
                    cv.px(x, y, rc("cream", 0))
                continue

            hh = hash2d(x, y, 409)
            # Broad 3/4 sunlit top plane along cranium & nasal bridge
            top_curve = 10 + max(0, (16 - x) * 4 // 10)
            if y <= top_curve:
                idx = 5 + (1 if (hh % 3 != 0 and x <= 24) else 0)
                cv.px(x, y, rc("cream", idx))
            elif y <= top_curve + 4:
                idx = 4 + (1 if hh % 4 == 0 else 0) - (1 if x >= 26 else 0)
                cv.px(x, y, rc("cream", idx))
            elif y <= 21:
                # Weathered mid-lower bone transitioning into cool stone-grey patina
                if x >= 25 or hh % 3 == 0:
                    cv.px(x, y, rc("stone", 4 if x < 23 else 3))
                else:
                    cv.px(x, y, rc("cream", 3 if x < 20 else 2))
            else:
                # Shaded maxilla & half-buried cheekbone margin
                cv.px(x, y, rc("stone", 3 if (x < 16 and hh % 2 == 0) else 2))

    # Crisp sunlit brow ridge & nasal ridge highlights
    cv.line(6, 17, 15, 12, rc("cream", 6))
    cv.line(15, 12, 23, 11, rc("cream", 6))
    cv.line(7, 18, 14, 14, rc("cream", 5))
    # Weathered cranial suture cracks
    cv.line(21, 8, 19, 11, rc("cream", 2))
    cv.px(20, 9, rc("stone", 2))
    cv.line(12, 16, 10, 20, rc("cream", 2))
    cv.line(25, 15, 28, 18, rc("stone", 2))
    cv.line(26, 16, 29, 18, rc("cream", 5))  # sharp cheek horn spur highlight

    # 4. Cavernous dark eye socket (x=15..22, y=13..19) & nasal aperture (x=5..8, y=19..21)
    eye_pts = [(16, 14), (21, 13), (22, 16), (19, 19), (15, 18)]
    cv.poly(eye_pts, rc("ink", 0))
    # Inner orbital depth & lower orbital rim catchlight
    cv.px(16, 14, rc("stone", 0))
    cv.px(21, 14, rc("stone", 0))
    cv.px(21, 16, rc("stone", 1))
    cv.hline(16, 19, 19, rc("stone", 1))
    cv.hline(16, 20, 20, rc("cream", 5))  # sunlit cheekbone rim beneath dark eye socket!
    cv.hline(16, 21, 13, rc("stone", 1))  # sharp shadow right under overhanging brow

    # Nostril cavity near snout tip
    cv.rect(5, 19, 7, 21, rc("ink", 0))
    cv.px(5, 19, rc("stone", 1))
    cv.px(8, 20, rc("stone", 1))
    cv.hline(5, 7, 22, rc("cream", 4))

    # Antorbital fenestra (classic draconic skull sinus hollow between eye & nostril, x=10..13, y=17..20)
    cv.poly([(11, 17), (13, 17), (13, 20), (10, 19)], rc("stone", 0))
    cv.px(11, 18, rc("ink", 0))
    cv.px(12, 18, rc("ink", 0))
    cv.hline(10, 13, 21, rc("cream", 4))

    # 5. Jagged row of ivory dragon fangs along upper maxilla (x=4..19, y=23..28)
    # Alternating large canine fangs & sharp premolars biting into the soil
    fangs = [
        (5, 24, 3),   # front canine
        (8, 24, 2),
        (10, 24, 4),  # huge principal dragon fang
        (13, 24, 2),
        (15, 24, 3),
        (18, 24, 2),
    ]
    cv.hline(5, 19, 23, rc("stone", 1))  # dark alveolar tooth-socket line
    for fx, fy, flen in fangs:
        cv.px(fx - 1, fy, rc("stone", 0))
        cv.vline(fx, fy, fy + flen - 1, rc("cream", 5))
        cv.px(fx, fy, rc("cream", 3))
        cv.px(fx, fy + flen - 1, rc("white", 6))  # razor-sharp sunlit ivory tip
        cv.vline(fx + 1, fy, fy + max(0, flen - 2), rc("cream", 2))
        cv.px(fx + 1, fy + flen - 1, rc("stone", 0))

    # 6. Sweeping Ridged Obsidian Shadow-Dragon Horn (`암룡의 뿔`, x=23..45, y=1..18)
    # Erupts from bony boss at (24..28, 8..13), sweeps right-down to (37..43, 10..16),
    # then curves majestically upward to a lethal obsidian tip at (40, 1)!
    # Bony horn-core collar on skull
    cv.ellipse(25.5, 11.0, 3.2, 3.6, rc("cream", 2))
    cv.ellipse(25.0, 10.6, 2.5, 2.8, rc("cream", 4))

    horn_spine = [
        (25.5, 11.0, 3.2),
        (28.0, 12.0, 3.1),
        (31.0, 13.0, 2.9),
        (34.2, 13.5, 2.7),
        (37.5, 13.2, 2.5),
        (40.5, 12.0, 2.2),
        (42.5, 9.8, 1.9),
        (43.3, 7.3, 1.65),
        (42.8, 5.0, 1.4),
        (41.6, 3.2, 1.15),
        (40.2, 1.9, 0.9),
    ]
    horn_mask: dict[tuple[int, int], tuple[int, float, float]] = {}
    for seg_i, (hx, hy, hr) in enumerate(horn_spine):
        r_pad = int(math.ceil(hr + 1.2))
        for yy in range(int(hy) - r_pad, int(hy) + r_pad + 1):
            for xx in range(int(hx) - r_pad, int(hx) + r_pad + 1):
                if 0 <= xx < w and 0 <= yy < h:
                    dist = math.hypot(xx - hx, yy - hy)
                    if dist <= hr:
                        prev = horn_mask.get((xx, yy))
                        if prev is None or seg_i > prev[0]:
                            # Normal offset along top-left light vector
                            light_dot = -(xx - hx) * 0.45 - (yy - hy) * 0.88
                            horn_mask[(xx, yy)] = (seg_i, dist / max(0.4, hr), light_dot)

    for (xx, yy), (seg_i, rel_d, light_dot) in horn_mask.items():
        is_edge = any(
            (xx + dx, yy + dy) not in horn_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            # Crisp obsidian contour (`kuro[0]` underside, `kawara[1]` sunlit top edge)
            cv.px(xx, yy, rc("kawara", 1) if light_dot > 0.6 else rc("kuro", 0))
            continue
        # Transverse annular horn ridges every 2 segments!
        is_ridge_groove = (seg_i % 2 == 1) and rel_d < 0.85
        if is_ridge_groove:
            cv.px(xx, yy, rc("kuro", 1 if light_dot <= 0.2 else 3))
        elif light_dot > 0.55:
            cv.px(xx, yy, rc("kawara", 5 if seg_i < 8 else 6))
        elif light_dot > 0.0:
            cv.px(xx, yy, rc("kuro", 4))
        elif light_dot > -0.6:
            cv.px(xx, yy, rc("kuro", 2))
        else:
            cv.px(xx, yy, rc("ink", 1))

    # Connected razor obsidian horn tip & specular gleam along curve
    cv.px(39, 1, rc("kuro", 1))
    cv.px(40, 1, rc("kawara", 6))
    cv.px(41, 2, rc("kawara", 5))
    cv.px(40, 2, rc("kuro", 4))
    cv.px(33, 11, rc("kawara", 6))
    cv.px(36, 11, rc("kawara", 6))

    # 7. Nestled moss tufts & forest grass blades around buried cheek, snout & horn shadow
    draw_foliage_cluster(cv, 26, 24, 2, ramp="moss", seed=503)
    draw_foliage_cluster(cv, 37, 27, 2, ramp="foliage", seed=509)
    scatter_moss(cv, 19, 19, 31, 27, density=5, seed=521, ramp="moss")
    for gx, gy, gi in (
        (4, 25, 2), (4, 26, 3), (21, 26, 4), (22, 27, 3),
        (29, 27, 4), (30, 28, 2), (43, 26, 3), (44, 27, 2),
    ):
        cv.px(gx, gy, rc("foliage", gi))

    save_png_kit("bd-v4-dragon-horn-skull", [cv], rep_frame=0)


# ==============================================================================
# 3. bd-v4-carriage-wreck (3x2 = 48x32px, 1 frame static, land)
# ==============================================================================


def _draw_flat_spoked_wheel(cv: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    """3/4 foreshortened wooden wagon wheel lying flat on the ground (`x=33..45, y=18..29`)."""
    # Contact shadow & 2px wheel rim thickness underneath (`y + 1..2`)
    for dy, c_rim in ((2, rc("darkwood", 0)), (1, rc("steel", 1))):
        cv.ring_ellipse(cx, cy + dy, rx, ry, 1.5, c_rim)

    # Spokes (8 directions) drawn before top rim so they tuck cleanly into hub & rim
    for angle_deg in (0, 45, 90, 135, 180, 225, 270, 315):
        rad = math.radians(angle_deg)
        x1 = int(round(cx + math.cos(rad) * 1.5))
        y1 = int(round(cy + math.sin(rad) * 1.0))
        x2 = int(round(cx + math.cos(rad) * (rx - 1.4)))
        y2 = int(round(cy + math.sin(rad) * (ry - 1.1)))
        # Broken spoke at 135° for authentic ambush damage!
        if angle_deg == 135:
            xm = (x1 + x2) // 2
            ym = (y1 + y2) // 2
            cv.line(x1, y1, xm, ym, rc("wood", 4))
            continue
        spoke_c = rc("cedar", 4) if angle_deg in (180, 225, 270, 315) else rc("wood", 3)
        cv.line(x1, y1, x2, y2, spoke_c)

    # Outer iron tire & wooden felloe ring
    cv.ring_ellipse(cx, cy, rx, ry, 1.6, rc("wood", 4))
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if 0.78 <= d <= 1.06:
                if d >= 0.92:
                    # Iron tire outer band
                    cv.px(x, y, rc("steel", 4 if (x + y < cx + cy) else 1))
                else:
                    # Wooden felloe inner ring
                    cv.px(x, y, rc("cedar", 5 if y <= cy else 3))

    # Raised central iron-banded wooden hub
    cv.ellipse(cx, cy, 2.1, 1.5, rc("darkwood", 1))
    cv.ellipse(cx, cy - 0.5, 1.6, 1.1, rc("steel", 4))
    cv.px(int(cx), int(cy - 1), rc("steel", 6))
    cv.px(int(cx), int(cy), rc("ink", 0))  # axle bore hole


def build_carriage_wreck() -> None:
    """Canted splintered oak carriage chassis, torn cream hood, flat detached wheel & smashed crate."""
    w, h = 48, 32
    cv = Canvas(w, h)

    # 1. Grounded ambush-site shadows (under canted wagon, smashed crate & detached wheel)
    draw_ground_shadow(cv, 18.0, 24.5, 15.5, 5.2, outer=rc("pavement", 1), inner=rc("ink", 0))
    draw_ground_shadow(cv, 38.5, 25.0, 7.2, 4.2, outer=rc("pavement", 1), inner=rc("ink", 0))

    # Scattered straw/grain spill on ground around smashed crate (`x=24..36, y=25..30`)
    straw_pts = [
        (24, 28, 3), (25, 28, 4), (26, 29, 5), (27, 28, 4), (28, 29, 5), (29, 29, 3),
        (30, 29, 5), (31, 28, 4), (32, 29, 4), (33, 29, 2), (26, 30, 3), (29, 30, 4),
    ]
    for sx, sy, si in straw_pts:
        cv.px(sx, sy, rc("straw", si))

    # 2. Snapped front wooden draft shafts / hitch poles (`x=1..9, y=20..28`, pitched into dirt)
    cv.line(2, 26, 9, 21, rc("wood", 4))
    cv.line(2, 27, 9, 22, rc("darkwood", 1))
    cv.px(1, 26, rc("cedar", 5))  # bright splintered wood end
    cv.px(3, 25, rc("cedar", 5))
    cv.line(4, 29, 10, 24, rc("wood", 3))
    cv.line(5, 29, 10, 25, rc("darkwood", 0))
    cv.px(4, 28, rc("cedar", 5))

    # 3. Canted Splintered Oak Carriage Chassis (`x=6..31, y=11..26`, tilted down-left!)
    # Interior dark wagon bed visible from 3/4 top-down (`x=8..29, y=11..19`)
    bed_pts = [(7, 16), (11, 11), (30, 10), (31, 16), (27, 20), (8, 21)]
    cv.poly(bed_pts, rc("darkwood", 2))
    for y in range(10, 21):
        for x in range(7, 32):
            if cv.get(x, y) == rc("darkwood", 2):
                # Slanted floorboards inside wagon bed
                plank = (y * 3 + x) % 4
                if plank == 0:
                    cv.px(x, y, rc("darkwood", 1))
                elif (x + y) % 5 == 0:
                    cv.px(x, y, rc("darkwood", 3))
    # Torn travel trunk / blue cloth bundle still tumbled inside wagon bed (`x=15..22, y=12..17`)
    cv.rect(16, 13, 21, 16, rc("blue", 2))
    cv.hline(16, 20, 13, rc("blue", 4))
    cv.vline(18, 13, 16, rc("yellow", 3))  # brass trunk strap

    # Front-facing canted oak side-wall of carriage (`x=6..29, y=16..25`, sloping up to right)
    for x in range(6, 30):
        # Canted top rail slopes from y=17 on left up to y=14 on right; bottom sill from y=25 to y=22
        y_top = 17 - (x - 6) // 8
        y_bot = 25 - (x - 6) // 8
        # Jagged monster-claw breach notched out at x=16..20!
        if 16 <= x <= 20:
            y_top += (2 if x in (17, 18, 19) else 1)
        for y in range(y_top, y_bot + 1):
            if x in (6, 29) or y == y_bot:
                cv.px(x, y, rc("wood", 0))
            elif y == y_top:
                # Sunlit top rail / bright raw cedar splinters in the breach
                cv.px(x, y, rc("cedar", 6 if 16 <= x <= 20 else 5))
            elif (y - y_top) % 3 == 2:
                cv.px(x, y, rc("darkwood", 2))
            else:
                w_idx = 4 if x < 18 else 3
                if hash2d(x, y, 613) % 5 == 0:
                    w_idx += 1
                cv.px(x, y, rc("wood", w_idx))

    # Right rear end-gate board in 3/4 depth (`x=28..32, y=12..22`)
    end_pts = [(29, 14), (32, 11), (32, 19), (29, 22)]
    cv.poly(end_pts, rc("darkwood", 3))
    cv.line(29, 14, 32, 11, rc("cedar", 4))
    cv.line(32, 11, 32, 19, rc("darkwood", 0))
    cv.line(29, 22, 32, 19, rc("darkwood", 0))

    # Wrought-iron chassis corner brackets & diagonal monster claw gouges on side planks
    for bx in (9, 25):
        by = 17 - (bx - 6) // 8
        cv.vline(bx, by + 1, by + 6, rc("steel", 2))
        cv.px(bx, by + 2, rc("steel", 4))
        cv.px(bx, by + 5, rc("steel", 4))
    # 3 parallel dark claw slashes across oak side planks (`x=12..17, y=18..23`)
    for off in (0, 2):
        cv.line(12 + off, 23, 16 + off, 19, rc("darkwood", 0))
        cv.px(13 + off, 23, rc("cedar", 5))

    # 4. Exposed bent wooden hood ribs & torn 3/4 barrel-vault cream canvas hood (`x=8..31, y=5..17`)
    # Elongated 3/4 barrel-vault hood following the canted carriage bed axis (sloping down-left)
    # First: dark shadowed interior vault under the rear hood (`x=14..30, y=7..15`)
    cv.poly([(14, 13), (16, 7), (29, 6), (31, 11), (29, 15)], rc("darkwood", 1))
    # Torn travel trunk / blue cloth bundle visible inside the breached front half (`x=13..19, y=12..16`)
    cv.rect(13, 12, 18, 15, rc("blue", 2))
    cv.hline(13, 17, 12, rc("blue", 4))
    cv.vline(15, 12, 15, rc("yellow", 3))

    # Snapped front wooden hoop rib on left (`x=8..13, y=8..16`) + tattered cream rag hanging off it
    cv.line(8, 16, 9, 10, rc("cedar", 4))
    cv.line(9, 10, 12, 8, rc("cedar", 5))
    cv.px(13, 8, rc("cedar", 6))  # bright snapped hoop splinter
    rag_l = [(9, 10), (13, 9), (13, 13), (10, 15)]
    cv.poly(rag_l, rc("cream", 4))
    cv.line(9, 10, 12, 9, rc("cream", 6))
    cv.line(9, 9, 12, 8, rc("cream", 1))
    cv.line(13, 11, 10, 15, rc("cream", 1))

    # Main 3/4 barrel-vault cream canvas tarp over middle-to-rear hoops (`x=16..31, y=5..16`)
    canopy_pts = [
        (17, 7), (22, 5), (29, 5), (31, 8),
        (31, 13), (28, 14), (26, 16), (24, 13), (21, 16), (19, 13), (16, 14),
    ]
    tmp_tarp = Canvas(w, h)
    tmp_tarp.poly(canopy_pts, rc("cream", 4))
    for y in range(4, 18):
        for x in range(15, 33):
            if tmp_tarp.get(x, y)[3] == 0:
                continue
            is_edge = any(
                tmp_tarp.get(x + dx, y + dy)[3] == 0
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge:
                cv.px(x, y, rc("cream", 1 if y <= 8 else 0))
                continue
            # Barrel-vault top plane (`y <= 9`) vs curved front canvas wall (`y >= 10`)
            if y <= 7:
                cv.px(x, y, rc("cream", 6 if x < 28 else 5))
            elif y <= 9:
                cv.px(x, y, rc("cream", 5 if (x % 5 != 0) else 4))
            elif y <= 12:
                cv.px(x, y, rc("cream", 4 if (x % 4 != 0) else 3))
            else:
                cv.px(x, y, rc("cream", 3 if x < 25 else 2))

    # Exposed wooden hoop ridges pressing under/through the canvas (`x=21` and `x=27`) + claw rip!
    for hx_rib in (21, 27):
        cv.line(hx_rib, 6, hx_rib + 1, 12, rc("cream", 2))
        cv.line(hx_rib - 1, 6, hx_rib, 11, rc("cream", 6))
    # Jagged diagonal claw rip torn open across canvas roof (`x=23..25, y=7..12`)
    cv.line(24, 7, 23, 12, rc("darkwood", 0))
    cv.line(25, 8, 24, 11, rc("cedar", 4))

    # 5. Half-crushed attached front-left wheel (`x=10..17, y=21..28`)
    cv.ring_ellipse(13.5, 24.5, 3.8, 3.2, 1.3, rc("darkwood", 1))
    cv.ring_ellipse(13.5, 24.0, 3.6, 3.0, 1.2, rc("steel", 2))
    cv.px(12, 22, rc("cedar", 4))
    cv.px(15, 22, rc("cedar", 4))
    cv.px(13, 24, rc("steel", 5))

    # 6. Smashed wooden supply crate spilling crimson cloth & grain (`x=23..33, y=21..29`)
    crate_pts = [(24, 22), (31, 21), (33, 24), (32, 28), (24, 28)]
    cv.poly(crate_pts, rc("cedar", 3))
    cv.frame(24, 22, 32, 28, rc("wood", 0))
    # Open smashed crate top showing dark hollow + spilled crimson merchant cloth & straw
    cv.rect(25, 22, 31, 24, rc("darkwood", 1))
    cv.hline(25, 30, 25, rc("cedar", 5))
    cv.hline(25, 31, 27, rc("cedar", 3))
    cv.line(25, 25, 31, 27, rc("wood", 1))  # cracked diagonal crate brace
    # Spilled crimson fabric & parchment scroll draping out of crate (`x=26..29, y=23..29`)
    cv.px(26, 23, rc("red", 4))
    cv.px(27, 24, rc("red", 4))
    cv.px(27, 25, rc("red", 3))
    cv.px(28, 26, rc("red", 2))
    cv.px(29, 23, rc("straw", 5))
    cv.px(30, 24, rc("straw", 4))
    # Rolled parchment map/contract spilled at `x=19..22, y=26..28`
    cv.hline(19, 22, 27, rc("cream", 5))
    cv.hline(19, 22, 28, rc("cream", 2))
    cv.px(20, 27, rc("red", 3))  # wax seal!

    # 7. Detached Spoked Wooden Wheel lying flat on the right (`x=33..45, y=18..29`)
    _draw_flat_spoked_wheel(cv, 39.0, 23.2, 5.8, 4.2)

    # Broken splintered wooden plank shard on ground upper-right (`x=34..41, y=14..17`)
    cv.line(34, 16, 40, 14, rc("cedar", 4))
    cv.line(34, 17, 41, 15, rc("wood", 1))
    cv.px(34, 16, rc("cedar", 6))

    save_png_kit("bd-v4-carriage-wreck", [cv], rep_frame=0)


# ==============================================================================
# 4. bd-v4-sweet-tea-table (2x2 = 32x32px, 8 frames, land)
# ==============================================================================


def build_sweet_tea_table() -> None:
    """elven_journey & Fern's town café table: scalloped white linen, berry sponge cake, teapot & 8f steam."""
    w, h, n_frames = 32, 32, 8
    base = Canvas(w, h)

    # 1. Soft café patio contact shadow (`y=24..30`)
    draw_ground_shadow(base, 15.5, 27.0, 11.2, 3.4, outer=rc("pavement", 2), inner=rc("pavement", 0))

    # 2. Turned dark-walnut pedestal column & 3 splayed cabriole legs (`y=21..29`)
    # Back-left & back-right splayed feet + center pedestal column + front foot
    base.line(14, 24, 9, 28, rc("wood", 3))
    base.line(14, 25, 9, 29, rc("darkwood", 0))
    base.px(8, 28, rc("wood", 4))
    base.px(8, 29, rc("darkwood", 0))

    base.line(17, 24, 22, 28, rc("wood", 2))
    base.line(17, 25, 22, 29, rc("darkwood", 0))
    base.px(23, 28, rc("wood", 3))
    base.px(23, 29, rc("darkwood", 0))

    # Central turned baluster pedestal (`x=14..17, y=21..28`)
    base.rect(14, 21, 17, 27, rc("darkwood", 2))
    base.vline(14, 22, 26, rc("wood", 4))
    base.vline(15, 22, 27, rc("wood", 5))
    base.vline(17, 22, 27, rc("darkwood", 0))
    base.hline(13, 18, 25, rc("wood", 3))  # turned ring collar
    base.px(14, 25, rc("cedar", 5))
    # Front center cabriole toe (`x=15..16, y=27..29`)
    base.rect(15, 27, 16, 29, rc("wood", 4))
    base.px(15, 29, rc("darkwood", 0))
    base.px(16, 29, rc("darkwood", 0))

    # 3. 3/4 Round Wooden Table Draped in Scalloped White Linen Tablecloth (`x=2..29, y=7..24`)
    # First: Pleated scalloped linen overhang skirt (`x=2..29, y=14..24`)
    cx, cy, rx, ry = 15.5, 13.8, 13.2, 6.6
    for x in range(2, 30):
        dx_norm = (x - cx) / rx
        if abs(dx_norm) > 1.0:
            continue
        rim_y = cy + ry * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))
        # Scalloped hem waves every 4px (`wave` = 0..1.3px), deeper in front center
        scallop = 0.85 * math.sin((x - 2) * math.pi / 2.5)
        skirt_len = 4.2 + 0.8 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm)) + scallop * 0.55
        y_start = int(math.floor(rim_y - 1.0))
        y_end = int(round(rim_y + skirt_len))

        pleat_phase = (x - 2) % 5
        for y in range(y_start, y_end + 1):
            if x in (2, 29) or y == y_end:
                # Soft linen dark contour (`coolwhite[0]` / `white[0]`, NEVER harsh black!)
                base.px(x, y, rc("coolwhite", 0 if x > 16 else 1))
            elif y == y_end - 1:
                # Delicate sky-blue / gold café embroidery trim along scalloped hem!
                base.px(x, y, rc("blue", 4 if pleat_phase in (1, 2) else 3))
            else:
                # Vertical pleat folds: sunlit left folds, cool lavender-blue recessed valleys on right
                if pleat_phase == 0:
                    base.px(x, y, rc("coolwhite", 2 if x < 18 else 1))
                elif pleat_phase in (1, 2):
                    base.px(x, y, rc("white", 5 if x < 16 else 4))
                else:
                    base.px(x, y, rc("coolwhite", 4 if x < 16 else 3))

    # Second: Sunlit 3/4 flat elliptical linen tabletop (`cx=15.5, cy=13.8, rx=13.0, ry=6.5`)
    for y in range(7, 21):
        for x in range(2, 30):
            d = ((x - cx) / 13.0) ** 2 + ((y - cy) / 6.5) ** 2
            if d <= 1.0:
                if d >= 0.88:
                    # Top rim edge: crisp sunlit front-left lip (`white[6]`), soft upper-back contour (`white[1]`)
                    if y < cy - 2.0:
                        base.px(x, y, rc("white", 1))
                    else:
                        base.px(x, y, rc("white", 6))
                else:
                    # Subtle woven damask linen texture in `white[5..6]` & `coolwhite[5]`
                    hh = hash2d(x, y, 701)
                    if x + y < 28 and hh % 4 != 0:
                        base.px(x, y, rc("white", 6))
                    elif hh % 5 == 0:
                        base.px(x, y, rc("coolwhite", 5))
                    else:
                        base.px(x, y, rc("white", 5))

    # 4. Tabletop Props (crisp 3/4 café still-life)
    # Soft contact shadows on white tablecloth under silver cake stand, teapot, and 2 cups
    base.ellipse(10.5, 14.5, 4.6, 1.8, rc("coolwhite", 2))
    base.ellipse(21.5, 13.5, 3.8, 1.6, rc("coolwhite", 2))
    base.ellipse(13.5, 18.0, 2.8, 1.2, rc("coolwhite", 2))
    base.ellipse(22.5, 17.5, 2.8, 1.2, rc("coolwhite", 2))

    # (A) Silver Pedestal Stand + Generous Strawberry Whipped-Cream Sponge Cake (`x=5..15, y=6..15`)
    # Pedestal foot & stem (`x=9..12, y=13..15`)
    base.hline(8, 13, 15, rc("steel", 2))
    base.hline(9, 12, 14, rc("steel", 5))
    base.px(10, 13, rc("steel", 4))
    base.px(11, 13, rc("steel", 2))
    # Silver cake platter rim (`x=5..15, y=11..13`)
    base.ellipse(10.0, 12.0, 5.0, 1.8, rc("steel", 2))
    base.ellipse(10.0, 11.5, 4.6, 1.4, rc("steel", 5))
    base.hline(7, 12, 12, rc("steel", 6))

    # Tall round sponge cake body (`x=6..14, y=7..11`) with golden sponge & whipped cream layers!
    # Sponge side cylinder (`y=8..11`) with visible cut wedge showing golden sponge + berry jam layer!
    for y in range(8, 12):
        for x in range(6, 15):
            if x in (6, 14):
                base.px(x, y, rc("cream", 1))
            elif y == 10:
                # Strawberry jam + golden sponge middle stripe!
                base.px(x, y, rc("red", 3) if x in (9, 10, 11) else rc("cream", 5))
            elif y == 9:
                base.px(x, y, rc("yellow", 5) if x in (9, 10) else rc("white", 6))
            elif y == 11:
                base.px(x, y, rc("cream", 4 if x < 11 else 3))
            else:
                base.px(x, y, rc("white", 6 if x < 12 else 5))

    # Fluffy snow-white whipped-cream top dome (`x=6..14, y=6..8`)
    base.hline(7, 13, 6, rc("white", 2))
    base.hline(7, 13, 7, rc("white", 6))
    base.hline(6, 14, 8, rc("white", 6))
    base.px(13, 7, rc("coolwhite", 4))
    base.px(14, 8, rc("coolwhite", 3))
    # Plump glossy crimson strawberries & mint leaf crowning the cake (`y=5..8`)
    for bx, by in ((8, 6), (10, 5), (12, 6), (9, 7), (11, 7)):
        base.px(bx, by, rc("red", 4))
    base.px(10, 6, rc("red", 5))  # berry specular highlight
    base.px(8, 7, rc("red", 3))
    base.px(12, 7, rc("red", 2))
    base.px(10, 4, rc("foliage", 4))  # fresh green mint/calyx leaf!
    base.px(7, 5, rc("red", 2))

    # (B) Blue-Rimmed White Porcelain Teapot (`x=17..26, y=6..13`)
    # Curved spout on left (`x=16..18, y=8..11`)
    base.px(16, 8, rc("blue", 2))
    base.px(16, 9, rc("white", 6))
    base.px(17, 9, rc("white", 6))
    base.px(17, 10, rc("coolwhite", 3))
    # Curved porcelain handle on right (`x=25..26, y=8..11`)
    base.px(25, 8, rc("blue", 3))
    base.px(26, 9, rc("white", 5))
    base.px(26, 10, rc("coolwhite", 2))
    base.px(25, 11, rc("blue", 2))
    # Plump porcelain belly (`x=18..24, y=7..13`)
    for y in range(7, 14):
        for x in range(18, 25):
            d = ((x - 21.0) / 3.6) ** 2 + ((y - 10.2) / 3.2) ** 2
            if d <= 1.0:
                if d > 0.78:
                    base.px(x, y, rc("coolwhite", 0 if x >= 22 or y >= 12 else 1))
                elif y == 10:
                    # Signature cobalt-blue porcelain floral band!
                    base.px(x, y, rc("blue", 4 if x < 22 else 2))
                elif x <= 20 and y <= 9:
                    base.px(x, y, rc("white", 6))
                elif x >= 23:
                    base.px(x, y, rc("coolwhite", 3))
                else:
                    base.px(x, y, rc("white", 5))
    # Domed blue-rimmed lid & golden finial (`x=19..23, y=5..7`)
    base.hline(19, 23, 7, rc("blue", 3))
    base.hline(20, 22, 6, rc("white", 6))
    base.px(21, 5, rc("yellow", 4))  # gold teapot knob!

    # (C) Two Porcelain Teacups on Saucers (elven_journey's cup at `x=11..16, y=15..18`, Fern's cup at `x=20..25, y=14..17`)
    for cup_x, cup_y in ((11, 15), (20, 14)):
        # Saucer (`6x3`)
        base.hline(cup_x, cup_x + 5, cup_y + 3, rc("coolwhite", 1))
        base.hline(cup_x, cup_x + 5, cup_y + 2, rc("white", 5))
        base.px(cup_x, cup_y + 2, rc("blue", 3))
        base.px(cup_x + 5, cup_y + 2, rc("blue", 2))
        # Cup body (`4x3`) + tiny right ear handle
        base.rect(cup_x + 1, cup_y, cup_x + 4, cup_y + 2, rc("white", 6))
        base.vline(cup_x + 4, cup_y, cup_y + 2, rc("coolwhite", 2))
        base.px(cup_x + 5, cup_y + 1, rc("white", 4))  # teacup handle
        # Fragrant amber-crimson Darjeeling tea surface inside 3/4 rim!
        base.px(cup_x + 2, cup_y, rc("red", 3))
        base.px(cup_x + 3, cup_y, rc("orange", 4))
        base.px(cup_x + 1, cup_y, rc("blue", 3))
        base.px(cup_x + 4, cup_y, rc("blue", 2))

    # Tiny silver pastry fork resting beside elven_journey's cup (`x=6..9, y=15..16`)
    base.hline(7, 9, 16, rc("steel", 4))
    base.px(6, 15, rc("steel", 6))

    # 5. 8-Frame Delicate Curling White Steam Wisps from Teapot Spout & Both Teacups
    frames: list[Canvas] = []
    # Delicate curling puff keyframes per emitter (dx, dy, ramp, idx) with airy spacing
    spout_wisps = [
        [(0, -1, "white", 6), (1, -3, "coolwhite", 5), (0, -5, "coolwhite", 4)],
        [(0, -2, "white", 6), (1, -4, "coolwhite", 5), (0, -6, "coolwhite", 3)],
        [(1, -1, "white", 6), (0, -3, "white", 6), (1, -5, "coolwhite", 4)],
        [(1, -2, "coolwhite", 5), (0, -4, "white", 5), (1, -6, "coolwhite", 3)],
        [(0, -1, "white", 6), (-1, -3, "coolwhite", 5), (0, -5, "coolwhite", 4)],
        [(0, -2, "white", 6), (-1, -4, "coolwhite", 4), (1, -6, "coolwhite", 3)],
        [(0, -1, "coolwhite", 5), (0, -3, "white", 6), (-1, -5, "coolwhite", 4)],
        [(1, -2, "white", 6), (0, -4, "coolwhite", 5), (0, -6, "coolwhite", 3)],
    ]
    cup_wisps = [
        [(0, -1, "white", 6), (-1, -3, "coolwhite", 4)],
        [(0, -2, "white", 6), (0, -4, "coolwhite", 3)],
        [(1, -1, "white", 6), (0, -3, "coolwhite", 5)],
        [(0, -2, "coolwhite", 5), (1, -4, "coolwhite", 3)],
        [(0, -1, "white", 6), (1, -3, "coolwhite", 4)],
        [(-1, -2, "white", 6), (0, -4, "coolwhite", 3)],
        [(0, -1, "coolwhite", 5), (-1, -3, "coolwhite", 5)],
        [(0, -2, "coolwhite", 4), (-1, -4, "coolwhite", 3)],
    ]
    for f in range(n_frames):
        cv = base.clone()
        # Teapot spout emitter at (17, 7)
        for dx, dy, r_name, r_idx in spout_wisps[f]:
            cv.px(17 + dx, 7 + dy, rc(r_name, r_idx))
        # Cup 1 emitter at (13, 14)
        for dx, dy, r_name, r_idx in cup_wisps[(f + 2) % n_frames]:
            cv.px(13 + dx, 14 + dy, rc(r_name, r_idx))
        # Cup 2 emitter at (22, 13)
        for dx, dy, r_name, r_idx in cup_wisps[(f + 5) % n_frames]:
            cv.px(22 + dx, 13 + dy, rc(r_name, r_idx))

        # Subtle glint on silver cake stand or golden teapot knob on frames 2 & 6
        if f in (2, 6):
            cv.px(21, 5, rc("yellow", 5))
            cv.px(8, 12, rc("white", 6))

        frames.append(cv)

    save_png_kit("bd-v4-sweet-tea-table", frames, rep_frame=2)


# ==============================================================================
# 5. bd-v4-exam-birdcage-pedestal (2x2 = 32x32px, 12 frames, land)
# ==============================================================================


def build_exam_birdcage_pedestal() -> None:
    """First-Class Mage Exam sanctuary plinth with ornate brass meteor_bird birdcage & 12f meteorite stone."""
    w, h, n_frames = 32, 32, 12
    base = Canvas(w, h)

    # 1. Grounded contact shadow (`y=26..31`)
    draw_ground_shadow(base, 15.5, 28.2, 13.8, 3.2, outer=rc("pavement", 1), inner=rc("ink", 0))

    # 2. Static Coursed Stone Sanctuary Altar Plinth (`y=15..30`)
    # Wide stepped bottom plinth (`x=2..29, y=26..29`)
    fill_ashlar(base, 2, 26, 29, 29, ramp="stone", base=3, course_h=3, block_w=7, seed=811, contour=True)
    base.hline(3, 28, 26, rc("stone", 5))

    # Main sanctuary altar body (`x=4..27, y=19..26`)
    fill_ashlar(base, 4, 19, 27, 26, ramp="stone", base=3, course_h=4, block_w=6, seed=823, contour=True)
    # Recessed sanctuary seal plaque on front face (`x=11..20, y=21..25`)
    base.rect(11, 21, 20, 25, rc("ibushi", 1))
    base.hline(12, 19, 25, rc("stone", 4))
    # Golden First-Class Mage Exam wing/crest relief inside plaque (`x=13..18, y=22..24`)
    base.hline(13, 18, 23, rc("yellow", 2))
    base.px(15, 22, rc("yellow", 4))
    base.px(16, 22, rc("yellow", 3))
    base.px(15, 24, rc("yellow", 2))
    base.px(16, 24, rc("yellow", 2))

    # Overhanging 3/4 sunlit stone altar tabletop (`x=3..28, y=14..19`)
    fill_stone_top(base, 3, 14, 28, 18, ramp="stone", base=5, slab_w=7, slab_h=3, seed=839)
    # Crisp cornice overhang shadow on y=19
    base.hline(4, 27, 19, rc("stone", 1))
    base.hline(3, 28, 18, rc("stone", 6))  # bright front altar lip
    base.px(3, 14, TRANSPARENT)
    base.px(28, 14, TRANSPARENT)
    base.px(4, 14, rc("stone", 1))
    base.px(27, 14, rc("stone", 1))

    # Touch of sanctuary moss at lower-left & lower-right plinth corners
    scatter_moss(base, 3, 25, 9, 29, density=4, seed=853, ramp="moss")
    scatter_moss(base, 23, 26, 28, 29, density=5, seed=857, ramp="moss")

    # Contact shadows of birdcage (`x=5..16, y=16..17`) & meteorite cradle (`x=18..26, y=16..17`) on altar top
    base.hline(6, 15, 17, rc("stone", 2))
    base.hline(18, 25, 17, rc("stone", 2))

    # 3. Left-Center Ornate Domed Brass Filigree Birdcage (`x=5..15, y=2..16`)
    # Dark sanctuary interior volume inside cage (`x=6..14, y=5..14`) so fine brass bars & meteor_bird pop!
    for y in range(5, 15):
        for x in range(6, 15):
            if y == 5 and x in (6, 14):
                continue
            if y == 6 and x in (6, 14):
                base.px(x, y, rc("yellow", 1))
                continue
            base.px(x, y, rc("ink", 1 if (x + y) % 2 == 0 else 0))

    # Molded brass cage base tray (`x=5..15, y=14..16`)
    base.hline(5, 15, 16, rc("yellow", 0))
    base.hline(5, 15, 15, rc("yellow", 3))
    base.hline(6, 14, 15, rc("yellow", 4))
    base.px(14, 15, rc("orange", 2))
    base.hline(5, 15, 14, rc("yellow", 2))
    base.hline(6, 13, 14, rc("yellow", 5))

    # Horizontal middle filigree waist ring (`y=9`)
    base.hline(5, 15, 9, rc("orange", 3))
    base.hline(6, 12, 9, rc("yellow", 4))
    base.px(5, 9, rc("yellow", 1))
    base.px(15, 9, rc("yellow", 0))

    # Ornate arched brass dome (`x=6..14, y=4..8`) + hanging ring finial (`x=9..11, y=1..3`)
    base.hline(8, 12, 4, rc("yellow", 4))
    base.px(7, 5, rc("yellow", 5))
    base.px(13, 5, rc("orange", 3))
    base.px(6, 6, rc("yellow", 4))
    base.px(14, 6, rc("yellow", 1))
    # Dome ribs
    base.line(8, 5, 7, 8, rc("yellow", 4))
    base.vline(10, 4, 8, rc("yellow", 5))
    base.line(12, 5, 13, 8, rc("orange", 3))
    # Top hanging finial ring (`x=9..11, y=1..3`)
    base.px(10, 1, rc("yellow", 4))
    base.px(9, 2, rc("yellow", 5))
    base.px(11, 2, rc("yellow", 2))
    base.px(10, 3, rc("yellow", 5))

    # Outer silhouette brass frame (`x=5` left sunlit, `x=15` right shaded, `y=7..14`)
    base.vline(5, 7, 14, rc("yellow", 2))
    base.vline(6, 7, 13, rc("yellow", 4))
    base.vline(14, 7, 13, rc("orange", 3))
    base.vline(15, 7, 14, rc("yellow", 0))
    # Central fine brass bars (`x=8, 10, 12`) drawn gently; bird sits at `x=8..12, y=10..13` behind front bar!

    # 4. Right-Front Raw Blue Meteorite Mana Stone (`운철 마력석`, `x=18..26, y=8..16`)
    # Dark meteoric iron pedestal cradle (`x=18..26, y=14..16`)
    base.hline(18, 26, 16, rc("kuro", 0))
    base.hline(18, 26, 15, rc("kuro", 2))
    base.hline(19, 23, 15, rc("kuro", 4))
    base.px(18, 14, rc("kuro", 3))
    base.px(26, 14, rc("kuro", 1))

    # Jagged faceted meteorite crystal silhouette (`x=19..25, y=8..15`)
    meteor_pts = [(22, 8), (24, 9), (25, 12), (25, 14), (19, 14), (19, 11), (20, 9)]
    base.poly(meteor_pts, rc("blue", 2))
    # Meteoric iron dark matrix crust at lower edges + outer dark blue contour
    base.line(19, 11, 20, 9, rc("navy", 1))
    base.line(20, 9, 22, 8, rc("blue", 1))
    base.line(22, 8, 24, 9, rc("navy", 0))
    base.line(24, 9, 25, 14, rc("navy", 0))
    base.px(19, 14, rc("kuro", 1))
    base.px(20, 14, rc("kuro", 2))
    base.px(24, 14, rc("kuro", 1))

    # 5. 12-Frame Arcane Meteorite Resonance, Golden Cage-Rune Glints & Perched meteor_bird Bird
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        pulse = 0.5 + 0.5 * math.sin(phase + 0.6)  # f=2 near high radiant peak (~0.98)

        # (A) Perched meteor_bird (meteoric bird, `x=8..13, y=10..13`) inside cage + fine front bar overlay
        # Tiny brass perch swing (`x=8..12, y=13`)
        cv.hline(8, 12, 13, rc("yellow", 3))
        # Subtle alert head-tilt on frames 4..6
        head_dy = -1 if f in (4, 5) else 0
        # Crimson tail feather on left (`x=8, y=12`), plump cream belly (`x=9..11, y=11..12`), crimson crest & wing
        cv.px(8, 12, rc("red", 4))
        cv.px(9, 12, rc("cream", 5))
        cv.px(10, 12, rc("cream", 6))
        cv.px(11, 12, rc("red", 3))
        cv.px(9, 11, rc("red", 4))   # folded crimson wing
        cv.px(10, 11, rc("cream", 5))
        # Head, crimson crest & tiny golden beak facing right toward meteorite (`x=10..12, y=10+head_dy`)
        hy = 10 + head_dy
        cv.px(10, hy, rc("red", 5))     # crimson meteor_bird crest!
        cv.px(11, hy, rc("red", 4))
        cv.px(11, hy + 1, rc("ink", 0)) # alert dark eye
        cv.px(12, hy + 1, rc("yellow", 5))  # tiny beak

        # Fine vertical brass cage bars in front (`x=8` upper & `x=10` & `x=12` spaced so meteor_bird stays readable!)
        cv.vline(8, 6, 8, rc("yellow", 4))
        cv.vline(8, 10, 11, rc("yellow", 3))
        cv.vline(10, 5, 8, rc("yellow", 5))
        cv.px(10, 13, rc("yellow", 4))
        cv.vline(12, 6, 8, rc("orange", 3))
        cv.vline(12, 12, 13, rc("orange", 3))

        # Golden binding-magic rune glints circling the brass cage (`12f` orbit)
        rune_ring = [
            (6, 8), (7, 5), (10, 4), (13, 5), (14, 8), (14, 11),
            (13, 14), (10, 14), (7, 14), (6, 11), (8, 9), (12, 9),
        ]
        rx, ry = rune_ring[f % len(rune_ring)]
        cv.px(rx, ry, rc("white", 6))
        rx2, ry2 = rune_ring[(f + 6) % len(rune_ring)]
        cv.px(rx2, ry2, rc("yellow", 5))

        # (B) Raw Blue Meteorite Mana Stone facets (`x=20..24, y=9..14`) pulsing with 12f resonance
        if pulse < 0.30:
            c_hi, c_mid, c_sh = rc("glass", 4), rc("blue", 3), rc("blue", 1)
        elif pulse < 0.70:
            c_hi, c_mid, c_sh = rc("glass", 5), rc("blue", 4), rc("blue", 2)
        else:
            c_hi, c_mid, c_sh = rc("white", 6), rc("glass", 6), rc("blue", 4)

        # Sunlit left-top crystal facet (`x=20..22, y=9..13`)
        cv.vline(20, 10, 13, c_mid)
        cv.vline(21, 9, 13, c_hi if pulse >= 0.70 else rc("glass", 5))
        cv.px(21, 10, c_hi)
        cv.px(22, 9, c_hi)
        # Central ridge & shaded right facet (`x=22..24, y=10..13`)
        cv.vline(22, 10, 13, rc("glass", 5 if pulse >= 0.50 else 4))
        cv.vline(23, 10, 13, c_mid)
        cv.vline(24, 11, 13, c_sh)

        # Altar stone top bounce light + sanctuary plaque golden resonance at high pulse
        if pulse >= 0.65:
            cv.hline(19, 25, 17, rc("glass", 5))
            cv.px(15, 22, rc("yellow", 5))
            cv.px(16, 23, rc("yellow", 4))

        # Orbiting azure mana motes rising from meteorite & linking toward birdcage
        mote_pos = [
            (22, 7), (21, 6), (20, 6), (18, 7), (17, 8), (16, 8),
            (24, 8), (25, 7), (24, 6), (23, 5), (22, 6), (23, 7),
        ]
        mx, my = mote_pos[f]
        cv.px(mx, my, rc("glass", 6 if f % 2 == 0 else 5))

        # Crisp star sparkle on peak resonance frames (including rep_frame=2!)
        if f in (2, 3):
            draw_sparkle(cv, 22, 9, 2 if f == 2 else 1, core=rc("white", 6), arm=rc("glass", 6))
        elif f == 8:
            draw_sparkle(cv, 10, 4, 1, core=rc("white", 6), arm=rc("yellow", 5))

        frames.append(cv)

    save_png_kit("bd-v4-exam-birdcage-pedestal", frames, rep_frame=2)


def build_all() -> None:
    build_golem_remnant()
    build_dragon_horn_skull()
    build_carriage_wreck()
    build_sweet_tea_table()
    build_exam_birdcage_pedestal()


if __name__ == "__main__":
    build_all()
