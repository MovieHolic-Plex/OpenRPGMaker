#!/usr/bin/env python3
"""oz05_b01 generator — occult_zombie cursed ritual forest weeping pagoda tree.

Generates ONLY `oz-w05-tree-weeping-pagoda.png` (64x64, formClass=A, decal=False)
into `pieces/` without touching pre-existing verified sprites.
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/occult-zombie.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def paint_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    lit_mat: str = "wood",
    shd_mat: str = "darkwood",
) -> None:
    """Sculpt a chunky (>=2-5px) 3D cylindrical branch/root along control circles."""
    dense: list[tuple[float, float, float]] = []
    for i in range(len(pts) - 1):
        x0, y0, r0 = pts[i]
        x1, y1, r1 = pts[i + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2))
        for k in range(steps + 1):
            t = k / steps
            dense.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t))

    pixels: dict[tuple[int, int], tuple[float, float, float]] = {}
    for cx, cy, r in dense:
        ri = int(math.ceil(r)) + 1
        for py in range(int(cy) - ri, int(cy) + ri + 1):
            for px in range(int(cx) - ri, int(cx) + ri + 1):
                dx = (px + 0.5 - cx) / max(r, 0.8)
                dy = (py + 0.5 - cy) / max(r, 0.8)
                d = dx * dx + dy * dy
                if d <= 1.0:
                    prev = pixels.get((px, py))
                    if prev is None or d < prev[2]:
                        pixels[(px, py)] = (dx, dy, d)

    for (px, py), (dx, dy, d) in pixels.items():
        lit = -dx * 0.68 - dy * 0.73
        bark_plate = ((h32(px // 2, py // 3, 19) % 5) - 2) * 0.08
        v = lit + bark_plate
        on_edge = any((px + ox, py + oy) not in pixels for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if on_edge and (dx + dy > 0.18):
            c.P(px, py, shd_mat, 0 if dx + dy > 0.65 else 1)
        elif v > 0.36:
            c.P(px, py, lit_mat, 5)
        elif v > 0.08:
            c.P(px, py, lit_mat, 4)
        elif v > -0.22:
            c.P(px, py, lit_mat, 3)
        elif v > -0.50:
            c.P(px, py, shd_mat, 3)
        else:
            c.P(px, py, shd_mat, 1)


def paint_pagoda_canopy(
    c: MaterialCanvas,
    lobes: list[tuple[list[tuple[float, float, float]], float, int]],
) -> None:
    """Sculpt 7 overlapping 3D clay canopy lobes with organic scalloped crevices & sel-out."""
    # Evaluate all lobes together + track topmost lobe ownership for inter-lobe crevices
    canvas_pts: dict[tuple[int, int], tuple[int, float, float, float, float, float]] = {}

    for lobe_idx, (blobs, bias, seed) in enumerate(lobes):
        all_x = [b[0] for b in blobs]
        all_y = [b[1] for b in blobs]
        cx_mid = sum(all_x) / len(all_x)
        cy_mid = sum(all_y) / len(all_y)
        span_x = max(5.5, (max(b[0] + b[2] for b in blobs) - min(b[0] - b[2] for b in blobs)) * 0.5)
        span_y = max(4.5, (max(b[1] + b[2] for b in blobs) - min(b[1] - b[2] for b in blobs)) * 0.5)

        lobe_pts: dict[tuple[int, int], tuple[float, float, float]] = {}
        for bx, by, br in blobs:
            ri = int(math.ceil(br)) + 1
            for py in range(int(by) - ri, int(by) + ri + 1):
                for px in range(int(bx) - ri, int(bx) + ri + 1):
                    # Organic 3px leaf-cluster silhouette scallop (breaks perfect circles)
                    scallop = ((h32(px // 3, py // 2, seed + 13) % 5) - 2) * 0.06
                    eff_r = max(1.5, br * (1.0 + scallop))
                    dx = (px + 0.5 - bx) / eff_r
                    dy = (py + 0.5 - by) / eff_r
                    d = dx * dx + dy * dy
                    if d <= 1.0:
                        prev = lobe_pts.get((px, py))
                        if prev is None or d < prev[2]:
                            lobe_pts[(px, py)] = (dx, dy, d)

        for (px, py), (ldx, ldy, ld) in lobe_pts.items():
            gx = (px + 0.5 - cx_mid) / span_x
            gy = (py + 0.5 - cy_mid) / span_y
            canvas_pts[(px, py)] = (lobe_idx, gx, gy, ldx, ldy, bias)

    # Global canopy illumination + local lobe 3D clay volume + 3-4px leaf clusters
    for (px, py), (lobe_idx, gx, gy, ldx, ldy, bias) in canvas_pts.items():
        seed = lobes[lobe_idx][2]
        glob_x = (px - 29.0) / 24.0
        glob_y = (py - 16.0) / 13.0
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, (gx * gx + gy * gy) * 0.70)))

        glob_lit = (-glob_x * 0.44 - glob_y * 0.62) * 0.48
        lobe_lit = (-gx * 0.52 - gy * 0.72) * 0.44 + nz * 0.26
        sub_lit = (-ldx * 0.35 - ldy * 0.55) * 0.18
        cluster = ((h32(px // 3, py // 2, seed) % 5) - 2) * 0.11
        v = glob_lit + lobe_lit + sub_lit + cluster + bias

        if v > 0.72:
            c.P(px, py, "moss", 5)
        elif v > 0.38:
            c.P(px, py, "moss", 4)
        elif v > 0.06:
            c.P(px, py, "moss", 3)
        elif v > -0.24:
            c.P(px, py, "moss", 2)
        elif v > -0.52:
            c.P(px, py, "moss", 1)
        elif v > -0.78:
            c.P(px, py, "foliage", 1)
        else:
            c.P(px, py, "foliage", 0)

    # Organic broken inter-lobe overhang pockets (cast shadow onto lower lobe, NOT pancake rings)
    for (px, py), (lobe_idx, gx, gy, _ldx, _ldy, _bias) in canvas_pts.items():
        up = canvas_pts.get((px, py - 1))
        up2 = canvas_pts.get((px, py - 2))
        lf = canvas_pts.get((px - 1, py))
        # Upper lobe overhangs a lower lobe -> tuck 1-2px clustered crevice shadow UNDER upper lobe
        if up is not None and up[0] > lobe_idx:
            # Break crevice on far-left sunlit seam into soft mid-dark clusters instead of hard black line
            notch = h32(px // 3, py // 2, 91) % 4
            if px < 20 and notch == 0:
                c.shift(px, py, -1)
            elif px < 22:
                c.P(px, py, "moss", 1)
            else:
                c.P(px, py, "moss" if notch == 0 else "foliage", 0 if px > 32 else 1)
        elif up2 is not None and up2[0] > lobe_idx and (h32(px // 2, py, 97) % 2 == 0):
            c.shift(px, py, -1)
        elif lf is not None and lf[0] > lobe_idx and px > 28:
            c.shift(px, py, -1)

    # Selective outer silhouette rim: open sunlit top-left crown, dark shaded bottom/right overhangs
    for (px, py), (_lobe_idx, _gx, _gy, _ldx, _ldy, _bias) in canvas_pts.items():
        up_out = (px, py - 1) not in canvas_pts
        dn_out = (px, py + 1) not in canvas_pts
        lf_out = (px - 1, py) not in canvas_pts
        rt_out = (px + 1, py) not in canvas_pts
        if not (up_out or dn_out or lf_out or rt_out):
            continue
        glob_x = (px - 30.0) / 24.0
        glob_y = (py - 17.0) / 12.0
        if dn_out:
            c.P(px, py, "foliage", 0 if glob_x > -0.35 else 1)
        elif rt_out and glob_y > -0.25:
            c.P(px, py, "foliage" if glob_y > 0.15 else "moss", 1)
        elif (up_out or lf_out) and (glob_x + glob_y < 0.15):
            # Sunlit top-left open crown — NEVER dark-ring! Keep crisp lit/mid sage step 3..5
            cur = c.get(px, py)
            if cur is not None and cur[0] == "moss":
                c.P(px, py, "moss", max(3, cur[1]))
        else:
            cur = c.get(px, py)
            if cur is not None:
                c.P(px, py, "moss", min(cur[1], 2))


def paint_weeping_curtain(
    c: MaterialCanvas,
    x: int,
    y0: int,
    length: int,
    width: int,
    *,
    sway: int = 0,
    lit_boost: int = 0,
    seed: int = 1,
) -> None:
    """Paint a chunky 2-4px pendulous weeping moss curtain with solid overlap & 3D shading."""
    prev_x0 = x
    prev_w = width
    for dy in range(length):
        t = dy / max(1, length - 1)
        dx_shift = 1 if (sway > 0 and t > 0.55) else (-1 if (sway < 0 and t > 0.55) else 0)
        w = max(2, width - (1 if t > 0.62 and width >= 3 else 0) - (1 if t > 0.85 and width >= 4 else 0))
        if dy % 5 in (1, 2) and t < 0.72 and h32(x, dy // 3, seed) % 3 == 0:
            w = min(4, w + 1)
        px0 = x + dx_shift
        # Guarantee >=2px horizontal overlap with previous row so curtains never pinch diagonally
        if dy > 0 and min(px0 + w, prev_x0 + prev_w) - max(px0, prev_x0) < 2:
            w = max(w, 3)
            if px0 > prev_x0:
                px0 = prev_x0
        prev_x0, prev_w = px0, w
        py = y0 + dy

        under_canopy = -1 if dy < 2 else 0
        tip_shade = -1 if dy >= length - 2 else 0

        for i in range(w):
            px = px0 + i
            if i == 0:
                tone = max(2, min(5, 3 + lit_boost + under_canopy + tip_shade))
                c.P(px, py, "moss", tone)
            elif i == w - 1:
                if under_canopy < 0 or dy >= length - 2:
                    c.P(px, py, "foliage", 0 if w >= 3 else 1)
                else:
                    c.P(px, py, "moss", max(1, 1 + max(0, lit_boost - 1)))
            else:
                cl = 1 if (h32(px // 2, py // 3, seed + 5) % 3 == 0) else 0
                tone = max(1, min(4, 2 + lit_boost + cl + under_canopy))
                c.P(px, py, "moss", tone)


def paint_mossy_boulder(c: MaterialCanvas, cx: int, cy: int) -> None:
    """Sculpt an organic 3/4 root-gripped ritual stone boulder with clear 3/4 top plane & moss cap."""
    c.blob([(cx, cy, 4.4), (cx + 3, cy + 1, 3.8), (cx - 2, cy + 1, 3.4)], "stone", base=3, s=31, rim=1)
    # Crisp 3/4 top plane highlight on boulder crown + damp moss blanket
    c.R(cx - 3, cy - 3, 6, 2, "stone", 5)
    c.R(cx - 2, cy - 1, 6, 2, "stone", 4)
    c.R(cx - 2, cy - 4, 5, 2, "moss", 4)
    c.R(cx - 1, cy - 2, 4, 2, "moss", 3)
    c.R(cx - 3, cy + 2, 7, 2, "stone", 1)


def build_weeping_pagoda(ramps: PaletteRamps) -> MaterialCanvas:
    c = MaterialCanvas(64, 64, ramps)

    # 1. Deep brooding under-canopy shadow cavity (creates dark forest depth behind limbs & curtains)
    c.blob(
        [(21, 22, 8.2), (32, 21, 9.5), (43, 23, 8.5), (14, 24, 6.2), (50, 25, 6.5)],
        "foliage",
        base=1,
        s=11,
        rim=0,
    )

    # 2. Gnarled S-curved darkwood trunk, spreading 3/4 buttress roots & reaching scholar limbs
    paint_limb(c, [(27, 48, 3.6), (20, 52, 3.0), (14, 56, 2.3), (10, 58, 1.7)])
    paint_limb(c, [(37, 48, 3.8), (44, 53, 3.1), (50, 57, 2.3), (54, 59, 1.7)])

    paint_limb(
        c,
        [
            (32, 56, 7.2),
            (31, 50, 6.4),
            (29, 44, 5.5),
            (30, 38, 5.0),
            (32, 32, 5.4),
            (31, 26, 5.8),
        ],
    )

    # Gnarled limbs reaching outward into canopy pockets (visible between hanging curtains)
    paint_limb(c, [(29, 32, 3.8), (21, 28, 3.1), (14, 25, 2.4)])
    paint_limb(c, [(34, 31, 3.8), (42, 27, 3.1), (49, 25, 2.4)])
    paint_limb(c, [(31, 28, 3.5), (28, 22, 2.8)])

    # Organic mossy stone boulder nestled into left buttress root + foreground root knuckles
    paint_mossy_boulder(c, 13, 55)
    paint_limb(c, [(28, 49, 3.6), (23, 55, 3.0), (18, 59, 2.2), (15, 60, 1.7)])
    paint_limb(c, [(32, 50, 3.5), (30, 56, 2.9), (28, 60, 2.1)])
    paint_limb(c, [(35, 50, 3.6), (39, 56, 3.0), (43, 60, 2.2), (46, 61, 1.6)])

    # Cursed hollow knot & deep bark crevices (chunky >=2-4px clusters, zero 1px noise)
    c.R(31, 41, 3, 6, "darkwood", 0)
    c.R(30, 42, 2, 4, "darkwood", 1)
    c.R(32, 43, 2, 4, "ink", 0)
    c.R(31, 46, 2, 2, "moss", 4)
    c.R(32, 47, 2, 2, "teal", 3)

    c.R(22, 57, 5, 3, "darkwood", 0)
    c.R(23, 58, 4, 2, "ink", 0)
    c.R(33, 56, 5, 4, "darkwood", 0)
    c.R(34, 58, 4, 3, "ink", 0)

    # Sunlit bark plates & creeping damp moss on upper-left root shoulders
    c.R(26, 36, 2, 5, "wood", 5)
    c.R(25, 42, 2, 5, "wood", 5)
    c.R(27, 39, 2, 4, "wood", 4)
    c.R(22, 52, 3, 2, "wood", 5)
    c.R(18, 56, 3, 2, "wood", 4)
    c.R(29, 53, 2, 4, "wood", 4)
    c.R(23, 49, 3, 2, "moss", 3)
    c.R(24, 48, 2, 2, "moss", 4)

    # 3. Back-layer weeping moss curtains (behind canopy front rim, adding depth around trunk)
    paint_weeping_curtain(c, 19, 26, 14, 3, sway=-1, lit_boost=0, seed=41)
    paint_weeping_curtain(c, 25, 27, 11, 3, sway=0, lit_boost=-1, seed=43)
    paint_weeping_curtain(c, 37, 27, 12, 3, sway=1, lit_boost=-1, seed=47)
    paint_weeping_curtain(c, 44, 26, 15, 3, sway=1, lit_boost=-1, seed=53)

    # 4. 7 overlapping 3D clay pagoda canopy tiers (back/low -> mid -> apex sunlit crown)
    paint_pagoda_canopy(
        c,
        [
            ([(48, 22, 7.0), (54, 24, 5.8), (43, 23, 6.4)], -0.18, 21),  # Lower-right shaded wing
            ([(13, 21, 7.2), (8, 23, 5.6), (19, 22, 6.6)], 0.06, 23),    # Lower-left sunlit shoulder
            ([(42, 16, 7.8), (49, 18, 6.5), (36, 17, 6.8)], -0.06, 29),  # Mid-right pagoda tier
            ([(19, 14, 8.2), (13, 16, 6.6), (25, 16, 7.4)], 0.14, 37),   # Mid-left sunlit umbrella
            ([(29, 20, 7.2), (35, 21, 6.6), (23, 21, 6.0)], 0.04, 59),   # Center-front cascading apron
            ([(36, 11, 7.4), (41, 13, 6.2), (31, 12, 6.6)], 0.08, 61),   # Upper-right crown shoulder
            ([(25, 8, 8.0), (19, 10, 6.6), (30, 9, 7.0)], 0.22, 67),     # Apex sunlit pagoda crown
        ],
    )

    # 5. Foreground pendulous weeping moss & scholar bough curtains (varied asymmetric lengths)
    paint_weeping_curtain(c, 6, 25, 14, 3, sway=-1, lit_boost=1, seed=71)
    paint_weeping_curtain(c, 11, 24, 19, 4, sway=-1, lit_boost=1, seed=73)
    paint_weeping_curtain(c, 16, 25, 13, 3, sway=0, lit_boost=1, seed=79)
    paint_weeping_curtain(c, 22, 24, 11, 3, sway=0, lit_boost=1, seed=83)
    paint_weeping_curtain(c, 28, 24, 9, 3, sway=0, lit_boost=0, seed=89)
    paint_weeping_curtain(c, 35, 24, 10, 3, sway=0, lit_boost=0, seed=97)
    paint_weeping_curtain(c, 41, 24, 15, 3, sway=1, lit_boost=0, seed=101)
    paint_weeping_curtain(c, 48, 25, 18, 4, sway=1, lit_boost=0, seed=103)
    paint_weeping_curtain(c, 54, 26, 13, 3, sway=1, lit_boost=-1, seed=107)

    # 6. Grounded 2px opaque contact shadow beneath mossy boulder & buttress roots
    c.foot_shadow(8, 59, 12, h=2, mat="ink", t=0)
    c.foot_shadow(15, 60, 34, h=2, mat="ink", t=0)
    c.foot_shadow(46, 59, 10, h=2, mat="ink", t=0)

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    canvas = build_weeping_pagoda(ramps)
    out_path = OUT_DIR / "oz-w05-tree-weeping-pagoda.png"
    canvas.save(out_path)
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
