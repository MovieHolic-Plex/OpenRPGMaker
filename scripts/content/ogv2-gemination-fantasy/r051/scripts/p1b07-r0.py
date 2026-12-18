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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put_px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put_px(img, x, y, color)


def oval_span(y, cy, cx, rx, ry, power=2.0):
    dy = abs(y - cy) / ry
    if dy > 1.0:
        return None
    dx = rx * ((1.0 - (dy ** power)) ** (1.0 / power))
    x0 = int(math.ceil(cx - dx))
    x1 = int(math.floor(cx + dx))
    if x0 > x1:
        return None
    return (x0, x1)


def oval_y_bounds(x, cx, cy, rx, ry, power=2.0):
    dx = abs(x - cx) / rx
    if dx > 1.0:
        return None
    dy = ry * ((1.0 - (dx ** power)) ** (1.0 / power))
    y0 = int(round(cy - dy))
    y1 = int(round(cy + dy))
    return (y0, y1)


def draw_birch_bark_bread_bin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    white = PAL["white"]
    cha = PAL["cha"]
    darkwood = PAL["darkwood"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under flat base
    for y in range(21, 30):
        sp_out = oval_span(y, 24.8, 16.0, 14.3, 4.4, power=2.4)
        if sp_out:
            hline(img, sp_out[0], sp_out[1], y, asphalt[1])
        sp_in = oval_span(y, 24.6, 15.8, 13.3, 3.7, power=2.4)
        if sp_in:
            hline(img, sp_in[0], sp_in[1], y, asphalt[0])

    # 2. Flat oval wooden base (top plane y=17..26, front 2px lip down to y=28)
    for x in range(1, 31):
        b_top = oval_y_bounds(x, 15.5, 21.8, 14.6, 4.8, power=2.4)
        if not b_top:
            continue
        yt0, yt1 = b_top
        yb1 = yt1 + 2

        # Front vertical edge thickness of flat wooden base
        for y in range(yt1 + 1, yb1 + 1):
            if y == yb1 or x == 1 or x == 30:
                c = wood[0]
            else:
                if x < 10:
                    c = wood[4]
                elif x < 20:
                    c = wood[3]
                elif x < 26:
                    c = wood[2]
                else:
                    c = wood[1]
            put_px(img, x, y, c)

        # Top flat plane of wooden base
        for y in range(yt0, yt1 + 1):
            if y == yt0 or x == 1 or x == 30:
                c = wood[0]
            elif y == yt1:
                # Front bevel highlight where flat top meets vertical edge
                if x < 14:
                    c = wood[6]
                elif x < 23:
                    c = wood[5]
                else:
                    c = wood[4]
            else:
                if x < 10:
                    c = wood[5]
                elif x < 21:
                    c = wood[4]
                else:
                    c = wood[3]
                if (y == 21 and 4 <= x <= 12) or (y == 24 and 6 <= x <= 16):
                    c = wood[6] if x < 11 else wood[5]
            put_px(img, x, y, c)

    # Cast shadow of the bread box on the flat wooden base
    for x in range(4, 29):
        b_box = oval_y_bounds(x, 15.5, 21.0, 12.6, 3.9, power=2.3)
        if b_box:
            _, yb = b_box
            if yb + 1 <= 26:
                put_px(img, x, yb + 1, wood[1] if x > 14 else wood[2])
            if x >= 26 and yb <= 25:
                put_px(img, min(29, x + 1), yb, wood[1])

    # 3. Long oval birch-bark bread box body (x=3..28)
    # Top rim centered at cy=13.8, bottom seated on base at cy=20.8
    box_top_bounds = {}
    box_bot_bounds = {}
    for x in range(3, 29):
        bt = oval_y_bounds(x, 15.5, 13.8, 12.6, 3.8, power=2.3)
        bb = oval_y_bounds(x, 15.5, 20.8, 12.6, 3.8, power=2.3)
        if bt and bb:
            box_top_bounds[x] = bt
            box_bot_bounds[x] = bb

    # Back wall & dark interior cavity (exposed on left x=3..16)
    for x, (yt0, yt1) in box_top_bounds.items():
        put_px(img, x, yt0, cedar[0])
        if 4 <= x <= 27:
            put_px(img, x, yt0 + 1, cedar[3] if x < 14 else cedar[2])
        for y in range(yt0 + 2, yt1 + 1):
            put_px(img, x, y, darkwood[0] if y < yt0 + 4 else darkwood[1])

    # Rounded end of the dark rye loaf exposed in the left half (x=5..15, y=9..16)
    for y in range(9, 17):
        sp = oval_span(y, 13.0, 11.2, 6.2, 4.1, power=2.1)
        if not sp:
            continue
        lx0, lx1 = max(5, sp[0]), min(15, sp[1])
        for x in range(lx0, lx1 + 1):
            is_top_left_edge = (
                x == lx0
                or y == 9
                or (y == 10 and (x <= lx0 + 1))
                or (y == 11 and x == lx0)
            )
            if is_top_left_edge and y <= 14 and x <= 12:
                c = cha[0]
            elif x >= 13:
                # Deep cast shadow right under the slid-back lid edge
                c = darkwood[0] if x == 13 else darkwood[1]
            else:
                d_light = (x - 7.5) * 0.6 + (y - 10.5) * 1.1
                if d_light < 1.0:
                    c = cha[5]
                elif d_light < 2.3:
                    c = cha[4]
                elif d_light < 3.6:
                    c = cha[3]
                elif d_light < 4.8:
                    c = cha[2]
                else:
                    c = cha[1]
            put_px(img, x, y, c)

    # Pale flour-dusted score slashes on the rounded rye loaf crust
    put_px(img, 8, 11, cream[5])
    put_px(img, 9, 12, cha[6])
    put_px(img, 10, 10, cream[5])
    put_px(img, 11, 11, cha[6])

    # Front curved birch-bark wall of the bread box (covering bottom of loaf so it sits inside)
    for x in range(3, 29):
        if x not in box_top_bounds:
            continue
        yt0, yt1 = box_top_bounds[x]
        _, yb1 = box_bot_bounds[x]
        y_wall_start = yt0 if x in (3, 28) else yt1

        for y in range(y_wall_start, yb1 + 1):
            if x in (3, 28):
                c = cream[0]
            elif y == yb1:
                c = cedar[0]
            elif y == yb1 - 1:
                # Bottom stitched wooden hoop band
                if x < 11:
                    c = cedar[5] if x % 3 != 0 else cream[5]
                elif x < 21:
                    c = cedar[4] if x % 3 != 0 else cedar[2]
                else:
                    c = cedar[2] if x % 3 != 0 else cedar[1]
            elif y == yt1 and x <= 13:
                # Exposed open left top wooden rim band
                c = cedar[5] if x < 10 else cedar[4]
            elif y == yt1 + 1 and x <= 13:
                c = cedar[2] if x % 3 == 0 else cedar[3]
            else:
                # Cylindrical birch-bark shading left-to-right
                if x <= 5:
                    c = cream[3]
                elif x <= 9:
                    c = cream[6] if x in (7, 8) and y < yb1 - 2 else cream[5]
                elif x <= 17:
                    c = cream[4]
                elif x <= 22:
                    c = cream[3]
                elif x <= 25:
                    c = cream[2]
                else:
                    c = cream[1]
            put_px(img, x, y, c)

    # Outline front rim crease under exposed loaf opening
    for x in range(4, 14):
        _, yt1 = box_top_bounds[x]
        put_px(img, x, max(10, yt1 - 1), cedar[0] if x == 4 else darkwood[1])

    # Characteristic horizontal birch-bark lenticel marks on the box wall
    lenticels = [(6, 19), (7, 19), (11, 21), (12, 21), (16, 19), (17, 19), (18, 19), (22, 21), (23, 21), (25, 18)]
    for lx, ly in lenticels:
        if lx in box_bot_bounds and ly < box_bot_bounds[lx][1] - 1:
            put_px(img, lx, ly, cream[1] if lx < 19 else cream[0])
            if lx < 16:
                put_px(img, lx, ly - 1, cream[6])

    # 4. Pale curved lid slid back to the right (x=12..28), arching above the box
    for x in range(12, 29):
        bt = oval_y_bounds(x, 15.5, 13.8, 12.8, 3.9, power=2.3)
        if not bt:
            continue
        yt0, yt1 = bt
        # Smooth dome arch height tapering toward the rounded right end
        t_right = max(0.0, min(1.0, (28.2 - x) / 10.0))
        arch = int(round(5.2 * (t_right ** 0.55)))

        # Left opening edge curves gracefully in 3/4 view (x=12 at crest, x=13 at front/back rails)
        y_top = yt0 - arch
        y_bot = yt1
        if x == 12:
            y_top += 2
            y_bot -= 2
        if y_top > y_bot:
            continue

        for y in range(y_top, y_bot + 1):
            h_frac = (y - y_top) / max(1, (y_bot - y_top))
            if y == y_top or y == y_bot or x == 28 or (x == 12) or (x == 13 and (y <= y_top + 1 or y >= y_bot - 1)):
                c = cream[0]
            elif x == 13 and 1 < (y - y_top) < (y_bot - y_top):
                # Wooden edge trim along the front-left lip of the sliding curved lid
                c = cedar[5] if h_frac < 0.5 else cedar[3]
            else:
                # Pale outer silver-birch curved dome shading (top-left bright white/cream)
                if x >= 26:
                    c = cream[2] if h_frac > 0.5 else cream[3]
                elif x >= 24:
                    c = cream[3] if h_frac > 0.55 else white[4]
                elif h_frac < 0.28:
                    c = white[6] if x < 22 else cream[6]
                elif h_frac < 0.55:
                    c = white[5] if x < 21 else cream[5]
                elif h_frac < 0.80:
                    c = cream[5] if x < 19 else white[4]
                else:
                    c = cream[3]
            put_px(img, x, y, c)

    # Subtle pale birch bark lenticels on the curved lid
    for lx, ly in [(16, 8), (17, 8), (20, 11), (21, 11), (23, 9), (18, 14), (19, 14)]:
        put_px(img, lx, ly, white[3])
    for lx, ly in [(16, 7), (17, 7), (20, 10)]:
        put_px(img, lx, ly, white[6])

    # Small wooden finger-knob on the slid-back lid edge
    put_px(img, 14, 10, wood[0])
    put_px(img, 15, 10, wood[5])
    put_px(img, 14, 11, wood[4])
    put_px(img, 15, 11, wood[2])

    return img


def draw_split_back_pack_chair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    floorwood = PAL["floorwood"]
    straw = PAL["straw"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # 1. Contact shadows under the four low chair legs and seat
    hline(img, 4, 27, 29, asphalt[1])
    hline(img, 6, 26, 28, asphalt[1])
    for sx0, sx1, sy in [(4, 8, 29), (4, 8, 30), (24, 28, 29), (24, 28, 30), (7, 10, 27), (22, 25, 27)]:
        hline(img, sx0, sx1, sy, asphalt[0] if sy < 30 else asphalt[1])
    hline(img, 5, 7, 30, asphalt[0])
    hline(img, 25, 27, 30, asphalt[0])

    # 2. Rear legs peeking behind in 3/4 perspective (y=25..27)
    for bx0 in (7, 22):
        for y in range(25, 28):
            put_px(img, bx0, y, cedar[0])
            put_px(img, bx0 + 1, y, cedar[2] if y < 27 else cedar[0])
            put_px(img, bx0 + 2, y, cedar[1] if y < 27 else cedar[0])
            put_px(img, bx0 + 3, y, cedar[0])

    # 3. Forked oak back posts (left post stem x=6..9, right post stem x=22..25)
    def draw_forked_post(stem_x0, is_left):
        # Main post trunk y=6..16
        for y in range(6, 17):
            put_px(img, stem_x0, y, cedar[0])
            put_px(img, stem_x0 + 1, y, cedar[5] if is_left else cedar[4])
            put_px(img, stem_x0 + 2, y, cedar[3] if is_left else cedar[2])
            put_px(img, stem_x0 + 3, y, cedar[0])

        # Y-fork crotch at y=5
        fx = stem_x0 - 1
        put_px(img, fx, 5, cedar[0])
        put_px(img, fx + 1, 5, cedar[5])
        put_px(img, fx + 2, 5, cedar[4])
        put_px(img, fx + 3, 5, cedar[0])  # V-crotch center base
        put_px(img, fx + 4, 5, cedar[4])
        put_px(img, fx + 5, 5, cedar[3] if is_left else cedar[2])
        put_px(img, fx + 6, 5, cedar[0])

        # Split left & right prongs of the fork (y=1..4) with 2px open V-notch
        # Left prong of this post
        lp_rows = [
            (4, stem_x0 - 2, [cedar[0], cedar[5], cedar[4], cedar[0]]),
            (3, stem_x0 - 3, [cedar[0], cedar[5], cedar[4], cedar[0]]),
            (2, stem_x0 - 3, [cedar[0], cedar[6], cedar[5], cedar[0]]),  # 3/4 top cut plane
            (1, stem_x0 - 2, [cedar[0], cedar[0]]),
        ]
        for py, px0, cols in lp_rows:
            for i, col in enumerate(cols):
                put_px(img, px0 + i, py, col)

        # Right prong of this post
        rp_rows = [
            (4, stem_x0 + 3, [cedar[0], cedar[4], cedar[3] if is_left else cedar[2], cedar[0]]),
            (3, stem_x0 + 3, [cedar[0], cedar[5] if is_left else cedar[4], cedar[3] if is_left else cedar[2], cedar[0]]),
            (2, stem_x0 + 3, [cedar[0], cedar[6] if is_left else cedar[5], cedar[5] if is_left else cedar[4], cedar[0]]),
            (1, stem_x0 + 4, [cedar[0], cedar[0]]),
        ]
        for py, px0, cols in rp_rows:
            for i, col in enumerate(cols):
                put_px(img, px0 + i, py, col)

    draw_forked_post(6, True)
    draw_forked_post(22, False)

    # 4. Two wide leather shoulder straps stretched between the forked back posts
    # Strap 1: y=6..9, Strap 2: y=11..14 (leaving open air gaps at y=10 and y=15)
    for y_top in (6, 11):
        for x in range(6, 26):
            # Subtle 1px sag in middle interior highlights while keeping crisp 4px strap band
            sag = 1 if 12 <= x <= 19 else 0
            put_px(img, x, y_top, floorwood[0])
            put_px(img, x, y_top + 3, floorwood[0])

            # Upper & lower interior rows of wide leather strap
            if x in (6, 25):
                put_px(img, x, y_top + 1, floorwood[0])
                put_px(img, x, y_top + 2, floorwood[0])
            elif x <= 9:
                # Left post wrap cuff
                put_px(img, x, y_top + 1, floorwood[5] if x == 7 else floorwood[4])
                put_px(img, x, y_top + 2, floorwood[3])
            elif x >= 22:
                # Right post wrap cuff
                put_px(img, x, y_top + 1, floorwood[3])
                put_px(img, x, y_top + 2, floorwood[2] if x == 23 else floorwood[1])
            else:
                # Stretched central leather span with saddle stitching texture
                if sag == 0:
                    c_hi = floorwood[5] if x < 14 else floorwood[4]
                    c_lo = floorwood[3] if x < 18 else floorwood[2]
                else:
                    c_hi = floorwood[4] if x % 2 == 0 else floorwood[5]
                    c_lo = floorwood[2] if x > 16 else floorwood[3]
                put_px(img, x, y_top + 1, c_hi)
                put_px(img, x, y_top + 2, c_lo)

        # Post-wrap seam lines & bright brass rivets securing each wide strap
        vline(img, 9, y_top + 1, y_top + 2, floorwood[1])
        vline(img, 22, y_top + 1, y_top + 2, floorwood[1])
        put_px(img, 7, y_top + 1, yellow[4])
        put_px(img, 8, y_top + 2, floorwood[1])
        put_px(img, 24, y_top + 1, yellow[3])
        put_px(img, 24, y_top + 2, floorwood[0])

        # Center pack-strap keeper loop / leather buckle accent
        vline(img, 15, y_top + 1, y_top + 2, floorwood[5])
        vline(img, 16, y_top + 1, y_top + 2, floorwood[1])

    # 5. Square woven seat in 3/4 top-down perspective (y=16..23 top plane, y=23..25 front oak apron)
    seat_spans = {
        16: (6, 25),
        17: (6, 25),
        18: (5, 26),
        19: (5, 26),
        20: (5, 26),
        21: (4, 27),
        22: (4, 27),
        23: (4, 27),
    }

    for y, (sx0, sx1) in seat_spans.items():
        if y == 16:
            # Back oak seat rail
            hline(img, sx0, sx1, y, cedar[0])
            # Post base integration
            put_px(img, 7, 16, cedar[4])
            put_px(img, 8, 16, cedar[3])
            put_px(img, 23, 16, cedar[3])
            put_px(img, 24, 16, cedar[2])
        elif y == 23:
            # Front oak seat rail top bevel
            put_px(img, sx0, y, cedar[0])
            put_px(img, sx1, y, cedar[0])
            for x in range(sx0 + 1, sx1):
                if x < 14:
                    c = cedar[6]
                elif x < 22:
                    c = cedar[5]
                else:
                    c = cedar[4]
                put_px(img, x, y, c)
        else:
            # Side oak rails (3px wide each side)
            put_px(img, sx0, y, cedar[0])
            put_px(img, sx0 + 1, y, cedar[5])
            put_px(img, sx0 + 2, y, cedar[4])

            put_px(img, sx1 - 2, y, cedar[4])
            put_px(img, sx1 - 1, y, cedar[3])
            put_px(img, sx1, y, cedar[0])

            # Envelope-woven rush square interior (x from sx0+3 to sx1-3, y=17..22)
            wx0, wx1 = sx0 + 3, sx1 - 3
            for x in range(wx0, wx1 + 1):
                # Distance from inner edges to form 4 classic envelope-rush triangles
                dl = x - wx0
                dr = wx1 - x
                dt = (y - 17) * 2
                db = (22 - y) * 2

                if y == 17 and (x <= wx0 + 1 or x >= wx1 - 1):
                    # Corner shadow under back posts
                    c = straw[0]
                elif x == wx0 or y == 17:
                    c = straw[2] if (x + y) % 2 == 0 else straw[3]
                elif x == wx1:
                    c = straw[1]
                elif abs(dl - dt) <= 1 or abs(dr - dt) <= 1 or abs(dl - db) <= 1 or abs(dr - db) <= 1:
                    # Envelope diagonal rush cross-seams
                    c = straw[5] if x < 16 and (x + y) % 2 == 0 else straw[2]
                elif min(dl, dr) < min(dt, db):
                    # Left/right quadrants: horizontal rush strands
                    if y % 2 == 0:
                        c = straw[5] if x < 16 else straw[4]
                    else:
                        c = straw[3] if x < 16 else straw[2]
                else:
                    # Front/back quadrants: perpendicular vertical rush strands
                    if x % 2 == 0:
                        c = straw[5] if y < 21 and x < 18 else straw[4]
                    else:
                        c = straw[3] if x < 18 else straw[2]
                put_px(img, x, y, c)

    # Front oak apron face (y=24..25, x=4..27)
    put_px(img, 4, 24, cedar[0])
    put_px(img, 27, 24, cedar[0])
    for x in range(5, 27):
        if x < 13:
            c = cedar[4]
        elif x < 21:
            c = cedar[3]
        else:
            c = cedar[2]
        put_px(img, x, 24, c)
    hline(img, 4, 27, 25, cedar[0])

    # 6. Low sturdy front oak legs (y=24..29 at x=4..7 and x=24..27)
    for y in range(24, 30):
        # Front-left leg
        if y == 29:
            hline(img, 4, 7, y, cedar[0])
        else:
            put_px(img, 4, y, cedar[0])
            put_px(img, 5, y, cedar[5] if y < 27 else cedar[4])
            put_px(img, 6, y, cedar[3])
            put_px(img, 7, y, cedar[0])

        # Front-right leg
        if y == 29:
            hline(img, 24, 27, y, cedar[0])
        else:
            put_px(img, 24, y, cedar[0])
            put_px(img, 25, y, cedar[4] if y < 27 else cedar[3])
            put_px(img, 26, y, cedar[2] if y < 28 else cedar[1])
            put_px(img, 27, y, cedar[0])

    return img


def draw_sap_keg_yoke():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    floorwood = PAL["floorwood"]
    cream = PAL["cream"]
    white = PAL["white"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the single curved wooden carrier
    for y in range(23, 31):
        sp_out = oval_span(y, 26.2, 24.0, 21.8, 4.4, power=2.6)
        if sp_out:
            hline(img, sp_out[0], sp_out[1], y, asphalt[1])
        sp_in = oval_span(y, 26.0, 23.8, 20.6, 3.7, power=2.6)
        if sp_in:
            hline(img, sp_in[0], sp_in[1], y, asphalt[0])

    # Precompute the single curved wooden carrier rim bounds (x=2..45)
    carrier_bounds = {}
    for x in range(2, 46):
        cb = oval_y_bounds(x, 23.5, 16.5, 21.6, 5.1, power=2.6)
        if cb:
            carrier_bounds[x] = cb

    # 2. Back rim & dark hollow interior of the single curved wooden carrier
    for x, (yc0, yc1) in carrier_bounds.items():
        put_px(img, x, yc0, wood[0])
        if 3 <= x <= 44:
            put_px(img, x, yc0 + 1, wood[4] if x < 24 else wood[3])
            for y in range(yc0 + 2, yc1 + 2):
                put_px(img, x, y, darkwood[0] if y < yc0 + 5 else darkwood[1])

    # 3. Two squat birch sap kegs (left centered at x=13.0, right centered at x=34.0)
    def draw_squat_birch_keg(cx):
        # Barrel body staves from y=13 down to y=25 (lower third sits inside carrier)
        for y in range(13, 26):
            # Subtle squat barrel bulge around y=17..20
            bulge = 0.55 * math.sin(max(0.0, min(1.0, (y - 13.0) / 11.0)) * math.pi)
            rx = 7.8 + bulge
            x0 = int(round(cx - rx))
            x1 = int(round(cx + rx))
            for x in range(x0, x1 + 1):
                dx = x - cx
                if x == x0 or x == x1:
                    c = cream[0]
                elif dx <= -6.2:
                    c = cream[3]
                elif dx <= -2.8:
                    c = cream[6] if (-5.2 <= dx <= -3.8 and y < 20) else cream[5]
                elif dx <= 1.8:
                    c = cream[4]
                elif dx <= 4.8:
                    c = cream[3]
                elif dx <= 6.5:
                    c = cream[2]
                else:
                    c = cream[1]
                put_px(img, x, y, c)

        # Horizontal birch-bark lenticel markings on visible upper keg body
        ix = int(cx)
        for lx, ly in [(ix - 5, 16), (ix - 4, 16), (ix + 1, 17), (ix + 2, 17), (ix + 5, 16), (ix - 2, 20), (ix - 1, 20)]:
            put_px(img, lx, ly, cream[1] if lx < ix + 2 else cream[0])
            if lx < ix:
                put_px(img, lx, ly - 1, cream[6])

        # Snug curved wooden hoop wrapping the squat keg belly (around y=17..19)
        rx_h = 8.3
        x0_h = int(round(cx - rx_h))
        x1_h = int(round(cx + rx_h))
        for x in range(x0_h, x1_h + 1):
            nd = max(-1.0, min(1.0, (x - cx) / rx_h))
            yh = int(round(16.6 + 2.4 * math.sqrt(max(0.0, 1.0 - nd * nd))))
            if x == x0_h or x == x1_h:
                put_px(img, x, yh, floorwood[0])
                put_px(img, x, yh + 1, floorwood[0])
            else:
                if nd < -0.25:
                    ch0, ch1 = floorwood[5], floorwood[3]
                elif nd < 0.35:
                    ch0, ch1 = floorwood[4], floorwood[2]
                else:
                    ch0, ch1 = floorwood[2], floorwood[1]
                # Willow hoop binding notch near middle
                if abs(x - (ix - 1)) <= 0:
                    ch0, ch1 = floorwood[5], floorwood[4]
                elif abs(x - ix) <= 0:
                    ch0, ch1 = floorwood[1], floorwood[0]
                put_px(img, x, yh, ch0)
                put_px(img, x, yh + 1, ch1)

        # Pale round lid on top of each squat keg (y=10..17, wide 3/4 oval below central grip)
        for y in range(10, 18):
            sp = oval_span(y, 13.5, cx, 7.8, 3.7, power=2.0)
            if not sp:
                continue
            lx0, lx1 = sp
            sp_prev = oval_span(y - 1, 13.5, cx, 7.8, 3.7, power=2.0)
            sp_next = oval_span(y + 1, 13.5, cx, 7.8, 3.7, power=2.0)

            for x in range(lx0, lx1 + 1):
                is_top_outline = (sp_prev is None) or (x < sp_prev[0] or x > sp_prev[1])
                is_bot_outline = (sp_next is None) or (x < sp_next[0] or x > sp_next[1])

                if x == lx0 or x == lx1 or (is_top_outline and y <= 13):
                    c = cream[0]
                elif is_bot_outline:
                    # Crisp rim separation between pale round lid and birch staves below
                    c = white[1] if (x - cx) > 1 else white[2]
                else:
                    # Bright pale creamy-white round lid surface
                    dx = (x - cx) / 7.5
                    dy = (y - 13.5) / 3.5
                    rad = math.sqrt(dx * dx + dy * dy)
                    shade = dx * 0.55 + dy * 0.75
                    if 0.58 <= rad <= 0.74:
                        # Subtle turned-wood lid recess ring
                        c = white[3] if shade < 0 else white[5]
                    elif shade < -0.22:
                        c = white[6]
                    elif shade < 0.18:
                        c = white[5] if (x + y) % 3 != 0 else cream[6]
                    elif shade < 0.48:
                        c = white[4]
                    else:
                        c = white[3]
                put_px(img, x, y, c)

        # Small central wooden bung/lifting peg on each pale round lid
        put_px(img, ix - 1, 13, cedar[5])
        put_px(img, ix, 13, cedar[4])
        put_px(img, ix - 1, 14, cedar[3])
        put_px(img, ix, 14, cedar[1])

    draw_squat_birch_keg(13.0)
    draw_squat_birch_keg(34.0)

    # 4. Central wooden divider post & thick central carrying grip (above the pale round lids)
    # Central post between the two kegs (x=22..25, y=7..22)
    for y in range(7, 23):
        put_px(img, 22, y, wood[0])
        put_px(img, 23, y, wood[5] if y < 16 else wood[4])
        put_px(img, 24, y, wood[3] if y < 16 else wood[2])
        put_px(img, 25, y, wood[0])

    # Small angled yoke brackets under the central grip (y=7..9)
    for y, hw in [(7, 4), (8, 3), (9, 2)]:
        bx0, bx1 = 23 - hw, 24 + hw
        put_px(img, bx0, y, wood[0])
        put_px(img, bx1, y, wood[0])
        for x in range(bx0 + 1, bx1):
            put_px(img, x, y, wood[4] if x < 24 else wood[2])

    # Thick central carrying grip (x=14..33, y=2..7): chunky sculpted wooden handle
    for x in range(14, 34):
        # Sculpted ergonomic yoke profile: thick arched middle & flared rounded grip ends
        if x in (14, 33):
            gy0, gy1 = 4, 6
        elif x in (15, 16, 31, 32):
            gy0, gy1 = 3, 7
        elif x in (17, 18, 29, 30):
            gy0, gy1 = 3, 6
        else:
            gy0, gy1 = 2, 6

        for y in range(gy0, gy1 + 1):
            if y == gy0 or x in (14, 33):
                c = wood[0]
            elif y == gy1:
                # Seamlessly join into central post at x=22..25
                if 22 <= x <= 25:
                    c = wood[4] if x == 23 else (wood[3] if x == 24 else wood[0])
                else:
                    c = wood[0]
            elif y == gy0 + 1:
                # Visible 3/4 top plane of the thick carrying grip
                if x < 23:
                    c = cedar[5] if 16 <= x <= 21 else wood[6]
                elif x < 29:
                    c = wood[5]
                else:
                    c = wood[4]
            elif y == gy0 + 2:
                # Upper front face of thick grip
                if x < 22:
                    c = wood[5]
                elif x < 28:
                    c = wood[4]
                else:
                    c = wood[3]
            else:
                # Lower shaded underside bevel of thick grip
                c = wood[3] if x < 24 else wood[2]
            put_px(img, x, y, c)

    # 5. Front curved bentwood wall of the single wooden carrier (wrapping around both kegs)
    for x in range(2, 46):
        if x not in carrier_bounds:
            continue
        yc0, yc1 = carrier_bounds[x]
        y_top = yc0 if x in (2, 3, 44, 45) else yc1
        y_bot = yc1 + 7

        for y in range(y_top, y_bot + 1):
            dy = y - y_top
            if x in (2, 45) or y == y_bot:
                c = wood[0]
            elif dy == 0 and 4 <= x <= 43:
                # Inner rim outline hugging the squat birch kegs
                c = wood[0]
            elif dy == 1 and 3 <= x <= 44:
                # Rolled 3/4 top wooden rim highlight of the curved carrier
                if x < 19:
                    c = cedar[5]
                elif x < 31:
                    c = wood[6]
                elif x < 39:
                    c = wood[5]
                else:
                    c = wood[4]
            else:
                # Continuous curved bentwood cradle shading left-to-right
                if x <= 5:
                    base_idx = 4
                elif x <= 18:
                    base_idx = 5 if dy <= 3 else 4
                elif x <= 30:
                    base_idx = 4 if dy <= 3 else 3
                elif x <= 38:
                    base_idx = 3 if dy <= 3 else 2
                elif x <= 42:
                    base_idx = 2
                else:
                    base_idx = 1

                # Horizontal bentwood hoop/plank groove halfway down the carrier wall
                if dy == 4 and 4 <= x <= 43:
                    base_idx = max(1, base_idx - 2)
                elif dy == 5 and 5 <= x <= 34:
                    base_idx = min(6, base_idx + 1)

                c = wood[base_idx]
            put_px(img, x, y, c)

    # Traditional bentwood lap-joint seam & metal tacks at the center of the single carrier
    for y in range(23, 28):
        put_px(img, 21, y, wood[2])
        put_px(img, 26, y, wood[2])
    for ry in (24, 26):
        put_px(img, 23, ry, steel[5])
        put_px(img, 24, ry, steel[3])

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    pixels = img.load()
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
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
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Confirm ImageDraw is functional per Pillow usage contract
    _ = ImageDraw

    sprites = [
        ("fa-lodge-birch-bark-bread-bin", (32, 32), draw_birch_bark_bread_bin),
        ("fa-lodge-split-back-pack-chair", (32, 32), draw_split_back_pack_chair),
        ("fa-lodge-sap-keg-yoke", (48, 32), draw_sap_keg_yoke),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()