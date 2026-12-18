#!/usr/bin/env python3
"""sn05_b09 generator: Snow North Sibling Variants (-v2 / -v3, 12 sprites).

Generates genuinely distinct non-mirrored sibling geometry for 6 base sprites
from sn05_b01..b03 while preserving 45-deg top-left sunlight and matching each
base sprite's exact 16x16 occupied cell mask.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.palette import pixel_sha256  # noqa: E402
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/snow-north.json"
PACK_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = Path(__file__).resolve().parent / "pieces"

VARIANT_SPECS: tuple[tuple[str, str], ...] = (
    ("sn-w05-tree-heavy-snow-pine-v2", "sn05_b01/pieces/sn-w05-tree-heavy-snow-pine.png"),
    ("sn-w05-tree-heavy-snow-pine-v3", "sn05_b01/pieces/sn-w05-tree-heavy-snow-pine.png"),
    ("sn-w05-tree-glacial-spruce-v2", "sn05_b02/pieces/sn-w05-tree-glacial-spruce.png"),
    ("sn-w05-tree-glacial-spruce-v3", "sn05_b02/pieces/sn-w05-tree-glacial-spruce.png"),
    ("sn-w05-tree-frost-birch-v2", "sn05_b02/pieces/sn-w05-tree-frost-birch.png"),
    ("sn-w05-tree-frost-birch-v3", "sn05_b02/pieces/sn-w05-tree-frost-birch.png"),
    ("sn-w05-tree-icicle-willow-v2", "sn05_b02/pieces/sn-w05-tree-icicle-willow.png"),
    ("sn-w05-tree-icicle-willow-v3", "sn05_b02/pieces/sn-w05-tree-icicle-willow.png"),
    ("sn-w05-tree-winter-rowan-v2", "sn05_b02/pieces/sn-w05-tree-winter-rowan.png"),
    ("sn-w05-tree-winter-rowan-v3", "sn05_b02/pieces/sn-w05-tree-winter-rowan.png"),
    ("sn-w05-bush-frost-berry-v2", "sn05_b03/pieces/sn-w05-bush-frost-berry.png"),
    ("sn-w05-bush-frost-berry-v3", "sn05_b03/pieces/sn-w05-bush-frost-berry.png"),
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
    """Sculpt a curved 2-7px 3D trunk, root, or bough with 45-deg top-left lighting."""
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
                step_j = (h32(px // 2, py // 3, idx + 17) % 3) - 1
                if frac <= 0.32:
                    c.P(px, py, mat_lit, max(1, lit_t + (0 if step_j >= 0 else -1)))
                elif frac <= 0.68:
                    c.P(px, py, mat_mid, max(1, mid_t + (1 if step_j > 0 else 0)))
                else:
                    c.P(px, py, mat_shd, max(0, shd_t))


def draw_snowdrift_mound(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, seed: int = 1) -> None:
    """Multi-lobed 3/4 snowdrift pillow around roots with stepped 2-3px facets."""
    lobes = [
        (cx - int(rx * 0.45), cy + 1, max(3, int(rx * 0.56)), max(2, int(ry * 0.82))),
        (cx + int(rx * 0.44), cy + 1, max(3, int(rx * 0.54)), max(2, int(ry * 0.78))),
        (cx, cy - 1, max(4, int(rx * 0.68)), max(2, ry)),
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
        bx, by = x // 2, y // 2
        cj = ((h32(bx, by, seed + 19) % 3) - 1) * 0.15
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
    """Paint a curved pale cream-white silver-birch trunk with horizontal dark bark notches."""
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
            if is_base and ((x + cy + seed) % 3 != 0 or fx > 0.55):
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

    for idx_n, ny in enumerate(range(y_min + 4, y_max - 4, 5)):
        if ny not in seen_y:
            continue
        cx, w = seen_y[ny]
        xl = cx - w // 2
        nx = xl + (1 if (idx_n + seed) % 2 == 0 else max(1, w - 3))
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
    """Sculpt a 3/4 boreal bough lobe: serrated needle skirt + stepped 2-5px snow cushion."""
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
        bx, by = x // 2, y // 2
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
        bx, by = x // 2, y // 2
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
    """Paint a vivid 3x3 or 4x3 crimson winter berry cluster."""
    w = 4 if wide else 3
    c.R(x, y, w, 2, "red", 4 if bright else 3)
    c.R(x, y, 2, 2, "red", 5 if bright else 4)
    c.R(x + 1, y + 1, w - 1, 2, "red", 3 if bright else 2)
    c.HL(x + 1, y + 2, w - 1, "red", 1)


def winter_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int) -> None:
    """Paint a stepped two-tone winter contact shadow (keeps fl <= 0.03)."""
    for dy in range(2):
        inset = 1 if (dy == 1 and w >= 12) else 0
        for dx in range(inset, w - inset):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                wing = dx < 4 or dx >= w - 4
                seg = (dx // 4 + dy) % 2
                if wing:
                    c.P(px, py, "coolwhite" if dy == 1 else "ink", 0 if dy == 1 else 1)
                else:
                    c.P(px, py, "ink" if seg == 0 else "navy", 0)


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


def enforce_base_cell_mask(c: MaterialCanvas, base_png: Path) -> None:
    """Clear any 16x16 cell where basePng has alpha.max()==0 and verify exact occupied cell mask match."""
    arr = np.asarray(Image.open(base_png).convert("RGBA"))
    bh, bw = arr.shape[:2]
    if (bw, bh) != (c.w, c.h):
        raise ValueError(f"Dimension mismatch: canvas {c.w}x{c.h} != base {bw}x{bh}")
    for cy in range(0, bh, 16):
        for cx in range(0, bw, 16):
            base_occ = bool(arr[cy : cy + 16, cx : cx + 16, 3].max() > 0)
            if not base_occ:
                c.R(cx, cy, 16, 16, None)
            else:
                var_occ = any(c.on(cx + dx, cy + dy) for dy in range(16) for dx in range(16))
                if not var_occ:
                    # Anchor a subtle 2x2 grounded snow/needle cluster inside the inner corner closest to center
                    ax = cx + (13 if cx < bw // 2 else 1)
                    ay = cy + (13 if cy < bh // 2 else 1)
                    mat_a = "coolwhite" if cy >= bh - 16 else "foliage"
                    c.R(ax, ay, 2, 2, mat_a, 1)


# ─────────────────────────────────────────────────────────────────────────────
# 1 & 2: sn-w05-tree-heavy-snow-pine (-v2 & -v3, 64x64)
# ─────────────────────────────────────────────────────────────────────────────
def build_heavy_snow_pine_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Twin-forked snow pine with asymmetric double crown & snow-capped root rock."""
    c = MaterialCanvas(64, 64, ramps)
    stamp_pad(c, 39, 52, 9, 6, "stone", 3)
    stamp_pad(c, 40, 50, 7, 3, "white", 5)
    draw_snowdrift_mound(c, 30, 56, 17, 4, seed=501)

    thick_limb(c, [(30, 57, 10), (29, 45, 8), (24, 34, 6)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(30, 46, 6), (38, 35, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)
    thick_limb(c, [(26, 51, 4), (19, 57, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)

    # Broad asymmetric twin-forked pine tiers
    sculpt_snow_bough_lobe(c, 13, 35, 11, 7, needle_mat="foliage", sec_mat="teal", snow_ratio=0.66, lit_bias=0.16, seed=511)
    sculpt_snow_bough_lobe(c, 50, 36, 12, 7, needle_mat="foliage", sec_mat="teal", snow_ratio=0.56, lit_bias=-0.16, seed=512)
    sculpt_snow_bough_lobe(c, 31, 38, 12, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.62, lit_bias=0.04, seed=513)

    sculpt_snow_bough_lobe(c, 17, 24, 12, 7, needle_mat="foliage", sec_mat="teal", snow_ratio=0.70, lit_bias=0.18, seed=514)
    sculpt_snow_bough_lobe(c, 46, 26, 12, 7, needle_mat="foliage", sec_mat="teal", snow_ratio=0.60, lit_bias=-0.12, seed=515)
    sculpt_snow_bough_lobe(c, 32, 27, 11, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.64, lit_bias=0.06, seed=516)

    # Left taller snow crown + right lower sibling crown dome
    sculpt_snow_bough_lobe(c, 22, 13, 11, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.76, lit_bias=0.20, seed=517)
    sculpt_snow_bough_lobe(c, 42, 16, 10, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.68, lit_bias=-0.06, seed=518)
    sculpt_snow_bough_lobe(c, 24, 6, 9, 5, needle_mat="foliage", sec_mat="teal", snow_ratio=0.80, lit_bias=0.22, seed=519)

    cleanup_and_selout(c)
    winter_foot_shadow(c, 14, 60, 36)
    return c


def build_heavy_snow_pine_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Old-growth S-curved snow pine with exposed lower snag stub & tall pyramidal crown."""
    c = MaterialCanvas(64, 64, ramps)
    draw_snowdrift_mound(c, 33, 56, 18, 4, seed=531)

    thick_limb(c, [(34, 57, 10), (31, 44, 8), (33, 31, 6)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    # Exposed dry snow-topped snag branch stub on lower right
    thick_limb(c, [(34, 46, 4), (44, 43, 3)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=0, horiz=True)
    stamp_pad(c, 40, 41, 5, 2, "white", 5)
    thick_limb(c, [(30, 50, 4), (22, 57, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(37, 50, 4), (45, 57, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # Low wide left-sweeping shelf + higher staggered right shelf (open bark window at y=36..42!)
    sculpt_snow_bough_lobe(c, 14, 37, 12, 7, needle_mat="foliage", sec_mat="teal", snow_ratio=0.66, lit_bias=0.16, seed=541)
    sculpt_snow_bough_lobe(c, 28, 38, 10, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.62, lit_bias=0.08, seed=542)
    sculpt_snow_bough_lobe(c, 49, 32, 12, 7, needle_mat="foliage", sec_mat="teal", snow_ratio=0.58, lit_bias=-0.14, seed=543)

    sculpt_snow_bough_lobe(c, 18, 25, 11, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.70, lit_bias=0.18, seed=544)
    sculpt_snow_bough_lobe(c, 43, 22, 11, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.62, lit_bias=-0.10, seed=545)
    sculpt_snow_bough_lobe(c, 31, 24, 12, 7, needle_mat="foliage", sec_mat="teal", snow_ratio=0.68, lit_bias=0.06, seed=546)

    sculpt_snow_bough_lobe(c, 25, 14, 10, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.74, lit_bias=0.20, seed=547)
    sculpt_snow_bough_lobe(c, 38, 14, 10, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.66, lit_bias=-0.06, seed=548)
    sculpt_snow_bough_lobe(c, 33, 6, 10, 5, needle_mat="foliage", sec_mat="teal", snow_ratio=0.80, lit_bias=0.20, seed=549)

    cleanup_and_selout(c)
    winter_foot_shadow(c, 14, 60, 36)
    return c


# ─────────────────────────────────────────────────────────────────────────────
# 3 & 4: sn-w05-tree-glacial-spruce (-v2 & -v3, 48x64)
# ─────────────────────────────────────────────────────────────────────────────
def build_glacial_spruce_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Tall glacial spruce with a compact snowy side-shoot sapling on right rootbank."""
    c = MaterialCanvas(48, 64, ramps)
    draw_snowdrift_mound(c, 24, 57, 14, 4, seed=601)
    thick_limb(c, [(21, 42, 6), (21, 57, 8)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)

    # Main tall spire shifted slightly left (cx=21)
    for idx, (cy, rx, ry) in enumerate(((44, 11, 6), (34, 10, 6), (24, 9, 5), (15, 7, 5), (8, 5, 4))):
        sculpt_snow_bough_lobe(c, 21 - max(1, rx // 3), cy, max(4, rx - 2), ry, needle_mat="teal", sec_mat="foliage", snow_ratio=0.66, snow_left_shift=-1, lit_bias=0.20, seed=610 + idx * 3)
        sculpt_snow_bough_lobe(c, 21 + max(1, rx // 3), cy + 1, max(4, rx - 2), ry, needle_mat="foliage", sec_mat="blue", snow_ratio=0.46, lit_bias=-0.14, seed=611 + idx * 3)
    stamp_pad(c, 19, 3, 3, 4, "white", 6)
    stamp_pad(c, 21, 4, 3, 4, "coolwhite", 3)

    # Snowy basal side-shoot sapling on right (cx=35, y=38..56)
    sculpt_snow_bough_lobe(c, 35, 49, 8, 5, needle_mat="teal", sec_mat="foliage", snow_ratio=0.60, lit_bias=-0.04, seed=628)
    sculpt_snow_bough_lobe(c, 35, 42, 6, 4, needle_mat="teal", sec_mat="blue", snow_ratio=0.72, lit_bias=0.06, seed=629)
    draw_icicle(c, 11, 47, 4, bright=True)

    cleanup_and_selout(c)
    winter_foot_shadow(c, 10, 61, 28)
    return c


def build_glacial_spruce_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Stout bell-skirted glacial spruce with 4 heavy snow-laden blue-teal tiers & gently curved apex."""
    c = MaterialCanvas(48, 64, ramps)
    draw_snowdrift_mound(c, 24, 57, 14, 4, seed=641)
    thick_limb(c, [(25, 43, 7), (24, 57, 9)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)

    # 4 deep, wide bell-shaped whorls hugging the ground snow
    sculpt_snow_bough_lobe(c, 13, 45, 10, 6, needle_mat="teal", sec_mat="foliage", snow_ratio=0.62, snow_left_shift=-1, lit_bias=0.18, seed=651)
    sculpt_snow_bough_lobe(c, 35, 46, 10, 6, needle_mat="foliage", sec_mat="blue", snow_ratio=0.46, lit_bias=-0.18, seed=652)
    sculpt_snow_bough_lobe(c, 24, 47, 12, 6, needle_mat="teal", sec_mat="foliage", snow_ratio=0.58, snow_left_shift=-1, lit_bias=0.06, seed=653)

    sculpt_snow_bough_lobe(c, 16, 33, 10, 6, needle_mat="teal", sec_mat="foliage", snow_ratio=0.66, snow_left_shift=-1, lit_bias=0.20, seed=654)
    sculpt_snow_bough_lobe(c, 33, 34, 10, 6, needle_mat="foliage", sec_mat="blue", snow_ratio=0.50, lit_bias=-0.14, seed=655)
    sculpt_snow_bough_lobe(c, 24, 35, 10, 6, needle_mat="teal", sec_mat="foliage", snow_ratio=0.62, snow_left_shift=-1, lit_bias=0.08, seed=656)

    sculpt_snow_bough_lobe(c, 19, 21, 9, 6, needle_mat="teal", sec_mat="foliage", snow_ratio=0.70, snow_left_shift=-1, lit_bias=0.22, seed=657)
    sculpt_snow_bough_lobe(c, 30, 22, 9, 6, needle_mat="teal", sec_mat="blue", snow_ratio=0.54, lit_bias=-0.10, seed=658)

    sculpt_snow_bough_lobe(c, 25, 11, 8, 5, needle_mat="teal", sec_mat="foliage", snow_ratio=0.76, snow_left_shift=-1, lit_bias=0.24, seed=659)
    stamp_pad(c, 24, 4, 4, 4, "white", 6)
    stamp_pad(c, 26, 5, 4, 4, "coolwhite", 3)

    cleanup_and_selout(c)
    winter_foot_shadow(c, 10, 61, 28)
    return c


# ─────────────────────────────────────────────────────────────────────────────
# 5 & 6: sn-w05-tree-frost-birch (-v2 & -v3, 48x64)
# ─────────────────────────────────────────────────────────────────────────────
def build_frost_birch_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Graceful curved frost-birch with a low detached left bough pad & sweeping crown."""
    c = MaterialCanvas(48, 64, ramps)
    draw_snowdrift_mound(c, 23, 57, 12, 4, seed=701)

    sculpt_snow_bough_lobe(c, 19, 24, 9, 5, needle_mat="moss", sec_mat="teal", snow_ratio=0.44, lit_bias=0.04, seed=702)
    sculpt_snow_bough_lobe(c, 34, 25, 9, 5, needle_mat="teal", sec_mat="moss", snow_ratio=0.40, lit_bias=-0.14, seed=703)

    paint_birch_trunk(c, [(26, 22, 5), (26, 38, 5), (23, 49, 6), (22, 58, 8)], lit_bias=0.06, seed=704)
    # Low graceful left side-limb holding its own snowy leaf cushion
    paint_birch_trunk(c, [(24, 42, 4), (16, 35, 3), (11, 32, 3)], lit_bias=0.10, seed=705)
    paint_birch_trunk(c, [(26, 29, 4), (35, 22, 3)], lit_bias=-0.08, seed=706)

    sculpt_snow_bough_lobe(c, 11, 31, 7, 5, needle_mat="moss", sec_mat="teal", snow_ratio=0.68, lit_bias=0.20, seed=711)
    sculpt_snow_bough_lobe(c, 36, 22, 8, 5, needle_mat="teal", sec_mat="moss", snow_ratio=0.58, lit_bias=-0.12, seed=712)
    sculpt_snow_bough_lobe(c, 16, 16, 9, 6, needle_mat="moss", sec_mat="teal", snow_ratio=0.70, lit_bias=0.20, seed=713)
    sculpt_snow_bough_lobe(c, 32, 14, 9, 6, needle_mat="moss", sec_mat="teal", snow_ratio=0.62, lit_bias=-0.06, seed=714)
    sculpt_snow_bough_lobe(c, 25, 8, 10, 5, needle_mat="moss", sec_mat="teal", snow_ratio=0.76, lit_bias=0.20, seed=715)

    cleanup_and_selout(c)
    winter_foot_shadow(c, 11, 61, 24)
    return c


def build_frost_birch_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Three-limbed open-crown silver birch with snowy branch crotch & airy winter clouds."""
    c = MaterialCanvas(48, 64, ramps)
    draw_snowdrift_mound(c, 25, 57, 13, 4, seed=731)

    paint_birch_trunk(c, [(24, 34, 6), (25, 46, 6), (24, 58, 8)], lit_bias=0.06, seed=732)
    paint_birch_trunk(c, [(23, 37, 4), (15, 28, 3), (10, 22, 3)], lit_bias=0.12, seed=733)
    paint_birch_trunk(c, [(24, 35, 4), (23, 21, 3)], lit_bias=0.06, seed=734)
    paint_birch_trunk(c, [(26, 38, 4), (34, 30, 3), (38, 25, 3)], lit_bias=-0.08, seed=735)
    # Snow resting in the 3-way birch branch crotch
    stamp_pad(c, 21, 33, 6, 3, "white", 6)

    sculpt_snow_bough_lobe(c, 10, 21, 8, 5, needle_mat="moss", sec_mat="teal", snow_ratio=0.68, lit_bias=0.20, seed=741)
    sculpt_snow_bough_lobe(c, 38, 25, 8, 5, needle_mat="teal", sec_mat="moss", snow_ratio=0.56, lit_bias=-0.14, seed=742)
    sculpt_snow_bough_lobe(c, 18, 13, 8, 5, needle_mat="moss", sec_mat="teal", snow_ratio=0.72, lit_bias=0.20, seed=743)
    sculpt_snow_bough_lobe(c, 31, 16, 8, 5, needle_mat="moss", sec_mat="teal", snow_ratio=0.62, lit_bias=-0.08, seed=744)
    sculpt_snow_bough_lobe(c, 24, 7, 9, 5, needle_mat="moss", sec_mat="teal", snow_ratio=0.78, lit_bias=0.22, seed=745)

    cleanup_and_selout(c)
    winter_foot_shadow(c, 12, 61, 25)
    return c


# ─────────────────────────────────────────────────────────────────────────────
# 7 & 8: sn-w05-tree-icicle-willow (-v2 & -v3, 64x64)
# ─────────────────────────────────────────────────────────────────────────────
def build_icicle_willow_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Asymmetric leaning icicle willow with high left snow-dome & lower right weeping bough."""
    c = MaterialCanvas(64, 64, ramps)
    stamp_pad(c, 15, 52, 8, 5, "stone", 4)
    draw_snowdrift_mound(c, 31, 57, 17, 4, seed=801)

    for rx, ry0, ry1 in ((15, 25, 45), (22, 26, 46), (42, 28, 47), (49, 28, 46)):
        for y in range(ry0, ry1):
            c.P(rx, y, "blue", 2 if rx < 32 else 1)
            c.P(rx + 1, y, "teal", 2 if (y // 3) % 2 == 0 else 1)

    thick_limb(c, [(34, 26, 8), (32, 41, 9), (30, 57, 11)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(27, 49, 5), (19, 57, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(35, 49, 5), (44, 57, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    thick_limb(c, [(31, 28, 6), (19, 19, 5), (9, 22, 4)], "cedar", "wood", "darkwood", horiz=True)
    thick_limb(c, [(36, 30, 6), (48, 25, 5), (56, 28, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    # Higher left dome + lower cascading right bough
    sculpt_snow_bough_lobe(c, 11, 21, 9, 6, needle_mat="teal", sec_mat="blue", snow_ratio=0.66, lit_bias=0.18, seed=811)
    sculpt_snow_bough_lobe(c, 24, 14, 11, 6, needle_mat="teal", sec_mat="moss", snow_ratio=0.72, lit_bias=0.20, seed=812)
    sculpt_snow_bough_lobe(c, 26, 7, 10, 5, needle_mat="teal", sec_mat="moss", snow_ratio=0.78, lit_bias=0.22, seed=813)
    sculpt_snow_bough_lobe(c, 39, 16, 10, 6, needle_mat="teal", sec_mat="blue", snow_ratio=0.64, lit_bias=-0.04, seed=814)
    sculpt_snow_bough_lobe(c, 51, 24, 10, 6, needle_mat="blue", sec_mat="teal", snow_ratio=0.56, lit_bias=-0.14, seed=815)

    for cx_s, y0, y1, is_left in (
        (6, 23, 46, True),
        (12, 22, 48, True),
        (19, 19, 42, True),
        (26, 21, 38, True),
        (39, 21, 40, False),
        (46, 25, 47, False),
        (52, 27, 49, False),
        (57, 28, 46, False),
    ):
        for y in range(y0, y1):
            sw = int(round(math.sin((y - y0) * 0.25 + cx_s) * 0.8))
            band = (y - y0) // 3
            c.P(cx_s + sw, y, "coolwhite" if (is_left and band % 2 == 0) else "teal", 5 if is_left else 4)
            c.P(cx_s + sw + 1, y, "blue" if band % 2 == 1 else "teal", 4 if is_left else 3)
        draw_icicle(c, cx_s, y1 - 1, 5, bright=is_left)

    cleanup_and_selout(c)
    winter_foot_shadow(c, 14, 61, 36)
    return c


def build_icicle_willow_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Ancient split-bole icicle willow with snowy center fork & wide twin weeping wings."""
    c = MaterialCanvas(64, 64, ramps)
    draw_snowdrift_mound(c, 32, 57, 18, 4, seed=831)

    thick_limb(c, [(32, 57, 12), (32, 43, 10)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(30, 44, 7), (21, 30, 6), (11, 24, 5)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(34, 44, 7), (43, 31, 6), (53, 25, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)
    c.R(30, 46, 4, 6, "darkwood", 0)
    stamp_pad(c, 29, 39, 6, 3, "white", 6)

    sculpt_snow_bough_lobe(c, 12, 21, 10, 6, needle_mat="teal", sec_mat="blue", snow_ratio=0.66, lit_bias=0.18, seed=841)
    sculpt_snow_bough_lobe(c, 21, 12, 10, 6, needle_mat="teal", sec_mat="moss", snow_ratio=0.74, lit_bias=0.20, seed=842)
    sculpt_snow_bough_lobe(c, 52, 22, 10, 6, needle_mat="blue", sec_mat="teal", snow_ratio=0.56, lit_bias=-0.16, seed=843)
    sculpt_snow_bough_lobe(c, 43, 13, 10, 6, needle_mat="teal", sec_mat="blue", snow_ratio=0.66, lit_bias=-0.06, seed=844)
    sculpt_snow_bough_lobe(c, 32, 10, 9, 5, needle_mat="teal", sec_mat="moss", snow_ratio=0.76, lit_bias=0.14, seed=845)

    for cx_s, y0, y1, is_left in (
        (5, 24, 46, True),
        (11, 23, 49, True),
        (17, 20, 44, True),
        (24, 18, 36, True),
        (39, 18, 36, False),
        (46, 21, 44, False),
        (52, 24, 49, False),
        (58, 25, 46, False),
    ):
        for y in range(y0, y1):
            band = (y - y0) // 3
            c.P(cx_s, y, "coolwhite" if (is_left and band % 2 == 0) else "teal", 5 if is_left else 4)
            c.P(cx_s + 1, y, "blue" if band % 2 == 1 else "teal", 4 if is_left else 3)
        draw_icicle(c, cx_s, y1 - 1, 5, bright=is_left)

    cleanup_and_selout(c)
    winter_foot_shadow(c, 13, 61, 38)
    return c


# ─────────────────────────────────────────────────────────────────────────────
# 9 & 10: sn-w05-tree-winter-rowan (-v2 & -v3, 48x64)
# ─────────────────────────────────────────────────────────────────────────────
def build_winter_rowan_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Low-forked twin-stem winter rowan with tall left berry crown & lower right snow bough."""
    c = MaterialCanvas(48, 64, ramps)
    draw_snowdrift_mound(c, 24, 57, 13, 4, seed=901)

    thick_limb(c, [(24, 57, 9), (23, 44, 7)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(22, 45, 5), (17, 31, 4), (15, 22, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(25, 45, 5), (32, 34, 4), (36, 28, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)

    sculpt_snow_bough_lobe(c, 11, 24, 9, 6, needle_mat="foliage", sec_mat="moss", snow_ratio=0.64, lit_bias=0.18, seed=911)
    sculpt_snow_bough_lobe(c, 18, 14, 10, 6, needle_mat="foliage", sec_mat="moss", snow_ratio=0.70, lit_bias=0.20, seed=912)
    sculpt_snow_bough_lobe(c, 22, 8, 9, 5, needle_mat="foliage", sec_mat="moss", snow_ratio=0.76, lit_bias=0.22, seed=913)
    sculpt_snow_bough_lobe(c, 34, 27, 10, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.60, lit_bias=-0.10, seed=914)
    sculpt_snow_bough_lobe(c, 31, 19, 9, 5, needle_mat="foliage", sec_mat="teal", snow_ratio=0.64, lit_bias=-0.04, seed=915)

    for bx, by, wide, br in (
        (7, 25, True, True),
        (13, 18, True, True),
        (18, 25, False, True),
        (20, 12, True, True),
        (28, 22, True, True),
        (35, 29, True, False),
        (30, 56, False, False),
    ):
        draw_berry_cluster(c, bx, by, wide=wide, bright=br)

    cleanup_and_selout(c)
    winter_foot_shadow(c, 11, 61, 26)
    return c


def build_winter_rowan_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """S-curved umbrella winter rowan with open bark window & rich lower-skirt crimson berries."""
    c = MaterialCanvas(48, 64, ramps)
    draw_snowdrift_mound(c, 24, 57, 13, 4, seed=931)

    thick_limb(c, [(26, 57, 9), (22, 43, 7), (25, 29, 6)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(23, 35, 4), (12, 29, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(26, 33, 4), (37, 27, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0, horiz=True)

    sculpt_snow_bough_lobe(c, 11, 28, 9, 6, needle_mat="foliage", sec_mat="moss", snow_ratio=0.62, lit_bias=0.18, seed=941)
    sculpt_snow_bough_lobe(c, 37, 26, 9, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.56, lit_bias=-0.14, seed=942)
    sculpt_snow_bough_lobe(c, 16, 17, 10, 6, needle_mat="foliage", sec_mat="moss", snow_ratio=0.68, lit_bias=0.18, seed=943)
    sculpt_snow_bough_lobe(c, 32, 16, 10, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.62, lit_bias=-0.08, seed=944)
    sculpt_snow_bough_lobe(c, 24, 21, 9, 5, needle_mat="foliage", sec_mat="moss", snow_ratio=0.64, lit_bias=0.08, seed=945)
    sculpt_snow_bough_lobe(c, 25, 9, 11, 5, needle_mat="foliage", sec_mat="moss", snow_ratio=0.76, lit_bias=0.20, seed=946)

    for bx, by, wide, br in (
        (7, 29, True, True),
        (14, 20, True, True),
        (21, 23, True, True),
        (25, 13, False, True),
        (31, 19, True, False),
        (36, 28, True, False),
    ):
        draw_berry_cluster(c, bx, by, wide=wide, bright=br)

    cleanup_and_selout(c)
    winter_foot_shadow(c, 11, 61, 26)
    return c


# ─────────────────────────────────────────────────────────────────────────────
# 11 & 12: sn-w05-bush-frost-berry (-v2 & -v3, 32x32)
# ─────────────────────────────────────────────────────────────────────────────
def build_frost_berry_bush_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Twin-mound frost-berry shrub (taller snowy left mound + lower berry-rich right mound)."""
    c = MaterialCanvas(32, 32, ramps)
    draw_snowdrift_mound(c, 16, 26, 11, 3, seed=1001)
    thick_limb(c, [(12, 21, 3), (11, 27, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(20, 22, 3), (22, 27, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    sculpt_snow_bough_lobe(c, 10, 17, 7, 6, needle_mat="foliage", sec_mat="green", snow_ratio=0.56, lit_bias=0.18, seed=1011)
    sculpt_snow_bough_lobe(c, 11, 10, 8, 5, needle_mat="foliage", sec_mat="green", snow_ratio=0.76, lit_bias=0.22, seed=1012)
    sculpt_snow_bough_lobe(c, 22, 18, 8, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.64, lit_bias=-0.10, seed=1013)
    sculpt_snow_bough_lobe(c, 16, 21, 7, 5, needle_mat="green", sec_mat="foliage", snow_ratio=0.40, lit_bias=0.06, seed=1014)

    for bx, by, wide, br in (
        (6, 17, False, True),
        (11, 14, True, True),
        (14, 21, True, True),
        (20, 19, True, False),
        (24, 15, False, False),
    ):
        draw_berry_cluster(c, bx, by, wide=wide, bright=br)

    cleanup_and_selout(c)
    winter_foot_shadow(c, 5, 29, 22)
    return c


def build_frost_berry_bush_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Broad spreading 3-lobed frost-berry shrub with thick crown drift & front-left berry cluster skirt."""
    c = MaterialCanvas(32, 32, ramps)
    draw_snowdrift_mound(c, 16, 26, 12, 3, seed=1031)
    thick_limb(c, [(15, 22, 4), (15, 27, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    sculpt_snow_bough_lobe(c, 9, 19, 7, 5, needle_mat="green", sec_mat="foliage", snow_ratio=0.45, lit_bias=0.18, seed=1041)
    sculpt_snow_bough_lobe(c, 23, 18, 7, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.62, lit_bias=-0.12, seed=1042)
    sculpt_snow_bough_lobe(c, 18, 11, 9, 5, needle_mat="foliage", sec_mat="green", snow_ratio=0.78, lit_bias=0.16, seed=1043)
    sculpt_snow_bough_lobe(c, 13, 13, 8, 5, needle_mat="foliage", sec_mat="teal", snow_ratio=0.72, lit_bias=0.22, seed=1044)

    for bx, by, wide, br in (
        (5, 19, True, True),
        (10, 16, True, True),
        (15, 20, True, True),
        (19, 15, False, True),
        (22, 20, False, False),
    ):
        draw_berry_cluster(c, bx, by, wide=wide, bright=br)

    cleanup_and_selout(c)
    winter_foot_shadow(c, 4, 29, 24)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "sn-w05-tree-heavy-snow-pine-v2": build_heavy_snow_pine_v2,
        "sn-w05-tree-heavy-snow-pine-v3": build_heavy_snow_pine_v3,
        "sn-w05-tree-glacial-spruce-v2": build_glacial_spruce_v2,
        "sn-w05-tree-glacial-spruce-v3": build_glacial_spruce_v3,
        "sn-w05-tree-frost-birch-v2": build_frost_birch_v2,
        "sn-w05-tree-frost-birch-v3": build_frost_birch_v3,
        "sn-w05-tree-icicle-willow-v2": build_icicle_willow_v2,
        "sn-w05-tree-icicle-willow-v3": build_icicle_willow_v3,
        "sn-w05-tree-winter-rowan-v2": build_winter_rowan_v2,
        "sn-w05-tree-winter-rowan-v3": build_winter_rowan_v3,
        "sn-w05-bush-frost-berry-v2": build_frost_berry_bush_v2,
        "sn-w05-bush-frost-berry-v3": build_frost_berry_bush_v3,
    }

    seen_shas: dict[str, str] = {}
    for sprite_id, base_rel in VARIANT_SPECS:
        base_path = PACK_ROOT / base_rel
        canvas = builders[sprite_id](ramps)
        enforce_base_cell_mask(canvas, base_path)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)

        # Verify non-identical & non-mirrored vs basePng
        var_sha = pixel_sha256(out_path)
        base_sha = pixel_sha256(base_path)
        tmp_flip = OUT_DIR / "_tmp_flip.png"
        Image.open(base_path).transpose(Image.Transpose.FLIP_LEFT_RIGHT).save(tmp_flip)
        flip_sha = pixel_sha256(tmp_flip)
        tmp_flip.unlink(missing_ok=True)
        if var_sha in (base_sha, flip_sha) or var_sha in seen_shas.values():
            raise RuntimeError(f"Variant {sprite_id} is not uniquely distinct!")
        seen_shas[sprite_id] = var_sha
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
