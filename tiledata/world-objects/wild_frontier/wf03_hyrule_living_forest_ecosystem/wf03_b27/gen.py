#!/usr/bin/env python3
"""wf03_b27 — wild_frontier forest fungi micro-batch (OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2/palettes/fable-city.json"
)
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def paint_stepped_pad(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rows: list[tuple[int, int, int]],
    mat: str,
    tones: tuple[int, int, int, int],
    *,
    seed: int = 1,
) -> None:
    """Paint a crisp stepped scanline lobe/pad (dy, x_left_off, width) with 45-deg top-left lighting."""
    t_hi, t_mid, t_sh, t_rim = tones
    n_rows = len(rows)
    for idx, (dy, dx0, w) in enumerate(rows):
        y = cy + dy
        x0 = cx + dx0
        for i in range(w):
            x = x0 + i
            fx = i / max(1, w - 1)
            fy = idx / max(1, n_rows - 1)
            if idx == n_rows - 1 and fx > 0.25:
                t = t_rim
            elif fx + fy < 0.62:
                t = t_hi
            elif fx + fy < 1.22:
                _, ct = tex_cluster(x, y, mat, t_mid, s=seed, scale=3, amt=0.30)
                t = max(t_sh, min(t_hi, ct))
            elif fx > 0.78 or fy > 0.80:
                t = t_rim if (fx > 0.65 and fy > 0.65) else t_sh
            else:
                t = t_sh
            c.P(x, y, mat, t)


def paint_moss_tuft(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, base: int, seed: int = 3) -> None:
    """Stepped 2-5px chunky moss/leaf tuft with bright top-left crown and shaded bottom-right lip."""
    for dy in range(h):
        in_l = 1 if (dy in (0, h - 1) and w >= 4) else 0
        in_r = 1 if (dy == 0 and w >= 5) else 0
        rw = max(2, w - in_l - in_r)
        for dx in range(rw):
            px, py = x + in_l + dx, y + dy
            if dy == 0 and dx < max(2, rw - 1):
                t = base + 1
            elif dy == h - 1 and dx >= 1:
                t = max(1, base - 2)
            elif dx >= rw - 1 and dy >= 1:
                t = max(1, base - 1)
            else:
                _, t = tex_cluster(px, py, mat, base, s=seed, scale=3, amt=0.25)
            c.P(px, py, mat, t)


def paint_stalk(
    c: MaterialCanvas,
    x_top: int,
    y_top: int,
    x_bot: int,
    y_bot: int,
    w_top: int,
    w_bot: int,
    mat: str,
    tones: tuple[int, int, int, int],
) -> None:
    """Chunky 2-5px 3/4 mushroom stalk with lit left side, mid core, shaded right edge & under-cap shadow."""
    t_lit, t_mid, t_sh, t_dark = tones
    steps = max(1, y_bot - y_top)
    for k in range(steps + 1):
        f = k / steps
        y = y_top + k
        xc = round(x_top + (x_bot - x_top) * f)
        w = max(2, round(w_top + (w_bot - w_top) * f))
        x0 = xc - w // 2
        for i in range(w):
            if k == 0:
                t = t_dark if i >= w // 2 else t_sh
            elif k == 1 and i >= w - 1:
                t = t_dark
            elif k == steps and i >= 1:
                t = t_dark if i >= w // 2 else t_sh
            elif i == 0:
                t = t_lit if k > 0 else t_mid
            elif i == 1 and w >= 4:
                t = t_lit if f < 0.7 else t_mid
            elif i == w - 1:
                t = t_dark if f > 0.35 else t_sh
            else:
                t = t_mid
            c.P(x0 + i, y, mat, t)


def paint_domed_cap(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rows: list[tuple[int, int, int]],
    mat: str,
    tones: tuple[int, int, int, int, int],
    *,
    gill_mat: str | None = None,
    gill_tones: tuple[int, int] = (3, 1),
    spots: list[tuple[int, int, int, int]] | None = None,
    spot_mat: str = "cream",
    spot_tones: tuple[int, int] = (6, 4),
) -> None:
    """Sculpt a stepped 3/4 mushroom dome with clear top plane, ZERO dark crown outline, and deep bottom-right lip."""
    t_crown, t_hi, t_mid, t_sh, t_lip = tones
    nr = len(rows)
    for idx, (dy, dx0, w) in enumerate(rows):
        y = cy + dy
        x0 = cx + dx0
        fy = idx / max(1, nr - 1)
        for i in range(w):
            x = x0 + i
            fx = i / max(1, w - 1)
            # Clear 35-45% 3/4 top plane on upper-left/center, stepped downward to shaded rim
            if idx == nr - 1:
                t = t_sh if fx < 0.22 else t_lip
            elif idx == nr - 2 and fx > 0.62:
                t = t_lip
            elif fy <= 0.36 and fx <= 0.56:
                t = t_crown if (fx <= 0.38 and fy <= 0.26) else t_hi
            elif fy <= 0.58 and fx <= 0.68:
                t = t_hi if (fx + fy < 0.86) else t_mid
            elif fx > 0.82 or fy > 0.76:
                t = t_lip if (fx > 0.86 and fy > 0.55) else t_sh
            else:
                t = t_mid if fx < 0.62 else t_sh
            c.P(x, y, mat, t)

    if spots:
        for sx, sy, sw, sh in spots:
            for j in range(sh):
                for i in range(sw):
                    px, py = cx + sx + i, cy + sy + j
                    if c.on(px, py):
                        st = spot_tones[0] if (i + j <= (sw + sh) // 2) else spot_tones[1]
                        c.P(px, py, spot_mat, st)

    if gill_mat is not None and rows:
        last_dy, last_dx0, last_w = rows[-1]
        gy = cy + last_dy + 1
        gx0 = cx + last_dx0 + 1
        gw = max(2, last_w - 2)
        for i in range(gw):
            gt = gill_tones[0] if i < gw * 0.55 else gill_tones[1]
            c.P(gx0 + i, gy, gill_mat, gt)


def gen_fairy_ring(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-fungi-fairy-ring (48x48, formClass=C, decal=True): Walkable 3/4 toadstool ring around mossy center."""
    c = MaterialCanvas(48, 48, ramps)

    # 1. Stepped walkable mossy sanctuary center + outer ring tufts (NO foot_shadow for decal=True)
    center_rows = [
        (-9, -9, 18), (-8, -12, 24), (-7, -14, 28), (-6, -16, 32),
        (-5, -17, 34), (-4, -18, 36), (-3, -19, 38), (-2, -19, 38),
        (-1, -20, 40), (0, -20, 40), (1, -20, 40), (2, -19, 38),
        (3, -19, 38), (4, -18, 36), (5, -17, 34), (6, -15, 30),
        (7, -13, 26), (8, -10, 20), (9, -6, 13),
    ]
    paint_stepped_pad(c, 24, 25, center_rows, "foliage", (4, 3, 2, 1), seed=11)

    inner_lawn = [
        (-5, -7, 14), (-4, -10, 20), (-3, -12, 24), (-2, -13, 26),
        (-1, -13, 26), (0, -13, 26), (1, -12, 24), (2, -11, 22),
        (3, -9, 18), (4, -6, 12),
    ]
    paint_stepped_pad(c, 24, 25, inner_lawn, "moss", (4, 3, 2, 1), seed=19)

    # Overlapping stepped keyaki-like moss & clover tufts around the ring bed (8 distinct tuft masses)
    tufts = [
        (16, 13, 6, 3, "moss", 4), (25, 13, 7, 3, "foliage", 4),
        (7, 17, 6, 4, "foliage", 3), (34, 17, 7, 4, "moss", 3),
        (4, 24, 6, 4, "moss", 4), (37, 25, 6, 4, "foliage", 3),
        (9, 32, 7, 4, "foliage", 3), (31, 32, 8, 4, "moss", 3),
        (18, 34, 6, 4, "moss", 3), (24, 35, 6, 3, "foliage", 2),
        (19, 22, 5, 3, "moss", 5), (25, 25, 5, 3, "foliage", 5),
    ]
    for tx, ty, tw, th, tm, tb in tufts:
        paint_moss_tuft(c, tx, ty, tw, th, tm, tb, seed=tx + ty)

    # Tiny 2x2 warm spore/clover accents inside the sanctuary (contiguous 2x2/3x2 clusters, zero 1px noise)
    c.R(18, 24, 2, 2, "straw", 5)
    c.R(28, 22, 2, 2, "cream", 5)
    c.R(23, 28, 3, 2, "moss", 5)

    # Soil crevices directly beneath toadstool stems (replaces ink foot_shadow so decal blends on grass)
    stem_bases = [(21, 15, 5), (30, 16, 5), (12, 19, 5), (37, 21, 5), (7, 26, 5), (39, 29, 5), (12, 33, 6), (32, 34, 6), (22, 36, 6)]
    for bx, by, bw in stem_bases:
        c.R(bx - bw // 2, by, bw, 2, "soil", 1)
        c.HL(bx - bw // 2 + 1, by, max(2, bw - 2), "foliage", 1)

    # 2. Nine 3/4 toadstools arranged around the ring, painted strictly back-to-front by Y
    cap_med = [(-3, -2, 5), (-2, -3, 7), (-1, -4, 8), (0, -4, 8), (1, -3, 7)]
    cap_lg = [(-4, -3, 6), (-3, -4, 9), (-2, -5, 10), (-1, -5, 10), (0, -4, 9)]
    cap_sm = [(-2, -2, 4), (-1, -3, 6), (0, -3, 6), (1, -2, 5)]

    ring_mushrooms = [
        # (cx, stem_y0, stem_y1, sw0, sw1, cap_cy, cap_rows, mat, spots)
        (21, 12, 15, 2, 3, 11, cap_med, "red", [(-2, -2, 2, 2), (2, -1, 2, 2)]),
        (30, 13, 16, 2, 3, 12, cap_sm, "aka", [(-1, -1, 2, 2)]),
        (12, 15, 19, 3, 3, 14, cap_lg, "red", [(-3, -2, 2, 2), (1, -3, 2, 2), (2, -1, 2, 2)]),
        (37, 17, 21, 2, 3, 16, cap_med, "red", [(-2, -2, 2, 2), (1, -1, 2, 2)]),
        (7, 22, 26, 2, 3, 21, cap_med, "aka", [(-2, -2, 2, 2), (1, -1, 2, 2)]),
        (39, 25, 29, 3, 3, 24, cap_med, "red", [(-2, -2, 2, 2), (2, -1, 2, 2)]),
        (12, 28, 33, 3, 4, 28, cap_lg, "red", [(-3, -2, 2, 2), (1, -3, 2, 2), (2, -1, 2, 2)]),
        (32, 29, 34, 3, 4, 29, cap_lg, "aka", [(-3, -2, 2, 2), (1, -2, 2, 2)]),
        (22, 32, 36, 3, 4, 31, cap_med, "red", [(-2, -2, 2, 2), (1, -1, 2, 2)]),
    ]
    for mcx, sy0, sy1, sw0, sw1, ccy, crows, cmat, spots in ring_mushrooms:
        paint_stalk(c, mcx, sy0, mcx, sy1, sw0, sw1, "cream", (6, 5, 3, 1))
        tones = (5, 4, 3, 2, 1) if cmat == "red" else (6, 5, 4, 2, 1)
        paint_domed_cap(
            c, mcx, ccy, crows, cmat, tones,
             spots=spots, spot_mat="cream", spot_tones=(6, 5),
        )
    return c


def gen_stamella_clump(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-fungi-stamella-clump (32x32, formClass=B, decal=False): Chunky 3/4 bright-green forest mushrooms."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Earthy mossy soil mound + decaying bark chunk at base
    soil_rows = [
        (-3, -10, 20), (-2, -12, 24), (-1, -13, 26),
        (0, -13, 26), (1, -12, 24), (2, -10, 20), (3, -7, 15),
    ]
    paint_stepped_pad(c, 16, 25, soil_rows, "soil", (4, 3, 2, 1), seed=7)
    for tx, ty, tw, th, tm, tb in [
        (4, 22, 7, 4, "moss", 4), (10, 24, 8, 4, "foliage", 3),
        (19, 23, 8, 4, "moss", 3), (21, 20, 6, 3, "wood", 3),
    ]:
        paint_moss_tuft(c, tx, ty, tw, th, tm, tb, seed=tx * 3)

    # 2. Back-right tall cap
    paint_stalk(c, 19, 10, 19, 18, 3, 4, "straw", (5, 4, 2, 1))
    cap_back = [(-3, -3, 7), (-2, -4, 9), (-1, -5, 10), (0, -5, 10), (1, -4, 9)]
    paint_domed_cap(c, 19, 8, cap_back, "foliage", (6, 5, 4, 2, 1), gill_mat="straw", gill_tones=(3, 1))

    # 3. Hero center-left chunky Stamella dome (thick 5px stalk + lush stepped bright-green cap)
    paint_stalk(c, 12, 13, 12, 24, 4, 5, "cream", (6, 5, 3, 1))
    cap_hero = [
        (-5, -3, 7), (-4, -5, 11), (-3, -6, 13), (-2, -7, 14),
        (-1, -7, 14), (0, -7, 14), (1, -6, 13), (2, -5, 11),
    ]
    paint_domed_cap(
        c, 12, 10, cap_hero, "foliage", (6, 5, 4, 3, 1),
        gill_mat="straw", gill_tones=(4, 2),
        spots=[(-4, -3, 3, 2), (1, -4, 2, 2), (-1, -1, 3, 2)],
        spot_mat="green", spot_tones=(5, 4),
    )

    # 4. Mid-right chunky domed mushroom overlapping hero's right flank (with deep inter-lobe shadow)
    c.shift_rect(16, 9, 4, 4, -1)
    paint_stalk(c, 21, 15, 21, 25, 4, 4, "cream", (6, 4, 3, 1))
    cap_right = [
        (-4, -3, 7), (-3, -5, 10), (-2, -6, 12),
        (-1, -6, 12), (0, -5, 11), (1, -4, 9),
    ]
    paint_domed_cap(
        c, 21, 14, cap_right, "green", (5, 4, 3, 2, 1),
        gill_mat="straw", gill_tones=(3, 1),
        spots=[(-3, -3, 3, 2), (2, -2, 2, 2)],
        spot_mat="foliage", spot_tones=(6, 5),
    )

    # 5. Front-left stout young mushroom & front-center sprout
    paint_stalk(c, 7, 19, 7, 25, 3, 3, "cream", (6, 5, 3, 1))
    cap_fl = [(-3, -2, 5), (-2, -4, 8), (-1, -4, 9), (0, -4, 9), (1, -3, 7)]
    paint_domed_cap(c, 7, 18, cap_fl, "foliage", (6, 5, 4, 2, 1))

    paint_stalk(c, 15, 21, 15, 26, 3, 3, "straw", (5, 4, 2, 1))
    cap_fc = [(-2, -2, 5), (-1, -3, 7), (0, -3, 7), (1, -2, 5)]
    paint_domed_cap(c, 15, 21, cap_fc, "green", (5, 4, 3, 2, 1))

    # Foreground moss tufts overlapping base & grounded 2px foot shadow
    paint_moss_tuft(c, 8, 25, 5, 3, "moss", 4, seed=41)
    paint_moss_tuft(c, 18, 25, 6, 3, "foliage", 4, seed=43)
    c.foot_shadow(5, 28, 22, h=2, mat="ink", t=0)
    return c


def gen_hearty_truffle(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-fungi-hearty-truffle (32x32, formClass=B, decal=False): Dark lobed truffles among mossy roots."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Dark forest soil bed + shaded root-pocket interior (no transparent pinholes inside root hollow)
    soil_rows = [
        (-5, -10, 20), (-4, -11, 22), (-3, -12, 25), (-2, -13, 26), (-1, -13, 26),
        (0, -13, 26), (1, -12, 24), (2, -10, 20), (3, -7, 14),
    ]
    paint_stepped_pad(c, 16, 24, soil_rows, "soil", (3, 2, 1, 0), seed=13)
    c.R(7, 9, 16, 12, "darkwood", 1)

    # 2. Gnarled 3/4 ancient tree root buttress wrapping top-left & back (3-5px thick roots with lit top plane)
    root_crown = [
        (-4, -5, 11), (-3, -7, 14), (-2, -8, 16), (-1, -8, 17),
        (0, -8, 16), (1, -7, 14), (2, -5, 11),
    ]
    paint_stepped_pad(c, 13, 8, root_crown, "wood", (6, 5, 3, 1), seed=21)
    paint_stalk(c, 8, 9, 5, 20, 5, 4, "wood", (6, 4, 3, 1))
    paint_stalk(c, 19, 8, 25, 17, 5, 4, "wood", (5, 4, 2, 1))
    paint_stalk(c, 13, 10, 12, 17, 4, 3, "wood", (4, 3, 2, 1))

    # Moss cushions draped across upper root crown
    paint_moss_tuft(c, 7, 4, 8, 4, "moss", 4, seed=31)
    paint_moss_tuft(c, 14, 5, 7, 3, "foliage", 4, seed=33)
    paint_moss_tuft(c, 3, 15, 5, 4, "moss", 3, seed=35)
    paint_moss_tuft(c, 23, 13, 6, 4, "foliage", 3, seed=37)

    # 3. Multi-lobed dark earthy Hearty Truffles (sculpted from overlapping 3D clay lobes, NOT smooth circles)
    def paint_truffle_body(tcx: int, tcy: int, lobes: list[tuple[int, int, list[tuple[int, int, int]]]]) -> None:
        paint_stalk(c, tcx, tcy + 2, tcx, tcy + 4, 4, 3, "straw", (4, 3, 2, 1))
        for idx, (lx, ly, lrows) in enumerate(lobes):
            if idx > 0:
                _, dx0, rw = lrows[0]
                c.R(tcx + lx + dx0, tcy + ly - 1, max(2, rw - 1), 2, "darkwood", 0)
            paint_stepped_pad(c, tcx + lx, tcy + ly, lrows, "darkwood", (5, 4, 2, 1), seed=50 + idx)
            top_dy, top_dx0, top_w = lrows[1] if len(lrows) > 1 else lrows[0]
            c.R(tcx + lx + top_dx0 + 1, tcy + ly + top_dy, max(2, top_w // 2), 2, "soil", 4)

    lobe_med = [(-2, -3, 6), (-1, -4, 8), (0, -4, 8), (1, -3, 7), (2, -2, 5)]
    lobe_lg = [(-3, -3, 7), (-2, -5, 10), (-1, -5, 11), (0, -5, 11), (1, -4, 9), (2, -3, 7)]
    lobe_sm = [(-2, -2, 5), (-1, -3, 7), (0, -3, 7), (1, -2, 5)]

    # Hero multi-lobed truffle nestled low in center root pocket
    paint_truffle_body(15, 18, [(-3, -3, lobe_med), (3, -2, lobe_med), (0, 0, lobe_lg)])
    c.R(11, 15, 3, 2, "cedar", 4)
    c.R(14, 18, 3, 2, "soil", 5)

    # Secondary truffle lower-right & smaller truffle front-left
    paint_truffle_body(23, 21, [(-1, -2, lobe_sm), (1, 0, lobe_med)])
    paint_truffle_body(8, 21, [(-1, -1, lobe_sm), (0, 1, lobe_med)])

    # Bright moss tufts framing dark truffles for crisp readability + 2px foot shadow
    paint_moss_tuft(c, 12, 24, 6, 3, "moss", 4, seed=61)
    paint_moss_tuft(c, 24, 24, 5, 3, "foliage", 4, seed=63)
    c.foot_shadow(4, 28, 24, h=2, mat="ink", t=0)
    return c


def gen_glow_shroom(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-fungi-glow-shroom (32x32, formClass=A, decal=False): Three 3/4 cyan-teal glowing mushrooms on dark moss."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Dark night-shaded mossy forest floor with contiguous cyan-teal bounce-light pools
    base_rows = [
        (-3, -10, 20), (-2, -12, 24), (-1, -13, 26),
        (0, -13, 26), (1, -12, 24), (2, -9, 19),
    ]
    paint_stepped_pad(c, 16, 25, base_rows, "midori", (2, 1, 1, 0), seed=17)
    paint_moss_tuft(c, 4, 23, 6, 4, "foliage", 2, seed=71)
    paint_moss_tuft(c, 21, 23, 7, 4, "foliage", 2, seed=73)
    # Contiguous 3-6px glowing bounce-light moss pads directly under the three mushrooms
    paint_moss_tuft(c, 9, 23, 8, 4, "teal", 3, seed=75)
    paint_moss_tuft(c, 18, 24, 7, 3, "teal", 3, seed=77)
    c.R(11, 24, 4, 2, "teal", 4)
    c.R(20, 25, 3, 2, "teal", 4)

    # 2. Helper for scalloped multi-lobed glowing 3/4 mushroom cap + luminous stalk
    def paint_glow_unit(
        sx0: int, sy0: int, sx1: int, sy1: int, sw0: int, sw1: int,
        ccx: int, ccy: int, cap_rows: list[tuple[int, int, int]], scallops: list[tuple[int, int, int]],
    ) -> None:
        paint_stalk(c, sx0, sy0, sx1, sy1, sw0, sw1, "glass", (6, 5, 4, 2))
        paint_domed_cap(
            c, ccx, ccy, cap_rows, "teal", (5, 4, 3, 2, 1),
            gill_mat="glass", gill_tones=(6, 4),
        )
        # Overlapping 3D scallop skirt lobes along front rim + bright inner bioluminescent core
        for lx, ly, lw in scallops:
            c.R(ccx + lx, ccy + ly, lw, 2, "teal", 4 if lx <= 0 else 3)
            c.HL(ccx + lx, ccy + ly + 2, lw, "teal", 2 if lx < 0 else 1)
        # Bright cyan-white glowing crown & inner glow spots (zero dark outline on crown!)
        top_dy, top_dx0, top_w = cap_rows[1]
        c.R(ccx + top_dx0 + 1, ccy + top_dy, max(2, top_w // 2), 2, "glass", 6)
        c.R(ccx - 1, ccy - 1, 3, 2, "coolwhite", 5)

    # 3. Medium right glowing mushroom (drawn first as it sits slightly further back-right)
    cap_mid = [
        (-4, -2, 5), (-3, -4, 8), (-2, -5, 10),
        (-1, -5, 11), (0, -5, 11), (1, -4, 9),
    ]
    paint_glow_unit(22, 14, 21, 25, 3, 3, 22, 13, cap_mid, [(-4, 1, 3), (-1, 1, 4), (3, 1, 3)])

    # 4. Tall hero center-left glowing mushroom (sweeping curved 4px stalk + 5-lobed bell canopy)
    c.shift_rect(17, 10, 3, 4, -2)  # darken only existing back-cap pixels under hero overhang
    cap_tall = [
        (-5, -3, 6), (-4, -4, 9), (-3, -6, 12), (-2, -6, 13),
        (-1, -7, 14), (0, -7, 14), (1, -6, 12),
    ]
    paint_glow_unit(13, 9, 14, 24, 3, 4, 13, 8, cap_tall, [(-6, 1, 3), (-2, 1, 4), (3, 1, 3)])
    c.R(9, 6, 3, 2, "coolwhite", 5)

    # 5. Small front-left glowing sprout mushroom + 2px grounded shadow
    cap_sm = [(-3, -2, 4), (-2, -3, 7), (-1, -4, 8), (0, -4, 8), (1, -3, 6)]
    paint_glow_unit(8, 18, 8, 25, 3, 3, 8, 17, cap_sm, [(-3, 1, 3), (1, 1, 3)])

    c.foot_shadow(5, 28, 22, h=2, mat="ink", t=0)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = {
        "wf-w03-fungi-fairy-ring": gen_fairy_ring,
        "wf-w03-fungi-stamella-clump": gen_stamella_clump,
        "wf-w03-fungi-hearty-truffle": gen_hearty_truffle,
        "wf-w03-fungi-glow-shroom": gen_glow_shroom,
    }
    for sprite_id, builder in targets.items():
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
