#!/usr/bin/env python3
"""w05_b04 generator: 8 palette-locked 3/4 Forbidden Forest props & walkable decals for W05.

Items:
  1. wz-w05-fauna-firefly-reeds       (32x32, solid)
  2. wz-w05-craft-enchanted-beehive   (32x32, solid)
  3. wz-w05-ruin-ancient-sundial      (32x32, solid)
  4. wz-w05-flora-starflower-mat      (32x32, decal=True, >=35% transparent, 0 foot_shadow)
  5. wz-w05-flora-amethyst-leaf-mat   (32x32, decal=True, >=35% transparent, 0 foot_shadow)
  6. wz-w05-water-mana-puddle         (32x32, decal=True, >=35% transparent, 0 foot_shadow)
  7. wz-w05-flora-rune-stepstones     (32x32, decal=True, >=35% transparent, 0 foot_shadow)
  8. wz-w05-flora-clover-shroom-mat   (32x32, decal=True, >=35% transparent, 0 foot_shadow)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ── Shared 3/4 Sculpting Helpers (OPRN v5 + Derek Yu v3.1) ──────────────────


def block_cluster(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped >=2px chamfered pixel cluster (zero 1px confetti)."""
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


def paint_tuft(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    mat: str,
    t_hi: int,
    t_mid: int,
    t_lo: int,
) -> None:
    """Crisp stepped 2-5px Keyaki-style leaf/moss cluster lit from 45-deg top-left."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if (dx == 0 and dy == 0 and w > 4) or (dx == w - 1 and dy == 0):
                    continue
                if (dx == 0 and dy == h - 1) or (dx == w - 1 and dy == h - 1 and h > 3):
                    continue
            if dy == 0 or (dx <= w // 3 and dy <= h // 2):
                t = t_hi
            elif dy == h - 1 or dx >= w - 1:
                t = t_lo
            else:
                t = t_mid
            c.P(x + dx, y + dy, mat, t)


def cleanup_and_selout(
    c: MaterialCanvas,
    *,
    soft_decal: bool = False,
    skip_mats: tuple[str, ...] = ("ink", "yellow", "orange", "teal", "glass", "white"),
    shadow_y_start: int | None = None,
) -> None:
    """Remove 1px confetti and apply Derek Yu v3.1 top-left-open selective outlining."""
    sh_y = c.h if shadow_y_start is None else shadow_y_start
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
            if soft_decal:
                if dn_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif rt_e and not up_e and y >= cy_mid:
                    c.P(x, y, mat, min(tone, max(1, tone - 1)))
            else:
                if dn_e and not up_e:
                    c.P(x, y, mat, min(tone, 0 if y >= sh_y - 3 else 1))
                elif rt_e and not up_e and y >= cy_mid - 2:
                    c.P(x, y, mat, min(tone, 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, max(1, tone - 1)))


# ── 1. wz-w05-fauna-firefly-reeds (32x32, solid) ────────────────────────────


def paint_reed_blade(c: MaterialCanvas, x0: int, y_base: int, height: int, lean: int, bright: bool = True) -> None:
    """Paint a chunky 2-3px arching waterside sword-reed blade."""
    for dy in range(height):
        prog = dy / max(1.0, float(height - 1))
        shift = int(round(lean * (prog ** 1.5)))
        px = x0 + shift
        py = y_base - dy
        w = 3 if dy < height // 2 else 2
        if bright:
            c.P(px, py, "moss" if prog > 0.65 else "foliage", 5 if prog > 0.4 else 4)
            c.P(px + 1, py, "green", 4 if prog > 0.5 else 3)
            if w == 3:
                c.P(px + 2, py, "foliage", 2)
        else:
            c.P(px, py, "green", 4 if prog > 0.55 else 3)
            c.P(px + 1, py, "teal" if prog < 0.4 else "foliage", 2 if prog > 0.3 else 1)
            if w == 3:
                c.P(px + 2, py, "foliage", 1)


def build_fauna_firefly_reeds(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 forest reeds surrounded by hovering golden-yellow magic wisps."""
    c = MaterialCanvas(32, 32, ramps)

    # Damp mossy waterside soil & lush broad basal leaf hummock (x=4..27, y=20..28)
    paint_tuft(c, 5, 22, 11, 6, "foliage", 4, 3, 1)
    paint_tuft(c, 15, 22, 12, 6, "green", 3, 2, 1)
    paint_tuft(c, 9, 20, 13, 7, "moss", 4, 3, 2)
    c.F(
        6,
        21,
        20,
        6,
        lambda wx, wy, lx, ly: (
            tex_cluster(wx, wy, "foliage" if (lx + ly) % 2 else "moss", 3, s=17, scale=2, amt=0.45)
            if c.on(wx, wy)
            else None
        ),
    )
    c.R(7, 26, 5, 2, "teal", 2)
    c.R(12, 26, 5, 2, "foliage", 2)
    c.R(17, 26, 6, 2, "teal", 1)

    # Arching chunky 2-3px reed blades fanning out asymmetrically in 3/4 depth
    paint_reed_blade(c, 9, 24, 16, -4, bright=True)
    paint_reed_blade(c, 12, 23, 19, -3, bright=True)
    paint_reed_blade(c, 15, 24, 20, 1, bright=True)
    paint_reed_blade(c, 18, 23, 18, 3, bright=False)
    paint_reed_blade(c, 21, 24, 15, 4, bright=False)
    paint_reed_blade(c, 7, 25, 11, -3, bright=True)
    paint_reed_blade(c, 23, 25, 11, 3, bright=False)

    # 3 Plump 3/4 brown-velvet cattail seed spikes on sturdy stems (staggered heights)
    for cx, y_top, h_spike in ((11, 8, 6), (16, 6, 7), (21, 10, 6)):
        c.R(cx + 1, y_top - 2, 2, 2, "straw", 4)  # pale spike tip
        for dy in range(h_spike):
            c.P(cx, y_top + dy, "cedar", 4 if dy < h_spike - 1 else 3)
            c.P(cx + 1, y_top + dy, "wood", 3)
            c.P(cx + 2, y_top + dy, "darkwood", 2 if dy < h_spike - 1 else 1)
        c.R(cx + 1, y_top + h_spike, 2, 24 - (y_top + h_spike), "foliage", 3)

    # Golden firefly bounce catchlights on nearby reed tips!
    c.R(8, 13, 2, 2, "moss", 5)
    c.R(15, 10, 2, 2, "moss", 5)
    c.R(21, 16, 2, 2, "moss", 4)

    # 4 Hovering golden-yellow magic firefly wisps (chunky 3x3 / 3x2 glowing orbs, zero 1px dots!)
    for wx, wy in ((4, 9), (13, 3), (24, 6), (25, 16)):
        c.R(wx, wy, 3, 3, "orange", 4)
        c.R(wx, wy, 2, 2, "yellow", 5)
        c.P(wx + 1, wy + 1, "cream", 6)

    # 1 lower firefly wisp hovering over front-left moss
    c.R(6, 18, 3, 2, "orange", 5)
    c.R(6, 18, 2, 2, "yellow", 5)

    cleanup_and_selout(c, shadow_y_start=28)
    c.foot_shadow(5, 28, 10, h=2, mat="ink", t=0)
    c.foot_shadow(15, 28, 3, h=2, mat="ink", t=1)
    c.foot_shadow(18, 28, 9, h=2, mat="ink", t=0)
    c.HL(9, 29, 14, "ink", 1)
    return c


# ── 2. wz-w05-craft-enchanted-beehive (32x32, solid) ────────────────────────


def build_craft_enchanted_beehive(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 rustic wizard beehive dripping luminous golden honey with orbiting bees."""
    c = MaterialCanvas(32, 32, ramps)

    # Sturdy 3/4 mossy timber & stone apiary stand (x=5..26, y=21..28 — clear 3/4 horizontal plank top!)
    c.box3(6, 23, 5, 2, 5, "stone", tt=4, ft=2, seed=11)
    c.box3(21, 23, 5, 2, 5, "stone", tt=3, ft=1, seed=19)
    # Broad 3/4 horizontal wooden platform slab (y=20..24)
    c.box3(5, 20, 22, 3, 2, "wood", tt=5, ft=3, seed=27)
    c.HL(6, 22, 20, "cedar", 6)  # 1px sunlit front plank bevel

    # Plump 3/4 coiled straw-and-amber wizard skep beehive (x=7..24, y=4..22)
    # 5 stacked 3/4 elliptical coils showing clear horizontal top crown & curved 3/4 ring grooves
    coils = [
        (4, 12, 8, 3),   # top crown dome cap (clear 3/4 horizontal top surface!)
        (7, 9, 14, 3),   # upper shoulder coil
        (10, 8, 16, 4),  # wide mid-upper coil
        (14, 7, 18, 4),  # widest belly coil
        (18, 8, 16, 4),  # lower base coil seating onto stand
    ]
    for idx, (ry, rx0, rw, rh) in enumerate(coils):
        for dy in range(rh):
            for dx in range(rw):
                if (dx in (0, rw - 1)) and dy == 0 and idx == 0:
                    continue
                frac = dx / max(1, rw - 1)
                if idx == 0 and dy <= 1:
                    # Clear sunlit 3/4 top cap plane of the skep dome
                    mat, t = ("straw", 5) if frac < 0.55 else ("straw", 4)
                elif dy == rh - 1:
                    # Recessed inter-coil groove shadow
                    mat, t = "floorwood", (2 if frac < 0.5 else 1)
                elif frac < 0.28:
                    mat, t = "straw", 5 if dy == 0 else 4
                elif frac < 0.65:
                    mat, t = "straw" if dy == 0 else "cedar", 4
                elif frac < 0.85:
                    mat, t = "cedar", 3
                else:
                    mat, t = "floorwood", 2 if idx < 3 else 1
                c.P(rx0 + dx, ry + dy, mat, t)

    # Rustic little wooden finial peg on top center of hive dome (x=14..17, y=2..4)
    c.R(14, 2, 4, 2, "cedar", 5)
    c.R(14, 2, 2, 1, "cream", 5)

    # Luminous Golden Honey blanket dripping over the 3/4 top crown & sides (yellow 4..5 + orange 3..5 + cream 6!)
    honey_rows = [
        "..WWYYYYoo..",  # y=5 thick golden honey glaze over 3/4 top dome
        ".WYYYYYYooo.",  # y=6
        ".YYYYooOOOo.",  # y=7
        ".YYo..YY..oo",  # y=8 3 viscous golden honey drips cascading down coils!
        ".Yo...YY..oo",  # y=9
        "..o...Yo....",  # y=10
    ]
    paint_rows(
        c,
        10,
        5,
        honey_rows,
        {"W": ("cream", 6), "Y": ("yellow", 5), "o": ("yellow", 4), "O": ("orange", 4)},
    )

    # Recessed arched dark hive entrance doorway (x=13..18, y=15..20) + overflowing honey sill & stand puddle!
    c.R(13, 15, 6, 5, "cedar", 3)
    c.R(14, 16, 4, 4, "ink", 0)
    c.P(14, 16, "darkwood", 1)
    # Dripping luminous golden honey pooling out of entrance & dripping over stand bevel!
    c.R(12, 19, 7, 2, "yellow", 5)
    c.R(11, 20, 8, 2, "orange", 4)
    c.R(12, 20, 5, 2, "yellow", 5)
    c.P(13, 20, "cream", 6)
    c.R(13, 22, 3, 3, "yellow", 5)  # thick golden honey drip hanging off front plank bevel!
    c.P(15, 23, "orange", 4)

    # 2 Orbiting plump golden wizard bees (chunky 3x3 sprites: yellow 5 + dark stripe + coolwhite wing!)
    # Left hovering bee (x=2..4, y=8..10)
    c.R(2, 8, 2, 1, "coolwhite", 5)
    c.R(2, 9, 3, 2, "yellow", 5)
    c.VL(3, 9, 2, "darkwood", 1)
    # Right hovering bee (x=27..29, y=11..13)
    c.R(28, 11, 2, 1, "coolwhite", 5)
    c.R(27, 12, 3, 2, "yellow", 5)
    c.VL(28, 12, 2, "darkwood", 1)

    # Mossy tufts & tiny forest flower at stand base
    paint_tuft(c, 3, 24, 6, 4, "moss", 5, 4, 2)
    paint_tuft(c, 23, 24, 6, 4, "foliage", 4, 3, 1)

    cleanup_and_selout(c, shadow_y_start=28)
    c.foot_shadow(5, 28, 10, h=2, mat="ink", t=0)
    c.foot_shadow(15, 28, 3, h=2, mat="ink", t=1)
    c.foot_shadow(18, 28, 9, h=2, mat="ink", t=0)
    c.HL(9, 29, 14, "ink", 1)
    return c


# ── 3. wz-w05-ruin-ancient-sundial (32x32, solid) ───────────────────────────


def build_ruin_ancient_sundial(ramps: PaletteRamps) -> MaterialCanvas:
    """3/4 carved stone forest sundial pedestal overgrown with ivy."""
    c = MaterialCanvas(32, 32, ramps)

    # Stepped 3/4 octagonal carved stone plinth base (x=6..25, y=22..28)
    c.box3(6, 23, 20, 3, 3, "flagstone", tt=4, ft=2, seed=13)
    c.P(6, 23, None)
    c.P(25, 23, None)

    # Fluted waisted stone pedestal column (x=10..21, y=14..24)
    for y in range(15, 24):
        c.R(10, y, 3, 1, "stone", 5)
        c.R(13, y, 3, 1, "stone", 4)
        c.R(16, y, 3, 1, "stone", 3)
        c.R(19, y, 3, 1, "flagstone", 2)
    c.HL(10, 15, 12, "flagstone", 1)  # deep overhang shadow under dial table

    # Wide 3/4 Horizontal Circular/Octagonal Astrolabe Sundial Table (x=5..26, y=6..15 — 9px deep 3/4 top plane!)
    dial_rows = [
        ".....ssssssssssss.....",  # y=6 back sunlit stone rim
        "...ssLLLLLLLLLLLLcc...",  # y=7
        "..sLLyyLLLLLLLLyyLLc..",  # y=8 inlaid bronze astrological ring & cardinal marks 'y'
        ".sLLyCCLLLLLLLLCCyLLd.",  # y=9
        "sLLyCCCCLLLLLLCCCCyLLd",  # y=10 broad horizontal 3/4 stone dial plate
        "sLLyCCCTLLLLLLCCCCyLLd",  # y=11 glowing cyan arcane cardinal gem 'T' on west mark
        ".sLLyCCCCLLLLCCCCyLLd.",  # y=12
        "..cLLyyyyyyyyyyyyLLd..",  # y=13 front inlaid bronze degree arc
        "...ccBBBBBBBBBBBBdd...",  # y=14 1px bright front stone bevel!
        ".....dddddddddddd.....",  # y=15 2px carved stone table thickness
    ]
    paint_rows(
        c,
        5,
        6,
        dial_rows,
        {
            "s": ("stone", 5),
            "c": ("stone", 4),
            "d": ("flagstone", 2),
            "L": ("stone", 5),
            "C": ("cream", 5),
            "B": ("cream", 6),
            "y": ("yellow", 4),
            "T": ("teal", 5),
        },
    )

    # Raised 3D triangular bronze gnomon fin atop dial center (x=14..19, y=3..11) + diagonal shadow on dial!
    gnomon_rows = [
        "..YY..",  # y=3 sunlit bronze apex
        ".YYo..",  # y=4
        ".YYoo.",  # y=5
        "YYYood",  # y=6
        "YYYood",  # y=7
        "YYYddd",  # y=8 base seated on stone dial
    ]
    paint_rows(
        c,
        14,
        3,
        gnomon_rows,
        {"Y": ("yellow", 5), "o": ("orange", 4), "d": ("floorwood", 2)},
    )
    # Crisp diagonal gnomon shadow cast to the bottom-right across the dial face
    c.R(18, 9, 4, 2, "stone", 2)
    c.R(20, 10, 3, 2, "stone", 2)

    # Trailing stepped 3/4 emerald ivy & moss cushions climbing pedestal & draping front-left dial rim
    paint_tuft(c, 5, 12, 6, 4, "moss", 5, 4, 2)
    paint_tuft(c, 8, 16, 6, 4, "foliage", 5, 4, 2)
    paint_tuft(c, 11, 19, 6, 4, "green", 4, 3, 1)
    paint_tuft(c, 15, 22, 7, 5, "foliage", 5, 3, 1)
    paint_tuft(c, 4, 24, 7, 4, "moss", 5, 4, 2)
    paint_tuft(c, 21, 24, 6, 4, "foliage", 4, 3, 1)

    cleanup_and_selout(c, shadow_y_start=28)
    c.foot_shadow(6, 28, 20, h=2, mat="ink", t=0)
    return c


# ── 4. wz-w05-flora-starflower-mat (32x32, decal=True) ──────────────────────


def paint_starflower(c: MaterialCanvas, cx: int, cy: int, large: bool = False) -> None:
    """Paint a crisp 3/4 star-shaped cyan-and-white woodland blossom with golden stamen (never boxy)."""
    if large:
        # 5-pointed star blossom (5x5 with tapered 1-2px star tips & cyan inner petals)
        c.R(cx, cy - 2, 2, 1, "white", 6)
        c.R(cx - 2, cy, 2, 1, "white", 6)
        c.R(cx + 2, cy, 2, 1, "coolwhite", 5)
        c.R(cx - 1, cy + 2, 2, 1, "coolwhite", 5)
        c.P(cx + 1, cy + 2, "teal", 4)
        c.R(cx - 1, cy - 1, 3, 3, "glass", 6)
        c.P(cx - 1, cy - 1, "white", 6)
        c.P(cx + 1, cy + 1, "teal", 5)
        c.P(cx, cy, "yellow", 5)
    else:
        # Compact 4x4 4-pointed starlet bloom
        c.P(cx, cy - 1, "white", 6)
        c.P(cx - 1, cy, "white", 6)
        c.P(cx + 2, cy, "coolwhite", 5)
        c.P(cx + 1, cy + 2, "coolwhite", 4)
        c.R(cx, cy, 2, 2, "teal", 5)
        c.P(cx, cy, "glass", 6)
        c.P(cx + 1, cy + 1, "yellow", 5)


def build_flora_starflower_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """Walkable 3/4 emerald moss carpet decal dotted with cyan and white starflowers (~50% transparent, all 4 cells)."""
    c = MaterialCanvas(32, 32, ramps)

    # Broad scalloped multi-lobed emerald moss carpet spanning all 4 16x16 quadrants (~52% transparent)
    moss_lobes = [
        (4, 5, 13, 9, "foliage", 4, 3, 1),
        (15, 5, 12, 9, "green", 4, 3, 1),
        (7, 11, 17, 10, "moss", 4, 3, 2),
        (4, 17, 12, 9, "green", 4, 3, 1),
        (14, 16, 14, 10, "foliage", 4, 3, 1),
        (9, 21, 13, 6, "moss", 4, 3, 1),
    ]
    for lx, ly, lw, lh, mat, hi, mid, lo in moss_lobes:
        paint_tuft(c, lx, ly, lw, lh, mat, hi, mid, lo)

    # Textured moss cluster grain & soft cyan bioluminescent sheen under blooms
    c.F(
        4,
        5,
        24,
        22,
        lambda wx, wy, lx, ly: (
            tex_cluster(wx, wy, "moss" if (lx // 2 + ly) % 2 == 0 else "green", 3 if (lx + ly) < 26 else 2, s=23, scale=2, amt=0.46)
            if c.on(wx, wy)
            else None
        ),
    )
    paint_tuft(c, 5, 7, 7, 4, "moss", 5, 4, 2)
    paint_tuft(c, 18, 7, 7, 4, "foliage", 5, 3, 2)
    paint_tuft(c, 16, 18, 8, 5, "foliage", 4, 3, 1)
    block_cluster(c, 8, 8, 4, 3, "teal", 3)
    block_cluster(c, 19, 17, 4, 3, "teal", 3)
    block_cluster(c, 9, 19, 4, 3, "teal", 3)

    # 6 Delicate glowing cyan-and-white starflowers dotted naturally across the emerald moss carpet
    paint_starflower(c, 9, 9, large=True)
    paint_starflower(c, 21, 9, large=False)
    paint_starflower(c, 15, 13, large=False)
    paint_starflower(c, 21, 19, large=True)
    paint_starflower(c, 9, 20, large=True)
    paint_starflower(c, 15, 22, large=False)

    cleanup_and_selout(c, soft_decal=True)
    return c


# ── 5. wz-w05-flora-amethyst-leaf-mat (32x32, decal=True) ───────────────────


def paint_maple_leaf(c: MaterialCanvas, x: int, y: int, mat: str, hi_t: int, sh_t: int) -> None:
    """Paint a chunky 5x4 stepped 3/4 fallen enchanted autumn leaf cluster."""
    c.R(x + 1, y, 3, 1, mat, hi_t)
    c.R(x, y + 1, 5, 2, mat, max(1, hi_t - 1))
    c.R(x, y + 1, 2, 2, mat, hi_t)
    c.R(x + 1, y + 3, 3, 1, mat, sh_t)
    c.P(x + 4, y + 2, mat, sh_t)


def build_flora_amethyst_leaf_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """Walkable 3/4 scattered crimson, pink, and gold enchanted leaf drift decal (~48% transparent)."""
    c = MaterialCanvas(32, 32, ramps)

    # Soft wind-swept S-curve bed of dark crimson/amethyst under-leaves & tiny damp moss sprigs
    paint_tuft(c, 5, 7, 11, 7, "maple", 3, 2, 1)
    paint_tuft(c, 13, 10, 12, 8, "maple", 4, 2, 1)
    paint_tuft(c, 7, 15, 12, 8, "pink", 3, 2, 1)
    paint_tuft(c, 15, 18, 12, 8, "maple", 3, 2, 1)

    # Small emerald moss tufts peeking at two edges for natural forest floor grounding
    paint_tuft(c, 4, 12, 5, 3, "moss", 4, 3, 2)
    paint_tuft(c, 22, 15, 5, 3, "foliage", 4, 3, 1)

    # Overlapping chunky crimson, amethyst-pink, scarlet, and golden enchanted leaves
    leaves = [
        (6, 6, "pink", 5, 2),
        (12, 8, "red", 5, 2),
        (18, 9, "yellow", 5, 3),
        (8, 11, "orange", 5, 3),
        (14, 12, "pink", 5, 3),
        (20, 13, "maple", 5, 2),
        (6, 16, "yellow", 5, 3),
        (12, 16, "red", 5, 2),
        (17, 18, "pink", 5, 2),
        (10, 20, "maple", 5, 2),
        (19, 21, "orange", 5, 2),
        (23, 19, "yellow", 5, 3),
    ]
    for lx, ly, mat, hi, sh in leaves:
        paint_maple_leaf(c, lx, ly, mat, hi, sh)

    # Glowing pink-white petal highlights (chunky 2x2 clusters)
    c.R(15, 12, 2, 2, "pink", 5)
    c.P(15, 12, "cream", 6)
    c.R(7, 16, 2, 2, "cream", 6)

    cleanup_and_selout(c, soft_decal=True)
    return c


# ── 6. wz-w05-water-mana-puddle (32x32, decal=True) ─────────────────────────


def build_water_mana_puddle(ramps: PaletteRamps) -> MaterialCanvas:
    """Walkable 3/4 shimmering blue forest puddle decal with floating petals (~47% transparent)."""
    c = MaterialCanvas(32, 32, ramps)

    # Organic twin-lobed 3/4 kidney puddle shape (two overlapping ellipses, zero boxy edge, zero foot_shadow!)
    for y in range(6, 26):
        for x in range(4, 28):
            d1 = ((x - 13.0) / 9.2) ** 2 + ((y - 14.5) / 6.8) ** 2
            d2 = ((x - 19.5) / 8.2) ** 2 + ((y - 17.5) / 6.2) ** 2
            d = min(d1, d2)
            if d > 1.0:
                continue
            # Soft damp mossy-teal shoreline transition rim (1-2px)
            if d > 0.78:
                c.P(x, y, "teal" if y > 13 else "blue", 2 if y < 15 else 3)
            else:
                band = ((x + y * 2) // 4) % 4
                if y < 11:
                    c.P(x, y, "blue", 2 if band == 0 else 3)
                elif band == 0:
                    c.P(x, y, "teal", 4)
                elif band == 1:
                    c.P(x, y, "blue", 4)
                elif band == 2:
                    c.P(x, y, "blue", 5)
                else:
                    c.P(x, y, "teal", 5 if x < 18 else 3)

    # Shimmering silver-cyan sky reflection ribbons on the mana puddle (>=2px clusters)
    c.R(9, 11, 6, 2, "glass", 5)
    c.HL(10, 11, 4, "glass", 6)
    c.R(16, 15, 7, 2, "glass", 5)
    c.R(17, 15, 4, 2, "white", 6)
    c.R(11, 18, 5, 2, "teal", 5)

    # Soft damp shoreline moss tufts & 2 smooth wet river pebbles at edge (walkable low-profile!)
    paint_tuft(c, 4, 9, 6, 3, "moss", 4, 3, 2)
    paint_tuft(c, 22, 19, 6, 3, "foliage", 4, 3, 1)
    block_cluster(c, 19, 8, 5, 3, "stone", 4)
    c.R(20, 8, 3, 2, "stone", 5)

    # 3 Floating luminous blossom petals drifting on the shimmering blue puddle
    c.R(11, 14, 3, 2, "pink", 5)
    c.P(11, 14, "white", 6)
    c.R(21, 16, 3, 2, "pink", 4)
    c.P(22, 16, "yellow", 5)
    c.R(15, 20, 3, 2, "cream", 6)

    cleanup_and_selout(c, soft_decal=True, skip_mats=("ink", "glass", "blue", "teal", "white", "pink", "yellow"))
    return c


# ── 7. wz-w05-flora-rune-stepstones (32x32, decal=True) ─────────────────────


def paint_flat_rune_slab(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    mat: str,
    *,
    rune: bool = True,
    seed: int = 1,
) -> None:
    """Paint a low-profile walkable 3/4 flat grey granite stepping slab (broad top + 1px bevel + 1px lip)."""
    for dy in range(top_h):
        ins = 1 if (dy in (0, top_h - 1) and w >= 6) else 0
        c.F(
            x + ins,
            y + dy,
            w - ins * 2,
            1,
            lambda wx, wy, lx, ly: tex_cluster(wx, wy, mat, 4, s=seed + 7, scale=2, amt=0.46),
        )
    # Sunlit top-left polish & stepped 1px front bevel + 1px low walkable thickness edge (zero foot_shadow!)
    c.R(x + 1, y + 1, max(2, w // 3), 2, mat, 5)
    c.HL(x + 1, y + top_h - 1, max(2, w // 2), mat, 5)
    c.HL(x + 1 + max(2, w // 2), y + top_h - 1, max(2, w - 2 - max(2, w // 2)), mat, 4)
    c.HL(x + 1, y + top_h, max(2, w - 2), mat, 2)

    if rune and w >= 9 and top_h >= 5:
        rx, ry = x + w // 2 - 2, y + top_h // 2 - 1
        c.R(rx, ry, 4, 2, "teal", 4)
        c.R(rx + 1, ry, 2, 3, "teal", 5)
        c.P(rx + 1, ry, "glass", 6)


def build_flora_rune_stepstones(ramps: PaletteRamps) -> MaterialCanvas:
    """Walkable 3/4 flat grey stone stepping slabs with faint cyan moss trim (~48% transparent)."""
    c = MaterialCanvas(32, 32, ramps)

    # Soft mossy-cyan joint cushions tucked between the 4 staggered walkable stepping slabs
    paint_tuft(c, 5, 8, 7, 4, "moss", 4, 3, 2)
    paint_tuft(c, 16, 11, 7, 4, "teal", 3, 2, 1)
    paint_tuft(c, 9, 17, 7, 4, "foliage", 4, 3, 1)
    paint_tuft(c, 18, 21, 7, 4, "moss", 4, 3, 2)

    # 4 Staggered flat 3/4 grey granite stepping slabs forming a natural diagonal forest path
    paint_flat_rune_slab(c, 5, 4, 11, 6, "stone", rune=True, seed=11)
    paint_flat_rune_slab(c, 18, 7, 9, 5, "ibushi", rune=False, seed=23)
    paint_flat_rune_slab(c, 4, 14, 10, 5, "pavement", rune=False, seed=37)
    paint_flat_rune_slab(c, 14, 18, 13, 6, "stone", rune=True, seed=53)

    # Faint glowing cyan moss trim hugging slab seams (>=2px clusters)
    c.R(15, 7, 3, 2, "teal", 4)
    c.R(12, 18, 3, 2, "teal", 4)
    c.R(14, 24, 4, 2, "moss", 4)
    c.R(6, 10, 4, 2, "moss", 5)

    cleanup_and_selout(c, soft_decal=True)
    return c


# ── 8. wz-w05-flora-clover-shroom-mat (32x32, decal=True) ───────────────────


def paint_mini_shroom(c: MaterialCanvas, x: int, y: int, kind: str = "red") -> None:
    """Paint a tiny walkable-scale 3/4 button mushroom (4x4 cluster) nestled in clover."""
    if kind == "red":
        c.R(x + 1, y, 3, 1, "red", 5)
        c.R(x, y + 1, 4, 2, "red", 4)
        c.P(x + 1, y + 1, "cream", 6)
        c.P(x + 3, y + 2, "red", 2)
        c.R(x + 1, y + 3, 2, 1, "cream", 5)
    else:
        c.R(x + 1, y, 3, 1, "yellow", 5)
        c.R(x, y + 1, 4, 2, "yellow", 4)
        c.P(x, y + 1, "cream", 6)
        c.P(x + 3, y + 2, "orange", 3)
        c.R(x + 1, y + 3, 2, 1, "cream", 4)


def build_flora_clover_shroom_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """Walkable 3/4 lush clover and tiny red/gold mushroom ground decal (~46% transparent)."""
    c = MaterialCanvas(32, 32, ramps)

    # Scalloped multi-lobed lush 3/4 clover carpet (~53% opaque = 47% transparent, zero foot_shadow!)
    clover_pads = [
        (6, 6, 10, 7, "green", 4, 3, 1),
        (15, 7, 11, 7, "foliage", 5, 3, 1),
        (4, 13, 11, 8, "foliage", 5, 4, 2),
        (13, 12, 13, 9, "green", 4, 3, 1),
        (8, 19, 11, 7, "moss", 4, 3, 2),
        (17, 19, 10, 7, "foliage", 4, 3, 1),
    ]
    for cx, cy, cw, ch, mat, hi, mid, lo in clover_pads:
        paint_tuft(c, cx, cy, cw, ch, mat, hi, mid, lo)

    # Break flat interior spans with 2-3px organic clover texture clusters
    c.F(
        5,
        7,
        21,
        18,
        lambda wx, wy, lx, ly: (
            tex_cluster(wx, wy, "foliage" if (lx // 2 + ly // 2) % 2 == 0 else "green", 3, s=41, scale=2, amt=0.45)
            if c.on(wx, wy)
            else None
        ),
    )

    # Crisp 3-leaf clover trefoil highlights stamped across the carpet (2x2 leaf lobes)
    for tx, ty, mat, t in (
        (8, 8, "moss", 5),
        (18, 9, "foliage", 6),
        (7, 15, "green", 5),
        (15, 15, "moss", 5),
        (22, 14, "foliage", 5),
        (11, 21, "moss", 5),
    ):
        c.R(tx, ty, 2, 2, mat, t)
        c.R(tx + 2, ty + 1, 2, 2, mat, max(2, t - 1))

    # Tiny red-spotted & golden-amber woodland button mushrooms dotted naturally in the clover
    paint_mini_shroom(c, 11, 8, kind="red")
    paint_mini_shroom(c, 21, 10, kind="gold")
    paint_mini_shroom(c, 9, 16, kind="gold")
    paint_mini_shroom(c, 18, 17, kind="red")
    paint_mini_shroom(c, 14, 21, kind="gold")

    cleanup_and_selout(c, soft_decal=True)
    return c


# ── Entry Point ─────────────────────────────────────────────────────────────


BUILDERS = {
    "wz-w05-fauna-firefly-reeds": build_fauna_firefly_reeds,
    "wz-w05-craft-enchanted-beehive": build_craft_enchanted_beehive,
    "wz-w05-ruin-ancient-sundial": build_ruin_ancient_sundial,
    "wz-w05-flora-starflower-mat": build_flora_starflower_mat,
    "wz-w05-flora-amethyst-leaf-mat": build_flora_amethyst_leaf_mat,
    "wz-w05-water-mana-puddle": build_water_mana_puddle,
    "wz-w05-flora-rune-stepstones": build_flora_rune_stepstones,
    "wz-w05-flora-clover-shroom-mat": build_flora_clover_shroom_mat,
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
