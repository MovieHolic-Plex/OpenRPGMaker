#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b23 (4 sprites)."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b23/pieces"


def paint_moss_tuft(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    hi: int = 5,
    mid: int = 4,
    lo: int = 2,
    rim_br: int | None = 1,
) -> None:
    """Paint a stepped Derek Yu / Keyaki-style 3D moss/leaf tuft lit from 45-deg top-left.

    Sunlit top-left edge stays bright/mid (NO dark outline ring); lower-right overhang gets lo/rim_br.
    """
    w = max(2, w)
    h = max(2, h)
    # Main stepped clay body (notched corners for crisp pixel tuft silhouette)
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and ((dx == 0 and dy == h - 1) or (dx == w - 1 and dy == 0)):
                continue
            if w >= 5 and h >= 4 and dx == 0 and dy == 0:
                continue
            if dy < max(1, h // 2) and dx < max(2, (w * 2) // 3):
                tone = hi if (dx + dy <= max(2, (w + h) // 3)) else mid
            elif dy >= h - 1 or dx >= w - 1:
                tone = lo
            else:
                tone = max(lo, mid - 1)
            c.P(x + dx, y + dy, "moss", tone)
    if rim_br is not None and h >= 3:
        for dx in range(1, w):
            if c.on(x + dx, y + h - 1):
                c.P(x + dx, y + h - 1, "moss", rim_br)


def paint_thick_limb(
    c: MaterialCanvas,
    pts: list[tuple[int, int, int]],
    *,
    contact_shadow: bool = True,
) -> None:
    """Sculpt a chunky 3-4px 3/4 wooden limb along control segments `(x, y, thickness)`.

    Lit from top-left (`bark[3]`), mid core (`bark[2]`), shaded lower-right (`bark[1]`),
    plus optional 1px lower-right contact shadow (`bark[0]`).
    """
    # Pass 1: optional 1px lower-right contact shadow
    if contact_shadow:
        for i in range(len(pts) - 1):
            x0, y0, th0 = pts[i]
            x1, y1, th1 = pts[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for k in range(steps + 1):
                px = round(x0 + (x1 - x0) * k / steps)
                py = round(y0 + (y1 - y0) * k / steps)
                th = round(th0 + (th1 - th0) * k / steps)
                c.R(px + 1, py + th, max(2, th - 1), 1, "bark", 0)

    # Pass 2: shaded lower-right cylinder mass
    for i in range(len(pts) - 1):
        x0, y0, th0 = pts[i]
        x1, y1, th1 = pts[i + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for k in range(steps + 1):
            px = round(x0 + (x1 - x0) * k / steps)
            py = round(y0 + (y1 - y0) * k / steps)
            th = max(2, round(th0 + (th1 - th0) * k / steps))
            c.R(px, py, th, th, "bark", 1)
            c.R(px, py, max(2, th - 1), max(2, th - 1), "bark", 2)
            c.R(px, py, max(2, th - 1), 1, "bark", 3)
            c.P(px, py + 1, "bark", 3)


def build_stump_hollow_water(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 (2x2) 3/4 hollow oak stump holding a clear blue rainwater pocket on top."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Flaring 3/4 trunk & buttress roots (y=13..28) + grounded 2px foot shadow (y=28..30)
    c.foot_shadow(3, 28, 26, h=2, mat="moss", t=0)

    # Vertical fluted trunk wall (x=5..26, y=12..27)
    for y in range(12, 28):
        flare = max(0, (y - 20) // 2)
        xl = 6 - flare
        xr = 25 + flare
        for x in range(xl, xr + 1):
            # Chunky 3-4px vertical oak bark ridges & deep vertical crevices
            if x in (xl,):
                c.P(x, y, "bark", 2 if y < 21 else 1)
            elif x in (xr, xr - 1):
                c.P(x, y, "bark", 0 if x == xr else 1)
            elif x in (10, 15, 21):
                # Deep bark furrows (staggered vertically so they read organic, not ruled grid)
                furrow = 0 if (y >= 15 and not (x == 15 and y < 17)) else 1
                c.P(x, y, "bark", furrow)
            elif x < 10:
                c.P(x, y, "bark", 3 if (x <= xl + 2 and y < 23) else 2)
            elif x < 15:
                c.P(x, y, "bark", 3 if (x in (11, 12) and y < 20) else 2)
            elif x < 21:
                # Damp seep channel below front rim notch (x=17..19)
                _, ct = tex_cluster(x, y, "bark", 2 if x < 18 else 1, s=17, scale=3, amt=0.35)
                c.P(x, y, "bark", max(0, min(3, ct)))
            else:
                c.P(x, y, "bark", 1 if x < xr - 2 else 0)

    # Chunky 3D flaring buttress roots (left, front-left, front-right, right)
    paint_thick_limb(c, [(6, 22, 4), (4, 24, 4), (2, 26, 3)], contact_shadow=False)
    c.R(2, 28, 4, 1, "moss", 0)
    paint_thick_limb(c, [(11, 22, 4), (10, 25, 4), (9, 27, 3)], contact_shadow=False)
    paint_thick_limb(c, [(18, 23, 3), (19, 26, 3), (20, 27, 3)], contact_shadow=False)
    # Shaded right buttress root
    c.R(24, 22, 3, 4, "bark", 1)
    c.R(26, 24, 4, 4, "bark", 1)
    c.R(27, 26, 3, 2, "bark", 0)
    c.HL(25, 28, 5, "moss", 0)

    # 2. Broad 3/4 Top Cut-Wood Rim & Hollow Basin (~42% height: y=3..15)
    rim_rows: dict[int, tuple[int, int]] = {
        3: (10, 21),
        4: (8, 23),
        5: (6, 25),
        6: (5, 26),
        7: (5, 26),
        8: (5, 27),
        9: (5, 27),
        10: (5, 27),
        11: (6, 26),
        12: (6, 25),
        13: (8, 24),
        14: (10, 22),
    }
    for y, (x0, x1) in rim_rows.items():
        for x in range(x0, x1 + 1):
            is_outer = (y == 3) or (x == x0) or (x == x1) or (y == 14)
            if is_outer:
                # Selective bark rim: sunlit top-left uses warm bark[2..3], shaded right/bottom uses bark[1..0]
                if y <= 7 and x <= 18:
                    c.P(x, y, "bark", 3 if x < 14 else 2)
                elif x >= x1 - 1 and y >= 8:
                    c.P(x, y, "bark", 1)
                else:
                    c.P(x, y, "bark", 2)
            else:
                # Thick 2-4px cut sapwood top plane
                if x + y <= 21:
                    c.P(x, y, "fungi", 3 if (y <= 5 and x <= 15) else 2)
                elif x <= 19 and y <= 12:
                    c.P(x, y, "fungi", 2)
                else:
                    c.P(x, y, "wood", 3 if y <= 11 else 2)

    # Crisp 1px bright front bevel along lower cut rim + 1px dark overhang lip on trunk below
    c.HL(10, 14, 7, "fungi", 3)
    c.HL(17, 14, 5, "fungi", 2)
    c.HL(8, 14, 2, "fungi", 2)
    c.HL(8, 15, 15, "bark", 0)
    c.HL(6, 13, 2, "bark", 1)
    c.HL(24, 13, 2, "bark", 0)

    # Small weathered front-right rim spill notch (x=18..19, y=13..14)
    c.R(18, 13, 2, 2, "wood", 2)
    c.R(18, 15, 2, 3, "water", 0)

    # 3. Inner Hollow Cavity Wall & Clear Blue Rainwater Pocket (x=8..23, y=5..12)
    pool_rows: dict[int, tuple[int, int]] = {
        5: (11, 20),
        6: (9, 22),
        7: (8, 23),
        8: (8, 23),
        9: (8, 23),
        10: (8, 23),
        11: (9, 22),
        12: (11, 20),
    }
    for y, (px0, px1) in pool_rows.items():
        for x in range(px0, px1 + 1):
            # 1-2px vertical inner wood drop along upper/back wall before water surface
            if y == 5 or (y == 6 and (x <= 10 or x >= 21)):
                c.P(x, y, "bark", 1 if x < 16 else 0)
            elif y == 6 or (y == 7 and x <= 11) or x == px0:
                # Deep shaded water tucked under top-left inner stump overhang
                c.P(x, y, "water", 0)
            elif y >= 9 and x >= 14 and x <= px1 - 1:
                # Sky-reflected bright blue water cluster on lower-right plane
                c.P(x, y, "water", 2)
            else:
                c.P(x, y, "water", 1)

    # Crisp 2-3px water specular catchlight + tiny floating green leaf (2x2)
    c.HL(16, 10, 3, "water", 3)
    c.HL(15, 11, 2, "water", 3)
    c.R(11, 8, 2, 2, "moss", 4)
    c.P(11, 8, "moss", 5)

    # 4. Multi-lobed stepped moss tufts (shoulder + root hollows) & bracket shelf fungi
    paint_moss_tuft(c, 4, 8, 5, 4, hi=5, mid=4, lo=2, rim_br=1)
    paint_moss_tuft(c, 6, 11, 5, 4, hi=5, mid=3, lo=2, rim_br=1)
    paint_moss_tuft(c, 4, 24, 5, 4, hi=5, mid=4, lo=2, rim_br=1)
    paint_moss_tuft(c, 12, 25, 6, 4, hi=4, mid=3, lo=2, rim_br=1)
    paint_moss_tuft(c, 21, 25, 5, 3, hi=4, mid=3, lo=1, rim_br=1)

    # Two overlapping chunky shelf fungi on shaded right flank (x=24..29, y=17..22)
    c.R(24, 17, 4, 2, "fungi", 3)
    c.HL(25, 18, 3, "fungi", 2)
    c.HL(24, 19, 4, "fungi", 0)
    c.R(26, 20, 4, 2, "fungi", 2)
    c.HL(26, 20, 3, "fungi", 3)
    c.HL(26, 22, 4, "fungi", 0)

    return c


def build_log_mossy_short(ramps: PaletteRamps) -> MaterialCanvas:
    """32x16 (2x1) Compact 3/4 mossy log billet with visible cut wood end-grain."""
    c = MaterialCanvas(32, 16, ramps)

    # Grounded 2px foot shadow beneath the log billet
    c.foot_shadow(4, 13, 24, h=2, mat="moss", t=0)

    # 1. Cylindrical 3/4 Horizontal Log Body (x=8..28, y=3..12)
    # Broad 3/4 top bark plane occupies y=3..7 (5px of 10px height = 50% top plane!)
    for y in range(3, 13):
        xl = 8
        xr = 27 if y in (3, 12) else 28
        for x in range(xl, xr + 1):
            if y == 3:
                # Sunlit upper-back bark ridge (NO pitch-dark top outline!)
                c.P(x, y, "bark", 3 if x < 23 else 2)
            elif y in (4, 5):
                # Broad lit 3/4 top bark surface with chunky 3-4px bark plates
                _, bt = tex_cluster(x, y, "bark", 3, s=31, scale=3, amt=0.35)
                c.P(x, y, "bark", max(2, min(3, bt)))
            elif y in (6, 7):
                # Front-top shoulder & longitudinal bark seam
                tone = 1 if (y == 7 and (x // 4) % 2 == 1) else 2
                c.P(x, y, "bark", tone)
            elif y in (8, 9, 10):
                # Shaded vertical front curve with chunky bark furrows
                tone = 0 if (y == 9 and x in (13, 14, 20, 21, 25)) else (2 if (y == 8 and x < 15) else 1)
                c.P(x, y, "bark", tone)
            else:
                # Deep under-curve cylinder shadow (y=11..12)
                c.P(x, y, "bark", 0 if y == 12 or x > 14 else 1)

        # Rounded weathered right butt end (x=26..28)
        if 4 <= y <= 11:
            c.P(xr, y, "bark", 1 if y <= 7 else 0)
            if xr - 1 >= 26:
                c.P(xr - 1, y, "bark", 2 if y <= 6 else 1)

    # Chunky broken stub branch knot on top-right (x=22..25, y=1..4) with 2x2 cut wood top
    c.R(22, 2, 4, 3, "bark", 2)
    c.VL(25, 2, 3, "bark", 1)
    c.R(22, 1, 3, 2, "fungi", 2)
    c.P(22, 1, "fungi", 3)

    # 2. Foreshortened 3/4 Cut Wood End-Grain Face on Front-Left (x=3..10, y=4..12)
    end_rows: dict[int, tuple[int, int]] = {
        4: (5, 9),
        5: (4, 10),
        6: (3, 10),
        7: (3, 10),
        8: (3, 10),
        9: (3, 10),
        10: (3, 10),
        11: (4, 9),
        12: (5, 8),
    }
    for y, (x0, x1) in end_rows.items():
        for x in range(x0, x1 + 1):
            if y == 4 or (x == x0 and y <= 8):
                # Sunlit top-left sapwood bevel
                c.P(x, y, "fungi", 3 if y <= 7 else 2)
            elif y == 12 or (x == x1 and y >= 10):
                # Shaded lower-right bark/rim edge
                c.P(x, y, "bark", 1 if y < 12 else 0)
            elif x == x1:
                # Crisp bevel ridge separating cut end-grain from bark side
                c.P(x, y, "wood", 2)
            elif 6 <= x <= 8 and 7 <= y <= 9:
                # Chunky 3x3 heartwood core
                c.P(x, y, "fungi", 1 if (x + y < 16) else 0)
            else:
                # Warm golden sapwood cross-section
                c.P(x, y, "fungi", 2 if y <= 9 else 3)
    # 2px radial heartwood check/grain accent
    c.R(5, 8, 2, 1, "wood", 2)
    c.R(6, 5, 2, 1, "fungi", 3)

    # 3. Multi-lobed Stepped Moss Blanket Crowning Log Top & Base (5 overlapping tufts)
    paint_moss_tuft(c, 11, 2, 5, 4, hi=5, mid=4, lo=3, rim_br=None)
    paint_moss_tuft(c, 15, 1, 6, 5, hi=5, mid=4, lo=2, rim_br=1)
    paint_moss_tuft(c, 13, 5, 5, 4, hi=4, mid=3, lo=2, rim_br=1)
    paint_moss_tuft(c, 18, 4, 5, 4, hi=5, mid=3, lo=2, rim_br=1)
    # Ground moss tufts hugging left & right base of log
    paint_moss_tuft(c, 2, 11, 4, 3, hi=4, mid=3, lo=2, rim_br=1)
    paint_moss_tuft(c, 24, 10, 5, 4, hi=5, mid=4, lo=2, rim_br=1)

    return c


def build_stump_cut_sm(ramps: PaletteRamps) -> MaterialCanvas:
    """16x16 (1x1) Small 3/4 fresh-cut wood stump on stepped moss cushion."""
    c = MaterialCanvas(16, 16, ramps)

    # Grounded 2px foot shadow (y=13..14)
    c.foot_shadow(2, 13, 12, h=2, mat="moss", t=0)

    # 1. Stepped Moss Cushion Base (back/side tufts first so stump sits firmly inside)
    paint_moss_tuft(c, 1, 10, 5, 3, hi=5, mid=4, lo=2, rim_br=1)
    paint_moss_tuft(c, 10, 10, 5, 3, hi=4, mid=3, lo=1, rim_br=1)

    # 2. Vertical Fluted Oak Bark Trunk + Root Flare (x=3..12, y=6..12)
    for y in range(6, 13):
        flare = 1 if y >= 10 else 0
        xl = 4 - flare
        xr = 11 + flare
        for x in range(xl, xr + 1):
            if x <= xl + 1:
                c.P(x, y, "bark", 3 if y < 11 else 2)
            elif x in (6, 7):
                c.P(x, y, "bark", 2 if y < 12 else 1)
            elif x == 8:
                # Vertical bark crevice
                c.P(x, y, "bark", 0 if y >= 8 else 1)
            elif x in (9, 10):
                c.P(x, y, "bark", 1)
            else:
                c.P(x, y, "bark", 0)

    # 3. Clear 3/4 Fresh-Cut Wood Top Plane (y=2..6 -> 5px tall out of 11px stump = 45%!)
    top_rows: dict[int, tuple[int, int]] = {
        2: (5, 10),
        3: (4, 11),
        4: (4, 11),
        5: (4, 11),
        6: (5, 10),
    }
    for y, (x0, x1) in top_rows.items():
        for x in range(x0, x1 + 1):
            if (x == x0 or x == x1) and y in (3, 4, 5):
                # Thin outer bark collar on left/right sides (sunlit left bark[3], shaded right bark[1])
                c.P(x, y, "bark", 3 if x == x0 else 1)
            elif y == 2:
                # Sunlit top-back cut sapwood edge (NO dark outline ring!)
                c.P(x, y, "fungi", 3 if x <= 8 else 2)
            elif y == 6:
                # Crisp 1px bright front bevel
                c.P(x, y, "fungi", 3 if x <= 8 else 2)
            elif 7 <= x <= 9 and y == 4:
                # Chunky 3x1 warm heartwood center
                c.P(x, y, "fungi", 1)
            elif x <= 6 and y <= 4:
                c.P(x, y, "fungi", 3)
            else:
                c.P(x, y, "fungi", 2)

    # 1px overhang lip crease directly beneath the cut top bevel (y=7)
    c.HL(5, 7, 3, "bark", 1)
    c.HL(8, 7, 3, "bark", 0)

    # Foreground moss tuft overlapping front-left root flare
    paint_moss_tuft(c, 3, 11, 4, 3, hi=5, mid=4, lo=2, rim_br=1)
    paint_moss_tuft(c, 9, 11, 4, 2, hi=4, mid=3, lo=2, rim_br=None)

    return c


def build_log_branch_litter(ramps: PaletteRamps) -> MaterialCanvas:
    """32x16 (2x1) Walkable (decal=True) fallen chunky forked branch and staggered mossy twigs.

    No heavy box foot_shadow so decal blends seamlessly onto grass; uses subtle 1px lower-right contact shadow.
    """
    c = MaterialCanvas(32, 16, ramps)

    # 1. Staggered Back/Upper-Left Mossy Twig (y=2..5, higher Y-depth for true 3/4 ground perspective)
    paint_thick_limb(c, [(5, 3, 2), (9, 2, 3), (13, 3, 2)], contact_shadow=True)
    c.R(4, 3, 2, 2, "fungi", 2)  # snapped pale wood tip
    c.P(4, 3, "fungi", 3)
    paint_moss_tuft(c, 8, 1, 4, 3, hi=5, mid=4, lo=2, rim_br=None)

    # 2. Upper-Right Back Fork of Main Fallen Bough (x=16..27, y=2..7)
    paint_thick_limb(c, [(15, 7, 3), (19, 5, 3), (23, 3, 3), (26, 2, 2)], contact_shadow=True)
    # Snapped wood tip on upper-right fork
    c.R(26, 2, 2, 2, "fungi", 2)
    c.P(26, 2, "fungi", 3)

    # 3. Main Chunky Fallen Bough Trunk & Lower-Right Foreground Fork (x=3..29, y=6..13)
    paint_thick_limb(c, [(4, 9, 4), (10, 8, 4), (16, 7, 4)], contact_shadow=True)
    paint_thick_limb(c, [(16, 8, 3), (22, 9, 3), (28, 11, 3)], contact_shadow=True)

    # Foreshortened 3/4 splintered cut/snapped wood butt on left end (x=2..5, y=9..12)
    c.R(2, 9, 3, 3, "fungi", 2)
    c.R(2, 9, 2, 2, "fungi", 3)
    c.HL(3, 12, 3, "bark", 1)
    c.P(4, 10, "fungi", 1)

    # Sun-bleached peeled sapwood patch along foreground limb top plane
    c.HL(20, 9, 4, "fungi", 2)
    c.HL(21, 9, 2, "fungi", 3)
    # Snapped foreground fork tip (x=28..30, y=11..13)
    c.R(28, 11, 2, 2, "fungi", 2)
    c.P(29, 13, "bark", 0)

    # 4. Stepped Moss & Fallen Oak Leaf Tufts (4 staggered clusters, 1px subtle lower-right contact shadow)
    # Moss cushion growing across main fork crotch
    paint_moss_tuft(c, 13, 5, 5, 4, hi=5, mid=4, lo=2, rim_br=1)
    # Fresh green oak leaf cluster tucked beside upper-right fork
    paint_moss_tuft(c, 22, 5, 5, 3, hi=5, mid=4, lo=2, rim_br=1)
    # Lower-left mossy leaf cluster staggered in foreground
    paint_moss_tuft(c, 8, 11, 5, 3, hi=5, mid=3, lo=2, rim_br=1)
    # Crisp 3x2 warm amber autumn oak leaf accent near foreground fork
    c.R(19, 12, 3, 2, "fungi", 2)
    c.P(19, 12, "fungi", 3)
    c.P(21, 13, "fungi", 1)
    c.HL(20, 14, 2, "bark", 0)

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)

    targets = {
        "bd-eco-stump-hollow-water": build_stump_hollow_water,
        "bd-eco-log-mossy-short": build_log_mossy_short,
        "bd-eco-stump-cut-sm": build_stump_cut_sm,
        "bd-eco-log-branch-litter": build_log_branch_litter,
    }
    for sprite_id, builder in targets.items():
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
