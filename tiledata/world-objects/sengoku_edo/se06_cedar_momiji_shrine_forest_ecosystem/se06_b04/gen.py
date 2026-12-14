#!/usr/bin/env python3
"""se06_b04 generator: Sengoku/Edo Temple Shrubs, Sasa Bamboo & Mountain Ferns (5 sprites).

Sprites:
  - se-w06-bush-ajisai-hydrangea (32x32, 2x2 tiles)
  - se-w06-bush-satsuki-azalea   (32x32, 2x2 tiles)
  - se-w06-bush-sasa-bamboo      (48x32, 3x2 tiles)
  - se-w06-fern-yama-shida       (32x32, 2x2 tiles)
  - se-w06-bush-yamabuki-gold    (32x32, 2x2 tiles)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/sengoku-edo.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = (
    "se-w06-bush-ajisai-hydrangea",
    "se-w06-bush-satsuki-azalea",
    "se-w06-bush-sasa-bamboo",
    "se-w06-fern-yama-shida",
    "se-w06-bush-yamabuki-gold",
)


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky leaf or flower cluster (zero 1px speckle)."""
    w, h = max(2, int(w)), max(2, int(h))
    tc = max(0, min(c.ramp_len(mat) - 1, int(t)))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, tc)


def textured_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int, h: int = 2) -> None:
    """Grounded 2-tone ink contact shadow keeping flat_rect_ratio <= 0.03."""
    for dy in range(h):
        for dx in range(w):
            px, py = x + dx, y + dy
            if not (0 <= px < c.w and 0 <= py < c.h):
                continue
            if dy == 0 and dx in (0, w - 1):
                continue
            edge_or_band = dx < 2 or dx >= w - 2 or ((dx // 4 + dy) % 3 == 1)
            c.P(px, py, "ink", 1 if edge_or_band else 0)


def sculpt_shrub_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "foliage",
    sec_mat: str = "green",
    hi_mat: str = "midori",
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    clipped: bool = False,
    seed: int = 1,
) -> None:
    """Sculpt a 3/4 rounded or clipped temple shrub volume with stepped 2-4px leaf tufts."""
    mask: set[tuple[int, int]] = set()
    for row in range(-ry, ry + 1):
        ny = row / max(1.0, float(ry))
        if clipped and ny > 0.0:
            profile = math.sqrt(max(0.0, 1.0 - (ny * 0.72) ** 2))
        else:
            profile = math.sqrt(max(0.0, 1.0 - (ny * 0.94) ** 2))
        band = (row + ry) // 2
        jl = 0 if clipped else ((h32(band, 1, seed) % 3) - 1) * (1 if abs(ny) < 0.8 else 0)
        jr = 0 if clipped else ((h32(band, 2, seed) % 3) - 1) * (1 if abs(ny) < 0.8 else 0)
        span = int(round(rx * profile))
        if span < 2:
            continue
        for x in range(cx - span + jl, cx + span + jr + 1):
            if row == ry and ((x - cx + seed * 3) // 3) % 2 == 1:
                continue
            mask.add((x, cy + row))

    if not clipped:
        for ox, oy, tw, th in ((-rx, 0, 3, 2), (rx - 2, 1, 3, 2), (-rx // 2, -ry, 3, 2), (rx // 3, -ry + 1, 3, 2)):
            for dy in range(th):
                for dx in range(tw):
                    mask.add((cx + ox + dx, cy + oy + dy))

    for (x, y) in mask:
        for ox, oy in ((0, 1), (1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in ("foliage", "green", "teal", "midori", "moss"):
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 2, y // 2
        cj = ((h32(bx, by, seed + 17) % 3) - 1) * 0.16
        lit = -0.52 * nx - 0.80 * ny + cj
        use_sec = (h32(bx, by, seed + 31) % 3 == 0)
        mat = sec_mat if use_sec else main_mat
        rmax = (n_sec if use_sec else n_main) - 1
        if ny > 0.46 or lit < -0.40:
            t = min(rmax, shd_t)
        elif lit < -0.05:
            t = min(rmax, max(shd_t, mid_t - 1))
        elif lit < 0.34:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, max(mid_t, top_t - 1))
        c.P(x, y, mat, max(0, t))

    for ox, oy, fw, fh, ft, fmat in (
        (-rx // 2, -ry // 2, 3, 2, top_t, hi_mat),
        (-1, -ry + 1, 3, 2, top_t, main_mat),
        (1, 0, 3, 2, mid_t, sec_mat),
    ):
        rmax = c.ramp_len(fmat) - 1
        tone = max(1, min(rmax, ft))
        for dy in range(fh):
            for dx in range(fw):
                if (cx + ox + dx, cy + oy + dy) in mask:
                    c.P(cx + ox + dx, cy + oy + dy, fmat, tone)


def paint_hydrangea_dome(c: MaterialCanvas, cx: int, cy: int, *, lavender: bool = False, bright: bool = True) -> None:
    """Paint a plump 3D globular Ajisai hydrangea flower head (blue + icy coolwhite + lavender pink florets)."""
    main_m = "pink" if lavender else "blue"
    acc_m = "blue" if lavender else "pink"
    hi_t = 5 if bright else 4
    mid_t = 4 if bright else 3
    lo_t = 2 if bright else 1
    stamp_pad(c, cx - 3, cy - 2, 7, 5, main_m, mid_t)
    stamp_pad(c, cx - 3, cy - 2, 4, 3, "coolwhite" if bright else main_m, 5 if bright else hi_t)
    stamp_pad(c, cx - 1, cy - 2, 3, 2, main_m, hi_t)
    stamp_pad(c, cx, cy - 1, 3, 2, acc_m, mid_t)
    c.R(cx - 2, cy + 2, 5, 1, "blue", lo_t)
    c.R(cx + 2, cy, 2, 2, "blue", lo_t)


def paint_sasa_blade(
    c: MaterialCanvas,
    x0: int,
    y0: int,
    dx_dir: int,
    length: int,
    *,
    mat: str = "green",
    hi_rim: bool = True,
    tone: int = 4,
) -> None:
    """Paint a broad spear-shaped Kumazasa bamboo grass leaf blade (3px thick, pale margin)."""
    for s in range(length):
        px = x0 + dx_dir * s
        py = y0 - (s // 2) + (1 if s >= length - 2 else 0)
        c.R(px, py, 2, 2, mat, tone)
        c.P(px, py + 2, "foliage", max(0, tone - 2))
        if hi_rim and s < length - 1:
            c.P(px, py, "midori", min(7, tone + 2))


def paint_fern_frond(
    c: MaterialCanvas,
    bx: int,
    by: int,
    dx: int,
    dy_step: float,
    steps: int,
    *,
    mat: str = "green",
    top_t: int = 5,
    shd_t: int = 2,
) -> None:
    """Paint a lush arching 3/4 pinnate mountain fern frond with stepped 2-3px leaflets."""
    for s in range(steps):
        u = s / max(1.0, float(steps - 1))
        droop = int(round(1.6 * u * u))
        px = int(round(bx + dx * s * 0.85))
        py = int(round(by + dy_step * s + droop))
        w = 3 if s < steps - 1 else 2
        c.R(px - 1, py, w, 2, mat, top_t if s < steps - 1 else max(2, top_t - 1))
        c.R(px - 1, py + 2, max(2, w - 1), 1, "foliage", shd_t)
        if s % 2 == 1 and s < steps - 1:
            c.R(px - 1, py - 1, 2, 2, "midori" if top_t >= 5 else mat, min(c.ramp_len("midori") - 1, top_t))


def finalize_sprite(c: MaterialCanvas, shadow_y_start: int | None = None) -> None:
    """Eliminate 1px isolated speckles, then apply Derek Yu v3.1 45-deg top-left selective outline."""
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

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    canopy_mats = {"foliage", "teal", "midori", "green", "moss", "blue", "pink", "coolwhite", "yellow", "orange", "red"}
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
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 6 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))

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


def build_bush_ajisai_hydrangea(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-bush-ajisai-hydrangea (32x32): Rounded temple shrub with blue-and-lavender hydrangea clusters."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Mossy garden curb stone & dark woody hydrangea stems at base (y=22..27)
    stamp_pad(c, 4, 23, 8, 4, "stone", 3)
    stamp_pad(c, 5, 22, 6, 2, "moss", 4)
    stamp_pad(c, 11, 24, 16, 4, "moss", 2)
    c.R(13, 23, 6, 4, "darkwood", 1)
    c.R(14, 23, 2, 4, "wood", 3)

    # 2. Broadleaf Emerald Hydrangea Shrub Mound (occupies all 4 16x16 cells cleanly!)
    sculpt_shrub_lobe(c, 10, 18, 8, 6, main_mat="foliage", sec_mat="green", hi_mat="midori", top_t=5, mid_t=3, shd_t=0, seed=11)
    sculpt_shrub_lobe(c, 22, 19, 8, 6, main_mat="teal", sec_mat="foliage", hi_mat="green", top_t=4, mid_t=2, shd_t=0, seed=12)
    sculpt_shrub_lobe(c, 16, 12, 10, 6, main_mat="foliage", sec_mat="green", hi_mat="midori", top_t=6, mid_t=4, shd_t=1, seed=13)

    # Serrated broad hydrangea leaves peeking between flower domes
    for lx, ly, lmat, lt in ((4, 15, "green", 5), (14, 16, "green", 4), (24, 14, "foliage", 4), (11, 21, "foliage", 3)):
        stamp_pad(c, lx, ly, 4, 2, lmat, lt)

    # 3. 5 Plump Globular Blue & Lavender Ajisai Flower Heads
    paint_hydrangea_dome(c, 10, 9, lavender=False, bright=True)
    paint_hydrangea_dome(c, 20, 9, lavender=True, bright=True)
    paint_hydrangea_dome(c, 7, 17, lavender=True, bright=True)
    paint_hydrangea_dome(c, 16, 18, lavender=False, bright=True)
    paint_hydrangea_dome(c, 24, 17, lavender=False, bright=False)

    finalize_sprite(c, shadow_y_start=28)
    textured_foot_shadow(c, 4, 28, 24, h=2)
    return c


def build_bush_satsuki_azalea(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-bush-satsuki-azalea (32x32): Sculpted rounded karikomi azalea cushion dotted with vivid pink flowers."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. flanking mossy temple garden pebble & grounded skirt collar (y=21..27)
    stamp_pad(c, 22, 22, 7, 5, "stone", 3)
    stamp_pad(c, 23, 21, 5, 2, "stone", 5)
    stamp_pad(c, 5, 24, 9, 3, "moss", 3)
    stamp_pad(c, 13, 24, 10, 3, "moss", 2)
    stamp_pad(c, 8, 25, 6, 2, "foliage", 1)
    c.R(12, 24, 5, 3, "darkwood", 1)

    # 2. Clipped Rounded Karikomi Azalea Pillow Cushion (distinct 3/4 domed top + shaded front skirt)
    sculpt_shrub_lobe(c, 18, 17, 10, 7, main_mat="foliage", sec_mat="teal", hi_mat="green", top_t=5, mid_t=3, shd_t=0, clipped=True, seed=21)
    sculpt_shrub_lobe(c, 13, 15, 10, 7, main_mat="foliage", sec_mat="green", hi_mat="midori", top_t=6, mid_t=4, shd_t=1, clipped=True, seed=22)
    stamp_pad(c, 10, 11, 5, 2, "midori", 5)
    stamp_pad(c, 15, 17, 5, 2, "teal", 2)

    # 3. Vivid Pink Satsuki Azalea Trumpet Flower Clusters (2x2 / 3x2 / 4x2 stepped clusters, zero 1px dots!)
    azalea_blooms = [
        (7, 9, 4, 3, True),
        (14, 8, 4, 2, True),
        (20, 10, 4, 3, False),
        (5, 15, 4, 3, True),
        (11, 14, 4, 3, True),
        (17, 15, 4, 3, True),
        (23, 16, 4, 2, False),
        (9, 20, 3, 2, False),
        (16, 20, 4, 2, False),
    ]
    for bx, by, bw, bh, bright in azalea_blooms:
        stamp_pad(c, bx, by, bw, bh, "pink", 5 if bright else 4)
        c.R(bx, by, 2, max(1, bh - 1), "coolwhite" if bright else "pink", 5)
        c.R(bx + bw - 2, by + bh - 1, 2, 1, "red", 3 if bright else 2)

    finalize_sprite(c, shadow_y_start=28)
    textured_foot_shadow(c, 4, 28, 24, h=2)
    return c


def build_bush_sasa_bamboo(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-bush-sasa-bamboo (48x32): Dense 3/4 knee-high broad-leaf green bamboo grass thicket."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Mossy forest soil bank, garden stone & slender tan bamboo culm bases (x=3..44, y=20..27)
    stamp_pad(c, 5, 22, 14, 5, "moss", 3)
    stamp_pad(c, 18, 23, 15, 5, "foliage", 1)
    stamp_pad(c, 32, 22, 11, 5, "stone", 2)
    stamp_pad(c, 33, 21, 8, 2, "moss", 4)
    for sx in (9, 15, 21, 27, 33, 38):
        c.R(sx, 21, 2, 6, "straw" if sx < 26 else "wood", 4 if sx < 26 else 3)

    # 2. Dense Rear Sasa Thicket Mass (3 interlocking cushions spanning 48px width)
    sculpt_shrub_lobe(c, 13, 16, 10, 7, main_mat="foliage", sec_mat="green", hi_mat="midori", top_t=5, mid_t=3, shd_t=0, seed=31)
    sculpt_shrub_lobe(c, 35, 17, 10, 7, main_mat="teal", sec_mat="foliage", hi_mat="green", top_t=4, mid_t=2, shd_t=0, seed=32)
    sculpt_shrub_lobe(c, 24, 15, 11, 8, main_mat="foliage", sec_mat="green", hi_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=33)

    # 3. Crisp Overlapping Broad Spear-Shaped Kumazasa Bamboo Leaves with Pale Sunlit Margins!
    blades = [
        (10, 12, -1, 7, "green", True, 5),
        (16, 10, -1, 7, "green", True, 5),
        (22, 9, -1, 6, "green", True, 5),
        (24, 10, 1, 7, "green", True, 4),
        (31, 11, 1, 7, "foliage", True, 4),
        (37, 13, 1, 6, "foliage", False, 3),
        (11, 19, -1, 7, "green", True, 4),
        (18, 18, -1, 6, "foliage", True, 4),
        (21, 18, 1, 7, "green", True, 4),
        (29, 19, 1, 7, "foliage", False, 3),
        (35, 20, 1, 7, "teal", False, 3),
        (15, 23, -1, 6, "foliage", True, 3),
        (25, 23, 1, 6, "foliage", False, 2),
    ]
    for x0, y0, ddir, blen, bmat, brim, bt in blades:
        paint_sasa_blade(c, x0, y0, ddir, blen, mat=bmat, hi_rim=brim, tone=bt)

    finalize_sprite(c, shadow_y_start=28)
    textured_foot_shadow(c, 4, 28, 40, h=2)
    return c


def build_fern_yama_shida(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-fern-yama-shida (32x32): 3/4 lush layered emerald fern fronds on mossy earth."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Damp mossy forest earth hummock & dark root crown (x=4..27, y=19..27)
    sculpt_shrub_lobe(c, 16, 22, 11, 5, main_mat="moss", sec_mat="foliage", hi_mat="moss", top_t=4, mid_t=2, shd_t=0, seed=41)
    stamp_pad(c, 22, 22, 6, 4, "stone", 3)
    stamp_pad(c, 23, 21, 4, 2, "stone", 5)
    c.R(13, 17, 6, 6, "darkwood", 0)
    c.R(14, 18, 4, 4, "wood", 2)

    # 2. Rear & Upper Arching Pinnate Fern Fronds (45-deg top-left lit)
    paint_fern_frond(c, 14, 15, -1, -1.3, 7, mat="green", top_t=5, shd_t=2)
    paint_fern_frond(c, 17, 15, 1, -1.3, 7, mat="foliage", top_t=4, shd_t=1)
    paint_fern_frond(c, 15, 14, 0, -1.4, 7, mat="green", top_t=5, shd_t=2)

    # 3. Mid-Lateral Spreading Emerald Fronds (occupying full 32x32 2x2 grid cleanly)
    paint_fern_frond(c, 13, 17, -1, -0.5, 9, mat="green", top_t=5, shd_t=2)
    paint_fern_frond(c, 18, 17, 1, -0.5, 9, mat="foliage", top_t=4, shd_t=1)

    # 4. Foreground Drooping Fronds + 2 Tender Curled Fiddlehead (Zenmai) Spirals in Center!
    paint_fern_frond(c, 14, 19, -1, 0.55, 8, mat="foliage", top_t=4, shd_t=1)
    paint_fern_frond(c, 17, 19, 1, 0.55, 8, mat="teal", top_t=3, shd_t=0)
    paint_fern_frond(c, 15, 20, 0, 0.85, 6, mat="green", top_t=4, shd_t=1)

    # Curled bright-jade fiddlehead shoots rising from hub
    c.R(13, 12, 2, 5, "green", 5)
    c.R(12, 11, 3, 3, "midori", 6)
    c.R(17, 13, 2, 5, "green", 4)
    c.R(17, 12, 3, 3, "midori", 5)

    finalize_sprite(c, shadow_y_start=28)
    textured_foot_shadow(c, 4, 28, 24, h=2)
    return c


def build_bush_yamabuki_gold(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-bush-yamabuki-gold (32x32): Arching green shrub sprinkled with bright yellow 5-petal blooms."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Mossy garden soil mound & arching bright-green Yamabuki cane bases (y=21..27)
    stamp_pad(c, 5, 23, 10, 4, "moss", 4)
    stamp_pad(c, 14, 24, 12, 3, "moss", 2)
    stamp_pad(c, 8, 25, 6, 2, "foliage", 1)
    c.R(12, 21, 8, 5, "wood", 2)
    c.R(13, 20, 2, 6, "green", 4)
    c.R(17, 20, 2, 6, "foliage", 3)

    # 2. Fountain-Arching Bright-Green Yamabuki Shrub Sprays (distinct cascading side wings!)
    sculpt_shrub_lobe(c, 8, 17, 6, 6, main_mat="green", sec_mat="foliage", hi_mat="midori", top_t=5, mid_t=4, shd_t=1, seed=51)
    sculpt_shrub_lobe(c, 24, 18, 6, 6, main_mat="foliage", sec_mat="teal", hi_mat="green", top_t=4, mid_t=2, shd_t=0, seed=52)
    sculpt_shrub_lobe(c, 16, 15, 9, 8, main_mat="foliage", sec_mat="green", hi_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=53)
    sculpt_shrub_lobe(c, 13, 9, 7, 4, main_mat="green", sec_mat="midori", hi_mat="midori", top_t=6, mid_t=4, shd_t=2, seed=54)
    sculpt_shrub_lobe(c, 20, 10, 6, 4, main_mat="foliage", sec_mat="green", hi_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=55)

    # Arching cane leaf tips extending left & right
    stamp_pad(c, 2, 19, 4, 3, "green", 4)
    stamp_pad(c, 26, 20, 4, 3, "foliage", 2)

    # 3. 7 Crisp Golden-Yellow 5-Petal Yamabuki Blooms cascading along the arching canes
    yamabuki_blooms = [
        (9, 6, True),
        (17, 7, True),
        (4, 13, True),
        (12, 13, True),
        (21, 13, False),
        (8, 19, True),
        (18, 19, False),
    ]
    for bx, by, bright in yamabuki_blooms:
        # 5-petal stepped blossom cross/rosette (4x3 px, zero 1px isolated pixels!)
        c.R(bx + 1, by, 2, 3, "yellow", 5 if bright else 4)
        c.R(bx, by + 1, 4, 2, "yellow", 5 if bright else 4)
        c.R(bx + 2, by + 2, 2, 1, "orange", 4 if bright else 3)
        c.R(bx + 1, by + 1, 2, 1, "orange", 5 if bright else 4)  # warm golden-amber stamen heart

    finalize_sprite(c, shadow_y_start=28)
    textured_foot_shadow(c, 4, 28, 24, h=2)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    allowed = load_palette(PALETTE_PATH)
    builders = {
        "se-w06-bush-ajisai-hydrangea": build_bush_ajisai_hydrangea,
        "se-w06-bush-satsuki-azalea": build_bush_satsuki_azalea,
        "se-w06-bush-sasa-bamboo": build_bush_sasa_bamboo,
        "se-w06-fern-yama-shida": build_fern_yama_shida,
        "se-w06-bush-yamabuki-gold": build_bush_yamabuki_gold,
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
