#!/usr/bin/env python3
"""FM06 fm06_b04 generator — Copper Jam Campfire, Duckweed Mill-Pond & 2 Meadow Decals."""
from __future__ import annotations

import math
import sys
from pathlib import Path

CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAT_DIR))

from _craft import (  # noqa: E402
    REPO_ROOT,
    cleanup_and_selout,
    flame_cluster_34,
    grounded_shadow,
    new_canvas,
    oak_barrel_34,
    tex_cluster,
    water_ellipse_34,
)

PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/farm-valley.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def draw_copper_jam_campfire() -> None:
    """w=2, h=2 (32x32): 3/4 wrought-iron tripod suspending hammered copper berry-jam cauldron over campfire."""
    c = new_canvas(2, 2, PALETTE)
    grounded_shadow(c, 3, 27, 26, 3)

    # 3/4 ring of river-stone campfire cobbles around glowing wood fire (cx=16, cy=24, rx=11, ry=4)
    cobbles = [
        (6, 23, 4, 3),
        (10, 21, 5, 3),
        (17, 21, 5, 3),
        (22, 23, 4, 3),
        (7, 25, 5, 3),
        (13, 26, 6, 3),
        (20, 25, 5, 3),
    ]
    for sx, sy, sw, sh in cobbles:
        c.box3(sx, sy, sw, 2, max(1, sh - 2), "stone", tt=5, ft=3, grain=False)

    # Crossed split firewood & crackling campfire tongues beneath cauldron
    c.line(9, 25, 22, 23, "wood", 4)
    c.line(10, 23, 23, 25, "cedar", 4)
    flame_cluster_34(c, 16, 25, 5, 6, seed=301)

    # Wrought-iron tripod legs flanking outside the cauldron cleanly + center chain!
    c.VL(16, 4, 20, "steel", 2)  # rear center tripod leg behind pot
    for k in range(25):
        py = 3 + k
        lx = int(round(15 - k * 12.0 / 24.0))
        rx = int(round(17 + k * 11.0 / 24.0))
        c.P(lx, py, "steel", 5)
        c.P(lx + 1, py, "steel", 3)
        c.P(rx, py, "steel", 4)
        c.P(rx + 1, py, "steel", 2)
    c.R(15, 2, 3, 2, "cha", 6)   # top tripod shackle ring
    c.VL(16, 4, 7, "cha", 5)     # brass/iron suspension chain

    # Hammered copper berry-jam cauldron suspended in center with 3/4 simmering jam mouth!
    oak_barrel_34(
        c,
        16,
        13,
        6,
        3,
        7,
        stave_mat="orange",
        hoop_mat="cha",
        open_fill="jam",
        seed=305,
    )
    # Curved iron bail handle arching from left cauldron ear (10,13) to chain hook (16,9) to right ear (22,13)
    c.line(10, 13, 15, 9, "steel", 5)
    c.line(22, 13, 17, 9, "steel", 4)
    # Specular hammered copper highlight & bubbling pink-white berry jam foam + wooden stirring spoon
    c.R(12, 16, 2, 2, "yellow", 5)
    c.P(15, 13, "pink", 5)
    c.P(17, 12, "white", 6)
    c.line(18, 13, 21, 9, "cedar", 5)

    cleanup_and_selout(c)
    c.save(OUT_DIR / "fm-fm06-copper-jam-campfire.png")


def draw_duckweed_mill_pond() -> None:
    """w=4, h=2 (64x32): 3/4 river-stone & mossy meadow bank framing azure mill-pond with duckweed & reeds."""
    c = new_canvas(4, 2, PALETTE)
    grounded_shadow(c, 3, 28, 58, 2)

    # Outer 3/4 mossy turf & rounded river-stone bank basin
    for y in range(4, 29):
        for x in range(2, 62):
            dx = (x - 31.5) / 29.5
            dy = (y - 16.8) / 12.2
            wob = 0.08 * math.sin(x * 0.25) + 0.06 * math.cos(y * 0.4)
            d = dx * dx + dy * dy + wob
            if d <= 1.04:
                # Top grassy meadow rim & inner 3/4 river-stone ledge face above water
                if y <= 10 or d >= 0.76:
                    mat = "foliage" if (y <= 8 or dy > 0.45) else "moss"
                    _, t = tex_cluster(x, y, mat, 4 if y < 16 else 3, s=311, scale=3)
                    c.P(x, y, mat, max(1, min(5, t)))
                else:
                    _, t = tex_cluster(x, y, "stone", 4 if x < 32 else 3, s=313, scale=3)
                    c.P(x, y, "stone", max(2, min(5, t)))

    # 3/4 rounded river-stone boulders embedded along upper shoreline ledge (showing lit top planes!)
    boulders = [(12, 8, 6, 4), (20, 7, 7, 4), (30, 7, 8, 4), (41, 8, 7, 4), (50, 10, 6, 4)]
    for bx, by, bw, bh in boulders:
        c.box3(bx, by, bw, 2, bh - 2, "stone", tt=5, ft=3, grain=False)

    # Rippling azure-and-teal mill-pond water surface
    water_ellipse_34(c, 32.0, 18.8, 23.5, 7.6, deep_mat="blue", ripple_mat="teal", seed=317)

    # Floating lime-green duckweed mats (2-5px clusters) drifting across pond water
    duckweed_mats = [
        (18, 17, 4, 2),
        (23, 19, 5, 2),
        (35, 16, 6, 2),
        (41, 20, 5, 2),
        (28, 22, 4, 2),
    ]
    for dx0, dy0, dw, dh in duckweed_mats:
        for py in range(dy0, dy0 + dh):
            for px in range(dx0, dx0 + dw):
                if (py == dy0 and px == dx0 + dw - 1) or (py == dy0 + dh - 1 and px == dx0):
                    continue
                c.P(px, py, "green", 5 if py == dy0 else 4)

    # Tall pondside cattail reeds on left & right banks (foliage stalks + brown cigar seed heads)
    for rx, top_y in ((8, 3), (10, 5), (53, 4), (55, 6)):
        c.VL(rx, top_y, 16 - top_y, "foliage", 4)
        c.VL(rx, top_y + 1, 3, "wood", 3)
        c.P(rx, top_y, "cha", 5)

    cleanup_and_selout(c)
    c.save(OUT_DIR / "fm-fm06-duckweed-mill-pond.png")


def draw_decal_hay_wildflower() -> None:
    """w=2, h=2 (32x32, decal): Walkable 3/4 scattered golden hay wisps, white daisies & pink clover."""
    c = new_canvas(2, 2, PALETTE)

    # Golden scattered farmyard hay & dry straw bed across all 4 quadrants
    c.blob(
        [(10.0, 11.0, 5.6), (21.0, 10.5, 5.2), (16.0, 16.0, 6.4), (10.5, 21.0, 5.2), (21.5, 21.0, 5.6)],
        "straw",
        base=4,
        s=331,
        rim=2,
    )
    # Crisp interwoven golden-yellow hay wisps & loose stalks
    hay_strokes = [
        (5, 9, 14, 12, "yellow", 5),
        (17, 8, 26, 11, "yellow", 5),
        (9, 15, 22, 17, "yellow", 5),
        (11, 17, 20, 14, "cha", 6),
        (6, 21, 15, 23, "yellow", 5),
        (17, 22, 26, 19, "cha", 6),
    ]
    for x0, y0, x1, y1, hm, ht in hay_strokes:
        c.line(x0, y0, x1, y1, hm, ht)

    # Small green clover leaf clusters tucked around hay edges
    for gx, gy in ((8, 12), (21, 9), (14, 19), (22, 21), (11, 22)):
        c.R(gx, gy, 3, 2, "foliage", 4)
        c.P(gx, gy, "green", 5)

    # Crisp white meadow daisies (white petals around golden-yellow center)
    for dx, dy in ((9, 9), (23, 12), (9, 21), (21, 23)):
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            c.P(dx + ox, dy + oy, "white", 6)
        c.P(dx, dy, "yellow", 5)

    # Pink clover blossoms
    for cx_p, cy_p in ((15, 10), (13, 18), (24, 18)):
        c.R(cx_p, cy_p, 2, 2, "pink", 5)
        c.P(cx_p + 1, cy_p + 1, "pink", 4)

    cleanup_and_selout(c, decal=True)
    c.save(OUT_DIR / "fm-fm06-decal-hay-wildflower.png")


def draw_decal_muddy_rain_puddle() -> None:
    """w=2, h=2 (32x32, decal): Walkable 3/4 damp farm-lane puddle with rippling rainwater & stepping slabs."""
    c = new_canvas(2, 2, PALETTE)

    # Damp muddy farm-lane earth rim spanning all 4 quadrants organically
    for y in range(3, 29):
        for x in range(3, 29):
            dx = (x - 15.8) / 12.6
            dy = (y - 16.0) / 11.4
            wob = 0.14 * math.sin(x * 0.42 + y * 0.28)
            if dx * dx + dy * dy + wob <= 1.0:
                mat = "soil" if (dx * dx + dy * dy + wob) < 0.76 else "earth"
                _, t = tex_cluster(x, y, mat, 3 if y < 16 else 2, s=341, scale=3)
                c.P(x, y, mat, max(1, min(4, t)))

    # Two-lobed rippling sky-blue rainwater puddle inside muddy depression
    water_ellipse_34(c, 15.5, 15.0, 9.8, 7.2, deep_mat="blue", ripple_mat="teal", seed=343)
    water_ellipse_34(c, 19.5, 19.5, 6.4, 4.6, deep_mat="blue", ripple_mat="teal", seed=347)

    # Three flat 3/4 river-stone stepping slabs nestled across puddle (4px lit top + 1px dark wet lip)
    slabs = [(7, 11, 6, 4), (14, 15, 7, 4), (20, 19, 6, 4)]
    for sx, sy, sw, sh in slabs:
        c.box3(sx, sy, sw, sh - 1, 1, "stone", tt=5, ft=2, grain=False)
        c.HL(sx + 1, sy + 1, sw - 2, "stone", 6)

    cleanup_and_selout(c, decal=True)
    c.save(OUT_DIR / "fm-fm06-decal-muddy-rain-puddle.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_copper_jam_campfire()
    draw_duckweed_mill_pond()
    draw_decal_hay_wildflower()
    draw_decal_muddy_rain_puddle()
    print(f"[fm06_b04] Generated 4 sprites -> {OUT_DIR}")


if __name__ == "__main__":
    main()
