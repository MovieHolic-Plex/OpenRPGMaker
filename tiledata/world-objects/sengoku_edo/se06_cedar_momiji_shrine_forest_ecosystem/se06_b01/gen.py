#!/usr/bin/env python3
"""se06_b01 generator: Sengoku/Edo Cedar, Momiji & Shrine Forest Elders & Groves (5 sprites).

Sprites:
  - se-w06-elder-shimenawa-sugi   (80x80, 5x5 tiles)
  - se-w06-elder-momiji-waterfall (80x80, 5x5 tiles, >=8px blue cascading waterfall)
  - se-w06-grove-sugi-pilgrim     (80x64, 5x4 tiles)
  - se-w06-arch-bamboo-momiji     (80x64, 5x4 tiles, open 2-tile center path)
  - se-w06-tree-ancient-sugi      (48x80, 3x5 tiles)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/sengoku-edo.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = (
    "se-w06-elder-shimenawa-sugi",
    "se-w06-elder-momiji-waterfall",
    "se-w06-grove-sugi-pilgrim",
    "se-w06-arch-bamboo-momiji",
    "se-w06-tree-ancient-sugi",
)


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky needle, maple, moss, or bark cluster (zero 1px speckle)."""
    w, h = max(2, int(w)), max(2, int(h))
    t_clamped = max(0, min(c.ramp_len(mat) - 1, int(t)))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t_clamped)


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
    """Sculpt a curved 3-7px 3D trunk, root, or bough with 45-deg top-left lighting."""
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


def paint_sugi_trunk(
    c: MaterialCanvas,
    cx_top: float,
    cx_bot: float,
    y_top: int,
    y_bot: int,
    w_top: int,
    w_bot: int,
    *,
    flare_start: float = 0.70,
    flare_extra: int = 5,
    seed: int = 1,
) -> None:
    """Paint a fibrous reddish-brown Japanese Sugi cedar trunk with vertical bark strips."""
    span_y = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        u = (y - y_top) / float(span_y)
        cx = cx_top + (cx_bot - cx_top) * u
        flare = max(0.0, (u - flare_start) / max(0.05, 1.0 - flare_start))
        w = max(3, int(round(w_top + (w_bot - w_top) * u + flare_extra * (flare * flare))))
        xl = int(round(cx - w * 0.5))
        xr = xl + w - 1
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            strip = (x // 2 + (y // 6) + seed) % 4
            if fx < 0.22:
                mat = "cedar" if strip != 1 else "aka"
                tone = 5 if (fx < 0.12 and strip != 2) else 4
            elif fx < 0.48:
                mat = "aka" if strip == 0 else ("cedar" if strip == 2 else "wood")
                tone = 4 if strip in (0, 2) else 3
            elif fx < 0.74:
                mat = "wood" if strip != 3 else "cedar"
                tone = 3 if strip == 1 else 2
            else:
                mat = "darkwood" if fx > 0.86 else "wood"
                tone = 1 if (fx < 0.92 or strip == 0) else 0
            c.P(x, y, mat, min(c.ramp_len(mat) - 1, tone))


def sculpt_cloud_pad(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "foliage",
    sec_mat: str = "teal",
    hi_mat: str = "moss",
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Sculpt a flat-bottomed, terraced Japanese conifer cloud pad (2-5px stepped needle clusters)."""
    mask: set[tuple[int, int]] = set()
    for row in range(-ry, ry + 1):
        ny = row / max(1.0, float(ry))
        # Asymmetric Japanese cloud pad: domed upper terraces, wide flat-ish lower shelf
        if ny < 0.0:
            profile = math.sqrt(max(0.0, 1.0 - (ny * 1.04) ** 2))
        else:
            profile = math.sqrt(max(0.0, 1.0 - (ny * 0.78) ** 2))
        band = (row + ry) // 2
        step_l = ((h32(band, 1, seed) % 3) - 1) * (1 if abs(ny) < 0.8 else 0)
        step_r = ((h32(band, 2, seed) % 3) - 1) * (1 if abs(ny) < 0.8 else 0)
        span = int(round(rx * profile))
        if span < 2:
            continue
        for x in range(cx - span + step_l, cx + span + step_r + 1):
            # Scalloped 3-4px drooping needle hem along bottom row (never flat bar)
            if row == ry and ((x - cx + seed * 3) // 3) % 2 == 1:
                continue
            mask.add((x, cy + row))

    # Stepped 3-5px lateral & crown needle-shelf tabs (prevents smooth oval curves)
    tab_specs = [
        (-rx + 1, 1, 4, 2),
        (rx - 3, 1, 4, 2),
        (-rx // 2 - 1, -ry, 4, 2),
        (rx // 3, -ry + 1, 4, 2),
        (-rx // 3, ry, 4, 2),
        (rx // 3 - 1, ry, 4, 2),
    ]
    for ox, oy, tw, th in tab_specs:
        jx = (h32(ox, oy, seed + 5) % 3) - 1
        for dy in range(th):
            for dx in range(tw):
                mask.add((cx + ox + jx + dx, cy + oy + dy))

    # Cast deep shadow crease onto underlying foliage/bark below & right
    foliage_set = {"foliage", "teal", "midori", "green", "moss", "maple", "aka", "red", "orange"}
    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in foliage_set:
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main = c.ramp_len(main_mat)
    n_sec = c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 19) % 3) - 1) * 0.15
        lit = -0.50 * nx - 0.82 * ny + cj
        use_sec = (h32(bx, by, seed + 37) % 3 == 0)
        mat = sec_mat if use_sec else main_mat
        rmax = (n_sec if use_sec else n_main) - 1
        if ny > 0.48 or lit < -0.42:
            t = min(rmax, shd_t)
        elif lit < -0.06:
            t = min(rmax, max(shd_t, mid_t - 1))
        elif lit < 0.34:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, max(mid_t, top_t - 1))
        c.P(x, y, mat, max(0, t))

    # Crisp 3-5px overlapping needle-fan shelves inside the cloud pad
    fans = [
        (-rx // 2, -ry // 2, 4, 2, top_t, hi_mat),
        (-2, -ry + 1, 5, 2, top_t, main_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), main_mat),
        (-rx // 2 - 1, 0, 5, 2, max(mid_t, top_t - 1), main_mat),
        (0, 0, 4, 2, mid_t, sec_mat),
        (rx // 3, 1, 4, 2, max(shd_t, mid_t - 1), sec_mat),
    ]
    for ox, oy, fw, fh, ft, fmat in fans:
        rmax = c.ramp_len(fmat) - 1
        tone = max(1, min(rmax, ft))
        fx, fy = cx + ox, cy + oy
        for dy in range(fh):
            for dx in range(fw):
                if (fx + dx, fy + dy) in mask:
                    c.P(fx + dx, fy + dy, fmat, tone)
        for dx in range(1, fw - 1):
            if (fx + dx, fy + fh) in mask:
                c.P(fx + dx, fy + fh, sec_mat, max(0, min(n_sec - 1, shd_t)))


def sculpt_momiji_shelf(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "maple",
    sec_mat: str = "aka",
    hi_mat: str = "orange",
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Sculpt a layered Japanese Momiji maple shelf with starred 2-4px palmate leaf tabs."""
    sculpt_cloud_pad(
        c,
        cx,
        cy,
        rx,
        ry,
        main_mat=main_mat,
        sec_mat=sec_mat,
        hi_mat=hi_mat,
        top_t=top_t,
        mid_t=mid_t,
        shd_t=shd_t,
        seed=seed,
    )
    # Add serrated 2-3px autumn palmate leaf points along sunlit upper-left & mid terraces
    spurs = [
        (-rx, 0, 3, 2, sec_mat, max(2, top_t - 1)),
        (-rx // 2 - 2, -ry, 3, 2, hi_mat, min(c.ramp_len(hi_mat) - 1, top_t)),
        (1, -ry - 1, 3, 2, sec_mat, min(c.ramp_len(sec_mat) - 1, top_t)),
        (rx - 1, 1, 3, 2, main_mat, max(1, mid_t - 1)),
    ]
    for ox, oy, sw, sh, smat, st in spurs:
        stamp_pad(c, cx + ox, cy + oy, sw, sh, smat, st)


def draw_bamboo_culm(
    c: MaterialCanvas,
    pts: list[tuple[float, float]],
    width: int = 3,
    *,
    node_step: int = 7,
    lit_mat: str = "green",
    shd_mat: str = "foliage",
    lit_t: int = 4,
    mid_t: int = 3,
    shd_t: int = 1,
) -> None:
    """Draw a segmented 3-4px Moso bamboo culm with crisp horizontal node rings."""
    dist_acc = 0.0
    next_node = float(node_step - 2)
    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        seg_len = math.hypot(x1 - x0, y1 - y0)
        steps = max(1, int(round(seg_len * 2.0)))
        horiz = abs(x1 - x0) > abs(y1 - y0) * 1.25
        for s in range(steps + 1):
            u = s / float(steps)
            cx = x0 + (x1 - x0) * u
            cy = y0 + (y1 - y0) * u
            half = width // 2
            for o in range(-half, -half + width):
                px = int(round(cx)) + (0 if horiz else o)
                py = int(round(cy)) + (o if horiz else 0)
                if o == -half:
                    c.P(px, py, lit_mat, lit_t)
                elif o == -half + width - 1:
                    c.P(px, py, shd_mat, shd_t)
                else:
                    c.P(px, py, lit_mat, mid_t)
            if s > 0:
                dist_acc += seg_len / float(steps)
            if dist_acc >= next_node:
                next_node += float(node_step)
                nx, ny = int(round(cx)), int(round(cy))
                if horiz:
                    c.VL(nx, ny - half, width, "moss", 5)
                    c.VL(nx + 1, ny - half, width, shd_mat, max(0, shd_t))
                else:
                    c.HL(nx - half, ny, width, "moss", 5)
                    c.HL(nx - half, ny + 1, width, shd_mat, max(0, shd_t))


def stamp_bamboo_spray(c: MaterialCanvas, cx: int, cy: int, *, bright: bool = True, seed: int = 1) -> None:
    """Stamp feathery 2-4px stepped diagonal bamboo leaf blades radiating from a culm branch."""
    hi_t, mid_t, lo_t = (5, 4, 2) if bright else (4, 3, 1)
    blades = [
        (-5, -2, 4, 2, "green", hi_t),
        (-3, -4, 4, 2, "midori", hi_t + (1 if bright else 0)),
        (1, -3, 4, 2, "green", mid_t),
        (-4, 1, 4, 2, "foliage", mid_t),
        (1, 0, 4, 2, "foliage", lo_t + 1),
        (-1, 2, 3, 2, "teal", lo_t),
    ]
    jx = (seed % 3) - 1
    for ox, oy, bw, bh, bmat, bt in blades:
        stamp_pad(c, cx + ox + jx, cy + oy, bw, bh, bmat, bt)


def rock_cliff_tier(
    c: MaterialCanvas,
    top_pts: list[tuple[float, float]],
    front_h: int,
    *,
    mat: str = "stone",
    top_t: int = 4,
    front_t: int = 2,
    seed: int = 1,
) -> None:
    """Faceted 3/4 slate/granite cliff block with 35-45% top plane, sunlit bevel, and striated rock face."""
    xs = [int(round(p[0])) for p in top_pts]
    x_min, x_max = min(xs), max(xs)
    w_span = max(1, x_max - x_min)

    tmp = MaterialCanvas(c.w, c.h, {"m": [(40, 40, 50), (80, 80, 90)]})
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
        fh = max(3, front_h + rag - (1 if nx > 0.78 else 0))
        base_ft = front_t + (1 if nx < 0.30 else 0 if nx < 0.70 else -1)
        for dy in range(1, fh + 1):
            py = yb + dy
            if dy == 1 or dy >= fh - 1:
                t = max(0, base_ft - 1)
            else:
                band = ((x + seed * 3) // 4 + (py // 3)) % 4
                dt = 1 if (band == 0 and nx < 0.65) else (-1 if band == 2 else 0)
                t = max(0, min(top_t, base_ft + dt))
            c.P(x, py, mat, t)

    hi_max = c.ramp_len(mat) - 1
    for x, y in mask:
        nx = (x - x_min) / float(w_span)
        if y == col_bot[x] and nx < 0.82:
            t = min(hi_max, top_t + 1)
        elif y == col_top[x] and nx > 0.38:
            t = max(1, top_t - 1)
        else:
            _, ct = tex_cluster(x, y, mat, top_t, s=seed + 13, scale=3, amt=0.34)
            t = ct - (1 if nx > 0.76 else 0)
        c.P(x, y, mat, max(1, min(hi_max, t)))


def finalize_sprite(c: MaterialCanvas, shadow_y_start: int | None = None) -> None:
    """Eliminate 1px isolated speckles, then apply Derek Yu v3.1 45-deg top-left selective outline."""
    # 1. Remove any isolated 1px single-color speckles (0 orthogonal matching neighbors)
    for _ in range(3):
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
                if len(orth) >= 2 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])

    # 2. Directional selective outline (sunlit top-left stays open/bright; bottom/right steps down)
    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    canopy_mats = {"foliage", "teal", "midori", "green", "moss", "maple", "aka", "red", "orange", "pink", "yellow"}
    y_lim = shadow_y_start if shadow_y_start is not None else c.h
    for y in range(min(c.h, y_lim)):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] == "ink":
                continue
            mat, tone = cell
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or (y + 1 < y_lim and snap[y + 1][x] is None)
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if mat in canopy_mats:
                if dn_e and not up_e:
                    c.P(x, y, mat, min(tone, 0 if rt_e else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.45) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e and not up_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 7 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))

    # 3. Final pass to absorb any single-pixel edge artifacts created by sel-out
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


def build_elder_shimenawa_sugi(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-elder-shimenawa-sugi (80x80): Sacred ancient Sugi wrapped in shimenawa rope & white shide."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Deep rear canopy bough pockets behind lateral branches
    sculpt_cloud_pad(c, 20, 34, 15, 7, main_mat="teal", sec_mat="foliage", hi_mat="midori", top_t=3, mid_t=2, shd_t=0, seed=11)
    sculpt_cloud_pad(c, 60, 35, 15, 7, main_mat="teal", sec_mat="foliage", hi_mat="midori", top_t=3, mid_t=1, shd_t=0, seed=12)

    # 2. Mossy shrine boundary boulders flanking the ancient roots (3/4 top planes)
    rock_cliff_tier(c, [(7, 63), (18, 62), (21, 67), (15, 70), (6, 68)], 6, mat="stone", top_t=4, front_t=2, seed=5)
    rock_cliff_tier(c, [(59, 64), (71, 63), (74, 68), (67, 71), (58, 69)], 6, mat="stone", top_t=3, front_t=1, seed=9)
    stamp_pad(c, 8, 62, 8, 4, "moss", 4)
    stamp_pad(c, 61, 63, 8, 4, "moss", 3)

    # 3. Massive back & lateral spreading cedar boughs + monumental fibrous red-cedar trunk
    thick_limb(c, [(34, 39, 7), (21, 33, 6), (11, 31, 5)], "cedar", "aka", "wood", lit_t=5, mid_t=4, shd_t=1, horiz=True)
    thick_limb(c, [(46, 39, 7), (59, 34, 6), (69, 32, 5)], "aka", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    # Rear buttress roots
    thick_limb(c, [(29, 56, 6), (19, 64, 5), (12, 71, 4)], "cedar", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(51, 56, 6), (61, 65, 5), (68, 72, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    paint_sugi_trunk(c, 39.5, 39.5, 32, 74, w_top=20, w_bot=26, flare_start=0.62, flare_extra=8, seed=17)

    # Deep vertical bark fissures & ancient hollow root cavern
    c.R(34, 38, 2, 22, "wood", 1)
    c.R(41, 37, 2, 24, "darkwood", 1)
    c.R(46, 39, 2, 22, "darkwood", 0)
    c.R(36, 65, 8, 10, "darkwood", 0)
    c.R(37, 67, 6, 8, "wood", 0)

    # Front sweeping 3D buttress roots gripping mossy forest floor (staggered Y-depth)
    thick_limb(c, [(31, 57, 7), (25, 67, 6), (19, 74, 5), (16, 76, 5)], "cedar", "aka", "wood", lit_t=5, mid_t=4, shd_t=1)
    thick_limb(c, [(38, 59, 6), (34, 69, 5), (32, 76, 6)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(47, 58, 7), (53, 68, 6), (59, 74, 5), (62, 76, 5)], "aka", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)

    # Lush velvet Kyoto moss cushions blanketing root knuckles & trunk collar
    for mx, my, mw, mh, mt in (
        (28, 59, 7, 4, 4),
        (22, 69, 7, 4, 4),
        (16, 73, 6, 3, 5),
        (43, 61, 7, 4, 3),
        (49, 70, 7, 4, 3),
        (31, 73, 6, 3, 4),
    ):
        stamp_pad(c, mx, my, mw, mh, "moss", mt)
        stamp_pad(c, mx + 1, my, max(2, mw - 3), 2, "green", min(5, mt + 1))

    # 4. Sacred Straw Shimenawa Rope (3/4 curved band y=46..52, x=27..53) + 4 White Shide Zigzags!
    # Cast shadow directly under shimenawa rope
    for x in range(28, 53):
        arc = int(round(1.8 * math.sin(((x - 28) / 24.0) * math.pi)))
        c.R(x, 51 + arc, 1, 2, "darkwood", 0)

    # Braided 5px twisted straw shimenawa rope with diagonal twist segments
    for x in range(27, 54):
        nx = (x - 27) / 26.0
        arc = int(round(1.8 * math.sin(nx * math.pi)))
        twist = ((x // 4) % 2)
        for dy in range(5):
            py = 46 + arc + dy
            if dy == 0:
                mat, t = ("yellow", 4) if nx < 0.62 else ("straw", 4)
            elif dy in (1, 2):
                if (x + dy) % 4 == 0:
                    mat, t = "straw", 2
                else:
                    mat = "yellow" if (twist == 0 and nx < 0.58) else "straw"
                    t = 5 if nx < 0.42 else (4 if nx < 0.74 else 3)
            elif dy == 3:
                mat, t = "straw", 3 if nx < 0.5 else 2
            else:
                mat, t = "straw", 1
            c.P(x, py, mat, t)

    # Shimenawa knotted end-tassel on left shoulder
    stamp_pad(c, 25, 47, 4, 5, "straw", 4)
    c.R(25, 51, 3, 3, "yellow", 3)

    # 4 Crisp White Shide Paper Zigzag Streamers hanging from the shimenawa
    shide_xs = [(30, 51, 5, 4), (36, 52, 5, 4), (43, 52, 4, 3), (49, 51, 4, 2)]
    for sx, sy, hi_t, lo_t in shide_xs:
        # Shadow behind shide on trunk
        c.R(sx + 1, sy + 1, 4, 9, "darkwood", 0)
        # Zigzag fold 1 (top-right slant)
        c.R(sx, sy, 3, 3, "coolwhite", hi_t)
        # Zigzag fold 2 (step left)
        c.R(sx - 1, sy + 3, 3, 3, "coolwhite", lo_t)
        c.R(sx - 1, sy + 3, 2, 2, "coolwhite", hi_t)
        # Zigzag fold 3 (step right tail)
        c.R(sx + 1, sy + 6, 3, 3, "coolwhite", hi_t)
        c.R(sx + 2, sy + 8, 2, 2, "coolwhite", lo_t)

    # 5. Monumental Multi-Tiered Sugi Cedar Cloud Canopy (distinct stepped horizontal tiers)
    # Tier 3 (wide sweeping lower temple-cedar bough clouds, y=28..42)
    sculpt_cloud_pad(c, 16, 33, 14, 6, main_mat="foliage", sec_mat="teal", hi_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=21)
    sculpt_cloud_pad(c, 64, 34, 14, 6, main_mat="teal", sec_mat="foliage", hi_mat="midori", top_t=4, mid_t=2, shd_t=0, seed=22)
    sculpt_cloud_pad(c, 39, 35, 16, 6, main_mat="foliage", sec_mat="teal", hi_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=23)

    # Visible upper trunk column glimpse between Tier 3 and Tier 2 for authentic Japanese Sugi structure
    paint_sugi_trunk(c, 39.5, 39.5, 22, 29, w_top=12, w_bot=14, flare_extra=0, seed=29)

    # Tier 2 (stepped mid-crown horizontal cedar shelves, y=16..28)
    sculpt_cloud_pad(c, 22, 22, 15, 6, main_mat="foliage", sec_mat="teal", hi_mat="green", top_t=6, mid_t=4, shd_t=1, seed=24)
    sculpt_cloud_pad(c, 57, 23, 15, 6, main_mat="foliage", sec_mat="teal", hi_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=25)
    sculpt_cloud_pad(c, 40, 23, 15, 6, main_mat="foliage", sec_mat="midori", hi_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=26)

    # Tier 1 (sunlit ancient domed temple-cedar crown & apex spire, y=3..17)
    sculpt_cloud_pad(c, 28, 12, 13, 5, main_mat="foliage", sec_mat="midori", hi_mat="green", top_t=6, mid_t=4, shd_t=1, seed=27)
    sculpt_cloud_pad(c, 51, 13, 13, 5, main_mat="foliage", sec_mat="teal", hi_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=28)
    sculpt_cloud_pad(c, 39, 8, 13, 5, main_mat="foliage", sec_mat="green", hi_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=30)

    finalize_sprite(c, shadow_y_start=76)
    c.foot_shadow(7, 70, 14, h=2, mat="ink", t=0)
    c.foot_shadow(59, 71, 14, h=2, mat="ink", t=0)
    c.foot_shadow(15, 76, 49, h=2, mat="ink", t=0)
    return c


def build_elder_momiji_waterfall(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-elder-momiji-waterfall (80x80): Grand crimson Momiji overhanging mossy cliff + blue waterfall."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Rear shaded maple shelf behind cliff crest
    sculpt_momiji_shelf(c, 58, 25, 13, 6, main_mat="maple", sec_mat="red", hi_mat="aka", top_t=4, mid_t=2, shd_t=0, seed=41)

    # 2. Multi-tiered dark mossy mountain cliff (left high crag + waterfall gorge + right cliff wall)
    # Upper waterfall headwall shelf (x=32..70, y=32..56)
    rock_cliff_tier(c, [(32, 33), (58, 32), (71, 36), (68, 42), (34, 42)], 25, mat="stone", top_t=3, front_t=1, seed=11)
    # Left elevated mossy cliff crag supporting the ancient Momiji trunk (x=5..39, y=35..73)
    rock_cliff_tier(c, [(6, 37), (26, 35), (38, 39), (36, 48), (18, 49), (5, 44)], 24, mat="stone", top_t=4, front_t=2, seed=17)
    # Right stepped gorge boulder flanking waterfall plunge pool (x=54..75, y=48..74)
    rock_cliff_tier(c, [(55, 49), (71, 48), (75, 54), (69, 58), (54, 56)], 16, mat="stone", top_t=3, front_t=1, seed=23)
    # Lower-left foreground boulder framing plunge basin
    rock_cliff_tier(c, [(7, 58), (23, 57), (27, 63), (21, 67), (6, 64)], 9, mat="stone", top_t=4, front_t=2, seed=29)

    # Dark wet gorge niche behind the waterfall curtain for high contrast
    c.R(38, 40, 18, 28, "stone", 0)
    c.R(36, 43, 3, 24, "stone", 1)
    c.R(55, 42, 3, 25, "stone", 0)

    # 3. Cascading Blue Mountain Waterfall (y=35..74 -> 39px vertical water run, well above >=8px!)
    # Upper 3/4 mountain stream channel feeding over cliff lip (y=35..41, x=40..54)
    c.poly([(41, 35), (53, 35), (55, 40), (39, 40)], lambda x, y: ("blue", 4 if x < 48 else 3))
    c.R(41, 39, 12, 2, "blue", 5)
    c.R(42, 39, 7, 2, "coolwhite", 5)  # frothy waterfall crest lip

    # Upper vertical cascade drop (y=41..53, x=40..54 -> 13px vertical drop)
    for y in range(41, 54):
        for x in range(40, 55):
            lane = (x - 40) // 3
            band = (y + lane * 2) // 3
            if lane == 0:
                mat, t = ("coolwhite", 4) if band % 2 == 0 else ("blue", 5)
            elif lane == 1:
                mat, t = ("blue", 4) if band % 3 != 0 else ("blue", 5)
            elif lane == 2:
                mat, t = ("coolwhite", 5) if band % 3 == 1 else ("blue", 4)
            elif lane == 3:
                mat, t = ("blue", 3) if band % 2 == 0 else ("teal", 3)
            else:
                mat, t = ("blue", 2) if y % 4 != 0 else ("blue", 1)
            c.P(x, y, mat, t)

    # Mid-cliff rock splash shelf (y=53..56) — breaks waterfall into two lively natural drops!
    stamp_pad(c, 38, 53, 6, 3, "coolwhite", 5)
    stamp_pad(c, 44, 54, 7, 2, "blue", 5)
    stamp_pad(c, 50, 53, 6, 3, "stone", 2)

    # Lower vertical cascade drop (y=55..68, x=39..53 -> 14px vertical drop)
    for y in range(55, 69):
        for x in range(39, 54):
            lane = (x - 39) // 3
            band = (y + lane) // 3
            if lane in (0, 2) and band % 2 == 0:
                mat, t = ("coolwhite", 5 if lane == 0 else 4)
            elif lane in (0, 1, 2):
                mat, t = ("blue", 5 if lane <= 1 else 4)
            elif lane == 3:
                mat, t = ("blue", 3)
            else:
                mat, t = ("blue", 2 if band % 2 == 0 else 1)
            c.P(x, y, mat, t)

    # Frothy 3/4 plunge pool basin at cliff base (x=26..66, y=65..75)
    c.poly(
        [(28, 66), (47, 65), (64, 67), (66, 72), (56, 75), (34, 75), (26, 71)],
        lambda x, y: ("blue", 2 if (y < 68 or x > 56) else (4 if x < 46 else 3)),
    )
    # Plunge-pool whitewater foam cushion & concentric 3/4 ripple arcs
    stamp_pad(c, 38, 66, 15, 4, "blue", 5)
    stamp_pad(c, 40, 66, 11, 3, "coolwhite", 5)
    c.R(32, 70, 8, 2, "blue", 5)
    c.R(48, 72, 9, 2, "blue", 5)
    # Floating scarlet fallen Momiji leaf clusters on plunge pool & wet rocks
    stamp_pad(c, 30, 71, 3, 2, "aka", 5)
    stamp_pad(c, 55, 70, 3, 2, "maple", 4)
    stamp_pad(c, 25, 73, 16, 3, "stone", 3)
    stamp_pad(c, 56, 73, 13, 3, "stone", 2)

    # 4. Velvety emerald moss cushions draping the wet cliff ledges
    for mx, my, mw, mh, mt in (
        (9, 36, 12, 5, 5),
        (22, 37, 11, 5, 4),
        (33, 34, 8, 4, 4),
        (56, 34, 11, 5, 3),
        (57, 49, 11, 5, 4),
        (9, 58, 10, 4, 4),
        (27, 62, 8, 4, 3),
    ):
        stamp_pad(c, mx, my, mw, mh, "moss", mt)
        stamp_pad(c, mx + 2, my + 1, max(2, mw - 4), 2, "foliage", max(2, mt - 1))

    # 5. Gnarled sinuous dark Momiji trunk rooted on left cliff & overhanging the waterfall!
    # Clamping cliff roots
    thick_limb(c, [(19, 42, 6), (13, 50, 5), (10, 58, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(24, 43, 6), (28, 52, 5), (31, 61, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    # Leaning gnarled main trunk & forked overhanging boughs sweeping right over the blue cascade
    thick_limb(c, [(21, 44, 8), (23, 34, 7), (31, 25, 6)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)
    thick_limb(c, [(22, 35, 6), (14, 26, 5), (10, 19, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(28, 28, 6), (43, 24, 5), (58, 23, 4), (67, 25, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0, horiz=True)
    thick_limb(c, [(31, 24, 5), (38, 15, 4), (48, 12, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)

    # 6. Grand Crimson, Vermilion & Autumn-Gold Momiji Shelves (7 distinct terraced pads)
    sculpt_momiji_shelf(c, 15, 24, 12, 6, main_mat="maple", sec_mat="aka", hi_mat="orange", top_t=5, mid_t=3, shd_t=1, seed=51)
    sculpt_momiji_shelf(c, 65, 24, 11, 5, main_mat="maple", sec_mat="red", hi_mat="aka", top_t=5, mid_t=3, shd_t=0, seed=52)
    sculpt_momiji_shelf(c, 45, 22, 13, 5, main_mat="maple", sec_mat="aka", hi_mat="orange", top_t=5, mid_t=3, shd_t=1, seed=53)

    sculpt_momiji_shelf(c, 23, 15, 13, 6, main_mat="aka", sec_mat="maple", hi_mat="orange", top_t=6, mid_t=4, shd_t=1, seed=54)
    sculpt_momiji_shelf(c, 53, 15, 13, 5, main_mat="maple", sec_mat="aka", hi_mat="orange", top_t=5, mid_t=3, shd_t=1, seed=55)

    sculpt_momiji_shelf(c, 35, 9, 13, 5, main_mat="aka", sec_mat="orange", hi_mat="yellow", top_t=6, mid_t=4, shd_t=2, seed=56)
    sculpt_momiji_shelf(c, 20, 8, 10, 4, main_mat="aka", sec_mat="orange", hi_mat="yellow", top_t=6, mid_t=5, shd_t=2, seed=57)

    finalize_sprite(c, shadow_y_start=76)
    c.foot_shadow(7, 75, 65, h=2, mat="ink", t=0)
    return c


def build_grove_sugi_pilgrim(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-grove-sugi-pilgrim (80x64): Stand of 4 tall straight red-barked Sugi cedars."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Staggered 3/4 back row of 2 tall straight Sugi cedars (cx=28, cx=52, base y=52..53)
    paint_sugi_trunk(c, 28.0, 28.0, 18, 52, w_top=5, w_bot=7, flare_extra=3, seed=11)
    paint_sugi_trunk(c, 52.0, 52.0, 19, 53, w_top=5, w_bot=7, flare_extra=3, seed=22)

    # Back-row mossy forest floor bank & pilgrim stone curb glimpses
    rock_cliff_tier(c, [(22, 50), (35, 49), (58, 50), (60, 54), (21, 54)], 4, mat="stone", top_t=3, front_t=1, seed=7)
    stamp_pad(c, 23, 50, 11, 4, "moss", 3)
    stamp_pad(c, 45, 51, 12, 4, "moss", 3)
    stamp_pad(c, 35, 52, 10, 4, "foliage", 2)

    # Back-left Sugi #2 tiered pyramidal cloud boughs (cooler deep pine teal/foliage)
    sculpt_cloud_pad(c, 28, 25, 11, 5, main_mat="teal", sec_mat="foliage", hi_mat="midori", top_t=4, mid_t=2, shd_t=0, seed=61)
    sculpt_cloud_pad(c, 28, 16, 9, 5, main_mat="foliage", sec_mat="teal", hi_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=62)
    sculpt_cloud_pad(c, 28, 8, 7, 4, main_mat="foliage", sec_mat="midori", hi_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=63)

    # Back-right Sugi #3 tiered pyramidal cloud boughs
    sculpt_cloud_pad(c, 52, 26, 11, 5, main_mat="teal", sec_mat="foliage", hi_mat="midori", top_t=4, mid_t=2, shd_t=0, seed=64)
    sculpt_cloud_pad(c, 52, 17, 9, 5, main_mat="teal", sec_mat="foliage", hi_mat="midori", top_t=4, mid_t=3, shd_t=1, seed=65)
    sculpt_cloud_pad(c, 52, 9, 7, 4, main_mat="foliage", sec_mat="teal", hi_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=66)

    # 2. Foreground row of 2 taller/closer red-barked Sugi cedars (cx=14 base y=59, cx=66 base y=60)
    paint_sugi_trunk(c, 14.0, 14.0, 22, 59, w_top=6, w_bot=9, flare_extra=4, seed=33)
    paint_sugi_trunk(c, 66.0, 66.0, 23, 60, w_top=6, w_bot=9, flare_extra=4, seed=44)

    # Flared mossy roots & woodland ferns anchoring the 4-tree pilgrim grove
    thick_limb(c, [(11, 52, 4), (7, 58, 4)], "cedar", "aka", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(17, 52, 4), (22, 59, 4)], "aka", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(63, 53, 4), (58, 59, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(69, 53, 4), (73, 60, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    stamp_pad(c, 7, 56, 8, 4, "moss", 4)
    stamp_pad(c, 18, 56, 8, 4, "green", 3)
    stamp_pad(c, 56, 57, 8, 4, "moss", 3)
    stamp_pad(c, 68, 57, 7, 4, "foliage", 2)

    # Front-left Sugi #1 lush sunlit emerald cloud tiers
    sculpt_cloud_pad(c, 14, 31, 11, 5, main_mat="foliage", sec_mat="teal", hi_mat="green", top_t=5, mid_t=3, shd_t=1, seed=71)
    sculpt_cloud_pad(c, 14, 21, 10, 5, main_mat="foliage", sec_mat="midori", hi_mat="green", top_t=6, mid_t=4, shd_t=1, seed=72)
    sculpt_cloud_pad(c, 14, 12, 7, 4, main_mat="foliage", sec_mat="green", hi_mat="moss", top_t=6, mid_t=4, shd_t=2, seed=73)

    # Front-right Sugi #4 deep layered boughs
    sculpt_cloud_pad(c, 66, 32, 11, 5, main_mat="foliage", sec_mat="teal", hi_mat="midori", top_t=5, mid_t=3, shd_t=0, seed=74)
    sculpt_cloud_pad(c, 66, 22, 10, 5, main_mat="foliage", sec_mat="teal", hi_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=75)
    sculpt_cloud_pad(c, 66, 13, 7, 4, main_mat="foliage", sec_mat="midori", hi_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=76)

    finalize_sprite(c, shadow_y_start=60)
    c.foot_shadow(22, 54, 37, h=2, mat="ink", t=0)
    c.foot_shadow(6, 60, 21, h=2, mat="ink", t=0)
    c.foot_shadow(56, 61, 19, h=2, mat="ink", t=0)
    return c


def build_arch_bamboo_momiji(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-arch-bamboo-momiji (80x64): Walkable 3/4 temple archway with open 2-tile center path."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Left & Right mossy temple stone bases strictly outside center 2-tile path (x=24..55 clear for y>=28!)
    rock_cliff_tier(c, [(4, 50), (19, 49), (22, 54), (17, 58), (3, 55)], 5, mat="stone", top_t=4, front_t=2, seed=13)
    rock_cliff_tier(c, [(58, 50), (74, 49), (76, 54), (71, 58), (57, 55)], 5, mat="stone", top_t=3, front_t=1, seed=19)
    stamp_pad(c, 5, 49, 10, 4, "moss", 4)
    stamp_pad(c, 13, 55, 9, 4, "green", 3)
    stamp_pad(c, 60, 49, 10, 4, "moss", 3)
    stamp_pad(c, 58, 55, 9, 4, "foliage", 2)

    # 2. Dark crooked Momiji trunks rising from outer flanks and arching overhead (above y=26 in center!)
    thick_limb(c, [(17, 55, 5), (18, 39, 5), (21, 26, 4), (31, 18, 4), (42, 16, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(63, 55, 5), (62, 39, 5), (59, 26, 4), (49, 18, 4), (38, 17, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # 3. Curving segmented jade-green Moso bamboo culms forming the living temple archway
    # Left bamboo trio curving inward toward vault apex
    draw_bamboo_culm(c, [(7, 57), (8, 40), (12, 24), (22, 13), (36, 9)], width=3, node_step=7, lit_t=5, mid_t=4, shd_t=2)
    draw_bamboo_culm(c, [(12, 58), (13, 41), (17, 26), (28, 16), (43, 12)], width=4, node_step=8, lit_t=5, mid_t=3, shd_t=1)
    draw_bamboo_culm(c, [(20, 54), (20, 38), (22, 26), (33, 19)], width=3, node_step=7, lit_t=4, mid_t=3, shd_t=1)

    # Right bamboo trio curving up and left across top vault
    draw_bamboo_culm(c, [(72, 57), (71, 40), (67, 24), (57, 13), (44, 10)], width=3, node_step=7, lit_t=4, mid_t=3, shd_t=1)
    draw_bamboo_culm(c, [(67, 58), (66, 41), (62, 26), (51, 16), (38, 13)], width=4, node_step=8, lit_t=4, mid_t=3, shd_t=1)
    draw_bamboo_culm(c, [(59, 54), (59, 38), (57, 26), (47, 19)], width=3, node_step=7, lit_t=3, mid_t=2, shd_t=1)

    # 4. Feathery jade bamboo leaf sprays along outer pillars & upper arch vault
    for bx, by, br, sd in (
        (8, 30, True, 1),
        (11, 20, True, 2),
        (22, 11, True, 3),
        (37, 8, True, 4),
        (56, 11, False, 5),
        (68, 21, False, 6),
        (71, 31, False, 7),
    ):
        stamp_bamboo_spray(c, bx, by, bright=br, seed=sd)

    # 5. Scarlet, vermilion & orange Momiji maple shelves intertwined across the arch crown (y=4..25)
    sculpt_momiji_shelf(c, 18, 21, 9, 4, main_mat="maple", sec_mat="aka", hi_mat="orange", top_t=5, mid_t=4, shd_t=1, seed=81)
    sculpt_momiji_shelf(c, 62, 21, 9, 4, main_mat="maple", sec_mat="red", hi_mat="aka", top_t=5, mid_t=3, shd_t=1, seed=82)
    sculpt_momiji_shelf(c, 31, 14, 10, 5, main_mat="aka", sec_mat="orange", hi_mat="yellow", top_t=6, mid_t=4, shd_t=1, seed=83)
    sculpt_momiji_shelf(c, 49, 15, 10, 5, main_mat="maple", sec_mat="aka", hi_mat="orange", top_t=5, mid_t=3, shd_t=1, seed=84)
    sculpt_momiji_shelf(c, 40, 10, 9, 4, main_mat="aka", sec_mat="orange", hi_mat="yellow", top_t=6, mid_t=4, shd_t=2, seed=85)

    # Re-Stamp a crisp bamboo spray overlapping Momiji in upper-left & upper-right for intertwined depth
    stamp_bamboo_spray(c, 25, 16, bright=True, seed=9)
    stamp_bamboo_spray(c, 55, 17, bright=False, seed=10)

    # Strictly enforce 2-tile (32px: x=24..55) open walkable center corridor from y=27..63!
    c.R(24, 27, 32, 37, None)

    finalize_sprite(c, shadow_y_start=60)
    c.R(24, 27, 32, 37, None)
    c.foot_shadow(4, 60, 19, h=2, mat="ink", t=0)
    c.foot_shadow(57, 60, 19, h=2, mat="ink", t=0)
    return c


def build_tree_ancient_sugi(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-tree-ancient-sugi (48x80): Tall straight 3/4 reddish-cedar trunk with tiered emerald/teal pads."""
    c = MaterialCanvas(48, 80, ramps)

    # 1. Rear shaded bough cushions behind trunk
    sculpt_cloud_pad(c, 15, 42, 11, 5, main_mat="teal", sec_mat="foliage", hi_mat="midori", top_t=3, mid_t=2, shd_t=0, seed=91)
    sculpt_cloud_pad(c, 33, 43, 11, 5, main_mat="teal", sec_mat="foliage", hi_mat="midori", top_t=3, mid_t=1, shd_t=0, seed=92)

    # 2. Tall straight columnar reddish-cedar trunk (y=18..75) + flared mossy buttress roots
    paint_sugi_trunk(c, 23.5, 23.5, 18, 74, w_top=7, w_bot=11, flare_start=0.68, flare_extra=6, seed=55)

    # Spreading horizontal lateral branches supporting tiered cloud pads
    thick_limb(c, [(21, 45, 5), (11, 42, 4)], "cedar", "aka", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(26, 45, 5), (37, 43, 4)], "aka", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(21, 31, 4), (12, 29, 3)], "cedar", "aka", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(26, 32, 4), (36, 30, 3)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    # Flared 3/4 roots & mossy forest base (y=64..76)
    thick_limb(c, [(19, 64, 5), (13, 72, 5), (9, 75, 4)], "cedar", "aka", "wood", lit_t=5, mid_t=4, shd_t=1)
    thick_limb(c, [(24, 66, 5), (23, 75, 5)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(28, 64, 5), (34, 72, 5), (38, 75, 4)], "aka", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)
    c.R(23, 52, 2, 16, "darkwood", 1)

    stamp_pad(c, 9, 71, 8, 4, "moss", 4)
    stamp_pad(c, 16, 73, 7, 3, "green", 3)
    stamp_pad(c, 29, 72, 9, 4, "moss", 3)

    # 3. 4 Stepped Horizontal Deep-Emerald & Pine-Teal Cloud Tiers (occupies all 3x5 16x16 cells!)
    # Tier 4 (lowest wide sweeping cedar boughs, y=38..50, x=3..44)
    sculpt_cloud_pad(c, 13, 44, 10, 5, main_mat="foliage", sec_mat="teal", hi_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=93)
    sculpt_cloud_pad(c, 35, 45, 10, 5, main_mat="teal", sec_mat="foliage", hi_mat="midori", top_t=4, mid_t=2, shd_t=0, seed=94)
    sculpt_cloud_pad(c, 24, 46, 11, 5, main_mat="foliage", sec_mat="teal", hi_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=95)

    # Tier 3 (mid-crown horizontal shelves, y=25..37, x=5..42 — leaves red trunk glimpse at y=36..40!)
    sculpt_cloud_pad(c, 15, 30, 10, 5, main_mat="foliage", sec_mat="teal", hi_mat="green", top_t=6, mid_t=4, shd_t=1, seed=96)
    sculpt_cloud_pad(c, 33, 31, 10, 5, main_mat="foliage", sec_mat="teal", hi_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=97)
    sculpt_cloud_pad(c, 24, 32, 10, 5, main_mat="foliage", sec_mat="midori", hi_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=98)

    # Tier 2 (upper-mid cedar shelf, y=13..24, x=8..39)
    sculpt_cloud_pad(c, 18, 18, 10, 5, main_mat="foliage", sec_mat="midori", hi_mat="green", top_t=6, mid_t=4, shd_t=1, seed=99)
    sculpt_cloud_pad(c, 30, 19, 10, 5, main_mat="foliage", sec_mat="teal", hi_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=100)

    # Tier 1 (tall temple-cedar conical spire crown, y=3..14, x=11..36)
    sculpt_cloud_pad(c, 24, 10, 10, 4, main_mat="foliage", sec_mat="green", hi_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=101)
    sculpt_cloud_pad(c, 23, 5, 6, 3, main_mat="foliage", sec_mat="green", hi_mat="moss", top_t=6, mid_t=5, shd_t=2, seed=102)

    finalize_sprite(c, shadow_y_start=76)
    c.foot_shadow(8, 76, 32, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    allowed = load_palette(PALETTE_PATH)
    builders = {
        "se-w06-elder-shimenawa-sugi": build_elder_shimenawa_sugi,
        "se-w06-elder-momiji-waterfall": build_elder_momiji_waterfall,
        "se-w06-grove-sugi-pilgrim": build_grove_sugi_pilgrim,
        "se-w06-arch-bamboo-momiji": build_arch_bamboo_momiji,
        "se-w06-tree-ancient-sugi": build_tree_ancient_sugi,
    }
    for sprite_id in TARGETS:
        canvas = builders[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True, check_craft=True)
        assert rep.ok, f"{sprite_id} verify failed: {rep.errors}"
        assert rep.dark_outline_ratio == 0.0, f"{sprite_id} dk={rep.dark_outline_ratio}"
        assert rep.flat_rect_ratio <= 0.05, f"{sprite_id} fl={rep.flat_rect_ratio}"
        assert rep.unique_colors >= 10, f"{sprite_id} colors={rep.unique_colors}"
        assert rep.oklab_dl_span >= 45.0, f"{sprite_id} dL={rep.oklab_dl_span}"
        print(
            f"Generated {out_path.name:36s} ({canvas.w}x{canvas.h}) "
            f"colors={rep.unique_colors} dL={rep.oklab_dl_span:.1f} dk={rep.dark_outline_ratio:.2f} fl={rep.flat_rect_ratio:.2f}"
        )


if __name__ == "__main__":
    main()
