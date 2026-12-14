#!/usr/bin/env python3
"""wf03_b11 — wild_frontier living forest ecosystem micro-batch (1 sprite, <=480 lines).

Target:
  - wf-w03-grove-deep-woodland (96x80 px = 6x5 tiles):
    Dense 3/4 five-tree temperate forest grove with deep canopy crevices,
    ferns, and mossy boulders.
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = (
    REPO_ROOT
    / "tiledata/world-objects/wild_frontier/wf03_hyrule_living_forest_ecosystem/wf03_b11/pieces"
)


def paint_keyaki_lobe(
    c: MaterialCanvas,
    rows: list[tuple[int, int, int]],
    *,
    mat_hi: str = "foliage",
    mat_mid: str = "foliage",
    mat_shd: str = "foliage",
    tones: tuple[int, int, int, int, int] = (6, 5, 3, 2, 1),
    tufts: list[tuple[int, int, int, int, str, int]] | None = None,
    seed: int = 11,
) -> None:
    """Sculpt a stepped 3D leaf-tuft lobe with 45-deg top-left sun & directional sel-out."""
    if not rows:
        return
    t_hi, t_br, t_md, t_sh, t_dp = tones
    y_min, y_max = rows[0][0], rows[-1][0]
    span_h = max(1, y_max - y_min)
    rmap = {y: (x0, x1) for y, x0, x1 in rows}

    for y, x0, x1 in rows:
        w = max(1, x1 - x0 + 1)
        ny = (y - y_min) / span_h
        abv, blw = rmap.get(y - 1), rmap.get(y + 1)
        for x in range(x0, x1 + 1):
            nx = (x - x0) / max(1, w - 1) if w > 1 else 0.5
            shelf = ((y - y_min) // 3) * 0.03
            diag = nx * 0.45 + ny * 0.63 - (0.04 if ((x + y // 2) // 4) % 2 == 0 else 0.0) + shelf
            if diag < 0.25:
                mat, t = mat_hi, t_hi
            elif diag < 0.47:
                mat, t = mat_hi, t_br
            elif diag < 0.69:
                mat, t = mat_mid, t_md
            elif diag < 0.87:
                mat, t = mat_shd, t_sh
            else:
                mat, t = mat_shd, t_dp

            cm, ct = tex_cluster(x, y, mat, t, s=seed, scale=3, amt=0.26)
            if diag < 0.28:
                ct = max(t_br, min(t_hi, ct))
            elif diag > 0.85:
                ct = min(t_sh, max(t_dp, ct))

            bot_out = blw is None or x < blw[0] or x > blw[1]
            top_out = abv is None or x < abv[0] or x > abv[1]
            if bot_out and (ny > 0.50 or nx > 0.58):
                cm, ct = mat_shd, t_dp
            elif x == x1 and ny > 0.26:
                cm, ct = mat_shd, (t_dp if ny > 0.54 else t_sh)
            elif top_out and nx < 0.70:
                cm, ct = mat_hi, (t_hi if nx < 0.42 else t_br)
            elif x == x0 and ny < 0.66:
                cm, ct = mat_hi, (t_br if ny < 0.38 else min(t_br, t_md + 1))
            c.P(x, y, cm, ct)

    for tx, ty, tw, th, tmat, tt in tufts or ():
        c.R(tx, ty, tw, th, tmat, tt)


def make_lobe_rows(
    cx: int, y0: int, h: int, rx_l: int, rx_r: int, jags: list[tuple[int, int]],
) -> list[tuple[int, int, int]]:
    """Build stepped jagged `(y, x0, x1)` rows for a non-elliptical keyaki tuft mass."""
    rows: list[tuple[int, int, int]] = []
    for dy in range(h):
        t = dy / max(1, h - 1)
        if t < 0.25:
            k = 0.46 + (t / 0.25) * 0.46
        elif t < 0.68:
            k = 0.92 + (1.0 - abs(t - 0.45) * 1.4) * 0.08
        else:
            k = 0.96 - ((t - 0.68) / 0.32) * 0.50
        jl, jr = jags[dy % len(jags)]
        rows.append((y0 + dy, cx - max(2, round(rx_l * k)) + jl, cx + max(2, round(rx_r * k)) + jr))
    return rows


def carve_crown_halo(c: MaterialCanvas, rows: list[tuple[int, int, int]], depth: int = 3) -> None:
    """Paint a curved dark overhang crevice above a foreground crown so lobes separate organically."""
    for y, x0, x1 in rows[:7]:
        for dy in range(1, depth + 1):
            py = y - dy
            for px in range(x0 - 1, x1 + 2):
                if c.on(px, py):
                    c.P(px, py, "foliage" if dy < depth else "green", 0 if dy <= 2 else 1)


def paint_trunk_and_roots(
    c: MaterialCanvas,
    cx: int,
    y_top: int,
    y_collar: int,
    trunk_w: int,
    root_span: int,
    *,
    lit_mat: str = "cedar",
    shd_mat: str = "wood",
    deep_shadow_h: int = 4,
    moss_side: int = -1,
    knot_y: int | None = None,
) -> None:
    """Paint a chunky 3/4 hardwood trunk with bark ridges, canopy cast shadow, and buttress roots."""
    x0 = cx - trunk_w // 2
    for y in range(y_top, y_collar):
        in_cast = (y - y_top) < deep_shadow_h
        for dx in range(trunk_w):
            px, frac = x0 + dx, dx / max(1, trunk_w - 1)
            if in_cast:
                c.P(px, y, shd_mat, 2 if frac < 0.36 else 1)
            elif dx == 0:
                c.P(px, y, lit_mat, 4)
            elif frac < 0.38:
                c.P(px, y, lit_mat, 5 if (y // 3 + dx) % 2 == 0 else 4)
            elif frac < 0.65:
                c.P(px, y, shd_mat, 3 if (y // 4) % 2 == 0 else 2)
            elif dx < trunk_w - 1:
                c.P(px, y, shd_mat, 2)
            else:
                c.P(px, y, "darkwood", 1)

    c.R(x0 + trunk_w // 2, y_top + deep_shadow_h + 1, 1, max(2, y_collar - y_top - deep_shadow_h - 2), shd_mat, 2)
    if knot_y is not None:
        c.R(cx - 1, knot_y, 2, 2, "darkwood", 1)
        c.R(cx - 1, knot_y + 2, 2, 1, lit_mat, 4)
    if moss_side != 0:
        mx, mt = (x0 if moss_side < 0 else x0 + trunk_w - 3), (4 if moss_side < 0 else 2)
        c.R(mx, y_collar - 5, 3, 2, "moss", mt)
        c.R(mx, y_collar - 3, 2, 2, "foliage", mt)

    for dy in range(5):
        rw = trunk_w + dy * 2 + (2 if dy >= 2 else 0)
        c.R(cx - rw // 2, y_collar + dy, rw, 1, shd_mat, 1 if dy >= 3 else 2)
        lx, lw = x0 - dy - (1 if dy >= 3 else 0), min(3, max(2, root_span // 3))
        c.R(lx, y_collar + dy, lw, 1, lit_mat, 5 if dy < 3 else 4)
        c.P(lx + lw, y_collar + dy, shd_mat, 3)
        rx = x0 + trunk_w - 1 + dy
        c.R(rx - 1, y_collar + dy, 2, 1, shd_mat, 3 if dy < 2 else 2)
        c.P(rx + 1, y_collar + dy, "darkwood", 1)

    c.R(cx - 2, y_collar + 1, 3, 3, lit_mat, 4)
    c.R(cx - 2, y_collar + 1, 2, 1, lit_mat, 5)
    c.R(cx + 1, y_collar + 1, 2, 3, shd_mat, 2)


def paint_mossy_boulder(
    c: MaterialCanvas, x: int, y: int, w: int, top_h: int, front_h: int, *, seed: int = 19,
) -> None:
    """Paint a rounded-faceted 3/4 woodland boulder with >=42% mossy top plane + stone front."""
    split = x + int(w * 0.54)
    for dy in range(front_h):
        py = y + top_h + dy
        ins_l = 2 if dy == front_h - 1 else (1 if dy == front_h - 2 else 0)
        ins_r = 2 if dy == front_h - 1 else (1 if dy == 0 else 0)
        for px in range(x + ins_l, x + w - ins_r):
            bt = 4 if (px < split - 2 and dy < 2) else (3 if px < split else 2)
            if dy == front_h - 1 or px >= x + w - ins_r - 2:
                bt = 1
            cm, ct = tex_cluster(px, py, "stone", bt, s=seed + 5, scale=3, amt=0.24)
            c.P(px, py, cm, max(1, min(5, ct)))
    c.R(x + 2, y + top_h, max(3, w // 3), 1, "stone", 5)
    c.R(split, y + top_h + 1, 2, max(2, front_h - 2), "stone", 1)

    for dy in range(top_h):
        py = y + dy
        ins_l = 3 if dy == 0 else (1 if dy in (1, top_h - 1) else 0)
        ins_r = 4 if dy == 0 else (2 if dy == 1 else (1 if dy == top_h - 1 else 0))
        for px in range(x + ins_l, x + w - ins_r):
            nx, ny = (px - x) / max(1, w - 1), dy / max(1, top_h - 1)
            if nx < 0.46 and ny < 0.68:
                m, t = "moss", (5 if nx < 0.28 and ny < 0.45 else 4)
            elif nx < 0.76:
                m, t = "moss", 3
            else:
                m, t = "foliage", 2
            cm, ct = tex_cluster(px, py, m, t, s=seed, scale=3, amt=0.22)
            c.P(px, py, cm, ct)
    c.R(x + 2, y + top_h - 1, max(3, w // 2 - 2), 1, "moss", 5)
    c.R(x + 3, y + top_h, max(3, w // 3 - 1), 1, "foliage", 3)
    c.R(split - 1, y + top_h, max(2, w // 4), 2, "foliage", 2)


def paint_fern_rosette(c: MaterialCanvas, cx: int, cy: int, *, large: bool = True) -> None:
    """Paint a chunky 3/4 woodland fern rosette out of 2-3px arching frond paddles."""
    span = 7 if large else 5
    for rx, ry, rw, rh, m, t in (
        (cx - 2, cy - 1, 5, 3, "green", 1),
        (cx - 5, cy - 3, 3, 2, "foliage", 5),
        (cx - 3, cy - 2, 3, 2, "foliage", 4),
        (cx + 2, cy - 3, 3, 2, "green", 4),
        (cx + 1, cy - 2, 3, 2, "green", 3),
        (cx - span, cy - 1, 4, 2, "moss", 5),
        (cx - span + 2, cy, 3, 2, "foliage", 4),
        (cx + span - 3, cy - 1, 4, 2, "foliage", 3),
        (cx + span - 4, cy, 3, 2, "green", 2),
        (cx - 4, cy + 1, 3, 2, "foliage", 5),
        (cx - 5, cy + 2, 2, 2, "moss", 4),
        (cx - 1, cy + 1, 3, 3, "foliage", 4),
        (cx + 2, cy + 1, 3, 2, "green", 3),
        (cx + 3, cy + 2, 3, 2, "green", 2),
    ):
        c.R(rx, ry, rw, rh, m, t)


def gen_deep_woodland_grove(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-grove-deep-woodland (96x80): Dense 3/4 five-tree temperate forest grove."""
    c = MaterialCanvas(96, 80, ramps)
    jg_a = [(-2, 1), (-1, 2), (1, 1), (0, -1)]
    jg_b = [(-1, 2), (0, 3), (1, 1), (-1, -1)]
    jg_c = [(-2, 0), (-1, 2), (0, 1), (-2, -1)]

    # 1. Deep interior woodland bush & forest floor mound (y=47..74, eliminates empty gaps behind trunks)
    for y in range(47, 74):
        ins = max(0, (55 - y) * 2) if y < 55 else (max(0, (y - 68) * 2) if y > 68 else 0)
        jag_l = (y // 2) % 3
        jag_r = ((y + 1) // 2) % 3
        for x in range(11 + ins + jag_l, 85 - ins - jag_r):
            bm = "foliage" if y < 67 else "soil"
            bt = 0 if y < 59 else (1 if y < 68 else 2)
            cm, ct = tex_cluster(x, y, bm, bt, s=5, scale=3, amt=0.24)
            c.P(x, y, cm, max(0, min(3, ct)))

    for mx, my, mw, mh, mm, mt in (
        (22, 50, 10, 8, "green", 1),
        (36, 49, 22, 9, "foliage", 0),
        (65, 51, 10, 8, "midori", 0),
        (13, 65, 15, 5, "foliage", 2),
        (34, 64, 26, 6, "foliage", 1),
        (64, 65, 15, 5, "green", 1),
    ):
        c.F(mx, my, mw, mh, lambda wx, wy, lx, ly, m=mm, t=mt: tex_cluster(wx, wy, m, t, s=17, scale=3, amt=0.26))

    # 2. Back & Midground Trunks (Trees 1, 2, 3) + interior mossy stone
    paint_trunk_and_roots(c, 48, 37, 61, 8, 9, lit_mat="wood", shd_mat="darkwood", deep_shadow_h=7)
    paint_mossy_boulder(c, 41, 62, 12, 3, 4, seed=23)
    paint_trunk_and_roots(c, 19, 43, 65, 6, 8, lit_mat="cedar", shd_mat="wood", deep_shadow_h=5)
    paint_trunk_and_roots(c, 76, 45, 66, 6, 8, lit_mat="cha", shd_mat="darkwood", deep_shadow_h=6, moss_side=1)

    # 3. Under-canopy vault + Back Patriarch Tree 1 (y=2..36) & Mid Flank Trees 2 & 3
    paint_keyaki_lobe(c, make_lobe_rows(48, 15, 38, 37, 38, jg_a), mat_mid="green", tones=(2, 2, 1, 0, 0), seed=29)

    # Tree 1 (Back-Center Patriarch Oak — 4 overlapping stepped lobes)
    paint_keyaki_lobe(c, make_lobe_rows(37, 6, 20, 12, 11, jg_a), tones=(6, 5, 4, 2, 1),
                      tufts=[(30, 8, 5, 2, "foliage", 6), (34, 11, 5, 2, "foliage", 5), (28, 15, 4, 2, "moss", 4)], seed=31)
    paint_keyaki_lobe(c, make_lobe_rows(58, 7, 21, 11, 13, jg_b), mat_mid="green", mat_shd="midori", tones=(5, 4, 3, 1, 0),
                      tufts=[(52, 9, 5, 2, "foliage", 5), (57, 13, 5, 2, "green", 3), (63, 21, 5, 2, "midori", 0)], seed=37)
    paint_keyaki_lobe(c, make_lobe_rows(48, 2, 21, 13, 14, jg_b), tones=(6, 5, 4, 2, 1),
                      tufts=[(41, 3, 6, 2, "foliage", 6), (44, 5, 6, 2, "moss", 5), (39, 8, 5, 2, "foliage", 5),
                             (48, 10, 5, 2, "foliage", 4), (53, 17, 6, 2, "foliage", 1)], seed=41)
    paint_keyaki_lobe(c, make_lobe_rows(48, 18, 17, 14, 15, jg_a), mat_shd="green", tones=(5, 4, 3, 1, 0),
                      tufts=[(39, 20, 5, 2, "foliage", 5), (45, 23, 6, 2, "foliage", 3), (50, 30, 8, 3, "green", 0)], seed=43)

    # Tree 2 (Mid-Left Olive-Emerald Beech — 3 stepped lobes with curved crevice against Tree 1)
    t2_top = make_lobe_rows(19, 10, 18, 11, 11, jg_a)
    carve_crown_halo(c, make_lobe_rows(25, 15, 24, 10, 10, jg_b), depth=3)
    paint_keyaki_lobe(c, make_lobe_rows(14, 16, 24, 11, 11, jg_c), mat_hi="moss", tones=(5, 4, 3, 2, 1),
                      tufts=[(6, 19, 5, 2, "moss", 5), (9, 23, 5, 2, "foliage", 5), (14, 35, 7, 2, "foliage", 1)], seed=47)
    paint_keyaki_lobe(c, make_lobe_rows(25, 15, 24, 10, 10, jg_b), mat_hi="moss", mat_shd="green", tones=(5, 4, 3, 1, 0),
                      tufts=[(19, 17, 5, 2, "moss", 5), (26, 32, 6, 3, "green", 0)], seed=53)
    paint_keyaki_lobe(c, t2_top, mat_hi="moss", tones=(5, 4, 4, 2, 1),
                      tufts=[(12, 11, 5, 2, "moss", 5), (15, 14, 6, 2, "foliage", 6), (21, 23, 6, 2, "foliage", 2)], seed=59)

    # Tree 3 (Mid-Right Cool Emerald Ash — 3 stepped lobes with curved crevice against Tree 1)
    t3_left = make_lobe_rows(70, 17, 23, 10, 11, jg_a)
    carve_crown_halo(c, t3_left, depth=3)
    paint_keyaki_lobe(c, make_lobe_rows(82, 18, 24, 10, 11, jg_b), mat_hi="green", mat_mid="green", mat_shd="midori",
                      tones=(4, 3, 2, 1, 0), tufts=[(76, 20, 5, 2, "green", 4), (84, 35, 6, 3, "midori", 0)], seed=61)
    paint_keyaki_lobe(c, t3_left, mat_mid="green", mat_shd="midori", tones=(5, 4, 2, 1, 0),
                      tufts=[(64, 19, 5, 2, "foliage", 5), (71, 33, 7, 3, "midori", 0)], seed=67)
    paint_keyaki_lobe(c, make_lobe_rows(76, 12, 18, 11, 12, jg_b), mat_mid="green", mat_shd="midori", tones=(5, 4, 3, 1, 0),
                      tufts=[(69, 13, 5, 2, "foliage", 5), (73, 16, 5, 2, "green", 4), (80, 25, 6, 2, "midori", 1)], seed=71)

    # 4. Foreground Hero Trunks & Crowns (Trees 4 & 5) separated by curved overhang crevices
    paint_trunk_and_roots(c, 30, 50, 69, 7, 10, lit_mat="cedar", shd_mat="wood", deep_shadow_h=5, knot_y=60)
    c.R(22, 50, 6, 3, "wood", 2)
    c.R(22, 50, 4, 1, "cedar", 4)
    c.R(33, 51, 6, 3, "darkwood", 1)

    paint_trunk_and_roots(c, 64, 51, 70, 7, 10, lit_mat="cha", shd_mat="wood", deep_shadow_h=5, moss_side=1, knot_y=62)
    c.R(56, 52, 6, 3, "wood", 2)
    c.R(56, 52, 4, 1, "cha", 5)
    c.R(67, 53, 6, 3, "darkwood", 1)

    t4_left = make_lobe_rows(20, 30, 22, 11, 11, jg_c)
    t4_right = make_lobe_rows(35, 31, 21, 10, 10, jg_b)
    t4_apex = make_lobe_rows(28, 24, 20, 12, 12, jg_a)
    for rows in (t4_left, t4_right, t4_apex):
        carve_crown_halo(c, rows, depth=3)
    paint_keyaki_lobe(c, t4_left, tones=(6, 5, 3, 2, 1),
                      tufts=[(12, 34, 5, 2, "foliage", 6), (15, 38, 5, 2, "foliage", 5), (20, 48, 7, 2, "foliage", 1)], seed=73)
    paint_keyaki_lobe(c, t4_right, mat_mid="green", tones=(5, 4, 3, 1, 0),
                      tufts=[(29, 33, 5, 2, "foliage", 5), (33, 38, 5, 2, "green", 3), (35, 48, 7, 3, "foliage", 0)], seed=79)
    paint_keyaki_lobe(c, t4_apex, tones=(6, 5, 4, 2, 1),
                      tufts=[(20, 25, 6, 2, "foliage", 6), (24, 28, 6, 2, "moss", 5), (18, 30, 5, 2, "foliage", 5),
                             (29, 32, 5, 2, "foliage", 4), (31, 39, 7, 2, "foliage", 1)], seed=83)

    t5_left = make_lobe_rows(59, 32, 21, 10, 10, jg_a)
    t5_right = make_lobe_rows(75, 32, 22, 10, 11, jg_b)
    t5_apex = make_lobe_rows(67, 25, 20, 12, 12, jg_b)
    for rows in (t5_left, t5_right, t5_apex):
        carve_crown_halo(c, rows, depth=3)
    paint_keyaki_lobe(c, t5_left, mat_mid="green", mat_shd="green", tones=(5, 4, 3, 1, 0),
                      tufts=[(52, 35, 5, 2, "foliage", 5), (55, 39, 5, 2, "green", 4), (60, 50, 7, 2, "green", 0)], seed=89)
    paint_keyaki_lobe(c, t5_right, mat_mid="green", mat_shd="midori", tones=(5, 4, 2, 1, 0),
                      tufts=[(69, 35, 5, 2, "foliage", 4), (76, 49, 7, 3, "midori", 0)], seed=97)
    paint_keyaki_lobe(c, t5_apex, mat_hi="moss", mat_shd="green", tones=(5, 4, 3, 2, 1),
                      tufts=[(59, 26, 6, 2, "foliage", 6), (63, 29, 6, 2, "moss", 5), (57, 31, 5, 2, "foliage", 5),
                             (69, 34, 5, 2, "foliage", 3), (70, 41, 7, 2, "green", 1)], seed=101)

    # Deep central canopy canyon cleft between Tree 4 & Tree 5
    c.R(44, 32, 6, 8, "foliage", 0)
    c.R(45, 40, 5, 6, "green", 0)

    # 5. Foreground 3/4 Mossy Boulders, Ferns, Woodland Mushroom & 2px Contact Shadow
    paint_mossy_boulder(c, 7, 65, 14, 5, 5, seed=107)
    paint_mossy_boulder(c, 74, 65, 15, 5, 6, seed=113)

    paint_fern_rosette(c, 22, 72, large=False)
    paint_fern_rosette(c, 44, 71, large=True)
    paint_fern_rosette(c, 56, 73, large=False)
    paint_fern_rosette(c, 71, 73, large=False)

    c.R(37, 73, 2, 2, "cream", 5)
    c.R(36, 71, 4, 2, "orange", 4)
    c.R(36, 71, 2, 1, "orange", 5)

    for sx, sy, sw in ((8, 75, 18), (23, 74, 17), (38, 75, 21), (56, 75, 19), (74, 76, 15)):
        c.foot_shadow(sx, sy, sw, h=2, mat="ink", t=0)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / "wf-w03-grove-deep-woodland.png"
    gen_deep_woodland_grove(ramps).save(out_path)
    print(f"Generated {out_path}")


if __name__ == "__main__":
    main()
