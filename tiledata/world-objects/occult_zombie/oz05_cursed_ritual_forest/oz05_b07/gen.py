#!/usr/bin/env python3
"""oz05_b07 generator — occult_zombie cursed ritual forest mountain fog pine grove.

Generates ONLY `oz-w05-grove-fog-pines.png` (80x64, formClass=A, decal=False)
into `pieces/` without overwriting any pre-existing verified sprites outside target list.
"""
from __future__ import annotations

from collections import Counter
import math
from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/occult-zombie.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def paint_pine_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    lit_mat: str = "wood",
    shd_mat: str = "darkwood",
    shade_bias: float = 0.0,
    seed: int = 17,
) -> None:
    """Sculpt a chunky (>=2-5px) gnarled Korean red-pine trunk/branch/root with bark plates."""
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

    for (px, py), (dx, dy, _d) in pixels.items():
        lit = -dx * 0.72 - dy * 0.68 + shade_bias
        plate = ((h32(px // 2, py // 4, seed) % 5) - 2) * 0.10
        v = lit + plate
        on_edge = any((px + ox, py + oy) not in pixels for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if on_edge and (dx + dy > 0.22):
            c.P(px, py, shd_mat, 0 if dx + dy > 0.72 else 1)
        elif v > 0.38:
            c.P(px, py, lit_mat, 5)
        elif v > 0.10:
            c.P(px, py, lit_mat, 4)
        elif v > -0.18:
            c.P(px, py, lit_mat, 3)
        elif v > -0.46:
            c.P(px, py, shd_mat, 3)
        else:
            c.P(px, py, shd_mat, 1)


def paint_mossy_boulder_34(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    moss_side: str = "left",
    shade_shift: int = 0,
    seed: int = 31,
) -> None:
    """Sculpt an angular 3/4 mountain granite boulder with a clear 38-42% lit top plane & moss cap."""
    top_h = max(3, int(round(h * 0.40)))
    front_h = max(3, h - top_h)

    for dy in range(h):
        py = y + dy
        trim_l = 2 if dy in (0, h - 1) else (1 if dy in (1, h - 2) else 0)
        trim_r = 2 if dy in (0, h - 1) else (1 if dy in (1, 2, h - 2) else 0)
        x0 = x + trim_l
        rw = max(3, w - trim_l - trim_r)
        for i in range(rw):
            px = x0 + i
            nx = i / max(1, rw - 1)
            cl = (h32(px // 3, py // 2, seed) % 3) - 1
            if dy < top_h:
                base_t = 5 if nx < 0.55 else 4
                if dy == top_h - 1 and 0 < i < rw - 1:
                    base_t = 5
                elif dy == 0:
                    base_t = 4 if nx < 0.6 else 3
                tone = max(2, min(6, base_t + shade_shift + (1 if cl > 0 and nx < 0.35 else 0)))
                c.P(px, py, "stone", tone)
            else:
                f_dy = dy - top_h
                base_t = 3 if nx < 0.32 else (2 if nx < 0.72 else 1)
                if f_dy == 0:
                    base_t = max(1, base_t - 1)
                if f_dy >= front_h - 1 or i == rw - 1:
                    base_t = 0 if nx > 0.45 else 1
                tone = max(0, min(4, base_t + shade_shift + (0 if f_dy == 0 else cl // 2)))
                c.P(px, py, "stone", tone)

    fx = x + w // 2 + (1 if moss_side == "left" else -1)
    if front_h >= 4:
        c.R(fx, y + top_h + 1, 2, front_h - 2, "stone", 0)
        c.VL(fx - 1, y + top_h + 1, max(2, front_h - 3), "stone", min(4, 3 + shade_shift))

    mw = max(4, (w * 3) // 5)
    mx = x + 1 if moss_side == "left" else x + w - mw - 1
    c.R(mx + 1, y, max(2, mw - 2), 2, "moss", max(2, 4 + shade_shift))
    c.R(mx, y + 1, mw, max(2, top_h - 1), "moss", max(1, 3 + shade_shift))
    c.HL(mx + 1, y + 1, max(2, mw // 2), "moss", min(5, 5 + shade_shift))
    c.R(mx + 1, y + top_h - 1, max(2, mw - 2), 2, "moss", max(1, 2 + shade_shift))


def paint_pine_canopy_group(
    c: MaterialCanvas,
    lobes: list[tuple[list[tuple[float, float, float]], float, int]],
    *,
    center_x: float,
    center_y: float,
    span_gx: float,
    span_gy: float,
    palette_mode: str = "dark_pine",
) -> None:
    """Sculpt overlapping 3D clay Korean pine needle cloud-pads with open sunlit sel-out."""
    canvas_pts: dict[tuple[int, int], tuple[int, float, float, float, float, float]] = {}

    for lobe_idx, (blobs, bias, seed) in enumerate(lobes):
        bx_min = min(b[0] - b[2] for b in blobs)
        bx_max = max(b[0] + b[2] for b in blobs)
        by_min = min(b[1] - b[2] * 0.72 for b in blobs)
        by_max = max(b[1] + b[2] * 0.72 for b in blobs)
        cx_mid = (bx_min + bx_max) * 0.5
        cy_mid = (by_min + by_max) * 0.5
        sx = max(4.5, (bx_max - bx_min) * 0.5)
        sy = max(3.2, (by_max - by_min) * 0.5)

        lobe_pts: dict[tuple[int, int], tuple[float, float, float]] = {}
        for bx, by, br in blobs:
            rx, ry = br * 1.18, br * 0.76
            ri_x, ri_y = int(math.ceil(rx)) + 2, int(math.ceil(ry)) + 2
            for py in range(int(by) - ri_y, int(by) + ri_y + 1):
                for px in range(int(bx) - ri_x, int(bx) + ri_x + 1):
                    tuft = ((h32(px // 3, py // 2, seed + 13) % 5) - 2) * 0.075
                    dx = (px + 0.5 - bx) / max(1.6, rx * (1.0 + tuft))
                    dy = (py + 0.5 - by) / max(1.4, ry * (1.0 + tuft))
                    if dy > 0.25:
                        dy *= 1.12
                    d = dx * dx + dy * dy
                    if d <= 1.0:
                        prev = lobe_pts.get((px, py))
                        if prev is None or d < prev[2]:
                            lobe_pts[(px, py)] = (dx, dy, d)

        for (px, py), (ldx, ldy, _ld) in lobe_pts.items():
            canvas_pts[(px, py)] = (lobe_idx, (px + 0.5 - cx_mid) / sx, (py + 0.5 - cy_mid) / sy, ldx, ldy, bias)

    for (px, py), (lobe_idx, gx, gy, ldx, ldy, bias) in canvas_pts.items():
        seed = lobes[lobe_idx][2]
        glob_x = (px - center_x) / span_gx
        glob_y = (py - center_y) / span_gy
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, (gx * gx + gy * gy) * 0.72)))
        v = (
            (-glob_x * 0.42 - glob_y * 0.58) * 0.46
            + (-gx * 0.48 - gy * 0.76) * 0.46
            + nz * 0.24
            + (-ldx * 0.32 - ldy * 0.56) * 0.16
            + ((h32(px // 3, py // 2, seed) % 5) - 2) * 0.11
            + bias
        )
        if palette_mode == "mist_rear":
            steps = (("moss", 5), ("moss", 4), ("moss", 3), ("moss", 2), ("moss", 1), ("foliage", 1), ("foliage", 0))
            cuts = (0.68, 0.34, 0.04, -0.24, -0.52, -0.78)
        else:
            steps = (("moss", 5), ("midori", 5), ("midori", 4), ("midori", 3), ("midori", 2), ("foliage", 1), ("foliage", 0))
            cuts = (0.72, 0.40, 0.10, -0.18, -0.46, -0.72)
        idx = next((i for i, th in enumerate(cuts) if v > th), 6)
        c.P(px, py, steps[idx][0], steps[idx][1])

    for (px, py), (lobe_idx, _gx, _gy, _ldx, _ldy, _bias) in canvas_pts.items():
        up = canvas_pts.get((px, py - 1))
        up2 = canvas_pts.get((px, py - 2))
        lf = canvas_pts.get((px - 1, py))
        notch = h32(px // 3, py // 2, 109) % 4
        if up is not None and up[0] > lobe_idx:
            if px < center_x - span_gx * 0.35 and notch == 0:
                c.shift(px, py, -1)
            elif px < center_x - span_gx * 0.25:
                c.P(px, py, "midori", 1)
            else:
                c.P(px, py, "foliage", 0 if notch != 0 else 1)
        elif up2 is not None and up2[0] > lobe_idx and notch in (1, 2):
            c.P(px, py, "foliage" if px > center_x else "midori", 1)
        elif lf is not None and lf[0] > lobe_idx and px > center_x:
            c.shift(px, py, -1)

    for (px, py) in canvas_pts:
        up_out = (px, py - 1) not in canvas_pts
        dn_out = (px, py + 1) not in canvas_pts
        lf_out = (px - 1, py) not in canvas_pts
        rt_out = (px + 1, py) not in canvas_pts
        if not (up_out or dn_out or lf_out or rt_out):
            continue
        glob_x = (px - center_x) / span_gx
        glob_y = (py - center_y) / span_gy
        if dn_out:
            c.P(px, py, "foliage", 0 if glob_x > -0.35 else 1)
        elif rt_out and glob_y > -0.20:
            c.P(px, py, "foliage", 1)
        elif (up_out or lf_out) and (glob_x + glob_y < 0.20):
            cur = c.get(px, py)
            if cur is not None:
                c.P(px, py, cur[0], max(3, cur[1]))
        else:
            cur = c.get(px, py)
            if cur is not None:
                c.P(px, py, cur[0], min(cur[1], 2))


def clean_isolated_specks(c: MaterialCanvas) -> None:
    """Merge any accidental 1px single-(material,tone) orphan pixel into dominant 4-neighbor."""
    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(c.h):
            for x in range(c.w):
                cur = c.get(x, y)
                if cur is None:
                    continue
                nbrs = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                if len(nbrs) >= 3 and cur not in nbrs:
                    best = Counter(nbrs).most_common(1)[0][0]
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            c.P(x, y, mat, t)


def build_fog_pine_grove(ramps: PaletteRamps) -> MaterialCanvas:
    """Build 80x64 staggered 3/4 trio of dark mountain pines & mossy boulders with shadow pockets."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Deep forest hollow shadow pockets & shadowy back pine/fern undergrowth between the 3 trunks
    c.blob(
        [(29, 38, 8.2), (39, 35, 9.5), (50, 38, 8.5), (25, 46, 6.8), (56, 46, 6.8)],
        "foliage",
        base=0,
        s=7,
        rim=0,
    )
    # Recessed shadow-pocket cavities & dark forest floor shrubs
    c.blob([(33, 43, 6.5), (48, 44, 6.2)], "ink", base=0, s=9, rim=0)
    c.blob([(28, 48, 5.4), (36, 47, 5.0), (50, 48, 5.4), (57, 49, 4.8)], "midori", base=1, s=13, rim=0)
    # Organic low-lying mountain fog / damp slate-sage mist pillows drifting gently above the hollow floor
    c.blob([(33, 45, 4.6), (38, 46, 4.2), (28, 46, 3.6)], "moss", base=2, s=19, rim=0)
    c.blob([(51, 46, 4.4), (55, 47, 3.8)], "moss", base=2, s=23, rim=0)

    # 2. TREE B (Back-center-right tall elder mountain pine — recessed ground plane y~53)
    paint_pine_limb(c, [(43, 46, 3.2), (37, 51, 2.5), (33, 53, 1.9)], shade_bias=-0.12, seed=21)
    paint_pine_limb(c, [(47, 46, 3.2), (53, 51, 2.5), (57, 53, 1.9)], shade_bias=-0.20, seed=22)
    paint_pine_limb(
        c,
        [(45, 52, 4.8), (44, 44, 4.3), (46, 35, 3.8), (45, 26, 3.5), (43, 18, 3.1)],
        shade_bias=-0.08,
        seed=23,
    )
    paint_pine_limb(c, [(44, 27, 2.8), (36, 22, 2.3), (32, 20, 2.0)], shade_bias=-0.05, seed=24)
    paint_pine_limb(c, [(46, 25, 2.8), (52, 21, 2.2), (55, 20, 1.9)], shade_bias=-0.15, seed=25)

    c.blob([(36, 18, 5.2), (44, 17, 6.2), (52, 19, 5.0)], "foliage", base=0, s=27, rim=0)
    paint_pine_canopy_group(
        c,
        [
            ([(54, 19, 5.6), (60, 20, 4.6), (49, 20, 5.0)], -0.18, 101),
            ([(33, 18, 5.8), (27, 19, 4.6), (38, 19, 5.0)], 0.04, 103),
            ([(49, 13, 6.0), (55, 14, 4.8), (44, 14, 5.2)], -0.04, 107),
            ([(37, 11, 6.2), (31, 12, 5.0), (42, 12, 5.4)], 0.14, 109),
            ([(43, 6, 6.4), (38, 7, 5.2), (48, 7, 5.4)], 0.24, 113),
        ],
        center_x=44.0,
        center_y=13.0,
        span_gx=18.0,
        span_gy=10.0,
        palette_mode="mist_rear",
    )

    # 3. Deep foreground shadow pockets & mossy 3/4 crag boulders bridging the hollow floor
    c.R(26, 49, 8, 7, "foliage", 0)
    c.R(28, 51, 6, 6, "ink", 0)
    c.R(48, 49, 9, 7, "foliage", 0)
    c.R(50, 51, 6, 6, "ink", 0)
    paint_mossy_boulder_34(c, 33, 50, 16, 10, moss_side="left", shade_shift=0, seed=41)
    paint_mossy_boulder_34(c, 46, 54, 9, 7, moss_side="left", shade_shift=-1, seed=43)

    # 4. TREE A (Foreground-left crooked S-curved Korean mountain pine + root-gripped boulder)
    paint_mossy_boulder_34(c, 5, 50, 14, 10, moss_side="left", shade_shift=0, seed=51)

    paint_pine_limb(c, [(20, 50, 3.1), (14, 53, 2.5), (9, 57, 1.9)], seed=61)
    paint_pine_limb(c, [(23, 51, 3.2), (28, 56, 2.6), (32, 59, 1.9)], shade_bias=-0.10, seed=62)
    paint_pine_limb(
        c,
        [(22, 57, 4.8), (19, 49, 4.3), (17, 41, 3.9), (20, 33, 3.6), (22, 26, 3.2)],
        seed=63,
    )
    paint_pine_limb(c, [(21, 52, 3.1), (19, 57, 2.6), (17, 60, 2.0)], seed=64)
    paint_pine_limb(c, [(18, 34, 2.8), (11, 29, 2.3), (7, 27, 1.9)], seed=65)
    paint_pine_limb(c, [(22, 32, 2.8), (29, 28, 2.3), (33, 26, 1.8)], shade_bias=-0.08, seed=66)

    c.R(15, 39, 2, 5, "wood", 5)
    c.R(17, 46, 2, 5, "wood", 5)
    c.R(20, 42, 2, 4, "darkwood", 0)
    c.R(24, 55, 4, 3, "ink", 0)

    c.blob([(13, 26, 5.4), (21, 25, 6.2), (28, 27, 5.2)], "foliage", base=0, s=67, rim=0)
    paint_pine_canopy_group(
        c,
        [
            ([(29, 27, 5.4), (34, 28, 4.4), (24, 28, 4.8)], -0.14, 201),
            ([(11, 26, 5.8), (6, 27, 4.5), (16, 27, 5.0)], 0.08, 203),
            ([(25, 21, 5.8), (30, 22, 4.6), (20, 22, 5.0)], 0.02, 207),
            ([(14, 19, 6.0), (9, 20, 4.8), (19, 20, 5.2)], 0.18, 211),
            ([(20, 14, 6.0), (15, 15, 4.8), (25, 15, 5.0)], 0.26, 213),
        ],
        center_x=20.0,
        center_y=21.0,
        span_gx=16.5,
        span_gy=9.5,
        palette_mode="dark_pine",
    )

    # 5. TREE C (Foreground-right leaning crag pine + mossy crag boulder)
    paint_mossy_boulder_34(c, 64, 51, 13, 10, moss_side="left", shade_shift=-1, seed=71)

    paint_pine_limb(c, [(59, 51, 3.0), (54, 56, 2.4), (50, 59, 1.8)], shade_bias=-0.10, seed=81)
    paint_pine_limb(c, [(62, 51, 3.0), (67, 55, 2.4), (71, 58, 1.8)], shade_bias=-0.18, seed=82)
    paint_pine_limb(
        c,
        [(60, 58, 4.5), (62, 50, 4.0), (64, 42, 3.6), (62, 34, 3.2)],
        shade_bias=-0.08,
        seed=83,
    )
    paint_pine_limb(c, [(60, 53, 2.9), (60, 58, 2.4), (59, 60, 1.9)], shade_bias=-0.12, seed=84)
    paint_pine_limb(c, [(61, 37, 2.6), (55, 33, 2.1)], shade_bias=-0.06, seed=85)
    paint_pine_limb(c, [(64, 36, 2.6), (71, 33, 2.1)], shade_bias=-0.16, seed=86)

    c.R(60, 43, 2, 5, "wood", 4)
    c.R(63, 46, 2, 4, "darkwood", 0)
    c.R(55, 57, 4, 3, "ink", 0)

    c.blob([(56, 32, 5.0), (63, 31, 5.8), (69, 33, 5.0)], "foliage", base=0, s=87, rim=0)
    paint_pine_canopy_group(
        c,
        [
            ([(69, 33, 5.4), (74, 34, 4.3), (64, 34, 4.8)], -0.22, 301),
            ([(55, 32, 5.5), (50, 33, 4.4), (60, 33, 4.8)], 0.04, 307),
            ([(66, 27, 5.6), (71, 28, 4.5), (61, 28, 4.8)], -0.06, 311),
            ([(59, 22, 6.0), (54, 23, 4.8), (64, 23, 5.0)], 0.18, 313),
        ],
        center_x=62.5,
        center_y=28.0,
        span_gx=14.5,
        span_gy=8.5,
        palette_mode="dark_pine",
    )

    # 6. Damp forest moss cushions & exposed root knuckles
    c.R(14, 54, 3, 2, "moss", 4)
    c.R(26, 56, 4, 2, "moss", 3)
    c.R(51, 56, 4, 2, "moss", 2)
    c.R(62, 55, 3, 2, "moss", 3)

    clean_isolated_specks(c)

    # 7. Grounded 2px opaque contact shadow (`foot_shadow`) beneath boulders & spreading pine roots
    c.foot_shadow(5, 59, 29, h=2, mat="ink", t=0)
    c.foot_shadow(33, 59, 23, h=2, mat="ink", t=0)
    c.foot_shadow(49, 60, 28, h=2, mat="ink", t=0)

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    target = OUT_DIR / "oz-w05-grove-fog-pines.png"
    build_fog_pine_grove(ramps).save(target)
    print(f"Wrote {target}")


if __name__ == "__main__":
    main()
