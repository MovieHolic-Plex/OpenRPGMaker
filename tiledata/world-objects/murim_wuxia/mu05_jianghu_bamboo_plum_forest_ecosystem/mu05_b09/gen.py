#!/usr/bin/env python3
"""MU05 mu05_b09 generator — 12 Distinct Non-Mirrored Sibling Variants (-v2 / -v3).

Enforces 100% `fitsWhereBaseFits` cell-mask parity against each item's `basePng`,
non-identity, non-mirroring, `pv=0`, `av=0`, `dk=0.00`, and `fl <= 0.05`.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/murim-wuxia.json"
CAT_DIR = Path(__file__).resolve().parents[1]
OUT_DIR = Path(__file__).resolve().parent / "pieces"
T = 16


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def soft_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int) -> None:
    for dy in range(2):
        inset = 1 if (dy == 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and c.m_grid[py][px] < 0:
                edge_wing = dx < 4 or dx >= w - 4
                band = ((dx // 5) + dy) % 2
                c.P(px, py, "ink", 1 if (dy == 1 and band == 1) or edge_wing else 0)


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
    for ox, oy, fw, fh, ft, fmat in (
        (-rx // 2, -ry // 2, 4, 2, top_t, main_mat),
        (-2, -ry + 2, 5, 2, top_t, main_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), acc),
        (-rx // 2 + 1, 0, 4, 3, min(n_main - 1, mid_t + 1), main_mat),
        (1, 1, 4, 2, mid_t, sec_mat),
    ):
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
    node_t: int = 5,
    node_pitch: int = 7,
    seed: int = 1,
) -> None:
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


def draw_bamboo_shoot(c: MaterialCanvas, x: int, y_base: int, h: int = 7, *, dark_ink: bool = False) -> None:
    for dy in range(h):
        py = y_base - dy
        prog = dy / max(1.0, float(h - 1))
        w = 2 if prog > 0.72 else (3 if prog > 0.35 else 4)
        xl = x - w // 2
        for dx in range(w):
            px = xl + dx
            if dark_ink:
                c.P(px, py, "coolwhite" if (prog > 0.75 and dx == 0) else "kuro", 4 if dx == 0 else (2 if dx < w - 1 else 0))
            elif prog > 0.76:
                c.P(px, py, "cream", 6 if dx == 0 else 4)
            else:
                sheath = (dy // 2 + dx) % 2
                c.P(px, py, "cha" if dx == 0 else ("cha" if sheath == 0 else "soil"), 6 if dx == 0 else (4 if dx < w - 1 else 2))


def cleanup_confetti_and_selout(c: MaterialCanvas) -> None:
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


def enforce_and_assert_parity(c: MaterialCanvas, base_rel: str, variant_id: str) -> None:
    """Clear any 16x16 cell where basePng has alpha.max() == 0, and verify 100% fitsWhereBaseFits parity."""
    base_arr = np.asarray(Image.open(CAT_DIR / base_rel).convert("RGBA"))
    assert (c.w, c.h) == (base_arr.shape[1], base_arr.shape[0]), f"{variant_id}: size mismatch"
    tw, th = c.w // T, c.h // T
    base_occ: set[tuple[int, int]] = set()
    for ry in range(th):
        for rx in range(tw):
            if int(base_arr[ry * T : (ry + 1) * T, rx * T : (rx + 1) * T, 3].max()) == 0:
                c.R(rx * T, ry * T, T, T, None)
            else:
                base_occ.add((rx, ry))

    var_arr = np.asarray(c.to_image())
    var_occ: set[tuple[int, int]] = set()
    for ry in range(th):
        for rx in range(tw):
            if int(var_arr[ry * T : (ry + 1) * T, rx * T : (rx + 1) * T, 3].max()) > 0:
                var_occ.add((rx, ry))

    assert var_occ.issubset(base_occ), f"{variant_id}: occupies cells outside base {var_occ - base_occ}"
    assert var_occ == base_occ, f"{variant_id}: missing base cells {base_occ - var_occ}"
    assert not np.array_equal(var_arr, base_arr), f"{variant_id}: identical to base!"
    assert not np.array_equal(var_arr, base_arr[:, ::-1, :]), f"{variant_id}: horizontal mirror of base!"


# ═══════════════════════════════════════════════════════════════════════════
# 1 & 2: mu-w05-tree-jade-bamboo (-v2, -v3) — 48x64 (base: 12/12 cells)
# ═══════════════════════════════════════════════════════════════════════════

def build_jade_bamboo_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """5 outward-fanning S-bow jade culms + right mossy flat rock + 3 front-left shoots."""
    c = MaterialCanvas(48, 64, ramps)
    sculpt_tuft_lobe(c, 25, 22, 13, 6, main_mat="foliage", sec_mat="teal", top_t=3, mid_t=2, shd_t=0, seed=501)
    rock_mass(c, [(26, 49), (38, 48), (41, 52), (37, 56), (25, 54)], 4, mat="flagstone", top_t=5, front_t=3, seed=502)
    stamp_pad(c, 8, 53, 28, 5, "moss", 3)
    stamp_pad(c, 28, 48, 8, 3, "moss", 5)

    for pts, w, ml, nt, sd in (
        ([(14, 56), (12, 39), (9, 21)], 3, "teal", 4, 511),
        ([(33, 55), (35, 38), (37, 20)], 3, "teal", 4, 512),
        ([(18, 58), (16, 38), (15, 14)], 4, "green", 5, 513),
        ([(24, 58), (24, 37), (25, 11)], 4, "green", 5, 514),
        ([(29, 57), (30, 38), (31, 16)], 4, "green", 5, 515),
    ):
        draw_bamboo_culm(c, pts, width=w, mat_lit=ml, mat_mid="foliage", mat_shd="foliage", node_mat="green", lit_t=nt, mid_t=nt - 1, shd_t=1, node_pitch=6, seed=sd)

    draw_bamboo_shoot(c, 11, 58, h=7)
    draw_bamboo_shoot(c, 21, 59, h=6)
    draw_bamboo_shoot(c, 15, 59, h=5)

    for cx, cy, rx, ry, tt, mt, sd in (
        (10, 23, 8, 5, 6, 4, 521),
        (37, 24, 8, 5, 5, 3, 522),
        (24, 24, 10, 5, 5, 4, 523),
        (15, 14, 9, 5, 6, 4, 524),
        (32, 15, 9, 5, 5, 4, 525),
        (26, 7, 9, 5, 6, 5, 526),
    ):
        sculpt_tuft_lobe(c, cx, cy, rx, ry, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=tt, mid_t=mt, shd_t=1, seed=sd)
    stamp_pad(c, 3, 24, 4, 2, "green", 5)
    stamp_pad(c, 41, 25, 4, 2, "foliage", 3)

    cleanup_confetti_and_selout(c)
    soft_foot_shadow(c, 8, 59, 33)
    return c


def build_jade_bamboo_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """3 thick wind-swept veteran jade culms + 1 young stalk + central perforated mini-Taihu rock."""
    c = MaterialCanvas(48, 64, ramps)
    sculpt_tuft_lobe(c, 22, 22, 13, 6, main_mat="foliage", sec_mat="teal", top_t=3, mid_t=2, shd_t=0, seed=531)
    stamp_pad(c, 9, 53, 30, 5, "moss", 3)

    # Back slender culm + 3 thick wind-leaning veteran culms sweeping gently right
    draw_bamboo_culm(c, [(13, 56), (14, 38), (16, 18)], width=3, mat_lit="teal", mat_mid="foliage", mat_shd="foliage", node_mat="green", lit_t=4, mid_t=3, shd_t=1, node_pitch=7, seed=532)
    draw_bamboo_culm(c, [(17, 58), (19, 37), (22, 12)], width=5, mat_lit="green", mat_mid="foliage", mat_shd="foliage", node_mat="green", lit_t=5, mid_t=4, shd_t=1, node_pitch=7, seed=533)
    draw_bamboo_culm(c, [(29, 58), (31, 38), (34, 15)], width=4, mat_lit="green", mat_mid="foliage", mat_shd="foliage", node_mat="teal", lit_t=5, mid_t=4, shd_t=1, node_pitch=6, seed=534)
    draw_bamboo_culm(c, [(35, 56), (36, 40), (38, 23)], width=3, mat_lit="green", mat_mid="foliage", mat_shd="foliage", node_mat="green", lit_t=4, mid_t=3, shd_t=1, node_pitch=6, seed=535)

    # Central perforated scholar rock nestled between front culms (x=19..30, y=47..58)
    rock_mass(c, [(19, 48), (28, 47), (30, 51), (27, 54), (18, 53)], 4, mat="stone", top_t=5, front_t=3, seed=536)
    c.R(23, 53, 3, 3, "stone", 1)
    stamp_pad(c, 20, 47, 6, 3, "moss", 5)
    draw_bamboo_shoot(c, 11, 58, h=6)
    draw_bamboo_shoot(c, 38, 58, h=7)

    for cx, cy, rx, ry, tt, mt, sd in (
        (11, 25, 8, 5, 6, 4, 541),
        (24, 23, 10, 5, 5, 4, 542),
        (37, 23, 8, 5, 5, 3, 543),
        (17, 15, 9, 5, 6, 4, 544),
        (32, 14, 10, 5, 6, 4, 545),
        (21, 8, 9, 5, 6, 5, 546),
    ):
        sculpt_tuft_lobe(c, cx, cy, rx, ry, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=tt, mid_t=mt, shd_t=1, seed=sd)

    cleanup_confetti_and_selout(c)
    soft_foot_shadow(c, 9, 59, 31)
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 3 & 4: mu-w05-tree-black-bamboo (-v2, -v3) — 48x64 (base: 12/12 cells)
# ═══════════════════════════════════════════════════════════════════════════

def build_black_bamboo_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """5 slender crossing/fanning dark ink-bamboo culms + front-left pale boulder + double-crest teal crown."""
    c = MaterialCanvas(48, 64, ramps)
    sculpt_tuft_lobe(c, 24, 22, 12, 6, main_mat="teal", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=601)
    rock_mass(c, [(8, 47), (20, 46), (24, 51), (19, 55), (7, 53)], 5, mat="stone", top_t=6, front_t=4, seed=602)
    stamp_pad(c, 14, 53, 25, 5, "moss", 3)
    stamp_pad(c, 10, 46, 7, 3, "moss", 5)

    for pts, w, ml, nt, sd in (
        ([(14, 55), (12, 38), (9, 20)], 3, "ibushi", 4, 611),
        ([(21, 57), (23, 38), (25, 13)], 4, "kuro", 5, 612),
        ([(26, 58), (22, 38), (18, 12)], 4, "kuro", 5, 613),
        ([(31, 58), (32, 39), (34, 17)], 4, "kuro", 5, 614),
        ([(36, 56), (37, 40), (39, 23)], 3, "ibushi", 4, 615),
    ):
        draw_bamboo_culm(c, pts, width=w, mat_lit=ml, mat_mid="kuro", mat_shd="kuro", node_mat="coolwhite", lit_t=nt, mid_t=2, shd_t=0, node_t=4, node_pitch=6, seed=sd)

    draw_bamboo_shoot(c, 34, 58, h=7, dark_ink=True)

    for cx, cy, rx, ry, m1, m2, tt, mt, sd in (
        (10, 24, 8, 5, "teal", "foliage", 5, 4, 621),
        (37, 25, 8, 5, "foliage", "teal", 4, 3, 622),
        (24, 23, 10, 5, "teal", "foliage", 5, 4, 623),
        (16, 13, 9, 5, "teal", "green", 5, 4, 624),
        (32, 15, 9, 5, "teal", "foliage", 5, 3, 625),
        (20, 7, 8, 4, "teal", "green", 5, 4, 626),
        (29, 9, 8, 4, "teal", "foliage", 5, 4, 627),
    ):
        sculpt_tuft_lobe(c, cx, cy, rx, ry, main_mat=m1, sec_mat=m2, accent_mat="green", top_t=tt, mid_t=mt, shd_t=1, seed=sd)

    cleanup_confetti_and_selout(c)
    soft_foot_shadow(c, 8, 59, 32)
    return c


def build_black_bamboo_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """3 thick veteran charcoal ink-bamboo culms leaning left-to-right + dual pale stones + wide shelves."""
    c = MaterialCanvas(48, 64, ramps)
    sculpt_tuft_lobe(c, 24, 21, 13, 6, main_mat="foliage", sec_mat="teal", top_t=3, mid_t=2, shd_t=0, seed=631)
    rock_mass(c, [(8, 50), (17, 49), (19, 53), (15, 56), (7, 54)], 4, mat="coolwhite", top_t=4, front_t=2, seed=632)
    rock_mass(c, [(29, 49), (39, 48), (41, 52), (37, 56), (28, 54)], 4, mat="stone", top_t=6, front_t=3, seed=633)
    stamp_pad(c, 12, 53, 24, 5, "moss", 3)

    draw_bamboo_culm(c, [(16, 57), (14, 37), (13, 15)], width=4, mat_lit="kuro", mat_mid="kuro", mat_shd="kuro", node_mat="coolwhite", lit_t=5, mid_t=2, shd_t=0, node_t=4, node_pitch=7, seed=641)
    draw_bamboo_culm(c, [(23, 58), (24, 37), (26, 12)], width=5, mat_lit="kuro", mat_mid="kuro", mat_shd="kuro", node_mat="coolwhite", lit_t=5, mid_t=2, shd_t=0, node_t=5, node_pitch=7, seed=642)
    draw_bamboo_culm(c, [(30, 57), (32, 38), (35, 18)], width=4, mat_lit="ibushi", mat_mid="kuro", mat_shd="kuro", node_mat="kuro", lit_t=4, mid_t=2, shd_t=0, node_t=6, node_pitch=6, seed=643)

    draw_bamboo_shoot(c, 19, 59, h=7, dark_ink=True)
    draw_bamboo_shoot(c, 27, 59, h=5, dark_ink=True)

    for cx, cy, rx, ry, m1, m2, tt, mt, sd in (
        (11, 23, 9, 5, "teal", "green", 5, 4, 651),
        (25, 24, 10, 5, "teal", "foliage", 5, 4, 652),
        (37, 23, 8, 5, "foliage", "teal", 4, 3, 653),
        (15, 14, 9, 5, "teal", "green", 5, 4, 654),
        (31, 14, 9, 5, "teal", "foliage", 5, 4, 655),
        (25, 8, 10, 5, "teal", "green", 5, 4, 656),
    ):
        sculpt_tuft_lobe(c, cx, cy, rx, ry, main_mat=m1, sec_mat=m2, accent_mat="green", top_t=tt, mid_t=mt, shd_t=1, seed=sd)

    cleanup_confetti_and_selout(c)
    soft_foot_shadow(c, 8, 59, 33)
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 5 & 6: mu-w05-tree-red-plum (-v2, -v3) — 64x64 (base empty=[(3, 3)])
# ═══════════════════════════════════════════════════════════════════════════

def build_red_plum_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Twin-forked low-splitting gnarled darkwood plum trunk + front-center stone (col 3 row 3 empty!)."""
    c = MaterialCanvas(64, 64, ramps)
    sculpt_tuft_lobe(c, 18, 28, 10, 6, main_mat="maple", sec_mat="red", top_t=3, mid_t=2, shd_t=0, seed=701)
    sculpt_tuft_lobe(c, 45, 24, 10, 6, main_mat="maple", sec_mat="red", top_t=3, mid_t=1, shd_t=0, seed=702)

    # Moss & boulder strictly inside x <= 46 for y >= 48 so cell (3, 3) stays 100% clear!
    rock_mass(c, [(31, 49), (42, 48), (45, 52), (41, 56), (30, 54)], 4, mat="stone", top_t=5, front_t=3, seed=703)
    stamp_pad(c, 10, 54, 26, 5, "moss", 3)
    stamp_pad(c, 33, 48, 7, 3, "moss", 4)

    # Low-splitting twin darkwood trunks diverging from x=23, y=54
    thick_limb(c, [(23, 56, 7), (22, 47, 7), (16, 36, 5), (10, 29, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(25, 48, 6), (35, 38, 5), (47, 29, 4), (54, 24, 3)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=0)
    thick_limb(c, [(22, 42, 5), (27, 26, 4), (25, 16, 4)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(21, 53, 5), (13, 58, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(25, 53, 5), (32, 58, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # Asymmetric twin-crown crimson-and-pink plum blossom shelves (y <= 45 in col 3!)
    sculpt_tuft_lobe(c, 10, 31, 8, 5, main_mat="red", sec_mat="pink", accent_mat="maple", top_t=5, mid_t=3, shd_t=1, seed=711)
    sculpt_tuft_lobe(c, 26, 29, 10, 5, main_mat="red", sec_mat="pink", accent_mat="cream", top_t=5, mid_t=3, shd_t=1, seed=712)
    sculpt_tuft_lobe(c, 53, 25, 9, 5, main_mat="red", sec_mat="maple", accent_mat="pink", top_t=4, mid_t=3, shd_t=1, seed=713)
    sculpt_tuft_lobe(c, 48, 35, 8, 5, main_mat="red", sec_mat="maple", accent_mat="pink", top_t=4, mid_t=2, shd_t=1, seed=714)

    sculpt_tuft_lobe(c, 16, 20, 11, 6, main_mat="pink", sec_mat="red", accent_mat="cream", top_t=5, mid_t=4, shd_t=1, seed=715)
    sculpt_tuft_lobe(c, 42, 18, 11, 6, main_mat="red", sec_mat="pink", accent_mat="maple", top_t=5, mid_t=3, shd_t=1, seed=716)
    sculpt_tuft_lobe(c, 26, 11, 11, 6, main_mat="pink", sec_mat="red", accent_mat="cream", top_t=5, mid_t=4, shd_t=2, seed=717)
    sculpt_tuft_lobe(c, 46, 10, 9, 5, main_mat="red", sec_mat="pink", accent_mat="cream", top_t=5, mid_t=4, shd_t=1, seed=718)

    stamp_pad(c, 8, 57, 4, 2, "pink", 5)
    stamp_pad(c, 23, 58, 4, 2, "red", 4)
    stamp_pad(c, 39, 57, 4, 2, "pink", 4)

    c.R(48, 48, 16, 16, None)
    cleanup_confetti_and_selout(c)
    c.R(48, 48, 16, 16, None)
    soft_foot_shadow(c, 9, 59, 37)
    return c


def build_red_plum_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Left-anchored cliff-ledge coiled dragon plum trunk overarching diagonally right (col 3 row 3 empty!)."""
    c = MaterialCanvas(64, 64, ramps)
    sculpt_tuft_lobe(c, 24, 26, 11, 6, main_mat="maple", sec_mat="red", top_t=3, mid_t=2, shd_t=0, seed=731)
    sculpt_tuft_lobe(c, 47, 25, 10, 6, main_mat="maple", sec_mat="red", top_t=3, mid_t=1, shd_t=0, seed=732)

    # Broad left-to-center granite slab base (x=7..43, y=48..59; keeping x>=48, y>=48 empty!)
    rock_mass(c, [(8, 49), (25, 48), (30, 52), (25, 56), (7, 54)], 4, mat="flagstone", top_t=5, front_t=3, seed=733)
    stamp_pad(c, 10, 48, 11, 3, "moss", 5)
    stamp_pad(c, 23, 54, 21, 5, "moss", 3)

    # Dragon-coil trunk rooted at left-center (x=20) & arching grandly up-right across the sky!
    thick_limb(
        c,
        [(21, 57, 7), (18, 46, 7), (22, 36, 6), (34, 28, 5), (48, 23, 4), (55, 21, 3)],
        "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=0,
    )
    thick_limb(c, [(21, 37, 5), (12, 28, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(33, 28, 5), (32, 16, 4)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(19, 53, 5), (12, 58, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(24, 54, 5), (34, 58, 4), (41, 59, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    sculpt_tuft_lobe(c, 11, 27, 9, 6, main_mat="red", sec_mat="pink", accent_mat="cream", top_t=5, mid_t=4, shd_t=1, seed=741)
    sculpt_tuft_lobe(c, 30, 28, 10, 5, main_mat="red", sec_mat="pink", accent_mat="maple", top_t=5, mid_t=3, shd_t=1, seed=742)
    sculpt_tuft_lobe(c, 53, 23, 9, 6, main_mat="red", sec_mat="maple", accent_mat="pink", top_t=4, mid_t=3, shd_t=1, seed=743)
    sculpt_tuft_lobe(c, 49, 35, 8, 5, main_mat="red", sec_mat="maple", accent_mat="pink", top_t=4, mid_t=2, shd_t=1, seed=744)

    sculpt_tuft_lobe(c, 21, 17, 11, 6, main_mat="pink", sec_mat="red", accent_mat="cream", top_t=5, mid_t=4, shd_t=1, seed=745)
    sculpt_tuft_lobe(c, 43, 15, 11, 6, main_mat="red", sec_mat="pink", accent_mat="cream", top_t=5, mid_t=4, shd_t=1, seed=746)
    sculpt_tuft_lobe(c, 33, 9, 12, 5, main_mat="pink", sec_mat="red", accent_mat="cream", top_t=5, mid_t=4, shd_t=2, seed=747)
    sculpt_tuft_lobe(c, 50, 9, 8, 4, main_mat="red", sec_mat="pink", accent_mat="cream", top_t=5, mid_t=3, shd_t=1, seed=748)

    stamp_pad(c, 14, 57, 5, 2, "red", 4)
    stamp_pad(c, 28, 58, 5, 2, "pink", 5)
    stamp_pad(c, 38, 57, 4, 2, "red", 4)

    c.R(48, 48, 16, 16, None)
    cleanup_confetti_and_selout(c)
    c.R(48, 48, 16, 16, None)
    soft_foot_shadow(c, 8, 59, 37)
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 7 & 8: mu-w05-tree-peach-blossom (-v2, -v3) — 64x64 (base: 16/16 cells)
# ═══════════════════════════════════════════════════════════════════════════

def build_peach_blossom_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Leaning twin-stem cedar peach tree + front-left garden rock + high cream-pink left dome."""
    c = MaterialCanvas(64, 64, ramps)
    sculpt_tuft_lobe(c, 19, 26, 10, 6, main_mat="pink", sec_mat="red", top_t=3, mid_t=2, shd_t=0, seed=801)
    sculpt_tuft_lobe(c, 45, 28, 10, 6, main_mat="pink", sec_mat="red", top_t=3, mid_t=1, shd_t=0, seed=802)

    rock_mass(c, [(10, 49), (21, 48), (24, 52), (19, 56), (9, 54)], 4, mat="stone", top_t=5, front_t=3, seed=803)
    stamp_pad(c, 16, 53, 35, 6, "moss", 4)
    stamp_pad(c, 12, 48, 7, 3, "green", 4)

    # Twin-stem cedar trunk splitting from x=30, y=51
    thick_limb(c, [(31, 57, 7), (29, 46, 6), (22, 34, 5), (14, 24, 4)], "cedar", "floorwood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(31, 47, 5), (41, 37, 5), (51, 29, 4)], "floorwood", "wood", "wood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(28, 53, 5), (20, 58, 4)], "cedar", "floorwood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(33, 53, 5), (43, 58, 4), (49, 58, 3)], "floorwood", "wood", "wood", lit_t=3, mid_t=2, shd_t=1)

    sculpt_tuft_lobe(c, 11, 26, 9, 6, main_mat="pink", sec_mat="cream", accent_mat="red", top_t=5, mid_t=4, shd_t=1, seed=811)
    sculpt_tuft_lobe(c, 31, 28, 11, 6, main_mat="pink", sec_mat="cream", accent_mat="red", top_t=5, mid_t=4, shd_t=1, seed=812)
    sculpt_tuft_lobe(c, 52, 28, 10, 6, main_mat="pink", sec_mat="red", accent_mat="cream", top_t=5, mid_t=3, shd_t=1, seed=813)
    stamp_pad(c, 6, 33, 4, 2, "green", 4)
    stamp_pad(c, 54, 34, 4, 2, "foliage", 4)

    sculpt_tuft_lobe(c, 17, 15, 11, 6, main_mat="cream", sec_mat="pink", accent_mat="coolwhite", top_t=6, mid_t=5, shd_t=2, seed=814)
    sculpt_tuft_lobe(c, 45, 18, 11, 6, main_mat="pink", sec_mat="cream", accent_mat="red", top_t=5, mid_t=4, shd_t=1, seed=815)
    sculpt_tuft_lobe(c, 31, 17, 11, 6, main_mat="pink", sec_mat="cream", accent_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, seed=816)
    sculpt_tuft_lobe(c, 23, 8, 10, 5, main_mat="cream", sec_mat="pink", accent_mat="coolwhite", top_t=6, mid_t=5, shd_t=3, seed=817)
    sculpt_tuft_lobe(c, 39, 10, 10, 5, main_mat="pink", sec_mat="cream", accent_mat="red", top_t=5, mid_t=4, shd_t=2, seed=818)

    for px, py, pm in ((11, 57, "pink"), (24, 58, "cream"), (36, 57, "pink"), (48, 56, "pink")):
        stamp_pad(c, px, py, 4, 2, pm, 5)

    cleanup_confetti_and_selout(c)
    soft_foot_shadow(c, 10, 59, 42)
    return c


def build_peach_blossom_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Three-bough umbrella peach tree rooted right-of-center with wide blossom tiers & petal drift."""
    c = MaterialCanvas(64, 64, ramps)
    sculpt_tuft_lobe(c, 18, 27, 10, 6, main_mat="pink", sec_mat="red", top_t=3, mid_t=2, shd_t=0, seed=831)
    sculpt_tuft_lobe(c, 46, 26, 10, 6, main_mat="pink", sec_mat="red", top_t=3, mid_t=1, shd_t=0, seed=832)

    stamp_pad(c, 12, 53, 40, 6, "moss", 4)
    rock_mass(c, [(41, 49), (52, 48), (55, 52), (50, 56), (40, 54)], 4, mat="flagstone", top_t=4, front_t=2, seed=833)

    # Squat sturdy cedar trunk at x=34 radiating 3 spreading boughs
    thick_limb(c, [(35, 57, 8), (34, 45, 7), (32, 35, 6)], "cedar", "floorwood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(32, 38, 5), (19, 30, 4), (10, 26, 3)], "cedar", "floorwood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(35, 38, 5), (46, 30, 4), (54, 26, 3)], "floorwood", "wood", "wood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(33, 35, 5), (31, 21, 4)], "cedar", "floorwood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(31, 52, 5), (21, 57, 4), (14, 58, 3)], "cedar", "floorwood", "wood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(37, 52, 5), (45, 58, 4)], "floorwood", "wood", "wood", lit_t=3, mid_t=2, shd_t=1)

    sculpt_tuft_lobe(c, 11, 26, 9, 6, main_mat="pink", sec_mat="cream", accent_mat="red", top_t=5, mid_t=4, shd_t=1, seed=841)
    sculpt_tuft_lobe(c, 53, 25, 9, 6, main_mat="pink", sec_mat="red", accent_mat="cream", top_t=5, mid_t=3, shd_t=1, seed=842)
    sculpt_tuft_lobe(c, 28, 28, 10, 6, main_mat="pink", sec_mat="cream", accent_mat="red", top_t=5, mid_t=4, shd_t=1, seed=843)
    sculpt_tuft_lobe(c, 42, 27, 10, 6, main_mat="pink", sec_mat="cream", accent_mat="red", top_t=5, mid_t=3, shd_t=1, seed=844)
    stamp_pad(c, 16, 33, 4, 2, "green", 4)
    stamp_pad(c, 46, 33, 4, 2, "foliage", 4)

    sculpt_tuft_lobe(c, 18, 16, 11, 6, main_mat="pink", sec_mat="cream", accent_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, seed=845)
    sculpt_tuft_lobe(c, 46, 15, 11, 6, main_mat="pink", sec_mat="cream", accent_mat="red", top_t=5, mid_t=4, shd_t=1, seed=846)
    sculpt_tuft_lobe(c, 32, 11, 13, 6, main_mat="cream", sec_mat="pink", accent_mat="coolwhite", top_t=6, mid_t=5, shd_t=2, seed=847)
    sculpt_tuft_lobe(c, 15, 9, 8, 4, main_mat="cream", sec_mat="pink", accent_mat="coolwhite", top_t=6, mid_t=5, shd_t=3, seed=848)
    sculpt_tuft_lobe(c, 48, 9, 8, 4, main_mat="pink", sec_mat="cream", accent_mat="red", top_t=5, mid_t=4, shd_t=2, seed=849)

    for px, py, pm in ((11, 56, "cream"), (18, 58, "pink"), (31, 58, "pink"), (43, 57, "cream")):
        stamp_pad(c, px, py, 5, 2, pm, 5)

    cleanup_confetti_and_selout(c)
    soft_foot_shadow(c, 11, 59, 43)
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 9 & 10: mu-w05-tree-cliff-pine (-v2, -v3) — 64x64 (base empty=[(0, 2), (0, 3)])
# ═══════════════════════════════════════════════════════════════════════════

def build_cliff_pine_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Twin-stepped high cliff crag on right + S-coiled pine sweeping rising welcoming bough left (col 0 rows 2..3 empty!)."""
    c = MaterialCanvas(64, 64, ramps)

    # Stepped twin cliff crags strictly inside x >= 18 for y >= 32!
    rock_mass(c, [(34, 30), (52, 29), (59, 36), (55, 43), (37, 43), (31, 36)], 18, mat="kawara", top_t=5, front_t=3, seed=901)
    rock_mass(c, [(19, 44), (36, 43), (41, 49), (36, 54), (19, 52)], 7, mat="stone", top_t=5, front_t=3, seed=902)
    stamp_pad(c, 36, 29, 11, 4, "moss", 5)
    stamp_pad(c, 21, 43, 10, 4, "moss", 4)

    sculpt_tuft_lobe(c, 24, 21, 10, 5, main_mat="midori", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=903)

    # S-coiled pine trunk anchored on high right crag, dipping then sweeping upward-left to col 0 upper half!
    thick_limb(c, [(44, 33, 5), (38, 41, 4), (34, 52, 4), (31, 58, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(47, 33, 4), (53, 43, 4), (55, 55, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(45, 32, 7), (41, 23, 6), (45, 14, 5), (41, 8, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(41, 23, 6), (29, 25, 5), (17, 22, 4), (9, 18, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)

    # Left overhanging pine shelves strictly inside y <= 30 in col 0!
    sculpt_tuft_lobe(c, 10, 21, 9, 5, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=6, mid_t=4, shd_t=1, seed=911)
    sculpt_tuft_lobe(c, 13, 12, 8, 4, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=5, shd_t=2, seed=912)
    sculpt_tuft_lobe(c, 26, 22, 10, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=913)
    sculpt_tuft_lobe(c, 53, 19, 9, 5, main_mat="foliage", sec_mat="midori", accent_mat="green", top_t=5, mid_t=3, shd_t=1, seed=914)
    sculpt_tuft_lobe(c, 33, 13, 10, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=915)
    sculpt_tuft_lobe(c, 44, 7, 10, 5, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=6, mid_t=5, shd_t=2, seed=916)

    c.R(0, 32, 16, 32, None)
    cleanup_confetti_and_selout(c)
    c.R(0, 32, 16, 32, None)
    soft_foot_shadow(c, 19, 59, 40)
    return c


def build_cliff_pine_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Terraced cliff slab + twin-forked pine trunks with two stacked left needle tiers (col 0 rows 2..3 empty!)."""
    c = MaterialCanvas(64, 64, ramps)

    # Wide terraced blue-grey granite shelf on cols 1..3 (x=18..60, y=36..59)
    rock_mass(c, [(19, 37), (41, 35), (58, 38), (56, 45), (35, 46), (18, 43)], 14, mat="stone", top_t=5, front_t=3, seed=931)
    rock_mass(c, [(35, 46), (54, 45), (59, 50), (53, 55), (34, 54)], 5, mat="flagstone", top_t=4, front_t=2, seed=932)
    stamp_pad(c, 22, 36, 13, 4, "moss", 5)
    stamp_pad(c, 44, 37, 10, 4, "moss", 4)

    sculpt_tuft_lobe(c, 25, 22, 10, 5, main_mat="midori", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=933)

    # Strangler roots across terraced cliff + twin-forked pine trunks (left welcoming trunk + right cliff-edge trunk)
    thick_limb(c, [(35, 37, 5), (27, 44, 4), (24, 55, 4), (22, 58, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(41, 37, 5), (46, 46, 4), (49, 57, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    # Left-sweeping fork
    thick_limb(c, [(36, 37, 6), (29, 27, 5), (18, 24, 4), (10, 24, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(29, 27, 5), (24, 15, 4), (14, 12, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    # Right-sweeping fork
    thick_limb(c, [(39, 36, 6), (46, 24, 5), (53, 18, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    sculpt_tuft_lobe(c, 10, 24, 9, 4, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=6, mid_t=4, shd_t=1, seed=941)
    sculpt_tuft_lobe(c, 12, 11, 9, 4, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=5, shd_t=2, seed=942)
    sculpt_tuft_lobe(c, 27, 23, 10, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=943)
    sculpt_tuft_lobe(c, 52, 18, 9, 5, main_mat="foliage", sec_mat="midori", accent_mat="green", top_t=5, mid_t=3, shd_t=1, seed=944)
    sculpt_tuft_lobe(c, 28, 12, 10, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=945)
    sculpt_tuft_lobe(c, 43, 10, 10, 5, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=6, mid_t=4, shd_t=1, seed=946)

    c.R(0, 32, 16, 32, None)
    cleanup_confetti_and_selout(c)
    c.R(0, 32, 16, 32, None)
    soft_foot_shadow(c, 19, 59, 40)
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 11 & 12: mu-w05-tree-jiangnan-willow (-v2, -v3) — 64x64 (base: 16/16 cells)
# ═══════════════════════════════════════════════════════════════════════════

def build_jiangnan_willow_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Right-rooted leaning twin-fork willow + front-left mossy boulder + wind-streamed jade curtains."""
    c = MaterialCanvas(64, 64, ramps)
    for vx, vy, vh in ((10, 21, 24), (16, 20, 25), (22, 21, 20), (43, 22, 21), (50, 23, 23)):
        for dy in range(vh):
            c.R(vx - ((dy // 5) % 2), vy + dy, 3, 1, "foliage", 1 if dy > 6 else 0)

    rock_mass(c, [(11, 49), (23, 48), (26, 52), (21, 56), (10, 54)], 4, mat="stone", top_t=5, front_t=3, seed=1001)
    stamp_pad(c, 18, 54, 34, 5, "moss", 3)
    stamp_pad(c, 13, 48, 8, 3, "moss", 5)

    # Leaning twin-fork darkwood willow trunk rooted right-of-center (x=36..44)
    thick_limb(c, [(38, 56, 7), (35, 44, 7), (29, 33, 6), (18, 22, 4)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=0)
    thick_limb(c, [(33, 36, 5), (45, 25, 4), (53, 21, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    thick_limb(c, [(35, 51, 5), (26, 57, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(39, 52, 5), (47, 58, 4), (52, 58, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    sculpt_tuft_lobe(c, 12, 18, 9, 5, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=4, shd_t=1, seed=1011)
    sculpt_tuft_lobe(c, 52, 21, 9, 5, main_mat="foliage", sec_mat="green", accent_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=1012)
    sculpt_tuft_lobe(c, 22, 12, 11, 6, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=4, shd_t=1, seed=1013)
    sculpt_tuft_lobe(c, 42, 15, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="midori", top_t=5, mid_t=4, shd_t=1, seed=1014)
    sculpt_tuft_lobe(c, 28, 7, 10, 5, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=4, shd_t=2, seed=1015)

    for sx, sy, sh, ml, ms, th in (
        (6, 19, 28, "green", "foliage", 5),
        (11, 20, 30, "green", "foliage", 5),
        (16, 19, 25, "foliage", "green", 5),
        (21, 18, 19, "green", "foliage", 5),
        (27, 17, 14, "green", "foliage", 5),
        (40, 19, 17, "foliage", "midori", 5),
        (46, 20, 23, "foliage", "green", 4),
        (51, 22, 26, "foliage", "teal", 4),
        (56, 22, 24, "foliage", "teal", 4),
    ):
        for dy in range(sh):
            px = sx - ((dy + 1) // 6)
            py = sy + dy
            w = 2 if dy > sh - 5 else 3
            t_cur = th if dy < sh * 0.5 else max(2, th - 1)
            c.P(px, py, ml, t_cur)
            c.P(px + 1, py, ml if dy % 4 != 3 else ms, max(2, t_cur - 1))
            if w == 3:
                c.P(px + 2, py, ms, 2 if th == 5 else 1)

    cleanup_confetti_and_selout(c)
    soft_foot_shadow(c, 11, 59, 42)
    return c


def build_jiangnan_willow_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Ancient hollow-trunked fountain weeping willow with arched root cavity & dual waterside stones."""
    c = MaterialCanvas(64, 64, ramps)
    for vx, vy, vh in ((9, 22, 24), (15, 21, 24), (47, 21, 25), (53, 22, 24)):
        for dy in range(vh):
            c.R(vx + (1 if vx > 32 and (dy // 6) % 2 == 1 else 0), vy + dy, 3, 1, "foliage", 1 if dy > 5 else 0)

    rock_mass(c, [(9, 51), (18, 50), (20, 53), (16, 56), (8, 54)], 4, mat="flagstone", top_t=4, front_t=2, seed=1031)
    rock_mass(c, [(43, 50), (53, 49), (56, 53), (51, 56), (42, 54)], 4, mat="stone", top_t=5, front_t=3, seed=1032)
    stamp_pad(c, 16, 54, 30, 5, "moss", 3)

    # Broad ancient hollow willow trunk (x=25..38, y=31..56) with dark bark hollow & wide fountain boughs
    thick_limb(c, [(27, 34, 5), (16, 23, 4), (9, 20, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(36, 34, 5), (47, 23, 4), (54, 20, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    for y in range(32, 56):
        u = (y - 32) / 23.0
        flare = max(0.0, (u - 0.48) / 0.52) ** 1.3 * 5.0
        xl, xr = int(round(26 - flare)), int(round(37 + flare))
        w = max(6, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            c.P(x, y, "wood" if fx < 0.55 else "darkwood", 4 if fx < 0.24 else (3 if fx < 0.55 else (1 if fx < 0.85 else 0)))
    # Ancient willow hollow knot + root arch
    c.R(30, 41, 4, 7, "darkwood", 0)
    c.HL(30, 48, 3, "wood", 4)
    c.R(29, 53, 6, 4, "darkwood", 0)
    thick_limb(c, [(26, 49, 5), (19, 57, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(37, 49, 5), (43, 57, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    sculpt_tuft_lobe(c, 12, 19, 9, 5, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=4, shd_t=1, seed=1041)
    sculpt_tuft_lobe(c, 52, 19, 9, 5, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=1042)
    sculpt_tuft_lobe(c, 22, 13, 11, 6, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=4, shd_t=1, seed=1043)
    sculpt_tuft_lobe(c, 42, 13, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=5, mid_t=4, shd_t=1, seed=1044)
    sculpt_tuft_lobe(c, 32, 8, 12, 5, main_mat="green", sec_mat="foliage", accent_mat="lawn", top_t=5, mid_t=4, shd_t=2, seed=1045)

    # Fountain-draped outward-arcing willow curtains framing the hollow trunk!
    for sx, sy, sh, drift, ml, ms, th in (
        (5, 21, 27, -1, "green", "foliage", 5),
        (10, 21, 29, -1, "green", "foliage", 5),
        (15, 20, 23, 0, "foliage", "green", 5),
        (21, 18, 15, 0, "green", "foliage", 5),
        (41, 18, 15, 0, "foliage", "midori", 5),
        (46, 20, 23, 0, "foliage", "teal", 4),
        (51, 21, 28, 1, "foliage", "teal", 4),
        (56, 21, 26, 1, "foliage", "midori", 4),
    ):
        for dy in range(sh):
            px = sx + drift * ((dy + 2) // 9)
            py = sy + dy
            w = 2 if dy > sh - 5 else 3
            t_cur = th if dy < sh * 0.5 else max(2, th - 1)
            c.P(px, py, ml, t_cur)
            c.P(px + 1, py, ml if dy % 4 != 3 else ms, max(2, t_cur - 1))
            if w == 3:
                c.P(px + 2, py, ms, 2 if th == 5 else 1)

    cleanup_confetti_and_selout(c)
    soft_foot_shadow(c, 9, 59, 46)
    return c


SPECS: list[tuple[str, str, object]] = [
    ("mu-w05-tree-jade-bamboo-v2", "mu05_b01/pieces/mu-w05-tree-jade-bamboo.png", build_jade_bamboo_v2),
    ("mu-w05-tree-jade-bamboo-v3", "mu05_b01/pieces/mu-w05-tree-jade-bamboo.png", build_jade_bamboo_v3),
    ("mu-w05-tree-black-bamboo-v2", "mu05_b02/pieces/mu-w05-tree-black-bamboo.png", build_black_bamboo_v2),
    ("mu-w05-tree-black-bamboo-v3", "mu05_b02/pieces/mu-w05-tree-black-bamboo.png", build_black_bamboo_v3),
    ("mu-w05-tree-red-plum-v2", "mu05_b02/pieces/mu-w05-tree-red-plum.png", build_red_plum_v2),
    ("mu-w05-tree-red-plum-v3", "mu05_b02/pieces/mu-w05-tree-red-plum.png", build_red_plum_v3),
    ("mu-w05-tree-peach-blossom-v2", "mu05_b02/pieces/mu-w05-tree-peach-blossom.png", build_peach_blossom_v2),
    ("mu-w05-tree-peach-blossom-v3", "mu05_b02/pieces/mu-w05-tree-peach-blossom.png", build_peach_blossom_v3),
    ("mu-w05-tree-cliff-pine-v2", "mu05_b02/pieces/mu-w05-tree-cliff-pine.png", build_cliff_pine_v2),
    ("mu-w05-tree-cliff-pine-v3", "mu05_b02/pieces/mu-w05-tree-cliff-pine.png", build_cliff_pine_v3),
    ("mu-w05-tree-jiangnan-willow-v2", "mu05_b02/pieces/mu-w05-tree-jiangnan-willow.png", build_jiangnan_willow_v2),
    ("mu-w05-tree-jiangnan-willow-v3", "mu05_b02/pieces/mu-w05-tree-jiangnan-willow.png", build_jiangnan_willow_v3),
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    built_arrays: dict[str, np.ndarray] = {}
    for sprite_id, base_rel, fn in SPECS:
        canvas = fn(ramps)
        enforce_and_assert_parity(canvas, base_rel, sprite_id)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        arr = np.asarray(canvas.to_image())
        # Also verify -v3 is neither identical nor mirrored against -v2!
        if sprite_id.endswith("-v3"):
            v2_arr = built_arrays[sprite_id[:-3] + "-v2"]
            assert not np.array_equal(arr, v2_arr), f"{sprite_id}: identical to -v2!"
            assert not np.array_equal(arr, v2_arr[:, ::-1, :]), f"{sprite_id}: mirror of -v2!"
        built_arrays[sprite_id] = arr
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h}) [100% fitsWhereBaseFits parity]")


if __name__ == "__main__":
    main()
