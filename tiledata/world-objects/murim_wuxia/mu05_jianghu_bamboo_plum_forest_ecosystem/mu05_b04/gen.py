#!/usr/bin/env python3
"""MU05 mu05_b04 generator — Murim Wuxia Understory Shoots, Shrubs, Tea & Ferns (5 items).

Items (5):
  1. mu-w05-bush-bamboo-shoots (32x32) — Cluster of chunky stepped brown-and-cream bamboo shoots in moss
  2. mu-w05-bush-peony-crimson (32x32) — Lush dark-green shrub studded with big crimson & pink peony blooms
  3. mu-w05-bush-wild-azalea   (32x32) — Mountain shrub covered in bright pink azalea flower clusters
  4. mu-w05-bush-tea-terrace   (48x32) — Low 3/4 sculpted terraced green tea bush hedge + sunlit lime top
  5. mu-w05-fern-mist-fronds   (32x32) — Radiating 3/4 emerald fern fronds with curled fiddlehead tips
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/murim-wuxia.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-6px chunky leaf, blossom, moss, or earth cluster (zero 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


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
    """Sculpt a stepped 3D Keyaki leaf-tuft or blossom lobe (never smooth ovals)."""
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

    n_tabs = max(6, (rx + ry) // 2 + 2)
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (h32(k, 3, seed) % 5 - 2) * 0.06
        tx = int(round(cx + math.cos(ang) * (rx - 0.4)))
        ty = int(round(cy + math.sin(ang) * (ry - 0.4)))
        tw, th = 3 + (h32(k, 4, seed) % 2), 2 + (h32(k, 5, seed) % 2)
        for dy in range(th):
            for dx in range(tw):
                if tw >= 4 and th >= 3 and dy in (0, th - 1) and dx in (0, tw - 1):
                    continue
                px, py = tx - tw // 2 + dx, ty - th // 2 + dy
                if 0 <= px < c.w and 0 <= py < c.h:
                    mask.add((px, py))

    canopy_mats = {"foliage", "green", "moss", "midori", "teal", "lawn", "pink", "red", "maple"}
    for (x, y) in mask:
        for ox, oy in ((0, 1), (1, 1), (-1, 1)):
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
        (-rx // 2, -ry // 2, 3, 2, top_t, main_mat),
        (-1, -ry + 1, 4, 2, top_t, acc),
        (1, 0, 3, 2, mid_t, sec_mat),
    ):
        rmax = c.ramp_len(fmat) - 1
        tone = max(1, min(rmax, ft))
        fx, fy = cx + ox, cy + oy
        for dy in range(fh):
            for dx in range(fw):
                if (fx + dx, fy + dy) in mask:
                    c.P(fx + dx, fy + dy, fmat, tone)


def cleanup_confetti_and_selout(c: MaterialCanvas, *, preserve_centers: bool = False) -> None:
    """Seal 1px pinholes, remove 1px noise, and apply Derek Yu v3.1 directional sel-out."""
    snap0 = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(1, c.h - 1):
        for x in range(1, c.w - 1):
            if snap0[y][x] is None:
                orth = [snap0[y + dy][x + dx] for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                valid = [nb for nb in orth if nb is not None]
                if len(valid) == 4:
                    best = max(set(valid), key=valid.count)
                    c.P(x, y, best[0], best[1])

    keep_mats = {"ink", "orange", "cream", "coolwhite"} if preserve_centers else {"ink"}
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in keep_mats:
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
    crown_mats = {"foliage", "green", "moss", "midori", "teal", "lawn", "pink", "red", "maple", "cream", "cha"}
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
                elif rt_e and not up_e and y > c.h * 0.35:
                    c.P(x, y, mat, min(tone, 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.68 and y < c.h * 0.50) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))


def soft_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int) -> None:
    """Paint a 2px grounded contact shadow with ink[0] core & ink[1] penumbra clusters (fl <= 0.05)."""
    for dy in range(2):
        inset = 1 if (dy == 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and c.m_grid[py][px] < 0:
                edge_wing = dx < 4 or dx >= w - 4
                band = ((dx // 4) + dy) % 2
                t = 1 if (dy == 1 and band == 1) or edge_wing else 0
                c.P(px, py, "ink", t)


def draw_conical_shoot(
    c: MaterialCanvas,
    cx: int,
    y_base: int,
    h: int,
    base_w: int,
    *,
    bright: bool = True,
) -> None:
    """Sculpt a chunky stepped 3/4 conical bamboo shoot (`죽순`) with overlapping brown husks & cream tip."""
    for dy in range(h):
        py = y_base - dy
        prog = dy / max(1.0, float(h - 1))
        w = max(2, int(round(base_w * (1.0 - 0.66 * (prog ** 1.15)))))
        xl = cx - w // 2
        for dx in range(w):
            px = xl + dx
            fx = dx / max(1, w - 1)
            if prog >= 0.78:
                # Pale ivory-cream inner bamboo shoot tip
                c.P(px, py, "cream", 6 if (dx == 0 and bright) else (5 if fx < 0.6 else 3))
            elif prog >= 0.62 and dx < max(1, w - 1):
                c.P(px, py, "aka", 7 if dx == 0 else 5)
            else:
                # Overlapping diagonal brown husk sheaths (stepped 2-3px bands)
                husk = ((dy + dx) // 2) % 3
                if fx <= 0.26:
                    c.P(px, py, "cha", 6 if (bright and husk != 2) else 5)
                elif fx <= 0.65:
                    c.P(px, py, "cha" if husk == 0 else "floorwood", 4 if bright else 3)
                else:
                    c.P(px, py, "soil", 2 if husk != 2 else 1)
    # Crisp young emerald basal sheath blades clasping bottom of shoot
    stamp_pad(c, cx - base_w // 2 - 1, y_base - 2, 3, 3, "green" if bright else "foliage", 4 if bright else 3)
    stamp_pad(c, cx + base_w // 2 - 1, y_base - 1, 3, 2, "foliage", 2)


def build_bush_bamboo_shoots(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-bush-bamboo-shoots (32x32): 3/4 cluster of chunky brown-and-cream bamboo shoots in moss."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Damp 3/4 Mossy Forest Earth Mound & Small Blue-Grey Stone (x=3..29, y=19..28)
    sculpt_tuft_lobe(c, 16, 23, 12, 5, main_mat="moss", sec_mat="foliage", accent_mat="green", top_t=5, mid_t=3, shd_t=1, seed=11)
    c.box3(21, 21, 7, 3, 4, "stone", tt=5, ft=3, seed=12)
    stamp_pad(c, 8, 24, 14, 4, "earth", 3)
    stamp_pad(c, 5, 22, 8, 4, "moss", 4)

    # 2. Four Staggered 3/4 Bamboo Shoots (back-right medium, back-left medium, hero center-left tall, front-right plump!)
    draw_conical_shoot(c, 21, 22, h=12, base_w=6, bright=False)
    draw_conical_shoot(c, 9, 23, h=11, base_w=6, bright=True)
    draw_conical_shoot(c, 15, 25, h=19, base_w=8, bright=True)   # Hero central shoot rising to y=7!
    draw_conical_shoot(c, 22, 26, h=9, base_w=6, bright=True)

    cleanup_confetti_and_selout(c, preserve_centers=True)
    soft_foot_shadow(c, 4, 28, 24)
    return c


def stamp_peony_bloom(c: MaterialCanvas, cx: int, cy: int, *, large: bool = True, bright: bool = True) -> None:
    """Paint a rich 3/4 multi-layered crimson-and-pink Wuxia peony flower (`모란꽃`) with gold heart."""
    if large:
        # Outer shaded crimson petals (6x4 stepped cushion)
        stamp_pad(c, cx - 3, cy - 1, 6, 4, "red", 3 if bright else 2)
        c.HL(cx - 2, cy + 2, 4, "maple", 1)
        # Upper sunlit ruffled pink-crimson crown petals
        stamp_pad(c, cx - 3, cy - 2, 5, 3, "red", 4 if bright else 3)
        stamp_pad(c, cx - 2, cy - 2, 4, 2, "pink", 5 if bright else 4)
        # Golden stamen heart (2x2)
        c.R(cx - 1, cy - 1, 2, 2, "orange", 5)
        c.P(cx, cy, "orange", 4)
    else:
        stamp_pad(c, cx - 2, cy - 1, 4, 3, "red", 4 if bright else 3)
        stamp_pad(c, cx - 2, cy - 1, 3, 2, "pink", 5 if bright else 4)
        c.R(cx - 1, cy, 2, 1, "orange", 5)


def build_bush_peony_crimson(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-bush-peony-crimson (32x32): Lush dark-green shrub studded with big crimson & pink peonies."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Multi-lobed Deep-Emerald Peony Leaf Shrub Volume (3/4 rounded-stepped dome, y=7..27)
    sculpt_tuft_lobe(c, 10, 19, 8, 6, main_mat="foliage", sec_mat="green", accent_mat="midori", top_t=5, mid_t=3, shd_t=1, seed=101)
    sculpt_tuft_lobe(c, 22, 20, 8, 6, main_mat="foliage", sec_mat="midori", accent_mat="green", top_t=4, mid_t=3, shd_t=0, seed=102)
    sculpt_tuft_lobe(c, 16, 21, 9, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=103)
    sculpt_tuft_lobe(c, 13, 13, 8, 5, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=104)
    sculpt_tuft_lobe(c, 20, 14, 8, 5, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=105)

    # 2. Five Opulent Ruffled Crimson-Pink Peony Blossoms across 3/4 Top & Front Planes
    stamp_peony_bloom(c, 14, 10, large=True, bright=True)
    stamp_peony_bloom(c, 22, 13, large=False, bright=True)
    stamp_peony_bloom(c, 9, 17, large=True, bright=True)
    stamp_peony_bloom(c, 18, 19, large=True, bright=False)
    stamp_peony_bloom(c, 24, 21, large=False, bright=False)

    cleanup_confetti_and_selout(c, preserve_centers=True)
    soft_foot_shadow(c, 5, 27, 22)
    return c


def build_bush_wild_azalea(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-bush-wild-azalea (32x32): Mountain shrub covered in bright pink azalea flower clusters."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Small Mountain Gorge Granite Rock anchoring front-right base + deep green leaf frame
    c.box3(20, 20, 8, 3, 4, "stone", tt=5, ft=3, seed=201)
    sculpt_tuft_lobe(c, 10, 20, 8, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=202)
    sculpt_tuft_lobe(c, 20, 19, 8, 5, main_mat="foliage", sec_mat="moss", accent_mat="green", top_t=4, mid_t=2, shd_t=1, seed=203)
    sculpt_tuft_lobe(c, 15, 14, 9, 6, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=4, shd_t=1, seed=204)

    # 2. Lavish Bright Pink & Rose-Magenta Wild Azalea Blossom Clusters blanketing 3/4 crown!
    sculpt_tuft_lobe(c, 10, 16, 6, 4, main_mat="pink", sec_mat="red", accent_mat="coolwhite", top_t=5, mid_t=4, shd_t=2, seed=211)
    sculpt_tuft_lobe(c, 21, 16, 6, 4, main_mat="pink", sec_mat="red", accent_mat="maple", top_t=5, mid_t=3, shd_t=1, seed=212)
    sculpt_tuft_lobe(c, 15, 10, 7, 5, main_mat="pink", sec_mat="cream", accent_mat="red", top_t=5, mid_t=4, shd_t=2, seed=213)
    sculpt_tuft_lobe(c, 15, 20, 6, 4, main_mat="pink", sec_mat="red", accent_mat="maple", top_t=5, mid_t=3, shd_t=1, seed=214)

    # Crisp emerald leaf peeks & sunlit pale-pink flower cluster crests
    stamp_pad(c, 5, 20, 4, 2, "green", 4)
    stamp_pad(c, 12, 23, 5, 2, "foliage", 3)
    stamp_pad(c, 12, 7, 4, 2, "cream", 6)
    stamp_pad(c, 7, 14, 3, 2, "cream", 6)

    cleanup_confetti_and_selout(c, preserve_centers=True)
    soft_foot_shadow(c, 5, 27, 23)
    return c


def build_bush_tea_terrace(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-bush-tea-terrace (48x32): Low 3/4 sculpted terraced green tea bush hedge + sunlit lime top."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Low Dry-Stone Mountain Terrace Curb along bottom front (x=4..44, y=23..28)
    for idx, sx in enumerate(range(5, 41, 7)):
        mat = "stone" if idx % 2 == 0 else "flagstone"
        c.box3(sx, 23, 7, 2, 3, mat, tt=4 if idx < 3 else 3, ft=2, seed=300 + idx)

    # 2. Upper Back 3/4 Sculpted Tea Hedge Row (elevated terrace tier, x=5..43, y=4..16)
    for cx, sd in ((12, 311), (24, 312), (36, 313)):
        sculpt_tuft_lobe(
            c, cx, 9, 9, 5,
            main_mat="foliage", sec_mat="green", accent_mat="lawn",
            top_t=6, mid_t=4, shd_t=1, seed=sd,
        )
    # Sunlit groomed lime-jade upper tea flush table (stepped 3/4 top plane!)
    for tx in range(8, 39, 5):
        stamp_pad(c, tx, 6, 5, 3, "green", 5 if tx < 30 else 4)
        c.HL(tx + 1, 6, 3, "lawn", 5)

    # Deep 2px terrace step crease between Upper Tea Row & Lower Tea Row
    c.R(6, 13, 36, 2, "foliage", 0)

    # 3. Lower Front 3/4 Sculpted Tea Hedge Row (stepped forward to y=13..25, x=3..45)
    for cx, sd in ((10, 321), (20, 322), (30, 323), (38, 324)):
        sculpt_tuft_lobe(
            c, cx, 18, 8, 5,
            main_mat="foliage", sec_mat="green", accent_mat="lawn",
            top_t=5, mid_t=4, shd_t=1, crease_t=0, seed=sd,
        )
    # Sunlit lime-green young tea flush shoots across lower terrace 3/4 top table (y=14..17)
    for tx in range(6, 40, 5):
        stamp_pad(c, tx, 14, 5, 3, "green", 5 if tx < 31 else 4)
        c.HL(tx + 1, 14, 3, "lawn", 5)
    # Shaded lower tea hedge skirt tucking over stone curb
    c.HL(6, 22, 36, "foliage", 1)

    cleanup_confetti_and_selout(c)
    soft_foot_shadow(c, 4, 28, 40)
    return c


def paint_arched_frond(
    c: MaterialCanvas,
    x0: int,
    y0: int,
    dx_step: float,
    dy_step: float,
    steps: int,
    *,
    mat_lit: str = "green",
    mat_shd: str = "foliage",
    fiddle_mat: str = "teal",
    bright: bool = True,
) -> None:
    """Paint a chunky 2-4px radiating 3/4 mountain fern frond with curled fiddlehead tip."""
    hi, mid, lo = (5, 4, 1) if bright else (4, 3, 1)
    tip_x, tip_y = x0, y0
    for s in range(steps):
        u = s / max(1.0, float(steps - 1))
        # Graceful 3/4 parabolic arch (rises then droops slightly at tip)
        droop = int(round((u * u) * 2.4))
        px = int(round(x0 + dx_step * s))
        py = int(round(y0 + dy_step * s + droop))
        tip_x, tip_y = px, py
        # Pinnae leaflets (chunky 3x2 / 2x2 stepped pairs)
        w = 2 if s >= steps - 2 else 3
        c.R(px, py, w, 2, mat_lit if s < steps - 1 else mat_shd, hi if u < 0.65 else mid)
        c.HL(px, py + 2, w, mat_shd, lo)
        if s % 2 == 1 and s < steps - 1:
            c.R(px, py - 1, 2, 1, mat_lit, hi)
    # Curled 2x2 spiral fiddlehead tip (`고사리 태엽 끝`)
    c.R(tip_x, tip_y - 1, 2, 2, fiddle_mat, 5 if bright else 4)


def build_fern_mist_fronds(ramps: PaletteRamps) -> MaterialCanvas:
    """mu-w05-fern-mist-fronds (32x32): Radiating 3/4 emerald fern fronds with curled fiddlehead tips."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Damp Mossy Stone & Earth Bed under Fern Rosette (x=5..27, y=18..27)
    c.box3(19, 20, 7, 3, 3, "stone", tt=5, ft=3, seed=401)
    sculpt_tuft_lobe(c, 15, 22, 9, 4, main_mat="moss", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=402)

    # 2. Back & Side Radiating Emerald + Mist-Celadon Fern Fronds
    paint_arched_frond(c, 15, 18, -1.2, -1.1, 8, mat_lit="green", mat_shd="foliage", fiddle_mat="green", bright=True)
    paint_arched_frond(c, 16, 18, 1.2, -1.1, 8, mat_lit="teal", mat_shd="foliage", fiddle_mat="teal", bright=False)
    paint_arched_frond(c, 15, 17, -0.3, -1.3, 8, mat_lit="green", mat_shd="foliage", fiddle_mat="teal", bright=True)
    paint_arched_frond(c, 16, 17, 0.5, -1.2, 7, mat_lit="teal", mat_shd="foliage", fiddle_mat="teal", bright=True)

    # 3. Front Spreading 3/4 Foreground Fronds + Central Coiled Fiddlehead Sprout Hub
    paint_arched_frond(c, 14, 20, -1.4, -0.2, 8, mat_lit="green", mat_shd="foliage", fiddle_mat="green", bright=True)
    paint_arched_frond(c, 17, 20, 1.3, -0.2, 8, mat_lit="foliage", mat_shd="midori", fiddle_mat="teal", bright=False)
    paint_arched_frond(c, 15, 21, -0.2, 0.5, 6, mat_lit="green", mat_shd="foliage", fiddle_mat="teal", bright=True)

    # Dark shaded rosette hub + 2 upright young coiled fiddlehead shoots in center
    c.R(14, 18, 4, 3, "foliage", 1)
    c.VL(15, 13, 5, "green", 4)
    c.R(14, 12, 2, 2, "teal", 5)

    cleanup_confetti_and_selout(c, preserve_centers=True)
    soft_foot_shadow(c, 5, 27, 22)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "mu-w05-bush-bamboo-shoots": build_bush_bamboo_shoots,
        "mu-w05-bush-peony-crimson": build_bush_peony_crimson,
        "mu-w05-bush-wild-azalea": build_bush_wild_azalea,
        "mu-w05-bush-tea-terrace": build_bush_tea_terrace,
        "mu-w05-fern-mist-fronds": build_fern_mist_fronds,
    }
    for sprite_id, fn in builders.items():
        canvas = fn(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
