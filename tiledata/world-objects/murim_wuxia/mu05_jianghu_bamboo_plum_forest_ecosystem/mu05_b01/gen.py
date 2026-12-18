#!/usr/bin/env python3
"""MU05 mu05_b01 generator — Murim Wuxia Jianghu Bamboo & Plum Forest Ecosystem.

Items (5):
  1. mu-w05-elder-waterfall-pine (80x80) — Cliffside ancient twisted pine + cascading azure waterfall
  2. mu-w05-elder-crimson-plum   (80x80) — Ancient gnarled crimson plum blossom tree + sword stele
  3. mu-w05-grove-jade-bamboo    (80x64) — 9-culm emerald-jade bamboo stand + mossy Taihu stone
  4. mu-w05-arch-bamboo-plum     (80x64) — Walkable canyon archway (x=18..61 open in lower half y>=32)
  5. mu-w05-tree-jade-bamboo     (48x64) — 4-stalk jointed jade bamboo cluster + young bamboo shoots
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/murim-wuxia.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-6px chunky leaf, blossom, moss, or petal cluster (zero 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def thick_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    mat_lit: str,
    mat_mid: str,
    mat_shd: str,
    *,
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    horiz: bool = False,
) -> None:
    """Sculpt a curved 2-8px 3D gnarled Wuxia trunk, root, or bough lit from 45-deg top-left."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.2), 1)
        for k in range(steps + 1):
            u = k / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            half = w // 2
            for o in range(-half, -half + w):
                px = int(round(cx)) + (0 if horiz else o)
                py = int(round(cy)) + (o if horiz else 0)
                frac = (o + half) / max(1, w - 1)
                if frac <= 0.30:
                    c.P(px, py, mat_lit, lit_t)
                elif frac <= 0.66:
                    c.P(px, py, mat_mid, mid_t)
                else:
                    c.P(px, py, mat_shd, shd_t)


def rock_mass(
    c: MaterialCanvas,
    top_pts: list[tuple[float, float]],
    front_h: int,
    *,
    mat: str = "stone",
    top_t: int = 5,
    front_t: int = 3,
    seed: int = 1,
) -> None:
    """Faceted 3/4 Jianghu granite cliff block with 35-45% top plane, sunlit bevel, & clefts."""
    xs = [int(round(p[0])) for p in top_pts]
    x_min, x_max = min(xs), max(xs)
    w_span = max(1, x_max - x_min)

    tmp = MaterialCanvas(c.w, c.h, {"m": [(40, 45, 55), (90, 98, 110)]})
    tmp.poly(top_pts, lambda x, y: ("m", 1))
    mask: set[tuple[int, int]] = set()
    col_top: dict[int, int] = {}
    col_bot: dict[int, int] = {}
    for y in range(c.h):
        for x in range(c.w):
            if tmp.on(x, y):
                mask.add((x, y))
                col_top[x] = min(y, col_top.get(x, y))
                col_bot[x] = max(y, col_bot.get(x, y))

    for x, yb in sorted(col_bot.items()):
        nx = (x - x_min) / float(w_span)
        rag = ((x // 4 + seed) % 3) - 1
        fh = max(3, front_h + rag - (2 if nx > 0.80 else 0))
        base_ft = front_t + (1 if nx < 0.28 else 0 if nx < 0.68 else -1)
        for dy in range(1, fh + 1):
            py = yb + dy
            if dy == 1 or dy >= fh - 1:
                t = max(1, base_ft - 1)
            else:
                band = ((x + seed * 3) // 5 + (py // 3)) % 4
                dt = 1 if (band == 0 and nx < 0.62) else (-1 if band == 2 else 0)
                t = max(1, min(top_t, base_ft + dt))
            c.P(x, py, mat, t)

    hi_max = c.ramp_len(mat) - 1
    for x, y in mask:
        nx = (x - x_min) / float(w_span)
        if y == col_bot[x] and nx < 0.84:
            t = min(hi_max, top_t + 1)
        elif y == col_top[x] and nx > 0.35:
            t = max(2, top_t - 1)
        else:
            _, ct = tex_cluster(x, y, mat, top_t, s=seed + 11, scale=4, amt=0.30)
            t = ct - (1 if nx > 0.75 else 0)
        c.P(x, y, mat, max(2, min(hi_max, t)))


def rock_cleft(c: MaterialCanvas, pts: list[tuple[int, int]], mat: str = "stone") -> None:
    """2px chunky shaded granite fissure with 1px lit catch-edge."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            px = round(x0 + (x1 - x0) * i / steps)
            py = round(y0 + (y1 - y0) * i / steps)
            if c.on(px, py):
                c.P(px, py, mat, 1)
            if c.on(px + 1, py):
                c.P(px + 1, py, mat, 2)
            if c.on(px - 1, py) and (c.get(px - 1, py) or ("", 0))[1] >= 3:
                c.P(px - 1, py, mat, min(c.ramp_len(mat) - 1, 5))


def sculpt_tuft_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "foliage",
    sec_mat: str = "green",
    accent_mat: str | None = None,
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    crease_t: int = 0,
    seed: int = 1,
) -> None:
    """Sculpt a stepped 3D Keyaki leaf-tuft or blossom shelf (never smooth ovals)."""
    mask: set[tuple[int, int]] = set()
    for row in range(-ry + 1, ry):
        ny = row / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.88))))
        if span < 2:
            continue
        band = (row + ry) // 2
        jl = (h32(band, 1, seed) % 3) - 1
        jr = (h32(band, 2, seed) % 3) - 1
        for x in range(cx - span + jl, cx + span + jr + 1):
            if 0 <= x < c.w and 0 <= cy + row < c.h:
                mask.add((x, cy + row))

    n_tabs = max(7, (rx + ry) // 2 + 2)
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (h32(k, 3, seed) % 5 - 2) * 0.06
        tx = int(round(cx + math.cos(ang) * (rx - 0.4)))
        ty = int(round(cy + math.sin(ang) * (ry - 0.4)))
        tw, th = 3 + (h32(k, 4, seed) % 3), 2 + (h32(k, 5, seed) % 2)
        for dy in range(th):
            for dx in range(tw):
                if tw >= 4 and th >= 3 and dy in (0, th - 1) and dx in (0, tw - 1):
                    continue
                px, py = tx - tw // 2 + dx, ty - th // 2 + dy
                if 0 <= px < c.w and 0 <= py < c.h:
                    mask.add((px, py))

    canopy_mats = {"foliage", "green", "moss", "midori", "teal", "lawn", "red", "maple", "pink", "cream"}
    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1), (-1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in canopy_mats:
                    c.P(qx, qy, g[0], min(g[1], max(0, crease_t)))

    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 17) % 3) - 1) * 0.14
        lit = -0.54 * nx - 0.80 * ny + cj
        use_sec = h32(bx, by, seed + 31) % 3 == 0
        mat = sec_mat if use_sec else main_mat
        rmax = (n_sec if use_sec else n_main) - 1
        if ny > 0.52 or lit < -0.45:
            t = min(rmax, shd_t)
        elif lit < -0.08:
            t = min(rmax, max(shd_t, mid_t - 1))
        elif lit < 0.34:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, max(mid_t, top_t - 1))
        c.P(x, y, mat, max(0, t))

    acc = accent_mat or main_mat
    fan_offsets = [
        (-rx // 2, -ry // 2, 4, 2, top_t, main_mat),
        (-2, -ry + 2, 5, 2, top_t, main_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), acc),
        (-rx // 2 + 1, 0, 4, 3, min(n_main - 1, mid_t + 1), main_mat),
        (1, 1, 4, 2, mid_t, sec_mat),
        (-3, 2, 3, 2, max(shd_t + 1, mid_t), acc),
    ]
    for ox, oy, fw, fh, ft, fmat in fan_offsets:
        rmax = c.ramp_len(fmat) - 1
        tone = max(1, min(rmax, ft))
        fx, fy = cx + ox, cy + oy
        for dy in range(fh):
            for dx in range(fw):
                if (dx in (0, fw - 1) and dy == fh - 1) or (fx + dx, fy + dy) not in mask:
                    continue
                c.P(fx + dx, fy + dy, fmat, tone)
        for dx in range(1, fw - 1):
            if (fx + dx, fy + fh) in mask:
                c.P(fx + dx, fy + fh, sec_mat, max(0, min(n_sec - 1, shd_t)))


def draw_bamboo_culm(
    c: MaterialCanvas,
    pts: list[tuple[float, float]],
    width: int = 4,
    *,
    mat_lit: str = "green",
    mat_mid: str = "foliage",
    mat_shd: str = "foliage",
    node_mat: str = "teal",
    lit_t: int = 5,
    mid_t: int = 4,
    shd_t: int = 1,
    node_pitch: int = 7,
    seed: int = 1,
) -> None:
    """Paint a jointed 3/4 bamboo culm with cylindrical left-to-right shading & crisp node rings."""
    visited_y: set[int] = set()
    x_by_y: dict[int, tuple[int, int]] = {}
    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.0), 1)
        for k in range(steps + 1):
            u = k / steps
            cx = x0 + (x1 - x0) * u
            cy = int(round(y0 + (y1 - y0) * u))
            xl = int(round(cx - width // 2))
            for dx in range(width):
                px = xl + dx
                if dx == 0:
                    c.P(px, cy, mat_lit, lit_t)
                elif dx == 1 and width >= 4:
                    c.P(px, cy, mat_mid, mid_t)
                elif dx < width - 1:
                    c.P(px, cy, mat_mid, max(1, mid_t - 1))
                else:
                    c.P(px, cy, mat_shd, shd_t)
            visited_y.add(cy)
            x_by_y[cy] = (xl, width)

    if not visited_y:
        return
    y_min, y_max = min(visited_y), max(visited_y)
    offset = (seed * 3) % node_pitch
    for ny in range(y_min + 3 + offset, y_max - 2, node_pitch):
        if ny in x_by_y:
            xl, w = x_by_y[ny]
            # Bright 1px bamboo node ridge + 1px dark under-node joint crease
            nmax = c.ramp_len(node_mat) - 1
            c.HL(xl, ny, max(2, w - 1), node_mat, min(nmax, lit_t))
            c.P(xl + w - 1, ny, mat_shd, max(0, shd_t))
            if ny + 1 in x_by_y:
                xl2, w2 = x_by_y[ny + 1]
                c.HL(xl2, ny + 1, w2, mat_shd, max(0, shd_t))


def stamp_bamboo_spray(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    *,
    scale: int = 1,
    main_mat: str = "foliage",
    hi_mat: str = "green",
    acc_mat: str = "teal",
    top_t: int = 6,
    mid_t: int = 4,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Paint a feathery stepped 3/4 bamboo leaf-fan shelf with drooping blade tufts."""
    rx = 6 + scale * 2
    ry = 4 + scale
    sculpt_tuft_lobe(
        c, cx, cy, rx, ry,
        main_mat=main_mat, sec_mat=hi_mat, accent_mat=acc_mat,
        top_t=top_t, mid_t=mid_t, shd_t=shd_t, seed=seed,
    )
    # Feathery angled 2-3px stepped bamboo leaf blades fanning down-left and down-right
    n_hi = c.ramp_len(hi_mat) - 1
    n_main = c.ramp_len(main_mat) - 1
    blades = [
        (-rx - 1, 0, 3, 2, hi_mat, min(n_hi, top_t)),
        (-rx + 1, 2, 3, 2, main_mat, min(n_main, mid_t)),
        (rx - 2, 1, 3, 2, main_mat, max(1, mid_t - 1)),
        (rx - 3, 3, 3, 2, main_mat, shd_t),
        (-2, ry - 1, 4, 2, main_mat, max(1, mid_t - 1)),
    ]
    for ox, oy, bw, bh, bm, bt in blades:
        stamp_pad(c, cx + ox, cy + oy, bw, bh, bm, bt)


def draw_bamboo_shoot(c: MaterialCanvas, x: int, y_base: int, h: int = 7, *, bright: bool = True) -> None:
    """Chunky 3/4 conical brown-sheathed bamboo shoot with pale tender tip."""
    for dy in range(h):
        py = y_base - dy
        prog = dy / max(1.0, float(h - 1))
        w = 2 if prog > 0.72 else (3 if prog > 0.35 else 4)
        xl = x - w // 2
        for dx in range(w):
            px = xl + dx
            if prog > 0.76:
                c.P(px, py, "cream", 6 if (dx == 0 and bright) else 4)
            else:
                sheath = (dy // 2 + dx) % 2
                if dx == 0:
                    c.P(px, py, "cha", 6 if (bright and sheath == 0) else 5)
                elif dx < w - 1:
                    c.P(px, py, "cha" if sheath == 0 else "soil", 4 if bright else 3)
                else:
                    c.P(px, py, "soil", 2 if bright else 1)


def cleanup_confetti_and_selout(c: MaterialCanvas, *, preserve_water: bool = False) -> None:
    """Seal 1px pinholes, merge isolated 1px confetti, and apply Derek Yu v3.1 directional sel-out."""
    water_mats = {"blue", "teal", "glass", "coolwhite"} if preserve_water else set()

    # 1. Fill accidental 1px transparent pinholes surrounded on all 4 sides
    snap0 = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(1, c.h - 1):
        for x in range(1, c.w - 1):
            if snap0[y][x] is None:
                orth = [snap0[y + dy][x + dx] for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                valid = [nb for nb in orth if nb is not None]
                if len(valid) == 4:
                    best = max(set(valid), key=valid.count)
                    c.P(x, y, best[0], best[1])

    # 2. Merge isolated 1px confetti pixels into dominant neighbor cluster
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] == "ink" or cur[0] in water_mats:
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) >= 3 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])

    # 3. Selective outlining: sunlit top-left crowns stay bright/open; bottom/right overhangs darken
    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    crown_mats = {"foliage", "green", "moss", "midori", "teal", "lawn", "red", "maple", "pink", "cream"}
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] == "ink" or cell[0] in water_mats:
                continue
            mat, tone = cell
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if mat in crown_mats:
                if dn_e and not up_e:
                    c.P(x, y, mat, min(tone, 0 if rt_e else 1))
                elif rt_e and not up_e and y > c.h * 0.28:
                    c.P(x, y, mat, min(tone, 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.68 and y < c.h * 0.48) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e and not up_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 7 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e and y > c.h * 0.55:
                    c.P(x, y, mat, min(tone, 2))


def build_elder_waterfall_pine(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-elder-waterfall-pine (80x80): Cliffside ancient twisted pine + cascading azure waterfall."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Sculpted 3/4 Multi-Tier Blue-Grey Granite Cliff Mass (left bluff + central gorge + right shoulder)
    rock_mass(c, [(46, 28), (67, 27), (75, 34), (71, 41), (49, 41), (44, 34)], 31, mat="kawara", top_t=5, front_t=3, seed=5)
    rock_mass(c, [(5, 29), (26, 27), (35, 33), (32, 42), (14, 43), (4, 36)], 32, mat="stone", top_t=5, front_t=3, seed=9)
    # Lower stepped 3/4 granite ledges flanking the waterfall plunge pool
    rock_mass(c, [(4, 53), (21, 52), (26, 58), (22, 63), (5, 61)], 13, mat="stone", top_t=5, front_t=3, seed=14)
    rock_mass(c, [(55, 53), (73, 52), (76, 58), (70, 63), (54, 61)], 13, mat="flagstone", top_t=4, front_t=2, seed=18)
    # Deep recessed gorge channel wall behind the waterfall (x=28..53, y=28..66)
    c.poly([(28, 28), (52, 28), (54, 65), (27, 65)], lambda x, y: ("kawara", 1 if x > 40 or y < 38 else 2))
    rock_cleft(c, [(16, 41), (15, 54), (17, 69)], "stone")
    rock_cleft(c, [(63, 40), (62, 54), (64, 68)], "kawara")

    # Upper mountain spring basin feeding the waterfall (3/4 top water channel at y=27..33, x=31..49)
    c.poly([(31, 27), (48, 27), (50, 32), (30, 32)], lambda x, y: ("blue", 3 if y < 30 else 4))
    c.R(33, 29, 13, 3, "teal", 4)
    c.HL(32, 32, 16, "coolwhite", 5)

    # 2. Vivid Cascading Azure & Jade-Teal Mountain Waterfall (x=31..49, y=32..69 -> 37px vertical run!)
    for x in range(31, 50):
        rel = (x - 31) / 18.0
        for y in range(32, 69):
            band = (y // 4 + x // 2) % 4
            if x in (31, 49):
                c.P(x, y, "blue", 2 if x == 49 else 3)
            elif x in (34, 35, 41, 42):
                # Fast white-teal ribbon chutes (>=36px continuous water_map blue/teal columns!)
                c.P(x, y, "teal", 5 if band in (0, 1) else 4)
            elif rel < 0.45:
                c.P(x, y, "blue" if band == 2 else "teal", 4 if band != 3 else 5)
            elif rel < 0.78:
                c.P(x, y, "blue", 4 if band == 0 else 3)
            else:
                c.P(x, y, "blue", 3 if band == 1 else 2)

    # Sparkling coolwhite crest foam lip (2-3px chunks) & mid-cliff rock breaker spray
    stamp_pad(c, 32, 32, 6, 3, "coolwhite", 5)
    stamp_pad(c, 40, 32, 7, 3, "coolwhite", 4)
    stamp_pad(c, 35, 47, 5, 3, "coolwhite", 5)
    stamp_pad(c, 41, 49, 4, 2, "teal", 5)

    # 3/4 Emerald-Azure Plunge Pool at cliff foot (x=22..57, y=64..75)
    c.poly(
        [(24, 65), (55, 65), (58, 70), (52, 75), (27, 75), (21, 70)],
        lambda x, y: ("blue", 3 if y > 72 or x > 48 else 4),
    )
    c.poly([(28, 66), (50, 66), (52, 71), (27, 72)], lambda x, y: ("teal", 4 if x < 42 else 3))
    stamp_pad(c, 30, 65, 9, 4, "coolwhite", 5)
    stamp_pad(c, 40, 66, 8, 4, "coolwhite", 4)
    c.HL(27, 72, 11, "teal", 5)
    c.HL(41, 73, 9, "coolwhite", 4)
    # Front-left & front-right mossy pool rim boulders
    rock_mass(c, [(17, 68), (27, 68), (29, 72), (24, 75), (16, 73)], 4, mat="stone", top_t=5, front_t=3, seed=22)
    rock_mass(c, [(51, 68), (61, 68), (63, 72), (57, 75), (50, 73)], 4, mat="flagstone", top_t=4, front_t=2, seed=25)

    # Velvet cliff moss pads on upper & lower granite ledges
    for mx, my, mw, mh, mt in ((8, 30, 10, 5, 5), (22, 31, 8, 4, 4), (50, 29, 10, 5, 4), (61, 31, 9, 4, 3), (8, 54, 9, 4, 5), (58, 54, 9, 4, 4)):
        stamp_pad(c, mx, my, mw, mh, "moss", mt)
        stamp_pad(c, mx + 1, my, max(2, mw - 3), max(2, mh - 2), "foliage", min(6, mt + 1))

    # 3. Ancient Twisted Dragon-Spine Pine Trunk gripping left cliff & overhanging waterfall!
    # Rear shaded pine needle cushions behind upper limbs
    sculpt_tuft_lobe(c, 22, 22, 11, 6, main_mat="midori", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=31)
    sculpt_tuft_lobe(c, 50, 21, 11, 6, main_mat="midori", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=32)

    # Knotted cliff-gripping roots anchoring into left granite bluff (x=10..28, y=28..50)
    thick_limb(c, [(18, 32, 6), (13, 38, 5), (10, 46, 4), (9, 53, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(22, 33, 5), (25, 40, 4), (24, 49, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    # S-curved ancient pine main trunk rising from left bluff and sweeping dramatically right over the gorge!
    thick_limb(
        c,
        [(19, 33, 8), (15, 25, 7), (22, 18, 7), (35, 16, 6), (50, 18, 5), (62, 21, 4)],
        "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True,
    )
    # Upper crown vertical fork rising to sunlit left-center apex
    thick_limb(c, [(24, 18, 6), (27, 11, 5), (22, 8, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(37, 16, 5), (43, 10, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)

    # 4. Multi-Tiered Horizontal Wuxia Cliff-Pine Needle Pads (3/4 flat-topped emerald-jade shelves!)
    # Far-right overhanging welcoming bough shelf poised directly above waterfall mist!
    sculpt_tuft_lobe(c, 64, 21, 11, 5, main_mat="foliage", sec_mat="teal", accent_mat="green", top_t=5, mid_t=3, shd_t=1, seed=41)
    sculpt_tuft_lobe(c, 51, 20, 10, 5, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=42)
    # Left lower sweeping pine shelf
    sculpt_tuft_lobe(c, 12, 22, 10, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=43)
    # Mid-tier pine shelves
    sculpt_tuft_lobe(c, 36, 15, 11, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=44)
    sculpt_tuft_lobe(c, 19, 14, 11, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=45)
    sculpt_tuft_lobe(c, 48, 12, 10, 5, main_mat="foliage", sec_mat="midori", accent_mat="green", top_t=5, mid_t=3, shd_t=1, seed=46)
    # Sunlit top umbrella pine crown shelves (y=3..12)
    sculpt_tuft_lobe(c, 27, 7, 11, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=5, shd_t=2, seed=47)
    sculpt_tuft_lobe(c, 40, 8, 9, 4, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=6, mid_t=4, shd_t=1, seed=48)

    cleanup_confetti_and_selout(c, preserve_water=True)

    # 5. Grounded 2px opaque foot_shadow across cliff base & pool boulders
    c.foot_shadow(5, 73, 14, h=2, mat="ink", t=0)
    c.foot_shadow(16, 76, 48, h=2, mat="ink", t=0)
    c.foot_shadow(60, 73, 15, h=2, mat="ink", t=0)
    return c


def build_elder_crimson_plum(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-elder-crimson-plum (80x80): Massive gnarled darkwood crimson plum tree + stone sword stele."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Rear deep wine-crimson blossom pockets for rich 3D depth behind darkwood limbs
    sculpt_tuft_lobe(c, 22, 34, 12, 7, main_mat="maple", sec_mat="red", top_t=3, mid_t=2, shd_t=0, seed=101)
    sculpt_tuft_lobe(c, 55, 35, 12, 7, main_mat="maple", sec_mat="red", top_t=3, mid_t=1, shd_t=0, seed=102)
    sculpt_tuft_lobe(c, 39, 28, 13, 7, main_mat="maple", sec_mat="red", top_t=3, mid_t=2, shd_t=0, seed=103)

    # 2. Mossy forest floor mound & scattered crimson-pink fallen petal drifts around roots (y=62..75)
    stamp_pad(c, 12, 68, 16, 5, "moss", 3)
    stamp_pad(c, 14, 67, 10, 3, "moss", 4)
    stamp_pad(c, 31, 70, 22, 5, "moss", 3)
    stamp_pad(c, 52, 67, 18, 6, "moss", 2)

    # 3. Massive Gnarled Ancient Darkwood Trunk & Twisted Calligraphic Wuxia Boughs
    # Back flared roots
    thick_limb(c, [(31, 56, 6), (22, 64, 5), (14, 70, 4)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(43, 56, 6), (51, 64, 5), (58, 69, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # Sweeping crooked lateral boughs
    thick_limb(c, [(33, 45, 7), (21, 38, 6), (11, 33, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(42, 44, 7), (54, 37, 6), (65, 32, 4)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=0, horiz=True)
    thick_limb(c, [(36, 38, 6), (27, 26, 5), (20, 18, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(41, 38, 6), (48, 26, 5), (54, 19, 4)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    # Main ancient coiled trunk column (x=30..45, y=38..71) with dark hollow knot
    for y in range(39, 71):
        u = (y - 39) / 31.0
        twist = math.sin(u * 3.6) * 2.5
        flare = max(0.0, (u - 0.55) / 0.45) ** 1.4 * 5.0
        xl = int(round(31 + twist - flare * 0.6))
        xr = int(round(43 + twist + flare * 0.6))
        w = max(5, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            plate = h32(x // 2, y // 4, 77) % 3
            if fx < 0.24:
                c.P(x, y, "cedar" if plate == 0 else "wood", 4 if fx < 0.14 else 3)
            elif fx < 0.56:
                c.P(x, y, "wood", 3 if plate != 2 else 2)
            elif fx < 0.80:
                c.P(x, y, "darkwood", 3)
            else:
                c.P(x, y, "darkwood", 1)

    # Ancient hollow bark knot on front trunk (x=36..40, y=50..56) + front gripping dragon roots
    c.R(36, 50, 5, 6, "darkwood", 0)
    c.HL(36, 56, 4, "wood", 4)
    thick_limb(c, [(33, 60, 6), (27, 68, 5), (21, 73, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(38, 62, 5), (37, 73, 5)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1)
    thick_limb(c, [(42, 60, 6), (47, 68, 5), (50, 73, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # 4. Weathered 3/4 Sword Saint Stone Stele (`검성 석비`) nestled at front-right roots (x=54..68, y=47..72)
    # Plinth base
    c.box3(53, 65, 16, 3, 5, "flagstone", tt=4, ft=2, seed=81)
    # Upright 3/4 carved granite tablet (top plane 4px + front face 16px)
    c.box3(55, 47, 12, 4, 15, "stone", tt=5, ft=3, seed=82)
    c.R(56, 46, 10, 2, "stone", 5)  # rounded-stepped tablet cap
    # Engraved vermilion sword glyph & seal strokes on stele front face
    c.VL(60, 52, 10, "red", 4)
    c.VL(61, 52, 10, "maple", 2)
    c.HL(58, 54, 6, "red", 4)
    c.R(59, 61, 3, 2, "aka", 5)
    stamp_pad(c, 54, 46, 6, 3, "moss", 4)
    stamp_pad(c, 62, 63, 6, 3, "moss", 3)

    # 5. Multi-Tiered Crimson & Luminous Pink Plum Blossom Canopy Shelves (stepped 3D cloud-tufts!)
    # Lower lateral blossom boughs (wide wings at y=28..42)
    sculpt_tuft_lobe(c, 12, 33, 10, 6, main_mat="red", sec_mat="pink", accent_mat="maple", top_t=5, mid_t=3, shd_t=1, seed=111)
    sculpt_tuft_lobe(c, 66, 33, 10, 6, main_mat="red", sec_mat="maple", accent_mat="pink", top_t=4, mid_t=3, shd_t=1, seed=112)
    sculpt_tuft_lobe(c, 28, 35, 11, 6, main_mat="red", sec_mat="pink", accent_mat="cream", top_t=5, mid_t=3, shd_t=1, seed=113)
    sculpt_tuft_lobe(c, 49, 36, 11, 6, main_mat="red", sec_mat="maple", accent_mat="pink", top_t=4, mid_t=3, shd_t=1, seed=114)

    # Mid-tier luxuriant crimson-pink shelves (y=17..30)
    sculpt_tuft_lobe(c, 18, 23, 12, 7, main_mat="red", sec_mat="pink", accent_mat="cream", top_t=5, mid_t=4, shd_t=1, seed=115)
    sculpt_tuft_lobe(c, 58, 24, 12, 7, main_mat="red", sec_mat="pink", accent_mat="maple", top_t=5, mid_t=3, shd_t=1, seed=116)
    sculpt_tuft_lobe(c, 38, 24, 13, 7, main_mat="red", sec_mat="pink", accent_mat="cream", top_t=5, mid_t=4, shd_t=1, seed=117)

    # Upper sunlit imperial plum crown (bright pink & cream-kissed blossom crests, y=4..19)
    sculpt_tuft_lobe(c, 25, 13, 11, 6, main_mat="pink", sec_mat="red", accent_mat="cream", top_t=5, mid_t=4, shd_t=2, seed=118)
    sculpt_tuft_lobe(c, 49, 14, 11, 6, main_mat="red", sec_mat="pink", accent_mat="cream", top_t=5, mid_t=3, shd_t=1, seed=119)
    sculpt_tuft_lobe(c, 37, 8, 11, 5, main_mat="pink", sec_mat="red", accent_mat="cream", top_t=5, mid_t=4, shd_t=2, seed=120)

    # Crisp 3x2 cream-pink sunlit plum blossom clusters on upper-left shelves & fallen petal drifts on ground
    for bx, by in ((21, 10), (33, 6), (14, 20), (34, 21), (46, 11)):
        stamp_pad(c, bx, by, 3, 2, "pink", 5)
        c.P(bx + 1, by, "cream", 6)
    for px, py, pm, pt in ((10, 71, "red", 4), (16, 73, "pink", 5), (27, 74, "red", 4), (43, 73, "pink", 4), (54, 71, "red", 4), (66, 70, "pink", 4)):
        stamp_pad(c, px, py, 4, 2, pm, pt)

    cleanup_confetti_and_selout(c)

    # 6. Grounded 2px opaque foot_shadow
    c.foot_shadow(11, 73, 16, h=2, mat="ink", t=0)
    c.foot_shadow(20, 75, 34, h=2, mat="ink", t=0)
    c.foot_shadow(53, 71, 17, h=2, mat="ink", t=0)
    return c


def build_grove_jade_bamboo(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-grove-jade-bamboo (80x64): Dense 9-culm emerald-jade bamboo stand + mossy Taihu stone."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Rear shaded bamboo foliage wall pockets (deep misty celadon-emerald depth)
    for rx, ry, sd in ((16, 22, 201), (34, 20, 202), (52, 21, 203), (66, 23, 204)):
        sculpt_tuft_lobe(c, rx, ry, 10, 6, main_mat="foliage", sec_mat="teal", top_t=3, mid_t=2, shd_t=0, seed=sd)

    # Mossy Jiangnan forest floor cushions across staggered Y depths (y=50..60)
    stamp_pad(c, 6, 53, 24, 6, "moss", 3)
    stamp_pad(c, 28, 52, 24, 6, "moss", 3)
    stamp_pad(c, 50, 54, 24, 6, "moss", 2)
    stamp_pad(c, 10, 52, 12, 3, "moss", 4)

    # 2. Back-row 4 Bamboo Culms (darker celadon-jade, grounded higher at y=52..54)
    back_culms = [
        ([(14, 53), (13, 36), (11, 18)], 3, 21),
        ([(31, 52), (31, 34), (30, 15)], 4, 22),
        ([(48, 52), (49, 34), (50, 16)], 4, 23),
        ([(64, 54), (65, 36), (67, 19)], 3, 24),
    ]
    for pts, w, sd in back_culms:
        draw_bamboo_culm(
            c, pts, width=w,
            mat_lit="teal", mat_mid="foliage", mat_shd="foliage", node_mat="green",
            lit_t=4, mid_t=3, shd_t=1, node_pitch=7, seed=sd,
        )

    # 3. Sculpted Perforated 3/4 Mossy Taihu Garden Stone (`태호석`, x=33..51, y=41..58)
    rock_mass(c, [(34, 41), (47, 40), (51, 45), (48, 49), (35, 49), (32, 45)], 9, mat="stone", top_t=5, front_t=3, seed=33)
    # Characteristic Taihu stone hollow aperture window (dark stone soffit + background moss glimpse)
    c.R(40, 49, 5, 5, "stone", 1)
    c.R(41, 50, 3, 3, "foliage", 1)
    c.HL(40, 54, 4, "stone", 5)  # lit bottom sill of Taihu window
    stamp_pad(c, 35, 40, 9, 4, "moss", 5)
    stamp_pad(c, 36, 40, 5, 2, "green", 4)

    # 4. Front-row 5 Crisp Jointed Emerald-Jade Bamboo Culms (total = 9 culms, grounded y=56..59)
    front_culms = [
        ([(9, 57), (8, 38), (6, 20)], 4, 31),
        ([(21, 58), (20, 38), (19, 14)], 5, 32),
        ([(30, 59), (29, 39), (28, 12)], 4, 33),
        ([(54, 58), (55, 38), (56, 14)], 5, 34),
        ([(70, 57), (71, 39), (73, 21)], 4, 35),
    ]
    for pts, w, sd in front_culms:
        draw_bamboo_culm(
            c, pts, width=w,
            mat_lit="green", mat_mid="foliage", mat_shd="foliage", node_mat="green",
            lit_t=5, mid_t=4, shd_t=1, node_pitch=7, seed=sd,
        )

    # Young brown-sheathed bamboo shoots at culm bases
    draw_bamboo_shoot(c, 15, 58, h=7, bright=True)
    draw_bamboo_shoot(c, 26, 59, h=6, bright=True)
    draw_bamboo_shoot(c, 61, 58, h=7, bright=False)

    # 5. Layered Feathery Jade Bamboo Leaf Shelves across Upper Canopy (y=2..30)
    # Mid-canopy feathery shelves
    stamp_bamboo_spray(c, 11, 24, scale=2, main_mat="foliage", hi_mat="green", acc_mat="teal", top_t=5, mid_t=4, shd_t=1, seed=211)
    stamp_bamboo_spray(c, 27, 23, scale=2, main_mat="foliage", hi_mat="green", acc_mat="lawn", top_t=5, mid_t=4, shd_t=1, seed=212)
    stamp_bamboo_spray(c, 45, 22, scale=2, main_mat="foliage", hi_mat="green", acc_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=213)
    stamp_bamboo_spray(c, 66, 24, scale=2, main_mat="foliage", hi_mat="teal", acc_mat="green", top_t=4, mid_t=3, shd_t=1, seed=214)

    # Upper sunlit emerald-jade bamboo canopy crown
    stamp_bamboo_spray(c, 17, 13, scale=2, main_mat="foliage", hi_mat="green", acc_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=215)
    stamp_bamboo_spray(c, 36, 11, scale=2, main_mat="foliage", hi_mat="green", acc_mat="teal", top_t=6, mid_t=5, shd_t=1, seed=216)
    stamp_bamboo_spray(c, 56, 13, scale=2, main_mat="foliage", hi_mat="green", acc_mat="teal", top_t=5, mid_t=4, shd_t=1, seed=217)
    stamp_bamboo_spray(c, 26, 7, scale=1, main_mat="green", hi_mat="green", acc_mat="foliage", top_t=5, mid_t=4, shd_t=2, seed=218)
    stamp_bamboo_spray(c, 47, 8, scale=1, main_mat="foliage", hi_mat="green", acc_mat="teal", top_t=6, mid_t=4, shd_t=1, seed=219)

    cleanup_confetti_and_selout(c)

    # 6. Grounded 2px opaque foot_shadow
    c.foot_shadow(6, 59, 68, h=2, mat="ink", t=0)
    return c


def build_arch_bamboo_plum(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-arch-bamboo-plum (80x64): Walkable canyon archway of jade bamboo & blooming pink peach/plum.

    MANDATORY WALKABILITY RULE:
      Middle columns x=18..61 MUST stay 100% transparent in the lower half (y=32..63)!
    """
    c = MaterialCanvas(80, 64, ramps)

    # 1. Left Canyon Pillar (x=1..17, y=24..61): Mossy cliff boulder + 3 arching jade bamboo culms
    rock_mass(c, [(2, 45), (14, 44), (17, 49), (14, 53), (2, 51)], 8, mat="stone", top_t=5, front_t=3, seed=51)
    stamp_pad(c, 3, 44, 10, 4, "moss", 5)
    draw_bamboo_shoot(c, 13, 59, h=6, bright=True)

    # 3 jointed jade bamboo culms rising inside x<=17 for y>=32, then arching right across y=10..30!
    draw_bamboo_culm(
        c, [(6, 58), (6, 40), (9, 28), (18, 19), (32, 13), (44, 12)],
        width=4, mat_lit="green", mat_mid="foliage", mat_shd="foliage", node_mat="green",
        lit_t=5, mid_t=4, shd_t=1, node_pitch=6, seed=61,
    )
    draw_bamboo_culm(
        c, [(11, 59), (11, 39), (14, 29), (25, 20), (38, 16)],
        width=4, mat_lit="green", mat_mid="foliage", mat_shd="foliage", node_mat="teal",
        lit_t=5, mid_t=3, shd_t=1, node_pitch=7, seed=62,
    )
    draw_bamboo_culm(
        c, [(15, 57), (15, 36), (17, 29), (28, 22)],
        width=3, mat_lit="teal", mat_mid="foliage", mat_shd="foliage", node_mat="green",
        lit_t=4, mid_t=3, shd_t=1, node_pitch=6, seed=63,
    )

    # 2. Right Canyon Pillar (x=62..78, y=24..61): Mossy boulder + gnarled blooming peach-plum trunk
    rock_mass(c, [(63, 46), (75, 45), (78, 50), (74, 54), (63, 52)], 8, mat="flagstone", top_t=4, front_t=2, seed=52)
    stamp_pad(c, 65, 45, 9, 4, "moss", 4)
    # Crooked cedar/darkwood peach-plum trunk staying strictly in x>=64 for y>=32, sweeping left overhead!
    thick_limb(
        c,
        [(70, 59, 6), (68, 45, 6), (66, 33, 5), (58, 23, 5), (45, 16, 4), (34, 15, 3)],
        "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1,
    )
    thick_limb(c, [(71, 53, 5), (75, 59, 4)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=0)
    thick_limb(c, [(67, 34, 4), (73, 24, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    # Fallen pink petals on right pillar base (strictly x>=63)
    stamp_pad(c, 64, 58, 4, 2, "pink", 5)
    stamp_pad(c, 73, 59, 4, 2, "red", 4)

    # 3. Overhead Interlacing Bamboo & Peach-Plum Living Arch Canopy (strictly y=2..30!)
    # Rear arch soffit foliage/blossom pockets
    sculpt_tuft_lobe(c, 26, 21, 9, 5, main_mat="foliage", sec_mat="teal", top_t=4, mid_t=2, shd_t=0, seed=301)
    sculpt_tuft_lobe(c, 53, 21, 9, 5, main_mat="red", sec_mat="maple", top_t=4, mid_t=2, shd_t=0, seed=302)

    # Left-to-center emerald-jade bamboo leaf shelves (y=3..29)
    sculpt_tuft_lobe(c, 10, 22, 8, 5, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=6, mid_t=4, shd_t=1, seed=303)
    sculpt_tuft_lobe(c, 18, 13, 10, 5, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=304)
    sculpt_tuft_lobe(c, 31, 9, 10, 5, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=6, mid_t=5, shd_t=1, seed=305)

    # Right-to-center luminous pink peach & crimson plum blossom shelves (y=3..29)
    sculpt_tuft_lobe(c, 69, 22, 8, 5, main_mat="pink", sec_mat="red", accent_mat="cream", top_t=5, mid_t=3, shd_t=1, seed=306)
    sculpt_tuft_lobe(c, 60, 14, 10, 5, main_mat="pink", sec_mat="red", accent_mat="cream", top_t=5, mid_t=4, shd_t=1, seed=307)
    sculpt_tuft_lobe(c, 46, 10, 10, 5, main_mat="pink", sec_mat="cream", accent_mat="red", top_t=5, mid_t=4, shd_t=1, seed=308)
    # Center keystone blossom-meets-bamboo crest (y=4..14)
    sculpt_tuft_lobe(c, 39, 8, 8, 4, main_mat="pink", sec_mat="red", accent_mat="cream", top_t=5, mid_t=4, shd_t=1, seed=309)
    stamp_pad(c, 36, 6, 4, 2, "cream", 6)
    stamp_pad(c, 56, 10, 4, 2, "cream", 6)

    # Outer pillar accent tufts on lower flanks (strictly x<=16 on left, x>=63 on right)
    sculpt_tuft_lobe(c, 8, 33, 6, 4, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=310)
    sculpt_tuft_lobe(c, 71, 33, 6, 4, main_mat="pink", sec_mat="red", top_t=5, mid_t=3, shd_t=1, seed=311)

    # Enforce strict walkable lower-half arch opening: x=18..61, y=32..63 completely clear!
    c.R(18, 32, 44, 32, None)

    cleanup_confetti_and_selout(c)
    c.R(18, 32, 44, 32, None)

    # 4. Separate left & right pillar foot_shadows (leaving x=18..61 open!)
    c.foot_shadow(2, 60, 15, h=2, mat="ink", t=0)
    c.foot_shadow(63, 60, 15, h=2, mat="ink", t=0)
    return c


def build_tree_jade_bamboo(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-tree-jade-bamboo (48x64): Crisp 3/4 cluster of 4 jointed jade-green bamboo stalks + shoots."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Rear shaded bamboo leaf pocket
    sculpt_tuft_lobe(c, 24, 21, 12, 6, main_mat="foliage", sec_mat="teal", top_t=3, mid_t=2, shd_t=0, seed=401)

    # 2. Mossy forest stone & earth base cushion (x=9..39, y=50..59)
    rock_mass(c, [(10, 50), (20, 49), (23, 53), (19, 56), (9, 54)], 4, mat="stone", top_t=5, front_t=3, seed=402)
    stamp_pad(c, 12, 52, 24, 6, "moss", 3)
    stamp_pad(c, 13, 50, 11, 4, "moss", 5)
    stamp_pad(c, 25, 53, 12, 5, "moss", 4)

    # 3. 4 Crisp Jointed Jade-Green Bamboo Stalks (varied lean, thickness, and staggered Y bases)
    # Back-left & back-right slender culms
    draw_bamboo_culm(
        c, [(17, 55), (16, 38), (13, 19)],
        width=3, mat_lit="teal", mat_mid="foliage", mat_shd="foliage", node_mat="green",
        lit_t=4, mid_t=3, shd_t=1, node_pitch=7, seed=411,
    )
    draw_bamboo_culm(
        c, [(31, 55), (32, 38), (34, 20)],
        width=3, mat_lit="teal", mat_mid="foliage", mat_shd="foliage", node_mat="green",
        lit_t=4, mid_t=3, shd_t=1, node_pitch=7, seed=412,
    )
    # Front-left hero culm & front-center-right culm
    draw_bamboo_culm(
        c, [(21, 58), (20, 38), (19, 13)],
        width=4, mat_lit="green", mat_mid="foliage", mat_shd="foliage", node_mat="green",
        lit_t=5, mid_t=4, shd_t=1, node_pitch=7, seed=413,
    )
    draw_bamboo_culm(
        c, [(27, 58), (27, 39), (28, 15)],
        width=4, mat_lit="green", mat_mid="foliage", mat_shd="foliage", node_mat="teal",
        lit_t=5, mid_t=4, shd_t=1, node_pitch=6, seed=414,
    )

    # 2 Chunky young brown-sheathed bamboo shoots at root base
    draw_bamboo_shoot(c, 15, 58, h=7, bright=True)
    draw_bamboo_shoot(c, 33, 58, h=6, bright=False)

    # 4. Stepped Feathery Jade Leaf-Tuft Shelves (y=3..31)
    stamp_bamboo_spray(c, 13, 24, scale=1, main_mat="foliage", hi_mat="green", acc_mat="lawn", top_t=5, mid_t=4, shd_t=1, seed=421)
    stamp_bamboo_spray(c, 34, 25, scale=1, main_mat="foliage", hi_mat="teal", acc_mat="green", top_t=4, mid_t=3, shd_t=1, seed=422)
    stamp_bamboo_spray(c, 23, 22, scale=1, main_mat="foliage", hi_mat="green", acc_mat="teal", top_t=5, mid_t=4, shd_t=1, seed=423)

    stamp_bamboo_spray(c, 16, 14, scale=1, main_mat="foliage", hi_mat="green", acc_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=424)
    stamp_bamboo_spray(c, 31, 15, scale=1, main_mat="foliage", hi_mat="green", acc_mat="teal", top_t=5, mid_t=4, shd_t=1, seed=425)
    stamp_bamboo_spray(c, 23, 8, scale=1, main_mat="foliage", hi_mat="green", acc_mat="lawn", top_t=6, mid_t=5, shd_t=2, seed=426)

    cleanup_confetti_and_selout(c)

    # 5. Grounded 2px opaque foot_shadow
    c.foot_shadow(10, 59, 28, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "mu-w05-elder-waterfall-pine": build_elder_waterfall_pine,
        "mu-w05-elder-crimson-plum": build_elder_crimson_plum,
        "mu-w05-grove-jade-bamboo": build_grove_jade_bamboo,
        "mu-w05-arch-bamboo-plum": build_arch_bamboo_plum,
        "mu-w05-tree-jade-bamboo": build_tree_jade_bamboo,
    }
    for sprite_id, fn in builders.items():
        canvas = fn(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
