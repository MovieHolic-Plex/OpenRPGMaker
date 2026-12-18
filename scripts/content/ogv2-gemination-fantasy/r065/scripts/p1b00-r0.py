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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


HEX_TO_RGBA = {}
ALLOWED_RGB = set()
for _ramp_name, _shades in PALETTE.items():
    for _hex in _shades:
        _rgb = hex_to_rgb(_hex)
        ALLOWED_RGB.add(_rgb)
        HEX_TO_RGBA[_hex.lower()] = (_rgb[0], _rgb[1], _rgb[2], 255)


def c(ramp, idx):
    return HEX_TO_RGBA[PALETTE[ramp][idx].lower()]


def put_px(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hline(img, x0, x1, y, rgba):
    for x in range(x0, x1 + 1):
        put_px(img, x, y, rgba)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_wedge_potion_flask():
    """
    fa-wedge-potion-flask: 32x32 px.
    A green glass flask with a deep wedge-shaped body, a cork at its high rear corner,
    and a level band of amber liquid across its sloping front.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under the wedge base
    draw.polygon([(4, 28), (23, 28), (29, 23), (27, 22)], fill=c("ink", 1))
    hline(img, 5, 23, 29, c("ink", 0))
    put_px(img, 4, 29, c("ink", 1))
    put_px(img, 24, 29, c("ink", 1))
    hline(img, 7, 21, 30, c("ink", 1))
    for dx in range(6):
        put_px(img, 23 + dx, 28 - dx, c("ink", 0))
        put_px(img, 24 + dx, 28 - dx, c("ink", 1))

    # Planar horizontal row spans of the 3D wedge block
    # High Rear Top Deck: y = 8..12
    deck_left = {8: 10, 9: 9, 10: 9, 11: 8, 12: 7}
    deck_right = {8: 27, 9: 26, 10: 26, 11: 25, 12: 24}

    # Sloping Front Ramp (y = 13..23) + Vertical Front Toe (y = 24..28)
    front_left = {
        13: 6, 14: 6, 15: 6,
        16: 5, 17: 5, 18: 5, 19: 5,
        20: 4, 21: 4, 22: 4, 23: 4,
        24: 4, 25: 4, 26: 4, 27: 4, 28: 4,
    }
    front_mid = {
        13: 24, 14: 24, 15: 24, 16: 24,
        17: 23, 18: 23, 19: 23, 20: 23,
        21: 22, 22: 22, 23: 22,
        24: 22, 25: 22, 26: 22, 27: 22, 28: 22,
    }

    # Right Side Wedge Wall outer edge (y = 8..28)
    def right_wall_outer(y):
        if y <= 23:
            return 27
        return 22 + (28 - y)

    # 2. High Rear Top Deck (flat upper shoulder plane of the wedge)
    for y in range(8, 13):
        xl = deck_left[y]
        xr = deck_right[y]
        for x in range(xl, xr + 1):
            if y == 8 or x == xl:
                put_px(img, x, y, c("green", 0))
            elif x == xr and y == 8:
                put_px(img, x, y, c("green", 0))
            elif y == 12:
                # Front-top ridge bevel separating top deck from sloping front
                if x == xr:
                    put_px(img, x, y, c("green", 2))
                elif x <= 19:
                    put_px(img, x, y, c("green", 5))
                else:
                    put_px(img, x, y, c("green", 4))
            else:
                if x >= xr - 1:
                    put_px(img, x, y, c("green", 3))
                elif x <= 17:
                    put_px(img, x, y, c("green", 5) if y == 11 else c("green", 4))
                else:
                    put_px(img, x, y, c("green", 4) if y >= 10 else c("green", 3))

    # 3. Right Wedge Side Profile Wall (shows tall 16px rear tapering to 6px front toe)
    for y in range(9, 28):
        xm = deck_right[y] if y <= 12 else front_mid[y]
        xr = right_wall_outer(y)
        for x in range(xm + 1, xr + 1):
            is_back_outline = (x == 27 and y <= 23)
            is_diag_base_outline = (y >= 23 and x == xr)
            if is_back_outline or is_diag_base_outline:
                put_px(img, x, y, c("green", 0))
            else:
                # Shaded translucent right glass wall
                if x == xm + 1 and y <= 18:
                    put_px(img, x, y, c("green", 2))
                elif (x + y) % 5 == 0 and y < 18:
                    put_px(img, x, y, c("teal", 1))
                else:
                    put_px(img, x, y, c("green", 1))

    # 4. Sloping Front Face (y = 13..23) & Vertical Front Toe (y = 24..28)
    for y in range(13, 29):
        xl = front_left[y]
        xm = front_mid[y]
        for x in range(xl, xm + 1):
            if y == 28 or x == xl:
                put_px(img, x, y, c("green", 0))
            elif x == xm:
                # Right ridge crease between front face and shaded right wedge wall
                put_px(img, x, y, c("green", 2) if y <= 22 else c("green", 1))
            elif x == xl + 1:
                # Lit left glass thickness bevel
                put_px(img, x, y, c("green", 4) if y <= 23 else c("green", 3))
            elif y == 23:
                # Front toe glass crease
                put_px(img, x, y, c("green", 4) if x <= 14 else c("green", 3))
            elif y < 23:
                # Sloping upper-front green glass plane
                t = (x - xl) / max(1, (xm - xl))
                if y <= 15 and t < 0.45:
                    put_px(img, x, y, c("green", 4))
                elif t < 0.68:
                    put_px(img, x, y, c("green", 3))
                else:
                    put_px(img, x, y, c("green", 2))
            else:
                # Thick emerald glass bottom floor (y = 24..27)
                t = (x - xl) / max(1, (xm - xl))
                if y == 27:
                    put_px(img, x, y, c("green", 1) if t > 0.5 else c("green", 2))
                elif t < 0.35:
                    put_px(img, x, y, c("green", 3))
                elif t < 0.72:
                    put_px(img, x, y, c("green", 2))
                else:
                    put_px(img, x, y, c("green", 1))

    # 5. Level horizontal band of amber liquid inside the sloping hollow chamber (y = 17..25)
    # Top internal horizontal liquid meniscus surface seen through sloping front glass (y = 17..18)
    for x in range(8, 21):
        put_px(img, x, 17, c("orange", 2) if x >= 17 else c("orange", 3))
    for x in range(7, 22):
        if x == 7 or x == 21:
            put_px(img, x, 18, c("orange", 2))
        elif x <= 14:
            put_px(img, x, 18, c("yellow", 4))
        elif x <= 18:
            put_px(img, x, 18, c("orange", 4))
        else:
            put_px(img, x, 18, c("orange", 3))

    # Crisp dead-level front meniscus line across sloping glass (y = 19)
    for x in range(7, 22):
        if x == 7 or x == 21:
            put_px(img, x, 19, c("orange", 2))
        elif x <= 12:
            put_px(img, x, 19, c("yellow", 5))
        elif x <= 17:
            put_px(img, x, 19, c("yellow", 4))
        else:
            put_px(img, x, 19, c("orange", 4))

    # Main level amber liquid band across sloping front & upper toe (y = 20..25)
    for y in range(20, 26):
        xl_in = front_left[y] + 2
        xr_in = front_mid[y] - 2
        for x in range(xl_in, xr_in + 1):
            t = (x - xl_in) / max(1, (xr_in - xl_in))
            if x == xl_in:
                put_px(img, x, y, c("orange", 2) if y >= 24 else c("orange", 3))
            elif x == xr_in:
                put_px(img, x, y, c("orange", 1))
            elif y == 23:
                # Refractive amber highlight along the front glass crease
                if t < 0.45:
                    put_px(img, x, y, c("orange", 5))
                elif t < 0.78:
                    put_px(img, x, y, c("orange", 4))
                else:
                    put_px(img, x, y, c("orange", 3))
            elif y <= 22:
                if t < 0.35:
                    put_px(img, x, y, c("orange", 4))
                elif t < 0.72:
                    put_px(img, x, y, c("orange", 3))
                else:
                    put_px(img, x, y, c("orange", 2))
            else:
                # Deeper amber base of the liquid band (y = 24..25)
                if y == 25 and t > 0.6:
                    put_px(img, x, y, c("orange", 0))
                elif t < 0.35:
                    put_px(img, x, y, c("orange", 3))
                elif t < 0.70:
                    put_px(img, x, y, c("orange", 2))
                else:
                    put_px(img, x, y, c("orange", 1))

    # Side glimpse of the level amber liquid receding through the right green glass wall
    for dx in range(1, 4):
        xs = 22 + dx
        for y_base in range(20, 25):
            ys = y_base - dx
            if ys >= 16 and xs < right_wall_outer(ys):
                put_px(img, xs, ys, c("orange", 1) if y_base <= 22 else c("yellow", 0))

    # 6. Specular diagonal glass reflection streak across front sloping glass
    glass_shine = [
        (9, 13, c("green", 5)),
        (10, 13, c("green", 5)),
        (8, 14, c("green", 5)),
        (9, 14, c("coolwhite", 5)),
        (8, 15, c("green", 5)),
        (9, 15, c("green", 4)),
        (7, 16, c("green", 5)),
        (8, 19, c("yellow", 5)),
        (7, 20, c("orange", 5)),
        (8, 20, c("yellow", 4)),
        (7, 21, c("orange", 5)),
    ]
    for gx, gy, gcol in glass_shine:
        put_px(img, gx, gy, gcol)

    # 7. Molded green glass mouth collar + cork at the high rear-left corner (x = 8..16, y = 2..11)
    # Cast shadow from collar onto the high rear glass deck
    for sx, sy in [(15, 9), (16, 9), (16, 10), (17, 10), (15, 11), (16, 11)]:
        put_px(img, sx, sy, c("green", 2))
    put_px(img, 16, 9, c("green", 1))
    put_px(img, 15, 10, c("green", 1))

    # Molded glass collar base & flared rim around mouth (x = 8..16, y = 6..11)
    hline(img, 10, 14, 11, c("green", 1))
    put_px(img, 9, 10, c("green", 2))
    hline(img, 10, 13, 10, c("green", 3))
    put_px(img, 14, 10, c("green", 2))
    put_px(img, 15, 10, c("green", 1))

    # Glass collar side outlines & front rim
    for y_col in (7, 8, 9):
        put_px(img, 8, y_col, c("green", 0))
        put_px(img, 16, y_col, c("green", 0))
    put_px(img, 9, 9, c("green", 3))
    hline(img, 10, 12, 9, c("green", 4))
    hline(img, 13, 14, 9, c("green", 3))
    put_px(img, 15, 9, c("green", 1))

    # Cork top 3/4 ellipse (y = 2..4) and cylindrical body (y = 5..7)
    hline(img, 10, 14, 2, c("cedar", 0))
    put_px(img, 9, 3, c("cedar", 0))
    hline(img, 10, 12, 3, c("cedar", 6))
    hline(img, 13, 14, 3, c("cedar", 5))
    put_px(img, 15, 3, c("cedar", 0))

    put_px(img, 9, 4, c("cedar", 0))
    hline(img, 10, 11, 4, c("cedar", 5))
    hline(img, 12, 14, 4, c("cedar", 4))
    put_px(img, 15, 4, c("cedar", 0))

    for yc in (5, 6):
        put_px(img, 9, yc, c("cedar", 0))
        put_px(img, 10, yc, c("cedar", 5))
        put_px(img, 11, yc, c("cedar", 4))
        put_px(img, 12, yc, c("cedar", 3))
        put_px(img, 13, yc, c("cedar", 2))
        put_px(img, 14, yc, c("cedar", 1))
        put_px(img, 15, yc, c("cedar", 0))
    put_px(img, 12, 6, c("cedar", 1))
    put_px(img, 11, 5, c("cedar", 3))

    # Cork base nestled inside the translucent green glass lip (y = 7..8)
    put_px(img, 9, 7, c("cedar", 0))
    put_px(img, 10, 7, c("cedar", 4))
    put_px(img, 11, 7, c("cedar", 3))
    put_px(img, 12, 7, c("cedar", 2))
    put_px(img, 13, 7, c("cedar", 2))
    put_px(img, 14, 7, c("cedar", 1))
    put_px(img, 15, 7, c("cedar", 0))

    # Front glass lip wrapping in front of the cork base at y = 8
    put_px(img, 9, 8, c("green", 4))
    put_px(img, 10, 8, c("green", 5))
    put_px(img, 11, 8, c("green", 5))
    put_px(img, 12, 8, c("green", 4))
    put_px(img, 13, 8, c("green", 3))
    put_px(img, 14, 8, c("green", 2))
    put_px(img, 15, 8, c("green", 1))

    return img


def draw_stacked_bulb_flask():
    """
    fa-stacked-bulb-flask: 32x48 px.
    Three cobalt glass bulbs taper upward from a broad flat foot to a squat cork,
    with a pale highlight following each rounded shoulder.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    cx = 15.5

    # 1. Soft opaque contact shadow under the broad flat foot
    for y in range(42, 47):
        for x in range(2, 31):
            dx = (x - 16.2) / 13.8
            dy = (y - 44.3) / 2.2
            d2 = dx * dx + dy * dy
            if d2 <= 0.68:
                put_px(img, x, y, c("ink", 0))
            elif d2 <= 1.0:
                put_px(img, x, y, c("ink", 1))

    # 2. Broad Flat Foot (28px wide elliptical 3/4 glass disk, x = 2..29, y = 38..45)
    foot_mask = set()
    for y in range(37, 46):
        for x in range(1, 31):
            dx = (x - cx) / 13.6
            in_top = (dx * dx + ((y - 40.5) / 2.6) ** 2) <= 1.0
            in_bot = (dx * dx + ((y - 42.3) / 2.6) ** 2) <= 1.0
            in_mid = abs(x - cx) <= 13.6 and (40.5 <= y <= 42.3)
            if in_top or in_bot or in_mid:
                foot_mask.add((x, y))

    for (x, y) in foot_mask:
        is_edge = any(
            (x + nx, y + ny) not in foot_mask
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put_px(img, x, y, c("blue", 0))
        else:
            dx = (x - cx) / 12.8
            on_top_plane = (dx * dx + ((y - 40.4) / 2.0) ** 2) <= 1.05
            if on_top_plane:
                if x <= 9 and 40 <= y <= 41:
                    put_px(img, x, y, c("blue", 5))
                elif x <= 14:
                    put_px(img, x, y, c("blue", 4))
                elif x <= 19:
                    put_px(img, x, y, c("blue", 3))
                elif x <= 24:
                    put_px(img, x, y, c("blue", 2))
                else:
                    put_px(img, x, y, c("blue", 1))
            else:
                # Front vertical glass rim thickness of the broad flat foot
                if x <= 10:
                    put_px(img, x, y, c("blue", 3))
                elif x <= 19:
                    put_px(img, x, y, c("blue", 2))
                else:
                    put_px(img, x, y, c("blue", 1))

    # 3. Three Tapering Cobalt Glass Bulbs (bottom-to-top painter's stacking in 3/4 view)
    # (cy, rx, ry) -> widths: 22px (x=5..26), 18px (x=7..24), 14px (x=9..22)
    bulbs = [
        (35.0, 10.6, 5.8),  # Bottom bulb
        (24.6, 8.6, 5.2),   # Middle bulb
        (15.4, 6.6, 4.4),   # Top bulb
    ]

    lx, ly, lz = -0.52, -0.62, 0.59

    for b_idx, (cy, rx, ry) in enumerate(bulbs):
        b_mask = set()
        for y in range(int(cy - ry - 2), int(cy + ry + 3)):
            for x in range(0, 32):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    b_mask.add((x, y))

        for (x, y) in b_mask:
            is_edge = any(
                (x + dx_n, y + dy_n) not in b_mask
                for dx_n, dy_n in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            nx = (x - cx) / rx
            ny = (y - cy) / ry

            if is_edge:
                # At the downward-curving bottom waist seam sitting onto the bulb/foot below,
                # use deep translucent cobalt (blue[1] left, blue[0] right) for continuous glass
                if ny > 0.58 and abs(nx) < 0.72:
                    put_px(img, x, y, c("blue", 1) if nx < 0.05 else c("blue", 0))
                else:
                    put_px(img, x, y, c("blue", 0))
                continue

            nz_sq = max(0.0, 1.0 - nx * nx - ny * ny)
            nz = math.sqrt(nz_sq)
            dot = nx * lx + ny * ly + nz * lz
            rad = math.sqrt(nx * nx + ny * ny)

            # Base cobalt glass shading
            if dot > 0.56:
                col = c("blue", 4)
            elif dot > 0.24:
                col = c("blue", 3)
            elif dot > -0.08:
                col = c("blue", 2)
            elif dot > -0.38:
                col = c("blue", 1)
            else:
                col = c("navy", 1)

            # Subtle curved glass rim-bounce reflection just inside the dark right edge
            if nx > 0.52 and 0.68 <= rad <= 0.88 and -0.25 <= ny <= 0.62:
                col = c("blue", 2) if ny > 0.25 else c("blue", 3)

            # Pale highlight following each rounded 3/4 upper shoulder contour
            sh_r = math.sqrt((nx * 0.96) ** 2 + ((ny - 0.10) * 1.06) ** 2)
            if ny <= -0.06 and -0.84 <= nx <= 0.38 and 0.46 <= sh_r <= 0.85:
                if 0.58 <= sh_r <= 0.75 and -0.68 <= nx <= 0.14 and ny <= -0.18:
                    col = c("coolwhite", 5) if nx <= -0.15 else c("coolwhite", 4)
                elif 0.50 <= sh_r <= 0.82 and -0.78 <= nx <= 0.28:
                    col = c("blue", 5)
                else:
                    col = c("blue", 4)

            put_px(img, x, y, col)

    # Refine each pale shoulder crescent so every bulb has an unbroken, unmistakable arc
    shoulder_arcs = [
        # Bottom bulb rounded shoulder
        (
            [(7, 34), (7, 33), (8, 32), (9, 31), (10, 31), (11, 30), (12, 30), (13, 30), (14, 30), (15, 30), (16, 31)],
            [(8, 33), (9, 32), (10, 31), (11, 31), (12, 30), (13, 30)],
        ),
        # Middle bulb rounded shoulder
        (
            [(9, 24), (9, 23), (10, 22), (11, 21), (12, 21), (13, 20), (14, 20), (15, 20), (16, 21)],
            [(10, 23), (11, 22), (12, 21), (13, 21)],
        ),
        # Top bulb rounded shoulder
        (
            [(10, 15), (11, 14), (11, 13), (12, 13), (13, 12), (14, 12), (15, 12)],
            [(11, 14), (12, 13), (13, 13)],
        ),
    ]
    for pale_band, bright_core in shoulder_arcs:
        for px, py in pale_band:
            put_px(img, px, py, c("blue", 5))
        for idx_p, (px, py) in enumerate(bright_core):
            put_px(img, px, py, c("coolwhite", 5) if idx_p < 2 else c("coolwhite", 4))

    # 4. Short Cobalt Neck & Flared Glass Rim Collar (y = 7..11, x = 10..21)
    put_px(img, 11, 10, c("blue", 0))
    put_px(img, 12, 10, c("blue", 4))
    put_px(img, 13, 10, c("blue", 3))
    hline(img, 14, 16, 10, c("blue", 2))
    hline(img, 17, 19, 10, c("blue", 1))
    put_px(img, 20, 10, c("blue", 0))
    hline(img, 13, 18, 11, c("blue", 1))

    for yc in (8, 9):
        put_px(img, 10, yc, c("blue", 0))
        put_px(img, 21, yc, c("blue", 0))

    # 5. Squat Cork (10px wide x 7px tall, x = 11..20, y = 2..8)
    # Clearly visible 3/4 elliptical flat top plane (y = 2..5)
    hline(img, 13, 18, 2, c("cedar", 0))
    put_px(img, 12, 3, c("cedar", 0))
    hline(img, 13, 15, 3, c("cedar", 6))
    hline(img, 16, 18, 3, c("cedar", 5))
    put_px(img, 19, 3, c("cedar", 0))

    put_px(img, 11, 4, c("cedar", 0))
    hline(img, 12, 14, 4, c("cedar", 6))
    hline(img, 15, 17, 4, c("cedar", 5))
    hline(img, 18, 19, 4, c("cedar", 4))
    put_px(img, 20, 4, c("cedar", 0))

    put_px(img, 11, 5, c("cedar", 0))
    put_px(img, 12, 5, c("cedar", 5))
    hline(img, 13, 16, 5, c("cedar", 5))
    hline(img, 17, 19, 5, c("cedar", 4))
    put_px(img, 20, 5, c("cedar", 0))

    # Squat cylindrical front face of cork (y = 6..8)
    cork_cols = [
        c("cedar", 5), c("cedar", 4), c("cedar", 4), c("cedar", 3),
        c("cedar", 3), c("cedar", 2), c("cedar", 2), c("cedar", 1),
    ]
    for yc in (6, 7):
        put_px(img, 11, yc, c("cedar", 0))
        for idx_c, x_c in enumerate(range(12, 20)):
            put_px(img, x_c, yc, cork_cols[idx_c])
        put_px(img, 20, yc, c("cedar", 0))
    # Subtle cork grain pores
    put_px(img, 14, 7, c("cedar", 2))
    put_px(img, 17, 6, c("cedar", 1))

    # Bottom of cork nested inside the front arc of the cobalt glass mouth collar (y = 8..9)
    for idx_c, x_c in enumerate(range(12, 20)):
        put_px(img, x_c, 8, cork_cols[idx_c])
    put_px(img, 11, 8, c("blue", 4))
    put_px(img, 12, 8, c("blue", 5))
    put_px(img, 19, 8, c("blue", 2))
    put_px(img, 20, 8, c("blue", 1))

    put_px(img, 11, 9, c("blue", 4))
    put_px(img, 12, 9, c("blue", 5))
    put_px(img, 13, 9, c("blue", 5))
    put_px(img, 14, 9, c("blue", 4))
    put_px(img, 15, 9, c("blue", 4))
    put_px(img, 16, 9, c("blue", 3))
    put_px(img, 17, 9, c("blue", 3))
    put_px(img, 18, 9, c("blue", 2))
    put_px(img, 19, 9, c("blue", 2))
    put_px(img, 20, 9, c("blue", 1))

    return img


def draw_apothecary_splash_screen():
    """
    fa-apothecary-splash-screen: 48x32 px.
    Three amber glass panels stand in a shallow zigzag on copper feet,
    with the middle panel rising above the sides and green splashes across its lower face.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # Shallow zigzag front-to-back offset dz[x] across x = 4..43:
    # Left panel (4..15): forward-left to recessed valley hinge (dz: 4 -> 0)
    # Middle panel (16..31): recessed valley hinge to projecting front ridge (dz: 0 -> 4)
    # Right panel (32..43): projecting front ridge back to rear-right (dz: 4 -> 0)
    dz = {}
    left_dz = [4, 4, 3, 3, 3, 2, 2, 1, 1, 1, 0, 0]
    mid_dz = [0, 0, 0, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 4, 4, 4]
    right_dz = [4, 4, 3, 3, 3, 2, 2, 1, 1, 1, 0, 0]

    for i, x in enumerate(range(4, 16)):
        dz[x] = left_dz[i]
    for i, x in enumerate(range(16, 32)):
        dz[x] = mid_dz[i]
    for i, x in enumerate(range(32, 44)):
        dz[x] = right_dz[i]

    feet_centers = [(6, 3), (16, 0), (31, 4), (41, 0)]

    # 1. Soft opaque contact shadows under the 4 copper feet + subtle floor trace
    for xc, zf in feet_centers:
        yb = 24 + zf
        hline(img, xc - 3, xc + 3, yb, c("ink", 0))
        put_px(img, xc - 4, yb, c("ink", 1))
        put_px(img, xc + 4, yb, c("ink", 1))
        hline(img, xc - 2, xc + 2, yb + 1, c("ink", 0))
        put_px(img, xc - 3, yb + 1, c("ink", 1))
        put_px(img, xc + 3, yb + 1, c("ink", 1))

    # 2. Three Thick Cast-Amber Glass Panels (5px-deep 3/4 top horizontal slabs + upright front faces)
    panel_bounds = {}
    for x in range(4, 44):
        z = dz[x]
        if x <= 15:
            p_id = 0
            y_rear = 6 + z
        elif x <= 31:
            p_id = 1  # Middle panel rises 4px above both side panels
            y_rear = 2 + z
        else:
            p_id = 2
            y_rear = 6 + z

        y_front_top = y_rear + 4
        y_bot = 21 + z
        panel_bounds[x] = (p_id, y_rear, y_front_top, y_bot)

        for y in range(y_rear, y_bot + 1):
            if y == y_rear or y == y_bot:
                put_px(img, x, y, c("orange", 0))
            elif y < y_front_top:
                # 3/4 horizontal top slab surface of the thick amber glass panel
                dy_top = y - y_rear
                if p_id == 1:
                    if dy_top == 1:
                        put_px(img, x, y, c("yellow", 4))
                    elif dy_top == 2:
                        put_px(img, x, y, c("orange", 4))
                    else:
                        put_px(img, x, y, c("yellow", 5) if x <= 26 else c("yellow", 4))
                elif p_id == 0:
                    if dy_top == 1:
                        put_px(img, x, y, c("orange", 4))
                    elif dy_top == 2:
                        put_px(img, x, y, c("orange", 3))
                    else:
                        put_px(img, x, y, c("yellow", 4))
                else:
                    if dy_top == 1:
                        put_px(img, x, y, c("orange", 3))
                    elif dy_top == 2:
                        put_px(img, x, y, c("orange", 2))
                    else:
                        put_px(img, x, y, c("orange", 4))
            elif y == y_front_top:
                # Crisp front-top glass bevel crease
                if p_id == 1:
                    put_px(img, x, y, c("yellow", 5) if x <= 28 else c("yellow", 4))
                elif p_id == 0:
                    put_px(img, x, y, c("orange", 5) if x <= 12 else c("orange", 4))
                else:
                    put_px(img, x, y, c("yellow", 4) if x <= 37 else c("orange", 4))
            else:
                # Upright translucent amber glass front face
                vf = (y - (y_front_top + 1)) / max(1, (y_bot - 1) - (y_front_top + 1))
                if p_id == 1:
                    # Brightest golden-amber centerpiece facing top-left light
                    tx = (x - 16) / 15.0
                    if y == y_bot - 1:
                        put_px(img, x, y, c("orange", 2))
                    elif vf < 0.32:
                        put_px(img, x, y, c("yellow", 4) if tx < 0.55 else c("orange", 4))
                    elif vf < 0.72:
                        put_px(img, x, y, c("orange", 4) if tx < 0.65 else c("orange", 3))
                    else:
                        put_px(img, x, y, c("orange", 3) if tx < 0.55 else c("orange", 2))
                elif p_id == 0:
                    # Left panel angled gently away from top-left light
                    if y == y_bot - 1:
                        put_px(img, x, y, c("orange", 1))
                    elif vf < 0.36:
                        put_px(img, x, y, c("orange", 4))
                    elif vf < 0.76:
                        put_px(img, x, y, c("orange", 3))
                    else:
                        put_px(img, x, y, c("orange", 2))
                else:
                    # Right panel angled right on the shaded side
                    if y == y_bot - 1:
                        put_px(img, x, y, c("orange", 1))
                    elif vf < 0.32:
                        put_px(img, x, y, c("orange", 3))
                    elif vf < 0.74:
                        put_px(img, x, y, c("orange", 2))
                    else:
                        put_px(img, x, y, c("orange", 1))

    # Outer side outlines, 3D slab step-thicknesses, and zigzag hinge creases
    for y in range(10, 26):
        put_px(img, 4, y, c("orange", 0))
    for y in range(11, 24):
        put_px(img, 5, y, c("yellow", 4) if y <= 16 else c("orange", 4))

    # Far-right shaded 3D glass slab end wall (x = 43..44)
    for y in range(6, 22):
        put_px(img, 43, y, c("orange", 0) if y in (6, 21) else c("orange", 1))
        put_px(img, 44, y, c("orange", 0))

    # Hinge 1 (recessed valley at x = 15..16, where middle panel rises 4px above left panel)
    for y in range(2, 22):
        put_px(img, 16, y, c("orange", 0))
    for y in range(7, 21):
        put_px(img, 15, y, c("orange", 1))
    for y in range(3, 20):
        put_px(img, 17, y, c("yellow", 5) if y <= 10 else c("yellow", 4))

    # Hinge 2 (projecting front ridge at x = 31..32, where middle panel rises 4px above right panel)
    for y in range(6, 11):
        put_px(img, 32, y, c("orange", 0) if y in (6, 10) else c("orange", 1))
        put_px(img, 33, y, c("orange", 0))
    for y in range(10, 26):
        put_px(img, 31, y, c("yellow", 4) if y <= 16 else c("orange", 4))
        put_px(img, 32, y, c("orange", 0))

    # Diagonal specular glass reflection streaks across the three amber glass panels
    amber_sheens = [
        # Left panel sheen
        (7, 16, c("orange", 5)), (8, 15, c("yellow", 4)), (9, 14, c("orange", 5)),
        (8, 16, c("orange", 4)), (9, 15, c("yellow", 4)), (10, 14, c("orange", 4)),
        # Middle panel upper-glass double sheen
        (19, 12, c("yellow", 5)), (20, 11, c("yellow", 5)), (21, 10, c("yellow", 5)), (22, 9, c("yellow", 5)),
        (20, 12, c("yellow", 4)), (21, 11, c("yellow", 5)), (22, 10, c("yellow", 4)), (23, 9, c("yellow", 4)),
        (24, 12, c("yellow", 4)), (25, 11, c("yellow", 4)), (26, 10, c("yellow", 5)),
        # Right panel sheen
        (35, 17, c("orange", 4)), (36, 16, c("yellow", 3)), (37, 15, c("orange", 4)), (38, 14, c("yellow", 3)),
    ]
    for sx, sy, scol in amber_sheens:
        put_px(img, sx, sy, scol)

    # 3. Vivid Alchemical Green Splashes across the lower face (centered on middle panel + side splatter)
    splash_pixels = set()

    # Main splash burst 1 on lower-left/center of middle panel (x = 18..24, y = 13..21)
    blob1_rows = {
        13: [21],
        14: [19, 21, 22],
        15: [19, 20, 21, 22, 23],
        16: [18, 19, 20, 21, 22, 23, 24],
        17: [18, 19, 20, 21, 22, 23, 24],
        18: [18, 19, 20, 21, 22, 23],
        19: [19, 20, 21, 22, 23],
        20: [20, 21, 22],
        21: [20, 21],
    }
    # Main splash burst 2 on lower-right of middle panel (x = 24..30, y = 15..23)
    blob2_rows = {
        15: [27],
        16: [26, 27, 28],
        17: [25, 26, 27, 28, 29],
        18: [24, 25, 26, 27, 28, 29, 30],
        19: [25, 26, 27, 28, 29, 30],
        20: [25, 26, 27, 28, 29, 30],
        21: [26, 27, 28, 29],
        22: [27, 28, 29],
        23: [28, 29],
    }
    # Satellite droplets higher on middle panel + splashing onto lower inner side panels
    extra_splashes = [
        # Upper-middle droplet on middle panel
        (24, 13), (25, 13), (24, 14), (25, 14),
        # Lower-right splatter on left panel (x = 11..14, y = 16..19)
        (12, 16), (13, 16),
        (11, 17), (12, 17), (13, 17), (14, 17),
        (11, 18), (12, 18), (13, 18), (14, 18),
        (12, 19), (13, 19),
        # Lower-left splatter on right panel (x = 33..36, y = 18..21)
        (34, 18), (35, 18),
        (33, 19), (34, 19), (35, 19), (36, 19),
        (33, 20), (34, 20), (35, 20), (36, 20),
        (34, 21), (35, 21),
    ]

    for ry, xs in blob1_rows.items():
        for rx in xs:
            splash_pixels.add((rx, ry))
    for ry, xs in blob2_rows.items():
        for rx in xs:
            splash_pixels.add((rx, ry))
    for rx, ry in extra_splashes:
        splash_pixels.add((rx, ry))

    # Keep splashes strictly within the front face bounds of the panels
    valid_splash = set()
    for (sx, sy) in splash_pixels:
        if sx in panel_bounds:
            _, _, y_ft, y_bt = panel_bounds[sx]
            if y_ft + 1 <= sy <= y_bt:
                valid_splash.add((sx, sy))

    for (sx, sy) in valid_splash:
        is_splash_edge = any(
            (sx + dx_n, sy + dy_n) not in valid_splash
            for dx_n, dy_n in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_splash_edge:
            # Outline green splash material with green[0]
            put_px(img, sx, sy, c("green", 0))
        else:
            up_in = (sx, sy - 2) in valid_splash
            left_in = (sx - 2, sy) in valid_splash
            down_near_edge = (sx, sy + 2) not in valid_splash
            right_near_edge = (sx + 2, sy) not in valid_splash
            if not up_in and not left_in:
                put_px(img, sx, sy, c("green", 5))
            elif not up_in or not left_in:
                put_px(img, sx, sy, c("green", 4))
            elif down_near_edge and right_near_edge:
                put_px(img, sx, sy, c("green", 2))
            else:
                put_px(img, sx, sy, c("green", 3))

    # Crisp wet specular highlights on top-left lobes of the green splashes
    for hx, hy, hcol in [
        (19, 16, c("foliage", 6)),
        (20, 16, c("green", 5)),
        (26, 17, c("foliage", 6)),
        (27, 17, c("green", 5)),
        (12, 17, c("green", 5)),
        (34, 19, c("green", 4)),
    ]:
        if (hx, hy) in valid_splash:
            put_px(img, hx, hy, hcol)

    # 4. Two small copper hinge clasps at upper-mid hinge joints (x = 15..16 and x = 31..32)
    for xh, zh in [(15, 0), (31, 4)]:
        yh = 11 + zh
        hline(img, xh - 1, xh + 2, yh, c("brick", 0))
        put_px(img, xh - 1, yh + 1, c("brick", 0))
        put_px(img, xh, yh + 1, c("brick", 6))
        put_px(img, xh + 1, yh + 1, c("brick", 4))
        put_px(img, xh + 2, yh + 1, c("brick", 0))
        hline(img, xh - 1, xh + 2, yh + 2, c("brick", 0))

    # 5. Four Sculpted 3/4 Copper Feet standing at the zigzag vertices (leaving clear gaps beneath panels)
    for xc, zf in feet_centers:
        ygb = 21 + zf
        # Rounded copper clamp arch onto lower glass face (y = ygb - 2 .. ygb)
        hline(img, xc - 1, xc + 1, ygb - 2, c("brick", 0))

        row_m1 = [c("brick", 0), c("brick", 5), c("brick", 6), c("brick", 4), c("brick", 0)]
        for i, col_px in enumerate(row_m1):
            put_px(img, xc - 2 + i, ygb - 1, col_px)

        row_0 = [c("brick", 0), c("brick", 4), c("brick", 5), c("brick", 2), c("brick", 0)]
        for i, col_px in enumerate(row_0):
            put_px(img, xc - 2 + i, ygb, col_px)

        # Splayed 3/4 horizontal top surface of the copper footpad (7px wide: xc-3 .. xc+3)
        row_p1 = [
            c("brick", 0), c("brick", 5), c("brick", 6),
            c("aka", 7), c("brick", 5), c("brick", 3), c("brick", 0),
        ]
        for i, col_px in enumerate(row_p1):
            put_px(img, xc - 3 + i, ygb + 1, col_px)

        # Front vertical copper shoe rim (y = ygb + 2)
        row_p2 = [
            c("brick", 0), c("brick", 4), c("brick", 5),
            c("brick", 4), c("brick", 3), c("brick", 1), c("brick", 0),
        ]
        for i, col_px in enumerate(row_p2):
            put_px(img, xc - 3 + i, ygb + 2, col_px)

        # Grounded copper sole outline (y = ygb + 3)
        hline(img, xc - 2, xc + 2, ygb + 3, c("brick", 0))

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wedge-potion-flask", (32, 32), draw_wedge_potion_flask()),
        ("fa-stacked-bulb-flask", (32, 48), draw_stacked_bulb_flask()),
        ("fa-apothecary-splash-screen", (48, 32), draw_apothecary_splash_screen()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()