#!/usr/bin/env python3
"""Studio-Grade 4-Direction Curved 3/4 Top-Down 16-Bit JRPG Galleon Generator v4.

Carbon Medium (`gemini-4-carbon`) complete redesign of North (`^`) and South (`v`)
vertical tall ships to match the commercial 16-bit SNES/GBA masterwork quality of
`EAST (->)` (`bgen_galleon_hull_v2.py` + `bgen_v2_galleon_quarterdeck.py` +
`bgen_v2_galleon_sail_east.py`), keeping pixel-exact `WEST (<-)` mirrors intact:

  1. Authentic Teardrop-Galleon Planform (`VW = 16` tiles = `256px`, ZERO coffin walls
     AND ZERO violin/peanut pinch!):
     - Continuous convex parabolic ogive cutwater bow (`8px` raked stem expanding
       smoothly through the stepped Forecastle into a muscular `200px` midship beam
       `X_OUTER_WAIST = 28`, with `8`-tile = `128px` walkable interior `dx = 4..11`).
     - Organic midship barrel swell (`208px` across the integrated mast chainplates) +
       projecting cast-iron Broadside Naval Cannons (`242px` muzzle-to-muzzle).
     - Sculpted Baroque Gilded S-Curve Quarterdeck Hance Step (`+24px` flare out to
       `224px` Stern Castle `X_OUTER_QD = 16`) -> Continuous Round-Tuck Baroque Stern
       Taper (`224px -> 150px`) with feathered V-plume rudder wakes!
  2. Analytical Scanline 2-Tier Wind-Angled (`~9 deg`) Overhanging Battle Sails:
     - `pi-gal-n-mast` & `pi-gal-s-mast` (`16x8`, `256x128`) and `pi-gal-*-foremast`
       (`16x6`, `256x96`) integrate `0px`-seam Port & Starboard Waist Gunwales +
       Bolted Iron Chainplate Deadeye Channels + Taut Hemp Ratline Shrouds (layered
       cleanly BEHIND the billowing foreground canvas, zero messy lines over the sail!)
       on `ry = 2..5` (`ry = 2..3` for foremast), while keeping `dx = 0..3, 12..15`
       `100% CLEAR` on upper/lower rows for zero `upperTiles` overlap!
     - Wide `246px` diagonal-braced Main Yardarms & deep `60px` 3D billowing Charcoal &
       Crimson Battle Sails break `+23px` PAST BOTH Port and Starboard waist gunwales
       out over the blue ocean with an organic arched concave foot (zero flat clip,
       zero mesh pinholes!) and grain-locked 3D deck & gunwale cast shadows!
  3. True 3/4 Perspective & Top-Left (NW) Directional Sunlight:
     - Asymmetric Port (sunlit outer tumblehome hull, shaded inner bulwark + deck
       drop shadow) vs Starboard (sunlit inner bulwark, deep-mahogany shaded outer hull).
     - Authentic 4px dark-oak lapstrake cutwater hull on South (`v`) bow (single upper
       crimson/gold frieze ribbon + rich dark-oak clinker strakes + copper/moss waterline,
       matching `EAST` 100%!) and towering 5-window Baroque Stern Transom on North (`^`).
  4. Strictly locked to `harness/building-gen/palettes/pirate-isles.json` (`pv=0, av=0, blk=0`).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "building-gen"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from building_gen.palette import load_palette, verify_part_image  # noqa: E402
import bgen_galleon_hull_v2 as HULL  # noqa: E402
import bgen_v2_galleon_sail_east as SAIL  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "building-gen" / "palettes" / "pirate-isles.json"
OUT_ROOT = ROOT / "tiledata" / "pirate-isles" / "galleon-directional-v1"
PARTS_DIR = OUT_ROOT / "parts"

EAST_HULL_DIR = ROOT / "tiledata" / "pirate-isles" / "galleon-hull-v2" / "parts"
EAST_QD_DIR = ROOT / "tiledata" / "pirate-isles" / "galleon-quarterdeck-v2" / "parts"
EAST_SAIL_DIR = ROOT / "tiledata" / "pirate-isles" / "galleon-sail-east-v2" / "parts"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)
R = HULL.R
Canvas = HULL.Canvas
T = 16

VDECK_ARR = np.ascontiguousarray(np.rot90(HULL.DECK_ARR, 1))
VW = 16 * T   # 256px master vertical ship width (dx = 0..15)
VCX = VW // 2  # 128px centerline

# Harmonious Teardrop-Galleon Outer Hull Coordinates (distance from canvas edge):
X_OUTER_WAIST = 28  # Hull x = 28..227 (200px athletic midship beam; foam x=21..27 inside dx=1..3!)
X_OUTER_QD = 16     # Sculpted Stern Castle step x = 16..239 (224px beam; +24px baroque overhang!)


def vdeck_px(x: int, y: int) -> RGBA:
    """Phase-locked 64x64 vertical teak deck plank lookup (`(x0, y0) mod 64`)."""
    p = VDECK_ARR[y % 64, x % 64]
    return (int(p[0]), int(p[1]), int(p[2]), 255)


def vdeck_shadow_px(x: int, y: int, depth: int = 1) -> RGBA:
    """Grain-preserving palette-locked cast shadow on vertical teak deck planks."""
    r0, _g0, b0, _ = vdeck_px(x, y)
    fw = R["floorwood"]
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    if depth >= 2:
        if r0 <= 82:
            return dw[1]
        if r0 <= 92:
            return dw[2]
        if r0 <= 111:
            return dw[3]
        return wd[2]
    if r0 <= 82:
        return fw[0] if b0 < 60 else cd[0]
    if r0 <= 92:
        return wd[2]
    if r0 <= 111:
        return fw[1] if b0 < 80 else cd[1]
    return wd[3]


def vgrain(x: int, y: int, salt: int = 0) -> int:
    return HULL.hgrain(y, x, salt)


# ==============================================================================
# 1. WEST (<-) — Pixel-Exact 3/4 Horizontal Mirror of High-Craft East (->)
# ==============================================================================
WEST_MIRRORS: list[tuple[Path, str]] = [
    (EAST_HULL_DIR / "pi-gal-stern-nw.png", "pi-gal-w-stern-ne"),
    (EAST_HULL_DIR / "pi-gal-stern-mid.png", "pi-gal-w-stern-mid"),
    (EAST_HULL_DIR / "pi-gal-stern-sw.png", "pi-gal-w-stern-se"),
    (EAST_HULL_DIR / "pi-gal-bow-north.png", "pi-gal-w-bow-north"),
    (EAST_HULL_DIR / "pi-gal-bow-prow.png", "pi-gal-w-bow-prow"),
    (EAST_HULL_DIR / "pi-gal-bow-south.png", "pi-gal-w-bow-south"),
    (EAST_QD_DIR / "pi-qd-bulk-n.png", "pi-qd-w-bulk-n"),
    (EAST_QD_DIR / "pi-qd-bulk-stairs.png", "pi-qd-w-bulk-stairs"),
    (EAST_QD_DIR / "pi-qd-bulk-door.png", "pi-qd-w-bulk-door"),
    (EAST_QD_DIR / "pi-qd-bulk-stairs-s.png", "pi-qd-w-bulk-stairs-s"),
    (EAST_QD_DIR / "pi-qd-bulk-s.png", "pi-qd-w-bulk-s"),
    (EAST_QD_DIR / "pi-qd-helm-east.png", "pi-qd-w-helm"),
    (EAST_SAIL_DIR / "pi-gal-mast-east.png", "pi-gal-w-mast"),
    (EAST_SAIL_DIR / "pi-gal-foremast-east.png", "pi-gal-w-foremast"),
]


def build_west_mirrors() -> list[tuple[str, Image.Image]]:
    return [
        (pid, Image.open(src).convert("RGBA").transpose(Image.FLIP_LEFT_RIGHT))
        for src, pid in WEST_MIRRORS
    ]


# ==============================================================================
# 2. Directional Top-Left-Lit 3/4 Tumblehome Hull, Wake & Deck Craft Helpers
# ==============================================================================
def build_v_deck_planks() -> Canvas:
    c = Canvas(64, 64)
    for y in range(64):
        for x in range(64):
            c.p(x, y, vdeck_px(x, y))
    return c


def draw_5tone_foam(c: Canvas, x: int, y: int, dist: float, max_d: float, shaded: bool = False) -> None:
    """5-tone ocean wake (`wh[6]->cw[5]->gl[6]->gl[5]/tl[4]->gl[3]->gl[2]`), cooler on lee/starboard shadow."""
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    tl = R["teal"]
    if dist < 0 or dist > max_d or not (0 <= x < c.w and 0 <= y < c.h):
        return
    t = dist / max(1.0, max_d)
    if t < 0.22:
        if shaded:
            c.p(x, y, cw[5] if (x + y) % 3 != 0 else gl[6])
        else:
            c.p(x, y, wh[6] if (x + y) % 3 != 0 else cw[5])
    elif t < 0.48:
        c.p(x, y, (gl[6] if shaded else cw[5]) if vgrain(x, y, 41) < 9 else gl[5 if shaded else 6])
    elif t < 0.72:
        c.p(x, y, gl[5] if (x + y) % 2 == 0 else tl[3 if shaded else 4])
    elif t < 0.88:
        if (x + y) % 2 == 0:
            c.p(x, y, gl[3])
    else:
        if (x + y) % 3 == 0:
            c.p(x, y, gl[2])


def draw_v_hull_side_row(
    c: Canvas,
    y: int,
    *,
    side: str,
    x_outer: int = X_OUTER_WAIST,
    x_deck_edge: int = 64,
    ornate: bool = False,
    y_phase: int = 0,
    sail_shadow: bool = False,
    foam_scale: float = 1.0,
    keep_dx0_clear: bool = False,
) -> None:
    """True 3/4 Top-Left (NW) lit curved tumblehome outer hull + beveled caprail + inner bulwark!"""
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]
    st = R["steel"]
    ms = R["moss"]
    tl = R["teal"]

    is_port = side == "w"
    yy = y + y_phase
    w_wave = HULL.wake_wave(yy + (0 if is_port else 13), 32)
    foam_d = (5.0 + w_wave * 1.4) * foam_scale
    if foam_d > 0.5:
        for fk in range(int(foam_d) + 2):
            lx = x_outer - 1 - fk
            if lx >= 0:
                if keep_dx0_clear and lx < 16:
                    continue
                px = lx if is_port else (VW - 1 - lx)
                draw_5tone_foam(c, px, y, float(fk), foam_d, shaded=(not is_port) or sail_shadow)

    span = max(18, x_deck_edge - x_outer)
    hull_w = max(9, min(18, span - 17))
    cap_w = 10
    inner_w = max(4, span - hull_w - cap_w)

    g = vgrain(x_outer, yy, 17 if is_port else 53)
    stanchion = (yy % 16) in (0, 1, 2)
    pin_rack = (yy % 16) in (7, 8, 9, 10)
    knee = (yy % 16) in (0, 1, 2, 15)

    def put_lx(lx: int, col: RGBA) -> None:
        c.p(lx if is_port else (VW - 1 - lx), y, col)

    # 1) 3/4 Tumblehome Lapstrake Exterior Hull + Waterline + Royal Crimson/Gold Wale
    for d in range(hull_w):
        lx = x_outer + d
        if d == 0 or d == hull_w - 1:
            put_lx(lx, dw[0])
        elif d <= 2:
            if is_port and not sail_shadow:
                put_lx(lx, tl[2] if (yy + d) % 3 == 0 else (ms[2] if g < 10 else ms[1]))
            else:
                put_lx(lx, ms[0] if (yy + d) % 4 == 0 else (tl[1] if g < 9 else ms[1]))
        elif d >= hull_w - 4:
            sub = d - (hull_w - 4)
            if sub == 0:
                if ornate:
                    put_lx(lx, (yl[5] if is_port else yl[4]) if yy % 3 != 0 else ch[6])
                else:
                    put_lx(lx, ch[6] if (is_port and yy % 4 != 0) else ch[4])
            elif sub == 1:
                if sail_shadow:
                    put_lx(lx, rd[1] if is_port else rd[0])
                elif is_port:
                    put_lx(lx, rd[4] if (ornate and yy % 5 != 0) else rd[3])
                else:
                    put_lx(lx, rd[2] if ornate else rd[1])
            else:
                if ornate:
                    put_lx(lx, yl[4] if (is_port and yy % 2 == 0) else ch[5])
                else:
                    put_lx(lx, rd[2] if (is_port and not sail_shadow) else rd[0])
        else:
            plank_idx = (d - 3) // 3
            plank_sub = (d - 3) % 3
            is_seam = (plank_sub == 0) or ((yy + plank_idx * 5) % 16 == 0)
            if is_seam:
                put_lx(lx, dw[1] if (is_port and not sail_shadow) else dw[0])
            elif is_port and not sail_shadow:
                put_lx(lx, wd[4] if (plank_sub == 2 and g < 11) else (wd[3] if g < 12 else dw[4]))
            else:
                put_lx(lx, dw[4] if (plank_sub == 2 and g < 10 and not sail_shadow) else (dw[3] if g < 11 else dw[2]))

    if ornate and hull_w >= 14 and (yy % 16) in (6, 7, 8, 9):
        mid_h = x_outer + hull_w // 2
        if (yy % 16) in (6, 9):
            put_lx(mid_h, yl[4] if is_port else ch[5])
        else:
            put_lx(mid_h - 1, dw[0])
            put_lx(mid_h, R["orange"][5] if is_port else R["orange"][4])
            put_lx(mid_h + 1, ch[5])

    if (not ornate) and (yy % 16) in (2, 3):
        put_lx(x_outer + 5, st[5] if is_port else st[3])
        put_lx(x_outer + 6, st[2])

    # 2) Heavy Beveled Teak Caprail
    x_cap = x_outer + hull_w
    for d in range(cap_w):
        lx = x_cap + d
        if d == cap_w - 1:
            put_lx(lx, dw[0])
            continue
        bevel_t = d / float(cap_w - 2) if is_port else (1.0 - d / float(cap_w - 2))
        if ornate and stanchion and 1 <= d <= cap_w - 3:
            put_lx(lx, yl[5] if (bevel_t < 0.45 and not sail_shadow) else (ch[6] if bevel_t < 0.75 else ch[4]))
        elif pin_rack and d in (3, 4, 5) and (yy % 2 == 0):
            put_lx(lx, yl[4] if (d == 4 and not sail_shadow) else ch[5])
        elif sail_shadow:
            put_lx(lx, cd[3] if bevel_t < 0.35 else (wd[3] if bevel_t < 0.75 else dw[3]))
        elif bevel_t < 0.28:
            put_lx(lx, yl[4] if (ornate and yy % 6 == 0) else (cd[6] if g % 4 != 0 else fw[5]))
        elif bevel_t < 0.65:
            put_lx(lx, cd[5] if g < 11 else fw[4])
        else:
            put_lx(lx, cd[3] if not stanchion else wd[3])

    # 3) Recessed Inner Bulwark Wainscoting & Hanging Timber Knees
    x_in = x_cap + cap_w
    for d in range(inner_w):
        lx = x_in + d
        if d == inner_w - 1:
            put_lx(lx, dw[0] if is_port else dw[1])
        elif is_port or sail_shadow:
            if knee:
                put_lx(lx, wd[4] if (d == 0 and not sail_shadow) else wd[2])
            else:
                put_lx(lx, wd[2] if d <= 1 else dw[2])
        else:
            if knee:
                put_lx(lx, cd[5] if d == 0 else cd[4])
            elif pin_rack and d == 1:
                put_lx(lx, yl[4] if yy % 2 == 0 else ch[5])
            else:
                put_lx(lx, fw[4] if (d <= 1 and g < 11) else wd[4])


def stamp_waist_edge_shadow(c: Canvas, y: int, y_deck: int, *, stbd_shade: bool = False) -> None:
    """Crisp grain-locked directional deck shadow inside `x=62..63` (Port) & `x=192` (Starboard)."""
    c.p(62, y, vdeck_shadow_px(62, y_deck, depth=2))
    c.p(63, y, vdeck_shadow_px(63, y_deck, depth=1))
    c.p(VW - 64, y, vdeck_shadow_px(VW - 64, y_deck, depth=2 if stbd_shade else 1))


def build_v_rail(side: str, ornate: bool = False) -> Canvas:
    """`64x32` (`4x2` tiles) Port or Starboard Gunwale & Tumblehome Hull piece."""
    full = Canvas(VW, 32)
    x_out = X_OUTER_QD if ornate else X_OUTER_WAIST
    x_deck = 52 if ornate else 64
    for y in range(32):
        if ornate:
            for x in range(50, 64):
                rx = x if side == "w" else (VW - 1 - x)
                full.p(rx, y, vdeck_px(rx, y))
        draw_v_hull_side_row(
            full,
            y,
            side=side,
            x_outer=x_out,
            x_deck_edge=x_deck,
            ornate=ornate,
            keep_dx0_clear=not ornate,
        )
        if not ornate:
            if side == "w":
                full.p(62, y, vdeck_shadow_px(62, y, depth=2))
                full.p(63, y, vdeck_shadow_px(63, y, depth=1))
            else:
                full.p(VW - 64, y, vdeck_shadow_px(VW - 64, y, depth=1))
        elif side == "w":
            full.p(52, y, vdeck_shadow_px(52, y, depth=2))
            full.p(53, y, vdeck_shadow_px(53, y, depth=1))

    dw = R["darkwood"]
    cr = R["cream"]
    yl = R["yellow"]
    ch = R["cha"]
    if not ornate:
        rcx = 58 if side == "w" else (VW - 59)
        rcy = 22 if side == "w" else 11
        full.ellipse(rcx, rcy, 3.0, 2.2, dw[0])
        full.ellipse(rcx, rcy, 2.1, 1.3, cr[4] if side == "e" else cr[2])
        full.p(rcx, rcy, dw[2])
    else:
        scx = 38 if side == "w" else (VW - 39)
        scy = 14 if side == "w" else 18
        full.rect(scx - 2, scy - 2, scx + 2, scy + 2, dw[0])
        full.rect(scx - 1, scy - 1, scx + 1, scy + 1, ch[6])
        full.p(scx, scy - 1, yl[5])

    return full.crop(0 if side == "w" else VW - 64, 0, 64, 32)


def build_v_cannon(side: str) -> Canvas:
    """`64x32` (`4x2` tiles) Projecting Broadside Naval Cannon (`0px` seam with `pi-gal-v-rail-*`!)."""
    full = Canvas(VW, 32)
    is_port = side == "w"
    for y in range(32):
        swell = int(round(2.5 * (math.sin(math.pi * y / 31.0) ** 1.4)))
        draw_v_hull_side_row(full, y, side=side, x_outer=X_OUTER_WAIST - swell, x_deck_edge=64, ornate=False)
        if is_port:
            full.p(62, y, vdeck_shadow_px(62, y, depth=2))
            full.p(63, y, vdeck_shadow_px(63, y, depth=1))
        else:
            full.p(VW - 64, y, vdeck_shadow_px(VW - 64, y, depth=1))

    dw = R["darkwood"]
    st = R["steel"]
    kr = R["kuro"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]
    cr = R["cream"]

    def put_s(lx: int, y: int, col: RGBA) -> None:
        full.p(lx if is_port else (VW - 1 - lx), y, col)

    for y in range(9, 23):
        for lx in range(35, 56):
            put_s(lx, y, dw[0] if y in (9, 22) else (rd[2] if y in (10, 21) else dw[2]))
        put_s(36, y, yl[4] if (is_port and y == 10) else ch[5])

    for ry0, ry1 in ((7, 12), (24, 19)):
        put_s(53, ry0, yl[4])
        for i in range(10):
            put_s(49 + i, ry0 + int(round((ry1 - ry0) * i / 9.0)), cr[3] if i % 2 == 0 else ch[4])

    for y in range(10, 22):
        for lx in range(44, 61):
            if y in (10, 21) or lx in (44, 60):
                put_s(lx, y, dw[0])
            elif y in (11, 12):
                put_s(lx, y, rd[4] if y == 11 else rd[3])
            elif y in (19, 20):
                put_s(lx, y, rd[2] if y == 19 else rd[1])
            else:
                put_s(lx, y, rd[3] if y < 16 else rd[1])
    for wx in (46, 56):
        for wy in (9, 22):
            for dx in range(3):
                put_s(wx + dx, wy, dw[0] if dx in (0, 2) else ch[6])
                put_s(wx + dx, wy + (-1 if wy == 9 else 1), dw[1] if dx != 1 else yl[4])

    # Cast-iron tapered broadside barrel projecting out to `lx = 7` (`242px` total span!)
    for lx in range(7, 52):
        half_h = 3 if (lx <= 10 or lx >= 35) else 2
        is_ring = lx in (10, 22, 35, 47)
        if lx in (22, 35):
            half_h += 1
        for dy in range(-half_h, half_h + 1):
            y = 15 + dy
            if dy in (-half_h, half_h) or lx in (7, 51):
                col = kr[0]
            elif dy == -half_h + 1:
                col = st[6] if is_ring else (st[5] if is_port else st[4])
            elif dy <= 0:
                col = st[4] if is_ring else st[3]
            else:
                col = st[1] if dy < half_h - 1 else kr[1]
            put_s(lx, y, col)
    put_s(6, 14, kr[0])
    put_s(6, 15, dw[0])
    put_s(6, 16, dw[0])
    put_s(6, 17, kr[0])
    put_s(52, 15, yl[5])
    put_s(52, 16, ch[6])
    put_s(53, 15, dw[0])

    sy0 = 4 if is_port else 24
    for bx, by in ((57, sy0 + 2), (59, sy0 + 2), (58, sy0)):
        put_s(bx, by, st[5])
        put_s(bx + 1, by, st[2])
        put_s(bx, by + 1, st[1])
        put_s(bx + 1, by + 1, kr[0])

    return full.crop(0 if is_port else VW - 64, 0, 64, 32)


def draw_stairs_v_rich(c: Canvas, x0: int, y0: int, w: int, h: int, *, ascend: str) -> None:
    """3/4 carved teak companionway flight with Top-Left lit mahogany handrails & brass newel posts."""
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    ch = R["cha"]
    yl = R["yellow"]

    step_h = 5
    for dy in range(h):
        y = y0 + dy
        local = dy % step_h
        for dx in range(w):
            x = x0 + dx
            g = vgrain(x, y, 71)
            if dx in (0, w - 1):
                c.p(x, y, dw[0])
            elif dx in (1, 2, w - 3, w - 2):
                is_newel = dy in (0, 1, 2, h - 3, h - 2, h - 1)
                if is_newel:
                    c.p(x, y, yl[5] if (dy in (0, h - 3) and dx in (1, w - 2)) else ch[6])
                else:
                    c.p(x, y, cd[6] if dx in (1, w - 3) else wd[3])
            else:
                in_rail_shade = dx in (3, 4)
                if ascend == "south":
                    if local == 0:
                        c.p(x, y, dw[0])
                    elif local == 1:
                        c.p(x, y, ch[6] if (dx % 4 != 0 and not in_rail_shade) else cd[4])
                    elif local in (2, 3):
                        c.p(x, y, wd[3] if in_rail_shade else (fw[4] if g < 10 else cd[4]))
                    else:
                        c.p(x, y, dw[2])
                else:
                    if local == step_h - 1:
                        c.p(x, y, dw[0])
                    elif local == 0:
                        c.p(x, y, yl[4] if (dx % 5 == 0 and not in_rail_shade) else fw[5])
                    elif local in (1, 2):
                        c.p(x, y, wd[3] if in_rail_shade else (fw[3] if g < 10 else wd[4]))
                    else:
                        c.p(x, y, dw[2])


def stamp_pitched_skylight_v(c: Canvas, cx: int, cy: int, w: int = 28, h: int = 12) -> None:
    """Pitched Teak & Brass Cabin Skylight with warm glowing candlelit amber panes."""
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]

    x0 = cx - w // 2
    y0 = cy - h // 2
    c.rect(x0 + 1, y0 + h, x0 + w, y0 + h + 1, dw[1])
    c.rect(x0, y0, x0 + w - 1, y0 + h - 1, dw[0])
    c.rect(x0 + 1, y0 + 1, x0 + w - 2, y0 + h - 2, wd[3])
    c.hline(x0 + 1, x0 + w - 2, y0 + 1, cd[6])
    mid_y = y0 + h // 2 - 1
    c.hline(x0 + 1, x0 + w - 2, mid_y, yl[5])
    c.hline(x0 + 1, x0 + w - 2, mid_y + 1, ch[5])

    for py in range(y0 + 2, y0 + h - 2):
        if py in (mid_y, mid_y + 1):
            continue
        for px in range(x0 + 3, x0 + w - 3):
            rel = px - (x0 + 3)
            if rel in (5, 10, 11, 16):
                c.p(px, py, ch[5] if rel in (10, 11) else wd[4])
            elif py < mid_y:
                c.p(px, py, rt[6] if py == mid_y - 1 else og[4])
            else:
                c.p(px, py, yl[4] if (py == mid_y + 2 and px % 2 == 0) else (rt[6] if py == mid_y + 2 else og[5]))
    for bx, by in ((x0 + 1, y0 + 1), (x0 + w - 2, y0 + 1), (x0 + 1, y0 + h - 2), (x0 + w - 2, y0 + h - 2)):
        c.p(bx, by, yl[5])


def draw_capstan_and_bell(c: Canvas, cx: int, cy: int) -> None:
    """Octagonal Teak & Brass Anchor Capstan with radial bars, coiled hemp cable & arched Ship's Bell."""
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    cr = R["cream"]

    c.ellipse(cx + 1, cy + 3, 10.5, 5.5, dw[1])
    c.ellipse(cx, cy + 2, 9.0, 4.8, dw[0])
    c.ellipse(cx, cy + 2, 7.8, 3.8, cr[3])
    c.ellipse(cx, cy + 2, 5.8, 2.8, ch[4])
    for a_deg in (20, 80, 140, 200, 260, 320):
        rad = math.radians(a_deg)
        x1 = int(round(cx + math.cos(rad) * 11.0))
        y1 = int(round(cy - 2 + math.sin(rad) * 6.0))
        c.line(cx, cy - 2, x1, y1, dw[0], 2)
        c.line(cx, cy - 2, x1, y1, cd[5] if x1 <= cx else wd[4], 1)
        c.p(x1, y1, yl[4])
    c.rect(cx - 4, cy - 5, cx + 4, cy + 2, dw[0])
    c.rect(cx - 3, cy - 4, cx + 3, cy + 1, wd[4])
    c.vline(cx - 2, cy - 4, cy + 1, cd[5])
    c.ellipse(cx, cy - 5, 4.5, 2.5, dw[0])
    c.ellipse(cx, cy - 5, 3.5, 1.7, ch[6])
    c.p(cx - 1, cy - 5, yl[5])
    c.p(cx, cy - 5, yl[5])

    bx, by = cx - 23, cy + 7
    c.rect(bx - 3, by - 5, bx + 3, by + 3, dw[0])
    c.vline(bx - 2, by - 4, by + 2, cd[5])
    c.vline(bx + 2, by - 4, by + 2, wd[3])
    c.hline(bx - 2, bx + 2, by - 4, ch[6])
    c.rect(bx - 1, by - 2, bx + 1, by + 1, yl[5])
    c.p(bx + 1, by, ch[5])
    c.p(bx, by + 2, yl[4])

    rx, ry = cx + 22, cy + 7
    c.ellipse(rx + 1, ry + 1, 5.0, 3.2, dw[1])
    c.ellipse(rx, ry, 4.6, 2.9, dw[0])
    c.ellipse(rx, ry, 3.6, 2.0, cr[4])
    c.ellipse(rx, ry, 2.2, 1.1, cr[2])
    c.p(rx, ry, dw[2])


def draw_helm_ornate(c: Canvas, cx: int, cy: int) -> None:
    """3/4 Mahogany & Brass Ship's Wheel on Grated Teak Dais + Glowing Brass Binnacle."""
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]

    c.rect(cx - 12, cy + 4, cx + 13, cy + 10, dw[1])
    c.rect(cx - 13, cy + 3, cx + 12, cy + 8, dw[0])
    c.rect(cx - 12, cy + 4, cx + 11, cy + 7, wd[3])
    c.hline(cx - 12, cx + 11, cy + 4, cd[5])
    for gx in range(cx - 10, cx + 10, 3):
        c.vline(gx, cy + 5, cy + 6, dw[1])

    c.rect(cx - 3, cy - 10, cx + 3, cy - 4, dw[0])
    c.rect(cx - 2, cy - 9, cx + 2, cy - 5, ch[6])
    c.hline(cx - 2, cx + 2, cy - 9, yl[5])
    c.rect(cx - 1, cy - 7, cx + 1, cy - 6, og[5])
    c.p(cx, cy - 7, rt[6])
    c.p(cx - 4, cy - 7, yl[5])
    c.p(cx + 4, cy - 7, ch[6])

    for sp in range(8):
        rad = sp * math.pi / 4.0
        x1 = int(round(cx + math.cos(rad) * 11.0))
        y1 = int(round(cy + math.sin(rad) * 7.2))
        c.line(cx, cy, x1, y1, dw[0], 2)
        c.line(cx, cy, x1, y1, yl[4] if x1 <= cx and y1 <= cy else ch[5], 1)
        c.p(x1, y1, yl[5])
    for a in range(48):
        rad = a * math.pi * 2.0 / 48.0
        for r_scale, col in ((1.0, dw[0]), (0.85, ch[6]), (0.74, wd[3])):
            wx = int(round(cx + math.cos(rad) * 9.0 * r_scale))
            wy = int(round(cy + math.sin(rad) * 5.8 * r_scale))
            c.p(wx, wy, yl[5] if (r_scale == 0.85 and wx <= cx and wy <= cy) else col)
    c.ellipse(cx, cy, 2.5, 1.8, dw[0])
    c.ellipse(cx, cy, 1.5, 1.1, yl[5])


def draw_pirate_ensign(c: Canvas, x0: int, y0: int) -> None:
    """Asymmetric wind-whipped Jolly Roger Stern Ensign on raked gilded staff."""
    dw = R["darkwood"]
    kr = R["kuro"]
    rd = R["red"]
    yl = R["yellow"]
    wh = R["white"]
    ch = R["cha"]

    c.line(x0, y0 + 19, x0 - 2, y0, dw[0], 2)
    c.line(x0 + 1, y0 + 18, x0 - 1, y0 + 1, ch[6], 1)
    c.p(x0 - 2, y0 - 1, yl[5])

    for dx in range(1, 23):
        u = dx / 22.0
        wave = int(round(math.sin(dx * 0.36) * 1.7 - u * 2.0))
        fx = x0 - 1 + dx
        h_flag = max(6, int(round(10 - u * 2.2)))
        for dy in range(h_flag):
            if dx >= 19 and (h_flag // 2 - 1 <= dy <= h_flag // 2 + 1):
                continue
            fy = y0 + 1 + dy + wave
            if dy in (0, h_flag - 1) or dx == 22:
                c.p(fx, fy, dw[0])
            elif dy in (1, h_flag - 2):
                c.p(fx, fy, rd[4] if dy == 1 else rd[2])
            else:
                c.p(fx, fy, kr[3] if (dx < 11 and dy < 5) else (kr[2] if (dx + dy) % 4 < 2 else kr[1]))
    sx, sy = x0 + 8, y0 + 5
    c.rect(sx - 2, sy - 2, sx + 2, sy, wh[6])
    c.p(sx - 1, sy - 1, dw[0])
    c.p(sx + 1, sy - 1, dw[0])
    c.hline(sx - 2, sx + 2, sy - 2, rd[4])
    c.p(sx - 3, sy + 1, wh[5])
    c.p(sx + 3, sy + 1, wh[5])


def draw_vertical_stern_lantern(c: Canvas, cx: int, cy: int, grand: bool = False) -> None:
    """Hexagonal gilded brass stern lantern with Top-Left sunlit dome & warm candlelit glass."""
    dw = R["darkwood"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]

    rx = 5 if grand else 4
    ry = 6 if grand else 5
    c.p(cx, cy - ry - 3, yl[5])
    c.vline(cx, cy - ry - 2, cy - ry, ch[6])
    for dy in range(3):
        hw = 1 + dy + (1 if grand and dy == 2 else 0)
        for px in range(cx - hw, cx + hw + 1):
            if px in (cx - hw, cx + hw):
                c.p(px, cy - ry + dy, dw[1])
            else:
                c.p(px, cy - ry + dy, yl[5] if px <= cx else ch[5])
    y_top = cy - ry + 3
    y_bot = cy + ry - 2
    for py in range(y_top, y_bot + 1):
        t = (py - y_top) / max(1.0, float(y_bot - y_top))
        hw = int(round(rx - t * 1.2))
        for px in range(cx - hw, cx + hw + 1):
            if px in (cx - hw, cx + hw):
                c.p(px, py, dw[0])
            elif px == cx:
                c.p(px, py, yl[4] if py % 3 == 0 else ch[5])
            else:
                d = abs(px - cx) / max(1.0, float(hw))
                dy_n = abs(py - (y_top + y_bot) * 0.45) / max(1.0, (y_bot - y_top) * 0.55)
                rad = math.hypot(d * 0.8, dy_n * 0.85)
                c.p(px, py, rt[6] if rad < 0.48 else (og[5] if rad < 0.78 else og[4]))
    c.hline(cx - (rx - 1), cx + (rx - 1), y_bot + 1, ch[5])
    c.hline(cx - (rx - 2), cx + (rx - 2), y_bot + 2, dw[1])
    c.vline(cx, y_bot + 2, y_bot + 4, dw[0])
    c.p(cx, y_bot + 2, yl[5])


def draw_golden_figurehead_v(c: Canvas, cx: int, y0: int, *, south: bool = False) -> None:
    """Sculpted Top-Left-lit Golden Sea-Lion Figurehead + Flowing Gilded Trailboard Scrollwork."""
    dw = R["darkwood"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]
    wh = R["white"]

    for sgn in (-1, 1):
        for i in range(20):
            t = i / 19.0
            sx = int(round(cx + sgn * (4 + t * 25)))
            sy = y0 + (int(round(13 - t * 15)) if south else int(round(11 + t * 15)))
            c.p(sx, sy - 1, dw[0])
            c.p(sx, sy, (yl[5] if sgn < 0 else yl[4]) if i % 3 != 0 else ch[6])
            c.p(sx, sy + 1, ch[5] if sgn < 0 else ch[4])

    for dy in range(22):
        y = y0 + dy
        ny = (21 - dy) / 21.0 if south else dy / 21.0
        if ny < 0.25:
            hw = 3 + int(ny * 13)
        elif ny < 0.58:
            hw = 6 - int((ny - 0.25) * 3)
        else:
            hw = 5 - int((ny - 0.58) * 4)
        hw = max(2, hw)
        for dx in range(-hw, hw + 1):
            if abs(dx) == hw or dy in (0, 21):
                c.p(cx + dx, y, dw[0])
            elif dx <= -hw + 2:
                c.p(cx + dx, y, wh[6] if (dy % 4 == 0 and ny < 0.5) else yl[5])
            elif dx <= 0:
                c.p(cx + dx, y, rt[6] if ny < 0.38 else yl[4])
            elif dx <= hw - 2:
                c.p(cx + dx, y, og[5] if ny < 0.45 else ch[6])
            else:
                c.p(cx + dx, y, ch[4])
    ey = y0 + (15 if south else 6)
    c.p(cx - 2, ey, dw[0])
    c.p(cx + 2, ey, dw[0])
    c.p(cx - 1, ey + (2 if south else -2), wh[6])


def draw_flush_bower_anchors(c: Canvas, y_anchor: int, x_hull_outer: int) -> None:
    """Sleek forged-iron Bower Anchors & compact 4px cathead brackets tucked flush to curved bow cheeks (matches `EAST`!)."""
    dw = R["darkwood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    st = R["steel"]
    cr = R["cream"]

    for sgn in (-1, 1):
        is_port = sgn < 0
        # Compact 4px angled cathead corbel bracket (never breaks the hydrodynamic bow curve!)
        bx_out = (x_hull_outer - 3) if is_port else (VW - 1 - x_hull_outer + 3)
        bx_in = (x_hull_outer + 12) if is_port else (VW - 1 - x_hull_outer - 12)
        xa, xb = min(bx_out, bx_in), max(bx_out, bx_in)
        c.rect(xa, y_anchor - 9, xb, y_anchor - 5, dw[0])
        c.hline(xa + 1, xb - 1, y_anchor - 8, cd[6] if is_port else cd[5])
        c.hline(xa + 1, xb - 1, y_anchor - 7, ch[5])
        c.p(bx_out + (1 if is_port else -1), y_anchor - 8, yl[5])

        # Bower anchor tucked neatly against the curved outer bow timber strakes!
        ax = (x_hull_outer + 3) if is_port else (VW - 1 - (x_hull_outer + 3))
        c.vline(ax, y_anchor - 5, y_anchor - 2, cr[3] if is_port else cr[2])
        c.rect(ax - 4, y_anchor - 2, ax + 4, y_anchor, dw[0])
        c.hline(ax - 3, ax + 3, y_anchor - 1, ch[6] if is_port else ch[5])
        c.rect(ax - 1, y_anchor - 3, ax + 1, y_anchor + 9, dw[0])
        c.vline(ax, y_anchor - 2, y_anchor + 8, st[5] if is_port else st[4])
        for fdx in range(-4, 5):
            fdy = y_anchor + 9 - (abs(fdx) * abs(fdx)) // 6
            c.p(ax + fdx, fdy, st[5] if fdx <= 0 else st[3])
            c.p(ax + fdx, fdy + 1, dw[0])
        c.p(ax - 4, y_anchor + 6, st[6] if is_port else st[4])
        c.p(ax + 4, y_anchor + 6, st[4])


# ==============================================================================
# 3. NORTH-FACING GALLEON (^) — Continuous Parabolic Bow, Aft Overlook & Stern
# ==============================================================================
def build_north_bow() -> Canvas:
    """`16x8` (`256x128`) Continuous Parabolic Ogive Cutwater Bow expanding smoothly
    from razor prow (`8px`) into athletic `200px` Waist (`X_OUTER_WAIST = 28`, ZERO pinch!),
    with Stepped +1-Tile Forecastle Deck, Capstan, Flush Bower Anchors & Wind-Angled Spritsail!
    """
    H = 8 * T  # 128px
    c = Canvas(VW, H)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]
    st = R["steel"]
    kr = R["kuro"]
    ink = R["ink"]
    cr = R["cream"]
    og = R["orange"]
    rt = R["rooftile"]

    y_prow = 28
    y_curve_end = 122  # Monotonically widens all the way into `X_OUTER_WAIST = 28` (`0px` pinch!)

    def x_outer_at(y: int) -> int:
        if y < y_prow:
            return VCX
        if y >= y_curve_end:
            return X_OUTER_WAIST
        t = (y - y_prow) / float(y_curve_end - y_prow)
        # Pure continuous convex galleon ogive curve (`sin(t * pi/2)^1.22`) — tangent=vertical at y_curve_end!
        curve = math.sin(t * math.pi * 0.5) ** 1.22
        hw = 5.0 + (float(VCX - X_OUTER_WAIST) - 5.0) * curve
        return int(round(VCX - hw))

    # 1) Churning Asymmetric 5-Tone V-Shaped Bow Wave Plumes (`y = 20..127`)
    for y in range(y_prow - 8, H):
        xo = x_outer_at(max(y_prow, y))
        for is_port in (True, False):
            w = HULL.wake_wave(y + (0 if is_port else 13), 32)
            bow_boost = max(0.0, 1.0 - max(0, y - y_prow) / 88.0) * 3.0
            max_d = 5.0 + bow_boost + w * 1.4
            for fk in range(int(max_d) + 3):
                lx = xo - 1 - fk
                if y >= 112 and lx < 16:
                    continue
                px = lx if is_port else (VW - 1 - lx)
                if y < y_prow and abs(px - VCX) > (y_prow - y) * 1.5 + 5:
                    continue
                draw_5tone_foam(c, px, y, float(fk), max_d, shaded=not is_port)

    # 2) Elevated Forecastle Interior Planks, Open Beakhead Grating & Curved 3/4 Gunwales
    for y in range(y_prow, H):
        xo = x_outer_at(y)
        # Forecastle rail thickness transitions smoothly from 26px (bow) -> 36px (waist `28..64`)
        t_w = min(1.0, max(0.0, (y - y_prow) / float(y_curve_end - y_prow)))
        rail_span = int(round(25.0 + 11.0 * (t_w ** 1.3)))
        x_deck_l = min(VCX, xo + rail_span)
        x_deck_r = VW - 1 - x_deck_l
        for x in range(x_deck_l, x_deck_r + 1):
            if y < y_prow + 26:
                if (x % 4 == 0) or (y % 4 == 0):
                    c.p(x, y, cd[4] if (x + y) % 2 == 0 else wd[3])
                else:
                    c.p(x, y, dw[0])
            else:
                c.p(x, y, vdeck_px(x, y))

        ornate_fc = y <= 104
        draw_v_hull_side_row(c, y, side="w", x_outer=xo, x_deck_edge=x_deck_l, ornate=ornate_fc, foam_scale=0.0)
        draw_v_hull_side_row(c, y, side="e", x_outer=xo, x_deck_edge=x_deck_l, ornate=ornate_fc, foam_scale=0.0)
        if y >= 106 and x_deck_l >= 63:
            stamp_waist_edge_shadow(c, y, y)
        elif x_deck_l < VCX - 4:
            c.p(x_deck_l, y, vdeck_shadow_px(x_deck_l, y, depth=2))
            c.p(x_deck_l + 1, y, vdeck_shadow_px(x_deck_l + 1, y, depth=1))

    # Gilded Forecastle Sheer-Step Finial Scrolls on the caprails at `y = 104`!
    for sx, is_p in ((48, True), (VW - 49, False)):
        c.ellipse(sx, 104, 3.2, 3.2, dw[0])
        c.ellipse(sx, 104, 2.0, 2.0, yl[5] if is_p else yl[4])
        c.p(sx, 104, ch[6])

    # 3) Sleek Flush Bower Anchors (`y = 74`) + Octagonal Anchor Capstan & Ship's Bell (`y = 74`)!
    draw_flush_bower_anchors(c, 76, x_outer_at(76))
    draw_capstan_and_bell(c, VCX, 74)

    # 4) 3/4 South-Facing Stepped Forecastle Bulkhead, Glowing Portholes & Central Stairs (`y = 96..115`)
    for y in range(96, 112):
        for x in range(56, VW - 56):
            if 112 <= x < 144:
                continue
            if y in (96, 111) or x in (56, VW - 57):
                c.p(x, y, dw[0])
            elif y == 97:
                c.p(x, y, cd[6] if x % 4 != 0 else yl[5])
            elif y == 98:
                c.p(x, y, fw[5] if x % 3 != 0 else cd[5])
            elif y == 99:
                c.p(x, y, dw[1])
            elif y == 100:
                c.p(x, y, yl[4] if x % 3 != 0 else ch[6])
            elif y in (101, 102):
                c.p(x, y, rd[3] if y == 101 else rd[1])
            elif y == 103:
                c.p(x, y, dw[0])
            else:
                if (x % 8) in (2, 3):
                    c.p(x, y, cd[4] if (x % 8) == 2 else wd[3])
                else:
                    c.p(x, y, wd[3] if (y % 3 != 0) else dw[3])
    for px in (84, VW - 85):
        c.ellipse(px, 106, 3.8, 3.2, dw[0])
        c.ellipse(px, 106, 2.8, 2.2, ch[6])
        c.ellipse(px, 106, 1.8, 1.4, og[5])
        c.p(px, 106, rt[6])
    for x in range(62, VW - 62):
        if not (112 <= x < 144):
            c.p(x, 112, vdeck_shadow_px(x, 112, depth=2))
            c.p(x, 113, vdeck_shadow_px(x, 113, depth=2))
            c.p(x, 114, vdeck_shadow_px(x, 114, depth=1))
    for sx in (110, 145):
        c.rect(sx - 1, 95, sx + 1, 112, dw[0])
        c.vline(sx, 96, 111, yl[4] if sx < VCX else ch[6])
        c.p(sx, 95, yl[5])
    draw_stairs_v_rich(c, 112, 97, 32, 23, ascend="north")

    # 5) Golden Sea-Lion Figurehead + Wind-Angled (`~8 deg`) Analytical Spritsail & Bowsprit!
    draw_golden_figurehead_v(c, VCX, 24, south=False)

    c.line(VCX, 4, VCX - 50, 56, cr[3], 1)
    c.line(VCX, 4, VCX + 46, 51, cr[2], 1)
    c.line(VCX - 42, 24, VCX - 56, 62, cr[2], 1)
    c.line(VCX + 42, 17, VCX + 52, 56, cr[1], 1)

    # Analytical scanline wind-angled spritsail (0 pinholes!)
    for sx in range(VCX - 41, VCX + 44):
        u = (sx - (VCX - 41)) / 84.0
        nx = (u - 0.5) * 2.0
        bell = math.sin(u * math.pi)
        y_yard = 21.0 - 3.5 * nx
        y_head = int(round(y_yard - 3.0 - 11.5 * bell))
        y_foot = int(round(y_yard - 1.0 - 2.2 * bell))
        for sy in range(y_head, y_foot + 1):
            is_edge = sx in (VCX - 41, VCX + 43) or sy in (y_head, y_foot)
            is_trim = not is_edge and (sx in (VCX - 40, VCX + 42) or sy == y_head + 1)
            if is_edge:
                c.p(sx, sy, ink[0])
            elif is_trim:
                c.p(sx, sy, rd[3] if u < 0.65 else rd[2])
            else:
                v = (sy - y_head) / max(1.0, float(y_foot - y_head))
                lit = bell * (1.0 - 0.55 * v)
                c.p(sx, sy, kr[4] if lit > 0.62 else (kr[3] if lit > 0.34 else kr[2]))

    SAIL.draw_angled_yardarm(c, VCX - 44, 24, VCX + 44, 17, thick=3)

    for y in range(1, 54):
        hw = 1 if y < 12 else (2 if y < 34 else 3)
        is_band = (y % 9) == 0
        for dx in range(-hw, hw + 1):
            if abs(dx) == hw or y == 1:
                c.p(VCX + dx, y, dw[0])
            elif is_band:
                c.p(VCX + dx, y, st[5] if dx <= 0 else st[2])
            elif dx < 0:
                c.p(VCX + dx, y, cd[6] if dx == -hw + 1 else fw[5])
            elif dx == 0:
                c.p(VCX + dx, y, cd[4])
            else:
                c.p(VCX + dx, y, wd[3])
    c.p(VCX, 0, yl[5])
    return c


def build_north_bulkhead() -> Canvas:
    """`16x3` (`256x48`) True 3/4 North-Facing Stepped Quarterdeck Overlook & `+24px` Baroque Hance Step!"""
    H = 3 * T  # 48px
    c = Canvas(VW, H)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]

    for y in range(H):
        t = y / float(H - 1)
        s = t * t * (3.0 - 2.0 * t)
        xo = int(round(X_OUTER_WAIST + (X_OUTER_QD - X_OUTER_WAIST) * s))
        xd = int(round(64.0 + (52.0 - 64.0) * s))
        for x in range(xd, VW - xd):
            c.p(x, y, vdeck_px(x, y))
        ornate = s >= 0.35
        draw_v_hull_side_row(c, y, side="w", x_outer=xo, x_deck_edge=xd, ornate=ornate, y_phase=16)
        draw_v_hull_side_row(c, y, side="e", x_outer=xo, x_deck_edge=xd, ornate=ornate, y_phase=16)
        c.p(xd, y, vdeck_shadow_px(xd, y, depth=2))
        c.p(xd + 1, y, vdeck_shadow_px(xd + 1, y, depth=1))
    for y in range(3):
        stamp_waist_edge_shadow(c, y, y)

    for sx, is_p in ((26, True), (VW - 27, False)):
        c.ellipse(sx, 23, 3.8, 3.8, dw[0])
        c.ellipse(sx, 23, 2.5, 2.5, yl[5] if is_p else yl[4])
        c.p(sx, 23, ch[6])

    # Northward Cast Shadow onto lower Waist deck (`y = 11..18`)
    for y in range(11, 19):
        depth = 2 if y >= 15 else 1
        for x in range(58, VW - 58):
            if (66 <= x < 92) or (164 <= x < 190):
                continue
            c.p(x, y, vdeck_shadow_px(x, y, depth=depth))

    # Pitched Mahogany & Brass Companionway Booby-Hatch (`x = 110..145, y = 10..27`) + Warm Lantern Glow!
    c.rect(111, 26, 146, 28, dw[1])
    for y in range(10, 27):
        for x in range(110, 146):
            dx_c = abs(x - VCX)
            if x in (110, 145) or y in (10, 26):
                c.p(x, y, dw[0])
            elif y == 11:
                # Northward amber doorway glow peeking beneath the overhanging booby-hatch eave!
                if dx_c <= 8:
                    c.p(x, y, rt[6] if dx_c <= 3 else og[5])
                else:
                    c.p(x, y, yl[5] if x <= VCX else ch[6])
            elif y == 12:
                c.p(x, y, yl[5] if x <= VCX else ch[6])
            elif y == 13:
                c.p(x, y, rd[3] if x <= VCX else rd[2])
            elif dx_c <= 1:
                # Central gleaming brass sliding-hatch ridge rail!
                c.p(x, y, yl[5] if x < VCX else ch[6])
            elif x in (111, 144) or y == 25:
                c.p(x, y, ch[5])
            else:
                # Pitched teak sliding roof leaves (left leaf sunlit NW, right leaf rich cedar/mahogany!)
                is_rib = (y - 14) % 4 == 0
                if x < VCX:
                    c.p(x, y, dw[1] if is_rib else (cd[5] if dx_c < 10 else fw[4]))
                else:
                    c.p(x, y, dw[1] if is_rib else (wd[4] if dx_c < 10 else wd[3]))
    for lx in (101, 154):
        c.rect(lx - 2, 15, lx + 2, 20, dw[0])
        c.rect(lx - 1, 16, lx + 1, 19, og[5])
        c.p(lx, 17, rt[6])
        c.p(lx, 14, yl[5])

    # Turned Mahogany Quarterdeck Forward Balustrade (`y = 19..30`)
    for x in range(50, VW - 50):
        if (66 <= x < 92) or (164 <= x < 190):
            continue
        for y in range(19, 31):
            if 108 <= x <= 147 and y < 24:
                continue
            dy = y - 19
            if dy in (0, 11):
                c.p(x, y, dw[0])
            elif dy == 1:
                c.p(x, y, cd[6] if x % 4 != 0 else yl[5])
            elif dy == 2:
                c.p(x, y, fw[5])
            elif dy == 3:
                c.p(x, y, dw[1])
            elif dy == 4:
                c.p(x, y, yl[4] if x % 3 != 0 else ch[6])
            elif dy == 5:
                c.p(x, y, rd[3] if x % 2 == 0 else rd[1])
            else:
                if (x % 6) in (2, 3):
                    c.p(x, y, fw[4] if (x % 6) == 2 else cd[3])
                else:
                    c.p(x, y, dw[2])

    # Twin Walkable Carved Teak Companionway Stairs (`x=66..91` & `x=164..189`, `26px` integrated!)
    for sx in (64, 92, 162, 190):
        c.rect(sx, 18, sx + 1, 31, dw[0])
        c.p(sx, 18, yl[5])
    draw_stairs_v_rich(c, 66, 6, 26, 36, ascend="south")
    draw_stairs_v_rich(c, 164, 6, 26, 36, ascend="south")
    return c


def build_north_stern() -> Canvas:
    """`16x7` (`256x112`) Seamless Round-Tuck Baroque 3/4 South-Facing Stern Transom Castle!

    Zero sharp corner ledges (`x_outer` curves continuously `16 -> 24 -> 52` from y=0 to y=94!),
    clean separation between Helm (`y=17`) and Grand Central Stern Lantern (`y=36`), and
    feathered V-plume rudder wake wrapping naturally around the stern waterline!
    """
    H = 7 * T  # 112px
    c = Canvas(VW, H)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]
    ms = R["moss"]
    tl = R["teal"]

    def stern_x_outer(y: int) -> int:
        if y <= 36:
            u = y / 36.0
            return int(round(X_OUTER_QD + 8.0 * (u ** 1.7)))  # 16 -> 24
        t = min(1.0, (y - 36) / 58.0)
        return int(round(24.0 + 30.0 * (t ** 1.28)))          # 24 -> 54 seamless!

    # 1) Continuous Side & Feathered Rudder V-Plume Wake (`y = 37..111`, ZERO foam cutoff at y=36!)
    for y in range(37, 95):
        xo = stern_x_outer(y)
        t_side = (y - 37) / 57.0
        for is_port in (True, False):
            w = HULL.wake_wave(y + (32 if is_port else 45), 32)
            # Smoothly transitions from 5px Quarterdeck wake at y=36 down through slender cheek ripple to stern waterline!
            fd = (4.6 - 1.6 * math.sin(t_side * math.pi)) + w * 1.1
            for fk in range(int(fd) + 2):
                px = (xo - 1 - fk) if is_port else (VW - 1 - (xo - 1 - fk))
                draw_5tone_foam(c, px, y, float(fk), fd, shaded=not is_port)
    for x in range(44, VW - 44):
        dx_n = abs(x - VCX) / float(VCX - 44)
        if dx_n > 1.0:
            continue
        w = HULL.wake_wave(x + 5, 32)
        y0 = 93 + int(round(w * 0.8 - (1.0 - dx_n) * 1.5))
        plume = (15.5 * ((1.0 - dx_n ** 1.6))) + (3.5 if abs(x - VCX) < 12 else 0.0)
        if plume < 1.5:
            continue
        for dy in range(int(plume) + 2):
            if y0 + dy < H:
                draw_5tone_foam(c, x, y0 + dy, float(dy), plume, shaded=x > VCX + 18)

    # 2) Round-Tuck Tapering Elevated Quarterdeck (`y = 0..36`)
    for y in range(37):
        xo = stern_x_outer(y)
        xd = xo + 34
        for x in range(xd, VW - xd):
            c.p(x, y, vdeck_px(x, y))
        draw_v_hull_side_row(c, y, side="w", x_outer=xo, x_deck_edge=xd, ornate=True, y_phase=32)
        draw_v_hull_side_row(c, y, side="e", x_outer=xo, x_deck_edge=xd, ornate=True, y_phase=32)
        c.p(xd, y, vdeck_shadow_px(xd, y, depth=2))
        c.p(xd + 1, y, vdeck_shadow_px(xd + 1, y, depth=1))

    # Pitched Cabin Skylight (`y=5`) + Ornate Brass Helm (`y=18`, well clear of y=36 central lantern!)
    stamp_pitched_skylight_v(c, VCX, 5, w=26, h=10)
    draw_helm_ornate(c, VCX, 18)

    # 3) Curved Round-Tuck Rear Taffrail Balustrade (`y = 28..42`)
    for x in range(24, VW - 24):
        dx_n = abs(x - VCX) / float(VCX - 24)
        arch = int(round((1.0 - dx_n * dx_n) * 5.0))
        yt = 34 - arch
        for y in range(yt, 43):
            if x < stern_x_outer(y) or x >= VW - stern_x_outer(y):
                continue
            dy = y - yt
            if dy == 0:
                c.p(x, y, dw[0])
            elif dy == 1:
                c.p(x, y, yl[5] if x % 5 == 0 else cd[6])
            elif dy == 2:
                c.p(x, y, fw[5] if x % 3 != 0 else cd[5])
            elif dy == 3:
                c.p(x, y, dw[1])
            elif dy == 4:
                c.p(x, y, yl[4] if x % 3 != 0 else ch[6])
            elif dy in (5, 6):
                c.p(x, y, rd[3] if dy == 5 else rd[1])
            elif dy == 7:
                c.p(x, y, dw[0])
            else:
                if (x % 7) in (2, 3):
                    c.p(x, y, fw[4] if (x % 7) == 2 else cd[3])
                else:
                    c.p(x, y, dw[2])

    # 4) Towering Multi-Tiered Baroque 3/4 South-Facing Stern Transom (`y = 37..95`, continuous `xo` curve!)
    for y in range(37, 96):
        x_l = stern_x_outer(y)
        x_r = VW - 1 - x_l
        for x in range(x_l, x_r + 1):
            dx_n = abs(x - VCX) / max(1.0, float(VCX - x_l))
            y_curve = y + int(round(2.5 * (dx_n ** 2)))
            is_left_half = x <= VCX
            g = vgrain(x, y, 47)
            if x in (x_l, x_r) or y == 95:
                c.p(x, y, dw[0])
            elif x in (x_l + 1, x_l + 2) and y < 74:
                c.p(x, y, yl[5] if (x == x_l + 1 and y % 3 != 0) else ch[6])
            elif x in (x_r - 2, x_r - 1) and y < 74:
                c.p(x, y, ch[6] if (x == x_r - 2 and y % 3 != 0) else ch[4])
            elif y_curve <= 44:
                if y_curve in (37, 38, 44):
                    c.p(x, y, dw[0])
                elif y_curve == 39:
                    c.p(x, y, yl[5] if (is_left_half and x % 3 != 0) else ch[6])
                elif y_curve in (40, 41):
                    c.p(x, y, rd[4 if is_left_half else 3] if y_curve == 40 else rd[2 if is_left_half else 1])
                else:
                    c.p(x, y, yl[4] if (x % 2 == 0 and is_left_half) else ch[5])
            elif y_curve <= 68:
                c.p(x, y, (wd[4] if is_left_half else wd[3]) if (x % 6 != 0) else dw[1])
            elif y_curve <= 73:
                if y_curve == 69:
                    c.p(x, y, yl[4] if is_left_half else ch[6])
                elif y_curve in (70, 71):
                    c.p(x, y, rd[3] if y_curve == 70 else rd[1])
                elif y_curve == 72:
                    c.p(x, y, ch[5])
                else:
                    c.p(x, y, dw[0])
            elif y <= 89:
                ry = (y - 74) % 4
                course = (y - 74) // 4
                if ry == 3:
                    c.p(x, y, dw[1] if is_left_half else dw[0])
                elif course <= 1:
                    c.p(x, y, (wd[4] if is_left_half else wd[3]) if ry == 0 else dw[4])
                else:
                    c.p(x, y, (dw[4] if is_left_half else dw[3]) if ry == 0 else dw[2])
            else:
                c.p(x, y, (tl[2] if is_left_half else tl[1]) if (g + x) % 3 == 0 else (ms[2] if is_left_half else ms[1]))

    # 5) Curved 5-Window State-Room Gallery + Lower Stern-Chaser Gunports + Royal Golden Crest!
    HULL.stamp_panoramic_gallery_window(c, VCX - 13, 46, w=26, h=20)
    HULL.stamp_gallery_window(c, VCX - 37, 47, w=18, h=19)
    HULL.stamp_gallery_window(c, VCX + 19, 47, w=18, h=19)
    HULL.stamp_gallery_window(c, VCX - 57, 48, w=15, h=17)
    HULL.stamp_gallery_window(c, VCX + 42, 48, w=15, h=17)
    for px in (VCX - 40, VCX - 17, VCX + 15, VCX + 39):
        c.vline(px, 46, 67, yl[5] if px < VCX else yl[4])
        c.vline(px + 1, 46, 67, ch[5])

    HULL.stamp_lower_gunport(c, VCX - 44, 75)
    HULL.stamp_lower_gunport(c, VCX + 32, 75)
    c.ellipse(VCX, 80, 9.5, 5.5, dw[0])
    c.ellipse(VCX, 80, 8.0, 4.4, rd[2])
    c.ellipse(VCX, 80, 5.8, 3.0, ch[6])
    c.ellipse(VCX - 0.5, 79.5, 3.5, 1.8, yl[5])
    c.p(VCX - 1, 79, R["white"][6])

    # Bronze-Strapped Rudder (`y = 88..108`)
    for y in range(88, 108):
        for dx in range(-4, 5):
            if abs(dx) == 4 or y == 107:
                c.p(VCX + dx, y, dw[0])
            elif y in (91, 97, 103):
                c.p(VCX + dx, y, yl[5] if dx <= 0 else ch[5])
            else:
                c.p(VCX + dx, y, wd[4] if dx < 0 else wd[2])

    # 3 Hexagonal Brass Stern Lanterns (`VCX` at `y=36` cleanly below Helm!) + Streaming Pirate Ensign!
    draw_vertical_stern_lantern(c, 44, 37, grand=False)
    draw_vertical_stern_lantern(c, VCX, 35, grand=True)
    draw_vertical_stern_lantern(c, VW - 45, 37, grand=False)
    draw_pirate_ensign(c, 30, 8)
    return c


# ==============================================================================
# 4. SOUTH-FACING GALLEON (v) — Round-Tuck Stern, Cabin Facade & Authentic Dark-Oak Bow
# ==============================================================================
def build_south_stern() -> Canvas:
    """`16x5` (`256x80`) Round-Tuck Baroque Stern Castle (`150px -> 224px` flare!),
    3 Golden Lanterns, Streaming Ensign, Pitched Amber Skylight, Bollards & Brass Helm!
    """
    H = 5 * T  # 80px
    c = Canvas(VW, H)
    dw = R["darkwood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]
    wd = R["wood"]

    def x_outer_stern(y: int) -> int:
        if y >= 54:
            return X_OUTER_QD  # 16 (224px beam, 0px seam with `s-bulk` & `v-qd`!)
        t = max(0.0, (54.0 - y) / 40.0)
        return int(round(X_OUTER_QD + 38.0 * (t ** 1.75)))

    def stern_top_y(x: int) -> int:
        dx_n = abs(x - VCX) / float(VCX - X_OUTER_QD)
        return int(round(13.0 + 27.0 * (dx_n ** 2.15)))

    # Smooth 2D distance-wrapped wake around the entire curved South Stern arc (ZERO corner notch!)
    hull_pts: list[tuple[int, int]] = []
    for y in range(13, H):
        xo = x_outer_stern(y)
        for x in range(xo, VW - xo):
            if y >= stern_top_y(x):
                if x in (xo, VW - 1 - xo) or y == stern_top_y(x):
                    hull_pts.append((x, y))
    hull_interior: set[tuple[int, int]] = set()
    for y in range(13, H):
        xo = x_outer_stern(y)
        for x in range(xo, VW - xo):
            if y >= stern_top_y(x):
                hull_interior.add((x, y))
    for y in range(0, H):
        for x in range(4, VW - 4):
            if (x, y) in hull_interior:
                continue
            # Fast bounding filter
            if y < 54 and (x < X_OUTER_QD - 12 or x >= VW - (X_OUTER_QD - 12)):
                pass
            min_d2 = 999.0
            for hx, hy in hull_pts:
                if abs(hx - x) <= 11 and abs(hy - y) <= 11:
                    d2 = (hx - x) * (hx - x) + (hy - y) * (hy - y)
                    if d2 < min_d2:
                        min_d2 = d2
            if min_d2 <= 110.0:
                dist = math.sqrt(min_d2) - 1.0
                w = HULL.wake_wave(x + y + (0 if x < VCX else 11), 32)
                # Deeper trailing wake directly behind stern top (`y < 24`), sleek side wake along flanks!
                rear_boost = max(0.0, (28.0 - y) / 28.0) * 3.8
                max_d = 5.0 + rear_boost + w * 1.4
                draw_5tone_foam(c, x, y, dist, max_d, shaded=x > VCX + 16)

    for y in range(13, H):
        xo = x_outer_stern(y)
        xd = xo + 36
        for x in range(xo, VW - xo):
            yt = stern_top_y(x)
            if y < yt:
                continue
            dy = y - yt
            if dy == 0:
                c.p(x, y, dw[0])
            elif dy == 1:
                c.p(x, y, yl[5] if x % 5 == 0 else cd[6])
            elif dy == 2:
                c.p(x, y, fw[5] if x % 3 != 0 else cd[5])
            elif dy == 3:
                c.p(x, y, dw[1])
            elif dy == 4:
                c.p(x, y, yl[4] if x % 3 != 0 else ch[6])
            elif dy in (5, 6):
                c.p(x, y, rd[3] if dy == 5 else rd[1])
            elif dy == 7:
                c.p(x, y, dw[0])
            elif dy <= 13:
                if (x % 7) in (2, 3):
                    c.p(x, y, fw[4] if (x % 7) == 2 else cd[3])
                else:
                    c.p(x, y, dw[2])
            elif dy in (14, 15):
                c.p(x, y, vdeck_shadow_px(x, y, depth=2 if dy == 14 else 1))
            else:
                c.p(x, y, vdeck_px(x, y))

        if y >= 26:
            xd_clamped = min(76, xd)
            draw_v_hull_side_row(c, y, side="w", x_outer=xo, x_deck_edge=xd_clamped, ornate=True, foam_scale=0.0)
            draw_v_hull_side_row(c, y, side="e", x_outer=xo, x_deck_edge=xd_clamped, ornate=True, foam_scale=0.0)
            c.p(xd_clamped, y, vdeck_shadow_px(xd_clamped, y, depth=2))
            c.p(xd_clamped + 1, y, vdeck_shadow_px(xd_clamped + 1, y, depth=1))

    stamp_pitched_skylight_v(c, VCX, 39, w=28, h=12)
    draw_helm_ornate(c, VCX, 61)

    for bx, is_p in ((70, True), (VW - 71, False)):
        c.ellipse(bx + 1, 55, 5.2, 3.2, dw[1])
        c.ellipse(bx, 54, 4.5, 2.8, dw[0])
        c.ellipse(bx, 54, 3.4, 1.9, R["cream"][3 if is_p else 4])
        c.rect(bx - 2, 46, bx + 2, 53, dw[0])
        c.rect(bx - 1, 47, bx + 1, 52, ch[6] if is_p else wd[4])
        c.p(bx, 46, yl[5])

    draw_vertical_stern_lantern(c, 56, 17, grand=False)
    draw_vertical_stern_lantern(c, VCX, 11, grand=True)
    draw_vertical_stern_lantern(c, VW - 57, 17, grand=False)
    draw_pirate_ensign(c, 38, 4)
    return c


def build_south_bulkhead() -> Canvas:
    """`16x3` (`256x48`) Grand 3/4 South-Facing Captain's Cabin Bulkhead & `-24px` Baroque Hance Drop!"""
    H = 3 * T  # 48px
    c = Canvas(VW, H)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]

    for y in range(H):
        t = y / float(H - 1)
        s = t * t * (3.0 - 2.0 * t)
        xo = int(round(X_OUTER_QD + (X_OUTER_WAIST - X_OUTER_QD) * s))
        xd = int(round(52.0 + (64.0 - 52.0) * s))
        for x in range(xd, VW - xd):
            c.p(x, y, vdeck_px(x, y + 80))
        ornate = s <= 0.65
        draw_v_hull_side_row(c, y, side="w", x_outer=xo, x_deck_edge=xd, ornate=ornate, y_phase=16)
        draw_v_hull_side_row(c, y, side="e", x_outer=xo, x_deck_edge=xd, ornate=ornate, y_phase=16)
        c.p(xd, y, vdeck_shadow_px(xd, y + 80, depth=2))
        c.p(xd + 1, y, vdeck_shadow_px(xd + 1, y + 80, depth=1))
    for y in range(H - 3, H):
        stamp_waist_edge_shadow(c, y, y + 80)

    for sx, is_p in ((26, True), (VW - 27, False)):
        c.ellipse(sx, 24, 3.8, 3.8, dw[0])
        c.ellipse(sx, 24, 2.5, 2.5, yl[5] if is_p else yl[4])
        c.p(sx, 24, ch[6])

    for y in range(2, 45):
        for x in range(92, 164):
            g = vgrain(x, y, 83)
            if y in (2, 44) or x in (92, 163):
                c.p(x, y, dw[0])
            elif y == 3:
                c.p(x, y, cd[6] if x % 4 != 0 else yl[5])
            elif y in (4, 5):
                c.p(x, y, fw[5] if g < 11 else cd[5])
            elif y == 6:
                c.p(x, y, dw[1])
            elif y == 7:
                c.p(x, y, yl[4] if x % 3 != 0 else ch[6])
            elif y in (8, 9):
                c.p(x, y, rd[3] if y == 8 else rd[1])
            elif y == 10:
                c.p(x, y, dw[0])
            elif y == 11:
                c.p(x, y, dw[1])
            elif y <= 41:
                if x in (93, 94, 112, 143, 161, 162):
                    c.p(x, y, yl[4] if (x <= VCX and y in (13, 40)) else ch[5])
                elif (x - 92) % 6 == 0:
                    c.p(x, y, dw[1])
                else:
                    c.p(x, y, wd[4] if (x < VCX and g < 11) else wd[3])
            else:
                c.p(x, y, cd[4] if y == 42 else dw[1])

    for x in range(92, 164):
        for sy, d in ((45, 2), (46, 2), (47, 1)):
            c.p(x, sy, vdeck_shadow_px(x, sy + 80, depth=d))

    HULL.stamp_gallery_window(c, 96, 15, w=14, h=19)
    HULL.stamp_gallery_window(c, 146, 15, w=14, h=19)

    for y in range(13, 44):
        for x in range(114, 142):
            if (y == 13 and x in (114, 115, 140, 141)) or (y == 14 and x in (114, 141)):
                continue
            if x in (114, 141) or y == 13:
                c.p(x, y, dw[0])
            elif x in (115, 140) or y == 14:
                c.p(x, y, yl[5] if (y <= 19 or x == 115) else ch[5])
            elif x in (127, 128):
                c.p(x, y, dw[0] if x == 127 else ch[5])
            elif y in (27, 39):
                c.p(x, y, dw[1])
            else:
                c.p(x, y, wd[4] if (x < VCX and y > 28) else wd[3])
    c.rect(127, 12, 128, 14, yl[5])
    for dx0 in (117, 130):
        for py in range(17, 25):
            for px in range(dx0, dx0 + 9):
                if px == dx0 + 4 or py == 21:
                    c.p(px, py, dw[2])
                elif abs(px - (dx0 + 4)) <= 2 and abs(py - 21) <= 2:
                    c.p(px, py, rt[6])
                else:
                    c.p(px, py, og[5] if py < 22 else og[4])
    for kx in (124, 131):
        c.rect(kx, 31, kx + 1, 33, yl[5])

    draw_stairs_v_rich(c, 66, 2, 26, 44, ascend="north")
    draw_stairs_v_rich(c, 164, 2, 26, 44, ascend="north")
    return c


def build_south_bow() -> Canvas:
    """`16x9` (`256x144`) Authentic Dark-Oak 4px Lapstrake 3/4 Cutwater Bow (`EAST` material match!),
    Continuous Parabolic Ogive Planform (`200px` Waist -> Razor Prow, ZERO violin bulge, ZERO candy stripes!),
    Stepped Forecastle, Capstan, Flush Bower Anchors, Golden Sea-Lion Figurehead & Wind-Angled Spritsail!
    """
    H = 9 * T  # 144px
    c = Canvas(VW, H)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]
    st = R["steel"]
    kr = R["kuro"]
    ink = R["ink"]
    ms = R["moss"]
    tl = R["teal"]
    cr = R["cream"]

    y_curve_start = 6
    y_prow = 82       # Raised Forecastle stem apex (`(VCX, 82)`)
    y_keel_tip = 114  # Sleek parabolic raked cutwater foot (`32px` deep 3/4 dark-oak bow hull!)

    def deck_x_outer(y: int) -> int:
        if y <= y_curve_start:
            return X_OUTER_WAIST  # 28 (200px beam, 0px seam with waist!)
        if y >= y_prow:
            return VCX - 5
        t = (y - y_curve_start) / float(y_prow - y_curve_start)
        curve = math.cos(t * math.pi * 0.5) ** 1.20
        hw = 5.0 + (float(VCX - X_OUTER_WAIST) - 5.0) * curve
        return int(round(VCX - hw))

    # Analytical column-by-column 3/4 hull bounds: for every `x` across `X_OUTER_WAIST .. VW-1-X_OUTER_WAIST`,
    # compute `y_rim(x)` (bottom of the curved forecastle gunwale) and `y_water(x)` (raked cutwater waterline)!
    def y_rim_at_dx(dx_c: int) -> int:
        max_hw = VCX - X_OUTER_WAIST  # 100px
        if dx_c >= max_hw:
            return y_curve_start
        if dx_c <= 5:
            return y_prow
        u = (dx_c - 5.0) / float(max_hw - 5.0)
        # Invert `cos(t * pi/2)^1.20 = u`!
        t = (2.0 / math.pi) * math.acos(min(1.0, max(0.0, u ** (1.0 / 1.20))))
        return int(round(y_curve_start + t * (y_prow - y_curve_start)))

    def y_water_at_dx(dx_c: int) -> int:
        max_hw = VCX - X_OUTER_WAIST  # 100px
        u = min(1.0, dx_c / float(max_hw))
        # Sleek parabolic raked cutwater waterline sweeping from `y=114` at stem UP to `y=26` at waist flank!
        return int(round(y_keel_tip - (y_keel_tip - 24) * (u ** 1.48)))

    # 1) Churning Asymmetric 5-Tone V-Shaped Bow Wave Spray wrapping cleanly under `y_water(x)`!
    for x in range(X_OUTER_WAIST - 8, VW - (X_OUTER_WAIST - 8)):
        dx_c = abs(x - VCX)
        is_port = x < VCX
        if dx_c <= (VCX - X_OUTER_WAIST):
            yw = y_water_at_dx(dx_c)
            w = HULL.wake_wave(x + (0 if is_port else 11), 32)
            max_d = 6.5 + (1.0 - dx_c / 100.0) * 3.0 + w * 1.2
            for fk in range(int(max_d) + 2):
                draw_5tone_foam(c, x, yw + 1 + fk, float(fk), max_d, shaded=not is_port)

    # Side wakes on `y = 0..26`
    for y in range(0, 26):
        xo = deck_x_outer(y)
        for is_port in (True, False):
            w = HULL.wake_wave(y + (0 if is_port else 13), 32)
            fd = 5.0 + w * 1.4
            for fk in range(int(fd) + 2):
                lx = xo - 1 - fk
                if y < 16 and lx < 16:
                    continue
                px = lx if is_port else (VW - 1 - lx)
                draw_5tone_foam(c, px, y, float(fk), fd, shaded=not is_port)

    # 2) Authentic `EAST`-Matched 3/4 Dark-Oak 4px Lapstrake Cutwater Bow Hull (`y_rim(x) .. y_water(x)`)!
    # Single upper crimson & gilded frieze band (`dy_rim = 1..5`), rich curved 4px dark-oak strakes
    # (`dy_rim >= 6`), bronze-shod stempost (`dx_c <= 2`), and verdigris copper/moss waterline (`dy_bot <= 4`)!
    for x in range(X_OUTER_WAIST, VW - X_OUTER_WAIST):
        dx_c = abs(x - VCX)
        is_port = x < VCX
        y_top_h = y_rim_at_dx(dx_c)
        y_bot_h = y_water_at_dx(dx_c)
        if y_bot_h <= y_top_h:
            continue
        for y in range(y_top_h, y_bot_h + 1):
            dy_rim = y - y_top_h
            dy_bot = y_bot_h - y
            g = vgrain(x, y, 61)
            if dy_bot == 0 or dx_c == (VCX - X_OUTER_WAIST):
                c.p(x, y, dw[0])
            elif dx_c <= 2:
                # Heavy bronze-strapped dark-oak Cutwater Stempost!
                if dx_c == 2:
                    c.p(x, y, dw[0])
                elif y % 7 == 0:
                    c.p(x, y, yl[5] if is_port else ch[5])
                else:
                    c.p(x, y, cd[5] if is_port else wd[2])
            elif dy_rim <= 5:
                # ONE crisp Royal Crimson & Gilded Trailboard Frieze directly beneath the curved bow rail!
                if dy_rim == 0:
                    c.p(x, y, dw[0])
                elif dy_rim == 1:
                    c.p(x, y, yl[5 if is_port else 4] if x % 3 != 0 else ch[6])
                elif dy_rim in (2, 3):
                    c.p(x, y, rd[3 if is_port else 2] if dy_rim == 2 else rd[1 if is_port else 0])
                elif dy_rim == 4:
                    c.p(x, y, ch[6 if is_port else 5])
                else:
                    c.p(x, y, dw[0])
            elif dy_bot <= 4:
                # Verdigris copper/moss waterline sheathing (`matches EAST pi-gal-qd-hull-s`!)
                if dy_bot == 4:
                    c.p(x, y, ms[0] if g < 9 else dw[1])
                elif dy_bot in (2, 3):
                    c.p(x, y, (tl[2] if is_port else tl[1]) if (g + x) % 3 == 0 else ms[1])
                else:
                    c.p(x, y, tl[2] if is_port else ms[2])
            else:
                # Authentic curved 4px dark-oak & mahogany lapstrake hull planking (Port lit, Starboard shaded!)
                # Follow curved sheer angle (`dy_rim`) so plank strakes sweep gracefully up toward the shoulders!
                plank_y = dy_rim - 6
                ry = plank_y % 4
                course = plank_y // 4
                if ry == 3:
                    c.p(x, y, dw[1] if (is_port and course < 3) else dw[0])
                elif is_port:
                    if course <= 1:
                        c.p(x, y, wd[4] if (ry == 0 and g < 11) else (wd[3] if ry == 1 else dw[4]))
                    else:
                        c.p(x, y, dw[5] if (ry == 0 and g < 10) else (dw[4] if ry == 1 else dw[3]))
                else:
                    if course <= 1:
                        c.p(x, y, wd[3] if (ry == 0 and g < 10) else (dw[4] if ry == 1 else dw[3]))
                    else:
                        c.p(x, y, dw[4] if (ry == 0 and g < 9) else (dw[2] if ry == 1 else dw[1]))

    # Brass-Rimmed Hawseholes & Forged-Iron Bower Anchors hanging on the dark-oak bow strakes!
    for sgn in (-1, 1):
        is_p = sgn < 0
        hx = VCX + sgn * 22
        hy = y_rim_at_dx(22) + 9
        c.ellipse(hx, hy, 3.2, 2.4, dw[0])
        c.ellipse(hx, hy, 2.2, 1.5, yl[4] if is_p else ch[5])
        c.p(hx, hy, dw[0])

        # Hanging forged-iron bower anchor on outer bow cheek (`dx_c = 54`)
        ax = VCX + sgn * 54
        ay = y_rim_at_dx(54) + 10
        c.rect(ax - 4, ay - 2, ax + 4, ay, dw[0])
        c.hline(ax - 3, ax + 3, ay - 1, ch[6] if is_p else ch[5])
        c.rect(ax - 1, ay - 4, ax + 1, ay + 8, dw[0])
        c.vline(ax, ay - 3, ay + 7, st[5] if is_p else st[3])
        for fdx in range(-4, 5):
            fdy = ay + 8 - (abs(fdx) * abs(fdx)) // 6
            c.p(ax + fdx, fdy, st[5] if fdx <= 0 else st[3])
            c.p(ax + fdx, fdy + 1, dw[0])

    # 3) Elevated Curved Forecastle Deck, Beakhead Grating & Parabolic Top-Left-Lit Gunwales (`y = 0..82`)
    for y in range(0, y_prow + 1):
        xo = deck_x_outer(y)
        t_w = min(1.0, max(0.0, (y_prow - y) / float(y_prow - y_curve_start)))
        rail_span = int(round(24.0 + 12.0 * (t_w ** 1.3)))
        xd = min(VCX, xo + rail_span)
        for x in range(xd, VW - xd):
            if y > y_prow - 22:
                if (x % 4 == 0) or (y % 4 == 0):
                    c.p(x, y, cd[4] if (x + y) % 2 == 0 else wd[3])
                else:
                    c.p(x, y, dw[0])
            else:
                c.p(x, y, vdeck_px(x, y))
        draw_v_hull_side_row(c, y, side="w", x_outer=xo, x_deck_edge=xd, ornate=(y >= 16), foam_scale=0.0)
        draw_v_hull_side_row(c, y, side="e", x_outer=xo, x_deck_edge=xd, ornate=(y >= 16), foam_scale=0.0)
        if y <= 14 and xd >= 63:
            stamp_waist_edge_shadow(c, y, y)
        elif xd < VCX - 4:
            c.p(xd, y, vdeck_shadow_px(xd, y, depth=2))
            c.p(xd + 1, y, vdeck_shadow_px(xd + 1, y, depth=1))

    for sx, is_p in ((48, True), (VW - 49, False)):
        c.ellipse(sx, 16, 3.2, 3.2, dw[0])
        c.ellipse(sx, 16, 2.0, 2.0, yl[5] if is_p else yl[4])
        c.p(sx, 16, ch[6])

    # 4) Stepped North-Facing Forecastle Balustrade + Walkable Central Stairs (`y = 3..23`)
    for y in range(8, 18):
        for x in range(56, VW - 56):
            if 112 <= x < 144:
                continue
            if y in (8, 17):
                c.p(x, y, dw[0])
            elif y == 9:
                c.p(x, y, cd[6] if x % 4 != 0 else yl[5])
            elif y == 10:
                c.p(x, y, fw[5])
            elif y == 11:
                c.p(x, y, yl[4] if x % 3 != 0 else ch[6])
            elif y == 12:
                c.p(x, y, rd[3] if x % 2 == 0 else rd[1])
            else:
                c.p(x, y, fw[4] if (x % 6) in (2, 3) else dw[2])
    for sx in (110, 145):
        c.rect(sx - 1, 6, sx + 1, 18, dw[0])
        c.vline(sx, 7, 17, yl[5] if sx < VCX else ch[6])
    draw_stairs_v_rich(c, 112, 1, 32, 22, ascend="south")

    # Forecastle Octagonal Anchor Capstan & Ship's Bell (`y = 42`)
    draw_capstan_and_bell(c, VCX, 42)

    # 5) Lunging Golden Sea-Lion Figurehead + Foreshortened 3/4 Bowsprit & Analytical Wind-Angled Spritsail!
    draw_golden_figurehead_v(c, VCX, 80, south=True)

    c.line(VCX, 138, VCX - 48, 76, cr[3], 1)
    c.line(VCX, 138, VCX + 52, 82, cr[2], 1)
    c.line(VCX - 44, 114, VCX - 56, 68, cr[2], 1)
    c.line(VCX + 44, 121, VCX + 58, 74, cr[1], 1)

    for sx in range(VCX - 42, VCX + 43):
        u = (sx - (VCX - 42)) / 84.0
        nx = (u - 0.5) * 2.0
        bell = math.sin(u * math.pi)
        y_yard = 117.5 + 3.5 * nx
        y_head = int(round(y_yard + 1.0))
        y_foot = int(round(y_yard + 4.0 + 13.0 * bell))
        for sy in range(y_head, y_foot + 1):
            is_edge = sx in (VCX - 42, VCX + 42) or sy in (y_head, y_foot)
            is_trim = not is_edge and (sx in (VCX - 41, VCX + 41) or sy == y_foot - 1)
            if is_edge:
                c.p(sx, sy, ink[0])
            elif is_trim:
                c.p(sx, sy, rd[3] if u < 0.65 else rd[2])
            else:
                v = (sy - y_head) / max(1.0, float(y_foot - y_head))
                lit = bell * (0.4 + 0.6 * math.sin(v * math.pi))
                c.p(sx, sy, kr[5] if lit > 0.76 else (kr[4] if lit > 0.50 else (kr[3] if lit > 0.28 else kr[2])))

    SAIL.draw_angled_yardarm(c, VCX - 44, 114, VCX + 44, 121, thick=3)

    for y in range(74, 141):
        hw = 3 if y < 96 else (2 if y < 123 else 1)
        is_band = (y % 9) == 0
        for dx in range(-hw, hw + 1):
            if abs(dx) == hw or y == 140:
                c.p(VCX + dx, y, dw[0])
            elif is_band:
                c.p(VCX + dx, y, st[5] if dx <= 0 else st[2])
            elif dx < 0:
                c.p(VCX + dx, y, cd[6] if dx == -hw + 1 else fw[5])
            elif dx == 0:
                c.p(VCX + dx, y, cd[4])
            else:
                c.p(VCX + dx, y, wd[3])
    c.p(VCX, 141, yl[5])
    return c


# ==============================================================================
# 5. Analytical Scanline 2-Tier Wind-Angled Overhanging Battle Masts (`^` / `v`)
# ==============================================================================
def stamp_angled_jolly_roger(c: Canvas, cx: int, cy: int, tilt_slope: float = 0.07) -> None:
    """Crisp, iconic 16-Bit Pirate Skull (with crimson bandana!) & Crossed Curved Cutlasses."""
    cr = R["cream"]
    wh = R["white"]
    kr = R["kuro"]
    ink = R["ink"]
    yl = R["yellow"]
    rd = R["red"]

    def wp(dx: int, dy: int, col: RGBA) -> None:
        c.p(cx + dx, cy + dy + int(round(dx * tilt_slope)), col)

    for s in range(-14, 15):
        by1 = int(round(s * 0.60))
        wp(s, by1 - 1, ink[0])
        wp(s, by1, wh[6] if s < 9 else yl[5])
        wp(s, by1 + 1, cr[3] if s < 9 else yl[3])

        by2 = -int(round(s * 0.56)) + (1 if abs(s) > 9 else 0)
        wp(s, by2 - 1, ink[0])
        wp(s, by2, wh[6] if s > -9 else yl[5])
        wp(s, by2 + 1, cr[3] if s > -9 else yl[3])

    for hx in (-12, 10):
        for dx in range(3):
            for dy in range(6, 9):
                wp(hx + dx, dy, yl[5] if dy == 6 else rd[3])

    for dy in range(-8, 3):
        for dx in range(-7, 8):
            r2 = (dx / 7.2) ** 2 + ((dy + 3.0) / 5.8) ** 2
            if r2 <= 1.0:
                if r2 > 0.76:
                    wp(dx, dy, ink[0])
                elif dy <= -5:
                    wp(dx, dy, rd[4] if (dx <= 1 and dy == -6) else (rd[3] if dx <= 2 else rd[2]))
                elif dx <= 1 and dy <= -1:
                    wp(dx, dy, wh[6])
                else:
                    wp(dx, dy, cr[4])
    for bdx, bdy, bcol in ((-8, -5, rd[4]), (-9, -4, rd[3]), (-10, -3, rd[2]), (-8, -3, rd[1])):
        wp(bdx, bdy, bcol)

    for dy in range(1, 7):
        for dx in range(-4, 5):
            if abs(dx) == 4 or dy == 6:
                wp(dx, dy, ink[0])
            elif dy in (4, 5):
                wp(dx, dy, wh[6] if dx % 2 == 0 else kr[1])
            else:
                wp(dx, dy, cr[4])

    for dx in (-4, -3, -2, 2, 3, 4):
        for dy in (-3, -2, -1):
            if not (abs(dx) == 4 and dy == -3):
                wp(dx, dy, ink[0])
    wp(0, 0, ink[0])
    wp(0, 1, ink[0])


def render_analytical_sail(
    c: Canvas,
    *,
    x_left_top: float,
    y_left_top: float,
    x_right_top: float,
    y_right_top: float,
    x_left_bot: float,
    y_left_bot: float,
    x_right_bot: float,
    y_right_bot: float,
    head_bulge: float,
    foot_arch: float,
    leech_curve: float,
    n_panels: int,
    is_north: bool,
) -> None:
    """100% pinhole-free analytical scanline 3D billowing square-sail renderer!

    - Zero scattered-mesh pinholes or stray interior red dots!
    - Smooth curved wind-bellied leeches (left & right outer edges) AND dramatic
      concave arched foot (`foot_arch`) revealing the mast trunk & deck below!
    """
    kr = R["kuro"]
    ap = R["asphalt"]
    ink = R["ink"]
    rd = R["red"]
    ch = R["cha"]

    y_min = max(0, int(min(y_left_top, y_right_top) - abs(head_bulge) - 4))
    y_max = min(c.h - 1, int(max(y_left_bot, y_right_bot) + abs(foot_arch) + 4))
    x_min = max(0, int(min(x_left_top, x_left_bot) - abs(leech_curve) - 4))
    x_max = min(c.w - 1, int(max(x_right_top, x_right_bot) + abs(leech_curve) + 4))

    mask: set[tuple[int, int]] = set()
    uv_map: dict[tuple[int, int], tuple[float, float]] = {}

    for sx in range(x_min, x_max + 1):
        # Solve normalized horizontal position `u in [0..1]` across the wind-bellied span
        span_top = x_right_top - x_left_top
        u_approx = (sx - x_left_top) / max(1.0, span_top)
        if u_approx < -0.12 or u_approx > 1.12:
            continue
        u_clamped = min(1.0, max(0.0, u_approx))
        bell = math.sin(u_clamped * math.pi)
        yt = y_left_top + (y_right_top - y_left_top) * u_clamped + head_bulge * bell
        yb = y_left_bot + (y_right_bot - y_left_bot) * u_clamped + foot_arch * bell
        if yb <= yt + 2:
            continue
        for sy in range(max(y_min, int(math.ceil(yt))), min(y_max, int(math.floor(yb))) + 1):
            if sy < 32 and (sx < 65 or sx > 190):
                continue
            v = (sy - yt) / max(1.0, yb - yt)
            sv = math.sin(v * math.pi)
            xl = x_left_top + (x_left_bot - x_left_top) * v + leech_curve * 0.55 * sv
            xr = x_right_top + (x_right_bot - x_right_top) * v + leech_curve * sv
            if xl <= sx <= xr:
                u = (sx - xl) / max(1.0, xr - xl)
                mask.add((sx, sy))
                uv_map[(sx, sy)] = (u, v)

    for (sx, sy), (u, v) in uv_map.items():
        is_edge = (
            (sx - 1, sy) not in mask
            or (sx + 1, sy) not in mask
            or (sx, sy - 1) not in mask
            or (sx, sy + 1) not in mask
        )
        is_foot = (sx, sy + 1) not in mask or (sx, sy + 2) not in mask
        is_trim = (
            not is_edge
            and (
                (sx - 2, sy) not in mask
                or (sx + 2, sy) not in mask
                or (sx, sy + 2) not in mask
                or (is_north and (sx, sy - 2) not in mask)
            )
        )
        if is_edge:
            c.p(sx, sy, ch[5] if is_foot else ink[0])
        elif is_trim:
            c.p(sx, sy, rd[4] if (u < 0.55 and v < 0.55) else (rd[3] if u < 0.78 else rd[2]))
        elif (not is_north) and v < 0.06:
            c.p(sx, sy, ink[0] if v < 0.03 else kr[1])
        else:
            seam = any(abs(u - k / float(n_panels)) < 0.0075 for k in range(1, n_panels))
            lu = 1.0 - ((u - (0.42 if is_north else 0.36)) / 0.58) ** 2
            lv = 1.0 - ((v - (0.28 if is_north else 0.44)) / 0.58) ** 2
            lit = max(0.0, lu) * max(0.0, lv)
            if seam:
                c.p(sx, sy, ap[1] if lit > 0.48 else kr[1])
            elif lit > 0.80:
                c.p(sx, sy, kr[5])
            elif lit > 0.54:
                c.p(sx, sy, kr[4])
            elif lit > 0.30:
                c.p(sx, sy, kr[3])
            elif lit > 0.12:
                c.p(sx, sy, kr[2])
            else:
                c.p(sx, sy, kr[1])


def build_vertical_ship_mast(facing: str, *, fore: bool = False) -> Canvas:
    """Towering `16`-Tile (`256px`) Wind-Angled Overhanging Square-Rigged Tall-Ship Mast!

    Matches `EAST (->)` (`pi-gal-mast-east.png`) visual grammar 100%:
      - Ratline shrouds sit cleanly BEHIND the billowing foreground Battle Sail (zero
        messy white lines scribbled over the dark charcoal canvas or Jolly Roger!).
      - Analytical scanline 3D sails with sweeping `246px` diagonal-braced yardarms
        breaking `+23px` OUTSIDE both Port and Starboard waist gunwales over the ocean,
        plus a deep arched concave sail foot revealing the lower coopered mast trunk,
        octagonal fife-rail collar, cargo hatch grating & grain-locked 3D deck shadow!
    """
    h_tiles = 6 if fore else 8
    W, H = VW, h_tiles * T
    cx = VCX
    c = Canvas(W, H)

    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    rd = R["red"]
    ch = R["cha"]
    yl = R["yellow"]
    st = R["steel"]
    cr = R["cream"]
    wh = R["white"]

    is_north = facing == "north"
    y_gun0 = 32
    y_gun1 = 63 if fore else 95
    gun_h = y_gun1 - y_gun0
    base_y = H - 6

    # 1) Integrated Port & Starboard Midship Barrel-Swell Gunwales (`y = y_gun0 .. y_gun1`, `0px` seam!)
    for y in range(y_gun0, y_gun1 + 1):
        u_g = (y - y_gun0) / float(gun_h)
        swell = int(round((4.0 if not fore else 2.5) * (math.sin(u_g * math.pi) ** 1.3)))
        xo = X_OUTER_WAIST - swell
        in_stbd_sail_shade = (38 <= y <= 92) if not fore else (34 <= y <= 61)
        draw_v_hull_side_row(c, y, side="w", x_outer=xo, x_deck_edge=64, ornate=False, y_phase=y)
        draw_v_hull_side_row(c, y, side="e", x_outer=xo, x_deck_edge=64, ornate=False, y_phase=y, sail_shadow=in_stbd_sail_shade)
        stamp_waist_edge_shadow(c, y, y, stbd_shade=in_stbd_sail_shade)

    # 2) Bolted Forged-Iron Chainplate Deadeye Channels on Port & Starboard Outer Hulls!
    n_deadeyes = 5 if not fore else 3
    dy_spacing = 9 if not fore else 8
    y_ch0 = (y_gun0 + 12) if not fore else (y_gun0 + 8)
    port_anchors: list[tuple[int, int]] = []
    stbd_anchors: list[tuple[int, int]] = []
    for is_port in (True, False):
        for i in range(n_deadeyes):
            dy_c = y_ch0 + i * dy_spacing
            u_g = (dy_c - y_gun0) / float(gun_h)
            swell = int(round((4.0 if not fore else 2.5) * (math.sin(u_g * math.pi) ** 1.3)))
            xo = X_OUTER_WAIST - swell
            lx_chan = xo - 3
            px_c = lx_chan if is_port else (VW - 1 - lx_chan)
            c.rect(px_c - 2, dy_c - 2, px_c + 2, dy_c + 2, dw[0])
            c.rect(px_c - 1, dy_c - 1, px_c + 1, dy_c + 1, ch[6] if is_port else ch[5])
            c.p(px_c, dy_c - 1, yl[4])
            strap_x = (xo + 4) if is_port else (VW - 1 - (xo + 4))
            c.line(px_c, dy_c + 1, strap_x, dy_c + 3, st[4] if is_port else st[2], 2)
            if is_port:
                port_anchors.append((px_c + 1, dy_c))
            else:
                stbd_anchors.append((px_c - 1, dy_c))

    # 3) Grain-Locked 3D Sail Cast Shadow & Teak Deck Cargo Grating (`dx = 5..10`, `x = 82..173`)
    for sy in range(y_gun1 - 12, H - 3):
        for sx in range(84, 173):
            elli = ((sx - (cx + 12)) / 42.0) ** 2 + ((sy - (H - 17)) / 13.5) ** 2
            if elli <= 1.0:
                c.p(sx, sy, vdeck_shadow_px(sx, sy, depth=2 if elli < 0.56 else 1))

    gy_box = (H - 34) if not fore else (H - 30)
    c.rect(112, gy_box, 143, gy_box + 11, dw[0])
    c.rect(113, gy_box + 1, 142, gy_box + 10, wd[3])
    c.hline(113, 142, gy_box + 1, cd[5])
    for gx in range(116, 140, 3):
        for gy in range(gy_box + 3, gy_box + 9, 2):
            c.p(gx, gy, dw[0])
            c.p(gx + 1, gy, dw[1])

    # 4) Ratline Shrouds & Coopered Mast Trunk FIRST (cleanly behind the wind-swollen foreground sails!)
    nest_y = 17 if not fore else 14
    for anchors, sgn in ((port_anchors, -1), (stbd_anchors, 1)):
        top_x0 = cx + sgn * 5
        top_y0 = nest_y + 3
        first_a = anchors[0]
        last_a = anchors[-1]
        for ry in range(top_y0 + 4, last_a[1] - 2, 4):
            u = (ry - top_y0) / max(1.0, float(last_a[1] - top_y0))
            if ry <= first_a[1]:
                u1 = (ry - top_y0) / max(1.0, float(first_a[1] - top_y0))
                x_a = int(round(top_x0 + (first_a[0] - top_x0) * u1))
            else:
                x_a = first_a[0]
            x_b = int(round((top_x0 + sgn * 3) + (last_a[0] - (top_x0 + sgn * 3)) * min(1.0, u)))
            xa_c = max(65 if ry < 32 else 0, min(x_a, x_b))
            xb_c = min(190 if ry < 32 else W - 1, max(x_a, x_b))
            if xa_c <= xb_c:
                c.hline(xa_c, xb_c, ry, cr[1])
        for idx, (ax, ay) in enumerate(anchors):
            c.line(top_x0 + sgn * min(3, idx), top_y0, ax, ay, cr[3] if idx == 0 else cr[2], 1)
        # Keep non-integrated top rows (`ry < 2`, `y < 32`) 100% CLEAR in `dx = 0..3` (`x < 64`)
        # and `dx = 12..15` (`x >= 192`) so `foremast` never collides with `v-rail-w/e` or `v-cannon-w/e`.
        c.rect(0, 0, 63, 31, CLEAR)
        c.rect(192, 0, W - 1, 31, CLEAR)

    half_m = 5 if not fore else 4
    SAIL.draw_mast_trunk(c, cx, nest_y + 2, base_y - 4, half_m)
    SAIL.draw_fife_rail_base(c, cx, base_y, half_m)

    # 5) Upper Topsail & Deep, Full-Chested `246px` Overhanging Main Battle Sail!
    top_yard_y_c = 19.0 if not fore else 18.0
    main_yard_y_c = 42.0 if not fore else 38.0
    tilt_sign = -1.0 if is_north else 1.0
    top_half = 57 if not fore else 48     # `x = 71..185` (strictly inside `dx=4..11` on `y < 32`!)
    top_tilt = 4.5 * tilt_sign
    main_half = 121 if not fore else 106  # `246px` wide (`x = 5..250`) breaking `+23px` past both gunwales!!
    main_tilt = (6.8 if not fore else 4.5) * tilt_sign

    # Upper Topsail
    render_analytical_sail(
        c,
        x_left_top=cx - top_half + 3,
        y_left_top=top_yard_y_c - top_tilt + (0.0 if not is_north else -1.0),
        x_right_top=cx + top_half - 3,
        y_right_top=top_yard_y_c + top_tilt + (0.0 if not is_north else -1.0),
        x_left_bot=cx - top_half - (1 if not fore else 0),
        y_left_bot=top_yard_y_c - top_tilt + (19.0 if not fore else 15.0),
        x_right_bot=cx + top_half + (3 if not fore else 1),
        y_right_bot=top_yard_y_c + top_tilt + (19.0 if not fore else 15.0),
        head_bulge=-4.5 if is_north else 2.0,
        foot_arch=-5.5 if is_north else -3.0,
        leech_curve=4.0,
        n_panels=5,
        is_north=is_north,
    )
    SAIL.draw_angled_yardarm(
        c,
        cx - top_half,
        int(round(top_yard_y_c - top_tilt)),
        cx + top_half,
        int(round(top_yard_y_c + top_tilt)),
        thick=3,
    )

    # Full-Chested Main Battle Sail (`~44px` tall in center, `~53px` at wind-bellied clews -> matches `EAST`!)
    y_bot_l = min(y_gun1 - 2.0, main_yard_y_c - main_tilt + ((46.0 if is_north else 55.0) if not fore else 25.0))
    y_bot_r = min(y_gun1 - 2.0, main_yard_y_c + main_tilt + ((58.0 if is_north else 46.0) if not fore else 26.0))
    x_bot_l = float(cx - main_half + 5)
    x_bot_r = float(cx + main_half - 2)
    render_analytical_sail(
        c,
        x_left_top=cx - main_half + 2,
        y_left_top=main_yard_y_c - main_tilt + (0.0 if not is_north else -1.0),
        x_right_top=cx + main_half - 2,
        y_right_top=main_yard_y_c + main_tilt + (0.0 if not is_north else -1.0),
        x_left_bot=x_bot_l,
        y_left_bot=y_bot_l,
        x_right_bot=x_bot_r,
        y_right_bot=y_bot_r,
        head_bulge=(-8.5 if is_north else 2.5) if not fore else (-5.5 if is_north else 2.0),
        foot_arch=(-10.5 if is_north else -8.5) if not fore else (-6.5 if is_north else -5.0),
        leech_curve=6.5 if not fore else 4.5,
        n_panels=7 if not fore else 5,
        is_north=is_north,
    )

    # Bold Pirate Skull & Crossed Curved Cutlasses centered cleanly inside the full dark canvas belly!
    if not fore:
        emblem_cx = cx + (5 if is_north else 4)
        emblem_cy = int(round(main_yard_y_c + (20 if is_north else 24)))
        stamp_angled_jolly_roger(c, emblem_cx, emblem_cy, tilt_slope=-0.06 if is_north else 0.06)
    else:
        ey = int(round(main_yard_y_c + (12 if is_north else 14)))
        for s in range(-10, 11):
            c.p(cx + 3 + s, ey + int(round(s * 0.55)), wh[6] if abs(s) < 8 else yl[5])
            c.p(cx + 3 + s, ey - int(round(s * 0.50)), wh[6] if abs(s) < 8 else yl[5])
        c.ellipse(cx + 3, ey, 3.2, 2.5, rd[3])
        c.p(cx + 3, ey, yl[5])

    # Tapered Main Oak Yardarm (`246px` span!) + Exact Corner-Anchored Clew Braces & Tack Sheets!
    SAIL.draw_angled_yardarm(
        c,
        cx - main_half,
        int(round(main_yard_y_c - main_tilt)),
        cx + main_half,
        int(round(main_yard_y_c + main_tilt)),
        thick=4,
    )
    if is_north:
        py_c = int(round(main_yard_y_c))
        c.rect(cx - half_m - 1, py_c - 2, cx + half_m + 1, py_c + 2, dw[0])
        for px_b in range(cx - half_m, cx + half_m + 1, 2):
            c.p(px_b, py_c - 1, yl[4])
            c.p(px_b, py_c, ch[6])

    # Taut clew sheets starting on the EXACT lower-left & lower-right clew corners of the sail (0 floating ends!)
    c.line(int(round(x_bot_l)) + 1, int(round(y_bot_l)) - 1, 50, y_gun1 - 2, cr[2], 1)
    c.line(int(round(x_bot_r)) - 1, int(round(y_bot_r)) - 1, VW - 51, y_gun1 - 2, cr[3], 1)
    # Inner bunt/sheet tackles emerging cleanly from the lower sail boltrope down to the Fife-Rail pins!
    y_foot_mid_l = int(round(0.75 * y_bot_l + 0.25 * y_bot_r + (-10.5 if is_north else -8.5) * 0.72))
    y_foot_mid_r = int(round(0.25 * y_bot_l + 0.75 * y_bot_r + (-10.5 if is_north else -8.5) * 0.72))
    c.line(88, min(y_gun1 - 4, y_foot_mid_l), cx - 8, base_y - 4, cr[2], 1)
    c.line(168, min(y_gun1 - 4, y_foot_mid_r), cx + 8, base_y - 4, cr[2], 1)

    # 6) Ribbed Dark-Oak Crow's Nest, Topmast Spire & 38px Wind-Whipped Crimson Swallowtail Pennant!
    SAIL.draw_crows_nest_and_pennant(c, cx, nest_y=nest_y - 4, top_y=3, large=not fore)
    return c


# ==============================================================================
# 6. Verify Modular Tile Disjointness & Render 4-Direction Contact Preview Sheet
# ==============================================================================
def occupied_cells(im: Image.Image) -> set[tuple[int, int]]:
    arr = np.asarray(im.convert("RGBA"))
    w_t = im.width // T
    h_t = im.height // T
    occ: set[tuple[int, int]] = set()
    for ry in range(h_t):
        for rx in range(w_t):
            if arr[ry * T : (ry + 1) * T, rx * T : (rx + 1) * T, 3].any():
                occ.add((rx, ry))
    return occ


def verify_vertical_no_overlap(parts: dict[str, Image.Image]) -> None:
    """Assert ZERO overlapping non-empty `16x16` upper-tile cells in North & South compositions!"""
    for facing in ("north", "south"):
        taken: dict[tuple[int, int], str] = {}
        is_n = facing == "north"
        placements = (
            [
                ("pi-gal-n-bow", 0, 0),
                ("pi-gal-v-cannon-w", 0, 8),
                ("pi-gal-v-cannon-e", 12, 8),
                ("pi-gal-v-cannon-w", 0, 14),
                ("pi-gal-v-cannon-e", 12, 14),
                ("pi-gal-n-mast", 0, 8),
                ("pi-gal-n-bulk", 0, 16),
                ("pi-gal-n-stern", 0, 19),
            ]
            if is_n
            else [
                ("pi-gal-s-stern", 0, 0),
                ("pi-gal-s-bulk", 0, 5),
                ("pi-gal-v-cannon-w", 0, 8),
                ("pi-gal-v-cannon-e", 12, 8),
                ("pi-gal-v-cannon-w", 0, 14),
                ("pi-gal-v-cannon-e", 12, 14),
                ("pi-gal-s-mast", 0, 8),
                ("pi-gal-s-bow", 0, 16),
            ]
        )
        for pid, tx0, ty0 in placements:
            for rx, ry in occupied_cells(parts[pid]):
                cell = (tx0 + rx, ty0 + ry)
                if cell in taken:
                    raise AssertionError(f"[{facing}] upperTile overlap at {cell}: {taken[cell]} vs {pid} ({rx},{ry})")
                taken[cell] = pid


def render_4dir_preview(parts: dict[str, Image.Image]) -> Path:
    sea = (19, 64, 96, 255)
    W_CELL, H_CELL = 40 * T, 30 * T
    sheet = Image.new("RGBA", (W_CELL * 2 + 24, H_CELL * 2 + 24), (14, 20, 30, 255))

    def paste_part(canvas: Image.Image, im: Image.Image, tx: int, ty: int) -> None:
        canvas.alpha_composite(im, (tx * T, ty * T))

    def fill_deck(
        canvas: Image.Image,
        x0: int,
        y0: int,
        w: int,
        h: int,
        vertical: bool,
        phase_x0: int | None = None,
        phase_y0: int | None = None,
    ) -> None:
        px0 = x0 if phase_x0 is None else phase_x0
        py0 = y0 if phase_y0 is None else phase_y0
        tile = Image.fromarray(VDECK_ARR if vertical else HULL.DECK_ARR, "RGBA")
        for ty in range(y0, y0 + h):
            for tx in range(x0, x0 + w):
                sx = ((tx - px0) % 4) * T
                sy = ((ty - py0) % 4) * T
                canvas.paste(tile.crop((sx, sy, sx + T, sy + T)), (tx * T, ty * T))

    # --- Panel 1 (Top-Left): EAST (->) ---
    p_east = Image.new("RGBA", (W_CELL, H_CELL), sea)
    x0, y0 = 4, 7
    fill_deck(p_east, x0 + 4, y0 + 3, 4, 8, False)
    fill_deck(p_east, x0 + 8, y0 + 4, 14, 9, False)
    for fn, tx, ty in [
        ("pi-gal-stern-nw.png", x0, y0 + 1), ("pi-gal-stern-mid.png", x0, y0 + 5), ("pi-gal-stern-sw.png", x0, y0 + 10),
        ("pi-gal-qd-rail-n.png", x0 + 4, y0 + 1), ("pi-gal-qd-hull-s.png", x0 + 4, y0 + 10),
        ("pi-gal-qd-rail-n.png", x0 + 6, y0 + 1), ("pi-gal-qd-hull-s.png", x0 + 6, y0 + 10),
        ("pi-gal-bow-north.png", x0 + 22, y0 + 2), ("pi-gal-bow-prow.png", x0 + 22, y0 + 6), ("pi-gal-bow-south.png", x0 + 22, y0 + 10),
    ]:
        paste_part(p_east, Image.open(EAST_HULL_DIR / fn).convert("RGBA"), tx, ty)
    for fn, tx, ty in [
        ("pi-qd-bulk-n.png", x0 + 8, y0 + 1), ("pi-qd-bulk-stairs.png", x0 + 8, y0 + 4),
        ("pi-qd-bulk-door.png", x0 + 8, y0 + 6), ("pi-qd-bulk-stairs-s.png", x0 + 8, y0 + 9), ("pi-qd-bulk-s.png", x0 + 8, y0 + 11),
        ("pi-qd-helm-east.png", x0 + 6, y0 + 5),
    ]:
        paste_part(p_east, Image.open(EAST_QD_DIR / fn).convert("RGBA"), tx, ty)
    bn = Image.open(HULL.REF_DIR / "pi-ship-bulwark-n.png").convert("RGBA")
    hs = Image.open(HULL.REF_DIR / "pi-ship-hull-s.png").convert("RGBA")
    hc = Image.open(EAST_SAIL_DIR / "pi-gal-hull-cannon-s.png").convert("RGBA")
    for dx in range(0, 12, 2):
        if dx not in (2, 4, 6):
            paste_part(p_east, bn, x0 + 10 + dx, y0 + 3)
        paste_part(p_east, hc if dx in (2, 8) else hs, x0 + 10 + dx, y0 + (11 if dx in (2, 8) else 12))
    paste_part(p_east, Image.open(EAST_SAIL_DIR / "pi-gal-mast-east.png").convert("RGBA"), x0 + 12, y0)
    sheet.paste(p_east, (8, 8))

    # --- Panel 2 (Top-Right): WEST (<-) ---
    p_west = Image.new("RGBA", (W_CELL, H_CELL), sea)
    x0, y0 = 4, 7
    fill_deck(p_west, x0 + 10, y0 + 4, 14, 9, False)
    fill_deck(p_west, x0 + 24, y0 + 3, 4, 8, False)
    paste_part(p_west, parts["pi-gal-w-bow-north"], x0, y0 + 2)
    paste_part(p_west, parts["pi-gal-w-bow-prow"], x0, y0 + 6)
    paste_part(p_west, parts["pi-gal-w-bow-south"], x0 + 2, y0 + 10)
    for dx in range(0, 12, 2):
        if dx not in (4, 6, 8):
            paste_part(p_west, bn, x0 + 10 + dx, y0 + 3)
        paste_part(p_west, hc if dx in (2, 8) else hs, x0 + 10 + dx, y0 + (11 if dx in (2, 8) else 12))
    paste_part(p_west, parts["pi-qd-w-bulk-n"], x0 + 22, y0 + 1)
    paste_part(p_west, parts["pi-qd-w-bulk-stairs"], x0 + 22, y0 + 4)
    paste_part(p_west, parts["pi-qd-w-bulk-door"], x0 + 22, y0 + 6)
    paste_part(p_west, parts["pi-qd-w-bulk-stairs-s"], x0 + 22, y0 + 9)
    paste_part(p_west, parts["pi-qd-w-bulk-s"], x0 + 22, y0 + 11)
    for dx in (0, 2):
        paste_part(p_west, Image.open(EAST_HULL_DIR / "pi-gal-qd-rail-n.png").convert("RGBA"), x0 + 24 + dx, y0 + 1)
        paste_part(p_west, Image.open(EAST_HULL_DIR / "pi-gal-qd-hull-s.png").convert("RGBA"), x0 + 24 + dx, y0 + 10)
    paste_part(p_west, parts["pi-gal-w-stern-ne"], x0 + 28, y0 + 1)
    paste_part(p_west, parts["pi-gal-w-stern-mid"], x0 + 28, y0 + 5)
    paste_part(p_west, parts["pi-gal-w-stern-se"], x0 + 28, y0 + 10)
    paste_part(p_west, parts["pi-qd-w-helm"], x0 + 24, y0 + 5)
    paste_part(p_west, parts["pi-gal-w-mast"], x0 + 14, y0)
    sheet.paste(p_west, (W_CELL + 16, 8))

    # --- Panel 3 (Bottom-Left): NORTH (^) ---
    p_north = Image.new("RGBA", (W_CELL, H_CELL), sea)
    vx0, vy0 = 12, 2
    fill_deck(p_north, vx0 + 4, vy0 + 8, 8, 11, True, phase_x0=vx0, phase_y0=vy0)
    paste_part(p_north, parts["pi-gal-n-bow"], vx0, vy0)
    for dy in (0, 6):
        paste_part(p_north, parts["pi-gal-v-cannon-w"], vx0, vy0 + 8 + dy)
        paste_part(p_north, parts["pi-gal-v-cannon-e"], vx0 + 12, vy0 + 8 + dy)
    paste_part(p_north, parts["pi-gal-n-bulk"], vx0, vy0 + 16)
    paste_part(p_north, parts["pi-gal-n-stern"], vx0, vy0 + 19)
    paste_part(p_north, parts["pi-gal-n-mast"], vx0, vy0 + 8)
    sheet.paste(p_north, (8, H_CELL + 16))

    # --- Panel 4 (Bottom-Right): SOUTH (v) ---
    p_south = Image.new("RGBA", (W_CELL, H_CELL), sea)
    vx0, vy0 = 12, 2
    fill_deck(p_south, vx0 + 4, vy0 + 5, 8, 11, True, phase_x0=vx0, phase_y0=vy0)
    paste_part(p_south, parts["pi-gal-s-stern"], vx0, vy0)
    paste_part(p_south, parts["pi-gal-s-bulk"], vx0, vy0 + 5)
    for dy in (0, 6):
        paste_part(p_south, parts["pi-gal-v-cannon-w"], vx0, vy0 + 8 + dy)
        paste_part(p_south, parts["pi-gal-v-cannon-e"], vx0 + 12, vy0 + 8 + dy)
    paste_part(p_south, parts["pi-gal-s-bow"], vx0, vy0 + 16)
    paste_part(p_south, parts["pi-gal-s-mast"], vx0, vy0 + 8)
    sheet.paste(p_south, (W_CELL + 16, H_CELL + 16))

    out_path = OUT_ROOT / "sheet_4dirs_preview.png"
    sheet.save(out_path)
    return out_path


def main() -> int:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    generated: dict[str, Image.Image] = {}
    for pid, im in build_west_mirrors():
        generated[pid] = im

    vertical_builders: list[tuple[str, Canvas]] = [
        ("pi-gal-v-deck-planks", build_v_deck_planks()),
        ("pi-gal-v-rail-w", build_v_rail("w", ornate=False)),
        ("pi-gal-v-rail-e", build_v_rail("e", ornate=False)),
        ("pi-gal-v-qd-w", build_v_rail("w", ornate=True)),
        ("pi-gal-v-qd-e", build_v_rail("e", ornate=True)),
        ("pi-gal-v-cannon-w", build_v_cannon("w")),
        ("pi-gal-v-cannon-e", build_v_cannon("e")),
        ("pi-gal-n-bow", build_north_bow()),
        ("pi-gal-n-bulk", build_north_bulkhead()),
        ("pi-gal-n-stern", build_north_stern()),
        ("pi-gal-n-mast", build_vertical_ship_mast("north", fore=False)),
        ("pi-gal-n-foremast", build_vertical_ship_mast("north", fore=True)),
        ("pi-gal-s-stern", build_south_stern()),
        ("pi-gal-s-bulk", build_south_bulkhead()),
        ("pi-gal-s-bow", build_south_bow()),
        ("pi-gal-s-mast", build_vertical_ship_mast("south", fore=False)),
        ("pi-gal-s-foremast", build_vertical_ship_mast("south", fore=True)),
    ]
    for pid, cv in vertical_builders:
        generated[pid] = cv.to_image()

    verify_vertical_no_overlap(generated)

    failures = 0
    for pid, im in generated.items():
        path = PARTS_DIR / f"{pid}.png"
        im.save(path)
        rep = verify_part_image(path, pal)
        ok = rep.palette_violations == 0 and rep.alpha_violations == 0 and rep.pure_black_pixels == 0
        if not ok:
            failures += 1
        print(
            f"  {'OK  ' if ok else 'FAIL'} {pid:24s} {im.width:3d}x{im.height:<3d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} blk={rep.pure_black_pixels}"
        )

    preview = render_4dir_preview(generated)
    print(f"\nGenerated {len(generated)} directional galleon parts (failures={failures}, overlaps=0)")
    print(f"4-direction preview: {preview}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
