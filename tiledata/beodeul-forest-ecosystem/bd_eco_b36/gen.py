#!/usr/bin/env python3
"""BD_ECO micro-batch bd_eco_b36 generator (OPRN v5 + Derek Yu v3.1 craft)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b36/pieces"


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-6px stepped pixel leaf/moss cluster (zero 1px noise, zero smooth circles)."""
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            elif w >= 5 and h == 2 and ((dy == 0 and dx == w - 1) or (dy == 1 and dx == 0)) and shape % 2 == 0:
                continue
            mc.P(x0 + dx, y0 + dy, mat, t)


def paint_fan_tuft(mc: MaterialCanvas, cx: int, cy: int, mat: str, t: int, flip: bool = False) -> None:
    """Paint a stepped 5x4 ginkgo fan-leaf cluster with notched fan margin."""
    rows = [(-2, -1, 1, 2), (-2, -1, 0, 1, 2), (-1, 0, 1), (0, 1) if not flip else (-1, 0)]
    for dy, xs in enumerate(rows):
        for ox in xs:
            mc.P(cx + (-ox if flip else ox), cy - 2 + dy, mat, t if dy < 3 else max(1, t - 1))


def paint_serrated_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, mat: str, t: int, dir_x: int = -1) -> None:
    """Paint a crisp serrated 3-5px maple leaf-shelf point jutting outward."""
    half = w // 2
    for dy in range(3):
        shift = dir_x * (1 - dy) if dy < 2 else 0
        span = w if dy == 1 else max(2, w - 1)
        for dx in range(span):
            mc.P(cx - half + shift + dx, cy - 1 + dy, mat, t if dy < 2 else max(1, t - 1))


def draw_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    mat: str = "oak_bark",
    max_tone: int = 4,
    lit_bias: int = 0,
    dark_right: bool = True,
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk, bough, or root flare."""
    hi = min(mc.ramp_len(mat) - 1, max_tone)
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.6), 2)
        for s in range(steps + 1):
            u = s / steps
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.65)), int(math.ceil(cy + rad * 0.65))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    nx = (px - cx) / max(0.9, rad)
                    ny = (py - cy) / max(0.75, rad * 0.7)
                    if nx * nx + ny * ny > 1.05:
                        continue
                    rel = (px - ix0) / span
                    plate = ((py // 4) + (px // 2)) % 3
                    if rel < 0.26:
                        tone = hi + lit_bias
                    elif rel < 0.56:
                        tone = (hi if (plate == 0 and rel < 0.40) else hi - 1) + lit_bias
                    elif rel < 0.80:
                        tone = max(1, hi - 2) + min(0, lit_bias)
                    else:
                        tone = 0 if dark_right else 1
                    mc.P(px, py, mat, max(0, min(hi, tone)))


def sculpt_canopy_lobe(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    mat: str,
    seed: int,
    tone_shift: int = 0,
    crevice_top: bool = False,
    sun_crown: bool = True,
    serrated: bool = False,
    outer_bottom: bool = True,
) -> set[tuple[int, int]]:
    """Sculpt a jagged stepped Keyaki/Maple/Ginkgo 3/4 foliage lobe (zero radial blob/ellipse domes)."""
    hi = mc.ramp_len(mat) - 1
    blocks = [
        (0, 0, rx * 2 - 4, ry * 2 - 4),
        (-rx // 2 + 1, -ry // 2 + 2, rx, ry - 1),
        (rx // 2 - 1, -ry // 2 + 2, rx - 1, ry - 1),
        (-rx // 2 + 1, ry // 2 - 1, rx - 1, ry - 1),
        (rx // 2 - 1, ry // 2 - 1, rx - 1, ry - 1),
        (-rx + 2, -1, 5, max(3, ry - 1)),
        (rx - 2, 1, 5, max(3, ry - 1)),
        (-3, -ry + 1, max(4, rx - 2), 4),
        (3, -ry + 2, max(4, rx - 3), 3),
        (-rx // 3 - 1, ry - 1, 5, 3),
        (rx // 3 + 1, ry - 2, 5, 3),
    ]
    if serrated:
        blocks.extend([
            (-rx + 1, 1, 4, 3),
            (rx - 1, 0, 4, 3),
            (-rx // 2 - 2, -ry + 2, 5, 3),
            (rx // 2 + 1, ry - 1, 5, 3),
        ])

    lobe_pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 5) % 3) - 1 if idx >= 1 else 0
        jy = ((seed + idx * 3) % 2) if idx >= 7 else 0
        w_c, h_c = max(3, bw), max(3, bh)
        bx, by = cx + ox + jx - w_c // 2, cy + oy + jy - h_c // 2
        for dy in range(h_c):
            for dx in range(w_c):
                if (dy in (0, h_c - 1)) and (dx in (0, w_c - 1)):
                    continue
                if w_c >= 7 and (dy in (0, h_c - 1)) and (dx in (1, w_c - 2)):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < mc.w - 1 and 1 <= py < mc.h - 2:
                    lobe_pts.add((px, py))

    if not lobe_pts:
        return lobe_pts

    if crevice_top:
        for (px, py) in lobe_pts:
            if (px, py - 1) not in lobe_pts and mc.on(px, py - 1):
                g = mc.get(px, py - 1)
                if g and g[0] not in ("oak_bark", "red_cedar"):
                    mc.P(px, py - 1, g[0], max(1, g[1] - (1 if g[1] >= hi - 1 else 2)))
            if (px - 1, py) not in lobe_pts and mc.on(px - 1, py) and py > cy - 1:
                g = mc.get(px - 1, py)
                if g and g[0] not in ("oak_bark", "red_cedar"):
                    mc.P(px - 1, py, g[0], max(1, g[1] - 1))

    for (px, py) in lobe_pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        jag = (((px + seed) // 3) * 2 + (py // 3)) % 3
        score = -0.58 * nx - 0.80 * ny + (jag - 1) * 0.18
        if hi >= 6:
            t = (6 if sun_crown else 5) if score > 0.58 else (5 if sun_crown else 4) if score > 0.24 else 4 if score > -0.08 else 3 if score > -0.38 else 2 if score > -0.66 else 1
        else:
            t = (5 if sun_crown else 4) if score > 0.55 else 4 if score > 0.16 else 3 if score > -0.22 else 2 if score > -0.58 else 1

        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 17, scale=3, amt=0.25)
        tone = max(1, min(hi, ct))

        is_bot = (px, py + 1) not in lobe_pts
        is_rt = (px + 1, py) not in lobe_pts
        is_top = (px, py - 1) not in lobe_pts
        is_lf = (px - 1, py) not in lobe_pts
        if (is_bot and ny > 0.30) or (is_rt and nx > 0.38 and ny > -0.05):
            if outer_bottom and (ny > 0.64 or (nx > 0.64 and ny > 0.26)):
                tone = 0
            else:
                tone = min(tone, 1 if outer_bottom else 2)
        elif (is_top or is_lf) and nx <= 0.22 and ny <= 0.22:
            tone = max(tone, (hi - 1) if sun_crown else (hi - 2))
        mc.P(px, py, mat, tone)

    top_hi = min(hi, hi + tone_shift) if sun_crown else max(2, hi - 1 + tone_shift)
    mid_hi = max(2, min(hi, hi - 1 + tone_shift))
    mid_core = max(2, min(hi - 1, hi - 2 + tone_shift))
    low_sh = max(1, min(hi - 2, 2 + tone_shift))
    for idx, (ox, oy, tw, th, tt) in enumerate([
        (-rx // 2 + 2, -ry // 2 + 1, 5, 3, top_hi),
        (-1, -ry // 2, 5, 3, top_hi),
        (-rx // 2 + 1, 0, 5, 3, mid_hi),
        (2, -1, 5, 3, mid_hi),
        (-2, 2, 5, 3, mid_core),
        (rx // 2 - 1, 2, 4, 3, low_sh),
    ]):
        tx, ty = cx + ox, cy + oy
        if (tx, ty) in lobe_pts:
            paint_tuft(mc, tx, ty, tw, th, mat, tt, shape=seed + idx)
            if 2 <= tt <= hi - 1 and (tx + 1, ty + 2) in lobe_pts:
                paint_tuft(mc, tx + 1, ty + 2, 4, 2, mat, max(1, tt - 1), shape=idx)
    return lobe_pts


def paint_fallen_leaf_pad(mc: MaterialCanvas, cx: int, cy: int, w: int, mat: str, t_top: int, t_rim: int) -> None:
    """Paint a flat 2:1 foreshortened horizontal fallen-leaf mat on ground (1px dark front rim)."""
    x0 = cx - w // 2
    mc.HL(x0 + 1, cy, max(2, w - 2), mat, t_top)
    mc.HL(x0, cy + 1, w, mat, max(1, t_top - 1))
    mc.HL(x0 + 1, cy + 2, max(2, w - 2), mat, t_rim)


def polish_canvas(mc: MaterialCanvas, max_y: int) -> None:
    """Close accidental 1-2px interior canopy pinholes and remove 1px isolated speckles."""
    for _ in range(3):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(mc.h - 1, max_y)):
            for x in range(1, mc.w - 1):
                if mc.on(x, y):
                    continue
                valid = [mc.get(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                valid = [g for g in valid if g is not None]
                if len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            mc.P(x, y, mat, t)

    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None:
                    continue
                nbs = [mc.get(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                valid = [g for g in nbs if g is not None]
                if cur not in valid and len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            mc.P(x, y, mat, t)


def build_ginkgo_tall(ramps: PaletteRamps) -> MaterialCanvas:
    """48x64 lush 3/4 golden-yellow ginkgo tree with stepped fan-leaf tiers & golden root leaf ring."""
    mc = MaterialCanvas(48, 64, ramps)

    # 1. Back arc of flat 2:1 foreshortened golden fallen-leaf ring behind flared roots
    for lx, ly, lw, tt, tr in ((14, 55, 6, 4, 2), (19, 54, 7, 3, 1), (28, 54, 7, 3, 1), (34, 55, 6, 2, 1)):
        paint_fallen_leaf_pad(mc, lx, ly, lw, "ginkgo_gold", tt, tr)

    # 2. Shaded back canopy lobes
    sculpt_canopy_lobe(mc, 31, 33, 9, 6, mat="ginkgo_gold", seed=7, tone_shift=-1, sun_crown=False)
    sculpt_canopy_lobe(mc, 17, 33, 9, 6, mat="ginkgo_gold", seed=11, tone_shift=-1, sun_crown=False)

    # 3. Upright grooved 3/4 ginkgo trunk, flared root buttresses & ascending boughs
    draw_limb(mc, [(26, 54, 2.4), (31, 57, 1.8), (35, 58, 1.3)], mat="oak_bark", max_tone=4, lit_bias=-1)
    draw_limb(mc, [(24, 57, 3.8), (24, 49, 3.3), (23, 40, 2.9), (23, 30, 2.4), (23, 21, 2.0)], mat="oak_bark", max_tone=4)
    draw_limb(mc, [(22, 54, 2.6), (17, 57, 1.9), (13, 58, 1.3)], mat="oak_bark", max_tone=4)
    draw_limb(mc, [(24, 55, 2.3), (25, 59, 1.7)], mat="oak_bark", max_tone=4, lit_bias=-1)
    draw_limb(mc, [(22, 39, 2.2), (15, 33, 1.7)], mat="oak_bark", max_tone=4)
    draw_limb(mc, [(24, 37, 2.1), (32, 31, 1.6)], mat="oak_bark", max_tone=4, lit_bias=-1)
    mc.R(24, 46, 2, 4, "oak_bark", 1)

    # 4. Interlocking foreground arc of flat 2:1 golden fallen-leaf ring around flared roots
    for lx, ly, lw, tt, tr in (
        (11, 57, 6, 5, 2),
        (16, 58, 7, 5, 2),
        (21, 59, 6, 4, 2),
        (27, 59, 6, 4, 1),
        (32, 58, 7, 3, 1),
        (37, 57, 5, 3, 1),
    ):
        paint_fallen_leaf_pad(mc, lx, ly, lw, "ginkgo_gold", tt, tr)

    # 5. Staggered ascending spire of bold golden ginkgo fan-leaf tiers
    sculpt_canopy_lobe(mc, 35, 35, 8, 6, mat="ginkgo_gold", seed=17, tone_shift=-1, crevice_top=True, sun_crown=False)
    sculpt_canopy_lobe(mc, 12, 35, 8, 6, mat="ginkgo_gold", seed=23, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 23, 37, 8, 5, mat="ginkgo_gold", seed=29, tone_shift=0, crevice_top=True, sun_crown=True)

    sculpt_canopy_lobe(mc, 33, 25, 9, 6, mat="ginkgo_gold", seed=37, tone_shift=-1, crevice_top=True, sun_crown=False, outer_bottom=False)
    sculpt_canopy_lobe(mc, 14, 25, 9, 6, mat="ginkgo_gold", seed=41, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 23, 27, 9, 6, mat="ginkgo_gold", seed=47, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False)

    sculpt_canopy_lobe(mc, 30, 16, 8, 6, mat="ginkgo_gold", seed=53, tone_shift=0, crevice_top=True, sun_crown=False, outer_bottom=False)
    sculpt_canopy_lobe(mc, 17, 15, 8, 6, mat="ginkgo_gold", seed=59, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 23, 9, 8, 6, mat="ginkgo_gold", seed=67, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False)

    for fx, fy, ft, flp in (
        (21, 5, 5, False), (13, 12, 5, False), (9, 23, 5, False), (19, 13, 5, True),
        (7, 33, 4, False), (20, 24, 4, False), (28, 13, 4, True), (38, 24, 3, True), (39, 34, 2, True),
    ):
        paint_fan_tuft(mc, fx, fy, "ginkgo_gold", ft, flip=flp)
    mc.R(23, 31, 2, 2, "oak_bark", 2)
    mc.R(24, 32, 2, 2, "oak_bark", 0)

    polish_canvas(mc, max_y=48)
    mc.foot_shadow(13, 60, 23, h=2, mat="oak_bark", t=0)
    return mc


def build_maple_crimson(ramps: PaletteRamps) -> MaterialCanvas:
    """48x64 sculpted 3/4 scarlet-crimson mountain maple with tiered serrated shelves & gnarled trunk."""
    mc = MaterialCanvas(48, 64, ramps)

    sculpt_canopy_lobe(mc, 28, 24, 9, 5, mat="maple_crimson", seed=13, tone_shift=-1, sun_crown=False, serrated=True)

    # Dark gnarled S-curved mountain maple trunk & tiered boughs
    draw_limb(mc, [(25, 55, 2.3), (30, 58, 1.8), (34, 59, 1.3)], mat="red_cedar", max_tone=4, lit_bias=-1)
    draw_limb(
        mc,
        [(23, 58, 3.6), (21, 51, 3.1), (23, 43, 2.7), (26, 35, 2.4), (24, 25, 2.0), (25, 13, 1.6)],
        mat="red_cedar",
        max_tone=4,
    )
    draw_limb(mc, [(21, 55, 2.5), (16, 58, 1.8), (12, 59, 1.3)], mat="red_cedar", max_tone=4)
    draw_limb(mc, [(23, 56, 2.2), (24, 60, 1.6)], mat="red_cedar", max_tone=4, lit_bias=-1)
    draw_limb(mc, [(22, 44, 2.2), (15, 39, 1.8), (10, 36, 1.4)], mat="red_cedar", max_tone=4)
    draw_limb(mc, [(26, 36, 2.1), (33, 32, 1.7), (38, 30, 1.4)], mat="red_cedar", max_tone=4, lit_bias=-1)
    draw_limb(mc, [(24, 27, 1.9), (16, 21, 1.5)], mat="red_cedar", max_tone=4)
    mc.R(22, 48, 2, 3, "red_cedar", 0)

    paint_tuft(mc, 18, 57, 5, 2, "moss_olive", 3, shape=1)
    paint_fallen_leaf_pad(mc, 13, 58, 5, "maple_crimson", 5, 2)
    paint_fallen_leaf_pad(mc, 32, 58, 5, "maple_crimson", 4, 1)

    # Five tiered serrated red-orange / scarlet-crimson mountain-maple shelves
    sculpt_canopy_lobe(mc, 36, 32, 9, 5, mat="maple_crimson", seed=21, tone_shift=-1, crevice_top=True, sun_crown=False, serrated=True)
    sculpt_canopy_lobe(mc, 12, 36, 9, 5, mat="maple_crimson", seed=27, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True)
    sculpt_canopy_lobe(mc, 34, 21, 9, 5, mat="maple_crimson", seed=33, tone_shift=-1, crevice_top=True, sun_crown=False, serrated=True)
    sculpt_canopy_lobe(mc, 17, 24, 10, 5, mat="maple_crimson", seed=39, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True)
    sculpt_canopy_lobe(mc, 16, 15, 9, 5, mat="maple_crimson", seed=45, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 26, 10, 10, 5, mat="maple_crimson", seed=51, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True, outer_bottom=False)

    for sx, sy, st, dx in (
        (22, 6, 6, -1), (13, 12, 6, -1), (9, 22, 6, -1), (18, 13, 5, -1),
        (6, 34, 5, -1), (15, 23, 5, 1), (30, 8, 5, 1), (40, 19, 3, 1), (41, 30, 2, 1),
    ):
        paint_serrated_tuft(mc, sx, sy, 5, "maple_crimson", st, dir_x=dx)

    mc.R(24, 29, 2, 3, "red_cedar", 2)
    mc.R(25, 29, 2, 3, "red_cedar", 0)

    polish_canvas(mc, max_y=45)
    mc.foot_shadow(14, 60, 20, h=2, mat="maple_crimson", t=0)
    return mc


def build_maple_sunset(ramps: PaletteRamps) -> MaterialCanvas:
    """48x48 asymmetric 3/4 autumn maple blending fiery amber-orange upper crowns into deep crimson lower boughs."""
    mc = MaterialCanvas(48, 48, ramps)

    # Back interior transition core so zero interior pinholes occur between upper & lower shelves
    sculpt_canopy_lobe(mc, 23, 20, 10, 6, mat="maple_crimson", seed=11, tone_shift=-1, sun_crown=False)
    sculpt_canopy_lobe(mc, 25, 28, 9, 5, mat="maple_crimson", seed=15, tone_shift=-1, sun_crown=False, serrated=True)

    # Asymmetric leaning gnarled trunk
    draw_limb(mc, [(28, 40, 2.1), (33, 43, 1.6), (36, 44, 1.2)], mat="red_cedar", max_tone=4, lit_bias=-1)
    draw_limb(mc, [(26, 43, 3.4), (25, 37, 2.9), (22, 30, 2.5), (19, 22, 2.0)], mat="red_cedar", max_tone=4)
    draw_limb(mc, [(24, 41, 2.3), (19, 44, 1.7), (15, 44, 1.3)], mat="red_cedar", max_tone=4)
    draw_limb(mc, [(26, 42, 2.0), (27, 45, 1.5)], mat="red_cedar", max_tone=4, lit_bias=-1)
    draw_limb(mc, [(25, 34, 2.1), (33, 30, 1.7), (38, 28, 1.3)], mat="red_cedar", max_tone=4, lit_bias=-1)

    paint_fallen_leaf_pad(mc, 16, 43, 5, "autumn_amber", 4, 2)
    paint_fallen_leaf_pad(mc, 33, 43, 5, "maple_crimson", 4, 1)

    # Deep crimson sweeping lower boughs
    sculpt_canopy_lobe(mc, 36, 28, 9, 5, mat="maple_crimson", seed=25, tone_shift=-1, crevice_top=True, sun_crown=False, serrated=True)
    sculpt_canopy_lobe(mc, 12, 28, 8, 5, mat="maple_crimson", seed=31, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True)
    sculpt_canopy_lobe(mc, 25, 27, 9, 5, mat="maple_crimson", seed=35, tone_shift=0, crevice_top=True, sun_crown=False, serrated=True)

    # Mid sunset transition (crimson right bough + fiery amber-orange left shoulder)
    sculpt_canopy_lobe(mc, 33, 19, 9, 5, mat="maple_crimson", seed=41, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 14, 19, 9, 6, mat="autumn_amber", seed=47, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True, outer_bottom=False)

    # Asymmetric fiery amber-orange upper-left crowns
    sculpt_canopy_lobe(mc, 26, 13, 9, 5, mat="autumn_amber", seed=53, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 18, 9, 9, 5, mat="autumn_amber", seed=59, tone_shift=0, crevice_top=True, sun_crown=True, serrated=True, outer_bottom=False)

    # Stepped sunset transition tufts weaving amber into scarlet-crimson
    for tx, ty, tw, th, tm, tt in (
        (22, 18, 6, 3, "autumn_amber", 3), (28, 17, 5, 3, "autumn_amber", 4),
        (16, 23, 6, 3, "maple_crimson", 5), (22, 22, 6, 3, "maple_crimson", 5), (31, 22, 5, 3, "maple_crimson", 4),
    ):
        paint_tuft(mc, tx, ty, tw, th, tm, tt, shape=tx + ty)

    for sx, sy, mat_s, st, dx in (
        (14, 6, "ginkgo_gold", 5, -1), (20, 6, "autumn_amber", 5, -1), (7, 17, "autumn_amber", 5, -1),
        (15, 15, "autumn_amber", 5, -1), (27, 9, "autumn_amber", 4, 1), (42, 27, "maple_crimson", 2, 1),
    ):
        paint_serrated_tuft(mc, sx, sy, 5, mat_s, st, dir_x=dx)

    mc.R(22, 29, 2, 2, "red_cedar", 2)
    mc.R(23, 30, 2, 2, "red_cedar", 0)

    polish_canvas(mc, max_y=37)
    mc.foot_shadow(16, 44, 20, h=2, mat="maple_crimson", t=0)
    return mc


def build_oak_russet(ramps: PaletteRamps) -> MaterialCanvas:
    """64x64 broad 3/4 autumn russet-amber ancient oak with heavy gnarled branches & bronze-ochre clusters."""
    mc = MaterialCanvas(64, 64, ramps)

    # 1. Deep shaded interior russet back-canopy lobes
    sculpt_canopy_lobe(mc, 24, 27, 11, 7, mat="autumn_amber", seed=9, tone_shift=-1, sun_crown=False)
    sculpt_canopy_lobe(mc, 40, 27, 11, 7, mat="autumn_amber", seed=14, tone_shift=-1, crevice_top=True, sun_crown=False)

    # 2. Massive gnarled 3/4 ancient oak trunk, splayed root buttresses & 3 heavy spreading boughs
    draw_limb(mc, [(35, 53, 3.0), (41, 56, 2.4), (46, 58, 1.6)], mat="oak_bark", max_tone=4, lit_bias=-1)
    draw_limb(mc, [(31, 57, 5.6), (31, 49, 4.9), (30, 41, 4.5), (31, 33, 3.8)], mat="oak_bark", max_tone=4)
    draw_limb(mc, [(28, 54, 3.5), (22, 58, 2.6), (16, 59, 1.7)], mat="oak_bark", max_tone=4)
    draw_limb(mc, [(30, 56, 2.8), (27, 60, 2.0)], mat="oak_bark", max_tone=4)
    draw_limb(mc, [(33, 55, 2.9), (36, 59, 2.2), (39, 60, 1.6)], mat="oak_bark", max_tone=4, lit_bias=-1)
    draw_limb(mc, [(28, 41, 3.5), (20, 34, 2.9), (13, 29, 2.2)], mat="oak_bark", max_tone=4)
    draw_limb(mc, [(31, 38, 3.2), (30, 27, 2.6), (29, 19, 2.0)], mat="oak_bark", max_tone=4)
    draw_limb(mc, [(33, 41, 3.4), (42, 35, 2.8), (50, 30, 2.2)], mat="oak_bark", max_tone=4, lit_bias=-1)

    mc.R(30, 45, 3, 4, "oak_bark", 0)
    mc.R(28, 44, 2, 4, "oak_bark", 3)
    mc.R(31, 38, 3, 2, "oak_bark", 0)
    paint_tuft(mc, 22, 56, 6, 3, "moss_olive", 3, shape=1)
    paint_tuft(mc, 21, 55, 4, 2, "moss_olive", 4, shape=2)
    paint_fallen_leaf_pad(mc, 17, 58, 6, "autumn_amber", 4, 1)
    paint_fallen_leaf_pad(mc, 42, 58, 6, "ginkgo_gold", 3, 1)

    # 3. Broad spreading 9-lobe 3/4 russet-amber & bronze-ochre ancient oak canopy (jagged organic overlap)
    sculpt_canopy_lobe(mc, 50, 28, 9, 7, mat="autumn_amber", seed=19, tone_shift=-1, crevice_top=True, sun_crown=False)
    sculpt_canopy_lobe(mc, 38, 29, 10, 6, mat="autumn_amber", seed=25, tone_shift=-1, crevice_top=True, sun_crown=False)
    sculpt_canopy_lobe(mc, 15, 29, 10, 6, mat="autumn_amber", seed=31, tone_shift=-1, crevice_top=True, sun_crown=False)
    sculpt_canopy_lobe(mc, 26, 28, 9, 6, mat="autumn_amber", seed=34, tone_shift=0, crevice_top=True, sun_crown=False)

    sculpt_canopy_lobe(mc, 46, 19, 10, 7, mat="autumn_amber", seed=37, tone_shift=0, crevice_top=True, sun_crown=False, outer_bottom=False)
    sculpt_canopy_lobe(mc, 12, 20, 9, 7, mat="autumn_amber", seed=49, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 37, 13, 10, 7, mat="autumn_amber", seed=43, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 24, 11, 12, 7, mat="autumn_amber", seed=55, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False)
    sculpt_canopy_lobe(mc, 25, 20, 11, 7, mat="autumn_amber", seed=61, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False)

    # Integrated warm bronze-ochre & sunlit russet-amber stepped Keyaki leaf-tuft shelves
    for idx, (tx, ty, tw, th, tm, tt) in enumerate([
        (19, 7, 6, 3, "autumn_amber", 5), (25, 7, 6, 3, "autumn_amber", 5),
        (9, 16, 6, 3, "autumn_amber", 5), (16, 13, 6, 3, "ginkgo_gold", 3),
        (21, 16, 6, 3, "autumn_amber", 4), (33, 9, 6, 3, "autumn_amber", 4),
        (35, 14, 6, 3, "oak_bark", 4), (43, 16, 5, 3, "autumn_amber", 3),
        (17, 23, 6, 3, "oak_bark", 4), (28, 22, 6, 3, "autumn_amber", 3),
        (12, 27, 5, 3, "autumn_amber", 3), (39, 24, 5, 3, "terracotta", 4),
    ]):
        paint_tuft(mc, tx, ty, tw, th, tm, tt, shape=idx + 3)

    # Peek-through heavy gnarled oak bough glimpses inside deep canopy pockets
    mc.R(20, 28, 3, 2, "oak_bark", 2)
    mc.R(21, 29, 3, 2, "oak_bark", 0)
    mc.R(41, 27, 3, 2, "oak_bark", 1)
    mc.R(42, 28, 3, 2, "oak_bark", 0)

    polish_canvas(mc, max_y=44)
    mc.foot_shadow(16, 59, 30, h=2, mat="oak_bark", t=0)
    mc.foot_shadow(23, 60, 18, h=2, mat="oak_bark", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder in (
        ("bd-eco-tree-ginkgo-tall", build_ginkgo_tall),
        ("bd-eco-tree-maple-crimson", build_maple_crimson),
        ("bd-eco-tree-maple-sunset", build_maple_sunset),
        ("bd-eco-tree-oak-russet", build_oak_russet),
    ):
        out_path = OUT_DIR / f"{sprite_id}.png"
        builder(ramps).save(out_path)
        print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
