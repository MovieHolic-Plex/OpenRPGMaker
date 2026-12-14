import math
import os
import random
import sys
from pathlib import Path
from PIL import Image, ImageDraw

random.seed(42)

PALETTE_HEX = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": ["#3a3452", "#544c68", "#706a80", "#908a94", "#b0aaa6", "#cdc8ba", "#e6e2d0"],
    "pavement": ["#2a2640", "#403a56", "#5a546c", "#767084", "#948e98", "#b2aca8", "#cec8bc"],
    "asphalt": ["#1c1a2c", "#2a2838", "#3a3848", "#4c4a5a", "#615f6e", "#787684"],
    "steel": ["#1c1c2c", "#30303f", "#484a58", "#646874", "#848a92", "#a8aeb0", "#cdd2d0"],
    "tile": ["#1e2440", "#2c3858", "#3e5070", "#546a88", "#7088a0", "#92a8b8", "#b8c8d0"],
    "glass": ["#0e1630", "#162a4a", "#224868", "#346a86", "#5490a8", "#86b8c8", "#c4e0e4"],
    "white": ["#6e6a84", "#9490a4", "#b4b0be", "#d0ccd4", "#e4e0e2", "#f2eeea", "#fcfaf4"],
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2f2"],
    "cream": ["#5e4f5c", "#857466", "#ab9a78", "#cdbd92", "#e4d6a8", "#f2e8c4", "#faf3dc"],
    "kinari": ["#6e5a6a", "#94808a", "#b8a49e", "#d6c4b4", "#ecd6c6", "#f6ead8"],
    "stone": ["#2b203f", "#4a3a52", "#6d6363", "#928484", "#aa9a94", "#c4b8ac", "#dcd4c4"],
    "flagstone": ["#2a2a30", "#44443e", "#605f52", "#7e7c68", "#9c9a82", "#bab8a0"],
    "wood": ["#1e1420", "#33202a", "#4a2e2c", "#633f2e", "#7e5536", "#9b6f44", "#b88c5c"],
    "cedar": ["#3b2634", "#5a3b38", "#7a543e", "#9a7048", "#b88e5c", "#d2ac78", "#e6c898"],
    "darkwood": ["#140c14", "#22141c", "#331e22", "#462a28", "#5c3a30", "#744e3c"],
    "floorwood": ["#3c1e24", "#5c3020", "#804818", "#a4662c", "#c48a48", "#dcb070"],
    "rooftile": ["#2b203f", "#562945", "#7a3440", "#a04a38", "#c67832", "#e0a04c", "#ecdb95"],
    "brick": ["#2e1830", "#4a2236", "#6b2c2b", "#893437", "#a8503e", "#c47452", "#dc9c74"],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": ["#0e2024", "#163428", "#204c2c", "#2f6a36", "#4b8c3c", "#73b83e", "#a4d468"],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": ["#4a2028", "#783420", "#a85420", "#d07a2c", "#e8a448", "#f6cc7c"],
    "yellow": ["#4a3020", "#7a5420", "#aa8024", "#d4ac38", "#ecd060", "#f8eca0"],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": ["#2a2838", "#3a3848", "#434151", "#4c4a5a", "#565464", "#615f6e"],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": ["#1b1a33", "#2a2c4a", "#3b4263", "#51597c", "#6a7592", "#8a94a8", "#adb3ba", "#d2d2cc"],
    "ibushi": ["#1f1c2e", "#302e42", "#464558", "#5f5f70", "#7c7d88", "#9c9ca0", "#bdbcb6", "#dcd9cc"],
    "kuro": ["#14121f", "#201e30", "#2f2e42", "#414257", "#575a6c", "#727685", "#949aa2", "#b9bdbc"],
    "cha": ["#24142a", "#3d1f30", "#5a2e33", "#77423a", "#95593f", "#b47a4c", "#d0a068", "#e8c890"],
    "midori": ["#12222c", "#1c3638", "#2a4e48", "#3d6a5a", "#588868", "#7ea67e", "#a8c49a", "#d0dcb8"],
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(int(x1), int(x2) + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(int(y1), int(y2) + 1):
        put(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: illegal RGB {(r, g, b)} at ({x},{y})")


def draw_teasel_head(img, cx, top_y, lopsided_dir):
    wood = PAL["wood"]
    straw = PAL["straw"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    base_y = top_y + 10

    # Back curving collar of pointed bracts (straw ramp)
    left_bract = [
        (cx - 2, base_y),
        (cx - 3, base_y),
        (cx - 4, base_y - 1),
        (cx - 5, base_y - 2),
        (cx - 5, base_y - 3),
        (cx - 6, base_y - 4),
        (cx - 6, base_y - 5),
        (cx - 6, base_y - 6),
    ]
    right_bract = [
        (cx + 2, base_y),
        (cx + 3, base_y),
        (cx + 4, base_y - 1),
        (cx + 5, base_y - 2),
        (cx + 5, base_y - 3),
        (cx + 6, base_y - 4),
        (cx + 6, base_y - 5),
        (cx + 6, base_y - 6),
    ]

    for i, (bx, by) in enumerate(left_bract):
        if i == len(left_bract) - 1:
            put(img, bx, by, straw[0])
            put(img, bx, by + 1, straw[4])
        else:
            put(img, bx - 1 if i < 5 else bx, by + (1 if i < 3 else 0), straw[0])
            put(img, bx, by, straw[4] if i >= 3 else straw[3])
            if i < 5:
                put(img, bx, by + 1, straw[0])
    put(img, cx - 6, base_y - 6, straw[0])
    put(img, cx - 6, base_y - 5, straw[4])
    put(img, cx - 7 if cx - 7 >= 1 else cx - 6, base_y - 4, straw[0])

    for i, (bx, by) in enumerate(right_bract):
        if i == len(right_bract) - 1:
            put(img, bx, by, straw[0])
        else:
            put(img, bx, by, straw[3] if i >= 3 else straw[2])
            if i < 5:
                put(img, bx, by + 1, straw[0])
            if bx + 1 < 31 and i >= 2:
                put(img, bx + 1, by, straw[0])
    put(img, cx + 6, base_y - 6, straw[0])
    put(img, cx + 6, base_y - 5, straw[3])

    # Brown oval prickly seed head (9px wide x 11px tall)
    half_widths = [1, 2, 3, 4, 4, 4, 4, 4, 3, 2, 1]
    for r, hw in enumerate(half_widths):
        y = top_y + r
        for dx in range(-hw, hw + 1):
            x = cx + dx
            is_edge = (r == 0) or (r == 10) or (abs(dx) == hw)
            if is_edge:
                put(img, x, y, wood[0])
            else:
                light = (-dx * 0.55) + ((4.5 - r) * 0.25)
                prickle = 0.75 if ((dx + r) % 2 == 0) else -0.65
                score = light + prickle
                if score > 1.5:
                    col = wood[5]
                elif score > 0.6:
                    col = wood[4]
                elif score > -0.3:
                    col = wood[3]
                elif score > -1.2:
                    col = wood[2]
                else:
                    col = wood[1]
                put(img, x, y, col)

    # Front 3/4 collar of pointed bracts hugging the base of the seed head
    hline(img, cx - 2, cx + 2, base_y, straw[0])
    put(img, cx - 2, base_y, straw[3])
    put(img, cx - 1, base_y, straw[4])
    put(img, cx, base_y, straw[3])
    put(img, cx + 1, base_y, straw[2])
    put(img, cx + 2, base_y, straw[1])

    # Pointed front-left, center, and front-right bract spikes
    put(img, cx - 3, base_y + 1, straw[4])
    put(img, cx - 4, base_y + 2, straw[0])
    put(img, cx - 3, base_y + 2, straw[0])

    put(img, cx, base_y - 1, straw[4])
    put(img, cx, base_y - 2, straw[0])
    put(img, cx, base_y + 1, straw[2])
    put(img, cx, base_y + 2, straw[0])

    put(img, cx + 3, base_y + 1, straw[2])
    put(img, cx + 4, base_y + 2, straw[0])
    put(img, cx + 3, base_y + 2, straw[0])

    # Lopsided white snowcap (3/4 rounded top dome overhanging one side)
    if lopsided_dir < 0:
        cap_rows = [
            (-2, -2, 1),
            (-1, -3, 3),
            (0, -4, 4),
            (1, -5, 4),
            (2, -5, 3),
            (3, -5, 1),
            (4, -5, -1),
            (5, -4, -2),
        ]
    else:
        cap_rows = [
            (-2, -1, 2),
            (-1, -3, 3),
            (0, -4, 4),
            (1, -4, 5),
            (2, -3, 5),
            (3, -1, 5),
            (4, 1, 5),
            (5, 2, 4),
        ]

    cap_pixels = set()
    for dy, x0, x1 in cap_rows:
        for dx in range(x0, x1 + 1):
            cap_pixels.add((cx + dx, top_y + dy))

    for (px, py) in cap_pixels:
        neighbors = [(px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)]
        if any(n not in cap_pixels for n in neighbors):
            put(img, px, py, cw[0])
        else:
            dx = px - cx
            dy = py - top_y
            # Top-left lighting across the rounded snow dome
            if dy <= 0 and dx <= 0:
                put(img, px, py, wh[6])
            elif dy <= 1 and dx <= 1:
                put(img, px, py, wh[5])
            elif dx <= 0 and dy <= 2:
                put(img, px, py, wh[5])
            elif dx <= 2 and dy <= 2:
                put(img, px, py, cw[4])
            elif dy <= 3 and dx <= 0:
                put(img, px, py, cw[4])
            elif dx >= 3 or dy >= 4:
                put(img, px, py, cw[1])
            else:
                put(img, px, py, cw[2])


def make_snow_capped_teasel():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    pav = PAL["pavement"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    straw = PAL["straw"]

    # Small soft opaque contact shadow & snow tuft at base
    hline(img, 10, 21, 30, pav[1])
    put(img, 9, 30, pav[2])
    put(img, 22, 30, pav[2])
    hline(img, 9, 22, 29, pav[0])
    put(img, 8, 29, pav[1])
    put(img, 23, 29, pav[1])

    # Base snow mound
    snow_base = [
        (26, 12, 19),
        (27, 10, 21),
        (28, 9, 22),
        (29, 10, 21),
    ]
    base_set = set()
    for sy, x0, x1 in snow_base:
        for sx in range(x0, x1 + 1):
            base_set.add((sx, sy))
    for (sx, sy) in base_set:
        if any((sx + ox, sy + oy) not in base_set for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            put(img, sx, sy, cw[0])
        else:
            if sx <= 14 and sy <= 27:
                put(img, sx, sy, wh[6])
            elif sx <= 17 and sy <= 28:
                put(img, sx, sy, wh[5])
            elif sx <= 19:
                put(img, sx, sy, cw[4])
            else:
                put(img, sx, sy, cw[2])

    # Central woody stalk rising out of snow and forking into 3 stems
    for y in range(22, 29):
        put(img, 14, y, straw[0])
        put(img, 15, y, straw[4] if y < 27 else straw[3])
        put(img, 16, y, straw[2])
        put(img, 17, y, straw[0])
    # Snow overlapping front of stalk base
    put(img, 14, 28, wh[5])
    put(img, 17, 28, cw[4])

    # Center upper stem (to center-back head at cx=16, base_y=13)
    for y in range(13, 23):
        put(img, 15, y, straw[0])
        put(img, 16, y, straw[3])
        put(img, 17, y, straw[0])
    # Tiny stem thorns
    put(img, 14, 18, straw[0])
    put(img, 18, 16, straw[0])

    # Left forked stem (from (15,23) to (7,20))
    left_stem = [(14, 23), (13, 23), (12, 22), (11, 22), (10, 21), (9, 21), (8, 20), (7, 20)]
    for sx, sy in left_stem:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            put(img, sx + ox, sy + oy, straw[0])
    for sx, sy in left_stem:
        put(img, sx, sy, straw[4])
        put(img, sx, sy + 1, straw[2])
        put(img, sx, sy + 2, straw[0])

    # Right forked stem (from (17,23) to (24,21))
    right_stem = [(17, 23), (18, 23), (19, 23), (20, 22), (21, 22), (22, 21), (23, 21), (24, 21)]
    for sx, sy in right_stem:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            put(img, sx + ox, sy + oy, straw[0])
    for sx, sy in right_stem:
        put(img, sx, sy, straw[3])
        put(img, sx, sy + 1, straw[1])
        put(img, sx, sy + 2, straw[0])

    # Clean fork junction highlight
    put(img, 15, 23, straw[4])
    put(img, 16, 23, straw[2])

    # Draw three large teasel seed heads back-to-front
    draw_teasel_head(img, cx=16, top_y=3, lopsided_dir=-1)
    draw_teasel_head(img, cx=7, top_y=10, lopsided_dir=-1)
    draw_teasel_head(img, cx=24, top_y=11, lopsided_dir=1)

    return img


def make_sprouting_winter_onion():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    pav = PAL["pavement"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    org = PAL["orange"]
    fol = PAL["foliage"]

    # Contact shadow along bottom of snow mound
    hline(img, 4, 11, 15, pav[1])
    put(img, 3, 15, pav[2])
    put(img, 12, 15, pav[2])
    put(img, 2, 14, pav[1])
    put(img, 13, 14, pav[1])

    # 3/4 snow cushion encircling the bulging bulb
    hline(img, 3, 12, 14, cw[0])
    put(img, 1, 13, cw[0])
    put(img, 2, 13, wh[5])
    put(img, 3, 13, wh[6])
    put(img, 4, 13, wh[5])
    hline(img, 5, 8, 13, cw[4])
    hline(img, 9, 11, 13, cw[2])
    hline(img, 12, 13, 13, cw[1])
    put(img, 14, 13, cw[0])

    # Back-side snow shoulders
    for y in (11, 12):
        put(img, 1, y, cw[0])
        put(img, 2, y, wh[6] if y == 11 else wh[5])
        put(img, 13, y, cw[2] if y == 11 else cw[1])
        put(img, 14, y, cw[0])
    put(img, 2, 10, cw[0])
    put(img, 13, 10, cw[0])

    # Snow lip overlapping base of copper onion bulb at y=12
    put(img, 3, 12, wh[5])
    put(img, 4, 12, cw[4])
    hline(img, 5, 10, 12, org[0])
    put(img, 11, 12, cw[2])
    put(img, 12, 12, cw[2])

    # Bulging copper onion bulb (x=3..12, y=7..11) with vertical papery skin ribs
    bulb_rows = {
        11: [org[0], org[3], org[4], org[3], org[2], org[3], org[2], org[1], org[1], org[0]],
        10: [org[0], org[4], org[4], org[3], org[4], org[3], org[2], org[2], org[1], org[0]],
        9:  [org[0], org[4], org[5], org[4], org[3], org[3], org[2], org[2], org[1], org[0]],
    }
    for y, cols in bulb_rows.items():
        for i, col in enumerate(cols):
            put(img, 3 + i, y, col)

    # Upper 3/4 rounded shoulder of copper bulb (y=8, x=4..11)
    row8 = [org[0], org[4], org[5], org[3], org[1], org[3], org[2], org[0]]
    for i, col in enumerate(row8):
        put(img, 4 + i, 8, col)

    # Split papery neck collar peeling open left & right (y=6..7)
    put(img, 4, 7, org[0])
    put(img, 5, 7, org[5])
    put(img, 6, 7, org[4])
    put(img, 10, 7, org[3])
    put(img, 11, 7, org[4])
    put(img, 12, 7, org[0])

    put(img, 4, 6, org[0])
    put(img, 5, 6, org[5])
    put(img, 10, 6, org[4])
    put(img, 11, 6, org[0])

    # Single folded green spear rising out of the open papery neck (y=0..7)
    # Central V-fold channel in dark foliage[1..2], lit left blade in foliage[5..6], right blade in foliage[3..4]
    put(img, 7, 7, fol[4])
    put(img, 8, 7, fol[1])
    put(img, 9, 7, fol[3])

    put(img, 6, 6, fol[0])
    put(img, 7, 6, fol[5])
    put(img, 8, 6, fol[1])
    put(img, 9, 6, fol[3])

    put(img, 6, 5, fol[0])
    put(img, 7, 5, fol[5])
    put(img, 8, 5, fol[2])
    put(img, 9, 5, fol[4])
    put(img, 10, 5, fol[0])

    put(img, 6, 4, fol[0])
    put(img, 7, 4, fol[6])
    put(img, 8, 4, fol[2])
    put(img, 9, 4, fol[4])
    put(img, 10, 4, fol[3])
    put(img, 11, 4, fol[0])

    put(img, 7, 3, fol[0])
    put(img, 8, 3, fol[6])
    put(img, 9, 3, fol[2])
    put(img, 10, 3, fol[4])
    put(img, 11, 3, fol[0])

    put(img, 8, 2, fol[0])
    put(img, 9, 2, fol[6])
    put(img, 10, 2, fol[4])
    put(img, 11, 2, fol[0])

    put(img, 9, 1, fol[0])
    put(img, 10, 1, fol[6])
    put(img, 11, 1, fol[0])

    put(img, 10, 0, fol[0])

    return img


def draw_ski_runner(img, xf, yf, max_back_steps):
    ced = PAL["cedar"]
    # Flat glide plank going back along 3/4 depth vector (+6, -8)
    for step in range(max_back_steps, -1, -1):
        rx = round(xf + step * 6.0 / 8.0)
        ry = yf - step
        put(img, rx - 1, ry, ced[0])
        put(img, rx, ry, ced[5])
        put(img, rx + 1, ry, ced[4])
        put(img, rx + 2, ry, ced[2])
        put(img, rx + 3, ry, ced[0])
        if step == max_back_steps:
            hline(img, rx - 1, rx + 2, ry - 1, ced[0])
        put(img, rx + 2, ry + 1, ced[0])

    # Bottom curve under front bend
    hline(img, xf - 1, xf + 2, yf + 1, ced[0])

    # Upturned front ski tip curling forward-left and sharply upward (yf down to yf-5)
    # y = yf (43)
    put(img, xf - 2, yf, ced[0])
    put(img, xf - 1, yf, ced[5])
    put(img, xf, yf, ced[4])
    put(img, xf + 1, yf, ced[2])

    # y = yf - 1 (42)
    put(img, xf - 3, yf - 1, ced[0])
    put(img, xf - 2, yf - 1, ced[5])
    put(img, xf - 1, yf - 1, ced[4])
    put(img, xf, yf - 1, ced[2])
    put(img, xf + 1, yf - 1, ced[0])
    put(img, xf - 2, yf, ced[0])

    # y = yf - 2 (41)
    put(img, xf - 4, yf - 2, ced[0])
    put(img, xf - 3, yf - 2, ced[6])
    put(img, xf - 2, yf - 2, ced[4])
    put(img, xf - 1, yf - 2, ced[2])
    put(img, xf, yf - 2, ced[0])

    # y = yf - 3 (40)
    put(img, xf - 4, yf - 3, ced[0])
    put(img, xf - 3, yf - 3, ced[6])
    put(img, xf - 2, yf - 3, ced[4])
    put(img, xf - 1, yf - 3, ced[0])

    # y = yf - 4 (39)
    put(img, xf - 4, yf - 4, ced[0])
    put(img, xf - 3, yf - 4, ced[5])
    put(img, xf - 2, yf - 4, ced[0])

    # y = yf - 5 (38): pointed upturned tip cap
    put(img, xf - 3, yf - 5, ced[0])
    put(img, xf - 2, yf - 5, ced[0])


def draw_steel_strut(img, x_left, y_top, y_bot):
    stl = PAL["steel"]
    for y in range(y_top, y_bot + 1):
        put(img, x_left, y, stl[0])
        put(img, x_left + 1, y, stl[5] if y == y_top + 1 else stl[4])
        put(img, x_left + 2, y, stl[2])
        put(img, x_left + 3, y, stl[0])


def make_sledge_back_bassinet_cart():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    pav = PAL["pavement"]
    ced = PAL["cedar"]
    red = PAL["red"]
    brk = PAL["brick"]
    stl = PAL["steel"]

    # 1. Soft opaque contact shadows hugging the two ski runners on the ground
    for step in range(0, 8):
        lx = round(6 + step * 6.0 / 8.0)
        ly = 43 - step
        hline(img, lx - 1, lx + 3, ly + 2, pav[1])
        hline(img, lx, lx + 2, ly + 1, pav[0])
    put(img, 4, 45, pav[2])
    put(img, 9, 45, pav[2])

    for step in range(0, 13):
        rx = round(17 + step * 6.0 / 8.0)
        ry = 43 - step
        hline(img, rx - 1, rx + 3, ry + 2, pav[1])
        hline(img, rx, rx + 2, ry + 1, pav[0])
    put(img, 15, 45, pav[2])
    put(img, 20, 45, pav[2])

    # Subtle under-basket ground shadow connecting the two runners back near the body
    for y in range(38, 42):
        hline(img, 11, 17, y, pav[2])

    # 2. Left ski runner & front-left steel strut (rear part tucks behind red basket)
    draw_ski_runner(img, xf=6, yf=43, max_back_steps=8)
    draw_steel_strut(img, x_left=7, y_top=36, y_bot=39)

    # 3. Right ski runner & front/rear steel struts
    draw_ski_runner(img, xf=17, yf=43, max_back_steps=12)
    draw_steel_strut(img, x_left=24, y_top=28, y_bot=31)
    draw_steel_strut(img, x_left=18, y_top=36, y_bot=39)

    # High under-basket steel frame cross-bar flush at y=36 (keeps upturned ski tips completely clear)
    hline(img, 10, 18, 36, stl[0])
    hline(img, 10, 18, 35, stl[2])

    # 4. Steam-bent bentwood push handle rising above back of basket (y=2..11, x=13..26)
    # Left upright (x=13..15, y=4..11)
    for y in range(4, 12):
        put(img, 13, y, ced[0])
        put(img, 14, y, ced[5])
        put(img, 15, y, ced[3])
        put(img, 16, y, ced[0])
    # Right upright (x=23..26, y=4..11)
    for y in range(4, 12):
        put(img, 23, y, ced[0])
        put(img, 24, y, ced[4])
        put(img, 25, y, ced[2])
        put(img, 26, y, ced[0])

    # Rounded top push bar arch (y=2..5, x=14..25)
    hline(img, 15, 24, 2, ced[0])
    put(img, 14, 3, ced[0])
    hline(img, 15, 19, 3, ced[6])
    hline(img, 20, 24, 3, ced[5])
    put(img, 25, 3, ced[0])

    put(img, 13, 4, ced[0])
    put(img, 14, 4, ced[5])
    hline(img, 15, 19, 4, ced[4])
    hline(img, 20, 24, 4, ced[2])
    put(img, 25, 4, ced[2])
    put(img, 26, 4, ced[0])
    hline(img, 16, 23, 5, ced[0])

    # Bentwood mid cross-brace loop (y=7..8, x=16..23)
    hline(img, 16, 23, 7, ced[0])
    hline(img, 15, 19, 8, ced[4])
    hline(img, 20, 24, 8, ced[3])
    hline(img, 16, 23, 9, ced[0])

    # 5. Tall Red Shopping Basket
    # 5a. Open 3/4 top mouth & recessed interior walls (y=11..19)
    for y in range(12, 19):
        t = (19 - y) / 8.0
        xl = round(6 + 6 * t)
        xr = round(21 + 6 * t)
        for x in range(xl + 1, xr):
            # Inner left wall deep shadow vs inner back wall dark red mesh
            if x <= xl + 3:
                put(img, x, y, red[0] if x == xl + 1 else red[1])
            else:
                is_rib = ((x - 13) % 3 == 0) or (y == 15)
                put(img, x, y, red[2] if is_rib else brk[0])

    # 5b. Shaded right side face of tall basket (connecting front-right x=21..20 to back-right x=27..26)
    for s in range(1, 7):
        dy_off = round(s * 8.0 / 6.0)
        y_top_s = 19 - dy_off
        y_bot_s = 35 - dy_off
        for y in range(y_top_s, y_bot_s + 1):
            t_v = (y - y_top_s) / max(1, (y_bot_s - y_top_s))
            x_front_r = 21 if (y + dy_off) < 28 else 20
            x = x_front_r + s
            is_border = (s == 6) or (y == y_bot_s) or (y == y_top_s)
            if is_border:
                put(img, x, y, red[0])
            else:
                y_equiv = y + dy_off
                is_band = (y_equiv in (25, 30)) or (s == 3)
                if is_band:
                    put(img, x, y, red[2])
                else:
                    put(img, x, y, red[0] if y_equiv in (21, 26, 31) else red[1])

    # 5c. Tall front face of red shopping basket (y=20..35, slight downward taper)
    for y in range(20, 36):
        xl = 6 if y < 28 else 7
        xr = 21 if y < 28 else 20
        if y == 35:
            hline(img, xl, xr, y, red[0])
            continue
        put(img, xl, y, red[0])
        # Corner ridge between front face and shaded right side face
        put(img, xr, y, red[2])

        for x in range(xl + 1, xr):
            is_hband = y in (25, 30, 34)
            is_vrib = x in (7, 10, 13, 16, 19)
            if is_hband or is_vrib:
                if x <= 11:
                    col = red[5] if (is_hband and is_vrib and x <= 10) else red[4]
                elif x <= 16:
                    col = red[4] if (is_hband and is_vrib) else red[3]
                else:
                    col = red[3] if (is_hband and is_vrib) else red[2]
                put(img, x, y, col)
            else:
                under_band = y in (21, 26, 31)
                if x <= 12:
                    put(img, x, y, red[1] if under_band else red[2])
                else:
                    put(img, x, y, red[0] if under_band else red[1])

    # 5d. Thick rolled red top rim framing the 3/4 basket mouth
    # Back rim (y=11..12, x=12..27)
    hline(img, 12, 27, 11, red[0])
    put(img, 12, 12, red[0])
    hline(img, 13, 19, 12, red[4])
    hline(img, 20, 26, 12, red[3])
    put(img, 27, 12, red[0])
    hline(img, 14, 25, 13, red[1])

    # Left and right angled top rims (y=12..18)
    for y in range(12, 19):
        t = (19 - y) / 8.0
        xl = round(6 + 6 * t)
        xr = round(21 + 6 * t)
        # Left rolled rim (lit from top-left)
        put(img, xl - 1 if xl > 6 else xl, y, red[0])
        put(img, xl, y, red[0])
        put(img, xl + 1, y, red[5] if y >= 15 else red[4])
        put(img, xl + 2, y, red[3])
        # Right rolled rim
        put(img, xr - 1, y, red[3])
        put(img, xr, y, red[0])

    # Front rolled rim (y=18..20, x=6..21)
    hline(img, 8, 19, 18, red[1])
    put(img, 6, 19, red[0])
    hline(img, 7, 14, 19, red[5])
    hline(img, 15, 20, 19, red[4])
    put(img, 21, 19, red[0])

    put(img, 6, 20, red[0])
    hline(img, 7, 12, 20, red[4])
    hline(img, 13, 18, 20, red[3])
    hline(img, 19, 20, 20, red[2])
    put(img, 21, 20, red[2])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-snow-capped-teasel", (32, 32), make_snow_capped_teasel()),
        ("fa-sprouting-winter-onion", (16, 16), make_sprouting_winter_onion()),
        ("fa-sledge-back-bassinet-cart", (32, 48), make_sledge_back_bassinet_cart()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()