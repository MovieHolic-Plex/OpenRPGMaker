#!/usr/bin/env python3
"""sn05_b04 generator: Snow North Tundra Shrubs, Frost Fern & Frozen Reeds (5 sprites).

Sprites:
  - sn-w05-bush-snow-holly (32x32)
  - sn-w05-bush-arctic-heather (32x32)
  - sn-w05-bush-silver-sage (32x32)
  - sn-w05-fern-frost-frond (32x32)
  - sn-w05-bush-frozen-reeds (32x32)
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
    "sn-w05-bush-snow-holly",
    "sn-w05-bush-arctic-heather",
    "sn-w05-bush-silver-sage",
    "sn-w05-fern-frost-frond",
    "sn-w05-bush-frozen-reeds",
)


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-4px cluster (zero 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def draw_snowdrift_mound(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, seed: int = 1) -> None:
    """Multi-lobed 3/4 snowdrift pillow with stepped 2x2 facets (fl <= 0.04 on 32x32)."""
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
        cj = ((h32(bx, by, seed + 19) % 3) - 1) * 0.16
        lit = -0.45 * nx - 0.75 * ny + cj
        dn_out = (x, y + 1) not in mask
        if dn_out and ny > 0.15:
            c.P(x, y, "coolwhite" if nx < 0.2 else "blue", 0 if nx > 0.25 else 1)
        elif lit > 0.32:
            c.P(x, y, "white", 6 if (bx + by) % 2 == 0 else 5)
        elif lit > 0.06:
            c.P(x, y, "coolwhite", 5 if bx % 2 == 0 else 4)
        elif lit > -0.22:
            c.P(x, y, "white", 4 if by % 2 == 0 else 3)
        else:
            c.P(x, y, "coolwhite", 2 if lit > -0.44 else 1)


def sculpt_shrub_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "foliage",
    sec_mat: str = "teal",
    snow_ratio: float = 0.0,
    spiky: bool = False,
    top_t: int = 4,
    lit_bias: float = 0.0,
    seed: int = 1,
) -> None:
    """Sculpt a compact 32x32-friendly shrub lobe with 2x2 stepped facets & optional snow pillow."""
    mask: set[tuple[int, int]] = set()
    for row in range(-ry + 1, ry + 1):
        ny = row / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.85))))
        if span < 2:
            continue
        band = (row + ry) // 2
        jl = (h32(band, 1, seed) % 3) - 1
        jr = (h32(band, 2, seed) % 3) - 1
        for x in range(cx - span + jl, cx + span + jr + 1):
            mask.add((x, cy + row))

    # Outer leaf tabs (pointed spiky holly blades when spiky=True, rounded 3x2 tufts otherwise)
    n_tabs = 8 if spiky else 6
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (0.2 if spiky else 0.0)
        tx = int(round(cx + math.cos(ang) * rx))
        ty = int(round(cy + math.sin(ang) * ry))
        if spiky:
            sx = 1 if math.cos(ang) >= 0 else -1
            sy = 1 if math.sin(ang) >= 0 else -1
            c.R(tx - 1, ty - 1, 2, 2, main_mat, 3)
            mask.update({(tx - 1, ty - 1), (tx, ty - 1), (tx - 1, ty), (tx, ty), (tx + sx, ty), (tx, ty + sy)})
        else:
            for dy in range(2):
                for dx in range(3):
                    mask.add((tx - 1 + dx, ty + dy))

    for (x, y) in mask:
        for ox, oy in ((0, 1), (1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in ("foliage", "teal", "green", "moss"):
                    c.P(qx, qy, g[0], 0)

    n_len = c.ramp_len(main_mat) - 1
    s_len = c.ramp_len(sec_mat) - 1
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 2, y // 2
        cj = ((h32(bx, by, seed + 17) % 3) - 1) * 0.18
        lit = -0.54 * nx - 0.72 * ny + lit_bias + cj
        use_sec = (h32(bx, by, seed + 29) % 3 == 0)
        mat = sec_mat if use_sec else main_mat
        rmax = s_len if use_sec else n_len
        if ny > 0.55 or lit < -0.42:
            t = 0 if (nx > 0.2 and ny > 0.4) else 1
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
    s_mask: set[tuple[int, int]] = set()
    for row in range(-s_ry, s_ry + 1):
        ny = row / max(1.0, float(s_ry))
        span = int(round(s_rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.82))))
        if span < 2:
            continue
        for x in range(cx - span, cx + span + 1):
            s_mask.add((x, s_cy + row))

    for (x, y) in sorted(s_mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(s_rx))
        ny = (y - s_cy) / max(1.0, float(s_ry + 1))
        bx, by = x // 2, y // 2
        cj = ((h32(bx, by, seed + 41) % 3) - 1) * 0.18
        lit = -0.52 * nx - 0.78 * ny + lit_bias + cj
        is_lip = (x, y + 1) not in s_mask
        if is_lip and ny > 0.12:
            c.P(x, y, "coolwhite", 1 if nx < 0.2 else 0)
        elif lit > 0.34:
            c.P(x, y, "white" if (bx + by) % 2 == 0 else "coolwhite", 6 if (bx + by) % 2 == 0 else 5)
        elif lit > 0.05:
            c.P(x, y, "coolwhite" if bx % 2 == 0 else "white", 4 if bx % 2 == 0 else 5)
        else:
            c.P(x, y, "coolwhite", 3 if lit > -0.24 else 2)


def winter_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int) -> None:
    """Paint a stepped two-tone winter contact shadow (zero long flat single-color bar)."""
    for dy in range(2):
        inset = 2 if dy == 1 else 0
        for dx in range(inset, w - inset):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                wing = dx < 5 or dx >= w - 5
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
    snow_mats = {"white", "coolwhite", "cream"}
    foliage_mats = {"foliage", "teal", "green", "moss", "yellow", "straw", "orange"}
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
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 5 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))


def build_snow_holly(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-bush-snow-holly (32x32): 3/4 dark-teal spiky holly bush with snow pillows & crimson berries."""
    c = MaterialCanvas(32, 32, ramps)

    draw_snowdrift_mound(c, 16, 26, 11, 3, seed=11)
    c.R(14, 23, 4, 4, "darkwood", 1)

    # Spiky serrated dark-teal & emerald holly lobes with two sculpted snow pillows
    sculpt_shrub_lobe(c, 10, 18, 7, 5, main_mat="foliage", sec_mat="teal", snow_ratio=0.58, spiky=True, top_t=4, lit_bias=0.16, seed=12)
    sculpt_shrub_lobe(c, 22, 19, 7, 5, main_mat="foliage", sec_mat="green", snow_ratio=0.52, spiky=True, top_t=3, lit_bias=-0.14, seed=13)
    sculpt_shrub_lobe(c, 16, 20, 8, 5, main_mat="teal", sec_mat="foliage", snow_ratio=0.0, spiky=True, top_t=4, lit_bias=0.04, seed=14)
    sculpt_shrub_lobe(c, 15, 11, 8, 5, main_mat="foliage", sec_mat="teal", snow_ratio=0.72, spiky=True, top_t=5, lit_bias=0.20, seed=15)

    # Extra crisp spiky holly leaf points around rim + crimson holly berry triads!
    for sx, sy, st in ((3, 17, 4), (4, 12, 5), (26, 14, 3), (27, 20, 2), (9, 23, 3), (21, 23, 1)):
        c.R(sx, sy, 3, 2, "teal" if st >= 4 else "foliage", st)
    for bx, by, hi in ((9, 17, True), (15, 14, True), (14, 20, True), (20, 16, True), (22, 21, False)):
        c.R(bx, by, 3, 2, "red", 5 if hi else 4)
        c.R(bx + 1, by + 1, 2, 2, "red", 2 if hi else 1)

    cleanup_and_selout(c)
    winter_foot_shadow(c, 5, 29, 22)
    return c


def build_arctic_heather(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-bush-arctic-heather (32x32): Low hardy tundra shrub with muted pink-violet blooms peeking through snow."""
    c = MaterialCanvas(32, 32, ramps)

    # Snowy tundra hummock & gnarled low woody heather stems
    draw_snowdrift_mound(c, 16, 24, 12, 4, seed=101)
    c.R(12, 22, 3, 4, "wood", 2)
    c.R(18, 22, 3, 4, "darkwood", 1)

    # Low spreading hardy tundra heather cushions
    sculpt_shrub_lobe(c, 9, 19, 6, 4, main_mat="moss", sec_mat="foliage", snow_ratio=0.52, top_t=4, lit_bias=0.16, seed=102)
    sculpt_shrub_lobe(c, 23, 20, 6, 4, main_mat="foliage", sec_mat="moss", snow_ratio=0.48, top_t=3, lit_bias=-0.14, seed=103)
    sculpt_shrub_lobe(c, 16, 15, 8, 5, main_mat="moss", sec_mat="foliage", snow_ratio=0.62, top_t=4, lit_bias=0.14, seed=104)
    sculpt_shrub_lobe(c, 16, 21, 8, 4, main_mat="moss", sec_mat="foliage", snow_ratio=0.0, top_t=3, lit_bias=0.04, seed=105)

    # Upright 2-3px muted pink-violet arctic heather flower spikes peeking through snow pockets!
    bloom_spikes = [
        (7, 15, True),
        (11, 12, True),
        (14, 17, True),
        (18, 12, True),
        (19, 18, False),
        (23, 16, False),
        (11, 21, True),
    ]
    for px, py, hi in bloom_spikes:
        c.R(px, py, 2, 3, "pink", 5 if hi else 4)
        c.R(px + 1, py + 1, 2, 3, "pink", 3 if hi else 2)
        c.R(px + 1, py + 3, 2, 1, "navy", 3 if hi else 2)

    # Crisp fresh snow tufts tucked around bloom bases
    stamp_pad(c, 13, 10, 4, 2, "white", 6)
    stamp_pad(c, 6, 20, 4, 2, "coolwhite", 4)
    stamp_pad(c, 22, 21, 4, 2, "coolwhite", 3)

    cleanup_and_selout(c)
    winter_foot_shadow(c, 4, 28, 24)
    return c


def build_silver_sage(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-bush-silver-sage (32x32): 3/4 frosted pale-mint and coolwhite bushy tundra scrub."""
    c = MaterialCanvas(32, 32, ramps)

    draw_snowdrift_mound(c, 16, 26, 11, 3, seed=201)
    c.R(11, 22, 3, 5, "wood", 3)
    c.R(14, 23, 4, 4, "darkwood", 1)
    c.R(19, 22, 3, 5, "wood", 2)

    sculpt_shrub_lobe(c, 9, 18, 6, 5, main_mat="moss", sec_mat="teal", snow_ratio=0.55, top_t=5, lit_bias=0.18, seed=202)
    sculpt_shrub_lobe(c, 23, 19, 6, 5, main_mat="moss", sec_mat="teal", snow_ratio=0.45, top_t=4, lit_bias=-0.14, seed=203)
    sculpt_shrub_lobe(c, 13, 12, 6, 5, main_mat="moss", sec_mat="teal", snow_ratio=0.62, top_t=5, lit_bias=0.22, seed=204)
    sculpt_shrub_lobe(c, 19, 13, 6, 5, main_mat="teal", sec_mat="moss", snow_ratio=0.52, top_t=4, lit_bias=-0.04, seed=205)
    sculpt_shrub_lobe(c, 16, 19, 7, 5, main_mat="moss", sec_mat="teal", snow_ratio=0.42, top_t=5, lit_bias=0.08, seed=206)

    c.R(13, 19, 3, 3, "foliage", 0)
    c.R(18, 20, 3, 3, "moss", 0)
    for fx, fy, mat_f, tf in (
        (6, 14, "moss", 5),
        (11, 7, "white", 6),
        (14, 8, "moss", 5),
        (18, 9, "coolwhite", 5),
        (22, 14, "moss", 4),
    ):
        stamp_pad(c, fx, fy, 3, 2, mat_f, tf)

    cleanup_and_selout(c)
    winter_foot_shadow(c, 5, 29, 22)
    return c


def build_frost_frond_fern(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-fern-frost-frond (32x32): Lush 3/4 broad teal fern fronds rimmed with crisp white frost."""
    c = MaterialCanvas(32, 32, ramps)

    # Snowy forest-floor mound + deep shaded fern crown core
    draw_snowdrift_mound(c, 16, 25, 11, 3, seed=301)
    c.R(11, 16, 10, 8, "foliage", 0)
    c.R(12, 15, 8, 7, "foliage", 1)

    # 7 Broad 4-5px Arching Serrated 3/4 Teal Fern Fronds with Crisp White Frost Rims
    fronds = [
        ([(15, 17), (10, 13), (6, 10), (3, 12)], True, "teal", 5, 1),
        ([(17, 17), (22, 13), (26, 10), (29, 12)], False, "teal", 4, 1),
        ([(15, 16), (13, 10), (11, 5)], True, "teal", 5, 2),
        ([(17, 16), (20, 10), (22, 6)], False, "foliage", 4, 1),
        ([(14, 19), (9, 19), (5, 21), (3, 23)], True, "teal", 5, 1),
        ([(18, 19), (23, 19), (27, 21), (29, 23)], False, "foliage", 4, 0),
        ([(16, 20), (15, 24), (14, 27)], True, "teal", 4, 1),
    ]
    for pts, frost_hi, m_main, lt, st in fronds:
        for idx in range(len(pts) - 1):
            x0, y0 = pts[idx]
            x1, y1 = pts[idx + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for k in range(steps + 1):
                u = k / steps
                px = int(round(x0 + (x1 - x0) * u))
                py = int(round(y0 + (y1 - y0) * u))
                # Full 4px broad fern blade body + serrated pinnule pairs + sunlit frost edge
                c.R(px - 1, py, 3, 2, m_main, lt if k % 3 != 2 else max(2, lt - 1))
                c.R(px - 1, py + 2, 3, 1, "foliage", st)
                if k % 2 == 0:
                    c.R(px - 1, py - 1, 2, 1, "white" if frost_hi else "coolwhite", 6 if frost_hi else 4)
                    c.P(px + 1, py - 1, "coolwhite" if frost_hi else "teal", 5 if frost_hi else 4)

    # Frosted curled central fiddlehead heart
    c.R(14, 16, 4, 4, "foliage", 1)
    c.R(13, 15, 3, 2, "white", 6)
    c.R(16, 16, 3, 2, "teal", 5)

    cleanup_and_selout(c)
    winter_foot_shadow(c, 5, 29, 22)
    return c


def build_frozen_reeds(ramps: PaletteRamps) -> MaterialCanvas:
    """sn-w05-bush-frozen-reeds (32x32): Fanning 3/4 golden-straw winter reeds coated in blue-white rime ice."""
    c = MaterialCanvas(32, 32, ramps)

    # Frozen riverbank ice-and-snow hummock (stepped 3px glacial ice facets so fl <= 0.03!)
    draw_snowdrift_mound(c, 16, 25, 12, 3, seed=401)
    for ix, mat_i, ti in ((5, "blue", 4), (8, "teal", 4), (11, "blue", 5), (14, "blue", 3), (18, "teal", 3), (21, "blue", 2)):
        c.R(ix, 26, 3, 2, mat_i, ti)

    # Dense golden-straw basal reed tussock + arching frozen blades
    for bx0, by0, bx1, by1, hi in (
        (12, 25, 4, 19, True),
        (13, 25, 5, 23, True),
        (19, 25, 28, 19, False),
        (19, 25, 27, 23, False),
    ):
        c.line(bx0, by0, bx1, by1, "yellow" if hi else "orange", 4 if hi else 3)
        c.line(bx0, by0 + 1, bx1, by1 + 1, "orange", 2 if hi else 1)

    # 6 Organically Fanning Golden-Straw Winter Reed Stalks & Plumes Coated in Blue-White Rime Ice!
    # (x_base, x_top, y_top, y_bot, bright)
    stalks = [
        (11, 6, 9, 25, True),
        (13, 10, 5, 25, True),
        (16, 15, 4, 26, True),
        (17, 19, 11, 25, True),
        (19, 22, 6, 25, False),
        (21, 26, 10, 25, False),
    ]
    for xb, xt, y_top, y_bot, hi in stalks:
        for y in range(y_top + 4, y_bot + 1):
            u = (y - y_top) / max(1, y_bot - y_top)
            px = int(round(xt + (xb - xt) * u))
            if (y // 2) % 2 == 0:
                c.P(px - 1, y, "white" if hi else "coolwhite", 6 if hi else 4)
            else:
                c.P(px - 1, y, "blue", 4 if hi else 3)
            c.P(px, y, "yellow" if (y // 2) % 2 == 0 else "straw", 4 if hi else 3)
            c.P(px + 1, y, "orange" if y > y_top + 9 else "yellow", 2 if hi else 1)

        # Fluffy golden-straw & dark cattail seed plume at top + rime frost cap!
        c.R(xt - 1, y_top + 1, 3, 5, "yellow" if hi else "orange", 4 if hi else 3)
        c.R(xt, y_top + 2, 2, 4, "wood", 3 if hi else 1)
        c.R(xt - 1, y_top, 2, 3, "white" if hi else "coolwhite", 6 if hi else 5)
        c.P(xt + 1, y_top + 1, "blue", 4)

    cleanup_and_selout(c)
    winter_foot_shadow(c, 5, 29, 22)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "sn-w05-bush-snow-holly": build_snow_holly,
        "sn-w05-bush-arctic-heather": build_arctic_heather,
        "sn-w05-bush-silver-sage": build_silver_sage,
        "sn-w05-fern-frost-frond": build_frost_frond_fern,
        "sn-w05-bush-frozen-reeds": build_frozen_reeds,
    }
    for sprite_id in TARGETS:
        canvas = builders[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
