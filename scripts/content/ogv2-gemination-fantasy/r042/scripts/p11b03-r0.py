import math
import os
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols}


def col(ramp, idx):
    return RAMPS[ramp][idx]


def put_px(px, w, h, x, y, rgba):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = rgba


def hline(px, w, h, x0, x1, y, rgba):
    for x in range(x0, x1 + 1):
        put_px(px, w, h, x, y, rgba)


def vline(px, w, h, x, y0, y1, rgba):
    for y in range(y0, y1 + 1):
        put_px(px, w, h, x, y, rgba)


def draw_saffron_cloth_fan():
    """32x16: Neat stack of folded saffron-yellow and orange striped cloth on a low wooden table,
    top piece cinched by narrow indigo binding and spread rightwards in a fan of 5 blunt pleats."""
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    # 1. Ground contact shadow under low wooden table
    hline(px, w, h, 3, 28, 14, col("pavement", 1))
    hline(px, w, h, 5, 26, 14, col("pavement", 0))
    hline(px, w, h, 2, 29, 15, col("pavement", 1))
    hline(px, w, h, 4, 27, 15, col("pavement", 0))

    # 2. Low wooden table (3/4 top-down perspective)
    # Recessed back legs
    for bx, shade in ((7, 2), (24, 1)):
        put_px(px, w, h, bx - 1, 13, col("wood", 0))
        put_px(px, w, h, bx, 13, col("wood", shade))
        put_px(px, w, h, bx + 1, 13, col("wood", 0))

    # Sturdy short front legs (left x=2..5, right x=26..29)
    for lx, s_hi, s_lo in ((2, 4, 2), (26, 3, 1)):
        for ly in (13, 14):
            put_px(px, w, h, lx, ly, col("wood", 0))
            put_px(px, w, h, lx + 1, ly, col("wood", s_hi if ly == 13 else s_hi - 1))
            put_px(px, w, h, lx + 2, ly, col("wood", s_lo))
            put_px(px, w, h, lx + 3, ly, col("wood", 0))
        hline(px, w, h, lx, lx + 3, 15, col("wood", 0))

    # Tabletop 3/4 surface (y=5..10) + front apron (y=11..12)
    hline(px, w, h, 3, 28, 5, col("wood", 0))
    put_px(px, w, h, 2, 6, col("wood", 0))
    put_px(px, w, h, 29, 6, col("wood", 0))
    for y in range(7, 13):
        put_px(px, w, h, 1, y, col("wood", 0))
        put_px(px, w, h, 30, y, col("wood", 0))

    for x in range(3, 29):
        put_px(px, w, h, x, 6, col("wood", 5 if x < 14 else 4))
    for y in (7, 9):
        for x in range(2, 30):
            put_px(px, w, h, x, y, col("wood", 4 if x < 16 else 3))
    # Subtle horizontal wood plank groove at y=8
    for x in range(2, 30):
        put_px(px, w, h, x, 8, col("wood", 3 if x in (5, 19) else 2))
    # Front bevel edge of tabletop surface at y=10
    for x in range(2, 30):
        if x < 12:
            put_px(px, w, h, x, 10, col("wood", 5))
        elif x < 23:
            put_px(px, w, h, x, 10, col("wood", 4))
        else:
            put_px(px, w, h, x, 10, col("wood", 3))
    # Contact shadow of cloth resting on wood tabletop
    hline(px, w, h, 5, 17, 10, col("wood", 2))
    hline(px, w, h, 24, 27, 9, col("wood", 2))

    # Tabletop front thickness / apron (y=11..12)
    for x in range(2, 30):
        if x < 11:
            put_px(px, w, h, x, 11, col("wood", 3))
        elif x < 22:
            put_px(px, w, h, x, 11, col("wood", 2))
        else:
            put_px(px, w, h, x, 11, col("wood", 1))
    hline(px, w, h, 1, 30, 12, col("wood", 0))

    # 3. Neat folded stack of saffron-yellow, orange, and cream striped cloth (left side x=4..15)
    hline(px, w, h, 5, 12, 0, col("orange", 0))
    vline(px, w, h, 4, 1, 9, col("orange", 0))
    hline(px, w, h, 4, 15, 9, col("orange", 0))
    vline(px, w, h, 15, 6, 8, col("orange", 0))

    # Top plane of folded stack (x=5..12, y=1..3): bold 2px saffron-orange, saffron-yellow, cream stripes
    top_stripes = {
        5: ("orange", 5, 4),
        6: ("orange", 5, 4),
        7: ("yellow", 5, 4),
        8: ("yellow", 5, 4),
        9: ("cream", 6, 5),
        10: ("orange", 5, 4),
        11: ("orange", 4, 3),
        12: ("yellow", 5, 4),
    }
    for x, (r_name, hi, mid) in top_stripes.items():
        put_px(px, w, h, x, 1, col(r_name, hi))
        put_px(px, w, h, x, 2, col(r_name, mid))
        put_px(px, w, h, x, 3, col(r_name, mid))

    # Front folded face of stack (y=4..8): 3 distinct folded layers separated by dark fold creases
    # Layer 1 front fold (y=4)
    layer1_front = {
        5: ("orange", 3),
        6: ("orange", 3),
        7: ("yellow", 3),
        8: ("yellow", 3),
        9: ("cream", 4),
        10: ("orange", 3),
        11: ("orange", 2),
        12: ("yellow", 3),
    }
    for x, (rn, si) in layer1_front.items():
        put_px(px, w, h, x, 4, col(rn, si))

    # Crease 1 (y=5)
    put_px(px, w, h, 5, 5, col("orange", 2))
    hline(px, w, h, 6, 12, 5, col("orange", 1))

    # Layer 2 folded cloth (y=6, extending under fan waist to x=14)
    layer2_front = {
        5: ("yellow", 4),
        6: ("yellow", 4),
        7: ("cream", 5),
        8: ("orange", 4),
        9: ("orange", 3),
        10: ("yellow", 4),
        11: ("yellow", 3),
        12: ("orange", 3),
        13: ("orange", 2),
        14: ("yellow", 2),
    }
    for x, (rn, si) in layer2_front.items():
        put_px(px, w, h, x, 6, col(rn, si))

    # Crease 2 (y=7)
    put_px(px, w, h, 5, 7, col("yellow", 2))
    hline(px, w, h, 6, 14, 7, col("orange", 1))

    # Layer 3 bottom folded cloth (y=8, x=5..14)
    layer3_front = {
        5: ("orange", 3),
        6: ("orange", 3),
        7: ("yellow", 3),
        8: ("yellow", 3),
        9: ("cream", 4),
        10: ("orange", 3),
        11: ("orange", 2),
        12: ("yellow", 2),
        13: ("yellow", 2),
        14: ("orange", 2),
    }
    for x, (rn, si) in layer3_front.items():
        put_px(px, w, h, x, 8, col(rn, si))

    # 4. Narrow indigo binding band cinching the top cloth piece at x=13..14, y=0..6
    hline(px, w, h, 13, 14, 0, col("navy", 0))
    put_px(px, w, h, 13, 1, col("navy", 4))
    put_px(px, w, h, 14, 1, col("navy", 3))
    put_px(px, w, h, 13, 2, col("navy", 4))
    put_px(px, w, h, 14, 2, col("navy", 3))
    put_px(px, w, h, 13, 3, col("navy", 3))
    put_px(px, w, h, 14, 3, col("navy", 2))
    put_px(px, w, h, 13, 4, col("navy", 2))
    put_px(px, w, h, 14, 4, col("navy", 1))
    put_px(px, w, h, 13, 5, col("navy", 1))
    put_px(px, w, h, 14, 5, col("navy", 0))
    hline(px, w, h, 13, 14, 6, col("navy", 0))

    # 5. Top piece spread into a fan of 5 blunt pleats (x=15..27, y=0..10)
    def fan_shade(x, ridge):
        if x <= 16:
            return col("orange", 4 if ridge else 2)
        if x <= 19:
            return col("yellow", (5 if x < 19 else 4) if ridge else 2)
        if x <= 21:
            return col("cream", 6 if ridge else 3)
        if x <= 24:
            return col("orange", 4 if ridge else 2)
        return col("yellow", 5 if ridge else 3)

    # Top outline flaring upward from binding (x=15..17 at y=1, x=18..23 at y=0)
    hline(px, w, h, 15, 17, 1, col("orange", 0))
    hline(px, w, h, 18, 23, 0, col("orange", 0))

    # Pleat 1 (angles up-right, blunt tip at x=24, y=1..2)
    for x in range(18, 24):
        put_px(px, w, h, x, 1, fan_shade(x, True))
    put_px(px, w, h, 24, 1, col("orange", 0))
    for x in range(15, 24):
        put_px(px, w, h, x, 2, fan_shade(x, x < 18))
    put_px(px, w, h, 24, 2, col("orange", 0))
    put_px(px, w, h, 25, 2, col("orange", 0))

    # Pleat 2 (upper-mid, blunt tip at x=26, y=3..4)
    for x in range(15, 26):
        put_px(px, w, h, x, 3, fan_shade(x, True))
    put_px(px, w, h, 26, 3, col("orange", 0))
    for x in range(15, 26):
        put_px(px, w, h, x, 4, fan_shade(x, x == 15))
    put_px(px, w, h, 26, 4, col("orange", 0))
    put_px(px, w, h, 27, 4, col("orange", 0))

    # Pleat 3 (longest center pleat, blunt tip at x=27, y=5..6)
    for x in range(15, 27):
        put_px(px, w, h, x, 5, fan_shade(x, True))
    put_px(px, w, h, 27, 5, col("orange", 0))
    for x in range(15, 27):
        put_px(px, w, h, x, 6, fan_shade(x, False))
    put_px(px, w, h, 27, 6, col("orange", 0))

    # Pleat 4 (lower-mid, blunt tip at x=26, y=7..8)
    put_px(px, w, h, 15, 7, col("orange", 3))
    for x in range(16, 26):
        put_px(px, w, h, x, 7, fan_shade(x, True))
    put_px(px, w, h, 26, 7, col("orange", 0))
    put_px(px, w, h, 15, 8, col("orange", 1))
    for x in range(16, 26):
        put_px(px, w, h, x, 8, fan_shade(x, False))
    put_px(px, w, h, 26, 8, col("orange", 0))

    # Pleat 5 (front-most pleat flaring down-right, blunt tip at x=24, y=9..10)
    hline(px, w, h, 16, 17, 9, col("orange", 0))
    for x in range(18, 24):
        put_px(px, w, h, x, 9, fan_shade(x, True))
    put_px(px, w, h, 24, 9, col("orange", 0))
    put_px(px, w, h, 25, 9, col("orange", 0))
    hline(px, w, h, 18, 23, 10, col("orange", 0))

    # Ensure ImageDraw reference is cleanly exercised without anti-aliasing
    draw.point((13, 0), fill=col("navy", 0))
    return img


def draw_cucumber_tub():
    """32x32: Wooden half-barrel tub with metal hoops filled with many straight-ish upright
    green cucumbers with visible bumpy skin dots and a few small yellow flowers on top."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Ground contact shadow under barrel base
    for y in range(27, 31):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.8
            dy = (y - 28.6) / 2.2
            d2 = dx * dx + dy * dy
            if d2 <= 0.72:
                put_px(px, w, h, x, y, col("pavement", 0))
            elif d2 <= 1.0:
                put_px(px, w, h, x, y, col("pavement", 1))

    # 2. Back half of wooden half-barrel rim + dark interior cavity (y=9..16)
    cx, cy_rim = 15.5, 13.5
    rx_out, ry_out = 12.5, 4.2
    rx_in, ry_in = 10.6, 2.7

    for y in range(9, 18):
        for x in range(3, 29):
            dx_o = (x - cx) / rx_out
            dy_o = (y - cy_rim) / ry_out
            d_out = dx_o * dx_o + dy_o * dy_o
            dx_i = (x - cx) / rx_in
            dy_i = (y - (cy_rim + 0.2)) / ry_in
            d_in = dx_i * dx_i + dy_i * dy_i

            if d_in <= 1.0:
                put_px(px, w, h, x, y, col("darkwood", 0 if y > 13 else 1))
            elif d_out <= 1.0 and y <= 14:
                if d_out >= 0.80 or y == 9:
                    put_px(px, w, h, x, y, col("wood", 0))
                else:
                    if x < 14:
                        put_px(px, w, h, x, y, col("cedar", 5))
                    elif x < 21:
                        put_px(px, w, h, x, y, col("cedar", 4))
                    else:
                        put_px(px, w, h, x, y, col("wood", 4))

    # 3. Many straight-ish green cucumbers standing upright inside the tub
    def draw_upright_cucumber(x_top, y_top, y_bot, lean, tone, bumps):
        """Draws a plump 5px-wide straight cylindrical cucumber (max 1px gentle lean)."""
        height = max(1, y_bot - y_top)
        for y in range(y_top, y_bot + 1):
            t = (y - y_top) / height
            x0 = int(round(x_top + lean * t))
            if y == y_top:
                hline(px, w, h, x0 + 1, x0 + 3, y, col("foliage", 0))
            elif y == y_top + 1:
                put_px(px, w, h, x0, y, col("foliage", 0))
                put_px(px, w, h, x0 + 1, y, col("foliage", 6) if tone == 0 else col("green", 5))
                put_px(px, w, h, x0 + 2, y, col("foliage", 5) if tone == 0 else col("green", 4))
                put_px(px, w, h, x0 + 3, y, col("foliage", 3) if tone == 0 else col("green", 2))
                put_px(px, w, h, x0 + 4, y, col("foliage", 0))
            else:
                deep = y >= y_bot - 1
                if tone == 0:
                    c_hi = col("foliage", 4 if deep else 5)
                    c_mid = col("foliage", 3 if deep else 4)
                    c_sh = col("foliage", 1 if deep else 2)
                else:
                    c_hi = col("green", 3 if deep else 4)
                    c_mid = col("green", 2 if deep else 3)
                    c_sh = col("green", 1)
                put_px(px, w, h, x0, y, col("foliage", 0))
                put_px(px, w, h, x0 + 1, y, c_hi)
                put_px(px, w, h, x0 + 2, y, c_mid)
                put_px(px, w, h, x0 + 3, y, c_sh)
                put_px(px, w, h, x0 + 4, y, col("foliage", 0))

        # Add visible bumpy cucumber skin prickle dots (light warts + dark pores)
        for dy, dx_off, is_bright in bumps:
            by = y_top + dy
            if y_top + 2 <= by <= y_bot - 1:
                t = (by - y_top) / height
                bx = int(round(x_top + lean * t)) + dx_off
                if is_bright:
                    b_col = col("foliage", 6) if tone == 0 else col("green", 5)
                else:
                    b_col = col("foliage", 1) if tone == 0 else col("green", 1)
                put_px(px, w, h, bx, by, b_col)

    # Back row (4 tall upright cucumbers)
    draw_upright_cucumber(
        7, 4, 15, 0.8, 1,
        [(3, 2, True), (5, 1, False), (7, 2, True), (9, 3, False)],
    )
    draw_upright_cucumber(
        11, 2, 15, 0.0, 0,
        [(3, 2, True), (5, 3, False), (6, 1, True), (8, 2, False), (10, 2, True)],
    )
    draw_upright_cucumber(
        16, 3, 15, 0.0, 1,
        [(3, 2, True), (5, 1, False), (7, 3, False), (8, 2, True)],
    )
    draw_upright_cucumber(
        21, 4, 15, -0.8, 0,
        [(3, 2, True), (5, 3, False), (7, 1, True), (9, 2, False)],
    )

    # Middle row (3 upright cucumbers framing left, center, and right)
    draw_upright_cucumber(
        5, 6, 16, 0.6, 0,
        [(2, 2, True), (4, 1, False), (6, 2, True), (8, 3, False)],
    )
    draw_upright_cucumber(
        14, 5, 16, 0.0, 0,
        [(2, 2, True), (4, 3, False), (6, 1, True), (8, 2, False)],
    )
    draw_upright_cucumber(
        22, 6, 16, -0.6, 1,
        [(2, 2, True), (4, 3, False), (6, 2, True), (8, 1, False)],
    )

    # Front row (3 upright cucumbers standing right behind the front wooden rim)
    draw_upright_cucumber(
        8, 8, 17, 0.3, 0,
        [(3, 2, True), (5, 1, False), (6, 3, True)],
    )
    draw_upright_cucumber(
        12, 9, 17, 0.0, 1,
        [(2, 2, True), (4, 1, False), (5, 2, True)],
    )
    draw_upright_cucumber(
        18, 7, 17, -0.3, 0,
        [(2, 2, True), (4, 3, False), (6, 1, True), (7, 2, False)],
    )

    # 4. Small yellow cucumber flowers on top of 3 cucumbers
    def draw_blossom(fx, fy):
        petals = [
            (fx, fy - 1, col("yellow", 5)),
            (fx - 1, fy, col("yellow", 5)),
            (fx + 1, fy, col("yellow", 4)),
            (fx, fy + 1, col("yellow", 3)),
            (fx, fy, col("orange", 3)),
        ]
        # Outline only pixels adjacent to transparent canvas with yellow[0]
        for px_x, px_y, _ in petals:
            for nx, ny in ((px_x - 1, px_y), (px_x + 1, px_y), (px_x, px_y - 1), (px_x, px_y + 1)):
                if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] == 0:
                    put_px(px, w, h, nx, ny, col("yellow", 0))
        for px_x, px_y, p_col in petals:
            put_px(px, w, h, px_x, px_y, p_col)

    draw_blossom(13, 2)
    draw_blossom(23, 4)
    draw_blossom(10, 8)

    # 5. Front wooden half-barrel body, staves, metal hoops, and front rim (y=13..29)
    for y in range(14, 30):
        t_v = min(1.0, max(0.0, (y - 14.0) / 14.0))
        half_w = 12.5 - 2.1 * t_v
        x_left = int(round(cx - half_w))
        x_right = int(round(cx + half_w))

        for x in range(x_left, x_right + 1):
            dx_norm = (x - cx) / max(1.0, half_w)
            curve = math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))
            y_rim_front = int(round(14.2 + 3.1 * curve))
            y_bot_curve = int(round(26.0 + 2.5 * curve))

            if y < y_rim_front - 1 or y > y_bot_curve:
                continue

            # Outer silhouette outline of wooden barrel
            if x == x_left or x == x_right or y == y_bot_curve:
                put_px(px, w, h, x, y, col("wood", 0))
                continue

            # Front rim top edge (2px thick wooden lip occluding cucumber bases)
            if y == y_rim_front - 1:
                put_px(px, w, h, x, y, col("wood", 0))
                continue
            if y == y_rim_front:
                if dx_norm < -0.25:
                    put_px(px, w, h, x, y, col("cedar", 5))
                elif dx_norm < 0.35:
                    put_px(px, w, h, x, y, col("cedar", 4))
                else:
                    put_px(px, w, h, x, y, col("wood", 4))
                continue
            if y == y_rim_front + 1:
                put_px(px, w, h, x, y, col("wood", 2 if dx_norm < 0.1 else 1))
                continue

            # Stave index and vertical stave seams
            stave_pos = (dx_norm + 1.0) * 3.0  # 0..6 across barrel front
            stave_idx = int(stave_pos)
            frac = stave_pos - stave_idx
            is_seam = (0 < stave_idx < 6) and (frac < 0.13)

            if is_seam:
                put_px(px, w, h, x, y, col("wood", 1 if dx_norm < 0.15 else 0))
            else:
                # Cylindrical top-left to bottom-right barrel shading across staves
                if stave_idx == 0:
                    c_stave = col("wood", 4 if y < 22 else 3)
                elif stave_idx == 1:
                    c_stave = col("cedar", 5 if (y < 21 or frac < 0.35) else 4)
                elif stave_idx == 2:
                    c_stave = col("cedar", 4) if y < 22 else col("wood", 5)
                elif stave_idx == 3:
                    c_stave = col("wood", 5 if frac < 0.3 else 4)
                elif stave_idx == 4:
                    c_stave = col("wood", 3 if y < 22 else 2)
                else:
                    c_stave = col("wood", 2 if y < 21 else 1)
                put_px(px, w, h, x, y, c_stave)

    # 6. Two curved steel barrel hoops with rivets
    for hoop_base_y in (17.8, 22.8):
        for x in range(4, 28):
            t_v = min(1.0, max(0.0, (hoop_base_y + 1.5 - 14.0) / 14.0))
            half_w = 12.5 - 2.1 * t_v
            x_left = int(round(cx - half_w))
            x_right = int(round(cx + half_w))
            if x < x_left or x > x_right:
                continue

            dx_norm = (x - cx) / max(1.0, half_w)
            curve = math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))
            hy = int(round(hoop_base_y + 2.3 * curve))
            y_bot_curve = int(round(26.0 + 2.5 * curve))
            if hy + 1 >= y_bot_curve:
                continue

            if x == x_left or x == x_right:
                put_px(px, w, h, x, hy, col("steel", 0))
                put_px(px, w, h, x, hy + 1, col("steel", 0))
            else:
                if dx_norm < -0.35:
                    top_s, bot_s = 5, 2
                elif dx_norm < 0.10:
                    top_s, bot_s = 5, 2
                elif dx_norm < 0.50:
                    top_s, bot_s = 3, 1
                else:
                    top_s, bot_s = 2, 0
                put_px(px, w, h, x, hy, col("steel", top_s))
                put_px(px, w, h, x, hy + 1, col("steel", bot_s))
                if x in (10, 20):
                    put_px(px, w, h, x, hy, col("steel", 6 if x == 10 else 4))

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})"
                    )
    if opaque == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-saffron-cloth-fan", (32, 16), draw_saffron_cloth_fan()),
        ("fa-market-crooked-cucumber-tub", (32, 32), draw_cucumber_tub()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()