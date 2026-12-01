#!/usr/bin/env python3
"""Worker W04 — Pack J-B: Monster Cave Lair, Natural Crag Arch, Walkable Bridges & Jetty.

Sprites generated (`beodeul-ogv2-v5`, locked 100% to `fable-city.json`, `pv=0, av=0, black=0`):
1. `bd-v5-cliff-cave-lair`    (4x3 = 64x48px, 8f, land, entrance at `(2,2)` = `x=32..47, y=32..47`)
2. `bd-v5-crag-arch-overpass` (4x3 = 64x48px, 1f, land, walk-through at `(1,2),(2,2)`, open `x=17..46, y=26..47`)
3. `bd-v5-bridge-stone-ew`    (4x3 = 64x48px, 1f, bridge, 100% opaque deck `x=0..63, y=16..31`)
4. `bd-v5-bridge-rope-ns`     (3x4 = 48x64px, 1f, bridge, 100% opaque deck `x=16..31, y=0..63`)
5. `bd-v5-wooden-jetty-pier`  (3x2 = 48x32px, 1f, pier,   100% opaque deck `x=0..47, y=0..15`)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from ogv2_craft_v5 import (  # noqa: E402
    TRANSPARENT,
    Canvas,
    Color,
    draw_ground_shadow,
    hash2d,
    rc,
    save_png_kit,
    scatter_moss,
)


# ==============================================================================
# Shared Crag & Timber Micro-Sculpting Helpers
# ==============================================================================


def _fill_crag_strata(
    cv: Canvas,
    pts: list[tuple[float, float]],
    *,
    ramp: str = "stone",
    shade_ramp: str = "ibushi",
    base_idx: int = 3,
    dip_num: int = 1,
    dip_den: int = 4,
    seed: int = 19,
    sun_x_split: int = 38,
) -> None:
    """Fill an angular polygon with tilted 3/4 geological rock strata, fractures & bevels."""
    mask = Canvas(cv.w, cv.h)
    mask.poly(pts, rc("white", 6))
    xs_all = [int(p[0]) for p in pts]
    ys_all = [int(p[1]) for p in pts]
    xmin, xmax = max(0, min(xs_all) - 1), min(cv.w - 1, max(xs_all) + 1)
    ymin, ymax = max(0, min(ys_all) - 1), min(cv.h - 1, max(ys_all) + 1)

    for y in range(ymin, ymax + 1):
        for x in range(xmin, xmax + 1):
            if mask.get(x, y)[3] == 0:
                continue
            top_edge = mask.get(x, y - 1)[3] == 0
            bot_edge = mask.get(x, y + 1)[3] == 0
            left_edge = mask.get(x - 1, y)[3] == 0
            right_edge = mask.get(x + 1, y)[3] == 0

            use_ramp = shade_ramp if x >= sun_x_split else ramp
            strata_y = y + (x * dip_num) // max(1, dip_den)
            band = strata_y // 5
            band_rem = strata_y % 5
            bh = hash2d(x // 6, band, seed)
            ph = hash2d(x, y, seed + 23)

            if bot_edge or right_edge:
                cv.px(x, y, rc(use_ramp, 0))
                continue
            if left_edge or top_edge:
                edge_i = 1 if (top_edge and x < sun_x_split) else 0
                cv.px(x, y, rc(use_ramp, edge_i))
                continue

            # Inner 1px sunlit top lip right below upper contour
            if mask.get(x, y - 2)[3] == 0 and x < sun_x_split + 4:
                cv.px(x, y, rc(ramp, min(6, base_idx + 2)))
                continue

            # Bedding plane fissure & sunlit step directly beneath fissure
            if band_rem == 0:
                idx = max(1, base_idx - 2 + (1 if (ph & 7) == 0 else 0))
            elif band_rem == 1 and x < sun_x_split:
                idx = min(6, base_idx + 1 + (1 if (bh % 3 == 0) else 0))
            else:
                idx = base_idx + ((bh % 3) - 1)
                if (ph & 11) == 0:
                    idx += 1
                elif (ph & 13) == 1:
                    idx -= 1

            # Stepped vertical crag cracks
            crack_x = (band * 5 + (bh % 5)) % 9
            if (x + band * 3) % 9 == crack_x and band_rem in (2, 3, 4) and (ph & 3) != 0:
                idx = max(1, idx - 2)

            if x >= sun_x_split + 6:
                idx = max(1, idx - 1)

            cv.px(x, y, rc(use_ramp, idx))


def _fill_crag_ledge_top(
    cv: Canvas,
    pts: list[tuple[float, float]],
    *,
    ramp: str = "stone",
    base_idx: int = 5,
    seed: int = 37,
) -> None:
    """Sculpt a bright 3/4 horizontal mountain rock shelf/ledge top plane."""
    mask = Canvas(cv.w, cv.h)
    mask.poly(pts, rc("white", 6))
    for y in range(cv.h):
        for x in range(cv.w):
            if mask.get(x, y)[3] == 0:
                continue
            top_e = mask.get(x, y - 1)[3] == 0
            bot_e = mask.get(x, y + 1)[3] == 0
            left_e = mask.get(x - 1, y)[3] == 0
            right_e = mask.get(x + 1, y)[3] == 0
            ph = hash2d(x, y, seed)
            bh = hash2d(x // 5, y // 3, seed + 7)
            if top_e or left_e:
                cv.px(x, y, rc(ramp, 1))
            elif right_e:
                cv.px(x, y, rc(ramp, 1))
            elif bot_e:
                # Sunlit front-edge cornice lip of 3/4 rock shelf
                cv.px(x, y, rc(ramp, min(6, base_idx + 1)))
            else:
                if (x + y * 2) % 9 == 0 and (ph & 3) == 0:
                    idx = base_idx - 1
                else:
                    idx = base_idx + (1 if (bh % 3 == 0 or (ph & 7) == 0) else 0)
                    if x > cv.w * 2 // 3 and (ph & 3) != 0:
                        idx -= 1
                cv.px(x, y, rc(ramp, idx))


def _draw_alpine_turf_mat(cv: Canvas, cx: int, cy: int, half_w: int, *, seed: int = 67) -> None:
    """Ragged multi-tufted 3/4 alpine moss/heather cushion draping naturally over a crag lip."""
    pts: set[tuple[int, int]] = set()
    for dx in range(-half_w, half_w + 1):
        h = hash2d(cx + dx, cy, seed)
        top_h = 2 - (abs(dx) * 2) // max(2, half_w + 1) + (1 if (h % 3 == 0 and abs(dx) < half_w) else 0)
        drape_h = 1 + (1 if (h % 2 == 0) else 0) + (1 if (dx % 3 == 0 and abs(dx) < half_w) else 0)
        for dy in range(-top_h, drape_h + 1):
            pts.add((cx + dx, cy + dy))
    for px_x, px_y in pts:
        dx = px_x - cx
        dy = px_y - cy
        is_edge = any(
            (px_x + ox, px_y + oy) not in pts
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        ph = hash2d(px_x, px_y, seed + 11)
        if is_edge:
            cv.px(px_x, px_y, rc("moss", 1 if (dx + dy <= 0) else 0))
        elif dy <= -1:
            cv.px(px_x, px_y, rc("moss", 5 if (ph % 2 == 0 and dx <= 1) else 4))
        elif dy == 0:
            cv.px(px_x, px_y, rc("foliage", 4) if (ph % 3 == 0) else rc("moss", 3))
        else:
            cv.px(px_x, px_y, rc("moss", 2 if dx < 0 else 1))


def _draw_dwarf_pine_shrub(cv: Canvas, cx: int, cy: int, *, seed: int = 53) -> None:
    """Compact layered 3/4 mountain pine/juniper shrub clinging to a rock ledge."""
    # Woody twisted root-stem
    cv.px(cx, cy + 2, rc("darkwood", 1))
    cv.px(cx - 1, cy + 2, rc("wood", 2))
    cv.px(cx + 1, cy + 2, rc("darkwood", 0))
    # Back-bottom dark needle skirt
    needle_pts = [
        (-4, 1), (-3, 1), (-2, 2), (-1, 2), (0, 2), (1, 2), (2, 2), (3, 1), (4, 1),
        (-5, 0), (-4, 0), (-3, 0), (-2, 1), (-1, 1), (0, 1), (1, 1), (2, 1), (3, 0), (4, 0),
        (-4, -1), (-3, -1), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (3, -1),
        (-3, -2), (-2, -2), (-1, -1), (0, -1), (1, -1), (2, -2),
        (-1, -3), (0, -3), (1, -2),
    ]
    pt_set = {(cx + dx, cy + dy) for dx, dy in needle_pts}
    for px_x, px_y in pt_set:
        dx = px_x - cx
        dy = px_y - cy
        is_edge = any(
            (px_x + ox, px_y + oy) not in pt_set
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        h = hash2d(px_x, px_y, seed)
        if is_edge:
            cv.px(px_x, px_y, rc("foliage", 1 if (dx + dy < 0) else 0))
        elif dy <= -1 and dx <= 1:
            cv.px(px_x, px_y, rc("foliage", 5 if (h % 2 == 0) else 4))
        elif dx <= 0 and dy <= 0:
            cv.px(px_x, px_y, rc("foliage", 4))
        elif dy >= 1:
            cv.px(px_x, px_y, rc("foliage", 1 if dx > 0 else 2))
        else:
            cv.px(px_x, px_y, rc("foliage", 2 + (h % 2)))


def _assert_lower_opaque(cv: Canvas, kit_id: str, x0: int, y0: int, x1: int, y1: int) -> None:
    """Ensure every single pixel in `[x0..x1, y0..y1]` has `alpha == 255`."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            c = cv.get(x, y)
            if c[3] != 255:
                raise AssertionError(
                    f"{kit_id}: lower_cells pixel ({x}, {y}) is NOT opaque! got RGBA={c}"
                )


def _assert_rect_transparent(cv: Canvas, kit_id: str, x0: int, y0: int, x1: int, y1: int) -> None:
    """Ensure every single pixel in `[x0..x1, y0..y1]` has `alpha == 0`."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            c = cv.get(x, y)
            if c[3] != 0:
                raise AssertionError(
                    f"{kit_id}: clearance pixel ({x}, {y}) MUST be transparent! got RGBA={c}"
                )


# ==============================================================================
# 1. bd-v5-cliff-cave-lair (4x3 = 64x48px, 8 frames, entrance at (2,2))
# ==============================================================================


def _build_cliff_cave_lair_base() -> Canvas:
    cv = Canvas(64, 48)

    # Grounded contact shadows beneath left crag, cave threshold sides & right crag
    draw_ground_shadow(cv, 15.0, 44.5, 13.5, 2.6, outer=rc("pavement", 0), inner=rc("ink", 0))
    draw_ground_shadow(cv, 53.5, 44.5, 8.5, 2.4, outer=rc("pavement", 0), inner=rc("ink", 0))
    cv.hline(25, 51, 46, rc("ink", 0))
    cv.hline(27, 49, 47, rc("pavement", 0))

    # Main vertical & stepped front cliff mass (asymmetric rugged mountain crag)
    cliff_front_poly = [
        (3, 15), (9, 10), (16, 8), (22, 4), (34, 3), (44, 6), (52, 10), (60, 14),
        (61, 28), (60, 44), (52, 45), (24, 45), (10, 45), (3, 43), (2, 27),
    ]
    _fill_crag_strata(
        cv,
        cliff_front_poly,
        ramp="stone",
        shade_ramp="ibushi",
        base_idx=3,
        dip_num=1,
        dip_den=5,
        seed=109,
        sun_x_split=45,
    )

    # Secondary warmer flagstone rock buttress on lower-left crag (`x=4..25, y=17..44`)
    left_buttress_poly = [
        (4, 19), (12, 16), (22, 18), (25, 27), (25, 44), (7, 44), (3, 41),
    ]
    _fill_crag_strata(
        cv,
        left_buttress_poly,
        ramp="flagstone",
        shade_ramp="stone",
        base_idx=3,
        dip_num=-1,
        dip_den=6,
        seed=127,
        sun_x_split=28,
    )

    # Right stepped crag shoulder (`x=48..60, y=16..44`)
    right_buttress_poly = [
        (49, 18), (56, 15), (60, 19), (60, 44), (49, 44), (48, 29),
    ]
    _fill_crag_strata(
        cv,
        right_buttress_poly,
        ramp="ibushi",
        shade_ramp="ibushi",
        base_idx=3,
        dip_num=1,
        dip_den=4,
        seed=139,
        sun_x_split=51,
    )

    # 3/4 Top sunlit rock shelves (`y=2..16`) for unmistakable 3/4 perspective
    upper_crest_ledge = [
        (17, 8), (22, 3), (34, 2), (43, 5), (46, 10), (39, 12), (26, 12), (18, 11),
    ]
    _fill_crag_ledge_top(cv, upper_crest_ledge, ramp="stone", base_idx=5, seed=149)

    left_shelf_ledge = [
        (4, 14), (10, 9), (18, 9), (21, 13), (15, 16), (6, 16),
    ]
    _fill_crag_ledge_top(cv, left_shelf_ledge, ramp="flagstone", base_idx=4, seed=157)

    right_shelf_ledge = [
        (44, 9), (52, 9), (59, 13), (57, 16), (47, 16), (43, 13),
    ]
    _fill_crag_ledge_top(cv, right_shelf_ledge, ramp="stone", base_idx=4, seed=163)

    # Cave brow ledge directly above the monster mouth (`x=25..50, y=13..18`)
    brow_ledge = [
        (25, 15), (32, 13), (44, 13), (50, 16), (48, 18), (27, 18),
    ]
    _fill_crag_ledge_top(cv, brow_ledge, ramp="stone", base_idx=5, seed=173)

    # Creeping mountain moss & lichens across upper ledges & damp rock seams
    scatter_moss(cv, 5, 3, 58, 17, density=4, seed=181, ramp="moss")
    scatter_moss(cv, 5, 18, 25, 35, density=9, seed=191, ramp="moss")
    scatter_moss(cv, 49, 18, 59, 36, density=8, seed=197, ramp="moss")

    # Hardy stunted pine shrubs & overhanging alpine turf mats at `y=2..16`
    _draw_alpine_turf_mat(cv, 25, 5, 6, seed=211)
    _draw_alpine_turf_mat(cv, 32, 13, 5, seed=217)
    _draw_dwarf_pine_shrub(cv, 12, 11, seed=223)
    _draw_dwarf_pine_shrub(cv, 38, 6, seed=229)
    _draw_dwarf_pine_shrub(cv, 52, 11, seed=233)

    # ==========================================================================
    # Yawning Monster Cave Archway centered on cell (2,2) (`x=26..50, y=18..46`)
    # ==========================================================================
    # Outer jagged rock arch surround (`x=25..51, y=17..45`)
    arch_cx, arch_cy = 38.5, 34.0
    for y in range(17, 46):
        for x in range(25, 52):
            dx = (x - arch_cx) / 13.0
            dy = (y - arch_cy) / 16.5 if y < arch_cy else (y - arch_cy) / 22.0
            d = dx * dx + dy * dy
            if 0.62 < d <= 1.06:
                ang_sector = int((math.atan2(y - arch_cy, x - arch_cx) + math.pi) * 4.5)
                ah = hash2d(ang_sector, 0, 241)
                is_joint = int((math.atan2(y - arch_cy, x - arch_cx) + math.pi) * 18.0) % 4 == 0
                if d > 0.96:
                    cv.px(x, y, rc("stone", 0))
                elif is_joint:
                    cv.px(x, y, rc("stone", 1))
                else:
                    tone = 4 if x < 39 else 3
                    if y < 23 and x < 41:
                        tone = 5
                    tone += (ah % 2) - (1 if x > 45 else 0)
                    cv.px(x, y, rc("stone", max(1, min(5, tone))))

    # Deep yawning cavern throat (`x=29..48, y=20..45`) — recessed 3D depth rings
    for y in range(20, 46):
        for x in range(28, 50):
            dx = (x - 38.5) / 10.2
            dy = (y - 34.5) / 14.2 if y < 34.5 else (y - 34.5) / 24.0
            d = dx * dx + dy * dy
            if d <= 0.98:
                # Left inner jamb catches dim twilight (`ink[2]`/`pavement[1]`), core is pitch `kuro[0]`/`ink[0]`
                if d > 0.80 and y < 43:
                    cv.px(x, y, rc("ink", 2 if x < 35 else 1))
                elif d > 0.60 and y < 42:
                    cv.px(x, y, rc("ink", 1 if x < 36 else 0))
                else:
                    cv.px(x, y, rc("kuro", 0) if (x + y) % 3 != 0 else rc("ink", 0))

    # Jagged hanging stalactite fangs along upper cave lip (`x=31..46, y=20..26`)
    stalactites = [(32, 21, 3), (35, 20, 4), (39, 20, 3), (42, 20, 5), (45, 22, 3)]
    for sx, sy, sh in stalactites:
        for dy in range(sh):
            cv.px(sx, sy + dy, rc("stone", 3 if dy == 0 else (2 if dy < sh - 1 else 1)))
            if dy < sh - 2:
                cv.px(sx - 1, sy + dy, rc("stone", 4))
                cv.px(sx + 1, sy + dy, rc("ibushi", 1))

    # Worn dark rocky cave threshold floor inside `(2,2)` (`x=30..47, y=42..46`)
    for y in range(42, 47):
        for x in range(30, 48):
            ph = hash2d(x, y, 251)
            if y == 42:
                cv.px(x, y, rc("ink", 0 if 33 <= x <= 44 else 1))
            elif y <= 44:
                cv.px(x, y, rc("asphalt", 1 + (ph % 2)) if 32 <= x <= 45 else rc("pavement", 1))
            else:
                cv.px(x, y, rc("tarmac", 1 + (ph % 3)))
    # Stepped threshold stones framing `(2,2)` entrance
    cv.rect(28, 43, 31, 45, rc("stone", 2))
    cv.hline(28, 31, 43, rc("stone", 4))
    cv.rect(46, 43, 49, 45, rc("ibushi", 2))
    cv.hline(46, 49, 43, rc("stone", 3))

    # ==========================================================================
    # Lair Storytelling Details: Monster Claw Gouges & Bleached Warning Bones
    # ==========================================================================
    # Three parallel raked monster claw slashes on left rock face (`x=11..21, y=23..32`)
    for slash_i in range(3):
        ox = 11 + slash_i * 3
        oy = 23 + slash_i
        for step in range(7):
            gx = ox + (step * 2) // 3
            gy = oy + step
            cv.px(gx, gy, rc("kuro", 0))
            cv.px(gx + 1, gy, rc("stone", 0))
            # Chipped pale stone lip on sunlit lower-left edge of gouge
            cv.px(gx - 1, gy + 1, rc("stone", 5))

    # Rusted broken adventurer broadsword wedged in rock crevice (`x=8..11, y=34..42`)
    cv.line(9, 35, 10, 40, rc("steel", 3))
    cv.px(9, 36, rc("steel", 5))
    cv.hline(8, 11, 35, rc("wood", 4))
    cv.px(9, 33, rc("wood", 3))
    cv.px(9, 34, rc("wood", 2))

    # Horned beast/humanoid skull + rib bones at left of cave mouth (`x=18..26, y=38..45`)
    # Scattered femur & ribs underneath
    cv.line(16, 44, 21, 42, rc("cream", 4))
    cv.px(16, 44, rc("cream", 5))
    cv.line(23, 45, 27, 43, rc("kinari", 3))
    cv.px(25, 44, rc("cream", 5))
    # Bleached skull (`x=19..23, y=38..42`)
    cv.rect(20, 39, 22, 41, rc("cream", 5))
    cv.hline(20, 22, 38, rc("cream", 6))
    cv.px(19, 40, rc("cream", 4))
    cv.px(23, 40, rc("kinari", 3))
    # Curved horns
    cv.px(19, 38, rc("cream", 4))
    cv.px(18, 37, rc("cream", 5))
    cv.px(23, 38, rc("kinari", 3))
    cv.px(24, 37, rc("cream", 4))
    # Dark eye sockets & jaw teeth
    cv.px(20, 40, rc("kuro", 0))
    cv.px(22, 40, rc("kuro", 0))
    cv.px(20, 42, rc("cream", 4))
    cv.px(21, 42, rc("stone", 1))
    cv.px(22, 42, rc("cream", 3))

    # Secondary bone fragments on right jamb base (`x=50..55, y=41..44`)
    cv.line(50, 43, 54, 42, rc("cream", 4))
    cv.px(50, 43, rc("cream", 5))
    cv.px(52, 44, rc("kinari", 3))
    cv.px(53, 44, rc("cream", 4))

    return cv


def build_cliff_cave_lair() -> list[Canvas]:
    """Build 8-frame `bd-v5-cliff-cave-lair` keeping outer rock cells 100% static."""
    base = _build_cliff_cave_lair_base()
    frames: list[Canvas] = []

    # Animated region strictly confined to `x=32..47, y=24..44` (cells `(2,1)` & `(2,2)`)
    # so all outer rock cells `(0,*), (1,*), (3,*), (2,0)` remain 100% identical!
    for f in range(8):
        cv = base.clone()
        phase = (2.0 * math.pi * f) / 8.0

        # 1) Low curling purple-grey cavern mist wisps inside `x=32..47, y=34..44`
        mist_bands = [
            (36, 3.8, 0.0, rc("ink", 2), rc("pavement", 2)),
            (39, 4.6, 2.1, rc("pavement", 1), rc("pavement", 3)),
            (42, 5.2, 4.2, rc("ink", 2), rc("kawara", 2)),
        ]
        for base_y, half_span, p_off, c_dim, c_wisp in mist_bands:
            cx_m = 39.5 + math.sin(phase + p_off) * 2.2
            y_m = base_y + int(round(math.cos(phase + p_off) * 0.7))
            x_start = max(32, int(round(cx_m - half_span)))
            x_end = min(47, int(round(cx_m + half_span)))
            for mx in range(x_start, x_end + 1):
                if 32 <= mx <= 47 and 33 <= y_m <= 44:
                    dist_norm = abs(mx - cx_m) / max(1.0, half_span)
                    if dist_norm < 0.45:
                        cv.px(mx, y_m, c_wisp)
                    elif (mx + f) % 2 == 0:
                        cv.px(mx, y_m, c_dim)
            # Curling mist tendril tip
            curl_x = max(32, min(47, int(round(cx_m + math.cos(phase + p_off) * 3.0))))
            if 33 <= y_m - 1 <= 43:
                cv.px(curl_x, y_m - 1, c_dim)

        # 2) Predatory golden-red monster eyes blinking ominously on `f2..f5`
        # Left eye around `x=35..38, y=28..30`, right eye around `x=41..44, y=28..30`
        if f == 1 or f == 6:
            # Faint crimson ember slits awakening / fading in darkness
            cv.hline(36, 37, 29, rc("red", 2))
            cv.hline(42, 43, 29, rc("red", 2))
        elif f in (2, 3, 5):
            # Full fierce predatory stare (`f2` = rep_frame, `f3`, `f5` after blink)
            bright_core = rc("yellow", 5)
            mid_gold = rc("orange", 4) if f == 3 else rc("yellow", 4)
            iris_red = rc("red", 4)
            aura_red = rc("red", 2)

            # Subtle dark-crimson eye-glow aura in surrounding cave void
            for ex in (36, 42):
                cv.px(ex - 1, 28, aura_red)
                cv.px(ex + 2, 30, aura_red)

            # Slanted menacing left eye (slopes down toward center)
            cv.px(35, 28, iris_red)
            cv.px(36, 28, mid_gold)
            cv.px(36, 29, bright_core)
            cv.px(37, 29, iris_red)
            cv.px(35, 29, rc("red", 3))

            # Slanted menacing right eye (slopes down toward center)
            cv.px(44, 28, iris_red)
            cv.px(43, 28, mid_gold)
            cv.px(43, 29, bright_core)
            cv.px(42, 29, iris_red)
            cv.px(44, 29, rc("red", 3))

            if f == 3:
                # Extra predatory glint flare on f3
                cv.px(34, 27, rc("red", 3))
                cv.px(45, 27, rc("red", 3))
        elif f == 4:
            # Ominous mid-stare half-blink (narrowed golden-red slits)
            cv.px(35, 29, rc("red", 4))
            cv.px(36, 29, rc("yellow", 5))
            cv.px(37, 29, rc("red", 3))

            cv.px(42, 29, rc("red", 3))
            cv.px(43, 29, rc("yellow", 5))
            cv.px(44, 29, rc("red", 4))

        frames.append(cv)

    # Programmatic static-cell check: every cell except `(2,1)` and `(2,2)` MUST match `f0`
    for f_idx in range(1, 8):
        for cy_cell in range(3):
            for cx_cell in range(4):
                if (cx_cell, cy_cell) in ((2, 1), (2, 2)):
                    continue
                for py in range(cy_cell * 16, (cy_cell + 1) * 16):
                    for px_x in range(cx_cell * 16, (cx_cell + 1) * 16):
                        if frames[f_idx].get(px_x, py) != frames[0].get(px_x, py):
                            raise AssertionError(
                                f"bd-v5-cliff-cave-lair: outer cell ({cx_cell},{cy_cell}) "
                                f"shimmered at ({px_x},{py}) on frame {f_idx}!"
                            )

    return frames


# ==============================================================================
# 2. bd-v5-crag-arch-overpass (4x3 = 64x48px, 1f, open air `x=17..46, y=26..47`)
# ==============================================================================


def build_crag_arch_overpass() -> list[Canvas]:
    """Natural canyon rock arch with 100% transparent passage at `x=17..46, y=26..47`."""
    cv = Canvas(64, 48)

    # Contact shadows strictly under left (`x=2..16`) and right (`x=47..61`) buttresses
    draw_ground_shadow(cv, 9.0, 45.0, 7.2, 2.2, outer=rc("pavement", 0), inner=rc("ink", 0))
    draw_ground_shadow(cv, 54.5, 45.0, 7.2, 2.2, outer=rc("pavement", 0), inner=rc("ink", 0))

    # 1) Left Massive Weathered Stone Buttress (`x=2..16, y=10..46`)
    left_pillar = [
        (4, 11), (15, 11), (16, 19), (16, 45), (9, 46), (3, 45), (2, 34), (3, 18),
    ]
    _fill_crag_strata(
        cv,
        left_pillar,
        ramp="stone",
        shade_ramp="ibushi",
        base_idx=3,
        dip_num=1,
        dip_den=4,
        seed=307,
        sun_x_split=13,
    )
    # Stepped lower-left talus spur (`x=2..13, y=28..45`)
    left_spur = [(2, 30), (8, 27), (13, 30), (13, 45), (3, 45), (2, 39)]
    _fill_crag_strata(
        cv,
        left_spur,
        ramp="flagstone",
        shade_ramp="stone",
        base_idx=3,
        dip_num=-1,
        dip_den=5,
        seed=313,
        sun_x_split=12,
    )
    # Deep canyon inner wall shadow along `x=14..16, y=22..45`
    for y in range(22, 46):
        if cv.get(15, y)[3] != 0:
            cv.px(15, y, rc("ibushi", 1 if y % 4 else 0))
        if cv.get(16, y)[3] != 0:
            cv.px(16, y, rc("stone", 0))

    # 2) Right Massive Weathered Stone Buttress (`x=47..61, y=10..46`)
    right_pillar = [
        (48, 11), (59, 11), (60, 19), (61, 35), (60, 45), (54, 46), (47, 45), (47, 19),
    ]
    _fill_crag_strata(
        cv,
        right_pillar,
        ramp="stone",
        shade_ramp="ibushi",
        base_idx=3,
        dip_num=-1,
        dip_den=4,
        seed=331,
        sun_x_split=55,
    )
    # Right lower talus spur (`x=50..61, y=29..45`)
    right_spur = [(50, 30), (55, 27), (61, 31), (60, 45), (49, 45)]
    _fill_crag_strata(
        cv,
        right_spur,
        ramp="flagstone",
        shade_ramp="ibushi",
        base_idx=3,
        dip_num=1,
        dip_den=5,
        seed=337,
        sun_x_split=55,
    )
    # West-facing inner wall of right buttress (`x=47..49`) catches top-left canyon light!
    for y in range(23, 45):
        if cv.get(47, y)[3] != 0:
            cv.px(47, y, rc("stone", 1))
        if cv.get(48, y)[3] != 0:
            cv.px(48, y, rc("stone", 4 if (y % 5 != 0) else 2))

    # 3) Thick Rugged Natural Rock Bridge Span Across Top (`x=5..58, y=2..24`)
    span_front = [
        (6, 8), (13, 4), (24, 2), (39, 2), (50, 4), (57, 8),
        (58, 16), (54, 22), (46, 24), (38, 20), (25, 20), (17, 24), (9, 22), (5, 16),
    ]
    _fill_crag_strata(
        cv,
        span_front,
        ramp="stone",
        shade_ramp="ibushi",
        base_idx=4,
        dip_num=1,
        dip_den=7,
        seed=349,
        sun_x_split=46,
    )

    # Broad 3/4 Top Walkable-Style Rock Ridge Plane (`x=7..56, y=2..13`)
    span_top = [
        (7, 8), (14, 4), (25, 2), (39, 2), (49, 4), (56, 8),
        (54, 12), (44, 13), (32, 12), (19, 13), (9, 12),
    ]
    _fill_crag_ledge_top(cv, span_top, ramp="stone", base_idx=5, seed=359)

    # Secondary stepped caprock slab in center-left (`x=18..43, y=2..9`)
    cap_slab = [
        (18, 5), (26, 2), (37, 2), (43, 5), (41, 8), (31, 9), (20, 8),
    ]
    _fill_crag_ledge_top(cv, cap_slab, ramp="flagstone", base_idx=5, seed=367)

    # 3D Vaulted Soffit / Underside Shadow of the Natural Arch (`x=15..48, y=18..25`)
    for x in range(15, 49):
        norm = (x - 31.5) / 16.5
        arch_y = int(round(19.2 + 5.2 * (norm * norm)))  # ~19 at crown, ~24 at haunches
        arch_y = min(24, max(18, arch_y))
        # Dark recessed underside rock vault thickness (`arch_y - 2 .. arch_y`)
        cv.px(x, arch_y - 2, rc("stone", 2 if x < 34 else 1))
        cv.px(x, arch_y - 1, rc("ibushi", 1))
        cv.px(x, arch_y, rc("stone", 0))
        # Clear everything below `arch_y` inside the arch span
        for y_clear in range(arch_y + 1, 48):
            if 17 <= x <= 46:
                cv.px(x, y_clear, TRANSPARENT)

    # Natural keystone & fractured wedge blocks along the arch front brow (`x=22..41, y=14..19`)
    cv.vline(28, 14, 18, rc("stone", 1))
    cv.vline(35, 14, 18, rc("stone", 1))
    cv.hline(29, 34, 14, rc("stone", 5))
    cv.px(31, 16, rc("stone", 5))

    # Mossy crevices, hardy mountain grass tufts & tiny alpine wildflowers (`y=2..24`)
    scatter_moss(cv, 7, 3, 56, 15, density=4, seed=379, ramp="moss")
    scatter_moss(cv, 4, 16, 15, 42, density=7, seed=383, ramp="moss")
    scatter_moss(cv, 48, 16, 59, 42, density=7, seed=389, ramp="moss")

    # Clumped mountain turf cushions & shrubs on top arch & shoulder ledges
    _draw_alpine_turf_mat(cv, 16, 6, 5, seed=397)
    _draw_alpine_turf_mat(cv, 38, 4, 6, seed=401)
    _draw_alpine_turf_mat(cv, 48, 7, 5, seed=405)
    _draw_dwarf_pine_shrub(cv, 26, 5, seed=409)

    # Hardy mountain grass blades & tiny blossoms along top ridge (`x=33..42, y=2..7`)
    grass_tufts = [(34, 5), (36, 4), (38, 5), (41, 6), (11, 10), (52, 10)]
    for gx, gy in grass_tufts:
        cv.px(gx, gy, rc("foliage", 2))
        cv.px(gx, gy - 1, rc("foliage", 4))
        cv.px(gx - 1, gy - 1, rc("moss", 4))
        cv.px(gx + 1, gy, rc("foliage", 3))
    cv.px(36, 3, rc("yellow", 5))
    cv.px(15, 6, rc("cream", 6))

    # Hanging short ivy tendrils on arch face strictly at `y <= 25`
    for vx, vy_len in ((21, 3), (24, 2), (40, 2), (44, 3)):
        for dy in range(vy_len):
            if 18 + dy <= 25:
                cv.px(vx, 18 + dy, rc("foliage", 4 - dy))

    # Guarantee strict clearance rule: `x=17..46, y=26..47` 100% transparent (including any shadow spill)
    cv.clear_rect(17, 26, 46, 47)
    _assert_rect_transparent(cv, "bd-v5-crag-arch-overpass", 17, 26, 46, 47)

    return [cv]


# ==============================================================================
# 3. bd-v5-bridge-stone-ew (4x3 = 64x48px, 1f, E-W River Bridge)
# ==============================================================================


def _draw_bridge_pilaster(cv: Canvas, x0: int, x1: int, y_top: int, y_bot: int) -> None:
    """Carved 3/4 square stone pilaster cap & shaft on bridge parapet (`y >= 7`)."""
    # Sunlit 3/4 capstone top (`y_top .. y_top+2`)
    cv.rect(x0, y_top, x1, y_top + 2, rc("stone", 5))
    cv.hline(x0, x1, y_top, rc("stone", 1))
    cv.hline(x0 + 1, x1 - 1, y_top + 1, rc("stone", 6))
    cv.px(x0, y_top + 1, rc("stone", 2))
    cv.px(x1, y_top + 1, rc("ibushi", 2))
    cv.hline(x0, x1, y_top + 2, rc("stone", 4))
    # Pilaster vertical body (`y_top+3 .. y_bot`)
    for y in range(y_top + 3, y_bot + 1):
        for x in range(x0, x1 + 1):
            if x == x0:
                cv.px(x, y, rc("stone", 4))
            elif x == x1:
                cv.px(x, y, rc("ibushi", 1))
            elif y == y_bot:
                cv.px(x, y, rc("stone", 1))
            else:
                cv.px(x, y, rc("stone", 3 if (x + y) % 3 else 4))


def build_bridge_stone_ew() -> list[Canvas]:
    """East-West stone arch bridge with 100% opaque deck `y=16..31` & vaulted arches `y=38..46`."""
    cv = Canvas(64, 48)

    # --------------------------------------------------------------------------
    # ROW 0 (`y=0..15`, upper): transparent `y=0..6`, back stone parapet `y=7..15`
    # --------------------------------------------------------------------------
    # Coping stone top (`y=8..10`), seamless across `x=0..63`
    for x in range(64):
        joint = (x % 8) == 4
        ph = hash2d(x, 9, 503)
        cv.px(x, 8, rc("stone", 1))
        if joint:
            cv.px(x, 9, rc("stone", 3))
            cv.px(x, 10, rc("stone", 3))
        else:
            cv.px(x, 9, rc("stone", 6 if (ph % 3 != 0) else 5))
            cv.px(x, 10, rc("stone", 5 if (x % 8 < 4) else 4))

    # Inner south-facing coursed stone parapet face (`y=11..15`), seamless `x=0..63`
    for y in range(11, 16):
        course = (y - 11) // 2
        stagger = 4 if (course % 2 == 1) else 0
        for x in range(64):
            rx = ((x + stagger) % 8)
            ph = hash2d(x, y, 509)
            if y == 11:
                # Cornice overhang shadow under coping
                cv.px(x, y, rc("pavement", 2 if rx != 0 else 1))
            elif y == 15:
                # Curb contact line against stone roadway
                cv.px(x, y, rc("pavement", 1 if (x % 4 != 0) else 2))
            elif rx == 0 or y == 13:
                cv.px(x, y, rc("stone", 2))
            else:
                cv.px(x, y, rc("stone", 3 + (1 if (ph & 7) == 0 else 0)))

    # Three sculpted pilaster posts (`x=0..3` + `x=60..63` seamless end-pair, `x=29..34` center)
    _draw_bridge_pilaster(cv, 29, 34, 7, 15)
    # Seamless split pilaster straddling `x=61..63` and `x=0..2`
    for x in (61, 62, 63, 0, 1, 2):
        cv.px(x, 7, rc("stone", 1))
        cv.px(x, 8, rc("stone", 6 if x in (62, 63, 0, 1) else 4))
        cv.px(x, 9, rc("stone", 5))
        for y in range(10, 16):
            if x == 61:
                cv.px(x, y, rc("stone", 4))
            elif x == 2:
                cv.px(x, y, rc("ibushi", 1))
            elif y == 15:
                cv.px(x, y, rc("pavement", 1))
            else:
                cv.px(x, y, rc("stone", 3 if (x + y) % 2 else 4))

    scatter_moss(cv, 0, 8, 63, 14, density=6, seed=521, ramp="moss")

    # --------------------------------------------------------------------------
    # ROW 1 (`y=16..31`, LOWER DECK): MUST BE 100% OPAQUE ACROSS ALL `x=0..63, y=16..31`
    # --------------------------------------------------------------------------
    # Seamless E-W flagged/cobbled stone bridge roadway (64px periodic horizontally!)
    slab_widths = [8, 8, 8, 8, 8, 8, 8, 8]  # sums to 64 for exact x=0 / x=63 wrap!
    _ = slab_widths
    for y in range(16, 32):
        if y == 16:
            # North stone gutter curb along back parapet
            for x in range(64):
                cv.px(x, y, rc("pavement", 2 if (x % 8 != 0) else 1))
            continue
        if y == 31:
            # South stone gutter curb tucked behind front parapet
            for x in range(64):
                cv.px(x, y, rc("pavement", 2 if ((x + 4) % 8 != 0) else 1))
            continue

        # 4 horizontal courses of 3/4 dressed bridge flagstones (`y=17..30`, ~3-4px tall)
        if y <= 19:
            course_idx, ry = 0, y - 17
        elif y <= 23:
            course_idx, ry = 1, y - 20
        elif y <= 27:
            course_idx, ry = 2, y - 24
        else:
            course_idx, ry = 3, y - 28

        stagger = (course_idx * 4) % 8
        # Gentle roadway crown: center courses (`course_idx in (1, 2)`) slightly brighter
        is_crown = course_idx in (1, 2)

        for x in range(64):
            wx = (x + stagger) % 64
            slab_id = wx // 8
            rx = wx % 8
            sh = hash2d(slab_id, course_idx, 541)
            ph = hash2d(x, y, 547)

            if ry == 0:
                # Soft horizontal mortar joint (low contrast so character sprites pop!)
                c = rc("lane", 0) if (rx % 3 != 0) else rc("pavement", 3)
            elif rx == 0:
                # Staggered vertical stone joint
                c = rc("lane", 0 if ry > 1 else 1)
            elif ry == 1 and rx in (1, 2, 3, 4) and (sh % 3 != 0):
                # Subtle top-left bevel catchlight on stone slab
                c = rc("stone", 5) if is_crown else rc("lane", 5)
            else:
                # Harmonious warm/cool weathered bridge flagstone body
                variant = sh % 5
                if variant == 0:
                    c = rc("flagstone", 4 if is_crown else 3)
                elif variant == 1:
                    c = rc("stone", 4 if is_crown else 3)
                else:
                    lane_i = (3 if is_crown else 2) + (sh % 2)
                    if (ph & 15) == 0:
                        lane_i = min(5, lane_i + 1)
                    elif (ph & 15) == 1:
                        lane_i = max(1, lane_i - 1)
                    c = rc("lane", lane_i)
            cv.px(x, y, c)

    # Subtle creeping moss ticks strictly along roadway edges (`y=16..17`, `y=30`, opaque!)
    for mx in (5, 6, 19, 35, 36, 51):
        cv.px(mx, 16, rc("moss", 2))
        if mx % 2 == 1:
            cv.px(mx, 17, rc("moss", 3))
    for mx in (11, 26, 44, 58):
        cv.px(mx, 30, rc("moss", 2))

    # --------------------------------------------------------------------------
    # ROW 2 (`y=32..47`, upper): Front parapet (`y=32..37`) + Twin Romanesque Arches (`y=38..47`)
    # --------------------------------------------------------------------------
    # Front parapet top coping (`y=32..34`) & exterior cornice (`y=35..37`), seamless `x=0..63`
    for x in range(64):
        joint = ((x + 2) % 8) == 0
        ph = hash2d(x, 33, 557)
        cv.px(x, 32, rc("stone", 1))
        cv.px(x, 33, rc("stone", 3 if joint else (6 if ph % 3 != 0 else 5)))
        cv.px(x, 34, rc("stone", 3 if joint else 5))
        cv.px(x, 35, rc("stone", 2 if joint else 4))
        cv.px(x, 36, rc("flagstone", 2 if ((x + 4) % 8 == 0) else 3))
        # Molded drip-cornice shadow line above arch spandrels
        cv.px(x, 37, rc("ibushi", 0 if (x % 6 != 0) else 1))

    # Matching front pilaster caps (`x=29..34` center, `x=61..63` + `x=0..2` ends)
    _draw_bridge_pilaster(cv, 29, 34, 32, 37)
    for x in (61, 62, 63, 0, 1, 2):
        cv.px(x, 32, rc("stone", 1))
        cv.px(x, 33, rc("stone", 6 if x in (62, 63, 0, 1) else 4))
        cv.px(x, 34, rc("stone", 5))
        for y in range(35, 38):
            cv.px(x, y, rc("ibushi", 1) if x == 2 else rc("stone", 4 if x == 61 else 3))

    scatter_moss(cv, 0, 33, 63, 36, density=6, seed=563, ramp="moss")

    # Spandrel masonry & piers initially filled across `y=38..46`, then twin arches carved out
    for y in range(38, 47):
        course = (y - 38) // 3
        stagger = 4 if (course % 2 == 1) else 0
        for x in range(64):
            rx = (x + stagger) % 8
            ph = hash2d(x, y, 569)
            if rx == 0 or (y - 38) % 3 == 2:
                cv.px(x, y, rc("stone", 1 if y > 43 else 2))
            else:
                cv.px(x, y, rc("stone", 3 + (1 if (ph & 5) == 0 and y < 43 else 0)))

    # Carve Twin Vaulted Romanesque Arches (`cx=17.5` -> `x=8..27`, `cx=45.5` -> `x=36..55`)
    for arch_cx in (17.5, 45.5):
        for y in range(38, 48):
            for x in range(int(arch_cx - 10), int(arch_cx + 11)):
                dx = (x - arch_cx) / 9.2
                dy = (y - 47.0) / 8.9
                d = dx * dx + dy * dy
                if d <= 0.68 and y >= 40:
                    # Open transparent waterway beneath the stone arch!
                    # Add 2px 3D inner barrel-vault soffit wall on the left side
                    dx_vault = (x - (arch_cx + 2.2)) / 8.8
                    d_vault = dx_vault * dx_vault + dy * dy
                    if d_vault > 0.65 and x < arch_cx:
                        cv.px(x, y, rc("ibushi", 0 if d_vault > 0.80 else 1))
                    else:
                        cv.px(x, y, TRANSPARENT)
                elif d <= 1.03 and y >= 38:
                    # Radial Romanesque stone voussoir arch ring + keystone at crown
                    ang = int((math.atan2(y - 47.0, x - arch_cx) + math.pi) * 12.0)
                    is_keystone = abs(x - arch_cx) <= 1.1 and y in (38, 39, 40)
                    if d > 0.93 or d < 0.73:
                        cv.px(x, y, rc("stone", 0))
                    elif is_keystone:
                        cv.px(x, y, rc("stone", 5 if y <= 39 else 4))
                    elif ang % 2 == 0:
                        cv.px(x, y, rc("stone", 5 if x < arch_cx else 4))
                    else:
                        cv.px(x, y, rc("flagstone", 3 if x < arch_cx else 2))

    # Sculpt 3D Triangular Cutwater Prow on Central Pier (`x=28..35, y=38..46`)
    for y in range(38, 47):
        for x in range(28, 36):
            if x == 28:
                cv.px(x, y, rc("stone", 1))
            elif x in (29, 30):
                # Sunlit left cutwater bevel
                cv.px(x, y, rc("stone", 5 if (y % 3 != 2) else 3))
            elif x == 31:
                # Crisp central prow ridge
                cv.px(x, y, rc("stone", 6 if y < 43 else 5))
            elif x in (32, 33, 34):
                # Shaded right cutwater facet
                cv.px(x, y, rc("ibushi", 2 if (y % 3 != 2) else 1))
            else:
                cv.px(x, y, rc("ibushi", 0))

    # Damp waterline moss & dark wet stone band near `y=44..45` on piers
    for px_range in (range(0, 9), range(27, 37), range(55, 64)):
        for x in px_range:
            if cv.get(x, 44)[3] != 0 and (x % 2 == 0):
                cv.px(x, 44, rc("moss", 2))
            if cv.get(x, 45)[3] != 0:
                cv.px(x, 45, rc("ibushi", 1))

    # Crisp `glass[5..6]` / `white[6]` water-line foam ticks hugging pier bases (`y=46..47`)
    foam_spans = [(0, 9), (26, 37), (54, 63)]
    for xa, xb in foam_spans:
        for x in range(xa, xb + 1):
            if (x + xa) % 3 == 0:
                cv.px(x, 46, rc("white", 6))
            else:
                cv.px(x, 46, rc("glass", 6 if (x % 2 == 0) else 5))
            if x % 2 == 1 and xa < x < xb:
                cv.px(x, 47, rc("glass", 5))

    # Programmatic verifications
    _assert_rect_transparent(cv, "bd-v5-bridge-stone-ew", 0, 0, 63, 6)
    _assert_lower_opaque(cv, "bd-v5-bridge-stone-ew", 0, 16, 63, 31)
    _assert_rect_transparent(cv, "bd-v5-bridge-stone-ew", 15, 43, 22, 47)
    _assert_rect_transparent(cv, "bd-v5-bridge-stone-ew", 43, 43, 50, 47)

    return [cv]


# ==============================================================================
# 4. bd-v5-bridge-rope-ns (3x4 = 48x64px, 1f, N-S Suspension/Plank Bridge)
# ==============================================================================


def _draw_rope_bridge_post(cv: Canvas, x0: int, y0: int, *, is_right: bool = False) -> None:
    """Sturdy 3/4 oak timber mooring post (`5px` wide x `13px` tall) with iron & hemp lashing."""
    x1 = x0 + 4
    y1 = y0 + 12
    # Chamfered 3/4 end-grain post cap (`y0..y0+2`)
    cv.hline(x0 + 1, x1 - 1, y0, rc("wood", 0))
    cv.hline(x0 + 1, x1 - 1, y0 + 1, rc("cedar", 5))
    cv.px(x0, y0 + 1, rc("wood", 1))
    cv.px(x1, y0 + 1, rc("darkwood", 1))
    cv.hline(x0, x1, y0 + 2, rc("cedar", 4))
    cv.px(x0, y0 + 2, rc("wood", 1))
    cv.px(x1, y0 + 2, rc("darkwood", 0))

    # Vertical post shaft (`y0+3 .. y1`)
    for y in range(y0 + 3, y1 + 1):
        cv.px(x0, y, rc("wood", 1 if not is_right else 0))
        cv.px(x0 + 1, y, rc("wood", 5 if (y % 3 != 0) else 4))
        cv.px(x0 + 2, y, rc("wood", 4 if (y % 2 == 0) else 3))
        cv.px(x0 + 3, y, rc("darkwood", 3))
        cv.px(x1, y, rc("darkwood", 0))

    # Iron reinforcement band at `y0+3`
    cv.hline(x0, x1, y0 + 3, rc("steel", 1))
    cv.px(x0 + 1, y0 + 3, rc("steel", 4))
    cv.px(x0 + 2, y0 + 3, rc("steel", 3))

    # Thick braided hemp rope wraps around post neck (`y0+5 .. y0+7`)
    for ry in range(y0 + 5, y0 + 8):
        cv.px(x0, ry, rc("straw", 1))
        cv.px(x0 + 1, ry, rc("straw", 4 if (ry % 2 == 0) else 3))
        cv.px(x0 + 2, ry, rc("straw", 3 if (ry % 2 == 0) else 2))
        cv.px(x0 + 3, ry, rc("straw", 2))
        cv.px(x1, ry, rc("wood", 0))

    # Grounded post base collar (`y1`)
    cv.hline(x0, x1, y1, rc("darkwood", 0))
    cv.px(x0 + 1, y1 - 1, rc("darkwood", 2))


def build_bridge_rope_ns() -> list[Canvas]:
    """North-South rope & plank bridge with 100% opaque center deck `x=16..31, y=0..63`."""
    cv = Canvas(48, 64)

    # --------------------------------------------------------------------------
    # 1) CENTER COLUMN `dx=1` (`x=16..31, y=0..63`): 100% OPAQUE OAK PLANK DECK
    # --------------------------------------------------------------------------
    # 16 horizontal 4px weathered oak planks (`y=0..63`), seamless N-S from `y=0` to `y=63`!
    for y in range(64):
        plank_idx = y // 4
        ry = y % 4
        ph = hash2d(plank_idx, 0, 601)
        ramp_choice = "cedar" if (ph % 4 == 0) else "wood"
        base_tone = (3 if ramp_choice == "cedar" else 4) + ((ph % 2) if ramp_choice == "wood" else 0)

        for x in range(16, 32):
            gh = hash2d(x, y, 607)

            # Side longitudinal rope-lashed stringer beams along `x=16..17` and `x=30..31` (100% opaque!)
            if x == 16:
                if ry == 3:
                    c = rc("darkwood", 1)
                elif (y % 8) in (2, 3):
                    # Braided hemp lashing knot clamping plank end
                    c = rc("straw", 3 if ry == 2 else 2)
                else:
                    c = rc("darkwood", 3 if ry == 0 else 2)
                cv.px(x, y, c)
                continue
            if x == 31:
                if ry == 3:
                    c = rc("darkwood", 0)
                elif (y % 8) in (2, 3):
                    c = rc("straw", 2 if ry == 2 else 1)
                else:
                    c = rc("darkwood", 2 if ry == 0 else 1)
                cv.px(x, y, c)
                continue

            # Recessed horizontal seam between 4px oak planks (`ry == 3`)
            if ry == 3:
                seam_c = rc("darkwood", 1 if (18 <= x <= 29 and (gh & 3) != 0) else 2)
                cv.px(x, y, seam_c)
                continue

            # Iron spike / nail heads near left & right stringers (`x=18` and `x=29`, `ry == 1`)
            if ry == 1 and x in (18, 29):
                cv.px(x, y, rc("steel", 3 if x == 18 else 2))
                continue

            # Plank top bevel (`ry == 0`) & wood fiber grain (`ry in (1, 2)`)
            if ry == 0:
                idx = min(5, base_tone + (1 if 18 <= x <= 27 else 0))
                cv.px(x, y, rc(ramp_choice, idx))
            else:
                idx = base_tone - (1 if x >= 28 else 0)
                if (gh & 7) == 0:
                    idx = max(2, idx - 1)
                elif (gh & 11) == 0:
                    idx = min(5, idx + 1)
                # Occasional subtle knot or wear mark down center foot-path (`x=22..25`)
                if x in (23, 24) and (gh & 9) == 0:
                    cv.px(x, y, rc("darkwood", 4))
                else:
                    cv.px(x, y, rc(ramp_choice, idx))

    # --------------------------------------------------------------------------
    # 2) SIDE COLUMNS `dx=0` (`x=0..15`) & `dx=2` (`x=32..47`):
    #    Projecting plank ends, open water gaps, rope hangers & sagging braided rails
    # --------------------------------------------------------------------------
    # Irregular hand-sawn plank ends protruding 1px into side columns (`x=15` & `x=32`)
    for plank_idx in range(16):
        y0 = plank_idx * 4
        ph = hash2d(plank_idx, 1, 613)
        if ph % 4 == 0:
            continue  # Slight jagged gap on select planks so silhouette breathes
        for dy in range(3):
            y = y0 + dy
            cv.px(15, y, rc("wood", 4 if dy == 0 else 3))
            cv.px(32, y, rc("darkwood", 3 if dy == 0 else 1))
        cv.px(15, y0 + 3, rc("darkwood", 1))
        cv.px(32, y0 + 3, rc("darkwood", 0))

    # Vertical & diagonal rope hangers every 8px (`y = 14, 22, 30, 38, 46`) leaving water visible between hangers!
    for y_hanger in (14, 22, 30, 38, 46):
        t = (y_hanger - 7) / 48.0
        sag = math.sin(math.pi * t)
        lx_rail = int(round(8.2 + 2.8 * sag))
        rx_rail = int(round(38.8 - 2.8 * sag))
        # Diagonal hanger rope down to deck stringer knot (`x=15` / `x=32`), leaving open water in between!
        cv.line(lx_rail + 1, y_hanger + 1, 15, y_hanger + 3, rc("straw", 3))
        cv.line(lx_rail + 1, y_hanger + 2, 15, y_hanger + 4, rc("wood", 1))
        cv.px(15, y_hanger + 3, rc("straw", 4))

        cv.line(rx_rail - 1, y_hanger + 1, 32, y_hanger + 3, rc("straw", 3))
        cv.line(rx_rail - 1, y_hanger + 2, 32, y_hanger + 4, rc("wood", 0))
        cv.px(32, y_hanger + 3, rc("straw", 3))

    # Sagging thick braided hemp main handrails (`y=7..55`) curving noticeably inward at mid-span!
    for y in range(7, 56):
        t = (y - 7) / 48.0
        sag = math.sin(math.pi * t)
        lx = int(round(8.2 + 2.8 * sag))
        rx = int(round(38.8 - 2.8 * sag))
        braid = (y % 3)

        # Left 3px braided hemp cable (`lx-1 .. lx+1`, leaving `x=12..14` open water except at hangers!)
        cv.px(lx - 1, y, rc("wood", 1))
        cv.px(lx, y, rc("straw", 5 if braid == 0 else 4))
        cv.px(lx + 1, y, rc("straw", 3 if braid != 1 else 2))

        # Right 3px braided hemp cable (`rx-1 .. rx+1`, leaving `x=33..35` open water except at hangers!)
        cv.px(rx - 1, y, rc("straw", 4 if braid == 0 else 3))
        cv.px(rx, y, rc("straw", 3 if braid != 2 else 2))
        cv.px(rx + 1, y, rc("wood", 0))

    # Draw the 4 sturdy timber end-posts (`y=2..14` top pair, `y=48..60` bottom pair)
    _draw_rope_bridge_post(cv, 7, 2, is_right=False)
    _draw_rope_bridge_post(cv, 36, 2, is_right=True)
    _draw_rope_bridge_post(cv, 7, 48, is_right=False)
    _draw_rope_bridge_post(cv, 36, 48, is_right=True)

    # Heavy horizontal cross-tie beams connecting top/bottom posts into the bridge deck
    for cy_tie in (7, 54):
        cv.hline(12, 15, cy_tie, rc("straw", 4))
        cv.hline(12, 15, cy_tie + 1, rc("wood", 2))
        cv.hline(32, 35, cy_tie, rc("straw", 3))
        cv.hline(32, 35, cy_tie + 1, rc("darkwood", 1))

    # Programmatic verifications: center column 100% opaque, outer water margins 100% transparent
    _assert_lower_opaque(cv, "bd-v5-bridge-rope-ns", 16, 0, 31, 63)
    _assert_rect_transparent(cv, "bd-v5-bridge-rope-ns", 0, 0, 6, 63)
    _assert_rect_transparent(cv, "bd-v5-bridge-rope-ns", 41, 0, 47, 63)

    return [cv]


# ==============================================================================
# 5. bd-v5-wooden-jetty-pier (3x2 = 48x32px, 1f, Water Jetty)
# ==============================================================================


def build_wooden_jetty_pier() -> list[Canvas]:
    """Wooden water jetty with 100% opaque walkway `x=0..47, y=0..15` & wet pilings `y=16..31`."""
    cv = Canvas(48, 32)

    # --------------------------------------------------------------------------
    # TOP ROW `dy=0` (`x=0..47, y=0..15`): MUST BE 100% OPAQUE WALKWAY DECK
    # --------------------------------------------------------------------------
    # Vertical 4px oak/cedar pier planks (`x=0..45`) + heavy end-cap timber (`x=46..47`)
    for y in range(16):
        for x in range(48):
            # North stringer curb (`y=0..1`)
            if y == 0:
                cv.px(x, y, rc("darkwood", 1 if x < 46 else 0))
                continue
            if y == 1:
                if x % 8 == 3 and x < 45:
                    cv.px(x, y, rc("steel", 4))  # Iron curb bolt head
                else:
                    cv.px(x, y, rc("cedar", 4 if (x % 6 != 0) else 3))
                continue

            # South bullnose stringer curb (`y=14..15`)
            if y == 14:
                if x % 8 == 3 and x < 45:
                    cv.px(x, y, rc("steel", 3))
                else:
                    cv.px(x, y, rc("cedar", 5 if x < 45 else 4))
                continue
            if y == 15:
                cv.px(x, y, rc("wood", 3 if (x % 4 != 0) else 2))
                continue

            # Right pier-head transverse cap timber (`x=46..47, y=2..13`)
            if x == 46:
                cv.px(x, y, rc("cedar", 4 if y < 10 else 3))
                continue
            if x == 47:
                cv.px(x, y, rc("darkwood", 1))
                continue

            # Main vertical N-S oak pier planks (`plank_id = x // 4`, `rx = x % 4`)
            plank_id = x // 4
            rx = x % 4
            ph = hash2d(plank_id, 0, 701)
            gh = hash2d(x, y, 709)
            use_cedar = (ph % 3 == 0)

            if rx == 3:
                # Warm dark wood plank seam (100% opaque, zero `#000000`)
                cv.px(x, y, rc("darkwood", 1 if (gh & 3) != 0 else 2))
            elif y in (3, 12) and rx == 1:
                # Deck plank iron nail heads along north/south joists
                cv.px(x, y, rc("steel", 2 if y == 12 else 3))
            elif rx == 0:
                # Sunlit left edge of each vertical plank
                cv.px(x, y, rc("cedar", 4) if use_cedar else rc("wood", 5))
            else:
                # Staggered horizontal butt-joint on select planks for authentic pier carpentry
                butt_y = 7 if (plank_id % 5 == 2) else (9 if (plank_id % 5 == 4) else -1)
                if y == butt_y:
                    cv.px(x, y, rc("darkwood", 2))
                else:
                    if use_cedar:
                        tone = 3 + (1 if (gh & 7) == 0 else 0) - (1 if (gh & 9) == 1 else 0)
                        cv.px(x, y, rc("cedar", tone))
                    else:
                        tone = 4 + (1 if (gh & 11) == 0 else 0) - (1 if (gh & 7) == 1 else 0)
                        cv.px(x, y, rc("wood", tone))

    # Mooring Details on Right Pier Head (`x=34..45, y=3..13`, all 100% opaque!)
    # 1) Coiled braided hemp mooring rope resting on deck (`x=34..40, y=7..13`)
    rope_coil_cx, rope_coil_cy = 37.0, 10.2
    for y in range(7, 14):
        for x in range(34, 41):
            d = ((x - rope_coil_cx) / 3.3) ** 2 + ((y - rope_coil_cy) / 2.9) ** 2
            if d <= 1.05:
                if d > 0.78:
                    cv.px(x, y, rc("straw", 1 if (x + y > 47) else 3))
                elif d > 0.32:
                    cv.px(x, y, rc("straw", 5 if (x + y) % 2 == 0 else 4))
                else:
                    cv.px(x, y, rc("straw", 2))
    # Rope line leading from coil up around the bollard neck
    cv.line(39, 9, 41, 7, rc("straw", 4))
    cv.hline(41, 44, 7, rc("straw", 3))
    cv.px(42, 7, rc("straw", 5))

    # 2) Heavy oak & cast-iron mooring bollard (`x=41..45, y=3..10`) + short deck shadow
    cv.px(45, 9, rc("darkwood", 1))
    cv.px(45, 10, rc("darkwood", 1))
    cv.rect(41, 4, 44, 9, rc("wood", 3))
    cv.vline(41, 4, 9, rc("wood", 5))
    cv.vline(44, 4, 9, rc("darkwood", 1))
    cv.hline(41, 44, 9, rc("darkwood", 0))
    # Rounded iron cap & horizontal cross-horn pin on bollard (`y=3..5`)
    cv.hline(41, 44, 3, rc("steel", 2))
    cv.hline(41, 44, 4, rc("steel", 5))
    cv.px(44, 4, rc("steel", 3))
    cv.px(40, 5, rc("steel", 4))  # Left mooring horn
    cv.px(45, 5, rc("steel", 2))  # Right mooring horn
    # Re-affirm hemp wrap across front of bollard waist (`y=7`)
    cv.px(41, 7, rc("straw", 5))
    cv.px(42, 7, rc("straw", 4))
    cv.px(43, 7, rc("straw", 3))
    cv.px(44, 7, rc("straw", 1))

    # --------------------------------------------------------------------------
    # BOTTOM ROW `dy=1` (`x=0..47, y=16..31`):
    # 3/4 Front Timber Fascia (`y=16..19`), 4 Wet Pilings (`y=16..28`) & Water Ripples
    # --------------------------------------------------------------------------
    # 1) 3/4 Front Timber Fascia Beam (`x=0..47, y=16..19`)
    for x in range(48):
        cv.px(x, 16, rc("wood", 4 if x < 46 else 2))
        cv.px(x, 17, rc("wood", 3 if (x % 6 != 0) else 2))
        cv.px(x, 18, rc("darkwood", 2))
        cv.px(x, 19, rc("darkwood", 0))
    # Protruding cross-joist end-blocks & iron plates along fascia
    for jx in (5, 17, 30, 42):
        cv.rect(jx - 1, 16, jx + 1, 18, rc("cedar", 3))
        cv.hline(jx - 1, jx + 1, 16, rc("cedar", 4))
        cv.px(jx, 17, rc("steel", 3))
        cv.hline(jx - 1, jx + 1, 19, rc("darkwood", 0))

    # Diagonal under-pier timber knee braces (`y=20..22`) flanking pilings
    brace_pairs = [(8, 20, 10, 22), (14, 22, 16, 20), (20, 20, 22, 22), (33, 20, 35, 22), (39, 22, 41, 20)]
    for bx0, by0, bx1, by1 in brace_pairs:
        cv.line(bx0, by0, bx1, by1, rc("darkwood", 2))
        cv.px(bx0, by0 + 1, rc("darkwood", 0))

    # 2) Four Heavy Water-Darkened Vertical Timber Pilings (`y=16..28`)
    #    Placed at `x=3..7`, `x=15..19`, `x=28..32`, `x=41..45`
    piling_xs = [3, 15, 28, 41]
    for p_i, px0 in enumerate(piling_xs):
        for y in range(17, 29):
            wet = y >= 23  # Water-soaked bio-fouling zone
            damp = y in (21, 22)
            for dx in range(5):
                x = px0 + dx
                if dx == 0:
                    c = rc("darkwood", 0 if wet else 1)
                elif dx == 4:
                    c = rc("darkwood", 0)
                elif wet:
                    c = rc("darkwood", 2 if dx == 1 else 1)
                elif damp:
                    c = rc("darkwood", 3 if dx == 1 else (2 if dx == 2 else 1))
                else:
                    c = rc("wood", 4 if dx == 1 else (3 if dx == 2 else 2))
                cv.px(x, y, c)

        # Hemp lashing / iron strap right below fascia (`y=19..20`)
        cv.hline(px0, px0 + 4, 19, rc("straw", 1))
        cv.px(px0 + 1, 19, rc("straw", 4))
        cv.px(px0 + 2, 19, rc("straw", 3))
        cv.px(px0 + 3, 19, rc("straw", 2))

        # Barnacles & green waterline algae/moss (`y=23..27`)
        cv.px(px0 + 1, 24, rc("moss", 3))
        cv.px(px0 + 2, 24, rc("moss", 2))
        cv.px(px0 + 1, 25, rc("moss", 4))
        cv.px(px0 + 3, 25, rc("midori", 2))
        cv.px(px0 + 2, 26, rc("moss", 1))
        # Pale tiny barnacle specks
        cv.px(px0 + 2, 23 + (p_i % 2), rc("cream", 4))
        cv.px(px0 + 3, 26, rc("kinari", 3))

        # Crisp `glass[5..6]` / `teal[4]` water-line collar & ripples around each piling (`y=27..30`)
        # NO dark land shadow!
        cv.hline(px0 - 1, px0 + 5, 28, rc("glass", 5))
        cv.px(px0 + 1, 28, rc("glass", 6))
        cv.px(px0 + 2, 28, rc("white", 5))
        cv.px(px0 + 3, 28, rc("glass", 6))
        # Secondary outer ripple arc at `y=29..30`
        cv.px(px0 - 2, 29, rc("teal", 4))
        cv.px(px0 - 1, 29, rc("glass", 5))
        cv.px(px0 + 5, 29, rc("glass", 5))
        cv.px(px0 + 6, 29, rc("teal", 4))
        cv.px(px0 + 1, 30, rc("teal", 4))
        cv.px(px0 + 3, 30, rc("glass", 5))

    # Subtle ambient water glint ticks between pilings (`y=29..30`)
    cv.hline(10, 12, 29, rc("teal", 4))
    cv.px(11, 29, rc("glass", 5))
    cv.hline(22, 25, 30, rc("teal", 4))
    cv.px(23, 30, rc("glass", 5))
    cv.hline(35, 37, 29, rc("teal", 4))
    cv.px(36, 29, rc("glass", 5))

    # Programmatic verification: top row `y=0..15, x=0..47` 100% opaque!
    _assert_lower_opaque(cv, "bd-v5-wooden-jetty-pier", 0, 0, 47, 15)

    return [cv]


# ==============================================================================
# Entrypoint
# ==============================================================================


def build_all() -> list[str]:
    """Generate and verify all 5 Pack J-B sprites for Worker W04."""
    built: list[str] = []

    save_png_kit("bd-v5-cliff-cave-lair", build_cliff_cave_lair(), rep_frame=2)
    built.append("bd-v5-cliff-cave-lair")

    save_png_kit("bd-v5-crag-arch-overpass", build_crag_arch_overpass(), rep_frame=0)
    built.append("bd-v5-crag-arch-overpass")

    save_png_kit("bd-v5-bridge-stone-ew", build_bridge_stone_ew(), rep_frame=0)
    built.append("bd-v5-bridge-stone-ew")

    save_png_kit("bd-v5-bridge-rope-ns", build_bridge_rope_ns(), rep_frame=0)
    built.append("bd-v5-bridge-rope-ns")

    save_png_kit("bd-v5-wooden-jetty-pier", build_wooden_jetty_pier(), rep_frame=0)
    built.append("bd-v5-wooden-jetty-pier")

    return built


if __name__ == "__main__":
    build_all()
