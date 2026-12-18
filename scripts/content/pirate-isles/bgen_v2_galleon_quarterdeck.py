#!/usr/bin/env python3
"""Stepped 3/4 East-Facing Quarterdeck Bulkhead, Diagonal Stairs, Helm & Skylight v3.

Carbon Medium (`gemini-4-carbon`, `thought_level: "medium"`) procedural pixel-art
generator for OpenRPGMaker (`pirate_isles`), strictly locked to:
  `harness/building-gen/palettes/pirate-isles.json` (`pv=0`, `av=0`, `#000000=0px`).

Bridges the full +2-tile (`32px`) 3/4 elevation step between the Raised Stern
Quarterdeck (`y_rel = 1..15`) and the Sleek Midship Waist (`y_rel = 3..14`) with
0px seam error on both West and East edges:
  1. `pi-qd-bulk-n.png`        (`32x48`, `2x3`, `y_rel=1..3`, upper SOLID)
     — Sculpted North Hance-Scroll Cheek dropping 32px from Quarterdeck North
       Taffrail (`y_rel=1..2`) into Waist North Bulwark (`y_rel=3`).
  2. `pi-qd-bulk-stairs.png`   (`32x32`, `2x2`, `y_rel=4..5`, perCell stair)
     — `(1,0)` solid Waist North Bulwark inner wall; `(0,0),(0,1),(1,1)` walkable
       3/4 diagonal climbing oak stair treads rising UP-WEST onto Quarterdeck!
  3. `pi-qd-bulk-door.png`     (`32x48`, `2x3`, `y_rel=6..8`, upper SOLID)
     — Quarterdeck East Balustrade + Recessed Arched Captain's Cabin Double-Door
       + Flanking Glowing Leaded Cabin Windows + Brass Storm Lantern.
  4. `pi-qd-bulk-stairs-s.png` (`32x32`, `2x2`, `y_rel=9..10`, perCell stair)
     — `(0,1)` solid Quarterdeck South Balustrade newel post; `(0,0),(1,0),(1,1)`
       walkable 3/4 diagonal climbing oak stair treads rising UP-WEST!
  5. `pi-qd-bulk-s.png`        (`32x80`, `2x5`, `y_rel=11..15`, upper SOLID)
     — Stepped South Hance-Scroll Cheek & Stern-Gallery-to-Waist Hull Transition
       curving the deep Stern Castle Gallery (`y_rel=15`) smoothly into Waist (`y_rel=14`).
  6. `pi-qd-helm-east.png`     (`32x32`, `2x2`, upper SOLID)
     — 3/4 East-Facing Brass Ship's Wheel & Glowing Brass Binnacle Compass.
  7. `pi-qd-skylight.png`      (`32x16`, `2x1`, upper SOLID)
     — Pitched Teak & Brass Cabin Skylight with warm candlelit amber panes.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "building-gen"))

from building_gen.palette import (  # noqa: E402
    load_palette,
    pixel_sha256,
    verify_part_image,
)

# Import exact column profile helpers from `bgen_galleon_hull_v2.py` for 0px seam lock!
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bgen_galleon_hull_v2 as HULL  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "building-gen" / "palettes" / "pirate-isles.json"
OUT_ROOT = ROOT / "tiledata" / "pirate-isles" / "galleon-quarterdeck-v2"
PARTS_DIR = OUT_ROOT / "parts"
SHEET_PARTS_PATH = OUT_ROOT / "sheet_parts_4x.png"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)
R = HULL.R
Canvas = HULL.Canvas


def draw_diagonal_flight(
    c: Canvas,
    *,
    y_off: int,
    ship_x0: int,
    master_y0: int,
    is_north: bool,
) -> None:
    """Paint 3/4 diagonal East->West climbing oak companionway stairs (`x=0..31`, `32px`).

    Climbs from Waist deck on the East (`x=29..31`, lower `Y`) UP-AND-WEST (`-X, -Y`)
    by `-14px` in screen Y onto the Elevated Quarterdeck on the West (`x=0..3`)!
    """
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    ch = R["cha"]
    yl = R["yellow"]

    # Base deck planks everywhere in the 3 walkable cells first
    for ly in range(32):
        for lx in range(32):
            if is_north and lx >= 16 and ly < 16:
                continue
            if (not is_north) and lx < 16 and ly >= 16:
                continue
            c.p(lx, y_off + ly, HULL.deck_px(ship_x0 + lx, master_y0 + ly))

    # 6 diagonal stair treads from x=3 (top landing on West) to x=29 (bottom step on East):
    # Screen Y shifts DOWN by +13px as x goes from 3 (elevated QD) to 29 (lower Waist)!
    if is_north:
        y_top_west, y_bot_west = 3.0, 16.0
        y_top_east, y_bot_east = 16.0, 29.0
    else:
        y_top_west, y_bot_west = 2.0, 14.0
        y_top_east, y_bot_east = 15.0, 28.0

    n_steps = 6
    x_start, x_end = 3, 29
    span_x = x_end - x_start
    for lx in range(x_start, x_end + 1):
        t = (lx - x_start) / float(span_x)
        # Quantize elevation to discrete steps so each tread looks flat & crisp in 3/4!
        step_idx = min(n_steps - 1, int(t * n_steps))
        t_step = step_idx / float(n_steps - 1)
        yt = int(round(y_top_west + (y_top_east - y_top_west) * t_step))
        yb = int(round(y_bot_west + (y_bot_east - y_bot_west) * t_step))

        pos_in_step = (lx - x_start) - int(round(step_idx * span_x / float(n_steps)))
        is_riser_edge = pos_in_step >= max(2, span_x // n_steps - 1)

        # Upper sloped mahogany handrail (`yt - 3 .. yt - 1`)
        y_rail_u = int(round((y_top_west - 2.0) + (y_top_east - y_top_west) * t))
        c.p(lx, y_off + y_rail_u - 1, dw[1])
        c.p(lx, y_off + y_rail_u, cd[6] if lx % 4 != 0 else yl[4])
        c.p(lx, y_off + y_rail_u + 1, wd[3])

        # Stair tread surface (`yt .. yb`)
        for sy in range(yt, yb + 1):
            if sy == yt:
                c.p(lx, y_off + sy, dw[2])
            elif sy == yb:
                c.p(lx, y_off + sy, dw[1])
            elif is_riser_edge:
                # Vertical East-facing riser shadow + sunlit brass nosing!
                c.p(lx, y_off + sy, dw[2] if pos_in_step > (span_x // n_steps - 1) else ch[5])
            else:
                plank_band = (sy - yt) % 4
                if plank_band == 0:
                    c.p(lx, y_off + sy, cd[5])
                elif plank_band in (1, 2):
                    c.p(lx, y_off + sy, fw[4] if (lx + sy) % 3 != 0 else cd[4])
                else:
                    c.p(lx, y_off + sy, wd[4])

        # Lower sloped mahogany handrail (`yb + 1 .. yb + 3`)
        y_rail_l = int(round((y_bot_west + 1.0) + (y_bot_east - y_bot_west) * t))
        c.p(lx, y_off + y_rail_l, dw[1])
        c.p(lx, y_off + y_rail_l + 1, cd[5] if lx % 4 != 0 else yl[4])
        c.p(lx, y_off + y_rail_l + 2, dw[1])

    # Carved Brass Newel Posts at Top (West `x=2..4`) and Bottom (East `x=28..30`) of handrails
    for nx, ny_u, ny_l in (
        (2, int(y_top_west) - 3, int(y_bot_west)),
        (28, int(y_top_east) - 3, int(y_bot_east)),
    ):
        for ny in (ny_u, ny_l):
            c.rect(nx, y_off + ny, nx + 2, y_off + min(31, ny + 3), dw[1])
            c.p(nx + 1, y_off + ny, yl[5])
            c.p(nx + 1, y_off + min(31, ny + 1), ch[5])


def build_master_bulkhead() -> Canvas:
    """Master Bulkhead Column (`32x240`, `ship_x=128..159`, `y_rel=1..15`, `master_y = y + 16`)."""
    W, H = 32, 240
    c = Canvas(W, H)
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    ch = R["cha"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]
    st = R["steel"]
    ms = R["moss"]
    tl = R["teal"]
    gl = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]

    SHIP_X0 = 128

    # --------------------------------------------------------------------------
    # Slice 1: `pi-qd-bulk-n` (`y = 0..47`, `y_rel = 1..3`) — North 32px Sheer Step!
    # --------------------------------------------------------------------------
    # Left (`x=0..9`): Quarterdeck North Taffrail at `y=4..31` + QD deck at `y=32..47`.
    # Middle (`x=10..23`): Sculpted Golden Naval Hance-Scroll Volute stepping DOWN 32px!
    # Right (`x=24..31`): Ocean `CLEAR` at `y=0..36`, Waist North Bulwark Cap at `y=37..47`!
    for x in range(W):
        if x <= 7:
            for y in range(32):
                px = HULL.qd_rail_n_col(x, y)
                if px[3] == 255:
                    c.p(x, y, px)
            for y in range(32, 48):
                c.p(x, y, HULL.deck_px(SHIP_X0 + x, y + 16))
        elif x >= 24:
            # Exact Waist `pi-ship-bulwark-n` top tile (`y_bulwark = 0..15` -> `y = 32..47`)!
            for y in range(32, 48):
                px = HULL.bulwark_n_px(x, y - 32)
                if px[3] == 255:
                    c.p(x, y, px)
        else:
            # Smooth S-curve hance drop from y_top=4 (at x=7) down to y_top=37 (at x=24)!
            t = (x - 7) / 17.0
            s = t * t * (3.0 - 2.0 * t)
            y_top = int(round(4.0 + 33.0 * s))
            for y in range(y_top, 48):
                dy = y - y_top
                if dy == 0:
                    c.p(x, y, dw[0])
                elif dy in (1, 2):
                    # Gilded scroll crest along the curved hance rail!
                    c.p(x, y, yl[5] if dy == 1 and x % 3 != 0 else ch[6])
                elif dy <= 5:
                    c.p(x, y, cd[5] if dy <= 3 else fw[4])
                elif dy == 6:
                    c.p(x, y, dw[1])
                elif dy in (7, 8):
                    c.p(x, y, rd[3] if dy == 7 else rd[1])
                else:
                    plank = (y // 4) % 2
                    c.p(x, y, wd[3] if plank == 0 else dw[4])
            # East vertical corner edge shadow of Quarterdeck North Post (`x=8..10, y=30..47`)
            if x in (8, 9):
                for y in range(max(y_top, 28), 48):
                    c.p(x, y, ch[5] if x == 8 else dw[1])

    # Carved Brass Scroll Volute Spiral & Finial Post at the North Step (`x=7..15, y=2..18`)
    c.rect(7, 2, 10, 31, dw[1])
    c.vline(8, 3, 30, ch[5])
    c.vline(9, 3, 30, yl[4])
    c.p(8, 1, yl[5])
    c.p(9, 1, yl[5])
    # Golden volute curl at `(15, 22)`
    c.ellipse(15, 21, 3.0, 3.0, dw[0])
    c.ellipse(15, 21, 2.0, 2.0, yl[4])
    c.p(15, 21, ch[6])

    # --------------------------------------------------------------------------
    # Slice 2: `pi-qd-bulk-stairs` (`y = 48..79`, `y_rel = 4..5`) — North Diagonal Stairs!
    # --------------------------------------------------------------------------
    # Cell (rx=1, ry=0) (`x=16..31, y=48..63`): Exact Waist North Bulwark lower half (`y_bulwark=16..31`)
    for x in range(16, 32):
        for ly in range(16):
            px = HULL.bulwark_n_px(x, 16 + ly)
            if px[3] == 255:
                c.p(x, 48 + ly, px)
    # Paint the 3 walkable diagonal climbing stair cells!
    draw_diagonal_flight(c, y_off=48, ship_x0=SHIP_X0, master_y0=64, is_north=True)

    # --------------------------------------------------------------------------
    # Slice 3: `pi-qd-bulk-door` (`y = 80..127`, `y_rel = 6..8`) — Captain's Cabin Bulkhead!
    # --------------------------------------------------------------------------
    for y in range(80, 128):
        ly = y - 80
        # West Quarterdeck plank strip (`x=0..2`)
        for x in range(0, 3):
            c.p(x, y, HULL.deck_px(SHIP_X0 + x, y + 16))
        # Quarterdeck East Balustrade (`x=3..8`) overlooking the Waist!
        c.p(3, y, dw[1])
        c.p(4, y, cd[6] if ly % 6 != 0 else yl[4])
        c.p(5, y, fw[4])
        c.p(6, y, cd[3] if (ly % 4 in (1, 2)) else dw[2])
        c.p(7, y, ch[5] if ly % 8 == 0 else wd[3])
        c.p(8, y, dw[0])

        # East-Facing 3/4 Timber Bulkhead Wall (`x=9..27`)
        for x in range(9, 28):
            if x in (9, 10):
                # Overhang shadow under Quarterdeck cornice!
                c.p(x, y, dw[1] if x == 9 else rd[2])
            elif x == 11:
                c.p(x, y, ch[5] if ly % 4 != 0 else yl[4])
            elif x == 27:
                c.p(x, y, dw[0])
            else:
                stave = (ly // 4) % 2
                g = HULL.hgrain(x, y, 83)
                if ly % 4 == 3:
                    c.p(x, y, dw[1])
                elif x < 16:
                    c.p(x, y, wd[4] if stave == 0 else wd[3])
                else:
                    c.p(x, y, wd[3] if (stave == 0 and g < 10) else dw[4])

        # East Waist Deck Strip + Crisp 3px Cast Drop Shadow (`x=28..31`)
        for x in range(28, 32):
            base = HULL.deck_px(SHIP_X0 + x, y + 16)
            if x == 28:
                c.p(x, y, dw[2])
            elif x == 29:
                c.p(x, y, wd[2] if base != dw[1] else dw[1])
            else:
                c.p(x, y, base)

    # Top & Bottom Carved Mahogany End Pilasters of Cabin Bulkhead (`y=80..82` & `y=125..127`)
    for py in (80, 81, 126, 127):
        c.hline(4, 27, py, ch[5] if py in (81, 126) else dw[0])
        c.p(6, py, yl[4])
        c.p(25, py, yl[4])

    # Flanking Glowing Leaded Cabin Windows (`y=83..92` North, `y=115..124` South)
    for wy0 in (83, 115):
        c.rect(13, wy0, 24, wy0 + 9, dw[0])
        c.rect(14, wy0 + 1, 23, wy0 + 8, ch[5])
        for wy in range(wy0 + 2, wy0 + 8):
            for wx in range(15, 23):
                if wx == 19 or wy == wy0 + 5:
                    c.p(wx, wy, dw[2])
                elif 17 <= wx <= 20 and wy0 + 3 <= wy <= wy0 + 6:
                    c.p(wx, wy, rt[6])
                else:
                    c.p(wx, wy, og[5] if wx < 21 else og[4])

    # Grand Recessed Arched Captain's Cabin Double-Door (`x=11..27, y=94..113`, `20px` wide arch!)
    c.rect(11, 94, 27, 113, dw[0])
    # Gilded arch surround
    c.rect(12, 95, 26, 112, ch[5])
    c.vline(12, 96, 111, yl[4])
    # Recessed dark-mahogany paneled double doors (`x=14..25, y=96..111`)
    c.rect(14, 96, 25, 111, wd[2])
    c.rect(15, 97, 24, 102, wd[3])
    c.rect(15, 105, 24, 110, wd[3])
    # Center double-door meeting seam (`y=103..104`) + Brass Compass-Rose Escutcheon & Ring Handles
    c.hline(14, 25, 103, dw[0])
    c.hline(14, 25, 104, dw[1])
    # Glowing fanlight transom window at left (top of arch in East-facing 3/4! `x=14..17, y=97..110`)
    for fy in range(98, 110):
        if fy in (103, 104):
            continue
        c.p(15, fy, og[5])
        c.p(16, fy, rt[6] if 100 <= fy <= 107 else og[4])
        c.p(17, fy, dw[1])
    # Brass door ring handles (`x=21, y=101` & `y=106`)
    c.p(21, 101, yl[5])
    c.p(21, 106, yl[5])
    c.p(22, 101, ch[5])
    c.p(22, 106, ch[5])
    # Stepped brass-edged mahogany threshold onto Waist Deck (`x=26..29, y=95..112`)
    c.rect(26, 95, 28, 112, dw[1])
    c.vline(27, 96, 111, cd[5])
    c.vline(28, 96, 111, ch[5])
    # Overhead Brass Bulkhead Storm Lamp above door (`x=10..13, y=102..105`)
    c.rect(10, 102, 13, 105, dw[0])
    c.rect(11, 103, 12, 104, rt[6])
    c.p(10, 103, yl[5])

    # --------------------------------------------------------------------------
    # Slice 4: `pi-qd-bulk-stairs-s` (`y = 128..159`, `y_rel = 9..10`) — South Diagonal Stairs!
    # --------------------------------------------------------------------------
    # Cell (rx=0, ry=1) (`x=0..15, y=144..159`): Quarterdeck South Balustrade Rail + Corner Post!
    for y in range(144, 146):
        for x in range(16):
            c.p(x, y, HULL.deck_px(SHIP_X0 + x, y + 16))
    for ly in range(2, 16):
        for x in range(16):
            px = HULL.qd_hull_s_col(x, ly)
            if px[3] == 255:
                c.p(x, 144 + ly, px)
    # Carved Brass Corner Newel Post at `x=12..15, y=145..159`
    c.rect(12, 145, 15, 159, dw[0])
    c.vline(13, 146, 158, yl[4])
    c.vline(14, 146, 158, ch[5])
    c.p(13, 145, yl[5])
    # Paint the 3 walkable diagonal climbing stair cells!
    draw_diagonal_flight(c, y_off=128, ship_x0=SHIP_X0, master_y0=144, is_north=False)

    # --------------------------------------------------------------------------
    # Slice 5: `pi-qd-bulk-s` (`y = 160..239`, `y_rel = 11..15`) — South Sheer & Gallery Drop!
    # --------------------------------------------------------------------------
    # Left (`x=0..3`): Exact `pi-gal-qd-hull-s` (`y_hull = 16..95`)!
    # Right (`x=28..31`):
    #   `y = 160..177` (`y_rel = 11` + top `2px` of `y_rel = 12`): Walkable Waist Deck planks!
    #   `y = 176..223` (`y_rel = 12..14`): Exact `pi-ship-hull-s` (`y_hull = 0..47`)!
    #   `y = 224..239` (`y_rel = 15`): `CLEAR` ocean!
    # Middle (`x=4..27`): Curved South Sheer Cheek dropping South Rail from `y=146` -> `y=178`,
    #   and sweeping the Stern Castle waterline UP from `y=229` -> `y=217`!
    for x in range(W):
        if x <= 3:
            for y in range(160, 240):
                px = HULL.qd_hull_s_col(x, y - 144)
                if px[3] == 255:
                    c.p(x, y, px)
            continue
        if x >= 28:
            for y in range(160, 178):
                c.p(x, y, HULL.deck_px(SHIP_X0 + x, y + 16))
            for y in range(176, 224):
                px = HULL.hull_s_px(x, y - 176)
                if px[3] == 255:
                    c.p(x, y, px)
            continue

        # Smooth S-curve South Hull transition across `x = 4..27`!
        t = (x - 3) / 25.0
        s = t * t * (3.0 - 2.0 * t)
        # Top of exterior South Rail / Gallery wall drops from y=160 (at x=4) to y=178 (at x=27)
        y_rail = int(round(160.0 + 18.0 * s))
        # Above y_rail on `x >= 15` is Waist Deck floor (east of the Stern Castle corner at x=14!)
        if x >= 15:
            for y in range(160, y_rail):
                c.p(x, y, dw[2] if x == 15 else HULL.deck_px(SHIP_X0 + x, y + 16))
        else:
            # `x = 4..14` is still the elevated Stern Castle Gallery wall up to y=160!
            y_rail = 160

        # Waterline bottom rises smoothly from y=229 (Stern Castle) up to y=216 (0px foam seam with hull-s y=41!)
        y_water = int(round(229.0 - 13.0 * s))
        for y in range(y_rail, y_water + 1):
            dy = y - y_rail
            g = HULL.hgrain(x, y, 97)
            if x <= 14:
                # Stern Castle Gallery corner wing (`x=4..14`): crimson frieze + teak gallery + strakes
                if x == 14:
                    c.p(x, y, dw[0])
                elif x == 13 and y <= 188:
                    c.p(x, y, yl[4] if y % 4 != 0 else ch[6])
                elif y <= 164:
                    c.p(x, y, rd[2] if y >= 161 else rd[3])
                elif y == 165:
                    c.p(x, y, ch[5])
                elif y <= 185:
                    c.p(x, y, wd[4] if ((y - 166) % 5 < 3) else dw[3])
                elif y in (186, 187):
                    c.p(x, y, yl[4] if y == 186 else ch[5])
                elif y >= y_water - 4:
                    c.p(x, y, ms[1] if y < y_water - 1 else tl[2])
                else:
                    ry = (y - 188) % 4
                    c.p(x, y, dw[1] if ry == 3 else (wd[3] if ry == 0 else dw[4]))
            else:
                # Curved South Hance Cheek (`x=15..27`) blending cleanly into `pi-ship-hull-s`!
                if dy == 0:
                    c.p(x, y, dw[1])
                elif dy == 1:
                    c.p(x, y, cd[6])
                elif dy <= 6:
                    c.p(x, y, fw[4] if dy <= 4 else cd[3])
                elif dy in (7, 8):
                    c.p(x, y, dw[0] if dy == 8 else wd[2])
                elif dy in (9, 10, 11):
                    c.p(x, y, ch[5] if dy == 9 else (sl_col := R["soil"][3] if dy == 10 else ch[3]))
                elif dy == 12:
                    c.p(x, y, dw[0])
                elif y >= y_water - 4:
                    wy = y_water - y
                    c.p(x, y, ms[0] if wy >= 3 else (tl[1] if wy == 2 else tl[2]))
                else:
                    ry = (dy - 13) % 4
                    tier = (dy - 13) // 4
                    if ry == 3:
                        c.p(x, y, dw[0] if tier >= 2 else dw[1])
                    elif tier == 0:
                        c.p(x, y, wd[4] if ry == 0 else (wd[3] if ry == 1 else dw[4]))
                    else:
                        c.p(x, y, dw[4] if ry == 0 else dw[3])

        # Continuous curling white ocean foam wake along `y_water + 1 .. y_water + 7`
        w = HULL.wake_wave(x, 32)
        f_top = y_water + 1
        f_bot = min(H - 2, y_water + 6 + int(round(w * 0.9)))
        for fy in range(f_top, f_bot + 1):
            d_f = fy - f_top
            if d_f == 0:
                c.p(x, fy, wh[6])
            elif d_f == 1:
                c.p(x, fy, cw[5])
            elif d_f == 2:
                c.p(x, fy, gl[6])
            elif d_f == 3:
                c.p(x, fy, gl[5] if (x + fy) % 2 == 0 else tl[4])
            else:
                if (x + fy) % 2 == 0:
                    c.p(x, fy, gl[3])

    # Carved Gilded Naval Anchor & Laurel Medallion on the Stern Castle Corner Wing (`x=3..12, y=168..183`)
    c.ellipse(7.5, 175.5, 4.5, 6.5, dw[0])
    c.ellipse(7.5, 175.5, 3.6, 5.4, ch[5])
    c.ellipse(7.5, 175.5, 2.5, 4.2, rd[1])
    # Golden anchor inside medallion
    c.vline(7, 172, 179, yl[5])
    c.hline(6, 9, 174, yl[4])
    c.hline(5, 10, 178, yl[5])
    c.p(5, 177, yl[5])
    c.p(10, 177, yl[5])

    return c


def build_helm_east() -> Canvas:
    """3/4 East-Facing Brass Ship's Wheel & Glowing Binnacle Compass (`32x32`, `2x2`)."""
    c = Canvas(32, 32)
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]

    # Low bevelled grated teak helm dais (`x=3..28, y=22..30`)
    c.rect(3, 23, 28, 30, dw[0])
    c.rect(4, 23, 27, 28, wd[3])
    c.hline(4, 27, 23, cd[5])
    c.hline(4, 27, 29, ch[5])
    for gx in range(6, 26, 3):
        c.vline(gx, 24, 27, dw[2])

    # Twin Carved Oak Helm Stanchions & Drum (`x=8..16, y=12..26`)
    c.rect(8, 13, 16, 26, dw[0])
    c.rect(9, 14, 15, 25, wd[3])
    c.rect(10, 14, 14, 18, cd[4])  # Rope barrel drum
    c.vline(11, 14, 18, yl[3])
    c.vline(13, 14, 18, yl[3])

    # Foreshortened 3/4 Oval Mahogany & Brass Ship's Wheel (`cx=12, cy=13, rx=5, ry=9`)
    cx, cy = 12, 13
    # Spokes radiating to 8 brass handle pins!
    spokes = [
        (0, -10), (4, -8), (6, 0), (4, 8),
        (0, 10), (-4, 8), (-6, 0), (-4, -8),
    ]
    for dx, dy in spokes:
        c.line(cx, cy, cx + dx, cy + dy, dw[1], 2)
        c.line(cx, cy, cx + dx, cy + dy, ch[5], 1)
        c.p(cx + dx, cy + dy, yl[5])

    # Wheel outer & inner mahogany rim
    for a_deg in range(0, 360, 4):
        rad = math.radians(a_deg)
        rx0 = int(round(cx + 4.6 * math.cos(rad)))
        ry0 = int(round(cy + 7.8 * math.sin(rad)))
        c.p(rx0, ry0, ch[5] if ry0 < cy else wd[4])
        c.p(rx0 + (1 if rx0 >= cx else -1), ry0, dw[0])

    # Gleaming brass hub cap
    c.rect(cx - 1, cy - 2, cx + 1, cy + 2, ch[6])
    c.p(cx, cy, yl[5])

    # East-side Brass Binnacle Compass Pedestal (`x=20..26, y=13..26`)
    c.rect(20, 15, 26, 26, dw[0])
    c.rect(21, 18, 25, 25, wd[4])
    c.vline(22, 18, 25, cd[5])
    # Brass binnacle hood + warm glowing compass dial (`y=12..18`)
    c.rect(20, 12, 26, 17, dw[0])
    c.rect(21, 13, 25, 16, ch[5])
    c.hline(21, 25, 12, yl[4])
    c.rect(22, 14, 24, 16, rt[6])
    c.p(23, 15, og[4])
    # Side compensating brass spheres
    c.p(19, 15, yl[5])
    c.p(27, 15, yl[4])

    return c


def build_skylight() -> Canvas:
    """Crisp Pitched Teak & Brass Cabin Skylight (`32x16`, `2x1`)."""
    c = Canvas(32, 16)
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]

    # Outer dark-oak coaming footprint (`x=2..29, y=2..14`)
    c.rect(2, 2, 29, 14, dw[0])
    # Teak ridge & frame (`x=3..28, y=3..13`)
    c.rect(3, 3, 28, 13, wd[3])
    c.hline(3, 28, 3, cd[5])
    c.hline(3, 28, 7, yl[4])   # Central brass ridge bar!
    c.hline(3, 28, 8, ch[5])
    c.hline(3, 28, 13, wd[2])

    # North sloped glass panes (`y=4..6`) & South sloped glass panes (`y=9..12`)
    for px in range(5, 27):
        if px in (10, 15, 16, 21):
            # Teak & brass glazing mullions
            for py in (4, 5, 6, 9, 10, 11, 12):
                c.p(px, py, ch[5] if px in (15, 16) else wd[4])
            continue
        # North pane (warm amber glow)
        c.p(px, 4, og[3])
        c.p(px, 5, og[5])
        c.p(px, 6, rt[6])
        # South pane (brighter sunlit/candlelit amber glow + brass protective rod)
        c.p(px, 9, rt[6])
        c.p(px, 10, yl[4] if px % 2 == 0 else og[5])  # Brass guard bar!
        c.p(px, 11, og[5])
        c.p(px, 12, og[3])

    # Corner brass brackets
    for cx_b, cy_b in ((3, 3), (28, 3), (3, 13), (28, 13)):
        c.p(cx_b, cy_b, yl[5])

    return c


def main() -> None:
    pal = load_palette(PALETTE_PATH)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)

    master_bulk = build_master_bulkhead()
    bulk_n = master_bulk.crop(0, 0, 32, 48)
    bulk_stairs_n = master_bulk.crop(0, 48, 32, 32)
    bulk_door = master_bulk.crop(0, 80, 32, 48)
    bulk_stairs_s = master_bulk.crop(0, 128, 32, 32)
    bulk_s = master_bulk.crop(0, 160, 32, 80)
    helm_east = build_helm_east()
    skylight = build_skylight()

    parts: list[tuple[str, Canvas]] = [
        ("pi-qd-bulk-n", bulk_n),
        ("pi-qd-bulk-stairs", bulk_stairs_n),
        ("pi-qd-bulk-door", bulk_door),
        ("pi-qd-bulk-stairs-s", bulk_stairs_s),
        ("pi-qd-bulk-s", bulk_s),
        ("pi-qd-helm-east", helm_east),
        ("pi-qd-skylight", skylight),
    ]

    manifest_items = []
    for name, cv in parts:
        out_p = cv.save(PARTS_DIR / f"{name}.png")
        im = Image.open(out_p).convert("RGBA")
        v = verify_part_image(out_p, pal)
        assert v.palette_violations == 0, f"{name}: pv={v.palette_violations}"
        assert v.alpha_violations == 0, f"{name}: av={v.alpha_violations}"
        assert v.pure_black_pixels == 0, f"{name}: pure_black={v.pure_black_pixels}"
        assert v.ok, f"{name}: {v.errors}"
        sha = pixel_sha256(im)
        manifest_items.append({
            "id": name,
            "size": [im.width, im.height],
            "sha256": sha,
            "pv": v.palette_violations,
            "av": v.alpha_violations,
            "black": v.pure_black_pixels,
            "dark0": round(v.interior_dark0_ratio, 4),
        })
        print(
            f"[qd-v3] {name:22s} {im.width:3d}x{im.height:<3d} "
            f"pv=0 av=0 black=0 dark0={v.interior_dark0_ratio:.3f} sha={sha[:12]}"
        )

    (OUT_ROOT / "manifest.json").write_text(
        json.dumps({"version": 3, "parts": manifest_items}, indent=2) + "\n",
        encoding="utf-8",
    )

    # 3x preview strip on ocean + deck
    prev = Image.new("RGBA", (180, 256), (23, 90, 140, 255))
    prev.alpha_composite(master_bulk.to_image(), (24, 8))
    prev.alpha_composite(helm_east.to_image(), (96, 48))
    prev.alpha_composite(skylight.to_image(), (96, 112))
    HULL.scale_nn(prev, 3).save(SHEET_PARTS_PATH)
    print(f"[qd-v3] wrote preview -> {SHEET_PARTS_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
