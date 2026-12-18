import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def fill_rect(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, color)


def fill_ellipse_mask(cx, cy, rx, ry, w, h):
    pts = set()
    for y in range(h):
        for x in range(w):
            val = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if val <= 1.0:
                pts.add((x, y))
    return pts


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")
    pixels = img.load()
    opaque_count = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely empty")


def build_hunters_game_bag_stool():
    """32x32 px: Russet leather game bag stretched between crossed oak legs as a seat,
    with its broad scalloped flap buckled over the front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    wood = PAL["wood"]
    brick = PAL["brick"]
    dwood = PAL["darkwood"]
    yel = PAL["yellow"]

    # 1. Opaque soft contact shadow on ground plane (y=25..30)
    for y in range(25, 31):
        for x in range(2, 30):
            in_left_foot = ((x - 4.5) / 3.8) ** 2 + ((y - 28.5) / 2.0) ** 2 <= 1.0
            in_right_foot = ((x - 26.5) / 3.8) ** 2 + ((y - 28.5) / 2.0) ** 2 <= 1.0
            in_back_left = ((x - 7.5) / 3.2) ** 2 + ((y - 25.5) / 1.6) ** 2 <= 1.0
            in_back_right = ((x - 23.5) / 3.2) ** 2 + ((y - 25.5) / 1.6) ** 2 <= 1.0
            in_bridge = ((x - 15.5) / 10.5) ** 2 + ((y - 27.2) / 2.2) ** 2 <= 1.0
            if in_left_foot or in_right_foot or in_back_left or in_back_right or in_bridge:
                put(img, x, y, ink[1])

    hline(img, 6, 9, 25, ink[0])
    hline(img, 22, 25, 25, ink[0])
    fill_rect(img, 10, 27, 21, 28, ink[0])
    fill_rect(img, 3, 28, 6, 29, ink[0])
    fill_rect(img, 25, 28, 28, 29, ink[0])

    # 2. Rear crossed oak legs (receding in dark oak shades behind the bag)
    for y in range(11, 26):
        t = (y - 11) / 14.0
        xc_a = int(round(7.0 + t * 16.5))
        xc_b = 31 - xc_a
        hline(img, xc_a - 1, xc_a + 2, y, wood[0])
        hline(img, xc_b - 2, xc_b + 1, y, wood[0])

    for y in range(12, 25):
        t = (y - 11) / 14.0
        xc_a = int(round(7.0 + t * 16.5))
        xc_b = 31 - xc_a
        put(img, xc_b - 1, y, wood[2])
        put(img, xc_b, y, wood[1])
        put(img, xc_a, y, wood[2])
        put(img, xc_a + 1, y, wood[1])

    # 3. Front crossed oak legs (y=12..29, crossing cleanly at y=21 below the bag)
    def front_leg_centers(y):
        t = (y - 12.0) / 16.5
        xc_l2r = 4.2 + t * 22.6
        return xc_l2r, 31.0 - xc_l2r

    for y in range(12, 30):
        c1, c2 = front_leg_centers(y)
        x1 = int(round(c1))
        x2 = int(round(c2))
        hline(img, x1 - 2, x1 + 2, y, wood[0])
        hline(img, x2 - 2, x2 + 2, y, wood[0])

    for y in range(12, 29):
        _, c2 = front_leg_centers(y)
        x2 = int(round(c2))
        near_cross = 19 <= y <= 23
        c_top = wood[2] if near_cross else wood[4]
        c_mid = wood[1] if near_cross else wood[3]
        c_bot = wood[1] if near_cross else wood[2]
        put(img, x2 - 1, y, c_top)
        put(img, x2, y, c_mid)
        put(img, x2 + 1, y, c_bot)

    for y in range(19, 24):
        c1, _ = front_leg_centers(y)
        x1 = int(round(c1))
        put(img, x1 - 2, y, wood[0])
        put(img, x1 + 2, y, wood[0])

    for y in range(12, 29):
        c1, _ = front_leg_centers(y)
        x1 = int(round(c1))
        c_hi = wood[5] if y < 22 else wood[4]
        c_mid = wood[4] if y < 24 else wood[3]
        c_lo = wood[3] if y < 20 else wood[2]
        if y % 4 == 1:
            c_mid = wood[3]
        put(img, x1 - 1, y, c_lo)
        put(img, x1, y, c_mid)
        put(img, x1 + 1, y, c_hi)

    # Brass pivot bolt at the X-crossing (x=15..16, y=20..21)
    put(img, 15, 20, yel[5])
    put(img, 16, 20, yel[3])
    put(img, 15, 21, yel[3])
    put(img, 16, 21, yel[1])

    # 4. Lower russet game-bag pouch belly slung beneath the seat (x=8..23, y=13..19)
    for y in range(13, 20):
        if y <= 17:
            xl, xr = 8, 23
        elif y == 18:
            xl, xr = 9, 22
        else:
            xl, xr = 11, 20
        hline(img, xl, xr, y, brick[0])
        if y < 19:
            for x in range(xl + 1, xr):
                if y == 18:
                    shade = brick[2] if x < 16 else brick[1]
                else:
                    shade = brick[3] if x < 15 else (brick[2] if x < 20 else brick[1])
                if (x + y) % 2 == 0 and y >= 17 and shade == brick[2]:
                    shade = brick[3]
                put(img, x, y, shade)

    # 5. Top 3/4 Plane: Crossed-frame Oak Side Rails & Taut Stretched Russet Leather Seat (y=2..12)
    hline(img, 5, 7, 2, wood[0])
    put(img, 4, 3, wood[0])
    put(img, 5, 3, wood[6])
    put(img, 6, 3, wood[5])
    put(img, 7, 3, wood[0])
    put(img, 4, 4, wood[0])
    put(img, 5, 4, wood[5])
    put(img, 6, 4, wood[4])
    put(img, 7, 4, wood[0])

    hline(img, 24, 26, 2, wood[0])
    put(img, 24, 3, wood[0])
    put(img, 25, 3, wood[5])
    put(img, 26, 3, wood[4])
    put(img, 27, 3, wood[0])
    put(img, 24, 4, wood[0])
    put(img, 25, 4, wood[4])
    put(img, 26, 4, wood[3])
    put(img, 27, 4, wood[0])

    for y in range(3, 11):
        if y == 3:
            hline(img, 7, 10, 3, brick[0])
            hline(img, 21, 24, 3, brick[0])
            continue
        if y == 4:
            hline(img, 11, 20, 4, brick[0])

        xl = 4 if y <= 6 else 3
        xr = 31 - xl
        put(img, xl, y, brick[0])
        put(img, xr, y, brick[0])

        for x in range(xl + 1, xr):
            if y == 4 and 11 <= x <= 20:
                continue
            if x <= xl + 2:
                c = brick[6] if (x == xl + 1 and 5 <= y <= 8) else brick[5]
            elif x >= xr - 2:
                c = brick[4] if x == xr - 2 else brick[2]
            else:
                dist_center = abs(x - 15.5)
                if y == 5:
                    c = brick[5] if x < 18 else brick[4]
                elif y in (6, 7):
                    if x < 11:
                        c = brick[5]
                    elif x < 19:
                        c = brick[4] if dist_center > 3.5 else brick[3]
                    else:
                        c = brick[3]
                elif y == 8:
                    c = brick[5] if x < 12 else (brick[4] if x < 21 else brick[3])
                elif y == 9:
                    c = brick[5] if x < 19 else brick[4]
                else:
                    c = brick[6] if 8 <= x <= 16 else (brick[5] if x <= 22 else brick[4])
            put(img, x, y, c)

        if 5 <= y <= 9 and y % 2 == 1:
            put(img, 7, y, brick[2])
            put(img, 24, y, brick[1])

    # Exposed sturdy front oak rail end-caps (left x=2..6, right x=25..29, y=9..12)
    fill_rect(img, 2, 9, 6, 12, wood[0])
    hline(img, 3, 5, 9, wood[6])
    put(img, 3, 10, wood[6])
    put(img, 4, 10, wood[5])
    put(img, 5, 10, wood[4])
    put(img, 3, 11, wood[5])
    put(img, 4, 11, wood[3])
    put(img, 5, 11, wood[4])
    put(img, 2, 9, (0, 0, 0, 0))
    put(img, 3, 9, wood[0])
    put(img, 2, 12, (0, 0, 0, 0))
    put(img, 3, 12, wood[0])

    fill_rect(img, 25, 9, 29, 12, wood[0])
    put(img, 26, 10, wood[5])
    put(img, 27, 10, wood[4])
    put(img, 28, 10, wood[2])
    put(img, 26, 11, wood[4])
    put(img, 27, 11, wood[2])
    put(img, 28, 11, wood[1])
    put(img, 29, 9, (0, 0, 0, 0))
    put(img, 28, 9, wood[0])
    put(img, 29, 12, (0, 0, 0, 0))
    put(img, 28, 12, wood[0])

    # 6. Broad Scalloped Russet Flap Folded Over the Front (x=6..25, y=10..17)
    flap_bot = {
        6: 14,
        7: 15, 8: 16, 9: 16, 10: 16, 11: 15,
        12: 14,
        13: 16, 14: 17, 15: 17, 16: 17, 17: 17, 18: 16,
        19: 14,
        20: 15, 21: 16, 22: 16, 23: 16, 24: 15,
        25: 14,
    }

    for x, yb in flap_bot.items():
        if x in (6, 25):
            vline(img, x, 10, yb, brick[0])
            continue
        for y in range(11, yb):
            if y == 11:
                c = brick[5] if x < 19 else brick[4]
            elif x <= 10:
                c = brick[5] if y <= 13 else brick[4]
            elif x <= 18:
                c = brick[4] if y <= 15 else brick[3]
            else:
                c = brick[3] if y <= 14 else brick[2]

            if y == yb - 1 and x % 2 == 1:
                c = brick[6] if x <= 14 else brick[5]
            put(img, x, y, c)
        put(img, x, yb, brick[0])
        if 9 <= x <= 22 and yb + 1 <= 18:
            put(img, x, yb + 1, brick[1])

    # Center hunter's game-strap brass ring tab on middle scallop
    put(img, 15, 13, dwood[2])
    put(img, 16, 13, dwood[1])
    put(img, 15, 14, yel[4])
    put(img, 16, 14, yel[2])

    # Two vertical dark leather straps + gleaming brass buckles (left x=9..10, right x=21..22)
    for bx in (9, 21):
        put(img, bx, 14, dwood[3])
        put(img, bx + 1, 14, dwood[1])
        put(img, bx, 15, dwood[2])
        put(img, bx + 1, 15, dwood[0])
        put(img, bx, 16, yel[5])
        put(img, bx + 1, 16, yel[3])
        put(img, bx, 17, yel[3])
        put(img, bx + 1, 17, yel[1])
        put(img, bx, 18, dwood[3])
        put(img, bx + 1, 18, dwood[0])

    return img


def build_hound_grooming_block():
    """48x32 px: Low oval grooming platform with a green felt top, four stubby legs
    and a cutaway in the front edge holding a broad wooden brush."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    wood = PAL["wood"]
    fwood = PAL["floorwood"]
    green = PAL["green"]
    straw = PAL["straw"]
    dwood = PAL["darkwood"]
    yel = PAL["yellow"]

    # 1. Opaque ground contact shadow connecting under the low platform and 4 stubby legs
    for y in range(21, 31):
        for x in range(3, 45):
            in_main = ((x - 23.5) / 19.5) ** 2 + ((y - 25.5) / 3.8) ** 2 <= 1.0
            in_rl = ((x - 6.0) / 3.4) ** 2 + ((y - 22.8) / 1.5) ** 2 <= 1.0
            in_rr = ((x - 41.0) / 3.4) ** 2 + ((y - 22.8) / 1.5) ** 2 <= 1.0
            in_fl = ((x - 12.5) / 3.8) ** 2 + ((y - 28.2) / 2.0) ** 2 <= 1.0
            in_fr = ((x - 34.5) / 3.8) ** 2 + ((y - 28.2) / 2.0) ** 2 <= 1.0
            if in_main or in_rl or in_rr or in_fl or in_fr:
                put(img, x, y, ink[1])

    hline(img, 4, 8, 23, ink[0])
    hline(img, 39, 43, 23, ink[0])
    fill_rect(img, 14, 25, 33, 27, ink[0])
    fill_rect(img, 10, 28, 15, 29, ink[0])
    fill_rect(img, 32, 28, 37, 29, ink[0])

    # 2. Four Stubby Oak Legs (2 rear legs at outer curves, 2 front legs flanking cutaway)
    def draw_stubby_leg(x1, x2, y_top, y_bot, shades):
        hline(img, x1 + 1, x2 - 1, y_bot, wood[0])
        for y in range(y_top, y_bot):
            put(img, x1, y, wood[0])
            put(img, x2, y, wood[0])
            for idx, x in enumerate(range(x1 + 1, x2)):
                c = shades[min(idx, len(shades) - 1)]
                if y == y_bot - 2:
                    c = wood[max(1, wood.index(c) - 1)]
                put(img, x, y, c)
        put(img, x1, y_bot - 1, wood[0])
        put(img, x2, y_bot - 1, wood[0])

    draw_stubby_leg(4, 8, 15, 22, [wood[4], wood[3], wood[2]])
    draw_stubby_leg(39, 43, 15, 22, [wood[3], wood[2], wood[1]])
    draw_stubby_leg(10, 15, 21, 28, [wood[5], wood[4], wood[3], wood[2]])
    draw_stubby_leg(32, 37, 21, 28, [wood[4], wood[3], wood[2], wood[1]])

    # 3. Oval Platform Top & Thick Wooden Apron (x=2..45, y=3..24)
    cx, cy = 23.5, 10.5
    rx_out, ry_out = 21.8, 7.6
    rx_felt, ry_felt = 19.0, 5.6
    apron_h = 6

    top_pts = fill_ellipse_mask(cx, cy, rx_out, ry_out, 48, 32)
    felt_pts = fill_ellipse_mask(cx, cy, rx_felt, ry_felt, 48, 32)

    col_bounds = {}
    for (x, y) in top_pts:
        if x not in col_bounds:
            col_bounds[x] = [y, y]
        else:
            col_bounds[x][0] = min(col_bounds[x][0], y)
            col_bounds[x][1] = max(col_bounds[x][1], y)

    body_pts = set(top_pts)
    for x, (ymin, ymax) in col_bounds.items():
        for y in range(ymax + 1, ymax + apron_h + 1):
            body_pts.add((x, y))

    for (x, y) in sorted(body_pts):
        is_border = any(
            (x + dx, y + dy) not in body_pts
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            put(img, x, y, wood[0])
            continue

        ymin, ymax = col_bounds[x]
        if y <= ymax:
            if x + 2 * y < 34:
                c = wood[6]
            elif x + 2 * y < 48:
                c = wood[5]
            elif x < 34:
                c = wood[4]
            else:
                c = wood[3]
            put(img, x, y, c)
        else:
            dy = y - ymax
            if x < 10:
                idx = 5
            elif x < 19:
                idx = 4
            elif x < 31:
                idx = 3
            elif x < 39:
                idx = 2
            else:
                idx = 1

            if dy == 1 and x < 34:
                idx = min(5, idx + 1)
            elif dy == apron_h - 1:
                idx = max(1, idx - 1)
            elif (x // 5 + dy) % 3 == 0 and dy in (2, 3, 4):
                idx = max(1, idx - 1)
            put(img, x, y, wood[idx])

    for x, (_, ymax) in col_bounds.items():
        y_under = ymax + apron_h + 1
        if 5 <= x <= 7 and y_under <= 21:
            put(img, x, y_under, wood[1])
        if 40 <= x <= 42 and y_under <= 21:
            put(img, x, y_under, wood[1])
        if 11 <= x <= 14 and y_under <= 27:
            put(img, x, y_under, wood[1])
        if 33 <= x <= 36 and y_under <= 27:
            put(img, x, y_under, wood[1])

    # 4. Green Felt Top Inset (excluding front cutaway zone)
    for (x, y) in sorted(felt_pts):
        if 15 <= x <= 32 and y >= 12:
            continue
        is_felt_edge = any(
            (x + dx, y + dy) not in felt_pts or (15 <= x + dx <= 32 and y + dy >= 12)
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_felt_edge:
            put(img, x, y, green[0])
            continue

        light_d = ((x - 14.5) / 16.0) ** 2 + ((y - 8.2) / 4.8) ** 2
        if light_d < 0.24:
            c = green[4]
            if (x, y) in ((13, 8), (16, 7), (15, 9)):
                c = green[5]
        elif light_d < 0.80:
            c = green[3]
            if (x * 7 + y * 13) % 11 == 0:
                c = green[4]
            elif (x * 5 + y * 9) % 15 == 0:
                c = green[2]
        elif light_d < 1.45:
            c = green[2]
            if (x * 7 + y * 11) % 13 == 0:
                c = green[3]
        else:
            c = green[1]
        put(img, x, y, c)

    for tx, ty in ((8, 10), (15, 6), (24, 5), (32, 6), (39, 10)):
        put(img, tx, ty, yel[3])

    # 5. Carved Front-Edge Cutaway Pocket (x=15..32, y=12..24)
    hline(img, 15, 32, 12, wood[5])
    put(img, 15, 12, wood[4])
    put(img, 32, 12, wood[3])
    hline(img, 15, 32, 13, wood[0])

    for y in range(14, 23):
        put(img, 15, y, wood[0])
        put(img, 32, y, wood[0])
        put(img, 16, y, wood[1] if y < 19 else wood[2])
        put(img, 31, y, wood[4] if y < 20 else wood[3])
        for x in range(17, 31):
            put(img, x, y, wood[1] if y <= 16 else wood[2])

    hline(img, 16, 31, 22, wood[3])
    put(img, 16, 22, wood[4])
    put(img, 17, 22, wood[4])
    hline(img, 18, 29, 22, wood[1])
    hline(img, 16, 23, 23, wood[3])
    hline(img, 24, 31, 23, wood[2])
    put(img, 15, 23, wood[0])
    put(img, 32, 23, wood[0])
    hline(img, 15, 32, 24, wood[0])

    # 6. Broad Wooden Hound Brush Sitting Inside the Cutaway (x=17..30, y=14..21)
    hline(img, 19, 28, 14, fwood[0])
    put(img, 18, 15, fwood[0])
    put(img, 29, 15, fwood[0])
    for y in range(16, 19):
        put(img, 17, y, fwood[0])
        put(img, 30, y, fwood[0])

    for x in range(19, 29):
        put(img, x, 15, fwood[5] if x <= 24 else fwood[4])
    for x in range(18, 30):
        put(img, x, 16, fwood[5] if x <= 22 else (fwood[4] if x <= 27 else fwood[3]))
        put(img, x, 17, fwood[4] if x <= 24 else fwood[3])
        put(img, x, 18, fwood[3] if x <= 22 else (fwood[2] if x <= 27 else fwood[1]))

    hline(img, 22, 25, 14, dwood[0])
    put(img, 22, 15, dwood[4])
    put(img, 23, 15, dwood[4])
    put(img, 24, 15, dwood[3])
    put(img, 25, 15, dwood[2])
    put(img, 22, 16, dwood[3])
    put(img, 23, 16, dwood[3])
    put(img, 24, 16, dwood[2])
    put(img, 25, 16, dwood[1])
    hline(img, 22, 25, 17, dwood[0])
    put(img, 21, 16, yel[4])
    put(img, 26, 16, yel[3])

    for y in (19, 20):
        put(img, 17, y, straw[0])
        put(img, 30, y, straw[0])
        for x in range(18, 30):
            if x % 2 == 0:
                c = straw[5] if (x <= 23 and y == 19) else (straw[4] if x <= 26 else straw[3])
            else:
                c = straw[2] if x <= 24 else straw[1]
            put(img, x, y, c)
    hline(img, 18, 29, 21, straw[0])

    return img


def build_snowshoe_mending_frame():
    """32x48 px: One broad teardrop snowshoe sits upright in a forked floor clamp,
    with tan lacing across its lower half and open space above."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    ink = PAL["ink"]
    wood = PAL["wood"]
    fwood = PAL["floorwood"]
    straw = PAL["straw"]
    dwood = PAL["darkwood"]
    steel = PAL["steel"]

    # 1. Opaque Ground Contact Shadow (y=43..46)
    for y in range(43, 47):
        for x in range(3, 29):
            if x in (3, 28) and y in (43, 46):
                continue
            put(img, x, y, ink[1])
    fill_rect(img, 4, 44, 27, 45, ink[0])
    hline(img, 6, 25, 46, ink[0])

    # 2. Heavy 3/4 Timber Floor Clamp Base (y=34..45)
    hline(img, 6, 25, 34, wood[0])
    for y in range(35, 41):
        xl = 5 if y <= 36 else 4
        xr = 31 - xl
        put(img, xl, y, wood[0])
        put(img, xr, y, wood[0])
        for x in range(xl + 1, xr):
            if x < 14:
                c = wood[5]
            elif x < 22:
                c = wood[4]
            else:
                c = wood[3]
            if (y == 36 and 7 <= x <= 20) or (y == 39 and 10 <= x <= 25):
                c = wood[wood.index(c) - 1]
            if 9 <= x <= 23 and 36 <= y <= 39:
                c = wood[2] if x < 16 else wood[1]
            put(img, x, y, c)

    put(img, 7, 39, steel[5])
    put(img, 7, 40, steel[2])
    put(img, 24, 39, steel[4])
    put(img, 24, 40, steel[1])

    put(img, 4, 41, wood[0])
    put(img, 27, 41, wood[0])
    hline(img, 5, 16, 41, wood[6])
    hline(img, 17, 23, 41, wood[5])
    hline(img, 24, 26, 41, wood[4])

    for y in (42, 43):
        put(img, 4, y, wood[0])
        put(img, 27, y, wood[0])
        for x in range(5, 27):
            if y == 42:
                c = wood[4] if x < 15 else (wood[3] if x < 23 else wood[2])
            else:
                c = wood[3] if x < 13 else (wood[2] if x < 22 else wood[1])
            put(img, x, y, c)

    hline(img, 11, 20, 43, wood[0])
    for x in range(11, 21):
        put(img, x, 44, ink[0])

    put(img, 4, 44, wood[0])
    hline(img, 5, 7, 44, wood[3])
    hline(img, 8, 9, 44, wood[2])
    put(img, 10, 44, wood[0])
    hline(img, 5, 9, 45, wood[0])

    put(img, 21, 44, wood[0])
    hline(img, 22, 24, 44, wood[2])
    hline(img, 25, 26, 44, wood[1])
    put(img, 27, 44, wood[0])
    hline(img, 22, 26, 45, wood[0])

    # 3. Rear Jaw Backing & Central Y-Crotch Saddle of the Forked Clamp (behind snowshoe)
    for y in range(25, 34):
        hline(img, 5, 9, y, wood[0])
        hline(img, 6, 8, y, wood[2])
        hline(img, 22, 26, y, wood[0])
        hline(img, 23, 25, y, wood[1])
    fill_rect(img, 10, 35, 21, 38, wood[1])
    hline(img, 10, 21, 34, wood[0])

    # 4. Broad Teardrop Bentwood Snowshoe (y=2..38, floorwood frame + straw lacing)
    hline(img, 11, 20, 2, fwood[0])
    hline(img, 9, 22, 3, fwood[0])
    hline(img, 11, 16, 3, fwood[5])
    hline(img, 17, 20, 3, fwood[4])

    hline(img, 7, 24, 4, fwood[0])
    hline(img, 9, 16, 4, fwood[5])
    hline(img, 17, 22, 4, fwood[4])

    hline(img, 6, 25, 5, fwood[0])
    hline(img, 7, 11, 5, fwood[5])
    hline(img, 12, 19, 5, fwood[3])
    hline(img, 20, 24, 5, fwood[4])

    hline(img, 5, 26, 6, fwood[0])
    hline(img, 6, 9, 6, fwood[5])
    hline(img, 10, 21, 6, fwood[0])
    hline(img, 22, 25, 6, fwood[3])

    teardrop_out_l = {
        7: 5,
        8: 4, 9: 4,
        10: 3, 11: 3, 12: 3, 13: 3, 14: 3, 15: 3, 16: 3,
        17: 4, 18: 4,
        19: 4, 20: 4, 21: 4,
        22: 5, 23: 5,
        24: 6, 25: 6,
        26: 7, 27: 7,
        28: 8,
        29: 9, 30: 9,
        31: 10,
        32: 11,
        33: 12,
    }

    for y, xl in teardrop_out_l.items():
        xr = 31 - xl
        inl = xl + 3
        inr = 31 - inl

        put(img, xl, y, fwood[0])
        put(img, xl + 1, y, fwood[5] if y < 22 else fwood[4])
        put(img, xl + 2, y, fwood[4] if y < 25 else fwood[3])
        put(img, inl, y, fwood[0])

        put(img, xr, y, fwood[0])
        put(img, xr - 1, y, fwood[2])
        put(img, xr - 2, y, fwood[3] if y < 24 else fwood[2])
        put(img, inr, y, fwood[0])
        if 7 <= y <= 17:
            put(img, inr - 1, y, fwood[0])
            put(img, inr, y, fwood[2])

        if y == 16:
            put(img, xl + 1, y, straw[4])
            put(img, xl + 2, y, straw[3])
            put(img, xr - 2, y, straw[3])
            put(img, xr - 1, y, straw[2])

    # Middle Wooden Crossbar (y=18..20, separating Open Space Above from Tan Lacing Below)
    hline(img, 7, 24, 18, fwood[0])
    hline(img, 6, 16, 19, fwood[5])
    hline(img, 17, 25, 19, fwood[4])
    hline(img, 6, 15, 20, fwood[3])
    hline(img, 16, 25, 20, fwood[2])

    # Tan Rawhide Lacing across the Lower Half (y=21..31)
    for y in range(21, 32):
        xl = teardrop_out_l[y]
        xr = 31 - xl
        l_start = xl + 3
        l_end = xr - 3

        if y % 2 == 1:
            put(img, xl + 2, y, straw[4])
            put(img, xl + 3, y, straw[3])
            put(img, xr - 3, y, straw[3])
            put(img, xr - 2, y, straw[2])

        if y == 21:
            hline(img, l_start + 1, l_end - 1, y, straw[0])
            for x in range(l_start + 1, l_end):
                if (x + y) % 2 == 0:
                    put(img, x, y, straw[3] if x <= 16 else straw[2])
            continue

        for x in range(l_start + 1, l_end):
            if (x + y) % 2 == 0:
                is_over = ((x + y) % 4 == 0) and ((x - y) % 4 == 0)
                if x <= 14:
                    c = straw[5] if is_over else straw[4]
                elif x <= 18:
                    c = straw[4] if is_over else straw[3]
                else:
                    c = straw[3] if is_over else straw[2]
            else:
                c = straw[1] if (x <= 15 and y <= 26) else straw[0]
            put(img, x, y, c)

    hline(img, 13, 18, 32, fwood[4])
    hline(img, 14, 17, 33, straw[3])
    put(img, 15, 33, straw[1])

    # Bound twin-strip teardrop snowshoe tail extending down into the fork throat (y=34..38)
    for y in range(34, 39):
        put(img, 13, y, fwood[0])
        put(img, 18, y, fwood[0])
        if y in (35, 36):
            put(img, 14, y, dwood[4])
            put(img, 15, y, steel[5] if y == 35 else dwood[3])
            put(img, 16, y, dwood[3])
            put(img, 17, y, dwood[2])
        elif y < 38:
            put(img, 14, y, fwood[4])
            put(img, 15, y, fwood[0])
            put(img, 16, y, fwood[0])
            put(img, 17, y, fwood[2])
        else:
            put(img, 14, 38, fwood[0])
            put(img, 15, 38, ink[0])
            put(img, 16, 38, ink[0])
            put(img, 17, 38, fwood[0])

    # 5. Front Jaws & Y-Arms of the Forked Floor Clamp Gripping the Snowshoe (y=24..39)
    hline(img, 5, 8, 24, wood[0])
    put(img, 4, 25, wood[0])
    hline(img, 5, 7, 25, wood[6])
    put(img, 8, 25, wood[5])
    put(img, 9, 25, wood[0])
    hline(img, 4, 9, 26, wood[0])
    hline(img, 5, 8, 26, wood[5])

    hline(img, 23, 26, 24, wood[0])
    put(img, 22, 25, wood[0])
    hline(img, 23, 25, 25, wood[5])
    put(img, 26, 25, wood[4])
    put(img, 27, 25, wood[0])
    hline(img, 22, 27, 26, wood[0])
    hline(img, 23, 26, 26, wood[4])

    for y in range(27, 33):
        put(img, 4, y, wood[0])
        put(img, 5, y, wood[5])
        put(img, 6, y, wood[4])
        put(img, 7, y, wood[4])
        put(img, 8, y, wood[3])
        put(img, 9, y, wood[0])

        put(img, 22, y, wood[0])
        put(img, 23, y, wood[4])
        put(img, 24, y, wood[3])
        put(img, 25, y, wood[2])
        put(img, 26, y, wood[1])
        put(img, 27, y, wood[0])

    y_arm_spans = {
        33: (5, 10),
        34: (6, 11),
        35: (7, 12),
        36: (8, 12),
        37: (9, 12),
    }
    for y, (lx1, lx2) in y_arm_spans.items():
        put(img, lx1, y, wood[0])
        put(img, lx2, y, wood[0])
        for x in range(lx1 + 1, lx2):
            put(img, x, y, wood[4] if x <= lx1 + 2 else wood[3])

        rx1, rx2 = 31 - lx2, 31 - lx1
        put(img, rx1, y, wood[0])
        put(img, rx2, y, wood[0])
        for x in range(rx1 + 1, rx2):
            put(img, x, y, wood[3] if x == rx1 + 1 else (wood[2] if x < rx2 - 1 else wood[1]))

    put(img, 10, 38, wood[0])
    hline(img, 11, 13, 38, wood[3])
    hline(img, 18, 20, 38, wood[2])
    put(img, 21, 38, wood[0])
    hline(img, 11, 20, 39, wood[0])

    # Steel Tightening Vise Screw & T-Handle on Right Fork Jaw (x=27..30, y=26..31)
    hline(img, 27, 28, 27, steel[0])
    put(img, 27, 28, steel[4])
    put(img, 28, 28, steel[5])
    put(img, 27, 29, steel[2])
    put(img, 28, 29, steel[3])
    hline(img, 27, 28, 30, steel[0])

    hline(img, 29, 30, 26, steel[0])
    put(img, 29, 27, steel[6])
    put(img, 30, 27, steel[0])
    put(img, 29, 28, steel[5])
    put(img, 30, 28, steel[0])
    put(img, 29, 29, steel[4])
    put(img, 30, 29, steel[0])
    put(img, 29, 30, steel[2])
    put(img, 30, 30, steel[0])
    hline(img, 29, 30, 31, steel[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-hunters-game-bag-stool", (32, 32), build_hunters_game_bag_stool),
        ("fa-hound-grooming-block", (48, 32), build_hound_grooming_block),
        ("fa-snowshoe-mending-frame", (32, 48), build_snowshoe_mending_frame),
    ]

    for sprite_id, (w, h), builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()