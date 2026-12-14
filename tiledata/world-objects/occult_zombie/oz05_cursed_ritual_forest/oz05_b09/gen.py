#!/usr/bin/env python3
"""oz05_b09 generator — occult_zombie cursed ritual forest overgrown grave thicket.

Generates ONLY `oz-w05-grove-grave-thicket.png` (80x64, formClass=A, decal=False)
into `pieces/` without overwriting any pre-existing verified PNGs outside target list.
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/occult-zombie.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def paint_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    lit_mat: str = "wood",
    shd_mat: str = "darkwood",
    seed: int = 17,
) -> None:
    """Sculpt a chunky (>=2-6px) 3D cylindrical tree trunk, root, or thorny cane."""
    dense: list[tuple[float, float, float]] = []
    for i in range(len(pts) - 1):
        x0, y0, r0 = pts[i]
        x1, y1, r1 = pts[i + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.2))
        for k in range(steps + 1):
            t = k / steps
            dense.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t))

    pixels: dict[tuple[int, int], tuple[float, float, float]] = {}
    for cx, cy, r in dense:
        ri = int(math.ceil(r)) + 1
        for py in range(int(cy) - ri, int(cy) + ri + 1):
            for px in range(int(cx) - ri, int(cx) + ri + 1):
                dx = (px + 0.5 - cx) / max(r, 0.85)
                dy = (py + 0.5 - cy) / max(r, 0.85)
                d = dx * dx + dy * dy
                if d <= 1.0:
                    prev = pixels.get((px, py))
                    if prev is None or d < prev[2]:
                        pixels[(px, py)] = (dx, dy, d)

    lit_hi = min(c.ramp_len(lit_mat) - 1, 5)
    for (px, py), (dx, dy, _d) in pixels.items():
        lit = -dx * 0.66 - dy * 0.74
        bark = ((h32(px // 2, py // 3, seed) % 5) - 2) * 0.09
        v = lit + bark
        on_edge = any((px + ox, py + oy) not in pixels for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if on_edge and (dx + dy > 0.22):
            c.P(px, py, shd_mat, 0 if dx + dy > 0.68 else 1)
        elif v > 0.36:
            c.P(px, py, lit_mat, lit_hi)
        elif v > 0.08:
            c.P(px, py, lit_mat, max(2, lit_hi - 1))
        elif v > -0.22:
            c.P(px, py, lit_mat, max(1, lit_hi - 2))
        elif v > -0.50:
            c.P(px, py, shd_mat, 3)
        else:
            c.P(px, py, shd_mat, 1)


def paint_clay_canopy(
    c: MaterialCanvas,
    lobes: list[tuple[list[tuple[float, float, float]], str, float, int]],
    *,
    center_x: float,
    center_y: float,
    rad_x: float,
    rad_y: float,
) -> None:
    """Sculpt overlapping 3D clay foliage/bramble lobes with open sunlit top-left crowns."""
    canvas_pts: dict[tuple[int, int], tuple[int, str, float, float, float, float, float]] = {}

    for lobe_idx, (blobs, mat, bias, seed) in enumerate(lobes):
        cx_mid = sum(b[0] for b in blobs) / len(blobs)
        cy_mid = sum(b[1] for b in blobs) / len(blobs)
        span_x = max(4.5, (max(b[0] + b[2] for b in blobs) - min(b[0] - b[2] for b in blobs)) * 0.5)
        span_y = max(4.0, (max(b[1] + b[2] for b in blobs) - min(b[1] - b[2] for b in blobs)) * 0.5)

        lobe_pts: dict[tuple[int, int], tuple[float, float, float]] = {}
        for bx, by, br in blobs:
            ri = int(math.ceil(br)) + 1
            for py in range(int(by) - ri, int(by) + ri + 1):
                for px in range(int(bx) - ri, int(bx) + ri + 1):
                    scallop = ((h32(px // 3, py // 2, seed + 13) % 5) - 2) * 0.07
                    eff_r = max(1.6, br * (1.0 + scallop))
                    dx = (px + 0.5 - bx) / eff_r
                    dy = (py + 0.5 - by) / eff_r
                    d = dx * dx + dy * dy
                    if d <= 1.0:
                        prev = lobe_pts.get((px, py))
                        if prev is None or d < prev[2]:
                            lobe_pts[(px, py)] = (dx, dy, d)

        for (px, py), (ldx, ldy, _ld) in lobe_pts.items():
            gx = (px + 0.5 - cx_mid) / span_x
            gy = (py + 0.5 - cy_mid) / span_y
            canvas_pts[(px, py)] = (lobe_idx, mat, gx, gy, ldx, ldy, bias)

    for (px, py), (lobe_idx, mat, gx, gy, ldx, ldy, bias) in canvas_pts.items():
        seed = lobes[lobe_idx][3]
        glob_x = (px - center_x) / rad_x
        glob_y = (py - center_y) / rad_y
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, (gx * gx + gy * gy) * 0.72)))

        glob_lit = (-glob_x * 0.42 - glob_y * 0.58) * 0.46
        lobe_lit = (-gx * 0.54 - gy * 0.72) * 0.44 + nz * 0.26
        sub_lit = (-ldx * 0.34 - ldy * 0.52) * 0.18
        cluster = ((h32(px // 3, py // 2, seed) % 5) - 2) * 0.11
        v = glob_lit + lobe_lit + sub_lit + cluster + bias

        if mat == "midori":
            tone = 6 if v > 0.74 else 5 if v > 0.42 else 4 if v > 0.10 else 3 if v > -0.22 else 2 if v > -0.52 else 1
            if v <= -0.76:
                c.P(px, py, "foliage", 0)
            else:
                c.P(px, py, "midori", tone)
        elif mat == "moss":
            tone = 5 if v > 0.72 else 4 if v > 0.38 else 3 if v > 0.06 else 2 if v > -0.26 else 1
            if v <= -0.58:
                c.P(px, py, "foliage", 1 if v > -0.80 else 0)
            else:
                c.P(px, py, "moss", tone)
        else:
            tone = 5 if v > 0.76 else 4 if v > 0.40 else 3 if v > 0.06 else 2 if v > -0.26 else 1 if v > -0.62 else 0
            c.P(px, py, "foliage", tone)

    # Inter-lobe overhang crevices (cast shadow under overlapping upper lobes)
    for (px, py), (lobe_idx, _mat, _gx, _gy, _ldx, _ldy, _bias) in canvas_pts.items():
        up = canvas_pts.get((px, py - 1))
        up2 = canvas_pts.get((px, py - 2))
        lf = canvas_pts.get((px - 1, py))
        if up is not None and up[0] > lobe_idx:
            notch = h32(px // 3, py // 2, 91) % 4
            if px < center_x - 10 and notch == 0:
                c.shift(px, py, -1)
            else:
                c.P(px, py, "foliage", 0 if px > center_x + 4 and notch != 0 else 1)
        elif up2 is not None and up2[0] > lobe_idx and (h32(px // 2, py, 97) % 2 == 0):
            c.shift(px, py, -1)
        elif lf is not None and lf[0] > lobe_idx and px > center_x:
            c.shift(px, py, -1)

    # Selective outer silhouette rim: NEVER dark-ring sunlit top-left crowns
    for (px, py), (_lobe_idx, mat, _gx, _gy, _ldx, _ldy, _bias) in canvas_pts.items():
        up_out = (px, py - 1) not in canvas_pts
        dn_out = (px, py + 1) not in canvas_pts
        lf_out = (px - 1, py) not in canvas_pts
        rt_out = (px + 1, py) not in canvas_pts
        if not (up_out or dn_out or lf_out or rt_out):
            continue
        glob_x = (px - center_x) / rad_x
        glob_y = (py - center_y) / rad_y
        if dn_out:
            c.P(px, py, "foliage", 0 if glob_x > -0.35 else 1)
        elif rt_out and glob_y > -0.20:
            c.P(px, py, "foliage" if glob_y > 0.15 else mat, 1)
        elif (up_out or lf_out) and (glob_x + glob_y < 0.22):
            cur = c.get(px, py)
            if cur is not None:
                c.P(px, py, cur[0], max(3, cur[1]))
        else:
            cur = c.get(px, py)
            if cur is not None:
                c.P(px, py, cur[0], min(cur[1], 2))


def paint_half_swallowed_stele(c: MaterialCanvas) -> None:
    """Sculpt a weathered 3/4 stone grave stele tilted & half-swallowed by moss, earth, and roots.

    Shows clear ~36% 3/4 top planes on both the chamfered stele crown and sunken plinth slab.
    """
    # Sunken base plinth (half-buried in forest soil on the left/front)
    c.box3(33, 50, 17, top=4, front=5, mat="flagstone", tt=4, ft=2, seed=41)

    # Main granite stele block: x=35..49 (w=15), 3/4 top plane y=32..38 (7px), front face y=39..52 (14px)
    # Rounded/chamfered traditional Korean tombstone crown (`비두`)
    c.F(36, 32, 13, 2, lambda wx, wy, _lx, _ly: tex_cluster(wx, wy, "stone", 5, s=51, scale=3, amt=0.25))
    c.F(35, 34, 15, 4, lambda wx, wy, _lx, _ly: tex_cluster(wx, wy, "stone", 5, s=53, scale=3, amt=0.28))
    # Sunlit top-left catchlight & 1px front bevel on 3/4 top plane
    c.HL(36, 32, 10, "stone", 6)
    c.VL(35, 34, 4, "stone", 6)
    c.HL(35, 38, 15, "stone", 6)  # 1px crisp front bevel
    # Broken/chipped upper-right corner on stele crown
    c.P(48, 32, None)
    c.R(47, 33, 3, 2, "stone", 3)
    c.R(48, 35, 2, 3, "stone", 2)

    # Front vertical face of stele (y=39..52) with 1px overhang lip shadow
    c.F(35, 39, 15, 14, lambda wx, wy, _lx, _ly: tex_cluster(wx, wy, "stone", 3, s=59, scale=3, amt=0.30))
    c.HL(35, 39, 15, "stone", 2)  # 1px under-lip shadow
    c.VL(35, 39, 13, "stone", 4)  # lit left vertical bevel
    c.VL(48, 39, 14, "stone", 1)  # shaded right side plane (2px thick 3D depth)
    c.VL(49, 35, 18, "stone", 0)

    # Carved vertical inscription tablet recess & chunky 2px weathered character strokes
    c.R(39, 41, 6, 10, "flagstone", 2)
    c.VL(44, 41, 10, "stone", 4)
    c.R(41, 42, 2, 2, "stone", 1)
    c.R(41, 45, 2, 2, "stone", 1)
    c.R(41, 48, 2, 2, "stone", 1)

    # Diagonal fracture crack across stele face (chunky 2px stepped cleft)
    c.R(36, 44, 3, 2, "stone", 1)
    c.R(38, 45, 2, 2, "ink", 1)

    # Weathered ritual paper talisman pasted over the upper-left stele shoulder (4x7px chunky)
    c.R(36, 37, 4, 7, "kinari", 4)
    c.HL(36, 37, 4, "kinari", 5)
    c.VL(39, 38, 6, "kinari", 2)
    c.R(37, 39, 2, 2, "red", 3)
    c.R(37, 42, 2, 2, "red", 2)

    # Thick creeping moss blanket swallowing the right crown & base of the stele
    c.blob([(46, 35, 3.2), (48, 38, 3.0), (47, 41, 2.6)], "moss", base=3, s=63, rim=None)
    c.R(44, 34, 4, 2, "moss", 4)
    c.R(46, 36, 3, 3, "moss", 3)
    c.R(48, 39, 2, 3, "foliage", 1)


def paint_thorny_cane(
    c: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    thorns: list[tuple[int, int, int]],
    *,
    seed: int = 71,
) -> None:
    """Paint a chunky 2-3px arched thorny bramble cane with 2px pale thorn spurs."""
    paint_limb(c, pts, lit_mat="wood", shd_mat="darkwood", seed=seed)
    for tx, ty, side in thorns:
        # 2x2 / 2x1 chunky thorn spur (never isolated 1px confetti)
        c.R(tx, ty, 2, 1, "cedar", 5)
        c.P(tx + (0 if side <= 0 else 1), ty + 1, "wood", 3)


def paint_blood_mushrooms(c: MaterialCanvas, cx: int, cy: int) -> None:
    """Paint a chunky 3/4 pair of crimson grave mushrooms at the damp root-stele base."""
    # Larger cap (5x3 cap + 2x3 stalk)
    c.R(cx, cy + 2, 2, 3, "kinari", 4)
    c.VL(cx + 1, cy + 2, 3, "kinari", 2)
    c.R(cx - 2, cy, 5, 2, "red", 3)
    c.R(cx - 1, cy - 1, 3, 2, "red", 4)
    c.R(cx - 1, cy - 1, 2, 1, "red", 5)
    c.HL(cx - 1, cy + 1, 4, "red", 1)
    # Smaller companion cap (4x2 cap + 2x2 stalk)
    c.R(cx + 4, cy + 3, 2, 2, "kinari", 3)
    c.R(cx + 3, cy + 1, 4, 2, "red", 3)
    c.R(cx + 3, cy + 1, 2, 1, "red", 4)


def build_grave_thicket(ramps: PaletteRamps) -> MaterialCanvas:
    c = MaterialCanvas(80, 64, ramps)

    # 1. Deep brooding forest shadow core behind copse trunks & thorny brambles
    c.blob(
        [
            (22, 26, 10.5),
            (35, 29, 10.5),
            (52, 31, 10.5),
            (63, 29, 8.5),
            (28, 38, 8.5),
            (48, 38, 8.5),
            (18, 46, 9.0),
            (38, 49, 10.0),
            (59, 48, 9.5),
        ],
        "foliage",
        base=1,
        s=11,
        rim=0,
    )

    # 2. Damp forest earth & mossy grave mound rise behind/under the thicket
    c.blob(
        [(20, 54, 6.5), (32, 55, 7.0), (48, 55, 7.2), (62, 54, 6.5)],
        "soil",
        base=2,
        s=19,
        rim=0,
    )

    # 3. Crooked Copse Trunks & Gnarled Branches (2 distinct crooked trees + dead snag limb)
    # Left elder crooked tree leaning over the grave stele
    paint_limb(c, [(19, 48, 3.5), (12, 53, 2.8), (7, 57, 2.1)], seed=21)
    paint_limb(
        c,
        [
            (21, 55, 5.6),
            (19, 48, 5.0),
            (18, 40, 4.4),
            (21, 33, 4.0),
            (26, 26, 3.6),
            (23, 19, 3.0),
        ],
        seed=23,
    )
    paint_limb(c, [(19, 35, 3.2), (12, 28, 2.6), (8, 23, 2.0)], seed=25)
    paint_limb(c, [(24, 29, 3.2), (34, 24, 2.6), (41, 21, 2.0)], seed=27)

    # Right twisted scrub tree + crooked ash-grey dead snag fork poking out upper-right
    paint_limb(
        c,
        [
            (60, 54, 4.6),
            (62, 47, 4.0),
            (60, 39, 3.6),
            (56, 31, 3.2),
            (59, 24, 2.6),
        ],
        seed=29,
    )
    paint_limb(
        c,
        [(61, 35, 2.8), (68, 28, 2.3), (73, 21, 1.8), (76, 17, 1.4)],
        lit_mat="cedar",
        shd_mat="wood",
        seed=31,
    )
    paint_limb(
        c,
        [(69, 27, 2.0), (74, 26, 1.5)],
        lit_mat="cedar",
        shd_mat="wood",
        seed=33,
    )

    # Mid-background bramble mass framing behind the stone stele
    paint_clay_canopy(
        c,
        [
            ([(28, 45, 6.4), (34, 44, 6.0), (23, 47, 5.6)], "foliage", -0.10, 101),
            ([(52, 44, 6.6), (47, 45, 5.8), (57, 46, 5.8)], "foliage", -0.14, 103),
        ],
        center_x=40.0,
        center_y=44.0,
        rad_x=28.0,
        rad_y=12.0,
    )

    # 4. Half-swallowed 3/4 stone grave stele nestled in the copse
    paint_half_swallowed_stele(c)

    # Gnarled tree root snaking from left trunk right over the sunken plinth & gripping the stele!
    paint_limb(
        c,
        [(22, 51, 3.3), (28, 53, 2.7), (34, 52, 2.2), (39, 53, 1.8)],
        seed=37,
    )
    paint_limb(c, [(20, 52, 3.2), (16, 57, 2.4), (13, 59, 1.8)], seed=39)

    # 5. Upper 3/4 Crooked Tree Canopies (8 overlapping 3D clay lobes across both trees)
    paint_clay_canopy(
        c,
        [
            # Right crooked tree canopy lobes (slightly darker/cooler mountain shade)
            ([(65, 29, 6.8), (71, 31, 5.6), (59, 30, 6.0)], "foliage", -0.16, 111),
            ([(53, 25, 7.0), (47, 26, 5.8), (58, 26, 6.2)], "moss", -0.04, 113),
            ([(60, 18, 7.2), (66, 20, 5.8), (54, 19, 6.2)], "midori", 0.08, 117),
            # Left larger crooked tree canopy lobes (back/lower -> sunlit top-left crown)
            ([(37, 23, 7.2), (43, 25, 5.8), (31, 24, 6.5)], "moss", -0.06, 121),
            ([(11, 24, 7.2), (6, 26, 5.6), (17, 25, 6.6)], "midori", 0.08, 127),
            ([(26, 20, 7.6), (32, 21, 6.6), (20, 21, 6.8)], "moss", 0.05, 131),
            ([(15, 14, 7.8), (9, 16, 6.2), (21, 15, 7.0)], "midori", 0.18, 137),
            ([(25, 9, 7.6), (19, 10, 6.4), (31, 11, 6.6)], "midori", 0.24, 139),
        ],
        center_x=36.0,
        center_y=18.0,
        rad_x=34.0,
        rad_y=14.0,
    )

    # 6. Foreground Thorny Bramble Mounds half-swallowing the lower-right & left flanks of the stele
    paint_clay_canopy(
        c,
        [
            # Left thorny thicket bank
            ([(11, 52, 5.8), (6, 54, 4.8), (16, 53, 5.4)], "moss", 0.08, 151),
            ([(24, 50, 6.0), (19, 52, 5.2), (29, 52, 5.2)], "midori", 0.12, 157),
            # Right thorny thicket bank encroaching across the lower-right face of the stone stele!
            ([(67, 52, 6.2), (73, 54, 4.8), (62, 53, 5.6)], "foliage", -0.08, 163),
            ([(55, 50, 6.6), (61, 51, 5.6), (50, 52, 5.8)], "moss", 0.02, 167),
            ([(46, 49, 5.2), (43, 52, 4.4), (50, 51, 4.8)], "midori", 0.10, 173),
        ],
        center_x=40.0,
        center_y=51.0,
        rad_x=34.0,
        rad_y=9.0,
    )

    # 7. Chunky 2-3px Arched Thorny Bramble Canes weaving over the thicket & across the stele
    paint_thorny_cane(
        c,
        [(7, 57, 1.5), (14, 49, 1.6), (23, 47, 1.5), (32, 52, 1.4)],
        [(13, 47, -1), (20, 45, -1), (27, 48, 1)],
        seed=181,
    )
    # Bramble cane wrapping right across the half-swallowed lower stele face
    paint_thorny_cane(
        c,
        [(37, 56, 1.5), (43, 48, 1.6), (51, 45, 1.6), (60, 49, 1.5), (67, 56, 1.4)],
        [(41, 47, -1), (47, 44, -1), (54, 44, 1), (62, 48, 1)],
        seed=191,
    )
    paint_thorny_cane(
        c,
        [(54, 57, 1.5), (63, 47, 1.6), (71, 49, 1.5), (75, 55, 1.3)],
        [(61, 45, -1), (68, 47, 1)],
        seed=197,
    )

    # Crimson grave mushrooms nestled at the left root-stele junction
    paint_blood_mushrooms(c, 31, 54)

    # 8. Grounded 2px opaque contact shadow along the entire copse footprint
    c.foot_shadow(5, 58, 24, h=2, mat="ink", t=0)
    c.foot_shadow(26, 58, 30, h=2, mat="ink", t=0)
    c.foot_shadow(53, 58, 23, h=2, mat="ink", t=0)

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / "oz-w05-grove-grave-thicket.png"
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    canvas = build_grave_thicket(ramps)
    canvas.save(out_path)
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
