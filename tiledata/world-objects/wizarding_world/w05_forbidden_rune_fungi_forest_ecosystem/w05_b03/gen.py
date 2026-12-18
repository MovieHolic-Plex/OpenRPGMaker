#!/usr/bin/env python3
"""w05_b03 generator: 8 palette-locked 3/4 Forbidden Forest sprites for Wizarding World (W05).

Items:
  1. wz-w05-rock-floating-rune-stone   (48x48, 3x3)
  2. wz-w05-log-potion-mushroom        (48x32, 3x2)
  3. wz-w05-stump-cauldron-nook        (32x32, 2x2)
  4. wz-w05-water-unicorn-spring       (64x48, 4x3)
  5. wz-w05-water-potion-brook         (48x32, 3x2)
  6. wz-w05-ruin-floating-lantern-post (32x48, 2x3)
  7. wz-w05-craft-wizard-campfire      (32x32, 2x2)
  8. wz-w05-fungi-fairy-ring-glow      (32x32, 2x2)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ── Shared 3/4 Sculpting Helpers (OPRN v5 + Derek Yu v3.1) ──────────────────


def block_cluster(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped >=2px chamfered pixel cluster (zero 1px salt-and-pepper confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and ((dx == 0 and dy == 0) or (dx == w - 1 and dy == h - 1)):
                continue
            c.P(x + dx, y + dy, mat, t)


def paint_rows(c: MaterialCanvas, x0: int, y0: int, rows: list[str], legend: dict[str, tuple[str, int]]) -> None:
    """Stamp an explicit character->(material, tone) pixel cluster grid."""
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                mat, tone = legend[ch]
                c.P(x0 + dx, y0 + dy, mat, tone)


def sculpt_rock_mass(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    mat: str = "stone",
    *,
    tt: int = 4,
    ft: int = 2,
    seed: int = 1,
) -> None:
    """Sculpt a stepped 3/4 faceted boulder mass with clear horizontal top plane, bevel, and strata."""
    n = c.ramp_len(mat)
    hi = min(n - 1, tt + 1)
    sh = max(0, ft - 1)
    dp = max(0, ft - 2)

    for dy in range(top_h):
        inset = 2 if (dy == 0 and w >= 9) else (1 if (dy in (0, top_h - 1) and w >= 5) else 0)
        rw = max(2, w - inset * 2)
        c.F(
            x + inset,
            y + dy,
            rw,
            1,
            lambda wx, wy, lx, ly: tex_cluster(wx, wy, mat, tt, s=seed + 13, scale=3, amt=0.34),
        )

    if w >= 5 and top_h >= 2:
        block_cluster(c, x + 1, y + 1, max(2, (w * 3) // 5), max(2, top_h // 2), mat, hi)
    c.HL(x + 1, y + top_h - 1, max(2, w - 3), mat, hi)

    for dy in range(front_h):
        inset_l = 1 if (dy == front_h - 1 and w >= 6) else 0
        inset_r = 1 if (dy >= front_h - 2 and w >= 7) else 0
        rw = max(2, w - inset_l - inset_r)
        base_t = sh if dy >= front_h - 2 else ft
        c.F(
            x + inset_l,
            y + top_h + dy,
            rw,
            1,
            lambda wx, wy, lx, ly, bt=base_t: tex_cluster(
                wx, wy, mat, bt if lx < (rw * 2) // 3 else max(0, bt - 1), s=seed + 31, scale=3, amt=0.36
            ),
        )

    if front_h >= 2:
        c.HL(x + 1, y + top_h, max(2, w - 2), mat, sh)
        r_w = max(2, w // 4)
        c.R(x + w - r_w - 1, y + top_h + 1, r_w, max(2, front_h - 2), mat, dp)


def paint_moss_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, bright: bool = True) -> None:
    """Paint a stepped multi-lobed 3/4 velvet moss cushion with overhanging lip shadow."""
    lw = max(2, (w * 3) // 5)
    rw = max(2, w - lw // 2)
    block_cluster(c, x, y, lw, h, "moss", 2)
    block_cluster(c, x + w - rw, y + (1 if h >= 3 else 0), rw, max(2, h - (1 if h >= 4 else 0)), "foliage", 2)
    if w >= 4 and h >= 2:
        block_cluster(c, x + 1, y, max(2, lw - 1), max(2, h - 1), "moss", 3)
        block_cluster(c, x + w - rw, y + (1 if h >= 3 else 0), max(2, rw - 1), max(2, h - 1), "foliage", 3)
    if bright:
        block_cluster(c, x + 1, y, max(2, lw - 2), max(2, h // 2 + 1), "moss", 4)
        c.R(x + 1, y, max(2, w // 3), 2, "moss", 5)
    c.HL(x + 1, y + h, max(2, lw - 1), "foliage", 1)


def paint_stalk(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str = "cream", under_t: int = 1) -> None:
    """Chunky 2-4px 3/4 mushroom stalk with lit left edge and under-cap cast crease."""
    n = c.ramp_len(mat)
    for dy in range(h):
        for dx in range(w):
            if dy == 0:
                t = under_t if dx > 0 else min(n - 1, under_t + 1)
            elif dx == 0:
                t = min(n - 1, 5 if dy < h - 1 else 4)
            elif dx == w - 1:
                t = 1 if dy > 1 else 0
            else:
                t = min(n - 1, 4 if (dx == 1 and w >= 4) else 3)
            c.P(x + dx, y + dy, mat, max(0, t))


def cleanup_and_selout(
    c: MaterialCanvas,
    *,
    skip_mats: tuple[str, ...] = ("ink", "yellow", "orange", "teal", "glass"),
    shadow_y_start: int | None = None,
) -> None:
    """Eliminate isolated 1px confetti and apply Derek Yu v3.1 top-left-open selective outlining."""
    sh_y = c.h if shadow_y_start is None else shadow_y_start
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in ("ink",):
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) == 4 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    cy_mid = c.h * 0.52
    for y in range(min(c.h, sh_y)):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] in skip_mats:
                continue
            mat, tone = cur
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or (y + 1 < sh_y and snap[y + 1][x] is None)
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if dn_e and not up_e:
                c.P(x, y, mat, min(tone, 0 if y >= sh_y - 3 else 1))
            elif rt_e and not up_e and y >= cy_mid - 2:
                c.P(x, y, mat, min(tone, 1))
            elif rt_e and not up_e:
                c.P(x, y, mat, min(tone, max(1, tone - 1)))


# ── 1. wz-w05-rock-floating-rune-stone (48x48) ──────────────────────────────


def build_rock_floating_rune_stone(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 mossy granite boulder split by a glowing cyan arcane crystal fissure (occupies all 9 16x16 cells)."""
    c = MaterialCanvas(48, 48, ramps)

    # Cohesive 3/4 granite boulder base saddle uniting left & right halves at bottom-front (so it reads as ONE split boulder!)
    sculpt_rock_mass(c, 7, 26, 34, 6, 12, "pavement", tt=4, ft=2, seed=15)

    # Massive asymmetric cleaved 3/4 granite lobes (chamfered organic boulder silhouette, broad 3/4 top planes)
    sculpt_rock_mass(c, 5, 9, 19, 8, 17, "stone", tt=5, ft=3, seed=23)
    sculpt_rock_mass(c, 25, 11, 18, 7, 16, "flagstone", tt=4, ft=2, seed=31)
    sculpt_rock_mass(c, 3, 19, 17, 6, 16, "stone", tt=4, ft=3, seed=43)
    sculpt_rock_mass(c, 28, 21, 17, 6, 15, "stone", tt=4, ft=2, seed=57)

    # Chamfer outer top boulder corners so silhouette is rugged granite, never rectangular blocks
    for px, py in ((5, 9), (6, 9), (5, 10), (41, 11), (42, 11), (42, 12), (3, 19), (44, 21)):
        c.P(px, py, None)

    # Oblique jagged diagonal arcane crystal fissure splitting from upper-left-center (x=19, y=10) to lower-right-center (x=26, y=38)
    for y in range(10, 39):
        prog = (y - 10) / 28.0
        cx = int(round(19 + prog * 7 + math.sin(y * 0.45) * 1.3))
        w_fiss = 5 if 14 <= y <= 31 else (4 if y < 35 else 3)
        x0 = cx - w_fiss // 2
        c.P(x0 - 2, y, "pavement", 1)
        c.P(x0 - 1, y, "blue", 2)
        c.R(x0, y, w_fiss, 1, "blue", 3 if (y // 2) % 2 == 0 else 4)
        if w_fiss >= 4:
            c.R(x0 + 1, y, w_fiss - 2, 1, "teal", 5 if (y // 3) % 2 == 0 else 4)
            c.P(x0 + 1, y, "glass", 6)
        c.P(x0 + w_fiss, y, "stone", 1)
        c.P(x0 + w_fiss + 1, y, "teal", 3 if y < 30 else 2)

    # Angled 3/4 faceted arcane crystal shards jutting out of the diagonal fissure
    for kx, ky, kw, kh, m_hi in ((18, 8, 5, 7, "glass"), (21, 15, 5, 7, "teal"), (22, 23, 5, 7, "glass")):
        block_cluster(c, kx, ky, kw, kh, "teal", 4)
        c.R(kx, ky, 2, kh - 2, m_hi, 6 if m_hi == "glass" else 5)
        c.VL(kx + kw - 1, ky + 2, kh - 2, "blue", 3)

    # Hovering levitating rune stone fragment & crystal motes above upper cleft (occupying top row cells 0,1,2)
    c.R(13, 3, 6, 2, "stone", 6)
    c.R(12, 5, 7, 2, "stone", 4)
    c.HL(13, 7, 5, "teal", 5)
    c.R(25, 2, 5, 2, "stone", 5)
    c.R(25, 4, 4, 2, "teal", 5)
    c.P(26, 4, "glass", 6)
    c.R(34, 5, 3, 2, "teal", 5)
    c.P(34, 5, "glass", 6)

    # Carved glowing cyan arcane rune sigil etched into front-left granite face (x=8..15, y=22..29)
    rune_rows = [
        "..gTTb..",
        ".gT..Tb.",
        ".gTTTTb.",
        "..bTTb..",
        ".gT..Tb.",
        ".gTT..b.",
    ]
    paint_rows(c, 8, 22, rune_rows, {"g": ("glass", 6), "T": ("teal", 5), "b": ("blue", 3)})

    # Lush velvet Forbidden Forest moss blankets & root ferns crowning shoulders & grounded base
    paint_moss_pad(c, 6, 8, 12, 5, bright=True)
    paint_moss_pad(c, 28, 10, 12, 5, bright=True)
    paint_moss_pad(c, 4, 18, 9, 4, bright=True)
    paint_moss_pad(c, 33, 20, 10, 4, bright=False)
    paint_moss_pad(c, 5, 36, 11, 5, bright=True)
    paint_moss_pad(c, 32, 36, 11, 5, bright=False)

    cleanup_and_selout(c, shadow_y_start=41)
    c.foot_shadow(5, 41, 38, h=2, mat="ink", t=0)
    c.HL(11, 43, 26, "ink", 1)
    return c


# ── 2. wz-w05-log-potion-mushroom (48x32) ───────────────────────────────────


def build_log_potion_mushroom(ramps: PaletteRamps) -> MaterialCanvas:
    """Fallen 3/4 hollow oak log sprouting red, gold, and cyan potion mushrooms."""
    c = MaterialCanvas(48, 32, ramps)

    # Back woodland fern tufts behind the fallen oak log
    paint_moss_pad(c, 10, 7, 9, 4, bright=True)
    paint_moss_pad(c, 33, 8, 9, 4, bright=False)

    # Grounded 2px contact shadow beneath fallen log
    c.R(5, 27, 38, 2, "ink", 0)
    c.R(9, 29, 30, 1, "ink", 1)

    # Main 3/4 fallen gnarled oak log cylinder (x=7..43, gently angled: left y=12..27 -> right y=10..25)
    for x in range(8, 44):
        y_off = 0 if x < 22 else (-1 if x < 35 else -2)
        yt = 12 + y_off
        plate = ((x // 4) + 1) % 3
        # Broad 3/4 sunlit top bark plane (6px tall!)
        c.P(x, yt, "wood", 4)
        c.P(x, yt + 1, "cedar" if plate == 0 else "wood", 5)
        c.P(x, yt + 2, "wood", 5 if x < 32 else 4)
        c.P(x, yt + 3, "cedar", 5 if plate != 2 else 4)
        c.P(x, yt + 4, "cedar", 6 if (x % 7 < 4 and x < 34) else 4)
        c.P(x, yt + 5, "wood", 4)
        # Shaded curving front oak bark wall (9px tall with stepped longitudinal bark furrows)
        c.P(x, yt + 6, "wood", 2)
        c.P(x, yt + 7, "wood", 3 if plate == 0 else 2)
        c.P(x, yt + 8, "wood", 3 if plate == 1 else 2)
        c.P(x, yt + 9, "darkwood" if (x // 3) % 4 == 0 else "wood", 2)
        c.P(x, yt + 10, "wood", 2 if plate == 0 else 1)
        c.P(x, yt + 11, "darkwood", 2)
        c.P(x, yt + 12, "darkwood", 1)
        c.P(x, yt + 13, "darkwood", 1 if x < 26 else 0)
        c.P(x, yt + 14, "darkwood", 0)

    # Broken splintered right butt end (x=41..45, y=10..23)
    block_cluster(c, 41, 11, 4, 4, "cedar", 4)
    block_cluster(c, 42, 15, 4, 5, "wood", 2)
    block_cluster(c, 41, 19, 3, 4, "darkwood", 1)

    # Prominent 3/4 elliptical hollow oak end opening on left (x=3..12, y=12..27)
    hollow_rows = [
        "..bbbbbb..",
        ".bWWWWWWc.",
        "bWWssssLLc",
        "bWsddddsLc",
        "bWsdiiisLd",
        "bWsdiiTTLd",
        "bWLdiiGgLd",
        "bWLLdddLLd",
        ".cLLLLLLd.",
        "..dddddd..",
    ]
    hollow_leg = {
        "b": ("wood", 5),
        "c": ("wood", 3),
        "d": ("darkwood", 2),
        "W": ("cream", 5),
        "L": ("cedar", 4),
        "s": ("darkwood", 1),
        "i": ("ink", 0),
        "T": ("teal", 5),   # tiny glowing cyan mushroom cap inside hollow!
        "G": ("glass", 6),
        "g": ("teal", 3),
    }
    paint_rows(c, 3, 14, hollow_rows, hollow_leg)

    # Lush emerald moss saddles blanketing the 3/4 top bark plane
    paint_moss_pad(c, 13, 10, 12, 5, bright=True)
    paint_moss_pad(c, 26, 9, 13, 5, bright=True)
    paint_moss_pad(c, 18, 23, 9, 4, bright=True)

    # Cluster A (Left-center): Crimson-red spotted potion toadstools (x=12..22, y=3..13)
    paint_stalk(c, 16, 8, 3, 5, "cream")
    red_cap = [
        "..WWWRRRR..",
        ".WRRRRRWWm.",
        "WRRRRRmmWWd",
        "RRRRmmmmddk",
        ".ddkkkkkkk.",
    ]
    paint_rows(
        c,
        12,
        4,
        red_cap,
        {"W": ("cream", 6), "R": ("red", 5), "m": ("red", 4), "d": ("red", 2), "k": ("red", 1)},
    )
    paint_stalk(c, 12, 11, 2, 3, "cream")
    c.R(10, 9, 5, 2, "red", 4)
    c.R(10, 8, 3, 2, "red", 5)
    c.R(12, 8, 2, 1, "cream", 6)

    # Cluster B (Upper-center): Luminous golden-amber potion bell mushrooms (x=23..32, y=1..12)
    paint_stalk(c, 26, 6, 3, 6, "cream")
    gold_cap = [
        "...YYYooo..",
        "..YYYYoooo.",
        ".YYYYooOOOd",
        "YYYYooOOOdk",
        ".ooooOOddk.",
    ]
    paint_rows(
        c,
        22,
        2,
        gold_cap,
        {"Y": ("yellow", 5), "o": ("yellow", 4), "O": ("orange", 4), "d": ("orange", 2), "k": ("orange", 1)},
    )
    paint_stalk(c, 31, 9, 2, 3, "cream")
    c.R(29, 6, 5, 3, "yellow", 4)
    c.R(29, 6, 3, 2, "yellow", 5)
    c.HL(30, 8, 4, "orange", 3)

    # Cluster C (Right-front): Glowing cyan-azure mana mushrooms sprouting from bark shelf (x=33..43, y=5..20)
    paint_stalk(c, 36, 10, 3, 5, "coolwhite")
    cyan_cap = [
        "..GGGTTTT..",
        ".GGGTTTTbb.",
        "GGGTTTbbbbB",
        ".TTTTbbbbB.",
    ]
    paint_rows(
        c,
        32,
        6,
        cyan_cap,
        {"G": ("glass", 6), "T": ("teal", 5), "b": ("teal", 3), "B": ("blue", 3)},
    )
    # Tiered glowing cyan shelf mushrooms on front-right bark + foreground clover
    c.R(33, 17, 6, 2, "glass", 6)
    c.R(32, 18, 7, 2, "teal", 4)
    c.HL(33, 20, 5, "blue", 2)
    c.R(28, 20, 5, 2, "teal", 5)
    c.HL(28, 22, 5, "blue", 3)

    block_cluster(c, 6, 25, 6, 3, "foliage", 4)
    c.R(7, 25, 3, 2, "foliage", 5)
    block_cluster(c, 36, 24, 7, 3, "foliage", 3)
    c.R(37, 24, 4, 2, "moss", 4)

    cleanup_and_selout(c, shadow_y_start=27)
    return c


# ── 3. wz-w05-stump-cauldron-nook (32x32) ───────────────────────────────────


def build_stump_cauldron_nook(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 wide mossy stump holding a glowing teal potion flask and open spellbook."""
    c = MaterialCanvas(32, 32, ramps)

    # Grounded 2px contact shadow under spreading oak roots (stepped ink[0]/ink[1] penumbra)
    c.R(4, 28, 11, 2, "ink", 0)
    c.R(17, 28, 11, 2, "ink", 0)
    c.R(9, 29, 14, 1, "ink", 1)
    c.R(2, 27, 4, 2, "ink", 0)
    c.R(26, 27, 4, 2, "ink", 0)

    # Cylindrical gnarled bark body & 5 root buttresses (x=2..29, y=13..28) with stepped bark plates
    c.F(
        5,
        13,
        23,
        14,
        lambda wx, wy, lx, ly: (
            ("wood", 5 if (wy // 3 + lx) % 3 != 0 else 4)
            if lx < 4
            else ("wood", 4 if (wy // 4 + lx) % 2 == 0 else 3)
            if lx < 8
            else ("wood", 2)
            if lx < 10
            else ("wood", 3 if (wy // 3) % 2 == 0 else 4)
            if lx < 14
            else ("darkwood", 2)
            if lx < 16
            else ("wood", 2 if (wy // 3) % 2 == 0 else 1)
            if lx < 20
            else ("darkwood", 1)
        ),
    )

    # Flaring 3D root toes
    block_cluster(c, 2, 23, 5, 5, "wood", 4)
    c.R(2, 23, 3, 3, "wood", 5)
    block_cluster(c, 8, 25, 5, 4, "wood", 4)
    block_cluster(c, 15, 25, 5, 4, "wood", 3)
    block_cluster(c, 21, 25, 5, 4, "wood", 2)
    block_cluster(c, 25, 23, 5, 5, "darkwood", 1)

    # Broad 3/4 flat-topped cut oak table (y=7..18, 12px deep = 43% visible top plane!)
    top_rows = [
        "......bbbbbbbbbbbb......",
        "....bbWWWWWWWWWWWWcc....",
        "..bbWWWWWWWWWWWWWWLLcc..",
        ".bWWWWWWMMMMMMMMLLLLLLd.",
        "bWWWWWWMMMMMMMMMMLLLLLLd",
        "bWWWWWWMMMMMMMMMMLLLLLLd",
        "bWWWWWWMMMMMMMMMMLLLLLLd",
        ".cWWWWWWMMMMMMMMLLLLLLd.",
        ".cLLLLLLLLMMMMLLLLLLLLd.",
        "..ccLLLLLLLLLLLLLLLLdd..",
        "....ccBBBBBBBBBBBBdd....",
        "......ssssssssssss......",
    ]
    paint_rows(
        c,
        4,
        7,
        top_rows,
        {
            "b": ("wood", 5),
            "c": ("wood", 4),
            "d": ("wood", 2),
            "s": ("darkwood", 1),
            "W": ("cedar", 6),
            "L": ("cedar", 5),
            "M": ("cedar", 4),
            "B": ("cream", 5),
        },
    )

    # Teal arcane bounce light cast across left cut-wood table around flask + wood ring grain
    c.R(12, 11, 4, 2, "cedar", 3)
    block_cluster(c, 6, 11, 8, 4, "teal", 3)
    c.HL(7, 14, 7, "wood", 2)  # flask contact shadow

    # Glowing Teal Alchemist Potion Flask (left-back of stump table: x=6..14, y=2..14)
    flask_rows = [
        "...ccc...",  # y=2 cork stopper top
        "...CCk...",  # y=3 cork body
        "..gGGGg..",  # y=4 flared glass lip
        "...gTg...",  # y=5 narrow glass neck
        "..gWGTTb.",  # y=6 upper glass bulb shoulder
        ".gWWGTTTb",  # y=7 specular glass + glowing teal meniscus
        ".gWTTTTBb",  # y=8 bright bubbling teal potion
        ".gGTTTBBb",  # y=9
        ".gTTTBBBb",  # y=10 rich teal-azure liquid depth
        "..bTTBBd.",  # y=11 rounded flask base
        "...dddd..",  # y=12 glass base seat
    ]
    paint_rows(
        c,
        6,
        2,
        flask_rows,
        {
            "c": ("cedar", 6),
            "C": ("cedar", 4),
            "k": ("wood", 2),
            "g": ("glass", 5),
            "G": ("glass", 6),
            "W": ("white", 6),
            "T": ("teal", 5),
            "B": ("blue", 4),
            "b": ("teal", 3),
            "d": ("blue", 2),
        },
    )

    # Open 3/4 Wizard Spellbook resting on right half of stump table (x=15..26, y=8..16)
    book_rows = [
        ".mmmm..mmmm.",  # y=8 leather upper edge
        "mWWWWkmPPPPm",  # y=9 angled 3/4 left & right parchment pages + spine crease 'k'
        "mWrrWkmPbbPm",  # y=10 arcane red diagram & blue rune script lines
        "mWWWWkmPPPPm",  # y=11
        "mWbbWkmPbbPm",  # y=12 rune lines
        "mWWWWkmPPPPm",  # y=13 page fore-edge
        "mccccYYddddm",  # y=14 thick page block + golden bookmark ribbon 'YY'
        ".kkkkYYmmmm.",  # y=15 leather cover lip + hanging gold ribbon
    ]
    paint_rows(
        c,
        15,
        8,
        book_rows,
        {
            "m": ("maple", 3),
            "k": ("maple", 1),
            "W": ("cream", 6),
            "P": ("cream", 5),
            "c": ("cream", 3),
            "d": ("kinari", 2),
            "r": ("red", 4),
            "b": ("blue", 3),
            "Y": ("yellow", 5),
        },
    )

    # Velvet moss cushions & tiny glowing cyan sprout on stump shoulder & roots
    paint_moss_pad(c, 3, 16, 7, 5, bright=True)
    paint_moss_pad(c, 22, 19, 6, 4, bright=False)
    c.R(12, 23, 4, 3, "foliage", 4)
    c.R(12, 23, 2, 2, "moss", 5)

    cleanup_and_selout(c, shadow_y_start=27)
    return c


# ── 4. wz-w05-water-unicorn-spring (64x48) ──────────────────────────────────


def build_water_unicorn_spring(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 carved moonstone forest basin brimming with shimmering azure-and-cyan spring water."""
    c = MaterialCanvas(64, 48, ramps)

    # Flanking mossy forest sanctuary boulders & lush fern cushions framing the moonstone shrine
    sculpt_rock_mass(c, 4, 14, 14, 6, 12, "stone", tt=5, ft=3, seed=17)
    sculpt_rock_mass(c, 46, 15, 14, 6, 12, "pavement", tt=4, ft=2, seed=29)
    paint_moss_pad(c, 5, 13, 11, 5, bright=True)
    paint_moss_pad(c, 48, 14, 11, 5, bright=False)

    # Outer 3/4 elliptical carved moonstone terraced basin body (cx=32, cy=28, rx=25, ry=13)
    for y in range(15, 44):
        for x in range(7, 57):
            nx = (x - 31.5) / 24.5
            ny = (y - 27.5) / 12.5
            d = nx * nx + ny * ny
            if d <= 1.08 or (y >= 28 and nx * nx + ((y - 31.5) / 12.5) ** 2 <= 1.05):
                # Outer carved moonstone masonry wall & sunlit 3/4 rim
                if y < 29 and d <= 1.08:
                    t = 5 if nx < -0.15 else (4 if nx < 0.35 else 3)
                    c.P(x, y, "coolwhite", t)
                else:
                    # Front carved fluted moonstone wall (y=29..43)
                    flute = ((x - 8) // 4) % 3
                    if nx < -0.35:
                        mat, t = "coolwhite", (4 if flute != 2 else 3)
                    elif nx < 0.30:
                        mat, t = "coolwhite", (3 if flute == 0 else 2)
                    else:
                        mat, t = "kawara", (3 if flute == 0 else 2)
                    if y >= 41:
                        mat, t = "kawara", (2 if nx < 0.1 else 1)
                    c.P(x, y, mat, t)

    # Sunlit 1px white bevel along top-left & front rim of moonstone basin
    for x in range(11, 53):
        nx = (x - 31.5) / 21.0
        if abs(nx) <= 1.0:
            y_front = int(round(27.5 + 10.5 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            c.P(x, y_front, "white", 6 if nx < 0.25 else 5)
            c.P(x, y_front + 1, "kawara", 2)

    # Recessed inner moonstone wall thickness (3px visible back wall above water!) + shimmering azure-cyan pool
    for y in range(17, 37):
        for x in range(11, 53):
            nx = (x - 31.5) / 20.5
            ny = (y - 26.8) / 9.4
            if nx * nx + ny * ny > 1.0:
                continue
            # Upper 3px inside the basin ellipse = visible carved inner stone back wall!
            ny_water = (y - 28.2) / 8.0
            if nx * nx + ny_water * ny_water > 1.0 and y < 28:
                c.P(x, y, "kawara", 2 if nx < 0.15 else 3)
                continue
            # Shimmering multi-tone azure & cyan spring water!
            ring = math.sqrt(nx * nx + ny_water * ny_water)
            band = ((x // 4) + (y // 2)) % 4
            if ring > 0.82:
                c.P(x, y, "teal" if band < 2 else "glass", 5 if nx < 0.3 else 4)
            elif ring < 0.34:
                c.P(x, y, "teal" if band != 0 else "glass", 5 if band == 1 else 4)
            elif ny_water < -0.25:
                c.P(x, y, "blue", 3 if band != 2 else 4)
            else:
                c.P(x, y, "blue" if band < 2 else "teal", 4)

    # Crisp horizontal water specular glints & concentric fountain ripples (>=2px clusters)
    for rx, ry, rw, mat, t in (
        (17, 23, 6, "glass", 6),
        (26, 22, 11, "glass", 6),
        (39, 24, 6, "teal", 5),
        (15, 28, 7, "teal", 5),
        (25, 29, 13, "glass", 5),
        (28, 30, 7, "white", 6),
        (40, 29, 7, "teal", 4),
        (22, 33, 9, "glass", 6),
        (34, 33, 6, "blue", 5),
    ):
        c.R(rx, ry, rw, 2 if rw >= 9 else 1, mat, t)

    # Elevated Back Moonstone Sanctuary Stele & Twin Silver-Cyan Waterfall Spouts (x=20..43, y=2..21)
    # 3/4 stepped moonstone altar backpiece
    c.box3(20, 6, 24, 5, 11, "coolwhite", tt=5, ft=3, seed=41)
    c.box3(25, 2, 14, 4, 7, "coolwhite", tt=5, ft=4, seed=53)
    c.R(26, 2, 7, 2, "white", 6)
    # Carved glowing cyan crescent-moon & unicorn-horn relief on central stele
    crescent = [
        "..GGTT..",
        ".GW..Tb.",
        ".GW...b.",
        "..GWTb..",
    ]
    paint_rows(c, 28, 7, crescent, {"G": ("glass", 6), "W": ("white", 6), "T": ("teal", 5), "b": ("blue", 4)})

    # Twin carved spout basins pouring vertical azure-cyan water ribbons into the pool (x=23..26 & x=37..40)
    for sx in (23, 37):
        c.R(sx - 1, 13, 5, 2, "white", 5)
        c.R(sx, 14, 3, 8, "blue", 4)
        c.R(sx, 14, 2, 8, "teal", 5)
        c.VL(sx + 1, 15, 6, "glass", 6)
        # Splash foam crown where waterfall hits spring surface (y=21..23)
        c.R(sx - 1, 21, 5, 2, "glass", 6)
        c.R(sx, 21, 3, 2, "white", 6)

    # Lush emerald moss, ferns & glowing cyan-white starflowers hugging front/side plinths
    paint_moss_pad(c, 20, 5, 6, 3, bright=True)
    paint_moss_pad(c, 38, 6, 6, 3, bright=False)
    paint_moss_pad(c, 7, 34, 10, 6, bright=True)
    paint_moss_pad(c, 47, 34, 10, 6, bright=False)
    block_cluster(c, 16, 39, 8, 4, "foliage", 3)
    block_cluster(c, 41, 39, 8, 4, "foliage", 2)

    # Glowing sanctuary starflowers at left & right mossy corners (chunky 3x3 blooms)
    for fx, fy in ((10, 36), (18, 40), (48, 37)):
        c.R(fx, fy, 3, 3, "white", 6)
        c.R(fx + 1, fy + 1, 2, 2, "teal", 5)
        c.P(fx + 1, fy + 1, "yellow", 5)

    cleanup_and_selout(c, shadow_y_start=43)
    c.foot_shadow(5, 26, 8, h=2, mat="ink", t=0)
    c.foot_shadow(51, 27, 8, h=2, mat="ink", t=0)
    c.foot_shadow(9, 43, 46, h=2, mat="ink", t=0)
    return c


# ── 5. wz-w05-water-potion-brook (48x32) ────────────────────────────────────


def build_water_potion_brook(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 mossy stone brook pool with rippling blue water and floating star-petals."""
    c = MaterialCanvas(48, 32, ramps)

    # Outer ring of staggered 3/4 mossy river boulders forming a natural sunken pool basin
    sculpt_rock_mass(c, 4, 3, 15, 5, 6, "stone", tt=5, ft=3, seed=11)
    sculpt_rock_mass(c, 18, 2, 15, 5, 6, "pavement", tt=4, ft=2, seed=23)
    sculpt_rock_mass(c, 31, 4, 13, 5, 7, "stone", tt=4, ft=2, seed=35)
    sculpt_rock_mass(c, 2, 10, 10, 5, 9, "pavement", tt=4, ft=2, seed=47)
    sculpt_rock_mass(c, 36, 11, 10, 5, 9, "flagstone", tt=4, ft=2, seed=59)

    # Sunken inner wet rock bank wall (y=8..12) + horizontal rippling blue/teal brook pool (x=8..39, y=9..24)
    for y in range(8, 25):
        for x in range(8, 40):
            nx = (x - 23.5) / 16.0
            ny = (y - 16.5) / 8.0
            if nx * nx + ny * ny > 1.04:
                continue
            # Visible 3px wet dark inner rock bank wall at top of pool before waterline!
            ny_w = (y - 17.8) / 6.8
            if nx * nx + ny_w * ny_w > 1.0 and y < 16:
                c.P(x, y, "pavement", 1 if nx < 0.2 else 2)
                continue
            # Rippling blue & teal spring water with diagonal flow bands
            flow = ((x + y * 2) // 4) % 4
            if ny_w < -0.45:
                c.P(x, y, "blue", 2 if flow == 0 else 3)
            elif flow == 0:
                c.P(x, y, "teal", 4 if nx < 0.3 else 3)
            elif flow == 1:
                c.P(x, y, "blue", 4)
            elif flow == 2:
                c.P(x, y, "blue", 5 if abs(ny_w) < 0.35 else 3)
            else:
                c.P(x, y, "teal", 3)

    # Small upper-left rock cascade feeder trickle pouring into pool (x=11..15, y=6..12)
    c.R(11, 6, 4, 6, "blue", 4)
    c.R(12, 6, 2, 6, "glass", 6)
    c.R(10, 11, 6, 2, "glass", 6)
    c.R(11, 11, 4, 1, "white", 6)

    # Connected horizontal water ripple highlights
    c.R(19, 13, 7, 2, "glass", 5)
    c.HL(20, 13, 5, "glass", 6)
    c.R(27, 17, 7, 2, "teal", 5)
    c.R(13, 18, 6, 2, "glass", 5)

    # 3 Floating luminous star-petals drifting on the blue water (>=3x2 chunky clusters!)
    # Pink-white blossom star-petal 1 (center-left)
    c.R(17, 15, 4, 2, "pink", 5)
    c.P(18, 15, "white", 6)
    c.P(18, 16, "yellow", 5)
    # Golden-white star-petal 2 (center-right)
    c.R(28, 14, 3, 2, "white", 6)
    c.P(29, 15, "yellow", 5)
    # Amethyst-pink star-petal 3 (lower-center)
    c.R(23, 19, 4, 2, "pink", 4)
    c.R(23, 19, 2, 1, "pink", 5)

    # Foreground staggered 3/4 mossy boulders framing the front lip of the brook pool (y=19..28)
    sculpt_rock_mass(c, 5, 19, 13, 4, 5, "stone", tt=5, ft=3, seed=71)
    sculpt_rock_mass(c, 17, 21, 14, 3, 5, "pavement", tt=4, ft=2, seed=83)
    sculpt_rock_mass(c, 30, 19, 13, 4, 5, "stone", tt=4, ft=2, seed=97)

    # Velvet moss cushions & streamside herb tufts
    paint_moss_pad(c, 5, 3, 9, 4, bright=True)
    paint_moss_pad(c, 22, 2, 9, 4, bright=True)
    paint_moss_pad(c, 3, 11, 7, 4, bright=True)
    paint_moss_pad(c, 37, 11, 7, 4, bright=False)
    paint_moss_pad(c, 6, 19, 8, 3, bright=True)
    paint_moss_pad(c, 32, 19, 8, 3, bright=False)

    cleanup_and_selout(c, shadow_y_start=28)
    c.foot_shadow(4, 28, 40, h=2, mat="ink", t=0)
    return c


# ── 6. wz-w05-ruin-floating-lantern-post (32x48) ────────────────────────────


def build_ruin_floating_lantern_post(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 wrought-iron & stone forest post with a warm flickering golden candle lantern."""
    c = MaterialCanvas(32, 48, ramps)

    # Back woodland fern tufts behind stone plinth
    block_cluster(c, 3, 36, 6, 5, "foliage", 3)
    c.R(4, 36, 4, 2, "foliage", 5)
    block_cluster(c, 18, 37, 7, 5, "foliage", 2)

    # Weathered 3/4 carved rune-stone plinth base (x=5..19, y=31..44, clear 3/4 top cap!)
    sculpt_rock_mass(c, 5, 35, 15, 4, 5, "flagstone", tt=4, ft=2, seed=19)
    sculpt_rock_mass(c, 7, 30, 11, 4, 4, "stone", tt=5, ft=3, seed=31)
    # Glowing cyan direction rune carved on stone plinth front + warm golden lantern bounce light on right edge
    c.R(11, 36, 3, 4, "teal", 4)
    c.P(12, 36, "glass", 6)
    c.VL(17, 31, 7, "orange", 4)  # warm candle rim light hitting stone!

    # Sturdy 3/4 dark wrought-iron pillar shaft (x=10..14, y=7..31) with decorative collar rings
    for y in range(7, 31):
        c.P(10, y, "steel", 5 if y < 22 else 4)
        c.P(11, y, "steel", 4)
        c.P(12, y, "kuro", 3)
        c.P(13, y, "kuro", 1)
        # Warm golden candle glow kissing the right side of the iron shaft (y=15..26)!
        if 15 <= y <= 26:
            c.P(14, y, "orange", 4 if 18 <= y <= 23 else 3)
        else:
            c.P(14, y, "kuro", 1)

    # Iron finial & collar moldings (3/4 horizontal rings)
    c.R(9, 29, 7, 2, "steel", 4)
    c.HL(9, 29, 4, "steel", 5)
    c.R(9, 17, 7, 2, "kuro", 3)
    c.HL(9, 17, 4, "steel", 5)
    # Gothic pointed wrought-iron finial crown at post apex (x=10..14, y=3..7)
    c.R(11, 3, 3, 2, "steel", 6)
    c.R(10, 5, 5, 2, "steel", 5)
    c.VL(14, 5, 2, "kuro", 2)

    # Sweeping 3/4 wrought-iron swan-neck bracket arm & scroll brace (x=14..25, y=5..14)
    arm_rows = [
        "...SSSSss...",  # y=5 arched upper iron bar
        ".SSSSSSSSss.",  # y=6
        "SSkk....ksss",  # y=7
        "Sss......kss",  # y=8 curled hook tip at x=23..25
        "SSkk.....kk.",  # y=9 inner scroll brace
        ".SSss.......",  # y=10
        "..kk........",  # y=11
    ]
    paint_rows(c, 14, 5, arm_rows, {"S": ("steel", 5), "s": ("kuro", 3), "k": ("kuro", 1)})

    # Magical levitation spark gap (y=10..12, x=22..24: 2px open air + cyan/gold levitation rune mote!)
    c.R(22, 10, 2, 2, "teal", 5)
    c.P(22, 10, "glass", 6)

    # Levitating 3/4 Hexagonal Wizard Candle Lantern (x=17..29, y=13..29 — floating freely!)
    lantern_rows = [
        ".....SSs.....",  # y=13 top suspension ring
        "...SSSSSss...",  # y=14 3/4 tiered iron pagoda roof top plane
        ".SSSSSSssssk.",  # y=15 wide 3/4 lantern roof eaves
        ".kkkkkkkkkkk.",  # y=16 under-eave iron rim
        "..sOOOOOOOks.",  # y=17 upper glass pane warm glow
        "..sOYYYYYOks.",  # y=18 bright golden halo
        "..sOYWWWWYks.",  # y=19 blazing white-yellow candle flame tip!
        "..sOYWYYYOks.",  # y=20 flickering golden flame body
        "..sOOYYYYOks.",  # y=21 warm orange-gold glow
        "..sOOYccYOks.",  # y=22 tall wax candle stick 'cc' inside glowing chamber
        "..sOOOcoOOks.",  # y=23
        "..skOOOOOkks.",  # y=24 lower glass bevel
        ".SSSSSSSssss.",  # y=25 3/4 hexagonal iron base tray bevel
        "..kkkkkkkkk..",  # y=26 base underside
        "....SSsss....",  # y=27 hanging iron drop finial
        ".....skk.....",  # y=28
    ]
    paint_rows(
        c,
        17,
        13,
        lantern_rows,
        {
            "S": ("steel", 5),
            "s": ("kuro", 3),
            "k": ("kuro", 1),
            "O": ("orange", 4),
            "o": ("orange", 3),
            "Y": ("yellow", 5),
            "W": ("cream", 6),
            "c": ("cream", 5),
        },
    )
    # Iron vertical mullion bar across front-right glass pane for unmistakable 3D hexagonal lantern cages
    c.VL(25, 17, 7, "kuro", 2)
    c.VL(20, 17, 7, "steel", 4)

    # Moss cushions on plinth & warm golden glow patch on right ground fern
    paint_moss_pad(c, 5, 33, 6, 4, bright=True)
    paint_moss_pad(c, 15, 39, 9, 5, bright=True)
    c.R(20, 39, 4, 2, "yellow", 4)  # warm lantern light pool on mossy fern below!

    cleanup_and_selout(c, shadow_y_start=44)
    c.foot_shadow(5, 44, 19, h=2, mat="ink", t=0)
    return c


# ── 7. wz-w05-craft-wizard-campfire (32x32) ─────────────────────────────────


def build_craft_wizard_campfire(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 rune-stone campfire burning with warm flickering orange-and-gold flames."""
    c = MaterialCanvas(32, 32, ramps)

    # Back semi-circle of 3/4 mossy rune stones (y=12..19)
    sculpt_rock_mass(c, 5, 14, 7, 3, 4, "pavement", tt=4, ft=2, seed=11)
    sculpt_rock_mass(c, 12, 12, 8, 3, 4, "stone", tt=4, ft=2, seed=22)
    sculpt_rock_mass(c, 20, 14, 7, 3, 4, "pavement", tt=4, ft=2, seed=33)

    # Glowing coal & ember pit bed inside the stone ring (x=8..23, y=17..24)
    block_cluster(c, 8, 17, 16, 7, "darkwood", 1)
    block_cluster(c, 9, 18, 14, 5, "red", 3)
    block_cluster(c, 11, 19, 10, 4, "orange", 4)
    c.R(13, 20, 6, 2, "yellow", 5)

    # Crossed 3/4 split firewood logs arranged over the ember bed (x=6..25, y=16..24)
    # Left-front to right-back log + right-front to left-back log
    for i in range(9):
        c.R(7 + i, 21 - i // 2, 3, 2, "wood", 4 if i < 4 else 2)
        c.R(22 - i, 21 - i // 2, 3, 2, "darkwood" if i > 4 else "wood", 3)
    # Glowing cut wood end-caps on front-left & front-right log tips
    c.R(6, 21, 3, 3, "cedar", 5)
    c.R(23, 21, 3, 3, "cedar", 4)

    # Roaring sculpted 3/4 flickering orange-and-gold campfire flames (x=9..22, y=2..21)
    flame_rows = [
        "......oo......",  # y=2 tall flickering main tongue tip
        ".....oYYo.....",  # y=3
        "....rOYYOr....",  # y=4
        "...rOOYYOOr...",  # y=5
        "..rOOYYYYOOr..",  # y=6
        "..rOYYWWYYOr..",  # y=7 Secondary side flame tongues join
        ".rOOYWWWWYOOo.",  # y=8
        ".rOYYWWWWYYOo.",  # y=9
        "rOOYYWWWWYYOOr",  # y=10 broad roaring flame belly
        "rOOYYYWWYYYOOr",  # y=11
        "rOOOYYYYYYOOOr",  # y=12
        ".rOOOYYYYOOOr.",  # y=13
        "..rrOOOOOOrr..",  # y=14
    ]
    paint_rows(
        c,
        9,
        5,
        flame_rows,
        {
            "r": ("red", 4),
            "O": ("orange", 4),
            "o": ("orange", 5),
            "Y": ("yellow", 5),
            "W": ("cream", 6),
        },
    )
    # Two chunky 2x2 rising golden-orange ember sparks above the blaze (zero 1px confetti!)
    c.R(9, 4, 2, 2, "orange", 5)
    c.P(9, 4, "yellow", 5)
    c.R(21, 3, 2, 2, "yellow", 5)
    c.P(22, 4, "orange", 4)

    # Foreground arc of 4 chunky 3/4 rune-carved stones (y=19..28) catching warm inner firelight!
    sculpt_rock_mass(c, 3, 19, 7, 3, 5, "stone", tt=5, ft=3, seed=44)
    sculpt_rock_mass(c, 9, 22, 7, 3, 5, "pavement", tt=4, ft=2, seed=55)
    sculpt_rock_mass(c, 16, 22, 7, 3, 5, "stone", tt=5, ft=3, seed=66)
    sculpt_rock_mass(c, 22, 19, 7, 3, 5, "flagstone", tt=4, ft=2, seed=77)

    # Warm orange firelight rim on inner top edges of front stones + carved cyan runes on outer faces!
    c.HL(10, 22, 12, "orange", 4)
    c.HL(5, 19, 4, "orange", 4)
    c.HL(23, 19, 4, "orange", 3)
    c.R(11, 25, 3, 2, "teal", 5)   # glowing rune on front-left stone
    c.R(18, 25, 3, 2, "teal", 4)   # glowing rune on front-right stone
    paint_moss_pad(c, 3, 23, 5, 4, bright=True)
    paint_moss_pad(c, 24, 23, 5, 4, bright=False)

    cleanup_and_selout(c, shadow_y_start=28)
    c.foot_shadow(4, 28, 24, h=2, mat="ink", t=0)
    return c


# ── 8. wz-w05-fungi-fairy-ring-glow (32x32) ─────────────────────────────────


def paint_glow_shroom(c: MaterialCanvas, cx: int, cy: int, size: str = "md") -> None:
    """Stamp a 3/4 bioluminescent cyan-teal fairy-ring toadstool with coolwhite stalk."""
    leg = {
        "W": ("white", 6),
        "G": ("glass", 6),
        "g": ("glass", 5),
        "T": ("teal", 5),
        "t": ("teal", 4),
        "b": ("blue", 4),
        "B": ("blue", 3),
        "d": ("blue", 2),
    }
    if size == "sm":
        paint_stalk(c, cx - 1, cy + 2, 2, 3, "coolwhite", under_t=2)
        paint_rows(
            c,
            cx - 3,
            cy - 1,
            [
                ".GGTT.",
                "GWTttb",
                ".ttBdd",
            ],
            leg,
        )
    elif size == "md":
        paint_stalk(c, cx - 1, cy + 3, 3, 4, "coolwhite", under_t=2)
        paint_rows(
            c,
            cx - 4,
            cy - 1,
            [
                "..GGGTT..",
                ".GWTTTtb.",
                "GGTTTtWbb",
                ".ttBBBBdd",
            ],
            leg,
        )
    else:
        paint_stalk(c, cx - 1, cy + 4, 3, 5, "coolwhite", under_t=2)
        paint_rows(
            c,
            cx - 5,
            cy - 1,
            [
                "..GGGGTTT..",
                ".GWWTTTTtb.",
                "GGGTTTTWWbb",
                "GTTTTbbbBBd",
                ".tttBBBBdd.",
            ],
            leg,
        )


def build_fungi_fairy_ring_glow(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 ring of glowing cyan-teal mushrooms pulsing softly on dark moss."""
    c = MaterialCanvas(32, 32, ramps)

    # Dark enchanted forest moss mound (3/4 oval hummock: x=2..29, y=8..28)
    for y in range(8, 28):
        for x in range(2, 30):
            nx = (x - 15.5) / 13.5
            ny = (y - 18.2) / 9.5
            d = nx * nx + ny * ny
            if d > 1.02:
                continue
            # Soft cyan arcane pulse inside the center of the fairy ring!
            if d < 0.34:
                c.P(x, y, "teal", 3 if (x + y) % 3 != 0 else 4)
            elif d < 0.58:
                c.P(x, y, "green", 2 if ny < 0.1 else 1)
            else:
                mat, t = tex_cluster(x, y, "foliage", 2 if (nx + ny) < 0.1 else 1, s=29, scale=3, amt=0.38)
                c.P(x, y, mat, max(0, t))

    # Velvet moss tufts around perimeter & glowing cyan spore cushion in center hollow
    paint_moss_pad(c, 4, 11, 7, 4, bright=True)
    paint_moss_pad(c, 20, 11, 7, 4, bright=False)
    paint_moss_pad(c, 3, 21, 7, 4, bright=True)
    paint_moss_pad(c, 21, 21, 7, 4, bright=False)
    c.R(13, 16, 6, 3, "teal", 4)
    c.R(14, 17, 4, 2, "glass", 5)

    # 7 Glowing cyan-teal mushrooms arranged in an elliptical 3/4 perspective ring (back-to-front!)
    paint_glow_shroom(c, 12, 6, size="sm")
    paint_glow_shroom(c, 20, 6, size="sm")
    paint_glow_shroom(c, 6, 11, size="md")
    paint_glow_shroom(c, 25, 11, size="md")
    paint_glow_shroom(c, 8, 18, size="md")
    paint_glow_shroom(c, 23, 18, size="md")
    paint_glow_shroom(c, 16, 20, size="lg")

    cleanup_and_selout(c, shadow_y_start=28)
    c.foot_shadow(4, 28, 24, h=2, mat="ink", t=0)
    return c


# ── Entry Point ─────────────────────────────────────────────────────────────


BUILDERS = {
    "wz-w05-rock-floating-rune-stone": build_rock_floating_rune_stone,
    "wz-w05-log-potion-mushroom": build_log_potion_mushroom,
    "wz-w05-stump-cauldron-nook": build_stump_cauldron_nook,
    "wz-w05-water-unicorn-spring": build_water_unicorn_spring,
    "wz-w05-water-potion-brook": build_water_potion_brook,
    "wz-w05-ruin-floating-lantern-post": build_ruin_floating_lantern_post,
    "wz-w05-craft-wizard-campfire": build_craft_wizard_campfire,
    "wz-w05-fungi-fairy-ring-glow": build_fungi_fairy_ring_glow,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, builder in BUILDERS.items():
        canvas = builder(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
