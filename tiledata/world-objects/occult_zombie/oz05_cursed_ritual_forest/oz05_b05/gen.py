#!/usr/bin/env python3
"""occult_zombie oz05_b05 generator — Derek Yu v3.1 + OPRN v5 1-shot craft (<=480 lines)."""
from __future__ import annotations

import math
from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/occult-zombie.json"
OUT_DIR = REPO_ROOT / "tiledata/world-objects/occult_zombie/oz05_cursed_ritual_forest/oz05_b05/pieces"


def cnoise(x: int, y: int, seed: int, sx: int = 3, sy: int = 3) -> float:
    """Coarse 3-5px contiguous cluster field in [-0.5, 0.5] (zero 1px confetti)."""
    bx = (x + (y // 2)) // max(2, sx)
    by = y // max(2, sy)
    return (h32(bx, by, seed) % 1000) / 1000.0 - 0.5


def sculpt_canopy_lobe(
    c: MaterialCanvas,
    tufts: list[tuple[float, float, float, float]],
    mat: str,
    *,
    hi_mat: str | None = None,
    tones: tuple[int, int, int, int] = (1, 2, 4, 5),
    hi_tone: int = 6,
    serrated: int = 0,
    cast_crevice: bool = True,
    seed: int = 7,
) -> None:
    """Sculpt multi-tuft 3D leafy clay volume with internal leaf clusters & directional sel-out."""
    xs = [cx - rx - 3 for cx, _, rx, _ in tufts] + [cx + rx + 3 for cx, _, rx, _ in tufts]
    ys = [cy - ry - 3 for _, cy, _, ry in tufts] + [cy + ry + 4 for _, cy, _, ry in tufts]
    x0, x1 = max(0, int(min(xs))), min(c.w - 1, int(max(xs)))
    y0, y1 = max(0, int(min(ys))), min(c.h - 1, int(max(ys)))

    w_sum = sum(rx * ry for _, _, rx, ry in tufts)
    mcx = sum(cx * rx * ry for cx, _, rx, ry in tufts) / max(1.0, w_sum)
    mcy = sum(cy * rx * ry for _, cy, rx, ry in tufts) / max(1.0, w_sum)
    mrx = max(4.0, (x1 - x0) * 0.46)
    mry = max(3.5, (y1 - y0) * 0.46)

    pts: dict[tuple[int, int], tuple[float, float]] = {}
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            best_d = 9.0
            best_local = 0.0
            for k, (cx, cy, rx, ry) in enumerate(tufts):
                dx = (x + 0.5 - cx) / max(1.0, rx)
                dy = (y + 0.5 - cy) / max(1.0, ry)
                # Leafy tuft notch perturbation (creates organic serrated foliage silhouette, not oval buns)
                jag = cnoise(x, y, seed + k * 17, sx=2, sy=2) * 0.28
                if serrated:
                    jag += ((abs((x + k * 3) % 5 - 2) - 1.0) * 0.10) * (0.6 if dy > 0 else 0.3)
                d = dx * dx + dy * dy + jag
                if d < best_d:
                    best_d = d
                    best_local = (-0.55 * dx - 0.72 * dy)
            if best_d <= 1.0:
                pts[(x, y)] = (best_d, best_local)

    if cast_crevice:
        for (x, y) in pts:
            for ox, oy in ((0, 1), (1, 1), (0, 2)):
                nx, ny = x + ox, y + oy
                if (nx, ny) not in pts and c.on(nx, ny):
                    g = c.get(nx, ny)
                    if g and g[0] not in ("ink",):
                        c.P(nx, ny, g[0], max(0, min(g[1], 1)))

    t_shd, t_dark, t_mid, t_lit = tones
    for (x, y), (_, local_lit) in pts.items():
        gx = (x + 0.5 - mcx) / mrx
        gy = (y + 0.5 - mcy) / mry
        gd = min(1.0, gx * gx + gy * gy)
        nz = math.sqrt(max(0.05, 1.0 - gd * 0.80))
        # Combine global lobe normal + per-tuft normal + 3x3 leaf cluster facet
        lit = (-0.52 * gx - 0.68 * gy) * 0.68 + local_lit * 0.34 + nz * 0.28 + cnoise(x, y, seed + 53, sx=3, sy=2) * 0.36
        is_edge = any((x + ox, y + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            dir_score = gx * 0.60 + gy * 0.88
            if dir_score > 0.28:
                c.P(x, y, mat, t_shd)
            elif dir_score > -0.14:
                c.P(x, y, mat, t_dark)
            else:
                c.P(x, y, hi_mat or mat, t_lit if lit > 0.52 else t_mid)
        else:
            if lit > 0.64:
                c.P(x, y, hi_mat or mat, hi_tone)
            elif lit > 0.26:
                c.P(x, y, mat, t_lit)
            elif lit > -0.12:
                c.P(x, y, mat, t_mid)
            elif lit > -0.44:
                c.P(x, y, mat, t_dark)
            else:
                c.P(x, y, mat, t_shd)


def draw_bamboo_plume(c: MaterialCanvas, cx: int, cy: int, mat: str, hi_mat: str, tones: tuple[int, int, int], seed: int) -> None:
    """Cascading 3/4 bamboo leaf fan (5 arching 2-3px wide pointed leaf blades)."""
    t_dk, t_md, t_hi = tones
    fans = [(-6, -2, -1, 5), (-3, -4, -1, 6), (0, -4, 0, 6), (4, -3, 1, 6), (7, -1, 1, 5)]
    for i, (ox, oy, dx_step, length) in enumerate(fans):
        for s in range(length):
            px = cx + ox + dx_step * (s // 2) + ((h32(i, s, seed) % 2) if s == length - 1 else 0)
            py = cy + oy + s
            w = 3 if 1 <= s <= length - 2 else 2
            tone = t_hi if (s <= 2 and ox <= 1) else (t_md if s <= length - 2 else t_dk)
            use_m = hi_mat if (s <= 1 and ox <= 0) else mat
            c.R(px, py, w, 2 if s < length - 1 else 1, use_m, tone)


def draw_branch(
    c: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    mat: str,
    *,
    tones: tuple[int, int, int, int] = (0, 1, 3, 5),
    seed: int = 11,
) -> None:
    """Chunky 3D cylindrical trunk/bough/root along (x, y, r>=1.4) control points."""
    t_crev, t_shd, t_mid, t_lit = tones
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.2))
        vx, vy = x1 - x0, y1 - y0
        vlen = max(0.01, math.hypot(vx, vy))
        nx, ny = -vy / vlen, vx / vlen
        if nx * (-0.7) + ny * (-0.7) < 0:
            nx, ny = -nx, -ny
        for s in range(steps + 1):
            u = s / steps
            cx, cy, r = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ir = int(math.ceil(r + 1))
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    dist = math.hypot(dx, dy)
                    if dist <= r:
                        px, py = int(round(cx + dx)), int(round(cy + dy))
                        along = (dx * nx + dy * ny) / max(0.8, r) + cnoise(px, py, seed + idx * 7, sx=2, sy=4) * 0.28
                        t = t_crev if (dist > r - 0.85 and along < -0.18) else (t_lit if along > 0.30 else t_mid if along > -0.22 else t_shd)
                        c.P(px, py, mat, t)


def draw_stone_34(c: MaterialCanvas, cx: int, cy: int, w: int, h: int, *, mat: str = "stone", moss: bool = False, seed: int = 1) -> None:
    """Chunky 3/4 boulder with crisp ~42% bright top plane, bevel lip & shaded front face."""
    x0, y0 = cx - w // 2, cy - h // 2
    top_h = max(2, int(round(h * 0.44)))
    for dy in range(h):
        for dx in range(w):
            if (dx in (0, w - 1)) and (dy in (0, h - 1)) and (w >= 5 or h >= 4):
                continue
            if w >= 7 and h >= 5 and ((dx == w - 1 and dy == 0) or (dx == 0 and dy == h - 1)):
                continue
            px, py = x0 + dx, y0 + dy
            if dy == h - 1 or ((dx == w - 1) and dy >= top_h):
                c.P(px, py, "ink" if (dy == h - 1 and dx >= w // 2) else mat, 0 if (dy == h - 1 and dx >= w // 2) else 1)
            elif dy < top_h:
                if moss and (dx + dy * 0.8 < w * 0.74):
                    c.P(px, py, "moss", 4 if (dx < w * 0.46 and dy < top_h - 1) else 3)
                else:
                    c.P(px, py, mat, 5 if (dy == top_h - 1 and dx < w - 2) or dx < w // 2 else 4)
            elif dy == top_h:
                c.P(px, py, "moss" if (moss and dx < w // 3) else mat, 3 if dx < w // 3 else 2)
            else:
                ft = 3 if dx < w * 0.44 else 2
                if cnoise(px, py, seed, sx=3, sy=2) > 0.24:
                    ft = min(4, ft + 1)
                c.P(px, py, mat, ft)


def build_bamboo_wall(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-grove-bamboo-wall (80x64): Dense 9-stalk dark-jade bamboo stand, shoots & misty crown."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Staggered 3/4 mossy soil & fallen culm-husk forest bed (y=49..59)
    sculpt_canopy_lobe(
        c,
        [(18, 55, 13, 4.5), (34, 54, 15, 5.0), (50, 54, 15, 5.0), (64, 55, 12, 4.5)],
        "soil", hi_mat="moss", tones=(0, 1, 2, 3), hi_tone=3, cast_crevice=False, seed=101,
    )

    # 2. Deep midnight misty recess behind stalks (soft blue-slate & dark jade veil, y=18..48)
    sculpt_canopy_lobe(
        c,
        [(20, 26, 14, 11), (39, 25, 17, 12), (59, 26, 14, 11), (30, 36, 15, 8), (50, 36, 15, 8)],
        "foliage", tones=(0, 0, 1, 2), hi_tone=2, serrated=1, cast_crevice=False, seed=115,
    )
    # Recessed nocturnal mist pockets between back and front culms (tile/moss cool haze, organic lobes)
    sculpt_canopy_lobe(
        c,
        [(23, 35, 8.5, 3.8), (39, 33, 10.5, 4.0), (56, 35, 8.5, 3.8)],
        "tile", hi_mat="moss", tones=(1, 2, 3, 4), hi_tone=4, cast_crevice=False, seed=122,
    )

    # 3. Four recessed background bamboo stalks (4px wide, staggered 3/4 ground depths y_bot=53..55)
    back_stalks = [(17, 18, 54, -1, 7), (32, 16, 53, 1, 8), (48, 16, 53, -1, 7), (63, 19, 54, 1, 8)]
    for idx, (bx, y0, y1, lean, pitch) in enumerate(back_stalks):
        for y in range(y0, y1):
            sx = bx + int(round(lean * (1.0 - (y - y0) / max(1, y1 - y0))))
            loc = (y + idx * 3) % pitch
            for dx in range(4):
                if loc == 0:
                    c.P(sx + dx, y, "teal", 3 if dx < 2 else 1)
                elif loc == 1:
                    c.P(sx + dx, y, "foliage", 0)
                else:
                    c.P(sx + dx, y, "teal" if dx < 2 else "foliage", 2 if dx < 2 else (1 if dx == 2 else 0))
            c.P(sx + 4, y, "ink", 0)

    # 4. Five hero foreground dark-jade bamboo stalks (total = 9 chunky 4-5px culms, staggered y_bot=56..59)
    front_stalks = [
        (9, 18, 56, -2, 8, 4),
        (23, 15, 58, -1, 9, 5),
        (39, 14, 59, 0, 8, 5),
        (54, 15, 58, 1, 9, 5),
        (68, 19, 56, 2, 8, 4),
    ]
    for idx, (fx, y0, y1, lean, pitch, w) in enumerate(front_stalks):
        for y in range(y0, y1):
            sx = fx + int(round(lean * (1.0 - (y - y0) / max(1, y1 - y0)) * 1.1))
            loc = (y + idx * 4) % pitch
            rw = w + (1 if y >= y1 - 2 else 0)
            for dx in range(rw):
                if loc == 0:
                    c.P(sx - 1, y, "midori", 5)
                    c.P(sx + dx, y, "midori" if dx < rw - 1 else "foliage", 6 if dx <= 1 else 4 if dx < rw - 1 else 2)
                elif loc == 1:
                    c.P(sx + dx, y, "foliage", 1 if dx <= 1 else 0)
                else:
                    wax = loc in (2, 3) and dx in (1, 2)
                    t = 4 if dx == 0 else (4 if wax else 5) if dx == 1 else (0 if dx == rw - 1 else 2 if dx == rw - 2 else 3)
                    c.P(sx + dx, y, "moss" if wax else "foliage", t)
            if y == y1 - 1:
                c.HL(sx, y + 1, rw, "ink", 0)

        # Mid-culm bamboo leaf plumes sprouting from joints (y=32..42)
        py = y0 + 18 + (idx % 2) * 5
        side = -1 if idx % 2 == 0 else 1
        draw_bamboo_plume(c, fx + (0 if side < 0 else w) + side * 3, py, "foliage", "midori", (1, 3, 5), 200 + idx)

    # 5. Four conical 3/4 bamboo shoots (죽순) tapering to sharp 2px jade-cream tips
    shoots = [(16, 48, 6, 10), (31, 50, 6, 8), (47, 48, 6, 10), (61, 50, 6, 8)]
    for idx, (sx, sy, sw, sh) in enumerate(shoots):
        for dy in range(sh):
            cur_w = max(2, int(round(2 + (sw - 2) * ((dy + 1) / sh) ** 0.85)))
            x_st = sx + (sw - cur_w) // 2
            for dx in range(cur_w):
                px, py = x_st + dx, sy + dy
                if dy <= 2:
                    c.P(px, py, "midori", 7 if dx == 0 else 5)
                else:
                    diag = (dx + dy + idx) % 4
                    mat_t = ("darkwood", 1) if dx == cur_w - 1 else ("cha", 2) if diag == 0 else ("cha", 6) if dx == 0 else ("cedar", 4 if dx <= cur_w // 2 else 2)
                    c.P(px, py, mat_t[0], mat_t[1])

    # 6. Multi-lobed 3/4 Misty Bamboo Foliage Crown (8 leafy tuft clusters + cascading leaf plumes)
    crown_clusters = [
        ([(10, 17, 6.5, 5.0), (16, 14, 6.5, 5.2), (14, 19, 6.0, 4.5)], "foliage", "midori", (1, 2, 3, 5), 6, 301),
        ([(64, 15, 6.5, 5.0), (70, 18, 6.5, 5.0), (65, 20, 6.0, 4.5)], "foliage", "midori", (0, 1, 3, 4), 5, 302),
        ([(24, 14, 7.0, 5.5), (31, 12, 7.5, 5.5), (29, 17, 7.0, 5.0)], "foliage", "midori", (1, 2, 4, 5), 6, 303),
        ([(48, 13, 7.5, 5.5), (56, 14, 7.0, 5.2), (52, 18, 7.0, 4.8)], "foliage", "midori", (1, 2, 4, 5), 6, 304),
        ([(36, 16, 8.0, 5.2), (44, 17, 7.5, 5.0)], "foliage", "foliage", (0, 1, 3, 4), 5, 305),
        ([(19, 9, 6.5, 4.8), (26, 8, 6.5, 4.6)], "foliage", "midori", (2, 3, 4, 5), 7, 306),
        ([(36, 8, 7.5, 5.0), (44, 8, 7.0, 4.8), (40, 6, 6.5, 4.2)], "foliage", "midori", (2, 3, 4, 5), 7, 307),
        ([(54, 10, 6.5, 4.6), (60, 12, 6.0, 4.5)], "foliage", "midori", (1, 2, 4, 5), 6, 308),
    ]
    for tufts, mat, himat, tones, hit, sd in crown_clusters:
        sculpt_canopy_lobe(c, tufts, mat, hi_mat=himat, tones=tones, hi_tone=hit, serrated=1, cast_crevice=True, seed=sd)

    for idx, px in enumerate((12, 24, 36, 48, 60, 69)):
        draw_bamboo_plume(c, px, 19 + (idx % 2) * 2, "foliage", "midori", (1, 3, 5), 340 + idx)

    c.foot_shadow(7, 58, 66, h=2, mat="ink", t=0)
    c.foot_shadow(14, 60, 52, h=2, mat="ink", t=1)
    return c


def build_seonang_copse(ramps: PaletteRamps) -> MaterialCanvas:
    """oz-w05-grove-seonang-copse (96x64): 3 overlapping 3/4 mountain pines & zelkova + mossy cairn w/ rope."""
    c = MaterialCanvas(96, 64, ramps)

    # 1. Grounded 3/4 mossy soil & stone shrine apron (y=50..59)
    sculpt_canopy_lobe(
        c,
        [(22, 56, 17, 4.5), (48, 56, 23, 4.8), (74, 56, 17, 4.5)],
        "soil", hi_mat="moss", tones=(0, 1, 2, 3), hi_tone=3, cast_crevice=False, seed=401,
    )

    # 2. Deep overlapping understory & back-canopy mass (eliminates hollow white gap behind cairn!)
    sculpt_canopy_lobe(
        c,
        [(25, 27, 15, 11), (46, 25, 18, 12), (68, 27, 15, 11), (56, 38, 16, 10), (46, 43, 12, 8)],
        "foliage", tones=(0, 0, 1, 2), hi_tone=2, serrated=1, cast_crevice=False, seed=410,
    )

    # 3. LEFT DARK MOUNTAIN PINE (산소나무 1: crooked trunk + jagged tiered pine-needle pads)
    draw_branch(c, [(16, 57, 3.2), (14, 45, 2.7), (17, 35, 2.4), (13, 24, 2.0)], "wood", tones=(0, 1, 2, 4), seed=420)
    draw_branch(c, [(10, 58, 2.0), (15, 55, 2.5), (21, 58, 1.8)], "wood", tones=(0, 1, 2, 4), seed=421)
    for tufts, tones, hit, sd in (
        ([(9, 31, 6.5, 3.8), (16, 30, 7.0, 4.0), (22, 32, 5.5, 3.5)], (0, 1, 2, 3), 4, 425),
        ([(8, 23, 6.5, 3.8), (15, 22, 7.0, 4.0), (21, 24, 6.0, 3.6)], (0, 1, 2, 4), 4, 426),
        ([(11, 16, 6.0, 3.6), (17, 15, 6.5, 3.8), (22, 17, 5.0, 3.4)], (1, 2, 3, 4), 5, 427),
    ):
        sculpt_canopy_lobe(c, tufts, "teal", hi_mat="moss", tones=tones, hi_tone=hit, serrated=1, cast_crevice=True, seed=sd)

    # 4. RIGHT DARK MOUNTAIN PINE (산소나무 2: taller crooked pine overarching right flank of cairn)
    draw_branch(c, [(78, 57, 3.6), (80, 45, 3.0), (75, 33, 2.6), (78, 20, 2.1)], "wood", tones=(0, 1, 2, 4), seed=430)
    draw_branch(c, [(75, 35, 2.2), (65, 30, 1.7)], "wood", tones=(0, 1, 2, 3), seed=431)
    draw_branch(c, [(72, 58, 2.1), (78, 55, 2.6), (85, 58, 2.0)], "wood", tones=(0, 1, 2, 4), seed=432)
    for tufts, tones, hit, sd in (
        ([(64, 30, 6.5, 3.8), (71, 29, 7.0, 4.0), (78, 31, 6.5, 3.8)], (0, 1, 2, 3), 4, 435),
        ([(70, 23, 7.0, 4.0), (78, 22, 7.5, 4.2), (86, 24, 6.5, 3.8)], (0, 1, 2, 4), 4, 436),
        ([(67, 16, 6.5, 3.8), (75, 15, 7.0, 4.0), (82, 16, 6.5, 3.8)], (1, 2, 3, 4), 5, 437),
        ([(73, 10, 6.0, 3.6), (80, 10, 6.5, 3.6)], (1, 2, 3, 4), 5, 438),
    ):
        sculpt_canopy_lobe(c, tufts, "teal", hi_mat="moss", tones=tones, hi_tone=hit, serrated=1, cast_crevice=True, seed=sd)

    # 5. CENTER-LEFT ANCIENT SEONANG ZELKOVA (성황당 고목 느티나무: trunk, hollow, 금줄 & multi-tuft crown)
    for idx, rpts in enumerate((
        [(23, 58, 2.0), (29, 54, 2.6), (34, 49, 3.2)],
        [(31, 59, 2.2), (35, 53, 2.8), (37, 48, 3.4)],
        [(46, 58, 2.1), (42, 53, 2.7), (39, 48, 3.2)],
    )):
        draw_branch(c, rpts, "wood", tones=(0, 1, 3, 5), seed=440 + idx)
    draw_branch(c, [(37, 53, 5.8), (36, 42, 5.4), (37, 30, 5.0)], "wood", tones=(0, 1, 3, 5), seed=445)
    draw_branch(c, [(35, 32, 3.5), (26, 23, 2.6)], "wood", tones=(0, 1, 3, 5), seed=446)
    draw_branch(c, [(39, 32, 3.5), (49, 23, 2.6)], "wood", tones=(0, 1, 2, 4), seed=447)

    # Bark cavity hollow & sacred trunk straw rope (금줄) + folded hanji & crimson ribbon
    c.R(36, 47, 3, 6, "darkwood", 0)
    c.VL(35, 47, 5, "wood", 4)
    c.F(31, 36, 12, 3, lambda wx, wy, lx, ly: ("yellow", 5 if (lx + ly) % 3 == 0 else 3 if ly < 2 else 1))
    for hx, hy, hw, hh, hmat in ((32, 39, 2, 4, "white"), (36, 39, 3, 5, "white"), (40, 39, 2, 5, "red")):
        c.R(hx, hy, hw, hh, hmat, 5 if hmat == "white" else 3)
        c.VL(hx + hw - 1, hy + 1, hh - 1, hmat, 3 if hmat == "white" else 1)

    zelkova_clusters = [
        ([(21, 21, 6.5, 5.0), (28, 20, 7.0, 5.2), (26, 24, 6.5, 4.5)], "foliage", "midori", (1, 2, 3, 5), 6, 460),
        ([(48, 20, 7.0, 5.2), (55, 22, 6.5, 4.8), (51, 25, 6.5, 4.5)], "foliage", "midori", (0, 1, 3, 4), 5, 461),
        ([(34, 21, 7.5, 5.2), (42, 22, 7.5, 5.0), (38, 25, 7.0, 4.5)], "foliage", "foliage", (0, 1, 2, 4), 5, 462),
        ([(24, 13, 6.8, 5.0), (31, 12, 7.2, 5.2), (35, 15, 6.5, 4.8)], "foliage", "midori", (1, 3, 4, 5), 6, 463),
        ([(44, 12, 7.0, 5.0), (51, 14, 6.8, 4.8), (47, 16, 6.5, 4.5)], "foliage", "midori", (1, 2, 4, 5), 6, 464),
        ([(33, 7, 6.8, 4.6), (40, 7, 7.2, 4.8), (45, 9, 6.0, 4.4)], "foliage", "midori", (2, 3, 4, 5), 7, 465),
    ]
    for tufts, mat, himat, tones, hit, sd in zelkova_clusters:
        sculpt_canopy_lobe(c, tufts, mat, hi_mat=himat, tones=tones, hi_tone=hit, serrated=1, cast_crevice=True, seed=sd)

    # 6. FOREGROUND MOSSY STONE PRAYER CAIRN (성황당 돌무더기 + 금줄, x=44..72, y=38..59)
    cairn_stones = [
        (48, 56, 8, 5, "flagstone", True, 501), (56, 57, 9, 5, "stone", False, 502),
        (64, 57, 8, 5, "flagstone", True, 503), (70, 56, 7, 5, "stone", False, 504),
        (52, 58, 7, 4, "stone", True, 505), (61, 58, 8, 4, "stone", False, 506),
        (50, 52, 8, 5, "stone", True, 507), (58, 53, 8, 5, "flagstone", False, 508), (65, 52, 8, 5, "stone", True, 509),
        (52, 48, 7, 5, "flagstone", True, 510), (59, 48, 8, 5, "stone", True, 511), (65, 48, 6, 5, "flagstone", False, 512),
        (55, 44, 7, 5, "stone", True, 513), (61, 44, 7, 5, "stone", False, 514),
        (58, 40, 6, 6, "stone", True, 515),  # Locked snugly onto shoulder stones (zero gap!)
    ]
    for cx, cy, sw, sh, smat, mcap, sd in cairn_stones:
        draw_stone_34(c, cx, cy, sw, sh, mat=smat, moss=mcap, seed=sd)

    # Braided straw rope (금줄, 3px thick) wrapped snugly around cairn waist + white hanji prayer tabs
    for idx, (rx, ry) in enumerate(((49, 49), (52, 50), (56, 50), (60, 50), (64, 49))):
        c.R(rx, ry, 4, 2, "yellow", 4 if idx % 2 == 0 else 3)
        c.HL(rx, ry, 3, "yellow", 5)
        c.HL(rx, ry + 2, 4, "straw", 1)
    for tx, ty, tmat, tt in ((53, 51, "white", 6), (61, 51, "white", 6), (57, 50, "red", 3)):
        c.R(tx, ty, 2, 3, tmat, tt)
    draw_stone_34(c, 45, 58, 7, 4, mat="stone", moss=False, seed=530)

    c.foot_shadow(8, 58, 17, h=2, mat="ink", t=0)
    c.foot_shadow(22, 58, 53, h=2, mat="ink", t=0)
    c.foot_shadow(72, 58, 16, h=2, mat="ink", t=0)
    c.foot_shadow(26, 60, 45, h=2, mat="ink", t=1)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, fn in (
        ("oz-w05-grove-bamboo-wall.png", build_bamboo_wall),
        ("oz-w05-grove-seonang-copse.png", build_seonang_copse),
    ):
        fn(ramps).save(OUT_DIR / name)


if __name__ == "__main__":
    main()
