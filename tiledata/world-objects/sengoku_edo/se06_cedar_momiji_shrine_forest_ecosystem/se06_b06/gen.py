#!/usr/bin/env python3
"""SE06 se06_b06 generator — Sengoku Edo Cedar, Momiji & Shrine Forest Ecosystem (5 sprites).

Items:
  1. se-w06-water-mountain-cascade  (64x48, 4x3, B): 3/4 rocky gorge basin with frothy azure waterfall trickle & floating red maple leaves.
  2. se-w06-ruin-moss-toro-lantern  (32x48, 2x3, B): 3/4 mossy stone Kasuga shrine lantern glowing with warm flickering orange candle flame.
  3. se-w06-ruin-kitsune-hokora     (48x48, 3x3, B): 3/4 miniature wooden/stone wayside shrine flanked by small white fox figure & red bib.
  4. se-w06-ruin-jizo-moss-statue   (32x32, 2x2, B): 3/4 small weathered round stone roadside guardian with red cloth bib & mossy cap.
  5. se-w06-fungi-tsukiyo-glow      (32x32, 2x2, A): 3/4 glowing cyan-teal bioluminescent shelf mushrooms on a mossy stump.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/sengoku-edo.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px cluster pad (zero 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def rock_block_34(
    c: MaterialCanvas,
    top_pts: list[tuple[float, float]],
    front_h: int,
    *,
    top_mat: str = "stone",
    front_mat: str = "ibushi",
    top_t: int = 4,
    front_t: int = 2,
    seed: int = 1,
) -> None:
    """Sculpt a chiseled 3/4 stone block with clear horizontal top plateau, sunlit bevel, and textured cliff face."""
    xs = [int(round(p[0])) for p in top_pts]
    x_min, x_max = min(xs), max(xs)
    w_span = max(1, x_max - x_min)

    tmp = MaterialCanvas(c.w, c.h, {"m": [(40, 40, 50), (90, 90, 100)]})
    tmp.poly(top_pts, lambda _x, _y: ("m", 1))
    mask: set[tuple[int, int]] = set()
    col_top: dict[int, int] = {}
    col_bot: dict[int, int] = {}
    for y in range(c.h):
        for x in range(c.w):
            if tmp.on(x, y):
                mask.add((x, y))
                col_top[x] = min(y, col_top.get(x, y))
                col_bot[x] = max(y, col_bot.get(x, y))

    nf = c.ramp_len(front_mat) - 1
    for x, yb in sorted(col_bot.items()):
        nx = (x - x_min) / float(w_span)
        rag = ((x // 3 + seed) % 3) - 1
        fh = max(2, front_h + rag - (1 if nx > 0.80 else 0))
        base_ft = front_t + (1 if nx < 0.30 else 0 if nx < 0.68 else -1)
        for dy in range(1, fh + 1):
            py = yb + dy
            strata = (h32((x + seed) // 3, py // 2, seed + 17) % 3) - 1
            if dy == 1:
                t = max(1, base_ft - 1)
            elif dy == fh:
                t = max(0, base_ft - 2 if nx > 0.5 else base_ft - 1)
            else:
                t = base_ft + (1 if strata == 1 and nx < 0.65 else -1 if strata == -1 else 0)
            c.P(x, py, front_mat, max(0, min(nf, t)))

    nt = c.ramp_len(top_mat) - 1
    for x, y in mask:
        nx = (x - x_min) / float(w_span)
        if y == col_bot[x] and nx < 0.82:
            t = min(nt, top_t + 1)
        elif y == col_top[x] and nx > 0.40:
            t = max(1, top_t - 1)
        else:
            _, ct = tex_cluster(x, y, top_mat, top_t, s=seed + 23, scale=2, amt=0.42)
            t = ct - (1 if nx > 0.72 else 0) + (1 if nx < 0.24 and y < col_bot[x] else 0)
        c.P(x, y, top_mat, max(1, min(nt, t)))


def moss_cushion(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "moss",
    sec_mat: str = "foliage",
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Sculpt a velvety 3/4 moss cushion dome out of stepped 2-4px clusters."""
    mask: set[tuple[int, int]] = set()
    for dy in range(-ry, ry + 1):
        ny = dy / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.85))))
        if span < 1:
            continue
        jl = h32(dy + ry, 1, seed) % 2
        jr = h32(dy + ry, 2, seed) % 2
        for x in range(cx - span + jl, cx + span - jr + 1):
            mask.add((x, cy + dy))
    for ox in range(-rx + 1, rx - 1, 3):
        for dx in range(2):
            mask.add((cx + ox + dx, cy + ry))

    nm, ns = c.ramp_len(main_mat) - 1, c.ramp_len(sec_mat) - 1
    for x, y in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = (x + seed) // 2, (y + seed) // 2
        use_sec = h32(bx, by, seed + 19) % 3 == 0
        mat = sec_mat if use_sec else main_mat
        rmax = ns if use_sec else nm
        lit = -0.55 * nx - 0.78 * ny + ((h32(bx, by, seed + 7) % 3) - 1) * 0.16
        if (x, y + 1) not in mask and ny > 0.25:
            t = min(rmax, shd_t)
        elif lit > 0.36:
            t = min(rmax, top_t)
        elif lit > 0.04:
            t = min(rmax, max(shd_t + 1, top_t - 1))
        elif lit > -0.32:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, shd_t)
        c.P(x, y, mat, max(0, t))


def polish_clusters_and_selout(c: MaterialCanvas, *, preserve_mats: set[str] | None = None) -> None:
    """Absorb isolated 1px speckles into >=2px clusters and apply directional top-left sel-out."""
    keep = preserve_mats or set()
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in ("ink", *keep):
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
    ys = [y for y in range(c.h) for x in range(c.w) if snap[y][x] is not None]
    if not ys:
        return
    y_mid = (min(ys) + max(ys)) * 0.50
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] in ("ink", *keep):
                continue
            mat, tone = cell
            up = y == 0 or snap[y - 1][x] is None
            dn = y == c.h - 1 or snap[y + 1][x] is None
            lf = x == 0 or snap[y][x - 1] is None
            rt = x == c.w - 1 or snap[y][x + 1] is None
            if not (up or dn or lf or rt):
                continue
            rmax = c.ramp_len(mat) - 1
            if dn and not up:
                c.P(x, y, mat, min(tone, 0 if y >= max(ys) - 3 else 1))
            elif rt and not up and y > y_mid:
                c.P(x, y, mat, min(tone, 1))
            elif (up or lf) and y < y_mid and x < c.w * 0.68:
                c.P(x, y, mat, max(tone, min(rmax - 1, 3)))


def build_water_mountain_cascade(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-water-mountain-cascade (64x48): 3/4 rocky gorge basin with frothy azure waterfall & red maple leaves."""
    c = MaterialCanvas(64, 48, ramps)

    # 1. Rear gorge headwall boulders flanking the upper waterfall chute (clear 3/4 rock shelves!)
    rock_block_34(
        c,
        [(6, 7), (17, 4), (26, 6), (25, 13), (14, 15), (5, 12)],
        13,
        top_mat="stone",
        front_mat="ibushi",
        top_t=5,
        front_t=3,
        seed=11,
    )
    rock_block_34(
        c,
        [(35, 6), (48, 5), (58, 9), (56, 15), (42, 16), (35, 12)],
        14,
        top_mat="ibushi",
        front_mat="kawara",
        top_t=4,
        front_t=2,
        seed=22,
    )
    # Recessed wet dark gorge chute behind waterfall (x=22..38, y=7..24)
    c.poly([(22, 6), (38, 6), (39, 24), (21, 24)], lambda x, y: ("kawara", 1 if (x // 2 + y // 2) % 2 == 0 else 2))
    # Upper feeder rock basin lip (3/4 horizontal water entry!)
    c.poly([(23, 5), (36, 5), (37, 9), (22, 9)], lambda x, _y: ("blue", 4 if x < 31 else 3))
    c.HL(24, 9, 12, "glass", 6)

    # 2. Lateral gorge bank boulders (left & right walls cradling the pool)
    rock_block_34(
        c,
        [(2, 18), (13, 16), (16, 23), (11, 28), (2, 25)],
        12,
        top_mat="stone",
        front_mat="ibushi",
        top_t=5,
        front_t=3,
        seed=33,
    )
    rock_block_34(
        c,
        [(47, 17), (59, 18), (61, 25), (55, 29), (46, 25)],
        12,
        top_mat="flagstone",
        front_mat="kawara",
        top_t=4,
        front_t=2,
        seed=44,
    )

    # 3. Wide horizontal 3/4 azure gorge pool (`blue` ramp 1..5 + `teal` & `glass` shimmers!)
    pool_pts = [(11, 22), (31, 20), (50, 22), (53, 30), (46, 37), (31, 38), (15, 36), (9, 29)]
    c.poly(
        pool_pts,
        lambda x, y: (
            "blue",
            1 if y < 23 else (2 if x > 45 else (4 if (x // 3 + y // 2) % 3 == 0 else 3)),
        ),
    )
    # Bright central turquoise-azure plunge zone & concentric horizontal 3/4 ripple arcs
    c.poly([(20, 24), (39, 24), (42, 29), (35, 33), (22, 33), (18, 28)], lambda x, y: ("blue", 5 if (x // 2 + y) % 2 == 0 else 4))
    c.R(23, 25, 14, 3, "teal", 4)
    c.HL(18, 28, 8, "blue", 5)
    c.HL(34, 30, 9, "blue", 5)
    c.HL(24, 32, 11, "glass", 5)

    # 4. Frothy vertical azure waterfall cascade (`blue` columns y=9..26, 17px tall for vertical scroll!)
    for x in range(25, 36):
        is_rib = x in (26, 27, 30, 31, 34)
        for y in range(9, 26):
            band = (y + (0 if is_rib else 2)) // 3
            if is_rib:
                c.P(x, y, "blue" if band % 3 != 0 else "glass", 5 if band % 2 == 0 else 4)
            else:
                c.P(x, y, "blue", 3 if band % 2 == 0 else 2)
    # Frothy white/glass splash plume at plunge base (y=23..27)
    stamp_pad(c, 23, 23, 14, 4, "glass", 5)
    stamp_pad(c, 25, 24, 10, 3, "coolwhite", 5)
    c.HL(26, 25, 7, "white", 6)

    # 5. Floating scarlet & vermilion momiji maple leaves drifting on the blue pool
    for lx, ly, mat_hi in ((15, 27, "red"), (39, 26, "maple"), (28, 33, "orange"), (43, 31, "red")):
        stamp_pad(c, lx, ly, 4, 2, mat_hi, 4)
        c.HL(lx, ly, 2, "orange" if mat_hi != "orange" else "yellow", 5)

    # 6. Foreground low 3/4 rim stones retaining the gorge pool (staggered Y-depth, clear spill gap!)
    rock_block_34(
        c,
        [(5, 30), (17, 32), (20, 36), (15, 39), (4, 36)],
        6,
        top_mat="stone",
        front_mat="ibushi",
        top_t=5,
        front_t=3,
        seed=55,
    )
    rock_block_34(
        c,
        [(20, 35), (37, 36), (39, 39), (34, 41), (19, 40)],
        4,
        top_mat="stone",
        front_mat="ibushi",
        top_t=5,
        front_t=2,
        seed=66,
    )
    rock_block_34(
        c,
        [(40, 32), (55, 31), (59, 35), (53, 39), (39, 38)],
        6,
        top_mat="flagstone",
        front_mat="kawara",
        top_t=4,
        front_t=2,
        seed=77,
    )

    # 7. Velvety moss cushions, fern fronds & fallen rock-ledge maple leaves
    for mx, my, rx, ry, sd in ((13, 8, 6, 3, 1), (46, 8, 6, 3, 2), (7, 20, 5, 3, 3), (54, 20, 5, 3, 4), (11, 33, 5, 2, 5), (48, 34, 5, 2, 6)):
        moss_cushion(c, mx, my, rx, ry, top_t=5 if mx < 36 else 4, seed=sd)
    stamp_pad(c, 16, 11, 4, 2, "maple", 4)
    stamp_pad(c, 43, 12, 4, 2, "red", 4)

    polish_clusters_and_selout(c, preserve_mats={"blue", "glass", "white", "coolwhite"})
    c.foot_shadow(5, 43, 53, h=2, mat="ink", t=0)
    return c


def build_ruin_moss_toro_lantern(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-ruin-moss-toro-lantern (32x48): 3/4 mossy stone Kasuga shrine lantern with glowing orange flame."""
    c = MaterialCanvas(32, 48, ramps)

    # 1. Wide hexagonal 3/4 stone foundation plinth (*kiso*, x=6..25, y=34..43) + lotus collar (*kaeribana*)
    rock_block_34(
        c,
        [(8, 35), (16, 33), (24, 35), (25, 38), (16, 40), (7, 38)],
        5,
        top_mat="stone",
        front_mat="ibushi",
        top_t=4,
        front_t=2,
        seed=201,
    )
    c.box3(10, 31, 12, 3, 3, "stone", tt=5, ft=3, seed=202)

    # 2. Cylindrical granite shaft (*sao*, cx=16, y=21..32) with carved central belt (*fushi*)
    c.cyl3(16, 22, 3, 1, 9, "stone", top_t=4, seed=203)
    c.R(12, 26, 9, 2, "stone", 4)
    c.HL(12, 26, 6, "stone", 5)
    c.P(19, 27, "ibushi", 1)

    # 3. Carved 3/4 middle platform (*chudai*, x=8..23, y=17..22) catching warm downward lantern glow
    c.box3(9, 18, 15, 3, 3, "stone", tt=5, ft=2, seed=204)
    c.HL(11, 18, 10, "cha", 6)  # warm candle-lit stone sill reflection

    # 4. Hexagonal lattice fire-box (*hibukuro*, x=10..21, y=11..18) with glowing orange-yellow candle flame!
    c.R(11, 12, 11, 7, "ibushi", 2)
    # Stone corner pillars of fire-box (left lit, right shaded)
    c.VL(11, 12, 7, "stone", 4)
    c.VL(12, 12, 7, "stone", 3)
    c.VL(20, 12, 7, "ibushi", 1)
    c.VL(21, 12, 7, "kawara", 0)
    # Glowing interior window opening (x=13..19, y=12..18) — bright `orange` & `yellow` animation hooks!
    c.R(13, 12, 7, 6, "orange", 3)
    c.R(14, 13, 5, 5, "orange", 4)
    c.R(15, 13, 3, 4, "orange", 5)
    c.R(15, 14, 3, 3, "yellow", 5)
    c.R(15, 15, 2, 2, "white", 6)
    c.HL(13, 12, 7, "orange", 2)  # eave shadow across top of window

    # 5. Broad 3/4 hexagonal curved stone umbrella roof (*kasa*, x=4..27, y=4..13 — clear 45% horizontal roof plane!)
    roof_rows = [
        (5, 13, 19, 5, 4),
        (6, 11, 21, 5, 3),
        (7, 9, 23, 5, 3),
        (8, 7, 25, 5, 3),
        (9, 5, 27, 6, 3),
        (10, 4, 28, 6, 2),
        (11, 4, 28, 3, 1),
    ]
    for ry, x0, x1, lt, rt_t in roof_rows:
        for x in range(x0, x1 + 1):
            if ry == 11:
                c.P(x, ry, "ibushi", 1 if x > 16 else 2)
            elif x < 16:
                _, ct = tex_cluster(x, ry, "stone", lt, s=211, scale=2, amt=0.35)
                c.P(x, ry, "stone", ct)
            elif x == 16:
                c.P(x, ry, "stone", 6)  # crisp front hip ridge highlight
            else:
                _, ct = tex_cluster(x, ry, "ibushi", rt_t, s=212, scale=2, amt=0.35)
                c.P(x, ry, "ibushi", ct)
    # Upturned Kasuga *warabite* scroll eave tips at left & right corners
    c.R(4, 9, 2, 2, "stone", 6)
    c.R(27, 9, 2, 2, "ibushi", 4)

    # Sacred lotus-jewel finial (*hoju*, x=14..18, y=1..5)
    c.R(14, 3, 5, 2, "stone", 4)
    c.R(15, 1, 3, 3, "stone", 5)
    c.P(15, 1, "stone", 6)
    c.P(17, 3, "ibushi", 2)

    # 6. Lush emerald shrine moss blanketing left roof slope & stone plinth + fern tuft at base
    moss_cushion(c, 11, 8, 4, 2, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=4, shd_t=2, seed=221)
    moss_cushion(c, 10, 38, 4, 3, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=222)
    moss_cushion(c, 23, 40, 4, 2, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=223)

    polish_clusters_and_selout(c, preserve_mats={"orange", "yellow", "white"})
    c.foot_shadow(6, 44, 21, h=2, mat="ink", t=0)
    return c


def build_ruin_kitsune_hokora(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-ruin-kitsune-hokora (48x48): 3/4 miniature wayside wooden/stone shrine with white fox & red bib."""
    c = MaterialCanvas(48, 48, ramps)

    # 1. Stepped 3/4 mossy granite pedestal & wayside altar plinth (x=5..36, y=28..42)
    rock_block_34(
        c,
        [(6, 32), (19, 29), (34, 31), (36, 35), (22, 37), (5, 35)],
        7,
        top_mat="stone",
        front_mat="ibushi",
        top_t=4,
        front_t=2,
        seed=301,
    )
    # Upper chiseled shrine foundation slab (x=9..31, y=26..33)
    c.box3(9, 26, 22, 4, 4, "stone", tt=5, ft=3, seed=302)

    # 2. Miniature Hinoki/Cedar Timber Shrine Chamber (*yashiro*, x=11..29, y=14..27)
    c.box3(11, 15, 18, 3, 10, "cedar", tt=4, ft=3, seed=303)
    # Vermilion-trimmed corner pillars & dark inner lattice sanctuary doors
    c.R(11, 16, 2, 11, "brick", 4)
    c.R(27, 16, 2, 11, "brick", 2)
    c.R(15, 18, 10, 9, "darkwood", 1)
    c.R(16, 19, 8, 7, "floorwood", 3)
    c.VL(20, 19, 7, "darkwood", 0)  # double sanctuary door seam
    c.R(18, 21, 2, 2, "cha", 6)     # brass shrine door fittings
    c.R(21, 21, 2, 2, "cha", 5)

    # Sacred straw *Shimenawa* rope & crisp white *Shide* paper zigzags under eaves (y=15..19)
    c.HL(12, 16, 16, "yellow", 4)
    c.HL(13, 17, 14, "cha", 5)
    for sx in (14, 19, 24):
        c.P(sx, 18, "white", 6)
        c.P(sx + 1, 19, "white", 6)
        c.P(sx, 20, "coolwhite", 4)

    # Small wooden offering dish + white porcelain *sakazuki* sake cups on stone ledge
    c.R(17, 28, 6, 2, "wood", 3)
    c.R(18, 27, 2, 2, "white", 6)
    c.R(21, 27, 2, 2, "cream", 5)

    # 3. Grand 3/4 Pitched *Nagare-zukuri* Bark/Tile Hokora Roof (x=6..34, y=4..16 — broad 3/4 roof slope!)
    for ry in range(6, 16):
        t = (ry - 6) / 9.0
        flare = int(round(t * 3.5))
        lx, rx = 10 - flare, 30 + flare
        for x in range(lx, rx + 1):
            if x in (lx, rx):
                c.P(x, ry, "cedar" if x == lx else "darkwood", 5 if x == lx else 1)
            elif ry == 15:
                c.P(x, ry, "cha" if x % 3 == 0 else "darkwood", 5 if x % 3 == 0 else 1)
            else:
                rib = (x - 10) % 3 == 0
                lit = x < 21
                mat = "ibushi" if rib else "kawara"
                base_t = (5 if lit else 4) if rib else (3 if lit else 2)
                if ry <= 8 and lit:
                    base_t += 1
                c.P(x, ry, mat, min(7, base_t))
    # Heavy ridge beam (*mune*) + golden *katsuogi* billets & crossed *chigi* finials at roof top!
    c.R(9, 4, 22, 2, "ibushi", 6)
    c.HL(9, 5, 22, "kawara", 2)
    for kx in (14, 19, 24):
        c.R(kx, 3, 2, 2, "cha", 6)
    # Crossed *chigi* horns at left & right gable ends
    c.R(9, 2, 2, 3, "cedar", 5)
    c.R(29, 2, 2, 3, "cedar", 4)

    # 4. Carved White Stone Kitsune (Inari Fox Guardian) with Scarlet Red Bib on right plinth (x=32..43, y=24..42)
    # Fox stone pedestal block (x=32..43, y=36..42)
    c.box3(32, 36, 11, 3, 4, "stone", tt=4, ft=2, seed=308)
    # Seated white stone fox body & upright bushy tail (x=34..42, y=24..36)
    stamp_pad(c, 39, 28, 4, 7, "coolwhite", 4)  # bushy upright fox tail on right
    c.R(40, 27, 2, 3, "white", 6)               # white tail tip
    stamp_pad(c, 34, 29, 6, 7, "white", 5)      # seated fox torso & haunches
    c.VL(34, 31, 5, "white", 6)                 # sunlit front-left foreleg
    c.VL(38, 32, 4, "coolwhite", 3)
    # Sculpted fox head + pointed ears (y=23..29)
    stamp_pad(c, 34, 25, 5, 4, "white", 6)
    c.R(34, 23, 2, 2, "white", 6)               # left pointed fox ear
    c.P(35, 24, "pink", 3)
    c.R(37, 23, 2, 2, "coolwhite", 4)           # right pointed fox ear
    c.R(33, 27, 2, 2, "white", 6)               # pointed fox snout facing front-left
    c.P(35, 26, "kuro", 2)                      # calm carved eye slit
    # Vivid scarlet-red Inari votive cloth bib (*yodarekake*) across fox chest!
    stamp_pad(c, 34, 29, 5, 4, "red", 3)
    c.HL(34, 29, 4, "red", 4)
    c.P(36, 32, "maple", 2)

    # 5. Forest moss blankets on hokora roof, pedestal corners & scarlet fallen maple leaves
    moss_cushion(c, 13, 10, 4, 2, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=311)
    moss_cushion(c, 8, 34, 5, 3, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=312)
    moss_cushion(c, 28, 40, 5, 2, main_mat="foliage", sec_mat="moss", top_t=4, mid_t=3, shd_t=1, seed=313)
    stamp_pad(c, 11, 39, 4, 2, "maple", 4)
    c.HL(11, 39, 2, "orange", 4)

    polish_clusters_and_selout(c)
    c.foot_shadow(5, 42, 39, h=2, mat="ink", t=0)
    return c


def build_ruin_jizo_moss_statue(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-ruin-jizo-moss-statue (32x32): 3/4 weathered round stone Jizo guardian with red bib & mossy cap."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Carved 3/4 lotus-petal granite pedestal (*renge-za*, x=6..25, y=21..28)
    rock_block_34(
        c,
        [(7, 22), (16, 20), (24, 22), (25, 25), (16, 26), (6, 25)],
        3,
        top_mat="stone",
        front_mat="ibushi",
        top_t=4,
        front_t=2,
        seed=401,
    )
    # Carved lotus petal scallops along pedestal front
    for lx in (9, 13, 17, 21):
        c.R(lx, 24, 3, 2, "stone", 5 if lx < 16 else 3)

    # 2. Rounded 3/4 weathered granite monk robe torso (x=9..22, y=12..23)
    for y in range(12, 24):
        span = 5 + (y - 12) // 4
        for dx in range(-span, span + 1):
            x = 16 + dx
            nx = dx / max(1.0, float(span))
            _, ct = tex_cluster(x, y, "stone", 4 if nx < -0.15 else (3 if nx < 0.35 else 2), s=405, scale=2, amt=0.35)
            c.P(x, y, "stone" if nx < 0.45 else "ibushi", ct)

    # Folded prayer hands & carved *shakujo* pewter/stone staff diagonal on right
    c.R(14, 18, 4, 3, "stone", 5)
    c.P(16, 19, "ibushi", 2)
    for sy in range(13, 24):
        c.P(20, sy, "concrete", 5 if sy < 17 else 3)
    c.R(19, 11, 3, 3, "cha", 5)  # brass staff ring head

    # 3. Vivid scarlet-red votive cloth bib (*aka-maekake*) tied snugly over Jizo's shoulders & chest (y=12..18)
    stamp_pad(c, 11, 12, 10, 5, "red", 3)
    stamp_pad(c, 12, 12, 7, 3, "red", 4)
    c.HL(12, 12, 5, "aka", 5)    # sunlit top-left red cloth fold
    c.R(13, 16, 6, 2, "maple", 2)
    c.R(14, 17, 4, 1, "maple", 1)

    # 4. Serene round 3/4 granite head (cx=16, cy=8, rx=5, ry=4 — clear sunlit 3/4 top dome!)
    for y in range(4, 13):
        for x in range(11, 22):
            dx = (x - 16.0) / 5.2
            dy = (y - 8.2) / 4.4
            if dx * dx + dy * dy <= 1.02:
                if dy < -0.25 and dx < 0.35:
                    c.P(x, y, "stone", 6 if dx < -0.1 else 5)
                elif dx < 0.25:
                    c.P(x, y, "stone", 4)
                else:
                    c.P(x, y, "ibushi", 3 if dx < 0.65 else 2)
    # Gentle closed meditative eyes & peaceful smile carved into granite face
    c.HL(13, 9, 2, "ibushi", 2)
    c.HL(17, 9, 2, "ibushi", 1)
    c.HL(15, 11, 2, "ibushi", 2)

    # 5. Velvety emerald moss cap draped naturally over Jizo's upper-left crown & shoulder + base prayer pebbles
    moss_cushion(c, 13, 5, 4, 2, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=4, shd_t=2, seed=411)
    moss_cushion(c, 8, 25, 4, 2, main_mat="moss", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=412)
    # Small stacked roadside prayer pebbles (*tsumi-ishi*) on right base
    stamp_pad(c, 23, 24, 5, 3, "stone", 3)
    c.HL(24, 23, 3, "stone", 5)
    c.HL(24, 22, 2, "concrete", 6)

    polish_clusters_and_selout(c)
    c.foot_shadow(6, 28, 21, h=2, mat="ink", t=0)
    return c


def glow_shelf_cap_34(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, bright: bool = True) -> None:
    """Sculpt a fan-shaped 3/4 bioluminescent cyan-blue Tsukiyotake mushroom shelf (`teal` + `blue` + `glass`)."""
    # Glowing gill underside (`blue` 2..4)
    for dx in range(-rx + 1, rx):
        c.P(cx + dx, cy + ry, "blue", 3 if dx < 0 else 2)
        if abs(dx) < rx - 1:
            c.P(cx + dx, cy + ry + 1, "blue", 2 if dx < 0 else 1)

    # Broad horizontal 3/4 bioluminescent upper cap plane (`teal` 3..5 + `glass` 5..6 + `blue` 4)
    for dy in range(-ry, ry):
        span = max(2, int(round(rx * math.sqrt(max(0.0, 1.0 - (dy / max(1.0, float(ry + 0.4))) ** 2)))))
        for dx in range(-span, span + 1):
            nx = dx / max(1.0, float(rx))
            ny = dy / max(1.0, float(ry))
            if dy == ry - 1 and abs(dx) < span:
                # Luminous outer margin rim!
                c.P(cx + dx, cy + dy, "glass" if bright else "teal", 6 if (bright and nx < 0.3) else 5)
            elif nx + ny < -0.25:
                c.P(cx + dx, cy + dy, "teal", 5 if bright else 4)
            elif nx < 0.30:
                c.P(cx + dx, cy + dy, "teal" if (dx + dy) % 2 == 0 else "blue", 4)
            else:
                c.P(cx + dx, cy + dy, "blue", 3)
    if bright and rx >= 4:
        c.HL(cx - 2, cy - 1, 3, "coolwhite", 5)


def build_fungi_tsukiyo_glow(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-fungi-tsukiyo-glow (32x32): 3/4 glowing cyan-teal bioluminescent shelf mushrooms on a mossy stump."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Gnarled dead cedar stump with flared roots & 3/4 weathered top ring-plane (x=4..27, y=6..28)
    for y in range(9, 28):
        tf = max(0.0, (y - 9) / 18.0)
        xl = int(round(9 - 4 * tf))
        xr = int(round(22 + 5 * tf))
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1.0, float(xr - xl))
            rib = (x // 2 + y // 4) % 3
            if fx < 0.28:
                c.P(x, y, "cedar" if rib == 0 else "wood", 4)
            elif fx < 0.64:
                c.P(x, y, "wood", 3 if rib != 2 else 2)
            else:
                c.P(x, y, "darkwood", 1 if fx < 0.86 else 0)

    # 3/4 elliptical top heartwood cut face of stump (cx=15.5, cy=8.5, rx=6.8, ry=3.2)
    for y in range(5, 13):
        for x in range(9, 23):
            dx = (x - 15.5) / 6.8
            dy = (y - 8.5) / 3.2
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d > 0.78:
                    c.P(x, y, "wood", 3 if dx < 0 else 1)
                elif 0.35 <= d <= 0.58:
                    c.P(x, y, "cha", 4)
                else:
                    c.P(x, y, "floorwood", 4 if dx + dy < 0 else 3)

    # Cyan bioluminescent ambient bounce light cast onto damp bark under the mushroom shelves!
    c.R(11, 16, 4, 3, "teal", 1)
    c.R(18, 20, 4, 3, "blue", 1)
    c.R(9, 23, 5, 2, "teal", 2)

    # 2. Velvety forest moss cushions on upper-left stump crown & root pockets
    moss_cushion(c, 11, 7, 4, 2, main_mat="moss", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=501)
    moss_cushion(c, 8, 26, 4, 2, main_mat="moss", sec_mat="foliage", top_t=4, mid_t=2, shd_t=1, seed=502)
    moss_cushion(c, 23, 26, 4, 2, main_mat="foliage", sec_mat="moss", top_t=3, mid_t=2, shd_t=0, seed=503)

    # 3. Staggered 3/4 tiers of glowing cyan-teal & sapphire-blue Tsukiyotake shelf caps (`teal` & `blue` hooks!)
    glow_shelf_cap_34(c, 21, 11, 5, 2, bright=True)
    glow_shelf_cap_34(c, 12, 14, 6, 3, bright=True)
    glow_shelf_cap_34(c, 22, 17, 5, 2, bright=False)
    glow_shelf_cap_34(c, 15, 20, 5, 2, bright=True)
    glow_shelf_cap_34(c, 9, 21, 4, 2, bright=False)

    polish_clusters_and_selout(c, preserve_mats={"teal", "blue", "glass", "coolwhite"})
    c.foot_shadow(5, 28, 22, h=2, mat="ink", t=0)
    return c


BUILDERS = {
    "se-w06-water-mountain-cascade": build_water_mountain_cascade,
    "se-w06-ruin-moss-toro-lantern": build_ruin_moss_toro_lantern,
    "se-w06-ruin-kitsune-hokora": build_ruin_kitsune_hokora,
    "se-w06-ruin-jizo-moss-statue": build_ruin_jizo_moss_statue,
    "se-w06-fungi-tsukiyo-glow": build_fungi_tsukiyo_glow,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, fn in BUILDERS.items():
        canvas = fn(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
