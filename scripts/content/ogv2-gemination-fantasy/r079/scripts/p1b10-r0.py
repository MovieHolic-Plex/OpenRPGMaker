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


def hex_to_rgba(hex_str, alpha=255):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def stamp_grid(img, ox, oy, rows, legend):
    width = len(rows[0])
    for dy, row in enumerate(rows):
        if len(row) != width:
            raise ValueError(f"Row {dy} length mismatch: {len(row)} != {width}")
        for dx, ch in enumerate(row):
            if ch != ".":
                put_px(img, ox + dx, oy + dy, legend[ch])


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_breadfruit_sapling_hamper():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cedar = RAMPS["cedar"]
    wood = RAMPS["wood"]
    soil = RAMPS["soil"]
    straw = RAMPS["straw"]
    cream = RAMPS["cream"]
    foliage = RAMPS["foliage"]
    moss = RAMPS["moss"]
    pavement = RAMPS["pavement"]
    asphalt = RAMPS["asphalt"]

    # Soft opaque contact shadow under the hamper
    draw.rectangle([6, 46, 25, 46], fill=pavement[0])
    draw.rectangle([4, 45, 27, 45], fill=pavement[0])
    draw.rectangle([6, 45, 25, 45], fill=asphalt[0])
    put_px(img, 4, 44, pavement[0])
    put_px(img, 27, 44, pavement[0])

    # Square wicker hamper front face (y=31..45, x=5..26)
    draw.rectangle([5, 31, 26, 44], fill=cedar[0])
    draw.rectangle([6, 45, 25, 45], fill=cedar[0])

    # Left and right corner vertical structural posts
    for y in range(32, 44):
        if y in (35, 39):
            put_px(img, 6, y, cedar[3])
            put_px(img, 7, y, cedar[1])
            put_px(img, 24, y, cedar[1])
            put_px(img, 25, y, cedar[0])
        else:
            put_px(img, 6, y, cedar[5] if y < 42 else cedar[4])
            put_px(img, 7, y, cedar[3])
            put_px(img, 24, y, cedar[2])
            put_px(img, 25, y, cedar[1])

    # Bottom braided base rail (y=43..44)
    for x in range(6, 26):
        twist = (x // 2) % 2
        if x < 16:
            put_px(img, x, 43, cedar[4] if twist == 0 else cedar[3])
            put_px(img, x, 44, cedar[2])
        else:
            put_px(img, x, 43, cedar[2] if twist == 0 else cedar[1])
            put_px(img, x, 44, cedar[1])

    # Woven wicker front basketwork (x=8..23, y=32..42)
    for x in range(8, 24):
        put_px(img, x, 32, cedar[1] if x < 16 else cedar[0])
    for y in range(33, 43):
        for x in range(8, 24):
            bx = (x - 8) // 2
            by = (y - 33) // 2
            dx = (x - 8) % 2
            dy = (y - 33) % 2
            lit_bias = 1 if x < 15 else (0 if x < 20 else -1)
            if (bx + by) % 2 == 0:
                idx = (4 if dy == 0 else 3) + lit_bias
            else:
                idx = (3 if dx == 0 else 2) + lit_bias
            idx = max(1, min(5, idx))
            put_px(img, x, y, cedar[idx])

    # Wide front rope grip cast shadow, cleats, and thick braided hemp rope
    rope_shadow = [
        (9, 37), (10, 37), (21, 37), (22, 37),
        (10, 38), (11, 39), (12, 39), (12, 40),
        (13, 40), (14, 40), (15, 40), (16, 40), (17, 40), (18, 40),
        (14, 41), (15, 41), (16, 41), (17, 41),
        (19, 39), (19, 40), (20, 39), (21, 38),
    ]
    for sx, sy in rope_shadow:
        put_px(img, sx, sy, cedar[0] if sy >= 40 else wood[0])

    # Rope mounting grommet knots on front face (x=8..10 and x=21..23)
    for kx, lit in ((8, True), (21, False)):
        draw.rectangle([kx, 34, kx + 2, 36], fill=wood[0])
        put_px(img, kx + 1, 35, wood[4] if lit else wood[3])
        put_px(img, kx + 2 if lit else kx + 1, 35, wood[2] if not lit else wood[3])
        put_px(img, kx + 1, 34, wood[3] if lit else wood[2])

    # Wide twisted rope grip spanning x=9..22 across front face
    rope_outline = [
        (11, 36), (12, 36), (13, 37), (14, 37), (15, 37),
        (16, 37), (17, 37), (18, 37), (19, 36), (20, 36),
        (9, 36), (22, 36),
    ]
    for rx, ry in rope_outline:
        put_px(img, rx, ry, straw[0])

    rope_pixels = [
        (9, 36, cream[5]), (10, 36, cream[6]), (10, 37, cream[3]),
        (11, 37, cream[6]), (11, 38, cream[4]),
        (12, 37, cream[4]), (12, 38, cream[5]),
        (13, 38, cream[6]), (13, 39, cream[3]),
        (14, 38, cream[5]), (14, 39, cream[4]),
        (15, 38, cream[3]), (15, 39, cream[5]),
        (16, 38, cream[6]), (16, 39, cream[3]),
        (17, 38, cream[4]), (17, 39, cream[4]),
        (18, 38, cream[5]), (18, 39, cream[2]),
        (19, 37, cream[5]), (19, 38, cream[3]),
        (20, 37, cream[3]), (20, 38, cream[2]),
        (21, 36, cream[4]), (21, 37, cream[2]), (22, 36, cream[2]),
    ]
    for rx, ry, col in rope_pixels:
        put_px(img, rx, ry, col)

    # Top 3/4 plane of square hamper (overhanging braided rim + rich potting soil, y=23..31)
    draw.rectangle([6, 23, 25, 23], fill=cedar[0])
    draw.rectangle([5, 24, 26, 30], fill=cedar[0])
    draw.rectangle([4, 25, 27, 30], fill=cedar[0])
    draw.rectangle([5, 31, 26, 31], fill=cedar[0])

    # Back rim (y=24..25)
    for x in range(6, 26):
        seg = (x // 2) % 2
        if x < 16:
            put_px(img, x, 24, cedar[5] if seg == 0 else cedar[4])
        else:
            put_px(img, x, 24, cedar[4] if seg == 0 else cedar[3])
        put_px(img, x, 25, cedar[2] if x < 16 else cedar[1])

    # Left & right side rims (y=25..29)
    for y in range(25, 30):
        seg = (y // 2) % 2
        put_px(img, 5, y, cedar[6] if seg == 0 else cedar[5])
        put_px(img, 6, y, cedar[4] if seg == 0 else cedar[3])
        put_px(img, 25, y, cedar[3] if seg == 0 else cedar[2])
        put_px(img, 26, y, cedar[2] if seg == 0 else cedar[1])

    # Front rolled wicker rim (y=29..30)
    for x in range(5, 27):
        seg = ((x + 1) // 2) % 2
        if x < 17:
            put_px(img, x, 29, cedar[6] if seg == 0 else cedar[5])
            put_px(img, x, 30, cedar[4] if seg == 0 else cedar[3])
        else:
            put_px(img, x, 29, cedar[4] if seg == 0 else cedar[3])
            put_px(img, x, 30, cedar[2] if seg == 0 else cedar[1])

    # Potting soil inside hamper top plane (x=7..24, y=25..28)
    draw.rectangle([7, 25, 24, 25], fill=soil[0])
    for y in range(26, 29):
        for x in range(7, 25):
            if x in (7, 8) or (y == 26 and x < 11):
                col = soil[0]
            elif (x + y * 3) % 5 == 0 and x < 19:
                col = soil[3]
            elif (x * 2 + y) % 4 == 0:
                col = soil[2]
            else:
                col = soil[1]
            put_px(img, x, y, col)
    for sx, sy in ((11, 27), (12, 26), (18, 27), (20, 26)):
        put_px(img, sx, sy, soil[3])
    put_px(img, 12, 27, soil[4])
    draw.rectangle([13, 27, 18, 28], fill=soil[0])

    # Woody sapling stem rising out of center of soil (y=15..27)
    put_px(img, 13, 27, wood[0])
    put_px(img, 14, 27, wood[4])
    put_px(img, 15, 27, wood[5])
    put_px(img, 16, 27, wood[3])
    put_px(img, 17, 27, wood[1])
    put_px(img, 18, 27, wood[0])
    for y in range(16, 27):
        put_px(img, 14, y, wood[0])
        put_px(img, 15, y, wood[4] if y in (20, 24) else wood[5])
        put_px(img, 16, y, wood[2] if y > 18 else wood[3])
        put_px(img, 17, y, wood[0])

    # Three deeply lobed breadfruit leaves
    leaf_legend = {
        "0": foliage[0],
        "1": foliage[1],
        "2": foliage[2],
        "3": foliage[3],
        "4": foliage[4],
        "5": foliage[5],
        "6": foliage[6],
        "v": straw[4],
        "m": moss[3],
    }

    top_leaf = [
        ".......00.......",
        "......0560......",
        "..00..05v40..00.",
        ".0560.05v30.0450",
        ".0565004v3004630",
        "..045654v3464320",
        "00.00354v343200.",
        "050..045v4320.00",
        "05600454v3430040",
        "04565543v3464430",
        ".0344432v334320.",
        "..000343v32200..",
        ".....034v320....",
        "......03v20.....",
        "......02v10.....",
    ]

    left_leaf = [
        "....00...00....",
        "...0560.0560...",
        "...0565005640..",
        ".00.0456545430.",
        "056005545443320",
        "06vvv655444320.",
        "045434vvv643220",
        ".00034434vvv320",
        "...04540343220.",
        "..05640.046320.",
        "..04530.046420.",
        "...0320..03420.",
        "....00...0320..",
        "..........00...",
    ]

    right_leaf = [
        "....00...00....",
        "...0540.0450...",
        "..05640046430..",
        ".04545643430.00",
        "034443443320040",
        ".034443456vvv40",
        "023346vvv332320",
        "023vvv33232000.",
        ".023342023220..",
        ".036320.036210.",
        ".036310.034210.",
        ".02320...02210.",
        "..0210....010..",
        "...00.....00...",
    ]

    # Subtle shadow where right leaf overhangs back-right wicker rim
    put_px(img, 19, 25, cedar[0])
    put_px(img, 20, 25, cedar[0])
    put_px(img, 26, 25, cedar[1])

    stamp_grid(img, 8, 1, top_leaf, leaf_legend)
    stamp_grid(img, 1, 10, left_leaf, leaf_legend)
    stamp_grid(img, 16, 11, right_leaf, leaf_legend)

    # Crown stipule bud uniting the three petioles onto the stem
    put_px(img, 15, 16, foliage[5])
    put_px(img, 16, 16, moss[4])
    put_px(img, 15, 17, moss[4])
    put_px(img, 16, 17, moss[2])
    put_px(img, 15, 18, moss[3])
    put_px(img, 16, 18, wood[3])

    return img


def draw_dockside_plantain_griddle():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    kuro = RAMPS["kuro"]
    pavement = RAMPS["pavement"]
    asphalt = RAMPS["asphalt"]
    red = RAMPS["red"]
    orange = RAMPS["orange"]
    yellow = RAMPS["yellow"]
    brick = RAMPS["brick"]
    rooftile = RAMPS["rooftile"]
    maple = RAMPS["maple"]
    floorwood = RAMPS["floorwood"]

    # Soft opaque contact shadow & hearth base (y=24..30)
    for y in range(24, 31):
        for x in range(4, 28):
            nx = (x - 15.5) / 11.8
            ny = (y - 27.0) / 3.4
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                put_px(img, x, y, asphalt[0] if d2 < 0.62 else pavement[0])

    # Glowing coals underneath griddle & between short front feet (x=6..25, y=22..28)
    coal_legend = {
        "k": kuro[0],
        "r": red[0],
        "1": maple[2],
        "2": red[2],
        "3": red[3],
        "4": orange[3],
        "5": orange[4],
        "6": orange[5],
        "7": yellow[5],
    }
    coals_grid = [
        "..kr231r24312321r2rk",
        ".kr3452135642453132k",
        "kr24674246752576321k",
        "k13455313564135421rk",
        ".kr232rkr243r132rkr.",
        "..krrkk.krrk.krrkk..",
    ]
    stamp_grid(img, 6, 23, coals_grid, coal_legend)

    # Outer side short iron feet (x=4..5 and x=26..27, y=18..24)
    for y in range(18, 25):
        put_px(img, 4, y, kuro[0])
        put_px(img, 5, y, kuro[2] if y < 22 else (kuro[0] if y == 24 else kuro[1]))
        put_px(img, 26, y, kuro[1] if y < 24 else kuro[0])
        put_px(img, 27, y, kuro[0])

    # Main front short iron feet framing the glowing coals (x=7..9 and x=22..24, y=21..28)
    for y in range(21, 29):
        if y == 28:
            draw.rectangle([7, 28, 9, 28], fill=kuro[0])
            draw.rectangle([22, 28, 24, 28], fill=kuro[0])
        else:
            put_px(img, 7, y, kuro[0])
            put_px(img, 8, y, kuro[3] if y < 25 else kuro[2])
            put_px(img, 9, y, red[1] if 24 <= y <= 26 else brick[1])

            put_px(img, 22, y, red[1] if 24 <= y <= 26 else brick[1])
            put_px(img, 23, y, kuro[2] if y < 25 else kuro[1])
            put_px(img, 24, y, kuro[0])

    # Large cast-iron ear handles on left (x=0..4, y=9..16) and right (x=27..31, y=9..16)
    ear_legend = {
        "0": kuro[0],
        "1": kuro[1],
        "2": kuro[2],
        "3": kuro[3],
        "4": kuro[4],
        "5": kuro[5],
        "6": kuro[6],
    }
    left_ear = [
        ".0000",
        "05654",
        "05003",
        "04..0",
        "03..0",
        "02442",
        "01221",
        ".0000",
    ]
    right_ear = [
        "0000.",
        "34430",
        "20030",
        "0..20",
        "0..10",
        "13320",
        "11110",
        "0000.",
    ]
    stamp_grid(img, 0, 9, left_ear, ear_legend)
    stamp_grid(img, 27, 9, right_ear, ear_legend)

    # Oval black cast-iron griddle body in 3/4 view (x=4..27, y=3..22)
    def in_top(x, y):
        nx = (x - 15.5) / 11.8
        ny = (y - 11.5) / 8.3
        return nx * nx + ny * ny <= 1.0

    def in_skirt(x, y):
        nx = (x - 15.5) / 11.8
        ny = (y - 13.7) / 8.3
        return nx * nx + ny * ny <= 1.0

    def in_pan(x, y):
        return in_top(x, y) or in_skirt(x, y)

    def in_floor(x, y):
        nx = (x - 15.5) / 9.9
        ny = (y - 11.8) / 6.5
        return nx * nx + ny * ny <= 1.0

    for y in range(2, 24):
        for x in range(4, 28):
            if not in_pan(x, y):
                continue
            is_border = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if not in_pan(nx, ny):
                    if (nx == 3 or nx == 28) and 10 <= y <= 15:
                        continue
                    is_border = True
                    break

            if is_border:
                put_px(img, x, y, kuro[0])
            elif not in_top(x, y):
                # Front vertical cast-iron thickness wall
                if y >= 21 and 10 <= x <= 21:
                    col = brick[0] if (x % 2 == 0) else rooftile[0]
                elif x < 12:
                    col = kuro[3] if not in_top(x, y - 1) and in_top(x, y - 2) else kuro[2]
                elif x < 19:
                    col = kuro[2] if in_top(x, y - 1) else kuro[1]
                else:
                    col = kuro[1]
                put_px(img, x, y, col)
            elif not in_floor(x, y):
                # Raised oval rim of griddle
                if not in_top(x, y + 1):
                    col = kuro[4] if x < 17 else kuro[3]
                elif x + y < 18:
                    col = kuro[6] if (8 <= x <= 12 and y <= 5) else kuro[5]
                elif x + y < 27:
                    col = kuro[4]
                else:
                    col = kuro[3] if x < 21 else kuro[2]
                put_px(img, x, y, col)
            else:
                # Flat seasoned black cooking floor
                if not in_floor(x, y - 1):
                    col = kuro[0]
                else:
                    band = (x - 7) + (y - 6)
                    if 4 <= band <= 9 and x < 18:
                        col = kuro[3] if band in (6, 7) and y < 12 else kuro[2]
                    elif (x * 3 + y * 5) % 11 == 0:
                        col = kuro[2]
                    else:
                        col = kuro[1]
                put_px(img, x, y, col)

    # Subtle oil sizzle specks on griddle floor
    for sx, sy, sc in ((7, 13, kuro[3]), (12, 9, yellow[1]), (12, 14, kuro[3]), (18, 10, yellow[1]), (24, 12, kuro[2])):
        if in_floor(sx, sy):
            put_px(img, sx, sy, sc)

    # Three curved golden plantain halves across the oval griddle
    plantain_legend = {
        "0": floorwood[0],
        "s": orange[0],
        "1": orange[1],
        "2": orange[2],
        "3": orange[3],
        "4": yellow[3],
        "5": yellow[4],
        "6": yellow[5],
    }

    plantain_left = [
        "..00.",
        ".064s",
        "0652s",
        "0653s",
        "0643s",
        "0523s",
        "0553s",
        "0541s",
        ".043s",
        "..0s.",
    ]

    plantain_mid = [
        "..00.",
        ".064s",
        "0652s",
        "0653s",
        "0543s",
        "0523s",
        "0543s",
        "0531s",
        ".042s",
        ".031s",
        "..0s.",
    ]

    plantain_right = [
        "..00.",
        ".053s",
        "0542s",
        "0543s",
        "0532s",
        "0423s",
        "0442s",
        "0431s",
        ".031s",
        "..0s.",
    ]

    # Contact shadows under right/bottom edge of each plantain half
    for ox, oy, rows in ((7, 7, plantain_left), (13, 6, plantain_mid), (19, 7, plantain_right)):
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != "." and in_floor(ox + dx + 1, oy + dy + 1):
                    put_px(img, ox + dx + 1, oy + dy + 1, kuro[0])

    stamp_grid(img, 7, 7, plantain_left, plantain_legend)
    stamp_grid(img, 13, 6, plantain_mid, plantain_legend)
    stamp_grid(img, 19, 7, plantain_right, plantain_legend)

    return img


def draw_tricorn_pie():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    steel = RAMPS["steel"]
    floorwood = RAMPS["floorwood"]
    orange = RAMPS["orange"]
    yellow = RAMPS["yellow"]
    ink = RAMPS["ink"]
    maple = RAMPS["maple"]
    rooftile = RAMPS["rooftile"]
    pink = RAMPS["pink"]
    pavement = RAMPS["pavement"]

    legend = {
        "z": pavement[0],
        "Z": ink[0],
        "K": steel[0],
        "s": steel[1],
        "S": steel[2],
        "m": steel[3],
        "M": steel[4],
        "W": steel[5],
        "H": steel[6],
        "c": floorwood[0],
        "b": floorwood[1],
        "B": floorwood[2],
        "a": orange[2],
        "A": orange[3],
        "g": orange[4],
        "G": yellow[4],
        "Y": yellow[5],
        "p": ink[0],
        "P": maple[1],
        "r": rooftile[1],
        "u": pink[1],
        "U": pink[2],
        "L": pink[5],
    }

    rows = [
        "..............cccc..............",
        ".....cc.....ccYGGAcc.....cc.....",
        "....cYGc..ccYGGpBaAAcc..cAAc....",
        "....cYGGccYGGppPppBaAAccAAbc....",
        "....cYGGYGppuULpruPpBaAAaAbc....",
        "....cYGYppuULpruULpruPPBaBbc....",
        "....cYGGgpPrruUprruPPPpaAaBc....",
        "..KKcYGgGYGGgpppppppGAAaAaBcKK..",
        ".KHHcYGgaGgGYGGGGGGGaAaBaBbcMMK.",
        ".KHWMccYGaGgGgGAaGAaBaBbbccssMK.",
        ".KHWMMccgAaGgAaAaAaBaBbccsssSMK.",
        ".KMWWMMMccccgAaAaBaBccccssSSmMK.",
        "..KWWWWWWMMMccccccccMMMmSSSmSK..",
        "...KmmmmmMMMMMMMMmmmmSSSSSssK...",
        "...zzKKKKKKKKKKKKKKKKKKKKKKzz...",
        ".....zzzzZZZZZZZZZZZZZZzzzz.....",
    ]

    stamp_grid(img, 0, 0, rows, legend)
    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-breadfruit-sapling-hamper", (32, 48), draw_breadfruit_sapling_hamper()),
        ("fa-dockside-plantain-griddle", (32, 32), draw_dockside_plantain_griddle()),
        ("fa-tricorn-pie", (32, 16), draw_tricorn_pie()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()