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
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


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


def rect_fill(img, x1, y1, x2, y2, fill=None, outline=None):
    draw = ImageDraw.Draw(img)
    if fill is not None:
        draw.rectangle([x1, y1, x2, y2], fill=fill)
    if outline is not None:
        draw.rectangle([x1, y1, x2, y2], outline=outline)


def fill_ellipse(img, cx, cy, rx, ry, color):
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(img.width - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(img.height - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / (rx + 0.25)
            dy = (y - cy) / (ry + 0.25)
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, color)


def draw_cavern_echo_chair():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    orange = PAL["orange"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    brick = PAL["brick"]

    # 1. Soft opaque contact shadow on cavern floor
    fill_ellipse(img, 10.5, 44.0, 9.5, 1.8, asphalt[0])
    fill_ellipse(img, 21.5, 43.5, 5.0, 1.3, ink[1])
    rect_fill(img, 2, 43, 6, 45, fill=ink[0])
    rect_fill(img, 15, 43, 19, 45, fill=ink[0])
    rect_fill(img, 4, 41, 6, 42, fill=ink[0])
    rect_fill(img, 14, 41, 16, 42, fill=ink[0])

    # 2. Rear legs & lower H-stretcher rails
    for lx, shade in ((4, wood[2]), (14, wood[1])):
        vline(img, lx, 35, 41, wood[0])
        vline(img, lx + 1, 35, 40, shade)
        vline(img, lx + 2, 35, 41, wood[0])
        put(img, lx + 1, 41, wood[0])

    hline(img, 5, 16, 39, wood[0])
    hline(img, 5, 11, 40, wood[4])
    hline(img, 12, 16, 40, wood[3])
    hline(img, 5, 16, 41, wood[0])

    # 3. Sturdy front oak legs
    # Front-left leg (x=2..5, y=35..44)
    vline(img, 2, 35, 44, wood[0])
    vline(img, 5, 35, 44, wood[0])
    hline(img, 2, 5, 44, wood[0])
    vline(img, 3, 36, 39, wood[5])
    vline(img, 3, 40, 43, wood[4])
    vline(img, 4, 36, 39, wood[3])
    vline(img, 4, 40, 43, wood[2])

    # Front-right leg (x=16..19, y=35..44)
    vline(img, 16, 35, 44, wood[0])
    vline(img, 19, 35, 44, wood[0])
    hline(img, 16, 19, 44, wood[0])
    vline(img, 17, 36, 39, wood[4])
    vline(img, 17, 40, 43, wood[3])
    vline(img, 18, 36, 39, wood[2])
    vline(img, 18, 40, 43, wood[1])

    # 4. Worn square oak seat (3/4 top plane y=24..32 + front apron y=33..36)
    hline(img, 2, 19, 24, wood[0])
    for y in range(25, 33):
        xl = 2 if y == 25 else 1
        xr = 19 if y == 25 else 20
        put(img, xl, y, wood[0])
        put(img, xr, y, wood[0])
        for x in range(xl + 1, xr):
            if y == 25:
                c = wood[2]
            elif x <= 4:
                c = wood[5]
            elif x >= 17:
                c = wood[3]
            else:
                c = wood[4]
            put(img, x, y, c)

    # Plank seams across the square seat
    for sy in (27, 30):
        hline(img, 2, 6, sy, wood[2])
        hline(img, 15, 19, sy, wood[2])
        hline(img, 7, 14, sy, wood[3])

    # Worn rubbed depression in center of square seat
    for y in range(26, 32):
        for x in range(4, 18):
            dx = (x - 10.2) / 5.6
            dy = (y - 28.6) / 2.4
            d2 = dx * dx + dy * dy
            if d2 <= 0.28:
                put(img, x, y, cedar[5])
            elif d2 <= 0.62:
                put(img, x, y, wood[6])
            elif d2 <= 1.0:
                put(img, x, y, wood[5])

    # Front top bevel catch-light of seat
    hline(img, 2, 11, 32, cedar[5])
    hline(img, 12, 16, 32, wood[6])
    hline(img, 17, 19, 32, wood[5])

    # Front thickness slab of square seat (y=33..36)
    for y in range(33, 36):
        put(img, 1, y, wood[0])
        put(img, 20, y, wood[0])
        for x in range(2, 20):
            if x <= 8:
                c = wood[4] if y < 35 else wood[3]
            elif x <= 14:
                c = wood[3] if y < 35 else wood[2]
            else:
                c = wood[2] if y < 35 else wood[1]
            put(img, x, y, c)
    put(img, 4, 34, wood[1])
    put(img, 17, 34, wood[1])
    hline(img, 2, 19, 36, wood[0])

    # 5. Oak watch-chair backrest (x=2..19, y=8..24)
    # Left post with 3/4 finial cap (x=2..5)
    hline(img, 2, 5, 8, wood[0])
    put(img, 2, 9, wood[0])
    put(img, 3, 9, cedar[5])
    put(img, 4, 9, wood[6])
    put(img, 5, 9, wood[0])
    put(img, 2, 10, wood[0])
    put(img, 3, 10, wood[5])
    put(img, 4, 10, wood[4])
    put(img, 5, 10, wood[0])
    hline(img, 2, 5, 11, wood[0])
    put(img, 3, 11, wood[3])
    for y in range(12, 25):
        put(img, 2, y, wood[0])
        put(img, 3, y, wood[5])
        put(img, 4, y, wood[3])
        put(img, 5, y, wood[0])

    # Right post with 3/4 finial cap (x=16..19)
    hline(img, 16, 19, 8, wood[0])
    put(img, 16, 9, wood[0])
    put(img, 17, 9, wood[6])
    put(img, 18, 9, wood[5])
    put(img, 19, 9, wood[0])
    put(img, 16, 10, wood[0])
    put(img, 17, 10, wood[4])
    put(img, 18, 10, wood[3])
    put(img, 19, 10, wood[0])
    hline(img, 16, 19, 11, wood[0])
    put(img, 17, 11, wood[2])
    for y in range(12, 25):
        put(img, 16, y, wood[0])
        put(img, 17, y, wood[4])
        put(img, 18, y, wood[2])
        put(img, 19, y, wood[0])

    # Top crest rail (3/4 top plane y=11..12 + front face y=13..14)
    hline(img, 6, 15, 10, wood[0])
    hline(img, 6, 11, 11, cedar[5])
    hline(img, 12, 15, 11, wood[6])
    hline(img, 6, 10, 12, wood[5])
    hline(img, 11, 15, 12, wood[4])
    for y in (13, 14):
        hline(img, 6, 11, y, wood[4])
        hline(img, 12, 15, y, wood[3])
    hline(img, 8, 13, 13, wood[2])
    hline(img, 8, 13, 14, wood[5])
    hline(img, 6, 15, 15, wood[0])

    # Lower backrest rail (y=22..24)
    hline(img, 6, 15, 22, wood[0])
    hline(img, 6, 11, 23, wood[4])
    hline(img, 12, 15, 23, wood[3])
    hline(img, 6, 15, 24, wood[0])

    # Twin vertical backrest splats with central open gap (x=10..11)
    for y in range(16, 22):
        # Left splat (x=6..9)
        put(img, 6, y, wood[5])
        put(img, 7, y, wood[4])
        put(img, 8, y, wood[3])
        put(img, 9, y, wood[0])
        # Right splat (x=12..15)
        put(img, 12, y, wood[0])
        put(img, 13, y, wood[4])
        put(img, 14, y, wood[3])
        put(img, 15, y, wood[2])

    # 6. Small copper ear-cup spout beside head height (x=13..16, y=15..19)
    rect_fill(img, 13, 15, 16, 19, fill=orange[0])
    hline(img, 14, 15, 16, orange[5])
    hline(img, 14, 15, 17, orange[3])
    hline(img, 14, 15, 18, orange[1])
    put(img, 13, 16, orange[4])
    put(img, 13, 17, brick[0])
    put(img, 13, 18, orange[2])

    # 7. Single broad copper listening horn fixed beside the back (x=16..30, y=2..28)
    cone_spans = [
        (9, 16, 30),
        (10, 16, 30),
        (11, 17, 30),
        (12, 17, 29),
        (13, 18, 29),
        (14, 19, 29),
        (15, 19, 28),
        (16, 19, 28),
        (17, 20, 28),
        (18, 20, 28),
        (19, 20, 27),
        (20, 20, 27),
        (21, 20, 27),
        (22, 20, 27),
        (23, 20, 27),
        (24, 20, 27),
        (25, 20, 27),
        (26, 20, 26),
        (27, 20, 26),
        (28, 21, 25),
    ]
    for y, xl, xr in cone_spans:
        if y == 28:
            hline(img, xl, xr, y, orange[0])
            continue
        put(img, xl, y, orange[0])
        put(img, xr, y, orange[0])
        span = max(1, (xr - 1) - (xl + 1))
        is_rib = y in (14, 20)
        is_under_rib = y in (15, 21)
        for x in range(xl + 1, xr):
            t = (x - (xl + 1)) / span
            if t < 0.16:
                idx = 3
            elif t < 0.38:
                idx = 5
            elif t < 0.60:
                idx = 4
            elif t < 0.80:
                idx = 3
            elif t < 0.92:
                idx = 2
            else:
                idx = 1
            if is_rib:
                idx = min(5, idx + 1)
            elif is_under_rib:
                idx = max(1, idx - 1)
            put(img, x, y, orange[idx])

    # Bottom outline cleanups on flared horn transitions
    put(img, 20, 27, orange[0])
    put(img, 26, 27, orange[0])
    put(img, 27, 25, orange[0])

    # Broad upward-turned copper horn mouth (3/4 top-facing elliptical bell, y=2..10, x=16..30)
    cx, cy = 23.0, 6.0
    for y in range(2, 11):
        for x in range(15, 31):
            dx = (x - cx) / 7.3
            dy = (y - cy) / 4.2
            d = math.hypot(dx, dy)
            if d <= 1.03:
                if d >= 0.87:
                    put(img, x, y, orange[0])
                elif d >= 0.68:
                    # Rolled outer copper bell rim
                    if y >= 8:
                        c = orange[5] if x <= 24 else orange[4]
                    elif x <= 22:
                        c = orange[4]
                    else:
                        c = orange[3]
                    put(img, x, y, c)
                else:
                    # Hollow upward-facing acoustic interior funnel
                    # Top-left light puts inner-left wall in shadow, inner-right wall lit
                    tdx = (x - 22.3) / 2.3
                    tdy = (y - 6.8) / 1.4
                    if tdx * tdx + tdy * tdy <= 1.0:
                        put(img, x, y, brick[0])
                    elif tdx * tdx + tdy * tdy <= 1.9:
                        put(img, x, y, orange[0])
                    elif x < 21:
                        put(img, x, y, orange[1])
                    elif x <= 24:
                        put(img, x, y, orange[2])
                    elif x <= 26:
                        put(img, x, y, orange[3])
                    else:
                        put(img, x, y, orange[4])

    # Crisp inner lip crease separating rolled front rim from deep funnel cavity
    for x in range(18, 29):
        ry = 8 if 20 <= x <= 26 else 7
        if img.getpixel((x, ry)) in (orange[4], orange[5]):
            put(img, x, ry - 1, orange[1])

    # 8. Two riveted iron mounting straps fixing the horn to the right backrest post
    for by, xr in ((16, 28), (22, 27)):
        hline(img, 16, xr, by, steel[0])
        hline(img, 16, xr, by + 2, steel[0])
        put(img, 16, by + 1, steel[0])
        put(img, xr, by + 1, steel[0])
        put(img, 17, by + 1, steel[5])  # bolt rivet on oak post
        put(img, 18, by + 1, steel[3])
        put(img, 19, by + 1, steel[1])  # pinch seam between post and horn
        put(img, 20, by + 1, steel[4])
        put(img, 21, by + 1, steel[5])
        for bx in range(22, xr):
            put(img, bx, by + 1, steel[3] if bx <= 24 else steel[2])

    return img


def draw_miners_helmet_lunch_box():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    wood = PAL["wood"]
    floorwood = PAL["floorwood"]
    cedar = PAL["cedar"]
    orange = PAL["orange"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    glass = PAL["glass"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under square lunch box
    hline(img, 5, 26, 29, ink[0])
    put(img, 4, 29, ink[1])
    put(img, 27, 29, ink[1])
    hline(img, 7, 24, 30, asphalt[0])

    # 2. Square iron lunch box (open 3/4 top plane y=13..20 + front face y=20..28)
    hline(img, 4, 27, 13, steel[0])
    for y in range(14, 20):
        xl = 4 if y <= 15 else 3
        xr = 27 if y <= 15 else 28
        put(img, xl, y, steel[0])
        put(img, xr, y, steel[0])
        put(img, xl + 1, y, steel[5])
        put(img, xr - 1, y, steel[3])
        for x in range(xl + 2, xr - 1):
            put(img, x, y, kuro[1] if x <= 23 else steel[1])

    # Small folded linen cloth corners peeking inside the box beside the loaf
    for cx_pt, cy_pt, col in (
        (5, 18, cream[4]), (6, 18, cream[5]), (7, 18, cream[3]),
        (5, 19, cream[3]), (6, 19, cream[4]), (7, 19, cream[2]),
        (24, 18, cream[3]), (25, 18, cream[4]), (26, 18, cream[2]),
        (24, 19, cream[2]), (25, 19, cream[3]), (26, 19, cream[1]),
    ):
        put(img, cx_pt, cy_pt, col)

    # Front face of square lunch box (y=21..28, x=3..28)
    for y in range(21, 28):
        put(img, 3, y, steel[0])
        put(img, 28, y, steel[0])
        for x in range(4, 28):
            if x == 4:
                c = steel[4]
            elif x <= 11:
                c = steel[3] if y < 27 else steel[2]
            elif x <= 20:
                c = steel[3] if y == 21 else steel[2]
            elif x <= 26:
                c = steel[2] if y == 21 else steel[1]
            else:
                c = kuro[1]
            put(img, x, y, c)

    hline(img, 4, 27, 28, steel[0])
    put(img, 3, 28, ink[1])
    put(img, 28, 28, ink[1])
    put(img, 5, 22, steel[5])
    put(img, 5, 26, steel[5])
    put(img, 26, 22, steel[3])
    put(img, 26, 26, steel[3])

    # 3. Round golden bread loaf exposed inside the open lunch box (y=10..19, x=7..24)
    loaf_pixels = set()
    for y in range(10, 20):
        for x in range(7, 25):
            dx = (x - 15.5) / 8.2
            dy = (y - 15.4) / 4.8
            d = math.hypot(dx, dy)
            if d <= 1.02:
                loaf_pixels.add((x, y))
                if d >= 0.88 and y < 19:
                    put(img, x, y, orange[0])
                else:
                    ld = math.hypot((x - 12.8) / 7.2, (y - 12.8) / 4.2)
                    if ld < 0.38:
                        c = cedar[5]
                    elif ld < 0.72:
                        c = orange[4]
                    elif ld < 1.05:
                        c = orange[3]
                    elif ld < 1.38:
                        c = orange[2]
                    else:
                        c = orange[1]
                    put(img, x, y, c)

    # Baker's crust score slash exposing pale bread crumb across the round loaf
    for sx, sy, col in (
        (12, 14, cream[5]), (13, 14, cream[6]), (14, 13, cream[6]),
        (15, 13, cream[6]), (16, 13, cream[5]), (17, 14, cream[5]), (18, 14, cream[4]),
        (14, 14, cream[5]), (15, 14, cream[5]), (16, 14, cream[4]),
        (12, 15, orange[2]), (13, 15, orange[2]), (14, 15, orange[3]),
        (15, 15, orange[3]), (16, 15, orange[2]), (17, 15, orange[2]), (18, 15, orange[1]),
        (13, 12, cedar[6]), (14, 12, cedar[6]),
    ):
        if (sx, sy) in loaf_pixels:
            put(img, sx, sy, col)

    # Front metal rim lip of the lunch box overlapping bottom of loaf (y=20)
    put(img, 3, 20, steel[0])
    put(img, 28, 20, steel[0])
    hline(img, 4, 15, 20, steel[5])
    hline(img, 16, 23, 20, steel[4])
    hline(img, 24, 27, 20, steel[3])

    # 4. Thick leather latch across the front (horizontal strap + central brass clasp)
    hline(img, 6, 25, 22, wood[0])
    hline(img, 6, 25, 26, wood[0])
    vline(img, 6, 22, 26, wood[0])
    vline(img, 25, 22, 26, wood[0])
    hline(img, 7, 19, 23, floorwood[4])
    hline(img, 20, 24, 23, floorwood[3])
    hline(img, 7, 19, 24, floorwood[3])
    hline(img, 20, 24, 24, floorwood[2])
    hline(img, 7, 19, 25, floorwood[1])
    hline(img, 20, 24, 25, wood[1])

    # Leather stitching & strap end rivets
    for st_x in (9, 11, 20, 22):
        put(img, st_x, 24, cream[4])
    put(img, 7, 24, yellow[4])
    put(img, 24, 24, yellow[3])

    # Central thick vertical leather latch tongue & heavy brass buckle (x=12..19, y=19..27)
    hline(img, 13, 18, 19, wood[0])
    for y in (20, 21):
        put(img, 13, y, wood[0])
        put(img, 18, y, wood[0])
    hline(img, 14, 16, 20, floorwood[5])
    put(img, 17, 20, floorwood[4])
    hline(img, 14, 17, 21, floorwood[3])

    vline(img, 12, 22, 26, yellow[0])
    vline(img, 19, 22, 26, yellow[0])
    hline(img, 13, 16, 22, yellow[5])
    hline(img, 17, 18, 22, yellow[4])
    vline(img, 13, 23, 25, yellow[4])
    vline(img, 18, 23, 25, yellow[2])
    hline(img, 13, 15, 26, yellow[3])
    hline(img, 16, 18, 26, yellow[2])
    rect_fill(img, 14, 23, 17, 25, fill=floorwood[2])
    hline(img, 14, 17, 23, floorwood[3])
    hline(img, 15, 16, 24, yellow[5])

    put(img, 13, 27, wood[0])
    hline(img, 14, 17, 27, floorwood[2])
    put(img, 18, 27, wood[0])
    hline(img, 14, 17, 28, wood[0])

    # 5. Domed iron miner's helmet hinging back (y=1..13, x=2..29)
    # Rear iron hinges on left and right back corners
    rect_fill(img, 4, 11, 6, 13, fill=steel[3], outline=steel[0])
    put(img, 5, 12, steel[5])
    rect_fill(img, 25, 11, 27, 13, fill=steel[2], outline=steel[0])
    put(img, 26, 12, steel[4])

    # Domed iron helmet crown (y=1..10, x=4..27)
    for y in range(1, 11):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.2
            dy = (y - 9.2) / 8.0
            d = math.hypot(dx, dy)
            if d <= 1.02:
                if d >= 0.90:
                    put(img, x, y, steel[0])
                else:
                    ld = math.hypot(x - 10.5, (y - 4.0) * 1.2)
                    if ld < 2.2:
                        c = steel[6]
                    elif ld < 5.2:
                        c = steel[5]
                    elif ld < 8.8:
                        c = steel[4]
                    elif ld < 12.2:
                        c = steel[3]
                    elif ld < 15.0:
                        c = steel[2]
                    else:
                        c = steel[1]
                    put(img, x, y, c)

    # Reinforced iron crown seam & miner's headlamp bracket tilted back on dome
    put(img, 15, 2, steel[5])
    put(img, 16, 2, steel[3])
    rect_fill(img, 13, 3, 18, 6, outline=steel[0])
    put(img, 14, 4, yellow[5])
    put(img, 17, 4, yellow[3])
    put(img, 14, 5, yellow[4])
    put(img, 17, 5, yellow[2])
    put(img, 15, 4, glass[6])
    put(img, 16, 4, glass[5])
    put(img, 15, 5, glass[5])
    put(img, 16, 5, glass[4])

    # Arched iron helmet brim lifted back above the round loaf (x=2..29, y=7..13)
    for x in range(2, 30):
        dx = (x - 15.5) / 13.5
        arch = int(round(3.3 * dx * dx))
        yt = 7 + arch
        if x in (2, 29):
            put(img, x, yt + 1, steel[0])
            put(img, x, yt + 2, steel[0])
            continue
        # Top weld seam of flared brim
        put(img, x, yt, steel[0] if x in (3, 4, 27, 28) else steel[1])
        # Gleaming upper face of flared iron brim
        if x <= 14:
            top_c = steel[6]
        elif x <= 21:
            top_c = steel[5]
        else:
            top_c = steel[4]
        put(img, x, yt + 1, steel[0] if x in (3, 28) else top_c)
        # Shaded dark underside of lifted brim
        put(img, x, yt + 2, steel[0] if x in (3, 28) else steel[1])
        # Crisp bottom rim outline of brim
        put(img, x, yt + 3, steel[0])
        # Cast shadow from overhanging brim directly onto the top of the bread loaf
        if (x, yt + 4) in loaf_pixels:
            put(img, x, yt + 4, orange[1])
        if 10 <= x <= 21 and (x, yt + 5) in loaf_pixels:
            if img.getpixel((x, yt + 5)) in (cedar[5], orange[4]):
                put(img, x, yt + 5, cedar[3])

    return img


def draw_cave_moss_flask_cache():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    foliage = PAL["foliage"]
    orange = PAL["orange"]
    straw = PAL["straw"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under moss cushion and jutting canteen shoulder
    fill_ellipse(img, 11.8, 27.2, 10.2, 2.1, ink[0])
    hline(img, 5, 19, 29, asphalt[0])
    fill_ellipse(img, 21.2, 23.8, 4.2, 1.4, ink[0])

    # 2. Cushion of bright cave moss (3/4 top tufts y=4..17 + thick front cushion y=17..27)
    top_puffs = [
        (8.5, 8.5, 5.5, 4.2),
        (14.8, 8.8, 5.2, 4.0),
        (5.8, 12.8, 4.6, 4.2),
        (11.8, 13.0, 5.8, 4.5),
        (17.2, 13.2, 4.5, 4.0),
        (6.8, 16.5, 5.0, 3.6),
        (13.0, 16.8, 5.5, 3.6),
    ]
    front_puffs = [
        (5.8, 20.5, 4.6, 5.2),
        (11.8, 21.2, 5.8, 5.4),
        (17.2, 20.5, 4.6, 4.8),
    ]

    moss_mask = set()
    for y in range(3, 28):
        for x in range(1, 23):
            for cx, cy, rx, ry in top_puffs + front_puffs:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    moss_mask.add((x, y))
                    break

    for x, y in moss_mask:
        is_border = any(
            (x + dx, y + dy) not in moss_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            put(img, x, y, foliage[0])
            continue

        if y <= 17:
            # Top plane of moss cushion: bright bumpy cave-moss tufts lit from top-left
            best_val = -9.0
            for cx, cy, rx, ry in top_puffs:
                d = math.hypot((x - cx) / rx, (y - cy) / ry)
                if d <= 1.05:
                    ld = math.hypot((x - (cx - 1.4)) / rx, (y - (cy - 1.3)) / ry)
                    val = (1.05 - d) * 1.4 - ld * 0.75
                    if val > best_val:
                        best_val = val
            if best_val > 0.62:
                c = foliage[6]
            elif best_val > 0.30:
                c = foliage[5]
            elif best_val > -0.02:
                c = foliage[4]
            else:
                c = foliage[3]
        else:
            # Front overhang face of moss cushion: deeper 3/4 vertical volume
            best_val = -9.0
            for cx, cy, rx, ry in front_puffs:
                d = math.hypot((x - cx) / rx, (y - cy) / ry)
                if d <= 1.05:
                    ld = math.hypot((x - (cx - 1.2)) / rx, (y - (cy - 1.8)) / ry)
                    val = (1.05 - d) * 1.2 - ld * 0.85
                    if val > best_val:
                        best_val = val
            if y >= 25:
                c = foliage[1]
            elif best_val > 0.38 and y <= 21:
                c = foliage[4]
            elif best_val > 0.05:
                c = foliage[3]
            elif best_val > -0.32:
                c = foliage[2]
            else:
                c = foliage[1]
        put(img, x, y, c)

    # 3. Flat copper canteen jutting out on the right side (x=12..30, y=7..23)
    canteen_pixels = set()

    # 3a. Extruded front/side thickness wall of the flat canteen (y=13..23)
    wall_mask = set()
    for y in range(12, 24):
        for x in range(12, 26):
            for cy_off in (13.6, 15.0, 16.4, 17.5):
                dx = (x - 18.5) / 6.7
                dy = (y - cy_off) / 5.1
                if dx * dx + dy * dy <= 1.0:
                    wall_mask.add((x, y))
                    break

    for x, y in wall_mask:
        canteen_pixels.add((x, y))
        is_border = any(
            (x + dx, y + dy) not in wall_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            put(img, x, y, orange[0])
        else:
            if x <= 17:
                put(img, x, y, orange[3] if y <= 19 else orange[2])
            elif x <= 21:
                put(img, x, y, orange[2])
            else:
                put(img, x, y, orange[1])

    # 3b. Flat circular/oval top plane & broad rounded shoulder (cx=18.5, cy=13.5)
    top_mask = set()
    for y in range(8, 20):
        for x in range(12, 26):
            dx = (x - 18.5) / 6.7
            dy = (y - 13.5) / 5.1
            if dx * dx + dy * dy <= 1.0:
                top_mask.add((x, y))

    for x, y in top_mask:
        canteen_pixels.add((x, y))
        on_outer = any(
            (x + dx, y + dy) not in wall_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if on_outer:
            put(img, x, y, orange[0])
            continue

        on_front_bevel = (x, y + 1) not in top_mask
        rd = math.hypot((x - 18.5) / 3.8, (y - 13.5) / 2.7)

        if on_front_bevel:
            c = orange[4] if x <= 20 else orange[3]
        elif 0.78 <= rd <= 1.08:
            # Stamped concentric ring on flat copper canteen face
            c = orange[5] if (x + y <= 32) else orange[4]
        elif 0.56 <= rd < 0.78:
            c = orange[2] if (x + y <= 31) else orange[3]
        else:
            if y <= 10 and 16 <= x <= 22:
                c = orange[5]
            elif x + y <= 32:
                c = orange[4]
            else:
                c = orange[3]
        put(img, x, y, c)

    # Small copper strap lugs on upper and lower broad shoulder
    hline(img, 20, 22, 7, orange[0])
    put(img, 20, 8, orange[0])
    put(img, 21, 8, orange[5])
    put(img, 22, 8, orange[0])

    put(img, 20, 22, orange[0])
    put(img, 21, 22, orange[3])
    put(img, 22, 22, orange[0])
    hline(img, 20, 22, 23, orange[0])

    # 3c. Short copper neck with flared lip ring jutting from broad shoulder (x=24..27, y=11..18)
    for nx in (24, 25):
        put(img, nx, 12, orange[0])
        put(img, nx, 13, orange[5])
        put(img, nx, 14, orange[4])
        put(img, nx, 15, orange[3])
        put(img, nx, 16, orange[1])
        put(img, nx, 17, orange[0])
        for ny in range(12, 18):
            canteen_pixels.add((nx, ny))

    # Rolled copper neck collar at x=26 (y=11..18)
    collar_cols = [
        (11, orange[0]),
        (12, orange[5]),
        (13, orange[5]),
        (14, orange[4]),
        (15, orange[3]),
        (16, orange[2]),
        (17, orange[1]),
        (18, orange[0]),
    ]
    for ny, col in collar_cols:
        put(img, 26, ny, col)
        canteen_pixels.add((26, ny))

    # 3d. Porous cork stopper jutting out of the short neck (x=27..30, y=12..17)
    hline(img, 27, 29, 12, straw[0])
    hline(img, 27, 29, 17, straw[0])
    vline(img, 30, 13, 16, straw[0])

    put(img, 27, 13, straw[4])
    put(img, 28, 13, straw[5])
    put(img, 29, 13, straw[5])

    put(img, 27, 14, straw[3])
    put(img, 28, 14, straw[1])  # cork pore texture
    put(img, 29, 14, straw[4])

    put(img, 27, 15, straw[2])
    put(img, 28, 15, straw[3])
    put(img, 29, 15, straw[3])

    put(img, 27, 16, straw[1])
    put(img, 28, 16, straw[1])
    put(img, 29, 16, straw[2])

    # 4. Overlapping cave-moss tufts swallowing the left half of the copper canteen
    over_puffs = [
        (14.5, 9.2, 3.6, 2.7),
        (13.2, 13.4, 3.8, 3.1),
        (14.2, 17.4, 3.6, 2.8),
        (15.2, 21.0, 3.8, 2.8),
    ]
    over_mask = set()
    for y in range(6, 25):
        for x in range(9, 20):
            for cx, cy, rx, ry in over_puffs:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    over_mask.add((x, y))
                    break

    for x, y in over_mask:
        # Outline only along the right/outer lip where moss creeps over the copper flask
        touches_outside = any(
            (x + dx, y + dy) not in over_mask and (x + dx, y + dy) not in moss_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        on_copper_edge = (x + 1, y) not in over_mask and (x + 1, y) in canteen_pixels
        if touches_outside or on_copper_edge:
            put(img, x, y, foliage[0])
            if on_copper_edge and (x + 1, y) in top_mask:
                put(img, x + 1, y, orange[2])
            continue

        best_val = -9.0
        for cx, cy, rx, ry in over_puffs:
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if d <= 1.05:
                ld = math.hypot((x - (cx - 1.1)) / rx, (y - (cy - 1.1)) / ry)
                val = (1.05 - d) * 1.4 - ld * 0.75
                if val > best_val:
                    best_val = val
        if y >= 19:
            c = foliage[4] if best_val > 0.35 else (foliage[3] if best_val > 0.0 else foliage[2])
        else:
            if best_val > 0.52:
                c = foliage[6]
            elif best_val > 0.20:
                c = foliage[5]
            elif best_val > -0.10:
                c = foliage[4]
            else:
                c = foliage[3]
        put(img, x, y, c)

    # Crisp glowing cave-moss spore highlights & deep tuft crevices for 1x texture
    for hx, hy, hcol in (
        (7, 6, foliage[6]), (8, 6, foliage[6]), (13, 6, foliage[6]),
        (4, 11, foliage[6]), (5, 11, foliage[5]), (10, 11, foliage[6]),
        (13, 8, foliage[6]), (12, 12, foliage[6]), (6, 15, foliage[5]),
        (13, 16, foliage[5]), (10, 10, foliage[2]), (8, 14, foliage[2]),
        (11, 18, foliage[1]), (7, 22, foliage[1]), (13, 23, foliage[1]),
    ):
        if img.getpixel((hx, hy))[3] == 255 and img.getpixel((hx, hy)) != foliage[0]:
            put(img, hx, hy, hcol)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cavern-echo-chair", (32, 48), draw_cavern_echo_chair()),
        ("fa-miners-helmet-lunch-box", (32, 32), draw_miners_helmet_lunch_box()),
        ("fa-cave-moss-flask-cache", (32, 32), draw_cave_moss_flask_cache()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()