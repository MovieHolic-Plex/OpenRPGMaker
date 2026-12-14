#!/usr/bin/env python3
"""wf03_b09 — wild_frontier living forest ecosystem micro-batch (3 tree sprites).

OPRN v5 + Derek Yu v3.1 craft mode:
  - Multi-lobed stepped 2-5px leaf-tuft clusters (zero MaterialCanvas.blob() rings)
  - 45-deg top-left lighting & directional sel-out (zero dark rings on sunlit crowns)
  - Zero #000000, zero 1px hash confetti, solidly grounded root flares & >=2-5px forms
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
    / "tiledata/world-objects/wild_frontier/wf03_hyrule_living_forest_ecosystem/wf03_b09/pieces"
)


def paint_tuft_lobe(
    c: MaterialCanvas,
    rows: list[tuple[int, int, int]],
    *,
    mat_lit: str = "foliage",
    mat_shd: str = "foliage",
    tones: tuple[int, int, int, int, int] = (5, 4, 3, 2, 1),
    tufts: list[tuple[int, int, int, int, str, int]] | None = None,
    seed: int = 7,
) -> None:
    """Sculpt a keyaki-style stepped leaf lobe from `(y, x0, x1)` rows + inner leaf tufts."""
    if not rows:
        return
    t_hi, t_br, t_mid, t_sh, t_dp = tones
    y_min, y_max = rows[0][0], rows[-1][0]
    span_h = max(1, y_max - y_min)
    rmap = {y: (x0, x1) for y, x0, x1 in rows}

    for y, x0, x1 in rows:
        w = max(1, x1 - x0 + 1)
        ny = (y - y_min) / span_h
        abv, blw = rmap.get(y - 1), rmap.get(y + 1)
        for x in range(x0, x1 + 1):
            nx = (x - x0) / max(1, w - 1) if w > 1 else 0.5
            diag = nx * 0.46 + ny * 0.64
            if diag < 0.28:
                mat, t = mat_lit, t_hi
            elif diag < 0.50:
                mat, t = mat_lit, t_br
            elif diag < 0.72:
                mat, t = mat_lit, t_mid
            elif diag < 0.89:
                mat, t = mat_shd, t_sh
            else:
                mat, t = mat_shd, t_dp

            cm, ct = tex_cluster(x, y, mat, t, s=seed, scale=3, amt=0.25)
            if diag < 0.32:
                ct = max(t_br, min(t_hi, ct))
            elif diag > 0.86:
                ct = min(t_sh, max(t_dp, ct))

            # Directional sel-out: open sunlit top-left crown, deep bottom-right underhang
            bot_out = blw is None or x < blw[0] or x > blw[1]
            top_out = abv is None or x < abv[0] or x > abv[1]
            if bot_out and (ny > 0.52 or nx > 0.60):
                cm, ct = mat_shd, t_dp
            elif x == x1 and ny > 0.28:
                cm, ct = mat_shd, (t_dp if ny > 0.52 else t_sh)
            elif top_out and nx < 0.68:
                cm, ct = mat_lit, (t_hi if nx < 0.42 else t_br)
            elif x == x0 and ny < 0.64:
                cm, ct = mat_lit, (t_br if ny < 0.36 else t_mid)
            c.P(x, y, cm, ct)

    if tufts:
        for tx, ty, tw, th, tmat, tt in tufts:
            c.R(tx, ty, tw, th, tmat, tt)


def paint_cypress_plume(
    c: MaterialCanvas,
    cols: list[tuple[int, int, int]],
    *,
    tones: tuple[int, int, int, int, int] = (5, 4, 2, 1, 0),
    seed: int = 11,
) -> None:
    """Sculpt an upward flame-like cypress tuft plume from vertical `(x, y0, y1)` columns."""
    t_pk, t_lt, t_md, t_sh, t_dp = tones
    x0, x1 = cols[0][0], cols[-1][0]
    sw = max(1, x1 - x0)
    for x, y0, y1 in cols:
        ch = max(1, y1 - y0)
        nx = (x - x0) / sw
        for y in range(y0, y1 + 1):
            ny = (y - y0) / ch
            if nx < 0.32 and ny < 0.56:
                mat, t = "foliage", (t_pk if (nx < 0.18 and ny < 0.34) else t_lt)
            elif nx < 0.56 and ny < 0.72:
                mat, t = "green", min(4, t_md + 1)
            elif nx < 0.76 and ny < 0.84:
                mat, t = "green", t_md
            elif ny > 0.86 or nx > 0.84:
                mat, t = "green", t_dp
            else:
                mat, t = "green", t_sh
            if 0.20 < ny < 0.80 and 0 < (x - x0) < sw:
                _, ct = tex_cluster(x, y, mat, t, s=seed, scale=3, amt=0.22)
                t = max(t_sh, min(t_pk, ct))
            if y == y0 and nx <= 0.60:
                mat, t = "foliage", (t_pk if nx < 0.34 else t_lt)
            elif y >= y1 - 1 and (nx > 0.32 or y == y1):
                mat, t = "green", (t_dp if nx > 0.42 else t_sh)
            c.P(x, y, mat, t)


def paint_grounded_root_flare(
    c: MaterialCanvas,
    cx: int,
    y_collar: int,
    half_span: int,
    trunk_w: int,
) -> None:
    """Paint a solid grounded 3/4 root flare collar (zero see-through stilt gaps) + 2px shadow."""
    # Solid dark root-collar earth/bark core filling space between flaring root ridges
    for dy in range(4):
        rw = trunk_w + dy * 2 + (2 if dy >= 2 else 0)
        rx = cx - rw // 2
        c.R(rx, y_collar + dy, rw, 1, "wood", 1 if dy >= 2 else 2)

    # Left sunlit root ridge (2-3px chunky)
    for dy in range(4):
        lx = cx - trunk_w // 2 - dy - (1 if dy == 3 else 0)
        w = min(3, max(2, half_span // 2))
        c.R(lx, y_collar + dy, w, 1, "cedar", 5 if dy < 3 else 4)
        c.P(lx + w, y_collar + dy, "cedar", 3)

    # Center-front root knuckle (2-3px chunky with top-left highlight)
    c.R(cx - 1, y_collar + 1, 2, 3, "cedar", 4)
    c.P(cx - 1, y_collar + 1, "cedar", 5)
    c.R(cx + 1, y_collar + 1, 1, 3, "wood", 2)

    # Right shaded buttress root ridge (2-3px chunky)
    for dy in range(4):
        rx = cx + (trunk_w - 1) // 2 + dy
        c.R(rx - 1, y_collar + dy, 2, 1, "wood", 3 if dy < 2 else 2)
        c.P(rx + 1, y_collar + dy, "wood", 1)

    # Opaque 2px grounded contact shadow + mossy grass tufts nestled between root toes
    sx = cx - half_span
    sw = half_span * 2 + 1
    c.foot_shadow(sx, y_collar + 3, sw, h=2, mat="ink", t=0)
    c.R(cx - half_span + 2, y_collar + 3, 2, 1, "foliage", 4)
    c.R(cx - half_span + 3, y_collar + 2, 2, 1, "foliage", 5)
    c.R(cx + half_span - 3, y_collar + 3, 3, 1, "foliage", 2)


def gen_wind_cypress(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-tree-wind-cypress (32x64): Slender 3/4 coastal wind-swept columnar cypress."""
    c = MaterialCanvas(32, 64, ramps)

    # 1. Sturdy coastal cedar trunk (5px wide) + solid grounded root flare (y=48..61)
    for y in range(48, 57):
        for dx, (m, t) in enumerate(
            (("cedar", 4), ("cedar", 5), ("cedar", 3), ("wood", 2), ("wood", 1))
        ):
            c.P(13 + dx, y, "wood" if y < 51 else m, (2 if dx < 2 else 1) if y < 51 else t)
    c.R(15, 52, 1, 5, "wood", 2)
    paint_grounded_root_flare(c, cx=15, y_collar=56, half_span=7, trunk_w=5)

    # 2. Overlapping vertical cypress flame plumes (4 tiers, slight coastal wind lean right)
    # Tier 1: Lower evergreen skirt (y=36..51)
    paint_cypress_plume(c, [(17, 39, 50), (18, 38, 51), (19, 37, 51), (20, 38, 50), (21, 39, 50), (22, 41, 49), (23, 43, 48)], tones=(4, 3, 1, 1, 0), seed=13)
    paint_cypress_plume(c, [(7, 43, 48), (8, 40, 49), (9, 38, 50), (10, 36, 51), (11, 36, 51), (12, 37, 50), (13, 39, 50)], tones=(5, 4, 2, 1, 0), seed=17)
    paint_cypress_plume(c, [(12, 39, 51), (13, 37, 52), (14, 36, 52), (15, 36, 52), (16, 37, 51), (17, 39, 51), (18, 41, 50)], tones=(5, 4, 2, 1, 0), seed=19)
    # Stepped diagonal V-crevices under Tier 2 overhang
    c.R(9, 40, 4, 2, "green", 1)
    c.R(13, 41, 8, 2, "green", 0)

    # Tier 2: Lower-mid plumes (y=25..41)
    paint_cypress_plume(c, [(16, 28, 40), (17, 27, 41), (18, 26, 41), (19, 27, 40), (20, 29, 40), (21, 31, 39), (22, 33, 38)], tones=(4, 3, 1, 1, 0), seed=23)
    paint_cypress_plume(c, [(8, 32, 38), (9, 29, 39), (10, 26, 40), (11, 25, 40), (12, 26, 40), (13, 28, 39)], tones=(5, 4, 2, 1, 0), seed=29)
    paint_cypress_plume(c, [(12, 28, 40), (13, 26, 41), (14, 25, 41), (15, 25, 41), (16, 27, 40), (17, 29, 39)], tones=(5, 4, 2, 1, 0), seed=31)
    c.R(10, 28, 4, 2, "green", 1)
    c.R(14, 29, 6, 2, "green", 0)

    # Tier 3: Upper-mid wind-sculpted plumes (y=15..29)
    paint_cypress_plume(c, [(16, 17, 29), (17, 16, 29), (18, 16, 29), (19, 18, 28), (20, 20, 28), (21, 22, 27)], tones=(4, 3, 2, 1, 0), seed=37)
    paint_cypress_plume(c, [(9, 21, 27), (10, 18, 28), (11, 15, 29), (12, 15, 29), (13, 16, 28), (14, 18, 28)], tones=(5, 4, 2, 1, 0), seed=41)
    paint_cypress_plume(c, [(13, 17, 29), (14, 16, 29), (15, 16, 29), (16, 17, 28), (17, 19, 28)], tones=(5, 4, 2, 1, 0), seed=43)
    c.R(11, 17, 3, 2, "green", 1)
    c.R(14, 18, 5, 2, "green", 0)

    # Tier 4: Crown shoulder plumes + wind-tipped apex flame spire (y=3..18)
    paint_cypress_plume(c, [(10, 13, 17), (11, 10, 17), (12, 8, 18), (13, 7, 18), (14, 7, 18), (15, 8, 18), (16, 9, 17), (17, 11, 17), (18, 12, 17), (19, 14, 16)], tones=(5, 4, 2, 1, 0), seed=47)
    paint_cypress_plume(c, [(12, 7, 11), (13, 5, 11), (14, 4, 11), (15, 3, 10), (16, 3, 10), (17, 4, 9), (18, 6, 8)], tones=(5, 4, 2, 1, 0), seed=53)

    # Organic tapered 2px vertical tuft ridges & subtle shaded plume seams (no harsh black boxes)
    for hx, hy, hh in ((14, 4, 3), (12, 9, 3), (11, 16, 4), (10, 27, 4), (10, 37, 4), (14, 26, 3), (14, 37, 3)):
        c.R(hx, hy, 2, hh, "foliage", 5)
    c.R(14, 3, 2, 2, "foliage", 6)
    for sx, sy, sh in ((12, 45, 4), (16, 44, 5), (12, 33, 4), (16, 33, 4), (15, 22, 4)):
        c.R(sx, sy, 2, sh, "green", 1)
        c.P(sx + 1, sy + sh - 1, "green", 0)
    return c


def paint_spiky_durian(c: MaterialCanvas, x: int, y: int, *, bright: bool = True) -> None:
    """Paint a chunky 6x7 spiky yellow-green Hearty Durian with woody stem & 2px thorny pips."""
    c.R(x + 2, y - 2, 2, 2, "wood", 3)
    c.P(x + 2, y - 2, "cedar", 4)
    hi = ("yellow", 5 if bright else 4)
    lit = ("yellow", 4 if bright else 3)
    mid, shd, deep = ("moss", 4), ("moss", 2), ("moss", 1)

    c.R(x + 1, y, 4, 1, *lit)
    c.P(x + 1, y, *hi)
    c.P(x + 4, y, *mid)
    c.R(x, y + 1, 6, 2, *mid)
    c.R(x, y + 1, 3, 2, *lit)
    c.R(x + 1, y + 1, 2, 1, *hi)
    c.R(x + 4, y + 2, 2, 1, *shd)
    c.R(x - 1, y + 3, 7, 2, *mid)
    c.R(x - 1, y + 3, 2, 1, *hi)
    c.R(x + 1, y + 3, 2, 1, *lit)
    c.R(x + 2, y + 2, 2, 1, *hi)
    c.R(x, y + 4, 2, 1, *lit)
    c.R(x + 3, y + 3, 2, 2, *shd)
    c.R(x + 5, y + 3, 1, 2, *deep)
    c.R(x + 1, y + 5, 4, 1, *shd)
    c.P(x + 1, y + 5, *mid)
    c.P(x + 4, y + 5, *deep)
    c.R(x + 2, y + 6, 2, 1, *deep)


def gen_hearty_durian(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-tree-hearty-durian (48x48): Lush 3/4 jungle tree bearing spiky yellow-green durians."""
    c = MaterialCanvas(48, 48, ramps)

    # 1. Tropical buttressed hardwood trunk, spreading boughs & solid root collar (y=25..45)
    for y in range(27, 41):
        for dx in range(7):
            px = 20 + dx
            if y < 32:
                c.P(px, y, "wood", 2 if dx < 2 else 1)
            elif dx == 0:
                c.P(px, y, "cedar", 4)
            elif dx <= 2:
                c.P(px, y, "cedar", 5 if (dx == 1 and y > 33) else 4)
            elif dx <= 4:
                c.P(px, y, "wood", 3)
            else:
                c.P(px, y, "wood", 2 if dx == 5 else 1)
    c.R(23, 34, 2, 6, "wood", 2)
    c.R(25, 32, 2, 8, "wood", 1)
    for i in range(6):
        c.R(14 + i, 25 + i // 2, 4, 3, "wood", 2 if i < 3 else 1)
        c.R(26 + i, 25 + i // 2, 4, 3, "wood", 1)
    paint_grounded_root_flare(c, cx=23, y_collar=40, half_span=10, trunk_w=7)

    # 2. Deep under-canopy shadow vault framing the hanging durians
    paint_tuft_lobe(
        c,
        [(18, 7, 40), (19, 5, 42), (20, 5, 43), (21, 6, 43), (22, 6, 42), (23, 7, 41), (24, 9, 39), (25, 11, 37), (26, 14, 34), (27, 17, 31)],
        mat_lit="green", mat_shd="foliage", tones=(2, 1, 1, 0, 0), seed=61,
    )

    # 3. 7 overlapping keyaki-style tropical foliage lobes with jagged 2-4px leaf-paddle edges
    # Lower-left bough lobe
    paint_tuft_lobe(
        c,
        [(14, 6, 15), (15, 4, 17), (16, 3, 18), (17, 2, 19), (18, 2, 18), (19, 3, 18), (20, 2, 17), (21, 3, 16), (22, 5, 15), (23, 7, 13)],
        tones=(5, 4, 3, 2, 1),
        tufts=[(4, 15, 4, 2, "foliage", 5), (6, 14, 3, 1, "foliage", 6), (5, 18, 4, 2, "foliage", 4), (11, 21, 5, 2, "foliage", 1)],
        seed=67,
    )
    # Lower-right shaded jungle bough lobe
    paint_tuft_lobe(
        c,
        [(15, 31, 40), (16, 30, 42), (17, 29, 44), (18, 30, 45), (19, 29, 45), (20, 30, 44), (21, 31, 45), (22, 31, 43), (23, 33, 41), (24, 35, 39)],
        mat_lit="foliage", mat_shd="green", tones=(4, 3, 2, 1, 0),
        tufts=[(32, 16, 4, 2, "foliage", 4), (35, 18, 4, 2, "foliage", 3)],
        seed=71,
    )
    # Upper-right flank lobe (jagged stepped outer leaf tips)
    paint_tuft_lobe(
        c,
        [(6, 26, 33), (7, 24, 36), (8, 23, 38), (9, 22, 40), (10, 23, 42), (11, 22, 41), (12, 23, 43), (13, 24, 42), (14, 25, 41), (15, 27, 39), (16, 29, 36)],
        tones=(5, 4, 3, 2, 1),
        tufts=[(26, 7, 5, 2, "foliage", 5), (30, 9, 4, 2, "foliage", 4), (27, 14, 6, 2, "foliage", 1), (36, 13, 5, 2, "green", 0)],
        seed=73,
    )
    # Upper-left sunlit shoulder lobe
    paint_tuft_lobe(
        c,
        [(5, 11, 19), (6, 9, 21), (7, 7, 22), (8, 6, 23), (9, 5, 23), (10, 6, 22), (11, 5, 22), (12, 6, 21), (13, 7, 19), (14, 9, 17)],
        tones=(6, 5, 4, 2, 1),
        tufts=[(9, 6, 5, 2, "foliage", 6), (7, 8, 4, 2, "foliage", 6), (11, 10, 4, 2, "foliage", 5), (14, 12, 6, 2, "foliage", 1)],
        seed=79,
    )
    # Mid-left & mid-right twin front clusters (replaces single wide oval pancake!)
    paint_tuft_lobe(
        c,
        [(11, 14, 23), (12, 12, 25), (13, 11, 26), (14, 11, 26), (15, 12, 25), (16, 12, 25), (17, 13, 24), (18, 15, 22), (19, 17, 21)],
        tones=(5, 4, 3, 2, 1),
        tufts=[(14, 12, 5, 2, "foliage", 5), (13, 14, 4, 2, "foliage", 5), (17, 17, 6, 2, "foliage", 1)],
        seed=83,
    )
    paint_tuft_lobe(
        c,
        [(12, 24, 32), (13, 23, 34), (14, 22, 35), (15, 22, 36), (16, 23, 35), (17, 24, 34), (18, 25, 33), (19, 27, 31)],
        tones=(5, 4, 3, 2, 1),
        tufts=[(25, 13, 4, 2, "foliage", 5), (27, 15, 4, 2, "foliage", 4), (25, 18, 6, 2, "green", 0)],
        seed=85,
    )
    # Top apex sunlit crown lobe (stepped keyaki leaf crown, y=2..11)
    paint_tuft_lobe(
        c,
        [(2, 19, 25), (3, 16, 28), (4, 14, 30), (5, 15, 31), (6, 13, 31), (7, 14, 30), (8, 15, 29), (9, 16, 28), (10, 18, 26)],
        tones=(6, 5, 4, 3, 1),
        tufts=[(18, 3, 5, 2, "foliage", 6), (15, 5, 5, 2, "foliage", 6), (22, 5, 4, 2, "foliage", 5), (18, 9, 7, 2, "foliage", 2)],
        seed=89,
    )

    # 4. Three chunky spiky yellow-green Hearty Durians under the boughs (staggered Y-depth)
    paint_spiky_durian(c, 19, 22, bright=False)
    paint_spiky_durian(c, 10, 25, bright=True)
    paint_spiky_durian(c, 30, 25, bright=True)
    c.R(11, 22, 4, 2, "foliage", 2)
    c.R(19, 19, 5, 2, "foliage", 2)
    c.R(30, 22, 5, 2, "foliage", 1)
    return c


def gen_meadow_sapling(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-tree-meadow-sapling (32x32): Cheerful 3/4 young two-lobe oak sapling with root flare."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Young oak trunk (4px thick) + right branch arm + solid exposed root flare (y=15..29)
    for y in range(16, 25):
        for dx, (m, t) in enumerate((("cedar", 5), ("cedar", 4), ("wood", 3), ("wood", 1))):
            c.P(14 + dx, y, "wood" if y < 19 else m, (2 if dx == 0 else 1) if y < 19 else t)
    # 2px side branch reaching smoothly up-right into secondary lobe
    c.R(17, 18, 3, 2, "wood", 2)
    c.R(17, 18, 2, 1, "cedar", 4)
    c.R(19, 17, 2, 2, "wood", 1)
    paint_grounded_root_flare(c, cx=15, y_collar=24, half_span=6, trunk_w=4)

    # 2. Lobe B (Lower-right secondary oak lobe, y=9..19, x=14..27 — scalloped stepped tufts)
    paint_tuft_lobe(
        c,
        [(9, 19, 23), (10, 17, 25), (11, 16, 26), (12, 15, 27), (13, 15, 26), (14, 14, 28), (15, 14, 27), (16, 15, 27), (17, 15, 26), (18, 17, 24), (19, 19, 23)],
        tones=(5, 4, 3, 2, 1),
        tufts=[
            (19, 10, 4, 2, "foliage", 5),
            (20, 9, 3, 1, "foliage", 6),
            (21, 12, 4, 2, "foliage", 4),
            (15, 13, 4, 4, "foliage", 1),  # Deep overlap crease cast by upper-left Lobe A
            (23, 16, 4, 2, "green", 0),
        ],
        seed=97,
    )

    # 3. Lobe A (Upper-left primary sunlit oak lobe, y=2..15, x=4..21 — distinct scalloped tufts)
    paint_tuft_lobe(
        c,
        [(3, 10, 15), (4, 8, 17), (5, 6, 19), (6, 5, 20), (7, 6, 20), (8, 4, 21), (9, 4, 20), (10, 5, 20), (11, 4, 19), (12, 5, 19), (13, 6, 18), (14, 8, 16), (15, 10, 14)],
        tones=(6, 5, 4, 2, 1),
        tufts=[
            (9, 4, 5, 2, "foliage", 6),
            (6, 6, 5, 2, "foliage", 6),
            (5, 8, 4, 2, "foliage", 5),
            (12, 7, 4, 2, "foliage", 5),
            (10, 10, 4, 2, "foliage", 4),
            (15, 11, 5, 2, "foliage", 1),
            (10, 13, 5, 2, "foliage", 1),
        ],
        seed=101,
    )
    # Fresh spring top sprout leaf tip
    c.R(11, 2, 3, 1, "foliage", 6)
    c.R(10, 3, 4, 1, "foliage", 6)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "wf-w03-tree-wind-cypress": gen_wind_cypress,
        "wf-w03-tree-hearty-durian": gen_hearty_durian,
        "wf-w03-tree-meadow-sapling": gen_meadow_sapling,
    }
    for sprite_id, builder in targets.items():
        canvas = builder(ramps)
        canvas.save(OUT_DIR / f"{sprite_id}.png")
        print(f"Generated {sprite_id}.png ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
