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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, y, x0, x1, color):
    if 0 <= y < img.height:
        lo = max(0, min(x0, x1))
        hi = min(img.width - 1, max(x0, x1))
        for x in range(lo, hi + 1):
            img.putpixel((x, y), color)


def vspan(img, x, y0, y1, color):
    if 0 <= x < img.width:
        lo = max(0, min(y0, y1))
        hi = min(img.height - 1, max(y0, y1))
        for y in range(lo, hi + 1):
            img.putpixel((x, y), color)


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: off-palette RGB {(r, g, b)} at ({x}, {y})")


# ---------------------------------------------------------------------------
# Sprite 1: fa-dwarven-hex-lunch-carousel (32x48)
# ---------------------------------------------------------------------------
def draw_lunch_pail(img, x0, y0, shaded=False):
    """Draw a squat 6x6 round copper/tin lunch pail with a fitted tin lid sitting upright."""
    st = PAL["steel"]
    cu_o = PAL["orange"]
    cu_f = PAL["floorwood"]

    # Fitted round tin lid with top handle loop (rows y0..y0+2)
    lid_top = [st[0], st[5] if not shaded else st[4], st[4] if not shaded else st[3], st[0]]
    for dx, c in enumerate(lid_top, start=1):
        px(img, x0 + dx, y0, c)

    if not shaded:
        lid_mid = [st[0], st[6], st[5], st[4], st[3], st[0]]
        lid_rim = [st[0], st[4], st[3], st[2], st[1], st[0]]
    else:
        lid_mid = [st[0], st[5], st[4], st[3], st[2], st[0]]
        lid_rim = [st[0], st[3], st[2], st[1], st[1], st[0]]

    for dx, c in enumerate(lid_mid):
        px(img, x0 + dx, y0 + 1, c)
    for dx, c in enumerate(lid_rim):
        px(img, x0 + dx, y0 + 2, c)

    # Squat cylindrical copper drum body with tin lid latch clasp (rows y0+3..y0+5)
    if not shaded:
        body_hi = [cu_f[0], cu_o[4], cu_o[3], st[5], cu_o[2], cu_f[0]]
        body_lo = [cu_f[0], cu_o[3], cu_o[2], cu_f[3], cu_f[1], cu_f[0]]
        base_row = [cu_f[0], cu_f[3], cu_f[2], cu_f[0]]
    else:
        body_hi = [cu_f[0], cu_o[3], cu_o[2], st[4], cu_f[2], cu_f[0]]
        body_lo = [cu_f[0], cu_o[2], cu_f[3], cu_f[2], cu_f[1], cu_f[0]]
        base_row = [cu_f[0], cu_f[2], cu_f[1], cu_f[0]]

    for dx, c in enumerate(body_hi):
        px(img, x0 + dx, y0 + 3, c)
    for dx, c in enumerate(body_lo):
        px(img, x0 + dx, y0 + 4, c)
    for dx, c in enumerate(base_row, start=1):
        px(img, x0 + dx, y0 + 5, c)


def draw_hex_iron_shelf(img, top_y):
    """Draw a broad 28px-wide hexagonal rotating iron shelf with radial spokes and rim notches."""
    kr = PAL["kuro"]
    st = PAL["steel"]

    row_spans = [
        (9, 22),
        (8, 23),
        (6, 25),
        (5, 26),
        (3, 28),
        (2, 29),
        (3, 28),
        (5, 26),
        (6, 25),
        (8, 23),
        (9, 22),
    ]

    # Map front-most row of the top plane for each x in 2..29
    y_front = {}
    for dy, (xl, xr) in enumerate(row_spans):
        y = top_y + dy
        for x in range(xl, xr + 1):
            y_front[x] = y

    # 1. Draw vertical front/side iron rim skirt (2px thick below y_front)
    for x in range(2, 30):
        yf = y_front[x]
        if x == 2 or x == 29:
            px(img, x, yf + 1, kr[0])
        elif x < 9:
            c1 = kr[4] if x == 5 else kr[3]
            px(img, x, yf + 1, c1)
            px(img, x, yf + 2, kr[0])
        elif x <= 22:
            # Deep notched cradle cutouts along front rim at x=9..12 and x=19..22
            if 9 <= x <= 12 or 19 <= x <= 22:
                px(img, x, yf + 1, kr[1])
            elif x in (13, 18):
                px(img, x, yf + 1, kr[4])
            else:
                px(img, x, yf + 1, kr[2])
            px(img, x, yf + 2, kr[0])
        else:
            c1 = kr[3] if x == 26 else kr[1]
            px(img, x, yf + 1, c1)
            px(img, x, yf + 2, kr[0])

    # 2. Fill top horizontal hexagonal iron plate
    for dy, (xl, xr) in enumerate(row_spans):
        y = top_y + dy
        for x in range(xl, xr + 1):
            if dy == 0 or x == xl or x == xr:
                px(img, x, y, kr[0])
            elif dy == 1:
                px(img, x, y, kr[4] if x <= 19 else kr[3])
            elif y == y_front[x]:
                # Front raised iron lip with recessed notches for pails
                if 9 <= x <= 12 or 19 <= x <= 22:
                    px(img, x, y, kr[1])
                elif x < 16:
                    px(img, x, y, kr[4])
                else:
                    px(img, x, y, kr[3])
            else:
                # Subtle top-left lighting across the flat iron shelf wedges
                if x + dy * 2 < 26:
                    px(img, x, y, kr[3])
                else:
                    px(img, x, y, kr[2])

    # 3. Draw 6 radial iron divider ribs separating the 6 shelf slots
    mid_y = top_y + 5
    # Horizontal left and right ribs
    for x in range(3, 13):
        px(img, x, mid_y, kr[5] if x < 9 else kr[4])
        px(img, x, mid_y + 1, kr[1])
    for x in range(19, 29):
        px(img, x, mid_y, kr[4] if x < 24 else kr[3])
        px(img, x, mid_y + 1, kr[1])

    # Diagonal ribs to the 4 top/bottom vertices
    for i in range(1, 5):
        # Top-left rib
        px(img, 14 - i, mid_y - i, kr[4])
        # Top-right rib
        px(img, 17 + i, mid_y - i, kr[4])
        # Bottom-left rib
        px(img, 14 - i, mid_y + i, kr[5])
        px(img, 15 - i, mid_y + i, kr[1])
        # Bottom-right rib
        px(img, 17 + i, mid_y + i, kr[3])
        px(img, 16 + i, mid_y + i, kr[1])

    # Outer iron notch retaining tabs on left & right wings
    px(img, 1, mid_y, kr[0])
    px(img, 1, mid_y + 1, kr[4])
    px(img, 1, mid_y + 2, kr[0])
    px(img, 30, mid_y, kr[0])
    px(img, 30, mid_y + 1, kr[2])
    px(img, 30, mid_y + 2, kr[0])

    # Central hexagonal hub plate on the shelf
    for y in range(top_y + 3, top_y + 8):
        for x in range(13, 19):
            if y in (top_y + 3, top_y + 7) or x in (13, 18):
                px(img, x, y, kr[0])
            else:
                px(img, x, y, st[4] if (x + y < top_y + 20) else kr[3])


def make_dwarven_hex_lunch_carousel():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    ink = PAL["ink"]
    pav = PAL["pavement"]
    stn = PAL["stone"]
    kr = PAL["kuro"]
    st = PAL["steel"]

    # 1. Soft opaque contact shadow under the stone foot
    hspan(img, 43, 6, 25, pav[0])
    hspan(img, 44, 4, 27, pav[0])
    hspan(img, 44, 7, 24, ink[0])
    hspan(img, 45, 5, 26, pav[0])
    hspan(img, 45, 8, 23, ink[0])
    hspan(img, 46, 9, 22, pav[0])

    # 2. Carved hexagonal dwarven stone foot (y=36..45, x=6..25)
    foot_top = [
        (10, 21),  # y=36
        (8, 23),   # y=37
        (6, 25),   # y=38
        (8, 23),   # y=39
        (10, 21),  # y=40
    ]
    for dy, (xl, xr) in enumerate(foot_top):
        y = 36 + dy
        for x in range(xl, xr + 1):
            if dy == 0 or x == xl or x == xr:
                px(img, x, y, stn[0])
            elif 11 <= x <= 20 and dy <= 2:
                # Cast shadow from lower shelf onto stone top
                px(img, x, y, stn[2])
            elif x < 14:
                px(img, x, y, stn[5] if dy == 1 else stn[4])
            else:
                px(img, x, y, stn[3])

    # Front vertical facets of the stone foot
    # Left angled facet (x=6..10)
    for x in range(6, 11):
        y_top = 38 + (x - 6) // 2
        y_bot = 42 + (x - 6) // 2
        for y in range(y_top, y_bot + 1):
            if x == 6 or y == y_bot:
                px(img, x, y, stn[0])
            elif y == y_top:
                px(img, x, y, stn[5])
            elif x == 10:
                px(img, x, y, stn[1])
            else:
                px(img, x, y, stn[3] if y < y_bot - 1 else stn[2])

    # Center front facet (x=11..20, y=40..45)
    for y in range(40, 46):
        for x in range(11, 21):
            if y == 45:
                px(img, x, y, stn[0])
            elif y == 40:
                px(img, x, y, stn[4] if x < 17 else stn[3])
            elif y == 43 and 13 <= x <= 18:
                # Carved dwarven recess groove
                px(img, x, y, stn[1])
            elif y == 42 and 13 <= x <= 18:
                px(img, x, y, stn[3])
            else:
                px(img, x, y, stn[2])

    # Right angled facet (x=21..25)
    for x in range(21, 26):
        y_top = 40 - (x - 21) // 2
        y_bot = 44 - (x - 21) // 2
        for y in range(y_top, y_bot + 1):
            if x == 25 or y == y_bot:
                px(img, x, y, stn[0])
            elif x == 21:
                px(img, x, y, stn[0])
            elif y == y_top:
                px(img, x, y, stn[2])
            else:
                px(img, x, y, stn[1])

    # Heavy iron spindle bearing flange seated on stone foot (y=35..38, x=12..19)
    hspan(img, 35, 13, 18, kr[0])
    for y in (36, 37):
        px(img, 12, y, kr[0])
        px(img, 13, y, st[4] if y == 36 else kr[4])
        px(img, 14, y, kr[4] if y == 36 else kr[3])
        px(img, 15, y, kr[3])
        px(img, 16, y, kr[2])
        px(img, 17, y, kr[1])
        px(img, 18, y, kr[1])
        px(img, 19, y, kr[0])
    hspan(img, 38, 13, 18, kr[0])

    # 3. Lower broad hexagonal iron shelf (top_y = 23 -> y=23..35)
    draw_hex_iron_shelf(img, 23)

    # Back-row pails on lower shelf (seated in back-left & back-right notches)
    draw_lunch_pail(img, 8, 20, shaded=True)
    draw_lunch_pail(img, 18, 20, shaded=True)

    # Mid-row wing pails on lower shelf (seated in deep left & right notches)
    draw_lunch_pail(img, 2, 24, shaded=False)
    draw_lunch_pail(img, 24, 24, shaded=True)
    # Iron notch claws hugging base corners of mid wing pails
    px(img, 2, 29, kr[4])
    px(img, 7, 29, kr[3])
    px(img, 24, 29, kr[2])
    px(img, 29, 29, kr[1])

    # Central iron spindle post turning between lower and upper shelves (x=14..17, y=18..29)
    # Lower spindle collar at y=26..29
    hspan(img, 26, 13, 18, kr[0])
    for y in (27, 28):
        px(img, 13, y, kr[0])
        px(img, 14, y, st[4])
        px(img, 15, y, kr[4])
        px(img, 16, y, kr[2])
        px(img, 17, y, kr[1])
        px(img, 18, y, kr[0])
    hspan(img, 29, 14, 17, kr[0])

    for y in range(18, 26):
        px(img, 14, y, kr[0])
        if y <= 20:
            # Cast shadow right under upper shelf
            px(img, 15, y, kr[2])
            px(img, 16, y, kr[1])
        else:
            px(img, 15, y, st[5])
            px(img, 16, y, kr[3])
        px(img, 17, y, kr[0])

    # Front-row pails on lower shelf (seated in front-left & front-right notches)
    draw_lunch_pail(img, 8, 27, shaded=False)
    draw_lunch_pail(img, 18, 27, shaded=False)
    # Raised iron rim notch horns gripping front pails
    for nx in (8, 13):
        px(img, nx, 32, kr[4])
        px(img, nx, 33, kr[3])
    for nx in (18, 23):
        px(img, nx, 32, kr[3])
        px(img, nx, 33, kr[2])

    # 4. Upper broad hexagonal iron shelf (top_y = 6 -> y=6..18)
    draw_hex_iron_shelf(img, 6)

    # Back-row pails on upper shelf
    draw_lunch_pail(img, 8, 3, shaded=False)
    draw_lunch_pail(img, 18, 3, shaded=False)

    # Mid-row wing pails on upper shelf
    draw_lunch_pail(img, 2, 7, shaded=False)
    draw_lunch_pail(img, 24, 7, shaded=False)
    px(img, 2, 12, kr[4])
    px(img, 7, 12, kr[3])
    px(img, 24, 12, kr[3])
    px(img, 29, 12, kr[2])

    # Upper spindle hub collar & squat turning cap wheel in center (x=13..18, y=3..12)
    hspan(img, 9, 13, 18, kr[0])
    for y in (10, 11):
        px(img, 13, y, kr[0])
        px(img, 14, y, st[5])
        px(img, 15, y, kr[4])
        px(img, 16, y, kr[3])
        px(img, 17, y, kr[1])
        px(img, 18, y, kr[0])
    hspan(img, 12, 14, 17, kr[0])

    for y in range(6, 9):
        px(img, 14, y, kr[0])
        px(img, 15, y, st[5])
        px(img, 16, y, kr[3])
        px(img, 17, y, kr[0])

    # Squat top iron turning wheel/finial (y=3..5, flush with back pails so rack stays squat)
    px(img, 14, 3, kr[0])
    px(img, 15, 3, st[6])
    px(img, 16, 3, st[4])
    px(img, 17, 3, kr[0])

    px(img, 13, 4, kr[0])
    px(img, 14, 4, st[5])
    px(img, 15, 4, kr[4])
    px(img, 16, 4, kr[3])
    px(img, 17, 4, kr[2])
    px(img, 18, 4, kr[0])

    px(img, 13, 5, kr[0])
    px(img, 14, 5, kr[2])
    px(img, 15, 5, kr[1])
    px(img, 16, 5, kr[1])
    px(img, 17, 5, kr[0])
    px(img, 18, 5, kr[0])

    # Front-row pails on upper shelf (seated in front-left & front-right notches)
    draw_lunch_pail(img, 8, 10, shaded=False)
    draw_lunch_pail(img, 18, 10, shaded=False)
    for nx in (8, 13):
        px(img, nx, 15, kr[5])
        px(img, nx, 16, kr[4])
    for nx in (18, 23):
        px(img, nx, 15, kr[4])
        px(img, nx, 16, kr[3])

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-dwarven-minecart-pedal-car (48x32)
# ---------------------------------------------------------------------------
def draw_brass_wheel_near(img, x0, y0):
    """Draw a 7x7 solid flanged cast-brass minecart wheel in foreground lighting."""
    yl = PAL["yellow"]
    spans = [
        (2, 4),
        (1, 5),
        (0, 6),
        (0, 6),
        (0, 6),
        (1, 5),
        (2, 4),
    ]
    for dy, (xl, xr) in enumerate(spans):
        for dx in range(xl, xr + 1):
            if dy in (0, 6) or dx in (xl, xr):
                px(img, x0 + dx, y0 + dy, yl[0])
            else:
                # Solid brass disc with top-left flange shine and recessed lower-right groove
                if (dx, dy) in ((2, 1), (1, 2)):
                    c = yl[5]
                elif dx + dy <= 5:
                    c = yl[4]
                elif dx + dy <= 7:
                    c = yl[3]
                elif (dx, dy) in ((4, 4), (3, 5), (5, 3)):
                    c = yl[1]
                else:
                    c = yl[2]
                px(img, x0 + dx, y0 + dy, c)
    # Raised central brass axle hubcap
    px(img, x0 + 3, y0 + 3, yl[5])
    px(img, x0 + 4, y0 + 3, yl[2])
    px(img, x0 + 3, y0 + 4, yl[1])


def draw_brass_wheel_far(img, x0, y0):
    """Draw a 6x6 solid cast-brass minecart wheel shaded for the far side of the axle."""
    yl = PAL["yellow"]
    spans = [
        (1, 4),
        (0, 5),
        (0, 5),
        (0, 5),
        (0, 5),
        (1, 4),
    ]
    for dy, (xl, xr) in enumerate(spans):
        for dx in range(xl, xr + 1):
            if dy in (0, 5) or dx in (xl, xr):
                px(img, x0 + dx, y0 + dy, yl[0])
            elif dx + dy <= 4:
                px(img, x0 + dx, y0 + dy, yl[3])
            elif dx + dy <= 6:
                px(img, x0 + dx, y0 + dy, yl[2])
            else:
                px(img, x0 + dx, y0 + dy, yl[1])
    px(img, x0 + 2, y0 + 2, yl[4])
    px(img, x0 + 3, y0 + 3, yl[1])


def make_dwarven_minecart_pedal_car():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    pav = PAL["pavement"]
    asp = PAL["asphalt"]
    st = PAL["steel"]
    kr = PAL["kuro"]
    rd = PAL["red"]
    br = PAL["brick"]
    yl = PAL["yellow"]
    kw = PAL["kawara"]
    fw = PAL["floorwood"]
    dw = PAL["darkwood"]

    # 1. Opaque ground contact shadow underneath wheels and chassis
    hspan(img, 27, 8, 43, pav[0])
    hspan(img, 28, 6, 44, pav[0])
    hspan(img, 28, 10, 41, ink[0])
    hspan(img, 29, 7, 42, pav[0])
    hspan(img, 29, 10, 39, ink[0])
    hspan(img, 30, 9, 38, pav[0])

    # 2. Far-side solid brass wheels (drawn behind chassis)
    draw_brass_wheel_far(img, 14, 21)  # Far-rear wheel
    draw_brass_wheel_far(img, 37, 20)  # Far-front wheel peeking under 3/4 nose

    # 3. Rear minecart iron coupler & tow ring (x=2..6, y=16..20)
    px(img, 2, 17, kr[0])
    px(img, 2, 18, st[4])
    px(img, 2, 19, kr[0])
    px(img, 3, 16, kr[0])
    px(img, 3, 17, st[5])
    px(img, 3, 18, asp[0])
    px(img, 3, 19, kr[2])
    px(img, 3, 20, kr[0])
    for y in range(16, 21):
        px(img, 4, y, kr[0] if y in (16, 20) else st[3])
        px(img, 5, y, kr[0] if y in (16, 20) else kr[2])

    # Heavy dark-iron minecart under-chassis rail (x=8..39, y=21..22 + front bevel)
    hspan(img, 21, 8, 39, kr[3])
    hspan(img, 22, 8, 38, kr[0])
    # Axle bearing blocks under chassis
    for bx in (10, 11, 12, 33, 34, 35):
        px(img, bx, 22, st[2])
    # 3/4 angled front under-chassis bevel (from (38,22) up-right to (42,18))
    for i in range(4):
        px(img, 39 + i, 21 - i, kr[0])
        px(img, 39 + i, 20 - i, kr[2])

    # 4. Open Top Plane of the Minecart Tub (far rim + inner far wall + dark interior floor)
    # Rear tub section (x=5..25, far rim at y=5..6)
    hspan(img, 5, 9, 25, st[0])
    hspan(img, 6, 9, 25, st[5])
    # Front open footwell section (x=25..43, stepped 1px lower at y=6..7)
    px(img, 25, 6, st[4])
    hspan(img, 6, 26, 42, st[0])
    hspan(img, 7, 26, 43, st[4])
    px(img, 43, 7, st[0])

    # Left (rear) slanted steel rim from (5,14) up-right to (9,6)
    for dy in range(9):
        y = 14 - dy
        xl = 5 + dy // 2
        px(img, xl - 1 if dy in (1, 3, 5, 7) else xl, y, st[0])
        px(img, xl, y, st[0])
        px(img, xl + 1, y, st[5])
        px(img, xl + 2, y, st[3])

    # Fill interior far red-iron wall & dark iron floor before drawing seat and pedals
    for y in range(7, 16):
        xl = 6 + max(0, (14 - y)) // 2 + 1
        xr = 42 - max(0, (y - 8)) // 2
        for x in range(xl, xr + 1):
            if x <= 24:
                if y == 7:
                    px(img, x, y, rd[1])
                elif y == 8:
                    px(img, x, y, br[1])
                else:
                    px(img, x, y, asp[0] if (x + y) % 4 != 0 else asp[1])
            else:
                if y == 8:
                    px(img, x, y, rd[2] if x < 35 else rd[1])
                elif y == 9:
                    px(img, x, y, br[1])
                else:
                    # Deep dark footwell floor so bright bicycle pedals read clearly
                    px(img, x, y, asp[0])

    # Subtle steel floorboard ribs inside footwell
    for fx in (23, 27, 32, 36):
        vspan(img, fx, 10, 15, asp[1])

    # 5. Scooped Driving Seat inside rear half of open cart tub (x=10..20, y=4..13)
    # High curved backrest crest rising slightly above far rim
    hspan(img, 4, 11, 14, kw[0])
    px(img, 10, 5, kw[0])
    px(img, 11, 5, kw[6])
    px(img, 12, 5, kw[5])
    px(img, 13, 5, kw[4])
    px(img, 14, 5, kw[3])
    px(img, 15, 5, kw[0])

    # Far armrest / side bolster (y=6..8, x=10..18)
    hspan(img, 6, 15, 18, kw[0])
    for y in range(6, 13):
        px(img, 10, y, kw[0])
        px(img, 11, y, kw[5] if y < 10 else kw[4])
        px(img, 12, y, kw[4] if y < 9 else kw[3])

    # Far bolster & deep concave scooped seat basin facing right (toward pedals)
    for x in range(13, 19):
        px(img, x, 7, kw[4] if x < 17 else kw[3])
        px(img, x, 8, kw[2])
    px(img, 19, 7, kw[0])
    px(img, 19, 8, kw[0])

    # Seat cushion pan (y=9..11, x=13..19)
    for y in range(9, 12):
        for x in range(13, 20):
            if x == 19:
                px(img, x, y, kw[0])
            elif x == 18:
                # Raised front seat cushion lip
                px(img, x, y, kw[4])
            elif x == 13:
                # Deepest scoop shadow against backrest
                px(img, x, y, kw[1])
            else:
                px(img, x, y, kw[3] if y < 11 else kw[2])

    # Near scooped side bolster (y=12..13, x=11..19)
    px(img, 11, 12, kw[4])
    for x in range(12, 19):
        px(img, x, 12, kw[5] if x < 17 else kw[4])
        px(img, x, 13, kw[2])
    px(img, 19, 12, kw[0])
    px(img, 11, 13, kw[0])
    px(img, 19, 13, kw[0])

    # Seat shadow on interior floor
    vspan(img, 20, 9, 13, ink[0])

    # 6. Two Bicycle-Style Pedals & Crank Axle inside Open Front Footwell (x=24..34, y=8..14)
    # Central crank drive sprocket on footwell floor (x=28..29, y=11..12)
    px(img, 28, 11, yl[4])
    px(img, 29, 11, st[6])
    px(img, 28, 12, yl[2])
    px(img, 29, 12, yl[3])

    # Crank arm 1 going up-left to Upper/Far bicycle pedal
    px(img, 27, 10, st[6])
    px(img, 26, 9, st[5])
    # Far rectangular bicycle pedal tread block (x=24..27, y=8..9)
    px(img, 24, 8, st[0])
    px(img, 25, 8, st[6])
    px(img, 26, 8, st[5])
    px(img, 27, 8, st[0])
    px(img, 24, 9, st[0])
    px(img, 25, 9, kr[2])
    px(img, 26, 9, st[5])
    px(img, 27, 9, st[0])

    # Crank arm 2 going down-right to Lower/Near bicycle pedal
    px(img, 30, 12, st[5])
    px(img, 31, 13, st[6])
    # Near rectangular bicycle pedal tread block (x=31..34, y=13..14)
    px(img, 31, 13, st[0])
    px(img, 32, 13, st[6])
    px(img, 33, 13, st[5])
    px(img, 34, 13, st[0])
    px(img, 31, 14, st[0])
    px(img, 32, 14, kr[2])
    px(img, 33, 14, kr[1])
    px(img, 34, 14, st[0])

    # 7. Short Steering Column Base mounted at front of open footwell (x=35..38, y=12..14)
    px(img, 36, 13, yl[0])
    px(img, 37, 13, yl[4])
    px(img, 38, 13, yl[2])
    px(img, 39, 13, yl[0])
    px(img, 36, 14, yl[0])
    px(img, 37, 14, yl[3])
    px(img, 38, 14, yl[1])
    px(img, 39, 14, yl[0])

    # 8. Near Rolled-Steel Rim & Red Iron Minecart Exterior Body (y=14..21)
    # Near steel rim: rear seat section at y=14..15 (x=5..22), stepping down to y=16 for open front footwell (x=22..39)
    px(img, 5, 14, st[0])
    hspan(img, 14, 6, 22, st[6])
    hspan(img, 15, 6, 22, st[2])
    # Step-down steel transition bracket at x=22, y=14..16
    px(img, 22, 15, st[5])
    px(img, 22, 16, st[4])
    hspan(img, 16, 23, 39, st[5])

    # Right/front slanted steel rim connecting near-front (39,16) up-right to far-front (43,7)
    front_rim_pts = [
        (39, 16), (39, 15), (40, 14), (40, 13), (41, 12),
        (41, 11), (42, 10), (42, 9), (43, 8), (43, 7),
    ]
    for rx, ry in front_rim_pts:
        px(img, rx, ry, st[4])
        px(img, rx + 1, ry, st[0])

    # Red painted iron side wall of the minecart (tapered trapezoidal ends)
    for y in range(15, 22):
        # Tapered rear edge slopes from x=6 at y=15 inward to x=8 at y=21
        xl = 6 + (y - 15) // 3
        xr = 22 if y < 17 else 38
        for x in range(xl, xr + 1):
            if x == xl:
                px(img, x, y, rd[0])
            elif y == 21:
                px(img, x, y, rd[0])
            elif (x <= 22 and y == 16) or (x > 22 and y == 17):
                px(img, x, y, rd[4] if x < 31 else rd[3])
            elif y <= 18:
                px(img, x, y, rd[4] if (9 <= x <= 15 and y == 17) else rd[3])
            elif y == 19:
                px(img, x, y, rd[2])
            else:
                px(img, x, y, rd[1])

    # 3/4 Angled Front Nose Wall of the red minecart (shaded darker right-facing plane, x=39..43)
    for y in range(8, 21):
        # Left seam of front face is the front corner strap / rim
        xl = 39 + max(0, (15 - y)) // 2
        # Right outer edge tapers from x=43 at y=8 inward to x=41 at y=18
        xr = 43 - max(0, (y - 9)) // 4
        # Bottom bevel rises from y=20 at x=39 to y=18 at x=42
        y_max = 20 - max(0, x - 39) if False else 20
        for x in range(xl, xr + 1):
            yb = 20 - (x - 39)
            if y <= yb:
                if x == xr or y == yb:
                    px(img, x, y, rd[0])
                elif y <= 11:
                    px(img, x, y, rd[2])
                else:
                    px(img, x, y, rd[1])

    # Front dwarven iron & brass bumper block on the 3/4 nose (x=41..44, y=14..17)
    for y in range(14, 18):
        px(img, 41, y, st[2])
        px(img, 42, y, st[4] if y == 14 else st[3])
        px(img, 43, y, yl[4] if y == 15 else st[2])
        px(img, 44, y, st[0])
    hspan(img, 13, 42, 43, st[0])
    hspan(img, 18, 41, 43, st[0])

    # Riveted vertical steel reinforcing straps along the minecart side wall
    # Rear corner strap
    for y in range(15, 21):
        xl = 6 + (y - 15) // 3
        px(img, xl, y, st[0])
        px(img, xl + 1, y, st[4] if y in (16, 19) else st[3])
    # Middle vertical rib below footwell step (x=22..23, y=16..21)
    for y in range(16, 21):
        px(img, 22, y, st[5] if y in (17, 19) else st[3])
        px(img, 23, y, st[1])
    # Front corner vertical strap (x=38..39, y=16..21)
    for y in range(16, 21):
        px(img, 38, y, st[4] if y in (17, 19) else st[2])
        px(img, 39, y, st[0])

    # Subtle rivets on red iron side plates
    for rx, ry in ((11, 16), (19, 16), (11, 19), (19, 19), (26, 18), (35, 18)):
        px(img, rx, ry, rd[5] if ry < 19 else rd[3])

    # 9. Short Vertical Steering Post & Broad T-Shaped Steering Bar at the Front (x=32..42, y=2..12)
    # Short vertical steel column rising straight up from front footwell mount (x=36..38, y=5..12)
    for y in range(6, 13):
        px(img, 36, y, st[0])
        px(img, 37, y, st[6] if y < 9 else st[5])
        px(img, 38, y, st[2])
        px(img, 39, y, st[0])

    # Broad T-shaped steering handlebar spanning across the cart width in 3/4 view
    # Far grip (upper-left end of T-bar, x=32..35, y=2..4)
    hspan(img, 2, 32, 34, dw[0])
    px(img, 31, 3, yl[0])
    px(img, 32, 3, yl[4])  # Brass end cap
    px(img, 33, 3, fw[4])
    px(img, 34, 3, fw[3])
    px(img, 35, 3, st[0])
    hspan(img, 4, 32, 34, dw[0])

    # Central steel T-junction crossbar directly over vertical post (x=35..39, y=4..6)
    px(img, 35, 4, st[6])
    px(img, 36, 4, st[6])
    px(img, 37, 4, st[0])
    px(img, 38, 4, st[0])

    px(img, 34, 5, st[0])
    px(img, 35, 5, st[3])
    px(img, 36, 5, st[5])
    px(img, 37, 5, st[6])
    px(img, 38, 5, st[5])
    px(img, 39, 5, st[0])

    px(img, 37, 6, st[4])
    px(img, 38, 6, st[5])
    px(img, 39, 6, st[4])

    # Near grip (lower-right end of T-bar, x=39..42, y=6..8)
    hspan(img, 6, 40, 42, dw[0])
    px(img, 39, 7, dw[0])
    px(img, 40, 7, fw[4])
    px(img, 41, 7, fw[3])
    px(img, 42, 7, yl[5])  # Brass end cap
    px(img, 43, 7, yl[0])
    hspan(img, 8, 40, 42, dw[0])

    # 10. Foreground solid brass wheels (near-rear and near-front)
    draw_brass_wheel_near(img, 8, 23)
    draw_brass_wheel_near(img, 31, 23)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-hex-lunch-carousel", (32, 48), make_dwarven_hex_lunch_carousel()),
        ("fa-dwarven-minecart-pedal-car", (48, 32), make_dwarven_minecart_pedal_car()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()