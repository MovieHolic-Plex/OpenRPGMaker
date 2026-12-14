#!/usr/bin/env python3
"""sn05_b01 generator: Snow North Frostpine & Aurora Taiga Centerpieces (5 sprites).

Sprites:
  - sn-w05-elder-icefall-cedar (80x80)
  - sn-w05-elder-aurora-worldtree (80x80)
  - sn-w05-grove-taiga-spruce (80x64)
  - sn-w05-arch-frost-bough (80x64)
  - sn-w05-tree-heavy-snow-pine (64x64)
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
    "sn-w05-elder-icefall-cedar",
    "sn-w05-elder-aurora-worldtree",
    "sn-w05-grove-taiga-spruce",
    "sn-w05-arch-frost-bough",
    "sn-w05-tree-heavy-snow-pine",
)


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky snow, needle, or bark cluster (zero 1px confetti)."""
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
    """Sculpt a curved 3-7px 3D root or bough with 45-deg top-left lighting."""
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
                step_j = (h32(px // 3, py // 3, idx + 7) % 3) - 1
                if frac <= 0.30:
                    c.P(px, py, mat_lit, max(1, lit_t + (0 if step_j >= 0 else -1)))
                elif frac <= 0.68:
                    c.P(px, py, mat_mid, max(1, mid_t + (1 if step_j > 0 else 0)))
                else:
                    c.P(px, py, mat_shd, max(0, shd_t))


def paint_bark_trunk(
    c: MaterialCanvas,
    cx_top: float,
    cx_bot: float,
    y_top: int,
    y_bot: int,
    hw_top: float,
    hw_bot: float,
    *,
    lit_mat: str = "cedar",
    mid_mat: str = "wood",
    shd_mat: str = "darkwood",
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    sway: float = 0.8,
    seed: int = 1,
) -> None:
    """Sculpt a textured 3/4 boreal trunk with vertical bark plates & flared base."""
    span = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        u = (y - y_top) / span
        flare = u * u * 1.15
        hw = hw_top + (hw_bot - hw_top) * min(1.0, flare * 0.72 + u * 0.35)
        sx = math.sin(u * 3.1 + seed) * sway
        cx = cx_top + (cx_bot - cx_top) * u + sx
        xl, xr = int(round(cx - hw)), int(round(cx + hw))
        w = max(3, xr - xl + 1)
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            plate = h32(x // 2, y // 4, seed) % 3
            if y < y_top + 3:
                c.P(x, y, shd_mat, max(0, shd_t))
            elif fx < 0.26:
                c.P(x, y, lit_mat if plate != 2 else mid_mat, lit_t if fx < 0.14 else max(2, lit_t - 1))
            elif fx < 0.56:
                c.P(x, y, mid_mat, mid_t + (1 if plate == 0 else 0))
            elif fx < 0.82:
                c.P(x, y, mid_mat, max(1, mid_t - 1))
            else:
                c.P(x, y, shd_mat, shd_t if plate != 1 else max(0, shd_t - 1))


def draw_snowdrift_mound(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    seed: int = 1,
) -> None:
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


def sculpt_snow_bough_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    needle_mat: str = "foliage",
    sec_mat: str = "teal",
    snow_ratio: float = 0.62,
    lit_bias: float = 0.0,
    seed: int = 1,
) -> None:
    """Sculpt a 3/4 boreal pine/cedar bough lobe: serrated needle skirt + stepped 2-5px snow cushion."""
    # 1. Lower serrated pine/spruce needle shelf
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

    # Serrated 3x2 drooping needle tuft tabs along bottom & flanks (zero smooth oval)
    for tx_off in range(-rx + 1, rx, 3):
        tuft_h = 2 + (h32(tx_off + rx, 3, seed) % 2)
        tuft_w = 2 + (h32(tx_off + rx, 4, seed) % 2)
        rel = abs(tx_off) / max(1.0, float(rx))
        base_y = cy + int(round(ry * math.sqrt(max(0.15, 1.0 - rel * rel * 0.78))))
        for dy in range(tuft_h):
            for dx in range(tuft_w):
                n_mask.add((cx + tx_off + dx, base_y + dy))

    # Cast shadow onto lower boughs already on canvas
    for (x, y) in n_mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in n_mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in ("foliage", "teal", "green", "moss"):
                    c.P(qx, qy, g[0], 0)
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

    # 2. Thick 3/4 snow pillow perched on the upper-left / top plane of the bough
    if snow_ratio <= 0.05:
        return
    s_ry = max(2, int(round(ry * snow_ratio)))
    s_cy = cy - max(1, ry - s_ry)
    s_rx = max(3, rx - 1)
    s_mask: set[tuple[int, int]] = set()
    for row in range(-s_ry, s_ry + 1):
        ny = row / max(1.0, float(s_ry))
        span = int(round(s_rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.84))))
        if span < 2:
            continue
        band = (row + s_ry) // 2
        jl = (h32(band, 7, seed) % 3) - 1
        jr = (h32(band, 8, seed) % 3) - 1
        for x in range(cx - span + jl - 1, cx + span + jr):
            s_mask.add((x, s_cy + row))

    # Scalloped 3-4px overhanging snowdrifts along the lower snow lip
    for tx_off in range(-s_rx + 1, s_rx - 1, 4):
        dr_w = 3 + (h32(tx_off + s_rx, 9, seed) % 2)
        dr_h = 2
        rel = abs(tx_off) / max(1.0, float(s_rx))
        lip_y = s_cy + int(round(s_ry * math.sqrt(max(0.1, 1.0 - rel * rel * 0.75))))
        for dy in range(dr_h):
            for dx in range(dr_w):
                if dy == dr_h - 1 and dx in (0, dr_w - 1) and dr_w >= 4:
                    continue
                s_mask.add((cx + tx_off + dx, lip_y + dy))

    for (x, y) in sorted(s_mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(s_rx))
        ny = (y - s_cy) / max(1.0, float(s_ry + 1))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 41) % 3) - 1) * 0.15
        lit = -0.52 * nx - 0.78 * ny + lit_bias + cj
        is_lip = (x, y + 1) not in s_mask
        if is_lip and ny > 0.15:
            c.P(x, y, "coolwhite", 1 if nx < 0.25 else 0)
            if c.on(x, y + 1):
                g = c.get(x, y + 1)
                if g and g[0] in ("foliage", "teal", "green"):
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
    """Paint a chunky 2-3px hanging glacial icicle (zero 1px floating confetti)."""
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


def draw_spruce_tree_unit(
    c: MaterialCanvas,
    cx: int,
    y_apex: int,
    y_base: int,
    max_rx: int,
    *,
    tiers: int = 4,
    lit_bias: float = 0.0,
    seed: int = 1,
) -> None:
    """Paint one complete snow-hooded conical 3/4 alpine spruce tree (bottom-up)."""
    trunk_top = y_apex + int((y_base - y_apex) * 0.58)
    paint_bark_trunk(
        c,
        cx,
        cx,
        trunk_top,
        y_base,
        2.0,
        3.5,
        lit_mat="cedar",
        mid_mat="wood",
        shd_mat="darkwood",
        lit_t=4,
        mid_t=3,
        shd_t=1,
        sway=0.4,
        seed=seed,
    )
    crown_h = max(16, (y_base - 4) - y_apex)
    for idx in range(tiers - 1, -1, -1):
        frac = (idx + 0.65) / tiers
        cy = y_apex + int(round(crown_h * frac))
        rx = max(4, int(round(3 + (max_rx - 3) * ((idx + 1) / tiers) ** 0.92)))
        ry = max(3, int(round(crown_h / (tiers * 1.45))) + (1 if idx == tiers - 1 else 0))
        if idx >= 1:
            sculpt_snow_bough_lobe(
                c,
                cx - max(2, rx // 3),
                cy,
                max(4, int(rx * 0.72)),
                ry,
                needle_mat="foliage",
                sec_mat="teal",
                snow_ratio=0.60,
                lit_bias=lit_bias + 0.12,
                seed=seed + idx * 7 + 1,
            )
            sculpt_snow_bough_lobe(
                c,
                cx + max(2, rx // 3),
                cy + 1,
                max(4, int(rx * 0.72)),
                ry,
                needle_mat="foliage",
                sec_mat="teal",
                snow_ratio=0.56,
                lit_bias=lit_bias - 0.14,
                seed=seed + idx * 7 + 2,
            )
        sculpt_snow_bough_lobe(
            c,
            cx,
            cy - (1 if idx > 0 else 2),
            max(4, int(rx * (0.76 if idx > 0 else 0.88))),
            ry,
            needle_mat="foliage",
            sec_mat="teal",
            snow_ratio=0.66,
            lit_bias=lit_bias + 0.05,
            seed=seed + idx * 7 + 3,
        )
    # Crisp conical snow spire leader at apex (sunlit left, cool shaded right)
    stamp_pad(c, cx - 2, y_apex + 1, 3, 3, "white", 6)
    stamp_pad(c, cx, y_apex + 2, 3, 3, "coolwhite", 3)
    c.R(cx - 1, y_apex, 2, 2, "white", 6)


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
    snow_mats = {"white", "coolwhite", "cream"}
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


def build_icefall_cedar(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-elder-icefall-cedar (80x80): Ancient Nordic cedar over granite crag with glacial waterfall."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Rear dark pine/cedar canopy pockets
    sculpt_snow_bough_lobe(c, 21, 31, 13, 7, needle_mat="foliage", sec_mat="teal", snow_ratio=0.45, lit_bias=-0.1, seed=11)
    sculpt_snow_bough_lobe(c, 58, 32, 13, 7, needle_mat="foliage", sec_mat="teal", snow_ratio=0.42, lit_bias=-0.2, seed=12)

    # 2. Faceted 3/4 Fjord Granite Crag (irregular stepped rocky cliff shoulders, zero boxy rectangle!)
    for y in range(45, 75):
        top_zone = y < 55
        jag_l = (h32(y // 3, 1, 91) % 4) + (3 if y < 48 else 0) + (2 if y > 70 else 0)
        jag_r = (h32(y // 3, 2, 91) % 4) + (3 if y < 48 else 0) + (3 if y > 69 else 0)
        xl, xr = 8 + jag_l, 71 - jag_r
        for x in range(xl, xr + 1):
            bx, by = x // 4, y // 3
            v = h32(bx, by, 77) % 4
            if top_zone:
                t = 5 if (x < 38 and v != 0) else (4 if x < 55 else 3)
                if y == 54:
                    t = min(6, t + 1)
                c.P(x, y, "stone" if v != 1 else "flagstone", t)
            else:
                nx = (x - xl) / max(1, xr - xl)
                base_t = 3 if nx < 0.34 else (2 if nx < 0.72 else 1)
                dt = 1 if (v == 0 and nx < 0.6) else (-1 if v == 3 else 0)
                if y == 55 or y >= 73:
                    base_t = max(0, base_t - 1)
                c.P(x, y, "stone" if (bx + by) % 2 == 0 else "flagstone", max(0, min(5, base_t + dt)))

    # Stepped rock outcrop toe on left & right + vertical cliff fissures
    stamp_pad(c, 7, 63, 6, 8, "stone", 3)
    stamp_pad(c, 8, 62, 5, 3, "stone", 5)
    stamp_pad(c, 66, 64, 6, 7, "flagstone", 1)
    c.R(25, 56, 2, 17, "stone", 0)
    c.R(27, 57, 2, 15, "flagstone", 3)
    c.R(53, 56, 2, 17, "stone", 0)
    c.R(55, 58, 2, 14, "stone", 1)

    # Snow cushions blanketing left & right 3/4 crag shoulders
    draw_snowdrift_mound(c, 19, 49, 11, 5, seed=81)
    draw_snowdrift_mound(c, 60, 50, 11, 5, seed=82)
    draw_snowdrift_mound(c, 15, 73, 10, 3, seed=83)
    draw_snowdrift_mound(c, 64, 73, 9, 3, seed=84)

    # 3. Asymmetric Gnarled Ancient Cedar Roots Straddling the Glacial Chute + Trunk Bole
    thick_limb(c, [(33, 40, 7), (25, 47, 6), (22, 57, 6), (16, 68, 5), (14, 73, 5)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(23, 56, 4), (27, 65, 4), (26, 72, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(46, 41, 7), (54, 48, 6), (57, 58, 5), (62, 70, 5)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=0)
    thick_limb(c, [(55, 54, 4), (52, 63, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    paint_bark_trunk(c, 38, 40, 28, 46, 7.0, 9.5, sway=1.1, seed=15)
    # Gnarled dark cavern notch under root bridge where glacial meltwater spills out
    for dy in range(6):
        hw = 5 + (dy // 2)
        c.HL(40 - hw, 45 + dy, hw * 2, "navy" if dy < 3 else "blue", 0 if dy < 2 else 1)

    # 4. Flowing Icy-Blue Glacial Waterfall Column (x=33..46, y=48..75 -> 14px wide x 28px vertical!)
    for y in range(48, 74):
        for x in range(33, 47):
            col_band = (x - 33) // 2
            seg = (y + col_band * 2) // 3
            v = h32(col_band, seg, 303) % 5
            if x in (33, 46):
                c.P(x, y, "blue", 2 if x == 33 else 1)
            elif v == 0 and y % 4 < 2:
                c.P(x, y, "white", 6 if x < 41 else 5)
            elif col_band in (1, 3):
                c.P(x, y, "teal", 5 if v >= 3 else 4)
            elif col_band in (2, 4):
                c.P(x, y, "blue", 5 if v >= 2 else 4)
            else:
                c.P(x, y, "blue", 3 if v >= 2 else 2)

    # Waterfall spill crest & churning icy plunge pool (y=71..77, x=26..54)
    stamp_pad(c, 34, 48, 5, 3, "teal", 5)
    stamp_pad(c, 39, 49, 5, 3, "blue", 5)
    stamp_pad(c, 35, 52, 4, 2, "white", 6)
    for y in range(71, 78):
        span = 14 - abs(y - 74) * 2
        for x in range(40 - span, 40 + span + 1):
            bx = x // 3
            if y in (71, 77) or abs(x - 40) >= span - 1:
                c.P(x, y, "coolwhite" if y == 71 else "blue", 4 if y == 71 else 2)
            elif (bx + y // 2) % 3 == 0:
                c.P(x, y, "white", 6 if x < 42 else 5)
            elif bx % 2 == 0:
                c.P(x, y, "teal", 4)
            else:
                c.P(x, y, "blue", 4 if y < 75 else 3)

    # Flanking crystalline icicle curtains beside the waterfall chute
    for ix, ih in ((30, 8), (32, 6), (47, 7), (50, 9)):
        draw_icicle(c, ix, 54, ih, bright=(ix < 40))

    # 5. Spreading Cedar Upper Boughs & Monumental Multi-Tiered Snow-Laden Crown
    thick_limb(c, [(34, 34, 6), (22, 29, 5), (12, 27, 4)], "cedar", "wood", "darkwood", horiz=True)
    thick_limb(c, [(45, 34, 6), (57, 30, 5), (67, 28, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    # Lower broad cedar bough shelves
    sculpt_snow_bough_lobe(c, 15, 28, 12, 7, needle_mat="foliage", sec_mat="teal", snow_ratio=0.62, lit_bias=0.14, seed=21)
    sculpt_snow_bough_lobe(c, 64, 29, 12, 7, needle_mat="foliage", sec_mat="teal", snow_ratio=0.56, lit_bias=-0.18, seed=22)
    sculpt_snow_bough_lobe(c, 30, 31, 12, 7, needle_mat="foliage", sec_mat="teal", snow_ratio=0.60, lit_bias=0.06, seed=23)
    sculpt_snow_bough_lobe(c, 49, 31, 12, 7, needle_mat="foliage", sec_mat="teal", snow_ratio=0.56, lit_bias=-0.08, seed=24)

    # Mid-tier notched cedar shelves
    sculpt_snow_bough_lobe(c, 21, 19, 13, 7, needle_mat="foliage", sec_mat="teal", snow_ratio=0.66, lit_bias=0.16, seed=25)
    sculpt_snow_bough_lobe(c, 58, 20, 13, 7, needle_mat="foliage", sec_mat="teal", snow_ratio=0.60, lit_bias=-0.14, seed=26)
    sculpt_snow_bough_lobe(c, 39, 21, 14, 7, needle_mat="foliage", sec_mat="teal", snow_ratio=0.64, lit_bias=0.04, seed=27)

    # Upper sunlit snow-hooded crown
    sculpt_snow_bough_lobe(c, 28, 11, 11, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.70, lit_bias=0.18, seed=28)
    sculpt_snow_bough_lobe(c, 51, 12, 11, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.62, lit_bias=-0.10, seed=29)
    sculpt_snow_bough_lobe(c, 39, 7, 12, 5, needle_mat="foliage", sec_mat="teal", snow_ratio=0.74, lit_bias=0.14, seed=30)

    # Hanging bough icicles
    draw_icicle(c, 9, 34, 5, bright=True)
    draw_icicle(c, 69, 35, 5, bright=False)

    cleanup_and_selout(c)
    c.foot_shadow(11, 75, 18, h=2, mat="ink", t=0)
    c.foot_shadow(51, 75, 18, h=2, mat="ink", t=0)
    c.foot_shadow(28, 78, 24, h=2, mat="ink", t=1)
    return c


def build_aurora_worldtree(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-elder-aurora-worldtree (80x80): Silver-barked sacred tree with frost-teal crown & aurora runes."""
    c = MaterialCanvas(80, 80, ramps)

    # 1. Rear frost-teal canopy pockets
    sculpt_snow_bough_lobe(c, 19, 29, 12, 7, needle_mat="teal", sec_mat="foliage", snow_ratio=0.45, lit_bias=-0.05, seed=41)
    sculpt_snow_bough_lobe(c, 61, 30, 12, 7, needle_mat="teal", sec_mat="foliage", snow_ratio=0.40, lit_bias=-0.18, seed=42)

    # 2. Sacred Snowdrift Mound & 5 Sweeping Silver-Barked Buttress Roots
    draw_snowdrift_mound(c, 40, 71, 29, 5, seed=43)
    thick_limb(c, [(29, 50, 6), (19, 60, 5), (11, 69, 5)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(51, 50, 6), (61, 60, 5), (69, 70, 5)], "kinari", "stone", "stone", lit_t=4, mid_t=2, shd_t=0)

    # Monumental silver-white trunk bole (x=25..55, y=31..71)
    paint_bark_trunk(
        c,
        40,
        40,
        31,
        71,
        10.5,
        15.0,
        lit_mat="cream",
        mid_mat="kinari",
        shd_mat="stone",
        lit_t=6,
        mid_t=3,
        shd_t=1,
        sway=0.6,
        seed=44,
    )
    # Front-left & front-right curved organic silver buttress roots framing the hollow
    thick_limb(c, [(31, 51, 7), (27, 60, 6), (21, 68, 6), (17, 74, 5)], "cream", "kinari", "stone", lit_t=6, mid_t=4, shd_t=1)
    thick_limb(c, [(35, 57, 5), (31, 67, 5), (29, 74, 4)], "cream", "kinari", "stone", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(49, 51, 7), (53, 60, 6), (59, 68, 6), (63, 74, 5)], "kinari", "stone", "stone", lit_t=4, mid_t=2, shd_t=0)
    thick_limb(c, [(45, 58, 5), (49, 67, 5), (51, 74, 4)], "kinari", "stone", "stone", lit_t=3, mid_t=2, shd_t=0)

    # Spreading upper silver limbs supporting the sacred umbrella canopy
    thick_limb(c, [(33, 38, 7), (20, 30, 6), (10, 26, 4)], "cream", "kinari", "stone", lit_t=6, mid_t=4, shd_t=1, horiz=True)
    thick_limb(c, [(47, 38, 7), (60, 31, 6), (70, 27, 4)], "kinari", "stone", "stone", lit_t=4, mid_t=3, shd_t=1, horiz=True)

    # 3. Organic Teardrop Tree Hollow (tapered gnarled knot apex, natural bark rim) + Glowing Aurora Runes!
    for y in range(46, 72):
        t_h = (y - 46) / 25.0
        arch_hw = max(2, int(round(2.0 + 6.2 * math.sin(min(1.0, t_h * 1.12) * math.pi * 0.72))))
        cx_h = 40 + (1 if 53 <= y <= 61 else 0)
        for x in range(cx_h - arch_hw, cx_h + arch_hw + 1):
            edge_d = arch_hw - abs(x - cx_h)
            if edge_d == 0:
                c.P(x, y, "stone", 2 if x > cx_h else 0)
            elif edge_d == 1:
                c.P(x, y, "navy", 1)
            else:
                c.P(x, y, "navy" if (x + y) % 3 != 0 else "ink", 0)

    # Organic radial aurora glow + Nordic Elder Rune Sigil (zero rectangular box!)
    rune_pts = [
        (39, 51, 2, 15),
        (36, 54, 3, 2),
        (41, 54, 3, 2),
        (37, 57, 6, 2),
        (36, 61, 3, 2),
        (41, 61, 3, 2),
    ]
    for rx, ry, rw, rh in rune_pts:
        c.R(rx - 1, ry - 1, rw + 2, rh + 2, "blue", 3)
    for rx, ry, rw, rh in rune_pts:
        c.R(rx, ry, rw, rh, "teal", 5 if rx <= 39 else 4)
    c.R(39, 56, 2, 4, "white", 6)
    c.R(38, 63, 4, 2, "blue", 5)
    # Aurora light spill onto threshold snow at foot of hollow
    stamp_pad(c, 35, 70, 5, 3, "teal", 4)
    stamp_pad(c, 40, 70, 5, 3, "blue", 4)
    c.R(38, 70, 4, 2, "teal", 5)

    # Secondary glowing cyan aurora bark runes carved into left & right silver trunk flanks
    c.R(28, 43, 2, 7, "teal", 5)
    c.R(27, 45, 4, 2, "blue", 4)
    c.R(50, 44, 2, 7, "teal", 4)
    c.R(49, 47, 4, 2, "blue", 4)

    # 4. Grand Frost-Teal & Snow Sacred Canopy (wide multi-lobed 3/4 crown, y=2..36)
    sculpt_snow_bough_lobe(c, 13, 25, 11, 7, needle_mat="teal", sec_mat="foliage", snow_ratio=0.58, lit_bias=0.16, seed=51)
    sculpt_snow_bough_lobe(c, 67, 26, 11, 7, needle_mat="teal", sec_mat="foliage", snow_ratio=0.52, lit_bias=-0.16, seed=52)
    sculpt_snow_bough_lobe(c, 28, 28, 12, 7, needle_mat="teal", sec_mat="moss", snow_ratio=0.56, lit_bias=0.08, seed=53)
    sculpt_snow_bough_lobe(c, 52, 28, 12, 7, needle_mat="teal", sec_mat="foliage", snow_ratio=0.52, lit_bias=-0.08, seed=54)

    sculpt_snow_bough_lobe(c, 20, 17, 13, 7, needle_mat="teal", sec_mat="moss", snow_ratio=0.64, lit_bias=0.16, seed=55)
    sculpt_snow_bough_lobe(c, 60, 18, 13, 7, needle_mat="teal", sec_mat="foliage", snow_ratio=0.58, lit_bias=-0.12, seed=56)
    sculpt_snow_bough_lobe(c, 40, 19, 14, 7, needle_mat="teal", sec_mat="moss", snow_ratio=0.62, lit_bias=0.06, seed=57)

    sculpt_snow_bough_lobe(c, 28, 10, 12, 6, needle_mat="teal", sec_mat="moss", snow_ratio=0.68, lit_bias=0.18, seed=58)
    sculpt_snow_bough_lobe(c, 52, 11, 12, 6, needle_mat="teal", sec_mat="foliage", snow_ratio=0.62, lit_bias=-0.08, seed=59)
    sculpt_snow_bough_lobe(c, 40, 7, 13, 5, needle_mat="teal", sec_mat="moss", snow_ratio=0.72, lit_bias=0.15, seed=60)

    # Shimmering aurora-ice crystal buds tucked under the sacred canopy rim
    for ax, ay in ((15, 31), (26, 33), (53, 33), (64, 32)):
        c.R(ax, ay, 2, 3, "teal", 5)
        c.R(ax + 1, ay + 1, 2, 3, "blue", 4)

    cleanup_and_selout(c)
    c.foot_shadow(11, 75, 58, h=2, mat="ink", t=0)
    return c


def build_taiga_spruce_grove(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-grove-taiga-spruce (80x64): Dense 3/4 alpine stand of 4 overlapping snow-hooded spruce trees."""
    c = MaterialCanvas(80, 64, ramps)

    # Shared rolling alpine snowbank floor (staggered 3/4 depth)
    draw_snowdrift_mound(c, 28, 53, 20, 4, seed=71)
    draw_snowdrift_mound(c, 54, 54, 19, 4, seed=72)
    draw_snowdrift_mound(c, 18, 57, 14, 4, seed=73)
    draw_snowdrift_mound(c, 45, 58, 18, 4, seed=74)
    draw_snowdrift_mound(c, 65, 57, 12, 4, seed=75)

    # Tree 1 (rear-left alpine spruce, deeper Y=52)
    draw_spruce_tree_unit(c, 29, 4, 52, 13, tiers=4, lit_bias=-0.04, seed=101)
    # Tree 2 (rear-right tall sentinel spruce, Y=53)
    draw_spruce_tree_unit(c, 53, 2, 53, 14, tiers=4, lit_bias=-0.12, seed=117)
    # Tree 3 (foreground-left stout snow-hooded spruce, Y=58)
    draw_spruce_tree_unit(c, 15, 11, 58, 13, tiers=4, lit_bias=0.14, seed=133)
    # Tree 4 (foreground-right/center dominant spruce, Y=60, + low side-shoot at right)
    draw_spruce_tree_unit(c, 42, 7, 60, 15, tiers=4, lit_bias=0.06, seed=149)
    sculpt_snow_bough_lobe(c, 66, 46, 9, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.64, lit_bias=-0.10, seed=161)
    sculpt_snow_bough_lobe(c, 66, 38, 7, 5, needle_mat="foliage", sec_mat="teal", snow_ratio=0.68, lit_bias=-0.06, seed=162)

    cleanup_and_selout(c)
    c.foot_shadow(8, 60, 65, h=2, mat="ink", t=0)
    return c


def build_frost_bough_arch(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-arch-frost-bough (80x64): Walkable 3/4 snow-draped pine & ice-crystal arch (clear 2-tile center trail)."""
    c = MaterialCanvas(80, 64, ramps)

    # 1. Ground snowbanks ONLY under left & right pillars (keeping x=24..55 completely open!)
    draw_snowdrift_mound(c, 13, 57, 10, 4, seed=201)
    draw_snowdrift_mound(c, 67, 57, 10, 4, seed=202)

    # 2. Recessed 3/4 Inner Barrel Soffit & Arching Gnarled Pine Pillars
    thick_limb(
        c,
        [(18, 52, 6), (19, 34, 6), (26, 22, 6), (40, 18, 6), (54, 22, 6), (61, 34, 6), (62, 52, 6)],
        "wood",
        "darkwood",
        "darkwood",
        lit_t=3,
        mid_t=1,
        shd_t=0,
    )
    # Front sturdy left & right pine trunks arching overhead
    paint_bark_trunk(c, 14, 12, 24, 59, 4.5, 6.5, sway=0.5, seed=205)
    paint_bark_trunk(c, 66, 68, 24, 59, 4.5, 6.5, lit_mat="wood", mid_mat="wood", shd_mat="darkwood", lit_t=4, mid_t=2, shd_t=0, sway=-0.5, seed=206)
    thick_limb(
        c,
        [(13, 27, 7), (23, 17, 7), (40, 14, 7), (57, 17, 7), (67, 27, 7)],
        "cedar",
        "wood",
        "darkwood",
        lit_t=5,
        mid_t=3,
        shd_t=1,
        horiz=True,
    )

    # 3. Pointed Faceted Glacial Ice-Crystal Prisms bracing left & right pillar bases (stay outside x=24..55!)
    for px, py, pw, ph, hi in ((16, 43, 4, 14, True), (19, 46, 4, 12, False), (5, 46, 4, 12, True)):
        c.R(px + 1, py, 2, 2, "white", 6 if hi else 5)
        c.R(px, py + 2, pw, ph - 2, "blue", 4 if hi else 3)
        c.R(px, py + 2, 2, ph - 4, "teal", 5 if hi else 4)
        c.VL(px + pw - 1, py + 3, ph - 3, "blue", 2)
    for px, py, pw, ph, hi in ((57, 46, 4, 12, True), (60, 43, 4, 14, False), (71, 47, 4, 11, False)):
        c.R(px + 1, py, 2, 2, "coolwhite", 5 if hi else 4)
        c.R(px, py + 2, pw, ph - 2, "blue", 3 if hi else 2)
        c.R(px, py + 2, 2, ph - 4, "teal", 4 if hi else 3)
        c.VL(px + pw - 1, py + 3, ph - 3, "navy", 1)

    # 4. Snow-Draped Pine Bough Mantle Crown across the Arch Span (y=2..26)
    sculpt_snow_bough_lobe(c, 12, 23, 10, 7, needle_mat="foliage", sec_mat="teal", snow_ratio=0.62, lit_bias=0.16, seed=211)
    sculpt_snow_bough_lobe(c, 68, 24, 10, 7, needle_mat="foliage", sec_mat="teal", snow_ratio=0.54, lit_bias=-0.16, seed=212)
    sculpt_snow_bough_lobe(c, 24, 15, 11, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.66, lit_bias=0.14, seed=213)
    sculpt_snow_bough_lobe(c, 56, 16, 11, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.58, lit_bias=-0.12, seed=214)
    sculpt_snow_bough_lobe(c, 40, 11, 14, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.70, lit_bias=0.08, seed=215)
    sculpt_snow_bough_lobe(c, 33, 8, 10, 5, needle_mat="foliage", sec_mat="teal", snow_ratio=0.74, lit_bias=0.16, seed=216)
    sculpt_snow_bough_lobe(c, 48, 9, 10, 5, needle_mat="foliage", sec_mat="teal", snow_ratio=0.66, lit_bias=-0.04, seed=217)

    # Sparkling overhead icicles hanging from arch soffit (strictly y <= 28 in center corridor!)
    for ix, iy, ih in ((27, 21, 6), (34, 19, 6), (44, 19, 6), (51, 21, 6), (9, 30, 5), (70, 31, 5)):
        draw_icicle(c, ix, iy, ih, bright=(ix < 45))

    # Guarantee 100% transparent 2-tile (32px) walkable center trail (x=24..55, y=29..63)
    c.R(24, 29, 32, 35, None)

    cleanup_and_selout(c)
    c.R(24, 29, 32, 35, None)
    c.foot_shadow(4, 60, 19, h=2, mat="ink", t=0)
    c.foot_shadow(57, 60, 19, h=2, mat="ink", t=0)
    return c


def build_heavy_snow_pine(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-tree-heavy-snow-pine (64x64): Classic 3/4 boreal pine with thick sculpted snow cushions."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Root snowdrift mound & sturdy rough-barked boreal pine trunk
    draw_snowdrift_mound(c, 32, 56, 17, 4, seed=301)
    paint_bark_trunk(c, 32, 32, 33, 57, 3.5, 5.5, sway=0.6, seed=302)
    thick_limb(c, [(29, 49, 4), (22, 56, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(35, 49, 4), (42, 56, 4)], "wood", "wood", "darkwood", lit_t=3, mid_t=2, shd_t=0)
    # Warm bark knot on trunk
    c.R(31, 45, 3, 3, "darkwood", 1)
    c.P(30, 45, "cedar", 4)
    c.P(30, 46, "cedar", 4)

    # 2. Rear shaded lower bough pockets
    sculpt_snow_bough_lobe(c, 16, 36, 10, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.46, lit_bias=-0.06, seed=305)
    sculpt_snow_bough_lobe(c, 48, 37, 10, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.42, lit_bias=-0.18, seed=306)

    # 3. Four Classic Tiered Boreal Pine Needle Shelves + Plump Sculpted Coolwhite Snow Cushions
    # Tier 4 (broadest lower pine boughs)
    sculpt_snow_bough_lobe(c, 15, 34, 12, 7, needle_mat="foliage", sec_mat="teal", snow_ratio=0.64, lit_bias=0.14, seed=311)
    sculpt_snow_bough_lobe(c, 49, 35, 12, 7, needle_mat="foliage", sec_mat="teal", snow_ratio=0.58, lit_bias=-0.16, seed=312)
    sculpt_snow_bough_lobe(c, 32, 37, 13, 7, needle_mat="foliage", sec_mat="teal", snow_ratio=0.66, lit_bias=0.04, seed=313)

    # Tier 3 (mid-lower notched shelves)
    sculpt_snow_bough_lobe(c, 19, 24, 12, 7, needle_mat="foliage", sec_mat="teal", snow_ratio=0.68, lit_bias=0.16, seed=314)
    sculpt_snow_bough_lobe(c, 45, 25, 12, 7, needle_mat="foliage", sec_mat="teal", snow_ratio=0.60, lit_bias=-0.12, seed=315)
    sculpt_snow_bough_lobe(c, 32, 26, 12, 7, needle_mat="foliage", sec_mat="teal", snow_ratio=0.68, lit_bias=0.06, seed=316)

    # Tier 2 (upper-mid shelves)
    sculpt_snow_bough_lobe(c, 23, 15, 10, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.72, lit_bias=0.18, seed=317)
    sculpt_snow_bough_lobe(c, 41, 16, 10, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.64, lit_bias=-0.10, seed=318)
    sculpt_snow_bough_lobe(c, 32, 16, 11, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.72, lit_bias=0.08, seed=319)

    # Tier 1 (sunlit snow-hooded crown dome)
    sculpt_snow_bough_lobe(c, 28, 8, 9, 5, needle_mat="foliage", sec_mat="teal", snow_ratio=0.76, lit_bias=0.20, seed=320)
    sculpt_snow_bough_lobe(c, 36, 9, 9, 5, needle_mat="foliage", sec_mat="teal", snow_ratio=0.68, lit_bias=-0.04, seed=321)
    sculpt_snow_bough_lobe(c, 32, 6, 8, 4, needle_mat="foliage", sec_mat="teal", snow_ratio=0.80, lit_bias=0.18, seed=322)

    cleanup_and_selout(c)
    c.foot_shadow(15, 60, 34, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "sn-w05-elder-icefall-cedar": build_icefall_cedar,
        "sn-w05-elder-aurora-worldtree": build_aurora_worldtree,
        "sn-w05-grove-taiga-spruce": build_taiga_spruce_grove,
        "sn-w05-arch-frost-bough": build_frost_bough_arch,
        "sn-w05-tree-heavy-snow-pine": build_heavy_snow_pine,
    }
    for sprite_id in TARGETS:
        canvas = builders[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
