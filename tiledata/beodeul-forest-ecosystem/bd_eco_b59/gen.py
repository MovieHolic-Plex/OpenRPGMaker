#!/usr/bin/env python3
"""BD_ECO micro-batch bd_eco_b59 generator (OPRN v5 + Derek Yu v3.1 craft).

Target:
  - bd-eco-elder-glow-sanctuary (80x96 px = 5x6 tiles, formClass=A, decal=False):
    Ancient 3/4 hollow patriarch tree cradling glowing cyan-teal moonlight
    mushrooms and crystal spring water inside its root cave.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b59/pieces"


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-6px stepped pixel leaf/moss cluster (zero 1px speckles, zero smooth circles)."""
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            mc.P(x0 + dx, y0 + dy, mat, t)


def draw_bark_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    mat: str = "oak_bark",
    lit_bias: int = 0,
    dark_right: bool = True,
    inner_glow_side: str | None = None,
) -> None:
    """Sculpt a chunky 3/4 45-deg top-left lit cylindrical trunk/bough/root segment."""
    max_t = mc.ramp_len(mat) - 1
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.5), 2)
        for s in range(steps + 1):
            u = s / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            rad = r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.62)), int(math.ceil(cy + rad * 0.62))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    nx = (px - cx) / max(1.0, rad)
                    ny = (py - cy) / max(0.8, rad * 0.68)
                    if nx * nx + ny * ny > 1.05:
                        continue
                    rel = (px - ix0) / span
                    plate = ((py // 5) + (px // 2)) % 3
                    if rel < 0.24:
                        tone = (4 if plate != 2 else 3) + lit_bias
                    elif rel < 0.54:
                        tone = (3 if plate != 1 else 2) + lit_bias
                    elif rel < 0.78:
                        tone = (2 if plate == 0 else 1) + min(0, lit_bias)
                    elif rel < 0.90:
                        tone = 1 + min(0, lit_bias)
                    else:
                        tone = 0 if dark_right else 1

                    if inner_glow_side == "right" and rel > 0.80 and 57 <= py <= 80:
                        mc.P(px, py, "pine_teal", 2 if rel > 0.90 else 1)
                        continue
                    if inner_glow_side == "left" and rel < 0.22 and 57 <= py <= 80:
                        mc.P(px, py, "pine_teal", 3 if rel < 0.12 else 2)
                        continue
                    mc.P(px, py, mat, max(0, min(max_t, tone)))


def sculpt_canopy_lobe(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    mat: str = "oak_foliage",
    seed: int,
    tone_shift: int = 0,
    crevice_top: bool = False,
    sun_crown: bool = True,
) -> None:
    """Sculpt a 3D stepped Keyaki/Oak foliage lobe from jagged 2-5px leaf-tuft shelves."""
    max_t = mc.ramp_len(mat) - 1
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 4),
        (-2, 0, rx * 2 - 4, ry * 2 - 2),
        (-rx // 2 + 1, -ry // 2 + 2, rx, ry),
        (rx // 2 - 1, -ry // 2 + 2, rx - 1, ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, ry - 1),
        (rx // 2 - 1, ry // 2 - 1, rx, ry - 1),
        (-rx + 3, -1, 6, ry - 1),
        (rx - 3, 1, 6, ry - 1),
        (-1, -ry + 1, max(6, rx - 2), 4),
        (1, ry - 2, max(6, rx - 1), 4),
        (-3, -ry, max(5, rx // 2 + 1), 3),
    ]
    lobe_pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 5) % 3) - 1 if idx >= 2 else 0
        bx, by = cx + ox + jx - bw // 2, cy + oy - bh // 2
        for dy in range(max(3, bh)):
            for dx in range(max(4, bw)):
                if (dy == 0 or dy == bh - 1) and (dx == 0 or dx == bw - 1):
                    continue
                if bw >= 7 and (dy == 0 or dy == bh - 1) and (dx == 1 or dx == bw - 2):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < mc.w - 1 and 1 <= py < mc.h - 1:
                    lobe_pts.add((px, py))
    if not lobe_pts:
        return

    if crevice_top:
        for px, py in lobe_pts:
            if (px, py - 1) not in lobe_pts and mc.on(px, py - 1):
                g = mc.get(px, py - 1)
                if g and g[0] == mat:
                    mc.P(px, py - 1, mat, max(1, g[1] - (1 if g[1] >= 4 else 2)))
            if (px - 1, py) not in lobe_pts and mc.on(px - 1, py) and py > cy - 1:
                g = mc.get(px - 1, py)
                if g and g[0] == mat:
                    mc.P(px - 1, py, mat, max(1, g[1] - 1))

    for px, py in lobe_pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        shelf = ((((px + seed) // 3) * 2 + (py // 3)) % 3 - 1) * 0.16
        score = -0.58 * nx - 0.80 * ny + shelf
        if score > 0.54:
            t = max_t if sun_crown else max_t - 1
        elif score > 0.15:
            t = max_t - 1
        elif score > -0.22:
            t = max_t - 2
        elif score > -0.58:
            t = max(1, max_t - 3)
        else:
            t = 1
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 17, scale=3, amt=0.25)
        tone = max(1, min(max_t, ct))

        is_bot, is_rt = (px, py + 1) not in lobe_pts, (px + 1, py) not in lobe_pts
        is_top, is_lf = (px, py - 1) not in lobe_pts, (px - 1, py) not in lobe_pts
        if (is_bot and ny > 0.28) or (is_rt and nx > 0.36 and ny > -0.05):
            tone = 0 if (ny > 0.60 or (nx > 0.60 and ny > 0.22)) else min(tone, 1)
        elif (is_top or is_lf) and nx <= 0.22 and ny <= 0.22:
            tone = max(tone, max_t - 1 if sun_crown else max_t - 2)
        mc.P(px, py, mat, tone)

    tuft_specs = [
        (-rx // 2 + 2, -ry // 2 + 1, 6, 3, min(max_t, max_t + tone_shift)),
        (-1, -ry // 2, 6, 3, min(max_t, max_t + tone_shift)),
        (-rx // 2, 0, 6, 3, max(3, min(max_t, max_t - 1 + tone_shift))),
        (2, -2, 6, 3, max(3, min(max_t, max_t - 1 + tone_shift))),
        (-3, 3, 6, 3, max(2, min(max_t - 1, max_t - 2 + tone_shift))),
        (rx // 2 - 1, 2, 5, 3, max(1, min(3, 2 + tone_shift))),
        (1, ry // 2 + 1, 6, 3, max(1, min(2, 1 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tuft_specs):
        tx, ty = cx + ox, cy + oy
        if (tx, ty) in lobe_pts:
            paint_tuft(mc, tx, ty, tw, th, mat, tt, shape=seed + idx)
            if 2 <= tt <= max_t - 1 and (tx + 1, ty + 2) in lobe_pts:
                paint_tuft(mc, tx + 1, ty + 2, 4, 2, mat, max(1, tt - 1), shape=idx)


def draw_slate_stone_34(
    mc: MaterialCanvas, x: int, y: int, w: int, top_h: int, front_h: int, *, lit_top: int = 4, moss_cap: bool = False
) -> None:
    """Sculpt a 3/4 mossy threshold boulder with 35-45% visible top plane & darker front face."""
    for dy in range(top_h):
        inset = 1 if (dy == 0 or dy == top_h - 1) and w >= 5 else 0
        for dx in range(inset, w - inset):
            t = lit_top if (dx < w * 0.55 and dy < top_h - 1) else max(2, lit_top - 1)
            if dy == top_h - 1 and dx < w - inset - 1:
                t = min(5, lit_top)
            mc.P(x + dx, y + dy, "slate_stone", t)
    for dy in range(front_h):
        inset = 1 if (dy == front_h - 1 and w >= 5) else 0
        for dx in range(inset, w - inset):
            ft = 2 if dx < w * 0.35 and dy == 0 else (1 if dx < w * 0.72 else 0)
            mc.P(x + dx, y + top_h + dy, "slate_stone", ft)
    if moss_cap and w >= 5:
        paint_tuft(mc, x + w // 2 - 1, y + 1, max(3, w // 2), 2, "moss_olive", 3, shape=x)


def draw_glow_mushroom(
    mc: MaterialCanvas, cx: int, cy: int, cap_w: int, cap_h: int, stalk_h: int, *, lean: int = 0, bright: bool = True
) -> None:
    """Sculpt a stepped 3/4 glowing cyan-teal moonlight mushroom (zero smooth ellipse domes!)."""
    stalk_w = 3 if cap_w >= 9 else 2
    for sy in range(stalk_h):
        v = sy / max(1.0, float(stalk_h - 1))
        sx = cx + int(round(lean * (v ** 1.3))) - stalk_w // 2
        py = cy + cap_h - 1 + sy
        for dx in range(stalk_w):
            if dx == 0:
                mc.P(sx + dx, py, "birch_cream", 6 if sy < stalk_h - 1 else 5)
            elif dx == 1 and stalk_w == 3:
                mc.P(sx + dx, py, "glow_cyan", 4 if sy < stalk_h // 2 else 3)
            else:
                mc.P(sx + dx, py, "glow_cyan", 2 if sy < stalk_h - 1 else 1)

    x0 = cx - cap_w // 2
    for dy in range(cap_h):
        inset = max(2, cap_w // 4) if dy == 0 else (1 if dy in (1, cap_h - 1) else 0)
        for dx in range(inset, cap_w - inset):
            px, py = x0 + dx, cy + dy
            rel_x = dx / max(1.0, float(cap_w - 1))
            if dy == cap_h - 1:
                mc.P(px, py, "glow_cyan", 2 if rel_x < 0.45 else 1)
            elif dy == 0:
                mc.P(px, py, "glow_cyan", 5 if (bright and rel_x < 0.68) else 4)
            elif dy == 1:
                mc.P(px, py, "glow_cyan", 5 if (bright and rel_x < 0.44) else (4 if rel_x < 0.78 else 3))
            else:
                mc.P(px, py, "glow_cyan", 4 if rel_x < 0.34 else (3 if rel_x < 0.74 else 2))

    if cap_w >= 8:
        mc.R(cx - cap_w // 4, cy + 1, 3, 2, "glow_cyan", 5)
        mc.R(cx + 1, cy + 2, 2, 2, "glow_cyan", 4 if bright else 3)


def polish_canopy_and_bark(mc: MaterialCanvas, y_limit: int = 50) -> None:
    """Close accidental 1px pinholes and remove 1px isolated speckles in canopy/upper trunk."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(mc.h - 1, y_limit)):
            for x in range(1, mc.w - 1):
                if mc.on(x, y):
                    continue
                valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := mc.get(x + ox, y + oy))]
                if len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            mc.P(x, y, mat, t)

    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(min(mc.h, y_limit)):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None:
                    continue
                nbs = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := mc.get(x + ox, y + oy))]
                if cur not in nbs and len(nbs) >= 3:
                    best = max(set(nbs), key=nbs.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            mc.P(x, y, mat, t)


def build_elder_glow_sanctuary(ramps: PaletteRamps) -> MaterialCanvas:
    """80x96 (5x6 tiles) Ancient 3/4 hollow patriarch tree cradling moonlight mushrooms & spring pool."""
    mc = MaterialCanvas(80, 96, ramps)

    # 1. Deep shaded rear canopy lobes & back bough silhouette (Y-depth background)
    sculpt_canopy_lobe(mc, 23, 25, 14, 9, seed=7, tone_shift=-1, sun_crown=False)
    sculpt_canopy_lobe(mc, 55, 27, 15, 10, seed=13, tone_shift=-1, crevice_top=True, sun_crown=False)
    sculpt_canopy_lobe(mc, 40, 22, 16, 9, seed=19, tone_shift=-1, crevice_top=True, sun_crown=False)

    # 2. Recessed hollow heartwood sanctuary cave interior with radial cyan bioluminescence
    for py in range(47, 83):
        for px in range(24, 57):
            nx, ny = (px - 40.0) / 16.5, (py - 67.0) / 18.5
            if nx * nx + (ny * ny if ny < 0 else ny * ny * 0.65) <= 1.0:
                glow_d = math.hypot((px - 41.0) / 11.5, (py - 67.0) / 9.5)
                if glow_d < 0.85:
                    mc.P(px, py, "glow_cyan", 1)
                elif glow_d < 1.25:
                    mc.P(px, py, "glow_cyan", 0)
                else:
                    mc.P(px, py, "red_cedar", 0)

    # Inner 3/4 left cave wall thickness & mossy inner bark ledges
    for py in range(52, 79):
        wall_x = 26 + int(max(0, (58 - py) * 0.35))
        mc.R(wall_x, py, 3, 1, "oak_bark", 1 if py < 62 else 0)
        mc.R(wall_x + 3, py, 2, 1, "pine_teal", 1 if 60 <= py <= 75 else 0)
    mc.R(31, 72, 19, 3, "oak_bark", 1)
    mc.R(32, 71, 8, 2, "moss_olive", 2)
    mc.R(41, 71, 8, 2, "pine_teal", 2)

    # 3. Massive gnarled 3/4 patriarch trunk pillars, arched hollow brow, & splayed root buttresses
    mc.R(27, 34, 24, 14, "oak_bark", 1)  # Solid heartwood neck saddle (prevents bough sky pinholes)
    draw_bark_limb(mc, [(21, 70, 4.2), (14, 76, 3.3), (8, 80, 2.2)])
    draw_bark_limb(mc, [(58, 70, 4.2), (65, 76, 3.2), (71, 80, 2.1)], lit_bias=-1)

    draw_bark_limb(mc, [(29, 45, 5.6), (21, 35, 4.5), (14, 27, 3.4)])
    draw_bark_limb(mc, [(36, 43, 5.4), (34, 31, 4.3), (31, 20, 3.2)])
    draw_bark_limb(mc, [(46, 44, 5.4), (54, 35, 4.3), (62, 28, 3.2)], lit_bias=-1)
    draw_bark_limb(mc, [(42, 42, 4.6), (45, 30, 3.6), (48, 22, 2.8)], lit_bias=-1)

    draw_bark_limb(mc, [(22, 81, 6.2), (23, 70, 6.0), (25, 58, 6.2), (28, 47, 6.4)], inner_glow_side="right")
    draw_bark_limb(
        mc, [(58, 80, 6.0), (57, 69, 5.8), (55, 58, 6.0), (51, 47, 6.2)], lit_bias=-1, inner_glow_side="left"
    )
    draw_bark_limb(mc, [(26, 52, 5.2), (33, 47, 5.0), (41, 46, 5.0), (49, 48, 4.9), (55, 53, 4.8)])

    # Under-arch shadow soffit & chunky gnarled bark furrow ridges (2-4px wide, zero 1px stripes)
    mc.R(33, 50, 15, 2, "oak_bark", 0)
    for rx, ry, rw, rh, rt in (
        (36, 41, 3, 6, 1),
        (33, 40, 3, 6, 3),
        (43, 42, 3, 6, 0),
        (20, 56, 2, 9, 4),
        (23, 60, 2, 8, 1),
        (21, 68, 2, 8, 2),
        (57, 59, 3, 10, 1),
        (60, 62, 2, 11, 0),
    ):
        mc.R(rx, ry, rw, rh, "oak_bark", rt)

    # Foreground splayed root claws framing the spring basin in 3/4 Y-depth
    draw_bark_limb(mc, [(21, 78, 4.8), (15, 84, 3.6), (10, 88, 2.3)])
    draw_bark_limb(mc, [(24, 80, 4.5), (22, 87, 3.5), (19, 91, 2.3)])
    draw_bark_limb(mc, [(57, 79, 4.6), (63, 85, 3.4), (68, 88, 2.2)], lit_bias=-1)
    draw_bark_limb(mc, [(55, 80, 4.4), (58, 87, 3.4), (60, 91, 2.2)], lit_bias=-1)

    # 4. Flat 2:1 foreshortened 3/4 Crystal Spring Water Pool inside & spilling to threshold
    for py in range(75, 89):
        for px in range(25, 56):
            nx, ny = (px - 40.0) / 15.2, (py - 81.5) / 7.2
            if nx * nx + ny * ny <= 1.0:
                wt = (1 if abs(px - 40) > 6 else 2) if py <= 77 else (2 if px > 45 else 3) if py <= 80 else (
                    (4 if px < 44 else 3) if py <= 84 else (5 if px < 43 else 4)
                )
                mc.P(px, py, "spring_water", wt)

    for wx, wy, ww, wh, wm, wt in (
        (32, 78, 6, 2, "glow_cyan", 4),
        (42, 77, 5, 2, "glow_cyan", 3),
        (34, 81, 7, 2, "glow_cyan", 5),
        (29, 83, 6, 2, "spring_water", 5),
        (38, 84, 8, 2, "spring_water", 6),
        (45, 82, 5, 2, "spring_water", 5),
    ):
        mc.R(wx, wy, ww, wh, wm, wt)
    mc.HL(31, 86, 18, "spring_water", 6)

    # 5. Y-Depth Staggered Glowing Cyan-Teal Moonlight Mushroom Cluster
    draw_glow_mushroom(mc, cx=44, cy=61, cap_w=10, cap_h=5, stalk_h=9, lean=-1, bright=True)
    draw_glow_mushroom(mc, cx=50, cy=67, cap_w=7, cap_h=4, stalk_h=6, lean=-1, bright=False)
    draw_glow_mushroom(mc, cx=35, cy=65, cap_w=12, cap_h=5, stalk_h=9, lean=1, bright=True)
    draw_glow_mushroom(mc, cx=45, cy=72, cap_w=8, cap_h=4, stalk_h=5, lean=0, bright=True)
    draw_glow_mushroom(mc, cx=21, cy=75, cap_w=7, cap_h=4, stalk_h=5, lean=-1, bright=True)
    draw_glow_mushroom(mc, cx=58, cy=75, cap_w=6, cap_h=3, stalk_h=5, lean=1, bright=False)

    # 6. 3/4 Mossy Slate Threshold Stones, moss drapes & stepped fern tufts
    draw_slate_stone_34(mc, 24, 85, 8, top_h=3, front_h=3, lit_top=4, moss_cap=True)
    draw_slate_stone_34(mc, 32, 87, 9, top_h=3, front_h=2, lit_top=5, moss_cap=False)
    draw_slate_stone_34(mc, 41, 87, 8, top_h=3, front_h=2, lit_top=4, moss_cap=False)
    draw_slate_stone_34(mc, 48, 85, 8, top_h=3, front_h=3, lit_top=3, moss_cap=True)

    for mx, my, mw, mh, mt in (
        (33, 49, 7, 3, 4),
        (39, 48, 8, 3, 3),
        (46, 50, 6, 3, 2),
        (26, 54, 5, 3, 4),
        (17, 82, 7, 3, 4),
        (14, 84, 5, 3, 3),
        (25, 84, 5, 2, 4),
        (55, 83, 6, 3, 3),
        (62, 83, 6, 3, 2),
    ):
        paint_tuft(mc, mx, my, mw, mh, "moss_olive", mt, shape=mx + my)

    for fx, fy, fw, fh, ft in ((13, 79, 5, 3, 4), (11, 80, 4, 2, 5), (66, 79, 5, 3, 3), (68, 80, 4, 2, 2)):
        paint_tuft(mc, fx, fy, fw, fh, "lush_green", ft, shape=fx)

    # 7. Asymmetric Multi-Lobed 3/4 Patriarch Broadleaf Canopy (8 stepped Keyaki tuft domes)
    sculpt_canopy_lobe(mc, 49, 17, 14, 8, seed=37, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 31, 11, 14, 8, seed=29, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 17, 17, 11, 8, seed=33, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 13, 26, 10, 7, seed=43, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_canopy_lobe(mc, 64, 26, 11, 8, seed=53, tone_shift=-1, crevice_top=True, sun_crown=False)
    sculpt_canopy_lobe(mc, 19, 34, 12, 7, seed=61, tone_shift=0, crevice_top=True, sun_crown=False)
    sculpt_canopy_lobe(mc, 57, 35, 13, 8, seed=71, tone_shift=-1, crevice_top=True, sun_crown=False)
    sculpt_canopy_lobe(mc, 36, 25, 15, 9, seed=83, tone_shift=0, crevice_top=True, sun_crown=True)

    # Peek-through gnarled bough glimpses inside deep canopy shadow pockets
    mc.R(25, 34, 3, 2, "oak_bark", 2)
    mc.R(26, 35, 3, 2, "oak_bark", 0)
    mc.R(51, 35, 3, 2, "oak_bark", 1)
    mc.R(52, 36, 3, 2, "oak_bark", 0)

    for tx, ty, tw, th in (
        (27, 6, 7, 3),
        (34, 7, 6, 3),
        (15, 13, 6, 3),
        (22, 14, 7, 3),
        (45, 13, 6, 3),
        (10, 22, 6, 3),
        (31, 19, 7, 3),
    ):
        paint_tuft(mc, tx, ty, tw, th, "oak_foliage", 5, shape=tx + ty)

    polish_canopy_and_bark(mc, y_limit=48)

    # 8. Grounded 2px contact foot shadows under root claws & stone basin threshold
    mc.foot_shadow(9, 89, 15, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(18, 91, 44, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(57, 89, 13, h=2, mat="oak_foliage", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    out_path = OUT_DIR / "bd-eco-elder-glow-sanctuary.png"
    build_elder_glow_sanctuary(ramps).save(out_path)
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
