import math
import os
import random
import sys
from PIL import Image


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


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, color)


def draw_acorn_pendulum_rocker():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    birch = PAL["cedar"]
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    soil = PAL["soil"]
    leaf = PAL["foliage"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadows under runners and suspended acorn
    hline(img, 4, 8, 27, pave[0])
    hline(img, 5, 7, 28, pave[0])
    put(img, 6, 27, ink[0])

    hline(img, 13, 27, 25, pave[0])
    hline(img, 11, 28, 26, pave[0])
    hline(img, 14, 25, 26, ink[0])
    hline(img, 10, 29, 28, pave[0])
    hline(img, 12, 27, 29, pave[0])
    hline(img, 14, 25, 29, ink[0])
    hline(img, 14, 25, 30, pave[0])
    hline(img, 16, 23, 30, ink[0])

    # 2. Far rounded birch runner (shifted higher for 3/4 depth)
    for x in range(11, 30):
        dx = (x - 20.0) / 9.0
        y_top = 20 + int(round(2.4 * max(0.0, 1.0 - dx * dx)))
        put(img, x, y_top, birch[0])
        put(img, x, y_top + 1, birch[4] if x < 24 else birch[3])
        put(img, x, y_top + 2, birch[2])
        put(img, x, y_top + 3, birch[0])
    # Far runner curled tips
    put(img, 10, 19, birch[0])
    put(img, 10, 20, birch[4])
    put(img, 10, 21, birch[0])
    put(img, 30, 20, birch[0])
    put(img, 30, 21, birch[0])

    # Birch cross-stretchers connecting far runner to near runner
    for sx in (14, 24):
        for y in range(22, 27):
            put(img, sx, y, birch[0])
            put(img, sx + 1, y, birch[4])
            put(img, sx + 2, y, birch[2])
            put(img, sx + 3, y, birch[0])

    # Far rear/front short support struts
    for sx in (15, 24):
        for y in range(19, 23):
            put(img, sx, y, birch[0])
            put(img, sx + 1, y, birch[2])
            put(img, sx + 2, y, birch[0])

    # 3. Birch pendulum bracket arm jutting behind the seat back
    hline(img, 7, 12, 9, birch[0])
    hline(img, 7, 12, 10, birch[5])
    hline(img, 8, 12, 11, birch[4])
    hline(img, 9, 12, 12, birch[3])
    hline(img, 9, 12, 13, birch[2])
    hline(img, 9, 12, 14, birch[0])
    put(img, 6, 9, dwood[0])
    put(img, 6, 10, dwood[4])
    put(img, 7, 11, birch[0])
    put(img, 8, 12, birch[0])

    # 4. Heavy acorn counterweight jutting behind the back (x=2..10, y=9..23)
    # Acorn stem into bracket
    put(img, 6, 8, dwood[0])
    put(img, 7, 8, dwood[0])
    put(img, 7, 9, dwood[4])

    # Scaly acorn cap (cupule) - top plane + textured dome
    hline(img, 4, 8, 10, dwood[0])
    cap_rows = [
        (11, 3, [dwood[0], soil[4], dwood[4], soil[4], dwood[3], dwood[2], dwood[0]]),
        (12, 2, [dwood[0], soil[4], dwood[3], soil[3], dwood[5], dwood[2], dwood[3], dwood[1], dwood[0]]),
        (13, 2, [dwood[0], dwood[4], soil[3], dwood[2], dwood[4], dwood[2], dwood[1], dwood[2], dwood[0]]),
        (14, 2, [dwood[0], dwood[0], dwood[2], dwood[0], dwood[3], dwood[0], dwood[1], dwood[0], dwood[0]]),
    ]
    for y, x_start, row in cap_rows:
        for i, c in enumerate(row):
            put(img, x_start + i, y, c)

    # Heavy glossy acorn nut body
    nut_rows = [
        (15, 2, [wood[0], wood[5], wood[6], wood[5], wood[4], wood[4], wood[3], wood[2], wood[0]]),
        (16, 2, [wood[0], wood[5], wood[6], wood[6], wood[5], wood[4], wood[3], wood[1], wood[0]]),
        (17, 2, [wood[0], wood[4], wood[5], wood[5], wood[4], wood[3], wood[2], wood[1], wood[0]]),
        (18, 2, [wood[0], wood[4], wood[5], wood[4], wood[3], wood[3], wood[2], wood[1], wood[0]]),
        (19, 3, [wood[0], wood[4], wood[4], wood[3], wood[2], wood[1], wood[0]]),
        (20, 3, [wood[0], wood[3], wood[3], wood[2], wood[1], wood[1], wood[0]]),
        (21, 4, [wood[0], wood[3], wood[2], wood[1], wood[0]]),
        (22, 5, [wood[0], wood[2], wood[0]]),
        (23, 6, [wood[0]]),
    ]
    for y, x_start, row in nut_rows:
        for i, c in enumerate(row):
            put(img, x_start + i, y, c)

    # 5. Low birch infant seat: far armrest & inner scooped basin
    hline(img, 15, 24, 8, birch[0])
    hline(img, 15, 24, 9, birch[5])
    put(img, 25, 9, birch[0])
    hline(img, 15, 24, 10, birch[3])
    put(img, 25, 10, birch[0])
    hline(img, 15, 24, 11, birch[2])
    put(img, 25, 11, birch[0])

    # Cozy cream infant seat cushion (clearly visible 3/4 top plane inside seat)
    rect(img, 15, 12, 25, 16, cream[5])
    rect(img, 16, 12, 21, 14, cream[6])
    rect(img, 22, 14, 25, 16, cream[4])
    hline(img, 15, 24, 12, cream[4])
    vline(img, 25, 13, 16, cream[3])
    vline(img, 26, 13, 17, cream[0])

    # High curved birch backrest (left side of seat, showing thick 3/4 top plane)
    back_rows = [
        (4, 13, [birch[0], birch[0], birch[0]]),
        (5, 12, [birch[0], birch[6], birch[6], birch[5], birch[0]]),
        (6, 11, [birch[0], birch[6], birch[6], birch[5], birch[5], birch[0]]),
        (7, 11, [birch[0], birch[6], birch[5], birch[5], birch[4], birch[3], birch[0]]),
        (8, 11, [birch[0], birch[5], birch[5], birch[4], birch[4], birch[3], birch[0]]),
        (9, 11, [birch[0], birch[5], birch[4], birch[4], birch[3], birch[2]]),
        (10, 11, [birch[0], birch[5], birch[4], birch[4], birch[3], birch[2]]),
        (11, 11, [birch[0], birch[5], birch[4], birch[4], birch[3], birch[3]]),
        (12, 11, [birch[0], birch[5], birch[4], birch[4], birch[3]]),
        (13, 11, [birch[0], birch[5], birch[4], birch[4], birch[3]]),
        (14, 11, [birch[0], birch[5], birch[4], birch[4], birch[4]]),
        (15, 11, [birch[0], birch[4], birch[4], birch[5]]),
        (16, 11, [birch[0], birch[4], birch[4], birch[5]]),
        (17, 11, [birch[0], birch[3], birch[4], birch[4]]),
        (18, 12, [birch[0], birch[3], birch[4]]),
    ]
    for y, x_start, row in back_rows:
        for i, c in enumerate(row):
            put(img, x_start + i, y, c)

    # 6. Fixed green safety bar arching across seat front + center T-bar post
    # Far anchor & arching top rail (cream seat cushion stays visible inside!)
    bar_pixels = [
        (8, 22, [leaf[0], leaf[0], leaf[0]]),
        (9, 21, [leaf[0], leaf[5], leaf[6], leaf[5], leaf[0], leaf[0]]),
        (10, 22, [leaf[0], leaf[3], leaf[5], leaf[6], leaf[5], leaf[0]]),
        (11, 24, [leaf[0], leaf[4], leaf[6], leaf[5], leaf[0]]),
        (12, 25, [leaf[0], leaf[6], leaf[5], leaf[3], leaf[0]]),
        (13, 23, [leaf[0], leaf[5], leaf[6], leaf[5], leaf[4], leaf[2], leaf[0]]),
        (14, 21, [leaf[0], leaf[5], leaf[6], leaf[4], leaf[0], leaf[4], leaf[3], leaf[0]]),
        (15, 20, [leaf[0], leaf[5], leaf[4], leaf[2], leaf[0], leaf[4], leaf[2], leaf[0]]),
    ]
    for y, x_start, row in bar_pixels:
        for i, c in enumerate(row):
            put(img, x_start + i, y, c)
    # Fixed center T-post going down to front seat lip
    for y in (16, 17):
        put(img, 25, y, leaf[0])
        put(img, 26, y, leaf[4] if y == 16 else leaf[3])
        put(img, 27, y, leaf[2])
        put(img, 28, y, leaf[0])

    # 7. Near birch armrest & sculpted front face of the low birch seat
    hline(img, 14, 19, 15, birch[0])
    hline(img, 14, 22, 16, birch[6])
    put(img, 23, 16, birch[5])
    put(img, 24, 16, birch[0])

    # Front lip under safety T-bar
    hline(img, 23, 27, 17, birch[5])
    put(img, 25, 17, leaf[0])
    put(img, 26, 17, leaf[3])
    put(img, 27, 17, leaf[0])
    put(img, 27, 18, birch[0])

    # Solid sculpted birch front face (y=17..21)
    for x in range(13, 27):
        if x < 17:
            c_top, c_mid, c_bot = birch[5], birch[4], birch[3]
        elif x < 23:
            c_top, c_mid, c_bot = birch[4], birch[3], birch[2]
        else:
            c_top, c_mid, c_bot = birch[3], birch[2], birch[1]
        if x < 23:
            put(img, x, 17, c_top)
        put(img, x, 18, c_top if x >= 23 else c_mid)
        put(img, x, 19, c_mid)
        put(img, x, 20, c_bot)
        put(img, x, 21, birch[0])
    put(img, 12, 18, birch[0])
    put(img, 12, 19, birch[0])
    put(img, 12, 20, birch[0])
    put(img, 27, 19, birch[0])
    put(img, 27, 20, birch[0])
    # Subtle wood grain highlight on front apron
    hline(img, 16, 21, 18, birch[4])
    hline(img, 17, 22, 19, birch[2])

    # 8. Near support struts & near rounded birch runner
    for sx in (14, 23):
        for y in range(21, 26):
            put(img, sx, y, birch[0])
            put(img, sx + 1, y, birch[5] if sx == 14 else birch[4])
            put(img, sx + 2, y, birch[3] if sx == 14 else birch[2])
            put(img, sx + 3, y, birch[0])

    for x in range(9, 30):
        dx = (x - 19.5) / 10.0
        y_top = 24 + int(round(2.4 * max(0.0, 1.0 - dx * dx)))
        put(img, x, y_top, birch[0])
        top_shade = birch[6] if x < 16 else (birch[5] if x < 25 else birch[4])
        mid_shade = birch[4] if x < 17 else (birch[3] if x < 25 else birch[2])
        put(img, x, y_top + 1, top_shade)
        put(img, x, y_top + 2, mid_shade)
        put(img, x, y_top + 3, birch[0])

    # Elven curled scroll ends on near runner
    put(img, 8, 22, birch[0])
    put(img, 9, 22, birch[0])
    put(img, 8, 23, birch[0])
    put(img, 9, 23, birch[6])
    put(img, 10, 23, birch[0])
    put(img, 8, 24, birch[0])
    put(img, 9, 24, birch[5])
    put(img, 8, 25, birch[0])

    put(img, 29, 23, birch[0])
    put(img, 30, 23, birch[0])
    put(img, 29, 24, birch[4])
    put(img, 30, 24, birch[0])
    put(img, 30, 25, birch[0])

    return img


def draw_round_wheel(img, x0, y0, wood, birch):
    # 6x6 crisp pixel-art round wooden wheel with 3D rim shade and birch axle hub
    rows = [
        (0, 2, [wood[0], wood[0]]),
        (1, 1, [wood[0], wood[6], wood[5], wood[0], wood[0]]),
        (2, 0, [wood[0], wood[6], wood[5], wood[4], wood[2], wood[0]]),
        (3, 0, [wood[0], wood[5], birch[6], wood[3], wood[2], wood[0]]),
        (4, 1, [wood[0], wood[3], wood[2], wood[1], wood[0]]),
        (5, 2, [wood[0], wood[0]]),
    ]
    for dy, dx_off, cols in rows:
        for i, c in enumerate(cols):
            put(img, x0 + dx_off + i, y0 + dy, c)


def draw_vine_hoop_walker():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    leaf = PAL["foliage"]
    cream = PAL["cream"]
    birch = PAL["cedar"]
    wood = PAL["wood"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadows under the 3 wheels and central walker frame
    for wx, wy in ((3, 23), (23, 23), (13, 28)):
        hline(img, wx - 1, wx + 6, wy, pave[0])
        hline(img, wx, wx + 5, wy + 1, pave[0])
        hline(img, wx + 1, wx + 4, wy, ink[0])
        hline(img, wx + 1, wx + 4, wy + 1, ink[0])
    hline(img, 11, 20, 24, pave[0])
    hline(img, 13, 18, 25, pave[0])

    # 2. Precompute thick open oval green vine waist ring (cx=15.5, cy=8.5)
    # Drawn in two halves (back half y<=9, front half y>=10) so the cream sling
    # seat nests cleanly inside and under the open oval ring.
    vine_mask = set()
    for y in range(2, 16):
        for x in range(3, 29):
            dx = x - 15.5
            dy = y - 8.5
            d_out = (dx / 12.2) ** 2 + (dy / 6.0) ** 2
            d_in = (dx / 8.3) ** 2 + ((y - 8.3) / 3.0) ** 2
            if d_out <= 1.0 and d_in >= 1.0:
                vine_mask.add((x, y))

    def render_vine_pixel(x, y):
        is_edge = any(
            (x + nx, y + ny) not in vine_mask
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, leaf[0])
            return
        # 3D tube lighting (top-left bright) + braided vine twist ridges
        twist = (x + 2 * y) % 5
        top_neighbor_out = (x, y - 2) not in vine_mask
        bot_neighbor_out = (x, y + 2) not in vine_mask
        if twist == 0:
            c = leaf[2] if y > 9 else leaf[3]
        elif top_neighbor_out and x < 21:
            c = leaf[6] if x < 14 else leaf[5]
        elif bot_neighbor_out or x > 23:
            c = leaf[2]
        else:
            c = leaf[5] if x < 16 else leaf[4]
        put(img, x, y, c)

    # Render back half of green vine hoop (y <= 9)
    for x, y in sorted(vine_mask):
        if y <= 9:
            render_vine_pixel(x, y)

    # Small sprouting vine leaves on back-left & back-right of hoop
    leaf_left = [
        (3, 4, leaf[0]), (4, 4, leaf[0]),
        (2, 5, leaf[0]), (3, 5, leaf[6]), (4, 5, leaf[5]), (5, 5, leaf[0]),
        (3, 6, leaf[0]), (4, 6, leaf[4]),
    ]
    leaf_right = [
        (27, 4, leaf[0]), (28, 4, leaf[0]),
        (26, 5, leaf[0]), (27, 5, leaf[5]), (28, 5, leaf[4]), (29, 5, leaf[0]),
        (27, 6, leaf[3]), (28, 6, leaf[0]),
    ]
    for lx, ly, lc in leaf_left + leaf_right:
        put(img, lx, ly, lc)

    # 3. Back-left and back-right round wooden wheels + short birch legs
    draw_round_wheel(img, 3, 18, wood, birch)
    draw_round_wheel(img, 23, 18, wood, birch)

    # Back-left short birch leg (x=4..7, y=11..19)
    for y in range(11, 19):
        put(img, 4, y, birch[0])
        put(img, 5, y, birch[6] if y < 15 else birch[5])
        put(img, 6, y, birch[4] if y < 15 else birch[3])
        put(img, 7, y, birch[0])

    # Back-right short birch leg (x=24..27, y=11..19)
    for y in range(11, 19):
        put(img, 24, y, birch[0])
        put(img, 25, y, birch[5] if y < 15 else birch[4])
        put(img, 26, y, birch[3] if y < 15 else birch[2])
        put(img, 27, y, birch[0])

    # 4. Cream sling seat (suspended inside the open oval ring + pouch hanging below)
    # Note: x=8..9 and x=22..23 inside the oval hole stay transparent (alpha=0)
    # so the open oval waist ring clearly shows open air around the suspended sling!
    # Rear cream suspension straps wrapping over the back vine bar
    for sx in (11, 18):
        hline(img, sx, sx + 2, 3, cream[0])
        put(img, sx, 4, cream[0])
        put(img, sx + 1, 4, cream[6] if sx == 11 else cream[5])
        put(img, sx + 2, 4, cream[0])
        put(img, sx, 5, cream[0])
        put(img, sx + 1, 5, cream[5] if sx == 11 else cream[4])
        put(img, sx + 2, 5, cream[0])
        put(img, sx, 6, cream[0])
        put(img, sx + 1, 6, cream[3])
        put(img, sx + 2, 6, cream[0])

    # Upper scooped cream hammock bowl visible through the open oval ring (y=7..11)
    hline(img, 11, 20, 7, cream[0])
    put(img, 12, 7, cream[3])
    put(img, 19, 7, cream[2])
    for y in range(8, 12):
        put(img, 10, y, cream[0])
        for x in range(11, 21):
            if y == 8:
                c = cream[3] if x < 16 else cream[2]
            elif y == 9:
                c = cream[4] if x < 17 else cream[3]
            else:
                c = cream[5] if x < 17 else cream[4]
            put(img, x, y, c)
        put(img, 21, y, cream[0])
    # Center stitched seam inside sling seat bowl
    vline(img, 15, 8, 11, cream[3])
    vline(img, 16, 9, 11, cream[4])

    # Lower cream sling seat saddle pouch hanging below front vine bar (y=14..20)
    sling_rows = [
        (14, 9, [cream[0]] + [cream[4]] * 12 + [cream[0]]),
        (15, 9, [cream[0], cream[5], cream[6], cream[5], cream[4], cream[4], cream[4], cream[4], cream[4], cream[4], cream[3], cream[3], cream[2], cream[0]]),
        (16, 9, [cream[0], cream[5], cream[6], cream[5], cream[5], cream[4], cream[4], cream[4], cream[3], cream[4], cream[3], cream[2], cream[2], cream[0]]),
        (17, 9, [cream[0], cream[1], cream[2], cream[0], cream[5], cream[4], cream[4], cream[4], cream[3], cream[3], cream[0], cream[1], cream[1], cream[0]]),
        (18, 10, [cream[0], cream[1], cream[0], cream[4], cream[4], cream[3], cream[3], cream[3], cream[2], cream[0], cream[1], cream[0]]),
        (19, 12, [cream[0], cream[3], cream[4], cream[3], cream[3], cream[2], cream[2], cream[0]]),
        (20, 13, [cream[0]] * 6),
    ]
    for y, x_start, row in sling_rows:
        for i, c in enumerate(row):
            put(img, x_start + i, y, c)

    # 5. Front half of the thick green vine waist ring (y >= 10)
    for x, y in sorted(vine_mask):
        if y >= 10:
            render_vine_pixel(x, y)

    # Front cream sling straps wrapping cleanly around the front green vine bar
    for sx in (10, 19):
        hline(img, sx, sx + 2, 11, cream[0])
        for y in (12, 13, 14):
            put(img, sx, y, cream[0])
            put(img, sx + 1, y, cream[6] if (y == 12 and sx == 10) else (cream[5] if y <= 13 else cream[3]))
            put(img, sx + 2, y, cream[0])
        hline(img, sx, sx + 2, 15, cream[0])

    # 6. Front-center short birch leg & round wooden wheel
    draw_round_wheel(img, 13, 24, wood, birch)
    for y in range(15, 25):
        put(img, 14, y, birch[0])
        put(img, 15, y, birch[6] if y < 20 else birch[5])
        put(img, 16, y, birch[4] if y < 20 else birch[3])
        put(img, 17, y, birch[0])
    hline(img, 14, 17, 15, birch[0])

    return img


def draw_tulip_end_board(img, x0, pink, leaf, birch):
    # Solid 12x28 carved tulip end board (lx=0..11, y=2..29) in strict 3/4 top-down:
    # Tall pink outer petals rise to y=2 with 3-4px bright 3/4 top thickness planes,
    # cupping a center inner petal, green leaf calyx, and splayed birch stand foot.
    p = pink
    f = leaf
    b = birch

    tulip_rows = [
        # Tall outer petal tips & 3/4 top bevel planes (y=2..6)
        (2,  [None, p[0], p[0], None, None, None, None, None, None, p[0], p[0], None]),
        (3,  [p[0], p[5], p[5], p[0], None, None, None, None, p[0], p[5], p[4], p[0]]),
        (4,  [p[0], p[5], p[5], p[4], p[0], p[0], p[0], p[0], p[5], p[5], p[4], p[0]]),
        (5,  [p[0], p[5], p[4], p[4], p[0], p[5], p[4], p[0], p[4], p[4], p[3], p[0]]),
        (6,  [p[0], p[4], p[4], p[3], p[0], p[5], p[4], p[0], p[4], p[3], p[3], p[0]]),
        # Front sculpted tulip blossom body with outer petal overlap grooves (y=7..18)
        (7,  [p[0], p[4], p[3], p[3], p[1], p[4], p[3], p[1], p[3], p[3], p[2], p[0]]),
        (8,  [p[0], p[4], p[3], p[3], p[1], p[3], p[3], p[1], p[3], p[3], p[2], p[0]]),
        (9,  [p[0], p[4], p[4], p[3], p[1], p[3], p[2], p[1], p[3], p[2], p[2], p[0]]),
        (10, [p[0], p[4], p[3], p[3], p[1], p[3], p[2], p[1], p[3], p[2], p[2], p[0]]),
        (11, [p[0], p[4], p[3], p[3], p[1], p[3], p[2], p[1], p[3], p[2], p[1], p[0]]),
        (12, [p[0], p[3], p[3], p[2], p[1], p[2], p[2], p[1], p[3], p[2], p[1], p[0]]),
        (13, [p[0], p[3], p[3], p[2], p[1], p[2], p[2], p[1], p[2], p[2], p[1], p[0]]),
        (14, [p[0], p[3], p[3], p[2], p[2], p[1], p[1], p[2], p[2], p[2], p[1], p[0]]),
        (15, [p[0], p[3], p[2], p[2], p[2], p[2], p[2], p[2], p[2], p[1], p[1], p[0]]),
        (16, [None, p[0], p[3], p[2], p[2], p[2], p[2], p[2], p[2], p[1], p[0], None]),
        (17, [None, p[0], f[0], p[2], p[2], p[1], p[1], p[2], p[1], f[0], p[0], None]),
        # Green leaf calyx cupping the bottom of the pink tulip board (y=18..23)
        (18, [None, f[0], f[6], f[0], p[2], p[1], p[1], p[1], f[0], f[5], f[0], None]),
        (19, [None, f[0], f[5], f[5], f[0], p[0], p[0], f[0], f[4], f[3], f[0], None]),
        (20, [None, None, f[0], f[5], f[4], f[4], f[3], f[3], f[3], f[0], None, None]),
        (21, [None, None, f[0], f[4], f[4], f[3], f[3], f[2], f[2], f[0], None, None]),
        (22, [None, None, None, f[0], f[4], f[3], f[2], f[2], f[0], None, None, None]),
        (23, [None, b[0], b[0], f[0], f[3], f[2], f[2], f[1], f[0], b[0], b[0], None]),
        # Solid splayed birch stand foot with 3/4 top ledge & arch cutout (y=24..29)
        (24, [b[0], b[6], b[5], b[5], f[0], f[0], f[0], f[0], b[5], b[4], b[4], b[0]]),
        (25, [b[0], b[6], b[5], b[5], b[5], b[5], b[4], b[4], b[4], b[4], b[3], b[0]]),
        (26, [b[0], b[4], b[4], b[4], b[3], b[3], b[3], b[3], b[3], b[2], b[2], b[0]]),
        (27, [b[0], b[4], b[3], b[3], b[0], b[0], b[0], b[0], b[3], b[2], b[1], b[0]]),
        (28, [b[0], b[3], b[2], b[2], b[0], None, None, b[0], b[2], b[1], b[1], b[0]]),
        (29, [None, b[0], b[0], b[0], None, None, None, None, b[0], b[0], b[0], None]),
    ]
    for y, row in tulip_rows:
        for lx, c in enumerate(row):
            if c is not None:
                put(img, x0 + lx, y, c)


def draw_tulip_quilt_rack():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    pink = PAL["pink"]
    leaf = PAL["foliage"]
    birch = PAL["cedar"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadows under both tulip end boards and hanging quilt
    hline(img, 2, 14, 28, pave[0])
    hline(img, 1, 14, 29, pave[0])
    hline(img, 2, 13, 30, pave[0])
    hline(img, 3, 12, 29, ink[0])
    hline(img, 3, 11, 30, ink[0])

    hline(img, 33, 45, 28, pave[0])
    hline(img, 33, 46, 29, pave[0])
    hline(img, 34, 45, 30, pave[0])
    hline(img, 35, 44, 29, ink[0])
    hline(img, 36, 44, 30, ink[0])

    hline(img, 14, 33, 28, pave[0])
    hline(img, 15, 32, 29, pave[0])
    hline(img, 17, 30, 28, ink[0])

    # 2. Two solid tulip-shaped end boards (left x=2..13, right x=34..45)
    # Their pink outer petals rise up to y=2, high above the low rail and quilt!
    draw_tulip_end_board(img, 2, pink, leaf, birch)
    draw_tulip_end_board(img, 34, pink, leaf, birch)

    # 3. Low birch rail supported between the two tulip end boards (x=12..35, y=14..18)
    hline(img, 12, 35, 14, birch[0])
    for x in range(12, 36):
        top_c = birch[6] if x < 20 else birch[5]
        mid_c = birch[4] if x < 24 else birch[3]
        bot_c = birch[2] if x not in (12, 35) else birch[1]
        put(img, x, 15, top_c)
        put(img, x, 16, mid_c)
        put(img, x, 17, bot_c)
    hline(img, 12, 35, 18, birch[0])
    # Turned wooden rail socket collars against the inner sides of both tulip boards
    vline(img, 12, 14, 18, birch[0])
    vline(img, 13, 15, 17, birch[5])
    vline(img, 34, 15, 17, birch[3])
    vline(img, 35, 14, 18, birch[0])

    # 4. Cream quilt folded over the center of the low rail (x=15..32, y=11..27)
    # 3/4 Top folded plane of the thick quilt (y=11..16, ~35% of quilt height)
    hline(img, 16, 31, 11, cream[0])
    put(img, 15, 12, cream[0])
    put(img, 32, 12, cream[0])
    for y in range(12, 16):
        put(img, 15, y, cream[0])
        for x in range(16, 32):
            if y == 12:
                c = cream[6] if x < 28 else cream[5]
            elif y in (13, 14):
                c = cream[6] if x < 25 else cream[5]
            else:
                c = cream[5] if x < 27 else cream[4]
            # Quilted stitch seams curving over the top fold every 4px
            if x in (19, 23, 27):
                c = cream[4] if y <= 13 else cream[3]
            put(img, x, y, c)
        put(img, 32, y, cream[0])

    # Front hanging quilted blanket face (y=16..24)
    for y in range(16, 25):
        put(img, 15, y, cream[0])
        for x in range(16, 32):
            # Base top-left to bottom-right shading across fabric
            base_idx = 5 if x < 22 else (4 if x < 28 else 3)
            if y >= 22:
                base_idx = max(2, base_idx - 1)
            c = cream[base_idx]

            # Quilted patchwork grid / puff highlights & stitch lines (y=16..22)
            if y < 23:
                gx = (x - 15) % 4
                gy = (y - 15) % 4
                if gx == 0 or gy == 0:
                    c = cream[max(2, base_idx - 1)]
                elif gx == 1 and gy == 1 and x < 29:
                    c = cream[min(6, base_idx + 1)]
            elif y == 23:
                # Classic quilted decorative hem stitch line
                c = cream[2] if (x % 2 == 0) else cream[3]
            elif y == 24:
                c = cream[4] if x < 26 else cream[3]

            put(img, x, y, c)
        put(img, 32, y, cream[0])

    # Scalloped front layer bottom outline (y=25)
    for x in range(15, 33):
        if x in (15, 32):
            put(img, x, 25, cream[0])
        elif (x - 16) % 4 in (1, 2):
            put(img, x, 25, cream[3] if x < 27 else cream[2])
            put(img, x, 26, cream[0])
        else:
            put(img, x, 25, cream[0])

    # Shaded rear half of the folded quilt peeking 2px below the front fold (y=26..27)
    put(img, 16, 26, cream[0])
    put(img, 31, 26, cream[0])
    for x in range(17, 31):
        if img.getpixel((x, 26))[3] == 0:
            put(img, x, 26, cream[2] if x < 25 else cream[1])
    hline(img, 16, 31, 27, cream[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-acorn-pendulum-rocker", (32, 32), draw_acorn_pendulum_rocker()),
        ("fa-elven-vine-hoop-walker", (32, 32), draw_vine_hoop_walker()),
        ("fa-elven-tulip-quilt-rack", (48, 32), draw_tulip_quilt_rack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()