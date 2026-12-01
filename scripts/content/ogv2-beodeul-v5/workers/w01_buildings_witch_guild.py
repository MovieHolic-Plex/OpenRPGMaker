#!/usr/bin/env python3
"""Worker W01 — `beodeul-ogv2-v5` Carbon Medium 1-Pass Architectural & Palisade Suite.

Produces 5 sprites (Pack I-A Enterable World Buildings + Pack L Frontier Palisades):
1. `bd-v5-bld-witch-atelier`   (5x5 = 80x80px, 8f, door at cell (2,4) = x=32..47, y=64..79)
2. `bd-v5-bld-mercenary-guild` (6x5 = 96x80px, 8f, door at cell (3,4) = x=48..63, y=64..79)
3. `bd-v5-bld-frontier-inn`    (6x5 = 96x80px, 8f, door at cell (2,4) = x=32..47, y=64..79)
4. `bd-v5-palisade-wall-ew`    (3x2 = 48x32px, 1f static)
5. `bd-v5-palisade-wall-ns`    (1x3 = 16x48px, 1f static)

All colors strictly from `fable-city.json` (`pv=0, av=0, #000000=0px`), material-native
dark contours only, zero text/letters, and >=86% static 16x16 cells across 8f buildings.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

WORKERS_DIR = Path(__file__).resolve().parent
if str(WORKERS_DIR) not in sys.path:
    sys.path.insert(0, str(WORKERS_DIR))

from ogv2_craft_v5 import (  # noqa: E402
    Canvas,
    Color,
    draw_flame,
    draw_foliage_cluster,
    draw_ground_shadow,
    draw_sparkle,
    fill_ashlar,
    fill_stone_top,
    fill_wood_planks,
    hash2d,
    rc,
    save_png_kit,
    scatter_moss,
)


# ==============================================================================
# Shared 3/4 Architectural Roof, Gable, Timber & Prop Helpers
# ==============================================================================


def draw_pitched_shingle_roof(
    cv: Canvas,
    *,
    x_eave_l: int,
    x_eave_r: int,
    y_ridge: int,
    y_eave: int,
    top_inset: int = 7,
    ramp: str = "kawara",
    alt_ramp: str | None = None,
    course_h: int = 4,
    tile_w: int = 5,
    seed: int = 101,
) -> None:
    """Sculpt a steep 3/4 pitched roof plane with overlapping shingle courses,
    top-left directional daylight, weathered shingle accents, ridge crest, and eave lip.
    """
    span_y = max(1, y_eave - y_ridge)
    for y in range(y_ridge, y_eave + 1):
        t = (y - y_ridge) / span_y  # 0.0 at ridge -> 1.0 at eave
        inset = int(round((1.0 - t) * top_inset))
        xl = x_eave_l + inset
        xr = x_eave_r - inset
        course = (y - y_ridge) // max(2, course_h)
        ry = (y - y_ridge) % max(2, course_h)
        stagger = (tile_w // 2) if (course % 2 == 1) else 0

        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                # Rake edge contour in material's own darkest tone
                cv.px(x, y, rc(ramp, 0 if x == xr else 1))
                continue

            tx = (x - xl + stagger) // max(3, tile_w)
            rx = (x - xl + stagger) % max(3, tile_w)
            th = hash2d(tx, course, seed)
            ph = hash2d(x, y, seed + 19)

            use_ramp = ramp
            if alt_ramp and (th % 7 == 0):
                use_ramp = alt_ramp

            # Vertical gradient + top-left sunlight
            sun_bias = 1 if (x < xl + (xr - xl) * 2 // 5 and t < 0.72) else 0
            shade_bias = -1 if (x > xl + (xr - xl) * 3 // 4 or t > 0.86) else 0

            if ry == max(2, course_h) - 1:
                # Overlapping shingle bottom shadow line (scalloped tooth feel)
                idx = 1 if (rx in (0, tile_w - 1)) else 2 + (1 if sun_bias > 0 and (th & 1) else 0)
            elif rx == 0:
                # Side seam between shingles
                idx = 2 + shade_bias
            elif ry == 0:
                # Upper tucked shadow beneath course above, turning bright mid-shingle
                idx = 3 + sun_bias + shade_bias + ((th % 2) if rx > 1 else 0)
            else:
                idx = 4 + sun_bias + shade_bias + ((th % 3) - 1)
                if (ph & 15) == 0:
                    idx += 1
                elif (ph & 15) == 1:
                    idx -= 1

            cv.px(x, y, rc(use_ramp, idx))

    # Sculpted 3/4 ridge cap along y_ridge..y_ridge+2
    rx0 = x_eave_l + top_inset - 1
    rx1 = x_eave_r - top_inset + 1
    cv.hline(rx0, rx1, y_ridge - 1, rc(ramp, 1))
    for x in range(rx0, rx1 + 1):
        seg = (x - rx0) % 4
        cv.px(x, y_ridge, rc(ramp, 6 if seg in (1, 2) else 4))
        cv.px(x, y_ridge + 1, rc(ramp, 4 if seg != 0 else 2))
    cv.px(rx0 - 1, y_ridge, rc(ramp, 1))
    cv.px(rx1 + 1, y_ridge, rc(ramp, 0))

    # Crisp eave fascia & drip shadow
    cv.hline(x_eave_l, x_eave_r, y_eave, rc("darkwood", 2))
    cv.hline(x_eave_l + 1, x_eave_r - 1, y_eave + 1, rc("darkwood", 0))


def draw_gable_projection(
    cv: Canvas,
    *,
    cx: int,
    y_north_ridge: int,
    y_peak: int,
    y_base: int,
    half_w: int,
    roof_ramp: str = "kawara",
    wall_ramp: str = "cream",
    wall_base: int = 3,
    barge_ramp: str = "wood",
    stone_wall: bool = False,
    seed: int = 211,
) -> None:
    """Draw a 3/4 projecting front gable with mandatory North-receding ridge (`requireGableFront`),
    sunlit left roof cheek, shaded right roof cheek, double timber bargeboards, and gable tympanum.
    """
    span = max(1, y_base - y_peak)
    ridge_len = max(2, y_peak - y_north_ridge)

    # 1. North-receding 3/4 gable roof cheeks behind the front bargeboards
    for y in range(y_north_ridge, y_base):
        if y < y_peak:
            # Top ridge receding northward toward main roof ridge
            prog = (y - y_north_ridge) / max(1, ridge_len)
            hw = int(round(2 + prog * 3))
            for x in range(cx - hw, cx + hw + 1):
                if x < cx:
                    cv.px(x, y, rc(roof_ramp, 5 if (x + y) % 3 != 0 else 6))
                elif x == cx:
                    cv.px(x, y, rc(roof_ramp, 6))
                else:
                    cv.px(x, y, rc(roof_ramp, 3 if (x + y) % 3 != 0 else 2))
            cv.px(cx - hw - 1, y, rc(roof_ramp, 1))
            cv.px(cx + hw + 1, y, rc(roof_ramp, 0))
        else:
            t = (y - y_peak) / span
            outer_hw = int(round(t * (half_w + 3)))
            inner_hw = int(round(t * max(1, half_w - 2)))
            # Left sunlit roof cheek visible outside left bargeboard
            for x in range(cx - outer_hw, cx - inner_hw + 1):
                ry = (y - y_peak) % 3
                cv.px(x, y, rc(roof_ramp, 5 if ry != 2 else 3))
            cv.px(cx - outer_hw - 1, y, rc(roof_ramp, 1))
            # Right shaded roof cheek visible outside right bargeboard
            for x in range(cx + inner_hw, cx + outer_hw + 1):
                ry = (y - y_peak) % 3
                cv.px(x, y, rc(roof_ramp, 3 if ry != 2 else 1))
            cv.px(cx + outer_hw + 1, y, rc(roof_ramp, 0))

    # Vertical North-receding ridge spine (`requireGableFront` signature)
    for y in range(y_north_ridge, y_peak + 1):
        cv.px(cx - 1, y, rc(roof_ramp, 6))
        cv.px(cx, y, rc(roof_ramp, 5))
        cv.px(cx + 1, y, rc(roof_ramp, 2))

    # 2. Triangular gable wall face (tympanum)
    for y in range(y_peak + 2, y_base + 1):
        t = (y - (y_peak + 2)) / max(1, y_base - (y_peak + 2))
        hw = int(round(t * (half_w - 1)))
        for x in range(cx - hw, cx + hw + 1):
            if stone_wall:
                course = (y - y_peak) // 4
                ry = (y - y_peak) % 4
                stagger = 3 if (course & 1) else 0
                rx = (x - cx + 32 + stagger) % 6
                h = hash2d(x // 3, course, seed)
                idx = wall_base - 1 if (ry == 3 or rx == 0) else wall_base + (1 if ry == 0 else (h % 2))
                if x > cx + 2:
                    idx -= 1
                cv.px(x, y, rc(wall_ramp, idx))
            else:
                ph = hash2d(x, y, seed)
                idx = wall_base + (1 if x < cx - 1 else 0) - (1 if x > cx + 3 else 0)
                if (ph & 15) == 0:
                    idx -= 1
                cv.px(x, y, rc(wall_ramp, idx))
        # Under-bargeboard eave shadow inside tympanum
        if y < y_peak + 5:
            cv.hline(cx - hw, cx + hw, y, rc(barge_ramp, 1))

    # 3. Sculpted timber/stone diagonal bargeboards + king-post finial
    for y in range(y_peak, y_base + 1):
        t = (y - y_peak) / span
        dx = int(round(t * half_w))
        # Left rake
        cv.px(cx - dx - 1, y, rc(barge_ramp, 0))
        cv.px(cx - dx, y, rc(barge_ramp, 5 if y < y_base - 2 else 4))
        cv.px(cx - dx + 1, y, rc(barge_ramp, 3))
        cv.px(cx - dx + 2, y, rc(barge_ramp, 1))
        # Right rake
        cv.px(cx + dx - 2, y, rc(barge_ramp, 1))
        cv.px(cx + dx - 1, y, rc(barge_ramp, 2))
        cv.px(cx + dx, y, rc(barge_ramp, 4 if y < y_peak + 4 else 3))
        cv.px(cx + dx + 1, y, rc(barge_ramp, 0))

    # Finial spike at gable peak
    cv.vline(cx, y_peak - 3, y_peak + 2, rc(barge_ramp, 5))
    cv.px(cx - 1, y_peak - 1, rc(barge_ramp, 3))
    cv.px(cx + 1, y_peak - 1, rc(barge_ramp, 1))
    cv.px(cx, y_peak - 4, rc(barge_ramp, 1))


def draw_oak_beam_h(cv: Canvas, x0: int, x1: int, y: int, thickness: int = 3) -> None:
    """Horizontal dark-oak structural timber beam with sunlit top bevel."""
    cv.hline(x0, x1, y, rc("wood", 4))
    if thickness >= 2:
        cv.hline(x0, x1, y + 1, rc("wood", 2))
    if thickness >= 3:
        cv.hline(x0, x1, y + thickness - 1, rc("darkwood", 1))


def draw_oak_post_v(cv: Canvas, x: int, y0: int, y1: int, width: int = 3) -> None:
    """Vertical structural oak post with left catchlight and dark right edge."""
    cv.vline(x, y0, y1, rc("wood", 4))
    if width >= 2:
        cv.vline(x + 1, y0, y1, rc("wood", 2))
    if width >= 3:
        cv.vline(x + width - 1, y0, y1, rc("darkwood", 1))


def draw_mullioned_window(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    glow_ramp: str = "yellow",
    glow_idx: int = 4,
    frame_ramp: str = "wood",
    sill_ramp: str = "stone",
) -> None:
    """Framed medieval leaded/mullioned window with warm or arcane interior depth & stone sill."""
    cv.rect(x0, y0, x1, y1, rc(frame_ramp, 1))
    cv.hline(x0, x1, y0, rc(frame_ramp, 0))
    # Interior panes with subtle vertical warm falloff
    for y in range(y0 + 1, y1):
        t = (y - (y0 + 1)) / max(1, (y1 - 1) - (y0 + 1))
        for x in range(x0 + 1, x1):
            idx = glow_idx + (1 if (t < 0.45 and (x - x0) <= (x1 - x0) // 2) else 0)
            if t > 0.78:
                idx -= 1
            cv.px(x, y, rc(glow_ramp, idx))
    # Mullion crossbars
    mx = (x0 + x1) // 2
    my = (y0 + y1) // 2
    if x1 - x0 >= 6:
        cv.vline(mx, y0 + 1, y1 - 1, rc(frame_ramp, 1))
    if y1 - y0 >= 7:
        cv.hline(x0 + 1, x1 - 1, my, rc(frame_ramp, 1))
    # Specular glass catchlight in top-left pane
    cv.px(x0 + 2, y0 + 2, rc("white", 6) if glow_ramp != "yellow" else rc("yellow", 5))
    # Projecting stone sill + under-shadow
    cv.hline(x0 - 1, x1 + 1, y1, rc(sill_ramp, 5))
    cv.hline(x0 - 1, x1 + 1, y1 + 1, rc(sill_ramp, 1))


def draw_oak_barrel_3q(cv: Canvas, cx: int, top_y: int, w: int = 9, h: int = 11) -> None:
    """Plump 3/4 oak barrel with visible elliptical lid, curved staves, and twin iron hoops."""
    hw = w // 2
    # Barrel body staves
    for dy in range(2, h):
        y = top_y + dy
        bulge = 1 if (3 <= dy <= h - 3) else 0
        xl = cx - hw - bulge
        xr = cx + hw + bulge
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                cv.px(x, y, rc("wood", 0))
            elif dy in (4, h - 3):
                # Iron hoops
                rel = x - cx
                cv.px(x, y, rc("steel", 4 if rel < 0 else (3 if rel <= 1 else 1)))
            else:
                rel = x - cx
                idx = 5 if rel < -1 else (4 if rel <= 0 else (3 if rel <= 2 else 1))
                if (x - xl) % 3 == 0 and x > xl + 1:
                    idx = max(1, idx - 1)
                cv.px(x, y, rc("wood", idx))
    # 3/4 elliptical cedar top head
    cv.ellipse(cx, top_y + 2, hw, 2.0, rc("cedar", 4))
    cv.hline(cx - hw + 1, cx, top_y + 1, rc("cedar", 5))
    cv.ring_ellipse(cx, top_y + 2, hw + 0.4, 2.3, 1.0, rc("wood", 1))
    # Bottom contact rim
    cv.hline(cx - hw, cx + hw, top_y + h, rc("darkwood", 0))


def draw_curling_smoke_8f(
    cv: Canvas,
    *,
    origin_x: int,
    origin_y: int,
    x_min: int,
    x_max: int,
    y_max: int,
    frame_idx: int,
    seed: int = 307,
) -> None:
    """Looping 8-frame rising hearth/chimney smoke puffs strictly clamped to `[x_min..x_max, 0..y_max]`
    so adjacent 16x16 static roof cells never change across frames.
    """
    phase = (frame_idx / 8.0) % 1.0
    # 3 staggered cloudlets rising smoothly from origin_y up toward y=1 and drifting slightly right
    for i in range(3):
        t = (phase + i / 3.0) % 1.0  # 0.0 at chimney mouth -> 1.0 dissipating high
        cy = origin_y - t * (origin_y - 1.5)
        drift = t * 5.2 + math.sin((t * 2.0 + seed * 0.03) * math.pi) * 1.1
        cx = origin_x + drift
        if t < 0.25:
            rx, ry = 1.8 + t * 3.0, 1.4 + t * 1.8
        elif t < 0.72:
            rx, ry = 2.7 - (t - 0.25) * 1.2, 2.1 - (t - 0.25) * 0.8
        else:
            rx, ry = max(0.9, 2.1 - (t - 0.72) * 4.2), max(0.8, 1.7 - (t - 0.72) * 3.2)

        for y in range(max(0, int(math.floor(cy - ry - 1))), min(y_max, int(math.ceil(cy + ry + 1))) + 1):
            for x in range(max(x_min, int(math.floor(cx - rx - 1))), min(x_max, int(math.ceil(cx + rx + 1))) + 1):
                d = ((x - cx) / max(0.7, rx)) ** 2 + ((y - cy) / max(0.7, ry)) ** 2
                if d > 1.0:
                    continue
                if t > 0.82 and (x + y + frame_idx) % 2 == 1:
                    continue
                light = -(x - cx) * 0.6 - (y - cy) * 0.8
                if d > 0.72:
                    c = rc("ibushi", 3 if light < 0 else 5)
                elif light > 0.35:
                    c = rc("ibushi", 7 if t < 0.55 else 6)
                elif light > -0.35:
                    c = rc("ibushi", 5)
                else:
                    c = rc("ibushi", 4)
                cv.px(x, y, c)


# ==============================================================================
# 1. `bd-v5-bld-witch-atelier` (5x5 = 80x80px, 8 frames, door at (2,4))
# ==============================================================================


def build_witch_atelier() -> list[Canvas]:
    """Secluded woodland Witch's Atelier cottage (`80x80`, 8f, door at `x=32..47, y=64..79`)."""
    base = Canvas(80, 80)

    # Ground contact shadow & mossy woodland plinth (`y=72..79`)
    draw_ground_shadow(base, 40, 76, 36, 3.6, outer=rc("pavement", 1), inner=rc("ink", 0))
    base.rect(6, 73, 73, 76, rc("flagstone", 1))
    base.hline(6, 73, 77, rc("ink", 0))

    # 1. Fieldstone & Half-Timbered Cottage Facade (`x=7..72, y=43..75`)
    # Left alchemy stone wing (`x=7..31, y=44..75`)
    fill_ashlar(base, 7, 44, 31, 75, ramp="stone", base=3, course_h=5, block_w=7, seed=31)
    # Central & right half-timbered + stone wainscot cottage body (`x=30..72, y=44..75`)
    fill_ashlar(base, 30, 62, 72, 75, ramp="flagstone", base=3, course_h=4, block_w=7, seed=47)
    # Aged warm lime-plaster upper wall (`x=30..71, y=44..62`)
    for y in range(44, 63):
        for x in range(30, 72):
            ph = hash2d(x, y, 53)
            idx = 4 if x < 50 else 3
            if y < 47:
                idx = 2  # Eave shadow under roof overhang
            elif (ph & 13) == 0:
                idx -= 1
            elif (ph & 19) == 0:
                idx += 1
            base.px(x, y, rc("cream", idx))

    # Oak timber-framing posts, cross-girts & diagonal braces
    draw_oak_post_v(base, 7, 44, 75, 2)
    draw_oak_post_v(base, 29, 44, 75, 3)
    draw_oak_post_v(base, 48, 44, 75, 3)
    draw_oak_post_v(base, 60, 44, 75, 2)
    draw_oak_post_v(base, 70, 44, 75, 3)
    draw_oak_beam_h(base, 7, 72, 61, 2)
    # Diagonal brace on right herb bay
    base.line(51, 60, 59, 47, rc("wood", 3))
    base.line(51, 61, 59, 48, rc("darkwood", 1))

    # 2. Steep Asymmetrical 3/4 Slate & Wood-Shingle Roof (`y=14..46`)
    # Main cottage roof (`x=12..75, y=14..44`) + lower asymmetrical left witch-alcove sweep (`x=3..33, y=19..46`)
    draw_pitched_shingle_roof(
        base,
        x_eave_l=11,
        x_eave_r=75,
        y_ridge=14,
        y_eave=44,
        top_inset=8,
        ramp="kawara",
        alt_ramp="ibushi",
        course_h=4,
        tile_w=5,
        seed=109,
    )
    draw_pitched_shingle_roof(
        base,
        x_eave_l=3,
        x_eave_r=33,
        y_ridge=19,
        y_eave=46,
        top_inset=5,
        ramp="kawara",
        alt_ramp="wood",
        course_h=4,
        tile_w=5,
        seed=113,
    )
    # Weathered cedar patch shingles on right slope for woodland handmade charm
    fill_wood_planks(base, 53, 27, 60, 35, ramp="cedar", base=3, plank_size=3, vertical=True, seed=67)

    # 3. Tall Side Fieldstone Chimney (`x=60..72, y=9..46`) — static stone stack
    fill_ashlar(base, 61, 11, 71, 46, ramp="stone", base=3, course_h=4, block_w=5, seed=89)
    # Corbeled 3/4 stone chimney cap (`x=60..72, y=8..12`) with dark flue mouth
    fill_stone_top(base, 60, 8, 72, 11, ramp="stone", base=5, slab_w=5, slab_h=3, seed=91)
    base.rect(64, 9, 69, 10, rc("kuro", 0))
    base.hline(64, 69, 8, rc("stone", 2))
    # Chimney shadow cast onto roof right edge
    base.vline(72, 13, 44, rc("kuro", 1))

    # 4. Steep Projecting Witch Gable (`cx=39`, peak `y=18`, North-receding ridge `y=14..18`)
    draw_gable_projection(
        base,
        cx=39,
        y_north_ridge=14,
        y_peak=18,
        y_base=44,
        half_w=17,
        roof_ramp="kawara",
        wall_ramp="cream",
        wall_base=3,
        barge_ramp="wood",
        stone_wall=False,
        seed=131,
    )
    # Timber framing inside gable tympanum + Round leaded attic window (`cx=39, cy=33, r=5`)
    draw_oak_beam_h(base, 24, 54, 42, 3)
    # Timber braces + woven herbal moon-wreath charm above stone doorway (`x=31..47, y=45..53`)
    base.line(31, 53, 36, 45, rc("wood", 3))
    base.line(47, 53, 42, 45, rc("wood", 3))
    base.ring_ellipse(39.5, 49.5, 3.2, 3.0, 1.3, rc("foliage", 3))
    base.px(38, 47, rc("foliage", 5))
    base.px(41, 48, rc("pink", 4))
    base.px(39, 52, rc("glass", 5))
    base.px(39, 46, rc("straw", 5))
    base.disc(39, 33, 5.6, rc("stone", 1))
    base.disc(39, 33, 4.6, rc("stone", 4))
    base.disc(39, 33, 3.6, rc("glass", 2))
    base.disc(38.5, 32.5, 2.4, rc("teal", 4))
    base.px(38, 31, rc("glass", 6))
    # Leaded cross mullions in round attic window
    base.hline(36, 42, 33, rc("steel", 1))
    base.vline(39, 30, 36, rc("steel", 1))

    # 5. Lush Creeping Woodland Moss, Ivy & Moon-Herb Blossoms on Roof & Stonework
    draw_foliage_cluster(base, 14, 24, 5, ramp="foliage", seed=141)
    draw_foliage_cluster(base, 20, 31, 4, ramp="midori", seed=143)
    draw_foliage_cluster(base, 11, 37, 5, ramp="foliage", seed=149)
    draw_foliage_cluster(base, 55, 21, 4, ramp="moss", seed=151)
    scatter_moss(base, 5, 17, 30, 43, density=4, seed=157, ramp="moss")
    scatter_moss(base, 50, 18, 63, 42, density=6, seed=163, ramp="moss")
    scatter_moss(base, 7, 66, 30, 75, density=5, seed=167, ramp="moss")
    scatter_moss(base, 60, 36, 71, 46, density=5, seed=173, ramp="moss")
    # Trailing ivy vines hanging slightly below left eave + pale blue moon-flowers
    for vx, vy in ((9, 45), (10, 46), (14, 45), (15, 47), (21, 45)):
        base.px(vx, vy, rc("foliage", 2))
        base.px(vx, vy - 1, rc("foliage", 4))
    for fx, fy, fc in ((12, 23, rc("glass", 6)), (18, 30, rc("pink", 4)), (10, 36, rc("glass", 5))):
        base.px(fx, fy, fc)

    # 6. Arched Oak Front Door Centered at Cell `(2,4)` (`x=32..47, y=64..79`)
    # Dressed stone archway surround (`x=32..47, y=55..76`)
    for y in range(55, 77):
        for x in range(32, 48):
            dx = x - 39.5
            dy = y - 61.0
            if y < 61 and (dx * dx) / 64.0 + (dy * dy) / 38.0 > 1.0:
                continue
            stone_i = 5 if (x < 39 and y < 63) else (4 if (x + y) % 3 != 0 else 2)
            if x in (32, 47) or (y < 61 and (dx * dx) / 48.0 + (dy * dy) / 26.0 > 1.0):
                stone_i = 1
            base.px(x, y, rc("stone", stone_i))
    # Keystone at arch crown (`x=39..40, y=54..57`)
    base.rect(39, 54, 40, 57, rc("stone", 5))
    base.px(38, 55, rc("stone", 1))
    base.px(41, 55, rc("stone", 1))

    # Arched heavy oak door (`x=34..45, y=58..76`)
    for y in range(58, 77):
        for x in range(34, 46):
            dx = x - 39.5
            dy = y - 62.0
            if y < 62 and (dx * dx) / 34.0 + (dy * dy) / 18.0 > 1.0:
                continue
            if x in (34, 45) or y == 76:
                base.px(x, y, rc("darkwood", 0))
            elif (x - 34) % 3 == 0:
                base.px(x, y, rc("darkwood", 2))
            else:
                plank_shade = 4 if (x < 40 and y < 70) else 3
                base.px(x, y, rc("wood", plank_shade))
    # Wrought-iron strap hinges + small barred alchemy Judas-grille + brass ring handle
    base.hline(35, 39, 63, rc("steel", 2))
    base.hline(35, 39, 71, rc("steel", 2))
    base.px(39, 63, rc("steel", 4))
    base.px(39, 71, rc("steel", 4))
    base.rect(38, 60, 41, 61, rc("teal", 3))
    base.px(39, 60, rc("glass", 5))
    base.rect(42, 67, 43, 68, rc("yellow", 4))
    base.px(42, 69, rc("yellow", 2))

    # Mossy flagstone doorstep inside passable entrance cell `(2,4)` (`x=32..47, y=76..79`)
    fill_stone_top(base, 31, 76, 48, 78, ramp="stone", base=5, slab_w=6, slab_h=2, seed=181)
    base.hline(32, 47, 79, rc("stone", 1))
    base.px(33, 77, rc("moss", 3))
    base.px(46, 77, rc("moss", 2))

    # 7. Static Left Alchemy Window Frame (`x=14..25, y=49..62`) & Hanging Herb Bundles
    # Stone sill & outer timber window casing (inner panes `x=16..23, y=51..60` lie 100% in cell (1,3)!)
    base.rect(14, 49, 25, 61, rc("darkwood", 1))
    base.frame(14, 49, 25, 61, rc("stone", 1))
    base.hline(13, 26, 61, rc("stone", 5))
    base.hline(13, 26, 62, rc("stone", 1))
    # Wrought-iron lantern wall hook at `x=27..31, y=52..54`
    base.hline(27, 31, 53, rc("steel", 2))
    base.px(28, 52, rc("steel", 4))
    base.px(31, 54, rc("steel", 1))

    # Hanging dried herb bundles under right eaves (`x=50..59, y=45..53`)
    for bx, herb_ramp, hi in ((51, "pink", 4), (55, "midori", 5), (58, "yellow", 4)):
        base.vline(bx, 45, 47, rc("straw", 4))
        base.rect(bx - 1, 48, bx + 1, 51, rc("foliage", 2))
        base.px(bx - 1, 51, rc(herb_ramp, hi))
        base.px(bx, 52, rc(herb_ramp, hi))
        base.px(bx + 1, 50, rc(herb_ramp, max(1, hi - 1)))

    # Right window (`x=62..69, y=50..58`) + potted herbs, cauldron & witch broom (`x=50..72, y=64..77`)
    draw_mullioned_window(base, 62, 50, 69, 58, glow_ramp="teal", glow_idx=3, frame_ramp="wood")
    # Terracotta herb pots & wooden potion crate on right plinth
    fill_wood_planks(base, 51, 68, 59, 75, ramp="wood", base=3, plank_size=3, seed=191)
    # Glowing cyan/emerald apothecary flasks atop crate
    base.rect(52, 65, 54, 67, rc("glass", 5))
    base.px(53, 64, rc("straw", 4))
    base.px(52, 66, rc("teal", 4))
    base.rect(56, 65, 58, 67, rc("pink", 4))
    base.px(57, 64, rc("straw", 4))
    # Terracotta herb pot (`x=61..66, y=70..76`) + lush fern/herb tuft
    base.rect(61, 71, 66, 76, rc("brick", 4))
    base.hline(60, 67, 71, rc("brick", 5))
    base.frame(61, 71, 66, 76, rc("brick", 1))
    draw_foliage_cluster(base, 63, 69, 3, ramp="foliage", seed=197)
    base.px(62, 68, rc("pink", 4))
    # Leaning birch-twig witch broom (`x=68..72, y=60..76`)
    base.line(70, 60, 68, 70, rc("cedar", 4))
    base.poly([(66, 76), (71, 76), (69, 70), (67, 70)], rc("straw", 3))
    base.hline(67, 69, 71, rc("red", 3))
    base.vline(67, 72, 76, rc("straw", 5))
    base.vline(70, 72, 76, rc("straw", 1))

    # Left woodland mushroom cluster & mossy garden barrel (`x=8..25, y=65..76`)
    draw_oak_barrel_3q(base, 13, 65, w=8, h=10)
    draw_foliage_cluster(base, 22, 73, 3, ramp="moss", seed=199)
    # Red-capped amanita toadstools beside barrel
    base.rect(20, 74, 22, 75, rc("red", 4))
    base.px(21, 74, rc("white", 6))
    base.px(21, 76, rc("cream", 5))

    # 8. Build 8 Animated Frames — strictly confining pixel diffs to 3 cells:
    #    - Cell (4,0) `x=64..79, y=0..15`: Curling grey chimney smoke
    #    - Cell (1,3) `x=16..31, y=48..63` & (1,4) `x=25..31, y=64..65`:
    #      Glowing pale-cyan/teal alchemy window shimmer + swaying witch lantern!
    frames: list[Canvas] = []
    sway_offsets = [0, 1, 1, 0, 0, -1, -1, 0]
    shimmer_levels = [4, 5, 6, 5, 4, 3, 4, 5]

    for f in range(8):
        cv = base.clone()

        # (A) Pale-cyan / teal alchemy window panes (`x=16..24, y=50..60` inside cell (1,3))
        shim = shimmer_levels[f]
        for y in range(50, 61):
            for x in range(16, 25):
                dist = abs(x - 20) + abs(y - 55)
                if dist <= 2:
                    c = rc("glass", min(6, shim + 1))
                elif dist <= 5:
                    c = rc("teal", min(5, max(2, shim - 1)))
                else:
                    c = rc("glass", max(2, shim - 2))
                cv.px(x, y, c)
        # Bubbling alembic flask silhouette + arcane glint inside alchemy window
        cv.rect(19, 56, 21, 59, rc("teal", 1))
        cv.px(20, 55, rc("teal", 1))
        cv.px(20, 57 - (f % 3), rc("white", 6))
        # Window mullions over glass (`x=16..24, y=50..60`)
        cv.vline(20, 50, 60, rc("darkwood", 1))
        cv.hline(16, 24, 55, rc("darkwood", 1))
        if f in (1, 2, 6):
            draw_sparkle(cv, 18, 52, 1, core=rc("white", 6), arm=rc("glass", 5))

        # (B) Swaying witch lantern (`x=25..31, y=54..65`)
        dx = sway_offsets[f]
        lx = 28 + dx  # stays within x=27..29 -> lantern body x=25..31!
        cv.line(28, 54, lx, 56, rc("steel", 2))
        # Conical witch-hat iron lantern hood (`y=56..58`)
        cv.hline(lx - 2, lx + 2, 57, rc("steel", 2))
        cv.hline(lx - 1, lx + 1, 56, rc("steel", 4))
        cv.px(lx, 55, rc("steel", 1))
        # Glowing cyan/teal witchfire lantern cage (`y=58..62`)
        cv.rect(lx - 2, 58, lx + 2, 62, rc("teal", 3 if f % 2 == 0 else 4))
        cv.rect(lx - 1, 59, lx + 1, 61, rc("glass", 6 if f in (1, 2, 5) else 5))
        cv.px(lx, 60, rc("white", 6))
        cv.vline(lx - 2, 58, 62, rc("steel", 1))
        cv.vline(lx + 2, 58, 62, rc("steel", 0))
        # Pointed iron lantern finial (`y=63..65`)
        cv.hline(lx - 1, lx + 1, 63, rc("steel", 2))
        cv.px(lx, 64, rc("steel", 1))
        cv.px(lx, 65, rc("teal", 4 if f % 2 == 0 else 2))

        # (C) Curling grey chimney smoke strictly inside cell (4,0) (`x=64..79, y=0..15`)
        draw_curling_smoke_8f(
            cv,
            origin_x=66,
            origin_y=7,
            x_min=64,
            x_max=78,
            y_max=7,
            frame_idx=f,
            seed=313,
        )

        frames.append(cv)

    return frames


# ==============================================================================
# 2. `bd-v5-bld-mercenary-guild` (6x5 = 96x80px, 8 frames, door at (3,4))
# ==============================================================================


def build_mercenary_guild() -> list[Canvas]:
    """Unknown-Continent Frontier Mercenary & Adventurer Guild Hall (`96x80`, 8f, door at `(3,4)`)."""
    base = Canvas(96, 80)

    # Ground contact shadow & fortress granite foundation (`y=73..79`)
    draw_ground_shadow(base, 48, 76, 44, 3.6, outer=rc("pavement", 1), inner=rc("ink", 0))
    base.rect(5, 74, 90, 77, rc("ibushi", 1))
    base.hline(5, 90, 78, rc("ink", 0))

    # 1. Coursed Stone Ground-Floor Arcade (`x=6..89, y=52..76`)
    fill_ashlar(base, 6, 52, 89, 76, ramp="stone", base=3, course_h=5, block_w=8, seed=401)
    # Stone cornice belt between 1F stone arcade and 2F jettied timber hall
    fill_stone_top(base, 5, 50, 90, 52, ramp="stone", base=5, slab_w=8, slab_h=2, seed=409)

    # Heavy ashlar buttress piers dividing ground floor bays
    for px0 in (6, 41, 67, 86):
        fill_ashlar(base, px0, 52, px0 + 3, 76, ramp="ibushi", base=4, course_h=4, block_w=4, seed=419 + px0)

    # 2. Timber-Jettied Cream-Plaster & Oak-Beam Upper Story (`x=4..91, y=34..50`)
    for y in range(34, 50):
        for x in range(4, 92):
            ph = hash2d(x, y, 421)
            idx = 4 if x < 54 else 3
            if y <= 36:
                idx = 2  # Deep roof eave shadow
            elif (ph & 15) == 0:
                idx += 1
            elif (ph & 17) == 0:
                idx -= 1
            base.px(x, y, rc("cream", idx))

    # Oak timber framing, jetty corbels, posts & diagonal guildhall braces
    draw_oak_beam_h(base, 4, 91, 49, 2)
    draw_oak_beam_h(base, 4, 91, 34, 2)
    for cx_corbel in (8, 25, 42, 68, 88):
        base.rect(cx_corbel, 50, cx_corbel + 2, 53, rc("wood", 2))
        base.px(cx_corbel, 50, rc("wood", 4))
    for px_post in (4, 24, 41, 69, 89):
        draw_oak_post_v(base, px_post, 34, 50, 3)
    # Diagonal oak braces across 2F bays
    for bx0, bx1 in ((7, 12), (38, 33), (72, 77), (88, 83)):
        base.line(bx0, 48, bx1, 37, rc("wood", 3))
        base.line(bx0, 49, bx1, 38, rc("darkwood", 1))

    # 2F Warm-lit guildhall strategy & banquet windows
    draw_mullioned_window(base, 11, 38, 21, 47, glow_ramp="yellow", glow_idx=4, frame_ramp="wood")
    draw_mullioned_window(base, 28, 38, 37, 47, glow_ramp="orange", glow_idx=4, frame_ramp="wood")
    draw_mullioned_window(base, 74, 38, 85, 47, glow_ramp="yellow", glow_idx=4, frame_ramp="wood")

    # 3. Steep Slate/Terracotta Shingled Roof (`y=8..34`) + Grand Dormer Gable (`cx=55`)
    draw_pitched_shingle_roof(
        base,
        x_eave_l=2,
        x_eave_r=93,
        y_ridge=8,
        y_eave=34,
        top_inset=8,
        ramp="kawara",
        alt_ramp="ibushi",
        course_h=4,
        tile_w=5,
        seed=433,
    )
    # Bronze/gold finials on main roof ridge ends
    for rx_end in (10, 85):
        base.vline(rx_end, 5, 8, rc("yellow", 4))
        base.px(rx_end + 1, 6, rc("yellow", 2))

    # Left roof dormer window (`cx=22, y=14..28`) with North-receding mini ridge
    draw_gable_projection(
        base,
        cx=22,
        y_north_ridge=11,
        y_peak=15,
        y_base=28,
        half_w=7,
        roof_ramp="rooftile",
        wall_ramp="cream",
        wall_base=3,
        barge_ramp="wood",
        seed=439,
    )
    draw_mullioned_window(base, 19, 20, 25, 26, glow_ramp="yellow", glow_idx=4, frame_ramp="wood")

    # Grand Mercenary Guild Entrance Gable (`cx=55`, `x=38..72, y=10..34`, North-receding ridge `y=8..11`)
    draw_gable_projection(
        base,
        cx=55,
        y_north_ridge=8,
        y_peak=11,
        y_base=34,
        half_w=17,
        roof_ramp="rooftile",
        wall_ramp="cream",
        wall_base=4,
        barge_ramp="wood",
        seed=443,
    )
    # Timber framing + arched upper guildmaster window in grand gable (`cx=55, y=18..29`)
    draw_oak_beam_h(base, 40, 70, 32, 2)
    draw_mullioned_window(base, 50, 19, 60, 29, glow_ramp="yellow", glow_idx=4, frame_ramp="wood")

    # 4. Pictorial Heraldic Shield Crest Above Door: Crossed Silver Twinblades (`x=49..61, y=35..49`)
    # Heater shield silhouette (ZERO text/letters!)
    for y in range(35, 50):
        dy = y - 35
        hw = 6 if dy < 7 else max(0, int(round(6.0 * (1.0 - (dy - 6) / 8.5))))
        for x in range(55 - hw, 55 + hw + 1):
            is_border = (
                y == 35
                or x in (55 - hw, 55 + hw)
                or (dy >= 7 and abs(x - 55) >= hw - 1)
            )
            if is_border:
                base.px(x, y, rc("yellow", 4 if x <= 55 else 2))
            else:
                # Quartered crimson & royal-navy heraldic field
                q_red = (x < 55) ^ (y >= 42)
                base.px(x, y, rc("red" if q_red else "navy", 3 if x <= 55 else 2))
    # Crossed Silver Twinblades (`X` blades + golden crossguards & pommels)
    base.line(51, 37, 59, 45, rc("steel", 6))
    base.line(51, 38, 58, 45, rc("steel", 4))
    base.line(59, 37, 51, 45, rc("steel", 6))
    base.line(59, 38, 52, 45, rc("steel", 4))
    # Twinblade hilts & crossguards at bottom corners (`y=44..47`)
    for hx, dir_x in ((58, 1), (52, -1)):
        base.px(hx, 45, rc("yellow", 5))
        base.px(hx - dir_x, 46, rc("yellow", 4))
        base.px(hx + dir_x, 44, rc("yellow", 4))
        base.px(hx + dir_x, 46, rc("wood", 3))
    # Bright blade intersection glint
    base.px(55, 41, rc("white", 6))

    # 5. Double Oak Guild Doors Centered at Cell `(3,4)` (`x=48..63, y=56..77`)
    # Twin carved stone pilasters (`x=44..47` and `x=64..67`) + stone architrave lintel (`y=52..55`)
    fill_ashlar(base, 44, 53, 47, 76, ramp="stone", base=4, course_h=4, block_w=4, seed=457)
    fill_ashlar(base, 64, 53, 67, 76, ramp="stone", base=4, course_h=4, block_w=4, seed=461)
    fill_stone_top(base, 43, 52, 68, 55, ramp="stone", base=5, slab_w=6, slab_h=2, seed=463)

    # Double heavy oak doors (`x=48..63, y=56..77`: left leaf `48..55`, right leaf `56..63`)
    for y in range(56, 77):
        for x in range(48, 64):
            if x in (48, 63) or y == 56:
                base.px(x, y, rc("darkwood", 0))
            elif x in (55, 56):
                # Center meeting stile seam
                base.px(x, y, rc("darkwood", 1 if x == 55 else 0))
            else:
                plank = (x - 48) % 3
                shade = 4 if (x < 56 and y < 69) else 3
                if plank == 0:
                    shade -= 1
                base.px(x, y, rc("wood", shade))

    # Forged iron stud bands & twin brass ring knockers on double doors
    for sy in (59, 66, 73):
        base.hline(49, 54, sy, rc("steel", 2))
        base.hline(57, 62, sy, rc("steel", 2))
        for sx in (50, 53, 58, 61):
            base.px(sx, sy, rc("steel", 5))
    base.rect(53, 68, 54, 69, rc("yellow", 5))
    base.rect(57, 68, 58, 69, rc("yellow", 4))

    # Wide granite entrance steps inside passable cell `(3,4)` (`x=48..63, y=76..79`)
    fill_stone_top(base, 46, 76, 65, 78, ramp="stone", base=5, slab_w=6, slab_h=2, seed=467)
    base.hline(47, 64, 79, rc("stone", 1))

    # 6. Left Covered Request-Board Alcove (`x=9..30, y=54..75`) & Weapon Barrel (`x=32..40`)
    # Timber lean-to canopy roof over bounty board
    for y in range(53, 58):
        base.hline(8, 31, y, rc("wood", 5 - (y - 53) if y < 56 else 1))
    base.hline(8, 31, 53, rc("darkwood", 0))
    draw_oak_post_v(base, 9, 57, 76, 2)
    draw_oak_post_v(base, 29, 57, 76, 2)
    # Recessed dark-oak cork/plank noticeboard (`x=11..28, y=58..70`)
    fill_wood_planks(base, 11, 58, 28, 70, ramp="darkwood", base=3, plank_size=4, seed=479)
    # Pinned parchment quest slips with red/teal wax seals (pictorial rectangles only, ZERO text!)
    slips = [
        (13, 60, 16, 64, "cream", 5, "red"),
        (18, 59, 22, 64, "kinari", 5, "red"),
        (24, 60, 27, 65, "cream", 6, "teal"),
        (14, 66, 18, 69, "cream", 4, "orange"),
        (20, 65, 24, 69, "white", 5, "red"),
    ]
    for sx0, sy0, sx1, sy1, pr, pi, seal_r in slips:
        base.rect(sx0, sy0, sx1, sy1, rc(pr, pi))
        base.px(sx0 + 1, sy0 + 1, rc("stone", 2))
        base.px(sx1 - 1, sy1 - 1, rc(seal_r, 3))

    # Iron-hooped oak weapon barrel (`x=32..40, y=64..75`) bristling with swords & halberd
    base.line(34, 56, 35, 65, rc("steel", 5))  # Angled greatsword blade
    base.hline(33, 36, 59, rc("yellow", 4))    # Crossguard
    base.px(34, 57, rc("white", 6))
    base.line(38, 55, 37, 65, rc("wood", 4))   # Halberd shaft
    base.poly([(37, 54), (40, 56), (38, 59)], rc("steel", 5))
    base.line(32, 58, 34, 65, rc("steel", 4))  # Short sword
    base.hline(31, 34, 60, rc("yellow", 3))
    draw_oak_barrel_3q(base, 36, 65, w=8, h=10)

    # 7. Right Ground-Floor Arched Guild Window (`x=73..83, y=56..67`) & Iron-Bound Supply Chest
    draw_mullioned_window(base, 73, 56, 83, 66, glow_ramp="yellow", glow_idx=4, frame_ramp="steel")
    fill_wood_planks(base, 72, 70, 83, 76, ramp="wood", base=3, plank_size=3, seed=487)
    base.vline(74, 70, 76, rc("steel", 3))
    base.vline(81, 70, 76, rc("steel", 3))
    base.px(77, 73, rc("yellow", 4))

    # Iron wall torch brackets & dark soot/iron backplates flanking entrance (`x=44..46` & `x=65..67`)
    for tx in (45, 66):
        base.rect(tx - 1, 53, tx + 1, 61, rc("kuro", 1))
        base.vline(tx, 58, 62, rc("wood", 2))
        base.hline(tx - 1, tx + 1, 58, rc("steel", 4))
        base.hline(tx - 1, tx + 1, 59, rc("steel", 1))
        base.px(tx, 63, rc("steel", 1))

    # 8. Build 8 Animated Frames — twin wall torches strictly inside cells `(2,3)` & `(4,3)`!
    #    Cell (2,3) = `x=32..47, y=48..63`; Cell (4,3) = `x=64..79, y=48..63` -> 28/30 (93.3%) static!
    frames: list[Canvas] = []
    for f in range(8):
        cv = base.clone()
        # Subtle warm torchlight pulse on stone pilasters inside cells (2,3) & (4,3)
        pulse = 5 if f in (1, 2, 5) else 4
        cv.px(47, 56, rc("stone", pulse))
        cv.px(64, 56, rc("stone", pulse))

        # Left torch flame (`cx=45, base_y=57` -> stays within `x=42..47, y=49..58` = cell (2,3))
        draw_flame(cv, 45, 57, 4, 6, f, 8, style="fire", seed=501)
        # Right torch flame (`cx=65, base_y=57` -> stays within `x=64..69, y=49..58` = cell (4,3))
        draw_flame(cv, 66, 57, 4, 6, (f + 3) % 8, 8, style="fire", seed=509)

        frames.append(cv)

    return frames


# ==============================================================================
# 3. `bd-v5-bld-frontier-inn` (6x5 = 96x80px, 8 frames, door at (2,4))
# ==============================================================================


def build_frontier_inn() -> list[Canvas]:
    """Gritty Dark-Fantasy / Frontier Half-Timbered Wayside Inn & Tavern (`96x80`, 8f, door `(2,4)`)."""
    base = Canvas(96, 80)

    # Ground shadow & weathered wayside cobble plinth (`y=73..79`)
    draw_ground_shadow(base, 48, 76, 44, 3.6, outer=rc("pavement", 1), inner=rc("ink", 0))
    base.rect(5, 74, 90, 77, rc("flagstone", 1))
    base.hline(5, 90, 78, rc("ink", 0))

    # 1. Half-Timbered Plaster & Fieldstone Facade (`x=5..89, y=39..76`)
    # Fieldstone lower wainscot (`y=63..76`)
    fill_ashlar(base, 5, 63, 89, 76, ramp="flagstone", base=3, course_h=4, block_w=7, seed=601)
    # Gritty weathered wattle-and-daub plaster (`y=39..63`, `cream` + `straw` damp patches)
    for y in range(39, 64):
        for x in range(5, 90):
            ph = hash2d(x, y, 607)
            patch = hash2d(x // 4, y // 4, 613)
            if y <= 41:
                base.px(x, y, rc("cream", 1))
                continue
            use_straw = (patch % 6 == 0)
            idx = (3 if use_straw else 4) if x < 52 else 3
            if y > 58 or (ph & 13) == 0:
                idx -= 1
            elif (ph & 19) == 0:
                idx += 1
            base.px(x, y, rc("straw" if use_straw else "cream", idx))

    # Heavy oak half-timbered grid: posts, jetty sill, waist rail & curved braces
    draw_oak_beam_h(base, 5, 89, 51, 2)
    draw_oak_beam_h(base, 5, 89, 62, 2)
    for px_post in (5, 27, 51, 71, 87):
        draw_oak_post_v(base, px_post, 39, 76, 3)
    # Diagonal braces on upper story
    for x0, x1 in ((8, 14), (26, 20), (54, 60), (86, 80)):
        base.line(x0, 50, x1, 41, rc("wood", 3))
        base.line(x0, 51, x1, 42, rc("darkwood", 1))

    # 2. Warm Shingled 3/4 Pitched Wayside Roof (`y=12..40`, `wood`/`cedar`/`rooftile`)
    draw_pitched_shingle_roof(
        base,
        x_eave_l=2,
        x_eave_r=92,
        y_ridge=12,
        y_eave=40,
        top_inset=8,
        ramp="rooftile",
        alt_ramp="cedar",
        course_h=4,
        tile_w=5,
        seed=619,
    )
    scatter_moss(base, 5, 26, 24, 39, density=7, seed=631, ramp="moss")

    # 3. Brick & Stone Hearth Chimney on Right (`x=74..86, y=12..42`)
    fill_ashlar(base, 74, 15, 85, 42, ramp="brick", base=3, course_h=3, block_w=5, seed=641)
    # Stone quoins on chimney corners + corbeled brick chimney cap (`y=12..15`)
    for qy in range(16, 41, 6):
        base.rect(74, qy, 76, qy + 2, rc("stone", 4))
        base.rect(83, qy, 85, qy + 2, rc("stone", 2))
    fill_stone_top(base, 73, 12, 86, 15, ramp="brick", base=5, slab_w=5, slab_h=2, seed=643)
    base.rect(77, 13, 82, 14, rc("kuro", 0))
    base.vline(86, 16, 41, rc("kuro", 1))

    # 4. Steep Half-Timbered Inn Front Gable (`cx=39`, `y=14..40`, North-receding ridge `y=11..14`)
    draw_gable_projection(
        base,
        cx=39,
        y_north_ridge=11,
        y_peak=14,
        y_base=40,
        half_w=16,
        roof_ramp="rooftile",
        wall_ramp="cream",
        wall_base=3,
        barge_ramp="wood",
        seed=647,
    )
    draw_oak_beam_h(base, 25, 53, 38, 2)
    draw_mullioned_window(base, 34, 24, 44, 34, glow_ramp="yellow", glow_idx=4, frame_ramp="wood")

    # Right cosy guest dormer (`cx=63, y=19..34`)
    draw_gable_projection(
        base,
        cx=63,
        y_north_ridge=16,
        y_peak=19,
        y_base=34,
        half_w=8,
        roof_ramp="cedar",
        wall_ramp="cream",
        wall_base=3,
        barge_ramp="wood",
        seed=653,
    )
    draw_mullioned_window(base, 60, 25, 66, 32, glow_ramp="orange", glow_idx=4, frame_ramp="wood")

    # Upper guest-room windows (`x=11..22, y=42..49` and `x=56..68, y=42..49`)
    draw_mullioned_window(base, 11, 42, 22, 49, glow_ramp="yellow", glow_idx=4, frame_ramp="wood")
    draw_mullioned_window(base, 56, 42, 68, 49, glow_ramp="orange", glow_idx=4, frame_ramp="wood")
    # Half-timbered St. Andrew's X-bracing & diamond stud above recessed porch (`x=30..49, y=41..47`)
    draw_oak_post_v(base, 38, 40, 48, 3)
    base.line(30, 47, 37, 41, rc("wood", 3))
    base.line(30, 41, 37, 47, rc("wood", 3))
    base.line(41, 47, 49, 41, rc("wood", 3))
    base.line(41, 41, 49, 47, rc("wood", 3))

    # 5. Recessed Timber Porch & Arched Tavern Door at Cell `(2,4)` (`x=32..47, y=64..79`)
    # Projecting timber porch hood (`x=28..51, y=48..54`)
    for y in range(48, 54):
        inset = (53 - y) // 2
        base.hline(28 + inset, 51 - inset, y, rc("cedar", 5 - (y - 48) // 2))
    base.hline(28, 51, 53, rc("darkwood", 1))
    # Recessed dark porch shadow cavity (`x=30..49, y=54..76`) framed by oak porch posts
    base.rect(30, 54, 49, 76, rc("darkwood", 1))
    draw_oak_post_v(base, 29, 54, 76, 3)
    draw_oak_post_v(base, 48, 54, 76, 3)

    # Arched Tavern Door (`x=33..46, y=56..76`) with warm glowing fanlight!
    for y in range(56, 77):
        for x in range(33, 47):
            dx = x - 39.5
            dy = y - 61.0
            if y < 61 and (dx * dx) / 48.0 + (dy * dy) / 26.0 > 1.0:
                continue
            if x in (33, 46) or y == 76:
                base.px(x, y, rc("darkwood", 0))
            elif y < 61:
                # Warm amber fanlight window at top of tavern door
                base.px(x, y, rc("yellow", 5 if abs(dx) < 2.5 else 3))
            else:
                plank = (x - 33) % 3
                shade = 4 if (x < 40 and y < 70) else 3
                base.px(x, y, rc("wood", shade - (1 if plank == 0 else 0)))
    # Fanlight radial muntins + iron hinges + brass latch
    base.vline(39, 56, 60, rc("darkwood", 1))
    base.hline(34, 45, 61, rc("darkwood", 1))
    base.hline(34, 38, 65, rc("steel", 2))
    base.hline(34, 38, 72, rc("steel", 2))
    base.rect(43, 67, 44, 69, rc("yellow", 5))

    # Porch flagstone threshold steps in passable cell `(2,4)` (`x=32..47, y=76..79`)
    fill_stone_top(base, 30, 76, 49, 78, ramp="stone", base=5, slab_w=6, slab_h=2, seed=659)
    base.hline(31, 48, 79, rc("stone", 1))

    # 6. Warm Amber-Lit Mullioned Tavern Common-Room Bay Window (`x=55..83, y=54..66`)
    draw_mullioned_window(base, 55, 54, 83, 66, glow_ramp="yellow", glow_idx=4, frame_ramp="wood")
    # Extra vertical mullions + warm orange hearth glow & silhouettes of mugs inside tavern window
    for mx in (62, 69, 76):
        base.vline(mx, 55, 65, rc("wood", 1))
    for gx in (58, 65, 72, 79):
        base.rect(gx, 62, gx + 2, 64, rc("orange", 3))
        base.px(gx + 1, 61, rc("yellow", 5))
    # Wooden shutters flanking tavern window
    fill_wood_planks(base, 52, 54, 54, 65, ramp="cedar", base=3, plank_size=2, seed=661)
    fill_wood_planks(base, 84, 54, 86, 65, ramp="cedar", base=2, plank_size=2, seed=663)
    # Wayside bench under common-room window (`x=57..81, y=71..76`)
    base.rect(57, 71, 81, 72, rc("cedar", 4))
    base.hline(57, 81, 73, rc("wood", 1))
    for lx in (59, 70, 79):
        base.rect(lx, 73, lx + 1, 76, rc("darkwood", 1))

    # 7. Stacked Oak Ale Barrels Under Left Eaves (`x=7..26, y=56..76`)
    draw_mullioned_window(base, 10, 54, 21, 61, glow_ramp="orange", glow_idx=3, frame_ramp="wood")
    # Timber barrel skid + 2 bottom barrels (`cx=12`, `cx=21`) + 1 stacked top barrel (`cx=16`)
    base.hline(7, 26, 75, rc("darkwood", 2))
    draw_oak_barrel_3q(base, 12, 65, w=8, h=10)
    draw_oak_barrel_3q(base, 21, 65, w=8, h=10)
    draw_oak_barrel_3q(base, 16, 58, w=8, h=9)
    # Brass tap spigots on ale barrels
    base.px(12, 71, rc("yellow", 5))
    base.px(21, 71, rc("yellow", 5))

    # Wrought-iron sign arm bracket extending right of porch (`x=50..62, y=49..51` inside cell (3,3)!)
    base.hline(50, 62, 50, rc("steel", 3))
    base.hline(50, 62, 51, rc("steel", 1))
    base.line(50, 53, 54, 50, rc("steel", 2))
    base.px(62, 49, rc("steel", 4))

    # 8. Build 8 Animated Frames — strictly confining pixel diffs to 3 cells:
    #    - Cells (4,0) & (5,0) (`x=76..94, y=0..11`): Rising hearth smoke from right chimney
    #    - Cell (3,3) (`x=48..63, y=48..63`): Swaying wrought-iron ale-mug sign + warm lantern!
    #    -> 27/30 = 90.0% of all 16x16 cells are 100% static across all 8 frames!
    frames: list[Canvas] = []
    sign_sway = [0, 1, 1, 0, 0, -1, -1, 0]
    lantern_sway = [0, 1, 1, 1, 0, -1, -1, 0]

    for f in range(8):
        cv = base.clone()

        # (A) Hanging pictorial Ale-Mug Sign (`x=51..58, y=52..61` inside cell (3,3), ZERO text!)
        sdx = sign_sway[f]
        sx = 54 + sdx
        cv.px(53, 52, rc("steel", 3))
        cv.px(56, 52, rc("steel", 3))
        # Dark-oak framed tavern signboard (`7x8`px)
        cv.rect(sx - 3, 53, sx + 3, 60, rc("darkwood", 2))
        cv.frame(sx - 3, 53, sx + 3, 60, rc("wood", 0))
        # Pictorial foaming golden ale tankard + handle (ZERO text!)
        cv.rect(sx - 2, 55, sx, 59, rc("yellow", 4))
        cv.vline(sx - 2, 55, 59, rc("yellow", 5))
        cv.hline(sx - 2, sx, 54, rc("white", 6))  # Frothy white foam head
        cv.px(sx - 1, 55, rc("white", 5))
        cv.px(sx + 1, 56, rc("yellow", 3))        # Mug handle loop
        cv.px(sx + 1, 58, rc("yellow", 3))
        cv.px(sx + 2, 57, rc("yellow", 3))

        # (B) Swaying warm amber inn lantern (`x=59..63, y=52..62` inside cell (3,3))
        ldx = lantern_sway[f]
        lx = min(61, max(59, 60 + ldx))
        cv.line(60, 52, lx, 54, rc("steel", 2))
        cv.hline(lx - 1, lx + 1, 55, rc("steel", 3))
        cv.rect(lx - 1, 56, lx + 1, 59, rc("orange", 4 if f % 2 == 0 else 5))
        cv.px(lx, 57, rc("yellow", 5))
        cv.px(lx, 58, rc("white", 6) if f in (1, 2, 5) else rc("yellow", 4))
        cv.hline(lx - 1, lx + 1, 60, rc("steel", 1))
        cv.px(lx, 61, rc("steel", 0))

        # (C) Rising warm hearth smoke from right chimney (`x=76..94, y=0..11`)
        draw_curling_smoke_8f(
            cv,
            origin_x=79,
            origin_y=11,
            x_min=76,
            x_max=94,
            y_max=11,
            frame_idx=f,
            seed=677,
        )

        frames.append(cv)

    return frames


# ==============================================================================
# 4. `bd-v5-palisade-wall-ew` (3x2 = 48x32px, 1 frame static)
# ==============================================================================


def build_palisade_wall_ew() -> list[Canvas]:
    """Seamless-connectable Frontier horizontal log palisade wall (`48x32`, 1f static)."""
    cv = Canvas(48, 32)

    # Seamless ground contact shadow & earthen trench berm across full x=0..47
    cv.rect(0, 28, 47, 30, rc("pavement", 0))
    cv.hline(0, 47, 31, rc("ink", 0))

    # 12 thick vertical debarked & barked timber logs (`4px` pitch across `x=0..47`)
    tip_heights = [3, 2, 4, 2, 3, 2, 3, 4, 2, 3, 2, 3]
    peeled_logs = {2, 7, 10}  # Occasional partially debarked heartwood logs

    for i in range(12):
        x0 = i * 4
        tip_y = tip_heights[i]
        collar_y = tip_y + 6  # Conical sharpened tip spans tip_y..collar_y (`y=2..9`)
        is_peeled = i in peeled_logs
        shaft_ramp = "cedar" if is_peeled else "wood"

        # 1. Sharpened conical tip (`cedar[2..6]`) showing clear 3/4 top bevels
        for y in range(tip_y, collar_y + 1):
            dy = y - tip_y
            if dy == 0:
                cv.px(x0 + 1, y, rc("cedar", 6))
                cv.px(x0 + 2, y, rc("cedar", 4))
            elif dy == 1:
                cv.px(x0 + 1, y, rc("cedar", 6))
                cv.px(x0 + 2, y, rc("cedar", 5))
                cv.px(x0 + 3, y, rc("cedar", 2))
            elif dy <= 3:
                cv.px(x0, y, rc("cedar", 2))
                cv.px(x0 + 1, y, rc("cedar", 6))
                cv.px(x0 + 2, y, rc("cedar", 4))
                cv.px(x0 + 3, y, rc("cedar", 2))
            else:
                # Broadened 3/4 cone base meeting bark collar
                cv.px(x0, y, rc("cedar", 4))
                cv.px(x0 + 1, y, rc("cedar", 5))
                cv.px(x0 + 2, y, rc("cedar", 3))
                cv.px(x0 + 3, y, rc("cedar", 1))

        # Crisp V-cut axe bevel transition from debarked cone to barked trunk
        cv.px(x0, collar_y, rc("wood", 1))
        cv.px(x0 + 1, collar_y + 1, rc("wood", 2))
        cv.px(x0 + 2, collar_y + 1, rc("wood", 1))
        cv.px(x0 + 3, collar_y, rc("darkwood", 0))

        # 2. Cylindrical barked vertical log shaft (`y=collar_y+1 .. 27`)
        for y in range(collar_y + 1, 28):
            gh = hash2d(i, y, 701)
            # Column 0: sunlit left contour / inter-log groove
            c0_idx = 3 if (y % 5 != 0) else 2
            # Column 1: sunlit top-left cylinder highlight
            c1_idx = 5 if not is_peeled else 4
            if (gh & 7) == 0:
                c1_idx -= 1
            # Column 2: mid bark grain face
            c2_idx = 3 + (1 if (gh & 11) == 0 else 0)
            if (gh & 13) == 0:
                c2_idx -= 1
            # Column 3: deep right shadow & inter-log crevice
            c3_idx = 0 if (y > collar_y + 2) else 1

            cv.px(x0, y, rc(shaft_ramp, c0_idx))
            cv.px(x0 + 1, y, rc(shaft_ramp, c1_idx))
            cv.px(x0 + 2, y, rc(shaft_ramp, c2_idx))
            cv.px(x0 + 3, y, rc("darkwood" if not is_peeled else "wood", c3_idx))

        # Occasional wood knot detail
        if i in (1, 5, 9):
            ky = 18 + (i % 3)
            cv.px(x0 + 1, ky, rc("darkwood", 2))
            cv.px(x0 + 2, ky, rc("wood", 4))

    # 3. Twin Horizontal Timber Cross-Rails + Hemp Rope & Iron Lashings (`y=12..15` & `y=21..24`)
    for ry in (12, 21):
        # Horizontal split-timber waling rail (`3px` tall, seamless `x=0..47`)
        cv.hline(0, 47, ry, rc("cedar", 5))
        cv.hline(0, 47, ry + 1, rc("wood", 3))
        cv.hline(0, 47, ry + 2, rc("darkwood", 1))
        # Cast drop shadow directly beneath rail
        cv.hline(0, 47, ry + 3, rc("darkwood", 0))

        # Alternating hemp rope X-lashings (`straw[2..5]`) & forged iron brackets (`steel[1..5]`)
        for i in range(12):
            x0 = i * 4
            if i % 3 == 1:
                # Riveted forged-iron strap clamp
                cv.rect(x0 + 1, ry, x0 + 2, ry + 2, rc("steel", 3))
                cv.px(x0 + 1, ry, rc("steel", 5))
                cv.px(x0 + 2, ry + 2, rc("steel", 1))
            else:
                # Criss-cross hemp rope binding over each log
                cv.px(x0 + 1, ry, rc("straw", 5))
                cv.px(x0 + 2, ry + 1, rc("straw", 4))
                cv.px(x0 + 1, ry + 2, rc("straw", 3))
                cv.px(x0 + 2, ry, rc("straw", 3))
                cv.px(x0 + 2, ry + 2, rc("straw", 2))

    # 4. Grounded Earthen Mound, Wedged Base Stones & Moss Tufts (`y=26..29`)
    for x in range(48):
        h = hash2d(x, 27, 733)
        cv.px(x, 27, rc("soil", 3 + (h % 2)))
        cv.px(x, 28, rc("soil", 1 + (h % 2)))
        if x % 7 in (2, 3, 4):
            # Wedged fieldstone bracing log foot
            cv.px(x, 26, rc("stone", 4 if x % 7 == 2 else 3))
            cv.px(x, 27, rc("stone", 2))
        elif x % 11 == 0:
            cv.px(x, 26, rc("moss", 3))
            cv.px(x, 27, rc("moss", 1))

    return [cv]


# ==============================================================================
# 5. `bd-v5-palisade-wall-ns` (1x3 = 16x48px, 1 frame static)
# ==============================================================================


def build_palisade_wall_ns() -> list[Canvas]:
    """Matching vertical side-boundary log palisade (`16x48`, 1f static, 100% N-S seamless).

    Sculpts a staggered double-file of 12 sharpened vertical frontier logs (`4px` N-S pitch
    across `y=0..47`, modulo-wrapped so `y=47 -> y=0` tiles seamlessly with zero seam!).
    """
    cv = Canvas(16, 48)

    # Continuous directional contact shadow along right ground edge (`x=12..13, y=0..47`)
    for y in range(48):
        cv.px(12, y, rc("pavement", 0))
        cv.px(13, y, rc("ink" if y % 2 == 0 else "pavement", 0))

    # Grounded earthen trench & dark timber core (`x=3..11, y=0..47`)
    for y in range(48):
        cv.px(2, y, rc("soil", 2 if (y % 5) else 3))
        cv.rect(3, y, 11, y, rc("darkwood", 1))

    # Draw on a 96px tall scratch buffer (`2x` period) and crop `y=48..95` so N-S wrap is 100% seamless!
    tall = Canvas(16, 96)
    for y in range(96):
        tall.buf[y] = cv.buf[y % 48][:]

    # 12 posts per 48px (`4px` pitch) -> 24 posts across 96px, drawn North-to-South (`i=0..23`)
    for i in range(24):
        idx_mod = i % 12
        y_tip = i * 4 - 2
        # Staggered left/right double-rank frontier stakes (`cx=6` vs `cx=8`, each `5px` diameter)
        cx = 6 if (idx_mod % 2 == 0) else 8
        is_peeled = idx_mod in (2, 7, 10)
        shaft_ramp = "cedar" if is_peeled else "wood"

        # 1. Vertical barked timber flank (`y_tip+5 .. y_tip+11`) overlapped by next stake south
        for dy in range(5, 12):
            y = y_tip + dy
            if not (0 <= y < 96):
                continue
            gh = hash2d(idx_mod, dy, 811)
            tall.px(cx - 2, y, rc("wood", 2 if idx_mod % 2 == 0 else 1))
            tall.px(cx - 1, y, rc(shaft_ramp, 5 if (gh & 3) else 4))
            tall.px(cx, y, rc(shaft_ramp, 4 if (gh & 5) else 3))
            tall.px(cx + 1, y, rc(shaft_ramp, 2))
            tall.px(cx + 2, y, rc("darkwood", 0))

        # 2. Crisp sharpened conical spike + 3/4 circular axe-cut collar (`dy=0..4`)
        #    Matches `palisade-wall-ew` conical pointed stakes (`1px -> 3px -> 5px`)!
        cone_rows = [
            # (dy, [(dx, ramp, shade), ...])
            (0, [(0, "cedar", 6)]),
            (1, [(-1, "cedar", 5), (0, "cedar", 6), (1, "cedar", 3)]),
            (2, [(-2, "wood", 1), (-1, "cedar", 6), (0, "cedar", 5), (1, "cedar", 3), (2, "darkwood", 0)]),
            (3, [(-2, "cedar", 4), (-1, "cedar", 5), (0, "cedar", 4), (1, "cedar", 2), (2, "darkwood", 1)]),
            (4, [(-2, "wood", 2), (-1, "wood", 3), (0, "cedar", 3), (1, "wood", 1), (2, "darkwood", 0)]),
        ]
        for dy, pixels in cone_rows:
            y = y_tip + dy
            if 0 <= y < 96:
                # Subtle dark rim behind cone tip so each overlapping stake pops clearly
                if dy == 0 and y - 1 >= 0:
                    tall.px(cx, y - 1, rc("darkwood", 0))
                for dx, r_name, r_idx in pixels:
                    tall.px(cx + dx, y, rc(r_name, r_idx))

    # 3. Continuous N-S Side Waling Rails (`x=3` sunlit left rail, `x=11` shaded right rail) + Rope/Iron Lashings
    for y in range(96):
        ym = y % 48
        # Outer split-timber side rails clamping the staggered stakes
        tall.px(3, y, rc("cedar", 4 if (ym % 4 != 0) else 3))
        tall.px(2, y, rc("wood", 1))
        tall.px(11, y, rc("wood", 2 if (ym % 4 != 0) else 1))
        tall.px(12, y, rc("darkwood", 0))

    # Periodic hemp rope bindings (`straw[2..5]`) & forged iron clamps (`steel[1..5]`) every 8px (divides 48!)
    for band_idx in range(12):
        by = band_idx * 8 + 4
        if (band_idx % 3) == 1:
            # Forged iron side-clamp strap
            for y in (by, by + 1):
                if 0 <= y < 96:
                    tall.px(3, y, rc("steel", 5 if y == by else 3))
                    tall.px(4, y, rc("steel", 4 if y == by else 2))
                    tall.px(10, y, rc("steel", 2))
                    tall.px(11, y, rc("steel", 1))
        else:
            # Criss-cross hemp cordage lashing across side rails & outer stakes
            if 0 <= by < 96:
                tall.px(3, by, rc("straw", 5))
                tall.px(4, by, rc("straw", 4))
                tall.px(5, by, rc("straw", 3))
                tall.px(10, by, rc("straw", 3))
                tall.px(11, by, rc("straw", 2))
            if 0 <= by + 1 < 96:
                tall.px(3, by + 1, rc("straw", 4))
                tall.px(4, by + 1, rc("straw", 5))
                tall.px(11, by + 1, rc("straw", 2))

    # Wedged fieldstones & moss along left base (`x=2..3`) at seamless positions within 0..47
    for sy in (6, 22, 38):
        for off in (0, 48):
            tall.px(2, sy + off, rc("stone", 4))
            tall.px(2, sy + 1 + off, rc("stone", 2))
    for my in (14, 31):
        for off in (0, 48):
            tall.px(2, my + off, rc("moss", 3))

    # Copy middle/lower seamless 48px period (`y=48..95`) back into `cv`
    for y in range(48):
        cv.buf[y] = tall.buf[48 + y][:]

    return [cv]


def _assert_cell_dedup(kit_id: str, frames: list[Canvas], min_static_ratio: float = 0.85) -> None:
    """Guarantee >=85% of 16x16 cells are 100% static across all frames for `bake_beodeul_v5.py`."""
    if len(frames) <= 1:
        return
    gw, gh = frames[0].w // 16, frames[0].h // 16
    static_cells = 0
    total_cells = gw * gh
    for cy in range(gh):
        for cx in range(gw):
            ref = [
                frames[0].buf[cy * 16 + dy][cx * 16 + dx]
                for dy in range(16)
                for dx in range(16)
            ]
            if all(
                [f.buf[cy * 16 + dy][cx * 16 + dx] for dy in range(16) for dx in range(16)] == ref
                for f in frames[1:]
            ):
                static_cells += 1
    ratio = static_cells / total_cells
    if ratio < min_static_ratio:
        raise AssertionError(
            f"{kit_id}: static 16x16 cell ratio {ratio:.1%} ({static_cells}/{total_cells}) < {min_static_ratio:.0%}"
        )
    print(f"[ogv2-v5]    static-cells {kit_id:28s}: {static_cells:2d}/{total_cells:2d} ({ratio:.1%})")


def build_all() -> None:
    witch_frames = build_witch_atelier()
    _assert_cell_dedup("bd-v5-bld-witch-atelier", witch_frames, 0.85)
    save_png_kit("bd-v5-bld-witch-atelier", witch_frames, rep_frame=2)

    guild_frames = build_mercenary_guild()
    _assert_cell_dedup("bd-v5-bld-mercenary-guild", guild_frames, 0.85)
    save_png_kit("bd-v5-bld-mercenary-guild", guild_frames, rep_frame=2)

    inn_frames = build_frontier_inn()
    _assert_cell_dedup("bd-v5-bld-frontier-inn", inn_frames, 0.85)
    save_png_kit("bd-v5-bld-frontier-inn", inn_frames, rep_frame=2)

    pal_ew = build_palisade_wall_ew()
    save_png_kit("bd-v5-palisade-wall-ew", pal_ew, rep_frame=0)

    pal_ns = build_palisade_wall_ns()
    save_png_kit("bd-v5-palisade-wall-ns", pal_ns, rep_frame=0)


if __name__ == "__main__":
    build_all()
