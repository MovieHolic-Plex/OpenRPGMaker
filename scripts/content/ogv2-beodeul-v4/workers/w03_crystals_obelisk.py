#!/usr/bin/env python3
"""Worker W03 — Pack C Faceted Crystal Clusters, Floating Obelisk & Orb Pedestal.

Generates 6 multi-frame 12-frame kits for `beodeul-ogv2-v4`:
1. `bd-v4-crystal-amethyst` (2x2 = 32x32px, 12f)
2. `bd-v4-crystal-azure`    (2x2 = 32x32px, 12f)
3. `bd-v4-crystal-crimson`  (1x2 = 16x32px, 12f)
4. `bd-v4-crystal-emerald`  (1x2 = 16x32px, 12f)
5. `bd-v4-obelisk-float`    (2x3 = 32x48px, 12f)
6. `bd-v4-orb-pedestal`     (1x2 = 16x32px, 12f)

Locked 100% to `fable-city.json` (`pv=0, av=0, #000000=0px`), using crisp straight
geometric crystal prism facets, 3/4 top-down planes, material-native contours, and
static stationary plinths/bases for clean tile deduplication.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

WORKERS_DIR = Path(__file__).resolve().parent
if str(WORKERS_DIR) not in sys.path:
    sys.path.insert(0, str(WORKERS_DIR))

from ogv2_craft import (  # noqa: E402
    Canvas,
    Color,
    draw_ground_shadow,
    draw_sparkle,
    hash2d,
    rc,
    save_png_kit,
    scatter_moss,
)


# ==============================================================================
# Shared Faceted Hexagonal Prism & Craggy Rock Helpers
# ==============================================================================


def draw_faceted_prism(
    cv: Canvas,
    *,
    apex_x: float,
    apex_y: int,
    base_x: float,
    base_y: int,
    crown_h: int,
    hw_top: float,
    hw_bot: float,
    ridge1_frac: float,
    ridge2_frac: float,
    palette_map: dict[str, Color],
    glow_level: float = 0.0,
    sheen_phase: int = -999,
    flat_table: bool = False,
) -> None:
    """Sculpt a sharp, straight-edged 3/4 hexagonal crystal prism.

    Renders:
    - Pointed (or emerald step-cut `flat_table`) pyramidal crown with top-left
      sunlit facet, crisp ridge highlight, and shaded right crown facet.
    - 3/4 downward chevron girdle separating the crown from the prism shaft.
    - 2 or 3 straight geometric shaft planes (bright left sunlit plane, central
      breathing core facet, deep shadow right facet) + diagonal refraction lines.
    - Material-native jewel contours (`contour_lit` on sunlit left, `contour_dark`
      on shaded right & tip).
    """
    if base_y <= apex_y + 2:
        return
    girdle_y = apex_y + max(2, crown_h)
    total_h = max(1, base_y - apex_y)

    c_cont_lit = palette_map["contour_lit"]
    c_cont_dark = palette_map["contour_dark"]
    c_spec = palette_map["spec"]
    c_crown_lit = palette_map["crown_lit"]
    c_crown_mid = palette_map["crown_mid"]
    c_crown_dark = palette_map["crown_dark"]
    c_left_hi = palette_map["left_hi"]
    c_left_lo = palette_map["left_lo"]
    c_mid_glow = palette_map["mid_glow"]
    c_mid_hi = palette_map["mid_hi"]
    c_mid_lo = palette_map["mid_lo"]
    c_right_hi = palette_map["right_hi"]
    c_right_lo = palette_map["right_lo"]

    for y in range(apex_y, base_y + 1):
        t_all = (y - apex_y) / total_h
        cx = apex_x + (base_x - apex_x) * t_all

        if y <= girdle_y:
            ct = (y - apex_y) / max(1, crown_h)
            if flat_table:
                hw = hw_top * (0.42 + 0.58 * ct)
            else:
                hw = max(0.35, hw_top * ct)
        else:
            st = (y - girdle_y) / max(1, base_y - girdle_y)
            hw = hw_top * (1.0 - st) + hw_bot * st

        xl = int(round(cx - hw))
        xr = int(round(cx + hw))

        # Needle-sharp tip pixel
        if y == apex_y and not flat_table:
            cv.px(int(round(cx)), y, c_cont_dark)
            continue
        if y == apex_y + 1 and not flat_table and xr - xl <= 1:
            cv.px(xl, y, c_cont_lit)
            cv.px(xr, y, c_spec if xr == xl else c_cont_dark)
            if xr > xl:
                cv.px(xl, y, c_spec)
            continue

        r1 = int(round(cx + ridge1_frac * hw))
        r2 = int(round(cx + ridge2_frac * hw))
        three_face = (xr - xl) >= 5 and r2 > r1

        for x in range(xl, xr + 1):
            # Outer straight prism contours
            if x == xl:
                cv.px(x, y, c_cont_lit if y < base_y - 1 else c_cont_dark)
                continue
            if x == xr:
                cv.px(x, y, c_cont_dark)
                continue
            if flat_table and y == apex_y:
                cv.px(x, y, c_cont_lit if x <= r1 else c_cont_dark)
                continue

            # 3/4 downward chevron girdle row (1px lower at the front ridge)
            girdle_row = girdle_y + (1 if abs(x - r1) <= 1 else 0)

            if y < girdle_row:
                # Pyramidal crown facets
                if flat_table and y == apex_y + 1:
                    col = c_spec if x <= r1 else c_crown_lit
                elif x < r1:
                    col = c_spec if (y <= apex_y + 2 and x == xl + 1) else c_crown_lit
                elif x == r1:
                    col = c_spec
                elif three_face and x <= r2:
                    col = c_crown_mid
                else:
                    col = c_crown_dark
            elif y == girdle_row:
                # Crisp 3/4 girdle catchlight
                if x <= r1:
                    col = c_spec
                elif three_face and x <= r2:
                    col = c_crown_lit
                else:
                    col = c_crown_mid
            else:
                # Straight prism shaft planes
                st = (y - girdle_y) / max(1, base_y - girdle_y)
                diag = (x + y) - sheen_phase
                on_sheen = diag in (0, 1)
                cleavage = ((x * 2 + y) % 9 == 0) and st < 0.78

                if x < r1:
                    # Bright sunlit left plane
                    col = c_left_hi if st < 0.58 else c_left_lo
                    if on_sheen:
                        col = c_spec
                    elif cleavage:
                        col = c_crown_lit
                elif x == r1:
                    # Razor-sharp primary vertical/angled facet ridge
                    if st < 0.42 or on_sheen:
                        col = c_spec
                    elif st < 0.80:
                        col = c_crown_lit
                    else:
                        col = c_left_hi
                elif three_face and x < r2:
                    # Mid-front jewel plane with breathing inner mana heart
                    in_heart = 0.22 <= st <= 0.76
                    if on_sheen:
                        col = c_crown_lit
                    elif in_heart and glow_level > 0.68:
                        col = c_mid_glow
                    elif in_heart and glow_level > 0.34:
                        col = c_mid_hi
                    else:
                        col = c_mid_hi if st < 0.50 else c_mid_lo
                elif three_face and x == r2:
                    # Secondary facet ridge between mid-front and right shadow
                    col = c_mid_hi if (st < 0.45 or glow_level > 0.6) else c_mid_lo
                else:
                    # Deep shadow right plane
                    if on_sheen and st < 0.55:
                        col = c_mid_lo
                    else:
                        col = c_right_hi if st < 0.44 else c_right_lo

            cv.px(x, y, col)


def sculpt_rock_boulder(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    ramp: str = "ibushi",
    top_idx: int = 4,
    mid_idx: int = 2,
    shade_idx: int = 1,
    contour_idx: int = 0,
    seed: int = 11,
) -> None:
    """Sculpt an angular chiseled 3/4 rock boulder (flat-ish top shelf + craggy front)."""
    pts: set[tuple[int, int]] = set()
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            nx = (x - cx) / max(1.0, float(rx))
            ny = (y - cy) / max(1.0, float(ry))
            ang_d = max(
                abs(nx) * 0.88 + abs(ny) * 0.52,
                abs(nx) * 0.48 + abs(ny) * 0.92,
                nx * nx + ny * ny,
            )
            jag = ((hash2d(x // 2, y // 2, seed) % 5) - 2) * 0.06
            if ang_d + jag <= 1.0:
                pts.add((x, y))

    for x, y in pts:
        is_edge = any(
            (x + dx, y + dy) not in pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            cv.px(x, y, rc(ramp, contour_idx))
            continue
        rel_y = (y - cy) / max(1.0, float(ry))
        rel_x = (x - cx) / max(1.0, float(rx))
        h = hash2d(x, y, seed + 7)
        if rel_y < -0.20 and rel_x < 0.48:
            idx = top_idx + (1 if (h % 5 == 0 and rel_x < 0.0) else 0)
        elif rel_x < -0.15 and rel_y < 0.35:
            idx = mid_idx + 1
        elif rel_x > 0.32 or rel_y > 0.42:
            idx = shade_idx
        else:
            idx = mid_idx + (1 if (h % 6 == 0) else 0)
        cv.px(x, y, rc(ramp, idx))


# ==============================================================================
# 1. bd-v4-crystal-amethyst (2x2 = 32x32px, 12 frames, land)
# ==============================================================================


def build_crystal_amethyst() -> None:
    """Erupting cluster of 5 hexagonal violet-amethyst spires on mossy dark stone."""
    w, h, n_frames = 32, 32, 12

    # Authentic violet-orchid amethyst ramp blending sunlit pink[4..5]/white[5]
    # with cool violet concrete[1..2]/pink[2..3] and deep royal plum ink[1..2]/pink[0..1]
    amethyst_pal: dict[str, Color] = {
        "contour_lit": rc("pink", 0),
        "contour_dark": rc("ink", 1),
        "spec": rc("white", 6),
        "crown_lit": rc("white", 5),
        "crown_mid": rc("pink", 4),
        "crown_dark": rc("concrete", 2),
        "left_hi": rc("pink", 5),
        "left_lo": rc("pink", 4),
        "mid_glow": rc("pink", 4),
        "mid_hi": rc("pink", 3),
        "mid_lo": rc("concrete", 2),
        "right_hi": rc("pink", 1),
        "right_lo": rc("ink", 2),
    }
    amethyst_back_pal: dict[str, Color] = {
        **amethyst_pal,
        "contour_lit": rc("ink", 1),
        "left_hi": rc("pink", 4),
        "left_lo": rc("pink", 3),
        "mid_glow": rc("pink", 3),
        "mid_hi": rc("concrete", 2),
        "mid_lo": rc("concrete", 1),
        "right_hi": rc("pink", 0),
        "right_lo": rc("ink", 1),
    }

    # Deterministic static back-rock & ground shadow canvas
    static_back = Canvas(w, h)
    draw_ground_shadow(
        static_back, 16.0, 28.5, 13.8, 3.1,
        outer=rc("pavement", 1), inner=rc("ink", 0),
    )
    # Jagged dark stone & geode matrix bed (`ibushi` + `stone` + `moss`)
    sculpt_rock_boulder(static_back, 8, 24, 7, 5, ramp="ibushi", top_idx=4, mid_idx=2, shade_idx=1, seed=101)
    sculpt_rock_boulder(static_back, 23, 24, 7, 5, ramp="stone", top_idx=3, mid_idx=2, shade_idx=1, seed=107)
    sculpt_rock_boulder(static_back, 16, 23, 9, 5, ramp="ibushi", top_idx=3, mid_idx=2, shade_idx=1, seed=113)
    scatter_moss(static_back, 2, 21, 11, 27, density=4, seed=121, ramp="moss")
    scatter_moss(static_back, 21, 21, 29, 27, density=4, seed=127, ramp="moss")

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = static_back.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        glow = 0.5 + 0.5 * math.sin(phase)
        sheen = 10 + int(round((f / n_frames) * 30))

        # 1) Back-left angled amethyst prism
        draw_faceted_prism(
            cv,
            apex_x=7.8, apex_y=6, base_x=11.2, base_y=23,
            crown_h=5, hw_top=2.7, hw_bot=2.3,
            ridge1_frac=-0.12, ridge2_frac=0.36,
            palette_map=amethyst_back_pal,
            glow_level=glow * 0.85,
            sheen_phase=sheen - 4,
        )

        # 2) Back-right angled amethyst prism
        draw_faceted_prism(
            cv,
            apex_x=23.2, apex_y=7, base_x=19.8, base_y=23,
            crown_h=5, hw_top=2.7, hw_bot=2.3,
            ridge1_frac=-0.16, ridge2_frac=0.34,
            palette_map=amethyst_back_pal,
            glow_level=glow * 0.85,
            sheen_phase=sheen + 3,
        )

        # 3) Tall commanding central hexagonal amethyst spire
        draw_faceted_prism(
            cv,
            apex_x=15.2, apex_y=2, base_x=15.5, base_y=25,
            crown_h=6, hw_top=4.3, hw_bot=3.9,
            ridge1_frac=-0.18, ridge2_frac=0.30,
            palette_map=amethyst_pal,
            glow_level=glow,
            sheen_phase=sheen,
        )
        # Breathing inner amethyst luminescence & lilac-violet internal refraction
        cv.vline(16, 10, 21, rc("concrete", 2))
        cv.vline(17, 11, 22, rc("pink", 2))
        if glow > 0.25:
            c_vein_outer = rc("pink", 4 if glow > 0.58 else 3)
            c_vein_core = rc("white", 5) if glow > 0.76 else rc("pink", 5)
            cv.vline(15, 11, 20, c_vein_outer)
            cv.px(16, 14, c_vein_outer)
            cv.px(16, 15, c_vein_outer)
            if glow > 0.48:
                cv.vline(15, 13, 18, c_vein_core)
                cv.px(16, 15, c_vein_core)

        # 4) Front-left low jutting shard
        draw_faceted_prism(
            cv,
            apex_x=3.2, apex_y=14, base_x=9.8, base_y=26,
            crown_h=4, hw_top=2.6, hw_bot=2.1,
            ridge1_frac=-0.10, ridge2_frac=0.35,
            palette_map=amethyst_pal,
            glow_level=glow * 0.9,
            sheen_phase=sheen - 6,
        )

        # 5) Front-right medium jutting shard
        draw_faceted_prism(
            cv,
            apex_x=28.0, apex_y=13, base_x=21.0, base_y=26,
            crown_h=4, hw_top=2.8, hw_bot=2.3,
            ridge1_frac=-0.15, ridge2_frac=0.35,
            palette_map=amethyst_pal,
            glow_level=glow * 0.9,
            sheen_phase=sheen + 5,
        )

        # Chunky foreground craggy stone teeth & mossy geode rim gripping the bases
        sculpt_rock_boulder(cv, 6, 27, 5, 3, ramp="ibushi", top_idx=4, mid_idx=2, shade_idx=1, seed=131)
        sculpt_rock_boulder(cv, 25, 27, 5, 3, ramp="stone", top_idx=3, mid_idx=2, shade_idx=1, seed=137)
        sculpt_rock_boulder(cv, 15, 28, 7, 3, ramp="ibushi", top_idx=3, mid_idx=2, shade_idx=1, seed=149)

        for rx_p, ry_p, r_c in (
            (10, 24, rc("ibushi", 4)), (11, 24, rc("ibushi", 3)), (11, 25, rc("ibushi", 2)),
            (12, 25, rc("stone", 2)), (14, 25, rc("ibushi", 1)), (17, 25, rc("ibushi", 0)),
            (19, 24, rc("stone", 3)), (19, 25, rc("stone", 1)), (20, 25, rc("ibushi", 1)),
        ):
            cv.px(rx_p, ry_p, r_c)

        # Creeping moss tufts on foreground rock shelves
        for mx, my, mi in (
            (3, 26, 2), (4, 26, 4), (5, 26, 3), (5, 27, 2), (8, 28, 3), (9, 28, 4),
            (21, 28, 3), (22, 27, 4), (23, 27, 2), (26, 26, 4), (27, 27, 3),
        ):
            cv.px(mx, my, rc("moss", mi))

        # Two miniature front crystal buds + violet-pink bounce-light on stone ledges
        bud_hi = rc("pink", 5 if glow > 0.6 else 4)
        cv.px(12, 26, bud_hi)
        cv.px(13, 26, rc("pink", 2))
        cv.px(19, 26, bud_hi)
        cv.px(20, 26, rc("pink", 1))

        bounce_c = rc("pink", 3 if glow > 0.55 else 2)
        for bx, by in ((8, 25), (9, 25), (14, 26), (16, 26), (22, 25)):
            cv.px(bx, by, bounce_c)

        # Sequential 12-frame crisp star sparkles placed on facet ridges/girdles
        glints = [
            (14, 8, [0, 1, 2, 1, 0, 0, 0, 0, 0, 0, 0, 0]),
            (8, 10, [0, 0, 0, 1, 2, 1, 0, 0, 0, 0, 0, 0]),
            (26, 16, [0, 0, 0, 0, 0, 0, 1, 2, 1, 0, 0, 0]),
            (14, 4, [0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 1]),
        ]
        for gx, gy, sched in glints:
            s = sched[f]
            if s > 0:
                draw_sparkle(cv, gx, gy, s, core=rc("white", 6), arm=rc("pink", 5))

        frames.append(cv)

    save_png_kit("bd-v4-crystal-amethyst", frames, rep_frame=2)


# ==============================================================================
# 2. bd-v4-crystal-azure (2x2 = 32x32px, 12 frames, land)
# ==============================================================================


def build_crystal_azure() -> None:
    """elven_journey dungeon mana crystal cluster: 6 sky-azure & sapphire prisms + mana motes."""
    w, h, n_frames = 32, 32, 12

    azure_pal: dict[str, Color] = {
        "contour_lit": rc("glass", 1),
        "contour_dark": rc("navy", 0),
        "spec": rc("white", 6),
        "crown_lit": rc("glass", 6),
        "crown_mid": rc("glass", 5),
        "crown_dark": rc("blue", 3),
        "left_hi": rc("glass", 6),
        "left_lo": rc("glass", 5),
        "mid_glow": rc("glass", 5),
        "mid_hi": rc("blue", 4),
        "mid_lo": rc("glass", 3),
        "right_hi": rc("blue", 2),
        "right_lo": rc("glass", 1),
    }
    azure_sapphire_pal: dict[str, Color] = {
        **azure_pal,
        "contour_lit": rc("blue", 1),
        "left_hi": rc("blue", 5),
        "left_lo": rc("glass", 4),
        "mid_glow": rc("glass", 5),
        "mid_hi": rc("blue", 3),
        "mid_lo": rc("blue", 2),
        "right_hi": rc("blue", 1),
        "right_lo": rc("navy", 1),
    }

    static_back = Canvas(w, h)
    draw_ground_shadow(
        static_back, 16.0, 28.5, 13.8, 3.0,
        outer=rc("pavement", 1), inner=rc("ink", 0),
    )
    # Weathered blue-slate & mossy dungeon rock bed
    sculpt_rock_boulder(static_back, 9, 24, 7, 4, ramp="kawara", top_idx=4, mid_idx=2, shade_idx=1, seed=201)
    sculpt_rock_boulder(static_back, 23, 24, 7, 4, ramp="kawara", top_idx=4, mid_idx=2, shade_idx=1, seed=211)
    sculpt_rock_boulder(static_back, 16, 23, 8, 4, ramp="ibushi", top_idx=4, mid_idx=2, shade_idx=1, seed=223)
    scatter_moss(static_back, 2, 22, 10, 27, density=4, seed=229, ramp="moss")
    scatter_moss(static_back, 22, 22, 29, 27, density=4, seed=233, ramp="moss")

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = static_back.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        pulse = 0.5 + 0.5 * math.sin(phase)
        sheen = 9 + int(round((f / n_frames) * 30))

        # 1) Back-left tall sapphire twin prism
        draw_faceted_prism(
            cv,
            apex_x=9.0, apex_y=5, base_x=11.5, base_y=23,
            crown_h=5, hw_top=2.7, hw_bot=2.4,
            ridge1_frac=-0.14, ridge2_frac=0.35,
            palette_map=azure_sapphire_pal,
            glow_level=pulse * 0.9,
            sheen_phase=sheen - 3,
        )

        # 2) Back-right slender sapphire needle
        draw_faceted_prism(
            cv,
            apex_x=22.5, apex_y=5, base_x=19.8, base_y=23,
            crown_h=5, hw_top=2.5, hw_bot=2.2,
            ridge1_frac=-0.15, ridge2_frac=0.35,
            palette_map=azure_sapphire_pal,
            glow_level=pulse * 0.85,
            sheen_phase=sheen + 4,
        )

        # 3) Tallest central sky-azure elven_journey mana prism
        draw_faceted_prism(
            cv,
            apex_x=16.0, apex_y=2, base_x=16.0, base_y=25,
            crown_h=6, hw_top=4.3, hw_bot=3.8,
            ridge1_frac=-0.18, ridge2_frac=0.32,
            palette_map=azure_pal,
            glow_level=pulse,
            sheen_phase=sheen,
        )

        # 4) Far-left angled azure shard
        draw_faceted_prism(
            cv,
            apex_x=3.2, apex_y=12, base_x=9.4, base_y=25,
            crown_h=4, hw_top=2.5, hw_bot=2.1,
            ridge1_frac=-0.10, ridge2_frac=0.35,
            palette_map=azure_pal,
            glow_level=pulse * 0.85,
            sheen_phase=sheen - 6,
        )

        # 5) Far-right broad azure prism
        draw_faceted_prism(
            cv,
            apex_x=28.2, apex_y=11, base_x=21.6, base_y=25,
            crown_h=5, hw_top=2.8, hw_bot=2.4,
            ridge1_frac=-0.15, ridge2_frac=0.34,
            palette_map=azure_pal,
            glow_level=pulse * 0.9,
            sheen_phase=sheen + 6,
        )

        # Pulsing branched inner mana veins inside central & twin spires
        vein_bright = rc("white", 6) if pulse > 0.72 else rc("glass", 6 if pulse > 0.4 else 5)
        vein_mid = rc("glass", 5 if pulse > 0.5 else 4)
        cv.vline(16, 11, 21, vein_mid)
        cv.px(15, 14, vein_mid)
        cv.px(17, 16, vein_mid)
        if pulse > 0.35:
            cv.vline(16, 13, 19, vein_bright)
            cv.px(10, 14, vein_mid)
            cv.px(10, 15, vein_bright)

        # 6) Foreground overlapping short sapphire prism for strong 3/4 depth
        draw_faceted_prism(
            cv,
            apex_x=13.0, apex_y=15, base_x=13.8, base_y=27,
            crown_h=4, hw_top=2.6, hw_bot=2.3,
            ridge1_frac=-0.15, ridge2_frac=0.35,
            palette_map=azure_sapphire_pal,
            glow_level=pulse,
            sheen_phase=sheen + 2,
        )

        # Foreground weathered slate ledges & moss tufts
        sculpt_rock_boulder(cv, 7, 27, 5, 3, ramp="kawara", top_idx=4, mid_idx=2, shade_idx=1, seed=241)
        sculpt_rock_boulder(cv, 24, 27, 5, 3, ramp="kawara", top_idx=4, mid_idx=2, shade_idx=1, seed=251)
        sculpt_rock_boulder(cv, 17, 28, 5, 2, ramp="ibushi", top_idx=3, mid_idx=2, shade_idx=1, seed=257)

        for mx, my, mi in (
            (4, 26, 3), (5, 27, 4), (6, 27, 2), (9, 28, 3),
            (21, 28, 2), (22, 28, 3), (25, 26, 4), (26, 27, 3),
        ):
            cv.px(mx, my, rc("moss", mi))

        # Pulsing glowing mana veins through the slate rock cracks
        fissure_c = rc("glass", 5 if pulse > 0.6 else (4 if pulse > 0.25 else 3))
        fissure_hi = rc("glass", 6) if pulse > 0.55 else rc("blue", 4)
        for fx, fy in ((8, 26), (9, 27), (16, 27), (17, 27), (22, 26), (23, 27)):
            cv.px(fx, fy, fissure_c)
        cv.px(9, 26, fissure_hi)
        cv.px(16, 26, fissure_hi)
        cv.px(22, 25, fissure_hi)

        # 2 rising blue mana motes drifting skyward across 12 frames
        for m_idx, (base_mx, start_y, travel) in enumerate(((6, 17, 13), (25, 16, 12))):
            prog = ((f / n_frames) + m_idx * 0.5) % 1.0
            my = start_y - int(round(prog * travel))
            mx = base_mx + int(round(math.sin(phase + m_idx * 2.2) * 1.1))
            if prog < 0.85:
                head_c = rc("white", 6) if prog < 0.45 else rc("glass", 6)
                tail_c = rc("glass", 4) if prog < 0.55 else rc("blue", 3)
                cv.px(mx, my, head_c)
                if prog < 0.68:
                    cv.px(mx, my + 1, tail_c)

        # Crisp 12-frame cross-glints anchored cleanly on girdle intersections
        glints = [
            (15, 8, [0, 1, 2, 1, 0, 0, 0, 0, 0, 0, 0, 0]),
            (9, 9, [0, 0, 0, 0, 1, 2, 1, 0, 0, 0, 0, 0]),
            (26, 15, [0, 0, 0, 0, 0, 0, 0, 1, 2, 1, 0, 0]),
            (13, 18, [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2]),
        ]
        for gx, gy, sched in glints:
            s = sched[f]
            if s > 0:
                draw_sparkle(cv, gx, gy, s, core=rc("white", 6), arm=rc("glass", 6))

        frames.append(cv)

    save_png_kit("bd-v4-crystal-azure", frames, rep_frame=2)


# ==============================================================================
# 3. bd-v4-crystal-crimson (1x2 = 16x32px, 12 frames, land)
# ==============================================================================


def build_crystal_crimson() -> None:
    """Tall slender 1x2 blood-ruby spire trio erupting from dark volcanic basalt."""
    w, h, n_frames = 16, 32, 12

    crimson_pal: dict[str, Color] = {
        "contour_lit": rc("maple", 1),
        "contour_dark": rc("maple", 0),
        "spec": rc("white", 6),
        "crown_lit": rc("pink", 5),
        "crown_mid": rc("red", 4),
        "crown_dark": rc("red", 2),
        "left_hi": rc("red", 5),
        "left_lo": rc("red", 4),
        "mid_glow": rc("red", 4),
        "mid_hi": rc("red", 3),
        "mid_lo": rc("red", 2),
        "right_hi": rc("maple", 2),
        "right_lo": rc("maple", 1),
    }
    crimson_side_pal: dict[str, Color] = {
        **crimson_pal,
        "contour_lit": rc("red", 0),
        "left_hi": rc("red", 5),
        "left_lo": rc("red", 4),
        "right_hi": rc("red", 2),
        "right_lo": rc("maple", 1),
    }

    # Static volcanic basalt (`kuro` + `stone`) bed
    static_back = Canvas(w, h)
    draw_ground_shadow(
        static_back, 8.0, 29.1, 6.8, 2.2,
        outer=rc("pavement", 1), inner=rc("ink", 0),
    )
    sculpt_rock_boulder(static_back, 5, 25, 4, 4, ramp="kuro", top_idx=4, mid_idx=2, shade_idx=1, seed=307)
    sculpt_rock_boulder(static_back, 11, 25, 4, 4, ramp="stone", top_idx=3, mid_idx=2, shade_idx=1, seed=313)
    sculpt_rock_boulder(static_back, 8, 24, 6, 4, ramp="kuro", top_idx=3, mid_idx=2, shade_idx=1, seed=317)

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = static_back.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        pulse = 0.5 + 0.5 * math.sin(phase)
        # Travelling diagonal specular sheen sweeping bottom-to-top across 12 frames
        sheen = 36 - int(round((f / n_frames) * 28))

        # 1) Left-leaning slender blood-ruby spire
        draw_faceted_prism(
            cv,
            apex_x=2.8, apex_y=9, base_x=5.4, base_y=25,
            crown_h=5, hw_top=2.1, hw_bot=1.9,
            ridge1_frac=0.0, ridge2_frac=0.45,
            palette_map=crimson_side_pal,
            glow_level=pulse * 0.85,
            sheen_phase=sheen + 2,
        )

        # 2) Right-leaning slender blood-ruby spire
        draw_faceted_prism(
            cv,
            apex_x=13.0, apex_y=11, base_x=10.8, base_y=25,
            crown_h=5, hw_top=2.1, hw_bot=1.9,
            ridge1_frac=-0.05, ridge2_frac=0.45,
            palette_map=crimson_side_pal,
            glow_level=pulse * 0.85,
            sheen_phase=sheen - 2,
        )

        # 3) Towering central blood-ruby spire with razor-sharp vertical facet ridge at x=8
        draw_faceted_prism(
            cv,
            apex_x=8.0, apex_y=2, base_x=8.0, base_y=26,
            crown_h=6, hw_top=3.2, hw_bot=2.9,
            ridge1_frac=0.0, ridge2_frac=0.50,
            palette_map=crimson_pal,
            glow_level=pulse,
            sheen_phase=sheen,
        )
        # Sculpt razor-sharp vertical ridge at x=8 separating sunlit scarlet-peach (x=6..7)
        # from deep blood-crimson right plane (x=9..10)
        for y in range(8, 25):
            diag = (8 + y) - sheen
            # Sunlit scarlet-peach left plane (x=6..7)
            c_x6 = rc("pink", 5) if (y <= 10 or diag == -1) else rc("red", 5 if y < 17 else 4)
            c_x7 = rc("pink", 5) if diag == 0 else rc("red", 4 if y >= 13 else 5)
            cv.px(6, y, c_x6)
            cv.px(7, y, c_x7)
            # Unmistakable razor-sharp vertical central facet ridge (x=8)
            if y <= 11 or diag in (0, 1):
                cv.px(8, y, rc("white", 6) if (y <= 9 or diag == 0) else rc("pink", 5))
            elif y <= 19:
                cv.px(8, y, rc("pink", 5))
            else:
                cv.px(8, y, rc("red", 5))
            # Deep blood-crimson right plane (x=9..10)
            c_x9 = (
                rc("red", 3)
                if ((pulse > 0.60 and 12 <= y <= 18) or diag in (1, 2))
                else rc("red", 2 if y < 17 else 1)
            )
            cv.px(9, y, c_x9)
            if cv.get(11, y)[3] != 0:
                cv.px(10, y, rc("maple", 2 if y < 15 else 1))

        # 4) Small foreground ruby splinter at base-left
        draw_faceted_prism(
            cv,
            apex_x=5.6, apex_y=19, base_x=6.4, base_y=27,
            crown_h=3, hw_top=1.6, hw_bot=1.5,
            ridge1_frac=0.0, ridge2_frac=0.5,
            palette_map=crimson_pal,
            glow_level=pulse,
            sheen_phase=sheen,
        )

        # Chunky foreground volcanic basalt crags gripping the ruby trio
        sculpt_rock_boulder(cv, 4, 27, 3, 3, ramp="kuro", top_idx=4, mid_idx=2, shade_idx=1, seed=331)
        sculpt_rock_boulder(cv, 11, 27, 4, 3, ramp="kuro", top_idx=4, mid_idx=2, shade_idx=1, seed=337)
        sculpt_rock_boulder(cv, 8, 28, 4, 2, ramp="stone", top_idx=3, mid_idx=2, shade_idx=1, seed=347)
        for bx, by, bc in (
            (3, 25, rc("kuro", 4)), (4, 25, rc("kuro", 5)), (5, 26, rc("kuro", 3)),
            (7, 26, rc("kuro", 2)), (8, 26, rc("stone", 2)), (9, 26, rc("kuro", 1)),
            (11, 25, rc("stone", 3)), (12, 25, rc("kuro", 3)), (12, 26, rc("kuro", 2)),
        ):
            cv.px(bx, by, bc)

        # Crimson ember bounce-light along basalt root seams
        seam_c = rc("red", 4 if pulse > 0.6 else 3)
        cv.px(5, 25, seam_c)
        cv.px(8, 25, seam_c)
        cv.px(10, 26, rc("maple", 3 if pulse > 0.5 else 2))

        # Sequential crisp star glints on facet shoulders/girdles
        glints = [
            (8, 8, [0, 1, 2, 1, 0, 0, 0, 0, 0, 0, 0, 0]),
            (4, 13, [0, 0, 0, 0, 1, 2, 1, 0, 0, 0, 0, 0]),
            (12, 15, [0, 0, 0, 0, 0, 0, 0, 1, 2, 1, 0, 0]),
            (8, 4, [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2]),
        ]
        for gx, gy, sched in glints:
            s = sched[f]
            if s > 0:
                draw_sparkle(cv, gx, gy, s, core=rc("white", 6), arm=rc("pink", 5))

        frames.append(cv)

    save_png_kit("bd-v4-crystal-crimson", frames, rep_frame=2)


# ==============================================================================
# 4. bd-v4-crystal-emerald (1x2 = 16x32px, 12 frames, land)
# ==============================================================================


def build_crystal_emerald() -> None:
    """Mossy forest flagstone rock base with tall step-cut jade-emerald spires."""
    w, h, n_frames = 16, 32, 12

    emerald_pal: dict[str, Color] = {
        "contour_lit": rc("green", 0),
        "contour_dark": rc("green", 0),
        "spec": rc("white", 6),
        "crown_lit": rc("foliage", 6),
        "crown_mid": rc("teal", 5),
        "crown_dark": rc("green", 3),
        "left_hi": rc("green", 5),
        "left_lo": rc("green", 4),
        "mid_glow": rc("teal", 5),
        "mid_hi": rc("teal", 4),
        "mid_lo": rc("green", 3),
        "right_hi": rc("green", 2),
        "right_lo": rc("green", 1),
    }
    jade_side_pal: dict[str, Color] = {
        **emerald_pal,
        "crown_lit": rc("green", 5),
        "left_hi": rc("teal", 5),
        "left_lo": rc("teal", 4),
        "mid_hi": rc("green", 3),
        "mid_lo": rc("teal", 2),
        "right_hi": rc("teal", 2),
        "right_lo": rc("green", 1),
    }

    static_back = Canvas(w, h)
    draw_ground_shadow(
        static_back, 8.0, 29.0, 6.7, 2.2,
        outer=rc("pavement", 1), inner=rc("ink", 0),
    )
    sculpt_rock_boulder(static_back, 5, 25, 4, 4, ramp="flagstone", top_idx=4, mid_idx=2, shade_idx=1, seed=401)
    sculpt_rock_boulder(static_back, 11, 25, 4, 4, ramp="flagstone", top_idx=3, mid_idx=2, shade_idx=1, seed=409)
    sculpt_rock_boulder(static_back, 8, 24, 5, 4, ramp="flagstone", top_idx=4, mid_idx=2, shade_idx=1, seed=419)
    scatter_moss(static_back, 2, 22, 13, 28, density=3, seed=421, ramp="moss")

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = static_back.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        shimmer = 0.5 + 0.5 * math.sin(phase)
        sheen = 12 + int(round((f / n_frames) * 26))

        # 1) Left lower forest-jade prism
        draw_faceted_prism(
            cv,
            apex_x=3.2, apex_y=12, base_x=5.2, base_y=25,
            crown_h=4, hw_top=2.0, hw_bot=1.8,
            ridge1_frac=-0.08, ridge2_frac=0.42,
            palette_map=jade_side_pal,
            glow_level=shimmer * 0.85,
            sheen_phase=sheen - 3,
            flat_table=True,
        )

        # 2) Right medium jade-teal prism
        draw_faceted_prism(
            cv,
            apex_x=12.4, apex_y=8, base_x=10.8, base_y=25,
            crown_h=5, hw_top=2.2, hw_bot=2.0,
            ridge1_frac=-0.12, ridge2_frac=0.42,
            palette_map=jade_side_pal,
            glow_level=shimmer * 0.9,
            sheen_phase=sheen + 3,
            flat_table=True,
        )

        # 3) Tall central step-cut emerald prism (flat emerald table bevel!)
        draw_faceted_prism(
            cv,
            apex_x=7.2, apex_y=2, base_x=7.8, base_y=26,
            crown_h=5, hw_top=3.3, hw_bot=3.0,
            ridge1_frac=-0.16, ridge2_frac=0.36,
            palette_map=emerald_pal,
            glow_level=shimmer,
            sheen_phase=sheen,
            flat_table=True,
        )

        # Crisp step-cut horizontal & diagonal internal refraction planes on main emerald
        refract_rows = (10, 14, 18, 22)
        active_band = f % 4
        for idx_r, ry in enumerate(refract_rows):
            is_lit = idx_r == active_band or ((idx_r + 2) % 4 == active_band and shimmer > 0.5)
            c_ref_l = rc("white", 6) if idx_r == active_band else rc("foliage", 6 if is_lit else 5)
            c_ref_m = rc("teal", 5 if is_lit else 4)
            if cv.get(6, ry)[3] != 0:
                cv.px(6, ry, c_ref_l)
            if cv.get(7, ry)[3] != 0:
                cv.px(7, ry, c_ref_l if idx_r == active_band else c_ref_m)
            if cv.get(8, ry + 1)[3] != 0:
                cv.px(8, ry + 1, c_ref_m)

        # 4) Foreground low emerald crystal bud on right-front
        draw_faceted_prism(
            cv,
            apex_x=10.2, apex_y=18, base_x=9.8, base_y=27,
            crown_h=3, hw_top=1.8, hw_bot=1.7,
            ridge1_frac=-0.10, ridge2_frac=0.45,
            palette_map=emerald_pal,
            glow_level=shimmer,
            sheen_phase=sheen + 1,
        )

        # Foreground mossy forest flagstone boulders & lush moss cushions
        sculpt_rock_boulder(cv, 4, 27, 3, 2, ramp="flagstone", top_idx=4, mid_idx=2, shade_idx=1, seed=431)
        sculpt_rock_boulder(cv, 11, 28, 4, 2, ramp="flagstone", top_idx=3, mid_idx=2, shade_idx=1, seed=439)
        for mx, my, mc in (
            (2, 26, rc("moss", 3)), (3, 26, rc("moss", 4)), (4, 26, rc("foliage", 4)),
            (5, 26, rc("moss", 3)), (6, 26, rc("moss", 4)), (6, 27, rc("moss", 2)),
            (7, 26, rc("teal", 3)), (7, 27, rc("flagstone", 2)), (8, 27, rc("moss", 3)),
            (9, 27, rc("moss", 2)), (10, 27, rc("moss", 4)), (11, 27, rc("moss", 3)),
            (12, 26, rc("foliage", 3)), (13, 27, rc("moss", 2)),
        ):
            cv.px(mx, my, mc)

        # Shimmering 12-frame emerald star sparkles kept cleanly inside prism silhouettes
        glints = [
            (7, 7, [0, 1, 2, 1, 0, 0, 0, 0, 0, 0, 0, 0]),
            (11, 12, [0, 0, 0, 0, 1, 2, 1, 0, 0, 0, 0, 0]),
            (4, 15, [0, 0, 0, 0, 0, 0, 0, 1, 2, 1, 0, 0]),
            (7, 4, [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2]),
        ]
        for gx, gy, sched in glints:
            s = sched[f]
            if s > 0:
                draw_sparkle(cv, gx, gy, s, core=rc("white", 6), arm=rc("green", 5))

        frames.append(cv)

    save_png_kit("bd-v4-crystal-emerald", frames, rep_frame=2)


# ==============================================================================
# 5. bd-v4-obelisk-float (2x3 = 32x48px, 12 frames, land)
# ==============================================================================


def build_obelisk_float() -> None:
    """Stepped ancient stone rune altar (`y=32..47`) + levitating fractured obelisk (`y=1..30`)."""
    w, h, n_frames = 32, 48, 12

    # ------------------------------------------------------------------
    # Static Stepped Ancient Stone Altar Plinth (`y=32..47`)
    # ------------------------------------------------------------------
    static_plinth = Canvas(w, h)
    draw_ground_shadow(
        static_plinth, 16.0, 45.0, 14.4, 2.4,
        outer=rc("pavement", 1), inner=rc("ink", 0),
    )

    # Tier 1 (lowest wide stone foundation step: x=2..29, y=40..45)
    static_plinth.rect(2, 40, 29, 45, rc("ibushi", 0))
    # 3/4 sunlit stone top shelf of Tier 1 (y=40..41)
    for x in range(3, 29):
        joint = x in (9, 16, 23)
        static_plinth.px(x, 40, rc("stone", 3 if joint else (6 if x < 20 else 5)))
        static_plinth.px(x, 41, rc("stone", 4 if joint else (5 if x < 22 else 4)))
    # Coursed ashlar front face of Tier 1 (y=42..44)
    for y in range(42, 45):
        for x in range(3, 29):
            joint = (y == 43 and x % 6 == 0) or (y != 43 and (x + 3) % 6 == 0)
            if joint:
                col = rc("ibushi", 1)
            elif y == 42:
                col = rc("ibushi", 4 if x < 18 else 3)
            else:
                col = rc("ibushi", 3 if x < 15 else (2 if x < 24 else 1))
            static_plinth.px(x, y, col)
    static_plinth.px(2, 40, rc("TRANSPARENT", 0) if False else rc("ibushi", 0))

    # Tier 2 (sculpted upper altar block: x=4..27, y=32..40)
    static_plinth.rect(4, 32, 27, 40, rc("ibushi", 0))
    # 3/4 horizontal top slab (y=32..36, x=5..26)
    for y in range(32, 37):
        for x in range(5, 27):
            joint = (y in (32, 33) and x in (11, 20)) or (y >= 35 and x in (9, 22))
            if y == 32:
                col = rc("stone", 4 if joint else (6 if x < 21 else 5))
            elif y == 36:
                # Front cornice catchlight lip
                col = rc("stone", 4 if joint else (6 if x < 19 else 5))
            else:
                col = rc("stone", 4 if joint else (5 if x < 19 else 4))
            static_plinth.px(x, y, col)

    # 4 chiseled ancient corner bollards on the altar slab (x=4..6 and x=25..27, y=32..35)
    for bx0, bx1, lit_bias in ((4, 6, 1), (25, 27, 0)):
        static_plinth.rect(bx0, 32, bx1, 35, rc("ibushi", 0))
        static_plinth.px(bx0 + 1, 32, rc("stone", 6 if lit_bias else 5))
        static_plinth.px(bx0 + 1, 33, rc("ibushi", 4 if lit_bias else 3))
        static_plinth.px(bx0 + 1, 34, rc("ibushi", 3 if lit_bias else 2))

    # Carved front frieze (y=37..39, x=5..26) + central rune keystone (x=13..18, y=36..40)
    for y in range(37, 40):
        for x in range(5, 27):
            if 7 <= x <= 11 and y == 38:
                col = rc("ibushi", 1)
            elif 20 <= x <= 24 and y == 38:
                col = rc("ibushi", 1)
            elif y == 37:
                col = rc("ibushi", 4 if x < 18 else 3)
            else:
                col = rc("ibushi", 3 if x < 16 else 2)
            static_plinth.px(x, y, col)

    static_plinth.rect(13, 36, 18, 40, rc("ibushi", 0))
    static_plinth.hline(14, 17, 36, rc("stone", 6))
    static_plinth.rect(14, 37, 17, 39, rc("ibushi", 2))

    # Sunken arcane ritual basin & engraved dark rune ring on top slab (y=33..35, x=8..23)
    static_plinth.ellipse(15.5, 34.0, 6.8, 1.6, rc("ibushi", 2))
    static_plinth.ring_ellipse(15.5, 34.0, 7.2, 1.8, 1.0, rc("kawara", 1))

    # Creeping ancient moss cushions at plinth corners (100% static across all 12 frames!)
    for mx, my, mi in (
        (3, 41, 3), (4, 41, 4), (3, 42, 2), (3, 44, 3), (4, 44, 4), (5, 44, 2),
        (26, 44, 3), (27, 44, 4), (28, 43, 2), (27, 41, 3),
        (6, 36, 3), (7, 36, 4), (6, 37, 2), (24, 39, 2), (25, 39, 3),
    ):
        static_plinth.px(mx, my, rc("moss", mi))

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = static_plinth.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        # Smooth -2..+2 px vertical levitation wave across 12 frames
        dy = int(round(2.0 * math.sin(phase)))
        altar_glow = 0.5 + 0.5 * math.sin(phase + 0.4)

        # Subtle pulsing cyan rune ring & central seal ONLY on altar center (y=33..39)
        c_ring = rc("glass", 5 if altar_glow > 0.65 else (4 if altar_glow > 0.3 else 3))
        c_seal = rc("white", 6) if altar_glow > 0.70 else rc("teal", 5 if altar_glow > 0.38 else 4)
        cv.ring_ellipse(15.5, 34.0, 6.8, 1.6, 0.95, c_ring)
        cv.px(15, 34, c_seal)
        cv.px(16, 34, c_seal)
        cv.px(11, 34, rc("teal", 4 if altar_glow > 0.45 else 3))
        cv.px(20, 34, rc("teal", 4 if altar_glow > 0.45 else 3))
        # Keystone rune glyph on front apron
        cv.px(15, 38, c_seal)
        cv.px(16, 38, c_ring)

        # Orbiting mana motes (2 motes in 3D horizontal ellipse around the obelisk)
        motes: list[tuple[int, int, float, Color, Color]] = []
        for m_i in range(2):
            ang = phase + m_i * math.pi
            mx = int(round(15.5 + 10.6 * math.cos(ang)))
            my = int(round(16.0 + dy * 0.5 + 2.5 * math.sin(ang)))
            my = max(2, min(30, my))
            depth = math.sin(ang)
            c_m0 = rc("white", 6) if depth >= -0.2 else rc("glass", 5)
            c_m1 = rc("glass", 5) if depth >= 0 else rc("teal", 3)
            motes.append((mx, my, depth, c_m0, c_m1))

        # Back-half of orbiting mana motes (behind obelisk)
        for mx, my, depth, c_m0, c_m1 in motes:
            if depth < 0:
                cv.px(mx, my, c_m0)
                cv.px(mx - (1 if math.cos(phase) > 0 else -1), my, c_m1)

        # ------------------------------------------------------------------
        # Upper Levitating Fractured Tapering Obelisk (`y = 3+dy .. 28+dy` -> `1..30`)
        # Sleek classical tapering monolith silhouette!
        # ------------------------------------------------------------------
        y_top = 3 + dy  # 1..5

        # 1) Sharp Steep Pyramidion Capstone (y_top .. y_top + 4, height 5px -> width 2..10px)
        for py in range(5):
            y = y_top + py
            hw = py + 1  # 1, 2, 3, 4, 5 -> x = 16-hw .. 15+hw (15..16 up to 11..20)
            xl = 16 - hw
            xr = 15 + hw
            if py == 0:
                cv.px(15, y, rc("kawara", 0))
                cv.px(16, y, rc("kawara", 0))
                continue
            ridge_x = 14 if py >= 2 else 15
            for x in range(xl, xr + 1):
                if x == xl:
                    cv.px(x, y, rc("kawara", 1))
                elif x == xr:
                    cv.px(x, y, rc("kawara", 0))
                elif x < ridge_x:
                    cv.px(x, y, rc("kawara", 6))
                elif x == ridge_x:
                    cv.px(x, y, rc("ibushi", 7 if py <= 2 else 6))
                elif x <= 17:
                    cv.px(x, y, rc("kawara", 4 if py <= 2 else 3))
                else:
                    cv.px(x, y, rc("kawara", 2))

        # 2) Sleek Outward-Tapering Obelisk Shaft (y_top + 5 .. y_top + 17)
        # Widens classically from x=11..20 (10px) at shoulder to x=9..22 (14px) at lower waist!
        for sy in range(5, 18):
            y = y_top + sy
            widen = (sy - 5) // 5  # 0 at sy=5..9, 1 at sy=10..14, 2 at sy=15..17
            xl = 11 - widen
            xr = 20 + widen
            ridge_l = xl + 2
            ridge_r = xr - 2
            for x in range(xl, xr + 1):
                # Jagged diagonal mid-air fracture cut at sy == 16..17
                frac_cut = 16 + ((x - xl) // 6)
                if sy >= frac_cut:
                    continue
                if x == xl:
                    cv.px(x, y, rc("kawara", 0))
                elif x == xr:
                    cv.px(x, y, rc("ibushi", 0))
                elif sy == 5:
                    # Chiseled pyramidion base lip
                    cv.px(x, y, rc("kawara", 6 if x <= ridge_l else (4 if x < ridge_r else 2)))
                elif x < ridge_l:
                    # Bright sunlit 3/4 left chamfer
                    cv.px(x, y, rc("kawara", 5 if sy < 13 else 4))
                elif x == ridge_l:
                    # Crisp front-left stone arris edge
                    cv.px(x, y, rc("kawara", 4 if sy < 11 else 3))
                elif x >= ridge_r:
                    # Deep shaded right chamfer
                    cv.px(x, y, rc("kawara", 1))
                else:
                    # Broad chiseled dark monolith front face
                    joint = sy == 10 and x % 3 != 0
                    h_n = hash2d(x, sy, 547)
                    cv.px(x, y, rc("kawara", 1 if joint else (3 if h_n % 4 == 0 else 2)))

        # Tiny ancient moss tuft on left shoulder (moves with obelisk)
        cv.px(11, y_top + 6, rc("moss", 4))
        cv.px(12, y_top + 6, rc("moss", 3))

        # Carved glowing cyan/teal rune channels down the monolith spine
        rune_core = rc("white", 6) if altar_glow > 0.60 else rc("glass", 6)
        rune_mid = rc("glass", 5 if altar_glow > 0.35 else 4)
        rune_dim = rc("teal", 4 if altar_glow > 0.40 else 3)
        # Upper diamond sigil + vertical mana channel + horizontal rune glyphs
        cv.px(15, y_top + 7, rune_mid)
        cv.px(16, y_top + 7, rune_dim)
        cv.hline(14, 17, y_top + 8, rune_mid)
        cv.px(15, y_top + 8, rune_core)
        cv.px(16, y_top + 8, rune_core)
        cv.hline(14, 17, y_top + 9, rune_mid)
        cv.px(15, y_top + 9, rune_core)
        cv.vline(15, y_top + 10, y_top + 15, rune_mid)
        cv.vline(16, y_top + 10, y_top + 15, rune_dim)
        cv.hline(13, 14, y_top + 12, rune_mid)
        cv.hline(17, 18, y_top + 12, rune_dim)
        cv.px(13, y_top + 14, rune_dim)
        cv.px(18, y_top + 14, rune_dim)

        # 3) Crackling Cyan Mana Threads across the Diagonal Fracture Gap (sy = 16..18)
        for x in range(11, 21):
            fy = y_top + 16 + ((x - 10) // 5)
            if x in (15, 16):
                cv.px(x, fy, rune_core)
                cv.px(x, fy + 1, rune_mid)
            elif (x + f) % 3 == 0:
                cv.px(x, fy, rc("glass", 6))

        # 4) Broken Inverted-Pyramid Lower Monolith Tail (y_top + 19 .. y_top + 25, max y = 30!)
        for ty in range(19, 26):
            y = y_top + ty
            prog_t = ty - 19  # 0..6
            hw = 6 - prog_t   # 6, 5, 4, 3, 2, 1 -> 2px tip at prog_t=6
            xl = 16 - hw
            xr = 15 + hw
            if prog_t == 6:
                cv.px(15, y, rc("kawara", 0))
                cv.px(16, y, rc("kawara", 0))
                continue
            for x in range(xl, xr + 1):
                if x == xl or x == xr:
                    cv.px(x, y, rc("kawara", 0))
                elif ty == 19:
                    cv.px(x, y, rc("glass", 5) if x in (14, 15, 16, 17) else rc("kawara", 4))
                elif x == xl + 1:
                    cv.px(x, y, rc("kawara", 4))
                elif x == xr - 1:
                    cv.px(x, y, rc("kawara", 1))
                elif x in (15, 16) and prog_t <= 3:
                    cv.px(x, y, rune_mid if x == 15 else rune_dim)
                else:
                    cv.px(x, y, rc("kawara", 2))

        # 5) Three Phase-Lagged Floating Broken Stone Fragments (strictly y <= 30)
        dy_s1 = int(round(1.5 * math.sin(phase - 0.9)))
        dy_s2 = int(round(1.5 * math.sin(phase + 1.1)))
        dy_s3 = int(round(1.2 * math.sin(phase - 1.8)))

        s1y = 10 + dy_s1
        cv.rect(5, s1y, 7, s1y + 2, rc("kawara", 0))
        cv.px(5, s1y, rc("kawara", 5))
        cv.px(6, s1y, rc("kawara", 4))
        cv.px(6, s1y + 1, rc("glass", 5))

        s2y = 14 + dy_s2
        cv.rect(24, s2y, 26, s2y + 3, rc("kawara", 0))
        cv.px(24, s2y, rc("kawara", 5))
        cv.px(25, s2y, rc("kawara", 3))
        cv.px(24, s2y + 1, rc("glass", 5))
        cv.px(25, s2y + 1, rc("kawara", 2))

        s3y = min(28, 23 + dy_s3)
        cv.rect(6, s3y, 8, s3y + 2, rc("kawara", 0))
        cv.px(6, s3y, rc("kawara", 4))
        cv.px(7, s3y, rc("teal", 4))

        # Front-half of orbiting mana motes
        for mx, my, depth, c_m0, c_m1 in motes:
            if depth >= 0:
                cv.px(mx, my, c_m0)
                trail_dx = -1 if math.sin(phase) < 0.7 else 1
                cv.px(mx + trail_dx, my, c_m1)

        if f in (1, 2, 3, 7, 8):
            draw_sparkle(
                cv, 15, y_top + 8, 2 if f == 2 else 1,
                core=rc("white", 6), arm=rc("glass", 6),
            )

        frames.append(cv)

    save_png_kit("bd-v4-obelisk-float", frames, rep_frame=2)


# ==============================================================================
# 6. bd-v4-orb-pedestal (1x2 = 16x32px, 12 frames, land)
# ==============================================================================


def build_orb_pedestal() -> None:
    """Sculpted fluted white-stone pedestal (`y=15..30`) + levitating swirling nebula orb (`y=3..13`)."""
    w, h, n_frames = 16, 32, 12

    # ------------------------------------------------------------------
    # Static Fluted White-Stone Pedestal & Gold Collar (`y=15..31`)
    # ------------------------------------------------------------------
    static_ped = Canvas(w, h)
    draw_ground_shadow(
        static_ped, 8.0, 29.3, 6.5, 1.8,
        outer=rc("pavement", 1), inner=rc("ink", 0),
    )

    # Stepped white-stone base plinth (y=26..29, x=2..13)
    static_ped.rect(2, 26, 13, 29, rc("coolwhite", 0))
    static_ped.hline(3, 12, 26, rc("white", 6))
    static_ped.px(3, 27, rc("white", 5))
    static_ped.hline(4, 9, 27, rc("white", 4))
    static_ped.hline(10, 12, 27, rc("coolwhite", 2))
    static_ped.hline(3, 8, 28, rc("white", 3))
    static_ped.hline(9, 12, 28, rc("coolwhite", 1))
    static_ped.px(6, 28, rc("coolwhite", 1))
    static_ped.px(10, 28, rc("coolwhite", 0))
    static_ped.px(3, 29, rc("moss", 3))
    static_ped.px(4, 29, rc("moss", 2))

    # Molded torus ring above base (y=25, x=3..12)
    static_ped.hline(3, 12, 25, rc("coolwhite", 0))
    static_ped.hline(4, 8, 25, rc("white", 5))
    static_ped.hline(9, 11, 25, rc("coolwhite", 2))

    # Sculpted fluted column shaft (y=19..24, x=4..11)
    flute_cols = {
        4: rc("coolwhite", 0),
        5: rc("white", 6),
        6: rc("coolwhite", 3),
        7: rc("white", 5),
        8: rc("coolwhite", 2),
        9: rc("white", 3),
        10: rc("coolwhite", 1),
        11: rc("coolwhite", 0),
    }
    for y in range(19, 25):
        for x, col in flute_cols.items():
            static_ped.px(x, y, col)
    static_ped.hline(5, 10, 19, rc("coolwhite", 2))
    static_ped.px(5, 19, rc("white", 4))

    # Flared white-marble capital (y=17..18, x=3..12)
    static_ped.rect(3, 17, 12, 18, rc("coolwhite", 0))
    static_ped.hline(4, 9, 17, rc("white", 6))
    static_ped.hline(10, 11, 17, rc("coolwhite", 3))
    static_ped.hline(4, 8, 18, rc("white", 4))
    static_ped.hline(9, 11, 18, rc("coolwhite", 2))

    # Ornate sculpted golden cradling collar & prongs (y=15..16, x=2..13) — 100% static!
    static_ped.hline(3, 12, 16, rc("yellow", 0))
    static_ped.hline(4, 6, 16, rc("yellow", 5))
    static_ped.hline(7, 9, 16, rc("yellow", 4))
    static_ped.hline(10, 11, 16, rc("yellow", 2))
    static_ped.px(7, 16, rc("glass", 5))
    static_ped.px(8, 16, rc("blue", 3))
    static_ped.px(2, 15, rc("yellow", 0))
    static_ped.px(3, 15, rc("yellow", 5))
    static_ped.px(4, 15, rc("yellow", 4))
    static_ped.hline(5, 10, 15, rc("yellow", 2))
    static_ped.px(6, 15, rc("yellow", 3))
    static_ped.px(11, 15, rc("yellow", 3))
    static_ped.px(12, 15, rc("yellow", 2))
    static_ped.px(13, 15, rc("yellow", 0))

    # Exact pixel-clean 10x10 sphere spans (dy_row -> (x_min, x_max))
    sphere_rows: list[tuple[int, int]] = [
        (6, 9),   # row 0 (4px)
        (4, 11),  # row 1 (8px)
        (4, 11),  # row 2 (8px)
        (3, 12),  # row 3 (10px)
        (3, 12),  # row 4 (10px)
        (3, 12),  # row 5 (10px)
        (3, 12),  # row 6 (10px)
        (4, 11),  # row 7 (8px)
        (4, 11),  # row 8 (8px)
        (6, 9),   # row 9 (4px)
    ]

    # Hand-tuned continuous tilted golden rune ring track (12 ordered loop stations)
    # Back arc (indices 0..5, behind upper-left/right) & Front arc (indices 6..11, across front)
    ring_back_rel = [(1, 6), (2, 5), (3, 4), (12, 2), (13, 2), (14, 3)]
    ring_front_rel = [
        (14, 4), (13, 5), (12, 5), (11, 6), (10, 6), (9, 6),
        (8, 7), (7, 7), (6, 7), (5, 7), (4, 7), (3, 7), (2, 7), (1, 7),
    ]
    orbit_stations_rel: list[tuple[int, int, bool]] = [
        (2, 7, True),
        (5, 7, True),
        (8, 7, True),
        (11, 6, True),
        (13, 5, True),
        (14, 3, False),
        (12, 2, False),
        (9, 2, False),
        (6, 3, False),
        (3, 4, False),
        (1, 6, False),
        (1, 7, True),
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = static_ped.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        # Smooth 0..1 px bob across 12 frames (orb spans y=3..12 or y=4..13)
        bob = 1 if f in (3, 4, 5, 6, 7, 8) else 0
        top_y = 3 + bob
        cx = 7.5
        cy = top_y + 4.5

        # Subtle arcane cradle glow at y=14 directly above the static gold collar
        glow_col = rc("glass", 5 if f % 4 in (1, 2) else 4)
        cv.px(3, 14, rc("yellow", 4))
        cv.px(12, 14, rc("yellow", 2))
        cv.px(7, 14, glow_col)
        cv.px(8, 14, rc("blue", 4 if bob == 1 else 3))

        # 1) Back arc of tilted golden rune ring (behind the crystal orb)
        for rx_p, ry_off in ring_back_rel:
            cv.px(rx_p, top_y + ry_off, rc("yellow", 3 if rx_p < 8 else 2))

        bx_orb, by_off, bead_front = orbit_stations_rel[f]
        if not bead_front and (bx_orb <= 3 or bx_orb >= 12):
            cv.px(bx_orb, top_y + by_off, rc("yellow", 5))

        # 2) Pixel-perfect 10x10 Levitating Arcane Crystal Orb with Swirling Nebula
        for r_idx, (xl, xr) in enumerate(sphere_rows):
            y = top_y + r_idx
            for x in range(xl, xr + 1):
                is_border = (
                    r_idx in (0, 9)
                    or x in (xl, xr)
                    or (r_idx in (1, 8) and x in (4, 11))
                )
                dx = x - cx
                dy_o = y - cy
                if is_border:
                    # Material-native deep sapphire/indigo glass contour
                    if dx + dy_o < -1.5:
                        cv.px(x, y, rc("blue", 1))
                    elif dx + dy_o > 2.0:
                        cv.px(x, y, rc("navy", 0))
                    else:
                        cv.px(x, y, rc("blue", 0))
                    continue

                # Swirling cosmic nebula inside the sphere (`blue` / `glass` / `pink` / `white[6]`)
                dist = math.hypot(dx, dy_o)
                norm_r = dist / 4.8
                ang = math.atan2(dy_o, dx)
                swirl_cyan = math.sin(ang * 2.0 + norm_r * 4.0 - phase)
                swirl_rose = math.cos(ang - norm_r * 3.2 + phase)

                if dist < 1.3:
                    col = rc("white", 6) if (dist < 0.8 and f % 2 == 0) else rc("glass", 6)
                elif swirl_cyan > 0.52:
                    col = rc("glass", 6 if norm_r < 0.55 else 5)
                elif swirl_rose > 0.56:
                    col = rc("pink", 5 if norm_r < 0.45 else 4)
                elif swirl_cyan > 0.05:
                    col = rc("blue", 4 if dx < 0.5 else 3)
                else:
                    col = rc("blue", 2 if norm_r < 0.72 else 1)

                cv.px(x, y, col)

        # Crisp top-left curved glass specular highlight & bottom-right internal caustic
        cv.px(5, top_y + 2, rc("white", 6))
        cv.px(6, top_y + 1, rc("white", 6))
        cv.px(5, top_y + 3, rc("glass", 6))
        cv.px(9, top_y + 7, rc("pink", 4 if f % 3 == 0 else 3))

        # 3) Continuous Front Arc of Orbiting Golden Rune Ring + Glowing Rune Bead
        for rx_p, ry_off in ring_front_rel:
            c_gold = rc("yellow", 5 if rx_p <= 5 else (4 if rx_p <= 10 else 3))
            cv.px(rx_p, top_y + ry_off, c_gold)
        # Dark gold underside shadow pixel at ring extremities so the ring reads crisp
        cv.px(1, top_y + 8, rc("yellow", 1))
        cv.px(14, top_y + 5, rc("yellow", 1))

        if bead_front:
            cv.px(bx_orb, top_y + by_off, rc("white", 6))
            if bx_orb + 1 <= 14:
                cv.px(bx_orb + 1, top_y + by_off, rc("yellow", 5))

        if f in (1, 2, 3, 8, 9):
            draw_sparkle(
                cv, 6, top_y + 1, 2 if f == 2 else 1,
                core=rc("white", 6), arm=rc("glass", 6),
            )

        frames.append(cv)

    save_png_kit("bd-v4-orb-pedestal", frames, rep_frame=2)


# ==============================================================================
# Entrypoint
# ==============================================================================


def build_all() -> None:
    build_crystal_amethyst()
    build_crystal_azure()
    build_crystal_crimson()
    build_crystal_emerald()
    build_obelisk_float()
    build_orb_pedestal()


if __name__ == "__main__":
    build_all()
