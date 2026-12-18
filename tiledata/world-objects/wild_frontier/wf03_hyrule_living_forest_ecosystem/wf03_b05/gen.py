#!/usr/bin/env python3
"""wf03_b05 generator: Grand 3/4 Hebra Alpine Cedar (`wf-w03-tree-hebra-cedar`, 64x80).

OPRN v5 + Derek Yu v3.1 craft mode:
- Sweeping multi-lobed 3D cedar bough tiers & pillowy 3/4 coolwhite snow cushions
- Zero radial blob() rings, zero #000000, zero 1px confetti, zero interior pinholes
- Material-tinted selective outlining (cool-slate snow sel-out on sunlit edges, deep pine shadow underneath)
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = (
    REPO_ROOT
    / "tiledata/world-objects/wild_frontier/wf03_hyrule_living_forest_ecosystem/wf03_b05/pieces"
)
TARGET_ID = "wf-w03-tree-hebra-cedar"

# Stepped 2-4px chunky tuft offsets (deterministic organic rhythm, zero 1px noise)
SNOW_DROOP = (0, 1, 2, 2, 1, 0, 1, 2, 1, 0)
NEEDLE_DROOP = (1, 3, 2, 0, 2, 4, 2, 1, 3, 0)


def paint_trunk_and_base(c: MaterialCanvas) -> None:
    """Sculpt solid buttressed 3/4 cedar trunk, flared roots, alpine stone & snowdrifts."""
    # Opaque interior canopy spine (y=10..62) so zero sky pinholes ever leak between tiers
    for y in range(10, 63):
        half = max(4, min(21, (y - 5) * 19 // 48))
        c.R(32 - half, y, half * 2, 1, "teal", 0)

    # Solid trunk core & dark root-earth skirt (y=56..74) preventing root-gap pinholes
    for y in range(56, 75):
        flare = max(0, (y - 61) * 11 // 12)
        x0, x1 = 26 - flare, 38 + flare
        for x in range(x0, x1):
            if y < 60:
                c.P(x, y, "wood", 0 if x >= 31 else 1)
            else:
                # 2-3px furrowed cedar bark plates lit from 45-deg top-left
                nx = (x - 32.0) / max(4.0, (x1 - x0) * 0.5)
                plate = (x + (y // 4)) // 2
                if nx < -0.55:
                    c.P(x, y, "wood", 2)
                elif nx < -0.10:
                    c.P(x, y, "cedar" if plate % 2 == 0 and y >= 62 else "wood", 3)
                elif nx < 0.30:
                    c.P(x, y, "wood", 2 if plate % 2 == 0 else 1)
                else:
                    c.P(x, y, "wood", 1 if (nx < 0.65 and plate % 3 == 0) else 0)

    # Sculpted 3/4 buttress root ridges flaring outward over the forest floor (3-5px thick)
    roots = (
        (27, 17, 62, 73, 4, 2),   # sunlit far-left root ridge
        (30, 24, 63, 74, 4, 1),   # front-left root ridge
        (33, 35, 63, 74, 4, 0),   # front-right shaded root ridge
        (35, 44, 62, 73, 4, -1),  # deep-shaded far-right root ridge
    )
    for xt, xb, y0, y1, rw, lit in roots:
        span = max(1, y1 - y0)
        for y in range(y0, y1 + 1):
            rx = int(round(xt + (xb - xt) * ((y - y0) / span)))
            for dx in range(rw):
                px = rx + dx
                if lit >= 1:
                    if dx == 0 and lit == 2:
                        mat, tone = ("wood", 2)
                    elif dx <= 2:
                        mat, tone = ("cedar", 3 if (lit == 2 and y >= 65) else 2)
                    else:
                        mat, tone = ("wood", 1)
                elif lit == 0:
                    mat, tone = ("wood", 2 if dx <= 1 else (1 if dx == 2 else 0))
                else:
                    mat, tone = ("wood", 1 if dx <= 1 else 0)
                c.P(px, y, mat, tone)

    # Deep 2-3px bark hollows between buttress roots for strong 3D relief
    c.R(22, 69, 2, 5, "wood", 0)
    c.R(30, 66, 3, 6, "wood", 0)
    c.R(39, 68, 3, 5, "wood", 0)

    # Snow-capped alpine granite boulder tucked against right root (x=42..51, y=69..74)
    c.R(43, 69, 6, 1, "coolwhite", 3)
    c.R(42, 70, 8, 2, "coolwhite", 4)
    c.R(48, 70, 3, 2, "coolwhite", 2)
    c.R(42, 72, 9, 1, "tile", 3)
    c.R(42, 73, 5, 2, "stone", 2)
    c.R(47, 73, 4, 2, "stone", 1)

    # Chunky 3/4 snowbanks banked against sunlit left & center roots
    # Left snow drift (x=12..24, y=70..74)
    c.R(14, 70, 7, 1, "coolwhite", 3)
    c.R(13, 71, 8, 2, "coolwhite", 5)
    c.R(21, 71, 3, 2, "coolwhite", 3)
    c.R(12, 72, 2, 2, "coolwhite", 4)
    c.R(12, 73, 8, 1, "coolwhite", 2)
    c.R(20, 73, 4, 1, "tile", 3)
    c.R(13, 74, 11, 1, "tile", 2)

    # Front root-crotch snow pillow (x=27..35, y=71..74)
    c.R(28, 71, 5, 1, "coolwhite", 3)
    c.R(27, 72, 5, 2, "coolwhite", 4)
    c.R(32, 72, 3, 2, "coolwhite", 2)
    c.R(27, 74, 8, 1, "tile", 2)

    # Grounded 2px opaque contact shadow underneath entire root + snow + rock base
    c.foot_shadow(12, 74, 40, h=2, mat="ink", t=0)
    c.foot_shadow(14, 75, 36, h=2, mat="ink", t=0)


def cast_under_bough_shadow(c: MaterialCanvas, x0: int, x1: int, y_top: int, depth: int = 3) -> None:
    """Cast a stepped cool shadow from an upper cedar bough across the tier below."""
    for x in range(x0, x1):
        extra = (x // 3) % 2
        for dy in range(depth + extra):
            py = y_top + dy
            cur = c.get(x, py)
            if cur is None:
                continue
            mat, _ = cur
            if mat in ("white", "coolwhite", "glass", "tile"):
                c.P(x, py, "tile" if dy == 0 else "coolwhite", 3 if dy == 0 else (1 if x > 33 else 2))
            elif mat in ("teal", "green", "midori"):
                c.P(x, py, "teal", 0)


def paint_sweeping_bough(
    c: MaterialCanvas,
    *,
    x0: int,
    x1: int,
    apex_y: int,
    wing_drop: int,
    snow_h_base: int,
    needle_h_base: int,
    sun_bias: int = 0,
    phase: int = 0,
    crest_white: bool = False,
) -> None:
    """Sculpt one sweeping 3/4 alpine cedar bough with tapered wing tips & snow cushion.

    All curves are stepped in 2-3px pixel terraces; zero radial distance shading.
    """
    w = max(6, x1 - x0)
    peak_x = x0 + int(w * (0.44 if sun_bias >= 0 else 0.48))
    l_span = max(2, peak_x - x0)
    r_span = max(2, x1 - 1 - peak_x)

    ty_map: dict[int, int] = {}
    sby_map: dict[int, int] = {}
    by_map: dict[int, int] = {}

    for x in range(x0, x1):
        # 2px stepped horizontal terraces for crisp hand-pixelled top contour
        qx = x0 + ((x - x0) // 2) * 2
        u = (peak_x - qx) / l_span if qx <= peak_x else (qx - peak_x) / r_span
        u = min(1.0, max(0.0, u))

        # Sweeping alpine bough arch (gentle top shelf, drooping outer wing tips)
        ty = apex_y + int(round(wing_drop * (0.30 * u + 0.70 * u * u)))

        # Taper outer 3px wing tips so boughs flare out to crisp 2px points (never boxy walls!)
        dist_edge = min(x - x0, x1 - 1 - x)
        s_idx = ((x - x0) // 3 + phase) % len(SNOW_DROOP)
        n_idx = ((x - x0) // 2 + phase * 2) % len(NEEDLE_DROOP)

        if dist_edge == 0:
            sh = 2
            nh = 2
            ty += 1
        elif dist_edge == 1:
            sh = max(2, snow_h_base - 2)
            nh = max(2, needle_h_base - 2)
        elif dist_edge == 2:
            sh = max(3, snow_h_base - 1 + (SNOW_DROOP[s_idx] // 2))
            nh = max(3, needle_h_base - 1 + (NEEDLE_DROOP[n_idx] // 2))
        else:
            sh = max(3, snow_h_base + SNOW_DROOP[s_idx] - 1)
            nh = max(3, needle_h_base + (NEEDLE_DROOP[n_idx] // 2))

        ty_map[x] = ty
        sby_map[x] = ty + sh
        by_map[x] = ty + sh + nh

    cx = 0.5 * (x0 + x1 - 1)
    half_w = max(2.0, 0.5 * w)

    for x in range(x0, x1):
        ty = ty_map[x]
        sby = sby_map[x]
        by = by_map[x]
        nx = (x - cx) / half_w
        sh = max(1, sby - ty)
        dist_l = x - x0
        dist_r = x1 - 1 - x
        tuft_ridge = ((x - x0 + phase) % 3) < 2  # 2px lit needle tuft, 1px inter-tuft groove
        sway = ((x - x0 + phase * 2) // 4) % 2

        # 1. Pillowy 3/4 Snow Cushion (ty .. sby)
        for y in range(ty, sby + 1):
            ry = y - ty
            is_top_rim = (y == ty) or (x > x0 and y < ty_map[x - 1]) or (x + 1 < x1 and y < ty_map[x + 1])

            if ry == sh or dist_r == 0:
                # Crisp cool-slate overhang lip & shaded right tip
                if nx < -0.25 and sun_bias >= 0 and dist_r > 0:
                    c.P(x, y, "coolwhite", 2)
                elif nx < 0.40 and dist_r > 0:
                    c.P(x, y, "coolwhite", 1)
                else:
                    c.P(x, y, "tile", 2 if nx > 0.65 else 3)
            elif is_top_rim or dist_l == 0:
                # Material-tinted cool sel-out on upper snow rim (visible on light & dark maps, dk=0!)
                if nx < 0.25 + 0.15 * sun_bias:
                    c.P(x, y, "coolwhite", 3 if (ry == 0 and dist_l > 0) else 4)
                else:
                    c.P(x, y, "coolwhite", 2)
            elif ry <= 2 and nx < 0.12 + 0.18 * sun_bias:
                # Bright sunlit 45-deg top-left snow crest
                if crest_white and nx < -0.02 and dist_l >= 2:
                    c.P(x, y, "white", 6)
                else:
                    c.P(x, y, "coolwhite", 5)
            elif ry <= sh - 2 and nx < 0.34 + 0.14 * sun_bias:
                # Broad chunky 3/4 top snow blanket
                diag = ((x + y + phase * 2) // 4) % 2
                c.P(x, y, "coolwhite", 5 if (ry <= 2 and diag == 0 and sun_bias >= 0) else 4)
            elif nx < 0.56 and ry <= sh - 1:
                # Mid cool slope across right-front snow pillow
                c.P(x, y, "coolwhite", 3 if ry < sh - 1 or nx < 0.25 else 2)
            else:
                # Shaded right snow volume (diagonal 3/4 pillow bevel, zero vertical striping)
                c.P(x, y, "coolwhite" if ry <= sh - 2 else "tile", 2 if ry <= sh - 2 else 3)

        # 2. Stepped Deep Pine-Teal Needle Skirt (sby+1 .. by)
        for y in range(sby + 1, by + 1):
            ny = y - sby
            is_bot_tip = (y >= by - 1) or (dist_r == 0)

            if ny == 1 or (ny == 2 and nx > -0.10):
                # Deep cast shadow crease directly beneath overhanging snow cushion
                c.P(x, y, "teal", 1 if (nx < -0.45 and sun_bias >= 0 and ny == 1) else 0)
            elif is_bot_tip:
                # Selective lower/right foliage outline in deepest pine-teal (#0c2a34)
                c.P(x, y, "teal", 1 if (nx < -0.50 and sun_bias > 0 and dist_l <= 2) else 0)
            else:
                eff = nx - 0.15 * sun_bias
                if eff < -0.20:
                    if tuft_ridge:
                        c.P(x, y, "green" if (sway == 1 and ny >= 3) else "teal", 2 if (sway == 1 and ny >= 3) else (3 if ny <= 3 else 2))
                    else:
                        c.P(x, y, "teal", 1)
                elif eff < 0.28:
                    if tuft_ridge:
                        c.P(x, y, "teal" if sway == 0 else "green", 2 if sway == 0 else 1)
                    else:
                        c.P(x, y, "teal", 0 if ny >= 4 else 1)
                else:
                    if tuft_ridge and eff < 0.58 and ny <= 3:
                        c.P(x, y, "teal", 1)
                    else:
                        c.P(x, y, "teal", 0)


def clean_singletons(c: MaterialCanvas, passes: int = 2) -> None:
    """Merge any isolated 1px single-pixel islands into their majority orthogonal neighbor."""
    dirs = ((-1, 0), (1, 0), (0, -1), (0, 1))
    for _ in range(passes):
        fixes: list[tuple[int, int, str, int]] = []
        for y in range(c.h):
            for x in range(c.w):
                cur = c.get(x, y)
                if cur is None:
                    continue
                opaque_nbrs = [n for dx, dy in dirs if (n := c.get(x + dx, y + dy)) is not None]
                if not opaque_nbrs or any(n == cur for n in opaque_nbrs):
                    continue
                counts = Counter(opaque_nbrs)
                best = max(
                    counts.keys(),
                    key=lambda k: (counts[k], 1 if k[0] == cur[0] else 0, -abs(k[1] - cur[1])),
                )
                fixes.append((x, y, best[0], best[1]))
        for x, y, mat, tone in fixes:
            c.P(x, y, mat, tone)


def build_hebra_cedar(ramps: PaletteRamps) -> MaterialCanvas:
    """Assemble 64x80 Grand Hebra Snow Cedar from 5 overlapping multi-lobed tiers."""
    c = MaterialCanvas(64, 80, ramps)

    # 1. Solid interior spine, furrowed cedar trunk, splayed buttress roots, stone & snowdrifts
    paint_trunk_and_base(c)

    # 2. Tier 1 — Broad sweeping lower alpine cedar skirt (4 overlapping lobes, x=4..60, y=47..67)
    paint_sweeping_bough(
        c, x0=4, x1=28, apex_y=48, wing_drop=6, snow_h_base=6, needle_h_base=6,
        sun_bias=1, phase=1, crest_white=True,
    )
    paint_sweeping_bough(
        c, x0=36, x1=60, apex_y=49, wing_drop=6, snow_h_base=5, needle_h_base=6,
        sun_bias=-1, phase=4, crest_white=False,
    )
    paint_sweeping_bough(
        c, x0=13, x1=35, apex_y=50, wing_drop=5, snow_h_base=6, needle_h_base=6,
        sun_bias=1, phase=3, crest_white=True,
    )
    paint_sweeping_bough(
        c, x0=31, x1=52, apex_y=51, wing_drop=5, snow_h_base=5, needle_h_base=6,
        sun_bias=-1, phase=0, crest_white=False,
    )

    # Glimpse of sturdy snow-dusted cedar branch crotch inside mid-lower hollow
    c.R(23, 47, 5, 2, "wood", 2)
    c.R(36, 48, 5, 2, "wood", 1)

    # 3. Tier 2 — Heavy lower-mid boughs (3 overlapping lobes, x=8..56, y=35..54)
    cast_under_bough_shadow(c, 10, 54, 49, depth=3)
    paint_sweeping_bough(
        c, x0=8, x1=32, apex_y=36, wing_drop=6, snow_h_base=6, needle_h_base=6,
        sun_bias=1, phase=2, crest_white=True,
    )
    paint_sweeping_bough(
        c, x0=33, x1=56, apex_y=37, wing_drop=6, snow_h_base=5, needle_h_base=6,
        sun_bias=-1, phase=5, crest_white=False,
    )
    paint_sweeping_bough(
        c, x0=19, x1=44, apex_y=38, wing_drop=5, snow_h_base=6, needle_h_base=6,
        sun_bias=0, phase=1, crest_white=True,
    )

    # 4. Tier 3 — Upper-mid alpine bough shelves (3 overlapping lobes, x=13..51, y=24..42)
    cast_under_bough_shadow(c, 14, 49, 37, depth=3)
    paint_sweeping_bough(
        c, x0=13, x1=34, apex_y=24, wing_drop=5, snow_h_base=6, needle_h_base=5,
        sun_bias=1, phase=0, crest_white=True,
    )
    paint_sweeping_bough(
        c, x0=31, x1=51, apex_y=25, wing_drop=5, snow_h_base=5, needle_h_base=5,
        sun_bias=-1, phase=3, crest_white=False,
    )
    paint_sweeping_bough(
        c, x0=20, x1=42, apex_y=26, wing_drop=4, snow_h_base=6, needle_h_base=5,
        sun_bias=0, phase=4, crest_white=True,
    )

    # 5. Tier 4 — Upper crown shoulders (2 overlapping lobes, x=18..46, y=13..28)
    cast_under_bough_shadow(c, 18, 44, 25, depth=3)
    paint_sweeping_bough(
        c, x0=18, x1=36, apex_y=14, wing_drop=5, snow_h_base=5, needle_h_base=5,
        sun_bias=1, phase=2, crest_white=True,
    )
    paint_sweeping_bough(
        c, x0=28, x1=46, apex_y=15, wing_drop=5, snow_h_base=5, needle_h_base=5,
        sun_bias=-1, phase=5, crest_white=False,
    )

    # 6. Tier 5 — Windswept alpine cedar spire crown (x=23..40, y=3..17)
    cast_under_bough_shadow(c, 23, 40, 14, depth=2)
    paint_sweeping_bough(
        c, x0=23, x1=40, apex_y=4, wing_drop=5, snow_h_base=5, needle_h_base=4,
        sun_bias=1, phase=1, crest_white=True,
    )
    # Crisp 3/4 apex snow cap at y=3..4 (cool-slate top rim + sunlit white interior crest)
    c.R(29, 3, 4, 1, "coolwhite", 3)
    c.R(28, 4, 4, 2, "white", 6)
    c.R(32, 4, 3, 2, "coolwhite", 4)

    clean_singletons(c, passes=2)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    out_path = OUT_DIR / f"{TARGET_ID}.png"
    canvas = build_hebra_cedar(ramps)
    canvas.save(out_path)
    print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
