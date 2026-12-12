import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE_RGB = {
    ramp: [hex_to_rgb(hx) for hx in shades]
    for ramp, shades in PALETTE.items()
}

ALLOWED_RGBS = {
    rgb
    for shades in PALETTE_RGB.values()
    for rgb in shades
}


def c(ramp, idx):
    r, g, b = PALETTE_RGB[ramp][idx]
    return (r, g, b, 255)


def put(px, x, y, color, w=32, h=32):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def fill_rect(draw, x0, y0, x1, y1, color):
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_rush_seat_packstool():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    # 1. Soft opaque contact shadow beneath runners and low-hanging canvas belly
    for x in range(3, 29):
        if 3 <= x <= 8 or 23 <= x <= 28 or 9 <= x <= 22:
            put(px, x, 29, c("pavement", 0))
    for x in range(10, 22):
        put(px, x, 30, c("pavement", 0))
    fill_rect(draw, 3, 28, 8, 29, c("asphalt", 0))
    fill_rect(draw, 23, 28, 28, 29, c("asphalt", 0))
    fill_rect(draw, 9, 27, 22, 28, c("asphalt", 0))
    put(px, 2, 28, c("pavement", 0))
    put(px, 29, 28, c("pavement", 0))

    # 2. Rear wooden legs and receding runner beams (3/4 depth behind canvas bag)
    # Left back leg & receding runner
    fill_rect(draw, 5, 13, 8, 25, c("wood", 0))
    fill_rect(draw, 6, 14, 7, 24, c("wood", 2))
    fill_rect(draw, 6, 21, 8, 26, c("wood", 0))
    fill_rect(draw, 7, 22, 7, 25, c("wood", 4))
    put(px, 7, 21, c("wood", 5))

    # Right back leg & receding runner
    fill_rect(draw, 23, 13, 26, 25, c("wood", 0))
    fill_rect(draw, 24, 14, 25, 24, c("wood", 1))
    fill_rect(draw, 23, 21, 25, 26, c("wood", 0))
    fill_rect(draw, 24, 22, 24, 25, c("wood", 3))
    put(px, 24, 21, c("wood", 4))

    # 3. Slung green canvas bag beneath seat, rounded belly nearly touching ground (y=27)
    bag_spans = {
        14: (7, 24),
        15: (7, 24),
        16: (7, 24),
        17: (7, 24),
        18: (7, 24),
        19: (7, 24),
        20: (7, 24),
        21: (7, 24),
        22: (7, 24),
        23: (8, 23),
        24: (8, 23),
        25: (9, 22),
        26: (10, 21),
        27: (12, 19),
    }
    for y, (xl, xr) in bag_spans.items():
        for x in range(xl, xr + 1):
            # Outline along exposed bottom/sides of the rounded canvas belly
            is_edge = (
                x == xl
                or x == xr
                or y == 27
                or (y == 26 and (x <= 11 or x >= 20))
                or (y == 25 and (x <= 9 or x >= 22))
                or (y == 24 and (x == 8 or x == 23))
            )
            if is_edge:
                put(px, x, y, c("midori", 0))
            else:
                # Spherical volume shading lit from top-left
                dx = (x - 13.0) / 7.5
                dy = (y - 21.5) / 5.5
                dist = math.sqrt(dx * dx + dy * dy)
                if y == 15:
                    shade = 1
                elif y == 16:
                    shade = 2 if x > 16 else 3
                elif dist < 0.35:
                    shade = 6
                elif dist < 0.62:
                    shade = 5
                elif dist < 0.90:
                    shade = 4
                elif dist < 1.18 and y < 25:
                    shade = 3
                elif y >= 25 or x >= 20:
                    shade = 1 if (y == 26 or x >= 21) else 2
                else:
                    shade = 2
                put(px, x, y, c("midori", shade))

    # Folded canvas pack flap and tension folds from suspension corners
    for x in range(8, 24):
        flap_y = 20 if (11 <= x <= 20) else 19
        put(px, x, flap_y, c("midori", 1))
        if 9 <= x <= 19:
            put(px, x, flap_y - 1, c("midori", 5 if x <= 14 else 4))
    # Diagonal suspension creases showing weight sagging from side rails
    put(px, 9, 16, c("midori", 4))
    put(px, 10, 17, c("midori", 5))
    put(px, 11, 18, c("midori", 5))
    put(px, 22, 16, c("midori", 2))
    put(px, 21, 17, c("midori", 2))
    put(px, 20, 18, c("midori", 1))

    # Leather cinch strap & brass buckle on center of canvas bag belly
    fill_rect(draw, 15, 18, 16, 23, c("wood", 1))
    put(px, 15, 18, c("wood", 4))
    put(px, 15, 19, c("wood", 3))
    put(px, 15, 22, c("wood", 3))
    put(px, 15, 20, c("yellow", 4))
    put(px, 16, 20, c("yellow", 3))
    put(px, 15, 21, c("yellow", 3))
    put(px, 16, 21, c("yellow", 1))

    # 4. Square woven rush seat spanning top plane (y=3..12) + front roll (y=13..15)
    fill_rect(draw, 7, 3, 24, 15, c("straw", 0))
    for y in range(4, 13):
        for x in range(8, 24):
            dx_l = x - 8
            dx_r = 23 - x
            dy_t = round((y - 4) * 1.6)
            dy_b = round((12 - y) * 1.6)

            # Classic 4-quadrant envelope rush seat diagonals meeting at center seam
            on_tl = (y <= 8 and abs(dx_l - dy_t) == 0)
            on_bl = (y >= 8 and abs(dx_l - dy_b) == 0)
            on_tr = (y <= 8 and abs(dx_r - dy_t) == 0)
            on_br = (y >= 8 and abs(dx_r - dy_b) == 0)
            on_mid = (y == 8 and 14 <= x <= 17)

            if on_tl or on_mid:
                put(px, x, y, c("straw", 2))
            elif on_bl or on_tr or on_br:
                put(px, x, y, c("straw", 1))
            elif dy_t < min(dx_l, dx_r):
                # Top triangle: horizontal rush strands lit from top-left
                shade = 5 if ((y + (x // 3)) % 2 == 0 and x < 19) else 4
                if x >= 20 and y % 2 == 1:
                    shade = 3
                put(px, x, y, c("straw", shade))
            elif dy_b < min(dx_l, dx_r):
                # Front/bottom triangle: horizontal rush strands
                shade = 4 if ((y + (x // 3)) % 2 == 0 and x < 18) else 3
                put(px, x, y, c("straw", shade))
            elif dx_l <= dx_r:
                # Left triangle: vertical rush strands (bright)
                shade = 5 if (x <= 10 and y <= 7 and x % 2 == 0) else (4 if x % 2 == 0 else 3)
                put(px, x, y, c("straw", shade))
            else:
                # Right triangle: vertical rush strands (shaded)
                shade = 3 if x % 2 == 0 else 2
                put(px, x, y, c("straw", shade))

    # Rush seat curved front lip wrapping over hidden front stretcher bar (y=13..14)
    for x in range(8, 24):
        crest_shade = 5 if x <= 13 else (4 if x <= 19 else 3)
        put(px, x, 13, c("straw", crest_shade))
        wrap_shade = (3 if x % 2 == 0 else 2) if x <= 18 else (2 if x % 2 == 0 else 1)
        put(px, x, 14, c("straw", wrap_shade))
    # Subtle side-seam shadow where rush seat meets the two wooden runner rails
    for y in range(4, 15):
        put(px, 7, y, c("straw", 1 if 4 <= y <= 13 else 0))
        put(px, 24, y, c("straw", 1 if 4 <= y <= 13 else 0))

    # 5. Two stout wooden runner side-frames (left x=2..7, right x=24..29)
    # Left stout top rail (x=3..7, y=3..13)
    fill_rect(draw, 3, 3, 7, 13, c("wood", 0))
    for y in range(4, 12):
        put(px, 4, y, c("wood", 6 if y <= 8 else 5))
        put(px, 5, y, c("wood", 5 if y != 7 else 4))
        put(px, 6, y, c("wood", 4 if y != 9 else 3))
    # Front end-grain bevel of left top rail
    put(px, 4, 12, c("wood", 6))
    put(px, 5, 12, c("wood", 5))
    put(px, 6, 12, c("wood", 4))
    put(px, 4, 13, c("wood", 4))
    put(px, 5, 13, c("wood", 3))
    put(px, 6, 13, c("wood", 2))

    # Left stout front leg post (x=3..7, y=14..25)
    fill_rect(draw, 3, 14, 7, 25, c("wood", 0))
    for y in range(15, 25):
        put(px, 4, y, c("wood", 5))
        put(px, 5, y, c("wood", 4))
        put(px, 6, y, c("wood", 2))
    put(px, 5, 16, c("wood", 6))
    put(px, 5, 23, c("wood", 5))

    # Left stout bottom ground runner with upturned front sled-nose (x=2..7, y=25..28)
    fill_rect(draw, 2, 25, 7, 28, c("wood", 0))
    put(px, 2, 28, (0, 0, 0, 0))
    put(px, 2, 28, c("pavement", 0))
    put(px, 3, 25, c("wood", 6))
    put(px, 4, 25, c("wood", 5))
    put(px, 5, 25, c("wood", 5))
    put(px, 6, 25, c("wood", 3))
    put(px, 3, 26, c("wood", 5))
    put(px, 4, 26, c("wood", 4))
    put(px, 5, 26, c("wood", 3))
    put(px, 6, 26, c("wood", 2))
    put(px, 4, 27, c("wood", 3))
    put(px, 5, 27, c("wood", 2))
    put(px, 6, 27, c("wood", 1))

    # Right stout top rail (x=24..28, y=3..13)
    fill_rect(draw, 24, 3, 28, 13, c("wood", 0))
    for y in range(4, 12):
        put(px, 25, y, c("wood", 5 if y <= 7 else 4))
        put(px, 26, y, c("wood", 4 if y != 6 else 3))
        put(px, 27, y, c("wood", 3 if y != 9 else 2))
    put(px, 25, 12, c("wood", 5))
    put(px, 26, 12, c("wood", 4))
    put(px, 27, 12, c("wood", 3))
    put(px, 25, 13, c("wood", 3))
    put(px, 26, 13, c("wood", 2))
    put(px, 27, 13, c("wood", 1))

    # Right stout front leg post (x=24..28, y=14..25)
    fill_rect(draw, 24, 14, 28, 25, c("wood", 0))
    for y in range(15, 25):
        put(px, 25, y, c("wood", 4))
        put(px, 26, y, c("wood", 3))
        put(px, 27, y, c("wood", 1))
    put(px, 26, 16, c("wood", 5))
    put(px, 26, 23, c("wood", 4))

    # Right stout bottom ground runner with upturned front sled-nose (x=24..29, y=25..28)
    fill_rect(draw, 24, 25, 29, 28, c("wood", 0))
    put(px, 29, 28, c("pavement", 0))
    put(px, 25, 25, c("wood", 5))
    put(px, 26, 25, c("wood", 4))
    put(px, 27, 25, c("wood", 4))
    put(px, 28, 25, c("wood", 3))
    put(px, 25, 26, c("wood", 4))
    put(px, 26, 26, c("wood", 3))
    put(px, 27, 26, c("wood", 2))
    put(px, 28, 26, c("wood", 2))
    put(px, 25, 27, c("wood", 2))
    put(px, 26, 27, c("wood", 2))
    put(px, 27, 27, c("wood", 1))

    return img


def draw_biscuit_drum():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    # 1. Ground contact shadow beneath chocks, drum belly, and rolled-aside lid
    for x in range(1, 31):
        put(px, x, 28, c("pavement", 0))
    for x in range(3, 29):
        put(px, x, 29, c("pavement", 0))
    fill_rect(draw, 2, 26, 21, 28, c("asphalt", 0))
    fill_rect(draw, 22, 26, 29, 28, c("asphalt", 0))

    # 2. Wide blue biscuit drum cylinder in 3/4 top-down perspective (x=2..20, y=3..25)
    # Back top ellipse: cx=11.0, cy=8.5, rx=9.0, ry=5.5
    # Front open mouth ellipse: cx=11.0, cy=18.0, rx=9.0, ry=7.0
    cx = 11.0
    rx = 9.0
    cy_back, ry_back = 8.5, 5.5
    cy_front, ry_front = 18.0, 7.0

    def in_drum(x, y):
        db = ((x - cx) / rx) ** 2 + ((y - cy_back) / ry_back) ** 2
        df = ((x - cx) / rx) ** 2 + ((y - cy_front) / ry_front) ** 2
        mid = (cy_back <= y <= cy_front) and (abs(x - cx) <= rx)
        return (db <= 1.0) or mid or (df <= 1.0)

    # Fill drum top & barrel plane with cylindrical shading + corrugated metal rib
    for y in range(2, 26):
        for x in range(1, 22):
            if not in_drum(x, y):
                continue
            # Check outer 1px outline of drum silhouette
            is_outline = not (
                in_drum(x - 1, y)
                and in_drum(x + 1, y)
                and in_drum(x, y - 1)
                and in_drum(x, y + 1)
            )
            if is_outline:
                put(px, x, y, c("blue", 0))
                continue

            # Cylindrical top-left lighting across wide top surface
            if x <= 4:
                shade = 3
            elif x <= 8:
                shade = 5
            elif x <= 10:
                shade = 4
            elif x <= 14:
                shade = 3
            elif x <= 17:
                shade = 2
            else:
                shade = 1

            # Rolled back metal seam near back ellipse edge
            db = math.sqrt(((x - cx) / rx) ** 2 + ((y - cy_back) / ry_back) ** 2)
            if y <= 9 and 0.80 <= db <= 0.94:
                put(px, x, y, c("steel", 5 if x <= 11 else 3))
                continue

            # Pressed circumferential stiffening rib halfway along barrel
            d_rib = math.sqrt(((x - cx) / rx) ** 2 + ((y - 13.2) / 6.2) ** 2)
            if y <= 14 and 0.87 <= d_rib <= 0.96:
                put(px, x, y, c("blue", max(1, shade - 1)))
                continue
            if y <= 15 and 0.96 < d_rib <= 1.05:
                put(px, x, y, c("blue", min(5, shade + 1)))
                continue

            put(px, x, y, c("blue", shade))

    # Small vintage cream & brass tin label patch curved across top of drum barrel
    for x in range(8, 15):
        ly = 6 if 9 <= x <= 13 else 7
        put(px, x, ly, c("yellow", 3 if x <= 11 else 2))
        put(px, x, ly + 1, c("cream", 5 if x <= 11 else 4))
        put(px, x, ly + 2, c("yellow", 2 if x <= 11 else 1))

    # 3. Open front circular/elliptical mouth of drum & dark hollow interior
    for y in range(11, 26):
        for x in range(2, 21):
            df = math.sqrt(((x - cx) / rx) ** 2 + ((y - cy_front) / ry_front) ** 2)
            if df > 1.0:
                continue
            if df >= 0.88:
                # Outer contour of front rim
                put(px, x, y, c("blue", 0) if y >= 16 else c("steel", 1))
            elif df >= 0.73:
                # Rolled tin mouth rim lit from top-left
                if x <= 11 and y <= 18:
                    put(px, x, y, c("steel", 6))
                elif x <= 14 and y <= 20:
                    put(px, x, y, c("steel", 5))
                elif x >= 16 and y >= 19:
                    put(px, x, y, c("steel", 2))
                else:
                    put(px, x, y, c("steel", 4))
            else:
                # Deep dark drum cavity
                if x >= 14 and 17 <= y <= 22 and df >= 0.52:
                    put(px, x, y, c("blue", 1))
                elif y <= 15 or x <= 7:
                    put(px, x, y, c("ink", 0))
                else:
                    put(px, x, y, c("blue", 0))

    # 4. Thick square crackers wedged inside the open end of the drum
    def in_cavity(x, y):
        return (((x - cx) / (rx * 0.74)) ** 2 + ((y - cy_front) / (ry_front * 0.74)) ** 2) <= 1.0

    # Cracker A: back-left thick square cracker wedged inside left cavity (x=5..11, y=14..21)
    for y in range(14, 22):
        for x in range(5, 12):
            if not in_cavity(x, y):
                continue
            if y == 14 or x == 5 or y == 21 or x == 11:
                put(px, x, y, c("cedar", 0))
            elif y == 15:
                # Thick top biscuit edge
                put(px, x, y, c("cream", 6))
            elif x == 6 or x == 10 or y == 20:
                # Golden-baked crust border
                put(px, x, y, c("cedar", 5 if x <= 8 else 4))
            else:
                put(px, x, y, c("cream", 4))
    for px_x, px_y in [(7, 17), (9, 17), (7, 19), (9, 19)]:
        if in_cavity(px_x, px_y):
            put(px, px_x, px_y, c("cedar", 1))

    # Cracker B: back-right thick square cracker wedged at angle against right inner wall (x=11..18, y=15..22)
    for y in range(15, 23):
        for x in range(11, 19):
            if not in_cavity(x, y):
                continue
            if y == 15 or x == 11 or x == 18 or y == 22:
                put(px, x, y, c("cedar", 0))
            elif y == 16:
                # Thick top biscuit edge
                put(px, x, y, c("cream", 5))
            elif x == 12:
                # Thick left biscuit edge
                put(px, x, y, c("cream", 3))
            elif x == 17 or y == 21:
                put(px, x, y, c("cedar", 4))
            else:
                put(px, x, y, c("cream", 3 if x >= 15 else 4))
    for px_x, px_y in [(14, 18), (16, 18), (14, 20), (16, 20)]:
        if in_cavity(px_x, px_y):
            put(px, px_x, px_y, c("cedar", 1))

    # Cracker C: prominent front thick square cracker wedged across lower open mouth (x=7..15, y=17..24)
    # Protrudes 1px forward over bottom rim for unmistakable 3D thickness and square geometry
    fill_rect(draw, 7, 17, 15, 24, c("cedar", 0))
    # 2px thick top/right biscuit thickness planes
    for x in range(8, 14):
        put(px, x, 18, c("cream", 6))
    for y in range(18, 24):
        put(px, 14, y, c("cedar", 3 if y >= 20 else 4))
    # Square baked front face (x=8..13, y=19..23)
    for y in range(19, 24):
        for x in range(8, 14):
            if x == 8 or x == 13 or y == 19 or y == 23:
                put(px, x, y, c("cedar", 5 if (x <= 11 and y <= 21) else 4))
            else:
                put(px, x, y, c("cream", 5 if (x + y <= 29) else 4))
    # Classic biscuit docker pinholes
    for px_x, px_y in [(9, 20), (12, 20), (9, 22), (12, 22)]:
        put(px, px_x, px_y, c("cedar", 1))

    # 5. Two stout wooden wedge chocks cradling the left and right lower drum flanks
    # Left wooden chock (x=1..7, y=20..27)
    left_chock = [
        (1, 21, 3), (1, 22, 7), (2, 23, 7), (3, 24, 7),
        (4, 25, 7), (5, 25, 7), (6, 26, 7), (7, 26, 7),
    ]
    for x, y_top, y_bot in left_chock:
        for y in range(y_top, y_bot + 1):
            put(px, x, y, c("cedar", 0))
    # Left chock top bevel & front timber grain
    put(px, 2, 21, c("cedar", 6))
    put(px, 3, 22, c("cedar", 6))
    put(px, 2, 22, c("cedar", 5))
    put(px, 2, 23, c("cedar", 4))
    put(px, 3, 23, c("cedar", 5))
    put(px, 4, 24, c("cedar", 5))
    for x in range(2, 6):
        put(px, x, 24 if x <= 3 else 25, c("cedar", 4))
        put(px, x, 25 if x <= 3 else 26, c("cedar", 3))
    put(px, 2, 26, c("cedar", 2))
    put(px, 3, 26, c("cedar", 2))
    put(px, 6, 26, c("cedar", 3))
    for x in range(1, 8):
        put(px, x, 27, c("cedar", 0))
    for y in range(21, 27):
        put(px, 1, y, c("cedar", 0))

    # Right wooden chock (x=15..21, y=20..27)
    for y in range(21, 28):
        for x in range(15, 22):
            # Wedge rises toward outer right (x=20..21) and slopes under drum toward x=15
            min_y = 26 - ((x - 15) * 5 // 6)
            if y < min_y:
                continue
            if y == 27 or x == 21 or (x == 15 and y >= 26) or y == min_y:
                put(px, x, y, c("cedar", 0))
            elif y == min_y + 1:
                put(px, x, y, c("cedar", 5 if x <= 19 else 4))
            elif y == 26:
                put(px, x, y, c("cedar", 1 if x >= 19 else 2))
            else:
                put(px, x, y, c("cedar", 3 if (x + y) % 2 == 0 else 2))

    # 6. Round blue drum lid rolled aside to the right (x=22..30, y=15..27)
    # 2px metal cap flange on left edge + foreshortened round blue lid face
    lid_cx_back, lid_cy, lid_rx, lid_ry = 25.4, 21.0, 3.5, 5.8
    lid_cx_front = 26.5

    for y in range(15, 28):
        for x in range(22, 31):
            d_back = math.sqrt(((x - lid_cx_back) / lid_rx) ** 2 + ((y - lid_cy) / lid_ry) ** 2)
            d_front = math.sqrt(((x - lid_cx_front) / lid_rx) ** 2 + ((y - lid_cy) / lid_ry) ** 2)
            in_lid = (d_back <= 1.0 and x <= 26) or (d_front <= 1.0)
            if not in_lid:
                continue

            # Check outer contour
            nb_ok = True
            for nx, ny in [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]:
                nd_b = math.sqrt(((nx - lid_cx_back) / lid_rx) ** 2 + ((ny - lid_cy) / lid_ry) ** 2)
                nd_f = math.sqrt(((nx - lid_cx_front) / lid_rx) ** 2 + ((ny - lid_cy) / lid_ry) ** 2)
                if not ((nd_b <= 1.0 and nx <= 26) or (nd_f <= 1.0)):
                    nb_ok = False
                    break
            if not nb_ok:
                put(px, x, y, c("blue", 0))
                continue

            if d_front > 0.92:
                # Rolled tin edge flange of the lid
                put(px, x, y, c("steel", 5 if y <= 20 else 3))
            elif 0.54 <= d_front <= 0.72:
                # Stamped circular ridge on lid face
                put(px, x, y, c("blue", 5 if (x <= 26 and y <= 20) else 2))
            else:
                if x <= 26 and y <= 19:
                    put(px, x, y, c("blue", 4))
                elif x >= 28 or y >= 24:
                    put(px, x, y, c("blue", 2 if y <= 24 else 1))
                else:
                    put(px, x, y, c("blue", 3))

    # Central metal pull-tab on the rolled-aside lid
    put(px, 26, 20, c("steel", 6))
    put(px, 27, 21, c("steel", 4))
    put(px, 27, 22, c("blue", 1))

    return img


def draw_willow_pot_carrier():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    # 1. Soft opaque contact shadow beneath rounded wicker carrier base
    for y in range(27, 31):
        for x in range(5, 27):
            ds = ((x - 15.5) / 10.5) ** 2 + ((y - 28.5) / 2.0) ** 2
            if ds <= 1.0:
                put(px, x, y, c("asphalt", 0) if ds <= 0.62 else c("pavement", 0))

    # 2. Back wicker rim hints & back uprights of the two tall squared carrying loops
    # Back-left & back-right wicker collar peeks behind pot shoulders
    fill_rect(draw, 5, 13, 7, 16, c("floorwood", 0))
    put(px, 6, 14, c("floorwood", 4))
    put(px, 6, 15, c("orange", 3))
    fill_rect(draw, 24, 13, 26, 16, c("floorwood", 0))
    put(px, 25, 14, c("floorwood", 3))
    put(px, 25, 15, c("floorwood", 2))

    # Left tall squared loop: back upright (x=7..9, y=2..13)
    for y in range(2, 14):
        put(px, 7, y, c("floorwood", 0))
        put(px, 8, y, c("floorwood", 4 if y % 2 == 0 else 3))
        put(px, 9, y, c("floorwood", 0))

    # Right tall squared loop: back upright (x=22..24, y=2..13)
    for y in range(2, 14):
        put(px, 22, y, c("floorwood", 0))
        put(px, 23, y, c("floorwood", 3 if y % 2 == 0 else 2))
        put(px, 24, y, c("floorwood", 0))

    # 3. Round black cast-iron cooking pot (x=6..25, y=8..21)
    pot_cx = 15.5
    # Pot belly / shoulder wall sitting inside carrier
    for y in range(11, 22):
        for x in range(6, 26):
            db = ((x - pot_cx) / 9.8) ** 2 + ((y - 15.5) / 5.8) ** 2
            if db > 1.0:
                continue
            if x == 6 or x == 25 or db >= 0.88:
                put(px, x, y, c("kuro", 0))
            elif x <= 8:
                put(px, x, y, c("kuro", 3))
            elif x <= 10:
                put(px, x, y, c("kuro", 5 if (x == 9 and 14 <= y <= 18) else 4))
            elif x <= 13:
                put(px, x, y, c("kuro", 3))
            elif x <= 18:
                put(px, x, y, c("kuro", 2))
            elif x <= 23:
                put(px, x, y, c("kuro", 1))
            else:
                put(px, x, y, c("kuro", 2))

    # Open round iron rim in 3/4 top-down view (cx=15.5, cy=12.0, rx=9.5, ry=4.2)
    rim_cy, rim_rx, rim_ry = 12.0, 9.5, 4.2
    for y in range(8, 17):
        for x in range(6, 26):
            dr = math.sqrt(((x - pot_cx) / rim_rx) ** 2 + ((y - rim_cy) / rim_ry) ** 2)
            if dr > 1.04:
                continue
            if dr >= 0.84:
                # Crisp dark iron contour around thick rolled rim
                put(px, x, y, c("kuro", 0))
            elif dr >= 0.61:
                # Thick rolled cast-iron lip catching top-left light
                if (x <= 14 and y <= 10) or (8 <= x <= 13 and y >= 14):
                    put(px, x, y, c("kuro", 6 if (9 <= x <= 12) else 5))
                elif x <= 18:
                    put(px, x, y, c("kuro", 4))
                else:
                    put(px, x, y, c("kuro", 3))
            else:
                # Hollow dark iron pot interior: shadow under top-left lip, lit far right inner wall
                if y <= 11 and x <= 16:
                    put(px, x, y, c("kuro", 0))
                elif x <= 14:
                    put(px, x, y, c("kuro", 1 if y >= 12 else 0))
                elif x >= 19 and y <= 13:
                    put(px, x, y, c("kuro", 3))
                elif x >= 16:
                    put(px, x, y, c("kuro", 2))
                else:
                    put(px, x, y, c("kuro", 1))

    # 4. Low amber wicker carrier cradling the lower half of the pot (x=4..27, y=16..28)
    def collar_top_y(x):
        t = max(0.0, 1.0 - ((x - 15.5) / 11.5) ** 2)
        return int(round(15.5 + 3.6 * math.sqrt(t)))

    def basket_half_w(y):
        if y <= 21:
            return 11.6
        # Smooth rounded basket taper to base at y=28
        t = (y - 21.0) / 7.0
        return 11.6 - 5.2 * (t * t)

    for y in range(16, 29):
        hw = basket_half_w(y)
        xl = int(math.ceil(15.5 - hw))
        xr = int(math.floor(15.5 + hw))
        for x in range(xl, xr + 1):
            ct = collar_top_y(x)
            if y < ct:
                continue

            # Outer basket perimeter outline
            next_hw = basket_half_w(y + 1) if y < 28 else 0.0
            next_xl = int(math.ceil(15.5 - next_hw))
            next_xr = int(math.floor(15.5 + next_hw))
            is_bottom_edge = (y == 28) or (x < next_xl) or (x > next_xr)
            if x == xl or x == xr or is_bottom_edge or y == ct:
                put(px, x, y, c("floorwood", 0))
                continue

            # Thick twisted rope-braid upper wicker collar (2px band below ct)
            if y <= ct + 2:
                if y == ct + 2 and ct + 2 < 27:
                    # Subtle dark groove under the braided rim
                    put(px, x, y, c("floorwood", 1 if x <= 19 else 0))
                else:
                    twist = (x + y) % 3
                    if x <= 11:
                        col = c("orange", 5) if twist == 0 else (c("floorwood", 5) if twist == 1 else c("orange", 3))
                    elif x <= 19:
                        col = c("orange", 4) if twist == 0 else (c("floorwood", 4) if twist == 1 else c("floorwood", 2))
                    else:
                        col = c("floorwood", 3) if twist == 0 else (c("orange", 2) if twist == 1 else c("floorwood", 1))
                    put(px, x, y, col)
                continue

            # Braided bottom foot ring (y == 27)
            if y == 27:
                put(px, x, y, c("floorwood", 3 if (x <= 14 and x % 2 == 0) else (2 if x <= 18 else 1)))
                continue

            # Woven willow basket body: over-and-under horizontal weavers & vertical stakes
            is_stake = ((x - 3) % 4 == 0)
            weave_up = (((x // 2) + y) % 2 == 0)
            if x <= 11:
                if is_stake:
                    col = c("orange", 4) if y % 2 == 0 else c("floorwood", 3)
                else:
                    col = c("orange", 5 if x <= 8 else 4) if weave_up else c("orange", 3)
            elif x <= 19:
                if is_stake:
                    col = c("floorwood", 4) if y % 2 == 0 else c("floorwood", 2)
                else:
                    col = c("floorwood", 5 if x <= 15 else 4) if weave_up else c("floorwood", 2)
            else:
                if is_stake:
                    col = c("floorwood", 3) if y % 2 == 0 else c("floorwood", 1)
                else:
                    col = c("floorwood", 3) if weave_up else c("floorwood", 1)
            put(px, x, y, col)

    # 5. Two tall squared carrying loops rising well above the open iron rim (up to y=2)
    # Left tall squared loop: front upright (x=2..4, y=3..17) + squared top bar (x=2..9, y=2..4)
    # Note: x=5..6, y=5..15 remains an open window through the loop!
    for y in range(4, 18):
        put(px, 2, y, c("floorwood", 0))
        wrap = c("orange", 5) if y % 3 == 0 else (c("floorwood", 5) if y % 3 == 1 else c("orange", 3))
        put(px, 3, y, wrap)
        put(px, 4, y, c("floorwood", 0))

    # Left loop squared top crossbar connecting front upright (2..4) to back upright (7..9)
    for x in range(3, 10):
        put(px, x, 2, c("floorwood", 0))
    put(px, 2, 3, c("floorwood", 0))
    for x in range(3, 9):
        put(px, x, 3, c("orange", 5) if x <= 5 else c("floorwood", 5))
    put(px, 9, 3, c("floorwood", 0))
    put(px, 3, 4, c("orange", 5))
    for x in range(4, 8):
        put(px, x, 4, c("floorwood", 0))
    put(px, 8, 4, c("floorwood", 4))

    # Left loop willow binding lashing at wicker rim (x=2..5, y=16..18)
    fill_rect(draw, 2, 16, 5, 18, c("floorwood", 0))
    put(px, 3, 16, c("orange", 5))
    put(px, 4, 16, c("floorwood", 4))
    put(px, 3, 17, c("orange", 3))
    put(px, 4, 17, c("orange", 4))

    # Right tall squared loop: front upright (x=27..29, y=3..17) + squared top bar (x=22..29, y=2..4)
    # Note: x=25..26, y=5..15 remains an open window through the loop!
    for y in range(4, 18):
        put(px, 27, y, c("floorwood", 0))
        wrap = c("floorwood", 5) if y % 3 == 0 else (c("orange", 4) if y % 3 == 1 else c("floorwood", 3))
        put(px, 28, y, wrap)
        put(px, 29, y, c("floorwood", 0))

    # Right loop squared top crossbar connecting back upright (22..24) to front upright (27..29)
    for x in range(22, 29):
        put(px, x, 2, c("floorwood", 0))
    put(px, 22, 3, c("floorwood", 0))
    for x in range(23, 29):
        put(px, x, 3, c("floorwood", 5) if x <= 25 else c("orange", 4))
    put(px, 29, 3, c("floorwood", 0))
    put(px, 23, 4, c("floorwood", 3))
    for x in range(24, 28):
        put(px, x, 4, c("floorwood", 0))
    put(px, 28, 4, c("orange", 4))

    # Right loop willow binding lashing at wicker rim (x=26..29, y=16..18)
    fill_rect(draw, 26, 16, 29, 18, c("floorwood", 0))
    put(px, 27, 16, c("floorwood", 4))
    put(px, 28, 16, c("orange", 4))
    put(px, 27, 17, c("floorwood", 3))
    put(px, 28, 17, c("floorwood", 2))

    return img


def validate_sprite(sprite_id, img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-camp-rush-seat-packstool": draw_rush_seat_packstool(),
        "fa-camp-biscuit-drum": draw_biscuit_drum(),
        "fa-camp-willow-pot-carrier": draw_willow_pot_carrier(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(sprite_id, img, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()