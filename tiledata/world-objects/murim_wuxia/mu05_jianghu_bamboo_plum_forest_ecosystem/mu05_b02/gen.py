#!/usr/bin/env python3
"""MU05 mu05_b02 generator — Murim Wuxia Signature Trees (5 items).

Items (5):
  1. mu-w05-tree-black-bamboo    (48x64) — Dark-charcoal ink-bamboo culms + emerald-teal leaves + pale stone
  2. mu-w05-tree-red-plum        (64x64) — Asymmetric crooked dark trunk + crimson-pink plum blossom shelves
  3. mu-w05-tree-peach-blossom   (64x64) — Luminous soft-pink & cream peach blossom canopy + cedar bark
  4. mu-w05-tree-cliff-pine      (64x64) — Sweeping horizontal-bough mountain pine gripping blue-grey cliff rock
  5. mu-w05-tree-jiangnan-willow (64x64) — Drooping jade-green willow curtains over gnarly darkwood buttresses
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
        x1, y1 = pts[idx + 1][0], pts[idx + 1][1]
        w1 = pts[idx + 1][2]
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
    """Faceted 3/4 Jianghu granite block with 35-45% top plane, sunlit bevel, & striated cliff face."""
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

    canopy_mats = {"foliage", "green", "moss", "midori", "teal", "lawn", "red", "maple", "pink", "cream", "coolwhite"}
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
    mat_lit: str = "kuro",
    mat_mid: str = "kuro",
    mat_shd: str = "kuro",
    node_mat: str = "coolwhite",
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    node_t: int = 4,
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
            nmax = c.ramp_len(node_mat) - 1
            c.HL(xl, ny, max(2, w - 1), node_mat, min(nmax, node_t))
            c.P(xl + w - 1, ny, mat_shd, max(0, shd_t))
            if ny + 1 in x_by_y:
                xl2, w2 = x_by_y[ny + 1]
                c.HL(xl2, ny + 1, w2, mat_shd, max(0, shd_t))


def cleanup_confetti_and_selout(c: MaterialCanvas) -> None:
    """Seal 1px pinholes, merge isolated 1px confetti, and apply Derek Yu v3.1 directional sel-out."""
    snap0 = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(1, c.h - 1):
        for x in range(1, c.w - 1):
            if snap0[y][x] is None:
                orth = [snap0[y + dy][x + dx] for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                valid = [nb for nb in orth if nb is not None]
                if len(valid) == 4:
                    best = max(set(valid), key=valid.count)
                    c.P(x, y, best[0], best[1])

    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] == "ink":
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) >= 3 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    crown_mats = {"foliage", "green", "moss", "midori", "teal", "lawn", "red", "maple", "pink", "cream", "coolwhite"}
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] == "ink":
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


def build_tree_black_bamboo(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-tree-black-bamboo (48x64): 3/4 dark-charcoal ink-bamboo culms + emerald-teal leaves + pale stone."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Rear shaded celadon-teal bamboo leaf pocket
    sculpt_tuft_lobe(c, 24, 21, 12, 6, main_mat="teal", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=11)

    # 2. Sculpted Pale Blue-Grey Scholar Stone & Moss Base (x=8..40, y=47..59)
    rock_mass(c, [(23, 47), (36, 46), (40, 51), (36, 55), (24, 54)], 5, mat="stone", top_t=6, front_t=4, seed=12)
    rock_mass(c, [(8, 50), (20, 49), (23, 53), (18, 56), (7, 54)], 4, mat="coolwhite", top_t=4, front_t=2, seed=13)
    stamp_pad(c, 11, 53, 25, 5, "moss", 3)
    stamp_pad(c, 26, 46, 8, 3, "moss", 5)

    # 3. 4 Crisp Dark-Charcoal Ink-Bamboo (`오죽`) Culms with Pale Silver-White Node Rings!
    draw_bamboo_culm(
        c, [(15, 55), (14, 38), (11, 19)],
        width=3, mat_lit="ibushi", mat_mid="kuro", mat_shd="kuro", node_mat="kuro",
        lit_t=4, mid_t=2, shd_t=0, node_t=6, node_pitch=7, seed=21,
    )
    draw_bamboo_culm(
        c, [(32, 55), (33, 38), (35, 20)],
        width=3, mat_lit="ibushi", mat_mid="kuro", mat_shd="kuro", node_mat="kuro",
        lit_t=4, mid_t=2, shd_t=0, node_t=6, node_pitch=7, seed=22,
    )
    draw_bamboo_culm(
        c, [(20, 58), (19, 38), (18, 13)],
        width=4, mat_lit="kuro", mat_mid="kuro", mat_shd="kuro", node_mat="coolwhite",
        lit_t=5, mid_t=2, shd_t=0, node_t=4, node_pitch=7, seed=23,
    )
    draw_bamboo_culm(
        c, [(27, 58), (27, 39), (28, 15)],
        width=4, mat_lit="kuro", mat_mid="kuro", mat_shd="kuro", node_mat="coolwhite",
        lit_t=5, mid_t=2, shd_t=0, node_t=4, node_pitch=6, seed=24,
    )

    # Dark charcoal bamboo shoot with pale silver sheath edge
    for dy in range(6):
        py = 58 - dy
        w = 2 if dy >= 4 else 3
        c.HL(14, py, w, "kuro", 4 if dy % 2 == 0 else 2)
        c.P(14, py, "coolwhite", 4 if dy >= 4 else 3)

    # 4. Vivid Emerald-Teal Upper Leaf Clusters (`teal` + `foliage` + `green`, y=3..30)
    for cx, cy, rx, ry, m1, m2, acc, tt, mt, st, sd in (
        (12, 24, 8, 5, "teal", "foliage", "green", 5, 3, 1, 31),
        (35, 25, 8, 5, "foliage", "teal", "green", 4, 3, 1, 32),
        (23, 22, 9, 5, "teal", "foliage", "green", 5, 4, 1, 33),
        (16, 14, 9, 5, "teal", "green", "foliage", 5, 4, 1, 34),
        (31, 15, 8, 5, "teal", "foliage", "green", 5, 3, 1, 35),
        (23, 8, 9, 5, "teal", "green", "foliage", 5, 4, 2, 36),
    ):
        sculpt_tuft_lobe(c, cx, cy, rx, ry, main_mat=m1, sec_mat=m2, accent_mat=acc, top_t=tt, mid_t=mt, shd_t=st, seed=sd)

    # Crisp feathery drooping blade tips
    stamp_pad(c, 5, 25, 4, 2, "teal", 5)
    stamp_pad(c, 39, 26, 4, 2, "foliage", 3)
    stamp_pad(c, 19, 4, 5, 2, "teal", 5)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(8, 59, 32, h=2, mat="ink", t=0)
    return c


def build_tree_red_plum(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-tree-red-plum (64x64): Asymmetric crooked dark trunk + crimson-and-pink plum blossom shelves."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Rear wine-crimson blossom shadow pockets
    sculpt_tuft_lobe(c, 19, 27, 10, 6, main_mat="maple", sec_mat="red", top_t=3, mid_t=2, shd_t=0, seed=101)
    sculpt_tuft_lobe(c, 45, 25, 10, 6, main_mat="maple", sec_mat="red", top_t=3, mid_t=1, shd_t=0, seed=102)

    # 2. Mossy root rock & fallen crimson petals at crooked base (y=50..59)
    rock_mass(c, [(13, 49), (24, 48), (27, 52), (22, 56), (12, 54)], 4, mat="stone", top_t=5, front_t=3, seed=103)
    stamp_pad(c, 14, 48, 8, 3, "moss", 5)
    stamp_pad(c, 22, 54, 24, 5, "moss", 3)

    # 3. Asymmetric Calligraphic Crooked Darkwood Trunk (leans right from root, then sweeps sharply left!)
    thick_limb(
        c,
        [(26, 57, 7), (32, 48, 7), (37, 39, 6), (31, 29, 5), (21, 20, 4)],
        "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=0,
    )
    # Angular right-sweeping bough & lower-left counter-bough
    thick_limb(c, [(36, 38, 5), (47, 31, 4), (54, 27, 3)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=0, horiz=True)
    thick_limb(c, [(31, 41, 4), (19, 34, 4), (11, 30, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(32, 29, 4), (40, 18, 4)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    # Gripping gnarled roots
    thick_limb(c, [(25, 54, 5), (19, 58, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(29, 54, 5), (36, 58, 4), (42, 59, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # 4. Stepped Asymmetric Crimson-and-Pink Plum Blossom Tuft Shelves
    sculpt_tuft_lobe(c, 12, 29, 9, 5, main_mat="red", sec_mat="pink", accent_mat="maple", top_t=5, mid_t=3, shd_t=1, seed=111)
    sculpt_tuft_lobe(c, 52, 27, 9, 5, main_mat="red", sec_mat="maple", accent_mat="pink", top_t=4, mid_t=3, shd_t=1, seed=112)
    sculpt_tuft_lobe(c, 31, 29, 10, 5, main_mat="red", sec_mat="pink", accent_mat="cream", top_t=5, mid_t=3, shd_t=1, seed=113)

    sculpt_tuft_lobe(c, 19, 19, 11, 6, main_mat="red", sec_mat="pink", accent_mat="cream", top_t=5, mid_t=4, shd_t=1, seed=114)
    sculpt_tuft_lobe(c, 43, 19, 11, 6, main_mat="red", sec_mat="pink", accent_mat="maple", top_t=5, mid_t=3, shd_t=1, seed=115)
    sculpt_tuft_lobe(c, 28, 11, 11, 6, main_mat="pink", sec_mat="red", accent_mat="cream", top_t=5, mid_t=4, shd_t=2, seed=116)
    sculpt_tuft_lobe(c, 39, 11, 9, 5, main_mat="red", sec_mat="pink", accent_mat="cream", top_t=5, mid_t=4, shd_t=1, seed=117)

    # Bright cream-pink blossom bud highlights & fallen petals
    for bx, by in ((23, 8), (14, 16), (36, 9)):
        stamp_pad(c, bx, by, 3, 2, "pink", 5)
        c.P(bx + 1, by, "cream", 6)
    for px, py, pm in ((11, 57, "red"), (28, 58, "pink"), (44, 57, "red")):
        stamp_pad(c, px, py, 4, 2, pm, 4)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(12, 59, 36, h=2, mat="ink", t=0)
    return c


def build_tree_peach_blossom(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-tree-peach-blossom (64x64): Luminous soft-pink & cream peach blossom canopy + warm cedar bark."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Rear warm rose-pink blossom pockets + fresh spring green leaf peeks
    sculpt_tuft_lobe(c, 20, 26, 10, 6, main_mat="pink", sec_mat="red", top_t=3, mid_t=2, shd_t=0, seed=201)
    sculpt_tuft_lobe(c, 44, 26, 10, 6, main_mat="pink", sec_mat="red", top_t=3, mid_t=1, shd_t=0, seed=202)

    # 2. Lush spring grass/moss cushion & soft pink petal drift around warm cedar roots
    stamp_pad(c, 15, 53, 34, 6, "moss", 4)
    stamp_pad(c, 18, 52, 14, 3, "green", 4)

    # 3. Warm Cedar & Floorwood Peach Trunk with Graceful Forked Boughs
    thick_limb(c, [(29, 39, 5), (19, 30, 4), (12, 25, 3)], "cedar", "floorwood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(35, 39, 5), (45, 31, 4), (52, 26, 3)], "floorwood", "wood", "wood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    for y in range(35, 57):
        u = (y - 35) / 21.0
        flare = max(0.0, (u - 0.52) / 0.48) ** 1.3 * 3.5
        xl = int(round(28 - flare))
        xr = int(round(36 + flare))
        w = max(5, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            if fx < 0.28:
                c.P(x, y, "cedar", 5 if fx < 0.15 else 4)
            elif fx < 0.62:
                c.P(x, y, "floorwood", 4 if (x + y // 3) % 2 == 0 else 3)
            else:
                c.P(x, y, "wood", 2 if fx < 0.84 else 1)

    thick_limb(c, [(28, 51, 5), (22, 57, 4), (17, 58, 3)], "cedar", "floorwood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(32, 52, 4), (32, 58, 4)], "floorwood", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(36, 51, 5), (42, 57, 4), (46, 58, 3)], "floorwood", "wood", "wood", lit_t=3, mid_t=2, shd_t=1)

    # 4. Luminous Soft-Pink & Cream Peach Blossom Cloud Canopy (`도화원 만개`)
    sculpt_tuft_lobe(c, 12, 25, 9, 6, main_mat="pink", sec_mat="cream", accent_mat="red", top_t=5, mid_t=4, shd_t=1, seed=211)
    sculpt_tuft_lobe(c, 52, 26, 9, 6, main_mat="pink", sec_mat="red", accent_mat="cream", top_t=5, mid_t=3, shd_t=1, seed=212)
    sculpt_tuft_lobe(c, 32, 27, 12, 6, main_mat="pink", sec_mat="cream", accent_mat="red", top_t=5, mid_t=4, shd_t=1, seed=213)

    # Tender spring emerald leaf shoots peeking at canopy edges
    stamp_pad(c, 7, 29, 4, 2, "green", 4)
    stamp_pad(c, 53, 30, 4, 2, "foliage", 4)
    stamp_pad(c, 22, 31, 4, 2, "green", 4)

    sculpt_tuft_lobe(c, 19, 16, 11, 6, main_mat="pink", sec_mat="cream", accent_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, seed=214)
    sculpt_tuft_lobe(c, 45, 17, 11, 6, main_mat="pink", sec_mat="cream", accent_mat="red", top_t=5, mid_t=4, shd_t=1, seed=215)
    sculpt_tuft_lobe(c, 32, 16, 11, 6, main_mat="pink", sec_mat="cream", accent_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, seed=216)

    sculpt_tuft_lobe(c, 26, 9, 10, 5, main_mat="cream", sec_mat="pink", accent_mat="coolwhite", top_t=6, mid_t=5, shd_t=3, seed=217)
    sculpt_tuft_lobe(c, 38, 10, 10, 5, main_mat="pink", sec_mat="cream", accent_mat="red", top_t=5, mid_t=4, shd_t=2, seed=218)

    # Soft pink & cream petal drift at roots
    for px, py, pm, pt in ((12, 56, "pink", 5), (19, 58, "cream", 6), (26, 57, "pink", 5), (37, 58, "pink", 5), (46, 56, "pink", 4)):
        stamp_pad(c, px, py, 4, 2, pm, pt)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(13, 59, 38, h=2, mat="ink", t=0)
    return c


def build_tree_cliff_pine(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-tree-cliff-pine (64x64): Sweeping horizontal-bough welcoming pine gripping blue-grey cliff rock."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Sculpted Blue-Grey Granite Cliff Outcrop on Right-Center Base (x=24..59, y=34..59)
    rock_mass(c, [(30, 34), (49, 33), (58, 39), (54, 45), (34, 45), (27, 39)], 14, mat="kawara", top_t=5, front_t=3, seed=301)
    rock_mass(c, [(21, 46), (36, 45), (40, 50), (35, 54), (20, 52)], 6, mat="stone", top_t=5, front_t=3, seed=302)
    rock_cleft(c, [(43, 44), (42, 56)], "kawara")
    stamp_pad(c, 32, 33, 12, 4, "moss", 5)
    stamp_pad(c, 23, 45, 9, 4, "moss", 4)

    # 2. Rear shaded pine needle cushions
    sculpt_tuft_lobe(c, 22, 23, 10, 5, main_mat="midori", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=303)
    sculpt_tuft_lobe(c, 45, 20, 9, 5, main_mat="midori", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=304)

    # 3. Wind-Sculpted Cedar/Wood Pine Trunk Clamping Cliff Rock & Sweeping Horizontally Left! (`영객송`)
    # Exposed surface roots clamping over the cliff bevel & rock face
    thick_limb(c, [(41, 35, 5), (36, 42, 4), (34, 51, 4), (32, 58, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(45, 35, 5), (50, 42, 4), (52, 53, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    # Main trunk rising from rock at x=42, bending up to crown & throwing grand horizontal welcoming bough left!
    thick_limb(c, [(42, 36, 7), (44, 27, 6), (40, 18, 5), (35, 11, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(
        c,
        [(42, 26, 6), (31, 24, 5), (19, 25, 4), (9, 27, 3)],
        "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True,
    )
    thick_limb(c, [(43, 22, 4), (53, 19, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    # 4. Flat-Topped Layered 3/4 Emerald-Jade Mountain Pine Needle Pads
    # Grand welcoming left horizontal bough shelves (x=2..33, y=19..31)
    sculpt_tuft_lobe(c, 10, 25, 9, 5, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=6, mid_t=4, shd_t=1, seed=311)
    sculpt_tuft_lobe(c, 23, 23, 10, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=312)
    # Right counter-balance bough pad
    sculpt_tuft_lobe(c, 53, 18, 9, 5, main_mat="foliage", sec_mat="midori", accent_mat="green", top_t=5, mid_t=3, shd_t=1, seed=313)
    # Mid & upper sculpted pine crown tiers (y=4..19)
    sculpt_tuft_lobe(c, 35, 16, 10, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=314)
    sculpt_tuft_lobe(c, 25, 11, 9, 4, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=5, shd_t=2, seed=315)
    sculpt_tuft_lobe(c, 39, 9, 10, 5, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=6, mid_t=4, shd_t=1, seed=316)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(20, 59, 38, h=2, mat="ink", t=0)
    return c


def build_tree_jiangnan_willow(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-tree-jiangnan-willow (64x64): Drooping jade-green willow curtains over gnarly darkwood buttresses."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Rear shaded inner willow curtain skirt (creates deep 3D dome hollow around trunk!)
    for vx, vy, vh in ((11, 22, 23), (16, 20, 24), (21, 21, 20), (42, 21, 21), (47, 20, 25), (52, 22, 23)):
        for dy in range(vh):
            sway = (dy // 5) % 2
            c.R(vx - sway, vy + dy, 3, 1, "foliage", 1 if dy > 6 else 0)

    # 2. Waterside Mossy Stone & Gnarly Darkwood Root Buttresses (y=30..59)
    rock_mass(c, [(38, 50), (49, 49), (52, 53), (47, 57), (37, 55)], 4, mat="stone", top_t=5, front_t=3, seed=401)
    stamp_pad(c, 16, 54, 28, 5, "moss", 3)
    stamp_pad(c, 40, 49, 8, 3, "moss", 4)

    # Winding gnarly darkwood willow trunk & arching fountain boughs
    thick_limb(c, [(29, 36, 5), (19, 24, 4), (11, 20, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(35, 36, 5), (45, 25, 4), (52, 21, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    for y in range(32, 57):
        u = (y - 32) / 24.0
        lean = math.sin(u * 2.5) * 1.8 - 1.0
        flare = max(0.0, (u - 0.50) / 0.50) ** 1.3 * 4.5
        xl = int(round(28 + lean - flare))
        xr = int(round(36 + lean + flare))
        w = max(5, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            if fx < 0.25:
                c.P(x, y, "wood", 4)
            elif fx < 0.58:
                c.P(x, y, "wood" if (y // 3 + x) % 2 == 0 else "darkwood", 3)
            else:
                c.P(x, y, "darkwood", 1 if fx < 0.85 else 0)

    # Flared root buttresses gripping mossy bank
    thick_limb(c, [(27, 49, 5), (20, 56, 4), (15, 58, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(31, 51, 4), (30, 58, 5)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1)
    thick_limb(c, [(35, 50, 5), (41, 57, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # 3. Upper 3/4 Sunlit Jade-Willow Dome Crown (y=4..24)
    sculpt_tuft_lobe(c, 13, 19, 9, 5, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=4, shd_t=1, seed=411)
    sculpt_tuft_lobe(c, 51, 20, 9, 5, main_mat="foliage", sec_mat="green", accent_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=412)
    sculpt_tuft_lobe(c, 23, 14, 10, 6, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=4, shd_t=1, seed=413)
    sculpt_tuft_lobe(c, 41, 15, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="midori", top_t=5, mid_t=4, shd_t=1, seed=414)
    sculpt_tuft_lobe(c, 32, 9, 11, 5, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=4, shd_t=2, seed=415)

    # 4. Graceful Cascading 2-3px Stepped Jade-Green Willow Curtains (staggered lengths, swaying left!)
    curtains = [
        (6, 21, 25, "green", "foliage", 5, 3),
        (10, 22, 28, "green", "foliage", 5, 3),
        (15, 21, 24, "foliage", "green", 5, 2),
        (20, 19, 19, "green", "foliage", 5, 3),
        (25, 18, 14, "green", "foliage", 5, 3),
        (37, 18, 15, "foliage", "midori", 5, 2),
        (42, 19, 20, "foliage", "green", 5, 2),
        (47, 21, 25, "foliage", "midori", 4, 2),
        (52, 22, 27, "foliage", "teal", 4, 1),
        (56, 22, 23, "foliage", "teal", 4, 1),
    ]
    for sx, sy, sh, m_lit, m_shd, t_hi, t_lo in curtains:
        for dy in range(sh):
            # Gentle Jiangnan breeze sway (-1px every 6px down) in chunky 2-3px ribbons
            sway = -((dy + 2) // 7)
            px = sx + sway
            py = sy + dy
            w = 2 if dy > sh - 5 else 3
            prog = dy / max(1.0, float(sh - 1))
            t_cur = t_hi if prog < 0.45 else max(2, t_hi - 1)
            c.P(px, py, m_lit, t_cur)
            c.P(px + 1, py, m_lit if dy % 4 != 3 else m_shd, max(2, t_cur - 1))
            if w == 3:
                c.P(px + 2, py, m_shd, t_lo)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(15, 59, 36, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "mu-w05-tree-black-bamboo": build_tree_black_bamboo,
        "mu-w05-tree-red-plum": build_tree_red_plum,
        "mu-w05-tree-peach-blossom": build_tree_peach_blossom,
        "mu-w05-tree-cliff-pine": build_tree_cliff_pine,
        "mu-w05-tree-jiangnan-willow": build_tree_jiangnan_willow,
    }
    for sprite_id, fn in builders.items():
        canvas = fn(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
