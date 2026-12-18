#!/usr/bin/env python3
"""sn05_b03 generator: Snow North Highland Firs, Deadwood, Larch, Sapling & Berry Bush (5 sprites).

Sprites:
  - sn-w05-tree-windswept-fir (48x64)
  - sn-w05-tree-frozen-deadwood (48x64)
  - sn-w05-tree-amber-larch (48x64)
  - sn-w05-tree-snow-sapling (32x48)
  - sn-w05-bush-frost-berry (32x32)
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
    "sn-w05-tree-windswept-fir",
    "sn-w05-tree-frozen-deadwood",
    "sn-w05-tree-amber-larch",
    "sn-w05-tree-snow-sapling",
    "sn-w05-bush-frost-berry",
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
    """Sculpt a curved 2-7px 3D trunk, root, or snag limb with 45-deg top-left lighting."""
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
                step_j = (h32(px // 2, py // 3, idx + 13) % 3) - 1
                if frac <= 0.32:
                    c.P(px, py, mat_lit, max(1, lit_t + (0 if step_j >= 0 else -1)))
                elif frac <= 0.68:
                    c.P(px, py, mat_mid, max(1, mid_t + (1 if step_j > 0 else 0)))
                else:
                    c.P(px, py, mat_shd, max(0, shd_t))


def draw_snowdrift_mound(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, seed: int = 1) -> None:
    """Multi-lobed 3/4 snowdrift pillow with stepped 3x2 facets."""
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
    top_t: int = 4,
    seed: int = 1,
) -> None:
    """Sculpt a 3/4 boreal bough/shrub lobe: serrated needle skirt + stepped 2-4px snow cushion."""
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
                if g and g[0] in ("foliage", "teal", "green", "moss", "orange", "yellow"):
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
            t = min(rmax, max(1, top_t - 2))
        elif lit < 0.28:
            t = min(rmax, max(2, top_t - 1))
        else:
            t = min(rmax, top_t)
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

    for tx_off in range(-s_rx + 1, s_rx - 1, 3):
        dr_w = 2 + (h32(tx_off + s_rx, 9, seed) % 2)
        rel = abs(tx_off) / max(1.0, float(s_rx))
        lip_y = s_cy + int(round(s_ry * math.sqrt(max(0.1, 1.0 - rel * rel * 0.75))))
        for dy in range(2):
            for dx in range(dr_w):
                s_mask.add((s_cx + tx_off + dx, lip_y + dy))

    for (x, y) in sorted(s_mask, key=lambda p: (p[1], p[0])):
        nx = (x - s_cx) / max(1.0, float(s_rx))
        ny = (y - s_cy) / max(1.0, float(s_ry + 1))
        bx, by = x // 2, y // 2
        cj = ((h32(bx, by, seed + 41) % 3) - 1) * 0.16
        lit = -0.52 * nx - 0.78 * ny + lit_bias + cj
        is_lip = (x, y + 1) not in s_mask
        if is_lip and ny > 0.15:
            c.P(x, y, "coolwhite", 1 if nx < 0.25 else 0)
            if c.on(x, y + 1):
                g = c.get(x, y + 1)
                if g and g[0] in ("foliage", "teal", "green", "moss", "orange", "yellow"):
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
    foliage_mats = {"foliage", "teal", "green", "moss", "orange", "yellow"}
    glow_mats = {"blue", "red", "pink"}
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


def build_windswept_fir(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-tree-windswept-fir (48x64): Wind-bent highland fir leaning leeward (right) with windward snowbank."""
    c = MaterialCanvas(48, 64, ramps)

    # Heavy windward snowdrift banked high up against the left base of the wind-bent trunk!
    draw_snowdrift_mound(c, 20, 57, 13, 4, seed=11)
    draw_snowdrift_mound(c, 13, 54, 8, 5, seed=12)

    # Wind-bent trunk leaning leeward (from x=18 at roots -> x=29 at crown) + windward snow plaster strip!
    thick_limb(
        c,
        [(18, 57, 8), (19, 46, 7), (22, 35, 6), (26, 23, 5), (30, 12, 4)],
        "cedar",
        "wood",
        "darkwood",
        lit_t=5,
        mid_t=3,
        shd_t=1,
    )
    # Thick snow rime plastered along windward (left) edge of the lower trunk
    thick_limb(c, [(14, 55, 4), (16, 46, 3), (19, 38, 2)], "white", "coolwhite", "coolwhite", lit_t=6, mid_t=4, shd_t=2)

    # Wind-combed asymmetric highland fir boughs (short compact windward left, streaming leeward right!)
    # Tier 4 (lowest wind-streamed boughs)
    sculpt_snow_bough_lobe(c, 16, 41, 8, 5, needle_mat="green", sec_mat="foliage", snow_ratio=0.72, snow_left_shift=-2, lit_bias=0.22, seed=21)
    sculpt_snow_bough_lobe(c, 33, 43, 11, 6, needle_mat="foliage", sec_mat="green", snow_ratio=0.45, snow_left_shift=-2, lit_bias=-0.10, seed=22)
    sculpt_snow_bough_lobe(c, 25, 43, 10, 6, needle_mat="green", sec_mat="foliage", snow_ratio=0.58, snow_left_shift=-2, lit_bias=0.08, seed=23)

    # Tier 3
    sculpt_snow_bough_lobe(c, 19, 31, 8, 5, needle_mat="green", sec_mat="foliage", snow_ratio=0.74, snow_left_shift=-2, lit_bias=0.22, seed=24)
    sculpt_snow_bough_lobe(c, 35, 33, 10, 5, needle_mat="foliage", sec_mat="green", snow_ratio=0.44, snow_left_shift=-2, lit_bias=-0.08, seed=25)
    sculpt_snow_bough_lobe(c, 27, 32, 9, 5, needle_mat="green", sec_mat="teal", snow_ratio=0.60, snow_left_shift=-2, lit_bias=0.10, seed=26)

    # Tier 2
    sculpt_snow_bough_lobe(c, 23, 21, 7, 5, needle_mat="green", sec_mat="foliage", snow_ratio=0.76, snow_left_shift=-1, lit_bias=0.24, seed=27)
    sculpt_snow_bough_lobe(c, 36, 23, 9, 5, needle_mat="foliage", sec_mat="green", snow_ratio=0.46, snow_left_shift=-2, lit_bias=-0.06, seed=28)

    # Tier 1 (wind-whipped bent spire streaming leeward to x=39!)
    sculpt_snow_bough_lobe(c, 28, 12, 7, 4, needle_mat="green", sec_mat="teal", snow_ratio=0.78, snow_left_shift=-1, lit_bias=0.24, seed=29)
    sculpt_snow_bough_lobe(c, 35, 14, 6, 4, needle_mat="foliage", sec_mat="green", snow_ratio=0.52, snow_left_shift=-1, lit_bias=0.04, seed=30)
    stamp_pad(c, 26, 5, 5, 3, "white", 6)
    stamp_pad(c, 30, 6, 5, 3, "coolwhite", 4)
    stamp_pad(c, 34, 8, 4, 2, "green", 3)

    cleanup_and_selout(c)
    c.foot_shadow(7, 61, 28, h=2, mat="ink", t=0)
    return c


def build_frozen_deadwood(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-tree-frozen-deadwood (48x64): Ice-glazed darkwood snag with bare branches & blue icicles."""
    c = MaterialCanvas(48, 64, ramps)

    # Frozen granite outcrop + snowbank around gnarled deadwood root claws
    stamp_pad(c, 27, 52, 10, 6, "stone", 3)
    stamp_pad(c, 28, 51, 7, 3, "stone", 5)
    draw_snowdrift_mound(c, 23, 57, 13, 4, seed=101)

    # Stark gnarled darkwood trunk, shattered lightning-split crown spire & root claws
    thick_limb(c, [(18, 52, 4), (12, 58, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(29, 51, 4), (36, 58, 4)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=1, shd_t=0)
    thick_limb(
        c,
        [(24, 57, 10), (23, 43, 8), (24, 28, 7), (22, 14, 5), (20, 6, 3)],
        "wood",
        "darkwood",
        "darkwood",
        lit_t=5,
        mid_t=3,
        shd_t=1,
    )
    # Secondary jagged split spire fork
    thick_limb(c, [(25, 25, 5), (28, 15, 4), (30, 9, 2)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=0)
    # Dark split hollow scar in mid-trunk
    c.R(23, 39, 3, 9, "ink", 0)
    c.VL(22, 40, 8, "cedar", 4)

    # Chunky 3-5px bare crooked deadwood limbs (zero 1px twigs!)
    thick_limb(c, [(22, 36, 5), (14, 31, 4), (7, 33, 3)], "wood", "darkwood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(13, 31, 3), (9, 25, 3)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(22, 22, 4), (14, 17, 4), (8, 18, 3)], "wood", "darkwood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)

    thick_limb(c, [(26, 34, 5), (35, 30, 4), (42, 32, 3)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=0, horiz=True)
    thick_limb(c, [(27, 20, 4), (35, 16, 4), (41, 18, 3)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=0, horiz=True)
    thick_limb(c, [(36, 16, 3), (39, 11, 2)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # Sunlit white/blue ice-glaze rime contoured organically onto upper surfaces of bare limbs!
    for x in range(7, 43):
        if 21 <= x <= 26:
            continue
        for y in range(9, 38):
            if not c.on(x, y) and c.on(x, y + 1):
                below = c.get(x, y + 1)
                if below and below[0] in ("wood", "darkwood", "cedar"):
                    hi = x < 24
                    c.P(x, y, "white" if hi else "coolwhite", 6 if (hi and x % 3 != 0) else 4)
                    c.P(x, y + 1, "coolwhite" if hi else "blue", 5 if hi else 4)
                    break
    stamp_pad(c, 19, 5, 3, 3, "white", 6)
    stamp_pad(c, 21, 24, 5, 3, "white", 6)
    c.HL(22, 26, 4, "blue", 4)

    # Crystalline blue & coolwhite hanging icicles dripping from bare limbs!
    for ix, iy, ih, br in (
        (8, 19, 6, True),
        (15, 19, 5, True),
        (8, 34, 7, True),
        (15, 33, 5, True),
        (34, 18, 6, False),
        (40, 19, 7, False),
        (35, 32, 6, False),
        (41, 33, 7, False),
    ):
        draw_icicle(c, ix, iy, ih, bright=br)

    cleanup_and_selout(c)
    c.foot_shadow(10, 61, 28, h=2, mat="ink", t=0)
    return c


def build_amber_larch(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-tree-amber-larch (48x64): Boreal larch with golden-amber needles capped by fresh white snow."""
    c = MaterialCanvas(48, 64, ramps)

    draw_snowdrift_mound(c, 24, 57, 13, 4, seed=201)
    # Fallen golden larch needle patches dusting the root snowdrift
    stamp_pad(c, 14, 57, 4, 2, "orange", 4)
    stamp_pad(c, 29, 58, 4, 2, "orange", 3)

    # Slender boreal larch trunk & root flare
    thick_limb(c, [(24, 38, 6), (24, 57, 8)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(22, 52, 3), (17, 57, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(26, 52, 3), (31, 57, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # 5 Conical Golden-Amber Larch Needle Whorls (orange + yellow) Capped by Fresh White Snow!
    # Tier 5 (lower wide amber boughs, y=42)
    sculpt_snow_bough_lobe(c, 14, 42, 9, 6, needle_mat="orange", sec_mat="yellow", snow_ratio=0.50, top_t=5, lit_bias=0.18, seed=211)
    sculpt_snow_bough_lobe(c, 34, 43, 9, 6, needle_mat="orange", sec_mat="brick", snow_ratio=0.42, top_t=4, lit_bias=-0.16, seed=212)
    sculpt_snow_bough_lobe(c, 24, 44, 10, 6, needle_mat="orange", sec_mat="yellow", snow_ratio=0.48, top_t=5, lit_bias=0.06, seed=213)

    # Tier 4 (y=33)
    sculpt_snow_bough_lobe(c, 16, 32, 9, 5, needle_mat="orange", sec_mat="yellow", snow_ratio=0.54, top_t=5, lit_bias=0.20, seed=214)
    sculpt_snow_bough_lobe(c, 32, 33, 9, 5, needle_mat="orange", sec_mat="yellow", snow_ratio=0.46, top_t=4, lit_bias=-0.12, seed=215)
    sculpt_snow_bough_lobe(c, 24, 34, 9, 5, needle_mat="orange", sec_mat="yellow", snow_ratio=0.52, top_t=5, lit_bias=0.08, seed=216)

    # Tier 3 (y=23)
    sculpt_snow_bough_lobe(c, 18, 23, 8, 5, needle_mat="orange", sec_mat="yellow", snow_ratio=0.58, top_t=5, lit_bias=0.22, seed=217)
    sculpt_snow_bough_lobe(c, 30, 24, 8, 5, needle_mat="orange", sec_mat="yellow", snow_ratio=0.50, top_t=4, lit_bias=-0.10, seed=218)
    sculpt_snow_bough_lobe(c, 24, 24, 8, 5, needle_mat="yellow", sec_mat="orange", snow_ratio=0.56, top_t=5, lit_bias=0.12, seed=219)

    # Tier 2 (y=14)
    sculpt_snow_bough_lobe(c, 21, 14, 7, 5, needle_mat="orange", sec_mat="yellow", snow_ratio=0.62, top_t=5, lit_bias=0.24, seed=220)
    sculpt_snow_bough_lobe(c, 28, 15, 7, 5, needle_mat="orange", sec_mat="yellow", snow_ratio=0.54, top_t=4, lit_bias=-0.08, seed=221)

    # Tier 1 (golden spire tip with fresh snow hood, y=3..11)
    sculpt_snow_bough_lobe(c, 24, 8, 6, 4, needle_mat="yellow", sec_mat="orange", snow_ratio=0.68, top_t=5, lit_bias=0.24, seed=222)
    stamp_pad(c, 22, 3, 3, 3, "white", 6)
    stamp_pad(c, 24, 4, 3, 3, "coolwhite", 4)

    cleanup_and_selout(c)
    c.foot_shadow(11, 61, 26, h=2, mat="ink", t=0)
    return c


def build_snow_sapling(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-tree-snow-sapling (32x48): Compact 3/4 baby taiga fir wearing a chunky white snow cap."""
    c = MaterialCanvas(32, 48, ramps)

    draw_snowdrift_mound(c, 16, 41, 10, 3, seed=301)
    thick_limb(c, [(16, 31, 4), (16, 41, 6)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)

    # Lower baby fir skirt (y=28..37)
    sculpt_snow_bough_lobe(c, 11, 31, 8, 5, needle_mat="foliage", sec_mat="green", snow_ratio=0.62, lit_bias=0.18, seed=311)
    sculpt_snow_bough_lobe(c, 21, 32, 8, 5, needle_mat="foliage", sec_mat="teal", snow_ratio=0.54, lit_bias=-0.14, seed=312)
    sculpt_snow_bough_lobe(c, 16, 33, 8, 5, needle_mat="foliage", sec_mat="green", snow_ratio=0.60, lit_bias=0.06, seed=313)

    # Mid baby fir whorl (y=19..28)
    sculpt_snow_bough_lobe(c, 13, 22, 7, 5, needle_mat="foliage", sec_mat="green", snow_ratio=0.70, lit_bias=0.20, seed=314)
    sculpt_snow_bough_lobe(c, 19, 23, 7, 5, needle_mat="foliage", sec_mat="teal", snow_ratio=0.62, lit_bias=-0.10, seed=315)

    # Plump oversized chunky snow cap on baby fir apex (y=5..19)
    sculpt_snow_bough_lobe(c, 16, 13, 7, 5, needle_mat="foliage", sec_mat="teal", snow_ratio=0.82, lit_bias=0.22, seed=316)
    stamp_pad(c, 13, 6, 4, 4, "white", 6)
    stamp_pad(c, 16, 7, 4, 4, "coolwhite", 4)
    c.R(14, 5, 3, 2, "white", 6)

    cleanup_and_selout(c)
    c.foot_shadow(6, 44, 20, h=2, mat="ink", t=0)
    return c


def build_frost_berry_bush(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-bush-frost-berry (32x32): 3/4 evergreen shrub half-blanketed in coolwhite snow with red berries."""
    c = MaterialCanvas(32, 32, ramps)

    # Small snow rim & woody shrub base stems
    draw_snowdrift_mound(c, 16, 26, 11, 3, seed=401)
    thick_limb(c, [(13, 22, 3), (11, 27, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(19, 22, 3), (21, 27, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # 4 Overlapping Evergreen Shrub Lobes Half-Blanketed in Coolwhite/White Snow (occupying all 4 16x16 cells!)
    sculpt_snow_bough_lobe(c, 10, 18, 8, 6, needle_mat="foliage", sec_mat="green", snow_ratio=0.58, lit_bias=0.18, seed=411)
    sculpt_snow_bough_lobe(c, 22, 19, 8, 6, needle_mat="foliage", sec_mat="teal", snow_ratio=0.50, lit_bias=-0.14, seed=412)
    sculpt_snow_bough_lobe(c, 16, 20, 9, 6, needle_mat="green", sec_mat="foliage", snow_ratio=0.46, lit_bias=0.06, seed=413)
    sculpt_snow_bough_lobe(c, 15, 11, 10, 6, needle_mat="foliage", sec_mat="green", snow_ratio=0.76, lit_bias=0.20, seed=414)

    # Bright crimson-red winter berry clusters peeking out beneath the snow blanket!
    for bx, by, wide, br in (
        (6, 18, False, True),
        (12, 15, True, True),
        (15, 21, True, True),
        (20, 16, False, True),
        (23, 20, False, False),
    ):
        draw_berry_cluster(c, bx, by, wide=wide, bright=br)

    cleanup_and_selout(c)
    c.foot_shadow(5, 29, 22, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "sn-w05-tree-windswept-fir": build_windswept_fir,
        "sn-w05-tree-frozen-deadwood": build_frozen_deadwood,
        "sn-w05-tree-amber-larch": build_amber_larch,
        "sn-w05-tree-snow-sapling": build_snow_sapling,
        "sn-w05-bush-frost-berry": build_frost_berry_bush,
    }
    for sprite_id in TARGETS:
        canvas = builders[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
