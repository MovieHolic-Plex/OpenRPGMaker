#!/usr/bin/env python3
"""sn05_b02 generator: Snow North Boreal Trees (5 sprites).

Sprites:
  - sn-w05-tree-glacial-spruce (48x64)
  - sn-w05-tree-frost-birch (48x64)
  - sn-w05-tree-twin-snow-birch (48x64)
  - sn-w05-tree-icicle-willow (64x64)
  - sn-w05-tree-winter-rowan (48x64)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/snow-north.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = (
    "sn-w05-tree-glacial-spruce",
    "sn-w05-tree-frost-birch",
    "sn-w05-tree-twin-snow-birch",
    "sn-w05-tree-icicle-willow",
    "sn-w05-tree-winter-rowan",
)


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px cluster (never 1px confetti)."""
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
    """Sculpt a curved 2-6px 3D root, birch trunk, or bough with 45-deg top-left lighting."""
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
                step_j = (h32(px // 2, py // 3, idx + 11) % 3) - 1
                if frac <= 0.32:
                    c.P(px, py, mat_lit, max(1, lit_t + (0 if step_j >= 0 else -1)))
                elif frac <= 0.68:
                    c.P(px, py, mat_mid, max(1, mid_t + (1 if step_j > 0 else 0)))
                else:
                    c.P(px, py, mat_shd, max(0, shd_t))


def draw_snowdrift_mound(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, seed: int = 1) -> None:
    """Multi-lobed 3/4 snowdrift pillow around roots with stepped 3x2 facets."""
    lobes = [
        (cx - int(rx * 0.45), cy + 1, max(3, int(rx * 0.56)), max(2, int(ry * 0.82))),
        (cx + int(rx * 0.44), cy + 1, max(3, int(rx * 0.54)), max(2, int(ry * 0.78))),
        (cx, cy - 1, max(4, int(rx * 0.68)), max(3, ry)),
    ]
    mask: set[tuple[int, int]] = set()
    for idx, (lx, ly, lrx, lry) in enumerate(lobes):
        for dy in range(-lry, lry + 1):
            ny = dy / max(1.0, float(lry))
            span = int(round(lrx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.88))))
            if span < 2:
                continue
            j = (h32((dy + lry) // 2, idx, seed) % 3) - 1
            for dx in range(-span + j, span + 1):
                mask.add((lx + dx, ly + dy))

    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 19) % 3) - 1) * 0.14
        lit = -0.45 * nx - 0.75 * ny + cj
        dn_out = (x, y + 1) not in mask
        if dn_out and ny > 0.15:
            c.P(x, y, "coolwhite" if nx < 0.2 else "blue", 0 if nx > 0.25 else 1)
        elif lit > 0.34:
            c.P(x, y, "white", 6 if (bx + by) % 2 == 0 else 5)
        elif lit > 0.08:
            c.P(x, y, "coolwhite", 5 if bx % 2 == 0 else 4)
        elif lit > -0.22:
            c.P(x, y, "white", 4 if by % 2 == 0 else 3)
        else:
            c.P(x, y, "coolwhite", 2 if lit > -0.44 else 1)


def paint_birch_trunk(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    *,
    lit_bias: float = 0.0,
    seed: int = 1,
) -> None:
    """Paint a curved pale cream-white silver-birch trunk with dark horizontal lenticel notches & scarred base."""
    track: list[tuple[int, int, int]] = []
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(int(abs(y1 - y0)), int(abs(x1 - x0)), 1)
        for k in range(steps + 1):
            u = k / steps
            cx = int(round(x0 + (x1 - x0) * u))
            cy = int(round(y0 + (y1 - y0) * u))
            w = max(3, int(round(w0 + (w1 - w0) * u)))
            track.append((cx, cy, w))

    y_vals = [p[1] for p in track]
    y_min, y_max = min(y_vals), max(y_vals)
    seen_y: dict[int, tuple[int, int]] = {}
    for cx, cy, w in track:
        seen_y[cy] = (cx, w)

    for cy, (cx, w) in sorted(seen_y.items()):
        xl = cx - w // 2
        xr = xl + w - 1
        is_base = cy >= y_max - 4
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1) - lit_bias
            if is_base and ((x + cy) % 3 != 0 or fx > 0.55):
                c.P(x, cy, "darkwood" if fx > 0.5 else "wood", 1 if fx > 0.5 else 2)
            elif cy <= y_min + 2:
                c.P(x, cy, "stone", 2 if fx < 0.5 else 1)
            elif fx < 0.28:
                c.P(x, cy, "white" if (cy // 3) % 2 == 0 else "cream", 6)
            elif fx < 0.58:
                c.P(x, cy, "cream", 5 if (cy // 2 + x) % 2 == 0 else 4)
            elif fx < 0.82:
                c.P(x, cy, "kinari", 3)
            else:
                c.P(x, cy, "stone", 2 if cy < y_max - 6 else 1)

    # Dark horizontal birch bark lenticel notches (2-3px wide, staggered every 5-6px)
    for idx_n, ny in enumerate(range(y_min + 5, y_max - 4, 5)):
        if ny not in seen_y:
            continue
        cx, w = seen_y[ny]
        xl = cx - w // 2
        nx = xl + (1 if idx_n % 2 == 0 else max(1, w - 3))
        nw = min(3 if w >= 6 else 2, (xl + w) - nx)
        c.HL(nx, ny, max(2, nw), "darkwood" if idx_n % 2 == 1 else "wood", 1 if idx_n % 2 == 1 else 2)


def sculpt_snow_bough_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    needle_mat: str = "foliage",
    sec_mat: str = "teal",
    snow_ratio: float = 0.60,
    snow_left_shift: int = 0,
    lit_bias: float = 0.0,
    seed: int = 1,
) -> None:
    """Sculpt a 3/4 boreal bough lobe: serrated needle/twig skirt + stepped 2-5px snow cushion."""
    n_mask: set[tuple[int, int]] = set()
    for row in range(-ry + 1, ry + 2):
        ny = row / max(1.0, float(ry + 1))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.82))))
        if span < 2:
            continue
        band = (row + ry) // 2
        jl = (h32(band, 1, seed) % 3) - 1
        jr = (h32(band, 2, seed) % 3) - 1
        for x in range(cx - span + jl, cx + span + jr + 1):
            n_mask.add((x, cy + row))

    for tx_off in range(-rx + 1, rx, 3):
        tuft_h = 2 + (h32(tx_off + rx, 3, seed) % 2)
        tuft_w = 2 + (h32(tx_off + rx, 4, seed) % 2)
        rel = abs(tx_off) / max(1.0, float(rx))
        base_y = cy + int(round(ry * math.sqrt(max(0.15, 1.0 - rel * rel * 0.78))))
        for dy in range(tuft_h):
            for dx in range(tuft_w):
                n_mask.add((cx + tx_off + dx, base_y + dy))

    for (x, y) in n_mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in n_mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in ("foliage", "teal", "green", "moss", "blue"):
                    c.P(qx, qy, g[0], max(0, min(g[1], 1)))
                elif g and g[0] in ("white", "coolwhite"):
                    c.P(qx, qy, "coolwhite", min(g[1], 1))

    n_len = c.ramp_len(needle_mat) - 1
    s_len = c.ramp_len(sec_mat) - 1
    for (x, y) in sorted(n_mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry + 1))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 13) % 3) - 1) * 0.16
        lit = -0.54 * nx - 0.68 * ny + lit_bias + cj
        use_sec = (h32(bx, by, seed + 29) % 3 == 0)
        mat = sec_mat if use_sec else needle_mat
        rmax = s_len if use_sec else n_len
        if ny > 0.58 or lit < -0.42:
            t = 0 if (nx > 0.25 and ny > 0.45) else 1
        elif lit < -0.08:
            t = min(rmax, 2)
        elif lit < 0.28:
            t = min(rmax, 3)
        else:
            t = min(rmax, 4)
        c.P(x, y, mat, t)

    if snow_ratio <= 0.05:
        return
    s_ry = max(2, int(round(ry * snow_ratio)))
    s_cy = cy - max(1, ry - s_ry)
    s_rx = max(3, rx - 1)
    s_cx = cx + snow_left_shift
    s_mask: set[tuple[int, int]] = set()
    for row in range(-s_ry, s_ry + 1):
        ny = row / max(1.0, float(s_ry))
        span = int(round(s_rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.84))))
        if span < 2:
            continue
        band = (row + s_ry) // 2
        jl = (h32(band, 7, seed) % 3) - 1
        jr = (h32(band, 8, seed) % 3) - 1
        for x in range(s_cx - span + jl - 1, s_cx + span + jr):
            s_mask.add((x, s_cy + row))

    for tx_off in range(-s_rx + 1, s_rx - 1, 4):
        dr_w = 3 + (h32(tx_off + s_rx, 9, seed) % 2)
        rel = abs(tx_off) / max(1.0, float(s_rx))
        lip_y = s_cy + int(round(s_ry * math.sqrt(max(0.1, 1.0 - rel * rel * 0.75))))
        for dy in range(2):
            for dx in range(dr_w):
                if dy == 1 and dx in (0, dr_w - 1) and dr_w >= 4:
                    continue
                s_mask.add((s_cx + tx_off + dx, lip_y + dy))

    for (x, y) in sorted(s_mask, key=lambda p: (p[1], p[0])):
        nx = (x - s_cx) / max(1.0, float(s_rx))
        ny = (y - s_cy) / max(1.0, float(s_ry + 1))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 41) % 3) - 1) * 0.15
        lit = -0.52 * nx - 0.78 * ny + lit_bias + cj
        is_lip = (x, y + 1) not in s_mask
        if is_lip and ny > 0.15:
            c.P(x, y, "coolwhite", 1 if nx < 0.25 else 0)
            if c.on(x, y + 1):
                g = c.get(x, y + 1)
                if g and g[0] in ("foliage", "teal", "green", "moss", "blue"):
                    c.P(x, y + 1, g[0], 0)
        elif lit > 0.36:
            c.P(x, y, "white" if (bx + by) % 2 == 0 else "coolwhite", 6 if (bx + by) % 2 == 0 else 5)
        elif lit > 0.08:
            c.P(x, y, "coolwhite" if bx % 2 == 0 else "white", 4 if bx % 2 == 0 else 5)
        elif lit > -0.22:
            c.P(x, y, "coolwhite", 3 if by % 2 == 0 else 2)
        else:
            c.P(x, y, "blue" if (nx > 0.45 and by % 2 == 0) else "coolwhite", 4 if (nx > 0.45 and by % 2 == 0) else 1)


def draw_icicle(c: MaterialCanvas, x: int, y: int, h: int, *, bright: bool = True) -> None:
    """Paint a chunky 2-3px hanging glacial icicle."""
    h = max(3, h)
    for dy in range(h):
        if dy < h - 2:
            c.P(x, y + dy, "white" if (bright and dy < 2) else "coolwhite", 6 if (bright and dy == 0) else 4)
            c.P(x + 1, y + dy, "blue", 5 if dy < 2 else 3)
            if dy == 0:
                c.P(x - 1, y, "coolwhite", 5 if bright else 3)
        else:
            c.P(x, y + dy, "coolwhite", 4 if dy == h - 2 else 3)
            c.P(x + 1, y + dy, "blue", 3 if dy == h - 2 else 2)


def draw_berry_cluster(c: MaterialCanvas, x: int, y: int, *, wide: bool = True, bright: bool = True) -> None:
    """Paint a vivid 3x3 or 4x3 crimson winter berry bunch (2px+ contiguous tone steps)."""
    w = 4 if wide else 3
    c.R(x, y, w, 2, "red", 4 if bright else 3)
    c.R(x, y, 2, 2, "red", 5 if bright else 4)
    c.R(x + 1, y + 1, w - 1, 2, "red", 3 if bright else 2)
    c.HL(x + 1, y + 2, w - 1, "red", 1)


def cleanup_and_selout(c: MaterialCanvas) -> None:
    """Absorb 1px isolated single-tone confetti, then apply 45-deg top-left selective outline."""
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
    snow_mats = {"white", "coolwhite", "cream", "kinari"}
    foliage_mats = {"foliage", "teal", "green", "moss"}
    glow_mats = {"blue", "red", "orange", "yellow", "pink"}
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
            if mat in snow_mats:
                if dn_e and not up_e:
                    c.P(x, y, "coolwhite", min(tone, 0 if rt_e else 1))
                elif rt_e and not up_e:
                    c.P(x, y, "coolwhite", min(tone, 2))
                elif up_e or lf_e:
                    c.P(x, y, mat, max(tone, 4 if x < c.w * 0.7 else 3))
            elif mat in foliage_mats:
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 0 if (dn_e and rt_e) else 1))
                elif up_e or lf_e:
                    c.P(x, y, mat, max(tone, 3 if (x < c.w * 0.65 and y < c.h * 0.5) else 2))
            elif mat not in glow_mats:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 6 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))


def build_glacial_spruce(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-tree-glacial-spruce (48x64): Tall conical 3/4 blue-teal spruce with sunlit upper-left snow ledges."""
    c = MaterialCanvas(48, 64, ramps)

    draw_snowdrift_mound(c, 24, 57, 13, 4, seed=11)
    # Sturdy lower spruce trunk & root toes
    thick_limb(c, [(24, 41, 6), (24, 57, 8)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(22, 52, 4), (17, 57, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(26, 52, 4), (31, 57, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # 5 Tall Conical Blue-Teal Spruce Whorls (bottom-up) with Sunlit White Snow Ledges on Upper-Left
    # Tier 5 (widest lower skirt, y=44)
    sculpt_snow_bough_lobe(c, 15, 43, 10, 6, needle_mat="teal", sec_mat="foliage", snow_ratio=0.58, snow_left_shift=-1, lit_bias=0.18, seed=21)
    sculpt_snow_bough_lobe(c, 33, 44, 10, 6, needle_mat="foliage", sec_mat="blue", snow_ratio=0.44, lit_bias=-0.18, seed=22)
    sculpt_snow_bough_lobe(c, 24, 45, 11, 6, needle_mat="teal", sec_mat="foliage", snow_ratio=0.54, snow_left_shift=-1, lit_bias=0.06, seed=23)

    # Tier 4 (lower-mid whorl, y=34)
    sculpt_snow_bough_lobe(c, 17, 33, 9, 6, needle_mat="teal", sec_mat="foliage", snow_ratio=0.64, snow_left_shift=-1, lit_bias=0.20, seed=24)
    sculpt_snow_bough_lobe(c, 31, 34, 9, 6, needle_mat="foliage", sec_mat="blue", snow_ratio=0.46, lit_bias=-0.16, seed=25)
    sculpt_snow_bough_lobe(c, 24, 35, 10, 6, needle_mat="teal", sec_mat="foliage", snow_ratio=0.58, snow_left_shift=-1, lit_bias=0.08, seed=26)

    # Tier 3 (mid whorl, y=24)
    sculpt_snow_bough_lobe(c, 19, 23, 8, 5, needle_mat="teal", sec_mat="foliage", snow_ratio=0.68, snow_left_shift=-1, lit_bias=0.22, seed=27)
    sculpt_snow_bough_lobe(c, 29, 24, 8, 5, needle_mat="foliage", sec_mat="blue", snow_ratio=0.48, lit_bias=-0.14, seed=28)
    sculpt_snow_bough_lobe(c, 24, 25, 8, 5, needle_mat="teal", sec_mat="foliage", snow_ratio=0.64, snow_left_shift=-1, lit_bias=0.10, seed=29)

    # Tier 2 (upper-mid spire shelf, y=14)
    sculpt_snow_bough_lobe(c, 21, 14, 7, 5, needle_mat="teal", sec_mat="foliage", snow_ratio=0.72, snow_left_shift=-1, lit_bias=0.24, seed=30)
    sculpt_snow_bough_lobe(c, 27, 15, 7, 5, needle_mat="teal", sec_mat="blue", snow_ratio=0.52, lit_bias=-0.10, seed=31)

    # Tier 1 (tall conical glacial spire tip, y=2..11)
    sculpt_snow_bough_lobe(c, 24, 8, 5, 4, needle_mat="teal", sec_mat="foliage", snow_ratio=0.76, snow_left_shift=-1, lit_bias=0.25, seed=32)
    stamp_pad(c, 22, 3, 3, 4, "white", 6)
    stamp_pad(c, 24, 4, 3, 4, "coolwhite", 3)
    c.R(23, 2, 2, 2, "white", 6)

    cleanup_and_selout(c)
    c.foot_shadow(11, 61, 26, h=2, mat="ink", t=0)
    return c


def build_frost_birch(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-tree-frost-birch (48x64): Pale cream-white birch trunk with dark notches & frost-dusted winter boughs."""
    c = MaterialCanvas(48, 64, ramps)

    draw_snowdrift_mound(c, 24, 57, 12, 4, seed=101)
    # Rear frost-teal winter foliage pocket
    sculpt_snow_bough_lobe(c, 16, 26, 9, 6, needle_mat="moss", sec_mat="teal", snow_ratio=0.45, lit_bias=0.05, seed=102)
    sculpt_snow_bough_lobe(c, 33, 27, 9, 6, needle_mat="teal", sec_mat="moss", snow_ratio=0.40, lit_bias=-0.15, seed=103)

    # Graceful S-curving pale cream-white silver-birch trunk + forked upper limbs (visible between airy lobes!)
    paint_birch_trunk(c, [(23, 24, 5), (22, 36, 5), (24, 48, 6), (25, 58, 8)], lit_bias=0.06, seed=104)
    paint_birch_trunk(c, [(22, 33, 4), (15, 25, 3), (11, 21, 3)], lit_bias=0.10, seed=105)
    paint_birch_trunk(c, [(24, 31, 4), (31, 24, 3), (36, 20, 3)], lit_bias=-0.08, seed=106)

    # Airy multi-lobed frost-dusted pale-teal & white winter birch boughs (leaving fork visible at y=25..34!)
    sculpt_snow_bough_lobe(c, 11, 22, 8, 5, needle_mat="moss", sec_mat="teal", snow_ratio=0.66, lit_bias=0.18, seed=111)
    sculpt_snow_bough_lobe(c, 37, 23, 8, 5, needle_mat="moss", sec_mat="teal", snow_ratio=0.56, lit_bias=-0.12, seed=112)
    sculpt_snow_bough_lobe(c, 17, 14, 9, 6, needle_mat="moss", sec_mat="teal", snow_ratio=0.70, lit_bias=0.20, seed=113)
    sculpt_snow_bough_lobe(c, 31, 15, 9, 6, needle_mat="teal", sec_mat="moss", snow_ratio=0.60, lit_bias=-0.08, seed=114)
    sculpt_snow_bough_lobe(c, 24, 18, 8, 5, needle_mat="moss", sec_mat="teal", snow_ratio=0.64, lit_bias=0.10, seed=115)
    sculpt_snow_bough_lobe(c, 23, 8, 10, 5, needle_mat="moss", sec_mat="teal", snow_ratio=0.76, lit_bias=0.20, seed=116)

    cleanup_and_selout(c)
    c.foot_shadow(12, 61, 24, h=2, mat="ink", t=0)
    return c


def build_twin_snow_birch(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-tree-twin-snow-birch (48x64): Two asymmetric leaning white birch trunks with snowy fork."""
    c = MaterialCanvas(48, 64, ramps)

    draw_snowdrift_mound(c, 24, 57, 14, 4, seed=201)
    # Rear canopy pockets
    sculpt_snow_bough_lobe(c, 16, 22, 9, 5, needle_mat="moss", sec_mat="teal", snow_ratio=0.45, lit_bias=0.05, seed=202)
    sculpt_snow_bough_lobe(c, 34, 30, 8, 5, needle_mat="teal", sec_mat="moss", snow_ratio=0.42, lit_bias=-0.15, seed=203)

    # Taller left-leaning birch trunk + shorter right-leaning sibling trunk emerging from shared root base
    paint_birch_trunk(c, [(15, 22, 4), (17, 35, 5), (20, 47, 5), (22, 58, 7)], lit_bias=0.10, seed=204)
    paint_birch_trunk(c, [(34, 29, 4), (31, 40, 4), (27, 49, 5), (25, 58, 6)], lit_bias=-0.06, seed=205)

    # Plump sunlit snow pillow nestled directly inside the V-fork between the twin birch trunks!
    stamp_pad(c, 21, 47, 6, 4, "white", 6)
    stamp_pad(c, 22, 49, 5, 3, "coolwhite", 4)
    c.HL(22, 51, 4, "coolwhite", 1)

    # Upper-left taller crown (pale winter leaf clusters + fresh snow caps)
    sculpt_snow_bough_lobe(c, 11, 19, 8, 5, needle_mat="moss", sec_mat="teal", snow_ratio=0.68, lit_bias=0.20, seed=211)
    sculpt_snow_bough_lobe(c, 22, 18, 8, 5, needle_mat="moss", sec_mat="teal", snow_ratio=0.64, lit_bias=0.12, seed=212)
    sculpt_snow_bough_lobe(c, 16, 11, 9, 5, needle_mat="moss", sec_mat="teal", snow_ratio=0.74, lit_bias=0.22, seed=213)
    sculpt_snow_bough_lobe(c, 21, 7, 8, 4, needle_mat="moss", sec_mat="teal", snow_ratio=0.78, lit_bias=0.20, seed=214)

    # Lower-right asymmetric sibling crown
    sculpt_snow_bough_lobe(c, 28, 28, 8, 5, needle_mat="teal", sec_mat="moss", snow_ratio=0.62, lit_bias=0.04, seed=215)
    sculpt_snow_bough_lobe(c, 38, 29, 8, 5, needle_mat="teal", sec_mat="moss", snow_ratio=0.56, lit_bias=-0.14, seed=216)
    sculpt_snow_bough_lobe(c, 33, 22, 9, 5, needle_mat="moss", sec_mat="teal", snow_ratio=0.68, lit_bias=0.06, seed=217)

    cleanup_and_selout(c)
    c.foot_shadow(10, 61, 28, h=2, mat="ink", t=0)
    return c


def build_icicle_willow(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-tree-icicle-willow (64x64): Drooping frost-blue & coolwhite willow curtains with chunky 2-3px icicles."""
    c = MaterialCanvas(64, 64, ramps)

    draw_snowdrift_mound(c, 32, 57, 17, 4, seed=301)

    # Rear weeping frost-blue curtains behind the gnarled willow trunk
    for rx, ry0, ry1 in ((16, 26, 46), (23, 27, 45), (41, 27, 45), (48, 26, 47)):
        for y in range(ry0, ry1):
            sw = int(round(math.sin((y - ry0) * 0.3) * 1.0))
            c.P(rx + sw, y, "blue", 2 if rx < 32 else 1)
            c.P(rx + sw + 1, y, "teal", 2 if (y // 3) % 2 == 0 else 1)
            c.P(rx + sw + 2, y, "navy", 1)

    # Gnarled wide northern willow trunk & spreading weeping limbs
    thick_limb(c, [(32, 26, 8), (31, 41, 9), (32, 57, 11)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(28, 49, 5), (20, 57, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(36, 49, 5), (44, 57, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    thick_limb(c, [(29, 29, 6), (18, 22, 5), (9, 25, 4)], "cedar", "wood", "darkwood", horiz=True)
    thick_limb(c, [(35, 29, 6), (46, 23, 5), (55, 26, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    # Sheltered dark willow bark hollow knot
    c.R(31, 41, 3, 5, "darkwood", 0)
    c.VL(30, 41, 5, "cedar", 4)

    # Broad arching snow-draped willow dome crown (y=4..27, x=5..59)
    sculpt_snow_bough_lobe(c, 12, 23, 9, 6, needle_mat="teal", sec_mat="blue", snow_ratio=0.62, lit_bias=0.16, seed=311)
    sculpt_snow_bough_lobe(c, 52, 24, 9, 6, needle_mat="blue", sec_mat="teal", snow_ratio=0.54, lit_bias=-0.16, seed=312)
    sculpt_snow_bough_lobe(c, 22, 16, 10, 6, needle_mat="teal", sec_mat="moss", snow_ratio=0.68, lit_bias=0.18, seed=313)
    sculpt_snow_bough_lobe(c, 42, 17, 10, 6, needle_mat="teal", sec_mat="blue", snow_ratio=0.60, lit_bias=-0.10, seed=314)
    sculpt_snow_bough_lobe(c, 32, 18, 11, 6, needle_mat="teal", sec_mat="moss", snow_ratio=0.66, lit_bias=0.08, seed=315)
    sculpt_snow_bough_lobe(c, 27, 10, 10, 5, needle_mat="teal", sec_mat="moss", snow_ratio=0.74, lit_bias=0.20, seed=316)
    sculpt_snow_bough_lobe(c, 37, 11, 10, 5, needle_mat="teal", sec_mat="blue", snow_ratio=0.66, lit_bias=-0.04, seed=317)

    # Foreground Drooping Frost-Blue & Coolwhite Weeping Willow Curtains + Sparkling 2-3px Icicles!
    curtains = [
        (7, 25, 44, True),
        (13, 24, 47, True),
        (20, 22, 41, True),
        (26, 23, 37, True),
        (37, 23, 38, False),
        (43, 22, 42, False),
        (50, 25, 48, False),
        (56, 26, 45, False),
    ]
    for cx_s, y0, y1, is_left in curtains:
        for y in range(y0, y1):
            sw = int(round(math.sin((y - y0) * 0.26 + cx_s) * 0.8))
            band = (y - y0) // 3
            c.P(cx_s + sw, y, "coolwhite" if (is_left and band % 2 == 0) else "teal", 5 if is_left else 4)
            c.P(cx_s + sw + 1, y, "blue" if band % 2 == 1 else "teal", 4 if is_left else 3)
            if y < y1 - 3:
                c.P(cx_s + sw + 2, y, "blue", 2 if is_left else 1)
        draw_icicle(c, cx_s, y1 - 1, 5 if (cx_s % 2 == 1) else 4, bright=is_left)

    cleanup_and_selout(c)
    c.foot_shadow(14, 61, 36, h=2, mat="ink", t=0)
    return c


def build_winter_rowan(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-tree-winter-rowan (48x64): Snow-dusted northern rowan accented with vivid red winter berry clusters."""
    c = MaterialCanvas(48, 64, ramps)

    draw_snowdrift_mound(c, 24, 57, 13, 4, seed=401)
    # Rear dark winter canopy pockets
    sculpt_snow_bough_lobe(c, 15, 29, 9, 6, needle_mat="foliage", sec_mat="moss", snow_ratio=0.42, lit_bias=-0.04, seed=402)
    sculpt_snow_bough_lobe(c, 34, 30, 9, 6, needle_mat="foliage", sec_mat="moss", snow_ratio=0.38, lit_bias=-0.16, seed=403)

    # Warm reddish-cedar northern rowan trunk & 3 spreading branches
    thick_limb(c, [(24, 30, 6), (23, 44, 7), (24, 57, 9)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(22, 34, 4), (14, 27, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(26, 34, 4), (34, 28, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(21, 51, 4), (16, 57, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(27, 51, 4), (32, 57, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # Rounded Multi-Lobed Snow-Blanketed Rowan Crown (y=4..35, x=4..44)
    sculpt_snow_bough_lobe(c, 12, 26, 9, 6, needle_mat="foliage", sec_mat="moss", snow_ratio=0.62, lit_bias=0.16, seed=411)
    sculpt_snow_bough_lobe(c, 36, 27, 9, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.56, lit_bias=-0.14, seed=412)
    sculpt_snow_bough_lobe(c, 24, 28, 10, 6, needle_mat="foliage", sec_mat="moss", snow_ratio=0.60, lit_bias=0.06, seed=413)

    sculpt_snow_bough_lobe(c, 17, 17, 10, 6, needle_mat="foliage", sec_mat="moss", snow_ratio=0.68, lit_bias=0.18, seed=414)
    sculpt_snow_bough_lobe(c, 32, 18, 10, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.60, lit_bias=-0.10, seed=415)
    sculpt_snow_bough_lobe(c, 24, 10, 11, 6, needle_mat="foliage", sec_mat="moss", snow_ratio=0.74, lit_bias=0.20, seed=416)

    # Vivid Crimson-Red Winter Rowan Berry Clusters drooping beneath snow pillows!
    berries = [
        (8, 27, True, True),
        (15, 20, True, True),
        (21, 29, True, True),
        (23, 14, False, True),
        (29, 21, True, True),
        (35, 29, True, False),
        (31, 13, False, False),
    ]
    for bx, by, wide, bright in berries:
        draw_berry_cluster(c, bx, by, wide=wide, bright=bright)
    # Fallen red berry cluster resting on root snowdrift
    c.R(16, 56, 3, 2, "red", 4)
    c.R(17, 57, 2, 2, "red", 2)

    cleanup_and_selout(c)
    c.foot_shadow(11, 61, 26, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "sn-w05-tree-glacial-spruce": build_glacial_spruce,
        "sn-w05-tree-frost-birch": build_frost_birch,
        "sn-w05-tree-twin-snow-birch": build_twin_snow_birch,
        "sn-w05-tree-icicle-willow": build_icicle_willow,
        "sn-w05-tree-winter-rowan": build_winter_rowan,
    }
    for sprite_id in TARGETS:
        canvas = builders[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
